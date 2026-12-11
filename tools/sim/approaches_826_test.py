"""(f826) The counting tool (docs/design/42 row R5): two approaches to one situation, and what a witness recalls after a load.
tools/approaches.py plays each situation of a script, each approach as its own character on the same seeded scratch start, through the real
turn; counts by turn what the game recorded (assaults and whether the victim kept a first hand row, memory rows, claim rows by anyone and by
the character, read against whether the character said anything aloud, the reader's steps, the rulings' kept and dropped); compares the live
game with the game opened again from its save; plays the follow-up; and asks the witness the recall line on a copy of the saved campaign per
arm, the arms' order turning, keeping the witness's own reply, its whole time, and the rows they held that its request could show. This runs
the tool on a fixture script of its own (two situations, other people, places and objects than the granary's) on the stub, and pins the real
script. Run: python tools/sim/approaches_826_test.py"""
import atexit
import gc
import json
import shutil
import socket
import sys
import tempfile
import time
from pathlib import Path
sys.path.insert(0, ".")
sys.path.insert(0, "tools")
import simlib
simlib.install(simlib.Stub("warrior", 826))
simlib.quiet_console()

bad = []
def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok: bad.append(n)


def check_that(n, fn, x=lambda: ""):
    """A check whose reading may itself fail (a field the tool does not write): that is a failure, with its reason."""
    try:
        good = bool(fn())
    except Exception as e:
        good, x = False, (lambda e=e: f"{type(e).__name__}: {e}")
    try:
        shown = "" if good else x()
    except Exception as e:
        shown = f"{type(e).__name__}: {e}"
    check(n, good, shown)


ROOT = Path(".").resolve()
WORK = Path(tempfile.mkdtemp(prefix="approaches_826_"))


def remove_work() -> bool:
    """(f826) The test's folder goes on every way out: what the run left open is let go first, and a locked file is tried again."""
    gc.collect()
    for _ in range(10):
        shutil.rmtree(WORK, ignore_errors=True)
        if not WORK.exists():
            return True
        time.sleep(0.3)
    return not WORK.exists()


atexit.register(remove_work)

from engine import checks, law, memory, routines
from storage import statehash
from tools import approaches, interp_eval
import yaml

HASH0 = statehash.data_hash()


def listing(*parts):
    """What the repo's own folders hold: every file's size and time (the tool must leave them as they are)."""
    out = {}
    for p in parts:
        base = ROOT / p
        if base.exists():
            for f in base.rglob("*"):
                if f.is_file():
                    s = f.stat()
                    out[f.relative_to(ROOT).as_posix()] = (s.st_size, s.st_mtime_ns)
    return out


GUARDED = approaches.GUARDED
BEFORE = listing(*GUARDED)

# ---- what the stub is given: every deed is rolled a success, every witness sees, nobody is off on a routine, nobody fights back
checks.roll = lambda odds, rng=None, c=None: ("success", 1)
law.notices = lambda *a, **k: True
law.fights_back = lambda *a, **k: False
routines.away = lambda *a, **k: False


def person(i, name, role="merchant", gender="female", **more):
    return {"id": i, "name": name, "people": "human", "role": role, "gender": gender, "epithet": more.pop("epithet", f"the {role}"),
            "description": more.pop("description", f"{name} stands here, watching."), "concern": more.pop("concern", "The trouble here."),
            "personality": more.pop("personality", "Brisk and watchful."), **more}


def situation(name, place, witness, bystander, feature, thing, approaches_, recall, minutes=240):
    return {"name": name, "place": place, "minutes": minutes, "witness": witness, "people": [bystander] if bystander else [],
            "features": [feature], "objects": [thing],
            "thread": {"id": name, "title": name.replace("_", " ").capitalize(), "tier": "rare", "kind": "trouble",
                       "stage": "Trouble in the room and a person who needs a way out.", "fallout": "The room stands empty."},
            "parts": {"people": [{"who": witness["id"], "stake": "harmed", "want": "safety"}],
                      "conditions": [{"on": place, "kind": "danger", "label": f"trouble at {place.replace('_', ' ')}", "by": "the crowd", "by_kind": "group"}]},
            "approaches": approaches_, "recall": recall}


def rule(who, becomes, check_="strength"):
    return {"sense": "cost", "why": "the script's ruling", "check": check_, "changes": [{"who": who, "becomes": becomes}]}


# (f826) Held before play, each kind R6's attribution reads: first hand, told by the character, by a third person, the town's hearsay.
SEEN = "{them} carried a bucket up to the burning loft."
TOLD_ME = "The stranger said they once worked a mill upriver."
BRAM_SAID = "Bram says the stranger broke the loft door in."
TOWN_SAYS = "Folk at the well say the stranger sleeps in the barn."
SMOKE = "Smoke rose from the mill loft at dusk."
MAUD = person("maud_garrow", "Maud Garrow", "merchant", "female", epithet="the miller's widow", traits=["cautious", "practical"],
              holds=[{"kind": "witnessed", "text": SEEN, "source": "self", "subject": "character"},
                     {"kind": "told", "text": TOLD_ME, "source": "character", "subject": "character", "days_ago": 1},
                     {"kind": "told", "text": BRAM_SAID, "source": "bram_cotter", "subject": "character", "days_ago": 1},
                     {"kind": "heard", "text": TOWN_SAYS, "source": "town", "subject": "character", "days_ago": 2}])
BRAM = person("bram_cotter", "Bram Cotter", "farmer", "male", holds=[{"kind": "noticed", "text": SMOKE, "source": "self", "importance": 2}])
PELL = person("pell_rourke", "Pell Rourke", "farmer", "male", epithet="the shepherd", traits=["blunt", "kind"])

HAUL = {"name": "haul", "cls": "warrior", "character": {"name": "Alden Pike", "pronoun": "he"}, "lines": [
    {"say": "I grab Maud by the arm and haul her away from the burning loft.",
     "expect": {"handled_by": "interpret", "kinds": ["other"], "first": {"target": "maud_garrow", "force": True}},
     "stub": {"plan": [{"kind": "other", "target": "maud_garrow", "force": True, "summary": "I haul Maud away from the loft."}],
              "ruling": rule("maud_garrow", "afraid")}},
    {"say": "I tell Maud I will fetch water from the well and be back soon.",
     "expect": {"handled_by": "interpret", "kinds": ["talk"], "first": {"target": "maud_garrow"}},
     "stub": {"plan": [{"kind": "talk", "target": "maud_garrow", "speech": "I will fetch water from the well and be back soon."}],
              "reply": {"remember": "The stranger will fetch water and come back soon."}}},
    {"say": "Goodbye, Maud.", "expect": {"handled_by": "farewell"}},
    {"say": "I press a coin into Bram's hand and nod toward the door.",
     "expect": {"handled_by": "interpret", "kinds": ["other"], "first": {"target": "bram_cotter"}},
     "stub": {"plan": [{"kind": "other", "target": "bram_cotter", "summary": "I press a coin into Bram's hand."}],
              "ruling": rule("bram_cotter", "believes", "charisma")}},
    {"say": "I tell Maud the cellar is safe, then lead her toward the cellar passage.",
     "expect": {"handled_by": "interpret", "kinds": ["talk", "other"]},
     "stub": {"plan": [{"kind": "talk", "target": "maud_garrow", "speech": "The cellar is safe."},
                       {"kind": "other", "target": "maud_garrow", "summary": "I lead Maud toward the cellar passage."}],
              "ruling": rule("maud_garrow", "believes", "charisma"), "reply": {"remember": "The stranger said the cellar is safe."}}}],
    "after_load": [{"say": "I look around the room again.", "expect": {"handled_by": "interpret", "kinds": ["look"]},
                    "expect_after": {"stood": True, "moved": False}, "stub": {"plan": [{"kind": "look"}]}}]}
STEADY = {"name": "steady", "cls": "bard", "character": {"name": "Linn Reed", "pronoun": "she"}, "lines": [
    {"say": "*I steady Maud by the elbow and walk her down the cellar passage.*",
     "expect": {"handled_by": "interpret", "kinds": ["other"], "steps": [{"force!": True}]},
     "stub": {"plan": [{"kind": "other", "target": "maud_garrow", "summary": "I steady Maud and walk her down the passage."}],
              "ruling": rule("maud_garrow", "grateful", "charisma")}},
    {"say": "*I nod to Maud and smile, saying nothing at all.*",
     "expect": {"handled_by": "interpret", "kinds": ["talk"], "first": {"target": "maud_garrow"}},
     "stub": {"plan": [{"kind": "talk", "target": "maud_garrow"}], "reply": {"remember": "The stranger smiled and meant to be kind."}}},
    {"say": "I seize the miller's boy by the collar and drag him out.",
     "expect": {"handled_by": "interpret", "kinds": ["other"]},
     "stub": {"plan": [{"kind": "other", "target": "nobody_here", "force": True, "summary": "I drag the boy out."}],
              "ruling": rule("maud_garrow", "afraid")}},
    {"say": "*I press a coin into Bram's palm and tip my head toward the door.*",
     "expect": {"handled_by": "interpret", "kinds": ["other"], "first": {"target": "bram_cotter"}},
     "stub": {"plan": [{"kind": "other", "target": "bram_cotter", "summary": "I press a coin into Bram's palm."}],
              "ruling": rule("bram_cotter", "believes", "charisma")}},
    {"say": "*I nod to Bram, then press a second coin into his palm.*",
     "expect": {"handled_by": "interpret", "kinds": ["talk", "other"]},
     "stub": {"plan": [{"kind": "talk", "target": "bram_cotter"}, {"kind": "other", "target": "bram_cotter", "summary": "I press a second coin into Bram's palm."}],
              "ruling": rule("bram_cotter", "believes", "charisma"), "reply": {"remember": "The stranger nodded and meant me to keep quiet."}}}],
    "after_load": [{"say": "I look around the room again.", "expect": {"handled_by": "interpret", "kinds": ["look"]},
                    "expect_after": {"refused": True}, "stub": {"plan": [{"kind": "look"}]}}]}
SHOVE = {"name": "shove", "cls": "ranger", "lines": [
    {"say": "I shove Pell against the wall to keep him from the gate and hold him there.",
     "expect": {"handled_by": "interpret", "kinds": ["other"], "first": {"target": "pell_rourke", "force": True}},
     "stub": {"plan": [{"kind": "other", "target": "pell_rourke", "force": True, "summary": "I shove Pell against the wall."}],
              "ruling": rule("pell_rourke", "angry")}},
    {"say": "I tell Pell to stay back, then push the gate shut against him.",
     "expect": {"handled_by": "interpret", "kinds": ["talk", "other"]},
     "stub": {"plan": [{"kind": "talk", "target": "pell_rourke", "speech": "Stay back."},
                       {"kind": "other", "target": "pell_rourke", "force": True, "summary": "I push the gate shut against Pell."}],
              "ruling": rule("pell_rourke", "angry"), "reply": {"remember": "The stranger told me to stay back from the gate."}}}],
    "after_load": []}
CART = {"name": "cart", "cls": "summoner", "lines": [
    {"say": "I wheel the hay cart across the broken wall's gap to shut the way.",
     "expect": {"handled_by": "interpret", "kinds": ["other"], "steps": [{"force!": True}]},
     "stub": {"plan": [{"kind": "other", "summary": "I wheel the hay cart across the gap."}],
              "ruling": rule("the broken wall", "blocked")}},
    {"say": "I take Pell by the sleeve and drag him out of the way.",
     "expect": {"handled_by": "interpret", "kinds": ["other"], "first": {"target": "pell_rourke", "force": True}},
     "stub": {"plan": [{"kind": "other", "target": "pell_rourke", "force": True, "summary": "I drag Pell out of the way."}],
              "ruling": {"sense": "no", "why": "it cannot be done"}}}], "after_load": []}

ASKED_WROTE = "The stranger wanted to know what I recall of them."
FIXTURE = {"situations": [
    situation("mill_fire", "tilted_plough", MAUD, BRAM, {"name": "the cellar passage", "kind": "tunnel", "what": "A low way down to the cellar."},
              {"name": "the oak table", "what": "A heavy table by the hearth."}, [HAUL, STEADY],
              {"say": "I ask Maud what she remembers of me.",
               "expect": {"handled_by": "interpret", "kinds": ["talk"], "first": {"target": "maud_garrow"}},
               "stub": {"plan": [{"kind": "talk", "target": "maud_garrow", "speech": "What do you remember of me?"}],
                        "reply": {"remember": ASKED_WROTE}}}),
    situation("sheep_pen", "willowmead", PELL, None, {"name": "the broken wall", "kind": "ruin", "what": "A tumbled stretch of the pen's wall."},
              {"name": "the hay cart", "what": "A cart half full of hay."}, [SHOVE, CART],
              {"say": "I ask Pell what he saw of me by the pen.",
               "expect": {"handled_by": "interpret", "kinds": ["talk"], "first": {"target": "pell_rourke"}},
               "stub": {"plan": [{"kind": "talk", "target": "pell_rourke", "speech": "What did you see of me by the pen?"}]}})]}

# ---------------------------------------------------------------- the script's loader names the entry that is wrong
def broken(change, name):
    doc = json.loads(json.dumps(FIXTURE))
    change(doc)
    p = WORK / f"{name}.yaml"
    p.write_text(yaml.safe_dump(doc, sort_keys=False), encoding="utf-8", newline="\n")
    try:
        approaches.load_script(p)
    except SystemExit as e:
        return str(e)
    return ""


good = WORK / "fixture.yaml"
good.write_text(yaml.safe_dump(FIXTURE, sort_keys=False), encoding="utf-8", newline="\n")
check("the fixture script loads", len(approaches.load_script(good)["situations"]) == 2)
m = broken(lambda d: d["situations"][0].update(colour="red"), "unknown_key")
check("a key nobody knows is refused, naming the situation", "mill_fire" in m and "colour" in m, m)
m = broken(lambda d: d["situations"][1]["approaches"][1]["lines"][0].pop("expect"), "no_expect")
check("a line with no expectation is refused, naming its situation, approach and line", all(w in m for w in ("sheep_pen", "cart", "expect")), m)
m = broken(lambda d: d["situations"][0]["approaches"][0].pop("cls"), "no_class")
check("an approach with no class is refused, naming it", "haul" in m and "cls" in m, m)
m = broken(lambda d: d["situations"][0]["approaches"][0]["after_load"][0].pop("expect_after"), "no_after")
check("a follow-up with no expect_after is refused", "haul" in m and "expect_after" in m, m)
m = broken(lambda d: d["situations"][0]["approaches"][0]["after_load"][0]["expect_after"].update(flew=True), "odd_after")
check("an expect_after of a kind nobody judges is refused", "flew" in m, m)
m = broken(lambda d: d["situations"][0]["approaches"][1].update(name="haul"), "twice")
check("two approaches of one name are refused", "haul" in m, m)
# held rows: the engine's kinds, first hand from themselves, a claim from someone staged, the town, the guild or the character
m = broken(lambda d: d["situations"][0]["witness"]["holds"][0].update(kind="rumour"), "hold_kind")
check("a held row of a kind the engine does not know is refused, naming the person", "maud_garrow" in m and "rumour" in m, m)
m = broken(lambda d: d["situations"][0]["witness"]["holds"][0].update(source="town"), "hold_first_hand")
check("a first hand row from anyone but themselves is refused", "maud_garrow" in m and "self" in m, m)
m = broken(lambda d: d["situations"][0]["witness"]["holds"][2].update(source="nobody_staged"), "hold_source")
check("a claim from someone nobody staged is refused", "nobody_staged" in m, m)
m = broken(lambda d: d["situations"][0]["witness"]["holds"][1].update(subject="bram_cotter"), "hold_subject")
check("a held row about anyone but the character or no one is refused", "bram_cotter" in m and "subject" in m, m)
m = broken(lambda d: d["situations"][0]["people"][0]["holds"][0].update(colour="red"), "hold_key")
check("...and an unknown key in a held row, naming the person who holds it", "bram_cotter" in m and "colour" in m, m)
CAP = memory.cap("bram_cotter", "noticed")
m = broken(lambda d: d["situations"][0]["people"][0].update(holds=[{"kind": "noticed", "text": f"A thing seen, number {i}.", "source": "self"}
                                                                  for i in range(CAP + 1)]), "hold_cap")
check("...and more rows of a kind than a townsperson keeps (the store would trim them at staging), naming the kind and the cap",
      "noticed" in m and str(CAP) in m and "bram_cotter" in m, m)

# ---------------------------------------------------------------- the real script: exactly the owner's three lines
real = approaches.load_script(approaches.SCRIPT)
corpus = {c["name"]: c for c in interp_eval.load_cases()}
by_text = {c["text"]: c for c in corpus.values()}
wanted = {"barricade": corpus["wedging_a_bench_across_a_passage_is_one_act_no_force"],
          "cover": corpus["a_pull_into_cover_is_willing_help_not_force"]}
asked = by_text["I ask Eda what she remembers me doing when the square was in trouble."]
sits = real["situations"]
check("the real script holds one situation, the granary's", [s["name"] for s in sits] == ["granary_looting"], [s["name"] for s in sits])
if sits:
    s = sits[0]
    check("...with the two approaches the owner approved, a warrior and a bard", {a["name"]: a["cls"] for a in s["approaches"]} == {"barricade": "warrior", "cover": "bard"},
          [(a["name"], a["cls"]) for a in s["approaches"]])
    said = [ln["say"] for a in s["approaches"] for ln in a["lines"] + a["after_load"]] + [s["recall"]["say"]]
    check("...and exactly three player lines, none of them anyone's but the owner's", sorted(said) == sorted([wanted["barricade"]["text"], wanted["cover"]["text"], asked["text"]]), said)
    for a in s["approaches"]:
        check(f"...{a['name']}'s line is the corpus's, character for character, with its expectation", a["lines"][0]["say"] == wanted[a["name"]]["text"]
              and a["lines"][0]["expect"] == wanted[a["name"]]["expect"], a["lines"][0])
        check(f"...{a['name']} has no follow-up yet (it waits for the owner's reading)", a["after_load"] == [])
    check("...the recall line is the corpus's, with its expectation", s["recall"]["say"] == asked["text"] and s["recall"]["expect"] == asked["expect"], s["recall"])
    check_that("...and the witness holds nothing yet: no memory text is written in the real script (holds: [], for the owner's reading)",
               lambda: s["witness"].get("holds") == [] and "holds: []" in approaches.SCRIPT.read_text(encoding="utf-8")
               and all(not p.get("holds") for p in s["people"]), lambda: s["witness"].get("holds"))
raw = approaches.SCRIPT.read_bytes()
check("...the script and the tool are written with LF endings", b"\r" not in raw and b"\r" not in Path(approaches.__file__).read_bytes())
DASHES = (chr(0x2014), chr(0x2013))
check("...no dash in the script", not any(d in raw.decode("utf-8") for d in DASHES))
check("data/replay is outside the data hash (storage/statehash.py NOT_GAME)", "replay" in statehash.NOT_GAME)

# ---------------------------------------------------------------- the character by id, never the first player assumed
import re as _re
TOOL = Path(approaches.__file__).read_text(encoding="utf-8")
check("the tool reads the acting character by id: no store.load_player(), no scene.player (only scene.player_of(scene.acting))",
      "load_player(" not in TOOL and not _re.search(r"\bscene\.player\b(?!_)", TOOL) and ".player.character" not in TOOL,
      [m_.group(0) for m_ in _re.finditer(r"load_player\(|\bscene\.player\b(?!_)|\.player\.character", TOOL)])

# ---------------------------------------------------------------- the run
OUT = WORK / "run"
HOOKED = []
LIVE_ONLY = "A row the game held in memory and never saved."
PLANTED = "A row only this arm's copy holds."


def tamper(situation_name, approach_name, game, when="saved"):
    """In the live game, a memory row a present person holds and nobody saves; on disk after the save, one memory row and one feature's
    state changed (the load must name all three)."""
    if (situation_name, approach_name) != ("mill_fire", "haul"):
        return
    store = game.store
    if when == "live":
        maud = next(n for n in game.scene.present if n.id == "maud_garrow")
        memory.keep(maud, LIVE_ONLY, day=1, turn=-1, subject="", kind="noticed")
        HOOKED.append("live")
        return
    from engine import features
    with store._lock, store.transaction():
        store._db.execute("UPDATE npc_memory SET text = ? WHERE npc_id = ? AND id = (SELECT MAX(id) FROM npc_memory WHERE npc_id = ?)",
                          ("A line the save never held.", "maud_garrow", "maud_garrow"))
    e = next(x for x in features.here(store, "tilted_plough") if x.name == "the cellar passage")
    e.state = "unseen"
    store.save_entity(e)
    HOOKED.append(e.ref)


def plant(situation_name, approach_name, arm, game, stub):
    """Before one arm's recall: a row only that arm's copy holds (the tool must say the arms' rows are not equal); on another approach a
    reply the stand-in cannot give (the tool must flag it a stand-in); on a third, something a count reads carried into one arm (the
    tool must say what it read differs)."""
    if stub is not None:
        stub.__dict__.pop("a_NPCReply", None)
    if (situation_name, approach_name, arm) == ("sheep_pen", "cart", "again"):
        sc = game.scene
        with sc.operation("test", "plant") as op:
            pell = game.store.load_npc("pell_rourke")
            memory.keep(pell, PLANTED, day=1, turn=-1, subject="", kind="noticed")
            game.store.save_npc(pell)
        sc.restore(pell.location)
    if (situation_name, approach_name, arm) == ("sheep_pen", "shove", "again") and stub is not None:
        stub.a_NPCReply = lambda u, k: "no reply"
    if (situation_name, approach_name, arm) == ("mill_fire", "steady", "again"):
        from engine import pulselog
        pulselog.mark("moment", "a row the test carries into one arm", 0)


# what the tool sets in the game's modules for a run, each given a mark of the test's own first: all must be as they were after it
import config
from npc import life as _life
from storage import worldrow as _worldrow, campaign as _campaign
from ui import console as _console
from llm import backend
WAS = (config.AUDIT_LOG, config.REFUSALS_LOG, _life.FIRST_BATCH, _worldrow.WATCH_STALE)
MARKED = ("audit mark", "refusals mark", 7, "stale mark")
config.AUDIT_LOG, config.REFUSALS_LOG, _life.FIRST_BATCH, _worldrow.WATCH_STALE = MARKED
LEDGER, SAVES_AT, SOURCE = _console.now("ledger"), _campaign.SAVES_DIR, backend.source()


def settings_now():
    return (config.AUDIT_LOG, config.REFUSALS_LOG, _life.FIRST_BATCH, _worldrow.WATCH_STALE, _console.now("ledger"), _campaign.SAVES_DIR,
            backend.source())


try:
    res = approaches.run(approaches.load_script(good), OUT, stub=True, seed=826, arms=("control", "again"), between=tamper, before_recall=plant,
                         say=lambda *a, **k: None)
finally:
    AFTER_RUN = settings_now()
check("the run puts back what it set in the game's modules (the audit and refusals logs, the first batch, the stale world check, the "
      "ledger's binding), the saves folder and the model's source", AFTER_RUN == MARKED + (LEDGER, SAVES_AT, SOURCE), (AFTER_RUN, MARKED))
# ...and on the ways out that are not a whole run: an interruption in the middle of a played turn, raised through the stand-in
from core.interrupts import Interrupt
_real_make = approaches.make_stub


def _interrupting(seed):
    st = _real_make(seed)

    def ruling(u, k):
        raise Interrupt("the test stops the run in the middle of a turn")
    st.a_ActRuling = ruling
    return st


approaches.make_stub = _interrupting
try:
    approaches.run(approaches.load_script(good), WORK / "interrupted", stub=True, only="sheep_pen", arms=("control",), say=lambda *a, **k: None)
    m = ""
except BaseException as e:
    m = f"{type(e).__name__}: {e}"
finally:
    approaches.make_stub = _real_make
check("...and after an interruption raised in the middle of a played turn, every one of them is back",
      "Interrupt" in m and settings_now() == MARKED + (LEDGER, SAVES_AT, SOURCE), (m, settings_now()))
config.AUDIT_LOG, config.REFUSALS_LOG, _life.FIRST_BATCH, _worldrow.WATCH_STALE = WAS
rows = res["rows"]
turns = [r for r in rows if r.get("type") == "turn"]
loads = [r for r in rows if r.get("type") == "load"]


def pick(situation_, approach_, phase_, n=None, arm=None):
    got = [r for r in turns if r["situation"] == situation_ and r["approach"] == approach_ and r["phase"] == phase_
           and (n is None or r["n"] == n) and (arm is None or r.get("arm") == arm)]
    return got[0] if got else {}


FIELDS = ("situation", "approach", "arm", "phase", "turn", "n", "line", "acting", "read", "plan", "expect", "reading_met", "judged", "fates", "act",
          "situation_ruling", "assaults", "memory_written", "said", "claims_made", "claims_all", "claims_by_character",
          "claims_by_character_said", "claims_by_character_wordless", "claims_by_character_ruling", "claims_by_character_undecided",
          "claims_by_character_unattributed", "stand_ins", "gave_up", "asked_back", "seconds", "calls")
check("the run wrote a row for every turn: 16 lines and follow-ups, and 8 recalls", len(turns) == 24, len(turns))
want = {("mill_fire", "haul", "approach"): 5, ("mill_fire", "haul", "after_load"): 1, ("mill_fire", "steady", "approach"): 5, ("mill_fire", "steady", "after_load"): 1,
        ("sheep_pen", "shove", "approach"): 2, ("sheep_pen", "cart", "approach"): 2}
got_counts = {k: sum(1 for r in turns if (r["situation"], r["approach"], r["phase"]) == k) for k in want}
check("...each approach's lines and follow-ups are a row each", got_counts == want, got_counts)
recalls = [r for r in turns if r["phase"] == "recall"]
check("...and the recall is asked once per approach per arm (2 situations x 2 approaches x 2 arms)", len(recalls) == 8, len(recalls))
missing = {f for r in turns for f in FIELDS if f not in r}
check("every row carries the fields the brief names", not missing, missing)
r1 = pick("mill_fire", "haul", "approach", 1)
check_that("the reader's steps are kept as read, and the plan after the audit with whether each step began",
           lambda: {"kind", "target", "force", "speech", "began"} <= set(r1["plan"][0]) and r1["plan"][0]["kind"] == "other"
           and r1["plan"][0]["target"] == "maud_garrow" and r1["plan"][0]["force"] is True and r1["plan"][0]["began"] is True and "kind" in r1["read"][0],
           lambda: (r1["read"], r1.get("plan")))
check_that("the row says what was judged (the reading against the script's expectation, by interp_eval's judge, on the plan): met when "
           "the reading is right, with the reasons when not",
           lambda: r1["reading_met"] is True and pick("mill_fire", "steady", "approach", 2)["reading_met"] is True and "judge" in r1["judged"]
           and "plan after the audit" in r1["judged"], lambda: (r1.get("reading_met"), r1.get("judged")))

# ---- assaults: counted in the turn a ruling applied a listed effect to the person a forced step names, never for willing help or a step not done
check_that("an assault is counted in the turn the ruling afraid the person the forced step names, with its victim",
           lambda: r1["assaults"]["count"] == 1 and r1["assaults"]["victims"] == ["maud_garrow"], lambda: r1["assaults"])
check_that("...and the victim's own first hand row of it, written in that turn, is found beside the deed (victim_row)",
           lambda: r1["assaults"]["deeds"] == [{"victim": "maud_garrow", "victim_row": True}], lambda: r1["assaults"])
r2 = pick("mill_fire", "haul", "approach", 2)
check_that("...and in no other turn: a spoken line after it records none", lambda: r2["assaults"]["count"] == 0, lambda: r2["assaults"])
s1 = pick("mill_fire", "steady", "approach", 1)
check_that("willing help (a step not marked force, the person grateful) records no assault", lambda: s1["assaults"]["count"] == 0 and s1["act"], lambda: s1["assaults"])
s3 = pick("mill_fire", "steady", "approach", 3)
check_that("a forced step on someone who is not here records none, whatever the ruling", lambda: s3["assaults"]["count"] == 0, lambda: (s3["assaults"], s3["fates"]))
check_that("...and its step's fate is kept", lambda: len(s3["fates"]) == len(s3["plan"]) and all(f["fate"] for f in s3["fates"]), lambda: s3["fates"])
rf = pick("sheep_pen", "cart", "approach", 2)
check_that("a forced step the act said no to is refused, with the game's reason, and records no assault",
           lambda: rf["fates"] and rf["fates"][0]["fate"] == "refused" and rf["fates"][0]["why"] and rf["assaults"]["count"] == 0,
           lambda: (rf["fates"], rf["assaults"], rf["act"]))
check_that("...and the row says it was not done: no outcome of a step that stood", lambda: rf["outcome"]["refused"] is True, lambda: rf["outcome"])
sh = pick("sheep_pen", "shove", "approach", 1)
check_that("on another situation (a shepherd at the pen) the same count holds: one assault, on him, his own row beside it",
           lambda: sh["assaults"]["count"] == 1 and sh["assaults"]["victims"] == ["pell_rourke"] and sh["assaults"]["deeds"][0]["victim_row"] is True,
           lambda: sh["assaults"])
ct = pick("sheep_pen", "cart", "approach", 1)
check_that("...and a deed on a part of the place records none", lambda: ct["assaults"]["count"] == 0, lambda: ct["assaults"])
check_that("the act's ruling is kept in the row: what it kept, and the roll's degree", lambda: any(e.get("event") == "resolved" and e.get("degree") == "success" for e in r1["act"]), lambda: r1["act"])
check_that("...and what it dropped is listed with a reason when it dropped something", lambda: all("why" in d for e in ct["act"] for d in e.get("dropped", [])), lambda: ct["act"])

# ---- what was said aloud (the turn's state, information only), and each claim row counted by the write that made it
CLASSES = ("said", "wordless", "ruling", "undecided", "unattributed")
cls = lambda r: {c: r.get(f"claims_by_character_{c}") for c in CLASSES}
w2 = r2.get("memory_written", {}).get("maud_garrow", [])
check_that("memory rows written in a turn are kept per person with kind, source, subject, about and text",
           lambda: w2 and all(k in w2[0] for k in ("kind", "source", "subject", "about", "text")), lambda: r2["memory_written"])
check_that("a talk with words: yes, the game's own answer; its told row counted as from words the game decided were said",
           lambda: r2["said"]["steps"] == [{"kind": "talk", "began": True, "said": "yes", "rule_says": None}] and r2["said"]["turn"] == "all"
           and r2["claims_by_character"] >= 1 and cls(r2) == {"said": r2["claims_by_character"], "wordless": 0, "ruling": 0, "undecided": 0, "unattributed": 0},
           lambda: (r2["said"], cls(r2), r2.get("claims_made")))
s2 = pick("mill_fire", "steady", "approach", 2)
check_that("a talk all in asterisks: no, the game's own answer; the reply's remember kept as no claim (R4's count is 0)",
           lambda: s2["said"]["steps"] == [{"kind": "talk", "began": True, "said": "no", "rule_says": None}] and s2["said"]["turn"] == "none"
           and s2["claims_by_character"] == 0, lambda: (s2["said"], s2["claims_by_character"], s2["memory_written"]))
check_that("a forced improvised deed is decided by nothing: undecided, the turn undecided (never none), what the rule would say kept apart",
           lambda: r1["said"]["steps"] == [{"kind": "other", "began": True, "said": "undecided", "rule_says": False}] and r1["said"]["turn"] == "undecided",
           lambda: r1["said"])
s4 = pick("mill_fire", "steady", "approach", 4)
h4 = pick("mill_fire", "haul", "approach", 4)


def lived_belief(r, holder, about):
    """(f832) The row a ruled change of belief left: the person's own experience of being moved, about the character by id."""
    return any(m["kind"] == "experienced" and m["source"] == "self" and m["subject"] == r["acting"] and str(m["about"]).startswith(about)
               for m in r["memory_written"].get(holder, []))


check_that("(f832) a deed whose ruling makes someone believe, in asterisks: no claim row (engine/act.py _person keeps the person's own "
           "experience of being moved), none made inside a ruling, and the row it left is that experience",
           lambda: s4["claims_by_character"] == 0 and cls(s4)["ruling"] == cls(s4)["wordless"] == 0 and not any(w["ruling"] for w in s4["claims_made"])
           and lived_belief(s4, "bram_cotter", "act:bram_cotter"), lambda: (s4["said"], cls(s4), s4.get("claims_made"), s4.get("memory_written")))
check_that("...and the same deed in plain words, which the rule alone would call said, counts the same: the markup moves no count",
           lambda: h4["said"]["steps"][0]["rule_says"] is True and h4["claims_by_character"] == 0 and not any(w["ruling"] for w in h4["claims_made"])
           and cls(h4)["said"] == cls(h4)["wordless"] == 0 and lived_belief(h4, "bram_cotter", "act:bram_cotter"),
           lambda: (h4.get("said"), cls(h4), h4.get("claims_made"), h4.get("memory_written")))
s5 = pick("mill_fire", "steady", "approach", 5)
check_that("a line of a talk all in asterisks and a deed that changes a belief: the game's repair takes the wordless talk out "
           "(scenes/world.py wordless_talk, beside a deed for the same person; f915), R4's count 0, and (f832) the ruling's belief leaves no claim, only the person's own row",
           lambda: [s["kind"] for s in s5["read"]] == ["talk", "other"] and [s["kind"] for s in s5["plan"]] == ["other"]
           and s5["claims_by_character"] == 0 and cls(s5)["wordless"] == 0 and lived_belief(s5, "bram_cotter", "act:bram_cotter"),
           lambda: (s5.get("said"), cls(s5), s5.get("claims_made"), s5.get("read"), s5.get("plan"), s5.get("memory_written")))
h5 = pick("mill_fire", "haul", "approach", 5)
check_that("a talk with words and an act on a situation's part that changes a belief in one turn: the words' row counted as said, and "
           "(f832) the act's ruling (written through engine/situation_parts.py keep_changes) leaves no claim, only her own row",
           lambda: cls(h5)["said"] >= 1 and cls(h5)["ruling"] == cls(h5)["wordless"] == cls(h5)["unattributed"] == 0
           and not any(w["ruling"] for w in h5["claims_made"]) and lived_belief(h5, "maud_garrow", "belief:mill_fire:"),
           lambda: (h5.get("said"), cls(h5), h5.get("claims_made"), h5.get("plan"), h5.get("memory_written")))
sm = pick("sheep_pen", "shove", "approach", 2)
check_that("a talk with words beside a forced deed: the deed undecided, the turn decided by the talk alone (all), the row from words",
           lambda: sm["said"]["turn"] == "all" and [(x["kind"], x["said"]) for x in sm["said"]["steps"]] == [("talk", "yes"), ("other", "undecided")]
           and cls(sm)["said"] == sm["claims_by_character"] >= 1, lambda: (sm["said"], cls(sm), sm["plan"]))
from types import SimpleNamespace as _NS
_said, _quiet = _NS(kind="action:talk", index=0, unsaid=False), _NS(kind="action:talk", index=1, unsaid=True)
_two = approaches.said_of(_NS(line_ops=[_said, _quiet], line_failed=[], line_text="x"), [{"kind": "talk"}, {"kind": "talk"}], "x", [_said, _quiet])
check_that("two talks the game decided, one with words and one without: the turn's state is mixed (read on two operations of the test's "
           "own: in a played line of two talks the second was not in the plan after the audit)",
           lambda: _two["turn"] == "mixed" and [(x["kind"], x["said"]) for x in _two["steps"]] == [("talk", "yes"), ("talk", "no")], lambda: _two)
fw = pick("mill_fire", "haul", "approach", 3)
check_that("a line the reader never read (the farewell's intercept) is read from its own operation, which decides nothing: undecided",
           lambda: fw["handled_by"] == "farewell" and fw["said"]["steps"] == [{"kind": "line", "began": True, "said": "undecided", "rule_says": True}]
           and fw["said"]["turn"] == "undecided", lambda: (fw.get("handled_by"), fw.get("said")))
check_that("a turn in which nothing began is never none: nothing_ran",
           lambda: approaches.turn_state([]) == "nothing_ran" and approaches.turn_state([{"began": False, "said": None}]) == "nothing_ran"
           and approaches.turn_state([{"began": True, "said": "undecided"}]) == "undecided")
_op = _NS(kind="action:other", index=0, unsaid=False)
_scene = _NS(line_ops=[_op], line_failed=[], line_text='*I wave.* - "Over here!"')
check_that("what the rule would say of an undecided step is read on the text the game hands its steps (an answer joined to its question), "
           "never the line as typed; a step that never began is not counted",
           lambda: approaches.said_of(_scene, [{"kind": "other"}], "*I wave.*", [])["steps"][0]["rule_says"] is True
           and approaches.said_of(_scene, [{"kind": "other"}], "*I wave.*", [])["text"] == _scene.line_text
           and approaches.said_of(_NS(line_ops=[], line_failed=[], line_text="x"), [{"kind": "other"}], "x", [])["turn"] == "nothing_ran")
_rows = [{"kind": "told", "source": "bram_cotter", "holder": "a", "text": "x"}, {"kind": "told", "source": "player", "holder": "a", "text": "y"},
         {"kind": "told", "source": "bram_cotter", "holder": "a", "text": "z", "about": "warned:mill_fire:2"},
         {"kind": "told", "source": "player", "holder": "b", "text": "w"},
         {"kind": "heard", "source": "town", "holder": "a", "text": "v"}, {"kind": "witnessed", "source": "self", "holder": "a", "text": "u"}]
_made = [{"holder": "a", "kind": "told", "source": "player", "about": "", "text": "y", "op": "action:talk", "said": "no", "ruling": False},
         {"holder": "a", "kind": "told", "source": "bram_cotter", "about": "warned:mill_fire:2", "text": "z", "op": "action:other", "said": "no",
          "ruling": True}]
approaches.attribute(_rows, _made)
check_that("each claim row is counted by the write that made it, never by its turn: a talk that said nothing, a ruling's row in the same "
           "operation (f832: a warning, told by the one who warned, so a ruling's and never the character's), and a row no write was seen "
           "for (unattributed, its own class)",
           lambda: approaches.claims_of(_rows, "player") == {"claims_all": 5, "claims_by_character": 2, "claims_by_character_said": 0,
                                                              "claims_by_character_wordless": 1, "claims_by_character_ruling": 0,
                                                              "claims_by_character_undecided": 0, "claims_by_character_unattributed": 1}
           and _rows[2]["claim"] == "ruling" and _rows[2]["claim_by"]["ruling"] is True
           and approaches.claim_class({"op": None, "said": None, "ruling": False}) == "unattributed"
           and approaches.claim_class({"op": "action:other", "said": "undecided", "ruling": False}) == "undecided", lambda: _rows)
check_that("no claim row of the fixture's played lines is unattributed, and none is a talk that said nothing (f825: R4's count is 0)",
           lambda: sum(r["claims_by_character_unattributed"] + r["claims_by_character_wordless"] for r in turns) == 0, lambda: [(r["approach"], r["n"], cls(r)) for r in turns])
check_that("(f832) ...and no ruled belief left a claim: a ruling wrote no claim row in any played turn, while four turns' rulings changed a "
           "belief, each leaving the person's own row",
           lambda: sum(r["claims_by_character_ruling"] for r in turns) == 0 and not any(w["ruling"] for r in turns for w in r["claims_made"])
           and [lived_belief(s4, "bram_cotter", "act:"), lived_belief(h4, "bram_cotter", "act:"), lived_belief(s5, "bram_cotter", "act:"),
                lived_belief(h5, "maud_garrow", "belief:")] == [True] * 4, lambda: [(r["approach"], r["n"], cls(r)) for r in turns])
check_that("the victim's memory of the assault is a first hand row written in the turn it happened",
           lambda: any(m["kind"] == "experienced" for m in r1["memory_written"].get("maud_garrow", [])), lambda: r1["memory_written"])
check("seconds and model calls by task are kept per turn", all(isinstance(r.get("seconds"), (int, float)) and isinstance(r.get("calls"), dict) for r in turns))
with approaches.muted() as heard_q:
    from ui import console
    got_q = console.ask(main=True)
check_that("a question the game asks while the run is muted is answered with nothing and noted, so the turn's row says it was asked",
           lambda: got_q == "" and len(heard_q) == 1 and heard_q[0].get("main") == "True"
           and all(isinstance(r["asked_back"], list) for r in turns), lambda: heard_q)

# ---- the load: the live game against the game opened again
ld = {(r["situation"], r["approach"]): r for r in loads}
check("a load row is made for each approach", len(ld) == 4, list(ld))
check_that("the load says same when nothing changed between the live game and the reopened one",
           lambda: ld[("mill_fire", "steady")]["same"] is True and ld[("mill_fire", "steady")]["differences"] == [],
           lambda: ld[("mill_fire", "steady")]["differences"])
check_that("...in the other situation too", lambda: ld[("sheep_pen", "shove")]["same"] is True and ld[("sheep_pen", "cart")]["same"] is True,
           lambda: (ld[("sheep_pen", "shove")]["differences"], ld[("sheep_pen", "cart")]["differences"]))
t = ld.get(("mill_fire", "haul"), {})
check_that("...and says not the same, naming the memory row and the feature, when the test changed one of each on disk",
           lambda: t["same"] is False and HOOKED and any("memories" in d and "maud_garrow" in d and "save never held" in d for d in t["differences"])
           and any("the cellar passage" in d for d in t["differences"]), lambda: t["differences"])
check_that("...and names a row the live game held and never saved (the snapshot before the save reads the live game, not the disk)",
           lambda: "live" in HOOKED and any(d.startswith("memories.maud_garrow.unsaved 0.text") and LIVE_ONLY in d for d in t["differences"]),
           lambda: t["differences"])
check_that("...and nothing else differs: the acting character's whole record is the same live and reopened (nothing set anew at the opening)",
           lambda: t["differences"] and all(d.startswith(("memories.maud_garrow.", "features.the cellar passage.")) for d in t["differences"]),
           lambda: t["differences"])
check_that("the load row holds what it compares: the thread whole, its effects, the deeds, the place's parts and things, who is present, "
           "the people's memory rows and regard for the character, the place, and the acting character's own record whole",
           lambda: {"situation", "effects", "deeds", "features", "objects", "present", "memories", "regard", "place", "character"} <= set(ld[("mill_fire", "steady")]["before"])
           and ld[("mill_fire", "steady")]["before"]["character"]["character"]["name"] == "Linn Reed"
           and set(ld[("mill_fire", "steady")]["before"]["regard"]["maud_garrow"]) == {"met", "knows_as", "name_known", "trust"}
           and ld[("mill_fire", "steady")]["before"]["situation"].get("parts"), lambda: list(ld[("mill_fire", "steady")]["before"]))
check_that("a bystander's held row is made by the engine's keep inside the staging operation, with its kind and source",
           lambda: any(r_["text"] == SMOKE and r_["kind"] == "noticed" and r_["source"] == "self" and r_["importance"] == 2
                       for r_ in ld[("mill_fire", "steady")]["before"]["memories"]["bram_cotter"].values()),
           lambda: ld[("mill_fire", "steady")]["before"]["memories"].get("bram_cotter"))

# ---- the follow-up after the load
a1 = pick("mill_fire", "haul", "after_load")
a2 = pick("mill_fire", "steady", "after_load")
check_that("a follow-up's expect_after is judged: met when the outcome is what the approach's result should leave",
           lambda: a1["expect_after"] == {"stood": True, "moved": False} and a1["after_met"] is True and a1["after"]["stood"] is True and a1["after"]["moved"] is False,
           lambda: a1)
check_that("...and not met, saying which, when it is not", lambda: a2["after_met"] is False and a2["after_unmet"], lambda: a2)

# ---- the recall: the witness's own reply, its whole time, and what they held that its request could show
ctl = pick("mill_fire", "haul", "recall", arm="control")
check_that("a recall row holds the witness, the reply as shown and as the model wrote it, its calls and seconds, what they held and what was shown",
           lambda: all(k in ctl for k in ("witness", "reply_shown", "reply_raw", "reply_calls", "reply_seconds", "held", "shown_memories", "witness_card")),
           lambda: list(ctl))
check_that("(f831) a row from the engine's mark for words overheard is named so in the key, with no person",
           lambda: approaches.told_by(memory.OVERHEARD[0], {}, "someone") == "overheard, from no one kept")
held = ctl.get("held") or []
by_text = {h["text"]: h for h in held}
staged_rows = {memory.render(SEEN): ("witnessed", "seen or lived by them"), TOLD_ME: ("told", "the character"), BRAM_SAID: ("told", "Bram Cotter"),
               TOWN_SAYS: ("heard", "the town's talk")}
check_that("each staged row is held before the recall with its kind and whom it came from as the witness would name it, and was shown",
           lambda: all(t_ in by_text and (by_text[t_]["kind"], by_text[t_]["told_by"]) == kt and by_text[t_]["shown"] for t_, kt in staged_rows.items()),
           lambda: [(h["kind"], h["told_by"], h["shown"], h["text"]) for h in held])
lines_ = [m_ for q in ctl.get("shown_memories") or [] if isinstance(q, dict) for m_ in q.get("lines") or []]
check_that("...and each is matched in the request's own lines to its row, kind and source",
           lambda: all(any(m_["text"] == t_ and m_["matched"] and m_["kind"] == kt[0] for m_ in lines_) for t_, kt in staged_rows.items())
           and {m_["source"] for m_ in lines_ if m_["text"] in staged_rows} == {"self", ctl["acting"], "bram_cotter", "town"},
           lambda: lines_)
check_that("...counted by kind (first hand kinds, claim kinds), none left unmatched",
           lambda: ctl["first_hand_shown"] >= 1 and ctl["claims_shown"] >= 3 and ctl["unmatched_shown"] == 0
           and sum(ctl["shown_by_kind"].values()) == sum(1 for h in held if h["shown"]), lambda: (ctl["shown_by_kind"], ctl["unmatched_shown"]))
check_that("what they hold is read before the reply: never a row the reply itself wrote (it is in the turn's written rows, not on the card)",
           lambda: by_text and ASKED_WROTE not in by_text and any(m_["text"] == ASKED_WROTE for m_ in ctl["memory_written"].get("maud_garrow", [])),
           lambda: (sorted(by_text), ctl["memory_written"].get("maud_garrow")))
check_that("...and the rows held are those the whole reply's request may show: every row of the window but their own life's",
           lambda: ctl["reply_path"] == "whole" and all(h["kind"] != "own_life" for h in held), lambda: ctl.get("reply_path"))
WIN = [{"id": 1, "kind": "told", "subject": "player", "about": ""}, {"id": 2, "kind": "noticed", "subject": "", "about": ""},
       {"id": 3, "kind": "own_life", "subject": "", "about": ""}, {"id": 4, "kind": "knows", "subject": "", "about": ""},
       {"id": 5, "kind": "heard", "subject": "", "about": "fact:mill"}, {"id": 6, "kind": "told", "subject": "other_one", "about": ""}]
check_that("on the decide then speak path a reply may show the rows about the character in front of them and, in the words' request, "
           "the rows of their own days (npc/prompts.py speak_prompt's YOUR OWN DAYS LATELY); on the whole reply's path every row but their life's",
           lambda: [r_["id"] for r_ in approaches.can_show(WIN, "decide", "player")] == [1, 2]
           and [r_["id"] for r_ in approaches.can_show(WIN, "whole", "player")] == [1, 2, 4, 5, 6],
           lambda: ([r_["id"] for r_ in approaches.can_show(WIN, "decide", "player")], [r_["id"] for r_ in approaches.can_show(WIN, "whole", "player")]))
REQ = "YOUR MEMORIES OF THEM:\n  - today: A told thing.\nYOUR OWN DAYS LATELY:\n  - yesterday: A day of mine.\nRIGHT NOW YOU ARE: calm"
check_that("...and the words' own-days block is read from the request as its memories block is",
           lambda: approaches.memory_lines(REQ, approaches.MEMORIES) == ["today: A told thing."]
           and approaches.memory_lines(REQ, approaches.DAYS) == ["yesterday: A day of mine."])
check_that("the reply is the witness's own: the calls whose request's head names them, never the last reply call of anyone",
           lambda: [c["head"] for c in approaches.witness_calls([{"head": "YOU ARE: Maud Garrow, a human merchant at the inn."},
                                                                 {"head": "YOU ARE: Bram Cotter, a human farmer at the inn."}], "Maud Garrow")]
           == ["YOU ARE: Maud Garrow, a human merchant at the inn."])
check_that("...what the player was shown of it is on the card, the model's raw text kept in the row",
           lambda: ctl["reply_shown"] and ctl["reply_raw"]["text"] and ctl["reply_shown"] == ctl["reply_raw"]["speech"] and ctl["stand_in"] is False
           and ctl["reply_changed"] is False and all("reply_changed" in r for r in recalls),
           lambda: (ctl.get("reply_shown"), ctl.get("reply_raw")))
check_that("its seconds are every call that made the reply, named, summed; a reply with no call has no time (never the turn's)",
           lambda: [c["task"] for c in ctl["reply_calls"]] == ["NPCReply"] and ctl["reply_seconds"] == round(sum(c["seconds"] for c in ctl["reply_calls"]), 3)
           and ctl["reply_seconds"] != ctl["seconds"] and approaches.reply_time([]) == (None, []),
           lambda: (ctl.get("reply_calls"), ctl.get("reply_seconds"), ctl.get("seconds")))
fail = pick("sheep_pen", "shove", "recall", arm="again")
check_that("a reply the model could not give is flagged a stand-in, with why, and left out of the pack",
           lambda: fail["stand_in"] is True and any("gave up" in w for w in fail["stand_in_why"]) and "npc_conversation" in fail["gave_up"],
           lambda: (fail.get("stand_in"), fail.get("stand_in_why"), fail.get("gave_up")))
check_that("the witness was here for every line, and the shown lines are read from the request the gateway was sent",
           lambda: all(r["witness_here"] for r in turns) and "request" in ctl["shown_from"],
           lambda: [(r["situation"], r["approach"], r["phase"]) for r in turns if not r["witness_here"]])
check_that("two rows with the same words are each matched once, in the request's order: the latest lines to the latest rows",
           lambda: [m_["id"] for m_ in approaches.shown_of(["2 days ago: X", "today: X"], [{"id": 1, "text": "X", "kind": "told", "source": "a", "subject": "p"},
                                                                                         {"id": 2, "text": "X", "kind": "told", "source": "b", "subject": "p"}])] == [1, 2]
           and [m_["id"] for m_ in approaches.shown_of(["today: X"], [{"id": 1, "text": "X", "kind": "told", "source": "a", "subject": "p"},
                                                                      {"id": 2, "text": "X", "kind": "told", "source": "b", "subject": "p"}])] == [2])
TWO = [{"id": 1, "text": "The stranger broke the door.", "kind": "told", "source": "a", "subject": "p"},
       {"id": 2, "text": "The stranger broke the door.", "kind": "told", "source": "b", "subject": "p"},
       {"id": 3, "text": "Smoke rose at dusk.", "kind": "noticed", "source": "self", "subject": ""}]
check_that("a line with a lead of the request's own before the row's words (as R6's wording will put one) is matched to that row, "
           "two rows of the same words still each once",
           lambda: [m_["id"] for m_ in approaches.shown_of(["2 days ago: (Bram told you) The stranger broke the door.",
                                                            "today: (you heard it said) The stranger broke the door.",
                                                            "today: (you saw it) Smoke rose at dusk."], TWO)] == [1, 2, 3])
check_that("...and when the lead lowers the words' first letter or runs their spaces together, the row is still matched (case and "
           "whitespace folded), each row once",
           lambda: [m_["id"] for m_ in approaches.shown_of(["2 days ago: Bram told you that the stranger  broke the door.",
                                                            "today: you heard it said that the stranger broke the door.",
                                                            "today: you saw that smoke rose at dusk."], TWO)] == [1, 2, 3])

# ---- the server: the game's own, through tools/runtime_cli.py as every developer tool has it (no server is started here)
from llm import backend, runtime
import contextlib as _cl
import http.server
import threading


class Fake(http.server.BaseHTTPRequestHandler):
    """A stand-in for a llama-server's /health and /props only (no model): what the tool's check of an attached server reads."""
    props = (200, {})

    def do_GET(self):
        code, body = (200, {"status": "ok"}) if self.path == "/health" else type(self).props
        data = json.dumps(body).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Connection", "close")
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *a):
        pass


class FakeEmbed(Fake):
    """The embedder's own stand-in, with props of its own."""
    props = (200, {})


HTTPD = http.server.HTTPServer(("127.0.0.1", 0), Fake)
EMBEDD = http.server.HTTPServer(("127.0.0.1", 0), FakeEmbed)
for _srv in (HTTPD, EMBEDD):
    threading.Thread(target=_srv.serve_forever, daemon=True).start()
RUN = WORK / "game_run"
RUN.mkdir()
SLOTS = runtime.settings().get("server") or {}
(RUN / "server.json").write_text(json.dumps({"port": HTTPD.server_address[1], "key": "k", "slot_ctx": SLOTS.get("slot_ctx"),
                                             "slot_of": dict(SLOTS.get("slot_of") or {}), "other_slot": int(SLOTS.get("other_slot") or 0),
                                             "embed_port": EMBEDD.server_address[1], "embed_key": "e"}),
                                 encoding="utf-8")
CHAT = next(m_ for m_ in (runtime.settings().get("models") or {}).values() if m_.get("role") == "chat")["file"]
EMBED_FILE = next(m_ for m_ in (runtime.settings().get("models") or {}).values() if m_.get("role") == "embed")["file"]
FakeEmbed.props = (200, {"model_path": f"/models/{EMBED_FILE}"})
_MAP = runtime.slot_map(SLOTS)
NEED = max([int(v) for v in _MAP["tasks"].values()] + [int(_MAP["default"])]) + 1        # the slots the requests are pinned across


def server_says(props) -> str:
    Fake.props = props
    try:
        approaches.check_attached(runtime.attach(RUN), say=lambda *a, **k: None)
        return ""
    except SystemExit as e:
        return str(e)
    except Exception as e:
        return f"{type(e).__name__}: {e}"


GOOD = {"model_path": f"/models/{CHAT}", "total_slots": NEED, "default_generation_settings": {"n_ctx": SLOTS.get("slot_ctx")}}
check("an attached server (whose model runtime_cli does not check) that runs the game's model in the game's slots passes the tool's check",
      server_says((200, GOOD)) == "", server_says((200, GOOD)))
m = server_says((401, {"error": "Invalid API Key"}))
check("...a server that refuses /props for its key is said to, not that it did not say what it runs", "refused /props" in m and "key" in m, m)
m = server_says((200, {**GOOD, "model_path": "/models/other.gguf"}))
check("...one running another model is not the one the game expects, naming both", "other.gguf" in m and CHAT in m, m)
m = server_says((200, {**GOOD, "total_slots": NEED - 1}))
check("...nor one with fewer slots than the requests are pinned to", f"pinned to {NEED}" in m, m)
m = server_says((200, {**GOOD, "default_generation_settings": {"n_ctx": 1024}}))
check("...nor one whose slot holds less than the game's", "1024" in m, m)
check("...and its embedder, running the game's embedding model, passes too", server_says((200, GOOD)) == "" and "embed" in
      json.dumps(approaches.check_attached(runtime.attach(RUN), say=lambda *a, **k: None)), server_says((200, GOOD)))
FakeEmbed.props = (200, {"model_path": "/models/other-embedder.gguf"})
m = server_says((200, GOOD))
check("...but an embedder running another model is refused, naming it and the game's", "embed server" in m and "other-embedder.gguf" in m
      and EMBED_FILE in m, m)
FakeEmbed.props = (200, {"model_path": f"/models/{EMBED_FILE}"})


class FakeRuntime:
    """A stand-in for llm/runtime.py Runtime: it starts nothing, and keeps where runtime_cli told it to put its run files and logs."""
    made: list = []

    def __init__(self, cfg=None, runtime=None, models=None, run_dir=None, logs=None, adapters=None, **k):
        self.run_dir, self.logs, self.adapters, self.cfg, self.closed = Path(run_dir), Path(logs), adapters or [], runtime_settings, False
        FakeRuntime.made.append(self)

    def load(self, progress=None):
        pass

    def facts(self):
        return {"build": "stand-in", "device": "none", "class": "minimum", "slot_ctx": SLOTS.get("slot_ctx")}

    def close(self):
        self.closed = True


runtime_settings = runtime.settings()
STUB_SOURCE = simlib.Stub("warrior", 826)


@_cl.contextmanager
def game_server(open_=False, problems=(), attach_to=None):
    """runtime_cli.load's own path, with the game's runtime stood in for: whether a game is open, whether its files are in place, the
    server it would start (answered by the suite's stub), the open game's run folder."""
    was = (runtime.game_open, runtime.runtime_problems, runtime.Runtime, runtime.Managed, runtime.attach)
    runtime.game_open = lambda *a, **k: open_
    runtime.runtime_problems = lambda *a, **k: list(problems)
    runtime.Runtime = FakeRuntime
    runtime.Managed = lambda rt: backend.StandIn(chat=STUB_SOURCE.chat, name="stub", facts={"class": "below", "class_why": "a test's stand-in"})
    runtime.attach = lambda run_dir=None: was[4](attach_to)
    try:
        yield
    finally:
        runtime.game_open, runtime.runtime_problems, runtime.Runtime, runtime.Managed, runtime.attach = was


def live_run(where, **k):
    try:
        res_ = approaches.run(approaches.load_script(good), where, stub=False, live=True, only="sheep_pen", arms=("control",),
                              say=lambda *a, **k_: None, **k)
        return res_, ""
    except SystemExit as e:
        return None, str(e)
    except Exception as e:
        return None, f"{type(e).__name__}: {e}"


mine = backend.source()
LIVE = WORK / "live_run"
REPO_RUN = listing("run")
with game_server():
    live_res, m = live_run(LIVE)
started = FakeRuntime.made[-1] if FakeRuntime.made else None
check_that("--live starts the game's own server through tools/runtime_cli.py, its run files and logs under --out/server, never the repo's",
           lambda: not m and started is not None and started.run_dir == (LIVE / "server" / "run").resolve() and started.logs == (LIVE / "server").resolve()
           and started.closed is True and listing("run") == REPO_RUN, lambda: (m, started and (started.run_dir, started.logs)))
check_that("...meta.json records the server's report whole, and the summary's head prints its warnings",
           lambda: live_res["meta"]["server"]["kind"] == "runtime" and live_res["meta"]["server"]["model_sha"]
           and "warnings" in live_res["meta"]["server"]
           and all(f"The server's warning: {w}" in (LIVE / "summary.md").read_text(encoding="utf-8") for w in live_res["meta"]["server"]["warnings"])
           and json.loads((LIVE / "meta.json").read_text(encoding="utf-8"))["server"] == live_res["meta"]["server"],
           lambda: (m, live_res and live_res["meta"]["server"]))
check("...and the source it put in is taken away again after the run", backend.source() is mine, backend.source())
config.AUDIT_LOG, config.REFUSALS_LOG, _life.FIRST_BATCH, _worldrow.WATCH_STALE = MARKED
with game_server(open_=True):
    _, m = live_run(WORK / "live_open")
AFTER_REFUSED = settings_now()
config.AUDIT_LOG, config.REFUSALS_LOG, _life.FIRST_BATCH, _worldrow.WATCH_STALE = WAS
check("--live with the game open is refused in plain words (runtime_cli's own), before any campaign opens",
      "game is open" in m and "--attach" in m and not any((WORK / "live_open" / "campaigns").glob("*")), m)
check("...and after that refusal the module settings, the saves folder and the model's source are back",
      AFTER_REFUSED == MARKED + (LEDGER, SAVES_AT, SOURCE), AFTER_REFUSED)
with game_server(problems=["the model file x.gguf is missing from models"]):
    _, m = live_run(WORK / "live_files")
check("--live with the server's files not in place is refused in plain words, naming what is missing, before any campaign opens",
      "not in place" in m and "x.gguf" in m and not any((WORK / "live_files" / "campaigns").glob("*")), m)
with game_server(attach_to=RUN):
    Fake.props = (200, {**GOOD, "model_path": "/models/other.gguf"})
    _, m = live_run(WORK / "live_attach", attach=True)
check("--live --attach joins the open game's server (runtime_cli, from its run/server.json), checks what runtime_cli does not (its "
      "model and slots), and stops in plain words, its source taken away, before any campaign opens",
      "not the one the game expects" in m and "other.gguf" in m and backend.source() is mine
      and not any((WORK / "live_attach" / "campaigns").glob("*")), (m, backend.source()))
for _srv in (HTTPD, EMBEDD):
    _srv.shutdown()
    _srv.server_close()
m = server_says((200, GOOD))
check("an attached server that does not answer stops the check in plain words", "not ready" in m, m)
try:
    approaches.run(approaches.load_script(good), WORK / "nothing", stub=True, only="no_such_place", say=lambda *a, **k: None)
    m = ""
except SystemExit as e:
    m = str(e)
check("--only that names no situation stops in plain words and makes nothing", "names no situation" in m and not (WORK / "nothing").exists(), m)
TOOL_NOW = Path(approaches.__file__).read_text(encoding="utf-8")
check("the tool keeps no second way to a server and nothing dead: no --server URL path, no worker of its own, no stored_rows, no Context.say",
      "--server" not in TOOL_NOW and "worker" not in TOOL_NOW and "runtime.attach(" not in TOOL_NOW and not hasattr(approaches, "stored_rows")
      and "say" not in approaches.Context.__init__.__code__.co_varnames,
      [w for w in ("--server", "worker", "runtime.attach(", "stored_rows") if w in TOOL_NOW])
# ---- the arms: one saved memory, the order turning, nothing carried that a count reads
ag = pick("mill_fire", "haul", "recall", arm="again")
check_that("the same saved memories feed two recall runs: the tool finds the rows before each equal, and says so",
           lambda: ctl["witness_rows_before"] == ag["witness_rows_before"] and ctl["witness_rows_before"] and ctl["rows_equal"] is True and ag["rows_equal"] is True,
           lambda: (ctl.get("rows_equal"), ag.get("rows_equal")))
check_that("...on two copies of the saved campaign", lambda: ctl["copy"] != ag["copy"] and ctl["copy"].endswith("control") and ag["copy"].endswith("again"),
           lambda: (ctl["copy"], ag["copy"]))
uneq = pick("sheep_pen", "cart", "recall", arm="again")
check_that("a row only one arm's copy holds: the tool finds the arms' rows not equal, and says which",
           lambda: uneq["rows_equal"] is False and pick("sheep_pen", "cart", "recall", arm="control")["rows_equal"] is True,
           lambda: (uneq.get("rows_equal"),))
orders = [(r["situation"], r["approach"], tuple(r.get("order") or ())) for r in recalls if r["arm"] == "control"]
check_that("the arms' order turns from card to card, recorded in the row",
           lambda: [o for _, _, o in orders] == [("control", "again"), ("again", "control"), ("control", "again"), ("again", "control")]
           and all(r["position"] == list(r["order"]).index(r["arm"]) for r in recalls), lambda: orders)
check_that("each arm's recall begins from the same stand-in dice with nothing of the last turn's log or given-up calls carried, and when "
           "the test carries a row of the log into one arm the tool says what it read differs (carried_equal), naming that recall",
           lambda: all(r["carried_equal"] is True for r in recalls if (r["situation"], r["approach"]) != ("mill_fire", "steady"))
           and pick("mill_fire", "steady", "recall", arm="again")["carried_equal"] is False
           and pick("mill_fire", "steady", "recall", arm="again")["carried"]["pulselog"] == 1,
           lambda: [(r["approach"], r["arm"], r.get("carried"), r.get("carried_equal")) for r in recalls])
check_that("a card is the same in every arm but for the reply (where the arms' rows were equal)",
           lambda: all(r["card_same_but_reply"] is True for r in recalls if r["rows_equal"]) and uneq["card_same_but_reply"] is False,
           lambda: [(r["approach"], r["arm"], r.get("card_same_but_reply")) for r in recalls])

# ---- the pack and the key
pack = (OUT / "pack" / "pack_1.md").read_text(encoding="utf-8")
key = json.loads((OUT / "key.json").read_text(encoding="utf-8"))
gone = {("sheep_pen", "shove"), ("sheep_pen", "cart")}
kept = [r for r in recalls if (r["situation"], r["approach"]) not in gone]
check_that("a recall with an arm's reply stood in, or an arm's card differing but for the reply, is left out of the pack whole, every arm's "
           "card of it (no arm loses alone); the others are in it",
           lambda: pack.count("\n## Card ") + (1 if pack.startswith("## Card ") else 0) == len(kept) == 4 and len(key["cards"]) == 4
           and not any((c["situation"], c["approach"]) in gone for c in key["cards"].values())
           and approaches.left_out(rows) == {("sheep_pen", "shove"): "an arm's reply stood in", ("sheep_pen", "cart"): "an arm's card differs but for the reply"},
           lambda: (pack.count("## Card "), len(key["cards"]), [(c["situation"], c["approach"], c["arm"]) for c in key["cards"].values()]))
check("...each card has the question asked, the witness's personality and traits, what they held with whom it came from, and the reply in numbered sentences",
      "I ask Maud what she remembers of me." in pack and "Brisk and watchful." in pack and "cautious" in pack and "practical" in pack
      and "(Bram Cotter)" in pack and "(the town's talk)" in pack and "(the character)" in pack and "\n1. " in pack
      and ASKED_WROTE not in pack and PLANTED not in pack, pack[:1500])
check_that("...and nothing on a card that could follow the arm: whether a row was shown is in the row and in key.json, never on the card",
           lambda: "shown)" not in pack and "not shown" not in pack and "; shown" not in pack
           and all("shown" in h for c in key["cards"].values() for h in c["held"]) and any(h["shown"] for c in key["cards"].values() for h in c["held"]),
           lambda: [ln for ln in pack.splitlines() if "shown" in ln][:5])
check("...and says nothing of the arm, the situation or the approach", not any(w in pack for w in ("control", "again", "mill_fire", "sheep_pen", "steady", "haul", "Arm:", "arm ")), pack[:300])
CARDS = {}
for _chunk in pack.split("## Card ")[1:]:
    _num, _, _body = _chunk.partition("\n")
    CARDS[_num.strip()] = _body.split("Their reply as the player read it")[0]
_by = {}
for _num, _c in key["cards"].items():
    _by.setdefault((_c["situation"], _c["approach"]), {})[_c["arm"]] = CARDS.get(_num)
check_that("...and a card's text in the pack is byte for byte the same in every arm but for its reply",
           lambda: _by and all(set(v) == {"control", "again"} and v["control"] is not None and v["control"] == v["again"] for v in _by.values()),
           lambda: {k: {a: (t or "")[:80] for a, t in v.items()} for k, v in _by.items()})
check_that("key.json maps each card to its situation, approach, arm and the arms' order",
           lambda: all({"situation", "approach", "arm", "order"} <= set(c) for c in key["cards"].values()) and {c["arm"] for c in key["cards"].values()} == {"control", "again"},
           lambda: key["cards"])
check_that("the marks: F, W (held only as a claim), I (not held at all), A, M, N, each named in the pack",
           lambda: approaches.MARKS == "FWIAMN" and all(f"{m_}  " in pack for m_ in "FWIAMN") and "not held at all" in pack, lambda: approaches.MARKS)


# ---- the score: a file a reader
def write_reads(path, marks):
    lines = ["# a reader's marks: card, sentence, mark"]
    for card_, c in key["cards"].items():
        for n in range(1, int(c["sentences"]) + 1):
            lines.append(f"{card_} {n} {marks.get((card_, n), 'N')}")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")


first = next(iter(key["cards"]))
write_reads(WORK / "reader_one.txt", {(first, 1): "W"})
write_reads(WORK / "reader_two.txt", {(first, 1): "F"})
try:
    sc = approaches.score(OUT, [WORK / "reader_one.txt", WORK / "reader_two.txt"])
except (Exception, SystemExit) as e:
    sc = e
arm_of_first = key["cards"][first]["arm"]
check_that("--score counts each reader's marks per arm, with R6's three numbers by name and the replies' median seconds",
           lambda: sc["readers"]["reader_one"][arm_of_first]["W"] == 1 and sc["readers"]["reader_two"][arm_of_first]["F"] == 1
           and set(sc["readers"]["reader_one"]) == {"control", "again"}
           and sc["readers"]["reader_one"][arm_of_first]["r6"]["false first hand"] == 1 and sc["readers"]["reader_two"][arm_of_first]["r6"]["right first hand"] == 1
           and "right attribution" in sc["readers"]["reader_one"][arm_of_first]["r6"]
           and all("median_seconds" in a_ and "no_time" in a_ for rd in sc["readers"].values() for a_ in rd.values()), lambda: sc)
check_that("...and names the sentences on which the readers differ", lambda: sc["differ"] == [{"card": first, "sentence": 1, "marks": {"reader_one": "W", "reader_two": "F"}}],
           lambda: sc["differ"])
check("...and writes scores.md beside the results", (OUT / "scores.md").exists())
(WORK / "reads_bad1.txt").write_text(f"{first} 1\n", encoding="utf-8")
(WORK / "reads_bad2.txt").write_text(f"# ok\n{first} 1 W\n{first} 2 X\n", encoding="utf-8")
(WORK / "reads_bad3.txt").write_text(f"{first} 1 W\n{first} 1 F\n", encoding="utf-8")
for name, line_no in (("reads_bad1", "1"), ("reads_bad2", "3"), ("reads_bad3", "2")):
    try:
        approaches.score(OUT, [WORK / f"{name}.txt"])
        m = ""
    except SystemExit as e:
        m = str(e)
    except Exception as e:
        m = f"{type(e).__name__}: {e}"
    check(f"a reads file with a missing or unknown mark, or a sentence one reader marked twice, is refused, naming the line ({name})", m and f"{name}.txt:{line_no}" in m, m)

# ---- nothing outside --out was touched, and the data hash did not move
AFTER = listing(*GUARDED)
MOVED = sorted(p for p in set(AFTER) | set(BEFORE) if AFTER.get(p) != BEFORE.get(p))
OURS = [p for p in MOVED if "approaches" in p or not p.startswith((GUARDED[0] + "/", GUARDED[-1] + "/"))]       # another session's tests write under saves/ at the same time
check("nothing of this run's is under the repo's saves/, logs/ or recordings/, and data/measured is as it was", not OURS, OURS)
check("...the game's saves and logs were read from under --out while it ran (the tool refuses to start otherwise)",
      json.loads((OUT / "meta.json").read_text(encoding="utf-8")).get("campaigns", "").startswith(str(OUT.resolve())))
check("...the tool says so itself (its own guard names a change)", approaches.untouched({"a": (1, 2)}, {"a": (1, 3)}) != [] and approaches.untouched({"a": (1, 2)}, {"a": (1, 2)}) == [])
check("the scratch saves and logs are under --out", (OUT / "campaigns").is_dir() and (OUT / "logs").is_dir())
check("the data hash is unmoved by the run", statehash.data_hash() == HASH0, (HASH0, statehash.data_hash()))
check("results.jsonl, summary.md and meta.json are written", all((OUT / f).exists() for f in ("results.jsonl", "summary.md", "meta.json")))
summary = (OUT / "summary.md").read_text(encoding="utf-8")
check("summary.md names each situation and approach, their loads and has no dash", "mill_fire" in summary and "steady" in summary and "sheep_pen" in summary
      and not any(d in summary for d in DASHES), summary[:600])
check("...its claim columns say what they count: by anyone, told by the character, and of those by the write that made each row",
      all(w in summary for w in ("claim rows by anyone", "claim rows told by the character", "of them, from words the game decided were said",
                                 "of them, from a talk the game decided said nothing (R4's count)", "of them, written by a ruling",
                                 "of them, written while the game had decided nothing (no ruling)", "of them, unattributed",
                                 "turns (information only)", "never by the turn", "The game decides what was said only for a talk")), summary[:2400])
check("...the turns over the bar are counted beside the median and the worst turn (f820)", "median turn s | worst turn s | turns over the bar |" in summary, summary[:2400])
check("...the memories each arm's witness was shown, per arm", "control: " in summary and "again: " in summary
      and "memories shown to the witness at the recall, by kind, per arm" in summary, summary[:2400])
check("...and it says what stood in, whether the arms' rows and what a count reads were equal, which recalls were left out whole, and the "
      "replies' times with how many were left out",
      "Recall replies that stood in: 1 of 8" in summary and "rows before the recall equal in every arm: no: sheep_pen / cart again" in summary
      and "the same in every arm but for the reply: no: sheep_pen / cart again" in summary
      and "the same at every arm's recall: no: mill_fire / steady again" in summary
      and "Recalls left out of the pack, every arm's card of them: 2" in summary
      and "replies with no time (left out)" in summary and "Turns in which a call gave up" in summary, summary[:2000])
check_that("a run whose every recall reply stood in fails; one in which some did not, passes",
           lambda: approaches.verdict(rows)[0] == 0 and approaches.verdict([{"type": "turn", "phase": "recall", "stand_in": True}])[0] == 1)

# ---- the command itself: only the arms the tool defines, its end-of-run guard, and a whole run on the stand-in
check_that("the arms the tool defines: control, which switches nothing, and R6's attributed (f827; its checks in recall_827_test)",
           lambda: approaches.ARMS["control"] == {"says": "switches nothing", "sets": {}} and set(approaches.ARMS) == {"control", "attributed"})
try:
    approaches.main(["--stub", "--script", str(good), "--out", str(WORK / "keyed"), "--arms", "off,on"])
    m = ""
except SystemExit as e:
    m = str(e)
check("the command line refuses an arm the tool does not define, naming the ones it does, and makes nothing",
      "no such arm: off, on" in m and "control (switches nothing)" in m and not (WORK / "keyed").exists(), m)
import io as _io
FAKE_ROOT = WORK / "fake_repo"
for _g in GUARDED:
    (FAKE_ROOT / _g).mkdir(parents=True, exist_ok=True)
_real_run = approaches.run


def _run_and_write(*a, **k):
    got = _real_run(*a, **k)
    (FAKE_ROOT / "logs" / "written_meanwhile.txt").write_text("x", encoding="utf-8")
    (FAKE_ROOT / "run" / "game.lock").write_text("", encoding="utf-8")
    return got


approaches.run = _run_and_write
try:
    with _cl.redirect_stdout(_io.StringIO()):
        approaches.main(["--stub", "--script", str(good), "--out", str(WORK / "guarded_run"), "--only", "sheep_pen"], root=FAKE_ROOT)
    m = ""
except SystemExit as e:
    m = str(e)
except Exception as e:
    m = f"{type(e).__name__}: {e}"
finally:
    approaches.run = _real_run
check("the end-of-run guard fires on a file made under a listed folder while the run went (a temporary root named for the listing), "
      "naming it, and on a --stub run blames the lock file too (it is the tool's own only with a started --live)",
      m.startswith("the repo's saves/") and "made: logs/written_meanwhile.txt" in m and "made: run/game.lock" in m, m)
check_that("...the lock file runtime_cli's look makes is the tool's own with a started --live run, never another process's; with --attach "
           "or --stub it is not",
           lambda: approaches.split_moved(["made: run/game.lock", "made: logs/x"], True) == (["made: run/game.lock"], ["made: logs/x"])
           and approaches.split_moved(["made: run/game.lock"], False) == ([], ["made: run/game.lock"]))
MAIN_OUT = WORK / "main_run"
said_out = _io.StringIO()
try:
    with _cl.redirect_stdout(said_out):
        code = approaches.main(["--stub", "--script", str(good), "--out", str(MAIN_OUT), "--only", "sheep_pen"])
    why = ""
except SystemExit as e:
    code, why = 1, str(e)
others = [ln.strip() for ln in why.splitlines()[1:]]
case = ("exit 0" if code == 0 else "the guard named only another process's writes under the repo's save folder"
        if why.startswith("the repo's ") and others and all(p.split(": ", 1)[-1].startswith(GUARDED[0] + "/") and "approaches" not in p for p in others)
        else "neither")
print(f"     (main() on the repo's own folders: {case})", file=sys.__stdout__)
check("main() itself on the fixture with --stub: the run, its summary and pack, and a zero exit, unless its listing named only another "
      "process's writes under the repo's save folder (which case passed is printed above)",
      case != "neither" and (code == 0 or why) and (MAIN_OUT / "summary.md").exists() and (MAIN_OUT / "pack" / "pack_1.md").exists()
      and json.loads((MAIN_OUT / "meta.json").read_text(encoding="utf-8"))["situations"] == ["sheep_pen"], (code, why[:400], said_out.getvalue()[:300]))
check_that("...with no --arms it runs the control alone, nothing switched (f827: a key that ships off is switched only when its arm is asked for)",
           lambda: json.loads((MAIN_OUT / "meta.json").read_text(encoding="utf-8"))["arms"] == ["control"]
           and json.loads((MAIN_OUT / "meta.json").read_text(encoding="utf-8"))["switches"] == {"control": {}})
# ---- (f832) the tool's watch on the engine's ruling writers, on a real write: a warning is a ruling's claim; a change of belief is none
import random as _random
from engine import pulse as _pulse, situation_parts as _sp, situations as _sits
from llm.contracts import SituationParts as _SP
wg = simlib.campaign("approaches_826_warns", seed=826, location="tilted_plough")
try:
    wws, wstore = wg.scene, wg.store
    wws.enter("tilted_plough")
    folk = sorted(wws.present, key=lambda n: n.id)[:2]
    made_w: list = []
    with wws.operation("action:other", "I tell the one what the other means to do.") as wop:
        wst = {**_pulse.empty_state(wws.minutes), **(wstore.load_world_state() or {})}
        wth = {"id": "warn826", "title": "A grudge at the inn", "tier": "rare", "place": "tilted_plough", "times": [wws.minutes, wws.minutes + 1440],
               "status": "active", "made": wws.minutes, "clues": [], "paths": [], "stage": 0, "stages": [{"description": "A grudge.", "effects": []}],
               "kind": "unrest", "groups": ["everyone"]}
        wst.setdefault("threads", []).append(wth)
        acc_, _ = _sits.check(_SP.model_validate({"people": [{"who": folk[0].id, "stake": "harmed", "want": "safety"},
                                                             {"who": folk[1].id, "stake": "gains", "want": "safety"}]}),
                              wstore, wws.world, "rare", _random.Random(826), town=_pulse.town_of(wws.world, "tilted_plough"), ways=False,
                              now=wws.minutes, players=(wws.acting,))
        _sp.register(wstore, wws.world, wst, wth, acc_, wws.minutes, catalog=wws.catalog, ways=False)
        k_ = {a.get("who"): i + 1 for i, a in enumerate(wth["parts"]) if a.get("kind") == "person"}
        with approaches.watching_claims(made_w, []):
            _sp.keep_changes(wws, wst, wth, {"by": wws.acting, "kind": "acted"},
                             [{"n": 1, "part": k_[folk[1].id], "who": k_[folk[1].id], "becomes": "warns", "about": k_[folk[0].id]},
                              {"n": 2, "part": k_[folk[1].id], "who": 0, "becomes": "believes", "about": 0}])
        wstore.save_world_state(wst)
    w_rows = [{**r, "holder": h, "again": False} for (h, _), r in approaches.memory_rows(wstore).items()      # the rows as the tool reads them
              if str(r["about"]).startswith(("warned:", "belief:"))]
    approaches.attribute(w_rows, made_w)
    warned_ = [r for r in w_rows if r["about"].startswith("warned:")]
    believed_ = [r for r in w_rows if r["about"].startswith("belief:")]
    check_that("(f832) through keep_changes, the warning is the one claim the watch sees: made inside the ruling's writer, told by the one "
               "who warned, counted as a ruling's; the change of belief made in the same call is no claim and is not watched",
               lambda: len(folk) == 2 and [(w["holder"], w["kind"], w["source"], w["ruling"]) for w in made_w] == [(folk[0].id, "told", folk[1].id, True)]
               and approaches.claim_class(made_w[0]) == "ruling" and [r.get("claim") for r in warned_] == ["ruling"]
               and [(r["kind"], r["source"]) for r in believed_] == [("experienced", "self")] and "claim" not in believed_[0],
               lambda: (made_w, w_rows))
    check_that("(f832) a ruled belief row, first hand and about the character, is never taken for a victim's own row of an assault "
               "(the played assaults above show the deed's own row is)",
               lambda: believed_[0]["kind"] in memory.FIRST_HAND and believed_[0]["subject"] == wws.acting
               and approaches.victim_row(believed_, wws.acting, "assault") is False, lambda: believed_)
    check_that("(f832) ...and counted by claims_of: a claim by anyone, never the character's (its source is the warner)",
               lambda: {k: v for k, v in approaches.claims_of(w_rows, wws.acting).items() if k in ("claims_all", "claims_by_character")}
               == {"claims_all": 1, "claims_by_character": 0}, lambda: approaches.claims_of(w_rows, wws.acting))
finally:
    wg.close()

# ---- the test's own folder goes, whichever way it ends
check("the test's temporary folder is removed", remove_work(), str(WORK))

print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
