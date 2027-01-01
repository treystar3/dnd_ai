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
from engine import items, inventory as inv, objects
G = lambda u, g, n=1: inv.make_good(g, n).model_copy(update={"uid": u})
W = lambda u, b, name: items.make(b, "common", 1, name=name).model_copy(update={"uid": u})
L = "torch dagger rope lamp".split()
# line, what should come up from where it lies: (torches, daggers, ropes, lamps); None = either way
cases = []
for thing, n in (("torch", 12), ("silverleaf", 3), ("venison", 4), ("bandage", 6), ("rope", 3)):
    many = {"torch": "torches", "bandage": "bandages"}.get(thing, thing)
    for line, k in (("I pick up the {m}.", n), ("I take the {m}.", n), ("grab the {m}", n), ("I gather up the {m} and look around.", n), ("I pick up all the {m}.", n), ("I pick up everything here.", n),
                    ("I pick up some {m}.", None), ("I pick up half the {m}.", n // 2), ("I pick up two {m}." if many != thing else "I pick up two pieces of {m}.", 2),
                    ("I pick up the {t}." if many != thing else "I pick up my {m} again.", None if many != thing else n)):
        cases.append((thing, line.format(m=many, t=thing), k, n))
f = open(OUT, "w")
for i, (s, line, want, n) in enumerate(cases):
    if i % PARTS != PART: continue
    try:
        g = simlib.campaign(f"pu{PART}_{os.path.basename(T)}", seed=7, minutes=600, location="willowmead"); ws = g.scene; simlib.notes_seen(ws)
        me = ws.player_of(ws.acting)
        me.character.inventory = []
        ws.store.save_player(me)
        st = ws.store.load_place("willowmead")
        lies = [G('t', s, n)]
        for it in lies: inv.leave_on_ground(st, it, ws.minutes)
        ws.store.save_place(st)
        del shown[:]; ws.turn(line)
        ground = [(x.uid, x.name, x.quantity) for x in ws.ground_here()]
        got = n - sum(q for _, _, q in ground)
        plan = [(p.kind, p.item, p.count, p.summary) for p in ws.line_plan]
        f.write(json.dumps(dict(s=s, line=line, want=want, got=got, ground=ground, pack=[(x.uid, x.name, x.quantity) for x in ws.store.load_player().character.inventory],
                plan=plan, page=[t for k, t in shown if k in ("note", "ledger")], crash=ws.last_crash)) + "\n"); f.flush()
        g.close()
    except Exception as e:
        f.write(json.dumps(dict(s=s, line=line, err=repr(e))) + "\n"); f.flush()
f.close()
print("DONE", len(cases), flush=True); os._exit(0)
