"""(f988) A building the reader picked in the town the character stands in is the one reached: `nearest_alike` swapped it for the
nearest of its type, and curio dealers, herbalists and stores are all of type shop.
Held here: every town building of the game's data, asked for from its own town by its type alone, keeps the pick (from the town's
middle and from another building of it); a far hall for a bare name still becomes this town's nearest; a move ends where picked.
Run: python tools/sim/shop_picked_988_test.py"""
import sys
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 988)
simlib.install(stub)
simlib.quiet_console()
from engine import mapview                                  # noqa: E402
from llm.contracts import ActionIntent                      # noqa: E402

bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


g = simlib.campaign("shop_picked_988_test", cls="warrior", seed=988, location="parth")
ws = g.scene
w = ws.world
town_of = lambda p: mapview.top_of(w, p)
buildings = [p for p in w.places.values() if p.type in ws.BUILDING_TYPES and p.parent]
print(f"     {len(buildings)} town buildings")


def astray(stand):
    """Buildings whose pick is swapped when the character stands at stand(building) and says only its type."""
    out = []
    for p in buildings:
        ws.player.location = stand(p)
        got = ws.nearest_alike(p.id, f"I go to the {p.type}")
        if got != p.id:
            out.append((p.id, got))
    return out


got = astray(lambda p: town_of(p.id))
check("a pick in this town stands, asked from the town's middle", not got, (len(got), got))
got = astray(lambda p: next((q.id for q in buildings if q.id != p.id and town_of(q.id) == town_of(p.id)), town_of(p.id)))
check("a pick in this town stands, asked from another building of the town", not got, (len(got), got))

ws.player.location = "ironvein_inn"
got = ws.nearest_alike("guild_house", "I go to the guildhall")
check("a far hall for a bare name still becomes this town's", got == "ironvein_guild", got)

# the move itself, to a shop that is not the town's nearest of its type
town = next(town_of(p.id) for p in buildings if sum(q.type == "shop" and town_of(q.id) == town_of(p.id) for q in buildings) > 1
            and p.type == "shop")
shops = [p.id for p in buildings if p.type == "shop" and town_of(p.id) == town]
for shop in shops:
    ws.enter(town)
    ws.on_move(ActionIntent(kind="move", destination=shop), "I go to the shop")
    check(f"a move to the picked shop ends there ({shop})", ws.player.location == shop, ws.player.location)

g.close()
print("\n" + ("FAILED: " + ", ".join(bad) if bad else "all passed"))
sys.exit(1 if bad else 0)
