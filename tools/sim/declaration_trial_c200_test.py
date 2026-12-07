"""(c200) A paired trial starts identically and records what each of four seats actually received."""
from pathlib import Path
import json
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[2]


def run():
    with tempfile.TemporaryDirectory() as scratch:
        root = Path(scratch)
        cases, output = root / "controls.json", root / "report.json"
        cases.write_text(json.dumps([{"id": "ordinary_control", "turns": [
            {"id": "look", "seat": "player", "text": "Inspect the dispatch folio."},
            {"id": "look_again", "seat": "player", "duplicate_of": "look", "reopen_before": True},
        ]}]), encoding="utf-8")
        proc = subprocess.run([sys.executable, "-B", "tools/declaration_trial.py", "--cases", str(cases),
                               "--output", str(output), "--backend", "stub"], cwd=ROOT, capture_output=True,
                              text=True, encoding="utf-8", timeout=90)
        assert not proc.returncode, proc.stdout + proc.stderr
        report = json.loads(output.read_text(encoding="utf-8"))
        assert report["status"] == "complete"
        direct, graph = sorted(report["rows"], key=lambda row: row["arm"])
        assert direct["initial"] == graph["initial"] and direct["arm"] == "direct" and graph["arm"] == "graph"
        for row in (direct, graph):
            original, retry = row["turns"]
            assert set(original["pages"]) == {"player", "nera", "corin", "ivo"}
            assert original["pages"]["player"] and not any(original["pages"][p] for p in ("nera", "corin", "ivo"))
            assert original["facts"][0]["action"] == "inspect"
            assert retry["admission"] == "duplicate" and retry["after"] == original["after"] == row["reopened"]
            assert retry["receipt"] == original["receipt"] and not retry["calls"]
        print("ok identical paired starts, ordinary receipt, four seats, reopen, replay")


if __name__ == "__main__":
    run()
