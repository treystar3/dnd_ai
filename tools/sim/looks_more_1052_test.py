"""(f1052) What a look for a particular thing must keep to beside the rest of the game (looks_for_1052_test holds the look itself):
- a person who has only heard the character's name is not one the character has heard of: no search, look or journal names them;
- a look that finds someone by name takes the time of one look;
- the reader's second reading corrects what is looked for, and may add a look the first reading left out; wording is no correction;
- a look with a check hands the narrator what the game holds as any other does, and finds a person by name;
- one who travels with them but was left elsewhere is not told as with them because they are looked for;
- the body at a quest's site is held here; goods for sale are read from today's shelf; in a line of several steps the place is named;
- a slot filled on a deed that is no look makes it no second deed."""
import re
import sys

sys.path.insert(0, ".")
sys.path.insert(0, "tools/sim")
import simlib

stub = simlib.Stub("ranger", 1052)
simlib.install(stub)
simlib.quiet_console()
import ui.console as console
from core.models import KeyItem
from npc import life
from npc.models import NPC
from engine import arcs, crafting, public_identity, intent_audit as ia, presence, regard, sought
from llm.contracts import ActionIntent as A

bad, shown, TOLD = [], [], []


def check(name, ok, detail=""):
    print(("ok   " if ok else "FAIL ") + name, "" if ok else str(detail)[:900], file=sys.__stdout__)
    if not ok:
        bad.append(name)


console.put("note", lambda text, *a, **k: shown.append(str(text)))
real_told = stub.a_Narration
stub.a_Narration = lambda u, k: (TOLD.append(u), real_told(u, k))[1]
g = simlib.campaign("looks_more_1052", seed=6, location="tilted_plough")
ws, store = g.scene, g.store
ws.enter("tilted_plough")


def play(line, *steps):
    """A typed line read as these steps: what the narrator was told of each passage, and the minutes it took."""
    TOLD.clear()
    shown.clear()
    stub.plan = [{"summary": f"does {s['kind']}", **s} for s in steps]
    was = ws.minutes
    ws.turn(line)
    return "\n".join(TOLD), ws.minutes - was


# ---- who has heard of whom
sorrel = NPC(id="p2", name="Sorrel Vance", people="human", role="smith", gender="female", location="tilted_plough")
store.save_npc(sorrel)
here, ws.present = ws.present, [*ws.present, sorrel]
keeper = next(n for n in here if n.role == "innkeeper")
kept = presence.overheard_name(ws, keeper, ws.acting, "Arwen")
ws.present = here
sorrel = store.load_npc("p2")
sorrel.location = "trading_square"
store.save_npc(sorrel)
check("a bystander keeps the character's name, overheard", "p2" in kept and regard.of(sorrel, ws.acting).overheard.get("as") == "Arwen", kept)
for kind, slot in (("look", "looks_for"), ("search", "seek")):
    play("I look for Sorrel.", {"kind": kind, slot: "Sorrel"})
    check(f"...and is still nobody the character has heard of: a {kind} says no more of them than of anyone", not any("Vance" in t or "Sorrel" in t for t in shown), shown)
check("...nor does the journal name them", "Sorrel Vance" not in [h["name"] for h in ws.journal_data()["heard"]])
regard.own(sorrel, ws.acting).heard_of = {"by": "the innkeeper", "day": 1, "line": "Ask Sorrel Vance.", "source": keeper.id, "certainty": "hearsay"}
store.save_npc(sorrel)
play("I look for Sorrel.", {"kind": "look", "looks_for": "Sorrel"})
check("...one the character was told of is said to be elsewhere", any("Sorrel Vance isn't here" in t for t in shown), shown)

kept_both = lambda: (regard.of(store.load_npc("p2"), ws.acting).heard_of.get("line"), public_identity.known_names(ws, store.load_npc("p2"), ws.acting, ws.acting))
check("...and still knows the character's name: what each has heard of the other is kept apart", kept_both() == ("Ask Sorrel Vance.", ("Arwen",)), kept_both())
regard.own(sorrel, ws.acting).heard_of = {}
store.save_npc(sorrel)
told = life.note_mentions(keeper, "You could ask Sorrel Vance about that.", store, ws.acting)
check("...as when someone names them in talk", told == ["Sorrel Vance"] and kept_both()[1] == ("Arwen",), (told, kept_both()))

# ---- the time a look takes
server = next(n for n in ws.present if n.role == "server")
_, plain = play("I look around.", {"kind": "look"})
got, took = play(f"I look for {server.name}.", {"kind": "look", "looks_for": server.name})
check("a look that finds a person by name takes as long as any look", "finds them here" in got and took == plain > 0, (took, plain))
cook = next(n for n in ws.present if n.role == "cook")
got, took = play(f"I search for {cook.name}.", {"kind": "search", "seek": cook.name})
check("...and a search for one, the two minutes it did", "finds them here" in got and took == 2, took)
twin = NPC(id="p3", name="Vance Holt", people="human", role="smith", gender="male", location="trading_square")
store.save_npc(twin)
got, _ = play("I look for Sorrel Vance.", {"kind": "look", "looks_for": "Sorrel Vance"})
check("a whole name finds its own, though another's first name is in it", any("Sorrel Vance isn't here" in t for t in shown), shown)

# ---- the audit
class Asked:
    """An audit whose compare says no, with this second reading."""
    def __init__(self, second):
        self.second = second

    def meaning(self, *a):
        return "what they look for"

    def compare(self, *a):
        return False, "it looks for something else"

    def propose(self, *a):
        return list(self.second)


def audited(line, first, second):
    res = ia.audit(line, first, ia.Situation(), Asked(second))
    return res.status, [s.looks_for for s in res.plan if s.kind == "look"]


L = lambda thing: A(kind="look", looks_for=thing, summary="looks about")
hum = A(kind="other", summary="hums a tune")
wait = A(kind="wait", summary="waits")
got = audited("I look for my knife and hum a tune", [L("Sorrel Vance"), hum], [L("my knife"), hum])
check("the audit: what is looked for, corrected, is the look that runs", got == ("changed", ["my knife"]), got)
got = audited("I look for my old knife and hum a tune", [L("my old knife"), hum], [L("the knife"), hum])
check("...the same thing in other words is the first reading again", got == ("repeated", ["my old knife"]), got)
got = audited("I look for rope, then look for my knife, then wait", [L("rope"), wait], [L("rope"), L("my knife"), wait])
check("...a look the first reading left out is asked for by the player's own words", got == ("changed", ["rope", "my knife"]), got)
got = audited("I look for rope, then wait", [L("rope"), wait], [L("rope"), L("a lantern"), wait])
check("...one their words never name is not", got[1] == ["rope"], got)
got = audited("I look for the red book and hum a tune", [L("the red door"), hum], [L("the red book"), hum])
check("...another thing with a word in common is a correction", got == ("changed", ["the red book"]), got)
drop = lambda what: A(kind="drop", item=what, summary=f"drops {what}")
res = ia.audit("I look for my lantern, drop the rope and drop the lantern", [L("my lantern"), drop("rope")], ia.Situation(), Asked([L("my lantern"), drop("rope"), drop("lantern")]))
check("...and a thing looked for and then used is two deeds", res.status == "changed" and [s.kind for s in res.plan] == ["look", "drop", "drop"], (res.status, res.plan))
check("a longer plan with the look worded otherwise only adds to it", ia.adds_only([L("my old knife")], [L("the knife"), wait]) and not ia.adds_only([L("my knife")], [L("a rope"), wait]))
check("two looks with the same summary are kept apart by what they are for", len(ia.fix([L("rope"), L("my knife")])) == 2)
forage = lambda **k: A(kind="forage", summary="gathers herbs", **k)
check("the slot on a deed that is no look makes it no second deed", len(ia.fix([forage(), forage(looks_for="herbs")])) == 1)

# ---- a look with a check
c = ws.player.character
c.key_items.append(KeyItem(id="k9", name="brass key", description="A small brass key."))
store.save_player(ws.player)
got, _ = play("I look carefully for my brass key.", {"kind": "look", "looks_for": "my brass key", "checks": ["perception"]})
check("a look with a check tells what the game holds too", "They look for, or at: my brass key." in got and re.search(r"theirs, with them[^|]*brass key", got), got[-1500:])
server = store.load_npc(server.id)
regard.own(server, ws.acting).name_known = False
store.save_npc(server)
ws.enter("tilted_plough")
got, _ = play(f"I look carefully for {server.name}.", {"kind": "look", "looks_for": server.name, "checks": ["perception"]})
check("...and finds a person by name as any look does", "finds them here" in got, got[-900:])
server = store.load_npc(server.id)
regard.own(server, ws.acting).name_known = False
store.save_npc(server)
ws.enter("tilted_plough")
got, _ = play(f"I watch {server.name} unnoticed.", {"kind": "look", "looks_for": server.name, "target": server.id, "checks": ["stealth"]})
check("...but watched unnoticed, they are not called out: that check is of what the character does", "finds them here" not in got and "GAME EVENT" in got, got[-900:])
got, _ = play("I look carefully around.", {"kind": "look", "checks": ["perception"]})
check("...a look for nothing in particular is told as it was", "What the game holds" not in got, got[-900:])

# ---- one who was left elsewhere
hire = {"id": "h9", "name": "Brann Holt", "role": "fighter", "level": 3, "active": True, "permanent": True}
ws.player.party.append(hire)
check("one who travels with them and is here is told as with them", ws.companions_in("Brann looks up.") == ["Brann Holt"])
real_here, presence.hire_here = presence.hire_here, lambda state, m, **k: m["id"] != "h9"
try:
    got, _ = play("I look for Brann.", {"kind": "look", "looks_for": "Brann"})
    check("...left elsewhere, a look for them does not put them beside the character", "They look for, or at: Brann." in got and "WITH THE PLAYER" not in got, got[-1500:])
finally:
    presence.hire_here = real_here
ws.player.party.remove(hire)

# ---- what is held here
arc = {"id": "seals", "template": "smuggling_ring", "nodes": [{"id": "n1", "kind": "site", "place": ws.player.location, "status": "active"}]}
seed, real_arc, quests = store.meta.seed, ws.owned_arc, list(ws.player.quests)
ws.owned_arc = lambda who, data: arc
ws.player.quests.append({"arc": "seals"})
for body, status in ((True, "active"), (True, "done"), (False, "active")):
    arc["nodes"][0]["status"] = status
    store.meta.seed = next(s for s in range(200) if arcs.site_body(s, arc, arc["nodes"][0]) is body)
    lying = sought.held(ws, ws.acting).get("lying", "")
    check(f"the body at a quest's site is among what lies here, the step {status}" if body else "...and none is where the site has none", ("a body" in lying) is body, lying)
store.meta.seed, ws.owned_arc, ws.player.quests[:] = seed, real_arc, quests

got, _ = play("I look for a rope and hum a tune.", {"kind": "look", "looks_for": "a rope"}, {"kind": "wait"})
check("in a line of several steps the brief names the place it speaks of", f"What the game holds here ({ws.place.name}): " in got, got[-1500:])
got, _ = play("I look for a rope.", {"kind": "look", "looks_for": "a rope"})
check("...and in a line of one it is as it was", "What the game holds here: " in got, got[-900:])

store.meta.minutes = store.meta.minutes // 1440 * 1440 + 12 * 60
ws.enter("ironvein_forge")
smith = NPC(id="p4", name="Orrin Vale", people="human", role="smith", gender="male", location="ironvein_forge", stock_day=-1)
store.save_npc(smith)
with_smith, ws.present = ws.present, [smith]
event = ws.look_brief(A(kind="look", looks_for="a sword", summary="looks"))
names = [i.name for i in crafting.stock_items(store.load_npc("p4"))]
check("goods on sale are read from today's shelf, laid out if it was not: a line may walk in and look", names and re.search(r"sold here[^|]*\(by the smith", event), (names[:3], event[-1500:]))
ws.present = with_smith

g.close()
print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
