"""(f814) One rule for a move and one for a wind-up's miss (docs/design/42 row 2c), drawn out with no outcome changed, and the
refusal before the round.

- The moves' fixture (tools/sim/move_rule_814.py, recorded on the code before the rule was drawn out): every case plays as it did,
  state, log, story, the player's notes and hits, but for the cases the refusal changes by design, named here from the case's own
  ground and setup (never from the rule): high ground asked for with none here or joined as the turn will find the fighter, and a
  frozen fighter's move as the action that would leave its zone or fall back, frozen still when its turn starts. Those are refused
  before the round with the reason, no round played and nothing changed. Facts are the recorded ones but for the move lines once
  written bare to the log, each now a fact's line, one fact for one such line, with the result and the zones of what happened.
- The refusal asks of the fight as the turn will find it (combat.turn_begun): frostweld wearing off at the turn's start lets the move
  be played; still frozen, it is refused, again when asked again, and the status is untouched; a shadow's pull home counts; a line
  with a movement ability plays as before; the copy rolls the turn's own die and leaves the live die and the game's streams as they
  were.
- The rule says what the round did; engine/combat.py wind_up says what resolve_telegraph decided, for every wind-up case.
- Through the scene, a refused move plays no round and changes nothing but what the line's free part does (a companion's order
  is still given), by fighter id for a second character's fighter too. A fighter not in the fight cannot move, and nothing breaks for it.
- engine/ways.py is pure (no dice, no writes) and names no player.
Run: python tools/sim/move_rule_814_test.py"""
import random
import re
import sys
from pathlib import Path
sys.path.insert(0, ".")
sys.path.insert(0, "tools/sim")
import simlib
stub = simlib.Stub("warrior", 3)
simlib.install(stub)
simlib.quiet_console()
import move_rule_814 as M                                          # noqa: E402

bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


NO_HIGH = {"one", "open2", "hard", "blocked", "three", "chain", "none"}     # no elevated zone here or joined by a way
CLIMBABLE = {"climb", "rise_open"}                                 # an elevated zone joined to the player's
FROZEN_AT_TURN = {"frozen", "frozen_apart", "frost2"}               # frostweld 3 or 2: still on when the turn starts (1 wears off)
NO_HIGH_LINE = "You look for higher ground, but this place offers none."
FROZEN_LINE = "You cannot move: frozen to the ground."


def refused_by_design(case: dict) -> str:
    """The reason a case is refused before its round, from its own ground and setup; '' for a case that plays as recorded."""
    act, fld, setup = case["act"], case["field"], case["setup"]
    if setup == "shift":
        return ""                                                  # a movement goes first: the line plays as it did
    if act == "high_ground" and (fld in NO_HIGH or setup == "shadow_away"):
        return NO_HIGH_LINE                                        # (pulled home to a zone with no rise near)
    if setup in FROZEN_AT_TURN and (act == "back" or (act == "high_ground" and fld in CLIMBABLE)
                                    or (act == "closer" and setup == "frozen_apart")):
        return FROZEN_LINE                                         # closing on a foe in its own zone, or up where it stands, moves nothing
    return ""


def expected_result(line: str) -> str:
    if "frozen to the ground" in line:
        return "frozen"
    if line.endswith(" takes the high ground"):
        return "high_ground"
    return "fell_back" if " falls back" in line else "closed_in"


def facts_match(old: list, new: list, old_log: list, start: str) -> str:
    """'' when the new facts are the old, numbering aside, but for the move lines once written bare: each such line now a fact's, one
    fact for one line (on the fact beside it, or a move fact of its own whose result and zones are what happened: frozen from and
    to the zone it stood in)."""
    plain = lambda x, *drop: {k: v for k, v in x.items() if k not in ("n",) + drop}
    bare = list(old_log)
    for x in old:
        if x.get("line") in bare:
            bare.remove(x["line"])
    left = [plain(x) for x in old]
    zone = start
    for x in new:
        if x["kind"] == "move" and x["by"] == "player" and x["result"] == "crossed":
            zone = x["figures"]["to"]
        if plain(x) in left:
            left.remove(plain(x))
            continue
        if not x["line"] or x["line"] not in bare:
            return f"a fact not recorded: {x}"
        bare.remove(x["line"])
        twin = next((o for o in left if o.get("line") == "" and plain(o, "line") == plain(x, "line")), None)
        if twin is not None:
            left.remove(twin)
            continue
        if not (x["kind"] == "move" and x["by"] == "player"):
            continue                                       # (f817) a line once bare on a fact of its own (row 2f), the log unchanged
        want =({"from": zone, "to": zone}, "frozen") if x["result"] == "frozen" else ({"to": zone}, expected_result(x["line"]))
        if (x["figures"], x["result"]) != want or (x["result"] == "frozen" and "frostwelded" not in M_frozen[0]):
            return f"a move fact of the wrong result or zones: {x}, wanted {want}"
    return f"recorded facts not written: {left}" if left else ""


M_frozen = [set()]                                                 # the player's statuses before the case's round

# ---- the fixture: every case as recorded, the refused ones as designed
try:
    from engine import ways
except ImportError as e:
    ways = None
    check("engine/ways.py holds the move's rule", False, e)

old = M.load()
cases = M.cases()
check(f"(the fixture holds the grid's {len(cases)} cases)", set(old) == {c["id"] for c in cases}, len(old))
designed = [c for c in cases if refused_by_design(c)]
check("(the grid meets both refusals: no high ground, and a frozen fighter)",
      {refused_by_design(c) for c in designed} == {NO_HIGH_LINE, FROZEN_LINE}, len(designed))
same, wrong, refused_right, added = 0, [], 0, 0
for c in cases:
    new = M.play(c)
    rec = old[c["id"]]
    why = refused_by_design(c)
    if why:
        a, b = new["after"], rec["before"]
        ok = (a["outcome"] == {"kind": "refused", "notes": [why], "over": ""} and a["round"] == b["round"]
              and a["fighters"] == b["fighters"] and not (a["log"] or a["story"] or a["told"] or a["hits"]) and a["facts"] == b["facts"])
        refused_right += ok
        if not ok:
            wrong.append((c["id"], M.first_difference(rec["after"], a)))
        continue
    a, b = new["after"], rec["after"]
    M_frozen[0] = set(rec["before"]["fighters"]["player"]["statuses"])
    d = M.first_difference({k: v for k, v in b.items() if k != "facts"}, {k: v for k, v in a.items() if k != "facts"}) \
        or facts_match(b["facts"], a["facts"], b["log"], rec["before"]["fighters"]["player"]["zone_id"]) \
        or M.first_difference(rec["before"], new["before"])
    added += len(a["facts"]) - len(b["facts"])
    if d:
        wrong.append((c["id"], d))
    else:
        same += 1
check(f"every case the refusal does not reach plays as recorded ({same} of {len(cases) - len(designed)})",
      same == len(cases) - len(designed), [w for w in wrong if not refused_by_design(next(c for c in cases if c["id"] == w[0]))][:4])
check(f"...and each refused case ({len(designed)}) is refused before its round with its reason: no round, nothing changed",
      refused_right == len(designed), [w for w in wrong if refused_by_design(next(c for c in cases if c["id"] == w[0]))][:3])
check(f"(the move lines once bare are facts now: {added} facts more over the grid)", added > 0, added)
for cid, result in (("open2/frozen_apart/withdraw", "frozen"), ("open2/frozen_apart/advance", "frozen"), ("chain/apart/withdraw", "fell_back")):
    got = [(x["result"], x["figures"]) for x in M.play(next(c for c in cases if c["id"] == cid))["after"]["facts"]
           if x["kind"] == "move" and x["by"] == "player" and x["line"]]
    check(f"{cid}: the step's fact is {result}, its zones what happened", got and got[0][0] == result    # (f816) the step's is the first:
          and (result != "frozen" or got[0][1] == {"from": "a", "to": "a"}), got)                    # a crossing the blow then makes is worded too


# ---- the turn as it will begin: what its start changes counts, and the copy leaves nothing behind
def begun_of(c: dict):
    from engine import combat, streams
    streams.begin(814, 1000 * (c["seed"] + 1), f"case:{c['id']}")
    f, p = M.build(c)
    return f, p, combat.turn_begun(f, p.id, random.Random(8140 + c["seed"]))


if ways is not None:
    from engine import combat, streams
    from services.fight import RoundIntent
    case = lambda cid: next(c for c in cases if c["id"] == cid)
    for cid in ("open2/frost2/back", "climb/frost2/high_ground"):
        streams.begin(814, 1, cid)
        f, p = M.build(case(cid))
        svc = M.service(random.Random(3))
        it = M.intent_of(case(cid))
        outs = [svc.round(f, it) for _ in range(3)]
        check(f"{cid}: still frozen at the turn's start, refused, and again each time asked, the status untouched",
              all(o.kind == "refused" and o.notes == [FROZEN_LINE] for o in outs) and p.statuses.get("frostwelded") == 2
              and f.round == 2, ([o.kind for o in outs], p.statuses))
    for cid in ("open2/frost1/back", "climb/frost1/high_ground", "far_rise/shadow_home/high_ground", "far_rise/shift/high_ground"):
        got = M.play(case(cid))["after"]
        check(f"{cid}: the turn's start or the movement first makes the move possible: played (the grid holds it to the recording)",
              got["outcome"]["kind"] == "round", got["outcome"])
    check("...frostweld at 1 wears off and the fall back is played; a pull home to the rise lets it be taken; a movement first is kept",
          M.play(case("climb/frost1/high_ground"))["after"]["fighters"]["player"]["zone_id"] == "r"
          and M.play(case("far_rise/shadow_home/high_ground"))["after"]["fighters"]["player"]["zone_id"] == "r"
          and M.play(case("far_rise/shift/high_ground"))["after"]["fighters"]["player"]["zone_id"] == "r", "")
    f, p = M.build(case("open2/engaged/back"))
    die = random.Random(5)
    state, held = die.getstate(), streams.snapshot()
    dump = f.model_dump_json()
    combat.turn_begun(f, p.id, die)
    check("the copy of the turn's start leaves the live fight, its die and the game's streams as they were",
          die.getstate() == state and streams.snapshot() == held and f.model_dump_json() == dump)
    alike = []
    for c in cases:
        if c["setup"] in ("shift",):
            continue
        streams.begin(814, 1000 * (c["seed"] + 1), f"case:{c['id']}")
        f, p = M.build(c)
        c2 = combat.turn_begun(f, p.id, random.Random(8140 + c["seed"]))
        streams.begin(814, 1000 * (c["seed"] + 1), f"case:{c['id']}")
        g, q = M.build(c)
        live = combat.start_turn(q, g, random.Random(8140 + c["seed"]))
        look = lambda fight: [(x.id, round(x.hp, 2), x.zone_id, x.row, sorted(x.statuses.items()), sorted(x.position_tags)) for x in fight.fighters]
        if (c2 is None) != (not live or g.over or not q.alive) or (c2 is not None and look(c2) != look(g)):
            alike.append(c["id"])
    check("for every case, the copy's turn start finds the fighters as the live turn's start leaves them, its die rolled the same",
          not alike, alike[:3])


# ---- the rule says what the round did
def parting_of(log: list) -> set:
    return {m.group(1) for line in log for m in [re.match(r"(\S+) cuts at the retreating player", line)] if m}


def blows_order(log: list) -> list:
    return [m.group(1) for line in log for m in [re.match(r"(\S+) cuts at the retreating player", line)] if m]


if ways is not None:
    said = []
    for c in cases:
        if refused_by_design(c) or c["setup"] == "shift" or c["act"] not in ("closer", "back", "high_ground", "advance", "withdraw"):
            continue
        f, p, b = begun_of(c)
        if b is None:
            continue
        rec = old[c["id"]]["after"]
        after = rec["fighters"]["player"]
        story = " ".join(rec["story"])
        if c["act"] in ("closer", "back", "high_ground"):
            w = ways.form_way(b, p.id, c["act"], "e1")
            if not (w.ok and w.to == after["zone_id"] and list(w.parting) == blows_order(rec["log"]) and w.cost == "action"
                    and w.form == c["act"]):
                said.append((c["id"], w, after["zone_id"], blows_order(rec["log"])))
        elif c["act"] == "withdraw":
            leave = ways.leaving(b, p.id)
            costed = "backing away is the work of the round" in story.lower()
            if leave.step_free == costed or (costed and list(leave.parting) != blows_order(rec["log"])):
                said.append((c["id"], leave, costed))
        else:
            from engine import battlefield as bf
            how = ways.advance(b, p.id)
            stepped = not bf.attack_access(b, b.get("player"), b.get("e1")).ok      # (f670) already in reach, no step is taken
            if stepped and ((how == "action") != ("in that armor, moving is the work of the round" in story.lower())
                            or (how == "none") != (c["setup"] == "pinned")):
                said.append((c["id"], how))
    check("for every move, step and fall back, the rule names the zone it ended in, who struck as it left, in order, and what it cost",
          not said, said[:3])

    f, p = M.build({"field": "three", "setup": "apart", "act": "closer", "seed": 0, "id": "x"})
    near = {w.to: w for w in ways.ways(f, p.id, "e1")}
    check("the zones near the fighter are those a way joins to its own, each with its way, its cost and the short form that goes there",
          set(near) == {"b", "c"} and all(w.ok and w.by == "step" and w.cost == "action" and not w.parting for w in near.values())
          and near["b"].form == "closer" and near["c"].form == "", near)
    f, p = M.build({"field": "climb", "setup": "holder", "act": "closer", "seed": 0, "id": "x"})
    w = ways.way(f, p.id, "r")
    check("a climb to a rise is hard going, the action, high ground's form, and draws no blow as climbing does not",
          w.ok and w.by == "hard" and w.cost == "action" and not w.parting and w.form == "high_ground", w)
    f, p = M.build({"field": "three", "setup": "holder", "act": "closer", "seed": 0, "id": "x"})
    w = ways.way(f, p.id, "c")
    check("a zone no short form reaches is the action, free of blows behind an ally's line (retreat's rule), named",
          w.ok and w.form == "" and w.cost == "action" and w.held_by == "h1" and not w.parting, w)
    f, p = M.build({"field": "three", "setup": "engaged", "act": "closer", "seed": 0, "id": "x"})
    w = ways.way(f, p.id, "c")
    check("...and with no line to hold for them, whoever is on them strikes", w.ok and w.parting == ("e1",) and w.held_by == "", w)
    f, p = M.build({"field": "blocked", "setup": "engaged", "act": "closer", "seed": 0, "id": "x"})
    check("a zone behind a blocked way is not a move from here", not ways.way(f, p.id, "r").ok and ways.way(f, p.id, "r").why == "not_joined"
          and not ways.ways(f, p.id), ways.way(f, p.id, "r"))
    f, p = M.build({"field": "rise_open", "setup": "frozen", "act": "closer", "seed": 0, "id": "x"})
    check("a frozen fighter may go nowhere", ways.way(f, p.id, "r").why == "frozen" and not ways.way(f, p.id, "r").ok, ways.way(f, p.id, "r"))
    f, p = M.build({"field": "open2", "setup": "holder", "act": "closer", "seed": 0, "id": "x"})
    leave = ways.leaving(f, p.id)
    check("leaving keeps both answers: a step back counts the fighter's own line, the action's an ally's only",
          leave.step_free and leave.step_held_by == "player" and leave.held_by == "h1" and not leave.parting, leave)
    f, p = M.build({"field": "open2", "setup": "engaged", "act": "closer", "seed": 0, "id": "x"})
    leave = ways.leaving(f, p.id)
    check("...alone, the step back is free on its own line, and the action's draws the blow", leave.step_free and leave.step_held_by == "player"
          and leave.parting == ("e1",) and leave.held_by == "", leave)

    # a fighter not in the fight cannot move, and nothing breaks for it
    from engine import battlefield as bf
    f, p = M.build({"field": "open2", "setup": "engaged", "act": "closer", "seed": 0, "id": "x"})
    ghost = M._man("ghost", "player")
    ghost.zone_id = "a"
    check("a fighter not in the fight cannot move: the rule says so, and a step or a fall back for it does nothing",
          ways.form_way(f, "ghost", "back").why == "not_in_fight" and ways.way(f, "ghost", "b").why == "not_in_fight"
          and ways.leaving(f, "ghost") == ways.NOWHERE and ways.advance(f, "ghost") == "none" and ways.ways(f, "ghost") == []
          and combat.advance_step(f, ghost, f.get("e1")) == "" and bf.withdraw(f, ghost) == "" and ghost.zone_id == "a", "")

    # ---- the wind-up's rule says what resolve_telegraph decides
    told = []
    for c in cases:
        if not c["setup"].startswith("windup") or c["act"] != "closer":
            continue
        for moved in (False, True):
            f, p = M.build(c)
            e = f.get("e1")
            if moved:
                p.move_round = f.round
                bf.disengage(f, e, p)
            w = combat.wind_up(f, "e1")
            n0 = f.fact_seq
            combat.resolve_telegraph(f, e, random.Random(1))
            fact = next((x for x in f.facts if x.n > n0 and x.kind == "winding"), None)
            got = (fact.result, fact.why, fact.on) if fact else None
            want = {"landed": ("landed", "", w.taker), "taken": ("taken", "", w.taker), "moved": ("missed", "moved", w.taker),
                    "out_of_reach": ("missed", "out_of_reach", w.taker), "gone": ("missed", "gone", w.meant)}[w.now]
            t = f.get(w.taker)
            dodge = t.pace != "slow" or "read_the_wind" in combat.mechanics(t, f)
            if got != want or w.meant != "player" or w.lands_round != 2 or w.dodge != dodge:
                told.append((c["id"], moved, w, got))
    check("for every wind-up, moved and not, wind_up names who takes it and whether it misses as resolve_telegraph decides", not told, told[:3])
    f, p = M.build({"field": "open2", "setup": "windup_cover", "act": "closer", "seed": 0, "id": "x"})
    w = combat.wind_up(f, "e1")
    check("...a coverer standing by takes it, and is named", w.taker == "h1" and w.cover == "h1" and w.now == "taken", w)

# ---- through the scene: refused, nothing of the line applied, its words; by fighter id, for a second character's fighter too
from engine import battlefield_builder as bb, combat as C                       # noqa: E402
from engine import effects as fx                                                # noqa: E402
from llm.contracts import CombatIntent                                         # noqa: E402
from scenes import combat_scene as cs                                          # noqa: E402
from services.fight import FightSpec, RoundIntent                              # noqa: E402

game = simlib.campaign("move_rule_814", cls="warrior", seed=814, location="south_fields")
ws = game.scene
ws.enter("south_fields")
c1 = ws.player.character
c2, _ = simlib.make_character("mage", random.Random(5))
c2.id, c2.name = "p2", "Second"
svc = cs.service_of(ws, random.Random(11))
svc.characters = [c1, c2]
wolf = ws.world.bestiary["wolf"]
foes = [C.fighter_from_creature(wolf, 1, "normal", "e1", "wolf 1", "near")]
fight, _ = svc.begin(FightSpec(creature=wolf, enemies=foes, battlefield=bb.duel_ground(), place="the test ground"))
sc = cs.CombatScene(ws, fight, wolf.name)
ws.combat = sc
jorn = C.Fighter(id="ally_jorn", name="Jorn", side="ally", level=3, attrs={a: 10 for a in C.ATTRIBUTES}, hp=30, max_hp=30,
                 ally_role="fighter", zone_id=fight.player.zone_id, row="front")
fight.fighters.append(jorn)
ws.store.save_combat(sc.to_json())
notes = []
cs.console.put("note", lambda s, *a, **k: notes.append(s))
stub.a_CombatIntent = lambda u, k: {"kind": "move", "move": "high_ground"}
from engine import streams                                                     # noqa: E402
state = lambda: ([(x.id, x.hp, x.zone_id, x.row, dict(x.statuses), list(x.position_tags), list(x.engaged_with), x.move_round,
                   dict(x.counters)) for x in fight.fighters], [x.model_dump() for x in fight.facts], list(fight.log), fight.round)
before, die0 = state(), streams.get("combat").getstate()
sc.turn("Jorn, guard me. I take the high ground.")
check("a line whose move is refused still gives its order (an order costs no turn), then refuses the move in its words: no round, "
      "the fighters, facts, log and dice as they were but for the order",
      jorn.order == "guard" and notes.count(NO_HIGH_LINE) == 1 and notes[-1] == NO_HIGH_LINE and state() == before
      and streams.get("combat").getstate() == die0, (notes, jorn.order))
notes.clear()
stub.a_CombatIntent = lambda u, k: {"kind": "move", "move": "back"}
r1 = fight.round
sc.turn("Jorn, guard me. I fall back.")
check("...and a line whose move can be made gives the order and plays the round, as before", jorn.order == "guard" and fight.round == r1 + 1,
      (jorn.order, fight.round, notes))
r0, hp0, n0 = fight.round, fight.player.hp, fight.fact_seq
notes.clear()
sc.act(CombatIntent(kind="move", move="high_ground"), "I get up on the high ground")
check("through the scene, high ground on bare ground is refused in its words and no round is played",
      notes == [NO_HIGH_LINE] and fight.round == r0 and fight.player.hp == hp0 and fight.fact_seq == n0, (notes, fight.round, r0))
second = fight.get("p2")
fx.put_status(second, "frostwelded", 3)
out = svc.round(fight, RoundIntent(kind="move", move="back", actor="p2", words="I fall back"))
check("a second character's frozen fighter, by its id, is refused in its own words, and the first is not",
      out.kind == "refused" and out.notes == [FROZEN_LINE] and fight.round == r0, (out.kind, out.notes))
r1 = fight.round
out = svc.round(fight, RoundIntent(kind="move", move="back", words="I fall back"))
check("...the acting character's own fighter, not frozen, falls back and the round is played", out.kind == "round" and fight.round == r1 + 1,
      (out.kind, fight.round))

# ---- engine/ways.py is pure and names no player
src = (Path(__file__).resolve().parent.parent.parent / "engine" / "ways.py").read_text(encoding="utf-8") if ways else ""
import ast                                                                       # noqa: E402
impure = []
for node in ast.walk(ast.parse(src or "x")):
    if isinstance(node, ast.Name) and node.id in ("rng", "random", "dice", "streams", "facts"):
        impure.append(node.id)
    elif isinstance(node, ast.Attribute) and node.attr == "player":
        impure.append(".player")
    elif isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr in (
            "append", "insert", "pop", "write", "tell", "enter_zone", "engage", "disengage", "release", "gain", "lose", "to_row"):
        impure.append(node.func.attr)
    elif isinstance(node, (ast.Assign, ast.AugAssign)) and any(isinstance(t, (ast.Attribute, ast.Subscript))
                                                                for t in (node.targets if isinstance(node, ast.Assign) else [node.target])):
        impure.append("an assignment into something")
check("engine/ways.py rolls no die, writes nothing and names no player", bool(src) and not impure, impure)

print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
