# FC_Q2: fact check of docs/design/72_engine_plan.md, sections 2, 3.6, 3.7, 3.8, 3.9, 6, 10, 11

Tree read: C:/Users/tstil/.codex/worktrees/meravia-trial-62/dnd_ai (codex/trial-62). Nothing run but read-only greps and a Python file scan.
Paths below are relative to that tree. Items dropped as not confirmable: 3 (see NOT CHECKABLE rows).

## 1. Section 3.6 "Today" (on_drop, scenes/inventory_actions.py:451-473)

| section | claim | verdict | evidence |
|---|---|---|---|
| 3.6 | on_drop is 23 lines, `words = intent.item or text` | RIGHT | inventory_actions.py:451-473 (23 lines) |
| 3.6 step 1 | If the pack has no match and a key item matches: refuse "<Name> is a key item. You can't drop it." (refuse_key) | RIGHT | on_drop :452; refuse_key :143-151 (`inv.find(pack)` returns False if found; else `find_key`; text `{cap_first(name)} is a {'quest' if kind=='quest' else 'key'} item. You can't drop it.`). Goes through self.refuse, which also writes a `refused` row (world.py:2867) |
| 3.6 step 1 (order) | Key check is step 1, before the material path and before the hand | RIGHT | :452 before :454 and :457. Consequence: today the key refusal also beats a thing in hand (see "not in table" 3) |
| 3.6 step 2 | `_material_object` path drops that thing in hand, behind a switch that ships off | RIGHT | :454-456; set only at material_declaration.py:219 and object_inspection.py:331, reached via `config.INVESTIGATION_EVIDENCE` (world.py:3576) = env DND_INVESTIGATION_EVIDENCE=="1", off (config.py:23). Detail the doc omits: drop_object uses `intent.item` (not `or text`), and if the ref is not in hand it returns False and on_drop still returns with no refusal and no narration |
| 3.6 step 3 | carried_named then drop_object: objects.drop; operation.transfer(out); a `left` row with facts; narrate; no engine line | RIGHT | :457-458, drop_object :437-449 (objects.drop :445, transfer :446, `ledger.add("left", {"what"}, ref=, say=)` :447, narrate :448). The row has no `of` |
| 3.6 step 4 | item = inv.take(pack, words, max(1, intent.count)) | RIGHT | :460 |
| 3.6 step 5 | no item and a thing in hand matches loosely (objects.find): set down as in 3 | RIGHT | :461; drop_object tries carried_named then objects.find(carried, words) (:441-442), objects.find needs score>=3 (objects.py:226-237) |
| 3.6 step 6 | still nothing: refuse "You aren't carrying that." | RIGHT | :463-465 |
| 3.6 step 7 order | leave on ground; transfer(out); salvage; save place and player; ledger; narrate; no row | RIGHT for the drop itself | :466-473 in exactly that order |
| 3.6 step 7 | "No row" | CLOSE | The drop writes none, but `self.salvage(item)` (passive_hooks.py:285-291), with the salvager perk, calls to_pack (a `gained` row, transfer "in", and if the pack is full a `left` row, a note, a place write) and prints console.ledger "Salvaged: 1 <material>." BEFORE the "Left here" line. The seven steps do not say so |
| 3.6 step 7 ledger words | "Left here: <label>. Items left behind vanish after <N> days." | RIGHT | :472, N = R['ground_days'] |
| 3.6 step 7 narrate | "The player sets down <label> and leaves it here." | RIGHT | :473 |
| 3.6 | operation.transfer called | RIGHT | step 3 (drop_object :446) and step 7 (:468) |
| 3.6 | what the seven steps leave out | CLOSE | (a) salvage's rows, ledger line and extra place write (above). (b) Step 1 and step 6 refusals each write a `refused` row, a note, a refusals-log entry and decide whether the rest of the line stops (world.py:2858-2876). (c) Step 2 can end silently. (d) Stale-state quirk: `state` is loaded at :466 before salvage, and salvage's to_pack may load, change and save the place itself (inventory_actions.py:79-81) for a full pack; on_drop's `save_place(state)` at :470 then overwrites it, so an overflowed salvage unit is lost from the ground today. No save, hook or branch is missing otherwise |

## 2. Section 3.6 "After" and the table of differences: nine inputs walked by hand

Assumptions: reader gave the item words shown; count 1 unless said; no `_material_object`; a single acting character. "after" uses bind/resolve/move exactly as written in 3.2, 3.4, 3.5.

| case | today | after | in the table of differences? |
|---|---|---|---|
| (a) torch in pack, "drop the torch" | refuse_key: pack matches, no refusal. carried_named none. take 1 torch from the stack. Place gets torch, transfer out, console.ledger "Left here: torch. Items left behind vanish after N days.", narrate "The player sets down torch and leaves it here." Saved: pack stack minus 1, place ground +1. No ledger row | bind finds the pack torch (own {torch} is inside the asked words, full match). move pack->ground: same take, same place save, transfer out, `left` row {what: torch} of=actor item=uid, line "Left here: torch. ..." shown first, narrate same sentence. Same pack and ground | Yes: rows 1 and 3 (row 3 only). Row 1 shows no change in a single step (today's ledger line also precedes this step's narrate; see CLOSE in section 6 below) |
| (b) three torches (stack), "drop two torches" | If item is "torch" with count 2: 2 dropped, ledger "Left here: torch x2. ...", pack stack left with 1. If the reader's item is "torches" (or "two torches"): inv.find strips trailing s -> "torche" is not inside "torch" -> no pack match, no key, no hand -> refusal "You aren't carrying that.", nothing saved but a `refused` row | item "torch" count 2: same as today plus the `left` row (row 3). Item "torches": stem gives torch, so 2 are dropped with "Left here: torch x2." and the `left` row | Item "torch": rows 3 (and row 1 in multi-step lines). Item "torches": row 5 (the doc's row says "drop the torches" = refused; true only when the reader's item keeps the plural) |
| (c) rope ladder in hand, rope in pack, "drop the rope ladder" | refuse_key: pack rope matches (word "rope"), no refusal. carried_named: objects.find over hand gives the ladder, and its words contain the asked words -> drop_object: objects.drop, transfer out, `left` row {what: rope ladder} ref (no `of`), narrate "The player sets down rope ladder and leaves it here." No engine line | Ladder: own {rope,ladder} all said -> full, size 2; pack rope: full, size 1; ladder wins. move hand->lying: objects.drop, transfer, `left` row (now with of=actor), line "Left lying here: rope ladder." shown, same narrate | Yes: row 2 (new line). The new `of` on the row is not in the table (see "not in table" 6) |
| (d) same, "drop the rope" | carried_named: objects.find gives the ladder (score 3 from "rope") and {rope} is within {rope, ladder} -> the LADDER is set down, as (c) today | Ladder not full (name has "ladder", unsaid) rank (0,0,1); pack rope full (1,1,1) -> pack rope wins. move pack->ground: rope taken from pack, ground +1, `left` row, line "Left here: rope. Items left behind vanish after N days.", narrate "The player sets down rope and leaves it here." | Yes: row 4 (plus row 3, and row 1 only in multi-step lines) |
| (e) nothing matching, "drop the lantern" | refuse_key: no pack match, find_key none -> False. no hand. take None. drop_object False. refuse "You aren't carrying that." (`refused` row, note) | bind none -> refuse "You aren't carrying that." Same | n/a: no difference |
| (f) key item "amulet of passage", no pack match, "drop the amulet" | find_key matches (amulet is inside the key name) -> refuse "Amulet of passage is a key item. You can't drop it." (kind quest: "quest item") | key ref: own {amulet, passage} not all said, shared {amulet} -> best (only) match, store key -> same refusal words, nothing moved | n/a: no difference (row 6 is the neighbouring case) |
| (g) key "letter", pack "sealed letter", "drop the letter" | refuse_key: inv.find finds the sealed letter -> no refusal. Sealed letter dropped from the pack, "Left here: sealed letter. ..." | pack sealed letter rank (0,0,1); key letter full (1,1,1) -> key wins -> refuse "Letter is a quest item. You can't drop it." (or "key") | Yes: row 6 |
| (h) thing in hand only, reader item "", line used. Two sub-cases | (h1) text "drop it": words {drop, it}. refuse_key: inv.find counts any word found inside any pack item text ("it" and "drop" are not removed by find's own stop list; a pack item holding "it" inside a word would be dropped, else none). carried_named: objects._words removes "it" -> {drop}, which is not a name word -> None. take None; drop_object None. Refuse "You aren't carrying that." (h2) text "drop the bucket" (bucket in hand): carried_named fails, because {drop, bucket} is not inside {bucket}; inv.take on the whole line runs next and can match a pack item by a stray short word ("i", "by"); if none, step 5 drops the bucket via objects.find | (h1) "drop it": words {drop}; no match anywhere -> refuse "You aren't carrying that." (same). (h2) hand bucket: own {bucket} inside asked {drop,bucket} -> full, so it wins over any pack item sharing only a stray word; hand->lying drop, line "Left lying here: bucket.", narrate same sentence | (h1) n/a no difference. (h2) the bucket is set down in both unless a pack item matched a stray word today (then today the PACK item is dropped); that is not in the table. Row 2 for the new line |
| (i) perk that salvages | After the take and ground write: salvage -> to_pack(raw material) writes a `gained` row, transfer in; console.ledger "Salvaged: 1 <material>." is printed; THEN "Left here: ..." printed; one save_place (stale state, see CLOSE 3.6) and one save_player; narrate | move first: pack->ground, saves place and player, `left` row, "Left here: ..." shown first; then salvage: `gained` row, transfer in, "Salvaged: ..." printed second; then a second save_player; narrate | Not in the table. Order of the two ledger lines is reversed; the place now keeps an overflowed salvage unit; a `left` row now sits before the `gained` row. Rows 1 and 3 cover only the Left-here line and its row |

## 3. Differences found that are NOT in the table of six

1. Perk order (case i): today "Salvaged: ..." prints before "Left here: ..."; after it prints after. Today's stale-state overwrite of the place when the salvage overflows (inventory_actions.py:466 vs :470, :79-81) is gone, so the ground then keeps the unit. Row order in the turn's record changes too (`left` before `gained`).
2. Matching of short words inside names: today inv.find counts any asked word found inside the item's text (engine/inventory.py:248-253, substring, any length); resolve needs a whole word, or 4+ letters inside a word. So "drop the axe" with a pack "battleaxe", "bow" with "crossbow", "pot", "gem" and similar stop matching (refusal "You aren't carrying that."). 3.2 names the floor for "i" and "iron" but 3.6's table does not.
3. A key item now loses to a hand thing or a pack thing that is the better match, and today it beat a hand thing: today refuse_key (step 1) runs before carried_named, so a key item that matches while no pack item does refuses the drop even when a thing in hand is named in full. After, the hand thing wins and is dropped. Row 6 says only "refused when the pack has no match at all" and states one direction.
4. How a key item is matched changes: find_key (inventory_actions.py:134-141) counts any asked word (trailing s cut) found inside the key's name by plain substring (any length); resolve needs a word or 4+ letters. "drop the key" with a key item "keystone" refuses today and, after, falls to "You aren't carrying that.". The other direction also happens: words in SMALL ("it", "up", ...) never count.
5. Pack against pack: today the first best score wins (inv.find, strict >); after, a full-name match wins over a partial one. Pack "iron sword" before "sword", "drop the sword": today the iron sword, after the plain sword. Row 4 covers hand against pack only.
6. The `left` row of a thing set down from the hand gains `of=actor` (today it has none: drop_object's ledger.add has no `of`). Visible in the record and to any reader filtering by actor.
7. Order of the material path: today refuse_key runs first, then `_material_object`; after, `_material_object` runs first and no key check is made. Only reachable with INVESTIGATION_EVIDENCE on (off), so no live player sees it today.
8. Matching of a thing in hand: objects.find also counts words of the thing's description (`data["what"]`) and a score of 3 can be reached from three description words (objects.py:233-237); after, hand refs have `extra` = "" so only name words count. Also `_words` cuts a final s from words over 3 letters; stem differs ("moss", "glass", "leaves").
9. Row 1's "Today" wording (see section 6 below): the Left-here line does not follow "whatever the step narrated first" in on_drop.
10. Two saves on a perk drop (after) against one (today): not player-visible; listed for completeness.

## 4. Section 3.7

| claim | verdict | evidence |
|---|---|---|
| store: line "Stored: <label>. Item box <used>/<cap>." | RIGHT | inventory_actions.py:1100 (`len(self.player.stash)/self.stash_cap()`) |
| store: refused "There's no item box here." when ws.can_store() false | RIGHT | :1088-1089 (after refuse_key at :1086, whose words are "<Name> is a key item. You can't store it."; the table lists `among` pack, key but not that refusal) |
| store: full box keeps the rest in the pack, with a note | RIGHT | :1095-1098: note "The item box is full, so you keep <label> in your pack."; the pack is given `pack_slots()+1` room |
| store: count 0 means all (`intent.count or 99`) | RIGHT | :1091 `max(1, intent.count or 99)`. Default count is 1 (llm/contracts.py:480), so 99 only when the reader gives 0 |
| store: refusal "You aren't carrying that." | not in the table | :1093 |
| retrieve: line "Took from the item box: <label>." | RIGHT | :1116 |
| retrieve: already in the pack and not in the box -> "<Label> is already in your pack." and nothing moves | CLOSE | :1103-1106. Only when `intent.item` is non-blank; it is a console.note (not self.refuse: no `refused` row), text is `cap_first(inv.label(held)) + " is already in your pack."` |
| retrieve: other refusals not in the table | note | "There's no item box here." :1108; "That isn't in your item box." :1112; to_pack overflow note |
| pick_up: three moves ground->pack, lying->hand, lying->pack for a good | RIGHT | on_pick_up :475-498: inv.pick_up then to_pack (:495-498); take_object hand branch (:417-428) and goods branch (:410-416) |
| pick_up: lying->pack when inv.is_good(name) is in inv.GOODS | RIGHT | take_object :410-411 |
| pick_up: order | note | `_material_object` first; the ground is tried first, then the coin refusal, then take_object, then none_here, then scenery |
| pick_up: coin word with nothing found refused with the purse's sum | RIGHT | :481-483: "There's no coin lying here. Any worth taking is already in your purse (<fmt>)." |
| pick_up: one of the game's goods with none lying here refused by told.say("none_here") | CLOSE | :486-489 uses `inv.is_good(intent.item or "")` and that also returns "material:<id>" for a raw material (inventory.py:141-144); good_name handles it. So it is goods and raw materials. Text comes from data/rules/told.yaml:66, three variants |
| pick_up: a full pack leaves the rest on the ground (put_in_pack) | RIGHT | to_pack :79-82 |
| pick_up: "Its last branch narrates the taking of a bit of scenery and keeps nothing" | CLOSE | That is the last of the nothing-found branches (:491-494, text wp.SCENERY_PICKUP, world_prompts.py:128). The last branch of the handler is the ground->pack success (:495-498). Also not in the table: take_object's own refusals/narrations (a "physical_item" refusal :406-409, "too heavy" and "hands full" narrate :420-424 with a failed mark) |

## 5. Section 3.8 homes

| home | verdict | evidence |
|---|---|---|
| person record: gone, away_until, mood and its end, concern, looks_away_until | RIGHT | npc/models.py class NPC (:108): concern :126, mood :132, gone :141, away_until :143, looks_away_until :144, mood_until :136 |
| registry entity: state, since, deadline, tags | RIGHT | core/models.py:321-340 (`state`, `since`, `deadline`, `tags: dict[str,int]`) |
| character record: heat, standing, room and its end, field powers | RIGHT | storage/campaign.py PlayerState (:86): room :93, room_until :94, field :125, heat :126, standing :127 |
| place record: locks | RIGHT | storage/campaign.py PlaceState (:63): locks :77 |
| place record: the "now" states of its parts | CLOSE | Not on the place's record. A part is a registry entity (engine/features.py:5) and its "now" states are `e.data["now"]` (features.py:197, 230-235). They are read through the registry, not PlaceState |
| the world's effect rows | RIGHT | the `effects` table: storage/worldtables.py:35, worldrow.py:38 |
| a fight's effect rows, matched by the fight's id rules | RIGHT | engine/effects.py ActiveEffect :49, `_id_of` :126, `placed_by` :130 |
| "listed in doc 70's survey S04" | NOT CHECKABLE | doc 70 not read |

## 6. Section 3.9

| claim | verdict | evidence |
|---|---|---|
| count of the nine patterns outside tools/ (and outside engine/holding.py) = 56 | RIGHT | What I ran: a Python read-only scan of every .py file in the worktree outside .git and tools/ (engine/holding.py does not exist here), counting occurrences of the nine strings per line. Totals: inv.find( 23, inventory.find( 4, inv.take( 8, inventory.take( 1, equipment.find( 4, objects.find( 4, .find_key( 5, .carried_named( 4, .ware_asked( 3 = 56 occurrences on 52 lines; none in a comment. 37 of them are in scenes/inventory_actions.py, 5 in scenes/world.py. (Counted by occurrence; by line it is 52) |
| actor_632_test pins a count of `self.player` | RIGHT | tools/sim/actor_632_test.py:213-218: `LEFT = {"scenes": 792, "services": 61}`, regex `\bself\.player\b`, asserts found <= LEFT and, second check, found == LEFT |

## 7. Section 2 tables

| row/cell | claim | verdict | evidence |
|---|---|---|---|
| 1 | prepare_step is "the read-only step before each operation" | CLOSE | scenes/world.py:2198-2237. The call is made with the write fence armed (:2253 comment "reads only") but its own docstring :2199-2200 says some prepares are "an operation of their own" (prepare_talk's walk and hand-in), so not all are read-only; also a step can return True without calling any prepare |
| 2 | two lists exist: reader's request and an improvised act's targets | RIGHT | scenes/world_prompts.py:79; engine/targets.py:66 |
| 2 | 56 finder calls | RIGHT | see section 6 |
| 3 | purse.move, to_pack, move_lots exist | RIGHT | engine/purse.py:130; inventory_actions.py:61; engine/inventory.py:320 |
| 3 | tools/purity.py has a write-path rule for a fight's effects | RIGHT | tools/purity.py:42, :475 |
| 4 | ledger.add; console.action_result (c138); the stood lines of failures.yaml | RIGHT | engine/ledger.py:87; ui/console.py:480 (docstring "(c138)"); data/rules/failures.yaml `stood:` (24 kinds) |
| 5 | registry of entities; a fight's effect rows | RIGHT | engine/entities.py exists; engine/effects.py ActiveEffect |
| 6 | prepare_step, engine/asked.py, on_<kind> | RIGHT | engine/asked.py exists (read, ask, commit; model calls outside the transaction) |
| 7 | the actor context; ws.player_of | RIGHT | engine/actor.py (ActorContext, current() :405); world.py:230 |
| 7 | actor_632_test pins self.player | RIGHT | see section 6 |
| list table: people here: reader by id, act by code | RIGHT | world.py:4812-4825 (people tuples of id, label, desc); targets.py:76-85 (p#, c#) |
| list table: places by id (reader), roads by code (act) | RIGHT | world.py:4859-4871 (shown_places pid); targets.py:99-107 |
| list table: pack, key items, ground, item box by name only; pack and box only when about them or short | RIGHT | world.py:4845-4851 (cand.catalogue for pack and stash); key names always listed :4885 (`[k.name ...]`); ground = ground_here + lying_here :4883 |
| list table: wares, abilities with an id; board by number; recipes by name | RIGHT | world.py:4838-4840 (wares `w.id: name`; abilities `a.id: name`); board :4891 (`b['n']`); recipes by name :4843 |
| list table: loose things lying here by name only, only those the place's marks do not tell | RIGHT | world.py:183-188 lying_here -> objects.lying_unmarked (also adds fallen creatures) |
| list table: things in a hand: reader no (two trial readers show them) | RIGHT | the standard reader (interpret, world.py:4807) passes no carried things. Two trial/draft readers do: scenes/deed_first.py:95, scenes/inference_frame.py:130 |
| list table: parts of the place: reader some among places; act yes by code | RIGHT | features.candidates added to places (world.py:4812); targets.py:86-92 |
| list table: situations: reader no; act yes | RIGHT | targets.py:108-122; no situation in interpret_request's arguments |
| list table: act shows the pack as words (first twelve) with no code; abilities as words, no code | RIGHT | engine/act.py:78-79 (`c.inventory[:12]`, `c.actives[:12]`), line 89; targets_for has no pack or ability rows |
| list table: things in a hand yes by code (act) | RIGHT | targets.py:93-98 (`carried by you`) |
| not in the table | note | targets_for also lists companions (c#) with the character, and the reader also lists people elsewhere and companions |

## 8. Section 6

| claim | verdict | evidence |
|---|---|---|
| c209's switch ships on | RIGHT | config.py:3 `ACTION_CONTRACT_DISCOVERY = env != "0"` |
| it matters only inside a campaign marked by c208's pilot | RIGHT | storage/campaign.py:388-396: stored and read only when `fresh and ACTION_CONTRACT_PILOT`; `store.contract_discovery` defaults False (:315), set only if `store.contract_pilot`; sole reader scenes/contract_turn.py:100 |
| storage/material_writes.py is used by a road stop's write check for every player | CLOSE | It is opened in scenes/world.py:1761 `material_writes.observe(self.store, watching or watch_aid or contract is not None)`. `watch_aid` is road_aid_writes.watches (engine/road_aid_writes.py:17-24, header "(c210)"): true for action:go, command:goroad/maproad/goto/mapgo, act:waiting, a tail with a walk due, a line with a fork question, and an action while a road aid is held. Not gated on any pilot, so on for every player. It is a "road aid" check, not only a "road stop". It also serves the contract pilot (`contract`) and purchase authority (`watching`, which is off: data/rules/inventory.yaml:14 false) |
| both trees add save version 21 | RIGHT | this tree storage/migrations.py:394 `(21, "...input outcomes", _v21_input_outcomes)  # (c138)`; play/faults:storage/migrations.py:424 `(21, "...posting_title", ...) # (f867)` (git show of the branch tip; the play/faults working copy has uncommitted edits to this file I did not read) |
| "eight blocks of trial branches in front of prepare_step" | RIGHT | world.py:2201-2237: road_option, _deed_first, LOCAL_JOURNEY, _compound, declaration/placement choice, support/physical/material, work_bargain/agreement, purchase authority = 8 early blocks |
| "about twenty in front of the handler" | NOT CHECKABLE | not counted (run_step) |
| order [counted: S02]; [read: T5] | NOT CHECKABLE | docs 70/71 not read |

## 9. Sections 10 and 11

| claim | verdict | evidence |
|---|---|---|
| 10: stood lines are "six story sentences each, in 'You ...' form" | CLOSE | data/rules/failures.yaml: 24 lists, six lines each (RIGHT), but only 81 of 144 begin "You". `arrived` has none ("{who}, {what}, is here ..."), `happened` 1 of 6, `ended` 1, `refused` 1, `failed` 1. stood_any has 6 lines, 4 with "You" |
| 10: a false return from prepare_step stops the rest of the line | RIGHT | execute_deed :2190-2191 returns False; turn loop :2758-2761 `if not stood: break`; first step :2749-2753 (a stood walk or hand-in aside) |
| 10: a later step starts behind the line's passage (owe_place) | RIGHT | hold() world.py:1912-1913 (when `self.collecting and self.pending`); release :1944-1949 |
| 10: about 30 call sites of to_pack | RIGHT | 28 `.to_pack(` call sites outside tools/ (9 in inventory_actions.py) |
| 10 row 1 etc. (what changed) | NOT CHECKABLE | about the prior draft |
| 11: `result_dropped` "Left here: {what}. Items left behind vanish after {days} days." is today's | RIGHT | inventory_actions.py:472 |
| 11: `result_stored` "Stored: {what}. Item box {used}/{cap}." | RIGHT | :1100 |
| 11: `result_retrieved` "Took from the item box: {what}." | RIGHT | :1116 |
| 11: the three new lines are new (nothing printed today for a hand drop, a hand take, a ground take) | RIGHT | drop_object, take_object (:426-428) and on_pick_up print no console.ledger line |
| 3.6 row 1 text: "A pack item dropped prints 'Left here: ...' after whatever the step narrated first" | CLOSE | In on_drop itself the ledger line comes before the step's own narrate (:472-473). Today it comes after prose only in a line of several steps, where a later step's held lines wait behind the line's one passage (world.py:1912, 1944-1949). The row should say "in a line of several steps, after the line's passage; after the change, before it" |
| 3.6 row 2, 3 | RIGHT | drop_object prints no line (:437-449); step 7 writes no row |
| 3.6 row 4, 5 | RIGHT | case (d); case (b) with the plural as the item (and "(f) rstrip": inv.find uses rstrip("s"), which cuts every trailing s, not only a final one: engine/inventory.py:248; 3.2's wording "strips only a final s" is CLOSE) |
| 3.6 row 6 | CLOSE | see differences 3 and 4 |

## 10. WRONG and CLOSE, and what the document should say

No claim is flatly WRONG. CLOSE items:
1. 3.6 "Today" step 7 "No row": add that salvage (perk) writes a `gained` row, transfers in, and prints "Salvaged: 1 <material>." before "Left here".
2. 3.6 row 1 Today: the line follows another step's prose only in a multi-step line; in one step it precedes this step's own narrate.
3. 3.6 row 6: also say that today a key item refuses even over a thing in hand, and that key matching is by substring of any length (differences 3, 4).
4. 3.6 row 5: true only when the reader's item keeps the plural.
5. 3.7 retrieve: the "already in your pack" answer needs a non-blank item and is a note, not a refusal; none_here also covers raw materials; the "last branch" is the last nothing-found branch.
6. 3.8: the "now" states of a part are on the registry entity (`data["now"]`), not the place's record.
7. 3.2 (other checker): `inventory.find` uses `rstrip("s")`, which strips every trailing s.
8. 6: the write check is c210's road-aid check (engine/road_aid_writes.py), opened for travel, waiting, tail and fork lines, not only a road stop.
9. 10: stood lines are six each but only 81 of 144 begin "You".
10. 2 row 1: prepare_step is read-only for most prepares; prepare_talk and a few others run operations of their own.

Totals: RIGHT 51, CLOSE 10, WRONG 0, NOT CHECKABLE 4 (rows counted per table row above; the three NOT CHECKABLE rows in sections 5 and 8 and 9 and the S04 row).
