# Fact check of doc 73's third draft and its SUITE.md, 2026-12-03

**What this is.** A helper's check of what the third draft changed: the suite's numbers and the cause given for each
failure, against the runner's output; sections 5.2 and 5.6, against the code that ran; the new rows of section 6,
against the scripts' output; and the table of differences, against today's code. It judged facts only. Its report is
below as written, but for paths of the machine it ran on, and for characters outside plain ASCII, shown as "?".

**Result.** About 70 statements right, 12 close, 2 wrong. Every number of the suite and both sets of failing tests
were right.

**What was corrected.** The two wrong ones: `road_offer_c210` has eight pins in the last run, not seven; and
`load_and_slow_526` fails on the data key alone, so it is with those six. The close ones: the grammar also differs
in a request; what `stand_in_518` prints; that the weight fault was found in tracing; what `line_patterns_648` pins;
the third case of standing before a part; what `check` and `apply` leave unsaid; where the character stands in S3;
and which run shows rows 3 and 7 of the table.

The documents were edited after this check.

## The report

```text
# Fact check of doc 73, third draft (changed parts)

Paths: SO = scratchpad/suite_out; S4 = scratchpad/run/s4 (scratch build); WT = the worktree; D = WT/docs/design/73_first_unfamiliar_action.md.
Method: ok/FAIL lines counted with grep; failure sets computed with sort/comm from the "FAILED:" lines.

## A. SUITE.md and section 7 against the runners

### A1. The numbers table

| Claim | Verdict | Evidence |
|---|---|---|
| Doc 72's whole suite 941 of 948 | right | WT/docs/design/72_engine_plan/SUITE.md:13 "941 of 948 test files passed" |
| 166 picked tests, earlier build: 159 | right | SO/b_rel.txt "159/166 passed"; 159 ok lines, 7 FAIL lines |
| Same 166, stage 4 first time: 153 | right | SO/s4_rel.txt "153/166 passed"; 153 ok, 13 FAIL lines |
| Whole suite, earlier build: 930 of 948 | right | SO/b_full.txt "930/948 passed"; 930 ok, 18 FAIL |
| Whole suite, stage 4 first time: 923 | right | SO/s4_full.txt "923/948 passed"; 923 ok, 25 FAIL |
| Whole suite, stage 4 after mends: 924 | right | SO/s4_final.txt "924/948 passed"; 924 ok, 24 FAIL |
| "Eighteen fail on both copies, six more on the stage 4 copy only" | right | b_full fails 18, s4_final 24; both = 18 (identical set), s4-only = 6, b-only = 0 |

The six: improv_outcome_c201, road_offer_c210, budget_cached_538, narrow_reads_641, stand_in_518, think_ab_533.
The eighteen: actor_632, budget_data_459, cited_files_787, datahash_split_718, game_files_788, golden_replay, imports_514, isolation_456, layers_517, line_patterns_648, load_and_slow_526, one_constructor_450, questions_gone_860, rebless_527, rebless_keeps_732, relief_game_check_c210, remark_850, rerun_end_731.

### A2. The six that fail only on the stage 4 copy (SO/s4_final/*.py.out)

| Claim | Verdict | Evidence |
|---|---|---|
| improv_outcome_c201, case "wrong_place" | right | improv_outcome_c201_test.py.out:130 "FAIL wrong_place", :425 "AssertionError: ['wrong_place']". Case is tools/sim/improv_outcome_c201_test.py:107; ruling moves to the slab (:32 `to=code(slab.ref)`) |
| Today the verb list refuses it (before) | right | WT engine/act_object_scope.py:49-57 allows `moved` only when a clause matches a PATIENT/DEST form |
| road_offer_c210: "seven pins" | **wrong** | s4_final/road_offer_c210_test.py.out has 8 `FAIL (pins)` lines (12,24,36,48,60,72,119,120; ":298 FAIL 8 failed"). Seven was the first run only (s4_rel: ":298 FAIL 7 failed"); the 8th (schema, :120) appeared after the held_by grammar mend |
| budget_cached_538 parts at "call 58 (input 27, 'ActRuling'): the game asked in other words than the recording" | right | budget_cached_538_test.py.out:169 and :328, quote exact |
| narrow_reads_641 same | right | narrow_reads_641_test.py.out:16 |
| think_ab_533 same | right | think_ab_533_test.py.out:16 "parted at input 27 of 41: call 58 (input 27, 'ActRuling')..." |
| stand_in_518 same | close | stand_in_518_test.py.out:20 shows only `'matched': 26, 'of': 41`; the "ActRuling ... other words" sentence is not in this .out. Input 27 of 41 is consistent, not quoted |

### A3. Six faults the tests found (first run on stage 4 copy -> s4_final)

| Claim | Verdict | Evidence |
|---|---|---|
| act_595, shove: no weight check in the lying-to-lying branch | close | Code is right: S4/engine/holding.py (`pair == ("lying","lying")`) calls `objects.displace` with comment "a heavy thing may be, as today"; no weight test. But act_595's only failing check in s4_rel/s4_six is the crates/"moved" one (act_595_test.py.out:14); no first-run failure shows the shove fault. "Made act_595 fail" for this fault could not be confirmed |
| act_595, no_roll applied after the checks | right | act_595 FAIL in s4_rel (.out:14 "WHAT DID NOT HAPPEN ... the stack of crates: moved."), ok in s4_six3 and s4_final. S4/engine/act.py:833-836: `v = validate(...)` then `if v.ok: v.ruling = placing.no_roll(T, v.ruling)` |
| objects_592: pick-up told less; heavy and full hands refused flat | right | s4_rel/objects_592_test.py.out:8 "FAIL ...narrator is told the character carries it ['The player picks up the rope ladder.']" and :15 "FAIL a heavy thing is never carried off ... []"; passes in s4_final. Mend visible: holding.py `("lying","hand")` row `say="The player carries ... now, in hand."` |
| act_grammar_606: held_by in contract, not in grammar | right | s4_rel/act_grammar_606_test.py.out:15 "... [{'held_by'}]"; S4/engine/act.py:194 `props["held_by"] = (enum(...) if how == "state" else {"type":"string","maxLength":0})` |
| owned_state_633: probe was a list in the game's module | right | s4_rel/owned_state_633_test.py.out:5 "engine.features.MISSED"; no MISSED in S4/engine/features.py; probe is `MISSED` in the script (RUN_CODE.md s4_3 :1233) |
| night_crashes_492: age floor lifted to zero | right | s4_full/night_crashes_492_test.py.out:5,7 FAIL; passes in s4_three and s4_final. S4/engine/objects.py `_faded`: `since = touched`, raised to `holds_until` only `if e.data.get("holds_until")` |
| First-run status of the six | right | act_595, objects_592, act_grammar_606, owned_state_633 FAILED in s4_rel.txt; night_crashes_492 FAILED in s4_full.txt (not in the 166); none in s4_final.txt |

### A4. The eighteen that fail on both copies: first failing line (SO/b_full)

| Group in the doc | Test | Verdict | Evidence |
|---|---|---|---|
| data key | budget_data_459 | right | .out:23 "the golden was made on this data: its hash is the tree's ('479f..','467c..')" |
| data key | datahash_split_718 | right | .out:27 "stub_short was made on these rules ... ('479f...','467c...')" |
| data key | isolation_456 | right | .out:12 "the data hash is the golden's" |
| data key | layers_517 | right | .out:5 `'meta_moved': ['data']` |
| data key | rebless_keeps_732 | right | .out:8 "meta.json moves only in when and on what commit ... ['commit','data','made']" (data and commit) |
| replay, page differs | golden_replay | right | .out:1 page lines differ; :2 data-hash warning |
| replay, page differs | rerun_end_731 | right | .out:602 "parted at input 42 of 43: the game stopped short of the recording..." plus data-hash warning |
| replay, page differs | load_and_slow_526 | **wrong** | .out:30,43 "FAIL stub_short replayed in slow mode matches every input ... all 41 inputs matched" / "all 15 inputs matched (86 model calls served)"; the only complaint is "warning: this recording was made on other rules or content (its data hash differs)". It belongs with the data key (6 there, 2 in the replay group) |
| counts | actor_632 | right | .out:44 "a count that fell is lowered here ({'scenes': 789...}, {'scenes': 792...})" |
| counts | line_patterns_648 | close | .out:5 "no file searches the whole line more than it did ... but beside a raise named here {'engine/holding.py': ['engine/holding.py:32 words re (from turn)']}". It is a new file (holding.py) that reads the line, not a count that B1-B5 move |
| git commit | relief_game_check_c210 | right | .out:24 FAIL run.json "commit..."; tools/sim/relief_game_check_c210_test.py:241 needs `len(run["commit"]) >= 7` |
| git commit | remark_850 | right | .out:117; remark_850_test.py:566 `git show HEAD:npc/prompts.py` |
| "Six known from doc 72: five on the branch, one skips 'scratch'" | right | The six are cited_files_787, game_files_788, imports_514, one_constructor_450, questions_gone_860, rebless_527; WT/docs/design/72_engine_plan/SUITE.md:18-25 lists them; :18 questions_gone is the "scratch" one; phone_lan fixed |

### A5. Request differences

| Claim | Verdict | Evidence |
|---|---|---|
| `moved` lands "on resource, object, item" where it said "resource, object" | right | diff WT/data/rules/changes.yaml vs S4: `moved: {lands_on: [resource, object]}` -> `[resource, object, item]` (also `kinds` gains `item`) |
| Gear the line speaks of is listed "copper longsword (worn, main hand)" | right | S4/engine/targets.py: `spoken = holding.words(line)` ... `f"{r.name} ({where})"`, `where = f"worn, {slot}"` |
| "Two things differ in every request": these two | close | Not the only two. After the `held_by` mend the grammar differs in every act request: s4_rel road_offer line 12 schema `3b6e1a3292cd` equals HEAD's; s4_final line 12 schema `1b625b52ee1d` against `3b6e1a3292cd`. Also, when something is kept or placed, part lines gain "Barred: X keeps it so" and object lines gain "at <part>" (S4/engine/targets.py: `holding.told_of`, `f"at {at.name}"`), and `item` joins `kinds`. For plain scenes (road_offer) the request text differs by the two listed things; the schema differs as well |

## B. Section 5.2 against S4/engine/features.py (`_graph`, `beyond`, `before`, `standing_face`, `route`, `with_it`, `way_shut`)

| Claim | Verdict | Evidence |
|---|---|---|
| Far side = parts it links to that lie deeper | right | features.py `beyond`: `links ... depth(parts[l]) > depth(e)` |
| Open place leads to every part that is an entry, depth 0, or has no links | right | `_graph`: `depth(e) == 0 or e.data.get("entry") or not edges[ref]` |
| Stands before near face: at the part; and, when the open place leads to the part, in the open place or at another part it leads to | right | `before`: `{e.ref, HUB} \| set(edges[HUB])` |
| "When the part is shut in itself, only at it" | right | `before`: `if not open_now(e)[0]: return {e.ref}` |
| (omitted) a part the open place does NOT lead to | **omission** | `before` last line: `{e.ref} \| {n for n in edges[e] if n not in beyond(parts,e)}`: a deeper part with no entry link is also stood before from its neighbours that are not beyond it. The prose and `with_it` pseudocode never say this |
| route: step stopped by a standing cause that shuts its way and the other lies beyond it | right | `route.blocked`: `x in shut and y in beyond(parts, parts[x])`, both directions |
| route: or b is a part shut in itself (plain state, tide, closed panel) | right | `blocked`: `b in parts and not open_now(parts[b])[0]`; `open_now` covers obstruction, tide, operable closed (features.py:262-267). Only b is tested, not the part walked from |
| route: among shortest ways, first never stopped -> true | right | `ways(...)` with `dist[b]==dist[a]+1`, sorted order; `if stop is None: return True, None, None` |
| route: else (false, part before the stop on the first way, what stops) | right | `first = first or stop`; `return False, first[0], first[1]` |
| route: no way at all -> true | right | `if goal not in dist: return True, None, None` |
| route: "if goal is no part of this place: return (false, start, none)" | close | code allows goal HUB (the open place), and maps a start that is not a part to HUB (`start = start if start in parts else HUB`); also returns true when start == goal. None of the three is in the pseudocode |
| "a longer way round is never taken by itself" | right | `ways` keeps only shortest ways |
| with_it: no part beyond / open place -> walk would go (route) | right | `if not far: return route(...)[0]` |
| with_it: far/near formulas, `through` = no standing cause shuts the way | right | `through = not way_shut(...)`; `face == "far": s in far or (through and s in near)` and mirror |
| with_it: "no walking is counted" | right | no `route` call on the beyond path |
| with_it (omitted) | omission | `spot` not a part becomes HUB; unknown part_ref -> False (`if part_ref and e is None: return False`) |
| standing_face: "far" if spot in beyond(part) else "near" | right | features.py `standing_face` |
| Table: plain shut state -> "Passing through: refused: new"; thing-kept -> "refused both ways" | right | `blocked` refuses entering a part shut in itself; thing-kept bars are in `shut` and refused both directions. `obstruction` (features.py:250) reads plain `now_of`, so a thing-kept bar does not shut the part itself |
| "a walk that is stopped brings the walker up to what stops them ... at the cost of a step's minutes" | right | S4/scenes/part_actions.py:773-775 `self.advance(step_minutes); self.reach_part(at)` |

## C. Section 5.6 against S4/engine/placing.py and the act.py edits

| Claim | Verdict | Evidence |
|---|---|---|
| `one_form`: a held-marked state, `because "earlier"`, needing a move of a thing to that same part, with no held_by, gets held_by = that thing | right | placing.py `one_form`: `ch.because == "earlier" and F["becomes"][state].get("held")`, `moves[m].to == ch.target` -> `held_by: src.target`; called at act.py:833 before `validate` |
| `check`, moved of an item or loose thing: part of this place, thing still there and reachable, standing where the part's face is reached -> "ok" | close | placing.py `check`/`_thing`: also refuses "a thing is moved to a part of this place" when `to` is not a part (omitted); reach by `in_view` is tested only for ground/lying things, not worn/pack/hand (fine, but unsaid); face from `standing_face(spot)` |
| any other change to an item: "an act only moves an item of the pack" | right | placing.py `check`: `if t.kind == "item": return "an act only moves an item of the pack"` |
| state on a part with held_by: holder a thing; state marked held; then the same checks as a move | right | placing.py: "what keeps it so must be a thing", "nothing set down keeps a part {state}", `_thing(ws, actor_id, s, t)`. The code also applies to `becomes == "access"`, which the doc does not mention |
| opened on a part whose way a thing keeps shut: "a thing holds it shut" | right | `state == "opened" and features.way_shut(...)` |
| held: required with no held_by: "it needs the thing that keeps it so" | right | placing.py last branch |
| "the verb list is not asked" for a move | right | act.py:597-604: `staged` "ok" skips the object-scope branch |
| (omitted) a staged "ok" is still refused when a change it needs was dropped | omission | act.py:598-599 `if staged and set(ch.needs) & gone: why = "it needs a change that did not hold"` |
| `no_roll` after the checks, over the changes that stand; placing = every change a thing put at a part, or a state with held_by; sense "yes", stakes cleared | right | placing.py `no_roll`; act.py:835-836 only `if v.ok`; `bool(r.changes) and all(...)` so none left = rolled as ruled |
| partial result: a state with held_by is refused "it only half worked" | right | act.py:1203 `... if ch.becomes != "state" or ch.held_by` (all non-state changes were already refused on a partial) |
| apply: moved t to p: `move(t, at=p)` "once for each thing" | close | placing.py `put`/`_place` call `holding.move` on every moved change; `done[t.ref]` is recorded but never consulted by `put`, so a thing named in two moved changes is moved twice. Also `to` is "ground" for worn/pack/ground, "lying" for a thing in hand or lying (unsaid) |
| apply: state with held_by: transfer made above or move now; if not whole or not at p, nothing is shut; else Cause on tr's credit, position stamped with holds_until, row `changed` | right | placing.py `hold`: `done.get(s.ref)` else `_place`; `tr.status != "all"`, `pos[0] != part.ref` -> ""; holding.py `sustain` appends cause, `_set_position(... holds_until)`, `result("changed", ...)` |
| apply: broken, hidden or destroyed of a loose thing: as today, then `released` | right | act.py:1360-1370 `holding.released(...)` after `objects.change` |
| "Why no_roll comes after the checks [suite: act_595]" | right | see A3 |

## D. Section 6 against RUN.md and RUN_CODE.md

| Claim | Verdict | Evidence |
|---|---|---|
| W8: closed and opened with the staff leaning: same position, no cause, way open | right | RUN.md "the game closed and opened again, after the lean": staff `{'minute': 620, 'part': 'doors', 'face': 'near', 'placed': 2}`; "causes [] ... way shut: False" |
| W8: from the cellar the second character's list shows the staff at the doors | right | RUN.md: "'i1 ash quarterstaff (on the ground, at the doors)'" |
| S1: staff on the far face; list shows "Barred from the other side." and no staff | right | RUN.md S1: `'face': 'far'`; `[guest] is shown: ['the doors: ... Barred from the other side.']` |
| S1: walk to doors arrives; take refused; walk to cellar refused "barred from the other side", stays at the doors | right | RUN.md S1 lines 3-6 |
| S1: refused at the doors, arrive at the chute, refused at the chute (still outside) | right | RUN.md S1: `now stands at: coal_chute`, take refused. The chute is a depth 0 part (RUN_CODE.md:1281) |
| S1: walk to cellar "by the chute"; list then shows the staff and "Barred: the ash quarterstaff keeps it so." | right | RUN.md S1: stands at wine_cellar; `'ash quarterstaff (on the ground, at the doors)'` (route not printed; "by the chute" is inferred, the chute links to the cellar) |
| S1: they take it; "No longer barred"; can then walk to the doors | right | RUN.md S1 last lines |
| S2: walk goes by the chute, as short as the doors; walker not told the doors are barred | right | RUN.md S2: `page []`, stands at wine_cellar; RUN_CODE.md:1281-1283 doors and chute both depth 0, both link to the cellar, so both ways are 2 steps |
| S3: turned back at the doors; staff out of reach from the cellar | right | RUN.md S3 lines 3-4 |
| S3: "walk out by the chute and, standing in the yard, take the staff from the outer face" | close | RUN.md S3: guest stands at `coal_chute`, a part ("a hatch in the yard wall, and a slide down", RUN_CODE.md:1281), not "in the yard"; the open place and parts it leads to are one standing ground (matches the paragraph after the table) |
| "All nineteen came out the same before and after the rule for reach was replaced" | right | scratchpad/run/out_s4_2.before.txt (18:55) and out_s4_2.txt (19:18): `diff` is empty; both hold 19 "######## E" headers. out_s4_1.before.txt differs from out_s4_1.txt only by the added W8 close-and-open step (lines 86-90), not by an outcome. Cannot confirm from the folders which rule the .before run used (only its timestamp) |

## E. The eleven meaningful differences ("before" against the worktree's code)

| # | "Before" claim | Verdict | Evidence | "Shown by" check |
|---|---|---|---|---|
| 1 | Move to one part, ruling moves to another: refused | right | WT engine/act_object_scope.py:49-57; the earlier build (no stage 4) passes c201 wrong_place (not in b_full fails) | right: s4_final improv_outcome_c201 .out:130 |
| 2 | Climb crates, ruling also moves crates to a barred door: verb list dropped the move, climb rolled | right | WT tools/sim/act_595_test.py:77-85 (door barred, `shuts: true` in WT data/rules/features.yaml:112) and :162-168 | right: the test passes in s4_final. Door is barred by a plain state, which `route`/`open_now` treats as unreachable |
| 3 | Pack/worn/held thing cannot be put at a part; act moved only a thing lying there | right | WT engine/act.py `was != "here"` branch; `moved` lands only on resource/object | close: W1 (worn) and W7 (pack) show it; the "hold" case is shown by E13 (lantern in hand re-hung), not W1/W7 |
| 4 | Take any lying thing wherever you stand | right | WT scenes/inventory_actions.py:475-484 (`inv.pick_up`, `take_object`) no spot test. A mounted physical item was already limited (WT engine/objects.py:214-218) | right: W3, S1, S3 print "Nothing of that kind is within your reach here." |
| 5 | Walk to the cellar while doors barred | right | WT scenes/part_actions.py walk tests only `features.open_now(e)` of the target | right: W4, S1, S2; "a step's minutes pass" is in S4/scenes/part_actions.py:774 but no run prints minutes |
| 6 | Walk behind a blocked/flooded/collapsed part | right | same | right: E19 |
| 7 | One act clears bar, blockage and collapse together | close | WT data/rules/features.yaml:113 `opened: undoes: [blocked, barred, collapsed]`; true for plain states | close: W4 shows a thing-kept bar plus a blockage and a refused heave; no run has a collapse or a plain bar cleared "as before" |
| 8 | Placing rolled as hard as ruled | right | WT act_595_test.py:162-168 shows a moved ruling with a hard roll | right: E18 (die raises if asked; 0 rolls) |
| 9 | Gear gone after 3 days, loose thing after 30 | right | WT data/rules/inventory.yaml:5 `ground_days: 3`; data/rules/objects.yaml:20 `fade_days: 30` | right: E12 |
| 10 | Drop gear, pick up: new id | right | WT engine/inventory.py:219-223 `inventory.add` builds `uid: streams.new_id(10)`; scenes/inventory_actions.py:67 `to_pack` -> `inv.add` | right for the staff by the id check (RUN_CODE.md:1352); W9/W5 print "in the pack", id match is in the script |
| 11 | Nothing | right | no `released`/"No longer" in WT engine | right: W5, E8, E13 |

Pinning (rows 3 to 11): I found no test in WT tools/sim that pins rows 3, 4, 5, 6, 7, 9, 10 or 11 (searched "Nothing of that kind", "holds_until", "No longer barred", walking to a part behind a blocked part; chalk_door_c119_test.py:136 tests a collapsed endpoint of a chalk-door crossing, not a walk). Row 8 is brushed by act_595_test.py:162-168 (a moved ruling rolled hard), which passes only because the move is dropped; row 10 is not pinned (WT tools/sim/gift_handover_c169_test.py:55 asserts a changed uid for a gift, a different case).

---

## Wrong
1. A2 / SUITE.md:41: "road_offer_c210: seven pins". In the last run (s4_final) there are eight `FAIL (pins)` lines. Seven was the first run; the eighth (schema) appeared after the `held_by` grammar mend. Correct: "eight pins, the last because the grammar now offers held_by".
2. A4 / SUITE.md "three that replay a kept recording whose page now differs: ... load_and_slow_526": that test's replays match every input; it fails on the data-hash warning only. Correct: put it with the data key (six there), leaving golden_replay and rerun_end_731 as the two page cases.

## Close
1. "Two things differ in every request": the grammar (schema) differs as well after the mend (s4_final road_offer line 12 schema hash `1b625b52ee1d` against `3b6e1a3292cd`), and part/object lines change when something is kept or placed.
2. stand_in_518: the "ActRuling ... other words" quote is not in its .out; only "matched 26 of 41".
3. Fault 1 in the table (act_595, weight on shoving): code is as stated, but the first stage 4 run shows only one act_595 failure (the no_roll order); that the shove fault made a test fail could not be confirmed.
4. line_patterns_648 is not "a count B1-B5 move"; it is a new file (engine/holding.py:32) that reads the whole line, beside a named raise.
5. 5.2 prose omits the third case of `before` (a part the open place does not lead to: at it and at its neighbours that are not beyond it), and route's HUB goal / non-part start / start == goal; `with_it` omits spot-not-a-part -> open place.
6. 5.6 `check` omits "a thing is moved to a part of this place", the dropped-need refusal (act.py:598), and the `access` case; "once for each thing" is not enforced (a thing named in two moved changes is moved twice).
7. S3 "standing in the yard": the character stands at the coal chute part.
8. Row 3 "shown by W1, W7": hand-held case is E13; row 7 "shown by W4": no collapse or plain bar case is run.
```
