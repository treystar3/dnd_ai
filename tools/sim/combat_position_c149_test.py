"""(c149) Explicit tactical destinations survive the reading and the published round is checked against the position it committed."""
import json
import random
import sys
from pathlib import Path

sys.path.insert(0, ".")
import simlib
from engine import battlefield as bf, combat
from scenes import combat_scene as cs
from services.fight import FightSpec

stub = simlib.Stub("warrior", 149)
simlib.install(stub)
shown = simlib.quiet_console()
game = simlib.campaign("position_c149", seed=149, location="south_fields")
ws = game.scene
ws.enter("south_fields")
ws.recent_narration.clear()
bad = []


def check(label, condition):
    print(("ok   " if condition else "FAIL ") + label, file=sys.__stdout__)
    if not condition:
        bad.append(label)


def scene():
    field = bf.Battlefield(
        zones={z: bf.BattleZone(id=z, name=name, tags=tags) for z, name, tags in
               (("s", "the street", ["open"]), ("w", "the western archway", ["cover", "narrow"]),
                ("e", "the eastern archway", ["cover"]), ("b", "the far bank", ["open"]))},
        edges=[bf.BattleEdge(a="s", b="w"), bf.BattleEdge(a="s", b="e"),
               bf.BattleEdge(a="s", b="b", tags=["blocked"])], start="s")
    wolf = ws.world.bestiary["wolf"]
    foe = combat.fighter_from_creature(wolf, 1, "normal", "e1", "wolf", "near")
    fight, _ = cs.service_of(ws, random.Random(149)).begin(FightSpec(creature=wolf, enemies=[foe], battlefield=field))
    for fighter in fight.fighters:
        fighter.zone_id = "s"
    ws.combat = cs.CombatScene(ws, fight, wolf.name)
    ws.recent_narration.clear()
    return ws.combat


check("control ships off", combat.RULES.get("position_passage") == "off" and not combat.move_names_zone())
combat.RULES["move_names_zone"] = True
stub.a_CombatIntent = lambda u, k: {"kind": "move", "move": "closer"}
stub.a_Narration = lambda u, k: {"text": "The wolf shifts its weight."}
for words, dest in (("I move into the western archway.", "w"), ("I move onto the far bank.", None),
                    ("I move into the archway.", None), ("I move into the watchtower.", None),
                    ("I move to the place next to the western archway.", None), ("I run to the northern archway.", None),
                    ("I move into the street.", None), ("I close in on the wolf.", "s")):
    fight = scene()
    before = fight.fight.round
    original_hp = fight.fight.player.hp
    shown.clear()
    fight.turn(words)
    check(words, fight.fight.player.zone_id == (dest or "s") and fight.fight.round == before + int(dest is not None)
          and (dest is not None or (original_hp == fight.fight.player.hp and any(kind == "note" for kind, _ in shown))))

for words, reading, answer in (
        ("Move into the western archway?", "talk", "pane"),
        ("Move into the western archway?", "move", "pane"),
        ("Could I enter the eastern archway?", "move", "pane"),
        ("What if I were to move onto the far bank?", "move", "far bank"),
        ("I might step behind the western archway.", "move", "pane"),
        ("I am thinking about moving to cover.", "move", "pane"),
        ("If I move into the western archway, can the wolf follow?", "move", "pane"),
        ("I do not move into the eastern archway.", "move", "pane"),
        ("Don't step behind the western archway.", "move", "pane"),
        ("Is the far bank reachable from here?", "move", "far bank"),
        ("Can I reach the watchtower?", "move", "no such way")):
    sc = scene()
    panes = []
    cs.console.put("combat_state", lambda data: panes.append(data) or True)
    stub.a_CombatIntent = lambda u,k: {"kind": reading, "move": "back"} if reading == "move" else {"kind": "talk"}
    shown.clear()
    ws.store.save_combat(sc.to_json())
    before = sc.to_json()
    time_before = ws.minutes
    ws.play(words)
    check(f"{reading}: {words} shows availability and spends no round", ws.combat.to_json() == before
          and ws.minutes == time_before and ((any(p and p.get("ground", {}).get("near") for p in panes)
          and not any(k == "note" and "no such way" in t for k,t in shown)) if answer == "pane"
          else any(k == "note" and answer in t for k,t in shown)))
cs.console.put("combat_state", lambda _data: False)
sc = scene()
stub.a_CombatIntent = lambda u,k: {"kind": "move", "move": "closer"}
ws.store.save_combat(sc.to_json())
ws.play("I move into the western archway. Is there cover here?")
check("a separate question after a clear commitment preserves the requested move",
      ws.combat.fight.player.zone_id == "w" and ws.combat.fight.round == 2)

SCENE = "You press back against the cold stone of the western archway."
TRUTH = "Your boots scuff the street. The western archway is still across the way."
for mode, drafts, expected in (("off", [SCENE], SCENE), ("count", [SCENE], SCENE),
                               ("retry", [SCENE, TRUTH], TRUTH), ("retry", [SCENE, SCENE], SCENE)):
    s = scene()
    combat.RULES["position_passage"] = mode
    stub.a_CombatIntent = lambda u, k: {"kind": "defend"}
    requests = []
    def write(u, k):
        requests.append(k["messages"][1]["content"])
        return {"text": drafts[min(len(requests)-1, len(drafts)-1)]}
    stub.a_Narration = write
    shown.clear()
    ws.store.save_combat(s.to_json())
    ws.play("I brace myself.")
    texts = [t for kind, t in shown if kind == "narrate"]
    check(f"{mode}, {len(drafts)} draft(s), correct page and count", len(requests) == len(drafts)
          and any(expected.rstrip(".") in t for t in texts) and s.fight.player.zone_id == "s")
    if mode != "off":
        check("source-bound position supplied", "COMMITTED POSITION" in requests[0])

from core import paths
import config
logged = [json.loads(line) for line in paths.written(config.LOG_PATH).read_text(encoding="utf-8").splitlines()]
decisions = [check["decision"] for row in logged for check in row.get("passage_checks", ()) if check["check"] == "Position.check"]
check("counted draft, retry, accepted correction and second answer standing are logged separately",
      all(value in decisions for value in ("counted", "retry", "clear", "second_stands")))

if "engine.combat_position" in sys.modules or Path("engine/combat_position.py").is_file():
    from engine import combat_position
    s = scene()
    evidence = combat_position.position(s.fight, "player")
    for sentence in ("You turn toward the western archway.", "You cannot reach the western archway.",
                     "It feels as if you stand in the western archway.", "You stand looking at the western archway.",
                     "You take cover behind your shield.", "The wolf crouches behind the western archway.",
                     "You press a hand against your ribs. The western archway watches like an empty eye.",
                     "You stand in the street, looking toward the western archway.",
                     "You picture yourself in the western archway.", "The wolf stands in the street."):
        check("legitimate imagery: " + sentence, not evidence.contradiction(sentence))
    for sentence in (SCENE, "Your back hits the western archway.", "You crouch behind the eastern archway.",
                     "You take cover in the western archway.", "You now falter. You reach the western archway as the wolf leaps."):
        check("wrong spatial relation: " + sentence, bool(evidence.contradiction(sentence)))
    s.fight.player.zone_id = "w"
    check("same passage true when actually there", not combat_position.position(s.fight, "player").contradiction(SCENE))
    attacker, target = s.fight.get("e1"), s.fight.player
    attacker.reach, attacker.zone_id = "ranged", "s"
    def cover_penalty():
        return any(label == "firing into cover" for label, _ in bf.hit_modifiers(s.fight, attacker, target))
    check("cross-zone ranged attack pays the battlefield's actual cover penalty", cover_penalty())
    attacker.zone_id = "w"
    check("a foe who also enters the archway does not pay a ranged cover penalty", not cover_penalty())

    from engine import budget
    from llm import gateway
    from llm.contracts import Narration
    from unittest.mock import patch
    seen = []
    def wrong(u, k):
        seen.append(u)
        return {"text": SCENE}
    stub.a_Narration = wrong
    with patch.object(budget, "room_for_passage", return_value=False):
        kept = gateway.generate("combat_narrate", "Describe this exchange.", "The fighter stands in the street.", Narration,
                                validation_context={"passage_check": evidence.check})
    check("no budget for a retry leaves the first answer, one call", kept.text == SCENE and len(seen) == 1)

    second, _ = simlib.make_character("mage", random.Random(41))
    second.id, second.name = "second", "Leora"
    service = cs.service_of(ws, random.Random(45))
    service.characters = [ws.player.character, second]
    wolf = ws.world.bestiary["wolf"]
    foe = combat.fighter_from_creature(wolf, 1, "normal", "e1", "wolf", "near")
    fight, _ = service.begin(FightSpec(creature=wolf, enemies=[foe], battlefield=s.fight.battlefield))
    ws.combat = sc = cs.CombatScene(ws, fight, wolf.name)
    for x in fight.fighters:
        x.zone_id = "s"
    fight.get("second").zone_id = "w"
    def second_read(u, k):
        check("second fighter gets only that fighter's legal destinations", k["format"]["properties"]["zone"]["enum"] == ["", "s"])
        return {"kind":"move", "move":"closer"}
    second_prompts = []
    stub.a_CombatIntent = second_read
    stub.a_Narration = lambda u,k: second_prompts.append(k["messages"][1]["content"]) or {"text": "The wolf watches."}
    second_record = ws.player.model_copy(update={"character": second})
    with patch.object(cs, "service_of", return_value=service), patch.object(
            ws, "player_of", side_effect=lambda who: second_record if who == "second" else ws.player):
        sc.turn("I move into the street.", who="second")
    check("secondary fighter's move and committed viewpoint are the same fighter",
          fight.get("second").zone_id == "s" and any(f.by == "second" and f.kind == "move" for f in fight.facts)
          and any("Leora: the street" in p for p in second_prompts))

    # (c149) The same destination can bring the fighter toward a foe, or away from it.
    s = scene()
    s.fight.get("e1").zone_id = "e"
    stub.a_CombatIntent = lambda u,k: {"kind": "move", "move": "back"}
    move_drafts = ["You retreat toward the eastern archway.", "You meet the wolf in the eastern archway."]
    asked = []
    def direction(u, k):
        asked.append(u)
        return {"text": move_drafts[min(len(asked) - 1, 1)]}
    stub.a_Narration = direction
    ws.store.save_combat(s.to_json())
    shown.clear()
    ws.play("I step into the eastern archway.")
    check("the zone is right but the direction is the opposite of the actor's committed move",
          len(asked) == 2 and ws.combat.fight.player.zone_id == "e" and any(k == "narrate" and move_drafts[1][:-1] in t for k,t in shown))
    current = combat_position.position(ws.combat.fight, "player")
    check("the live draft's phrasing is caught from the melee facts",
          bool(current.contradiction("You retreat toward the squeeze of the eastern archway as rain slickens your clothes.")))
    for line in ("You close in on the wolf.", "The wolf retreats behind the archway.", "You do not retreat toward the archway.",
                 "You retreat from the fire.", "You turn toward the archway.", "You might retreat if another wolf arrives."):
        check("relative direction control: " + line, not current.contradiction(line))
else:
    check("independent committed position evidence", False)

sys.exit(bool(bad))
