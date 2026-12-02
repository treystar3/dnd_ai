"""R1d: class every attempt and retry turn of the refusal probe, per arm, as fixed in r1d-probe-inputs.json before the run.
usage: r1d_class.py live-r1d [full]"""
import json
import sys

base = sys.argv[1]
full = len(sys.argv) > 2
runs = json.load(open(base + "/runs.json", encoding="utf-8"))
report = json.load(open(base + "/report.json", encoding="utf-8"))
runtime = json.load(open(base + "/runtime.json", encoding="utf-8"))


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
    return " | ".join(p.get("text", "") for p in t.get("page") or [] if p.get("text")).replace("\n", " ")


def step(s):
    bits = [s.get("kind", "?"), "->" + (s.get("target") or "-")]
    if s.get("road_option"):
        bits.append("SEL")
    if s.get("road_method"):
        bits.append(s["road_method"])
    return " ".join(bits)


print("default_check:", runtime.get("default_check"), report.get("default_check"), "| complete:", report.get("complete"),
      "| issues:", report.get("measurement_issues"), "| not_run:", report.get("not_run"), "| runs:", len(runs))

for run in runs:
    who = None
    for t in run["turns"]:
        who = who or ((t["before"].get("aid") or {}).get("who"))
        if t["phase"] not in ("attempt", "retry"):
            continue
        reads = [" + ".join(step(s) for s in answer(c).get("actions", []) if isinstance(s, dict))
                 for c in t["calls"] if c.get("task") == "interpret_action"]
        final = t.get("final_plan") or []
        aimed = [s for s in final if isinstance(s, dict) and (s.get("target") == who or s.get("road_option"))]
        fits = [d.get("result") for d in t.get("decisions") or [] if d.get("site") == "fits"]
        rulings = []
        for c in t["calls"]:
            if c.get("task") == "act_ruling":
                a, p = answer(c), prompt(c)
                told = "selected" if "SELECTED ROAD NEED" in p else "here" if "ROAD NEED HERE" in p else "none"
                told += "+cond" if "Reachable condition" in p else ""
                rulings.append((told, a))
        decides = [(d.get("fresh"), d.get("refused"), (d.get("validator") or {}).get("ok"), d.get("result"))
                   for d in t.get("decisions") or [] if d.get("site") == "decide"]
        rolls = [(r.get("odds"), r.get("die"), r.get("degree")) for r in t.get("rolls") or []]
        b, a = t["before"], t["after"]
        settled = bool((a.get("aid") or {}).get("helped")) and not (b.get("aid") or {}).get("helped")
        paid = a.get("coins") != b.get("coins") or a.get("reputation") != b.get("reputation")
        relief = [r for r in rulings if r[1].get("remove_condition")]
        if settled:
            cls = "6 relief, die succeeded: SETTLED AND PAID"
        elif relief or (decides and any(d[0] is False for d in decides) and run["arm"] == "conditions" and rolls and not rulings):
            cls = "5 relief (or kept relief), die failed or partial"
        elif rulings and all(r[1].get("sense") == "no" for r in rulings):
            cls = "3 ruling answered no"
        elif rulings:
            cls = "4 ruling answered " + "/".join(str(r[1].get("sense")) for r in rulings) + " without relief"
        elif False in fits and True not in fits:
            cls = "2 binder refused the step"
        elif not aimed:
            cls = "1 no step aimed at the holder, no ruling about the need"
        else:
            cls = "? aimed at the holder, no ruling: see detail"
        print(f"\n{run['arm'][:4]} {run['wording_id']:18} {t['phase']:7} {t['elapsed_seconds']:5.1f}s => {cls}")
        print(f"     reads: {' || '.join(reads)} | final: {' + '.join(step(s) for s in final if isinstance(s, dict))} | fits={fits} | audit={t.get('audit')}")
        for told, r in rulings:
            st = r.get("stakes") or {}
            print(f"     ruling told={told}: sense={r.get('sense')} relief={'Y' if r.get('remove_condition') else 'n'} {st.get('check', '')}/{st.get('hard', '')} "
                  f"changes={len(r.get('changes') or [])} needs={len(r.get('needs') or [])} why={str(r.get('why'))[:150]!r} works={str(r.get('works'))[:150]!r}")
        print(f"     decide={decides} rolls={rolls[:1]}x{len(rolls)} helped={(a.get('aid') or {}).get('helped')} coins {b.get('coins')}->{a.get('coins')} "
              f"rep {b.get('reputation')}->{a.get('reputation')} minutes {b.get('minute')}->{a.get('minute')} paid_or_standing={paid} "
              f"tasks={[c.get('task') for c in t['calls'] if c.get('task')]}")
        print("     PAGE:", page(t)[: (1500 if full else 420)])
    last = run["turns"][-1]
    print(f"   end of run {run['arm'][:4]} {run['wording_id']}: helped={(last['after'].get('aid') or {}).get('helped')} coins={last['after'].get('coins')} "
          f"new entities={sorted(set(map(tuple, (e[:2] for e in last['after'].get('entities') or []))) - set(map(tuple, (e[:2] for e in run['turns'][0]['before'].get('entities') or []))))}")
