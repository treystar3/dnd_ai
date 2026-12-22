"""(f1022) A yes or a cost that names a power the character lacks is sent back once: the ruling's own instructions call that a no, so it
must say no, or need no power. Found live: "I coax the stray dog over, adopt it and call it Biscuit" came back a cost that named
speak_with_beasts, and the engine refused it in that power's words. After the one retry the engine's reading stands as it always did
(f618). Each check is named by the fault it catches, on a line of each character's, through the real turn.
Run: python tools/sim/leaves_power_1022_test.py"""
import sys

sys.path.insert(0, ".")
sys.path.insert(0, "tools/sim")
from leaves_stage_1002 import KEY, SECOND, Room, check, finish, leave, ruling
from engine import ruling as R

room = Room("leaves_power_1022")
LACKING = R.C["speak_with_beasts"]["lacking"]


def one_then(first, then):
    """A ruling that answers `first`, and `then` once it has been sent back."""
    seen = []

    def answer(u):
        seen.append(u)
        return (first if len(seen) == 1 else then)(u)
    return answer


with KEY():
    room.say("I hum a tune.", ruling())
    for who, name in (("", "Biscuit"), (SECOND, "Bramble")):
        NAMED = f"The stray dog answers to {name}."
        wrong = ruling("cost", requires=["speak_with_beasts"], works="The dog comes to the bread.", leaves=[leave("here", NAMED, called=name)])
        right = ruling("cost", works="The dog comes to the bread.", leaves=[leave("here", NAMED, called=name)])
        t = room.say(f"I coax the stray dog over with bread and call it {name}.", one_then(wrong, right), who=who)
        said = " ".join(t.shown + t.told + [str(r.get("say")) for r in t.rows])
        check(f"an ordinary act named a power is refused in that power's words ({name})", LACKING not in said and any(f.data["what"] == NAMED for f in room.facts()),
              (t.shown, t.rows, t.failures))
        check("...or is not sent back once, with the reason", len(t.asked) == 2 and t.asked[1].retry and not t.asked[0].retry, [a.retry for a in t.asked])
        t = room.say("I ask the dog what it saw last night.", one_then(ruling("cost", requires=["speak_with_beasts"], works="The dog tells you of a man with a lantern."),
                                                                      ruling("no", answer="The dog only wags its tail.")), who=who)
        said = " ".join(t.shown + t.told + [str(r.get("say")) for r in t.rows])
        check("an act that is the power, sent back, is done all the same", any(r.get("kind") == "refused" for r in t.rows) and "only wags its tail" in said
              and "man with a lantern" not in said, (t.shown, t.told, t.rows))
        stubborn = ruling("cost", requires=["speak_with_beasts"], works="The dog tells you of a man with a lantern.")
        t = room.say("I ask the dog who fed it.", stubborn, who=who)
        said = " ".join(t.shown + t.told + [str(r.get("say")) for r in t.rows])
        check("a ruling that insists is granted, or asked without end (sent back, then the looser last pass: three asks)", len(t.asked) == 3
              and any(r.get("kind") == "refused" for r in t.rows) and LACKING in said, (len(t.asked), t.shown, t.rows))
    t = room.say("I breathe underwater and swim down.", ruling("cost", requires=["water_breathing"], works="You swim down."), who=SECOND)
    check("a power that something stands in for is sent back (it is done the plain way, as before)", len(t.asked) == 1 and any("Attempt" in x for x in t.shown),
          (len(t.asked), t.shown))
    from engine import act
    t = room.say("Could I ask the dog what it saw?", ruling(doing=act.ASKS, requires=["speak_with_beasts"], works="You would need to speak its tongue."), who=SECOND)
    check("a line that only asks is sent back for a power nobody used", len(t.asked) == 1 and any("ONLY ASKS" in x for x in t.told), (len(t.asked), t.told))
    me = room.character("")
    me.capabilities = [*getattr(me, "capabilities", []), "speak_with_beasts"]
    room.store.save_player(room.scenes[""].player_of(room.scenes[""].acting))
    t = room.say("I ask the dog where the bone is.", ruling(requires=["speak_with_beasts"], works="The dog leads you to the hearth."))
    check("one who has the power is sent back, or refused", len(t.asked) == 1 and not any(r.get("kind") == "refused" for r in t.rows), (len(t.asked), t.rows))
finish()
