"""Summarize live R1 runs.json: per run and phase, the reading, the route, refusals, rolls, page and state."""
import json
import sys

PATH = r"C:/Users/tstil/.codex/scratch/meravia-trial62-c1b-78513451/live-r1/runs.json"
runs = json.load(open(PATH, encoding="utf-8"))


def short(value, n=400):
    s = value if isinstance(value, str) else json.dumps(value, ensure_ascii=False)
    return s if len(s) <= n else s[:n] + " ..."


for run in runs:
    print("=" * 100)
    print(f"{run['arm'].upper()}  {run['wording_id']}  survived_reopen={run.get('material_survived_reopen')}  issues={run.get('issues')}")
    for turn in run["turns"]:
        if turn["phase"] == "opening":
            continue
        print(f"--- phase={turn['phase']}  input={short(turn['input'], 160)}  {turn['elapsed_seconds']:.1f}s  calls={[c.get('task') for c in turn['calls']]}")
        for read in turn.get("reads") or []:
            print("  READ:", short(read, 700))
        for route in turn.get("routes") or []:
            print("  ROUTE:", short(route, 300))
        for dec in turn.get("decisions") or []:
            print("  DECISION:", short(dec, 400))
        for roll in turn.get("rolls") or []:
            print("  ROLL:", short(roll, 200))
        page = " | ".join(p.get("text", "") for p in turn.get("page") or [] if p.get("text"))
        print("  PAGE:", short(page, 500))
        after = turn.get("after") or {}
        print("  AFTER: coins", after.get("coins"), "aid", short(after.get("aid"), 200), "need", short(after.get("need") or after.get("conditions"), 200))
