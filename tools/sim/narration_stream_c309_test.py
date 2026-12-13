"""(c309) A bench can time the first private narration word while the ordinary game still decides what reaches its page."""
import gzip
import json
import sys
import types
from pathlib import Path
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import simlib

stub = simlib.Stub("warrior", 17)
simlib.install(stub)

from engine import recording
from llm import backend, gateway, llama
from llm.contracts import Narration
from llm.sampling import Sampling
from scenes.world_prompts import NARRATOR_SYSTEM
from tools import gemma_stream
from tools.gemma_trials import replay_measure
from ui import console

bad = []


def check(name, ok, evidence=None):
    print(("ok   " if ok else "FAIL ") + name, "" if ok else evidence)
    if not ok:
        bad.append(name)


def event(value, eol=b"\n"):
    if isinstance(value, dict):
        value = json.dumps(value, ensure_ascii=False)
    return b"data: " + value.encode("utf-8") + eol + eol


def delta(content=None, finish=None, **message):
    if content is not None:
        message["content"] = content
    return {"choices": [{"index": 0, "delta": message, "finish_reason": finish}]}


def complete(raw, finish="stop"):
    return (event(delta(raw)) + event(delta(finish=finish)) + event("[DONE]"))


req = backend.ChatRequest(messages=[{"role": "user", "content": "A watchman lifts his lamp."}],
                          schema=Narration, sampling=Sampling(temperature=0.73, seed=39), max_tokens=2048)
base = llama.llama_body(req, {"slot": 1})
wire_before = llama.body_bytes(base)
check("the bench is opt in and the default stays byte-identical",
      llama.body_bytes(gemma_stream.stream_body("narrate", base)) == wire_before)
for task in ("narrate", "combat_opening", "combat_narrate", "combat_aftermath"):
    streaming = gemma_stream.stream_body(task, base, enabled=True)
    wanted = {**base, "stream": True, "stream_options": {"include_usage": True}}
    check(f"{task} keeps its exact GBNF, prompt, limit, seed, slot and samplers", streaming == wanted)
check("building a stream never mutates a normal game's request", llama.body_bytes(base) == wire_before)
check("a hidden interpretation is never converted into page words",
      gemma_stream.stream_body("interpret_action", base, enabled=True) == base)
plain = {**base, "stop": ["<turn|>"]}
del plain["grammar"]
check("the experimental JSON extractor leaves a plain-text request alone",
      gemma_stream.stream_body("narrate", plain, enabled=True) == plain)

now = [1.0]
parser = gemma_stream.NarrationStream(clock=lambda: now[0])
parser.feed(b": heartbeat\r\n\r\n" + event(delta(role="assistant", reasoning_content="A hidden thought."), b"\r\n"))
parser.feed(event(delta('{"text":"\\u00c'), b"\r\n"))
check("SSE framing, reasoning, JSON field names and partial escapes are private machinery", parser.first_word is None)
now[0] = 2.0
parser.feed(event(delta("9clai")) + event(delta("r")))
check("a word whose final character is still unknown has no first-word time", parser.first_word_at is None)
now[0] = 3.0
parser.feed(event(delta(" ")))
check("the first separated word is decoded and timed before the closing object or end of stream",
      parser.first_word == "Éclair" and parser.first_word_at == 3.0, (parser.first_word, parser.first_word_at))

# (c309) The actual inner JSON spelling is preserved for the gateway while outer UTF-8 and the two surrogate escapes split anywhere.
tail = r'by the gate. She says \"हवा\". \ud83d\udea7\n\\Stone."}'
raw = r'{"text":"\u00c9clair ' + tail
now[0] = 4.0
timings = {"prompt_n": 17, "cache_n": 94, "predicted_n": 24, "draft_n": 15, "draft_n_accepted": 11}
usage = {"prompt_tokens": 111, "completion_tokens": 24}
rest = (event(delta(tail[:tail.index("udea7")])) + event(delta(tail[tail.index("udea7"):])) +
        event(delta(finish="stop")) + event({"choices": [], "timings": timings, "usage": usage}) + event("[DONE]"))
for b in rest:
    parser.feed(bytes([b]))
reply = parser.finish()
msg = reply["choices"][0]
check("the nonstreaming call receives the exact original JSON, with its quotes, slashes, accents and surrogate pair",
      msg["message"]["content"] == raw and json.loads(raw)["text"].endswith('हवा". 🚧\n\\Stone.'), msg)
check("the final reason, server timing counters and usage survive arbitrary SSE chunking",
      msg["finish_reason"] == "stop" and reply["timings"] == timings and reply["usage"] == usage)
check("later pieces cannot move the first private word's time", parser.first_word_at == 3.0)

for text, first in (("River", "River"), ("  Yesterday's rain came back.", "Yesterday's"),
                    ("«Muché» returns.", "Muché"), ("🪶 雨 ", "雨"), ("   ", None)):
    p = gemma_stream.NarrationStream()
    answer = json.dumps({"text": text}, ensure_ascii=True)
    for b in complete(answer):
        p.feed(bytes([b]))
    check(f"the opening word can end with punctuation or the JSON quote in {text!r}",
          p.first_word == first and p.finish()["choices"][0]["message"]["content"] == answer, p.first_word)

wrong = gemma_stream.NarrationStream()
wrong.feed(complete('{"notes":{"text":"Never show this."}}'))
check("a nested string called text provides no word for the narration measurement", wrong.first_word is None)
for name, fragment in (("unfinished HTTP stream", event(delta('{"text":"Cut short.')),
                       ), ("server error", event({"error": {"message": "failed"}}) + event("[DONE]")),
                       ("choice content after a terminal stop",
                        event(delta('{"text":"The bell rings."}')) + event(delta(finish="stop")) +
                        event(delta(" Later words.", reasoning_content="Later thought.")) + event("[DONE]")),
                       ("terminal length rewritten as stop",
                        event(delta('{"text":"A clipped account."}')) + event(delta(finish="length")) +
                        event(delta(finish="stop")) + event("[DONE]")),
                       ("damaged UTF-8", b'data: {"choices":[{"delta":{"content":"\xff"}}]}\n\n'),
                       ("missing final finish reason", event(delta('{"text":"All here."}')) + event("[DONE]"))):
    p = gemma_stream.NarrationStream()
    try:
        p.feed(fragment)
        p.finish()
    except (ValueError, UnicodeError):
        refused = True
    else:
        refused = False
    check(f"{name} cannot masquerade as a whole server reply", refused)

public, private = [], []
console.put("narrate", public.append)


def play(answers):
    def chat(**_):
        raw, finish = answers.pop(0)
        p = gemma_stream.NarrationStream()
        wire = complete(raw, finish)
        for i in range(0, len(wire), 3):
            p.feed(wire[i:i + 3])
        private.append(p.first_word)
        check("no bytes from an unchecked draft have been presented", not public, public)
        final = p.finish()["choices"][0]
        return types.SimpleNamespace(done_reason=final["finish_reason"],
                                     message=types.SimpleNamespace(content=final["message"]["content"]))

    restore = simlib.stand_in(chat=chat)
    try:
        result = gateway.generate("narrate", NARRATOR_SYSTEM, "GAME EVENT: the player examines a lamp.", Narration, retries=2)
        console.narrate(result.text)
    finally:
        restore()


play([(json.dumps({"text": "Counterfeit coins spill."}), "length"),
      (json.dumps({"text": "Rain runs down the lamp."}), "stop")])
check("a real gateway retry leaves the rejected word in measurement only and publishes the accepted passage",
      private == ["Counterfeit", "Rain"] and public == ["Rain runs down the lamp."], (private, public))

with TemporaryDirectory() as scratch:
    folder = Path(scratch)
    plain, compressed = [folder / name for name in recording.CALLS]
    plain.write_bytes(b'{"shape":1}\n')
    compressed.write_bytes(gzip.compress(b'{"shape":2}\n', mtime=0))
    hashes = {p.name: replay_measure.digest(p.read_bytes()) for p in (plain, compressed)}
    manifest = {"hashes": hashes, "call_log": plain.name}
    check("the request fingerprint binds the log actually consumed by the replay",
          replay_measure.frozen_call_file(folder, manifest) == plain)
    plain.unlink()
    for frozen in (manifest, {"hashes": hashes}):
        try:
            replay_measure.frozen_call_file(folder, frozen)
        except ValueError:
            refused = True
        else:
            refused = False
        check("a missing source cannot be replaced by a second previously hashed log", refused)
    compressed_only = {"hashes": {compressed.name: hashes[compressed.name]}}
    plain.write_bytes(b'{"shape":3}\n')
    source = replay_measure.frozen_call_file(folder, compressed_only)
    check("an older gzip-only manifest keeps reading its source when a plain log later appears",
          recording.read_calls(source) == [{"shape": 2}])

raise SystemExit(int(bool(bad)))
