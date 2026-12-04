# Fact check of doc 73's second draft, 2026-12-03

**What this is.** A helper's check of the second draft of `73_first_unfamiliar_action.md`: the two tables of what
was run against the recorded output, the design "as it ran" against the code that ran, what it says of today's code
against the worktree, and its counts. It judged facts only. Its report is below as written, but for paths of the
machine it ran on, which are cut to `scratch/` and to paths inside the repository.

**Result.** 65 statements right, 22 close, none wrong, 1 it could not check.

**What was done about the close ones.**

- Three said "run" for something only the code showed. A run was added for each: E18 (no roll is asked for), E19 (a
  part shut in itself stops the way to the part behind it), and the first character's own list in W1 (the near
  side's line).
- The mover's ground to ground pair counted one where the whole entry moves. The code was corrected and run again;
  the document's row says the entry's quantity.
- The rest were wording, corrected in the document: what the script really did in W3, E1, E6, E7 and E9; two early
  returns of `route`; that a cause's `text` and `perceptible` are kept and read by nothing yet; that "still" means
  the state still holds from any source; where a loose thing's position shows in its line; that a stopped walk costs
  a step; that the old finders of the pick-up are no longer called; the lines that were not listed; three edits in
  `llm/contracts.py`; and the counts (46 replacements, 624 lines).
- The one it could not check, which five changes the verb list still judges: the document now names them.

The draft was edited after this check. By the owner's bar it still needs a check of the text as it stands.

## The report

```text
# Fact check of docs/design/73_first_unfamiliar_action.md (second draft)

Paths: DOC = docs/design/73_first_unfamiliar_action.md, RUN = docs/design/73_first_unfamiliar_action/RUN.md, CODE = .../RUN_CODE.md,
S4 = the scratch build run/s4, WT = the worktree. Nothing was run. The three source blocks and both scripts in RUN_CODE.md are
byte-identical to s4_src/*.py, apply_s4.py, s4_1_walkthrough.py, s4_2_edges.py, and the blocks are present in s4/engine/features.py
and s4/engine/holding.py (checked by script, read only).

Two things hold for every run row. (1) The scripts call the scene's handlers directly (`scene.on_other`, `scene.on_pick_up`,
`scene.walk_to_part`) with a hand-made intent object, inside the character's bound actor and rows. The reader and the interpreter are
never run, so "the ordinary pick-up" means the handler. (2) The output prints "Attempt: ..." only for a failure or a method, so a rolled
success prints nothing extra.

## A. Section 6, the two tables

| Row | Verdict | Evidence |
|---|---|---|
| W1 slide line: no roll, both lines, staff on the ground at the doors, near face, placing 1, one cause | close | RUN.md:67 `('ledger', 'Left at the doors: ash quarterstaff.'), ('ledger', 'Barred: the doors. The ash quarterstaff keeps it so.')`; :70 `on the ground: {... 'part': 'doors', 'face': 'near', 'placed': 1, 'holds_until': 0}`; :71 one cause. Everything is shown except "No roll": no output line shows it. The ruling carries `stakes athletics/hard` (CODE:1115) and the roll is the real seeded one, so a rolled success prints the same. "No roll" rests on `placing.own` (CODE:878-882), not on the output |
| W2 closed and opened: same position, same cause | right | RUN.md:73-74 identical to :70-71 after "the game closed and opened again" (`g.reopen`, CODE:1120) |
| W3 second character: list shows "Barred from the other side." and no staff; walk refused; stays in cellar; take refused; rows theirs | close | RUN.md:75 `'f1 the doors: ... Barred from the other side.'` and no item; :78 `'[The way through the doors is barred from the other side.]'`; :80 `stands at: wine_cellar`; :83 `'[Nothing of that kind is within your reach here.]'`; :79,:84 rows `'of': 'guest'`. "looks" is not a game action: the script calls `targets.targets_for` (CODE:1105,1128), the list the act's model is shown |
| W4 first character walks to the cellar, piles crates, heaves open: stopped at doors with the line; blocked as well; heave refused whole, blockage stays | right | RUN.md:89 `('note', 'The way through the doors is barred. The ash quarterstaff keeps it so.')`; :91 `now stands at: doors`; :98 `plain {'blocked': 2050} ... now {'blocked': 2050, 'barred': 0}`; :101-105 `could not be settled`, `WHAT DID NOT HAPPEN ... state opened`, plain blocked still there |
| W5 pick-up: both ledger lines, one operation, same id | right | RUN.md:108 `'Now in the pack: ash quarterstaff.'`, `'No longer barred: the doors. The way to the doors is blocked; it should be passable again in about 24 hours.'`; :111 `the staff: in the first's pack` (`where_staff` matches on the uid, CODE:1083-1086); :112 `causes [] | plain {'blocked': 2050}` |
| W6 second character walks to the doors: refused by the blockage, today's words | right | RUN.md:115 `'[The way to the doors is blocked; it should be passable again in about 24 hours.]'`. Refused by `open_now` before the route is asked (CODE:285-298 keeps `if ok:` around the route), so this row shows the part itself shut, not a way shut |
| W7 crates cleared, lean line: "Left at the doors", placing 2, no cause, doors open | right | RUN.md:127 `'Left at the doors: ash quarterstaff.'`; :130 `'part': 'doors', 'face': 'near', 'placed': 2`; :131 `causes [] ... way shut: False | the part itself open: True` |
| W8 second character walks to the doors, list shows the staff, takes it, same id | right | RUN.md:136 `now stands at: doors`; :137 `'i1 ash quarterstaff (on the ground, at the doors)'`; :140 `'- Now in the pack: ash quarterstaff.'` (the page line has a "- " the doc leaves out); :143 `in the guest's pack` (uid match) |
| E1 longer form with a loose pole "from the ground": same outcome as short form: "Now at the doors: the boat pole." and the bar | close | RUN.md:153 `['Now at the doors: the boat pole.', 'Barred: the doors. The boat pole keeps it so.']`; :154 pole `('here','part=doors','near',1,'holds_until',0)`. The pole is made by `objects.make` (CODE:1270), a loose thing lying in the place, which doc section 4 calls "lying" and not "ground" (the ground is the item list) |
| E2, E3 partial, short then longer form: both the same, staff worn, doors open, cellar marked | right | RUN.md:163 and :167 `the staff: worn | the doors: {} | the cellar: {'marked': 0}`. Roll forced by `checks.roll` patch (CODE:1186). "doors open" = no barred state in `now` |
| E4, E5 failure, both forms: nothing moved | right | RUN.md:170-171 and :174-175 `'Attempt: failure'`, `worn | the doors: {} | the cellar: {}` |
| E6 crates before the doors, then slide: refused whole, "the doors cannot be got to", staff worn | close | RUN.md:178 `'Your action could not be settled. Nothing was spent or moved.'`; :179 `worn`, plain blocked 2040, no cause. The reason "cannot be got to" is not in the output; it follows from `_thing`/`gets_to` (CODE:896-897) |
| E7 bars from within: staff on far face; from outside "barred from the other side"; staff cannot be found | close | RUN.md:183 `'part': 'doors', 'face': 'far'`; :185 `'The way through the doors is barred from the other side.'`; :187 `'Nothing of that kind is within your reach here.'`. Between the bar and the "from outside" steps the script puts the character back by a direct write `w.ws.player.spot = ""; store.save_player` (CODE:1307-1308), not by a handler |
| E8 staff and pole both bar; one taken, then the other | right | RUN.md:191 `'The ash quarterstaff is free. Still barred: the doors.'`; :194 `'No longer barred: the doors.'` |
| E9 raw write, same staff leaned: record dead, doors open before and after, walk to the cellar goes through | close | RUN.md:197 and :200 `causes [(..., 'DEAD')] ... 'way shut': False`; :202 `page: []` after the walk. Nothing prints where the walker stands or a `moved` row, so "goes through" is inferred from an empty page and no refusal. The raw write is by direct list edits (CODE:1329-1336) |
| E10 staff leaned without being picked up | right | RUN.md:206 `['Now at the doors: ash quarterstaff.', 'No longer barred: the doors.']`; :207 `placed: 2`, `causes []` |
| E11 pack full when the staff is pulled | right | RUN.md:210 `'No room in your pack, so you leave ash quarterstaff where it lies.'`; :211 staff on ground, cause `'stands'`, `way shut: True` |
| E12 age and cap | right | RUN.md:213 staff still on the ground at five days, `listed on the ground: ['ash quarterstaff']`; :214 `lying here: 7 | the pole among them: True | the tunnel: {'barred': 0} | the doors: {'barred': 0}`; :215 `seen lying here: False`. "Six of ten kept" is derived (7 minus the pole; `per_place: 6`, WT data/rules/objects.yaml:18). The take and the "set down plainly" are `w.take` and a direct `objects.drop` (CODE:1380-1382) |
| E13 lantern | right | RUN.md:218-219 `'Lit: the old tunnel. The lantern keeps it so.'`, narrator's list `'... Now lit.'`; :221 `'No longer lit: the old tunnel. Dark again: the old tunnel.'`; :225 `8.1` hours from the first hanging (the second hang is some minutes later); :226 `now {'dark': 0}`, lantern `('here','old_tunnel')`; :228 `['Now in hand: the lantern.']` |
| E14 rolled back after the move | right | RUN.md:230 `rolled_back, failure: RuntimeError`; :232 staff on the ground, cause `'stands'`, `way shut: True` |
| E15 pole broken where it lies | right | RUN.md:235 `['No longer barred: the doors.', 'the boat pole is broken now.']`; :236 `the pole: broken` |
| E16, E17 bare "barred": optional vs required | right | RUN.md:239-240 `'The doors is barred now.'`, `worn`, plain `{'barred': 0}`; :243-244 `could not be settled`, `worn`, `now {}`. "As today" rests on DOC section 3 (measured on today's code), not on these runs. The data flag is set by writing `features.F[...]["held"]` (CODE:1443) |

## B. Section 5, the pseudocode against the scratch code

| Claim | Verdict | Evidence |
|---|---|---|
| 5.1 Position: four keys part, face, placed, holds_until; same on a loose thing and a ground entry; absent / 0 / minute | right | CODE:506 `POSITION`; :553-566 `_set_position` writes both stores; `objects.keeps` (apply_s4 :118-121) `until is not None and (int(until)==0 or int(until)>now)` |
| 5.1 Cause fields | close | CODE:583-585 gives every field the doc lists (id `cause:<part>:<n>` from `causes_made`, holder, state, by list, placed, face, what, lasts, until, text, perceptible, source). `text` ("for the narrator only") and `perceptible` are stored and read by nothing: grep of S4 engine and scenes finds no reader, and the narrator line in RUN.md:69 does not carry the label |
| 5.1 a kept state is never also in `data["now"]` | right | `placing.hold` (CODE:946-960) calls `sustain`, never `features.change`; RUN.md:71 `plain {}` |
| 5.1 names are trial 62's | right | WT docs/design/70_engine_map/S04_lasting_facts.md:393-394 has `holder`, `perceptible "present"`, `lasts`, `source {kind, operation id, actor}`, `id "need:..."`. `while_supported` is new |
| 5.2 `beyond`, `far_region`, `side`, the open place's edges | right | CODE:398-434 (`_graph`: an entry, depth 0 or no links joins HUB; `side` is far only if spot is in the region and HUB is not) |
| 5.2 `route` pseudocode | close | CODE:437-483 does what is written, and also: a goal that is no part returns `(False, start, None)`; a far face of a part with nothing beyond it is unreachable (`(False, start, None)`, :446-447). Neither is in the pseudocode |
| 5.2 table of two kinds of shut `[run]` | close | Plain shut, standing at the part, refused: RUN.md:115 (W6). Kept state, both ways: W3 and W4. "Plain shut, passing through: refused, new" has no run: no script walks to the cellar while the doors carry only a plain block, and W6's refusal comes from `open_now` before the route (CODE:285-298) |
| 5.2 one rule for getting to things; unlinked places play as before | right | `gets_to` (CODE:540), `in_view` (:547), `within_reach` edit (apply_s4 :130-135); no-path fallback CODE:477-478 |
| 5.3 `plain_now`, `live`, `effective`, `now_of`, `way_shut`, `stands` | right | CODE:359-395, :534-537. (`stands` also requires `place == part.place`, immaterial) |
| 5.3 `obstruction`/`open_now` read plain states, no store | right | apply_s4 :91-93 `plain_now(e, minutes)` in `obstruction`; WT engine/features.py:250-270 |
| 5.3 "the list of things an act is shown and the narrator's list of parts pass [the store]" | right | S4 engine/targets.py:89 `now_of(e, ws.minutes, store)`; S4 engine/features.py:518 `now_of(e, ws.minutes, ws.store)`. (`released` also passes it, holding.py:399) |
| 5.4 `move` pseudocode | right | CODE:646-700 and :828-836: raise if `at` and `to` not ground/lying; `was` and out_of_reach; `_placement` returns None for an unknown part, other place, unseen/gone part, or unreachable face; every credit gets `pos`; `released` joined if `was is not None and t.debits` |
| 5.4 table of three pairs | close | Rows match (CODE:709-723, 725-739, 798-807), but ground to ground moves the whole entry, passes `count=held.thing.quantity` yet debits and credits 1 and reports `"" if n==1`; it also resets the entry's `minute` (:733). `hand to lying` and `pack to ground` also gain `part`/`line_at` (apply_s4 :156-158) |
| 5.4 ground to pack puts gear in the pack as itself | right | CODE:747-751 `if inventory.stack_size(lying) == 1: c.inventory.append(lying)`; RUN.md:111,:143. The test is stack size 1, which also covers a non-stacking good |
| 5.4 `take` clears a position; `drop` writes an empty one | right | apply_s4 :103-114 (take pops face/placed/holds_until, part ""; drop sets part "" unless a physical item of the contract pilot, pops the rest) |
| 5.5 `released` | close | CODE:596-628 matches the shape. Differences: "another cause still keeps that state" is `s in after`, which is also true when a plain state of the same name is written on the part; when the part is shut another way by a standing cause it adds the `still` line for that cause, else `open_now`'s reason |
| 5.5 called by mover and by the act after break/hide/destroy; rollback takes it with it | right | CODE:832-833; S4 engine/act.py:1359-1365 (called after any object change from state "here"); RUN.md:230-232 |
| 5.5 age and cap, one rule in `keeps` read by `_faded`, `trim`, `ground_items` | right | apply_s4 :115-129 and :138-141; RUN.md:213-215 |
| 5.6 what the model is shown | close | Item line `i1 ash quarterstaff (worn, main hand)` RUN.md:64 right. The far-side phrase RUN.md:75 right. The near-side phrase "Barred: the ash quarterstaff keeps it so." (holding.told_of, apply_s4 :166-176) is not printed in any run. The loose thing's "(at the doors)" is joined inside the thing's existing parentheses with "; " (S4 engine/targets.py:97-99), so a pole reads `(long, iron shod; at the doors)` |
| 5.6 `own` | right | CODE:865-883 |
| 5.6 `check` | close | CODE:901-927 matches each clause. It also refuses any non-move change on an item target: `if t.kind == "item": return "an act only moves an item of the pack"` (:911-912). Not in the doc |
| 5.6 partial rule: a state with `held_by` refused with the moves | right | apply_s4 :210-211 `... or ch.held_by` (WT engine/act.py:1191 is the line edited) |
| 5.6 apply | right | S4 engine/act.py:1330-1345 and CODE:930-960 |
| 5.6 "the verb list still judges the other five changes and the breaking failure" | could not check | I found no clean list of "five"; the edit only skips the verb list for `moved` (apply_s4 :202-209) |
| 5.7 `walk_to_part` | close | apply_s4 :285-298. Also: a walker brought up to the stop spot costs one step's minutes (`self.advance(step_minutes)`); a route failure with no blocker refuses with `F["refused"]["unknown"]`. Neither is in the pseudocode |
| 5.7 `pick_up` | close | apply_s4 :304-327 matches. Also deleted: the `take_object` fall-through (f592) (:328-329), and the failure lines "far too heavy to carry off.", "Your hands are full.", "You cannot get to that from here." Not in the doc |
| 5.8 the lines | close | The six `held` lines are in features.yaml (apply_s4 :59-65) and the Left/Now lines in moves.yaml (:72-82), word for word. "Nothing of that kind is within your reach here." is a string in `on_pick_up` (apply_s4 :325), not in data. Lines the player reads and 5.8 does not list: `told_of`'s "{Shows}: {the thing} keeps it so." and "{Shows} from the other side." (hard-coded, apply_s4 :174-175), the narrator sentence "{What} is at {part} now." (CODE:960, :966), and the three refusal lines above |

## C. Section 4, today's code in the worktree

| Claim | Verdict | Evidence |
|---|---|---|
| Items on the ground vanish after three days (inventory.py) | right | WT data/rules/inventory.yaml:5 `ground_days: 3`; engine/inventory.py:415-416 |
| Loose things fade after thirty days; cap per place (objects.py) | right | WT data/rules/objects.yaml:20 `fade_days: 30`, :18 `per_place: 6`; engine/objects.py:203-205, 307-317 |
| A quarterstaff is gear | right | WT data/world/items.yaml:20 `{id: quarterstaff, ... slot: main_hand ...}` |
| `unequip` puts gear in the pack | right | WT engine/equipment.py:75-80 `c.inventory.append(item)` |
| `inventory.add` gives a new id | right | WT engine/inventory.py:209-223 `item.model_copy(update={"uid": streams.new_id(10), ...})` |
| A position exists only for a loose thing (`data["part"]`), seven writers, nothing clears it | right | Writers: engine/act.py:1329, markers.py:202, objects.py:113 (`make`), objects.py:266 (`drop`, pilot), physical_placement.py:134, :396, scenes/contract_physical.py:365 = 7. `take` (objects.py:240-256) does not touch it. Ground entries are `{"item", "minute"}` (inventory.py:422) |
| States are `data["now"]`, written by `features.change` alone | right | only WT engine/features.py:235 assigns `e.data["now"]` |
| `holds` is a word rolled when the part is made (`roll_holds`) | right | WT engine/features.py:275-297 |
| Parts have `links` and `depth`; `walk_to_part` asks only about the part walked to | right | WT engine/features.py:80, 314; scenes/part_actions.py:765-776 |
| Chalk Door keeps a wall as two ends, each a place and a spot; live code | right | WT engine/crossings.py:11-16 `here: tuple[str, str]`, `beyond: tuple[str, str]`; :7 `RULE = features.F["chalk_door"]`; data/rules/features.yaml:124. "Live" read from the imports in world.py/field_actions.py/party_actions.py, not run |
| Partial result refuses every non-state change, keeps a state unless it needs a refused change (`resolve`) | right | WT engine/act.py:1188-1191 inside `resolve` (:1104) |
| How hard comes from the model's ruling (`stakes`) | right | WT engine/act.py:1146-1149 `odds(... r.stakes.check, r.stakes.hard)` |
| An act with no roll prints what changed as a note | right | WT engine/act.py:1253-1255 `if not rolled: if told or made: console.note(...)` |
| A second character: `actor.bind`, `store.character_rows` | right | WT engine/actor.py:462 `def bind`; storage/campaign.py:661 `def character_rows` |
| A thing past its age is left out by `objects.here` before `trim` | right | WT engine/objects.py:208-211, :307-317 |

## D. Sections 2, 7 and 8

| Claim | Verdict | Evidence |
|---|---|---|
| S2 row 1, W3, W4, E7 | right | RUN.md:78, :89, :185 |
| S2 row 2 "all" | right | nothing specific to check |
| S2 row 3, E9 | right | RUN.md:197-200 (`DEAD`, doors open after the lean) |
| S2 row 4, E2 to E5 | right | RUN.md:163-175, both forms in each |
| S2 row 5, W1, W5, W8 | right | RUN.md:70, :111, :143 |
| S2 row 6, W4, W5 | right | RUN.md:101-105 (heave refused whole), :112 (blockage after release) |
| S2 row 7, E13 | right | RUN.md:219, :221 |
| S2 row 8, E12 | right | RUN.md:213-215 |
| S2 row 9 "need no roll", E13 | close | E13's ruling carries `stakes ... hard` (CODE:1397) and the roll is patched to success (CODE:1186), so a rolled success would print the same. Proof is in code only (`own`, CODE:878-882) |
| S2 row 10 cap contradiction removed, E12 | right | RUN.md:214 |
| S7 features.py, holding.py, objects.py, inventory.py rows | right | apply_s4 :86-99, :153-177, :102-136, :137-145 |
| S7 act.py/placing.py row, "held_by in the three places" | right | apply_s4 :194, :195 (count 2): three places in act.py |
| S7 contracts.py row "ActChange gains held_by" | close | apply_s4 :182-192 makes three edits: the field, `ch.held_by = code(ch.held_by)` and `ch.held_by` in the known-codes check. Only the first is stated |
| S7 targets.py row | right | apply_s4 :254-281 (seven edits) |
| S7 scenes row | close | apply_s4 :284-330 also adds `of=self.acting` to the closed row (said in 5.7) and removes the `take_object` fall-through (not said anywhere) |
| S7 data row | right | apply_s4 :51-83 |
| S7 "four callers of `now_of` that do not pass the store": battlefield_builder.py:127, road_rescue.py:107, two tools | close | grep in S4 and WT: non-test callers without a store are exactly engine/battlefield_builder.py:127, engine/road_rescue.py:107, tools/action_inference.py:110, tools/approaches.py:712 (correct). Callers that pass it: targets.py:89, features.py:518, holding.py:399. Not mentioned: 11 calls in tools/sim tests, none passing a store (act_595_test.py:85,86,100,185; act_needs_823_test.py:66; act_waits_596_test.py:67,93; improv_outcome_c201_test.py:72; prebuild/first_domino_c124_test.py:160; prepared_ground_c105_test.py:47; registered_opening_c183_test.py:92). They are safe on a part with no causes |
| S7 "the scratch build records any read ... none in these runs" | right | CODE:342-352 `MISSED`; RUN.md:145 and :245 `[]` |
| S8 "not rehearsed" list | right | none of the grammar, a kept ruling read back, "go deeper", the narrator's list for a second character (E13 reads it for the first, CODE:1403), a hidden thing (E15 breaks), a fight is in either script |
| S8 "every one of the project's tests" not run | right | RUN.md:14 |
| Anything claimed run that was not | close | the 5.2 table's "passing through a plain shut part" (see B); "looks" in W3; "no roll" in W1 and E13 |

## E. The counts in section 6

| Claim | Verdict | Evidence |
|---|---|---|
| "Twelve files were edited" | right | apply_s4 edits via `edit()`: features.yaml, changes.yaml, features.py, objects.py, inventory.py, holding.py, contracts.py, act.py, targets.py, part_actions.py, inventory_actions.py = 11; moves.yaml is rewritten whole (`write`, :72) = 12 |
| "one was added" | right | `engine/placing.py` (apply_s4 :178) |
| "about 45 exact replacements" | close | Counting the `(old, new)` pairs by script: 2+2+4+5+3+3+3+13+7+2+2 = 46 (one pair, act.py :195, has count 2, so 47 strings replaced), plus one slice cut of the old `move` out of holding.py (:150-152). RUN.md:9 says 44, which is wrong |
| "the new source is about 620 lines" | right | fenced blocks 162 + 333 + 125 = 620 lines; the files on disk have 164 + 335 + 125 = 624. Not counted: the 11-line `told_of` appended inside apply_s4 (:166-176). RUN.md:9's "627" matches neither count |

## Wrong
None in the document's own claims.

## Close (correct statement)
- W1 and S2 row 9 "no roll": say "no roll by the engine's rule (`own`); the output cannot show it, a rolled success prints the same". A shown no-roll would need a forced failing roll on the slide line.
- W3 "looks": the script reads the act's list of targets, not a look action.
- E1 "from the ground": the pole is a loose thing lying in the place (store "lying"), not the ground list.
- E6: the output shows only "could not be settled"; the reason is code.
- E7: the "from outside" step puts the character back with a direct write of `spot`.
- E9: "goes through" rests on an empty page, no position or row printed.
- 5.1: `text` and `perceptible` on a cause are read by nothing; "for the narrator only" is not yet true of the run.
- 5.2 pseudocode: add the two early returns (no such goal, no far face). 5.2 table: the plain-shut "passing through" cell has no run behind its `[run]`.
- 5.4 table: ground to ground moves a whole entry but counts one, and resets its age.
- 5.5: "another cause still keeps that state" is "the state is still in the part's states, from any source".
- 5.6: loose thing's "(at the doors)" is inside the existing parentheses, joined with "; "; `check` also refuses non-move changes on an item target.
- 5.7: a stopped walk costs a step's minutes; `pick_up` drops the f592 `take_object` fall-through and has three more failure lines.
- 5.8: not every line the player reads is listed or in data (see the B row).
- S7: contracts.py has three edits, not one; the scenes row omits the `take_object` removal; `now_of` has 11 more callers without a store in tools/sim tests.
- S6: 46 replacement pairs (47 strings), plus the slice cut; RUN.md's 44 and 627 are off.
- Could not check: "the verb list still judges the other five changes".
```
