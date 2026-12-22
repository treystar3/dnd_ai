"""(f1017) What an act takes up and where it ends (engine/act.py BESIDE): a loose thing its ruling says they carry off comes to them by the
mover, under a pick-up's own rules, and the part it says they end at is the part they stand at. Each check is named by the fault it
catches, through the real turn, and again on a second character's line.
Run: python tools/sim/leaves_goes_1016_test.py"""
import sys
from unittest.mock import patch

sys.path.insert(0, ".")
sys.path.insert(0, "tools/sim")
from leaves_stage_1002 import KEY, PLACE, SECOND, Room, check, finish, leave, ruling
from engine import act, act_outcome, entities, features, lasting, objects, presence, situation_parts

room = Room("leaves_goes_1016")
ws = room.ws
TELL = act.A["leaves"]["telling"]
ASKS = "only asks or plans"
BOTH = (("", SECOND), (SECOND, ""))
said = lambda t: " ".join(t.told)
me = lambda who: room.scenes[who].player_of(room.scenes[who].acting)
ref = lambda who: who or ws.acting


def named(t, line):
    """What one of the engine's lines names, "" when it was not told."""
    head = TELL[line].split("(")[0]
    return said(t).partition(head)[2].partition("): ")[2].partition(". ")[0] if head in said(t) else ""


def lay(name, what="It has seen better days.", **k):
    thing, op = room.inside(lambda w: objects.make(w.store, PLACE, name, what, "authored", w.minutes, **k))
    assert op.state == "committed", op.failure
    return thing


def state(thing):
    e = room.store.load_entity(thing.ref)
    return (e.state, e.owner) if e is not None else ("gone", "")


def at(who, part=None):
    """Where they stand; with a part, they are stood there first."""
    if part is not None:
        room.inside(lambda w: setattr(w.player_of(w.acting), "spot", part.ref), who)
    return me(who).spot


def fact(words):
    return next((f for f in room.facts() if words in f.data["what"]), None)


def drop(thing, who):
    room.inside(lambda w: objects.drop(w.store, room.store.load_entity(thing.ref), PLACE, w.minutes), who)


with KEY():
    # ---------- 1. a loose thing taken along
    for (who, other), name in zip(BOTH, ("a brass bell", "a horn cup")):
        thing, word = lay(name), name.split()[-1]
        with patch.object(act_outcome, "tell", side_effect=RuntimeError("the telling failed")):
            t = room.say(f"I start to slip the {word} into my sleeve.", ruling(takes=[word], ends_at="the corner table"), who=who)
        check("an act that fails keeps what it took, or where it went", "rolled_back" in t.states and state(thing) == ("here", "") and at(who) != room.table.ref,
              (t.states, state(thing), at(who)))
        t = room.say(f"I try to palm the {word}.", ruling("cost", takes=[word]), who=who, roll="failure")
        check(f"a failure takes the {word}", state(thing) == ("here", ""), state(thing))
        t = room.say(f"Could I palm the {word}?", ruling(doing=ASKS, takes=[word]), who=who)
        check("...or a question does", state(thing) == ("here", ""), state(thing))
        LIT = f"The {word} is chalked with a cross."
        t = room.say(f"I chalk the {word} and pocket it.", ruling("cost", takes=[word], leaves=[leave(word, LIT)]), who=who, roll="partial")
        check(f"a {word} the ruling takes stays on the ground", state(thing) == ("carried", ref(who)), (state(thing), t.failures))
        check("...or the page is not shown it", any(x.startswith("Now in hand: ") and word in x for x in t.shown), t.shown)
        check("...or its receipt is not in the telling, or it is told as not taken", word in said(t).partition("picked up")[2][:40]
              and not named(t, "not_taken"), t.told)
        check("...or what was said of it is told as true after it ended", fact(LIT) is None and LIT not in said(t).partition("WHAT IS TRUE FROM NOW ON")[2], t.told)
        check("...or the other has it", state(thing)[1] != ref(other) and room.sound() == [], room.sound())
        drop(thing, who)

        SET = f"The {word} stands on the sill, set by {who or 'the first'}."
        t = room.say(f"I take the {word} and stand it on the sill.", ruling(takes=[word], leaves=[leave("here", SET, puts=word)]), who=who)
        check("a thing both put and taken is taken, or told as not taken", state(thing) == ("kept", fact(SET).ref) and not named(t, "not_taken"), (state(thing), t.told))
        t = room.say("I pick a rope off the nail.", ruling(takes=[("a rope",)]), who=who)
        check("a like thing they had all along hides that nothing was taken", "a rope" in named(t, "not_taken"), t.told)
        t = room.say("I gather a few twigs.", ruling(takes=[("a handful of dry twigs",)]), who=who)
        check("a small thing by its name alone is made", "dry twigs" in named(t, "not_taken") and not [e for e in objects.carried(room.store, ref(who)) if "twig" in e.name], t.told)

    for (who, other), good in zip(BOTH, ("a coil of rope", "a torch")):
        thing, uids = lay(good), {i.uid: i.quantity for i in room.character(who).inventory}
        t = room.say(f"I take the {good.split()[-1]}.", ruling(takes=[good.removeprefix("a ")]), who=who)
        gained = sum(i.quantity for i in room.character(who).inventory) - sum(uids.values())
        check(f"{good}, one of the game's goods, is not that good in the pack", state(thing)[0] == "gone" and gained == 1 and any(x.startswith("Now in the pack: ") for x in t.shown),
              (state(thing), gained, t.shown, t.failures))

    for (who, other), name in zip(BOTH, ("a stone trough", "a sealed chest")):
        thing, word = lay(name), name.split()[-1]
        t = room.say(f"I carry off the {word}.", ruling(takes=[word]), who=who)
        check(f"the {word}, too heavy to lift, is carried off, or nobody says it was not", state(thing) == ("here", "") and word in named(t, "not_taken"), (state(thing), t.told))
        full = [lay(f"a {x} pebble") for x in ("grey", "white", "black", "brown", "green", "red", "blue", "round", "flat", "small")]
        for x in full:
            room.inside(lambda w: objects.take(w.store, w.store.load_entity(x.ref), w.acting, w.minutes), who)
        spare = lay(f"a tin {'plate' if who else 'spoon'}")
        t = room.say("I take that too.", ruling(takes=[spare.name.removeprefix("the ")]), who=who)
        check("full hands take one thing more", state(spare) == ("here", "") and spare.name.split()[-1] in named(t, "not_taken"), (state(spare), t.told))
        for e in objects.carried(room.store, ref(who)):
            if e.ref != room.whistle.ref:
                room.inside(lambda w: objects.change(w.store, w.store.load_entity(e.ref), "gone", w.minutes, "tidied"), who)

    # ---------- 2. a thing that is someone's, and one of a kind that is sold here
    for who, other in BOTH:
        keeper = next(n for n in presence.people_for(room.scenes[who], ref(who)) if any(w.kind == "item" for w in situation_parts.wares(room.store, ws.world, n))) \
            if any(w.kind == "item" for n in presence.people_for(room.scenes[who], ref(who)) for w in situation_parts.wares(room.store, ws.world, n)) else None
        check("nobody here sells a thing: the stage is not the scene the check needs", keeper is not None, [n.role for n in ws.present])
        ware = next(w for w in situation_parts.wares(room.store, ws.world, keeper) if w.kind == "item")
        own = lay(ware.name)
        room.say("I pick up what I set down.", ruling(takes=[own.name.removeprefix("the ")]), who=who)
        check(f"a loose {ware.name} is refused because someone here sells one", state(own)[0] in ("carried", "gone"), state(own))
        if state(own)[0] == "carried":
            room.inside(lambda w: objects.change(w.store, w.store.load_entity(own.ref), "gone", w.minutes, "tidied"), who)
        whose = f"npc:{keeper.id}"
        for thing in (lay(f"a {'silver' if who else 'pewter'} brooch", owner=whose), lay(f"a {'red' if who else 'blue'} shawl", owner=ref(other))):
            whose = room.store.load_entity(thing.ref).owner
            before, events, w = room.store.load_npc(keeper.id).model_dump_json(), [], type(room.scenes[who])
            with patch.object(w, "notice", lambda self, e, *a, _was=w.notice, **k: (events.append(type(e).__name__), _was(self, e, *a, **k))[1]):
                t = room.say(f"I pocket {thing.name}.", ruling("cost", takes=[thing.name.removeprefix("the ")]), who=who)
            check(f"{thing.name}, someone's own, is taken by a ruling", state(thing) == ("here", whose) and thing.name.split()[-1] in named(t, "not_taken"),
                  (state(thing), t.told, t.failures))
            check("...or a theft is recorded", events == ["Acted"] and before == room.store.load_npc(keeper.id).model_dump_json() and not any("heft" in x for x in t.shown),
                  (events, t.shown))
            word = thing.name.split()[-1]
            for hide in (False, True):
                BAR = f"The {word} is stretched across the double doors{', unseen' if hide else ''}, by {who or 'the first'}."
                t = room.say(f"I stretch the {word} across{' unseen' if hide else ''}.", ruling(leaves=[leave("the double doors", BAR, blocks=True, secret=hide, puts=word)]), who=who)
                f = fact(BAR)
                check(f"{thing.name}, someone's own, goes into a fact and is theirs no more", state(thing) == ("here", whose) and f is not None and f.data["things"] == [],
                      (state(thing), f, t.failures))
                check("...or the leave loses its force, or keeps its secrecy untold", f.data["shuts"] and not f.data["secret"] and (word in named(t, "in_plain_sight")) is hide, (f, t.told))
                room.inside(lambda w: lasting.end(w, w.acting, f), who)
            room.inside(lambda w: objects.change(w.store, w.store.load_entity(thing.ref), "gone", w.minutes, "tidied"))

    # ---------- 3. where the act ends
    for who, other in BOTH:
        at(who, room.doors), at(other, room.doors)
        t = room.say("I slip past the sleeper to the table.", ruling("cost", ends_at="the corner table"), who=who, roll="failure")
        check("a failed roll moves them", at(who) == room.doors.ref, at(who))
        minutes = room.say("I slip past the sleeper on tiptoe.", ruling("cost"), who=who, roll="partial").minutes
        t = room.say("I slip past the sleeper at last.", ruling("cost", ends_at="the corner table"), who=who, roll="partial")
        check("a slip past the sleeper leaves them where they stood", at(who) == room.table.ref and me(who).location == PLACE, (at(who), t.failures))
        check("...or is told as not reached, or not told", not named(t, "not_reached") and "now at the corner table" in said(t), t.told)
        check("...or costs minutes of its own, or a second telling", t.minutes == minutes and len(t.told) == 1, (t.minutes, minutes, len(t.told)))
        check("...or moves the other", at(other) == room.doors.ref, at(other))
        w = room.scenes[who]
        room.inside(lambda w: w.advance((12 * 60 - w.minutes) % 1440), who)                      # noon, when people are about
        cook = presence.people_for(w, ref(who))[0]
        room.inside(lambda w: w.address_person(cook), who)
        room.say("I shift my feet.", ruling(), who=who)
        check("an act that goes nowhere ends the talk", w.partner is not None and w.partner.id == cook.id, w.partner)
        room.say("I step across to the doors.", ruling(ends_at="the double doors"), who=who)
        check("a ruled walk leaves the talk open behind them", w.partner is None and w.convo == [] and at(who) == room.doors.ref, (w.partner, at(who)))
        at(who, room.table)
        t = room.say("I catch my breath.", ruling(ends_at="the corner table"), who=who)
        line = next((x for x in t.asked[0].request.splitlines() if x.startswith("WHERE THE CHARACTER STANDS")), "")
        check("the next ruling is not shown where they stand now", line.endswith("the corner table"), line)
        check("one who stands there already is told of it", not named(t, "not_reached") and "now at the corner table" not in said(t), t.told)
        t = room.say("I walk over to the doors.", ruling(ends_at="the double doors"), who=who, kind="other")
        check("they cannot come back", at(who) == room.doors.ref, at(who))

    # ---------- 4. a way that is shut
    for (who, other), name in zip(BOTH, ("a birch pole", "a fir pole")):
        at(who, room.table)
        pole = lay(name)
        BAR = f"The {name[2:]} is jammed through both door handles."
        t = room.say("I run to the doors and jam them.", ruling(ends_at="the double doors", leaves=[leave("the double doors", BAR, blocks=True, puts=name[2:])]), who=who)
        check("a way the act itself shut is walked through", at(who) == room.table.ref and fact(BAR) is not None, (at(who), t.failures))
        check("...and the narrator is not told they did not get there", "double doors" in named(t, "not_reached") and "it works" in said(t), t.told)
        at(other, room.table)
        t = room.say("I sidle over to the doors.", ruling(ends_at="the double doors"), who=other)
        check("a shut way is walked through by the next one", at(other) == room.table.ref and "double doors" in named(t, "not_reached") and BAR in said(t), (at(other), t.told))
        t = room.say("I pull it out and stand in the doorway.", ruling(gone=[BAR], ends_at="the double doors"), who=who)
        check("a way the act itself cleared stays shut", at(who) == room.doors.ref and fact(BAR) is None, (at(who), t.failures))
        HID = f"A thread is strung across the cellar door by {who or 'the first'}."
        room.inside(lambda w: lasting.leave(w, w.acting, on=room.table.ref, at="", what=HID, shuts=True, secret=True), who)
        at(other, room.doors)
        t = room.say("I go and sit by the table.", ruling(ends_at="the corner table"), who=other)
        check("one stopped by a hidden thing does not learn of it", at(other) == room.doors.ref and ref(other) in fact(HID).data["known"], (at(other), fact(HID)))
        room.inside(lambda w: lasting.end(w, w.acting, fact(HID)), who)
        with patch.object(features, "walked_to", lambda place: False):
            t = room.say("I go over to the table then.", ruling(ends_at="the corner table"), who=other)
        check("a road or a dungeon, whose walks have rules of their own, is walked by a ruling", at(other) == room.doors.ref and "corner table" in named(t, "not_reached"), (at(other), t.told))
        t = room.say("I go off to the table.", ruling(ends_at="the corner table"), who=other, kind="move", destination="the far side")
        check("a ruled walk that got there is told as moving nobody", at(other) != room.table.ref or named(t, "still_here") == "", t.told)
    # ---------- 5. at a road stop: what they use up or pick up is no way past its hazard
    from core.models import Item
    for who, other in BOTH:
        room.inside(lambda w: w.to_pack(Item(uid=f"SPARE{who or 'first'}", base="dagger", name="dagger")), who)
        pebble = lay(f"a {'speckled' if who else 'striped'} pebble")
        dealt = lambda: me(who).road["hazard"].get("dealt", False)
        for line, answer, past in (("I snap my dagger.", ruling(works="You snap the dagger on a stone.", spends=["dagger"]), False),
                                   ("I pocket the pebble.", ruling(takes=[pebble.name.removeprefix("the ")]), False),
                                   ("I lay a plank over it.", ruling(leaves=[leave("here", f"A plank lies over the gap, set by {who or 'the first'}.")]), True)):
            me(who).road = {"id": PLACE, "hazard": {"behind": "", "what": "a washed-out gap"}}
            t = room.say(line, answer, who=who)
            check(f"'{line}': the stop's hazard is {'as it was' if past else 'dealt with'}", dealt() is past and t.failures == [], (me(who).road, t.failures))
        check("...or the act did not happen", state(pebble)[0] == "carried" and not any(i.uid == f"SPARE{who or 'first'}" for i in room.character(who).inventory), state(pebble))
        me(who).road = None
    check("something is doubled or lost by the end", room.sound() == [], room.sound())
finish()
