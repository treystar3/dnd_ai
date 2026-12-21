# S01 The turn: one typed line to saved state (operations, rollback)

Tree: worktree meravia-trial-62/dnd_ai, branch codex/trial-62 (HEAD 7a91655). All paths below are relative to that tree.
Marks: READ = I read the lines. COUNTED = a search count (pattern given). GUESSED = inferred from a name or comment.
Nothing was run. No file in the worktree was changed. Claims I could not confirm were left out or marked GUESSED (the
marks say which); I dropped none silently.

Abbreviations: W = scenes/world.py. "op" = an Operation (engine/operation.py:30). "fence" = the store's write fence.

---------------------------------------------------------------------------------------------------------------------
## 0. The shape in five lines

- WorldScene (W:99-7046, one class, 6948 lines) has 34 mixin bases (section 7). Its methods are the turn.
- A game input is ONE of: a typed line (turn), a '#' command or a Character-pane action (command_input), or the opening.
  All three go through `input()` (W:1443), which arms the write fence and starts the dice and budget. READ W:1443-1478.
-  Inside an input the work is split into operations (W:1726 `operation`). Each operation is one SQLite transaction
  plus one
  record row. A model call that must not sit in a transaction is "asked outside": the operation stands down and runs
  again (W:2086 `asked_operation`, engine/asked.py).
- What an operation says is held, then shown after its commit (W:1898 `hold`, W:1934 `release`).
- Rollback has two halves: the database (storage/campaign.py:450 `transaction`) and memory (`give_back` W:2429 and
  engine/session.py:257 `rollback`).

---------------------------------------------------------------------------------------------------------------------
## 1. The path of a typed line

Caller side (READ):
1. Text arrives. In the game, `run()` (W:1269) loops: `telling.save(self)` (1276), `start_backfill` (1277), then
   `text = console.ask(main=True)` (1278). The GUI bridge `ask` (ui/gui/bridge.py:518-569) returns a str, or an
   AcceptedInput / AcceptedPaneAction (a str or dict carrying a request_id), or a plain dict for a pane action.
2. `#help <question>` is answered privately and never becomes an input: `show_private_help` (W:1279-1280, also W:1529).
3. `apply_backfill` (1281) and `repopulate` (1282) add people the background job finished.
4. Empty text or a QUIT_WORDS word (core/typed.py:15) ends the sitting: W:1283-1291 saves the player and returns.
   An empty text with no admitted receipt is `continue` (1285).
5.  Otherwise `self.play(text)` (W:1292). False from play ends the loop (the menu was asked for): `telling.save` then
   return.

play() (W:1525-1576, decorated `@actor.bound`) (READ):
6. `show_private_help` again (1529). Then, if `store.contract_pilot`, `contract_turn.deliver_witness_pages` (1532-1534).
7. A dict must pass `is_pane_action` (core/typed.py:40) or ValueError (1538-1539).
8. `name` = the pane's action, or the word after '#' (1540).
9.  `received_input(text)` (W:1491) reserves/starts a receipt row (store.input_outcomes) when the text has a
   request_id or the
   store is in contract_pilot (1496-1502). Not admitted: play returns True without doing anything (1542-1543).
10. `customer_rows(self.acting, name)` (W:1482) picks the character's row. Not present: `stood=False`, note STALE_OFFER,
    return `name not in MENU_COMMANDS` (1544-1548).
11. Optional refreshes: `store.refresh_player` when versioned_actor_rows (1549-1550); `recent_narration` reload when
    config.LODGING_AGREEMENTS (1551-1552).
12. A pane action `use_ability` looks up its choice in `character_controls.choices` (1555-1556).
13. `turnlog.begin(taps=True)` (1563); `observation_answers.position(self, "before")` (1564).
14. Branch (1565-1574): selected ability -> `self.turn(line, selected=...)` then `#character` view (1565-1568); pane ->
    `command_input(line, pane_action=text)` (1570); '#...' -> `command_input(line)` (1572); else `self.turn(line)`
    (1574).
15. `observation_answers.position(self, "after")` (1575), then `close_input(...)` (1576) returns the loop's bool.

turn() (W:2645-2810, `@actor.bound`) for a typed line (READ):
16. `name_ids()`, `turnlog.tap()`, `shown = turnlog.shown_count()` (2653-2655).
17. `with self.input(text, "line")` (2656): `begin_line` (W:1713: fields fresh, `store.arm(True)`), `new_input` (W:1689:
    `meta.steps += 1`, `story_steps += 1`, `streams.begin(seed, count, text)`, `budget.open()`), `collecting = True`.
    Entered inside `questions.fence()` (1457).
18. `ledger.begin()` (2657); fields `_purse_at`, `ran`, `own_steps` set (2658-2661).
19. Choosing the step source before any operation (2663-2683). Three alternatives, each gated:
    a.  `store.contract_pilot and selected is None`: `contract_turn.prepare` (2669); `decision.legacy` gives a
       selected step,
       else `candidate = decision.step()` (2670-2673).
    b.  `candidate is None`: `take_up_acts(text)` (2675; W:732: an act left waiting is ruled first, in operations
       "act:waiting"
       and, if it fails, "act:waiting:missed").
    c.  not contract_pilot, `config.deed_rules_enabled()` (= DEED_FIRST_TRIAL or PREPARED_OFFER_TRIAL, config.py:29):
       `deed_first.prepare`
       (2676-2683). Both flags are env vars defaulting off (config.py:25-26).
20.  First operation, "line" (2706-2709): `asked_operation("line", text, _line)`. `_line` (2684-2705) calls
    `take_line` (W:3322)
    when no candidate and no selected step; `take_fight_line` when a pane selected a step in a fight; else None.
    `take_line` returns True (taken whole), False (something was said or cleared, interpreter must still read it) or
    None (touched nothing, the operation is void: `op.void = True`, 2703-2704).
    Inside take_line (READ 3322-3392), in order:
    - quest_handover answer (3334-3343); purchase_choice answer (3344-3357); place_effect answer (3358-3364);
    - any other stored question: `on_answer_<kind>` via getattr (3366-3379) unless `questions.lets_go` (3369);
    - a fight: `take_fight_line` -> `combat.turn(text)` (3381-3382, 3311-3320);
    - the 13 intercepts in order (3383-3391; table in section 3).
21. If the "line" operation rolled back: `return self.line_outcome(False)` (2709-2710). Stops the line.
22. If not taken: the interpreter runs OUTSIDE any operation: `self.understood(text)` (2721; W:2516 wraps `understand`
    W:3394). Returns the plan, None (a question was asked back, in a "clarify" operation), or False (model or game
    fault:
    `last_failure` / `last_crash` set, 2516-2534). `plan is False` -> `line_outcome(False)` (2735-2736).
    With a selected step or candidate the plan is `[candidate or selected]` (2727) and pending/halted are reset
    (2724-2726).
23. `deed_history.accept(plan, ...)` -> `accepted_deeds`; `line_plan = list(plan)` (2738-2740).
24. First step: `execute_deed(0, plan, text)` (2742; W:2155). It has two shapes:
    - contract decision (`plan[i]._contract_turn`): `contract_program.execute` for "program_run", else
      `with self.operation("action:<kind>", text, contract=decision)` + `contract_turn.resolve` (2157-2170).
    - normal: `prepare_step` (W:2198, reads only, own operations for a walk or hand-in) then
      `asked_operation("action:<kind>", text, resolve, keep=plan)` (2188-2194). `resolve` (2173-2186) calls `run_step`.
25.  `run_step` (W:3705-3882) runs one step (details in section 3). The normal end of it is the on_<kind> dispatch at
    W:3861,
    then, in the same operation: `after_force`, narrate pending beats (3868-3869), `add_mark` (3871),
    `collect_commissions`
    (3872-3873), `turn_in` for give/show (3874-3876), `advance(step_minutes)` (3877-3878), `_op.did(done_of(intent))`
    (3879-3882).
26.  Back in turn(): contract step not played -> `ledger.end()`, return (2743-2746). First step not stood and no
    walk/hand-in
    operation stood -> `line_outcome(False)` (2747-2749). Not stood but a prepare stood -> `plan = plan[:1]`
    (2750-2751).
27. `run_passages()` (2752; W:2030) tells the queued passages, each as an operation of its own via `asked_operation`.
28. Later steps (2753-2761): for i in 1..len(plan): stop if `self.combat or self.halted` (2755-2757); `execute_deed(i)`;
    `run_passages()`; break if the step did not stand (2760-2761).
29.  If `self.pending` (several actions buffered for one passage): an operation "passage" (2762-2771; the
    composed-observation
    case uses `asked_operation`, 2768). Failure: remove from `line_failed`, add to `line_untold`, show a stand-in line
    (2772-2778). Then `show_waiting()`, `run_passages()`, `own_steps = False`, `budget.passage_shown()` (2779-2783).
30.  `after_steps(text)` (2784; W:3884): outside any operation, says "N things at a time. Left undone: ..." for
    dropped steps.
31.  World operations, each `world=True`, each fails alone and silently (2785-2793): "world" (`world_tick`, W:3906:
    dungeons,
    pulse, obligations lapse), "arrival" (`arrival`, W:3922), "law" (`law_check`), each followed by `run_passages()`.
32.  `budget.passage_shown()` (2794-2795), then operation "tail" via `asked_operation("tail", ..., _tail, world=True)`
    (2796-2802):
    `_tail` sets `op.deed_outcomes`, `meta.turn += 1` when a plan ran, `turn_ticks` (W:2812-2834), `turn_notes`.
    `turn_ticks` ends with `heard_flush()` and `store.save_player(self.player)` (2833-2834).
33.  `run_passages()` (2803); if no fight: `take_up_rulings`, `situation_births` (2804-2806); `say_remarks` (2807; one
    "remark"
    operation each, W:5997-6002); `collecting = False` (2808); `ledger.end()` (2809); `return self.line_outcome()`
    (2810).
34.  `input()` unwinds (W:1463-1478): `collecting=False`, `store.arm(False)`, if `line_ops` is empty
    `store.reload_meta()` (the
    input's count is given back, W:1468-1469), `input_count = None`, `budget.close(stand_ins=...)` (1472). If it ran
    to its end:
    `show_waiting()` (1474) and the closing line (1475-1477, `closing_line` W:1620: `failed_line`, `part_line`, or
    SILENT).
    `watch_fight` (1478).
35.  Back in play(): `close_input` (W:1630-1656): writes the turn-log row (`turnlog.end`), and for a command shows the
    header
    when the bar changed (1654-1655). When `to_menu` it saves the player and returns False (1651-1653).
36. `received_input` exit (W:1509-1511): marks the receipt complete/failed/partial from `self.stood` (1510).

A '#' command line (READ W:1578-1609, `command_input`):
- `shopbuy` first rewrites the text with `shop_input` (1585-1586). `with self.input(text, "command")` (1587).
- One operation of kind `command:<name>` via `asked_operation(..., _command, where="command")` (1602). Its body calls
  `self.command(submitted)` (W:4231, an if/elif chain on the name) or `mark_quarry` for the pane action (1591-1599),
  then
  `turn_notes()` (1600).
- After a commit: shop views refresh (1603-1605), `run_passages` (1606), `say_remarks` (1607), `stood` set (1608).
- `command` is not a plan step: no `on_<kind>` dispatch, no interpreter, no tail, no pulse, no turn count
  (`meta.turn` is not incremented; COUNTED: `meta.turn += 1` appears in turn W:2799, settle_line W:3934, took W:3252
  only).
-  A pane arrival after a command (a map click that moved the character) runs `pane_arrival` (W:2917; world "tail"
  operation,
  called from close_input W:1644).

A line of several steps (READ 2738-2761): the plan is the interpreter's list, capped by
`candidates.I["actions_per_line"]`
(W:3891-3892; the dropped ones are said at W:3895-3896). Each step is its own `action:<kind>` operation; each is
`prepare_step` (reads, possibly "action:go" / "action:handin" operations first, W:2294, W:2309) then the operation.
Steps are done in order, one at a time (2754-2761). Narration for steps 2..n is buffered (`self.buffering`) and told
as ONE
"passage" operation after all steps (2762-2778; flush W:4184 joins events with "THEN:" at W:4209-4210).

Every way a line stops early (READ unless marked):
a. `#help <q>`: answered, no input (W:1529, 1279).
b. Receipt not admitted (W:1542-1543) or the character's row not present (W:1544-1548).
c. Quit word or empty text (W:1283-1291).
d.  `take_line` took it whole (question answered, a fight round, an intercept): no interpreter, no plan (2719 `if not
   taken`).
   The tail still runs (2794-2802).
e. "line" operation rolled back (2709-2710).
f. Interpreter failed (`understood` False): W:2521-2534, 2735-2736. Nothing committed, count given back (W:1468-1469).
g. Interpreter returned None (it asked a question back, "clarify" operation): plan None, tail still runs.
h. First step did not stand (2747-2749). Prepare stood but step did not: plan cut to one step (2750-2751).
i. Contract turn that "spends no game turn" (2743-2746).
j. Later step: `self.combat` or `self.halted` before it (2755-2757); step not stood (2760-2761).
k. `refuse_for` sets `halted = True` when the step is needed by the rest (W:2880-2881); `ask_next` sets `halted = True`
   (W:3266); `abandon` sets `halted` for a player operation (W:2082-2083).
l. `prepare_step` False: a write in a prepare or any fault (W:2246-2253).
m. Operation void (`op.void`): no record, nothing shown (W:1785-1786, 1862-1868).
n. Operation stood down to ask (NeedAnswer): not counted, re-run (W:1859-1861, 2086-2148); more than `asked_max` asks:
   `RuntimeError` (W:2148) which is then a game fault in the enclosing `operation` only if raised inside one; it is
   raised
   from asked_operation itself, outside the `operation` context (GUESSED which handler catches it: no `except` in
   asked_operation around line 2148, so it climbs to turn() and then `input()`'s finally; not traced further).
o. `Interrupt` (core/interrupts.py): passes through untouched (W:1869-1870, 2144-2145).
p. Menu asked mid-command: `to_menu` (W:4301-4306) -> play returns False (W:1651-1653).
q. Fight in progress blocks a set of '#' commands (FIGHT_LOCKED W:4228, check W:4233-4235).

How a line stands, reported: `line_outcome` (W:2628-2633): True (all of the player's operations stood), "part" (a
failed one
and a stood one that `did` something), False (nothing). Stored in `self.stood`; the receipt state is derived from it
(W:1510).

---------------------------------------------------------------------------------------------------------------------
## 2. What an "operation" is

Definition: dataclass `Operation` (engine/operation.py:29-78). One all-or-nothing write of one step of the line, with
its
own record in the save. Opened by `WorldScene.operation()` (W:1726-1896, a contextmanager), usually through
`asked_operation()` (W:2086). Docstring: engine/operation.py:1-12.

States (READ operation.py:39, 242-249): "open" (default), "committed", "rolled_back". `_op.end("void")` also sets
`state = "void"` for a void operation (W:1866; end() sets whatever string it is given, operation.py:247-249).
The one open now lives in the turn's registers (engine/actor.py:310-327 `Registers.operation`); `begin` raises if one is
already open (operation.py:172-173). `operation()` closes a leftover open one as "rolled_back" first (W:1763-1764).

When it begins (W:1760-1765): inside `store.in_operation()` (fence counter +1, campaign.py:1041),
`material_writes.observe`,
`store.transaction()` (BEGIN, campaign.py:450); then `session.begin_turn(self)` (snapshot, session.py:229), then
`_op.begin(kind, steps, index, revision_seen, text, op_id)` (operation.py:167): id drawn from the "ops" dice stream
(`streams.new_id(12, stream="ops")`, operation.py:174), `revision_seen` = the record's revision now (W:1765).
Then `store.flush_later()` (W:1779) saves people a read had filled in, and `hold(op)` (W:1780).

When it commits (W:1786-1858): body ran; `unhold`; if `op.void` and nothing written: `_Void`. Else, inside the same
transaction:
`save_talk`, `save_visitors`, `save_fight` (1794-1796), `store.save_player(self.player)` (1797), `telling.save` (1821),
`store.commit_operation(op)` (1827; campaign.py:921), `input_outcomes.progress` (1830). Transaction COMMITs when the
`with`
exits. Then `_op.end("committed")` (1846), `input_outcomes.published` (1848), `line_ops.append(op)` (1852),
`release(op)`
(1853), `_op.present(op.id, "shown")` (1854), `store.mark_shown(op.id)` unless later lines wait (1855-1858).
What `commit_operation` writes (READ campaign.py:921-958): kv row `operations` (record appended, revision +1, trimmed to
`retention.operations` = 200, data/rules/budget.yaml:19) and kv row `presentation` (the op's held calls and lines,
kept until
shown). It raises `StaleOperation` if the revision moved since open (campaign.py:932-933). The meta is written beside
the
player in `save_player` (comment campaign.py:926, test commit_meta_762).

When it is undone (W:1859-1896): see section 6. Three exits that are not failures: `_Void` (nothing wrote), `NeedAnswer`
(stand down to ask), `Interrupt` (re-raised, but the `finally` at 1894-1896 still abandons an op left "open").

Kinds (READ the call sites; COUNTED grep `(self|ws|scene)\.(operation|asked_operation)\(` in scenes, engine, services):
action:<kind> (W:2168, 2193, audit_actions.py:172 "action:go", contract_program.py:284), line (W:2125, 2708), clarify
(audit_actions.py:344), board (guild_actions.py:102), act:waiting, act:waiting:missed, situation:waiting, parts,
parts:missed, parts:adopt (W:739-782), world:open (W:1147-1439), world:prepared_records (W:1722), command:<name>
(W:1602),
passage kinds from mark_passage (W:2044; kinds passed: passage, remark, opening, round, naming, aftermath, goddess:
COUNTED `mark_passage(` call sites: camp_actions 387/399/569/577, combat_scene 396/398/1304/1306/1655/1656,
hunt_actions 86,
world 330/4518), passage (W:2768, 2770), world, arrival, law, tail (W:2785-2802, 2924), remark (W:6001), door:answerers
(engine/invitations.py:44). 36 call sites in total in those three directories (COUNTED by that grep).
Operation kind sets in operation.py: PLAYERS (line 119), PLAYERS_PREFIX (120), TELLING (129).

Fields (engine/operation.py:30-78). "Writer / reader" come from searches by the receiver names op, opened, shown,
settled,
entry, `current()` (COUNTED with that pattern; it misses other variable names, so a field with no writer listed may
have one).
| field | meaning (operation.py) | written by | read by |
| id, kind, steps, index, revision_seen, text | identity (30-36) | `_op.begin` (operation.py:174) | record() 83; commit_operation 932-935; turnlog `line_record` W:2536-2543 |
| rows | ledger rows committed | engine/ledger.py:99-100 (`row["op"]=op.id; op.rows.append`) | record() 83; `_op.stood` 226 |
| lines | what it will show | W:1910 (the held binding) | commit_operation campaign.py:947; recover_unshown |
| state | open/committed/rolled_back | `_op.end` operation.py:248 | W:2046, 1603, 2709 |
| held | story calls held for release | W:1906 `held()` | `release` W:1944; `presentation()` operation.py:103 |
| failure, crashed | why it did not stand | W:1881, 1893 | turn log row W:1636-1637 |
| void, given_back | nothing took the line | W:2704 (`_line`), `_handin` W:2308, `remark` W:6003 | W:1785, 1862 |
| actor | the character who opened it | `_op.begin` via `_actor.who()` (operation.py:174) | record() 93; W:1772 |
| did | what it did, in player terms | `_op.did` (operation.py:180), W:1793 | `line_stood` W:2626 |
| speech | failed because words could not be written | W:1881 | `failed_line` W:1663 |
| aim | what its step set out to do | W:3714 | `part_line` W:2615-2616 |
| changed | (person, change) by a ruling | `_op.touched` operation.py:194 | law_actions.py:470 |
| transfers | transfers in the operation | `_op.transfer` operation.py:188 | narration of the turn (comment) |
| repairs | gate mends counted when shown | W:1907 (Counter update) | `hygiene.book` W:1960 |
| undone | step not done though not refused | `_op.not_done` operation.py:201; contract_turn.py, contract_program.py, deed_first.py, offer_controls.py | `_op.stood` operation.py:226 |
| unsaid | talk said nothing aloud | `_op.spoke` operation.py:208 | `_op.wordless` operation.py:217 |
| result_note, result_facts | results that can follow an actor | ui/console.py, declaration_play.py, placement_play.py, shared_support.py | record() 87-89; 27 read sites (COUNTED `result_facts`) |
| support_note, declaration_note | notes for this actor's page | support_actions.py; contract_program.py, contract_turn.py, declaration_play.py | W:1981-1982; record() 89-90 |
| settled | law judged its hands once | law_actions.py (1 write) | law_actions.py |
| submitted | clarification's new answer | W:1799 (kind "clarify"), contract_turn.py | `commit_operation` campaign.py:938 |
| decision | the acting character's material choice | W:3715 (`interpreter_context.decision_of`), route_policy.py | W:1800-1805; campaign.py:938 |
| inspection_ref | inspection subject | part_actions.py | record() 93 |
| passage_source | the op a queued passage belongs to | W:2041 (`tell`) | campaign.py:938 |
| observation_marker | (index, receipt) of a buffered look | W:2042 | campaign.py:945-946 |
| compound_occurrence/effect/item/target/count/source | a compound step's source | compound_turn.py (1 write seen) | record() 94-95 |
| heard_utterance | | compound_turn.py | record() 95 |
| deed, deed_effect, deed_plan, deed_outcomes | the deed submission | W:1776, 1778, 2797; typed_market.py (13 writes of deed_effect), purchase_declaration.py (6) | record() 84 via `deed_history.receipt`; W:2152 |
| purchase, purchase_authority | verified till receipt / authority | W:1815; typed_market.py, shop_actions.py, purchase_declaration.py | record() 85-86 |
| relief | (c210) relief checks given to this attempt | no writer found by the pattern | 4 matches |
Attributes set outside the dataclass, by `__dict__` or plain setattr (READ W:1766-1771, 2115-2129): `road_permissions`
(W:1767),
`material_baseline` (W:1769, popped at 1845 and W:2436), `need` (W:1861, popped W:2115), `custody_instead`,
`keeper_journal`
(read W:2117, 2124), `purchase_rule`, `purchase_expected` (engine/purchase_writes.py).
What is saved: only `record()` (operation.py:80-95) plus `presentation()` (97-115). The comments mark `did`, `changed`,
`transfers`, `undone`, `unsaid`, `settled`, `relief`, `held`, `repairs` "not saved".

Operation versus input: the "input" (typed line, command, opening) is the outer unit (`input()` W:1443); `steps` on an
operation is the input's count (`CampaignMeta.steps`), `index` its place in the line, computed at W:1746 as
`len(line_ops) + len(line_failed) + len(line_world_failed)`.

---------------------------------------------------------------------------------------------------------------------
## 3. Every way a handler runs without the main dispatch line

The main dispatch is W:3861: `getattr(self, f"on_{intent.kind}")(intent, text)` inside `run_step`, reached only when
none of
the earlier branches took the step. COUNTED: the f-string `on_{` appears in production code at W:3861,
scenes/goddess.py:133,
scenes/goddess.py:146, scenes/inventory_actions.py:555, and (tests) tools/sim/surprise_test.py:80 (grep
`getattr\(self, f"on_`
and `f"on_{intent.kind}"`).

3a. Branches of run_step that handle a step WITHOUT reaching W:3861 (READ W:3708-3860):
- `road_option`: `act.act(...)` at W:3857 (else path of 3855); misread road choice `act_outcome.unsupported` 3723-3725.
- `_deed_first` -> `deed_first.execute` 3726-3729.
- `_placement_choice` -> `placement_play.execute` 3730-3733.
- `_declaration_choice` -> `declaration_play.execute` 3734-3737.
- `_support_choice` -> `support_actions.execute` 3738-3741.
- `_pack_viewer` -> `pack_observation.show` 3742-3746.
- `_local_route_blocked` -> `compound_turn.withhold` 3747-3751.
- `_compound` -> `compound_turn.execute` 3752-3755 (which calls `ws.on_give` compound_turn.py:309, `ws.on_talk` :325).
- `_custody_return` -> `custody_return.execute` 3756-3759 (calls `ws.on_talk` custody_return.py:364).
- `material_declaration.blocked` -> `withhold` 3760-3763.
- `_physical_request` -> `physical_request.execute` 3764-3767.
- `_unconfirmed_placement` -> refuse 3768-3771.
- `_agreement` -> `handle_lodging` 3774-3777.
- `_purchase_declaration` -> `purchase_declaration.resolve` 3779-3784.
-  `bind_typed_trades` rule: `work_barter.handle` (3788-3792), `typed_market.handle` for kinds buy, haggle, talk,
  give, look,
  other (3793-3800), `market_transfer_blocked` for give/sell (3802).
- `inspect_focused` / `inspect_private_record` for search/look/other (3805-3814).
- `approach` watching: `attentive_watch`, `inspect_quarry`, `watch_quarry` (3816-3840).
- `search_quest_site` for kind search (3841).
- `run_checks` truthy (a check refused it) skips the handler (3843).
- `perform_road_aid` for kind "other" (3851).
- Contract turn: `contract_turn.resolve` and `contract_program.execute` in execute_deed (W:2157-2170).

3b. Direct calls `self.on_x(...)` / `ws.on_x(...)` in production code (COUNTED grep of `\.on_<kind>\(` over scenes/: 49
call sites in 11 files). Each READ by grep line; what starts it is the enclosing handler named after the colon.
- scenes/combat_scene.py:986 on_talk (answer in a fight, `answer_only=True`); :1064 on_quarry_read.
- scenes/compound_turn.py:309 on_give; :325 on_talk.
- scenes/custody_return.py:364 on_talk.
- scenes/goddess.py:128 on_confirm_stats; :600 on_stats (the creation scene, its own class, not WorldScene).
- scenes/guild_actions.py:297 on_accept_quest; :303 on_abandon_quest; :313 on_join_guild (board/guild click paths).
- scenes/inventory_actions.py: 245 on_drop; 288 on_talk; 392 on_give; 547 on_buy; 587 on_talk; 597 on_talk; 735 on_talk;
  886 on_talk; 915 on_join_guild; 940 on_show; 958 on_talk; 995 on_talk; 1083 on_talk (13 sites).
- scenes/inventory_actions.py:555 `getattr(self, f"on_{kind}")(...)` for a kind chosen in code.
- scenes/pastime_actions.py:157 on_talk; :179 on_buy.
- scenes/placement_play.py:157 on_look.
- scenes/road_actions.py:941 on_move.
- scenes/work_actions.py:84, 87 on_wait; :126 on_talk; :270 on_other.
-  scenes/world.py (18 sites): 2941 on_wait (collapse_check); 4277 on_use (the '#useitem' pane command, inside
  `command`);
  5224, 5245 on_search; 5263 on_explore; 5473 on_talk; 5565 on_talk; 6240 on_talk; 6285 on_quarry_read; 6301 on_other;
  6307 on_look; 6328 on_attack; 6526 on_forage; 6691 on_search; 6693 on_attack; 6713 on_attack; 6956 on_wait; 6964
  on_wait.
  (6240 is in `on_leave_conversation`; 6285-6328 in `on_ability`; 6526 in `on_search`; 6956/6964 in the wait answers;
  READ the
  def lines, not every body.)
Tests also call handlers directly: COUNTED 254 lines in 109 files under tools/sim matching
`(ws|scene|sc|w|self.ws|g.scene|world).on_<kind>(`.

3c. getattr dispatches other than on_<kind> (COUNTED grep `getattr\((self|ws|...), f"name_{`):
-  `prepare_{kind}`: W:2240 (reads only, outside the operation). Defined: `prepare_talk` W:2255 (COUNTED `def
  prepare_` in scenes:
  not counted here; only prepare_talk was read).
- `claims_{asked kind}`: W:3368. `on_answer_{asked kind}`: W:3372 (the world's question answered by the next line).
  18 `on_answer_*` handlers (COUNTED, section 7).
- `INTERCEPT_TABLE` methods by name: W:3386 `getattr(self, ic.method)(text, **kw)`, `getattr(self, ic.after)()` W:3388.
  Table built at W:7050 from each mixin's `INTERCEPTS` (scenes/intercepts.py:30-35). 13 intercepts (COUNTED grep
  `_I("` / `Intercept("` in scenes): errand 10 (quirk_actions.py:48), party 40 (party_actions.py:51), trial 30
  (trial_actions.py:28), camp 50 (camp_actions.py:70, after camp_took), mentor_quoted 60 / mentor_named 70 /
  mentor_quoted_late 106 / mentor_named_late 107 (mentor_actions.py:20-25), spell_book 75 (spell_actions.py:36), hire
  80 and
  hire_late 108 (party_actions.py:52-53), farewell 85 (W:6202), exit 100 (exit_actions.py:19).
-  `camp_{kind}`: scenes/camp_actions.py:402. `field_{use}`: scenes/field_actions.py:321. `party_{kind}`:
  scenes/party_actions.py:127.
- scenes/goddess.py:133, 146: `getattr(self, f"on_{self.step.value}")(turn)` (the creation's step machine).
- simlib.py:96-98 `a_{t}` (the test stub's own answer dispatch, not the turn).
-  `WorldScene.REPAIR_TABLE` (W:7051) plan repairs, run by name in order (W:3936-3948 defines 11 of the 28 `Repair("`
  entries;
  COUNTED 28 `Repair("` call sites in scenes).

3d. Commands from panes, buttons and '#' text:
- A '#' line or a pane dict enters `play()` (W:1540 name extraction) and `command_input` (W:1578). The body is one
  `command(text)` call (W:4231-4409), a 179-line if/elif chain on the name (READ). Names handled there:
  stats, events, check, pronoun, resetlayout, system/sys/character, exits/where/places, map, party, useitem,
  compname/name,
  journal/j, prebuff/opener, book/spellbook/loadout/prepared, prepare/bring, menu/mainmenu/saves, attradd,
  allocate/alloc/assign,
  inventory/inv/i, equip/wield/wear, unequip/remove, disguise, enchant, board/contracts, standing, rumors, correct,
  pulse, audit,
  refusals, world (debug), dungeon/floors, quests/quest/jobs, arc/story/trail/clues, "arc search"/"arc legwork",
  home/house/
  property/homes, mount family, shopbuy/shopsell (-> `shop_click`), goroad, maproad, goto, mapgo, board* family
  (`board_click`),
  gearequip/gearunequip, gear/equipment/worn, SHOP_VIEWS (-> `refresh_shop`), stash/box/itembox, dialogue, numbers,
  debug,
  levelup (debug), report, credits, help/h/?; else "Unknown command".
-  The names the page may send as commands are in core/typed.py:19-24: GAME_VIEWS, PANE_ACTIONS (shopbuy shopsell
  gearequip
  gearunequip attradd compname boardaccept boardabandon boardrequest boardjoin boardhire goto mapgo goroad maproad
  useitem
  correct questabandon), TYPED_ACTIONS.
-  Pane dict actions: CHARACTER_ACTIONS = ("mark_quarry", "use_ability") (core/typed.py:37). `use_ability` is turned
  into a
  `turn(line, selected=...)` (W:1565-1566); `mark_quarry` runs inside the command operation (W:1592-1593).
- `command` is also called directly at W:1568, 1597 (`#character` after a pane action) and W:3072 (attribute_click).
  FIGHT_LOCKED (W:4228) blocks eleven names during a fight.
- Several commands call a handler by name: '#useitem' -> `on_use` (W:4277) or `combat.free_item` (W:4283).
-  tools/acceptance.py:118 calls `ws.save()`; tools/interp_eval.py:324 and tools/live_check.py:572 call
  `ws.handle(text)`.

3e. A second driver for a whole line with no operation around it: `handle()` (W:3284-3297), "the tests' way in". It
calls
`read_line` (W:3298-3309; = take_line + understand), `run_step` per step, `passage`, `after_steps`, `world_tick`,
`settle_line`
(W:3929-3934). The store's fence is never armed on this path (arm is called only at W:1717, 2922, 1466, 2933).
COUNTED: `.handle(` appears in 20 files of tools/sim, `.turn(` in 131, `.play(` in 211 (grep -l counts).
Other callers of `play`/`turn`: tools/action_inference.py:272, tools/approaches.py:938, tools/declaration_trial.py:226,
tools/road_rescue_live.py:665, tools/support_inference_trial.py:146 (play); tools/acceptance.py:135,
tools/interp_eval.py:401 (turn).

3f. Handlers also run from the loops that are not lines: `open_world` (W:1131) runs `run_pulse` etc. under "world:open";
`run_deferred_one` (W:2501) runs banter, persona, arc dressing from the tail; `say_remarks` (W:5997); `pane_arrival`
(W:2917).

---------------------------------------------------------------------------------------------------------------------
## 4. Saving

COUNTED: `grep -rnE "store\.save_[a-z_]+\(" --include=*.py .`, excluding tools/ and simlib.py: 513 calls in 85 files.
Inside tools/ and simlib.py: 1638 more. By directory: scenes 285, engine 190, npc 10, data/replay/scripts 8
(stub_party.py 4,
stub_fight.py 4), services 7, storage 7 (migrations 6, campaign 1), simbot 3, world_check 2, main.py 1. llm, ui, core:
0.
By file (production, all 85): scenes/world.py 42, arc_actions 36, inventory_actions 28, engine/events 23, engine/pulse
20,
mentor_actions 15, engine/situation_parts 15, road_actions 14, party_actions 14, engine/quarry_evidence 14,
guild_actions 13,
engine/act 13, orenna_actions 12, quirk_actions 11, engine/matters 11, law_actions 10, combat_scene 10, npc/life 10,
field_actions 9, dungeon_actions 9, engine/ferry_order 9, engine/moments 8, services/fight 7, engine/stakes 7,
storage/migrations 6, work_actions 6, part_actions 6, engine/shared_support 6, engine/folio_seal 6, work_barter 5,
engine/objects 5, property_actions 4, camp_actions 4, engine/starts 4, engine/physical_placement 4, engine/mercy 4,
engine/features 4, data/replay/scripts/stub_party 4, stub_fight 4, simbot 3, trial_actions 3, training_actions 3,
shop_actions 3, mount_actions 3, explore_actions 3, check_actions 3, banter_actions 3, engine/standing 3,
engine/ruling 3,
engine/invitations 3, world_check 2, spell_actions 2, pastime_actions 2, lodging_agreement 2, gear_actions 2,
custody_return 2, compound_turn 2, engine/town_memory 2, road_rescue 2, presence 2, mentor 2, entities 2, crossings 2;
one each: storage/campaign, scenes/seat_speech, quest_site, investigation, contract_dialogue, main.py,
engine/worldstate,
world_improv, telling, reactions, quarry, obligations, object_work, notes, motives, markers, encounters, drift, doings,
deeds, deed_marks, court. (Total of the listed rows = 513.)
By store method (COUNTED over the whole tree incl. tests): save_player 778, save_npc 395, save_world_state 335,
save_meta 175, save_place 126, save_entity 121, save_combat 94, save_arcs 39, save_question 19, save_quarry_evidence 16,
save_story 8, save_dungeons 8, save_discoveries 8, save_act_pending 8, save_deferred 6, save_talk 3,
save_merchant_restock 3,
save_npc_later 2, save_notes_shown 2, save_invitations 2, save_fall_warned 2, save_act_rulings 2, save_visitors 1,
save_telling 1.
Other helpers that save without the `store.save_` spelling exist (`self.save_dungeon(d)`, `self.save_lock(lock)` in
dungeon_actions, field_actions, law_actions: seen by grep, not counted here).

What "an operation is open" means in the code: `store._in_operation > 0` (campaign.py:1041-1048). The fence
(campaign.py:282-297):
when armed (`arm(True)`), any INSERT/UPDATE/DELETE/REPLACE with no operation open and no `exempt()` raises
`WriteOutsideOperation`. Armed at W:1717 (`begin_line`, every input) and W:2922 (`pane_arrival`); disarmed W:1466 and
W:2933.
So inside `input()` every write is in an operation or is a fault. The only unfenced writes are: outside `input()`
(opening, run
loop, close_input, quit), and `exempt()` ones (`mark_shown`, `remember_publication` campaign.py:971,1002;
contract_pages.py:38;
input_outcomes.py:75). COUNTED: `.arm(` appears 4 times, `.exempt()` 4 (grep).

scenes/world.py, all 42 calls (READ the enclosing function; "op" = an operation is open at that line):
| line | function | operation open? | basis |
| 363 | goddess_now | yes when run as the "goddess" passage operation; NO when `mark_passage` runs it directly | mark_passage W:2013-2028 runs `fn()` at once if no op is open or not collecting (2021-2023); else queues, run_passages W:2044 |
| 389 | remember_narration | mixed: yes from handlers; NO from the opening passage | W:4467-4475 (opening_passage -> narrate), W:4491 docstring "Outside a line (the game opening ...): now" |
| 393 | remember_receipt | yes at W:2128 (inside `with self.operation("line")`); other callers not read | callers: custody_return:373, lodging_agreement:102, part_actions:1000,1023, physical_request:276, W:6146,6153,6196 (GUESSED: handler paths) |
| 1122, 1124 | stand_on_map | yes | called only from open_world W:1157, 1163 inside "world:open" (W:1147, 1162) |
| 1166 | open_world | yes | inside "world:open" (W:1165) |
| 1289 | run (quit) | NO | outside any input; fence down |
| 1313, 1320 | _open_character | NO | `opening()` W:1297 has no `input()`; fence down |
| 1372 | _open_character | NO | same |
| 1652 | close_input | NO | called at W:1576 after turn()/command_input returned and `input()` ended (arm(False) W:1466) |
| 1797, 1826 | operation | yes | inside the operation body of `operation()` |
| 2006 | show_waiting | yes (only when `op is not None`) | W:2003-2006; flush passes `_op.current()` (W:4189, 4215) |
| 2341, 2349 | save_talk | yes | only caller W:1794 (COUNTED grep `\.save_talk\(`) |
| 2356 | save_visitors | yes | only caller W:1795 |
| 2367 | save_fight | yes | only caller W:1796 |
| 2475 | defer | stated yes (docstring W:2471-2472); callers arc_actions:193, banter_actions:626, quirk_actions:89 not read | GUESSED |
| 2491, 2493 | run_deferred | yes | called by turn_ticks W:2823, run in `_tail` (W:2796-2802) |
| 2834 | turn_ticks | yes | sole caller W:2800 inside `_tail` |
| 2931 | pane_arrival | yes | W:2924 `with ... self.operation("tail", ..., world=True)` |
| 3010, 3069, 3152, 3163, 3200 | enchant_command, attribute_click, prebuff_command (x2), allocate | yes | reached from `command` (W:1599) inside the command op; also from on_answer_enchant (W:3012), on_answer_allocate (W:3205) inside the "line" op |
| 3265 | ask_next | yes from handlers; callers in scenes listed in section 9; not each read | GUESSED beyond W:2120, 2126 |
| 4219 | flush | yes | `last_receipt` is only set when `op is not None` (W:4190-4194) |
| 4225 | add_mark | yes from run_step (W:3871); engine/ruling.py:306 and engine/world_improv.py:190 not read | READ for 3871 |
| 4253, 4299, 4397 | command (#pronoun, #prepare, #levelup) | yes | command op (W:1602) |
| 4412, 4413 | save() | NO | COUNTED: the only caller outside tools/sim is tools/acceptance.py:118 (grep `(ws|self|scene)\.save\(\)`) |
| 5892 | the body of on_talk (W:5532-5894) | yes by chain | on_talk is a handler (W:3861), called inside `resolve` (W:2173) |
| 6057 | remark | yes | W:6001 `asked_operation("remark", ...)` |
| 6223 | part_from | yes by chain | via farewell_intercept (W:6211) in take_line inside "line" op (W:2708), or on_leave_conversation (W:6234) |
| 6367, 6403 | on_ability | yes by chain | handler |
| 6491 | seek_person | yes by chain | called at W:6528 inside on_search |
Not inside an operation (world.py): 389 (opening path), 363 (when run directly), 1289, 1313, 1320, 1372, 1652, 4412,
4413.
(Count: 9 lines.)

scenes/inventory_actions.py, all 28 calls (READ the function names by search; each is a handler or a helper called from
handlers at the lines shown in section 3b/grep): 81 to_pack; 178-179 receive_key_item; 270 on_answer_discard; 331
on_use;
414 take_object; 470-471 on_drop; 495, 497 on_pick_up; 594 give_coin_gift; 729-730 offer_bribe; 760 tithe_box; 812
give_to_hire; 954 on_give; 975 tend_fallen; 1069-1070 give_goods; 1099 on_store; 1115 on_retrieve; 1181 on_forage; 1221
on_craft; 1276 craft_gear; 1322-1323 on_commission; 1340 collect_commissions; 1348 ensure_stock (save_merchant_restock).
- Open operation: every one except 1348 is called, by the grep of callers I ran, from a handler dispatched in run_step
  (W:3861) or from `collect_commissions` called at W:3873. I did not trace `to_pack` (81) and `receive_key_item` (178)
  from
  every caller: `to_pack` has callers in combat_scene.py:1636, dungeon_actions.py:183, field_actions.py:872, 1183,
  guild_actions.py:762 (GUESSED that each is inside an operation).
-  1348: `save_merchant_restock` checks `store.writable()` (campaign.py:1195-1197): when the fence is armed and no
  operation is
  open it does not write; it calls `save_npc_later` (stored in `store._later`, campaign.py:1021-1025) and the next
  operation saves
  it first thing (`flush_later` W:1779, campaign.py:1027-1033). The npc/life.py:766 write also checks
  `store.writable()`.
  So `ensure_stock` writes in an operation, or with the fence down, or defers (READ).
Not inside an operation (inventory_actions): none found by reading, with the 1348 deferral and the GUESSED to_pack/
receive_key_item callers above.

---------------------------------------------------------------------------------------------------------------------
## 5. Model calls and transactions

tools/sim/prepared_470_test.py (145 lines; READ all). It builds a stub-model campaign (`simlib.campaign`, 38-40), puts
a spy on
the model's `chat` that logs (task title, kind of operation open) (49-55). Checks:
1.  The interpreter (ActionPlan) is asked with no operation open; the board refresh its read brought due is its own
   operation,
   before `action:look` (72-78); the board stands (79); BoardStakes calls were made inside the `board` operation
   (80-81).
2.  A failed ActionPlan: nothing committed, state digest equal, `meta.steps` given back, operations revision
   unchanged, no
   refusal of the line (83-92).
3. A purchase is its own operation: coins and the "paid" row in one record (94-103).
4. `ask_back` is a "clarify" operation of its own (105-113).
5.  The ratchet (115-133): a session with a talk, a look and two fight lines; `operation.legacy()` (the tasks asked
   while an
   operation held the transaction) must be a subset of RECORDED, and must not hold any UNDERSTANDING task.
6. The telling operations (passage, round, aftermath, goddess, opening) are not counted unless the call is Narration or
   GoddessLine (134-135).
7. The spy was the model's source throughout; removed, the stub answers again; no residue after close (137-143).
RECORDED (lines 29-35), in full, 17 names (COUNTED by reading): road_event, discovery, ruling, plausible_object,
classify_field, camp_intent, party_intent, pulse_thread, pulse_motive, pulse_cataclysm, thread_telling, board_stakes,
moment,
arc_story, generate_lessons, lesson_want, narrate. (The comments inside the file say "fifteen in all" at line 30; the
set holds 17 strings.) UNDERSTANDING = interpret_action, audit_meaning, audit_compare, clarify (line 36).
How "legacy" is collected (READ): llm/gateway.py:203-213. If `asked.wanted(task)` the call goes through `asked.call` and
returns at line 209-211, never reaching `operation.note_legacy(task)` at line 213. `note_legacy`
(operation.py:132-139) runs
only for a call made when no serving is on this thread, i.e. inside an operation opened with plain `operation()`, not
via
`asked_operation`. It skips the TELLING kinds. COUNTED: `note_legacy` has one call site (gateway.py:213).
The list of tasks asked outside (data/rules/budget.yaml:31-41, `asked_outside`): 34 names (COUNTED by reading):
npc_conversation,
npc_decide, npc_profile, work_offer_read, work_barter_decide, dialogue_frame, npc_parting, hire_chat, mentor_chat,
mentor_speech, mentor_voice, canon_extract, canon_check, exchange, overheard, pair_dynamic, persona_details,
combat_interpret,
combat_opening, combat_narrate, combat_aftermath, goddess_line, loot_name, legendary_name, accessory_name, named_spell,
spell_rank, situation_parts, situation_agree, act_ruling, event_judge, npc_remark, read_trade_passage, relief_check.
`asked_max: 48` (budget.yaml:42; asked.py:39-45).

How a handler asks the model a question in the middle of a step (READ engine/asked.py, W:2086-2148,
llm/gateway.py:203-211):
1.  The step runs inside `asked_operation(kind, text, body, keep=plan)` (W:2086). It creates a `_Serving`
   (asked.py:62-67:
   `answers` list, `at` index), copies the plan (`keep`), `store._later`, the lengths of `refusals.SESSION` and
   `pulselog.LOG`,
   and reads `cap = asked.most()` (W:2095-2099).
2.  Each attempt (loop, up to cap): `streams.snapshot()` (2101); deep copies of every person in `residents`,
   `present`, `partner`,
   `player` (2102-2104); a copy of `store.meta` (2105); `asked.begin(serve)` sets the serving on this thread (2106;
   asked.py:81-90).
3. `with self.operation(...) as op: result = body(op)` (2109-2112). Body code calls the model via the gateway.
4. In the gateway (llm/gateway.py:204) `asked.wanted(task)` is true when a serving is on this thread (asked.py:164-166).
   It builds a hash key from task, system, user text and schema name (`asked.key`, asked.py:100-106) and calls
   `asked.call(task,
   k, ask, outside=...)` (gateway 209).
5. `asked.call` (asked.py:129-161):
   -  If an answer is stored at index `at`: its key must equal `k`, else `Drift` (BaseException) is raised (134-139).
     Equal:
     `at += 1`; a stored error is raised again; else the stored answer is returned as a deep copy (140-143).
   - Else if `outside` or the task is in budget.yaml `asked_outside`: `raise NeedAnswer(k, ask)` (144-145).
   - Else the call is made right here inside the operation (`ask()`, with serving set aside, 147-154), the answer or
     exception is appended to `answers` and returned/raised (155-161). So calls not in `asked_outside` are made in the
     transaction but kept, never asked twice on a re-run.
6.  `NeedAnswer` is a BaseException (asked.py:48-54). It passes `store.transaction()` (rolled back,
   campaign.py:458-465) and is
   caught in `operation()` at W:1859: `give_back(op, pending0, fight0)` then `op.need = e` (1860-1861). It is not
   counted as a
   failure and does not halt.
7.  `asked_operation`: `asked.end()` in a finally (2113-2114); `need = op.__dict__.pop("need", None)` (2115). None ->
   return
   `(op, result)` (2130), with two special exits `custody_instead` (2117-2123) and `keeper_journal` (2124-2129).
8.  Else it puts things back for a re-run (2131-2141): `streams.restore(snap)`; each held object's `__dict__` updated
   from its
   copy; the same list objects re-set (`residents`, `present`, `partner`, `player`); `store.meta = meta`; `keep[:]`
   restored;
   `store._later` restored; `refusals.SESSION` and `pulselog.LOG` trimmed to their old lengths.
9.  `need.ask()` is called now with NO operation open (2143); `(need.key, answer, None)` or `(need.key, None,
   exception)` is
   appended to `serve.answers` (2143-2147). `Interrupt` is re-raised (2144-2145).
10. The loop runs the body again. The first answers are replayed in order; the next new call raises NeedAnswer again.
    After `cap` loops: `RuntimeError(f"{kind}: more than {cap} model calls asked for one operation")` (2148).
Also `asked.compute(key, fn)` (asked.py:169-190): work done once per operation and kept in `answers` like a call (used
by
engine/budget.py:237, scenes/combat_scene.py:640, 1098, services/fight.py:393, engine/trail_writer.py:115 (COUNTED grep
`asked.compute`)). `asked.problems` (193-197) is the startup check that every `asked_outside` name is a known task.

---------------------------------------------------------------------------------------------------------------------
## 6. Rollback

What is rolled back, by layer (READ):
-  Database: the `with self.store.transaction()` around the operation body (W:1761). Any exception (`except
  BaseException`,
  campaign.py:458) issues ROLLBACK when the outermost depth exits (459-461) and restores `_player_versions` (462-463).
  The exception handlers of `operation()` (W:1859-1896) are OUTSIDE that `with`, so the database is already rolled
  back when
  they run.
-  `give_back(op, pending0, fight0)` (W:2429-2466), called by `abandon` (W:2074-2083) and by the NeedAnswer and
  void(given_back)
  handlers:
  1. `_op.end("rolled_back")` (2434).
  2.  If the op had `material_baseline`: restores `store._later`, the event bus `recent` list, drops `purchase_rule`,
     sets
     `purchase = None` (2436-2442).
  3. `op.held = []`; drops the passages the op queued (2443-2444).
  4.  `session.rollback(self, op.id)` (2445; engine/session.py:257-283): `ledger.rollback_op(op_id)`,
     `ledger.untell(told)`,
     `world.restore(snapshot)` (the map's additions), deletes every `_`-prefixed attribute of the scene and puts back
     the deep
     copies taken at `begin_turn` (session.py:229-255, 275-277), then each name in `WorldScene.ROLLED` back to its
     value at
     the operation's start, or removed if it was not set then (278-283).
  5.  `store.reload_meta()` (2446) then `meta.steps, story_steps = input_count` (2447-2448: the clock goes back, the
     open input's
     count stays).
  6. `self.player = store.load_player()`; `pools.fill_missing` (2449-2450).
  7.  `combat = CombatScene.resume(self, store.load_combat())` or None (2451-2452); if the fight serial equals
     `fight0[2]` its
     `ground_told`, `shown`, `tamed` are put back from `fight_memory()` (2453-2457).
  8.  `residents` re-read from the place row (2458-2460); `refresh_present(assign=False)` (2461); `partner` re-found
     among
     `present` (2462); `pending = list(pending0)` (2463); `step = None` (2466).
-  `abandon` adds: the op to `line_failed` (or `line_world_failed`); `halted = True` for a player operation
  (W:2080-2083).
-  `operation()` after `abandon`: sets `last_failure`, `op.failure`; for a game fault also `last_crash = True`,
  `op.crashed = True`,
  and writes logs/crash.log through `crashlog.record` (W:1887-1893). For `LLMError`: `op.speech` from the exception
  (1881).
  `StalePlayer` is handled like `LLMError` without crash log (1871-1875) once the operation exists; `RowLost` (a StalePlayer) raised
  before it (c329's entry check) or by `give_back`'s reload leaves `operation()`, and `play()` or `opening()` close the sitting
  to the menu with `ROW_LOST` (f921).

What is kept in memory across a rollback (READ engine/actor.py:112-166 and W:1705-1711):
-  Declared rolled (HOMES, actor.py:163): FIELDS marked ROLLED (11: waiting, line_losses, silent, decision, let_go,
  remarks,
  step, plan_now, ran, interpret_calls, buffering) and ATTRS marked ROLLED (19 per-view + 13 per-scene = 32; COUNTED
  by reading
  actor.py:138-144). `WorldScene.ROLLED = tuple(actor.HOMES)` (W:1711). Total 43 (11 + 32, counted by reading).
-  Kept as it stands (KEPT, actor.py:146-151, 112-117): broken, last_text, crash_after_commit, rng, to_menu, pending
  (put back by
  give_back's own hand), halted, last_failure, last_budget.
- Written only outside operations (OUTSIDE, 153-154): line_text, dropped_steps, last_interpret, recovered_at_load.
- Read again from the save (SAVED, 157-158): combat, residents, present.
- Set once (ONCE, 160-161): session, store, world, catalog, actor.
- The LINE fields (actor.py:84-105) such as `line_ops`, `line_failed`, `line_world_failed`, `line_untold`, `passages`,
  `accepted_deeds`, `input_count` are not rolled: they accumulate across the line's operations (reset by `begin_line`,
  W:1713).
-  The dice: `rng` is KEPT (a failed operation's draws are spent); an attempt that stood down to ask puts the streams
  back
  (`streams.restore`, W:2131).

reload_after_rollback (W:2901-2915): `session.rollback(self)` (no op id: `ledger.rollback()`), `reload_meta`, reload
player,
resume the fight from its row, re-read residents, `refresh_present()`, re-find partner, then
`pending, buffering, halted, step = [], False, False, None`. COUNTED callers (grep over the tree):
tools/eventrun.py:634 and
tools/nightrun.py:758 only (inside a `try: ... except Exception: pass`). It has no caller in the game's own turn.
Side by side with `give_back`: section 9.

Recovery after a crash (READ W:1175-1190): `recover_unshown` at load shows operations committed but never shown (their
`presentation` kv entries), oldest first, and then `mark_shown` (campaign.py:968). `crash_after_commit` (W:1849-1851)
is the
suite's injection to test it. `input_outcomes.reconcile()` (session.py:103) marks unfinished input receipts
"interrupted".

---------------------------------------------------------------------------------------------------------------------
## 7. Size and shape

The 15 longest functions in scenes/world.py (COUNTED with Python `ast`, end_lineno - lineno + 1, nested functions
included;
316 functions found in the file):
| rank | function | lines | span |
| 1 | on_talk | 363 | 5532-5894 |
| 2 | understand | 310 | 3394-3703 |
| 3 | interpret | 235 | 4808-5042 |
| 4 | on_wait | 180 | 6729-6908 |
| 5 | command | 179 | 4231-4409 |
| 6 | run_step | 178 | 3705-3882 |
| 7 | operation | 171 | 1726-1896 |
| 8 | turn | 166 | 2645-2810 |
| 9 | on_ability | 123 | 6282-6404 |
| 10 | on_search | 101 | 6510-6610 |
| 11 | travel_route | 93 | 5335-5427 |
| 12 | recover_unshown | 92 | 1175-1266 |
| 13 | on_move | 88 | 5206-5293 |
| 14 | _narrate_now | 82 | 4608-4689 |
| 15 | _open_character | 76 | 1303-1378 |
(16th: take_line 71; 17th: __init__ 67.) File size: 7052 lines (wc -l).

`def on_` handlers across scenes/ (COUNTED `^\s+def on_[a-z_]+` over scenes/*.py): 68, in 16 files:
inventory_actions 17, world 14, goddess 7, orenna_actions 4, guild_actions 4, arc_actions 3, field_actions 3,
law_actions 3,
pastime_actions 3, dungeon_actions 2, training_actions 2, work_actions 2, combat_scene 1, exit_actions 1,
explore_actions 1,
quest_site 1. Split (COUNTED with a script against engine/actions.py `Action("` names): 41 are the step kinds (all 41
kinds
in actions.py:192 BY_KIND have an on_ handler; none is missing); 18 are `on_answer_*` (answer_yield, fork, reforge_keep,
reforge_take, discard, coin_for, give_wanted, sale_buyer, law, orenna_name, orenna_ruin, executioner, seal,
site_investigation,
enchant, allocate, wait_hours, wait_long); 9 are neither (on_their_feet in combat_scene.py:1190, on_quarry_read in
field_actions.py:194, and the seven creation steps in goddess.py: name, concept, confirm_class, actives, passives,
stats,
confirm_stats). No name is defined twice.
The 41 kinds (engine/actions.py): move explore look search talk leave_conversation buy sell ability use drop pick_up
give show
discard store retrieve equip forage craft work harvest join_guild board accept_quest abandon_quest train learn_ability
delve
leave_dungeon commission wait attack release hand_over steal unlock pray gamble haggle other.

How the scene class is put together (READ W:99-101, 7050-7053): `class WorldScene(` with 34 bases, in this order:
ExitActions,
InventoryActions, ShopActions, GearActions, CheckActions, WorkActions, GuildActions, TrainingActions, DungeonActions,
RoadActions, ExploreActions, PropertyActions, MountActions, ArcActions, CampActions, PartyActions, TrialActions,
PassiveHooks,
FieldActions, AuditActions, LawActions, StandingActions, OrennaActions, MentorActions, StatsActions, BanterActions,
QuirkActions, PastimeActions, PlanRepairs, PartActions, Listening, SpellActions, HuntActions, EncounterWatch. The
class ends at
W:7046. After it (7050-7053): `INTERCEPT_TABLE = _intercepts.gather(WorldScene)` (merges each class's `INTERCEPTS`
along the
MRO), `REPAIR_TABLE = plan_repairs.gather(WorldScene)`, `actor.install(WorldScene)` (puts the descriptors for the
turn's fields
on the scene, actor.py FIELDS). The scenes/ directory holds 105 .py files (COUNTED `ls scenes/*.py | wc -l`); many
module
functions take `ws` and are called from the scene (e.g. scenes/typed_market.py `handle(ws, ...)`).
Scene attributes live in three places: on the scene object, in the turn's context (`actor.turn_of(self)`, via
descriptors for
FIELDS names), and in the actor context (`self.actor`; `self.player` is a view over it). READ actor.py:1-50.

Switches that make parallel paths (COUNTED): `contract_pilot` appears 7 times in W, and 4 in storage/campaign.py (set at
campaign.py:394 from kv `action_contract_version == 1`, default False at :314). `deed_rules_enabled` 8 times in W.
Environment
flags (all default off, config.py:5-26): DND_PHYSICAL_PLACEMENT, DND_DECLARATION_READING, DND_SHARED_CONSEQUENCES,
DND_LOCAL_JOURNEY_AUTHORITY, DND_LODGING_AGREEMENTS, DND_INVESTIGATION_EVIDENCE, DND_DEED_FIRST_TRIAL,
DND_PREPARED_OFFER_TRIAL. Data flags read as `inv.RULES[...]`: verify_purchase_authority, bind_typed_trades,
bind_shop_clicks
(W:1485-1487, 1742, 2174, 3785); their values are in data/ (not read here).

---------------------------------------------------------------------------------------------------------------------
## 8. Tests in tools/sim that pin this machinery

(READ the module docstring of each; 971 files in tools/sim, COUNTED `ls tools/sim | wc -l`.)
-  operation_record_462_test: commit writes the record and presentation together or not at all; stale revision writes
  nothing;
  retention; mark_shown clears; digest never sees them; the write fence.
-  fence_476_test: purity fence around pure modules (tools/purity.py). Not the store's write fence (that is in the
  test above).
- fight_service_fence_test: services/fight.py imports and writes are fenced.
- prepared_470_test: understanding outside any transaction; RECORDED ratchet (section 5).
- prepared_talk_485_test: the talk's model calls asked outside; a failed reply leaves the save as it was.
- prepared_party_488_test: hires' and Maren's talk asked outside.
- prepared_ground_c105_test, prepared_offer_turn_c205_test, trail_writer_prepared_c126_test: later prepared-call pins.
- rollback_455_test: a rolled-back turn takes back the map additions, ledger rows, casting cache and scene caches.
- scene_rollback_465_test: every `ROLLED` attribute set in a failed operation is back.
- rollback_declared_720_test: every scene attribute is declared once (ATTRS) with what a failure does.
-  rollback_fields_579_test: what a failed operation puts back, pinned by reach (session snapshot sees the scene's
  `__dict__`).
- passage_stands_464_test: a failed telling keeps the action's commit and shows a plain stand-in.
- world_operation_466_test: the world's operations fail apart and silently.
- turn_survives_449_test: any fault in a turn is written to the crash log and the game goes on.
- turn_driver_721_test: one path (`play`, `input`, `close_input`) for typed lines and commands.
- input_count_753_test: an input keeps its count when an operation fails before its first commit.
- commit_meta_762_test: a commit saves the meta once.
- fight_row_commit_760_test: the fight's row is written with every commit.
- turn_once_769_test: one turn a fighter a round (a fight rule, listed because it matched `turn`).
- input_outcome_c138_test: a newly opened campaign accounts for an accepted input whose reply was lost.
- session_453_test: one campaign's session; two campaigns in one process; close puts everything back.
-  owned_state_633_test: every module name written while the game plays is declared in engine/owned.py (a tree-wide
  scan).
-  actor_632_test, turn_context_631_test, turn_fields_628_test, actor_caches_634_test, turn_counts_820_test (this one
  counts
  send-backs and turn seconds for docs/design/42, a tool test): the actor/turn context.
- turn_record_416_test: one turn record every writer reads (refusals recorded so the passage never shows them done).
-  recorder_440_test, recording_log_732_test, golden_replay_test: recording and replay of a whole session (the golden
  stub
  recording replays exactly).
- stand_in_518_test: the model interface and its fence.
- night_crashes_492_test, crash_log_781b_test: faults found by a night run; the crash log never raises.
-  budget_468_test, budget_cached_538_test, budget_data_459_test, budget_kept_675_test: the input's budget (calls
  allowed).
- coin_asked_660_test: coin and goods change hands only when the line asked for it.
- floor_holds_772_test: damage floors (a fight test that matched the name filter).
-  Also named in the survey filter, not read: compound_turn_c170, custody_return_c169, deed_turn_c204,
  shared_actor_c198, owned_act_c187,
  elements_owned, thread_owned_520, road_holder_c210, held_stock_545, room_held_730, stance_held_668,
  interrupted_wait_c112,
  standing_by_863 (names only: GUESSED relevance).
COUNTED: `\.handle(` in 20 files, `\.turn(` in 131 files, `\.play(` in 211 files of tools/sim (grep -l).

---------------------------------------------------------------------------------------------------------------------
## 9. Same job in more than one place

A. Restoring memory from the save after a failure.
-  `give_back` (W:2429-2466): `session.rollback(op.id)`, `reload_meta` + put back `input_count`, reload player +
  `pools.fill_missing`,
  resume fight (+ `fight0` memory), reload residents, `refresh_present(assign=False)`, partner, `pending = pending0`,
  `step = None`.
-  `reload_after_rollback` (W:2901-2915): `session.rollback()`, `reload_meta`, reload player + `fill_missing`, resume
  fight,
  reload residents, `refresh_present()`, partner, `pending, buffering, halted, step` reset.
  Differences READ: give_back also drops the op's held/passages, restores `material_baseline`, keeps `input_count`,
  restores
  fight memory, uses `assign=False`; reload_after_rollback has none of these and resets buffering/halted. Callers:
  give_back is
  called from `abandon` and operation()/asked stand-down (W:1860, 1864, 2081); reload_after_rollback only from tools
  (section 6).
-  `asked_operation` (W:2131-2141) puts back state a third way: restores objects' `__dict__` from deep copies instead
  of reloading.
- `recover_unshown`/`restore_talk`/`open_world` reload at open, a fourth place.

B. Catching a fault and recording it (`last_failure`, `last_crash`, `crashlog.record`).
- `operation()` W:1859-1893: LLMError, StalePlayer, and any Exception/Drift.
- `prepare_step` W:2246-2252: any Exception from a `prepare_<kind>`.
- `understood` W:2516-2534: LLMError, and any Exception from the interpreter.
- `asked_operation` W:2146-2147: catches the model's failure or any Exception in `need.ask()` and hands it to the body.
- `run()` / main.py:`guarded` (main.py ~226-235): LLMError outside a turn.
  Fields set identically in 1, 2, 3 above: `last_failure` (text) and `last_crash` (bool).

C. Whole-line drivers. `turn()` (W:2645; operations) and `handle()` (W:3284; no operation, no fence, tests and tools).
The step
loop appears in both: turn W:2753-2761 and handle W:3290-3295. Reading the line: `read_line` (W:3298) = `take_line` +
`understand`; turn calls them apart (W:2708, 2721). Passage/world ending: turn W:2762-2793 versus `passage` +
`after_steps` + `world_tick` + `settle_line` (W:3929-3934) in handle.

D. Choosing the step to run for a line (before the interpreter): contract_turn.prepare (W:2669), deed_first.prepare
(W:2681),
the interpreter via `understood` (W:2721), a pane's selected step (W:2727). Gated by `contract_pilot`,
`deed_rules_enabled()`, `selected`.
After the choice, `execute_deed` has a contract branch (W:2157-2170) and a normal branch (2173-2194) that both open
`action:<kind>` operations.

E. Dispatch of a step to code: the on_<kind> getattr (W:3861) and the 20-odd branches before it in `run_step` (section
3a)
that handle some steps themselves; 49 direct `on_x` calls in scenes (3b); the market path `typed_market.handle`
(W:3794) and
the handlers `on_buy`, `on_haggle`, `on_sell`, `on_give` that overlap in kind (buy/haggle/talk/give/look/other go to
typed_market first when `bind_typed_trades`, W:3793-3800).

F. Dispatch of a '#' command: the if/elif chain `command()` (W:4231-4409); `command_input` (W:1578) special case for
`shopbuy`; pane dict actions in `play()` (W:1555-1570); `show_private_help` for '#help <q>' (W:1515, 1529);
`closing`/menu
words in `run()` (W:1283-1291) and MENU_COMMANDS in command() (W:4301).

G. Dispatch of a typed line to something other than the interpreter: 13 intercepts (INTERCEPT_TABLE), the
stored-question
answers (`on_answer_*`, 18, W:3366-3379), purchase/quest_handover/place_effect answers inline in take_line
(W:3334-3364),
fight rounds (W:3381), the take-up of waiting acts (W:732) and rulings (W:2805).

H. Saving the player and meta at the end of a unit: `operation()` W:1797; `turn_ticks` W:2834; `pane_arrival` W:2931;
`close_input` W:1652 (menu only); `run` quit W:1289; `_open_character` W:1313, 1320; `command` branches W:4253, 4299,
4397;
`save()` W:4411-4413 (meta too). `save_talk`, `save_visitors`, `save_fight` are the "compare to the row, write if
differs" trio
(W:2333-2367), all three called only at W:1794-1796.

I. Writing "what the player has read": `remember_narration` (W:381, writes `store.save_story` after `recent_narration`
update,
with `hygiene` cleaning), `remember_receipt` (W:392, same row, no `recent_narration` update), `show_waiting` W:2006 and
`flush` W:4219 (the same row, `save_story(self.recent_narration, receipt)`), `operation()` W:1826 (the purchase page).
`store.remember_publication` (campaign.py:999) and `store.mark_shown` (968) are separate writes to `operations` /
`presentation`.

J. Telling a passage: `mark_passage` queue + `run_passages` (W:2013-2054); the direct `narrate`/`_narrate_now`
(W:4488, 4608);
`flush` (W:4184); the "passage" operation inline in turn (W:2762-2778); `show_standin` (W:2056); `opening_passage`
(W:4467);
stand-ins from engine/failures.py.

K. The world's after-line operations: "world", "arrival", "law" (W:2785-2793), "tail" (W:2802), the pane's "tail"
(W:2924),
and `settle_line` for handle() (W:3929). The tail body `turn_ticks` (W:2812) is called only from W:2800; `pane_arrival`
(W:2917-2933) repeats a subset of it (sync_heard, orenna_tick, mentor_tick, quirk_tick, banter_tick, heard_flush,
save_player).

L. Ledger rows rollback: `ledger.rollback_op(op_id)` (per operation) and `ledger.rollback()` (whole turn), both
reached through
`session.rollback` (session.py:261-266). Also `ledger.untell` (W:session.py:273) and `stood_standin` (W:2066, marks
`told`).

M. The refusal and failure marks on the turn's record: `refuse` / `refuse_for` (W:2851-2881) add a "refused" row and
may halt;
`failed` (W:2892-2899) adds a "failed" row without a refusal; `aim_of` / `done_of` (W:2552-2559) give clauses.
`refusals.note`
(engine/refusals) is a separate log (`refused` shown, `silent` at W:2847, `undone` at W:3899).

N. Dice: `streams.begin` per input (W:1701), `streams.snapshot/restore` per attempt (W:2101, 2131), `self.rng` (KEPT)
used by
failure lines (W:1664, 2050), `streams.fixed` for the starting kit (W:1319).

---------------------------------------------------------------------------------------------------------------------
## What I did not cover

- The bodies of the 41 `on_<kind>` handlers other than the dispatch and the saves listed; `understand` (310 lines) and
  `interpret` (235 lines) were read only to W:3469 and by name; the plan repairs; `contract_turn`, `deed_first`,
  `typed_market`,
  `purchase_declaration` internals (the paths into them are listed, their rules are not).
-  Whether every save in the 85 production files is inside an operation: only world.py (42) and inventory_actions (28)
  were
  classified, as asked; of those, GUESSED cells are marked. The fence (campaign.py:294) makes an armed-input write
  outside an
  operation a fault, which is the structural reason the remaining ones are outside `input()`.
- `storage/campaign.py` beyond transaction, fence, commit_operation, mark_shown, remember_publication (1451 lines).
- engine/ledger.py, engine/streams.py, engine/budget.py, storage/input_outcomes.py internals; `crashlog` file formats.
- The GUI bridge beyond `ask`; the phone host; threads (backfill) and how they interact with `registers().mine()`.
- Where the `RuntimeError` for more than `asked_max` asks is finally caught (section 1 item n).
- Field readers in section 2 come from a receiver-name pattern and are partial; the table says so.
