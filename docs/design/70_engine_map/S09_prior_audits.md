# S09: what the prior audits and rebuild plans said, and what the code holds today

Survey only. No judgment, no advice. Tree read: C:/Users/tstil/.codex/worktrees/meravia-trial-62/dnd_ai, branch
codex/trial-62, HEAD 7a91655 (git status clean at read time). Nothing was run.

Marks: READ = I read it in the cited document or file in this tree. GUESSED = inference, said as such.
NOT CHECKED = I did not open the code for it. Doc paths are docs/design/<name>.md. "Doc N" = that file.

Counts I made myself with grep or Python over the tree are marked "my count" and name the scope. Doc numbers are
quoted as the documents give them.

## 0. Things to know before reading

- ROADMAP.md is at docs/design/ROADMAP.md, not at the repo root. READ.
- The folder docs/design/32_code_audit/ holds register.md, findings_bugs/llm/speed/dead_code/tests_data_other.md,
  removal_list.md and tables/ (14 files). I listed it and read none of it; doc 32 summarises it. NOT CHECKED.
- The folder docs/design/33_audit_fix_plan/ holds 24 workstream files. I listed it and read none of them; I read
  doc 33 itself (the plan, the three "as built" sections, the phase tables for phases 4, 5 and 22, the cross-workstream
  tables and the closing sections). NOT CHECKED for the other phase tables (1 to 3, 6 to 21).
- Feature numbers in doc 13 are "provisional" (doc 13 line 3). The numbers the git log shows for the same work differ
  (section 1, doc 13 row). READ.
- Docs 29, 30 and 31 are named in docs 33 and 41 but are not in this tree (no docs/design/29*). Doc 33 says they are
  held
  back by a .gitignore line (doc 33 "Phase 6 as built", SUITE-12 row). READ (absence via ls; reason from doc 33).
- Docs 66 to 69 exist in this tree and are not in the reading list. Doc 65 section 14 says doc 67 holds the revised
  recommendation. I did not read them.

## 1. Each document: date, purpose, status in its own words

| Doc | Date | What it was for (two lines) | Status, quoted |
|---|---|---|---|
| 01_module_review | No date in text. Commit 06b393c named at line 3; file first added 2026-11-09 (git). Owner note dated 2026-11-11 at line 85 | A re-read of the situation, thread, arc, quest, deed and event modules, correcting an earlier "merge seven systems" claim. Lists faults A to G (situations resolve only at rare tiers, improvised acts are not deeds, three rulings, and others) and seven structural recommendations | No status word. Recommendation 1 carries an inline owner note: "The owner, 2026-11-11: the model writes them at birth". READ |
| 12_foundations_survey | No date in text. First added 2026-11-10 (git) | A read-only check of the "foundations bundle" (M0 actor context, TurnContext, world_state steps 1 and 6). Names sites by file:line, four findings, seven owner questions | "Read-only survey check." "No test was run." READ |
| 13_foundations_design | No date in text. First added 2026-11-10 (git) | The plan built on doc 12: fifteen features "f578 to f592" in a build order, five rules, 15 owner questions | "Feature numbers are provisional". Git subjects show it was built under other numbers: f578 settled deed (a7ca639), f579 pins, f580 channel, f581 dice, f589 world seam, f590 append path, f591 start deed, f628 pins, f630 id helper, f631 TurnContext, f632 ActorContext, f633 registers, f638 players table, f640 "the one migration ... and the one re-record" (4bf6563). READ (git log subjects) |
| 26_approach_review | Written 2026-11-17 (line 3) | A review of why play faults come from three method seams and whether the approach should change. Ends with ten infrastructure changes (5.4), owner decisions (7) and an order (8) | "Nothing in the code was changed for this review." Owner answer of the same day in doc 27 line 3: "do your 5 infrastructure changes now then begin with phase 4". READ |
| 27_infrastructure_plan | 2026-11-17 (line 3) | Plan for five of doc 26's ten changes as six features f717 to f722 (suite loop, hash split, live gate, rollback by declaration, one turn driver, one ordered page) | Header says "Nothing below is built yet", but every section later carries "As built (17 November)". Sections f720 to f722 appear twice in the file. READ |
| 32_code_audit | 18 November 2026, "play/faults at 6473815 (f730)" (line 3) | Audit of bugs, model use, speed, dead code: 584 findings, 447 confirmed, 9 refuted. Ranks five things to act on first | "**Nothing was changed.**" "Every fix named here is a proposal". READ |
| 33_audit_fix_plan | 18 November 2026 (line 3); "as built" sections dated 19 and 20 November | A plan placing all 584 findings under 341 features in 22 phases | "**This is a plan. Nothing is built.**" (line 6), then three later sections: "Phase 1 as built", "Phases 2 and 3 as built", "Phase 2's rest as built", "Phase 6 as built". Doc 41 line 10: "no approval past its phases 1, 2, 3 and 6". READ |
| 39_one_reader | Written against 1d7cab9; approved 2026-11-22 (line 8) | Plan to read a typed line once for meaning, with each action kind declaring typed slots and a grammar built per line | "**Approved:** the owner on 2026-11-22, 'Yes add with those revisions'". Built? Doc 42 line 100 (via doc 65 section 2.7): "No switch exists and nothing of doc 39 is built". READ |
| 40_what_the_turn_did | Against fffeb14; approved 2026-11-22 (line 6) | Design to give the narrator the engine's facts as one record and check a passage against them in one pass | "**Approved:** the owner on 2026-11-22, 'Yes approve with all six'". Order table lists steps 0 to 6; doc 41 line 80 says steps 0 to 2 "could start now". READ |
| 41_plan_audit | 2026-11-22 (line 3), against 688d21d | An audit of whether planned changes conflict with each other | "**A report: nothing in it is decided.**" READ |
| 58_one_game_master_plan | Text mentions "28 November" (lines 119, 121). No header date | Proposed build sequence for one path from the player's meaning to an engine result, plus an advisory page checker. Codex branch work | "**Proposal for the next narrator and engine work.**" and "This is a proposed build sequence." Parts built: "First implementation (c165 and c166)", "Playable handover, c169", c167, c168. READ |
| 61_action_contract_build_plan | "30 November 2026 / c208" (line 3) | Decision for the Codex prototype: one route from a declaration to the rule that carries it out, build order A to E | "Decision for the Codex prototype". Checkpoint after c209 at line 5. Section 5 box A: "A remains open." Doc 64 line 455 says: "Failed live the same day (0 of 109). The doc was not updated." READ |
| 64_rebuild_handoff | 2026-12-02 (line 3) | Handoff write-up of the rewrite for a new session: what is built, measured, decided, open | "**The rewrite is under way, and it is the method of trial 62.**" "It has not passed its gate." Its own section 13 lists unverified and stale items. READ |
| 65_infrastructure_research | 2026-12-02 (line 3) | Research on what infrastructure carries holds across the game; candidates A to I; recommendation | Section 14 (line 877): "Section 6 of this file is no longer the latest form of the recommendation." Proposal folded into doc 67. "It changes no code and proposes no build." READ |
| ROADMAP | "Agreed with the owner on 2026-11-10" (line 3) | Order of work across the design docs, five phases | Doc 64 line 856: "(2026-11-10; lists as future what is built)". Doc 41 line 51: "stops at doc 20". Both READ. The file itself carries no status word |
| GOALS.md | Last commit touching it: Sat Nov 28 2026 (git log) | Goal, seven pillars, "How it is built", "Checking a change", owner decisions table, open questions | Living file |

## 2. Structural problems named, and what was done (table)

IDs S1 to S40 are mine, used again in section 3. "Doc 33 phase N" means a feature in that phase's plan. "Did" is only
what the named or a later document says.

| ID | Problem in one line | Module or function named | Named by (doc, section) | What the documents say was done |
|---|---|---|---|---|
| S1 | One scene class carries the turn and every handler, as 32 mixins | scenes/world.py WorldScene | Doc 26 s1 (4,450 lines, 221 methods, 32 mixins); doc 64 s4.1 (7,052 lines, 292 methods, 34 bases) | Doc 26 s3: mixin split "large, but legible; replacing it is high risk for little gain". Doc 64 s6.1: Stage 7 (scene into services) "Partly" |
| S2 | A failed operation restores scene state from a hand-kept name list; an unlisted name survives | Session.begin_turn, rollback, WorldScene.ROLLED | Doc 12 s0.4, D; doc 26 s5.4 item 2; doc 27 f720 (44 of 125 names in no list) | Doc 27 f720 "As built": table actor.ATTRS (54 rows). Doc 13 f584 (TurnContext) built as f631 (git) |
| S3 | Module-level mutable bindings (operation.CURRENT, ledger.ROWS, budget, turnlog, streams, canon, names) | engine/operation.py, ledger.py, budget.py, turnlog.py, streams.py | Doc 12 s2G, H | Doc 13 f581, f585 to f587: dice object, ActorContext, Registers, Caches. Git: f581, f632, f633 |
| S4 | The code assumes one player: self.player read at about 1,000 to 1,141 sites | scenes, engine | Doc 12 s0 (1,141); doc 26 s5.4 item 9 ("about 1,000 reads left"); doc 33 "Where two workstreams meet" (five ratchets) | Doc 13 f585 binds an actor; ratchets: acting_character_630, first_player_748 (doc 33 Phases 2 and 3 as built) |
| S5 | All threads, deeds, news, effects live in one world_state JSON row read and saved whole | storage/campaign.py load_world_state, save_world_state | Doc 01 G; doc 12 s2I (84 loads, 40 saves); doc 32 s5.2 (read 13 or 14 times a line) | Doc 13 f589 to f592 plan; git f589 (seam), f640 (tables). Doc 64 s4.4 lists tables for threads, deeds, news, effects |
| S6 | Two copies of one record: a later save undoes an earlier one (store has no identity map) | deeds.log vs events.finish; 6 call-site pairs | Doc 12 s0.3; doc 32 s3.2B (45 lost updates, 6 pairs) | f578 fixed the settled deed (doc 13). Stale-save detector built in f589 (git subject). Doc 33 phase 4 STALE_COPIES-1 to -13 not stated as built; STALE_COPIES-13 is "L" |
| S7 | One typed line is read by patterns before the model, by the model, and by patterns again | 13 intercepts, repairs, handlers (291 places in 51 files; later 324 in 166 functions) | Doc 26 s2.1; doc 32 s3.2D; doc 39 | Doc 39 approved 2026-11-22, not built (doc 42 line 100). Count pinned to fall (line_patterns_648_test) |
| S8 | Interpreter slots (destination, target, ware, item, ability) are free strings, so the model can name an id not offered | llm/contracts.py ActionIntent | Doc 26 s2.1 item 2, s5.1; doc 39 "What breaks it" 1; doc 65 s2 item 6 | Doc 39 plans grammar from offered ids; not built |
| S9 | The audit of a reading adds two to four model calls and can add or drop steps | AuditActions, audit_meaning, audit_compare | Doc 26 s2.1 item 4; doc 32 s4.8 (43.7% of lines go to two more calls) | Doc 33 phase 22 TYPED_LINE-2 / CONTRACTS-16 fold into "doc 29 R1"; not built |
| S10 | Twenty-eight repair rules patch the model's habits one at a time | scenes/plan_repairs.py | Doc 26 s2.1 item 3 | Owner 2026-11-17 (doc 33 s3): a misread becomes a corpus case, "never a repair of its own" |
| S11 | The narrator's brief is written by hand at each call site (90, later 147 narrate calls) | llm/world_prompts, 32 files | Doc 26 s2.3, s5.2; doc 40 "What there is now" | Doc 40 approved: briefs to data in step 5 "Large, over many features". Status of steps 1 to 6 not stated |
| S12 | Nothing compares what a passage claims with the world; invented people, props, clues pass | engine/phantoms.py and the checks | Doc 26 s2.3; doc 32 s4.4; doc 40; doc 41 high 5; doc 64 s5.1; doc 65 s2 item 8 | Doc 40 plan; f701 (creatures), f797 (coin) exist; doc 64 s6.1 Stage 5 "Not built" |
| S13 | An input is played by three stretches of code; notes and passages print out of order | scenes/world.py run, turn, the opening | Doc 26 s2.5, s5.4 item 3; doc 27 f721, f722 | Doc 27 "As built (17 November)" for f721 and f722 |
| S14 | One data hash makes every wording edit re-bless all three goldens | storage/statehash.py data_hash | Doc 26 s5.4 item 4; doc 27 f718 | Doc 27 f718 "As built" |
| S15 | The startup check takes 9 to 12 s and reads source it does not ship; the built game cannot start | engine/data_check.py | Doc 32 s1 item 3, s5.1 (heavy row 10) | Doc 33 "Phase 6 as built": f775 (SHIPPING-1), f776 (STARTUP_DATA-1) |
| S16 | The suite's quick run picks 437 of 519 tests by name; two runs collide | tools/run_suite.py | Doc 26 s5.4 item 5; doc 27 f717; doc 32 s7.2 | Doc 27 f717 "As built (17 November)" |
| S17 | Model calls made inside a transaction | operation, tools/sim/prepared_470_test.py RECORDED | Doc 33 BUDGET_FLOW-10 (large, phase 16); doc 64 s3.4 ("Seventeen older tasks are still inside") | A ratchet list that "may only shrink"; BUDGET_FLOW-10 not stated as built |
| S18 | Passages are written whole inside JSON, not streamed | llm/llama.py | Doc 26 s1 table, s5.3 item 4 | Doc 26 s7 q5: no recommendation; doc 41 says doc 36 "takes narration out of JSON" |
| S19 | Death, flight, and "may this fighter act" do not go through one path | engine/combat.py | Doc 32 s3.2C and heavy rows 3 and 4 | Doc 33 phase 2: f768 to f774 "as built" (one fall step, in_fight, floors) |
| S20 | Improvised control skips the control contest | engine/combat_improv.py | Doc 01 E | Not named as done in the docs I read. Code comment cites f569 (see s3) |
| S21 | The judge reads only rare tiers, capped at once a day and 8 times; improvised acts never become deeds | engine/events.py judge_ok; data/rules/events.yaml | Doc 01 A, B | Doc 01 recommendations 2 and 3. Code comments cite f597 (see s3) |
| S22 | Three rulings with three formats; combat improvisation has no ruling | engine/ruling.py, situation_parts.rule, events.judge | Doc 01 C; doc 41 high 1 ("Combat has no plan") | Doc 41 resolution: "one combat plan"; doc 43 exists (not read) |
| S23 | Arcs are a fixed skeleton | engine/arcs.py | Doc 01 F; doc 41 low ("Arcs") | Doc 41: "an approved row replaces the fixed arc skeleton". Not stated as built |
| S24 | 68 broad handlers swallow faults with no record | many; engine/deeds.py log | Doc 32 s3.2I | Doc 33 "Phase 6 as built": f781 (crashlog.carried) and a fence |
| S25 | Engine modules reach into the scene (act.py 167 times, events.py 145) | engine/act.py, engine/events.py | Doc 26 s5.4 item 9 | Doc 33 STALE_COPIES-7, SITUATIONS-17 and others; the ws.player ratchet. No document says the reach was narrowed |
| S26 | A model task and an action kind are declared in five to nine places; options wired by hand per feature (seven modules, about 2,820 lines, the road's is the eighth) | llm/contracts, budget, gateway; markers, physical_placement | Doc 26 s5.4 item 6; doc 33 CONTRACTS-17 (large); doc 64 s4.7; doc 65 s2 item 7 | Doc 39 plans one catalog; CONTRACTS-17 "one step that shapes a call's schema" in phase 14; neither stated as built |
| S27 | The built hold lives in the acting player's road data, not on its holder | engine/road_rescue.py | Doc 65 s2 item 4 | Doc 65 recommends a general hold store (candidate B); doc 65 s14 says doc 67 revises it |
| S28 | A lasting free-form fact has no home but a place's last 12 mark strings, which no rule reads | places marks | Doc 64 s4.4 | Trial 62 condition store (c210), one need on one road stop, switch off |
| S29 | A line is read into one of 41 fixed kinds; "other" goes to one ruling with a closed list of changes | engine/actions.py; act_ruling; changes.yaml | Doc 64 s1 item 3, s4.5 | Trial 62 (holds). Doc 41 high 1 for combat |
| S30 | The reader and the ruling get separately built candidate lists; some named things have no ref | scenes/world.py interpret; engine/targets.py; engine/candidates.py | Doc 65 s2 item 5, s12 items 1 to 3 | Doc 65 candidate E (one offer list), not built |
| S31 | A find the model proposes is refused for a missing name (grammar allows empty, validator demands it) | llm/contracts.py DiscoveryProposal | Doc 32 heavy row 9 | Doc 33 phase 5 CONTRACTS-3. Not stated as built |
| S32 | A townsperson's reply writes a journal note nobody asked for (about 40% of its tokens) | llm/contracts.py NPCReply | Doc 32 s1 item 1, s4.1 | Doc 33 phase 5 CONTRACTS-1; code comment cites f808 (see s3) |
| S33 | State that lives only on the scene is lost on close and reopen (eight found by hand) | scenes/world.py | Doc 32 s3.2A, heavy rows 6 and 7 | Doc 33 phase 3: f733, f751 (opening by declaration), f758 to f765 "as built" |
| S34 | Failed model tasks show a stand-in like "No trouble. It's done." whatever the deed came to | data/rules/failures.yaml | Doc 32 s3.2E | Doc 33 phase 9 TASK_FAILURE; not stated as built. Doc 40 step 3 "stand-in lines for the owner to read" |
| S35 | Tests that cannot catch their target (`or True`, party_test with no check, skipped window tests) | tools/sim | Doc 32 s7.1 | Doc 33 phases 8 and 20 (tests, suite). Not stated as built |
| S36 | Dead code and unneeded files (108 tracked entries, about 3.5 GiB outside git) | character/history.py, tools/runstats.py | Doc 32 s6 | Doc 33 phase 18 (removals). Not stated as built |
| S37 | The reading is capped at three steps while the owner approved 15 | llm/contracts.py limit_actions | Doc 41 medium 1 | Doc 61 s0 "up to fifteen requested actions per input"; GOALS row cited in doc 64 s3.4 |
| S38 | Decide then speak: result recorded nowhere, plans assume both outcomes | engine/reply.py | Doc 41 high 2 | Doc 64 s9 table: "Decide, then speak, closed" 2026-11-22 |
| S39 | Output goes through six stacked wrappers on the console module | ui/console.py and others | Doc 12 s2B | Doc 13 f580: a Channel under console. Other layers left |
| S40 | The three kept golden recordings barely touch world state (6 of 83 inputs) | data/replay/sessions | Doc 12 s0.2; doc 32 s7.1 (party golden keeps no claims) | Doc 13 f579 world script; doc 13 q8 asked for a fourth recording. Not stated as built |

## 3. The code today, problem by problem

Scope of my counts: "game code" = engine, scenes, services, npc, storage, ui, llm, core unless stated.

| ID | Is the named thing still there? | Evidence in this tree | Mark |
|---|---|---|---|
| S1 | STILL THERE, larger | scenes/world.py is 7,052 lines (wc). class WorldScene at :99 has 34 bases and 292 methods (Python ast over the file; my count). Doc 26's 4,450 lines and doc 64's 7,052 lines both stated | READ |
| S2 | CHANGED | engine/actor.py:136 `ATTRS`, :163 `HOMES`, :165 `UNLISTED`, :249 `class TurnContext`. scenes/world.py:1711 `ROLLED = tuple(actor.HOMES)` with the comment "(f720) ... declared in engine/actor.py". Session.begin_turn at engine/session.py:229, rollback :257 | READ |
| S3 | CHANGED | engine/streams.py:32 `class Streams`, :120 `DEFAULT = Streams(process=True)`, :121 a ContextVar. engine/actor.py:310 `Registers`, :346 `Caches`, :361 `Prefs`, :377 `ActorContext`, :462 `bind`. engine/operation.py:12 says registers are "read and written through the functions here". Module-level wrappers on console not checked | READ (partly NOT CHECKED for console layers) |
| S4 | CHANGED in count, STILL THERE | `self.player` appears 814 times and `.acting` 1,272 times in game code (grep; my count; doc 12 gave 1,141 and 281 on the main tree). Ratchet tests: tools/sim/first_player_748_test.py (header cites acting_character_630_test.py). Combat reads `combat.player` 35 times (grep, engine scenes services) | READ |
| S5 | CHANGED | storage/campaign.py:322 `self._world = TableWorld(self)`; :581 `load_world_state` and :584 `save_world_state` still the public pair, delegating to `_world`. storage/migrations.py:294 `_v17_tables` ("the world's matters, deeds, news and effects, and the player's record, kept in tables of their own"). storage/worldtables.py and storage/playerstable.py exist. Callers: 92 `load_world_state()` and 48 `save_world_state(` in game code (my count) | READ |
| S6 | CHANGED, class remains | engine/deeds.py:26 `def add`, :37 `def log` (load, add, save, but :41 `except Exception: pass` still swallows). engine/events.py:712 `deeds.add(state, "settled", ... by=cid ...)`. storage/worldrow.py:19 `WATCH_STALE = False`, :64 `self.stale`, :70 the check; header line 8 describes the detector. No test file with "stale" in its name in tools/sim (ls). The wider STALE_COPIES-1 to -13 set: no evidence found of it being built | READ |
| S7 | STILL THERE, pinned to fall | 13 distinct intercept names (`_I("...")` or `Intercept("...")` over scenes; my count), table at scenes/intercepts.py. tools/sim/line_patterns_648_test.py:115 `CENSUS` has 50 files, 239 searches in total (Python over the literal; my count) against doc 26's 291 and doc 32's 324. Doc 39 framework not built: engine/actions.py:39-51 `class Action` has `fills`, `verbs`, `words`, `unread`, `audit_adds`, `takes` and no typed slots | READ |
| S8 | STILL THERE | llm/contracts.py:470-482 `class ActionIntent`: `kind: Literal[...]`, then `destination: str = ""`, `target`, `ware`, `ability`, `item` as plain strings | READ |
| S9 | STILL THERE | data/rules/budget.yaml:46-47 `audit_meaning` and `audit_compare`, both `need: required`. scenes/audit_actions.py is 358 lines | READ |
| S10 | CHANGED (fewer found) | scenes/plan_repairs.py:124 `REPAIRS = (` holds 13 `Repair(` entries (grep count) against doc 26's 28 "repair rules". I did not reconcile the two counts | READ for 13; GUESSED that the rest are inline in handlers |
| S11 | STILL THERE | 251 lines with `.narrate(` in scenes and engine (grep; my count; doc 40 gave 147 calls in 32 files, doc 26 about 90) | READ (counts not like for like) |
| S12 | PARTLY CHANGED | engine/phantoms.py, engine/passage_facts.py, engine/purse.py exist. scenes/world.py:4654, :4667, :4678 still call `voice_rules.contradicts_nothing`, which doc 40 step 1 plans to retire | READ |
| S13 | CHANGED | scenes/world.py:1443 `def input`, :1525 `def play`, :1578 `def command_input`, :1620 `def closing_line`, :1630 `def close_input`, :1921 `def owe_place`, :2645 `def turn`, :3284 `def handle` | READ |
| S14 | CHANGED | storage/statehash.py:141 `WORDING`, :145 `def wording`, :212 `def data_hashes`; data/rules/wording.yaml exists | READ |
| S15 | CHANGED | core/yamlio.py:4 `_Loader = getattr(yaml, "CSafeLoader", None) or yaml.SafeLoader`. engine/data_check.py is 2,362 lines; :2149 `GAME_CODE` (code-folder list used by source scans). I did not time it | READ |
| S16 | CHANGED, old path kept as fallback | tools/run_suite.py:19-21 documents the serial lane and lock; :77 `BROAD = {...}` still defined for the no-record fallback; :85-88 skip logic. 948 files match tools/sim/*_test.py (ls count) against doc 26's 505 | READ |
| S17 | STILL THERE | tools/sim/prepared_470_test.py:29 `RECORDED = frozenset({...})` has 17 names (Python over the literal; my count): road_event, discovery, ruling, plausible_object, classify_field, camp_intent, party_intent, pulse_thread, pulse_motive, pulse_cataclysm, thread_telling, board_stakes, moment, arc_story, generate_lessons, lesson_want, narrate | READ |
| S18 | STILL THERE | llm/llama.py:130 `"cache_prompt": True, "stream": False` | READ |
| S19 | CHANGED | engine/combat.py:1073 `in_fight`, :1157 `leave(combat, f, how, ...)`, :1728 `class OpenHarm`, :1757 `harm_now`, :3393 `foes_standing`, :3401 `foes_gone`. combat.py is 4,329 lines | READ |
| S20 | CHANGED | engine/combat_improv.py:151 and :162 call `C.contest(...)`, with the comment "(f569) a control meets the target's resolve, worn down by repetition". :157 and :167 call `add_status` after the contest | READ |
| S21 | CHANGED | engine/events.py:465-472 `judge_ok`: comment "(f597) ... one with parts, at any tier". data/rules/events.yaml:33-35 `relevant_deeds` now includes `acted` (also gift, bribe, offense, found). No tier list or per-day cap in the lines I read | READ |
| S22 | STILL THERE | engine/ruling.py 387 lines, engine/act.py 1,400 lines, engine/world_improv.py 335 lines. act.py references world_improv 16 times (grep -c). world_improv named by 7 files across engine and scenes (grep -l). Doc 41 said 13 uses | READ |
| S23 | STILL THERE | engine/arcs.py:1-4 docstring: "built as a fixed skeleton ... nothing it says can add a step" | READ |
| S24 | CHANGED | engine/crashlog.py:72 `def carried(where, quiet=(), **context)`. `except Exception:` occurs 55 times in engine, scenes, llm, storage, npc, services (grep; my count; not all silent). engine/deeds.py:41 is one still silent | READ |
| S25 | STILL THERE, counts differ | `ws.` appears on 101 lines of engine/act.py and 102 of engine/events.py (grep -c; not the same measure as doc 26's 167 and 145) | READ |
| S26 | STILL THERE | No generic `shaped(contract, ctx)` function (grep for `def shaped`, `def shape(`: only llm/contracts.py:352, llm/gateway.py:141, engine/act.py:166). engine/ has action_contracts.py, action_planner.py, markers.py, physical_placement.py, improv_material.py; scenes/ has placement_pilot.py, placement_reading.py, physical_request.py, material_declaration.py, compound_routing.py, contract_*.py. Config.py names 47 distinct `DND_` strings (grep -o over config.py; doc 65 counted 36 in config and 40 across code, doc 64 said 45 lines) | READ |
| S27 | STILL THERE | engine/road_rescue.py:8, :126, :138, :170 read `road["aid"]` or `ws.player_of(actor_id).road["aid"]`. data/rules/road.yaml:10 `condition_needs: false` | READ |
| S28 | NOT CHECKED beyond one line | core/models.py:337 `tags: dict[str, int] = {}  # a condition and the minute it ends` (the field doc 65 says has no writer or reader; I did not verify that) | READ for the field; NOT CHECKED for readers |
| S29 | STILL THERE | engine/actions.py has 41 `Action(` constructions (Python count). changes.yaml not opened | READ (41); NOT CHECKED (change names) |
| S30 | NOT CHECKED in detail | engine/targets.py (167 lines) and engine/candidates.py (126 lines) exist; scenes/world.py:4808 `def interpret`. Candidate cut by word overlap and embedding floor not re-read | NOT CHECKED |
| S31 | STILL THERE (no contract built from context seen) | llm/contracts.py:2162-2183 `DiscoveryProposal`: `name: str = ""` with `valid()` raising "a find needs a name and a description" | READ |
| S32 | CHANGED | llm/contracts.py:438-443 comment "(f808) A before-validator for journal_note: a contract that does not ask for it ... keeps none"; :1229 `journal_note: str = ""` | READ |
| S33 | CHANGED | engine/actor.py:171 `class Opening`, :177 `_opens(...)` declare what an opening does with each name (doc 33 f751). Per-bug fixes (f765 and others) read from git subjects only | READ (actor.py); git subjects only for the rest |
| S34 | STILL THERE | data/rules/failures.yaml:32 "You see it through." and :35 "No trouble. It's done." Whether the stand-in is now chosen from the ledger: NOT CHECKED | READ for the lines |
| S35 | NOT COMPARABLE | 38 files in tools/sim contain the text "or True" (grep -l; doc 32 counted 15 checks) | READ |
| S36 | STILL THERE | character/history.py and tools/runstats.py both exist (ls); doc 32 s6.2 listed both as removable whole files | READ |
| S37 | CHANGED | data/rules/interpret.yaml:3 `actions_per_line: 15  # (c159)`. llm/contracts.py:684-690 `limit_actions` reads it | READ |
| S38 | STILL THERE | data/rules/reply.yaml:8 `decide_then_speak: false` | READ |
| S39 | PARTLY CHANGED | ui/console.py:28 `class Channel`, :36 `write`, :130 and :142 channel classes (f580). Other wrapper layers (recorder, turnlog tap, hold, fence, bridge) not re-read | READ for Channel; NOT CHECKED for the rest |
| S40 | STILL THERE | data/replay/sessions holds stub_fight, stub_party, stub_short (ls). No fourth recording | READ |

Items among the 30 treated as most serious by the documents (doc 32 heavy rows 1 to 10 and doc 41 "High" 1 to 5) that I
checked beyond the table:

- Doc 32 heavy row 1 (rank question starts the trial): scenes/trial_actions.py:69-71 now only tells the player the trial
  must be asked for ("say \"I'd like to take the trial\""); :73 `trial_turn` returns False if the text is not a trial
  request. Changed (f739 per doc 33). READ.
- Doc 32 heavy row 2 (enchant eats the stack): engine/enchanting.py:151 `crafting.use_material(c.inventory,
  option.reagent, 1)` with the comment "(f740) one off the stack". Changed. READ.
- Doc 32 heavy row 5 (missing-person contract divides by zero at 16 captives): scenes/arc_actions.py:179 now calls
  `self.store.npc_names()` before naming; doc 33 says f737 and f746 replaced the sixteen-name list. I did not open
  line 213. Changed per doc 33. READ (doc); NOT CHECKED (code line).
- Doc 32 heavy row 6 (save opened twice cannot reopen): f733 per doc 33. NOT CHECKED in code.
- Doc 32 heavy row 7 (fight resumed loses its purpose): f765 per doc 33. NOT CHECKED in code.
- Doc 32 heavy row 8 (situation's own way met by a kill credits nobody): doc 33 phase 4 SITUATIONS-4. Not stated as
  built. NOT CHECKED.
- Doc 32 heavy row 10 (a built game cannot start): f775 per doc 33. NOT CHECKED in code.
- Doc 41 high 3 (three orders of work stand at once): docs/design/ROADMAP.md is unchanged from its 2026-11-10 form (the
  47 lines I read); doc 64 s13 repeats that it is stale. READ.
- Doc 41 high 4 (doc 33's unapproved phases rest on replaced plans): doc 33 still carries the text "doc 29's R1 to R4"
  in its cross-workstream tables (lines 1029 to 1034, 1061 to 1062). READ.

## 4. Plans started and not finished

Statuses are what the documents say. "Not stated" means I found no document saying it was built.

1. **Doc 26's ten infrastructure changes (5.4).** Owner answer, doc 27 line 3: "let's do your 5 infrastructure changes
   now then begin with phase 4". Items 1 to 5 became f717 to f722, each with an "As built" note in doc 27. Items 6 to 10
   (declare a task once, a schema layer for data, one registry of stores and caps, a narrow scene contract, retire
   phase 3 scaffolding tests) appear in doc 26 table 5.4 only. Their status: not stated in docs 27, 32, 33, 41. Doc 33
   maps parts onto CONTRACTS-17 (large, phase 14), STARTUP_DATA-3 (large, phase 19) and LONG_SAVE features. NOT CHECKED
   whether built. Reason it stopped: no document gives one for these items.

2. **Doc 26's "one reader" (5.1) = doc 39.** Decided by the owner 2026-11-17 (doc 26 s7 q2; doc 33 s3), approved as doc
   39 on 2026-11-22. Status at 2026-11-22 plus: nothing built. Quotes: doc 42 via doc 65 s2.7 "No switch exists and
   nothing of doc 39 is built"; doc 42 table (read at lines 96-100): the slice "has to build the smallest framework
   first (4f). That is the largest and least certain piece of the plan." Doc 41 decision table: A6 (decide then speak)
   "blocks" doc 39's people group. Doc 64 s6.5 and 6.2: strict word-span front doors dropped after 0 of 109. Doc 65 s5.1
   (read: head of section 2): "None of it is built". Code check: engine/actions.py:39-51 has no slots (s3 S7).

3. **Doc 33, the 341-feature fix plan.** Built, per the document: phase 1 (f731 to f747, 18 features, "All 18 features
   landed"), phases 2 and 3 (f748 to f767), phase 2's rest (f768 to f774 plus two follow-ups), phase 6 (f775 to f788).
   Not stated as built: phases 4, 5, 7 to 22. Doc 41 line 10: "no approval past its phases 1, 2, 3 and 6". Doc 41 high
   3:
   docs 36 to 40 "were approved and built after it while doc 33's phases 4, 5 and 7 are not". Doc 41 table: "Docs 36 to
   40 ahead of doc 33's remaining phases" blocks "About 280 features". Doc 33 open items inside built phases: "Owed on
   the card, none run yet" (one live gate run; acceptance --live for f751) in two sections; "Left for a later change"
   lists
   in Phase 2's rest and Phase 6.

4. **Doc 13's foundations bundle (f578 to f592 as planned).** Git subjects show the first part built as f578 to f581,
   f589 to f591 and f628 to f640 (section 1). Doc 13 s3 table: "Phase 3 only: f584 to f588", "Phase 3, last, quiet hash:
   f589 to f592". Status of its f592 (narrow reads read one table): NOT CHECKED. Doc 13 s5 q9 left doc 05 steps 3, 4
   and 7
   to a plan "of their own"; doc 41 medium: "Doc 05 steps 3 and 4 wait for a plan never written". Doc 64 s6.1 Stage 4
   typed creation proposals "not found built".

5. **Doc 40 (what the turn did), seven steps.** Step 0 is f806, named built in doc 40 (the row "f806" in its planned
  table
   says "Built as its facts half"). Steps 1 to 6: doc 41 says 1 and 2 "could start now"; scenes/world.py:4654-4678 still
   calls contradicts_nothing (step 1 retires it). Status of the rest: not stated. NOT CHECKED.

6. **ROADMAP phases 1 to 5.** Doc 41 line 51: phase 1 "is still unbuilt" (as of 2026-11-22); doc 64 line 856: "lists as
   future what is built". Phase 3 groundwork (doc 08 M0, TurnContext, doc 05 steps 6) is what docs 12 and 13 planned
   and git
   shows built (f628 to f640). Phase 4 (doc 09 section B) and phase 5 (multiplayer) not stated as built.

7. **Doc 58 / doc 61 (Codex branch).** Doc 58 increment 1 (transfer and refusal) built as c165 to c169 (doc 58 text).
   Increments 2 to 4 are a table of intent only ("Build once in this order"). Doc 61 A "remains open" (doc 61 line 235);
   B, D, E "remain open" (line 15); doc 64 line 455: "Failed live the same day (0 of 109). The doc was not updated.";
   doc 64 s6.2 row 13: "Drop as entry points".

8. **Trial 62 (doc 64).** Built as c210 on this branch, 25 of 52 commits between 092ca27 and 5e988de, "about 12,600
  lines"
   (doc 64; doc 65 s2 corrects to 12,434 for c210 alone). Doc 64 s6.6: "It has not passed its gate." The last run L0:
   "Unqualified help 8 wrong of 12 (not met). Nothing further ran." Switch road.yaml:10 `condition_needs: false`
   (READ in code). "What was never run": the fresh cases T01 to T12, triggers, combat use, two conditions together, a
   human player.

9. **Doc 65's recommendation** (offer list then hold store). Doc 65 header: "proposes no build". Section 14: "no longer
   the latest form"; replaced by doc 67 (not read).

10. **Doc 32's removal list and the audit's close-and-reopen test.** Doc 33 phase 18 removals not stated as built.
    character/history.py and tools/runstats.py still present (s3 S36). The close-and-reopen test: doc 33 f751 (RELOAD-1)
    states "a session closed and opened part-way is held to the same session played straight" as built.

## 5. The same structural complaint across documents

Dates are the document dates from section 1; "(git)" means first-added date.

| Complaint | Documents and dates |
|---|---|
| A typed line is read several times, by patterns and by the model, and each fix adds a rule | Doc 26 (2026-11-17, s2.1); doc 32 (2026-11-18, s3.2D, 324 places); doc 33 phase 10 and 22 (2026-11-18); doc 39 (approved 2026-11-22, 291 places); doc 41 (2026-11-22, items 3 and 4); doc 61 (2026-11-30, routes "intercepts"); doc 64 (2026-12-02, s4.7 "reading step alone is about 310 lines with more than 15 switched paths"); doc 65 (2026-12-02, s2 items 5 and 6) |
| Rollback or turn state is a hand-kept list; reopen loses scene-only state | Doc 12 (2026-11-10 git, s0.4); doc 13 f584; doc 26 (11-17, 5.4 item 2); doc 27 f720 (11-17); doc 32 (11-18, 3.2A); doc 33 RELOAD-1 (11-18, built f751 on 11-19) |
| Two copies of a record; the later save undoes the earlier | Doc 12 (s0.3, s2I); doc 13 f578, f582 detector; doc 32 (11-18, 3.2B: 45 lost updates); doc 33 phase 4 and STALE_COPIES-13 |
| One world_state JSON row read and saved whole | Doc 01 (2026-11-09 git, G, "every after_deed call loads and saves the whole blob"); doc 12 (s2I); doc 13 f589 to f592; doc 32 (s5.2, read 13 or 14 times a line); doc 33 phase 17; doc 64 (s4.4, tables exist) |
| The code assumes one player (self.player) | Doc 12 (s0, s2E); doc 26 (5.4 item 9); doc 32 (3.2, ratchets) via doc 33 "Where two workstreams meet"; doc 61 (per-seat authority, 11-30); doc 64 (s3.5, 12-02); doc 65 (s2 item 4, hold in the acting player's road data) |
| The narrator says what the game does not hold, and checks come after the prose | Doc 26 (11-17, 2.3); doc 32 (11-18, 4.4); doc 40 (11-22); doc 41 (11-22, high 5); doc 58 (Nov 28); doc 61 (11-30, publication seams); doc 64 (12-02, s5.1 telling failures, Stage 5 not built); doc 65 (12-02, s2 item 8) |
| Features wired by hand per case instead of one declared mechanism (task, action kind, option module) | Doc 26 (5.4 item 6); doc 33 CONTRACTS-17 (11-18); doc 39 (11-22, one catalog); doc 64 (s4.7, seven option modules); doc 65 (s2 item 7, candidate E) |
| An open act is expressed in a closed list of change names, so some results have no place to land | Doc 01 (B, C, E); doc 41 (11-22, high 1, "combat has no plan"); doc 64 (s4.5, kind B); doc 65 (candidates B, F) |
| The model path costs too much time on the waiting path; card idle between turns | Doc 26 (2.2, 5.3); doc 32 (4.1 to 4.8); doc 33 phases 5, 13 to 16 (11-18); doc 64 (s3.3, 7) |
| Silent or swallowed faults | Doc 12 (deeds.log swallows, s2I); doc 32 (3.2I, 68 handlers); doc 33 TASK_FAILURE-2; code today still has engine/deeds.py:41 |
| Replay goldens are too thin to gate what they are cited as gating | Doc 12 (s0.2, 6 of 83 inputs); doc 32 (7.1, party golden keeps no claims); doc 13 q8 |
| Plans written faster than closed; stale roadmap and conflicting orders | Doc 41 (11-22, high 3, "Plans are being written faster than they are closed"); doc 64 (12-02, s13 stale list); ROADMAP header 2026-11-10 never updated per both |
| Decide then speak: a result recorded nowhere | Doc 41 (11-22, high 2); doc 64 (12-02, s9) |
| The data hash moves for wording, or for any edit | Doc 12 (s0.1, schema version in hash); doc 26 (5.4 item 4); doc 27 f718 |

## 6. What GOALS.md says the engine must be

Lines 104 to 141 of GOALS.md in this tree (READ).

"How it is built" (lines 104 to 122):
- Line 106 block quote: the infrastructure the game is built on should be scalable and easily modifiable; nothing
  should bloat on a long campaign; later changes and additions to systems should be easy.
- Line 109 block quote: the architecture should be expandable as development goes on.
- Infrastructure over patches (111 to 115): fix the system that let a problem happen, not the instance. A fix names the
  class it covers. A special case in code, a prompt line for one situation, or a corpus entry changed so a measure
  passes
  is "a patch, not a fix". The corpus records what the owner rules fair and "never stands in for the engine change".
- The engine decides; the model names, describes and speaks (116 to 117): every number, rule and state change is the
  engine's; what the model writes is checked before the player sees it.
- Data is the source of truth (118): tunable numbers and content live in data/ YAML, validated at startup in
  engine/data_check.py.
- Nothing grows without bound (119 to 120): every store has a cap or a window; every cost per turn stays flat as the
  save ages.
- Every change is tested (121 to 122): a test in tools/sim, and the full suite passes before a push; night runs and
  blind readings measure what tests cannot.

"Checking a change" (124 to 141), eight questions:
1. Which pillar does this serve; say so in the commit.
2. Does it leave a facade, something shown that cannot be used, or prose the game state does not back.
3. Does it add a line the player will see over and over in the same words.
4. Is it a rule for the narrator or a one-scenario fix where infrastructure would cover the class; name the class and
   test it on a case other than the one that found it.
5. Will it bloat on a long campaign; is it easy to extend, with numbers in data.
6. Does it keep identities straight: names, pronouns, voices.
7. Is it tested, and does the full suite pass.
8. Does it assume only one player where a character id would do; multiplayer is a goal, rules in
   docs/design/45_multiplayer_revised.md section 2.
Line 140 to 141: if a request pulls against a goal, raise it with the owner before building; record the decision.

The seven pillar headings (lines 19, 33, 48, 59, 73, 89, 96): a world that is real, not a stage set; the game is a
dungeon master; no two runs alike; people who feel like people; writing a reader wants to keep reading; fun, deep, fair
play; easy and comfortable to play. I did not read the bodies of the pillars or the Owner's decisions table (lines
143 to 294) except as quoted in docs 64 and 65.

## 7. What I did not cover

- The 24 workstream files in docs/design/33_audit_fix_plan/, the 32_code_audit folder (register, findings, tables,
  removal list), and the phase tables of doc 33 other than phases 4, 5 and 22.
- Doc 65 sections 3, 5, 8, 9, 10, 11 (outside sources, per-question answers, disagreements, owner questions); I read its
  sections 1, 2, 4, 6, 7, 12, 13, 14.
- Doc 64 appendices A to E and the sections 14 tail (lines 899 to 900).
- GOALS.md pillar bodies and the decisions table.
- Code: I did not open the later lines of arc_actions.py, the console wrapper layers, the candidate cut in
  engine/candidates.py, data/rules/changes.yaml, any golden, or the code for f733, f751, f758 to f765, f775 (git
  subjects and doc 33 only).
- Docs 66 to 69, 43, 36, 42 beyond the lines quoted from them.
- No document dates were found for docs 01, 12, 13, 58 inside their text except those given in section 1.
