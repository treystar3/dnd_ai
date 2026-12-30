"""(c181) A remade recording uses the act contract that produced its requests."""
import json
import sys
import tempfile
from contextlib import closing
from pathlib import Path

sys.path[:0] = [".", "tools"]
import rerun
import simlib
from engine import act, recording


def run():
    live = act.RULING_PROTOCOL
    assert live >= 2
    with simlib.install(simlib.Stub("warrior", 54)), closing(simlib.campaign("ruling_recording_c181")) as game, \
            tempfile.TemporaryDirectory() as scratch:
        cases = [(None, live), ({}, 1), ({"act_ruling_protocol": live}, live)]
        for index, (meta, expected) in enumerate(cases):
            with rerun.ruling_protocol(meta):
                assert act.RULING_PROTOCOL == expected
                folder = Path(scratch) / str(index)
                with closing(recording.Recorder(game.store, folder=folder)):
                    marker = json.loads((folder / "meta.json").read_text(encoding="utf-8"))
                assert marker.get("act_ruling_protocol") == (expected if expected > 1 else None)
            assert act.RULING_PROTOCOL == live
        try:
            with rerun.ruling_protocol({}):
                assert act.RULING_PROTOCOL == 1
                raise RuntimeError("a recording stopped")
        except RuntimeError:
            pass
        assert act.RULING_PROTOCOL == live
    print("PASS current, legacy and failed recording restore the active rules")


if __name__ == "__main__":
    run()
