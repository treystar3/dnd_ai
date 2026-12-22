"""(f956) A count before a thing's own name is a count. The origin labels "one (venison)" and "venison one" were read across
"I drop one venison." and "I drop the venison, one at a time.": a meat's own name is also a term of its beasts' family, and the line
was refused as not carried (or, with an origin of that family, took that lot where "a venison" asks which). Held here, below the turn
and through it:
- "one <name>" selects as "a <name>" does for every meat and every material named by a family word, with or without an origin;
- the mirror: "the <name>, one at a time" and "the <name> one piece at a time" select as the rope line does;
- a made thing whose own name begins with a family word (elk antler, imp horn) is found;
- every other line reads as main 27668ff8 did (recorded there 2026-12-21): "one elk", "one deer", "one boar", "one brute beast" are
  family labels, refused when that family is not carried; the bracketed "one (<term>)" is still a merchant gift's exact name and a
  condition's ending; a typed bracket still selects;
- intended and new: "the venison one" beside a plain lot and an origin lot asks which, as the round-two span rule reads it.
Run: python tools/sim/one_meat_count_f956_test.py"""
import sys
from contextlib import closing, nullcontext
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import simlib
from core.models import Item
from engine import inventory as inv, items
from world.loader import authored

bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x)
    if not ok:
        bad.append(n)


world = authored()


def lot(good, n=3, origin="", uid=""):
    it = inv.make_good(good, n)
    return it.model_copy(update={"origin": origin, **({"uid": uid} if uid else {})})


def pick(bag, name, clause):
    s = inv.select_lot(bag, name, clause=clause, world=world)
    return (s.item.uid if s.item else None), s.choices, s.unavailable


def took(bag, name, clause, want):
    got = pick(bag, name, clause)
    return got == (want.uid, (), False), got


def asks(got):
    return got[0] is None and len(got[1]) == 2 and not got[2]


deer, wolf, plain = lot("venison", 2, "prey_animal", "deer"), lot("venison", 2, "pack_hunter", "wolf"), lot("venison", 2, "", "plain")
elk = lot("venison", 2, "elk", "elk")
meal, brute_meal = lot("hearty_meal", 2, "prey_animal", "meal"), lot("hearty_meal", 2, "brute_beast", "brute")
pack_meal = lot("hearty_meal", 2, "pack_hunter", "pmeal")
BAGS = {"plain+deer": [plain, deer], "deer+wolf": [deer, wolf], "elk+plain": [elk, plain], "plain+wolf": [plain, wolf],
        "wolf": [wolf], "plain": [plain], "deer": [deer], "elk": [elk], "meal+brute": [meal, brute_meal], "meal": [meal],
        "brute": [brute_meal], "plain+meal": [plain, meal], "packmeal": [pack_meal]}

# ---- every line that reads as main 27668ff8 read it (clause, bag, the reader's item, main's (lot, choices, refused)), recorded there
MAIN = (
    ('I drop a venison.', 'deer+wolf', 'venison', (None, ('venison (prey animal)', 'venison (pack hunter)'), False)),
    ('I drop a venison.', 'meal+brute', 'hearty meal', (None, ('hearty meal (prey animal)', 'hearty meal (brute beast)'), False)),
    ('I drop a venison.', 'plain+deer', 'venison', (None, ('venison', 'venison (prey animal)'), False)),
    ('I drop a venison.', 'plain+wolf', 'venison', (None, ('venison', 'venison (pack hunter)'), False)),
    ('I drop elk venison.', 'deer+wolf', 'venison', ('deer', (), False)),
    ('I drop elk venison.', 'plain+deer', 'venison', ('deer', (), False)),
    ('I drop elk venison.', 'plain+wolf', 'venison', (None, (), True)),
    ('I drop one deer venison.', 'deer+wolf', 'venison', ('deer', (), False)),
    ('I drop one deer venison.', 'plain+deer', 'venison', ('deer', (), False)),
    ('I drop one deer venison.', 'plain+wolf', 'venison', (None, (), True)),
    ('I drop one of the deer venison.', 'deer+wolf', 'venison', ('deer', (), False)),
    ('I drop one of the deer venison.', 'plain+deer', 'venison', ('deer', (), False)),
    ('I drop one of the deer venison.', 'plain+wolf', 'venison', (None, (), True)),
    ('I drop one wolf meat.', 'packmeal', 'hearty meal', ('pmeal', (), False)),
    ('I drop one wolf venison.', 'deer+wolf', 'venison', ('wolf', (), False)),
    ('I drop one wolf venison.', 'plain+deer', 'venison', (None, (), True)),
    ('I drop one wolf venison.', 'plain+wolf', 'venison', ('wolf', (), False)),
    ('I drop the one (elk).', 'deer+wolf', 'venison', ('deer', (), False)),
    ('I drop the one (elk).', 'plain+deer', 'venison', ('deer', (), False)),
    ('I drop the one (elk).', 'plain+wolf', 'venison', (None, (), True)),
    ('I drop the one (venison).', 'deer+wolf', 'venison', ('deer', (), False)),
    ('I drop the one (venison).', 'meal', 'venison', ('meal', (), False)),
    ('I drop the one (venison).', 'meal+brute', 'hearty meal', ('meal', (), False)),
    ('I drop the one (venison).', 'plain+deer', 'venison', ('deer', (), False)),
    ('I drop the one (venison).', 'plain+meal', 'hearty meal', ('meal', (), False)),
    ('I drop the one (venison).', 'plain+meal', 'venison', (None, (), False)),
    ('I drop the one (venison).', 'plain+wolf', 'venison', (None, (), True)),
    ('I drop the one (wolf).', 'deer+wolf', 'venison', ('wolf', (), False)),
    ('I drop the one (wolf).', 'plain+deer', 'venison', (None, (), True)),
    ('I drop the one (wolf).', 'plain+wolf', 'venison', ('wolf', (), False)),
    ('I drop the one from the elk.', 'deer+wolf', 'venison', ('deer', (), False)),
    ('I drop the one from the elk.', 'plain+deer', 'venison', ('deer', (), False)),
    ('I drop the one from the elk.', 'plain+wolf', 'venison', (None, (), True)),
    ('I drop the venison from the elk.', 'deer+wolf', 'venison', ('deer', (), False)),
    ('I drop the venison from the elk.', 'plain+deer', 'venison', ('deer', (), False)),
    ('I drop the venison from the elk.', 'plain+wolf', 'venison', (None, (), True)),
    ('I drop the venison one.', 'meal', 'venison', ('meal', (), False)),
    ('I drop the venison one.', 'meal+brute', 'hearty meal', ('meal', (), False)),
    ('I drop the venison one.', 'plain+meal', 'hearty meal', ('meal', (), False)),
    ('I drop the venison one.', 'plain+meal', 'venison', (None, (), False)),
    ('I drop the venison.', 'deer+wolf', 'venison', (None, ('venison (prey animal)', 'venison (pack hunter)'), False)),
    ('I drop the venison.', 'meal', 'venison', (None, (), False)),
    ('I drop the venison.', 'meal+brute', 'hearty meal', (None, ('hearty meal (prey animal)', 'hearty meal (brute beast)'), False)),
    ('I drop the venison.', 'plain+deer', 'venison', (None, ('venison', 'venison (prey animal)'), False)),
    ('I drop the venison.', 'plain+meal', 'hearty meal', (None, (), False)),
    ('I drop the venison.', 'plain+meal', 'venison', ('plain', (), False)),
    ('I drop the venison.', 'plain+wolf', 'venison', (None, ('venison', 'venison (pack hunter)'), False)),
    ('I drop the wolf venison.', 'deer+wolf', 'venison', ('wolf', (), False)),
    ('I drop the wolf venison.', 'plain+deer', 'venison', (None, (), True)),
    ('I drop the wolf venison.', 'plain+wolf', 'venison', ('wolf', (), False)),
    ('I drop two venison.', 'deer+wolf', 'venison', (None, ('venison (prey animal)', 'venison (pack hunter)'), False)),
    ('I drop two venison.', 'meal+brute', 'hearty meal', (None, ('hearty meal (prey animal)', 'hearty meal (brute beast)'), False)),
    ('I drop two venison.', 'plain+deer', 'venison', (None, ('venison', 'venison (prey animal)'), False)),
    ('I drop two venison.', 'plain+wolf', 'venison', (None, ('venison', 'venison (pack hunter)'), False)),
    ('I eat the brute beast one.', 'meal+brute', 'hearty meal', ('brute', (), False)),
    ('I eat the one (boar).', 'meal+brute', 'hearty meal', ('brute', (), False)),
    ('I eat the one (brute beast).', 'meal+brute', 'hearty meal', ('brute', (), False)),
    ('I drop a boar.', 'brute', 'hearty meal', ('brute', (), False)),
    ('I drop a boar.', 'meal', 'hearty meal', (None, (), True)),
    ('I drop a boar.', 'meal+brute', 'hearty meal', (None, ('hearty meal (prey animal)', 'hearty meal (brute beast)'), False)),
    ('I drop a brute beast.', 'brute', 'hearty meal', ('brute', (), False)),
    ('I drop a brute beast.', 'meal', 'hearty meal', ('meal', (), False)),
    ('I drop a brute beast.', 'meal+brute', 'hearty meal', (None, ('hearty meal (prey animal)', 'hearty meal (brute beast)'), False)),
    ('I drop a deer.', 'deer', 'venison', ('deer', (), False)),
    ('I drop a deer.', 'deer+wolf', 'venison', (None, ('venison (prey animal)', 'venison (pack hunter)'), False)),
    ('I drop a deer.', 'elk', 'venison', ('elk', (), False)),
    ('I drop a deer.', 'elk+plain', 'venison', (None, ('venison (elk)', 'venison'), False)),
    ('I drop a deer.', 'plain', 'venison', ('plain', (), False)),
    ('I drop a deer.', 'plain+deer', 'venison', (None, ('venison', 'venison (prey animal)'), False)),
    ('I drop a deer.', 'wolf', 'venison', ('wolf', (), False)),
    ('I drop a prey animal.', 'brute', 'hearty meal', ('brute', (), False)),
    ('I drop a prey animal.', 'meal', 'hearty meal', ('meal', (), False)),
    ('I drop a prey animal.', 'meal+brute', 'hearty meal', (None, ('hearty meal (prey animal)', 'hearty meal (brute beast)'), False)),
    ('I drop a wolf.', 'deer', 'venison', (None, (), True)),
    ('I drop a wolf.', 'deer+wolf', 'venison', (None, ('venison (prey animal)', 'venison (pack hunter)'), False)),
    ('I drop a wolf.', 'elk', 'venison', (None, (), True)),
    ('I drop a wolf.', 'elk+plain', 'venison', (None, (), True)),
    ('I drop a wolf.', 'plain', 'venison', (None, (), True)),
    ('I drop a wolf.', 'plain+deer', 'venison', (None, (), True)),
    ('I drop a wolf.', 'wolf', 'venison', ('wolf', (), False)),
    ('I drop an elk.', 'deer', 'venison', ('deer', (), False)),
    ('I drop an elk.', 'deer+wolf', 'venison', (None, ('venison (prey animal)', 'venison (pack hunter)'), False)),
    ('I drop an elk.', 'elk', 'venison', ('elk', (), False)),
    ('I drop an elk.', 'elk+plain', 'venison', (None, ('venison (elk)', 'venison'), False)),
    ('I drop an elk.', 'plain', 'venison', ('plain', (), False)),
    ('I drop an elk.', 'plain+deer', 'venison', (None, ('venison', 'venison (prey animal)'), False)),
    ('I drop an elk.', 'wolf', 'venison', ('wolf', (), False)),
    ('I drop one boar.', 'brute', 'hearty meal', ('brute', (), False)),
    ('I drop one boar.', 'meal', 'hearty meal', (None, (), True)),
    ('I drop one boar.', 'meal+brute', 'hearty meal', ('brute', (), False)),
    ('I drop one brute beast.', 'brute', 'hearty meal', ('brute', (), False)),
    ('I drop one brute beast.', 'meal', 'hearty meal', (None, (), True)),
    ('I drop one brute beast.', 'meal+brute', 'hearty meal', ('brute', (), False)),
    ('I drop one deer.', 'deer', 'venison', ('deer', (), False)),
    ('I drop one deer.', 'deer+wolf', 'venison', ('deer', (), False)),
    ('I drop one deer.', 'elk', 'venison', (None, (), True)),
    ('I drop one deer.', 'elk+plain', 'venison', (None, (), True)),
    ('I drop one deer.', 'plain', 'venison', (None, (), True)),
    ('I drop one deer.', 'plain+deer', 'venison', ('deer', (), False)),
    ('I drop one deer.', 'wolf', 'venison', (None, (), True)),
    ('I drop one elk.', 'deer', 'venison', ('deer', (), False)),
    ('I drop one elk.', 'deer+wolf', 'venison', ('deer', (), False)),
    ('I drop one elk.', 'elk', 'venison', ('elk', (), False)),
    ('I drop one elk.', 'elk+plain', 'venison', ('elk', (), False)),
    ('I drop one elk.', 'plain', 'venison', (None, (), True)),
    ('I drop one elk.', 'plain+deer', 'venison', ('deer', (), False)),
    ('I drop one elk.', 'wolf', 'venison', (None, (), True)),
    ('I drop one prey animal.', 'brute', 'hearty meal', (None, (), True)),
    ('I drop one prey animal.', 'meal', 'hearty meal', ('meal', (), False)),
    ('I drop one prey animal.', 'meal+brute', 'hearty meal', ('meal', (), False)),
    ('I drop one wolf.', 'deer', 'venison', (None, (), True)),
    ('I drop one wolf.', 'deer+wolf', 'venison', ('wolf', (), False)),
    ('I drop one wolf.', 'elk', 'venison', (None, (), True)),
    ('I drop one wolf.', 'elk+plain', 'venison', (None, (), True)),
    ('I drop one wolf.', 'plain', 'venison', (None, (), True)),
    ('I drop one wolf.', 'plain+deer', 'venison', (None, (), True)),
    ('I drop one wolf.', 'wolf', 'venison', ('wolf', (), False)),
)
for clause, bag, name, want in MAIN:
    got = pick(BAGS[bag], name, clause)
    check(f"as main: {clause} [{bag}, read as {name}] -> {want}", got == want, (got, want))
# (f956) "one <family>" is a family label, as on main; "a <family>" is not one, so the two differ where that family is absent:
# "an elk" with only pack hunter venison is that venison, "one elk" is refused (c270: a named family may already be gone).
check("(one elk and an elk differ with only pack hunter venison, as on main)",
      pick([wolf], "venison", "I drop one elk.") == (None, (), True) and pick([wolf], "venison", "I drop an elk.") == ("wolf", (), False),
      (pick([wolf], "venison", "I drop one elk."), pick([wolf], "venison", "I drop an elk.")))
check("(one boar meal is the boar's meal, c270)",
      inv.lot_quantity(lot("hearty_meal", 2, "brute_beast"), "I turn in one boar meal.", world) == 1,
      inv.lot_quantity(lot("hearty_meal", 2, "brute_beast"), "I turn in one boar meal.", world))
# the exact-string readers still see the bracket label for every term (typed_trade's gift, inventory_actions' condition endings)
for it, term in ((deer, "elk"), (deer, "venison"), (wolf, "wolf"), (brute_meal, "brute beast"), (lot("wolf_meat", 1, "pack_hunter"), "wolf meat")):
    check(f"lot_names keeps one ({term}) for {it.name} ({it.origin})", f"one ({term})" in inv.lot_names(it, world),
          inv.lot_names(it, world))

# ---- fixed: a count before a thing's own name (main refused or took another lot)
meats = [g for g in inv.GOODS.values() if g.drops_from]
check("(the meats are the goods beasts yield: venison, boar meat, wolf meat)",
      {g.id for g in meats} >= {"venison", "boar_meat", "wolf_meat"}, [g.id for g in meats])
for g in meats:
    for origin in ("", "elk", "prey_animal", "brute_beast", "pack_hunter"):
        bag = [lot(g.id, origin=origin)]
        ok, got = took(bag, g.name, f"I drop one {g.name}.", bag[0])
        check(f"one {g.name} (origin {origin or 'none'}) is the {g.name} carried, not a family named", ok, got)
    for origin in ("prey_animal", "brute_beast", "pack_hunter"):
        bag = [lot(g.id, uid="plain"), lot(g.id, origin=origin, uid="origin")]
        a, one = pick(bag, g.name, f"I drop a {g.name}."), pick(bag, g.name, f"I drop one {g.name}.")
        check(f"one {g.name} asks as a {g.name} does: plain and {origin}", asks(a) and one == a, (one, a))
        # (f956) intended: the span rule reads "<name> one" as the name and a count; main took the origin lot or refused
        got = pick(bag, g.name, f"I drop the {g.name} one.")
        check(f"new: the {g.name} one asks which beside a plain lot and a {origin} lot", asks(got) and got == a, (got, a))
terms = {t for ts in inv._family_names(world).values() for t in ts}
named = sorted(m for m in items.MATERIALS
               if any(inv._tokens(items.MATERIALS[m].name)[:len(inv._tokens(t))] == inv._tokens(t) for t in terms))
check("(the beast-named materials: boar hide, dire wolf pelt, dragon scale, drake bone, drake scale, hydra scale, troll hide, "
      "winter wolf pelt, wolf hide)", named == ["boar_hide", "dire_wolf_pelt", "dragon_scale", "drake_bone", "drake_scale",
                                                "hydra_scale", "troll_hide", "winter_wolf_pelt", "wolf_hide"], named)
for m in named:
    raw = items.make_raw(m)
    name = items.MATERIALS[m].name
    ok, got = took([raw], name, f"I sell one {name}.", raw)
    check(f"one {name} is the material carried (main refused it)", ok, got)
for label, bag in (("prey animal and pack hunter", [deer, wolf]), ("none and prey animal", [plain, deer]),
                   ("none and pack hunter", [plain, wolf]), ("elk and none", [elk, plain])):
    a = pick(bag, "venison", "I drop a venison.")
    check(f"(a venison asks which: {label})", asks(a), a)
    one = pick(bag, "venison", "I drop one venison.")
    check(f"one venison asks as a venison does: {label}", one == a, (one, a))
    check(f"two venison still asks as a venison does: {label}", pick(bag, "venison", "I drop two venison.") == a,
          pick(bag, "venison", "I drop two venison."))
# a meal cooked from a beast is no venison: "one venison" is the venison beside such a meal, and not the meal alone
ok, got = took([plain, meal], "venison", "I drop one venison.", plain)
check("one venison beside a meal made from prey is the venison (main: nothing)", ok, got)
got = pick([meal], "venison", "I drop one venison.")
check("one venison with only that meal carried is not the meal, as the venison is not (main: the meal)", got == (None, (), False)
      and got == pick([meal], "venison", "I drop the venison."), (got, pick([meal], "venison", "I drop the venison.")))
got, a = pick([meal, brute_meal], "hearty meal", "I drop one venison."), pick([meal, brute_meal], "hearty meal", "I drop a venison.")
check("one venison, read as a hearty meal beside two meals, asks as a venison does (main: the prey meal)", asks(got) and got == a, (got, a))
check("(the meal with venison is still the meal)", took([plain, meal], "hearty meal", "I drop the hearty meal with venison.", meal)[0],
      pick([plain, meal], "hearty meal", "I drop the hearty meal with venison."))
check("(one hearty meal is the meal)", took([plain, meal], "hearty meal", "I drop one hearty meal.", meal)[0],
      pick([plain, meal], "hearty meal", "I drop one hearty meal."))

# ---- fixed: the mirror, "<term> one" read across "the venison, one at a time", where the rope line picks the rope
rope = lot("rope", 3, "", "rope")
for clause in ("I drop the rope, one at a time.", "I sell the rope one piece at a time."):
    check(f"(reference: {clause} is the rope carried)", took([rope], "rope", clause, rope)[0], pick([rope], "rope", clause))
for g in meats:
    for origin in ("", "elk", "prey_animal", "brute_beast", "pack_hunter"):
        bag = [lot(g.id, origin=origin)]
        for clause in (f"I drop the {g.name}, one at a time.", f"I sell the {g.name} one piece at a time."):
            ok, got = took(bag, g.name, clause, bag[0])
            check(f"mirror: {clause} (origin {origin or 'none'}) is the {g.name} carried, as the rope line is", ok, got)
for m in named:
    raw = items.make_raw(m)
    name = items.MATERIALS[m].name
    ok, got = took([raw], name, f"I sell the {name}, one at a time.", raw)
    check(f"mirror: I sell the {name}, one at a time. is the material carried", ok, got)
for label, bag in (("prey animal and pack hunter", [deer, wolf]), ("none and prey animal", [plain, deer]),
                   ("none and pack hunter", [plain, wolf])):
    a, each = pick(bag, "venison", "I drop the venison."), pick(bag, "venison", "I drop the venison, one at a time.")
    check(f"mirror: the venison, one at a time, asks as the venison does: {label}", asks(a) and each == a, (each, a))


# ---- fixed: a made thing whose own name begins with a family word
def made(name, how):
    """A thing with a name of its own, made as the engine makes one: a named goods lot (folio_seal) or named gear (property)."""
    it = Item(uid=items.new_uid(), base="goods", name=name, quantity=2) if how == "goods" else items.make("clothes", name=name)
    return it.model_copy(update={"uid": name.replace(" ", "_").replace("'", "")})


family_words = {t for ts in inv._family_names(world).values() for t in ts}
for name in ("elk antler", "imp horn", "giant's tooth", "soldier's badge", "ooze jelly"):
    check(f"(the first word of {name} is a family word)", inv._tokens(name)[0] in family_words, inv._tokens(name))
    for how in ("goods", "gear"):
        for origin in ("", "prey_animal"):
            thing = made(name, how).model_copy(update={"origin": origin})
            plural = inv._plural_noun(name)
            for clause in (f"I sell one {name}.", f"I drop the {name}, one at a time.", f"I sell the {name}.", f"I sell two {plural}."):
                ok, got = took([thing], name, clause, thing)
                check(f"own name: {clause} finds the {how} called {name} (origin {origin or 'none'})", ok, got)

# ---- through the turn
stub = simlib.Stub("warrior", 7)
simlib.install(stub)
shown = simlib.quiet_console()


def counts(bag):
    out = {}
    for it in bag:
        out[it.good or it.name] = out.get(it.good or it.name, 0) + it.quantity
    return out


def turn(name, kind, line, carried, *, ground=(), extra=None, second=False, place="parth", merchant=False):
    """Play one line with `carried` in the actor's pack (and `ground` on the ground); returns pack and ground counts after, what
    was said, the purse before and after, the pack's lots and what the innkeeper holds. With `merchant`, the line is a gift to the
    innkeeper (its {} is the innkeeper's label), read as lot_actions_c273's merchant gift is."""
    with closing(simlib.campaign(f"f956_{name}", seed=1, location=place, minutes=1500)) as game:
        host, store = game.scene, game.store
        host.enter(place)
        for npc in host.present:
            simlib.view(npc, "player").met = True
            simlib.view(npc, "second").met = True
            store.save_npc(npc)
        who = "player"
        if second:
            other = simlib.stood_beside(host, "second")
            del host.player_of
            other.character.inventory = [c.model_copy() if isinstance(c, Item) else inv.make_good(*c) for c in carried]
            store.save_player(other, "second")
            ws, who = game.session.scene(game.catalog, store.load_player("second")), "second"
        else:
            me = host.player_of(host.acting)
            me.character.inventory = [c.model_copy() if isinstance(c, Item) else inv.make_good(*c) for c in carried]
            store.save_player(me)
            ws = host
        state = store.load_place(place)
        for g, n in ground:
            inv.leave_on_ground(state, inv.make_good(g, n), host.minutes)
        store.save_place(state)
        simlib.notes_seen(ws, who)
        coins = store.load_player(who).character.coins
        first = carried[0] if carried else ground[0]
        step = {"kind": kind, "item": first.name if isinstance(first, Item) else first[0].replace("_", " "), "count": 1}
        step.update(extra or {})
        keeper = next((n for n in host.present if n.role == "innkeeper"), None) if merchant else None
        if keeper:
            simlib.view(keeper).name_known = True
            store.save_npc(keeper)
            stub.gift_addressee = keeper.name.split()[0]
            line, step["target"] = line.format(keeper.label(host.acting)), keeper.id
        stub.plan = [step]
        start = len(shown)
        with patch.dict(inv.RULES, bind_typed_trades=True) if merchant else nullcontext():
            ws.play(line)
        after = store.load_player(who)
        on_ground = counts(inv.ground_items(store.load_place(place), store.meta.minutes))
        said = [text for kind_, text in shown[start:] if kind_ == "note"]
        lots = sorted((it.uid, it.origin, it.quantity) for it in after.character.inventory)
        held = sorted((it.origin, it.quantity) for it in store.load_npc(keeper.id).possessions) if keeper else []
        return counts(after.character.inventory), on_ground, said, coins, after.character.coins, lots, held


def hunter(place="parth"):
    with closing(simlib.campaign("f956_who", seed=1, location=place, minutes=1500)) as game:
        game.scene.enter(place)
        return next((n.id for n in game.scene.present if n.role == "hunter"), None)


def V(uid, origin, n=3):
    return lot("venison", n, origin, uid)


# (f956) As main 27668ff8 (recorded there): the family labels and the bracket labels through the turn.
TWO = [V("plain", ""), V("deer", "prey_animal")]
for name, line, carried, merchant, want in (
        ("n1", "I drop one elk.", [V("wolf", "pack_hunter")], False,
         ({"venison": 3}, {}, ["You aren't carrying that."], [("wolf", "pack_hunter", 3)], [])),
        ("elk", "I drop one elk.", TWO, False,
         ({"venison": 5}, {"venison": 1}, [], [("deer", "prey_animal", 2), ("plain", "", 3)], [])),
        ("bracket", "I drop the one (elk).", TWO, False,
         ({"venison": 5}, {"venison": 1}, [], [("deer", "prey_animal", 2), ("plain", "", 3)], [])),
        ("l2", "I drop the one (elk) if it has spoiled.", TWO, False,
         ({"venison": 6}, {}, ["You aren't carrying that."], [("deer", "prey_animal", 3), ("plain", "", 3)], [])),
        ("l2v", "I drop the one (venison) if it has spoiled.", TWO, False,
         ({"venison": 6}, {}, ["You aren't carrying that."], [("deer", "prey_animal", 3), ("plain", "", 3)], [])),
        ("l1", "I give the one (elk) to {}.", TWO, True,
         ({"venison": 5}, {}, [], [("deer", "prey_animal", 2), ("plain", "", 3)], [("prey_animal", 1)])),
        ("l1v", "I give the one (venison) to {}.", TWO, True,
         ({"venison": 5}, {}, [], [("deer", "prey_animal", 2), ("plain", "", 3)], [("prey_animal", 1)]))):
    pack, ground, said, _, _, lots, held = turn(name, "give" if merchant else "drop", line, carried,
                                                place="tilted_plough" if merchant else "parth", merchant=merchant)
    got = (pack, ground, said, lots, held)
    check(f"as main through the turn: {line} [{', '.join(it.uid for it in carried)}]", got == want, (got, want))

pack, ground, said, *_ = turn("drop", "drop", "I drop one venison.", [("venison", 3)])
check("I drop one venison: one leaves the pack (main: refused)", pack.get("venison") == 2 and ground.get("venison") == 1, (pack, ground, said))
check("I drop one venison: not told it is not carried", "You aren't carrying that." not in said, said)
pack, ground, said, *_ = turn("boar", "drop", "I drop one boar meat.", [("boar_meat", 2)])
check("I drop one boar meat: one leaves the pack", pack.get("boar_meat") == 1 and ground.get("boar_meat") == 1, (pack, ground, said))
pack, ground, said, *_ = turn("hide", "drop", "I drop one wolf meat.", [("wolf_meat", 2), ("rope", 1)])
check("I drop one wolf meat: one leaves the pack", pack.get("wolf_meat") == 1 and ground.get("wolf_meat") == 1, (pack, ground, said))
buyer = hunter()
check("(a hunter at Parth buys meat)", buyer is not None)
pack, ground, said, before, after, *_ = turn("sell", "sell", "I sell one venison to the hunter.", [("venison", 3)],
                                             extra={"target": buyer})
check("I sell one venison: one sold, coin paid", pack.get("venison") == 2 and after > before, (pack, said, before, after))
pack, ground, said, *_ = turn("use", "use", "I eat one venison.", [("venison", 3)])
check("I eat one venison: one eaten", pack.get("venison") == 2, (pack, said))
check("I eat one venison: not told there is nothing to use", "You have nothing like that you can use." not in said, said)
pack, ground, said, *_ = turn("pick", "pick_up", "I pick up one venison.", [], ground=[("venison", 3)])
rope_pack, rope_ground, *_ = turn("rope", "pick_up", "I pick up one rope.", [], ground=[("rope", 3)])
# (f956) A pick-up lifts the whole lot whatever its count, rope too (doc 72's B5); venison now moves as rope does.
check("I pick up one venison: the whole lot comes off the ground, as one rope does (main: not found)",
      (pack.get("venison", 0), ground.get("venison", 0)) == (3, 0) == (rope_pack.get("rope", 0), rope_ground.get("rope", 0)),
      (pack, ground, said, rope_pack, rope_ground))
check("I pick up one venison: not told it cannot be found", "You cannot find it in that spot." not in said, said)
pack, ground, said, *_ = turn("second", "drop", "I drop one venison.", [("venison", 3)], second=True)
check("a second character drops one of their own venison (main: nothing moved)", pack.get("venison") == 2 and ground.get("venison") == 1,
      (pack, ground, said))
# the mirror through the turn: the venison line moves what the rope line moves
rope_after = turn("rope_time", "drop", "I drop the rope, one at a time.", [("rope", 3)])
pack, ground, said, *_ = turn("venison_time", "drop", "I drop the venison, one at a time.", [("venison", 3)])
check("mirror: I drop the venison, one at a time. drops one, as the rope line does",
      (pack.get("venison", 0), ground.get("venison", 0)) == (2, 1) == (rope_after[0].get("rope", 0), rope_after[1].get("rope", 0)),
      (pack, ground, said, rope_after[:3]))
check("mirror: I drop the venison, one at a time. is not told it is not carried", "You aren't carrying that." not in said, said)
pack, ground, said, before, after, *_ = turn("boar_time", "sell", "I sell the boar meat one piece at a time.", [("boar_meat", 3)],
                                             extra={"target": buyer})
check("mirror: I sell the boar meat one piece at a time. sells one for coin (main: refused)",
      pack.get("boar_meat", 0) == 2 and after - before == 6 and pack.get("boar_meat", 0) < 3 and after > before,
      (pack, said, before, after))
# the own name through the turn, by a second character: a goods lot called elk antler moves as one called river stone. "One" drops
# both pieces of such a named goods lot (river stone too, on main and now): a separate fault of the count, not this feature's.
stone = Item(uid="stone956", base="goods", name="river stone", quantity=2)
stone = turn("stone", "drop", "I drop one river stone.", [stone], second=True)
antler = Item(uid="antler956", base="goods", name="elk antler", quantity=2)
pack, ground, said, *_ = turn("antler", "drop", "I drop one elk antler.", [antler], second=True)
check("own name: a second character drops the elk antler as the river stone is dropped (main: nothing moved)",
      (pack.get("elk antler", 0), ground.get("elk antler", 0)) == (0, 2) ==
      (stone[0].get("river stone", 0), stone[1].get("river stone", 0)), (pack, ground, said, stone[:3]))

if bad:
    print(f"\n{len(bad)} FAILED")
    sys.exit(1)
print("\nall ok")
