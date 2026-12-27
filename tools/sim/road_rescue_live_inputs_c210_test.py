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


TMP = []


def write_inputs(content):
    """A inputs file made from `content`, read back by load_inputs; the file stays until the process ends."""
    folder = tempfile.mkdtemp(prefix="c210_inputs_")
    TMP.append(folder)
    path = Path(folder) / "inputs.json"
    path.write_text(json.dumps(content), encoding="utf-8")
    return path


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

    # (c210) A wording may carry a group word (its attempts are shown apart in the report); anything else in its place is refused.
    grouped = rows("w", 4)
    grouped[1]["group"] = "unqualified_help"
    got, _ = (lambda d: live.load_inputs(d))(write_inputs(dict(wordings=grouped, controls=rows("c", 1))))
    assert [w.get("group") for w in got] == [None, "unqualified_help", None, None], "The group is carried as given; no group is none"
    assert not refused(dict(wordings=grouped, controls=[dict(rows("c", 1)[0], group="unqualified_help")]))
    for wrong in (1, True, ["unqualified_help"], "", "Not A Word", "x"):
        bad = rows("w", 4)
        bad[2]["group"] = wrong
        said = message(dict(wordings=bad))
        assert said and said.startswith("Frozen inputs file:") and "group" in said, (wrong, said)
    bad = dict(wordings=rows("w", 4), controls=[dict(rows("c", 1)[0], group=None)])
    assert refused(bad), "A group of null is a wrong type too"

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

    case_checks()

    # (c210) The argument errors, before anything is made.
    where = "C:/nowhere/out"
    assert "--live requires" in argument_error("--live", "--out", where)
    assert "only applies to --prepare-only" in argument_error("--live", "--prepared", where, "--card", "x", "--inputs", str(live.WORDS), "--out", where)
    assert "inside this repository" in argument_error("--prepare-only", "--inputs", str(Path(tempfile.gettempdir()) / "x.json"), "--out", where)
    assert not Path(where).exists()
    try:
        default_check_switch(where)
    finally:
        import shutil
        for folder in TMP:
            shutil.rmtree(folder, ignore_errors=True)
    print("Road rescue live input checks passed.")


CASES = Path("docs/measure/62_trial")
GENDERS = {"t01": "male", "t02": "female", "t03": "female"}     # the frozen lines say "for him", "while she holds it", "her cloak"
DASHES = "\N{EN DASH}\N{EM DASH}"


def frozen_bullets():
    """The three wordings of each case as fresh-cases.md holds them, by case id."""
    import re
    text = (live.ROOT / CASES / "fresh-cases.md").read_text(encoding="utf-8")
    out = {}
    for number, body in re.findall(r"^## T0(\d) .*?\n(.*?)(?=^## )", text, re.M | re.S):
        line = body.partition("**Player's line**")[2]
        out[f"t0{number}"] = [b[2:] for b in line.strip().splitlines() if b.startswith("- ")][:3]
    return out


def case_checks():
    """(c210) A case block is checked field by field; three wordings go with it; the three committed case files hold the frozen words."""
    block = dict(id="tx", road="kings_road", role="farmer", gender="female", need="A need.", title="A title.", scenery="A scene.",
                 start_minute=240, existing_rule="no")
    three = rows("w", 3)
    assert not refused(dict(case=block, wordings=three)) and not refused(dict(case=block, wordings=three, controls=rows("c", 2)))
    assert live.load_inputs(write_inputs(dict(case=block, wordings=three))) == (three, [])
    assert refused(dict(wordings=three)), "Three wordings need a case"
    assert refused(dict(case=block, wordings=rows("w", 2))) and refused(dict(case=block, wordings=rows("w", 4))), "A case holds exactly three"
    assert not refused(dict(wordings=rows("w", 4))), "No case keeps the old rule"
    bad = {"id": "Not Lower", "road": "no_such_road", "role": "no_such_role", "gender": "other", "need": "", "title": 5,
           "scenery": "A scene \N{EM DASH} with a dash.", "start_minute": "noon", "existing_rule": "maybe"}
    for field, wrong in bad.items():
        said = message(dict(case=dict(block, **{field: wrong}), wordings=three))
        assert said and said.startswith("Frozen inputs file:") and f"'{field}'" in said, (field, said)
    for field in ("need", "title", "scenery"):
        said = message(dict(case=dict(block, **{field: "A sentence \N{EN DASH} with a dash."}), wordings=three))
        assert said and f"'{field}'" in said and "dash" in said, (field, said)
    for wrong in (-1, True, 1.5):
        assert refused(dict(case=dict(block, start_minute=wrong), wordings=three)), wrong
    missing = {k: v for k, v in block.items() if k != "gender"}
    assert "gender" in message(dict(case=missing, wordings=three)) and "extra" in message(dict(case=dict(block, extra=1), wordings=three))
    assert refused(dict(case=None, wordings=three)) and refused(dict(case="t01", wordings=three))

    frozen = {k: v for k, v in frozen_bullets().items() if k in GENDERS}
    lines = json.loads((live.ROOT / CASES / "bench/plain_help_lines.json").read_text(encoding="utf-8"))["needs"]
    sentences = {n["id"].lower(): n for n in lines if n["id"] in ("T01", "T02", "T03")}
    assert sorted(frozen) == sorted(sentences) == ["t01", "t02", "t03"] and all(len(v) == 3 for v in frozen.values()), frozen
    for cid in ("t01", "t02", "t03"):
        path = live.ROOT / CASES / f"l4-{cid}-inputs.json"
        words, controls, case = live.read_inputs(path)
        assert case["id"] == cid and controls == [] and [w["text"] for w in words] == frozen[cid], (cid, words)
        assert [w["id"] for w in words] == [f"{cid}_{x}" for x in "abc"]
        assert case["need"] == sentences[cid]["need"] and case["scenery"] == sentences[cid]["scene"], cid
        assert case["gender"] == GENDERS[cid] and case["start_minute"] == 240
        raw = path.read_bytes()
        assert not any(c in raw.decode("utf-8") for c in DASHES) and b"\r" not in raw, cid
    assert live.read_inputs(live.ROOT / CASES / "l4-t02-inputs.json")[2]["existing_rule"] == "partly"


class Opened(Exception):
    pass


def default_check_switch(where):
    """(c210) --no-default-check is a prepare-time choice: refused with --live, recorded in the manifest, carried into both arms."""
    import os
    from contextlib import redirect_stdout
    import shutil
    # The controlled fixture sets the trial's switches before the game's config is read; keep it first.
    from tools.sim import road_rescue_c210_test  # noqa: F401
    import simlib
    from engine import roads
    said = argument_error("--live", "--prepared", where, "--card", "x", "--no-default-check", "--out", where)
    assert said and "--no-default-check only applies to --prepare-only" in said, said
    assert not Path(where).exists()

    chosen = []
    # (c1122) Restoring the whole process environment loses empty Git settings on Windows.
    with patch.object(live, "prepare", lambda out, inputs, **kw: chosen.append(kw)), patch.object(os, "environ", os.environ.copy()):
        for flag in ([], ["--no-default-check"]):
            out = Path(tempfile.mkdtemp(prefix="c210_switch_")) / "out"
            with patch.object(sys, "argv", ["road_rescue_live.py", "--prepare-only", "--out", str(out), *flag]):
                live.main()
            shutil.rmtree(out.parent, ignore_errors=True)
    assert chosen == [dict(default_check=True), dict(default_check=False)], chosen

    scratch = Path(tempfile.mkdtemp(prefix="c210_switch_prepared_"))
    try:
        for value in (True, False):
            out = scratch / str(value)
            out.mkdir()
            with redirect_stdout(io.StringIO()) as printed:
                live.prepare(out, default_check=value)
            manifest = live.read_json(out / "prepared.json")
            assert manifest["default_check"] is value, manifest.get("default_check")
            assert ("default check is off" in printed.getvalue()) == (not value), printed.getvalue()

        # run_case opens the save inside the arm's patch: what roads.R holds there is what the arm plays under.
        seen = []

        def opened(slug, fresh=False):
            seen.append((slug, roads.R["condition_needs"], roads.R["condition_default_check"]))
            raise Opened
        for value in (True, False, None):
            manifest = live.read_json(scratch / ("False" if value is False else "True") / "prepared.json")
            if value is None:
                manifest.pop("default_check")
            prepared = scratch / ("False" if value is False else "True")
            for arm in live.ARMS:
                with patch.object(simlib, "campaign", opened):
                    try:
                        live.run_case(manifest, prepared, scratch, arm, dict(id=f"switch_{value}".lower()), None, [])
                    except Opened:
                        pass
        want = [(f"road_rescue_c210_switch_{v}_{arm}".lower(), arm == "conditions", v is not False)
                for v in (True, False, None) for arm in live.ARMS]
        assert seen == want, seen
        # A hand-edited value that is not true or false is refused before any arm opens.
        manifest = dict(live.read_json(scratch / "False" / "prepared.json"), default_check="false")
        with patch.object(simlib, "campaign", opened):
            try:
                live.run_case(manifest, scratch / "False", scratch, "conditions", dict(id="switch_text"), None, [])
                raise AssertionError("a text default_check was accepted")
            except ValueError as refused:
                assert "default_check must be true or false" in str(refused), refused
        assert seen == want, seen
        assert roads.R["condition_default_check"] is True and roads.R["condition_needs"] is False
        # (c210) The run carries its wording's group; a wording with none leaves the run as it was.
        carried = []
        for wording in (dict(id="group_one", group="unqualified_help"), dict(id="group_none")):
            manifest = live.read_json(scratch / "True" / "prepared.json")
            with patch.object(simlib, "campaign", opened):
                try:
                    live.run_case(manifest, scratch / "True", scratch, "conditions", wording, None, carried)
                except Opened:
                    pass
        assert [r.get("group") for r in carried] == ["unqualified_help", None] and "group" not in carried[1], carried
    finally:
        shutil.rmtree(scratch, ignore_errors=True)


if __name__ == "__main__":
    main()
