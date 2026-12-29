"""(f1095) Sitting with Maren and saying nothing. The first quiet stretch is only quiet. (f1111) After that nothing is due: now and then she says one
thing in a sitting, of what they have just been through, or something of her own to one who has asked about her before; as often she says none. Who
does not sit with her hears none of it, who asks for quiet has quiet, it is over when they go, and with no call to find the words nothing is said."""
import sys
sys.path.insert(0, "tools/sim")
from maren_day import ASKED, DAY, HALL, HER, M, SILENT, SQUARE, at, by_her, check, end_troll, find, finish, game, hers, line, opened, skin, told, to_wood, win  # noqa: E402
import maren_day                                                                           # noqa: E402
from engine import company, data_check, mentor, regard                                     # noqa: E402
from npc import voiced                                                                     # noqa: E402

check("0. the tables are sound", data_check.check() == [], data_check.check())
planted = lambda **change: [x for x in mentor.problems({**M, "day": [{**r, **change} if r["id"] == "own" else r for r in M["day"]]}) if "lets_out" in x or "often" in x]
check("...refused: a thing she does not know, one with nothing that shows it was told, and no chance of it", planted(lets_out=["nothing"]) and planted(lets_out=["ranks"])
      and planted(often=0) and not planted())
OWN = next(r for r in M["day"] if r["id"] == "own")
TODAY = [r for r in M["day"] if r["id"] == "beside"]
OFTEN = OWN["often"], TODAY[0]["often"]


def always(yes=True):
    """Whether what she may say at a quiet moment is said every time, for a check of what it is."""
    OWN["often"], TODAY[0]["often"], TODAY[1]["often"] = (100, 100, 100) if yes else (OFTEN[0], OFTEN[1], OFTEN[1])


KNOWS = {r["id"]: r for r in M["npc"]["knows"]}
SAYS = {"text": ""}
maren_day.stub.a_NPCVoice = lambda u, k: {"passage": SAYS["text"]}


def sit(ws, text="I sit quietly beside Maren.", kind="wait", **step):
    n = len(ASKED)
    got = line(ws, text, kind=kind, **({"target": HER} | step))
    return by_her(got), next((a.text for a in ASKED[n:] if a.title == "NPCVoice"), "")


# ---------------------------------------------------------------- 1. after the troll
g, ws = game("quiet_beside_1095")
to_wood(ws)
find(ws)
win(ws)
skin(ws)
end_troll(ws, give=True)
voiced.V["enabled"] = True
heard, req = sit(ws)
check("1. the first quiet stretch is quiet, and nobody is asked for words", (heard, req) == ("", "") and ws.company_of(ws.acting)["quiet"] == 1, (heard, req))
check("...and she is seen sitting with them", "close by you" in next(n.activity for n in ws.present if n.id == HER), [n.activity for n in ws.present])
always()
heard, req = sit(ws)
check("...the second is where she may say something, of what they have just been through; with no call it stays unsaid", heard == "" and "into her while both her hands were full" in req and "beside" not in told(ws), (heard, req, told(ws)))
check("...and is handed nothing of Ansa for it", "Ansa" not in req.split("KNOW")[-1], req)
g.close()

SILENT.discard("NPCVoice")
g, ws = opened("quiet_beside_1095")
ws.end_company(ws.acting)
SAYS["text"] = '"You had the flask out before I asked." Maren turns the kindling over.'
sit(ws)
heard, req = sit(ws)
check("...with a call, she says it, and it is said once", "before I asked" in heard and told(ws).count("beside") == 1, (heard, told(ws)))
heard, req = sit(ws)
check("...the third is quiet again", (heard, req) == ("", ""), heard)
check("...as is all the rest of that sitting", [sit(ws) for _ in range(3)] == [("", "")] * 3)
g.close()

# ---------------------------------------------------------------- 1b. (f1111) nothing about it is due
always(False)
said_at = []
for start in range(10):
    g, ws = opened("quiet_beside_1095")
    with ws.operation("test", ""):
        her = hers(ws)
        regard.own(her, ws.acting).told = [x for x in regard.own(her, ws.acting).told if x != "beside"]
        ws.store.save_npc(her)
        ws.store.meta.minutes += start
        ws.reread_here()
    ws.end_company(ws.acting)
    said_at.append(next((n for n in range(1, 6) if sit(ws)[1]), 0))
    g.close()
check("1b. ten sittings after the troll: she speaks at the second quiet, or a later one, or not at all", 1 not in said_at and len({*said_at}) >= 3, said_at)
always()
g, ws = opened("quiet_beside_1095")
with ws.operation("test", ""):
    her = hers(ws)
    regard.own(her, ws.acting).told = [x for x in regard.own(her, ws.acting).told if x != "beside"]
    ws.store.save_npc(her)
    ws.reread_here()
ws.end_company(ws.acting)
sit(ws)
maren_day.stub.plan, n = [{"kind": "wait", "target": HER}, {"kind": "move", "destination": SQUARE}], len(ASKED)
ws.play("I sit beside Maren for another ten minutes. Then I head back to Parth.")
maren_day.stub.plan = None
check("...sat down and gone in one line, what she might have said there is not said on the road", ws.player.location != "greywood" and not [a for a in ASKED[n:] if a.title == "NPCVoice" and "since either of you" in a.text], (ws.player.location, [a.text[-300:] for a in ASKED[n:]]))
g.close()

# ---------------------------------------------------------------- 2. asked for quiet
for n, (first, then) in enumerate((("I sit quietly beside Maren.", 'I say "Leave me alone for a bit."'), ("I sit beside Maren. I don't want to talk.", ""))):
    g, ws = opened("quiet_beside_1095")
    ws.end_company(ws.acting)
    with ws.operation("test", ""):
        her = hers(ws)
        regard.own(her, ws.acting).told = [x for x in regard.own(her, ws.acting).told if x != "beside"]
        ws.store.save_npc(her)
        ws.reread_here()
    sit(ws, first)
    if then:
        line(ws, then, kind="talk", target=HER, speech="Leave me alone for a bit.")
    heard = [sit(ws)[0] for _ in range(3)]
    check(f"2. {then or first!r}: she leaves them be, however long they sit", heard == [""] * 3 and HER in ws.player.hushed, (heard, ws.player.hushed))
    line(ws, "Do you have any family?", kind="talk", target=HER, speech="Do you have any family?")
    check("...until they speak to her again", HER not in ws.player.hushed, ws.player.hushed)
    g.close()

# ---------------------------------------------------------------- 3. days later, at her table
g, ws = game("quiet_beside_1095_hall", location=HALL, guild_rank="F", mentor={"stage": "done", "troll_done": True, "troll_at": -3 * DAY, "paid": 240, "keepsake": "fox", "given": ["draught", "hers", "keepsake"]})
with ws.operation("test", ""):
    her = hers(ws)
    regard.meet(her, ws.acting, ws.minutes).told = [r["id"] for r in M["day"] if r["id"] != "own"]
    ws.store.save_npc(her)
    ws.mentor_put(her, HALL)
always()
sit(ws)
check("3. a character who has never asked about her is told nothing of hers, however long they sit", [sit(ws) for _ in range(3)] == [("", "")] * 3)
with ws.operation("test", ""):
    her = hers(ws)
    regard.own(her, ws.acting).told += ["wood"]
    ws.store.save_npc(her)
    ws.reread_here()
check("...nor is one who has only overheard it (f1123)", [sit(ws) for _ in range(3)] == [("", "")] * 3)
with ws.operation("test", ""):
    her = hers(ws)
    regard.own(her, ws.acting).drew += ["wood"]                                             # "What are you carving?"
    ws.store.save_npc(her)
    ws.reread_here()
always(False)
drawn, left = [], 0
for i in range(40):
    at(ws, 240)
    ws.end_company(ws.acting)
    sit(ws)
    SAYS["text"] = '"I like this chair." Maren looks at the door.'                          # words that hold none of it
    heard, req = sit(ws)
    if not req:
        left += 1
        continue
    drawn += [i for i, r in KNOWS.items() if i in OWN["lets_out"] and r["text"].split(".")[0] in req]
check("...one who has: forty sittings at her table, and now and then she leaves it, and what comes is not always the same thing", 15 < left < 36 and len({*drawn}) >= 3 and len(drawn) == 40 - left, (left, drawn))
check("...what her words did not hold has not been told", not {*OWN["lets_out"]} & {*told(ws)}, told(ws))
check("...missing Ansa is nothing to anybody who has never heard of her", "misses" not in drawn, drawn)
always()
of, OWN["lets_out"] = OWN["lets_out"], ["sword"]
SAYS["text"] = '"This was Ansa\'s. She called it the plank." Maren puts the knife down.'
ws.end_company(ws.acting)
sit(ws)
heard, req = sit(ws)
check("...what they do hold is told, by the fact's own name, so that it is not let out twice and is known when they ask", "plank" in heard and "sword" in told(ws) and "own" not in told(ws), (heard, told(ws)))
sit(ws)
check("...and with nothing left to let out, it is quiet", sit(ws) == ("", ""))
OWN["lets_out"] = of

# ---------------------------------------------------------------- 4. with anybody else it is quiet
at(ws, DAY + 240)
clerk = ws.clerk_here()
ws.end_company(ws.acting)
n = len(ASKED)
for _ in range(2):
    line(ws, "I sit with the clerk.", kind="wait", target=clerk.id)
check("4. two quiet stretches with the clerk are two quiet stretches", ws.company_of(ws.acting).get("quiet") == 2 and not [a for a in ASKED[n:] if a.title == "NPCVoice"], ws.company_of(ws.acting))
g.close()
finish()
