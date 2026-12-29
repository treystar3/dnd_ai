"""(f1092) Keeping somebody company: whether a typed line has the character sit, rest or stay with a person, and does nothing else (kept), whether a
person's words ask somebody to stay (asked) and whether a line takes that up (takes_up). Of anyone; the words and the numbers are
data/rules/company.yaml. Pure reading: it writes, shows and draws nothing. The deed is scenes/company_actions.py's."""
from __future__ import annotations

import re
from pathlib import Path

from core import yamlio

R = yamlio.safe_load((Path(__file__).resolve().parent.parent / "data" / "rules" / "company.yaml").read_text(encoding="utf-8"))
WORDS = ("keeps", "rises", "stays", "joins", "between", "beside", "opening", "going", "quiet", "asks", "asks_after", "accepts", "small", "names", "refuses", "minds", "hushes")
QUOTED = re.compile(r"\"[^\"]*\"|“[^”]*”|(?<!\w)'[^']+[.!?,]'")
CLAUSE = re.compile(r"[;:,]|\s+(?:and then|then|and|but)\s+")
SENTENCE = re.compile(r"[^.;!?]+[.;!?]*")
OBJECT = {"he": "him", "she": "her"}                 # what a person is called after "with"; anyone else, "them"
ONLY, ALSO = "only", "also"


def _alt(key: str) -> str:
    return "|".join(re.escape(w) for w in sorted(R[key], key=len, reverse=True))


def _low(text: str) -> str:
    return " ".join((text or "").lower().replace("’", "'").split())


_OWN = rf"(?:(?:{_alt('opening')})\s+)*(?:(?:i|we)(?:'ll| will| shall| would like to|'d like to| want to)?\s+|let me\s+|let's\s+|to\s+)?(?:(?:{_alt('going')})\s+)*"
STAYS = re.compile(rf"{_OWN}(?:{_alt('stays')})\b(?:\s+(?:{_alt('between')})\b)*")
BESIDE = re.compile(rf"\s+(?:{_alt('beside')})\s+")
JOINS = re.compile(rf"{_OWN}(?:(?:{_alt('joins')})\s+(?P<by>.+)|(?:{_alt('going')}\s+)*keep\s+(?P<kept>.+?)\s+(?:quiet\s+)?company\b(?P<rest>.*))")
QUIET = re.compile(rf"\s*(?:(?:{'|'.join(R['quiet'])})(?:\s+|$))*")
OPENING = re.compile(rf"(?:(?:{_alt('opening')})(?:\s+|$))+")
ASKS = re.compile(rf"(?:(?:{_alt('asks_after')})\s+)*(?:{_alt('asks')})\b")
RISES = re.compile(rf"{_OWN}(?:{_alt('rises')})\b")
ACCEPTS = re.compile(rf"\b(?:{_alt('accepts')})\b")
MINDS = re.compile(rf"^(?:(?:{_alt('minds')})\b[\s,.!]*)+")
HUSHES = re.compile(rf"\b(?:{'|'.join(R['hushes'])})\b")
REFUSES = re.compile(rf"\b(?:{_alt('refuses')})\b")


def _they(forms, pronoun: str) -> re.Pattern:
    """This person as a line names them: a form of theirs, or (their pronoun, "you") one that a thing of theirs could follow."""
    alt = lambda words: "|".join(re.escape(w.lstrip("~")) for w in sorted(words, key=len, reverse=True) if w) or "(?!)"
    return re.compile(rf"(?:the\s+)?(?:{alt(forms)})(?![\w'])|(?P<loose>{alt([OBJECT.get(pronoun, 'them'), 'you'])})(?![\w'])")


def _put(clause: str, them: re.Pattern | None) -> tuple[bool, str] | None:
    """What a clause has the character do: (whether it is beside `them`, what else it says); None when nobody sits or stays in it."""
    if m := JOINS.fullmatch(clause):
        by, more = m["by"] or m["kept"], m["rest"] or ""
        who = them and them.match(by)
        return (True, by[who.end():] + more) if who else None          # joined or kept company: a person, or it is no such deed
    if not (m := STAYS.match(clause)):
        return None
    more = clause[m.end():]
    for b in BESIDE.finditer(more) if them else ():                    # "by the fire with her": the first that is them
        who, before = them.match(more, b.end()), more[:b.start()]
        left = more[who.end():].strip() if who else ""
        if who and QUIET.fullmatch(before.strip()) and not (who["loose"] and not QUIET.fullmatch(left)):      # "her sword" is not her
            return True, left
    return False, more


def kept(line: str, forms=(), pronoun: str = "they") -> str:
    """Whether the character sits, rests or stays with this person in this line (`forms`, what they are called by): ONLY, when the line does nothing
    else; ALSO, when it does or says something as well; "" when it does not. A question, a condition and what is said aloud put nobody anywhere."""
    return _read(line, _they(forms, pronoun))


def stays(line: str) -> bool:
    """Whether the character sits, rests or stays where they are in this line, whoever is by, and does nothing else in it."""
    return _read(line, None) == ONLY


def _read(line: str, them: re.Pattern | None) -> str:
    low, there, else_ = _low(line), False, bool(QUOTED.search(_low(line)))
    for sentence in SENTENCE.findall(QUOTED.sub(" ", low)):
        asks, sentence = sentence.rstrip().endswith("?"), sentence.strip(" .;!?")
        if asks or re.search(r"\b(?:if|unless)\b", sentence):
            else_ = True
            continue
        for clause in filter(None, (c.strip() for c in CLAUSE.split(sentence))):
            put = _put(clause, them)
            if put is None:                                # a clause of its own: quiet, a yes, or their name called
                else_ = else_ or not (QUIET.fullmatch(clause) or OPENING.fullmatch(clause) or them and them.fullmatch(clause))
                continue
            there = there or put[0] or them is None
            else_ = else_ or not QUIET.fullmatch(put[1].strip())
    return "" if not there else ALSO if else_ else ONLY


def rises(line: str) -> bool:
    """Whether the character gets up in this line."""
    return any(RISES.match(c.strip()) for c in CLAUSE.split(QUOTED.sub(" ", _low(line)).replace(".", ",")))


def hushes(line: str) -> bool:
    """(f1095) Whether the character asks in this line to be left alone, or for no talk."""
    return bool(HUSHES.search(_low(line)))


def asked(words: str) -> str:
    """The sentence of a person's words that asks somebody to stay with them, "" when none does."""
    for sentence in re.findall(r"[^.!?]+[.!?]*", _low(words)):
        if ASKS.match(" ".join(re.sub(r"[^\w' ]+", " ", sentence).split())):
            return sentence.strip()
    return ""


def takes_up(line: str, words: str = "") -> bool:
    """Whether a line says yes to being asked to stay (in these `words`): it does it, or says yes and nothing else but what goes with that. One
    that says yes and then something of its own ("Okay, let's go home") has not. (f1094) Asked if they mind, "not at all" is a yes, and so is a bare no."""
    low = _low(line).replace("don't mind if i do", "yes")
    if re.search(r"\bmind\b", _low(words)):
        low = "yes" if low.strip(" .!") == "no" else MINDS.sub("yes ", low, count=1)
    if REFUSES.search(low) or low.endswith("?"):
        return False
    rest = set(re.findall(r"[a-z']+", ACCEPTS.sub(" ", low))) - {*R["small"]}
    return stays(line) or bool(ACCEPTS.search(low)) and (not rest or bool(rest & {*R["names"]}))


def problems(rules: dict) -> list[str]:
    """What is wrong with company.yaml."""
    out = [f"company.yaml {k}: needs its words" for k in WORDS if not (isinstance(rules.get(k), list) and rules[k] and all(isinstance(w, str) and w.strip() for w in rules[k]))]
    for key, pattern in ((k, p) for k in ("quiet", "hushes") for p in rules.get(k) or ()):
        try:
            re.compile(str(pattern))
        except re.error as e:
            out.append(f"company.yaml {key}: '{pattern}' is no pattern ({e})")
    return out + [f"company.yaml {k}: needs a whole number of at least 1" for k in ("minutes", "lasts") if type(rules.get(k)) is not int or rules[k] < 1]
