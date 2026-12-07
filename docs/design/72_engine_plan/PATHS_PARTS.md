# S6: every path that reads or writes a part's states, or decides from a part being open, shut, lit, dark, blocked, barred, flooded, collapsed, fouled or marked

**What this file is.** One of three read-only surveys made on 2026-12-03 for section 8.14 of doc 72
(`72_engine_plan.md`), by a helper reading the code of this branch at commit `0646b4f`. Nothing in it was run. Its
analysis is a reading of today's code against a design that is not built. Doc 72 judges the rows: where this
file's analysis and doc 72 differ, doc 72 stands. A reference written "doc:NNNN" is a line of doc 72 at that
commit.

Tree surveyed (read only): (the worktree)/, branch codex/trial-62. Design read: docs/design/72_engine_plan.md
section 8 (8.2 at line 1973, 8.3 at 2054, 8.4 at 2208, 8.6 at 2413, 8.9 at 2629, 8.11 at 2739 to 2763, 8.12 at 2765; 8.5, 8.7,
  8.8, 8.10, 8.13 skimmed).
Lines below are in the repo's own files unless written "doc:" (docs/design/72_engine_plan.md).

## How this was searched

Folders: engine/, scenes/, npc/, services/, storage/, core/, llm/, ui/ (all *.py). Not surveyed: tools/, tools/sim, world/ (only
  grepped for `"now"`: no hit).
Grep patterns used (ripgrep, each over the eight folders):
- `now_of|obstruction|open_now|features\.change|features\.lines|features\.here|features\.F\b|import features|from
  engine.features` (every importer and call)
-
  `\[["']now["']\]|get\(["']now["']|["']sustained["']|\.get\("shuts"|\["shuts"\]|\.get\("shows"|\["shows"\]|\.get\("undoes"|\.get\("hours"|\["hours"\]|F\[["']becomes|\bnow_of\b|\bplain_now\b`
- `"now"` (every literal; the situation_parts/events/ground hits are other records named "now", not a part's)
- `kind\s*=\s*["']feature["']|kind\s*==\s*["']feature["']|["']feature["']|feature:|startswith\(["']feature`
- `entities\.(move|transition|begin|remove|delete|retire)\(|\.state\s*=` and
  `move\([^)]*["']gone["']|transition\([^)]*["']gone["']|to\s*=\s*["']gone["']`
- `["'](lit|dark|flooded|collapsed|fouled|barred|marked|cleared|opened)["']` (to find any light or darkness rule)
-
  `features\.(here|offered|candidates|in_sight|spot_of|find|entry_of|at_entry|reader_position|resolve|grow|adopt|ensure|register|room|depth|operable|change_description|walked_to|grows_here|tide|low_tide_text|journal_clues|narrated_parts|named_part)\b`
- `walk_to_part|reach_part|go_to_part|part_by_id|part_move|go_deeper|\.spot\s*=`; `load_entity\(.*spot`
- `\[["']part["']\]\s*=|["']part["']\s*:|part=|\.get\(["']part["']\)` (loose things written or read by part)
- `crossings\.|deed_marks\.|deed_rules_enabled|REGISTERED_OPENING|registered_opening\.`;
  `physical(_placement)?\.execute|placement_pilot`
- `delete_entity|DELETE FROM entities|shutil|copytree|backup|snapshot|restore` in storage/, core/, services/, ui/
- `native_effect_fits`, `world_improv\.(land|offer_effect|answer_effect|...)`, `becomes` in llm/
Also read in full: engine/features.py, engine/crossings.py, engine/deed_marks.py, data/rules/features.yaml, config.py,
  data/rules/lifecycles.yaml (feature block, lines 14 to 22), and the code around every hit named below.

Findings of absence (all confirmed by the greps above):
- npc/ and ui/ never read or write a part's state. services/fight.py:704 and engine/combat.py:3235-3238 and
  scenes/combat_scene.py:1043 and scenes/object_inspection.py:343 only quote `features.F["refused"]["unknown"]` (a line of
  text): not paths.
- No engine rule reads a part's lit or dark state. The only "lit" hits are a dungeon's own `fld["lit"]`
  (scenes/field_actions.py:358, 551, 564), `state.field["lit"]` (engine/magic_sense.py:33) and a camp phrase
  (scenes/camp_actions.py:48). So a kept "lit" is shown only through `features.lines` and `targets_for`; nothing decides on it.
  The same holds for fouled and marked: they only appear in the part's line, because only `shuts` (blocked, barred, flooded,
  collapsed) and `shows` and `undoes` are read.
- No NPC routine reads a part (the importers of `features` are listed by the first grep; none is a routine, doing or schedule
  module).
- No game code moves a part to "gone" or deletes a part row (no hit for the gone patterns; `store.delete_entity` is called only
  at engine/objects.py:301 for a finished loose thing). The lifecycle allows it (data/rules/lifecycles.yaml:14-22 lists "gone"
  and "changed"), but "changed" is never written and "gone" is only read.
- Authored places.yaml parts may carry `now:` (checked by features.problems at engine/features.py:624-626) but
  engine/features.py:359 copies only open, clue, tags, entry, operable into a part, so a starting `now` is never read into a
  part. Nothing in data/world/places.yaml uses it either (grep).

Legend for "every player or switch": ALL = no config flag, store flag or data switch on the path (I read the call chain and
  found none). Named switches come from config.py:2-26 (env flags, all off by default), `store.contract_pilot`
  (storage/campaign.py:394, set only for an enrolled campaign), `objects.O["marker_relations"]` (data/rules/objects.yaml:21 is
  `false`).
Legend for "section 8": N = named by this path in section 8 (quote given); G = covered only by the blanket sentence
  doc:2257-2259 ("`features.obstruction` and `features.open_now` keep their meaning and their callers: they answer for the part
  itself, from plain states ... and need no store"), which says nothing about what each caller then does; X = section 8 does not
  mention it.
"A:" marks my analysis. Where I say "a kept bar" I mean a cause in data["sustained"] with state barred; "plain" means a state in
  data["now"]. "Fallback" is doc:2222-2224: `now_of(e, minute, store=none)` uses `actor.current().clock._store` when no store is
  passed.

## Table A: engine/features.py itself

| ID | file:line, function | reads or writes | ALL or switch | section 8 | analysis |
|---|---|---|---|---|---|
| P01 | engine/features.py:195-197 `now_of` | reads data["now"] (plain states not run out) | ALL | N, doc:2212-2224 (becomes plain_now; now_of gains the store) | A: today it sees only plain states. Under the design a part with causes is read through effective(); with no store passed it falls back to `actor.current().clock._store`. See the fallback crash note in the last section. |
| P02 | engine/features.py:205-241 `change` | WRITES data["now"] (lines 230-235), saves the part (236), adds ledger row "changed" (240); reads spec `undoes` (231), `hours` (232), `shows` (233, 237) | ALL (reached from act.apply; see P40) | N, doc:2266-2288 (guard before any write) | A: left as it is, it would write a plain `opened` that deletes plain barred/blocked/collapsed while the kept bar stays, and a plain `dark` that hides under a kept lit. The guard fixes both. Gaps I found: (1) `closed` has no spec (spec is none, line 210), so the guard `spec is not none` is skipped; harmless. (2) `change` is called with a part object the caller loaded earlier and writes the whole row back (line 235-236 -> storage/campaign.py:515-518 UPSERT of the whole json): a stale object loaded before a cause was added or taken off would erase the change to data["sustained"] (see E7). (3) The operable-panel branch (216-223) tests `obstruction()`, which ignores causes, so it reaches the guard; with a kept bar the guard returns "" and the caller gets no reason (see P37, P38). |
| P03 | engine/features.py:250-262 `obstruction` | reads plain states via now_of (251), `shuts` (252), `shows` (254), the tide (256-261) | ALL | G, doc:2257 ("obstruction reads plain_now") | A: sees plain states only, so a kept bar never makes a part "shut in itself". By design. Every caller that asks "may I go to / use this part" therefore says yes while a kept bar stands. Only `route` (doc:2074) refuses, and only in walk_to_part. See P22 onward for the callers that do not route. |
| P04 | engine/features.py:265-270 `open_now` | obstruction + operable position "closed" | ALL | G, doc:2257 | A: same as P03. Returns (True, "") for a part behind a kept bar. 17 callers listed below. |
| P05 | engine/features.py:513-529 `lines` | reads open_now (520), now_of (521: `shows` of states that are not `shuts`) | ALL | N, doc:2661-2666 and 2731-2733 | A: today a kept bar would be invisible (shuts states are told only by "Closed now: why", and open_now is clear). The design adds kept_line. Note line 521 would call now_of without a store; the design reads effective(ws.store...) there. Called from scenes/world.py:4565 (narrator) and engine/ruling.py:148 (the act's ruling model). Doc:2685 names only the narrator's request for the ground lists; the ruling model's PARTS list (ruling.py:148-158) is the same function and so gets the same ending, but the doc never says so (see P29). |
| P06 | engine/features.py:200-202 `change_description` | reads `shows` of a state | ALL; also scenes/contract_physical.py:342 | X | A: benign. Builds "<Name> is <shows> now". Used only for a change that is made. |
| P07 | engine/features.py:591-634 `problems` | checks `undoes` names (593-595), places.yaml starting `now` names (624-626) | ALL (startup) | N, doc:2045-2048 | A: nothing to undo. The `now` check validates a key nothing reads (see absence list). |
| P08 | engine/features.py:303-336 `register` | CREATES a part: entities.begin (318) with data keys kind, what, depth, links, origin, made, holds (316-317), then entities.move to its first state (328) | ALL (contract_pilot only adds initialize_support at 319-326) | X | A: a new part has no "sustained" key; `data.get("sustained") or []` reads cleanly. `register` returns the old row if the ref exists (310-312), so a part is never re-made over its record. Note `data["holds"]` is used here as a string ("lair", "cache", "clue", "hazard", "resource", "none"; features.py:281-298, 360-361); doc:1984 already says the cause list is not kept in "holds". Confirmed. |
| P09 | engine/features.py:339-421 `ensure`, `grow`, `adopt`, `room` | create parts a step deeper than a given part, linked to it (`links=[frm.ref]`, 410, 420) | ALL | X | A: growth ignores every state. A part grown "past" a part behind a kept bar is real, linked to the bar's part and deeper, so by doc:2069-2071 it counts as inside that part. See P22 (go_deeper), which calls `grow` on every "go deeper". |

## Table B: places that read the `becomes` flags (`shuts`, `shows`, `undoes`, `hours`) outside features.py

`hours` is read in one place only: engine/features.py:232 (in `change`).

| ID | file:line, function | reads | ALL or switch | section 8 | analysis |
|---|---|---|---|---|---|
| P10 | engine/battlefield_builder.py:116-131 `for_opening`, inner `terrain` (127) | `features.F["becomes"][s].get("shuts") for s in features.now_of(part, ws.minutes)` -> adds terrain tag "narrow" to the zone of the part the actor stands at and of each post | ALL (no config; every fight started at a part; `posts` only when a companion was ordered to a part) | N, doc:2756-2759 ("should pass the store to now_of ... Without it they do not fail: now_of falls back to the current actor's store") | A: with the fallback it does see a kept bar and tags the zone "narrow", i.e. a kept bar changes the fight's ground in a part that is not itself shut. Whether that is wanted is not said. It sees only `shuts` of the kept states; a kept lit changes nothing. |
| P11 | engine/battlefield_builder.py:142-167 `for_opening` (BFS over `links` of `features.offered` parts, 144-151; zone chain with BattleEdge, 160-166) and 129 (a loose thing with data["part"] == part.ref and tag "cover" adds cover) | links, depth-free BFS; loose things by part | ALL | X | A: CONTRADICTION. A companion posted behind a barred way gets a chain of zones from the actor's part to the post, joined by ordinary edges (`BattleEdge(a=origin, b=zid)`, 164), as if the bar did not exist; nothing makes the edge blocked (engine/battlefield.py:20, 53-56 treats only a "blocked" edge tag as a wall). The cover rule at 129 counts a cover thing at a part whatever face or side it lies on. `party_post` (P25) lets the post be set whenever the part itself is open_now. |
| P12 | engine/road_rescue.py:93-109 `native_effect_fits` (called from engine/act.py:862-865, only when `road` is set) | `spec.get("shows")` (103), `spec.get("undoes")` (106) intersected with `now_of(feature, ws.minutes)` (107): "an inverse-only change needs a live state to undo" | ALL players who are on a road stop with an act ruling (road = the road path; no config flag on the call at act.py:862); features at such a stop are rare (walked_to excludes roads, features.py:62-65) so it rarely bites | N, doc:2756-2759 (same sentence as P10) | A: with the fallback, a kept barred IS in now_of, so an act "open it" (state opened, undoes barred) is judged to fit (returns True), then features.change refuses it by the guard: the act is accepted as supported and then lands as nothing. Without the fallback (today) it would see only plain states. |
| P13 | engine/world_improv.py:244-252 `covered_change` | `features.F["becomes"].get(change.state, {}).get("shuts")` for a `state` change on a part | switch: config.IMPROVISED_EFFECT_CHOICES (act.py:578 reads the ruling's place_effect, which only exists when the choice was offered at act.py:1247 -> world_improv.py:269) | X | A: only decides whether a change duplicates a proposal's "block" result. Does not read the part. No interaction with a kept bar. |
| P14 | engine/world_improv.py:281-284 `offer_effect` ("block": `features.open_now(entity)` and `F["becomes"]["blocked"]["shows"]`) | open_now, shows | switch: config.IMPROVISED_EFFECT_CHOICES (world_improv.py:269) | X | A: with a kept bar the part is still open_now, so "block the tunnel" is offered; the later `land` (P15) then writes plain blocked beside the kept bar. Harmless but stacks two reasons. |
| P15 | engine/world_improv.py:170-183 `land` "block" branch: `features.open_now(subject)` then `features.change(ws, subject, "blocked", degree, minutes=duration)` | open_now; WRITES plain blocked through change | reached only from `answer_effect` (world_improv.py:326, scenes/world.py:3361) after P14 asked | X | A: guard does not stop `blocked` (not undone by a kept state, has a `shows`). So a plain blocked is written over a part a thing keeps barred; later taking the thing frees the bar but the blockage stays ("Still ... " in released, doc:2423-2425). Consistent with doc:2283-2285 for the guard, but the survey found no mention of this caller. |
| P16 | engine/act.py:94, 185, 602; engine/ruling.py:164, 229; engine/targets.py:139; engine/world_improv.py:134; llm/contracts.py:596-601 | the NAMES of the states (`features.F["becomes"]`) as the model's allowed words | ALL | X | A: benign. The model may still choose plain `barred` or `lit` for a part; those write plain states, so a part can hold a plain and a kept bar at once (see P40). |

## Table C: places where a part being open, shut, blocked, barred or tide-closed changes what the game does or says

| ID | file:line, function | reads or writes | ALL or switch | section 8 | analysis |
|---|---|---|---|---|---|
| P17 | scenes/part_actions.py:765-776 `walk_to_part` | open_now(e) (766); advance (774); reach_part (775) | ALL (go_to_part has no config gate for the walk itself; config.deed_rules_enabled() only wraps deed_first.arrival at 755) | N, doc:2127-2143 (route) | A: left alone, it checks only the part walked to, so a walk to the cellar passes a kept-bar door. The design edits this. Callers of walk_to_part: scenes/part_actions.py:753 (go_to_part), scenes/world.py:595 (P23). |
| P18 | scenes/part_actions.py:750-763 `go_to_part`, 736-748 `part_by_id`, 709-734 `part_move` | funnel into walk_to_part | ALL | G (doc:2128 names walk_to_part only) | A: inherits P17. After a refusal `halted` is set (769-770 today), which part_move's callers read (scenes/world.py:5222). |
| P19 | scenes/part_actions.py:778-788 `reach_part` (called by walk_to_part:775 and scenes/field_actions.py:143) | WRITES `state.spot` (782), entities.move(e, "explored") for a first visit (786: lifecycle state only, not data["now"]), ledger "moved" row, part_sign | ALL | N, doc:2116-2117 ("reach_part runs as it does today") | A: the move writes the whole part row (entities.move -> store.save_entity). Fine unless the part object was read before a cause was written to it in the same handler. |
| P20 | scenes/part_actions.py:825-850 `go_deeper` | `features.open_now(e)` picks the next open part in `ahead` (834, 839); then `features.grow(...)` (836) whenever `nxt is None or nxt.state == "explored"`; then go_to_part | ALL | X | A: CONTRADICTION/SIDE EFFECT. `grow` is called without looking at any way: a player standing at doors a thing keeps barred who says "go deeper" gets a new part made (budget `most` 9, `per_hour` 3, features.yaml:92-95) linked to the doors and deeper than them, which by doc:2069-2071 lies behind the bar; the walk to it is then refused by `route`, so each attempt can spend part budget on a part the player is told they cannot reach. Today the same happens for a plain-blocked part ahead (nxt is None -> grow), so this is an existing habit that the design does not address. Where `grow` returns None the fallback at 838-841 walks to a closed part just to show its refusal. |
| P21 | scenes/part_actions.py:694-707 `arrive_parts` | features.ensure; `state.spot = entry.ref` (705); deed_marks.arrived | ALL | X | A: the actor is placed at the entry part directly, no route. Entry parts are depth 0 or entry, so doc:2066-2068 joins them to the open place; no conflict. If an entry part itself were barred by a cause, the arrival ignores it (no such cause can exist at arrival: nothing keeps it). |
| P22 | scenes/world.py:571-598 `maybe_encounter` (594-598: `walk_to_part(part)` toward a quarry trail's destination) | calls walk_to_part, returns False if it returns "" | ALL | X | A: under the design a stopped walk still comes up to the stopping part, advances 5 minutes and runs reach_part (doc:2111-2117), then returns "" ; `maybe_encounter` returns False. The player has been moved and charged time by a quarry-trail walk they did not ask for as a walk, with the refusal note shown. The doc describes the explicit walk only. Not a crash. |
| P23 | scenes/encounter_watch.py:199-253 `watch_group` (227: `open_now(part)`; 228 and 242 go_to_part; 236 `advance(duration ...)` before 241) | open_now, then a walk | ALL (no config flag read here) | X | A: today a plain-shut part refuses at 227 before any time or roll. With a kept bar the part is open_now, so the watch's roll and `advance(duration if success ...)` (236) run first, and only then go_to_part at 242 is refused by `route` (the code then sets "refused" at 243-244, but the minutes are already spent and the "found" row is not written). A contradiction of order, not of state. |
| P24 | scenes/part_actions.py:867-940 `search_part`; 790-823 `part_sign`, `meet_hazard`; 905-930 | searching and finding hidden things; hazards: depend on data["holds"], "found", "met"; open_now only at 881 (the clue of the part stood at) | ALL | X | A: no lit/dark rule exists (see absence list). A kept bar on the part the actor stands at does not stop searching it, which is consistent with "bars the way across, not the part". A kept bar on a part does not hide the lair/cache/resource held in the part behind it either: `search_part` works only on `spot_of` (the actor's own part), reached only by walking, so `route` guards it. |
| P25 | scenes/party_actions.py:1020-1033 `party_post` (hold a part with a companion) | open_now(part) (1024) | ALL | X | A: CONTRADICTION. A companion can be ordered to hold a part that is behind a kept bar (the part itself is open_now); battlefield P11 then builds zones to it. The order is accepted and a stationed companion "holds" the inside. No `route`/`with_it` check. |
| P26 | scenes/material_declaration.py:134-137 (`c.relation == "accessible"` -> open_now(e)); 135 (`at` -> spot == ref) | open_now | ALL (no config at these lines; the module is the reader's check of declared conditions) | X | A: CONTRADICTION. "accessible" is True for a part behind a kept bar. The relation is used to confirm a reader's condition ("if the doors are reachable ..."), so it is confirmed while a walk there would be refused. |
| P27 | scenes/part_actions.py:452 (`accessible = player.spot == feature.ref and open_now(feature)`), 973-975 (`inspect_focused`), 996 (`inspect_record`) | open_now of the part the actor stands at or reads | ALL for 973 and 996 (private records need the investigation trial: config.INVESTIGATION_EVIDENCE or a record already enrolled, features.py:89-91); 452 is inside the inspection reader | X | A: all ask about the part where the actor already is; a kept bar is not a bar on the part itself, so they say yes. Consistent with doc:2111 ("a walk is stopped only by a way a thing keeps shut"). |
| P28 | engine/crossings.py:88-102 `_blocking` (96: open_now of the wall's far part), 69-85, 105-107; scenes/field_actions.py:118-149 `cross_chalk_door` (143: `self.reach_part(feature)` directly) | open_now of the far part; writes spot via reach_part | ALL players who have a chalk-door ability (field use "expected guest"/chalk, scenes/character_controls.py:62-68; no config flag in crossings.py) | X | A: BYPASS. A chalk door crosses a wall between two parts and `reach_part`s the far part without `route`, so a character can step through a wall into the inside of a barred doorway and stand on the far face, then take the thing that keeps it barred (`with_it` would then be true). Maybe intended ("through the wall"), but the doc is silent. Also `send_companion` (crossings.py:187-201) sets a companion's `station` to a part with no route. |
| P29 | scenes/world.py:4565 `place_passage_request` (`parts=features.lines(self)`); engine/ruling.py:148 `request` (`features.lines(ws)`, 164 BECOMES list) | the part lines for the narrator and for the act's ruling model | ALL | N for the narrator, doc:2637, 2661-2666, 2685; X for ruling.py:148 | A: the ruling model gets the same lines, so under the design it is told the kept bar ending (doc:2636-2637 give two endings by side); `request` has a single actor (ws.acting) so that works; not named in the doc. Today it is told nothing about a kept bar. |
| P30 | engine/targets.py:86-92 `targets_for` (89: `sorted(features.now_of(e, ws.minutes))`; 92: the state signature `_state(e.state, ",".join(now))`) | now_of; builds the part's target state string | ALL | N, doc:2667-2673 | A: the part's `state` string (used to key a kept ruling, doc:2670-2673 and act.py keys) becomes plain + kept states once now_of gets the store, so a kept bar enters the signature and the target line as plain "barred" (the same word as a plain bar; only the line's ending tells them apart). Seen from outside by the model as one fact. |
| P31 | engine/act.py:1298-1321 `feature_state`, `apply` (part branch) | `feature_state` maps an `access` change: "open" -> "opened", "closed" -> "barred" (1299); apply calls `features.change(ws, e, word, degree)` (1319) | ALL (the one ruling outside combat, scenes/world.py:7046) | N (the guard, doc:2266-2288); the mapping itself X | A: an act "shut the doors" writes a plain `barred` with `hours: 0` (never expires), indistinguishable from a kept bar. The guard lets it land (barred has `shows`). Two bars: freed by the staff leaving only the plain one is left: "Still barred" (doc:2423-2425). By design, but it shows the plain barred is a different fact from a kept one with the same word. |
| P32 | scenes/world.py:7041-7046 improvised reading at a part | spot_of, can_read | ALL | X | A: reads the part the actor stands at; no state. Listed because it chooses between a clue read and act.act. |
| P33 | engine/deed_marks.py:34-41 `_directions` (40: `open=features.open_now(target)[0]` for each link of the surface); 143-148 `route_access`; scenes/deed_first.py:208 (`route_access(destination)`), 253-254 (a followed arrow calls `ws.part_by_id` -> walk) | open_now of each linked part, used in the facts of the page | switch: config.DEED_FIRST_TRIAL or config.PREPARED_OFFER_TRIAL (config.deed_rules_enabled(), config.py:29); `route_access` only under PREPARED_OFFER_TRIAL (deed_first.py:208) | X | A: CONTRADICTION. The page tells the model/player a direction is "open" (and `route_open` in execute, deed_marks.py:162) while the follow is then walked through walk_to_part and refused by `route` under a kept bar. |
| P34 | engine/registered_opening.py:31-39 `reachable`, 115-123 `check` (119: `obstruction(entity)`), 126-145 `finish` (136: `open_now(entity)[1]`; 138: `features.change(..., "opened", opening=...)`) | obstruction, change | switch: config.REGISTERED_OPENING (act.py:838, 905; finish via act.py:1171) | X | A: with a kept bar `check` passes (obstruction ignores it), `finish` calls `change`, the guard returns "", and `finish` returns "" at 139-140 with no `refuse_for`: the act ends with no line to the player, and no time spent. The doc's "Your action could not be settled" (doc:2286-2288) is for the act path; this path has its own silent return. |
| P35 | engine/physical_placement.py:360-375 `execute` ("open"/"close": `features.change(ws, support, "opened"/"closed", opening=permit)`, 370; `refusal(...)` at 372); 179-205 `support_here`, `item_here` (spot equality, `data["part"]`) | change; spot equality | switch: config.PHYSICAL_PLACEMENT (scenes/placement_play.py:154) or store.contract_pilot (scenes/contract_physical.py:282, 260) | X for the open/close path; N for the loose-thing writes (doc:2248-2255) | A: a kept bar makes "open the door panel" return the generic refusal (`refusal(offer.action)`: "unavailable"), not the reason; pilot-only. |
| P36 | scenes/contract_physical.py:112 (`obstruction(support)` for ClosedOperable fact), 192 (`obstruction(face)` for MoveClosure), 340-342 (`_project_write`: `data["now"] = dict(data.get("now") or {})`, `features.change_description`) | obstruction; a direct projection of data["now"] | switch: store.contract_pilot | X | A: obstruction ignores kept bars, so the pilot offers "Open the doors" for a barred panel; the offer then fails at change. `_project_write` rebuilds the row it expects the writer made: it copies "now" and does not mention "sustained" (a change to "sustained" by the placing is outside its checks; the doc says the fence "does not see" the pilots, doc:2252-2254). |
| P37 | engine/features.py:216-223 operable-panel branch, again | `obstruction(e)[0]` | ALL for features; the branch is reachable only through registered_opening or physical_placement (switches above) | N in part (guard) | A: see P02(3). |
| P38 | scenes/hunt_actions.py:89-105 `quarry_flight` | `part.state != "gone"` and depth for a fleeing quarry's destination part | ALL | X | A: the destination is the first deeper linked part regardless of a kept bar; then P22. |
| P39 | engine/quarry.py:265-291 `_local_direction` (BFS over `links` of `features.here`, 278-291) | links, `state != "unseen"` only | ALL (a hunter's bearing line) | X | A: "toward the cellar" even if the way there is barred. A direction word, not a promise of a walk. Mild contradiction. |

## Table D: loose things lying at a part (they read or write a part by ref, so a kept state or the new sides meet them)

| ID | file:line, function | reads or writes | ALL or switch | section 8 | analysis |
|---|---|---|---|---|---|
| P40 | engine/objects.py:240-272 `take`, `drop`; engine/objects.py:275-304 `change`; 307-317 `trim`; 203-205 `_faded`; 208-211 `here` | take/drop/change of a loose thing; the 30-day fade and the cap; `drop` writes data["part"] only for pilot things (262-266) | ALL (except the pilot lines) | N, doc:2235-2237, 2401-2405, 2464-2481 | A: today nothing clears `data["part"]` on take (so a taken thing still points at its part, doc:2401-2402 says it mends this). `trim` can fade a thing that keeps a bar once the design's `keeps` is not yet read; by design 8.6. |
| P41 | engine/objects.py:101-124 `make` (113: `"part": part`) called from engine/ruling.py:307-309 `make_room` (`part=spot.ref`) | writes data["part"] directly, no face/placed/holds_until | ALL (a ruled "thing" need) | X | A: a loose thing made at a part carries part but no face and no placed. By doc:2227-2229 a missing key reads as "" / 0, so the thing counts as "near" with placed 0; it can never match a cause's `placed` (so it cannot keep anything) and with a bar shut it lies on the "near" side of that part: it may be seen from the open place but not from inside. Not named. |
| P42 | engine/act.py:1326-1331 (a ruling's `moved` writes `e.data["part"], e.data["touched"]` itself) and 1333-1338 (objects.change); engine/act.py:1292 (a thing gives way: objects.change "broken") | writes a loose thing's part and state | ALL | N, doc:2441-2445 (three calls of `released`) | A: matches the doc. |
| P43 | engine/markers.py:118-121 `_anchor` (reads `features.here`), 190-208 `place_marker` (202: `obj.data["part"] = ref ...`) | writes part | switch: `objects.O["marker_relations"]` (markers.enabled(), engine/markers.py:8-9; data/rules/objects.yaml:21 is false) | N, doc:2248-2255 | A: matches. |
| P44 | engine/physical_placement.py:396 (`item.data["part"] = ...`), scenes/contract_physical.py:365, scenes/contract_ruling.py:195 (`entities.transition(expected, terms["after"], ...)`) | write part / state by other roads | switch: PHYSICAL_PLACEMENT or contract_pilot | N, doc:2248-2255 | A: matches. |
| P45 | engine/folio_seal.py:120-124 `_ground` (`thing.data["part"] == me.spot`); scenes/placement_play.py:96-99 `_ordinary_subject` (same test); engine/world_improv.py:210-215 `_reachable` (`not e.data.get("part") or e.data["part"] == state.spot`) | reach of a loose thing by "same part as the actor" | folio_seal and placement_play: PHYSICAL_PLACEMENT/contract_pilot; world_improv._reachable: IMPROVISED_EFFECT_CHOICES (and `land`) | X | A: these reach tests do not use `gets_to`/`with_it`. A thing lying at the far face of a barred way that is also at the actor's own part (spot equality) is reachable here, and one lying at another part is not even when nothing is shut. Pilot paths; they have their own reach rule and the doc does not say which wins. |
| P46 | engine/battlefield_builder.py:129 (cover thing at a part) | see P11 | ALL | X | A: see P11. |

## Table E: removing, expiring, copying or re-creating a part, so a record kept on it could be lost or duplicated

| ID | where | what | ALL or switch | section 8 | analysis |
|---|---|---|---|---|---|
| P47 | engine/features.py:76-77 `here` (excludes state "gone"); engine/ruling.py:252-255 (reads a gone part) | a part "gone" is invisible to every list | ALL | N in the sense doc:2095-2096 (`with_it` treats a gone part as no part) | A: no engine code makes a part gone (see absence list), so the record on it would only be lost if some future code did. If a part were "gone", its `data["sustained"]` stays on the row but `here()` hides it, so `way_shut` and `with_it` (which read `here`) ignore its causes: a bar disappears with the part, and nothing calls `released`. |
| P48 | engine/features.py:303-336 `register` (310-312 returns `old`), 339-374 `ensure` (354 runs only if `here()` is empty), 390-410 `grow` (399-405 distinct names), 413-421 `adopt`, scenes/part_actions.py:1085-1102 `adopt_from_passage` | create parts | ALL | X | A: a new part has a new ref (`feature:<place>:<slug>`), an old ref returns the old row; so no cause is duplicated or overwritten, and no cause is moved to a new part. A re-grown part of the same name after a "gone" one would return the gone one (register, 310-312). |
| P49 | storage/campaign.py:412-420 `backup` (whole sqlite copy), storage/migrations.py:426 (backup before a migration), storage/saves.py:258, 289, 325 (shutil.move/rmtree of whole save folders), storage/statehash.py:202-208 (copytree of data) | whole-database or whole-folder copies | ALL | X | A: the whole database is copied, so a cause and its thing travel together; no code copies or restores one part. Migrations run only on old saves (owner: no past-save compatibility); storage/migrations.py has no feature-specific step (grep). |
| P50 | engine/features.py:150-166 `journal_clues` (158: `entity.model_copy(update={"name", "place"})`); scenes/world.py:3137 | an in-memory copy of a part, never saved | ALL (witness/clue parts only) | X | A: a copy shares the same `data` dict; nothing writes it back. No fault. |
| P51 | storage/campaign.py:509-518 `save_entity` (whole-row UPSERT of the json) used by features.change (235-236), reach_part's entities.move (786), part_actions.py:814-815 `meet_hazard`, 889-892, 912-913, 919-920, 930-931 (search), 1028-1029 (`inspect_record`), engine/deed_marks.py:177-179 | writes a part from an object read earlier in the same handler | ALL | X | A: a part object read before a cause was written or taken off would write the old "sustained" back. In the handlers read here the part is loaded and saved within one step and the mover/`released` run in other handlers (pick-up, drop, act), so no live collision was found; the risk is real for any handler that holds a part across a placing or a `released` (a compound turn of several steps re-reads per step: not checked). |

## Callers of `features.now_of`, and whether each would need the store

Under the design `now_of(e, minute, store=none)`; with no store it falls back to `actor.current().clock._store` (doc:2222-2224).

| Caller | file:line | doc says | needs the store passed? |
|---|---|---|---|
| obstruction | engine/features.py:251 | reads `plain_now` instead (doc:2257, 2212) | No (changes to plain_now) |
| lines | engine/features.py:521 | reads `effective(ws.store, ...)` for plain states (doc:2661-2664) | Yes, explicit store |
| targets_for | engine/targets.py:89 | `now_of(e, minute, store)` (doc:2667-2668) | Yes, named in doc |
| battlefield_builder.for_opening | engine/battlefield_builder.py:127 | "should pass the store" (doc:2756-2759) | Yes (fallback works only with a bound actor) |
| native_effect_fits | engine/road_rescue.py:107 | same | Yes |
| (new) released | holding.released, doc:2420 | passes `ws.store` | already |
| tools/action_inference.py, tools/approaches.py | out of scope | doc:2757 | not surveyed |

Direct readers of data["now"] that bypass now_of and would never see a cause (no store question; only a gap):
  engine/features.py:230-231 (inside `change`), engine/world_improv.py:305 (`_scope` snapshot: `entity.data.get("now")`, used to
  check a pending selection is not stale at world_improv.py:322; a cause added or removed between the offer and the answer is
  NOT in the snapshot, so a stale confirmation would pass), scenes/contract_physical.py:340 (`_project_write`).

Open_now / obstruction callers (they keep today's meaning, doc:2257, so none needs the store): crossings.py:96;
  deed_marks.py:40, 144; features.py:222, 267, 520; registered_opening.py:119, 136; world_improv.py:180, 282;
  scenes/contract_physical.py:112, 192; encounter_watch.py:227; material_declaration.py:137; part_actions.py:452, 766, 834, 839,
  881, 973, 996; party_actions.py:1024. Count: 22 call sites by this list (crossings 1, deed_marks 2, features 3,
  registered_opening 2, world_improv 2, contract_physical 2, encounter_watch 1, material_declaration 1, part_actions 7,
  party_actions 1). The P04 row says 17; the list here is the right one (22).

## Notes on the fallback (the one possible crash)

- `actor.current()` returns `PROCESS` outside every entry and on a thread no entry runs on (engine/actor.py:401-407). `PROCESS =
  ActorContext()` has `clock: Clock | None = None` (actor.py:381, 401). So `actor.current().clock._store` raises AttributeError
  ("NoneType has no attribute _store") when `now_of(part)` with causes is called with no store on such a thread. Today none of
  the five survey callers is called outside an entry as far as the call chains read (all are inside a turn or a scene's
  request), so this is a possible crash, not a seen one. The doc's sentence "so a caller that passes none does not fail"
  (doc:2223-2224) is true only while an actor with a clock is bound; it is not true for PROCESS. Also `Clock._store` is a
  private attribute read from outside (actor.py:273-274). I did not check that the clock of a guest scene
  (`ActorContext.for_guest(player, clock, ...)`, actor.py:391-394) is built on the same store object as `ws.store`; if it were
  another handle, the fallback and `ws.store` could read different rows.
- Because the fallback reaches causes silently, P10 and P12 change behaviour the moment a cause exists, even if nobody edits
  them (that is the doc's intent at 2756-2759, but the effect on P10, a fight's terrain, and on P12, which accepts an act that
  the guard then refuses, is not described).

## Tally and the short list of bad ones

Counted by script from the rows: 51 paths; section 8 cell N (named, 17, some only in part: P29, P31, P35, P37), G (blanket
  sentence only, 3: P03, P04, P18), X (not mentioned, 31).

Paths with a row: P01 to P51 = 51 rows. By section 8: N (named) and G (blanket only) and X (not mentioned) are written in each
  row's "section 8" cell.
Rows whose analysis says CONTRADICTION: P11 (battlefield zones across a bar), P20 (go_deeper grows parts behind a bar), P25
  (companion post behind a bar), P26 ("accessible" relation), P33 (deed page says route open), plus mild P39 (hunter direction
  word), P22/P23 (time or move before refusal, an order contradiction), P45 (reach by part equality that ignores sides, pilots).
Rows that say BYPASS or UNDO: P28 (chalk door and companion stations skip `route`), P15 and P31 (a plain bar or blockage written
  beside a kept bar, so freeing leaves "Still ..."), P12 (accepted act that the guard then refuses).
Rows that say SILENT FAIL: P34 (registered_opening.finish returns "" with no refusal line), P35 (physical_placement generic
  refusal), P36 (pilot offers a refused open).
Row that says CRASH: the fallback (notes above), only if called with no actor bound; P01 and P10 and P12 are its three live
  callers.
