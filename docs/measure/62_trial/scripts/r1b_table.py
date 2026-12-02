"""One line per live attempt or retry: the readings, the audit, what the ruling was told and answered, the die, the state."""
import json
import sys

runs = json.load(open(sys.argv[1], encoding="utf-8"))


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


def step(s):
    bits = [s.get("kind", "?"), "->" + (s.get("target") or "-")]
    if s.get("road_option"):
        bits.append("SEL")
    if s.get("road_method"):
        bits.append(s["road_method"])
    return " ".join(bits)


for run in runs:
    for t in run["turns"]:
        if t["phase"] not in ("attempt", "retry"):
            continue
        reads, audits, rulings = [], [], []
        for c in t["calls"]:
            a = answer(c)
            if c.get("task") == "interpret_action":
                reads.append(" + ".join(step(s) for s in a.get("actions", []) if isinstance(s, dict)))
            elif c.get("task") == "audit_compare":
                audits.append("match" if a.get("matches") else "MISMATCH")
            elif c.get("task") == "act_ruling":
                p = prompt(c)
                told = "selected" if "SELECTED ROAD NEED" in p else "here" if "ROAD NEED HERE" in p else "none"
                told += "+cond" if "Reachable condition" in p else ""
                st = a.get("stakes") or {}
                rulings.append(f"told={told} sense={a.get('sense')} relief={'Y' if a.get('remove_condition') else 'n'} "
                               f"{st.get('check', '')}/{st.get('hard', '')} changes={len(a.get('changes') or [])} needs={len(a.get('needs') or [])}")
        final = t.get("final_plan")
        rolls = [f"{r.get('odds')}%/{r.get('die')}/{r.get('degree')}" for r in t.get("rolls") or []]
        before, after = t.get("before") or {}, t.get("after") or {}
        aid = after.get("aid") or {}
        people = sorted({e[0] for e in after.get("entities") or [] if len(e) > 1 and e[1] == "npc"})
        tasks = [c.get("task") for c in t["calls"] if c.get("task")]
        print(f"{run['arm'][:4]:4} {run['wording_id']:18} {t['phase']:7} {t['elapsed_seconds']:5.1f}s | reads: {' || '.join(reads)} | audit: {','.join(audits) or '-'}"
              f"\n     ruling: {' ; '.join(rulings) or 'NONE'} | rolls: {rolls} | helped={aid.get('helped')} removed={bool((aid.get('condition') or {}).get('removed'))} "
              f"coins {before.get('coins')}->{after.get('coins')} crash={bool(t.get('crash'))} tasks={len(tasks)}:{','.join(x for x in tasks if x not in ('interpret_action', 'audit_meaning', 'audit_compare'))}")
        page = " | ".join(p.get("text", "") for p in t.get("page") or [] if p.get("text"))
        print("     page:", page[:230].replace("\n", " "))
