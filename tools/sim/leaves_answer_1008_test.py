"""(f1008) What the engine makes of a ruling's own answer (engine/act.py decide3, _stand, request): a no is a refusal whatever the ruling
called the line, what shuts a way is no secret, a thing hidden is out of sight, and the ruling is told who acts. Each check is named by
the fault it catches, through the real turn, and again on a second character's line.
Run: python tools/sim/leaves_answer_1008_test.py"""
import re
import sys
from unittest.mock import patch

sys.path.insert(0, ".")
sys.path.insert(0, "tools/sim")
from leaves_stage_1002 import KEY, PLACE, SECOND, Room, check, finish, leave, ruling
from core.models import PublicPersona
from engine import act, act_outcome, checks, data_check, features, holding, inventory, items, lasting, objects
from engine import ruling as R

room = Room("leaves_answer_1008")
ws = room.ws
ASKS = act.ASKS
IN_SIGHT = act.A["leaves"]["telling"].get("in_plain_sight", "no such line").split("(")[0]


def lay(name, what):
    def put(w):
        spot = w.store.load_place(PLACE)
        spot.marks.append(f"{name} lies here")
        w.store.save_place(spot)
        return objects.make(w.store, PLACE, name, what, "authored", w.minutes, mark=f"{name} lies here")
    thing, op = room.inside(put)
    assert op.state == "committed", op.failure
    return thing


def state(thing):
    e = room.store.load_entity(thing.ref)
    return e.state, e.owner


def listed(thing, who=""):
    """Every list of what lies here that a character's lines are read against."""
    w = room.scenes[who]
    return {"lying": thing.ref in {r.id for r in holding.reach(w, w.acting, ("lying",))}, "targets": thing.ref in {t.ref for t in room.seen_by(who).rows},
            "kept": thing.ref in {r.id for r in holding.reach(w, w.acting, ("kept",))}}


def fact(words):
    return next((f for f in room.facts() if words in f.data["what"]), None)


def kept_rulings():
    return {who: len(rows) for who, rows in room.store.load_act_rulings().items()}


with KEY():
    # ---------- 1. a refusal called a question
    NO = [("", "I grow wings and fly away.", "Your shoulders stay as they are, and your boots stay on the boards."),
          (SECOND, "I wish a chest of silver into my hands.", "Your hands stay empty."),
          ("", "Could I fly out through the chimney?", "The flue is a hand wide, and you have no wings.")]
    for who in ("", SECOND):
        t = room.say("I leap over the moon.", ruling("no", answer="The moon stays where it is."), who=who)
        check("a refusal of what they do costs nothing", t.minutes == 6 and any(r["kind"] == "refused" for r in t.rows), (t.minutes, t.rows))
    for who, line, answer in NO:
        before = kept_rulings()
        t = room.say(line, ruling("no", doing=ASKS, answer=answer), who=who)
        me = who or ws.acting
        check(f"'{line}': a refusal called a question is not told", len(t.told) == 1 and "does not happen" in t.told[0] and answer in t.told[0]
              and "ONLY ASKS" not in t.told[0], (t.told, t.failures))
        check("...it leaves no refused row, or a line that only asks takes time or marks a deed", any(r["kind"] == "refused" for r in t.rows) and t.minutes == 0
              and not any("Attempt" in x for x in t.shown), (t.rows, t.minutes))
        t = room.say(line, ruling("no", doing=ASKS, answer="Another answer altogether."), who=who)
        check("...and typed again it is asked again", kept_rulings().get(me, 0) == before.get(me, 0) + 1 and t.asked == [] and answer in t.told[0],
              (len(t.asked), t.told))

    # ---------- 2. a way shut in secret
    BAR = "The ash quarterstaff is jammed through both door handles."
    t = room.say("I jam my staff through the door handles.", ruling(leaves=[leave("the double doors", BAR, ["ash quarterstaff"], blocks=True, secret=True)]))
    bar = fact("jammed")
    check("a way shut in secret is unknown to who meets it", bar is not None and bar.data["shuts"] and not bar.data["secret"] and bar.data["seen"] is not None,
          (bar, t.failures))
    t = room.say("I pull the staff out of the handles.", ruling(gone=["jammed"]), who=SECOND)
    check("...the next character's ruling is not shown it", BAR in t.asked[0].request.partition("STANDING (what earlier")[2], t.asked[0].request[-900:])
    check("...or cannot end it", fact("jammed") is None and "No longer so" in t.told[0], (room.facts(), t.told))
    t = room.say("I wedge the doors with my dagger where nobody looks.", ruling(leaves=[leave("the double doors", "A dagger is wedged under the doors.",
                 ["dagger"], blocks=True, secret=True)]), who=SECOND)
    check("the second character's shut way is a secret from the first", "wedged under the doors" in room.seen_by().block(), room.seen_by().block())
    t = room.say("I tuck my dagger behind the door frame.", ruling(leaves=[leave("the double doors", "A dagger lies hidden behind the frame.", ["dagger"], secret=True)]))
    check("...and what shuts nothing can be no secret", fact("behind the frame").data["secret"] and "behind the frame" not in room.seen_by(SECOND).block(), room.facts())

    # ---------- 3. a thing of the place hidden: the maker's, and the second character's (f1016: by the ruling's own `puts_there`)
    for who, other, name, word, at in (("", SECOND, "a brass lantern", "lantern", "behind the stalls"), (SECOND, "", "a cracked bell", "bell", "under the straw")):
        thing = lay(name, "It has seen better days.")
        room.inside(lambda w: lasting.leave(w, w.acting, on=thing.ref, at="", what=f"A ribbon is tied to the {word}."))
        HID = f"The {word} lies hidden {at}."
        assert listed(thing)["lying"] and listed(thing, SECOND)["targets"]
        with patch.object(act_outcome, "tell", side_effect=RuntimeError("the telling failed")):
            t = room.say(f"I start to tuck the {word} away.", ruling(leaves=[leave(word, HID, at=at, secret=True, puts=word)]), who=who)
        check(f"the {word}: an act that fails leaves it half hidden", "rolled_back" in t.states and state(thing) == ("here", "") and fact(HID) is None and room.sound() == [],
              (t.states, state(thing), room.sound()))
        t = room.say(f"I tuck the {word} out of sight.", ruling(leaves=[leave(word, HID, at=at, secret=True, puts=word)]), who=who)
        hid = fact(HID)
        check("a thing hidden stays in plain sight for the next character", not any(listed(thing, other).values()), (listed(thing, other), t.failures))
        check("...in the words the place keeps of it", not any(word in m for m in room.store.load_place(PLACE).marks), room.store.load_place(PLACE).marks)
        check("...in the next one's request, or their secret", word not in room.seen_by(other).block() + " ".join(room.seen_by(other).lines()), room.seen_by(other).block())
        check("...or it is not in the fact's keeping, by its own ref, at the place", hid is not None and state(thing) == ("kept", hid.ref) and hid.data["things"] == [thing.ref]
              and hid.links["on"] == f"place:{PLACE}" and hid.data["at"] == at and hid.data["secret"], (state(thing), hid))
        check("...what stood on it stands on", fact(f"tied to the {word}") is None, room.facts())
        moved = [r for r in t.rows if r["kind"] == "left"]
        check("...a row tells of it to every eye", moved and all(r.get("visible_to") == [f"character:{who or ws.acting}"] for r in moved), t.rows)
        check("...the narrator is told it is in sight, or not told of it", IN_SIGHT not in t.told[0] and HID in t.told[0], t.told)
        check("...the one who hid it is not shown it stands", HID in room.seen_by(who).block() and "secret, known to you" in room.seen_by(who).block(), room.seen_by(who).block())
        check("...or a thing is doubled or lost", room.sound() == [], room.sound())
        t = room.say(f"I pick up the {word}.", who=other, kind="pick_up", item=word)
        check("...one who does not know of it picks it up", state(thing) == ("kept", hid.ref) and not any(at in x for x in t.shown), (state(thing), t.shown))
        t = room.say(f"I pick up the {word}.", who=who, kind="pick_up", item=word)
        check("...the one who hid it cannot have it back", state(thing) == ("carried", who or ws.acting) and fact(HID) is None and room.sound() == [],
              (state(thing), t.shown, room.sound()))
        room.inside(lambda w: objects.drop(w.store, room.store.load_entity(thing.ref), PLACE, w.minutes), who)

    # several sentences of one hidden thing, in either order: none is told, and none outlives its taking
    for who, other, name, word, first in (("", SECOND, "a tin lamp", "lamp", True), (SECOND, "", "a copper kettle", "kettle", False)):
        thing = lay(name, "It is empty.")
        said = [leave(word, f"The {word} has a dented side."), leave(word, f"The {word} lies hidden in the chimney.", at="in the chimney", secret=True, puts=word)]
        t = room.say(f"I dent the {word} and hide it.", ruling(leaves=said if first else said[::-1]), who=who)
        hid = fact(f"The {word} lies hidden")
        check(f"the {word}: another sentence of a hidden thing gives it away, or takes the act back", t.failures == [] and hid is not None
              and state(thing) == ("kept", hid.ref) and fact(f"The {word} has") is not None and word not in room.seen_by(other).block(), (t.failures, room.facts()))
        room.say("I wait a while.", ruling(), who=who)
        room.inside(lambda w: lasting.fade(w, w.acting, PLACE), who)
        check("...or is lost while the thing is still hidden", fact(f"The {word} has") is not None, room.facts())
        room.say(f"I pick up the {word}.", who=who, kind="pick_up", item=word)
        check("...a sentence of it stands when it is taken out", state(thing) == ("carried", who or ws.acting) and fact(f"The {word}") is None, (state(thing), room.facts()))
        check("...or a thing is doubled or lost", room.sound() == [], room.sound())
        room.inside(lambda w: objects.drop(w.store, room.store.load_entity(thing.ref), PLACE, w.minutes), who)

    # their own thing hidden at a thing of the place: the place's thing is no hidden thing
    for who, other, name in (("", SECOND, "a wicker basket"), (SECOND, "", "a straw hamper")):
        thing, word = lay(name, "It is wide and deep."), name.split()[-1]
        room.say(f"I hide my purse in the {word}.", ruling(leaves=[leave(word, f"A coin purse lies hidden in the {word}.", [act.PURSE], secret=True)]), who=who)
        f = fact(f"hidden in the {word}")
        check(f"the {word} another thing is hidden in goes out of sight with it", listed(thing, other)["targets"] and state(thing) == ("here", "")
              and f.data["secret"] and f.data["coin"] == 1000, (state(thing), room.facts()))

    # a broken thing is hidden broken
    for who, name in ((SECOND, "a clay pot"), ("", "a glass jar")):
        thing, word = lay(name, "It is plain."), name.split()[-1]
        room.inside(lambda w: objects.change(w.store, room.store.load_entity(thing.ref), "broken", w.minutes, "kicked"))
        room.say(f"I hide the broken {word}.", ruling(leaves=[leave(word, f"The {word} lies hidden in the ash.", secret=True, puts=word)]), who=who)
        check(f"the broken {word} cannot be hidden", state(thing)[0] == "kept" and not listed(thing)["targets"], state(thing))

    # half done, it was seen: nothing is hidden, and the narrator is told so
    for who, name in (("", "a pewter jug"), (SECOND, "a horn spoon")):
        thing, word = lay(name, "It is plain."), name.split()[-1]
        t = room.say(f"I slip the {word} out of sight.", ruling("cost", leaves=[leave(word, f"The {word} lies hidden behind the bench.", secret=True)]), who=who, roll="partial")
        check(f"the {word}, half hidden, is told as hidden", listed(thing)["targets"] and not fact(f"The {word}").data["secret"]
              and word in t.told[0].partition(IN_SIGHT)[2].partition(".")[0], (state(thing), t.told))

    # ---------- too heavy to hide
    for who, name, word in (("", "a stone trough", "trough"), (SECOND, "an iron anvil", "anvil")):
        thing = lay(name, "It would take four to lift it.")
        t = room.say(f"I hide the {word}.", ruling(leaves=[leave(word, f"The {word} lies hidden under sacking.", at="by the wall", secret=True, puts=word)]), who=who)
        f = fact(f"The {word} lies")
        check(f"the {word}, too heavy to hide, is hidden in words", all(listed(thing, x)["targets"] for x in ("", SECOND)) and state(thing) == ("here", "")
              and f is not None and not f.data["secret"] and f.links["on"] == thing.ref, (state(thing), f, t.failures))
        check("...and the narrator is not told it stays in sight", IN_SIGHT in t.told[0] and word in t.told[0].partition(IN_SIGHT)[2].partition(".")[0], t.told)
    crate = lay("a sealed crate", "It is nailed shut.")
    left, op = room.inside(lambda w: holding.move(w, w.acting, next(r for r in holding.reach(w, w.acting, ("lying",)) if r.id == crate.ref), "kept", reach_to="none",
                                                  fact=fact("trough").ref))
    check("the mover itself carries off what is too heavy to move", left is not None and left.why == "heavy" and state(crate) == ("here", ""), (left, op.failure))

    # ---------- 4. who acts
    line = lambda t: next(x for x in t.asked[0].request.splitlines() if x.startswith("THE CHARACTER:"))
    first, second = room.character().name, "Rowan Vale"
    t = room.say("I carve my initials into the table by the hearth.", ruling(leaves=[leave("the corner table", "Initials are carved into the wood.")]))
    check("the ruling is not told who acts", re.match(rf"THE CHARACTER: {re.escape(first)}, level \d", line(t)), line(t))
    t = room.say("I sign the guest book.", ruling(), who=SECOND)
    check("...or is told another's name", line(t).startswith(f"THE CHARACTER: {second}, level ") and f": {first}," not in line(t), line(t))
    who = room.scenes[SECOND].player_of(SECOND)
    hood = items.make("warded_hood", "common", 1)
    who.character.equipment["head"], who.public_persona = hood, PublicPersona(name="Winter Coin", disguise=hood.base)
    t = room.say("I sign the ledger too.", ruling(), who=SECOND)
    check("...or, of one who goes by another name, their own", line(t).startswith("THE CHARACTER: Winter Coin, level ") and second not in t.asked[0].request, line(t))
    CARVED = "I carve my name into the settle."
    room.inside(lambda w: w.advance((12 * 60 - w.minutes) % 1440), SECOND)          # noon: a ruling is kept for a time of day
    room.say(CARVED, ruling("cost"), who=SECOND, roll="failure")
    check("the same line under the same name is asked again", room.say(CARVED, ruling("cost"), who=SECOND, roll="failure").asked == [])
    who.character.inventory.append(who.character.equipment.pop("head"))              # taken off, and still theirs
    t = room.say(CARVED, ruling("cost"), who=SECOND, roll="failure")
    check("...and under another name it is handed the ruling made for the first", len(t.asked) == 1 and second in line(t), len(t.asked))
    t = room.say("I sign the ledger again, bareheaded.", ruling(), who=SECOND)
    check("...and with the disguise off, the name that went with it", line(t).startswith(f"THE CHARACTER: {second}, level "), line(t))

    # ---------- 5. the engine follows the ruling's word for the line (when each is meant is the wording's, measured on the bench)
    for who, name in (("", first), (SECOND, second)):
        MARK = f"A chalk cross marks the table for {name}."
        n = len(room.facts())
        t = room.say("Could I mark the table with chalk?", ruling(doing=ASKS, works="You would need only a bit of chalk.", leaves=[leave("the corner table", MARK)]), who=who)
        check("a line ruled as only asked is done", len(room.facts()) == n and t.minutes == 0 and "THE PLAYER ONLY ASKS" in t.told[0], (t.told, t.failures))
        t = room.say("When the room is quiet I'll mark the table with chalk.", ruling(leaves=[leave("the corner table", MARK)]), who=who)
        check("a line ruled as done now is only answered", fact(MARK) is not None and t.minutes > 0 and "it works" in t.told[0], (t.told, t.failures))
        offered = {tuple(v["properties"]["doing"]["enum"]) for v in t.asked[0].schema["anyOf"]}
        check("...or the ruling is offered other words for it", offered == {(act.DOES, act.DOES_ASKS, ASKS)}, offered)
    own = act.SYSTEM3[act.SYSTEM3.index("  doing:"):act.SYSTEM3.index("  sense:")]
    check("the instructions name other words than the grammar takes", all(f'"{word}"' in own for word in (act.DOES, act.DOES_ASKS, act.ASKS)), own)
    r = act.shape3(ws, room.seen_by())
    try:
        r.model_validate({"reads": "They ask of it.", "doing": "only asks", "sense": "no", "answer": "No.", "requires": [], "instead": []},
                         context=act.context(ws, room.seen_by()))
        old = True
    except ValueError:
        old = False
    check("...or the contract takes a word the grammar does not", not old)

T, c, P = act.targets.targets_for(ws, ws.acting), room.character(), ws.world.places[PLACE]
listing = lambda rows: "\n".join(f"  {x}" for x in rows)
shipped = (f"PLACE: {P.name} ({P.type}{', ' + P.biome if P.biome else ''}{', dangerous' if P.danger else ''})\n"
           f"TARGETS (what the act can name, by code):\n{listing(T.lines())}\n"
           f"THE CHARACTER: level {c.level} {c.custom_class or c.archetype.value}; carries {', '.join(i.name for i in c.equipment.values()) or 'nothing'};"
           f" in the pack {', '.join(inventory.label(i) for i in c.inventory) or 'nothing'}; abilities {', '.join(a.name for a in c.actives)}\n"
           f"WHAT THEY CAN DO BEYOND THE ORDINARY: {', '.join(sorted(act.means(ws, ws.acting))) or 'none'}\n"
           f"CAPABILITIES:\n{listing(f'{k}: {v["about"]}' for k, v in R.C.items())}\n"
           f"CHECKS: {', '.join(sorted(checks.CHECKS))}, or an attribute ({', '.join(R.ATTRS)})\n"
           f"CHANGES:\n{listing(f'{k}: on {", ".join(v["lands_on"])}' for k, v in act.targets.CH['changes'].items())}\n"
           f"BECOMES (a part's state): {', '.join(features.F['becomes'])}\n"
           f"FAIL: {', '.join(act.A['fails'])}\nROLES: {', '.join(ws.world.invented_roles())}\n"
           f"THE LAST PASSAGE: {ws.recent_narration[-1]}\n\nTHE PLAYER TRIES: I hum.\nTHEIR WORDS: \"I hum.\"")
off = act.request(ws, ws.acting, T, "I hum.", "I hum.")
check("with the key off the request is not what it was", off == shipped, [(a, b) for a, b in zip(off.splitlines(), shipped.splitlines()) if a != b][:3])
check("the data does not hold together", data_check.check() == [], data_check.check()[:5])
finish()
