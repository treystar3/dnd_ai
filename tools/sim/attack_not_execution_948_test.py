"""(f948) A blow aimed at another one who is here never falls on the character's prisoner. on_attack, with no creature about, put to
death the prisoner prisoner_here() gave back, and that falls back to the first prisoner present whatever the plan's target: "I attack
the merchant", the merchant standing there and a captive at the character's side, killed the captive (an act that cannot be undone,
done to one the line did not name). Without the captive the same line is told "You can't pick a fight with the people here."
Held here:
1. the plan's target is the id of a townsperson here: the prisoner lives and is still held, the outlaw standing has not moved, and
   the note is the one the same line gets with no prisoner held;
2. the target written as the townsperson's name, and as how the character knows them, played through a turn (settle_targets makes
   it their id): the same;
3. the target is the prisoner's own id: put to death, as before;
4. a target that settles to no one here ("him"): PINNED AS UNCHANGED, not judged right: the prisoner is put to death as before (telling
   that line apart from a line about something else is the reader's work, not this fix's).
Run: python tools/sim/attack_not_execution_948_test.py"""
import sys
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 9)
simlib.install(stub)
shown = simlib.quiet_console()
from engine import routines
from llm.contracts import ActionIntent as A
from npc.models import NPC

bad = []
def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok: bad.append(n)


PLACE = "tilted_plough"
g = simlib.campaign("attack_not_execution_948", seed=9, location=PLACE, minutes=60)
ws, store = g.scene, g.store
ws.enter(PLACE)
routines.away = lambda *a, **k: False                   # who is here is the test's to say
made = [0]


def scene(name: str, role: str = "merchant") -> NPC:
    """A place whose residents are one townsperson alone, no creature about, nothing held."""
    made[0] += 1
    n = NPC(id=f"t948_{made[0]}", name=name, people="human", role=role, location=PLACE, traits=[])
    store.save_npc(n)
    with ws.operation("test", "the people here"):
        ps = store.load_place(PLACE)
        ps.residents = [n.id]
        store.save_place(ps)
        ws.residents = [store.load_npc(n.id)]
        ws.refresh_present()
    for pid in list(me().prisoners):                    # a captive from the case before walks along: let them go first
        with ws.operation("test", "a captive let go"):
            ws.drop_prisoner(store.load_npc(pid), "let go between cases")
    assert [p.id for p in ws.present] == [n.id], [p.id for p in ws.present]
    ws.wildlife, ws.combat = None, None
    return n


def held(name: str) -> NPC:
    with ws.operation("test", "a captive taken"):
        return ws.make_prisoner(name, "", kind="bandit")


def me():
    return ws.player_of(ws.acting)


def alive_and_held(p) -> bool:
    e = store.load_entity(f"captive:{p.id}")
    return p.id in me().prisoners and e is not None and e.state != "executed" and any(n.id == p.id for n in ws.present)


def executed(p) -> bool:
    e = store.load_entity(f"captive:{p.id}")
    return p.id not in me().prisoners and e is not None and e.state == "executed"


def notes_of(fn) -> list[str]:
    shown.clear()
    fn()
    return [t for k, t in shown if k == "note"]


def attack(target: str, text: str):
    return lambda: ws.on_attack(A(kind="attack", target=target), text)


def turn(target: str, text: str):
    def go():
        stub.plan = [{"kind": "attack", "target": target, "summary": text}]
        ws.turn(text)
        stub.plan = None
    return go


# ---------------------------------------------------------------- the line with no prisoner held: what it is told
alone = scene("Osric Vane")
told_alone = notes_of(attack(alone.id, "I attack the merchant."))
check("(the control) with no prisoner held, an attack on a townsperson is told it cannot pick a fight here",
      any("can't pick a fight" in t for t in told_alone), told_alone)

# ---------------------------------------------------------------- 1. the target is the townsperson's id
osric = scene("Osric Vane")
cap = held("Marek")
rep0 = me().outlaw_rep
told = notes_of(attack(osric.id, "I attack the merchant."))
check("1. an attack on the townsperson here, a prisoner at the character's side: the prisoner lives and is still held",
      alive_and_held(cap), (store.load_entity(f"captive:{cap.id}").state, list(me().prisoners)))
check("...the outlaw standing has not moved", me().outlaw_rep == rep0, (rep0, me().outlaw_rep))
check("...and the note is the one the line gets with no prisoner held", told == told_alone, (told, told_alone))

# ---------------------------------------------------------------- 2. written as a name, then as a label, settled in a turn
hild = scene("Hilde Marsh", role="farmer")
cap2 = held("Skarn")
rep0 = me().outlaw_rep
told = notes_of(turn("Hilde Marsh", "I attack Hilde Marsh."))
check("2. the target written as the townsperson's name, played through a turn: the prisoner lives and is still held",
      alive_and_held(cap2), (store.load_entity(f"captive:{cap2.id}").state, list(me().prisoners)))
check("...the outlaw standing has not moved", me().outlaw_rep == rep0, (rep0, me().outlaw_rep))
check("...and the line is told it cannot pick a fight here", any("can't pick a fight" in t for t in told), told)
bert = scene("Bertil Crane", role="farmer")                # a case of its own: fails alone on the unchanged code
cap2 = held("Skarn")
rep0 = me().outlaw_rep
label = store.load_npc(bert.id).label(ws.acting)
check("(the label is not his name: the case is a second way of writing him)", label != bert.name, label)
check("(the label settles to him: a turn will put the attack on his id)", ws.settle_target(label) == bert.id, (label, ws.settle_target(label)))
told = notes_of(turn(label, f"I attack {label}."))
check("...and written as how the character knows him: the prisoner lives and is still held", alive_and_held(cap2),
      (label, store.load_entity(f"captive:{cap2.id}").state, list(me().prisoners)))
check("...the outlaw standing has not moved", me().outlaw_rep == rep0, (rep0, me().outlaw_rep))

# ---------------------------------------------------------------- 3. the target is the prisoner
rep0 = me().outlaw_rep
notes_of(attack(cap2.id, "I cut him down."))
check("3. an attack whose target is the prisoner: put to death, as before", executed(cap2), store.load_entity(f"captive:{cap2.id}").state)
check("...and the outlaws hear of it", me().outlaw_rep != rep0, (rep0, me().outlaw_rep))

# ---------------------------------------------------------------- 4. pinned as unchanged, not judged right
scene("Wendel Rook", role="farmer")
cap3 = held("Dace")
check("(the word 'him' settles to no one here)", ws.settle_target("him") == "him", ws.settle_target("him"))
notes_of(attack("him", "I kill him."))
check("4. PINNED AS UNCHANGED: a target that settles to no one here still falls back to the prisoner (the reader's work to tell apart)",
      executed(cap3), store.load_entity(f"captive:{cap3.id}").state)
notes_of(lambda: None)
cap4 = held("Orrin")
notes_of(attack("", "I execute the prisoner."))
check("...and so does an attack with no target", executed(cap4), store.load_entity(f"captive:{cap4.id}").state)

print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
