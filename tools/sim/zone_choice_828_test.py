"""(f828) A move names its zone (docs/design/42 row 2c, the choice), behind data/rules/combat.yaml move_names_zone, shipped off.

- Off: the fight's reading is asked exactly as pinned by digest (its request and its schema as at 14b98c5, its system text as f1057 left
  it, who names whom an item is for), and the intent carries no zone.
- On: the reading's answer has a zone, a closed list made this round from the zones the move's rule (engine/ways.py ways) allows
  the acting fighter now, a second character's fighter by its id too, "" for none; the request lists those places, each with its
  ground words and how it is reached, read from the Way; a frozen fighter is offered none.
- The answer becomes the move: a named zone a short form reaches plays exactly as that form does, over the move fixture's grounds;
  a joined zone no form reaches costs the action and draws parting blows by falling back's rule (move result `went`); a zone stale
  by the round is refused before it (no round played, the line's order still given), its words from data; the stub answers with a
  zone and the fighter goes there.
Run: python tools/sim/zone_choice_828_test.py"""
import hashlib
import json
import random
import sys
sys.path.insert(0, ".")
sys.path.insert(0, "tools/sim")
import simlib
stub = simlib.Stub("warrior", 3)
simlib.install(stub)
simlib.quiet_console()
import move_rule_814 as M                                          # noqa: E402
from engine import battlefield as bf, combat, effects as fx, streams, ways   # noqa: E402
from llm import contracts                                          # noqa: E402
from scenes import combat_prompts as cp, combat_scene as cs        # noqa: E402
from services.fight import FightSpec, RoundIntent                  # noqa: E402

bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


digest = lambda s: hashlib.sha256(s.encode()).hexdigest()[:16]
PINNED = {"system": "97164bed4d9067f0", "schema": "5c5054e34d113328", "request": "9c3bb1ff40990a4d"}     # at 14b98c5; the system text at f1057
SAMPLE = (["a1: Cut (damage)"], ["e1: wolf 1, close"], "I climb", ["healing draught"], ["ally_j: Jorn"])

check("the key ships off, read through its accessor", hasattr(combat, "move_names_zone") and combat.move_names_zone() is False,
      combat.RULES.get("move_names_zone"))
check("off: the reading's system text, schema and a request are byte for byte those pinned",
      digest(cp.INTERPRET_SYSTEM) == PINNED["system"] and digest(json.dumps(contracts.CombatIntent.model_json_schema(), sort_keys=True))
      == PINNED["schema"] and digest(cp.interpret_request(*SAMPLE)) == PINNED["request"])

# ---- a fight in the scene on ground with a way, a climb and a side zone
game = simlib.campaign("zone_choice_828", cls="warrior", seed=828, location="south_fields")
ws = game.scene
ws.enter("south_fields")
c1 = ws.player.character
c2, _ = simlib.make_character("mage", random.Random(5))
c2.id, c2.name = "p2", "Second"
svc = cs.service_of(ws, random.Random(11))
svc.characters = [c1, c2]
wolf = ws.world.bestiary["wolf"]
field = bf.Battlefield(zones={"a": bf.BattleZone(id="a", name="a small clearing"),
                              "r": bf.BattleZone(id="r", name="a rocky rise", tags=["elevated"]),
                              "c": bf.BattleZone(id="c", name="fallen timber", tags=["cover"]),
                              "d": bf.BattleZone(id="d", name="the far bank")},
                       edges=[bf.BattleEdge(a="a", b="r", tags=["climb"]), bf.BattleEdge(a="a", b="c"), bf.BattleEdge(a="c", b="d")],
                       start="a")
foes = [combat.fighter_from_creature(wolf, 1, "normal", "e1", "wolf 1", "near")]
fight, _ = svc.begin(FightSpec(creature=wolf, enemies=foes, battlefield=field, place="the test ground"))
sc = cs.CombatScene(ws, fight, wolf.name)
ws.combat = sc
for x in fight.fighters:
    x.zone_id = "a"
fight.get("p2").zone_id = "c"
asked = []
real_generate = cs.generate


def capture(task, system, request, schema, **k):
    asked.append((task, system, request, schema))
    return real_generate(task, system, request, schema, **k)


cs.generate = capture
stub.a_CombatIntent = lambda u, k: {"kind": "attack", "target": "e1"}
sc.interpret("I strike")
task, system, request, schema = asked[-1]
check("off: the scene asks with the first system text and the plain contract, and its request lists no places",
      system == cp.INTERPRET_SYSTEM and schema is contracts.CombatIntent and "PLACES" not in request)
check("off: a round's intent carries no zone", RoundIntent.of(contracts.CombatIntent(kind="move", move="back"), "x").zone == "")

combat.RULES["move_names_zone"] = True
try:
    sc.interpret("I go over to the fallen timber")
    task, system, request, schema = asked[-1]
    allowed = [w for w in ways.ways(fight, "player") if w.ok]
    enum = schema.model_json_schema()["properties"]["zone"].get("enum")
    check("on: the zone's closed list is exactly the zones the rule allows this fighter now, and none",
          enum == ["", *[w.to for w in allowed]] and set(enum) == {"", "r", "c"} and schema.model_json_schema()["title"] == "CombatIntent", enum)
    check("on: the second system text, with the zone's line; the first untouched",
          system == cp.INTERPRET_SYSTEM_ZONES and system != cp.INTERPRET_SYSTEM and digest(cp.INTERPRET_SYSTEM) == PINNED["system"])
    lines = [l.strip() for l in request.split("PLACES YOU CAN GO")[1].split("\n\n")[0].splitlines()[1:]]
    want = [f"{w.to}: {bf.ground_words(field.zones[w.to])}, {combat.RULES['move_ways'][w.by]}" for w in allowed]
    check("on: each place is offered with its ground words and how it is reached, as its Way says", lines == want, (lines, want))
    second = [w.to for w in svc.zones_for(fight, "p2")]
    check("on: a second character's fighter is offered its own zones, by its id", second == [w.to for w in ways.ways(fight, "p2") if w.ok]
          and set(second) == {"a", "d"}, second)
    fx.put_status(fight.player, "frostwelded", 3)
    sc.interpret("I go up the rise")
    zprop = asked[-1][3].model_json_schema()["properties"]["zone"]
    check("on: a frozen fighter is offered nothing it cannot reach", zprop.get("enum", [zprop.get("const")]) == [""]
          and "PLACES" not in asked[-1][2], asked[-1][3].model_json_schema()["properties"]["zone"])
    fx.lose(fight, fight.player, "frostwelded", "test")

    # ---- the stub answers with a zone: the fighter goes there
    stub.a_CombatIntent = lambda u, k: {"kind": "move", "zone": "r", "target": "e1"}
    r0 = fight.round
    sc.turn("I climb up onto the rocky rise")
    check("on: the stub answers with the rise's id, and the fighter climbs to it as high ground does", fight.player.zone_id == "r"
          and "elevated" in fight.player.position_tags and fight.round == r0 + 1, (fight.player.zone_id, fight.round))

    # ---- a zone stale by the round: refused before it, the line's order still given
    jorn = combat.Fighter(id="ally_jorn", name="Jorn", side="ally", level=3, attrs={a: 10 for a in combat.ATTRIBUTES}, hp=30, max_hp=30,
                          ally_role="fighter", zone_id=fight.player.zone_id, row="front")
    fight.fighters.append(jorn)
    notes = []
    cs.console.put("note", lambda s, *a, **k: notes.append(s))

    def stale(u, k):
        fx.put_status(fight.player, "frostwelded", 3)        # offered when read, frozen by the round
        return {"kind": "move", "zone": "a", "target": "e1"}
    stub.a_CombatIntent = stale
    r0, hp0 = fight.round, fight.player.hp
    sc.turn("Jorn, guard me. I go back down to the clearing.")
    check("a zone stale by the round is refused before it in the frozen words, no round played, the line's order still given",
          notes[-1:] == ["You cannot move: frozen to the ground."] and fight.round == r0 and fight.player.hp == hp0 and jorn.order == "guard",
          (notes, fight.round, jorn.order))
    fx.lose(fight, fight.player, "frostwelded", "test")
    from engine import told
    for zone, said in (("d", told.say("zone_not_near", fight.round, zone="the far bank")), ("nowhere", "You know of no such way from here.")):
        out = svc.round(fight, RoundIntent(kind="move", zone=zone, words="I go"))
        check(f"a zone not joined to the fighter's ({zone}) is refused before the round, in its words from data",
              out.kind == "refused" and out.notes == [said] and fight.round == r0, (out.kind, out.notes))
finally:
    combat.RULES["move_names_zone"] = False
    cs.generate = real_generate


# ---- a named zone a short form reaches plays exactly as that form; an unreached joined zone costs the action and the blows
def play(case: dict, intent) -> dict:
    streams.begin(814, 1000 * (case["seed"] + 1), f"case:{case['id']}")
    f, _p = M.build(case)
    out = M.service(random.Random(8140 + case["seed"])).round(f, intent)
    return M.snap(f, out)


same, compared = [], 0
for c in M.cases():
    if c["act"] not in ("closer", "back", "high_ground") or c["setup"] == "shift":
        continue
    form = play(c, M.intent_of(c))
    if form["outcome"]["kind"] != "round":
        continue
    streams.begin(814, 1000 * (c["seed"] + 1), f"case:{c['id']}")
    f, p = M.build(c)
    begun = combat.turn_begun(f, p.id, random.Random(8140 + c["seed"]))
    w = ways.form_way(begun, p.id, c["act"], "e1") if begun is not None else None
    if w is None or w.to == p.zone_id or ways.way(begun, p.id, w.to, "e1").form != c["act"]:
        continue
    compared += 1
    named = play(c, RoundIntent(kind="move", zone=w.to, target="e1", words="I go there"))
    if named != form:
        same.append((c["id"], M.first_difference(form, named)))
check(f"a named zone a short form reaches plays as that form, state, log, story, told, facts and hits ({compared} cases)",
      compared > 20 and not same, same[:3])
for setup, blows in (("engaged", ["e1"]), ("holder", []), ("two_foes", ["e1", "e2"])):
    c = {"id": f"three/{setup}/went", "field": "three", "setup": setup, "act": "closer", "seed": 0}
    got = play(c, RoundIntent(kind="move", zone="c", target="e1", words="I go to the cover"))
    struck = [l.split(" ")[0] for l in got["log"] if " cuts at the retreating player" in l]
    went = [x for x in got["facts"] if x["kind"] == "move" and x["result"] == "went"]
    check(f"an unreached joined zone ({setup}): the action spent going there, the parting blows by falling back's rule ({blows})",
          got["fighters"]["player"]["zone_id"] == "c" and struck == blows and went and went[0]["figures"] == {"to": "c"}
          and got["outcome"]["kind"] == "round" and got["round"] == 3, (got["fighters"]["player"]["zone_id"], struck, got["log"][:4]))

# ---- the closed list against grounds written out by hand, not read back from the rule
for fld, setup, want in (("blocked", "engaged", []), ("on_rise", "engaged", ["a"]), ("climb", "engaged", ["r"]), ("three", "engaged", ["b", "c"])):
    f, p = M.build({"id": "x", "field": fld, "setup": setup, "act": "closer", "seed": 0})
    got = [w.to for w in M.service(random.Random(1)).zones_for(f)]
    check(f"the zones offered on {fld}: {want or 'none'} (a blocked way joins nothing; from the rise, the clearing below)", got == want, got)

# ---- a named zone act_move cannot go to, met past the refusal: no move, never another, the game's own fault, no crash
from engine import crashlog                                       # noqa: E402
faults = []
held_record = crashlog.record
crashlog.record = lambda exc, where, **k: faults.append(where)
try:
    for fld, setup, zone, result in (("chain", "engaged", "c", "none_here"), ("rise_open", "frozen", "r", "frozen")):
        f, p = M.build({"id": "x", "field": fld, "setup": setup, "act": "closer", "seed": 0})
        before = (p.zone_id, p.row, list(p.engaged_with))
        n0 = f.fact_seq
        combat.act_move(f, p, "closer", f.get("e1"), zone=zone)
        mine = [x for x in f.facts if x.n > n0 and x.kind == "move"]
        check(f"act_move with a zone it cannot reach ({fld}, {zone}): no move made, none other played, said, kept as a fault",
              (p.zone_id, p.row, list(p.engaged_with)) == before and [x.result for x in mine] == [result] and mine[0].what == zone
              and faults[-1:] == ["fight named zone"] and bool(mine[0].line), ([(x.result, x.line) for x in mine], faults))
finally:
    crashlog.record = held_record

print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
