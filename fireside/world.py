"""What is true. A world is a list of events and nothing else: the present is the events played in order, a save is the list on disk,
and taking a turn back is forgetting its end. Only five things can happen to a world: something comes into it, a field of something
changes, a fact becomes true, a fact stops being true, and a turn closes. What they are about is open; the shape is not."""
from __future__ import annotations

import json
import os
import time
from collections import Counter
from collections.abc import Iterable
from contextlib import contextmanager
from dataclasses import dataclass, field
from pathlib import Path
from random import Random

from fireside.words import speaks_of

LETTER = {"person": "p", "dead": "p", "place": "l", "item": "i", "trait": "t", "matter": "m"}
YOU, AWAY = "you", "away"                         # away: out of the story, until it brings them back
LEARNED = "learned"                               # what somebody was told or worked out, which is theirs alone until they say it
DEED = "deed"                                     # what somebody did and you did not see. When you know it, nobody else does because of that
ITSELF, DEATH = "itself", "death"                 # what the player struck out when it was no fact: somebody or something, or that they died
# of each other role a thing keeps the newest fact, one that you know and one that is hidden
ROOM = {("news", False): 2, (LEARNED, False): 99, (LEARNED, True): 99, (DEED, False): 99, ("truth", False): 99, ("truth", True): 99}


@dataclass
class Thing:
    """Anything with a name. `at` is the place it is in or whoever holds it, so what is at `you` goes where you go: a coat, a dog, a friend."""
    id: str
    kind: str
    name: str
    look: str = ""                # what anyone can see
    pronoun: str = ""             # a person
    at: str = ""
    coins: int = 0
    tough: int = 0                # what it takes to overcome it, a foe or a trouble alike; 0 when nothing stands in the way
    worn: int = 0                 # how much of that is done
    ways: list[str] = field(default_factory=list)    # a place: where it leads
    seen: bool = False            # a place: filled in, not only named
    size: int = 0                 # a matter: how many steps until it happens by itself
    run: int = 0                  # how many it has taken
    pace: int = 0                 # hours to a step
    by: str = ""                  # who will do it, when it is something that somebody means to do
    to: str = ""                  # and to whom or where they go for it, when that is not where they are
    then: str = ""                # what happens when it has run out
    signs: list[str] = field(default_factory=list)   # what is noticed before that
    hidden: bool = False          # a matter that was set going, or a thing that came into somebody's hands, and you do not know it yet
    rank: int = 0                 # a trait
    marks: int = 0                # a trait: what going badly has taught it
    grit: int = 0                 # you: what you have left
    manner: str = ""              # a person: how they are with people
    acted: int = 0                # a person: when they last did something of their own, or were with you, in minutes
    offers: list[str] = field(default_factory=list)  # you: what something you ended may have made of you, yours to choose

    @property
    def open(self) -> bool:
        return self.worn < self.tough

    @property
    def listed(self) -> str:
        """How it stands in every list, and how an answer names it. A code by itself would fit anything. A name does not."""
        return f"{self.name} ({self.id})"


@dataclass
class Fact:
    id: str
    on: str
    text: str
    hidden: bool = False          # true, and not yet known to you
    role: str = ""                # what somebody wants, hides or did last, the news in a place: a new one takes the place of the old
    turn: int = 0

    @property
    def listed(self) -> str:
        return f"{self.text} ({self.id})"

    @property
    def loose(self) -> bool:
        """One of many, which more and more is written down of."""
        return self.role in ("", LEARNED) or self.role == DEED and not self.hidden


class World:
    def __init__(self, path: Path | str | None = None):
        self.path = Path(path) if path else None
        self.events: list[dict] = []
        self.start = 0                            # where what is happening now began
        self.whole = True                         # nothing is in the middle of happening
        self.on_disk = self._stamp()
        if self.path and self.on_disk:
            self.events = [json.loads(x) for x in self.path.read_text(encoding="utf-8").splitlines()]
        self._replay()

    # ---- the five things that can happen

    def new(self, kind: str, name: str, **fields) -> Thing:
        """Whoever is dead already is a thing, and somebody all the same: their code is a person's."""
        id = YOU if kind == YOU else self._next(LETTER[kind])
        dead = ", dead" * (kind == "dead" and "dead" not in name.lower())
        self._do("new", id=id, kind={YOU: "person", "dead": "item"}.get(kind, kind), name=name.strip().rstrip(".") + dead, **fields)
        return self.things[id]

    def set(self, id: str, **fields) -> None:
        self._do("set", id=id, **fields)

    def fact(self, on: str, text: str, hidden: bool = False, role: str = "") -> Fact:
        same = [f for f in self.of(on) if role and (f.role, f.hidden) == (role, hidden)]
        for old in same[:len(same) + 1 - ROOM.get((role, hidden), 1)]:
            self.end(old.id)
        id = self._next("f")
        self._do("fact", id=id, on=on, text=text.strip().rstrip("."), hidden=hidden, role=role, turn=len(self.turns))
        return self.facts[id]

    def end(self, id: str, struck: bool = False) -> Fact:
        """It is so no longer; or, struck, it never was, whatever the story said."""
        fact = self.facts[id]
        self._do("end", id=id, struck=struck)
        return fact

    def gone(self, id: str) -> None:
        """It is no more, and nothing comes of what it meant to do. What it held is left where it was, for all to see."""
        for x in self.at(id, "item"):
            self.set(x.id, at=self.things[id].at, **({"hidden": False} if x.hidden else {}))
        for x in (self.things[id], *self.plans(id)):
            self.set(x.id, at="")

    def dies(self, id: str) -> list[str]:
        """Somebody is dead. They lie where they fell, with all they had on them, and what was true of them stays true. Returns what they
        want and will do no more, as far as the player ever knew of it."""
        wants, plans = [f for f in self.of(id) if f.role == "want"], self.plans(id)
        self.set(id, kind="item", name=f"{self.things[id].name}, dead", at=self.ground(id), tough=0, worn=0)
        for f in wants:
            self.end(f.id)
        for m in plans:
            self.gone(m.id)
        return [*(f.text for f in wants if not f.hidden), *(m.name for m in plans if not m.hidden)]

    def lives(self, id: str, died: int) -> None:
        """They never died, whatever the story said: they are as they were before that event, at your side if they were, and so is what they wanted
        and meant to do. Whoever was carrying the body has nobody in their arms now."""
        before = World()
        before.events = self.events[:died]
        before._replay()
        self.set(id, at=YOU if before.things[id].at == YOU else self.ground(id),
                 **{key: getattr(before.things[id], key) for key in ("kind", "name", "tough")})
        for f in [f for f in before.of(id) if f.role == "want"]:
            self.fact(id, f.text, hidden=f.hidden, role=f.role)
        for m in before.plans(id):
            self.set(m.id, at=m.at)

    def strike(self, id: str, text: str) -> bool:
        """That never was, whatever the story said: a fact, the death of somebody, or somebody or something altogether. Returns whether there
        was any such thing."""
        if (t := self.things.get(id)) and t.at and t.name == text and t.kind in ("person", "item") and id != YOU:
            deaths = [n for n, e in enumerate(self.events) if e["op"] == "set" and e["id"] == id and e.get("kind") == "item"]
            if died := t.kind == "item" and deaths:
                self.lives(id, deaths[-1])
            else:
                self.gone(id)
            id = self.fact(id, text, role=DEATH if died else ITSELF).id
        if there := (f := self.facts.get(id)) is not None and f.text == text:
            self.end(id, struck=True)
        return there

    def close(self, minutes: int = 0, **told) -> None:
        """The turn is over and joins the story."""
        self._do("turn", start=self.start, minutes=minutes, **told)

    # ---- all of it or none, and taking it back

    @contextmanager
    def together(self):
        """What happens in here is kept together, or, when anything breaks it off, never was. The disk sees it only once it is whole."""
        before, outermost = list(self.events), self.whole
        self.start, self.whole = len(before), False
        try:
            yield self
            if outermost:
                self._save()
        except BaseException:
            self.events = before
            self._replay()
            raise
        finally:
            self.whole = outermost

    def back(self) -> dict | None:
        """Forget the last turn and all that came of it, but not what the player has struck out since. Returns it, so it can be told another
        way, and without its ruling if that rested on something struck out."""
        if len(self.turns) < 2:                   # the first is how the story began
            return None
        last, struck, stood = self.turns[-1], self.struck, False
        with self.together():
            del self.events[last["start"]:]
            self._replay()
            for f in struck[len(self.struck):]:
                t = self.things.get(f.on)         # by whatever name it goes now, and whether what was so of it had come out yet or not
                there = [t] * (f.role == ITSELF or f.role == DEATH and t.kind == "item") if t and t.at else []
                so = [x for x in self.facts.values() if x.text == f.text and (x.on == f.on or x.role == f.role == "truth")]
                if any([self.strike(x.id, x.name) for x in there] + [self.strike(x.id, x.text) for x in so]):
                    stood = True
                else:                             # only that telling made it up, and the next is not to
                    self.end(self.fact(YOU, f.text).id, struck=True)
        return {**last, "ruling": None if stood else last["ruling"]}

    def _stamp(self) -> tuple[int, int] | None:
        """How the save on disk stands, whoever wrote it last. None when there is none."""
        return (s.st_mtime_ns, s.st_size) if self.path and self.path.exists() and (s := self.path.stat()) else None

    def _save(self) -> None:
        if self.path:
            if self._stamp() != self.on_disk:
                raise RuntimeError("this story has gone on in another window, or its file was changed")
            self.path.parent.mkdir(parents=True, exist_ok=True)
            part = self.path.with_suffix(".part")
            with part.open("w", encoding="ascii") as file:                    # ascii: no letter in an event can be taken for the end of its line
                file.writelines(json.dumps(e) + "\n" for e in self.events)
                file.flush()
                os.fsync(file.fileno())
            for wait in (.05, .2, .5, 1, 0):      # on Windows another program may be holding it for a moment
                try:
                    part.replace(self.path)
                    break
                except PermissionError:
                    if not wait:
                        raise
                    time.sleep(wait)
            self.on_disk = self._stamp()

    # ---- how the present is made

    def _do(self, op: str, **body) -> None:
        self.events.append({"op": op, **body})
        self._play(self.events[-1])

    def _play(self, event: dict) -> None:
        e = dict(event)
        match e.pop("op"):
            case "new":
                self.things[e["id"]] = Thing(**e)
                self._count(e["id"])
            case "set":
                vars(self.things[e.pop("id")]).update(e)
            case "fact":
                self.facts[e["id"]] = Fact(**e)
                self._count(e["id"])
            case "end":
                fact = self.facts.pop(e["id"])
                self.struck += [fact] * e["struck"]
            case "turn":
                self.minutes += e["minutes"]
                self.turns.append(e)

    def _replay(self) -> None:
        self.things: dict[str, Thing] = {}
        self.facts: dict[str, Fact] = {}
        self.struck: list[Fact] = []              # what the player said never was
        self.turns: list[dict] = []
        self.minutes = 0
        self._last: Counter[str] = Counter()
        for e in self.events:
            self._play(e)

    def _next(self, letter: str) -> str:
        return f"{letter}{self._last[letter] + 1}"

    def _count(self, id: str) -> None:
        if id != YOU:
            self._last[id[0]] = max(self._last[id[0]], int(id[1:]))

    # ---- looking at it

    def dice(self, what: str = "") -> Random:
        """The dice of this turn. They are the world's own: take a turn back and they fall the same way again."""
        return Random(f"{self.turns[0]['seed'] if self.turns else what}/{len(self.turns)}/{what}")

    @property
    def you(self) -> Thing:
        return self.things[YOU]

    @property
    def here(self) -> Thing:
        return self.things[self.you.at]

    def called(self, id: str) -> str:
        """That, as an answer names it. Whatever is no code is a word of its own."""
        x = self.things.get(id) or self.facts.get(id)
        return x.listed if x else id

    def at(self, id: str, kind: str = "") -> list[Thing]:
        return [t for t in self.things.values() if t.at == id and (not kind or t.kind == kind)]

    def within(self, id: str) -> list[Thing]:
        """Everything there, and what that holds, as deep as it goes."""
        return [x for t in self.at(id) for x in (t, *self.within(t.id))]

    def ground(self, id: str) -> str:
        """The place that something is in, whoever or whatever holds it."""
        while id in self.things and self.things[id].kind != "place":
            id = self.things[id].at
        return id

    def where(self, m: Thing) -> str:
        """The place something unsettled is in. What somebody means to do goes where they go, or wherever the one is whom they go to for it: they
        will find you. While nobody could say where that is, it is there where they were said to mean it."""
        there = self.ground(m.to or m.by)
        return there if there in self.things else m.at

    def of(self, id: str) -> list[Fact]:
        return [f for f in self.facts.values() if f.on == id]

    def shown(self, id: str) -> list[Fact]:
        """The same, less what only people could say while there is nobody there to say it."""
        return [f for f in self.of(id) if f.role != "news" or self.people(id)]

    def people(self, place: str = "") -> list[Thing]:
        """Who is in a place besides you; in yours, those who walk with you as well."""
        there = self.at(place or self.you.at, "person")
        return [p for p in there if p.id != YOU] + (self.at(YOU, "person") if self.you in there else [])

    def others(self, line: str = "") -> list[Thing]:
        """People who are somewhere else: whoever that line speaks of first, and then whoever did something last."""
        away = [p for p in self.things.values() if p.kind == "person" and p.at not in ("", YOU, self.you.at)]
        return sorted(away, key=lambda p: (not speaks_of(line, p.name), -p.acted))

    def further(self, line: str = "") -> list[Thing]:
        """Known places that are not next door: whichever that line speaks of first, and then wherever they were last."""
        last = {t["at"]: n for n, t in enumerate(self.turns)}
        away = [t for t in self.things.values() if t.kind == "place" and t.id not in (self.you.at, *self.here.ways)]
        return sorted(away, key=lambda t: (not speaks_of(line, t.name), -last.get(t.id, -1)))

    def foremost(self, things: Iterable[Thing], line: str) -> list[Thing]:
        """Whoever walks with you, whoever and whatever that line speaks of, and then as something was last written down of them."""
        last = {e.get("on", e["id"]): n for n, e in enumerate(self.events) if e["op"] in ("new", "fact")}
        return sorted(things, key=lambda t: (t.at != YOU, not speaks_of(line, t.name), -last[t.id]))

    def left(self, line: str) -> list[Thing]:
        """Things that are somewhere else, as far as that line speaks of them and you ever came across them."""
        return [t for t in self.things.values() if t.kind == "item" and self.ground(t.id) not in ("", self.you.at) and speaks_of(line, t.name)
                and self.met(t.id)]

    def met(self, id: str) -> bool:
        """Whether that was ever where the player's character was."""
        at: dict[str, str] = {}

        def ground(x: str) -> str:
            while x in at:
                x = at[x]
            return x
        for e in self.events:
            if e["op"] in ("new", "set") and "at" in e:
                at[e["id"]] = e["at"]
                if ground(id) == ground(YOU):
                    return True
        return False

    def been(self, id: str) -> bool:
        """Whether the player's character was ever there."""
        return any(t["at"] == id for t in self.turns)

    def matters(self) -> list[Thing]:
        """What is still unsettled."""
        return [t for t in self.things.values() if t.kind == "matter" and t.at]

    def plans(self, id: str) -> list[Thing]:
        """What somebody means to do."""
        return [m for m in self.matters() if m.by == id]

    def come_out(self) -> list[str]:
        """What has become true, or known, in what is happening now, with whose it is on either side, as it can be said both ways."""
        return [f"{(name := self.things[e['on']].name)} {e['text']} {name}" for e in self.events[self.start:] if e["op"] == "fact" and not e["hidden"]]
