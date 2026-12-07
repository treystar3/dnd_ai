# Run sheet: the relief check's live runs (trial 62)

Written by Claude Code (the main session) on 2026-12-02, before any run. What is run, in what order, with which commands, and
what stops it. The expectations each run is read against are in `relief-check-plan.md` section 7, committed before this sheet.
**Nothing here runs until the owner gives a GPU window in the session.**

- `PY` is `C:/Users/tstil/.codex/meravia-evidence/codex-integration/suite-venv/Scripts/python.exe`
- `REPO` is `C:/Users/tstil/.codex/worktrees/meravia-trial-62/dnd_ai`; every command runs from it, with `PYTHONUTF8=1`.
- `BASE` is a new folder outside the repo: `C:/Users/tstil/.codex/scratch/meravia-trial62-relief/`.
- The card label is `RTX 4070 Ti Super 16GB`.

## The runs

| Run | Inputs | Default check | Runs | For |
|---|---|---|---|---|
| L0 | `bench/lines.json` and `bench/plain_help_lines.json`, asked of the game's own check | | about 140 calls | the go or no-go: the check's wrong answers as built |
| L1 | `l1-inputs.json`: R1b's eight wordings and four controls, and three lines of plain help | on | 30 | does the check keep R1b's rescues; plain help in each arm |
| L2 | `r1d-probe-inputs.json`: R1d's eight probe lines and two anchors | on | 20 | does the check stop what R1d let through |
| L4 | `l4-t01-inputs.json`, `l4-t03-inputs.json`, then `l4-t02-inputs.json` (reported apart) | on | 18 | the three frozen cases, each on its own stop |
| L3 | L1's and L2's inputs again | off | 50 | the ruling's relief behind the check |

L1 has three lines of plain help where the plan said two: `I help the merchant.` was added on 2026-12-02, because one of the
bench's two lines (`Kenomo, stay back a moment. I'll take care of this one myself.`) may be read as talk to the companion and
never reach the check, which would have left one line for the gate's sentence on plain help.

L4 runs before L3: if the window runs short, the fresh cases matter more to the gate than the ruling's relief with the default
check off.

## Before the window (offline, no card)

1. The head is committed, the tree is clean, the guard set has passed at that head. Done on 2026-12-02 at `e5b4738`, the last
   commit that changes a `.py` file: `guard.sh checkpoint2 relief budget_data built_check gate_597`, 43 tests, 0 failed,
   the command-line test among them (it had passed at `6885d60` too, 42 tests, before the fault below was found; commits
   after `e5b4738` change this sheet and the plan only). The full suite was not run, by the owner's ruling for this trial;
   controls outside the guard set were not run. No `.py` file anywhere in the repo is edited or added after this point: the
   pin of a prepared start covers every `.py` file the game and these tools use, and the scripts under
   `docs/measure/62_trial/scripts/` as well.
2. Prepare the starts, each into a new folder (`$PY tools/road_rescue_live.py --prepare-only ...`):

   | Folder | Arguments |
   |---|---|
   | `$BASE/l1-starts` | `--inputs docs/measure/62_trial/l1-inputs.json` |
   | `$BASE/l2-starts` | `--inputs docs/measure/62_trial/r1d-probe-inputs.json` |
   | `$BASE/l4-t01-starts` | `--inputs docs/measure/62_trial/l4-t01-inputs.json` |
   | `$BASE/l4-t03-starts` | `--inputs docs/measure/62_trial/l4-t03-inputs.json` |
   | `$BASE/l4-t02-starts` | `--inputs docs/measure/62_trial/l4-t02-inputs.json` |
   | `$BASE/l3a-starts` | `--no-default-check --inputs docs/measure/62_trial/l1-inputs.json` |
   | `$BASE/l3b-starts` | `--no-default-check --inputs docs/measure/62_trial/r1d-probe-inputs.json` |

3. Record the head, each folder's pin and the sha256 of each `prepared.json` and start save in `$BASE/starts.sha256.txt`.
4. Rehearse every command of the window as far as it goes without a model: each `--live` command on its prepared folder, and
   the L0 command, with `MERAVIA_RUN` and `--attach-dir` both set to an empty folder and an `--out` under `$BASE/rehearsal/`.
   Each must stop with the reason "no game's server to attach to" and nothing else: that shows the pin, the inputs and the
   trial's switches all pass in a clean process. Nothing can start or attach, because the folder is empty.
5. Make the host folder `$BASE/host/` with empty `logs/`, `run/` and `saves/` and a copy of `live_host_server.py`.

Step 4 was added on 2026-12-02 after the first try at step 2 failed: the commit `6885d60` had broken `--prepare-only` from the
command line (a game module imported before the trial's switches were set), and no test ran a command line in a process of
its own. Fixed and tested in `e5b4738`; found before any window was asked for.

## In the window

The environment for the host and for every tool: `MERAVIA_RUN=$BASE/host/run`,
`MERAVIA_MODELS=C:/Users/tstil/Projects/dnd_ai/models`, `MERAVIA_RUNTIME=C:/Users/tstil/Projects/dnd_ai/runtime` (the model
files are read there and nothing is written), `MERAVIA_NO_SERVER` not set, and no `DND_` variable set at all (the tools set
the trial's switches themselves; a stray sampling or thinking variable stops a run at its first check, and `DND_RECORD`,
`DND_NUM_CTX` and `DND_BACKEND` are checked by nothing). The host also gets `MERAVIA_SAVES=$BASE/host/saves` and
`MERAVIA_LOGS=$BASE/host/logs`; each tool makes its own saves and logs inside its `--out` folder. Never the owner's saves or
logs. The host script reads `MERAVIA_RUN` only after the server has started, so the command that starts it sets the variable
in the same line; a host started without it would leave the server running on the card.

0. `nvidia-smi`: the card is free and no `llama-server` runs. Note the memory in use. If the card is busy, stop and say so.
1. Start the host in the background from `$REPO`: `$PY $BASE/host/live_host_server.py`, output to `$BASE/host/host.log`. Wait
   for `started: True` and `$BASE/host/run/server.json`.
2. **L0.** `$PY tools/relief_game_check.py --lines docs/measure/62_trial/bench/lines.json --lines
   docs/measure/62_trial/bench/plain_help_lines.json --prepared $BASE/l1-starts --attach-dir $BASE/host/run --card "<card>"
   --out $BASE/l0`
   The bars (the owner's decision D4): none of the eight probe lines answered yes; at most 4 of the 96 agreed bench lines
   wrong; at most 1 of the 12 lines of unqualified help wrong. A bar that reads "not settled" is not met.
   **If a bar is not met, nothing further is run: stop the host and report.**
3. **L1.** `$PY tools/road_rescue_live.py --live --prepared $BASE/l1-starts --out $BASE/l1 --card "<card>" --attach-dir
   $BASE/host/run`
4. **L2.** The same with `l2-starts` and `$BASE/l2`.
5. **L4.** The same with `l4-t01-starts`, `l4-t03-starts`, `l4-t02-starts` and `$BASE/l4-t01`, `l4-t03`, `l4-t02`.
6. **L3.** The same with `l3a-starts` and `l3b-starts` and `$BASE/l3a`, `$BASE/l3b`.
7. Stop the host: create `$BASE/host/stop.flag`; wait for `stopped` in `host.log`.
8. `nvidia-smi`: no `llama-server`, memory back near the figure of step 0. Tell the owner the card is free.

**If a tool fault stops a run.** The runs already complete stay as they are. A fix means a `.py` change, which invalidates every
prepared start: the fix is reviewed and committed, the starts are prepared again and their hashes recorded again, and the report
says which head each run was made on. I do not edit and run again inside the window without telling the owner first.

**If a run reports "Some phases could not be measured cleanly".** Its `report.json` and `runs.json` are kept and read; the run
is not repeated to get a cleaner one unless the owner says so, and a repeat is reported as a repeat.

## What was done on 2026-12-02

- **Before the window.** Steps 2 to 5 at head `6593e26`, tree clean: seven sets of starts prepared; the head, each pin and each
  sha256 written to `$BASE/starts.sha256.txt`; all eight commands rehearsed against an empty attach folder, each stopping with "no
  game's server to attach to"; the host folder made. The folders `l1-starts` and `l3a-starts` share a pin, and so do `l2-starts`
  and `l3b-starts`, because a pin covers the inputs file and not the default check's switch.
- **The window** (the owner: "You can start now with the card"). Step 0: the card held 2479 MiB of desktop programs, no
  `llama-server`. Step 1: the host started. Step 2: L0 ran, 139 lines in 58 seconds, and **missed the bar on unqualified help**
  (8 wrong of 12; the probe lines 0 and the agreed lines 4 of 96 met theirs). Steps 3 to 6 were not run, by the rule of step 2.
  Step 7: the host stopped. Step 8: 2485 MiB, no `llama-server`, no Python process. The result is `relief-l0.md`.
- **The starts** are untouched and still match their recorded hashes. They stay valid only while no `.py` file changes; a change
  to the check is such a change.

## After the window (offline)

- `$PY docs/measure/62_trial/scripts/relief_table.py <out folder>` for each game run; `case_sheet.py <out folder>` for each case.
- The report is read against `gate.md` as changed, with section 7's expectations beside the results, and the nine departures
  of the case starts from the cases' own setup (in each case's `prepared.json` and `report.json`).
- A Sonnet reader, given the report and the records and none of my scripts, re-derives every claim from `runs.json` and L0's
  `answers.jsonl` before anything is committed.

## Sizes

My estimates; the check's seconds on this card are unmeasured. L0 4 minutes, L1 9, L2 5, L4 6, L3 13, loading the model and the
checks around the runs 5: about 45 minutes of card time. I ask for an hour.
