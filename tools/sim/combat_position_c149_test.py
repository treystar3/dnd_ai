"""(c149, f828) A place the player names is where the fighter goes, and asking about a place costs no round."""
import random
import sys
from unittest.mock import patch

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


check("control ships off", not combat.move_names_zone())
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

second, _ = simlib.make_character("mage", random.Random(41))
second.id, second.name = "second", "Leora"
service = cs.service_of(ws, random.Random(45))
service.characters = [ws.player.character, second]
wolf = ws.world.bestiary["wolf"]
foe = combat.fighter_from_creature(wolf, 1, "normal", "e1", "wolf", "near")
fight, _ = service.begin(FightSpec(creature=wolf, enemies=[foe], battlefield=scene().fight.battlefield))
ws.combat = sc = cs.CombatScene(ws, fight, wolf.name)
for x in fight.fighters:
    x.zone_id = "s"
fight.get("second").zone_id = "w"
def second_read(u, k):
    check("second fighter gets only that fighter's legal destinations", k["format"]["properties"]["zone"]["enum"] == ["", "s"])
    return {"kind":"move", "move":"closer"}
stub.a_CombatIntent = second_read
second_record = ws.player.model_copy(update={"character": second})
with patch.object(cs, "service_of", return_value=service), patch.object(
        ws, "player_of", side_effect=lambda who: second_record if who == "second" else ws.player):
    sc.turn("I move into the street.", who="second")
check("secondary fighter's move is that fighter's own",
      fight.get("second").zone_id == "s" and any(f.by == "second" and f.kind == "move" for f in fight.facts))

game.close()
sys.exit(bool(bad))
