"""(c114) Typed and Character pane volleys aim at named ground through WorldScene.play."""
from contextlib import closing, redirect_stdout
from io import StringIO
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import simlib
from core.models import Ability
from engine import battlefield as bf, combat, items, martial
from scenes.combat_scene import CombatScene
from ui import console


RAIN = Ability(id="rain_from_the_west", name="Rain of Arrows", description=martial.form_text("volley"),
               effect="damage", resource="stamina", tier="moderate", reach="ranged", martial_form="volley",
               context="combat", cost=0, cooldown=0)
GATE = "the old gate"
TYPED = f"I loose {RAIN.name} over {GATE}."


def occupant(fid, name, side, zone):
    return combat.Fighter(id=fid, name=name, side=side, zone_id=zone, level=1, hp=500, max_hp=500,
                          attrs={"strength": 10, "dexterity": 10}, behaviors={"fearless": 1})


def play(typed):
    reader = simlib.Stub("warrior", 114)
    simlib.install(reader)
    simlib.quiet_console()
    panels, readings = [], []
    console.channel().windowed = True
    console.put("panel", lambda name, data: panels.append((name, data)) or True)
    console.put("combat_state", lambda data: True)
    console.put("out", lambda *args, **kwargs: None)

    def read(request, call):
        readings.append((request, call["format"]))
        return {"kind": "ability", "ability": RAIN.id, "zone": "gate", "target": "scout"}

    reader.a_CombatIntent = read
    with closing(simlib.campaign(f"rain_controls_{typed}", seed=114, location="south_fields")) as game:
        ws = game.scene
        ws.enter("south_fields")
        state = ws.player_of(ws.acting)
        c = state.character
        c.actives, c.prepared, c.passives = [RAIN], [RAIN.id], []
        c.equipment = {"main_hand": items.make("shortbow", "common")}
        ws.store.save_player(state, ws.acting)
        bow = combat.fighter_from_character(c)
        bow.zone_id = "yard"
        field = bf.Battlefield(start="yard", zones={z: bf.BattleZone(id=z, name=name) for z, name in
                              (("yard", "the yard"), ("wagon", "the wagon"), ("gate", GATE), ("vault", "the sealed vault"))},
                              edges=[bf.BattleEdge(a="yard", b="wagon"), bf.BattleEdge(a="wagon", b="gate")])
        fighters = [bow, occupant("escort", "the allied fighter", "ally", "gate"),
                    occupant("bandit1", "bandit one", "enemy", "gate"), occupant("bandit2", "bandit two", "enemy", "gate"),
                    occupant("scout", "the scout", "enemy", "wagon")]
        fight = combat.Combat(fighters=fighters, players=[bow.id], focus="scout", battlefield=field)
        ws.combat = CombatScene(ws, fight, "bandit")
        ws.store.save_combat(ws.combat.to_json())
        start, cost = fight.round, combat.cost_of(bow, bow.moves[0], fight)
        if typed:
            ws.play(TYPED)
            assert len(readings) == 1, readings
            request, schema = readings[0]
            assert TYPED in request and f"{RAIN.id}: {RAIN.name}" in request
            assert f"gate: {GATE}" in request.split("AREAS WITHIN BOWSHOT:\n")[1] and "vault" not in request
            assert set(schema["properties"]["zone"]["enum"]) == {"", "yard", "wagon", "gate"}, schema
        else:
            ws.play("#character")
            actions = [panel for name, panel in panels if name == "character"][-1]["actions"]
            zones = {action["label"]: action["token"] for action in actions if action["label"].startswith(RAIN.name + ": ")}
            assert set(zones) == {f"{RAIN.name}: {z}" for z in ("the yard", "the wagon", GATE)}, zones
            click = dict(pane="character", action="use_ability", choice=zones[f"{RAIN.name}: {GATE}"])
            ws.play(click)
            assert not readings, "a selected zone was sent back to the reader"
        assert ws.stood and ws.combat, ws.last_failure
        fight = ws.combat.fight
        assert fight.round == start + 1, fight.round
        arrows = [a for a in fight.facts if a.by == bow.id and a.kind == "blow"]
        assert [a.on for a in arrows] == ["escort", "bandit1", "bandit2"], arrows
        shot = [a for a in fight.facts if a.by == bow.id and a.kind == "ability" and a.what == RAIN.id]
        assert len(shot) == 1 and shot[0].figures == {"zone": "gate", "paid_stamina": -cost}, shot
        hits = [h for h in fight.hits if h["att"] == bow.name and h["label"] == f"uses {RAIN.name} on"]
        assert len(hits) == 3 and len({h["roll"] for h in hits}) == 3, hits
        if not typed:
            saved = ws.store.load_combat()
            ws.play(click)
            assert ws.store.load_combat() == saved and ws.combat.fight.round == start + 1


if __name__ == "__main__":
    with redirect_stdout(StringIO()):
        play(True)
        play(False)
    print("PASS typed and pane volleys each roll against the fighter and both bandits. The scout stays clear.")
