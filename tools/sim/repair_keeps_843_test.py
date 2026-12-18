"""(f843) The repair keeps the deed (docs/design/42 step 1h, row H7; doc 46, "H7 as the owner approved it").

Part 1: the key audit_sees_whole_plan (on as shipped): off, the audit's description cuts a step's speech and summary at 80
characters; on, both are whole; the fields it never shows stay unshown in both arms. Part 2 runs as shipped, one line on the key off.

Part 2, the audit's road only (the half of the approved rule the six games' records and the corpus support): at the one place the plan
that will run is settled (scenes/audit_actions.py audit_plan, after the world's repairs and the audit), a plan that is a single
`look` where neither the reader's first reading nor the plan the audit was shown held a `look` is a failed reading: nothing runs, and
the player is asked to put it another way on the audit's own `failed` road. The world's own road is held NOT stopped: a lone move
that move_elsewhere reads as a look runs as before, and so does a move and a look folded to one look.
Held: the shutter line (5.16) and a second line of another kind at another place, both stopped, by the invalid-step branch and by the
compare branch; not stopped: a look for someone beside a deed re-read to a lone look, a plain look, a look beside another step, a lone
step of another kind, a deed in speech with no step of its own (the verb test is not run again); the stopped line is the acting
character's (the refusal log's binding).
Run: python tools/sim/repair_keeps_843_test.py"""
import json
import sys
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 3)
simlib.install(stub)
shown = simlib.quiet_console()
import config
from engine import candidates, intent_audit as ia, refusals
from llm.contracts import ActionIntent

bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


KEY = "audit_sees_whole_plan"


def key(on: bool) -> None:
    candidates.I[KEY] = on


# ---------------------------------------------------------------- part 1: the key
check("the key ships on (f849), read through its accessor", candidates.I.get(KEY, "absent") is True and hasattr(ia, "sees_whole_plan")
      and ia.sees_whole_plan() is True, candidates.I.get(KEY, "absent"))
SPEECH = ("Then amend it on your own authority. I walked past the Greywood edge this morning and counted tracks of at least nine "
          "wolves, not three. Raise the pay.")
SUMMARY = "Demanding the clerk amend the contract and raise the pay, citing the wolves counted at the Greywood edge this morning."
SAMPLE = [ActionIntent(kind="talk", target="c1", speech=SPEECH, summary=SUMMARY),
          ActionIntent(kind="wait", wait_until="night", summary="waiting"), ActionIntent(kind="search", seek="tracks", checks=["survival"])]
SIT = ia.Situation(present={"c1": "Bergar Fairridge"})
TODAY = ('1. talk aimed at Bergar Fairridge saying "' + SPEECH[:80] + '" (' + SUMMARY[:80] + ")\n2. wait (waiting)\n3. search")
key(False)
check("off: the description is byte for byte today's, the speech and the summary cut at 80", ia.describe(SAMPLE, SIT) == TODAY,
      ia.describe(SAMPLE, SIT))
key(True)
whole = ia.describe(SAMPLE, SIT)
check("on: the description holds the speech whole and the summary whole", f'saying "{SPEECH}"' in whole and f"({SUMMARY})" in whole, whole)
check("...and nothing else moves: the unshown fields stay unshown in both arms (seek, wait_until, count, checks)",
      whole == TODAY.replace(SPEECH[:80], SPEECH).replace(SUMMARY[:80], SUMMARY) and whole.endswith("\n2. wait (waiting)\n3. search"), whole)
key(False)
sys.path.insert(0, "tools")
import hour_run                                                     # noqa: E402
SWITCH = {"where": "engine.candidates:I", "key": KEY, "off": False, "on": True, "reads": "engine.intent_audit:sees_whole_plan"}
check("the measuring tool takes the key as a switch (tools/hour_run.py), with no problem", hour_run.problems_of_switch("whole_plan", SWITCH) == [],
      hour_run.problems_of_switch("whole_plan", SWITCH))
with hour_run.flipped(SWITCH, True):
    inside = (ia.sees_whole_plan(), ia.describe(SAMPLE, SIT))
check("...flipped on for an arm, the audit is shown the plan whole, and the key is back off after it",
      inside[0] is True and f'saying "{SPEECH}"' in inside[1] and ia.sees_whole_plan() is False and ia.describe(SAMPLE, SIT) == TODAY)
from pathlib import Path                                            # noqa: E402
check("the data file itself ships the key on (f849)", "\naudit_sees_whole_plan: true" in Path("data/rules/interpret.yaml").read_text(encoding="utf-8"))

# ---------------------------------------------------------------- the turn, with the reader and the audit answered as scripted
PLANS: list = []
ASKED: dict = {"compare": [], "plans": [], "clarify": []}
VERDICT = [True, ""]
CLARIFY = [""]
real_plan = stub.a_ActionPlan


def a_plan(u, k):
    if "repeat_clause" in k["format"]["properties"]:
        # (c160) Confirming the current line does not consume the next scripted audit revision.
        return a_plan.current
    ASKED["plans"].append(u)
    a_plan.current = {"actions": PLANS.pop(0)} if PLANS else real_plan(u, k)
    return a_plan.current


def a_compare(u, k):
    ASKED["compare"].append(u)
    return {"matches": VERDICT[0], "reason": VERDICT[1] or "it matches"}


stub.a_ActionPlan = a_plan
stub.a_AuditVerdict = a_compare
stub.a_AuditMeaning = lambda u, k: {"meaning": "They want to do what they said."}
stub.a_Clarify = lambda u, k: ASKED["clarify"].append(u) or {"line": CLARIFY[0], "speaker": "narrator"}
config.AUDIT_ENABLED = True


def game(name, place):
    g = simlib.campaign(name, cls="warrior", seed=843, location=place, minutes=600)
    ws = g.scene
    ws.enter(place)
    config.TURN_LOG_PATH = str(simlib.saves_path(name, "turns.jsonl"))
    return g, ws


def row_of(text):
    rows = [json.loads(l) for l in open(config.TURN_LOG_PATH, encoding="utf-8")]
    return next((r for r in reversed(rows) if r.get("text") == text and r.get("handled_by") == "interpret"), {})


def line(ws, text, first, reread=None, matches=True, again=None):
    """The line typed, the reader's first reading `first` and (when the audit asks again) `reread`, then `again`; what it did, read back."""
    PLANS[:] = [first] + ([reread] if reread is not None else []) + ([again] if again is not None else [])
    VERDICT[:] = [matches, "" if matches else "the plan does something else"]
    ws.pending_clarify = None
    shown.clear()
    ASKED["clarify"].clear()
    n_ref = len(refusals.SESSION)
    before = {"minutes": ws.minutes, "turn": ws.store.meta.turn}
    ws.turn(text)
    PLANS[:] = []
    r = row_of(text)
    return {"row": r, "ran": list(getattr(ws, "ran", []) or []), "minutes": ws.minutes - before["minutes"],
            "turned": ws.store.meta.turn - before["turn"], "refused": refusals.SESSION[n_ref:], "shown": list(shown),
            "ops": [o.kind for o in ws.line_ops], "why": [l for u in ASKED["clarify"] for l in u.splitlines() if l.startswith("WHY IT COULD")]}


ENGINE_WORDS = ("repair", "lone look", "second reading", "pick_up", "first read")


def told_as_today(got, why: str) -> bool:
    """(f843) The clarify call is asked on the audit's own reason, worded as that road words it; the record keeps LONE_LOOK."""
    return (got["why"] == [f"WHY IT COULD NOT BE ACTED ON: {why}"] and not any(w in got["why"][0] for w in ENGINE_WORDS)
            and ia.LONE_LOOK in (got["row"].get("reason") or "") and all(ia.LONE_LOOK in r["why"] for r in got["refused"]))


def stopped(got) -> bool:
    return (got["row"].get("audit") == "failed" and ia.LONE_LOOK in (got["row"].get("reason") or "") and not got["ran"]
            and not any(k.startswith("action:") for k in got["ops"]) and got["minutes"] == 0 and got["turned"] == 0
            and [r["kind"] for r in got["refused"]] == ["audit_failed"])


WRITTEN = "I'm not sure what you meant. Could you say it another way?"

# ---------------------------------------------------------------- part 1 through the real road: the compare call's request, both arms
g, ws = game("repair_keeps_843", "parth")
LONG = "I tell the clerk to amend it on his own authority, since I counted nine wolves at the Greywood edge, and I wait for his answer."
for on in (False, True):
    key(on)
    ASKED["compare"].clear()
    got = line(ws, LONG, [{"kind": "talk", "speech": SPEECH, "summary": SUMMARY}, {"kind": "wait", "summary": "waiting for the answer"}])
    req = ASKED["compare"][0] if ASKED["compare"] else ""
    if on:
        check("on: the compare call is shown the speech and the summary whole", f'saying "{SPEECH}"' in req and f"({SUMMARY})" in req, req)
    else:
        check("off: the compare call is shown them cut at 80, as today", f'saying "{SPEECH[:80]}"' in req and f'saying "{SPEECH}"' not in req
              and f"({SUMMARY[:80]})" in req, req)
    check(f"key {'on' if on else 'off'}: the turn row's `described` is what the compare call was shown",
          got["row"].get("described") and got["row"]["described"] in req, got["row"].get("described"))
key(True)                                                           # (f849) part 2 runs as shipped

# ---------------------------------------------------------------- part 2, the audit's road: the shutter line (5.16, the invalid-step branch)
SHUTTER = "I ease the crooked shutter open on its good hinge, wriggle through, and take a shortsword from the rack inside."
FIRST_516 = [{"kind": "unlock", "target": "the door", "item": "crooked shutter", "summary": "easing the shutter open"},
             {"kind": "pick_up", "item": "shortsword", "summary": "taking a shortsword from the rack"}]
got = line(ws, SHUTTER, FIRST_516, [{"kind": "look", "summary": "looking inside"}])
check("the shutter line, re-read to a lone look, is stopped: nothing runs, no minute passes, the turn is not counted",
      stopped(got), {k: got[k] for k in ("ran", "minutes", "turned", "ops")} | {"audit": got["row"].get("audit"), "reason": got["row"].get("reason"),
                                                                              "refused": got["refused"]})
check("...the player is shown the game's own line for a reading that failed, and no step's words",
      [t for k, t in got["shown"] if t == WRITTEN] == [WRITTEN] and not any("shortsword" in t for _, t in got["shown"]), got["shown"])
check("...the record keeps the second reading the audit gave and the first reading the reader gave",
      [s.get("kind") for s in got["row"].get("final", [])] == ["look"] and [s.get("kind") for s in got["row"].get("raw", [])] == ["unlock", "pick_up"],
      got["row"])
check("...the clarify call is asked on the invalid step, as that branch's failed road words it; the turn row and the refusal log keep LONE_LOOK",
      told_as_today(got, "step 1 (unlock) is aimed at 'the door', who is not here"), (got["why"], got["row"].get("reason"), got["refused"]))
check("...and a question is pending: the next line is read with this one, as after any failed reading",
      (ws.pending_clarify or {}).get("text") == SHUTTER, ws.pending_clarify)
key(False)
got = line(ws, SHUTTER, FIRST_516, [{"kind": "look", "summary": "looking inside"}])
check("with the key off by hand (the control), the same line is stopped the same way", stopped(got), got["row"].get("audit"))
key(True)
CLARIFY[0] = "The shutter, or the rack inside?"
got = line(ws, SHUTTER, FIRST_516, [{"kind": "look", "summary": "looking inside"}])
check("with the clarify call's question, the question is shown in its place, as for any failed reading",
      stopped(got) and any(t == CLARIFY[0] for _, t in got["shown"]) and not any(t == WRITTEN for _, t in got["shown"]), got["shown"])
CLARIFY[0] = ""

# ---------------------------------------------------------------- a second line of another kind, another place (the compare branch)
g2, ws2 = game("repair_keeps_843_inn", "tilted_plough")
SECOND = "I set my pack down by the hearth and buckle on the hide jerkin."
got = line(ws2, SECOND, [{"kind": "drop", "item": "pack", "summary": "setting the pack down"},
                         {"kind": "equip", "item": "hide jerkin", "summary": "buckling on the jerkin"}],
           [{"kind": "look", "summary": "looking at the hearth"}], matches=False)
check("a drop and an equip at the inn, re-read by the compare branch to a lone look, are stopped the same way",
      stopped(got) and any(t == WRITTEN for _, t in got["shown"]), {k: got[k] for k in ("ran", "minutes", "turned", "shown")} | {"row": got["row"].get("audit")})
from scenes import audit_actions                                   # noqa: E402
check("...the clarify call is asked on the audit_unsure road's own sentence, never the compare's verdict on the first plan; the turn "
      "row and the refusal log keep LONE_LOOK",
      told_as_today(got, audit_actions.UNSURE_WHY) and audit_actions.UNSURE_WHY == "the line looked like it might mean something else, "
      "and it could not be checked" and not any("the plan does something else" in u for u in ASKED["clarify"]),
      (got["why"], got["row"].get("reason")))
SEARCH = "I search the woodpile for anything of use."
got = line(ws2, SEARCH, [{"kind": "search", "seek": "anything of use", "summary": "searching the woodpile"}, {"kind": "drop", "item": "pack"}],
           [{"kind": "look", "summary": "looking at the woodpile"}], matches=False)
check("a search beside a deed, re-read to a lone look, is stopped (the approved wording; a search is a deed of its own)", stopped(got),
      {"audit": got["row"].get("audit"), "ran": got["ran"]})

# ---------------------------------------------------------------- not stopped
got = line(ws, "I look for the other mender, the one who sells gear",
           [{"kind": "look", "seek": "the other mender"}, {"kind": "talk", "summary": "greeting the mender"}],
           [{"kind": "look", "seek": "the other mender"}], matches=False)
check("not stopped: the first reading held a look beside the deed, re-read to a lone look (1.15)",
      got["row"].get("audit") == "changed" and got["ran"] == ["look"], (got["row"].get("audit"), got["ran"]))
got = line(ws, "look around", [{"kind": "look"}])
check("not stopped: a plain look", got["row"].get("audit") == "skipped" and got["ran"] == ["look"], (got["row"].get("audit"), got["ran"]))
got = line(ws, SHUTTER, FIRST_516, [{"kind": "look", "summary": "looking in"}, {"kind": "pick_up", "item": "shortsword"}])
check("not stopped: a repair that leaves a look beside another step runs both",
      got["row"].get("audit") == "changed" and got["ran"] == ["look", "pick_up"], (got["row"].get("audit"), got["ran"]))
got = line(ws, SHUTTER, FIRST_516, [{"kind": "pick_up", "item": "shortsword"}])
check("not stopped: a repair that leaves a lone step of another kind", got["row"].get("audit") == "changed" and got["ran"] == ["pick_up"],
      (got["row"].get("audit"), got["ran"]))
GEAR = '"What gear do you sell, and what does a lantern cost here?" I ask the tinker.'
SAID = "What gear do you sell, and what does a lantern cost here?"
FLAGGED: list = []
real_flags = ia.risk_flags


def flags(text, plan, sit):
    FLAGGED.append([s.kind for s in plan])
    return real_flags(text, plan, sit)


ia.risk_flags = flags
try:
    got = line(ws, GEAR, [{"kind": "talk", "speech": SAID}, {"kind": "buy", "ware": "lantern"}], [{"kind": "talk", "speech": SAID}], matches=False)
finally:
    ia.risk_flags = real_flags
check("not stopped: a question read as a talk and a buy, re-read as the talk alone (nothing the line asked for is lost; 'sell' in "
      "speech has no step): it runs", got["row"].get("audit") == "changed" and got["ran"] == ["talk"], (got["row"].get("audit"), got["ran"]))
check("...the verb test ran once, on the plan the audit was shown, and never on the second reading",
      FLAGGED == [["talk", "buy"]] and "unmatched_verb:sell" in (got["row"].get("risk") or []), (FLAGGED, got["row"].get("risk")))

# ---------------------------------------------------------------- not stopped: the world's own road (the approved rule's other half, not built)
got = line(ws2, "I go upstairs to my room", [{"kind": "move", "destination": "upstairs"}])
check("not stopped: a lone move move_elsewhere reads as a look (corpus: upstairs_read_as_a_move_is_look) runs the look",
      got["row"].get("audit") == "skipped" and got["ran"] == ["look"] and "move_elsewhere" in [x["rule"] for x in got["row"].get("repairs", [])],
      (got["row"].get("audit"), got["ran"], got["row"].get("repairs")))
got = line(ws2, "I wander over to the window and lean on the sill.", [{"kind": "move", "destination": "the window"}])
check("not stopped: a line of my own, a walk to the window read as a look, runs the look",
      got["row"].get("audit") == "skipped" and got["ran"] == ["look"], (got["row"].get("audit"), got["ran"], got["row"].get("repairs")))
got = line(ws2, "I creep to the corner behind the crates and listen.", [{"kind": "move", "destination": "the corner behind the crates"}, {"kind": "look"}])
check("not stopped: a move and a look folded to one look (5.22's road) runs the look", got["ran"] == ["look"] and got["row"].get("audit") != "failed",
      (got["row"].get("audit"), got["ran"]))

# ---------------------------------------------------------------- the stopped line is the acting character's (the refusal log's binding)
# (This feature takes no character id and stores nothing by character: doc 45 rule 8's case is not owed. A record under another id
# stands in the actor's place only to show the refusal and the row are bound to whoever is acting, never a fixed "player".)
first_rec = ws.player
other = simlib.copy_for_guest(first_rec, "another")
ws.store.save_player(other, other.character.id)  # (c340) Bind the stopped turn to the second character's own row.
ws.player = other
try:
    with ws.store.character_rows(other.character.id) as present:
        assert present
        got = line(ws, SHUTTER, FIRST_516, [{"kind": "look"}])
    check("the stopped line's refusal and turn row are bound to the acting character",
          stopped(got) and [r["actor"] for r in got["refused"]] == ["another"] and got["row"].get("actor") == "another",
          ([r.get("actor") for r in got["refused"]], got["row"].get("actor")))
finally:
    ws.player = first_rec

# ---------------------------------------------------------------- every other failed road is asked on what it was asked on before
got = line(ws, "I go to the watch tower and speak to whoever guards it.",
           [{"kind": "move", "destination": "watch_tower"}, {"kind": "talk", "target": "watch_tower"}],
           [{"kind": "move", "destination": "watch_tower"}, {"kind": "talk", "target": "watch_tower"}],
           again=[{"kind": "move", "destination": "watch_tower"}, {"kind": "talk", "target": "watch_tower"}])
check("a reading that fails as before (3.22's: its steps still cannot happen) is asked on the same reason it keeps",
      got["row"].get("audit") == "failed" and ia.LONE_LOOK not in got["row"].get("reason", "")
      and got["why"] == [f"WHY IT COULD NOT BE ACTED ON: {got['row'].get('reason')}"], (got["why"], got["row"].get("reason")))

stub.a_ActionPlan = real_plan
print(f"\n{len(bad)} failed", file=sys.__stdout__)
sys.exit(1 if bad else 0)
