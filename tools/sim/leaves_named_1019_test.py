"""(f1019) A small thing a ruling says they take up by its name alone (engine/act.py _take_up): the one lying here when there is one, never a
thing the game counts or already knows, else one made here and carried. Each check is named by the fault it catches, through the real
turn, and again on a second character's line.
Run: python tools/sim/leaves_named_1019_test.py"""
import json
import sys
from unittest.mock import patch

sys.path.insert(0, ".")
sys.path.insert(0, "tools/sim")
from leaves_stage_1002 import KEY, PLACE, SECOND, Room, check, finish, leave, ruling
from core.models import Item
from engine import act, act_outcome, inventory, objects, presence

room = Room("leaves_named_1019")
ws = room.ws
TELL = act.A["leaves"]["telling"]
said = lambda t: " ".join(t.told)
ref = lambda who: who or ws.acting
things = lambda: {e.ref: (e.name, e.state, e.owner) for e in room.store.find_entities(kind="object")}
fact = lambda words: next((f for f in room.facts() if words in f.data["what"]), None)


def not_taken(t):
    head = TELL["not_taken"].split("(")[0]
    return said(t).partition(head)[2].partition("): ")[2].partition(". ")[0] if head in said(t) else ""


def carried(who, word):
    return [e for e in objects.carried(room.store, ref(who)) if word in e.name]


def lay(name):
    thing, op = room.inside(lambda w: objects.make(w.store, PLACE, name, "It is plain.", "authored", w.minutes))
    assert op.state == "committed", op.failure
    return thing


def set_down(w, lot):
    spot = w.store.load_place(PLACE)
    inventory.leave_on_ground(spot, lot, w.minutes)
    w.store.save_place(spot)


with KEY():
    for who, other, name, word in (("", SECOND, "a grey pebble", "pebble"), (SECOND, "", "a tuft of fleece", "fleece")):
        # ---------- 1. made, and theirs
        before = things()
        room.say(f"I try to palm {name}.", ruling("cost", takes=[(name,)]), who=who, roll="failure")
        check(f"a failed roll makes {name}", things() == before, things())
        room.say(f"Could I pocket {name}?", ruling(doing=act.ASKS, takes=[(name,)]), who=who)
        check("...or a question does", things() == before, things())
        with patch.object(act_outcome, "tell", side_effect=RuntimeError("the telling failed")):
            t = room.say(f"I start to pocket {name}.", ruling(takes=[(name,)]), who=who)
        check("...or an act that fails keeps it, or its words on the place", "rolled_back" in t.states and things() == before
              and not any(word in m for m in room.store.load_place(PLACE).marks), (t.states, things()))
        t = room.say(f"I pocket {name}.", ruling(takes=[(name,)]), who=who)
        mine = carried(who, word)
        check(f"{name}, taken by its name, stays nowhere", len(mine) == 1 and mine[0].data["made_by"] == "ruled" and not carried(other, word), (things(), t.failures))
        check("...the page or the telling has no receipt of it, or it is told as not taken", any(x.startswith("Now in hand: ") and word in x for x in t.shown)
              and "The player picked up" in said(t) and not not_taken(t), (t.shown, t.told))
        check("...or its telling has a hole where what it is would stand", "is here: ." not in said(t) and "is here:  " not in said(t), said(t)[-600:])
        t = room.say("I look about me.", ruling(), who=who)
        theirs = lambda t: t.asked[0].request.partition("YOUR THINGS (")[2].partition("STANDING (")[0]
        check("...the next ruling is not shown it among their things", word in theirs(t), theirs(t))
        check("...or the place keeps its words", not any(word in m for m in room.store.load_place(PLACE).marks), room.store.load_place(PLACE).marks)
        room.reopen()
        check("...or a save and a load lose it", [e.ref for e in carried(who, word)] == [mine[0].ref] and word in room.seen_by(who).block() and room.sound() == [],
              (things(), room.sound()))
        LEFT = f"The {name.split(' ', 1)[1]} lies on the sill, set by {who or 'the first'}."
        room.say(f"I leave the {word} on the sill.", ruling(works="You set it there.", leaves=[leave("here", LEFT, [word])]), who=who)
        e = room.store.load_entity(mine[0].ref)
        check("...it cannot be left somewhere", fact(LEFT) is not None and (e.state, e.owner) == ("kept", fact(LEFT).ref) and room.sound() == [], (e, room.sound()))

        # ---------- 2. never a second of what is there
        jug = lay(f"a {'chipped' if who else 'pewter'} jug")
        t = room.say("I take the jug.", ruling(takes=[("the jug",)]), who=who)
        check("a name that names a thing lying here makes a second one", (things()[jug.ref][1:]) == ("carried", ref(who)) and len([x for x in things().values() if "jug" in x[0]]) == 1
              and not not_taken(t), (things(), t.told))
        t = room.say("I take the jug, that very jug.", ruling(takes=[("the jug",)]), who=who)
        check("...or one they hold already does", len([x for x in things().values() if "jug" in x[0]]) == 1 and "the jug" in not_taken(t), (things(), t.told))
        room.inside(lambda w: objects.change(w.store, w.store.load_entity(jug.ref), "gone", w.minutes, "tidied"), who)
        crock = lay(f"a {'brown' if who else 'white'} crock")
        KEEP = f"The crock stands in the niche, by {who or 'the first'}."
        room.say("I stand the crock in the niche.", ruling(leaves=[leave("here", KEEP, puts="crock")]), who=who)
        n = len(things())
        t = room.say("I take a crock.", ruling(takes=[("a crock",)]), who=who)
        check("...or one a fact here holds does", len(things()) == n and "a crock" in not_taken(t), (things(), t.told))
        owned, _ = room.inside(lambda w: objects.make(w.store, PLACE, f"a {'red' if who else 'blue'} scarf", "Fine wool.", "authored", w.minutes, owner=ref(other)))
        t = room.say("I take a scarf.", ruling(takes=[("a scarf",)]), who=who)
        check("...or someone's own is taken by its name, or a twin made of it", things()[owned.ref][1:] == ("here", ref(other)) and "a scarf" in not_taken(t)
              and len([x for x in things().values() if "scarf" in x[0]]) == 1, (things(), t.told))
        room.inside(lambda w: objects.change(w.store, w.store.load_entity(owned.ref), "gone", w.minutes, "tidied"))

        # ---------- 3. never what the game counts
        for counted in ("a torch", "a longsword", "a ruby", "two silver coins", "a fat purse"):
            before, pack, coins = things(), [i.uid for i in room.character(who).inventory], room.character(who).coins
            t = room.say(f"I pocket {counted}.", ruling(takes=[(counted,)]), who=who)
            check(f"{counted}, by its name, is made", things() == before and [i.uid for i in room.character(who).inventory] == pack and room.character(who).coins == coins
                  and counted in not_taken(t), (things(), t.told))

        # ---------- 3b. what lies on the ground is that very thing, whole, whatever it is called
        room.inside(lambda w: w.advance((12 * 60 - w.minutes) % 1440), who)                      # noon, when people are about
        for call, base, title, n in (("the Widow's Kiss", "dagger", "Widow's Kiss", 1), ("a shortsword", "shortsword", "shortsword", 1), ("some venison", "", "", 3)):
            uid = f"{base or 'MEAT'}{who or 'first'}"
            lot = Item(uid=uid, base=base, name=title) if base else inventory.make_good("venison", n).model_copy(update={"uid": uid})
            room.inside(lambda w: set_down(w, lot))
            before = things()
            t = room.say(f"I take {call}.", ruling(takes=[(call,)]), who=who)
            pack = room.character(who).inventory
            check(f"{call}, lying on the ground, is made again, or stays", things() == before and "ground" not in room.where(uid) and room.sound() == []
                  and any((i.name == title if base else i.good == "venison") and i.base == lot.base and i.quantity == n for i in pack) and not not_taken(t), (room.where(uid), things(), t.shown, t.told))
            room.inside(lambda w: [w.player_of(w.acting).character.inventory.remove(i) for i in list(w.player_of(w.acting).character.inventory)
                                   if i.name in ("Widow's Kiss", "shortsword") or i.good == "venison"], who)
        room.inside(lambda w: set_down(w, Item(uid=f"CLOAK{who}", base="dagger", name="grey dagger")))
        t = room.say("I pocket a grey button.", ruling(takes=[("a grey button",)]), who=who)
        check("a word shared with a thing on the ground takes that thing", room.where(f"CLOAK{who}") == ["ground"] and len(carried(who, "button")) == 1, (room.where(f"CLOAK{who}"), t.told))
        room.inside(lambda w: [objects.change(w.store, e, "gone", w.minutes, "tidied") for e in objects.carried(w.store, w.acting)], who)

        # ---------- 3c. never a person, their things, what no one can lift, or nothing at all
        keeper = presence.people_for(room.scenes[who], ref(who))[0]
        trade, other_name = keeper.role.replace("_", " "), room.character(other).name
        for call in (other_name, f"{other_name.split()[0]}'s hat", keeper.name, f"the {trade}", f"the {trade}'s ledger", f"{keeper.name}'s ring", f"the keys of {keeper.name}",
                     "a boulder", "the wall", "two", "...", "a few"):
            before, marks = things(), room.store.load_place(PLACE).marks
            t = room.say(f"I pocket {call}.", ruling(takes=[(call,)]), who=who)
            check(f"'{call}' is made", things() == before and room.store.load_place(PLACE).marks == marks and call.rstrip(".") in not_taken(t) + "..." and TELL["not_taken"].split("(")[0]
                  in said(t), (set(things()) - set(before), t.told, t.failures))
        for call, word in (("a cook pot", "pot"), ("a button of horn", "button")):
            room.say(f"I pocket {call}.", ruling(takes=[(call,)]), who=who)
            check(f"{call}, which is nobody's, is refused", len(carried(who, word)) == 1, things())
        room.inside(lambda w: [objects.change(w.store, e, "gone", w.minutes, "tidied") for e in objects.carried(w.store, w.acting)], who)

        # ---------- 3d. no mark on the place for what is carried off at once
        def twelve(w):
            spot = w.store.load_place(PLACE)
            spot.marks = [f"mark {i}" for i in range(12)]
            w.store.save_place(spot)
        room.inside(twelve)
        t = room.say("I pocket a bent pin.", ruling(takes=[("a bent pin",)]), who=who)
        check("a pin pocketed costs the place its oldest mark", room.store.load_place(PLACE).marks == [f"mark {i}" for i in range(12)] and len(carried(who, "pin")) == 1
              and not any("Remembered here" in x for x in t.shown), (room.store.load_place(PLACE).marks, t.shown))
        room.inside(lambda w: [objects.change(w.store, e, "gone", w.minutes, "tidied") for e in objects.carried(w.store, w.acting)], who)

        # ---------- 4. hands full
        for x in ("cork", "thimble", "button", "feather"):
            room.say(f"I pocket a {x}.", ruling(takes=[(f"a {x}",)]), who=who)
        t = room.say("I pocket a walnut shell.", ruling(takes=[("a walnut shell",)]), who=who)
        shell = [x for x in things().values() if "walnut" in x[0]]
        check("full hands take one more, or it is nowhere, or nobody says so", shell and shell[0][1:] == ("here", "") and "a walnut shell" in not_taken(t), (shell, t.told))
        room.inside(lambda w: [objects.change(w.store, e, "gone", w.minutes, "tidied") for e in objects.carried(w.store, w.acting)
                               + [e for e in objects.here(w.store, PLACE) if "walnut" in e.name]], who)
        for i in range(objects.O["per_place"] + 3):
            room.inside(lambda w: objects.make(w.store, PLACE, f"a shard number {chr(97 + i)}", "", "ruled", w.minutes), who)
        t = room.say("I pocket an acorn.", ruling(takes=[("an acorn",)]), who=who)
        loose = [e for e in room.store.find_entities(kind="object", state=objects.LYING, place=PLACE) if not e.owner and e.data["made_by"] != "authored"]
        check("the place's cap does not bound what is made", len(loose) <= objects.O["per_place"] and len(carried(who, "acorn")) == 1, len(loose))
        room.inside(lambda w: [objects.change(w.store, e, "gone", w.minutes, "tidied") for e in objects.carried(w.store, w.acting) + loose], who)
    check("something is doubled or lost by the end", room.sound() == [], room.sound())

before = things()
t = room.say("I pocket a grey pebble.")
check("with the key off a thing is made of a name", set(things()) <= set(before) and t.asked and all('"takes"' not in json.dumps(a.schema) for a in t.asked), (set(things()) - set(before), len(t.asked)))
finish()
