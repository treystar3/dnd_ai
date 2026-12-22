"""(f1005) What a line leaves by the side doors: an improvised step reaches its ruling (engine/act.py), and nothing answers it before or
beside that. Under the key (data/rules/lasting.yaml enabled, lasting.enabled()) an `other` step alone is no reason for the audit's two
calls, a check the reader put on it is not rolled in place of the ruling, and the reader's own note of a mark is not written to the
place. With the key off each is as it was. Each check is named by the fault it catches.
Run: python tools/sim/leaves_doors_1005_test.py"""
import json
import sys
from unittest import mock

sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 5)
simlib.install(stub)
SHOWN = simlib.quiet_console()
import config
config.AUDIT_ENABLED = True
from engine import act, actor, checks, features, intent_audit as ia, lasting, targets
from llm.contracts import ActionIntent
from npc.models import NPC
from ui import console

PLACE = "guild_house"
bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


def key(on: bool):
    return mock.patch.dict(lasting.L, {"enabled": on})


g = simlib.campaign("leaves_doors_1005", seed=5, location=PLACE)
ws, store = g.scene, g.store
clerk = NPC(id="clerk1", name="Odo Marr", people="human", role="guild_clerk", location=PLACE, traits=[], trust=50)
store.save_npc(clerk)
ws.enter(PLACE)
config.TURN_LOG_PATH = str(simlib.saves_path("leaves_doors_1005", "turns.jsonl"))
other = simlib.copy_for_guest(ws.player_of(ws.acting), "rowan")
store.save_player(other, "rowan")
second = g.session.scene(g.catalog, store.load_player("rowan"), out=console.channel())
second.enter(PLACE)

CALLS, RULED, ROLLS = [], [], []
real = simlib.below()


def chat(**k):
    CALLS.append(k["format"].get("title"))
    return real.chat(**k)


simlib.stand_in(chat=chat, embed=None)
stub.a_AuditMeaning = lambda u, k: {"meaning": "They want to do what they said."}
stub.a_AuditVerdict = lambda u, k: {"matches": True, "reason": "it matches"}
real_act, real_roll = act.act, checks.roll
act.act = lambda ws_, who, words, text: RULED.append((who, words)) or real_act(ws_, who, words, text)
checks.roll = lambda *a, **k: ROLLS.append(a) or real_roll(*a, **k)

with ws.operation("test", "stage"):
    board = features.register(ws, PLACE, "the loose floorboard", "tunnel", "A board that lifts.", "known", "authored")
code = next(t.code for t in targets.targets_for(ws, ws.acting).rows if t.ref == board.ref)
YES = {"sense": "yes", "why": "anyone can", "works": "It is done."}
COST = {"sense": "cost", "why": "it can go wrong", "works": "It is done.", "stakes": {"check": "stealth", "hard": "fair"}, "fail": "time_lost",
        "changes": [{"n": 1, "target": code, "becomes": "state", "state": "blocked", "because": "force"}]}
NO = {"sense": "no", "why": "it cannot be", "answer": "It does not give.", "instead": []}


def line(scene, text, plan, ruling=YES):
    """The line typed by the scene's own character, read as `plan`: what answered it and what it left."""
    stub.plan, stub.act_ruling = plan, ruling
    scene.present = [n for n in scene.present if n.id != clerk.id] + [clerk]
    scene.partner, scene.pending_clarify = None, None
    before = list(store.load_place(PLACE).marks)
    for kept in (CALLS, RULED, ROLLS, SHOWN):
        kept.clear()
    with actor.bind(scene.actor), store.character_rows(scene.acting):
        scene.turn(text)
    rows = [json.loads(r) for r in open(config.TURN_LOG_PATH, encoding="utf-8")]
    row = next((r for r in reversed(rows) if r.get("text") == text and r.get("handled_by") == "interpret"), {})
    return {"calls": list(CALLS), "audited": any(t in ("AuditMeaning", "AuditVerdict") for t in CALLS), "ruled": list(dict.fromkeys(RULED)),
            "asked": CALLS.count("ActRuling"), "rolls": len(ROLLS), "risk": row.get("risk"), "ran": list(scene.ran),
            "marks": [m for m in store.load_place(PLACE).marks if m not in before], "ops": [o.kind for o in scene.line_ops], "shown": list(SHOWN)}


def one(summary, **k):
    return {"kind": "other", "summary": summary, **k}


# ---- the audit
with key(True):
    got = line(ws, "I carve my initials into the table.", [one("carve my initials into the table")])
    check("an improvised line is audited: a lone act costs the reading and its ruling, no second look", not got["audited"]
          and got["risk"] == [] and got["asked"] == 1 and got["ruled"] == [(ws.acting, "carve my initials into the table")], got)
    got = line(second, "I wedge the shutter with my boot.", [one("wedge the shutter with my boot")])
    check("...the same for another character's act, ruled as theirs", not got["audited"] and got["ruled"] == [("rowan", "wedge the shutter with my boot")], got)
    got = line(ws, "I hum a tune and look about.", [one("hum a tune"), {"kind": "look", "summary": "look about"}])
    check("a line of two deeds is no longer audited (it must still be)", got["audited"] and got["risk"] == ["multi_intent"], got)
    got = line(ws, "I balance a silver coin on the clerk's ledger.", [one("balance a silver coin on the ledger")])
    check("an act with money words is no longer audited (it must still be)", got["audited"] and got["risk"] == ["money_context"], got)
with key(False):
    got = line(ws, "I carve a small star into the table.", [one("carve a small star into the table")])
    check("key off: a lone act is audited as before", got["audited"] and got["risk"] == ["other_intent"] and got["asked"] == 1, got)

COPIED = [ActionIntent(kind="other", speech="I tie the rope low.", summary="tie the rope low"), ActionIntent(kind="talk", speech="Mind the rope.")]
with key(True):
    told = ia.describe(COPIED, ia.Situation())
    check("the audit is told an improvised step is speech", 'saying "I tie' not in told and "tie the rope low" in told, told)
    check("...and a talk's words are left out (they must not be)", 'saying "Mind the rope."' in told, told)
with key(False):
    told = ia.describe(COPIED, ia.Situation())
    check("key off: both are described as said", told.count("saying") == 2, told)

# ---- a check in place of the ruling
with key(True):
    got = line(ws, "I wedge the loose floorboard down with a chair.", [one("wedge the loose floorboard down with a chair", checks=["stealth"])], COST)
    check("an improvised step with a check never reaches its ruling: the ruling is asked, and one die is thrown", got["asked"] == 1
          and len(got["ruled"]) == 1 and got["rolls"] == 1 and got["ran"] == ["other"], got)
    got = line(second, "I nail the loose floorboard fast.", [one("nail the loose floorboard fast", checks=["performance", "perception"])], COST)
    check("...the same for other checks and another character", got["asked"] == 1 and got["ruled"] == [("rowan", "nail the loose floorboard fast")]
          and got["rolls"] == 1, got)
    got = line(ws, "I bow so grandly that the clerk must believe I am a duke.",
               [one("bow like a duke", target=clerk.id, checks=["deception"], mark="a duke's visit")])
    check("a social check with a person aimed at is no longer a talk (it must still be)", not got["ruled"] and "NPCReply" in got["calls"]
          and got["rolls"] >= 1, got)
    check("...its unruled mark is written all the same", got["marks"] == [], got["marks"])
    got = line(ws, "I search the shelves for dust.", [{"kind": "look", "summary": "study the shelves", "checks": ["perception"]}])
    check("a look's own check is no longer rolled (it must still be)", got["rolls"] == 1 and not got["ruled"], got)
with key(False):
    got = line(ws, "I hide my hat under the loose floorboard.", [one("hide my hat under the loose floorboard", checks=["stealth"])], COST)
    check("key off: the check handles the step and no ruling is asked", got["asked"] == 0 and not got["ruled"] and got["rolls"] == 1, got)
    got = line(ws, "I bow so grandly that the clerk must believe I am a baron.",
               [one("bow like a baron", target=clerk.id, checks=["deception"], mark="a baron's visit")])
    check("key off: a social check makes a talk, and its mark is written", not got["ruled"] and got["marks"] == ["a baron's visit"], got)

# ---- the unruled mark
with key(True):
    got = line(ws, "I scratch an arrow into the door frame.", [one("scratch an arrow into the door frame", mark="an arrow on the door frame")],
               {**YES, "changes": COST["changes"]})
    check("an unruled mark is written on a success", got["asked"] == 1 and got["marks"] == [], got)
    got = line(second, "I push the wall over.", [one("push the wall over", mark="a fallen wall")], NO)
    check("an unruled mark is written on a refusal", got["asked"] == 1 and got["marks"] == [], got)
    real_on = type(ws).on_other
    with mock.patch.object(type(ws), "on_other", lambda self, intent, text: None):
        got = line(ws, "I lay a ring of stones on the hearth.", [one("lay a ring of stones", mark="a ring of stones on the hearth")])
    check("an unruled mark is written when the step ended before any ruling", got["marks"] == [], got)
    got = line(ws, "I look over the door frame.", [{"kind": "look", "summary": "look over the door frame", "mark": "a chalked cross"}])
    check("another kind's mark is no longer written (it must still be)", got["marks"] == ["a chalked cross"], got)
with key(False):
    got = line(ws, "I hide my glove under the loose floorboard.", [one("hide my glove", checks=["stealth"], mark="a glove under the floorboard")])
    check("key off: the mark is written beside a handled check", got["marks"] == ["a glove under the floorboard"], got)

# ---- a refused handling step before it (live: "I wedge driftwood across the way" was read as a pick-up and then the act; the pick-up
#      was refused and the act never started)
REFUSED_FIRST = [{"kind": "pick_up", "item": "rope", "summary": "pick up the rope"}, one("tie the rope across the door")]      # no rope lies here: a counted good stays refused
with key(True):
    got = line(ws, "I pick up the rope and tie it across the door.", REFUSED_FIRST)
    check("an improvised step is never started because a handling step before it was refused",
          got["ruled"] == [(ws.acting, "tie the rope across the door")] and got["asked"] == 1, got)
    got = line(second, "I pick up the rope and tie it across the door.", REFUSED_FIRST)
    check("...the same for another character", got["ruled"] == [("rowan", "tie the rope across the door")], got)
    got = line(ws, "I pick up the rope and greet the clerk.", [REFUSED_FIRST[0], {"kind": "talk", "target": clerk.id, "speech": "Good day.", "summary": "greet the clerk"}])
    check("a step that is not improvised runs after a refusal it rested on (it must still be held back)", "talk" not in got["ran"], got)
with key(False):
    got = line(ws, "I pick up the rope and tie it across the door.", REFUSED_FIRST)
    check("key off: the act after a refused step is held back as before", got["ruled"] == [] and got["asked"] == 0, got)

check("the key ships off", lasting.enabled() is False)
g.close()
print(f"\n{len(bad)} failed" if bad else "\nall ok", file=sys.__stdout__)
sys.exit(1 if bad else 0)
