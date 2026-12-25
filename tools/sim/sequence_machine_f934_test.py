"""(f934) The owner's worked example 2 on the real engine: a Hypothesis state machine of take, drop, buy, sell, move, wait and save and
reopen, one or two characters. It reuses tools/sim/seqwalk.py unchanged (its start, its line builders, its checks, its model and its
replay file) with the seeded Draw replaced by HypothesisDraw, the same three choices over Hypothesis draws, so Hypothesis draws the
start and every line and shrinks a failure to the fewest steps. The KNOWN faults are the walker test's (sequence_walk_f934_test.py).
A failure is written as a replay file in the walker's format, the shrunk one last; the walker plays it: --replay FILE.
Settings for the suite (the design's "Settings for Hypothesis"): derandomize (the same 8 games every run), no deadline, too_slow
suppressed, no example database, a few games of a few steps. For use outside the suite, --explore N plays N games of 25 steps that are
NOT derandomized (new games each run, still no database) and writes each failure as a replay file under --out (machine_failure.json,
the shrunk one last, and a copy named explore_<time>.json that the next run does not overwrite).
With hypothesis not installed this test prints a skipped line and passes (the seeded walker needs nothing). Hypothesis is not in
requirements.txt because that file lists only what the game needs to run; install it by hand to run this test.
Run: python tools/sim/sequence_machine_f934_test.py
     python tools/sim/sequence_machine_f934_test.py --planted [--examples 40]   (each planted fault found and shrunk)
     python tools/sim/sequence_machine_f934_test.py --explore 200 [--out DIR]    (new games each run; exit 1 on a failure)"""
import argparse
import os
import shutil
import sys
import time
from pathlib import Path
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
sys.path.insert(0, str(HERE))
import simlib

try:
    from hypothesis import HealthCheck, Phase, settings, strategies as st
    from hypothesis.stateful import RuleBasedStateMachine, initialize, rule, run_state_machine_as_test
except ImportError:
    print("ok   (skipped: hypothesis is not installed here; the seeded walker, sequence_walk_f934_test.py, needs nothing)")
    sys.exit(0)

import seqwalk
import sequence_walk_f934_test as walker

EXAMPLES, STEPS = 8, 12                    # (f934) a few games of a few lines: well under a minute in the suite

bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x)
    if not ok:
        bad.append(n)


class HypothesisDraw:
    """seqwalk.Draw's three choices over Hypothesis draws. A chance is drawn as a number that shrinks to "no", so a shrunk start has
    the fewest lots and one character, and a shrunk line is a valid one."""

    def __init__(self, data):
        self.data = data
        self.rng = None

    def pick(self, options):
        return self.data.draw(st.sampled_from(list(options)))

    def number(self, lo: int, hi: int) -> int:
        return self.data.draw(st.integers(lo, hi))

    def chance(self, p: float) -> bool:
        # (f934) st.integers leans to small numbers (a chance of 0.25 came true 13 times in 100); Hypothesis's own Random is near even
        if self.rng is None:
            self.rng = self.data.draw(st.randoms(use_true_random=False))
        return self.rng.random() >= 1 - p


RULE_ERRORS: dict = {}


def rule_error(rule: str) -> type:
    """(f934) One exception class per rule, so Hypothesis keeps a failure of one rule apart from another's while it shrinks."""
    return RULE_ERRORS.setdefault(rule, type("Broke_" + "".join(c if c.isalnum() else "_" for c in rule), (AssertionError,), {}))


def machine(stub, out: Path, record: list):
    """The state machine class, its replay files written under `out`; `record` gathers each run's rows count and what it met."""

    class Walk(RuleBasedStateMachine):
        def __init__(self):
            super().__init__()
            self.t, self.rows, self.start = None, [], None

        @initialize(data=st.data())
        def begin(self, data):
            d = HypothesisDraw(data)
            self.start = seqwalk.start_of(d.number(0, 9), d)
            self.t = seqwalk.Table(self.start, stub)

        @rule(data=st.data())
        def line(self, data):
            row = seqwalk.next_row(self.t, HypothesisDraw(data))
            self.rows.append(row)
            try:
                seqwalk.play(self.t, row)
            except seqwalk.Failed as f:
                if walker.known(row, f) is not None:
                    record.append({"known": walker.known(row, f)})
                    return
                failed = {"at": len(self.rows), "rule": f.rule, "problems": f.problems}
                path = seqwalk.save(out / "machine_failure.json", {"seed": self.start["seed"], "lines": len(self.rows),
                                                                    "start": self.start, "rows": self.rows}, failed=failed)
                record.append({"failed": failed, "rows": len(self.rows), "file": str(path)})
                raise rule_error(f.rule)(f"{f.rule} at step {len(self.rows)}: {f.problems[:4]} (replay: {path})")

        def teardown(self):
            if self.t is not None:
                record.append({"steps": len(self.rows)})
                self.t.close()

    return Walk


def run(stub, out: Path, examples: int, steps: int, shrink=True, derandomize=True):
    """Run the machine; (the error it raised or None, the record, seconds)."""
    record: list = []
    phases = [Phase.explicit, Phase.reuse, Phase.generate] + ([Phase.shrink] if shrink else [])
    conf = settings(max_examples=examples, stateful_step_count=steps, derandomize=derandomize, deadline=None, database=None,
                    suppress_health_check=[HealthCheck.too_slow, HealthCheck.data_too_large, HealthCheck.filter_too_much,
                                           HealthCheck.large_base_example],
                    report_multiple_bugs=False, phases=phases, print_blob=False)
    t0 = time.time()
    err = None
    try:
        run_state_machine_as_test(machine(stub, out, record), settings=conf)
    except AssertionError as e:
        err = e
    return err, record, time.time() - t0


def suite_run(s, out: Path):
    err, record, took = run(s, out, EXAMPLES, STEPS)
    steps = [r["steps"] for r in record if "steps" in r]
    met = sorted({r["known"] for r in record if "known" in r})
    print(f"      {len(steps)} games, {sum(steps)} lines in {took:.0f}s (settings: max_examples {EXAMPLES}, stateful_step_count {STEPS}, "
          f"derandomize, no deadline, too_slow suppressed, no database); KNOWN met: {met}")
    check(f"the machine's games: every rule held after every line but the KNOWN", err is None, err)
    check("the machine played games of several lines", len(steps) >= 2 and sum(steps) >= 10, steps)


def planted(s, out: Path, examples: int, only=None):
    """(f934) Each fault of seqwalk.PLANTED (or the one numbered `only`) found by the machine, by the rule named for it, shrunk, and
    its replay file played by the walker to the same rule."""
    for name, rule, fault in [p for i, p in enumerate(seqwalk.PLANTED) if only is None or i == only]:
        sub = out / name.replace(" ", "_").replace("'", "")
        with patch.dict(os.environ, MERAVIA_CHECK_TURNS="1"), fault():
            err, record, took = run(s, sub, examples, 25)
            fails = [r for r in record if "failed" in r]
            last = fails[-1] if fails else None
            again = seqwalk.replay((body := seqwalk.load(Path(last["file"])))["start"], body["rows"], s, walker.known) if last else None
        check(f"planted, {name}: found by the machine by {rule!r}, shrunk, its file played by the walker to the same rule",
              err is not None and last is not None and last["failed"]["rule"] == rule and again is not None and again["rule"] == rule,
              (str(err)[:300], last and last["failed"]["rule"], again and again["rule"]))
        if last:
            print(f"      {took:.0f}s, {len(fails)} failing runs while shrinking; the shrunk example: {last['rows']} steps, "
                  f"{seqwalk.summary(body['rows'])} ({last['file']})")


def explore(s, out: Path, examples: int) -> int:
    """(f934) A sweep outside the suite: games not derandomized, each failure written as a replay file the walker plays (--replay)."""
    err, record, took = run(s, out, examples, 25, derandomize=False)
    steps = [r["steps"] for r in record if "steps" in r]
    fails = [r for r in record if "failed" in r]
    print(f"      {len(steps)} games, {sum(steps)} lines in {took:.0f}s (not derandomized, no database)")
    if err is None:
        print("no rule broke in these games")
        return 0
    last = fails[-1]
    kept = out / f"explore_{time.strftime('%Y%m%d_%H%M%S')}.json"
    shutil.copy(last["file"], kept)
    print(f"FAILED {last['failed']['rule']} at step {last['failed']['at']}: {last['failed']['problems'][:4]}\n"
          f"      the shrunk replay file: {kept} (play it: python tools/sim/sequence_walk_f934_test.py --replay {kept})")
    return 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--explore", type=int, help="N games, not derandomized, for use outside the suite")
    ap.add_argument("--planted", action="store_true")
    ap.add_argument("--examples", type=int, default=40)
    ap.add_argument("--fault", type=int, help="only the planted fault of this number (0, 1, 2)")
    ap.add_argument("--out")
    a = ap.parse_args()
    s = walker.stub()
    out = Path(a.out) if a.out else simlib.saves_path("f934_machine")
    out.mkdir(parents=True, exist_ok=True)
    if a.explore:
        return explore(s, out, a.explore)
    if a.planted:
        planted(s, out, a.examples, a.fault)
    else:
        suite_run(s, out)
    print(("FAILED: " + ", ".join(bad)) if bad else "all ok")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
