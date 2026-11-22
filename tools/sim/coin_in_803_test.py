"""(f803) Coin in: every place that adds coin to a character moves it through engine/purse.py move (docs/design/38_one_purse.md,
the second slice; the owner on 2026-11-22, "I approve with the recommended answers"). Before this, a wage, a fight's loot, a reward, a
performance's tips and a find each added to the purse and wrote no row of the turn's record, so the narrator and a person answering
were never told the coin unless the site's own passage happened to say it.
Held here, one site or more of each reason: the purse grows by what it did before, exactly one row of kind received holds it with
that reason and whose purse it was, and its words are told where nothing else tells the coin (a wage, a reward on the road, a coin
found in a search), or are none where the site's own event or passage already tells it, so the same coin is never told twice (a
performance's tips, in the check's own words since f797; a fight's loot, under the aftermath's heads; a camp's coin, in the camp's own
row; a lifted purse, in the pickpocket's passage). A site that wrote a row for the coin already (a cache in a part of a place) writes
one row, the move's, with the same words. Each site's purse line reads as it did. And no statement in the game adds to a character's
coins but the function (the wager, both ways, waits for f805).
Run: python tools/sim/coin_in_803_test.py"""
import ast
import pathlib
import sys
import types
sys.path.insert(0, ".")
sys.path.insert(0, "tools/sim")
import simlib
stub = simlib.Stub("warrior", 2)
simlib.install(stub)
import ui.console as uc
NOTES, LEDGER = [], []
for fn in ("narrate", "say", "npc_says", "dialogue"):
    uc.put(fn, lambda *a, **k: None)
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


def received():
    return [r for r in ledger.this_turn() if r["kind"] == "received"]


def one_row(name, why, gained, before, c, told):
    """The purse grew by `gained`, one received row of `why` holds it, and its words are told (`told`: the words) or none."""
    rows = received()
    check(f"{name}: the purse grows as before", gained > 0 and c.coins == before + gained, (before, gained, c.coins))
    check(f"...exactly one received row, of the reason {why}, the amount, whose purse it was", len(rows) == 1 and rows[0].get("why") == why
          and rows[0].get("amount") == gained and rows[0].get("of") == c.id, rows)
    if not rows:
        return
    if told:
        check("...told, in words that name the coin", money.words(gained) in rows[0].get("say", "") and "settled" in rows[0].get("say", ""),
              rows[0])
        ledger.told()                                             # what no passage of the step took yet, as the next one would
        check("...and handed to the narrator once", TOLD.count(rows[0]["say"]) == 1, (rows[0], TOLD))
    else:
        check("...told to nobody: the site's own words tell this coin", not rows[0].get("say"), rows[0])
    TOLD.clear()


g = simlib.campaign("coin_in_803_test", seed=8, location="trading_square")
ws = g.scene
c = ws.player.character

# ---- a wage (scenes/work_actions.py on_work): told, the work's passage names no amount
ws.enter("tilted_plough")
npc = ws.present[0]
ws.record_work_offer(ws.inferred_offer(npc, "Move these sacks to the cart by the north fence and I'll pay you a fair wage for it."), npc)
job = simlib.offered(ws.store, npc.id, "work")
ledger.begin()
NOTES.clear()
before = c.coins
ws.on_work(A(kind="work", target=npc.id), "I do the work")
one_row("a wage", "wage", c.coins - before, before, c, True)
check("...the work's purse line as it was", any(n.startswith(f"Work done: {job['task']}.") and n.endswith(f"Purse: {money.fmt(c.coins)}")
                                                 for n in NOTES), NOTES)

# ---- tips (scenes/check_actions.py performance): the check's own words tell them (f797), the row tells nobody
ledger.begin()
LEDGER.clear()
before = c.coins
said = ws.performance("strong success")
gained = c.coins - before
one_row("tips", "tips", gained, before, c, False)
check("...the performance's own words give the tips, once", f"They are given {money.words(gained)} in tips." in said, said)
check("...the tips' purse line as it was", LEDGER == [f"Tips: {money.fmt(gained)}"], LEDGER)

# ---- a reward (scenes/road_actions.py road_outcome, help on the road): told
ledger.begin()
LEDGER.clear()
before = c.coins
ws.road_outcome(types.SimpleNamespace(kind="aid", check=""), "normal", "parth", "riverhaven", "parth")
one_row("a reward for help on the road", "reward", c.coins - before, before, c, True)
check("...its purse line as it was", LEDGER == ["You're paid for your trouble, and word of your help gets around."], LEDGER)

# ---- loot: a fight's (services/fight.py award), told under the aftermath's own heads; a camp's (road_actions loot_camp), in its row
from scenes import combat_scene as cs                             # noqa: E402
ledger.begin()
before = c.coins
cs.service_of(ws).award(0, 37)
one_row("a fight's loot", "loot", 37, before, c, False)
ledger.begin()
NOTES.clear()
before = c.coins
ws.loot_camp(2)
one_row("a camp's loot", "loot", c.coins - before, before, c, False)
camp = [r for r in ledger.this_turn() if r["kind"] in ("gained", "left")]
check("...the camp's own row still tells its coin with the find, once", len(camp) == 1 and "stolen coin" in camp[0].get("say", ""), ledger.this_turn())
check("...the camp's purse line as it was", any(n.startswith(f"You search the camp. Stolen coin: {money.fmt(c.coins - before)}. ") for n in NOTES), NOTES)

# ---- a find: a search in a dungeon's chamber (scenes/dungeon_actions.py dungeon_search), told; its passage names no amount
ws.dungeon_here = lambda: {"name": "the old barrow", "floors": [{"level": 3}]}
ws.player.delve = {"floor": 0}
ws.resolve = lambda *a, **k: "success"
ledger.begin()
LEDGER.clear()
before = c.coins
ws.dungeon_search("I search the chamber.")
gained = c.coins - before
one_row("a coin found in a search", "find", gained, before, c, True)
check("...its purse line as it was", LEDGER == [f"Found: {money.words(gained)}."], LEDGER)
del ws.dungeon_here
ws.player.delve = None

# ---- a find that wrote its own row (scenes/part_actions.py, a cache in a part of a place): one row, the move's, its words as they were
from engine import features                                       # noqa: E402
spot = types.SimpleNamespace(ref="part:test", name="the hollow oak", data={"holds": "cache", "sign": "a rotten satchel"})
real_spot, real_save = features.spot_of, ws.store.save_entity
features.spot_of = lambda scene: spot
ws.store.save_entity = lambda e: None
ws.about_spot = lambda *a, **k: True
ledger.begin()
LEDGER.clear()
before = c.coins
ok = ws.search_part(A(kind="search"), "I search the hollow oak.")
gained = c.coins - before
features.spot_of, ws.store.save_entity = real_spot, real_save
del ws.about_spot
rows = received()
check("a part's cache: found, the purse grows as before", ok and gained > 0 and c.coins == before + gained, (ok, before, c.coins))
check("...one row, not two: the move's, the reason find, with the words the cache's row had", len(ledger.this_turn()) == 1 and len(rows) == 1
      and rows[0].get("why") == "find" and rows[0].get("amount") == gained and rows[0].get("ref") == "part:test" and rows[0].get("what") == "cache"
      and rows[0].get("say") == "At the hollow oak the player finds a rotten satchel holding old coin.", ledger.this_turn())
check("...its purse line as it was", LEDGER == [f"Found at the hollow oak: {money.fmt(gained)}"], LEDGER)

# ---- theft: a lifted purse (scenes/field_actions.py field_pickpocket), told in the pickpocket's own passage
mark = ws.present[0]
ledger.begin()
NOTES.clear()
before = c.coins
said = ws.field_pickpocket(types.SimpleNamespace(name="Light Fingers", tier=types.SimpleNamespace(value="light")),
                           A(kind="ability", target=mark.id), "I lift their purse.")
gained = c.coins - before
one_row("a lifted purse", "theft", gained, before, c, False)
check("...the pickpocket's own passage gives the coin, once", f"walk off with {money.words(gained)}." in (said or ""), said)
check("...its purse line as it was", NOTES[:1] == [f"You lift {money.fmt(gained)} from {mark.label(ws.acting)}."], NOTES)

# ---- no statement adds to a character's coins but the function
ROOT = pathlib.Path(".").resolve()
from game_files import game_files                                 # noqa: E402
adds = []
for rel in game_files(ROOT):
    path = rel.as_posix()
    if path in ("engine/purse.py", "character/kit.py"):     # kit.py: a character's starting coin, before any turn (one_purse_802)
        continue
    for node in ast.walk(ast.parse((ROOT / rel).read_text(encoding="utf-8"))):
        if isinstance(node, ast.AugAssign) and isinstance(node.op, ast.Add) and isinstance(node.target, ast.Attribute) \
                and node.target.attr == "coins":
            adds.append(f"{path}:{node.lineno}")
check("no statement of the game adds coin to a character but purse.move", adds == [], adds)

print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
