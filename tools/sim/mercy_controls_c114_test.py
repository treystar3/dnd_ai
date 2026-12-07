"""(c114) Choosing mercy belongs to one marked individual and survives changing scenes."""
from contextlib import closing
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import simlib
from core.models import Passive
from engine import quarry, quarry_evidence
from npc.models import NPC
from scenes import character_controls


def run():
    reader = simlib.Stub("ranger", 11)
    simlib.install(reader)
    simlib.quiet_console()
    with closing(simlib.campaign("mercy_controls", cls="ranger", seed=31, location="trading_square")) as game:
        ws, who = game.scene, game.scene.acting
        state = ws.player_of(who)
        state.character.passives = [Passive(id="gentle_hunt", name="The Gentle Hunt", mechanic="hunters_mercy",
                                           description="", tier="light", value=1)]
        ws.store.save_player(state, who)
        people = [NPC(id=key, name=name, epithet=title, people="human", role="guard", location=state.location)
                  for key, name, title in (("ferryman", "Tern", "the ferryman"), ("runner", "Ava", "the runner"))]
        for person in people:
            ws.store.save_npc(person)
        ws.present = people
        ws.visitors = [(p.id, ws.minutes + 120, state.location) for p in people]
        first = people[0]
        ref = "npc:" + first.id
        quarry_evidence.left_tracks(ws.store, first, "greywood")
        picks = dict(quarry.choices(ws, who))
        assert "sight:" + ref in picks, "Mercy alone must mark a seen quarry"
        assert not any(k.startswith("tracks:") for k in picks)
        token = ws.quarry_token(who, "sight:" + ref)
        ws.play(dict(pane="character", action="mark_quarry", choice=token))
        assert ws.player_of(who).quarry_ref == ref and not ws.player_of(who).mercy_ref
        assert not quarry.bearing(ws, who)
        assert ws.quarry_data(who)["label"] == first.label(who)
        def toggle():
            key = next(k for k, (_, intent) in character_controls.choices(ws, who).items()
                       if intent.ability == "hunters_mercy")
            return dict(pane="character", action="use_ability", choice=key)
        before = toggle()
        ws.play(before)
        assert ws.player_of(who).mercy_ref == ref
        ws = game.reopen(opening=False)
        assert ws.player_of(who).mercy_ref == ref
        reader.plan = [dict(kind="ability", ability="hunters_mercy", seek="lethal")]
        ws.play("I stop trying to take my quarry alive.")
        assert not ws.player_of(who).mercy_ref, ws.last_failure
        reader.plan = [dict(kind="ability", ability="hunters_mercy", seek="mercy")]
        ws.play("I want to take my quarry alive.")
        assert ws.player_of(who).mercy_ref == ref
        ws.present = people
        ws.visitors = [(p.id, ws.minutes + 120, state.location) for p in people]
        others = [key for key, _ in quarry.choices(ws, who) if key != "sight:" + ref]
        assert others
        ws.play(dict(pane="character", action="mark_quarry", choice=ws.quarry_token(who, others[0])))
        assert ws.player_of(who).quarry_ref != ref and not ws.player_of(who).mercy_ref
        ws.play(before)
        assert not ws.player_of(who).mercy_ref, "A stale choice must never spare a different quarry"
    print("PASS Mercy alone marks by sight, respects typed and pane choices, saves the choice and rejects stale clicks")


if __name__ == "__main__":
    run()
