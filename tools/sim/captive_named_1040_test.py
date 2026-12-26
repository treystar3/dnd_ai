"""(f1040) A captive is struck, handed over or let go only when the step is about them. prisoner_here gave back the first captive for
any target that named none, so "I attack", "I break down the door" and "I let my wolf go" all fell on whoever was bound.
Held here, with captives beside the character:
1. an attack with no target, on a thing, or on someone not here: nobody dies, and the question names every captive;
2. two captives: the one named is the one struck, the second as well as the first; let go or handed over with none named: asked which;
3. one captive: let go, or handed over, with nobody named, by a pronoun or by the label the question shows, as before; handed over with
   the guard named as the target: still them; let go with the guard named: asked;
4. letting a tamed companion go by name or kind frees the companion and not the captive; "him" frees the captive and not the companion.
Run: python tools/sim/captive_named_1040_test.py"""
import sys
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 9)
simlib.install(stub)
shown = simlib.quiet_console()
from core.models import Companion
from engine import routines
from llm.contracts import ActionIntent as A
from npc.models import NPC

bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


PLACE = "tilted_plough"
g = simlib.campaign("captive_named_1040", seed=9, location=PLACE, minutes=60)
ws, store = g.scene, g.store
ws.enter(PLACE)
routines.away = lambda *a, **k: False                   # who is here is the test's to say
guard = NPC(id="g1040", name="Garran Holt", people="human", role="guard", location=PLACE)
store.save_npc(guard)
with ws.operation("test", "a guard alone here"):
    ps = store.load_place(PLACE)
    ps.residents = [guard.id]
    store.save_place(ps)


def captives(*names) -> list:
    with ws.operation("test", "captives taken"):
        for pid in list(ws.player.prisoners):
            ws.drop_prisoner(store.load_npc(pid), "let go between cases")
        held = [ws.make_prisoner(n, "", kind=k) for n, k in zip(names, ("bandit", "smuggler"))]
    ws.residents = [store.load_npc(guard.id)] + held
    ws.refresh_present()
    ws.wildlife, ws.combat = None, None
    return held


def play(kind: str, target: str = "", text: str = "") -> list[str]:
    shown.clear()
    with ws.operation("test", "the step"):
        getattr(ws, f"on_{kind}")(A(kind=kind, target=target), text or f"I {kind}.")
    return [t for k, t in shown if k == "note"]


def fate(npc) -> str:
    return "held" if npc.id in ws.player.prisoners else store.load_entity(f"captive:{npc.id}").state


def asked(told: list[str], *held) -> bool:
    return any("Say who you mean" in t and all(n.label(ws.acting) in t for n in held) for t in told)


for target in ("", "the door", "Osric Vane"):
    a, b = captives("Marek", "Skarn")
    told = play("attack", target)
    check(f"1. an attack on {target!r}: both live, both named in the question", (fate(a), fate(b)) == ("held", "held")
          and asked(told, a, b), (fate(a), fate(b), told))

for i in (0, 1):
    two = captives("Marek", "Skarn")
    play("attack", two[i].id)
    check(f"2. the {('first', 'second')[i]} of two named: that one struck, the other held",
          (fate(two[i]), fate(two[1 - i])) == ("executed", "held"), [fate(n) for n in two])
for kind in ("release", "hand_over"):
    two = captives("Marek", "Skarn")
    told = play(kind)
    check(f"...{kind} with none of the two named: both held, asked which", [fate(n) for n in two] == ["held"] * 2
          and asked(told, *two), told)

NO_ONE = ("", "him", "the prisoner", "the captured bandit")          # nobody named, a pronoun, their trade, the label the question shows
for kind, target, state in [("release", t, "released") for t in NO_ONE] + [("hand_over", t, "handed_over") for t in (*NO_ONE, guard.id, "the watch")]:
    one, = captives("Marek")
    told = play(kind, target)
    check(f"3. {kind} of the only captive, target {target!r}", fate(one) == state, (fate(one), told))
one, = captives("Marek")
told = play("release", guard.id)
check("...let go with the guard named: the captive is still held, asked who", fate(one) == "held" and asked(told, one), told)

for target, going in (("Ash", True), ("my wolf", True), ("him", False)):
    one, = captives("Marek")
    ws.player.character.companions = [Companion(id="ash", name="Ash", creature="wolf", description="A lean grey wolf.", source="tamed")]
    store.save_player(ws.player)
    told = play("release", target, f"I let {target} go.")
    kept = bool(ws.player.character.companions)
    check(f"4. let go {target!r}, a captive and a tamed wolf here: the {'wolf' if going else 'captive'} alone goes",
          (fate(one), kept) == (("held", False) if going else ("released", True)), (fate(one), kept, told))

print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
