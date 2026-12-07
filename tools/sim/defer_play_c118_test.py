"""(c118) Play a skip from its Character button and choose each blow in a separate input."""
from contextlib import closing, redirect_stdout
from io import StringIO
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import simlib
from core.models import Ability
from engine import combat
from ui import console


HOLD = Ability(id="the_long_breath", name="The Long Breath", description="Skip your turn.",
               martial_form="defer", effect="defense", reach="self", resource="stamina", tier="light",
               context="combat", cost=0, cooldown=0)
SPARK = Ability(id="blue_spark", name="Blue Spark", description="A blue spark strikes the foe.",
                effect="damage", reach="ranged", resource="mana", tier="light", context="combat", cost=5, cooldown=2)


def play_test(take_gift):
    stub = simlib.Stub("mage", 33)
    simlib.install(stub)
    panels, requests = [], []
    said = simlib.quiet_console()
    ch = console.channel()
    ch.windowed = True
    console.put("panel", lambda name, data: panels.append((name, data)) or True)
    console.put("combat_state", lambda data: True)
    console.put("combat_panel", lambda data: None)
    console.put("out", lambda *a, **k: None)
    def narrate(u, k):
        if "EVENTS:\n" in u:
            requests.append(u.split("EVENTS:\n", 1)[1])
        return {"text": "The wolf circles among the stones."}
    stub.a_Narration = narrate
    with closing(simlib.campaign(f"defer_play_c118_{take_gift}", cls="mage", seed=33, location="south_fields")) as game:
        ws = game.scene
        state = ws.player_of(ws.acting)
        c = state.character
        c.actives = [SPARK, HOLD] if take_gift else [SPARK]
        c.prepared = [a.id for a in c.actives]
        c.passives = []
        game.store.save_player(state, ws.acting)
        ws.enter("south_fields")
        wolf = game.world.bestiary["wolf"]
        foe = combat.fighter_from_creature(wolf, 1, "normal", "e1", "wolf", "near")
        foe.hp = foe.max_hp = 1000
        foe.behaviors["fearless"] = 1
        ws.wildlife = (wolf, [foe])
        stub.plan = [{"kind": "attack", "target": "wolf"}]
        ws.play("I attack the wolf.")
        assert ws.stood and ws.combat, ws.last_failure
        fight = ws.combat.fight
        actor = ws.combat.service.fighter_of(fight, ws.acting)
        foe = fight.get("e1")
        actor.zone_id = foe.zone_id
        actor.bonuses.append(combat.Bonus(modifies="accuracy", trigger="always", magnitude=30))
        actor.cooldowns["clock"] = foe.cooldowns["clock"] = 10
        ws.store.save_combat(ws.combat.to_json())
        start = fight.round
        ws.play("#character")
        buttons = [d for n, d in panels if n == "character"][-1].get("actions", [])
        picks = [r for r in buttons if r["label"] == HOLD.name]
        assert len(picks) == int(take_gift), buttons
        raw = ws.store.load_combat()
        bad = {"pane": "character", "action": "use_ability", "choice": "0" * 24}
        ws.play(bad)
        assert ws.store.load_combat() == raw and ws.combat.fight.round == start
        if not take_gift:
            return
        click = dict(bad, choice=picks[0]["token"])
        ws.play(click)
        assert ws.stood, ws.last_failure
        fight = ws.combat.fight
        assert fight.round == start + 1 and combat.actions_left(fight, fight.get(actor.id)) == 2
        assert any(f.by == actor.id and f.what == HOLD.id and f.why == "defer" for f in fight.facts)
        raw = ws.store.load_combat()
        ws.play(click)
        assert ws.store.load_combat() == raw, "a repeated button must not defer the next turn"

        stub.a_CombatIntent = lambda u, k: {"kind": "ability", "ability": SPARK.id, "target": "e1"}
        mana = fight.get(actor.id).mana
        said.clear()
        ws.play("I cast Blue Spark at the wolf.")
        assert ws.stood, ws.last_failure
        fight = ws.combat.fight
        actor = fight.get(actor.id)
        assert actor.mana < mana and actor.cooldowns[SPARK.id] == SPARK.cooldown + 1
        assert fight.round == start + 1 and actor.cooldowns["clock"] == 8 and fight.get("e1").cooldowns["clock"] == 9
        first = [h for h in fight.hits if h["att"] == actor.name and h["dfn"] == "wolf"]
        assert len(first) == 1 and first[0]["final"] > 0, fight.hits
        first = first[0]
        assert sum(first["id"] in line for kind, line in said if kind == "narrate") == 1, said
        assert requests and first["tag"] in requests[-1], requests
        after = actor.mana
        ws = game.reopen()
        assert ws.combat and ws.combat.fight.get(actor.id).mana == after
        stub.a_CombatIntent = lambda u, k: {"kind": "attack", "target": "e1"}
        said.clear()
        ws.play("I swing my staff at the wolf.")
        assert ws.stood, ws.last_failure
        fight = ws.combat.fight
        actor = fight.get(actor.id)
        assert fight.round == start + 2 and actor.cooldowns["clock"] == fight.get("e1").cooldowns["clock"] == 8
        assert actor.mana == after and actor.cooldowns[SPARK.id] == SPARK.cooldown + 1
        strikes = [h for h in fight.hits if h["att"] == actor.name and h["dfn"] == "wolf"]
        assert len(strikes) == 2 and strikes[1]["final"] > 0, fight.hits
        second = strikes[1]
        assert first["id"] != second["id"] and first["id"] == strikes[0]["id"]
        shown = [line for kind, line in said if kind == "narrate"]
        assert all(first["id"] not in line for line in shown) and sum(second["id"] in line for line in shown) == 1, shown
        assert f"[{first['tag']}]" not in requests[-1] and f"[{second['tag']}]" in requests[-1], requests[-1]


if __name__ == "__main__":
    with redirect_stdout(StringIO()):
        play_test(False)
        play_test(True)
    print("PASS Character selection, stale clicks, typed choices, reload and distinct hit narration")
