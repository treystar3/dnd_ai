"""(f833) A deed of the player's own typed at an open question lets the question go, by one rule in the turn, and each question says in
data what such a line means (data/rules/questions.yaml deed). Found at doc 42's Phase 1 gate: Maren's lecture and her wait, and the
stranger's question in the quest Orenna, took every line typed there as their answer, so "I walk to the market" got an answer from her
and the walk never happened (in her wait for up to eight lines). The test of a deed of its own (f713: a line that opens on the player
doing something and points back at nothing asked) was copied into two places, the sale's who-question and the clarify question.
A kind's own claim on a line comes before the rule (claims_<kind>): at Maren's lecture and wait, a line that goes on, goes to her
hall, names her, speaks, gestures or is about her subjects (joining, ranks, the board) is hers, read by the code's own tests.
Held here:
- one test (engine/questions.py own_deed), called by both former copies, and the forms it knows, as they are: a line opening on "I" or
  "we" doing something ("I walk", "we head", "I'll check") is a deed; a bare command ("walk to the market", "go north", "look around")
  is not one, nor a line that points back ("I go there"), a question, or what the player thinks or is;
- every on_answer_<kind> the scene defines has a row, every row a handler, a kind with stages a row for each stage the scene reads, and
  a copy of the data with a row taken out, a row with no handler, a stage left out, a word that is neither, or a claim for a kind
  that lets nothing go is a startup problem;
- at each kind whose row lets a deed go, in a whole turn played as the game plays it, the deed is let go AND done in the same turn:
  Maren's lecture and her wait (she says where to go and walks off, as she does when they walk out on her, once; no dropped line; she
  is left waiting at "invite" and does not step in again at "first"; a member is not told to sign in, and she does not find them
  again in the same turn, only on a later line), and the sale's who-question (the dropped line, once);
- at her lecture, a deed she claims is hers as before: "I head inside to the guild hall" and "I go with her to the hall" take her
  escort to the hall, "I'm ready, lead the way" her next piece; a bare command now lets it go (f846, below);
- the stranger's question in the quest Orenna keeps a deed as its answer: "I learned the name from an old priest" is how the name was
  come by, and nothing in the code tells such a line from a deed without the model;
- the turn log's row says which question was let go and what then took the line;
- at the same questions a line that is an answer or a question to her is taken as before ("Go on.", "What does rank F pay?");
- at a kind whose row keeps a deed as its answer, the deed still reaches the handler: the fork ("I take the left fork" walks it;
  "I walk to the trading square" is asked again, as today);
- the clarify question lets a deed go and keeps an answer, as before (f713), and its let-go is in the row too;
- a question is the character's it was asked of where its data says so (the sale's actor): a second character's deed at the first's
  sale question is not let go by the rule but goes to the handler as before f833 (f822's own check: not the asker's, so it is let go
  with the dropped line and read as new), no kind's claim or settling is reached for someone else's question, and the first
  character's own deed still lets it go by the rule.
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
stages = {n[len("mentor_stage_"):] for n in dir(WorldScene) if n.startswith("mentor_stage_")}
check("Maren's kind has a row for each stage the scene reads", isinstance(deed.get("mentor"), dict) and set(deed["mentor"]) == stages,
      (deed.get("mentor"), sorted(stages)))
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
p = broken(lambda d: d.setdefault("deed", {}).get("mentor", {}).pop("waiting", None) if isinstance(d.get("deed", {}).get("mentor"), dict) else None)
check("...and a stage left out of Maren's row", "waiting" in p, p)
p = broken(lambda d: d.setdefault("deed", {}).__setitem__("discard", "maybe"))
check("...and a row that says neither answer nor let go", "discard" in p, p)
p = broken(lambda d: d.setdefault("deed", {}).__setitem__("mentor", {k: "answer" for k in (d["deed"].get("mentor") or {})}))
check("...and a claim (claims_mentor) for a kind whose row now lets nothing go", "claims_mentor" in p, p)
p = broken(lambda d: d.pop("deed", None))
check("...and no table at all: no kind has a default", "deed" in p, p)
# (f846) the rows list what lets a question go; a deed of the player's own lets these go, and her first two only a going (its own test)
check("the kinds this feature lets go, and Maren's first two kept as answers to a deed of no going",
      "deed" in (deed.get("sale_buyer") or ()) and deed.get("orenna_name") == "answer"
      and all("deed" in ((deed.get("mentor") or {}).get(s) or ()) for s in ("lecture", "waiting"))
      and all("deed" not in ((deed.get("mentor") or {}).get(s) or ()) for s in ("first", "proof"))
      and deed.get("fork") == "answer", deed)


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


def to_stage(ws, store, stage):
    """Maren's meeting up to `stage`, answered as the f461 fixture's lecture set answers it."""
    answers = ["I came looking for work", "I hunt for coin and found this lance in the fields", "no, not really", "ok", "ok", "ok"]
    ws.mentor_intercept("I look around")
    n = 0
    while store.load_question() and (store.load_question()["data"].get("stage") != stage) and n < 20:
        ws.handle(answers.pop(0) if answers else "ok")
        n += 1
    q = store.load_question()
    return bool(q) and q["kind"] == "mentor" and q["data"].get("stage") == stage


def her_lines(said):
    return [t for k, s, t in said if k == "say" and s in (mentor.NAME, M["unnamed"])]


LET_GO = ("I walk to the market", "I look around the square", "I go to the smithy", "I check my pack", "I attack the guard", "I leave",
          "I go north", "I go to the market", "we go to the tavern", "I walk in the square", "I head on to the gate")
HERS = ("I see.", "I understand.", "I think I get it", "I want to hear about ranks", "I have a question about the board",
        "I ask her what rank F pays", "I ask Maren about the board", "I ask about the fee", "I tell her I'm ready", "I nod", "I shrug",
        "I smile", "I wait for her to finish", "I thank her", "I say yes", "I follow her", "we go on", "I want to join",
        "I'll join the guild", "I'll sign up", "I don't know", "I ask Maren what the board is", "I nod and wait")
ESCORT = ("I head inside to the guild hall", "I go to the guild hall", "I go with her to the hall", "I go sign in with the clerk")
for stage in ("lecture", "waiting"):
    g, ws = game(f"question_deed_833_{stage}_hers", never_mentor=False)
    store = g.store
    check(f"(Maren's meeting reaches her {stage})", to_stage(ws, store, stage), store.load_question())
    asked = store.load_question()
    let = [l for l in HERS if questions.lets_go(asked, l, ws.acting, ws.claims_mentor)]
    check(f"at her {stage}, talk, a gesture, her subjects and going on are hers by the turn's own rule (her claim): none let go",
          not let, let)
    let = [l for l in LET_GO if not questions.lets_go(asked, l, ws.acting, ws.claims_mentor)]
    check(f"...and a deed of the player's own of another kind lets her {stage} go", not let, let)
    EMBEDS = []
    def spy_embed(**k):
        EMBEDS.append(k.get("input"))
        return {"embeddings": [[1.0, 0.0] for _ in (k.get("input") or [])]}
    from llm import embed as _embed
    _embed.reset()
    held = simlib.stand_in(embed=spy_embed, name="a watched embedder")
    _embed.whole("a line", ["her subjects"])
    live = bool(EMBEDS)
    EMBEDS.clear()
    for l in HERS + LET_GO + ESCORT:
        ws.claims_mentor(asked, l)
    held()
    _embed.reset()
    check(f"...and her claim asks no embedder for any line of the table (a stand-in embedder, live: {live}, was never asked)",
          live and not EMBEDS, (live, len(EMBEDS)))
    g.close()
    for line in ("I nod", "I ask about the fee", "I'll join the guild"):
        g, ws = game(f"question_deed_833_{stage}_hers_play", never_mentor=False)
        store = g.store
        to_stage(ws, store, stage)
        said, logged = play(ws, line)
        check(f"at her {stage}, {line!r} played is hers: not let go, the player stays put", ws.player.location == "parth"
              and any(r.get("handled_by") == "answer:mentor" for r in logged) and not any(r.get("let_go") for r in logged)
              and mentor.stage(ws.player) != "invite", (ws.player.location, [(r.get("handled_by"), r.get("let_go")) for r in logged]))
        g.close()
    for line in LET_GO:
        g, ws = game(f"question_deed_833_{stage}", never_mentor=False)
        store = g.store
        to_stage(ws, store, stage)
        said, logged = play(ws, line)
        q = store.load_question() or {}
        check(f"at her {stage}, {line!r} is let go and done in the same turn (the plan ran: the trading square; north: the walk to the fork, "
              "which asks its own road), none of hers stands, she waits at invite",
              (ws.player.location == SQUARE and not q or q.get("kind") == "fork") and mentor.stage(ws.player) == "invite",
              (ws.player.location, q, mentor.stage(ws.player)))
        store.clear_question()
        check("...she says where to go once and walks off once, and no dropped line on top",
              len(her_lines(said)) == 1 and sum(1 for k, _, t in said if k == "narrate" and t == M["approach"]["leave"]) == 1
              and not any(t in DROPPED for _, _, t in said), said)
        check("...every row of the turn's log says her question was let go, beside what then took the line",
              logged and all(r.get("let_go") == "mentor" and r.get("handled_by") for r in logged),
              [(r.get("handled_by"), r.get("let_go")) for r in logged])
        SAID.clear()
        check("...and she does not step in again at first", ws.mentor_intercept("I look around") is False and mentor.stage(ws.player) == "invite"
              and store.load_question() is None, (mentor.stage(ws.player), store.load_question()))
        g.close()
    for line in ESCORT:
        g, ws = game(f"question_deed_833_{stage}_escort", never_mentor=False)
        store = g.store
        to_stage(ws, store, stage)
        said, logged = play(ws, line)
        check(f"at her {stage}, {line!r} is hers: her escort to the hall", ws.player.location == "guild_house"
              and any(r.get("handled_by") == "answer:mentor" for r in logged) and not any(r.get("let_go") for r in logged),
              (ws.player.location, mentor.stage(ws.player), [(r.get("handled_by"), r.get("let_go")) for r in logged]))
        g.close()

# at the same questions, an answer or a question to her is hers, as before
g, ws = game("question_deed_833_answers", never_mentor=False)
store = g.store
check("(Maren's meeting reaches her lecture)", to_stage(ws, store, "lecture"))
said, logged = play(ws, "Go on.")
check("at her lecture, 'Go on.' is her answer: she goes on to her wait, and the player stays put",
      ws.player.location == "parth" and (store.load_question() or {}).get("data", {}).get("stage") == "waiting"
      and any(r.get("handled_by") == "answer:mentor" and not r.get("let_go") for r in logged),
      (ws.player.location, store.load_question(), [(r.get("handled_by"), r.get("let_go")) for r in logged]))
said, logged = play(ws, "What does rank F pay?")
check("at her wait, 'What does rank F pay?' is hers to answer: not let go, the player stays put",
      ws.player.location == "parth" and any(r.get("handled_by") == "answer:mentor" and not r.get("let_go") for r in logged)
      and mentor.stage(ws.player) != "invite", (ws.player.location, mentor.stage(ws.player), [(r.get("handled_by"), r.get("let_go")) for r in logged]))
g.close()

# at her lecture, a line that is no deed of its own is hers as before f833: her next piece
g, ws = game("question_deed_833_ready", never_mentor=False)
store = g.store
to_stage(ws, store, "lecture")
said, logged = play(ws, "I'm ready, lead the way")
check("at her lecture, \"I'm ready, lead the way\" is hers, as before: her next piece", ws.player.location == "parth"
      and (store.load_question() or {}).get("data", {}).get("stage") == "waiting", (ws.player.location, store.load_question()))
g.close()
# (f833) THE KNOWN LIMIT was a bare command at her lecture taken as her answer. (f846) Changed knowingly, by the owner's "bare commands
# should go through": the rows let a bare command go (tools/sim/question_lets_go_846_test.py holds every stage).
g, ws = game("question_deed_833_bare", never_mentor=False)
store = g.store
check("(Maren's meeting reaches her lecture for a bare command)", to_stage(ws, store, "lecture"))
said, logged = play(ws, "walk to the trading square")
check("a bare command at her lecture lets it go and is done (f846)", ws.player.location == SQUARE
      and any(r.get("let_go") == "mentor" for r in logged),
      (ws.player.location, [(r.get("handled_by"), r.get("let_go")) for r in logged]))
g.close()
# (f833) THE KNOWN LIMIT, beside it: "I listen" and "I'm listening" open on the player's own doing and none of the code's own tests of talk
# or gesture knows them, so they let her question go. A fix must change this check knowingly.
g, ws = game("question_deed_833_listen", never_mentor=False)
store = g.store
to_stage(ws, store, "lecture")
asked = store.load_question()
check("\"I listen\" and \"I'm listening\" at her lecture let it go (the known limit)",
      all(questions.lets_go(asked, l, ws.acting, ws.claims_mentor) for l in ("I listen", "I'm listening")))
g.close()

# a member of the guild at her lecture: walks off, is not told to sign in, and is found on a later line, never in the same turn
g, ws = game("question_deed_833_member", never_mentor=False)
store = g.store
ws.player.guild_rank = "F"
store.save_player(ws.player)
check("(a member's meeting reaches her lecture)", to_stage(ws, store, "lecture"))
said, logged = play(ws, "I walk to the trading square.")
check("a member's deed at her lecture is done in the same turn", ws.player.location == SQUARE, ws.player.location)
check("...she walks off, saying nothing of signing in, and does not find them again in that same turn",
      not her_lines(said) and [t for k, _, t in said if k == "narrate" and t.startswith("Maren")] == []
      and sum(1 for k, _, t in said if t == M["approach"]["leave"]) == 1 and mentor.stage(ws.player) == "invite", said)
said, logged = play(ws, "I look around the square.")
check("...and on the next line she finds them, as she finds any member she waits on", mentor.stage(ws.player) == "board",
      mentor.stage(ws.player))
check("...and nothing of it is kept on her record: the input's own let go says which input it was", "left_at" not in ws.player.mentor,
      ws.player.mentor)
g.close()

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
HANDLED, CLAIMED, SETTLED = [], [], []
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
ws.claims_mentor = lambda asked, text: (CLAIMED.append(text), False)[1]
ws.on_let_go_mentor = lambda asked: (SETTLED.append(asked), False)[1]
check("no kind's claim nor settling is asked for someone else's question (a staged kind carrying another's actor)",
      questions.lets_go({"kind": "mentor", "data": {"stage": "lecture", "actor": "another"}}, deed, ws.acting, ws.claims_mentor) is False
      and not CLAIMED, CLAIMED)
store.save_question({"kind": "mentor", "question": "", "speaker": "", "turn": store.meta.turn, "data": {"stage": "lecture", "actor": "another"}})
ws.on_answer_mentor = lambda asked, text: True
ws.take_line(deed)
check("...and in the turn, someone else's question reaches neither", not CLAIMED and not SETTLED, (CLAIMED, SETTLED))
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
