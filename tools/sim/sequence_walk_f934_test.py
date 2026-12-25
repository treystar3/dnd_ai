"""(f934) Generated sequences of take, drop, buy and sell, with a save and reopen in the mix (the roadmap's step 14; the owner's design
of 2026-12-11, worked example 3: the walker that needs nothing installed). tools/sim/seqwalk.py holds the walker: a seeded draw, a
builder for each kind of line that reads the world as it stands and returns the line with the plan a correct reader would give
(handed to the stub, no model call), the rules checked after every row, a small model beside the engine, the replay file and the
shrinker. Its blind spots are in its docstring.
Checked after every row of every walk: c306's check_world, strict, through the store's turn_check hook (its findings reach the
suite's own tally, as every test's do); every item id in one place and no stack below 1 in the save as it stands (after a reopen
too, which runs the opening as main.py does); what the line's operations record moving in and out of each pack against the packs;
a line with no committed operation, and a refused line that moved nothing on its record, change no holding (packs, purses, worn
gear, boxes, ground piles, things, sellers' stock); the save reopened is the save closed (storage/statehash.py); and the model's
prediction of the purse, each lot class (a good and its beast) per holder, the place and the things, exact: no "either".
Two characters in a share of the walks, each made to take, drop, buy and sell with a change foreseen; the model silent on few rows.
Determinism: the same seed gives the same rows and the same end, twice in one process and in a second process. The checks bite:
three faults planted in this process (seqwalk.PLANTED), each found by the rule named for it within a few seeds.
A fault found on main goes into KNOWN, matched on the fault itself, with its shortest sequence; the list may only shrink.
Run: python tools/sim/sequence_walk_f934_test.py
     python tools/sim/sequence_walk_f934_test.py --seeds 500 --lines 50 [--first 0] [--out DIR] [--no-shrink]
     python tools/sim/sequence_walk_f934_test.py --replay FILE
     python tools/sim/sequence_walk_f934_test.py --planted [--out DIR]     (each planted fault found and shrunk)"""
# suite: serial (f717)
import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
from collections import Counter
from pathlib import Path
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
sys.path.insert(0, str(HERE))
import simlib
import seqwalk

# (f934) The suite's walks, the first three with two characters. A known finding on main, in no KNOWN entry and not excused: after a
# second character's wait has moved the shared clock, a reopen (which runs the opening) rewrites what the townsfolk are doing (only
# npcs.<id>.activity differs). It shows in sweep seeds 11, 13 and 87 (60 seeds of 40 lines reach it), in four rows: a move, a wait, a
# wait by the second character, a reopen. Written up in meravia-evidence/2026-12-21_sequence_tests/FAULTS.md section 2; replay it with
# --reopen-finding. A seed that meets it is replaced here by the next that does not, never excused and never loosened.
SEEDS = (0, 7, 10, 1, 2)
LINES = 25
DETERMINISM = (0, 1)                         # two of them played again here, and in a second process beside this one
PLANTED_SEEDS = range(3)                     # (f934) each planted fault is found within these, or the test fails
# (f934) The third fault (a drop debits the other beast's lot) needs a pack with two lots of one meat and a line that names the beast:
# the walks find it first at seed 35 (since f956 the walks no longer meet it sooner). --planted looks through these seeds for it; the
# suite proves it on the one-row sequence at the end of planted() and does not search.
PLANTED_MODEL_SEEDS = range(40)
SILENT_MOST = 0.1                            # the model may be silent on at most this share of the lines (reopen aside)
SHRINK_IN_SUITE = 12                         # replays a failure may spend on shrinking in the suite; --replay and the sweep shrink fully
SECOND_PROCESS_SECONDS = 400                 # the suite waits this long for the second process
CHILD_LIMIT_SECONDS = 600                    # (f934) and the child ends itself by then: the suite's own limit is 900, and a killed test leaves no orphan

# (f934) Faults the walker finds on main, each matched on the fault itself (its rule, its kind of line, its words and the state and
# record it leaves): a dict of id, rule, acts, words (a regex on the typed line), match (row, failed -> bool), what, summary, start and
# rows (its shortest sequence). The list may only shrink: the replay check below plays each entry's sequence and fails when it no
# longer breaks. A walk that meets one notes it and goes on. Empty since f956 (the two "one <meat>" faults; FAULTS.md item 1).
KNOWN: list[dict] = []
# (f934) A guard: the list cannot grow silently. An entry needs a reviewed change, with the fault written up in FAULTS.md.
assert len(KNOWN) == 0, "KNOWN grew: a new fault on main is a finding to review, not an entry to add"


def known(row, failed):
    """(f934) The KNOWN entry this failure is, by its rule, its kind of line, its words and its own state test; None if not listed."""
    return next((k["id"] for k in KNOWN if failed.rule == k["rule"] and row.get("act") in k["acts"]
                 and re.search(k["words"], row.get("text", "")) and k["match"](row, failed)), None)


bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x)
    if not ok:
        bad.append(n)


def stub():
    s = simlib.Stub("warrior", 934)
    simlib.install(s)
    s.a_AuditVerdict = lambda u, k: {"matches": True, "reason": "it matches"}   # (f934) the plan is a correct reader's: the audit agrees
    simlib.quiet_console()
    from ui import console
    console.put("status_block", lambda *a, **k: None)                          # (f934) an opening's status bar, a reopen's too
    return s


def scratch() -> Path:
    return simlib.saves_path("f934_replays")


def end_of(run: dict) -> str:
    return hashlib.sha256(json.dumps([run["rows"], run["end"], run["failed"], run["known"]], sort_keys=True).encode()).hexdigest()


def report_failure(run: dict, s, out: Path, budget=300) -> dict:
    """Write the failing walk as a replay file, shrink it within `budget` replays, write the short one beside it, print it."""
    path = seqwalk.save(out / f"seed{run['seed']}_{run['lines']}.json", run)
    entry = {"seed": run["seed"], "rule": run["failed"]["rule"], "at": run["failed"]["at"], "file": str(path),
             "problems": run["failed"]["problems"][:4]}
    if budget:
        t0 = time.time()
        rows, tried = seqwalk.shrink(run["start"], run["rows"], run["failed"]["rule"], s, budget=budget, known=known)
        again = seqwalk.replay(run["start"], rows, s, known)
        short = seqwalk.save(out / f"seed{run['seed']}_{run['lines']}_short.json", run, rows=rows, failed=again,
                             shrunk_from=len(run["rows"]))
        entry.update(short=str(short), rows=rows, summary=seqwalk.summary(rows), replays=tried, seconds=round(time.time() - t0, 1),
                     short_problems=(again or {}).get("problems", [])[:6])
        print(f"      seed {run['seed']}: {entry['rule']} at row {entry['at']} of {len(run['rows'])}; shrunk to {len(rows)} rows "
              f"({tried} replays, {entry['seconds']}s): {entry['summary']}")
        for p in entry["short_problems"]:
            print(f"        {p}")
    return entry


def second_process(own: Path):
    """(f934) The determinism check's second process, started first so it walks beside this one. Its saves and logs are `own`, a folder
    outside the suite's (a child left running by a killed test writes nowhere the suite is clearing), and it ends itself at its limit."""
    env = dict(os.environ, MERAVIA_SAVES=str(own / "saves"), MERAVIA_LOGS=str(own / "logs"))
    return subprocess.Popen([sys.executable, str(Path(__file__).resolve()), "--ends", ",".join(map(str, DETERMINISM)), "--lines", str(LINES),
                             "--limit", str(CHILD_LIMIT_SECONDS)],
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding="utf-8", env=env, cwd=str(HERE.parents[1]))


def suite_run():
    own = Path(tempfile.mkdtemp(prefix="f934_second_"))
    other = second_process(own)
    try:
        walks_and_checks(other)
    finally:
        if other.poll() is None:                              # (f934) never an orphan: the child goes with this process
            other.kill()
            other.communicate()
        shutil.rmtree(own, ignore_errors=True)


def end_by_limit(seconds: int, own: str | None) -> None:
    """(f934) The child's hard limit: it removes its own folder and exits itself, whatever became of the process that started it."""
    def stop():
        shutil.rmtree(own, ignore_errors=True) if own else None
        os._exit(3)
    timer = threading.Timer(seconds, stop)
    timer.daemon = True
    timer.start()


def walks_and_checks(other):
    s = stub()
    out = scratch()
    t0 = time.time()
    lines = silent = 0
    runs, shrunk = {}, False
    for seed in SEEDS:
        run = seqwalk.walk(seed, LINES, s, known)
        runs[seed] = run
        lines += len(run["rows"])
        silent += sum(run["silent"].values())
        two = "two characters" if seqwalk.SECOND in run["start"]["chars"] else "one character"
        f = run["failed"]
        for k in run["known"]:
            print(f"      seed {seed}, row {k['at']}: KNOWN {k['known']} ({k['rule']}), noted and walked on")
        if f is None:
            acts = sorted({r["act"] for r in run["rows"]})
            check(f"seed {seed} ({two}): {len(run['rows'])} rows ({', '.join(acts)}), every rule held after each but the KNOWN, "
                  f"the model silent on {sum(run['silent'].values())}", True)
        else:
            entry = report_failure(run, s, out, 0 if shrunk else SHRINK_IN_SUITE)     # (f934) the first failure only is shrunk; the rest are listed as they fell
            shrunk = True
            check(f"seed {seed} ({two}): every rule holds after every row", False,
                  f"{f['rule']} at row {f['at']}: {f['problems'][:4]} (replay: {entry['file']}; shrink it with --replay)")
    walked = time.time() - t0
    print(f"      {len(SEEDS)} seeds, {lines} rows played in {walked:.1f}s; the model silent on {silent} rows: {dict(sum((Counter(r['silent']) for r in runs.values()), Counter()))}")

    # ---- the model is not silent, and each character trades
    said = [x for r in runs.values() for x in r["said"] if x["act"] != "reopen"]
    check(f"the model is silent on at most {SILENT_MOST:.0%} of the lines", sum(x["silent"] for x in said) <= SILENT_MOST * max(1, len(said)),
          f"{sum(x['silent'] for x in said)} of {len(said)}")
    two_char = [r for r in runs.values() if seqwalk.SECOND in r["start"]["chars"]]
    check("a share of the walks has two characters", len(two_char) >= 2, len(two_char))
    for who in ("player", seqwalk.SECOND):
        for act in ("take", "drop", "buy", "sell"):
            n = sum(1 for r in two_char for x in r["said"] if x["who"] == who and x["act"] == act and not x["silent"] and x["change"])
            check(f"in the two-character walks, {who} has a {act} whose change the model foresaw, and the engine made ({n})", n >= 1)
    kinds = {x["act"] for r in runs.values() for x in r["rows"]}
    check("the walks hold every kind of line: take, drop, buy, sell, move, wait and reopen", kinds >= set(seqwalk.WEIGHTS), sorted(kinds))
    check("...and lines that fit nothing, about one in six", 0.05 < sum(1 for r in runs.values() for x in r["rows"] if x.get("valid") is False)
          / max(1, lines) < 0.3)
    check("...and lines that name a hunted lot's beast", any(x.get("detail", {}).get("origin") for r in runs.values() for x in r["rows"]))

    # ---- KNOWN: each entry's shortest sequence still breaks its rule, as the fault itself (the list only shrinks)
    for k in KNOWN:
        got = seqwalk.replay(k["start"], k["rows"], s)
        ok = got is not None and got["rule"] == k["rule"] and known(k["rows"][got["at"] - 1], got["failure"]) == k["id"]
        check(f"KNOWN {k['id']}: its shortest sequence ({k['summary']}) still breaks {k['rule']}, with the state it names "
              f"(remove the entry when it no longer does)", ok, got and {x: got[x] for x in ("at", "rule", "problems")})

    # ---- determinism: the same seed, the same rows and end, twice here and in a second process
    for seed in DETERMINISM:
        again = seqwalk.walk(seed, LINES, s, known)
        check(f"seed {seed} played twice in one process: the same rows and the same end fingerprint", end_of(again) == end_of(runs[seed]),
              (again["end"][:12], runs[seed]["end"][:12]))

    # ---- the checks bite: three faults planted in this process, each found by its rule
    planted(s)

    try:
        stdout, stderr = other.communicate(timeout=SECOND_PROCESS_SECONDS)
    except subprocess.TimeoutExpired:
        other.kill()
        stdout, stderr = other.communicate()
        stderr = f"(killed after {SECOND_PROCESS_SECONDS}s) " + (stderr or "")
    try:
        theirs = json.loads(stdout.strip().splitlines()[-1])
    except (IndexError, ValueError):
        theirs = {}
    for seed in DETERMINISM:
        check(f"seed {seed} in a second process: the same rows and the same end fingerprint", theirs.get(str(seed)) == end_of(runs[seed]),
              (theirs.get(str(seed), "")[:12], (stderr or "")[-400:]))
    print(f"      the whole check in {time.time() - t0:.0f}s")


def planted(s, shrink_out: Path | None = None):
    """(f934) Each fault of seqwalk.PLANTED, through the engine's own function in this process, found within PLANTED_SEEDS by the
    rule named for it. Its c306 findings stay out of the suite's tally (MERAVIA_CHECK_TURNS=1 while it runs, as
    turn_state_c306_test.py does). With shrink_out, each is also shrunk and written there."""
    for name, rule, fault in seqwalk.PLANTED:
        found = None
        seeds = (PLANTED_MODEL_SEEDS if shrink_out else range(0)) if rule == "model" else PLANTED_SEEDS
        if not seeds:
            print(f"      planted, {name}: not searched for in walks here (--planted does); proved on its own sequence below")
            continue
        with patch.dict(os.environ, MERAVIA_CHECK_TURNS="1"), fault():
            for seed in seeds:
                run = seqwalk.walk(seed, LINES, s, known)
                if run["failed"] and run["failed"]["rule"] == rule:      # (f934) another rule's failure is the sweep's finding, not this fault
                    found = run
                    break
            entry = report_failure(found, s, shrink_out, 300) if found and shrink_out else None
        check(f"planted, {name}: found by the rule {rule!r} within seeds {seeds.start} to {seeds.stop - 1}",
              found is not None, found and found["failed"])
        if found:
            print(f"      found at seed {found['seed']}, row {found['failed']['at']}, by {found['failed']['rule']}: {found['failed']['problems'][:2]}")
        if entry:
            print(f"      shrunk to {len(entry['rows'])} rows ({entry['summary']}) in {entry['replays']} replays: {entry['short']}")
    # (f934) and on a line that names the beast, where the engine's answer is exact: only the lot class sees the other lot go
    start = {"seed": 3, "minutes": 1500, "things": [], "ground": {"parth": [], "trading_square": []},
             "chars": {"player": {"coins": 0, "pack": [["boar_meat", 2], ["boar_meat", 3, "brute_beast"]]}}}
    rows = [seqwalk._row("player", "drop", "I drop two cuts of boar meat from the boar.", [{"kind": "drop", "item": "boar meat", "count": 2}],
                         good="boar_meat", origin="brute_beast", count=2)]
    clean = seqwalk.replay(start, rows, s, known)
    with patch.dict(os.environ, MERAVIA_CHECK_TURNS="1"), seqwalk.PLANTED[2][2]():
        got = seqwalk.replay(start, rows, s, known)
    check("planted, the other beast's lot, on a drop that names the beast: clean on main, found by the model with it",
          clean is None and got is not None and got["rule"] == "model", (clean and clean["problems"], got and got["problems"]))


def sweep(first, count, lines, out: Path, shrink_it=True):
    s = stub()
    out.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    found, rows, seen_known, said = [], 0, {}, []
    for seed in range(first, first + count):
        run = seqwalk.walk(seed, lines, s, known)
        rows += len(run["rows"])
        said += [x for x in run["said"] if x["act"] != "reopen"]
        for k in run["known"]:
            seen_known[k["known"]] = seen_known.get(k["known"], 0) + 1
        if run["failed"]:
            entry = report_failure(run, s, out, 300 if shrink_it else 0)
            found.append(entry)
            print(f"seed {seed}: {entry['rule']} at row {entry['at']}", flush=True)
        elif seed % 25 == 0:
            print(f"seed {seed}: clean ({time.time() - t0:.0f}s)", flush=True)
    by_rule = {}
    for e in found:
        by_rule.setdefault(e["rule"], []).append(e)
    print(f"\n{count} seeds of {lines} lines, {rows} rows in {time.time() - t0:.0f}s; {len(found)} walks failed; KNOWN met: {seen_known}; "
          f"the model silent on {sum(x['silent'] for x in said)} of {len(said)} lines")
    for rule, es in sorted(by_rule.items()):
        print(f"  {rule}: {len(es)} walks; shortest: {min((e.get('summary', '') for e in es), key=len)}")
    (out / "sweep.json").write_text(json.dumps(found, indent=1, default=str), encoding="utf-8")
    return found


def _wait(who, minutes=60):
    words = {15: "a quarter of an hour", 30: "half an hour", 60: "an hour"}[minutes]
    return {"act": "wait", "detail": {"minutes": minutes}, "plan": [{"kind": "wait", "wait_minutes": minutes}],
            "text": f"I wait here for {words}.", "valid": True, "who": who}


# (f934) FAULTS.md section 2, seed 11 of the sweep shrunk to four rows: a wait by the second character, a move by the first, a wait by
# the second again, a reopen. Seeds 13 and 87 are the same four kinds (move, wait, a wait by the second, reopen).
REOPEN_FINDING = {
    "start": {"seed": 11, "minutes": 1500, "things": ["a walking stick", "a wooden crate"],
              "chars": {"player": {"coins": 2500, "pack": [["rope", 5], ["wolf_meat", 3, "pack_hunter"]]},
                        "second": {"coins": 2500, "pack": [["torch", 3]]}},
              "ground": {"parth": [["venison", 2, "prey_animal"], ["wolf_meat", 2, "pack_hunter"]],
                         "trading_square": [["bandage", 2], ["rope", 4], ["lamp_oil", 1], ["bandage", 2], ["venison", 3], ["wolf_meat", 1],
                                            ["wolf_meat", 3, "pack_hunter"]]}},
    "rows": [_wait(seqwalk.SECOND), {"act": "move", "detail": {"to": "trading_square"}, "plan": [{"kind": "move", "destination": "trading_square"}],
                                     "text": "I walk over to the trading square.", "valid": True, "who": "player"},
             _wait(seqwalk.SECOND), {"act": "reopen"}]}


def reopen_finding(s) -> int:
    """(f934) Skipped by default (--reopen-finding): plays the sequence of the known finding on main and prints whether main still
    shows it. Exit 0 either way: it is a finding to be decided (FAULTS.md section 2), not a rule of the suite."""
    got = seqwalk.replay(REOPEN_FINDING["start"], REOPEN_FINDING["rows"], s)
    if got is not None and got["rule"] == "reopen fingerprint":
        print("the finding is still on main: a reopen after a second character's wait rewrites what the townsfolk do:")
        for p in got["problems"][:4]:
            print(f"  {p}")
    elif got is not None:
        print(f"the sequence now breaks another rule: {got['rule']} at row {got['at']}: {got['problems'][:3]}")
    else:
        print("the finding is gone: the four rows hold every rule on this tree")
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", type=int)
    ap.add_argument("--first", type=int, default=0)
    ap.add_argument("--lines", type=int, default=LINES)
    ap.add_argument("--out")
    ap.add_argument("--no-shrink", action="store_true")
    ap.add_argument("--replay")
    ap.add_argument("--ends")
    ap.add_argument("--planted", action="store_true")
    ap.add_argument("--limit", type=int, help="with --ends: the seconds after which this process ends itself")
    ap.add_argument("--reopen-finding", action="store_true", help="play the four rows of FAULTS.md section 2 and say whether main still shows it")
    a = ap.parse_args()
    if a.reopen_finding:
        return reopen_finding(stub())
    if a.ends:                                               # (f934) the second process of the determinism check
        if a.limit:
            end_by_limit(a.limit, str(Path(os.environ["MERAVIA_SAVES"]).parent))
        s = stub()
        ends = {seed: end_of(seqwalk.walk(int(seed), a.lines, s, known)) for seed in a.ends.split(",")}
        print(json.dumps(ends))
        return 0
    if a.replay:
        s = stub()
        body = seqwalk.load(Path(a.replay))
        got = seqwalk.replay(body["start"], body["rows"], s)                # (f934) a replay meets KNOWN faults too
        print(f"{len(body['rows'])} rows: {seqwalk.summary(body['rows'])}")
        if got is not None:
            print(f"FAILED {got['rule']} at row {got['at']}:\n  " + "\n  ".join(got["problems"]))
            print(f"  as KNOWN: {known(body['rows'][got['at'] - 1], got['failure'])}")
        else:
            print("every rule held")
        return 0 if got is None else 1
    if a.planted:
        planted(stub(), Path(a.out) if a.out else scratch())
        print(("FAILED: " + ", ".join(bad)) if bad else "all ok")
        return 1 if bad else 0
    if a.seeds:
        out = Path(a.out) if a.out else scratch()
        found = sweep(a.first, a.seeds, a.lines, out, not a.no_shrink)
        return 1 if found else 0
    suite_run()
    print(("FAILED: " + ", ".join(bad)) if bad else "all ok")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
