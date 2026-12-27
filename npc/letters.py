"""(f1058) A letter somebody written in data leaves for one character (docs/design/87_maren_a_mentor.md, data/rules/voiced.yaml letters),
built as what is said unasked is (npc/unasked.py). The person's table holds what they know and the lines a letter of theirs may say: those
that are true of the character are picked (written), one call puts them as a letter in the person's own "I", and what it leaves out is asked
for once more by name. The name it is to and the writer's are put right here, by no second asking. No call answers: the lines as they are
written (as_written).

Nothing here keeps anything: when a letter is left, and how it is found, is the scene's."""
from __future__ import annotations

import re
from dataclasses import dataclass

import config
from npc import voiced
from npc.unasked import Tell, dashed, each, fill, holds, is_text, slot_problems, unmet

L = voiced.V["letters"]
WORD = re.compile(r"#?[a-z]+|\d+")
SENTENCES = {"system": "", "nameless": "", "left_out": "{left}", "refused.figure": "{word}", "refused.game": "{word}"}      # the table's, and what fills each


@dataclass(frozen=True)
class Letter:
    """What a letter is made of. Who writes it, and to whom, their voice holds (scenes/world.py voice_of)."""
    know: tuple[str, ...]                            # what the writer knows that bears on it
    says: tuple[Tell, ...]                           # what it has to say, a line each


def written(table: dict, now: dict, said, slots: dict[str, str]) -> Letter:
    """The letter a person's table holds for one character: the lines whose `when` is true of `now`, `said` being what they were told already."""
    return Letter(tuple(fill(k, slots) for k in each(table["know"])),
                  tuple(Tell(fill(r["text"], slots), tuple(voiced.level(fill(r["says"], slots)))) for r in table["lines"] if holds(r, now, said)))


# ---------- the request

def _to(voice) -> str:
    """The one it is to, by the name the writer knows."""
    from engine.names import cap_first
    return cap_first(voice.calls or L["nameless"])


def _listed(lines) -> str:
    return "".join(f"\n- {x}" for x in lines)


def _asking(who: str, to: str, know, say) -> str:
    """One asking, a sample's or this letter's."""
    return f"WHO: {who}\nTO: {to}\nKNOW:{_listed(each(know))}\nSAY:{_listed(each(say))}"


# ---------- what comes back

def left_out(says, text: str) -> list[str]:
    """The lines that a letter does not hold: none of their words is in it ("rope's" says rope)."""
    said = {x for w in voiced.level(text) for x in (w, w.partition("'")[0])}
    return [t.tell for t in says if not said & set(t.says)]


def refused(text: str, given: str) -> str:
    """Why a letter is sent back, or "": a figure that nobody gave, in either way of writing it, or a word of the game's."""
    from engine import figures
    new = set(WORD.findall(text.lower())) - set(WORD.findall(given.lower()))
    found = {"figure": figures.new_figures(text, given), "game": [w for w in new if w[0] == "#" or w in figures.BANNED_WORDS or w in L["game"]]}
    return next((L["refused"][why].format(word=words[0]) for why, words in found.items() if words), "")


def _framed(text: str, to: str, by: str) -> str:
    """The letter between its two names, each there once, whole or by the part of it that the letter used. A name that the letter runs on
    from or into is taken off first, and so is a paragraph with no sentence in it: a greeting, a farewell, a name."""
    from engine.names import cap_first
    forms = lambda name: [name, *(w for w in name.split() if w[:1].isupper())]
    one = lambda name: f"(?:{'|'.join(map(re.escape, forms(name)))})"
    put = lambda name, line: next((x for x in forms(name) if re.search(rf"\b{re.escape(x)}\b", line)), name)
    text = text.strip()
    opens = re.match(rf"(?:(?:Dear |To )?{one(to)}\s*[,.:;!]\s+)*", text)[0]
    closes = re.search(rf"(?:(?<=[.!?])\s+{one(by)}\.?)?\Z", text)[0]
    parts = re.split(r"\s*\n\s*\n\s*", text[len(opens):len(text) - len(closes)])
    body = "\n\n".join(p for p in parts if re.search("[.!?]", p))
    return f"{put(to, opens or parts[0])},\n\n{cap_first(body)}\n\n{put(by, closes or parts[-1])}"


def as_written(npc, letter: Letter, voice) -> str:
    """The letter when no call answers: its lines as they are written, between the two names."""
    return "\n\n".join((f"{_to(voice)},", *(t.tell for t in letter.says), npc.name))


def write(npc, letter: Letter, voice, context: dict) -> str:
    """The letter as the player reads it. `voice`: the writer's towards the one it is to; `context`: the checks of their words (scenes/world.py
    speech_checks). How it ended is kept with the turn's row. Raises LLMError when no call answers: as_written is for then."""
    from llm.contracts import NPCLetter
    from llm.gateway import LLMError, generate
    to = _to(voice)
    samples = [(_asking(s["who"], s["to"], s["know"], s["say"]), s["letter"]) for s in L["samples"]]
    first = _asking(fill(voice.own["who"], {"who": npc.name}), to, letter.know, [t.tell for t in letter.says])
    checks = {**context, "given_also": [*context.get("given_also", ()), first], "material": [first]}

    def asked(request: str, *before) -> str:
        return _framed(generate("npc_letter", voiced.told(L["system"]), request, NPCLetter, retries=1, validation_context=checks, max_tokens=config.PROSE_MAX_TOKENS,
                                _quiet=True, turns=[*samples, *before]).letter, to, npc.name)
    text, came, why = "", "written", []
    try:
        text, came = asked(first), "first"
        if left := left_out(letter.says, text):
            why.append(f"left out: {' '.join(left)}")
            text, came = asked(L["left_out"].format(left=_listed(left)), (first, text)), "second"
    except LLMError as e:
        why.append(f"no answer ({e})")
        if not text:
            voiced.ended(npc, "letter", came, "", "", why)
            raise
    voiced.ended(npc, "letter", came, "", "", why)
    return text


# ---------- the tables, as the game starts

def _worded(value) -> bool:
    """Whether it is words: a text, or a list of them, none empty."""
    return bool(each(value)) and all(map(is_text, each(value)))


def problems(section: dict) -> list[str]:
    """What is wrong with the sentences a letter is asked for and sent back in, and with the letters of nobody's (voiced.yaml letters)."""
    line = dict(voiced.strings(section))
    out = [f"{where}: needs words {slot}".rstrip() for where, slot in SENTENCES.items() if not is_text(line.get(where)) or slot not in line[where]]
    out += unmet((_worded(section["game"]), "game: needs words"), (section["samples"], "samples: needs one at least"))
    for i, s in enumerate(section["samples"], 1):
        missing = [f"needs {k}" for k in ("who", "to", "know", "say", "letter") if not _worded(s.get(k))]
        out += [f"samples {i}: {x}" for x in missing or each(refused(s["letter"], _asking(s["who"], s["to"], s["know"], s["say"])))]
    return out


def table_problems(table: dict, slots: dict[str, dict], words) -> list[str]:
    """What is wrong with a person's table. `slots`: each its engine fills, with what a line's `when` must say for it to be; `words`: those
    that a `when` may ask for."""
    return (unmet((_worded(table["know"]), "know: needs words"), (any(not r.get("when") for r in table["lines"]), "lines: needs one that is always true"))
            + [f"know: {x}" for x in slot_problems({"know": table["know"]}, slots)]
            + [f"lines {i}: {x}" for i, r in enumerate(table["lines"], 1) for x in _line_problems(r, slots, words) + _shared(r, table["lines"])]
            + dashed(table))


def _shared(row: dict, rows: list[dict]) -> list[str]:
    """The words of a line's `says` that are in another line too, one that a letter can hold with it: such a word shows neither."""
    when = lambda r: r.get("when") or {}
    apart = lambda other: any(when(other).get(w, want) != want for w, want in when(row).items())
    others = {w for r in rows if r is not row and not apart(r) for w in voiced.level(r.get("text") or "")}
    return [f"'{w}' is in another line too, and shows neither" for w in voiced.level(row.get("says") or "") if w in others]


def _line_problems(row: dict, slots: dict[str, dict], words) -> list[str]:
    line = Tell(row.get("text") or "", tuple(voiced.level(row.get("says") or "")))
    return (unmet((not left_out([line], line.tell), "needs its text, and in `says` words of it, any one of which shows that it is there"))
            + [f"when: nothing gives the word '{w}'" for w in row.get("when") or () if w not in words] + slot_problems(row, slots))
