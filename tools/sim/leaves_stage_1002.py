"""(f1002) The room the protocol 3 tests are played in: an inn with a pair of doors and a table, a character with a staff in hand, two ropes,
a dagger and a purse, and a second character standing beside them with a staff of their own. A line is typed through the real turn, and the
stand-in answers its ruling from the request itself, by the names the model would read there. Imported by the leaves_*_1002 tests."""
import re
import sys
from types import SimpleNamespace
from unittest.mock import patch

import simlib
from core.models import Item
from engine import act, checks, features, inventory, lasting, objects

PLACE, SECOND = "tilted_plough", "rowan"
KEY = lambda on=True: patch.dict(lasting.L, {"enabled": on})
bad: list[str] = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


def finish():
    print(f"\n{len(bad)} failed" if bad else "\nall good", file=sys.__stdout__)
    sys.exit(1 if bad else 0)


def code(request: str, name: str) -> str:
    """The code a request gives a name: "f2" for "the double doors", "k1" for a word of what stands."""
    row = re.search(rf"^  ([a-z]\d+(?:\.\d+)?) [^\n]*{re.escape(name)}", request, re.M)
    if not row:
        raise AssertionError(f"no {name!r} in the request:\n{request}")
    return row[1]


def leave(on, what, which=(), at="", blocks=False, secret=False, called="", puts="none", coin=(0, "copper")):
    """A leave by names; `on` "here" or a name in TARGETS. (f1016) `puts`: a loose thing of TARGETS; `coin`: a count and its unit."""
    return dict(on=on, at=at, what=what, own_things="left there" if which else "none", which=list(which), puts_there=puts,
                coin=dict(zip(("count", "unit"), coin)), blocks=blocks, secret=secret, called=called)


def ruling(sense="yes", works="You do it with care, and it holds.", leaves=(), gone=(), doing=act.DOES, needs=(), stakes=None, fail="time_lost",
           answer="", requires=(), instead=(), spends=(), takes=(), ends_at="where they were", took="a moment", **more):
    """What the stand-in answers a request: a function of the request, its names turned into the request's codes. (f1016) `takes`: names of
    TARGETS, or (name,) for a small thing by its name alone."""
    def answer_to(u):
        out = {"reads": "The character does what the line says.", "doing": doing, "sense": sense}
        if sense == "no":
            return {**out, "answer": answer or "It does not happen.", "requires": list(requires), "instead": list(instead), **more}
        out["requires"] = list(requires)
        if sense == "cost":
            out.update(stakes=stakes or {"check": "strength", "hard": "fair"}, fail=fail)
        said = [{**x, "on": x["on"] if x["on"] == "here" else code(u, x["on"]), "which": [code(u.partition("YOUR THINGS (")[2], w) for w in x["which"]],
                 "puts_there": x["puts_there"] if x["puts_there"] == "none" else code(u, x["puts_there"])} for x in leaves]
        for x in said:
            if x["own_things"] == "none":
                del x["which"]
        block = u.partition("STANDING (what earlier")[2].partition("THE PLAYER TRIES")[0]
        out.update(needs=list(needs), works=works, spends=[code(u.partition("YOUR THINGS (")[2], x) for x in spends], took=took,
                   takes=[x[0] if isinstance(x, tuple) else code(u, x) for x in takes],
                   ends_at=ends_at if ends_at == "where they were" else code(u, ends_at))
        if stands := re.findall(r"^  (k\d+) (.*)", block, re.M):
            out["standing"] = {c: "gone" if any(g in line for g in gone) else "unchanged" for c, line in stands}
        return {**out, "lasting": "yes" if said else "no", **({"leaves": said} if said else {}), **more}
    return answer_to


class Room:
    def __init__(self, name: str, seed: int = 7, place: str = PLACE):
        import config
        from ui import console
        self.audit = patch.object(config, "AUDIT_ENABLED", False)      # the reading is the plan the test hands over
        self.audit.start()
        self.stub = simlib.Stub("warrior", seed)
        simlib.install(self.stub)
        self.shown = simlib.quiet_console()
        console.put("status_block", lambda *a, **k: None)
        self.told, self.asked, self.answer = [], [], None
        self.stub.a_ActRuling = self._ruled
        below, told = simlib.below(), self.told

        def chat(**k):
            if k["format"].get("title") == "Narration":
                told.append(str(k["messages"][-1]["content"]))
            return below.chat(**k)
        simlib.stand_in(chat=chat, embed=None, name=name)
        self.place, self.n = place, 0
        self.game = simlib.campaign(name, seed=seed, location=place)
        self.scenes = {"": self.game.scene}
        ws = self.ws
        ws.enter(place)
        me = ws.player_of(ws.acting)
        self.dress(me.character, "A")
        self.game.store.save_player(me)
        with ws.operation("test", "stage") as op:
            self.doors = features.register(ws, place, "the double doors", "tunnel", "A pair of tall oak doors with iron ring handles.", "known",
                                           "staged", extra={"holds": "none"})
            self.table = features.register(ws, place, "the corner table", "ledge", "A scarred oak table by the hearth.", "known", "staged",
                                           extra={"holds": "none"})
            self.dog = objects.make(ws.store, place, "the stray dog", "A thin brown dog dozing by the hearth.", "authored", ws.minutes)
            self.whistle = objects.make(ws.store, place, "a tin whistle", "A child's whistle.", "authored", ws.minutes)
            assert not objects.take(ws.store, self.whistle, ws.acting, ws.minutes)
        assert op.state == "committed", op.failure
        other = simlib.copy_for_guest(ws.player_of(ws.acting), SECOND)
        other.character.name = "Rowan Vale"
        self.dress(other.character, "B")
        self.game.store.save_player(other, SECOND)
        self.seat()

    @staticmethod
    def dress(c, mark: str):
        c.equipment = {"main_hand": Item(uid=f"STAFF{mark}", base="quarterstaff", name="ash quarterstaff")}
        c.inventory = [inventory.make_good("rope", 2).model_copy(update={"uid": f"ROPE{mark}"}), Item(uid=f"DAGGER{mark}", base="dagger", name="dagger")]
        c.coins = 1000

    @property
    def ws(self):
        return self.scenes[""]

    @property
    def store(self):
        return self.game.store

    def character(self, who=""):
        return self.scenes[who].player_of(self.scenes[who].acting).character

    def seat(self):
        """The second character's scene over their saved row."""
        from engine import actor
        from ui import console
        scene = self.game.session.scene(self.game.catalog, self.store.load_player(SECOND), out=console.channel())
        with actor.bind(scene.actor):
            scene.restore(scene.player_of(SECOND).location)
        self.scenes[SECOND] = scene

    def reopen(self):
        self.scenes[""] = self.game.reopen(opening=False)
        self.seat()

    def _ruled(self, u, k):
        self.asked.append(SimpleNamespace(request=str(k["messages"][1]["content"]), schema=k["format"], system=str(k["messages"][0]["content"]), retry=len(k["messages"]) > 2))
        if self.answer is None:
            return simlib.Stub.a_ActRuling(self.stub, u, k)
        return self.answer(str(k["messages"][1]["content"]))

    def say(self, text: str, answer=None, who: str = "", roll: str = "success", kind: str = "other", **step):
        """One typed line through the real turn: what was shown, asked and told, the rows it wrote and the minutes it took."""
        from ui.gui.handoff import AcceptedInput
        scene, self.answer = self.scenes[who], answer
        self.stub.plan = [{"kind": kind, "summary": text, **step}]
        for seen in (self.shown, self.asked, self.told):
            seen.clear()
        self.n += 1
        before, key = scene.minutes, f"line_{self.n}"
        assert self.store.input_outcomes.reserve(scene.acting, key, text) == "accepted"
        with patch.object(checks, "roll", lambda odds, rng=None, c=None: (roll, 1)):
            scene.play(AcceptedInput(text, key, text))
        ops = {op.id: op for op in (*scene.line_ops, *scene.line_failed)}.values()
        return SimpleNamespace(shown=[t for _, t in self.shown], asked=list(self.asked), told=[t for t in self.told if "THE GAME HAS DECIDED" in t
                               or "THE PLAYER ONLY ASKS" in t], rows=[r for op in ops for r in op.rows], states=[op.state for op in ops],
                               failures=[op.failure for op in ops if op.failure], minutes=scene.minutes - before)

    def inside(self, fn, who: str = ""):
        """fn(scene) in an operation of that character's own, as a handler runs: (what it returned, the operation)."""
        from engine import actor
        ws, out = self.scenes[who], []
        with actor.bind(ws.actor), ws.store.character_rows(ws.acting):
            with ws.operation("test", "a step") as op:
                out.append(fn(ws))
        return (out[0] if out else None), op

    def seen_by(self, who: str = ""):
        """What a ruling asked for this character now is shown, and what it can name (engine/act.py scene)."""
        from engine import act
        ws = self.scenes[who]
        return act.scene(ws, ws.acting, act.targets.targets_for(ws, ws.acting))

    def facts(self) -> list:
        return self.store.find_entities(kind="fact", state="standing", place=self.place)

    def where(self, uid: str) -> list[str]:
        """Every saved place that holds this id: each character's pack and worn slots, the ground, and the facts."""
        out = []
        for p in self.store.characters():
            who = "second" if p.character.id == SECOND else "first"
            out += [f"{who} pack" for it in p.character.inventory if it.uid == uid]
            out += [f"{who} worn" for it in p.character.equipment.values() if it.uid == uid]
        for place in self.store.list_places():
            out += ["ground" for it in inventory.ground_items(self.store.load_place(place), self.store.meta.minutes) if it.uid == uid]
        for f in self.store.find_entities(kind="fact"):
            out += [f"fact {f.state}" for d in f.data["items"] if d["uid"] == uid]
        return out

    def sound(self) -> list[str]:
        from tools import turn_items
        return turn_items.item_problems(self.store)
