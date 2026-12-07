"""Cut a live road-rescue runs.json down to what an offline replay needs: the model's replies, the dice, the page (c210)."""
import argparse
import json
from pathlib import Path

PHASES = ("attempt", "retry", "look")


def cut_turn(turn):
    # (c210) Every draft in order, rejected ones too: the gateway log, not the accepted calls.
    replies = [dict(task=g["task"], raw=g["raw"], error=g["error"]) for g in turn["gateway_attempts"]]
    tasks = [c["task"] for c in turn["calls"] if c["task"] and c.get("op", "chat") == "chat"]
    aid = turn["after"]["aid"] or {}
    return dict(phase=turn["phase"], input=turn["input"], tasks=tasks, replies=replies,
                rolls=[dict(odds=r["odds"], degree=r["degree"], die=r["die"]) for r in turn["rolls"]],
                page=[dict(kind=p["kind"], text=p["text"], speaker=p.get("speaker", "")) for p in turn["page"]],
                aid=aid, coins=turn["after"]["coins"])


def cut(runs):
    return [dict(arm=r["arm"], wording_id=r["wording_id"],
                 turns=[cut_turn(t) for t in r["turns"] if t["phase"] in PHASES]) for r in runs]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--runs", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    args = p.parse_args()
    runs = json.loads(args.runs.read_text(encoding="utf-8"))
    args.out.write_text(json.dumps(dict(version=1, runs=cut(runs)), ensure_ascii=True, indent=1) + "\n", encoding="utf-8")
    print(f"Wrote {len(runs)} runs to {args.out}")


if __name__ == "__main__":
    main()
