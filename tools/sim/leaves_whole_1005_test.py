"""(f1005) A clause the reader gave both an improvised step and a handling step (one summary, word for word) is judged whole by the
ruling, unless a handling step is of a kind that does not give way (engine/actions.py gives_way) or is aimed at a person; and a one-clause line whose reading failed is played as an
improvised step, never answered with a question. Under the key (lasting.enabled()); with it off each is as it was. Each check is named by
the fault it catches.
Run: python tools/sim/leaves_whole_1005_test.py"""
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
from engine import act, actions, actor, intent_audit as ia, inventory, lasting, refusals
from llm.contracts import ActionIntent as A, EncounterStep
from npc.models import NPC
from ui import console

PLACE = "trading_square"
bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


def key(on: bool):
    return mock.patch.dict(lasting.L, {"enabled": on})


g = simlib.campaign("leaves_whole_1005", seed=5, location=PLACE)
ws, store = g.scene, g.store
baker = NPC(id="baker1", name="Hanne Bray", people="human", role="shepherd", location=PLACE, traits=[], trust=50)
store.save_npc(baker)
ws.enter(PLACE)
config.TURN_LOG_PATH = str(simlib.saves_path("leaves_whole_1005", "turns.jsonl"))
ws.player.character.inventory = [inventory.make_good("rope", 1)]
ws.player.character.coins = 5000
store.save_player(ws.player)
other = simlib.copy_for_guest(ws.player_of(ws.acting), "rowan")
store.save_player(other, "rowan")
second = g.session.scene(g.catalog, store.load_player("rowan"), out=console.channel())
second.enter(PLACE)

CALLS, RULED = [], []
real = simlib.below()


def chat(**k):
    title = k["format"].get("title")
    CALLS.append(title)
    if title == "AuditVerdict" and DOWN[0]:
        raise RuntimeError("the compare cannot be asked")
    return real.chat(**k)


DOWN = [False]
simlib.stand_in(chat=chat, embed=None)
stub.a_AuditMeaning = lambda u, k: {"meaning": "They want to do what they said."}
stub.a_AuditVerdict = lambda u, k: {"matches": True, "reason": "it matches"}
stub.a_Clarify = lambda u, k: {"line": "What do you reach for?", "speaker": "narrator"}
stub.act_ruling = {"sense": "yes", "why": "anyone can", "works": "It is done."}
real_act = act.act
act.act = lambda ws_, who, words, text: RULED.append((who, words)) or real_act(ws_, who, words, text)


def line(scene, text, plan, down=False):
    """The line typed by the scene's own character, every reading of it `plan`: the plan that ran and what answered it."""
    stub.plan, DOWN[0] = plan, down
    scene.present = [n for n in scene.present if n.id != baker.id] + [baker]
    scene.partner, scene.pending_clarify = None, None
    for kept in (CALLS, RULED, SHOWN):
        kept.clear()
    n_ref = len(refusals.SESSION)
    with actor.bind(scene.actor), store.character_rows(scene.acting):
        scene.turn(text)
    rows = [json.loads(r) for r in open(config.TURN_LOG_PATH, encoding="utf-8")]
    row = next((r for r in reversed(rows) if r.get("text") == text and r.get("handled_by") == "interpret"), {})
    got = {"final": [s["kind"] for s in row.get("final") or []], "ruled": list(dict.fromkeys(RULED)), "asked": CALLS.count("ActRuling"),
           "question": scene.pending_clarify, "clarify": CALLS.count("Clarify"), "status": row.get("audit"), "reason": row.get("reason") or "",
           "back": [r["kind"] for r in refusals.SESSION[n_ref:] if r["kind"].startswith("audit_")], "steps": row.get("final"),
           "shown": [t for _, t in SHOWN], "coins": scene.player.character.coins}
    scene.pending_clarify = None
    return got


def act_of(got, who, words):
    """One improvised step, ruled once for the one who typed it, with no question."""
    return got["final"] == ["other"] and got["ruled"] == [(who, words)] and got["asked"] == 1 and not got["question"] and not got["clarify"]


def back(got):
    """Asked back as before: a question kept, nothing ruled."""
    return bool(got["question"]) and got["clarify"] == 1 and not got["ruled"]


DRIFT = "clear the driftwood out of the way to the well"
CLEAR = [{"kind": "other", "summary": DRIFT}, {"kind": "move", "destination": "parth", "summary": DRIFT}]
DOUGH = "move the covered dough over by the oven"
MOVED = [{"kind": "pick_up", "item": "covered dough", "summary": DOUGH}, {"kind": "other", "summary": DOUGH}]
LAMP = "tuck the lantern out of sight behind the stalls"
TUCK = [{"kind": "other", "summary": LAMP}, {"kind": "pick_up", "item": "lantern", "summary": LAMP},
        {"kind": "other", "item": "lantern", "summary": LAMP + "."}, {"kind": "drop", "item": "lantern", "summary": LAMP}]
TITHE = [{"kind": "give", "item": "2 silver", "summary": "put 2 silver in the tithe box"},
         {"kind": "other", "summary": "put 2 silver in the tithe box"}]
WINK = [{"kind": "other", "summary": "wink at the baker and wish her well"},
        {"kind": "talk", "target": "baker1", "speech": "Fair morning to you.", "summary": "wink at the baker and wish her well"}]
WALK = [{"kind": "drop", "item": "rope", "summary": "drop my rope here"}, {"kind": "move", "destination": "parth", "summary": "walk on to Parth"}]

# ---- the clause judged whole
with key(True):
    got = line(ws, "I clear the driftwood out of the way to the well.", CLEAR)
    check("the improvised reading of a clause is deleted for a walk: the act is ruled, and nobody walks", act_of(got, ws.acting, DRIFT)
          and ws.player.location == PLACE, got)
    got = line(second, "I move the covered dough over by the oven.", MOVED)
    check("...for a pick-up read first, the line another character's", act_of(got, "rowan", DOUGH), got)
    got = line(ws, "I tuck the lantern out of sight behind the stalls.", TUCK)
    check("...and four steps for one clause are one act", act_of(got, ws.acting, LAMP), got)
    got = line(ws, "I put 2 silver in the tithe box.", TITHE)
    check("a native step that hands coin over loses to an improvised one (it must not)", "give" in got["final"] and "other" not in got["final"]
          and not got["ruled"], got)
    got = line(ws, "I wink at the baker and wish her well.", WINK)
    check("a talk aimed at a person loses to an improvised step (it must not)", got["final"] == ["talk"] and not got["ruled"], got)
check("a kind nobody examined gives way", {a.kind for a in actions.ACTIONS if getattr(a, "gives_way", False)}
      == {"move", "look", "pick_up", "drop", "talk"} and actions.Action("new", "a new kind").gives_way is False)
kinds = lambda plan: [s.kind for s in ia.fix(plan)]
BOTH = [A(kind="drop", item="rope", summary="drop my rope here"), A(kind="move", destination="parth", summary="walk on to Parth"),
        A(kind="other", summary="drop my rope here")]
with key(True):
    check("steps of different clauses are folded (they must not be)", kinds([A(**s) for s in WALK]) == ["drop", "move"])
    check("...and an act keeps its clause's place in the line", kinds(BOTH) == ["other", "move"], kinds(BOTH))
    check("a purchase loses to an improvised step (it must not)",
          kinds([A(kind="other", summary="pay for a room"), A(kind="buy", ware="room", summary="Pay for a room.")]) == ["buy"])
    check("steps with no summary are taken for one clause", kinds([A(kind="other"), A(kind="look")]) == ["other", "look"])
    NEAR = [EncounterStep(kind="other", approach="close_in", summary="creep nearer the deer"), A(kind="look", summary="creep nearer the deer")]
    check("an approach to a quarry, which no ruling answers, is taken for an improvised act", kinds(NEAR) == ["look"], kinds(NEAR))
    for kind in ("accept_quest", "forage", "ability", "hand_over", "release", "harvest", "craft", "retrieve", "wait", "use"):
        got = kinds([A(kind="other", summary="see to it"), A(kind=kind, summary="see to it")])
        check(f"an improvised step deletes a {kind} (it must keep it)", got == [kind], got)
    check("a failed approach is handed to the ruling (it must not be)", not ia.for_the_ruling([NEAR[0]], [NEAR[0]])
          and not ia.for_the_ruling([NEAR[0].model_dump(exclude_defaults=True)], [NEAR[0]]) and ia.for_the_ruling([NEAR[1]], [NEAR[1]]))
    ROPE = [{"kind": "other", "summary": "tie a rope across the alley"}, {"kind": "other", "mark": "a rope across the alley"}]
    got = line(second, "I tie a rope across the alley at ankle height.", ROPE)
    check("a second act of a mark alone is ruled again", act_of(got, "rowan", "tie a rope across the alley"), got)
    check("two acts with no summary leave none", kinds([A(kind="other", mark="a"), A(kind="other", mark="b")]) == ["other"])
with key(False):
    check("key off: the improvised step is the one that goes", [kinds([A(**s) for s in p]) for p in (CLEAR, MOVED, TUCK, TITHE, WINK, WALK)]
          == [["move"], ["pick_up"], ["pick_up", "drop"], ["give"], ["talk"], ["drop", "move"]])

# ---- the reading that failed
DOG = [{"kind": "talk", "target": "stray dog", "speech": "Come here, Biscuit.", "summary": "adopt the stray dog"}]
FIRE = [{"kind": "ability", "ability": "speak with stones", "summary": "ask the stones what they saw"}]
DOG_LINE, FIRE_LINE = "I adopt the stray dog and call it Biscuit.", "I ask the stones what they saw."
with key(True):
    got = line(ws, DOG_LINE, DOG)
    check("a failed one-clause reading is asked back: it is played as the player's own line", act_of(got, ws.acting, DOG_LINE)
          and "What do you reach for?" not in got["shown"] and not got["back"], got)
    check("...the turn's log says it was handed to the ruling, and why", got["status"] == "failed" and got["reason"].startswith(getattr(ia, "HANDED", "?"))
          and "stray dog" in got["reason"], (got["status"], got["reason"]))
    got = line(second, "I ask the old goat which way the rain went.", [{**DOG[0], "target": "goat", "summary": "ask the goat"}])
    check("...the same in another character's line", act_of(got, "rowan", "I ask the old goat which way the rain went."), got)
    got = line(second, FIRE_LINE, FIRE)
    check("a failed power is handed to the ruling (it must be asked back)", back(got), got)
    got = line(ws, "I haul the scarecrow off its pole.", [{**DOG[0], "target": "scarecrow", "summary": "haul the scarecrow down", "force": True}])
    check("force is lost on the hand-over", act_of(got, ws.acting, "I haul the scarecrow off its pole.") and got["steps"][0].get("force") is True, got)
    got = line(ws, "I call the crow down to my wrist.", [{**DOG[0], "target": "crow", "summary": "call the crow"}, {"kind": "look", "summary": "Call the crow."}])
    check("...and for two steps of one clause", act_of(got, ws.acting, "I call the crow down to my wrist."), got)
    coins = ws.player.character.coins
    got = line(ws, "I give the shepherd 2 silver.", [{"kind": "give", "target": "baker1", "item": "2 silver", "summary": "give the shepherd 2 silver"}], down=True)
    check("a valid plan that could not be checked is discarded for a ruling (it must be asked back)", back(got) and got["back"] == ["audit_unsure"]
          and got["coins"] == coins, got)
    got = line(second, "I attack the frost on the pump.", [{"kind": "look", "summary": "chip the frost off the pump"}], down=True)
    check("...the same for a look, in another character's line", back(got) and got["back"] == ["audit_unsure"], got)
    got = line(ws, "I spin a coin on the pump.", [{"kind": "other", "summary": "spin a coin on the pump"}], down=True)
    check("an act that could not be checked is asked back (its ruling is its check)", act_of(got, ws.acting, "spin a coin on the pump"), got)
    for who, kind, fields in ((ws, "give", {"item": "rope"}), (second, "sell", {"item": "rope"}), (ws, "work", {}), (second, "attack", {}),
                              (ws, "accept_quest", {"item": "wolves"}), (ws, "unlock", {"item": "gate"})):
        # accept_quest names no one: a second step of its clause fails the reading
        steps = [{"kind": kind, "summary": "deal with the tinker", **fields, **({} if kind == "accept_quest" else {"target": "tinker"})}]
        steps += [{**DOG[0], "target": "tinker", "summary": "deal with the tinker"}] if kind == "accept_quest" else []
        got = line(who, f"I settle things with the tinker by {kind.replace('_', ' ')}.", steps)
        check(f"a failed {kind} is handed to the ruling (it must be asked back)", back(got), got)
    got = line(ws, "I whistle for the hound, then count the stalls.", [{**DOG[0], "target": "hound"}, {"kind": "look", "summary": "count the stalls"}])
    check("a failed reading of two clauses is handed to the ruling (it must be asked back)", back(got), got)
    got = line(ws, "I buy a pie from the pieman.", [{"kind": "buy", "ware": "pie", "target": "pieman", "summary": "buy a pie"}])
    check("a failed purchase is handed to the ruling (it must be asked back)", back(got), got)
    got = line(ws, "I lift the ring from the jeweller.", [{"kind": "steal", "item": "ring", "target": "jeweller", "summary": "lift the ring"}])
    check("a failed theft is handed to the ruling (it must be asked back)", back(got), got)
with key(False):
    got = line(ws, DOG_LINE, DOG)
    check("key off: the failed reading is asked back", back(got) and got["back"] == ["audit_failed"], got)
    got = line(ws, "I attack the frost on the pump.", [{"kind": "look", "summary": "chip the frost off the pump"}], down=True)
    check("key off: ...and the line that could not be checked", back(got) and got["back"] == ["audit_unsure"], got)

check("the key ships off", lasting.enabled() is False)
g.close()
print(f"\n{len(bad)} failed" if bad else "\nall ok", file=sys.__stdout__)
sys.exit(1 if bad else 0)
