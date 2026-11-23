# 41. Do the planned changes conflict? An audit of every plan, 2026-11-22

The owner, 2026-11-22: "Can we do an audit to see if planned changes [conflict] with each other currently". Written against play/faults
at 688d21d. **A report: nothing in it is decided.** Its findings that need the owner are gathered at the end.

## How it was done

- **Four readers** listed every planned change not yet built: docs/design 01 to 40, ROADMAP.md, GOALS.md's decisions, and the owner's
  rebuild plan (the .docx export of 2026-11-10). About 170 items, plus 282 small features of doc 33 (the audit's fix plan), which
  have no approval past its phases 1, 2, 3 and 6.
- **Two cross-checkers** compared the whole list, one for plans that contradict, duplicate or write over each other, one for order and
  staleness. Each confirmed its findings in the docs and the code, and dropped what it could not (12 and 3 dropped).
- **I checked the high findings myself:** the result of A6's blind reading (docs/measure/2026-11-18_blind_reading_owner.md: the new
  speech preferred in 6 of 18, against a bar of 60%), which no row of GOALS.md, doc 28 or the roadmap records; doc 28's question 5,
  which puts combat after "the one reader's contained half", a half of doc 29 that doc 39 replaced; the cap of three deeds still in
  llm/contracts.py (`actions[:3]`) against the owner's 15 (review Q31); the rebuild plan's Stage 5; and engine/act.py still leaning on
  engine/world_improv.py (13 uses).
- Working notes, with every entry and its evidence, are outside the repo (the session's scratchpad, plan_audit/).

## In a line

Docs 36 to 40, the newest, agree with each other. The conflicts are between them and the older plans that were never closed: plans
overtaken but not marked, a measured result never recorded, three orders of work standing at once, and combat, which every plan waits
on and none plans.

## High: real rework or a decision contradicted

**1. Combat has no plan, and approved work waits on it.**
- Doc 28 Part B (combat onto the one ruling) waits, by its question 5, for "the one reader's contained half". That half was doc 29's;
  doc 39 replaced doc 29 and has no such half: fights are its last group. So Part B, doc 40's checks on the fight's round, removing the
  fight's exemplar pool, and doc 02 steps 5 and 6 all wait on something no plan will finish.
- Doc 02 section 9 keeps a fight's time by one merged call that reads and rules; doc 39 makes them two (the front door, then the
  ruling).
- Part B's prerequisites (action tags, a foe's parts, the road hazards off engine/ruling.py) are planned nowhere, and act() still
  leans on world_improv, which B3's removals assume gone.
- **Resolution:** one combat plan, written as doc 39's fights group: Part B, the tags and parts, the road hazards, and whether reading
  and ruling are one call or two, priced. Until then its dependents are parked, not next.

**2. Decide then speak (doc 28 A6): its result is recorded nowhere, and plans assume both outcomes.**
- Your blind reading on 2026-11-18 preferred the new speech in 6 of 18 pairs (33%) against your bar of 60%. By doc 28's own rule the
  switch stays off, but doc 28 still calls the reading "not yet done", the code of both paths stands, and nothing says drop or retry.
- It blocks: doc 09 B5, B6 and B7 (all "after A6"), A4's size cuts and A4b, doc 36's speech slice, doc 39's people group, and doc 33's
  PEOPLE_TALK-16, CONTRACTS-11 and BUDGET_FLOW-15. Each assumes a different state.
- If it is kept, its decide call reads the player's line a second time (f725), against doc 39's decision that the line is read once.
- **Resolution (yours):** record keep, drop or rework. Dropped: remove the path and re-place B5 to B7 against today's prompt. Kept:
  its decision fields become doc 39's people slots, not a second reading.

**3. Three orders of work stand at once.**
- Doc 33 question 1(a), taken with its phase 1 (GOALS.md row 156), puts "phases 1 to 7 before any more phase 4, 29 or 31 work". Docs 36
  to 40 were approved and built after it while doc 33's phases 4, 5 and 7 are not. No row replaces 1(a).
- ROADMAP.md stops at doc 20, lists doc 02's questions as waiting though they were answered, and its phase 1 is still unbuilt.
- Doc 35 (a draft) proposes a fourth: a freeze until a play milestone, which would hold docs 39 and 40.
- **Resolution (yours):** one GOALS.md row that says docs 36 to 40 go ahead of doc 33's remaining phases (or not), your answer on doc
  35's freeze, and the roadmap rewritten to the order at the end of this report.

**4. Doc 33's unapproved phases rest on plans that were replaced.**
- 13 of its features are keyed to doc 29's R1 to R4 (doc 29 still reads "proposed, waiting on the owner" and doc 39 never names it).
- Its phase 10 mends readers of the typed line that doc 39 removes, group by group, and one (TYPED_LINE-5) adds a new one.
- TASK_FAILURE-1, -3, -6 and -7 and GATE-8 and -24 build what doc 40 now builds (TASK_FAILURE-6 calls itself "the first slice of group
  E", which doc 40 owns); GATE-24 carries retries to a third try, against your rule that prose is sent back once.
- GATE-1, -12, -13 and CONTRACTS-2 assume narration in JSON (doc 36 takes it out); five features move coin directly, not through
  purse.move (doc 38).
- Nothing is lost yet, since none of these is approved. **Resolution:** before any later phase of doc 33 is approved, re-key it to docs
  36, 38, 39 and 40 and strike what they absorb; mark doc 29 superseded.

**5. What the narrator names: four plans, three timings.**
- The rebuild plan's Stage 5 (approved): the narrator lists what it introduces (an entrance, an object, a person) as structured fields,
  registered before the passage is shown, and prose that contradicts the engine is "a hard failure".
- Doc 36 takes narration out of JSON, so there are no fields; doc 05 5.3 (a draft) reads names back after the passage is shown; doc 40
  step 6 makes a person real at once; and doc 40 and your rule let the second answer stand, where Stage 5 says hard failure.
- **Resolution:** doc 40 step 6's design note, already required, settles registration for every kind of thing, not only people,
  through Stage 4's one creation path; doc 05 5.3 is retired; Stage 5's "hard failure" becomes a night's count of second answers that
  still disagree. Yours to confirm, since Stage 5 is your rebuild plan's.

## Medium: confusing, or a small rework

- **The cap of 15 deeds (review Q31) was approved, never built, and is now designed around.** Doc 39's reading is described as "up to
  three steps". Build the cap (in data) before doc 39's framework, so the grammar is not built on the old cap.
- **Doc 40 steps 1 and 2 land under doc 36's measure, which has not run.** Step 1 folds B3's shape check into one send-back; doc 36's
  measure counts the shape check apart. Step 2 compares against the request's format line, which doc 36's two arms swap. Keep counts by
  reason inside the one pass, and read the format line from data/rules/prose.yaml. This applies to the step 2 I proposed to build next.
- **Doc 40 contradicts itself** on when contradicts_nothing's fixed line goes: "once the coin check stands" (its order table) and "when
  the coin and item checks stand" (part 5). The item check is step 4; the line should stay until then.
- **The prose baselines are stale.** The rule "kept only against the span of two baselines" measures against baselines taken on
  2026-11-10 on a rented 5090, about 220 features ago. Two fresh ones on your card come before any prose change is kept.
- **The speaker's request is cut, grown or reordered by seven plans** (doc 09 A4 and B5, doc 28 A4, doc 31, doc 33 BUDGET_FLOW and
  CONTRACTS, doc 37 f798), each re-recording every speech request. After A6 is settled: one sequence, one gate run, one re-record.
- **The rebuild plan's Stage 5 needs Stage 4's creation permission first;** doc 40 step 6 skips it (there is no CreationContext in the
  code). Step 6's note uses a typed proposal of a person, or you drop that order.
- **Doc 05 steps 3 and 4 wait for a plan never written,** and their resolve_ref reads words, which doc 39 replaces with offered ids.
  Write it inside doc 39's movement and things groups.
- **Re-recordings are unordered:** f795, the fight pool, doc 40's steps, f798, each doc 39 group, A6 and B5 each re-record goldens. Batch
  them by group.

## Low: wording, labels, small loose ends

- **Two parts of doc 37 were lost between it and doc 40:**
  - the money check on a person's speech (f797 reads only the narrator);
  - "a change the engine dropped is not told as WHAT DID NOT HAPPEN".

  Assign them or drop them.
- **f801 (Maren's presses)** mends a word test that doc 39 removes. Build its held-in-state half and let "answered" read state.
- **Doc 09 B7 vs doc 30:** B7 gives every townsperson "one thing held back"; doc 30 (a draft) allows holding back only for a cause in
  state. Draw it from state.
- **Arcs:** an approved row replaces the fixed arc skeleton, while four doc 33 features fix it. They fix live bugs, so build them small.
- **GOALS.md contradicts itself on accents:** row 262 against row 157 (f727, a slip rolled per reply).
- **Doc 35 vs the approved measures:** "an AI's play never closes a problem" against docs 37 and 40 closing on an AI's blind hour.
- **The rebuild plan's "one writer per turn"** is carried by no repo doc. Does it stand?
- **Reused labels and spent numbers:**
  - doc 28 A1 to A6 against doc 09 A1 to A5;
  - doc 21 B3 against doc 09 B3;
  - docs 29 and 31 claim f731 to f735 and doc 19 claims f628 and f629, all spent;
  - two different "Gemma as dungeon master" ideas.
- **Stale notes:**
  - doc 21 group H waits on a deny list that is now empty, so it is open;
  - GOALS.md row 151 still gives doc 37's old order;
  - doc 33 cites GOALS.md by line numbers that have moved.

## Decisions only you can make, and what each blocks

| Decision | Blocks |
|---|---|
| A6: keep, drop or rework decide then speak | B5, B6, B7, A4's cuts, A4b, doc 36's speech slice, doc 39's people group |
| Docs 36 to 40 ahead of doc 33's remaining phases (restating doc 33 Q1) | About 280 features, and which plan is next |
| Doc 35's freeze | Everything new |
| One combat plan as doc 39's fights group | Part B, doc 02 steps 5 and 6, the fight's round checks, the fight pool |
| Stage 5's hard failure and creation permission against doc 40 | Doc 40 step 6 |
| Card time: new prose baselines, B3 off and on, doc 39's baseline, the gate runs owed | f795, keeping doc 39's framework, closing doc 33's measured phases |
| The gate's floors (unset in data/rules/gate.yaml) and your reading of data/replay/gate_script.yaml (untracked) | The gate holding anything |
| New player lines waiting for your reading (doc 34's, doc 38's, doc 40 step 3's stand-ins) | Shipping each |
| Doc 09 C1 (a trained narrator) and its question 2 (signature lines) | B1's style half, B2, B6, B7 |

## One order that holds

- **G0, paper, no code:**
  - record A6;
  - settle doc 35's freeze;
  - restate doc 33 Q1 and mark doc 29 superseded;
  - fix doc 40's contradiction;
  - amend the stale rows and the roadmap.
- **G1, no card time:**
  - doc 40 steps 1 and 2, with the two conditions above;
  - f798, f800's barring fix, and f801 written on state;
  - the cap of 15;
  - f794.

  One re-record for all of it.
- **G2, a session on your card:**
  - two new prose baselines;
  - B3 off against on;
  - doc 39's step 0 baseline, with the blind plays' misreads added;
  - the owed gate runs, then the floors set from them.
- **G3:** f795, if B3 holds.
- **G4:** doc 40 steps 3 and 4 (not the round), then contradicts_nothing retired. Needs your reading of the stand-in lines.
- **G5:** doc 39's framework, measured, then its groups:
  - people, after A6;
  - trade;
  - movement and things, with doc 05's missing plan;
  - the world's acts.

  Each group goes with doc 40 step 5 for the same kinds, under one re-record. Doc 33 phase 10 is re-keyed or struck.
- **G6, combat, from its one plan:**
  - doc 02's remaining steps and the road hazards;
  - doc 40's round checks;
  - the fight prose and removing its exemplar pool (your decision ties the removal to phase 4; a second reviewer found the first draft
    of this order listing it in G1 as well).
- **G7:** the prose arms, one per measure, against G2's baselines (doc 36's later slices, doc 09 A5 and A4).
- **G8:** depth: doc 40 step 6 on the creation path, the rest of Stages 4 and 5, arcs as situations.
- **G9:** multiplayer, M1 to M5.
- **G10:** training, last.

Doc 33's phases 4, 5 and 7, doc 21's leftovers, group H and the balance pass fit in anywhere once approved.

## What I think, plainly

- **Plans are being written faster than they are closed.** Three of the five high findings are not bad designs. They are a measured
  result nobody recorded, a plan replaced but not marked, an order taken and then overtaken. Each new doc assumes the older ones were tidied,
  and they were not. G0 is a few hours of paper and removes most of the confusion.
- **The doc 36 to 40 line is coherent** and can go on (G1) while you decide the rest. But doc 40 step 2, which I proposed next, needs
  the format-line condition above, or it is written against a line doc 36 changes.
- **Combat is the largest hole.** Fights are where the blind plays met the narrator inventing kills, and every fight fix waits for a
  plan that does not exist. It deserves its own design doc next, ahead of more of doc 39's framework.
