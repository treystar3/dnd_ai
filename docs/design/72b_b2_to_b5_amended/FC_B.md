FC_B: fact check of docs/design/72b_b2_to_b5_amended.md, sections 3, 5, 6, 9, 10, 11 (and a pass over the whole for E)
Tree read: C:/Users/tstil/.codex/worktrees/meravia-trial-62/dnd_ai (codex/trial-62). Nothing in the repository was changed.
Run: one read-only import of engine.actions (verbs), and the script text of FACTS.md copied to the scratch folder and run
(stdout only) to see whether FACTS 3 reproduces. It does.
Paths below are relative to the tree. "doc N" means 72b line N.

SUMMARY
  WRONG 5, CLOSE 16, RIGHT 22. One claim not checkable (placed_marker_c151_test, C8). Dropped: none of the claims I made;
  what I did not do: read S_MOVE sections 1 to 7 end to end (I checked what matters against the code itself).

Faults that would stop a builder or make the built code wrong, worst first:
  1. B4  bind's "just" test never matches a ground or lying thing: Ref.owner is the actor (doc 129-131) but a Credit for the
         ground has owner "" (doc 113-117, 343). FACTS 3 hid it by building ground refs with owner "". Trace 1 step 7 fails.
  2. B8  tools/sim/intent_fields_646_test.py is missing from 6.4. After B5, on_drop reads no intent.item by its source, so the
         test (found != declared) fails. Every handler built to the 5.0 shape will do the same.
  3. C6  6.3 says at recovery after a crash the page reads "Left here" then "You manage it." It does not: recovery makes no
         line when no row is left (world.py:1260). The doc's own trace 1 and test 6.5 say "shown once", so 6.3 contradicts them.
  4. A1  3.1 says held is the one place that adds to op.held. Three other places append, and flush cuts and re-adds.
  5. A13 outcome_prose.read has two places that take rows, not one (143-144 and 156-157).
  6. D3  CHECKS.md, cited in the Status and in section 11, does not exist in the folder.

=====================================================================================================
A. SECTION 3, BUILD B2
=====================================================================================================

A1  WRONG  3.1 "It is the one place that adds to two lists on the operation: op.held ... and op.lines".
    True for op.lines: only scenes/world.py:1910. False for op.held. Also appended directly: owe_place world.py:1926
    (marker), show_waiting world.py:2008 ("waited"), mark_passage world.py:2027 (marker). flush cuts and re-adds:
    world.py:4196 (del op.held[place:]) and 4217 (op.held.extend(after)); give_back resets it, world.py:2443.
    S_OUT summary 1 says this correctly ("marker and waited entries are appended to op.held directly"); doc 3.1 and 3.3
    ("the one closure that adds to the lists") contradict their own survey.
    Fix: 3.1 "It is the one place that adds a line: op.lines, and the entries of op.held that have one. Markers and
    "waited" entries are added directly (owe_place, mark_passage, show_waiting), and flush cuts and re-adds the tail."
    Fix 3.3 bullet 1 the same way ("the one closure that adds a line to either list").

A2  RIGHT  "Three kinds of entry in op.held have no line: a marker, a waited entry, the fight pane's two calls".
    Closure appends a line for every HELD name except PANE (world.py:1908-1910; PANE = combat_state, combat_panel,
    world.py:1707). marker and waited never go through the closure. Entries of HELD that do have a line include
    inventory_observation (world.py:1706).

A3  RIGHT  "a key put on a row before the commit is saved with it", "what the recovery reads".
    ledger.add keeps one dict in op.rows and mine.rows (engine/ledger.py:96-106). Operation.record() copies the list, not
    the dicts (engine/operation.py:83). commit_operation json-dumps it inside the commit (storage/campaign.py:935,943),
    which is after the body. recover_unshown reads the saved record: store.find_operation(op_id)["rows"] (world.py:1258-1259).

A4  CLOSE  3.1 "A later step of a line of several steps begins with a marker".
    Only when collecting and an earlier passage is still pending: hold() calls owe_place if `self.collecting and self.pending`
    (world.py:1912). A later step after a step that narrated nothing has no marker at its start.
    Fix: "begins with a marker when an earlier step's passage is still to tell".

A5  RIGHT  result: `row = ledger.add(kind, facts, of=of, **fields)` returns the kept dict (ledger.py:96-106); keys set on
    it later are seen by op.rows, the turn's rows and the saved record.

A6  CLOSE  fields named line/note/cause.
    They cannot reach ledger.add: they are result's own named parameters. A field named "kind" or "facts" would raise
    TypeError (add(kind, facts=None, **fields)); "op" would be overwritten (ledger.py:97-99). Also: with both line and note,
    row["shown"] is overwritten by the note (doc 171-179). Fix: say shown holds the last of the two, or set it once.

A7  RIGHT  console.ledger is held while an operation is open (hold installs the closure on the channel, world.py:1905-1911,
    1780) and prints at once when none is (console.ledger is the plain door, ui/console.py:496).

A8  CLOSE  "Could anything other than the ledger call inside result see op.first_next true".
    Only the closure for name "ledger", reached through the door (ui/console.py:302-349); the closure clears the flag itself.
    Not safe: the pseudocode has no try/finally, so if console.ledger raises, first_next stays True on that op. The op is
    normally rolled back (world.py:1882-1893) so the harm is small, but a handler that catches the error leaves the flag set.
    Fix: wrap the call in try/finally and clear the flag there.

A9  RIGHT  The rewritten closure. Today's: append, tally (op.repairs.update(console.take_tally())), pane early return with
    `ch.windowed if _name == "combat_state" else None`, then the text (turnlog._shown_text for SHOWN_KINDS, else join)
    (world.py:1905-1910). The pseudocode keeps all four in the same order with the insert in front.
    Hand walk, op.held = [waited, note, marker, narrate], op.lines = [note, narrate]: m = 2, held becomes
    [waited, note, ledger, marker, narrate]; lines_before(op,2) = 1 (the note; waited has none); lines becomes
    [note, ledger, narrate]. In step. Marker at index 0: insert(0), lines_before 0: fine. No marker: append: fine.
    Known out of step after flush (3.3 caution) is true: flush deletes held entries and re-adds them behind the passage
    (world.py:4196-4217) while op.lines is untouched. op.lines is read by nothing but the save (A16).

A10 CLOSE  first_marker takes the first marker of ANY kind; line_mark (world.py:1917-1919) takes the first of kind "line".
    That agrees with release (world.py:1945-1958 treats every kind as a marker), so it is the right choice, but the doc does
    not say it differs from line_mark and a builder may reuse line_mark by habit. In a single action the marker is of kind
    "passage" (mark_passage, world.py:4518), which line_mark would miss. Fix: one sentence: "any marker, not only the
    line's (unlike line_mark)".

A11 CLOSE  `moved: list = []` and `first_next: bool = False` on Operation (doc 163-165). Operation is a @dataclass
    (engine/operation.py:29); a list default must be field(default_factory=list) or the class raises ValueError at import.
    record() builds an explicit dict (operation.py:80-95), so "not saved" is true. Fix: write the default_factory form.

A12 RIGHT  The five-readers table as to what each does today:
    stood_standin world.py:2066-2072 (rows of the turn with facts and not told; none gives stood_any). line_standin
    world.py:2545-2550 (returns [] when line_failed and no such row). recover_unshown world.py:1257-1262 (rows of the saved
    record with facts, only when `untold`). receipt_with_rows trade_narration.py:380-401 (row with facts that is not the
    purchase's own; the filter goes at the final elif, line 397). Each takes one added condition at one place EXCEPT the
    fifth (A13). Effects claimed: line_standin returns nothing when the only fact rows are shown (filter at 2548 and the
    fall-through to stood_standin); stood_standin gives stood_any when all are shown (2072); recovery makes no line from a
    shown row (1259).

A13 CLOSE  `read`, engine/outcome_prose.py: "Collects the untold rows of the turn's transfers". It collects from two places:
    line 143-144 (rows with passage_only and facts, not told) and 156-157 (rows named by op.transfers; it builds a NEW dict
    {"kind","facts":{"what": what}} from them, not the row). The filter is needed at both, or at 143 only if passage_only
    rows are shown by result (they are not, today). Fix: "one filter in each of its two loops (lines 143 and 156)". The
    consumer of facts.untold is show_conflict (world.py:4604), which is not a sixth reader.

A14 RIGHT  No sixth reader. Searched every `.get("facts")`/`["facts"]` and every stood_lines caller:
    custody_return.py:353 (row it just made, marks it told itself), work_actions.py:276, world.py:4574 (synthetic rows),
    failures.py:93, world.py:4604 (through read). interpreter_context.accumulate (engine/interpreter_context.py:124-130) reads
    row say/facts.what for the reader's recent turns: it is not a line for the player and a shown key changes nothing there.
    Whole rows are compared: engine/recording.py:406-410 (ops rows, ledger.last()) and tools/rerun.py:448-453. A new `shown`
    or `cause` key shows in any recording that holds a result row; none holds one now (C9), and B2 has no caller of result.
    Nothing reads a row key named shown or cause today (grep: no hits in engine, scenes, storage, ui other than unrelated).

A15 RIGHT  3.3 "at least seven places" for a new kind of output: ui/console.py (@_out, NAMES/_PLAIN), world.py HELD (1705),
    engine/turnlog.py SHOWN_KINDS (40) and RESULTS (44), engine/recording.py STORY (54), engine/interpreter_context.py page
    (38-42), ui/gui/bridge.py:98 plus ui/gui/web/app.js:159, tools/sim/page_words_848_test.py:639, simlib.py:673. Seven or
    more. "The 28 callers of to_pack": 28 call lines outside tools (counted).

A16 CLOSE  "op.lines is saved, and read again only for a saved entry that has no calls" (doc 231). Read again only for an
    entry whose "calls" key is absent (world.py:1240-1241, an entry from before calls were kept). An entry with calls == []
    (the `not calls` test at 1242) does not use lines. Also world.py:2829 reads len(op.lines) (a count). Fix: "an entry
    with no calls key".

A17 RIGHT  The four tests named exist: tools/sim/executor_463_test.py, page_order_722_test.py, part_line_715_test.py,
    gargoyle_467_test.py, and their headers match what the doc says they pin.

A18 CLOSE  3.4 row 4 "A step that narrates first and then calls result: the line still comes first". True while the line is
    being collected (self.collecting, world.py:1460): narrate then queues a marker. When collecting is False (a pane command,
    the road resume at world.py:2808) narrate prints at once as an ordinary held entry with no marker, and a later result's
    line goes after it. Fix: say the test is for a step inside a line. Row 3 (waited before the marker) arises after a
    flush adds "waited" then a new marker (world.py:2008, 1926): a test can build it by hand; say so.

=====================================================================================================
B. SECTION 5, BUILD B4
=====================================================================================================

B1  RIGHT  earlier / ws.line_ops. Filled only at world.py:1852 (after _op.end("committed"), so only operations that stood), emptied
    by begin_line (world.py:1453; engine/actor.py:85 LINE field fresh=list; actor.py:256-262). It holds EVERY committed
    operation of the line: world, passage and tail operations too, whose op.moved is empty. The same Operation objects stay
    in the list, so a new unsaved op.moved is there when a later step reads it (asked_operation keeps only the attempt that
    ended, world.py:2109-2129). Not included: the operation that is open now (a second move in the same step).

B2  RIGHT  actions.BY_KIND[kind].verbs (printed): drop ('drop','discard'); discard ('discard','drop'); pick_up ();
    give ('give','hand','bribe'); store (); retrieve (). pick_up, store and retrieve have NO verbs, so "pick it up" is bound
    only because "pick", "up" and "it" are in doc 72a's SMALL list. True but worth saying in 5.1.

B3  RIGHT  intent.item is the field the reader fills: llm/contracts.py:479 (item: str = ""), count at 480.

B4  WRONG  bind hand-walk on the ten rows of FACTS 3. All ten printed results reproduce when I run the script, and each
    follows from the pseudocode ONLY because the script builds ground refs with owner "" (b25 script line
    `ground_refs = [item_ref("", "ground", HERE, it) ...]`, and Credit("", "ground", HERE, ...)). Doc section 2 says "Every Ref
    it builds gets owner = actor_id" and a Credit for the ground has owner "" (doc 113-117; mover line 343 writes
    Credit("", "ground", here, ...)). `just` is the (owner, store, place, id) of Credits; a Ref from reach for the ground is
    (actor, "ground", here, id). They never match, so for pick_up (the ground) and any lying thing, `r is in just` is
    false, `handed` is empty, and "pick it up" binds nothing. Rows 3 and 4 of FACTS 3 and trace 1 step 7 would not happen.
    The pack rows (owner = actor on both sides) are unaffected.
    Fix, smallest: in bind compare (store, place, id) only, with owner compared only for "pack", "hand", "worn": write
    `key(x) = (x.store, x.place, x.id)`; or give Debit/Credit for the ground the actor's id (then move's `ref.owner != actor_id`
    stays valid). Pick one and say which in section 2. Then re-run FACTS with ground refs built as section 2 says.

B5  RIGHT  Handlers are reached by name with two positional arguments: scenes/world.py:3861
    (`getattr(self, f"on_{intent.kind}")(intent, text)`) and scenes/inventory_actions.py:555. Other getattr sites are
    scenes/goddess.py:133,146 (another class). on_give already takes a keyword (`*, confirmed_use=False`, line 866) and on_use
    calls it with one (392), so a keyword `chosen=None` changes no caller. on_use sets intent.item and calls on_give
    (inventory_actions.py:388-392); give_goods sets intent.target and calls on_talk (1044, 1081-1083).

B6  RIGHT  Each step runs after the earlier steps committed: every step is its own asked_operation (world.py:2193) and a
    committed operation joins line_ops at 1852 before the next step starts.

B7  CLOSE  5.1 "prepare_step exists so that a model call can be made before the transaction opens (f470)". prepare_step's own
    docstring (world.py:2198-2200, 2245) says its prepare_<kind> "reads only, outside any operation: the write fence is
    armed", for what a step does first that is its own operation (a walk, a hand-in). Model calls an operation needs are
    handled by asked_operation (restart; engine/asked.py header, world.py:2086-2129). prepare_<kind> methods that exist today:
    prepare_ability (scenes/field_actions.py:56), prepare_give (scenes/inventory_actions.py:861), prepare_talk
    (scenes/world.py:2255). Fix: say prepare_<kind> is for reads before the operation, and that the restartable attempt
    (asked_operation) is what keeps model calls out of the transaction.

B8  WRONG  (omission, a suite failure) 5 and 6.4 do not name tools/sim/intent_fields_646_test.py. It reads each on_<kind> by
    its SOURCE (ast): every field the kind is told to fill (engine/actions.py `fills`; for drop and discard ('item','count'),
    unread ()) must be read as `intent.<field>` in the handler, or in a `self.method(intent)` it hands the reading to
    (tools/sim/intent_fields_646_test.py:55-76, check at 103-106). The new on_drop (doc 616-635) reads intent.count only; item
    goes through holding.bind(self, ..., intent, text, ...), a module attribute call that the test does not follow (it follows
    only `self.<method>`). So found = {drop: {item}} != declared = {drop: ()}: FAIL. on_discard still reads intent.item
    directly (find_key) and passes intent to self.on_drop, so it is fine. Same trap for every handler of the 5.0 shape.
    Fix: add the test to 6.4 and to 5.1; builder reads `intent.item` in the handler (for example
    `named = intent.item` passed to bind) or the test's reader is taught bind in the same build.

B9  CLOSE  5.2 row 4 "A tie between a thing just put there and an older one: the newer is ref, the older is in also".
    `also` is empty for two lots of one thing (same_lot / interchangeable_lots, doc 72a), so the test needs two things that
    are NOT interchangeable (FACTS 3 row 10 uses a second torch with another origin). Say so. Other rows are buildable and
    pass as written (FACTS 3 rows 1 to 10 reproduce).

=====================================================================================================
C. SECTION 6, BUILD B5
=====================================================================================================

C1  RIGHT  6.1 against the code, in order. on_drop (inventory_actions.py:451-470): 1 refuse_key (143-151: no pack match,
    a key item matches, "<Name> is a quest|key item. You can't drop it.") 2 _material_object (454-456) 3 carried_named then
    drop_object (457-459) 4 inv.take (460) 5 loose hand match via drop_object (461) 6 refuse "You aren't carrying that." (463)
    7 load_place, leave_on_ground, operation.transfer(out), salvage(item), save_place, save_player, console.ledger("Left
    here: ...vanish after {ground_days} days."), narrate "The player sets down {label} and leaves it here." (464-470).
    No row for a pack drop. drop_object (437-448): objects.drop, operation.transfer(out), ledger.add("left", {"what"},
    ref, say) with no `of`, narrate, no engine line. on_discard (239-248) as described.

C2  CLOSE  6.2 omits step 2 (`intent._material_object`) and 6.3 does not list it as a difference. It is live: set by
    scenes/material_declaration.py:219 and scenes/object_inspection.py:331 and read at inventory_actions.py:454 and 476.
    6.1 says "leaves in stage 0 (doc 72, section 6)" and doc 72 lines 651 and 691 agree, so it is intended, but B5 then
    depends on stage 0 having run first; 6 header and 6.3 do not say so, and material_condition_c162_test plays that path.
    Fix: add to 6: "Builds after stage 0 only: step 2's trial path is gone by then."

C3  RIGHT  on_drop with chosen set never reaches the key branch from on_discard: on_discard binds among ("hand","pack"), so
    ref.store is never "key" (doc 641). `drop_object` and `carried_named` after the change: callers today outside tools are
    only on_discard (242-245), on_drop (455-461) and each other (437-448); none under tools/ (searched). So none remain.

C4  RIGHT  Hand walks, today and after.
    "drop the torch", torch in pack: today inv.take on the first stack the pack would stack with, ledger line, narrate;
      after: Ref pack, move pack to ground, row, line, narrate. Same words (and one new row).
    torch in hand (loose, named in full): today carried_named -> drop_object, no line; after: hand Ref, move hand to
      lying, row with of/cause, new line "Left lying here: torch." (6.3 row 2, row 6).
    only a key item of that name: today refuse_key; after: ref.store == "key", refuse with the same words.
    nothing: both say "You aren't carrying that."
    "drop 5 torches" holding 3 (one stack): today takes 3 silently; after take_lots takes 3, status "part", on_drop tests
      only "none": the same silent 3.
    gear with the salvage perk: see C5.
    "discard the torch": pack torch: key none, bind finds the pack Ref, on_drop(chosen): dropped as by drop. Hand only,
      named in full: today on_drop's hand path, after: bind the hand Ref: set down. Hand only, loosely: today set down inside
      on_discard by drop_object, after: the same through on_drop. A key item of that name: the question, unchanged
      (find_key runs first in both). Nothing: "You don't have that." both.

C5  CLOSE  6.3 row 10 "With the perk and a full pack, the salvaged unit left on the ground is lost". The mechanism is real
    (to_pack loads and saves its own place copy, inventory_actions.py:78-81; on_drop then saves its older `state` at 468).
    But the case it needs is rare: gear is not stackable (inventory.stack_size, engine/inventory.py:176-181, gear = 1) and
    inv.take removes it from the pack (take_item 352-354), which frees a slot, so a salvaged unit always has a slot.
    It happens only for a pack already over capacity. Fix: "with the perk and a pack over its slots".

C6  WRONG  6.3, the paragraph after the tables: "When the passage cannot be written, and at recovery after a crash, the page
    reads as it does today: the 'Left here' line, then a line such as 'You manage it.'" At recovery there is NO second line
    today and none after: world.py:1259-1261 makes lines only `if rows`, and with every row shown (or none, as today for a
    pack drop) it makes none. Only the stand-in (stood_standin -> stood_any, world.py:2072) gives "You manage it.".
    The doc's trace (doc 757-758) and test row (doc 716, "at load it is shown once") say it right.
    Fix: "When the passage cannot be written the page reads 'Left here', then a line such as 'You manage it.'; at recovery
    after a crash it reads 'Left here' once and nothing more."

C7  RIGHT  6.4 line_patterns_648_test. tools/line_census.py resolves a module attribute call (`holding.bind(...)`,
    _resolve at 52-65), follows the typed line passed positionally, and counts a regular expression run over a string made from
    it (the findall in words). So a holding.py whose words runs a pattern over text handed down from on_drop would be
    counted, and a new file with no CENSUS row has allowed 0 (line_patterns_648_test.py:224), so it fails without a RAISED
    entry. RAISED is how a rise is allowed: {file: (n, "fNNN: why")}, checked by the regex at line 228. The test also fails
    when a count falls below its table (line 229-230), so lowering inventory_actions is required, as the doc says.

C8  CLOSE  6.4's thirteen tests. Each opened and searched for the action:
    play a drop or discard (9): objects_592 (on_drop, lines 78, 196), questions_460 (on_discard of a key item, 55),
    outcome_prose_c102 (drop torch, 130-135), material_condition_c162 (plan drop, 93-100), history_authority_c160 (drop knot,
    wine, 63, 155), support_scope_c199 (drop sawn planks, 38-75), first_result_821 (139), hour_run_819 (346-350, real drop),
    reopen_declared_751 (discard intent, 210).
    do NOT play one (3): support_axis_c199_test.py:138 (drop is a mismatched plan refused before it runs: asserts
    `facts and not calls`), repair_keeps_843_test.py:197-212 (lines are stopped by the audit; no step runs),
    turn_counts_820_test.py:427-432 (ask_next("discard") injected; only on_answer_discard runs).
    NOT CHECKABLE (1): placed_marker_c151_test (a drop plan on a lying shard, but the placement path may take it first).
    Missed tests: none that plays a drop (after_fight_waits_758 saves a discard question; body_feats_623 and feat_out_624
    are falls). The list should add intent_fields_646_test (B8).

C9  RIGHT  "No kept recording holds a drop or a left row": data/replay/sessions holds stub_fight, stub_party and stub_short
    (calls, inputs, turns jsonl); no "drop", "discard", "left" or "Left here" row or input; the only "drop" text is a foe
    "drops out of the fight" and a contract_dropped event in turns.jsonl.

C10 CLOSE  6.4 puts the re-stamp for the four told.yaml keys and moves.yaml in B5's list, but those files are added in B3
    (doc 259-260). Any data/ edit moves the golden hash (memory note and doc 72 ground rule 5), so B3 is the build that must
    re-stamp. Fix: put the sentence in section 4 as well, or say "from B3 on".

C11 RIGHT  6.3 rows, each against code:
    1 RIGHT: a later step's held ledger goes after the line marker today (world.py:1912, owe_place). 2 RIGHT (drop_object has
    no console.ledger). 3 RIGHT: salvage runs before console.ledger today (inventory_actions.py:467-469) and after the move in
    6.2. 4 RIGHT: take_item returns one piece (FACTS 1: "B x5, from a boar") today; take_lots + merged keeps lots of another
    origin apart (FACTS 2). 5 RIGHT: no row today (466-470). 6 RIGHT: the row has no `of` (drop_object ledger.add). 7 RIGHT
    (FACTS 1 row 1: A debited for B). 8 RIGHT (FACTS 1 row 3). 9 RIGHT: take_item returns first.model_copy, same uid
    (engine/inventory.py:364), ground entry under the id the pack stack still has. 10 CLOSE (C5). 11 RIGHT
    (interpreter_context.py:128 reads say or facts.what). 12 RIGHT (ledger.told() hands say once; ledger.decided lists
    all, ledger.py:171-173; world.py:4566, 5936). 13 RIGHT (a part of a stack gets a new id from the id stream:
    engine/inventory.py:223 new_id, and move_lots; today's non-exact path mints none).
    Direction of each is right. Missed differences, from walking the inputs: only C2 (_material_object). The rest are the
    same today and after (count 0 treated as 1; hand drop ignores count; "part" status silent).
    The "Which thing is meant" paragraph and the two key-item cases: consistent with bind (resolve ranks across hand, pack,
    key; today refuse_key tests the pack first). Not run; hand-walked only.

C12 RIGHT  6.5 test rows: each buildable and passed by the 6.2 pseudocode except as noted: row 2 (two steps) needs the
    handler to bind inside an operation (it does); the salvage row needs the perk (`owns("salvager")`) and gear with a
    material; row "The body of on_drop holds no finder call" is a simple ast check and passes (bind is not a finder).

=====================================================================================================
D. SECTIONS 9, 10, 11
=====================================================================================================

D1  RIGHT  Section 9: item box left out (doc 4.1); pick_up/store/retrieve/give not moved (4.1 pairs only); no kept
    recording holds a drop (C9); "One set of six lines" is true: data/rules/failures.yaml stood.left has 6, stood.gained 6.
D2  RIGHT  Section 10.1: the review says the owner clarified the Ref shape (docs/reviews/2026-12-03_engine_plan_72_72a_
    builder_review.md line 11) and A21 awaits confirmation (72a_b1_one_resolver/CHECKS.md:110). 10.2: today's reach is
    same_stack, "any stack the pack would stack it with" (engine/inventory.py:184, 356). 10.3 against FACTS 1: right. The row
    "Tops up a stack that came from elsewhere: D venison x2 (wolf) + S x1 (boar) -> D venison x3 (wolf), credited D x1" is in
    FACTS 1, and add() uses same_stack, which ignores origin (inventory.py:184, 214).
D3  WRONG  Status (doc 10-11) and section 11 (doc 841) say CHECKS.md "records what has checked it", "beside this file". The
    folder holds FACTS.md, S_MOVE.md and S_OUT.md only. Fix: write it, or say "will record".
D4  CLOSE  Section 11 bullet 1 "The debit, credit and binding steps were run on plain lists, by a script anyone can run again".
    True (I ran it; FACTS 3 reproduces) but the script's ground refs do not follow section 2 (B4), so what was run is not the
    design as written. Fix: add "with ground refs built with owner empty, which section 2 does not say".

=====================================================================================================
E. WHOLE-DOCUMENT PASS
=====================================================================================================

E1  (see B4) section 2 Ref.owner for ground/lying versus Debit/Credit owner "" for the same stores.
E2  CLOSE  `just`/credits name the id the thing has where it ENDED (doc 432). When a pick-up tops up an existing pack stack,
    the credit is that stack's id (FACTS 4 step 2: "Credits: hero's pack, A x2"), so "drop it" afterwards binds the WHOLE
    stack (A x5), not the two just picked up. move defaults to n = max(1, intent.count) so one unit goes, but the binding
    names the stack. Say that handed-on names the lot, not the units.
E3  Counts agree: five readers (3.2, 0.2), three filters in world.py and one each in two other files (3 header), five pairs
    (0.2, 4.1), thirteen rows in 6.3 and thirteen tests in 6.4. 0.2 B2 "skipped by five readers": true as to readers, but
    one of them has two filter sites (A13).
E4  Function names agree across sections: move(ws, actor_id, ref, to, n, reach_to) (4.2) is called as
    holding.move(self, self.acting, ref, to, n=..., reach_to=...) (5, 6.2); bind(ws, actor_id, kind, intent, text, among) (5)
    is called with the same order (5, 6.2); holding.save(ws, actor_id) (4.2, 6.2); Transfer fields in the order of section 2
    in every constructor of 4.2. Row keys: `shown`, `cause` (3.2), written the same in 4.2, 4.5 and 6.3 row 5. 0.1 rule 2
    ("Nothing else tells the player that row again") is borne out by the five readers, with the A13 correction.
