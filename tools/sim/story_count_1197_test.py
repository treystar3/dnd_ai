"""(f1197, f1219) The story check in play (engine/story_count.py): what an input showed the player is handed to the reader with what the
engine recorded of that input, on a background thread, once the input has ended; the finds go to a file beside the turn log. It only
counts: the save, the ledger, the calls and the page are as they were without it, the next input stops a reading still under way, and a
fault in it never touches the turn. The reader here is a stand-in: how well the real one reads is tools/story_check_score.py's matter.
Run: python tools/sim/story_count_1197_test.py"""
import json
import sys
import threading
import types

sys.path.insert(0, ".")
import simlib

stub = simlib.Stub("warrior", 5)
simlib.install(stub)
stub.a_AuditVerdict = lambda u, k: {"matches": True, "reason": "it matches"}
SHOWN = simlib.quiet_console()
import config
from engine import actor, combat, crashlog, ledger, leveling, story_count, turnlog
from llm import backend
from llm.errors import Cancelled, Failure
from npc.models import NPC
from scenes.combat_scene import CombatScene

bad = []


def check(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name + ("" if ok else f"  {detail}"))
    if not ok:
        bad.append(name)


READ = []                                                                # what the reader was handed: (text, record, speaker, its lane)


def took(text, rec, speaker, stopped=None):
    READ.append((text, rec, speaker, backend.current_lane()))
    return [{"verdict": "unbacked", "kind": "item", "who": speaker, "thing": "a wool blanket", "words": text}] if "blanket" in text else []


reading = types.SimpleNamespace(here=lambda: True, read=took)
no_model = story_count.reader().here()
story_count.reader = lambda: reading
check("with a stand-in for the model there is nobody to read", no_model is False, no_model)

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


def rows(path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()] if path.exists() else []


def counted():
    """The rows of the story check's own file, the reading under way let finish."""
    if ws.session.story_reading:
        ws.session.story_reading["thread"].join(20)
    return rows(turnlog.path().with_name(story_count.LOG))


def played(line, plan, text):
    """The input's row in the turn log, and what the check counted of it, with this passage told in it."""
    ws.present, ws.residents = [herb], [herb]
    stub.plan = plan
    tell(text)
    CALLS.clear()
    READ.clear()
    had = len(counted())
    ws.play(line)
    got = counted()[had:]
    return rows(turnlog.path())[-1], (got[0] if got else None)


def recorded(line, plan, text):
    played(line, plan, text)
    return READ[0][1] if READ else {}


BUY = [{"kind": "buy", "ware": "healing draught", "target": herb.id}]
LOOK = [{"kind": "look"}]

# ---- the record an input leaves
rec = recorded("I buy a healing draught.", BUY, "Tam Reed slides a healing draught across the counter to you.")
check("a buy: what was paid, what came, what the pack holds, where it was", any(r["kind"] == "paid" and r["amount"] > 0 for r in rec["rows"])
      and {"flow": "in", "what": "healing draught", "count": 1} in rec["moves"] and any("healing draught" in p for p in rec["pack"])
      and rec["scene"][0].startswith("Place: ") and rec["player_line"] == "I buy a healing draught.", rec)
rec = recorded("I drop my golden crown.", [{"kind": "drop", "item": "golden crown"}, *LOOK], "You set the golden crown down on the cobbles.")
check("a refused drop: the step, named by what it was after", any(r["kind"] in ("refused", "failed", "not_done") and "golden crown" in r.get("what", "") for r in rec["rows"])
      and not rec["moves"], rec)
rec = recorded("I look around.", LOOK, "The rain comes on.")
check("a look: nothing moved", not rec["moves"] and not any(r["kind"] in ("paid", "received") for r in rec["rows"]) and rec["fight"] is None, rec)

# ---- the row it writes, and the row it leaves alone
row, got = played("I look around.", LOOK, "Tam Reed looks up and hands you a wool blanket.")
check("a find is logged with who, the kind and the thing, beside the turn log", got and got["finds"][0]["thing"] == "a wool blanket" and got["read"] == got["shown"] >= 1
      and got["turn"] == ws.store.meta.turn and "seconds" in got, got)
check("...and the turn's own row has nothing of it, nor is a word of the passage changed", "story_check" not in row
      and any("hands you a wool blanket" in s["text"] for s in row["shown"]), row)
check("...read off the turn's own lane", READ and {r[3] for r in READ} == {"background"}, READ)

# ---- a person's reply: the speaker is who the reader is told of
shown = {"kind": "speech", "text": '(Tam Reed pushes a clay cup across to you.)\nTam Reed: "Drink up."'}
check("a person's reply is read with who spoke it", story_count.words_of(shown) == ('(Tam Reed pushes a clay cup across to you.)\n"Drink up."', "Tam Reed"),
      story_count.words_of(shown))
check("...a companion's, written with no marks, too", story_count.words_of({"kind": "speech", "text": "Tam Reed: Drink up."}) == ('"Drink up."', "Tam Reed"))
check("...and the narrator is nobody", story_count.words_of({"kind": "narration", "text": "Note: the rain comes on."}) == ("Note: the rain comes on.", ""))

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
rec = story_count.record(ws, ws.acting, story_count.opened(ws, ws.acting))
check("a foe on its feet is recorded so", [f["state"] for f in rec["fight"]["foes"]] == ["standing"] and not rec["fight"]["over"], rec["fight"])
wolf(1)
for _ in range(8):
    if ws.combat is None:
        break
    tell(DEAD)
    READ.clear()
    ws.play("I strike at the wolf.")
counted()
check("the blow that ends the fight: the reader is handed the passage and the dead", ws.combat is None and READ and any("thud" in r[0] for r in READ)
      and [f["state"] for f in READ[0][1]["fight"]["foes"]] == ["dead"], READ)
turnlog.begin()
wolf(1)
over = ws.combat.fight
over.get("e1").hp = 0
story_count.fight_ended(over)
ws.combat = None
rec = story_count.record(ws, ws.acting, {**story_count.opened(ws, ws.acting), "fight": actor.registers().open_turn["story_fight"]})
check("a fight that ended in the input is recorded with its dead", rec["fight"]["over"] and [f["state"] for f in rec["fight"]["foes"]] == ["dead"], rec["fight"])
turnlog.end()
ws.store.save_combat(None)
later = story_count.opened(ws, ws.acting)
ws.store.meta.minutes += 30
rec = story_count.record(ws, ws.acting, later)
check("the dead of an earlier fight are in the record of the place", rec["fight"] is None and any("dead" in s for s in rec["scene"]), rec)

# ---- what goes out of the pack with no transfer written is known by the pack
had = story_count.opened(ws, ws.acting)
rec = story_count._moves(ws, ws.acting, had["pack"] + type(had["pack"])({"apple": 2}), had["pack"])
check("a thing gone from the pack without a transfer has gone", {"flow": "out", "what": "apple", "count": 2} in rec, rec)

# ---- it only counts: the same inputs from the same start, with it and without it
real = story_count.position


def three_inputs(name):
    global ws
    ws = simlib.campaign(name, seed=7, location="parth", minutes=600).scene
    ws.player.character.coins = 5000
    ws.store.save_npc(herb)
    ws.store.save_player(ws.player)
    ws.enter("parth")
    out = []
    for line, plan, text in (("I look around.", LOOK, "Tam Reed presses a wool blanket into your arms."), ("I buy a healing draught.", BUY, "Tam Reed sets three healing draughts in front of you."),
                             ("I look around.", LOOK, "The rain comes on.")):
        r, got = played(line, plan, text)
        c = ws.player.character
        out.append((len(CALLS), [(s["kind"], s["text"]) for s in r["shown"]], [(i.name, i.quantity) for i in c.inventory], c.coins, ws.minutes,
                    [{k: v for k, v in x.items() if k not in ("op", "item", "lots", "quantities")} for x in ledger.last()]))
        found.append(got)
    return out


found = []
with_it = three_inputs("story_count_1197_with")
story_count.position = lambda ws, phase: None
without = three_inputs("story_count_1197_without")
story_count.position = real
check("the save, the ledger, the calls and the page are the same with it and without it", with_it == without,
      [(a, b) for a, b in zip(with_it, without) if a != b])
check("...while it read all three and found the blanket", all(found[:3]) and found[0]["finds"] and not any(found[3:]), found)

# ---- the next input stops a reading still under way, and closing the campaign does
started, go = threading.Event(), threading.Event()


def slow(text, rec, speaker, stopped=None):
    started.set()
    go.wait(20)
    if stopped():
        raise Cancelled("stopped")
    return []


reading.read = slow
for how, act in (("the next input", lambda: ws.play("#time")), ("closing the campaign", lambda: ws.session.close())):
    n = len(rows(turnlog.path().with_name(story_count.LOG)))
    started.clear(), go.clear()
    stub.plan = LOOK
    tell("The rain comes on.")
    ws.play("I look around.")
    check(f"the input is over while its passage is still being read ({how})", started.wait(20) and ws.stood is True and ws.session.story_reading is not None)
    job = ws.session.story_reading
    threading.Timer(0.2, go.set).start()
    act()
    job["thread"].join(20)
    got = rows(turnlog.path().with_name(story_count.LOG))[n:]
    check(f"...{how} stops it, and it is counted as not read", job["stop"].is_set() and got and got[0]["read"] < got[0]["shown"], got)
reading.read = took

# ---- what goes wrong with it stays with it
ws = simlib.campaign("story_count_1197_faults", seed=9, location="parth", minutes=600).scene
ws.enter("parth")
faults = len(crashlog.SESSION)
real, story_count.record = story_count.record, lambda *a: 1 / 0
r, got = played("I look around.", LOOK, "The rain comes on.")
story_count.record = real
check("a fault in it is written down and the turn stands", ws.stood is True and got is None and r["shown"]
      and any(e.get("where") == "story_count" for e in crashlog.SESSION[faults:]), (ws.stood, r))


def gone(*a, **k):
    raise Failure("unreachable", "gone")


reading.read, faults = gone, len(crashlog.SESSION)
r, got = played("I look around.", LOOK, "The rain comes on.")
check("a model that cannot be reached leaves the passage unread, and is no fault of the game's", got and got["read"] == 0 and len(crashlog.SESSION) == faults, (got, crashlog.SESSION[faults:]))
reading.read = took
reading.here = lambda: False
r, got = played("I look around.", LOOK, "Tam Reed hands you a wool blanket.")
check("with no model to ask nothing is read", got is None and not READ, got)
reading.here = lambda: True
config.TURN_LOG = False
turnlog.begin()
story_count.position(ws, "before")
check("with the turn log off it does nothing", "story_before" not in actor.registers().open_turn, "")
turnlog.end()

# ---- a run's report counts them
sys.path.insert(0, "tools")
import turn_counts
table = turn_counts.told_as_done([{"shown": 2, "read": 2, "finds": [{"kind": "coin", "verdict": "unbacked"}, {"kind": "coin", "verdict": "contradicts"}]},
                                  {"shown": 2, "read": 1, "finds": []}])
check("the report counts what was read and what was not, the turns with a find, and each kind both ways",
      table[0].startswith("3 of 4 passages and replies read in 2 turns; 1 turns") and "| coin | 1 | 1 |" in table and "| step | 0 | 0 |" in table, table)
check("...and says so when a run was never read, not nought", turn_counts.told_as_done([]) == ["No turn here was read by the story check."])

print(f"\n{len(bad)} failed" if bad else "\nall passed")
sys.exit(1 if bad else 0)
