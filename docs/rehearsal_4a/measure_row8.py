"""measure_pu.py TREE OUT PART PARTS: pick-up lines read by the real model (reader and audit), played through the turn."""
import json, os, sys
T, OUT, PART, PARTS = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
DRY = len(sys.argv) > 5
os.chdir(T); sys.path[:0] = [T + "/tools/sim", T]
import simlib
from llm import backend
stub = simlib.Stub("warrior", 7); simlib.install(stub)
READ = ("ActionPlan", "AuditMeaning", "AuditVerdict", "Clarify")
if not DRY:
    from tools import runtime_cli
    source = runtime_cli.load(out=OUT + ".srv").source
    old = stub.chat
    simlib.stand_in(chat=lambda **k: backend.PASS if (k.get("format") or {}).get("title") in READ else old(**k), name="measure", below=source)
shown = simlib.quiet_console()
from engine import features, items, inventory as inv, objects
G = lambda u, g, n=1: inv.make_good(g, n).model_copy(update={"uid": u})
W = lambda u, b, name: items.make(b, "common", 1, name=name).model_copy(update={"uid": u})
L = "torch dagger rope lamp".split()
# line, what should come up from where it lies: (torches, daggers, ropes, lamps); None = either way
cases = []
for thing, pl, lie in (("staff", "quarterstaves", (1, 1)), ("dagger", "daggers", (1, 1)), ("torch", "torches", (3, 2)), ("rope", "ropes", (1, 1)), ("dagger3", "daggers", (1, 1, 1))):
    n = sum(lie); one = {"staff": "quarterstaff", "dagger3": "dagger"}.get(thing, thing)
    for l, w in (("I pick up the {p}.", n), ("I take all the {p}.", n), ("I grab all of the {p} here.", n), ("take {p}", n), ("I gather up every {o}.", n), ("I pick up the {p}, all of them.", n),
                 ("I take two {p}.", 2), ("I take both {p}." if n == 2 else "I pick up two of the {p}.", 2), ("I pick up a {o}.", 1), ("I take one of the {p}.", 1)):
        cases.append((thing, l.format(p=pl, o=one), w, lie))
f = open(OUT, "w")
for i, (s, line, want, lie) in enumerate(cases):
    if i % PARTS != PART: continue
    try:
        g = simlib.campaign(f"pu{PART}_{os.path.basename(T)}", seed=7, minutes=600, location="willowmead"); ws = g.scene; simlib.notes_seen(ws)
        with ws.operation("test", "parts"):
            ps = [features.register(ws, "willowmead", n, "room", "a part", "known", "authored") for n in ("the doors", "the rain barrel", "the far doorway")]
        st = ws.store.load_place("willowmead"); st.ground = []
        for j, q in enumerate(lie):
            it = {"staff": lambda: W(f"q{j}", "quarterstaff", "ash quarterstaff"), "torch": lambda: G(f"q{j}", "torch", q), "rope": lambda: G(f"q{j}", "rope", q)}.get(s, lambda: W(f"q{j}", "dagger", "copper dagger"))()
            inv.leave_on_ground(st, it, ws.minutes); st.ground[-1]["part"] = ps[j].ref
        ws.store.save_place(st)
        del shown[:]; ws.turn(line)
        ground = [(x.uid, x.name, x.quantity) for x in ws.ground_here()]
        got = sum(lie) - sum(g[2] for g in ground)
        plan = [(p.kind, p.item, p.count, p.summary) for p in ws.line_plan]
        f.write(json.dumps(dict(s=s, line=line, want=want, got=got, ground=ground, pack=[(x.uid, x.name, x.quantity) for x in ws.store.load_player().character.inventory],
                plan=plan, page=[t for k, t in shown if k in ("note", "ledger")], crash=ws.last_crash)) + "\n"); f.flush()
        g.close()
    except Exception as e:
        f.write(json.dumps(dict(s=s, line=line, err=repr(e))) + "\n"); f.flush()
f.close()
print("DONE", len(cases), flush=True); os._exit(0)
