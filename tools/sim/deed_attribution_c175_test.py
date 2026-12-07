"""(c175) The approach report attributes speech and execution to the accepted deed that owns the operations."""
import sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from engine import operation
from tools import approaches


def op(key, kind, index):
    return operation.Operation(key, kind, 12, index, 17, state="committed", actor="dara")


def deed(occurrence, intent, fate, ops, reason=""):
    return {"actor": "dara", "submission": 12, "occurrence": occurrence, "kind": intent["kind"],
            "intent": intent, "fate": fate, "operations": [o.id for o in ops], "reason": reason}


visit = op("to_wharf", "action:go", 0)
handover = op("give_writ", "action:handin", 1)
speak = op("to_dyer", "action:talk", 2)
woman = {"kind": "talk", "target": "miller", "speech": "Did the bell ring?"}
man = {"kind": "talk", "target": "dyer", "speech": "Did the bell ring?"}
walk = {"kind": "move", "destination": "docks"}
fates = [deed(1, woman, "not_started", [], "not routed"), deed(2, man, "committed", [visit, handover, speak])]
scene = SimpleNamespace(acting="dara", line_ops=[visit, handover, speak], line_failed=[], present=[], stood=True,
                        player_of=lambda actor: SimpleNamespace(location="wharf"))


def play(text):
    with patch.object(operation, "current", return_value=speak):
        operation.spoke("Did the bell ring?")


scene.play = play
game = SimpleNamespace(scene=scene, store=SimpleNamespace(meta=SimpleNamespace(turn=20), load_world_state=lambda: {}))
ctx = SimpleNamespace(stub=None, counter=approaches.Counter(), asked=[])
line = "I ask the miller and then the dyer if the bell rang."


def report(plan, deeds=None):
    row = {"final": plan, "raw": plan, "handled_by": "interpret"}
    if deeds is not None:
        row["deeds"] = deeds
    spec = {"say": line, "expect": {"kinds": [step["kind"] for step in plan]}}
    with patch.object(approaches, "turn_row", return_value=row), patch.object(approaches, "memory_rows", return_value={}):
        return approaches.play_line(ctx, game, spec, situation="wharf", approach="witness", phase="after", n=1)


bad = []


def check(label, ok):
    print(("ok   " if ok else "FAIL ") + label)
    if not ok:
        bad.append(label)


r = report([woman, man], fates)
check("matching action kinds do not credit the unused first speaker",
      [p["began"] for p in r["plan"]] == [False, True])
check("a recorded final fate has priority over a local best guess",
      [f["fate"] for f in r["fates"]] == ["not done", "stood"] and r["fates"][0]["why"] == "not routed"
      and r.get("attribution") == "recorded")
check("the speech decision belongs to its own action despite preceding travel and hand-in",
      [s["said"] for s in r["said"]["steps"]] == [None, "yes"])
check("the prepared action IDs and their actor and occurrence survive reporting", r.get("deeds") == fates)
check("the reader score stays tied to the logged reading", r["reading_met"])

r = report([walk], fates)
check("a different reading stays available for interpretation grading without falsely attributing a deed to it",
      r["reading_met"] and r["plan"][0]["kind"] == "move" and r["plan"][0].get("began") is None)
check("fates and speech still come from the accepted deeds when the readings do not align",
      [f["kind"] for f in r["fates"]] == ["talk", "talk"] and [s["said"] for s in r["said"]["steps"]] == [None, "yes"])

legacy = report([man])
check("older rows without deed records retain their original operation matching",
      legacy["plan"][0]["began"] and legacy["fates"][0]["fate"] == "stood"
      and legacy["said"]["steps"][0]["said"] == "yes" and legacy.get("attribution") == "legacy_kind_order")

if bad:
    raise SystemExit(1)
print("ALL PASS")
