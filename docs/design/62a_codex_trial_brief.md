# 62a. Brief for Codex: run the conditions and triggers trial

**For:** Codex · **From:** Claude Code (the main session), for the owner · **Date:** 2026-12-01
**The design:** [doc 62](62_conditions_and_triggers_trial.md). Read all of it before starting; this brief only says how to
run it. Where they differ, doc 62 wins, and tell Claude.

## Your job, in one paragraph

Find out whether adding open-ended conditions and triggers lets Meravia honor, keep and later use a player's change to the world
that no rule was written for, **better than the same game with the same reader and only its native rules**. Build the smallest
thing that answers that, starting with one unfamiliar rescue outside combat, measure it in two arms, and stop at each checkpoint
for review. A clear "they tie, keep the simpler design" is as useful a result as a pass. You were chosen for this because you
built the native pieces both arms need, and because your critique of the first draft of doc 62 was right.

## Who does what

| Who | Role |
|---|---|
| **Codex** | Builds the trial, runs both arms, writes the reports. Does not write or open the sealed cases before the freeze |
| **Claude (main session)** | Reviews each checkpoint before you go on; holds the gate against the frozen thresholds; replicates R1 alone if its result is close |
| **A fresh Claude session** that has not read doc 62 | Writes the sealed fresh cases and their expected outcomes, checking native coverage against the code; holds them until the freeze |
| **The owner** | Decides the open questions in doc 62 section 8, approves any card rental, makes their GPU available for live runs, and decides what happens after the final report |

## Before you build: checkpoint C0

Deliver these in `docs/measure/62_trial/c0.md` and stop for Claude's review.

1. **Order of work.** The owner decided on 2026-12-01: this trial comes first; the phone fixes may be picked up after it. This
   replaces the earlier decision that phone play was your next work.
2. **Pin the base.** Your `codex/commission-design` worktree holds c172 to c209 uncommitted on top of `9df9f86`. Commit that
   state (or the subset the trial needs) so the base is reproducible, then create `codex/trial-62` from it. Record the commit,
   and a manifest of every runtime file's hash.
3. **Switch everything else off.** Every other trial switch (the 25 environment variables in `config.py` and the data flags such
   as `bind_typed_trades`, `verify_purchase_authority`) is off in both arms unless doc 62 needs it. List each one and its
   setting. A trial that runs on top of other trials cannot attribute its result.
4. **Inventory native ownership.** Before any case is written, answer from the code:
   - Does the road hold any native state for an obstruction (for the beam rescue)? If yes, R1 needs a different first case
     with no native home; propose it.
   - Is an enemy's weapon an item the equipment and custody rules can move (for the disarm)?
   - Which of doc 62's kind A cases have a native rule today (the thimble with `engine/physical_placement.py`, the spiders with
     combat's `force_move`, the roadside sword with the ordinary pickup)?
   - Which facts in the kind B list have no native owner, by file and line.
5. **Reserve feature ids.** The highest reserved is c209. Reserve c210 onward as AGENTS.md says, one per build step (R1 to R6),
   and put each id beside its step in your reports.
6. **Known defects in both arms.** List the default-play defects from Claude's review (section 5: the wage check on NPC speech,
   the lock alias in `engine/outcome_prose.py`, the stamped sighting line, the second interpreter read) and say for each whether
   it can touch a trial case. A defect that can touch a case is fixed first, in both arms, or the case is chosen to avoid it.
7. **Draft thresholds.** Copy doc 62 section 6.6 into the report as your draft gate, with any changes you propose and why.
   Claude and the owner freeze it before any live run.

## The build

Follow doc 62 section 6.2. In short:

- **Shared work, built once, used by both arms:** the reader given the scene's real options and binding to the rule the trusted
  control uses; the check before the charge that the chosen rule fits the reading; the narrator's exact outcome rebuilt each turn
  from committed state; the write check. These are not the thing being tested. They must be identical in both arms.
- **The tested difference, behind one key in data:** conditions, their removal causes, the weight menu, `overcome` and `create
  an advantage`, and the trigger table. Key off is the native arm; key on is the conditions arm. Nothing else differs.
- **R1, the rescue, end to end, live from the first step.** Bring it back as checkpoint C1 before building R2. If both arms
  deliver the same result on R1, stop and report.
- **R2 to R6** only after Claude's review of C1: the rest of the menu and the validator with the exploit cases, combat's
  consumers, triggers on a case with no native rule, the together cases with two local seats, then the fresh and control cases.

**Build discipline:**
- One feature per step, its `tools/sim/*_c2NN_test.py` written first and failing, small commits on `codex/trial-62`. Never merge
  or push to `play/faults` or `main`.
- No environment switches; the one key lives in data, checked at startup.
- No new model call per turn. The ruling's existing call proposes conditions; the reader's existing call reads the line.
- No regex to decide meaning, consent or effect. No second-opinion call. No planner, LoRA, new reader or scenario fixture written
  as code. If the trial needs something outside doc 62 section 6.2, stop and report instead.
- Conditions never on another player's character (the owner, 2026-12-01). No automatic witness memory (the owner, 2026-11-23).
- `MERAVIA_SAVES` and `MERAVIA_LOGS` in scratch for every run and probe.

## Running it

1. **Controlled first.** Every case through the ordinary `play` input with a supplied model answer, in both arms, to a reopened
   save. This proves the engine's part separately from the model's.
2. **Freeze.** Source manifest, key settings, prompts, thresholds and scoring script are frozen and recorded before any live run
   on a fresh case. Changing behaviour after seeing a sealed case spends it.
3. **Live.** Gemma 4 12B on the owner's RTX 4070 Ti SUPER when the owner makes it available, with the 3060 estimate beside every
   timing. A rented card needs the owner's approval first, every time.
4. **Sealed cases** are released by the custodian only after the freeze. Run every case in both arms from identical saves and
   seeds.
5. **Two characters.** The together cases use two local seats on one campaign with the host ordering their inputs, as the
   existing multi-character tests do.

## Checkpoints and what each delivers

| Checkpoint | When | Delivers, in `docs/measure/62_trial/` |
|---|---|---|
| **C0** | before building | `c0.md`: the seven items above |
| **C1** | after R1 | `c1.md`: the rescue in both arms, controlled and live; each turn's input, reading, proposal, validator decision, writes, each viewer's page and reopened state; the measures of doc 62 section 6.5 for this case; whether the arms differ and why |
| **C2** | after R2 to R5 | `c2.md`: exploit results, combat and trigger results, the together cases, anything that should have had a native owner |
| **C3** | after R6, the final report | `report.md`: doc 62 section 6.7 in full, against the frozen gate, with a keep, revise or stop recommendation |

Stop after each one. Do not start the next step until Claude has replied in the same folder (`c0-review.md` and so on) or the
owner tells you to go on.

## The stop

About 40 hours of build time across R1 to R6, not counting measurement. If you reach it, write the report you can: what was
built, what was learned, what blocked the rest. A stop with a clear finding is a good result.

## How to report

- Every result labelled **controlled** (a supplied model answer) or **live** in its headline, with its numerator and
  denominator.
- Evidence in the repo under `docs/measure/62_trial/`, summarized with its numbers. Raw traces may stay in scratch, but the
  report must stand without them.
- An AI reader's judgment is evidence for the owner, not permission. Say which reader, what they saw and what they did not.
- Short, plain, no jargon the owner would have to look up. Name the first point where each failing case went wrong.

## What a good outcome looks like

Any of these, stated plainly with its evidence:
- **The conditions arm beats the native arm** on cases with no native home, by doc 62's gate, with nothing blocking. Then the
  rebuild's action and world layer should be designed as native rules first plus conditions and triggers.
- **The arms tie.** Then native rules plus the improved reader is enough for these cases, and the report lists which facts, if
  any, still had no home.
- **It fails at a named part:** the reader, Gemma's proposals, the validator, the consumers or cost. Then the report says which,
  with the cases that show it.
