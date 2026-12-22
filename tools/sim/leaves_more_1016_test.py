"""(f1016) What an act comes to beside what it leaves (engine/act.py BESIDE, _stand): the time it takes, the coin left somewhere, the things
used up and a loose thing of the place put where the act says. Each check is named by the fault it catches, through the real turn, and
again on a second character's line.
Run: python tools/sim/leaves_more_1016_test.py"""
import copy
import json
import sys

sys.path.insert(0, ".")
sys.path.insert(0, "tools/sim")
from leaves_stage_1002 import KEY, PLACE, SECOND, Room, check, finish, leave, ruling
from core.models import Item
from engine import act, data_check, holding, inventory, lasting, objects

room = Room("leaves_more_1016")
ws = room.ws
TELL = act.A["leaves"]["telling"]
ASKS = act.ASKS
BOTH = (("", SECOND), (SECOND, ""))
LINE = 5                                       # the minutes any line takes beside what its act does
said = lambda t: " ".join(t.told)


def named(t, line):
    """What one of the engine's lines names, "" when it was not told."""
    head = TELL.get(line, "no such line").split("(")[0]
    return said(t).partition(head)[2].partition("): ")[2].partition(". ")[0] if head in said(t) else ""


def lay(name, what="It has seen better days.", who=""):
    thing, op = room.inside(lambda w: objects.make(w.store, PLACE, name, what, "authored", w.minutes), who)
    assert op.state == "committed", op.failure
    return thing


def state(thing):
    e = room.store.load_entity(thing.ref)
    return (e.state, e.owner) if e is not None else ("gone", "")


def fact(words):
    return next((f for f in room.facts() if words in f.data["what"]), None)


def listed(thing, who):
    return thing.ref in {t.ref for t in room.seen_by(who).rows}


def count(uid, who=""):
    return next((i.quantity for i in room.character(who).inventory if i.uid == uid), 0)


with KEY():
    # ---------- 1. how long it took
    for who, _ in BOTH:
        for took, minutes in (("a moment", 5), ("some minutes", 5), ("about an hour", 60), ("half a day", 300)):      # act.yaml success_minutes, and its own
            t = room.say(f"I polish the brass for {took}.", ruling(took=took), who=who)
            check(f"an act that took {took} passes {t.minutes} minutes", t.minutes == minutes + LINE, (t.minutes, t.failures))
        check("half a day passes and the narrator is not told", named(t, "time_passed").startswith("5 hours"), t.told)
        for degree in ("failure", "partial"):
            t = room.say(f"I work at the lock until dusk ({degree}).", ruling("cost", took="half a day", fail="noise"), who=who, roll=degree)
            check(f"a {degree} after half a day takes a few minutes", t.minutes == 300 + LINE and "5 hours" in said(t), (t.minutes, t.told))
        t = room.say("I grow wings by nightfall.", ruling("no", took="half a day"), who=who)
        check("a refusal takes the time the act would have", t.minutes == 1 + LINE, t.minutes)
        t = room.say("Could I pick the lock by nightfall?", ruling(doing=ASKS, took="half a day"), who=who)
        check("...or a question does", t.minutes == 0, t.minutes)
    w, steps = room.ws, []
    passes = type(w).advance
    type(w).advance = lambda self, minutes, *a, **k: (steps.append(minutes), passes(self, minutes, *a, **k))[1]
    try:
        room.say("I whittle all morning.", ruling(took="half a day"))
    finally:
        type(w).advance = passes
    check("a long act passes in one leap, not hour by hour as a wait does", steps == [60] * 5 + [LINE], steps)

    # ---------- 2. coin left somewhere
    for who, other in BOTH:
        purse, whose = room.character(who).coins, who or "the first"
        LEFT = f"Two silver coins lie on the table, from {whose}."
        t = room.say("I leave two silver on the table for the cook.", ruling(leaves=[leave("the corner table", LEFT, coin=(2, "silver"))]), who=who)
        f = fact(LEFT)
        check("two silver left on a table never leave the purse", room.character(who).coins == purse - 200 and f is not None and f.data["coin"] == 200,
              (room.character(who).coins, f, t.failures))
        check("...or the player is shown nothing of it", "Put by: 2 silver." in t.shown, t.shown)
        check("...or the other's purse pays", room.character(other).coins == 1000, room.character(other).coins)
        room.say("I pick up the coins.", who=who, kind="pick_up", item="coins")
        check("...or cannot be had back", room.character(who).coins == purse and fact(LEFT) is None, (room.character(who).coins, fact(LEFT)))

        MUCH = f"Forty gold coins lie heaped on the table, from {whose}."
        t = room.say("I leave forty gold on the table.", ruling(leaves=[leave("the corner table", MUCH, coin=(40, "gold"))]), who=who)
        check("a count past the purse is not sent back once", [a.retry for a in t.asked] == [False, True, False], [a.retry for a in t.asked])
        check("...writes a fact of coin that is not there", fact(MUCH) is None and room.character(who).coins == purse, (fact(MUCH), room.character(who).coins))
        check("...and the narrator is not told it did not happen", MUCH.rstrip(".") in named(t, "not_left")
              and MUCH not in said(t).partition("WHAT IS TRUE FROM NOW ON")[2].partition("THIS DID NOT")[0], t.told)
        two = [leave("the corner table", f"Six silver coins lie on the table, from {whose}.", coin=(6, "silver")),
               leave("the double doors", f"Six silver coins lie by the doors, from {whose}.", coin=(6, "silver"))]
        t = room.say("I leave six silver on the table and six by the doors.", ruling(leaves=two), who=who)
        check("two counts, each within the purse and past it together, are both paid", fact("silver coins lie on the table") is not None
              and fact("silver coins lie by the doors") is None and room.character(who).coins == purse - 600, (room.facts(), room.character(who).coins))
        room.inside(lambda w: lasting.end(w, w.acting, fact("silver coins lie on the table")), who)

        NOTE = f"A folded note lies on the table, from {whose}."
        t = room.say("I leave a note.", ruling(leaves=[leave("the corner table", NOTE, coin=(3, "silver"))]), who=who)
        check("a count its sentence does not name is not sent back, or is taken", len(t.asked) == 3 and room.character(who).coins == purse
              and fact(NOTE) is not None and fact(NOTE).data["coin"] == 0 and act.PURSE in named(t, "still_with_them"), (len(t.asked), fact(NOTE), t.told))

        PAID = f"The cook holds one silver coin from {whose} and will watch the door."
        cook = next(x.line.split(" (")[0].split(",")[0] for x in room.seen_by(who).rows if x.kind == "person" and x.code[0] == "p")
        t = room.say("I pay the cook a silver to watch the door.", ruling(leaves=[leave(cook, PAID, coin=(1, "silver"))]), who=who)
        kept = next((f for f in room.store.find_entities(kind="fact", state="standing") if f.data["what"] == PAID), None)
        check("coin left on a person moves coin", kept is not None and kept.data["coin"] == 0 and room.character(who).coins == purse, (kept, t.failures))
        check("...and the narrator is not told it is still theirs", act.PURSE in named(t, "still_with_them") and len(t.asked) == 1, t.told)

        ALL = f"A coin purse lies under the bench, left by {whose}."
        t = room.say("I leave my purse under the bench.", ruling(leaves=[leave("here", ALL, [act.PURSE], coin=(1, "copper"))]), who=who)
        check("the whole purse and a count of it are not the whole purse", fact(ALL) is not None and fact(ALL).data["coin"] == purse
              and room.character(who).coins == 0, (fact(ALL), t.failures))
        room.inside(lambda w: lasting.end(w, w.acting, fact(ALL)), who)
        check("...or a coin is made or lost", room.character(who).coins == purse == 1000 and room.sound() == [], (room.character(who).coins, room.sound()))

    # ---------- 3. things used up
    for who, other in BOTH:
        uid = f"MEAT{who or 'first'}"
        room.inside(lambda w: w.to_pack(inventory.make_good("venison", 3).model_copy(update={"uid": uid})), who)
        uid = next(i.uid for i in room.character(who).inventory if i.good == "venison")
        FED = "You hold out the venison and the dog bolts it down."
        t = room.say("I feed the dog some venison.", ruling(works=FED, spends=["venison"]), who=who)
        check("meat fed to a dog stays in the pack, or the whole stack goes", count(uid, who) == 2, (count(uid, who), t.failures))
        check("...the player is shown nothing", any(x.startswith("Used up: ") and "enison" in x for x in t.shown), t.shown)
        check("...or the narrator hears that it is still with them", "enison" not in named(t, "still_with_them") and "Nothing lasting is different" not in said(t), t.told)
        check("...or the act is told as having spent nothing", "used up" in said(t).lower(), t.told)
        t = room.say("I give the dog two pieces.", ruling(works="You toss two venison to the dog.", spends=["venison"]), who=who)
        check("two of a stack, counted in the ruling's words, are one", count(uid, who) == 0, count(uid, who))
        room.inside(lambda w: w.to_pack(inventory.make_good("venison", 2)), who)
        meat = lambda: sum(i.quantity for i in room.character(who).inventory if i.good == "venison")
        t = room.say("I hold something out to the dog.", ruling(works="You hold out your hand and the dog sniffs it.", spends=["venison"]), who=who)
        check("a thing the ruling does not name in its words is used up", meat() == 2 and "enison" in named(t, "still_with_them"), (meat(), t.told))
        room.inside(lambda w: w.advance((14 * 60 - w.minutes) % 1440), who)              # a ruling is kept for a time of day
        room.say("I look about me.", ruling(), who=who)                                 # what the world did meanwhile is done now
        t = room.say("I coax the dog with meat.", ruling("cost", works=FED, spends=["venison"], fail="noticed"), who=who, roll="failure")
        check("a failure uses it up", meat() == 2, meat())
        t = room.say("I coax the dog with meat.", None, who=who, roll="partial")
        check("the same act again is asked again, or the ruling kept forgets what it uses up", t.asked == [] and meat() == 1, (len(t.asked), meat(), t.failures))
        DOWN = f"A piece of venison lies by the hearth for {who or 'the first'}."
        t = room.say("I leave the meat by the hearth.", ruling(works="You set the venison down.", spends=["venison"], leaves=[leave("here", DOWN, ["venison"])]), who=who)
        check("a thing left somewhere is used up too", meat() == 0 and fact(DOWN) is not None and len(fact(DOWN).data["items"]) == 1
              and not any(x.startswith("Used up") for x in t.shown), (meat(), fact(DOWN), t.shown))
        check("...or something is doubled or lost", room.sound() == [], room.sound())
        t = room.say("Could I burn my dagger?", ruling(doing=ASKS, works="The dagger would not burn.", spends=["dagger"]), who=who)
        check("a question uses a thing up", any(i.base == "dagger" for i in room.character(who).inventory), room.character(who).inventory)
        t = room.say("I break my staff on the hearthstone.", ruling(works="You snap the ash quarterstaff in two.", spends=["ash quarterstaff"]), who=who)
        check("a thing in the hand broken past use is still in hand", room.character(who).equipment.get("main_hand") is None and "main_hand" in
              room.character(other).equipment or who, (room.character(who).equipment, t.failures))
    check("the second's staff is not theirs to break", room.character(SECOND).equipment.get("main_hand") is None, room.character(SECOND).equipment)
    t = room.say("I crush the whistle.", ruling(works="You crush the tin whistle under your heel.", spends=["tin whistle"]))
    check("a loose thing in the hand is not used up", state(room.whistle)[0] == "gone" and "tin whistle" not in room.seen_by().block() and room.sound() == [],
          (state(room.whistle), t.failures))

    # ---------- 3b. a thing listed as left that its sentence does not name, to the matcher: it is still theirs, and told so
    for who, _ in BOTH:
        uid = f"KNIFE{who or 'first'}"
        room.inside(lambda w: w.to_pack(Item(uid=uid, base="dagger", name="dagger")), who)
        room.inside(lambda w: w.advance((14 * 60 - w.minutes) % 1440), who)
        room.say("I look about me.", ruling(), who=who)
        WEDGE, line = f"The weapon is wedged behind the hearth by {who or 'the first'}.", "I wedge my blade behind the hearth."
        given = ruling("cost", works="You work it in behind the stones.", leaves=[leave("here", WEDGE, ["dagger"])], fail="noticed")
        room.say(line, given, who=who, roll="failure")
        t = room.say(line, None, who=who)
        check("a kept ruling forgets a listed thing it could not name", t.asked == [] and fact(WEDGE) is not None and "dagger" in named(t, "still_with_them"),
              (len(t.asked), t.told, t.failures))
        check("...or the thing left its owner", any(i.base == "dagger" for i in room.character(who).inventory) and fact(WEDGE).data["items"] == [], fact(WEDGE))
        t = room.say("I wedge my blade there again.", ruling(works="You work it in behind the stones.", leaves=[leave("here", WEDGE, ["dagger"])]), who=who)
        check("a listed thing its sentence does not name is in the wall and in the hand", "dagger" in named(t, "still_with_them"), t.told)
        HID = f"The money lies under a slab, put there by {who or 'the first'}."
        t = room.say("I leave my money there.", ruling(works="You slide it under the slab.", leaves=[leave("here", HID, [act.PURSE])]), who=who)
        check("...so is the purse", room.character(who).coins == 1000 and act.PURSE in named(t, "still_with_them"), (room.character(who).coins, t.told))
        lost = leave("the corner table", f"A dagger lies beside forty gold for {who or 'the first'}.", ["dagger"], coin=(40, "gold"))
        t = room.say("I leave my blade and forty gold.", ruling(works="You set it all out.", leaves=[lost]), who=who)
        check("...or a thing listed in a leave that was not kept", "dagger" in named(t, "still_with_them") and room.sound() == [], (t.told, room.sound()))

    # ---------- 4. a loose thing of the place put somewhere
    for (who, other), name, word in zip(BOTH, ("a wooden pail", "a copper ladle"), ("pail", "ladle")):
        thing = lay(name)
        HID = f"The {word} lies hidden under a heap of bracken."
        t = room.say(f"I hide the {word} under the bracken.", ruling(leaves=[leave("here", HID, at="under the bracken", secret=True, puts=word)]), who=who)
        f = fact(HID)
        check(f"a {word} hidden under bracken stays on the ground", f is not None and state(thing) == ("kept", f.ref) and f.data["things"] == [thing.ref]
              and f.data["secret"], (state(thing), f, t.failures))
        check("...or in the list of one who does not know", not listed(thing, other) and word not in room.seen_by(other).block() and listed(thing, who) is False)
        check("...or is doubled or lost", room.sound() == [] and any(x.startswith("Put by at") for x in t.shown), (room.sound(), t.shown))
        room.say(f"I pick up the {word}.", who=other, kind="pick_up", item=word)
        check("...or anyone finds it by its name", state(thing)[0] == "kept", state(thing))
        room.say(f"I pick up the {word}.", who=who, kind="pick_up", item=word)
        check("...or cannot be had back", state(thing) == ("carried", who or ws.acting) and fact(HID) is None, (state(thing), room.facts()))
        room.inside(lambda w: objects.drop(w.store, room.store.load_entity(thing.ref), PLACE, w.minutes), who)

        SHUT = f"The {word} is wedged across the double doors."
        t = room.say(f"I wedge the {word} across the doors.", ruling(leaves=[leave("the double doors", SHUT, blocks=True, puts=word)]), who=who)
        f = fact(SHUT)
        check("a thing put across a way in the open is not held there", f is not None and f.links["on"] == room.doors.ref and f.data["shuts"] and not f.data["secret"]
              and state(thing) == ("kept", f.ref) and not listed(thing, other), (f, state(thing), t.failures))
        room.say(f"I pick up the {word}.", who=other, kind="pick_up", item=word)
        check("...or anyone who sees it cannot take it, and so clear the way", state(thing) == ("carried", other or ws.acting) and fact(SHUT) is None, (state(thing), room.facts()))
        room.inside(lambda w: objects.drop(w.store, room.store.load_entity(thing.ref), PLACE, w.minutes), other)

        SELF = f"The {word} stands behind the bench."
        t = room.say(f"I stand the {word} behind the bench.", ruling("cost", leaves=[leave(word, SELF, at="behind the bench", secret=True, puts=word)]), who=who, roll="partial")
        f = fact(SELF)
        check("a thing put, its fact on itself, hangs on nothing; half done, it is a secret", f is not None and f.links["on"] == f"place:{PLACE}"
              and f.data["at"] == "behind the bench" and not f.data["secret"] and state(thing) == ("kept", f.ref), (f, state(thing), t.failures))
        room.inside(lambda w: lasting.end(w, w.acting, f), who)
        room.inside(lambda w: objects.drop(w.store, room.store.load_entity(thing.ref), PLACE, w.minutes), who)

        bowl = lay(f"a {'pine' if who else 'birch'} bowl")
        across = [leave("here", f"The {word} stands in the corner.", puts=word), leave(word, f"The bowl is set down on the {word}.", puts=bowl.name.split(" ", 1)[1])]
        t = room.say(f"I stand the {word} in the corner and set the bowl on it.", ruling(leaves=across), who=who)
        check("two things put, one on the other, take the act back", t.failures == [] and state(thing)[0] == state(bowl)[0] == "kept", (t.failures, state(thing), state(bowl)))
        for one in (thing, bowl):
            room.inside(lambda w: lasting.end(w, w.acting, state(one)[1]), who)
            room.inside(lambda w: objects.drop(w.store, room.store.load_entity(one.ref), PLACE, w.minutes), who)

        ON = f"A dagger lies on the {word}."
        t = room.say(f"I lay my dagger on the {word}.", ruling(leaves=[leave(word, ON, ["dagger"], puts=word)]), who=who)
        f = fact(ON)
        check(f"the {word} their dagger is left on is moved with it (live: a warm stone under a bowl)", f is not None and f.links["on"] == thing.ref
              and state(thing) == ("here", "") and len(f.data["items"]) == 1 and f.data["things"] == [] and listed(thing, other)
              and not any(x.startswith("Put by") for x in t.shown), (f, state(thing), t.shown, t.failures))
        check("...and the ruling is not asked which it meant", [a.retry for a in t.asked] == [False, True, False], len(t.asked))
        room.inside(lambda w: lasting.end(w, w.acting, f), who)
        purse, IN = room.character(who).coins, f"Two silver coins lie in the {word}, under the bench."
        t = room.say(f"I hide two silver in the {word} and push it under the bench.", ruling(leaves=[leave(word, IN, at="under the bench", secret=True, puts=word,
                     coin=(2, "silver"))]), who=who)
        f = fact(IN)
        check(f"coin hidden in a {word} that is moved with it leaves the {word} in sight", f is not None and state(thing) == ("kept", f.ref) and f.data["coin"] == 200 and f.data["secret"]
              and f.links["on"] == f"place:{PLACE}" and not listed(thing, other) and word not in room.seen_by(other).block() and not named(t, "in_plain_sight"), (f, state(thing), t.told))
        room.inside(lambda w: lasting.end(w, w.acting, f), who)
        check("...or either cannot be had back", room.character(who).coins == purse and state(thing) == ("carried", who or ws.acting) and room.sound() == [], (state(thing), room.sound()))
        room.inside(lambda w: objects.drop(w.store, room.store.load_entity(thing.ref), PLACE, w.minutes), who)

        MARK = f"A small star is scratched under the {word}."
        t = room.say(f"I scratch a star under the {word} where none will look.", ruling(leaves=[leave(word, MARK, secret=True)]), who=who)
        f = fact(MARK)
        check(f"a secret mark on the {word} hides the {word}", listed(thing, other) and state(thing) == ("here", "") and f is not None and f.data["secret"]
              and f.links["on"] == thing.ref and MARK not in room.seen_by(other).block(), (state(thing), f))
        check("...or the narrator may show it gone", word in named(t, "in_plain_sight"), t.told)

    for (who, other), name, word in zip(BOTH, ("a stone trough", "an iron anvil"), ("trough", "anvil")):
        thing = lay(name, "It would take four to lift it.")
        HID = f"The {word} lies hidden under sacking."
        t = room.say(f"I hide the {word}.", ruling(leaves=[leave("here", HID, at="by the wall", secret=True, puts=word)]), who=who)
        f = fact(HID)
        check(f"the {word}, too heavy to move, is put away, or is a secret", state(thing) == ("here", "") and listed(thing, other) and f is not None
              and not f.data["secret"] and f.data["things"] == [], (state(thing), f, t.failures))
        check("...and the narrator is not told it stays in sight", word in named(t, "in_plain_sight"), t.told)
    for (who, other), name in zip(BOTH, ("a slatted crate", "an oak chest")):
        thing, word = lay(name), name.split()[-1]
        for hide in (False, True):
            BAR = f"The {word} is dragged across the double doors{', out of sight' if hide else ''}."
            t = room.say(f"I drag the {word} across the doors{' unseen' if hide else ''}.", ruling(leaves=[leave("the double doors", BAR, blocks=True, secret=hide, puts=word)]), who=who)
            f = fact(BAR)
            check(f"a heavy {word} put across a way does not shut it for the next one", f is not None and f.data["shuts"] and not f.data["secret"]
                  and lasting.shuts(room.store, room.doors.ref, other or ws.acting) is not None and BAR in room.seen_by(other).block(), (f, t.failures))
            check("...or is gone from what lies here", state(thing) == ("here", "") and listed(thing, who) and listed(thing, other), state(thing))
            check("...or is told in plain sight when nobody hid it, or not when they did", (word in named(t, "in_plain_sight")) is hide, t.told)
            room.inside(lambda w: lasting.end(w, w.acting, f), who)

    # ---------- 5. what the game does not do is said, never shown (what it does of the two: leaves_goes_1016_test)
    for who, _ in BOTH:
        stool = lay(f"a small {'oak' if who else 'elm'} stool")
        t = room.say("I pocket a torch.", ruling(takes=[("a torch",)]), who=who)
        check("a thing the game counts is taken by its name, or shown so", "a torch" in named(t, "not_taken"), t.told)
        t = room.say("I hum a tune.", ruling(), who=who)
        check("an act that says none of it is told of it", not any(named(t, line) for line in ("not_taken", "not_reached", "not_left", "time_passed", "in_plain_sight")), t.told)
        KEEP = f"The {stool.name} stands by the hearth."
        t = room.say("I carry the stool to the hearth.", ruling(takes=[stool.name], leaves=[leave("here", KEEP, puts=stool.name)]), who=who)
        check("a thing put somewhere is also told as not taken", state(stool)[0] == "kept" and not named(t, "not_taken"), (state(stool), t.told))
        ROPE = f"A rope is tied round the hearth for {who or 'the first'}."
        room.say("I tie my rope round the hearth.", ruling(leaves=[leave("here", ROPE, ["rope x2"])]), who=who)
        tied = fact(ROPE)
        t = room.say("I take my rope back.", ruling(gone=[ROPE], takes=[("a rope",)]), who=who)
        check("a thing the act took back is told as not taken", tied is not None and fact(ROPE) is None and not named(t, "not_taken"), (tied, t.told))

    # ---------- 6. where they stand is shown, and a ruling is kept for it
    for who, _ in BOTH:
        me = room.scenes[who].player_of(room.scenes[who].acting)
        me.spot = ""
        t = room.say("I yawn at the rafters.", ruling("cost"), who=who, roll="failure")
        check("one who stands at no part is told as standing at one", "WHERE THE CHARACTER STANDS" not in t.asked[0].request, t.asked[0].request)
        room.inside(lambda w: setattr(w.player_of(w.acting), "spot", room.table.ref), who)
        t = room.say("I yawn at the rafters.", ruling("cost"), who=who, roll="failure")
        row = next((x for x in t.asked[0].request.splitlines() if x.startswith("WHERE THE CHARACTER STANDS")), "") if t.asked else ""
        check("a kept ruling is used again from another part, or the part they stand at is not shown", row.endswith("the corner table") and " f" in row, row)
        t = room.say("I stay by the table.", ruling(ends_at="the corner table"), who=who)
        check("the part they stand at already is told as not reached", not named(t, "not_reached"), t.told)

    # ---------- 7. the grammar and the contract
    S = room.seen_by()
    schema = act.shape3(ws, S).model_json_schema()
    yes = schema["anyOf"][0]["properties"]
    purse = S.things[-1].code
    check("the purse can be used up", S.things[-1].name == act.PURSE and purse not in yes["spends"]["items"]["enum"] and len(yes["spends"]["items"]["enum"]) == len(S.things) - 1,
          yes["spends"])
    check("a road is offered to end at", yes["ends_at"]["enum"][0] == "where they were" and all(c[0] == "f" for c in yes["ends_at"]["enum"][1:]) and len(yes["ends_at"]["enum"]) > 2,
          yes["ends_at"])
    loose = [t.code for t in S.rows if t.code[0] == "o" and not t.state.startswith("carried")]
    check("a thing of the place is not offered", loose and yes["takes"]["items"]["anyOf"][0]["enum"] == loose, yes["takes"])
    kinds = schema["anyOf"][1]["properties"]["leaves"]["items"]["anyOf"]
    check("a leave's fields stand out of their measured order", [list(k["properties"]) for k in kinds] == [
          ["on", "at", "what", "own_things", "puts_there", "coin", "blocks", "secret", "called"],
          ["on", "at", "what", "own_things", "which", "puts_there", "coin", "blocks", "secret", "called"]], [list(k["properties"]) for k in kinds])
    known = act.context(ws, S)
    old = {"reads": "The staff is set down.", "doing": act.DOES, "sense": "yes", "works": "You set it down by the door.", "needs": [], "requires": [],
           "standing": {c: "unchanged" for c, _, _ in S.facts}, "lasting": "yes", "leaves": [{"on": "here", "at": "", "what": "A cross is chalked here.",
           "own_things": "none", "blocks": False, "secret": False, "called": ""}]}

    def takes(**more):
        d = {**copy.deepcopy(old), **{k: v for k, v in more.items() if k not in ("puts_there", "coin")}}
        d["leaves"][0].update({k: v for k, v in more.items() if k in ("puts_there", "coin")})
        try:
            return act.shape3(ws, S).model_validate(d, context={**known, "strict": True})
        except ValueError:
            return None
    check("an answer without the new fields is refused", takes() is not None and takes().spends == [] and takes().leaves[0].coin.count == 0)
    check("a code of none of the lists is taken", all(takes(**{k: v}) is None for k, v in (("spends", ["i99"]), ("spends", [purse]), ("ends_at", "r1"), ("took", "a year"),
          ("puts_there", "o99"), ("coin", {"count": 2, "unit": "doubloon"}))) and takes(coin={"count": 0, "unit": "gold"}) is not None)
    most = act.A["leaves"]["coin_most"]
    check("a count of coin past data's most is cut, or taken (f844: refused)", takes(coin={"count": most + 1, "unit": "copper"}) is None
          and all(k["properties"]["coin"]["properties"]["count"]["maximum"] == most for k in kinds))
    check("a name with a code in it is told to the narrator", takes(takes=["k1: the silver ring", "a pebble"]).takes == ["a pebble"])
    bare = room.scenes[SECOND]
    c = room.character(SECOND)
    c.equipment, c.inventory, c.coins = {}, [], 0
    poor = act.shape3(bare, room.seen_by(SECOND)).model_json_schema()
    check("a character with nothing is offered something to use up, or coin to leave", poor["anyOf"][0]["properties"]["spends"].get("maxItems") == 0
          and "coin" not in json.dumps(poor["anyOf"][1]["properties"]["leaves"]), poor["anyOf"][0]["properties"]["spends"])

for k, v in (("about an hour", 0), ("half a day", "300"), ("a year", 9)):
    was = copy.deepcopy(act.A["leaves"].get("took"))
    act.A["leaves"]["took"] = {**(was or {}), k: v}
    check(f"a wrong time for '{k}' starts the game", any("took" in x for x in act.problems()), act.problems())
    act.A["leaves"]["took"] = was
check("the data does not hold together", data_check.check() == [], data_check.check()[:5])
finish()
