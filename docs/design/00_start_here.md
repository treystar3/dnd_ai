# Start here

**Every session reads this page first,** Claude or Codex, before any other document. It says where the work is, what
is in force, what waits on the owner, and which documents to open for the task in hand. The detail lives in the
documents it points to.

**True as of 2026-12-03, with the rows that changed on 2026-12-04 brought up to date** (section 3.3, and the rows of docs
44, 62, 62a, 71 and 72), **and section 2 as of 2026-12-07**, after the owner's one-line setup. Written by Claude at the owner's
request. `CLAUDE.md` and `AGENTS.md` name it as the first thing to read, at the owner's word of 2026-12-03 (section 7).

**If this page and another document disagree about what is current, stop and ask the owner.** Do not pick one.

---

## 1. The project in five lines

- Meravia is a sandbox RPG told by a model on the player's own card (Gemma 4 12B; the least cards are an RTX 3060
  with 12 GB and a Radeon RX 7600 XT with 16 GB; 60 seconds of model time for the longest turn).
- The engine decides every number and every change of state. The model names, describes and speaks, and what it
  writes is checked before the player sees it.
- Several players in one game is a goal: everything built now must be compatible with it.
- The rules of how to work are in `CLAUDE.md` (Claude) and `AGENTS.md` (Codex and others). The goals, the pillars and
  the owner's dated decisions are in `GOALS.md`.
- The owner's decisions stand until the owner changes them. They may be challenged, with evidence.

## 2. Where the work is

| Tree | What it is | Who builds there |
|---|---|---|
| `main` | **The one line** (the owner's one-line setup, 2026-12-06). The trial line `codex/trial-62` (b69da3c) with f867 carried (its save step is 22), `claude/sale-fixes` (f872 to f874, docs 76 and 76a), `claude/engine-faults` (f880 to f882, f885, f887) and the owner's switch-off of the Stop hook, merged on 2026-12-07 (9cc5efa); its whole suite passes, 957 of 957. The deal card's step 1 (`claude/sale-fixes`, f875 to f879, f900, f901) merged on 2026-12-08, the whole suite passing on the merged tree, 966 of 966. Doc 72 B1 (c267) and B2 (c268) joined `main` on 2026-12-08. The owner plays it in the main checkout. | Nobody directly: work reaches it by merge, after the owner's yes and a full suite (`CLAUDE.md`, "Where work happens") |
| `claude/<topic>`, `codex/<topic>` | One short-lived branch per task, in its own worktree under `C:/Users/tstil/Projects/dnd_ai-wt/`, cut from main and merged as each feature is approved. Under way on 2026-12-07: `claude/sale-fixes` (the deal card, after 6914d62; merged into main on 2026-12-08), `claude/engine-faults` (after 72f5fcf), `mp/groundwork` (Codex, plans 78.1 to 78.4). | Claude sessions (fNNN), Codex (cNNN) |
| `codex/trial-62`, `play/faults` | The two lines main was made from. Nothing new is built on them. The last commit of `play/faults`, f867, is in main as a cherry-pick. | Nobody |
| `wip/play-faults-2026-11-27` (deleted) | The main checkout's uncommitted work of 2026-11-24 to 2026-12-01. The owner dropped it on 2027-01-01 and the branch is gone. The documents only it held (the reviews of 2026-12-01 and 2026-12-03, doc 35, the doc 42 gate, the ability catalogue) are in `C:/Users/tstil/Projects/meravia-evidence/2027-01-01_branch_sweep/kept-from-branches/`. | Nobody |

**Codex branches are a sandbox** `[owner, 2026-11-30; recorded in doc 64]`: nothing on a `codex/*` branch is part of
the game until the owner approves merging it. The engine's rewrite stands on the trial line, now `main`: the
owner chose it on 2026-12-03 and said the choice is final (doc 72, 11.1). On 2026-12-08 the owner approved
B1 (c267), then B2 (c268). On 2026-12-09 the owner approved the c270/c273 release ahead of B3 (c269),
B4 once B3 lands, and B5 once B4 lands. Doc 72 §11.1 records the rulings.

**This page is on `main`,** so every branch cut from main has it.

## 3. What is in force now

### 3.1 Standing rules, beyond CLAUDE.md and GOALS.md

| Rule | Where | Since |
|---|---|---|
| Eight rules that keep every feature compatible with several players | Doc 45, section 2 | 2026-11-24 |
| A typed line of several steps is done one step at a time, in order. One exception since 2027-01-01 (`GOALS.md`): a line with a part the game can see is impossible, and another part that cannot be taken back, is held, and the player is asked first | Doc 63 (a requirement, not a build plan) | 2026-12-01 |
| The bar a design must pass before it is built: a touch list made by search; no "nothing else reads this" without the list; every test named by the fault it catches; a freeze; then a fact check and one fresh reader | Doc 70, section 0.2 | 2026-12-03 |
| A longer time planning is preferred to another rewrite; a past part that holds the rest back is rewritten now, and nothing is changed for the sake of change | Doc 70, section 0.1 (the owner's words) | 2026-12-03 |

**Of these, two are in `GOALS.md`:** the eight rules (the row of 2026-11-24) and, since 2027-01-01, the rule on lines of
several steps with its one exception. The others, and the sandbox rule of section 2, stand in the documents named.

### 3.2 Plans in force

| Plan | State | Where it is built |
|---|---|---|
| **Doc 42, the playable hour.** Approved 2026-11-23; its scope is frozen. | By its own table: 41 or 42 rows built and 30 planned, of 73 or 75 (two counts of it differ by two rows). | The working line |
| **Doc 48, Maren refined.** Approved 2026-11-25. It is step 1m of doc 42. | 12 of 25 rows built, by doc 42's table. Its log is `48_build_log.md`. | The working line |
| **Doc 76a, the deal card's step 1.** Approved 2026-12-06. | All seven built (f875 to f879, f900, f901), with amendment A1 of 2026-12-07, and merged into main on 2026-12-08. | main (from claude/sale-fixes) |
| **The two coin loops.** Approved 2026-12-21 and 2026-12-25; the owner's rulings are in GOALS.md's table. The plan is outside git: `meravia-evidence/2026-12-21_expedition_fixes/COIN_LOOPS_PLAN.md`. | All built: f970 to f975, and f1232 (the plan calls it f1060). Left open: gear from a shop's shelf and epic work sell as they did. | main (from claude/coin-loops-main) |
| **"Which one", answered.** Approved 2027-01-01, with the owner's word that a line which does something else is done and nothing is said of the question. The plan is outside git: `meravia-evidence/2027-01-01_which_one/PLAN.md`. | Built: f1235. Left asking as before, with no answer kept: a thing used in a fight, contract goods handed in, a sale by a # command. | main (from claude/which-one) |
| **The rewrite of the engine.** Under way `[owner, 2026-12-02]`: it is the method of holds and of freeing holds, built so far as trial 62 (c210), behind a switch that ships off. Its gate is not passed. | Doc 72 governs. B1 (c267) implements read-only item lookup for a named character. B2 (c268) provides declared results and actor-owned narrator facts. The B3 (c269) candidate exercises all five routes together with the c270/c273 receiving and meal-choice release. The first commands to use the new receipts are scheduled for B5. Docs 70 and 71 are the survey, doc 67 the direction, and docs 72a, 72b, 72c and 73 the rehearsals. | `main` |

**Approved and never built:** doc 39, one reader (approved 2026-11-22).

**Not settled:** whether feature work on the working line pauses while the engine's handlers are moved (doc 70,
decision 7).

### 3.3 What waits on the owner

| What | Where |
|---|---|
| The owner approved B1 and B2 on 2026-12-08, including B2's receipt decisions D2 and D3. Each later build still needs approval by name and the rulings it depends on. The open questions include which of the 45 Codex features that run for every player are struck and what happens to their switches. Section 11.1 records nineteen earlier rulings. | Doc 72, section 11.3 |
| Nine, eleven and eight questions on the proposals they belong to. Most lose their subject if doc 70 is taken. | Docs 67 (section 18), 68 (section 9), 69 (section 10) |
| Combat on the one ruling: written, not yet read by the owner | Doc 43 |
| Play first: a draft with questions | Doc 35 (main checkout only) |
| Phone play: "none of this will be built until later" `[owner, 2026-11-24]` | Doc 44 |

## 4. What to read for which task

Read this page, then `GOALS.md` (the pillars, "How it is built", "Checking a change"), then:

| If the task touches | Open first | Then |
|---|---|---|
| What is being built on the working line | Doc 42 | Doc 48 and its build log |
| The rewrite of the engine | Doc 72 (the plan) | Docs 70 and 71 (its evidence), doc 67 (the direction), doc 64 (how it got here) |
| The turn, operations, saving, rollback | Doc 70 section 3.1 and survey S01 | Docs 20 and 27, both built |
| Reading the typed line | Doc 70 section 3.7 and survey S02 | Doc 39 (approved, unbuilt), doc 63 |
| Things, packs, coin, trade | Doc 70 section 3.3 and survey S03 | Doc 38 (one purse, built), doc 05 |
| The page, the turn's record, the recordings | Doc 70 sections 3.4 to 3.6 and survey S06 | Docs 40 and 37 |
| Improvised acts, rulings, what the world answers | Doc 70 section 3.8 and survey S05 | Docs 02, 14, 19 |
| Fights, and lasting facts on a person or thing | Doc 70 section 3.9 and survey S04 | Doc 34 (built), doc 43 (a proposal) |
| Several players | Doc 45 section 2 | Survey S07 |
| Model calls, the budget, time on the card | Survey S10 | Doc 36 |
| People, speech, Maren | Doc 48 | Docs 28 and 09 |
| The narrator and pre-written lines | Docs 40 and 37 | Docs 09, 36, 24 |
| Tests, the suite, the recordings | Doc 27 | Surveys S06 and S08; the `rebless` skill |
| What Codex built in its sandbox, and which of it runs for every player | Doc 71 | Doc 64, docs 49 to 61 |
| A measurement or a live run | `docs/measure/` (332 files) | `docs/play/` (blind plays) |

The surveys S01 to S10 are in `docs/design/70_engine_map/`. They describe the trial branch on 2026-12-03.

## 5. Every design document and its state

**States.** *in force*: approved and being built, or a standing rule or requirement. *approved, unbuilt*. *part built*. *built*.
*built, off*: built behind a switch that ships off. *superseded*: replaced, by the document named. *proposal*: not
approved. *report*: a survey, audit, review, brief or log, with nothing in it to build. *unclear*: the documents do
not say.

**Tree.** W: on the working line and the trial branch. T: on the trial branch only. M: in the main checkout only, in
no branch.

| Doc | What it is | State | Note | Tree |
|---|---|---|---|---|
| 01 | Review of the situation, quest, arc and event modules | report | Its recommendations went into doc 14 | W |
| 02 | One ruling for improvised acts everywhere | part built | Built outside fights (doc 14); not in fights | W |
| 03 | Two bugs with repro tests | built | f559, f569 | W |
| 04 | Performance patch | built | f558 | W |
| 05 | World objects: parts of places, things as entities | part built | Steps 1, 2 and 6 built; 3, 4, 5 and 7 not | W |
| 06 | Time when players split up | superseded | In part, by doc 17; doc 45 reopens it | W |
| 07 | How other games handled shared time | report | | W |
| 08 | Multiplayer implementation plan | superseded | In part, by docs 17 and 45; its first milestone is built | W |
| 09 | Prose and dialogue: recommendations A, B, C | part built | A measured, with mixed results; parts of B built under docs 28, 36 and 40; C open | W |
| 09a | Exemplar pools for the narrator | built | f583 | W |
| 10 | Testing the way people play | unclear | In the order agreed 2026-11-10 (ROADMAP); no build found | W |
| 11 | A "send a report" button | unclear | In the order agreed 2026-11-10 (ROADMAP); no build found | W |
| 12 | Survey for the foundations work | report | | W |
| 13 | Foundations design | built | f578 to f581 under its own numbers; the rest as f589, f590 and doc 20's f628 to f641 | W |
| 14 | Phase 2 plan: improvised acts outside fights | built | f589 to f603. Its "nothing built" line is stale | W |
| 15 | Survey for phase 2 | report | | W |
| 16 | How a situation's end is read | built | f598 | W |
| 17 | Multiplayer survey and plan | superseded | In part, by doc 45; its first milestone is built | W |
| 18 | Class fixes plan | built | f615 to f622; its part D became doc 19 | W |
| 19 | Feats of the body | part built | f623 to f627 are built and called by nothing: "leave it for now" `[owner, 2026-11-14]` | W |
| 20 | Phase 3 plan: turn context, actor context, world tables | built | f628 to f641 | W |
| 21 | Play faults plan | part built | Groups A to D and F built; E moved to doc 40; G and H waiting | W |
| 22 | People met on the road | built | f710 | W |
| 23 | What the world does after a walk | built | f711 | W |
| 24, 24b, 24c | Every pre-written line in a human author's voice | built | f712 | W |
| 25 | Companion speech, a partial turn's line, a camp | built | f713 to f716 | W |
| 26 | Review of the approach; ten infrastructure changes | report | Changes 1 to 5 became doc 27; no plan was found for 6 to 10 | W |
| 27 | Infrastructure plan | built | f717 to f722. Its "nothing below is built" line is stale | W |
| 28 | Phase 4 plan: speech, then combat | part built | f723 to f729 built; A6 closed as failed; its combat part replaced by doc 43 | W |
| 29 | One reader plan | superseded | By doc 39 (doc 41 says to mark it so). Kept out of git by an ignore rule | M |
| 30 | Engaging talk | report | "A thinking paper"; it builds nothing. Kept out of git by an ignore rule | M |
| 31 | No with yes | proposal | "Nothing is built until the owner approves." Kept out of git by an ignore rule | M |
| 32 | Code audit: 584 findings | report | | W |
| 33 | Audit fix plan: 341 features in 22 phases | part built | Phases 1, 2, 3 and 6 built, and SHIPPING-15's launcher flag (f906). The rest is not approved and rests on plans since replaced. SUITE-1's output-folder part is built as f932 (approved by the owner 2026-12-21), the rest of SUITE-1 not approved. SUITE-6 is built in part as f908 (the longest tests first, and no `-j 4` in the instructions; the width is f791's), approved by the owner 2026-12-10; its `--no-record` for the GitHub run is built as f1230, approved by the owner 2026-12-31 | W |
| 34 | One fall step for deaths in a fight | built | f768 to f774 | W |
| 35 | Play first: putting fun into how the game is built | superseded | By doc 42, which says it replaces it. A draft of 2026-11-21, never approved | M |
| 36 | Narration as plain text | part built | One of three features; its switch ships off | W |
| 37 | Prose the engine backs | part built | Three of six features; f798 was never built | W |
| 38 | One purse: every coin through one function | built | f802 to f806 | W |
| 39 | One reader of the typed line | approved, unbuilt | Approved 2026-11-22 | W |
| 40 | What the turn did: one record for the narrator | part built | Step 0 built (f806); step 1 counts only (f1190 to f1226: the game's own model reads each passage beside the turn, and logs/story_check.jsonl says what was told as done and not recorded; nothing is sent back; on the held-out set 109 of 122 false claims caught, every kind 83% or more, and 6 of 352 true passages flagged, 31 December; f1227 logs a thing the player is told to have on them that the record does not list, a kind and a score of its own: 20 of 26 caught at the first reading and 23 after the changes that followed, nearly all of them made cases, and 0 of 225 true ones flagged); the rest of step 1 and steps 2 to 6 not recorded as built | W |
| 41 | Audit of the plans against each other | report | "Plans are being written faster than they are closed" | W |
| 42 | The playable hour | **in force** | Approved 2026-11-23; scope frozen | W |
| 42 gate | Report on doc 42's phase 1 gate | report | Written 2026-11-24 | M |
| 43 | Combat on the one ruling | proposal | Not yet read by the owner | W |
| 44 | Phone play from a paired browser | proposal | Planning only; "until later". Apart from this plan, and at the owner's request of 2026-12-23, f961 lets the owner's own phone play the main game over a private address while the PC hosts it (tools/play_travel.py, ui/gui/travel.py); played since 2026-12-24 from its own branch, on main since 2027-01-01 | T |
| 44a | Handing a character between PC and phone | part built | c137–c140 support home Wi-Fi play. c141 adds portrait reading, touch combat inspection and the desktop gameplay panes through Character information; c296 makes a map tap select, shows full shop details and puts carried gear first on the phone. A physical handset trial is pending. | T |
| 45 | Multiplayer revised | **in force** | Its eight rules bind every feature; its staged work is unbuilt | W |
| 46 | What six blind plays found | report | The rows the owner approved are doc 42's H rows | W |
| 47 | Brief for the Maren design | report | Doc 48 followed it | W |
| 48 | Maren refined | **in force** | Approved 2026-11-25 | W |
| 48 log | Build log of doc 48 | report | Kept by the session that builds it | W |
| 49 | 200 starting gifts as twelve shared rules | part built | Tests exist for 5 of 12 groups | T |
| 50 | The narrator answers the player's question | proposal | Its trial (c125, c126) was built, stayed off, and is out again with f1151 (Stage 0) | T |
| 51 | From a player's intent to a playable scene | proposal | Its first steps (c125) are out again with f1151 (Stage 0) | T |
| 52 | From a resolved action to the page | proposal | Its feature c127 was not found | T |
| 53 | A narrator for the whole game | proposal | | T |
| 54 | Game master build plan (agreements) | proposal | A review of it is `54_game_master_build_review.md` | T |
| 55 | Open-ended actions | proposal | "Not built as designed" (doc 64) | T |
| 56 | Persistent physical results | proposal | "Not built as designed" (doc 64) | T |
| 57 | The dungeon master | part built | c159, c160; out again: c155 and c156 with f1030, the investigation (c157, c158, c161 to c164) with f1150 (Stage 0) | T |
| 58 | One game master plan | part built | Its first increment only, c169; its tools (c165 to c167) are out since f963, and c168 keeps only its guard | T |
| 59 | Deeds and earned rewards | part built | c175 to c193 in part; out again: c183 with f1085, the trainer (c192, c193) with f963, the purchase trials (c176, c182, c185, c186, c188, c194 to c197) with f1086, whose thing and whose pack it is (c187, c189, c190) with f1151, the question that confirmed an improvised effect (c181) with f1174 (Stage 0) | T |
| 60 | Shared consequences in play | part built | Its trial builds are out: c199 with f1049 and c198 with f1050 (Stage 0 cuts 7 and 8). A review of it is `60_shared_consequences_review.md` | T |
| 61 | Action contract build plan | superseded | Built as c208 and c209, off. Failed live, 0 of 109 (doc 64); removed by f962 (Stage 0 cut 1, 2026-12-24) | T |
| 62, 62a | Conditions and triggers: a bounded trial, and its brief for Codex | proposal | Revised 2026-12-01. Trial 62 (c210) was built from it | T |
| 63 | Lines of several actions | **in force** | A requirement; nothing is built from it | T |
| 64 | Handoff: where the rewrite stands | report | 2026-12-02 | T |
| 65 | Research on infrastructure for holds | report | Its recommendation moved into doc 67 | T |
| 66 | Things taken and made | proposal | | T |
| 66a | Build plan for a kept bit of the place | superseded | By doc 68, itself a proposal | T |
| 67 | The engine proposal | proposal | The direction; doc 70 says where it must change | T |
| 68 | Step 1: things held one way | proposal | Fitted to the trial branch; doc 70 absorbs most of it | T |
| 69 | Step 2: the result first | proposal | Fitted to the trial branch; doc 70 absorbs most of it | T |
| 70 | The engine we have against the engine we want | proposal | The map of what exists; its plan is carried into doc 72 | T |
| 71 | What the trial branch adds, feature by feature | report | Evidence for the choice of tree. The owner chose the trial branch on 2026-12-03, on condition of a run of its whole suite on a scratch copy. That run passed 941 of 948 test files, with each of the seven failures explained (`72_engine_plan/SUITE.md`), and the owner then said the tree is final. Five of those failures stood on the branch itself; f871 mended them on 2026-12-04, and the whole suite then passed on the branch, 948 of 948. Which of its 45 features are struck is still open. Its questions are gathered in doc 72 | T |
| 72 | The engine plan: seven commitments, each tied to the code it grows from | part built | **The one document a builder is handed.** Third draft, 2026-12-03, with the owner's rulings of 2026-12-04 (its 8.15) and the corrections of a blind evaluation, a review and a review handoff of that day. It holds builds B1 to B5 with every amendment applied (its section 4), the fences and the tool (5), stage 0 (6), the order of work (7), stage 4a as run in a scratch copy (8), the interface to stage 4b (9), and one list of what waits on the owner, each with what a player would see either way (11.3). Its section 0 says where to start and what is ready. Nineteen decisions of the owner's are recorded in its 11.1. B1 (c267), B2 (c268) and B3 (c269 with c270/c273) are on `main` at `0d45291`. B4 (c307), built on `codex/doc72-b4-binding`, binds a named lot or returns B3’s choice refusal using that step’s own words. B5 supplies the first ordinary caller after B4 lands, Stage 0 and the c272 receipt work (§4.6); c272 integrated (2026-12-21) in `receipt_facts_c272_test`: gate 1 met and pinned in `test_sayless_fact_named_once`; gate 2 met under the standalone rule (a deal reads the same alone and beside an unrelated shown receipt) and pinned in `test_shop_receipts_agree`, the owner ruled on 2026-12-21 that this rule stands. B6, the read-only tool `tools/holds_report.py`, is built as f922 (test `holds_report_f922_test`). The owner's binder picks 2, 3, 4, 5 and 9 of 2026-12-13 are built as f927 to f930. Stage 0 cut 1 is built as f962 (2026-12-24): the action-contract pilot (c208, c209) is out, and a campaign begun in it is refused (test `trial_save_refused_962_test`). The trial marker cut is built as f983 (2026-12-25): `_material_object`, the block that set it and `scenes/object_inspection.py` are out, so B5 no longer waits on the marker (test `gone_937_test`). The placement trial's cut is built as f984 (2026-12-25): the switched-off part of c201 is out, and a save made in it opens as an ordinary game (test `placement_save_984_test`). The deed-first and prepared-offer cut is built as f985 (2026-12-25): c204 to c206 are out, and a save made in them opens as an ordinary game (test `deed_save_985_test`). The compound routing cut is built as f1028 (2026-12-25): the switched-off part of c170 is out, and a question it saved is read as a plain one (test `stale_question_936_test`). The lodging and spoken-commitment cut is built as f1030 (2026-12-25): c154 to c156 and c191 are out, and a save made in them opens as an ordinary game (test `agreement_save_1030_test`). The declaration and support cut is built as f1049 (2026-12-26): c199 and c200 are out, and a save made in them opens as an ordinary game (test `declaration_save_1049_test`). The shared road cut is built as f1050: c198 and its support acts are out, and a character a trial save left at a bank wakes where the off-map rule sends them (test `road_save_1050_test`). The journeys cut is built as f1085: the trial readers of travel lines and the passage opened by a ruling (c183) are out, with the route policy only they read (c186); travel is the ordinary reader's (test `journey_save_1085_test`). The research tools' cut is built as f963: c124, c165 to c168, c192, c193 and c203, which the game never calls, are out; c168's guard in `llm/runtime.py attach` stays. The market cut is built as f1086: the typed purchase, bound button and purchase authority trials (c128 to c132, c147, c148, c176, c182, c185, c186, c188, c194 to c197) are out with the readers only they called, and a save made in them opens as an ordinary game (test `market_save_1086_test`). Stage 0 ends with the investigation trial (f1150), the small switches (f1151), the question that confirmed an improvised effect (f1174) and the settings the trials left in `data/` (f1175, 2026-12-30), so B5 no longer waits on it. B5 is built as f1176 (2026-12-30): `drop` binds and moves through `engine/holding.py`, and `discard` hands its choice to it (test `drop_moved_1176_test`). Stage 4a is part built, as the owner cut it on 2026-12-31 (doc 72, 11.1): f1177 (2027-01-01) moves `pick_up` through `holding.move`, by the count said (test `pick_up_moved_1177_test`), and f1178 keeps the part of the place a thing lies at and tells the narrator, the people there and the rulings on acts (test `where_it_lies_1178_test`). "It" and "them", ranking loose things with piles, and asking between two parts wait for Codex's report on how the player's meaning reaches the engine; positions, part states and the placing are held. | T |
| 72a | Build B1: one way to reduce a word, one list, one resolver | proposal | The first build of doc 72, cut out and frozen. Checked to the owner's bar on 2026-12-03: four fact checks, then a fresh reader with no must-fix. Eighteen numbered amendments stand in its `CHECKS.md`; the owner confirmed one of them on 2026-12-03 (A21: a reference carries its owner and its place). Its pseudocode was run in a scratch copy the same day, and each block ran as written on the cases played (doc 72b's `RUN.md`). The owner approved B1 on 2026-12-08, and c267 implements it. This document records the rehearsal. **Evidence now:** doc 72, section 4.2, holds B1 with the amendments applied, and governs | T |
| 72b | Builds B2 to B5, amended: what passes between them | proposal | The amendment a builder review of 2026-12-03 asked for. It replaces doc 72's sections 3.3 to 3.6. Checked to the owner's bar on 2026-12-03: for each of the four builds a fact check with no false statement, then a blind reader with no must-fix. Every verdict was "buildable with small fixes"; fifty-two numbered amendments stand in its `CHECKS.md`, twelve of them from a second builder review that found eight faults the checks had passed. Its pseudocode was then run in a scratch copy against the game's real functions (`RUN.md` in its folder): each block the scripts played ran as written, two differences in `drop` were found that it had not named, and twenty-four of the project's own tests that it makes claims about were run on the scratch build, where the claims held but for one sentence. Frozen. Not approved: it waits on the owner. **Evidence now:** doc 72, sections 4.3 to 4.6, hold B2 to B5 with the amendments applied, and govern | T |
| 72c | The build sheet for B1 to B5 | proposal | One current hand-off for a builder, asked for by the second builder review: the records and functions as they stand with every amendment in, what each pair of stores promises, what each build must do, the owner's decisions made and open, and three turns written out. It adds no decision. **Replaced** by doc 72, section 4 | T |
| 73 | Stage 4: the first unfamiliar action. A staff through the doors' handles | proposal | **Replaced** by doc 72, sections 8 and 9, which govern; three of this draft's rules are superseded there (its rule for reach, its two forms made one, and every shut part stopping the way behind it). Its folder's `RUN.md`, `RUN_CODE.md` and `SUITE.md` are doc 72's evidence and are current. What follows describes the draft. A third draft of 2026-12-03 for the case the owner gave that day. It is the first of two milestones: the engine's half with a correct ruling supplied (4a). The ordinary player's milestone (4b) needs a check of intent that is not designed, and the owner holds the new placing back from live play until then. Doors have two sides. Its design was typed into a scratch copy and played before it was written: a walk-through with two characters, one doorway with a second entrance, and nineteen edge cases (`RUN.md`, with the code in `RUN_CODE.md`). The project's suite was run on that copy: 924 of 948 pass, against 930 on the earlier builds alone; the six that differ are traced (`SUITE.md`). Decisions in it are the owner's. Not read by a fresh reader, not frozen, not approved | T |
| 75 | Shop clicks: a Sell click sells its own row, and a stale Sell or Buy click is refused | built | Approved 2026-12-06, from Codex's investigation c247: f872, f873, f874 | T |
| 76 | The deal card: a typed trade settles on a card in the shop pane | part built | The direction and its section 9 decided by the owner on 2026-12-06; built step by step, each step planned first. Step 1 (doc 76a) built | T |
| 76a | The deal card, step 1: f875 to f879, f900 and f901 | built | Approved 2026-12-06 after three plan reviews and four fact checks; amendment A1 approved 2026-12-07; f875 to f879, f900, f901 built on claude/sale-fixes and merged into main on 2026-12-08 | T |
| 77 | Fixing the engine faults the correct-input test found (c248) | part built | One section per fault, each approved by the owner before its build. On main: f880 to f882, f885 and f887; and f884, f886 and f889 to f893, carried over in step 9 of the build roadmap (the owner, 2026-12-24). f881 and f884 are on since f1048 (measured 2026-12-26); f886 ships behind a key that is off. f888 and f894 to f897 do not land (the owner, 2027-01-01); their cases are in `meravia-evidence/2027-01-01_branch_sweep/`, for the foundation check. Next: a torch that gives light (Q28), then fault 7 | T |
| 85 | Fourteen changes from the review of Codex's two versions (Expedition and Traveler) | built | Approved by the owner on 2026-12-25, as one branch: f986 to f999, and f1029 for doc 42's row 1b; merged into main the same day, on the owner's yes | T |
| 84 | Fixing the bugs of the owner's phone-trial play of 2026-12-10 | built | Approved 2026-12-10, D1 to D3 (D4 not taken); f909 to f920, brought onto main's code on 2026-12-29 at the owner's word ("yes begin 2 to 4"). f1062 corrects f914, f1063 limits f917 to owned animals (D6), and f1064 mends what the review of the merge found. The live replay was never run | W |
| README | Index of the first eleven documents | report | Stale: it lists 11 of the 75 on this branch | W |
| ROADMAP | Order of work agreed 2026-11-10 | part built | Stale: it stops at doc 20 (doc 41) and lists as future what is built (doc 64) | W |
| meravia_review | First review of the repository | report | Doc 01 corrects parts of it | W |
| 86 | The townspeople's voices: today's call decides a reply, a second call writes its words and movement | built | Approved by the owner on 2026-12-25, with three rules changed for townspeople: no written accent, no repeat penalty, a second call. f1032 to f1035, on; f1051 shows them in the speech card, as Maren's lines are (the owner, 2026-12-26); the switch is data/rules/voiced.yaml `enabled`. More feedback is to come from the owner; a reply waits about 2.5 seconds longer | T |
| 87 | Maren, a mentor worth missing: a voice and words of her own, a day told from a table, what she notices, a keepsake and a letter; finishes doc 48 | built | Asked for by the owner on 2026-12-26 ("on maximum effort"); f1054 to f1059, on main on the owner's yes of 2026-12-27 ("these are much better. Push to main and i'll play with this maren then come back with feedback"), the recordings stamped again with it. Waits on that feedback. Not scored blind since her words were written by hand; choices 3, 5 and 7 of its section 4 went in as built without being put to the owner one by one. Its section 8 (f1090 to f1189: after the troll nothing is set) was built on claude/project-thread-xj5ios on the owner's yes of 2026-12-29, two whole days were read by the owner, and it is on main on their yes of 2026-12-30 ("yes merge and push it"). Next, on a branch of its own: what she says first without the lines written for it, toward the owner's goal of none | T |
| 88 | The answer door: a question with its answers printed is answered in the player's own words, and what is read as spending coin, days or rolls, or as a fight, waits for a yes | part built | Approved by the owner on 2027-01-01 ("Yes, door first", "Yes, build it"). f1237: the watch, the reforged item and the Executioner. The other questions are each their own yes | T |

What each row rests on (the line quoted from the document, what later documents say, the commits found) is in
`docs/design/00_start_here/D1.md`, `D2.md` and `D3.md`. The page was then checked once against the documents
themselves, about 130 claims: 4 were wrong and 22 close, and all are corrected here (`FC_front.md`, same folder).

## 6. What not to trust

- **`ROADMAP.md` and `README.md` in this folder.** Both are stale.
- **A document's opening line that says nothing is built.** Docs 14, 27 and 33 each open with one, and all three are
  built in whole or in part.
- **Line numbers in any document, and any count older than a week.** Search again.
- **Docs 68 and 69.** They lean on code the working line does not have (doc 70, section 1.2).
- **The unbuilt phases of doc 33.** They rest on plans that were replaced (doc 41).
- **A "built" in a Codex document** without its switch. Most of that work ships off; check the switch.
- **This page, where the test of section 7 does not look.** That test (f933) finds a missing row or a state outside the
  nine words, not a wrong state; only the rule in `CLAUDE.md` keeps a state true, and a rule can be forgotten.

## 7. How this page is kept true

A front page that nobody must keep true goes stale. The two before this one did. Three things hold it. Two are in
force on this branch, at the owner's word of 2026-12-03 ("Yes, add them"). The third is too, since f933.

1. **The same commit** `[in force on this branch]`. A commit that changes the state of a plan (approved, built, part
   built, superseded, dropped) changes its row in section 5, and section 3 if it is in force. `CLAUDE.md` says so
   under "How to work".
2. **A test that fails** `[in force on this branch: tools/sim/start_here_rows_f933_test.py, f933, 2026-12-21]`. One small test in `tools/sim` that fails when a file `docs/design/NN_*.md` has no
   row in section 5 (its number, the part before the first underscore, must appear in the first column), or when a
   row's state is not one of the nine words. It reads file names and this page only. It was not written
   when this page was: the session that wrote it changed no code. Both checks were run by hand on 2026-12-03 and passed.
3. **The entry files name it** `[in force on this branch]`. These three lines were added as written here:
   - In `CLAUDE.md`, before "Read GOALS.md before building": "**Read `docs/design/00_start_here.md` first**: where the
     work is, which plan is in force, what waits on the owner, and what to read for the task."
   - In `CLAUDE.md`, under "How to work": "A commit that changes the state of a plan changes its row in
     `docs/design/00_start_here.md` in the same commit."
   - In `AGENTS.md`, in its second paragraph: "Read `docs/design/00_start_here.md` before CLAUDE.md."

**Where this does not reach yet.** `CLAUDE.md` and `AGENTS.md` on the working line and on Codex's other branches are
unchanged. A session started there is not told to read this page, and will not find it.

**What it cannot do.** It tells a session what is current. It does not tell a session what the code does. For that the
bar in section 3.1 asks for a search each time.
