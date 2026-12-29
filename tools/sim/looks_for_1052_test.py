"""(f1052) A look for a particular thing is answered from what the game holds. In a night's play a player looked for their food outside
their door, and the narrator, told only to answer what they looked for, put a tray there that no record held. The class is any look that
is for something: a parcel, a horse, a person, a dropped knife. With data/rules/interpret.yaml look_names_sought on, the reader puts what
is looked for in a slot of its own (`looks_for`), and the look's brief hands the narrator what the game holds for this character here
(engine/sought.py), with one rule for the rest. The engine matches the slot to no thing: the narrator says what is one
of these. Only a person's name that is the whole of it is looked up, as a search does. Held here:
- the key is on (measured 2026-12-26), and off is byte for byte as before: the reader's texts, the schemas, the whole request, a look's brief;
- each set of the keys has its own text, made by one function; the slot is offered to a step that can be a look and to no other;
- the brief lists what lies here, what is sold and by whom, what is theirs, who travels with them, what is made for them, their mounts,
  each place's and each character's own; an empty list is left out; what only the acting one can be asked is not told for another;
- a thing hidden here and a person whose name is not known are told by no word of the lists; the slot rolls for no matter's find;
- to the audit a second reading that fills an empty slot is another reading, one that only words it otherwise is not.
Run: python tools/sim/looks_for_1052_test.py"""
import dataclasses
import hashlib
import itertools
import json
import re
import sys
from pathlib import Path
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 6)
simlib.install(stub)
shown = simlib.quiet_console()
import config
config.AUDIT_ENABLED = False                          # the reading is the plan the stub hands over
from core.models import Companion
from engine import actions, candidates, combat, data_check, intent_audit as ia, inventory as inv, items, matters, objects, regard
from llm import contracts
from llm.contracts import ActionIntent as A
from npc.models import NPC
from scenes import world_prompts as wp
from scenes.world import WorldScene

bad = []
def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok: bad.append(n)


KEY, OTHER = "look_names_sought", "forage_seek_told"
SHIPPED = candidates.I.get(KEY, "absent")
digest = lambda s: hashlib.sha256(s.encode("utf-8")).hexdigest()[:16]
TODAY = {(False, False): "2f5c3069d4210c8c", (False, True): "d96a4070ca6c3818",       # (encounter, forage's key): the texts main wrote before f1052
         (True, False): "1fea3c22231411a1", (True, True): "c7696e908c3f8ab8"}
TODAY_SCHEMA = {"ActionPlan": "4502ee504a72c996", "EncounterPlan": "62b23ebf53fca2b4"}


class keyed:
    """Keys set for a block, and put back as they were (absent stays absent)."""
    def __init__(self, on, forage=None):
        self.set = {KEY: on, **({OTHER: forage} if forage is not None else {})}

    def __enter__(self):
        self.was = {k: (k in candidates.I, candidates.I.get(k)) for k in self.set}
        candidates.I.update(self.set)

    def __exit__(self, *a):
        for k, (had, v) in self.was.items():
            candidates.I.__setitem__(k, v) if had else candidates.I.pop(k, None)


check("the key is on, in the data file", SHIPPED is True
      and "\nlook_names_sought: true" in Path("data/rules/interpret.yaml").read_text(encoding="utf-8"), SHIPPED)


# ---- what the reader is told
def system(enc, forage, sought):
    with keyed(sought, forage):
        return wp.interpret_system(encounter=enc)


for enc, forage in itertools.product((False, True), repeat=2):
    name = f"{'the encounter reader' if enc else 'the reader'}, forage's key {'on' if forage else 'off'}"
    off, on = system(enc, forage, False), system(enc, forage, True)
    check(f"{name}: with the key off its text is what it was, byte for byte", digest(off) == TODAY[enc, forage], digest(off))
    was, now = off.splitlines(), on.splitlines()
    added, gone = [l for l in now if l not in was], [l for l in was if l not in now]
    entry = [l for l in added if l.startswith("looks_for: for look, ")]
    check("...on, the slot has one entry of its own, just after seek's", len(entry) == 1 and now[now.index(entry[0]) - 1].startswith("seek: "), added)
    check("...and nothing else changes: the look kind's own line says no more, so no search is drawn to it", not gone and len(added) == 1, (gone, added))
    check("...ASCII, with no dash", added and all(l.isascii() and "-" not in l for l in added), added)
    check("...the same text handed out each time", system(enc, forage, True) is on and system(enc, forage, False) is off)
for forage in (False, True):
    with keyed(True, forage):
        rows = actions.table(*actions.keys_told()) if hasattr(actions, "keys_told") else actions.ACTIONS
        p = actions.problems(WorldScene, wp.interpret_system(), rows)
        check(f"the table and the text agree, forage's key {'on' if forage else 'off'}", p == [] and "looks_for" in next(a for a in rows if a.kind == "look").fills, p)
with keyed("yes"):
    check("the startup check refuses a key that is not true or false", any(KEY in p for p in data_check.check()))
if kept := getattr(actions, "LOOK_SOUGHT", None):
    try:
        actions.LOOK_SOUGHT = dataclasses.replace(kept, fills=("no_such_field",))
        found = data_check.check()
    finally:
        actions.LOOK_SOUGHT = kept
    check("the startup check holds the look row told with the key on", any("no_such_field" in p for p in found), found[:3])
check("...and finds nothing as shipped", not any("interpret.yaml" in p or "looks_for" in p for p in data_check.check()))

# ---- the schema
asked = getattr(contracts, "reader_contract", lambda b: b)
for c in (contracts.ActionPlan, contracts.EncounterPlan):
    with keyed(False):
        check(f"{c.__name__}: the schema with the key off is what it was, byte for byte",
              asked(c) is c and digest(json.dumps(c.model_json_schema())) == TODAY_SCHEMA[c.__name__], digest(json.dumps(c.model_json_schema())))
    with keyed(True):
        made = asked(c)
        steps = {n: d["properties"] for n, d in made.model_json_schema()["$defs"].items() if "kind" in d.get("properties", {})}
    holds = {n: "looks_for" in p for n, p in steps.items()}
    check("...on, the slot is offered to every step that can be a look, and to no other",
          holds == {n: "look" in p["kind"].get("enum", ()) for n, p in steps.items()} and any(holds.values()), holds)
    check("...under the same title, to the same plan", made.model_json_schema()["title"] == c.__name__ and issubclass(made, c))
    left = made.model_json_schema()
    for d in left["$defs"].values():
        d.get("properties", {}).pop("looks_for", None)
    check("...and nothing else of it changes", json.dumps(left) == json.dumps(c.model_json_schema()))

# ---- a game: the inn, its keeper, a look
g = simlib.campaign("looks_for_1052", seed=6, location="tilted_plough")
ws, store = g.scene, g.store
ws.enter("tilted_plough")
keeper = next(n for n in ws.present if n.role == "innkeeper")
REQ, TOLD = [], []
real_plan, real_enc, real_told = stub.a_ActionPlan, stub.a_EncounterPlan, stub.a_Narration


def reader(real):
    def answer(u, k):
        REQ.append((k["format"].get("title"), next((m["content"] for m in k["messages"] if m["role"] == "system"), ""), u, json.dumps(k["format"])))
        return real(u, k)
    return answer


stub.a_ActionPlan, stub.a_EncounterPlan = reader(real_plan), reader(real_enc)
stub.a_Narration = lambda u, k: (TOLD.append(u), real_told(u, k))[1]
NIGHT = "I look for my food outside my door."


def look(thing: str, line: str = NIGHT, on=True, **more) -> str:
    """A typed look, read with this slot: the event the narrator is told."""
    TOLD.clear()
    stub.plan = [{"kind": "look", **({"looks_for": thing} if thing else {}), "summary": "looks", **more}]
    with keyed(on):
        ws.turn(line)
    m = re.search(r"^GAME EVENT: (.*?)(?=^RECENT NARRATION:)", TOLD[-1], re.M | re.S) if TOLD else None
    return m.group(1).split("\nPLAYER'S WORDS")[0] if m else ""


try:
    from engine import sought
except ImportError:
    sought = None


def holds(of: str = "") -> dict:
    """The lists the module gives for a character, by name."""
    return sought.held(ws, of or ws.acting) if sought else {}


class at:
    """Standing somewhere else, with these people there."""
    def __init__(self, place, *people):
        self.to = place, list(people)

    def __enter__(self):
        self.was = ws.player.location, ws.present
        ws.player.location, ws.present = self.to

    def __exit__(self, *a):
        ws.player.location, ws.present = self.was


c = ws.player.character
c.inventory.clear()
c.equipment.clear()
store.save_player(ws.player)

# the night's line
plain = look("", on=False)
got = look("my food")
check("the night's line: the brief is the one before, and after it what is looked for and what the game holds",
      got.startswith(plain) and "They look for, or at: my food. What the game holds here: " in got, got)
check("...a hot meal is sold here, by whom, and not theirs", re.search(r"sold here, not theirs unless they buy it: [^:]*a hot meal[^:]* \(by "
      + re.escape(keeper.label(ws.acting)), got), got)
RULE = getattr(wp, "LOOK_FOR", "").split("{held}")[-1]
check("...then the one rule: one of these or what the place shows is answered from, an ordinary bit may be described, the rest is not in sight",
      RULE and got.endswith(RULE) and all(w in RULE for w in ("If it is one of these", "by whatever name", "ordinary, worthless bit", "not in sight",
                                                             "never that it does not exist", "do not say why", "no longer there")), got)
check("...the words told are ASCII with no dash", RULE and all(s.isascii() and "-" not in s for s in (wp.LOOK_FOR, *wp.LOOK_HELD.values())))
check("an empty slot: the brief as it was, byte for byte", look("") == plain)
check("...and with the key off a reading that holds the slot changes nothing", look("my food", on=False) == plain)
got = {t: look(t) for t in ("a pint", "the landlord", "a tray of roast swan")}
rest = {t: e.split("What the game holds here: ")[-1] for t, e in got.items()}
check("the slot chooses nothing: whatever is named, the lists are the same, and are the narrator's to match", len(set(rest.values())) == 1 and "ale" in rest["a pint"], got)

# what lies here, by place
rope = store.load_place("tilted_plough")
inv.leave_on_ground(rope, inv.make_good("rope"), ws.minutes)
store.save_place(rope)
knife = objects.make(store, "tilted_plough", "a small knife", "A plain table knife.", minute=ws.minutes)
check("what lies here is told, the game's goods and the place's things", holds().get("lying", "") == "rope; the small knife"
      and "lying or standing here: rope; the small knife" in look("my gloves"), holds())
c.coins = 0
store.save_player(ws.player)
with at("trading_square"):
    check("...and not from another place, which holds its own", "small knife" not in str(holds()) and "a hot meal" not in str(holds()), holds())
    got = holds().get("ways", "")
    check("...the places next to it and the ways out, by the names the reader is given", all(w in got for w in ("the Tilted Plough (inn)", "the temple of Parth (temple)", "the Salt Road (a road out of Parth, southeast)"))
          and "a walk away: " in look("the inn") and "the trading square" not in got, got)
    check("...a neighbouring town the character has neither seen nor heard of is not named", "Redstone" not in got and "Willowmead" not in got, got)
    ws.player.heard = [*ws.player.heard, "redstone"]
    check("......and one they have heard of is", "Redstone" in holds().get("ways", "") and "Willowmead" not in holds().get("ways", ""), holds().get("ways"))
    ws.player.heard = [h for h in ws.player.heard if h != "redstone"]
    ws.player.delve = {"dungeon": "x", "floor": 0, "chamber": 0, "rest": False}
    check("...none of it underground", holds().get("ways") is None, holds())
    ws.player.delve = None
real, sought.held = sought.held, lambda *a, **k: {}
check("...where there is nothing at all, that is what is told", "What the game holds here: nothing." in sought.brief(ws, ws.acting, "a well", wp.LOOK_FOR, wp.LOOK_HELD))
sought.held = real
with at("eldervale"):
    stock = [m["name"] for m, _ in ws.stable_stock("eldervale")]
    check("the mounts a city's stable sells are told, where they are sold, and as not in sight", stock and all(n in holds().get("stable", "") for n in stock)
          and "at the stable in Eldervale" in holds().get("stable", "") and "not in sight from here: " in look("a horse to buy"), (stock, holds()))
    check("...and not among what lies or is sold here", not any(n in holds().get(k, "") for n in stock for k in ("lying", "sold")), holds())
check("...and nowhere else", "stable" not in holds(), holds())
objects.change(store, knife, "hidden", ws.minutes, "hidden by the player")
check("a thing hidden here is in no list", sought and holds() and "small knife" not in str(holds()), holds())
store.delete_entity(knife.ref)
rope.ground = []
rope.bodies = [{"creature": "boar", "name": "boar", "level": 1, "category": "beast", "minute": ws.minutes, "carried": [], "asked": False}] * 2
rope.locks = [{"id": "l1", "name": "the iron strongbox", "quality": "plain", "owner": "", "state": "locked", "jam": 0, "change_day": -1}]
store.save_place(rope)
check("...nor is what was killed here left out; a lock this character has not been told of is not told", holds().get("lying") == "boar (dead)"
      and "strongbox" not in str(holds()), holds())
ws.lock_told(ws.lock_by_id("l1"))
check("...and one they have been told of is, shut", holds().get("lying") == "boar (dead); the iron strongbox (locked)", holds())
ws.open_lock(ws.lock_by_id("l1"), "hand")
check("......and open, once it is", "the iron strongbox (open)" in look("the strongbox"), holds())
from engine import locks
check("......to them, and to no other", locks.known(ws.lock_by_id("l1"), ws.acting) and not locks.known(ws.lock_by_id("l1"), "someone_else"))
rope.bodies, rope.locks = [], []
store.save_place(rope)

# theirs
c.inventory[:] = [items.make("longsword"), inv.make_good("trail_ration", 2)]
c.equipment["body"] = items.make("shortbow")
c.coins = 50
store.save_player(ws.player)
got = holds()
check("what they have with them: the pack, what they wear, their purse", all(w in got.get("theirs", "") for w in ("longsword", "trail ration x2", items.display_name(c.equipment["body"]), "purse")), got)
ws.player.stash = [items.make("shortbow")]
check("...the item box, where one is in reach", "shortbow" in holds().get("box", ""), holds())
with at("greywood"):
    check("...and not where none is", "box" not in holds(), holds())
    herbs = {g.name for g in inv.GOODS.values() if "forest" in g.grows_in}
    wild = lambda thing: sought.held(ws, ws.acting, thing).get("wild", "")
    check("a plant looked for where it grows is told, as not in sight and had by foraging; plants at large, all that grow here",
          wild("some silverleaf") == "silverleaf" and herbs and set(wild("healing herbs").split("; ")) == herbs
          and "grow in country like this, not in sight from here: found only by foraging: silverleaf" in look("silverleaf"), look("silverleaf"))
    check("...and a look for anything else is told no plant", not wild("the wood") and not wild("my knife") and "silverleaf" not in look("the wood"), look("the wood"))
check("...nor is one told in a town, or indoors", not wild("silverleaf"), wild("silverleaf"))
ws.player.stash = []
ws.player.commissions = [{"npc": keeper.id, "npc_name": "the smith", "item": items.make("shortbow").model_dump(), "ready": 10 ** 9}]
check("...a thing being made for them, and by whom", "shortbow (by the smith)" in holds().get("made", "") and "ready" not in holds(), holds())
ws.player.commissions = [{**ws.player.commissions[0], "ready": ws.minutes}, {**ws.player.commissions[0], "item": items.make("longsword").model_dump()}]
check("......and one that is finished, to be fetched from them, apart from the other", "shortbow (from the smith)" in holds().get("ready", "") and "longsword (by the smith)" in holds().get("made", "")
      and "shortbow" not in holds().get("made", "") and "finished for them, to be fetched: " in look("my bow"), holds())
ws.player.commissions = []
ws.player.mounts, ws.player.mount = [{"id": "palfrey", "name": "a gentle palfrey", "speed": 0.2, "stamina": 0.25}], "palfrey"
check("...their mount, from inside an inn: not in sight from here", "a gentle palfrey" in holds().get("mounts", "") and "palfrey" not in holds().get("theirs", ""), holds())
with at("trading_square"):
    check("......under the sky and ridden, with them", "a gentle palfrey" in holds().get("theirs", "") and "mounts" not in holds(), holds())
    ws.player.mount = ""
    check("......gone on foot, out of sight again", "a gentle palfrey" in holds().get("mounts", ""), holds())
ws.player.mounts = []
c.companions = [Companion(id="ash", name="Ash", creature="wolf", description="A lean grey wolf.", source="tamed")]
hire = {"id": "h9", "name": "Brann Holt", "role": "fighter", "level": 3, "active": True, "permanent": True}
ws.player.party.append(hire)
namesake = NPC(id="p9", name="Brann Oakes", people="human", role="smith", gender="male", location="trading_square")
store.save_npc(namesake)
regard.own(namesake, ws.acting).name_known = True
store.save_npc(namesake)
check("...one who travels with them is not taken for a namesake elsewhere", not sought.someone(ws, ws.acting, "Brann") and "Brann Holt (fighter)" in look("Brann")
      and sought.someone(ws, ws.acting, "Brann Oakes"), look("Brann"))
ws.player.party.remove(hire)
check("......who is looked for by the name once they are gone", sought.someone(ws, ws.acting, "Brann"))
ws.player.party.append(hire)
namesake.gone = True
store.save_npc(namesake)
check("...and who travels with them", "Ash (wolf)" in holds().get("with", "") and "Brann Holt (fighter)" in holds().get("with", ""), holds())
ws.player.party.remove(hire)
c.companions = []

# a stranger's name, a matter's thing
server, cook = (next(n for n in ws.present if n.role == r) for r in ("server", "cook"))
known = lambda who=server: regard.of(next(n for n in ws.present if n.id == who.id), ws.acting).name_known
first_name = lambda n: n.name.split()[0]
plainly = lambda got, thing: f"They look for, or at: {thing}. What the game holds here" in got and "finds them here" not in got
for thing in (f"{server.name} and {cook.name}", f"{server.name}'s cart", f"a {first_name(server).lower()} stick"):
    got = look(thing)
    check(f"a stranger's name among other words ({thing}): the look is told as any look, and nobody is named or pointed out", plainly(got, thing)
          and not known() and not known(cook) and got.count(server.name) == thing.count(server.name), got)
was_named, server.name = server.name, "Yarrow Webb"
store.save_npc(server)
check("a plant looked for is not a stranger of that name", plainly(look("yarrow"), "yarrow") and not known(), look("yarrow"))
check("...who is still looked for by their whole name", sought.someone(ws, ws.acting, "Yarrow Webb"))
server.name = was_named
store.save_npc(server)
pointed = look(server.name)
check("a person here looked for by a name the character does not know: pointed out as a search does it, and known by it from then",
      "finds them here" in pointed and "What the game holds here" not in pointed and known(), pointed)
check("...and one who stands here under a name they know is looked at as anyone is", plainly(look(server.name), server.name))
sorrel = NPC(id="p2", name="Sorrel Vance", people="human", role="smith", gender="female", location="trading_square")
store.save_npc(sorrel)
notes = lambda: [t for k, t in shown if k == "note" and "Sorrel" in t]
shown.clear()
check("someone named who is elsewhere: nothing of them is told while they are not known", plainly(look("Sorrel Vance"), "Sorrel Vance") and not notes(), notes())
regard.own(sorrel, ws.acting).name_known = True
store.save_npc(sorrel)
shown.clear()
check("...and where they are to be found once they are, as a search says it", look("Sorrel Vance") == "" and [ws.where_name("trading_square") in t for t in notes()] == [True], notes())
stub.plan = [{"kind": "look", "looks_for": "Sorrel Vance", "summary": "looks"}, {"kind": "wait", "summary": "waits"}]
with keyed(True):
    ws.turn("I look for Sorrel Vance and wait a while.")
check("...and what the line did after the look is still done, as after any look", ws.ran == ["look", "wait"], ws.ran)
from engine import mercy
real_sleepers, mercy.sleepers = mercy.sleepers, lambda *a: {"fighter:7": {"name": "Sorrel Vance", "bound_npc": "p2", "place": "tilted_plough", "depth": None}}
shown.clear()
check("...one who lies here senseless is never said to be elsewhere", plainly(look("Sorrel Vance"), "Sorrel Vance") and not notes(), notes())
mercy.sleepers = real_sleepers
sorrel.gone = "dead"
store.save_npc(sorrel)
shown.clear()
check("...nor are the dead", plainly(look("Sorrel Vance"), "Sorrel Vance") and not notes(), notes())
asked_, real_find = [], matters.try_find
matters.try_find = lambda *a, **k: asked_.append(a) or False
look("the missing ring")
check("the slot rolls for no matter's find", not asked_)
look("", seek="the ring")
check("...as a filled seek does, today's way", len(asked_) == 1, asked_)
matters.try_find = real_find

# two characters in one place
first, serve = ws.player, ws.player_of
second = first.model_copy(deep=True)
second.character.id = "c2"
second.character.equipment.clear()
second.character.inventory[:] = [inv.make_good("rope")]
second.stash, first.stash = [items.make("shortbow")], [items.make("shortbow")]
ws.player_of = lambda who: second if who == "c2" else serve(who)
try:
    mine, other = holds(), holds("c2")
finally:
    ws.player_of = serve
    first.stash = []
check("two characters: each one's own things are listed for them alone", "longsword" in mine.get("theirs", "") and "rope" not in mine.get("theirs", "")
      and "rope" in other.get("theirs", "") and "longsword" not in other.get("theirs", ""), (mine, other))
check("...and what can only be asked for the acting one is not told for the other", "box" in mine and "box" not in other, (mine, other))
c.inventory.clear()
c.equipment.clear()

# ---- the whole request, and a group in view
def request(line, *keys):
    REQ.clear()
    stub.plan = [{"kind": "look"}]
    with keyed(*keys):
        ws.interpret(line)
    return REQ[0]


wolf = ws.world.bestiary["wolf"]
for enc in (False, True):
    ws.wildlife = (wolf, [combat.fighter_from_creature(wolf, 3, "normal", "e1", wolf.name, "near")]) if enc else None
    off, on = request("I look for my food.", False), request("I look for my food.", True)
    check(f"{'a group in view' if enc else 'the plain reader'}: off, the request holds no word of the slot", not any("looks_for" in part for part in off), off[0])
    check("...on, the player's part is the same; the text and the schema ask for the slot", on[2] == off[2] and on[1].startswith(system(enc, False, True))
          and off[1].startswith(system(enc, False, False)) and '"looks_for"' in on[3], on[0])
got = look("wolves")
check("...and a look read with a group in view keeps its slot", REQ[-1][0] == "EncounterPlan" and "They look for, or at: wolves." in got and "wolf" in TOLD[-1].split("IN VIEW")[-1][:80].lower(), got)
ws.wildlife = None

# ---- the audit's repeat check
class Asked:
    """An audit whose compare says no, with this second reading."""
    def __init__(self, second):
        self.second = second

    def meaning(self, *a):
        return "they look for a knife"

    def compare(self, *a):
        return False, "it does not say what they look for"

    def propose(self, *a):
        return list(self.second)


def adopted(first, second):
    other = A(kind="other", summary="hums a tune")
    res = ia.audit("I hum a tune and look for my knife", [first, other], ia.Situation(), Asked([second, other]))
    return res.status, getattr(res.plan[0], "looks_for", None)


bare_, knife_, vague_, horse_ = (A(kind="look", summary="looks about", **({"looks_for": w} if w else {})) for w in ("", "my knife", "knife", "my horse"))
check("the audit: a second reading that fills the empty slot is another, and is the one that runs", adopted(bare_, knife_) == ("changed", "my knife"), adopted(bare_, knife_))
check("...one that only words it otherwise is the first again", adopted(knife_, vague_) == ("repeated", "my knife"), adopted(knife_, vague_))
check("...two things looked for in one line are two looks, the same look twice is one", len(ia.fix([knife_, horse_])) == 2
      and len(ia.fix([knife_, knife_.model_copy()])) == 1 and len(ia.fix([bare_, bare_.model_copy()])) == 1)
check("...and the plan is described to it as before", ia.describe([knife_], ia.Situation()) == ia.describe([bare_], ia.Situation()))

# ---- the reading corpus's arm
import inspect
from tools import interp_eval
check("tools/interp_eval.py sets the key for a run", "look_sought" in inspect.signature(interp_eval.evaluate).parameters)

g.close()
print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
