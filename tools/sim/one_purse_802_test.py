"""(f802) One purse: coin moves through one engine function, engine/purse.py move, which writes the turn's row for it
(docs/design/38_one_purse.md; the owner on 2026-11-22, "I approve with the recommended answers"). 41 statements in 22 files changed
a character's coins, about 18 of them telling nobody. This first slice holds the function and its guard, and moves the sites that
wrote a row already: the shop's purchase, its sale of held goods, its buying of what the player sells, a gift and a bribe.
Held here: move() is signed (more than 0 comes in), never takes the purse below zero (it refuses, or with upto takes what there is),
names its reason from purse.yaml's whys (an unknown one is refused), writes one row of that why's kind with the words given, and
moves nothing and writes nothing for zero. The guard: no code of the game changes a character's coins but this function, and the
sites still to move are counted, a count that may only fall; one place is exempt and says why (making a character, before any turn).
Each moved site writes exactly one row, as before, and moves the purse as before.
Run: python tools/sim/one_purse_802_test.py"""
import ast
import sys
import types
sys.path.insert(0, ".")
sys.path.insert(0, "tools/sim")
import simlib
stub = simlib.Stub("warrior", 2)
simlib.install(stub)
import ui.console as uc
for fn in ("narrate", "say", "npc_says", "dialogue", "ledger", "note"):
    uc.put(fn, lambda *a, **k: None)
uc.put("panel", lambda name, data: False)
from engine import ledger, purse, regard
from llm.contracts import ActionIntent as A

bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


g = simlib.campaign("one_purse_802_test", seed=8, location="trading_square")
ws = g.scene
c = ws.player.character

# ---- the function
ledger.begin()
c.coins = 100
got = purse.move(c, 50, "sale", by="m1", say="The merchant has paid the player; it is settled.")
rows = ledger.this_turn()
check("coin in: the purse grows, and one row of the why's kind holds it", got == 50 and c.coins == 150 and len(rows) == 1
      and rows[0]["kind"] == "received" and rows[0]["amount"] == 50 and rows[0]["why"] == "sale", (got, c.coins, rows))
got = purse.move(c, -30, "price", to="m1", say="The player has paid the merchant; it is settled.")
check("coin out: the purse falls, a paid row", got == -30 and c.coins == 120 and ledger.this_turn()[-1]["kind"] == "paid", (got, c.coins))
from engine import crashlog                                      # noqa: E402
faults = len(crashlog.SESSION) if hasattr(crashlog, "SESSION") else None
got = purse.move(c, -500, "price", to="m1", say="x")
check("never below zero: refused, the purse untouched, no row", got == 0 and c.coins == 120 and len(ledger.this_turn()) == 2, (got, c.coins))
check("...and the refusal is written to the fault log (a cost is checked before it is moved)",
      faults is None or len(crashlog.SESSION) == faults + 1, (faults, getattr(crashlog, "SESSION", None)))
got = purse.move(c, -500, "loss", upto=True, say="")
check("...or with upto, what there is is taken", got == -120 and c.coins == 0 and ledger.this_turn()[-1]["amount"] == 120, (got, c.coins))
check("...and a row with no words is kept, never told", "say" not in ledger.this_turn()[-1] or not ledger.this_turn()[-1]["say"], ledger.this_turn()[-1])
n = len(ledger.this_turn())
check("zero with no words moves nothing and writes nothing", purse.move(c, 0, "tips", say="") == 0 and len(ledger.this_turn()) == n)
purse.move(c, 0, "price", to="m1", say="The player has paid the innkeeper for a room; it is settled.")
check("...a deal settled at no coin (a free room) is still a row, told", len(ledger.this_turn()) == n + 1 and ledger.this_turn()[-1]["amount"] == 0
      and ledger.this_turn()[-1]["kind"] == "paid", ledger.this_turn()[-1])
c.coins = 100
purse.move(c, 30, "wage", who="the miller")
check("with no words of the caller's, the row says it in purse.yaml's words", "30 copper" in ledger.this_turn()[-1].get("say", "")
      and "the miller" in ledger.this_turn()[-1]["say"] and "wage" in ledger.this_turn()[-1]["say"], ledger.this_turn()[-1])
check("...and says whose purse moved", ledger.this_turn()[-1].get("of") == c.id, ledger.this_turn()[-1])
try:
    purse.move(c, 5, "wage", kind="paid")
    check("a caller's field may not be one of the row's own keys", False)
except ValueError:
    check("a caller's field may not be one of the row's own keys", c.coins == 130, c.coins)
c.coins = 100
purse.move(c, -10, "gift", to="m1", say="g")
check("a gift is a given row", ledger.this_turn()[-1]["kind"] == "given", ledger.this_turn()[-1])
try:
    purse.move(c, 5, "luck")
    check("an unknown why is refused", False)
except ValueError:
    check("an unknown why is refused", True)
check("purse.yaml's whys are whole", purse.problems() == [], purse.problems())

# ---- the guard: nothing changes coins but the function
from game_files import game_files                               # noqa: E402
import pathlib                                                  # noqa: E402
ROOT = pathlib.Path(".").resolve()
EXEMPT = {"character/kit.py": "a character made before any turn: its starting coin, before there is a turn to tell"}
LEFT = 2                                                        # the sites still to move; a count that only falls (f805)


def sites():
    out = []
    for rel in game_files(ROOT):
        path = rel.as_posix()
        if path == "engine/purse.py" or path in EXEMPT:
            continue
        tree = ast.parse((ROOT / rel).read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            targets = node.targets if isinstance(node, ast.Assign) else [node.target] if isinstance(node, ast.AugAssign) else []
            if any(isinstance(t, ast.Attribute) and t.attr == "coins" for t in targets):
                out.append(f"{path}:{node.lineno}")
            if isinstance(node, ast.Call) and getattr(node.func, "id", "") == "setattr" and len(node.args) > 1 \
                    and isinstance(node.args[1], ast.Constant) and node.args[1].value == "coins":
                out.append(f"{path}:{node.lineno} (setattr)")
    return out


found = sites()
check(f"no more than {LEFT} places change coins outside the function (a count that only falls)", len(found) <= LEFT, (len(found), found))
check("...and where one has gone, the count here is lowered", len(found) >= LEFT, (len(found), LEFT))
per_file = {}
for site in found:
    per_file[site.split(":")[0]] = per_file.get(site.split(":")[0], 0) + 1
check("...none left in the shop or the inventory's (f804), and the two left are the death's loss and the wager (f805)",
      "scenes/shop_actions.py" not in per_file and "scenes/inventory_actions.py" not in per_file
      and per_file == {"engine/death.py": 1, "scenes/pastime_actions.py": 1}, per_file)

# ---- the moved sites: one row each, the purse as before
ws.enter("tilted_plough")
keeper = next(n for n in ws.present if n.role == "innkeeper")
ware = min(ws.wares_of(keeper), key=lambda w: ws.quote_ware(keeper, w).price)
price = ws.quote_ware(keeper, ware).price


def rows_of(kind):
    return [r for r in ledger.this_turn() if r["kind"] == kind]


ledger.begin()
c.coins = 10 ** 4
ws.on_buy(A(kind="buy", target=keeper.id, ware=ware.id), f"a {ware.name}")
check("a purchase: its price spent, and exactly one paid row with the words it had", c.coins == 10 ** 4 - price and len(rows_of("paid")) == 1
      and "it is settled" in rows_of("paid")[0].get("say", ""), (c.coins, ledger.this_turn()))

from engine import inventory as inv                              # noqa: E402
ledger.begin()
c.coins = 10 ** 4
paid = ws.finish_sale(inv.make_good(next(iter(inv.GOODS)), 1), keeper, quiet=True)
check("a sale: its price received, and exactly one received row", c.coins == 10 ** 4 + paid and len(rows_of("received")) == 1, (paid, ledger.this_turn()))

ledger.begin()
c.coins = 10 ** 4
regard.meet(keeper, ws.acting, ws.minutes).trust = 60
keeper.traits = []
ws.pay_with_coins(A(kind="give", target=keeper.id, item="2 silver"), "I give her two silver, as a gift.", keeper)
check("a gift: one given row, the coin gone", c.coins == 10 ** 4 - 200 and len(rows_of("given")) == 1, (c.coins, ledger.this_turn()))

ledger.begin()
c.coins = 10 ** 4
ws.resolve = lambda *a, **k: "strong success"
ws.offer_bribe(A(kind="give", target=keeper.id, item="2 silver", summary="look the other way"), "Here's two silver to look the other way.", keeper, 200)
check("a bribe taken: one paid row, the coin gone", c.coins == 10 ** 4 - 200 and len(rows_of("paid")) == 1, (c.coins, ledger.this_turn()))

print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
