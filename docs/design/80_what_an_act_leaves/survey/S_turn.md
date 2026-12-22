# Survey: the turn spine, from typed line to commit (area "turn")

Checkout: `/home/user/dnd_ai`, HEAD `51223b4`. Read-only. Line numbers are as of this checkout.
Abbreviations: `W` = `scenes/world.py`. "op" = an Operation (`engine/operation.py:30`). "reader" = the interpreter call
`interpret_action` (`W:5103`).

How claims are marked:
- `[read]` read in the code at the lines given.
- `[run]` shown by one of four scratch scripts that drive the real engine with the suite's stand-in model (`simlib.Stub`).
  Scripts and their outputs are in `session-scratch/survey/turn_exp/` (`spine_a..d_test.py`,
  `spine_a..d.out.txt`, `turns.sample.jsonl`). The engine is real, the model's answers are scripted, so a `[run]` claim proves
  what the engine does WITH a given reading; it proves nothing about how often the real model gives that reading.
- `[doc]` taken from a document or a play log, with its path and line. Docs here go stale; where I checked the code I say so.
- `[mine]` my judgment.

No fact in this report comes from the user's stored memory.

Nothing in the repository was edited. Saves and logs of the scratch runs went to the scratch folder (MERAVIA_SAVES,
MERAVIA_LOGS); `git status` was clean after each run.

---------------------------------------------------------------------------------------------------------------------
## 0. The answer in ten lines

1. A typed line meets three kinds of door BEFORE any model reads it: an open question's handler, a fight, and 14 intercepts.
   Whichever takes it takes it whole. The rest of the line is never read and nothing says so (`W:3631-3656`) `[read][run]`.
2. If no door takes it, ONE model call reads it into a plan of up to 15 steps, each a kind out of a closed list of 41 with
   free-string slots (`llm/contracts.py:470-496`, `engine/actions.py:77-193`, `data/rules/interpret.yaml:3`) `[read]`.
3. Anything the reader cannot name is the kind `other`. `on_other` hands it to the one ruling, `act.act` (`W:7339-7356`).
   That is the only general path on which an unintended input is ruled on and may commit typed state `[read]`.
4. Two things on the spine divert an improvised step away from that ruling: a `checks` field on the step
   (`scenes/check_actions.py:109,145-149`) and a misreading into one of the other 40 kinds `[read][run]`.
5. The reader's own `mark` field is written to the place as a lasting fact with no ruling at all, and it is written even
   when the step was refused (`W:4138-4139`, `W:4490-4495`) `[read][run]`.
6. Every step is its own operation: one transaction, one saved record, committed apart, in order (`W:3000-3019`,
   `W:1803-1991`) `[read]`.
7. What a step did is recorded as ledger rows of 24 declared kinds (`engine/ledger.py:21-46`). Those rows live one turn
   (`engine/ledger.py:14`). The saved copy keeps the last 200 operation records and is outside the state digest
   (`data/rules/budget.yaml:19`, `storage/statehash.py:35`). Its readers are a recovery at load, the reader's three-turn
   context and a few features that look one line back (6.2); nothing general reads it to bind a step `[read]`.
8. So the spine has no general place where "what was done" becomes durable state with mechanical force, and no general
   gate where durable state binds a later step. Each of the 41 handlers does its own `[mine, from 1 to 7]`.
9. "Logged and counted" is `engine/refusals.py` plus `engine/turnlog.py`: log files beside the game, by kind. A swallowed
   clause, an unruled mark and a dropped later step are all logged as a line that stood (`stood: all`) `[run]`.
10. An improvised line costs at least four required model calls before any prose (reader, two audit calls, the ruling),
    because the kind `other` always raises the audit (`engine/intent_audit.py:247-248`) `[read][run]`. The ruling's call is
    saved only when a kept ruling for the same act in the same circumstances is reused (`engine/act.py:796-799`).

---------------------------------------------------------------------------------------------------------------------
## 1. The full ordered path of one typed line

### 1.1 Before the turn

| # | Where | What |
|---|---|---|
| 1 | `W:1297-1315` `run()` | The loop: `console.ask(main=True)`, private `#help`, quit words, then `self.play(text)`. |
| 2 | `W:1590-1647` `play()` | One path for a typed line and a pane command (f721). Admits the input's receipt (`received_input`, `W:1555-1578`; only when the client sent a request id or the save is a contract pilot), checks the character's save row (`customer_rows`, `W:1545-1553`), `turnlog.begin`, then `self.turn(line)` for a typed line (`W:1642`) or `command_input` for `#` and pane actions (`W:1638-1640`), then `close_input` (`W:1644`). |

### 1.2 `turn()` (`W:2898-3068`)

| # | Lines | What | Operation |
|---|---|---|---|
| 3 | `W:2913`, `W:1474-1514`, `W:1767-1781`, `W:1791-1795` | `input(text, "line")`: the line's fields start fresh (`begin_line`), the write fence is armed (`store.arm(True)`), the input is counted (`meta.steps`, `meta.story_steps`), the dice streams restart from seed, count and the line's text (`streams.begin`), the budget opens (`budget.open()`). No question may be read inside it (`questions.fence()`, `engine/questions.py:407-426`). | none |
| 4 | `W:2914-2918` | `ledger.begin()`: the turn's record starts empty. | none |
| 5 | `W:2920-2940` | Trial step sources, all off as shipped: contract pilot (`store.contract_pilot`, `storage/campaign.py:328,408`), deed first (`config.deed_rules_enabled()`, `config.py:25-30`). | none |
| 6 | `W:2931-2932`, `W:748-759` | `take_up_acts(text)`: the oldest act this character left waiting for its ruling is ruled on FIRST, in an operation `act:waiting` of its own, before the new line is read (f596). | `act:waiting` |
| 7 | `W:2941-2967` | The `line` operation: `asked_operation("line", text, _line)` runs `take_line(text)` (`W:3587-3657`). See 1.3. True: the line was taken whole. None: nothing touched it, the operation is void (no record). False: a question was let go, and the reader must still read the line. | `line` |
| 8 | `W:2976-2978`, `W:2770-2788`, `W:3659-3970` | Not taken: `understood(text)` runs `understand(text)` OUTSIDE any operation and any transaction (f470). See 1.4. Returns the plan, None (the world asked a question back, in a `clarify` operation of its own), or False (the reader failed: the line is not taken). | none (`clarify`, `board`, `action:go` may open inside it) |
| 9 | `W:2995-2998` | `deed_history.accept(plan, ...)`: every step is given a key (submission, occurrence) and its intent as read is kept for the record (c175, always on). `line_plan` keeps every step read (f715). | none |
| 10 | `W:3000`, `W:2403-2444`, `W:2446-2501` | First step: `execute_deed(0, plan, text)`. `prepare_step` (reads only, outside any operation; per-kind hook `prepare_<kind>`: three exist, `prepare_talk` `W:2503`, `prepare_ability` `scenes/field_actions.py:56`, `prepare_give` `scenes/inventory_actions.py:1252`), then `asked_operation("action:<kind>", text, resolve, keep=plan)` whose body is `run_step(0, plan, text)` (`W:2434`, `W:3972-4151`). See 1.5. | `action:<kind>` |
| 11 | `W:3005-3009` | If the first step did not stand and no prepare of its own stood (`action:go`, `action:handin`), the line is not taken: `line_outcome(False)`. | |
| 12 | `W:3010-3019` | `run_passages()`; then each later step in order: stop when a fight began or `self.halted` (`W:3013-3015`); `execute_deed(i, ...)`; `run_passages()`; break if the step's operation did not commit (`W:3018-3019`). | `action:<kind>` each |
| 13 | `W:3020-3038`, `W:4453-4488` | Several steps: their narration was buffered (`self.buffering`, `W:3919`, `W:4787-4794`) and is told as ONE passage operation after them all. `flush` joins the events with "THEN:" (`W:4478-4479`). A passage that fails is replaced by a plain stand-in line and undoes nothing (`W:3030-3036`). | `passage` |
| 14 | `W:3042`, `W:4153-4173` | `after_steps`: outside any operation, says what the 15-step cap left undone. | none |
| 15 | `W:3043-3051` | The world's own operations, each failing alone and silently: `world` (dungeons, the pulse, obligations lapsing, `W:4175-4183`), `arrival`, `law`. | `world`, `arrival`, `law` |
| 16 | `W:3054-3060`, `W:3070-3092` | The `tail` operation: `op.deed_outcomes = self.deed_outcomes()`, `meta.turn += 1` when a plan ran, `turn_ticks` (road resumed, hires, mentor, deferred calls, banter, collapse, the silent check `W:3089-3090`, `save_player`). | `tail` |
| 17 | `W:3062-3065` | After the tail: `take_up_rulings` (a deed waiting on a situation), `situation_births`, `say_remarks`. | `situation:waiting`, `parts`, `remark` |
| 18 | `W:3067-3068`, `W:2882-2887` | `ledger.end()`: the rows become "the last turn's". `line_outcome()`: True when no operation of the player's failed, "part" when one failed and another had done something, False when nothing was done. A REFUSED step counts as stood. | |
| 19 | `W:1495-1513`, `W:2233-2257`, `W:1695-1703` | `input()` unwinds: `carry_out` (untold facts carried to a later passage, f875), fence down, count given back if nothing stood (`W:1504-1505`), budget closed, then the one closing line: `failed_line`, `part_line`, the SILENT line, or none. | `carry` |
| 20 | `W:1705-1734` | `close_input`: the turn-log row is written (`turnlog.end`, `engine/turnlog.py:110-174`) with `deeds`, `failure`, `crash`, `stood`, `stand_in`, `ops`, `budget`. | |

A one-step interpreted line commits 5 or 6 operation records (`action:<kind>`, `passage` when one was told, `world`,
`arrival`, `law`, `tail`; a `board` or `carry` record when due). The four world operations commit a record even when they
wrote no row. A two-step line committed 7; a line a door took committed 2 (`line`, `tail`)
`[run: spine_a.out.txt every case; spine_b B6; turns.sample.jsonl rows handled_by answer:fork]`.

### 1.3 `take_line()`: the doors before the reader (`W:3587-3657`)

In this order `[read]`:

| Order | Lines | Door | How it decides | Shipped |
|---|---|---|---|---|
| a | `W:3599-3608` | A quest hand-over question | data on the stored question | set only by the deed-first trial (`scenes/deed_first.py:30-45`), off |
| b | `W:3609-3622` | A purchase choice question | `inv.RULES verify_purchase_authority` | off (`data/rules/inventory.yaml:15`) |
| c | `W:3623-3629` | A place-effect choice | `IMPROVISED_EFFECT_CHOICES` | off (`config.py:17`) |
| d | `W:3631-3645` | ANY other open question that is not `clarify`: cleared, then `questions.lets_go(...)` decides whether the line lets it go (`engine/questions.py:255-273`), else `on_answer_<kind>(asked, text)`. | `data/rules/questions.yaml:20-39`: 13 kinds say `answer` (every line is its answer): discard, give_wanted, enchant, allocate, orenna_name, orenna_ruin, executioner, seal, fork, reforge_keep, reforge_take, law, yield. 6 kinds may be let go by a bare command or a deed of the player's own: sale_buyer, deal_which, wait_long, site_investigation, wait_hours, coin_for. The tests are word patterns (`engine/questions.py:61-243`). What an `answer` kind does with a line that is no answer is its handler's: a yes-or-no kind returns None and the line is then read as new after a `dropped` line (read: `on_answer_discard`, `scenes/inventory_actions.py:568-573`); a kind that needs a particular answer asks again and takes its own default at the third such line (read: fork takes the first road, `scenes/exit_actions.py:217-225`; the watch's question searches the line for words such as pay, coin, slip, explain, run and at the third miss picks "run", `scenes/law_actions.py:522-536`). | on |
| e | `W:3646-3647`, `W:3576-3585` | A fight: `self.combat.turn(text)`. One `CombatIntent` a round, kind out of 10 (`llm/contracts.py:1425-1435`). | the fight's own reader | on |
| f | `W:3648-3656` | The intercept table, first taker wins: errand 10, deal 20, trial 30, party 40, camp 50, mentor_quoted 60, mentor_named 70, spell_book 75, hire 80, farewell 85, exit 100, mentor_quoted_late 106, mentor_named_late 107, hire_late 108 (printed by `scenes/intercepts.describe(WorldScene)`; 14 entries). | Word tests; the party and the camp also ask a small model call inside the `line` operation (`scenes/party_actions.py:88,105-106`, `scenes/camp_actions.py:296`; both tasks are on the ratchet list, `tools/sim/prepared_470_test.py:31`). | on |

A door that takes the line calls `took(text, name)` (`W:3511-3516`): one turn-log row under its name, any `clarify`
question cleared, `meta.turn += 1`. The interpreter is never called for that line.

### 1.4 `understand()`: the reader, the repairs, the audit (`W:3659-3970`)

312 lines, 27 reads of 12 distinct switches, every one of which ships off (count by script over the function's source;
switch values in section 9). The shipped path is:

1. `W:3680`, `W:3731-3735`: a pending `clarify` question. If the new line is a deed of the player's own
   (`questions.own_deed`), the question is let go and the line is read alone (f713). Else the line is read WITH the earlier
   one: a hint to the reader (`W:3780-3782`) and the two texts joined as `"<earlier> - <now>"` for every later reader of the
   words (`W:3798`).
2. `W:3738-3749`: `placement_play.prepare`: inert unless a pilot enrolled the save (`scenes/placement_play.py:102-105`).
3. `W:3800-3806`: `plan = self.interpret(text)` (`W:5103-5340`). One call, `interpret_action`, temperature 0.2, schema
   `ActionPlan`, two tries (`W:5238-5239`; `llm/gateway.py:184-242`). It is shown this town's places, the people here and a
   few elsewhere, catalogues chosen by meaning (`engine/candidates.py`), and the last 3 turns of this character as excerpts
   (`W:5167`; `engine/interpreter_context.py:102-134,213-226`; `data/rules/interpret.yaml:25`). A second, independent reading
   is made when the first repeats a prior choice or copies earlier wording (`W:5263-5300`, c160/c172, always on).
4. `W:3819-3822`: `conditional_inspection(text)` (`scenes/part_actions.py:507-520`, word patterns, always on): may ask back.
5. `W:3911`: `plan = self.repair(...)`: 23 plan repairs in declared order (`scenes/plan_repairs.py:131-149`; table printed by
   `plan_repairs.describe(WorldScene)`). Each moves a field, changes a kind or drops a step by word patterns over the line.
6. `W:3913-3916`: `focused_inspection` (`scenes/part_actions.py:606`, word patterns, always on): may ask back.
7. `W:3920`: `audit_plan` (`scenes/audit_actions.py:162-214`): see 3.3. May return None after asking back.
8. `W:3963-3966`: when the reader listed more than 15 actions, a `not_done` ledger row is added for the rest. This `ledger.add`
   runs outside any operation, so the row belongs to no operation's record.
9. `W:3970`: the plan.

Failure of the reader (`LLMError`, or any exception) is caught by `understood` (`W:2770-2788`): the line is not taken,
nothing is committed, the input's count is given back (`W:1504-1505`), and the player reads one of the
`turn_not_taken` lines (`data/rules/failures.yaml:6-14`).

### 1.5 `run_step()`: one step (`W:3972-4151`)

In order `[read]`:

| Lines | What | Shipped |
|---|---|---|
| `W:3976` | `text = step._source_clause or self.line_text or text`. `_source_clause` is set by the trial readers (grep: `compound_routing.py:315`, `declaration_play.py:100`, `local_journey.py`, `material_declaration.py`, `physical_request.py`, `spoken_commitment.py`, `support_actions.py`, `pack_observation.py`, `deed_first.py`, `contract_turn.py`, `typed_market.py`, `agreement_reader.py`, `object_inspection.py`) and by one answer handler that builds its own step (the sale's buyer, `scenes/inventory_actions.py:1963`). No step of the ordinary reading has one. So every step is handed THE WHOLE TYPED LINE. | on |
| `W:3979-3985` | The operation is told the step's aim (`aim_of`) and decision; `self.step`, `self.plan_now` set. | on |
| `W:3986-4051` | Fourteen branches that take a step by a private attribute a trial reader put on it (`road_option`, `_deed_first`, `_placement_choice`, `_declaration_choice`, `_support_choice`, `_pack_viewer`, `_local_route_blocked`, `_compound`, `_custody_return`, material guards, `_physical_request`, `_unconfirmed_placement`, `_agreement`, `_purchase_declaration`). | inert without their switch |
| `W:4052-4070` | Typed trades. | off (`inventory.yaml:13`) |
| `W:4072-4081` | Record inspection for search, look, other (`inspect_private_record`, `scenes/part_actions.py:942`): only where a part of the place carries confidence data. | on, rarely reached |
| `W:4083-4107` | A watch on a quarry (`approach`), encounter plans only. | on |
| `W:4108` | `search_quest_site`. | on |
| `W:4110` | `run_checks(intent, text)` (`scenes/check_actions.py:89-149`). TRUE MEANS THE HANDLER IS SKIPPED. See 3.2. | on |
| `W:4112-4115` | A kind not in `actions.BY_KIND`: a debug line, `halted = True`, return. Unreachable through the reader (the kind is a closed Literal). | on, dead in practice |
| `W:4118-4121` | `other` on a road with a need: `perform_road_aid` (`scenes/road_actions.py:661`). | on |
| `W:4129` | THE DISPATCH: `getattr(self, f"on_{intent.kind}")(intent, text)`. | on |
| `W:4130-4131` | An act the ruling could not settle: return (no time, no mark). | on |
| `W:4136-4137` | Beats a check left: narrated. | on |
| `W:4138-4139` | THE READER'S MARK: `if not record_inspection and not intent._improv_outcome_checked and intent.mark.strip(): self.add_mark(...)`. Reached after the dispatch, after a handled check and after a watch (the early `return`s above skip it). Its only guards: a record inspection, and a step that entered `act.act` (`engine/act.py:774`) or road aid (`W:4119`). No test of whether the step stood. See 3.4. | on |
| `W:4140-4145` | Commissions collected; a give or a show hands work in. | on |
| `W:4146-4147` | `self.advance(step_minutes)`: only look 2, talk 2, leave_conversation 0, steal 5, other 5 have a time in the table (`engine/actions.py:195`); the rest take their own. | on |
| `W:4148-4151` | If nothing refused it and nothing left it undone: `_op.did(self.done_of(intent))`, a finished clause from `data/rules/failures.yaml` `done`. | on |

Then the operation commits (`W:1873-1952`): the talk, visitors, fight and player rows are saved with it, `telling.save`,
`store.commit_operation(op)` (`storage/campaign.py:981-1020`), the held lines are released to the page in the order said
(`release`, `W:2048-2076`), and the operation is marked shown.

---------------------------------------------------------------------------------------------------------------------
## 2. How a line of several steps is split, and a step of unknown kind

- **Who splits.** The reader, in its one call. `ActionPlan.actions` is the list, in the order typed
  (`llm/contracts.py:660-694`). The prompt says: "List every distinct action in order (usually one). The first 15 can run.
  For every later action, copy its entire clause verbatim into summary" (`scenes/world_prompts.py:13-14`, the number filled
  from data). The cap is `data/rules/interpret.yaml:3` (`actions_per_line: 15`, the owner's ruling of 2026-11-27,
  `GOALS.md:150`).
- **Past the cap.** `limit_actions` keeps the first 15 and keeps the rest as `dropped` (`llm/contracts.py:684-694`). Their
  words are located in the typed line; if a dropped step's summary is not a verbatim clause of the line, the whole reading
  is REJECTED as invalid (`llm/contracts.py:705-729`, the `raise` at 728) and, after two tries, the line is not taken
  `[run: spine_b B5: "interpret_action: no valid response after 2 attempts", page "Nothing's changed. Say it again."]`.
  When the reading is accepted the player reads `"15 things at a time. Left undone: ... Say them again when you're ready."`
  (`W:4165`), a refusal of kind `undone` is logged (`W:4168`), and the narrator is told (`W:3963-3966`).
- **A step has no words of its own.** `ActionIntent` holds a kind, free-string slots (destination, target, speech, seek,
  ware, ability, item, mark), count, checks, force, wait fields and a `summary` in the reader's own words
  (`llm/contracts.py:470-496`). Nothing is copied from the line. `run_step` gives each step the whole line (`W:3976`). Doc 63
  names this as requirement R2, "Today: No. Every step gets the whole line" (`docs/design/63_lines_of_several_actions.md:36`)
  `[doc, confirmed in code]`.
- **Order and commit.** One operation a step, in order, each committed before the next begins (`W:3012-3019`). This is the
  owner's Bundle C ruling ("each action of a typed line is its own operation, committed apart", `GOALS.md:230`).
- **What stops the rest.** (a) A fight began, or `self.halted` (`W:3013`). `halted` is set by a refusal of a kind whose
  `needed_by_rest` is true (`W:3135-3142`; 27 of the 41 kinds: move, explore, search, talk, buy, sell, pick_up, give,
  retrieve, equip, forage, craft, work, harvest, join_guild, accept_quest, train, learn_ability, delve, leave_dungeon,
  commission, attack, release, hand_over, steal, unlock, haggle), by a question asked (`ask_next`, `W:3531`), or by a failed
  operation (`abandon`, `W:2330-2331`). (b) The step's operation did not commit (`W:3018-3019`).
  The 14 kinds that never hold back the rest: look, leave_conversation, ability, use, drop, show, discard, store, board,
  abandon_quest, wait, pray, gamble, OTHER (counted from `engine/actions.py:77-190`). So a failed, refused or unsettled
  improvised step never holds anything back `[run: spine_b B6: the wedge was refused and the walk still ran]`.
- **A later step that was held back is not told.** `[run: spine_d D1]` "I pick up the rope, then ask Osric about the roads."
  The pick-up is refused ("There is no rope here for the taking."), `halted` is true, the talk never runs, the page says
  nothing of it, the turn log says `stood: all`. The engine does know: the tail's `deed_outcomes` holds the talk with
  `"fate": "not_started"` (`turns.sample.jsonl`; `engine/deed_history.py:51-82`). The part line that names what did not
  happen is printed only when an operation FAILED (`closing_line`, `W:1699-1703`), never after a refusal.
- **A step of unknown kind.** Cannot come from the reader: `kind: Literal[_ACTION_KINDS]` (`llm/contracts.py:472`), so an
  unknown kind is an invalid answer, retried, and after two tries the line is not taken (as B5). The defensive branch at
  `W:4112-4115` would halt the line with only a debug line; the tail's silent check would then print the SILENT line
  (`W:1693`, `W:3089-3105`). In a fight the same holds for `CombatIntent` (10 kinds, `llm/contracts.py:1426`).

---------------------------------------------------------------------------------------------------------------------
## 3. Where a line with no matching handler ends up

### 3.1 The intended road: `other`, then the one ruling

The kinds table says of `other`: "anything else: narrated as an attempt", 5 minutes, `needed_by_rest=False`, and the reader
is told: "anything else they attempt, done where they stand: fishing, climbing onto a roof or a wall, barring a door,
rigging a snare, swimming, carving a mark" (`engine/actions.py:186-189`).

`on_other` (`W:7339-7356`): three word tests first (a camp asked for, a line that only goes to sleep, reading the marks
where they stand), then `act.act(self, self.acting, intent.summary or text, text)` (`W:7356`, f603, the owner's switch of
2026-11-12, `GOALS.md:185`). The ruling receives the reader's SUMMARY as "THE PLAYER TRIES" and the whole typed line as
"THEIR WORDS" (`engine/act.py:97`). `act.act` is reached from three other places only: a talk marked `force` (`W:5767`), a
search or forage whose subject no rule covers (`W:7358-7365`, called at `W:6839` and
`scenes/inventory_actions.py:1619`, f882), and a road option (`W:4125`, trial).

The act asks its ruling outside the transaction (the operation stands down and runs again: `act.act` was called twice
for one step in `[run: spine_a A1]`), checks it, rolls, and writes through a closed list of changes. That module is
another reader's area. What matters for the spine: when the ruling maps to nothing the engine can write, the page shows
`"Your action could not be settled. Nothing was spent or moved."` (`data/rules/act.yaml:24`;
`engine/act_outcome.py:113-121`), no time passes and no mark is kept (`W:4130-4131`).

### 3.2 Diversion one: a check on the step

`run_checks` (`scenes/check_actions.py:89-149`): `handled = intent.kind in ("look", "other", "search")` (line 109). For such a
step, each of stealth, perception, lore, performance (and insight when a person is the target or the partner) appends an
outcome sentence; then `self.narrate(" ".join(events), text)` and `return handled and bool(events)` (lines 145-149). In
`run_step` that True skips the whole handler block (`W:4110`). So an improvised step that carries one of those checks
is settled by the check's table and NEVER reaches `on_other` or the ruling.

`[run: spine_a A2]` Reading `{kind: other, summary: "hide my purse under the loose floorboard", checks: [stealth],
mark: "a purse hidden under the loose floorboard"}`: `act.act` not called; page "Stealth: failure", a passage, then
"Remembered here: a purse hidden under the loose floorboard"; coins unchanged (1000 to 1000); operation `action:other`
with no rows.
`[run: spine_a A3]` Reading `{kind: other, summary: "juggle three apples", checks: [performance]}`: `act.act` not called;
"Performance: success", "Tips: 21 copper", a `received` row, coins 1000 to 1021.

The three social checks instead turn the step into a talk with the person (`scenes/check_actions.py:111-122`)
`[run: spine_d D2: an other with a deception check and a target became a talk, "Deception: failure", then the reply]`.

The reader is told when to fill `checks`: "stealth - sneaking, hiding, watching or listening without being noticed" and so
on (`scenes/world_prompts.py:40-52`, the `checks:` block of INTERPRET_SYSTEM). How often the real model puts a check on an
improvised step is not measured anywhere I found; the reading corpus holds one case with `checks`, a talk
(`data/replay/interp_cases.yaml:1452`).

### 3.3 Diversion two: read as another kind, or changed after the reading

- The reader picks one of 40 named kinds and its handler runs with whatever free strings it wrote. The live reading corpus
  (252 lines, the real model, 2026-11-17): 216 right, 86%; the kind `other` 14 of 20; the repairs changed the model's reading
  about 120 times in 252 lines (`docs/measure/2026-11-17_reading_baseline.md:8-11,19,31`) `[doc]`. These are lines the
  repairs were written against, "so it is the best case" (same file, line 18).
- 23 repairs rewrite the plan by word patterns before any step runs (`scenes/plan_repairs.py:114-127`, `W:4205-4217`): an
  `other` that names praying becomes `pray` (`plan_repairs.py:247-250`), a move to a roof becomes `other` (350-351), a move
  within the place becomes `look` (352-353), a talk becomes gamble, haggle, train or work (217-246), coin offered becomes
  a give (`W:4305-4318`), and steps are dropped (`W:4228-4241`, `W:4365-4399`, `plan_repairs.py:383-404`). Changes are
  recorded in the turn log's `repairs` field, never told to the player.
- The audit (`engine/intent_audit.py:340-410`; `scenes/audit_actions.py:162-214`; `config.AUDIT_ENABLED = True`,
  `config.py:78`). `risk_flags` adds `other_intent` whenever the plan holds an `other` (`intent_audit.py:247-248`), also
  `multi_intent` for two steps or more, money words, an invalid step, an unmatched verb. A flagged plan costs
  `audit_meaning` and `audit_compare`; if the compare says no, up to two more readings (`intent_audit.py:352-366`).
  Outcomes: unchanged, changed (the second reading replaces the plan), repeated, failed (asked back, see 4.2), unsure
  (asked back). `[run: spine_a A1 call list: ActionPlan, AuditMeaning, AuditVerdict, ActionPlan, ActRuling]`.
  A lone `look` left after repairs where no look was read is treated as a failed reading (`fell_to_look`,
  `intent_audit.py:330-337`, f843), which shows `look` is a known sink for a misread deed.

### 3.4 The reader's `mark`: lasting words with no ruling

The reader is told: "mark: if this action leaves a lasting physical change in the place - marking trees, carving
something, hiding an item, building a fire, setting a snare, clearing a path - a short third-person note of it"
(INTERPRET_SYSTEM, `scenes/world_prompts.py:53-55`). `run_step` writes it: `W:4138-4139` calls `add_mark` (`W:4490-4495`), which
appends to `PlaceState.marks` (`storage/campaign.py:71`), keeps the last 12, saves the place and prints
"Remembered here: <mark>".

- It is skipped for a step that entered `act.act` (the act decides its own changes). So the mark is honoured exactly on
  the kinds that have NO ruling.
- It does not look at the step's outcome. `[run: spine_b B3]` a `drop` of a thing not carried is refused ("You aren't
  carrying that.") and the mark is still written: "Remembered here: a lucky coin tucked behind the contract board".
  `[run: spine_b B4]` a `look` with a mark writes "Remembered here: a warning scratched into the door frame": no check, no
  roll, no cost beyond the look's two minutes.
- Who reads marks: the narrator's request ("LASTING MARKS ON THIS PLACE (still there; mention them when they'd be
  noticed)", `W:4814,4839`, `scenes/world_prompts.py:224-225`), two opening tellings (`W:507`, `W:537`), and
  `engine/objects.py:141-160` to keep the narrator from being told a thing twice. No handler or check reads a mark to
  decide anything (grep of `\.marks\b` over engine, scenes, services, npc, storage, llm: 17 hits, all writers or those
  readers).
- Seen in real play: a forged reward on the board was read as `other` with the mark "Altered reward on contract board 1 to
  fifteen silver.", the page showed "Remembered here: Altered reward ...", the narration said "the alteration stands
  clear", and "the quest in the save still has `coins: 750`. No engine path edits a contract's reward; a mark is a memory
  only" (`docs/play/2026-11-24_blind_six/check_t1_t5.md:169`) `[doc]`. A log dragged into a gap left "two text marks and a
  narrated success; no zone, edge, tag or status" for the fight that followed
  (`docs/play/2026-11-24_blind_six/rc_fight.md:32-34`) `[doc]`.

---------------------------------------------------------------------------------------------------------------------
## 4. Every point where a line is swallowed, misrouted, refused with a parser-style line, or falls to a default

### 4.1 Swallowed (part or all of a line is never read, or read and never told)

| # | Where | What is lost | Evidence |
|---|---|---|---|
| S1 | An open question whose row says `answer` (13 kinds, `questions.yaml:21-33`; `W:3631-3645`) | The whole line goes to the question's handler first. A yes-or-no kind lets an unrelated line go; fork and the watch keep it (1.3 d). | `[run: spine_c C3]` "I pile crates against the north gate." at an open fork question: handled_by `answer:fork`, page "Which fork? ...". |
| S2 | An intercept (14, `W:3648-3656`) | Every other clause of the line. | `[run: spine_c C1]` "I buy a torch, then head north." in Parth: handled_by `exit`, no reading, coins unchanged, `stood: all`, no refusal logged. Doc 70 had this as "Read, not run" (`docs/design/70_engine_map.md:314-315`); it is now run. |
| S3 | A fight (`W:3646-3647`) | Everything but one combat action. | `[doc]` "my tracking line was swallowed as a combat turn because a cultist had walked up" (`docs/play/2026-11-15_blind_play_journal.md:338`); doc 63 R12 "What happens to the rest was not checked" (`docs/design/63_lines_of_several_actions.md:46`). |
| S4 | `take_up_acts` (`W:2931-2932`) | Nothing is lost, but an older act is ruled and told before the new line is read. | `[read]` |
| S5 | `distinct_actions` (`llm/contracts.py:666-682`) | A second talk with the same words to the same target. | `[read]` |
| S6 | The repairs and `intent_audit.fix` (`intent_audit.py:192-213`) | Steps dropped as restatements or by pattern. Recorded in the turn log, not told. | `[read]` |
| S7 | The audit's second reading replaces the plan (`intent_audit.py:389-399`) | Whatever the first reading held and the second did not. | `[read]` |
| S8 | `run_checks` (3.2) | The improvised act itself: only its check is rolled and told. | `[run: A2, A3]` |
| S9 | `halted` after a refusal (2, "A later step that was held back") | Later steps, untold. | `[run: D1]` |
| S10 | More than 15 actions | The rest, told as left undone (or the whole line, if the reading is rejected, section 2). | `[read][run: B5]` |
| S11 | A turn that showed nothing (`said_nothing`, `W:3094-3105`) | Detected: SILENT line, refusal `silent`. | `[read]` |

### 4.2 Parser-style lines the spine itself prints

Fixed strings, not the world's voice `[read]`:

| Line | Where | When |
|---|---|---|
| "I'm not sure what you meant. Could you say it another way?" | `scenes/audit_actions.py:324` | The clarify call returned no line. `[run: spine_b B1, B2]` |
| "Still not sure what you mean. Try it in different words." | `scenes/audit_actions.py:287` | Asked once already and the answer is still unread. Seen in play: `docs/play/2026-11-22_blind_two_hours.md:149,230,280`. |
| "Nothing comes of that here. Try it another way, or say plainly what you want to happen." | `W:1693` (SILENT) | The turn showed the player nothing. |
| "15 things at a time. Left undone: ... Say them again when you're ready." | `W:4165` | Past the cap. |
| "Nothing happens. Try that again." and 7 more; "You can't do that, however you put it. Try something else." and 3 more | `data/rules/failures.yaml:6-21`; `W:1736-1748` | The reader or a required call failed; the same line failed twice on the game's own fault. |
| "Never mind the question, then.", "That wasn't a yes or a no. Moving on." and 4 more | `data/rules/questions.yaml:10-16`; `W:3640` | A question let go. |
| "Your action could not be settled. Nothing was spent or moved." | `data/rules/act.yaml:24` | The act's ruling mapped to nothing writable (the act's, reached from `on_other`). `[run: A1, B6]` |
| "The circumstances of that action have changed." | `W:2428` | Trial path only. |
| "Unknown command '...'. Type #help for the list." | `W:4692` | A `#` line only. |
| Handler refusals such as "You aren't carrying that.", "There is no rope here for the taking." | each handler, through `refuse_for` (`W:3116-3142`) | Printed as a plain note. `refuse_for` is the one writer: a `refused` ledger row, the note, the refusal log. |

The clarify question itself is asked in character by a model call (`CLARIFY_SYSTEM`, `scenes/audit_actions.py:14-17`), from
the person spoken to or as a beat of the narrator. `ask_back` (`scenes/audit_actions.py:274-337`) keeps the earlier line and
the question in the save, so the next line is read with it.

### 4.3 Misrouted

- By a door: S1 to S3 above. The fork question is the sharpest case: `on_answer_fork` asks again for a line that names no
  road and on the third such line takes `members[0]` (`scenes/exit_actions.py:217-225`, `questions.yaml:7` `tries: 3`).
  `[run: spine_c C2 to C4]` three lines that named no road ("I head north." after the fork was asked, "I pile crates against
  the north gate.", "Goodbye. I carve my name into the stall.") and the character WALKED to Greyhollow: "You take the right
  fork, the Old Quarry Road."
- By the reading or a repair (3.3).
- By the audit: `absent_known` turns a one-step talk to someone of the town who is not here into a walk to them or a
  refusal (`scenes/audit_actions.py:166-176,216-230`) `[run: spine_a A5]`.

### 4.4 Defaults

- `other` is the default kind (3.1). `look` is where a deed lost by repairs lands (3.3).
- The fork's default road (4.3). The wait's own defaults (`W:7039` on; not read in full).
- A question a handler did not answer and said nothing about: a `dropped` line, then the line is read as new (`W:3639-3645`).
- An act with no ruling waits (`act.wait`, `engine/act.py:800-803`) and is taken up before the next line (S4).

---------------------------------------------------------------------------------------------------------------------
## 5. "A line the game fails to act on is logged and counted": what that is in code

`GOALS.md:43`: "A line the game fails to act on is a bug. It is logged, counted and fixed."

- **The refusal log.** `engine/refusals.py:34-49` `note(kind, text, why, place, turn, asked)`: one JSON row appended to
  `logs/refusals.jsonl` and to the in-process list `SESSION` (declared process state "with no cap",
  `engine/owned.py:138`). Kinds written from the spine: `refused` (every `refuse_for` shown, `W:3131-3134`), `silent`
  (`W:3105`), `undone` (`W:4168`), `audit_failed` and `audit_unsure` and the other ask-back kinds
  (`scenes/audit_actions.py:325`), `clarify_failed` (`audit_actions.py:285`), `model_down`, `bad_answer`, `request_refused`
  (`llm/gateway.py:229-241`), `ruling_failed` (`engine/act.py:995,1080`). `#refusals` shows the last 12 (`W:4618-4620`).
- **The turn log.** `engine/turnlog.py:62-73,110-174`: one row per typed line in `logs/turns.jsonl` with `handled_by`
  (an intercept's name, `combat`, `answer:<kind>`, `interpret`, `command`, `unrecorded`), for an interpreted line the raw
  and final plan, the audit's verdict, the repairs and every reader call, plus `shown`, `stood` (all, part, none),
  `stand_in`, `ops`, `deeds`, the budget, `let_go` or `kept`. A session summary with refusals by kind goes to
  `logs/sessions.jsonl` (`turnlog.py:304-336`).
- **The counts.** `tools/latency.py:815-833` `goal_lines` reads the refusal log and each turn's record for the night's table:
  facades, dead ends, attempts made room for (`made` rows) and said no to (`refused`), parts changed.
- **Both files are diagnostics.** They are beside the game, not in the save; trimmed at `config.LOG_MAX_MB` and
  `LOG_KEEP_ENTRIES` unless `KEEP_FULL_LOGS` (`config.py:73-76`, on during playtesting). Nothing in play reads them
  (readers of `refusals.SESSION`: `turnlog.py:317`, `W:2346,2387,4620`).

What the count does not see `[run]`:
- A clause swallowed by a door: turn-log row `handled_by: exit`, `stood: all`, no refusal (C1). Same for `answer:fork` (C3).
- A mark written without a ruling, and after a refusal: `stood: all` (B3, B4).
- A later step never started after a refusal: `stood: all`; only the `deeds` field says `not_started` (D1).
- An improvised act settled by a check instead of the ruling: `stood: all` (A2, A3).
- A reading that failed outright keeps no text: the row is `handled_by: "unrecorded", text: ""` (`turnlog.py:136-139`) and
  the refusal row's text is the TASK name, not the line (`llm/gateway.py:239`) `[run: B5, turns.sample.jsonl]`. The typed
  line survives only in `logs/llm_calls.jsonl`.
- `stood` measures whether operations committed. A refusal and an ask-back both commit, so both are `stood: all`
  (`W:2882-2887`) `[run: B1, B3]`.

---------------------------------------------------------------------------------------------------------------------
## 6. What the turn record keeps of what was done

### 6.1 In memory, for the turn

- **Ledger rows** (`engine/ledger.py`). 24 declared kinds; `add()` refuses any other (lines 21-46, 91-92). A row carries
  `kind`, free fields (`of`, `say`, `why`, `step`, `what`, `after`, `visible_to`...), `facts` (labels for stand-in lines), and
  the id of the open operation (lines 96-100). Readers: the narrator once (`told`, 132-150), a person answering (`decided`,
  177-180), stand-ins (`W:2312-2320`), the act's ruling for steps of the same line that were refused or failed
  (`engine/act.py:100-129`, f839), the recorder (`engine/recording.py:410`), the reader's context (6.2).
  "Rows live one turn" (line 14): `begin()` clears them (49-50), `end()` moves them to `last` (53-58).
- **The operation object** (`engine/operation.py:29-86`, 55 fields). For the line only, "not saved": `did`, `changed`,
  `transfers`, `undone`, `unsaid`, `settled`, `relief`, `earlier`, `held`, `repairs` (comments at lines 40-58, 79-86).
- **The turn's fields** (`engine/actor.py:82-118`): `line_ops`, `line_failed`, `line_untold`, `line_plan`, `accepted_deeds`,
  `ran`, `halted`, `pending`, `let_go`, `remarks`, `stood`... reset by `begin_line`.

### 6.2 In the save

| Store | Written by | Read by | Survives a load | Cap | Binds a later action? |
|---|---|---|---|---|---|
| kv `operations`: `{revision, ops[], recent_inputs{}}` | `store.commit_operation` at every commit (`W:1921`; `storage/campaign.py:981-1020`). A record is `id, kind, steps, index, text, rows, actor` plus, when set, `deed` (the step's key, role and fate), `deed_plan` (every step as read, on the line's first op), `deed_outcomes` (per step: committed, refused, unperformed, not_started, partial, resolved_differently, awaiting_choice; on the tail op) and trial fields (`engine/operation.py:88-103`; `engine/deed_history.py`). | `recover_unshown` at load (`W:1192-1284`); the reader's context `interpreter_context.previous` (last 3 turns: the line as submitted, 240 characters; the last 3 outcomes; page excerpts; `data/rules/interpret.yaml:25`); the opening's dedupe (`find_operation`, `W:1161`); the recorder and the replay. Features that look back through it (grep of `load_operations`, `recent_inputs`, `inspection_focus` outside tools): the subject of the preceding line's inspection for a line that points back (`scenes/part_actions.py:385,519,629`, c161, always on); a hire's or a holder's "prior events with this player" and "prior utterances" for their brief, the last 3, and a return confirmed only in the very next line (`scenes/custody_return.py:43-61,120-121,228-237`, c169 and c170; reached for hires at `scenes/party_actions.py:1209`, `scenes/quirk_actions.py:244`); a quarry's last sighting and trail find (`engine/observation_answers.py:108-126`, c125 and c126); and trial modules (`scenes/scoped_journey.py:23`, `spoken_destination.py:75`, `support_inference.py:97`, `inference_frame.py:39`). `store.deeds_for` (`storage/campaign.py:960-963`) has NO caller in the game's code. | Yes | 200 records (`data/rules/budget.yaml:19`). At 5 or 6 records a one-step line that is about 33 to 40 interpreted lines, fewer when lines hold several steps, not the "about a hundred typed lines" the comment says `[run]`. | Not in general. Those features use it as a short memory of the last line or the last three events; a fact older than the window is gone from it. Outside the state digest (`storage/statehash.py:35-36`). |
| kv `presentation` | `commit_operation` (lines 1004-1017): the held lines of an operation not yet shown | `recover_unshown`; cleared by `mark_shown` (1030-1046) | Yes, until shown | cleared when shown | No |
| kv `question`, `pending_question:<who>` | `ask_next` (`W:3518-3531`), `save_question` (`storage/campaign.py:919-930`); `pending_clarify` (`W:3533-3545`) | `take_line`, `understand` at the next line; `ask_again` at an open (`W:1410-1419`) | Yes | one per character | YES: the next typed line goes to its handler first. The strongest binding the spine has. |
| `PlaceState.marks` | `add_mark` (`W:4490-4495`) from the reader's `mark` (`W:4138-4139`); also the act's effects (`engine/world_improv.py:190`), the road's old ruling (`engine/ruling.py:306`), and world systems (`engine/pulse.py:885`, `engine/events.py:699,1238`, `engine/stakes.py:185`, `engine/town_memory.py:62-63`) | The narrator's request (`W:4814`; `world_prompts.py:224-225`); openings (`W:507,537`) | Yes | 12 a place, oldest dropped | No: words for the narrator |
| `PlayerState.carried` (f875) | `save_receipt_facts`, `carry_out` (`W:2205-2257`): coin rows and rows written `carry=True` that no passage told | The next passage's "EARLIER, ALREADY SETTLED" block (`W:2127-2146`; `data/rules/purse.yaml:69`) | Yes | 8 (`purse.yaml:68`) | No: words for the narrator |
| kv `story` | `remember_narration` (`W:388`), `save_story` | The narrator (the last 6 passages, `W:1366-1368`), the opening | Yes | 6 passages | No. "What has been shown is not state" (`GOALS.md:230`). |
| `CampaignMeta` steps, story_steps, turn, minutes | `new_input` (`W:1774-1779`), `took` (`W:3516`), the tail (`W:3057`), `advance` | dice, clock | Yes | none needed | Time passes |
| kv `deferred` | `defer` (`W:2722-2729`) | the tail (`W:2731-2753`) | Yes | 3 turns (`budget.yaml:22`) | No |
| table `input_outcomes` (c138) | `received_input` (`W:1555-1578`), `progress` at commit (`W:1922-1924`; `storage/input_outcomes.py:110-128`): per request id, each operation's rows, stood, undone, `did` | another screen's receipt | Yes | 64 a character, 7 days (`budget.yaml:20-21`) | No. Only when the client sends request ids or the save is a pilot. |
| table `event_log` (the journal) | the event bus's subscriber, `canon.bind_journal` (`W:1763`) | `#events` (`W:4508-4512`), memories | Yes | 6000 rows (`storage/campaign.py:209`) | Not by the spine ("the trail, not the state", `storage/campaign.py:209`; "Not event sourcing: the game's state is still the rows above", line 1393) |

What the handlers write beside these (packs, coin, people's memory, entities, act rulings, situations) is other areas'.

---------------------------------------------------------------------------------------------------------------------
## 7. Operations, rollback and the prepared-call rule

- **An operation** (`W:1803-1991`) is `store.in_operation()` (the fence lets its writes through) + one database transaction +
  the session's snapshot (`engine/session.py:249-275`) + a hold over twelve story outputs (`HELD`, `W:1783-1784`,
  `W:1993-2021`): nothing a step says reaches the page until it has committed, and what follows a passage marker waits behind
  that passage (`W:2048-2076`, f464, f722, f790).
- **Failure** (`W:1953-1991`). `LLMError`: rolled back, `last_failure` set. Any other exception: rolled back, written to
  `logs/crash.log`, `last_crash` set (f449). A player's failed operation halts the line; a world operation fails alone and
  silently (f466). `give_back` (`W:2677-2720`) drops the record and the held lines, `session.rollback(op.id)` takes back the
  operation's ledger rows, the map's additions, the scene's private caches and every declared attribute
  (`engine/session.py:277-303`; `engine/actor.py:136-166` ATTRS and HOMES), reloads meta, the player, the fight, the people
  here. The input's count stays (f753).
- **A model call never sits in a transaction unless it is on a shrinking list.** Two legal ways `[read]`:
  1. With no operation open: the understanding (`W:2976-2978`). `prepared_470_test.py:36,132` fails if `interpret_action`,
     `audit_meaning`, `audit_compare` or `clarify` is ever asked inside an operation.
  2. Inside `asked_operation` (`W:2334-2396`) for a task named in `data/rules/budget.yaml:31-41` `asked_outside` (34 names,
     `act_ruling` among them): the gateway raises `NeedAnswer` (`engine/asked.py:129-145`; `llm/gateway.py:204-211`), the
     operation stands down as if it never began, the call is made with no operation open, and the body RUNS AGAIN FROM ITS
     START with the answer served at the same point. The dice streams, the plan's steps, the people here, the player, the
     meta, the refusal log and the pulse log are put back first (`W:2349-2389`). If the re-run asks something else at that
     point it is a fault, `Drift` (`engine/asked.py:134-139`). At most 48 asks an operation (`budget.yaml:42`).
  Any other task called inside an operation is counted (`operation.note_legacy`, `engine/operation.py:140-147`) and must be
  one of the 17 names in `RECORDED` (`tools/sim/prepared_470_test.py:29-35`; the comment there says fifteen, the set holds
  seventeen). `CLAUDE.md`: "that list only shrinks".
- **The fence.** While an input is open every write outside an operation raises (`storage/campaign.py:1077-1119`; armed at
  `W:1795`). The understanding therefore writes nothing; a lazy fill a read makes is deferred to the next operation
  (`save_npc_later`, `flush_later`, `storage/campaign.py:1083-1095`, `W:1867`).
- **Dice.** `streams.begin(seed, count, text)` per input (`W:1779`); a line typed again after nothing stood meets the same
  dice (`W:1504-1505`). Operation ids come from their own stream (`engine/operation.py:182`).
- **A second driver.** `handle()` (`W:3549-3562`) plays a whole line with no operation and no fence: "the tests' way in".

---------------------------------------------------------------------------------------------------------------------
## 8. HONOR gaps and REMEMBER gaps in this area

### 8.1 HONOR

| # | Gap | Evidence | Severity |
|---|---|---|---|
| H1 | A line can be taken whole before any model reads it, by word tests, and its other clauses are neither read nor answered: 13 kinds of open question hand every line to their handler first (fork and the watch ask again and then act on a default), a fight takes every line, 14 intercepts take a line by its words. | `W:3631-3656`; `data/rules/questions.yaml:20-33`; `[run: C1 to C4]`; the fork walk to Greyhollow on a line about carving a name (C4). | high |
| H2 | An improvised step that carries a check never reaches the ruling. | `scenes/check_actions.py:109,145-149`; `W:4110`; `[run: A2, A3]`. | high |
| H3 | The reader's `mark` is committed as a lasting fact with no ruling, also after a refusal: granted in words, absent in state. | `W:4138-4139`, `W:4490-4495`; `[run: B3, B4, A2]`; the forged reward, `docs/play/2026-11-24_blind_six/check_t1_t5.md:169`. | high |
| H4 | Only the kind `other` reaches a ruling. A misreading into one of 40 kinds runs a fixed handler on free strings; the reader was right on `other` in 14 of 20 corpus lines and on 86% overall, on lines the repairs were written against. | `docs/measure/2026-11-17_reading_baseline.md:8-11,18,31`; `llm/contracts.py:470-496`. | high |
| H5 | A later step held back by a refused one is dropped from the page without a word, though the engine records it as not started. A failed improvised step never holds back the steps that needed it. | `[run: D1, B6]`; `W:3135-3142`; `engine/actions.py:186-189`; doc 63 R1, R5 (`docs/design/63_lines_of_several_actions.md:35,39`). | medium |
| H6 | Every step's judge is handed the whole line, so a step is judged on the other steps' words. | `W:3976`; doc 63 R2 and its section 1 (trial 62: "the joke ... is judged as if it were also the lifting", lines 9-11). | medium |
| H7 | Fixed parser-style lines remain on the spine (4.2), among them the ask-back's two fallbacks and the act's "could not be settled". | `scenes/audit_actions.py:287,324`; `W:1693,4165`; `data/rules/act.yaml:24`; play: `docs/play/2026-11-22_blind_two_hours.md:149,230,280`, `docs/play/2026-11-15_blind_play_journal.md:419`. | medium |
| H8 | The audit treats every improvised step as risky: two more required calls, and a "no" can replace the plan or end in an ask-back for an honest line. | `engine/intent_audit.py:247-248,352-410`; `[run: A1]`. Doc 64's review of second opinions: "Drop ... A small-model checker objected to 4 of 4 correct payouts" (`docs/design/64_rebuild_handoff.md:413`). | medium |
| H9 | In a fight no line reaches the ruling: one of ten combat kinds a round. | `W:3646-3647`; `llm/contracts.py:1425-1435`; doc 02's state "Built outside fights (doc 14); not in fights" (`docs/design/00_start_here.md:118`). | medium |
| H10 | The count of lines the game failed to act on misses every case above: they are logged as lines that stood. A failed reading keeps no text of the line. | Section 5, `[run]`. | medium |

Play evidence that these are what a player meets `[doc]`: "Half my clever ideas were narrated as if they happened and then
silently dropped" (`docs/play/2026-11-22_blind_two_hours.md:287`); "Lamp oil + torch on a nest: the prose burned the tree
and killed 'thousands' of wasps while the engine said 'lamp oil can't be used like that', gave no kills and the oil stayed
in my pack" (same file, line 257). That play predates f839, c201 and the cap of 15; the code paths in H1 to H3 are today's.

### 8.2 REMEMBER

| # | Gap | Evidence | Severity |
|---|---|---|---|
| R1 | The spine's own record of what a step did lives one turn. The saved operation record is a capped history (200 records, about 30 to 40 lines), outside the state digest, read as a short memory by a few features (6.2) and by nothing general. Nothing the spine keeps binds a later action by a standing fact. | `engine/ledger.py:14,49-58`; `data/rules/budget.yaml:19`; `storage/statehash.py:35`; 6.2. | high |
| R2 | The one lasting store the spine writes for an unintended input is free text: 12 marks a place, read only by the narrator. | 3.4; `docs/design/64_rebuild_handoff.md:313` ("Free-text marks are the only place a new lasting fact can live, and nothing reads them"). | high |
| R3 | There is no general gate where standing state can bind a step before it runs. `prepare_step` has a per-kind hook with three users; everything else is inside each of the 41 handlers. | `W:2446-2501`; `W:2503`; `scenes/field_actions.py:56`; `scenes/inventory_actions.py:1252`. Doc 70 commitment 1 ("A step is bound before it runs") names the same absence (`docs/design/70_engine_map.md:169`). | high |
| R4 | The reader remembers three turns of excerpts. A line that points back further than that has nothing to resolve against but what the scene offers. | `data/rules/interpret.yaml:25`; `engine/interpreter_context.py:102-134,213-226`. | medium |
| R5 | Per-step fates are saved and logged and read by nothing in play. | `W:3055`, `W:1711`; `storage/campaign.py:960` (no caller). | medium |
| R6 | What a step did in the player's terms (`did`), whom a ruling changed (`changed`), what moved (`transfers`) are on the operation for the line only. | `engine/operation.py:46-58`. | medium |
| R7 | One open question a character; one earlier line held by a clarify; a new question replaces the old. | `storage/campaign.py:910-941`; `W:3540-3545`. | low |
| R8 | The refusal log and the turn log are files beside the game, trimmed, not in the save. | `config.py:73-76,80-88`; `engine/refusals.py:13-14`. | low |

---------------------------------------------------------------------------------------------------------------------
## 9. Prior attempts in this area

Switch states are from the data and config files, not from documents.

| What | Where | Ships | Outcome and lesson |
|---|---|---|---|
| Ask back in character (f321) | `scenes/audit_actions.py:274-337` | on | Kept. Its two fallback lines are parser-style (4.2). `docs/play/2026-11-15_play_findings.md:130` traced "That still didn't come through" to this path. |
| The intent audit (f332, f699, f707, f843, f845) | `engine/intent_audit.py`; `config.AUDIT_ENABLED = True` (`config.py:78`); `audit_sees_whole_plan: true` (`interpret.yaml:28`, on by the owner 2026-11-25, its control never measured) | on | Kept. Rules the owner set: it may add a step the player's words ask for, never a deed they did not (`GOALS.md:180`). Cost: 2 to 4 calls on every flagged plan, and `other` always flags. |
| Plan repairs (f333) | `scenes/plan_repairs.py`, `W:4205-4217`; 23 rules | on | "The model's first reading is put right by rule on nearly half the corpus" (`docs/measure/2026-11-17_reading_baseline.md:20-21`). The owner then stopped fix rounds: a misread becomes a corpus case, never a repair (`GOALS.md:172`). |
| Counting word patterns over the line (f648) | `tools/sim/line_patterns_648_test.py:115-134,233` | on (a test) | The count per file may only fall, or be raised by a named line. Today's allowance: 231 in `CENSUS` over 49 files plus 212 in `RAISED` over 49 files. Doc 39 counted 291 in 51 files on 2026-11-22 (`docs/design/39_one_reader.md:26-27`). The Codex features raised it. |
| Operations, rollback, the fence, the budget (f449 to f471, Bundle C) | `W:1803-2396`; `engine/operation.py`; `engine/asked.py`; `engine/budget.py` | on | Kept. Doc 70's verdict: "Keep ... nothing in four rounds of reading traced a fault to it" (`docs/design/70_engine_map.md:209-218`). |
| The question rule (f460, f833, f846) | `engine/questions.py`; `data/rules/questions.yaml:20-39` | on | Built after "I walk to the market" was taken as Maren's answer (`GOALS.md:154`). The owner kept `answer` for every other question on purpose, and knew bare commands and "I listen" are read wrong by word rules (`GOALS.md:153-154`). |
| Honest lines for a part-stood turn (f644, f715) | `W:2867-2887`; `data/rules/failures.yaml` done, missed | on | Kept. Reaches only failed operations, not refusals (2). |
| The switch to the one ruling (f603) | `W:7356`; `engine/act.py` | on | "Yes, flip the switch" (`GOALS.md:185`). The old path was retired. |
| One reader (doc 39) | no code | approved 2026-11-22, UNBUILT (`docs/design/00_start_here.md:66,156`) | Typed slots filled from what the engine offers, each step saying which words it stands for, intercepts turned into offered kinds, the audit's calls replaced. `ActionIntent` still has free strings and no source words (`llm/contracts.py:470-496`). |
| Lines of several actions (doc 63) | no code | a requirement in force, nothing built (`docs/design/00_start_here.md:50,183`) | R1 to R12. Its "today" column is right about the code except R1: steps held back by a refusal are not told (2). |
| Compound routing (c170) | `scenes/compound_routing.py`, `scenes/compound_turn.py`; `config.COMPOUND_ROUTING` (`config.py:124`, env `DND_COMPOUND_ROUTING`) | OFF | Each part carries `source`, the sources must cover the whole line in order (`compound_routing.py:135-146`), a part may name an earlier one it needs (`after`, `requires`, 266-271), a held part is told as not done (`compound_turn.py:186-190`). Built for mixed company (`compound_turn.py:20-26`). Never measured (`docs/design/63_lines_of_several_actions.md:89-92,112-113`). |
| Deed first and exact offers (c204, c205) | `scenes/deed_first.py`; `config.DEED_FIRST_TRIAL`, `PREPARED_OFFER_TRIAL` (`config.py:25-30`) | OFF | "Deed first protected goods and withheld valid actions" (`docs/design/64_rebuild_handoff.md:412`). Offers kept "for consequential transactions only" (line 478). |
| The action graph (c200) and the action contract (c208, c209) | `config.DECLARATION_READING` (`config.py:6`), `ACTION_CONTRACT_PILOT` (`config.py:2`), `store.contract_pilot` | OFF | "0 of 24 feasible requests; 0 of 109" (`docs/design/64_rebuild_handoff.md:414`). "Every failure came before any rule search: the binder refused the reading" (line 332). Lesson: "Every layer added in front of the engine bought safety by losing fulfillment" (line 425); "Paper scores did not predict play" (line 499). |
| Other trial readers threaded through `understand` | `SUPPORT_READING`, `SPOKEN_COMMITMENTS`, `LOCAL_JOURNEY_AUTHORITY`, `SCOPED_JOURNEYS`, `PACK_OBSERVATION`, `LODGING_AGREEMENTS`, `INVESTIGATION_EVIDENCE`, `PHYSICAL_PLACEMENT` (`config.py:5-23`); `inventory.yaml:13-15` all false; `objects.yaml:21` `marker_relations: false`; `voice.yaml:8` `observation_answers.mode: "off"` | OFF | 27 switch reads in `understand` alone. Doc 70: "Remove" (`docs/design/70_engine_map.md:364-376`); doc 64: seven reader option modules "each wired by hand ... not one mechanism" (line 314). Sending every journey through a second reader "lost 5 of 5 trips and 6 of 6 sales" (line 419). |
| Deed history (c175) | `engine/deed_history.py`; `W:2995-2998`, `W:3055` | on | Per-step fates in the record and the turn log. Nothing in play reads them (R5). |
| The reader's recent turns (c160) | `engine/interpreter_context.py`; `interpret.yaml:25` | on | Asked for by the owner with the cap of 15 (`GOALS.md:150`). |
| Ways out offered to the reader (f881) | `interpret.yaml:6` `ways_out_shown: false` | OFF | "on only if the live corpus measure says so". |
| Declared results, one mover, binding (doc 72 B1 to B4: c267, c268, c269, c307) | `engine/results.py`, `engine/holding.py`, `engine/declaration_binding.py`; hooks in the operation at `W:1866,1884-1886,1890` | on (merged) | `results.result(` has 5 call sites, all in `engine/holding.py` (442, 457, 464, 512, 519), against 559 `console.note(`, 94 `console.action_result(` and 65 `ledger.add(` in scenes, engine and services (grep). Stage 4a's placing is NOT in this checkout: no `engine/placing.py`, and `ActChange` has no `held_by` (`llm/contracts.py:1961-1977`). Doc 72 on stage 4b: "A safeguard for M1 to M4. Not designed" and "Today the reader gives an improvised step only a summary of the line" (`docs/design/72_engine_plan.md:3661-3667`). |

Lessons doc 64 drew from the sandbox that bear on the spine (`docs/design/64_rebuild_handoff.md:422-432`): checks that read
the committed change kept fulfillment and checks that judge from words lost it; the reader needs the engine's real
options; typed effects per family are a treadmill; "something must compare the reading with what the chosen rule can do,
before the charge". Its two kinds of failure: A, "the words never reached a rule that already existed"; B, "the effect had
nowhere to land" (lines 324-342); "most of the measured live failures are kind A" (line 359).

---------------------------------------------------------------------------------------------------------------------
## 10. Hard constraints that live here

1. **Prepare, then commit.** A new model call is made with no operation open, or through `asked_operation` with its task
   named in `budget.yaml` `asked_outside`; never added to `RECORDED` (section 7; `CLAUDE.md` "Facts that save time").
2. **A body that asks outside runs again from its start.** It must be deterministic between attempts (same requests in
   the same order, or `Drift`), and anything it keeps in memory outside the declared tables is not put back
   (`W:2349-2389`; `engine/asked.py:1-13`).
3. **The fence.** No write during an input outside an operation (`storage/campaign.py:1097-1119`).
4. **One step, one operation, committed apart; a committed action is never undone because its telling failed; the world's
   work apart** (`GOALS.md:230`). "A turn the game cannot take leaves nothing behind and never ends the game" (`GOALS.md:231`).
5. **A question inside a turn ends the operation; its answer is the next typed line** (`GOALS.md:230`;
   `engine/questions.py:402-426`). Every `on_answer_<kind>` needs a row in `questions.yaml` `deed`, checked at startup
   (`engine/questions.py:442-482`).
6. **Declared state.** Every attribute the scene sets has a row in `engine/actor.py` (FIELDS, ATTRS, OPENING) and every
   module-level name in `engine/owned.py`; tests hold both (`rollback_declared_720_test`, `reopen_declared_751_test`,
   `owned_state_633_test`).
7. **The budget.** 60 seconds of model time for the required path on the minimum cards (`GOALS.md:229`); limit 60, margin 5,
   floor 8, reserve 20 (`data/rules/budget.yaml:11-14`); every task in the table (lines 43-116). Priced on the owner's card
   for now (`GOALS.md:160`; `data/measured/card_profile.yaml`: 1891 prompt and 103 answer tokens a second, median turn 6.6 s,
   p95 14.9 s). Measured split on that card: median 6.3 s, p95 15.6 s, "roughly 17 s at the median and 43 s at the 95th
   percentile on a 3060 (an estimate)" (`docs/measure/2026-11-21_turn_split_4070tis.md:17-22`). My arithmetic for one
   improvised line from the scratch run's prompt sizes (reader 13.5k characters, ruling 6.2k, passage 7.6k, uncached,
   answers at the table's sizes): about 11 s on the priced card and about 27 s on a 3060 for reader + two audit calls +
   ruling + passage; a second reading adds 3 s and 8.5 s `[mine, an estimate]`.
8. **The recordings.** Three kept sessions (`data/replay/sessions/stub_fight, stub_party, stub_short`). A replay serves the
   recorded calls in order and compares, after every input, the state digest, the ledger rows whole, the operations (ids,
   kinds, rows), how each reached the page, and the shown words (`tools/rerun.py:447-465`). A new operation, row field,
   call or line on a path they play parts them. `CLAUDE.md`: "Don't re-record a golden to make a test pass."
9. **The kinds table is checked at startup**: a kind needs its `on_<kind>`, its line in the reader's instructions, and its
   `done` and `missed` clauses (`engine/actions.py:262-289`; `engine/failures.py:132-158`). A new kind of ledger row needs
   six stand-in lines the owner reads first (`engine/failures.py:293-301`; doc 40 part 1).
10. **Word patterns over the line may not grow** without a named line (`tools/sim/line_patterns_648_test.py`). The owner on
    2026-11-22: "the engine stops reading the words again" (`GOALS.md:162`).
11. **Several players** (`docs/design/45_multiplayer_revised.md:144-310`): take `self.acting` and hand it on; a row of the
    turn's record carries `of`; what is saved says whose; a view is built for a viewer; the test's second case is a second
    character. The operation carries `actor` (`engine/operation.py:45`); questions are kept per character
    (`storage/campaign.py:910-941`).
12. **Owner's rulings on this spine**: the cap of 15 (`GOALS.md:150`); steps one at a time, "if i can't run to the log I
    can't lift it" (doc 63, 2026-12-01); the engine's result before the prose for trades, items, kills and refusals
    (`GOALS.md:161`); an act with no ruling waits and is never rolled unruled (`GOALS.md:201,206`); no patching one scenario
    (`GOALS.md:184`); a measured change ships behind a key in data with a control (`GOALS.md:161`); thinking off
    (`GOALS.md:208`); no hosted model (`GOALS.md:195`); the design bar of doc 70 section 0.2 (touch list by search, every
    test named by the fault it catches, a freeze).

---------------------------------------------------------------------------------------------------------------------
## 11. Seams: where a general mechanism would attach with the least rewriting

| # | Seam | Why here | What would have to change there |
|---|---|---|---|
| 1 | The tail of `run_step`, `W:4130-4151` | The one place after EVERY handler where the spine holds the step as read, the open operation, its rows and whether it stood (`_op.stood`). It already writes three generic things there: the mark, the time, the `did` clause. | Replace the unruled mark (`W:4138-4139`) with one call that turns what the step's operation committed into lasting facts keyed by the operation's id. Nothing to add to the handlers. |
| 2 | `on_other`, `W:7339-7356`, and `run_checks`, `scenes/check_actions.py:109,145-149` | The single door to the ruling, and the diversion in front of it. | An improvised step must reach the ruling whatever `checks` it carries (the check becomes the ruling's input, or `other` leaves the `handled` set). The ruling is handed the reader's summary today (`W:7356`); it needs the step's own words (seam 5). |
| 3 | `prepare_step`, `W:2446-2501`, and the head of `run_step`, `W:3976-3985` | Reads only, outside any operation, before each step: where "a step is bound before it runs" fits (doc 70 commitment 1). Any model call it needs is legal here. | A generic bind against standing facts ahead of the per-kind hook, returning a refusal or a bound step. Its refusal goes through `refuse_for` (seam 7). |
| 4 | `take_line`, `W:3631-3656`, with `questions.yaml:20-39` and the 14 intercepts | A line taken here never reaches a ruling. | Narrow the doors (a question's `answer` row, the exit intercept) or turn them into kinds the reader is offered (doc 39). The owner's rulings of 2026-11-24 keep word tests for Maren and for the question rule, so this is the owner's to reopen. |
| 5 | `ActionIntent`, `llm/contracts.py:470-496`, and `W:3976` | The step has no words of its own and no dependency on an earlier step. | A `source` field checked to cover the line (the check exists: `scenes/compound_routing.py:135-146`), and a needs field (`after`, `requires`, same file 266-271). Then `W:3976` hands each step its own words. Changes the reader's schema, so the kept recordings and the corpus move. |
| 6 | `ledger.add` and `engine/results.result`, `engine/ledger.py:87-104`, `engine/results.py:6-25` | One typed row per outcome, stamped with the operation's id and `of`, already read by the narrator, by speakers, by stand-ins, by the recorder and by the reader's context. | A projection from rows of chosen kinds into a durable store with a cap. A new kind needs stand-in lines and a startup-check entry. |
| 7 | `refuse_for`, `W:3116-3142` | The one writer of a refusal: the row, the note, the log, the halt. | The world's voice for a refusal and "what was not reached" can be told from here and from `deed_outcomes` (seam 8) without touching handlers. |
| 8 | `deed_outcomes`, `W:2398-2401`, `W:3055`, `engine/deed_history.py:51-82` | The per-step fate of the whole line already exists at the tail. | Read it to answer every clause (doc 63 R1): today it is written and never read. |
| 9 | `asked_operation` and `budget.yaml` `asked_outside`, `W:2334-2396` | How any new required call is made legally, with the restart. | A new task is a line in the table and a name on the list; the body must be restart-safe. |
| 10 | `interpret`, `W:5167-5226`, and `interpreter_context` | Where the reader is shown what exists. | Standing facts offered to the reader as candidates beside places, people and parts. |
| 11 | `risk_flags`, `engine/intent_audit.py:247-248` | The `other_intent` flag is two required calls on every improvised line. | If the new mechanism checks the improvised step itself, this flag is the time to give back. |

---------------------------------------------------------------------------------------------------------------------
## 12. Where a document and the code disagree

| Document | Says | Code |
|---|---|---|
| `data/rules/budget.yaml:19` (a comment) | 200 operations is "about a hundred typed lines" | 5 or 6 records a one-step interpreted line `[run]`: about 33 to 40 lines. |
| `docs/design/63_lines_of_several_actions.md:35` (R1) | "Steps not done are told as not done (f715)" | Only after a failed operation; a step held back by a refusal is not told `[run: D1]`. |
| `docs/design/70_engine_map.md:107,311-312`, S01 | 13 intercepts, 28 repairs (the trial branch, 2026-12-03) | 14 intercepts, 23 repairs in this checkout (printed from the tables). |
| `docs/design/70_engine_map.md:314-315` | The exit intercept swallowing a purchase: "Read, not run" | Run here: it does `[run: C1]`. |
| `tools/sim/prepared_470_test.py:30` (a comment) | "fifteen in all" | `RECORDED` holds 17 names (lines 31-34). |
| `docs/design/39_one_reader.md:17` | "a plan of up to three steps" | 15 (`interpret.yaml:3`). |
| The task's scope list | `engine/context.py` as part of the turn | It is the hires' prompt context (file docstring, lines 1-15). The turn's context is `engine/actor.py` `TurnContext` (251-268). |
| `GOALS.md:43` | A line the game fails to act on "is logged, counted" | The log counts refusals and silent turns; swallowed clauses and unruled marks are logged as stood (section 5). |

---------------------------------------------------------------------------------------------------------------------
## 13. The scratch runs

All four use `simlib.Stub` over the real engine (`simlib.campaign`, a level-1 warrior in Parth). `stub.plan` is the reading
the model is taken to have given.

| Script | Case | Result |
|---|---|---|
| `spine_a` | A1 `other`, no checks | 5 model calls: ActionPlan, AuditMeaning, AuditVerdict, ActionPlan, ActRuling; `act.act` called twice (stand-down and re-run); with the stub's default ruling the act was unsettled. No mark. |
| | A2 `other` + checks [stealth] + mark | `act.act` not called; "Stealth: failure"; mark written; coins unchanged. |
| | A3 `other` + checks [performance] | `act.act` not called; tips paid. |
| | A4 `drop` refused, same mark as A2 | Shows nothing new (the mark was already on the place; `add_mark` skips a duplicate). See B3. |
| | A5 talk with a deception check | The audit's `absent_known` sent it to `action:go`, refused: the clerk "is not about at this hour". |
| `spine_b` | B1, B2 a talk aimed at nobody here | `audit_failed`, clarify operation, fallback "I'm not sure what you meant. Could you say it another way?", `stood: all`. |
| | B3 `drop` refused, a fresh mark | "You aren't carrying that." then "Remembered here: a lucky coin tucked behind the contract board". |
| | B4 `look` with a mark | Mark written with no check. |
| | B5 sixteen actions whose sixteenth is not a clause of the line | Reading rejected twice; line not taken; turn-log row `unrecorded` with empty text. |
| | B6 `other` then `move` | The act was refused (unsettled); the walk still ran. |
| `spine_c` | C1 "I buy a torch, then head north." | `handled_by: exit`; no reading; a fork question asked. |
| | C2 to C4 three lines at the open fork | `answer:fork` each; on the third the character took the first road to Greyhollow. |
| `spine_d` | D1 a refused pick-up, then a talk | The talk never ran and was not told; `deeds` says `not_started`. |
| | D2 `other` with deception and a target | Became a talk; "Deception: failure". |
| | D3 a promise as talk | `action:talk` with no rows. |

---------------------------------------------------------------------------------------------------------------------
## 14. Open questions

1. How often does the real model put a `checks` entry or a `mark` on an improvised step? H2 and H3 are certain given the
   reading; their rate in play is unmeasured. The turn logs of a live run would answer it (`raw` holds the reading).
2. May the doors before the reader be reopened? The owner ruled on Maren's and on the question rule on 2026-11-24.
3. Fights: does one action a round stay, and what becomes of the rest of the line (doc 63 open question 1)?
4. Is a later step that does not need a failed one still attempted (doc 63 open question 2, unconfirmed by the owner)?
5. Does the audit stay on improvised steps once something else checks them?
6. Is 200 records the window the owner wants, given it is a third of what the comment assumes?
7. Where is the `RuntimeError` for more than 48 asks caught? `asked_operation` raises it outside any operation (`W:2396`);
   `play` catches only `RowLost` (`W:1645-1647`). Not traced past there.

---------------------------------------------------------------------------------------------------------------------
## Not read

In scope and not opened, or opened only in part:
- `scenes/world.py`: read in full for lines 1287-3160, 3506-4500, 4771-4985, 5103-5340, 7320-7371 and the `command` chain.
  NOT read: the bodies of `on_move`, `on_look`, `on_talk`, `on_buy`, `on_ability`, `on_search`, `on_attack`, `on_wait` and
  the other handlers there (only `on_other`); `travel_route`; `refresh_present`; `enter`; `open_world` beyond 1148-1190;
  `say_remarks`, `remark`.
- Handlers in other files: only `on_drop` (`scenes/inventory_actions.py:808-846`), `on_answer_fork`, `on_answer_law`
  (`scenes/law_actions.py:511-536`) and the head of `on_answer_discard`. The other fifteen `on_answer_*` handlers: not read.
- Intercept bodies: only `exit_request` and the head of `party_turn`. Not read: errand, deal, trial, camp, the mentor's
  four, spell_book, hire, farewell.
- `engine/act.py`: lines 1-100 and 760-937 only. `engine/act_outcome.py` read. `engine/world_improv.py`, `engine/ruling.py`,
  `engine/targets.py`: not read (another reader's).
- `engine/streams.py`, `engine/crashlog.py`, `engine/owned.py` (one line), `engine/candidates.py`, `engine/telling.py`: not read.
- `engine/budget.py`: read except lines 60-73 in detail. `engine/asked.py`: lines 1-170. `engine/markers.py`: lines 1-135.
- `storage/campaign.py`: lines 899-1123 and the constants; `storage/input_outcomes.py` read; `storage/statehash.py` only
  the constants.
- `llm/gateway.py`: `generate` to line 259 only. `llm/contracts.py`: `ActionIntent`, `ActionPlan`, `Clarify`, `Ruling`,
  `ActRuling` head, `ActChange`, `CombatIntent`.
- Trial modules reached from the spine, not read beyond a function or two: `scenes/contract_turn.py`,
  `contract_program.py`, `deed_first.py`, `typed_market.py`, `purchase_declaration.py`, `declaration_play.py`,
  `placement_play.py` (lines 102-127), `support_inference.py`, `support_actions.py`, `investigation.py`,
  `agreement_reader.py`, `local_journey.py`, `scoped_journey.py`, `spoken_commitment.py`, `pack_observation.py`,
  `custody_return.py`, `material_declaration.py` (lines 353-367), `physical_request.py`, `object_inspection.py`,
  `inference_trial.py` (one function), `shared_road.py`, `counter_occurrence.py`, `work_barter.py`.
- `scenes/combat_scene.py`: `turn` and `_take_turn` head only.
- `scenes/part_actions.py`: three functions' heads. `scenes/check_actions.py`: lines 60-209.
- Docs: doc 20 by its headings only; doc 27 by its headings and its f721 section (lines 349-412); doc 39, doc 40, doc 63 in full; doc 45 section 2.1; doc 64 lines 300-499;
  doc 70 to line 460; doc 72 section 9 only; S01 in full. Not read: docs 26, 41, 42, 46, 62, 67, 73, S02 to S10.
- `tools/rerun.py` by grep; `tools/sim/prepared_470_test.py` in full; `tools/sim/line_patterns_648_test.py` head and tables;
  no other test read.
- `ui/console.py`, `core/typed.py`, `main.py`: not read.
- The real model was not run. Every `[run]` is the stand-in's reading over the real engine.
