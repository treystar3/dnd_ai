"""R1c: every act_ruling reply in full per arm, the road lines it was told, kept rulings on retries, timings, and a comparison
of the native arm with R1b's native arm. usage: r1c_rulings.py live-r1c live-r1b"""
import json
import statistics
import sys

new = json.load(open(sys.argv[1] + "/runs.json", encoding="utf-8"))
old = json.load(open(sys.argv[2] + "/runs.json", encoding="utf-8"))
report = json.load(open(sys.argv[1] + "/report.json", encoding="utf-8"))


def answer(call):
    a = call.get("response")
    if isinstance(a, str):
        try:
            return json.loads(a)
        except ValueError:
            return {}
    return a or {}


def prompt(call):
    return "\n".join(m.get("content", "") for m in call.get("messages", []) if isinstance(m, dict))


def page(t):
    return " | ".join(p.get("text", "") for p in t.get("page") or [] if p.get("text"))


print("## report keys:", sorted(report))
for k in ("default_check", "complete", "control_regressed", "measurement_issues", "not_run"):
    print(k, "=", json.dumps(report.get(k), ensure_ascii=False)[:300])
for k in report:
    if "tim" in k or "ratio" in k or "median" in k:
        print(k, "=", json.dumps(report[k], ensure_ascii=False)[:1500])

print("\n## conditions rulings in full")
first = True
for run in new:
    if run.get("control"):
        continue
    for t in run["turns"]:
        for c in t["calls"]:
            if c.get("task") != "act_ruling":
                continue
            a = answer(c)
            if run["arm"] == "conditions":
                if first:
                    first = False
                    for line in prompt(c).splitlines():
                        if line.startswith(("ROAD NEED HERE", "SELECTED ROAD NEED", "Reachable condition")) or "relief" in line.lower():
                            print("   PROMPT LINE:", line[:600])
                print(f"cond {run['wording_id']} {t['phase']}: {json.dumps(a, ensure_ascii=False)[:700]}")
            else:
                print(f"nati {run['wording_id']} {t['phase']}: sense={a.get('sense')} stakes={json.dumps(a.get('stakes'), ensure_ascii=False)} works={str(a.get('works'))[:160]!r}")

print("\n## decisions on conditions retries and on k1_stretch")
for run in new:
    for t in run["turns"]:
        if (run["arm"] == "conditions" and t["phase"] == "retry") or (run["wording_id"] == "k1_stretch" and t["phase"] == "attempt"):
            ds = [{k: v for k, v in d.items() if k not in ("proposal", "text", "words")} for d in t.get("decisions") or []]
            print(f"{run['arm'][:4]} {run['wording_id']} {t['phase']}: {json.dumps(ds, ensure_ascii=False)[:900]}")
            if run["wording_id"] == "k1_stretch":
                print("   PAGE:", page(t)[:1200])
                print("   receipt:", json.dumps(t.get("receipt"), ensure_ascii=False)[:500])

print("\n## timings: attempt and retry turns, seconds, and calls per turn")
rows = {}
for run in new:
    if run.get("control"):
        continue
    for t in run["turns"]:
        if t["phase"] in ("attempt", "retry"):
            degree = [r.get("degree") for r in t.get("rolls") or []][:1]
            settled = bool((t["after"].get("aid") or {}).get("helped")) and not (t["before"].get("aid") or {}).get("helped")
            rows[(run["wording_id"], t["phase"], run["arm"])] = (t["elapsed_seconds"], degree[0] if degree else None, settled,
                                                                  [c.get("task") for c in t["calls"] if c.get("task")])
pairs = sorted({k[:2] for k in rows})
same, all_c, all_n = [], [], []
for w, ph in pairs:
    n, c = rows.get((w, ph, "native")), rows.get((w, ph, "conditions"))
    if not n or not c:
        print(f"{w:18} {ph:7} only one arm: native={bool(n)} conditions={bool(c)}")
        continue
    all_n.append(n[0]); all_c.append(c[0])
    tag = "same degree" if n[1] == c[1] else "differs"
    if n[1] == c[1] and not c[2]:
        same.append((n[0], c[0]))
    print(f"{w:18} {ph:7} native {n[0]:5.1f}s {n[1]:15} calls {len(n[3]):2} | conditions {c[0]:5.1f}s {c[1]:15} calls {len(c[3]):2} settled={c[2]} | {tag}")
    extra = sorted(set(c[3]) | set(n[3]))
    diff = {x: c[3].count(x) - n[3].count(x) for x in extra if c[3].count(x) != n[3].count(x)}
    if diff:
        print("      call difference (conditions minus native):", diff)
print("median all pairs: native", statistics.median(all_n), "conditions", statistics.median(all_c), "ratio", round(statistics.median(all_c) / statistics.median(all_n), 3))
if same:
    mn, mc = statistics.median(x[0] for x in same), statistics.median(x[1] for x in same)
    print(f"same degree and not settled: {len(same)} pairs, native median {mn}, conditions median {mc}, ratio {mc / mn:.3f}")

print("\n## the native arm against R1b's native arm, per turn: same reply texts?")
index = {(r["wording_id"], t["phase"], i): t for r in old if r["arm"] == "native" for i, t in enumerate(r["turns"])}
same_n = diff_n = 0
for r in new:
    if r["arm"] != "native":
        continue
    for i, t in enumerate(r["turns"]):
        o = index.get((r["wording_id"], t["phase"], i))
        if o is None:
            print("no R1b turn for", r["wording_id"], t["phase"]); continue
        a = [(c.get("task"), json.dumps(answer(c), sort_keys=True)) for c in t["calls"] if c.get("task")]
        b = [(c.get("task"), json.dumps(answer(c), sort_keys=True)) for c in o["calls"] if c.get("task")]
        if a == b and page(t) == page(o):
            same_n += 1
        else:
            diff_n += 1
            where = next((x[0] for x, y in zip(a, b) if x != y), "length or page")
            print(f"   differs: {r['wording_id']} {t['phase']} first at {where} (calls {len(a)} vs {len(b)})")
print("native turns identical to R1b:", same_n, "different:", diff_n)
