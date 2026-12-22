"""One game at the table. A turn is one talk with the model, in three breaths: it rules on what the player tries, the dice fall and the
engine settles what that comes to, it tells what happens, and then it writes down what its telling made true. Nothing it says is checked
against the world afterwards, because what it says becomes the world: only the numbers are not its to give."""
from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field
from random import Random, randbytes

from fireside import rules, shape
from fireside.elsewhere import Elsewhere
from fireside.ledger import Ledger
from fireside.making import Maker
from fireside.mind import Mind
from fireside.scene import TURN, about, ahead, hours, outlook, said, scene, setting, story, when
from fireside.words import draw, names, sounds, voice
from fireside.world import YOU, Thing, World


@dataclass
class Settled:
    """What a turn comes to before a word of it is told: for the teller, who may not change it, and for the player's own eyes."""
    lines: list[str] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)
    minutes: int = rules.MINUTES["a moment"]
    moment: str = "quiet"                              # what sort of moment it is, for the ear
    came: bool = False                                 # they are in another place than they were
    roll: dict | None = None                           # the dice, how they fell, and what gave and took them
    against: str = ""                                  # who or what had to give way
    ended: list[str] = field(default_factory=list)     # places that have a trouble less

    def say(self, line: str, *notes: str) -> None:
        self.lines.append(line)
        self.notes += notes


class Table:
    def __init__(self, world: World, mind: Mind, show: Callable[..., None]):
        self.world, self.mind, self.show = world, mind, show
        self.maker = Maker(world, mind)
        self.ledger = Ledger(world, self.maker)
        self.elsewhere = Elsewhere(world, self.maker, self.ledger)

    # ---- before the dice fall

    def rule(self, line: str) -> dict:
        """What the table makes of what the player does. Nothing has happened yet, and they may still think better of it. The 12B takes their
        word for what they have in their pocket, so when it is something few have, whether the story ever showed it is looked up."""
        r = self.mind.ask(self.asked(line), shape.ruling(self.world, line))
        if r.get(shape.COMMON) == shape.RARE and not any(names(t["passage"], r["with"]) for t in self.world.turns):
            r = {key: r[key] for key in ("tries", "with", shape.COMMON)}
        return r

    def asked(self, line: str) -> list[dict]:
        return story(self.world, voice(*TURN)) + [said("user", voice("rule", scene=scene(self.world, line), line=line))]

    def stakes(self, r: dict) -> dict:
        """What hangs on the dice, for the player to see before they fall. Empty when there is nothing to roll for."""
        if "cost" not in r:
            return {}
        (pool, because), foe, (price, part) = self.pool(r), self.world.things.get(r["against"]), self.price(r)
        return {**{k: r[k] for k in ("tries", "badly")}, "price": price, "part": part, "deadly": r["cost"] == "death",
                "against": foe and {"name": foe.name, "worn": foe.worn, "tough": foe.tough}, "dice": rules.in_words(pool), "because": because,
                "odds": rules.odds(pool), **({"pushed": rules.odds(pool + 1)} if self.world.you.grit > 1 else {})}

    def price(self, r: dict) -> tuple[str, str]:
        """What going badly takes, over and above what is told of it, and what is taken when it goes well at a cost."""
        match r["cost"]:
            case hurt if hurt in rules.HARM:
                grit, (whole, half) = self.world.you.grit, (rules.harm(hurt, grade) for grade in ("badly", "at a cost"))
                return f"{whole} of your {grit} grit" if whole < grit else "all your grit, and you go down", f"{half} grit"
            case "time":
                return "an hour or more", "twice as long"
            case shape.ELSE:
                return "", ""
            case code:
                return f"{'you lose' if (t := self.world.things[code]).kind == 'item' else 'closer to coming about'}: {t.name}", ""

    def pool(self, r: dict) -> tuple[int, list[str]]:
        """How many dice, and what gave or took them, each thing once. Whoever it is against counts by how tough they are, and nobody is a help.
        What the character does not know, the player is not told."""
        w, trait = self.world, self.world.things.get(r["trait"])
        hidden = {f.id for f in w.facts.values() if f.hidden} | {t.id for t in w.things.values() if t.hidden}
        helps, hinders = ([*{x["is"]: "something you have not noticed" if x["is"] in hidden else x["why"].rstrip(".")
                             for x in r[way] if x["is"] != but}.values()] for way, but in (("helps", ""), ("hinders", r["against"])))
        helps = ["nobody stands in your way"] * (r["against"] == "nothing") + helps
        because = ["+1 trying", *([f"+{trait.rank} {trait.name}"] if trait else []), *(f"+1 {x}" for x in helps), *(f"-1 {x}" for x in hinders)]
        return rules.pool(trait.rank if trait else 0, len(helps), len(hinders)), because

    # ---- a turn

    def turn(self, line: str, ruling: dict | None = None, push: bool = False) -> None:
        w = self.world
        with w.together():
            talk, ruling = self.asked(line), ruling or self.rule(line)
            talk += [said("assistant", shape.written(w, ruling))]
            listed, under_way, met = shape.codes(w, w.here, line), w.matters(), w.people()
            s = self.settle(ruling, push)
            self.show("settled", line=line, tries=ruling["tries"], roll=s.roll)
            talk += [said("user", self.to_tell(s, line))]
            passage = self.tell(talk)
            kept = self.keep(talk, listed, s, line, passage)
            if "cost" not in ruling and s.minutes >= rules.REST:
                w.set(YOU, grit=rules.GRIT)
            for place in s.ended:
                self.ledger.spread(w.things[place], kept["heard"])
            self.close(met, s.minutes, line=line, push=push, ruling=ruling, roll=s.roll, passage=passage, notes=s.notes, gist=kept["gist"])
            self.time_passes(s.minutes, under_way)

    def to_tell(self, s: Settled, line: str) -> str:
        w, there = self.world, f"\nThis is what is there:\n{setting(self.world, self.world.here, None, line)}" if s.came else ""
        return voice("tell", settled="\n".join(s.lines) + there, sounds=sounds(w.dice("ear"), s.moment),
                     nudge=draw(w.dice("nudge"), "nudge").removeprefix("nudge: "), names=self.maker.names().deal(w.dice("names"), "people", 2))

    def tell(self, talk: list[dict]) -> str:
        words = []
        for piece in self.mind.tell(talk):
            words.append(piece)
            self.show("words", text=piece)
        return "".join(words).strip()

    def keep(self, talk: list[dict], listed: list[str], s: Settled, line: str, passage: str) -> dict:
        """What was told is written down, and so it is. When the passage itself lets the day go by, that is how long it took."""
        w = self.world
        asked = voice("keep", news=voice("the news") if s.ended else "")
        kept = self.mind.ask([*talk, said("assistant", passage), said("user", asked)],
                             shape.kept(w, listed, passage, " ".join([line, *s.lines]), s.came, bool(s.ended), s.against, s.minutes))
        s.minutes += ahead(w.minutes + s.minutes).get(kept[shape.TIME], 0)
        s.notes += self.ledger.write(kept, w.here, passage, line)
        return kept

    def close(self, met: list[Thing], minutes: int, **told) -> None:
        """The turn is over. Whoever was there for any of it will remember it, and did nothing of their own meanwhile."""
        w, there = self.world, [p.id for p in self.world.people()]
        everybody = [*dict.fromkeys([*(p.id for p in met), *there])]
        w.close(minutes, **told, **{"at": w.here.id, "with": there, "met": everybody})
        for id in everybody:
            w.set(id, acted=w.minutes)

    def time_passes(self, minutes: int, under_way: list[Thing]) -> None:
        """What was going on already when the turn began has gone on, and whoever you left alone for long enough is themselves again."""
        w = self.world
        for m in under_way:
            self.ledger.step(m, rules.steps(w.minutes - minutes, w.minutes, m.pace))
        for p in [t for t in w.things.values() if t.kind == "person" and t.worn]:
            if self.left_alone(p) >= rules.BREATH:
                w.set(p.id, worn=0)

    def left_alone(self, p: Thing) -> int:
        """Minutes since the player's character last went against them."""
        turns = self.world.turns
        last = max((n for n, t in enumerate(turns) if t.get("ruling", {}).get("against") == p.id), default=-1)
        return sum(t["minutes"] for t in turns[last + 1:])

    # ---- what else the player can do

    def begin(self, who: str, seed: str = "") -> None:
        w, seed = self.world, seed or randbytes(4).hex()
        with w.together():
            made = self.maker.world_for(who, seed)
            opening = said("user", voice("open", scene=scene(w), now=made["now"], sounds=sounds(Random(seed), "talk")))
            s = Settled(minutes=0, came=True)
            s.say(made["now"])
            passage = self.tell([said("system", voice("table", "telling")), opening])                   # there is nothing to rule on yet
            kept = self.keep([said("system", voice(*TURN)), opening], shape.codes(w, w.here), s, who, passage)
            self.close([], s.minutes, seed=seed, tongue=made["tongue"], line=who, passage=passage, notes=s.notes, gist=kept["gist"])

    def again(self) -> tuple[str, dict] | None:
        """The last turn told another way: the same ruling and the same dice, in new words. If it was ruled on something that has been struck
        out since, it is ruled on afresh, and when that is one for the dice it is returned: they have not fallen yet."""
        with self.world.together():
            if last := self.world.back():
                line, ruling = last["line"], last["ruling"]
                if not ruling and self.stakes(ruling := self.rule(line)):
                    return line, ruling
                self.turn(line, ruling, last["push"])
        return None

    def strike(self, id: str, text: str) -> None:
        """The player says that is not how it was, or that nobody of that name was ever there, and at this table that settles it."""
        with self.world.together():
            self.world.strike(id, text)

    def grow(self, choice: str) -> None:
        with self.world.together():
            if choice in self.world.you.offers:
                self.world.new("trait", choice, at=YOU, rank=1)
            self.world.set(YOU, offers=[])

    def ideas(self) -> list[str]:
        """Out of what the player's character knows: any that rested on a secret would give it away."""
        w = self.world
        return self.maker.ask("ideas", shape.THREE, scene=f"{about(w, w.you, w.you)}\n\n{outlook(w, w.here, w.you)}")

    # ---- what it comes to: the engine's part, before a word is told

    def settle(self, r: dict, push: bool) -> Settled:
        w, s = self.world, Settled()
        if "well" not in r:
            lacks = r.get("can they") or f"You do not have {r['with'].removeprefix(shape.OTHER)}"
            s.say(f"It does not happen: {lacks.rstrip('.')}. Tell what the trying looks like, and what is left to do.")
        else:
            s.minutes = (rules.MINUTES | {shape.UNTIL + hour: wait for hour, wait in hours(w.minutes).items()})[r["takes"]]
            if sure := "cost" not in r:
                s.say(r["tries"] if shape.no(r["well"]) else r["well"])
            works, to = sure or self.chance(r, push, s), r["leaves for"]
            if works and to != shape.NOWHERE:
                there, went = self.maker.place(to, w.here), len(s.notes)
                s.say(f"You come to {there.name}.", *self.ledger.go(there.id))
                s.came = len(s.notes) > went
                s.moment = "arrival" if s.came else s.moment
            elif to != shape.NOWHERE:
                s.say(f"You are still at {w.here.name}.")
        if (then := when(w.minutes + s.minutes)) != when(w.minutes):
            s.say(f"It is {then} as this ends.")
        for m in [m for m in w.matters() if m.run >= m.size and w.where(m) == w.here.id]:
            if m.by and w.ground(m.by) != w.here.id:                                 # they have come to do it
                s.notes += self.ledger.moved(m.by, w.here.id)
            self.ledger.conclude(m)
            s.moment = "danger"
            s.say(f"And now, here, around you, what nobody stopped comes about: {m.name}. {m.then}".strip(), f"it has come about: {m.name}")
        return s

    def chance(self, r: dict, push: bool, s: Settled) -> bool:
        """The dice, and all that hangs on them. Returns whether they have what they were after: whoever is tough does not give way at once."""
        w, trait, foe = self.world, *(self.world.things.get(r[key]) for key in ("trait", "against"))
        pool, because = self.pool(r)
        if push := push and w.you.grit > 1:
            w.set(YOU, grit=w.you.grit - 1)
            because.append("+1 pushed")
        roll = rules.roll(w.dice(), pool + push)
        s.roll = {"dice": [*roll.dice], "grade": roll.grade, "because": because}
        s.against = foe.id if foe else ""
        if roll.works:
            s.moment = "well"
            if foe:
                w.set(foe.id, worn=min(foe.tough, foe.worn + rules.WORN[roll.grade]))
            nearer = ", and brings them nearer to this, which they do not have yet" if foe and foe.open else ""
            s.say(f"It goes {'well enough' if roll.costs else roll.grade}{nearer}: {r['well']}")
            if foe:
                self.wears(foe, s)
        if roll.costs:
            s.moment = "danger" if r["cost"] in rules.HARM else "badly"
            badly = "But part of this comes true as well" if roll.works else "It goes badly, and they do not have what they were after"
            s.say(f"{badly}: {r['badly']}")
            self.cost(r, roll, s)
        if not roll.works and trait:
            rank, marks = rules.lesson(trait.rank, trait.marks)
            s.notes += [f"{trait.name}: {rank} now"] * (rank > trait.rank)
            w.set(trait.id, rank=rank, marks=marks)
        return roll.works and not (foe and foe.open)

    def cost(self, r: dict, roll: rules.Roll, s: Settled) -> None:
        """What it takes. Of harm and of time there is a part; anything else is lost whole, so only when it goes badly."""
        w = self.world
        match r["cost"]:
            case hurt if hurt in rules.HARM:
                lost = min(w.you.grit, rules.harm(hurt, roll.grade))
                w.set(YOU, grit=w.you.grit - lost)
                s.say("It hurts you.", f"{lost} grit lost, {w.you.grit} left")
                if not w.you.grit:
                    w.set(YOU, grit=rules.GRIT // 3)
                    s.minutes += rules.MINUTES["a night"]
                    s.say("You have nothing left, and you go down. You live. Tell the fall, and then where and how you come round, hours later, "
                          "and what it has cost you.", "you went down")
            case "time":
                s.minutes = max(2 * s.minutes, 0 if roll.works else rules.MINUTES["an hour"])
                s.say("It takes longer than it should.")
            case what if what == shape.ELSE or roll.works:
                pass
            case code if (t := w.things[code]).kind == "item":
                s.say(f"This is lost to you for good: {t.name}.", *self.ledger.no_more(code))
            case code if (m := w.things[code]).at:
                self.ledger.step(m, 1)
                s.say(f"This gets worse: {m.name}.", f"{m.name}: worse")

    def wears(self, t: Thing, s: Settled) -> None:
        w = self.world
        if t.open:
            still = "has not given way yet" if t.kind == "person" else "is not over yet"
            s.say(f"{t.name} {still}, but it is nearer.", f"{t.name}: {t.worn} of {t.tough}")
        elif t.kind == "person":
            s.say(f"{t.name} gives way, because of what you just did.", f"{t.name} gives way")
        else:
            s.say(f"That is the end of it, because of what you just did: {t.name}.", f"it is over: {t.name}")
            for f in [f for f in w.of(t.id) if f.role == "truth" and f.hidden]:
                s.say(f"And it comes out what was really behind it: {f.text}.", *self.ledger.found(f.id))
            s.ended.append(t.at)
            self.ledger.conclude(t)
