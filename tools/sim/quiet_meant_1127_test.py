"""(f1127) A person told to be quiet is asked for quiet, whatever reason of their own the speaker gives; for a reason out there it is a warning, which
asks for no peace and takes none back. To one who has asked her for quiet the mentor says what they need to know where nobody is in danger, and the
table's check holds every such row to say whom it is for."""
from maren_day import DAY, HALL, HER, M, check, finish, game, hers, line
from engine import company, mentor, regard

FORMS = ["maren", "maren holt"]
for said in ("Be quiet, I'm trying to think.", "Shut up. I'm tired.", "Maren, be quiet. I mean it.", "Quiet, my head hurts.", "Can you be quiet? I need to think."):
    check(f"1. asked for quiet: {said}", company.hushes(said, FORMS) and not company.warns(said, FORMS))
for said in ("Keep quiet, there's something in the trees.", "Quiet, they're close.", "Hush, I hear a wolf.", "Be quiet, you'll wake him."):
    check(f"...a warning: {said}", company.warns(said, FORMS) and not company.hushes(said, FORMS))
for said in ("It's quiet out here.", "Quiet, isn't it?", "How are you?"):
    check(f"...neither: {said}", not company.warns(said, FORMS) and not company.hushes(said, FORMS))

g, ws = game("quiet_meant_1127", location=HALL, guild_rank="F", mentor={"stage": "done", "troll_done": True, "troll_at": -3 * DAY, "paid": 240, "keepsake": "fox", "given": ["draught", "hers", "keepsake"]})
me = lambda: ws.player_of(ws.acting)
with ws.operation("test", ""):
    her = hers(ws)
    regard.meet(her, ws.acting, ws.minutes).name_known = True
    ws.store.save_npc(her)
    ws.mentor_put(her, HALL)
talk = lambda text: line(ws, text, kind="talk", target=HER, speech=text)
talk("Leave me alone.")
talk("Be quiet, I'm trying to think.")
check("2. asked twice, it is asked", [*me().hushed] == [HER], me().hushed)
talk("Keep quiet, there's something at the door.")
check("...a warning takes it back no more than it asks it", [*me().hushed] == [HER], me().hushed)
talk("How is the letter?")
check("...a question does", not me().hushed, me().hushed)
seen, true = regard.own(hers(ws), ws.acting), lambda event, **more: mentor.true_of(event, regard.own(hers(ws), ws.acting), hers(ws), ws.world, ws.minutes, me(), **more)
for event in ("paid", "hall"):
    quiet, open_ = (mentor.moment_of({**true(event, **({} if event == "hall" else {k: False for k in mentor.EVENTS["paid"]})), "handed": "keepsake", "hushed": h}, "Maren", type(seen)(), me()) for h in (True, False))
    check(f"3. the carving at {event}: given, said what it is, and nothing of herself or her table", quiet and quiet.id == "parting" and len(quiet.tells) == 1 and "peace" in quiet.happened and "chair" not in str(quiet) and quiet.hands, quiet)
    check(f"...not asked for quiet, all of it", open_ and len(open_.tells) == 3, open_)
g.close()
rows = [{k: v for k, v in r.items()} for r in M["day"]]
check("4. the table as it is has no fault", mentor._event_problems(rows, M["gives"]) == [], mentor._event_problems(rows, M["gives"]))
bad = [{**r, "when": {k: v for k, v in r["when"].items() if k != "hushed"}} if r["id"] == "mug" else r for r in rows]
check("...a row that does not say whom it is for has one", len(mentor._event_problems(bad, M["gives"])) == 1 and "quiet" in mentor._event_problems(bad, M["gives"])[0], mentor._event_problems(bad, M["gives"]))
finish()
