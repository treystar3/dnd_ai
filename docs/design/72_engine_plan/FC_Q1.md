# FC_Q1: fact check of docs/design/72_engine_plan.md, sections 0.3, 3.1 to 3.5, Appendix B

Worktree read: C:/Users/tstil/.codex/worktrees/meravia-trial-62/dnd_ai (codex/trial-62). Nothing was run except read-only Python (ast counts, a copy of _stem).
Paths below are relative to that worktree.

## 1. Appendix B, row by row

| Section | Claim or call | Verdict | Evidence |
|---|---|---|---|
| B | inventory._stem, inventory.py 76 | RIGHT | engine/inventory.py:76-81. "-ves" to "-f" and "es" drop need len > 4 (not stated); the rest as read. |
| B | inventory.find, 246 | CLOSE | engine/inventory.py:246-264. Each asked word gets `rstrip("s")`, which strips ALL trailing s (so "torches" becomes "torche"), not "only a trailing s". Also drops the/my/a/an/some/of; has an `unambiguous` flag (None on a tie of non-interchangeable lots). First best wins by `score > best_score`: right. |
| B | inventory.take 268, take_item 347 | RIGHT | inventory.py:268 (find then take_item), 347 (takes up to count across same stacks, returns what was removed; `exact` flag; returns None if nothing). |
| B | inventory.add, 209 | RIGHT | inventory.py:209: tops up like stacks, then new stacks while len(bag) < capacity, returns leftover copy or None. |
| B | inventory.move_lots, 320 | RIGHT | inventory.py:320. |
| B | ground_items 413, leave_on_ground 420, pick_up 425 | RIGHT | inventory.py:413-436. ground_items also reassigns state.ground (in memory) to drop old rows; leave_on_ground does the same. |
| B | label 188, make_good 171, is_good 119 | RIGHT | inventory.py:188 (" xN" when quantity > 1), 171, 119. |
| B | objects._STOP 26, _words 28, same_thing 60 | RIGHT | objects.py:25 (def line 25, doc says 26, within 3), 28, 60. _words uses rstrip("s") on words longer than 3 letters. |
| B | objects.carried 221, within_reach 214, find 226 | RIGHT | objects.py:221, 214, 226. find: score 3*own words + other, needs score >= 3 i.e. one name word. |
| B | objects.take 240, drop 259, change 275 | RIGHT | objects.py:240 ("" / "heavy" / "full"; carried_most is 4, data/rules/objects.yaml:19), 259, 275 (deletes the row when the state is final). |
| B | to_pack, inventory_actions.py 61 | RIGHT | :61-86. One gained row, `say`, no facts (:75); leftover goes to the ground with console.note and a left row (:78-84). |
| B | find_key 134, refuse_key 143 | RIGHT | inventory_actions.py:134, 143. |
| B | carried_named 431, drop_object 437, take_object 398 | RIGHT | lines exact. carried_named accepts a thing whose name words contain every word said (:431-435); its own docstring says the opposite ("not the rope") but the code is as the doc reads it. |
| B | on_drop 451, on_pick_up 475, on_store 1085, on_retrieve 1102 | RIGHT (lines) | lines exact. The "what it does" cell points to 3.6/3.7: NOT CHECKABLE here. |
| B | ledger.add 87, ledger.told 132 | RIGHT | engine/ledger.py:87 (stamps `op` id and op.rows, facts dict stringified), 132. |
| B | console.ledger 494, note 475, action_result 480 | RIGHT | ui/console.py:496 (decorator at 495), 475, 480. Within 3. |
| B | refuse 2851, refuse_for 2858 | RIGHT | scenes/world.py:2851, 2858. |
| B | operation.transfer 188 | RIGHT | engine/operation.py:188; appends (actor, flow, name, row) to `op.transfers`. |
| B | prepare_step 2198, execute_deed 2155 | RIGHT | world.py:2198, 2155. |
| B | hold 1898, owe_place 1921, line_mark 1917, release 1934 | RIGHT | world.py:1898, 1921, 1917 (staticmethod at 1916), 1934. |
| B | stood_standin 2066; failures.stood_lines 84 | RIGHT | world.py:2066-2072 (rows with facts and not told); failures.py:84. |
| B | told.say 12 | RIGHT | engine/told.py:12 `say(kind, n=0, **facts)`. |
| B | purity EFFECT_ALLOWED_FILES 42 | RIGHT | tools/purity.py:42; effect_writes_in returns [] for allowed files (:475); tools/sim/status_507_test.py exists. |
| B | Heading: "Every existing function the pseudocode calls" | CLOSE | Not listed though called: items.display_name (engine/items.py:178), items.base_of (:182), operation.current (engine/operation.py:229), ws.player_of (world.py:230), ws.can_store (inventory_actions.py:97), ws.stash_cap (:94), ws.pack_slots (passive_hooks.py:186), store.load_place (storage/campaign.py:1125), save_place (:1130), save_player (:737), inv.RULES (inventory.py:18). |

## 2. Section 0.3

| Section | Claim or call | Verdict | Evidence |
|---|---|---|---|
| 0.3 | `ws` is the scene object every handler has; `actor` is `ws.acting` | RIGHT | world.py:195-201 (property `acting`). |
| 0.3 | A row is a dict written by ledger.add; facts are labels, never ids | RIGHT | ledger.py:87-103. |
| 0.3 | "Appendix B gives the line of each" existing function named in a `# today:` comment | RIGHT | Every `# today:` function (objects._STOP, inventory._stem, ledger, console, told.say, to_pack, drop_object, take_object, on_drop, on_pick_up, on_store, on_retrieve) is in Appendix B. |
| 0.3 | "Every new function takes actor and reads that character through ws.player_of(actor)" | CLOSE | ws.player_of raises ValueError for any id except ws.acting (world.py:230-235: "one character a scene until multiplayer M1"). Tests of "a second character" in 3.2, 3.3, 3.4 cannot call it with another id today. |

## 3. Section 3.1

| Section | Claim | Verdict | Evidence |
|---|---|---|---|
| 3.1 rule 6 | Feature numbers per AGENTS.md | RIGHT | AGENTS.md:14-24 (cNNN series). |
| 3.1 rule 5 | "kept recordings compare rows whole" | NOT CHECKABLE | Not traced (tools/rerun.py compares request rows, :187). |

## 4. Section 3.2 `# today:` comments and sentences

| Section | Claim | Verdict | Evidence |
|---|---|---|---|
| 3.2 | SMALL = objects._STOP | RIGHT | engine/objects.py:25: same 17 words, same set. |
| 3.2 | stem(w) is inventory._stem; "torches"->torch, "leaves"->leaf, "sacks"->sack | RIGHT | Copy of _stem run: torches torch, leaves leaf, sacks sack, boxes box. Note (not in the doc): "-ves" always becomes "-f", so stem("gloves")="glof" but stem("glove")="glove"; "caves"->"caf", "cave"->"cave". |
| 3.2 | item_ref: "the same four texts inventory.find reads today" | RIGHT | inventory.py:256: display_name, good, material, base_of(it).name. |
| 3.2 | inventory.find counts any asked word inside the item's text; "sword" finds longsword; a stray "i" counts inside "iron" | RIGHT | inventory.py:256-258 (`w in text`, no length floor). |
| 3.2 | 307 readings in data/replay/interp_cases.yaml | RIGHT | yaml list length 307 (python yaml.safe_load). |
| 3.2 | tools/resolve_compare.py, engine/holding.py | NOT CHECKABLE | Neither exists yet (declared NEW). |
| 3.2 table 1 Today | ladder in hand, rope in pack, "the rope ladder": the ladder (carried_named) | RIGHT | on_drop (:451): refuse_key finds the rope in the pack, returns False; carried_named: objects.find gives score 6 for ladder, `{rope,ladder} <= {rope,ladder}` true; drop_object drops the ladder. |
| 3.2 table 1 resolve | ladder | RIGHT | asked={rope,ladder}; ladder full, rank (1,2,2); rope full, rank (1,1,1) is lower. |
| 3.2 table 2 Today | "the rope": the ladder | RIGHT | objects.find: words {rope}, ladder own {rope,ladder}, score 3, accepted; carried_named: `{rope} <= {rope,ladder}` true, so the ladder is dropped before the pack is looked at (:458). |
| 3.2 table 2 resolve | the rope | RIGHT | ladder not full, rank (0,0,1); rope full, rank (1,1,1) wins; also=[]. |
| 3.2 table 3 Today | "torches": nothing | RIGHT | find: "torches".rstrip("s") = "torche", not inside "torch ..."; carried_named None; inv.take None; drop_object None; refuse "You aren't carrying that." (:460-466). |
| 3.2 table 3 | "inventory.find strips only a final s" | CLOSE | rstrip strips every trailing s ("grass" -> "gra"); the case outcome is the same. |
| 3.2 table 3 resolve | the torch | RIGHT | stem("torches")="torch", own={torch}, full. |
| 3.2 table 4 Today | "my old sword": the sword on one shared word | RIGHT | find: words [old, sword], sword scores 1; inv.take removes it. |
| 3.2 table 4 resolve | sword on one shared word | RIGHT | asked={old,sword}; shared={sword}; "old" is 3 letters so no substring match; rank (0,0,1). |
| 3.2 table 5 Today | whole line: the torch | RIGHT | refuse_key and inv.take use `intent.item or text`; find words [i,drop,torch,by,door]; torch scores at least 1. Holds only while nothing else in the pack scores as high (e.g. text containing "i"). |
| 3.2 table 5 resolve | the torch | RIGHT | asked={i,drop,torch,by,door}; only "torch" shared (the four-letter floor stops "drop", "door" unless a name word contains them); full, rank (1,1,1). |
| 3.2 | `reach` writes nothing | RIGHT | store.load_place returns a fresh PlaceState (campaign.py:1125-1128); ground_items only edits that copy. |

## 5. Numbers recounted

| Section | Claim | Verdict | Evidence |
|---|---|---|---|
| 3.3 | 62 calls that write a row | RIGHT | ast walk over every .py outside tools/: 62 `ledger.add(` calls (grep agrees: 62). |
| 3.3 | 44 of the 62 give no facts | CLOSE | Same walk: 45 give none (no second positional arg and no `facts=` keyword), 17 do. No call hides facts in a `**` spread (checked the 7 spread calls). Doc should say 45 of 62 (17 give facts). |
| 3.3 | 28 to 30 callers of to_pack | RIGHT | grep `to_pack(`, minus the def: 28 call sites in game code (events 1, combat_scene 1, dungeon_actions 1, field_actions 2, guild_actions 1, inventory_actions 9, law_actions 2, mentor_actions 3, part_actions 1, passive_hooks 2, property_actions 1, shop_actions 3, work_actions 1); 29 more in tools/. |
| 3.3 | "Its callers print their own today" | CLOSE | Sampled: passive_hooks.salvage prints console.ledger; take_object (inventory_actions.py:408-410) and on_pick_up narrate and print no mechanical line. "Print or narrate their own." |
| 3.5 | about 50 direct calls of a handler | RIGHT | Regex over non-tool code: `self.|self.ws.|ws.|scene.` + a name that is a `def on_*` of a scenes/ class: 51 call sites. |

## 6. Section 3.3 results.py, show_first, the paragraphs

| Section | Claim | Verdict | Evidence |
|---|---|---|---|
| 3.3 | `ledger.add(kind, facts, of=of, **fields)` works | RIGHT | ledger.py:87 `add(kind, facts=None, **fields)`; `of` is an ordinary field; "stamps the open operation": row["op"]=op.id, op.rows.append. |
| 3.3 | "failed" and the other protected kinds are declared | CLOSE | All but `stored` are in ledger.KINDS (:23-48); `stored` is NEW (3.4 says so). failures.py:298-300 and tools/sim/budget_data_459_test.py:49 require a `stood` list for every KINDS entry; failures.yaml has exactly the 24 today. |
| 3.3 | console.ledger inside an operation is held | RIGHT | world.py:1705 HELD includes "ledger"; hold (:1898-1912) installs `held`. |
| 3.3 show_first | a held "ledger" call appends one entry to op.held and one to op.lines | RIGHT | world.py:1906 and 1910; "ledger" is not in PANE (:1707). |
| 3.3 show_first | names that put no line in op.lines: marker, combat_state, combat_panel | CLOSE | combat_state and combat_panel: right (PANE, :1908). "marker" is never passed through hold; owe_place (:1926) and mark_passage (:2027) append to op.held directly, so no line: right, but the comment "(hold, and WorldScene.PANE)" is not the reason. Missing: "waited" (world.py:2008, appended by show_waiting) also puts no line. |
| 3.3 show_first | a marker is an entry named "marker" | RIGHT | world.py:1926, 2027. line_mark looks only for kind "line" (:1919); other kinds exist (passage, round, opening). show_first and release treat any marker alike (release :1945). |
| 3.3 show_first | a later step of a line of several steps begins with a marker (owe_place) | RIGHT | hold :1911-1912: only if `self.collecting and self.pending`, called when op.held is empty, so the marker is entry 0. |
| 3.3 show_first | release shows at once what stands before the first marker | RIGHT | world.py:1943-1957: `current` is None until a marker. Exception (f790): a combat_state after a marker is also shown at once (:1949); not relevant to ledger lines. |
| 3.3 show_first | as written, leaves op.held and op.lines consistent | CLOSE | Yes when op.held has only line-making entries and PANE entries before the first marker, and in the no-marker branch. Not when a "waited" entry stands before the first marker: the count at line 242 counts it as a line, so the line goes one place too late in op.lines. See also 7 below. |
| 3.3 | "op.lines ... saved with the operation" | CLOSE | operation.py:81 says record() keeps no lines; they are saved in the presentation entry (storage/campaign.py:947 `pres[op.id]["lines"]`) beside `calls` = op.presentation(), which skips the two PANE names and keeps markers and "waited". |
| 3.3 | "It is kept in step" | CLOSE | Not always today: flush (world.py:4194-4217) deletes op.held[place:], tells the passage (console.narrate is held, appended to the END of both lists), appends "waited", then re-extends `after` to op.held only. op.lines keeps `after` before the new narration, op.held after it. |
| 3.3 | stood_standin/stood_lines "carry facts ... 44 of 62" | RIGHT (mechanism) | world.py:2066-2072; failures.py:84-95. |
| 3.3 | put_in_pack "body of to_pack unchanged" | CLOSE | The body reads self.pack, self.player.location, self.acting, self.store, self.pack_slots(), self.minutes (inventory_actions.py:61-86); a function with (ws, actor) cannot keep them unchanged, and 0.3 says none reads ws.player. |
| 3.3 | to_pack "kept as two lines" returns `stowed` | RIGHT | Stowed(kept, leftover, tuple) at :86; class at :28. |
| 3.3 | "the same `say` as today" for gained and left | RIGHT | :76 and :84-85 (left say is the long "LEFT LYING ... Never show it taken" text; doc says "the same"). |
| 3.3 | Round 4 readers, c221, c224 | NOT CHECKABLE | History, not code. |

## 7. Section 3.4 `# today:` mapping and sentences

| Section | Claim | Verdict | Evidence |
|---|---|---|---|
| 3.4 | hand -> lying, drop_object | RIGHT | inventory_actions.py:437-449: objects.drop(store,obj,location,minutes), operation.transfer(actor,"out",name), ledger.add("left", {"what":...}, ref=..., say=...) with the same say. |
| 3.4 | pack -> ground, on_drop | CLOSE | on_drop (:451-473) also calls `self.salvage(item)` (passive_hooks.py:285: Salvager perk, calls to_pack with raw material and prints "Salvaged: ..."); the pseudocode drops it. The order today is take, load_place, leave_on_ground, transfer, salvage, save_place, save_player, console.ledger, narrate. |
| 3.4 | lying -> hand, take_object | RIGHT | :424-427: carried row `say` text and operation.transfer(...,"in", name, row) match; failure rows ("failed") are written by the handler (:419). |
| 3.4 | lying -> pack, take_object goods branch | RIGHT | :413-418: objects.change(store,obj,"gone",minutes,"taken into the pack"); here -> gone is a legal move (lifecycles.yaml:80); to_pack(make_good(good)); save_player. |
| 3.4 | ground -> pack, on_pick_up and inventory.pick_up | CLOSE | Pseudocode removes the entry from state.ground itself instead of calling inv.pick_up (inventory.py:425), and `inv.pick_up` is in THING_WRITES: the "Every store is changed by the function that changes it today" sentence is not true for this pair. Today's pick_up also prunes (ground_items) first. |
| 3.4 | pack -> box, on_store | RIGHT | :1085-1100: take, inv.add(stash, item, cap), leftover to pack with `pack_slots()+1`, console.note text identical, console.ledger "Stored: ... Item box n/cap". |
| 3.4 | box -> pack, on_retrieve | RIGHT | :1102-1116: take from stash, to_pack, console.ledger "Took from the item box: ..." after. |
| 3.4 | "Two moves leave a row where today they leave none: a pack item dropped, and a thing stored" | RIGHT | on_drop and on_store write no ledger row (the other five pairs reach a row via drop_object, take_object, to_pack). |
| 3.4 | failures.yaml has a `stood` list for each of the 24 kinds | RIGHT | ledger.KINDS has 24; failures.yaml stood has the same 24 (python set compare). |
| 3.4 | tools/purity.py "names the one file allowed ... fails a test on any other writer" | RIGHT | tools/purity.py:42, :475; status_507_test.py. THING_EXEMPT as (file, function) differs from HP_EXEMPT as (file, line text): not claimed. |
| 3.4 | THING_WRITES names exist | RIGHT | inv.add, take, take_item, move_lots, leave_on_ground, pick_up; objects.take/drop/change/make (objects.py:101); equipment.equip (:57), unequip (:75); 8 `.key_items.append/remove` sites in engine and scenes. |
| 3.4 | `told.say(rule.line, 0, **facts)` | RIGHT | told.py:12; `.format(**facts)` raises KeyError if a key in the line is missing; result_* keys do not exist yet in data/rules/told.yaml (NEW). |

## 8. Section 3.5

| Section | Claim | Verdict | Evidence |
|---|---|---|---|
| 3.5 | `phrase = strip(intent.item) or text`, "every handler does this today: `intent.item or text`" | RIGHT | on_drop :453, on_pick_up :483/:490, on_store :1091, on_retrieve :1103 (ActionIntent.item defaults to "", llm/contracts.py:479). |
| 3.5 | prepare_<kind>(self, intent, text), called by prepare_step before the operation, reads only | RIGHT | world.py:2240-2253: `fn(plan[i], text)` outside any operation, write fence armed. No prepare_drop/pick_up/store/retrieve exists today. |
| 3.5 | Decision 1: when prepare_step returns false the rest of the line is not done (execute_deed, loop in turn) | RIGHT | world.py:2190 returns False; turn :2742-2748 (first step: line not taken) and :2758-2761 (break). |
| 3.5 | Decision 1: "a refusal made there would stop a line that a refusal inside the operation lets go on" | CLOSE | prepare_step returns False only on an exception, a grown line_failed, or `halted` (:2253). refuse_for (:2858-2887) sets `halted` by the same needed_by_rest rule in both places, so a refusal in prepare stops the line exactly when one in the operation does. What differs: outside an operation the note is printed at once (not held) and the row has no `op` id (ledger.py:99-103). |
| 3.5 | Decision 2: ways that skip prepare_step: about 50 direct calls, the pane's commands | RIGHT | 51 direct calls (counted, section 5); pane commands e.g. guild_actions.py:297-313. Tests `[read: S01]`: NOT CHECKABLE. |
| 3.5 | Decision 3 (3.9 fences) | NOT CHECKABLE | 3.9 is out of scope. |
| 3.5 | `getattr(intent, "_bound", none)`: setting an underscore attribute on an intent | RIGHT | the same is done today (`intent._custody_return`, `plan[i]._named`, `_material_object`). |

## 9. Signatures: every call the pseudocode makes

| Call as written | Verdict | Evidence |
|---|---|---|
| inv.take_item(c.inventory, ref.thing, max(1, n or 1)) | RIGHT | `take_item(bag, first, count=1, *, exact=False) -> Item | None` (inventory.py:347). Returns None when nothing is got; the pseudocode never tests for it. |
| inv.add(player.stash, item, ws.stash_cap()) -> back | RIGHT | `add(bag, item, capacity, *, credited=None) -> Item | None`. |
| inv.add(c.inventory, back, ws.pack_slots() + 1) | RIGHT | same as on_store :1096. |
| inv.leave_on_ground(state, item, now) | RIGHT | `(state, item, now) -> None` (:420). |
| inv.ground_items(state, now) | RIGHT | returns new Item objects (model_validate), prunes state.ground in memory. |
| inv.label(item), inv.make_good(good), inv.is_good(name) | RIGHT | `label(item) -> str`, `make_good(good_id, quantity=1) -> Item`, `is_good(name) -> str` ("" if none). |
| items.display_name(it), items.base_of(it).name | RIGHT | engine/items.py:178, 182; BaseItem.name used by inventory.find. |
| objects.carried(ws.store, actor) | RIGHT | `carried(store, cid)` -> list of Entity (objects.py:221). |
| objects.within_reach(ws, actor) | RIGHT | `within_reach(ws, actor_id)` (:214). |
| objects.drop(store, ref.thing, player.location, now) | RIGHT | `drop(store, e, place, minute) -> None` (:259). |
| objects.take(store, ref.thing, actor, now) | RIGHT | `take(store, e, cid, minute) -> str` "" / "heavy" / "full" (:240). |
| objects.change(store, ref.thing, "gone", now, "taken into the pack") | RIGHT | `change(store, e, to, minute, why="", ...)` (:275); here -> gone allowed; a "broken" thing -> gone allowed too. |
| ledger.add(kind, facts, of=, ...) via result | RIGHT | see section 6. |
| console.ledger(text) / console.note(msg) | RIGHT | ui/console.py:496, 475, one string each. |
| operation.current() -> op | RIGHT | engine/operation.py:229, Operation or None; op.held (:40) and op.lines (:38) are lists. |
| operation.transfer(actor, "out"/"in", name[, row]) | RIGHT | `transfer(actor_id, flow, name, row=None)` (:188). |
| told.say(rule.line, 0, **facts) | RIGHT | told.py:12. |
| ws.player_of(actor) | CLOSE | `player_of(actor_id)` returns self.player; raises for any other id (world.py:230-235). |
| ws.can_store(), ws.stash_cap(), ws.pack_slots() | RIGHT | methods with no arguments (inventory_actions.py:94, 97; passive_hooks.py:186). ws.minutes is a property (world.py:265), used without call: right. |
| store.load_place(player.location), save_place(state), save_player(player) | RIGHT | campaign.py:1125, 1130, 737 (`save_player(player, who=None)`). |
| ws.store | RIGHT | self.store is the scene's CampaignStore. |
| Fields Item.uid .good .material .quantity | RIGHT | core/models.py:185-204. |
| KeyItem.id .name .kind | RIGHT | core/models.py:214-219 (kind "key" or "quest"). |
| Entity.ref .name | RIGHT | core/models.py:326, 329. |
| player.stash | RIGHT | PlayerState.stash: list[Item] (storage/campaign.py:95). |
| character.inventory, .equipment, .key_items | RIGHT | core/models.py:299-301 (equipment is a dict slot -> Item; the pseudocode uses .values()). |
| op.held, op.lines | RIGHT | held entries are (name, args, kwargs) tuples; lines are strings. |
| RULES["ground_days"] (as `inv.RULES[...]`) | RIGHT | inventory.py:18 loads data/rules/inventory.yaml; line 5: `ground_days: 3`. |

## 10. WRONG and CLOSE, and what the document should say

No claim was found plainly WRONG. The CLOSE items, with the correction:

1. Appendix B heading "every existing function": add items.display_name, items.base_of, operation.current, ws.player_of/can_store/stash_cap/pack_slots, store.load_place/save_place/save_player, inv.RULES.
2. Appendix B inventory.find: "each asked word has all its trailing s stripped (rstrip), and 'the, my, a, an, some, of' are dropped; with `unambiguous` a tie returns none".
3. 3.3 "44 of the 62": should read 45 of 62 (17 pass facts).
4. 3.3 "28 to 30 callers print their own": callers print or narrate their own; 28 call sites in game code.
5. 3.3 show_first comment: also "waited" (world.py:2008) puts no line in op.lines; "marker" puts none because owe_place and mark_passage append to op.held directly, not through hold.
6. 3.3 "op.lines saved with the operation": saved in the presentation entry (campaign.py:947), not operation.record().
7. 3.3 "kept in step": today flush (world.py:4194-4217) leaves the two lists in different orders when an operation holds entries after its line marker.
8. 3.3 put_in_pack "body unchanged": it must be rewritten from self.* to ws/actor.
9. 3.4 (pack, ground) `# today: on_drop`: on_drop also runs self.salvage(item) between leave_on_ground and save_place.
10. 3.4 (ground, pack): not done "by the function that changes it today": inv.pick_up is not called, the entry is removed by hand.
11. 3.5 decision 1: the stated reason (a refusal in prepare stops a line that one in the operation lets go on) is not what the code does; the code stops the line in both cases when needed_by_rest is true. True differences: printed at once, row without op id.
12. 0.3 / 3.2 to 3.4 tests "a second character": ws.player_of raises for any id but ws.acting.
13. 3.2 stem: "-ves" to "-f" means stem("gloves") = "glof" and stem("glove") = "glove": the plural rule agrees for torches, leaves, sacks, boxes and not for -ve nouns (gloves, caves, knives -> "knif" vs "knife").

## 11. Internal faults (the pseudocode does not hang together)

| # | Where | Fault |
|---|---|---|
| F1 | 3.2 line 184-186 (resolve) | `best = (r, rank)` is a tuple, then `best.rank` (184, 185) and `best.ref` (186) are read as fields. |
| F2 | 3.2 lines 156-166 (reach) | Declared `-> list of Ref` but no step builds or returns a list: each store line only constructs a Ref. |
| F3 | 3.2 line 163 / 3.1 rule 3 | `ws.player_of(actor)` for a second character raises today (world.py:233); the "second character" tests in 3.2 (line 214), 3.3 (287), 3.4 (398) cannot be set up as written. |
| F4 | 3.3 line 242 (show_first) | The excluded names are marker, combat_state, combat_panel; "waited" (world.py:2008) also adds no line, so the index into op.lines is one too high when a "waited" entry stands before the first marker. |
| F5 | 3.3 line 242 | Because m is the FIRST marker, "marker" in the exclusion list never matches an entry in op.held[:m]; harmless but dead. |
| F6 | 3.3 line 232-236 | show_first("") prints an empty "  * " line (no `if text` guard; `result` guards at 228). Reached only if line_of returns "" for the two direct callers at 343 and 360; their rules have keys. |
| F7 | 3.4 lines 304-362 (move) | No branch ends with a return, and the final value `Moved(rows, item, why_not)` is built from names that are set in only some branches: `row` (single) in hand/lying, pack/ground, lying/hand, pack/box; `rows` (list) in lying/pack, ground/pack, box/pack; `item` only in pack/ground, pack/box, box/pack; `why_not` only in lying/hand. Only the (lying, hand) failure shows a return. |
| F8 | 3.4 line 304 | `MOVES` is used but never assigned (it is the data file, loaded by a step not shown). |
| F9 | 3.4 lines 352-354, test at 396 | The stored row's `facts.what` is `inv.label(item)` (all taken out, noted at 354), but the test says "one `stored` row for the kept part". If the whole stack comes back (full box) a `stored` row is still written. |
| F10 | 3.3 lines 261-267 | put_in_pack uses `fields`, `kept`, `leftover` from a body shown only as "...": names not given a value in the text shown. |
| F11 | 3.4 line 331-335 | `(lying, pack)` calls `inv.make_good(good)` where `good` may be "" if the caller breaks its own precondition; no guard. Precondition stated in a comment only. |

Counts (table rows by verdict): RIGHT 96, CLOSE 16, WRONG 0, NOT CHECKABLE 4. Claims dropped for lack of a source: 0.
