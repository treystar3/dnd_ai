# S06: the turn's record (ledger rows) and the page the player sees

Worktree read: C:/Users/tstil/.codex/worktrees/meravia-trial-62/dnd_ai (branch codex/trial-62). Read only.
Marks: COUNTED = a search count (pattern given), READ = lines read, GUESSED = inferred, not read.
All counts are over non-test code (tools/ excluded) unless the line says tools/sim.
Helper scripts I wrote (outside the worktree, read-only): scratchpad/adds_ast.py (AST scan of every ledger.add call),
scratchpad/prose_count.py (test prose heuristic), scratchpad/golden_rows.py (reads the kept recordings).
Claims dropped for lack of confirmation: 0. Items I could not confirm are marked GUESSED or listed in "Not covered".

## 0. Orientation: names that look alike (READ)

Four different things carry the word "ledger" or "told". They do not share code.

| Name | What it is | Where |
| --- | --- | --- |
| ledger (module) | the turn's record: typed rows, one list per turn | engine/ledger.py |
| console.ledger(message) | a page output: a small line "  middle-dot message" in the terminal, a ticker in the GUI | ui/console.py:495-501 |
| deeds ledger | a short list of deeds the world can notice; ends events; not rows of engine/ledger.py | engine/deeds.py:1, engine/reactions.py:138 |
| engine/told.py | fixed one-liners (told.yaml) drawn with no die; says what the engine decided against the player | engine/told.py:1-38 |
| ledger.told() | the function that hands the narrator the rows' say-lines, once each | engine/ledger.py:132 |

Files in the start list that do NOT touch the ledger or the console (COUNTED, grep "ledger|console\.|\.narrate\(" in
each):
- engine/situations.py: 0 hits. engine/situation_parts.py: 0 hits. Both are the check and writer of a situation's parts
  (engine/situations.py:1-3, engine/situation_parts.py:1-12, READ). They are not on the page path.
- llm/prompts.py: 0 hits for "console" (grep -c) and not in the grep -rln ledger list. It holds class-creation prompts
  (WORLD_RULES, CLASSIFY_SYSTEM, ACTIVES_SYSTEM,
  ACTIVES_SYSTEM,
  SLOTS_SYSTEM, PASSIVES_SYSTEM, LESSON_SYSTEM, FIELD_SYSTEM; grep "^def |^[A-Z_]+ *=" llm/prompts.py, READ).
  The narrator's prompts live in scenes/voice.py (DM_VOICE), scenes/world_prompts.py, scenes/trade_narration.py and
  scenes/combat_prompts (cp).
- tools/turn_counts.py: counts the model's send-backs by check (gateway CHECKED, hygiene, guard, rewrites). It reads
  logs/turns.jsonl and calls.jsonl rows, not ledger rows (tools/turn_counts.py:1-20, 83, 181-225, READ).
- storage/input_outcomes.py: stores each operation's rows in a receipt table (see 2.3); it reads no kind.

## 1. The ledger

### 1.1 Shape and life of the list (READ engine/ledger.py)

- State is three registers per actor: rows (this turn), last (the last ended turn), totals (Counter by kind).
  Declared at engine/actor.py:318-320. Moved out of module globals by engine/ledger.py:175.
- begin() clears rows (ledger.py:49). Called once: scenes/world.py:2657.
- end() sets last = list(rows), clears rows, returns last (ledger.py:53-58). Called at scenes/world.py:2745 and 2809.
- rollback() takes all rows and their totals back (ledger.py:79). rollback_op(op_id) takes one operation's rows back
  (ledger.py:107). Callers: engine/session.py:264 (op_id) and 266 (whole).
- untell(found) removes "told" from rows that an operation marked told (ledger.py:150); session.py:273 calls it.
  told_marks() (ledger.py:145) is what session.py:255 saves at the turn's start.
- add() raises ValueError for a kind not in KINDS (ledger.py:91-92).
- Rows live one turn in the register; the operation keeps its own copy of its rows (ledger.py:98-100) and the save keeps
  the last RETENTION["operations"] = 200 operations (data/rules/budget.yaml:19, READ).
- Readers of count() and totals(): 0 outside tools. COUNTED: grep "ledger\.(count|totals)\(" outside tools = 0 hits.
  tools/ has 20 hits (tools/acceptance.py:143 counts "made"; tools/sim tests count "made", "refused", "closed",
  "gained").

### 1.2 KINDS in full (engine/ledger.py:21-46, READ). 24 kinds.

| Kind | Meaning, as the table words it |
| --- | --- |
| made | an addition to the world, real from now on |
| refused | a step the game said no to: what did not happen, and why |
| failed | (f839) a step that tried for a thing and did not get it: what it was after; told by its handler, so no telling of its own |
| not_done | steps the game did not get to this turn |
| changed | a part of the place made different by an attempt |
| moved | the player went to a part of the place |
| found | a part of the place, a clue, a cache or a resource found |
| closed | a way that is shut |
| hurt | the player hurt by the place |
| end | no way further in |
| tended | a companion saw to the player's wounds |
| took | a contract or request taken on |
| gained | a thing now in the player's pack |
| arrived | (f711) someone of the place has come looking for the player and is here |
| happened | (f711) something of a matter happened here, in front of the player |
| carried | a thing in the world the player carries in hand, no item of the pack |
| left | a thing left lying here, not taken |
| paid | coin the player paid out |
| given | coin or a thing the player handed to someone (a companion; (f797) a gift taken) |
| received | coin paid to the player |
| departed | someone gone from the place |
| worked | work done for someone |
| gathered | herbs or materials gathered |
| ended | a matter brought to an end |

Kinds with no writer at all outside tools: worked, gathered, ended. COUNTED: the AST scan of every ledger.add
call (scratchpad/adds_ast.py) plus purse.yaml whys (paid, given, received only) finds none. grep of tools/ for
"worked", "gathered", "ended" as kinds also finds none (the "ended" hits in tools/ are unrelated keys).
Kinds whose real use in play is wider than the one-line meaning: "found" and "happened" carry the hunt and wait rows
(2.1); "happened" is also a delivery marker (wait_shown) and an utterance row (scenes/world.py:5539).

### 1.3 Fields a row can carry, and what stamps each (READ)

The row is a plain dict: {"kind": k, **fields} (ledger.py:93). The table is every field I found stamped by shared code,
then the caller fields by the kind that uses them (from the AST scan: 62 ledger.add calls).

Stamped by shared code (not by the caller's keyword list):

| Field | Stamped by | Evidence |
| --- | --- | --- |
| kind | add() | engine/ledger.py:93 |
| facts | add(): the second positional or facts= argument, values turned to str, None and "" dropped | ledger.py:94-95 |
| op | add(): the id of the open operation; the operation's rows list also gets the row | ledger.py:96-100 |
| told | ledger.told() (sets True), mark_wait_shown (sets True), untell (removes); also set directly by 15 sites | see below |
| wait_shown | mark_wait_shown adds a new "happened" row {of, wait_shown=op id} when a wait row is shown | ledger.py:119-125 |
| of | purse.move stamps of=character.id; refuse_for stamps of=actor_id; otherwise the caller | purse.py:165, world.py:2867 |
| why, amount | purse.move (reason from purse.yaml whys; amount = abs) | purse.py:165 |
| say | purse.move builds it from purse.yaml say when the caller gives none; refuse_for builds "NOT DONE, never show it done: ..." | purse.py:156-163, world.py:2867-2870 |
| step, what, why, after | refuse_for (step kind, step summary, reason, after_of(step)); failed() the same minus say | world.py:2867, 2897 |
| visible_to | refuse_for when private or compound; compound_turn not_done rows; check_actions; route_policy; part_actions account row | world.py:2868, compound_turn.py:181,189, check_actions.py:135, route_policy.py:59, part_actions.py:1030 |
| passage_only | guild_actions.py:510 only (COUNTED: grep passage_only outside ledger.py = 1 writer) | guild_actions.py:510 |
| wait_line, wait_opening | wait rows: world.py:6860 and 6898, encounter_watch.py:174; wait_opening by combat_scene.py:395 | listed |
| custody_status | scenes/custody_return.py:361 writes onto operation.current().rows[-1] | custody_return.py:361 |
| "told" set directly (15 sites, COUNTED grep '\["told"\] *=' non-test) | observation_answers.py:355, outcome_prose.py:51, custody_return.py:354, part_actions.py:1021, trade_narration.py:388,392,396,399, world.py:2071, fight.py:538, act.py:110-127 (its own dict), events.py:1131, stakes.py:218, starts.py:138, threads.py:502,560 (the last five are other dicts) | |

Of those 15, rows of the ledger are touched at: observation_answers.py:355, outcome_prose.py:51, custody_return.py:354,
part_actions.py:1021, trade_narration.py:388,392,396,399, world.py:2071. A row can also be born told:
physical_request.py:326 (told=True), guild_actions.py:733 and inventory_actions.py:1078 (told=... keyword).
services/fight.py:538 sets told on a fight hit, not a ledger row (GUESSED from the comment "the recap keeps both
choices").

Caller fields by kind (AST scan, READ the call sites; "F" = carries facts, "S" = carries say):
- Rows with a say (the narrator's words): all kinds except the 20 sites below. Rows with facts: 17 of 62 sites
  (purse.move passes facts, arrived x3, carried x2, changed x2, found x2, gained x1, happened x3, left x3).
  COUNTED by scratchpad/adds_ast.py (positional second argument or facts= keyword; **fields sites may add more).
- Sites that write NO say, so ledger.told() never hands them over: engine/object_work.py:78 (changed),
  scenes/encounter_watch.py:157,238 and world.py:2897 (failed), the 7 found sites at camp_actions.py:524,
  encounter_watch.py:78,195,252, hunt_actions.py:25, part_actions.py:1030, world.py:6592, and the 9 happened sites
  at matters.py:303, road_rescue.py:181, check_actions.py:135, encounter_watch.py:172,207, hunt_actions.py:44,
  world.py:5539,6858 and observation_answers.py:357 (that one is **sighting, unknown fields).
  That is 1 + 3 + 7 + 9 = 20 sites.
- Hunt and sighting fields (found/happened): place, quarry_stage, species, count, ref, observation, degree, concealed,
  close, asleep, guarded, spot, activity, elapsed_minutes, sleeping, interrupted, stop, withdrew_from, seen_subjects,
  seen_close, seen_minute (READ the site lists above; seen_* via beat.sighting, observation_answers.py:262-357).
- Coin rows: amount, why, of, to or by or taken_from (extra fields from purse.move callers, RESERVED keys in
  purse.py:127).
- Transfer rows: item, lots, count, quantities, source, to, contract (custody_return.py:350,
  inventory_actions.py:75,816,1078,
  guild_actions.py:733).

## 2. THE MOST IMPORTANT TABLE: writers and readers of each kind

### 2.1 Writers (COUNTED by the AST scan of ledger.add; 62 calls in non-test code, 45 in tools/ by grep)

COUNTED non-test: grep -rn "ledger\.add(" --include=*.py (tools/ excluded) = 62. Tools: 45.
Two of the 62 pass a variable kind: engine/purse.py:165 (kind from purse.yaml whys) and scenes/road_actions.py:895
("gained" if left is None else "left").

| Kind | Direct sites | Count | Plus indirect writers |
| --- | --- | --- | --- |
| made | engine/features.py:335, engine/ruling.py:311, engine/ruling.py:344 | 3 | none |
| refused | engine/ruling.py:352, scenes/world.py:2867 (refuse_for) | 2 | refuse_for is reached from refuse(): 148 sites of ".refuse(" (COUNTED, 3 of them are other functions: engine/combat.py:2685,2693 and engine/act.py:871) and 57 sites of "refuse_for(" including its def |
| failed | scenes/encounter_watch.py:157, :238, scenes/world.py:2897 (failed()) | 3 | failed() has 8 callers: inventory_actions.py:419, law_actions.py:126,160,415, quest_site.py:115,196, world.py:5637,6506 (COUNTED grep "\.failed\(") |
| not_done | scenes/compound_turn.py:181, :189, scenes/world.py:3698 | 3 | none |
| changed | engine/features.py:240, engine/object_work.py:78, engine/world_improv.py:331, scenes/physical_request.py:326 | 4 | none |
| moved | scenes/field_actions.py:146, scenes/part_actions.py:787 | 2 | none; world.py:4574 builds a moved-shaped dict for stood_lines but does not add it to the ledger |
| found | scenes/camp_actions.py:524, encounter_watch.py:78,195,252, hunt_actions.py:25, part_actions.py:895,936,1030, road_actions.py:644, world.py:6592 | 10 | none |
| closed | scenes/part_actions.py:769 | 1 | none |
| hurt | engine/act.py:560, scenes/part_actions.py:822 | 2 | none |
| end | scenes/part_actions.py:846 | 1 | none |
| tended | scenes/party_actions.py:1192, :1230 | 2 | none |
| took | scenes/guild_actions.py:510 (passage_only), :846 | 2 | none |
| gained | scenes/custody_return.py:350, inventory_actions.py:75, road_actions.py:895 (when left is None) | 3 | none |
| arrived | engine/court.py:137, engine/matters.py:370, scenes/world.py:5991 | 3 | none |
| happened | engine/matters.py:303, observation_answers.py:357, road_rescue.py:181, check_actions.py:135, encounter_watch.py:172,207, hunt_actions.py:44, route_policy.py:59, world.py:5539,6858; plus mark_wait_shown (ledger.py:125) | 10 + 1 | none |
| carried | engine/physical_placement.py:383, scenes/inventory_actions.py:426 | 2 | none |
| left | engine/markers.py:207, engine/physical_placement.py:401, inventory_actions.py:83,447, road_actions.py:895 (when left is not None) | 4 + 1 | none |
| paid | none direct | 0 | purse.move (below): 21 call sites by reason (price 7, fee 6, bribe 2, fine 2, bail 1, upkeep 2, loss 1) plus wager (1 site, in or out) |
| given | scenes/guild_actions.py:733, inventory_actions.py:816, :1078 | 3 | purse.move why="gift": 3 sites (inventory_actions.py:590,756,781) |
| received | none direct | 0 | purse.move: 15 sites (reward 6, loot 2, find 3, wage 1, sale 1, tips 1, theft 1) plus wager (1 site) |
| departed | scenes/road_actions.py:760 | 1 | none |
| worked | none | 0 | none |
| gathered | none | 0 | none |
| ended | none | 0 | none |

Direct sites sum (the table's Count column, gained counted with road_actions.py:895, left without it):
3+2+3+3+4+2+10+1+2+1+2+2
+3+3+10+2+4+3+1 = 61. Add purse.py:165 (variable kind) = 62, the grep total. road_actions.py:895 is one call that is
gained or left, so it is listed in both rows but counted once.

purse.move (engine/purse.py:126-166) is the one way coin moves. COUNTED: grep "purse\.move\(" non-test = 40 sites in
23 files. The kind comes from data/rules/purse.yaml whys (READ via yaml load): price->paid, sale->received,
gift->given, bribe->paid, fee->paid, fine->paid, bail->paid, upkeep->paid, loss->paid, wage->received, loot->received,
reward->received, tips->received, find->received, theft->received, wager->received (in) or paid (out).
The 40 sites: engine/death.py:16, enchanting.py:147, events.py:761, mounts.py:74; scenes/arc_actions.py:625,695,881,
check_actions.py:260, dungeon_actions.py:178,311, field_actions.py:743, guild_actions.py:410,726,
inventory_actions.py:590,711,756,781,1258,1312, law_actions.py:568,611,633,648, part_actions.py:921,
pastime_actions.py:116, property_actions.py:95,121,148, quirk_actions.py:347,439, road_actions.py:859,888,
shop_actions.py:308,414,538, training_actions.py:41, work_actions.py:293; services/fight.py:1191;
services/party.py:77,159.
Seven of the 40 pass say="" (the row tells nothing): events.py:761, check_actions.py:260, dungeon_actions.py:178,
field_actions.py:743, guild_actions.py:726, road_actions.py:888, services/fight.py:1191 (COUNTED grep 'say=""' on
those lines = 7).

### 2.2 Readers

Readers that look at every kind (any row with the field they test), READ:

| Reader | What it does with rows | Evidence |
| --- | --- | --- |
| ledger.told(but=()) | collects say of rows not yet told, marks them told; kinds in `but` are marked told and not returned | engine/ledger.py:132-142 |
| ledger.untold() | say of rows not told, no marking | ledger.py:158 ; caller world.py:2842 (said_nothing) |
| ledger.untold_deeds() | say of rows with passage_only, not told | ledger.py:163 ; caller world.py:2831 (turn_ticks) |
| ledger.decided(viewer) | say of every row (told or not), limited by visible_to | ledger.py:169 ; caller world.py:5936 (a person answering the player) |
| failures.stood_lines(rows) | one line per row from failures.yaml stood.<kind> filled from row facts; else stood_any | engine/failures.py:84-95 |
| scenes/world.py stood_standin | rows with facts and not told: marks them told, calls stood_lines; else stood_any | world.py:2066-2072 |
| scenes/world.py recover_unshown | rows saved in an operation record that have facts and no shown wait: stood_lines at the next load | world.py:1259-1261 |
| interpreter_context.accumulate | for each of an operation's rows (own, visible): outcome {kind, detail = why or say or facts.what}, kept per turn for the interpreter's context | engine/interpreter_context.py:124-134 |
| recording.Recorder._end_input | writes ledger.last() as "outcomes" and each operation's rows as "operations" in turns.jsonl | engine/recording.py:406-410 |
| tools/rerun.py check_input | compares ledger.last() and operations rows with the recording, exact JSON equality | tools/rerun.py:448-456 |
| input_outcomes.progress | copies op.rows into the character's input receipt | storage/input_outcomes.py:117 |
| purse.flows via scenes/world.py purse_moved | sums amount of rows by kind per reason (in kind, out kind) for the character's rows after _purse_at; gateway's purse check reads it | engine/purse.py:68-77, world.py:220-228, gateway.py:407-412 |
| act.earlier | rows of kind refused or failed of this actor: what the step was after, for the ruling's request | engine/act.py:24, 99-129 |
| observation_answers.capture / last_sighting / last_trail_find / trail_evidence | rows by fields wait_line, quarry_stage, place, seen_*, observation, of, told, op | engine/observation_answers.py:112-155, 192-265 |
| encounter_prose.read | rows by quarry_stage, observation, of, place, told | engine/encounter_prose.py:177-195 |

Readers by kind (the 9 the brief names, then the rest). Only places that test a row's kind or that handle the kind's
rows by name are listed; the generic readers above also see every kind.

gained:
- engine/purchase_writes.py:391: requires exactly one gained row whose item, quantities and lots match what the buyer
  got.
- scenes/compound_turn.py:47: part of "moved" (given or gained with count > 0) for a step's receipt.
- scenes/compound_turn.py:57: lots of gained rows of this actor, for a "return" step.
- scenes/custody_return.py:54: a speaker's recollections include say of given/gained/paid/received/tended rows they
  took part in.
- scenes/custody_return.py:190: a page is not written for the reply when a given, gained or tended row exists.
- scenes/trade_narration.py:387: receipt_with_rows marks a gained or left row told when its item is a stock id of a
  term.
- scenes/combat_scene.py:1726-1729: after a find is renamed, rewrites the say of gained rows for that item.
- scenes/combat_scene.py:1779: aftermath request leaves gained and left out of the told list (listed under their own
  heads).
- engine/failures.py stood.gained list (data/rules/failures.yaml) via stood_lines.

carried:
- No code tests the kind "carried". COUNTED: grep '"carried"' outside tools gives 57 hits; I read the matching lines
  (printed during the survey): they are entity states ("carried" object state), fight fields (down_fate, bodies),
  inventory view keys, and hook names; none reads a ledger row's kind.
- It is read only by the generic readers: told/decided (say), stood_lines (stood.carried), interpreter_context,
  recording.

left:
- scenes/trade_narration.py:387 (as for gained), scenes/combat_scene.py:1779 (as for gained), stood.left list.
- Not the same as op.transfers entries with flow "left" (engine/outcome_prose.py:148-153), which are a separate list
  on the
  operation (see 8).

given:
- scenes/compound_turn.py:47 and :67 (the row's "contract", for a handin), scenes/custody_return.py:54, :108 (the
  receipt
  row for a give: of, to, count, item, say), :190.

paid:
- scenes/custody_return.py:54 (recollections), scenes/trade_narration.py:389 (marks told when a purchase term's
  amount, seller
  and item are in the row's say), purse.flows (out kind of a reason).

received:
- scenes/custody_return.py:54, scenes/compound_turn.py:68 (reward_copper of a handin: why == "reward" and by == target),
  engine/road_aid_writes.py:237 (verifies exactly one received row of the right amount and actor for a rescue's reward),
  purse.flows (in kind of a reason).

refused:
- engine/act.py:107 (act.earlier), engine/outcome_prose.py:129 (failed locks, transfers: reads after.lock_id, item or
  ware, step),
  engine/deed_history.py:25 (receipt: first refused row gives fate and reason), engine/operation.py:226 (stood(op): a
  refused
  row means the step did not stand), scenes/compound_turn.py:48 and :329, scenes/world.py:3850 and :3865 (counts
  refused rows
  before and after a step to stop a road walk), scenes/trade_narration.py:393 (a refused row with why is told as a
  line and
  marked told), engine/interpreter_context.py:127 (detail = why), stood.refused list.

failed:
- engine/act.py:107, engine/outcome_prose.py:129, scenes/compound_turn.py:48, engine/interpreter_context.py:127,
  stood.failed list.

not_done:
- scenes/compound_turn.py:48 only (as part of "refused" for a step's receipt). scenes/work_actions.py:276 builds a dict
  {"kind": "not_done", "facts": ...} and passes it to stood_lines without adding it to the ledger.

Other kinds:
- moved: engine/observation_answers.py:115, :133, :153 (a moved row ends a sighting's memory);
  engine/outcome_prose.py:174
  (the arrival name for an observation). world.py:4574 builds a moved-shaped dict for stood_lines.
- tended: scenes/compound_turn.py:52 (success of a "tend" step), scenes/custody_return.py:54, :190.
- found, happened: by field (quarry_stage, wait_line, observation), not by kind, in observation_answers.py,
  encounter_prose.py,
  world.py:4879 (ledger.last() for a lost species), world.py:1197 (wait_shown markers). The "happened" row with
  wait_shown is
  written by ledger.mark_wait_shown and read at world.py:1197.
- made, changed, closed, hurt, end, took, arrived, departed: no reader tests the kind. Only the generic readers touch
  them.
  took with passage_only is read through untold_deeds (world.py:2831).
- worked, gathered, ended: no writer and no reader.

### 2.3 Where rows are kept after the turn (READ)

- turns.jsonl of a recording: "outcomes" = ledger.last(); "operations" = [{id, kind, rows}] (recording.py:406-410).
- The save: the operation record (kv "operations", NOT_STATE_ROWS in storage/statehash.py:35) holds op.rows;
  operation.py:83
  serialises "rows": list(self.rows).
- storage/input_outcomes.py:117 writes "rows": op.rows into each character's receipt (table input_outcomes).
- A kept golden's rows (COUNTED by scratchpad/golden_rows.py): stub_short 11 outcome rows (gained 1, paid 1, found 5,
  happened 3, moved 1); stub_party 3 (received 1, took 1, failed 1); stub_fight 10 (found 4, happened 2, gained 3,
  received 1). Eight of the 24 kinds appear in the three goldens.

## 3. Every way text reaches the page

### 3.1 The channel and the gate (READ ui/console.py)

- One door per output: _door(name) (console.py:302-349) gates the words (hygiene), then calls the channel's function.
  Outputs written in console.py are declared with @_out (console.py:379-383); the seam names (ask, scope, kind,
  status_block,
  busy_text, panel, setup_progress, home, home_done, creation, creation_done, combat_state) with _seam
  (console.py:386-389).
- STORY = say, narrate, npc_says, dialogue (console.py:24): gated by hygiene.clean, unnote, unstage, undash
  (console.py:255).
- COUNTED = STORY + note, wait, ledger (console.py:211): their mends are counted for hygiene.REPAIRS.
- UNGATED = debug, out; AUTHORED = credits (console.py:207-209).
- Operations hold these outputs until commit: scenes/world.py HELD = narrate, say, npc_says, dialogue, note, wait,
  ledger,
  combat_numbers, legendary_reveal, combat_state, combat_panel, inventory_observation (world.py:1705-1706). PANE
  (combat_state,
  combat_panel), FIRST (combat_state), REVEAL (opening) at 1707-1710.
- The recorder wraps the seven STORY-like outputs (recording.py:54: narrate, say, npc_says, dialogue, note, wait,
  ledger) and
  the turn log taps SHOWN_KINDS (turnlog.py:40: those seven plus combat_numbers and inventory_observation).

### 3.2 The functions and their call sites (COUNTED: grep "console\.<name>\(" non-test; tools/sim count in brackets)

| Function | What it is for | Call sites | Files | tools hits |
| --- | --- | --- | --- | --- |
| note(message) | a bracketed line "[message]" in the story column: the game's own words, refusals, results | 558 | 53 | 50 |
| narrate(text) | a paragraph of narration | 76 | 21 | 45 |
| action_result(message, facts=) | a note plus, inside an operation, stores result_note and result_facts on the operation (console.py:480-492) | 84 | 14 | 0 |
| ledger(message) | a mechanical fact (coins, contract state, a thing taken, a check) kept out of the story column | 61 | 21 | 6 |
| say(text, speaker, gesture, more, named) | speech under a speaker's name; parenthesised paragraphs shown as narration | 17 | 7 | 23 |
| npc_says(label, speech, gesture) | one line of a named person's speech | 6 | 4 | 10 |
| dialogue(before, speaker, speech, after) | narration, one spoken line, narration | 4 | 3 | 3 |
| wait(message) | "(message)" a time passing line | 6 | 3 | 4 |
| print(...) | the console's one way out (every other function ends in it) | 10 | 1 (scenes/home.py) | 3 |
| debug(message) | "[debug] ..." only when the player's prefs have debug | 144 | 40 | 5 |
| out(text) | start-up and shutdown lines, not part of the game | 13 | 2 (main.py, scenes/goddess.py) | 14 |
| credits(text) | the credits file | 1 | 1 | 1 |

Other outputs that put text on the page, COUNTED the same way: panel 15 sites (9 files), combat_state 6 (2), show_help
3 (2),
show_stat_rules 4 (1), status_block 1, combat_panel 1, combat_numbers 1, show_player_block 1, show_journal 1,
show_class 1,
show_actives 1, show_passives 1, show_lessons 1, show_sheet 1, show_inventory 2 (1 file), legendary_reveal 1,
inventory_observation 1, home 1, creation 1, busy_text 1, setup_progress 1. console.header is defined (console.py:728)
with 0 call
sites by "console\.header\(" (the GUI bridge lists "header" at ui/gui/bridge.py:98).
No bare print( in engine, scenes, services, npc, storage, llm, core, character: COUNTED 0.
Dynamic calls: scenes/world.py:1221 (recovery publish), :1249 and :1973 (show) call getattr(console, name) for held
names.

The ways onto the page that do not use console.narrate or console.note directly:
- Held outputs replayed by scenes/world.py show() (world.py:1964-1986) after commit.
- Recovery of an unshown operation at load: recover_unshown (world.py:1167-1262), "No model call is made".
- Stand-ins: show_standin (world.py:2056-2064) calls console.narrate for each line.
- The GUI side: ui/gui/bridge.py:98-101 binds the same names; :289 routes kinds narration, speech, note, wait, ledger,
  combat.

### 3.3 Order on the page: hold, release, flush, mark_passage (READ scenes/world.py)

- hold(op) (1898-1914): replaces each HELD output on the channel with a function that appends (name, args, kwargs) to
  op.held and
  adds the text to op.lines. PANE names return without adding a line. If a line is collecting and an earlier passage
  is pending,
  owe_place(op) puts a "line" marker first.
- owe_place (1921-1926): puts the marker for the one passage of a line of several actions.
- release(op, own) (1934-1962): at commit, calls the real bindings in the order said, stopping lines after a marker
  into the
  marker's list (current), so they wait behind the passage; a "line" marker goes to self.waiting. combat_state shows
  at once
  unless behind a REVEAL marker. Returns how many segments wait. hygiene.book(op.repairs) books the mends counted.
- show(calls, owner) (1964-1986): replays held calls through console (with console.passed(), so the gate is not
  applied twice)
  and, for an owner, keeps page excerpts for the interpreter (interpreter_context.page, store.remember_publication).
- show_after, show_waiting (1988-2011): the lines that waited behind a passage follow it.
- mark_passage(kind, fn, standin, observation="") (2013-2028): inside an operation of a collecting line, queues fn as
  a passage
  run later; with no operation or not collecting, runs fn now.
- run_passages (2030-2054): runs each queued passage as an operation of its own (asked_operation); if it does not
  commit, it
  shows the stand-in and marks the operation "stand_in".
- flush(player_text) (4184-4219): joins the pending events into one passage (groups: ActionOutcome together, Passage and
  Beat alone, others as "The player does several things in order... THEN ...") and calls _narrate_now or
  observation_answers.publish for each; then show_waiting.
- narrate(event, player_text) (4488-4523): if buffering, queues the event (and a "line" marker); else if inside an
  operation of
  a collecting line, mark_passage("passage", tell, standin); else runs now.

mark_passage matches (COUNTED grep "mark_passage(", 14 including the def, so 13 calls):
camp_actions.py:387,399,569,577; combat_scene.py:396,398,1304,1306,
1655,1656; hunt_actions.py:86; world.py:330 (goddess),4518 (narrate).
_narrate_now call sites (COUNTED, 4 including the def): world.py:2843 (said_nothing), 4214 (flush), 4512 (narrate),
4608 (def).
".narrate(" call sites that are not console.narrate: 175 (COUNTED grep "\.narrate\(" minus console.narrate), across 43
files, led by
inventory_actions.py 21, world.py 16, law_actions.py 14, camp_actions.py 12.

## 4. Every place prose is asked of the model, and the checks

### 4.1 Which go through _narrate_now and which do not (READ unless marked)

Through _narrate_now (world.py:4608), by three call sites:
1. flush (world.py:4214): the joined events of a buffered line.
2. narrate -> tell (world.py:4512): a single event, run now or as a passage.
3. said_nothing (world.py:2843): "Tell what the game did this turn" when a turn showed nothing but rows are untold.
Inside _narrate_now the model is called at world.py:4628 (generate "narrate", ActionOutcome events), 4660 (fresh
"narrate",
other events) and 4670 (generate "narrate", one rewrite when a draft claimed a gain the engine did not give).
_narrate_now also branches before the model: observation pages go to scenes/witness_publication.observed_page
(world.py:4612-4619), which has its own "narrate" calls (witness_publication.py:26,111).

Prose requested without _narrate_now (READ the call sites; the call is where the model is asked):
- scenes/world.py:496 narrate_with: fresh "narrate" (opening of a fight start or a sighting; callers hunt_actions.py:85,
  world.py:623).
- scenes/world.py:532 opening_telling's tell(): fresh "combat_opening".
- scenes/combat_scene.py:1319 narrate_round_now: fresh "combat_narrate" (the passage of a fight round).
- scenes/combat_scene.py:1763 aftermath_now: fresh "combat_aftermath".
- scenes/world.py:359 goddess_now: generate "goddess_line" (the goddess's words, shown with console.say).
- engine/observation_answers.py:65 and publish (observation_answers.py:340-360): generate "narrate" to choose
  phrasings, and
  console.narrate of the composed page.
- scenes/physical_request.py:250: generate "narrate" for a physical request's passage.
- engine/trail_writer.py:118: generate "narrate" (temperature 0.3).
- Speech and frames: scenes/banter_actions.py:111 ("exchange"), :195 (fresh "dialogue_frame");
  scenes/mentor_actions.py:89
  (fresh "dialogue_frame"), 152 ("mentor_speech"), 170 ("mentor_voice"), 294 ("mentor_chat");
  scenes/party_actions.py:774
  (fresh "dialogue_frame"), 848 ("hire_chat"); scenes/quirk_actions.py:294 ("hire_chat"); npc/life.py:494
  ("npc_remark"),
  500 ("npc_conversation"); scenes/camp_actions.py:479 ("npc_remark"); engine/partings.py:103 ("npc_parting");
  scenes/world.py:6172
  (fresh "dialogue_frame", READ).
- World prose: engine/moments.py:151 ("moment"), engine/threads.py:532 ("thread_telling"), scenes/arc_actions.py:182
  ("arc_story"), engine/events.py:1065 ("pulse_cataclysm"), engine/pulse.py:734 ("pulse_motive"), engine/stakes.py:93
  ("board_stakes"). I did not read what each does with its answer (GUESSED to be player-facing from the task names).
- hygiene.yaml narrator_tasks = narrate, combat_opening, combat_narrate, combat_aftermath, dialogue_frame, moment,
  road_event
  (READ via yaml). "road_event" has no generate("road_event") call (COUNTED grep "road_event" non-test: 5 hits, all
  "kind": "road_event" source dicts or the road_event method, not a model task name).

The wrapper fresh() is in scenes/voice.py:90-146. COUNTED fresh( call sites with a task name:
world.py:496,532,4660,6172,
banter_actions.py:195, mentor_actions.py:89, party_actions.py:774, combat_scene.py:1319,1763 = 9.

### 4.2 What is checked on a passage, in order (READ)

A. Inside llm/gateway.py generate (the answer loop, gateway.py:348-475), for a passage:
1. Shape and schema: plain passage shape or schema.model_validate_json (gateway.py:350-356). Failure becomes a retry
   with
   "That answer was rejected: ..." (gateway.py:459-475).
2. Backslash escapes mended before any check (gateway.py:359-360).
3. If the contract has spoken(): bracketed paragraph, text copied from the instructions, and truth.check_speech (names
   the
   speaker was not told) (gateway.py:362-381).
4. guard.guarded(task): another alphabet, banned categories (guard.foreign, guard.check); then hygiene.problem(task,
   result):
   escape, broken control char, template, json, placeholder, id, note, stray, "the player" phrasing, and for narrator
   tasks
   first person outside quotes (hygiene.py:125-149); then phantoms.found: a creature not here, sent back once
   (gateway.py:382-399).
5. purse.found: coin told moving in a line where the rows show none moved, sent back once (gateway.py:407-412; reads
   rows via
   purse_moved, 2.2).
6. Stiff speech for REPLY or SPEAKS contracts when the turn has room (gateway.py:413-422).
7. Name check when the engine told them to give their name (gateway.py:423-426).
8. passage_checks.inspect for validation_context["passage_check"]: every check sees the same draft, shares one retry
   (llm/passage_checks.py:5-29). Outcomes per check: clear, rejected_elsewhere, counted, second_stands, retry, no_retry.
9. On acceptance: undash and name mending (gateway.py:445-449). On rejection with no retries left: LLMError after
   attempts (gateway.py:477-479).
B. scenes/voice.py fresh(): after a draft, one rewrite if it reused stale phrasing (5-word shingles of the last 4
passages or
   STALE phrases), leaned on 2 or more worn words, put words in someone's mouth (invented_speech vs the player's
   words), or
   contradicted the game result (outcome_feedback). The rewrite is thrown away and the draft stands if it loses [hN]
   markers or
   (when the draft contradicted the outcome) the rewrite still contradicts, in which case it returns the rewrite. A
   failed
   rewrite returns the draft (voice.py:126-146). turnlog.rewrite records each.
C. In _narrate_now (world.py:4608-4689):
   - ActionOutcome events: trade_narration.read_candidates: a second model reading (generate "read_trade_passage",
     temperature 0, no retry) must match the term sequence, cover every fact, invent or reverse nothing
     (trade_narration.py:359-380). If not accepted, shown = gesture + trade_narration.receipt_with_rows (the engine's
     plain
     receipt, rows marked told).
   - Other events: outcome_prose.read builds Facts (closed locks, failed transfers, encounter); the fresh()
     outcome_feedback
     flags the draft when it contradicts (engine/outcome_prose.py:59-118: lock opened, item taken or handed when the
     row says it
     was not, or an encounter claim). show_conflict (world.py:4587-4606) shows the known result and the untold rows as
     stood_lines when the shown text conflicts.
   - strict (voice_rules.NOTHING in event): if the draft claims a gain, one rewrite at temperature 0.2 with an added
     instruction; if it still claims, voice_rules.ATTEMPT_ONLY is shown (world.py:4667-4679).
   - voice_rules.mention_once for gasp words; complete_observation adds an encounter completion.
D. In the console door: undash, unstage, unnote, clean on every STORY word (console.py:252-257).
E. Scene-owned checks passed as passage_check: combat_scene.py:1319 evidence.check (a position check),
   physical_request.py (several canon_check calls: lines 124,153,168,198,218; READ the call lines only).

### 4.3 What happens when a passage fails (READ)

- The operation that tells it is a passage operation (mark_passage); if it does not commit, run_passages shows
  `standin(rng)`
  and marks it stand_in (world.py:2046-2054). The rows it took to tell are untold again (line_untold, ledger.untell).
- Stand-ins: line_standin (world.py:2545-2550) returns [] when a step also failed and no told rows remain (the part line
  says it), else stood_standin (world.py:2066-2072): stood_lines of untold rows with facts, else failures.stood_any.
  Other stand-ins: failures.round_stood (combat round), failures.goddess_silent, observation receipt
  (world.py:4515-4517).
- Rows with no facts and no say-line in failures stood are told by stood_any (failures.py:93-94).
- At load: recover_unshown (world.py:1167-1262) replays held calls of operations that committed but were never shown,
  one line
  "shown_later" first, then rows with facts as plain lines.

## 5. What the narrator is told about what happened, in order (READ)

For the general passage (flush -> _narrate_now -> place_passage_request):
1. The event string: built by each handler (e.g. trade_narration.purchase(), observation Beat, passage_facts.Passage).
   passage_facts.bind(event, *checks) attaches the per-telling checks (engine/passage_facts.py:51; COUNTED 6 uses of
   passage_facts.Passage/bind outside tests).
2. flush merges events (world.py:4197-4214).
3. _narrate_now: hygiene.undash(event); outcome_prose.read(...): if an encounter, event +=
   observed.encounter.for_narrator()
   (world.py:4645-4650).
4. place_passage_request(event, player_text, exemplars, when) (world.py:4528-4569): marks, truth view lines, crowd and
   news once-only sets, people (first_seen), road_reading.narrator_scene, then wp.narration_request.
5. scenes/world_prompts.py narration_request (world_prompts.py:187-232): GAME STATE (time, gear, place, town), VISIBLE,
   PEOPLE HERE, ALREADY SHOWN, WITH THE PLAYER, habits, who is who, fallen, parts of the place, worn words, marks,
   ground,
   happenings, news, in_view, then "WHAT THE GAME DID THIS TURN (true; tell it, and nothing that contradicts it): " +
   the told list, then "GAME EVENT: {event}" and "PLAYER'S WORDS", then RECENT NARRATION and exemplars.
   The told list is ledger.told() (world.py:4566): the rows' say-lines not yet told, marked told as it is built.
6. For ActionOutcome events: trade_narration.outcome_request(event, rows) = "WHAT THE GAME DID THIS TURN:" + rows' say +
   "GAME EVENT: ..." (trade_narration.py:75-77), the rows read from ledger.this_turn() directly (world.py:4624-4626);
   marked
   told by ledger.told() only after a passage is accepted (world.py:4635-4637).
Other requests that read rows or the told list:
- scenes/world.py:486-505 narrate_with: ledger.told() in narration_request.
- scenes/world.py:514-537 opening_telling: ledger.told() built when the opening is queued.
- scenes/combat_scene.py:1779 aftermath: "WHAT THE GAME DID THIS TURN" from ledger.told(but=("gained", "left")), then
  THE PLAYER FINDS and LEFT LYING HERE built from the fight's own lists.
- A person speaking to the player: world.py:5936 ledger.decided(f"npc:{id}") -> "WHAT THE GAME HAS DECIDED THIS TURN
  (true; say
  nothing against it): ..." in ctx, bearing and knows.
- The ruling request: engine/act.py:131-160 earlier_block lists refused or failed steps of the line ("act.yaml
  earlier").
- The observation path: engine/observation_answers.py capture composes the page from wait_line, encounter summary and
  question answers; it does not use say.

## 6. Recordings (READ engine/recording.py, tools/rerun.py)

### 6.1 What is recorded
Folder per recording: start.db, meta.json, inputs.jsonl, calls.jsonl(.gz), turns.jsonl (recording.py:7-12). Kept
goldens:
data/replay/sessions/stub_short, stub_party, stub_fight (COUNTED ls: 3), scripts data/replay/scripts/stub_fight.py,
stub_party.py.
- meta.json: seed, steps, turn, "data" (rules hash) and "words" (wording hash), model, version, commit, start digest,
  embed,
  backfill, save, budget profile, limit_seconds, budget_cached, plus protocol flags (recording.py:237-263).
- inputs.jsonl: each input text, i, main, turn, steps, actor (recording.py:302-303).
- calls: each chat or embed call: neutral request, its hash "req", answer, finish, usage, error, task, op id, need,
  shape,
  overlap (recording.py:360-387).
- turns.jsonl, one row per main input (recording.py:409-412): i, turn, steps, state (statehash digest),
  outcomes (= ledger.last()), operations (id, kind, rows), presented (shown, stand_in, recovered per op), shown
  (sha256 of the
  STORY-like lines joined with newlines), lines (count), shown_text (the lines; for a re-bless to name the line that
  moved),
  optionally rows (changed state rows and keys).
- The recorder wraps narrate, say, npc_says, dialogue, note, wait, ledger: shown records args joined with spaces plus
  keyword
  values (recording.py:312-325). It does not see combat_numbers, panels or status.

### 6.2 What is compared on replay (tools/rerun.py check_input, 428-463)
After each main input, in this order, each a Parted error naming the input:
1. state digest equal (all tables); the differing tables are named.
2. ledger.last() through json round trip equal to the recorded outcomes. This is whole-row equality, so every field
   including
   "op", "told", "say", "facts" and every caller field must be equal.
3. operations (id, kind, rows) equal.
4. presented list equal (how each operation reached the page).
5. unless --loose: the sha256 of the shown lines equal.
Also: each model call served in order; kind and title must match; unless --loose the request hash "req" must match
(rerun.py:
316-318); a recorded error is raised as a Failure. At the end: every recorded input asked, every recorded call made,
every
played input compared (rerun.py short_of; --loose skips only request hash and words).
Refusals to replay at all: overlapped calls, old-client row shapes, out-of-order call numbers (rerun.py:85-102).

### 6.3 What makes a recording stop matching (READ)
- A data change: meta "data" is storage/statehash.data_hashes()["data"]: every file under data/ except NOT_GAME
  folders, with
  the strings listed in data/rules/wording.yaml removed (so a reworded listed line moves "words" only), plus
  config.MODEL and the
  save schema version migrations.CURRENT (statehash.py:212-238). In rerun.replay a data mismatch prints a warning only
  (rerun.py:378-381); the stop is the first compared difference. Tests hold the kept goldens to the data hash:
  tools/sim/budget_data_459_test.py:94, isolation_456_test.py:127.
- Any new or removed key in the saved state: the state digest includes everything except NOT_STATE_ROWS (kv operations,
  presentation, telling) and NOT_STATE drops (statehash.py:35-36, 59-64).
- Row shapes: any change to a row's field set, a new field, a renamed kind, a changed say string, or whether "told" is
  set
  at the end of the turn changes outcomes (2). I verified that kept goldens carry "told" and "op" in their outcome rows
  (golden_rows.py: stub_short 7 of 11 rows carry told; every row carries op).
- Wording: any change to a string a recording drew moves the call request (hash) or the shown lines hash; a say line
  moves
  both outcomes and shown. data/rules/wording.yaml lists what is wording (comments at lines 1-12, READ); a changed
  line is
  "words", not "data", but the replay still parts where it shows.
- Call order or count: a new model call, or the removal of one, parts the replay (the replay serves rows in file order).
  f470's "new model call goes before its transaction" is a recording concern as well (GUESSED link; not read).
- Operation ids: they come from a stream of their own (operation_record_462_test header, READ); any change in how many
  operations a line makes changes ids in every later row.
- The goldens are re-made with `python tools/rerun.py --golden --rebless` (rerun.py:5-8, READ); 22 tests in tools/sim
  import the
  replayer by name and 48 files in tools/sim mention "rerun" (COUNTED grep -l "rerun" tools/sim = 48 incl. .ran.json).

## 7. Tests in tools/sim that pin page order, rows or wording

COUNTED: 948 files match tools/sim/*_test.py (ls | wc -l). 971 entries in tools/sim in all.

By pattern (grep -lE over tools/sim/*_test.py; file counts):
- ledger.(this_turn|last|told|untold|decided|add|count|totals|begin|end): 56 files
  - ledger.this_turn(: 19; ledger.last(: 25; ledger.add(: 15; ledger.told(: 6
- failures. : 47 files; stood_lines|stood_any|part_stood|round_stood|victory_stood: 11 files
- told.say( : 5 files (the file for the told.yaml lines is told_661_test.py)
- mark_passage|run_passages|show_waiting|.release(|.hold(|.flush(: 29 files
- _narrate_now|.narrate( : 48 files
- turnlog.|shown_text|.shown : 37 files
- outcomes : 99 files (loose; includes the word as prose)
- tools.rerun|import rerun|rerun.replay|rerun.golden: 22 files
- Tests that also touch told lines (ledger.told/untold/decided, told.say, stood_lines, row["say"]): 32 files
  (scratchpad/prose_count.py, pattern in the script).

Tests whose headers say they pin page order, the record or the page, named (READ first lines):
- page_order_722_test.py: one ordered page: the line's one passage has a place on the page (18 checks).
- turn_record_416_test.py: one turn record every writer reads (23 checks).
- passage_stands_464_test.py: the passage as an operation after the commit; stand-ins from rows' facts (21 checks).
- operation_record_462_test.py: the operation record, rollback_op (33 checks).
- page_words_848_test.py: the record keeps the words the page was given; every way onto the page passes the gate (97
  checks).
- console_bytes_579_test.py: what every printing console function writes, compared character for character with
  tools/sim/fixtures/console_bytes_579.json (11 checks).
- told_661_test.py: the engine's told lines (12 checks). wording_835_test.py: reworded sale refusals and fight pane
  lines (14).
- untold_moment_711_test.py (14), stand_in_518_test.py (22; the model-interface fence, not page text),
  registers_633_test.py
  (the registers), rollback_455_test.py, golden_replay_test.py, rerun_441_test.py, rerun_end_731_test.py,
  recorder_440_test.py,
  recording_log_732_test.py, rebless_527_test.py, rebless_keeps_732_test.py, standing_by_863_test.py,
  floor_shown_842_test.py,
  page_echo_671_test.py, page_helper_c165_test.py, page_small_672_test.py, page_measures_test.py,
  outcome_prose_c102_test.py,
  outcome_passage_c132_test.py, trade_narration_c132_test.py, encounter_prose_c111_test.py, input_outcome_c138_test.py.

Tests that compare exact prose or exact told lines, by a heuristic I can state: in each tools/sim/*_test.py, a line that
contains "check(" (or starts with assert, ok(, must() and holds a quoted literal of 20 or more letters, spaces, commas,
apostrophes, periods or hyphens (at least 4 words) next to ==, in, startswith( or endswith(. Result:
199 test files have at least one such line, 395 such lines in all. Top files by that count: frame_test.py 11,
hygiene_test.py 11, ally_by_look_853_test.py 9, prose3_test.py 9, fall_once_768_test.py 7, mentor_test.py 7,
page_words_848_test.py 7, encounter_prose_c111_test.py 6, plain_prose_793_test.py 6, playthrough3b_test.py 6.
This is a lower bound for lines that name prose literally; it misses prose built in f-strings, constants or fixtures,
and counts
literals that are not page text (a stand-in's reply, a prompt fragment). The exact-prose count is therefore a
heuristic, not a
total.
Fixture-pinned text: tools/sim/fixtures/console_bytes_579.json (every printing console function) and the three kept
recordings
(shown hash per input, 7 and 6.2).

## 8. Same job in more than one place (listed side by side, no judgment)

1. "What the game did this turn" as a request block, three builders:
   - wp.narration_request told= (scenes/world_prompts.py:219, fed by ledger.told()).
   - trade_narration.outcome_request(event, rows) (trade_narration.py:75-77, fed by ledger.this_turn() say-lines
     directly).
   - combat_scene.py:1779 aftermath (ledger.told(but=("gained","left"))) plus its own lists.
   And for a person: world.py:5936 (ledger.decided) with a different heading ("WHAT THE GAME HAS DECIDED THIS TURN").
2. Plain stand-in lines from rows: failures.stood_lines is called from world.py:2072 (stood_standin), world.py:1260
   (recovery), world.py:4574 (observation arrival, a hand-made moved dict), world.py:4604 (show_conflict untold rows),
   trade_narration.py:398 (receipt_with_rows), work_actions.py:276 (hand-made not_done dict). Separately,
   trade_narration.receipt_with_rows writes its own refused line (trade_narration.py:393-396) instead of stood.refused.
3. Marking a row told: ledger.told (ledger.py:141), ledger.mark_wait_shown (123), and direct writes at
   observation_answers.py:355,
   outcome_prose.py:51, custody_return.py:354, part_actions.py:1021, trade_narration.py:388,392,396,399, world.py:2071;
   or born told (physical_request.py:326, guild_actions.py:733, inventory_actions.py:1078).
4. Refusing a step: refuse() -> refuse_for() (world.py:2851-2878, one ledger row plus a console.note plus
   refusals.note);
   engine/ruling.py:352 writes a refused row on its own; engine/act.py:871 calls ruling.refuse. A third source of
   refusals:
   facts.settle(combat, act, "refused") in engine/combat.py:2977 (a fight's own fact table, engine/facts.py:29; not
   ledger rows).
5. Coin: purse.move writes paid/received/given rows (40 sites). Coin is also reported by console.action_result facts
   (shop_actions.py:317,420,542 pass paid: amount in result_facts) and by the operation's own purchase record
   (op.purchase) which purchase_writes verifies against the gained row (purchase_writes.py:391).
6. Transfer of goods: ledger rows gained/left/given (above) and op.transfers on the operation
   (engine/outcome_prose.py:145-157
   reads them as (who, flow, what, row)); both are read by outcome_prose.read for the same lock/transfer check.
7. Two kinds of "this turn did X" for a failure: a row of kind refused (with step, what, why, after) and a row of kind
   failed
   (same fields, no say); act.earlier, outcome_prose.read and compound_turn.receipt_of each take both.
8. What the interpreter sees of past turns: interpreter_context.accumulate (rows of an op, kind and detail) and
   interpreter_context.page (the page excerpts); store.remember_publication stores page text. Both fed from show().
9. Page gate: ui/console.py _door mends every output; hygiene.undash is also applied earlier to events and requests
   (world.py:4626, 4645, 487); gateway applies undash_answer on accepted answers (gateway.py:445). The same words pass
   the
   dash mend up to three times.
10. Failed telling: scenes/voice.py fresh (one rewrite), world.py:4670 (one rewrite for a claimed gain),
    llm/gateway.py (retry inside generate), passage_checks (shared retry). Four places each decide a second ask.
11. Counting what the model sent back: gateway.CHECKED and TALLY (gateway.py:76, 178), engine/turnlog.rewrite, and
    tools/turn_counts.py (reads logs). The recorder's own "calls" rows are a fourth record of the same calls.
12. Record of an input: logs/turns.jsonl by engine/turnlog.py (one row per typed line, with shown text and rewrites),
    the recording's turns.jsonl by engine/recording.py (digest, outcomes, shown hash), the save's operations kv, the
    receipt
    table input_outcomes. Four stores of a line's result, each with different fields.
13. Word "ledger": see section 0.

## Not covered

- Per-site reading of each of the 62 ledger.add calls beyond their keyword lists and the lines named above.
- The GUI side (ui/gui/*.py) beyond the two lines of bridge.py that list outputs.
- The full set of narrator-facing model calls in 4.1 under "World prose" and "Speech and frames": I listed them by
  task name
  and file:line and did not read what each does with its answer.
- The tests: I did not read test bodies except headers; the exact-prose count is the heuristic in section 7.
- scenes/trade_narration.py checkable()/body_gesture (lines 239-356), scenes/witness_publication.py,
  scenes/physical_request.py
  checks, engine/encounter_prose.py in full, engine/hygiene.clean in full, engine/guard.py, engine/phantoms.py,
  scenes/voice_rules (the contradicts_nothing and NOTHING checks) were not read.
- Writers and readers inside tools/ (60 tool or test files touch the ledger by grep "ledger\.(add|this_turn|...)", 56
  of them in
  tools/sim).
- The deeds ledger (engine/deeds.py) was named but not read.
