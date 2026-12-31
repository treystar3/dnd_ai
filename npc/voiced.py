"""(f1033) A townsperson's decided reply written as one passage of words and movement (docs/design/86_townsfolk_voices.md section 3,
data/rules/voiced.yaml). The reply is asked for and settled as ever, plainly, and says what kind of line it answered (heard_as) and what
would help (need); passage() then has it written by a second call, the way the sample exchanges are. A reply that decides or tells anything
is kept: its words are said exactly, and only what the person does is new. One that does neither is free: the words are found again too, and
tell nothing. In either, only a thing used on the spot passes to the one they answer, or the gift that was settled (npc/passing.py). What
misses is asked for once more, with the reason; still missing, or no answer, there is no passage and the reply's own words stand. (f1055) One
written in data with a voice of their own answers in it (npc/unasked.py answer), whatever the reply told, if it decided nothing.

Nothing here writes. The scene builds what is handed over (scenes/world.py voice_for): never what they were asked, a secret, a clue, a
motive or a matter's worry, and beside kept words nothing at all."""
from __future__ import annotations

import functools
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable

import config
from core import yamlio

V = yamlio.safe_load((Path(__file__).resolve().parent.parent / "data" / "rules" / "voiced.yaml").read_text(encoding="utf-8"))
CAPITAL = r"(?<=[\w,;:] )(?!I\b)[A-Z]"                # a name, where no sentence opens
DASH = re.compile("[\u2014\u2013]| - ")


def on() -> bool:
    return bool(V.get("enabled"))


def words(passage: str) -> str:
    from llm.contracts import quoted_words
    return quoted_words(passage)


def action(passage: str) -> str:
    """What they do, without the words said: each quotation leaves the mark it ended on, so what follows it still opens a sentence."""
    from llm.contracts import unquoted
    return unquoted(passage)


def around_words(passage: str, change: Callable[[str], str]) -> str:
    """The passage with `change` made to what stands around the words said aloud, which it never sees but for the mark each ends on."""
    from engine import verdicts
    said = iter([m[0] for m in verdicts.QUOTED.finditer(passage)])
    return re.sub("\x01.", lambda m: next(said), change(verdicts.QUOTED.sub(lambda m: f"\x01{m[0][-2:-1]}", passage)), flags=re.S)


def plain(text: str) -> str:
    return " ".join((text or "").replace("’", "'").replace("‘", "'").split())


def sentences(text: str) -> list[str]:
    return [s for s in re.split(r"(?<=[.!?…])\s+", plain(text)) if s]


def named(passage: str, label: str, gender: str) -> str:
    """(f1034) The passage with the person who speaks in it named, where the first thing done in it opens on their own He or She and nobody
    came before; else as it is. In a room with others the reader has only the words to go by."""
    from engine import truth, verdicts
    from npc import passing
    low = label.lower()
    ways = ([re.split(r"\s+(?:by|with|at|in|on|of|from|behind|near|who)\s", low)[0].split()[-1]] if low.startswith(("the ", "a ", "an "))
            else low.split())                               # the baker by the door is a baker, Ken Hoyle either name
    own = {"male": "He", "female": "She"}.get(gender)
    opens = own and re.match(rf"((?:\s*(?:{verdicts.QUOTED.pattern}))*\s*){own}\b(?!['’])", passage)
    if not opens:
        return passage
    seen = lambda t: set(re.findall(r"[a-z]+", t.lower()))
    others = {*V["others"], *(t.replace("_", " ") for t in truth.TRADES)}
    if seen(action(passage)) & set(ways) or {w for t in (opens[1],) for w in (*seen(t), *map(passing.one, seen(t)))} & others or re.search(CAPITAL, opens[1]):
        return passage
    return opens[1] + label[:1].upper() + label[1:] + passage[opens.end():]


@dataclass
class Voice:
    """What the scene hands over for one reply, or (f1054) for something said unasked."""
    label: str                                       # the person, as the one they answer knows them
    head: str                                        # who they are, their trade, their town; (f1054) one written in data, their own `who`
    said: str = ""                                   # what they answer: the words said aloud, nothing of what the game decided
    nature: str = ""                                 # what they are like, less what touches a motive of theirs
    state: str = ""                                  # how they stand to the one they answer, the hour
    doing: str = ""                                  # what they are at just now
    stands: str = ""                                 # (f1055) where the two of them stand, of one written in data: "you", so after all that is theirs
    calls: str = ""                                  # the name they know the one they answer by
    around: list[str] = field(default_factory=list)
    here: list[str] = field(default_factory=list)    # (f1091) what the game knows to be lying here
    sights: list[str] = field(default_factory=list)
    helpers: dict[str, list[str]] = field(default_factory=dict)      # by need
    decided: bool = False                            # the game decided something of this reply: a check, a secret, a clue, an audience
    things: list[str] = field(default_factory=list)  # what they sell, by name
    talk: list[tuple[str, str]] = field(default_factory=list)        # this talk so far: what was said to them, what they said
    shown: list[str] = field(default_factory=list)   # the last passages on the page
    gift: Callable = lambda gives, intent: None      # the scene's rule of what may be given
    pronoun: str = "they"
    theirs: str = ""                                 # (f1134) she, he or they, of the one they answer, once that is known
    own: dict | None = None                          # (f1054) the shapes and the exchanges of one written in data (npc/authored.py own_of)
    know: tuple[tuple[str, str], ...] = ()           # (f1055) what one written in data has to answer from, by the id a reply picks it by (npc/authored.py Own)...
    asked: frozenset[str] = frozenset()              # ...and what of it was asked for outright
    brings: tuple[str, str] = ("", "")               # ...and what they bring up when nothing is asked, by its id
    says: dict[str, str] = field(default_factory=dict)               # ...and words for it, by its id: (f1133) they show that it was told, and are never handed over
    marks: dict[str, tuple[str, ...]] = field(default_factory=dict)  # (f1094) ...and the words any one of which, said, shows that it was told
    awaits: str = ""                                 # (f1055) what they had asked the one they answer, while it stands open
    shape: tuple[str, ...] = ()                      # the shapes their answer may take; none, one of their own is dealt
    let_be: str = ""                                 # (f1168) apart or quiet, when their line asks for that and the game has given it
    did: str = ""                                    # (f1185) what the one they answer did right before the line, told beside it
    beside: tuple[str, ...] = ()                     # the fight they stand by (scenes/world.py beside_fight), and nothing for one by none

    def who(self, nature: bool = True) -> str:
        return " ".join(x for x in (self.head, self.nature if nature else "", self.state, self.doing, self.stands) if x)


def told(system: str) -> str:
    """(f1055) What the call that finds their words is told, with the world's own rules, as every other speaker is."""
    from llm.prompts import WORLD_RULES
    return f"{system}\n\n{WORLD_RULES}"


# ---------- what the first call is told

def system_for(system: str) -> str:
    """The reply's system prompt with its words asked for plainly, by the kind of line, no way of talking given, and the reading of the line
    asked for before its last sentence (the one on JSON)."""
    from npc import prompts
    row = lambda what: "\n".join(f"    {k}: {r[what]}" for k, r in V["kinds"].items())
    needs = "; ".join(f"{k} ({V['need_words'][k]})" for k in V["needs"] if k != "none")
    head, _, last = prompts.plainly(system, V["speech"].format(kinds=row("speech"))).rpartition("\n")
    return f"{head}\n{V['reads'].format(kinds=row('reads'), needs=needs)}\n{last}"


# ---------- kept, or free

def aloud(said: str, line: str, name: str = "") -> str:
    """(f1148) What of a line was said to somebody (`name`), short enough to keep: "" for one that tells from end to end what the character thinks of her
    or him, or how they look at them, with no words given for it."""
    said, U = " ".join((said or "").split()), V["unasked"]
    them = "|".join(re.escape(w) for w in name.lower().split() if len(w) > 2) or "(?!)"
    thought = lambda s: re.search(U["thinks"], s, re.I) and re.search(rf"\b(?:she|he|{them})\b", re.sub(rf",\s*(?:{them})\W*$", "", s, flags=re.I), re.I) and not re.search(r"\byou", s, re.I)
    if said == " ".join((line or "").split()) and said and all(map(thought, sentences(said))):
        return ""
    return said if len(said) <= int(U["line_chars"]) else said[:int(U["line_chars"])].rsplit(" ", 1)[0] + "..."


def level(speech: str) -> list[str]:
    """The words of a line, one after another, and where it asks: case, the other marks and the contractions of the table apart."""
    return re.findall(r"\w+(?:'\w+)*|\?", _loose(plain(speech).replace('"', " ")).lower())


def decided(reply, voice: Voice) -> bool:
    """Whether the words must stand as the reply has them: the game decided them, something is given or offered in them, or they tell or refuse.
    (f1055) One with a voice of their own tells and refuses in words found again, from what the reply picked (npc/unasked.py answer), and what
    they have not got to give decides nothing."""
    asked = reply.offers_quest is not None and bool(reply.offers_quest.what.strip())
    gives = voice.gift(reply.gives, reply.intent) if voice.own else reply.gives
    return bool(voice.decided or asked or reply.offers_work is not None or gives is not None
                or not voice.own and (reply.intent in V["decides"] or reply.reveals or reply.told_own_name))


def _heard(voice: Voice) -> set[str]:
    """What the one they answer has said in this talk, by its words: to ask with them tells nobody anything."""
    return {w for t in (voice.said, *(s for s, _ in voice.talk)) for w in level(t)}


def only_asks(sentence: str, plain_ones: set[str], heard: set[str], sold: set[str]) -> bool:
    """Whether a question tells nothing by what it holds: no name, figure, nor thing or person it speaks of as known ("the cellar"), nothing
    sold here or dealt in, no statement with a question's mark, and nothing put to them that they could accept, act on or go to."""
    T, said = V["plain"], " ".join(w for w in level(sentence) if w != "?")
    from npc import passing
    got = set(said.split())
    spot = "|".join(sorted({x for w in V["passing"]["on_the_spot"] if passing.one(w) not in sold for x in (w, w + "s")}))
    names = {m[0].lower() for m in re.finditer(CAPITAL + r"\w*", plain(sentence))} - heard
    known_as = {w for m in re.finditer(T["new"], said) for w in (m[1].split() if m[1] else [m[2]])}
    if not re.search(T["open"].replace("{spot}", spot), said) or re.search(T["never_asked"], said) or got - plain_ones:
        return False
    return not (names or re.search(r"\d", said) or got & set(T["not_asked"]) or "me" in got or {passing.one(w) for w in got} & sold
                or known_as - heard - {*T["known_as"], *V["passing"]["on_the_spot"]} or re.search(T["asserts"], said) and (got - plain_ones or " to " in f"{re.search(T['asserts'], said)[0]} ")
                or re.search(T["no_question"].replace("{clause}", T["clause"]), said))


def telling(speech: str, kind: str, voice: Voice, know: list[str]) -> list[str]:
    """The sentences of a line that say more than words of their own finding may (voiced.yaml plain): whatever is no greeting, plain word,
    bare question or seat offered, nor, for a trouble, sends the one who spoke to somebody of `know`."""
    from engine import verdicts
    from npc import passing
    T, heard = V["plain"], _heard(voice)
    spot = {w for x in V["passing"]["on_the_spot"] for w in (x, x + "s")}
    sold = {passing.head(t) for t in voice.things}
    plain_ones = ({*T["words"], *spot} | heard) - {w for w in {*T["words"], *spot, *heard} if passing.one(w) in sold}
    asked = T["asked"].replace("{spot}", "|".join(sorted(spot - {w for w in spot if passing.one(w) in sold})))
    given = {w for k in know for w in level(k)}
    whole = [*T["whole"], *V["kinds"][kind].get("says", ())]
    to = {*T["to"], *level(voice.calls)}
    sent = False

    def fine(part: str) -> bool:
        nonlocal sent
        got = [w for w in level(part) if w != "?"]
        said = " ".join(got)
        if not got or set(got) <= to or any(re.fullmatch(p, said) for p in whole):
            return True
        if set(got) <= plain_ones and re.search(asked, said) and not re.search(T["clause"], said.replace("when ", "")):
            return True
        if not given or not set(got) <= {*T["sent_words"], *given, *heard} or not re.search(T["sent"], said):
            return False
        names = set(got) & (given - set(T["sent_words"]))
        sent = sent or bool(names)
        return bool(names) or sent and not set(got) & (heard - set(T["sent_words"]))
    out = []
    for s in verdicts.ENDS.split(speech)[::2]:
        asks = s.rstrip().endswith("?")
        parts = [p for p in re.split(r"\s*[,;:]\s*", s) if p]
        if not (asks and only_asks(s, plain_ones, heard, sold) or fine(s) or all([asks and only_asks(p, plain_ones, heard, sold) or fine(p) for p in parts])):
            out.append(s)
    return out


def settled(reply, voice: Voice) -> tuple[str, bool]:
    """(the reply's words as they stand, whether they are free to be found again). Of a reply that decided nothing the judging sentences
    are cut; the check that may ask the embedder is kept across an operation's reruns (engine/asked.py compute). A question of no kind
    has its answer kept, however little that says ("Shall I sit?" "Sit down."). (f1055) One with a voice of their own is given what they know
    to answer from, so all of theirs are free."""
    if (fixed := decided(reply, voice)) or voice.own:
        return reply.speech, not fixed
    from engine import asked, verdicts
    line = '"' + reply.speech.replace('"', "'").strip() + '"'
    left = verdicts.cut(line, asked.compute("draft_verdicts", lambda: verdicts.found(line, confided=reply.heard_as in V["told"])))
    speech = left[1:-1].strip() if level(left) else ""
    if speech and not reply.speech.strip().startswith(speech):
        speech = speech[0].upper() + speech[1:]                  # what stood before it is cut
    free = (reply.heard_as in V["free"] and not (reply.heard_as == "other" and "?" in voice.said)
            and (not speech or not telling(speech, reply.heard_as, voice, [])))
    return speech or reply.speech, free


# ---------- the request

def line_said(said: str) -> str:
    """The line they answer, as the request puts it: words said aloud, quoted once, or a deed told of the one who does it."""
    from scenes import markup
    text = said.strip()
    if len(text) > 1 and text[0] in '"“' and text[-1] in '"”':
        text = text[1:-1].strip()
    elif deed := markup.told_deed(text):
        return deed
    return V["said"].format(said=text.replace('"', "'"))


def listed(know) -> str:
    """What they know that bears on it, as the request puts it: nothing, the one thing, or a line for each."""
    return V["nothing"] if not know else know[0] if len(know) == 1 else "\n- " + "\n- ".join(know)


def laid_out(who: str, around: str, know: str, shape: str, said: str, for_: str, must: str = "", gift: str = "", more: str = "") -> str:
    """One asking, a sample's or this one's: `shape` in words, and last what is answered."""
    return (f"WHO: {who}\nAROUND: {around}\nKNOW: {know}\n" + (f"MUST SAY: {V['must_say'].format(said=plain(must).replace(chr(34), chr(39)))}\n" if must else "")
            + (f"MUST DO: {V['must_do'].format(gift=gift)}\n" if gift else "") + f"FOR: {for_}\n" + more + f"SHAPE: {shape}\n\n{said}")


def _form(passage: str) -> tuple[str, str]:
    t = passage.strip()
    return "said" if t[:1] in '"“' else "done", "said" if t[-1:] in '"”' else "done"


def mine(voice: Voice) -> list[str]:
    """This person's own passages of this talk, among the last on the page, the oldest first."""
    said = {w for _, w in voice.talk}
    return [p for p in voice.shown if words(p) and words(p) in said]


def _free_for(kind: str, ask: str) -> str:
    return f"{V['kinds'][kind]['for'].replace('{ask}', ask)} {V['free_for']}"


def so_far(voice: Voice, first: str = "") -> list[tuple[str, str]]:
    """The last of this talk as earlier turns, whole where a passage is still on the page. (f1055) What they said that answered nobody stands
    under `first`; with none, it is left out."""
    whole = {words(p): p for p in voice.shown}
    lines = [(line_said(said) if said else first, whole.get(theirs) or f'"{theirs}"') for said, theirs in voice.talk if theirs and (said or first)]
    return lines[-int(V["turns"]):]


def turns_of(kind: str, voice: Voice, free: bool, dice) -> list[tuple[str, str]]:
    """The earlier turns: the sample exchanges asked the way this one is, those of this kind of line last and so nearest, then the talk so
    far. Beside kept words a sample's words are given it as they are said."""
    kinds = V["kinds"]
    pool = [s for s in V["samples"] if not free or s["kind"] in V["free"] and not s.get("kept")]
    others = [s for s in pool if s["kind"] != kind]
    dice.shuffle(others)
    shown = others[:int(V["other_samples"])] + [s for s in pool if s["kind"] == kind]
    out = []
    for s in shown:
        what = (dict(know=s["know"], for_=_free_for(s["kind"], V["asks"][0])) if free
                else dict(know=V["nothing"], for_=V["kept_for"], must=words(s["passage"])))
        out.append((laid_out(s["who"], s["around"], shape=V["shapes"][s["shape"]]["text"], said=line_said(s["said"]), **what), s["passage"]))
    return out + so_far(voice)


def known(reply, voice: Voice) -> list[str]:
    """Whom this town has for what would help, for a kind that is told so."""
    return (voice.helpers.get(reply.need) or []) if V["kinds"][reply.heard_as].get("helpers") else []


def dealt(voice: Voice, dice) -> list[str]:
    """What is in reach that a passage is told of: (f1091) one of the things the game knows to be here, when there are any, and the rest of
    what such a place has."""
    here = [dice.choice(voice.here)] if voice.here else []
    return here + dice.sample(voice.around, min(int(V["around"]) - len(here), len(voice.around)))


def request(reply, voice: Voice, speech: str, free: bool, gift: str, dice) -> str:
    """What is asked, for this line: the shape and what is in reach dealt from `dice`, the same on a rerun."""
    row, shapes, past = V["kinds"][reply.heard_as], V["shapes"], mine(voice)
    parted = lambda s: shapes[s]["opens"] == shapes[s]["closes"] == "said"
    pool = [s for s in row["shapes"] if (voice.sights or not shapes[s].get("scenery")) and (free or len(sentences(speech)) > 1 or not parted(s))]
    if past:
        pool = [s for s in pool if (shapes[s]["opens"], shapes[s]["closes"]) != _form(past[-1])] or pool
    shape = dice.choice(pool)
    near = dealt(voice, dice)
    more = V["only"] + "\n"
    if shapes[shape].get("scenery"):
        near.append(dice.choice(voice.sights))
        more = ""
    more += f"WHAT THEY DO: {V['move'].format(move=V['moves'][dice.choice(V['moved_by'][reply.heard_as])])}\n"
    ask, know = dice.choice(V["asks"]), known(reply, voice) if free else []
    return laid_out(voice.who(not (voice.decided or reply.intent in V["keeps_back"])), "; ".join(near) or V["nothing"], listed(know), shapes[shape]["text"],
                    "\n".join(x for x in (voice.did, line_said(voice.said)) if x), _free_for(reply.heard_as, ask) if free else V["kept_for"], must="" if free else speech, gift=gift, more=more)


def held_to(first: str, voice: Voice) -> str:
    """What the names in a passage are held to: the request, and this talk so far."""
    return "\n".join([first, *(f"{a} {b}" for a, b in voice.talk)])


# ---------- what comes back

def _loose(speech: str, table: str = "loosen") -> str:
    """One run of spoken words with the contractions people make (or by another table), a sentence's capital kept."""
    def small(m, short):
        out = m.expand(short)
        return out[:1].upper() + out[1:] if re.sub(r"\W", "", m[0])[:1].isupper() else out
    for pattern, short in V[table]:
        speech = re.sub(pattern, lambda m, short=short: small(m, short), speech, flags=re.I)
    return speech


def unslurred(speech: str) -> str:
    """The line with its dropped letters put back, but for what stands in single quotes: a name, a sign's words."""
    bits = re.split(r"((?<!\w)['‘](?!(?:em|bout|round|til|tis|twas|cause)\b)\w.*?['’](?!\w))", speech, flags=re.I)
    return "".join(b if i % 2 else _loose(b, "unslur") for i, b in enumerate(bits))


def loosen(passage: str) -> str:
    """The words said aloud as people say them, never at a sentence's end ("That's what it is.")."""
    from engine import verdicts
    return verdicts.QUOTED.sub(lambda m: _loose(m[0]), passage)


def own_words(passage: str, speech: str) -> str:
    """The passage with each of its quotations put back as the reply has it, letter for letter; "" when they are not the reply's words, all
    of them in its order, or are parted where it has no mark. Parted inside a sentence, they are put together after what is done."""
    from engine import verdicts
    speech = speech.replace('"', "'").strip()
    cuts = [0, *(m.start() for m in re.finditer(r"(?<=\s)\S*\w", speech)), len(speech)]      # where a word opens
    at, out, last, broken = 0, [], 0, False
    for q in verdicts.QUOTED.finditer(passage):
        said = level(q[1] if q[1] is not None else q[2])
        end = next((c for c in cuts if c > at and level(speech[at:c]) == said), None) if said else None
        if end is None:
            return ""
        bit = speech[at:end].strip()
        if end < len(speech) and bit[-1:].isalnum():        # broken off where the reply has no mark
            return ""
        broken = broken or end < len(speech) and bit[-1:] not in ".!?…"
        out += [passage[last:q.start()], f'"{bit}"']
        at, last = end, q.end()
    if at != len(speech):
        return ""
    if broken and not re.search(V["tag"], passage):           # (a tag belongs inside a sentence: "The boat goes," Jory says, "at noon.")
        done = " ".join(x for x in (*(p.strip() for p in out[::2]), passage[last:].strip()) if x)
        opens = not re.match(r"(?:and|or|but|with|without|as|while|then|says?|adds?|asks?|calls?)\b", done, re.I)      # no piece of a sentence
        return f'{done[:1].upper()}{done[1:]} "{speech}"' if opens and done[-1:] in ".!?" else ""
    return "".join(out) + passage[last:]


def mended(passage: str) -> str:
    """What they do with the table's worn turns put plainly, the words said left alone."""
    def change(t: str) -> str:
        for pattern, short in V["swaps"]:
            t = re.sub(pattern, short, t)
        return t
    return around_words(passage, change)


FIGURES = "none one two three four five six seven eight nine ten".split()


@functools.cache
def _lands() -> re.Pattern:
    """(f1163) A blow told as landing on a foe, by any name the game has for one."""
    from engine import combat, phantoms
    foes = {w for name in phantoms._bestiary().values() for w in name.lower().split()[-1:]} | {*combat.RULES["beast_words"], *combat.RULES["beast_parts"]}
    return re.compile(V["lands"].replace("{foe}", "|".join(rf"{re.escape(w)}(?:e?s)?" for w in sorted(foes))), re.I)


def misses_shown(text: str, D: dict | None = None) -> list[str]:
    """The ways and figures a gesture shows that the words do not hold ("north" is held by "northern", "four" by "4")."""
    said = level(words(text))
    told = lambda w: re.search((D or V)["side_told"].replace("{side}", w), " ".join(said)) if w in ("left", "right") else any(x.startswith(w) or w in FIGURES and x == str(FIGURES.index(w)) for x in said)
    return [m[0] for m in re.finditer((D or V)["shown"], action(text), re.I) if not told((m[1] or m[2] or m[3]).lower())]


def misses(npc, text: str, gift: str, given: str, known_, tells: list[str], hands=()) -> list[str]:
    """Why a passage will not do, beside its kept words, a line each as the next asking says it. gift: what is to pass, and has to be shown;
    hands (f1054): what has passed already, and may be."""
    from engine import phantoms, purse, truth
    from npc import passing
    A, done = V["again"], action(text)
    out = [A["tells"].format(line=t) for t in tells]
    if re.search(r"[\"“”‘]|(?<!\w)'\w", done):
        out.append(A["marks"])
    went = passing.passed(done, gift, words(text))
    if gift and passing.head(gift) not in went:
        out.append(A["gift"].format(gift=gift))
    if wrong := passing.refused(went, gift, *hands):
        out.append(A["handed"].format(what=", ".join(wrong)))
    if m := re.search(V["retells"], done, re.I):
        out.append(A["retells"].format(what=m[0]))
    if m := _lands().search(done):
        out.append(A["lands"].format(what=m[0]))
    if m := re.search(V["for_you"], done, re.I):
        out.append(A["for_you"].format(what=m[0]))
    if untold := misses_shown(text):
        out.append(A["retells"].format(what=", ".join(untold)))
    if stranger := truth.coined(done, given, set(known_) | set(re.findall(r"\w+", npc.name.lower()))):
        out.append(A["unknown"].format(name=stranger))
    if ghost := phantoms.found("npc_voice", done, given):
        out.append(phantoms.reason(ghost) + ".")
    if moved := purse.found("npc_voice", done):
        out.append(moved.rstrip(".") + ".")
    return out


def moves(text: str, who: str = "") -> list[set[str]]:
    """What is done in a passage, a set of its telling words for each movement ("He sets the file down and folds his arms" is two), less
    those they are called by (`who`)."""
    from engine import relevance
    S = V["style"]
    apart = relevance.STOP | set(S["no_part"]) | {relevance.stem(w) for w in re.findall(r"[a-z]{3,}", who.lower())}
    return [bag for part in re.split(S["parts"], action(text).lower())
            if (bag := {relevance.stem(w) for w in re.findall(r"[a-z]{3,}", part)} - apart)]


def faults(text: str, past: list[str], free: bool, who: str = "") -> list[str]:
    """What costs a sound passage a second asking, a line each: a stock word, or a movement they made in one of their last passages.
    Nothing else of its style does. Of kept words only what is done counts."""
    S, A = V["style"], V["again"]
    old = [bag for p in past[-int(S["within"]):] for bag in moves(p, who)]
    same = [bag for bag in moves(text, who) if any(bag == o or len(bag & o) >= 2 and len(bag & o) >= S["repeats"] * len(bag) for o in old)]
    out = list(dict.fromkeys(A["stock"].format(words=m[0]) for m in re.finditer(S["stock"], text if free else action(text), re.I)))
    if same:
        kept = set().union(*same)
        from engine import relevance
        again = dict.fromkeys(w for w in re.findall(r"[a-z]{3,}", action(text).lower()) if relevance.stem(w) in kept)
        out.append(A["repeats"].format(words=", ".join(again)))
    return out


def passage(npc, reply, voice: Voice, context: dict) -> str:
    """The decided reply as a passage, "" when it stands as it is, less the judging sentences cut from it. context: the checks of the
    request it came of (npc/life.py reply_request). How it ended, and why, is kept with the turn's row (engine/turnlog.py voiced). (f1055) One
    standing by a fight has words alone, so beside decided ones nothing is left to write."""
    if getattr(reply, "heard_as", "") not in V["kinds"] or not level(reply.speech):
        ended(npc, "none", "draft", getattr(reply, "heard_as", ""), reply.intent, ["no kind of line was read, or the reply has no words"])
        return ""
    reply.speech = unslurred(reply.speech)
    reply.speech, free = settled(reply, voice)
    if free and voice.own:
        from npc import unasked
        text = unasked.answer(npc, reply, voice, context)
    else:
        text, came, why = ("", "draft", []) if voice.beside else _tried(npc, reply, voice, context, free)
        ended(npc, "free" if free else "kept", came, reply.heard_as, reply.intent, why)
    if voice.beside and not text:
        text = '"' + reply.speech.replace('"', "'") + '"'
    return text


def ended(npc, how: str, came: str, kind: str, intent: str, why: list[str]) -> None:
    """How one ended, written once an operation however often that runs again (engine/asked.py compute)."""
    from engine import asked, turnlog
    from ui import console

    def note():
        turnlog.voiced(npc=npc.id, ended=came, words=how, kind=kind, intent=intent, why=why)
        console.debug(f"voiced: {npc.name}: {came}; words {how}; {kind}, {intent}; {' | '.join(why) or 'nothing missed'}")
    asked.compute("voice_ended", note)


def nth(n: int) -> str:
    """The name of a try, as the turn's row keeps it."""
    return ("first", "second")[n] if n < 2 else f"try {n + 1}"


def _tried(npc, reply, voice: Voice, context: dict, free: bool) -> tuple[str, str, list[str]]:
    """(the passage or "", which try it came of or "draft", what each try missed)."""
    from engine import asked, streams, verdicts
    from llm.contracts import NPCVoice
    from llm.gateway import LLMError, generate
    from npc import unasked
    dice = streams.keyed("voiced", npc.id, npc.id, len(voice.talk))
    given_away = voice.gift(reply.gives, reply.intent)
    gift, past, A = given_away.name if given_away is not None else "", mine(voice), V["again"]
    first = request(reply, voice, reply.speech, free, gift, dice)
    turns = (unasked.turns(voice, unasked.Moment(reply.heard_as, said=voice.said), dice, kept=True) if voice.own      # (f1055) after their own exchanges
             else turns_of(reply.heard_as, voice, free, dice))
    given = held_to(first, voice)
    checks = {**{k: v for k, v in context.items() if k not in ("kit", "uncontracted_ok")}, "given_also": [*context.get("given_also", ()), given],      # (f1033) no kit is asked for
              "kept": not free}
    good, ask, more, reasons = [], first, [], []
    for n in range(int(V["tries"])):
        try:
            raw = generate("npc_voice", V["system"], ask, NPCVoice, retries=1, validation_context=checks, max_tokens=config.PROSE_MAX_TOKENS,
                           _quiet=True, turns=turns + more).passage.strip()
        except LLMError as e:
            reasons.append(f"try {n + 1}: no answer ({e})")
            break
        judged, tells = [], []
        if free:
            judged = asked.compute("voice_verdicts", lambda: verdicts.found(loosen(raw), confided=reply.heard_as in V["told"]))
            text = mended(verdicts.cut(loosen(raw), judged))
            tells = telling(words(text), reply.heard_as, voice, known(reply, voice))
            if tells and n + 1 == int(V["tries"]):                # the last asking: what tells is taken out, and the rest stands
                reasons.append(f"try {n + 1}: cut: {' '.join(tells)}")
                text, tells = verdicts.cut(text, tells), []
            why = misses(npc, text, gift, given, checks.get("known") or (), tells) if text else [A["empty"]]
        else:
            text = mended(own_words(raw, reply.speech))
            why = ([] if text else [A["kept"].format(said=plain(reply.speech).replace('"', "'"))]) + misses(npc, text or raw, gift, given, checks.get("known") or (), [])
        style = [] if why else faults(text, past, free, voice.label)          # what is missing first, and nothing beside it to answer
        if not why:
            good.append((len(style), n, text))
            if not style:
                break
        said = [*why, *style, *(A["judged"].format(line=line) for line in judged[:1])]
        reasons.append(f"try {n + 1}: {' '.join(said)}")
        ask = " ".join([*said, A["only_do"] if not free else A["do"] if judged else A["write"]])
        more = [(first, raw)]
    if not good:
        return "", "draft", reasons
    _, n, best = min(good, key=lambda x: x[:2])
    return best, nth(n), reasons


# ---------- the table

def problems(D: dict | None = None) -> list[str]:
    """The start-up check of data/rules/voiced.yaml."""
    from typing import get_args
    from engine import truth
    from llm.contracts import NPCReply
    from npc import letters, passing, prompts, unasked
    D = V if D is None else D
    out: list[str] = []

    def need(ok, what: str) -> None:
        if not ok:
            out.append(f"voiced.yaml {what}")
    text = lambda x: isinstance(x, str) and bool(x.strip())
    whole = lambda x: isinstance(x, int) and not isinstance(x, bool) and x > 0
    number = lambda x: isinstance(x, (int, float)) and not isinstance(x, bool) and x >= 0

    def holds(where: str, line, *slots: str) -> None:
        need(text(line) and all("{" + s + "}" in line for s in slots), f"{where}: needs words" + (f" with {{{'}, {'.join(slots)}}}" if slots else ""))
    try:
        need(isinstance(D.get("enabled"), bool), "enabled: true or false")
        kinds, shapes, needs, free, samples = D["kinds"], D["shapes"], D["needs"], D["free"], D["samples"]
        need(free and set(free) <= set(kinds), "free: kinds of the table")
        for s, row in shapes.items():
            need(text(row.get("text")) and row.get("opens") in ("said", "done") and row.get("closes") in ("said", "done"),
                 f"shapes.{s}: needs text, and opens and closes, said or done")
        for k, row in kinds.items():
            need(text(row.get("reads")) and text(row.get("speech")), f"kinds.{k}: needs reads and speech")
            need(k not in free or text(row.get("for")) , f"kinds.{k}: a free kind needs for")
            need(isinstance(row.get("says", []), list), f"kinds.{k}.says: patterns")
            need(row.get("shapes") and set(row["shapes"]) <= set(shapes), f"kinds.{k}.shapes: some of {', '.join(shapes)}")
            need(any("done" in (shapes[s]["opens"], shapes[s]["closes"]) for s in row.get("shapes") or () if s in shapes), f"kinds.{k}.shapes: one that a single sentence can take")
            need(any(s.get("kind") == k and (k not in free or not s.get("kept")) for s in samples), f"kinds.{k}: a sample of its own")
        known = set(truth.TRADES) | set(truth.TOWN_BUILDINGS)
        need("none" in needs and not needs["none"], "needs.none: there, and empty")
        for k, trades in needs.items():
            need(set(trades or ()) <= known, f"needs.{k}: trades and buildings of a town ({', '.join(sorted(set(trades or ()) - known))} is none)")
            need(k == "none" or trades and text(D["need_words"].get(k)), f"needs.{k}: needs a trade and its need_words")
        for i, s in enumerate(samples):
            where, says = f"samples {i + 1}", s.get("passage") or ""
            need(s.get("kind") in kinds and s.get("shape") in shapes, f"{where}: its kind and its shape are of the table")
            need(all(text(s.get(f)) for f in ("who", "around", "know", "said", "passage")), f"{where}: needs who, around, know, said and passage")
            need(words(says) and says.count('"') % 2 == 0, f"{where}: its passage says something, in double quotes")
            gives = passing.refused(passing.passed(action(says)))
            need(not gives, f"{where}: hands the stranger something to keep ({', '.join(gives)})")
            need(not re.search(D["retells"], action(says), re.I), f"{where}: what they do tells what they say")
            need(not misses_shown(says, D), f"{where}: a way or a figure is shown that the words do not hold")
            if s.get("kind") in free and not s.get("kept") and D["plain"] == V["plain"]:
                tells = telling(words(says), s["kind"], Voice(label="", head="", said=s["said"]), [s["know"]] if s["know"] != D["nothing"] else [])
                need(not tells, f"{where}: its words tell something ({' '.join(tells)})")
        for where, line in strings(D):
            need(not DASH.search(line), f"{where}: a dash")
        for k, slots in {"reads": ["kinds", "needs"], "speech": ["kinds"], "said": ["said"], "must_say": ["said"], "must_do": ["gift"], "move": ["move"], "system": [], "nothing": [], "only": [],
                         "kept_for": [], "free_for": [], "own_trade": ["role"], "called": ["name"]}.items():
            holds(k, D[k], *slots)
        for k, slots in {"kept": ["said"], "gift": ["gift"], "handed": ["what"], "lands": ["what"], "for_you": ["what"], "tells": ["line"], "marks": [], "retells": ["what"], "judged": ["line"],
                         "empty": [], "unknown": ["name"], "stock": ["words"], "repeats": ["words"], "write": [], "only_do": [], "do": []}.items():
            holds(f"again.{k}", D["again"][k], *slots)
        for k, slots in {"system": ["manner"], "manner": [], "brings": [], "wrong_one": ["name", "is", "never"], "wrong_you": ["word"], "no_kin": ["kin"], "no_stranger": [], "not_known": [], "asks_after": [], "not_sure": [], "asks_fact": [], "sum": [], "wrong_sum": ["sum"], "points_back": [], "thinks": [], "said_before": ["lines"], "nearly": ["lines"], "tells": ["tells"], "asks": ["what"], "last": ["asks"], "answer": [], "happened": ["happened"], "left_out": ["left"],
                         "again": [], "words": [], "only": ["asks"], "first": [], "before": [], "plainly": ["answer"], "had": [],
                         "takes": ["meant"], "takes_up": ["asked"], "unsaid": ["asked"], "echoed": []}.items():
            holds(f"unasked.{k}", D["unasked"][k], *slots)
        for k in ("only_speak", "floor", "fights", "waits", "waits_all", "waits_other"):
            holds(f"unasked.standing_by.{k}", D["unasked"]["standing_by"][k])
        for k in ("near", "heard", "clears", "strikes"):
            holds(f"unasked.standing_by.{k}", D["unasked"]["standing_by"][k], "foe")
        for k, slots in {"system": ["they", "them"], "ask": ["true", "talk", "said", "drafts", "THEM"], "turn": ["said", "name", "passage"], "none": []}.items():
            holds(f"unasked.chooses.{k}", D["unasked"]["chooses"][k], *slots)
        for k in ("apart", "known", "quiet"):
            holds(f"unasked.let_be.{k}", D["unasked"]["let_be"][k])
        need(isinstance(D["unasked"].get("beasts"), list) and D["unasked"]["beasts"] and all(map(text, D["unasked"]["beasts"])), "voiced.yaml unasked.beasts: the words for a beast")      # (f1180)
        need(D["unasked"]["kin"] and all(isinstance(g, list) and g and all(map(text, g)) for g in D["unasked"]["kin"]), "unasked.kin: groups of words")
        U = D["unasked"]                                     # (f1182)
        need(whole(U.get("doing_kept")) and isinstance(U.get("doing_plain"), list) and all(map(text, U["doing_plain"])), "voiced.yaml unasked: doing_kept, a whole number above 0, and doing_plain, words")
        need("(?P<thing>" in str(U.get("shows_them")) and set(U.get("keeps_it") or {}) == {"done", "given_back", "said"} and all(map(text, U["keeps_it"].values())),
             "voiced.yaml unasked: shows_them, with its thing, and keeps_it: done, given_back and said")
        need(whole(D["unasked"]["chooses"]["turns"]) and 0 < D["unasked"]["chooses"]["stale"] <= 1, "unasked.chooses: turns, a whole number above 0, and stale, a share")
        need(D["unasked"]["moods"] and all(map(text, D["unasked"]["moods"])), "unasked.moods: words")
        for k in ("open_minutes", "answer_chars", "drafts", "keeps_lines", "tells_lines", "still", "line_chars"):
            need(whole(D["unasked"][k]), f"unasked.{k}: a whole number above 0")
        out += [f"voiced.yaml unasked.{x}" for x in unasked.problems(D["unasked"])]
        out += [f"voiced.yaml letters.{x}" for x in letters.problems(D["letters"])]
        for k in ("around", "turns", "other_samples", "tries"):
            need(whole(D.get(k)), f"{k}: a whole number above 0")
        need(D["asks"] and all(map(text, D["asks"])), "asks: what is asked after, a line each")
        intents = set(get_args(NPCReply.model_fields["intent"].annotation))
        need({"withhold", "lie"} <= set(D["keeps_back"]) <= set(D["decides"]) <= intents, f"keeps_back: withhold and lie at least, each in decides, those some of {', '.join(sorted(intents))}")
        need(number(D["trust"]["high"].get("from")) and number(D["trust"]["low"].get("below")), "trust: high.from and low.below, numbers")
        for k in ("on_the_spot", "measures", "idle", "aims", "stays", "touches", "shows", "lifts", "looks", "gets", "slides", "goes", "boards", "not_with", "packed", "bags", "held_by"):
            need(D["passing"][k] and all(map(text, D["passing"][k])), f"passing.{k}: words (one that reads as yes, no, on or off in quotation marks)")
        for k in ("to", "sent_words", "words", "known_as"):
            need(D["plain"][k] and all(map(text, D["plain"][k])), f"plain.{k}: words (one that reads as yes, no, on or off in quotation marks)")
        need(set(D["moved_by"]) == set(kinds) and all(m and set(m) <= set(D["moves"]) for m in D["moved_by"].values()), "moved_by: every kind, with rows of moves")
        need(set(D["told"]) <= set(free), "told: kinds that are free")
        need(all(map(text, D["moves"].values())), "moves: words")
        need(D["plain"]["not_asked"] and all(map(text, D["plain"]["not_asked"])), "plain.not_asked: words")
        need(D["others"] and all(map(text, D["others"])), "others: words")
        need(number(D["style"]["repeats"]) and 0 < D["style"]["repeats"] <= 1, "style.repeats: a share, above 0 and at most 1")
        need(type(D["style"]["within"]) is int and D["style"]["within"] > 0, "style.within: a whole number, above 0")
        for where, pattern in [("plain", p) for p in (*D["plain"]["whole"], *(D["plain"][k].replace("{spot}", "x") for k in ("clause", "asked", "sent")), D["plain"]["no_question"].replace("{clause}", D["plain"]["clause"]), *(p for k in kinds.values() for p in k.get("says", ())))] \
                + [("retells", D["retells"]), ("style.stock", D["style"]["stock"])] + [("plain.new", D["plain"]["new"]), ("tag", D["tag"]), ("lands", D["lands"]), ("for_you", D["for_you"]), ("shown", D["shown"]), *((f"passing.{k}", D["passing"][k]) for k in ("own_place", "lets_go", "says_take")), ("plain.asserts", D["plain"]["asserts"]), ("plain.open", D["plain"]["open"].replace("{spot}", "x")), ("side_told", D["side_told"].replace("{side}", "left")), ("plain.never_asked", D["plain"]["never_asked"])] + [(t, p) for t in ("loosen", "swaps", "unslur") for p, _ in D[t]]:
            try:
                re.compile(pattern)
            except re.error as e:
                need(False, f"{where}: '{pattern}' is no pattern ({e})")
        prompts.plainly(prompts.CONVERSATION_SYSTEM, D["speech"])
    except (KeyError, TypeError, AttributeError, ValueError, re.error) as e:
        out.append(f"voiced.yaml: its shape is broken ({type(e).__name__}: {e})")
    return out


def strings(value, path: str = "") -> list[tuple[str, str]]:
    """Every string of a table with where it stands."""
    if isinstance(value, dict):
        return [x for k, v in value.items() for x in strings(v, f"{path}.{k}".strip("."))]
    if isinstance(value, list):
        return [x for i, v in enumerate(value) for x in strings(v, f"{path} {i + 1}")]
    return [(path, value)] if isinstance(value, str) else []
