"""(f1123) What somebody tells of their own is told to all who stand there, each time it is said aloud; who asked for it is kept beside, and only one who
has asked is told more of it unasked. That somebody died is no reason given for the draught, and a word about a belt is neither."""
from maren_day import HALL, HER, M, check, finish, game, line, stub
import simlib
from engine import presence, regard
from npc import unasked, voiced

voiced.V["enabled"] = True

shown = {r["id"]: tuple(r["shown"]) for r in M["npc"]["knows"] if "shown" in r}
told = lambda words: sorted(i for i in ("why_drink", "ansa_died", "sword") if unasked.holds_it(unasked.spoken(words), shown[i]))
for words, want in (("Keep it on your belt.", []), ("Ansa died.", ["ansa_died"]), ("She died with a full one on her.", ["ansa_died", "why_drink"]), ("They found her with hers still on her belt.", ["ansa_died", "why_drink"]), ("It was hers. Ansa Pike.", ["sword"])):
    check(f"1. {words!r} tells {want}", told(words) == want, told(words))
g, ws = game("asked_or_heard_1123", location=HALL)
line(ws)                                                    # she says who she is
two = simlib.stood_beside(ws, "vessa")
one, other = ws.player.character, two.character
real_talk = ws.on_talk


def both(*a, **k):
    ws.characters = lambda: [one, other]                    # the other stands there while it is said
    try:
        return real_talk(*a, **k)
    finally:
        del ws.characters


ws.on_talk = both
her = lambda: ws.mentor_record()
with ws.operation("test", ""):
    h = next(n for n in ws.present if n.id == HER)
    regard.own(h, one.id).met = regard.own(h, other.id).met = True
    ws.store.save_npc(h)
REPLY = {"speech": "It was Ansa Pike's. She called it the plank.", "reveals": ["sword"]}
kept = stub.a_NPCReply if hasattr(stub, "a_NPCReply") else None
stub.a_NPCReply = lambda u, k: {**(kept(u, k) if kept else {}), **REPLY}
line(ws, "I ask Maren whose sword that was.", kind="talk", target=HER, speech="Whose sword was that?")
mine, theirs = regard.of(her(), one.id), regard.of(her(), other.id)
check("2. asked and told: kept as asked for one, as heard for the other", "sword" in mine.told and "sword" in mine.drew and "sword" in theirs.told and not theirs.drew, (mine.told, mine.drew, theirs.told, theirs.drew))
with ws.operation("test", ""):
    h = next(n for n in ws.present if n.id == HER)
    regard.own(h, other.id).told = []
    ws.store.save_npc(h)
line(ws, "I ask Maren again whose sword that was.", kind="talk", target=HER, speech="Whose sword was that, again?")
check("...told again to the one who knew it, the other hears it", "sword" in regard.of(her(), other.id).told, regard.of(her(), other.id).told)
own = next(r for r in M["day"] if r["id"] == "own")
true = {"event": "beside", "stretch": 2, "opened": False, "several": False}
check("3. more of it unasked is for the one who asked", unasked.holds(own, {**true, "drew": mine.drew}, mine.told) and not unasked.holds(own, {**true, "drew": []}, ["sword"]), own["when"])
g.close()
finish()
