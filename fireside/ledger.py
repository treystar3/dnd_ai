"""What is told becomes so. After each telling the model says how it leaves everybody and everything, in a form the grammar holds it to
(shape.py). Each answer is made so here, and comes back in a few words for whoever was there to see it."""
from __future__ import annotations

import re
from collections.abc import Iterable

from fireside import rules, shape
from fireside.making import Maker
from fireside.words import gives_away, own, plain, says_as_much, speaks_of, telling
from fireside.world import AWAY, LETTER, DEED, LEARNED, YOU, Fact, Thing, World


class Ledger:
    def __init__(self, world: World, maker: Maker):
        self.world, self.maker, self.secrets = world, maker, list[str]()

    def write(self, kept: dict, place: Thing, passage: str = "", line: str = "", seen: bool = True) -> list[str]:
        """First where the passage itself carried the player's character off to, then who and what is no more, then who is new, then what has
        changed hands or place, and last what is so from now on. `here` is where the telling began, and for whoever is new, where it ended.
        What nobody saw stays hidden, and so does any secret that only the ledger let out. Returns what there is to tell of it."""
        w, began, left, notes = self.world, place, kept["as it ends"], list[str]()
        names = [t.name for t in w.things.values()]
        self.secrets = [f.text for id in (*left, *(m.id for m in w.matters())) for f in w.of(id)
                        if f.hidden and not gives_away(f"{line} {passage}", f.text, names)]
        was, you, new = {id: w.things[id].at for id in left}, left.get(YOU, {}), dict[str, str]()          # new: who or what each name is
        called = {f"n{n}": name for n, name in enumerate(kept["not listed"], 1)}
        rows = ((code, self.whose(called.get(code, code), row)) for code, row in kept.get("who that is", {}).items())
        people = {code: row for code, row in rows if not shape.no(row["name"])}
        for code, row in people.items():
            if row["is"] == shape.A_PLACE:
                new[code], told = self.known(row, place)
                notes += told
            elif row["is"] in w.things:
                new[code] = row["is"]
                notes += self.named(row["is"], row["name"]) if seen else []
        if (to := you.get("carried off to", shape.NOWHERE)) != shape.NOWHERE:
            notes += self.go(self.maker.place(to, place).id, passage)
            place = w.here
        goes = {id: shape.spot(row["at"], began.id) for id, row in left.items() if "at" in row}
        for id, to in goes.items():
            notes += self.no_more(id) if to == shape.GONE else self.dead(id) if to in (shape.DEAD, shape.FELL) else []
            notes += self.moved(id, began.id, seen) if to == shape.DEAD else []
        for code, row in sorted(people.items(), key=lambda new: new[1].get("at") in people):          # who is with another of them comes after
            if "at" not in row:
                continue
            at = self.spot(shape.spot(new.get(row["at"], row["at"]), place.id))
            others = [id for id, to in goes.items() if to != at or row["is"] == "dead"]    # who is somewhere else, or dies here, is another
            new[code], told = self.bring(row, at, place, [*new.values(), *others], seen)
            notes += told if new[code] not in goes else []
        for id, to in goes.items():
            to = new.get(to, to)
            notes += self.moved(id, to, seen) if to in (AWAY, *w.things) else []
        match you.get("in hand"):
            case {"name": name, "look": look}:
                notes += self.put(name, look, YOU, goes)
            case id if id in w.things and w.things[id].at == was.get(id, w.things[id].at):        # else it is news where that has got to
                notes += self.moved(id, YOU)
        for row in left.get(began.id, {}).get("lying there", ()):
            notes += self.put(row["name"], row["look"], began.id, goes)
        for n, row in enumerate(kept["silver"]):
            if row["is"] != shape.SPOKEN_OF and row not in kept["silver"][:n]:                        # said twice, and paid once
                giver, taker = (new.get(row[x], row[x]) for x in ("from", "to"))
                notes += self.silver(giver, taker, row["silver"], row["is"] == shape.OWED, seen)
        for id, row in left.items():
            notes += self.over(w.end(f) for f in [row.get("so no longer")] if f in w.facts)
            in_view = seen and not any(f.role == "want" and f.hidden for f in w.of(id))       # who hid what they wanted hides what they want now
            notes += [*self.so(id, row.get(shape.regard(w), shape.BEFORE), seen, "mind"), *self.so(id, row.get(shape.WANTS_NOW, shape.SAME), in_view),
                      *self.so(id, row.get("from now on") or row.get(shape.CHANGED, shape.AS_IT_WAS), seen, line=line)]
        for id in kept.get("found out", ()):
            notes += self.found(id)
        for id, row in left.items():
            notes += self.learned(id, row.get(LEARNED) or row.get(shape.KNOWS, shape.NO_WISER), seen)
        for row in kept.get("to come", ()):
            who, to = (new.get(row[x], row[x]) for x in ("who", "has to find"))
            notes += self.will(who, row["will"], to if to in w.things else "", row["within"], place, seen)
        for id in kept.get("ended", ()):
            notes += self.ended(w.things[id])
        return notes

    def betrays(self, what: str) -> bool:
        """Whether whoever read that would know a secret, of those there, that the telling kept."""
        return any(gives_away(what, secret, [t.name for t in self.world.things.values()]) for secret in self.secrets)

    def spot(self, at: str) -> str:
        """Where somebody can be: at your side, or in a place, and with somebody else is where those are. Or else nobody could say."""
        return YOU if at == YOU else self.world.ground(at) if at in self.world.things else AWAY

    def bring(self, row: dict, at: str, place: Thing, others: list[str], seen: bool) -> tuple[str, list[str]]:
        """Somebody the telling brought in, unless it is one who is known already. Whoever was only spoken of stays where they are, as long as
        that is known. Out of the player's sight it can only be talk of whoever is with them, dead or alive: nothing happens to those, and it is
        nobody."""
        w, alive = self.world, row["is"] == "alive"
        if known := self.maker.somebody(row["name"], place, others):
            if not seen and w.ground(known.id) == w.here.id:
                return "", []
            if known.id == YOU:
                return YOU, []
            if not alive:
                return known.id, [*self.dead(known.id), *(self.moved(known.id, at) if at != AWAY else [])]
            return known.id, self.moved(known.id, at) if known.kind == "person" and (at in (YOU, place.id) or known.at == AWAY) else []
        who = self.maker.person(row, at) if alive else w.new("dead", row["name"], look=row["look"], at=at)
        return who.id, [f"new: {who.name}" + (f", {self.whereabouts(at)}" if at != place.id else "")]

    def put(self, name: str, look: str, at: str, asked: Iterable[str]) -> list[str]:
        """Something that is in your hand or lies there and was on no list, unless it is one that was there already. What was asked after and is
        somewhere else is another."""
        w = self.world
        if shape.no(name):
            return []
        there = [t for t in w.within(w.ground(at)) if t.kind == "item" and (t.at == at or t.id not in asked)]
        if known := next((t for t in there if plain(t.name) == plain(name)), None):
            return self.moved(known.id, at)
        w.new("item", name, look=look, at=at)
        return [f"new: {name}" + (f", {self.whereabouts(at)}" if at != w.here.id else "")]

    def known(self, row: dict, start: Thing) -> tuple[str, list[str]]:
        """A place that was spoken of can be gone to."""
        before = [*self.world.things]
        there = self.maker.way(row["name"], start, row["look"])
        return there.id, [f"new: {there.name}"] * (there.id not in before)

    def whose(self, name: str, row: dict) -> dict:
        """Who that is. Asked who was new, the 12B said a bucket, and gave it the looks of the woman who carried it: so it is her."""
        look = plain(row.get("look", ""))
        same = [t.id for t in self.world.things.values() if t.id[0] == LETTER["person"] and t.at and t.look
                and look == plain(t.look) != plain(t.name) != plain(name)]
        return {"name": name, "is": same[0]} if same else {"name": name, **row}

    def named(self, id: str, name: str) -> list[str]:
        """The name of somebody, or of a place, that went by none so far has come out."""
        if own(so_far := self.world.things[id].name) or not own(name):
            return []
        self.world.set(id, name=f"{name}, {so_far}")
        return [f"{so_far} is {name}"]

    def so(self, id: str, what: str, seen: bool, role: str = "", line: str = "") -> list[str]:
        """That is so of them from now on. What is plain to see shows when you come there, and what somebody only thinks does not. Nobody but the
        living wants or thinks anything. What your own character wants is for you to say, so in your own words, and what they wanted before stands
        beside it. Whoever thinks of you as before, but for something, still does."""
        w, t = self.world, self.world.things[id]
        if shape.no(what) or not (t.at or t.kind == "place"):
            return []
        if (after := shape.yet(what)) != what and (before := next((f.text for f in w.of(id) if f.role == role == "mind"), "")):
            after = f"{before.split(', but ')[0]}, but {after}"
        what = re.sub(rf"(?i)^(?:{self.called(t)}) (?!and )", "", after)
        what = re.sub(r"(?i)^(?:you )?(?:now )?wants? (?:now )?(?!of )", "wants ", what)
        wants = what.startswith("wants ")
        if (role or wants) and t.kind != "person":
            return []
        if wants and t is w.you and not (telling(what, names := [x.name for x in w.things.values()]) and gives_away(line, what, names)):
            return []
        role = role or "want" * (wants and t is not w.you)
        by_itself = speaks_of(what, w.you.name) and not what.startswith("that ")                    # says of whom that is thought
        what = f"{shape.regard(w)}: " * (role == "mind" and not by_itself) + what.strip().rstrip(".")
        secret = self.betrays(what)
        if known := next((f for f in w.of(id) if plain(f.text) == plain(what)), None):
            return self.found(known.id) if known.hidden and seen and not secret else []
        hidden = secret or not seen and t.kind == "person"
        w.fact(id, what, role=role, hidden=hidden)
        return [f"{self.name(id)}: {what}"] * (not hidden)

    def learned(self, id: str, what: str, seen: bool) -> list[str]:
        """What somebody was told or worked out, true or not. What has come out to you just now needs no saying twice."""
        who = f"(?:{self.called(self.world.things[id])}|you) "
        what = re.sub(rf"(?i)^(?:(?:{who})?(?:has |have |now |was )*(?:learned|learns?|knows?|told|found out) (?:now )?)?(?:that|of|about) ", "", what)
        if shape.no(what) or id == YOU and (self.betrays(what) or any(says_as_much(told, what) for told in self.world.come_out())):
            return []
        knows = " know now" if id == YOU else f" {LEARNED}"
        return [note.replace(f": {LEARNED}", knows, 1) for note in self.so(id, f"{LEARNED}: {what}", seen, LEARNED)]

    def silver(self, giver: str, taker: str, silver: int, owed: bool, seen: bool) -> list[str]:
        """What is handed over is as much of it as they have, and what is owed is something that is so of them. No place has a purse."""
        w = self.world
        if giver == taker or any(w.things.get(x, w.here).kind == "place" for x in (giver, taker)):
            return []
        if owed:
            return self.so(giver, f"owes {w.things[taker].name} {silver} silver", seen)
        n = min(silver, w.things[giver].coins)
        w.set(giver, coins=w.things[giver].coins - n)
        w.set(taker, coins=w.things[taker].coins + n)
        return [f"{n or 'no'} silver from {self.name(giver)} to {self.name(taker)}"]

    def will(self, who: str, what: str, to: str, within: str, place: Thing, seen: bool) -> list[str]:
        """Somebody means to do that later on, and it comes about by itself, unless they meant to already."""
        w, name = self.world, f"{self.name(who)} will {what}"
        if w.things.get(who, w.here).kind != "person" or shape.no(what) or any(plain(m.name) == plain(name) for m in w.matters()):
            return []
        hidden = not seen or self.betrays(what)
        w.new("matter", name, at=place.id, by=who, to=to, size=rules.STEPS, pace=rules.PACE[within], hidden=hidden)
        return [f"to come: {name}"] * (not hidden)

    def ended(self, m: Thing) -> list[str]:
        if not m.at:
            return []
        self.conclude(m)
        return [f"settled: {m.name}"] * (not m.hidden)               # as far as the player ever knew that there was such a thing

    def moved(self, id: str, to: str, seen: bool = True) -> list[str]:
        """It is there now, or they are. What came into somebody's hands where you could not see it, you do not know to be there."""
        w, t = self.world, self.world.things[id]
        to = self.spot(to) if t.kind == "person" else to
        if to in {id, t.at, *(x.id for x in w.within(id))} or not w.ground(to):              # it was there, or whoever would have it is no more
            return []
        hidden = t.kind == "item" and not seen and w.ground(to) != to
        w.set(id, at=to, **({"hidden": hidden} if hidden != t.hidden else {}))
        return [f"{self.name(id)}: {self.whereabouts(to)}"]

    def no_more(self, id: str) -> list[str]:
        w, t = self.world, self.world.things[id]
        if t.kind != "item" or not t.at:
            return self.dead(id)
        w.gone(id)
        return [f"{t.name}: gone"]

    def dead(self, id: str) -> list[str]:
        """Nobody dies twice, and the player's character never does."""
        t = self.world.things[id]
        return [f"{t.name}: dead", *(f"no longer: {what}" for what in self.world.dies(id))] if t.kind == "person" else []

    def go(self, to: str, passage: str = "") -> list[str]:
        """The player's character is somewhere else now, with whoever walks with them and all they carry."""
        w, there = self.world, self.world.things[self.world.ground(to)]
        if there is w.here:
            return []
        if not there.seen:
            self.maker.fill(there, passage)
        w.set(YOU, at=there.id)
        return [f"you are at {there.name}"]

    def found(self, id: str) -> list[str]:
        """The player's character knows it now. To know what is really behind a trouble is a good part of the way to ending it."""
        w = self.world
        if t := w.things.get(id):
            w.set(id, hidden=False)
            return [f"you know now: {t.name}" + (f", {self.whereabouts(t.at)}" if t.kind == "item" and t.at else "")]
        if id not in w.facts:
            return []
        f = w.end(id)
        w.fact(f.on, f.text, role=f.role or DEED * (w.things[f.on].kind == "person"))
        if f.role == "truth" and (m := w.things[f.on]).open:
            w.set(m.id, worn=max(m.worn, min(m.tough - 1, m.worn + rules.KNOWING)))
        return [f"you know now: {f.text.removeprefix(f'{LEARNED}: ')}"]

    def conclude(self, m: Thing) -> None:
        """A matter is over, one way or another. What was really behind it stays true, there where it was, and so does what was promised."""
        for f in self.world.of(m.id):
            self.world.end(f.id)
            self.world.fact(m.at, f.text, hidden=f.hidden, role=f.role)
        self.world.gone(m.id)

    # ---- what goes by itself

    def step(self, m: Thing, n: int) -> None:
        """A trouble goes some way on its own, and what it does shows, there, for whoever looks."""
        if n and m.at:
            run = min(m.size, m.run + n)
            for at, sign in zip((2, 4), m.signs):
                if m.run < at <= run:
                    self.world.fact(m.at, sign)
            self.world.set(m.id, run=run)

    def spread(self, place: Thing, heard: str) -> None:
        """News goes down every road out of a place, and finds the player wherever they are."""
        if not shape.no(heard):
            for x in dict.fromkeys([*place.ways, self.world.here.id]):
                if x != place.id:
                    self.world.fact(x, f"people here say: {heard}", role="news")

    # ---- in a few words

    @staticmethod
    def called(t: Thing) -> str:
        """What a sentence about it can begin with, as a pattern."""
        return "|".join(map(re.escape, (t.name, *own(t.name))))

    def name(self, id: str) -> str:
        return "you" if id == YOU else self.world.things[id].name if id in self.world.things else ""

    def whereabouts(self, id: str) -> str:
        if id == AWAY:
            return "somewhere else"
        return {"place": "at", "person": "with", "item": "in"}[self.world.things[id].kind] + f" {self.name(id)}"

    @staticmethod
    def over(facts: Iterable[Fact]) -> list[str]:
        """What is so no longer, as far as the player ever knew of it."""
        return [f"no longer: {f.text}" for f in facts if not f.hidden]
