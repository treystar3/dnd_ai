# Round 4, the build reader's report

**What this is.** The report of a blind reader (Opus, a helper that starts with none of the project's rules, memory or
history), kept word for word. It read docs 67, 68 and 69 as they stood at commit `4770485` on `codex/trial-62`, with the
code open and every other document closed. It was asked whether it could build each feature exactly as written, and,
for every verdict other than "build as written", to give each reason in a fixed shape: what the document says, what the
code says, why that stops or slows a builder, what the document would have to say, and its kind. The author's check of
each claim is in doc 69 section 12 and doc 68 section 11. One claim here was checked and found wrong: a mount's purchase
takes the trade path only when a trial setting is on (`scenes/mount_actions.py` 117), and it ships off.

---

## Verdicts

| Feature | Verdict |
|---|---|
| c216 no-slot equip | BUILD AS WRITTEN |
| c217 rows say whose/what/how many | BUILD WITH SMALL FIXES |
| c218 thing in hand | BUILD WITH SMALL FIXES (GAP 1 is serious) |
| c219 keepsake item | BUILD WITH SMALL FIXES |
| c220 kept bit of place | BUILD WITH SMALL FIXES |
| c221 engine lines first | BUILD WITH SMALL FIXES |
| c222 every non-step leaves a row | BUILD WITH SMALL FIXES |
| c223 sums/counts checks | BUILD WITH SMALL FIXES |
| c224 result alone | BUILD WITH SMALL FIXES |

Reading the "How far to trust this" sections did not change any verdict. I disagree with doc 69 that c222 is the easiest feature to start with (see c222 reason 1).

## Reasons, feature by feature

**c216.** I checked: equipment.check (42-54), _target_slot (16-20), equip_command (3028-3045), on_equip (inventory_actions 1118), gear_click (gear_actions 139) and the other callers of check (kit.py 133, gear_actions 58/101, simbot). I found no problem. Two notes, neither a reason:
- The row is written for every reason check gives, including too-low level, not only for a thing with no slot.
- A row written by `#equip` is written outside a turn (world.py 1587-1602 has no ledger.begin). ledger.begin (ledger.py 49-50) clears it before the next turn, so no narrator ever sees it.

**c217**
1. WHAT THE DOCUMENT SAYS: §2.1 `transfer_fields(of,name,n) -> {"of":..,"transfer":..}`, and "of (where the row has none)"; §7 the scan test says every writer "passes transfer_fields".
   WHAT THE CODE SAYS: these sites already pass `of`: inventory_actions 1078 `ledger.add("given", of=who, ...)`, guild_actions 733 `of=self.acting`, custody_return 350 `of=actor`, and give_to_hire 815 `**receipt` (receipt holds `of` when an item was bound).
   WHY: if the builder splats transfer_fields in at those sites, Python raises "multiple values for keyword 'of'". The operation rolls back as a crash, and the gift or hand-in never happens.
   WHAT THE DOCUMENT WOULD HAVE TO SAY: give transfer_fields an `of` that is optional, or say "at sites that already pass of, add only transfer".
   KIND: DETAIL
2. WHAT THE DOCUMENT SAYS: the scan test finds each `ledger.add` "whose kind is gained…".
   WHAT THE CODE SAYS: road_actions 895 `ledger.add("gained" if left is None else "left", ...)`.
   WHY: a scan that looks only for literal kinds misses this writer.
   WHAT THE DOCUMENT WOULD HAVE TO SAY: name this site and say how the test reads a conditional kind.
   KIND: DETAIL

**c218**
1. WHAT THE DOCUMENT SAYS: §3.3 "in give_goods, on_use and on_store … refuse in_hand_only"; the clause is "a pack item is never taken for it".
   WHAT THE CODE SAYS:
   - on_give sends a companion to give_to_hire (922), which does `inv.take(self.pack, intent.item or text, 1)` (791).
   - A sale runs settle_sale, which does `inv.find(pack, what)` (shop_actions 449).
   - contract_asks (on_give 958) runs before give_goods.
   WHY: with a rope ladder in hand and rope in the pack, "give my companion the rope ladder" and "sell the rope ladder" still hand over the pack's rope. That is the fault the feature exists to mend, and the test list in §7 would not catch it.
   WHAT THE DOCUMENT WOULD HAVE TO SAY: add the guard to give_to_hire, settle_sale, and on_give before contract_asks, and add tests for each.
   KIND: GAP
2. WHAT THE DOCUMENT SAYS: the guard fires only when in_hand_meant names every word of the thing; show alone gets a last fallback, `objects.find` (§3.2).
   WHAT THE CODE SAYS: give_goods 1053-1055 `held = inv.find(...)`, then `"You aren't carrying that."`.
   WHY: "give Corwyn the ladder" while holding only a rope ladder is refused with "You aren't carrying that.", which is untrue.
   WHAT THE DOCUMENT WOULD HAVE TO SAY: use the same shared-word fallback in the guard when nothing in the pack matches.
   KIND: GAP
3. WHAT THE DOCUMENT SAYS: the guard in give_goods comes "before each looks in the pack".
   WHAT THE CODE SAYS: give_goods takes a bound `held=` (891, 905).
   WHY: a gift the compound reader has already bound to pack lots could be refused because of what is in hand.
   WHAT THE DOCUMENT WOULD HAVE TO SAY: "skip the guard when held is given".
   KIND: DETAIL

**c219**
1. WHAT THE DOCUMENT SAYS: §2.3 table, price "After: 0".
   WHAT THE CODE SAYS: items.py 378-381: `value = b.price * …` then `return max(1, round(value))`.
   WHY: a base price of 0 still comes out as 1, so price() needs its own branch for a keepsake.
   WHAT THE DOCUMENT WOULD HAVE TO SAY: "price(): a keepsake returns 0 before the floor".
   KIND: DETAIL
2. WHAT THE DOCUMENT SAYS: the pane shows "an empty value".
   WHAT THE CODE SAYS: console.py 862 `"value": money.short(inv.unit_value(item))`; money.short(0) gives "0₵".
   WHY: the pane would show "0₵", not nothing.
   WHAT THE DOCUMENT WOULD HAVE TO SAY: "item_rows sets value '' for a keepsake".
   KIND: DETAIL
3. WHAT THE DOCUMENT SAYS: summary is "a keepsake, picked up at {came_from.name}".
   WHAT THE CODE SAYS: make_keepsake allows an empty came_from (§2.2 default `{}`).
   WHY: the line would read "picked up at " with nothing after it.
   WHAT THE DOCUMENT WOULD HAVE TO SAY: the wording to use when came_from is empty.
   KIND: DETAIL

**c220**
1. WHAT THE DOCUMENT SAYS: §1.3 "three constants of scenes/world_prompts.py call it (lines 22, 59, 69)"; §4.3 "each reader constant that holds the pick-up's instruction is built twice".
   WHAT THE CODE SAYS: there are two constants. Line 59 is `ENCOUNTER_SYSTEM = INTERPRET_SYSTEM.replace("kind:\n" + _ac.prompt_block(), …)`.
   WHY: if the encounter twin is built from the loose INTERPRET twin with today's replace key, the replace finds nothing. The twin then has no quarry kinds, so with the switch on and a creature in sight the reader breaks.
   WHAT THE DOCUMENT WOULD HAVE TO SAY: "build ENCOUNTER's twin from the loose twin, with prompt_block(loose_bits=True) as the replace key and at line 69".
   KIND: WRONG FACT
2. WHAT THE DOCUMENT SAYS: "wherever a reader's request is sent: the system text is passed through wp.loose(...)"; loose gives the twin of a known constant, else the text unchanged.
   WHAT THE CODE SAYS: world.py 4896 picks the constant, then 4903 `agreement_reader.system(...)` and 4909 `+= observation_reading.DIRECTIONS` change it. tools/replay.py 99 also sends INTERPRET_SYSTEM.
   WHY: applied at the generate call, loose() never matches a constant when those trials are on, and the switch silently does nothing.
   WHAT THE DOCUMENT WOULD HAVE TO SAY: "apply loose at world.py 4896, before the system is extended; also at tools/replay.py 99".
   KIND: DETAIL
3. WHAT THE DOCUMENT SAYS: §5 "Nothing has changed or saved [state] since" line 479.
   WHAT THE CODE SAYS: inv.pick_up (480) calls ground_items(state, now) (inventory.py 426), which can drop expired ground items from state.
   WHY: harmless, but the save in the new branch also writes that trim.
   WHAT THE DOCUMENT WOULD HAVE TO SAY: say so.
   KIND: DETAIL

**c221**
1. WHAT THE DOCUMENT SAYS: §2.2 "refuse_for … after it prints its reason: mark_result()"; "to_pack … after its note".
   WHAT THE CODE SAYS: refuse_for prints only `if shown:` (world.py 2870); mark_result marks `op.held[-1]`, whatever was held last.
   WHY: placed outside `if shown`/`if leftover`, it marks the wrong entry, possibly a marker or the narrate call. settle_page then moves that entry in front of the prose.
   WHAT THE DOCUMENT WOULD HAVE TO SAY: "inside `if shown:` / inside `if leftover:`".
   KIND: DETAIL
2. WHAT THE DOCUMENT SAYS: §3.1 "the saved order is the page's order".
   WHAT THE CODE SAYS: hold() also appends each held call's text to op.lines (world.py 1910), and commit_operation saves `"lines": list(op.lines)` beside `"calls"` (campaign.py 947).
   WHY: after the reorder, the saved "lines" keep the old order while "calls" have the new one.
   WHAT THE DOCUMENT WOULD HAVE TO SAY: reorder op.lines too, or say that nothing reads it.
   KIND: DETAIL

**c222**
1. WHAT THE DOCUMENT SAYS: §4: a coin gift refused for want of trust gets `refuse_for(actor, its words, shown=False)`.
   WHAT THE CODE SAYS:
   - needed_by_rest defaults to the kind's flag (world.py 2875). `give` does not set it False (actions.py 112), so the refusal halts the line.
   - The only words at 585-586 are addressed to the person ("You refuse it…").
   WHY: "give Mara five copper, then head north" would no longer walk north. The document does not declare that change, and the builder has to guess the reason text.
   WHAT THE DOCUMENT WOULD HAVE TO SAY: `needed_by_rest=False`, and the exact reason text.
   KIND: GAP
2. WHAT THE DOCUMENT SAYS: write not_done only when a refusal or a step that did not stand stopped the line, not when a fight began.
   WHAT THE CODE SAYS: 2754 `if self.combat or self.halted: break`; 2759 `if not stood: break`.
   WHY: the builder has to record why the loop broke.
   WHAT THE DOCUMENT WOULD HAVE TO SAY: name the break reasons.
   KIND: DETAIL
3. WHAT THE DOCUMENT SAYS: for a purchase that cannot be paid, "The pane's path is as it is".
   WHAT THE CODE SAYS: shop_actions 284-287 build one `reason` and use it on both paths.
   WHY: the document does not say whether the pane prints the old text or the told line.
   WHAT THE DOCUMENT WOULD HAVE TO SAY: which of the two.
   KIND: DETAIL

**c223**
1. WHAT THE DOCUMENT SAYS: §5.4: the trade path (4623-4640) is experimental and switched off, so it is not covered.
   WHAT THE CODE SAYS: mount_actions 121 `self.narrate(trade_narration.purchase(...))` always sends an ActionOutcome down that branch.
   WHY: buying a horse is a purchase the checks never see.
   WHAT THE DOCUMENT WOULD HAVE TO SAY: list it among the roads not covered.
   KIND: WRONG FACT
2. WHAT THE DOCUMENT SAYS: ItemCounts reads "the number that ends two words before w".
   WHAT THE CODE SAYS: (new code; nothing exists to compare).
   WHY: for "three sprigs of yarrow" the number is three words before "yarrow", so the rule has to be guessed.
   WHAT THE DOCUMENT WOULD HAVE TO SAY: "two words between".
   KIND: DETAIL

**c224**
1. WHAT THE DOCUMENT SAYS: result_alone returns before the text is shown.
   WHAT THE CODE SAYS: 4681-4682 `observed.mark_encounter_told()` is then skipped.
   WHY: a creature sighting could be told again by a later passage.
   WHAT THE DOCUMENT WOULD HAVE TO SAY: call it before returning.
   KIND: DETAIL

## Claims checked

**Doc 68**
- inventory_actions 491-494 (last branch), 281 (show refusal): RIGHT
- inventory.py 114 (trifles): RIGHT
- to_pack 61 and its left row at 83: RIGHT
- take_object 410-416 and 426: RIGHT
- drop_object 447; on_drop 451 writes no row: RIGHT
- give_goods 1078 (compound path only): RIGHT
- give_to_hire 816: RIGHT
- guild 733: RIGHT
- on_store 1085, on_retrieve 1102: RIGHT
- finish_sale shop 524: RIGHT
- road 895: RIGHT
- custody_return 350: RIGHT
- markers 207; physical_placement 383, 401: RIGHT
- purse 165: RIGHT
- receipt_of 46-58: RIGHT
- combat renaming near 1724: RIGHT (1728)
- rerun 443/448: CLOSE (446/448)
- refuse/refuse_for 2851/2858: RIGHT
- told.say 12: RIGHT
- actions pick_up 110, show 115, drop 109: CLOSE (drop names only YOUR PACK)
- interpret 4843-4873: RIGHT
- compound_routing 403-422: RIGHT
- "three constants, 22/59/69": WRONG (two constants)
- carried_named 431-435; objects 28, 60: RIGHT
- is_good("a handful of ash") gives material:ash: RIGHT
- asked.py 48 and 129-147: RIGHT
- simlib 63, 143: RIGHT
- npc/models 147; campaign 64/66/1133: RIGHT
- inv.add makes a fresh uid (223): RIGHT
- console 849/859/917: RIGHT
- buys 167; three roles buy "any": RIGHT
- equipment 16-20, 42-54; world 3028/3045: RIGHT
- act.py 325, 403-444, 788: RIGHT
- to_pack "28 callers in 13 files": CLOSE (29 calls in 14 files, counting tools/acceptance.py)

**Doc 69**
- play 1525, turn 2645, execute_deed 2155, operation 1726, 1780-1784, 1846, 1853: RIGHT
- HELD 1705: RIGHT
- operation.py 54, 97: RIGHT; but the saved entry also keeps op.lines: CLOSE
- page_order_722_test 54-64 and 121-123 write no rows: RIGHT
- console 474-500: CLOSE (the quoted sentence is operation.py 54, not console)
- ledger 21-46/87-104/132-142: RIGHT
- world_prompts 226: RIGHT
- visible_to 2868: RIGHT
- 2748, 2753-2762, 3696-3699: RIGHT
- compound_turn 181/189: RIGHT
- gateway 407-412, 427-432: RIGHT
- the three callers that hand in passage checks: RIGHT
- show_conflict 4587, guard 4664-4679: RIGHT
- shop 283-295, 308, 382-394, 414, 501-506, 539: RIGHT
- coin gift 584-588; haggle 169-174; forage 1137/1143/1173; dungeon 317: RIGHT
- attack 6659-6662: RIGHT; 6642-6652: CLOSE
- objects._head 37: RIGHT
- turn_counts 140, 36: CLOSE (141; 34-36)
- trade path "switched off": CLOSE (mounts use it)
- the four plain-note sites (field 875, inventory 1338, passive 317, property 177): RIGHT
- action_result "about a hundred" callers: CLOSE (88)

## Player lines walked

**c216**
- "I wield my torch": the new check refuses with the no_slot line and writes a refused row. Works.
- "#equip 4" on raw iron: refused, row written outside a turn and cleared by the next ledger.begin. Works.
- A second character: check reads player_of(acting). Works.

**c217**
- "I store all my pelts" with room in the box for 3 of 5: a stored row with n=3. Works.
- "I drop the torch and pick up the dagger" (two steps): a new left row, then gained with of and transfer. Works.
- "Give Odly a bandage" on the bound compound path: duplicate `of` (reason 1). Breaks.

**c218**
- "Show the guard the ladder", holding a rope ladder: falls to objects.find and is shown. Works.
- "Give Corwyn the ladder": "You aren't carrying that." Breaks.
- "Give my companion the rope ladder", rope in the pack: the rope is given. Breaks.
- "Sell the rope ladder": the rope is sold. Breaks.
- A second character's hand is looked up by owner id. Works.

**c219**
- Selling a keepsake to a role that buys "any": refused. Works.
- The pane shows "0₵". Needs the fix.

**c220**
- "I pick up a pebble and throw it at the crow" (asks the model, several steps): NeedAnswer, the step is undone, the question is asked outside, the step runs again with the same request, and a keepsake is made. Works.
- "Look around, then grab some wool off the fence" (wool is a raw material) as step 2: asked; step 1 is not run again. Works.
- Full pack: the place is saved first, then the keepsake is left on the ground and the answer is kept. Works.
- Switch on, wolves in sight: the encounter twin is wrong if built as §1.3 says. Breaks.
- Aldric, same words: kept answer, no model call. Works.

**c221**
- "I pick up the dagger": [marker, line] becomes [line, marker]. Works.
- "I sell two pelts and head north": the "Sold…" result is moved ahead of the passage. Works.
- "I lift the boulder" (too heavy): "Too heavy…" comes first. Works.
- Full pack: works only if mark_result sits inside `if leftover`.

**c222**
- "Give Mara five copper, then head north", trust too low: the line halts. Breaks.
- "Forage for silverleaf" in the desert: none_found row, then "Nothing was found." Works.

**c223**
- "Buy a horse": not checked. Gap.
- A second character's rows are filtered out by of. Works.

**c224**
- Withhold on, second draft still says fifteen: the purse row's plain line is shown and the "Paid" line stands. Works.

## Doc 67

**(a)** Some contradictions with docs 68 and 69 are not in its section 16.1:
- 16.1 itself says "four new kinds (left, given, stored, sold)". `left` and `given` already exist (ledger.py 38, 40); doc 68 adds two kinds.
- §1.6 caps carried trifles separately from the pack. In doc 68 a keepsake takes one of the 20 pack slots.
- §1.2 puts `size` and `takeable` on the thing. Doc 68 keeps `takeable` only in the place's answer.

**(b) Step 3: a build design could not be written from doc 67.**
1. WHAT THE DOCUMENT SAYS: §1.3 `effects_on(id)` collects `rule.effects_view(id)` from every native store.
   WHAT THE CODE SAYS: fight effects live on in-memory fighters: `rows(f, slot)` (effects.py 108) and `afflictions.apply(combat, f, …)` (afflictions.py 32). They have no world id.
   WHY: there is no holder id to look effects up by, and §17 admits none of the five functions is designed.
   WHAT THE DOCUMENT WOULD HAVE TO SAY: for each store, how its effects map to an id, plus the five functions.
   KIND: BLOCKER
2. WHAT THE DOCUMENT SAYS: blocked() is asked "inside two or three rules' checks".
   WHAT THE CODE SAYS: handlers run inside operation() blocks with no check (§17 admits this).
   WHY: the builder cannot tell which handlers to change, or where in them.
   WHAT THE DOCUMENT WOULD HAVE TO SAY: name the handlers and the line in each.
   KIND: GAP
3. WHAT THE DOCUMENT SAYS: "the holds of c210 are its start".
   WHAT THE CODE SAYS: road_rescue.py 14-22 puts one condition dict on the player's road record (`aid["condition"]`), with no band, ways out, known_by or helped_by.
   WHY: this is not a general store keyed by holder.
   WHAT THE DOCUMENT WOULD HAVE TO SAY: a survey of the code and a migration plan.
   KIND: WRONG FACT

## Already in the code
- engine/operation.py 188 `transfer(actor_id, flow, name, row)` with `Operation.transfers` (50) records who moved what, and which way, inside each operation. It is called by on_drop 468, give_goods 1074 and finish_sale 528, three of the four moves doc 68 says leave nothing. engine/outcome_prose.py 148 reads it. Doc 68 never mentions it. It has no count and is not saved.
- scenes/law_actions.py 102-108 `judge_object` (task plausible_object, ObjectVerdict at contracts 499) already asks the model whether a thing could plausibly be found at a place.
- engine/act.py 403-444: kept rulings with a day limit and a cap, the same pattern as answers.rule.
- scenes/trade_narration.py 104-112 already tells the narrator the sum (`money.words(paid)`), but only when bind_typed_trades is on.
- Things with no slot are already skipped in three places: gear_actions 99, loot.py 182, simbot 635.
- For doc 67: engine/effects.py already has ActiveEffect rows and `land()` (524); objects.yaml has tags, and objects.take refuses a "heavy" thing (objects.py 242).

## Files opened
- docs/design/67, 68, 69
- engine/: objects, inventory, ledger, operation, equipment, actions, asked, told, items, purse, money, act (parts), effects (parts), road_rescue (head), loot (parts)
- scenes/: inventory_actions, world (many ranges), world_prompts, compound_routing, shop_actions, custody_return, compound_turn, combat_scene (parts), road_actions (parts), guild_actions (parts), gear_actions (parts), pastime_actions (parts), dungeon_actions (parts), law_actions (parts), field_actions/passive_hooks/property_actions (lines), trade_narration (parts), voice (parts), purchase_writes (parts), pack_observation (head)
- llm/passage_checks.py, llm/gateway.py (parts), llm/contracts.py (grep)
- core/models.py (parts), storage/campaign.py (parts), npc/models.py (lines), ui/console.py (parts)
- simlib.py (parts), config.py (grep)
- tools/rerun.py (parts), tools/turn_counts.py (parts), tools/sim/page_order_722_test.py
- data/rules/ budget, guard, sampling, audit_log, inventory, told, act, voice (greps); data/world/items.yaml, materials.yaml, roles.yaml (greps)
