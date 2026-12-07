"""A lodging recording retains its own reader and leaves the caller's setting untouched."""
import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, ".")
import config
import simlib
from tools import rerun
from ui import console


class Reader(simlib.Stub):
    def a_AgreementPlan(self, request, kwargs):
        return {"actions": [{"kind": "look", "source": "I look around.", "purpose": "ordinary"}]}


with tempfile.TemporaryDirectory(prefix="lodging_replay_c154_") as temp:
    for enabled in (True, False):
        simlib.install(Reader("warrior", 4))
        config.LODGING_AGREEMENTS = enabled
        game = simlib.campaign("lodging_replay_c154_test", seed=4, location="tilted_plough")
        steps = iter(["I look around.", "#menu"])
        console.put("ask", lambda *a, **kw: next(steps))
        folder = Path(temp) / f"arm_{int(enabled)}"
        game.session.record(folder=folder)
        game.scene.run()
        game.close()
        meta = json.loads((folder / "meta.json").read_text(encoding="utf8"))
        assert meta.get("lodging_agreements", False) is enabled, "the recording lost its agreement arm"
        config.LODGING_AGREEMENTS = not enabled
        result = rerun.replay(folder)
        assert result["matched"] == result["of"] == 2 and not result["parted"], result
        assert config.LODGING_AGREEMENTS is not enabled
        print(f"PASS two normal inputs replay and restore the caller's arm (recorded {enabled})")
