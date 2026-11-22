"""(f805) The last coin moves: a wager won or lost and the coin lost at a death go through engine/purse.py move (docs/design/38_one_purse.md,
the fourth slice; the owner on 2026-11-22, "I approve with the recommended answers"), and the guard reaches zero: nothing in the game
changes a character's coins but the function, a new character's starting coin (character/kit.py, before any turn) exempt.
Held here: a throw won and a throw lost move the purse as before, each one row (received, paid) of the reason wager with the amount and
whose purse, told in words that name the coin, the purse line as it was; a throw that breaks even moves nothing and writes no row; a
death takes the share it did, one paid row of the reason loss told in words that name what was lost and kept (the Threshold's event
reaches only the goddess and the page), and a death that costs nothing writes no row; the waking passage is told of a lighter purse
only when the purse is lighter.
Run: python tools/sim/wager_death_805_test.py"""
import ast
import pathlib
import sys
sys.path.insert(0, ".")
sys.path.insert(0, "tools/sim")
import simlib
stub = simlib.Stub("warrior", 2)
simlib.install(stub)
import ui.console as uc
LEDGER = []
for fn in ("say", "npc_says", "dialogue", "narrate", "note"):
    uc.put(fn, lambda *a, **k: None)
uc.put("ledger", lambda m, *a, **k: LEDGER.append(m))
uc.put("panel", lambda name, data: False)
from engine import checks, combat, death, ledger, money          # noqa: E402
from llm.contracts import ActionIntent as A                       # noqa: E402

bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


def coin_rows():
    return [r for r in ledger.this_turn() if r["kind"] in ("paid", "given", "received")]


g = simlib.campaign("wager_death_805_test", seed=5, location="tilted_plough", minutes=4 * 60)
ws = g.scene
c = ws.player.character
ws.narrate = lambda *a, **k: None
ws.enter("tilted_plough")
who = next(n for n in ws.present if n.role in ("innkeeper", "server", "cook"))

# ---- a wager: the roll held to each degree
_roll = checks.roll
for degree, kind in (("success", "received"), ("strong success", "received"), ("failure", "paid")):
    checks.roll = lambda *a, _d=degree, **k: (_d, 50)
    c.coins = 1000
    ledger.begin()
    LEDGER.clear()
    ws.on_gamble(A(kind="gamble", target=who.id, item="100 copper"), "I throw dice for 100 copper")
    moved = c.coins - 1000
    rows = coin_rows()
    check(f"a throw at {degree}: the purse moves by the payout, as before", moved == round(100 * {"success": 1.0, "strong success": 2.0,
                                                                                                   "failure": -1.0}[degree]), moved)
    check(f"...one {kind} row of the reason wager, the amount, whose purse", len(rows) == 1 and rows[0]["kind"] == kind
          and rows[0].get("why") == "wager" and rows[0].get("amount") == abs(moved) and rows[0].get("of") == c.id, rows)
    say = rows[0].get("say", "") if rows else ""
    check("...told, in words that name the coin and who played", money.words(abs(moved)) in say and who.label(ws.acting) in say
          and "settled" in say, say)
    check("...no facts on the row", bool(rows) and "facts" not in rows[0], rows)
    check("...its purse line as it was", LEDGER == [(f"Won {money.fmt(moved)}" if moved > 0 else f"Lost {money.fmt(-moved)}")
                                                    + f" at {money.fmt(100)} a throw. Purse: {money.fmt(c.coins)}"], LEDGER)
checks.roll = lambda *a, **k: ("partial", 50)
c.coins = 1000
ledger.begin()
LEDGER.clear()
ws.on_gamble(A(kind="gamble", target=who.id, item="100 copper"), "I throw dice for 100 copper")
check("a throw that breaks even moves nothing and writes no row", c.coins == 1000 and not coin_rows()
      and LEDGER == [f"Broke even at {money.fmt(100)} a throw. Purse: {money.fmt(1000)}"], (c.coins, coin_rows(), LEDGER))
checks.roll = _roll

# ---- the coin lost at a death (engine/death.py die)
c.coins = 1001
ledger.begin()
summary = death.die(c)
share = combat.RULES["death"]["coin_lost"]
rows = coin_rows()
check("a death takes the share it did", summary["coins_raw"] == int(1001 * share) and c.coins == 1001 - int(1001 * share), (summary, c.coins))
check("...one paid row of the reason loss, the amount, whose purse", len(rows) == 1 and rows[0]["kind"] == "paid"
      and rows[0].get("why") == "loss" and rows[0].get("amount") == summary["coins_raw"] and rows[0].get("of") == c.id, rows)
say = rows[0].get("say", "") if rows else ""
check("...told, in words that name what was lost and what was kept", money.words(summary["coins_raw"]) in say
      and money.words(c.coins) in say and "settled" in say, say)
check("...no facts on the row", bool(rows) and "facts" not in rows[0], rows)
check("...and handed over once by the turn's record", ledger.told() == [say] and ledger.told() == [], say)
check("...the summary the Threshold is told as it was", summary["coins"] == money.fmt(summary["coins_raw"])
      and summary["kept"] == money.fmt(c.coins), summary)
c.coins = 0
c.health = c.stamina = c.mana = None
ledger.begin()
summary = death.die(c)
check("a death with an empty purse costs nothing and writes no row", summary["coins_raw"] == 0 and c.coins == 0 and not coin_rows(),
      (summary, coin_rows()))

# ---- a death outside a fight, through the scene (scenes/world.py dies): the waking passage claims only what was lost
BRIEFS = []
ws.narrate = lambda brief, *a, **k: BRIEFS.append(brief)
ws.goddess_now = lambda *a, **k: None                             # her words are a model call of their own, not this test's
for coins, lighter in ((1001, True), (0, False)):
    ws.enter("tilted_plough")
    c.coins = coins
    c.health = c.stamina = c.mana = None
    from engine import pools                                      # noqa: E402
    pools.fill_missing(c)
    ledger.begin()
    BRIEFS.clear()
    ws.dies(ws.acting)
    waking = next((b for b in BRIEFS if "alive again" in b), "")
    check(f"a death with {coins} copper: the waking passage " + ("tells a lighter purse" if lighter else "claims no lighter purse"),
          bool(waking) and ("lighter purse" in waking) == lighter, BRIEFS)
    check("...and the purse as the death left it", c.coins == coins - int(coins * share), c.coins)

# ---- the guard at zero: nothing in the game takes coin but the function
from game_files import game_files                                # noqa: E402
ROOT = pathlib.Path(".").resolve()
found = []
for rel in game_files(ROOT):
    path = rel.as_posix()
    if path in ("engine/purse.py", "character/kit.py"):
        continue
    for node in ast.walk(ast.parse((ROOT / rel).read_text(encoding="utf-8"))):
        targets = node.targets if isinstance(node, ast.Assign) else [node.target] if isinstance(node, ast.AugAssign) else []
        if any(isinstance(t, ast.Attribute) and t.attr == "coins" for t in targets):
            found.append(f"{path}:{node.lineno}")
check("no statement of the game changes coins but purse.move (a new character's starting coin exempt)", found == [], found)

if bad:
    print(f"\nFAILED: {len(bad)}", file=sys.__stdout__)
    sys.exit(1)
print("\nALL PASS", file=sys.__stdout__)
