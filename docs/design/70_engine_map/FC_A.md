# Fact check A: docs/design/70_engine_map.md sections 0.4, 1, 2

Worktree: C:/Users/tstil/.codex/worktrees/meravia-trial-62/dnd_ai (HEAD 7a91655, codex/trial-62). Working line = play/faults (tip 61b06eb, one commit f867 past the merge base e3171af).
Opinion statements marked [mine] were not checked; facts inside them were.

| # | section | claim (short) | verdict | evidence |
|---|---|---|---|---|
| 1 | 0.4 (2) | "A step's result is whichever of 558 notes a handler printed" | RIGHT | `grep -rn --include=*.py "console\.note(" . --exclude-dir=tools --exclude-dir=.git --exclude-dir=docs` = 558 |
| 2 | 0.4 (2) | "about thirty finders that disagree" | RIGHT | S03 2.1 table lists about 30 finders; I read the table and the stemming rules (inventory._stem, objects._words, quests.plural, rstrip("s")) differ |
| 3 | 0.4 (2) | "A thing has three unlike records" | RIGHT | core/models.py:185 Item, :214 KeyItem, :321 Entity (object things); different fields and stores |
| 4 | 0.4 (2) | "sixteen trial readers sit beside the one that ships" | RIGHT (spot-checked) | 17 `interpret_action` sites (see row 28); the gates I checked (contract_pilot, DEED_FIRST/PREPARED_OFFER, COMPOUND_ROUTING, invoice_reader unimported) are off. I did not trace every one of the 16 |
| 5 | 0.4 (2) | "About a third of the trial branch is trial code behind switches that ship off" | WRONG | The doc's own sizes (3.10): about 13,800 (S02 says this sum has overlap) + about 4,000 = about 17,800 lines = 13% of 132,551. Even all code the trial branch added outside tools is 40,484 lines = 31%, and that is not all behind switches. 29,146 lines are in new files. No count gives "a third behind switches" |
| 6 | 0.4 (6) / 1.2 | working line lacks `console.action_result`, `operation.transfer`, `llm/passage_checks.py` | RIGHT | `git grep action_result play/faults -- '*.py'` none; `git cat-file -e play/faults:llm/passage_checks.py` fails; HEAD: operation.py:188 `def transfer`, ui/console.py:480 `def action_result` |
| 7 | 1.1 | Python outside tools, trial 132,551 lines | RIGHT | `git ls-files '*.py' \| grep -v '^tools/'` summed with wc -l = 132,551 (425 files) |
| 8 | 1.1 | Python outside tools, play/faults 94,283 | RIGHT | same method over `git ls-tree -r play/faults` (288 files) with wc -l = 94,283 (Python splitlines gives 94,364, 0.1%) |
| 9 | 1.1 | world.py 7,052 trial; 5,181 working line | RIGHT | `wc -l scenes/world.py` = 7052; `git show play/faults:scenes/world.py \| wc -l` = 5181 |
| 10 | 1.1 | commits since 2026-10-09: 909 | RIGHT | `git rev-list --count HEAD` and `git log --since=2026-10-09` = 909 (first commit is 2026-10-09) |
| 11 | 1.1 | commits that touched world.py: 225, "one in four" | RIGHT | `git log --since=2026-10-09 --no-merges --oneline -- scenes/world.py` = 225 (226 with merges); 225/909 = 24.8% |
| 12 | 1.1 | 166 commit subjects "read as a correction" | CLOSE | S08 pattern is truncated ("no longer\|again\|still\|wrongly\|twice\|fix\|never\|not ..."). Without "not": 165; with plain "not": 207. A keyword match, not a reading of each subject. Cannot reproduce 166 exactly |
| 13 | 1.1 | feature numbers with more than one commit: 47 of 379; c210 25, f545 15 | RIGHT | Python regex `^([fc]\d+)` on `git log --format=%s HEAD`: 379 numbers, 47 with >1, c210=25, f545=15 |
| 14 | 1.1 | scene class: 34 bases, 292 methods | RIGHT | ast over scenes/world.py: WorldScene has 34 bases and 292 FunctionDefs (class at :99) |
| 15 | 1.1 | 41 kinds of action | RIGHT | `grep -c '^    Action("' engine/actions.py` = 41 (also on play/faults) |
| 16 | 1.1 | 17 call sites ask a model to read the typed line; 1 shipped | RIGHT (spot-checked) | `generate("interpret_action"` / read_plan sites: compound_routing, placement_reading, world.py:4940, action_reading, choice_reader, contrast_reader, declaration_graph, deed_reading, invoice_reader x2, offer_selection x2, outcome_reader, preview_reader, route_policy_reader, support_axis, support_reader = 17. Only world.py:4940 is on the default path in the gates I read |
| 17 | 1.1 | 13 word-pattern intercepts before the reader; 28 repairs after it | CLOSE | 13 Intercept/_I entries and 28 Repair( declarations are exact (camp 1, exit 1, mentor 4, party 3, quirk 1, spell 1, trial 1, world 1; plan_repairs 13, world 11, listening 3, work 1). But "word-pattern" is too strong: party_turn (scenes/party_actions.py:97) gates on a HINTS word and then calls a model (`self.party_read` -> party_intent, S10 line 44). S02 itself marks others "UNDETERMINED" |
| 18 | 1.1 | switches in config.py: 35 trial, 10 working line | CLOSE | Count matches only if it means "assignments that read the environment": trial 35 (25 feature flags + THINK_TASKS, THINK_ROOM, NUM_CTX, NUM_THREAD, TEMP_ADD, REPEAT_ADD, BACKEND, LOG_MAX_MB, RECORD, SAMPLING_ARM), working line 10 (those last ten). The 10 on the working line are numbers and samplers, not on-off switches. On-off style flags: 25 vs 0. ACTION_CONTRACT_DISCOVERY defaults on (`!= "0"`). S08 says config.py was "NOT COVERED", and the doc gives no command |
| 19 | 1.1 | 18 on-off switches in data/rules that ship off | CLOSE | I confirmed 112 files and 48 false leaves, and the 18 keys exist off (arcs, combat, ferry_order, inventory x3, memory, needs, objects, reply x2, road x2, routines, voice, plus legendary_effects not opened). But 15 are booleans and 3 are string "off" modes (position_passage, journey_clock, observation_answers.mode); S08 calls the selection "my judgment (GUESSED)"; some (needs.enabled, decide_then_speak, attributed) are not trial code |
| 20 | 1.1 | stores a thing can be in: about 20 | RIGHT | S03 section 1 table has 22 rows (pack, gear, key items, stash, ground, object entities ...) |
| 21 | 1.1 | finders and word helpers for things: about 30 | RIGHT | S03 2.1 has about 30 rows (read) |
| 22 | 1.1 | 56 direct look-ups of a typed name in a store | CLOSE | I re-ran the S03 patterns: `(inv\|inventory)\.find` 27 + `.take(` 9 + equipment.find 4 + objects.find 4 + find_key 5 + carried_named 4 + ware_asked 3 = 56. They are look-ups in the pack, worn gear and carried objects only (S03 section 4 title), with some overlap (carried_named wraps objects.find); other stores are not in the count |
| 23 | 1.1 | places that move, make or destroy a thing: about 45 | RIGHT | S03 section 3 table has 51 rows incl. header lines (about 45 places) |
| 24 | 1.1 | call sites: console.note 558, action_result 84, console.ledger 61 | RIGHT | `console\.note\(` 558, `console\.action_result\(` 84, `console\.ledger\(` 61 (outside tools, docs, .git) |
| 25 | 1.1 | 24 kinds of row; 62 calls that write one | RIGHT | engine/ledger.py KINDS has 24 entries; `ledger\.add\(` outside tools = 62 |
| 26 | 1.1 | homes of a lasting fact: about 11 | NOT CHECKABLE | S04 says "about eleven" in prose; its section 1 has 8 groups (A-H). The grouping is a judgment |
| 27 | 1.1 | 63 model task names; 150 call sites | RIGHT | ast walk of generate/fresh with a literal first argument outside tools: 149 calls, 63 names; plus world.py:4940 `read_plan("interpret_action"...)` = 150 |
| 28 | 1.1 | self.player in scenes/: 792 | RIGHT | `grep -rno "self\.player\b" scenes` = 792 occurrences (755 lines) |
| 29 | 1.1 | test files 948; lines 170,314; 3 kept recordings | CLOSE | 948 `*_test.py` files; but 170,314 lines is all 966 .py files in tools/sim (`cat tools/sim/*.py`); the 948 test files alone are 167,514. data/replay/sessions has 3 (stub_fight, stub_party, stub_short) |
| 30 | 1.2 | trial left the working line on 2026-11-27, is 80 commits ahead | RIGHT | merge-base e3171af, committed 2026-11-27 01:20; `git rev-list --count play/faults..HEAD` = 80. (play/faults has since gained 1 commit, f867, so the trial is also 1 behind) |
| 31 | 1.2 | 53 documents, 25 c210, 1 c171, 1 "pin the c172-c209 sandbox" | RIGHT | by subject: 53 `docs:`, 25 `c210:`, 1 `c171:`, 1 `chore: pin the c172-c209 sandbox for the doc 62 comparison` |
| 32 | 1.2 | `main` is older than both and is not the base | CLOSE | main is not an ancestor of either (merge-base f752d1f); it is 126 behind play/faults, but has 8 commits of its own (7 PR merge commits and docs 16fbd7d dated 2026-11-27 01:22, after the split). "Older" holds for its base, not its tip |
| 33 | 1.2 | trial adds 40,481 lines outside tools, 270 files, 137 new | CLOSE | `git diff --numstat play/faults HEAD -- '*.py' ':!tools'`: +40,484 insertions (-2,297), 272 files, 137 added (matches). The 3 lines and 2 files are the two docs/measure/62_trial/scripts/*.py. The doc says "adds 40,481"; net growth is 38,187 |
| 34 | 1.2 | outcome_prose.py, interpreter_context.py, compound_turn.py, passage_checks.py absent from the working line | RIGHT | `git cat-file -e play/faults:<path>` fails for all four; present on HEAD |
| 35 | 1.2 | "three of the four readers of a `failed` row" are in those files | RIGHT | `"failed"` kind read at engine/outcome_prose.py:129, engine/interpreter_context.py:127, scenes/compound_turn.py:48; the fourth is engine/act.py:24 EARLIER_KINDS. (Other readers, e.g. engine/failures.py, were not searched) |
| 36 | 1.2 | working line lacks a scene per character (guests), receipts of inputs, the road need of c210 | RIGHT | `git grep -i guest play/faults -- '*.py'` none; engine/session.py:85/140 `_guests` and actor.py:391 `for_guest` on HEAD; `receipt` absent from play/faults non-tools code; `condition_needs`/`road_rescue` absent |
| 37 | 1.3 | doc 39 (one reader) approved 2026-11-22; nothing built | RIGHT (as the docs say) | doc 39 header: approved 2026-11-22. Doc 65 line 47 "None of it is built"; doc 42 line 100 "nothing of doc 39 is built" (written 2026-11-23). Not re-verified in code beyond finding no reader key |
| 38 | 1.3 | doc 40 approved 2026-11-22; step 0 built, 1 to 6 not recorded as built | RIGHT | doc 40 header "Approved: the owner on 2026-11-22"; step 0 = f806, commit 688d21d "f806: the purse check reads what came and what left"; no commit for steps 1-6 found |
| 39 | 1.3 | doc 26 items 6 to 10 "were never planned" | CLOSE | S09 itself says only "status not stated" and "NOT CHECKED whether built". Doc 33 plans related features (CONTRACTS-17 declares a call's schema once, STARTUP_DATA-3, per doc 33 lines 96-99, 772, 885). Safe wording: "no plan was made for them in docs 27, 32 or 41" |
| 40 | 1.3 | an open act lands in a closed list: trial 62, switch off | RIGHT | data/rules/road.yaml:10 `condition_needs: false  # (c210) Trial campaigns ...` |
| 41 | 1.3 | one-player assumption "Named in" docs 12, 26, 32, 61, 64, 65 | CLOSE | doc 12 (self.player counts, rebinding), 26 (item 9, line 201), 64, 65 confirmed. Doc 32 main file has no mention; only its findings files under 32_code_audit/ do, and S09 reaches it "via doc 33". Doc 61 lists per-character authority as a design constraint (line 23), not as the fault |
| 42 | 1.3 | one-player fix "Part built (f630 to f633, the ratchets)" | RIGHT | commits f630 to f633 exist (e2a25d4, 4f8c937, 9c3e46b, c7b1bde); doc 32 line 123 and actor_632_test fence |
| 43 | 1.3 | other named-in lists, rows 1 to 4 (read several times; narrator; by hand; open act) | RIGHT (spot-checked) | doc 26 2.1/2.3, doc 32 3.2D (line 136), doc 33 CONTRACTS-17, doc 39, doc 41 high 1 (line 28), doc 01 line 28 (closed vocabulary) found; I did not read each of the 25 citations |
| 44 | 1.3 | doc 41 on 2026-11-22: "Plans are being written faster than they are closed." | RIGHT | doc 41 line 176, header dated 2026-11-22; words exact |
| 45 | 1.3 | doc 33 planned 341 features in 22 phases; four phases built | RIGHT | doc 33 lines 12, 16; "as built" sections for phases 1, 2, 3 and 6 (lines 138, 182, 236); doc 41 "no approval past its phases 1, 2, 3 and 6" |
| 46 | 1.3 | doc 26 on 2026-11-17: replacing the scene class "high risk for little gain"; file 4,450 lines | RIGHT | doc 26 line 130 (section 3, "what is sound") has the words; line 42 gives 4,450 lines; doc written 2026-11-17 |
| 47 | 1.3 | two weeks later 5,181 lines on working line, 7,052 on trial | RIGHT | see row 9 |
| 48 | 2 | commitment 1: "56 look-ups, each with its own finder" | WRONG | the 56 are call sites of 7 patterns (inventory.find, take, equipment.find, objects.find, find_key, carried_named, ware_asked); not 56 finders |
| 49 | 2 | forerunner: act's targets by code, `engine/targets.py` | RIGHT | engine/targets.py `targets_for` (:66); engine/act.py:770 and :1016 call it |
| 50 | 2 | about 30 finders, four plural rules; forerunners `objects.same_thing`, `inventory._stem` | RIGHT | objects.py:60, inventory.py:76 exist; S03 2.2 table shows _stem, quests.plural, typed_trade._plural, rstrip("s"), objects._words, locks.words and others (derived by hand in S03, nothing run) |
| 51 | 2 | about 45 places move a thing; many write no row | RIGHT | S03 section 3 table: many rows "none" in the ledger column |
| 52 | 2 | forerunners `purse.move` for coin (40 call sites) | RIGHT | `purse\.move\(` outside tools = 40; def at engine/purse.py:130 |
| 53 | 2 | forerunner `to_pack` into a pack (30 call sites) | CLOSE | `to_pack\(` outside tools, minus the def = 28 (S03 says 30). Within 7% |
| 54 | 2 | commitment 4: 558 notes; `console.action_result` 84 call sites, trial branch only | RIGHT | rows 1, 24, 6 |
| 55 | 2 | commitment 5: about 11 homes, three id schemes for one hire | CLOSE | three schemes confirmed: "ally_<id>" (engine/party.py:307-309), "hire:<id>" (engine/entities.py:70-73), the bare party member id. "About 11 homes": see row 26 |
| 56 | 2 | forerunner `truth._present_people`; registry of entities | RIGHT | engine/truth.py:308; core/models.py:321 Entity |
| 57 | 2 | commitment 6: 41 kinds, 292 methods; forerunner act.py "validate, ask outside, resolve" | RIGHT | engine/act.py:463 `validate`, :288 `ask` (docstring: asked before the transaction, budget.yaml asked_outside), :1104 `resolve` |
| 58 | 2 | commitment 7: 792 uses of `self.player`; forerunners actor context f631-f633, `player_of` | RIGHT | row 28, row 42; scenes/world.py:230 `def player_of` |
| 59 | 2 | doc 67 designed a new operation `operation(rule, ...)`, a store for holds, a list of what a character can do | RIGHT | doc 67 5.4 line 897 `operation(rule, actor, ids, terms, prepared)`; section 3 "The list of what a character can do"; 1.2/1.3 holds and effects |
| 60 | 2 | doc 67's list "grows out of `targets.targets_for`, which already builds one for every improvised act" | RIGHT | act.act() (engine/act.py:770) and take_up (:1016) both call targets_for |

## WRONG and CLOSE claims, and what the document should say

WRONG
- 0.4 (2) "About a third of the trial branch is trial code behind switches that ship off". The document's own sizes come to about 17,800 lines (13% of 132,551), with overlap. Say "about 17,800 lines, about 13% of the branch, by file size" or drop the fraction.
- 2, commitment 1 "56 look-ups, each with its own finder". Say "56 call sites of seven finder calls".

CLOSE
- 1.1 "166" corrections: it is a keyword match on subjects; 165 without "not", 207 with it. Say "about 165 subjects that match a list of correction words".
- 1.1 "13; 28": exact counts, but not all 13 intercepts are word patterns only; party_turn calls a model after a word gate.
- 1.1 "35; 10" switches in config.py: they are environment-read settings. Trial has 25 feature flags (none on the working line) plus 10 knobs both lines have; one flag (ACTION_CONTRACT_DISCOVERY) defaults on.
- 1.1 "18" data switches: 15 booleans plus 3 three-state "off" strings, hand-selected; some are not trial code.
- 1.1 "56 look-ups": pack, gear and carried-object look-ups only.
- 1.1 "948; 170,314": 170,314 is every .py in tools/sim (966 files); the 948 test files are 167,514 lines.
- 1.1 / 2 "about 11 homes": the survey lists 8 groups; not checkable.
- 1.2 "main is older than both": main has 7 merge commits and 1 docs commit the working line lacks; it is 126 commits behind play/faults.
- 1.2 "40,481 lines, 270 files": 40,484 and 272 (the two extra files are docs/measure scripts).
- 1.3 "items 6 to 10 were never planned": the survey found only that no document states a status; doc 33 has related features.
- 1.3 one-player row: doc 32 (main file) and doc 61 do not name the fault; they cover it in findings files / as a design constraint.
- 2 "to_pack (30 call sites)": 28.
- 2 "about 11 homes" see above.

## Not checked (outside my sections or too costly)
Each of the 25 doc citations in the 1.3 table was not opened individually (spot-checked about a third). The other 15 of the 16 "off" readers were not each traced to their gate. The 0.4 item "seven of nine features absorbed" belongs to section 6.
