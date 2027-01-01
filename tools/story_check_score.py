"""(f1190) The story check scored on passages the game's model wrote (docs/design/40 step 1; docs/design/42 rows 4b to 4d).

Each case is a passage, the engine's record of that moment, and a label two readers agreed on without seeing each other's
(data/replay/story_check). The check (engine/story_reader.py story) is given the passage and the record, never the label.

A false claim is caught when the check makes a find of its verdict (contradicts, or unbacked) and of its kind, or of another kind both
readers held equally right for the same claim (`also`). A true passage is flagged when the check makes any find in it.

  python tools/story_check_score.py                  the practice set, with the true passages flagged by group
  python tools/story_check_score.py --wrong [N]      ...and the first N cases it gets wrong
  python tools/story_check_score.py --heldout        the held-out set: counts by kind only, never a word of a case

The sets and this file are held to the hashes in data/replay/story_check/hashes.json; a set that has changed is not scored. Exit 0 when
every target is met, 1 when one is not, 2 when a set is not the one that was kept."""
from __future__ import annotations

import collections
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
SETS = ROOT / "data" / "replay" / "story_check"
KINDS = ("coin", "item", "count", "creature", "step")
VERDICTS = ("contradicts", "unbacked")
OVERALL, EACH_KIND, EACH_VERDICT, TRUE_FLAGGED = 0.80, 0.60, 0.80, 0.02


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def kept(name: str) -> bool:
    want = json.loads((SETS / "hashes.json").read_text(encoding="utf-8"))
    return want.get(name) == digest(SETS / name)


def load(name: str) -> list[dict]:
    return [json.loads(line) for line in (SETS / name).read_text(encoding="utf-8").splitlines() if line.strip()]


def finds_of(case: dict) -> list[dict]:
    from engine import story_reader as passage_checks
    story = getattr(passage_checks, "story", None)
    return story(case["text"], case["record"], speaker=case.get("speaker") or "") if story else []


def caught(case: dict, finds: list[dict]) -> bool:
    names = {case["kind"], *(case.get("also") or ())}
    return any(f["verdict"] == case["verdict"] and f["kind"] in names for f in finds)


def main(args: list[str]) -> int:
    heldout = "--heldout" in args
    name = "heldout.jsonl" if heldout else "practice.jsonl"
    if not kept(name) or not kept_script():
        print(f"{name} or this script is not the one that was kept (data/replay/story_check/hashes.json): not scored")
        return 2
    cases = load(name)
    false = [c for c in cases if c["label"] == "false"]
    true = [c for c in cases if c["label"] == "true"]
    found = {c["id"]: finds_of(c) for c in cases}
    hit = {c["id"]: caught(c, found[c["id"]]) for c in false}
    flagged = [c for c in true if found[c["id"]]]

    met = []

    def row(label: str, some: list[dict], bar: float) -> None:
        got = sum(hit[c["id"]] for c in some)
        share = got / len(some) if some else 0.0
        met.append(share >= bar)
        print(f"  {label:<13}{len(some):>6}{got:>8}{share:>9.1%}   at least {bar:.0%}   {'met' if met[-1] else 'NOT MET'}")

    print(f"STORY CHECK, {'held-out' if heldout else 'practice'} set: {len(false)} false claims, {len(true)} true passages")
    print(f"  {'':<13}{'cases':>6}{'caught':>8}{'share':>9}   target")
    for kind in KINDS:
        row(kind, [c for c in false if c["kind"] == kind], EACH_KIND)
    for verdict in VERDICTS:
        row(verdict, [c for c in false if c["verdict"] == verdict], EACH_VERDICT)
    row("all false", false, OVERALL)
    share = len(flagged) / len(true) if true else 1.0
    met.append(share <= TRUE_FLAGGED)
    print(f"  {'true flagged':<13}{len(true):>6}{len(flagged):>8}{share:>9.1%}   at most {TRUE_FLAGGED:.0%}    {'met' if met[-1] else 'NOT MET'}")
    named = sum(1 for c in false if found[c["id"]] and not hit[c["id"]])
    print(f"  (false claims with a find of another kind or verdict only, not counted as caught: {named})")
    print("EVERY TARGET MET" if all(met) else "NOT MET")
    if heldout:
        return 0 if all(met) else 1

    groups = collections.Counter(c["group"] for c in true)
    wrong = collections.Counter(c["group"] for c in flagged)
    print("  true flagged by group: " + ", ".join(f"{g} {wrong[g]}/{n}" for g, n in groups.most_common()))
    if "--wrong" in args:
        after = args[args.index("--wrong") + 1:]
        most = int(after[0]) if after and after[0].isdigit() else 10
        for c in ([c for c in false if not hit[c["id"]]] + flagged)[:most]:
            print(f"\n{c['id']} {c['label']} {c.get('kind') or c.get('group')} {c.get('verdict', '')} {c.get('claim', '')}")
            print("  TEXT  ", c["text"])
            print("  RECORD", json.dumps(c["record"], ensure_ascii=False))
            print("  FOUND ", json.dumps(found[c["id"]], ensure_ascii=False))
    return 0 if all(met) else 1


def kept_script() -> bool:
    want = json.loads((SETS / "hashes.json").read_text(encoding="utf-8"))
    return want.get("tools/story_check_score.py") == digest(Path(__file__).resolve())


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main(sys.argv[1:]))
