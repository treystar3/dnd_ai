"""What nobody has imagined yet: a place behind a name, somebody, a trouble, a whole first evening. The dice draw what each is made of,
the model makes one thing of it, and from then on it is as real as the rest."""
from __future__ import annotations

from collections.abc import Iterable
from random import Random

from fireside import rules, shape
from fireside.mind import Mind
from fireside.scene import FAR, TURN, about, page, said, there
from fireside.words import NOBODY, Names, draw, one_only, plain, same, voice
from fireside.world import AWAY, LETTER, YOU, Thing, World


class Maker:
    def __init__(self, world: World, mind: Mind):
        self.world, self.mind = world, mind
        self.found: dict[tuple, dict] = {}        # what was behind each name: take a turn back and go there again, and it is the same place

    def ask(self, heading: str, wanted: str, temperature: float = 0.9, **filled):
        """What the table thinks about between the story's own lines."""
        talk = [said("system", voice(*TURN)), said("user", voice(heading, **filled))]
        return self.mind.ask(talk, wanted, aside=True, temperature=temperature)

    # ---- places

    def place(self, to: str, start: Thing) -> Thing:
        """What a code stands for, or a place by a name nobody has used before."""
        return self.way(to.removeprefix("new: "), start) if to.startswith("new: ") else self.world.things[to]

    def way(self, name: str, start: Thing, look: str = "") -> Thing:
        """A place that has been named, next door to where it was. By a name of its own it is known anywhere, and as `the cellar` only next
        door, and by either when it goes by both. It is filled when somebody comes to it, or before, while the player reads. Nowhere is where
        they are."""
        w = self.world
        if shape.no(name):
            return start
        near = [start, *(w.things[x] for x in start.ways)]
        called = (t for t in [*near, *w.things.values()] if t.kind == "place" and plain(name) in map(plain, (t.name, *t.name.split(", "))))
        return self.join(start, next((t for t in called if t in near or one_only(name)), None) or w.new("place", name, look=look))

    def join(self, start: Thing, end: Thing) -> Thing:
        for one, other in ((start, end), (end, start)):
            if other is not one and other.id not in one.ways:
                self.world.set(one.id, ways=[*one.ways, other.id])
        return end

    def fill(self, place: Thing, passage: str = "") -> None:
        """Put something behind a name: what the place is, what is so there, who and what is in it, where it leads."""
        w, dice, never = self.world, self.world.dice(place.id), {*NOBODY, *(plain(f.text) for f in self.world.struck)}
        ways = [t.id for t in (w.here, *there(w, w.here)[2], *w.further()[:FAR]) if t is not place]
        others = "; ".join(map(w.called, ways))
        if (key := (place.id, place.name, passage, others)) not in self.found:
            count = dice.choice((0, 1, 1, 2))
            self.found[key] = self.ask(
                "place", shape.place(w, count, ways), name=place.name, others=others,
                near=page(about(w, w.here), *(about(w, m) for m in w.matters())),
                known=page(*(about(w, t) for t in (place, *w.at(place.id)) if t.kind != "matter")),
                told=voice("told already", passage=passage) if passage else "",
                sparks=draw(dice, "place", "strange" if dice.random() < 0.25 else "quarrel"),
                names=self.names().deal(dice, "people", 2), people=voice("people there", count=count) if count else "")
        got = self.found[key]
        w.set(place.id, look=got["look"], seen=True)
        for text in got["facts"]:
            if plain(text) not in never:
                w.fact(place.id, text)
        for i in got["things"]:
            if plain(i["name"]) not in never:
                w.new("item", i["name"], look=i["look"], at=place.id)
        for row in got.get("people", ()):
            if plain(row["name"]) not in never and not self.somebody(row["name"], place):
                self.person(row, place.id)
        for to in got["ways"]:
            self.join(place, self.place(to, place))

    # ---- people and troubles

    def names(self) -> Names:
        return Names(self.world.turns[0]["tongue"], (t.name for t in self.world.things.values()))

    def somebody(self, name: str, place: Thing, new: Iterable[str] = ()) -> Thing | None:
        """Who that is, if it is anybody yet. By a name of their own they are known anywhere, alive or dead. `A guard` is the one who is there
        already, or who was only ever spoken of, and never one of those who are new now."""
        w = self.world
        folk = [t for t in w.things.values() if t.id == YOU or t.id[0] == LETTER["person"]]
        return next((t for t in folk if same(t.name, name) and (one_only(t.name) or w.ground(t.id) in (place.id, AWAY) and t.id not in new)), None)

    def person(self, row: dict, at: str) -> Thing:
        """Somebody, or some beast: what anyone sees of them, and what they want and hide, if anything, which nobody does. They were in the
        middle of something of their own when they came into the story, so no two of them take their next step together."""
        w, dice = self.world, self.world.dice(row["name"])
        p = w.new("person", row["name"], pronoun=row["pronoun"], look=row["look"], at=at, manner=row["manner"], tough=rules.TOUGH[row["tough"]],
                  acted=w.minutes - dice.randrange(rules.RESTLESS), coins=sum(dice.randint(1, 6) for _ in range(rules.PURSE[row["purse"]])))
        w.fact(p.id, row["wants"], hidden=True, role="want")
        if plain(row["secret"]) not in NOBODY:
            w.fact(p.id, row["secret"], hidden=True, role="secret")
        return p

    def trouble(self, row: dict, at: str) -> None:
        """Something going wrong, which will come about unless somebody does something: how people tell it, and what is really behind it."""
        w = self.world
        m = w.new("matter", row["name"], look=row["what"], at=at, then=row["then"], signs=row["signs"], size=rules.STEPS,
                  pace=rules.PACE[row["pace"]], tough=rules.TOUGH[row["tough"]])
        w.fact(m.id, row["truth"], hidden=True, role="truth")

    def brew(self, folk: list[Thing]) -> None:
        """A new trouble, out of what one of them wants and what another hides."""
        w = self.world
        dice = w.dice(f"brew {sum(t.kind == 'matter' for t in w.things.values())}")
        places = {p.id: p for p in w.things.values() if p.kind == "place" and p.seen}
        row = self.ask("brew", shape.trouble(shape.one(w, *places)), keys=voice("a trouble"), sparks=draw(dice, "squeeze"),
                       people="\n".join(about(w, p) for p in dice.sample(folk, 2)),
                       places="\n".join(f"{p.listed}: {p.look}" for p in places.values()),
                       unsettled="; ".join(m.name for m in w.matters()) or "nothing",
                       after=next((f.text for f in w.of(YOU) if f.role == "want"), "has not said what they want"))
        self.trouble(row, row["at"])

    # ---- how it begins

    def world_for(self, who: str, seed: str) -> dict:
        """A corner of the world with this character in the middle of it. Returns what is happening as the story opens, and the tongue
        they speak there."""
        w, dice = self.world, Random(seed)
        tongue = dice.choice(Names.tongues())
        names = Names(tongue, ())
        hero = self.ask("hero", shape.HERO, 0.8, who=who or "Surprise me.", names=names.deal(dice, "people", 4))
        got = self.ask("begin", shape.beginning(), hero=voice("the character", **{**hero, "traits": "; ".join(hero["traits"])}),
                       keys=voice("a trouble"), sparks=draw(dice, "land", "living", "squeeze", "strange", "quarrel", "now"),
                       names=names.deal(dice, "people", 6), places=names.deal(dice, "places", 4))
        places = [w.new("place", p["name"], look=p["look"], seen=True) for p in got["places"]]
        for n, (p, row) in enumerate(zip(places, got["places"])):
            w.set(p.id, ways=[x.id for x in places if x is not p] if n == 0 else [places[0].id])
            w.fact(p.id, row["fact"])
        at = lambda row: places[int(row["at"]) - 1].id                                          # noqa: E731
        w.new(YOU, hero["name"], pronoun=hero["pronoun"], look=hero["look"], at=places[0].id, grit=rules.GRIT,
              coins=sum(dice.randint(1, 6) for _ in range(3)))
        for rank, name in zip((2, 1, 1), hero["traits"]):
            w.new("trait", name, at=YOU, rank=rank)
        for name in hero["carries"]:
            if not shape.no(name):
                w.new("item", name, at=YOU)
        w.fact(YOU, hero["wants"], role="want")
        if not shape.no(hero["loose"]):
            w.fact(YOU, hero["loose"], role="unfinished")
        for row in got["people"]:
            self.person(row, at(row))
        for row in got["matters"]:
            self.trouble(row, at(row))
        return {"now": got["now"], "tongue": tongue}
