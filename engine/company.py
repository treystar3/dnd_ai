"""(f1092) Keeping somebody company: whether a typed line has the character sit, rest or stay with a person, and does nothing else (kept), whether a
person's words ask somebody to stay (asked) and whether a line takes that up (takes_up). Of anyone; the words and the numbers are
data/rules/company.yaml. Pure reading: it writes, shows and draws nothing. The deed is scenes/company_actions.py's."""
from __future__ import annotations

import re
from pathlib import Path

from core import yamlio

R = yamlio.safe_load((Path(__file__).resolve().parent.parent / "data" / "rules" / "company.yaml").read_text(encoding="utf-8"))
WORDS = ("keeps", "rises", "stays", "joins", "between", "beside", "opening", "going", "quiet", "asks", "asks_less", "asks_with", "asks_after", "accepts", "small", "names", "refuses", "minds", "hushes", "hushes_alone", "courtesies", "stays_on", "sits_on", "lets", "apart", "warned", "hush_after", "hush_with", "not_now", "calls_plain")
QUOTED = re.compile(r"\"[^\"]*\"|“[^”]*”|(?<!\w)'[^']+[.!?,]'")
CLAUSE = re.compile(r"[;:,]|\s+(?:and then|then|and|but)\s+")
SENTENCE = re.compile(r"[^.;!?]+[.;!?]*")
OBJECT = {"he": "him", "she": "her"}                 # what a person is called after "with"; anyone else, "them"
ONLY, ALSO = "only", "also"


def _alt(key: str) -> str:
    return "|".join(re.escape(w) for w in sorted(R[key], key=len, reverse=True))


UNMARKED = re.compile(rf"(?<![\w'])(?:{'|'.join(R['unmarked'])})(?![\w'])")


def _low(text: str) -> str:
    """The line as the words here are matched to it: (f1161) "dont" and "im" are "don't" and "I'm"."""
    return UNMARKED.sub(lambda m: R["unmarked"][m[0]], " ".join((text or "").lower().replace("’", "'").split()))


_OWN = rf"(?:(?:{_alt('opening')})\s+)*(?:(?:i|we)(?:'ll| will| shall| would like to|'d like to| want to)?\s+|let me\s+|let's\s+|to\s+)?(?:(?:{_alt('going')})\s+)*"
STAYS = re.compile(rf"{_OWN}(?:(?:{_alt('stays_on')})\s+(?:{_alt('sits_on')})|{_alt('stays')})\b(?:\s+(?:{_alt('between')})\b)*")
BESIDE = re.compile(rf"\s+(?:{_alt('beside')})\s+")
TELLS = re.compile(rf"(?:(?:{_alt('opening')})\s+)*(?:i|we)\s")          # (f1102) what the character does, told; "I'll" may as well be said to somebody
JOINS = re.compile(rf"{_OWN}(?:(?:{_alt('joins')})\s+(?P<by>.+)|(?:{_alt('going')}\s+)*keep\s+(?P<kept>.+?)\s+(?:quiet\s+)?company\b(?P<rest>.*))")
QUIET = re.compile(rf"\s*(?:(?:{'|'.join(R['quiet'])})(?:\s+|$))*")
OPENING = re.compile(rf"(?:(?:{_alt('opening')})(?:\s+|$))+")
_WITH = rf"(?:\s+(?:{'|'.join([*R['asks_with'], R['asks_length']])})(?![\w']))"
_AFTER = rf"(?:(?:{_alt('asks_after')})\s+)*"
_NEEDS = rf"(?=.*\b(?:{R['asks_length']}|awhile|(?:with|by|beside|near) (?:me|us|you)|(?:we|if i|let's) (?:{_alt('asks_less')}))\b)"
ASKS = re.compile(rf"{_AFTER}(?:{_alt('asks')})(?![\w']){_WITH}*|{_NEEDS}{_AFTER}(?:{_alt('asks_less')})(?![\w']){_WITH}+")
RISES = re.compile(rf"{_OWN}(?:{_alt('rises')})\b")
ACCEPTS = re.compile(rf"\b(?:{_alt('accepts')})\b")
MINDS = re.compile(rf"^(?:(?:{_alt('minds')})\b[\s,.!]*)+")
LENGTH = re.compile(rf"\b(?:just |only )?{R['asks_length']}\b")
A_MOMENT = re.compile(r"\b(?:an?|one) (?:minute|moment)\b")              # "Okay, one minute" asks them to wait
TAIL = re.compile(r"\s+(?:before|while|if|so|since|because|when|unless)\b")   # (f1116) what an asking may go on to: when, or why
WITH_US = re.compile(r"\b(?:with|by|beside|near) (?:me|us)\b")
MINDING = re.compile(r"\b(?:do|would|don't) you mind\b|\bmind if\b")
PERMIT = re.compile(r"\b(?:can|could|may) i\b")            # (f1126) asked for leave, as one is who is asked if they mind
LETS = re.compile(rf"^(?:(?:no|{_alt('accepts')})[\s,.!]+)*(?:{_alt('lets')})(?![\w'])")
APART = re.compile(rf"\b(?:{_alt('apart')})\b")
WARNED = re.compile(rf"(?<![\w'])(?:{_alt('warned')})(?![\w'])")
OBJECTS = re.compile(r"(?=\w)(?:yes|yeah|yep|aye)?(?:[\s,.!]*(?:actually|i do mind|i do|i would mind|i would|i'd mind))*[\s,.!]*")      # (f1116) asked if they mind
HEADS = re.compile(R["heads"])
TO_TOWN = re.compile(R["to_town"])
TO_ELSE, TO_TOWN_FOR, NOT_GOING = (re.compile(R[k]) for k in ("to_else", "to_town_for", "not_going"))
NOT_NOW = re.compile(rf"(?<![\w'])(?:{_alt('not_now')})(?![\w'])")
INVITES, TURNS_DOWN, TURNS_OFF, TURNS_UP = (re.compile(rf"(?<![\w'])(?:{'|'.join(R[k])})(?![\w'])") for k in ("invites", "turns_down", "turns_off", "turns_up"))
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
    else; ALSO, when it does or says something as well, or (f1102) calls them "you", which is said to them; "" when it does not. A question, a condition and what is said aloud put nobody anywhere."""
    return _read(line, _they(forms, pronoun))


def told(line: str) -> bool:
    """(f1102) Whether a line tells what the character does, and could not be words said to somebody."""
    return bool(TELLS.match(_low(line)))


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
            else_ = else_ or not QUIET.fullmatch(put[1].strip()) or put[0] and bool(re.search(r"\byou\b", clause))
    return "" if not there else ALSO if else_ else ONLY


def beside_somebody(line: str) -> bool:
    """(f1103) Whether the character sits, rests or stays beside something or somebody in this line, whatever it calls them: whom, the reader says."""
    return any((m := STAYS.match(c.strip())) and BESIDE.search(c.strip(), m.end()) for s in SENTENCE.findall(QUOTED.sub(" ", _low(line))) for c in CLAUSE.split(s))


def aloud(line: str) -> bool:
    """(f1116) Whether anything is said in quotes in this line."""
    return bool(QUOTED.search(line))


def rises(line: str) -> bool:
    """Whether the character gets up in this line."""
    return any(RISES.match(c.strip()) for c in CLAUSE.split(QUOTED.sub(" ", _low(line)).replace(".", ",")))


def _hushed(line: str, forms) -> tuple[list[str], list[str]]:
    """The clauses of a line that ask for quiet, and those that do or may only warn ("Be quiet, they'll hear us")."""
    names = "|".join(re.escape(f.lstrip("~")) for f in sorted(forms, key=len, reverse=True)) or "(?!)"
    asks = lambda key: re.compile(rf"(?:(?:{_alt('hush_after')}|{names})\s+)*(?:{'|'.join(R[key])})(?:\s+(?:{'|'.join(R['hush_with'])}|{names}))*")
    low = _low(line)
    said = [(s.strip().endswith("?"), _plain(c)) for s in SENTENCE.findall(low) for c in CLAUSE.split(s)]
    if asks("hushes_alone").fullmatch(_plain(low)):
        return [_plain(low)], []
    bare = [c for asking, c in said if asks("hushes_alone").fullmatch(c) and (not asking or re.match(r"(?:can|could|will|would)\b", c))]
    sure = [c for _, c in said if asks("hushes").fullmatch(c)]
    return (sure, bare) if WARNED.search(low) else (sure + bare, [])


def hushes(line: str, forms=()) -> bool:
    """(f1095) Whether the character asks in this line to be left alone, or for no talk: (f1108) in a clause that asks that and nothing else, (f1127) and
    not only so that something out there does not hear. `forms`: what the people here are called by."""
    return bool(_hushed(line, forms)[0])


def warns(line: str, forms=()) -> bool:
    """(f1127) Whether a line tells somebody to be quiet for a reason that is out there: that asks for no peace, and takes none back."""
    asks, warned = _hushed(line, forms)
    return bool(warned) and not asks


def calls_along(line: str) -> bool:
    """(f1164) Whether the character asks in a line that somebody comes along with them."""
    return bool(re.search(rf"(?<!\w)(?:{'|'.join(R['calls_along'])})(?!\w)", _low(line)))


def calls_back(line: str, forms=()) -> bool:
    """(f1164) Whether a line has a word in it for somebody who was asked to keep away: one of `calls_back`, or a name of theirs."""
    if (m := re.fullmatch(R["calls_other"], _low(line).strip(" .!?"))) and m["name"] not in {*R["calls_plain"], *(w for f in forms for w in f.lower().split())}:
        return False                                          # (f1181) called by another's name
    return "?" in line or bool(re.search(rf"(?<!\w)(?:{'|'.join([*R['calls_back'], *(re.escape(f.lower()) for f in forms if f)])})(?!\w)", _low(line)))


def parts(line: str, forms=()) -> bool:
    """(f1126) Whether the character asks in this line to be by themselves, and not only for no talk."""
    return any(APART.search(c) for c in _hushed(line, forms)[0])


def _plain(clause: str) -> str:
    """The words of a clause, and nothing between them."""
    return " ".join(re.sub(r"[^\w' ]+", " ", clause).split())


def _asking(clause: str) -> str:
    """The part of a clause that asks somebody to stay, "" when none does: (f1101) that and nothing else, (f1116) but for when or why it is asked. "Wait
    a minute" asks nobody to sit down."""
    for part in (clause, *(clause[:m.start()] for m in TAIL.finditer(clause))):
        if ASKS.fullmatch(part):
            return "" if A_MOMENT.search(part) and not WITH_US.search(part) and re.search(rf"\b(?:{_alt('asks_less')})\b", part) else part
    return ""


def asked(words: str, answered: bool = False) -> str:
    """What in a person's words asks somebody to stay with them, "" when nothing does: (f1116) the clause that does, the one with a length when there are
    two, and a length that follows by itself ("Sit. Half an hour, before you go anywhere."), so that no other time they speak of is taken for it.
    `answered`: for a bare yes, which answers the last thing asked: "" when they went on to ask something else."""
    sentences = [s.strip() for s in re.findall(r"[^.!?]+[.!?]*", _low(words))]
    clauses = [(n, _plain(c)) for n, s in enumerate(sentences) for c in CLAUSE.split(s) if _plain(c)]
    found = [(n, f"{one} {after}" if re.fullmatch(R["asks_length"], after) else one)
             for (n, c), (_, after) in zip(clauses, [*clauses[1:], (0, "")]) if (one := _asking(c))]
    if not found or answered and not last_asked(words, sentences[found[-1][0]]):
        return ""
    return next((x for _, x in found if LENGTH.search(x)), found[0][1])


def last_asked(words: str, sentence: str) -> bool:
    """(f1126) Whether a bare yes to these words can be to this sentence of them: nothing is asked after it, and it does not ask which of two."""
    after = _low(words).rpartition(_low(sentence))[2]
    return "?" not in after and not re.search(r"\bor\b", _low(sentence))


def takes_up(line: str, words: str = "", forms=()) -> bool:
    """Whether a line says yes to being asked to stay, in these `words` (asked) of a person called by one of `forms`. (f1101) It does it, or says yes and
    nothing else but what goes with that and (f1116) what they asked, said back: one that goes on to anything of its own ("Okay, let's go home and rest",
    "Okay, you rest") has not. (f1094) Asked if they mind, "not at all" is a yes, and so is a bare no; a bare yes to that is none."""
    low, asks = re.sub(r"\b(?:sure |yes |okay )?why not\b\??|\bdon't mind if i do\b", "yes", _low(line)), _low(words)
    if MINDING.search(asks):
        if OBJECTS.fullmatch(low):
            return False
        low = "yes" if low.strip(" .!") == "no" else MINDS.sub("yes ", low, count=1)
    if MINDING.search(asks) or PERMIT.search(asks):         # (f1126) "Of course you can", "No, sit down"
        low = LETS.sub("yes", low, count=1)
    low = re.sub(rf"\b(?:{'|'.join([_alt('courtesies'), *(re.escape(f.lstrip('~').lower()) for f in sorted(forms, key=len, reverse=True))])})\b", " ", low)
    if REFUSES.search(low) or low.endswith("?"):
        return False
    if not A_MOMENT.search(low):                            # (f1103) "Yes, five minutes": the length is theirs to say
        low = LENGTH.sub(" ", low)
    rest = set(re.findall(r"[a-z']+", ACCEPTS.sub(" ", low))) - {*R["small"], *R["names"], *({*_plain(asks).split()} - {"you", "your", "me"})}
    return stays(line) or bool(ACCEPTS.search(low)) and not rest


def invites(line: str) -> str:
    """(f1154) What in a character's own line asks somebody to stay a while with them ("can we just stay here a bit"); "" when it asks nobody, or
    only that they sit down themselves ("You should rest", "will you wait here a while")."""
    found = asked(line)
    return found if found and INVITES.search(found) else ""


OPENS = re.compile(r"(?:h+m+|well|oh|ah|look|sorry)")


def turned_down(words: str, asked_so: str) -> bool:
    """(f1154) Whether what somebody said to being asked to stay a while turns it down. Asked if they mind, a no is a yes."""
    if TURNS_UP.search(_low(words)):
        return False
    clauses = [c for c in (" ".join(re.sub(r"[^\w' ]+", " ", x).split()) for x in re.split(r"[.!?,;:]", _low(words))) if c] or [""]
    low, minding = " ".join(re.sub(r"[^\w' ]+", " ", _low(words)).split()), bool(MINDING.search(_low(asked_so)))
    return bool(TURNS_OFF.search(low) or (re.match(r"(?:yes|yeah|aye) i do\b|i do\b", low) if minding else any(TURNS_DOWN.match(c) for c in clauses[:2] if c == clauses[0] or OPENS.fullmatch(clauses[0]))))


def heads_off(line: str) -> str | None:
    """(f1138) Where a line proposes that the two of them go ("ok let's go back and get paid", "race you to town"), in its own words; None when it proposes
    nothing of the kind, asks it, or puts it off."""
    for s in SENTENCE.findall(QUOTED.sub(" ", _low(line))):
        m = None if s.rstrip().endswith("?") or NOT_NOW.search(s) else HEADS.fullmatch(s.strip(" .;!"))
        if m:
            return m["to"].strip()
    return None


def named_in(words: str, names: dict[str, str]) -> set[str]:
    """(f1138) The ids of the places these words go to, named in full; one whose name stands inside a longer one that is named is not. (f1148) A place
    spoken of on the way ("what the clerk in Parth told us") is not where they go."""
    found = [(m.start(), m.end(), pid) for pid, name in names.items() if name
             for m in re.finditer(rf"(?<![\w'])(?:the )?{re.escape(name.lower().removeprefix('the '))}(?![\w'])", words) if not NOT_GOING.search(words[:m.start()])]
    return {pid for a, b, pid in found if not any(x <= a and b <= y and (x, y) != (a, b) for x, y, _ in found)}


def to_town(words: str) -> bool:
    """(f1138) Whether these words of heads_off mean the town, and name no other place."""
    return bool(TO_TOWN.search(words)) and bool(TO_TOWN_FOR.search(words) or not TO_ELSE.search(words))


def problems(rules: dict) -> list[str]:
    """What is wrong with company.yaml."""
    out = [f"company.yaml {k}: needs its words" for k in WORDS if not (isinstance(rules.get(k), list) and rules[k] and all(isinstance(w, str) and w.strip() for w in rules[k]))]
    out += [] if isinstance(rules.get("unmarked"), dict) and all(isinstance(k, str) and isinstance(v, str) and k == v.replace("'", "") for k, v in rules["unmarked"].items()) else ["company.yaml unmarked: each word with no mark, and the same with it"]
    for key, pattern in [*((k, p) for k in ("quiet", "asks_with", "hushes", "hushes_alone", "hush_with", "invites", "turns_down", "turns_off", "turns_up", "calls_back", "calls_along") for p in rules.get(k) or ()), *((k, rules.get(k) or "(") for k in ("asks_length", "heads", "to_town", "to_else", "to_town_for", "not_going", "calls_other"))]:
        try:
            re.compile(str(pattern))
        except re.error as e:
            out.append(f"company.yaml {key}: '{pattern}' is no pattern ({e})")
    if not hushes(str(rules.get("apart_as") or "")) or not parts(str(rules["apart_as"])):
        out.append("company.yaml apart_as: a line that asks to be left to oneself")
    return out + [f"company.yaml {k}: needs a whole number of at least 1" for k in ("minutes", "lasts", "hushes_kept") if type(rules.get(k)) is not int or rules[k] < 1]
