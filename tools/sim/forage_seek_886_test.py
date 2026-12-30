"""(f886) The reader is told what a forage seeks, behind its own key (docs/design/77_engine_fault_fixes.md, f886; found while building
f882). The forage kind declared no field to fill and its words were "they gather, forage, pick or collect herbs or plants", so the live
reader was never asked to put "moss" in seek: f882's forage half (a subject foraging has no rule for goes to the act's ruling) then never
saw a subject, and "forage for moss" gathered herbs as before. With data/rules/interpret.yaml forage_seek_told on, the forage row of the
reader's table (engine/actions.py table) declares seek and its words gain "Put what they gather in seek.", the field guide's seek line
names forage too, and the reader's system text is chosen by the key at request time (scenes/world_prompts.py interpret_system, both
texts built once at load). What a step is read as for the repeat checks (engine/interpreter_context.py decision_of) follows the same
table. Shipped off: the one reader decision keeps it only if the live corpus measure says so.
Held here: the key ships off; with it off the table is today's and the reader's text, the plain reader's and the encounter reader's, is
today's byte for byte (pinned as the code before f886 wrote it), and so is the whole request for a forage line through interpret(), in
Riverhaven and with a quarry in sight in the Greywood; with it on exactly two lines differ, the forage kind's and the seek field's, each
naming forage's seek, ASCII with no dash; with it on a forage's seek is part of its decision, so "forage for moss" then "forage for wild
garlic" are two choices to repeats_choice and repeat_of_last, the same forage again still one, and with it off both are today's (the
seek left out); a real turn with the key on records the seek in its decision. The startup check reports a table that does not agree with
the text it is told with, for each value of the key, and a key that is not true or false. f882's path, reached through f886's reading:
seek "moss" in the Blackpine Forest is ruled and gathers no herb, seek "wild garlic" in the Greywood is foraged for by name. The four
corpus cases the owner ruled are in the corpus and read right offline with the key on, off and unset; tools/interp_eval.py
--forage-seek sets the key for a run and puts it back.
Run: python tools/sim/forage_seek_886_test.py"""
import dataclasses
import hashlib
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace as NS
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 6)
simlib.install(stub)
shown = simlib.quiet_console()
import config
config.AUDIT_ENABLED = False                          # the reading is the plan the stub hands over: what the reader is told is the point
from engine import actions, candidates, data_check, interpreter_context as ic, inventory as inv
from llm.contracts import ActionIntent as A
from scenes import world_prompts as wp
from scenes.world import WorldScene

bad = []
def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok: bad.append(n)


KEY = "forage_seek_told"
SHIPPED = candidates.I.get(KEY, "absent")
candidates.I["look_names_sought"] = False                 # (f1052) the texts held here are those of before that key
TODAY_LINE = "  forage - they gather, forage, pick or collect herbs or plants"
ON_LINE = TODAY_LINE + ". Put what they gather in seek."
TODAY_SEEK = "seek: for search, the creature kind named (e.g. wolves), otherwise empty."
ON_SEEK = "seek: for search, the creature kind named (e.g. wolves); for forage, what they gather; otherwise empty."
DASHES = ("-", "\u2013", "\u2014")
TODAY = {"interpret": "2f5c3069d4210c8c", "encounter": "1fea3c22231411a1"}   # sha256 (16) of the two texts as the code before f886 wrote them, (f909) the hunter named the player
digest = lambda s: hashlib.sha256(s.encode("utf-8")).hexdigest()[:16]
check("the key ships off, in the data file", SHIPPED is False
      and "\nforage_seek_told: false" in Path("data/rules/interpret.yaml").read_text(encoding="utf-8"), SHIPPED)


def keyed(on):
    """The key set for a block, and put back as it was (absent stays absent)."""
    class Keyed:
        def __enter__(self):
            self.had, self.was = KEY in candidates.I, candidates.I.get(KEY)
            candidates.I[KEY] = on
        def __exit__(self, *a):
            if self.had:
                candidates.I[KEY] = self.was
            else:
                candidates.I.pop(KEY, None)
    return Keyed()


# ---- the table, as shipped and with the key on
table = getattr(actions, "table", None)
off_t = table(False) if table else actions.ACTIONS
on_t = table(True) if table else actions.ACTIONS
row = lambda t: next(a for a in t if a.kind == "forage")
check("engine/actions.py has table(): the reader's table for each value of the key", callable(table))
check("with the key off the table is today's, its forage row untouched (no field to fill, today's words)",
      off_t is actions.ACTIONS and row(off_t).fills == () and " ".join(row(off_t).prompt.split()) == TODAY_LINE[len("  forage - "):],
      (row(off_t).fills, row(off_t).prompt))
check("with it on the forage row declares seek and its words gain the one sentence; every other row is the same, in the same order",
      row(on_t).fills == ("seek",) and " ".join(row(on_t).prompt.split()) == ON_LINE[len("  forage - "):]
      and [a.kind for a in on_t] == [a.kind for a in off_t] and all(a is b for a, b in zip(off_t, on_t) if a.kind != "forage"),
      (row(on_t).fills, row(on_t).prompt))


# ---- the reader's text, each value, each reader
def system(encounter: bool, on) -> str:
    fn = getattr(wp, "interpret_system", None)
    if fn is None:                                     # before f886: one text for each reader, whatever the key
        return wp.ENCOUNTER_SYSTEM if encounter else wp.INTERPRET_SYSTEM
    return fn(encounter=encounter, forage_seek=on)


def changed(off: str, on: str) -> tuple:
    """The lines only the key-off text has, and those only the key-on text has, each in order."""
    o, n = off.splitlines(), on.splitlines()
    return [l for l in o if l not in n], [l for l in n if l not in o]


for name, enc in (("interpret", False), ("encounter", True)):
    off, on = system(enc, False), system(enc, True)
    check(f"{name}: with the key off the reader's text is today's, byte for byte", digest(off) == TODAY[name]
          and off is (wp.ENCOUNTER_SYSTEM if enc else wp.INTERPRET_SYSTEM), digest(off))
    gone, added = changed(off, on)
    check(f"{name}: with it on exactly two lines differ, the forage kind's and the seek field's, each naming forage's seek",
          gone == [TODAY_LINE, TODAY_SEEK] and added == [ON_LINE, ON_SEEK] and len(on.splitlines()) == len(off.splitlines()), (gone, added))
    check(f"{name}: ...in ASCII with no dash (the kind's line past the block's own separator)",
          added and all(l.isascii() for l in added) and not any(d in l.removeprefix("  forage - ") for l in added for d in DASHES), added)
    check(f"{name}: each text built once, at load (the same text handed out each time)", system(enc, True) is on and system(enc, False) is off)
    with keyed(True):
        k_on = system(enc, None)
    with keyed(False):
        k_off = system(enc, None)
    check(f"{name}: chosen by the key at request time (forage_seek unset)", k_on is on and k_off is off and system(enc, None) is off)

# ---- through interpret(): the whole request for a forage line, the key off, on and as data has it
REQ = []
real_plan = stub.a_ActionPlan


def a_plan(u, k):
    if "repeat_clause" not in k["format"].get("properties", {}):                  # the reading, not the current-input check (c160)
        sys_ = next((m["content"] for m in k["messages"] if m["role"] == "system"), "")
        REQ.append((k["format"].get("title"), sys_, u))
    return real_plan(u, k)
stub.a_ActionPlan = a_plan
GAME = {}


def at(where: str, name: str):
    """A fresh campaign standing at `where`."""
    if GAME.get("g"):
        GAME["g"].close()
    g = simlib.campaign(name, seed=6, location=where)
    ws = g.scene
    ws.enter(where)
    GAME.update(g=g, ws=ws)
    return ws


def request(ws, text: str, on, plan: dict) -> tuple:
    stub.plan = [dict(plan)]
    REQ.clear()
    if on == "unset":
        ws.interpret(text)
    else:
        with keyed(on):
            ws.interpret(text)
    return REQ[0] if REQ else ("", "", "")


ws = at("riverhaven", "forage_seek_886_riverhaven")
ws.wildlife = None
LINE = "gather some dry wood for the fire"
STEP = {"kind": "forage", "seek": "dry wood", "summary": LINE}
off, on, unset = request(ws, LINE, False, STEP), request(ws, LINE, True, STEP), request(ws, LINE, "unset", STEP)
check("Riverhaven, the key off: the plain reader, its text today's byte for byte (the turn's own directions after it, if any)",
      off[0].endswith("ActionPlan") and off[1].startswith(wp.INTERPRET_SYSTEM) and digest(wp.INTERPRET_SYSTEM) == TODAY["interpret"], off[:1])
check("...the key on: the same request but the reader's text the key-on one", on[2] == off[2] and on[1] != off[1]
      and on[1] == off[1].replace(system(False, False), system(False, True), 1), changed(off[1], on[1]))
check("...as data has it (off): byte for byte the key-off request", unset == off)

ws = at("greywood", "forage_seek_886_greywood")
from engine import combat
cr = ws.world.bestiary["wolf"]
LINE2 = "pick some wild garlic"
STEP2 = {"kind": "forage", "seek": "wild garlic", "summary": LINE2}


def sighted():
    ws.wildlife = (cr, [combat.fighter_from_creature(cr, 3, "normal", "e1", cr.name, "near")])     # a quarry in sight: the encounter reader


sighted()
off = request(ws, LINE2, False, STEP2)
sighted()
on = request(ws, LINE2, True, STEP2)
check("the Greywood, a quarry in sight, the key off: the encounter reader, its text today's byte for byte",
      off[0].endswith("EncounterPlan") and off[1].startswith(wp.ENCOUNTER_SYSTEM) and digest(wp.ENCOUNTER_SYSTEM) == TODAY["encounter"], off[:1])
check("...the key on: the same request but the reader's text the key-on one", on[2] == off[2] and on[1] != off[1]
      and on[1] == off[1].replace(system(True, False), system(True, True), 1), changed(off[1], on[1]))
ws.wildlife = None
stub.a_ActionPlan = real_plan

# ---- what a step is read as for the repeat checks: with the key on a forage's seek is part of it, with it off today's
MOSS, GARLIC = A(kind="forage", seek="moss"), A(kind="forage", seek="wild garlic")
NOW = "forage for wild garlic"


def history(step) -> list:
    """One turn before this one: the forage for moss, its decision as the turn records it."""
    return [{"submitted": "forage for moss", "attempted_kind": "forage", "outcomes": [], "shown": [], "decisions": [ic.decision_of(step, "greywood")]}]


for on_ in (True, False):
    with keyed(on_):
        d_moss, d_garlic = ic.decision_of(MOSS, "greywood"), ic.decision_of(GARLIC, "greywood")
        h = history(MOSS)
        other = ic.repeats_choice(NS(actions=[GARLIC]), h, "greywood", NOW, 600)
        again = ic.repeats_choice(NS(actions=[MOSS]), h, "greywood", "forage for moss", 600)
        last = ic.repeat_of_last(NS(actions=[GARLIC], dropped=[]), h, NOW, NS(repeat_clause=NOW), "greywood")
    if on_:
        check("key on: a forage's decision holds what it seeks", d_moss == {"kind": "forage", "seek": "moss"}
              and d_garlic == {"kind": "forage", "seek": "wild garlic"}, (d_moss, d_garlic))
        check("...so 'forage for wild garlic' after 'forage for moss' is another choice (repeats_choice) and no repeat of the last "
              "(repeat_of_last)", other is False and last is False, (other, last))
        check("...and the same forage again is still the same choice", again is True, again)
    else:
        check("key off: today's decision, the seek left out", d_moss == d_garlic == {"kind": "forage"}, (d_moss, d_garlic))
        check("...so the two forages are one choice and a repeat of the last, as today", other is True and last is True, (other, last))

# ---- the startup check: each table held to the text it is told with, and the key itself
for on_ in (False, True):
    p = actions.problems(WorldScene, system(False, on_), table(on_)) if table else ["no table()"]
    check(f"the registry agrees with the scene and the reader's text, the key {'on' if on_ else 'off'}", p == [], p)
if table:
    real = actions.FORAGE_SEEK
    try:
        actions.FORAGE_SEEK = dataclasses.replace(real, fills=("no_such_field",))
        found = data_check.check()
    finally:
        actions.FORAGE_SEEK = real
    check("data_check reports a field the reading lacks, told to the forage kind with the key on", any("no_such_field" in p for p in found),
          found[:3])
    told_text = wp.interpret_system
    for on_, label in ((False, "off"), (True, "on")):         # (f1052) one function hands out every text: this one text spoiled in it
        spoiled = lambda encounter=False, forage_seek=None, *more: "\n".join(
            l for l in told_text(encounter, forage_seek, *more).splitlines() if forage_seek is not on_ or not l.startswith("  forage - "))
        try:
            wp.interpret_system = spoiled
            found = data_check.check()
        finally:
            wp.interpret_system = told_text
        check(f"...and a reader's text that leaves the forage kind out, with the key {label}",
              any("'forage' is not described" in p for p in found), found[:3])
with keyed("yes"):
    found = data_check.check()
check("the startup check refuses a key that is not true or false", any(KEY in p for p in found), found[:3])
with keyed(True):
    found = data_check.check()
check("...and finds nothing in it as shipped, nor with the key on", not any(KEY in p or "forage" in p for p in data_check.check())
      and not any(KEY in p or "forage" in p for p in found), found[:3])

# ---- f882's path, reached through f886's reading: seek "moss" is ruled and gathers no herb; "wild garlic" is foraged for, never ruled
RULED, ASKED, FORAGED = [], [], []
stub.a_ActRuling = lambda u, k: (ASKED.append(u), {"sense": "no", "why": "not here", "answer": "There is none of that to be had here."})[1]


def grown(ws) -> dict:
    return {i.good: i.quantity for i in ws.player_of(ws.acting).character.inventory if i.good in inv.GOODS and inv.GOODS[i.good].grows_in}


for where, line, seek, ruled_ in (("blackpine_forest", "forage for moss", "moss", True), ("greywood", "pick some wild garlic", "wild garlic", False)):
    ws = at(where, f"forage_seek_886_{where}_turn")
    ws.wildlife = None
    ws.maybe_encounter = lambda *a, **k: False                     # no meeting: what the reading does is the point
    real_rule, real_forage = ws.rule_on_sought, ws.on_forage
    ws.rule_on_sought = lambda intent, text, ws=ws, real=real_rule: (RULED.append((ws.acting, intent.kind, intent.seek)), real(intent, text))[1]
    ws.on_forage = lambda intent, text, real=real_forage: (FORAGED.append(intent.seek), real(intent, text))[1]
    RULED.clear(); ASKED.clear(); FORAGED.clear()
    had, m0 = grown(ws), ws.minutes
    stub.plan = [{"kind": "forage", "seek": seek, "summary": line}]
    with keyed(True):
        ws.turn(line)
        done = ws.store.recent_inputs(ws.acting, None, decisions=True)
    got = {g: n - had.get(g, 0) for g, n in grown(ws).items() if n != had.get(g, 0)}
    check(f"{where}, {line!r}, the key on: the turn records the forage's seek in its decision",
          done and {"kind": "forage", "seek": seek} in (done[-1].get("decisions") or []), done[-1:] if done else done)
    if ruled_:
        # the ruling is asked outside the operation and the operation run again from its start (engine/asked.py): reached each time
        check(f"(f882's path) {where}, {line!r} read with seek {seek!r}: ruled by the acting character, asked once; no herb gathered",
              set(FORAGED) == {seek} and RULED and set(RULED) == {(ws.acting, "forage", seek)} and len(ASKED) == 1 and not got,
              (FORAGED, RULED, len(ASKED), got))
    else:
        check(f"(f882's path) {where}, {line!r} read with seek {seek!r}: foraged for by name with foraging's own time, never ruled",
              FORAGED == [seek] and not RULED and not ASKED and ws.minutes - m0 >= inv.RULES["forage_minutes"], (FORAGED, RULED, ws.minutes - m0))
stub.plan = [{"kind": "look"}]

# ---- the corpus: the four cases the owner ruled ("All right as listed"), and --forage-seek
from tools import interp_eval
CASES = {"foraging_for_moss_seeks_moss": ("blackpine_forest", "forage for moss", "moss"),
         "gathering_dry_wood_for_the_fire_seeks_dry_wood": ("riverhaven", "gather some dry wood for the fire", "dry wood"),
         "picking_wild_garlic_in_the_greywood_seeks_wild_garlic": ("greywood", "pick some wild garlic", "wild garlic"),
         "foraging_a_while_seeks_nothing_named": ("south_fields", "forage a while", "")}
cases = interp_eval.load_cases()
by = {c["name"]: c for c in cases}
wrong = [n for n, (p, t, s) in CASES.items() if n not in by or (by[n].get("scene") or {}).get("place") != p or by[n]["text"] != t
         or by[n].get("plan") != [{"kind": "forage", **({"seek": s} if s else {})}]
         or by[n].get("expect") != {"handled_by": "interpret", "kinds": ["forage"], "first": {"seek": s}}]
check("the four are in the corpus: each line, its place, the owner's reading as its plan, one expect for both arms", not wrong, wrong)
check("the corpus has no problem", interp_eval.problems(cases) == [], interp_eval.problems(cases)[:3])
SEEN = []
real_run = interp_eval.Bench.run


def run(self, case, plan=None):
    SEEN.append(candidates.I.get(KEY))
    return real_run(self, case, plan)
interp_eval.Bench.run = run
outs = {}
try:
    for state in (True, False, None):
        SEEN.clear()
        try:
            outs[state] = (interp_eval.evaluate([by[n] for n in CASES if n in by], quiet=True, save="forage_seek_886", forage_seek=state), list(SEEN))
        except TypeError as e:                         # before f886: no such argument
            outs[state] = ({"wrong": [str(e)], "cases": 0}, [])
finally:
    interp_eval.Bench.run = real_run
for state, label in ((True, "on"), (False, "off"), (None, "unset")):
    check(f"--forage-seek {label}: the four read right offline, each by the reader",
          outs[state][0]["wrong"] == [] and outs[state][0]["cases"] == 4, outs[state][0].get("wrong"))
check("...the key on for every case of the run with on, off with off, as data has it unset; and as data has it after",
      outs[True][1] == [True] * 4 and outs[False][1] == [False] * 4 and outs[None][1] == [SHIPPED] * 4 and candidates.I.get(KEY) is SHIPPED,
      (outs[True][1], outs[False][1], outs[None][1]))
ran = subprocess.run([sys.executable, "tools/interp_eval.py", "--forage-seek", "on", "--only", ",".join(CASES)], capture_output=True, text=True,
                     encoding="utf-8")
check("the tool takes --forage-seek on, says so, and reads the four right", ran.returncode == 0 and "4/4 right" in ran.stdout
      and "forage seek told to the reader: on" in ran.stdout, (ran.returncode, ran.stdout[-400:], ran.stderr[-400:]))

GAME["g"].close()
print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
