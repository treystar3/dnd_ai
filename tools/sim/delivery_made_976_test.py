"""(f976) A delivery already made is still owed its pay when the one who received it later leaves the story. remove_npc let every
delivery to the one who leaves go, made or not: the work was done, and the job, its contract and its pay went without a word.
Held here: made, the recipient gone: the job stands, its contract is active and its asker pays; not made: released, as before; made,
the ASKER gone: released, as before; the same for a delivery that names its recipient by name only, and for another character.
Run: python tools/sim/delivery_made_976_test.py"""
import sys
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 7)
simlib.install(stub)
shown = simlib.quiet_console()
from random import Random
from engine import obligations, pulse, quests
from npc.models import NPC
from storage.campaign import PlayerState

bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


g = simlib.campaign("delivery_made_976_test", seed=7)
ws, store = g.scene, g.store
HERE = ws.player.location
other, _ = simlib.make_character("mage", Random(2))
other.id = "guest"
store.save_player(PlayerState(character=other, location=HERE), "guest")
made = [0]


def case(progress, leaves, by_id=True, who=None):
    """A delivery from Mara to Ruth, carried by `who`, made or not; then one of the two leaves. (still held, its contract's state)"""
    made[0] += 1
    who = who or ws.acting
    mara, ruth = (NPC(id=f"{n.lower()}{made[0]}", name=f"{n} Venn{made[0]}", people="human", role="merchant", location=HERE) for n in ("Mara", "Ruth"))
    store.save_npc(mara)
    store.save_npc(ruth)
    q = quests._quest("deliver", "F", "Carry a letter", ws.minutes, False, issuer=mara.id, issuer_name=mara.name, item="a letter",
                      to_name=ruth.name, progress=progress, **({"to_id": ruth.id} if by_id else {}))
    contract = obligations.open_(store, "contract", mara.id, who, q["title"], ws.minutes, terms={"quest": q["id"]}, key=str(q["id"])).ref
    row = ws.player if who == ws.acting else store.load_player(who)
    row.quests.append(q)
    store.save_player(row, who)
    gone = {"asker": mara, "recipient": ruth}[leaves]
    pulse.remove_npc(store, ws.world, gone, "moved on", ws.minutes, dead=False, live=ws.live_rows())
    row = ws.player if who == ws.acting else store.load_player(who)
    return any(x["id"] == q["id"] for x in row.quests), store.load_entity(contract).state, mara, q


held, state, mara, q = case(1, "recipient")
check("made, then the recipient leaves: the job stands and its contract is active", held and state == "active", (held, state))
ws.present = [mara]
coins = ws.player.character.coins
ws.turn_in(mara.id)
check("...and its asker pays for it", ws.player.character.coins > coins and not any(x["id"] == q["id"] for x in ws.player.quests),
      (coins, ws.player.character.coins))
check("not made, the recipient leaves: released, as before", case(0, "recipient")[:2] == (False, "released"))
check("made, the asker leaves: released, as before", case(1, "asker")[:2] == (False, "released"))
check("made, addressed by name only: it stands", case(1, "recipient", by_id=False)[:2] == (True, "active"))
check("not made, addressed by name only: released, as before", case(0, "recipient", by_id=False)[:2] == (False, "released"))
check("another character's, made: it stands", case(1, "recipient", who="guest")[:2] == (True, "active"))
check("another character's, not made: released, as before", case(0, "recipient", who="guest")[:2] == (False, "released"))

print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
