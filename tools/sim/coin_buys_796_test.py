"""(f796) Coin handed over for a ware buys the count the reading asks for, never the coin's own number (worked from the amount: 15
for "15 copper", 2 for "2 silver"), and only when the coin covers it: the rest stays in the purse, and coin short of the total buys
nothing and is kept, the total said. The line is never read again for a count (the reading is the one reader, tools/sim/
line_patterns_648_test.py) (docs/design/37_prose_the_engine_backs.md, D; the owner on 2026-11-22, "I approve the recommended answers").
Found in a blind play (docs/play/2026-11-22_blind_first_hour.md): "I hand him fifteen copper" was read as giving "15 copper", count
15, and the coin met a ration's price of 15, so 15 rations were bought for 2 silver 25.
The case that found it: the coin is one ware's price, its number read as the count. Second cases of the kind: a bigger coin for one
("1 silver for a mug of ale") buys one and keeps the change; two asked for buys two; coin short of the total buys nothing, is kept,
and the line names the ware whole; a ware the seller gives free buys what is asked with no division; a room overpaid is a room; the
coin is held against the very total the charge takes; and a purchase in words with no coin still buys the count it asks. Known edge,
on the safe side: "two silver for two mugs" reads a count that is the coin's own number, so it buys one and keeps the change.
Run: python tools/sim/coin_buys_796_test.py"""
import sys
sys.path.insert(0, ".")
import simlib
simlib.install(simlib.Stub("warrior", 2))
import ui.console as uc
NOTES, LEDGER = [], []
for fn in ("narrate", "say", "npc_says", "dialogue"):
    uc.put(fn, lambda *a, **k: None)
uc.put("ledger", lambda m, *a, **k: LEDGER.append(m))
uc.put("note", lambda m, *a, **k: NOTES.append(m))
uc.put("panel", lambda name, data: False)
from llm.contracts import ActionIntent as A

bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


g = simlib.campaign("coin_buys_796_test", seed=8, location="trading_square")
ws = g.scene
c = ws.player.character
ws.enter("tilted_plough")
keeper = next((n for n in ws.present if n.role == "innkeeper"), None)
check("(the inn has its keeper)", keeper is not None)
wares = ws.wares_of(keeper)
ware = next((w for w in wares if "ale" in w.id), None) or min(wares, key=lambda w: ws.quote_ware(keeper, w).price)
price = ws.quote_ware(keeper, ware).price
check("(the keeper sells ale, with a price)", price > 1, (ware.id, price))
words = sorted(__import__("engine.inventory", fromlist=["ware_words"]).ware_words(ware))
named = "ale" if "ale" in words else words[0]


def pay(amount: int, count: int, line: str):
    c.coins = 10 ** 5
    NOTES.clear()
    LEDGER.clear()
    ws.pay_with_coins(A(kind="give", target=keeper.id, item=f"{amount} copper", count=count), line, keeper)
    return 10 ** 5 - c.coins


bought = lambda: bool(LEDGER) and not any(line.startswith("Gave") for line in LEDGER)
spent = pay(price, price, f"I hand over {price} copper.")
check("the case: the coin is one ware's price and its number the count: one bought, its price spent", spent == price and bought(),
      (spent, price, LEDGER))
spent = pay(100, 100, f"I hand over 1 silver for a mug of {named}.")
check("a bigger coin for one buys one and keeps the change", spent == price and bought(), (spent, price, LEDGER))
spent = pay(2 * price, 2, f"I hand over {2 * price} copper for two of the {named}.")
check("two asked for, the coin covering them: two bought", spent == 2 * price and bought(), (spent, 2 * price, LEDGER))
spent = pay(200, 2, f"I hand over two silver for two mugs of {named}.")
check("the known edge: a count that is the coin's own number buys one, the change kept", spent == price and bought(),
      (spent, price, LEDGER))
check("the coin's own number, in each coin", ws.count_paid(15, 15) == 1 and ws.count_paid(2, 200) == 1 and ws.count_paid(3, 30000) == 1
      and ws.count_paid(2, 10) == 2 and ws.count_paid(1, 100) == 1 and ws.count_paid(4, 0) == 4)
spent = pay(price - 1, price - 1, f"I hand over {price - 1} copper for the {named}.")
check("coin short of the total buys nothing and is kept", spent == 0 and not LEDGER, (spent, LEDGER))
said = " ".join(NOTES)
check("...the total is said, the ware named whole and the coin said kept", ("the a " not in said.lower() and "stays" in said
      and any(ch.isdigit() for ch in said)), said)
spent = pay(3 * price - 1, 3, f"I hand over {3 * price - 1} copper for three of the {named}.")
check("...and coin short of three buys none of them", spent == 0 and not LEDGER, (spent, LEDGER))
check("...said as three that come to their total", " come to " in " ".join(NOTES), NOTES[-1:])
spent = pay(4 * price, 4 * price, f"I hand over {4 * price} copper for my 2nd {named}.")
check("a coin whose number was read as the count, its own number, buys one", spent == price and bought(), (spent, price, LEDGER))

# ---- the coin is held against the very total a purchase charges (held stock's rest at its trade's price included)
c.coins = 10 ** 5
ws._coin_ceiling = 2 * price - 1
try:
    ok = ws.buy_ware(keeper, ware, f"two {named}", count=2)
finally:
    ws._coin_ceiling = None
check("a purchase whose total the coin does not cover is refused at the charge itself", ok is False and c.coins == 10 ** 5, (ok, c.coins))
ws._coin_ceiling = 2 * price
try:
    ok = ws.buy_ware(keeper, ware, f"two {named}", count=2)
finally:
    ws._coin_ceiling = None
check("...and one it covers goes through", ok is True and c.coins == 10 ** 5 - 2 * price, (ok, 10 ** 5 - c.coins))

real_quote = ws.quote_ware
ws.quote_ware = lambda npc, w, *a, **k: real_quote(npc, w, *a, **k).model_copy(update={"price": 0}) if w.id == ware.id else real_quote(npc, w, *a, **k)
try:
    spent = pay(10, 10, f"I hand over 10 copper for the {named}.")
    check("a ware the seller gives free buys what is asked, with no division", spent == 0 and bought(), (spent, LEDGER, NOTES[-1:]))
except ZeroDivisionError as e:
    check("a ware the seller gives free buys what is asked, with no division", False, repr(e))
finally:
    ws.quote_ware = real_quote

room = next((w for w in wares if "room" in w.id), None)
if room is not None:
    rp = ws.quote_ware(keeper, room).price
    c.coins = 10 ** 5
    NOTES.clear()
    LEDGER.clear()
    ws.pay_with_coins(A(kind="give", target=keeper.id, item=f"{rp + 100} copper", count=rp + 100),
                      f"I hand over {rp + 100} copper for a room for the night.", keeper)
    check("a room overpaid is a room, its price spent", 10 ** 5 - c.coins == rp and bought(), (10 ** 5 - c.coins, rp, LEDGER, NOTES[-1:]))

c.coins = 10 ** 5
ws.on_buy(A(kind="buy", target=keeper.id, ware=ware.id, count=2), f"Two mugs of {named}, please.")
check("a purchase in words with no coin still buys the count it asks", 10 ** 5 - c.coins == 2 * price, (10 ** 5 - c.coins, 2 * price))

print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
