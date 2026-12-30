"""(f1197) The story check in play (engine/story_count.py): as an input ends, each passage and each person's reply it showed is read
against what the engine recorded of it, and the finds go to the input's row in the turn log. It only counts: no call is made for it, the
save, the ledger and the page are as they were without it, and a fault in it never touches the turn.
The kinds are tried through real inputs, each told truly and told falsely: a buy, a refused drop, coin nobody moved, a fight's round, a
fight ended inside the input, a pane's command.
Run: python tools/sim/story_count_1197_test.py"""
import json
import sys

sys.path.insert(0, ".")
import simlib

stub = simlib.Stub("warrior", 5)
simlib.install(stub)
stub.a_AuditVerdict = lambda u, k: {"matches": True, "reason": "it matches"}
SHOWN = simlib.quiet_console()
import config
from engine import combat, crashlog, ledger, leveling, story_count, turnlog
from npc.models import NPC
from scenes.combat_scene import CombatScene

bad = []


def check(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name + ("" if ok else f"  {detail}"))
    if not ok:
        bad.append(name)


g = simlib.campaign("story_count_1197", seed=5, location="parth", minutes=600)
ws = g.scene
leveling.level_up(ws.player.character, 5)
ws.player.character.coins = 100000
herb = NPC(id="herb1", name="Tam Reed", people="human", role="herbalist", location="parth", traits=[], trust=50)
ws.store.save_npc(herb)
g.store.save_player(ws.player)
ws.enter("parth")
CALLS = []


def tell(text):
    stub.a_Narration = lambda u, k: (CALLS.append(text), {"text": text})[1]


def row():
    return json.loads(turnlog.path().read_text(encoding="utf-8").strip().splitlines()[-1])


def played(line, plan, text):
    """The input's log row, with this passage told in it."""
    ws.present, ws.residents = [herb], [herb]
    stub.plan = plan
    tell(text)
    CALLS.clear()
    ws.play(line)
    return row()


def kinds(r):
    return {(f["verdict"], f["kind"]) for f in (r.get("story_check") or {}).get("finds", [])}


BUY = [{"kind": "buy", "ware": "healing draught", "target": herb.id}]
LOOK = [{"kind": "look"}]
r = played("I buy a healing draught.", BUY, "Tam Reed slides a healing draught across the counter to you.")
check("a buy told truly: read, and nothing found", (r.get("story_check") or {}).get("read", 0) >= 1 and not kinds(r), r.get("story_check"))
r = played("I buy a healing draught.", BUY, "Tam Reed sets three healing draughts in front of you.")
check("a buy told with more than were sold", ("contradicts", "count") in kinds(r), r.get("story_check"))
r = played("I look around.", LOOK, "Tam Reed looks up and hands you a wool blanket.")
find = next(iter((r.get("story_check") or {}).get("finds", [])), {})
check("a thing handed over with nothing recorded is logged: who, the kind and the thing", find.get("verdict") == "unbacked" and find.get("kind") == "item"
      and "Tam Reed" in find.get("who", "") and "blanket" in find.get("thing", ""), find)
check("...and is told to the player just as it was written", any("hands you a wool blanket" in s["text"] for s in r["shown"]), r["shown"])
r = played("I look around.", LOOK, "A tinker you have not met nods to you from the well. He says there is work at the mill.")
check("a new person and a rumour are nothing to flag", (r.get("story_check") or {}).get("read") and not kinds(r), r.get("story_check"))
r = played("I drop my golden crown.", [{"kind": "drop", "item": "golden crown"}, *LOOK], "You set the golden crown down on the cobbles.")
check("a refused drop told as done", ("contradicts", "step") in kinds(r), (r.get("story_check"), r.get("shown")))

r = played("I sell my barley to Tam Reed.", LOOK, "Tam Reed takes the sack of barley and heaves it onto a cart.")
check("(f1210) what the line asked for, told as done with nothing recorded: the count has the line", ("unbacked", "item") in kinds(r), r.get("story_check"))
r = played("I sell my barley to Tam Reed.", LOOK, "Tam Reed eyes the sack of barley and says nothing.")
check("(f1210) ...and is clear when it is not told as done", not kinds(r), r.get("story_check"))

# ---- a person's reply: the speaker is who the find names
said = story_count.finds([{"kind": "speech", "text": '(Tam Reed pushes a clay cup across to you.)\nTam Reed: "Drink up."'}],
                         {"rows": [], "moves": [], "pack": [], "fight": None, "scene": []})
check("a person's reply is read with who spoke it", said and said[0]["who"] == "Tam Reed" and said[0]["kind"] == "item", said)

# ---- a fight: its state as the input leaves it
ws.enter("greywood")
beast = ws.world.bestiary["wolf"]
stub.a_CombatIntent = lambda u, k: {"kind": "attack", "target": "e1"}


def wolf(hp):
    ws.combat = CombatScene.begin(ws, beast, [combat.fighter_from_creature(beast, 2, "normal", "e1", "wolf 1", "near")], "In the trees,")
    ws.combat.fight.get("e1").hp = hp
    ws.store.save_combat(ws.combat.to_json())


DEAD = "The wolf hits the ground with a dull thud and lies still."
stub.a_CombatNarration = stub.a_Narration
wolf(4000)
before = story_count.opened(ws, ws.acting)
rec = story_count.record(ws, ws.acting, before)
check("a foe on its feet is recorded so", [f["state"] for f in rec["fight"]["foes"]] == ["standing"] and not rec["fight"]["over"], rec["fight"])
check("...and a passage that has it dead is found", ("contradicts", "creature") in {(f["verdict"], f["kind"]) for f in
      story_count.finds([{"kind": "narration", "text": DEAD}], rec)}, rec)
wolf(1)
for _ in range(8):
    if ws.combat is None:
        break
    tell(DEAD)
    ws.play("I strike at the wolf.")
r = row()
check("the blow that ends the fight: told dead, recorded dead, and nothing found", ws.combat is None and r["story_check"]["read"] and not kinds(r)
      and any("thud" in s["text"] for s in r["shown"]), (r.get("story_check"), r["shown"]))
turnlog.begin()
wolf(1)
over = ws.combat.fight
over.get("e1").hp = 0
story_count.fight_ended(over)
ws.combat = None
from engine import actor
rec = story_count.record(ws, ws.acting, {**story_count.opened(ws, ws.acting), "fight": actor.registers().open_turn["story_fight"]})
check("a fight that ended in the input is recorded with its dead", rec["fight"]["over"] and [f["state"] for f in rec["fight"]["foes"]] == ["dead"], rec["fight"])
turnlog.end()
ws.store.save_combat(None)
later = story_count.opened(ws, ws.acting)
ws.store.meta.minutes += 30
rec = story_count.record(ws, ws.acting, later)
check("the dead of an earlier fight are nobody's invention", rec["fight"] is None and any("dead" in s for s in rec["scene"])
      and not story_count.finds([{"kind": "narration", "text": "The dead wolf lies where it fell."}], rec), rec)

# ---- what goes out of the pack with no transfer written is known by the pack
had = story_count.opened(ws, ws.acting)
name = next(iter(had["pack"]))
rec = story_count._moves(ws, ws.acting, had["pack"] + type(had["pack"])({"apple": 2}), had["pack"])
check("a thing gone from the pack without a transfer has gone", {"flow": "out", "what": "apple", "count": 2} in rec, rec)

# ---- it only counts: the same inputs from the same start, with it and without it
PLAIN = "Tam Reed presses a wool blanket into your arms."
real = story_count.position


def three_inputs(name):
    global ws
    ws = simlib.campaign(name, seed=7, location="parth", minutes=600).scene
    ws.player.character.coins = 5000
    ws.store.save_npc(herb)
    ws.store.save_player(ws.player)
    ws.enter("parth")
    out = []
    for line, plan, text in (("I look around.", LOOK, PLAIN), ("I buy a healing draught.", BUY, "Tam Reed sets three healing draughts in front of you."),
                             ("I look around.", LOOK, "The rain comes on.")):
        r = played(line, plan, text)
        c = ws.player.character
        out.append((len(CALLS), [(s["kind"], s["text"]) for s in r["shown"]], [(i.name, i.quantity) for i in c.inventory], c.coins, ws.minutes,
                    [{k: v for k, v in x.items() if k not in ("op", "item", "lots", "quantities")} for x in ledger.last()]))
        found.append(kinds(r))
    return out


found = []
with_it = three_inputs("story_count_1197_with")
story_count.position = lambda ws, phase: None
without = three_inputs("story_count_1197_without")
story_count.position = real
check("the save, the ledger, the calls and the page are the same with it and without it", with_it == without,
      [(a, b) for a, b in zip(with_it, without) if a != b])
check("...while it found what was told and not so", found[0] and found[1] and not any(found[2:]), found)

faults = len(crashlog.SESSION)
real, story_count.record = story_count.record, lambda *a: 1 / 0
r = played("I look around.", LOOK, PLAIN)
story_count.record = real
check("a fault in it is written down and the turn stands", ws.stood is True and "story_check" not in r and r["shown"]
      and any(e.get("where") == "story_count" for e in crashlog.SESSION[faults:]), (ws.stood, r))
config.TURN_LOG = False
turnlog.begin()
story_count.position(ws, "before")
check("with the turn log off it does nothing", "story_before" not in actor.registers().open_turn, "")
turnlog.end()

# ---- a run's report counts them
sys.path.insert(0, "tools")
import turn_counts
rows = [{"text": "a"}, {"story_check": {"read": 2, "finds": [{"kind": "coin", "verdict": "unbacked"}, {"kind": "coin", "verdict": "contradicts"}]}},
        {"story_check": {"read": 1, "finds": []}}]
table = turn_counts.told_as_done(rows)
check("the report counts what was read, the turns with a find, and each kind both ways", table[0].startswith("3 passages and replies read in 2 turns; 1 turns")
      and "| coin | 1 | 1 |" in table and "| step | 0 | 0 |" in table, table)
check("...and says so when a run was never read, not nought", turn_counts.told_as_done([{"text": "a"}]) == ["No turn here was read by the story check."])

print(f"\n{len(bad)} failed" if bad else "\nall passed")
sys.exit(1 if bad else 0)
