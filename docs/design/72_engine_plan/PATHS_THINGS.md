# S6: every path that reads, lists, moves, changes, makes or removes a thing lying in a place

**What this file is.** One of three read-only surveys made on 2026-12-03 for section 8.14 of doc 72
(`72_engine_plan.md`), by a helper reading the code of this branch at commit `0646b4f`. Nothing in it was run. Its
analysis is a reading of today's code against a design that is not built. Doc 72 judges the rows: where this
file's analysis and doc 72 differ, doc 72 stands. A reference written "doc:NNNN" is a line of doc 72 at that
commit.

Tree read: (the worktree)/, branch codex/trial-62, HEAD 0646b4f. Line numbers are that tree's.
Design read: docs/design/72_engine_plan.md "## 8. Stage 4a" (starts line 1889), 8.2 (1973), 8.4 (2208), 8.5 (2290), 8.6 (2413),
  8.7 (2483), 8.9 (2629), 8.11 (2739), 8.12 (2765).
I also grepped the rest of doc 72 for each path (earlier sections) and say so where an earlier section covers a path section 8
  does not.
Nothing was run, written or changed in the repository. Folders searched: engine/, scenes/, npc/, services/, storage/, core/,
  llm/, ui/, character/. tools/ and tools/sim not surveyed.

## 0. Headline

- Paths listed: 78 (L1-L53 loose things, G1-G25 ground items), plus A1-A4, four adjacent lists that are not things in the
  design's sense.
- Section 8 does not mention 43 of the 78 (rows marked "8: no"); 35 are mentioned in whole or in part. Of the 43, 18 sit in
  switched-off pilots or trials.
- Paths that move, change or remove a thing without clearing `placed`/`holds_until` or without `released`: section 4 list "M".
- Paths that show or hand over a thing across a shut way: section 4 list "S" (8 for every player, 10 more in pilots).
- Paths that put a thing on the ground with no position: section 4 list "N" (6 groups, all for every player).
- Claims dropped because I could not confirm them in code: 3 (section 6).

Gate shorthand used in the rows (each confirmed in the file named):
- ALL: runs for every player; I found no config flag, no `contract_pilot` test and no marker switch in the function or on the
  path to it.
- CP: `store.contract_pilot` (set at storage/campaign.py:394 only when the save's kv `action_contract_version` is 1;
  `config.ACTION_CONTRACT_PILOT`, config.py:2, "enroll new campaigns only").
- MK: `objects.O["marker_relations"]`, which is `false` (data/rules/objects.yaml:21; read by `markers.enabled()`
  engine/markers.py:12).
- LA: `config.LODGING_AGREEMENTS` (config.py:16, env DND_LODGING_AGREEMENTS=1).
- IE: `config.INVESTIGATION_EVIDENCE` (config.py:23).
- DR / PP: `config.DECLARATION_READING in {"graph","direct"}` (config.py:6, enroll at scenes/world.py:1151) /
  `config.PHYSICAL_PLACEMENT` (config.py:5, enroll at world.py:1154).
- Other named flags are spelled out in the row.

## 1. What I searched (patterns)

Run with Grep over the nine folders (`--include=*.py`):
1.
  `objects\.(here|carried|find|within_reach|lying_unmarked|make|take|drop|change|trim|displace|_unmark|configure|station_offcut|condition_of|_faded|same_thing|needs_failed_item|name_of|tags_for)\b`
  and the same with `objs?\.`.
2. imports of the module: `from engine.objects import|from engine import .*objects|objects as |_objects\.`.
3. `find_entities|delete_entity|entities\.(move|transition|begin|final)\b` (every hit read; only the object-kind ones are rows).
4. `"object"` / `kind="object"` / `'object'`.
5. direct data keys:
  `data\[.part.\]|data\.get\(.part.|data\[.placement.\]|data\.get\(.placement.|data\[.touched.\]|"touched"|data\["tags"\]|data\.get\("tags"`.
6. ground:
  `\.ground\b|\["ground"\]|"ground"|ground=|ground_items|leave_on_ground|pick_up|ground_here|lying_here|to_pack|take_from_ground`,
  and `ground` alone over storage, core, services, npc, ui, character, llm (all hits read; the noise was fight terrain,
  "background", effects `slot == "ground"`).
7. text-based lists: `on the ground|lies here|lying here|left lying|lying about`.
8. fade/caps: `ground_days|fade_days|per_place|carried_most`.
9. `\.bodies|bodies`, `\.hidden\b`, `remove_place`, `DELETE FROM entities|UPDATE entities|FROM entities`, death/defeat handlers
  (for ground).
10. Gates: `contract_pilot`, `LODGING_AGREEMENTS|INVESTIGATION_EVIDENCE|DECLARATION_READING|PHYSICAL_PLACEMENT|...` in config.py
  and each call site.
Result of the folder sweep: npc/, services/, core/, ui/, character/ contain no read or write of a thing lying in a place or of a
  ground entry (services/fight.py and ui/console.py hits are fight terrain and the carried-things display). storage/ holds the
  schema and the entity store only (L-rows and G-rows below).

What the design's own words say about the mover: `holding.move`, `holding.gets_to`, `placing.place` do not exist in this tree
  (grep of engine/ finds no engine/holding.py or engine/placing.py), so every row below is "as the code is today", which is what
  the task asks.

## 2. Loose things (entities of kind "object")

Columns: id | file:line, function | what it reads/writes | gate | section 8 says | ANALYSIS (left as is).
"8: yes" quotes the place; "8: no" means I found nothing about it in 8.1 to 8.13.

### 2.1 The functions of engine/objects.py themselves

| id | where | reads / writes | gate | section 8 | ANALYSIS |
|---|---|---|---|---|---|
| L1 | engine/objects.py:101 `make` | Creates an object entity at a place with `part` as passed, `touched`, `mark`; saves; calls `trim`. Under CP also `physical_placement.initialize_item` (118-124) | ALL (CP only for the pilot lines) | 8: no. 8.11 lists take/drop/change/keeps/_faded/trim/within_reach/lying_unmarked, not `make`. (Doc 72 ~1085-1098 covers make's `trim` call, outside section 8.) | Writes `part` (caller's value) but no `face`, `placed` or `holds_until`: reads as "keeps nothing, near side of that part" (with_it, 8.3 `face==""` is not "far"). Does not put anything on the ground. No clearing issue. Its `trim` at the end can delete other things: handled by 8.6 (`trim` leaves out keepers) |
| L2 | engine/objects.py:127 `station_offcut` | `make` of a workshop offcut once per place | CP (called only from features.py:344 under `contract_pilot`) | 8: no | Same as L1; pilot only |
| L3 | engine/objects.py:142 `_unmark` | Sets `e.data["mark"]=""`; rewrites the place's `marks` list (store.save_place) | ALL (called by take, change, configure, markers, physical_placement) | 8: no | Not a position write. NOTE for 8.9: a thing's words stay in `place.marks` until `take` or `change(gone/destroyed)` unmarks it. `displace` and the mover's lying-to-lying and hand-to-lying pairs do NOT unmark. So a thing placed behind a shut way keeps its words in the place's marks (see G18 and S2 in section 4: the marks list is handed to the narrator unfiltered) |
| L4 | engine/objects.py:158 `lying_unmarked` | Lists things lying at a place that the place's marks do not tell, as strings for the narrator; skips things whose `mark` is in `place.marks` | ALL (only caller: scenes/world.py:188 `lying_here`, passes `viewer=self`) | 8: yes, 8.9: "`lying_unmarked(store, place, now, *, viewer=none)` does the same [leaves out a thing for which gets_to is false] when it is given a viewer ... ends a thing's words ... with ' (at {the part's name})'" | Covered. The gap is the ones it SKIPS: a thing whose words the place's marks already tell is not listed here, but the marks themselves are sent to the narrator (G18, S2). Pilot branches (`physical_item`, `markers`) are listed or skipped as today |
| L5 | engine/objects.py:183 `configure` | Rewrites `data["what"]`, sets `configured`, `touched`, saves | LA/IE trial path (scenes/physical_request.py:323; physical_request.prepare is reached only under IE, world.py:3576-3581) | 8: no | Changes a lying thing's appearance, touches `touched`; does not move it; harmless to position |
| L6 | engine/objects.py:203 `_faded` | Reads `owner`, `data["made_by"]`, `touched` | ALL | 8: yes, 8.6: "`objects._faded(e, now)`: false while keeps(e.data, now)..." | Covered. Other readers of `_faded` that do their own counting: markers.py:184, markers.py:229, object_work.py:36, lodging_agreement.py:333 call `_faded`, so they follow the edit |
| L7 | engine/objects.py:208 `here` | `store.find_entities(kind="object", state=LYING, place=place)` then drops faded when `now` is given | ALL | 8: no, as a function. 8.9 names only `within_reach` and `lying_unmarked` as the gated readers. `here` is called unfiltered by about 25 sites below (L16, L17, L23, L27-L30, L32, L33, L35, L36, L39, L42, L44, L48-L52) | `here` takes no viewer, so every direct caller sees every thing in the place, on both sides of a shut way. See section 4 "S" |
| L8 | engine/objects.py:214 `within_reach` | `here` less things for which `physical_placement.item_here` is false (pilot items only) | ALL | 8: yes, 8.9 "within_reach(ws, actor_id) leaves out a thing for which gets_to(...) is false" | Covered. Callers: targets.py:93 (L37), inference_frame.py:132 (L43) |
| L9 | engine/objects.py:221 `carried` | `find_entities(kind="object", state="carried", owner=cid)` | ALL | 8: no (carried things have no place or position) | Not a thing lying in a place. Listed because it is called beside `here` in many rows. `take` clears the position, so a carried thing has none |
| L10 | engine/objects.py:226 `find` | Scores a phrase against names of a list | ALL | 8: no | Pure ranking over whatever list it is handed; inherits the list's reach |
| L11 | engine/objects.py:240 `take` | `displace`, `_unmark`, sets `owner`, `touched`, `entities.move(..., "carried")`; saves | ALL | 8: yes, 8.5: "`objects.take` clears a position: it sets `data["part"]` to "" and removes `face`, `placed` and `holds_until`" | Covered, but it does not call `released`; the mover does (8.5). Callers that reach `take` without the mover: inventory_actions.py:417 (L44), physical_placement.py:158 and :380 (L36, pilot) |
| L12 | engine/objects.py:259 `drop` | `displace`; sets owner "", `place`, `touched`; `entities.move(..., "here")` or "broken"; then `trim` | ALL | 8: yes, 8.5: "`objects.drop` writes an empty position the same way, and the mover writes the real one after" (exception for pilot items) | Covered for the mover's drop. Callers of `drop` outside the mover: inventory_actions.py:445 (L45), markers.py:198 (L31), physical_placement.py:391 (L36). Those write no position unless the mover is in front of them; `drop` itself writes the empty one |
| L13 | engine/objects.py:275 `change` | Sets condition under LA, `displace`, `_unmark` for gone/destroyed, `touched`, `entities.move`; deletes the row if final | ALL | 8: yes, 8.4: "`if to != "here": remove placed and holds_until from e.data`" | Covered for clearing; it does not call `released`, so a destroyed/hidden thing leaves a dead cause record on the part (8.4 says the state is right anyway; 8.6 adds the call at three act.py sites). Callers of `change` that 8.6 does NOT list: deed_marks.py:178 (carried thing), lodging_agreement.py:334, inventory_actions.py:412 (replaced in 8.7), contract_ruling.py:159 (pilot), objects.trim (below) |
| L14 | engine/objects.py:307 `trim` | `find_entities(state=here,hidden,broken, place)`; `change(..., "gone", "faded")` for faded and over `per_place` | ALL (callers: `make` 123 and `drop` 272 only) | 8: yes, 8.6 "objects.trim(...): its rows leave out every thing for which keeps(...) holds" | Covered. Note it also deletes `hidden` things (state "hidden"), which `holding.position` would not treat as lying; a hidden thing has no position (change to hidden clears it), so nothing to clear |
| L15 | engine/objects.py:320 `displace` | Pops `placement`; pilot `physical_placement.displaced`; for each other thing whose `placement.anchor` is this ref, pops its `placement` and saves | ALL | 8: no | Not a position write (it clears the c151 "placement" marker, a different key from the design's `placed`). Naming risk only: `data["placement"]` (marker) vs the design's `data["placed"]` / "Position" |

### 2.2 Callers in engine/

| id | where | reads / writes | gate | section 8 | ANALYSIS |
|---|---|---|---|---|---|
| L16 | engine/act.py:935 `kit_held` | `objects.here(...)+objects.carried(...)`: the good names of every thing lying here, to say which kit goods the character "has to hand" (used by `good_lacking`, act.py:945ff) | ALL | 8: no | Hands over a thing across a shut way: a rope lying on the far side of a kept bar counts as "to hand" for the check that refuses an act needing a kit good. It lists every thing in the place, not `within_reach`. Reads only, writes nothing |
| L17 | engine/act.py:1061 `_to_make` | `objects.find(objects.here(...), n.name)`: skips making a needed thing if one lies here | ALL | 8: no | Same as L16: a thing across a shut way satisfies "a thing of that name lies here", so the ruling makes nothing new and the act then cannot use it |
| L18 | engine/act.py:1292 `fail` | `objects.change(..., "broken", "gave way")` on a used thing in state "here" | ALL | 8: yes, 8.6: "where a thing the act used gives way (`objects.change(..., "broken", ..., "gave way")`)" and 8.4 "A broken thing ... keeps nothing" | Covered: `change` clears the position (8.4) and the added `released` call tells it. Left as today it clears position but leaves the cause record on the part (state still right) |
| L19 | engine/act.py:1326-1331 `apply`, branch `ch.becomes == "moved"` | `objects.displace`; writes `e.data["part"]=to.ref`, `touched`; saves. `to` is any target that is a part; no reach check | ALL | 8: yes, 8.6: "where a ruling's change moves a thing lying here to a part ... That branch stays as it is in 4a, with two lines more: it also takes face, placed and holds_until off the thing" | Covered. Left as today it WOULD move without clearing `placed`/`holds_until` and without `released` (design adds both). It also never checks that the destination part is on the mover's side of a shut way (act.py:625 only checks `was=="here"` and destination kind part); the design is silent on that |
| L20 | engine/act.py:1333-1335 `apply`, other object changes | `objects.change(..., "an act", actor_id, effect)` to broken/here/hidden/destroyed | ALL | 8: yes, 8.6 first bullet | Covered |
| L21 | engine/act.py:394-399 `_scene_key` and kept-ruling reuse (400ff) | Reads `T.rows` object targets' `ref=state` into a hash that keys a kept ruling | ALL | 8: yes, 8.9: "A thing's state signature gains its part, face and placed ... so the kept rulings of a place are asked afresh" (that is targets.py `_state`) | Covered for targets. `_scene_key` itself reads `t.state` only (the Target's `state=` string), which is where the signature lands, so it follows |
| L22 | engine/act.py:573-632 `check` (the loop over `r.changes` for object targets) | Reads `e.state` and `after`/`moves` tables; the `moved` rule at 624-625 | ALL | 8: no | Reads only. Allows a `moved` change for any object target whose state is "here", with any part as destination, with no reach test. See L19 |
| L23 | engine/battlefield_builder.py:123-129 `for_opening` | `objects.here(...)`; tags a part "cover" if any `state=="here"` thing has `data["part"]==part.ref` and the tag "cover"; also reads `features.now_of(part, minutes)` without a store (line 127) | ALL (every fight opening at a spot) | 8: partly. 8.11: "Callers the runs did not reach, which should pass the store to `now_of`: engine/battlefield_builder.py (its call near line 127)". The thing read is not mentioned | Reads a thing's `part` for a terrain tag with no reach rule. Today `drop` does not reset `part`, so stale parts count; after 4a every drop writes `part` = the standing spot (8.5), so a dropped "cover" thing gives its spot cover: behaviour change in fights not listed in 8.12. A thing kept behind a bar still gives the part cover. Nothing is moved or shown |
| L24 | engine/deed_marks.py:67 and :178 | `objects.carried(who)` for materials; `objects.change(material, "gone", "consumed")`; `store.save_entity(site)` | DEED_FIRST_TRIAL / PREPARED_OFFER_TRIAL (config.py:25,30; I did not trace each flag to this file's entry) | 8: no | Removes a CARRIED thing; carried things have no position (take clears it). No issue |
| L25 | engine/features.py:342-344 `ensure` | `objects.station_offcut(...)` | CP (342) | 8: no | See L2 |
| L26 | engine/ferry_order.py:267 `_free_hands` | `len(objects.carried(...))` | DR/SHARED trial (ferry enrol at declaration_play.py:36) | 8: no | Count of carried things only. No issue |
| L27 | engine/folio_seal.py:51-65 `enroll`, :121-124 `_ground`, :131 `_reachable` | Creates an object entity `kind="object"` with `data={"made_by":"authored"}` (57-58) and `closure`; `_ground` lists `objects.here` things with `closure` whose `data["part"]==me.spot` (or at entry) | DR (enroll_fixture at declaration_play.py:35, world.py:1151) | 8: no | `_ground` is a hand-rolled reach rule on `data["part"]` (a thing at another part is not reachable), with no `face`. After 4a a set-down writes `part`, so such a thing would be reachable only from its own spot; pilot-only |
| L28 | engine/improv_material.py:41-45 `_records` | Lists carried and `objects.here(...)` as the model's menu "g" (on_ground) | OWNED_ACT_SEMANTIC (act.py:843, config.py:20) | 8: no | Lists across a shut way into a model request (pilot). Unfiltered `here` |
| L29 | engine/markers.py:121-129 `_anchor` | `objects.here(...)` with `state=="here"` as anchor candidates; reads `data["placement"]` | MK (reading() returns None unless enabled) | 8: no | Unfiltered; pilot, off |
| L30 | engine/markers.py:155-156 `matching`; :165-185 `prepare` | `objects.here + carried` matching a name; `find_entities(kind="object", state="hidden", place)` (169); `find_entities(state=here,broken,hidden)` (183) counted against `per_place` | MK | 8: no | Unfiltered lists; its own cap count (184-186) counts things that would "keep" a state, which 8.6 excludes from `trim`'s cap but not from this count (8.6 does not mention markers.py:184). Pilot, off |
| L31 | engine/markers.py:196-204 `place_marker` | `objects.make`, `objects.drop` (carried) or `objects.displace` (lying), `_unmark`, WRITES `obj.data["part"]`, `touched`, `placement`; saves | MK | 8: yes, 8.4 "The limit of that": "(engine/markers.py, when marker_relations is on) ... write data["part"] themselves. Such a writer leaves placed and holds_until behind" | Covered as a named gap. Left as today: moves a lying thing without clearing `placed`/`holds_until` and without `released`; the bar ends anyway (stands reads part) but the thing would not age. Off by default |
| L32 | engine/markers.py:229-234 `visible`, `placed_here` | `objects.here` filtered by marker visibility | MK | 8: no | Marker visibility, a different rule from `gets_to`. Off |
| L33 | engine/object_work.py:28 `candidates`, :35-40 `_broken_here` | `objects.here(...)[:per_place]`; `load_entity(ref)` for a broken thing, `_faded` | LA (both begin with `if not config.LODGING_AGREEMENTS`) | 8: no | Lists across a shut way into the agreement reader's request when LA is on |
| L34 | engine/outcome_prose.py:171 | `objects.carried(...)` names | ALL | 8: no | Carried only. No issue |
| L35 | engine/owned_act.py:40-85 `check` | `objects.carried`, `objects.here(...)`; loads entities by target ref | OWNED_ACT_AUTHORITY (act.py:853, config.py:19) | 8: no | Unfiltered `here`; pilot |
| L36 | engine/physical_placement.py:76, :134-161, :201-204 `item_here`, :236 `accessible`, :286 `motion`, :380 `take`, :391 `drop`, :394-399 | Reads `objects.here/carried`, `data["part"]`; `enroll_fixture` creates objects and calls `objects.take` (158); the execute branch calls `objects.take` (380), `objects.drop` (391) or `objects.displace` (394), `_unmark` (395), WRITES `item.data["part"]` (396), `ws.store.save_entity` | CP (store.contract_pilot) and PP enrolment; `item_here` only for things holding `physical_item` | 8: yes in part. 8.4 "The limit of that": "`engine/physical_placement.py` write `data["part"]` themselves"; 8.5 "(One exception ... for a thing whose data holds `physical_item` ... drop leaves `part`)" | Named gap. Left as today the 396 write moves a lying thing without clearing `placed`/`holds_until`. NOT mentioned: `objects.take` at 380 will now write `part=""`, but contract_physical's projection of the same take (L41) does not, so the pilot's own verifier would reject (see L40) |
| L37 | engine/targets.py:93-98 `targets_for` | `objects.within_reach(ws, actor_id)` + `objects.carried`; builds `Target(... state=_state(e.state, e.owner, instance))` | ALL | 8: yes, 8.9 (the targets.py paragraph and the first table row) | Covered |
| L38 | engine/ruling.py:300-310 `make_room` (thing branch) | `ws.add_mark(mark)`, `objects.make(..., part=spot.ref, mark=mark)` | ALL (the act path, every ruled attempt that needs a thing) | 8: no in section 8; doc 72 ~1089 notes it as a caller of `make` | Puts a thing at the character's spot (a part) with no face/placed. Also adds the thing's words to the place's marks (306), which is the marks hole (G18, S2). Reads as "keeps nothing, near the part" under 8.3 |
| L39 | engine/world_improv.py:210-215 `_reachable` | `objects.here` filtered by `not part or part == state.spot` (a hand-rolled part rule), + `features.offered` + carried | IMPROVISED_EFFECT_CHOICES (act.py:233; offer_effect at world_improv.py:269; `covered_ref` act.py:578 calls `_subject_ref` -> `_reachable` whenever a ruling carries `place_effect`, which exists only under that flag) | 8: no | After 4a every set-down thing carries `part`=standing spot, so a thing the character put down at another part is dropped from this list while 8.9 says it is in view and takeable (nothing shut). No face or `gets_to`. Pilot (flag off) |
| L40 | engine/world_improv.py:304 `_scope` | Reads `data.get("part")` into a snapshot compared later | same flag | 8: no | Snapshot of a position key; a move between offer and answer would change it. Pilot |

### 2.3 Callers in scenes/

| id | where | reads / writes | gate | section 8 | ANALYSIS |
|---|---|---|---|---|---|
| L41 | scenes/contract_physical.py:48-66 `public_subjects`, :165-178, :299-366 `_project_write`, :328 and :359 `entities.transition`, :365 `data["part"]=` | Reads `objects.carried`, `e.data["physical_item"]`, `data["part"]`; the projection RE-DERIVES the entity a pick-up or placement should have produced (take: pops placement, `displaced`, mark "", touched, owner, `_set`, transition to carried; place: owner "", place, transition to here, `part=` support site) and `verify_writes` (372-420) rejects the operation if the saved JSON differs | CP (`public_subjects` line 48; execute lines 260-261) | 8: yes in part, 8.4: "the contract pilot sets a thing's state with `entities.transition` (`scenes/contract_physical.py`, `scenes/contract_ruling.py`)" | The mention says the writer leaves `placed` behind. NOT mentioned: the projection is a second copy of `objects.take`/`drop`/`change`'s writes. 8.5 makes `take` also write `part=""` and remove `face`/`placed`/`holds_until`, `drop` write an empty position, `change` remove the two keys. The projection at 316-330 does none of that, so after 4a a pilot pick-up of a fixture whose `part` is non-empty (enroll_fixture sets `part=spot`, physical_placement.py:134) would differ and `verify_writes` raises "Saved entity differs from the native physical transition". Pilot only |
| L42 | scenes/contract_ruling.py:25-34, :159, :186-197 | `objects.here` (27); `objects.change(item, terms["after"], ...)` (159); `verify_writes` rebuilds `expected` with `physical_placement.displaced`, `touched`, `entities.transition` and compares JSON (193-199) | CP (line 106) | 8: yes in part, same 8.4 sentence | Same replica problem as L41: after 4a `objects.change` removes `placed`/`holds_until` when `to != "here"`; the replica at 193-196 does not. Only matters for a thing that has the two keys (a placed thing). Pilot only |
| L43 | scenes/inference_frame.py:130-132 `build` | `ground_here()` (items) + `objects.within_reach` (loose things) for a model request; `objects.carried` for the pack | SCOPED_JOURNEYS (scoped_journey.py:64, world.py:3591-3596) | 8: yes, 8.9 ("`ground_here` has other callers ... `scenes/inference_frame.py`") and within_reach | Covered (both lists become the acting character's view) |
| L44 | scenes/inventory_actions.py:398-433 `take_object` | `objects.here(...)`, `objects.find`; `objects.change(obj, "gone", "taken into the pack")` for a loose good (412), then `to_pack`; else `objects.take` (417); `failed`, `ledger.add("carried")`, `operation.transfer`; reads `physical_item` (406) | ALL (the ordinary pick-up reaches it via `on_pick_up` 484) | 8: yes, 8.7: "The two finders this handler calls today, `inv.pick_up` and `take_object`, are no longer called by it (but for the trial path): they take anything in the place, whichever side it lies on" | Covered. Left as is it lists and hands over a thing from the far side of a shut way, and `change(gone)` at 412 deletes a good that may keep a bar without `released`. After 8.7 it remains only for `_material_object` (trial) |
| L45 | scenes/inventory_actions.py:431-445 `carried_named`, `drop_object` | `objects.carried`, `objects.find`, `objects.drop(obj, self.player.location, minutes)` (445), `operation.transfer`, `ledger.add("left", ...)` | ALL | 8: no in section 8. Doc 72 ~1090 and 4.6 (lines 1420-1486) move it onto the mover in B5 | Left as is, it writes `drop`'s empty position (after 8.5's edit to `drop`) and no real one: a thing set down inside a barred cellar has no part and so lies "in the open place", outside the bar; the character who set it down then cannot see or take it. 8.5 fixes this by routing drop through the mover; B5 deletes this function |
| L46 | scenes/inventory_actions.py:475-497 `on_pick_up` | `inv.pick_up` (ground), then `take_object` (loose) | ALL | 8: yes, 8.7 gives the replacement handler | Covered; see G7 for the ground half |
| L47 | scenes/lodging_agreement.py:319-337 `lapse`, :333 `_faded`, :334 `objects.change(target, "gone", "faded")` | Reads the object a standing agreement names; removes it if faded | LA (`_writing`, `_host` test `config.LODGING_AGREEMENTS`; `lapse` is called from engine/obligations.py:154 under `if config.LODGING_AGREEMENTS`) | 8: no | Removes a thing without `released`; with `_faded` false while a thing keeps a state (8.6), it is reached only after the state ran out |
| L48 | scenes/material_declaration.py:92-109 `visible`, :128-133 `current` | `objects.here + carried` and `ground_here()` into a name table; reads `e.state`, `e.owner`, `e.place` for the relation tests (held, on_ground, broken) | Reached only through `_material_guard` / `_material_object` conditions built under IE (`material_declaration.prepare`, world.py:3583) and by the purchase/route guards (purchase_declaration.py:131, route_policy.py:34, typed_market.py:713; I did not trace each of those to a flag) | 8: partly. 8.9 names `scenes/material_declaration.py` among `ground_here` callers; its `objects.here` line is not mentioned | `visible` lists loose things unfiltered (across a shut way) and its `on_ground` test (130) answers "state in LYING and no owner and same place", with no reach. Used by `blocked` (world.py:3760, every pick-up/drop step with a `_material_object`) |
| L49 | scenes/object_inspection.py:66 `_visible` | `objects.here + carried` | IE (world.py:3577) | 8: no | Unfiltered; trial |
| L50 | scenes/part_actions.py:407, :575, :598 (`material_inspection`, `ordinary_inspection_subject`) | `objects.here + carried` as the visible set for an inspection; 410 and 602 also `ground_here()` | 407: IE (line 363 returns None otherwise). 575/598 `ordinary_inspection_subject` is reached from `focused_inspection` (world.py:3646) in the non-agreement branch for every player once earlier guards pass; I did not trace how often | 8: partly. 8.9 names `scenes/part_actions.py` (two) as `ground_here` callers; the `objects.here` lines are not mentioned | Unfiltered `here`: a thing across a shut way can be the named inspection subject (575-578 returns `match.ref`) |
| L51 | scenes/physical_request.py:102 `_nearby` | `objects.here` + carried | IE (world.py:3581) | 8: no | Unfiltered; trial |
| L52 | scenes/placement_play.py:99 `_ordinary_subject` | `objects.here` things with `part` equal to the spot | PP (returns None when the registry entity is absent, placement_play.py:~104) | 8: no | Hand-rolled part rule like L27/L39; pilot |
| L53 | scenes/world.py:183-193 `lying_here`, `carried_things` | `objects.lying_unmarked(..., viewer=self)` + mercy lines; `objects.carried` for display | ALL | 8: yes, 8.9: "`lying_unmarked` reaches a request through the scene's `lying_here`, which two other narrator requests also read (scenes/world.py, near lines 499 and 525)" | Covered |


## 3. Ground items (a place's `ground` list: dicts `{"item": ..., "minute": ...}`)

| id | where | reads / writes | gate | section 8 | ANALYSIS |
|---|---|---|---|---|---|
| G1 | engine/inventory.py:413 `ground_items(state, now)` | Rewrites `state.ground` dropping entries with `now - g["minute"] >= ground_days*1440` (3 days); returns `Item`s (no position, no entry) | ALL | 8: yes, 8.6: "`inventory.ground_items`: an entry stays while keeps(entry, now); otherwise its days count from the later of its `minute` and a passed holds_until" | Covered for ageing. It returns bare `Item` objects, so a caller that wants an entry's `part`/`face` must read `state.ground` itself (8.9 says `ground_here` does) |
| G2 | engine/inventory.py:420 `leave_on_ground(state, item, now)` | Calls `ground_items` (prune) then appends `{"item", "minute"}` | ALL | 8: yes, 8.5: "`leave_on_ground(state, item, now, pos=none)` gains the position and writes its keys on the entry" | Covered for the mover. Every caller that does not pass a position writes an entry with no position (see section 4 "N") |
| G3 | engine/inventory.py:425 `pick_up(state, name, now)` | Prunes; `find(bag, name)` over ALL entries; removes the first entry whose `item.uid` matches | ALL; sole caller inventory_actions.py:480 | 8: yes, 8.7 ("`inv.pick_up` ... no longer called by it") | Covered. Left as today it takes an entry from either side of a shut way and removes it without `released` |
| G4 | scenes/inventory_actions.py:61-86 `to_pack` | `inv.add` into the pack; leftover goes `inv.leave_on_ground(state, leftover, minutes)` (80), `store.save_place`, a `left` row, `operation.transfer(... "left")` | ALL (about 40 call sites, listed in G15) | 8: no. Doc 72 line 726: "`to_pack` is not touched by B2"; 8.5 changes only the mover's own pack-to-ground pair | PUTS A THING ON THE GROUND WITH NO POSITION. Under 8.3 a no-position entry "counts as lying in the open place". A character standing inside a way a thing keeps shut, whose pack is full (a find, a purchase, a loot), leaves it in the open place, on the other side of the bar from themselves: `with_it` says they cannot see or take it |
| G5 | scenes/inventory_actions.py:88-92 `ground_here` | `inv.ground_items(load_place(...), minutes)` | ALL | 8: yes, 8.9 ("`ground_here(self): today's list, less each item for which gets_to(...) is false`") | Covered. Callers (all say "gets the list as the acting character can see it"): compound_routing.py:417 (COMPOUND_ROUTING flag), inference_frame.py:131 (SCOPED_JOURNEYS), material_declaration.py:100, part_actions.py:410 and :602, world.py:1425 `line_here`, :4555 `place_passage_request`, :4872 `interpret`, :6073 `reach_of`. 8.9 names compound_routing, inference_frame, material_declaration, part_actions (two) and world (two more). In world.py, 4555 and 4872 are the two request builders (8.9 gives them their own lines); 1425 and 6073 are the "two more" |
| G6 | scenes/inventory_actions.py:451-472 `on_drop` | `inv.take(pack)`, `inv.leave_on_ground(state, item, minutes)` (467), `operation.transfer`, `store.save_place`, console line "Left here: ... Items left behind vanish after N days." | ALL | 8: no in section 8 as a path (8.5 says "an ordinary `drop` by a character standing in the cellar leaves the thing at the cellar"); the move onto the mover is B5 (doc 72 4.6, ~1420-1486) | PUTS A THING ON THE GROUND WITH NO POSITION until B5 replaces it. Same open-place consequence as G4 |
| G7 | scenes/inventory_actions.py:475-497 `on_pick_up` (ground half) | `inv.pick_up`, `store.save_place`, `to_pack`, `narrate` | ALL | 8: yes, 8.7 | Covered |
| G8 | engine/pulse.py:896 (event kind `loot`) | `inventory.leave_on_ground(ps, loot.make_drop(...), t)` at a place the world event names, saves | ALL (world events, any place) | 8: no | Puts an item on the ground with no position; fine today (open place). A later barred place would make it lie outside the bar |
| G9 | engine/purchase_writes.py:205-226 `__init__` (overflow), :343 and :401 | Predicts the pack; for overflow loads the place, snapshots its JSON (`before_expected`), `inventory.leave_on_ground(at, overflow, minute)`, snapshots `expected`; the verifier reads `expected["json"]["ground"][-1]["item"]["quantity"]` | ALL (the verified purchase path) | 8: no | PUTS A THING ON THE GROUND WITH NO POSITION ("a purchase that does not fit"). The verifier compares the place's whole JSON and reads `ground[-1]`; if `leave_on_ground` adds keys when a position is given the snapshot still matches because both sides are produced by the same call, but a mover-shaped writer at the same spot would need to match both |
| G10 | scenes/road_actions.py:641 `stop_waits` | `inv.leave_on_ground(state, prize, minutes)`; `ledger.add("found", ...)` | ALL | 8: no | Puts a found item on the ground with no position |
| G11 | scenes/road_actions.py:65 `leave_road`, :630 | `self.world.remove_place(road["id"])`: a road stop is taken off the map | ALL | 8: no | REMOVES a place wholesale. Its `places` row (with `ground`), its object entities and any feature causes in it are not touched (`world/campaign.py:151` removes only the map entries). Stop ids are random (`roads.py:219`), so nothing reads them again; the stranded rows just stay. A part with a cause in a removed place is also stranded. No position issue |
| G12 | scenes/combat_scene.py:1625-1640 | After a win: each find goes `ws.to_pack(item)`; leftovers lie on the ground (via G4) | ALL | 8: no | See G4 |
| G13 | scenes/combat_scene.py:1685 `final_name` | Reads `load_place(...).ground` to find a find by uid | ALL | 8: no | Read only |
| G14 | scenes/combat_scene.py:1732-1739 | Rewrites `g["item"] = hit[1].model_dump()` for ground entries and `body["carried"]`, saves the place | ALL | 8: no | Rewrites only the `item` key of an entry; keys beside it (position) survive. No clearing issue |
| G15 | every `to_pack` caller | each leaves leftover goods via G4 | ALL | 8: no | All of them "put a thing on the ground with no position" when the pack is full: scenes/combat_scene.py:1636, dungeon_actions.py:183, field_actions.py:872 and :1183, guild_actions.py:762, inventory_actions.py:325, :413, :1114, :1177-1180, :1214, :1274, :1337, law_actions.py:184 and :191, mentor_actions.py:705, :722, :727, part_actions.py:933, passive_hooks.py:290 and :316, property_actions.py:175, shop_actions.py:354, :361, :412, work_actions.py:371, engine/events.py:797 (a relic) |
| G16 | engine/magic_sense.py:59 | `inventory.ground_items(place, now)`; lists "the {item} on the ground" when it carries magic | ALL (magic sense, when used) | 8: no | LISTS a ground item without the reach rule: it calls `ground_items` directly, not `ground_here`, so the design's filter does not reach it. A magic item across a shut way would be named |
| G17 | scenes/work_actions.py:182 | `inv.ground_items(...)` then `inv.find` to decide whether a pick-up of a carcass part is a harvest | ALL | 8: no | Unfiltered read; only decides the step's kind. Minor |
| G18 | scenes/world.py:499, :525, :4555 (and the `marks` list passed with them) | `lying_here()` (L53) plus `site.marks` / `marks` into the narrator request; 4555 adds `ground_here()` labels | ALL | 8: yes for the lists (8.9 first table, `ground_lines`); no for the marks | See L3: the place's `marks` are handed to the narrator whole |
| G19 | scenes/world.py:4872 `interpret` | `[inv.label(i) for i in self.ground_here()] + self.lying_here()` into the reader's request | ALL | 8: yes, 8.9 ("the reader's (near line 4872)") | Covered |
| G20 | scenes/world.py:6066 `reach_of` (:6073) | `ground_here()` labels into `reach.within(...)`: what a townsperson "can lay hands on" | ALL | 8: yes by name (8.9 "scenes/world.py (two more)") | Intended per 8.9, but note the list is filtered from the ACTING character's side while the sentence is about the NPC |
| G21 | scenes/world.py:1397-1425 `line_here` ("present") | `ground_here()` labels, checks whether a line names something lying here | ALL | 8: yes by name (same sentence) | Covered; a name across a shut way would no longer count as "present" |
| G22 | scenes/compound_routing.py:417 | `[inventory.label(it) for it in ws.ground_here()]` into the router's context | COMPOUND_ROUTING (scenes/compound_turn.py:21) | 8: yes, 8.9 names the file | Covered |
| G23 | storage/campaign.py:72 (`PlaceState.ground`), :1125 `load_place`, :1130 `save_place` | The schema: `ground: list[dict]` ("{"item": ..., "minute": ...}"); whole-row save | ALL | 8: yes, 8.2: "Four keys, written on a loose thing's `data` and on a ground entry (a dict of the place's `ground` list)" | Covered. No migration is needed (owner: no past-save compatibility); `storage/migrations.py` never touches `ground` (grep) |
| G24 | engine/events.py:797 `_grant` (relic) | `ws.to_pack(item)` | ALL | 8: no | See G4/G15 |
| G25 | storage/campaign.py:509-545 `save_entity`, `delete_entity`, `find_entities`, `next_object_incarnation` | The entity store: every write of a loose thing goes through `save_entity`; `delete_entity` (final things, `objects.change`), `find_entities(kind="object", ...)` | ALL | 8: partly: 8.2 uses `store.next_object_incarnation()` as the `placed` counter; the others are not mentioned | `next_object_incarnation` (520-528) raises `RuntimeError` outside an open transaction, so any path that calls the mover outside an operation must run inside an open operation; 8.5 says so (`make`'s own `store.transaction()` at objects.py:102 is entered only under CP). `find_entities` with no `kind` (scenes/lodging_agreement.py:22) can return objects; LA only |

## 4. The three groups the task asks for

Left exactly as the code is today, and a thing it touches has a position and keeps a part barred, or a way is kept shut between
  the actor and the thing.

### M: moves, changes or removes a thing WITHOUT clearing `placed` and `holds_until` and without `released`

(Only reachable once a thing can keep a part, i.e. 4b, or in tests, because 4a calls `place` only from tests.)

- L19 engine/act.py:1326-1331 (`moved` branch of `apply`): writes `part` and `touched`, leaves `face`, `placed`, `holds_until`;
  no `released`. Section 8.6 covers it with two extra lines.
- L18, L20 engine/act.py:1292 and :1333-1335: go through `objects.change`, which (with 8.4's edit) clears the two keys; no
  `released` until 8.6's three calls are added. Covered.
- L31 engine/markers.py:196-204 (MK off) and L36 engine/physical_placement.py:394-396 (CP): write `data["part"]` after
  `displace` and leave the two keys. Section 8.4 names both as accepted gaps.
- L41 scenes/contract_physical.py:328 and :359 `entities.transition` and L42 scenes/contract_ruling.py:195 (CP): set a state
  with no clearing. Named in 8.4.
- L41/L42 verifiers (contract_physical.py:316-330, contract_ruling.py:186-199): NOT named. They re-derive what
  `objects.take`/`drop`/`change` write; once 8.5/8.4 change those three functions the pilot's verifier would reject its own
  operation for a thing with a `part` or with the two keys.
- L44 scenes/inventory_actions.py:412 (`objects.change(... "gone")` of a loose good) and G3 engine/inventory.py:425 `pick_up`:
  remove a thing without `released`. Both go away from the ordinary pick-up in 8.7; `take_object` stays for the trial path.
- L47 scenes/lodging_agreement.py:334 (LA): `change(gone, "faded")` with no `released`; reached only after a kept state has run
  out.
- G11 scenes/road_actions.py:65, :630: removes a place wholesale; strands its ground entries, objects and any cause on its parts
  (random stop ids: unreachable). Not mentioned.
- L14 `objects.trim` (engine/objects.py:307): deletes unkept things; with 8.6's edit it skips things that keep a state.

### S: lists or hands over a thing the character should not be able to see or take from their side

Because `objects.here` and `inventory.ground_items` take no viewer, every direct caller sees both sides of a shut way. Section
  8.9 gates only `within_reach`, `lying_unmarked`, `ground_here`/`ground_lines`, `targets_for` and the pick-up.

Paths that run for every player and are not mentioned in section 8:
- S1 L16 engine/act.py:935 `kit_held` and L17 :1061 `_to_make`: a kit good lying across a shut way counts as "to hand" and as
  "already lying here, make nothing".
- S2 L3/L38/G18: the place's `marks` list. `ruling.py:306` adds a made thing's words to `place.marks`; `world.py:499`, `:525`,
  `:4555` hand `marks` to the narrator whole. `objects.take` and `change(gone)` unmark; `displace`, the mover's lying-to-lying
  and hand-to-lying pairs do not. A thing the mover places behind a shut way keeps its words in the marks and is told to the
  narrator on the wrong side. `lying_unmarked` (L4) skips exactly these things, so 8.9's filter does not reach them.
- S3 G16 engine/magic_sense.py:59: names a magic item on the ground from `ground_items`, no reach rule.
- S4 L23 engine/battlefield_builder.py:123-129: a "cover" thing at a part tags the part's terrain regardless of side.
- S5 G17 scenes/work_actions.py:182: unfiltered `ground_items` decides harvest vs pick-up.
- S6 L50 scenes/part_actions.py:575/598 (`ordinary_inspection_subject`, every player once the pointer test passes): picks a
  loose thing as the inspection subject from unfiltered `here`.
- S7 L22 engine/act.py:624-625: a ruling may `move` a thing to any part, including across a shut way, with no reach test.
- S8 L44 scenes/inventory_actions.py:402 `take_object`: lists/hands over from either side; kept for the trial path after 8.7.

Paths in switched-off pilots, not mentioned in section 8: L28 improv_material.py:41-45, L35 owned_act.py:40-46, L29/L30/L32
  markers.py, L33 object_work.py:28 (LA), L48 material_declaration.py:97 (partly IE), L49 object_inspection.py:66, L51
  physical_request.py:102, L27 folio_seal.py:122, L39 world_improv.py:213 and L52 placement_play.py:99 (these last three use
  `data["part"]==spot`, a hand-made reach rule that conflicts with 8.3 once every set-down writes a part).

### N: puts a thing on the ground with no position (reads as "the open place")

All run for every player. None is mentioned in section 8 except the mover's own pair.
- G4 scenes/inventory_actions.py:80 `to_pack` leftover (and its ~40 callers, G15, G12, G24).
- G6 scenes/inventory_actions.py:467 `on_drop` (replaced by the mover in B5, doc 72 4.6).
- G8 engine/pulse.py:896 (loot events).
- G9 engine/purchase_writes.py:224 (purchase overflow).
- G10 scenes/road_actions.py:641 (road finds).
- L1/L38 engine/objects.py:101 / engine/ruling.py:308 make a loose thing at a part with `part` only (no face, placed).

Consequence per 8.3 `with_it`: a character inside a way a thing keeps shut (me inside D) and a no-position thing (outside D):
  `me != it`, so they cannot see or take what their own full pack just left, until the bar ends.

## 5. Adjacent lists in the same place state (not things, not in the design's keys)

| id | where | what | gate | 8 |
|---|---|---|---|---|
| A1 | storage/campaign.py:73 `carcasses`; scenes/work_actions.py:340-381 | skinning reads and clears `state.carcasses` and `to_pack`s the yield | ALL | no |
| A2 | storage/campaign.py:78 `bodies`; engine/field.py:57, scenes/field_actions.py:764-822, scenes/arc_actions.py:109, quarry.py:219 | the fallen with a `carried` label | ALL | no; not a thing in the design's sense |
| A3 | storage/campaign.py:75 `hidden`; scenes/law_actions.py:55-100 `holder_record`, `find_loot` | story objects stolen from a place or person; `taken` flag | ALL | no |
| A4 | engine/inventory.py `stash`, scenes world.py `show_inventory`, ui/console.py | the item box and carried things display | ALL | no; carried or stored, not lying |

These four can be "taken from a place" but carry no `part`/`face` and are outside the design's two records. I list them so a
  reader does not look for them again.

## 6. Counts, drops and what I did not get to

Counts (rows as numbered above): loose things L1-L53 = 53 rows (L1-L15 objects.py, L16-L40 engine, L41-L53 scenes); ground
  G1-G25 = 25 rows; total 78 paths. Adjacent A1-A4 = 4 more, not counted as paths.

Section 8 mentions (8: yes, including "in part"), 35 rows: L4, L6, L8, L11, L12, L13, L14, L18, L19, L20, L21, L23 (part), L31,
  L36 (part), L37, L41 (part), L42 (part), L43, L44, L46, L48 (part), L50 (part), L53; G1, G2, G3, G5, G7, G18 (lists only),
  G19, G20, G21, G22, G23, G25 (part).
Section 8 does not mention (8: no), 43 rows: L1, L2, L3, L5, L7, L9, L10, L15, L16, L17, L22, L24-L30, L32-L35, L38, L39, L40,
  L45, L47, L49, L51, L52; G4, G6, G8-G17, G24.
Of the 43, in switched-off pilots or trials (18): L2, L5, L24-L30, L32, L33, L35, L39, L40, L47, L49, L51, L52. (The verifier
  detail of L36, L41 and L42 is a further unmentioned point inside rows that section 8 does mention.)

Dropped (could not confirm in code): 3.
1. A claim that two ground entries could share an `item.uid` and make `holding.position(..."ground", id)` ambiguous.
  `leave_on_ground` (inventory.py:420-422) appends without merging and `pick_up` removes the first match, but I could not show a
  path that leaves the same uid twice at once.
2. A claim that `scenes/party_actions.py:1020` reads things: it calls `objects.same_thing` on part names only; not a thing path.
3. A claim of exactly which flag gates `engine/deed_marks.py` entries and `scenes/purchase_declaration.py:131`; kept as rows
  (L24, L48) with "not traced to the flag".

Not done / not traced:
- I did not trace each trial flag to every scene entry (purchase_declaration, spoken_commitment, route_policy, typed_market
  guards that call `material_declaration.current`).
- How often `ordinary_inspection_subject` (L50) is reached for an ordinary player's line.
- I did not read doc 72 sections other than 8 in full; where I cite 4.6 or ~1085 it is from grep hits and a short read of those
  lines.
- I did not read the `bodies`, `carcasses` or `hidden` handlers beyond the lines cited.
- Nothing in tools/ or tools/sim, and nothing was run.
