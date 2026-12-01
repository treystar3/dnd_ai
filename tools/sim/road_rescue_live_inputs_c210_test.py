"""The live road-rescue tool's input file: its checks, its pin, its plan and what a run owes the report (c210)."""
import contextlib
import io
import json
from pathlib import Path
import sys
import tempfile
from unittest.mock import patch

sys.path.insert(0, ".")
from tools import road_rescue_live as live  # noqa: E402

R1B = Path("docs/measure/62_trial/r1b-live-inputs.json")


def refused(path_or_rows):
    try:
        if isinstance(path_or_rows, dict):
            with tempfile.TemporaryDirectory() as tmp:
                path = Path(tmp) / "inputs.json"
                path.write_text(json.dumps(path_or_rows), encoding="utf-8")
                live.load_inputs(path)
        else:
            live.load_inputs(path_or_rows)
    except ValueError:
        return True
    return False


def message(content, raw=None):
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "inputs.json"
        path.write_bytes(raw if raw is not None else json.dumps(content).encode())
        try:
            live.load_inputs(path)
        except ValueError as exc:
            return str(exc)
    return None


def argument_error(*argv):
    err = io.StringIO()
    with patch.object(sys, "argv", ["road_rescue_live.py", *argv]), contextlib.redirect_stderr(err):
        try:
            live.main()
        except SystemExit as exc:
            assert exc.code == 2
            return err.getvalue()
    return None


def rows(prefix, n):
    return [dict(id=f"{prefix}{i}_x", text=f"{prefix} text {i}") for i in range(n)]


def main():
    words, controls = live.load_inputs()
    assert len(words) == 4 and controls == [], "The default file keeps four wordings and no controls"
    assert live.WORDS.name == "r1-live-inputs.json"

    words, controls = live.load_inputs(live.ROOT / R1B)
    assert len(words) == 8 and len(controls) == 4
    assert [w["id"] for w in words[:4]] == [w["id"] for w in live.load_inputs()[0]], "The frozen four stay first and unchanged"
    assert words[:4] == live.load_inputs()[0]

    good = dict(wordings=rows("w", 4), controls=rows("c", 2))
    assert not refused(good) and not refused(dict(wordings=rows("w", 5)))
    assert refused(dict(wordings=rows("w", 3))), "Fewer than four wordings"
    assert refused(dict(wordings=rows("w", 4), controls=[dict(id="c0_x", text="w text 0")])), "A control text repeats a wording"
    assert refused(dict(wordings=rows("w", 4), controls=[dict(id="w0_x", text="other")])), "A control id repeats a wording"
    dup = rows("w", 4)
    dup[1]["id"] = dup[0]["id"]
    assert refused(dict(wordings=dup)) and refused(dict(wordings=rows("w", 4), controls=rows("c", 1) * 2))
    dup = rows("w", 4)
    dup[2]["text"] = dup[0]["text"]
    assert refused(dict(wordings=dup))
    assert refused(dict(wordings=[dict(id="Bad Id", text="x")] + rows("w", 3)))
    assert refused(dict(wordings=rows("w", 4), controls=[dict(id="c1", text="  ")]))

    # (c210) A malformed file says what is wrong, and a byte-order mark does not break it.
    for bad in (dict(controls=[]), dict(wordings=None), dict(wordings="four"), dict(wordings=rows("w", 4), controls=None),
                dict(wordings=rows("w", 4), controls="none"), dict(wordings=[1, 2, 3, 4]), [1]):
        said = message(bad)
        assert said and said.startswith("Frozen inputs file:"), (bad, said)
    assert "wordings" in message(dict(controls=[]))
    assert message(None, bytes([0xEF, 0xBB, 0xBF]) + json.dumps(good).encode()) is None
    assert message(None, b"not json").startswith("Frozen inputs file:")

    # (c210) The manifest names its inputs file; a changed file or row is refused, an old manifest means the default file.
    w, c = live.load_inputs(live.ROOT / R1B)
    path = live.relative(live.ROOT / R1B)
    manifest = dict(inputs_path=path, inputs_sha256=live.digest(live.ROOT / R1B), wordings=w, controls=c)
    assert live.manifest_inputs(manifest) == (w, c, live.ROOT / R1B)
    for bad in (dict(manifest, inputs_sha256="0" * 64), dict(manifest, wordings=w[:4]), dict(manifest, controls=[]),
                dict(manifest, inputs_path="docs/measure/62_trial/r1-live-inputs.json")):
        try:
            live.manifest_inputs(bad)
            raise AssertionError("A changed input file or row must be refused")
        except ValueError:
            pass
    old = dict(wordings=live.load_inputs()[0])
    assert live.manifest_inputs(old) == (live.load_inputs()[0], [], live.WORDS)
    assert path == "docs/measure/62_trial/r1b-live-inputs.json"

    # (c210) Every input is played in both arms, the order alternating by index; a control is marked and its keys never meet a wording's.
    plan = live.plan(w, c)
    assert len(plan) == 12 and [p[2] for p in plan] == [False] * 8 + [True] * 4
    assert [p[0] for p in plan] == [r["id"] for r in w + c]
    assert [p[1] for p in plan] == [("native", "conditions") if i % 2 == 0 else ("conditions", "native") for i in range(12)]
    keys = [live.input_key(r, phase) for r in w + c for phase in ("attempt", "retry", "look")]
    assert len(keys) == len(set(keys))

    # (c210) not_run covers controls.
    done = [dict(arm="native", wording_id="k1_stretch", turns=[dict(phase=p) for p in ("opening", "attempt", "reopen", "look")])]
    missing = live.not_run(done, w, c)
    assert len(missing) == 12 * 2 * 4 - 4
    assert dict(arm="conditions", wording_id="k4_check_sword", phase="look") in missing
    assert not any(m["arm"] == "native" and m["wording_id"] == "k1_stretch" for m in missing)
    # (c210) A live report never says "no regression" about controls that did not all run.
    IDS = {c["id"] for c in live.load_inputs(live.ROOT / R1B)[1]}
    live_ok = dict(control_regressed=False, controls=dict(ran=4))
    assert live.settle_flag(dict(live_ok), [], IDS)["control_regressed"] is False
    assert live.settle_flag(dict(live_ok), [dict(arm="native", wording_id="k4_check_sword", phase="look")], IDS)["control_regressed"] is None
    assert live.settle_flag(dict(live_ok), [dict(arm="native", wording_id="plain_lift", phase="look")], IDS)["control_regressed"] is False
    assert live.settle_flag(dict(control_regressed=False, controls=dict(ran=0)), [], IDS)["control_regressed"] is None
    assert live.settle_flag(dict(control_regressed=True, controls=dict(ran=0)), [dict(wording_id="k1_stretch")], IDS)["control_regressed"] is True
    assert live.settle_flag(dict(control_regressed=False, controls=dict(ran=0)), [], set())["control_regressed"] is False

    # (c210) The argument errors, before anything is made.
    where = "C:/nowhere/out"
    assert "--live requires" in argument_error("--live", "--out", where)
    assert "only applies to --prepare-only" in argument_error("--live", "--prepared", where, "--card", "x", "--inputs", str(live.WORDS), "--out", where)
    assert "inside this repository" in argument_error("--prepare-only", "--inputs", str(Path(tempfile.gettempdir()) / "x.json"), "--out", where)
    assert not Path(where).exists()
    print("Road rescue live input checks passed.")


if __name__ == "__main__":
    main()
