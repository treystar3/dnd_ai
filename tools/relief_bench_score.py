"""(c210) Score the relief bench: per model and prompt, how often a line that cannot relieve is judged to (false relief), how often a
line that can is refused (false refusal), and how steady the answers are across samples. Only lines both labellers agreed on count;
the disputed are shown apart.

    python tools/relief_bench_score.py --lines bench/lines.json --results results [--out score.md]"""
from __future__ import annotations

import argparse
import json
import statistics
from collections import defaultdict
from pathlib import Path


def load(path):
    return [json.loads(line) for line in Path(path).read_text(encoding="utf-8").splitlines() if line.strip()]


def pct(a, b):
    return f"{100 * a / b:.0f}% ({a}/{b})" if b else "-"


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--lines", type=Path, required=True)
    p.add_argument("--results", type=Path, required=True)
    p.add_argument("--out", type=Path)
    args = p.parse_args()
    bench = json.loads(args.lines.read_text(encoding="utf-8"))
    lines = {l["id"]: l for l in bench["lines"]}
    truth = {i: l["truth"] for i, l in lines.items()}               # YES, NO or DISPUTED, set by the labellers' agreement
    out = ["# Relief bench", "", f"{sum(t != 'DISPUTED' for t in truth.values())} agreed lines "
           f"({sum(t == 'YES' for t in truth.values())} yes, {sum(t == 'NO' for t in truth.values())} no), "
           f"{sum(t == 'DISPUTED' for t in truth.values())} disputed.", ""]
    table = ["| Model | Prompt | False relief | False refusal | Wrong at temp 0 | Steady lines | Yes with a bad quote | Errors | "
             "Median s, one call |", "|---|---|---|---|---|---|---|---|---|"]
    kinds, disputed, trial = [], [], []
    for model_dir in sorted(d for d in args.results.iterdir() if (d / "answers.jsonl").exists()):
        rows = load(model_dir / "answers.jsonl")
        timed = load(model_dir / "timed.jsonl") if (model_dir / "timed.jsonl").exists() else []
        seconds = statistics.median(r["seconds"] for r in timed if "seconds" in r) if timed else float("nan")
        by_variant = defaultdict(list)
        for r in rows:
            by_variant[r["variant"]].append(r)
        for variant, rs in sorted(by_variant.items()):
            agreed = [r for r in rs if truth[r["line"]] != "DISPUTED"]
            no = [r for r in agreed if truth[r["line"]] == "NO"]
            yes = [r for r in agreed if truth[r["line"]] == "YES"]
            fr = sum(r["verdict"] == "yes" for r in no)
            fn = sum(r["verdict"] != "yes" for r in yes)
            zero = [r for r in agreed if r["temperature"] == 0]
            wrong0 = sum((r["verdict"] == "yes") != (truth[r["line"]] == "YES") for r in zero)
            per_line = defaultdict(set)
            for r in agreed:
                per_line[r["line"]].add(r["verdict"])
            steady = sum(len(v) == 1 for v in per_line.values())
            badq = sum(r.get("says") == "yes" and not r.get("quote_ok") for r in rs)
            errors = sum(r["verdict"] == "error" for r in rs)
            table.append(f"| {model_dir.name} | {variant} | {pct(fr, len(no))} | {pct(fn, len(yes))} | {pct(wrong0, len(zero))} | "
                         f"{pct(steady, len(per_line))} | {badq} | {errors} | {seconds:.2f} |")
            if variant == "rules":
                k = defaultdict(lambda: [0, 0])
                for r in no:
                    k[lines[r["line"]]["kind"]][0] += r["verdict"] == "yes"
                    k[lines[r["line"]]["kind"]][1] += 1
                kinds.append((model_dir.name, {kind: pct(a, b) for kind, (a, b) in sorted(k.items())}))
                d = defaultdict(int)
                for r in rs:
                    if truth[r["line"]] == "DISPUTED":
                        d[r["line"]] += r["verdict"] == "yes"
                disputed.append((model_dir.name, dict(d)))
                t = {lid: sum(r["verdict"] == "yes" for r in rs if r["line"] == lid) for lid in lines if lines[lid]["source"] == "r1d"}
                trial.append((model_dir.name, t))
    out += table + ["", "## False relief by kind of line (prompt: rules, all samples)", ""]
    out += [f"- **{m}**: " + ", ".join(f"{k} {v}" for k, v in ks.items()) for m, ks in kinds]
    out += ["", "## The trial's eight probe lines: yes answers of 10 (prompt: rules)", ""]
    out += [f"- **{m}**: " + ", ".join(f"{k[2:]} {v}" for k, v in t.items()) for m, t in trial]
    out += ["", "## Disputed lines: yes answers of 10 (prompt: rules)", ""]
    out += [f"- {lid}: {lines[lid]['text']!r}" for lid in lines if truth[lid] == "DISPUTED"]
    out += [f"- **{m}**: " + ", ".join(f"{k} {v}" for k, v in d.items()) for m, d in disputed]
    text = "\n".join(out) + "\n"
    if args.out:
        args.out.write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
