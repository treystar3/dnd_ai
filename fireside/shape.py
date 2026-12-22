"""The shapes the model's answers take, written straight as the grammar llama.cpp samples under. An answer that does not fit cannot be
written, so nothing here is checked again afterwards, repaired or sent back. The page's rules are held the same way: no dash and no
mark-up can reach a passage, because the letters are not there to write it with."""
from __future__ import annotations

import json
import re
from collections.abc import Collection, Iterable
from dataclasses import dataclass, field

from fireside import rules
from fireside.scene import FAR, NEAR, ahead, held, hour, hours, there, when
from fireside.words import NOBODY, gives_away, mention, names, newcomers, own, plain, speaks_of, strangers
from fireside.world import AWAY, LEARNED, LETTER, YOU, Thing, World

DASHES, MARKS, NEXT = "\u2012\u2013\u2014\u2015\u2212-", "()}[]<>#*_|\\", "{`"
HYPHEN = r'"-" [0-9A-Za-z\u00C0-\u024F]'                       # the only place for one: inside a word
RUN = rf'[^"\\\x00-\x1F\x7F\u2012-\u2015\u2212()⟨⟩.!?-] | {HYPHEN}'       # ( and ) are for codes, and ⟨ and ⟩ for the shapes themselves
# a passage is a sentence at the least, and going straight on to the ledger says that it is over
PROSE = rf'''root ::= ink{{40,40}} ink* ([{{`] [^\x00]*)?
ink ::= [^\x00-\x09\x0B-\x1F\x7F\u2012-\u2015\u2212(){{}}\[\]<>#*_|`\\-] | {HYPHEN}'''


def wrong(letters: str) -> re.Pattern:
    """What writes one of these. A hyphen is one only by itself."""
    return re.compile(rf'[{re.escape(letters.replace("-", ""))}]|--|\s-|-[\s"\u201d.,;:!?]')


# ---- a small language of shapes. One that has nothing to choose from is no shape, "", and neither is a form that would need it

def word(s: str) -> str:
    return json.dumps(s, ensure_ascii=False)


QUOTE = r'"\""'                                                 # what every string begins and ends with


def text(most: int = 320, start: str = "") -> str:
    """Words. The model is told in words how long; this is only where it would be running on."""
    return rf'"\"{start}" run ink{{0,{most - 1}}} {QUOTE}'


def begun(start: str, most: int = 80) -> str:
    """Those words, and whatever it takes to know who is meant."""
    return rf'"\"{start}" (" " run{{1,{most}}})? {QUOTE}'


def sentence(start: str = "", least: int = 1) -> str:
    """One and no more. It can stop only to end."""
    return rf'"\"{start}" run{{{least},320}} [.!?]? {QUOTE}'


def pick(*options: str) -> str:
    """One of these and nothing else."""
    return "(" + " | ".join(word(word(o)) for o in dict.fromkeys(options)) + ")" if options else ""


def one(w: World, *codes: str) -> str:
    """One of these, by its name as it is listed: how everything the model points to is something that is there."""
    return f"⟨{pick(*map(w.called, codes))}⟩" if codes else ""


def spoken(told: str, but: Iterable[str] = ()) -> str:
    """A name in the words of what was told, as they stood there or small, but those: what it never spoke of, nobody can write down, and
    nobody gets a name by being written large."""
    used = [part for whole in re.findall(r"[^\W_]+(?:['\u2019-][^\W_]+)*", told) for part in (whole, *re.split("['\u2019-]", whole))]
    words = dict.fromkeys(form for x in (*used, "a", "the", "of", "with") if x not in but for form in (x, x[0].lower() + x[1:]))
    one = "⟨" + " | ".join(map(word, words)) + "⟩"
    return f'{QUOTE} {one} (" " {one}){{0,7}} {QUOTE}'


def number(digits: int = 3) -> str:
    return rf"[1-9] [0-9]{{0,{digits - 1}}}"


def form(**fields: str) -> str:
    return '"{" ' + ' ", " '.join(f"{word(word(k) + ': ')} {v}" for k, v in fields.items()) + ' "}"' if all(fields.values()) else ""


def either(*shapes: str) -> str:
    return "(" + " | ".join(f"({s})" for s in shapes if s) + ")" if any(shapes) else ""


def rows(item: str, most: int, least: int = 0) -> str:
    more = f'⟨{item}⟩ (", " ⟨{item}⟩){{{max(least - 1, 0)},{most - 1}}}'       # ⟨ ⟩: a rule of its own, as the server repeats no long one
    return '"[]"' if not item else f'"[" {more} "]"' if least else f'"[" ({more})? "]"'


def these(*items: str) -> str:
    return '"[" ' + ' ", " '.join(f"⟨{i}⟩" for i in items) + ' "]"' if items else '"[]"'


def grammar(shape: str) -> str:
    named = [f"run ::= {RUN}", "ink ::= run | [.!?]"]
    while inner := re.search("⟨([^⟨⟩]*)⟩", shape):
        shape = shape.replace(inner[0], f"r{len(named)}")
        named.append(f"r{len(named)} ::= {inner[1]}")
    return "\n".join([f"root ::= {shape}", *named])


def read(answer: str) -> dict:
    """An answer, with whatever it names by the code alone. Nothing else in it stands in brackets."""
    return json.loads(re.sub(r'"[^"()]*\((\w+)\)"', r'"\1"', answer))


def written(w: World, answer: dict) -> str:
    """And back again, as the model wrote it, letter for letter, so the server knows it for what it has already read."""
    return re.sub(rf'"([a-z]\d+|{YOU})"', lambda code: word(w.called(code[1])), json.dumps(answer, ensure_ascii=False))


NEW = r'"\"new: " ink{3,60} "\""'                               # a place nobody has named before
DEED = r'"\"" [a-z] run{3,160} "\""'                           # what somebody does, without who does it
PRONOUN, WANTS = pick("he", "she", "they", "it"), text(start="wants to ")
LYING, LAID, GONE, DEAD, FELL, ELSE, NOWHERE, ALONE = "lying here", "put down here", "gone", "here, dead", "dead", "something else", "nowhere", "nobody"
STILL = "still on you"                                          # what you had and have: `you` alone, the 12B left her cloak on the floor by her bed
WITH_YOU = "walks with you"                                     # somebody whose place is "you": the 12B takes that for standing next to you
A_PLACE, A_WORD, WANTS_NOW, KNOWS, CHANGED, TIME = "a place", "a word and not a name", "wants now", "was told or saw", "changed", "time"
PAID, OWED, SPOKEN_OF = "handed over", "owed from now on", "only spoken of"     # what became of silver
# each question has a no of its own: the 12B goes on with the one it gave last
NO = BEFORE, SAME, NO_MORE, NO_NEWS, NO_WISER, AS_IT_WAS = ("as before", "the same", "nothing else", "nothing new", "nothing they did not know",
                                                            "all is as it was")
OTHER, COMMON, RARE = "not listed: ", "how common", "few have one"             # what they use, and is on no list
NEW_ONES, NO_ONE, A_THING = ("n1", "n2", "n3"), "a way of speaking", "a thing"      # who is in a passage and on no list
UNTIL = "until "                                                # and a time of day: how long somebody waits


def no(answer: str) -> bool:
    """Whether it says that there is nothing to say, by whichever word. What follows on one of those is no more than that, unless it is a but."""
    return (plain(answer).removesuffix(" else") in {*map(plain, NO), *NOBODY}
            or yet(answer) == answer and answer.lower().startswith(tuple(f"{x} " for x in NO if x != SAME)))


def yet(answer: str) -> str:
    """What it says after all: `all is as it was, but the gate is open` says that the gate is open."""
    return re.sub(rf"(?i)^(?:{'|'.join(NO)})(?:,(?: but| except(?: that)?)?| but| except(?: that)?) ", "", answer)


# ---- what is asked of it, drawn from the world as it stands, so every code in an answer is the code of something

def codes(w: World, place: Thing, line: str = "") -> list[str]:
    """All that is listed for a place: itself, who and what is there, what each holds, where it leads, what is unsettled, and, of yours, what
    is further off and who and what is elsewhere."""
    here, (people, things, ways) = place is w.here, there(w, place, line)
    away = [*w.others(line)[:FAR], *w.further(line)[:FAR], *w.left(line)[:FAR]] if here else []
    traits = w.at(YOU, "trait") if here else []

    def whole(t: Thing) -> list[Thing]:
        return [t, *(x for i in held(w, t, line) for x in whole(i))]
    near = [x for t in (*[w.you] * here, *people, *things) for x in whole(t)]
    return list(dict.fromkeys(t.id for t in (place, *near, *traits, *ways, *w.matters(), *away)))


def ruling(w: World, line: str = "") -> str:
    """Before anything is told. How far the answer goes is the verdict. When what it takes is not to be had, it ends there, and it cannot be.
    When nobody minds and nothing could come of it, it is sure. All else is for the dice. The 12B thinks as it writes and not sooner, so the
    order is what makes it think: what the deed needs before whether they can, and what could go wrong before what that costs."""
    listed, traits = codes(w, w.here, line), [t.id for t in w.at(YOU, "trait")]
    leaves = either(one(w, NOWHERE, *(c for c in listed[1:] if w.things[c].kind == "place")), NEW)
    minds = one(w, "nothing", *(t.id for t in (*w.people(), *w.matters()) if t.open and t.id in listed))
    told = [c for c in listed if c == w.here.id or w.things[c].kind != "place"]                      # of any other place only the name is shown
    bearing = one(w, *(c for c in told if w.things[c].kind in ("item", "person", "matter")), *(f.id for c in told for f in w.of(c)), ELSE)
    cost = one(w, *rules.HARM, "time", ELSE, *(i.id for i in held(w, w.you, line)), *(m.id for m in w.matters() if not m.hidden))
    reason, takes = form(why=sentence(), **{"is": bearing}), pick(*rules.MINUTES, *(UNTIL + x for x in hours(w.minutes) if x != hour(w.minutes)))
    tries, needs = dict(tries=sentence("You ")), dict(needs=sentence("someone who can "))
    can = {"can they": one(w, "anybody can", *traits), "leaves for": leaves}
    cannot = {"can they": either(sentence("You have no "), sentence("There is no "))}
    sure = dict(against=pick("nothing"), badly=pick("nothing"), well=sentence(), takes=takes)
    dice = dict(against=minds, badly=sentence(least=len("nothing") + 1), cost=cost, trait=one(w, *traits, "none"), helps=rows(reason, 2),
                hinders=rows(reason, 2), well=sentence(), takes=takes)
    used = ({"with": one(w, "nothing", *Telling(w, w.here, listed).near("item"))},
            {"with": text(80, OTHER), COMMON: pick("such things lie about here", "anybody has one", RARE)})
    return either(*(form(**tries, **thing, **needs, **so) for thing in used for so in (can | sure, can | dice, cannot)))


@dataclass
class Telling:
    """What was told of a place, and the shape of what is written down of it, asked for one thing at a time: the 12B forgets what it is not
    asked after, and goes on for as long as a list lets it."""
    w: World
    place: Thing                         # where it ended
    listed: list[str]                    # what was there as it began, and what is there now
    names: list[str] = field(default_factory=list)     # those it spoke that are nobody's yet
    met: list[str] = field(default_factory=list)       # and what it calls whoever it brought in without one
    name: str = text(80)                 # what somebody, something or somewhere new can be called
    came: bool = False                   # they have only just come there
    against: str = ""                    # who had to give way
    unspoken: Collection[str] = ()       # whom it does not speak of

    def ledger(self, asked: list[Thing], first: dict[str, str], last: dict[str, str]) -> str:
        """Who is in it that is not listed, by whatever they are called, then who each of those is, with those whose names it spoke, then how
        everybody and everything is left, and then the rest. Asked who is not listed, the 12B says nobody, so whoever the telling plainly brought
        in stands there already."""
        w, here = self.w, self.near("person")
        purses = [c for c in self.listed if w.things[c].kind == "item" and w.things[c].coins]
        lesser, others = [m for m in w.matters() if not m.tough], [c for c in here if c != YOU]
        known = [m for m in lesser if not m.hidden or self.place is not w.here]                          # what is hidden from you crowds out nothing
        folk = [c for c in self.listed if c == YOU or c[0] == LETTER["person"]]                          # wherever they are, and the dead too
        towns = [c for c in (self.place.id, *self.off()) if not own(w.things[c].name)]                   # which have no name of their own yet
        who = either(self.fresh(), form(**{"is": one(w, *folk)}), form(**{"is": pick(NO_ONE, A_THING)}))
        whose = f"⟨{either(self.fresh(), form(**{'is': pick(A_PLACE)}, look=text()), form(**{'is': one(w, *folk, *towns, A_WORD)}))}⟩"

        def whole(*codes: str) -> str:
            new = [*self.names, *codes]
            silver = either(*(form(silver=number(), **{"is": pick(what), "from": self.one(*here, *new, *giver), "to": self.one(*here, *new)})
                              for what, giver in ((PAID, purses), (OWED, ()))), form(silver=number(), **{"is": pick(SPOKEN_OF)}))
            return form(**first, **{"not listed": these(*map(begun, self.met), *[self.name] * (len(codes) - len(self.met)))},
                        **({"who that is": form(**dict.fromkeys(self.names, whose), **dict.fromkeys(codes, who))} if new else {}),
                        **{"as it ends": form(**{w.called(t.id): self.left(t, new) for t in asked}),
                           "silver": rows(silver, 2),
                           **({"to come": rows(form(who=self.one(*others, *new), will=DEED, **{"has to find": self.one(
                                 YOU, *others, *new, *self.off(), ALONE)}, within=pick(*rules.PACE)), 2)}
                              if len(known) < rules.THREADS else {})},
                        **({"ended": rows(one(w, *(m.id for m in lesser)), 2)} if lesser else {}), **last)
        return either(*(whole(*NEW_ONES[:n]) for n in range(len(self.met), min(len(self.met) + 2, len(NEW_ONES)) + 1)))

    def one(self, *codes: str) -> str:
        """One of these. Whoever is new goes by what the telling calls them, with their code behind it as everybody has. With the bare code to choose,
        the 12B paid a landlord with a lined face by handing `a man with a staff` the silver."""
        return either(one(self.w, *(c for c in codes if c not in NEW_ONES)),
                      *(self.name.removesuffix(QUOTE) + rf'" ({c})\""' for c in codes if c in NEW_ONES))

    def fresh(self) -> str:
        """Somebody who is new, alive or dead: here, or there where it began if you were carried off, or in a place that is as new as they are."""
        at = "here", self.place.id, *self.off(), *self.names, AWAY
        return either(person({"is": pick("alive")}, at=one(self.w, *at, *self.with_you())),
                      form(**{"is": pick("dead")}, look=text(), at=one(self.w, *at)))

    def left(self, t: Thing, new: list[str]) -> str:
        """How one of them is left. Each question is asked of what it can be asked of: only whoever is there can learn of anything or change their
        mind, and the dead do neither. Where something is so no longer, something else is, and nobody who had to give way thinks as before. What
        they were told begins with `that`: or else the 12B writes of a lie that they learned it was one.
        What the player's character is after can be over, but what they want next is for the player to say."""
        w, unlisted, so = self.w, form(name=self.name, look=text()), sentence(least=len(AS_IT_WAS if t.kind == "place" else NO_MORE) + 1)
        loose = [f.id for f in w.of(t.id) if f.loose or t is w.you and f.role in ("want", "unfinished")]
        last, dead = {"from now on": either(pick(NO_MORE), sentence())}, ""
        if t is w.you:
            first = {} if self.came else {"carried off to": either(one(w, NOWHERE, *self.off()), NEW)}
            first |= {"in hand": either(one(w, "nothing", *self.near("item")), unlisted), LEARNED: either(pick(NO_NEWS), sentence())}
        elif t.kind == "place":
            first, last = {"lying there": rows(unlisted, 3)} if t is self.place else {}, {CHANGED: either(pick(AS_IT_WAS), sentence())}
        else:
            first = {"at": self.got_to(t, new)}
            if t.kind == "person":
                dead = form(at=pick(DEAD, *[FELL] * (w.ground(t.id) != self.place.id)))
            if t.id in self.near("person"):
                mind = sentence("that ") if t.id == self.against else either(pick(BEFORE), sentence())
                first |= {KNOWS: either(pick(NO_WISER), sentence("that ")), **({regard(w): mind} if self.place is w.here else {}),
                          WANTS_NOW: either(pick(SAME), WANTS)}
        return either(form(**first, **({"so no longer": pick("nothing")} if loose else {}), **last),
                      form(**first, **{"so no longer": one(w, *loose)}, **dict.fromkeys(last, so)), dead)

    def got_to(self, t: Thing, new: list[str]) -> str:
        """Where it can be now that this is told, or they, alive: where it was, too. This place is here only for what is in it. For whoever walks with
        you, was left behind or is anywhere else it goes by its name. And only from here can anybody go away: whoever is somewhere else is there
        still. Nobody joins you without a word of them in the telling, and what somebody has on them does not lie here unless it was put down."""
        there = self.w.ground(t.id) == self.place.id
        if t.kind == "item":
            lies = LYING if t.at == self.place.id else LAID if there else self.place.id
            may = [lies, *(STILL if c == t.at == YOU else c for c in self.near("person", "item")), *new, *self.off(), *[AWAY] * there, GONE]
        else:
            joins = self.with_you() if t.at == YOU or t.id not in self.unspoken else []
            may = ["here" if t.at == self.place.id else self.place.id, *joins, *self.off(), *self.names, *[AWAY] * there]
        return self.one(*(c for c in (*([t.at] if t.at not in (self.place.id, YOU) else []), *may) if c != t.id))

    def near(self, *kinds: str) -> list[str]:
        """Who and what is there, or was where the telling began, and is not only thought of."""
        return [c for c in self.listed if self.w.things[c].kind in kinds and self.w.ground(c) in (self.listed[0], self.place.id)]

    def with_you(self) -> list[str]:
        """Along with the player's character, if they are there."""
        return [WITH_YOU] if YOU in self.near("person") else []

    def off(self) -> list[str]:
        """Next door, or in any other place."""
        return [c for c in self.listed if self.w.things[c].kind == "place" and c != self.place.id]


def spot(at: str, here: str) -> str:
    """Where that is, as a code."""
    return {"here": here, LYING: here, LAID: here, STILL: YOU, WITH_YOU: YOU}.get(at, at)


def regard(w: World) -> str:
    """What somebody makes of the player's character: asked by name, as then the 12B looks for it."""
    return f"thinks of {w.you.name}"


def kept(w: World, listed: list[str], told: str, done: str = "", came: bool = False, news: bool = False, against: str = "", minutes: int = 0) -> str:
    """The ledger of a turn, over what was there as it began and what is there now, less what is no more. It asks after whoever is there, and
    first after whoever was spoken of first, since the 12B goes on as it began: after the third who is as before, so is the fourth. Then after
    whatever was spoken of, in what was done or in the passage, the secrets there were words for, and what will be said of it, if there is
    news. But before all that what happened, in a line: it has that right, and the rest follows from it. And what time it is by then, after so
    many minutes, or no later than it was, or, when somebody in there slept until dawn, at dawn. A thing that is not there is spoken of only by
    the very word for it: loose shale is no shard of shale."""
    words, then = f"{done} {told}", w.minutes + minutes
    listed = [c for c in dict.fromkeys(listed + codes(w, w.here, words)) if w.things[c].at or w.things[c].kind == "place"]
    taken = [w.things[c].name for c in listed]
    people = sorted((p for p in w.people() if p.id in listed), key=lambda p: -1 if p.id == against else mention(words, p.name))[:NEAR]
    others = [t for c in listed if (t := w.things[c]).kind in ("person", "item", "place") and t not in (w.you, w.here, *people)
              and (names if t.kind == "item" and w.ground(c) != w.here.id else speaks_of)(words, t.name)]
    hidden = {f.id: [f.text] for c in listed for f in w.of(c) if f.hidden} | {c: [t.name, t.look] for c in listed if (t := w.things[c]).hidden}
    out = [id for id, secret in hidden.items() if any(gives_away(words, x, taken) for x in secret if x)]
    new = strangers(told, taken)[:5]
    last = {**({"found out": rows(one(w, *out, ELSE), 3)} if out else {}), **({"heard": text()} if news else {})}
    met, rest = newcomers(told, taken), told
    for one_more in met:                                                                             # `a man` is not the man you know
        rest = re.sub(re.escape(one_more), "", rest, count=1, flags=re.I)
    telling = Telling(w, w.here, listed, new, met[:len(NEW_ONES)], spoken(words, {x for n in (*taken, *new) for x in own(n)}), came, against,
                      [c for c in listed if not speaks_of(rest, w.things[c].name)])
    return telling.ledger([w.you, w.here, *people, *others], {"gist": text(), TIME: pick(*ahead(then), when(w.minutes))}, last)


def meanwhile(w: World, place: Thing, who: str = "") -> str:
    """The ledger of what went on somewhere else. It asks after all that is there, since nothing is told of it yet, and first after whoever did
    it."""
    listed = codes(w, place, w.things[who].name if who else "")
    inside = sorted((t for c in listed if (t := w.things[c]).kind in ("person", "item")), key=lambda t: t.id != who)
    return Telling(w, place, listed).ledger([place, *inside], {"told": text(900)}, {"heard": text()})


def person(first: dict[str, str], **more: str) -> str:
    return form(**first, pronoun=PRONOUN, look=text(), **more, wants=WANTS, manner=text(), secret=text(), tough=pick(*rules.TOUGH),
                purse=pick(*rules.PURSE))


def place(w: World, people: int, known: list[str]) -> str:
    who = {"people": rows(person(dict(name=text(60))), people, people)} if people else {}
    return form(look=text(), facts=rows(text(), 3, 1), **who, things=rows(form(name=text(80), look=text()), 4, 1),
                ways=rows(either(one(w, *known), NEW), 3, 1))


def trouble(where: str) -> str:
    return form(name=text(80), truth=text(), what=text(), then=text(), signs=rows(text(), 2, 2), at=where, pace=pick(*rules.PACE),
                tough=pick("hard", "fearsome"))


def beginning() -> str:
    """Three places and four people. Two are where the story opens, and at least one is not, so there is a world behind it from the first."""
    folk = [person(dict(name=text(60)), at=pick(*at)) for at in ("1", "1", "123", "23")]
    return form(places=rows(form(name=text(60), look=text(), fact=text()), 3, 3), people=these(*folk), matters=rows(trouble(pick(*"123")), 2, 2),
                now=text(500))


def fold(w: World, facts: list[str]) -> str:
    """Four of them, never one twice, and what is left of those in one line."""
    return form(these=these(*(one(w, *facts[n::4]) for n in range(4))), so=text())


HERO = form(name=text(60), pronoun=PRONOUN, look=text(), traits=rows(text(120), 3, 3), carries=rows(text(100), 3, 3), wants=WANTS, loose=text())
THREE = rows(text(200), 3, 3)
