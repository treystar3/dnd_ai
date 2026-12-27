"""(f862) She says something when the character signs the register (docs/design/48 row M9; the owner's decisions in doc 48 "Her first
interaction, beat by beat", beat 2). The class is f850's remark at a beat (WorldScene.remark_due): the signing at `met` (on_join_guild,
for the acting character by id) does the engine's half (her posting, stage `board`) and, where she stands beside them, notes one remark,
(f1054) of her day's row `signed` (mentor.yaml day); it is said at the end of the input that signed, typed or pane.
Held, through turn() with the stub, in Parth:
- the approach, the walk to the hall, the signing by a typed line: stage `board`, her posting the one on the board, she among the people in
  the hall, ONE remark asked, of that row with the fee in words, the stand-in's words shown once under her name, kept as told;
- a line to her at `board` is answered as anyone's, by the reader's reading, and carries L3; nobody is for hire there, she neither, by the
  pane or by a typed line;
- the call failing: the row's written lines shown once, word for word;
- signed by the pane: the stage moves in that input and the remark is said at its end; the hunt taken by the pane in the next input says
  nothing of the signing;
- f850's remark of a speaker who is absent is dropped without a word or an error;
- she has stepped away at the signing: stage `board`, the posting, no remark, no written line; signed in another town's hall: the stage
  stays `met` there, and back in Parth the tick's poll moves it, nothing said either time;
- a badge gained another way at `met` (the tick's poll): the engine's half, no remark; the hunt taken at `met` before it: she goes along
  there and then; a badge at the approach: no word of a signing;
- the startup check refuses a row `signed` with no word of what has happened, a tell without its line, and a dash;
- migration 20 on a save of its day: at `board` her party row and the reminder's keys dropped, at `hunt` the row left to a later step, two
  characters each by their own stage;
- doc 45 rule 8: a second character signs by a line of their own, the first at `met` elsewhere: the remark is of the second's, told to
  them alone, and each one's request to her carries where they stand themselves; she in the square beside the first, the second's
  signing in the hall is their own and nothing is said.
Run: python tools/sim/signed_862_test.py"""
import json
import sys
from pathlib import Path
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 862)
simlib.install(stub)
SHOWN = simlib.quiet_console()
import config                                                                              # noqa: E402
import ui.console as uc                                                                    # noqa: E402
uc.put("status_block", lambda *a, **k: None)
uc.put("combat_state", lambda *a, **k: False)
LOGS = simlib.saves_path("signed_862_logs")
LOGS.mkdir(parents=True, exist_ok=True)
for key, fn in (("TURN_LOG_PATH", "turns.jsonl"), ("CRASH_LOG_PATH", "crash.log"), ("PULSE_LOG_PATH", "pulse.jsonl"),
                ("LOG_PATH", "llm_calls.jsonl"), ("SESSION_STATS_PATH", "sessions.jsonl"), ("REFUSALS_LOG_PATH", "refusals.jsonl")):
    setattr(config, key, str(LOGS / fn))
from engine import data_check, mentor, money, pulse, quests, regard, routines              # noqa: E402
from npc import life, unasked                                                              # noqa: E402
from storage import migrations                                                             # noqa: E402

bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


M = mentor.M
SQUARE, HALL = "trading_square", "guild_house"
FEE = money.words(quests.G["joining_fee"])
HAPPENED = f"You have just paid {FEE} and signed the guild's register, and the tin badge is yours."                       # (f1054) the row's words
WRITTEN = "Look at that, a real badge. Right. There's a hunt on that board. Three wolves, out in the Greywood. Start with that. Take it and I'll come with you. There and back. You have my word."
L2, L3 = M["stands"]["met"], M["stands"]["board"]
STALE = "That adventurer has moved on. The roster has changed."
ORDER = []                                                   # what reached the page, in order: (kind, label, words); "says" in someone's card
uc.put("narrate", lambda t, speaker="", **k: ORDER.append(("says" if speaker else "narrate", speaker, str(t))))
uc.put("npc_says", lambda label, speech, gesture="": ORDER.append(("npc_says", label, str(speech))))
uc.put("say", lambda t, s="", *a, **k: ORDER.append(("say", s, str(t))))
uc.put("dialogue", lambda b, s, t, a: ORDER.append(("say", s, str(t))))
uc.put("note", lambda m, *a, **k: ORDER.append(("note", "", str(m))))
ASKED = []                                                   # (title, the request's user text)
FAIL = set()
real = simlib.below()


def chat(**k):
    title = k["format"].get("title")
    ASKED.append((title, "\n".join(str(m.get("content", "")) for m in k["messages"] if m.get("role") == "user")))
    if title in FAIL:
        raise ConnectionError("the model server cannot be reached")
    return real.chat(**k)


SPY = simlib.stand_in(chat=chat, embed=None)
routines.away = lambda *a, **k: False                        # who is here is the test's to say
TOLD = [0]


def narration(u, k):
    TOLD[0] += 1                                             # a passage of its own each time, so none is sent back as said before
    return {"text": f"The day goes on around you, passage {TOLD[0]}."}


stub.a_Narration = narration
NAMED = '"I took you for one of mine. They\'re late, and it\'s been turnips. I\'m Maren Holt." She lowers the hand. "The guild house is the old granary, off the square, and mind the wolves."'
SIGNED = '"So you went and signed. Good. There are wolves on that board, and I\'ll walk out there with you." Maren taps the desk.'
VOICE = [NAMED]                                              # each says all it is asked to, so none is asked for again
stub.a_NPCVoice = lambda u, k: {"passage": VOICE[0]}


def game(name, location=SQUARE, minutes=240, **fields):     # (minute 0 is 08:00: noon, the clerk at the desk)
    g = simlib.campaign(name, seed=862, location=location, minutes=minutes, never_mentor=False)
    ws = g.scene
    ws.open_world()
    simlib.notes_seen(ws)
    ws.player.character.coins = 5000
    for k, v in fields.items():
        setattr(ws.player, k, v)
    ws.store.save_player(ws.player)
    ws.enter(location)
    return g, ws


def line(ws, text="I look around.", plan=None):
    stub.plan = plan or [{"kind": "look"}]
    try:
        return ws.play(text)
    finally:
        stub.plan = None


def rec(ws):
    return ws.store.load_npc("maren") if ws.store.npc_exists("maren") else None


def present(ws):
    return "maren" in [n.id for n in ws.present]


def stage(ws, who=None):
    return mentor.stage(ws.player_of(who or ws.acting))


def remarks(n):
    return [u for t, u in ASKED[n:] if t == "NPCVoice"]


def said(o):
    return [x for x in ORDER[o:] if x[0] in ("says", "npc_says")]


def page(o=0):
    return " ".join(x[2] for x in ORDER[o:])


def turn_rows():
    p = Path(config.TURN_LOG_PATH)
    return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()] if p.exists() else []


def to_hall(ws):
    line(ws)                                                                                     # her approach in the square
    line(ws, "I go to the guild hall.", [{"kind": "move", "destination": HALL}])


SIGN = ("I pay the fee and sign the register.", [{"kind": "join_guild"}])

# ---------------------------------------------------------------- 0. the data, and the startup check
S = next((r for r in M["day"] if r["id"] == "signed"), {})
MOMENT = unasked.moment(S, {"fee": FEE}) if S else None
check("0. her day's row `signed`: what has happened, with the fee in words, and her written lines, word for word",
      S.get("when") == {"event": "signed"} and MOMENT.happened == HAPPENED and unasked.lines_of(MOMENT) == WRITTEN, MOMENT)
check("...her written lines are wording (data/rules/wording.yaml), as `meeting.*` is", "day.*.tells.*.line" in Path("data/rules/wording.yaml").read_text(encoding="utf-8"))
check("...the startup check reads it and finds nothing", data_check.day_problems() == [], data_check.day_problems())
for what, change, word in (("no word of what has happened", {"happened": ""}, "happened"), ("a tell without its line", {"tells": [{"tell": "x", "says": "x"}]}, "line"),
                           ("a dash", {"tells": [{"tell": "x", "line": "Good " + chr(0x2014) + " go."}]}, "dash")):
    got = data_check.day_problems({**M, "day": [{**S, **change}]})
    check(f"...refuses a row `signed` with {what}", any(word in p for p in got), got)

# ---------------------------------------------------------------- 1. the play: approach, hall, signing by a typed line
g, ws = game("signed_862")
to_hall(ws)
check("1. (she went with them to the hall: her record there, beside them)", ws.player.location == HALL and rec(ws).location == HALL and present(ws))
VOICE[0] = SIGNED
o, a = len(ORDER), len(ASKED)
line(ws, *SIGN)
rem = remarks(a)
check("...signed by a typed line: badge, stage board, her record still among the people in the hall",
      ws.rank == "F" and stage(ws) == "board" and rec(ws).location == HALL and present(ws), (ws.rank, stage(ws), rec(ws).location))
board = ws.ensure_board()
check("...her posting on the board, the one posting", len(board) == 1 and board[0].get("mentor") and ws.player.mentor.get("posting"), board)
check("...ONE remark asked, of that row with the fee in words", len(rem) == 1 and f"WHAT HAS HAPPENED: {HAPPENED}" in rem[0]
      and "; ".join(t.tell for t in MOMENT.tells) in rem[0], [r[-600:] for r in rem])
check("...and the shown words the stand-in's, once, under her name", said(o) == [("says", mentor.NAME, SIGNED)], said(o))
check("...(f1054) kept on her record as told to them, after her approach's", regard.of(rec(ws), ws.acting).told == ["meet", "signed"], rec(ws).regard)
n, r0 = len(ASKED), len(turn_rows())
line(ws, "What should I do now?", [{"kind": "talk", "target": "maren", "speech": "What should I do now?"}])
req = [u for t, u in ASKED[n:] if t == "NPCReply"]
rows = turn_rows()[r0:]
check("a line to her at board is answered as anyone's: read by the reader, one reply asked, no other task of a person's words",
      len(req) == 1 and [r.get("handled_by") for r in rows] == ["interpret"] and "NPCVoice" not in [t for t, _ in ASKED[n:]],
      ([r.get("handled_by") for r in rows], sorted({t for t, _ in ASKED[n:]})))
check("...and the request carries L3", req and L3 in req[-1], req[-1][:400] if req else "")
d = ws.board_data()
check("the hire list at board: no row of hers, and no one else's (the roster is closed there as today)", d["hires"] == [] and "first hunt" in d["no_hires"], (d["hires"][:2], d["no_hires"]))
o = len(ORDER)
ws.play("#boardhire maren")
check("...`#boardhire maren` hires no one and says what a stale hire says", not ws.player.party and STALE in page(o), page(o)[-300:])
line(ws, "hire Maren")
check("...and the typed 'hire Maren' hires no one either", not ws.player.party and stage(ws) == "board", ws.player.party)
g.close()

# ---------------------------------------------------------------- 2. the call failing: her written lines
VOICE[0] = NAMED
g, ws = game("signed_862_fail")
to_hall(ws)
FAIL.add("NPCVoice")
o = len(ORDER)
line(ws, *SIGN)
FAIL.discard("NPCVoice")
check("2. the remark fails: her written lines shown once, word for word", [x[2] for x in said(o)] == [f'"{WRITTEN}"'] and stage(ws) == "board", said(o))
g.close()

# ---------------------------------------------------------------- 3. signed by the pane
g, ws = game("signed_862_pane")
to_hall(ws)
VOICE[0] = SIGNED
o, a = len(ORDER), len(ASKED)
ws.play("#boardjoin")
check("3. signed by the pane: badge, stage board in that input, her posting there", ws.rank == "F" and stage(ws) == "board"
      and ws.player.mentor.get("posting"), (ws.rank, stage(ws)))
check("...the remark said at the end of that input (command_input says remarks at its end), once", len(remarks(a)) == 1
      and [x[2] for x in said(o)] == [SIGNED] and not ws.remarks, (len(remarks(a)), said(o)))
VOICE[0] = NAMED
post = ws.ensure_board()
o, a = len(ORDER), len(ASKED)
ws.play(f"#boardaccept {post[0]['id']}" if post else "#boardaccept none")
check("...the hunt taken by the pane in the next input: she goes along, and nothing of the signing is said after the taking",
      ws.mentor_along() == ws.acting and remarks(a) and HAPPENED not in " ".join(remarks(a)) and WRITTEN not in page(o),
      (ws.mentor_along(), remarks(a), page(o)[-200:]))
with ws.operation("test", "she goes along no more, and stands somewhere else"):
    ws.end_going_along(ws.acting, "maren", SQUARE)
with ws.operation("test", "a remark of hers noted while she is not here"):
    ws.remark_due("maren", unasked.Moment("m862", "Something has just happened.", tells=(unasked.Tell("she saw it", (), "Huh."),)), of=ws.acting)
pending = [dict(r) for r in ws.remarks]
check("(a remark of hers is noted, she not among the people here)", len(pending) == 1 and pending[0]["speaker"] == "maren"
      and not present(ws), (pending, present(ws)))
o, a = len(ORDER), len(ASKED)
try:
    ws.say_remarks("")
    err = None
except Exception as e:                                                                     # noqa: BLE001 (the check is that none is raised)
    err = e
check("f850's remark of a speaker who is not among the people here is dropped: not asked, nothing said, no error", err is None
      and not remarks(a) and not said(o) and not ws.remarks, (err, remarks(a), said(o)))
g.close()

# ---------------------------------------------------------------- 4. she has stepped away; another town's hall; the poll; a badge at the approach
g, ws = game("signed_862_away")
to_hall(ws)
with ws.operation("test", "she steps away"):
    n = rec(ws)
    n.away_until = ws.minutes + 120
    ws.store.save_npc(n)
    ws.refresh_present()
o, a = len(ORDER), len(ASKED)
line(ws, *SIGN)
check("4. she has stepped away at the signing: stage board, the posting, no remark, no written line", stage(ws) == "board"
      and ws.player.mentor.get("posting") and not remarks(a) and not said(o) and not present(ws), (stage(ws), remarks(a), said(o)))
g.close()
g, ws = game("signed_862_elsewhere")
line(ws)
ws.player.location = "ironvein_guild"
ws.store.save_player(ws.player)
ws.enter("ironvein_guild")
o, a = len(ORDER), len(ASKED)
line(ws, *SIGN)
check("...signed in another town's hall: badge, the stage stays met there, nothing said", ws.rank == "F" and stage(ws) == "met"
      and not remarks(a) and not said(o), (ws.rank, stage(ws), remarks(a), said(o)))
ws.player.location = HALL
ws.store.save_player(ws.player)
ws.enter(HALL)
o, a = len(ORDER), len(ASKED)
line(ws)
check("...back in Parth, the tick's poll moves it: stage board, her posting, nothing said", stage(ws) == "board" and ws.player.mentor.get("posting")
      and not remarks(a) and not said(o), (stage(ws), remarks(a), said(o)))
g.close()
g, ws = game("signed_862_held")
to_hall(ws)
ws.player.guild_rank = "F"
ws.give_badge("F")
ws.store.save_player(ws.player)
o, a = len(ORDER), len(ASKED)
line(ws, "I take the wolf hunt.", [{"kind": "accept_quest", "item": "wolf hunt"}])
check("...a badge gained another way, and her posting taken at met by the very next line: stage hunt, she goes along, and what she says is of the taking",
      stage(ws) == "hunt" and ws.mentor_along() == ws.acting and present(ws) and remarks(a) and HAPPENED not in " ".join(remarks(a)),
      (stage(ws), ws.mentor_along(), remarks(a)))
g.close()
g, ws = game("signed_862_poll")
to_hall(ws)
ws.player.guild_rank = "F"
ws.give_badge("F")
ws.store.save_player(ws.player)
o, a = len(ORDER), len(ASKED)
line(ws)
check("...a badge gained another way at met: the tick's poll moves the stage (her posting, board), no remark", stage(ws) == "board"
      and ws.player.mentor.get("posting") and not remarks(a) and not said(o) and present(ws), (stage(ws), remarks(a), said(o)))
g.close()
g, ws = game("signed_862_badge", guild_rank="F")
a = len(ASKED)
line(ws)
line(ws, "I go to the guild hall.", [{"kind": "move", "destination": HALL}])
check("...a badge at the approach: stage board by the approach, and no word of a signing", stage(ws) == "board" and len(remarks(a)) == 1
      and HAPPENED not in remarks(a)[0] and regard.of(rec(ws), ws.acting).told == ["meet"], (stage(ws), [r[-600:] for r in remarks(a)]))
check("...she is there with them at board", present(ws), rec(ws).location)
g.close()

# ---------------------------------------------------------------- 5. migration 20 on a save of its day
OLDKEYS = {"reminded": ["trading_square"], "waited": 2, "waited_at": "parth"}
ROW = {"id": "npc_maren", "name": mentor.NAME, "role": "fighter", "level": 110, "rank": "A", "blurb": "Maren Holt, an A-rank adventurer",
       "story": "maren", "tutorial": True, "free": True}
STEP20 = dict((v, f) for v, _, f in migrations.MIGRATIONS)[20]
for label, first, second in (("row", ("board", True), None), ("no_row", ("board", False), None), ("hunt", ("hunt", True), None),
                             ("two", ("board", True), ("hunt", True))):
    g, ws = game(f"signed_862_old_{label}")
    st, whole = g.store, json.loads(g.store.player_text())
    for who, held in (("player", first), ("vessa", second)):                                  # each record as it lay then, raw
        if held is not None:
            st._players.put({**whole, "character": {**whole["character"], "id": who}, "mentor": {"stage": held[0], **OLDKEYS},
                             "party": [dict(ROW)] if held[1] else []}, who)
    every = lambda: {w: json.loads(st._players.text(w)) for w in st._players.ids()}
    STEP20(st)
    got = every()
    cleared = lambda who: not got[who]["party"] and got[who]["mentor"] == {"stage": "board"}
    stands = lambda who: [m["story"] for m in got[who]["party"]] == ["maren"] and got[who]["mentor"]["stage"] == "hunt"
    if label == "hunt":
        check("...at hunt her row is left for the step that stands her beside them", stands("player"), got["player"]["party"])
    else:
        check(f"5. migration 20 ({label}): at board her party row dropped, and reminded, waited, waited_at", cleared("player"), got["player"]["mentor"])
    if second is not None:
        check("...two characters, each by their own stage: the second at hunt is left", stands("vessa"), got["vessa"]["party"])
    STEP20(st)
    check(f"...({label}) run again, nothing more, for every character", every() == got and len(got) == (2 if second else 1), sorted(got))
    st.save_player(ws.player)
    g.close()

# ---------------------------------------------------------------- 6. doc 45 rule 8: a second character signs, by a line of their own
def request_for(ws, who):
    npc = rec(ws)
    t = ws.talk_request(npc, who, "What now?", convo=[], stance="")
    x = dict(t.args)
    return life.reply_request(npc, ws.store, ws.world, ws.catalog, x.pop("convo"), x.pop("player_text"), x.pop("extra"), **x).prompt.render()


def second_signs(name, where):
    """The first character at met, in the square; a second at met in the hall, who has met her too; her record at `where`. The second's own
    line signs them. (The game, the scene, both records, what was asked, what was shown.)"""
    VOICE[0] = NAMED
    g, ws = game(name)
    line(ws)                                                                                 # her approach in the square
    VOICE[0] = SIGNED.replace("Maren", "She")                                                # the second was never given her name
    first = ws.player
    two = simlib.copy_for_guest(first, "vessa")
    two.mentor, two.location = {"stage": "met"}, HALL
    ws.store.save_player(two, "vessa")
    with ws.operation("test", "her regard for the second, met by a remark, and where she stands"):
        n = rec(ws)
        regard.meet(n, "vessa", ws.minutes).met_by_remark = True
        ws.store.save_npc(n)
        pulse.move_npc(ws.store, n, where)
    ws.player = two
    o, a = len(ORDER), len(ASKED)
    with ws.store.character_rows("vessa") as bound:                                          # their own row, as a line of theirs is played
        ws.enter(HALL)
        line(ws, *SIGN)
    check("(the second's line was played on their own row)", bound and ws.acting == "vessa" and two.guild_rank == "F", (bound, two.guild_rank))
    return g, ws, first, two, remarks(a), said(o)


g, ws, first, two, rem, got = second_signs("signed_862_two", HALL)
check("6. rule 8: the second signs in the hall with her there: at board with her posting, and the first, in the square, at met as they were",
      mentor.stage(two) == "board" and two.mentor.get("posting") and mentor.stage(first) == "met" and not first.mentor.get("posting"), (two.mentor, first.mentor))
check("...what she says of it is asked once and told to the second alone", len(rem) == 1 and HAPPENED in rem[0] and len(got) == 1
      and SIGNED.split(" Maren")[0] in got[0][2]
      and "signed" in regard.of(rec(ws), "vessa").told and "signed" not in regard.of(rec(ws), first.character.id).told, (len(rem), got, rec(ws).regard))
ws.player = first                                             # both in one scene, as a scene holding both will have them
real_player_of = ws.player_of
ws.player_of = lambda who: two if who == "vessa" else real_player_of(who)
ws.characters = lambda: [first.character, two.character]
for_first, for_second = request_for(ws, ws.acting), request_for(ws, "vessa")
del ws.player_of, ws.characters
check("...a request to her for the first carries L2 and for the second L3", L2 in for_first and L3 not in for_first and L3 in for_second and L2 not in for_second,
      ([k for k, v in M["stands"].items() if v in for_first], [k for k, v in M["stands"].items() if v in for_second]))
g.close()
g, ws, first, two, rem, got = second_signs("signed_862_two_apart", SQUARE)
check("...she beside the first in the square, the second signs in the hall: at board with her posting, nothing said, the first as they were",
      mentor.stage(two) == "board" and two.mentor.get("posting") and not rem and not got and mentor.stage(first) == "met" and rec(ws).location == SQUARE,
      (two.mentor, rem, got, rec(ws).location))
ws.player = first
g.close()

print(f"\n{len(bad)} failed" if bad else "\nall ok", file=sys.__stdout__)
sys.exit(1 if bad else 0)
