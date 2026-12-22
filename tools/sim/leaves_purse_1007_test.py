"""(f1007) Where standing facts are in play the narrator is told the coin on the character, so a count of coins is never invented. Live,
after "I pry up the loose floorboard and hide my purse under it." put all forty silver by, "I count my coins." was told as three silver
and a copper on the table: the narrator was told what the character wears, wields and holds, and nothing of their purse. Each check is
named by the fault it catches; the second character has a purse of their own. With the key off the line is as it was.
Run: python tools/sim/leaves_purse_1007_test.py"""
import sys
from unittest.mock import patch

sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 7)
simlib.install(stub)
SHOWN = simlib.quiet_console()
from engine import actor, lasting, money
from ui import console

PLACE = "guild_house"
bad = []
ASKED = []                                  # (the contract's title, the request) of every call, in order


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


def chat(**k):
    ASKED.append((k["format"].get("title"), k["messages"][-1]["content"]))
    return stub.chat(**k)


simlib.stand_in(chat=chat, embed=None)


def told(ws, coins: int) -> str:
    """The narrator's own line about the character in the request of a look, with this much coin on them."""
    me = ws.player_of(ws.acting)
    me.character.coins = coins
    ws.store.save_player(me, ws.acting)
    stub.plan = [{"kind": "look"}]
    start = len(ASKED)
    with actor.bind(ws.actor), ws.store.character_rows(ws.acting):
        ws.turn("I count my coins.")
    request = next(u for title, u in ASKED[start:] if title == "Narration")
    return next((line for line in request.splitlines() if line.startswith("THE PLAYER: ")), "")


g = simlib.campaign("leaves_purse_1007", seed=7, location=PLACE)
ws = g.scene
ws.enter(PLACE)
other = simlib.copy_for_guest(ws.player_of(ws.acting), "rowan")
g.store.save_player(other, "rowan")
second = g.session.scene(g.catalog, g.store.load_player("rowan"), out=console.channel())
second.enter(PLACE)

before = told(ws, 4000)
check("key off: the narrator's line about the character is as it was", "purse" not in before and before.startswith("THE PLAYER: "), before)
with patch.dict(lasting.L, {"enabled": True}):
    line = told(ws, 4000)
    check("the narrator is told nothing of the coin on the character, and invents a count", line == f"{before}; purse: {money.words(4000)}" and line.endswith("purse: 40 silver"), line)
    line = told(ws, 0)
    check("an empty purse is told as coin", line.endswith("; purse: empty"), line)
    line = told(second, 150)
    check("the second character is told the first one's purse", line.endswith("; purse: 1 silver and 50 copper"), line)
after = told(ws, 4000)
check("key off again: nothing of it stays", after == before, after)
check("the key ships off", lasting.enabled() is False)
g.close()
print(f"\n{len(bad)} failed" if bad else "\nall ok", file=sys.__stdout__)
sys.exit(1 if bad else 0)
