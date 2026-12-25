"""(f987) The guild's first-time note is told at the hall, not anywhere in a town that has one: it showed on the first walk into
Parth, when the board's pane already gives the fee and the rule from anywhere in town.
Held here, through the real turn and a pane's command: no note in the street or the inn, one in the hall, none for a member; the
same in another town's hall; the row keeps its id, so one who has seen the old words is told nothing again; read by character id.
Run: python tools/sim/guild_note_987_test.py"""
import sys
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 987)
simlib.install(stub)
SHOWN = simlib.quiet_console()
from ui import console                                                                               # noqa: E402
console.put("status_block", lambda *a, **k: None)
from engine import mapview, money, notes, quests                                                     # noqa: E402

bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


FEE = money.words(quests.G["joining_fee"])
WORDS = f"Anyone can read the board, but the guild keeps its contracts for members. It costs {FEE} to join, tin badge included."
g = simlib.campaign("guild_note_987_test", cls="warrior", seed=987, location="parth")
ws = g.scene
ME = ws.acting
world = ws.world


def row():
    return ws.store.load_notes_shown()


def told(n0):
    return [t for k, t in SHOWN[n0:] if k == "note" and "guild" in t]


def play(text):
    stub.plan = [{"kind": "look"}]
    n0 = len(SHOWN)
    ws.play(text)
    return told(n0)


def fresh():
    ws.store.save_notes_shown({})


ws.enter("parth")
got = play("I look around.")
check("no note in the street of a town with a hall", not got and "guild_hall" not in row().get(ME, []), (ws.player.location, got))
ws.enter("tilted_plough")
got = play("I look around.")
check("no note in that town's inn", not got and "guild_hall" not in row().get(ME, []), (ws.player.location, got))
ws.enter("parth")
n0 = len(SHOWN)
ws.play("#quests")
check("no note after a pane's command run in the street", not told(n0) and "guild_hall" not in row().get(ME, []), told(n0))

ws.enter("guild_house")
got = play("I look around the hall.")
check("the note is told in the hall, in its words, with the engine's fee", got == [WORDS], got)
check("...and marked under the same id, so it is told once", "guild_hall" in row().get(ME, []), row())
got = play("I look around the hall again.")
check("...and not again", not got, got)

fresh()
ws.player.guild_rank = "F"
ws.store.save_player(ws.player)
got = play("I look around the hall.")
check("no note in the hall for a member", not got and "guild_hall" not in row().get(ME, []), got)
ws.player.guild_rank = ""
ws.store.save_player(ws.player)

# another town's hall, and its streets
hall = next(p for p in world.places.values() if p.type == "guild" and p.id != "guild_house")
town = mapview.top_of(world, hall.id)
fresh()
ws.enter(town)
got = play("I look around.")
check(f"another town ({town}): none in its streets", ws.player.location != hall.id and not got, (ws.player.location, got))
ws.enter(hall.id)
got = play("I look around the hall.")
check(f"...and one in its hall ({hall.id})", got == [WORDS], got)

# a character's record is read by id
fresh()
ws.enter("parth")
second = simlib.stood_beside(ws, "second", guild_rank="", location="guild_house")
at = notes.At()
check("read by id: a second in the hall is owed it while the scene's own stands in the street",
      notes.hall_unjoined(ws, "second", at) is not None and notes.hall_unjoined(ws, ME, at) is None)
second.location = "tilted_plough"
ws.enter("guild_house")
check("...and a second at the inn is not, while the scene's own stands in the hall",
      notes.hall_unjoined(ws, "second", at) is None and notes.hall_unjoined(ws, ME, at) is not None)
del ws.player_of

g.close()
print("\n" + ("FAILED: " + ", ".join(bad) if bad else "all passed"))
sys.exit(1 if bad else 0)
