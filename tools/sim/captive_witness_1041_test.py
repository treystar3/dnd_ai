"""(f1041) What the character's own captive sees reaches nobody. A theft, a break-in or a blow seen by the bound captive alone brought
the watch's heat, a tale through the town and an offense on the ledger, as if the captive had walked off to report it.
Held here, for each of the three deeds: the captive alone sees it: no heat, no standing, no offense kept, though the captive remembers;
a townsperson beside them sees it: all three, as before; a blow to the captive, seen by nobody else: none.
Run: python tools/sim/captive_witness_1041_test.py"""
import sys
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 9)
simlib.install(stub)
simlib.quiet_console()
from engine import pulse
from engine.domain_events import BreakIn, PersonHarmed, Theft
from npc.models import NPC

bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


PLACE = "parth"
g = simlib.campaign("captive_witness_1041", seed=9, location=PLACE, minutes=600)
ws, store = g.scene, g.store
ws.enter(PLACE)
hob, varro = (NPC(id=f"{n.lower()}1041", name=n, people="human", role=r, location=PLACE) for n, r in (("Hob", "farmer"), ("Varro", "merchant")))
for n in (hob, varro):
    store.save_npc(n)
with ws.operation("test", "a world that has begun, a captive taken"):
    store.save_world_state(pulse.empty_state(ws.minutes))
    cap = ws.make_prisoner("Marek", "", kind="bandit")


def told(kind, seen, **what) -> tuple:
    """What the world keeps of a deed these people saw: heat, a standing book, offenses added."""
    me = ws.player
    me.heat.clear(), me.standing.clear()
    offenses = lambda: sum(d["kind"] == "offense" for d in (store.load_world_state() or {}).get("deeds", []))
    before = offenses()
    with ws.operation("test", "the deed"):
        ws.notice(kind(minute=ws.minutes, place=PLACE, witnesses=tuple(n.id for n in seen), **what), *seen)
    return bool(ws.heat_here()), bool(ws.player.standing), offenses() - before


for name, kind, what in (("a theft", Theft, {"item": "a torch", "took": True}), ("a break-in", BreakIn, {"lock": "the strongbox", "opened": True}),
                         ("a blow", PersonHarmed, {"npc": varro.id, "name": "Varro"})):
    got = told(kind, [cap], **what)
    check(f"{name} only the captive saw: no heat, no tale, no offense", got == (False, False, 0), got)
    got = told(kind, [cap, hob], **what)
    check("...a farmer saw it too: all three", got == (True, True, 1), got)
check("the captive remembers what they saw", bool(simlib.remembered(store, cap.id, kind="witnessed")), simlib.remembered(store, cap.id))
got = told(PersonHarmed, [cap], npc=cap.id, name="Marek")
check("a blow to the captive themself, seen by nobody else: none", got == (False, False, 0), got)

print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
