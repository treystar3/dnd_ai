# turn.fc: fact check of the turn survey report

Checked `docs/design/80_what_an_act_leaves/survey/S_turn.md` against `/home/user/dnd_ai` at `51223b4`, 2026-12-22.
Read-only: I edited, created and committed nothing in the repository. Three untracked files appeared in it while I
worked (`data/replay/unintended.yaml`, `tools/unintended_run.py`, `tools/sim/unintended_run_1000_test.py`) and
`saves/.suite_running` was touched: none of them is mine.
My probes ran one script at a time with `MERAVIA_SAVES` and `MERAVIA_LOGS` in scratch and `MERAVIA_NO_SERVER=1`.
In every probe the stub supplies the model's answers (the reading, the audit's verdict, the ruling) and the engine is
real. A probe shows what the engine does WITH a given reading. It says nothing of how often the live model gives it.
No fact here comes from the user's stored memory.

## 0. Verdict in short

- 14 load-bearing claims: 9 confirmed, 5 partly (claims 2, 3, 8, 9, 12), 0 wrong, 0 unverifiable.
- Every `file:line` I opened for the 14 claims led where the report says (about 70 citations). One is off by a
  line or two (`scenes/exit_actions.py:47-65` is `exit_request` at 46-63).
- The report's four scratch runs reproduce. I re-ran their core cases in scripts of my own and got the same results.
- Trust: **medium**. What the report states about the spine's mechanics is accurate. It is not safe as the only map
  of this area, for three reasons: one stated fact is wrong (the road option is live, not a trial, section 3.2);
  the worst door on the spine is much wider than the report shows (section 3.1); and its REMEMBER conclusion
  ("no general place where what was done becomes durable state with mechanical force") leaves out the deed record
  that the act already writes (section 3.5).

## 1. What I ran

Scripts and outputs: `session-scratch/survey/turn_fc/`.

| Run | Result |
|---|---|
| Snippet over `engine/actions.py`, `engine/ledger.py`, `engine/asked.py`, `engine/operation.py` | 41 kinds; 27 with `needed_by_rest` true, 14 false (the report's two lists exactly); 24 ledger kinds; 34 names in `asked_outside`; retention 200. `TIME_COST` is look 2, talk 2, leave_conversation 0, steal 5, other 5. |
| Snippet over `ActionPlan.model_json_schema()` and `llm/gbnf.grammar` | 15 fields. `kind` is an enum of 41; `wait_until` an enum of 9; `count`, `wait_minutes` integers; `force` boolean; `checks` a list of free strings; 9 free strings. The grammar sent to the server lists exactly the 41 kinds. |
| `fc_turn_test.py` (guild house, a clerk; the audit's verdict forced to yes unless said) | See C2a to C9c in the claims table. Output `fc_turn.out.txt`. |
| `fc_doors_test.py` (trading square, a merchant) | X1 to X4 in the claims table. Output `fc_doors.out.txt`. Its X5 rows after the first are void: a road fight had begun. |
| `fc_exitwords_test.py` (reads only: `exits.match` over `own_deeds`) and `fc_exitplay_test.py` (three fresh campaigns, played) | Section 3.1. |
| `fc_road_test.py` (a road aid stop made as `tools/sim/road_rescue_c210_test.py` makes one, `condition_needs` left as shipped) | Section 3.2. |
| `fc_deed_test.py` (an improvised act ruled and rolled) | Section 3.5. |

## 2. The fourteen claims

| # | Claim (short) | Verdict | Evidence, and what is off |
|---|---|---|---|
| 1 | The fixed order of a typed line: a waiting act, the `line` operation (question, fight, intercepts), the reader outside any operation, a step an operation, then passage, world, arrival, law, tail | **confirmed** | Read `scenes/world.py:2931-2932, 2941-2967, 3587-3657, 2976-2978, 3000-3019, 3020-3060`. Run C3: the reader, both audit calls and the ruling are all asked with no operation open; operations `action:other, world, arrival, law, tail`. Run X1: a line a door took commits `line, passage, tail` only. Worth knowing: `world`, `arrival` and `law` sit inside `if plan is not None` (`world.py:3011-3051`), so a line a door takes runs none of them, though X1 walked 180 minutes and X4 walked 425. |
| 2 | The step is `ActionIntent`: `kind` a closed Literal of 41, every other slot a free string, no field holding the step's own words; an unknown kind is an invalid answer and after two tries the line is not taken | **partly** | Right: 41 kinds, `llm/contracts.py:472`; two tries (runs C2a, C2b: "interpret_action: no valid response after 2 attempts", line not taken). Off: (a) not every other slot is a free string: 9 are (destination, target, speech, seek, ware, ability, item, mark, summary); `count` and `wait_minutes` are integers, `force` a boolean, `checks` a list, `wait_until` one of 9 fixed values (`contracts.py:480-490`). (b) `speech` is the spoken words copied from the line ("copy EVERY spoken word exactly", `scenes/world_prompts.py:27`), and at a road aid stop the reader's schema gains `method_source`, a verbatim copy that the engine checks against the line (section 3.2). There is no general per-step source field. (c) The unknown kind is a stub-only case. The live server is sent the schema as a grammar (`llm/llama.py:127`, `llm/gbnf.py`) whose `kind` rule has exactly 41 alternatives, so the live model cannot write another. The live failure is a wrong valid kind, never an invalid one. (d) Two tries is the f447 rule (the same complaint twice ends the tries, `llm/gateway.py:469-470`); the limit itself is three (`retries=2`, `gateway.py:190, 274`). |
| 3 | What the reader cannot name is `other`; `on_other` hands it to `act.act` with the reader's summary and the whole line; the only general ruling path; otherwise reached from a forced talk, a search or forage no rule covers, and a trial road option | **partly** | Right: `grep` of `act.act(` finds `world.py:4125, 5767, 7356, 7362` and `act.take_up` at `755`, no other. Run C3: the ruling's request ends `THE PLAYER TRIES: carve initials into the table` then `THEIR WORDS: "I carve my initials into the table, slowly and with care."`. The forced talk is live (`data/rules/law.yaml:68-69` `needs_effect: true`; `world.py:5878-5880`). Off: (a) the road option is not a trial. It is offered to the ordinary reader at every road aid stop with all switches as shipped (section 3.2, run). The report's row for `world.py:3986-4051`, "inert without their switch", is wrong for `road_option`. (b) "The only general ruling path" holds outside a fight only. In a fight the line never reaches `act.act`, but the fight's reader has a kind `other` with a resolver of its own (section 3.4). |
| 4 | An other, look or search step whose `checks` holds stealth, perception, lore or performance (or insight with a person) is settled by `run_checks` and the handler is skipped | **confirmed** | Read `scenes/check_actions.py:89-149`, `world.py:4110`. Runs: C4a other with stealth, C4b look with perception, C4c search with lore, C4d other with insight aimed at the clerk: in all four no handler ran and `act.act` was not called. C4e other with insight, nobody aimed at and no partner: fell through to the ruling. C4f other with persuasion aimed at the clerk: became a talk (the operation is still recorded as `action:other`). C4g other with a check name the game does not know: fell through to the ruling. The audit's two calls are still paid on every one of these. |
| 5 | The reader's `mark` is appended to `PlaceState.marks` (last 12 kept) for any step that did not enter `act.act`, with no test of whether the step stood | **confirmed** | Read `world.py:4138-4139, 4490-4495`, `engine/act.py:774`, `storage/campaign.py:71`. Runs: C5a a refused drop wrote its mark ("You aren't carrying that." then "Remembered here: a lucky coin tucked behind the contract board"); C5b an other that entered the ruling wrote none; C5c thirteen more marks left 12, and the mark of C5a was gone. Small print: a record inspection and road aid also skip it, and the early returns of `run_step` (an unsettled act, a refused watch) never reach the line. |
| 6 | 13 of 19 kinds of open question hand every typed line to their handler first; the fork takes the first road at the third line naming none; the watch's question picks "run" at the third miss | **confirmed** | `data/rules/questions.yaml:20-39`: 19 rows, 13 `answer`. `grep`: 19 `on_answer_` handlers. Runs X2 to X4: "I pile crates against the cart.", "I ask Osric what he sells.", "Goodbye. I carve my name into the stall." at an open fork: `answer:fork` three times, then "You take the right fork, the Old Quarry Road." and the character is in Greyhollow, 425 minutes on. The law by reading (`scenes/law_actions.py:511-536`). The handlers the report did not read: `orenna_name` takes ANY line as its answer (`scenes/orenna_actions.py:81-87`); `reforge_keep` asks again and at the third miss leaves the piece (`scenes/field_actions.py:1090-1115`); `reforge_take` asks again and at the third miss keeps the old rolls AND spends the reforge ("cannot be reforged again", `field_actions.py:1117-1140`); `orenna_ruin`, `executioner` and `seal` take a line that is no answer as a no and then let it be read; `yield` lets the foes slip away and then lets it be read (`scenes/arc_actions.py:65-95`). The owner kept `answer` for these on purpose (`GOALS.md:154`). |
| 7 | An intercept that takes a line ends it under its name and the reader is never called; "I buy a torch, then head north." was taken by the exit intercept, stood all, no refusal | **confirmed** | Run X1: `handled_by: exit`, `stood: all`, refusals noted none, the only model call the fork's narration, coins 1000 to 1000, 180 minutes walked, a fork question left open. The door is much wider than this case shows: section 3.1. |
| 8 | Every plan with an `other` step raises the audit (two required calls, up to two more readings); with the ruling at least four required calls before any prose | **partly** | Right: `engine/intent_audit.py:247-248, 352-366`, `config.py:78`, `data/rules/budget.yaml:45-48, 67`. Run C3: `ActionPlan, AuditMeaning, AuditVerdict, ActRuling`. Off: four is the usual case, not a floor. Three when a kept ruling is reused (`engine/act.py:796-799`; the report says so). Five when the reading is corroborated, which happens whenever an improvised step with a mark or force follows another such step within the reader's three turns (section 3.3; run C8b: two `ActionPlan` calls). The two audit calls are skipped when the plan holds a step that cannot happen (`intent_audit.py:353, 362-363`), and the flag is read after `fix` has dropped an other that only restates another step (`intent_audit.py:341, 203-204`). Run C8c: when the audit's own call fails, the improvised line does not run: `audit_unsure`, a clarify operation, the fixed line "I'm not sure what you meant. Could you say it another way?". |
| 9 | A step an operation, in order; a refusal stops later steps only for the 27 kinds with `needed_by_rest` (not other); unreached steps are not told, though the tail records `not_started` | **partly** | Right: run C9a (a refused pick-up, then a talk: the talk never ran, the page held only "No rope lies here to take.", `deed_outcomes` says `talk: not_started`, `stood: all`); run C9c (an unsettled other, then a look: the look ran). Off: the kind's flag is the default, not the whole rule. 25 call sites pass `needed_by_rest=False` and 3 pass `True` (`grep`), and a refused pick-up followed only by walk-on kinds does not halt (`world.py:3139-3140`; run C9b: the look ran). A question asked, a failed operation and a fight beginning also stop the rest, as the report's own section 2 says. |
| 10 | `run_step` hands every step of the ordinary reading the whole typed line; only trial readers and the sale-buyer answer set a step's own clause | **confirmed** | Read `world.py:3976`. Runs C9a to C9c: a spy on the handlers shows each one given the whole line. `grep` of `_source_clause =`: 33 sites in 22 files. Those I traced sit behind switches that ship off (`INVESTIGATION_EVIDENCE`, `COMPOUND_ROUTING`, `DECLARATION_READING`, `LOCAL_JOURNEY_AUTHORITY`, `SPOKEN_COMMITMENTS`, `PACK_OBSERVATION`, `LODGING_AGREEMENTS`, `bind_typed_trades`, the deed-first and contract pilots; `shared_road.active` is false in the authored world), plus `scenes/inventory_actions.py:1963`, which sets the whole earlier line, not a clause. Small print: the "whole line" can be the kept prefix past the cap, or "earlier line - this line" after a clarify (`world.py:3798, 3936, 5301`). |
| 11 | 24 ledger kinds living one turn; the saved record keeps 200 operations (5 or 6 a one-step line), is outside the digest, and has no general reader that binds a step | **confirmed** | Read `engine/ledger.py:14, 21-58, 91-92`, `budget.yaml:19`, `storage/campaign.py:999-1003`, `storage/statehash.py:35-36`. Runs: C3 committed 5 records, C4a 6. `grep` of `load_operations`, `recent_inputs`, `inspection_focus`, `find_operation`, `deeds_for` outside tools: the recovery at load, the reader's context, the inspection focus, the custody and quarry look-backs, the recorder, and trial modules. `deeds_for` has no caller but tests. |
| 12 | A model call is made with no operation open, or inside `asked_operation` for a task in `asked_outside` (stand down, run again); anything else inside an operation must be one of 17 names in `RECORDED` | **partly** | Right: 34 names, 17 names, `engine/asked.py:129-145`, `llm/gateway.py:204-213`, `engine/operation.py:140-147`. Run C3: `on_other` and `act.act` each ran twice for one step. Off: (a) a call passed `outside=True` is asked outside whatever its task (`asked.py:144`, `gateway.py:196, 211`; used at `scenes/audit_actions.py:303-304`, `engine/act.py:315`, `engine/improv_material.py:98`, `engine/registered_opening.py:84`, `scenes/physical_request.py:251`). (b) A call inside a telling operation (passage, round, aftermath, goddess, opening) is not counted at all (`operation.py:137, 146`). (c) The 17-name rule is held by what one test's session plays (`tools/sim/prepared_470_test.py:116-133`: a board read, a purchase, a talk, a look, an attack, a round) and by per-feature tests. It is not a static check. A call added inside an operation on a path that session does not play is not caught there. |
| 13 | "Logged and counted" is `refusals.note` and the turn log row; both are files beside the game, not in the save, and nothing in play reads them | **confirmed** | Read `engine/refusals.py`, `engine/turnlog.py:62-73, 110-174`, `tools/latency.py:815-833`. `grep` of readers: `turnlog.py:317`, `world.py:2346, 2387, 4620` and no other. Runs X1 to X4 and section 3.1: a swallowed line is `stood: all` with no refusal. |
| 14 | The shelved compound reader (c170): a source for each part, sources must cover the line in order, a part may name an earlier part; off behind an environment switch; never measured | **confirmed** | Read `config.py:124`, `scenes/compound_routing.py:135-146, 266-271, 308-316`, `scenes/compound_turn.py:20-26, 186-190`, `docs/design/63_lines_of_several_actions.md:89-92, 112-113`. `docs/design/64_rebuild_handoff/A_codex_docs.md:500` agrees ("shelved and unmeasured"), and no file under `docs/measure` names it. Not in the report: the owner's D36 removes it (section 3.6). |

## 3. What the report missed or put too weakly

### 3.1 The exit door takes a single improvised act that only NAMES a gate, a road or a wall (HONOR, the worst door here)

The report shows the exit intercept swallowing a second clause ("I buy a torch, then head north.") and files the door
as the owner's to reopen. Both are too weak.

- The test is `engine/exits.py:104-132`: a compass word, plus either one of the leaving words (`exits.py:24-28`:
  head, go, walk, leave, ride, travel, follow, take, out, exit, off, onto, along, and more) or one of eight road words
  (`exits.py:30`: gate, road, path, track, trail, highway, way, route). The verb of the line is never read. The guards:
  a question mark or question word, a named place of the world, a fight, a dungeon, and words said to someone the
  scene recognises (`scenes/exit_actions.py:46-63, 97-105`).
- Played, each in a fresh campaign `[run: fc_exitplay_test.py]`:
  - "I bar the south gate with a cart." : `handled_by: exit`, the character walked to `south_fields` (20 minutes).
    Reader called 0 times, ruling called 0 times, no refusal, `stood: all`.
  - "I climb onto the east wall and look out." : `exit`, 144 minutes walked, "The road forks: ... Which way?".
  - "I nail a notice to the east gate." : the same.
  - "I pile crates against the north gate." (in `fc_doors_test.py`): `exit`, 180 minutes walked, a road event and a fight.
- Read only `[run: fc_exitwords_test.py]`: also taken are "I throw a stone down the road to the south." and "I sit by
  the east gate and beg for coin.". Not taken: "I chalk an arrow on the wall pointing east.", "I spit toward the
  north.", "I watch the King's Road for riders.".
- After such a line a fork question may be open. It then takes every line until one names a road or turns back, and
  the third that names none walks the first road (claim 6).
- The owner has already ruled on this door. Doc 77, fault 4 (f884), "second draft, approved by the owner 2026-12-06":
  behind its own key `exit_shortcut_aside`, off as shipped, the exit intercept takes no line and the reader reads it
  (`docs/design/77_engine_fault_fixes.md:805-866`). It is not built: no `exit_shortcut_aside` in any `.py` or `.yaml`.
  Doc 77 lists only lines of several acts; the single improvised act is the same rule and is not among its cases.
  The report read neither doc 77 nor this ruling (its seam 4 says the door "is the owner's to reopen").

### 3.2 The road option is live for every player, and it is a shipped per-step source field (the report has this backwards)

- `data/rules/road.yaml:10` `condition_needs: false` switches off only the condition's weight. `road_rescue.option`
  (`engine/road_rescue.py:70-83`) and the reader's part (`world.py:5215-5220`) read no switch. Aid stops are an
  ordinary road happening (`road.yaml:28` `aid: 10`).
- Run `fc_road_test.py`, switch as shipped: the option is offered (`condition: ''`); the reader's schema holds
  `road_option` and `method_source`; the request holds "ROAD OPTION"; `act.act` is called from `world.py:4125` with the
  whole line as both the words and the text.
- So claim 3's "trial" and the report's "inert without their switch" (its section 1.5) are wrong here, and its
  section 2 line "A step has no words of its own" has one shipped exception: `method_source` is a verbatim copy of the
  method clause (`scenes/road_reading.py:12-15, 36-45`), checked word for word against the typed line (`quoted`,
  `road_reading.py:86-90`; `fits`, `93-104`), and shown to the audit (`plan_line`, `road_reading.py:24-33`). A failed
  check ends in the fixed line "Your action could not be settled." (`world.py:3990-3992`). The gm fact check found the
  same binder live (`gm.fc.md` 3.4).

### 3.3 A second improvised line costs a second reading, and a bare "again" can be asked back (always on, c160 and c172)

- A step with a `mark` or `force` is kept as a "decision" on its operation (`engine/interpreter_context.py:238-278`;
  an other with neither leaves none, `234, 246-247`). It is kept even when the act was refused.
- `repeats_choice` (`interpreter_context.py:281-305`) compares only the kind, the place of a move, and six referent
  slots. The mark is not compared. So ANY later `other` with a mark or force, within the reader's three turns, counts
  as "repeated mechanical choice" (`world.py:5263-5267`).
- Then a second full reader call is made WITHOUT the recent turns (`world.py:5269-5276`), and unless it is a repeat of
  the last turn it REPLACES the first reading (`world.py:5290-5296`).
- Run C8b: the second improvised line with a mark made `ActionPlan, ActionPlan, AuditMeaning, AuditVerdict, ActRuling`.
  The report's own run A2 shows it too (`turns.sample.jsonl`: `corroboration: repeated mechanical choice`) and the
  report does not remark on it.
- When the second reader says the line only repeats the last action and reads it as `other`, and it is no exact
  repeat, the plan is emptied and the world asks back (`world.py:5297-5304, 3807-3812`, "A repeat with no usable
  antecedent cannot spend a turn as an improvised action"). Run C8d: "I keep at it." ended in `audit_unsure` and a
  clarify operation; the ruling was never asked.

### 3.4 In a fight an improvised line is honored by a second, separate resolver, not "one of ten kinds" only

- `CombatIntent.kind` has `other` (`llm/contracts.py:1426`). `scenes/combat_scene.py:1103-1105` reads what the player
  is after (`read_effect`, `combat_scene.py:173-184`: by embeddings, else by words, else `distract`) and
  `engine/combat_improv.py` rolls it and applies one of eight effects from data (`data/rules/combat.yaml:92-114`).
- So the report's H9 is right that no fight line reaches `act.act`, and silent that the fight already has its own
  improvisation, with a closed list of effects and its own odds. A design must count two mechanisms, not one.
  `act.md:215` has it.
- "Combat on the one ruling" (doc 43) is written and waits on the owner (`docs/design/00_start_here.md`, section 3.3).

### 3.5 A durable record of an improvised act already exists (REMEMBER)

The report's line 8 and R1 say the spine has no general place where what was done becomes durable state with
mechanical force. For an act that is rolled, or that makes or changes something, the act already writes one, through
the scene's event bus:

- `ws.notice(Acted(...))` (`engine/act.py:1211, 1249-1251`; `scenes/world.py:245-260`) goes to
  `Reactions.ledger` (`engine/reactions.py:138-154`; `data/rules/reactions.yaml:86-88` `ledger: true`), which appends a
  row to the world's deeds (`engine/deeds.py:25-46`; cap 300, `data/rules/events.yaml:35`) and calls
  `events.after_deed` (`acted` is in `relevant_deeds`, `events.yaml:34`). The deeds table IS in the state digest
  (`storage/statehash.py:30`), unlike the operation record.
- Run `fc_deed_test.py`: "I pry up a loose floor plank by the door." with a ruling that needs a part: the save then
  held the deed `{kind: acted, what: 'the loose plank: A loose floor plank.', degree: success, by: player, place, minute, seq}`,
  three journal rows, a `made` ledger row and a new part in the registry. The reader's mark was NOT written (claim 5).
- The spine's own check path publishes deeds too: `Persuaded`, `LieCaught`, `CaughtSpying`
  (`scenes/check_actions.py:174-178, 204-205`), which feed memory, trust, standing and heat.
- Limits a design should know: the deed's `what` is free text; `Acted` carries no witnesses and no target at the main
  site (`lasting.md` has this); `deeds.log` drops the row silently when the save has no world state yet
  (`engine/deeds.py:38-41`; my probe's test campaign had none until I made one).

### 3.6 Owner rulings and an approved plan the report's constraints leave out

- **D30, owner, 2026-12-09**: "No switch. A build replaces what it changes in the same feature. Nothing is built as a
  second path behind a setting" (`docs/design/72_engine_plan.md:211-212, 3898`). The report's constraint 12 cites only
  the older rule that a measured change ships behind a key (`GOALS.md:161`).
- **D34, same day**: "pause new features" on handlers due to move; fixes for faults players meet continue
  (`72_engine_plan.md:3902`).
- **D36, same day**: stage 0 removes the 50 switched-off features after B3 lands and before B5
  (`72_engine_plan.md:85, 1642-1665, 3903`), compound routing among them (`:1686-1687`). The report's seam 5 leans on
  "the check exists: `scenes/compound_routing.py:135-146`". That file is scheduled to leave the tree.
- **Doc 40, "What the turn did"**, approved by the owner 2026-11-22 (`GOALS.md:163`): every outcome one fact, the
  bus's events made rows by one subscriber, "what a step did is its kind, its result and its rows". Step 0 is built
  and steps 1 to 6 are not (`docs/design/00_start_here.md:157`). The report read it in full and does not list it among
  the prior attempts, though its seam 6 proposes much the same projection.
- `plan72.md`, `reading.md` and `act.md` carry D30 and D34. The turn report alone does not.

## 4. Smaller notes

- One more ask-back on the spine that I read and did not run: `focused_inspection` (`scenes/part_actions.py:606-660`,
  always on). When the last line was an acknowledged inspection of a clue, or the character stands at one, a line
  whose first sentence holds "it", "them" or "their" and that reads as several steps, or as a step with a mark or
  force, returns False and the world asks an inspection question instead of running it (`world.py:3913-3916`).
- The marks list is shared: the pulse, events, stakes, the town's memory and road events write the same 12 slots
  (`engine/pulse.py:885`, `engine/events.py:699, 1238`, `engine/stakes.py:185`, `engine/town_memory.py:62-63`,
  `scenes/road_actions.py:821`), so a player's mark can be pushed out by the world's own.
- Not checked: the report's sections 7 (beyond claim 12), 10 and 12 except where a claim rests on them; its budget
  arithmetic; its play-log quotations; anything under `C:/Users/tstil/`.

## Changes

2026-12-22 03:11 +0000 | claude fable 5.2 | written as the fact check of the turn area's survey report, for the design session
