"""(f1025) A thing a standing fact holds here is here: a pick-up that names it, by one who owns no such thing, is never told the game
has none of it. Found live: a second character, who carries no staff, pulled the first's quarterstaff out of the door handles; the step
was read as a pick-up of "ash quarterstaff" and answered "You find no ash here to pick up.", because a thing the game counts that is not
the character's own was refused before anyone looked at what stands here. And one who takes what another left takes it, not "back".
Each check is named by the fault it catches. Run: python tools/sim/kept_named_1025_test.py"""
import sys

sys.path.insert(0, ".")
sys.path.insert(0, "tools/sim")
from leaves_stage_1002 import KEY, SECOND, Room, check, finish, leave, ruling

room = Room("kept_named_1025")
BAR = leave("the double doors", "An ash quarterstaff is slid through both handles.", ["ash quarterstaff"], blocks=True)
FREE = ruling(works="The staff slides free.", gone=["An ash quarterstaff is slid through both handles."])


def bare(who: str) -> None:
    """This character carries no staff of their own."""
    p = room.store.load_player(who) if who else room.scenes[""].player_of(room.scenes[""].acting)
    p.character.equipment = {}
    room.store.save_player(p, who) if who else room.store.save_player(p)
    if who:
        room.seat()


def told(t) -> str:
    return " ".join(t.shown + t.told + [str(r.get("say")) for r in t.rows])


with KEY():
    room.say("I hum a tune.", ruling())
    # the first character bars the doors; the second, with no staff of their own, pulls it out
    room.say("I slide my quarterstaff through the two handles to keep the doors shut.", ruling(works="It holds.", leaves=[BAR]))
    bare(SECOND)
    t = room.say("I pull the staff out of the handles.", FREE, who=SECOND, kind="pick_up", item="ash quarterstaff")
    check("a kept thing named by one who owns none is told the game has none of it", "You find no" not in told(t) and len(t.asked) == 1, (t.shown, t.rows))
    check("...or the ruling it is handed to cannot end what holds it (the doors are shut no more; the staff lies here)",
          not any(f.data["shuts"] for f in room.facts()) and any("lying here" in x and "ash quarterstaff" in x for x in t.shown), ([f.data["what"] for f in room.facts()], t.shown))
    # what lies loose here, taken by name, natively: the taker never had it
    room.reopen()
    bare(SECOND)
with KEY():
    t = room.say("I take the ash quarterstaff.", None, who=SECOND, kind="pick_up", item="ash quarterstaff")
    check("one who takes what another left is told they took it back (the receipt)", any("Now in" in x and "ash quarterstaff" in x for x in t.shown)
          and not any("Back in" in x for x in t.shown), t.shown)
    check("...or the narrator is", any(str(r.get("say")) == "The player took ash quarterstaff." for r in t.rows), [r.get("say") for r in t.rows])
    check("...or it is not theirs now", room.where("STAFFA") in (["second pack"], ["second worn"]), room.where("STAFFA"))
    room.say("I slide my quarterstaff through the two handles again.", ruling(works="It holds.", leaves=[BAR]), who=SECOND)
    held = room.where("STAFFA")
    t = room.say("I take the ash quarterstaff.", None, who=SECOND, kind="pick_up", item="ash quarterstaff")
    check("one who takes back what they left themselves is not told so", held == ["fact standing"] and any("Back in" in x for x in t.shown)
          and any(str(r.get("say")) == "The player took back ash quarterstaff." for r in t.rows), (held, t.shown, [r.get("say") for r in t.rows]))
    # coin the same: the one who put it by takes it back, another takes it
    PURSE = leave("the double doors", "A few coins are tucked behind the door post.", coin=(3, "silver"))
    room.say("I tuck three silver behind the door post.", ruling(works="The coins are out of sight.", leaves=[PURSE]))
    t = room.say("I take the coins from behind the door post.", None, who=SECOND, kind="pick_up", item="coins")
    check("one who takes coin another put by is told it is back in their purse", any("Now in your purse" in x for x in t.shown) and not any("Back in" in x for x in t.shown)
          and any(str(r.get("say")).startswith("The player took 3 silver") for r in t.rows), (t.shown, [r.get("say") for r in t.rows]))
    room.say("I tuck three silver behind the door post.", ruling(works="The coins are out of sight.", leaves=[PURSE]))
    t = room.say("I take the coins from behind the door post.", None, kind="pick_up", item="coins")
    check("one who takes back their own coin is not told so", any("Back in your purse" in x for x in t.shown)
          and any(str(r.get("say")).startswith("The player took back 3 silver") for r in t.rows), (t.shown, [r.get("say") for r in t.rows]))
with KEY(False):
    room.reopen()
    bare(SECOND)
    t = room.say("I pull the staff out of the handles.", None, who=SECOND, kind="pick_up", item="ash quarterstaff")
    check("key off: a counted thing not here is told as ever", len(t.asked) == 0, (len(t.asked), t.shown))
finish()
