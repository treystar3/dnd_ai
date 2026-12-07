"""(c122) A named invitation spell works from the Character pane and from the player's words."""
from contextlib import closing
from pathlib import Path
import sys
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import simlib
from core.models import Ability
from engine import combat, court, field, pools, truth
from scenes import character_controls


def run():
    reader = simlib.Stub("mage", 107)
    simlib.install(reader)
    notes = simlib.quiet_console()
    with closing(simlib.campaign("guest_play", cls="mage", seed=9, minutes=120, location="lethoria")) as game:
        ws, who = game.scene, game.scene.acting
        ws.enter("lethoria_palace")
        host = next(n for n in ws.present if n.role == "chamberlain")
        monarch = next(n for n in ws.residents if n.role == "monarch")
        state = ws.player_of(who)
        spell = Ability(id="elm_guest", name="Guest Beneath the Elm", description="A remembered invitation.",
                        effect="utility", reach="extended", resource="mana", context="out_of_combat",
                        field_use="expected_guest", tier="moderate", cost=5, cooldown=0)
        duplicate = spell.model_copy(update={"id": "second_invitation", "name": "By Invitation"})
        state.character.actives = [spell, duplicate]
        state.character.prepared = [spell.id, duplicate.id]
        ws.store.save_player(state, who)
        assert monarch.id not in truth.scene_of(ws).present_ids()
        token = next(k for k, (_, i) in character_controls.choices(ws, who).items() if i.ability == spell.id and i.target == host.id)
        mana = pools.current(state.character, "mana")
        with patch.object(combat, "resolve_chance", return_value=0):
            ws.play(dict(pane="character", action="use_ability", choice=token))
        assert ws.stood and court.admitted(ws, state.location) and monarch.id in truth.scene_of(ws).present_ids(), ws.last_failure
        assert pools.current(state.character, "mana") < mana
        assert field.ready_in(state.field, spell, ws.minutes) == 1440
        assert field.ready_in(state.field, duplicate, ws.minutes) == 1440, "A second name must respect the same daily use"
        ws = game.reopen(opening=False)
        state = ws.player_of(who)
        assert court.admitted(ws, state.location)
        ws.advance(10)
        assert not court.admitted(ws, state.location)
        ws.advance(1430)
        ws.enter("lethoria_palace")
        assert field.ready_in(state.field, duplicate, ws.minutes) == 0
        reader.plan = [dict(kind="ability", ability=duplicate.id, target=host.id)]
        mana = pools.current(state.character, "mana")
        notes.clear()
        with patch.object(combat, "resolve_chance", return_value=100):
            ws.play("I knock and use By Invitation on the chamberlain.")
        assert ws.stood and not court.admitted(ws, state.location), ws.last_failure
        assert any("resist" in line.lower() for _, line in notes), notes
        assert pools.current(state.character, "mana") < mana and field.ready_in(state.field, spell, ws.minutes) == 1440
    print("PASS pane and typed spells, access after reload, ten-minute expiry, and one daily use even on resistance")


if __name__ == "__main__":
    run()
