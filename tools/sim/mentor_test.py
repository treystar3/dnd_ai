"""The first contract, out with the one who sees a new hunter through it: the rules of it that are the game's and not her words (her day is
day_1056_test's, the floor floor_1056_test's, what she does in the troll's fight troll_1057_test's). Held by typed lines and clicks:
- the posting is the only one the hall's board and its pane show; it is the guild's, F rank, three wolves of the Greywood, with no day it
  runs out on; a line that asks for another takes nothing; taken, the board is empty; she is not for hire, nor sent off as a hire is;
- a search finds its wolves in the wood it names and nowhere else, and takes time; they are of the character's own level, whatever it is;
- a draught drunk in a fight takes no round, and is the one thing used in its turn; the next turn allows another; its figure has its working
  as a blow's has, and the window can open it;
- the troll is a fight of its own level and health; its blow on her is recorded, with a figure; it brings no experience and no coin.
Run: python tools/sim/mentor_test.py"""
import re
import sys
from types import SimpleNamespace as NS
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 3)
simlib.install(stub)
SHOWN = simlib.quiet_console()
import ui.console as uc                                                                    # noqa: E402
uc.put("status_block", lambda *a, **k: None)
from engine import inventory, mentor, routines                                             # noqa: E402

routines.away = lambda *a, **k: False                        # who is here is the test's to say
CHOICE = [{}]
stub.bot = NS(combat_choice=lambda: dict(CHOICE[0]))
bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


M = mentor.M
HALL, WOOD, POTION = "guild_house", M["hunt"]["place"], M["hunt"]["potion"]


def game(name, location, minutes=1800, level=1, along=""):
    """A campaign of the test's own: her record as an opening makes it, the character of this level, she going along at the stage `along`."""
    g = simlib.campaign(name, seed=5, location=location, minutes=minutes, never_mentor=False)
    ws = g.scene
    ws.open_world()
    simlib.notes_seen(ws)
    ws.maybe_encounter = lambda *a, **k: False
    ws.player.guild_rank, ws.player.character.level = "F", level
    ws.store.save_player(ws.player)
    ws.enter(location)
    if along:
        simlib.goes_along(ws, along)
    return g, ws


def line(ws, text, **step):
    stub.plan, n = [step], len(SHOWN)
    ws.play(text)
    stub.plan = None
    return SHOWN[n:]


def fought(ws, text, **choice):
    CHOICE[0] = choice
    return line(ws, text, kind="look")


def carried(ws):
    return sum(i.quantity for i in ws.player.character.inventory if i.good == POTION)


def put(ws, change):
    """A change to the fight under way, saved as the game saves it."""
    with ws.operation("test", ""):
        change(ws.combat.fight)
        ws.store.save_combat(ws.combat.to_json())


# ---- 1. the posting
g, ws = game("mentor_test", HALL)
line(ws, "I look around.", kind="look")                      # she comes over to one with a badge, and the posting is up
board, pane = ws.ensure_board(), ws.board_data()["postings"]
check("1. the board holds one posting, hers, and the pane shows that one", mentor.stage(ws.player) == "board" and len(board) == 1 and board[0]["mentor"]
      and [p["title"] for p in pane] == [M["hunt"]["title"]], (mentor.stage(ws.player), board, pane))
line(ws, "I take the other contract.", kind="accept_quest", item="the other contract")
check("...a line that asks for another takes nothing", not [q for q in ws.player.quests if not q.get("mentor")], ws.player.quests)
line(ws, "I take the wolf hunt.", kind="accept_quest", item="wolf hunt")
q = next((x for x in ws.player.quests if x.get("mentor")), {})
check("...taken: three wolves in the Greywood, the guild's, F rank, with no day it runs out on", (q.get("creature"), q.get("count"), q.get("place"), q.get("guild"),
      q.get("letter"), q.get("deadline")) == ("wolf", 3, "greywood", True, "F", None), q)
check("...and the board is empty", ws.ensure_board() == [] and not ws.board_data()["postings"], ws.ensure_board())
for text, click in (("hire Maren", ""), ("dismiss Maren", ""), ("", "#boardhire maren")):
    ws.play(click) if click else line(ws, text, kind="look")
    check(f"...{text or click!r}: nobody is hired and nobody sent off", not ws.player.party and ws.mentor_along() == ws.acting, (ws.player.party, ws.mentor_along()))
g.close()

# ---- 2. where its wolves are, and what they are
for place in (HALL, "parth", "south_fields"):
    g, ws = game(f"mentor_test_{place}", place, along="hunt")
    line(ws, "I search for wolves.", kind="search", seek="wolves")
    check(f"2. a search in {place} finds none of them", ws.combat is None or not ws.combat.fight.mentor, ws.combat and ws.combat.fight.enemies())
    g.close()
for level in (1, 4):
    g, ws = game(f"mentor_test_level{level}", WOOD, level=level, along="hunt")
    before = ws.minutes
    line(ws, "I search for wolves.", kind="search", seek="wolves")
    foes = ws.combat.fight.enemies() if ws.combat else []
    check(f"...in the wood it finds three, of the character's own level ({level}), and takes time", [(e.creature, e.level) for e in foes] == [("wolf", level)] * 3
          and ws.minutes > before, ([(e.creature, e.level) for e in foes], before, ws.minutes))
    if level == 1:
        g.close()

# ---- 3. a draught in the fight (the last one's, still under way)
for _ in range(2):
    ws.to_pack(inventory.make_good(POTION))
ws.store.save_player(ws.player)


def low(f):
    f.player.hp = 5
    for e in f.enemies():
        e.always_miss = True


put(ws, low)
f = ws.combat.fight
rnd, blows, held = f.round, len(f.hits), carried(ws)
uc.channel().windowed = True
got = fought(ws, "I drink the healing draught.", kind="item", item="healing draught")
uc.channel().windowed = False
f = ws.combat.fight
heals = [h for h in f.hits if h["outcome"] == "heal"]
check("3. a draught heals and takes no round: no foe acts", f.player.hp > 5 and f.round == rnd and len(f.hits) == blows + 1, (f.player.hp, rnd, f.round, f.hits))
check("...its figure has its working, as a blow's has", len(heals) == 1 and re.fullmatch(r"\(\+\d+ health\)", heals[0]["figure"]) and heals[0]["id"] and heals[0]["extras"], heals)
check("...and in the window it can be opened", any("⟦" in t and "|(+" in t for k, t in got if k == "narrate"), got)
hp = f.player.hp
got = fought(ws, "I drink another healing draught.", kind="item", item="healing draught")
check("...one thing a turn: a second is not drunk, and is not lost", ws.combat.fight.player.hp == hp and any("already used an item" in t for k, t in got if k == "note")
      and carried(ws) == held - 1, (carried(ws), held, got))
fought(ws, "I set my guard.", kind="defend")
check("...what is done after it is a whole turn", ws.combat.fight.round == rnd + 1, (rnd, ws.combat.fight.round))
put(ws, low)
fought(ws, "I drink the healing draught.", kind="item", item="healing draught")
check("...and the next turn allows another", ws.combat.fight.player.hp > 5 and carried(ws) == held - 2, (ws.combat.fight.player.hp, carried(ws), held))
g.close()

# ---- 4. the troll
g, ws = game("mentor_test_troll", WOOD, along="harvest")
c, T = ws.player.character, M["troll_sheet"]
had = (c.xp, c.coins)
line(ws, "I search for more of them.", kind="search", seek="wolves")
f = ws.combat.fight
check("4. the troll is a fight of its own level and health", f.mentor_troll and [(e.level, e.max_hp) for e in f.enemies()] == [(55, 800)], [(e.level, e.max_hp) for e in f.enemies()])
fought(ws, "I set my guard.", kind="defend")
blow = [h for h in ws.combat.fight.hits if h["att"] == "troll" and h["outcome"] == "hit"]
check("...its blow on her is recorded, with a figure", [h["dfn"] for h in blow] == [mentor.NAME] and re.fullmatch(r"\(\d+ damage\)", blow[0]["figure"]), blow)
for _ in range(9):
    if ws.combat is None:
        break
    fought(ws, "I set my guard.", kind="defend")
check("...dead, it brings no experience and no coin", ws.combat is None and ws.player.mentor.get("troll_done") and (c.xp, c.coins) == had, (had, (c.xp, c.coins)))
g.close()

print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
