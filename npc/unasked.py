"""(f1054) What a person present says of their own accord, written as one passage of words and movement (docs/design/87_maren_a_mentor.md,
data/rules/voiced.yaml unasked). The engine hands over a Moment: what has just happened, what bears on it, each thing they are to tell and
what they ask. The townspeople's second call (npc/voiced.py) writes it the way the sample exchanges are, their own where they are written
in data (npc/authored.py own_of). What it leaves out is asked for once more by name, and the second answer stands; the written lines are
for when no call answers. (f1055) One written in data answers in the same voice (answer): the Moment then carries what was said to them. What
they ask stands open to the character for a while, and what it is answered is kept (question, open_to, answered).

A moment may come of a table's row (pick, moment): the start-up check holds each row to the words and the slots its engine gives
(table_problems). Nothing here writes: the scene keeps what was said (scenes/world.py remark)."""
from __future__ import annotations

import dataclasses
import re
from dataclasses import dataclass, field

import config
from npc import voiced

U = voiced.V["unasked"]
ALONE = "words"                                      # the shape of words with nothing done beside them
SLOT = re.compile(r"(^|[.!?] )?\{(\w+)\}")           # and whether it opens a sentence


@dataclass(frozen=True)
class Tell:
    tell: str                                        # what they are to tell, as the request puts it
    says: tuple[str, ...] = ()                       # any one of these said aloud, each a word or several, shows that it was told (holds_it); none, it is not checked
    line: str = ""                                   # how they say it when no call has


@dataclass(frozen=True)
class Asks:
    id: str
    what: str
    keeps: str = ""                                  # what an answer to it tells
    line: str = ""
    deeds: dict = field(default_factory=dict)        # (f1103) what answers it with nothing said: a deed, and the words it comes to
    says: tuple[str, ...] = ()                       # (f1126) any one of these in the sentence that asks shows that it is what was asked; none, any question does


@dataclass(frozen=True)
class Moment:
    id: str
    happened: str = ""
    said: str = ""                                   # (f1055) for an answer, what was said to them, in place of what has happened...
    decided: str = ""                                # ...and what was decided of it, told beside what it is for
    around: str = ""
    know: tuple[str, ...] = ()                       # what they know that bears on it
    tells: tuple[Tell, ...] = ()
    asks: Asks | None = None
    mood: str = ""
    shape: tuple[str, ...] = ()                      # those it may take; none, one of the person's is dealt
    hands: tuple[str, ...] = ()                      # what passes from hand to hand in it, by the words for it: the engine has moved it
    fallback_only: bool = False                      # (c1146) Give the speaker the facts without the fallback wording. (f1094) What has none is left unsaid with no call.
    lets_out: str = ""                               # (f1095) the one thing of what they know that it lets out, by its id: told once the words hold it
    worded: bool = False                             # (f1096) their words for it are given them: one draft is as good as three
    event: str = ""                                  # (f1111) what it was handed over at
    bears: tuple[str, ...] = ()                      # (f1155) the ids of what they know that an answer is made of

    def __post_init__(self):
        if bool(self.happened) == bool(self.said):
            raise ValueError("a moment is of something that has happened, or of something said to them")


def each(value) -> tuple:
    """What a table gives as one or as a list of them."""
    return tuple(value) if isinstance(value, (list, tuple)) else (value,) if value else ()


# ---------- a table's row

def pick(rows: list[dict], now: dict, said) -> dict | None:
    """The first row that was not said yet (`said`, their ids) and whose `when` is true of `now`, the words of this moment, with what it
    knows only while something is so left out while it is not."""
    row = next((r for r in rows if r["id"] not in said and holds(r, now, said)), None)
    return row and {**row, "know": [k if isinstance(k, str) else k["text"] for k in each(row.get("know")) if isinstance(k, str) or holds(k, now, said)]}


def holds(row: dict, now: dict, said=()) -> bool:
    """Whether all a row's `when` asks is true of this moment. One with no `when` always holds."""
    return all(_holds(word, want, now, said) for word, want in (row.get("when") or {}).items())


def _holds(word: str, want, now: dict, said) -> bool:
    """One word of a `when`. A word the moment does not hold is not true of it."""
    if word == "told":
        return all((i in said) == yes for i, yes in want.items())
    if word == "heard":                              # (f1094) any of these
        return any(i in said for i in want)
    if word not in now:
        return False
    if word == "drew":                               # (f1123) any of these, asked about
        return any(i in now[word] for i in want)
    if word == "answered":                           # now, the days since each was answered
        return all(now[word].get(i, -1) >= days for i, days in _answers(want).items())
    if isinstance(want, list):
        return now[word] in want
    if want in (0, 1):                               # no or none, yes or any
        return bool(now[word]) == bool(want)
    return now[word] >= want if isinstance(want, (int, float)) else now[word] == want


def _answers(want) -> dict[str, int]:
    """The questions a `when` asks for an answer to, by id, each with how many days ago at least."""
    return want if isinstance(want, dict) else {want: 0} if want else {}


def fill(text: str, slots: dict[str, str]) -> str:
    """The text with each {slot} filled, with a capital where it opens a sentence. One that nothing fills raises."""
    from engine.names import cap_first
    return SLOT.sub(lambda m: slots[m[2]] if m[1] is None else m[1] + cap_first(slots[m[2]]), " ".join(text.split()))


def moment(row: dict, slots: dict[str, str]) -> Moment:
    """The moment a row tells of, its texts filled."""
    put = lambda key, of=row: fill(of.get(key) or "", slots)
    asks = row.get("asks")
    return Moment(id=row["id"], happened=put("happened"), around=put("around"), know=tuple(fill(k, slots) for k in each(row.get("know"))),
                  fallback_only=row.get("fallback_only", False), worded=not row.get("fallback_only", False), lets_out=row.get("lets_out", ""), event=(row.get("when") or {}).get("event", ""),
                  tells=tuple(Tell(put("tell", t), tuple(t["says"]) if isinstance(t.get("says"), (list, tuple)) else tuple(voiced.level(put("says", t))), put("line", t)) for t in each(row.get("tells"))),
                  asks=Asks(asks["id"], put("what", asks), put("keeps", asks), put("line", asks), asks.get("deeds") or {}, tuple(asks.get("says") or ())) if asks else None,
                  mood=row.get("mood", ""), shape=each(row.get("shape")), hands=tuple(fill(h, slots) for h in each(row.get("hands"))))


def lines_of(moment: Moment) -> str:
    """What they say of it when no call answers: the line of each tell, and of the question, or "" when it has none."""
    return " ".join(x.line for x in (*moment.tells, *each(moment.asks)) if x.line)


def spoken(words: str) -> set[str]:
    """The words of what is said aloud, each as it is and without its ending ("broom's" says broom)."""
    return {x for w in voiced.level(words) for x in (w, w.partition("'")[0])}


def holds_it(aloud: set[str], ways) -> bool:
    """(f1104) Whether what is said aloud (spoken) holds a thing, in one of these `ways` of it: words that are all said."""
    return any(aloud >= {*voiced.level(way)} for way in ways)


def shows(ways) -> bool:
    """(f1104) Whether these are ways a thing is told: a list, each of words, and none of them one everyday word by itself."""
    common = {*voiced.V["plain"]["words"]}
    return isinstance(ways, list) and bool(ways) and all(isinstance(w, str) and voiced.level(w) and not (len(voiced.level(w)) == 1 and w.strip().lower() in common) for w in ways)


def told_so(aloud: set[str], words: str) -> bool:
    """(f1104) Whether what is said aloud says a thing that is written in these `words`: at least two of those that are not everyday ones, or the
    only one there is."""
    own = {*voiced.level(words)} - {*voiced.V["plain"]["words"]}
    return len(own & aloud) >= min(2, len(own))


def asked_in(asks: Asks, passage: str) -> str:
    """(f1126) The sentence said aloud that asks this, the last that does: a question, with one of its `says` where it has any. "" when none is."""
    said = [s.strip() for s in re.findall(r"[^.!?]+[.!?]*", voiced.words(passage)) if "?" in s]
    return next((s for s in reversed(said) if not asks.says or holds_it(spoken(s), asks.says)), "")


def sums(words: str, held: str) -> list[str]:
    """(f1143) The sums of money said aloud that nothing they were told holds: a price of their own making. (f1148) So much of one coin is not so much of another."""
    from engine.figures import amount
    named = lambda text: [(m[0].strip(), (amount(m["n"]), m["coin"][:4].lower())) for m in re.finditer(U["sum"], text, re.I)]
    have = {x for _, x in named(held)}
    return [said for said, x in named(words) if x not in have]


def left_out(moment: Moment, passage: str) -> list[Tell | Asks]:
    """What the words said aloud leave out: a tell none of whose `says` is among them, and the question when they do not ask it."""
    said = spoken(voiced.words(passage))
    return [t for t in moment.tells if t.says and not holds_it(said, t.says)] + [a for a in each(moment.asks) if not asked_in(a, passage)]


# ---------- the request

def system_for(voice) -> str:
    """(f1055) What the call that finds their words is told, with their own manner of talking where they are written in data with one."""
    return voiced.told(U["system"].format(manner=(voice.own or {}).get("manner") or U["manner"]))


def _of_them(key: str, they: str, **slots) -> str:
    """A sentence of the table told of the person, by their pronoun, then filled."""
    from engine import entities
    return entities.gendered(U[key], they).format(**slots)


def _asking(row: dict, who: str, they: str, must: str = "") -> str:
    """One asking, a sample's or this moment's: who they are, what is around them, what bears on it, what it is for, its shape, and last
    what was said to them or what has happened. (f1055) With `must`, the words it is to say, it is given those and nothing else to go on."""
    answer = " ".join(x for x in (U["answer"], row.get("decided")) if x)
    tells, asks = "; ".join(each(row.get("tells"))), row.get("asks")
    for_ = [_of_them("tells", they, tells=tells)] if tells else []
    for_ += [_of_them("last" if tells else "only", they, asks=_of_them("asks", they, what=asks))] if asks else []
    for_ += [_of_them("nearly", they, lines=row["lines"])] if row.get("lines") else []
    know, for_ = (voiced.V["nothing"], voiced.V["kept_for"]) if must else (voiced.listed(each(row.get("know"))), " ".join(for_) or answer)
    said = "\n".join(x for x in (row.get("did"), voiced.line_said(row["said"])) if x) if row.get("said") else U["happened"].format(happened=row["happened"])
    shape = U["words"] if row["shape"] == ALONE else voiced.V["shapes"][row["shape"]]["text"]
    return voiced.laid_out(who, row.get("around") or voiced.V["nothing"], know, shape, said, for_, must)


def of_them(gender: str, text: str) -> str:
    """(f1162) A line about a person, with "they" made what they are."""
    from engine.entities import GENDER, gendered
    return gendered(text, GENDER.get(gender, "they"))


def standing_by(part: str, gender: str, foe: str = "beast") -> str:
    """What somebody beside a fight does in it, as they are told it: `part` is combat_scene.part_of's, `foe` the word for what is fought."""
    from engine.entities import GENDER, gendered
    return gendered(fill(U["standing_by"][part], {"foe": foe}), GENDER.get(gender, "they"))


def turns(voice, moment: Moment, dice, kept: bool = False) -> list[tuple[str, str]]:
    """The earlier turns: their own exchanges, or nobody's, those nearest to this moment last (the answers for one; else what was said of
    something that happened, in its mood), and then this talk so far. The rest stand as they are written, so the model reads them once for
    many passages. kept (f1055): each is given the words it says, as the asking they come before is."""
    from engine.entities import GENDER
    rows = voice.own["exchanges"] if voice.own else U["samples"]
    near = [r for r in rows if (r.get("said") if moment.said else r.get("happened") and r.get("mood", "") == moment.mood)]
    rest = [r for r in rows if r not in near]
    dice.shuffle(near)
    whose = lambda r: (f"{voice.head} {U['before']}", voice.pronoun) if voice.own else (r["who"], GENDER.get(r.get("gender"), "they"))
    return ([(_asking(r, *whose(r), voiced.words(r["passage"]) if kept else ""), r["passage"]) for r in rest + near]
            + voiced.so_far(voice, _of_them("first", voice.pronoun)))


def request(voice, moment: Moment, dice) -> str:
    """What is asked of this moment, in a shape dealt from its own or from the person's."""
    row = dict(said=moment.said, did=voice.did, decided=moment.decided, happened=moment.happened, around=moment.around, know=moment.know, tells=[t.tell for t in moment.tells],
               asks=moment.asks and moment.asks.what, lines=voice.own and not moment.fallback_only and lines_of(moment),
               shape=dice.choice(moment.shape or (voice.own or U)["shapes"]))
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


def passage(npc, moment: Moment, voice, context: dict, intent: str = "") -> str:
    """What they say of the moment and do beside it. `context`: the checks of the words; `intent`: an answer's, as it was decided. How it ended
    is kept with the turn's row. Raises LLMError when no call answers: what is said then is the caller's (written)."""
    from llm.gateway import LLMError
    why, how = [], "free" if moment.said else "unasked"
    try:
        text, came = _tried(npc, moment, voice, context, why)
    except LLMError:
        voiced.ended(npc, how, "draft" if moment.said else "written" if lines_of(moment) else "nothing", moment.id, intent, why)
        raise
    voiced.ended(npc, how, came, moment.id, intent, why)
    return text


def meant(reply, called: str = "") -> str:
    """(f1167) What the reply made of the line, told to the one who said it: "The stranger wants to learn to write" is "You want to learn to write". (f1183) "Their" there is the
    stranger's, who is told of so, and "I" and "my" are the one who keeps it: "checking their gear" was told as checking hers."""
    who = "|".join(["the stranger", *([re.escape(called)] if called else [])])
    agrees = {"is": "are", "was": "were", "has": "have", "does": "do", "seems": "seem", "wants": "want", "asks": "ask", "needs": "need", "thinks": "think", "says": "say"}
    note = re.sub(rf"\s*\((?:{who})\)", "", getattr(reply, "remember", "").strip(), flags=re.I)
    asked = rf"((?:{'|'.join(U['said_to_them'])}) )them\b"      # (f1183) in what they keep of a stranger, "their" is the stranger's; only one asked or told is them
    note = re.sub(asked, r"\1<them>", note, flags=re.I)
    if other := re.search(r"\b(?:(?:named|called)|(taught|teach|teaches|trained|trains|training|raised)) ([A-Z]\w+)", note):        # (f1184) somebody else in it: "had an apprentice named Lew and spoke of training them"
        note = note if other[2] == called else note[:other.end()] + re.sub(r"\b(them|their)\b" if other[1] else r"\b(them)\b", lambda m: other[2] + "'s" * (m[1] == "their"), note[other.end():])
    for theirs, yours in (("themselves|themself", "yourself"), ("theirs", "yours"), ("their", "your"), ("them", "you"), ("they", "you")):
        note = re.sub(rf"\b(?<!<)(?:{theirs})\b(?!>)", yours, note, flags=re.I)
    for mine, theirs in (("i'm|i’m|i am", "they are"), ("i've|i’ve|i have", "they have"), ("i", "they"), ("me", "them"), ("my", "their"), ("myself", "themselves")):
        note = re.sub(rf"\b(?:{mine})\b(?!')", theirs, note, flags=re.I)
    text = re.sub(rf"\b(?:{who})(?:'s|’s)", "your", note.replace("<them>", "them"), flags=re.I)
    text = re.sub(rf"(?<!is )(?<!named )(?<!called )\b(?:{who})\b", "you", text, flags=re.I)
    text = re.sub(rf"\b(you|and)( [a-z]+ly)? ({'|'.join(agrees)})\b", lambda m: f"{m[1]}{m[2] or ''} {agrees[m[3].lower()]}", text, flags=re.I)
    text = re.sub(r"\byou (?!always|perhaps|sometimes|besides|towards|yours)([a-z]{2,}?)(ies|(?<=sh)es|(?<=ch)es|(?<=ss)es|(?<=x)es|(?<![su])s)\b", lambda m: f"you {m[1]}{'y' if m[2] == 'ies' else ''}", text, flags=re.I)
    return re.sub(r"(?:^|(?<=[.!?] ))you", "You", text)


def answer(npc, reply, voice, context: dict) -> str:
    """(f1055) What one written in data answers: the reply decided it and picked what bears on it (`reveals`, of voice.know); its words are found in
    their own voice from that and from what was asked for outright. Of the reply's own, plain, what is handed over is each sentence with a name
    that nothing of theirs holds or a figure they are not handed, and, for a kind of `unasked.plain_for`, all of them while nothing of theirs
    bears on it. With nothing to tell they say one thing. "" when no call answers."""
    from engine import entities, streams, truth
    from engine.figures import new_figures
    from llm.gateway import LLMError
    if voice.let_be:                                         # (f1168) settled, and nothing of theirs is told beside it
        voice, reply.reveals = dataclasses.replace(voice, asked=voice.asked if voice.let_be == "apart" else frozenset(), brings=("", "")), []
    if voice.doing and at_it(voice.doing, voiced.mine(voice)[-int(U["doing_kept"]):]):      # (f1182) shown already: something else is nearer to hand; (f1185) by the whole passages, for the talk keeps the words alone
        voice = dataclasses.replace(voice, doing="")
    dice = streams.keyed("voiced", npc.id, npc.id, len(voice.talk))
    near = [*([] if voice.doing else [dice.choice(voice.own["carries"])]), *voiced.dealt(voice, dice)][:int(voiced.V["around"])]
    if brings := bool(voice.brings[0] and reply.heard_as in U["brings_to"] and reply.intent not in U["decides"]
                      and not (voice.beside or voice.asked or reply.they_answered or {*reply.reveals} & {i for i, _ in voice.know})):
        reply.reveals = [voice.brings[0]]                    # nothing was asked and nothing decided: something of their own
    tells = {i: text for i, text in (*voice.know, *[voice.brings] * brings) if i and (i in reply.reveals or i in voice.asked)}
    if next(iter(tells), "") in voice.says:                  # one thing, or one for each question; the rest keeps
        tells = dict(list(tells.items())[:max(1, voice.said.count("?"))])
    reply.reveals = [*(i for i in reply.reveals if i not in {*dict(voice.know), *tells}), *tells]
    bears = list(tells.values())                             # (f1133) what they know, and never their words for it
    know = [*bears, *(text for i, text in voice.know if not i)]
    if reply.they_are_clear:                                 # all else they knew of it was true until that word
        know = [standing_by({"waits_all": "heard", "near": "clears"}.get(voice.beside[0], "strikes") if voice.beside else "strikes", npc.gender, *voice.beside[1:2])]      # (f1107) one clear, another not
    held = lambda rows: voiced.held_to(" ".join([voice.who(), voice.said, npc.concern, *rows]), voice)
    names, figures, whole = held([text for _, text in voice.know]), held(know), reply.heard_as in U["plain_for"] and not bears
    if plain := " ".join(s for s in voiced.sentences(reply.speech) if whole or truth.coined(s, names) or new_figures(s, figures)):
        know.append(U["plainly"].format(answer=plain))
    unknown = (U["not_known"] if re.search(U["asks_after"], voice.said, re.I) else ""      # (f1137) nor is it made up
               or (U["not_sure"] if not bears and re.search(U["asks_fact"], voice.said, re.I) else ""))
    asked = voice.awaits and (U["takes_up"] if answered(reply.they_answered, voice.said) else "" if know or reply.they_answered or voice.talk and voice.talk[-1][0] else U["unsaid"])      # (f1185) left unanswered once, it is let go: "I didn't say I wanted to stop"
    if voice.let_be:
        know, unknown, asked = bears, "", ""
    moment = Moment(reply.heard_as, said=voice.said, bears=tuple(tells), around="; ".join(near), know=tuple(know), shape=voice.shape or tuple(() if know else U["bare"]),
                    decided=" ".join(entities.gendered(x, voice.pronoun) for x in
                                     (U["brings"] if brings else "", asked.format(asked=voice.awaits), U["let_be"]["known" if bears else voice.let_be] if voice.let_be else U["decides"].get(reply.intent, ""), unknown,
                                      U["takes"].format(meant=meant(reply, voice.calls)) if getattr(reply, "remember", "").strip() and not reply.they_are_clear else "") if x))
    try:
        return passage(npc, moment, voice, context, reply.intent)
    except LLMError:
        return ""


def at_it(doing: str, passages: list[str]) -> bool:
    """(f1182) Whether what they are at was shown in one of these passages of theirs, by any of its telling words."""
    from engine import relevance
    telling = lambda text: {relevance.stem(w) for w in re.findall(r"[a-z]{3,}", text.lower())} - relevance.STOP - {relevance.stem(w) for w in U["doing_plain"]}
    return any(telling(doing) & telling(voiced.action(p)) for p in passages)


def shown_and_kept(said: str, passage: str) -> str:
    """(f1182) The thing the stranger only shows them which they keep in this passage, "" for none: taken and not given back, or in their words."""
    from npc import passing
    if not (m := re.search(U["shows_them"], said)) or not passing.refused([passing.head(m["thing"])], ""):
        return ""
    thing = re.escape(passing.head(m["thing"]))
    did, words = voiced.action(passage).lower(), voiced.words(passage).lower().replace("’", "'")
    took = re.search(U["keeps_it"]["done"].replace("{thing}", thing), did) and not re.search(U["keeps_it"]["given_back"], did)
    return passing.head(m["thing"]) if took or re.search(U["keeps_it"]["said"].replace("{thing}", thing), words) else ""


def echoes(said: str, passage: str) -> bool:
    """(f1055) Whether their words give what was said to them back: half at least of its words, two and two as they stood."""
    pairs = lambda words: set(zip(words, words[1:]))
    line = pairs(voiced.level(said))
    return len(line) > 1 and 2 * len(line & pairs(voiced.level(voiced.words(passage)))) >= len(line)


def worn(passage: str, voice, npc) -> float:
    """(f1096) How much of the words said aloud stood somewhere already, two and two: in the exchanges they are shown, in this talk, in what they
    said before. Of drafts that miss nothing, the one that says it freshest is theirs."""
    pairs = lambda words: set(zip(words, words[1:]))
    mine = pairs(voiced.level(voiced.words(passage)))
    old = [r["passage"] for r in (voice.own or {}).get("exchanges", ())] + [theirs for _, theirs in voice.talk]
    seen = {p for x in old for p in pairs(voiced.level(voiced.words(x) or x))} | {p for x in npc.said for p in pairs(voiced.level(x))}
    return len(mine & seen) / len(mine) if mine else 1.0


def chosen(drafts: list, moment: Moment, voice, npc) -> int:
    """(f1167) Which of several drafts of an answer is said, by its place: read by the model, against what is true and the talk before. The first, when it
    cannot be asked: they come in the order of the tables."""
    from llm.contracts import DraftChoice
    from llm.gateway import LLMError, generate
    ch, letters = U["chooses"], "ABCD"
    them = {"she": "her", "he": "him"}.get(voice.pronoun, "them")
    fill = lambda text, **k: text.format(they=voice.pronoun, them=them, THEM=them.upper(), **k)
    plain = lambda text: " ".join(text.split())
    talk = "\n".join(ch["turn"].format(said=plain(said), name=voice.label, passage=plain(theirs)) for said, theirs in voice.talk[-int(ch["turns"]):] if said)
    ask = fill(ch["ask"], true=plain(" ".join([voice.who(), voice.did, *moment.know])), talk=talk or ch["none"], said=moment.said,
               drafts="\n\n".join(f"{letter}: {plain(d[1])}" for letter, d in zip(letters, drafts)))
    try:
        best = letters.index(generate("npc_choose", fill(ch["system"]), ask, DraftChoice, temperature=0.1, retries=0, max_tokens=20, _quiet=True).best)
    except LLMError:
        return 0
    return best if best < len(drafts) else 0


def _tried(npc, moment: Moment, voice, context: dict, why: list[str]) -> tuple[str, str]:
    """(the passage, which try it came of); what each try missed goes to `why`. (f1096) The first try of one written in data is several drafts, and
    the one that misses least is taken, then the least worn; (f1113) what is asked for again is taken only when it is better than what there was.
    When what is done in it will not do, only its words are kept."""
    from engine import reply as reply_rules
    from engine import streams
    from llm.contracts import NPCVoice
    from npc import authored
    from llm.gateway import LLMError, generate
    dice = streams.keyed("unasked", npc.id, moment.id, len(voice.talk))
    before, first = turns(voice, moment, dice), request(voice, moment, dice)
    given = voiced.held_to(first, voice)
    checks = {**context, "given_also": [*context.get("given_also", ()), given]}
    text, came, ask, more, best = "", "", first, [], None

    def read(raw: str) -> tuple[list[str], str, str]:
        """(what a passage misses, the passage as it would be shown, as it came)."""
        text = _tidy(raw, moment)
        left, wrong = left_out(moment, text), voiced.misses(npc, text, "", given, checks.get("known") or (), [], moment.hands)
        over = [*each(reply_rules.oversteps(voiced.words(text), *voice.beside)), *authored.miscalled(npc.id, voiced.words(text), voice.theirs),
                *authored.own_kin(npc.id, voiced.words(text)),
                *authored.of_a_stranger(npc.id, voiced.words(text), " ".join((*moment.know, *(voiced.words(theirs) or theirs for _, theirs in voice.talk))), " ".join((voice.said, *(said for said, _ in voice.talk))), voice.said),
                *([voiced.V["again"]["handed"].format(what=kept)] if (kept := shown_and_kept(voice.said, text)) else []),
                *(U["wrong_sum"].format(sum=s) for s in sums(voiced.words(text), given))]
        missed = ([*_asked_for(left, voice.pronoun), *wrong, *over]
                  or [*([U["echoed"]] if moment.id not in U["said_back"] and echoes(moment.said, text) else []), *voiced.faults(text, voiced.mine(voice), True, voice.label)])
        return missed, _alone(text) if wrong else text, raw
    ways = [voice.marks[i] for i in moment.bears if i in voice.marks]
    unsaid = lambda text: bool(ways) and not any(holds_it(spoken(voiced.words(text)), w) for w in ways)      # (f1155) of drafts as good, one that says what it is asked
    for n in range(int(voiced.V["tries"])):
        drafts = []
        for _ in range(int(U["drafts"]) if voice.own and not n and not moment.worded else 1):
            try:
                drafts.append(read(generate("npc_voice", system_for(voice), ask, NPCVoice, retries=1, validation_context=checks, max_tokens=config.PROSE_MAX_TOKENS,
                                            _quiet=True, turns=before + more).passage.strip()))
            except LLMError as e:
                why.append(f"try {n + 1}: no answer ({e})")
                if not (text or drafts):
                    raise
                break
        if not drafts:
            break
        rank = lambda d: (len(d[0]), unsaid(d[1]), worn(d[1], voice, npc))
        better, *others = sorted(drafts, key=rank)
        if moment.said and (even := [d for d in others if rank(d)[:2] == rank(better)[:2] and d[1] != better[1] and rank(d)[2] < U["chooses"]["stale"]]):
            better = [better, *even][chosen([better, *even], moment, voice, npc)]
        if best is None or rank(better) <= rank(best):      # (f1125) as good but staler is no better
            best, came = better, voiced.nth(n)
        missed, text, raw = best
        if not missed:
            break
        why.append(f"try {n + 1}: {' '.join(better[0])}")
        ask, more = " ".join([*missed, U["again"]]), [(first, raw)]
    return text, came


# ---------- (f1055) what they asked, and what they were answered (npc/models.py Regard.asked, answers)

def question(moment: Moment, passage: str, minute: int) -> dict:
    """What stands open to the character a moment was said to: the question it had, {} when it had none or the words never asked it."""
    asks = moment.asks
    return dict(id=asks.id, what=asks.what, keeps=asks.keeps, minute=minute, **({"deeds": asks.deeds, "aloud": asked_in(asks, passage)} if asks.deeds else {})) if asks and asks not in left_out(moment, passage) else {}


def open_to(seen, minute: int) -> dict:
    """The question of theirs still open to a character (`seen`, their regard for them), {} when there is none or its time is past."""
    return seen.asked if seen.asked and minute - seen.asked["minute"] <= U["open_minutes"] else {}


def all_questions(line: str) -> bool:
    """(f1057) Whether a line does nothing but ask, whoever is called to first ("Maren! What do I do?")."""
    said = [s for s in voiced.sentences(line) if len(s.split()) > 1]
    return bool(said) and all("?" in s for s in said)


def answered(answer: str, *lines: str) -> str:
    """The answer a reply read in one of these lines, as it is kept: in a few words, and only where one line said half at least of those that tell
    anything, for of a line that answers nothing the model writes a note of its own (f493)."""
    from engine import brief, relevance
    kept = brief.clause(answer).replace('"', "'")
    telling = lambda of: {relevance.stem(w) for w in of if len(w) > 3} - relevance.STOP
    words = set(voiced.level(kept))
    mine = telling(words)
    said = [set(voiced.level(line)) for line in lines]
    return kept if any(mine and 2 * len(mine & telling(s)) >= len(mine) or words and words <= s for s in said) else ""


# ---------- the tables, as the game starts

def is_text(x) -> bool:
    return isinstance(x, str) and bool(x.strip())


def unmet(*rules: tuple) -> list[str]:
    """What is wrong, of (whether it holds, what is wrong when it does not)."""
    return [what for holds, what in rules if not holds]


def dashed(value) -> list[str]:
    return [f"{where}: a dash" for where, line in voiced.strings(value) if voiced.DASH.search(line)]


def _slots(value) -> set[str]:
    return {m[2] for _, line in voiced.strings(value) for m in SLOT.finditer(line)}


def _shapes_problems(shapes: tuple) -> list[str]:
    return [f"shape: there is no '{s}'" for s in shapes if s not in voiced.V["shapes"]]


def _mood(row: dict) -> tuple[bool, str]:
    return row.get("mood", "") in ("", *U["moods"]), f"mood: there is no '{row.get('mood')}'"


def _exchange_problems(row: dict) -> list[str]:
    says = str(row.get("passage") or "")
    return unmet((voiced.words(says) and says.count('"') % 2 == 0, "its passage says something, in double quotes"),
                  (is_text(row.get("said")) != is_text(row.get("happened")), "needs what was said to them, or what has happened"),
                  (row.get("said") or row.get("tells") or row.get("asks"), "of something that happened, it tells or asks something"),
                  (row.get("shape") == ALONE or not _shapes_problems((row.get("shape"),)), f"shape: there is no '{row.get('shape')}'"), _mood(row))


def _shown_problems(voice: dict, key: str) -> list[str]:
    """What is wrong with the shapes a voice is dealt, and with the exchanges under `key` that show it."""
    rows = each(voice.get(key))
    return (unmet((voice.get("shapes"), "shapes: needs one at least"), (rows, f"{key}: needs one at least")) + _shapes_problems(each(voice.get("shapes")))
            + [f"{key} {i}: {x}" for i, r in enumerate(rows, 1) for x in _exchange_problems(r)])


def problems(section: dict) -> list[str]:
    """What is wrong with the shapes and the samples of nobody's (voiced.yaml unasked), and (f1055) with what is told of what a reply decided."""
    told = section.get("decides") or {}
    return (_shown_problems(section, "samples") + [f"samples {i}: needs who speaks in it" for i, s in enumerate(each(section.get("samples")), 1) if not is_text(s.get("who"))]
            + [f"bare: {x}" for x in _shapes_problems(each(section.get("bare")))]
            + unmet((set(told) == set(voiced.V["decides"]) and all(map(is_text, told.values())), f"decides: a sentence for each of {', '.join(voiced.V['decides'])}, and no other"),
                     *((set(each(section.get(k))) <= set(voiced.V["kinds"]), f"{k}: kinds of the table") for k in ("plain_for", "brings_to", "said_back"))))


def own_problems(own: dict) -> list[str]:
    """What is wrong with the voice of a person written in data (their block's `own`)."""
    who = str(own.get("who") or "")
    return (unmet(("{who}" in who, "who: needs {who}, how they are known"), ("manner" not in own or is_text(own["manner"]), "manner: words")) + [f"who: nothing fills {{{s}}}" for s in _slots(who) - {"who"}]
            + _shown_problems(own, "exchanges") + dashed(own))


def table_problems(rows, slots: dict[str, dict], words, also=()) -> list[str]:
    """What is wrong with a table of moments: each row's own, and what conditions_problems finds. `also`: the rows of what else they tell."""
    if not (isinstance(rows, list) and rows and all(isinstance(r, dict) for r in rows)):
        return ["needs its rows, a list of them"]
    return [f"{i} ({r.get('id')}): {x}" for i, r in enumerate(rows, 1) for x in _row_problems(r)] + conditions_problems(rows, slots, words, [*rows, *also])


def conditions_problems(rows: list[dict], slots: dict[str, dict], words, moments=()) -> list[str]:
    """(f1055) What is wrong with the conditions and the slots of a table's rows, whatever the rows are for, and any dash in them. `slots`:
    each its engine fills, with what a row's `when` must say for it to be, one value or any of several; `words`: those a `when` of it may ask
    for; `moments`: the table whose rows it may say were told and whose questions were answered, and what was answered is a slot too."""
    ids, asked = {r.get("id") for r in moments}, {a.get("id") for r in moments for a in each(r.get("asks"))}
    slots = {**{i: {"answered": i} for i in asked}, **slots}
    whens = lambda r: [r.get("when") or {}, *(k.get("when") or {} for k in each(r.get("know")) if isinstance(k, dict))]
    return [f"{i} ({r.get('id')}): {x}" for i, r in enumerate(rows, 1)
            for x in (*(p for when in whens(r) for p in _when_problems(when, words, ids, asked)), *slot_problems(r, slots))] + dashed(rows)


def _row_problems(row: dict) -> list[str]:
    said, shape = (*each(row.get("tells")), *each(row.get("asks"))), each(row.get("shape"))
    return unmet((is_text(row.get("id")), "needs an id"), (is_text(row.get("happened")), "needs what has happened"), _mood(row),
                  (isinstance(row.get("fallback_only", False), bool), "fallback_only needs yes or no"),
                  (said, "needs something to tell or to ask"),
                  (all(is_text(x.get("tell") or x.get("what")) for x in said), "what they tell or ask needs its words"),
                  (all(is_text(x.get("line")) or row.get("fallback_only") is True and "line" not in x for x in said),     # (f1094) kept from the call, one may have none
                   "what they tell or ask needs its line, for when no call says it"),
                  (not any('"' in str(x.get("line")) for x in said), "a line stands inside a quotation, and holds none"),
                  (all(is_text(k) or isinstance(k, dict) and k.get("when") and is_text(k.get("text")) for k in each(row.get("know"))),
                   "know: a text, or one with the `when` it is true of"),
                  (all(each(x["says"]) and all(is_text(w) and voiced.level(w) for w in each(x["says"])) for x in said if "says" in x), "says: words, any one of which shows it was told or asked")
                  ) + (_shapes_problems(shape) if shape != (ALONE,) else [])


def _when_problems(when: dict, words, ids: set, asked: set) -> list[str]:
    told, heard = when.get("told") or {}, when.get("heard") or []
    return ([f"when: no moment of it has a word '{w}'" for w in when if w not in (*words, "told", "heard", "answered")]
            + [f"when.heard: there is no row '{i}'" for i in each(heard) if i not in ids] + ["when.heard: a list of rows"] * (not isinstance(heard, list))
            + [f"when.told: there is no row '{i}'" for i in told if i not in ids]
            + [f"when.told: '{i}' needs yes or no" for i in told if not isinstance(told[i], bool)]
            + [f"when.answered: nothing asks '{i}'" for i in _answers(when.get("answered")) if i not in asked])


def _says(when: dict, word: str, value) -> bool:
    """Whether a `when` asks for this of a word and nothing else: the value, one of several, or the question answered."""
    if word == "answered":
        return value in _answers(when.get(word))
    asked = when.get(word)
    return all(x in (value if isinstance(value, tuple) else (value,)) for x in (asked if isinstance(asked, list) else [asked]))


def slot_problems(row: dict, slots: dict[str, dict]) -> list[str]:
    when, parts = row.get("when") or {}, [k for k in each(row.get("know")) if isinstance(k, dict)]
    said = [(when, {**row, "know": [k for k in each(row.get("know")) if k not in parts]}), *(({**when, **(k.get("when") or {})}, k.get("text")) for k in parts)]
    return ([f"nothing fills {{{s}}}" for s in sorted(_slots(row) - set(slots))]
            + [f"{{{s}}} is there only when {w} is {v}" for when_, text in said for s in sorted(_slots(text) & set(slots))
               for w, v in slots[s].items() if not _says(when_, w, v)])
