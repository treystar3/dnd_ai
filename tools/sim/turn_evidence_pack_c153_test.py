"""(c153) A blind baseline retains every turn and keeps the source of each observation in its key."""
import hashlib
import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TOOL = ROOT / "tools" / "turn_evidence_pack.py"
STAGES = ("input", "interpretation", "committed", "brief", "draft", "page", "reopened")
bad = []


def check(name, passed):
    print(("ok   " if passed else "FAIL ") + name)
    if not passed:
        bad.append(name)


def run(source, out, seed=153):
    return subprocess.run([sys.executable, str(TOOL), str(source), "--out", str(out), "--seed", str(seed)],
                          capture_output=True, text=True, encoding="utf-8")


def trace(arm, turn):
    stages = {name: {"status": "unknown", "reason": f"secret reason from {arm}"} for name in STAGES}
    for stage, words in {"input": "Open the gate.", "committed": f"The gate moved {turn} times.",
                         "page": f"It creaks.\nIt swings again ({turn}).", "draft": "secret rejected prose"}.items():
        stages[stage] = {"status": "observed", "text": words, "source": f"secret/{arm}.json#{turn}/{stage}"}
    stages["brief"] = {"status": "not_applicable", "reason": f"secret reason from {arm}"}
    return {"arm": arm, "session": "secret campaign", "turn": turn, "domain": "secret domain",
            "surface": "secret surface", "metadata": {"secret switch": True}, "stages": stages}


def write_rows(source, rows):
    source.write_text("".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8")


with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    source, out = root / "turns.jsonl", root / "pack"
    rows = [trace("hidden alpha", "1"), trace("hidden alpha", "2"), trace("hidden beta", "1")]
    rows[-1]["stages"]["page"] = {"status": "unknown", "reason": "secret missing transcript"}
    rows[1]["stages"]["page"]["text"] = ""
    rows[1]["stages"]["committed"] = {"status": "not_applicable", "reason": "secret diagnostic input"}
    write_rows(source, rows)
    built = run(source, out)
    check("the command builds a packet from turn evidence", built.returncode == 0)
    if built.returncode:
        print(built.stderr)
        sys.exit(1)
    public = out / "reader" / "cards.jsonl"
    docs = [json.loads(line) for line in public.read_text(encoding="utf-8").splitlines()]
    key = json.loads((out / "key.json").read_text(encoding="utf-8"))
    check("each original row is recovered once, even when its input matches another turn",
          len(docs) == len(rows) == len(key["cards"]) and sorted(rows, key=lambda r: (r["arm"], r["turn"])) ==
          sorted(key["cards"].values(), key=lambda r: (r["arm"], r["turn"])))
    check("private text, labels, provenance and metadata stay out of the reader directory",
          list(public.parent.iterdir()) == [public] and "secret" not in public.read_text(encoding="utf-8")
          and "hidden" not in public.read_text(encoding="utf-8"))
    for card in docs:
        stages = key["cards"][str(card["card"])]["stages"]
        check(f"card {card['card']} has only its own input, committed facts and shown page",
              set(card) == {"card", "input", "committed", "page"} and
              all(card[k] == {field: val for field, val in stages[k].items() if field in ("status", "text")}
                  for k in ("input", "committed", "page")))
    check("missing, inapplicable, and known empty survive as distinct evidence",
          {"status": "unknown"} in [c["page"] for c in docs] and
          {"status": "not_applicable"} in [c["committed"] for c in docs] and
          {"status": "observed", "text": ""} in [c["page"] for c in docs])
    check("coverage includes the unknown page in its denominator",
          key["coverage"]["page"] == {"observed": 2, "unknown": 1, "not_applicable": 0})
    check("the key fingerprints the actual input and the exact reader file",
          key["input_sha256"] == hashlib.sha256(source.read_bytes()).hexdigest() and
          key["cards_sha256"] == hashlib.sha256(public.read_bytes()).hexdigest())
    again = root / "again"
    check("a fixed seed reproduces the packet", run(source, again).returncode == 0 and
          (again / "reader" / "cards.jsonl").read_bytes() == public.read_bytes())
    shuffled = root / "shuffled"
    check("a different seed changes the order of these three distinct pages", run(source, shuffled, 154).returncode == 0 and
          (shuffled / "reader" / "cards.jsonl").read_bytes() != public.read_bytes())
    check("a frozen packet cannot be overwritten", run(source, out, 99).returncode != 0 and
          (again / "key.json").read_bytes() == (out / "key.json").read_bytes())

    for name, alter in (
        ("absent stage", lambda row: row["stages"].pop("page")),
        ("uncited observation", lambda row: row["stages"]["input"].pop("source")),
        ("unexplained gap", lambda row: row["stages"]["reopened"].update(reason=" ")),
        ("unknown with prose", lambda row: row["stages"]["reopened"].update(text="imputed")),
        ("invented evidence status", lambda row: row["stages"]["committed"].update(status="probably")),
    ):
        changed = trace("test", "2")
        alter(changed)
        write_rows(source, [rows[0], changed])
        target = root / name
        failed = run(source, target)
        check(name + " rejects the batch and identifies the input line", failed.returncode != 0 and
              "line 2" in failed.stderr and not target.exists())
    write_rows(source, [rows[0], rows[0]])
    failed = run(source, root / "duplicate")
    check("two rows cannot claim the same turn in the same arm and session",
          failed.returncode != 0 and "line 2" in failed.stderr and not (root / "duplicate").exists())
    wrong_page = trace("hidden beta", "2")
    wrong_page["stages"]["page"] = rows[0]["stages"]["page"]
    write_rows(source, [rows[0], wrong_page])
    failed = run(source, root / "shared-page")
    check("one observed page locator cannot be attributed to two distinct turns",
          failed.returncode != 0 and "line 2" in failed.stderr and not (root / "shared-page").exists())
    source.write_text('{"stages":{},"stages":{}}\n', encoding="utf-8")
    failed = run(source, root / "ambiguous")
    check("a repeated JSON field cannot silently replace evidence",
          failed.returncode != 0 and "duplicate" in failed.stderr.lower() and not (root / "ambiguous").exists())
    source.write_text("", encoding="utf-8")
    check("empty input cannot produce a clean packet", run(source, root / "empty").returncode != 0 and
          not (root / "empty").exists())

print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad))
sys.exit(1 if bad else 0)
