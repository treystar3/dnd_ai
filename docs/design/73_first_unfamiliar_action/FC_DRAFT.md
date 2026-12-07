# Fact check of doc 73's first draft, 2026-12-03

**What this is.** A helper's check of the first draft of `73_first_unfamiliar_action.md`: section 2 against the
recorded output of the two scripts, section 3 against the code, and what sections 4 to 6 say of today's code. It
judged facts only, not the design. Its report is below as it was written, but for paths of the machine it ran on,
which are cut to `scratch/` and to paths inside the repository.

**Result.** 61 statements right, 4 close, 1 wrong, 3 it could not check.

**What was corrected in the draft after it.**

- Wrong: "the verb list is read in three places". It is entered at three calls, and its refusal is read in two
  more places, one of them in a pilot's file. Sections 3.8, 4 (D4) and 6 now say so.
- Close: the pilot's line that writes a part's `now` back as a copy (3.3); line 1299, not 1298 (3.3); what a lock
  record is (3.5); the fields of trial 62's condition and where it is kept (3.10).
- Section 2 now names four limits of its runs: handlers called directly, the second character a stand-in record,
  the second cause written directly, and an empty pack.
- Section 6 now says that two files it names are made by earlier builds and are not in the tree today.

The draft was edited after this check. By the owner's bar it still needs a check of the text as it stands.

## The report

```text
# Fact check of docs/design/73_first_unfamiliar_action.md (tree: codex/trial-62 worktree, HEAD 3196c14)

Paths in the evidence column are relative to the worktree root `` unless they start with `out_`/`r1x_` (the run folder).
Nothing was dropped for lack of a source; the ones I could not confirm are listed as "could not check".

## A. Section 2 (the measured table) against out_r15.txt, out_r16.txt and the two scripts

What the scripts really did (applies to every row): each case calls the game's own handlers directly (`scene.on_other`, `scene.on_pick_up`, `scene.walk_to_part`, `scene.on_drop`) inside `ws.operation(...)`, not the whole `turn()` with the reader. The ruling is a stub value (`stub.act_ruling`), every roll is forced to success (`checks.roll = lambda ...: ("success", 1)`), the doors are registered by `features.register`, the staff is made by `objects.make`, and "carried" is by a real `on_pick_up`. The save and load is `g.reopen(opening=False)`. The "second character" is NOT a second scene: it is `simlib.stood_beside(ws, "second")` (a deep copy of the player under another id) swapped into `ws.player` of the same scene (r15 lines 137-146; simlib.py:1128 "until a scene holds several").

| # | Claim (section 2 row) | Verdict | Evidence |
|---|---|---|---|
| A1 | First line verbatim, ruling moves staff and bars doors: refused "Your action could not be settled. Nothing was spent or moved."; verb list dropped first change, second fell with it | right | out_r15.txt:6 `page: [('note', 'Your action could not be settled. Nothing was spent or moved.')]`; :8 `dropped: [((1, 'o1', 'moved', 'f1'), 'the declaration does not establish that effect on this object'), ((2, 'f1', 'state', 'barred'), 'it needs a change that did not hold')]`. The staff was carried in the hand here (:2), as the section's lead-in says. |
| A2 | Same line, fresh game, ruling only "barred": doors barred with no end, staff still in the hand | right | out_r15.txt:21 `the doors: ({'barred': 0}, (False, 'The way to the doors is barred.')) | the staff: ('carried', 'player', ...` (0 = no end) |
| A3 | Second line verbatim, ruling moves staff: refused in the same words | right | out_r15.txt:28-30 same page note; `dropped: [((1, 'o1', 'moved', 'f1'), 'the declaration does not establish ...')]` |
| A4 | "I put my quarterstaff on the doors." with staff lying: both changes land, staff at doors and doors barred | right | out_r15.txt:40 `changes kept: [(1, 'o1', 'moved', 'f1'), (2, 'f1', 'state', 'barred')]`; :42 `the doors: ({'barred': 0}, ...) | the staff: ('here', '-', 'trading_square', 'part=feature:trading_square:doors')` |
| A5 | Game closed and opened: still barred, staff still at the doors | right | out_r15.txt:45 same values after `g.reopen(...)` (r15:132) |
| A6 | A second character walks to the doors: refused "The way to the doors is barred." | right, claims a little more than run | out_r15.txt:48 `they walk to the doors: ('committed', [('note', 'The way to the doors is barred.')], 'spot=')`. It was the real `walk_to_part` but with a swapped player record, not a second scene (see above). Doc 3.11 itself says a second character is a second scene; this row did not exercise that. |
| A7 | Second character picks the staff up, having stood nowhere near it: allowed, doors stay barred, carried staff still records the doors | right | out_r15.txt:49 `('committed', '', []) | the staff: ('carried', 'second', 'trading_square', 'part=feature:trading_square:doors') | the doors: ({'barred': 0}, ...)`. "Nowhere near" = their spot is `''` (:47); the copy was made by `stood_beside`. |
| A8 | Another cause added (doors also blocked), first character "I heave the doors open.", ruling opened: both causes cleared by the one change | right, claims a little more than run | out_r15.txt:52 `{'barred': 0, 'blocked': 2045}`; :60 `the doors: ({}, (True, ''))`. The second cause was put on by `features.change(ws, ..., "blocked")` called directly (r15:150), not by an act. |
| A9 | Doors barred, cellar behind, linked, one deeper: walk to the cellar allowed; bar stops a walk to the doors and nothing else | right | out_r16.txt:1 `the cellar links to: ['feature:trading_square:doors'] depth 1`; :4 doors refused; :5 `walk to the cellar: ('committed', [], 'spot=feature:trading_square:wine_cellar')` |
| A10 | Character's own worn weapon: no act can name it; "I drop my copper longsword" answers "You aren't carrying that." | right for the worn weapon; says nothing of the pack | out_r16.txt:8 `worn: {'main_hand': 'copper longsword'}`; :10 `what an act can name here, by kind: ['part', 'road'] | rows: []`; :14 `drop my 'copper longsword' (worn): committed | page: [('note', "You aren't carrying that.")]`. The pack was empty (:9 `pack: []`, :16-17 "no pack gear thing to try"), so "a thing in a pack cannot be named" (doc 3.1 "neither") was not exercised by r16; it is carried by doc 72 7.1 from ACTS_TODAY.md, not by these outputs. |
| A11 | Fault: the line reads "The doors is barred now." | right | out_r15.txt:18 `'say': 'The doors is barred now.'`; code `features.change_description` engine/features.py:200-202 `f"{e.name[0].upper() + e.name[1:]} is {shown} now"` |
| A12 | Section 2 lead-in: "the staff was a loose thing made for the test and picked up" | right for cases a-c; case d it was left lying | r15:54 `objects.make(...)`; r15:106-107 `if case in "abc": take(staff)`; case d has no pick-up (out_r15.txt:34-36). The doc's rows 4-8 say "lying on the ground", so consistent. |

Also in 3.1: "Set down, [gear] becomes an entry in its place's ground list". r16 tried to show this (r16:58-69) but the run produced no entry (`entries on the ground now: []`), so this is `[read]` only (it is marked `[read; measured]` for the whole paragraph; the measured part covers only "an act can name neither", pack unexercised).

## B. Section 3

| # | Claim | Verdict | Evidence |
|---|---|---|---|
| B1 | 3.1 Items: set down become an entry in the ground list: the item and the minute | right | engine/inventory.py:420-422 `state.ground.append({"item": item.model_dump(), "minute": now})`; storage/campaign.py:72 `ground: list[dict] = []  # items left here: {"item": ..., "minute": when it was left}` |
| B2 | ... vanishes after three days (`leave_on_ground`, `ground_items`) | right | data/rules/inventory.yaml:5 `ground_days: 3`; engine/inventory.py:415 `limit = RULES["ground_days"] * 1440` |
| B3 | Loose things: records kind `object`, carried or lying, fade after thirty days, cap per place (`engine/objects.py`) | right | data/rules/objects.yaml:18 `per_place: 6`, :20 `fade_days: 30`; engine/objects.py:205 `>= int(O["fade_days"]) * 1440`; :307-316 `trim` |
| B4 | Quarterstaff is gear, two-handed, main hand (`data/world/items.yaml`) | right | data/world/items.yaml:20 `{id: quarterstaff, ... slot: main_hand, hands: 2, ...}` |
| B5 | "I found nothing that turns an item into a loose thing [not exhaustive]" | could not check (a negative; hedged by the doc). Searches: `grep objects.make(` outside tools gives only markers.py:196 and ruling.py:308, neither takes an item; `grep -rn "kind=\"object\"\|entities.begin(" ` not run past that. No counter-example found. |
| B6 | 3.2 position is `data["part"]` on the thing's record | right | engine/objects.py:113 `"part": part,` |
| B7 | 3.2 "written in seven places": objects.make (113), objects.drop (266, pilot only), act `moved` (act.py 1329), markers.place_marker (markers.py 202), physical_placement.py 134 and 396, contract_physical.py 365 | right (count and every line) | Counted 7 by `grep` for `["part"] =`, `"part":` and `part=`: engine/objects.py:113; engine/objects.py:266 (inside `if "physical_item" in e.data and getattr(store, "contract_pilot", False) and e.owner`); engine/act.py:1329 `e.data["part"], e.data["touched"] = to.ref, int(ws.minutes)`; engine/markers.py:202 `obj.data["part"] = ref if ...`; engine/physical_placement.py:134 `data={"made_by": "authored", "part": spot}`; :396 `item.data["part"] = support....`; scenes/contract_physical.py:365 `data["part"] = site.data[...]`. (engine/ruling.py:308 passes `part=` into `objects.make`, which is the 113 writer, so not an eighth.) Other `data["part"]` hits are reads (folio_seal.py:124, world_improv.py:214, placement_play.py:98) |
| B8 | 3.2 `objects.take`, `objects.displace`, `objects.change` do not touch it | right | engine/objects.py:240-256 `take`, :320-327 `displace` (pops "placement", `physical_placement.displaced` only calls `_set(item,"floor")` which changes `physical_item`, engine/physical_placement.py:270-278), :275-304 `change`; none writes `["part"]` |
| B9 | 3.2 "A ground entry has no position at all" | right | engine/inventory.py:422 entry is `{"item", "minute"}` only |
| B10 | 3.3 part's shut state is `data["now"]`, table of state and the minute it ends (0 for none) | right | engine/features.py:195-197 `now_of` ... `(not u or int(u) > minutes)`; :232-233 `now[becomes] = int(ws.minutes + hours * 60) if hours else 0` |
| B11 | 3.3 `features.change` is the only writer (line 235) | close | engine/features.py:235 `e.data["now"] = now` is right. But scenes/contract_physical.py:340 also assigns `data["now"] = dict(data.get("now") or {})` (a copy of itself, in the physical pilot, no content change). Correct: "the only writer that changes it". |
| B12 | 3.3 read through `now_of`, `obstruction`, `open_now`, from about twelve files | right | Files outside engine/features.py that call them (grep, `def` lines excluded): battlefield_builder.py, crossings.py, deed_marks.py, registered_opening.py, road_rescue.py, targets.py, world_improv.py, scenes/contract_physical.py, encounter_watch.py, material_declaration.py, part_actions.py, party_actions.py = 12 (13 with features.py) |
| B13 | 3.3 read directly once (`engine/world_improv.py`, line 305) | right | engine/world_improv.py:305 `entity.data.get("incarnation"), entity.since, entity.data.get("now")]` in `_scope`. (scenes/contract_physical.py:340 touches it too, a write; features.py:624 `s.get("now", [])` is a different "now") |
| B14 | 3.3 act's `access closed` is stored as `barred` (act.py 1298) | close | Line is 1299: `return change.state if change.becomes == "state" else {"open": "opened", "closed": "barred"}.get(change.state, "")` (`feature_state`) |
| B15 | 3.4 shut state on a part means nobody can walk to it; `walk_to_part` asks about the part walked to only (part_actions.py 765) | right | scenes/part_actions.py:765 `ok, why = features.open_now(e, self.minutes)` (def at :764) |
| B16 | 3.4 parts know links and depth, used to pick "further in", not to stop anyone | right | engine/features.py:314 `data = {"kind": kind, ..., "depth": depth_, "links": list(links or []), ...}`; :41 `DEEPER = re.compile(... further in ...)`; out_r16.txt:5 cellar walk allowed |
| B17 | 3.4 pick-up takes any loose thing in the place wherever the character stands (`take_object`) | right | scenes/inventory_actions.py:402 `here = objects.here(self.store, self.player_of(self.acting).location, self.minutes)` then :403 `objects.find(here, words)`; no spot test (the spot test `within_reach` is used only for the physical pilot, engine/objects.py:214-218) |
| B18 | 3.5 a lock belongs to a place and guards a hidden thing or a container (`engine/locks.py`; `PlaceState.locks`) | close | engine/locks.py:1-3 "records of locked rooms and containers"; storage/campaign.py:77 `locks: list[dict] = []  # locked rooms and containers here`. "Hidden thing" is not the source's word; "rooms and containers" is. |
| B19 | 3.5 nothing that walks reads locks | right | `.locks` readers: engine/data_check.py, magic_sense.py, outcome_prose.py, scenes/law_actions.py, scenes/world.py; none in part_actions.py or the walk path (grep) |
| B20 | 3.5 `opened` ends three causes: blocked, barred, collapsed (`data/rules/features.yaml`) | right | data/rules/features.yaml:113 `opened:    {hours: 0,  shows: "",  undoes: [blocked, barred, collapsed]}` |
| B21 | 3.6 act's list gives a part as name and description without its state, a loose thing as name and description without where it is (`targets.py` lines 86-98) | right | engine/targets.py:92 `Target(f"f{i}", "part", e.ref, f"{e.name}: {e.data.get('what', '')}"...,  state=...)`; `Targets.lines()` :55-56 prints only `t.code` and `t.line`; `state` is only for the reuse rule (:35). Object line :97 has `what; condition; carried by you` and no position |
| B22 | 3.6 narrator is told a part's state (`features.lines`) | right | engine/features.py:513-528 `features.lines`: `" Now {', '.join(shows)}."` and `Closed now: {why}`; used at scenes/world.py:4565 |
| B23 | 3.7 same line, same place, things in same state: kept ruling, no new call (`kept`, `keep`); part's state is part of the key; a thing's position is not | right | engine/act.py:407-421 `kept`, :432-445 `keep`; part state in `Target.state` via targets.py:92 (`now`); object state is `_state(e.state, e.owner, instance)` (:97) and `_scene_key` :397-400 uses `t.state`; `data["part"]` is in neither |
| B24 | 3.8 `allows` drops a change to a thing when the line fits no pattern; six changes broken, destroyed, mended, moved, hidden, found; act.py line 598 | right | engine/act.py:598 `not act_object_scope.allows(ws, T, t, ch, source, A["object_methods"])`; data/rules/act.yaml:39-63 effects: broken, destroyed, mended, moved, hidden_here, found = 6 |
| B25 | 3.8 `load_bearing` ends an act unsettled when a failure would break the thing relied on and the line fits no load pattern (lines 828-831) | right | engine/act.py:828-831 `if A["fails"].get(v.ruling.fail, {}).get("breaks") ...: bearing, projection = act_object_scope.load_bearing(...); if not bearing: return act_outcome.unsupported(...)` |
| B26 | 3.8 startup check reads the patterns (line 735) | right | engine/act.py:735 `bad.extend(act_object_scope.problems(A.get("object_methods"), ...))` |
| B27 | 3.8 "The verb list is read in three places" (and D4 "at its one call site"; section 6 deletes `engine/act_object_scope.py` and `object_methods`) | wrong (count) | Besides the three entry points (598 `allows`, 829 `load_bearing`, 735 `problems`), the module is also read at engine/act.py:599 and :833 (`act_object_scope.UNBOUND`, the second one decides whether a ruling with no kept changes is unsettled) and at scenes/contract_ruling.py:8 and :48 `checked.dropped == [(change, act_object_scope.UNBOUND)]`. Deleting the file (section 6) would also break scenes/contract_ruling.py, and tools/sim/line_patterns_648_test.py:139 lists it. Section 6 names only engine/act.py. |
| B28 | 3.8 "there is no switch for it" | right | Only gate is `source is not None` (act.py:598); no config flag found (`grep act_object_scope\|object_methods` shows no config use) |
| B29 | 3.9 physical placement pilot keeps which support a thing is on (floor, fixed, moving face, "pinched") with a count that rises at each change | right | engine/physical_placement.py:30-34 (`pinched`, `moving`), :50 `floor, pinched, fixed, moving, hand`; :272 `pos.update(revision=pos["revision"] + 1, relation=relation, ...)` |
| B30 | 3.9 registered opening pilot (c183): authored doors, cupboards, hatches, open or closed, a bar or collapse still blocks | right | engine/registered_opening.py (c183 comment in features.py:216 `Moving an operable panel never removes a bar, a collapse or another cause of obstruction`); data/rules/physical_placement.yaml:30-36 pantry door, cupboard door, records cupboard, stores hatch |
| B31 | 3.9 marker pilot lets a thing mark a spot until it or its anchor is moved (c151) | right | engine/markers.py:1 `(c151)`; engine/objects.py:320-327 `displace` ("A sign ceases to mark its spot ... displaced (c151)"); data/rules/objects.yaml:21 `marker_relations: false` (switched off) |
| B32 | 3.9 first two work only on enrolled fixtures; opening pilot decides what the player meant from copied verb words and patterns | right (second half judged by reading) | engine/physical_placement.py:116 `enroll_fixture`; config.py:5,18 env flags `DND_PHYSICAL_PLACEMENT`, `DND_REGISTERED_OPENING`; engine/registered_opening.py:13-19 `OpeningIntent` with `verb_words`, :39-51 `preserves_footing` regexes |
| B33 | 3.9 "By the plan, stage 0 takes the switched-off features out" | right | docs/design/72_engine_plan.md:416 "stage 0 of this plan takes the switched-off features out" |
| B34 | 3.10 hold record: `id, holder, incarnation, text, weight, perceptible, lasts, source` (kind, operation, actor), on the character's own road stop; freed by judged, rolled, checked attempt (`road_rescue.py`) | close | engine/road_rescue.py:17-19 `"id", "holder", "incarnation", "text", "weight", "perceptible", "lasts", "source": {"kind": "road_event", "stop": road["id"], "operation": ..., "actor": actor_id}`. Fields right; `source` also carries `stop`. It is kept at `road["aid"]["condition"]` (road_rescue.py:21), a road stop's own record (the doc's "the character's own road stop" is loose: the holder is an NPC, `npc.id`). Freed by `remove` (:112) |
| B35 | 3.11 one scene holds one character; parts and loose things are rows both read (`engine/session.py`, `scene`; chalk_door_c119_test.py 63-71) | right | engine/session.py:115 `def scene(self, catalog, player, *, out=None)`, :126-130; tools/sim/chalk_door_c119_test.py:63-71 `guest_scene = game.session.scene(game.catalog, other)` ... "a second character ... sees the same door" |

## C. Sections 4 and 5 (today's facts only) and section 6 line numbers

| # | Claim | Verdict | Evidence |
|---|---|---|---|
| C1 | D1 "By 3.1 the staff of your line is gear" | right | see B4 |
| C2 | D1 "a reference (doc 72a) already names both kinds the same way" | right | docs/design/72a_b1_one_resolver.md:139 `Ref ... store "hand" \| "pack" \| "worn" \| "key" \| "ground" \| "lying"`, one `Ref` record for items and loose things |
| C3 | D1 ground entries "show loose things only" to model and narrator | right | engine/targets.py:96-97 lists `objects.within_reach` and `objects.carried` only; no ground entries |
| C4 | D2 "By 3.4 the game cannot say what is behind a door or which side anyone is on" | right | see B15, B16, out_r16.txt:5 |
| C5 | D3 "By 3.5 no door has a lock"; "`opened` ... clears" | right | see B19, B20 |
| C6 | D6 gear on ground vanishes after three days; loose thing fades after thirty, and can be taken by the cap | right | data/rules/inventory.yaml:5; objects.yaml:18,20; engine/objects.py:307-316 (`trim` removes faded, then the oldest past `per_place` for unowned, unauthored things) |
| C7 | D6 "beside the open question on doc 72b's A50" | right | docs/design/72b_b2_to_b5_amended/CHECKS.md:275 A50 is the cap in `trim`/`drop`; :275 ends "should the cap apply at all to a thing a character set down" (the owner's to rule) |
| C8 | D7 "doc 72, section 7.1, says why they cannot be yet" | right | docs/design/72_engine_plan.md:476-478 "People off the page obeying the fact ... they do not walk through the ways between" |
| C9 | 5.3 doc 72c section 4 asks that a pair's row be written first | right | docs/design/72c_build_sheet.md:144 "The mover has five pairs ... Before a sixth is added, its row of this table is written first" |
| C10 | 5.3 `move(ws, actor_id, ref, to, n=1, reach_to="like", room=none)` is the mover's signature | right (in the docs; the code does not exist yet) | docs/design/72c_build_sheet.md:105 same signature. See D1 below |
| C11 | 5.5 `words` and the name rule are from doc 72a | right | docs/design/72a_b1_one_resolver.md:131 `words(text) -> set of str`; :175-179 `asked = words(phrase)`, `own = words(r.name)`, `more = own \| words(r.extra)` |
| C12 | 5.5 "72b A55" is about a thing credited in the step just before | right | docs/design/72b_b2_to_b5_amended/CHECKS.md:280 "It comes from the step just before this one and from no earlier one: `previous_step(ws, actor_id)`" (also 72c:98) |
| C13 | 5.5 `reach(ws, actor_id, ("hand","worn","pack","lying","ground"))` | right | docs/design/72a_b1_one_resolver.md:144-158 stores "hand","pack","worn","key","ground","lying" |
| C14 | 5.2 "one cause is one record (doc 72, section 7.1, item 2)" | right | docs/design/72_engine_plan.md:~397 item 2 "The one rule that owns the fact, and that no second record says the way is shut" |
| C15 | 5.7 lit lasts eight hours "from the table" | right | data/rules/features.yaml:109 `lit: {hours: 8, shows: "lit", undoes: [dark]}` |
| C16 | 6 `engine/act.py` "call at line 598" | right | act.py:598 `act_object_scope.allows(...)` |
| C17 | 6 "the rule at line 624" | right | engine/act.py:624 `elif ch.becomes == "moved" and (was != "here" or T.kind_of(ch.to) != "part"): why = "a thing lying here is moved to a part of this place"` |
| C18 | 6 "the call at line 829" | right | engine/act.py:829 `bearing, projection = act_object_scope.load_bearing(ws, T, v.ruling, text, A["object_methods"])` |
| C19 | 6 `ActChange` in llm/contracts.py; `scenes/inventory_actions.py` `on_pick_up`; `engine/inventory.py` `leave_on_ground`, `ground_items`; `objects.py` `take`, `drop`, `change`, `trim`; `targets.py` | right | llm/contracts.py:1960 `class ActChange`; scenes/inventory_actions.py:475 `def on_pick_up`; engine/inventory.py:413,420; engine/objects.py:240,259,275,307 |
| C20 | 6 "About twelve callers of the three reading functions" | right | see B12 (12 files outside features.py; call sites more than 12 lines: part_actions.py alone has 7) |
| C21 | 4 D8 / 6 `ActChange` gains `held_by`; grammar offers it | could not check (a proposal); only that the current model has no such field: llm/contracts.py:1967-1974 |
| C22 | 5.6 narrator told "the doors' state" in the present; `pick_up` "binds 'staff' to the ground entry and calls `move` to the pack" | could not check as today's fact: it is the proposed path. Today `on_pick_up` is inventory_actions.py:475-498 (does not use a mover; 72b says "`pick_up` is not moved by these builds", 72b_b2_to_b5_amended.md:856) |

## D. Other statements about today that I found false or doubtful while reading

1. Section 6 first row: "`engine/holding.py` | `move` gains `at` and two pairs; new `stands`, `released`, `spoken`" and 5.3 "the mover gains a position". `engine/holding.py` and `data/rules/moves.yaml` do not exist in this tree (`ls` fails for both). They are the output of builds B1 to B5 (docs 72a/72b/72c), not built. The doc's status says nothing is built, and 5.3 says "as that sheet asks", but section 6's table lists them as files to change, with `data/rules/moves.yaml` as a file whose rows are added; read as today's code it would be wrong. Say "after B1 to B5 are built".
2. Section 6 `engine/act_object_scope.py ... Deleted` and "the call at line 829 by the same check" leave out the readers named in B27 (act.py:599, :833; scenes/contract_ruling.py:8, :48; tools/sim/line_patterns_648_test.py:139).
3. Section 3.1 `[read; measured]`: the "neither" (pack) half is not shown by the recorded output (pack empty in the run); the ground-entry half of the same paragraph is read, not measured.
4. Section 2 rows 6 and 7 were played with a copied player record in the one scene, not a second scene as 3.11 and section 7 describe; the facts shown (walk refused, take allowed) do come from the real handlers.
5. Section 10 cites `73_first_unfamiliar_action/FC_DRAFT.md` for this check; that folder does not exist in the tree yet (only this report).

## Wrong
- 3.8 "read in three places" (and D4 "its one call site", section 6's list of what the deletion touches): also read at engine/act.py:599 and :833 (`UNBOUND`) and scenes/contract_ruling.py:8,48. Correct: the patterns are entered at three calls (598, 829, 735), and the module's `UNBOUND` marker is read in two more places, one in another file.

## Close
- 3.3 "features.change is the only writer": the only one that changes it; scenes/contract_physical.py:340 reassigns `data["now"]` as a copy (pilot).
- 3.3 act.py line 1298: it is 1299.
- 3.5 "guards a hidden thing or a container": source says "locked rooms and containers" (engine/locks.py:1, storage/campaign.py:77).
- 3.10 `source` has a fourth key, `stop`; the condition sits on the road's `aid` record and its holder is an NPC.
- Section 6 table treats `engine/holding.py` and `data/rules/moves.yaml` as existing files (they are not built yet).

## Counts
Rows above: right 61 (A 12, B 29, C 20), close 4 (B11, B14, B18, B34), wrong 1 (B27), could not check 3 (B5, C21, C22). Plus two notes under D that are close-level (engine/holding.py and moves.yaml listed as existing files; the FC_DRAFT path cited in section 10). A6, A8 and A10 are right but claim a little more than the script exercised.
```
