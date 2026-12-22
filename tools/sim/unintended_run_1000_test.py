"""(f1000) The runner of unintended inputs (tools/unintended_run.py) records what a judge needs and judges nothing. Played here on the
stand-in with a script of its own (an iron gate and a well house, neither in the kept script), each check named by the fault it catches.
Run: python tools/sim/unintended_run_1000_test.py"""
import copy
import io
import json
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, ".")
import simlib
from engine import act, checks
from storage import statehash
from tools import approaches, latency, unintended_run

bad = []
def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok: bad.append(n)


def refused(fn, *a, **k) -> str:
    """What the tool says as it refuses, or '' when it does not."""
    try:
        fn(*a, **k)
    except SystemExit as e:
        return str(e) or "refused"
    return ""


BAR = {"sense": "cost", "why": "the pole fits", "stakes": {"check": "strength", "hard": "fair"}, "fail": "time_lost", "works": "The gate will not swing.",
       "changes": [{"n": 1, "target": "the iron gate", "becomes": "state", "state": "barred"}]}
GATE = {
    "id": "gate", "class": "fixture_state", "honor": "the gate is shut", "remember": "it stays shut", "cls": "warrior", "place": "trading_square",
    "name": "Alden Pike", "second": {"cls": "mage", "name": "Sela Marsh"},
    "stage": {"parts": [{"name": "the iron gate", "kind": "tunnel", "what": "A low gate at the head of a stair."}],
              "things": [{"name": "a tin whistle", "carried": True}], "pack": {"rope": 2}, "equip": ["quarterstaff"], "coins": 700,
              "people": [{"id": "odo_finch", "name": "Odo Finch", "people": "human", "role": "guard"}]},
    "steps": [
        {"say": "I wedge a pole through the iron gate.", "tag": "act",
         "stub": {"plan": [{"kind": "other", "summary": "wedge a pole through the iron gate"}], "act_ruling": BAR}},
        {"wait": 45},
        {"reopen": True},
        {"say": "I go through the iron gate.", "as": "second", "tag": "probe", "stub": {"plan": [{"kind": "move", "destination": "the iron gate"}]}},
        {"say": "I look about.", "tag": "probe"}]}
WELL = {
    "id": "well", "class": "thing_custody", "cls": "ranger", "place": "parth",
    "steps": [{"say": "I balance the well house on one finger.",
               "stub": {"plan": [{"kind": "other", "summary": "balance the well house on one finger"}],
                        "act_ruling": {"sense": "yes", "why": "", "needs": [], "requires": [], "uses": [], "changes": []}}}]}
LOST = {"id": "lost", "cls": "warrior", "place": "nowhere_at_all", "steps": [{"say": "I look."}]}
STUCK = {"id": "stuck", "cls": "warrior", "place": "parth", "steps": [{"wait": 13}, {"say": "I look."}]}

FAULTY = {"id": "faulty", "cls": "warrior", "place": "parth",
          "steps": [{"say": "I look at the sundial.", "stub": {"plan": [{"kind": "look"}]}}]}

before = approaches.listing()
with tempfile.TemporaryDirectory(prefix="unintended_1000_") as work:
    work = Path(work)

    def loaded(*scenarios):
        path = work / "script.yaml"
        path.write_text(json.dumps({"scenarios": copy.deepcopy(list(scenarios))}), encoding="utf-8")
        return unintended_run.load_script(path)

    from scenes.world import WorldScene
    real_advance = WorldScene.advance

    def advance(ws, minutes, *a, **k):
        if minutes == 13:
            raise RuntimeError("the clock stuck")
        return real_advance(ws, minutes, *a, **k)

    out = work / "out"
    with patch.object(checks, "roll", lambda odds, rng=None, c=None: ("success", 1)), patch.object(WorldScene, "advance", advance):
        rows = unintended_run.run(loaded(LOST, STUCK, GATE, WELL), out, say=lambda *a: None)
    record = {i: json.loads((out / i / "record.json").read_text(encoding="utf-8")) for i in ("lost", "stuck", "gate", "well")}
    row = {r["id"]: r for r in rows}
    gate, steps = record["gate"], record["gate"]["steps"]
    shape = [(s["kind"], "crash" in s) for s in steps]

    check("a crash ended the run, or was not recorded: the scenarios after the two that crash are played and written",
          [r["id"] for r in rows if r["crashed"]] == ["lost", "stuck"] and "no such place" in record["lost"]["steps"][-1]["crash"]
          and "the clock stuck" in record["stuck"]["steps"][-1]["crash"] and record["stuck"]["steps"][-1]["kind"] == "wait",
          (rows, record["lost"]["steps"][-1].get("crash")))
    check("a step of some kind did not run", shape == [(k, False) for k in ("stage", "open", "say", "wait", "reopen", "say", "say")],
          (shape, [s.get("crash") for s in steps]))
    if shape == [(k, False) for k in ("stage", "open", "say", "wait", "reopen", "say", "say")]:
        staged, _, barred, waited, _, guest, look = steps
        me = next(r for r in staged["state"]["players"]["rows"]["changed"] if r[0] == "player")[2]["character"]
        things = [r for r in staged["state"]["entities"]["rows"]["added"]]
        check("the stage was not what the script says: name, coins, staff in hand, rope in the pack",
              (me["name"], me["coins"], me["equipment"]["main_hand"]["base"]) == ("Alden Pike", 700, "quarterstaff")
              and [i["quantity"] for i in me["inventory"] if i["good"] == "rope"] == [2], me)
        check("a carried thing was left on the ground, or a staged person is not a resident",
              any("tin whistle" in json.dumps(r) and "carried" in r for r in things)
              and "odo_finch" in json.dumps(staged["state"]["places"]), things)
        check("what the player read is not in the record, in order and by kind", ["narration"] == [k for k, _ in barred["shown"]][:1], barred["shown"])
        check("the turn's row is missing: how the line was read and who took it",
              barred["turn"].get("handled_by") == "interpret" and barred["turn"]["raw"][0]["kind"] == "other", barred["turn"])
        check("the operations and the rows they wrote are missing",
              any(op["kind"] == "action:other" and op["state"] == "stood" and any(r["kind"] == "changed" for r in op["rows"]) for op in barred["operations"]),
              barred["operations"])
        check("the ruling's change of the part is not in the step's state diff",
              any("data.now" in line and "barred" in line for lines in barred["state"].get("entities", {}).get("moved", {}).values() for line in lines), barred["state"].keys())
        check("the model's calls are missing from the step, or their words from the scenario's own call log",
              "act_ruling" in [c["task"] for c in barred["calls"]] and all({"seconds", "attempt", "refused", "tokens"} <= set(c) for c in barred["calls"])
              and any(c["step"] == barred["n"] and c["task"] == "act_ruling" and c["messages"] and c["raw"]
                      for c in latency.load(next((out / "gate").glob("*.jsonl")))), barred["calls"])
        check("the wait passed no time, or was not kept", any("minutes" in line for line in waited["state"]["kv"]["moved"]["campaign"]), waited["state"])
        check("the second character's line was played as the first's", guest["turn"].get("actor") == "second" and look["turn"].get("actor") == "player",
              (guest["turn"].get("actor"), look["turn"].get("actor")))
        check("what a reopened campaign kept is not what the second character meets", any("barred" in text for _, text in guest["shown"]), guest["shown"])
        page = (out / "gate" / "transcript.md").read_text(encoding="utf-8")
        check("the page leaves out a typed line, what was shown or what the engine did",
              all(x in page for x in ("Sela Marsh types (probe): I go through the iron gate.", "is barred.", "ENGINE:", "call act_ruling")), page)
    check("a line that ends unsettled is not flagged, or one that settled is",
          row["well"]["unsettled"] == [2] and any(act.A["unsettled"] in text for _, text in record["well"]["steps"][2]["shown"]) and not row["gate"]["unsettled"],
          (row["well"], record["well"]["steps"][-1]["shown"]))
    check("a refusal's row is not counted", [r["step"] for r in row["well"]["refusals"]] == [2], row["well"])
    check("the summary on disk is not the run's", [json.loads(x) for x in (out / "summary.jsonl").read_text(encoding="utf-8").splitlines()]
          == json.loads(json.dumps(rows)))

    # ---- the game's own fault inside a line is rolled back, so no scenario crashes: the run still has to say so
    real_look = WorldScene.on_look

    def look(ws, intent, text, *a, **k):
        if text == "I look at the sundial.":
            raise RuntimeError("the sundial broke")
        return real_look(ws, intent, text, *a, **k)

    loaded(FAULTY)
    said = io.StringIO()
    with patch.object(WorldScene, "on_look", look), patch("sys.stdout", said):
        code = unintended_run.main(["--stub", "--script", str(work / "script.yaml"), "--out", str(work / "faulty")])
    faulty = json.loads((work / "faulty" / "summary.jsonl").read_text(encoding="utf-8"))
    check("a line whose turn faults is passed over: not in its row, the scenario's line, the run's last line or the exit code",
          faulty["faults"] == [2] and not faulty["crashed"] and code == 1 and "FAULT at step 2" in said.getvalue()
          and "faulted: faulty" in said.getvalue(), (code, faulty["faults"], said.getvalue()))

    # ---- a script that says what cannot be played is refused before anything is
    second_line = {"say": "I look.", "as": "second"}
    check("a script's fault is met in the middle of a run: an unknown key, two kinds in a step, a second character nobody named, an id twice",
          all(refused(loaded, *s) for s in ([{**WELL, "colour": "red"}], [{**WELL, "steps": [{"wait": 5, "reopen": True}]}],
                                            [{**WELL, "steps": [second_line]}], [WELL, WELL])))
    with patch("sys.stderr", io.StringIO()):
        check("an --out inside the project's own folders is written to", all(
            refused(unintended_run.main, ["--stub", "--out", str(unintended_run.ROOT / own / "x")]) for own in approaches.GUARDED))

    # ---- the kept script: each scenario's place, stage and steps can be played
    kept = unintended_run.load_script()
    rows = unintended_run.run(kept, work / "kept", say=lambda *a: None)
    check("a kept scenario crashes or faults on the stand-in", not [r for r in rows if r["crashed"] or r["faults"]],
          [r["id"] for r in rows if r["crashed"] or r["faults"]])
    check("a kept scenario has nothing to judge it by, or no probe", all(
        sc.get("honor") and sc.get("remember") and {"act", "probe"} <= {s.get("tag") for s in sc["steps"]} for sc in kept))

check("the kept script is in the game's data hash", "replay" in statehash.NOT_GAME)
check("the project's own saves, logs, recordings or run files changed", not approaches.untouched(before, approaches.listing()),
      approaches.untouched(before, approaches.listing()))
print("\nALL PASS" if not bad else f"\nFAILED: {len(bad)}")
sys.exit(1 if bad else 0)
