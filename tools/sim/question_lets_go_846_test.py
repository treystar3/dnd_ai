"""(f846) What lets a question go is said in data, read by the one function of the turn's question rule (engine/questions.py letting)
(doc 42 step 1h, doc 46 row H4). Found in six blind plays at Maren's questions, which are gone with f860 (her six questions, her rows and
the walk-off at her first two): a deed typed at a question was kept as its answer ("check my pack", "go to the market", "I walk past
her"). The approved row (doc 46 H4, from the owner's "bare commands should go through"): a bare command, and any deed of the player's own,
where the row says so. A bare command is one only where what follows its word is anchored here (a way out, a place, someone or something
present, something carried, the character's own), read by the scene's own resolution (line_here).
Held here:
- the rows in data and the startup check: it refuses a row naming a thing the rule does not know, a row naming nothing, no command
  words, no words for going past the asker, and going.past_tense without a verb of going's past;
- the hire's test reads the same command words through the same opening test (questions.command);
- a sample of the lines her questions were read by, at the sale's question (f860: the only play left of own_deed_in, the past and the
  asker): a bare command and a deed let it go; a past ("I ran past her") and a going toward or with the asker keep it; a habit and an
  answer keep it;
- the sale's question is let go by a bare command and takes its answer;
- in a town with no square, "the market" names no place, so "go to the market" is no command;
- doc 45 rule 8 (simlib.stood_beside): a question says whose it is; a line typed by the first at the second's sale question is the
  first's own and leaves the second's saved row as it was; the second's command, by id, lets their own question go, the first's not.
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
from engine import questions
from llm.contracts import ActionIntent as A

bad = []
def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok: bad.append(n)


Q = questions.Q
SQUARE, HALL = "trading_square", "guild_house"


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
        simlib.notes_seen(ws)                        # (f854) the page this test pins is the question's: the game's first-time notes are told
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


# ---- the rows, in data, and the startup check
deed = Q.get("deed") or {}
THINGS = getattr(questions, "LETS_GO", ())
check("the rule knows two things a row may name: a bare command, a deed of the player's own",
      set(THINGS) == {"command", "deed"}, THINGS)
check("the sale's question and the wait's two are let go by a bare command too",
      all(set(deed.get(k) or ()) == {"command", "deed"} for k in ("sale_buyer", "wait_hours", "wait_long")),
      {k: deed.get(k) for k in ("sale_buyer", "wait_hours", "wait_long")})
check("the data is clean at startup", questions.problems() == [], questions.problems())
def broken(edit):
    d = copy.deepcopy(Q)
    edit(d)
    return " | ".join(questions.problems(d))
p = broken(lambda d: d["deed"].__setitem__("sale_buyer", ["command", "flight"]))
check("a row naming a thing the rule does not know is a startup problem naming it", "flight" in p, p)
p = broken(lambda d: d["deed"].__setitem__("sale_buyer", []))
check("...and a row that names nothing", "sale_buyer" in p, p)
p = broken(lambda d: d.__setitem__("command_words", []))
check("...and no command words", "command_words" in p, p)
p = broken(lambda d: d["going"].pop("past", None))
check("...and no words for going past the asker", "going.past" in p, p)
p_ = broken(lambda d: d["going"]["past_tense"].pop("ride", None))
check("...and going.past_tense without a governed verb's past (GO_WORDS' 'ride')", "ride" in p_, p_)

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

# ---- (f860) a sample of the battery her questions were read by, at the sale's question: what lets it go, and what keeps it
SAMPLE = [("check my pack", "command"), ("inspect my sword", "command"), ("look around", "command"),
          ("I walk to the market", "deed"), ("I head out the north gate", "deed"),
          ("I shoulder past her", "deed"), ("I step around her", "deed"), ("I brush past her toward the market", "deed"),   # past the asker
          ("I ran past her", ""), ("I strode past her", ""),                                     # a past: going.past_tense, never a deed now
          ("I walk over to her", ""), ("I walk with her", ""), ("I go with you", ""), ("I walk toward her, hand raised", ""),  # to the asker
          ("Check. Got it.", ""), ("Sell swords, mostly", ""),                                   # an answer, a habit
          ("wait, what?", ""), ("go ahead", ""), ("take me to the hall", ""), ("show me the board", ""),  # asks, assent, "me" after it
          ("buy a ration", ""), ("sit down", ""), ("sleep", "")]                                  # KNOWN, below
UNANCHORED = "a command or going nothing here anchors (missed: one more line)"
KNOWN = {line: UNANCHORED for line in ("buy a ration", "sit down", "sleep")}
g, ws = game("lets_go_846_sample")
asked = {"kind": "sale_buyer", "data": {"actor": ws.acting, "buyers": []}}
wrong = [(line, exp, got) for line, exp in SAMPLE
         for got in [questions.letting(asked, line, ws.acting, ws.claims_sale_buyer, ws.line_here)] if got != exp]
check(f"the sample: {len(SAMPLE)} lines at the sale's question, each let go by its command or deed, or kept, as a person reads it, "
      f"but the known kinds ({len(KNOWN)}, {UNANCHORED})", not wrong, wrong)
OPENER = "never mind, I walk over to the market"
check("an opener before a deed is the rule's deed, and at the sale its own claim takes it first: \"never mind\" is a no, its answer",
      questions.letting(asked, OPENER, ws.acting, None, ws.line_here) == "deed" and ws.claims_sale_buyer(asked, OPENER)
      and questions.letting(asked, OPENER, ws.acting, ws.claims_sale_buyer, ws.line_here) == "")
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
    ws.on_sell(simlib.plain_reading(ws, A(kind="sell", item="raw", count=1, target="")), "I sell it")    # (f878) a plain reading
    check("(two buyers: the who-question stands)", (store.load_question() or {}).get("kind") == "sale_buyer", store.load_question())
    said, logged = play(ws, line)
    if sells:
        check("at the sale's question, its answer ('sell it to the hunter') is still its own: sold", len(ws.pack) == 0
              and not any(r.get("let_go") for r in logged), (len(ws.pack), [(r.get("handled_by"), r.get("let_go")) for r in logged]))
    else:
        check("at the sale's question, a bare command lets it go: nothing sold, the walk done", len(ws.pack) == 1 and ws.player.location == SQUARE
              and any(r.get("let_go") == "sale_buyer" for r in logged), (len(ws.pack), ws.player.location))
    g.close()

# ---- doc 45 rule 8 (simlib.stood_beside): two characters, each record and each saved row their own (f860: the sale's question)
g, ws = game("lets_go_846_second")
store = g.store
first_id = ws.acting
second = simlib.stood_beside(ws, "second")
store.save_player(second, "second")
check("(a second character beside the first, saved under their own id)", ws.player_of("second") is second and store.player_text("second"))
sale_q = lambda who: {"kind": "sale_buyer", "question": "Who do you sell it to?", "speaker": "", "turn": store.meta.turn,
                      "data": {"actor": who, "uid": "u846", "count": 1, "buyers": [], "text": "I sell it"}}
ws.player.mentor["never"] = True
store.save_player(ws.player)
store.save_question(sale_q("second"))
row2 = store.player_text("second")
said, logged = play(ws, "I brush past her toward the market")
check("a line typed by the first at the second's sale question is the first's own: the walk to the market ran, the second's saved row as it was",
      ws.player.location == SQUARE and store.player_text("second") == row2, (ws.player.location, [(r.get("handled_by"), r.get("let_go")) for r in logged]))
check("...the second's command, handed by id, lets their own question go, and the first's id does not",
      questions.letting(sale_q("second"), "check my pack", "second", ws.claims_sale_buyer, ws.line_here) == "command"
      and questions.letting(sale_q("second"), "check my pack", first_id, ws.claims_sale_buyer, ws.line_here) == "")
check("...and the first's own question is let go by the first's command, not by the second's id",
      questions.letting(sale_q(first_id), "check my pack", first_id, ws.claims_sale_buyer, ws.line_here) == "command"
      and questions.letting(sale_q(first_id), "check my pack", "second", ws.claims_sale_buyer, ws.line_here) == "")
store.clear_question()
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

check("nothing of it stays in the process", simlib.residue() == {}, simlib.residue())
print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
