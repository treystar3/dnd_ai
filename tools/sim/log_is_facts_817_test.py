"""(f817) Every line of a fight's log is a fact's line (docs/design/42 row 2f): the terminal's words and the window's recap are one record.
While a fight records its facts, what a call wrote into the log is, as a multiset, the lines of the facts written since the call began; the
log's own order is the writers' (fixtures hold it), and a fact keeps one line, later words getting a fact of their own (facts.say).

Played over:
- the round_facts grid (every family, mechanic, status and boss kit; every kind of action; some fights ended by flight): each call of
  services/fight.py round(), which starts the log afresh;
- the hand-built fights of recap_816 (the player's plays the grid never reaches: a turn that came to nothing included);
- the sites_810 fights (each site a small fight built with record on): the fight's whole log against all its facts;
- each fight's opening (services/fight.py begin()): the log as it stands just before begin() empties it, against the opening's facts;
  and the opening's words never reach the recap (they never reach the terminal): none straight after begin(), none after the first
  round; a boss's entrance, its resistance and a war cry are among the openings played;
- hand plays: a companion's heal, a heal whose words must go on the heal they speak of (not on one it set off, a thief's by Life
  Theft), and a crossing and a shove in one call (the zone's answer is the move that says where it ended).
Static: no bare write to a fight's log outside the writer but the exempt ones (bare_log_writes_809), and no say with no fact.
The lines exempt here are the guard's: a load's stale-tie note (never shown: the round empties the log) and a leaving refused.
Run: python tools/sim/log_is_facts_817_test.py"""
import collections
import io
import random
import re
import runpy
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "tools" / "sim"))
from game_files import game_files                                   # noqa: E402

bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


EXEMPT = re.compile(r" is no longer tied to .*, who is out of the fight$| is down and cannot leave the fight$| has already left the fight$")


def differ(log: list, lines: list) -> tuple[dict, dict]:
    """(what the log holds that no fact carries, what a fact carries that the log does not), the exempt lines aside."""
    log = [x for x in log if not EXEMPT.search(x)]
    a, b = collections.Counter(log), collections.Counter(lines)
    return dict(a - b), dict(b - a)


# ---- static: no say with no fact
SAY_NONE = re.compile(r"facts\.(say|settle)\(\s*\w+\s*,\s*None\b")
found = []
for path in game_files(ROOT):
    for i, line in enumerate((ROOT / path).read_text(encoding="utf-8").splitlines(), 1):
        if SAY_NONE.search(line):
            found.append(f"{path.as_posix()}:{i}")
check("no game code says a fight's words onto no fact (facts.say or settle with None)", not found, found)

# ---- the writer: a fact keeps one line; later words are a fact of their own, pointing at the first, with no figures
from engine import combat, facts                                     # noqa: E402
c = combat.Combat(fighters=[combat.Fighter(id="p", name="P", side="player", level=1, attrs={a: 10 for a in combat.ATTRIBUTES}, hp=10, max_hp=10),
                            combat.Fighter(id="e", name="E", side="enemy", level=1, attrs={a: 10 for a in combat.ATTRIBUTES}, hp=10, max_hp=10)])
c.record, c.round = True, 1
first = facts.write(c, "ability", "p", "e", "used", what="bolt", figures={"paid_mana": -5})
facts.say(c, first, "P pays in blood")
facts.say(c, first, "P uses Bolt on E: stunned")
more = [x for x in c.facts if x is not first]
check("a fact said twice keeps its first words, and the second words are a fact of their own: same kind, by, on and what, no figures, "
      "pointing at the first", first.line == "P pays in blood" and len(more) == 1 and more[0].line == "P uses Bolt on E: stunned"
      and (more[0].kind, more[0].result, more[0].by, more[0].on, more[0].what) == ("ability", "used", "p", "e", "bolt")
      and more[0].figures == {} and more[0].ref == f"fact:{first.n}", [x.model_dump() for x in c.facts])
check("...and both lines are in the log, in the order said, and in the recap", c.log == ["P pays in blood", "P uses Bolt on E: stunned"]
      and [x["line"] for x in facts.recap(c, 1)] == c.log, (c.log, facts.recap(c, 1)))

# ---- the grid: every call of a round
import round_facts as RF                                            # noqa: E402
from services import fight as SF                                     # noqa: E402
CALLS = {"calls": 0, "lines": 0, "missing": [], "extra": []}
OPEN = {"fights": 0, "worded": 0, "bad": [], "pane": [], "after": [], "lines": collections.Counter(), "kinds": collections.Counter()}
real_round, real_begin, real_opening = SF.FightService.round, SF.FightService.begin, combat.opening
INJECT: dict = {}


PREPARED = {"facts": 0}


def opening(fight, rng):
    if INJECT and fight.player is not None:                 # a war cry at the opening, for the hand-picked cases
        fight.player.legendary.update(INJECT)
        fight.player.mech_names.update({k: k.replace("_", " ").title() for k in INJECT})
    real_opening(fight, rng)
    if fight.record:
        OPEN["fights"] += 1
        worded = [x.line for x in fight.facts if x.line]
        OPEN["worded"] += len(worded)
        OPEN["lines"].update(re.sub(r"\d+", "N", x) for x in worded)
        OPEN["kinds"].update(x.kind for x in fight.facts if x.line)
        no_fact, no_log = differ(fight.log, worded)
        if no_fact or no_log:
            OPEN["bad"].append((no_fact, no_log))


def begin(self, spec):
    fight, out = real_begin(self, spec)
    PREPARED["facts"] += sum(1 for x in fight.facts if x.line == "PREPARE WORDS")
    if facts.recap(fight):
        OPEN["pane"].append([x["line"] for x in facts.recap(fight)])
    return fight, out


def round_(self, fight, intent):
    n0 = fight.fact_seq
    out = real_round(self, fight, intent)
    if out.kind == "refused" or not fight.record:
        return out
    if fight.shown_from and any(x["n"] <= fight.shown_from for x in facts.recap(fight)):
        OPEN["after"].append([x["line"] for x in facts.recap(fight) if x["n"] <= fight.shown_from])
    CALLS["calls"] += 1
    CALLS["lines"] += len(fight.log)
    lines = [x.line for x in fight.facts if x.n > n0 and x.line]
    no_fact, no_log = differ(fight.log, lines)
    if no_fact:
        CALLS["missing"].append((fight.round, intent.kind, no_fact))
    if no_log:
        CALLS["extra"].append((fight.round, intent.kind, no_log))
    return out


SF.FightService.round, SF.FightService.begin, combat.opening = round_, begin, opening
try:
    sink = RF.run(list(range(RF.SHARDS)))
    grid = RF.cases()
    picked = [dict(next(c for c in grid if c["boss"]), n=0), dict(next(c for c in grid if not c["boss"] and c["count"] > 1), n=2)]
    real_cases, RF.cases = RF.cases, lambda: picked
    INJECT.update({"battle_cry": 100})
    from scenes import combat_scene as CS
    real_scene_begin = CS.CombatScene.begin.__func__

    def scene_begin(cls, ws, creature, enemies, how, **kw):     # a prepare that words a fact (a scripted fight's setup), test-only
        kw.setdefault("prepare", lambda f: facts.write(f, "said", f.enemies()[0], None, "said", what="prepare", line="PREPARE WORDS"))
        return real_scene_begin(cls, ws, creature, enemies, how, **kw)

    CS.CombatScene.begin = classmethod(scene_begin)
    try:
        RF.play(0, {})
    finally:
        RF.cases = real_cases
        INJECT.clear()
        CS.CombatScene.begin = classmethod(real_scene_begin)
finally:
    SF.FightService.round, SF.FightService.begin, combat.opening = real_round, real_begin, real_opening
print(f"  grid: {CALLS['calls']} calls, {CALLS['lines']} log lines; {len(CALLS['missing'])} calls with a line no fact carries, "
      f"{len(CALLS['extra'])} with a fact's line the log lacks", file=sys.__stdout__)
check("the grid was played (calls and lines)", CALLS["calls"] > 500 and CALLS["lines"] > 1500, CALLS["calls"])
miss = collections.Counter(re.sub(r"\d+", "N", k) for _, _, d in CALLS["missing"] for k in d)
check("every line a round's call wrote into the log is a fact's line", not CALLS["missing"], miss.most_common(12))
check("...and every line a fact written in that call carries is in the log", not CALLS["extra"], CALLS["extra"][:4])
check("no line of the grid's fights was rolled back by a fault", not sink.get("faults"), sink.get("faults", [])[:3])
print(f"  openings: {OPEN['fights']} played, {OPEN['worded']} worded facts", file=sys.__stdout__)
kinds = " | ".join(OPEN["lines"])
check("every opening's log, just before begin() empties it, is its facts' lines", OPEN["fights"] > 50 and not OPEN["bad"], (OPEN["fights"], OPEN["bad"][:3]))
check("...and the openings played hold a boss's entrance, its resistance and a war cry", OPEN["kinds"]["said"] > 0 and "resists (frightened)" in kinds
      and "is shaken by your war cry" in kinds, OPEN["lines"].most_common(12))
check("the pane straight after begin() has no recap line (the opening's words never reached the terminal)", not OPEN["pane"], OPEN["pane"][:3])
check("...and after any round the recap carries none of the opening's lines", not OPEN["after"], OPEN["after"][:3])
check("...nor a prepare's: its worded fact is written after the opening and kept out of the recap with it (the pane checks above)",
      PREPARED["facts"] == 2 and not any("PREPARE WORDS" in str(x) for x in OPEN["pane"] + OPEN["after"]), PREPARED)

# ---- the hand-built fights of recap_816: the player's plays the grid never reaches


def hand(extra=(), zones=None, edges=()):
    import move_rule_814 as M
    from engine import battlefield as bf
    F = bf.Battlefield(zones={z: bf.BattleZone(id=z, name=n, tags=t) for z, (n, t) in (zones or {"a": ("the yard", [])}).items()},
                       edges=[bf.BattleEdge(a=a, b=b, tags=t) for a, b, t in edges], start="a")
    p, e1 = M._man("player", "player", hold=0), M._man("e1", "enemy")
    people = [p, e1, *extra]
    f = combat.Combat(fighters=people)
    f.battlefield, f.round = F, 3
    f.record = True
    for x in people:
        x.zone_id, x.row, x.move_round = "a", "front", 0
    return f, p, e1


def play_hand(name):
    import move_rule_814 as M
    from engine import effects as fx, streams
    two = {"zones": {"a": ("the yard", []), "b": ("the bank", [])}, "edges": [("a", "b", ["open"])]}
    if name == "tangled":
        f, p, e1 = hand()
        fx.put_status(p, "tangled", 3)
    elif name == "bladeward":
        f, p, e1 = hand()
        p.legendary["bladeward"] = 1
    elif name == "held at the line":
        f, p, e1 = hand([M._man("e2", "enemy", hold=1)])
        e1.row = "back"
    elif name == "the opening taken":
        f, p, e1 = hand([M._man("e2", "enemy", hold=1), M._man("a1", "ally", hold=0)])
        e1.row = "back"
    elif name == "frozen feet on a crossing":
        f, p, e1 = hand(**two)
        e1.zone_id = "b"
        fx.put_status(p, "frostwelded", 3)
    elif name == "a crossing":
        f, p, e1 = hand(**two)
        e1.zone_id = "b"
    else:
        f, p, e1 = hand(zones={"a": ("the yard", []), "b": ("the bank", []), "c": ("far", [])}, edges=[("a", "b", ["open"])])
        e1.zone_id = "c"
    streams.begin(817, 1, name)
    combat.act_attack(f, p, e1, random.Random(1))
    return f


HAND = ("tangled", "bladeward", "held at the line", "the opening taken", "frozen feet on a crossing", "no way to a foe", "a crossing")
hand_bad = []
for name in HAND:
    f = play_hand(name)
    no_fact, no_log = differ(f.log, [x.line for x in f.facts if x.line])
    mine = [x for x in facts.recap(f, f.round) if x["by"] == "player"]
    if no_fact or no_log or not f.log or not mine:
        hand_bad.append((name, no_fact, no_log, f.log))
check(f"the {len(HAND)} hand-built plays: every log line a fact's, and the player's own turn has its line", not hand_bad, hand_bad)

# ---- a companion's heal (told to heal, a plain mend): its words on the mend's own fact
import move_rule_814 as M                                           # noqa: E402
f, p, e1 = hand([M._man("a1", "ally", hold=0)])
a1 = f.get("a1")
a1.ally_role, a1.order, a1.can_heal = "fighter", "heal", True     # told to heal, with no healing technique of its own
p.hp = p.max_hp * 0.2
from engine import streams                                           # noqa: E402
streams.begin(817, 2, "heal")
combat.ally_turn(f, a1, random.Random(2))
heal = [x for x in f.facts if x.line and " heals " in x.line]
no_fact, no_log = differ(f.log, [x.line for x in f.facts if x.line])
check("a companion's heal: its line is the heal fact's (by the companion, on the one healed), and every log line a fact's",
      len(heal) == 1 and (heal[0].kind, heal[0].by, heal[0].on) == ("heal", "a1", "player") and heal[0].figures.get("hp", 0) > 0
      and not no_fact and not no_log, ([(x.kind, x.by, x.on, x.line) for x in f.facts], f.log))

# ---- a heal's words on the heal they speak of: not a heal its harm set off, and a thief's by Life Theft
f, p, e1 = hand()
p.legendary["triumph"] = 20
p.hp = p.max_hp * 0.5
e1.hp = 1.0
from engine import effects as fx                                     # noqa: E402
fx.put_status(e1, "unraveled", 3, p)
combat.restore(f, e1, 40, line="e1 drinks deep")
mine = [x for x in f.facts if x.line == "e1 drinks deep"]
check("an Unraveled heal that kills, whose killer's Triumph heals: the words go on a heal fact on the one they name, not the killer's",
      not e1.alive and len(mine) == 1 and (mine[0].kind, mine[0].on, mine[0].figures) == ("heal", "e1", {})
      and any(x.kind == "heal" and x.on == "player" and "Triumph" in x.line for x in f.facts),
      [(x.kind, x.on, x.figures, x.line) for x in f.facts])
f, p, e1 = hand()
e1.hp = e1.max_hp * 0.5
p.hp = p.max_hp * 0.5
e1.counters["life_theft"] = "player"
combat.restore(f, e1, 10, line="e1 is mended")
mine = [x for x in f.facts if x.line == "e1 is mended"]
check("...and a heal drawn away by Life Theft: the words on the heal that happened, the thief's",
      len(mine) == 1 and (mine[0].kind, mine[0].on) == ("heal", "player") and mine[0].figures.get("hp", 0) > 0,
      [(x.kind, x.on, x.figures, x.line) for x in f.facts])

# ---- a crossing and a shove in one call: the zone is answered by the move that says where it ended
two = {"zones": {"a": ("the yard", []), "b": ("the bank", [])}, "edges": [("a", "b", ["open"])]}
f, p, e1 = hand(**two)
before, n0 = RF.snap(f), f.fact_seq
from engine import battlefield as bfm                                # noqa: E402
bfm.enter_zone(f, p, "b")
facts.write(f, "move", p, e1, "fell_back", why="shoved", line="player is driven back")
left = RF.answer(before, RF.snap(f), [x for x in f.facts if x.n > n0], "")
check("a crossing then a shove in one call: the zone's change is answered (the crossing's fact, not the shove's)", not left, left)

# ---- a foe with no way to its target (a field with no path between them; an archer whose mark is out of sight, so it goes to close
# the distance): its fallback words ("closes in") are no crossing and no frozen feet
f, p, e1 = hand(zones={"a": ("the yard", []), "b": ("the bank", []), "c": ("far", [])}, edges=[("a", "b", ["open"])])
e1.zone_id, e1.reach = "c", "ranged"
p.position_tags.append("concealed")
streams.begin(817, 3, "no way")
combat.enemy_turn(f, e1, random.Random(3))
mine = [x for x in f.facts if x.by == "e1" and x.line]
check("a foe that finds no way: its line is on a lost turn (out of reach), never a move crossed or frozen; every log line a fact's",
      mine and all(x.kind == "turn_lost" and x.why == "out_of_reach" for x in mine) and not any(differ(f.log, [x.line for x in f.facts if x.line])),
      ([(x.kind, x.result, x.why, x.line) for x in f.facts], f.log))

# ---- the sites_810 fights: each a fight built with record on; its whole log against all its facts
made = []
real_init = combat.Combat.__init__


def init(self, *a, **k):
    real_init(self, *a, **k)
    made.append(self)


combat.Combat.__init__ = init
held_out = sys.__stdout__
sys.__stdout__ = io.StringIO()
try:
    runpy.run_path(str(ROOT / "tools" / "sim" / "round_facts_sites_810_test.py"), run_name="__sites__")
except SystemExit:
    pass
finally:
    sys.__stdout__ = held_out
    combat.Combat.__init__ = real_init
sites = [f for f in made if f.record and f.log]
sites_bad = []
for f in sites:
    no_fact, no_log = differ(f.log, [x.line for x in f.facts if x.line])
    if no_fact or no_log:
        sites_bad.append((no_fact, no_log))
print(f"  sites_810: {len(sites)} fights with a log, {len(sites_bad)} whose log and facts differ", file=sys.__stdout__)
check("the sites_810 fights were played", len(sites) > 10, len(sites))
check("in every sites_810 fight, the log's lines are its facts' lines", not sites_bad, sites_bad[:5])

print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
