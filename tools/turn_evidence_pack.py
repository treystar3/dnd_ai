"""Build source-hidden turn cards for the Meravia baseline (c153).

    python tools/turn_evidence_pack.py TRACES.jsonl --out NEW_DIR [--seed N]

Write one JSON object per turn. Give each row nonempty strings for arm, session,
turn, domain and surface. The triple (arm, session, turn) identifies the turn.
Extra top-level metadata, e.g. whether an interpretation was injected, is private.
The stages object must contain input, interpretation, committed, brief, draft
(first model draft), page (actually shown) and reopened (state after reopening).
For each stage use one of these objects:

    {"status":"observed","text":"...","source":"artifact path and turn-specific locator"}
    {"status":"unknown","reason":"..."}
    {"status":"not_applicable","reason":"..."}

Quote inputs, drafts and shown words exactly. An observed empty string records
known silence. For committed state, describe the observed change or lack of one.
Use unknown for missing evidence and not_applicable when the stage did not apply.
Keep source and switch labels out of the public text. A page locator must identify
one turn. Investigators verify locators against the underlying captures.

Give readers reader/cards.jsonl. It contains only shuffled card numbers, input,
committed facts and page. key.json retains all source rows, gap reasons, seed,
stage coverage and file digests. The counts describe capture coverage, not scores.
"""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import secrets
import sys
from tempfile import TemporaryDirectory

import judge_sheet

STAGES = ("input", "interpretation", "committed", "brief", "draft", "page", "reopened")
STATUSES = ("observed", "unknown", "not_applicable")
PUBLIC_STAGES = ("input", "committed", "page")


def unique_fields(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError(f"duplicate JSON field {key!r}")
        obj[key] = value
    return obj


def validate(row):
    if not isinstance(row, dict):
        raise ValueError("expected a JSON object")
    for field in ("arm", "session", "turn", "domain", "surface"):
        if not isinstance(row.get(field), str) or not row[field].strip():
            raise ValueError(f"{field} must be a nonempty string")
    stages = row.get("stages")
    if not isinstance(stages, dict) or set(stages) != set(STAGES):
        raise ValueError("stages must contain exactly " + ", ".join(STAGES))
    for name, stage in stages.items():
        if not isinstance(stage, dict) or stage.get("status") not in STATUSES:
            raise ValueError(f"{name} must have a status of " + ", ".join(STATUSES))
        if stage["status"] == "observed":
            if (set(stage) != {"status", "source", "text"} or not isinstance(stage["text"], str)
                    or not isinstance(stage["source"], str) or not stage["source"].strip()):
                raise ValueError(f"observed {name} requires text and a nonempty source locator")
        elif set(stage) != {"status", "reason"} or not isinstance(stage["reason"], str) or not stage["reason"].strip():
            raise ValueError(f"{stage['status']} {name} requires a nonempty reason")


def parse(raw):
    rows = []
    seen = set()
    page_lines = {}
    for line_number, line in enumerate(raw.decode("utf-8-sig").split("\n"), 1):
        if not line.strip():
            continue
        try:
            row = json.loads(line, object_pairs_hook=unique_fields)
            validate(row)
            identity = (row["arm"], row["session"], row["turn"])
            if identity in seen:
                raise ValueError(f"duplicate turn {identity!r}")
            page = row["stages"]["page"]
            if page["status"] == "observed":
                locator = page["source"].strip()
                if locator in page_lines:
                    raise ValueError(f"page locator was already attributed to the turn on line {page_lines[locator]}")
                page_lines[locator] = line_number
        except ValueError as err:
            raise ValueError(f"line {line_number}: {err}") from err
        seen.add(identity)
        rows.append(row)
    if not rows:
        raise ValueError("no turns in input")
    return rows


def write(source, out, seed):
    judge_sheet.refuse(out)
    if out.exists():
        raise FileExistsError(f"output directory already exists: {out}")
    raw = source.read_bytes()
    rows = parse(raw)
    cards = []
    key = {"seed": seed, "input_sha256": hashlib.sha256(raw).hexdigest(), "cards": {}}
    for n, index in enumerate(judge_sheet.order(len(rows), seed), 1):
        row = rows[index]
        key["cards"][str(n)] = row
        card = {"card": n}
        for name in PUBLIC_STAGES:
            stage = row["stages"][name]
            card[name] = {k: stage[k] for k in ("status", "text") if k in stage}
        cards.append(json.dumps(card, ensure_ascii=False))
    key["coverage"] = {}
    for name in STAGES:
        counts = Counter(row["stages"][name]["status"] for row in rows)
        key["coverage"][name] = {status: counts[status] for status in STATUSES}
    body = ("\n".join(cards) + "\n").encode("utf-8")
    key["cards_sha256"] = hashlib.sha256(body).hexdigest()
    out.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=out.parent) as temp:
        # (c153) Publish the trace key and reader cards together, after both files close.
        packet = Path(temp) / "packet"
        (packet / "reader").mkdir(parents=True)
        (packet / "reader" / "cards.jsonl").write_bytes(body)
        (packet / "key.json").write_text(json.dumps(key, ensure_ascii=False, indent=2) + "\n",
                                         encoding="utf-8", newline="\n")
        packet.rename(out)
    return len(cards)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("source", type=Path)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--seed", type=int)
    args = ap.parse_args()
    try:
        n = write(args.source, args.out, args.seed if args.seed is not None else secrets.randbits(64))
    except (OSError, ValueError, judge_sheet.Refused) as err:
        print(err, file=sys.stderr)
        return 2
    print(f"{n} cards in {args.out / 'reader' / 'cards.jsonl'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
