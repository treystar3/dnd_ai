"""(f1056) How a figure or a thing is said in a passage, and what figures and words a model's own text is held to, whoever speaks
(engine/banter.py, npc/letters.py, npc/unasked.py, llm/contracts.py)."""
from __future__ import annotations

import re
from collections import Counter

from engine import quests

NUMBER_WORDS = {"two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve", "twenty", "thirty", "forty", "fifty",
                "sixty", "seventy", "eighty", "ninety", "hundred", "thousand", "dozen", "half", "twice", "double"}
WORD_NUM = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10, "eleven": 11, "twelve": 12,
            "twenty": 20, "thirty": 30, "forty": 40, "fifty": 50, "sixty": 60, "seventy": 70, "eighty": 80, "ninety": 90, "hundred": 100, "thousand": 1000}


def in_words(n: int) -> str:
    return next((word for word, k in WORD_NUM.items() if k == n), str(n))


def times(n: int) -> str:
    """How often, as somebody says it: (f1152) past a few, nobody has counted."""
    return {1: "once", 2: "twice"}.get(n) or (f"{in_words(n)} times" if n <= 4 else "again and again")


TEENS = {"thirteen": 13, "fourteen": 14, "fifteen": 15, "sixteen": 16, "seventeen": 17, "eighteen": 18, "nineteen": 19}


def amount(words: str) -> int:
    """(f1148) The number that words or figures come to: "a hundred and fifty", "7", "two thousand five hundred", "two dozen"."""
    whole, part = 0, 0
    for w in re.findall(r"[a-z]+|\d+", words.lower()):
        if w in ("hundred", "dozen"):
            part = max(part, 1) * (100 if w == "hundred" else 12)
        elif w == "thousand":
            whole, part = whole + max(part, 1) * 1000, 0
        else:
            part += int(w) if w.isdigit() else {**WORD_NUM, **TEENS}.get(w, 0)
    return whole + part


def ago(days: int) -> str:
    return {0: "today", 1: "yesterday"}.get(days) or f"{in_words(days)} days ago"


def a(thing: str) -> str:
    """A thing with the article it takes: a spear, an arbalest, paired stilettos, and none before a name."""
    return ("" if thing.endswith("s") or thing[:1].isupper() else "an " if thing[:1] in "aeiou" else "a ") + thing


def things(names: list[str]) -> str:
    """Things by their names, counted: "two wolves and a bandit"."""
    said = [a(name) if n == 1 else f"{in_words(n)} {quests.plural(name)}" for name, n in Counter(names).items()]
    return " and ".join(x for x in (", ".join(said[:-1]), *said[-1:]) if x)


def same_figures(text: str) -> set[str]:
    """The other way of writing each figure in this text: '3' also allows 'three', and 'three' also allows '3'. Said aloud, a figure may be
    spelt either way; only a different amount is a change."""
    low = text.lower()
    out = {w for w, n in WORD_NUM.items() if re.search(rf"(?<!\d){n}(?!\d)", low)}
    out |= {str(WORD_NUM[w]) for w in re.findall(r"[a-z]+", low) if w in WORD_NUM}
    return out


def new_figures(text: str, given: str) -> list[str]:
    """(f1055) The figures of a text that are not in `given`, in either way of writing them."""
    have = {*re.findall(r"\w+", given.lower()), *same_figures(given)}
    return [w for w in re.findall(r"\w+", text.lower()) if (w.isdigit() or w in NUMBER_WORDS) and w not in have]


BANNED_WORDS = {"game", "player", "npc", "ai", "model", "prompt", "interface", "program", "engine", "stats"}
