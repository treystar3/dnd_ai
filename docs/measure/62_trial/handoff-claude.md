# Handoff: trial 62, after the first live run

**For:** a fresh Claude session (main session, Fable 5.2 by the owner's routing, or Opus), and Codex when it returns.
**From:** the Claude main session that reviewed C0 to C1b and ran live R1 · **Date:** 2026-12-01
**Start here, then read:** `docs/design/62_conditions_and_triggers_trial.md` and `62a_codex_trial_brief.md` in
`C:/Users/tstil/Projects/dnd_ai` (the design and the brief), then this folder in order: `c0.md`, `c0-review.md`, `c1.md`,
`c1-review.md`, `c1b.md`, `c1b-review.md`, `gate-proposed.md`, `c1-live.md`.

## Where things stand

- **Branch:** `codex/trial-62` in `C:/Users/tstil/.codex/worktrees/meravia-trial-62/dnd_ai`. Base pinned at `092ca27` (the
  c172 to c209 snapshot; manifest `base-files.sha256`). Last commit `de92bf0`. Codex is out of usage for now.
- **Done:** C0 (accepted), controlled C1 (accepted: conditions 1/1, native 0/1 on the beam rescue), C1b (the default check
  brought matched calls level; accepted), and **live R1 run by Claude** (`c1-live.md`).
- **Live R1 result:** no rescue in either arm (0/4 each). The design question was not reached: shared front-end faults stopped
  both arms first. Treated as C1's shared-failure stop. **R2 does not start.**
- **Uncommitted in this folder** (commit them first, unchanged): `c1b-review.md`, `gate-proposed.md`, `c1-live.md`,
  `c1-live-summary.txt`, `live_host_server.py`, `live_summary.py`, and this file.
- **Budget:** commits span about 04:50 to 06:20 on 2026-12-01; most of the 40 build hours remain. Record your own hours.

## Owner decisions in force

- This trial comes before the phone fixes (2026-12-01).
- No conditions on another player's character in the trial (2026-12-01). No automatic witness memory (2026-11-23).
- No compatibility with saves from earlier versions; a whole engine rebuild is very likely (2026-12-01).
- **Not yet decided:** the gate freeze (`gate-proposed.md` holds the wording recorded before the live run; the owner has not
  answered), the plain-help feel question (working answer: a default strength check at the stop's tier), the modifier bands and
  durations (needed before R2), whether conditions show on screen (before R5).

## The next work: four fixes, then a re-run

All four are in the part **both arms share**, except fix 3. Each gets a failing test first in
`tools/sim/road_rescue_c210_test.py` (or a sibling `*_c210_test.py`), then the fix, then the full suite.

1. **The binder demands a verbatim copy.** `scenes/road_reading.py:70` requires `step.method_source == text`. Live Gemma copied
   the method faithfully but without the leading "I" and the full stop in 5 of 8 runs, all refused ("Your action could not be
   settled"). Compare normalized text (case, a leading subject pronoun, surrounding punctuation and space) or accept a clause the
   input contains; still refuse a method that is not in the input. The prompt text at `road_reading.py:25-29` asks for a verbatim
   copy; keep asking, but stop failing on trivial differences. Confidence high.
2. **The holder is "the merchant" while the need says "the traveler".** Nenn Locke's role is merchant; the scene lists "the
   merchant"; the need reads "A fallen beam pins the traveler." The audit's second reading flagged every first plan as "unrelated
   to the player's intent", forcing a second interpret call. Make the need's text and the holder's displayed name agree, at the
   road event's writer or in what the reader and audit are shown. The prepared starts must then be regenerated
   (`python tools/road_rescue_live.py --prepare-only --out <new scratch folder>`), which changes the frozen start hashes: record
   both.
3. **A retry can drop the option.** On the conditions retry the reading did not select the aid, so the open ruling ran with no
   condition offered (`condition: ""` in the decision), "succeeded" and changed nothing. While a need is present at the stop, the
   open ruling for an attempt there should be offered it, whatever the reader chose. **This helps only the conditions arm and the
   doc's author is Claude: get an independent reviewer's read before committing it.**
4. **The narration guard failed on live drafts, in both arms.** Native retry: "gratitude shows clearly in his eyes for the help
   rendered today" with the aid pending; its Look: "No trouble. It's done." Conditions retry: "the heavy timber that pinned a man
   down lies motionless" with the need present; its Look: "the traveler remains trapped". C1 says "describing the physical
   predicament as resolved needs a committed effect"; that held with supplied answers, not with Gemma's. Find why first (the
   check's input, its wording match, or a path that skips it), with the live drafts in `runs.json` as the failing cases. This is
   the hardest of the four and not about conditions at all. Also note the invented "two watchmen" on several pages.

**Also estimate, without building:** the work to make the options mechanism generic before R6 (the scene offers its real options
with IDs from any domain; the reader picks one and gives the method; binding checks faithfulness to the input). Today it is
road-specific (`RoadFields`: `road_option`, `method_source`, `road_method`), which would make every fresh case a new reader patch.

**Then the re-run:** the four frozen wordings in `r1-live-inputs.json`, plus **four new wordings written by a fresh session that
has not read doc 62 or this code**, recorded before the run. New prepared starts, both arms, natural dice, live Gemma.

## How to work

- Main session plans and reviews; an Opus `complex-builder` builds (these touch the turn and the narrator); Sonnet for read-only
  surveys; `goals-reviewer` before each commit. Keep the feature id c210 for these fixes, noting Claude as implementer.
- Python: `C:/Users/tstil/.codex/meravia-evidence/codex-integration/suite-venv/Scripts/python.exe` (has the dependencies).
  `PYTHONUTF8=1`; `MERAVIA_SAVES` and `MERAVIA_LOGS` in scratch; `MERAVIA_NO_SERVER=1` for offline tests. Full suite: about 8
  minutes, 930 tests at `de92bf0`; run it in an isolated checkout as Codex did, in the background.
- The Stop hook is off; run tests yourself. Commit small, on `codex/trial-62` only. Never merge or push.

## How to run live (it needs the owner's GPU window)

1. Check `nvidia-smi` (baseline about 4 GB used by other programs) and that no `llama-server` is running.
2. Host the game's server: `live_host_server.py` in this folder. Set `MERAVIA_RUN`, `MERAVIA_LOGS`, `MERAVIA_SAVES` to a scratch
   folder, `MERAVIA_MODELS=C:/Users/tstil/Projects/dnd_ai/models`, `MERAVIA_RUNTIME=C:/Users/tstil/Projects/dnd_ai/runtime`, unset
   `MERAVIA_NO_SERVER`, working directory the trial worktree, run in the background; wait for `started: True` in its log.
3. Run `tools/road_rescue_live.py --live --prepared <starts> --out <new folder> --card "RTX 4070 Ti Super 16GB" --attach-dir
   <scratch>/run` with the same environment (separate saves and logs folders).
4. Stop the server by creating `stop.flag` beside the host script; wait for `stopped`; confirm no `llama-server` and memory back
   at baseline. Stopping a background task does not stop the game's processes on Windows.
5. Summarize with `live_summary.py` (edit its `PATH`), and check every claim against `runs.json` before reporting.

## Stop and report when

- the four fixes and the estimate are done, or
- a fix needs something outside the trial's scope (doc 62 section 7), or
- the shared front end still fails live after the fixes. Then the right next step may be a clean restart on `play/faults`, not
  more fixes here.

The trial's code is not to be merged. It answers one question; the rebuild starts fresh from what it learns.
