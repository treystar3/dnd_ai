"""The rest of the world, while the player reads. People they cannot see take the next step in what they want, what nobody stopped comes
about, new troubles grow out of old wishes, and the places they might go next are filled in. The player's next line breaks it off, and
then it never was."""
from __future__ import annotations

from collections.abc import Callable

from fireside import rules, shape
from fireside.ledger import Ledger
from fireside.making import Maker
from fireside.scene import about, outlook, when
from fireside.world import DEED, LEARNED, YOU, Fact, Thing, World


class Elsewhere:
    def __init__(self, world: World, maker: Maker, ledger: Ledger):
        self.world, self.maker, self.ledger = world, maker, ledger

    def goes_on(self) -> bool:
        """One piece of the world's own business, the most pressing there is. False when there is none left."""
        w = self.world
        if not w.turns:
            return False
        things, others = list(w.things.values()), w.others()
        troubles = [m for m in things if m.kind == "matter" and m.tough]
        jobs: tuple[tuple[Callable, list], ...] = (
            (self.leaves_a_mark, [m for m in troubles if not m.open and m.size and not w.you.offers]),
            (self.comes_about, [m for m in w.matters() if m.run >= m.size and w.where(m) != w.here.id]),
            (self.acts, [p for p in reversed(others) if w.minutes - p.acted >= rules.RESTLESS and self.haunts(p)]),
            (self.maker.brew, [folk] if sum(m.at != "" for m in troubles) < 2 <= len(folk := others + w.people()) else []),
            (self.maker.fill, [w.things[x] for x in w.here.ways if not w.things[x].seen]),
            (self.folds, [t for t in things if (t.at or t.kind == "place") and len(self.loose(t)) > rules.CROWDED]))
        for job, waiting in jobs:
            if waiting:
                with w.together():
                    job(waiting[0])
                return True
        return False

    def haunts(self, p: Thing) -> list[str]:
        """Where somebody can take their next step: where they are, or anywhere but where you are when nobody could say where that is."""
        w = self.world
        return [p.at] if p.at in w.things else [t.id for t in w.things.values() if t.kind == "place" and t.seen and t is not w.here]

    def acts(self, p: Thing) -> None:
        """Somebody takes a step of their own, and leaves something of it to be found. Whoever had gone off turns up somewhere for it."""
        w, idle = self.world, self.world.minutes - p.acted
        place = w.things[w.dice(p.id).choice(self.haunts(p))]
        w.set(p.id, at=place.id, acted=w.minutes)
        got = self.maker.ask("meanwhile", shape.meanwhile(w, place, p.id), scene=outlook(w, place, p), when=when(w.minutes), name=p.name,
                             hours=idle // 60)
        w.fact(p.id, got["told"], hidden=True, role=DEED)
        self.ledger.write(got, place, seen=False)
        self.ledger.spread(place, got["heard"])

    def comes_about(self, m: Thing) -> None:
        """What nobody stopped has happened."""
        w, place = self.world, self.world.things[self.world.where(m)]
        got = self.maker.ask("come", shape.meanwhile(w, place), scene=outlook(w, place), when=when(w.minutes), matter=f"{m.name}. {m.then}".strip())
        w.fact(place.id, got["told"])
        self.ledger.write(got, place, seen=False)
        if m.at:                                           # what was told may have ended it already
            self.ledger.conclude(m)
        self.ledger.spread(place, got["heard"])

    def leaves_a_mark(self, m: Thing) -> None:
        """What the player's character ended may have made something of them. It is theirs to choose."""
        w = self.world
        how = "; ".join(t["gist"] for t in w.turns[-6:])
        w.set(YOU, offers=self.maker.ask("grow", shape.THREE, hero=about(w, w.you), matter=m.name, how=how))
        w.set(m.id, size=0)

    def loose(self, t: Thing) -> list[Fact]:
        """What is written down about it, of whichever kind there is most: what is so of it, what it did or what it has learned, known to the
        player or not."""
        kinds: dict[tuple[str, bool], list[Fact]] = {}
        for f in self.world.of(t.id):
            if f.loose:
                kinds.setdefault((f.role, f.hidden), []).append(f)
        return max(kinds.values(), key=len, default=[])

    def folds(self, t: Thing) -> None:
        """More is written down about one thing than anybody could keep in mind, so what matters least of it becomes one line."""
        facts = self.loose(t)
        got = self.maker.ask("fold", shape.fold(self.world, [f.id for f in facts]), 0.2, about=about(self.world, t))
        for id in got["these"]:
            self.world.end(id)
        role, learned = facts[0].role, f"{LEARNED}: " * (facts[0].role == LEARNED)
        self.world.fact(t.id, learned + got["so"].removeprefix(learned), hidden=facts[0].hidden, role=role)
