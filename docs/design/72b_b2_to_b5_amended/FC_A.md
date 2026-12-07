FC_A: fact check of docs/design/72b_b2_to_b5_amended.md, sections 1, 2, 4, 7, 8
Tree read: C:/Users/tstil/.codex/worktrees/meravia-trial-62/dnd_ai (codex/trial-62). Paths below are relative to it.
Doc = docs/design/72b_b2_to_b5_amended.md. Nothing was written in the tree (git status identical before and after).

SUMMARY
Findings: 50. RIGHT 28, CLOSE 15 (F11 counted here), WRONG 7 (B1, D1, F4 are one fault seen three times; so 5 faults), NOT CHECKABLE 0. Dropped for lack of a source I could confirm: 0.
(One WRONG, F5, rests on the call path through llm/gateway.py and engine/asked.py; I read both, I did not run them.)

Faults that would stop a builder or make the built code wrong, worst first:
 1. D1/B1/F4: Ref.owner is the actor for EVERY store (doc 2), but Credit/Debit.owner is "" for ground and lying. bind's "just"
    key (owner, store, place, id) therefore never matches a ground or lying Ref, so "handed on" never fires for pick_up after a
    drop, i.e. trace 1 step 7 fails as written. The script hides it by listing ground Refs with owner "". I ran both.
 2. E1: move() opens with `if actor_id != ws.acting`. tools/sim/acting_character_630_test.py:137-139 fails any function with a
    parameter actor_id that reads ws.acting (players_read(also=("place","acting"))), and it scans engine/ (game_files).
    The line is also redundant: ws.player_of(actor_id) raises ValueError for any other id (scenes/world.py:233-234).
 3. F2: section 7 says step 10 is what FACTS 4 shows. It is not. FACTS 4 drops B and ends "A x5, B x1"; the doc binds A
    (ref is A) and ends "A x3, B x3". The doc's own hand-walk is right for A, but it is not measured.
 4. F5: section 8 step 3 (and S_MOVE 6) say authorized() makes its model call inside the operation. It does not: it passes
    outside=True and asked.wanted() is true for any task inside a restartable operation, so it raises NeedAnswer and is asked
    outside the transaction. The "prepare_give" advice rests on a wrong premise.
 5. C1: "as every handler reaches it today" (take_item by its default path) is false: on_use, the tome reader, folio_seal and
    shared_support call it with exact=True.
 6. E2: pseudocode `for uid, k in credited` iterates a dict's keys (needs .items()); E3: a ground->pack move with nothing
    delivered is still added to op.moved, against 4.5's own test; E6: the 4.4 check cannot run as written on the none cases.

======================================================================================================================
A. THE FACTS MADE AGAIN
======================================================================================================================
A1 RIGHT. I copied lines 120-621 of FACTS.md (the python block) to scratchpad/b25/recheck_a/b25_facts.py and ran it from the
   worktree root with PYTHONUTF8=1. Exit 0, no stderr. Output sections 1 to 4 (everything before "## The script") equals
   FACTS.md lines 1-115 after stripping CR: no differing row, no differing id (new1.. all match). The only difference is one
   trailing blank line (the file has the heading "## The script" after a blank line of its own). The whole output file also
   matches FACTS.md apart from CRLF.
A2 RIGHT. `git status --short` before and after: identical (only the two untracked 72b paths).

======================================================================================================================
B. THE SCRIPT AGAINST THE PSEUDOCODE
======================================================================================================================
B1 WRONG (script differs from the doc, and the doc is the one that breaks). Script line 546 / 559 etc.: ground Refs are made
   by item_ref("", "ground", HERE, it), owner "". Doc section 2: "Every Ref it builds gets owner = actor_id", so reach would
   build the ground Ref with owner = actor. bind compares (owner, store, place, id) of each Credit (Credit("", "ground", here,..)
   in the (pack, ground) branch, doc 4.2 line 343) with the Refs. I ran bind on the same pick_up case both ways
   (scratchpad/b25/recheck_a/probe.py): ground Ref owner "hero" -> ("nothing"); owner "" -> "the one thing the step before put there".
   The same holds for lying (Credit("", "lying", here, ..) at doc line 383, 391) and for pick-up after hand set-down.
   Fix (smallest): in section 2 say Ref.owner is the actor for "hand", "pack", "worn", "key" and "" for "ground" and "lying";
   in move change line 321 to `if ref.owner not in ("", actor_id): raise ValueError`.
B2 RIGHT. take_lots: script 167-184 = doc 296-306 step for step (first, others in bag order, k = min(quantity, left), source taken
   before the take, take_item(exact=True), skip on none). Only the parameter name differs (spill / reach_to).
B3 RIGHT. like: same three-way rule. The script's else-branch also treats any unknown value as "like"; the doc raises nothing
   either. No behaviour difference for the three values.
B4 RIGHT, with a note. merged (script 187-196) = doc 311-312. The script mutates the kept piece's quantity (a pack lot already removed
   from the pack, harmless). Note: merging has no stack cap: dropping 12 torches from two stacks of 10 gives one ground entry
   of 12 (probe.py: [('A', 12)]) where a stack holds 10. Harmless to the ground (add re-splits on pick-up) but the doc's
   "one entry of five" wording should not be read as "at most a stack".
B5 RIGHT. take_from_ground: script 199-210 = doc 283-290 (ground_items first, find by uid, remove whole or reduce, same returns).
B6 RIGHT for the lots, CLOSE as a picture of the branch. drop (script 213-223) does to the pack and the ground exactly what the
   ("pack","ground") branch does to them: same take_lots, same Debit order and source ids, same merged, same
   inventory.leave_on_ground, same Credit ids and counts, same Transfer.  What it leaves out (all outside "the lots"): the
   `held` re-look through reach (the script's "gone" comes from take_lots returning [] instead), load_place/save_place/save,
   operation.transfer, the rows. One real difference: the doc branch sets why "" when delivered < asked; the script also "".
   They agree. So "exactly" holds for the lots.
B7 RIGHT. pick_up (script 226-240) = ("ground","pack") lots behaviour: ground_items lookup, inventory.add with credited,
   delivered = sum(credited), take_from_ground only for what was delivered, same Debit/Credit/things, why "no_room" iff leftover.
   It passes `capacity` where the doc passes ws.pack_slots(); it asks asked = lying.quantity as the doc does.
B8 CLOSE. give (script 243-254) is not a branch of move and section 8 pseudocodes none. It wraps inventory.move_lots; the why
   strings "gone", "no_room", "short" are the script author's (decided from plan_lot_move's "capacity"). Section 8 only says
   "delivered 0 with its why". As a picture of section 8 it is fair for lots (reach "same", all or nothing, chosen lot first,
   new id for a part, no top-up of the resident's stack: FACTS 1 "They hold a stack" shows that), but it does not show
   possession_givers, the notice, the hire path (move_lots(c.inventory, [], ...) into a throw-away list,
   scenes/inventory_actions.py:788) or the resident's capacity (R["pack_slots"], line 1061, not ws.pack_slots()).
   Fix: add to section 8 step 4 "the resident's capacity is the rule's pack_slots, not the giver's perks".
B9 CLOSE. status: script function = doc rule. The doc lists `status` among Transfer's fields (line 126) but every constructor
   call (lines 344, 371, 383...) passes seven values and none for status. Fix: "status: computed, not stored".
B10 CLOSE. bind: script 317-330 = doc 509-521 in logic (named/phrase, just, reorder, resolve, verbs, handed, one). Differences:
   (a) the script takes refs and `earlier` as arguments (the doc calls reach and earlier(ws)); (b) the how string is
   "the one thing the step before put there" where the doc says "handed on"; (c) the doc's `r is in just` compares a Ref with a
   tuple of four; the script uses key_of(r). Fix: write `key(r) in just` in the doc. (The real divergence is B1.)
B11 RIGHT. resolve (294-309), words (277-279), stem (266-274), same_lot (289-291), SMALL (262-263) = doc 72a section 3 pseudocode as
   amended by 72b section 2 (same_lot now compares (owner, store, place); script SMALL has the 18 words of 72a). Checked
   stem("leave")="leaf" is still dropped through the raw word test (72a 3.1).

======================================================================================================================
C. SECTION 1
======================================================================================================================
C1 WRONG. "take_item, as every handler reaches it today, does not take from the stack that was chosen" and "FACTS 1 ... what
   on_drop, on_store and on_retrieve use". True for those three: inventory.take ends in take_item(bag, first, count) with no
   exact (engine/inventory.py:268-271; callers scenes/inventory_actions.py:460, 1091, 1110; also 791, 974, field_actions.py:562,
   services/fight.py:904, shop_actions.py:518 which calls take_item(pack, item, count) directly). Not true for every handler:
   exact=True is used at scenes/inventory_actions.py:316 (on_use, when a lot was bound: `if returned is not None`),
   scenes/spell_actions.py:119 (tome reading, `if exact`), engine/folio_seal.py:259 and engine/shared_support.py:328.
   Fix: "as the drop, store, retrieve, give-to-hire and sale handlers reach it (the default path); use, tome reading and two
   engine modules already ask for exact=True".
C2 RIGHT. take_item default path walks `bag` in order over same_stack stacks and returns first.model_copy(quantity=got), i.e. the
   chosen stack's id (inventory.py:352-364). The four table rows match FACTS 1 (re-run, identical).
C3 RIGHT. exact=True: move_lots(bag, [], first.uid, count, 1, eligible_uids={first.uid}) (inventory.py:349-351): a part gets
   streams.new_id(10) (333), a whole lot keeps its object and id (331); count > lot -> plan_lot_move returns "unavailable"
   (313-314) -> None.
C4 RIGHT. add: tops up same_stack stacks under their ids (213-220), the rest in new stacks with new uids (221-227, 223), origin
   ignored by same_stack (185), so a boar's unit added to a wolf's stack becomes the wolf's (FACTS 1 last row).
C5 RIGHT. "today only a purchase asks for credited": the only caller passing credited= is to_pack,
   scenes/inventory_actions.py:66 (`{} if getattr(operation.current(), "purchase_rule", None) else None`). grep of the whole tree
   for credited= outside tools/sim finds nothing else (purchase_writes.py:389 is a local name).
C6 RIGHT, incomplete. "A gift to a resident uses move_lots today": inventory_actions.py:1061 (give_goods). Others that use it:
   custody_return.py:337 (taking back from a resident), shared_support.py:168, guild_actions.py:716, inventory_actions.py:788
   (a hire's gift, into a throw-away list), take_item(exact=True) (inventory.py:350), folio_seal test. plan_lot_move alone:
   custody_give.py:130, custody_return.py:304, quest_handover.py:54. Section 1 says "a gift uses it", which is true; it should
   not suggest the gift is the only user.
C7 RIGHT. move_lots description: takes the chosen lot first, reaches only to interchangeable_lots (plan_lot_move 297-299),
   changes nothing unless all can move (323-325), keeps each lot's own copy (336 deep copy), returns the lots as put in the
   destination (343-344).

======================================================================================================================
D. SECTION 2
======================================================================================================================
D1 WRONG. Ref.owner "the actor_id given to reach" for all stores, Debit.owner "'' for the ground and for loose things" (doc 111)
   and the (pack, ground) etc. Credits with owner "": the three definitions disagree for ground and lying (see B1).
   Fix as B1.
D2 CLOSE. "a Ref for the ground or for a loose thing gets place = player.location". A thing in hand is also a loose thing
   (objects.carried). Doc Ref (line 96) and Credit (hand) say place "" for "hand". Fix: "a Ref for 'ground' or 'lying'".
D3 CLOSE. "Two changes ... Nothing else in doc 72a changes." They do not suffice as stated: doc 72a's reach builds
   Ref("hand", e.ref, e.name, "", 1, e, "") and item_ref(store, it, slot) positionally; 72b puts owner and place before and
   inside the field order (owner, store, place, id, ...). Every constructor call in reach and item_ref changes signature
   (the script's item_ref(owner, store, place, it) is the only place that says so). slot is already set by 72a for "worn"
   (item_ref("worn", it, slot)); nothing new needed. Fix: add the new item_ref signature and say the field order changed.
D4 CLOSE. Found: ref, also (a tuple in 72b; 72a builds a list). Fine, but Bound.also is a tuple too: pick one. Fields all used:
   ref/also by bind; Transfer.rows is never read by any pseudocode of 4/5/6; Ref.slot is read by no pseudocode of 4/5.
   Not faults, but "no field unused" does not hold for Transfer.rows and Ref.slot in these sections.
D5 CLOSE. "What a caller does with Found" vs inventory.find(unambiguous=True) (inventory.py:246-259): find scores substring hits
   and flags a tie only when the tied item is not interchangeable_lots with the current best (257). Two pieces of gear alike
   in all but their id are therefore ambiguous to find() today (interchangeable_lots needs stack_size>1) but never in `also`
   (72a, inventory.alike). So "An action that today asks unambiguous and gets nothing on a tie refuses when also is not empty"
   is not the same rule: two identical swords refuse today and proceed after. Also the two rank differently (full name beats
   longer-name listed first in resolve; find is a score).
   Fix: add "except two pieces of gear alike in all but their id, which find() refuses today and resolve does not".
D6 RIGHT. Debit/Credit/Transfer field lists match every use in 4.2 (Debit(actor_id, "pack", "", source, k): five fields;
   Credit same; Transfer positional seven values asked, delivered, debits, credits, things, why, rows).

======================================================================================================================
E. SECTION 4, THE MOVER
======================================================================================================================
Existing functions (existence, module, argument order, return used):
E-ok RIGHT. inventory.take_item(bag, first, count, *, exact) 347; leave_on_ground(state, item, now) 420; ground_items(state, now)
   413; add(bag, item, capacity, *, credited) 209 returns Item|None; label 188; is_good 119 (returns "" / id / "material:id");
   GOODS 52 (dict); make_good(good_id, quantity=1) 171; RULES["ground_days"] = 3 (data/rules/inventory.yaml:5);
   objects.take(store, e, cid, minute) -> "" | "heavy" | "full" (objects.py:240); objects.drop(store, e, place, minute) 259;
   objects.change(store, e, to, minute, why="", *, ...) 275 (positional why ok; "gone" is a legal move);
   operation.transfer(actor_id, flow, name, row=None) operation.py:188; operation.current() 229;
   told.say(kind, n=0, **facts) told.py:12 (upper-cases the first letter); store.load_place / save_place (campaign.py 1125, 1130);
   ws.pack_slots() scenes/passive_hooks.py:186 (reads the scene's perks and companion); ws.player_of scenes/world.py:230
   (raises ValueError for any id but ws.acting); ws.acting 196; ws.minutes 266; ws.line_ops (world.py:131, actor register).
E-char RIGHT. ws.store.character_rows (storage/campaign.py:660-674) is a context manager yielding a bool (True/False), not a
   collection; the doc's `as mine` / `if not mine` works. It sets the _player_row contextvar to `row` (the actor's own slot, or
   FIRST when the actor has no row of its own and FIRST's stored character id equals actor_id: the renamed first character)
   and resets it on exit. save_player(player) with who=None writes slot = active_player_slot = that row (campaign.py:740).
   So save() writes the acting character's row, also for a renamed first character. If the stored id differs it yields False
   and save raises ValueError (after the pack was changed in memory and, in the ground branch, the place already saved: the
   operation's rollback must take that back).
E1 WRONG. move() line 320: `if actor_id != ws.acting: raise ValueError`. tools/sim/acting_character_630_test.py:130-141 walks every
   file of game_files() and fails any function with a parameter named actor_id that reads ws.player, ws.place or ws.acting
   (tools/sim/player_reads.py:25-28). engine/holding.py is such a file; 72a section 2 says the same for reach. The line is also
   redundant: reach and ws.player_of(actor_id) (line 325) already raise ValueError for any other id.
   Fix: delete line 320, keep "rule 4" prose saying ws.player_of is the guard (and that pack_slots reads the scene's own
   character, so a second character is refused there).
E2 CLOSE. (ground, pack) lines 373 and 408: `[ Credit(actor_id, "pack", "", uid, k) for uid, k in credited ]`; credited is a dict
   (inventory.add fills it, doc line 349 `credited = {}`). Iterating a dict gives keys. Needs `credited.items()` (the script
   has it, line 238).
E3 CLOSE. 4.5 says "Each move adds one Transfer to op.moved; a move that returned 'gone' adds none", and 4.3 that op.moved tells
   a later step what was "really moved". In ("ground","pack") with no room, delivered is 0 and the code falls through to
   `op.moved.append(t)` (line 411): a Transfer with no credits is stored. Harmless for `earlier` (it reads credits) but the
   other no-move exits (gone, heavy/full, lying->pack no_room) return before the append. Fix: `if t.delivered:` before the
   append, or say "every move that did not return early".
E4 CLOSE. Transfer.why for a drop that moves less than asked ("same" reach, or more than held): the pseudocode sets "" (line 344),
   FACTS 2 prints no why for those rows, but section 2 lists "short" among the whys and the script's give uses it. State that a
   part drop has why "" and status "part" only.
E5 RIGHT. Hand-walks of each branch (variables used before set: none; every path that reaches the end has t):
   (pack,ground): all ok, part ok (status part), none -> early "gone", gone ok. A lot whose take_item(exact) returns None for
     a non-stacking lot asked for more than one (plan_lot_move 300-301) also yields got == [] and is reported "gone" (edge).
   (ground,pack): all ok (delivered = asked, leftover none); part ok (gained + left rows, why no_room); none: delivered 0, no
     save (nothing changed, add changed nothing when credited is empty), `left` row + note, t built and appended (E3);
     gone ok (asked 1).
   (lying,hand): all ok; none (heavy/full) returns before any write; gone ok.
   (hand,lying): all ok; gone ok; no failure mode.
   (lying,pack): all ok; none (no_room, add leaves the pack alone for a quantity-1 good); gone ok. The raise for a non-good
     happens before any write.
   Saves: each branch saves what it changed (place + player; entities are written by objects.*; hand moves save no player,
   as today).
E6 CLOSE. 4.4 "for every case of FACTS 2 ... assert the first Debit is the chosen lot": the FACTS 2 cases "lot is gone", "no
   room", "short" have no Debit; the assertion indexes an empty tuple. And FACTS 2 includes the five "give" rows, which no
   pair of 4.1 can play (there is no (pack, possessions) pair). Fix: "for every case that moved something, and every drop and
   pick-up case of FACTS 2". All other assertions pass for the pseudocode on the cases I hand-walked (drop all, part,
   merged, pick-up all, part; gone/none trivially).
E7 RIGHT. data/rules/told.yaml has none of result_left, result_dropped, result_carried, result_gained (grep). Today's line is
   scenes/inventory_actions.py:472: f"Left here: {inv.label(item)}. Items left behind vanish after {R['ground_days']} days."
   (R = inv.RULES, line 18): word for word as in 4.1. "Three new lines": doc 72 section 11 (appendix A, lines 970-978) lists
   result_left "Left lying here: {what}.", result_carried "Now in hand: {what}.", result_gained "Now in the pack: {what}." Names
   agree. (Doc 72 says "all six are new keys" counting store and retrieve; 72b builds four: consistent with its own 4.1.)
   told.say needs a LIST of lines per key (told.py:14, problems() 34): the doc's "one line each" is fine if written as a
   one-item list; moves.yaml `from`/`to` keys are safe YAML.
E8 CLOSE. Differences from today's handlers beyond 4.3 and 6.3 (stores, saves, notes, row fields, transfers):
   on_drop / drop_object:
   - on_drop step 2, `intent._material_object` (scenes/material_declaration.py:219, object_inspection.py:331 set it today, so it
     is live on this branch): the new on_drop has no branch for it. 6.1 says "leaves in stage 0" but 6.2/6.3 list no
     difference and 6.5 skips it only by "each step but the second".
   - Today's step-1 key refusal runs only when the pack has no match (refuse_key, inventory_actions.py:143-151); new code
     ranks key items with hand and pack (6.3 admits two cases).
   - Today drop of a pack item saves place before player and prints the line after both; the new line is held first (admitted).
   take_object (for the (lying, hand) and (lying, pack) branches; pick_up is not moved in B5, so these are not in 6.3):
   - take_object refuses a "physical_item" thing before anything (inventory_actions.py:406-409): the branch has no such check
     (objects.take itself has a physical_item case, objects.py:251). A later handler must keep that refusal.
   - On heavy/full today calls self.failed(self.acting, why=why) (f839) and narrates the held list (419-424): the mover says
     "No row from the mover"; the handler must add both.
   - For a good, today objects.change THEN to_pack, where an overflow is laid on the ground as a new entry and the loose thing
     is gone; the branch refuses and leaves the thing lying (4.5 row names it, 4.3 does not).
   to_pack / on_pick_up (ground, pack): `gained` now always carries lots and quantities (today only under purchase_rule,
   inventory_actions.py:66-73) and `of`; the "Now in the pack" engine line is new (today on_pick_up prints no line).
   These are the pick-up kinds' own differences, to be named in their build, but section 9 says "each with its own differences
   named" and nothing here lists them.
E9 RIGHT. 4.3 sentences: "5 torches from two stacks lie as one of five; five venison lie as three and two" = FACTS 2 rows 3 and 5;
   "today the whole entry is taken off the ground and what does not fit is laid down again as a new entry with a new start" =
   pick_up (inventory.py:425-435) then to_pack 78-85 (leave_on_ground with self.minutes; the leftover keeps the uid);
   "Today's default path mints none for a drop" true (take_item default mints nothing; model_copy keeps the uid);
   "save_player with no slot writes the active row, the first character's for any other" true (campaign.py:740, default
   ContextVar FIRST at 324).
E10 CLOSE. The 4.5 rows: could a builder write each? Yes for all but two. "The fence's two lists are empty (doc 72, 3.4)" depends on a
   list that exists only in doc 72; and "the check of meaning ... over every case" is E6. Would the pseudocode pass them? Rows
   1-5, 7-9, 11-14 pass by hand-walk; row 7 (the part pick-up: one gained and one left row, status part, why no_room) passes;
   row 13 passes only after E3 is fixed for the "none" case; row about "second character raises" passes through
   ws.player_of even without line 320.

======================================================================================================================
F. SECTIONS 7 AND 8
======================================================================================================================
F1 RIGHT. Step 1 bind: I ran the script's bind on two torch stacks with item "torches": ref A, also [], "by name" (probe.py).
   (Not in FACTS 3, so the doc's step 1 is run now by me, not measured in FACTS.)
F2 WRONG. "The script ran the parts that need no scene [measured: FACTS 4]" and step 10: "Pack: A x3, B x3". FACTS 4 (and the
   script lines 573-583) drops 2 of B ("drops two of B"), shows Debits "hero's pack, B x2" and ends "Pack: A x5, B x1. Ground:
   bare" (the pick-up tops up A). The doc's steps 2 and 5 drop A (debit A x2) and step 10 ends A x3, B x3. I ran the drop of
   A: "Debits: hero's pack, A x2 ... A x1, B x3", and the pick-up then tops A up to x3, so the doc's hand-walk is right,
   but neither FACTS 4 nor any measurement shows it. Fix: change script line 575 to drop the bound ref (A), re-run, re-paste
   FACTS 4; or say in section 7 "FACTS 4 drops B; dropping A gives A x3, B x3".
F3 RIGHT. Step 4 line: told.say("result_dropped", 0, what="torch x2", days=3) = "Left here: torch x2. Items left behind vanish
   after 3 days." (inv.label(piece) is "torch x2": checked with scratchpad/b25/recheck_a/lbl.py; ground_days is 3).
F4 WRONG (follows from B1). Step 7: "earlier gives the one credit: new1 on the ground here. bind for pick_up ... ref is new1,
   handed on." With the doc's own rule (the ground Ref's owner is the actor) the credit's owner "" does not match: bind returns
   "nothing" (probe.py). Fix as B1.
F5 WRONG. Section 8 step 3: "custody_give.authorized, which calls the model inside the operation, through a task that is not
   one of those asked outside the transaction [read: S_MOVE 6]". The call is generate("audit_compare", ..., outside=True)
   (scenes/custody_give.py:73-75). llm/gateway.py:204 sends any call made inside a restartable operation to asked.call when
   asked.wanted(task); asked.wanted is `return _here() is not None` ("any task, inside a restartable operation",
   engine/asked.py:164-166), not a test of the asked_outside list (S_MOVE 6's "asked.wanted is false for audit_compare" is
   wrong). asked.call raises NeedAnswer when `outside or task in tasks()` (asked.py:144-145). execute_deed runs the action in
   asked_operation("action:give", ...) (scenes/world.py:2193), so the give's audit_compare is asked with no transaction open
   and the operation runs again. audit_compare is indeed absent from budget.yaml asked_outside (lines 31-41) and the
   note_legacy residue (gateway.py:213) is not reached. So f470 is already kept for this call. Fix: replace the sentence by
   "calls the model through outside=True, so the operation stands down and runs again (asked.call); it is not part of the
   f470 residue", and drop "f470 wants it asked before the transaction ... prepare_give" (the compound path already has
   prepare_give, inventory_actions.py:861-864, which calls custody_give.prepare before the operation).
F6 CLOSE. Step 2 "When the goods are wanted for a contract the game asks first": contract_asks (inventory_actions.py:980-1003)
   asks only when the goods are given to someone who does not pay for the contract or too few (`not (pays and ready)`); to the
   payer with enough, it hands in (991-996). The question keeps target, item name, count and text (1000-1002) and the answer
   builds an ActionIntent from them (on_answer_give_wanted 1032) then give_goods(confirmed=True) (1041): all right.
   "a resident who has left is refused" right (1037-1040, "There's no one here to give that to."). Fix: "asks first when the
   goods are for a contract and are not being handed to its payer in full".
F7 RIGHT. Step 1: give_goods asks inv.find(pack, ..., unambiguous=True) (1052); on None refuses "Kept." if inv.find(pack, ..)
   finds something, else "You aren't carrying that." (1053-1055). FACTS 4: bind gives A (wolf), also B (boar).
F8 RIGHT. Steps 4, 7, 8: move_lots, possession_givers, known_givers, save_npc, save_player, notice(Gift) (1060-1077);
   failure -> refuse("Kept."), no row (1062-1064); custody moves before the recipient answers (docstring 1045, order 1061-
   1086). FACTS 4's venison rows (new1 x2 from a boar, no room, gone) = the printed numbers.
F9 RIGHT. Step 5: the `given` row is written only `if getattr(intent, "_compound", None)` (inventory_actions.py:1080-1082, with
   of, to, item, count, lots, told=True); the ordinary path prints console.ledger("Gave ...") (1083) with no row. (give_to_hire
   writes its own `given` row always, 816, with of/item/count only if held was passed.)
F10 RIGHT. "A hired companion": a hurt hire uses a healing gift at once (799-804); any other is a label in m["given"], last 10
   (806-807); nothing there can be taken back.
F11 RIGHT/CLOSE. The three "if" paragraphs of section 7: gone -> nothing(2, "gone"), nothing written, no op.moved entry, on_drop
   refuses "You aren't carrying that." (6.2 line 630), step 2 has no credit and binds nothing: what the pseudocode does. (The
   "another character took it" cause cannot happen between bind and move inside one operation today; with several
   characters it needs the operation to be interleaved. [mine]) The other two paragraphs rest on section 3 (not checked
   here): the "shown" mark and the stand-in filters.
F12 RIGHT. Section 7 step 8 "The pack takes both, on top of stack A": add tops A from x1 to x3 (A x3 once A was dropped by 2)
   with credited {A: 2}; step 9 `gained` item A, count 2, lots [A]: matches the pseudocode lines 357-360.

======================================================================================================================
Tally: 50 findings. RIGHT 28, CLOSE 15, WRONG 7 (5 distinct faults: owner mismatch, C1, E1, F2, F5), NOT CHECKABLE 0.
