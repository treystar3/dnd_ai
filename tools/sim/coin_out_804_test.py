"""(f804) Coin out: every place that takes coin from a character for a price, a fee, a fine, bail, upkeep, a gift or a bribe moves it
through engine/purse.py move (docs/design/38_one_purse.md, the third slice; the owner on 2026-11-22, "I approve with the recommended
answers"). Before this, a mount, a house, a lesson, the guild's joining fee, a hire's fee, a fine, the jail's share, a quirk's cost and
a tithe each took coin and wrote no row of the turn's record, so the narrator and a person answering heard of the coin only where the
site's own passage happened to say it, and none of those passages names the amount.
Held here, one site or more of each reason: the purse falls by what it did before (a fine larger than the purse takes what there is,
as it did), exactly one row of kind paid (given, for a gift) holds it with that reason, the amount and whose purse it was, and its
words are told to the narrator once; a site that wrote a row for the coin already (coin handed to a companion) writes one row, the
move's, with the same words. Each site's purse line reads as it did. And no statement in the game takes coin from a character but the
function (the death's loss waits for f805).
Run: python tools/sim/coin_out_804_test.py"""
import ast
import pathlib
import random
import sys
import types
sys.path.insert(0, ".")
sys.path.insert(0, "tools/sim")
import simlib
stub = simlib.Stub("warrior", 2)
simlib.install(stub)
import ui.console as uc
NOTES, LEDGER, SHOWN = [], [], []
for fn in ("say", "npc_says", "dialogue"):
    uc.put(fn, lambda *a, **k: None)
uc.put("narrate", lambda m, *a, **k: SHOWN.append(m))
uc.put("ledger", lambda m, *a, **k: LEDGER.append(m))
uc.put("note", lambda m, *a, **k: NOTES.append(m))
uc.put("panel", lambda name, data: False)
from engine import ledger, money
from llm.contracts import ActionIntent as A

TOLD = []                                                         # what the narrator was handed, by any passage of the turn
_told = ledger.told
ledger.told = lambda *a, **k: TOLD.extend(out := _told(*a, **k)) or out

bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


def coin_rows():
    return [r for r in ledger.this_turn() if r["kind"] in ("paid", "given", "received")]


def one_row(name, why, taken, before, c, kind="paid", words=None):
    """The purse fell by `taken`, one row of `kind` and `why` holds it, and its words name the coin (or are `words`) and are told once."""
    rows = coin_rows()
    check(f"{name}: the purse falls as before", taken > 0 and c.coins == before - taken, (before, taken, c.coins))
    check(f"...exactly one {kind} row, of the reason {why}, the amount, whose purse it was", len(rows) == 1 and rows[0]["kind"] == kind
          and rows[0].get("why") == why and rows[0].get("amount") == taken and rows[0].get("of") == c.id, rows)
    if not rows:
        return
    say = rows[0].get("say", "")
    if words is None:
        check("...told, in words that name the coin", money.words(taken) in say and "settled" in say, rows[0])
    else:
        check("...told, in the words its row had", say == words, (say, words))
    check("...no facts on the row (they feed lines a player reads)", "facts" not in rows[0], rows[0])
    ledger.told()                                                 # what no passage of the step took yet, as the next one would
    check("...and handed over once by the turn's record (whether a passage reads it is not driven here)", TOLD.count(say) == 1, (say, TOLD))
    TOLD.clear()


def fresh():
    ledger.begin()
    NOTES.clear()
    LEDGER.clear()
    SHOWN.clear()
    TOLD.clear()


g = simlib.campaign("coin_out_804_test", seed=8, location="trading_square", minutes=4 * 60)    # noon: the land agent is at work
ws = g.scene
c = ws.player.character
c.level = 10
ws.narrate = lambda *a, **k: None
from npc.models import NPC                                        # noqa: E402

# ---- a price: a mount bought at a city's stable (scenes/mount_actions.py, engine/mounts.py buy)
from engine import mounts                                         # noqa: E402
city = next(k for k, p in ws.world.places.items() if p.type == "city")
home = ws.player.location
ws.player.location = city
offers = ws.stable_stock()
mount, price = min(offers, key=lambda o: o[1])
c.coins = price + 1000
fresh()
before = c.coins
ws.mount_buy(A(kind="buy", ware=mount["name"]), f"I buy the {mount['name']}")
one_row("a mount's price", "price", before - c.coins, before, c)
check("...its purse line as it was", NOTES[:1] and NOTES[0].startswith(f"You pay {money.fmt(price)} and lead away {mount['name']}. ")
      and NOTES[0].endswith(f"Purse: {money.fmt(c.coins)}"), NOTES)
c.coins = 0
fresh()
ws.player.mounts.clear()
ws.mount_buy(A(kind="buy", ware=mount["name"]), f"I buy the {mount['name']}")
check("...and short of the price, nothing moves and no row (the check before it, as it was)", c.coins == 0 and not coin_rows()
      and NOTES[:1] == [f"{mount['name'][0].upper() + mount['name'][1:]} costs {money.words(price)}; you have {money.words(0)}."],
      (c.coins, coin_rows(), NOTES))
ws.player.location = home

# ---- a fee: a drill with the guild's instructor (scenes/training_actions.py pay_for_training)
teacher = NPC(id="teacher_x", name="Hallam Vey", people="human", role="guild_instructor", location=home)
c.level, c.last_drill_day = 2, -1
c.coins = 10 ** 5
fresh()
before = c.coins
ws.drill(teacher, "I drill with the instructor.")
taken = before - c.coins
one_row("a drill's fee", "fee", taken, before, c)
check("...its purse line as it was", NOTES[:1] and NOTES[0].startswith(f"Drilled for ") and f"Paid {money.fmt(taken)}. +" in NOTES[0], NOTES)

# ---- a fee: the guild's joining fee (scenes/guild_actions.py on_join_guild)
from scenes.guild_actions import G                                # noqa: E402
clerk = NPC(id="clerk_x", name="Odile Marsh", people="human", role="guild_clerk", location=home)
ws.clerk_here = lambda: clerk
ws.player.guild_rank = ""
c.coins = G["joining_fee"] + 77
fresh()
before = c.coins
ws.on_join_guild(A(kind="join_guild"), "I sign the register.")
one_row("the guild's joining fee", "fee", G["joining_fee"], before, c)
check("...its purse line as it was", NOTES[:1] and NOTES[0].startswith(f"You join the adventurers' guild at rank F. Paid {money.fmt(G['joining_fee'])}. "), NOTES)
del ws.clerk_here

# ---- a fee: a hire's (services/party.py hire)
offer = {"id": "h804", "name": "Brenna Coll", "role": "fighter", "level": 2, "rank": "F", "fee": 1500, "blurb": "a steady hand",
         "pronoun": "she"}
ws.player.party = []
c.coins = 4000
fresh()
before = c.coins
try:
    ws.party_service.hire(dict(offer), c.level)
    hired = True
except Exception as e:                                           # noqa: BLE001
    hired = e
check("a hire signs on", hired is True, hired)
one_row("a hire's fee", "fee", 1500, before, c)
from engine import party as party_rules                           # noqa: E402
member = ws.player.party[0] if ws.player.party else {}
fee = party_rules.promotion_fee(member) if member else 0
c.coins = fee + 5
fresh()
before = c.coins
if member:
    ws.party_service.promote(member, c.level)
one_row("a hire's promotion", "fee", fee, before, c)
ws.player.party = []

# ---- a fine: paid to the watch (scenes/law_actions.py settle, "pay")
guard = NPC(id="guard_x", name="Garrick Harl", people="human", role="guard", location=home)
from engine import law                                            # noqa: E402
town = "parth"
c.coins = 9000
fresh()
before = c.coins
ws.settle(guard, town, "pay", 2500)
one_row("a fine paid", "fine", 2500, before, c)
check("...its purse line as it was", NOTES[:1] == [f"You pay {money.fmt(2500)}. Purse: {money.fmt(c.coins)}"], NOTES)

# ---- a bribe: slipped to the watch that stopped them (scenes/law_actions.py settle_bribe)
ws.resolve = lambda *a, **k: "strong success"
c.coins = 9000
fresh()
before = c.coins
ws.settle_bribe(guard, town, 2500)
one_row("a bribe to the watch", "bribe", 2500, before, c)
check("...its purse line as it was", LEDGER == [f"The coins vanish. Purse: {money.fmt(c.coins)}"], LEDGER)
del ws.resolve

# ---- bail: the fine cannot be covered, so the cells, and the jail's share of it, which is more than the purse (serve_time)
c.coins = 300
fresh()
before = c.coins
ws.settle(guard, town, "pay", 2500)
one_row("the jail's share, more than the purse: what there is", "bail", 300, before, c)
check("...its purse lines as they were", NOTES[:1] == ["You cannot cover the fine."] and len(NOTES) > 1
      and NOTES[1] == f"You serve {law.H['jail_days']} days and pay {money.fmt(300)}. Purse: {money.fmt(0)}", NOTES)
c.coins = 0
fresh()
ws.settle(guard, town, "pay", 2500)
check("...and an empty purse pays nothing and writes no row, as nothing was paid before", c.coins == 0 and not coin_rows(), coin_rows())

# ---- a fine larger than the purse: Above the Law (pay_in_standing): the purse is emptied, the rest comes off standing
c.coins = 5000
ws.player.reputation = {town: 10}
fresh()
before = c.coins
ws.pay_in_standing(guard, town, 25000)
one_row("a fine larger than the purse: what there is", "fine", 5000, before, c)
check("...the rest paid in standing, as before", ws.player.reputation[town] == 8, ws.player.reputation)
check("...its purse line as it was", NOTES[:1] and NOTES[0].startswith(f"No cell for you. You pay {money.fmt(5000)}. The rest ({money.fmt(20000)}) "),
      NOTES)

# ---- upkeep: a braggart's round, more than the purse (scenes/quirk_actions.py flaws_on_arrival)
from engine import quirks                                         # noqa: E402
ws.enter("tilted_plough")
mate = {"id": "m804", "name": "Tobin Reyes", "permanent": True, "quirks": {"flaw": "braggart"}, "pronoun": "he"}
ws.quirk_crew = lambda: [mate]
ws.quirk_rng = lambda salt="": types.SimpleNamespace(randrange=lambda n: 0)
ws.store.save_player = lambda p: None
c.coins = 25
fresh()
before = c.coins
ws.flaws_on_arrival()
one_row("a braggart's round, more than the purse: what there is", "upkeep", 25, before, c)
F = quirks.Q["flaws"]["braggart"]
check("...its line as it was", SHOWN == [F["line"].format(name="Tobin", cost=money.fmt(25), **quirks.pronouns(mate))], SHOWN)
mate.pop("bragged_day", None)
c.coins = 0
fresh()
ws.flaws_on_arrival()
check("...and an empty purse pays nothing and writes no row", c.coins == 0 and not coin_rows()
      and SHOWN == [F["line"].format(name="Tobin", cost="nothing, since you have nothing", **quirks.pronouns(mate))], (coin_rows(), SHOWN))
del ws.quirk_crew, ws.quirk_rng

# ---- upkeep: a companion's errand that asks coin, said yes to (scenes/quirk_actions.py errand_intercept)
E = quirks.Q["errands"]["coin"]
mate = {"id": "m806", "name": "Ansel Pike", "permanent": True, "quirks": {"errand": "asked"}, "pronoun": "he", "bond": 0}
ws._errand = (mate, E)
c.coins = E["cost"] + 40
fresh()
before = c.coins
took = ws.errand_intercept("Yes, take it.")
check("an errand's yes is taken", took is True, took)
one_row("an errand's coin", "upkeep", E["cost"], before, c)
check("...its line as it was", SHOWN == [quirks.errand_text(mate, "yes_line", sum=money.words(E["cost"]))], SHOWN)
del ws.store.save_player

# ---- a gift: coin handed to a companion (scenes/inventory_actions.py give_to_hire), which wrote its own row: one row, the move's
mate = {"id": "m805", "name": "Wenna Dorr", "permanent": True, "bond": 0}
c.coins = 1000
fresh()
before = c.coins
ws.give_to_hire(mate, A(kind="give", item="30 copper"), "I give Wenna 30 copper.")
one_row("coin handed to a companion", "gift", 30, before, c, kind="given", words=f"The player has handed Wenna {money.words(30)}; it is theirs now.")
check("...the row is the old one's, to whom included", [r.get("to") for r in ledger.this_turn()] == ["m805"], ledger.this_turn())
check("...its purse line as it was", LEDGER == [f"Gave Wenna {money.fmt(30)}. Purse: {money.fmt(c.coins)}"], LEDGER)

# ---- a gift: a tithe (scenes/inventory_actions.py tithe_box)
temple = next(k for k, p in ws.world.places.items() if p.type == "temple")
ws.player.location = temple
c.coins = 5000
fresh()
before = c.coins
ws.on_give(A(kind="give", item="2 silver", summary="tithe"), "I put 2 silver in the tithe box")
one_row("a tithe", "gift", 200, before, c, kind="given")
check("...its purse line as it was", NOTES[:1] == [f"You leave {money.fmt(200)} in the tithe box. Purse: {money.fmt(c.coins)}"], NOTES)
ws.player.location = home

# ---- a price: a house bought from the land agent, and a strongroom built in it (scenes/property_actions.py property_buy)
from engine import property as prop                               # noqa: E402
ws.enter("cinderhold")
price = prop.P["homes"]["cinderhold"]["price"]
c.coins = price + 10 ** 6
fresh()
before = c.coins
ws.property_buy(A(kind="buy", ware="a house"), "buy a house")
one_row("a house's price", "price", price, before, c)
check("...its purse line as it was", NOTES[:1] and NOTES[0].startswith(f"You buy {prop.P['homes']['cinderhold']['name']} for {money.fmt(price)}. "), NOTES)
ws.enter(prop.home_id("cinderhold"))
up = prop.P["upgrades"]["strongroom"]
fresh()
before = c.coins
ws.property_buy(A(kind="buy", ware="a strongroom"), "buy a strongroom")
one_row("a strongroom's price", "price", up["price"], before, c)
check("...its purse line as it was", NOTES[:1] == [f"You pay for a {up['name']}: {money.fmt(up['price'])}. Purse: {money.fmt(c.coins)}"], NOTES)
ws.home_here()["ruined"] = True
cost = ws.rebuild_cost()
c.coins = cost + 500
fresh()
before = c.coins
ws.property_buy(A(kind="buy", ware="the house"), "rebuild the house")
one_row("a ruined house raised again", "price", cost, before, c)
check("...its purse line as it was", NOTES[:1] and NOTES[0].startswith(f"You pay {money.fmt(cost)} and the builders get to work. "), NOTES)
ws.enter(home)

# ---- a fee for the enchanter (engine/enchanting.py enchant), with no passage of its own
from engine import enchanting, items                              # noqa: E402
blade = items.make(simlib.make_character("warrior", random.Random(1))[1]["weapon"], "rare", 5)
option = next(o for o in enchanting.available(c, blade) if not o.reagent)
fee = enchanting.fee(blade, option)
c.coins = fee + 10
fresh()
before = c.coins
ok, msg = enchanting.enchant(c, blade, option, types.SimpleNamespace(uniform=lambda a, b: 100))
check("an enchantment that fails: the message as it was", not ok and msg == "The binding fails. The reagent is spent and the fee is gone.", msg)
one_row("the enchanter's fee", "fee", fee, before, c)

# ---- the guard: the counts here and in one_purse_802
ROOT = pathlib.Path(".").resolve()
from game_files import game_files                                 # noqa: E402
takes = []
for rel in game_files(ROOT):
    path = rel.as_posix()
    if path in ("engine/purse.py", "character/kit.py"):
        continue
    for node in ast.walk(ast.parse((ROOT / rel).read_text(encoding="utf-8"))):
        if isinstance(node, ast.AugAssign) and isinstance(node.op, ast.Sub) and isinstance(node.target, ast.Attribute) \
                and node.target.attr == "coins":
            takes.append(f"{path}:{node.lineno}")
check("no statement of the game takes coin from a character but purse.move (the death's loss waits for f805)",
      [t.split(":")[0] for t in takes] == ["engine/death.py"], takes)

print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
