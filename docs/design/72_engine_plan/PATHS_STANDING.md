# S6: where a character or a person stands inside a place, or between places (survey of the game's own code)

**What this file is.** One of three read-only surveys made on 2026-12-03 for section 8.14 of doc 72
(`72_engine_plan.md`), by a helper reading the code of this branch at commit `0646b4f`. Nothing in it was run. Its
analysis is a reading of today's code against a design that is not built. Doc 72 judges the rows: where this
file's analysis and doc 72 differ, doc 72 stands. A reference written "doc:NNNN" is a line of doc 72 at that
commit.

Tree read: (the worktree)/, branch codex/trial-62, HEAD 0646b4f. Read only; nothing run.
Design read first: docs/design/72_engine_plan.md section 8 (8.3 at line 2054, 8.4 at 2208, 8.9 at 2629, and 8.5, 8.6, 8.7, 8.11,
  8.12, plus the "Not rehearsed" paragraph at 2876).
All of section 8 is unbuilt in this tree: `route`, `with_it`, `gets_to`, `way_shut`, `causes` do not exist in
  engine/features.py. So every "ANALYSIS" below is a prediction from reading today's code against the design's pseudocode, not a
  run.

How to read a row. "S8" says whether section 8 names the path (quote or "no"). "SWITCH" says whether it runs for every player.
  "ANALYSIS" is mine, with the premise from the brief: the doors are kept barred by a thing, so the way between the doors and
  the cellar behind them is shut, the cellar being "inside" the doors (design: a part's inside is the parts linked deeper by
  `depth`, and those beyond them).

## 0. Facts of today's code that the rows lean on (each read in source)

F1. `PlayerState.spot` is a plain string (storage/campaign.py:102). In the game's own folders the only two writes of it are
  `arrive_parts` (scenes/part_actions.py:705) and `reach_part` (scenes/part_actions.py:782). I grepped `spot\s*=` and `.spot =`
  and `update=...spot` over engine, scenes, npc, services, storage, core, llm, ui and found no other.
F2. `reach_part` is called from two places only: `walk_to_part` (part_actions.py:775) and `cross_chalk_door`
  (scenes/field_actions.py:143). `walk_to_part` is called from `go_to_part` (part_actions.py:753) and from `maybe_encounter`
  (scenes/world.py:595). `go_to_part` is called from part_move (733), part_by_id (747), go_deeper (841, 850) and encounter_watch
  (scenes/encounter_watch.py:228, 242).
F3. The player's `location` has two writes: `enter` (scenes/world.py:924) and `stand_on_map` (world.py:1120, location only).
  `enter` is the only caller of `arrive_parts` besides `restore` (world.py:977).
F4. `arrive_parts(place_id, same_place)` (part_actions.py:694-707): if the character is arriving at the same place and `spot_of`
  finds a live part, nothing changes (699-700, the spot is KEPT). Otherwise the spot becomes the place's entry part (`entry_of`:
  a part with data["entry"], else a depth-0 part) or "" when the place has no parts (705). So today the code never writes "" to
  a character standing in a place that has parts: arrival always lands on the entry part. "The open place" (no spot) in a place
  with parts is produced by no writer; it arises only where the place has no parts (towns, buildings, roads: `features.ensure`
  makes parts only when `grows_here`, features.py:354; `walked_to` excludes roads and dungeons, features.py:62).
F5. Entry parts are depth 0 by construction (features.py:361-363, `depth_=0 if spec.get("entry")`; grown first part,
  features.py:371-373), and the design's `inside(D)` needs depth strictly greater than D's (8.3 `beyond`). So an entry part can
  never be inside a shut way, and arrival can never land behind a bar. (Authored `entry` flags could in principle be put on a
  deeper part in places.yaml; `entry_of` does not check depth. Not checked in data.)
F6. `features.spot_of(ws)` (features.py:492-495) returns the part only when the spot starts with `feature:{location}:` and the
  part is not "gone"; so a spot of another place, or a gone part, reads as "no spot" there. Raw `.spot` comparisons elsewhere do
  not have that guard.
F7. `ws.player` is the acting character's record (scenes/world.py:203-206), `player_of` refuses any other id (230-235). So
  `spot_of(ws)` reads the acting character. (I first suspected a multiplayer mismatch here and dropped the claim.)
F8. NPCs have no spot: grep of `spot`, `feature:`, `features.` over npc/, core/, character/ finds nothing; NPC position is
  `npc.location` (place id) only. Companions and hires have no spot either, only an optional `station` = (place, spot)
  (core/models.py:228; engine/party.py:471-482) written in one place (engine/crossings.py:192, 199).
F9. No code outside the player's own turn picks up, moves, breaks or uses a loose thing: callers of
  `objects.take|drop|change|displace|make` are engine/act.py, engine/deed_marks.py, engine/markers.py,
  engine/physical_placement.py, engine/ruling.py, scenes/contract_ruling.py, scenes/inventory_actions.py,
  scenes/lodging_agreement.py (grep). None is an NPC or companion routine. Callers of `features.change|adopt|grow|register` are
  act.py, world_improv.py, registered_opening.py, physical_placement.py, ruling.py, part_actions.py: all of the player's turn.
  No NPC or companion opens, bars or unbars a part.
F10. A fight does not move the character between parts: grep of services/fight.py, engine/combat.py, engine/battlefield.py,
  scenes/combat_scene.py for `spot` / `.location =` shows no write. Fighters stand in "zones" (engine/battlefield.py), not
  parts.
F11. Part state "gone" exists in the lifecycle (data/rules/lifecycles.yaml:14-22) but I found no code that moves a part there
  (grep `entities.move(... "gone")` finds only arc_actions.py:777 for a captive). So "a spot pointing at a part that is gone"
  cannot be produced by today's code except by a hand-edited save.

## 1. Writes of `spot`, and every way a walk inside a place happens

P1. scenes/part_actions.py:694-707, `arrive_parts`. WRITES `state.spot` (705) = the entry part ref or "". Also calls
  `deed_marks.arrived` (704) and `party.rejoin_at_station` (707). SWITCH: every player (called from `enter` 944 and `restore`
  977, both unconditional). S8: no. ANALYSIS: sets the spot without `walk_to_part` and without `route`. Safe for the
  barred-doors case in the sense of F5 (entry is depth 0, never inside). BUT with `same_place` it keeps whatever spot the
  character had (699-700): after a reload or an `enter` of the same place, a character stays in the cellar. That is right for a
  reload. It also means the entry-reset never "walks" anyone out. Also: after arrival the character is at the entry part, not
  "in the open place", so the design's "open place" column does not arise from this writer in a place with parts (F4).

P2. scenes/part_actions.py:778-788, `reach_part`. WRITES `state.spot = e.ref` (782); adds row "moved"; `part_sign` (hazard check
  on first arrival, 801-802). SWITCH: every player. S8: yes, partly: "Coming up to a part is an arrival like any other:
  `reach_part` runs as it does today, with its `moved` row" (8.3). ANALYSIS: sets the spot with no route check at all; all the
  protection is in its two callers. `walk_to_part` (P3) gets the design's guard; `cross_chalk_door` (P11) does not. Design
  leaves reach_part itself alone, so P11 is the unguarded caller.

P3. scenes/part_actions.py:765-776, `walk_to_part`. READS `features.open_now(e)` (766; plain states, the part walked to only),
  `spot_of` (773). WRITES time (774), via reach_part the spot. SWITCH: every player. S8: yes, this is the one function changed
  (8.3 pseudocode; 8.11 table). ANALYSIS: today stops only a walk TO a part that is itself shut
  (barred/blocked/flooded/collapsed/closed/low tide). The design adds `route`. Note the first test in the design's rewrite is
  `open_now(e)`, so a walk to a part that is shut in itself never reaches `route` (design says so: "When the part walked to is
  shut in itself, `route` is not asked").

P4. scenes/part_actions.py:750-763, `go_to_part`. Calls `walk_to_part`, then `deed_first.arrival` only when
  `config.deed_rules_enabled()` (752, 755). SWITCH: the walk runs for all; the deed branch only behind DND_DEED_FIRST_TRIAL or
  DND_PREPARED_OFFER_TRIAL (config.py:25-30). S8: no (only `walk_to_part` is named). ANALYSIS: no crossing risk of its own; it
  is the door all walks go through. It narrates "The player walks a short way ... to {part}" only if `walk_to_part` returned
  text (753-763); a refused walk returns "" so nothing is narrated.

P5. scenes/part_actions.py:709-734, `part_move`. Reads `features.find`, `grows_here`, `named_part`; may call `go_deeper` (726)
  or `features.adopt(...,"player")` (730) then `go_to_part` (733). Callers: scenes/world.py:5221, 5240, 5255 (`on_move`),
  part_actions.py:865 (`explore_parts`). SWITCH: every player. S8: no. ANALYSIS: `features.find` matches a part by words over
  ALL parts of the place (features.py:473-489), with no side test, so "I go to the cellar" finds the cellar from outside; the
  stop then comes from `walk_to_part`. Fine. Side effect: `adopt` at 730 makes a new part (see P16).

P6. scenes/part_actions.py:736-748, `part_by_id`. Resolves a `feature:` id through `features.resolve` -> `offered`
  (features.py:573-588), then `go_to_part`. SWITCH: every player. S8: no. ANALYSIS: `offered` returns every known part in the
  place; no side test. A part the character has never been told of but which is state "known" is offered. See P46.

P7. scenes/part_actions.py:825-850, `go_deeper` (callers part_actions.py:726 via part_move, and 863 via explore_parts). READS
  `spot_of` or `entry_of` (830), the part's links and depth (832: `e.ref in at.data["links"] and depth(e) > depth(at)`),
  `open_now` of each (834, 839). WRITES (via `features.grow`, features.py:390-410 -> `register` 303-336) a NEW part linked to
  `at` and a step deeper, state "known", plus the reverse link on `at` (features.py:329-333, "a link goes both ways"), then
  `go_to_part(nxt)`. SWITCH: every player. S8: only as a gap, "Not rehearsed: 'go deeper' from a part whose way is shut" (8.13,
  line 2876).
 ANALYSIS: (a) It picks the next part by links and depth with `open_now` of the target alone; it never asks `route`. Standing at
   the barred doors, "go deeper" selects the cellar and hands it to `go_to_part`, where `walk_to_part` stops the walk: correct.
   (b) When the cellar is already "explored" or absent, line 835-837 calls `grow(self, loc, at, ...)`: a new part is MADE,
   linked to the doors and one step deeper, i.e. INSIDE the barred way, state "known" (features.py:410 default state="known"),
   and the ledger says "{name} is real now" (features.py:335). So an outside character who is refused still has caused a new
   part to exist behind the bar, and because state is "known" it is listed in `features.lines`, `targets_for`, `offered` for
   everyone, without having been seen. Budget (`room`, features.py:381-387) is spent each time. (c) With no spot, `at` falls
   back to the entry part (830) so a character in the open place is treated as standing at the entry for this choice, while
   `route` would start from the open place. (d) Line 838-846: if nothing is ahead and no closed part, it ends with "There is no
   way further in", never asking whether the way is shut by a thing. Also ANALYSIS (e): `ahead` ignores any `causes`, so the
   "closed" branch (839-841) picks the first part that is shut IN ITSELF and calls `go_to_part(closed)`, which is refused by
   `open_now`; no side question arises there.

P8. scenes/part_actions.py:852-865, `explore_parts`. Calls part_by_id (856), go_deeper (863), part_move (865). SWITCH: every
  player. S8: no. ANALYSIS: same as P5, P6, P7; nothing new.

P9. scenes/world.py:571-605, `maybe_encounter` (the follow-the-trail branch, 591-598). READS `trail["destination"]` (a part ref
  kept at hunt_actions.py:23-24), `part.place == me.location`, `part.state != "gone"`; then `self.walk_to_part(part)` (595);
  returns False if it did not arrive (596-597). SWITCH: every player. S8: no. ANALYSIS: goes through `walk_to_part`, so the
  design's guard applies. A refused walk returns False and the encounter chance is not used (correct). But the trail's
  destination was chosen at P41 without side knowledge.

P10. scenes/encounter_watch.py:216-245, the "close_in" approach. Resolves a part (217-226), `go_to_part` when the part is shut
  in itself (228) or after a successful watch roll (241-242); then writes the row "found" with `spot=me.spot` (253) and tells
  "The observer is at {spot.name}" (248, 260). SWITCH: the walk is not gated by a switch; the surrounding observation mode reads
  `observation_answers.mode()` for some branches (206, 301 in camp_actions). I did not trace what turns on the approach intent.
  S8: no. ANALYSIS: goes through `go_to_part`, so guarded by P3. Order matters: the watch roll is rolled and time spent (236)
  BEFORE the walk (241-243); if the walk is then stopped, `self.halted` returns "refused" (243-244) after the roll's minutes
  were spent. Not a crossing; a cost-without-move question the design does not say.

P11. scenes/field_actions.py:118-149, `cross_chalk_door` (also reached from `on_move` at world.py:5208-5210 for "chalk door").
  READS `crossings.traversable` (120), `wall.beyond` (place, spot) (129). WRITES: if the wall leads to another place,
  `self.enter(place_id)` (141); else if the wall's far side is a part of this place, `self.reach_part(feature)` (143), setting
  `spot` directly; for a companion, `crossings.send_companion` (133). SWITCH: not behind a config switch; needs the "chalk door"
  ability (data/rules/field.yaml:26; ability_slots.yaml:47) and a drawn door. Authored walls today: one pair,
  data/world/places.yaml:2162 (`dry_chamber` <-> `first_chamber`); more can come from `data["walls"]` on a part
  (crossings.py:54-56) and from `exterior_wall` places (crossings.py:79-84). S8: no. ANALYSIS: THIS CAN PUT A CHARACTER ON THE
  OTHER SIDE OF A BARRED WAY WITHOUT THE WALK BEING STOPPED. `reach_part` is called directly (143); `route` is not consulted.
  `crossings._blocking` (crossings.py:88-102) asks only `open_now(target)` of the far part (96), never whether a thing keeps a
  way shut. If the far side of a chalk wall is a part inside the barred doors, the character arrives there. (A chalk door is a
  deliberate door through a wall; whether it may bypass a bar is a ruling, but the design does not say.) For the cross-place
  branch (141), `enter` sets spot to the new place's entry and IGNORES `wall.beyond`'s spot (arrive_parts 701-705), so the
  `spot` in `Wall.beyond` is not honoured there.

P12. engine/crossings.py:166-175 `traversable`, 25-40 `traveler_position`, 187-201 `send_companion`. `traveler_position` reads
  `state.spot` for the character and for any companion with no station (27, 36, 39); `traversable` requires `(state.location,
  state.spot) in (w.here, w.beyond)` (171). `send_companion` WRITES a companion's `station = (place, spot)` (192, 199) with no
  route check. SWITCH: same as P11. S8: no. ANALYSIS: a companion can be sent through a chalk door to stand at a part beyond a
  bar (it then does not fight with the player: services/fight.py:315, 329, 336 skip anyone not `stationed_here`; and is not
  shown by quarry `_visible`, quarry.py:106, 114). The bar is not asked.

P13. scenes/world.py:5206-5293, `on_move`. Order: "chalk door" branch (5208); `part_move(..., before_others=True)` (5221);
  `part_move` again (5240) and with `adopt=True` (5255); `part_of_here` -> `within_place` (5257); `local_person` -> `walk_over`
  (5233); `town_person` -> `go_to_person` (5237); then travel (5293). SWITCH: every player. S8: no. ANALYSIS: nothing here
  decides a side. See P5 to P8, P14, P15.

P14. scenes/world.py:5107-5111 `walk_over`; 5149-5163 `go_to_person`. `walk_over` is "You walk over to {npc}": no spot change,
  no time, no part test. `go_to_person` travels to the NPC's place if it differs (`routines.where_now`, 5153) then walk_over.
  SWITCH: every player. S8: no. ANALYSIS: a character can talk to anyone "present" in the place from any part, with no side
  question. Residents are a list of the place (`ws.present`, `engine/presence.py:53-100`) and are not placed at parts. If the
  doors are barred and an NPC is "behind" them in the story, the engine has no such position: a resident is in the whole place
  or not at all.

P15. scenes/explore_actions.py:30-36 `within_place`. "A few steps to that spot": advances `X["within_minutes"]` and narrates; no
  spot write, no part check. Reached from `on_move` 5258 when the destination words match the place's description or last
  passage (`part_of_here`, explore_actions.py:22-28) and no part was found. SWITCH: every player. S8: no. ANALYSIS: lets the
  narrator be told "walks a short way ... to {dest}" for something named in prose, with `spot` unchanged. The engine position
  stays where it was while the prose says the character went. Not a crossing in the engine; a prose-versus-position gap that the
  design does not address.

P16. scenes/part_actions.py:1085-1100 `adopt_from_passage` (calls `features.adopt(..., "narrated")` at 1099),
  engine/ruling.py:286-298 (a ruling's needed "feature"/"way" -> `features.adopt(ws, here, name, kind, "ruled")`),
  part_actions.py:730 (`part_move` adopt), engine/features.py:413-421 `adopt`. `adopt` makes a part linked to the character's
  CURRENT spot (`frm = frm or spot_of(ws)`, 418) with depth `depth(frm)` or `+1` (420-421), state "known", reverse link added
  (register 329-333). SWITCH: every player. S8: no. ANALYSIS: a part named by the narrator or a ruling is wired into the link
  graph relative to where the speaker stands. Standing at the barred doors, a new part "deeper" than the doors is linked to the
  doors and so is INSIDE them by the design's rule (beyond = linked and deeper); standing in the cellar, a new part is inside
  the cellar. So `adopt`/`grow` change which parts are inside a shut way after the fact, and nothing re-asks whether a thing's
  face on the doors still holds. Also `adopt` with no spot makes a depth-1 part with no links (421), which the design's `_graph`
  joins to the open place ("e has no edge at all").

## 2. Writes of `location`, and what `spot` does then

P17. scenes/world.py:898-949 `enter(place_id)`; location written at 924; spot by `arrive_parts` at 944. Callers (grep
  `.enter(`): scenes/explore_actions.py:92; scenes/field_actions.py:141 (chalk door, other place) and 1244 (word of recall);
  scenes/orenna_actions.py:105, 134; scenes/road_actions.py:76 (`enter_from_road`, called at 264, 282, 487); scenes/world.py:337
  (death), 1311 (first open); engine/invitations.py:144 (knock). SWITCH: every player. S8: no. ANALYSIS: every one of these
  takes a character from wherever their spot is, with no question whether they could walk to an exit. `enter` does not read
  `spot` at all before 924. After arrival at a different place the spot is the new entry (F4/F5), so no stale spot of another
  place survives for the scene's own character, and no arrival lands behind a bar. LEAVING is the unguarded half: a character
  standing in the cellar behind barred doors can travel, recall or be knocked in without crossing the doors.

P18. scenes/road_actions.py:72-76 `enter_from_road`, and the travel it serves (`travel_route`, world.py:5335-5426;
  `run_journey`; `leave_road` road_actions.py:54-68). READS `shared_road.active(self)` (73). Never reads `spot`. SWITCH: the
  walk and the arrival are for every player; the cart move (`shared_support.move_carrier`) only with DND_SHARED_CONSEQUENCES
  (config.py:7; `shared_road.active`). I did not read `run_journey` in full. S8: no. ANALYSIS: as P17. Departure from a part
  behind a bar is never tested. Travel start does record `spot` into `ferry_order.depart` (world.py:1788-1791) but only when
  `config.DECLARATION_READING in {"graph","direct"}`.

P19. scenes/field_actions.py:1235-1247 `field_word_of_recall`: `self.enter(dest)` from anywhere (1244). SWITCH: ability-gated,
  every player with it. S8: no. ANALYSIS: leaves a shut-in part for another place with no route test; arrives at the
  destination's entry.

P20. scenes/world.py:315-342 `threshold`, 344-351 `waking_place`, `dies` 306-313: `ws.enter(self.waking_place(actor_id))` (337)
  after a death. `waking_place` returns the last rest place (a place id, `character.last_rest`) or the town behind or the start.
  SWITCH: every player. S8: no. ANALYSIS: if the waking place equals the place where the character died, `enter` is a same-place
  arrival and `arrive_parts` KEEPS the old spot (699-700, F4): a character who died inside the cellar wakes standing in the
  cellar, behind whatever bar was there, with no walk. If the waking place differs, spot becomes the entry.

P21. scenes/world.py:1110-1126 `stand_on_map`, called from `open_world` (1157, 1163). For each saved character standing off the
  map it writes `rec.location, rec.delve = at, None` (1120) and saves. It does NOT touch `rec.spot`. SWITCH: every player on
  opening a save with a character at a place no longer on the map. S8: no. ANALYSIS: the only writer that changes `location`
  without `arrive_parts`. For the scene's own character the next `restore`/`enter` (1309/1311) runs `arrive_parts`, and
  `spot_of` returns None because the spot has the wrong place prefix (F6), so the spot is reset to the entry. For ANOTHER
  character the save holds (multiplayer, `store.save_player(rec, cid)` 1124) the record is saved with a spot of the lost place
  and a new location until that character's own scene opens. A `spot` that "points at a part of another place" is produced here
  (and only here). Readers that use raw `me.spot` without the F6 guard (P29-P38 list) would see a foreign ref for that character
  in the meantime; `quarry._visible` compares raw `(location, spot)` of other characters (quarry.py:102).

P22. scenes/world.py:965-978 `restore(place_id)`; `_open_character` 1303-1311 (calls `restore` when the place is in `visited`,
  else `enter`). `restore` calls `arrive_parts(place_id, True)` (977). SWITCH: every player on loading a save. S8: "After a save
  and a load" is said only of the cause (8.1 point 2). ANALYSIS: a loaded character keeps their saved spot if it is a live part
  of the saved place (F4), so a character saved in the cellar is reloaded in the cellar with the bar still in place: consistent.
  If the part is gone the entry is used. No check that the saved spot is still on the same side of a bar as when saved (the bar
  can have been lifted or put since).

P23. Fight end, flee, knocked out: scenes/combat_scene.py:1496-1548 `finish`. Writes no position. `mercy.remember` (1505)
  records each downed quarry at `(state.location, position_detail(state))` where `position_detail` includes the character's spot
  (engine/quarry.py:33-38; mercy.py:23); defeat goes `defeat` -> `ws.threshold` (combat_scene.py:1922-1923) -> P20. Fleeing sets
  `ws.recently_fled = True` (1536, 1540) and leaves the character where they stood. SWITCH: every player. S8: "a fight at barred
  doors" is listed only as "Not rehearsed" (8.13, line 2876). ANALYSIS: after a fight or a flight the character's `spot` is
  exactly what it was before; fleeing is not a move between parts or places. So "you got away" does not take the character out
  of the cellar or across the doors; and a defeat is P20.

P24. Rest, sleep, lodging. scenes/world.py:6954-6956 `rest`, 6729 `on_wait` (with `room_at`), shop_actions.py:319-348 (a room
  sold sets `room`, `room_until` on the player record: storage/campaign.py:91-92). I found no write of `spot` or `location` in
  rest, wait or lodging (grep). SWITCH: every player. S8: no. ANALYSIS: sleeping happens where the character stands, any part,
  any side.

P25. scenes/arc_actions.py:443-467 `make_prisoner` (a captive taken): writes `state.prisoners[npc.id]` and, when `held`,
  `record["held_at"] = [state.location, quarry.position_detail(state)]` (458), which stores the CAPTOR'S SPOT as the captive's
  place. Lines 796-840 `bring_prisoners` move a bound prisoner's `npc.location` to the new place only (828). SWITCH: every
  player. S8: no. ANALYSIS: this is the one place where a person is "put at a part": a held captive is where the player stood.
  They show (`engine/presence.py:91-97`) only to a character whose `[place, position_detail]` equals `held_at`, i.e. standing at
  the same part. Not a bar crossing; it is an equality on spot, not a side test.

## 3. Companions, party members, NPCs

P26. engine/party.py:471-482 `stationed_here`, `rejoin_at_station`; call sites: part_actions.py:707 (arrival) and 783
  (reach_part), presence.py:35, 50, banter_actions.py:215, 527, camp_actions.py:203, party_actions.py:479, 486,
  services/fight.py:315, 329, 336, quarry.py:106, 114. A companion or hire with a `station` is "here" only when the character's
  `(location, spot)` equals it exactly; any other companion has no spot and is wherever the character is. SWITCH: every player;
  the station is written only by the chalk door (P12). S8: no. ANALYSIS: companions follow the character through every part with
  no route and no side. A companion cannot be left behind a bar by anything but the chalk door. Standing at the doors, the
  companion is "with" the character even if the character is on the near side and the companion "is" nowhere.

P27. scenes/party_actions.py:999-1034 `party_post` ("I post X at the cellar"; caller party_actions.py:101). READS
  `features.offered` (1020), `open_now` (1024), `me.spot` (1020, 1025). WRITES `me.field["posts"][ally_id] = part.ref`
  (1029-1031). `party_falls_in` (1111-1115) drops posts that are not of the new place. SWITCH: every player with a
  companion/hire able to fight (`postable_members`, 991-997). S8: no. ANALYSIS: lets the character put an ally at ANY offered
  part, including one inside the barred doors, from the near side: nothing asks route or side (only that the part is open in
  itself, or the character is standing at it). The ally is then a companion "standing" behind the bar from the engine's point of
  view (consumed by P28).

P28. engine/battlefield_builder.py:109-167 `for_opening`; caller scenes/combat_scene.py:336-338, 354 (posts are popped after the
  fight is built). READS the character's part (`spot_of`, 118), `me.field["posts"]` (119), the part's states with
  `features.now_of(part, ws.minutes)` (127: any state with `shuts` adds the zone tag "narrow"), loose things whose `data["part"]
  == part.ref` and tag "cover" (129), `features.offered` (142), then a breadth-first search over `data["links"]` from the
  character's part to each post (144-151, 155-166) building one fight zone per part. SWITCH: every player; `posts` exist only
  after P27. S8: only its `now_of` call as a "caller the runs did not reach" that "should pass the store to `now_of`" (8.11,
  line 2756); the fight itself: "a fight at barred doors" not rehearsed (line 2876). ANALYSIS: (a) the fight's route to a post
  is the links graph, ignoring any shut way, so an ally posted behind barred doors gets a chain of zones doors -> cellar and
  fights from the far side. (b) `now_of` without a store falls back to the current actor's store (design 8.4); with causes it
  will read the barred state and the character's own zone gets "narrow" whichever side they stand on: the zone tag follows the
  part's state, not the side. (c) cover: a thing with tag "cover" at the character's part is read by `data["part"]` alone (129);
  `with_it` is not asked. (d) After the fight nothing is written back to `spot`.

P29. services/fight.py:311-344 `companion_line`, `allies`: companions and hires take the field only if `stationed_here`. SWITCH:
  every player. S8: no. ANALYSIS: as P26; the fight sees the same exact-equality rule.

P30. engine/quarry.py:75-119 `_visible` (people, hires, companions, other characters in view); 33-38 `position_detail`; 102
  `_room(state) != _room(other)` (other characters count only at the same place AND same spot). 207-242 `npc_position`; 245-262
  `_party_target`. SWITCH: the "quarry/tracking" perks (`quarry.KEY`, `quarry.MERCY`; world_perks.owns, quarry.py:129-131),
  every player with those. S8: no. ANALYSIS: other characters are "in view" only at the same spot: equality, not side.
  Characters on the same part see each other whichever face; characters on different parts never do, even on the same side.
  Residents (`present`) are listed with no spot test (97).

P31. engine/quarry.py:265-292 `_local_direction` (via `bearing`, 295-340; shown in the status header scenes/world.py:3232-3237).
  Breadth-first search over `data["links"]` from `state.spot` to the target's spot, returning "toward {first part's name}"
  (284). SWITCH: tracking perk, every player with it. S8: no. ANALYSIS: ignores shut ways; names the first step of the route
  even through barred doors. It decides what the player is told about where a tracked creature or person stands, without asking
  the side. (Returns "here" when the character has no spot, 292.)

P32. engine/presence.py:53-100 `townsfolk`: residents and visitors appear by hours and routines, with no spot; held prisoners by
  equality of `[place, position_detail]` (91-97); `sleeping_people` (103-106) removes spared quarry. engine/mercy.py:42-46
  `here` (sleepers shown only at the same `position_detail`), 71-91 `custody_choices` (only at the same position). SWITCH: every
  player. S8: no. ANALYSIS: everyone "present" can be talked to, shown and addressed from any part, with no side test. A sleeper
  or captive is where the character stood when they fell: equality on spot (so reachable only from that part), not on side.

P33. NPC routines and movement: engine/routines.py:75-82 `where_now` returns a PLACE id only (`cast` or routine place or
  `npc.location`); engine/pulse.py:921, 939, scenes/arc_actions.py:828, party_actions.py:177, engine/mentor.py:564 write
  `npc.location`. SWITCH: every player. S8: no. ANALYSIS: NPCs never walk to a part, never hold a spot, never act from one (F8,
  F9). A bar on a part cannot stop an NPC because NPCs are not placed in the part graph. (The mentor, Maren, has no part code:
  grep of mentor_actions.py, mentor.py for `features`/`spot` is empty.)

P34. Companions and NPCs acting on things or parts: none found (F9). Companion "moves" in engine/reply.py:134 are dialogue
  moves, not movement.

## 4. Fights (where fighters stand)

P35. Fighters stand in zones (engine/battlefield.py; builder in battlefield_builder.py: `build`, `build_big`, `duel_ground`,
  `for_opening`), not parts. The only links from the part graph to a fight are P27/P28 (posts, the character's part name and
  narrow/cover tags) and `FightSpec.posts` (services/fight.py:82, 378 `battlefield.place_fighters(fight, spec.posts)` at
  engine/battlefield.py:107-129). `in-fight` movement abilities and "Familiar's Eyes" (engine/combat_perks.py:1000-1010,
  engine/movement.py, data/rules/movement.yaml) move or aim between zones. SWITCH: every player. S8: "a fight at barred doors"
  only as not rehearsed. ANALYSIS: a fight reads the character's part's STATES (through `now_of`) and where loose things lie
  (`data["part"]`), not the side, and never writes `spot`. Whether the fight at barred doors gives "narrow" to the wrong zone,
  or counts cover that lies on the far face, is exactly what is unasked.

P36. engine/hunt (scenes/hunt_actions.py:89-105 `quarry_flight`, 107-118 `escape_trail`): when quarry flees, READS `spot_of` or
  `entry_of` (99), picks the first linked part that is deeper than where the character stands and not gone (100-102), and keeps
  it as the trail's `destination` (116 -> hunt_actions.py:23-24). The sign says "Their tracks can be followed toward
  {part.name}" (103-104). SWITCH: every player (only for `features.grows_here(self.place)`, 91). S8: no. ANALYSIS: picks the
  destination part by links and depth, ignoring any shut way, and names it to the player; the follow-up walk goes through P9 and
  is stopped. So a fleeing creature "goes" through barred doors in the record and the player is told where, but cannot follow.

P37. engine/quarry_evidence.py:51, 74, 172, 189, 205, 263, 333, 362: tracks, signs, animals are recorded and matched by `(place,
  position_detail)` (spot included). `observed_tracks` is called from `part_sign` (part_actions.py:795). SWITCH: tracking data
  exists only when the quarry store is present (`load_quarry_evidence()` returns None otherwise, 49-50). S8: no. ANALYSIS:
  tracks are readable only from the same part where found (equality). Not a side test.

## 5. Reads of the character's spot (what is decided from it)

P38. engine/features.py:492-495 `spot_of`; 498-500 `entry_of`; 503-508 `at_entry`. Base readers (F6). S8: `with_it` reads
  `me.spot or ""` through `gets_to` (8.3); `spot_of` itself: no. ANALYSIS: `spot_of` is robust to a foreign or gone spot
  (returns None); the design's `s = spot if it is a part of this place, else HUB` matches it.

P39. engine/features.py:513-529 `lines` (the narrator's "THE PARTS OF THIS PLACE", scenes/world.py:4565) and the reader's
  `features.candidates`/`offered` (scenes/world.py:4814-4816), `reader_position` (554-570; "CURRENT SPOT" in
  scenes/world_prompts.py:37). Lists every part with state not "unseen" and `in_sight` (which is True for any part without
  "physical_support", features.py:532-536) with `open_now`'s reason; marks "(where the player stands)". SWITCH: every player.
  S8: yes: 8.9 says `lines` "today ... lists, after ' Now ', the `shows` word of each of its states that does not shut" and the
  new `kept_line`; but the LIST OF PARTS itself (which parts) is not made side-aware in the design: only a part's line ending
  changes. ANALYSIS: the listing of parts, and of parts a grown/adopted part behind a bar (P7, P16), asks no side. A part state
  "known" inside the barred doors is told to the character outside.

P40. engine/targets.py:66-98 `targets_for`: parts: `features.here` filtered by state != "unseen" and `in_sight` (86-87); things:
  `objects.within_reach(ws, actor_id)` (93). S8: yes (8.9 row 1, `targets_for`; `within_reach` made side-aware). ANALYSIS: the
  parts list is side-blind even in the design (only the line ending changes). Destination parts for an act's "moved" change come
  from this list (P47).

P41. engine/objects.py:208-218 `here`, `within_reach`; 158-180 `lying_unmarked`; 240-256 `take`; 259-272 `drop`; 101-124 `make`.
  `within_reach` reads only `physical_item` pilot data (217-218), today every other loose thing is reachable. `drop` writes
  `data["part"] = holder.spot` ONLY for pilot items with `contract_pilot` (262-266); otherwise `data["part"]` is left as it was
  (it is set by `make(..., part=...)` at ruling.py:308-309, markers.py:202, physical_placement.py:396, act.py:1329). SWITCH:
  `within_reach`/`lying_unmarked` for every player; the pilot branches behind `contract_pilot` (store flag from
  DND_ACTION_CONTRACT_PILOT, campaign.py:394) or PHYSICAL_PLACEMENT (config.py:5, world.py:1154). S8: yes (8.9, "objects.py:
  within_reach ... leaves out a thing for which gets_to ... is false"; 8.5 and P10 "Picking a thing up clears where it lay").
  ANALYSIS: before the design a carried thing dropped at the cellar keeps whatever part it had before (stale, possibly of
  another place); the design covers this ("it lies in the open place" when its part is not a part of this place, 8.3).

P42. scenes/inventory_actions.py:398-429 `take_object`, 475-498 `on_pick_up`, 88-92 `ground_here`, 61-86 `to_pack` (overflow
  `leave_on_ground` 79-80), 437-449 `drop_object`, 451-473 `on_drop` (`inv.leave_on_ground(state, item, minutes)` 467). Pick-up
  reads the whole place (`objects.here`, `inv.pick_up(state, ...)`): no spot, no side. SWITCH: every player. S8: yes: "The two
  finders this handler calls today, `inv.pick_up` and `take_object`, ... take anything in the place, whichever side it lies on"
  (8.7) and the callers of `ground_here` listed (8.9: compound_routing, inference_frame, material_declaration, part_actions
  (two), world (two more)). I also found `scenes/world.py:1425` and `6073` using `ground_here` and `scenes/part_actions.py:410,
  602`; 8.9 counts "two more" in world.py, and there are four uses in world.py (1425, 4555, 4872, 6073); I did not check which
  8.9 means.
 ANALYSIS: today a character can pick up anything lying in the place from any part; the design moves that to `on_pick_up` with
   `gets_to`. A trial path (`take_object` with `bound_ref`, via `intent._material_object`, 476-477) is left (design: "but for
   the trial path"). `drop` and `leave_on_ground` record no position today, so a dropped staff lies "in the place".

P43. engine/act.py:1302-1346 `apply`. For a part: `features.change(ws, e, word, degree)` (1319) where `word =
  feature_state(change)` maps "open"->"opened", "closed"->"barred" (1298-1299); for an object `moved`: `objects.displace`,
  `e.data["part"], e.data["touched"] = to.ref, minutes` (1326-1331) with the destination the part the model named. Checked at
  act.py:612-626: only that the thing is "here" and the destination is a part (`T.kind_of(ch.to) != "part"`, 624). SWITCH: every
  player (the act path outside combat). S8: partly: 8.4 puts a guard at the start of `features.change`; 8.11 lists
  "`engine/act.py` | Three calls of `released`, and the act's own move of a lying thing also clearing its face, placing and
  `holds_until`; nothing else (8.6)". ANALYSIS: the move writes `data["part"]` with NO check that the actor can reach the
  destination, nor the thing, other than the thing being in `within_reach` (P41, side-aware only after the design) and the
  destination being in the targets list, which lists every known part (P40). So an act can move a thing from the near side to a
  part inside the barred doors: the design's face is cleared (8.11), so the thing's face is "" at a part that is inside the shut
  way, i.e. across the bar. "Nothing else" in 8.11 leaves this as is.

P44. engine/ruling.py:303-312: a ruling's needed "thing" is made at the character's part: `objects.make(..., part=spot.ref if
  spot is not None else "")` (308-309). S8: no. ANALYSIS: sets `data["part"]` from the spot with no face; the design's face
  default for a part with no face is `""`, which `with_it` reads as `(face == "far")` false, i.e. near. A thing a ruling makes
  while the character stands INSIDE a barred way (spot in `inside(D)`) is given part=cellar, so for the doors' bar it reads as
  "part is in inside(D)" and stays inside: fine. A thing made at the barred part itself (spot = doors) gets part = doors, face
  "" -> near. Matches a character at the doors. No crossing; the missing face is consistent with `standing_face`.

P45. engine/markers.py:190-208 `place_marker`: `obj.data["part"] = ref if ref.startswith("feature:") else ""` (202) for a marker
  put "at" a part named by the player (`ref` is the anchor part). SWITCH: `objects.O["marker_relations"]` switch (markers.py:9;
  engine/objects.py:336-339). S8: yes, as one of the "three switched-off pilots" that "write `data["part"]` themselves" (8.4,
  "The limit of that"). ANALYSIS: puts a thing at a named part with no reach or side test (no `gets_to`).

P46. engine/world_improv.py:210-215 `_reachable`: offered parts + loose things whose `part` is "" or equals the character's spot
  + carried things. `offer_effect` (264-298) stores `spot` in the selection (295) and `answer_effect` (308-326) refuses if
  `(place, spot)` changed (320-321); `land(...)` with "block" calls `features.change(ws, subject, "blocked", ...)`
  (world_improv.py:183) on any offered tunnel part. SWITCH: DND_IMPROVISED_EFFECT_CHOICES (config.py:17; world_improv.py:269).
  S8: no. ANALYSIS: the existing reach rule here is STRICTER than the design's (a lying thing at a part is reachable only from
  exactly that part), so it disagrees with `with_it` (whole place unless shut). The "block" effect can be laid on any offered
  part, whichever side the character is on.

P47. scenes/part_actions.py reads of exact spot equality (decides what the character may read or inspect): material_inspection
  452 (`accessible = player.spot == feature.ref and open_now`), conditional_inspection 520, named_public_inspection 529-531,
  focused_inspection 631, 670, 687, inspect_private_record 949-951, inspect_focused 974, inspect_record 998 and 1011,
  search_part 870-872 (`spot_of`), approach_evidence_source 1046. SWITCH: every player for the search of the part where the
  character stands; the "confidence_source" record reading is the c157-c161 investigation trial (`features.tracks_observations`,
  features.py:89-91: `config.INVESTIGATION_EVIDENCE` or data). S8: no. ANALYSIS: these all use "the part I stand at", i.e. exact
  equality, never a side test. A clue held by the part the character stands at is searchable whichever side of a shut way the
  part is on; no `with_it` needed since the part is the character's own. Safe for the barred-doors case (a character inside
  cannot search the doors' own clue unless standing at the doors, which `route` stops them reaching).

P48. scenes/world.py:7029-7046 `on_other`: reads `spot_of` (7041) to read marks where the character stands. Same as P47.

P49. engine/magic_sense.py:9-67: `mark_effects` writes `effect["spot"] = state.spot` (16); `active_effects` compares it (27);
  `sources` lists warded locks whose `lock["spot"] == state.spot` (57) and EVERY item on the place's ground that carries magic
  (59-61) and every seller's wares. SWITCH: the detect-magic field ability (`field_detect_magic`, field_actions.py:336), every
  player with it. S8: no. ANALYSIS: "the {item} on the ground" is listed for all ground items of the place with no side test, so
  a magic staff lying on the far face of a barred door is named to someone outside, and one of the "five places" of 8.9 does not
  cover it. (`lock["spot"]` is written at scenes/law_actions.py:253-254 from the character's spot when a lock is made.)

P50. engine/invitations.py:16-26 `_answerers` (a knock is answered only if `state.spot` is empty or the entry part, 21), 96-112
  `_guests` (guests = characters/companions at the same `(location, spot)`), 123-148 `knock` (`ws.enter(host.location)` 144 for
  a threshold). SWITCH: ability `expected_guest` (field_actions.py:101-116), every player with it. S8: no. ANALYSIS: knocking
  reads the spot only as "at the entry". A character in the cellar cannot knock (spot is not the entry), a restriction that
  happens to match a barred way, not by side.

P51. scenes/camp_actions.py:284-287 (names the spot in the camp reading), 203 (party at station);
  scenes/encounter_watch.py:248-253; scenes/character_controls.py:14 (the spot is in the offer's token stamp);
  engine/outcome_prose.py:175 (`r.get("ref") == actor.spot` finds an arrival row); scenes/seat_speech.py:48,
  contract_turn.py:128, pastime_actions.py:73 (goal records carry `spot=me.spot`); scenes/contract_dialogue.py:26-27
  `_position`. SWITCH: camp/encounter/outcome/stamp: every player; seat_speech, contract_* and pastime goals: the contract pilot
  (`store.contract_pilot`) / c209 trial. S8: no. ANALYSIS: they only carry or name the spot; none tests a side.

P52. scenes/material_declaration.py:112-140 `current`: conditions on a part: "at" = `player.spot == e.ref` (135), "accessible" =
  `open_now(e)` only (137). SWITCH: the declaration trial path (c162-c188 conditional declarations; I did not trace its switch).
  S8: no. ANALYSIS: "accessible" ignores a way a thing keeps shut; a declared condition "if the cellar is accessible" would read
  true while the doors are barred.

P53. engine/deed_marks.py:12-41 `arrived` (called UNCONDITIONALLY from reach_part:781 and arrive_parts:704; writes
  `state.deed_arrival`), `_surface`, `_directions` (links of the surface part, each `open_now`), `route_access`.
  scenes/deed_first.py:196-217 `arrival`. SWITCH: `arrived` runs for every player; the offers/`view` only when
  `config.deed_rules_enabled()` (DND_DEED_FIRST_TRIAL or DND_PREPARED_OFFER_TRIAL, config.py:25-30) and for parts with
  `data["deed_surface"]`. S8: no. ANALYSIS: "visible_ways" are the linked parts with `open_now`; a way kept shut by a thing is
  shown "open". Only trial data.

P54. Pilots that carry their own reading of "standing", each switched off by default:
 - engine/physical_placement.py:169-176 `at_site`, 179-187 `support_here`, 190-204 `item_here`, 396 (`item.data["part"] = ... or
   ws.player_of(who).spot`). Switch: DND_PHYSICAL_PLACEMENT (config.py:5) / `contract_pilot`; `features.in_sight` is True for
   any part lacking `physical_support` (features.py:533-534), so ordinary play never asks.
 - engine/registered_opening.py:31-39 `reachable`, 62-109 `selection`: `me.spot == entity.ref or me.spot in links and in
   operable["from"]`. Switch: DND_REGISTERED_OPENING (config.py:18; act.py:838, 905).
 - engine/folio_seal.py:120-124 `_ground`: `thing.data["part"] == me.spot` or at the entry. engine/ferry_order.py:148-149
   `_at_quay` = at the entry (`features.at_entry`). Switch: DND_DECLARATION_READING in {graph, direct} (config.py:6;
   world.py:1151).
 - scenes/contract_physical.py:37-42 `_area`, contract_ruling.py:74 (witness tuple includes `spot`),
   scenes/placement_play.py:96-99 (reach `not part or part == me.spot`). Switch: `contract_pilot` / PHYSICAL_PLACEMENT.
 S8: the writers of `data["part"]` among them are named in 8.4 ("Three switched-off pilots write by other roads"); the readers:
   no. ANALYSIS: each has its own reach rule (equality with the spot, or "at the entry"), none asks `with_it`. Behind their
   switches they decide sight and reach without asking the side; for an ordinary player none of it runs.

P55. engine/shared_support.py:199-220 `crossing`, 236+ `move_carrier` (a cart's `place` moves with the player when
  `shared_road.active`); scenes/shared_road.py. Place-level only; no spot. SWITCH: DND_SHARED_CONSEQUENCES (config.py:7). S8:
  no. ANALYSIS: not a standing path inside a place.

P56. storage/campaign.py:86-103 `PlayerState` (`spot` default ""), storage/invariants.py:115-116 (checks the player's `location`
  is a place of the world; no check on `spot`). engine/action_contracts.py:148-150: the contract pilot refuses any turn that
  changed `location` or `spot` ("protected character field"). SWITCH: the invariant for every player; the action contract for
  pilot campaigns. S8: "After a save and a load" for the cause only. ANALYSIS: nothing validates that a saved spot is a live
  part of the saved place, or on a side that still holds. `spot_of` hides the foreign/gone case from its callers, raw readers do
  not.

## 6. Acting at a distance, abilities, spells, thrown or ranged

P57. Field abilities (scenes/field_actions.py: `field_scout` 344, `field_trapfinder` 602, `field_picklock` 938, `field_size_up`
  975, `field_snare` 1003, `field_summon_labor` 917, `field_shelter` 417, `field_detect_magic` 336, `field_chalk_door` 89,
  `field_word_of_recall` 1235, `field_phantom_steed` 1251). I read scout, trapfinder, picklock, size_up, snare, summon_labor,
  shelter, detect_magic. Scout, trapfinder, picklock are dungeon-only (they read `dungeon_here()` and the delve chambers);
  size_up and snare read the place's danger roster; summon_labor opens the item box; none reads or writes `spot`. `camp_pos()`
  is the delve position, not a part (world camp: field_actions.py:~395). I did NOT read `field_commune`, `field_speak_corpse`,
  `field_soul_tether`, `field_revivify`, `field_reforge`, `field_salvage`, `field_tinker`, `field_treat`, `field_bless`,
  `field_beastspeak`, `field_swift_step`, `field_shadow`, `field_influence`, `field_intimidate`, `field_pickpocket`,
  `field_barter`, `field_read_the_room`, `field_showmanship`, `field_phantom_steed`. SWITCH: ability-gated, every player. S8:
  no. ANALYSIS: of the ones read, only detect-magic (P49), the chalk door (P11) and word of recall (P19) touch where things are.
  None lets a character act on a distant thing "through" a part.

P58. Combat spells and moves act on zones: "Familiar's Eyes" (engine/combat_perks.py:1000-1010; combat.py:2736-2738, 2898) casts
  from where the summon stands; movement abilities (engine/movement.py). Zones only. SWITCH: every player. S8: no. ANALYSIS:
  ranged and thrown acts in a fight read zones, never parts, so a shut way of a part does not enter.

P59. Outside a fight there is no thrown, shouted or familiar action in the code: grep for "telekin|mage hand|scry|familiar" in
  engine, scenes, services finds only the combat perk above; "shout|call out" appear in addressing (engine/addressing.py:6, 30)
  and act_outcome.py:17-19 as speech to someone, not an act on a thing. An improvised act that is narrated as crossing (climb,
  squeeze) writes no spot (P43 never writes it). SWITCH: every player. S8: no. ANALYSIS: a spoken or improvised "far" action is
  prose only; the engine position is unchanged.

## 7. Scene openings and other placements

P60. Opening: `_open_character` (world.py:1303-1311): `restore` or `enter(me.location)` (P22, P17). First opening of a new game
  puts the character at the start location's entry. Pilot enrolment at opening: `placement_pilot.enroll`
  (scenes/placement_pilot.py:38-49; `holder = ws.acting if player.location == here and not player.spot`), world.py:1148-1156
  (SHARED_CONSEQUENCES, DECLARATION_READING, PHYSICAL_PLACEMENT). SWITCH: pilots only. S8: no.

P61. Gifts or abilities that let a character pass through or see through a part: I found none in engine, scenes, npc. The chalk
  door (P11) passes through a wall; nothing else. Items/gifts are not coded against parts (grep `features.` over engine/items*,
  npc: no hits).

## Searches run (patterns), folders: engine/, scenes/, npc/, services/, storage/, core/, llm/, ui/ (tools/ and tools/sim not read; also character/ for `spot`)

- `\.spot\b|"spot"|'spot'|spot_of|reach_part|walk_to_part|go_to_part|part_move|on_move|in_sight|with_it|features\.route` (139
  lines; each read or classified).
- `spot\s*=[^=]|setattr\(.*spot|replace\(.*spot|station` (writes of spot; stations).
- `\.location\s*=[^=]|"location"\s*:|location=|arrive_parts`; `update=\{[^}]*location`; `\benter\(|self\.enter` (writes of
  location; callers of `enter`).
- `\["station"\]\s*=|\.station\s*=|held_at|party_hold_at` (companion/party positions).
- `objects\.(take|drop|change|displace|make)\(` and `features\.(change|adopt|grow|register)\(` (who can move or alter things and
  parts).
- `\["part"\]|"part"|part=` (writers of a thing's part).
- `position_detail|npc_position|people_at_station|traveler_position|stationed_here|_room\(`.
- `fetch|retriev|shout|throw|hurl|familiar|scry|telekin|mage hand|unseen servant`; `field_use`, `def field_`.
-
  `registered_opening\.|REGISTERED_OPENING|physical_placement\.|PHYSICAL_PLACEMENT|marker_relations|world_improv\.|IMPROVISED_EFFECT_CHOICES|folio_seal\.|ferry_order\.`
  (pilot callers).
- `\.room\s*=|room_at|other_site` (lodging). `def (within_place|walk_over|waking_place|travel_route|...)`.
- Design section 8 greps: `chalk|crossing|station|arrive_parts|enter|recall|death|travel|companion|NPC|fight|spot|go
  deeper|quarry|posts|party|ally|magic|prisoner|invit|knock|load|reload|save` over lines 1889-2885.

## Not done / not read

- Did not read engine/movement.py, combat internals beyond the grep hits, run_journey and the road journey code in full,
  scenes/dungeon_actions.py (dungeon places have no parts: `walked_to` false), the whole of scenes/world.py (7000+ lines; read
  the functions named), llm/ prompts and readers (only grep hits), data/world/places.yaml entries beyond the single `walls:` hit
  (so I do not know which authored parts carry `entry` or how many chalk walls exist), the other 19 field_ abilities (listed in
  P57), compound_routing/inference_frame uses of `ground_here` beyond the grep line, `engine/candidates.py`, and
  `scenes/work_actions.py`, `scenes/shared_road.py` internals.
- Did not trace what switches on the observation "approach" intents of P10, nor the switch of the conditional-declaration path
  of P52.
- Claims dropped for lack of confirmation: 1 (a suspected mismatch between `ws.player` and `ws.acting` in `spot_of`; checked at
  world.py:203-235, not a fault). I also did not claim that any part can become "gone" in play (F11), since I found no writer.
- Everything under ANALYSIS is a reading of today's code against the unbuilt pseudocode; none of it was run.

## Tally for the report

61 rows, P1 to P61. Three are "searched, found none" (P34, P59, P61), so 58 paths.
Section 8 names, fully or partly: 9 (P2, P3, P39, P40, P41, P42, P43, P45, P54 for its writers only). Named only as "not
  rehearsed" or "callers the runs did not reach": 4 (P7 go deeper, P23 and P35 fights, P28 the battlefield builder's `now_of`
  call). Not mentioned at all: 45.
Marked as letting a character, a companion or a thing end up across a barred way with no stop: P11 and P12 (chalk door:
  `reach_part` called directly, companion station), P27 with P28 (an ally posted behind the bar, fought from there), P43 (an
  act's "moved" writes any known part as the destination), P45 and P54 (pilot writers of a thing's part, switched off), P20
  (waking after death in the same place keeps the old spot), P17 to P19 (every way out of the place is taken from any part:
  leaving is never asked).
Marked as deciding sight or reach without asking the side: P39 and P40 (the parts list), P49 (detect magic lists every ground
  item), P31 (tracking direction through the links), P32 (residents, sleepers, captives), P14 (talk to anyone present), P36
  (flight destination), P28 (narrow and cover read from the part's states and `data["part"]`), P52 (declared "accessible"), P53,
  P46 (stricter than the design), P7 and P16 (parts made behind the bar become "known" and listed).
