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
CASES = [(l, w) for w, ls in (
 ((5,0,0,0), ["I pick up the torches.", "I grab the torches", "I take all the torches.", "I pick up all five torches.", "I scoop up the pile of torches.", "take torches", "I gather up every torch here.", "I'll take those torches with me."]),
 ((2,0,0,0), ["I pick up two torches.", "I take two of the torches.", "grab 2 torches", "I pick up a couple of torches.", "I take just two torches and leave the rest."]),
 ((3,0,0,0), ["I pick up three torches.", "I grab three of the torches on the ground."]),
 ((1,0,0,0), ["I pick up one torch.", "I pick up a torch.", "I take one of the torches.", "I grab a single torch", "I pick up a torch and leave the others."]),
 ((0,1,0,0), ["I pick up a dagger.", "I take one of the daggers.", "I pick up the dagger."]),
 ((0,2,0,0), ["I pick up two daggers.", "I take two of the daggers."]),
 ((0,3,0,0), ["I pick up the daggers.", "I take all three daggers.", "I grab all the daggers."]),
 ((0,0,1,0), ["I pick up the rope.", "I take the coil of rope from the ground."]),
 ((0,0,0,1), ["I pick up the lamp.", "I take the brass lamp."]),
 ((5,0,1,0), ["I pick up the rope and the torches."]),
 ((0,0,1,1), ["I pick up the lamp and the rope."]),
) for l in ls]
BACK = [("I drop the {n}, then pick it up.", 1), ("I drop my {n} and pick it back up.", 1), ("I set the {n} down, then take it up again.", 1),
        ("I drop two {n}s, then pick them up.", 2), ("I drop both {n}s and grab them again.", 2), ("I drop the {n}s, think better of it and pick them up.", 2)]
cases = [("lies", l, w) for l, w in CASES] + [("back", l.format(n=n), k) for l, k in BACK for n in ("torch", "dagger") if not (n == "torch" and "torchs" in l.format(n=n))]
cases += [("back", l.format(n="torche"), k) for l, k in BACK if k == 2]
f = open(OUT, "w")
for i, (s, line, want) in enumerate(cases):
    if i % PARTS != PART: continue
    try:
        g = simlib.campaign(f"pu{PART}_{os.path.basename(T)}", seed=7, minutes=600, location="willowmead"); ws = g.scene; simlib.notes_seen(ws)
        me = ws.player_of(ws.acting)
        me.character.inventory = [G("mine", "torch", 2), W("m1", "dagger", "copper dagger"), W("m2", "dagger", "copper dagger")] if s == "back" else []
        ws.store.save_player(me)
        st = ws.store.load_place("willowmead")
        lies = [G("t", "torch", 5)] + ([W(f"d{j}", "dagger", "copper dagger") for j in range(3)] + [G("r", "rope")] if s == "lies" else [])
        for it in lies: inv.leave_on_ground(st, it, ws.minutes)
        ws.store.save_place(st)
        if s == "lies":
            with ws.operation("test", "lamp"): objects.make(ws.store, "willowmead", "brass lamp", minute=ws.minutes)
        del shown[:]; ws.turn(line)
        ground = [(x.uid, x.name, x.quantity) for x in ws.ground_here()]
        left = lambda w: sum(q for _, n, q in ground if w in n)
        got = [5 - left("torch"), 3 - left("dagger"), 1 - left("rope"), len(objects.carried(ws.store, ws.acting))]
        plan = [(p.kind, p.item, p.count, p.summary) for p in ws.line_plan]
        f.write(json.dumps(dict(s=s, line=line, want=want, got=got, ground=ground, pack=[(x.uid, x.name, x.quantity) for x in ws.store.load_player().character.inventory],
                plan=plan, page=[t for k, t in shown if k in ("note", "ledger")], crash=ws.last_crash)) + "\n"); f.flush()
        g.close()
    except Exception as e:
        f.write(json.dumps(dict(s=s, line=line, err=repr(e))) + "\n"); f.flush()
f.close()
print("DONE", len(cases), flush=True); os._exit(0)
