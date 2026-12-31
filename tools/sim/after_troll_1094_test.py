"""(f1094) Once the troll is dead nothing is set: no fire, no hour, nobody made to sit. What she says goes by what this character did, she has been
through it with them for as long as it is fresh, and whatever she knows of Ansa Pike is answered whenever it is asked for, a fact at a time, each
told once her words hold it. Asking somebody to stop a while may be answered as people answer ("Not at all")."""
import re
import sys
sys.path.insert(0, "tools/sim")
from maren_day import ASKED, DAY, HALL, HER, M, SILENT, WOOD, by_her, check, end_troll, find, finish, fought, game, hers, line, opened, skin, told, to_wood, win  # noqa: E402
from engine import company, data_check, mentor, regard                                     # noqa: E402
from npc import unasked, voiced                                                            # noqa: E402
import maren_day                                                                           # noqa: E402
import simlib                                                                              # noqa: E402

# ---------------------------------------------------------------- 1. the table
after = [r for r in M["day"] if r["when"].get("fight") == "troll" and r["when"]["event"] == "won"]
SET = re.compile(r"\b(?:fire|hour|sit|sits|sitting|sat|rest|resting)\b", re.I)
said_of = lambda row: [x for _, x in voiced.strings({**row, **({"asks": {k: v for k, v in row["asks"].items() if k != "says"}} if row.get("asks") else {})})]      # (f1126) what tells that it was asked is no word of the request
check("1. nothing she is to say of the dead troll sits anybody down, lights a fire or names an hour",
      after and not [x for r in after for x in said_of(r) if SET.search(x)], [x for r in after for x in said_of(r) if SET.search(x)])
check("...and nothing of hers waits for an hour's rest", not [r["id"] for r in M["day"] if r["when"]["event"] == "rested"])
check("...her old lines are kept from the call that writes her words", all(r.get("fallback_only") for r in after))
check("...the tables are sound", data_check.check() == [], data_check.check())
bad = {"id": "x", "when": {"event": "hall"}, "happened": "You come in.", "tells": [{"tell": "it is wet out"}]}
check("...a tell may be without a line only where her lines are kept from the call", unasked.table_problems([bad], {}, ("event",)) and not unasked.table_problems([{**bad, "fallback_only": True}], {}, ("event",)))

# ---------------------------------------------------------------- 2. four characters who did four things
SAID = {"give": "you got the draught into her", "drink": "you drank a healing draught yourself", "keep": "still in your pack", "both": "you also got the draught into her"}


def after_the_troll(how):
    name = f"after_troll_1094_{how}"
    g, ws = game(name)
    to_wood(ws)
    find(ws)
    win(ws)
    skin(ws)
    fought(ws, "I set my guard.", kind="defend")
    if how in ("drink", "both"):
        fought(ws, "I drink the healing draught.", kind="item", item="healing draught", buff_for="self")
    if how == "both":
        fought(ws, "I set my guard.", kind="defend")
    n = len(ASKED)
    if how in ("give", "both"):
        fought(ws, "I give Maren the healing draught.", kind="item", item="healing draught", buff_for=HER)
    got = end_troll(ws)[-1]
    return g, ws, got, [a.text for a in ASKED[n:] if a.title == "NPCVoice"][-1]


games = {}
for how in SAID:
    g, ws, got, req = after_the_troll(how)
    check(f"2. {how}: she is told what this character did, and nothing of a fire", SAID[how] in req and not SET.search(req.split("WHAT HAS HAPPENED")[-1]) and "nearly like this" not in req, req)
    me = ws.player.mentor
    check(f"...{how}: both are kept of it, who gave and who drank", (me["gave_draught"], me["drank_draught"]) == (how in ("give", "both"), how in ("drink", "both")), me)
    now = next(n.activity for n in ws.present if n.id == HER)
    check(f"...{how}: she is seen at something, on her feet or not", "bit of wood" in now and not SET.search(now) and ("flask" in now) == me["gave_draught"], now)
    lately = " ".join(mentor.knows("Shall we go?", ws.player, regard.of(hers(ws), ws.acting), hers(ws), ws.world, ws.minutes).stands)
    check(f"...{how}: whatever she is asked now, she has just been through it with them", "troll" in lately and ("into her" in lately) == me["gave_draught"] and ("drank" in lately) == me["drank_draught"], lately)
    games[how] = (g, ws, got)
check("...with no call to write it, one who only drank hears nothing, and one who gave is thanked", by_her(games["drink"][2]) == "" and "Thank you" in by_her(games["both"][2]) and "trolldead" not in told(games["drink"][1]),
      (by_her(games["drink"][2]), by_her(games["both"][2])))
check("...she remembers them drinking", any("drank a healing draught" in m.text for m in hers(games["drink"][1]).memories), [m.text for m in hers(games["drink"][1]).memories])

# ---------------------------------------------------------------- 3. where they go now is theirs
g, ws, _ = games["give"]
got = line(ws, "I walk back to the guild house in Parth.", kind="move", destination=HALL)
check("3. one who heads straight back does, with her beside them", ws.player.location == HALL and hers(ws).location == HALL and not re.search(r"\b(?:fire|sit)\b", by_her(got)), by_her(got))
g.close()
g, ws, _ = games["keep"]
o = len(told(ws))
got = line(ws, "I rest here for an hour.", kind="wait", wait_minutes=60)
check("...an hour's rest brings on nothing of hers", by_her(got) == "" and len(told(ws)) == o, by_her(got))
with ws.operation("test", ""):
    ws.store.meta.minutes += DAY
lately = " ".join(mentor.knows("Shall we go?", ws.player, regard.of(hers(ws), ws.acting), hers(ws), ws.world, ws.minutes).stands)
check("...and the day after it is no longer what has just happened", "troll" not in lately, lately)
g.close()

# ---------------------------------------------------------------- 4. Ansa Pike, asked after at any time
g, ws = game("after_troll_1094_ansa", location=HALL, guild_rank="F")
with ws.operation("test", ""):
    her = hers(ws)
    mine = regard.meet(her, ws.acting, ws.minutes)
    mine.name_known = True
    ws.store.save_npc(her)
    ws.mentor_put(her, HALL)
voiced.V["enabled"] = True
SILENT.discard("NPCVoice")
PASSAGE = [""]
maren_day.stub.a_NPCVoice = lambda u, k: {"passage": PASSAGE[0]}
ALL = {r["id"]: r for r in M["npc"]["knows"]}


def ask(said, picks, passage):
    maren_day.stub.reply_extra, PASSAGE[0], n = {"speech": "I'd have to think about that one.", "reveals": picks}, passage, len(ASKED)
    try:
        line(ws, said, kind="talk", target=HER, speech=said)
    finally:
        maren_day.stub.reply_extra = None
    return next((a.text for a in ASKED[n:] if a.title == "NPCVoice"), "")


own = lambda said: mentor.knows(said, ws.player, regard.of(hers(ws), ws.acting), hers(ws), ws.world, ws.minutes)
check("4. asked on the first day whose the sword was, she has it to answer with, and has not to wait for a fire",
      "sword" in own("Whose sword was that?").asked and "misses" not in dict(own("Do you miss her?").rows) and not [r["id"] for r in ALL.values() if "story for a fire" in r["text"]], own("Whose sword was that?"))
req = ask("Whose sword was that?", ["sword"], '"It\'s heavy, is what it is." Maren shifts the strap.')
check("...what she knows of it reaches the call that finds her words", "Ansa called it the plank" in req, req[-700:])
check("...an answer that keeps it back has told them nothing", "sword" not in told(ws), told(ws))
ask("Whose sword was that?", ["sword"], '"Ansa Pike\'s. She called it the plank." Maren shifts the strap.')
check("...one that says it has, that fact and no other", "sword" in told(ws) and not {"ansa_died", "sword_hers", "why_drink", "misses"} & {*told(ws)}, told(ws))
check("...and asked again, she knows that she has said so", "She has told you this already." in dict(own("Whose sword was that?").rows)["sword"], own("Whose sword was that?").rows)
ask("What happened to Ansa?", ["ansa_died"], '"They found her with a full draught on her belt." Maren looks at the door.')
check("...what became of Ansa is a fact of its own", "ansa_died" in told(ws), told(ws))
check("...and now they can ask whether she misses her", "misses" in dict(own("Do you miss her?").rows), own("Do you miss her?").rows)
two = simlib.copy_for_guest(ws.player, "vessa")
seen = regard.of(hers(ws), "vessa")
check("...who has not asked has heard none of it", not {*seen.told} & {*ALL} and "already" not in dict(mentor.knows("Whose sword was that?", two, seen, hers(ws), ws.world, ws.minutes).rows)["sword"], seen.told)
g.close()

# ---------------------------------------------------------------- 5. asked to stop a while, as anyone may be
for words, line_, want in (("Can we stop here a while?", "Of course.", True), ("Do you mind if we stop here a bit?", "Not at all.", True), ("Do you mind if we stop a while?", "No.", True),
                           ("Do you mind if we stop a while?", "No, let's get going.", False), ("Can we stop here a while?", "No.", False), ("Would you mind if we sit?", "I don't mind", True)):
    check(f"5. {words!r}, {line_!r}: {'they stop' if want else 'they do not'}", bool(company.asked(words)) and company.takes_up(line_, words) == want, (company.asked(words), company.takes_up(line_, words)))
finish()
