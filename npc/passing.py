"""(f1033) What passes between a person and "you" in a passage (npc/voiced.py): the things an action puts with you or takes from you.
Each is given by the noun it is called by, and the passage's own list says which may (data/rules/voiced.yaml
passing.on_the_spot): so a verb nobody thought of still names a thing that is not on it. Reads only the text; the lists are the table's."""
from __future__ import annotations

import re

THINGS = {"a", "an", "the", "his", "her", "their", "its", "my", "your", "our", "some", "one", "two", "three", "another", "any", "this", "that", "these", "those", "both"}
ALONE = {"this", "that", "these", "those", "some", "one", "both", "another", "two", "three"}      # these stand for a thing by themselves
PLACES = {"in", "into", "on", "onto", "at", "by", "from", "under", "over", "behind", "beside", "near", "nearer", "for", "to", "toward", "towards", "off", "across", "along",
          "above", "below", "beneath", "inside", "within", "round", "around", "against", "before", "past", "between", "through", "next", "like", "without", "until"}
TOWARDS = {"to", "toward", "towards", "into", "onto", "on", "over", "across"}
WITH_YOU = PLACES - {"behind", "like", "without", "past", "above", "until"} | {"of", "with"}
OTHERS = {"he", "she", "they", "i", "we", "you", "him", "me", "us", "himself", "herself", "themselves", "itself", "yourself", "and", "or", "not", "to", "is", "are", "it", "them", "there", "there's", "i've", "i'll", "where", "what", "who",
          "if", "as", "so", "when", "while", "than", "because", "but", "since", "can", "could", "may", "out", "up", "down", "back", "away", "aside"}
_DOING = re.compile(r"\w{2}(?:(?<!th)(?<!str)ing|ed)$")      # "holding", "stopped": no thing, where "something" is one
_A = "|".join(sorted(THINGS))
_CLAUSE = re.compile(rf"\s*[,;:]\s*(?!(?:{_A})\b)(?:(?:and|but|then)\s+)*|\s+(?:and|but|or)\s+(?!(?:{_A})\b)(?:then\s+)?"
                     rf"|\s+(?:then|while|as|before|after|until|so|because|which|when|who)\s+(?=\w+(?:'\w+)?\s+\w)"
                     rf"|\s+to\s+(?!(?:{_A}|you|yours|him|them|it|me|us|where|one)\b)", re.I)


def _T() -> dict:
    from npc import voiced
    return voiced.V["passing"]


def one(word: str) -> str:
    """A word as it counts: no possessive, the plural as the single thing."""
    w = re.sub(r"'s?$", "", word.lower())
    for end, single in (("ies", "y"), ("ves", "f"), ("ches", "ch"), ("shes", "sh"), ("xes", "x"), ("sses", "ss")):
        if len(w) > 4 and w.endswith(end):
            return w[:-len(end)] + single
    return w[:-1] if len(w) > 3 and w.endswith("s") and not w.endswith("ss") else w


def head(thing: str) -> str:
    """The word a thing is called by: "a sack of flour" is a sack, "a room for the night" a room."""
    said = re.split(r"\s+(?:of|for|from|with|to|on|in|at|by|under|that|which|who)\b", " ".join(thing.lower().split()).strip(" .,;"))[0].split()
    return one(said[-1]) if said else ""


def _tokens(clause: str) -> list[str]:
    """The words in small letters, the proper names left out: "Kit's hand" is their hand, and "Kit's holding" what they do."""
    known, said, out = THINGS | PLACES | OTHERS | {"your", "with", "of"}, re.findall(r"[A-Za-z]+(?:[-'][A-Za-z]+)*", clause), []
    for w, after in zip(said, [*said[1:], ""]):
        if not w[:1].isupper() or w.lower() in known:
            out.append(w.lower())
        elif w.endswith("'s") and w[:-2].lower() not in known and not (after.lower() in known | set(_T()["idle"]) or _DOING.search(after)):
            out.append("their")
    return out


def _things(words: list[str]) -> tuple[list[str], list[str]]:
    """(the things a clause takes hold of, those it only says a place by), each by its noun; "it" stays "it"."""
    idle, held, placed = set(_T()["idle"]), [], []
    ends = PLACES | THINGS | OTHERS | idle | {"of", "with"}
    place = after_verb = by = False                             # by: the last thing only said a place
    i = 0
    while i < len(words):
        w = words[i]
        i += 1
        if w in ("it", "them"):
            (placed if place else held).append("it")
            place = after_verb = False
        elif w in ("of", "with"):
            place, after_verb = w == "of" and by, True          # a bowl of what, a cup with what in it: the thing's own
        elif w in PLACES and not (w in ("over", "across") and i > 1 and words[i - 2] in _T()["slides"]):      # "hands over the key"
            place, after_verb = True, False
        elif w in idle or w in OTHERS or w in PLACES or w.endswith("ly"):
            pass                                                # "reaches over" takes hold of nothing
        elif w in THINGS or place or after_verb and not _DOING.search(w):
            first, run = i == 1, [] if w in THINGS else [w]
            while i < len(words) and words[i] not in ends and not words[i].endswith("ly") and not (run and (_DOING.search(words[i]) or words[i] in _T()["goes"])):
                run.append(words[i])
                i += 1
                if first and len(run) > 1 and run[-1].endswith("s"):      # "the baker hands ...": who does it, and the verb
                    break
            if first and len(run) > 1 and run[-1].endswith("s"):
                after_verb = True
                continue
            named = [x for x in run if x not in _T()["like"]]           # "her fingers heavy on your hand", "a small, crooked nod"
            if named or not run and w in ALONE and words[max(i - 2, 0)] != "or":      # "a pace or two"
                (placed if place else held).append(one(named[-1]) if named else w)
            place, after_verb, by = False, False, place
        else:
            after_verb = True                                   # the verb: what follows bare is its object ("slides coins across")
    return held, placed


def _done(w: list[str]) -> set[str]:
    """What is done in a clause: its first word past whoever does it, and any "-ing". "Her eyes" and "a box of dry matches" are things."""
    at = next((i for i, x in enumerate(w) if x not in OTHERS | set(_T()["idle"]) and not x.endswith("ly")), len(w))
    if at < len(w) and w[at] in THINGS:                         # "her fingers brush", "the old baker notices"
        at = at + 2 if w[at + 1:at + 2] and w[at + 1].endswith("s") else next((i for i in range(at + 2, len(w)) if w[i].endswith("s")), len(w))
    return {*w[at:at + 1], *(x for x in w if x.endswith("ing"))}


def _own_place(clause: str, sentence: str) -> bool:
    """Whether a thing held in this clause is held where it is for themselves, by the clause or by what follows on it directly."""
    after = sentence[sentence.find(clause) + len(clause):]
    clause = re.split(r"\s+(?:and|while|as)\s+(?:the|an?|his|her|their)\s+(?:\w+\s+)?\w+s\b", clause)[0]      # (f1125) "and the boy leans over the fire" is the boy's
    return bool(re.search(_T()["own_place"], clause, re.I) or re.match(rf"\s*,?\s*(?:{_T()['own_place']})", after, re.I))


def _with_you(clause: str, sentence: str, left: bool = False, told: bool = False) -> list[str]:
    """The things this clause puts with you, or takes of yours. (f1106) What is held near you is theirs still, unless what comes after says that
    it `left` their hand, or they have `told` you to take it."""
    T, w = _T(), _tokens(clause)
    out, aims = [], bool(set(w) & set(T["aims"]))
    looks = bool(re.search(rf"\byou (?:to|can|could|may) (?:{'|'.join(T['looks'])})\b", sentence, re.I))
    showing = bool(set(w) & set(T["shows"])) or looks and bool(set(w) & set(T["lifts"]))
    holds = bool({"hold", "holds", "holding"} & set(w)) and "out" not in w
    if "you" in w and set(w[w.index("you") + 1:]) & set(T["gets"]):
        at = next(i for i, x in enumerate(w) if i > w.index("you") and x in T["gets"])
        out += _things(w[at:])[0]
    if (done := _done(w)) & set(T["stays"]) or done & set(T["touches"]) and not set(w) & TOWARDS:
        return out                                              # looked at, or touched and moved nowhere, a thing stays where it is
    for i, x in enumerate(w):
        before, after = w[i - 1] if i else "", w[i + 1:]
        if x == "you" and i and before not in WITH_YOU | THINGS | OTHERS - {"back", "over", "out", "up"} and not showing and after and after[0] not in T["gets"]:      # "hands you the key"
            out += _things([before, *after])[0]
        elif x == "your" and before not in WITH_YOU | PLACES and not aims and (run := _things(w[i:])[0]):     # "takes your purse"
            out.append(run[0])
        elif x in ("you", "yours", "your") and (before in WITH_YOU or left and before in T["held_by"]):
            if holds and before in T["held_by"] and not left:
                continue                                        # (f1100) "holds it upside down over your hand"
            if x == "your" and after and after[0] in T["not_with"] or before == "at" and x == "you" and aims:
                continue                                        # "out of your way"; "points the knife at you"
            if showing and before in ("to", "toward", "towards", "for") and (i < 2 or w[i - 2] != "over"):
                continue                                        # turned or held for a look
            part = one(w[i - 2]) if x == "your" and before == "of" and i > 1 and not refused(_things(w[i:])[0]) else ""      # "the set of your shoulders"
            out += [t for t in _things(w[:i - 1])[0] if t != part] or (["it"] if i > 1 and set(w[:i - 1]) <= {"is", "are", "which", "that"} else [])      # "..., which is for you"
        elif x == "yours":                                      # "the key is yours"
            out += _things(w[:i])[0]
    if not showing and not out and ({"hold", "holds", "holding"} & set(w) and re.search(r"\bout\b(?! of)", clause) and (left or not _own_place(clause, sentence))
                                    or re.search(rf"\b(?:{'|'.join(T['slides'])})\b(?:\s+(?:across|over)\b|.*\b(?:across|over)(?:\W*$|\s+(?:the|his|her|their) (?:\w+ )?(?:{'|'.join(T['boards'])})\b))", clause.lower())):
        out += _things(w)[0][:1]                                # over the counter is to whoever stands there
    elif told and not out and {"hold", "holds", "holding"} & set(w):
        out += _things(w)[0][:1]
    return out


def _named(pattern: str, held: list[str]) -> str:
    """(f1117) A pattern of the table with its {thing}: "it", or one of the things they hold, called by its name."""
    things = "|".join(re.escape(x) for x in held if x != "it") or "(?!)"
    return pattern.replace("{thing}", rf"(?:it|them|(?:the|this|that) (?:{things})s?)")


def _says_take(said: str, held: list[str]) -> bool:
    """(f1117) Whether they tell you to take what they hold, in a clause of its own."""
    take = re.compile(_named(_T()["says_take"], held), re.I)
    return any(take.fullmatch(" ".join(re.findall(r"[\w']+", c))) for c in re.split(r"[^\w\s']+|\b(?:and|then|but)\b", said.replace("’", "'")))


def _clauses(text: str) -> list[tuple[str, str]]:
    plain = re.sub(rf"\b({'|'.join(_T()['like'])}),(?= \w)", r"\1", " ".join((text or "").replace("’", "'").split()))      # "a small, heavy key"
    return [(c, s) for s in re.split(r"(?<=[.!?])\s+", plain) for c in _CLAUSE.split(s) if c.strip()]


def passed(action: str, gift: str = "", said: str = "") -> list[str]:
    """Every thing that passes between them and you in what they do, with what is `said` beside it. "it" is the thing the clause before took hold of; else the gift;
    else the nearest thing named before that; "it" when nothing says."""
    out, rows, packed = [], _clauses(action), set(_T()["packed"])
    held = [x for c, _ in rows for x in _things(_tokens(c))[0]]
    told, lets_go = _says_take(said, held), re.compile(_named(_T()["lets_go"], held), re.I)
    for n, (clause, sentence) in enumerate(rows):
        after = " ".join(dict.fromkeys([sentence[max(sentence.find(clause), 0):], *(s for _, s in rows[n + 1:n + 3])]))
        near = _with_you(clause, sentence, told or bool(lets_go.search(after)), told)
        for thing in near:
            out += _meant([c for c, _ in rows[:n]], head(gift)) if thing == "it" else [thing]
        wrapped = packed & set(_tokens(sentence if near or re.search(r"\bfor you\b", clause, re.I) else clause)) and re.search(r"\b(?:for|to|beside|with|under) you", clause, re.I)
        if wrapped or re.search(rf"\b(?:in|into|under|through) your (?:\w+ )?(?:{'|'.join(_T()['bags'])})\b", clause, re.I):
            out.append("something to take along")
    return list(dict.fromkeys(out))


def _meant(earlier: list[str], gift: str) -> list[str]:
    for clause in reversed(earlier):
        held, placed = _things(_tokens(clause))
        if named := [x for x in (held or placed) if x != "it"]:
            return named
        if gift:
            return [gift]
    return [gift or "it"]


def refused(things: list[str], *gifts: str) -> list[str]:
    """Those that may not pass: neither used on the spot, nor a measure of how near, nor among the gifts that were settled."""
    fine = {one(x) for x in (*_T()["on_the_spot"], *_T()["measures"])} | {head(g) for g in gifts if g}
    return [x for x in things if x not in fine]
