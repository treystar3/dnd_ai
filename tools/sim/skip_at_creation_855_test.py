"""(f855) The first contract can be skipped by one choice at character creation (docs/design/48 row M5; GOALS.md, the owner's first
decision: "The tutorial is skipped by one choice at character creation").
The choice is on the last page, the stats page, where the weapon is shown: in the window a box, unticked, sent with the line that
ends creation; in the terminal the one word `skip` at the confirm, read without the model. The scene holds it while creation runs and
main.py sets it on the character made, as her two yeses set it today: `skipped` and the stage "done". Held here, through main.play
itself (the game's own opening, so the carry is tested where it is made):
- the window's last page carries the box with its words; ticked and sent, the made character's record holds `skipped` and the stage
  "done"; unticked, neither, and the row saved is the row saved before this feature, byte for byte; a box ticked for one character
  is not carried to the next made in the same run;
- the terminal: the last page's words hold the box's two lines and the word to type; `skip` at the confirm (any case) makes the
  character and sets the choice with no model call; a plain yes does not;
- played: she does not walk up in Parth, the guild's board is the ordinary board, and a first fight has no floor (the fight's
  `mentor` flag unset, her hunt and her troll never come); a character who did not skip is approached as today;
- the words reach the page through the console's gate whole, and the startup check refuses a missing or dashed line;
- rule 8 (docs/design/45 section 2): the readers are pure functions of the record handed in, a new character and a skipped one
  read apart, and the choice made at creation lands on the character made and on no other record.
Run: python tools/sim/skip_at_creation_855_test.py"""
import copy
import json
import random
import re
import shutil
import subprocess
import sys
import tempfile
import types
from pathlib import Path
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 855)
simlib.install(stub)
import config
from engine import data_check

bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


BASE = Path(tempfile.mkdtemp(prefix="skip_855_"))
config.LOG_PATH = str(BASE / "llm_calls.jsonl")              # what the game writes down stays here, never in the tree
config.CRASH_LOG_PATH = str(BASE / "crash.log")
config.BACKEND = "llama"                                     # main.play's start for a server run by hand: the stub is the one source
config.UPDATE_CHECK = False
real_data_check = data_check.check
data_check.check = lambda: []                                # the data has its own tests (and the words' check is called below)
import main as game_main
import character.creation as cc
from core.models import Archetype, Character
from engine import look, mentor, stats
from llm.contracts import ClassInterpretation
from scenes import home
from storage import saves
from storage.campaign import CampaignStore, PlayerState
from ui import console

WORDS = look.L.get("skip_first") or {}
C1, C2, C3 = WORDS.get("label", "<no C1>"), WORDS.get("under", "<no C2>"), WORDS.get("terminal", "<no C3>")

# ---- creation's model calls stood in, as creation_page_test stands them in
interp = ClassInterpretation(archetype=Archetype.WARRIOR, custom_class="Ironbound Bulwark", combat_identity="Heavy hammer and shield",
                             themes=["Smithing"], summary="A smith who stands in front of her friends.",
                             primary_attributes=["strength", "constitution"], families=["guardian", "warrior"])
cc.interpret_concept = lambda concept, who="": interp
pool = []
for k in ("warrior", "priest", "ranger", "mage", "bard"):
    pool += simlib.make_character(k, random.Random(1))[0].actives
names = set()
offered = [a for a in pool if not (a.name in names or names.add(a.name))][:15]
cc.generate_actives = lambda i: offered
_gp = cc.generate_passives
cc.generate_passives = lambda i, actives, rng=None: _gp(i, actives, random.Random(2))
SUGGESTED = stats.from_priorities(list(interp.primary_attributes))
stub.a_PlayerTurn = lambda u, k: ({"kind": "confirm"} if "CURRENT STEP: confirm_stats" in u or 'PLAYER TYPED: "skip"' in u   # the worst
                                  else {"kind": "answer", "stats": SUGGESTED})          # reading of "skip" at the stats step: a yes

PAGES, RULES = [], []
for k in ("out", "note", "narrate", "say", "wait", "status_block", "ledger", "npc_says", "dialogue", "show_class", "show_actives",
          "show_passives", "show_sheet", "combat_state"):
    console.put(k, lambda *a, **kw: None)
console.put("show_stat_rules", lambda guidance=(): RULES.append(list(guidance)))
console.put("creation_done", lambda: None)
SAVED_ROWS = []
real_save_player = CampaignStore.save_player


def keep_row(self, player, *a, **k):
    SAVED_ROWS.append(player.model_dump_json())
    return real_save_player(self, player, *a, **k)


CampaignStore.save_player = keep_row
named: list[str] = []
real_new_name = saves.new_name
saves.new_name = lambda saves_dir=None: named.append(real_new_name(saves_dir)) or named[-1]
real_choose = home.choose
DWARF = {"people": "dwarf", "pronoun": "she", "look": {"build": "stocky", "age": "grown", "hair": "copper"}, "flags": [], "extra": ""}
TO_STATS = ["create:name Brenna Ashforge", "create:calling a smith who fights with a hammer", "create:confirm", "create:picks 1 4 6",
            "create:picks 1 2 3"]


def body() -> dict:
    return next((p["body"] for p in reversed(PAGES) if isinstance(p, dict) and p.get("body")), {})


def play(lines, window=True):
    """main.play as the game runs it: New game on the home page, the lines (a callable is read when it is asked), then quit in the
    world. Returns the game's name, the rows main.py saved, and how many times the model read a creation line."""
    left = list(lines)
    seen = {}

    def ask(main=False, menu=False):
        got = left.pop(0) if left else "quit"
        got = got() if callable(got) else got
        if got in ("Skip", "yes"):                           # the model's reads of creation's lines before the confirm's line
            seen["reads"] = stub.calls.get("PlayerTurn", 0)
        return got

    PAGES.clear()
    RULES.clear()
    console.put("creation", (lambda d: (PAGES.append(d), True)[1]) if window else (lambda d: False))
    choices = [("new", ""), ("quit", "")]
    home.choose = lambda world: choices.pop(0) if choices else ("quit", "")
    console.put("ask", ask)
    n, rows = len(named), len(SAVED_ROWS)
    try:
        game_main.play(types.SimpleNamespace(new=False, debug=False, gui=False, terminal=True))
    finally:
        home.choose = real_choose
    return (named[n:] or [""])[0], SAVED_ROWS[rows:], seen.get("reads", -1)


def made_player(name: str):
    st = CampaignStore.open_or_create(name)
    try:
        return st.load_player()
    finally:
        st.close()


# ---- 1. the window: the box on the last page, unticked; ticked and sent, the choice reaches the character made
g0 = simlib.campaign("skip_855_beside", cls="warrior", seed=8551, location="parth", never_mentor=False)
w0 = g0.scene
beside = simlib.stood_beside(w0, "vessa", mentor={"stage": "board", "since": 0, "chat": [["Maren", "The board's in the hall."]]})
beside_was = copy.deepcopy(beside.mentor)
own_was = copy.deepcopy(w0.player.mentor)
g0.close()                                                  # a record of its own, held while the next character is made and carried
name, rows, _ = play(["create:who " + json.dumps(DWARF), *TO_STATS,
                      lambda: "create:stats " + json.dumps(dict(body().get("suggested") or SUGGESTED, skip=True))])
page = body()
box = page.get("skip") or {}
check("the window's last page, the stats page, carries the choice with its words as written in data", box.get("label") == C1
      and box.get("under") == C2 and C1 != "<no C1>" and C2 != "<no C2>", box)
check("...through the console's gate, whole (the page was given them through the door)", box.get("label") == WORDS.get("label")
      and box.get("under") == WORDS.get("under"), box)
check("...and the window's page does not hold the terminal's line", C3 not in json.dumps(page), C3)
check("...nor is any of it told behind the page (the attribute advice the terminal reads)", not any(C1 in g or C3 in g for r in RULES
      for g in r), RULES)
skipped = made_player(name) if name else None
check("ticked and sent: the character made holds `skipped` and the stage 'done', as her two yeses set them",
      skipped is not None and skipped.mentor.get("skipped") is True and mentor.stage(skipped) == "done", skipped and skipped.mentor)
check("...set before the first save (the first row main.py saved holds it)", rows and json.loads(rows[0])["mentor"] ==
      {"skipped": True, "stage": "done"}, rows[:1])
skipped_name = name
check("the choice landed on the character made and on no other record: a second, stood beside before it was made, is unchanged",
      beside.mentor == beside_was and w0.player_of("vessa").mentor == beside_was and w0.player.mentor == own_was
      and "skipped" not in beside.mentor, (beside.mentor, w0.player.mentor))
del w0.player_of

name, rows, _ = play(["create:who " + json.dumps(DWARF), *TO_STATS,
                      lambda: "create:stats " + json.dumps(body().get("suggested") or SUGGESTED)])
plain = made_player(name) if name else None
check("unticked: the character made holds neither, though a box was ticked for the one made before it in this run",
      plain is not None and "skipped" not in plain.mentor and mentor.stage(plain) == "", plain and plain.mentor)
check("...and the row saved is the row saved before this feature, byte for byte: the character made, where the world starts, and nothing else",
      rows and rows[0] == PlayerState(character=Character.model_validate(json.loads(rows[0])["character"]),
                                      location=game_main.authored().start_location).model_dump_json(), rows[:1])
plain_name = name

JS = Path("ui/gui/web/app.js").read_text(encoding="utf-8")
line_js = re.search(r"function crStatsShape\(v, skip\) \{.*?\n\}\n", JS, re.S)
check("the page draws the box unticked for each new page, its state the page's own", re.search(r"const cr = \{[^\n]*skip: false", JS)
      is not None and "cr.skip = false" in JS and re.search(r"\.checked = !!cr\.skip", JS) is not None)
if line_js and shutil.which("node"):
    vals = {"strength": 14, "dexterity": 10}
    r = subprocess.run(["node", "-e", line_js.group(0) + f"\nconst v = {json.dumps(vals)};\n"
                        "console.log(JSON.stringify([crStatsShape(v, true), crStatsShape(v, false)]));"], capture_output=True, text=True,
                       timeout=60)
    got = json.loads(r.stdout) if r.stdout.startswith("[") else [r.stdout, r.stderr]
    check("...and the line that ends creation carries it when ticked, and is today's line when not (node runs the page's own)",
          got == [json.dumps(dict(vals, skip=True), separators=(",", ":")), json.dumps(vals, separators=(",", ":"))], got)
check("...and the page sends that shape on the line that ends creation", line_js is not None
      and 'crSend("create:stats " + crStatsShape(v, cr.skip))' in JS)

# ---- 2. the terminal: the words on the last page, and the word at the confirm
name, rows, reads = play(["a towering orc man with black hair", *TO_STATS, "strength and constitution", "Skip"], window=False)
told = [g for r in RULES for g in r]
check("the terminal's last page tells the choice: its two lines and the word to type, with the attribute advice",
      C1 in told and C2 in told and C3 in told and any(g.startswith("You will wake with a ") for g in told), told)
term = made_player(name) if name else None
check("'skip' at the confirm makes the character and sets the choice", term is not None and term.mentor.get("skipped") is True
      and mentor.stage(term) == "done", term and term.mentor)
check("...read without the model", reads >= 0 and stub.calls.get("PlayerTurn", 0) == reads, (reads, stub.calls.get("PlayerTurn")))
name, rows, reads = play(["a towering orc man with black hair", *TO_STATS, "strength and constitution", "yes"], window=False)
yes = made_player(name) if name else None
check("a plain yes at the confirm makes the character as today, with no choice set", yes is not None and yes.mentor == {}, yes and yes.mentor)
check("...and it was the model's reading, as before", stub.calls.get("PlayerTurn", 0) == reads + 1, (reads, stub.calls.get("PlayerTurn")))
SCENES, AT = [], []


class Watched(game_main.ThresholdScene):
    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        SCENES.append(self)


def look_then(line):
    """The scene as it stands when the next line is asked, then that line."""
    def ask_next():
        s = SCENES[-1]
        AT.append((s.step.value, s.skip_first, s.character is not None))
        return line
    return ask_next


game_main.ThresholdScene = Watched
try:
    name, rows, reads = play(["a towering orc man with black hair", *TO_STATS, "skip", look_then("strength and constitution"),
                              look_then("skip")], window=False)
finally:
    game_main.ThresholdScene = Watched.__mro__[1]
check("'skip' typed where the advice is shown (the stats step), read by the model even as a yes, sets nothing and makes no one",
      AT[:1] == [("stats", False, False)], AT)
check("...and the same character, asked whether the attributes are right, answers 'skip': the choice is set",
      AT[1:2] == [("confirm_stats", False, False)] and SCENES[-1].skip_first is True and mentor.stage(made_player(name)) == "done", AT)

# ---- 3. played: the skipped character, and one who did not skip
console.put("ask", lambda *a, **k: "quit")
g = simlib.campaign(skipped_name, fresh=False)
ws = g.scene
ws.enter("parth")
ws.mentor_tick()                                             # (f860) her approach is the tick's, at a turn's end
check("in Parth, she does not walk up to the character who skipped", not ws.remarks and not any(n.id == "maren" for n in ws.present)
      and mentor.stage(ws.player) == "done" and ws.store.load_question() is None, (mentor.stage(ws.player), ws.store.load_question()))
ws.enter("guild_house")
board = ws.ensure_board()
check("...the guild's board is the ordinary board, not her one posting", board and not any(p.get("mentor") for p in board)
      and not ws.player.mentor.get("posting"), board[:1])
ws.enter(mentor.M["hunt"]["place"])
stub.plan = [{"kind": "search", "seek": "wolves"}]
ws.play("I search for wolves.")
stub.plan = None
check("...in the Greywood a search is an ordinary one: neither her hunt nor her troll comes", ws.combat is None or not ws.combat.fight.mentor, ws.combat)
ws.combat = None
from engine import combat as _combat
from scenes.combat_scene import CombatScene
beast = ws.world.bestiary[mentor.M["hunt"]["creature"]]
ws.combat = CombatScene.begin(ws, beast, [_combat.fighter_from_creature(beast, 1, "normal", "e1", "wolf 1", "near")], "In the trees,")
first = ws.combat.fight
check("...and a first fight has no floor: no one holds it (f1056), and it is no set fight", not first.floor_holder and not first.mentor,
      (first.floor_holder, first.mentor))
ws.combat = None
g.close()

g2 = simlib.campaign(plain_name, fresh=False)
w2 = g2.scene
w2.enter("parth")
w2.mentor_tick()                                             # (f860) her approach is the tick's, at a turn's end
check("a character who did not skip is approached as today: she comes over, and no question stands", mentor.stage(w2.player) == "met"
      and any(n.id == "maren" for n in w2.present) and w2.store.load_question() is None, (mentor.stage(w2.player), w2.store.load_question()))
g2.close()

# ---- 4. the words: the startup check
fn = getattr(data_check, "creation_skip_problems", None)
check("the startup check holds the words, and they pass it", fn is not None and fn() == [], fn and fn())
if fn is not None:
    real = data_check._load("data/rules/look.yaml")
    gone = dict(real, skip_first={k: v for k, v in WORDS.items() if k != "under"})
    dashed = dict(real, skip_first=dict(WORDS, label="Skip it — now"))
    check("...and refuses a missing line and a dashed one", fn(gone) and fn(dashed) and all("look.yaml skip_first" in p for p in fn(gone) + fn(dashed)),
          (fn(gone), fn(dashed)))
check("...called by the startup check itself", "creation_skip_problems()" in Path("engine/data_check.py").read_text(encoding="utf-8"))
data_check.check = real_data_check

# ---- 5. rule 8: the readers read the record handed in, a new character and a skipped one apart
g3 = simlib.campaign("skip_855_rule8", cls="warrior", seed=855, location="parth", never_mentor=False)
w3 = g3.scene
vessa = simlib.stood_beside(w3, "vessa", mentor={"skipped": True, "stage": "done"})
check("rule 8: she may appear to the scene's own new character and not to the one who skipped",
      mentor.may_appear(w3.player, w3.minutes, "parth", None) and not mentor.may_appear(w3.player_of("vessa"), w3.minutes, "parth", None))
mentor.set_stage(w3.player, "board")
check("...the stage and the lesson read each record apart", mentor.stage(w3.player) == "board" and mentor.tutorial_on(w3.player)
      and mentor.stage(vessa) == "done" and not mentor.tutorial_on(w3.player_of("vessa")) and vessa.mentor.get("skipped") is True)
del w3.player_of
g3.close()

CampaignStore.save_player = real_save_player
saves.new_name = real_new_name
shutil.rmtree(BASE, ignore_errors=True)
print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
