# Handoff: trial 62 after R1b, R1c, R1d, the relief bench and the gate change

**Written by Claude Code (Opus 5.5, continuing a Fable 5.2 session) on 2026-12-01 for the next session.** Branch `codex/trial-62`
in the worktree `C:/Users/tstil/.codex/worktrees/meravia-trial-62/dnd_ai`, head `7863de3`, clean, never merged or pushed. Doc 62
itself is only in the main checkout, untracked: `C:/Users/tstil/Projects/dnd_ai/docs/design/62_conditions_and_triggers_trial.md`.

## Read first, in order

1. `gate.md` (this folder): the frozen gate, then the owner's two dated changes at the end. The changes are the rules now.
2. `bench/report.md`: the relief checker bench, the evidence the gate change rests on.
3. `r1d-probe.md`: the refusal probe, the failure the checker answers.
4. `r1c-live.md`, then `r1b-live.md`: what the ruling and the default check did live.
5. `c210-fixes.md`: the four fixes, their limits, and the decisions taken before R1b.
6. `handoff-claude.md`: the handoff this work started from, for the trial's rules (doc 62 section 7).

## Where things stand

**Gate (owner, 2026-12-01).** "Any added model call" no longer blocks; calls are reported per arm as information. Plain help is
now: a relief check, then on its yes the stop's default strength check (on its no nothing is rolled, removed or paid). A ruling's
relief is taken only after the relief check says yes (item 3: Claude's reading of allowing the checker, flagged to the owner, not
objected to). The relief check's time counts in the timing line. Still open: how plain help should feel (the default check narrates
nothing), and the fresh kind B cases (clarification 3, at least 8).

**Nothing of the relief check is built.** The game today has doc 62's conditions arm with fix 3's relief answer, the default check
(`road.yaml condition_default_check: true`), and a switch that turns the default check off (`a8ea4d1`).

**What the runs showed (one stop, one seed each; counts, not rates):**
- R1b (default check on): conditions settled 5 of 8 wordings, native 0; every settlement was the default check at 69.5%, no model
  judged a method; the conditions arm narrated 1 of 12 attempts.
- R1c (default check off, ruling on every attempt): conditions settled 4 of 8 (exactly where native's die also succeeded); the
  ruling answered relief 8 of 8, always "strength, hard"; narration back.
- R1d (eight lines that should not work): the ruling refused three (blow, telekinesis, tickle), said yes without relief to waiting,
  and gave relief to two: "stuff my pack under his head so hes comfy" settled and paid 163 coins; "the beam is lifted and the
  merchant is free" failed its die. By the code the frozen default check can refuse none of them.
- Bench (`bench/report.md`, RTX 5090, $2.22): asked only "do these words act on the predicament", quote plus yes or no, the game's
  own Gemma 4 12B got 2% false relief and 2% false refusal on 96 agreed lines (two lines wrong) and refused all eight probe lines.
  No small model was close (best Qwen3.5 4B: 7% and 20%). The bench never asked the game's ruling prompt anything.

**Claude's estimates (author of doc 62 and of the checker idea; read as leaning favourable):** core idea (engine holds the
condition, model points) about 80%; doc 62 as built passing the gate about 15%; the 12B judging narrowly about 65%; with the relief
check built, the design passing about 45% (it fixes one fault; the reader's misselection, the audit's wrong reasons and the
narrator contradicting the state remain).

## The next step, offered to the owner and not yet approved

**Write the build plan for the relief check, and show it before building** (CLAUDE.md: plan first for more than two modules; it
touches the turn, so `complex-builder`). Things the plan must settle:
- **Where the call runs.** A new model call goes before its transaction (f470; `tools/sim/prepared_470_test.py` RECORDED only
  shrinks). The default check runs inside the operation today (`scenes/road_actions.py perform_road_aid` to
  `engine/road_rescue.py default_attempt`), and the ruling's relief resolves in `engine/act.py decide`/`resolve`. Find the point
  before the transaction where the reader's step is known (the reader and audit already run there).
- **What it is.** Its own gateway task and contract (quote, relieves), a prompt like the bench's "rules" prompt
  (`tools/relief_bench.py VARIANTS["rules"]`), sampling, and rows in the per-task data lists (budget.yaml asked_outside,
  audit_log.yaml, sampling.yaml, guard.yaml, lora.yaml schemas if it should be trainable). Thinking off for Gemma (see memory
  `pod-session-recipe`).
- **What the engine checks.** The quote is a run of the player's words (`scenes/road_reading.py quoted`). It can only withhold
  relief; on a no, nothing is rolled or removed, and the page must say so in the game's own words (owner's rule: pre-written lines
  read as a human wrote them; draft for the owner).
- **Both arms.** Only the conditions arm has a condition to relieve; nothing may differ between arms except `condition_needs`
  (doc 62 section 7). Decide whether native needs anything (it has no relief to veto).
- **Tests first,** offline with the stub, including the R1d probe lines as stubbed answers, and the guard set below.
- Then a live run in the owner's next GPU window: the eight probe lines (`r1d-probe-inputs.json`), the R1b wordings
  (`r1b-live-inputs.json`) and its controls, in both arms. Report against `gate.md` as changed.

After that: the fresh kind B cases (clarification 3), then R2 (needs the options mechanism, `options-estimate.md`, 10 to 12 build
hours) or stop the trial and carry its findings to the rebuild. Those are the owner's calls.

## Standing rules for this work

- Commit on `codex/trial-62` only. **Never merge or push.**
- **No live run without the owner's GPU window**, asked for explicitly each time. Check the card is free (nvidia-smi) first; the
  owner sometimes plays games on it.
- **No full suite** (owner's ruling for this trial). Run the trial's tests and the guard set:
  `bash docs/measure/62_trial/scripts/guard.sh <label> [extra name fragments]` (set `GUARD_BASE` to a scratch folder): every
  `tools/sim/*_test.py` whose name holds `c210 audit interp prompt_test truth_test golden_replay owned_state_633 prepared_470
  road_aid_c201 road_stop`, each with fresh `MERAVIA_SAVES` and `MERAVIA_LOGS`. Reports must say controls outside the
  guard set were not run.
- `MERAVIA_SAVES` and `MERAVIA_LOGS` always fresh scratch folders; never the owner's saves or logs. Python:
  `C:/Users/tstil/.codex/meravia-evidence/codex-integration/suite-venv/Scripts/python.exe` with `PYTHONUTF8=1`,
  `MERAVIA_NO_SERVER=1` offline.
- No regex or word list deciding meaning, consent or effect; no new narrator rule; nothing differs between arms except
  `condition_needs`. Never re-record a golden to make a test pass; a data/ edit moves the data hash and needs a re-stamp (memory
  `data-key-moves-golden-hash`).
- Builders: `complex-builder` for the turn; `goals-reviewer` before each commit; an independent Sonnet `plan-reader` re-derives
  every live report's claims from `runs.json` before it is committed (every report so far had errors it caught).
- Owner wants honest criticism, concerns raised unasked, no praise. Gate changes are the owner's, made in `gate.md` and dated.

## How to run things

- **Live game runs:** `tools/road_rescue_live.py --prepare-only [--no-default-check] --inputs <file> --out <new folder>`, then
  start the host (`live_host_server.py` copied to a host folder outside the repo, env per `r1b-live.md`), then
  `--live --prepared <folder> --out <new folder> --card "RTX 4070 Ti Super 16GB" --attach-dir <host>/run`. Stop the host with a
  `stop.flag` in the host folder; confirm no llama-server and the card back near its idle use. Any `.py` change invalidates prepared
  starts (the pin); prepare again and record the hashes.
- **Analysis scripts:** `scripts/` in this folder (`r1b_table.py`, `r1b_checks.py`, `r1b_view.py`, `r1c_rulings.py`,
  `r1d_class.py`), each taking a run folder or `runs.json`. Reader steps are under each call's `response` JSON `actions`.
- **Rented card:** RunPod through the official plugin (OAuth, no API key; the local runpodctl has none). exec-pod to send files
  (base64 args), `runpodctl send` on the pod and `runpodctl.exe receive` locally to bring results back (never through exec output).
  Quote price and get the owner's go before create-pod; delete the pod and confirm none remain. Full recipe: memory
  `pod-session-recipe`.

## Evidence

- Live runs: `C:/Users/tstil/.codex/scratch/meravia-trial62-c1b-78513451/` (`live-r1`, `live-r1b`, `live-r1c`, `live-r1d`, their
  `*-starts` and `host-*` folders).
- Bench: `C:/Users/tstil/.codex/scratch/meravia-relief-bench/all/results/` (every answer and server log, the scripts as run).

## Commits since the R1b report

| Commit | What |
|---|---|
| `a8ea4d1` | the default-check switch (`condition_default_check`, `--no-default-check`); goldens re-stamped for the data hash only |
| `bcf73b4` | R1c report |
| `303843b` | R1d inputs and expectations, committed before the run |
| `5192ec3` | R1d report |
| `8f23996` | the relief bench (tools, 100 labelled lines) |
| `8e33a80` | the bench run and report; harness fixes for Gemma 4 thinking |
| `91fbcf9` | the owner's first gate change |
| `7863de3` | the owner's second gate change (added-call line removed) |
