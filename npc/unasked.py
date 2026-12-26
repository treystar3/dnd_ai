"""(f1054) What a person present says of their own accord, written as one passage of words and movement (docs/design/87_maren_a_mentor.md,
data/rules/voiced.yaml unasked). The engine hands over a Moment: what has just happened, what bears on it, each thing they are to tell and
what they ask. The townspeople's second call (npc/voiced.py) writes it the way the sample exchanges are, their own where they are written
in data (npc/authored.py own_of). What it leaves out is asked for once more by name, and the second answer stands; the written lines are
for when no call answers.

A moment may come of a table's row (pick, moment): the start-up check holds each row to the words and the slots its engine gives
(table_problems). Nothing here writes: the scene keeps what was said (scenes/world.py remark)."""
from __future__ import annotations

import re
from dataclasses import dataclass

import config
from npc import voiced

U = voiced.V["unasked"]
ALONE = "words"                                      # the shape of words with nothing done beside them
SLOT = re.compile(r"(^|[.!?] )?\{(\w+)\}")           # and whether it opens a sentence


@dataclass(frozen=True)
class Tell:
    tell: str                                        # what they are to tell, as the request puts it
    says: tuple[str, ...] = ()                       # any one of these said aloud shows that it was told; none, it is not checked
    line: str = ""                                   # how they say it when no call has


@dataclass(frozen=True)
class Asks:
    id: str
    what: str
    keeps: str = ""                                  # what an answer to it tells
    line: str = ""


@dataclass(frozen=True)
class Moment:
    id: str
    happened: str
    around: str = ""
    know: tuple[str, ...] = ()                       # what they know that bears on it
    tells: tuple[Tell, ...] = ()
    asks: Asks | None = None
    mood: str = ""
    shape: tuple[str, ...] = ()                      # those it may take; none, one of the person's is dealt
    hands: tuple[str, ...] = ()                      # what passes from hand to hand in it, by the words for it: the engine has moved it


def _each(value) -> tuple:
    """What a table gives as one or as a list of them."""
    return tuple(value) if isinstance(value, (list, tuple)) else (value,) if value else ()


# ---------- a table's row

def pick(rows: list[dict], now: dict, said) -> dict | None:
    """The first row that was not said yet (`said`, their ids) and whose `when` is true of `now`, the words of this moment, with what it
    knows only while something is so left out while it is not."""
    row = next((r for r in rows if r["id"] not in said and holds(r, now, said)), None)
    return row and {**row, "know": [k if isinstance(k, str) else k["text"] for k in _each(row.get("know")) if isinstance(k, str) or holds(k, now, said)]}


def holds(row: dict, now: dict, said=()) -> bool:
    """Whether all a row's `when` asks is true of this moment. One with no `when` always holds."""
    return all(_holds(word, want, now, said) for word, want in (row.get("when") or {}).items())


def _holds(word: str, want, now: dict, said) -> bool:
    """One word of a `when`. A word the moment does not hold is not true of it."""
    if word == "told":
        return all((i in said) == yes for i, yes in want.items())
    if word not in now:
        return False
    if word == "answered":                           # now, the days since each was answered
        return all(now[word].get(i, -1) >= days for i, days in (want if isinstance(want, dict) else {want: 0}).items())
    if isinstance(want, list):
        return now[word] in want
    if want in (0, 1):                               # no or none, yes or any
        return bool(now[word]) == bool(want)
    return now[word] >= want if isinstance(want, (int, float)) else now[word] == want


def fill(text: str, slots: dict[str, str]) -> str:
    """The text with each {slot} filled, with a capital where it opens a sentence. One that nothing fills raises."""
    from engine.names import cap_first
    return SLOT.sub(lambda m: slots[m[2]] if m[1] is None else m[1] + cap_first(slots[m[2]]), " ".join(text.split()))


def moment(row: dict, slots: dict[str, str]) -> Moment:
    """The moment a row tells of, its texts filled."""
    put = lambda key, of=row: fill(of.get(key) or "", slots)
    asks = row.get("asks")
    return Moment(id=row["id"], happened=put("happened"), around=put("around"), know=tuple(fill(k, slots) for k in _each(row.get("know"))),
                  tells=tuple(Tell(put("tell", t), tuple(voiced.level(put("says", t))), put("line", t)) for t in _each(row.get("tells"))),
                  asks=Asks(asks["id"], put("what", asks), put("keeps", asks), put("line", asks)) if asks else None,
                  mood=row.get("mood", ""), shape=_each(row.get("shape")), hands=tuple(fill(h, slots) for h in _each(row.get("hands"))))


def lines_of(moment: Moment) -> str:
    """What they say of it when no call answers: the line of each tell, and of the question, or "" when it has none."""
    return " ".join(x.line for x in (*moment.tells, *_each(moment.asks)) if x.line)


def left_out(moment: Moment, passage: str) -> list[Tell | Asks]:
    """What the words said aloud leave out: a tell none of whose `says` is among them ("broom's" says broom), and the question when they
    ask nothing."""
    said = {x for w in voiced.level(voiced.words(passage)) for x in (w, w.partition("'")[0])}
    return [t for t in moment.tells if t.says and not said & set(t.says)] + [a for a in _each(moment.asks) if "?" not in said]


# ---------- the request

def _of_them(key: str, they: str, **slots) -> str:
    """A sentence of the table told of the person, by their pronoun, then filled."""
    from engine import entities
    return entities.gendered(U[key], they).format(**slots)


def _asking(row: dict, who: str, they: str) -> str:
    """One asking, a sample's or this moment's: who they are, what is around them, what bears on it, what it is for, its shape, and last
    what was said to them or what has happened."""
    tells, asks = "; ".join(_each(row.get("tells"))), row.get("asks")
    for_ = [_of_them("tells", they, tells=tells)] if tells else []
    for_ += [_of_them("last" if tells else "only", they, asks=_of_them("asks", they, what=asks))] if asks else []
    said = voiced.V["said"].format(said=row["said"]) if row.get("said") else U["happened"].format(happened=row["happened"])
    shape = U["words"] if row["shape"] == ALONE else voiced.V["shapes"][row["shape"]]["text"]
    return voiced.laid_out(who, row.get("around") or voiced.V["nothing"], voiced.listed(_each(row.get("know"))), shape, said, " ".join(for_) or U["answer"])


def standing_by(part: str, gender: str) -> str:
    """What somebody beside a fight does in it, as they are told it: `part` is combat_scene.part_of's."""
    from engine.entities import GENDER, gendered
    return gendered(U["standing_by"][part], GENDER.get(gender, "they"))


def turns(voice, moment: Moment, dice) -> list[tuple[str, str]]:
    """The earlier turns: their own exchanges, or nobody's; those of something that happened, in this moment's mood, last and so nearest. The
    rest stand as they are written, so the model reads them once for many passages."""
    from engine.entities import GENDER
    rows = voice.own["exchanges"] if voice.own else U["samples"]
    near = [r for r in rows if r.get("happened") and r.get("mood", "") == moment.mood]
    rest = [r for r in rows if r not in near]
    dice.shuffle(near)
    whose = lambda r: (voice.head, voice.pronoun) if voice.own else (r["who"], GENDER.get(r.get("gender"), "they"))
    return [(_asking(r, *whose(r)), r["passage"]) for r in rest + near]


def request(voice, moment: Moment, dice) -> str:
    """What is asked of this moment, in a shape dealt from its own or from the person's."""
    row = dict(happened=moment.happened, around=moment.around, know=moment.know, tells=[t.tell for t in moment.tells],
               asks=moment.asks and moment.asks.what, shape=dice.choice(moment.shape or (voice.own or U)["shapes"]))
    return _asking(row, voice.who(), voice.pronoun)


# ---------- what comes back

def _said(passage: str) -> list[re.Match]:
    """Each quotation of the passage that holds words."""
    from engine import verdicts
    return [q for q in verdicts.QUOTED.finditer(passage) if q[0][1:-1].strip()]


def _closed(words: str) -> str:
    """Words that ran on into who said them, closed as a sentence."""
    return re.sub(r"(?<=\w)$|,$", ".", words)


def _alone(passage: str) -> str:
    """The words said aloud, and nothing told beside them."""
    said = [q[0][1:-1].strip() for q in _said(passage)]
    return '"' + " ".join(w if after[:1].islower() else _closed(w) for w, after in zip(said, [*said[1:], ""])) + '"'


def _tidy(raw: str, moment: Moment) -> str:
    """The passage with its words as people say them and its worn turns put plainly; of words alone, nothing that is done."""
    text = voiced.mended(voiced.unslurred(voiced.loosen(raw)))
    return _alone(text) if moment.shape == (ALONE,) else text


def _asked_for(left: list, they: str) -> list[str]:
    """What was left out, as the next asking says it."""
    named = [x.tell if isinstance(x, Tell) else _of_them("asks", they, what=x.what) for x in left]
    return [_of_them("left_out", they, left="; ".join(named))] if left else []


def passage(npc, moment: Moment, voice, context: dict) -> str:
    """What they say of the moment and do beside it. `context`: the checks of the words. How it ended is kept with the turn's row. Raises
    LLMError when no call answers: what is said then is the caller's (written)."""
    from llm.gateway import LLMError
    why: list[str] = []
    try:
        text, came = _tried(npc, moment, voice, context, why)
    except LLMError:
        voiced.ended(npc, "unasked", "written" if lines_of(moment) else "nothing", moment.id, "", why)
        raise
    voiced.ended(npc, "unasked", came, moment.id, "", why)
    return text


def _tried(npc, moment: Moment, voice, context: dict, why: list[str]) -> tuple[str, str]:
    """(the passage, which try it came of); what each try missed goes to `why`. The last answered stands, and when what is done in it will
    not do, only its words are kept."""
    from engine import streams
    from llm.contracts import NPCVoice
    from llm.gateway import LLMError, generate
    dice = streams.keyed("unasked", npc.id, moment.id, len(voice.talk))
    before, first = turns(voice, moment, dice), request(voice, moment, dice)
    given = voiced.held_to(first, voice)
    checks = {**context, "given_also": [*context.get("given_also", ()), given]}
    text, came, ask, more = "", "", first, []
    for n in range(int(voiced.V["tries"])):
        try:
            raw = generate("npc_voice", U["system"], ask, NPCVoice, retries=1, validation_context=checks, max_tokens=config.PROSE_MAX_TOKENS,
                           _quiet=True, turns=before + more).passage.strip()
        except LLMError as e:
            why.append(f"try {n + 1}: no answer ({e})")
            if not text:
                raise
            break
        text, came = _tidy(raw, moment), voiced.nth(n)
        left, wrong = left_out(moment, text), voiced.misses(npc, text, True, "", given, checks.get("known") or (), [], moment.hands)
        missed = [*_asked_for(left, voice.pronoun), *wrong] or voiced.faults(text, voiced.mine(voice), True, voice.label)
        text = _alone(text) if wrong else text
        if not missed:
            break
        why.append(f"try {n + 1}: {' '.join(missed)}")
        ask, more = " ".join([*missed, U["again"]]), [(first, raw)]
    return text, came


# ---------- the tables, as the game starts

def _text(x) -> bool:
    return isinstance(x, str) and bool(x.strip())


def _unmet(*rules: tuple) -> list[str]:
    """What is wrong, of (whether it holds, what is wrong when it does not)."""
    return [what for holds, what in rules if not holds]


def _dashed(value) -> list[str]:
    return [f"{where}: a dash" for where, line in voiced.strings(value) if voiced.DASH.search(line)]


def _slots(value) -> set[str]:
    return {m[2] for _, line in voiced.strings(value) for m in SLOT.finditer(line)}


def _shapes_problems(shapes: tuple) -> list[str]:
    return [f"shape: there is no '{s}'" for s in shapes if s not in voiced.V["shapes"]]


def _mood(row: dict) -> tuple[bool, str]:
    return row.get("mood", "") in ("", *U["moods"]), f"mood: there is no '{row.get('mood')}'"


def _exchange_problems(row: dict) -> list[str]:
    says = str(row.get("passage") or "")
    return _unmet((voiced.words(says) and says.count('"') % 2 == 0, "its passage says something, in double quotes"),
                  (_text(row.get("said")) != _text(row.get("happened")), "needs what was said to them, or what has happened"),
                  (row.get("said") or row.get("tells") or row.get("asks"), "of something that happened, it tells or asks something"),
                  (row.get("shape") == ALONE or not _shapes_problems((row.get("shape"),)), f"shape: there is no '{row.get('shape')}'"), _mood(row))


def _shown_problems(voice: dict, key: str) -> list[str]:
    """What is wrong with the shapes a voice is dealt, and with the exchanges under `key` that show it."""
    rows = _each(voice.get(key))
    return (_unmet((voice.get("shapes"), "shapes: needs one at least"), (rows, f"{key}: needs one at least")) + _shapes_problems(_each(voice.get("shapes")))
            + [f"{key} {i}: {x}" for i, r in enumerate(rows, 1) for x in _exchange_problems(r)])


def problems(section: dict) -> list[str]:
    """What is wrong with the shapes and the samples of nobody's (voiced.yaml unasked)."""
    return _shown_problems(section, "samples") + [f"samples {i}: needs who speaks in it" for i, s in enumerate(_each(section.get("samples")), 1) if not _text(s.get("who"))]


def own_problems(own: dict) -> list[str]:
    """What is wrong with the voice of a person written in data (their block's `own`)."""
    who = str(own.get("who") or "")
    return (_unmet(("{who}" in who, "who: needs {who}, how they are known")) + [f"who: nothing fills {{{s}}}" for s in _slots(who) - {"who"}]
            + _shown_problems(own, "exchanges") + _dashed(own))


def table_problems(rows, slots: dict[str, dict], words) -> list[str]:
    """What is wrong with a table of moments. `slots`: each its engine fills, with what a row's `when` must say for it to be; `words`: those
    a moment of it holds, for a `when`."""
    if not (isinstance(rows, list) and rows and all(isinstance(r, dict) for r in rows)):
        return ["needs its rows, a list of them"]
    ids, asked = {r.get("id") for r in rows}, {a.get("id") for r in rows for a in _each(r.get("asks"))}
    whens = lambda r: [r.get("when") or {}, *(k.get("when") or {} for k in _each(r.get("know")) if isinstance(k, dict))]
    return [f"{i} ({r.get('id')}): {x}" for i, r in enumerate(rows, 1)
            for x in (*_row_problems(r), *(p for when in whens(r) for p in _when_problems(when, words, ids, asked)), *_slot_problems(r, slots))] + _dashed(rows)


def _row_problems(row: dict) -> list[str]:
    said, shape = (*_each(row.get("tells")), *_each(row.get("asks"))), _each(row.get("shape"))
    return _unmet((_text(row.get("id")), "needs an id"), (_text(row.get("happened")), "needs what has happened"), _mood(row),
                  (said, "needs something to tell or to ask"),
                  (all(_text(x.get("tell") or x.get("what")) for x in said), "what they tell or ask needs its words"),
                  (all(_text(x.get("line")) for x in said), "what they tell or ask needs its line, for when no call says it"),
                  (not any('"' in str(x.get("line")) for x in said), "a line stands inside a quotation, and holds none"),
                  (all(_text(k) or isinstance(k, dict) and k.get("when") and _text(k.get("text")) for k in _each(row.get("know"))),
                   "know: a text, or one with the `when` it is true of"),
                  (all(voiced.level(x["says"] or "") for x in said if "says" in x), "says: words, any one of which shows it was told")
                  ) + (_shapes_problems(shape) if shape != (ALONE,) else [])


def _when_problems(when: dict, words, ids: set, asked: set) -> list[str]:
    told, answers = when.get("told") or {}, when.get("answered")
    answers = answers if isinstance(answers, dict) else {answers: 0} if answers else {}
    return ([f"when: no moment of it has a word '{w}'" for w in when if w not in (*words, "told", "answered")]
            + [f"when.told: there is no row '{i}'" for i in told if i not in ids]
            + [f"when.told: '{i}' needs yes or no" for i in told if not isinstance(told[i], bool)]
            + [f"when.answered: nothing asks '{i}'" for i in answers if i not in asked])


def _slot_problems(row: dict, slots: dict[str, dict]) -> list[str]:
    when, parts = row.get("when") or {}, [k for k in _each(row.get("know")) if isinstance(k, dict)]
    said = [(when, {**row, "know": [k for k in _each(row.get("know")) if k not in parts]}), *(({**when, **(k.get("when") or {})}, k.get("text")) for k in parts)]
    return ([f"nothing fills {{{s}}}" for s in sorted(_slots(row) - set(slots))]
            + [f"{{{s}}} is there only when {w} is {v}" for when_, text in said for s in sorted(_slots(text) & set(slots)) for w, v in slots[s].items() if when_.get(w) != v])
