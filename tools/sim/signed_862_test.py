"""(f862) She says something when the character signs the register (docs/design/48 row M9; the owner's decisions in doc 48 "Her first
interaction, beat by beat", beat 2, and "Order"). The class is f850's remark at a beat (WorldScene.remark_due): the signing at `met`
(on_join_guild, for the acting character by id) does the engine's half (her posting, stage `board`) and, where her record stands
beside them, notes one remark, (f1054) of her day's row `signed` (mentor.yaml day); it is said at the end of the input that signed,
typed or pane. `board` is no longer the old flow's: her record stays at the hall and leaves its place at the taking (mentor_taken).
Held, through turn() with the stub, in Parth, counting her for each viewer at every step: her record standing where the viewer
stands, plus the old flow's her (mentor_with, or a party row `story: maren` on the viewer's record), never two:
- the approach, the walk to the hall, the signing by a typed line: stage `board`, her posting on the board, her record among the
  people in the hall, ONE remark asked, of that row with the fee in words, the stand-in's words shown; no line of the old board
  speech, the hiring lesson or her reminder anywhere on the page;
- a line to her at `board` is answered as anyone's (no mentor_chat task, no mentor_* handler) and carries L3; the hire list at
  `board` holds no one, hers or anyone's, and `#boardhire maren` says what a stale hire says;
- the taking: her record out of its place in that tail, the old flow's her in the party, one of her; on to the Greywood, the wolves,
  the floor's first hold;
- the call failing: the row's written lines shown once, word for word;
- signed by the pane: the stage moves in that input and the remark is said at its end; the hunt taken by the pane in the next
  input says nothing of the signing; the next typed line takes her out at the taking;
- f850's remark of a speaker who is absent is dropped without a word or an error;
- she has stepped away at the signing: stage `board`, the posting, no remark, no written line; signed in another town's hall: the stage
  stays `met` there, and back in Parth the tick's poll moves it, nothing said either time;
- a badge gained another way at `met` (the tick's poll): the engine's half, no remark; the hunt already held at `met`: the poll's
  mentor_taken, one of her; a badge at the approach: no word of a signing;
- KNOWN, owed to M10a: a viewer at `board` beside one at `hunt` sees none of her;
- the startup check refuses a row `signed` with no word of what has happened, a tell without its line, and a dash;
- migration 20 on copies of a save at version 19: at `board` her party row and the reminder's keys dropped, at `hunt` kept, two
  characters each by their own stage;
- doc 45 rule 8 as it can be built (the turn cannot carry a second character yet, so the second's signing is driven by its engine
  half by id, mentor_signing): the first in the square, the second in the hall with her record: the remark noted for the second
  only, the first's request carrying L2 and the second's L3; the mirror (the second in the square, the first in the hall): the
  second's stage and posting move and nothing is noted.
Run: python tools/sim/signed_862_test.py"""
import json
import sqlite3
import sys
from pathlib import Path
from types import SimpleNamespace as NS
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
from llm.contracts import ActionIntent                                                     # noqa: E402
from npc import life, unasked                                                              # noqa: E402
from storage import migrations                                                             # noqa: E402
from storage.campaign import CampaignStore                                                 # noqa: E402

bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


M = mentor.M
SQUARE, HALL = "trading_square", "guild_house"
FEE = money.words(quests.G["joining_fee"])
HAPPENED = f"You have just paid {FEE} and signed the guild's register, and the tin badge is yours."                       # (f1054) the row's words
WRITTEN = "There's a wolf hunt on that board. Three of them, out in the Greywood. It's the right first one. Take it, and I'll walk out there with you."
L2, L3 = M["stands"]["met"], M["stands"]["board"]
OLD = ("I'll sign for it with you", "Right, your first contract.", "Members can hire adventurers",                            # the board speech
       "I'll put myself up there today", "That's all hiring is", "Make sure you hire me",                                       # the hiring lesson
       "The hunt first. It's on the board.", "Get the wolf hunt off the board", "Saves me explaining it",                       # her reminder, `already`
       "joins your party. (Free: she is showing you how it works.)", "You hire ")                                              # the hire of her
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


def hers(ws, who=None):
    """Her for the viewer `who`: (her record standing where they stand, the old flow's her: mentor_with or a party row of hers)."""
    who = who or ws.acting
    me = ws.player_of(who)
    n = rec(ws)
    here = n is not None and bool(n.location) and n.location == me.location and not n.gone
    old = ws.mentor_with(who) or any(m.get("story") == "maren" for m in me.party)
    return int(here) + int(old)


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
check("...the old board speech, the hiring lesson and her reminder are gone from her data",
      "joined" not in M and not {"explain", "hired", "waiting", "remind_after", "already"} & set(M.get("board_step") or {}), sorted(M.get("board_step") or {}))

# ---------------------------------------------------------------- 1. the play: approach, hall, signing by a typed line, to the floor's first hold
g, ws = game("signed_862")
COUNTS = []


def count(step, ws=None, who=None):
    COUNTS.append((step, hers(ws or g.scene, who), stage(ws or g.scene, who)))


o0 = len(ORDER)
line(ws); count("the approach")
line(ws, "I go to the guild hall.", [{"kind": "move", "destination": HALL}]); count("the walk to the hall")
check("1. (she went with them to the hall: her record there, beside them)", ws.player.location == HALL and rec(ws).location == HALL and present(ws))
VOICE[0] = SIGNED
o, a = len(ORDER), len(ASKED)
line(ws, *SIGN); count("the signing")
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
line(ws, "What should I do now?", [{"kind": "talk", "target": "maren", "speech": "What should I do now?"}]); count("a line to her")
req = [u for t, u in ASKED[n:] if t == "NPCReply"]
rows = turn_rows()[r0:]
check("a line to her at board is answered as anyone's: an NPCReply, no mentor_chat task", req and not [t for t, _ in ASKED[n:] if t in ("MentorReply", "MentorLines", "MentorSpeech")],
      sorted({t for t, _ in ASKED[n:]}))
check("...no mentor_* handler took it", rows and not any(str(r.get("handled_by", "")).startswith("mentor") for r in rows), [r.get("handled_by") for r in rows])
check("...and the request carries L3", req and L3 in req[-1], req[-1][:400] if req else "")
d = ws.board_data()
check("the hire list at board: no row of hers, and no one else's (the roster is closed there as today)", d["hires"] == [] and d["lesson"], d["hires"][:2])
o = len(ORDER)
party = list(ws.player.party)
ws.play("#boardhire maren")
check("...`#boardhire maren` hires no one and says what a stale hire says", ws.player.party == party and STALE in page(o), page(o)[-300:])
check("...and the typed 'hire Maren' hires no one either", not ws.party_turn("hire Maren") and not ws.mentor_in_party())
count("the hire list")
AT_JOIN = []                                                                                 # her record as the party join runs
_join = ws.mentor_join_party
ws.mentor_join_party = lambda how="": (AT_JOIN.append((rec(ws).location, present(ws))), _join(how))[1]
line(ws, "I take the wolf hunt.", [{"kind": "accept_quest", "item": "1"}]); count("the hunt taken")
del ws.mentor_join_party
check("...(amendment B) her record is out of its place, and not among the people here, before the party join stands her beside them",
      AT_JOIN and all(x == ("", False) for x in AT_JOIN), AT_JOIN)        # (the tail's body runs again for each call it asks, f470)
check("taking the hunt: stage hunt, her record out of its place in that tail, the old flow's her in the party, one of her",
      stage(ws) == "hunt" and rec(ws).location == "" and "maren" not in ws.store.load_place(HALL).residents and ws.mentor_in_party()
      and hers(ws) == 1, (stage(ws), rec(ws).location, ws.player.party))
line(ws, "I head to the Greywood.", [{"kind": "move", "destination": "greywood"}]); count("the Greywood")
line(ws, "I search for wolves.", [{"kind": "search", "seek": "wolves"}]); count("the search")
check("...the search finds the wolves", ws.combat is not None and ws.combat.fight.mentor, ws.combat)
stub.bot = NS(combat_choice=lambda: {"kind": "attack", "target": "e0"})
held = False
if ws.combat is not None:
    for _ in range(25):
        with ws.operation("test", "the wolves made tough and the character worn down, as saved"):   # (a turn may read the fight back from the save)
            for e in ws.combat.fight.enemies():
                e.max_hp = e.hp = 999
            ws.combat.fight.player.hp = 1
            ws.store.save_combat(ws.combat.to_json())
        ws.play("I attack the nearest wolf.")
        count("a round of the fight")
        if ws.combat is None or ws.combat.fight.mentor_saved:
            held = ws.combat is not None and bool(ws.combat.fight.mentor_saved)
            break
check("...the first blow the floor holds", held)
check("...after every step one of her for the viewer, never two", all(c == 1 for _, c, _ in COUNTS), COUNTS)
check("...and no line of the old board speech, the hiring lesson or her reminder anywhere on the page", not [s for s in OLD if s in page(o0)],
      [s for s in OLD if s in page(o0)])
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
check("...the hunt taken by the pane in the next input: nothing of the signing said after the taking", mentor.has_contract(ws.player)
      and not remarks(a) and WRITTEN not in page(o) and SIGNED not in page(o), (remarks(a), page(o)[-200:]))
count("the pane's taking", ws)
line(ws, "I look at the board.")
check("...the next typed line's tail: stage hunt through the taking, her record out of its place, in the party, one of her",
      stage(ws) == "hunt" and rec(ws).location == "" and ws.mentor_in_party() and hers(ws) == 1, (stage(ws), rec(ws).location, hers(ws)))
check("...one of her at the pane's taking too", COUNTS[-1][1] == 1, COUNTS[-1])
with ws.operation("test", "a remark of hers noted while she is nowhere here"):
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
with ws.operation("test", "a badge gained another way, and her posting taken at met before the tick"):
    ws.player.guild_rank = "F"
    ws.give_badge("F")
    ws.on_accept_quest(ActionIntent(kind="accept_quest", item="wolf hunt"), "I take the wolf hunt")
    ws.store.save_player(ws.player)
check("(the hunt held at met)", stage(ws) == "met" and mentor.has_contract(ws.player), stage(ws))
o, a = len(ORDER), len(ASKED)
line(ws)
check("...the poll's mentor_taken: stage hunt, her record out of its place, in the party, one of her, no remark", stage(ws) == "hunt"
      and rec(ws).location == "" and ws.mentor_in_party() and hers(ws) == 1 and not remarks(a), (stage(ws), rec(ws).location, hers(ws)))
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
check("...her record stays beside them at board, one of her", hers(ws) == 1 and present(ws), (hers(ws), rec(ws).location))
g.close()

# ---------------------------------------------------------------- 5. migration 20 on copies of a save at version 19
OLDKEYS = {"reminded": ["trading_square"], "waited": 2, "waited_at": "parth"}
ROW = {"id": "npc_maren", "name": mentor.NAME, "role": "fighter", "level": 110, "rank": "A", "blurb": "Maren Holt, an A-rank adventurer",
       "story": "maren", "tutorial": True, "free": True}
for label, first, second in (("row", ("board", True), None), ("no_row", ("board", False), None), ("hunt", ("hunt", True), None),
                             ("two", ("board", True), ("hunt", True))):
    name = f"signed_862_old_{label}"
    g, ws = game(name)
    body = json.loads(g.store.player_text())
    body["mentor"] = {"stage": first[0], **OLDKEYS}
    body["party"] = [dict(ROW)] if first[1] else []
    g.store._players.put(body)
    if second is not None:
        body2 = dict(json.loads(g.store.player_text()), mentor={"stage": second[0], **OLDKEYS}, party=[dict(ROW)] if second[1] else [])
        body2["character"] = dict(body2["character"], id="vessa")
        g.store._players.put(body2, "vessa")
    g.close()
    db = sqlite3.connect(simlib.saves_path(name) / "campaign.db")
    db.execute("PRAGMA user_version = 19")
    db.commit()
    db.close()
    st = CampaignStore.open_or_create(name)
    got = {p.character.id: p for p in st.characters()}
    p1 = st.load_player()
    gone = lambda p: not any(m.get("story") == "maren" for m in p.party) and not set(OLDKEYS) & set(p.mentor)
    if label == "row":
        check("5. migration 20: at board her party row dropped, and reminded, waited, waited_at", st.version == migrations.CURRENT
              and migrations.CURRENT >= 20 and gone(p1) and mentor.stage(p1) == "board", (st.version, p1.party, p1.mentor))
    elif label == "no_row":
        check("...at board without the row: the keys dropped, nothing else", gone(p1) and mentor.stage(p1) == "board", p1.mentor)
    elif label == "hunt":
        check("...at hunt: the row kept (she is in the party by the taking), the keys left unread", any(m.get("story") == "maren" for m in p1.party)
              and mentor.stage(p1) == "hunt", (p1.party, p1.mentor))
    else:
        p2 = got.get("vessa")
        check("...two characters, each by their own stage: the first at board dropped, the second at hunt kept", gone(p1) and p2 is not None
              and any(m.get("story") == "maren" for m in p2.party), (p1.party, p2 and p2.party))
    every = lambda: {w: st._players.text(w) for w in st._players.ids()}
    before = every()
    if dict((v, f) for v, _, f in migrations.MIGRATIONS).get(20):
        dict((v, f) for v, _, f in migrations.MIGRATIONS)[20](st)
    check(f"...({label}) run again, nothing more, for every character", every() == before and len(before) == (2 if second else 1), sorted(before))
    st.close()

# ---------------------------------------------------------------- 6. doc 45 rule 8: the second signs, the first at met, standing apart
def request_for(ws, who):
    npc = rec(ws)
    t = ws.talk_request(npc, who, "What now?", convo=[], stance="")
    x = dict(t.args)
    return life.reply_request(npc, ws.store, ws.world, ws.catalog, x.pop("convo"), x.pop("player_text"), x.pop("extra"), **x).prompt.render()


def two_apart(name, first_at, second_at):
    """The first character (approached in the square, at met) at `first_at`, a second at met at `second_at`, her record in the hall."""
    g, ws = game(name)
    line(ws)                                                                                     # her approach in the square
    two = simlib.stood_beside(ws, "vessa", mentor={"stage": "met"}, guild_rank="", location=second_at)
    ws.characters = lambda ws=ws, two=two: [ws.player.character, two.character]
    with ws.operation("test", "where each stands, and her record in the hall; her regard for the second, met by a remark"):
        ws.player.location = first_at
        ws.store.save_player(ws.player)
        n = rec(ws)
        pulse.move_npc(ws.store, n, HALL)
        n = rec(ws)
        regard.meet(n, "vessa", ws.minutes)
        regard.own(n, "vessa").met_by_remark = True
        ws.store.save_npc(n)
    ws.enter(first_at)
    return g, ws, two


from scenes.world import WorldScene                                                         # noqa: E402
sign = getattr(WorldScene, "mentor_signing", None)
check("6. rule 8: the signing's engine half takes a character's id (mentor_signing)", callable(sign))
if callable(sign):
    g, ws, two = two_apart("signed_862_two", SQUARE, HALL)
    with ws.operation("test", "the second signs in the hall (the turn cannot carry a second character yet)"):
        two.guild_rank = "F"
        ws.mentor_signing("vessa")
        noted = [dict(r) for r in ws.remarks]
    check("...the first in the square, the second in the hall with her record: the second at board, the first at met, untouched",
          stage(ws, "vessa") == "board" and two.mentor.get("posting") and stage(ws) == "met" and not ws.player.mentor.get("posting"),
          (stage(ws, "vessa"), stage(ws)))
    check("...the remark noted for the second, and for nobody else, of that row; and only noted, not told yet", len(noted) == 1 and noted[0]["of"] == "vessa"
          and not noted[0].get("also") and noted[0]["moment"] == MOMENT and "signed" not in regard.of(rec(ws), "vessa").told + regard.of(rec(ws), ws.acting).told,
          (noted, rec(ws).regard))
    check("...one of her for the second, where she stands, and none for the first, in the square", hers(ws, "vessa") == 1 and hers(ws) == 0,
          (hers(ws), hers(ws, "vessa")))
    first, second = request_for(ws, ws.acting), request_for(ws, "vessa")
    check("...the first's request carries L2 and the second's L3", L2 in first and L3 not in first and L3 in second and L2 not in second,
          ([k for k, v in M["stands"].items() if v in first], [k for k, v in M["stands"].items() if v in second]))
    with ws.operation("test", "the remarks let go"):
        ws.remarks = []
    del ws.player_of
    del ws.characters
    g.close()
    g, ws, two = two_apart("signed_862_two_mirror", HALL, SQUARE)
    with ws.operation("test", "the second signs, in the square apart from her (driven by id)"):
        two.guild_rank = "F"
        ws.mentor_signing("vessa")
        noted = [dict(r) for r in ws.remarks]
    check("...the mirror: the second in the square, the first in the hall with her: the second's stage and posting move, nothing noted",
          stage(ws, "vessa") == "board" and two.mentor.get("posting") and not noted and rec(ws).location == HALL and present(ws), (stage(ws, "vessa"), noted))
    check("...and the first stays at met, no posting", stage(ws) == "met" and not ws.player.mentor.get("posting"), stage(ws))
    with ws.operation("test", "the first at another stage, the second at met again; the second signs"):
        mentor.set_stage(ws.player, "")
        two.mentor = {"stage": "met"}
        ws.mentor_signing("vessa")
    check("...the stage read is the second's own: with the first at '', the second still moves to board, the first untouched",
          stage(ws, "vessa") == "board" and two.mentor.get("posting") and stage(ws) == "", (stage(ws, "vessa"), stage(ws)))
    del ws.player_of
    del ws.characters
    g.close()

# ---------------------------------------------------------------- 7. KNOWN, owed to M10a: a viewer at board beside one at hunt
g, ws = game("signed_862_board_beside_hunt")
to_hall(ws)
with ws.operation("test", "the first has taken the hunt"):
    mentor.set_stage(ws.player, "hunt")
    ws.player.mentor.update({"briefed": False, "found": False})
    ws.store.save_player(ws.player)
two = simlib.stood_beside(ws, "vessa", mentor={"stage": "board", "posting": mentor.make_contract(ws.minutes)}, guild_rank="F", location=HALL)
ws.characters = lambda ws=ws, two=two: [ws.player.character, two.character]
line(ws)
check("7. KNOWN, owed to M10a: one at board beside one at hunt sees none of her (her record out while any is at hunt, mentor_with false "
      "at board); the one at hunt sees one", hers(ws, "vessa") == 0 and hers(ws) == 1 and rec(ws).location == "", (hers(ws, "vessa"), hers(ws)))
del ws.player_of
del ws.characters
g.close()

print(f"\n{len(bad)} failed" if bad else "\nall ok", file=sys.__stdout__)
sys.exit(1 if bad else 0)
