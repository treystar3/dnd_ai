"""(f934) A seeded walker for take, drop, buy and sell, with a save and reopen in the mix: the roadmap's step 14 in the form that needs
nothing installed (the owner's design of 2026-12-11, "Meravia: testing long action sequences", worked example 3; a copy is in
meravia-evidence/2026-12-21_sequence_tests/SEQUENCE_TESTING_DOC.md). tools/sim/sequence_machine_f934_test.py drives the same parts
from Hypothesis (worked example 2).

Four parts, kept apart so a Hypothesis state machine replaces the first without touching the others:
- the draw (Draw): every choice the walk makes, from one seeded random.Random. The machine's HypothesisDraw stands in its place.
- the lines (LINES): for each kind of line, a builder that reads the world as it is now (the store) and returns a row: who types,
  the line in a player's words, and the plan a correct reader would return for it (handed to the stub; no model call).
- the checks (play): the state rules after every row, layers 1 and 2 of the design, and a small model beside the engine (predict),
  layer 3. The model counts each lot class (a good and the beast it came from) per holder, and expects exactly what the engine's
  lot rule gives (engine/inventory.py choose_lot): words that fit lots of one class move the first of them; words that fit lots of
  two classes move nothing and ask which.
- the replay file (save, load, replay, shrink): a seed, the start drawn from it, the rows, and the rule that failed. A file alone
  plays the run again, and a failing run is cut down by delta debugging to the rows that still break the same rule.
The walker plays the real turn (WorldScene.play) on a real campaign in the test's own saves folder; only the model is the stub.

Blind spots, known and kept: the model takes prices (quote_ware, sell_total), who buys what (buys), the most at once, and whether
a lot fits the pack from the engine's own functions, so a fault inside those is not seen here (a sale the engine prices wrong is
priced wrong by the model too). The line's record names goods by display name, without the beast (operation.transfer is handed
inv.label), so the record check compares by name; the lot class is the model's to check. A reopen runs the scene's opening as
main.py does (simlib's reopen), for the host scene only: a second character's scene is built as the session builds a guest's, its
present read (refresh_present, assign False), with no opening of its own."""
from __future__ import annotations

import json
import random
import re
import sys
from collections import Counter
from contextlib import contextmanager
from functools import partial
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import simlib

PLACES = ("parth", "trading_square")             # a town with an herbalist and a smith, and its square with the chandler, 5 minutes apart
HOME = "parth"
GOODS = ("bandage", "torch", "rope", "lamp_oil", "healing_draught")
THINGS = ("a walking stick", "a clay jug", "a wooden crate")      # the crate is heavy (data/rules/objects.yaml): never lifted
SECOND = "second"
FORMAT = "f934 walk 2"
NUMBER = {1: "one", 2: "two", 3: "three", 4: "four", 5: "five", 6: "six", 7: "seven", 8: "eight", 9: "nine", 10: "ten"}
MASS = {"rope": "lengths of rope", "lamp oil": "flasks of lamp oil", "venison": "cuts of venison", "boar meat": "cuts of boar meat",
        "wolf meat": "cuts of wolf meat"}
# (f934) near-identical lots: each meat bought (no origin) or from a hunt (its beasts' family, as work_actions.py sets it)
MEATS = {"venison": "prey_animal", "boar_meat": "brute_beast", "wolf_meat": "pack_hunter"}


# ------------------------------------------------------------------ the draw: the one seam a Hypothesis machine replaces

class Draw:
    """Every choice of a walk. The Hypothesis machine replaces this with one of the same three methods over `data.draw`
    (HypothesisDraw in tools/sim/sequence_machine_f934_test.py), its rule calling next_row and play as walk does."""

    def __init__(self, seed: int):
        self.rng = random.Random(f"f934:{seed}")

    def pick(self, options):
        options = list(options)
        return options[self.rng.randrange(len(options))]

    def number(self, lo: int, hi: int) -> int:
        return self.rng.randint(lo, hi)

    def chance(self, p: float) -> bool:
        return self.rng.random() < p


def start_of(seed: int, d: Draw | None = None) -> dict:
    """The start of a walk, drawn from its seed (or from `d`, the machine's draw): one character or two, their purses and packs, what
    lies on each ground (two piles of one good among them, and meat lots bought and hunted: near-identical lots), and loose things."""
    d = d or Draw(seed * 7919 + 1)
    two = d.chance(0.4)
    chars = {}
    for who in ("player", SECOND) if two else ("player",):
        chars[who] = {"coins": d.pick([0, 45, 400, 2500, 20000]),
                      "pack": [[g, d.number(1, 6)] for g in GOODS if d.chance(0.45)]
                      + [[m, d.number(1, 4), *([o] if o else [])] for m, fam in MEATS.items() for o in ("", fam) if d.chance(0.25)]}
    ground = {}
    for place in PLACES:
        lots = [[g, d.number(1, 4)] for g in GOODS if d.chance(0.3)]
        if lots and d.chance(0.6):
            lots.append([lots[0][0], d.number(1, 3)])       # (f934) a second pile of the same good, apart on the ground
        lots += [[m, d.number(1, 3), *([o] if o else [])] for m, fam in MEATS.items() for o in ("", fam) if d.chance(0.2)]
        ground[place] = lots
    things = [t for t in THINGS if d.chance(0.6)]
    return {"seed": seed, "minutes": 1500, "chars": chars, "ground": ground, "things": things}


# ------------------------------------------------------------------ words

def several(name: str, n: int) -> str:
    word = NUMBER.get(n, str(n))
    if n == 1:
        return f"one {MASS[name].split()[0][:-1]} of {name}" if name in MASS else f"one {name}"
    if name in MASS:
        return f"{word} {MASS[name]}"
    return f"{word} {name}es" if name.endswith(("ch", "sh", "s", "x")) else f"{word} {name}s"


def good_name(good: str) -> str:
    from engine import inventory as inv
    return inv.GOODS[good].name


def bare(thing: str) -> str:
    return re.sub(r"^(?:a|an|the)\s+", "", thing)


def beasts(good: str, origin: str) -> list[str]:
    """The creatures that yield this good and belong to the origin's family, as a player names them ("dire wolf")."""
    from engine import inventory as inv
    from world.loader import authored
    world = authored()
    return [c.replace("_", " ") for c in inv.GOODS[good].drops_from if world.bestiary.get(c) and world.bestiary[c].family == origin]


def from_words(good: str, origin: str, d: Draw, words: str) -> str:
    """(f934) The words with the beast named, one of two ways a player says it: "the deer venison", "the venison from the elk". The
    first only where the beast's name is no part of the good's ("boar boar meat" is no one's line)."""
    beast = d.pick(beasts(good, origin))
    name = good_name(good)
    if words == f"the {name}" and not set(beast.split()) & set(name.split()) and d.chance(0.5):
        return f"the {beast} {name}"
    return f"{words} from the {beast}"


# ------------------------------------------------------------------ reading the world

def made(spec):
    """A lot of a start's spec: [good, count] or [good, count, the family of the beast it came from]."""
    from engine import inventory as inv
    lot = inv.make_good(spec[0], spec[1])
    if len(spec) > 2:
        lot.origin = spec[2]
    return lot


def good_of(item) -> str:
    return item.good or (item.material if item.base == "raw_material" else "") or f"{item.base}:{item.name}"


def lot_key(item) -> str:
    """(f934) A lot's class as the engine tells lots apart (choose_lot: name, origin, title, source; the walk makes no title or
    source): the good, and the beast's family after an @ when it has one."""
    return good_of(item) + (f"@{item.origin}" if item.origin else "")


def key_good(key: str) -> str:
    return key.split("@")[0]


def shown_name(item) -> str:
    from engine import items
    return items.display_name(item)


def counted(items_) -> Counter:
    out = Counter()
    for i in items_:
        out[lot_key(i)] += i.quantity
    return +out


class Table:
    """One walk's campaign: its characters' scenes by id, opened, closed and reopened here, every check armed."""

    RUNS = [0]

    def __init__(self, start: dict, stub, *, check=True):
        from engine import inventory as inv, objects
        from tools.turn_state import check_world
        self.start, self.stub = start, stub
        self.check_world = partial(check_world, strict=True)
        Table.RUNS[0] += 1
        self.name = f"f934_walk_{start['seed']}_{Table.RUNS[0]}"
        _reset_stub(stub, start["seed"])
        self.game = simlib.campaign(self.name, seed=start["seed"], location=HOME, minutes=start["minutes"])
        store, host = self.game.store, self.game.scene
        host.opening()                                             # (f934) a new game's first open, as main.py runs it: a reopen is the second
        for place in PLACES[::-1]:                                # (f934) every seller met, at both places, by every character
            host.enter(place)
            for npc in host.present:
                for who in start["chars"]:
                    simlib.view(npc, who).met = True
                store.save_npc(npc)
        me = host.player_of(host.acting)
        me.character.coins = start["chars"]["player"]["coins"]
        me.character.inventory = [made(spec) for spec in start["chars"]["player"]["pack"]]
        store.save_player(me)
        for place, lots in start["ground"].items():
            state = store.load_place(place)
            for spec in lots:
                inv.leave_on_ground(state, made(spec), host.minutes)
            store.save_place(state)
        for thing in start["things"]:
            objects.make(store, HOME, thing, minute=host.minutes)
        if SECOND in start["chars"]:
            other = simlib.stood_beside(host, SECOND)            # (f934) doc 45 section 2: the second case is a second character
            del host.player_of
            other.character.coins = start["chars"][SECOND]["coins"]
            other.character.inventory = [made(spec) for spec in start["chars"][SECOND]["pack"]]
            store.save_player(other, SECOND)
        self.seat(host, mark=True)
        if check:
            store.turn_check = self.check_world

    def seat(self, host, mark: bool) -> None:
        """The scenes of the table. mark: the notes marked as shown (a new game's first seating only: a reopen finds them in the save,
        as main.py does, and marking them again would restore what an opening might have lost before it is compared)."""
        self.scenes = {"player": host}
        if SECOND in self.start["chars"]:
            self.scenes[SECOND] = self.game.session.scene(self.game.catalog, self.game.store.load_player(SECOND))
        for who, ws in self.scenes.items():
            if mark:
                simlib.notes_seen(ws, who)
            if not ws.present:
                ws.refresh_present(assign=False)      # (f934) who is there, read and never written, so a first line may trade

    @property
    def store(self):
        return self.game.store

    def who(self) -> list[str]:
        return list(self.start["chars"])

    def minutes(self) -> int:
        return self.store.meta.minutes

    def reopen(self) -> dict:
        """(f934) The game closed and opened as main.py opens a save, its opening run. Returns the save's dump taken the moment the
        opening is done, before this table seats its scenes (seating reads who is present, and a test's own writes must not stand
        between the opening and the comparison with the save that closed)."""
        from storage import statehash
        scene = self.game.reopen(opening=True)
        opened = statehash.dump(self.store)
        self.seat(scene, mark=False)
        self.store.turn_check = self.check_world
        return opened

    def refresh(self, who) -> None:
        """(f934) Who is where `who` stands now, read from the rows and never written, as the turn's own first step reads it: a
        scene is not refreshed while another character plays, and the clock they moved changes who is about and who sells."""
        self.scenes[who].refresh_present(assign=False)

    def close(self, keep: bool = False) -> None:
        """The campaign closed, and its folder removed (a tool's own, marked so) unless `keep`: a failing walk's is kept."""
        from storage import saves
        self.game.close()
        if not keep:
            saves.drop(self.name)

    # ---- what the store holds now
    def player(self, who):
        return self.store.load_player(who)

    def ground(self, place):
        from engine import inventory as inv
        return inv.ground_items(self.store.load_place(place), self.minutes())

    def things_here(self, place):
        from engine import objects
        return objects.here(self.store, place, self.minutes())

    def carried(self, who):
        from engine import objects
        return objects.carried(self.store, who)

    def sellers(self, who):
        """(npc, ware, price now) for every good or material ware of a seller where `who` stands, by their own scene's quote."""
        ws = self.scenes[who]
        out = []
        for npc in ws.present:
            for ware in ws.wares_of(npc):
                if ware.kind in ("item", "material") and ware.item and not ware.id.startswith("stock:"):
                    out.append((npc, ware, ws.quote_ware(npc, ware).price))
        return out

    def buyers(self, who, item):
        ws = self.scenes[who]
        from engine import inventory as inv
        return [n for n in ws.present if ws.buys(n, inv.category(item))]

    def picture(self) -> dict:
        """The model's view of the world: totals of each lot class per holder (never which lot), per character and per place."""
        chars = {}
        for who in self.who():
            p = self.player(who)
            chars[who] = {"coins": p.character.coins, "goods": counted(p.character.inventory), "place": p.location,
                          "things": sorted(e.ref for e in self.carried(who))}
        places = {pl: {"goods": counted(self.ground(pl)), "things": sorted(e.ref for e in self.things_here(pl))} for pl in PLACES}
        return {"chars": chars, "places": places, "minutes": self.minutes()}

    def holdings(self) -> str:
        """Every holding exactly: each character's purse, pack, worn gear and box, each ground's lots, each thing's state, and what
        each seller holds of a good (stock). For the rules that a refusal, or a line with no committed operation, changes nothing."""
        out = {}
        for who in self.who():
            p = self.player(who)
            out[who] = [p.character.coins, [i.model_dump(mode="json") for i in p.character.inventory],
                        {k: (v.model_dump(mode="json") if v else None) for k, v in sorted(p.character.equipment.items())},
                        [i.model_dump(mode="json") for i in p.stash]]
        for pl in PLACES:
            out[pl] = [i.model_dump(mode="json") for i in self.ground(pl)]
        out["things"] = sorted((e.ref, e.state, e.owner, e.place) for e in self.store.find_entities(kind="object"))
        out["stock"] = sorted((e.ref, e.state, int(e.data.get("count", 0))) for e in self.store.find_entities(kind="stock"))
        return json.dumps(out, sort_keys=True, default=str)

    def fingerprint(self) -> str:
        from storage import statehash
        return statehash.digest(self.store)["all"]


def _reset_stub(stub, seed: int) -> None:
    """(f934) The stub's own counters and dice start again for each walk: the same seed is the same run in any process."""
    simlib.NARR_COUNTER[0] = simlib.NAME_COUNTER[0] = simlib.MOMENT_COUNTER[0] = 0
    stub.rng.seed(seed)
    stub.plan = [{"kind": "look"}]


# ------------------------------------------------------------------ the lines: each builds a row from the world as it stands

def _row(who, act, text, plan, **detail):
    return {"who": who, "act": act, "text": text, "plan": plan, "detail": detail}


NAME_BEAST = 0.5                                  # (f934) how often a line about a hunted lot names its beast


def line_take(t: Table, who, d: Draw, valid=True):
    place = t.player(who).location
    lots, things = t.ground(place), t.things_here(place)
    if not valid:
        absent = [g for g in GOODS if g not in {i.good for i in lots}]
        if not absent:
            return None
        g = d.pick(absent)
        return _row(who, "take", f"I pick up the {good_name(g)}.", [{"kind": "pick_up", "item": good_name(g)}], good=g, origin=None,
                    place=place)
    options = [("lot", i) for i in lots] + [("thing", e) for e in things]
    if not options:
        return None
    how, what = d.pick(options)
    if how == "thing":
        return _row(who, "take", f"I pick up {what.name}.", [{"kind": "pick_up", "item": bare(what.name)}], thing=what.ref, place=place)
    name = shown_name(what)
    words = f"the {name}" if what.quantity == 1 else f"the {several(name, what.quantity).split(' ', 1)[1]}"
    named = what.origin if what.origin and d.chance(NAME_BEAST) else None
    if named:
        words = from_words(good_of(what), named, d, words)
    first, _ = _chosen(lots, good_of(what), named)
    every = sum(i.quantity for i in lots if first and lot_key(i) == lot_key(first)) or 1
    return _row(who, "take", f"I pick up {words}.", [{"kind": "pick_up", "item": name, "count": every}], good=good_of(what), origin=named, place=place)


def line_drop(t: Table, who, d: Draw, valid=True):
    p = t.player(who)
    have = counted(p.character.inventory)
    names = {good_of(i): shown_name(i) for i in p.character.inventory}
    if not valid:
        absent = [g for g in GOODS if not any(key_good(k) == g for k in have)]
        if not absent:
            return None
        g = d.pick(absent)
        return _row(who, "drop", f"I drop the {good_name(g)}.", [{"kind": "drop", "item": good_name(g), "count": 1}], good=g,
                    origin=None, count=1)
    things = t.carried(who)
    options = [("lot", k) for k in sorted(have)] + [("thing", e) for e in things]
    if not options:
        return None
    how, what = d.pick(options)
    if how == "thing":
        return _row(who, "drop", f"I set down the {bare(what.name)}.", [{"kind": "drop", "item": bare(what.name)}], thing=what.ref)
    g = key_good(what)
    named = what.split("@")[1] if "@" in what and d.chance(NAME_BEAST) else None
    n = have[what] if named else sum(q for k, q in have.items() if key_good(k) == g)
    name = names[g]
    way = d.pick(["one", "some", "all"]) if n > 1 else "all"
    count = 1 if way == "one" else d.number(2, n) if way == "some" and n > 2 else n
    if named:
        words = f"the {name}" if n == 1 else f"all {several(name, n)}" if way == "all" else several(name, count)
        text = f"I drop {from_words(g, named, d, words)}."
    else:
        text = (f"I drop one {name}." if count == 1 and n > 1 else f"I drop all {several(name, n)}." if way == "all" and n > 1
                else f"I drop the {name}." if n == 1 else f"I drop {several(name, count)}.")
    return _row(who, "drop", text, [{"kind": "drop", "item": name, "count": count}], good=g, origin=named, count=count)


def line_buy(t: Table, who, d: Draw, valid=True):
    offers = t.sellers(who)
    if not offers:
        return None
    npc, ware, price = d.pick(offers)
    coins = t.player(who).character.coins
    if valid:
        top = max(1, min(4, coins // price if price else 4))
        n = d.number(1, top)
    else:
        n = max(1, coins // price + 1) if price else 1            # (f934) more than the purse allows
        if n > 12:
            return None
    name = good_name(ware.item) if ware.kind == "item" else ware.name.split(" ", 1)[-1]
    what = (f"a {name}" if not name[0] in "aeiou" else f"an {name}") if n == 1 else several(name, n)
    role = npc.role.replace("_", " ")
    return _row(who, "buy", f"I buy {what} from the {role}.", [{"kind": "buy", "ware": name, "target": npc.id, "count": n}],
                seller=npc.id, ware=ware.id, item=ware.item, kind=ware.kind, count=n)


def line_sell(t: Table, who, d: Draw, valid=True):
    p = t.player(who)
    have = counted(p.character.inventory)
    ws = t.scenes[who]
    if not valid:
        absent = [g for g in GOODS if not any(key_good(k) == g for k in have)]
        buyers = [n for n in ws.present if t.scenes[who].world.roles[n.role].buys]
        if not absent or not buyers:
            return None
        g, npc = d.pick(absent), d.pick(buyers)
        return _row(who, "sell", f"I sell the {good_name(g)} to the {npc.role.replace('_', ' ')}.",
                    [{"kind": "sell", "item": good_name(g), "target": npc.id, "count": 1}], good=g, origin=None, buyer=npc.id, count=1)
    options = []
    for i in p.character.inventory:
        for npc in t.buyers(who, i):
            options.append((i, npc))
    if not options:
        return None
    item, npc = d.pick(options)
    g = good_of(item)
    named = item.origin if item.origin and d.chance(NAME_BEAST) else None
    n = have[lot_key(item)] if named else sum(q for k, q in have.items() if key_good(k) == g)
    count = d.number(1, n)
    name = shown_name(item)
    what = f"the {name}" if n == 1 else f"all {several(name, n)}" if count == n else several(name, count)
    if named:
        what = from_words(g, named, d, what)
    elif count == 1 and n > 1:
        what = f"one {name}"
    return _row(who, "sell", f"I sell {what} to the {npc.role.replace('_', ' ')}.",
                [{"kind": "sell", "item": name, "target": npc.id, "count": count}], good=g, origin=named, buyer=npc.id, count=count)


def line_move(t: Table, who, d: Draw, valid=True):
    here = t.player(who).location
    to = PLACES[1] if here == PLACES[0] else PLACES[0]
    text = "I walk over to the trading square." if to == "trading_square" else "I walk back to Parth."
    return _row(who, "move", text, [{"kind": "move", "destination": to}], to=to)


def line_wait(t: Table, who, d: Draw, valid=True):
    m = d.pick([15, 30, 60])
    words = {15: "a quarter of an hour", 30: "half an hour", 60: "an hour"}[m]
    return _row(who, "wait", f"I wait here for {words}.", [{"kind": "wait", "wait_minutes": m}], minutes=m)


LINES = {"take": line_take, "drop": line_drop, "buy": line_buy, "sell": line_sell, "move": line_move, "wait": line_wait}
WEIGHTS = {"take": 3, "drop": 3, "buy": 3, "sell": 2, "move": 1, "wait": 1, "reopen": 1}
INVALID = 1 / 6                                    # (f934) about one line in six fits nothing, to exercise the refusals


def next_row(t: Table, d: Draw) -> dict:
    """The next row of a walk: a kind of line by its weight, who types it, and its details from the world as it stands."""
    kinds = [k for k, w in WEIGHTS.items() for _ in range(w)]
    for _ in range(20):
        act = d.pick(kinds)
        if act == "reopen":
            return {"act": "reopen"}
        who = d.pick(t.who())
        t.refresh(who)
        valid = act in ("move", "wait") or not d.chance(INVALID)
        row = LINES[act](t, who, d, valid)
        if row is not None:
            row["valid"] = valid
            return row
    who = t.who()[0]
    return {**line_wait(t, who, d), "valid": True}


# ------------------------------------------------------------------ the model beside the engine (layer 3)

def _copy(picture: dict) -> dict:
    out = json.loads(json.dumps(picture, default=dict))
    for holder in (*out["chars"].values(), *out["places"].values()):
        holder["goods"] = Counter(holder["goods"])
    return out


def _chosen(lots, good, origin):
    """(f934) The lots the engine moves for words naming `good` (and the beast's family `origin`, or None when the words name none),
    by its one rule: the lots that fit the words (scenes/inventory_actions.py on_pick_up, on_drop, shop_actions.py
    sale_selection: inv.select_lot); of those, choose_lot (engine/inventory.py) takes the first when all agree on
    name, origin, title and source, and else asks "Which one" and nothing moves. Returns (the first lot and every lot of its class),
    or (None, []) when nothing moves."""
    fit = [i for i in lots if good_of(i) == good and (origin is None or i.origin == origin)]
    if not fit or len({lot_key(i) for i in fit}) > 1:
        return None, []
    return fit[0], fit


def predict(t: Table, row: dict, before: dict) -> tuple[dict | None, str]:
    """What the line should change, from the picture before it: (the picture after, or None when the model is silent; why silent)."""
    from engine import inventory as inv, objects
    after = _copy(before)
    who, act, det = row.get("who"), row["act"], row.get("detail", {})
    if act == "reopen":
        return after, ""
    late = before["minutes"] - t.start["minutes"] > inv.RULES["ground_days"] * 1440 - 240
    if late:                                                    # (f934) a wait or a walk moves the clock too: a pile may lapse in it
        return None, "lots on the ground may have lain past ground_days and gone"
    if act == "wait":
        return after, ""
    me = after["chars"][who]
    here = after["places"][me["place"]]
    if act == "move":
        me["place"] = det["to"]
        return after, ""
    if act == "take" and "thing" in det:
        e = t.store.load_entity(det["thing"])
        if e is None or e.ref not in here["things"] or "heavy" in e.data.get("tags", []) or len(me["things"]) >= int(objects.O["carried_most"]):
            return after, ""                                    # a heavy thing is not lifted, nor one past what two hands hold
        if inv.is_good(e.name):
            return None, "a thing that names a good becomes that good in the pack"
        here["things"].remove(e.ref)
        me["things"] = sorted(me["things"] + [e.ref])
        return after, ""
    if act == "drop" and "thing" in det:
        if det["thing"] in me["things"]:
            me["things"].remove(det["thing"])
            here["things"] = sorted(here["things"] + [det["thing"]])
        return after, ""
    if act == "buy":
        g, n, price = det.get("item"), det["count"], _price(t, who, det)
        if price is None:
            return None, "the ware is no longer listed here"
        if n * price > me["coins"] or n > t.scenes[who].MOST_AT_ONCE:
            return after, ""
        if not _fits(t, who, _new_lot(g, n)):
            return None, "the pack is full: what does not fit is left on the ground"
        me["coins"] -= n * price
        me["goods"][g] += n
        return after, ""
    g, origin = det["good"], det.get("origin")
    if act == "take":
        first, _ = _chosen(t.ground(me["place"]), g, origin)
        if first is None:
            return after, ""
        every = sum(i.quantity for i in t.ground(me["place"]) if lot_key(i) == lot_key(first))      # (f1177) every pile like it
        if not _fits(t, who, first.model_copy(update={"quantity": every})):
            return None, "the pack is full: what does not fit is left on the ground"
        me["goods"][lot_key(first)] += every
        here["goods"][lot_key(first)] -= every
        return after, ""
    if act in ("drop", "sell"):
        return _carry(t, who, act, det, before, t.player(who).character.inventory, g, origin), ""
    return None, f"no model for {act}"


def _carry(t, who, act, det, before, pack, g, origin):
    """A drop or a sale of `g` (of the family `origin`; "" a lot with none; None the words name none) as the engine settles it."""
    after = _copy(before)
    me = after["chars"][who]
    fit = [i for i in pack if good_of(i) == g and (origin is None or i.origin == origin)]
    first, cls = _chosen(fit, g, None)
    if first is None:
        return after
    held, k, count = sum(i.quantity for i in cls), lot_key(first), det["count"]
    if act == "drop":                                       # (f934) on_drop: take_pieces, the count asked up to what the class holds
        n = min(count, held)
        me["goods"][k] -= n
        after["places"][me["place"]]["goods"][k] += n
        return after
    ws = t.scenes[who]
    buyer = next((n for n in ws.present if n.id == det["buyer"]), None)
    from engine import inventory as inv
    if buyer is None or not ws.buys(buyer, inv.category(first)) or count > held:
        return after                                        # (f934) bind_sale: no buyer of that kind, or fewer held
    me["goods"][k] -= count
    me["coins"] += ws.sell_total(first, buyer, count)
    return after


def _new_lot(g, n):
    from engine import inventory as inv, items
    return inv.make_good(g, n) if g in inv.GOODS else items.make_raw(g).model_copy(update={"quantity": n})


def _fits(t, who, lot) -> bool:
    from engine import inventory as inv
    return inv.fits(list(t.player(who).character.inventory), lot, t.scenes[who].pack_slots())


def _price(t, who, det):
    for npc, ware, price in t.sellers(who):
        if npc.id == det["seller"] and ware.id == det["ware"]:
            return price
    return None


def norm(p: dict) -> str:
    return json.dumps({"chars": {k: {**v, "goods": dict(+Counter(v["goods"]))} for k, v in p["chars"].items()},
                       "places": {k: {**v, "goods": dict(+Counter(v["goods"]))} for k, v in p["places"].items()}}, sort_keys=True)


def same(a: dict, b: dict) -> bool:
    return norm(a) == norm(b)


def told(p: dict) -> str:
    return "; ".join(f"{k}: {v['coins']}c {dict(+Counter(v['goods']))} at {v['place']} things {v['things']}" for k, v in p["chars"].items()) + \
        " | " + "; ".join(f"{k}: {dict(+Counter(v['goods']))} things {v['things']}" for k, v in p["places"].items())


# ------------------------------------------------------------------ the rules (layers 1 and 2) and one row played

class Failed(Exception):
    """A rule broke. `ctx` carries what a KNOWN entry is matched on: the row, the pictures before and after, and
    the line's refusal rows ({why, of})."""

    def __init__(self, rule: str, problems: list[str], **ctx):
        super().__init__(f"{rule}: {problems[:3]}")
        self.rule, self.problems, self.ctx = rule, problems, ctx


def c306_rule(message: str) -> str:
    """(f934) A c306 failure, named by which of its three rules it broke."""
    if "occurs" in message or "no item ID" in message:
        return "c306 custody"
    if "quantity" in message:
        return "c306 stack"
    if "purse" in message:
        return "c306 purse"
    return "c306 other"


def held_once(t: Table) -> list[str]:
    """Every item id in one place and no stack below 1, in the save as it stands (c306's own reading, without its opening baseline:
    a reopen is no input, so c306 alone would take a fault made there as one present before the next line)."""
    from tools import turn_items
    return turn_items.item_problems(t.store)


LABEL = re.compile(r"^(.*?)(?: x(\d+))?$")


def record_problems(t: Table, ws, before_packs: dict) -> list[str]:
    """What the line's committed operations say moved in and out of each pack and hand (operation.transfer) against what the packs
    and hands show, by display name (the record's own names: no beast in them); and every lot a "gained" row names is in that
    character's pack."""
    said = {who: Counter() for who in t.who()}
    gained = []
    for op in ws.line_ops:
        if op.state != "committed":
            continue
        for actor_id, flow, name, row in op.transfers:
            m = LABEL.match(name)
            n = int(m.group(2) or 1)
            if flow in ("in", "out") and actor_id in said:
                said[actor_id][m.group(1)] += n if flow == "in" else -n
        gained += [r for r in op.rows if r.get("kind") == "gained"]
    problems = []
    after = packs(t)
    for who in t.who():
        change = Counter(after[who])
        change.subtract(before_packs[who])
        for name in sorted(set(change) | set(said[who])):
            if change[name] != said[who][name]:
                problems.append(f"{who}'s pack changed by {change[name]:+d} {name}; the line's operations record {said[who][name]:+d}")
    acting = ws.acting
    pack = {i.uid: i.quantity for i in t.player(acting).character.inventory}
    for r in gained:
        for uid, q in (r.get("quantities") or {}).items():
            if pack.get(uid, 0) < q:
                problems.append(f"the record says {q} gained into lot {uid}; {acting}'s pack holds {pack.get(uid, 0)} there")
    return problems


def packs(t: Table) -> dict:
    """Each character's pack by display name, and what they carry in hand by its name (a thing taken is in hand, not in the pack)."""
    from engine import items
    out = {}
    for who in t.who():
        c = Counter()
        for i in t.player(who).character.inventory:
            c[items.display_name(i)] += i.quantity
        for e in t.carried(who):
            c[e.name] += 1
        out[who] = c
    return out


def refused(ws) -> bool:
    """The line was refused: a refusal in its record, and nothing in it moved (no transfer, no coin)."""
    ops = [o for o in ws.line_ops if o.state == "committed"]
    rows = [r for o in ops for r in o.rows]
    return (any(r.get("kind") == "refused" for r in rows) and not any(o.transfers for o in ops)
            and not any("amount" in r for r in rows))


def refusals(ws) -> list[dict]:
    return [{"why": r.get("why", ""), "of": r.get("of", "")} for o in ws.line_ops for r in o.rows if r.get("kind") == "refused"]


def _told_error(e: BaseException) -> list[str]:
    """(f934) An exception as lines, with every note on it: c306 adds its finding as a note to an exception passing through a turn."""
    return [f"{type(e).__name__}: {e}", *[n for note in getattr(e, "__notes__", ()) for n in str(note).splitlines()]]


def play(t: Table, row: dict) -> dict:
    """Play one row and check it. Raises Failed with the rule that broke; returns what the model said: {silent (why, or ""), change
    (the model foresaw a change of the picture)}."""
    from tools.turn_state import TurnStateError
    if row["act"] == "reopen":
        from storage import statehash
        before = statehash.dump(t.store)
        after = t.reopen()
        if statehash.digest(dumped=after)["all"] != statehash.digest(dumped=before)["all"]:
            raise Failed("reopen fingerprint", ["the save does not open to the state it closed on:", *statehash.diff(before, after, 6)])
        if problems := held_once(t):
            raise Failed("held once", problems)
        return {"silent": "", "change": False}
    ws = t.scenes[row["who"]]
    t.refresh(row["who"])
    before, before_packs, held = t.picture(), packs(t), t.holdings()
    expected, why = predict(t, row, before)
    t.stub.plan = [dict(s) for s in row["plan"]]
    try:
        ws.play(row["text"])
    except TurnStateError as e:
        raise Failed(c306_rule(str(e)), [*str(e).splitlines(), *_told_error(e)[1:]])
    except Exception as e:                                      # (f934) the game's own crash out of a line is a fault of its own
        raise Failed("crash", _told_error(e))
    if getattr(ws, "last_crash", False):
        raise Failed("crash", [f"the line rolled back on the game's own fault: {ws.last_failure}"])
    if problems := held_once(t):
        raise Failed("held once", problems)
    if problems := record_problems(t, ws, before_packs):
        raise Failed("record against packs", problems)
    got = t.picture()
    ctx = {"row": row, "before": before, "got": got, "refusals": refusals(ws)}
    if not ws.line_ops and t.holdings() != held:
        raise Failed("no commit, no change", ["no operation of the line committed, yet a holding changed",
                                              f"before: {told(before)}", f"after:  {told(got)}"], **ctx)
    if refused(ws) and t.holdings() != held:
        raise Failed("a refusal changed nothing", ["the line was refused and moved nothing on its record, yet a holding changed",
                                                   f"before: {told(before)}", f"after:  {told(got)}"], **ctx)
    if expected is None:
        return {"silent": why, "change": False}
    if not same(expected, got):
        raise Failed("model", [f"{row['act']} by {row['who']}: {row['text']!r}", f"before:   {told(before)}",
                               f"expected: {told(expected)}", f"got:      {told(got)}",
                               *[f"refused: {r['why']}" for r in ctx["refusals"]]], **ctx)
    return {"silent": "", "change": not same(expected, before)}


# ------------------------------------------------------------------ a walk, a replay, and the shrinker

def walk(seed: int, lines: int, stub, known=None) -> dict:
    """Generate and play one walk: up to `lines` rows from the seed, checked after each. Returns {start, rows, failed, known, said,
    silent, end}. known(row, failed) names a fault already listed (the test's KNOWN): the walk notes it and goes on, the model
    reading the state as it stands after it; any other failure ends the walk. `said` holds, per row, who, the kind, whether the
    model was silent and whether it foresaw a change."""
    start = start_of(seed)
    t = Table(start, stub)
    d = Draw(seed)
    rows, silent, failed, seen, said = [], Counter(), None, [], []
    ok = False
    try:
        for _ in range(lines):
            row = next_row(t, d)
            rows.append(row)
            try:
                out = play(t, row)
            except Failed as f:
                entry = known(row, f) if known else None
                if entry is not None:
                    seen.append({"at": len(rows), "rule": f.rule, "known": entry})
                    continue
                failed = {"at": len(rows), "rule": f.rule, "problems": f.problems}
                break
            said.append({"who": row.get("who", ""), "act": row["act"], "silent": bool(out["silent"]), "change": out["change"]})
            if out["silent"]:
                silent[out["silent"]] += 1
        end = t.fingerprint()
        ok = failed is None
    finally:
        t.close(keep=not ok)                                  # (f934) a failing walk's campaign is kept, the others are removed
    return {"seed": seed, "lines": lines, "start": start, "rows": rows, "failed": failed, "known": seen, "silent": dict(silent),
            "said": said, "end": end}


def replay(start: dict, rows: list[dict], stub, known=None) -> dict | None:
    """Play fixed rows into a new campaign from the start; the first failure not known as {at, rule, problems, failure (the Failed
    itself, never written to a file)}, or None."""
    t = Table(start, stub)
    try:
        for at, row in enumerate(rows, 1):
            if row.get("who") and row["who"] not in t.scenes:
                continue
            try:
                play(t, row)
            except Failed as f:
                if known and known(row, f) is not None:
                    continue
                return {"at": at, "rule": f.rule, "problems": f.problems, "failure": f}
        return None
    finally:
        t.close()


def shrink(start: dict, rows: list[dict], rule: str, stub, budget: int = 300, known=None) -> tuple[list[dict], int]:
    """Delta debugging, the simple form: drop chunks of rows while the same rule still fails. Returns (rows, replays used)."""
    def attempt(rs):
        got = replay(start, rs, stub, known)
        return rs[:got["at"]] if got is not None and got["rule"] == rule else None

    rows = attempt(list(rows)) or list(rows)                        # nothing after the failing row matters
    tried, chunk = 1, max(1, len(rows) // 2)
    while chunk >= 1 and tried < budget:
        at, cut = 0, False
        while at < len(rows) and tried < budget:
            candidate = rows[:at] + rows[at + chunk:]
            tried += 1
            kept = attempt(candidate) if candidate else None
            if kept:
                rows, cut = kept, True
            else:
                at += chunk
        if not cut:
            chunk //= 2
    return rows, tried


def summary(rows: list[dict]) -> str:
    return ", ".join(f"{i}:{r['act']}" + ("" if r.get("valid", True) else "(invalid)") + (f"[{r['who']}]" if r.get("who") and r["who"] != "player" else "")
                     for i, r in enumerate(rows, 1))


def save(path: Path, run: dict, rows=None, failed=None, shrunk_from=None) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    failed = failed if failed is not None else run["failed"]
    body = {"format": FORMAT, "seed": run["seed"], "lines": run["lines"], "start": run["start"], "rows": rows if rows is not None else run["rows"],
            "failed": {k: v for k, v in failed.items() if k != "failure"} if failed else None,
            **({"shrunk_from": shrunk_from} if shrunk_from else {})}
    path.write_text(json.dumps(body, indent=1, sort_keys=True), encoding="utf-8")
    return path


def load(path: Path) -> dict:
    body = json.loads(Path(path).read_text(encoding="utf-8"))
    if body.get("format") != FORMAT:
        raise ValueError(f"{path} is no {FORMAT} replay file")
    return body


# ------------------------------------------------------------------ faults planted to show the checks bite (tests only)

@contextmanager
def _leave_twice():
    """A drop leaves the lot on the ground and a copy of it in the pack."""
    from engine import inventory as inv, actor
    real = inv.leave_on_ground

    def fake(state, item, now, part=""):
        lies = real(state, item, now, part)
        p = actor.current().player
        if p is not None and item.uid not in {i.uid for i in p.character.inventory}:
            p.character.inventory.append(item.model_copy(deep=True))
        return lies
    inv.leave_on_ground = fake
    try:
        yield
    finally:
        inv.leave_on_ground = real


@contextmanager
def _unreceipted():
    """A purchase's price leaves the purse with no receipt."""
    from engine import purse
    real = purse.move

    def fake(c, amount, why, **k):
        if why == "price":
            c.coins += amount
            return amount
        return real(c, amount, why, **k)
    purse.move = fake
    try:
        yield
    finally:
        purse.move = real


@contextmanager
def _other_beast():
    """A drop debits the other beast's lot: the lot the words chose is swapped for one of the same good from another origin."""
    from engine import inventory as inv
    real = inv.take_item

    def fake(bag, first, count=1, **k):
        if sys._getframe(1).f_code.co_name == "_drop_pack" and first.good:
            first = next((i for i in bag if i.good == first.good and i.origin != first.origin), first)
        return real(bag, first, count, **k)
    inv.take_item = fake
    try:
        yield
    finally:
        inv.take_item = real


# (f934) name, the rule that must find it, the fault: each through the engine's own function, in this process, no file changed
PLANTED = (("a drop leaves the lot in the pack too", "c306 custody", _leave_twice),
           ("a purchase pays with no receipt", "c306 purse", _unreceipted),
           ("a drop debits the other beast's lot", "model", _other_beast))
