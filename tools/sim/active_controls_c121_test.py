"""(c121) A prepared field spell can be cast from its Character button through an ordinary turn."""
from contextlib import closing
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import simlib
from core.models import Ability
from engine import pools
from ui import console


def run():
    reader = simlib.Stub("mage", 21)
    simlib.install(reader)
    said = simlib.quiet_console()
    panels = []
    console.put("panel", lambda name, data: panels.append((name, data)) or True)
    with closing(simlib.campaign("active_controls", cls="mage", seed=9, location="trading_square")) as game:
        ws = game.scene
        who = ws.acting
        c = ws.player_of(who).character
        a = Ability(id="read_currents", name="Read Currents", description="You sense nearby magic.", effect="utility",
                    reach="extended", resource="mana", context="out_of_combat", field_use="detect_magic", tier="light", cost=5, cooldown=0)
        c.actives = [a]
        c.prepared = [a.id]
        ws.store.save_player(ws.player_of(who))
        ws.command("#character")
        panel = [d for n, d in panels if n == "character"][-1]
        click = next(r for r in panel["actions"] if r["label"] == a.name)
        action = dict(pane="character", action="use_ability", choice=click["token"])
        mana = pools.current(c, "mana")
        ws.play(action)
        assert ws.stood is True, ws.last_failure
        state = ws.player_of(who)
        assert pools.current(state.character, "mana") < mana and state.field["cd"][a.id] > ws.minutes
        assert any("sense" in line.lower() and "magic" in line.lower() for _, line in said)
        remaining = state.field["cd"][a.id]
        ws.play(action)
        assert state.field["cd"][a.id] == remaining
        state.field["cd"][a.id] = ws.minutes
        ws.store.save_player(state, who)
        reader.plan = [{"kind": "ability", "ability": a.id}]
        said.clear()
        ws.play("I cast Read Currents to sense any magic nearby.")
        assert ws.stood is True and any("magic" in line.lower() for _, line in said)
        assert ws.player_of(who).field["cd"][a.id] > ws.minutes
    print("PASS typed and Character pane casts, ordinary costs, and a stale click")


if __name__ == "__main__":
    run()
