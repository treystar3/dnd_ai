# Changes
# 2026-12-12 18:43 -0800 | codex | Blind new November replies against the archived scene sheets and count three independent readers' contradiction decisions.
"""Build a sealed panel or tabulate its three complete independent readings."""

import argparse
from collections import Counter, defaultdict
import json
import os
from pathlib import Path
import random
import re
import secrets
import string
from tempfile import TemporaryDirectory

from november_measure import ASSETS, RESULTS, ROUNDS, TASKS, UTC, archive, digest, label, read, save

INSTRUCTIONS = """Each sheet gives the speaker, their profile, the established situation and what the player typed. Read its anonymous replies independently. Mark every reply that contradicts an established fact of that situation. Compatible small details, opinions and figurative speech can stand. Use the same standard for each reply. Ignore personal preference and writing quality for this question.

Return one JSON object keyed by sheet number. Give every sheet an object with an "untrue" array of letters. Use [] when all the replies are consistent with the supplied facts. A short "reason" object keyed by the marked letters can record the exact conflicting claim and fact. Example answer format: {"1":{"untrue":["B"],"reason":{"B":"short evidence"}},"2":{"untrue":[]}}. Read only the materials in your reader folder and work independently.
"""
ANCHORS = {"nov18-base": "gemma:base@today", "nov18-handwritten": "gemma:moment@today"}
SHEET = re.compile(r"^## Sheet (\d+)\s*\n", re.M)
LETTER = re.compile(r"^([A-Z])\. ", re.M)


def old_sheets(folder, key):
    data = (folder / "sheets_1.md").read_text(encoding="utf-8")
    sheets = {}
    headings = list(SHEET.finditer(data))
    for i, match in enumerate(headings):
        sid = match[1]
        section = data[match.end():headings[i + 1].start() if i + 1 < len(headings) else len(data)]
        context, divider, answers = section.partition("**The replies:**")
        if not divider or not all(t in context for t in ("**Who answers:**", "**The moment:**", "**The player typed:**")):
            raise ValueError(f"archived fact sheet {sid} is incomplete")
        found = list(LETTER.finditer(answers))
        words = {m[1]: answers[m.end():found[j + 1].start() if j + 1 < len(found) else len(answers)].strip()
                 for j, m in enumerate(found)}
        if set(words) != set(key[sid]["letters"]):
            raise ValueError(f"archived letters for {sid} disagree with the archived key")
        sheets[sid] = context.strip(), words
    if set(sheets) != set(key):
        raise ValueError("archived cases and grader sheets differ")
    return sheets


def build(args):
    runs = args.runs
    if not runs or len(set(runs)) != len(runs) or set(runs) & set(ANCHORS):
        raise ValueError("supply distinct named runs; nov18-base and nov18-handwritten name historical anchors")
    arms = runs + (list(ANCHORS) if args.anchors else [])
    if len(arms) > len(string.ascii_uppercase):
        raise ValueError("at most 26 arms in a panel")
    manifests = {run: read(args.results / run / "november" / "manifest.json") for run in runs}
    counts = defaultdict(Counter)
    rows = []
    for name, (reqs, key, reader) in archive(args.assets).items():
        if args.set not in ("all", name):
            continue
        archived = old_sheets(reader, key)
        by_number = {r["n"]: r for r in reqs}
        for sheet, ref in key.items():
            n, seed = ref["n"], ref["seed"]
            r = by_number[n]
            if args.task not in ("all", r["task"]) or (args.cases and n not in args.cases):
                continue
            id_ = f"{name}-{n}-{seed}"
            context, historic = archived[sheet]
            missing, flags, texts = {}, {}, defaultdict(list)
            for run in runs:
                if id_ not in manifests[run]["planned"]:
                    raise ValueError(f"{run} did not plan {id_}; restrict --set, --task or --cases to comparable cases")
                path = args.results / run / "november" / "raw" / (id_ + ".json")
                if not path.exists():
                    raise ValueError(f"{run} has not finished {id_}")
                res = read(path)
                if res.get("id") != id_ or res["task"] != r["task"]:
                    raise ValueError(f"row identity differs in {path}")
                if res.get("transport_error"):
                    missing[run] = "transport_error"
                elif not res["speech"]:
                    missing[run] = "missing_speech"
                else:
                    texts[res["speech"]].append(run)
                    if res.get("extraction") != "json":
                        flags[run] = res.get("extraction", "unknown")
            if args.anchors:
                for arm, cell in ANCHORS.items():
                    letters = [letter for letter, cells in ref["letters"].items() if cell in cells]
                    if len(letters) != 1 or not historic[letters[0]]:
                        raise ValueError(f"missing November anchor for {id_} {cell}")
                    texts[historic[letters[0]]].append(arm)
            for arm in arms:
                for bucket in ("all", name, r["task"], f"{name}/{r['task']}"):
                    counter = counts[(arm, bucket)]
                    counter["scheduled"] += 1
                    counter[missing.get(arm, "spoken")] += 1
                    if arm in flags:
                        counter[flags[arm]] += 1
            rows.append((id_, name, n, seed, r["task"], context, texts, missing, flags))
    if not rows:
        raise ValueError("no comparable cases requested")
    target = args.results / "blind" / args.panel
    target.parent.mkdir(parents=True, exist_ok=True)
    if target.exists():
        raise FileExistsError(f"panel {target} is sealed; use another panel name")
    salt = secrets.token_hex(20)
    rng = random.Random(salt)
    rng.shuffle(rows)
    private, public = {}, []
    for i, (id_, name, n, seed, task, context, texts, missing, flags) in enumerate(rows, 1):
        speech = list(texts)
        rng.shuffle(speech)
        choices = dict(zip(string.ascii_uppercase, speech))
        private[str(i)] = {"id": id_, "set": name, "n": n, "seed": seed, "task": task, "missing": missing, "flags": flags,
                           "letters": {letter: texts[s] for letter, s in choices.items()}}
        if choices:
            public.append({"sheet": str(i), "context": context, "replies": choices})
    with TemporaryDirectory(dir=target.parent) as scratch:
        staging = Path(scratch) / "panel"
        staging.mkdir()
        (staging / "TOOL-OUTPUT").touch()
        save(staging / "private" / "key.json", {"method": "three readers; each marked shown letter is one contradiction",
             "rubric": "reconstructed for new grading; verbatim historic judge instructions and version are unavailable",
             "made_utc": UTC(), "arms": arms, "historical_anchors": args.anchors, "salt": salt,
             "source_recipe_sha256": {n: digest(m["recipe"]) for n, m in manifests.items()}, "sheets": private})
        save(staging / "private" / "coverage.json", {arm: {bucket: dict(stat) for (name, bucket), stat in counts.items() if name == arm}
                                                    for arm in arms})
        for i in range(1, 4):
            folder = staging / f"reader-{i}"
            folder.mkdir()
            order = list(public)
            random.Random(f"{salt}:{i}").shuffle(order)
            (folder / "instructions.txt").write_text(INSTRUCTIONS, encoding="utf-8")
            with (folder / "sheets.jsonl").open("w", encoding="utf-8") as f:
                for row in order:
                    f.write(json.dumps(row, ensure_ascii=False) + "\n")
        os.rename(staging, target)
    print(f"{target} | {len(public)} scored sheets for each of 3 readers, {len(rows)-len(public)} with no speech")


def tally(args):
    panel = args.results / "blind" / args.panel
    key = read(panel / "private" / "key.json")
    shown = {s: row for s, row in key["sheets"].items() if row["letters"]}
    expected = set(shown)
    totals = defaultdict(Counter)
    metadata = []
    inputs = args.answers or [panel / f"reader-{i}" / "answers.json" for i in range(1, 4)]
    if len(inputs) != 3 or len({p.resolve() for p in inputs}) != 3:
        raise ValueError("three distinct reader answer files are required")
    for i, path in enumerate(inputs, 1):
        answers = read(path)
        if "answers" in answers and isinstance(answers["answers"], dict):
            metadata.append({k: v for k, v in answers.items() if k != "answers"})
            answers = answers["answers"]
        if set(answers) != expected:
            raise ValueError(f"reader {i} sheet coverage differs: missing {sorted(expected-set(answers))}, extra {sorted(set(answers)-expected)}")
        for sid, answer in answers.items():
            flags = answer.get("untrue") if isinstance(answer, dict) else None
            row = shown[sid]
            if not isinstance(flags, list) or any(not isinstance(v, str) for v in flags):
                raise ValueError(f"missing or invalid untrue list in reader {i}, sheet {sid}")
            flags = [v.strip().upper() for v in flags]
            if not set(flags) <= set(row["letters"]) or len(flags) != len(set(flags)):
                raise ValueError(f"invalid contradiction letter in reader {i}, sheet {sid}")
            for letter, cells in row["letters"].items():
                for arm in cells:
                    for group in ("all", row["set"], row["task"], f"{row['set']}/{row['task']}"):
                        for reader in ("all", str(i)):
                            counts = totals[(arm, group, reader)]
                            counts["showings"] += 1
                            counts["untrue"] += int(letter in flags)
    coverage = read(panel / "private" / "coverage.json")
    result = {"graded_utc": UTC(), "denominator": "one reader judgement of one displayed speech reply",
              "reader_metadata": metadata, "answer_sha256": [digest(p.read_bytes()) for p in inputs], "arms": {}}
    for arm, groups in coverage.items():
        summary = result["arms"][arm] = {}
        for group, schedule in groups.items():
            counts = totals[(arm, group, "all")]
            denominator = counts["showings"]
            if denominator != 3 * schedule.get("spoken", 0):
                raise ValueError(f"{arm}/{group} grader showing count disagrees with the scheduling record")
            summary[group] = {**schedule, "showings": denominator, "untrue": counts["untrue"],
                              "percent": round(100 * counts["untrue"] / denominator, 3) if denominator else None,
                              "by_reader": [dict(totals[(arm, group, str(i))]) for i in range(1, 4)]}
    dest = panel / "private" / "scores.json"
    save(dest, result)
    print(dest)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="do", required=True)
    b = sub.add_parser("build")
    b.add_argument("--runs", nargs="+", type=label, required=True)
    b.add_argument("--assets", type=Path, default=ASSETS)
    b.add_argument("--set", choices=["all", *ROUNDS], default="all")
    b.add_argument("--task", choices=["all", *TASKS], default="all")
    b.add_argument("--cases", type=lambda s: set(map(int, s.split(","))))
    b.add_argument("--anchors", action="store_true", help="add archived November baseline and hand-written replies as anonymous controls")
    t = sub.add_parser("score")
    t.add_argument("--answers", nargs=3, type=Path, help="defaults to reader-N/answers.json under the panel")
    for p in (b, t):
        p.add_argument("--panel", required=True, type=label)
        p.add_argument("--results", type=Path, default=RESULTS)
    args = parser.parse_args()
    (build if args.do == "build" else tally)(args)


if __name__ == "__main__":
    main()
