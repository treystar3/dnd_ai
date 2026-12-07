FC_Q4: fact check of the lines added to docs/design/72_engine_plan.md (diff changes_q4.diff)
Tree read: C:/Users/tstil/.codex/worktrees/meravia-trial-62/dnd_ai (codex/trial-62). Read-only. Scripts in the scratchpad only.
Line numbers below are in that tree. "doc:N" is a line of 72_engine_plan.md as it stands now.

SUMMARY
Part A (claims about today's code): 46 items. RIGHT 31, CLOSE 11, WRONG 3, NOT CHECKABLE 1. Dropped: 0.
Part B (pseudocode read as code): 8 items. RIGHT 5, CLOSE 3, WRONG 0.
Part C (true, but a builder would still break something): 8 items.

Faults that would stop a builder or change what a player sees, worst first:
 1. A6 (WRONG). The example stand-in "You now have a torch in your pack." is not what the player will read. The row's
    fact is inv.label(kept), a bare name with no article ("healing draught", "Rare sabatons") and " x3" on a stack. The line
    would read "You now have healing draught in your pack." / "You've got torches x3." Owner-visible wording (0.1 item 4).
 2. A34 (WRONG). The list of tests "that reach this code today" is wrong both ways: body_feats_623_test and session_453_test
    have no drop action in them; at least five tests that do drop or discard are missing (one drops a KEY item).
 3. A25 (WRONG). The fence's "direct writes in engine/folio_seal.py and engine/shared_support.py" is far short: direct writes
    to .inventory, .key_items, .equipment exist in 10 other files, 6 of them inside the scan's own directories.
    The builder's first run will show a much longer exemption list than the doc suggests.
 4. A35 (CLOSE). "rows 7 to 14 hold for discard" is not true of rows 10 and 11: on_discard asks find_key FIRST, before and after.
 5. A7 / A5 (CLOSE). recover_unshown shows nothing today (not "You manage it."); stand-in is one of six lines, not one.
 6. A28 (CLOSE). "59 direct calls of an on_<kind>" counts any `.on_*(` call; on_<kind> handlers are called 50 times.
 7. A4 (CLOSE). A stray "s" from a possessive DOES match another name that also holds a possessive.
 8. C1, C2 (below): a lying thing loses the description words objects.find matches on; name_finds leaves `left` rows stale.

====================================================================================================================
A. CLAIMS ABOUT WHAT THE CODE DOES TODAY
====================================================================================================================

A1 RIGHT. 3.2 reach "lying": take_object reads objects.here(self.store, self.player_of(self.acting).location, self.minutes)
   at scenes/inventory_actions.py:402. objects.here is engine/objects.py:208. It "holds things a handler refuses in words":
   take_object refuses a thing whose data holds physical_item, privately, at inventory_actions.py:406-409; the old
   objects.within_reach (objects.py:214) was the one that filtered those out, and the new reach no longer uses it.

A2 RIGHT. Gap "potatoes/potato, berries/berry, staves/staff". Ran the doc's stem (inventory._stem plus the two rules):
   potatoes -> potatoe vs potato; berries -> berrie vs berry; staves -> staf vs staff. All differ. (engine/inventory.py:76-82)
A3 RIGHT. Gap "one inside stone, her inside leather": shared = {one} / {her}. Neither word is in SMALL. Both still count.
A4 CLOSE. Gap "a possessive leaves a stray s ... It matches nothing by itself." words("the miller's boy") = {s, miller, boy}
   (confirmed). Against a plain name the s matches nothing. But shared() takes a word that is IN the name's word set, and a
   name that holds a possessive has "s" there too: words("Bob's hat") against name "Ann's coat" gives shared = {"s"}.
   Correction: "It matches nothing by itself, except a name that also holds a possessive: then the s is a shared word."

A5 CLOSE. 3.3 table row 1 and 0.1 item 4 and 3.6 row 15: "the stand-in says 'You manage it.'" stood_standin (scenes/world.py:2066-2072)
   falls to failures.stood_any, which draws from SIX lines (data/rules/failures.yaml:29-35: "You manage it.", "That's
   done.", "You see it through." ...), never the one shown last. Correction: "says a plain line such as 'You manage it.'"
A6 WRONG. Same places: the example "You now have a torch in your pack." Row text in the pseudocode is {"what": inv.label(kept)}
   (doc:309). inv.label = display_name, plus " xN" for a stack (engine/inventory.py:188-190); display_name has no article
   (engine/items.py:178). The recordings show it: "healing draught is in the player's pack now." (stub_short),
   "Rare sabatons ..." (stub_fight). failures.py's own sample fact is "a bundle of herbs" (engine/failures.py:64).
   The page would say "You now have healing draught in your pack." Smallest correction: write the example as
   "You now have torch in your pack." and add to 3.3: "the fact is the bare label, so the six stood.gained lines read
   oddly for a name without an article and for a stack ('x3'); the owner rules whether to feed them ws.counted()-style names."
A7 CLOSE. 3.3 table row 2, recover_unshown: "The same lines". Today it keeps only rows WITH facts
   (scenes/world.py:1259) and shows nothing for the rest (:1260 `if rows else []`), so it says nothing today, not a plain
   line. After: the stood.gained / stood.left lines appear. That is a change from silence, as the row's first column
   should say. Correction: "Today nothing; after, the same lines."
A8 RIGHT. receipt_with_rows (scenes/trade_narration.py:383-399): a gained/left row whose item is in a purchase term's
   stock_ids is marked told and silent (:387); any other row with facts gets stood_lines (:397). stock_ids come from
   Stowed.stock_ids (scenes/shop_actions.py:327, 430; Stowed at inventory_actions.py:37). It runs when the written draft
   is not accepted (world.py:4639 path, trade_narration.py:383 caller).
A9 RIGHT. name_finds (scenes/combat_scene.py:1690) rewrites only r["say"] of rows with kind == "gained" (:1728-1729). With
   facts.what added, it would go stale. "set facts.what beside say" is the fix. (See C2 for `left` rows.)
A10 RIGHT. data/replay/sessions holds stub_fight, stub_party, stub_short. A `gained` outcome row is in stub_fight (turns.jsonl,
   three rows) and stub_short (turns.jsonl, one). stub_party has only the phrase "nothing was gained" inside a prompt, no row.
   No recording holds a `left` row (grep of '"kind": "left"' gives none) and none holds a drop. tools/rerun.py:448-449
   compares ledger.last() to the recorded outcomes whole.
A11 RIGHT. Readers of `say`: interpreter_context.accumulate (engine/interpreter_context.py:125-128) skips only a row whose `of`
   is another actor and uses say before facts.what; ledger.told (engine/ledger.py:132) and ledger.decided (:~160) read `say`
   only. A row with no `of` already counts as the actor's (interpreter_context.py:125 uses row.get("of", actor)).
A12 CLOSE. Last row, "None reads facts, or a new of, on these rows." compound_turn.receipt_of reads row.get("of") on `gained`
   rows (scenes/compound_turn.py:57), but only when effect == "return", and only the rows' "lots"; to_pack writes "lots"
   only under a purchase_rule (inventory_actions.py:66-73). So nothing changes, but the sentence is not literally true.
   custody_return.py:54 reads `say` and to/source/healer (to_pack rows have none); purchase_writes.py:391 counts gained rows
   and reads item/quantities/lots (unchanged); outcome_prose.py:143 reads facts only for passage_only rows; act.py:107 reads
   `of` only for refused/failed. Correction: "None changes what it reads: compound_turn reads `of` on a gained row only
   for a return step, whose rows come from custody_return."
A13 RIGHT. line_standin (scenes/world.py:2545-2550): returns [] when self.line_failed and no untold row has facts, else
   stood_standin. With facts on a gain the second branch is taken.
A14 RIGHT. stood.left has the six lines quoted, including "You set down {what}." and "You don't take {what}."
   (data/rules/failures.yaml:135-141). stood.gained has six, first "You now have {what} in your pack." (:51-57).
A15 RIGHT. The four other writers: scenes/road_actions.py:895 (ledger.add "gained"/"left", beside inv.add at :891),
   engine/markers.py:207, engine/physical_placement.py:401, scenes/custody_return.py:350. No other ledger.add of
   gained/left in engine/, scenes/, services/ (grep).
A16 RIGHT. All quoted sentences of stood.gained / stood.left match failures.yaml.
A17 RIGHT. Stowed is defined at scenes/inventory_actions.py:26-45 and imported from there by
   tools/sim/purchase_writes_c182_test.py:9, so importing it back keeps that test working.

A18 RIGHT. moves.yaml comments, 3.4: hand->lying "left, drop_object" (inventory_actions.py:447); lying->hand "carried,
   take_object" (:426); lying->pack goods branch gained via to_pack (:410-414); ground->pack gained via to_pack (on_pick_up
   :496); box->pack gained via to_pack (on_retrieve :1114); pack->ground writes no row today (:460-473), the comment column
   is "the row it writes" after the build. pack->box writes no row today (:1085-1100).
A19 RIGHT. Moved (rows, item, why_not) and save(ws, actor): fields used by the pseudocode all exist; save is today's call
   store.save_player(self.player) (inventory_actions.py:1099, 1115, etc.).
A20 RIGHT. storage/campaign.py:737-740: save_player(self, player, who=None); slot = active_player_slot when who is None.
   ws.player_of (scenes/world.py:230-235) refuses any id but self.acting. The paragraph is accurate.
A21 RIGHT. engine/ledger.py KINDS has 24 kinds (counted). engine/failures.py:302 `look(f"stood.{kind}", ..., 6, ...)` with
   look() (:246-251) demanding at least 6 non-blank, all different lines (a repeat is a fault). tools/sim/budget_data_459_test.py:49
   asserts set(F["stood"]) == set(ledger.KINDS). failures.py:304 also rejects a stood key that is not a kind.
   (The doc says "near 298"; it is 302. Harmless.)
A22 RIGHT. tools/purity.py:479 `isinstance(node, ast.Attribute) and node.attr in EFFECT_VIEWS` matches by attribute name
   alone. Its scan dirs are WRITE_SCAN_DIRS = engine, scenes, npc, services (purity.py:37).
A23 CLOSE. "28 calls of six of those functions outside the store files". By ast (alias-resolved, every call node) I count 30
   calls of add/take/take_item/move_lots/leave_on_ground/pick_up: engine 6, scenes 23, services 1. They sit on 28 LINES
   (scenes/spell_actions.py:119 and scenes/inventory_actions.py:316 each hold two). Correction: "30 calls (on 28 lines)".
A24 RIGHT. remove_goods: 2 calls (scenes/guild_actions.py:720, scenes/inventory_actions.py:1207).
A25 WRONG. "direct writes in engine/folio_seal.py and engine/shared_support.py". The fence as written also covers .key_items
   and .equipment. By ast, direct writes to .inventory/.stash/.key_items/.equipment (assignment, append, remove, setitem)
   outside the three store files are at: engine/folio_seal.py:96,100; engine/shared_support.py:176,180;
   engine/pulse.py:975 (key_items); scenes/guild_actions.py:426,427,501,538,840 (key_items); scenes/inventory_actions.py:176,
   267, 944 (key_items); scenes/law_actions.py:196; scenes/orenna_actions.py:143; scenes/goddess.py:356 (equipment[...]);
   and outside the scan dirs: character/kit.py:128,136; simbot.py:159,340; simlib.py:827. (21 sites in 12 files.)
   The doc says "I have not made the full list", but the named two are 2 of 12 files. Correction: "direct writes in 8 files of
   engine/ and scenes/ (the two named, pulse.py, guild_actions.py, inventory_actions.py, law_actions.py, orenna_actions.py,
   goddess.py), and in character/kit.py, which the scan's directories do not reach".
A26 CLOSE. "eight callers in engine/, scenes/ and services/ write `inventory.`": it is eight CALLS in six files
   (folio_seal.py:259, pulse.py:896, purchase_writes.py:213,224, shared_support.py:168,328, custody_return.py:337,
   services/fight.py:904). Correction: "eight calls, in six files".

A27 RIGHT. 3.5 bind comment: `intent.item or text` is the handlers' form (on_drop :452, :457, :460); a whitespace item
   is truthy, finds nothing (inventory.find drops it, words empty), so "today it finds nothing" is right for a blank item.
A28 CLOSE. 3.5 decision 2, "59 direct calls of an on_<kind> in engine/ and scenes/". The 59 is FC_Q3's grep of
   `(self|ws|scene|game).on_*(` over the whole tree, which counts on_road (10), on_turn_start, on_kill and so on, which are
   not handlers of a kind. By ast, calls of an on_<kind> (kind in actions.BY_KIND, 41 kinds): engine 5, scenes 45 = 50
   (one more in llm/). All `.on_*(` calls in engine+scenes: 85. Correction: "50 direct calls".
A29 RIGHT. The only direct call of on_drop is on_discard -> self.on_drop at scenes/inventory_actions.py:245.
A30 RIGHT. scenes/world.py:2237 `if getattr(self, "dropped_steps", []): text = self.line_text or text` (prepare_step); :3709
   `text = getattr(intent, "_source_clause", "") or getattr(self, "line_text", text) or text` (run_step), whenever the scene
   holds a line_text. Both then prefer the step's _source_clause (2240). The doc's description is right.

A31 RIGHT, with one caveat. Callers outside tools/ today: drop_object: on_discard :243, on_drop :455 (the trial-path branch),
   :458, :461. carried_named: on_discard :242, :244; on_drop :457; drop_object :442 (itself). The new on_discard and on_drop
   remove all of them EXCEPT :455, which the doc says leaves in stage 0 before this build (3.6 "Step 2 belongs to a trial
   path that leaves in stage 0"). If stage 0 has not removed _material_object by then, drop_object still has a caller.
   No file in tools/ (including tools/sim) calls drop_object or carried_named by name (grep of *.py: none).
A32 CLOSE. 3.6 row 15: "stand-in says 'You manage it.'": see A5 (one of six). "One of the six lines of stood.left, such as
   'You set down {what}.'" is right.
A33 RIGHT. Rows 16 and 17. interpreter_context.accumulate (:125-128) appends one outcome per row of the op, none when a
   pack drop writes no row; the hand set-down's row gives detail = its say. ledger.told gives the narrator the row's say in
   addition to the event; world.py:5936 `ledger.decided(f"npc:{npc.id}")` reads every row with `say`.
A34 WRONG. 3.6 "Tests that reach this code today". Checked each file:
   objects_592_test (on_drop :78, :196; on_discard :200) RIGHT. questions_460_test (on_discard :55,66,71,109) RIGHT.
   material_condition_c162_test (kind drop :93,99,115) RIGHT. history_authority_c160_test (kind drop :63,155,158) RIGHT.
   support_scope_c199_test (kind drop :39,59,75) RIGHT.
   body_feats_623_test WRONG: every "drop" there is a FEAT kind ("feat": {"kind": "drop", "size": 16}), a fall, not the drop
   action (lines 198-298). session_453_test WRONG: its "drop" is backfill.drop (:224-302).
   Missing, all of which issue a drop or discard: first_result_821_test.py:139 ("I drop the golden crown."),
   hour_run_819_test.py:347, outcome_prose_c102_test.py:130, placed_marker_c151_test.py:20, repair_keeps_843_test.py:197,
   209, support_axis_c199_test.py:138, reopen_declared_751_test.py:210 (discards "Old Iron Key": a key item),
   turn_counts_820_test.py:432 (asks the discard question). Correction: take the list from a grep of the actions, not the
   word "drop". R1.md:238 is the source of the two false entries.
A35 CLOSE. 3.6 "discard of a thing that is not a key item goes through on_drop, as it does today, so rows 7 to 14 hold for it
   too." Rows 10 and 11 are about a key item against a pack/hand thing, which on_drop decides. on_discard asks find_key
   first, before and after (inventory_actions.py:240; doc:650), so for discard a key item named always gets the question.
   Row 12's second half (key item found by a few letters) is also unchanged for discard. Rows 7, 8, 9, 13, 14 and the first
   half of 12 do hold. Correction: "rows 7 to 9, 12 (the pack part), 13 and 14 hold for it; 10 and 11 do not, because
   discard asks for a key item first".
A36 RIGHT. 3.7 store: "no item box here" when can_store false (:1088-1090); full box keeps rest with note (:1095-1098);
   count 0 means all (`intent.count or 99`, :1091); no narration today; "Stored" line names all taken out, printed even when
   nothing fitted (:1100 uses `item`, not the part that went). Row item id: take_item returns the pack item (same uid), and
   inv.add makes a stack with a new uid (inventory.py:222), so "the box gives it a new one" is right. The "reverse order in
   a multi-step line" follows from show_first placing the line before the first marker while the note stays held.
A37 RIGHT. 3.7 retrieve: the "already in your pack" note (:1103-1106) fires only when the reader named a thing
   ((intent.item or "").strip()); the line is printed after to_pack whatever it left (:1114-1116), naming the whole stack.
A38 RIGHT. 3.7 pick_up: coin word refused with the purse sum before take_object (:481-483); physical_item refused privately in
   take_object (:406-409); heavy/full write failed(...) then narrate (:417-424); none_here via told.say (:487-489); the last
   branch narrates scenery (:491-494). "On a tie the ground first": today ground wins on ANY partial match
   (inv.pick_up uses inv.find, score > 0), so the new rank can pick the loose thing: "a difference to rule" is right.
A39 RIGHT. Appendix A: the three kept strings match the handlers (inventory_actions.py:472, 1100, 1116). No result_* key is in
   data/rules/told.yaml now. Its header asks for several lines a kind. engine/told.py:35-37 only demands non-empty, so one
   line each passes the startup check. A new key in told.yaml moves the "data" hash (storage/statehash.py and
   data/rules/wording.yaml header; tools/sim/datahash_split_718_test.py:61).
A40 RIGHT. Appendix B changed rows: objects._STOP 25, here 208, carried 221, find 226, take 240, drop 259, change 275, same_thing
   60, _words 28; console.ledger 496, note 475, action_result 480; failed 2892; Stowed 27 (class line); on_discard 239;
   ledger.add 87, told 132; operation.transfer 188; prepare_step 2198, execute_deed 2155; hold 1898, owe_place 1921,
   line_mark 1917, release 1934; refuse 2851, refuse_for 2858; stood_standin 2066; failures.stood_lines 84; told.say 12;
   on_drop 451, on_pick_up 475, on_store 1085, on_retrieve 1102; take_object 398, carried_named 431, drop_object 437.
   All match. name_finds "near 1726": the def is 1690, the rewrite at 1726-1729. "failed ... No note, and the line is not
   halted" is right (world.py:2892-2900 only adds a row).
A41 CLOSE. 0.1 item 4 "One thing shows". In 3.3 the same mechanism shows in three readers (stand-in, recover_unshown,
   receipt_with_rows). Say "One thing shows, in three places".
A42 RIGHT. 3.1 rule 5 / 0.1: the key is storage/statehash.py data_hashes(): it hashes every file under data/ except replay,
   measured, runtime, tools (statehash.py:186-199, 212-238). A new data/rules/moves.yaml, or a new key in told.yaml (a
   new kind of line moves "data": wording.yaml header), moves it. Recordings store it (engine/recording.py:239); the fight
   fixtures compare it (tools/sim/fight_fixtures.py:369, 422); the goldens too (budget_data_459_test.py:94,
   isolation_456_test.py:127).
A43 CLOSE. 3.1 rule 5 names only "B3: moves.yaml, told.yaml". B2 also adds data/rules/results.yaml (doc:252), so B2 moves the
   key as well. Correction: "(B2: results.yaml; B3: moves.yaml, told.yaml)".
A44 RIGHT. Section 9 items 5 and 6 agree with 3.4 (six stand-in sentences), Appendix A (stood.left), 3.6 rows 7-14, 3.7.
A45 RIGHT. Section 10's three new rows agree with 3.3, 3.4 (six pairs land), 3.4 (look-up by id).
A46 NOT CHECKABLE. "The survey R1.md searched for every reader of a row outside tools/": I checked each reader the doc names
   and grepped for others (kind "gained"/"left", get("facts"), get("of")); I found none the doc misses, but "every" is
   R1's own claim.

====================================================================================================================
B. THE NEW PSEUDOCODE READ AS CODE
====================================================================================================================

B1 RIGHT. move("ground","pack").
   - Full pack. reach(("ground",)) finds the entry by uid; take_ground removes it and save_place stores that. put_in_pack:
     inv.add returns the whole item as leftover; leftover.quantity == item.quantity so kept = none; the `if leftover` branch
     loads the place afresh (load_place builds a new object each call, campaign.py:1125-1128, so it holds the removal),
     leaves it on the ground, saves, notes, writes a `left` row. Back in move: item = stowed.kept = none, so no line.
     Returns Moved([left row], none, ""). It matches the test row (doc:537).
   - Pack takes 2 of a stack of 5. inv.add tops up/adds stacks, leftover 3; kept = item with quantity 2; rows = [gained
     (label x2), left (label x3)], in that order; item = kept; line "Now in the pack: <x2 label>". Matches doc:538.
     Note the gained row's item uid is the ground stack's uid, not the uid of the pack stack that received it (as to_pack
     does today when not purchasing); `Moved.item.uid` is not an id in the pack.
   - Another character took it after binding: the look-up at the top finds no ref with that uid
     (reach("ground") reads the saved place) and returns Moved([], none, "gone") before anything is written. If it is
     taken between the look-up and take_ground, take_ground returns none and the same return is made without saving. Fine.
B2 RIGHT. move("pack","ground") bound in prepare_drop. The look-up reaches ("pack",) and finds the item by Item.uid.
   reach returns `it` from c.inventory itself (doc:173), and ws.player_of returns self.player (world.py:230-235), the same
   object `c` is taken from in move, so ref.thing IS the object in c.inventory. inv.take_item(bag, first, n)
   (engine/inventory.py:347-364): for a non-stack, bag.remove(first); for a stack, same_stack lots are reduced and a copy
   with quantity got is returned. It works. (It would also work on a copy for a non-stack, since pydantic == compares by
   value, but identity holds here.)
B3 RIGHT. move("hand","lying"). reach(("hand",)) calls objects.carried(ws.store, actor) = store.find_entities(kind="object",
   state="carried", owner=cid), which builds Entities afresh. ref.thing is therefore a fresh Entity, as drop_object's own
   `objects.carried(self.store, self.acting)` was (inventory_actions.py:440). objects.drop(store, e, place, minute) takes
   (store, Entity, place, minute): given a usable entity. The re-read also makes the move act on current state, not on the
   entity loaded at prepare time.
B4 RIGHT. on_discard "discard the torch", a torch in the pack, no key item. find_key(intent.item or text) returns none (a
   key item matches only when a word of the line sits inside its name). bind(among hand,pack) finds the torch (store "pack").
   intent._bound = b. on_drop calls holding.bound: b is not none, and `not b.whole_line or b.phrase == text` holds (when the
   reader named nothing, phrase is `text` itself, the same `text` on_discard passes on; when it named a thing,
   whole_line is false). So b is reused, with no second bind. b.ref.store is "pack", so the key branch is skipped; to =
   "ground"; move runs. A key item can never be chosen here: among excludes "key", and the reuse is of a Bound made from
   that among. One thing to guard: a stale _bound from prepare_drop (among hand,pack,key) is overwritten before on_drop runs, so
   that is safe; prepare_step runs no prepare for kind "discard" anyway.
B5 CLOSE. on_discard today against the new, by input (today = inventory_actions.py:239-250):
   a) A pack item named. Today: find_key none; inv.find(pack) true -> on_drop. Inside on_drop: refuse_key, then carried_named
      first (a thing in hand named in full beats the pack), then inv.take. New: bind ranks hand and pack together (rows 7-9,
      13, 14). Then as drop: a `left` row with facts and `of`, the "Left here" line first, salvage after (rows 1-6, 15-17).
   b) A thing in hand named in full. Today on_drop -> carried_named -> drop_object. New: bind picks it (ties go to hand);
      same words narrated, new row `of` (row 5) and the new engine line "Left lying here" (row 2). If the pack holds a
      FULLER name, the pack item now wins (row 7/9 shape), which today could not happen.
   c) A thing in hand matched only loosely (today's drop_object branch). Today: neither inv.find(pack) nor carried_named holds,
      so the `or drop_object(...)` in the test itself performs the drop (the call IS the drop), then `return`; on_drop is not
      called. New: resolve (one shared name word, or a 3-letter word inside a longer one) and then on_drop. Differences:
      (i) objects.find also scored the thing's description words (objects.py:226-237: 3 per name word, 1 per description
      word, needs 3), so a thing matched only by three description words is found today and not after (C1);
      (ii) when a pack item also matches loosely, today the pack item wins (inv.find true -> on_drop -> pack) and the
      new rank may pick either; (iii) the drop now writes the engine line and goes through on_drop's refusals.
   d) Nothing matching. Both: self.refuse("You don't have that."). Differences are only in what counts as matching
      (row 12: today a stray "i" matches "iron"; after, nothing).
   e) A word shared with a key item. Both ask the question first; find_key is unchanged (substring of the key's name).
      So rows 10 and 11 do not apply to discard (A35). Nothing changes here.
   Also: today the chain calls inv.find and carried_named twice; no effect. After, the refusal "You aren't carrying that."
   can also come out of a discard if the thing is gone between bind and move (new words in a discard, a race only).
   The doc's one list ("rows 7 to 14 hold") hides c(i) and c(ii) as separate cases; c(ii) is row 14's shape for hand/pack.
B6 RIGHT. bound() when prepare_drop ran with one text and on_drop is given another, the reader having named no thing:
   b.whole_line is true and b.phrase != text, so it rebinds with the new text, and returns that (it does not store it). When
   the reader named a thing, the binding is reused whatever text on_drop gets. Matches the real difference in
   world.py:2237 vs :3709 (A30). One residual: when the reader named no thing and prepare's text equals run_step's
   (no dropped steps, or a _source_clause both use), the same binding is reused; also right.
B7 CLOSE. No variable is used before it is set (item, rows initialised; stowed, taken, why_not set before use in their own
   branch) and every path ends in `return Moved(rows, item, "")` or an earlier return of the same type. Two soft spots:
   (a) the moves.yaml block is a commented table, not data: the row `lying -> pack: ""` and the field name `rule.line` in
   line_of are not given a shape. A builder who loads it as pair -> string would hit `rule.line` on a str. Say: "each row
   is {from, to, line}; line may be empty." (b) result(...) is called with `ref=ref.id` for left/carried rows: fine.
B8 CLOSE. Two places disagree or are silent. (1) move returns why_not "gone" for (ground, pack) and every pair (look-up at the
   top), but 3.7's pick_up row names only "heavy" and "full" for what the handler does, and 3.5's pattern says "<what this
   kind does today>", and today pick_up has no such case. Say what pick_up does on "gone" (suggest: the same refusal as
   when nothing is found). (2) 3.4's moves.yaml block lists (pack, box) and the test "Each pair in moves.yaml" would
   include it, while the text says it lands with `store`; make the block mark it "(lands with store)" in the test row too.
   Checked and consistent: 3.4 test rows against the pseudocode, 3.6 on_drop against 3.4 save, `holding.save` vs `save`.

====================================================================================================================
C. TRUE, BUT A BUILDER WOULD STILL BREAK SOMETHING
====================================================================================================================

C1 reach("lying") builds Ref(..., extra "") (doc:179-180). Today take_object finds with objects.find(here, words), which scores a
   thing's `data["what"]` description words too (engine/objects.py:226-237; score >= 3 needed, so three description words
   suffice). The new Ref drops them for lying and hand things; row 13 mentions only a tie in hand. Pick-up and drop by
   description alone stop working for loose things. Add to 3.2 Ref: extra = e.data["what"] for hand and lying, or list it as a
   difference to rule.
C2 name_finds renames only `gained` rows (combat_scene.py:1728). With facts, a `left` row of the same find (a find left on the
   ground for want of room: item uid = the find's uid, inventory_actions.py:83) also keeps the old facts.what, and it
   already keeps the old `say`. "One line: set facts.what beside say" covers gained only; say it covers `left` too or decide
   `left` stays out.
C3 The stood lines are fed a bare label (see A6). Also a stack gets "x3" in the sentence. A test row like "the stand-in names it"
   should pin the sentence, so the owner reads a real one.
C4 The fence scans WRITE_SCAN_DIRS (engine, scenes, npc, services; purity.py:37) by glob, non-recursive. The doc says "any other
   file". character/kit.py (inventory.append :136, equipment[...] :128) is outside; so are simbot.py and simlib.py. Decide
   whether the fence covers them, or write the dirs down.
C5 THING_EXEMPT is "(file, function)". The existing lists are "(file, the line as written)" (purity.py HP_EXEMPT) and
   "(file, function)" only for the ALLOWED sets (HP_ALLOWED_FUNCTIONS). Either works; say which, because
   thing_exempt_missing() needs the key to stay stable when lines move.
C6 Tests that drive drop and discard and must stay green, not in the doc's list: see A34. reopen_declared_751_test.py:210
   discards a KEY item ("Old Iron Key"): it is the case on_discard's find_key-first order protects.
C7 B2 also adds a data file (data/rules/results.yaml), so its re-stamp of the recordings, the fight fixtures and the goldens
   (A43) is due in B2, not only in B3.
C8 recover_unshown (world.py:1259) will now tell a saved gain and its overflow after a crash: it gets the same stood
   sentences with the same bare-label wording (A6) and the same "set down" sentence for loot that never reached the pack
   (3.3 bullet 2), so the owner's ruling on stood.left (section 9 item 5) should come before B2, not after.
