"""(c122) A knock from the street belongs to one reachable door and one real host on duty."""
from contextlib import closing
from pathlib import Path
import sys
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import simlib
from core.models import Ability
from engine import combat, court, invitations, mentor, pulse
from npc import authored
from scenes import character_controls


def run():
    reader = simlib.Stub("warlock", 122)
    simlib.install(reader)
    simlib.quiet_console()
    with closing(simlib.campaign("guest_exterior", cls="warlock", seed=122, minutes=120, location="lethoria")) as game:
        ws = game.scene
        actor = ws.acting
        state = ws.player_of(actor)
        spell = Ability(id="fey_guest", name="The Expected Guest", description="An invitation.", effect="utility", tier="moderate",
                        reach="extended", resource="mana", context="out_of_combat", field_use="expected_guest", cost=5, cooldown=0)
        state.character.actives, state.character.prepared = [spell], [spell.id]
        game.store.save_player(state, actor)
        exterior = dict(invitations.hosts(ws, actor))
        door = next(k for k, label in exterior.items() if "palace" in label.lower())
        assert door.startswith("threshold:") and not game.store.load_place("lethoria_palace").populated
        assert "chamberlain" not in str(exterior) and "monarch" not in str(exterior)
        assert invitations.refusal(ws, actor, "threshold:stale")
        with patch.object(pulse, "closed_reason", side_effect=lambda st, where, now: "Closed" if where == "lethoria_palace" else ""):
            assert door not in dict(invitations.hosts(ws, actor))
            assert invitations.refusal(ws, actor, door) and not invitations.knock(ws, actor, door)
            assert state.location == "lethoria" and not game.store.load_place("lethoria_palace").populated
        reader.plan = [{"kind": "ability", "ability": spell.id, "item": door}]
        with ws.operation("test", "Maren goes along"):       # (f1059) whoever goes along comes in with them
            her = authored.make(mentor.M["npc"], ws.world)
            pulse.move_npc(game.store, her, state.location)
            ws.begin_going_along(actor, her.id, ["lethoria", "lethoria_palace"], "lethoria")
        with patch.object(combat, "resolve_chance", return_value=100):
            ws.play("I knock on the palace door and cast The Expected Guest.")
        assert ws.stood and ws.player_of(actor).location == "lethoria" and not game.store.load_invitations(), ws.last_failure
        host = next(n for n in game.store.load_npcs(game.store.load_place("lethoria_palace").residents) if n.role == "chamberlain")
        with ws.operation("test", "The keeper steps away"):
            host.away_until = ws.minutes + 15
            game.store.save_npc(host)
        assert invitations.refusal(ws, actor, door) and not invitations.knock(ws, actor, door)
        assert state.location == "lethoria" and not game.store.load_invitations()
        ws.advance(1440)
        state = ws.player_of(actor)
        picks = character_controls.choices(ws, actor)
        token = next(token for token, (_, intent) in picks.items() if intent.ability == spell.id and intent.item == door)
        with patch.object(combat, "resolve_chance", return_value=0):
            ws.play(dict(pane="character", action="use_ability", choice=token))
        assert ws.stood and ws.player_of(actor).location == "lethoria_palace" and court.admitted(ws, "lethoria_palace"), ws.last_failure
        record, = game.store.load_invitations()
        assert "npc:" + her.id in record["guests"]
        assert game.store.load_npc(record["host"]).role == "chamberlain"
        assert invitations.refusal(ws, actor, door)
        assert any(n.role == "monarch" for n in ws.present)
        crown = next(n for n in ws.present if n.role == "monarch")
        ws.partner = crown
        with patch.object(ws, "time_note") as announce:
            ws.advance(10)
        assert ws.partner is None and any("audience" in a.args[0].lower() for a in announce.call_args_list)
        assert not any("off for the day" in a.args[0] for a in announce.call_args_list)
    print("PASS a street knock at an unvisited palace, resistance, a real entry, the chamberlain and Maren")


if __name__ == "__main__":
    run()
