"""(f833) A deed of the player's own typed at an open question lets the question go, by one rule in the turn, and each question says in
data what such a line means (data/rules/questions.yaml deed). Found at doc 42's Phase 1 gate: Maren's lecture and her wait (deleted with
her questions, f860), and the stranger's question in the quest Orenna, took every line typed there as their answer, so "I walk to the
market" got an answer and the walk never happened. The test of a deed of its own (f713: a line that opens on the player doing something
and points back at nothing asked) was copied into two places, the sale's who-question and the clarify question. A kind's own claim on a
line comes before the rule (claims_<kind>).
Held here:
- one test (engine/questions.py own_deed), called by both former copies, and the forms it knows, as they are: a line opening on "I" or
  "we" doing something ("I walk", "we head", "I'll check") is a deed; a bare command ("walk to the market", "go north", "look around")
  is not one, nor a line that points back ("I go there"), a question, or what the player thinks or is;
- every on_answer_<kind> the scene defines has a row, every row a handler, and a copy of the data with a row taken out, a row with no
  handler, a word that is neither, or a claim for a kind that lets nothing go is a startup problem;
- at the sale's who-question, in a whole turn played as the game plays it, the deed is let go AND done in the same turn (the dropped
  line, once);
- the stranger's question in the quest Orenna keeps a deed as its answer: "I learned the name from an old priest" is how the name was
  come by, and nothing in the code tells such a line from a deed without the model;
- the turn log's row says which question was let go;
- at a kind whose row keeps a deed as its answer, the deed still reaches the handler: the fork ("I take the left fork" walks it;
  "I walk to the trading square" is asked again, as today);
- the clarify question lets a deed go and keeps an answer, as before (f713), and its let-go is in the row too;
- a question is the character's it was asked of where its data says so (the sale's actor): a second character's deed at the first's
  sale question is not let go by the rule but goes to the handler as before f833 (f822's own check: not the asker's, so it is let go
  with the dropped line and read as new), no kind's claim is reached for someone else's question, and the first character's own
  deed still lets it go by the rule.
Run: python tools/sim/question_deed_833_test.py"""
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
uc.put("dialogue", lambda b, s, t, a: SAID.append(("say", s, str(t))))
uc.put("npc_says", lambda s, t, g="": SAID.append(("say", s, str(t))))
uc.put("narrate", lambda t: SAID.append(("narrate", "", str(t))))
uc.put("note", lambda m, *a, **k: SAID.append(("note", "", str(m))))
uc.put("ledger", lambda *a, **k: None)
uc.put("status_block", lambda *a, **k: None)
uc.put("panel", lambda *a, **k: False)
LOGS = simlib.saves_path("question_deed_833_logs")
LOGS.mkdir(parents=True, exist_ok=True)
for key, fn in (("TURN_LOG_PATH", "turns.jsonl"), ("CRASH_LOG_PATH", "crash.log"), ("PULSE_LOG_PATH", "pulse.jsonl"),
                ("LOG_PATH", "llm_calls.jsonl"), ("SESSION_STATS_PATH", "sessions.jsonl"), ("REFUSALS_LOG_PATH", "refusals.jsonl")):
    setattr(config, key, str(LOGS / fn))
from engine import mentor, orenna, questions
from llm.contracts import ActionIntent as A
from scenes.world import WorldScene

bad = []
def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok: bad.append(n)


Q = questions.Q
M = mentor.M
DROPPED = set(Q["dropped"])
SQUARE = "trading_square"

# ---- one test of a deed of its own, and the forms it knows
own = getattr(questions, "own_deed", None)
check("one test of a deed of its own, in engine/questions.py", callable(own))
own = own or (lambda t: None)
for line in ("I walk to the market", "We head down to the gate.", "I'll check the stalls for rope", "I cast Twin Flare at the stall."):
    check(f"a line opening on the player's own doing is a deed of its own: {line!r}", own(line) is True, own(line))
for line in ("walk to the market", "go north", "look around", "I go there.", "I'll take the far one.", "Go on.", "What does rank F pay?",
             "I think so", "I'm fine", "the one at the gate"):
    check(f"...and this is not one, as the test stands (a bare command, a line pointing back, a question, a thought): {line!r}",
          own(line) is False, own(line))
SRC = {p: Path(p).read_text(encoding="utf-8") for p in ("scenes/world.py", "scenes/inventory_actions.py", "engine/questions.py")}
scenes_src = "".join(p.read_text(encoding="utf-8") for p in Path("scenes").glob("*.py"))
check("...and the scenes call it, holding no copy of their own (points_back is read in engine/questions.py alone)",
      "points_back(" not in scenes_src and "own_deed(" in SRC["scenes/world.py"], scenes_src.count("points_back("))

# ---- every handler a row, every row a handler; the startup check
handlers = {n[len("on_answer_"):] for n in dir(WorldScene) if n.startswith("on_answer_") and callable(getattr(WorldScene, n))}
deed = Q.get("deed") or {}
check("every on_answer_<kind> of the scene has a row in questions.yaml deed, and every row a handler", set(deed) == handlers,
      (sorted(handlers - set(deed)), sorted(set(deed) - handlers)))
check("(the kinds read today: fifteen)", len(handlers) >= 15, sorted(handlers))
check("the data is clean at startup", questions.problems() == [], questions.problems())
check("...and the startup check runs it", "_questions.problems()" in Path("engine/data_check.py").read_text(encoding="utf-8"))
def broken(edit):
    d = copy.deepcopy(Q)
    edit(d)
    return " | ".join(questions.problems(d))
p = broken(lambda d: d.setdefault("deed", {}).pop("fork", None))
check("a copy with the fork's row taken out is a startup problem naming it", "fork" in p, p)
p = broken(lambda d: d.setdefault("deed", {}).__setitem__("riddle", "answer"))
check("...and a row with no handler", "riddle" in p, p)
p = broken(lambda d: d.setdefault("deed", {}).__setitem__("discard", "maybe"))
check("...and a row that says neither answer nor let go", "discard" in p, p)
p = broken(lambda d: d.setdefault("deed", {}).__setitem__("sale_buyer", "answer"))
check("...and a claim (claims_sale_buyer) for a kind whose row now lets nothing go", "claims_sale_buyer" in p, p)
p = broken(lambda d: d.pop("deed", None))
check("...and no table at all: no kind has a default", "deed" in p, p)
# (f846) the rows list what lets a question go; a deed of the player's own lets these go
check("the kinds this feature lets go, and those that keep a deed as their answer",
      "deed" in (deed.get("sale_buyer") or ()) and deed.get("orenna_name") == "answer" and deed.get("fork") == "answer", deed)


# ---- the game as it plays a line
MOVE = lambda text, hint="": [A(kind="move", destination=SQUARE, summary="walk to the trading square")]


def game(name, **k):
    g = simlib.campaign(name, cls="warrior", seed=5, minutes=1800, turn=1, location="parth", char_seed=2, **k)
    ws = g.scene
    ws.enter("parth")
    ws.narrate = lambda e, t="": None
    ws.narrate_with = lambda *a, **k: None
    ws.show_exits = lambda *a, **k: None
    ws.interpret = MOVE
    return g, ws


def rows():
    p = Path(config.TURN_LOG_PATH)
    return [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()] if p.exists() else []


def play(ws, text):
    SAID.clear()
    n = len(rows())
    ws.play(text)
    return list(SAID), rows()[n:]


# ---- the sale's who-question
g, ws = game("question_deed_833_sale")
store = g.store
from engine import items, money
who = lambda role: next((n for n in ws.present if n.role == role), None)
hunter, other = who("hunter"), next((n for n in ws.present if n.role == "farmer"), None)
check("(Parth has a hunter and a farmer to make a second buyer)", hunter is not None and other is not None)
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
said, logged = play(ws, "We head over to the trading square.")
check("at the sale's who-question, a deed of its own is done in the same turn", ws.player.location == SQUARE, ws.player.location)
check("...nothing sold, the question let go, and the dropped line said once", len(ws.pack) == 1 and store.load_question() is None
      and sum(1 for _, _, t in said if t in DROPPED) == 1, said)
check("...and the row says so", any(r.get("let_go") == "sale_buyer" for r in logged), [(r.get("handled_by"), r.get("let_go")) for r in logged])
g.close()

# ---- (f833) a question that says whose it is: the rule serves its own character only (doc 45, rule 8: a second character)
g, ws = game("question_deed_833_second")
store = g.store
other = simlib.stood_beside(ws, "another")
check("(a second character stands behind the scene's player_of)", ws.player_of("another") is other and ws.acting != "another")
HANDLED, CLAIMED = [], []
real_sale = type(ws).on_answer_sale_buyer
ws.on_answer_sale_buyer = lambda asked, text: (HANDLED.append(text), real_sale(ws, asked, text))[1]
def sale_question(actor_id):
    store.save_question({"kind": "sale_buyer", "question": "Who do you sell it to?", "speaker": "", "turn": store.meta.turn,
                         "data": {"actor": actor_id, "uid": "u833", "count": 1, "buyers": [], "text": "I sell it"}})
deed = "I walk to the trading square."
sale_question("another")
shown_at = len(SAID)
taken = ws.take_line(deed)
check("a deed of the acting character's own at the second character's sale question is not let go by the rule: the handler has it, "
      "as before f833", HANDLED == [deed], HANDLED)
check("...and the handler gives it what it gave before f833: not the asker's, so the question is let go with the dropped line and the "
      "line read as new", taken is False and store.load_question() is None and sum(1 for _, _, t in SAID[shown_at:] if t in DROPPED) == 1,
      (taken, store.load_question(), SAID[shown_at:]))
HANDLED.clear()
sale_question(ws.acting)
taken = ws.take_line(deed)
check("the asker's own deed at their sale question is still let go by the rule, never reaching the handler", HANDLED == [] and taken is False
      and store.load_question() is None, (HANDLED, taken))
ws.claims_sale_buyer = lambda asked, text: (CLAIMED.append(text), False)[1]      # (f860) the sale's claim, her question's gone
check("no kind's claim is asked for someone else's question (the sale's, carrying another's actor)",
      questions.lets_go({"kind": "sale_buyer", "data": {"actor": "another"}}, deed, ws.acting, ws.claims_sale_buyer) is False
      and not CLAIMED, CLAIMED)
sale_question("another")
ws.take_line(deed)
check("...and in the turn, someone else's question reaches no claim", not CLAIMED, CLAIMED)
del ws.claims_sale_buyer
check("...while a question that says no one's is the rule's as before", questions.lets_go({"kind": "sale_buyer", "data": {}}, deed, ws.acting))
# (f833) rule 8's own form: lets_go run for the second character, its id handed in (the id stood_beside made real)
theirs = {"kind": "sale_buyer", "data": {"actor": "another"}}
mine = {"kind": "sale_buyer", "data": {"actor": ws.acting}}
check("run for the second character, the same deed lets the second's own sale question go, and not when the scene's own id is handed in",
      questions.lets_go(theirs, deed, "another") is True and questions.lets_go(theirs, deed, ws.acting) is False)
check("...the scene's own character's sale question is not let go for the second character's id",
      questions.lets_go(mine, deed, "another") is False and questions.lets_go(mine, deed, ws.acting) is True)
check("...and a question naming no one is let go for either; lets_go reads no character's record and writes none, so there is "
      "nothing of either character's to compare after: the id handed in is all it reads",
      all(questions.lets_go({"kind": "sale_buyer", "data": {}}, deed, who) for who in ("another", ws.acting)))
store.clear_question()
del ws.player_of
g.close()

# ---- the stranger's question in the quest Orenna: a deed is its answer (how the name was come by is often told as one)
g, ws = game("question_deed_833_orenna")
store = g.store
ws.player.character.level = 50
ws.orenna_named("Have you ever heard the name Orenna?")
store.meta.minutes = ws.player.orenna["due"] + 1
store.save_meta()
ws.orenna_contact()
check("(the stranger asks how the name was come by)", (store.load_question() or {}).get("kind") == "orenna_name", store.load_question())
answer = "I learned the name from an old priest"
check("(the answer is a deed of its own to the test)", questions.own_deed(answer) is True)
said, logged = play(ws, answer)
check("at the stranger's question, an answer told as a deed is the stranger's: the ruin is asked next, the player stays put",
      (store.load_question() or {}).get("kind") == "orenna_ruin" and ws.player.location == "parth"
      and any(r.get("handled_by") == "answer:orenna_name" and not r.get("let_go") for r in logged),
      (store.load_question(), ws.player.location, [(r.get("handled_by"), r.get("let_go")) for r in logged]))
store.clear_question()
g.close()

# ---- a kind whose deed is its answer: the fork
g, ws = game("question_deed_833_fork")
store = g.store
from engine import exits
gp = next(x for x in exits.groups(ws.world, "parth") if x["dir"] == "north")
left = next(m for m in gp["members"] if m["side"] == "left fork")
fork = {"top": "parth", "dir": "north", "text": "I head north", "events": 0, "tries": 0}
ws.ask_next("fork", "Which way?", **fork)
ws.halted = False
taken = ws.take_line("I take the left fork.")
check("at the fork, a deed that is the answer reaches its handler and walks that road", taken is True and store.load_question() is None
      and ws.player.location != "parth", (taken, ws.player.location, store.load_question()))
ws.enter("parth")
ws.ask_next("fork", "Which way?", **fork)
ws.halted = False
taken = ws.take_line("I walk to the trading square.")
check("...and a deed of another kind is still the fork's, asked again as today", taken is True
      and (store.load_question() or {}).get("kind") == "fork" and store.load_question()["data"].get("tries") == 1, (taken, store.load_question()))
store.clear_question()
g.close()

# ---- the clarify question, as before (f713)
g, ws = game("question_deed_833_clarify")
seen = []
ws.interpret = lambda text, hint="": (seen.append((text, hint)), [A(kind="look", summary="look around")])[1]
ws.audit_plan = lambda text, plan, raw=None: plan
ws.repair = lambda text, plan: plan
def clar(line):
    seen.clear()
    ws.pending_clarify = {"text": "I ask the watchman on the corner why grain's so short.", "question": "Which watchman do you mean?"}
    ws.take_line(line)
    ws.understand(line)
    return seen[-1][1] if seen else ""
check("the clarify question lets a deed of its own go, read alone", "watchman" not in clar("I go to the Cinder Mug and lean on the bar.")
      and ws.let_go == "clarify")
check("...and keeps an answer with the line it answers", "watchman" in clar("the one at the gate") and not ws.let_go)
g.close()

check("nothing of it stays in the process", simlib.residue() == {}, simlib.residue())
print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
