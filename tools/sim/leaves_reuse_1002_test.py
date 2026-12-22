"""(f1002) The same act is ruled the same only while all the ruling was shown is as it was (engine/act.py Scene.state). Protocol 3's answer
does not name what an act rested on, so a ruling that left nothing was handed back after its table had fallen or its listener had gone.
Each check is named by that fault; each has its converse, the unchanged scene that must ask no second call.
Run: python tools/sim/leaves_reuse_1002_test.py"""
import sys

sys.path.insert(0, ".")
sys.path.insert(0, "tools/sim")
from leaves_stage_1002 import KEY, SECOND, Room, check, finish, ruling
from core.models import Item
from engine import features

room = Room("leaves_reuse_1002")
calls = lambda line, answer=None, who="": len(room.say(line, answer or ruling(), who=who).asked)


def once(line, who="", answer=None):
    """The line asked for the first time, then not again."""
    first, again = calls(line, answer, who), calls(line, answer, who)
    check(f"'{line}' in an unchanged scene is asked again", (first, again) == (1, 0), (first, again))


with KEY():
    DANCE, TELL, CUT = "I dance on the corner table.", "I tell the cook she sings well.", "I cut the cord with my shears."
    NO = ruling("no", answer="They pat the belt and find no shears there.")
    once(CUT, SECOND, NO)
    room.inside(lambda ws: ws.to_pack(Item(uid="SHEARS", base="dagger", name="shears")), who=SECOND)
    check("a no for want of a thing stands once they have it", calls(CUT, NO, SECOND) == 1)

    once(DANCE)
    room.inside(lambda ws: features.change(ws, ws.store.load_entity(room.table.ref), "collapsed", "success"))
    check("a kept ruling is used again after the part it stood on changed", calls(DANCE) == 1 and calls(DANCE) == 0)

    once(TELL)
    def leaves_town(ws):
        cook = next(n for n in ws.present if n.role == "cook")
        cook.location = "trading_square"
        ws.store.save_npc(cook)
        row = ws.store.load_place(room.place)
        row.residents = [i for i in row.residents if i != cook.id]
        ws.store.save_place(row)
        ws.present, ws.residents = ([n for n in people if n.id != cook.id] for people in (ws.present, ws.residents))
        return cook.id
    cook, _ = room.inside(leaves_town)
    again = room.say(TELL, ruling())
    check("...after the person it spoke to left", len(again.asked) == 1 and cook not in
          {t.ref for t in room.seen_by().rows}, (len(again.asked), [t.line for t in room.seen_by().rows]))
finish()
