"""Per live run and phase: each reading's steps, the audit, the ruling's road lines and reply, dice, state, page.
usage: r1b_view.py runs.json [keys|full] [wording_id]"""
import json
import sys

runs = json.load(open(sys.argv[1], encoding="utf-8"))
mode = sys.argv[2] if len(sys.argv) > 2 else "full"
only = sys.argv[3] if len(sys.argv) > 3 else ""


def short(v, n=300):
    s = v if isinstance(v, str) else json.dumps(v, ensure_ascii=False)
    return s if len(s) <= n else s[:n] + " ..."


def answer(call):
    a = call.get("answer", call.get("response", call.get("reply")))
    if isinstance(a, str):
        try:
            return json.loads(a)
        except ValueError:
            return a
    return a


def prompt(call):
    return "\n".join(m.get("content", "") for m in call.get("messages", []) if isinstance(m, dict))


if mode == "keys":
    t = runs[0]["turns"][1]
    print("run keys:", sorted(runs[0]))
    print("turn keys:", sorted(t))
    for c in t["calls"]:
        print("call keys:", sorted(c), "| task", c.get("task"), "| op", c.get("op"))
    for k in ("decisions", "rolls", "gateway_attempts", "reads", "routes"):
        print(k, short(t.get(k), 900))
    sys.exit()

for run in runs:
    if only and run["wording_id"] != only:
        continue
    print("=" * 110)
    print(f"{run['arm'].upper()} {run['wording_id']} control={run.get('control', False)} issues={run.get('issues')}")
    for t in run["turns"]:
        if t["phase"] in ("opening", "reopen"):
            continue
        tasks = [c.get("task") or c.get("op") for c in t["calls"]]
        print(f"--- {t['phase']} {t['elapsed_seconds']:.1f}s tasks={tasks}")
        for c in t["calls"]:
            task, a = c.get("task"), answer(c)
            if task == "interpret_action" and isinstance(a, dict):
                for s in a.get("actions", a.get("steps", [a])):
                    if isinstance(s, dict):
                        print("   READ step:", {k: s.get(k) for k in ("kind", "target", "road_option", "road_method", "method_source", "speech", "summary") if s.get(k)})
            elif task in ("audit_meaning", "audit_compare"):
                print(f"   {task}:", short(a, 260))
            elif task == "act_ruling":
                p = prompt(c)
                for line in p.splitlines():
                    if line.startswith(("ROAD NEED HERE", "SELECTED ROAD NEED", "Reachable condition")):
                        print("   RULING TOLD:", short(line, 200))
                if isinstance(a, dict):
                    print("   RULING:", {k: a.get(k) for k in ("sense", "remove_condition", "stakes", "fail", "changes", "needs", "works", "why") if a.get(k)})
                else:
                    print("   RULING raw:", short(a, 300))
        for d in t.get("decisions") or []:
            print("   DECISION:", short({k: d.get(k) for k in d if k != "proposal"}, 300))
        for r in t.get("rolls") or []:
            print("   ROLL:", short(r, 160))
        bad = [g for g in (t.get("gateway_attempts") or []) if isinstance(g, dict) and (g.get("problem") or g.get("reason") or g.get("rejected"))]
        for g in bad:
            print("   REJECTED:", short({k: v for k, v in g.items() if k not in ("messages", "prompt")}, 300))
        after = t.get("after") or {}
        aid = after.get("aid") or {}
        cond = aid.get("condition") or {}
        people = [e[0] for e in after.get("entities", []) if e[1] in ("npc", "person")] if after.get("entities") else None
        print(f"   AFTER: coins {after.get('coins')} helped {aid.get('helped')} removed {cond.get('removed')} minute {after.get('minute')} crash {t.get('crash')} people {people}")
        page = " | ".join(p.get("text", "") for p in t.get("page") or [] if p.get("text"))
        print("   PAGE:", short(page, 700))
