"""(f1190) The story check's cases are the ones that were kept: both sets and the score script match their hashes, each set holds enough
false claims, true passages and inventions, and the two sets share no passage and no play. It prints counts only, never a case's words:
the held-out set is not to be read by whoever writes the check.

Run: python tools/sim/story_check_cases_1190_test.py"""
import contextlib
import io
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))
import story_check_score as score

bad: list[str] = []


def check(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name + ("" if ok else f"  {detail}"))
    if not ok:
        bad.append(name)


sets = {n: score.load(n) for n in ("practice.jsonl", "heldout.jsonl")}
for n, cases in sets.items():
    false = [c for c in cases if c["label"] == "false"]
    true = [c for c in cases if c["label"] == "true"]
    check(f"{n} is the set that was kept", score.kept(n))
    check(f"{n}: at least 60 false claims, 200 true passages and 60 inventions",
          len(false) >= 60 and len(true) >= 200 and sum(c["group"] == "invention" for c in true) >= 60, (len(false), len(true)))
    check(f"{n}: every kind and both verdicts are in it",
          {c["kind"] for c in false} == set(score.KINDS) and {c["verdict"] for c in false} == set(score.VERDICTS))
    check(f"{n}: a wrong count or a step told as done is always against the record",
          all(c["verdict"] == "contradicts" for c in false if c["kind"] in ("count", "step")))
check("the score script is the one that was kept", score.kept_script())

passages, plays = ([{f(c) for c in cases} for cases in sets.values()]
                   for f in (lambda c: re.sub(r"\W+", "", c["text"].lower()), lambda c: str(Path(c["source"]["log"]).parent)))
check("no passage is in both sets", not passages[0] & passages[1], len(passages[0] & passages[1]))
check("no play is in both sets", not plays[0] & plays[1], len(plays[0] & plays[1]))
learnt = score.load("fitting.jsonl")                                    # (f1223) what the sums are fitted to beside the practice set
same = [({f(c) for c in learnt} & theirs[1]) for f, theirs in ((lambda c: re.sub(r"\W+", "", c["text"].lower()), passages), (lambda c: str(Path(c["source"]["log"]).parent), plays))]
check("what the sums are fitted to shares no passage and no play with the held-out set", not any(same), [len(s) for s in same])

from llm import passage_checks                                           # (f1221) the check reads with the game's model, and the suite has none: a stand-in finds nothing
passage_checks.story = lambda text, record, speaker="": []
with contextlib.redirect_stdout(io.StringIO()) as out:
    score.main([])
said = out.getvalue()
check("the practice score prints a row for every kind", all(k in said for k in score.KINDS), said[-300:])

print(f"\n{len(bad)} failed" if bad else "\nall passed")
sys.exit(1 if bad else 0)
