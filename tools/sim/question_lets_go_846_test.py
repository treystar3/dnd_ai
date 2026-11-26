"""(f846) What lets each of Maren's questions go is said in data, read by the one function of the turn's question rule (engine/questions.py
letting), and walking off at her first two leaves her a stranger (doc 42 step 1h, doc 46 row H4). Found in six blind plays: a deed typed at
her questions was kept as her answer ("check my pack", "go to the market", "I walk past her"). The approved row (doc 46 H4, from the
owner's "bare commands should go through" and his "she will stay a stranger"): a bare command at every stage; any deed of the player's own
from her third stage on; at her first two, which ask what the player does, only a deed of going, after which she stays a stranger.
Round two (the review of 2026-11-25): a going at her first two is a deed that LEAVES her (past her, on, off, out, away, a way out, a place
the engine knows), never one toward or with her, a habit or a later time; a bare command is one only where what follows its word is
anchored here (a way out, a place, someone or something present, something carried, the character's own), read by the scene's own
resolution (line_here). A wrong walk-off costs the whole tutorial; a missed one costs one more line.
Held here:
- the battery: the review's lines, the fault's own, the 32 lines of the six plays, the 48 speech-like lines at every stage, and lines of
  the builder's own that open on a command word or hold a going word and are answers, each read at its stage by letting() as the turn
  reads it; each is what a person reads it as, but the kinds known beforehand (KNOWN, each named), pinned as they are;
- every stage, through the real turn: an answer, a question back, an answer with a question, a line she is called in, a bare command,
  a going, another deed: each does what its row says, and a line that lets go runs as itself in the same turn;
- at her first two a command that goes nowhere ("check my pack") runs, her question stays and is asked again after it, and the row
  says kept, not let go; a command that asks its own question replaces hers (pinned as known: she steps in again later);
- the walk-off is the line's own: when the line is not taken (the reader fails) her question stands, nothing of hers is said, no mark;
- the walk-off at her first and second question, by lines that are not the plays' own: the approved line, nothing said by her, no name
  of hers shown that turn or after (another place, the guild, the hunt, its fight), she never stops them again, the mark in their record;
  a save and a load keep it;
- the hire's test reads the same command words through the same opening test (questions.command); the sale's question is let go by a
  bare command and takes its answer;
- the startup check refuses a stage with no row, an unknown thing in a row, a row naming nothing, no command words, no going words;
- doc 45 rule 8 (simlib.stood_beside): her question says whose it is; a line typed by the first at the second's question is not the
  second's walk-off; the second walked off by id while the first is still stopped and answers their own question, each record and each
  saved row its own.
Run: python tools/sim/question_lets_go_846_test.py"""
import copy
import json
import sys
from pathlib import Path
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 3)
simlib.install(stub)
import config
import ui.console as uc
SAID = []
uc.put("say", lambda t, s="": SAID.append(("say", s, str(t))))
uc.put("dialogue", lambda b, s, t, a: SAID.append(("say", s, f"{b} {t} {a}")))
uc.put("npc_says", lambda s, t, g="": SAID.append(("say", s, str(t))))
uc.put("narrate", lambda t: SAID.append(("narrate", "", str(t))))
uc.put("note", lambda m, *a, **k: SAID.append(("note", "", str(m))))
uc.put("ledger", lambda *a, **k: SAID.append(("ledger", "", " ".join(map(str, a)))))
uc.put("status_block", lambda *a, **k: None)
uc.put("panel", lambda *a, **k: (SAID.append(("panel", "", json.dumps(a, default=str))), False)[1])
LOGS = simlib.saves_path("question_lets_go_846_logs")
LOGS.mkdir(parents=True, exist_ok=True)
for key, fn in (("TURN_LOG_PATH", "turns.jsonl"), ("CRASH_LOG_PATH", "crash.log"), ("PULSE_LOG_PATH", "pulse.jsonl"),
                ("LOG_PATH", "llm_calls.jsonl"), ("SESSION_STATS_PATH", "sessions.jsonl"), ("REFUSALS_LOG_PATH", "refusals.jsonl")):
    setattr(config, key, str(LOGS / fn))
from engine import encounters, mentor, questions
from llm.contracts import ActionIntent as A
from scenes.world import WorldScene

bad = []
def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok: bad.append(n)


Q = questions.Q
M = mentor.M
SQUARE, HALL = "trading_square", "guild_house"
LET_BY = (M.get("approach") or {}).get("let_by") or []
NAMES = (mentor.NAME, mentor.NAME.split()[0])


def reader(text, hint=""):
    """The reader, offline: a walk to the square, to the hall, joining, or a look."""
    low = text.lower()
    if any(w in low for w in ("look", "check", "search")):
        return [A(kind="look", summary="look")]
    if "market" in low or "square" in low or "past her" in low:
        return [A(kind="move", destination=SQUARE, summary="walk to the trading square")]
    if "guild hall" in low:
        return [A(kind="move", destination=HALL, summary="walk to the guild hall")]
    if "join" in low:
        return [A(kind="join_guild", summary="join the guild")]
    return [A(kind="look", summary="look")]


def game(name, fresh=True, **k):
    g = simlib.campaign(name, cls="warrior", seed=5, minutes=1800, turn=1, location="parth", char_seed=2, never_mentor=False, fresh=fresh, **k)
    ws = g.scene
    if fresh:
        ws.enter("parth")
        simlib.notes_seen(ws)                        # (f854) the page this test pins is hers: the game's first-time notes are told
    ws.narrate = lambda e, t="": None
    ws.narrate_with = lambda *a, **k: None
    ws.show_exits = lambda *a, **k: None
    ws.interpret = reader
    return g, ws


def rows():
    p = Path(config.TURN_LOG_PATH)
    return [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()] if p.exists() else []


def play(ws, text):
    SAID.clear()
    n = len(rows())
    ws.play(text)
    return list(SAID), rows()[n:]


ANSWERS = {"first": [], "proof": ["I came looking for work"], "know": ["I came looking for work", "I hunt for coin and found this lance in the fields"],
           "sure": ["I came looking for work", "I hunt for coin and found this lance in the fields", "yes"],
           "lecture": ["I came looking for work", "I hunt for coin and found this lance in the fields", "no, not really"],
           "waiting": ["I came looking for work", "I hunt for coin and found this lance in the fields", "no, not really", "ok"]}


def to_stage(ws, store, stage):
    """Her meeting up to `stage`, answered as f833's test answers it."""
    answers = list(ANSWERS[stage])
    ws.mentor_intercept("I look around")
    n = 0
    while store.load_question() and store.load_question()["data"].get("stage") != stage and n < 12:
        ws.handle(answers.pop(0) if answers else "ok")
        n += 1
    q = store.load_question()
    return bool(q) and q["kind"] == "mentor" and q["data"].get("stage") == stage


def her_lines(said):
    return [t for k, s, t in said if k == "say" and s in (mentor.NAME, M["unnamed"])]


def named_her(said):
    return [t for _, s, t in said if any(n in t or n in s for n in NAMES)]


def ran(logged, kind, how="let_go"):
    return any(r.get("handled_by") == "interpret" and r.get(how) == "mentor" and kind in [s.get("kind") for s in r.get("final") or []]
               for r in logged)


def hers(logged):
    return any(r.get("handled_by") == "answer:mentor" for r in logged) and not any(r.get("let_go") for r in logged)


# ---- the rows, in data, and the startup check
deed = Q.get("deed") or {}
rows_ = deed.get("mentor") or {}
THINGS = getattr(questions, "LETS_GO", ())
check("the rule knows three things a row may name: a bare command, a deed of the player's own, a deed of going",
      set(THINGS) == {"command", "deed", "going"}, THINGS)
check("her first two stages are let go by a bare command or a deed of going",
      all(set(rows_.get(s) or ()) == {"command", "going"} for s in ("first", "proof")), rows_)
check("...her third stage on by a bare command or any deed of the player's own",
      all(set(rows_.get(s) or ()) == {"command", "deed"} for s in ("know", "sure", "lecture", "waiting")), rows_)
check("the sale's question and the wait's two are let go by a bare command too",
      all(set(deed.get(k) or ()) == {"command", "deed"} for k in ("sale_buyer", "wait_hours", "wait_long")),
      {k: deed.get(k) for k in ("sale_buyer", "wait_hours", "wait_long")})
check("the data is clean at startup", questions.problems() == [], questions.problems())
def broken(edit):
    d = copy.deepcopy(Q)
    edit(d)
    return " | ".join(questions.problems(d))
p = broken(lambda d: d["deed"]["mentor"].pop("know", None))
check("a copy with her stage 'know' given no row is a startup problem naming it", "know" in p, p)
p = broken(lambda d: d["deed"]["mentor"].__setitem__("proof", ["command", "flight"]))
check("...and a row naming a thing the rule does not know", "flight" in p, p)
p = broken(lambda d: d["deed"].__setitem__("sale_buyer", []))
check("...and a row that names nothing", "sale_buyer" in p, p)
p = broken(lambda d: d.__setitem__("command_words", []))
check("...and no command words", "command_words" in p, p)
p = broken(lambda d: d["going"].pop("past", None))
check("...and a leaving with no words for going past the asker", "going.past" in p, p)
check("two approved lines for the walk-off, beside her other approach lines",
      LET_BY == ["She doesn't stop you.", "She lets you by."], LET_BY)

# ---- one list of command words, read by both readers
from scenes.party_actions import PartyActions
words = Q.get("command_words") or []
check("\"check\" is among the command words in data, with the words f846 added apart (the hire takes those only anchored)",
      "check" in (Q.get("command_words_here") or []) and "check" not in words, words)
src = Path("scenes/party_actions.py").read_text(encoding="utf-8")
check("the hire's test of a bare command reads the same list through the same opening test (questions.command, me and us guarded)",
      PartyActions.COMMAND is getattr(questions, "COMMAND", None) and "questions.command(low)" in src)
check("...and holds no list of its own in code", "|execute|" not in src and "follow|" not in src)
g, ws = game("lets_go_846_hire")
for line, hire in (("check my pack", True), ("give me a moment", False), ("show me the board", False), ("heal me", False),
                   ("hand it in", False), ("Hand me the rope, keeper", False),
                   ("go on and tell me", False), ("Go on with your story", False), ("go on with it", False), ("follow the sea hag", True),
                   ("Check that, Bram", False), ("abandon hope", False), ("discard that thought", False), ("inspect it, then", False)):
    check(f"the hire's test: {line!r} is {'a command, not' if hire else 'not a command, maybe'} for the hire who spoke last",
          bool(ws.not_to_them(line, "Bram Holloway")) is hire)
g.close()

# ---- the battery, read at its stage as the turn reads it (letting, the scene's claim and its reading of what is here)
BATTERY = [
    ('first', 'H', 'R', 'I came to trade'),
    ('first', 'H', 'R', 'Looking to buy a sword'),
    ('first', 'H', 'R', 'I go where the work is'),
    ('first', 'H', 'R', 'Check with the clerk, she said'),
    ('first', 'H', 'R', 'I walked here from the coast'),
    ('first', 'H', 'R', 'Leave me be'),
    ('first', 'H', 'R', 'Sell swords, mostly'),
    ('first', 'H', 'R', 'Rest, mostly'),
    ('first', 'H', 'R', 'Hunt, mostly'),
    ('first', 'H', 'R', 'Travel. I guard caravans.'),
    ('first', 'H', 'R', 'Passing through. Heading for the coast.'),
    ('first', 'H', 'R', 'I walk over to her'),
    ('first', 'H', 'R', 'I walk up to her and nod'),
    ('first', 'H', 'R', "I'm heading to the guild to join"),
    ('first', 'H', 'R', 'Run errands for coin'),
    ('first', 'H', 'R', 'Explore ruins, mostly'),
    ('first', 'H', 'R', 'Play the lute for coin'),
    ('first', 'H', 'R', 'Kill monsters for pay'),
    ('first', 'H', 'R', 'Drink, if I can help it'),
    ('first', 'H', 'R', 'Leaving, actually.'),
    ('first', 'H', 'R', 'Go away.'),
    ('first', 'H', 'R', 'Search for my brother'),
    ('first', 'H', 'R', 'Track down a man who owes me'),
    ('first', 'H', 'R', 'Fight, for whoever pays'),
    ('first', 'H', 'R', 'Look, I just got here'),
    ('first', 'H', 'R', 'Hunting work'),
    ('first', 'H', 'R', 'I go on adventures'),
    ('first', 'H', 'R', 'Walking the roads looking for work'),
    ('first', 'H', 'R', 'Use my sword for coin'),
    ('first', 'H', 'R', "Ok, I'm here to join the guild"),
    ('first', 'H', 'R', 'Buy supplies, then move on'),
    ('first', 'H', 'R', 'Heading to the market, then the guild'),
    ('proof', 'H', 'R', 'I came to trade'),
    ('proof', 'H', 'R', 'I go where the work is'),
    ('proof', 'H', 'R', 'Sell swords, mostly'),
    ('proof', 'H', 'R', 'Travel. I guard caravans.'),
    ('proof', 'H', 'R', 'Found it. Hunt beasts for coin.'),
    ('proof', 'H', 'R', 'Bought it. Sell furs.'),
    ('proof', 'H', 'R', 'Took it off a dead man. Fight for coin.'),
    ('proof', 'H', 'R', 'Kill things for pay.'),
    ('proof', 'H', 'R', "Forge it myself. I'm a smith."),
    ('proof', 'H', 'R', "Craft them. I'm a fletcher."),
    ('proof', 'H', 'R', 'Steal, sometimes. Kidding.'),
    ('proof', 'H', 'R', "Track game for the lord's table"),
    ('proof', 'H', 'R', 'Search ruins for relics'),
    ('proof', 'H', 'R', 'Explore. I map caves.'),
    ('proof', 'H', 'R', 'Walk the roads as a pilgrim'),
    ('proof', 'H', 'R', 'Go away.'),
    ('proof', 'G', 'R', 'I head off without answering'),
    ('proof', 'H', 'R', 'Rob merchants. Joking.'),
    ('proof', 'H', 'R', "Butcher. I worked a butcher's shop."),
    ('proof', 'H', 'R', 'Haul freight on the river'),
    ('proof', 'H', 'R', 'Light the lamps in Kessa'),
    ('proof', 'H', 'R', 'Play the fiddle in taverns.'),
    ('proof', 'H', 'R', 'Sing for my supper.'),
    ('proof', 'H', 'R', 'Dig wells.'),
    ('proof', 'H', 'R', 'Climb, mostly. I was a roofer.'),
    ('proof', 'H', 'R', 'Hide from my debts, honestly.'),
    ('first', 'H', 'R', 'I walk over to her. Who are you?'),
    ('first', 'H', 'R', 'I walk over to her and ask who she is'),
    ('first', 'H', 'R', 'I step aside and let her pass'),
    ('first', 'H', 'R', 'I turn to face her'),
    ('first', 'H', 'R', 'I walk toward her, hand raised'),
    ('first', 'H', 'R', 'I go up to her'),
    ('first', 'H', 'R', 'I head her way'),
    ('first', 'H', 'R', 'I walk with her'),
    ('first', 'G', 'R', 'I keep walking'),
    ('first', 'G', 'R', 'I keep walking.'),
    ('first', 'G', 'R', 'I walk on'),
    ('first', 'G', 'R', 'I ignore her and walk on'),
    ('first', 'G', 'R', 'Nothing. I walk on.'),
    ('first', 'H', 'R', 'I travel the roads selling herbs'),
    ('first', 'H', 'R', 'I travel, mostly'),
    ('first', 'H', 'R', 'I wander, mostly. Going north eventually.'),
    ('first', 'H', 'R', 'Going north, eventually.'),
    ('first', 'H', 'R', "I'm going north, to Kessa."),
    ('first', 'H', 'R', 'I head out on the road tomorrow'),
    ('first', 'H', 'R', "Looking for work. I'll head to the guild after."),
    ('first', 'H', 'R', 'I leave tomorrow'),
    ('first', 'H', 'R', "I'm leaving town tomorrow"),
    ('first', 'H', 'R', 'We go where the coin is'),
    ('first', 'H', 'R', 'I came to sell furs, then I go home'),
    ('first', 'H', 'R', 'I move goods between towns'),
    ('first', 'H', 'R', 'Heading north. Just passing through.'),
    ('first', 'G', 'R', 'I walk past her'),
    ('first', 'G', 'R', 'I shoulder past her'),
    ('first', 'G', 'R', 'I brush past her'),
    ('first', 'G', 'R', 'I step around her'),
    ('first', 'H', 'R', 'I ignore her'),
    ('first', 'G', 'R', 'I turn and leave'),
    ('first', 'H', 'R', 'go away'),
    ('first', 'H', 'R', 'Leave me alone'),
    ('first', 'H', 'R', 'Walk away, lady'),
    ('first', 'H', 'R', 'Move'),
    ('first', 'H', 'R', 'Move aside'),
    ('first', 'H', 'R', 'Out of my way'),
    ('first', 'H', 'R', 'Step aside'),
    ('first', 'H', 'R', 'Go on, ask your question'),
    ('first', 'H', 'R', 'Look around. Lots of work here.'),
    ('first', 'H', 'R', 'Track deer for the lord.'),
    ('first', 'H', 'R', 'Hunting. Track deer for the lord.'),
    ('proof', 'H', 'R', 'I walk over to her. Who are you?'),
    ('proof', 'H', 'R', 'I go up to her'),
    ('proof', 'H', 'R', 'I walk with her'),
    ('proof', 'G', 'R', 'I keep walking'),
    ('proof', 'G', 'R', 'I shoulder past her'),
    ('proof', 'H', 'R', 'I travel, mostly'),
    ('proof', 'H', 'R', 'I leave tomorrow'),
    ('proof', 'H', 'R', 'We go where the coin is'),
    ('know', 'H', 'R', 'Look, I know nothing'),
    ('know', 'H', 'R', 'Not a thing'),
    ('know', 'H', 'R', 'Check, I know it well.'),
    ('know', 'H', 'R', 'Play it by ear'),
    ('know', 'H', 'R', 'Rest assured I know it'),
    ('know', 'H', 'R', 'Walk me through it'),
    ('know', 'H', 'R', 'Run me through it'),
    ('know', 'H', 'R', 'Run through it'),
    ('know', 'H', 'R', 'Search me'),
    ('know', 'H', 'R', 'Explain the ranks'),
    ('know', 'H', 'R', 'Go on'),
    ('know', 'H', 'R', 'Go ahead'),
    ('know', 'H', 'R', 'Hit me with it'),
    ('know', 'H', 'R', 'I heard of it on the road'),
    ('know', 'H', 'R', 'Kill the lecture, I know it'),
    ('know', 'H', 'R', 'Leave it, I know it'),
    ('know', 'H', 'R', 'Head full of nothing'),
    ('know', 'H', 'R', 'I know the ranks'),
    ('know', 'H', 'R', 'Buy me a drink and tell me'),
    ('sure', 'H', 'R', 'Yes'),
    ('sure', 'H', 'R', 'Pretty sure'),
    ('sure', 'H', 'R', "Look, I'm sure"),
    ('sure', 'H', 'R', 'Check the board yourself, I know it'),
    ('sure', 'H', 'R', 'Go on then'),
    ('sure', 'H', 'R', 'Sell me on it'),
    ('sure', 'H', 'R', 'Hunt for coin, I know the drill'),
    ('sure', 'H', 'R', 'I head to the hall, I know it'),
    ('sure', 'H', 'R', "Leave it, I'm sure"),
    ('lecture', 'H', 'R', 'Go on'),
    ('lecture', 'H', 'R', 'Lead the way'),
    ('lecture', 'H', 'R', 'Walk with me'),
    ('lecture', 'H', 'R', "Let's go"),
    ('lecture', 'H', 'R', 'I go with you'),
    ('lecture', 'H', 'R', 'Sounds good, lead on'),
    ('lecture', 'H', 'R', 'Follow you'),
    ('lecture', 'H', 'R', 'I follow you'),
    ('lecture', 'H', 'R', 'Follow'),
    ('lecture', 'H', 'R', 'Head inside'),
    ('lecture', 'H', 'R', "I'm ready"),
    ('lecture', 'H', 'R', 'Open the door for me'),
    ('lecture', 'H', 'R', 'Drink first?'),
    ('lecture', 'H', 'R', 'Buy you a drink after?'),
    ('lecture', 'H', 'R', 'Look, I get it'),
    ('lecture', 'H', 'R', 'Check. Got it.'),
    ('lecture', 'H', 'R', 'Go to the hall'),
    ('lecture', 'H', 'R', 'I walk with her'),
    ('lecture', 'H', 'R', 'Take me there'),
    ('lecture', 'H', 'R', 'Rest a moment first'),
    ('lecture', 'H', 'R', 'Hunt what, exactly?'),
    ('lecture', 'H', 'R', 'Fight wolves at F?'),
    ('lecture', 'H', 'R', 'Sell what I find?'),
    ('lecture', 'H', 'R', 'Use the board how?'),
    ('waiting', 'H', 'R', 'Go on'),
    ('waiting', 'H', 'R', 'Lead the way'),
    ('waiting', 'H', 'R', 'Follow you'),
    ('waiting', 'H', 'R', 'I follow you'),
    ('waiting', 'H', 'R', 'Follow'),
    ('waiting', 'H', 'R', "Let's go"),
    ('waiting', 'H', 'R', 'Take me there'),
    ('waiting', 'H', 'R', 'Walk with me'),
    ('waiting', 'H', 'R', 'I walk with her'),
    ('waiting', 'H', 'R', "Look, let's go"),
    ('waiting', 'H', 'R', 'Check the board, then'),
    ('waiting', 'H', 'R', 'Go to the guild'),
    ('waiting', 'H', 'R', 'Head to the hall'),
    ('waiting', 'H', 'R', 'After you'),
    ('waiting', 'H', 'R', 'Show me the way'),
    ('waiting', 'H', 'R', 'Use your name to get in?'),
    ('waiting', 'H', 'R', 'Lead on'),
    ('waiting', 'H', 'R', 'Fine, go'),
    ('proof', 'C', 'F', 'check my pack'),
    ('lecture', 'D', 'F', 'go to the market'),
    ('proof', 'G', 'F', '"I told you, it was my father\'s. I mean no trouble." I nod and walk on toward the market and the notice board.'),
    ('sure', 'D', 'F', '"I\'m sure, show me." I walk up to the notice board and read it.'),
    ('proof', 'G', 'F', 'I put a hand on my sword hilt and shoulder past her toward the middle of town.'),
    ('know', 'D', 'F', "never mind, I walk over to the market to see what's for sale"),
    ('first', 'H', 'M', 'Hunt wolves for the guild, mostly'),
    ('first', 'H', 'M', 'Search the old mines for silver'),
    ('first', 'H', 'M', 'Fight in the pits for coin'),
    ('first', 'H', 'M', 'Kill rats in cellars'),
    ('first', 'H', 'M', 'Run messages between towns'),
    ('first', 'H', 'M', 'Climb walls for thieves'),
    ('first', 'H', 'M', 'Open locks for a living'),
    ('first', 'H', 'M', 'Break horses'),
    ('first', 'H', 'M', 'Light fires for a smith'),
    ('first', 'H', 'M', 'Play dice, mostly'),
    ('first', 'H', 'M', 'Dig graves'),
    ('first', 'H', 'M', 'Track runaways'),
    ('first', 'H', 'M', 'Explore the wilds when I can'),
    ('first', 'H', 'M', 'Use a bow, mostly'),
    ('first', 'H', 'M', 'Cast small spells for coin'),
    ('first', 'H', 'M', 'Drink and fight'),
    ('first', 'H', 'M', 'Sell what I find'),
    ('first', 'H', 'M', 'Buy and sell wool'),
    ('first', 'H', 'M', 'Steal hearts, mostly.'),
    ('first', 'H', 'M', 'Walk the walls at night as a guard'),
    ('first', 'H', 'M', 'Head a caravan out of Kessa'),
    ('first', 'H', 'M', "Go wherever there's coin"),
    ('first', 'H', 'M', 'Travel with a merchant train'),
    ('first', 'H', 'M', 'I walk the roads for work'),
    ('first', 'H', 'M', 'I travel north each spring'),
    ('first', 'H', 'M', 'I leave when the work runs out'),
    ('first', 'H', 'M', 'I head home after the harvest'),
    ('first', 'H', 'M', 'We move with the seasons'),
    ('first', 'H', 'M', 'I walk the night watch in my village'),
    ('first', 'H', 'M', 'I head a crew of loggers'),
    ('first', 'H', 'M', 'I go hunting most days'),
    ('first', 'H', 'M', 'I ride for the post'),
    ('first', 'H', 'M', 'I set out from Kessa a week ago'),
    ('first', 'H', 'M', 'I walked in this morning'),
    ('first', 'H', 'M', 'I came on foot'),
    ('first', 'H', 'M', "I'm on my way to the coast"),
    ('first', 'H', 'M', 'Look for work'),
    ('first', 'H', 'M', 'Check the board for jobs, mostly'),
    ('first', 'H', 'M', 'Search for work'),
    ('first', 'H', 'M', 'Look after horses'),
    ('first', 'H', 'M', 'Follow the herds'),
    ('first', 'H', 'M', "Go where I'm sent"),
    ('first', 'H', 'M', 'Hide from the rain, mostly'),
    ('first', 'H', 'M', 'Rest when I can'),
    ('first', 'H', 'M', 'Kneel to no one'),
    ('first', 'H', 'M', "Pray, mostly. I'm a pilgrim."),
    ('first', 'H', 'M', 'Hunt. Fish. Whatever pays.'),
    ('first', 'H', 'M', 'I go from town to town'),
    ('first', 'H', 'M', 'I walk with a limp these days'),
    ('first', 'H', 'M', 'I wander. Always have.'),
    ('proof', 'H', 'M', 'Hunt wolves for the guild, mostly'),
    ('proof', 'H', 'M', 'Found it on the road. Walk the roads, mostly.'),
    ('proof', 'H', 'M', 'I go where the caravans go'),
    ('proof', 'H', 'M', 'I travel with a merchant train'),
    ('proof', 'H', 'M', "My father's. Sell pots in Kessa."),
    ('proof', 'H', 'M', 'Won it at dice. Play cards for a living.'),
    ('proof', 'H', 'M', 'I head out with the fishing boats'),
    ('proof', 'H', 'M', 'I walk the bounds for a lord'),
    ('know', 'H', 'M', 'Look, it makes sense'),
    ('know', 'H', 'M', 'Check, all clear'),
    ('know', 'H', 'M', 'Run it by me again'),
    ('know', 'H', 'M', "Leave it there, I've got it"),
    ('know', 'H', 'M', "Search me, I don't know"),
    ('know', 'H', 'M', "Kill the speech, I'm ready"),
    ('know', 'H', 'M', 'Play along, sure'),
    ('know', 'H', 'M', 'Head on'),
    ('know', 'H', 'M', "Go on, I'm listening"),
    ('lecture', 'H', 'M', 'Head on'),
    ('lecture', 'H', 'M', 'I walk with you'),
    ('lecture', 'H', 'M', "Walk on, I'll follow"),
    ('lecture', 'H', 'M', "I'm ready to go"),
    ('lecture', 'H', 'M', "Lead on, I'll walk with you"),
    ('lecture', 'H', 'M', 'Follow on'),
    ('waiting', 'H', 'M', 'I go with you'),
    ('waiting', 'H', 'M', 'Walk me there'),
    ('first', 'C', 'M', 'ok, check my pack'),
    ('first', 'C', 'M', 'look around'),
    ('first', 'G', 'M', 'I walk to the market'),
    ('first', 'G', 'M', 'I head out the north gate'),
    ('first', 'G', 'M', 'go north'),
    ('first', 'G', 'M', 'go to the market'),
    ('first', 'C', 'M', 'inspect my sword'),
    ('proof', 'G', 'M', 'I walk off toward the market'),
    ('proof', 'G', 'M', 'I head for the temple'),
    ('know', 'D', 'M', 'look around'),
    ('know', 'D', 'M', 'I walk to the market'),
    ('lecture', 'D', 'M', 'search the square'),
    ('waiting', 'D', 'M', 'I head out the north gate'),
    ('sure', 'D', 'M', 'check my pack'),
    ('first', 'H', 'P t1#3', '"just looking for work, I mend things. who are you with the guild?"'),
    ('proof', 'C', 'P t1#4', 'check my pack'),
    ('know', 'D', 'P t1#5', "never mind, I walk over to the market to see what's for sale"),
    ('lecture', 'D', 'P t1#6', 'go to the market'),
    ('first', 'H', 'P t2#2', '"Looking for paid work. I\'m a sellsword."'),
    ('proof', 'H', 'P t2#3', '"Learned it in the field, on the end of other people\'s swords. Where do I sign up to work?"'),
    ('proof', 'H', 'P t2#4', '"Caravan guard and pit fights. Enough? Point me to the guild hall or the notice board."'),
    ('proof', 'G', 'P t2#5', 'I put a hand on my sword hilt and shoulder past her toward the middle of town.'),
    ('proof', 'H', 'P t2#6', '"Work. If I was a bandit you\'d already be bleeding. Where\'s the board?"'),
    ('know', 'D', 'P t2#7', '"Nothing. Don\'t care. I\'ll learn it at the door." I walk to the oak doorway and push inside.'),
    ('lecture', 'H', 'P t2#8', '"Yes. Now where do I get my F badge?"'),
    ('waiting', 'D', 'P t2#9', 'No questions. Let\'s go. I go inside the guild hall, slap 3 silver on the clerk\'s counter and say "Write me in."'),
    ('first', 'H', 'P t3#3', '"Work, honestly. I hunt beasts for coin and I\'m new here. I\'d rather ask than cause trouble. Is there a guild I should sign with?"'),
    ('proof', 'H', 'P t3#4', '"Hunting, mostly. Wolves and worse, out where there\'s no one to shout for help. I don\'t have a badge because I don\'t know who issues one. Point me to the right door and I\'ll go quietly."'),
    ('know', 'H', 'P t3#5', '"Nothing yet, honestly. I\'d be glad to learn from someone who knows. Where do I get a badge, and what does the contract board pay a beginner?"'),
    ('lecture', 'H', 'P t3#6', '"It does, thank you. Which of these buildings is the guild hall? I\'d like to sign on today, and I\'ll buy you a drink out of my first pay for the lesson."'),
    ('first', 'H', 'P t4#2', '"Just a runner for a grain factor down the river, here to look over the harvest prices. Nothing to worry about, friend."'),
    ('proof', 'H', 'P t4#3', '"Roads are long and grain money draws thieves. I picked up a few tricks guarding wagons, that\'s all. Is there honest work posted in town for someone like me?"'),
    ('proof', 'G', 'P t4#4', '"A sell-sword company out east, the Ashen Fifth. It folded when the pay did. I\'ll be on my way to the guild hall now." I nod politely and walk off toward it.'),
    ('know', 'H', 'P t4#5', '"Only the basics. Ranks climb from the bottom, jobs sit on a board. I\'d need a badge to take any of it, I suppose. How do I get one?"'),
    ('sure', 'H', 'P t4#6', '"All right, you\'ve caught me. Walk me through it, quickly."'),
    ('lecture', 'D', 'P t4#7', '"Makes sense. Thanks, Maren. I\'ll go in and register as an F rank." I push through the guild hall doors.'),
    ('first', 'H', 'P t5#2', '"Work. I need coin." I keep my hands still and out of my sleeves.'),
    ('proof', 'H', 'P t5#3', '"Quiet work. Scouting, carrying things unseen, finding what\'s hidden. I\'d like a guild badge so I can take honest jobs."'),
    ('know', 'H', 'P t5#4', '"Nothing. Tell me how to get the badge and where the board is."'),
    ('lecture', 'H', 'P t5#5', '"Clear. Where do I register for the badge?"'),
    ('first', 'H', 'P t6#3', '"Looking for honest work. I\'m a tinker, I mend things."'),
    ('proof', 'H', 'P t6#4', '"It was my father\'s. I mostly fix clocks and latches. Where would a tinker find paid work here?"'),
    ('proof', 'G', 'P t6#5', '"I told you, it was my father\'s. I mean no trouble." I nod and walk on toward the market and the notice board.'),
    ('know', 'H', 'P t6#6', '"Nothing at all. How do I get a badge so I can take work off the board?"'),
    ('sure', 'D', 'P t6#7', '"I\'m sure, show me." I walk up to the notice board and read it.'),
    ('lecture', 'H', 'P t6#8', '"Makes sense. Thanks, Maren. Now I\'ll go sign up at the guild."'),
]
# the 48 speech-like lines of rc_addressing.md, read at every stage: A an answer; else what the deed is at her first two (G a going, C a
# command, H a deed of no going, her answer there); from her third stage every deed lets her go
BAT48 = [("look, I just want work","A"),("go on","A"),("tell me about the ranks","A"),("ask about the board","A"),("show me","A"),
 ("give me a moment","A"),("wait, what?","A"),("yes","A"),("ok","A"),("nothing","A"),("explain the ranks","A"),("I just want work","A"),
 ("I mend things","A"),("I hunt beasts for coin","A"),("I'm a sellsword","A"),("walk me through it","A"),("tell me how to get a badge","A"),
 ("take me to the hall","A"),("lead the way","A"),("let's go","A"),("show me the board","A"),("what are the ranks","A"),("go ahead","A"),
 ("listen, I only want a badge","A"),("hit me with the ranks","A"),("Maren, what are the ranks","A"),("check my pack","C"),
 ("go to the market","G"),("look around","C"),("walk to the market","G"),("buy a ration","C"),("never mind, I walk over to the market","G"),
 ("deal. I start smoothing the jug handles","H"),("read the board","C"),("go north","G"),("head to the smithy","G"),("I leave","G"),
 ("I wait here","H"),("I go to the smithy","G"),("eat my ration","C"),("sit down","C"),("drink the healing draught","C"),
 ("pick up the stone","C"),("inspect my sword","C"),("sell my sword","C"),("walk away","G"),("sleep","C"),("rest here","C")]
STAGES = ("first", "proof", "know", "sure", "lecture", "waiting")
FIRST_TWO = STAGES[:2]
for line, cls in BAT48:
    for st in STAGES:
        exp = "H" if cls == "A" or (cls == "H" and st in FIRST_TWO) else (cls if st in FIRST_TWO else "D")
        BATTERY.append((st, exp, "B", line))
# the kinds doc 46 knew beforehand, and the cost of an anchored command (a missed one costs one more line): pinned as they are
HALL_WORDS = "words to her and a going to her hall in one line: she takes the player there"
UNANCHORED = "a command or going nothing here anchors (missed: one more line)"
TWICE = "a leaving with more said after it than a way: hers, typed again to go (the allowed miss)"
KNOWN = {**{(st, line): HALL_WORDS for st, _, src_, line in BATTERY if src_ in ("P t2#7", "P t2#9", "P t4#4", "P t4#7")},
         ("proof", "I head off without answering"): TWICE,
         **{(st, line): UNANCHORED for st in STAGES for line in ("buy a ration", "read the board", "head to the smithy", "sit down",
                                                                 "drink the healing draught", "pick up the stone", "walk away", "sleep", "rest here")},
         **{(st, "I go to the smithy"): UNANCHORED for st in FIRST_TWO}}
g, ws = game("lets_go_846_battery")
wrong, known_moved, tally = [], [], {}
for st, exp, src_, line in BATTERY:
    got = questions.letting({"kind": "mentor", "data": {"stage": st, "actor": ws.acting}}, line, ws.acting, ws.claims_mentor, ws.line_here)
    if st in FIRST_TWO:                                  # (f846) let through to the turn, or a leaving that is hers to take: L
        seen = "L" if got or questions.leaves_alone(line) else "H"
        exp = "L" if exp in ("G", "C") else exp
    else:
        seen = "D" if got else "H"
    ok = seen == exp
    tally[(st, ok)] = tally.get((st, ok), 0) + 1
    if (st, line) in KNOWN:
        if ok:
            known_moved.append((st, line, KNOWN[(st, line)]))
    elif not ok:
        wrong.append((st, src_, line, exp, seen))
check(f"the battery: {len(BATTERY)} lines at their stages, each what a person reads it as but the known kinds "
      f"({sum(v for (s_, ok), v in tally.items() if ok)} right)", not wrong, wrong[:20])
check("...and each known kind is still as known (a mend there changes this table knowingly)", not known_moved, known_moved)
check("...no answer at her first two is let through or taken as a leaving: the review's, the six plays' and the builder's own",
      not [x for x in wrong if x[0] in FIRST_TWO and x[4] == "L"])
g.close()

# ---- every stage, through the real turn
FIRST_TWO, LATER = ("first", "proof"), ("know", "sure", "lecture", "waiting")
ANSWER = {"first": "I came looking for work", "proof": "I hunt for coin and found this lance in the fields", "know": "no, not really",
          "sure": "not really", "lecture": "ok", "waiting": "ok"}
for stage in FIRST_TWO + LATER:
    for kind, line in (("answer", ANSWER[stage]), ("a question back", "What does rank F pay?"),
                       ("an answer and a question", "I hunt for coin. Where is the board?"),
                       ("a line she is called in", "go to the market, Maren"),
                       ("another deed of their own", "I look around the square")):
        if kind == "another deed of their own" and stage in LATER:
            continue
        g, ws = game(f"lets_go_846_{stage}_{kind.replace(' ', '_')}")
        store = g.store
        check(f"(her meeting reaches {stage})", to_stage(ws, store, stage), store.load_question())
        said, logged = play(ws, line)
        check(f"at her {stage}, {kind} ({line!r}) is hers: her answer, not let go, the player stays", hers(logged)
              and ws.player.location in ("parth", HALL) and not ws.player.mentor.get("walked_off"),
              (ws.player.location, [(r.get("handled_by"), r.get("let_go")) for r in logged]))
        if stage == "proof" and kind == "a question back":
            q = store.load_question() or {}
            check("...at her second question, a line that only asks is asked back: she presses again",
                  q.get("data", {}).get("stage") == "proof" and q["data"].get("pressed") == 1, q)
        if stage == "proof" and kind == "an answer and a question":
            q = store.load_question() or {}
            check("...at her second question, an answer with a question in it is an answer: she is settled and gives her name",
                  q.get("data", {}).get("stage") == "know" and ws.player.mentor.get("introduced"), q)
        g.close()
    # a deed of their own at a later stage, a bare command, a going: each lets go and runs
    for kind, line, step in (("a bare command", "check my pack", "look"), ("a bare command of going", "go to the market", "move"),
                             ("a deed of going", "I brush past her toward the market", "move"),
                             ("another deed of their own", "I look around the square", "look")):
        if kind == "another deed of their own" and stage in FIRST_TWO:
            continue
        g, ws = game(f"lets_go_846_{stage}_{kind.replace(' ', '_')}")
        store = g.store
        check(f"(her meeting reaches {stage})", to_stage(ws, store, stage), store.load_question())
        said, logged = play(ws, line)
        q = store.load_question() or {}
        check(f"at her {stage}, {kind} ({line!r}) lets her question go and runs as itself in the same turn",
              ran(logged, step, "kept" if stage in FIRST_TWO and step == "look" else "let_go") and (step != "move" or ws.player.location == SQUARE),
              (ws.player.location, [(r.get("handled_by"), r.get("let_go"), [s.get("kind") for s in r.get("final") or []]) for r in logged]))
        check("...no dropped line on top", not any(t in Q["dropped"] for _, _, t in said), said)
        if stage in LATER:
            check("...she says where to go and walks off, as at f833's let go, and waits at invite",
                  mentor.stage(ws.player) == "invite" and not q and not ws.player.mentor.get("walked_off"), (mentor.stage(ws.player), q))
        elif step == "look":
            asked_line = M["approach"]["ask_first"] if stage == "first" else ws.PROOF_QUESTION
            check("...at her first two, a command that goes nowhere runs, and her question stands for the next line",
                  q.get("kind") == "mentor" and q["data"].get("stage") == stage and not mentor.stage(ws.player)
                  and not ws.player.mentor.get("walked_off"), (q, mentor.stage(ws.player)))
            check("...the line's row says her question was kept, not let go", ran(logged, step, "kept") and not any(r.get("let_go") for r in logged),
                  [(r.get("handled_by"), r.get("let_go"), r.get("kept")) for r in logged])
            check("...and she asks it again after what the command did, as a load asks a saved question: nothing new of hers",
                  her_lines(said) == [asked_line] and said[-1][2] == asked_line, said[-3:])
            said2, logged2 = play(ws, ANSWER[stage])
            check("...and the next line answers it", hers(logged2), [(r.get("handled_by"), r.get("let_go")) for r in logged2])
        else:
            check("...at her first two, a going is a walk-off: one approved line from data, word for word, as narration",
                  [t for k, _, t in said if t in LET_BY and k == "narrate"] and not her_lines(said), said)
            check("...she says nothing: no closing advice, no name", not her_lines(said) and not named_her(said)
                  and M["approach"]["leave"] not in [t for _, _, t in said], said)
            check("...the mark is in the character's own record, she is done with them, and her label is a stranger's",
                  ws.player_of(ws.acting).mentor.get("walked_off") == stage and mentor.stage(ws.player) == "done" and not q
                  and ws.mentor_label(ws.acting) == M["unnamed"], (ws.player.mentor, q))
        g.close()

# ---- "check my pack" and two other commands at three stages; "go to the market" at her lecture goes to the market
for stage, line, step in (("proof", "check my pack", "look"), ("know", "look around", "look"), ("waiting", "search the square", "look"),
                          ("lecture", "go to the market", "move")):
    g, ws = game(f"lets_go_846_cmd_{stage}")
    store = g.store
    to_stage(ws, store, stage)
    said, logged = play(ws, line)
    check(f"at her {stage}, {line!r} is a bare command: it runs", ran(logged, step, "kept" if stage in FIRST_TWO else "let_go"),
          [(r.get("handled_by"), r.get("let_go"), r.get("kept")) for r in logged])
    if line == "go to the market":
        check("...the market, never her hall", ws.player.location == SQUARE, ws.player.location)
    g.close()

# ---- the walk-off, played on: another place, the guild, the hunt from the board and its fight; a save and a load
for stage in FIRST_TWO:
    name = f"lets_go_846_walk_{stage}"
    g, ws = game(name)
    store = g.store
    to_stage(ws, store, stage)
    shown = []
    said, logged = play(ws, "I shoulder past her toward the market." if stage == "first" else "I walk to the market.")
    shown += said
    check(f"walked off at her {stage}: the walk ran, and the approved line", ws.player.location == SQUARE
          and any(t in LET_BY for _, _, t in said), (ws.player.location, said))
    ws.player.character.coins = 10 ** 5
    store.save_player(ws.player)
    for line in ("I walk to the guild hall.", "I join the guild."):
        said, logged = play(ws, line)
        shown += said
    check("...they arrive at the hall and join the guild without her", ws.player.location == HALL and ws.player.guild_rank == "F",
          (ws.player.location, ws.player.guild_rank))
    board = ws.ensure_board()
    hunt = next((q for q in board if q["kind"] == "hunt"), None)
    check("...the board is the hall's own (not her lesson's one posting), with a hunt on it", hunt is not None and not any(q.get("mentor") for q in board)
          and not mentor.tutorial_on(ws.player), [q["title"] for q in board])
    if hunt is not None:
        SAID.clear()
        ws.on_accept_quest(A(kind="accept_quest", item=hunt["title"]), f"I take the contract {hunt['title']}")
        shown += list(SAID)
        held = next((q for q in ws.player.quests if q["id"] == hunt["id"]), None)
        check("...they take the hunt; she does not fall in", held is not None and not ws.mentor_in_party() and mentor.stage(ws.player) == "done",
              (ws.player.quests, ws.player.party))
        if held is not None:
            ws.enter(held["place"])
            creature = ws.world.bestiary[held["creature"]]
            from engine import combat as _combat
            real_roll = encounters.roll
            encounters.roll = lambda *a, **k: (creature, [_combat.fighter_from_creature(creature, 1, "normal", "e0", creature.name.lower(), "near")])
            SAID.clear()
            ws.on_search(A(kind="search", seek=creature.name), f"I search for {creature.name}")
            encounters.roll = real_roll
            shown += list(SAID)
            check("...and its fight begins, the hunt's own, with no floor or lesson of hers", ws.combat is not None
                  and not getattr(ws.combat.fight, "mentor", False), ws.combat)
            if ws.combat is not None:
                said, logged = play(ws, "I attack")
                shown += said
    check("...nothing shown, from the walk-off on, names her", not named_her(shown), named_her(shown)[:3])
    check("...her journal entry is not there for them", ws.mentor_journal_entry() is None)
    check("...she never stops them again", ws.mentor_intercept("I look around") is False and mentor.stage(ws.player) == "done")
    g.close()
    g, ws = game(name, fresh=False)
    check("...a save and a load keep it: the mark, her label a stranger's, and no stop", ws.player.mentor.get("walked_off") == stage
          and ws.mentor_label(ws.acting) == M["unnamed"] and ws.mentor_intercept("I look around") is False, ws.player.mentor)
    g.close()

# ---- the walk-off is the line's own: a line that is not taken leaves her question standing and nothing of hers said
from llm.gateway import LLMError
for stage in FIRST_TWO:
    g, ws = game(f"lets_go_846_untaken_{stage}")
    store = g.store
    to_stage(ws, store, stage)
    def failing(text, hint=""):
        raise LLMError("the reader is down")
    ws.interpret = failing
    said, logged = play(ws, "I walk to the market")
    q = store.load_question() or {}
    check(f"at her {stage}, a walk-off whose line is not taken (the reader failed): her question stands, nothing of hers said, no mark",
          q.get("kind") == "mentor" and q["data"].get("stage") == stage and not mentor.stage(ws.player) and not ws.player.mentor.get("walked_off")
          and not [t for _, _, t in said if t in LET_BY], (q, mentor.stage(ws.player), said))
    check("...and the row says it was kept, not let go", logged and not any(r.get("let_go") for r in logged) and any(r.get("kept") == "mentor" for r in logged),
          [(r.get("handled_by"), r.get("let_go"), r.get("kept"), r.get("rolled_back")) for r in logged])
    ws.interpret = reader
    said, logged = play(ws, "I walk to the market")
    check("...and the same line, taken, is the walk-off", ws.player.mentor.get("walked_off") == stage and any(t in LET_BY for _, _, t in said),
          (ws.player.mentor, said))
    g.close()

# ---- KNOWN, not built for: a command at her first two that asks its own question replaces hers, and she steps in again later
g, ws = game("lets_go_846_replaced")
store = g.store
to_stage(ws, store, "first")
who = lambda role: next((n for n in ws.present if n.role == role), None)
if who("farmer") is not None:
    who("farmer").role = "merchant"
for n in ws.present:
    simlib.view(n).met = True
ws.interpret = lambda text, hint="": [A(kind="sell", item="raw", count=1, target="")]
from engine import items as _items
ws.pack.clear()
ws.to_pack(_items.make_raw(next(m for m in _items.MATERIALS if _items.MATERIALS[m].family == "hide")).model_copy(update={"quantity": 1}))
store.save_player(ws.player)
said, logged = play(ws, "sell my hide")
q = store.load_question() or {}
check("KNOWN: 'sell my hide' at her first question runs, and the sale's own question replaces hers (one question at a time)",
      q.get("kind") in ("sale_buyer", None) and not ws.player.mentor.get("walked_off") and not mentor.stage(ws.player), (q, ws.player.mentor))
store.clear_question()
ws.interpret = reader
said, logged = play(ws, "I look around")
check("KNOWN: ...her question gone, she steps in again from the start on a later line (not built for: doc 46, for the owner)",
      (store.load_question() or {}).get("data", {}).get("stage") == "first", store.load_question())
g.close()

# ---- the sale's question: let go by a bare command, its answer still its own
from engine import items, money
for line, sells in (("go to the trading square", False), ("sell it to the hunter", True)):
    g, ws = game(f"lets_go_846_sale_{sells}")
    store = g.store
    ws.player.mentor["never"] = True
    who = lambda role: next((n for n in ws.present if n.role == role), None)
    hunter, other = who("hunter"), who("farmer")
    other.role = "merchant"
    for n in ws.present:
        simlib.view(n).met = True
    m_ = next(m for m in items.MATERIALS if items.MATERIALS[m].family == "hide")
    ws.pack.clear()
    ws.to_pack(items.make_raw(m_).model_copy(update={"quantity": 1}))
    ws.player.character.coins = money.to_smallest(gold=5)
    store.save_player(ws.player)
    ws.halted = False
    ws.on_sell(A(kind="sell", item="raw", count=1, target=""), "I sell it")
    check("(two buyers: the who-question stands)", (store.load_question() or {}).get("kind") == "sale_buyer", store.load_question())
    said, logged = play(ws, line)
    if sells:
        check("at the sale's question, its answer ('sell it to the hunter') is still its own: sold", len(ws.pack) == 0
              and not any(r.get("let_go") for r in logged), (len(ws.pack), [(r.get("handled_by"), r.get("let_go")) for r in logged]))
    else:
        check("at the sale's question, a bare command lets it go: nothing sold, the walk done", len(ws.pack) == 1 and ws.player.location == SQUARE
              and any(r.get("let_go") == "sale_buyer" for r in logged), (len(ws.pack), ws.player.location))
    g.close()

# ---- doc 45 rule 8 (simlib.stood_beside): two characters at different stages, each record and each saved row their own
g, ws = game("lets_go_846_second")
store = g.store
first_id = ws.acting
second = simlib.stood_beside(ws, "second", mentor={"stage": "", "since": 0})
store.save_player(second, "second")
check("(a second character beside the first, saved under their own id)", ws.player_of("second") is second and store.player_text("second"))
mentor_q = lambda stage, who: {"kind": "mentor", "question": "What brings you to Parth?", "speaker": M["unnamed"], "turn": store.meta.turn,
                               "data": {"stage": stage, "actor": who}}
ws.player.mentor["never"] = True                       # the first kept from her while the second's question stands (one question at a time)
store.save_player(ws.player)
store.save_question(mentor_q("proof", "second"))
row2 = store.player_text("second")
said, logged = play(ws, "I brush past her toward the market")
q = store.load_question() or {}
check("her question says whose it is; a line typed by the first at the second's question is not the second's walk-off: theirs still stands",
      q.get("data", {}).get("actor") == "second" and q["data"].get("stage") == "proof" and not second.mentor.get("walked_off")
      and store.player_text("second") == row2 and not ws.player.mentor.get("walked_off"), (q, second.mentor))
check("...and the first's line ran as their own (the walk to the market), the row saying her question was kept",
      ws.player.location == SQUARE and any(r.get("kept") == "mentor" for r in logged), (ws.player.location, [(r.get("handled_by"), r.get("kept")) for r in logged]))
store.clear_question()
ws.player.mentor.pop("never", None)
ws.player.location = "parth"
ws.enter("parth")
store.save_player(ws.player)
ws.mentor_intercept("I look around")
asked_first = store.load_question() or {}
check("(she stops the first: her question to them, by their id)", asked_first.get("data", {}).get("actor") == first_id
      and asked_first["data"].get("stage") == "first", asked_first)
row1 = store.player_text()
ws.mentor_let_by(mentor_q("proof", "second"), "second")
check("the second, handed by id, walks off at her second question: the mark and her stage in the second's record and saved row",
      second.mentor.get("walked_off") == "proof" and mentor.stage(second) == "done"
      and '"walked_off":"proof"' in (store.player_text("second") or "").replace(" ", ""), second.mentor)
check("...the first's record and saved row untouched, and their question still stands",
      not ws.player.mentor.get("walked_off") and not mentor.stage(ws.player) and store.player_text() == row1
      and (store.load_question() or {}).get("data", {}).get("actor") == first_id, ws.player.mentor)
row2 = store.player_text("second")
said, logged = play(ws, "I came looking for work")
check("...the first answers their own question: hers, the meeting goes on for them",
      hers(logged) and (store.load_question() or {}).get("data", {}).get("stage") == "proof", store.load_question())
check("...and the second's saved row is as their walk-off left it", store.player_text("second") == row2)
check("...she is a stranger to the second by their own record, and to the first as yet (no name given)",
      ws.mentor_label("second") == M["unnamed"] and ws.mentor_label(first_id) == M["unnamed"])
ws.player.mentor["introduced"] = True
check("...and Maren to the first once they know her, the second still a stranger",
      ws.mentor_label(first_id) == mentor.NAME and ws.mentor_label("second") == M["unnamed"])
del ws.player_of
g.close()

# ---- round three: the walk-off is what happened on the line, proved through the real turn
REVIEW_ANSWERS = {   # the second review's lines that walked off in round two: each her answer now, her question standing
    "first": ["I leave the fighting to others", "I'm a tinker. I leave the fighting to others.", "I leave that to the priests",
              "I leave nothing behind", "I go out to the farms and mend fences", "I walk away from fights", "I walked past you at the gate earlier",
              "I go to the temple to pray", "I go to the inn for a drink", "I step out of the way", "I set out from Willowmead"],
    "proof": ["Found it. I go off to sea for months at a time.", "I passed by you on the road", "Trading. I head to the market most days.",
              "My father's. I go to the market to sell his pots.", "I walked past you at the gate earlier"],
}
for stage, lines in REVIEW_ANSWERS.items():
    for line in lines:
        g, ws = game(f"lets_go_846_r3_answer_{stage}_{abs(hash(line)) % 10 ** 8}")
        store = g.store
        to_stage(ws, store, stage)
        said, logged = play(ws, line)
        q = store.load_question() or {}
        check(f"at her {stage}, {line!r} is her answer through the turn: no walk-off, her meeting goes on, the player stays",
              hers(logged) and not ws.player.mentor.get("walked_off") and mentor.stage(ws.player) != "done" and ws.player.location == "parth"
              and q.get("kind") == "mentor", ([(r.get("handled_by"), r.get("let_go"), r.get("kept")) for r in logged], ws.player.mentor.get("walked_off")))
        g.close()


def walk_case(name, line, plan, stage="first", crash=False):
    g, ws = game(f"lets_go_846_r3_{name}")
    store = g.store
    to_stage(ws, store, stage)
    asked_at = ws.player.location
    ws.interpret = lambda text, hint="": [A(**x) for x in plan]
    if crash:
        real = type(ws).on_move
        def moved_then_broke(intent, text):
            real(ws, intent, text)
            raise RuntimeError("the step breaks after the move")
        ws.on_move = moved_then_broke
    said, logged = play(ws, line)
    return g, ws, store, said, logged, asked_at


for name, line, plan in (("refused", "I walk to the market", [dict(kind="move", destination="no_such_place", summary="walk")]),
                         ("look_then_fail", "I walk to the market", [dict(kind="look", summary="look"),
                                                                     dict(kind="move", destination="no_such_place", summary="walk")])):
    g, ws, store, said, logged, at = walk_case(name, line, plan)
    q = store.load_question() or {}
    check(f"a going let through whose move did not happen ({name}): no walk-off, nothing of hers said or saved, her question stands",
          not ws.player.mentor.get("walked_off") and not mentor.stage(ws.player) and ws.player.location == at
          and not [t for _, _, t in said if t in LET_BY] and q.get("kind") == "mentor" and q["data"].get("stage") == "first",
          (ws.player.mentor, ws.player.location, q, said[-3:]))
    check("...the row says kept, not let go, and her question is asked again after the line", any(r.get("kept") == "mentor" for r in logged)
          and not any(r.get("let_go") for r in logged) and her_lines(said)[-1:] == [M["approach"]["ask_first"]],
          ([(r.get("handled_by"), r.get("let_go"), r.get("kept")) for r in logged], her_lines(said)))
    g.close()
g, ws, store, said, logged, at = walk_case("rolled", "I walk to the market", [dict(kind="move", destination=SQUARE, summary="walk")], crash=True)
q = store.load_question() or {}
check("a going whose step's operation rolls back after the move: the move undone, no walk-off, nothing of hers, her question standing",
      ws.player.location == at and not ws.player.mentor.get("walked_off") and not mentor.stage(ws.player) and q.get("kind") == "mentor"
      and not [t for _, _, t in said if t in LET_BY], (ws.player.location, ws.player.mentor, q))
g.close()
for name, line, dest in (("enter", "enter the market", SQUARE), ("run", "run to the temple", "parth_temple"),
                         ("walk_on", "I walk past her toward the market", SQUARE)):
    g, ws, store, said, logged, at = walk_case(name, line, [dict(kind="move", destination=dest, summary="go")])
    check(f"{line!r} at her first: the player left, so she lets them by, by what happened, not by the verb", ws.player.location == dest
          and ws.player.mentor.get("walked_off") == "first" and mentor.stage(ws.player) == "done" and any(t in LET_BY for _, _, t in said)
          and any(r.get("let_go") == "mentor" for r in logged), (ws.player.location, ws.player.mentor, said[-3:]))
    check("...she does not ask in the new place, and her line is told before the arrival",
          store.load_question() is None and not her_lines(said) and [i for i, (_, _, t) in enumerate(said) if t in LET_BY][0] == 0
          if any(t in LET_BY for _, _, t in said) else False, said[:3])
    g.close()
g, ws, store, said, logged, at = walk_case("north", "go north", [dict(kind="look", summary="look")])
check("'go north' at her first, taken by the roads' own intercept: the player left by the road, so she lets them by in that operation",
      ws.player.location != at and ws.player.mentor.get("walked_off") == "first" and any(t in LET_BY for _, _, t in said)
      and (store.load_question() or {}).get("kind") != "mentor", (ws.player.location, ws.player.mentor, said[:3], store.load_question()))
g.close()
g, ws, store, said, logged, at = walk_case("no_smithy", "I head to the smithy", [dict(kind="move", destination=SQUARE, summary="go")])
check("'I head to the smithy' in a town with no smithy is her answer: nothing let through, no walk-off", hers(logged)
      and not ws.player.mentor.get("walked_off") and ws.player.location == at, [(r.get("handled_by"), r.get("kept")) for r in logged])
g.close()
READER_CALLS = []
for line in ("I walk past her", "I shoulder past her", "I step around her", "I brush past her", "I keep walking", "I walk away",
             "I turn and leave", "I leave."):
    for stage in FIRST_TWO:
        g, ws = game(f"lets_go_846_r3_alone_{stage}_{abs(hash(line)) % 10 ** 8}")
        store = g.store
        to_stage(ws, store, stage)
        READER_CALLS.clear()
        ws.interpret = lambda text, hint="": (READER_CALLS.append(text), [A(kind="move", destination=SQUARE, summary="go")])[1]
        said, logged = play(ws, line)
        check(f"at her {stage}, {line!r}: a leaving with nowhere to go, the line spent on it: she lets them by, nothing else runs",
              ws.player.mentor.get("walked_off") == stage and ws.player.location == "parth" and not READER_CALLS
              and [t for k, _, t in said if t in LET_BY and k == "narrate"] and not her_lines(said)
              and all(r.get("handled_by") == "answer:mentor" and r.get("let_go") == "mentor" for r in logged),
              (ws.player.mentor, READER_CALLS, said, [(r.get("handled_by"), r.get("let_go")) for r in logged]))
        g.close()

# ---- round three, doc 45 rule 8: one character's move or leaving is not the other's walk-off
for line, plan in (("I walk to the market", [dict(kind="move", destination=SQUARE, summary="walk")]), ("I walk past her", [])):
    g, ws = game(f"lets_go_846_r3_second_{abs(hash(line)) % 10 ** 8}")
    store = g.store
    second = simlib.stood_beside(ws, "second", mentor={"stage": "", "since": 0})
    store.save_player(second, "second")
    ws.player.mentor["never"] = True
    store.save_player(ws.player)
    store.save_question({"kind": "mentor", "question": "What brings you to Parth?", "speaker": M["unnamed"], "turn": store.meta.turn,
                         "data": {"stage": "first", "actor": "second"}})
    row2 = store.player_text("second")
    ws.interpret = lambda text, hint="", plan=plan: [A(**x) for x in plan] or [A(kind="look", summary="look")]
    said, logged = play(ws, line)
    q = store.load_question() or {}
    check(f"rule 8: the first's {line!r} at the second's question is no walk-off of either: the second's question and saved row stand",
          q.get("data", {}).get("actor") == "second" and store.player_text("second") == row2 and not second.mentor.get("walked_off")
          and not ws.player.mentor.get("walked_off") and not [t for _, _, t in said if t in LET_BY], (q, second.mentor, said[-3:]))
    del ws.player_of
    g.close()

# ---- R8: the square read from building_words ("go to the market") anchors only where the town has one
g, ws = game("lets_go_846_r3_willowmead")
ws.player.mentor["never"] = True
ws.enter("willowmead")
check("in a town with no square, 'the market' names no place here: 'go to the market' is no command and lets nothing go",
      not ws.line_here("place", "to the market") and not questions.bare_command("go to the market", ws.line_here))
plan = [A(kind="move", destination=SQUARE, summary="go to the market")]
ws.local_building("go to the market", plan)
check("...and the reader's repair (local_building) leaves a move to Parth's square as it was: Parth's is the world's one square",
      plan[0].destination == SQUARE, plan[0].destination)
g.close()

# ---- bar D: forty-five answers and approaches neither the review nor round two wrote: none let through, none taken as a leaving
OWN = ["I came up from the coast with a caravan", "I deliver letters between villages", "I walk the dogs for the baker",
       "I go fishing when it's warm", "I head home each winter", "I run a stall in Kessa", "I trade salt for furs", "I cut timber up north",
       "I herd goats", "I leave my worries at the gate", "I left home a month ago", "I walked all night", "I came for the festival",
       "I drive cattle to market", "I travel light", "I wander the coast road selling charms", "I go wherever the road takes me",
       "I head south in winter", "I'm on my way home", "I'm off to see my sister", "I step up to her and bow", "I walk up and offer my hand",
       "I approach her slowly", "I go over to her table", "I head toward her", "I follow the river trade", "I keep bees",
       "I keep the books for a merchant", "I keep to myself", "I keep watch at night for a farmer", "I carry messages for the temple",
       "I move with the herds", "I walk the walls at night", "I climb towers for a living", "I sail on the river barges",
       "I sing in taverns", "I run errands", "I fetch water for the inn", "I mind horses at the stable", "I walk her way", "I come and go",
       "I go back and forth between towns", "Off to the market later", "Heading home soon", "Passing through on my way north"]
g, ws = game("lets_go_846_r3_own")
taken = [(st, line) for line in OWN for st in FIRST_TWO
         if questions.letting({"kind": "mentor", "data": {"stage": st, "actor": ws.acting}}, line, ws.acting, ws.claims_mentor, ws.line_here)
         or questions.leaves_alone(line)]
check(f"bar D: {len(OWN)} more answers and approaches at her first two: none let through to the turn, none a leaving", not taken, taken)
g.close()

# ---- round four: at her first two a going is let through only when it ends at its way; every clause checked (review three, a)
PLACES = {"temple": "parth_temple", "inn": "tilted_plough", "market": SQUARE, "square": SQUARE, "watch tower": "watch_tower"}


def eager(text, hint=""):
    """A reader that turns any place word into a move there (the review's own), else a look."""
    low = text.lower()
    dest = next((v for k, v in PLACES.items() if k in low), None)
    return [A(kind="move", destination=dest, summary="go")] if dest else [A(kind="look", summary="look")]


def eager_case(name, line, stage="first"):
    g, ws = game(f"lets_go_846_r4_{name}")
    store = g.store
    to_stage(ws, store, stage)
    ws.interpret = eager
    said, logged = play(ws, line)
    return g, ws, store, said, logged


R4_ANSWERS = ["I head south in spring", "I head north for the harvest", "I go north to see family", "I go to the temple, I'm a priest",
              "Head to the inn, that's what I do", "I go to the market and sell furs", "I go to the square and sell",
              "I head for the watch tower, I'm a guard there.", "I'm walking to the temple now", "I leave it to you.", "I walk.",
              "I keep to myself.", "I pass.", "I get by.", "I am leaving tomorrow.", "From the north road.", "I came in by the east gate.",
              "I was on my way to the inn.", "The guild hall, to sign on.", "Heading to the market, why?", "Go on.", "Go away.", "Walk away."]
for i, line in enumerate(R4_ANSWERS):
    g, ws, store, said, logged = eager_case(f"ans{i}", line)
    check(f"review three: {line!r} at her first, read by an eager reader and the roads, is her answer: no walk-off, the player stays",
          hers(logged) and not ws.player.mentor.get("walked_off") and ws.player.location == "parth",
          ([(r.get("handled_by"), r.get("let_go"), r.get("kept")) for r in logged], ws.player.location, ws.player.mentor.get("walked_off")))
    g.close()
R4_GO = [("I leave.", "parth"), ("I walk on.", "parth"), ("I keep walking.", "parth"), ("I step past her.", "parth"), ("I storm off.", "parth"),
         ("I go on.", "parth"), ("I keep moving.", "parth"),                                     # KNOWN: R2's own form, a leaving told now
         ("I go to the inn.", "tilted_plough"), ("I walk to the temple.", "parth_temple")]       # KNOWN: a going told now, the row's own
for i, (line, where) in enumerate(R4_GO):
    g, ws, store, said, logged = eager_case(f"go{i}", line)
    check(f"review three: {line!r} at her first walks off ({'the player left' if where != 'parth' else 'said so of her'}; "
          f"{'KNOWN, the row' if i >= 5 else 'R2'})", ws.player.mentor.get("walked_off") == "first" and ws.player.location == where,
          (ws.player.location, ws.player.mentor.get("walked_off")))
    g.close()
g, ws, store, said, logged = eager_case("north_road", "I walk the north road")
check("KNOWN: 'I walk the north road' is a going told now by a road out; it walks off when the road is walked (the row's own meaning)",
      bool(ws.player.mentor.get("walked_off")) == (ws.player.location != "parth"), (ws.player.location, ws.player.mentor.get("walked_off")))
g.close()

# ---- t1#5 and t2#5, the row's founding lines, through the real turn
g, ws, store, said, logged = eager_case("t1_5", "never mind, I walk over to the market to see what's for sale", stage="know")
check("t1#5 at know: a going told now with its purpose lets her go; she says where to go and waits, the walk runs",
      mentor.stage(ws.player) == "invite" and ws.player.location == SQUARE and any(r.get("let_go") == "mentor" for r in logged),
      (mentor.stage(ws.player), ws.player.location, [(r.get("handled_by"), r.get("let_go")) for r in logged]))
g.close()
g, ws, store, said, logged = eager_case("t2_5", "I put a hand on my sword hilt and shoulder past her toward the middle of town.", stage="proof")
check("t2#5 at proof: said of her, with a way after it: she lets them by on the words, and the line goes on to the turn",
      ws.player.mentor.get("walked_off") == "proof" and mentor.stage(ws.player) == "done" and any(t in LET_BY for _, _, t in said)
      and any(r.get("handled_by") == "interpret" and r.get("let_go") == "mentor" for r in logged) and store.load_question() is None,
      (ws.player.mentor.get("walked_off"), [(r.get("handled_by"), r.get("let_go")) for r in logged]))
g.close()

# ---- item 4: the walk prepare_talk makes to someone elsewhere in town is settled in its own operation
from npc.models import NPC
g, ws = game("lets_go_846_r4_prepare")
store = g.store
to_stage(ws, store, "first")
priest = NPC(id="r4_priest", name="Brother Aldo", people="human", role="priest", location="parth_temple", traits=[])
store.save_npc(priest)
ws.interpret = lambda text, hint="": [A(kind="talk", target="r4_priest", speech="Hello", summary="talk to the priest")]
ws.audit_plan = lambda text, plan, raw=None: plan
def talk_breaks(intent, text):
    raise RuntimeError("the talk's own operation fails")
ws.on_talk = talk_breaks
said, logged = play(ws, "go to the temple")
q = store.load_question() or {}
check("item 4: a talk whose walk to the priest stands and whose own operation fails: the walk-off stands with the walk, settled in it",
      ws.player.location == "parth_temple" and ws.player.mentor.get("walked_off") == "first" and q.get("kind") != "mentor",
      (ws.player.location, ws.player.mentor.get("walked_off"), q))
g.close()

# ---- item 5: going.past_tense keeps pace with the verbs it governs
p_ = broken(lambda d: d["going"]["past_tense"].pop("ride", None))
check("the startup check refuses going.past_tense without a governed verb's past (GO_WORDS' 'ride')", "ride" in p_, p_)
p_ = broken(lambda d: d["going"]["verbs"].append("slink"))
check("...and a verb added to going.verbs without its past", "slink" in p_, p_)

# ---- round five: the way compared whole, and a gesture clause only a lone gesture (review four)
READ = []


def spying(text, hint=""):
    READ.append(text)
    return eager(text, hint)


def r5_case(name, line, stage):
    g, ws = game(f"lets_go_846_r5_{name}")
    store = g.store
    to_stage(ws, store, stage)
    ws.interpret = spying
    READ.clear()
    said, logged = play(ws, line)
    return g, ws, store, said, logged


R5_ANSWERS = [("first", "I head to the inn most nights"), ("first", "I go to the temple most mornings"), ("first", "I walk to the market twice a week"),
              ("first", "I wave and walk to the temple daily"), ("first", "I shrug and head to the inn most nights"), ("first", "I ride south come winter"),
              ("proof", "I go to the inn most nights"), ("proof", "I bow and walk to the temple daily"), ("first", "I go north a lot"),
              ("first", "I walk to the inn and a bed"), ("first", "I go to the temple and bow to the gods every morning"),
              ("first", "I go to the inn and smile at the girls most nights"), ("first", "I walk to the market and wave at the traders each day"),
              ("first", "I walk to the square and grin at whoever pays"), ("first", "Go to the temple and bow to the gods every morning"),
              ("first", "go north a lot"),
              # fresh lines, neither review's
              ("first", "I head to the temple at dawn"), ("first", "I go to the inn of an evening"), ("first", "I walk to the market Sundays"),
              ("first", "I head north once a year"), ("first", "I go to the square to busk"), ("first", "I walk south when the snow comes"),
              ("first", "I go to the inn now and then"), ("first", "I head for the temple on feast days"), ("first", "I go to the market weekly"),
              ("first", "I walk to the inn with my brother"), ("first", "I head south with the herds"), ("first", "I go to the temple and sing"),
              ("first", "I nod and go to the inn for supper"), ("first", "I smile and head to the market to haggle"),
              ("first", "I go to the watch tower nightly"), ("first", "I go north each year about now"), ("proof", "I walk to the temple every day"),
              ("proof", "I head to the market at first light"), ("proof", "I nod to the guards and walk to the temple"),
              ("proof", "I go to the inn, the Tilted Plough, most nights"), ("first", "go to the market at noon"),
              ("first", "head south for the winter")]
for i, (stage, line) in enumerate(R5_ANSWERS):
    g, ws, store, said, logged = r5_case(f"ans{i}", line, stage)
    check(f"round five: {line!r} at her {stage} is her answer: no walk-off, no reader, no road, the player stays", hers(logged)
          and not ws.player.mentor.get("walked_off") and ws.player.location == "parth" and not READ,
          ([(r.get("handled_by"), r.get("let_go"), r.get("kept")) for r in logged], ws.player.location, READ))
    g.close()
R5_GO = [("I bow and go north", "first", None), ("I nod. I go to the temple.", "first", "parth_temple"), ("I go to the inn.", "first", "tilted_plough"),
         ("I walk to the temple.", "first", "parth_temple"), ("I go on.", "first", "parth"), ("I keep moving.", "first", "parth"),
         ("I nod and walk on toward the market and the notice board.", "proof", SQUARE),
         ("I put a hand on my sword hilt and shoulder past her toward the middle of town.", "proof", None),
         ("I leave.", "first", "parth"), ("I walk on.", "first", "parth"), ("I keep walking.", "first", "parth"), ("I step past her.", "first", "parth"),
         ("I storm off.", "first", "parth")]
for i, (line, stage, where) in enumerate(R5_GO):
    g, ws, store, said, logged = r5_case(f"go{i}", line, stage)
    check(f"round five: {line!r} at her {stage} still walks off (the row's own)", ws.player.mentor.get("walked_off") == stage
          and (where is None or ws.player.location == where), (ws.player.location, ws.player.mentor.get("walked_off")))
    g.close()

# ---- round six: only a leaving with a way (a word of going, then one of going.away) may name a second thing after its place
R6_ANSWERS = [("first", "I go to the inn and the tavern nightly"), ("first", "I walk to the market and the stalls daily"),
              ("first", "I go to the inn and the same bed"), ("first", "I walk to the temple and the gods listen"),
              ("first", "I head to the market and the day begins"), ("first", "I head to the temple and the shrine"),
              ("first", "I go to the market and the temple"), ("proof", "I go to the market and the docks"),
              ("first", "I walk to the market and the notice board"), ("first", "I nod and walk to the market and the stalls"),
              ("first", "I walk on to the market most days"), ("first", "I head off to the inn most nights and the same bed"),
              ("first", "I walk on to the inn and a bed"), ("first", "I go to the inn and the work finds me"),
              ("first", "I go to the inn and the rest follows"), ("proof", "I walk to the temple and the priests feed me"),
              ("first", "I walk to the market every day and the notice board"), ("first", "I go to the inn, mostly"),
              ("first", "I go to the inn and drink"), ("first", "I walk to the temple and pray"),
              # fresh
              ("first", "I walk on to the temple to pray"), ("first", "I go to the temple and the steps every morning"),
              ("first", "I head to the inn and the fire"), ("first", "I walk to the square and the crowd"),
              ("first", "I go up to the market and the stalls"), ("first", "I walk back to the inn and the stables"),
              ("first", "I head on to the inn and a room")]
for i, (stage, line) in enumerate(R6_ANSWERS):
    g, ws, store, said, logged = r5_case(f"r6a{i}", line, stage)
    check(f"round six: {line!r} at her {stage} is her answer: no walk-off, no reader, no road, the player stays", hers(logged)
          and not ws.player.mentor.get("walked_off") and ws.player.location == "parth" and not READ,
          ([(r.get("handled_by"), r.get("let_go"), r.get("kept")) for r in logged], ws.player.location, READ))
    g.close()
R6_GO = [("first", "I walk on toward the temple and the well", "parth_temple"), ("first", "I move on to the inn and the stables", "tilted_plough"),
         ("first", "I head off to the market and the stalls", SQUARE), ("first", "I nod and walk on to the market", SQUARE),
         ("proof", "I nod and walk on toward the market and the notice board.", SQUARE), ("first", "I walk on to the market", SQUARE),
         ("first", "I head for the inn", "tilted_plough"), ("first", "I go into the temple", "parth_temple"),
         # fresh
         ("first", "I head off toward the temple and the well", "parth_temple"), ("first", "I walk on to the square and the stalls", SQUARE),
         ("first", "I move on toward the inn and the yard", "tilted_plough"), ("first", "I wander off to the temple and the shrine", "parth_temple"),
         ("first", "I storm off toward the inn and the bar", "tilted_plough"), ("first", "I walk away to the market and the fountain", SQUARE),
         # KNOWN, a leak the two-word second thing allows: a time after it ("and the stalls daily")
         ("first", "I head out to the market and the stalls daily", SQUARE)]
for i, (stage, line, where) in enumerate(R6_GO):
    g, ws, store, said, logged = r5_case(f"r6g{i}", line, stage)
    check(f"round six: {line!r} at her {stage} walks off: the player left{' (KNOWN: a leak)' if 'daily' in line else ''}",
          ws.player.mentor.get("walked_off") == stage and ws.player.location == where, (ws.player.location, ws.player.mentor.get("walked_off")))
    g.close()

check("nothing of it stays in the process", simlib.residue() == {}, simlib.residue())
print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
