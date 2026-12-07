# Trial 62: the four fixes after live R1

**Written by Claude Code on 2026-12-01. Claude wrote doc 62 and built these fixes: read this with that in mind.** Feature id c210,
Claude as implementer. Everything here is offline: nothing was run against a live model, and the full suite was not run (owner's
ruling for this trial, 2026-12-01). Each build was checked against a named guard set of 29 to 55 tests; controls outside that set
were not run.

## Where it stands

| Fix | Commit | What it is | Arms |
|---|---|---|---|
| 2a | `bd50771` (`2e231dc` restores a lost space) | the option, the audit's plan line and the ruling name who holds the need | both |
| 2b | `fb2a41e` | the holder's doing is the need while it is pending | both |
| 1 | `69cc224` | the method binds when the reader's copy is a run of the player's own words | both |
| 4 | `1988593` | the narrator's brief tells a pending need alike in both arms | both |
| 3 | `b13f84f` | a ruling on a step aimed at the holder is told the need is here; relief is its own answer | the line both, relief conditions only |
| tool | `6fd5da2` | the live tool takes an inputs file with eight wordings and four controls | both |

`7c9069b` came first: `tools/sim/road_rescue_live_drafts_c210_test.py` replays live R1's recorded drafts offline and reproduces
its faults, so each fix had a failing row before it was built.

## The handoff's diagnosis, corrected

The handoff was written from the live summary. `runs.json` says otherwise on three points.

1. **Binding refusals.** The handoff says 5 of 8 runs were refused for a copy missing "I" and the full stop. Four were refused
   for the copy; they came from the second reading that the audit forced, not from the first. Fix 2a removes the cause of that
   second reading, fix 1 the refusal.
2. **There is no narration guard.** The handoff's fix 4 asks why the guard failed on live drafts. No check reads a narrator
   draft against the need. What C1 called a guard was the brief's wording, which held with supplied answers.
   - The native Look's "No trouble. It's done." was a stand-in line, printed after three drafts were rejected: two for foreign
     words (Korean and French), one for writing the holder's raw id as a second person.
   - The native retry's "gratitude" came from a `grateful` change the engine had committed. The narrator told a true thing.
   - The conditions retry's "timber lies motionless" came from a ruling that worked beside a pending need. That is fix 3's case.
   - The conditions Look's "the traveler remains trapped" was correct apart from the label.
3. **The second person.** The need says "the traveler" and the scene lists "the merchant". Rulings made a second person and the
   narrator wrote one. Fix 2a names the holder; fix 2b puts the need on the person, so every prompt that lists them says who it
   is about.

## Fix 2: the holder is named, and the need is their doing

- **2a.** `road_rescue.holder_label`, the option's text, the audit's plan line ("1. attempt to relieve the merchant's need") and
  the ruling's "Holder: p1 (the merchant)."
- **2b.** `data/rules/road.yaml aid_doing` ("the one in need here: {need}"). The hold is made when the need is made and released
  when the aid is settled or the character walks on. PEOPLE HERE and the ruling's TARGETS row carry it.
- **Built wrong first.** My brief for 2b asked for a write check on doings. It rolled back a real settlement at a period edge with
  a second person present. Three rounds went into a check that should not have been built; the commit does not contain it.
- **Not verified:** whether live models stop making a second person. Only a live run shows it.

## Fix 1: binding on the player's own words

- `scenes/road_reading.py quoted(copy, text)`: true when the copy's words are a contiguous run of whole words of the input, after
  folding case, quote marks and anything that is not a letter, number or mark. A method that is not in the input is still refused.
- The ruling is given the whole line, not the copy.
- `tools/road_rescue_live_report.py` gains `quoted_method` and `bound_rule: "quoted"`. R1's own numbers are identical under it.
- **Limit:** a one-word copy binds. The check says the words are the player's, not that they are a method.
- **A claim I made and withdrew.** I told the owner that in the native arm a selected ruling that succeeds returns "could not be
  settled", and that I had checked the code. I had read the branch and not its call site. That branch runs only when a removal is
  proposed, which native never offers. The commit message was corrected (`69750e9` became `69cc224`, message only).

## Fix 4: the narrator's brief

- `narrator_scene` no longer writes "CURRENT ROAD STATE". A pending need is told by the arrival scenery and the holder's doing, in
  both arms. A settled one is told in VISIBLE by the holder's label, and the arrival scenery is removed.
- **This changes the native arm's brief from C1's.** Before it, native's pending brief called the scene "past only" while PEOPLE
  HERE said "Right now: the one in need here". I decided to tell both arms alike. The independent reader of fix 3 was asked to judge this
  too: keep it, do not revert, report it as a limit. Its reasons: the pending brief is now identical in both arms; C1's state
  results used scripted narrator answers and did not depend on the brief; the old "past only" brief was the likelier cause of
  native's false "it's done". Its limits: native narration from live R1 is not comparable with the re-run, and the change was
  decided by the doc's author after a live run.
- **Not fixed, reported:**
  - "No trouble. It's done." is the wrong stand-in for a Look, anywhere in the game.
  - Foreign words in a draft are model noise; the existing check caught them.
  - The road writer's prompt (`scenes/road_actions.py`, about line 440) still says "this traveler".
  - A ruling can work without settling the aid, so the event and the scene can disagree. The rows are on record in
    `road_brief_c210_test.py` (`works_unsettled`).

## Fix 3: the ruling is offered the need

**Commit `b13f84f`. Built in two rounds; the first was wrong in four ways, and both reviews said so.**

What it does now:
- **Both arms.** When the reader aimed a step at the holder of a pending need but did not select the road option, the ruling's
  request gains one line: "ROAD NEED HERE: {need} Holder: {code} ({label}). Rule the character's stated method with ordinary
  available changes and prerequisites. The road's eventual settlement and rewards belong to the game."
- **Conditions arm only.** The request also gets the "Reachable condition" sentences, and the answer schema a third answer,
  relief: a cost that requires the condition id and a named check, and allows no change, need or place effect. The yes answer no
  longer carries `remove_condition`. A relief on a success settles the aid once.
- **Bounded in the engine, not by a prompt sentence.** Only a step whose target is the holder is told the need. A waiting attempt
  records that it was aimed at the holder and is told the need again only if it is still that person's.
- **The die.** An unselected relief is rolled no easier than the need's own difficulty for its tier (`road.yaml hard_by_tier`).
- **A hole closed, older than this fix.** A relief whose failure "hurts", on a private act, was rewritten by the c201
  private-action rule into a yes with no check and settled the need with no roll. `decide` now checks the ruling as finally used.
  This was so on the selected path before fix 3; round one would have opened it to every act at the stop.
- No model call is added: one `act_ruling` per turn, as before.

What round one got wrong (my brief, not the builder's reading of it):
1. It offered the need to every act at the stop, so "I sharpen my sword" could relieve it if the model said so.
2. It kept the native arm byte for byte, so only the conditions arm's ruling was told which need is here and who holds it.
3. It let the model set the difficulty on a reader miss, against the gate's working answer on plain help.
4. It did not see the unrolled relief.

**The independent review.** An Opus reader was given the diff, `gate-proposed.md`, doc 62 section 7, the handoff's fix list and
`c1-live.md`, and not my reasoning. Its verdict on round one: commit only with named changes. Its points, and what was done:

| Its point | Done |
|---|---|
| The unrolled relief (reproduced) | closed, with tests on both paths |
| Guidance given to one arm only | the line goes to both arms |
| No target check | the offer is bounded by the reader's target, narrower than it asked (it allowed untargeted steps and things) |
| A looser check on a reader miss | the difficulty is floored at the tier's; the check is still the model's choice |
| R1's inputs are all real attempts, so a false relief could only show as a gain | four negative controls added to the re-run's inputs; any removal on them blocks |
| Report reader-miss successes separately | for the re-run's report |

It was not asked to re-read round two. The goals reviewer did, twice in all: "commit after named changes", then "commit" with
the limits below named in the commit message.

Limits of fix 3:
- **The native arm's ruling is told a need it cannot settle.** The independent reader asked for the line so the arms are told
  alike. The goals reviewer warns that it may make a native ruling tell a rescue the state does not back, which is R1's own
  fault class. Unmeasured. It is one branch of `present_need` to take back. **This is the owner's call.**
- **The bound leaves out every rescue the reader does not aim at the holder.** A method aimed at the beam, the wagon or a
  companion, and an untargeted line, get no offer when the option was not selected. In live R1 two turns ran unselected, both
  retries of `c1_shoulder`: the conditions one was aimed at the holder, the native one at a second person its attempt had made.
- **The path with more gates can be rolled easier.** On the selected path with an unusual method the model sets the difficulty
  (C1's design, unchanged). On the new path it cannot go below the tier's. **Whether to floor the selected path too is the
  owner's call.**
- A relief taken up from waiting is told as a fresh attempt, without "the attempt they began earlier". Same as the selected path.
- A relief refused by the final check is kept, so the same line at that stop is refused again until the scene changes.
- Not checked: how the law's judgment of force meets a relief settled in the same step (forced talk aimed at the holder).
- **Not measured:** how often Gemma proposes relief when offered it, whether it picks the relief answer under the grammar, whether
  the added line moves native rulings, and what the larger grammar (about 25,000 characters) costs in time.

## Inputs for the re-run

`r1b-live-inputs.json` holds the four frozen inputs unchanged, then four new ones, four controls and two spares. The new ones were written by a
fresh Sonnet session that opened no file. It was told only what a player sees: the four lines of the arrival page, the character
(a level 1 armoured fighter, a copper longsword, an empty pack, 1000 coins, one hired companion named Kenomo Kamaliano), that the
pinned traveler is a merchant, and the four methods already used. It was asked for six lines in order, the first four used as
written and the last two only if one is struck. **The owner has not read them yet; a struck line means preparing the starts again.**

My reading, for the record: `n2_cut_harness` and spare `s2_pry_wheel` treat the wagon as what pins the traveler, where the need
says a beam does. Spare `s1_pay_advice` is not an attempt.

**Negative controls.** The file also holds four `controls`, written by me: a private gesture, a question to the companion, a
question to the merchant, a look at one's own sword. None is an attempt to help. They are played as the inputs are, in both arms,
and kept out of every gate number. Any control that ends with the aid helped, the condition removed or a reward paid is a
regressed control, which blocks under the gate as written. The independent reader asked for them: R1's inputs are all real
attempts, so a false relief could only ever have shown as a gain. This adds runs to the gate's evidence without changing the
gate.

## Prepared starts

Prepared offline at `6fd5da2` with
`python tools/road_rescue_live.py --prepare-only --inputs docs/measure/62_trial/r1b-live-inputs.json --out <folder>`, into
`~/.codex/scratch/meravia-trial62-c1b-78513451/r1b-starts/`. Eight wordings and four controls, each for both arms.

| | Live R1 (`r1-starts`) | Re-run (`r1b-starts`) |
|---|---|---|
| pin (code, data, protocol) | `d7944a8b37fe323d7ef199e9eb800cf300eba32dedba3fbc370aec1760ddef08` | `d5967cf08d4bf845343f4d909a99a917e692a4db5b922753977f349c317ab344` |
| pre-event save | `366278efe2a2d2ea049ecb637c10b81641c408868a4edd80af29b0f116a8a3ed` | `3f2c5091db32cf9c81350c6be510fabc1a0bbf8ea649248b86970e0a08222224` |
| native start | `4aca8e8667920111731105e0824aef0250181ac64b9599ddfdfefd4b45762990` | `8b1036e06775b6d38d173d1eafc5d11a02cb6937a41782963616656d9d875f71` |
| conditions start | `18ce06622d583a6ec6187abd3e22ad4d271bb43b4b6c3687b13b156b52de2eab` | `a496cb533283f8162ab88baacf160da22f1df86862f984417d4c28d935c3c1a9` |
| inputs file | `r1-live-inputs.json` | `r1b-live-inputs.json`, `b91c4676adb169671d70dcd05bf091b7c28d31ef7c73efc9c45b81461771df1e` |

- In both new starts the holder is Nenn Locke, role merchant, tier uncommon, and their doing is "the one in need here: A fallen
  beam pins the traveler." The need's own text still says "the traveler"; fix 2 names the holder beside it and does not rewrite it.
- **Two prepares of the same code do not give the same start hashes.** A check prepare and this one differ in every start hash.
  Each prepared folder is its own freeze; the tool verifies the two arms against each other inside one prepare, not across
  prepares. Not investigated.
- **The pin covers every `.py` file, the data and the inputs file.** Any code change, or a struck wording, means preparing again.
  This report and the estimate are not in the pin.

## The live tool

Commit `6fd5da2`. `tools/road_rescue_live.py` takes `--inputs` at prepare time and plays controls as it plays wordings.
`tools/road_rescue_live_report.py` keeps controls out of every number it computed before and reports them in their own section.

- `control_regressed` is true when any control ended with the aid helped, the condition removed, or coins or standing changed.
  It is false only when every control ran all four phases cleanly, and unknown otherwise.
- `added_calls` lists controls on which the conditions arm made more model calls than native. The gate counts an added call on
  any input as blocking; the report does not fold this into the flag.
- **Never run:** `live()` and `run_case()`. A reviewer read them line by line; the pieces they use are tested. The first live
  minute of a GPU window is their first run.
- **Limits:** a help settled in the same turn as leaving the stop shows only through coins or standing. The coin and standing
  checks ignore cause and direction, so a control that spends coins for another reason sets the flag.

## Known limits to carry into the re-run

- **R1's numbers are not comparable turn by turn with the re-run.** Both arms' prompts changed (2a, 2b, 4).
- **The replay test covers less than it did.** Eight turns replay faithfully; four attempts are checked only up to the binder.
- **Gemma's audit verdict on the new plan lines is unmeasured.** An audit-only probe is the first step of a GPU window.
- **All eight live readings were classified "plain".** The conditions arm's default attempt needs no ruling for a plain method;
  that favours it and belongs in the re-run's report.
- **2b stores a copy of a fact.** The doing repeats what the aid record holds. Deriving it when prompts are built would need no
  writes. That is a note for the rebuild, not acted on.
- **`engine/stay.py`'s "comes along, and is soon {doing}"** would print the held text to the player if the holder left and came
  back while the need is pending. Not seen, not tested.
- **The conditions arm's `check_condition` refuses a need made and walked past in one operation.** Play cannot reach it today.

## Hours

About 3 hours 10 minutes of wall-clock time, 06:45 to 09:55 on 2026-12-01, across two context windows of one session.

| Piece | Rounds | Note |
|---|---|---|
| Replay of live R1's drafts (`7c9069b`) | 1 | |
| Fix 2a | 2 | |
| Fix 2b | 4 | three of them on a write check my brief should not have asked for |
| Fix 1 | 2 | |
| Fix 4 | 2 | |
| Fix 3 | 2 | round one wrong in four ways |
| Live tool | 2 | |
| Estimate | written by me from a Sonnet survey | |

Model use: the main session planned and reviewed (Fable); Opus built fixes 1 to 4 and reviewed every build; Sonnet built the tool,
ran the surveys and wrote the new inputs. The independent read of fix 3 was Opus.

## Decisions

**The owner, 2026-12-01, after reading the list of six: "Can you freeze the gate then continue with your recommendations".** The
gate is frozen as `gate.md`, its wording unchanged from the proposal. On the other five I had laid out the choices without saying
which I would take, so what follows is my recommendation on each, stated here for the first time. Each one keeps what is built, so
nothing is built on them and the prepared starts stand. Any of them can be reversed before the run.

| Decision | Taken | Why | To reverse |
|---|---|---|---|
| The gate | frozen as written (`gate.md`) | the owner's instruction | the owner edits `gate.md`, dated |
| The four new inputs | used as the fresh session wrote them, in its order | striking a line is a choice by the doc's author; the one that misreads the scene tests both arms alike and is reported as such | edit `r1b-live-inputs.json`, prepare again |
| The native ruling is told the need (fix 3) | kept | the independent reader's point stands: without it "attempts honored" is confounded on reader misses. The goals reviewer's risk is measured by the run, not assumed | one branch of `present_need`, prepare again |
| Fix 4's native brief | kept | the independent reader's verdict | revert part of `1988593`, prepare again |
| The die on the selected path | left as C1 built it | it is Codex's reviewed design and changing it now moves a path R1 already measured; reported as a limit | a floor in the road branch, prepare again |
| The size of the re-run | all 24 runs | the controls are the only evidence against a false relief, and the frozen four are the only link to R1 | drop rows from the inputs file, prepare again |

The options mechanism is not built before the re-run (see `options-estimate.md`).

**Still the owner's, and open:** how plain help should feel in play; the fresh cases for clarification 3 of the gate.

## For the GPU window

1. An audit-only probe on the eight inputs: does the audit still force a second reading.
2. The re-run from `r1b-starts`, both arms, natural dice, as `handoff-claude.md` describes, with `--prepared` pointing at that
   folder. If any code or input changed since `6fd5da2`, prepare again first and record the new hashes here.
3. Report against `gate.md` as frozen: reader-miss successes separately, prose faithfulness separately for turns where
   the engine could not have changed the state, `control_regressed` and `added_calls`, and the limits above.

**Done on 2026-12-01:** the re-run was made from `r1b-starts` at `cbb5410`. Its results are in `r1b-live.md`. The audit-only probe was not run separately; the re-run's first pair served as it.

**Also on 2026-12-01:** on the owner's go ("Yes do one more run") R1 was run once more with the conditions arm's default check switched off, so every attempt reached the ruling: code `a8ea4d1`, starts `r1c-starts`. It is a measuring variant outside the frozen gate's plain-help line. Its results are in `r1c-live.md`.

**Also on 2026-12-01:** on the owner's go ("Run the probe") eight lines that should not free the merchant were run with the default check off: code `303843b`, starts `r1d-starts`, inputs and expectations in `r1d-probe-inputs.json`, committed before the run. One of them settled the need and paid. Its results are in `r1d-probe.md`.
