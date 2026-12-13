"""Bench-only SSE transport for Meravia's JSON narration. First-word diagnostics are private to the caller."""
from __future__ import annotations

import json
import time
import unicodedata

from llm import plain


def stream_body(task, body, *, enabled=False):
    """Keep the shipped grammar, sampler and request. Opt in only for an eligible narration."""
    grammar = body.get("grammar") or ""
    if not enabled or task not in plain.RULES["can_be_plain"] or not grammar.startswith("# Meravia Narration "):
        return body
    options = {**(body.get("stream_options") or {}), "include_usage": True}
    return {**body, "stream": True, "stream_options": options}


def _structural(expected):
    char = yield
    while char in " \n\r\t":
        char = yield
    return char == expected


def _json_character(char):
    if char != "\\":
        if ord(char) < 32:
            raise ValueError("control character inside a JSON string")
        return char
    code = yield
    if code == "u":
        digits = []
        for _ in range(4):
            digit = yield
            if digit not in "0123456789abcdefABCDEF":
                raise ValueError("invalid JSON Unicode escape")
            digits.append(digit)
        return chr(int("".join(digits), 16))
    escaped = {'"': '"', "\\": "\\", "/": "/", "b": "\b", "f": "\f",
               "n": "\n", "r": "\r", "t": "\t"}
    if code not in escaped:
        raise ValueError("invalid JSON string escape")
    return escaped[code]


def _opening_word():
    """Read the sole contract field from its opening delimiter; the final JSON is still the gateway's to validate."""
    if not (yield from _structural("{")) or not (yield from _structural('"')):
        return
    key = []
    while (char := (yield)) != '"':
        key.append((yield from _json_character(char)))
        if not "text".startswith("".join(key)):
            return
    if key != list("text") or not (yield from _structural(":")) or not (yield from _structural('"')):
        return
    word = []
    apostrophe = ""
    high = None
    while (char := (yield)) != '"':
        char = yield from _json_character(char)
        code = ord(char)
        if high is not None:
            if not 0xDC00 <= code <= 0xDFFF:
                return
            char = chr(0x10000 + ((high - 0xD800) << 10) + (code - 0xDC00))
            high = None
        elif 0xD800 <= code <= 0xDBFF:
            high = code
            continue
        elif 0xDC00 <= code <= 0xDFFF:
            return
        if char.isalnum() or (word and unicodedata.category(char).startswith("M")):
            word.extend((apostrophe, char))
            apostrophe = ""
        elif word and not apostrophe and char in "'’":
            apostrophe = char
        elif word:
            break
    return "".join(word) or None


class NarrationStream:
    """Consume arbitrary byte chunks. Only finish() returns a model reply; it never publishes any text."""

    def __init__(self, clock=time.perf_counter):
        self.clock = clock
        self.first_word = self.first_word_at = None
        self.first_content_at = None
        self._probe = _opening_word()
        next(self._probe)
        self._line = bytearray()
        self._data = []
        self._chunks = []
        self._reasoning = []
        self._timings = {}
        self._usage = {}
        self._reason = None
        self._done = False

    def feed(self, chunk: bytes):
        pieces = chunk.split(b"\n")
        for piece in pieces[:-1]:
            self._line.extend(piece)
            line = bytes(self._line).removesuffix(b"\r")
            self._line.clear()
            if line.startswith(b"data:"):
                self._data.append(line[5:].removeprefix(b" "))
            elif not line and self._data:
                data, self._data = b"\n".join(self._data), []
                self._event(data)
        self._line.extend(pieces[-1])

    def _event(self, data):
        if self._done:
            raise ValueError("data after the end of the response")
        if data == b"[DONE]":
            self._done = True
            return
        frame = json.loads(data.decode("utf-8"))
        if not isinstance(frame, dict) or frame.get("error"):
            raise ValueError("server returned a streaming error")
        choices = frame.get("choices") or []
        if self._reason is not None and not choices and not any(isinstance(frame.get(k), dict) for k in ("timings", "usage")):
            raise ValueError("expected accounting after the terminal finish reason")
        self._timings.update(frame.get("timings") or {})
        self._usage.update(frame.get("usage") or {})
        for choice in choices:
            if self._reason is not None:
                raise ValueError("choice after the terminal finish reason")
            if choice.get("index", 0) != 0:
                raise ValueError("unexpected alternate completion")
            delta = choice.get("delta") or {}
            if reasoning := delta.get("reasoning_content"):
                self._reasoning.append(reasoning)
            if content := delta.get("content"):
                if self.first_content_at is None:
                    self.first_content_at = self.clock()
                self._chunks.append(content)
                if self._probe is not None:
                    try:
                        for char in content:
                            self._probe.send(char)
                    except StopIteration as stop:
                        self._probe = None
                        if stop.value:
                            self.first_word, self.first_word_at = stop.value, self.clock()
                    except ValueError:
                        self._probe = None        # (c309) Malformed inner JSON still reaches the ordinary validation and retry.
            self._reason = choice.get("finish_reason") or None

    def finish(self):
        if not self._done or self._reason is None or self._line or self._data:
            raise ValueError("narration stream ended before its complete final response")
        msg = {"role": "assistant", "content": "".join(self._chunks)}
        if self._reasoning:
            msg["reasoning_content"] = "".join(self._reasoning)
        return {"choices": [{"index": 0, "message": msg, "finish_reason": self._reason}],
                "timings": dict(self._timings), "usage": dict(self._usage)}
