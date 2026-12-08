"""(f860) The six questions, the reading of a stranger, the walk she led and the old approach's words are deleted (docs/design/48 row M7,
its second commit M7b; the table "What is removed, and what replaces it"). f859 shut every way in; this commit deletes what nothing
reached. The class is a deletion: nothing new is built and nothing a player sees changes. Held here:
- the scene has none of her question's handlers, stages, claim, let-go or settling, nor the reading of a stranger, the hall's words, the
  walk to the hall or the clerk talk; engine/mentor.py none of the yes words, the lecture's readings or the rank check; the question rule
  none of the leaving she alone read (through, leaves_alone), and no row may say "going";
- data/rules/questions.yaml holds no `mentor` kind, in its rows or among the open questions, and the startup check passes without it;
- no task `stranger_read` in the budget, the audit log's table, sampling or the guard's list, no contract for it, and prepared_470's
  RECORDED does not hold it;
- the actor has no `letting` field (the let-go protocol only she used);
- data/world/mentor.yaml's `approach` holds `look_event` and only keys that code which stays reads (her free answer's topics), none of
  the old approach's words; no walk, no `gate.wait_minutes`, no stage rows for `invite` or `sign`;
- a save from before migration 19 with her question open (at her lecture, a stage f859 left with nothing to answer it) opens, the
  question is gone, and a typed line is read as what it says;
- the shared machinery still works: the sale's question is let go by a bare command that goes nowhere, and still claims its buyer;
  rule 8 (docs/design/45 section 2): the second character's sale question is let go by their own command and not by the first's;
- the play of f859's test passes unchanged (run, not copied).
Run: python tools/sim/questions_gone_860_test.py"""
import json
import os
import re
import sqlite3
import subprocess
import sys
from pathlib import Path
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 860)
simlib.install(stub)
SHOWN = simlib.quiet_console()
import ui.console as uc                                                                   # noqa: E402
uc.put("status_block", lambda *a, **k: None)
import yaml                                                                              # noqa: E402
from engine import actor, data_check, mentor, questions                                   # noqa: E402
from llm import contracts                                                                 # noqa: E402
from scenes import mentor_actions                                                         # noqa: E402
from scenes.world import WorldScene                                                       # noqa: E402
from storage import migrations                                                            # noqa: E402

bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


ROOT = Path(__file__).resolve().parents[2]
SQUARE = "trading_square"

# ---- 1. what the scene and the rules no longer hold
GONE_SCENE = ("on_answer_mentor", "claims_mentor", "on_let_go_mentor", "settle_mentor", "mentor_let_by", "mentor_escort", "_mentor_wait",
              "mentor_intercept", "mentor_approach", "mentor_ask", "PROOF_QUESTION", "mentor_look", "mentor_thaw", "HOSTILE", "mentor_read",
              "mentor_lecture_steps", "mentor_lecture_chunk", "READY_WORDS", "HALL_WORDS", "mentor_talk_means_go", "mentor_going",
              "mentor_goes_to_hall", "mentor_clerk_exchange", "let_go_spent", "said_first")
left = [n for n in GONE_SCENE if hasattr(WorldScene, n)] + [n for n in dir(WorldScene) if n.startswith("mentor_stage_")]
check("1. the scene holds none of her question's handlers, stages, claim, let-go, walk, reading of a stranger or clerk talk", not left, left)
check("...nor the desk's words, and the scene's lookup of a kind's let-go settling is gone with them",
      not hasattr(mentor_actions, "JOIN_WORDS") and "on_let_go_" not in (ROOT / "scenes" / "world.py").read_text(encoding="utf-8"))
GONE_RULES = {mentor: ("YES_WORDS", "NO_WORDS", "says_yes", "is_question", "asks_back", "wants_to_go_on", "check_ranks", "rank_table"),
              questions: ("through", "leaves_alone", "_going_somewhere", "_clause_ok", "_ends_at_way")}
left = [f"{m.__name__}.{n}" for m, names in GONE_RULES.items() for n in names if hasattr(m, n)]
check("...engine/mentor.py none of the yes words, the lecture's readings or the rank check; the question rule none of her leaving", not left, left)
check("...and a row may say what lets a question go by a bare command or a deed, never by her going", tuple(questions.LETS_GO) == ("command", "deed"),
      questions.LETS_GO)
check("...the shared readings stay: a deed past the asker, a deed told now, a deed in the line, the past tense they read",
      all(callable(getattr(questions, n, None)) for n in ("_past_asker", "told_now", "own_deed_in", "moving", "bare_command"))
      and isinstance((questions.GOING or {}).get("past_tense"), dict) and callable(getattr(WorldScene, "mentor_narrate", None)))

# ---- 2. the questions' data
Q = questions.Q
check("2. data/rules/questions.yaml holds no `mentor` kind, in its rows or among the open questions",
      "mentor" not in (Q.get("deed") or {}) and "mentor" not in (Q.get("open_questions") or []), (sorted(Q.get("deed") or {}), Q.get("open_questions")))
check("...no row of it says going, and no going words only she read", all("going" not in (r if isinstance(r, list) else []) for r in (Q.get("deed") or {}).values())
      and not {"leaves", "away", "keep", "verbs"} & set(Q.get("going") or {}), sorted(Q.get("going") or {}))
check("...and the startup check passes without it", questions.problems() == [] and data_check.check() == [],
      (questions.problems(), data_check.check()))

# ---- 3. stranger_read
RULES = ROOT / "data" / "rules"
budget = yaml.safe_load((RULES / "budget.yaml").read_text(encoding="utf-8"))
audit = yaml.safe_load((RULES / "audit_log.yaml").read_text(encoding="utf-8"))
sampling = yaml.safe_load((RULES / "sampling.yaml").read_text(encoding="utf-8"))
guard = yaml.safe_load((RULES / "guard.yaml").read_text(encoding="utf-8"))
found = [name for name, text in (("budget.yaml", json.dumps(budget)), ("audit_log.yaml", json.dumps(audit)), ("sampling.yaml", json.dumps(sampling)),
                                 ("guard.yaml", json.dumps(guard.get("skip_tasks") or [])))
         if "stranger_read" in text]
check("3. no task stranger_read in the budget, the audit log's table, sampling or the guard's list", not found, found)
check("...no contract for it", not hasattr(contracts, "StrangerRead"))
src470 = (ROOT / "tools" / "sim" / "prepared_470_test.py").read_text(encoding="utf-8")
block = re.search(r"RECORDED = frozenset\(\{(.*?)\}\)", src470, re.S)
recorded = set(re.findall(r'"([a-z_]+)"', block.group(1))) if block else set()
check("...and prepared_470's RECORDED does not hold it (it shrinks by that one)", block is not None and "stranger_read" not in recorded
      and "narrate" in recorded, sorted(recorded))

# ---- 4. the let-go protocol
check("4. the actor has no `letting` field", "letting" not in actor.FIELDS, sorted(k for k in actor.FIELDS if "let" in k))

# ---- 5. her words in data
MT = mentor.M
A = MT.get("approach") or {}
code = "".join(p.read_text(encoding="utf-8") for p in ROOT.rglob("*.py")
               if not {"sim", ".git", "saves", "logs", "docs"} & set(p.relative_to(ROOT).parts) and "scratch" not in str(p))
unread = [k for k in A if not re.search(rf"""["']{re.escape(k)}["']""", code)]
OLD = ("narrate", "look_interrupt", "interrupt", "ask_first", "read_system", "let_by")
check("5. mentor.yaml approach holds look_event, and every key left there has a reader in code that stays", "look_event" in A and not unread,
      (unread, sorted(A)))
check("...none of the old approach's words", not set(OLD) & set(A), sorted(set(OLD) & set(A)))
check("...no walk to the hall, no wait before she comes, no rows for the stages invite and sign",
      "escort" not in MT and "wait_minutes" not in (MT.get("gate") or {})
      and not {"invite", "sign"} & set((MT.get("chat") or {}).get("stages") or {})
      and not {"invite", "sign"} & set((MT.get("frame") or {}).get("doing") or {})
      and "invite" not in ((MT.get("chat") or {}).get("attitude") or {})
      and "ask_anything" not in (MT.get("guild_talk") or {}), (sorted(MT), MT.get("gate")))

# ---- 6. a save from before migration 19 with her question open at the lecture
NAME = "questions_gone_860_old"
g = simlib.campaign(NAME, seed=860, location="parth", minutes=240)
ws = g.scene
acting = ws.acting
g.store.save_question({"kind": "mentor", "question": "", "speaker": "Maren Holt", "turn": g.store.meta.turn,
                       "data": {"stage": "lecture", "actor": acting, "k": 0}})
g.close()
db = sqlite3.connect(simlib.saves_path(NAME) / "campaign.db")
db.execute("PRAGMA user_version = 18")
db.commit()
db.close()
g = simlib.campaign(NAME, fresh=False)
ws = g.scene
check("6. a save from before 19 with her question open at her lecture opens, brought on, and the question is gone",
      g.store.version == migrations.CURRENT and not g.store.load_question(), (g.store.version, g.store.load_question()))
ws.enter("parth")
SHOWN.clear()
stub.plan = [{"kind": "move", "destination": SQUARE}]
try:
    ws.play("I walk over to the trading square.")
finally:
    stub.plan = None
check("...and a typed line is read as what it says: the walk is done, nothing let go, no question asked",
      ws.player.location == SQUARE and not g.store.load_question()
      and not any(t in questions.Q["dropped"] + questions.Q["dropped_open"] for _, t in SHOWN), (ws.player.location, SHOWN[-4:]))
g.close()

# ---- 7. the shared machinery: the sale's question
from engine import items, money                                                           # noqa: E402
from llm.contracts import ActionIntent as Act                                             # noqa: E402


def sale(name):
    g = simlib.campaign(name, seed=5, minutes=1800, location="parth", char_seed=2)
    ws = g.scene
    ws.enter("parth")
    simlib.notes_seen(ws)
    who = lambda role: next((n for n in ws.present if n.role == role), None)
    who("farmer").role = "merchant"                                  # a second buyer, so the sale asks who
    for n in ws.present:
        simlib.view(n).met = True
    m_ = next(m for m in items.MATERIALS if items.MATERIALS[m].family == "hide")
    ws.pack.clear()
    ws.to_pack(items.make_raw(m_).model_copy(update={"quantity": 1}))
    ws.player.character.coins = money.to_smallest(gold=5)
    g.store.save_player(ws.player)
    ws.halted = False
    ws.on_sell(simlib.plain_reading(ws, Act(kind="sell", item="raw", count=1, target="")), "I sell it")    # (f878) a plain reading
    return g, ws


g, ws = sale("questions_gone_860_sale_cmd")
asked = g.store.load_question() or {}
check("7. (two buyers: the sale's who-question stands)", asked.get("kind") == "sale_buyer", asked)
check("...the rule reads a bare command that goes nowhere as one", questions.letting(asked, "check my pack", ws.acting, ws.claims_sale_buyer,
                                                                                      ws.line_here) == "command")
SHOWN.clear()
stub.plan = [{"kind": "look"}]
try:
    ws.play("check my pack")
finally:
    stub.plan = None
check("...played, it lets the question go: nothing sold, the question gone, its let-go line said once",
      len(ws.pack) == 1 and not g.store.load_question() and sum(1 for _, t in SHOWN if t in questions.Q["dropped_open"]) == 1, (len(ws.pack), SHOWN[-4:]))
g.close()
g, ws = sale("questions_gone_860_sale_claim")
asked = g.store.load_question() or {}
check("...and the sale still claims its buyer: 'sell it to the hunter' is its answer, not let go", ws.claims_sale_buyer(asked, "sell it to the hunter")
      and questions.letting(asked, "sell it to the hunter", ws.acting, ws.claims_sale_buyer, ws.line_here) == "")
ws.play("sell it to the hunter")
check("...played, the hide is sold", len(ws.pack) == 0 and not g.store.load_question(), (len(ws.pack), g.store.load_question()))
other = simlib.stood_beside(ws, "another")
theirs = {"kind": "sale_buyer", "data": {"actor": "another", "buyers": []}}
check("rule 8: the second character's sale question is let go by their own bare command, by id, and not by the first's",
      ws.player_of("another") is other and questions.letting(theirs, "check my pack", "another", ws.claims_sale_buyer, ws.line_here) == "command"
      and questions.letting(theirs, "check my pack", ws.acting, ws.claims_sale_buyer, ws.line_here) == "")
del ws.player_of
g.close()

# ---- 8. the play of f859's test, run as it stands
run = subprocess.run([sys.executable, str(ROOT / "tools" / "sim" / "approach_859_test.py")], cwd=ROOT, capture_output=True, text=True,
                     encoding="utf-8", errors="replace", timeout=900, env=dict(os.environ))
tail = (run.stdout or "")[-1500:] + (run.stderr or "")[-1500:]
check("8. the play of f859's test passes unchanged", run.returncode == 0 and "\nFAIL " not in (run.stdout or ""), tail)

check("nothing of it stays in the process", simlib.residue() == {}, simlib.residue())
print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
