"""(f1032) Spoken sentences that only judge the listener's trouble or state a general truth ("That's a hard thing to carry."), and the
cut that drops them (data/rules/verdicts.yaml, docs/design/86_townsfolk_voices.md). Only words inside quotation marks are read.

found() gives the judging sentences: by their shape, or by nearness in meaning to a bank of such lines. A false catch loses a fact
and a miss only costs style, so both lean to missing. With no embedder the shape alone decides. general_only() asks for the general truths alone. cut() drops the sentences it is given, and always a judging clause that
ends a sentence, so it is called even when found() gives nothing; "" says show what there was before."""
from __future__ import annotations

import re
from pathlib import Path
from typing import Callable

from core import yamlio

V = yamlio.safe_load((Path(__file__).resolve().parent.parent / "data" / "rules" / "verdicts.yaml").read_text(encoding="utf-8"))
Embed = Callable[[list[str]], list[list[float]] | None]
QUOTED = re.compile(r'"([^"]*)"|“([^“”]*)”')
ENDS = re.compile(r"((?<=[.!?])(?<!\bMr\.)(?<!\bMrs\.)(?<!\bMs\.)(?<!\bDr\.)(?<!\bSt\.)\s+)")    # split keeps the gaps
CLOSED = ('.', '!', '?', '…', '"', '”')
FILLS = {"adj": "adjectives", "bare": "bare_adjectives", "noun": "nouns", "self": "judging_nouns", "run": "run", "odd": "pointed_at", "light": "light", "borne": "borne"}


def patterns(table: dict) -> dict[str, re.Pattern]:
    """The table's patterns compiled, the words filled in (the start-up check builds them the same way)."""
    words = {k: "(?:" + "|".join(re.escape(w) for w in table[name]) + ")" for k, name in FILLS.items()}
    words["tail"] = table["patterns"]["tail"].replace("{run}", words["run"])
    out = {}
    for k, p in table["patterns"].items():
        for slot, w in words.items():
            p = p.replace("{" + slot + "}", w)
        out[k] = re.compile(p, re.I)
    return out


_P = patterns(V)


def _words(quote: re.Match) -> str:
    return (quote[1] if quote[1] is not None else quote[2]).strip()


def _judgeable(s: str) -> bool:
    return len(s.split()) >= V["min_words"] and not s.endswith("?")


def _spoken(text: str) -> list[str]:
    return [s for q in QUOTED.finditer(text or "") for s in ENDS.split(_words(q))[::2] if _judgeable(s)]


def _plain(s: str) -> str:
    return s.replace("’", "'")


def _general(s: str) -> bool:
    """A claim about people or a thing with no one, nowhere and no when in it."""
    s = _plain(s)
    m = _P["general"].search(s)
    return bool(m) and not _P["particular"].search(s, m.end())


def _shaped(s: str) -> bool:
    return bool(_P["about"].search(_plain(s)) or _P["hard"].search(_plain(s))) or _general(s)


def general_only(text: str) -> list[str]:
    """The spoken sentences that state a general truth, by shape."""
    return [s for s in _spoken(text) if _general(s)]


def found(text: str, embed: Embed | None = None, confided: bool | None = None) -> list[str]:
    """The judging sentences of a passage's spoken words, in order. embed: texts to unit vectors, or None (llm/embed.py's own).
    confided: whether they answer something told of the listener's own life. Then "That's a heavy thing ..." judges it, when nothing told
    follows; False, they are an answer, and only their shape is asked: a near meaning would cost one."""
    said = _spoken(text)
    shaped = [s for s in said if _shaped(s) or confided and _P["pointed"].search(_plain(s))]
    if confided is False:
        return shaped
    rest = [s for s in said if s not in shaped]
    near = {s for s, (bad, fine) in zip(rest, _scores(rest, embed) or []) if bad >= V["near"] and bad > fine + V["margin"]}
    return [s for s in said if s in near or s in shaped]


def _scores(said: list[str], embed: Embed | None) -> list[tuple[float, float]] | None:
    """Each sentence's closeness to the bad bank and to the fine one; None when there is no embedder."""
    if not said:
        return []
    if embed is None:
        from llm import embed as helper
        embed = helper.vectors                               # (f1032) its own cache keeps the banks' vectors
    bad, fine = V["bad"], V["fine"]
    v = embed(bad + fine + said)
    if v is None:
        return None
    B, F, mine = v[:len(bad)], v[len(bad):len(bad) + len(fine)], v[len(bad) + len(fine):]
    best = lambda x, bank: max(sum(a * b for a, b in zip(x, y)) for y in bank)
    return [(best(x, B), best(x, F)) for x in mine]


def _unhung(s: str) -> str:
    """The sentence without a judging clause that runs to its end."""
    if _judgeable(s):
        for m in _P["clause"].finditer(s):
            rest = s[m.end():]
            if _P["about"].search(_plain(rest)):
                return s[:m.start()] + rest[len(rest.rstrip(".!,")):]
    return s


def _kept(words: str, drop: set[str]) -> str:
    """One quotation's words without the dropped sentences and the hung clauses, "" when none are left."""
    bits = ENDS.split(words)
    kept = [(_unhung(s), gap) for s, gap in zip(bits[::2], bits[1::2] + [""]) if s not in drop]
    out = "".join(s + gap for s, gap in kept).strip()
    if out != words and out.endswith(".") and words.endswith(","):       # (f1032) the tag after the quote still reads on
        out = out[:-1] + ","
    return out


def _tagged(words: str, before: str, after: str) -> bool:
    """(f1032) Whether a tag or a colon hangs on this quotation, so that taking it out would break the prose around it."""
    before, after = before.strip(), after.lstrip()
    return (not words.endswith(CLOSED) or bool(before) and not before.endswith(CLOSED)
            or after[:1].islower() or after[:1] in (",", ":", ";") or words.endswith("!") and bool(after) and after[0] not in '"“')


def cut(text: str, sentences: list[str]) -> str:
    """The passage without those sentences; "" when no spoken words are left, or when a tag would be left broken."""
    text, drop = text or "", set(sentences)
    quotes = list(QUOTED.finditer(text))
    parts, at, left = [], 0, False
    for i, q in enumerate(quotes):
        words = _words(q)
        kept = _kept(words, drop)
        before = text[at:q.start()]
        after = text[q.end():quotes[i + 1].start() if i + 1 < len(quotes) else len(text)]
        parts.append(before)
        if kept:
            if kept != words and after.lstrip()[:1].islower() and not kept.endswith(","):
                return ""                                    # (f1032) "she cries" would follow a full stop
            parts.append(q[0][0] + kept + q[0][-1])
            left = True
        elif words and _tagged(words, before, after):
            return ""
        at = q.end()
    if not left:
        return ""
    out = re.sub(r"[ \t]{2,}", " ", "".join(parts) + text[at:])
    return re.sub(r"\n{3,}", "\n\n", re.sub(r"[ \t]*\n[ \t]*", "\n", out)).strip()
