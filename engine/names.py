"""(f412) The people's names and pronouns, kept as they were given. A night's three runs wrote one companion's name six ways (Zurra as
Zorra, Zumra, Zerra, Zwra; Thavathiel's family name as Liaror ten times; Lookie Doodleflick as Dodgeflick), and a woman who fought beside
the player became 'he' in the middle of fights, and 'grips their sword hilt' in her gestures.

Two mends, made in place, without asking the model again:
- a NAME the model was told, written wrong: every name an answer may use is in its request, so a word in the answer that is not one of
  them, is no English word, and is one or two letters off a name in the request is that name (mend_answer, at the gateway);
- a PRONOUN for someone whose pronoun the game knows: a gesture's 'their' for a he or a she, and 'Odly lowers his blade' for a she
  (mend_pronouns, on the way to the screen, with the cast the scene keeps: set_cast)."""
from __future__ import annotations

import collections
import re

from engine import actor

REPAIRS: collections.Counter = collections.Counter()


def _pronoun_mended() -> None:
    """(f848) Counted where the screen's gate counts: in its tally for a line on its way, else here."""
    from engine import hygiene
    t = hygiene.tally()
    if t is None:
        REPAIRS["pronoun"] += 1
    else:
        t["names:pronoun"] += 1
BY_TASK: collections.Counter = collections.Counter()     # (f587) names found written wrong, by task (A1 counts them), mend or no mend
CAP = re.compile(r"\b[A-Z][a-z]{3,}\b")
WORD = re.compile(r"\b[a-z]+\b")
_VOCAB: set[str] = set()


def vocab() -> set[str]:
    """Every word the game's own data files write in lower case (their YAML and their JSON): the ordinary words, so 'Wind' at the head
    of a sentence is never taken for the river Wend. Names are written capitalised there, so they are not in it. (f786) The files the
    data hash reads (storage/statehash.py game_data) and no other: a recording, a test case, a tool's file or a measurement decides
    no mend."""
    if not _VOCAB:
        from storage import statehash
        for p in statehash.game_data():
            try:
                _VOCAB.update(WORD.findall(p.read_text(encoding="utf-8")))
            except OSError:
                pass
    return _VOCAB


def _distance(a: str, b: str, most: int) -> int:
    """Edits (insert, delete, change, swap two neighbours) between a and b, or most + 1 once it is past most."""
    if abs(len(a) - len(b)) > most:
        return most + 1
    prev2, prev = None, list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i] + [0] * len(b)
        for j, cb in enumerate(b, 1):
            cur[j] = min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb))
            if prev2 is not None and i > 1 and j > 1 and ca == b[j - 2] and a[i - 2] == cb:
                cur[j] = min(cur[j], prev2[j - 2] + 1)
        if min(cur) > most:
            return most + 1
        prev2, prev = prev, cur
    return prev[-1]


def known_names(request: str) -> set[str]:
    """The names in a request: capitalised words that never appear there in lower case (so not 'The' or 'Rain'), and at least once in
    the middle of a sentence (so not an instruction's first word, 'Describe' or 'Respond')."""
    lower = set(WORD.findall(request))
    out = set()
    for m in CAP.finditer(request):
        w = m.group(0)
        if w in out or w.lower() in lower:
            continue
        before = request[:m.start()].rstrip(" \t")
        if before and before[-1] not in ".!?\n\"":                    # after a label's colon is a name's place too ('SPEAKERS: Zurra')
            out.add(w)
    return out


def near_miss(word: str, known: set[str], plain: set[str]) -> str:
    """The known name this word is a misspelling of, or ''. Not a word the request or answer uses in lower case (an ordinary word at the
    head of a sentence), not one that only adds to or cuts the end of a name (Lanterns, Parth's), and the first letter the same."""
    if word in known or word.lower() in plain or word.lower() in vocab():
        return ""
    best, hits = "", 0
    for k in known:
        if k[0] != word[0] or k.startswith(word) or word.startswith(k):
            continue
        most = 1 if len(k) <= 6 else 2
        if _distance(word.lower(), k.lower(), most) <= most:
            best, hits = k, hits + 1
    return best if hits == 1 else ""                                   # two names it could be: leave it


def mend_text(text: str, known: set[str], plain: set[str]) -> str:
    out = text
    for w in set(CAP.findall(text)):
        k = near_miss(w, known, plain)
        if k:
            out = re.sub(rf"\b{w}\b", k, out)
            REPAIRS["name"] += 1
    return out


def mend_answer(value, request: str) -> None:
    """A model's answer, its prose fields mended in place: a name it was told, written wrong, written right."""
    from engine import hygiene
    known = known_names(request)
    if not known or value is None:
        return
    plain = set(WORD.findall(request))

    def walk(v) -> None:
        for key in list(getattr(type(v), "model_fields", {}) or {}):
            x = getattr(v, key, None)
            if isinstance(x, str) and key in hygiene.PROSE:
                setattr(v, key, mend_text(x, known, plain | set(WORD.findall(x))))
            elif isinstance(x, list):
                for j, y in enumerate(x):
                    if isinstance(y, str) and key in hygiene.PROSE:
                        x[j] = mend_text(y, known, plain | set(WORD.findall(y)))
                    elif hasattr(y, "model_fields"):
                        walk(y)
            elif hasattr(x, "model_fields"):
                walk(x)
    walk(value)


# ---------- pronouns ----------

POSSESSIVE = {"he": "his", "she": "her"}
SELF = {"he": "himself", "she": "herself"}
OTHERS = {"is", "was", "asks", "tells", "gives", "shows", "hands", "offers", "lets", "helps", "watches", "sees", "follows", "meets", "thanks",
          "takes", "calls", "names", "wants", "needs", "likes", "misses", "loves", "hates", "knows", "finds", "leaves", "joins", "pays"}


def cap_first(text: str) -> str:
    """(f420) The first letter made a capital and nothing else touched: str.capitalize() wrote 'Albert bain' and 'The guard captain of
    riverhaven'."""
    return text[:1].upper() + text[1:] if text else text


def set_cast(cast: dict[str, str]) -> None:
    """The companions' pronouns, by first name, set by the scene each turn: those who are he or she (they needs no mending)."""
    actor.caches().cast = {k: v for k, v in cast.items() if k and v in ("he", "she")}


def cast() -> dict[str, str]:
    return dict(actor.caches().cast)


def gesture(text: str, pronoun: str) -> str:
    """A gesture is the speaker's own: 'their' and 'themselves' in it are theirs, said with their pronoun when it is he or she."""
    if pronoun not in POSSESSIVE or not text:
        return text
    out = re.sub(r"\btheir\b", POSSESSIVE[pronoun], text)
    out = re.sub(r"\bthemsel(?:f|ves)\b", SELF[pronoun], out)
    if out != text:
        _pronoun_mended()
    return out


def mend_pronouns(text: str) -> str:
    """'Odly lowers his blade' for a she: the possessive right after the subject's own verb is the subject's. Only the unambiguous turns
    are mended: 'his' and 'himself' for a she, 'herself' for a he ('her' after a verb can be someone else: 'Bram pushes her back')."""
    known = actor.caches().cast
    if not known or not text:
        return text
    out = text
    for name, p in known.items():
        if name not in out:
            continue
        wrong = r"(?:his|himself)" if p == "she" else r"herself"
        pat = re.compile(rf"\b({re.escape(name)}(?: [A-Z][a-z]+)?) (\w+s) ({wrong})\b")

        def fix(m: re.Match) -> str:
            if m.group(2) in OTHERS:                                    # 'Odly was his sister', 'Odly asks his name': someone else's
                return m.group(0)
            w = m.group(3)
            right = SELF[p] if w.endswith("self") else POSSESSIVE[p]
            return f"{m.group(1)} {m.group(2)} {right}"
        new = pat.sub(fix, out)
        if new != out:
            _pronoun_mended()
            out = new
    return out


HERS = {"he": "she", "him": "her", "his": "her", "himself": "herself"}


def nobody_is_he(text: str, women: list[str], beasts: list[str]) -> str:
    """(f1160) A passage in which nobody is a he, with "he" and "his" made hers where only she can be meant: in a sentence that names her and no beast,
    or that names neither, after one that does; never of jaws or paws (combat.yaml beast_parts). Anything else is left as it was told."""
    from engine import combat
    alt = lambda ws: "|".join(sorted({re.escape(w) for w in ws if w}, key=len, reverse=True)) or "(?!)"
    her = re.compile(rf"\b(?:{alt([n for x in women for n in (x, x.split()[0])])})\b")
    beast, part = (re.compile(rf"\b(?:{alt(ws)})(?:'s|s|es)?\b", re.I) for ws in ([*beasts, *combat.RULES["beast_words"]], combat.RULES["beast_parts"]))
    if re.search(rf"\b(?:{alt(combat.RULES['man_words'])})\b", text, re.I):          # a he is told of, though he is none of those here
        return text
    out, on_her = [], False
    for s in re.split(r"(?<=[.!?])(?=\s)", text):
        hers, its = bool(her.search(s)), bool(beast.search(s))
        on_her = hers and not its or on_her and not hers and not its
        if on_her and not part.search(s) and '"' not in s:
            s = re.sub(r"\b[Hh](?:e|is|im|imself)\b", lambda m: cap_first(HERS[m[0].lower()]) if m[0][0].isupper() else HERS[m[0].lower()], s)
        out.append(s)
    return "".join(out)


def first_told(text: str, strangers: list[str]) -> str:
    """(f1189) A passage in which somebody is told of for the first time, as they are known by sight ("an armored woman", "the flour-dusted baker"):
    "the armored woman" is "an armored woman" where she is first named in it, and the rest is left. One known by the work alone ("the baker") is left too."""
    for label in strangers:
        art, _, known = label.partition(" ")
        looks, _, head = known.rpartition(" ")
        if art.lower() not in ("a", "an", "the") or not looks:
            continue
        said = rf"(?:[\w'-]+ ){{0,2}}{re.escape(head)}" if art.lower() != "the" else re.escape(known)      # "the broad woman" is her as well
        m = re.search(rf"\b(the) (?!(?:other|same|only|last|next|first|second)\b)({said})\b", text, re.I)
        if not m or re.search(rf"\b(?:an?|another|one) (?:[\w'-]+ ){{0,3}}(?:{re.escape(head)}|woman|man|figure|person|stranger)\b", text[:m.start()], re.I):
            continue
        a = "an" if m[2][0].lower() in "aeiou" else "a"
        text = text[:m.start()] + (cap_first(a) if m[1][0].isupper() else a) + text[m.end(1):]
    return text


actor.moved(__name__, {"CAST": "names.set_cast(cast) or names.cast()"})
