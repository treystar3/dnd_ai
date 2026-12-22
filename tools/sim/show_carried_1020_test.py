"""(f1020) A thing carried in hand can be shown. `show` looked in the pack and among the key items only, so a thing of the world a
character carries (f592: a pebble a ruling made, a tuft of fleece picked up) was refused with "You don't have that to show." Found live:
"I pocket a tuft of the fleece" put it in the hand, and "I show the shepherd the tuft of fleece" was refused. Each check is named by the
fault it catches; a second character shows one too.
Run: python tools/sim/show_carried_1020_test.py"""
import sys

sys.path.insert(0, ".")
sys.path.insert(0, "tools")
import simlib
stub = simlib.Stub("warrior", 4)
simlib.install(stub)
SHOWN = simlib.quiet_console()
from engine import actor, inventory, objects

bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


game = simlib.campaign("show_carried_1020", minutes=600, location="guild_house")
ws, store = game.scene, game.store
ws.enter(ws.player.location)
CALLS, TOLD = [], []
real = simlib.below()


def chat(**k):
    if k["format"].get("title") in ("NPCReply", "NPCReplyMany"):
        CALLS.append(k["messages"][1]["content"])
    return real.chat(**k)


spy = simlib.stand_in(chat=chat, embed=None)
real_narrate = ws.narrate
ws.narrate = lambda event, text="", *a, **k: (TOLD.append(event), real_narrate(event, text, *a, **k))[1]
npc = sorted((n for n in ws.present if n.role not in ("guild_clerk", "guild_master")), key=lambda n: n.id)[0]
REFUSAL = "You don't have that to show."


def carry(name, what, who):
    """A thing of the world in this character's hand, as a pick-up leaves it."""
    with ws.store.character_rows(who), actor.bind(ws.actor), ws.operation("test", "stage"):
        thing = objects.make(store, ws.player_of(who).location, name, what, "authored", ws.minutes)
        assert objects.take(store, thing, who, ws.minutes) == "", "the stage could not put it in their hand"
    return thing


def show(item, target=None, who=None):
    for x in (CALLS, TOLD, SHOWN):
        x.clear()
    stub.plan = [{"kind": "show", "item": item, **({"target": target} if target else {})}]
    ws.turn(f"I show {'them ' if target else ''}the {item}.")
    stub.plan = None
    return {"asked": list(CALLS), "told": list(TOLD), "page": [t for _, t in SHOWN]}


def shown_to(who_label):
    thing = carry("a tuft of fleece", "A greasy tuft of grey fleece.", ws.acting)
    r = show("tuft of fleece", npc.id)
    check(f"{who_label}: a thing carried in hand is refused when shown", REFUSAL not in r["page"] and len(r["asked"]) == 1, r["page"])
    check(f"{who_label}: ...or the person is not told what they are shown", r["asked"] and f"[They show you {thing.name} (A greasy tuft of grey fleece.).]" in r["asked"][0],
          r["asked"][0][-300:] if r["asked"] else r)
    r = show("silver spoon", npc.id)
    check(f"{who_label}: a thing they do not carry is shown all the same", REFUSAL in r["page"] and not r["asked"], r)


shown_to("the host")

# ---- a thing in hand whose whole name is said, beside a pack item or a key item that is only part of that name
from core.models import Item, KeyItem
me0 = ws.player_of(ws.acting)
me0.character.inventory.append(inventory.make_good("rope", 1))
me0.character.key_items.append(KeyItem(id="cellar_key", name="cellar key", description="An iron key to the guild's cellar."))
store.save_player(me0, ws.acting)
ladder = carry("a rope ladder", "A ladder of knotted rope.", ws.acting)
wooden = carry("a wooden key", "A key whittled from pine, for no lock.", ws.acting)
for said, want, why in (("rope ladder", f"[They show you {ladder.name} (", "the pack's rope is shown for the rope ladder in hand"),
                        ("rope", "[They show you rope", "the ladder in hand is shown for the pack's rope"),
                        ("wooden key", f"[They show you {wooden.name} (", "the cellar key is shown for the wooden key in hand"),
                        ("cellar key", "[They show you cellar key (", "the wooden key in hand is shown for the cellar key")):
    r = show(said, npc.id)
    check(why, r["asked"] and want in r["asked"][0], (r["asked"][0][-160:] if r["asked"] else r["page"]))
with ws.store.character_rows(ws.acting), actor.bind(ws.actor), ws.operation("test", "unstage"):
    for thing in (ladder, wooden):
        objects.drop(store, store.load_entity(thing.ref), me0.location, ws.minutes)
ws.partner = None
away = [n for n in list(ws.present)]
ws.present[:] = []
r = show("tuft of fleece")
check("with nobody to show it to, a carried thing is not looked over", any("takes out the tuft of fleece" in t for t in r["told"]) and REFUSAL not in r["page"], r)
ws.present[:] = away

me = ws.player
guest = simlib.copy_for_guest(me, "brin1020")
store.save_player(guest, guest.character.id)
ws.player = guest
try:
    with store.character_rows(guest.character.id) as present:
        assert present
        shown_to("the second character")
finally:
    ws.player = me
    store.save_player(me)

game.close()
spy()
print("\nALL PASS" if not bad else f"\nFAILED ({len(bad)}): " + "; ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
