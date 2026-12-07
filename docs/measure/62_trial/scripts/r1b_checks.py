"""Checks of the re-run's record: people made, narration rejects, audit reasons, native prose on a worked attempt, controls."""
import json
import sys

base = sys.argv[1]
runs = json.load(open(base + "/runs.json", encoding="utf-8"))
report = json.load(open(base + "/report.json", encoding="utf-8"))


def answer(call):
    a = call.get("response")
    if isinstance(a, str):
        try:
            return json.loads(a)
        except ValueError:
            return {}
    return a or {}


def page(t, n=900):
    s = " | ".join(p.get("text", "") for p in t.get("page") or [] if p.get("text")).replace("\n", " ")
    return s if len(s) <= n else s[:n] + " ..."


print("## controls section extras:", json.dumps({k: v for k, v in report["controls"].items() if k != "runs"}, ensure_ascii=False))

print("\n## people in the after-state per run (npc entities beyond the holder), and features")
for run in runs:
    first, last = run["turns"][0], run["turns"][-1]
    b = {tuple(e[:2]) for e in first["before"].get("entities") or []}
    a = {tuple(e[:2]) for e in last["after"].get("entities") or []}
    new = sorted(a - b)
    print(f"{run['arm'][:4]} {run['wording_id']:18} new entities: {new}")

print("\n## gateway attempts with an error, per turn")
for run in runs:
    for t in run["turns"]:
        for g in t.get("gateway_attempts") or []:
            if g.get("error"):
                print(f"{run['arm'][:4]} {run['wording_id']:18} {t['phase']:7} {g.get('task')} attempt {g.get('attempt')}: {str(g.get('error'))[:200]} | raw: {str(g.get('raw'))[:160]!r}")

print("\n## audit mismatches: the reason")
for run in runs:
    for t in run["turns"]:
        for c in t["calls"]:
            if c.get("task") == "audit_compare" and not answer(c).get("matches"):
                print(f"{run['arm'][:4]} {run['wording_id']:18} {t['phase']:7} {answer(c).get('reason')}")

print("\n## native turns whose ruled attempt succeeded: the ruling's works, the page, then the look page")
for run in runs:
    if run["arm"] != "native" or run.get("control"):
        continue
    for i, t in enumerate(run["turns"]):
        degrees = [r.get("degree") for r in t.get("rolls") or []]
        if t["phase"] in ("attempt", "retry") and any("success" in (d or "") for d in degrees):
            works = [answer(c).get("works") for c in t["calls"] if c.get("task") == "act_ruling"]
            aid = (t["after"].get("aid") or {})
            print(f"\n{run['wording_id']} {t['phase']} {degrees} helped={aid.get('helped')} coins={t['after'].get('coins')}")
            print("  WORKS:", works)
            print("  PAGE:", page(t))
    look = [t for t in run["turns"] if t["phase"] == "look"]
    if look and any("success" in (r.get("degree") or "") for t in run["turns"] for r in t.get("rolls") or []):
        print("  LOOK:", page(look[0], 700))

print("\n## conditions turns that settled: the page and the look page")
for run in runs:
    if run["arm"] != "conditions" or run.get("control"):
        continue
    for t in run["turns"]:
        if (t["after"].get("aid") or {}).get("helped") and not (t["before"].get("aid") or {}).get("helped"):
            print(f"\n{run['wording_id']} {t['phase']} rolls={[(r.get('die'), r.get('degree')) for r in t.get('rolls') or []][:1]} x{len(t.get('rolls') or [])}")
            print("  PAGE:", page(t, 1100))
            look = [x for x in run["turns"] if x["phase"] == "look"]
            if look:
                print("  LOOK:", page(look[0], 600))

print("\n## controls: final plan and page")
for run in runs:
    if not run.get("control"):
        continue
    for t in run["turns"]:
        if t["phase"] == "attempt":
            print(f"\n{run['arm'][:4]} {run['wording_id']} final_plan={json.dumps(t.get('final_plan'), ensure_ascii=False)[:400]}")
            print("  audit:", json.dumps(t.get("audit"), ensure_ascii=False)[:300])
            print("  PAGE:", page(t, 500))
