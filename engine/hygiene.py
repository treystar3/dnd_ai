"""(f391) The output gate: the machinery never shows in the story (data/rules/hygiene.yaml).

Two nights of play put the game's workings in front of the player: a reasoning fragment and a JSON brace at the end of a passage,
"mud_r_{road}", "silks_1827359406-bdcc-...", 'find_the_sinkhole', a literal "\\n", "The player pulls out...", and "my own shadow" in
the narrator's voice. problem() finds these in the prose fields of a model's answer, so the gateway sends it back with a reason and the
model writes it again; clean() mends whatever still reaches the screen, on every line the player sees, and counts what it mended
(REPAIRS) so a night's summary can say how much got through."""
from __future__ import annotations

import collections
import contextlib
import contextvars
import functools
import re
from pathlib import Path

import yaml
from core import yamlio

ROOT = Path(__file__).resolve().parent.parent
H = yamlio.safe_load((ROOT / "data" / "rules" / "hygiene.yaml").read_text(encoding="utf-8"))
PROSE = set(H["prose_fields"])
NARRATOR = set(H["narrator_tasks"])
REPAIRS: collections.Counter = collections.Counter()      # what clean() mended on the way to the screen, by kind
_TALLY: contextvars.ContextVar = contextvars.ContextVar("hygiene_tally", default=None)   # (f848) where a mend is counted, if not REPAIRS


def _count(kind: str) -> None:
    t = _TALLY.get()
    (REPAIRS if t is None else t)[kind] += 1


@contextlib.contextmanager
def tallied(into: collections.Counter):
    """(f848) The mends made in this block are counted in `into`, not REPAIRS: the console books a line's once it reaches the page."""
    token = _TALLY.set(into)
    try:
        yield into
    finally:
        _TALLY.reset(token)


def tally() -> collections.Counter | None:
    """(f848) Where a mend made now is counted: a line's own tally on its way to the page, or None for REPAIRS."""
    return _TALLY.get()


def book(tally: collections.Counter) -> None:
    """(f848) A line's mends, counted now that it reached the page; a name's in engine/names.py's own tally."""
    from engine import names
    for kind, n in tally.items():
        if kind.startswith("names:"):
            names.REPAIRS[kind[6:]] += n
        else:
            REPAIRS[kind] += n

JSON_BITS = re.compile(r'```|^\s*[\{\[]\s*"|"\s*,\s*"?[A-Za-z0-9_%]+"?\s*:\s|\{\s*"[A-Za-z_]+"\s*:|"\s*\}|\}\s*$|\}"\w')
PLACEHOLDER = re.compile(r"\{[A-Za-z_]+\}")
CODED = re.compile(r"\b[A-Za-z]+_[0-9a-f]{6,}(?:-[0-9a-f]+)*")             # silks_1827359406-bdcc-...
SNAKE = re.compile(r"(?<![#`/\w])[A-Za-z]+(?:_[A-Za-z0-9]+)+_*(?![\w{])")      # find_the_sinkhole, (f409) Right_Nickkelly (not #commands), (f431) window_pane_
# (f431) what got past both gates on the f425 night: "parchment,#her eyes", a passage cut off on "beside you,{", "]h1[", a line headed
# "REASON: ...", "kind: ambush, detail: 1 x ghost, creatures: ghost", '}"v1_0"'
STRAY = re.compile(r"(?<=[^\s#\w])#(?=[A-Za-z])|(?<=\s)#(?=\s)")
DANGLING = re.compile(r"[ \t]*[\{\[]+[ \t]*$|\]h\d+\[")
TEMPLATE = re.compile(r"<\|?/?(?:start_of_turn|end_of_turn|start_of_image|end_of_image|think|channel|message|im_start|im_end|eot_id|start_header_id|end_header_id|turn)\|?>|\|<channel>|<\|[a-z_]+\|>")   # (f527) the chat template's and the thinking's own tokens
LABEL = re.compile(r"(?m)^[ \t]*(?:REASON|NOTE|KIND|DETAIL|SCENE|TITLE|VERDICT|MEANING|SUMMARY|CREATURES|SPEECH|GESTURE)\s*:.*$")
FIELDS = re.compile(r"\b(?:kind|detail|creatures|check|meets_role|title|scene)\s*:\s*[^,.;\n]+(?:,\s*(?:kind|detail|creatures|check|meets_role|title|scene)"
                    r"\s*:\s*[^,.;\n]+)+")
TRAILING = re.compile(r"\b([A-Za-z]+)_(?![\w{])")                         # arches_
COMMAND = re.compile(r"(#[a-z]+(?:\s+[A-Za-z0-9_<>]+)?)")
PLAYER = re.compile(r"\b([Tt])he player(?!s)(?!\s+of\b)('s)?(\s+([A-Za-z]+))?")
QUOTED = re.compile(r'"[^"]*"|“[^”]*”'                                  # someone's words, or (f447) words written on a page:
                    r"|(?<![\w])'(?=\S)(?:[^']|'(?=\w))*?(?<=\S)'(?!\w)"      # in single quotes, its own apostrophes kept ('I'm done')
                    r"|‘(?:[^’]|’(?=\w))*’")
FIRST = re.compile(r"\b(I|[Mm]e|[Mm]y|[Mm]yself)\b")
_FS = H.get("first_person_senses") or {}
_words = lambda k: "|".join(map(re.escape, _FS.get(k) or ["(?!)"]))
MINE_OWN = re.compile(                                                     # (f693) "mine" is first person only as a possessive
    rf"\b(?i:{_words('mine_after')})[ \t]+(?:all[ \t]+)?mine\b|'s[ \t]+(?:all[ \t]+)?mine(?=[ \t]*(?:[^\w\s]|$))"
    rf"|(?:^|[.!?][ \t]+|\n)Mine[ \t]+(?:{_words('mine_opens')}|'s)\b")
RULER = re.compile(rf"\b(?:{_words('ruler_titles')})[ \t]+[A-Z][a-z]+[ \t]+I\b")     # (f693) King Harald I: a numeral
# (f404) "[h4_damage_implied/hidden_by_rules? No wait, use events only.]": the model's note to itself. A bracket that is not a blow's tag
# and has the marks of one: an underscore, a question, a slash, a broken tag (h4...), or four words or more.
NOTE = re.compile(r"[ \t]*\[(?!\s*h\d+\s*\])(?=[^\]\n]*(?:_|\?|/|\bh\d|(?:\S+\s+){3}\S))[^\]\n]{1,240}\]")
# (f449) A stage direction the model wrote into a line, a whole sentence in round brackets ("(Lammer looks toward the stranger.)" in a
# hire's speech on the owner's log), is taken out: what someone does is the gesture's, and the player never reads a script's brackets.
# An aside that is part of the sentence ("(as you asked)") is left alone: no capital at its start, no full stop at its end.
STAGE = re.compile(r"[ \t]*\([ \t]*[A-Z][^()\n]{2,200}?[.!?][ \t]*\)[ \t]*")
TO_BE = {"is": "are", "was": "were", "has": "have", "does": "do", "goes": "go"}
NOT_VERBS = {"as", "his", "this", "us", "was", "is", "has", "does", "goes", "always", "perhaps", "towards", "afterwards"}


def reason(kind: str) -> str:
    return H["reasons"].get(kind, "write it in plain words")


def prose_of(value, key: str = "") -> list[str]:
    """The prose the player reads inside an answer: the strings under the prose fields, however deep."""
    if hasattr(value, "model_dump"):
        value = value.model_dump()
    if isinstance(value, str):
        return [value] if key in PROSE else []
    if isinstance(value, dict):
        return [s for k, v in value.items() for s in prose_of(v, k)]
    if isinstance(value, (list, tuple)):
        return [s for v in value for s in prose_of(v, key)]
    return []


_SP = H.get("speech") or {}
_STIFF = re.compile(r"\b(?:" + "|".join(re.escape(w) for w in sorted(_SP.get("uncontracted", []), key=len, reverse=True)) + r")\b"
                    + r"(?=\s+(?!(?:" + "|".join(re.escape(w) for w in _SP.get("not_after", [])) + r")\b)[A-Za-z])", re.I) \
    if _SP.get("uncontracted") else None


def stiff_speech(text: str) -> list[str]:
    """(f714) The uncontracted pairs in one speaker's words when there are more of them than hygiene.yaml speech.most, else []."""
    found = [m.group(0) for m in _STIFF.finditer(text or "")] if _STIFF else []
    return found if len(found) > int(_SP.get("most", 1)) else []


def stiff_reason() -> str:
    return str(_SP.get("reason", ""))


def problem(task: str, value) -> tuple[str, str]:
    """(kind, what was found) for the first thing in this answer's prose that is the machinery's, or ('', '')."""
    for t in prose_of(value):
        if not t:
            continue
        i = t.find("\\")
        if i >= 0:                                          # (f837) any backslash: the gateway mends them first, so one here came round the mend
            return "escape", t[i:i + 2].strip() or "\\"
        m = CONTROL.search(t)                               # (f407) a stray escape in the model's JSON: "still\\but" read as backspace + "ut"
        if m:
            return "broken", t[max(0, m.start() - 12):m.start() + 12]
        for kind, pat in (("template", TEMPLATE), ("json", JSON_BITS), ("json", LABEL), ("json", FIELDS), ("json", DANGLING), ("placeholder", PLACEHOLDER), ("id", CODED),
                          ("id", SNAKE), ("id", TRAILING), ("note", NOTE), ("broken", STRAY)):
            m = pat.search(t)
            if m:
                return kind, m.group(0).strip()
        m = PLAYER.search(t)
        if m:
            return "player", m.group(0).split("'")[0].strip()
        if task in NARRATOR:
            said = QUOTED.sub(" ", t)
            m = FIRST.search(RULER.sub(" ", said)) or MINE_OWN.search(said)
            if m:
                return "first_person", m.group(0)
    return "", ""


def _base(verb: str) -> str:
    """'pulls' -> 'pull': a verb after 'the player', as it goes after 'you'."""
    v = verb.lower()
    if v in TO_BE:
        out = TO_BE[v]
    elif v.endswith("ies") and len(v) > 4:
        out = v[:-3] + "y"
    elif re.search(r"(ss|sh|ch|x|z|o)es$", v):
        out = v[:-2]
    elif v.endswith("s") and not v.endswith("ss") and v not in NOT_VERBS:
        out = v[:-1]
    else:
        out = v
    return out.capitalize() if verb[:1].isupper() else out


def second_person(text: str, whole: bool = False) -> str:
    """'The player pulls out their journal' -> 'You pull out their journal'. whole=True: the line is all about the player, so their,
    them and themselves are theirs too ('You pull out your journal')."""
    def one(m: re.Match) -> str:
        you = "You" if m.group(1) == "T" else "you"
        if m.group(2):
            return ("Your" if you == "You" else "your") + (m.group(3) or "")
        if m.group(4):
            return f"{you}{m.group(3)[:-len(m.group(4))]}{_base(m.group(4))}"
        return you
    out = PLAYER.sub(one, text or "")
    if whole:
        out = re.sub(r"\btheir\b", "your", out)
        out = re.sub(r"\bthemselves\b", "yourself", out)
        out = re.sub(r"\bthem\b", "you", out)
    return out


def unnote(text: str) -> str:
    """(f404) A story line without the model's notes to itself in square brackets; a blow's tag ([h1]) stays for its figure."""
    if not isinstance(text, str) or "[" not in text:
        return text
    t = NOTE.sub("", text)
    if t != text:
        _count("note")
        t = re.sub(r"[ \t]+([.,;:!?])", r"\1", t)
    return t


def unstage(text: str) -> str:
    """(f449) A story line without the model's stage directions: a whole sentence in round brackets is a script's, not a person's words.
    Counted in REPAIRS as 'stage'."""
    if not isinstance(text, str) or "(" not in text:
        return text
    t = STAGE.sub(" ", text)
    if t != text:
        _count("stage")
        t = re.sub(r"[ \t]{2,}", " ", t)
        t = re.sub(r"[ \t]+\n|\n[ \t]+", "\n", t)
        t = re.sub(r"\n{3,}", "\n\n", t).strip(" \t")
        t = re.sub(r"[ \t]+([.,;:!?])", r"\1", t)
    return t


def clean(text: str, story: bool = False) -> str:
    """The line as the player should see it: escapes made real, a JSON tail cut off, codes and placeholders made words, 'the player'
    made 'you'. What was mended is counted in REPAIRS. (f837) story=True: a line of the story's own, narration or speech, keeps no
    backslash at all; the game's notes keep a file's path as it is written."""
    if not isinstance(text, str) or not text:
        return text
    t = text
    if "\r" in t:                                         # (f424) a carriage return is a space, before the control characters go: 'the\rgate' was 'thegate'
        t = re.sub(r"\r\n?", lambda m: "\n" if m.group(0) == "\r\n" else " ", t)
        _count("escape")
    if CONTROL.search(t):                                   # (f407) never a box on the page: "still\x08ut" was shown as "still\u25a1ut"
        t = re.sub(r"[ \t]*([\x08\x0c])", lambda m: EATEN[m.group(1)], t)
        t = CONTROL.sub("", t)
        _count("broken")
    if "\\n" in t:
        t = t.replace("\\n", "\n")
        _count("escape")
    if "\\" in t:                                          # (f411) a stray backslash before punctuation: "iron shears.\, nearby"
        t2 = _unescaped(t) if story else re.sub(r"\\+(?=[\s,.;:!?'\"]|$)", "", t)
        if t2 != t:
            _count("escape")
            t = t2
    for pat, rep, kind in ((LABEL, "", "json"), (FIELDS, "", "json"), (DANGLING, "", "json"), (STRAY, " ", "broken")):    # (f431)
        t2 = pat.sub(rep, t)
        if t2 != t:
            _count(kind)
            t = t2
    lead = re.match(r'^\s*\{\s*"[A-Za-z_]+"\s*:\s*"', t)
    if lead:
        t = t[lead.end():]
        _count("json")
    tail = re.search(r'"\s*,?\s*$', t)
    if tail and (t.count('"') + t.count("“") + t.count("”")) % 2 == 1 and tail.start() > 0:   # (f688) a field's closing quote and comma left on the passage: 'doorframe.",'
        t = t[:tail.start()].rstrip()
        _count("json")
    m = JSON_BITS.search(t)
    if m and m.start() > 0:
        t = t[:m.start()].rstrip(' "\'\n,')
        _count("json")
    if "{" in t:
        t2 = PLACEHOLDER.sub("", re.sub(r"\b([A-Za-z]+)_\w*\{\w+\}", r"\1", t))
        if t2 != t:
            _count("placeholder")
            t = t2
    if "_" in t:
        parts = COMMAND.split(t)                          # a #command and what it takes are typed as they stand: '#goto trading_square'
        t2 = "".join(p if i % 2 else TRAILING.sub(r"\1", SNAKE.sub(lambda m: m.group(0).rstrip("_").replace("_", " "),
                                                                    CODED.sub(lambda m: m.group(0).split("_")[0], p)))
                     for i, p in enumerate(parts))
        if t2 != t:
            _count("id")
            t = t2
    if "player" in t:
        t2 = second_person(t)
        if t2 != t:
            _count("player")
            t = t2
    from engine import names                              # (f412) 'Odly lowers his blade' for a she
    t = names.mend_pronouns(t)
    if "{" in t or "}" in t:                              # (f431) a brace is never the story's: '}"v1_0"' left in a passage
        t = re.sub(r'[{}]+(?:"[\w.]{0,24}")?', "", t)
        _count("json")
    if t != text:
        t = re.sub(r"[ \t]{2,}", " ", t).replace(" .", ".").replace(" ,", ",")
        t = re.sub(r"(?<!\.)\.\s?\.(?!\.)", ".", t)          # (f431) a cut field run leaves "ghost.. It"
        if not text[:1].isspace():
            t = t.lstrip()
    return t


# (f396) The narrator writes no dashes: the owner's one exception to leaving the narrator's style alone. An em dash, an en dash, a
# double hyphen or a spaced hyphen between words is mended to the punctuation it stands for. Hyphenated words are left as they are.
DASH = re.compile(r"[ \t]*(?:\u2014|\u2013|--)[ \t]*|[ \t]+-[ \t]+")
RANGE = re.compile(r"(\d)\s*[\u2013\u2014]\s*(\d)")
CLOSING = "\"\u201d'\u2019)"
OPENING = "\"\u201c'\u2018("
GO_ON = {"and", "but", "or", "nor", "then", "yet", "so", "not", "until", "before", "after", "as", "like", "only", "just", "maybe",
         "perhaps", "if", "though", "although", "because", "while", "when", "where", "which", "who", "whose", "even", "still", "almost"}
BREAK_OFF = {"no", "wait", "never", "listen", "look", "forget", "nevermind"}     # (f403) a thought broken off: "I was going to... no"


def undash(text: str, count: bool = True) -> str:
    """The same passage without dashes: a dash that breaks off speech is an ellipsis, one that opens a line is dropped, a pair around an
    aside are commas, one before 'and', 'but', 'then' and the like is a comma, and one before the rest of a thought is a colon (or a
    comma, when the sentence has a colon already). (f403) In speech: a stammer ("I-I") and a thought broken off ("I was going to- no")
    are an ellipsis. (f620) count=False: a line the engine wrote, which is no repair of what a model wrote (REPAIRS is the night's
    measure of that)."""
    if not isinstance(text, str) or not text or not ("\u2014" in text or "\u2013" in text or "--" in text or " - " in text or "\t-" in text):
        return text
    t = RANGE.sub(r"\1 to \2", text)
    out, i, cap = [], 0, False
    matches = list(DASH.finditer(t))
    for n, m in enumerate(matches):
        before, after = t[:m.start()], t[m.end():]
        piece = t[i:m.start()]
        out.append(piece[:1].upper() + piece[1:] if cap else piece)
        i, cap = m.end(), False
        prev = before.rstrip(" \t")
        nxt = after.lstrip(" \t")
        start = max(before.rfind(c) for c in ".!?\n")             # the sentence this dash is in
        end = min([x for x in (after.find(c) for c in ".!?\n") if x >= 0] or [len(after)])
        sentence_has = sum(1 for x in matches if start < x.start() < m.end() + end and x is not m)
        if not prev or prev[-1] in OPENING or prev.endswith("\n"):
            rep, cap = "", True                                   # a dash that opens a line or a quotation
        elif not nxt or nxt[0] in CLOSING or nxt[0] == "\n":
            rep = "..."                                           # a word broken off: "But I-"
        elif nxt[0] in ".,;:!?":
            rep = ""
        elif sentence_has:
            rep = ", "                                            # a pair around an aside
        elif (re.search(r"([A-Za-z']+)$", prev) or [None, ""])[1].lower() == (re.match(r"[A-Za-z']+", nxt) or [""])[0].lower() \
                or (re.match(r"[A-Za-z']+", nxt) or [""])[0].lower() in BREAK_OFF:
            rep = "... "                                          # a stammer, or a thought broken off
        elif (re.match(r"[A-Za-z']+", nxt) or [""])[0].lower() in GO_ON or ":" in t[start + 1:m.start()] + after[:end]:
            rep = ", "
        else:
            rep = ": "
        out.append(rep)
    out.append(t[i:][:1].upper() + t[i:][1:] if cap else t[i:])
    s = "".join(out)
    s = re.sub(r"\s+([,;:])", r"\1", s)
    s = re.sub(r"([,;:])\s*([,;:.!?])", r"\2", s)
    s = re.sub(r"\.\.\.\s*([.,])", "...", s)
    s = re.sub(r"[ \t]{2,}", " ", s)
    if s != text and count:
        _count("dash")
    return s


LONE_BREAK = re.compile(r"(?<!\n)[ \t]*\n[ \t]*(?!\n)")
CONTROL = re.compile(r"[\x00-\x08\x0b-\x1f\x7f-\x9f]")
EATEN = {"\x08": " b", "\x0c": " f"}          # the letter a JSON escape swallowed (\b, \f) put back, when the model was not asked again


def unwrap(text: str) -> str:
    """(f407) The model's prose without line breaks of its own inside a paragraph: a paragraph is what a blank line ends. A night's play had
    Maren's arrival come back broken after nearly every clause, and every break shown as a paragraph of its own."""
    if not isinstance(text, str) or "\n" not in text:
        return text
    t = LONE_BREAK.sub(" ", text)
    if t != text:
        _count("wrap")
    return t


def _each_prose(value, mend) -> None:
    """An answer from the model, each string of its prose fields put through mend, in place: the one walk the dash mend and the
    escape mend share (f837), so the two never differ in what they reach."""
    if value is None:
        return
    for key in list(getattr(type(value), "model_fields", {}) or {}):
        v = getattr(value, key, None)
        if isinstance(v, str) and key in PROSE:
            setattr(value, key, mend(v))
        elif isinstance(v, list):
            for j, x in enumerate(v):
                if isinstance(x, str) and key in PROSE:
                    v[j] = mend(x)
                elif hasattr(x, "model_fields"):
                    _each_prose(x, mend)
        elif hasattr(v, "model_fields"):
            _each_prose(v, mend)


def undash_answer(task: str, value) -> None:
    """(f396) An answer from the model, mended in place: its prose fields carry no dashes. (f403) Every task's, speech and gestures too:
    the narrator was held to it and the people it voices were not, and their dashes showed as often as the narrator's had."""
    _each_prose(value, lambda s: undash(unwrap(s)))


# (f837) An escape the model wrote as characters is what it stood for: a unicode escape its character (first, so a written dash meets
# the dash mend), n a break; r and t only before no lowercase letter; between two letters a space, never two words joined; else nothing.
UNICODE = re.compile(r"\\+u([dD][89abAB][0-9a-fA-F]{2})\\+u([dD][c-fC-F][0-9a-fA-F]{2})|\\+u([0-9a-fA-F]{4})")
ESCAPED = re.compile(r"(?P<br>[ \t]*\\+(?:r\\+n|n|r(?![a-z])))|(?P<tab>[ \t]*\\+t(?![a-z])[ \t]*)"
                     r"|(?P<gap>(?<=[^\W\d_])\\+(?=[^\W\d_]))|\\+")


def _character(m: re.Match) -> str:
    if m.group(1):
        return chr(0x10000 + ((int(m.group(1), 16) - 0xD800) << 10) + (int(m.group(2), 16) - 0xDC00))
    c = chr(int(m.group(3), 16))
    if "\ud800" <= c <= "\udfff":
        return ""                                     # half a pair is no character
    return "\n" if c == "\n" else " " if c == "\t" else "" if CONTROL.match(c) else c


def _unescaped(text: str) -> str:
    t = UNICODE.sub(_character, text)
    t = ESCAPED.sub(lambda m: "\n" if m.group("br") else " " if m.group("tab") or m.group("gap") else "", t)
    return re.sub(r"[ \t]+\n", "\n", re.sub(r"(?<=\S)[ \t]{2,}", " ", t))


def unescape(text: str) -> str:
    """(f837) A passage without the escapes the model wrote into it: each is what it stood for, and no backslash is left. Counted by
    the gateway on an answer it takes (REPAIRS 'backslash'), as a dash is."""
    if not isinstance(text, str) or "\\" not in text:
        return text
    return _unescaped(text)


def unescape_answer(task: str, value) -> None:
    """(f837) An answer from the model, mended in place: its prose fields carry no backslash, over the fields the dash mend walks."""
    _each_prose(value, lambda s: unescape(s))


# (f920) Words that make a joined word the game's own however it is written; read from the file, since engine/situations.py imports this.
MACHINERY = frozenset(str(w).lower() for w in yamlio.safe_load((ROOT / "data" / "rules" / "situations.yaml").read_text(encoding="utf-8"))
                      .get("machinery_words") or ())


def machinery_form(word: str) -> bool:
    """(f920) A joined word whose own form is a code's, not words run together: one holding a digit, one in capitals, one with a part of
    one letter that is no word ('mud_r_road', 'x_y_z'; 'a' and 'i' are words inside a run, never at its end: 'wolf_a' is a tag), or one
    holding a machinery word. The one rule of form for the gate's mend and for a situation's label (engine/situations.py plain)."""
    w = word.strip("_")
    parts = w.lower().split("_")
    return (any(c.isdigit() for c in w) or w.isupper() or bool(MACHINERY & set(parts))
            or any(len(p) == 1 and (p not in ("a", "i") or k == len(parts) - 1) for k, p in enumerate(parts)))


def field_names(schema) -> frozenset:
    """(f920) Every field name of an answer's contract, lowercased, at any depth: its nested models, and lists, unions and optionals of
    them. One of them in the prose is the answer's own machinery, though the request never names it."""
    import typing
    names, seen, todo = set(), set(), [schema]
    while todo:
        t = todo.pop()
        fields = getattr(t, "model_fields", None) if isinstance(t, type) else None
        if isinstance(fields, dict):
            if t not in seen:
                seen.add(t)
                for name, f in fields.items():
                    names |= {n.lower() for n in (name, getattr(f, "alias", None)) if n}
                    todo.append(f.annotation)
        else:
            todo.extend(typing.get_args(t))
    return frozenset(names)


# (f920's review) every module holding a record class with a joined field; gate_mends_920_test fails on one left out
RECORDS = ("core.models", "core.rules", "engine.action_contracts", "engine.action_planner", "engine.actions", "engine.actor",
           "engine.battlefield", "engine.combat", "engine.damage", "engine.deed_marks", "engine.domain_events", "engine.effects",
           "engine.enchanting", "engine.ferry_order", "engine.folio_seal", "engine.intent_audit", "engine.interpreter_context",
           "engine.inventory", "engine.items", "engine.notes", "engine.object_work", "engine.observation_answers",
           "engine.operation", "engine.outcome_prose", "engine.owned", "engine.party_director", "engine.passage_facts",
           "engine.physical_placement", "engine.pools", "engine.registered_opening", "engine.reply", "engine.shared_support",
           "engine.trail_writer", "engine.truth", "engine.typed_trade", "engine.ways", "llm.action_occurrences",
           "llm.action_reading", "llm.backend", "llm.contracts", "llm.contrast_reader", "llm.declaration_graph",
           "llm.deed_reading", "llm.observation_reading", "llm.offer_verification", "llm.outcome_reader",
           "llm.route_policy_reader", "llm.support_axis", "llm.support_reader", "npc.models", "scenes.agreement_reader",
           "scenes.camp_actions", "scenes.checkout_choice", "scenes.combat_scene", "scenes.compound_routing",
           "scenes.compound_turn", "scenes.contract_dialogue", "scenes.contract_turn", "scenes.custody_give",
           "scenes.custody_return", "scenes.inference_trial", "scenes.inventory_actions", "scenes.investigation",
           "scenes.local_journey", "scenes.material_declaration", "scenes.object_inspection", "scenes.part_actions",
           "scenes.physical_request", "scenes.placement_pilot", "scenes.placement_reading", "scenes.purchase_declaration",
           "scenes.purchase_proposal", "scenes.purchase_reference", "scenes.purchase_terms", "scenes.quest_handover",
           "scenes.road_reading", "scenes.route_policy", "scenes.rule_offers", "scenes.shop_actions", "scenes.support_actions",
           "scenes.support_inference", "scenes.trade_narration", "scenes.typed_market", "scenes.witness_confidence",
           "scenes.witness_publication", "scenes.work_barter", "services.fight", "storage.campaign", "storage.worldrow",
           "ui.gui.bridge", "ui.gui.handoff", "ui.gui.phone", "world.loader")


@functools.cache
def game_fields() -> frozenset:
    """(f920's review) Every joined field name of the game's record classes (RECORDS), lowercased, read once: 'max_hp' in prose is the
    game's machinery whether or not this request names it."""
    import importlib, inspect
    try:
        from annotationlib import Format, get_annotations
        notes = lambda c: get_annotations(c, format=Format.FORWARDREF)
    except ImportError:                                        # (f920) before Python 3.14
        notes = lambda c: c.__dict__.get("__annotations__", {})
    names = set()
    for module in RECORDS:
        for c in vars(importlib.import_module(module)).values():
            if inspect.isclass(c) and c.__module__ == module:
                names |= {n.lower() for n in notes(c)} | field_names(c)
    return frozenset(n for n in names if "_" in n.strip("_"))


def _keyed(word: str, given: str) -> bool:
    """(f920) The word stands in the request as a key: '"word":' anywhere, or 'word:' opening a line or after '{' or ','."""
    w = re.escape(word)
    return bool(given) and re.search(rf'"{w}"\s*:|(?:^|[{{,])[ \t]*{w}[ \t]*:', given, re.I | re.M) is not None


def _kept(word: str, fields=frozenset(), given: str = "") -> bool:
    """(f920) A joined word that is the game's, left as written for the gate to refuse: a code's form (machinery_form), or, joined, a
    field of the answer's own contract or of the game's records, or a key of its request (one word alone, 'to' or 'text', is a word)."""
    w = word.strip("_")
    return machinery_form(w) or ("_" in w and (w.lower() in fields or w.lower() in game_fields() or _keyed(w, given)))


def _as_given(words: str, given: str) -> str:
    """(f920) Joined words the request writes as a name ('Osnard Vell' for osnard_vell), written as it writes them: a run of the same
    words, its first and last capitalised and not all in capitals (a heading's), and a whole name: no capitalised word directly before
    or after it ('the_old' takes nothing from 'The Old Mill')."""
    if " " not in words or not given:
        return words
    run = re.compile(r"(?<![A-Za-z0-9_])" + r"[ \t]+".join(map(re.escape, words.split())) + r"(?![A-Za-z0-9_])", re.I)
    for m in run.finditer(given):
        said = m.group(0).split()
        if not (said[0][:1].isupper() and said[-1][:1].isupper()) or "".join(said).isupper():
            continue
        before = re.search(r"([A-Za-z']+)[ \t]+$", given[max(0, m.start() - 60):m.start()])
        if (before and before.group(1)[:1].isupper()) or re.match(r"[ \t]+[A-Z]", given[m.end():m.end() + 8]):
            continue
        return " ".join(said)
    return words


BRACED = re.compile(r"\{[^{}\n]*\}|\[[^\[\]\n]*\]")     # (f920) a placeholder or a cited id: never mended, the gate reads it
OPENS = re.compile(r"(?<![A-Za-z0-9_])_+(?=[A-Za-z])")     # (f920) an underscore opening a word: markdown emphasis begun ('_softly')


def _unjoined(t: str, given: str, fields) -> str:
    coded = [m.span() for pat in (CODED, BRACED) for m in pat.finditer(t)]
    opened = [m.start() for m in OPENS.finditer(t)]
    found = [(m, _as_given(m.group(0).rstrip("_").replace("_", " "), given)) for m in SNAKE.finditer(t)]
    joined = [m.span() for m, _ in found]
    found += [(m, m.group(1)) for m in TRAILING.finditer(t) if not any(a < m.end() and m.start() < b for a, b in joined)]
    out, at = [], 0
    for m, words in sorted(found, key=lambda f: f[0].start()):
        if any(a < m.end() and m.start() < b for a, b in coded) or _kept(m.group(0), fields, given):
            continue                                       # nothing inside a code is mended
        if m.group(0).endswith("_") and any(o < m.start() for o in opened):
            continue                                       # (f920) the close of an emphasis is never half mended into '_soft words'
        out += [t[at:m.start()], words]
        at = m.end()
    return "".join(out) + t[at:]


def loose_underscore(text: str) -> str:
    """(f920) An underscore the gate neither mends nor names, or '': markdown emphasis ('_softly_', '__so__'), one opening a word or
    standing alone. A word joined with one or ending on one, or a code, is the gate's: mended there, or refused with its reason."""
    if not isinstance(text, str) or "_" not in text:
        return ""
    held = [m.span() for pat in (SNAKE, TRAILING, CODED) for m in pat.finditer(text)]
    for i, c in enumerate(text):
        if c == "_" and not any(a <= i < b for a, b in held):
            return text[max(0, i - 12):i + 12]
    return ""


def unjoin(text: str, given: str = "", fields=frozenset()) -> str:
    """(f920) A line with each word the model joined with an underscore written as words, as clean() writes it, or as the request
    (given) writes them when it writes them as a name; a #command, a code, a word before a placeholder and what _kept keeps (a code's
    form, one of the contract's field names, a key of the request) are left as written."""
    if not isinstance(text, str) or "_" not in text:
        return text
    parts = COMMAND.split(text)
    return "".join(p if i % 2 else _unjoined(p, given, fields) for i, p in enumerate(parts))


def unjoin_answer(task: str, value, given: str = "", fields=frozenset()) -> None:
    """(f920) An answer from the model, mended in place over the fields the dash and escape mends walk: a joined word never costs it."""
    _each_prose(value, lambda s: unjoin(s, given, fields))


def count_mends(kind: str, before, after) -> None:
    """(f920) A taken answer's mends of one kind, counted as clean() counts its own: one for each prose string the mend changed."""
    if before is not after:
        for a, b in zip(prose_of(before), prose_of(after)):
            if a != b:
                _count(kind)


def problems() -> list[str]:
    bad = []
    if not (H.get("phantom") or {}).get("reason") or not (H.get("phantom") or {}).get("before"):          # (f701)
        bad.append("hygiene.yaml: needs phantom.reason and phantom.before")
    for k in ("mine_after", "mine_opens", "ruler_titles"):                    # (f693)
        if not (H.get("first_person_senses") or {}).get(k):
            bad.append(f"hygiene.yaml: needs first_person_senses.{k}")
    if not (_SP.get("uncontracted") and isinstance(_SP.get("most"), int) and _SP.get("reason")):          # (f714)
        bad.append("hygiene.yaml: needs speech.uncontracted, speech.most and speech.reason")
    for k in ("prose_fields", "narrator_tasks", "reasons"):
        if not H.get(k):
            bad.append(f"hygiene.yaml: needs {k}")
    for kind in ("json", "placeholder", "id", "escape", "player", "first_person", "note", "broken"):
        if kind not in (H.get("reasons") or {}):
            bad.append(f"hygiene.yaml: needs a reason for {kind}")
    return bad
