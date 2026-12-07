# The correct-input test: how much harm is the engine's, today and under doc 72

**Status: steps 1, 2 and 4 run by Codex (c248, cit/trial-62) on 2026-12-06 with the defaults of section 7; the owner
answered its 62-item sheet the same day; step 3 waits.** Written 2026-12-06 on claude/trial-62 for the owner. It
changes no game code, no key and no part of doc 72. Doc 72 stays unapproved; this test gathers evidence for the
owner's decisions on it.

Marks, as in doc 72: `[read]` read in a file named beside it, `[measured]` counted from saved results, `[mine]` my
own judgment, `[proposed]` a step for the owner to approve.

## 1. The question in one paragraph

Both reader studies of 2026-12-05 and 2026-12-06 found that better readers do not harm players less. The game's own
reader A harmed 168 of 648 replayed reads; the best trained reader (the helper run's T2) harmed 178; the best untrained
ones (run 2's N3b and N4b) harmed 191 and 205 `[measured: both runs' final reports]`. Run 2 traced where each harm
began. For N3b the first break was often a detail the format has no field for (57 of its 191 harms; 56 of the 130 on
right readings, corrected 2026-12-06 after c247 found the mix-up `[measured: N3b harm.json, gap.json]`), and
lookups or handlers came first in 15 to 43 harms, depending on the reader `[measured: run 2's report]`. If a
perfectly correct reading still harms the player, no reader can fix it. This test feeds correct readings to the
engine and counts what harm is left: first for today's engine, then for the parts of doc 72 that are designed.

## 2. What doc 72 can be tested on today

Doc 72 is already built around this kind of test. Its builds were typed into a scratch copy of the trial branch and
run with the reading supplied by a harness: "The reading is supplied by the harness ... No model read the line"
`[read: doc 72, 4.7]`.

| Doc 72 part | State `[read: doc 72, 0.2]` | Code as it ran `[read]` |
|---|---|---|
| B1 one resolver for names | Ready; run in a scratch copy | Doc 72, section 4.2 |
| B2 to B5: results, one mover, binding, drop and discard | Ready; run in a scratch copy | docs/design/72b_b2_to_b5_amended/RUN_CODE.md |
| Stage 4a: the first unfamiliar action, ruling supplied | Specified; run with the project's suite | docs/design/73_first_unfamiliar_action/RUN_CODE.md |
| `store` and `retrieve` | Particulars listed; not built | None |
| Stages 5 to 8: the other kinds, the one reader, the party's round | Not designed | None |

Two consequences `[mine]`:

- B1 to B4 change nothing a player can see, and no handler reaches their code until B5 `[read: doc 72, 0.3]`. So
  for every kind other than `drop`, `discard` and the stage 4a action, doc 72 as built so far gives the same result
  as today's engine. The test will mark those cases "not covered yet", not "fixed" or "unchanged".
- Many harms the runs found are trades: a count lost on a purchase, an excluded good sold, the wrong good sold
  `[measured: run 2's case notes]`. Doc 72 does not reach `buy` or `sell` yet. The test will show how much of the
  observed harm sits in kinds doc 72 has not designed, which is evidence for what it should design next.

## 3. The test, step by step

### Step 1. The correct readings (the gold actions)

- **Lines.** All 216 draft-agreed work lines from run 2, at their own scenes. Using every agreed line avoids choosing
  lines by their results. Lines that any reader harmed are flagged for the analysis, not selected. `[proposed]`
- **What a gold action holds.** For each step, in order: the words it stands for, the kind, the code for each role
  (who is addressed, who sells, which ware, which item, where to), the amount if one was said, anything the player
  excluded, any condition ("if it is under ten copper"), and whether the line asks about an act rather than doing
  it. The draft key holds only the kinds and codes; the rest must be labelled. `[proposed]`
- **Who labels.** Two fresh labellers, blind to each other, to every reader's answer and to every harm vote, under
  the frozen definitions and a short guide for the new details. Where they disagree, the line goes to the owner's
  sheet. The owner also checks 20 lines drawn at random. The set is frozen with a hash before any replay.
  `[proposed]`
- **Relation to the label specification.** This is a small first run of the richer labels. If the owner approves a
  label specification first, the guide follows it; otherwise the guide is marked provisional and every result in
  this test is provisional with it. `[mine]`

### Step 2. Today's engine with correct readings

```text
for each frozen gold line, at its scene start, at seeds 6501, 6502 and 6503:
    intent = the gold action written into today's ActionIntent fields
    lost   = the parts of the gold action ActionIntent has no field for     # recorded, never silently dropped
    run the game's own path from after the reader: binding, handlers, repairs, audit, the turn's record,
        the facts the narrator is given, with the stub in place of the model, as the runs' replay does
    keep the trace: what moved, what was charged, what was remembered, what the narrator was told
two fresh judges, told only that this is a replay, vote harm or no harm and name the first wrong step
```

- The judges are not told the input was correct, so their votes compare with the runs' votes. `[proposed]`
- The replay's known limits carry over: in run 2, 64 to 85 of each leader's joint harms were on paths with a
  blocked call or a conditional audit `[measured: run 2's report]`. Those are reported apart. `[mine]`
- The acting character is named by id throughout, as doc 45 requires of new work, so the same harness serves a
  party later. `[read: CLAUDE.md]`

### Step 3. Doc 72's design with the same readings

```text
make a scratch copy of codex/trial-62 at b69da3c                       # never the branch itself
type in B1 (doc 72, 4.2), B2 to B5 (72b RUN_CODE.md) and stage 4a (73 RUN_CODE.md), exactly as recorded
run the project's suite on the scratch copy, as each of those builds was checked before
for each gold line whose steps use drop, discard or the stage 4a action:
    replay it as in step 2 and keep the trace
for every other line:
    mark "not covered yet": doc 72 as built so far gives today's result
two fresh judges vote on the doc 72 traces, as in step 2
```

- For each harm left in step 2, a reader of doc 72 then says whether a later stage, as doc 72 outlines it, would
  reach it. That is a judgment, marked `[mine]` in the report, never a measurement. `[proposed]`
- A fault found in doc 72's design becomes a proposed amendment for the owner. Doc 72 is not edited by this test.
  `[proposed]`

### Step 4. What can be said at all

For every gold action, list the parts that (a) today's ActionIntent cannot carry and (b) doc 72's input (the step,
its binding and its chosen things) cannot carry. Group the gaps by kind: amounts, exclusions, conditions, roles,
"asks rather than does". Each gap becomes a question for the owner and an input to the label specification.
`[proposed]`

## 4. What it will tell us, and what it will not

It will tell us `[mine]`:

1. **The engine's share of harm today:** how many replays harm the player even though the reading was right. If it
   is large, the next work is in the engine; if it is small, the next work is the reader and its training.
2. **Which of those harms doc 72's designed builds remove,** which they leave, and how many lie in kinds doc 72 has
   not designed.
3. **Which details the input cannot express,** for today's engine and for doc 72.

It will not tell us `[mine]`:

- How good live narration is: the replay uses the stub.
- Anything about real players: the lines were written by an AI. The human test set and the owner's sealed lines
  stay closed for a later, separate check.
- Anything about reader accuracy: the readings are supplied.

## 5. Rules for whoever runs it `[proposed]`

- No GPU, no rented pod, no game server. The replay uses the stub. Labellers and judges are AI sessions, as in the
  runs; only AI-written work lines and scene pages go to them.
- Never open the owner's sealed lines (any file named meravia-entries*.json, or the play sheet) or the human test
  set.
- No change to game code, data, the key or doc 72. Step 3 works only in a scratch copy. No commit, merge or push.
- Freeze the gold set, the harness and the judges' instructions with hashes before the first replay.
- Report every count with its denominator, both judges' votes, the first wrong step, and the blocked and
  conditional paths apart.

## 6. Who does what, and what it costs `[mine]`

| Step | Who | Needs |
|---|---|---|
| 1. Gold actions | Two fresh labeller sessions; the owner for disputes and 20 spot checks | The frozen definitions, a short guide |
| 2. Today's engine | Codex: it has the replay and the harm review from run 2 | The gold set |
| 3. Doc 72 | A fresh session in a scratch copy (Codex or a complex-builder) | The recorded code; the owner's yes |
| 4. What can be said | The same session as step 3, or this one | Steps 1 to 3 |

About a day of session time. No GPU and no RunPod spend.

## 7. Decisions for the owner

1. **May doc 72's recorded code run in a scratch copy for this test?** It is not approved for building; the scratch
   copy is evidence only. **Decided by the owner on 2026-12-06: "Yes, scratch only".** Step 3 runs in a scratch copy
   and nowhere else.
2. **The gold labels:** wait for the owner's key check and an approved label specification, or run now with a
   provisional guide? Default: wait at least for the key check's four conventions, since the "asks rather than does"
   rule changes what a correct action is. **Update 2026-12-06: the owner ruled all 49 key-check items in chat
   (docs/measure/owner_key_check/answers.md on claude/trial-62). The gold labels follow those rulings; what remains
   is a label specification that adds put_away, trade and "asks, not does".** **Update: the owner approved the label
   specification (LABEL_SPEC.md, draft 4) on 2026-12-06. The gold set of step 1 is labelled with it.**
3. **Which lines:** all 216 agreed lines (default), or only those some reader harmed.
4. **Who runs steps 2 and 3:** Codex for step 2 and a fresh session for step 3 (default), or one session for both.

## Evidence outside git

These are untracked study files on this machine, named so a reader can find them; nothing above depends on their
paths staying put.

- Run 2's final report: the codex/trial-62 worktree, docs/measure/reader_c242/part4-results.md.
- The helper run's final report: the helpers/trial-62 worktree, docs/measure/helpers_c245/results.md.
