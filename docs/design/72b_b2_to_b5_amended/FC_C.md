FC_C: fact check of docs/design/72b_b2_to_b5_amended.md (the corrected text), changed lines and the whole for disagreements
Tree read: C:/Users/tstil/.codex/worktrees/meravia-trial-62/dnd_ai (codex/trial-62). Nothing in the tree was changed.
Paths are relative to that tree. "doc N" is a line of 72b. Dropped for lack of a source I could confirm: 0
(two items are marked NOT CHECKABLE instead).

SUMMARY
Findings 45: RIGHT 34, CLOSE 9, WRONG 0, NOT CHECKABLE 2.
Answer: no statement in the changed lines is false, and the corrected pseudocode would hold together as code. I hand-walked
every branch of move, save, in_save, bind, the new on_drop and on_discard, and the script that backs them runs and prints
exactly what FACTS.md holds. What is left is nine near-misses, all small. The worst three are B1 (two of the four exact=True
callers are conditional), B13 (the 630 test would not flag ws.pack_slots(), so the sentence overstates it) and B23 (the
_material_object branch differs from today in two ways 6.3 does not list).

THE CLOSE ITEMS, with the smallest correction
 B1  Section 1: "Four callers pass exact=True instead: using an item, reading a tome, and two trial paths". Four sites exist
     (scenes/inventory_actions.py:316, scenes/spell_actions.py:119, engine/folio_seal.py:259, engine/shared_support.py:328), but
     the first two pass it only when the line carries returned lots (`returned is not None`, inventory_actions.py:295-316;
     `exact=returned is not None`, :302); otherwise they take the default path. Say: "Four callers pass exact=True: the two
     engine modules always, using an item and reading a tome only for returned lots."
 B13 4.3 "a function that takes an actor_id may not read the scene's own character: acting_character_630_test fails it".
     The test (tools/sim/acting_character_630_test.py:130-141 with tools/sim/player_reads.py:25-28) flags a function with an
     actor_id parameter that reads the attributes player, place or acting off ws, scene or self. A call ws.pack_slots() is not
     one of those attributes, so the test would not flag it; pack_slots reads self.acting through companion_here
     (scenes/passive_hooks.py:34-36, 186-189), so the rule's intent is broken but not the test's letter. Say: "the rule
     (the test's docstring) forbids it, and the test in 4.5 that reads move's source is what holds it."
 B15 4.3 "drops what is held, and says so". It says so only in the Transfer (status "part", why "short"). Nothing in 6.2 reads
     why; the player reads "Left here: torch x3" (FACTS 2 rows 10 and 12 show the Transfer). Say: "and the Transfer says so;
     what the player reads is what was dropped".
 B23 6.2's _material_object branch differs from today in two ways that 6.3 does not list. Today refuse_key runs first
     (scenes/inventory_actions.py:452) and a marked thing that is not carried gives no word (drop_object returns False, on_drop
     returns, :454-456). After: no key check on that branch, and "You aren't carrying that." Add one row to 6.3, or one line.
 B31 CHECKS.md table, FC_B row: "Right 22". FC_B's body marks 23 RIGHT, 16 CLOSE, 5 WRONG (and its summary line adds one NOT
     CHECKABLE that its body places inside C8, a CLOSE). The FC_A row (28, 15, 7, 0) is right: 26 lettered RIGHT plus E-ok and
     E-char = 28 (FC_A.md lines 6, 283). Say "22 or 23" or recount FC_B.
 D1  cap_first is used in 6.2 and defined nowhere in the document. It exists: engine/names.py:138, imported at
     scenes/inventory_actions.py:16. Add "# today: engine/names.py" in 6.2.
 D2  bind: "r is in just" compares a Ref with a set of (owner, store, place, id) tuples (FC_A B10c, not answered). Write
     "key(r) is in just" with key(r) = (r.owner, r.store, r.place, r.id).
 D8  4.2 move looks the thing up by id and place only (doc 341) and 5.1 and section 7 say "by owner, store, place and id".
     Owner is covered by check 1 and by reach being asked for actor_id, so no wrong act follows. Say "by store, place and id,
     in the acting character's own stores".
 D9  Section 5's handler shape: `if t.status == "none": <say that it is no longer there ...>`. For drop and discard only "gone"
     can arrive. For the pick-up kinds, none also means heavy, full or no_room (4.2 lying to hand, ground to pack), and the
     line is wrong for them. Say: "branch on t.why; `gone` is the words for a thing that has gone."

=====================================================================================================
A. THE FACTS MADE AGAIN
=====================================================================================================
A1 RIGHT. git status --short before and after: identical, only the two untracked 72b paths (docs/design/72_engine_plan.md did
   not show as changed). I copied lines 121 to 627 of FACTS.md (the python block) to
   scratchpad/b25/recheck_c/b25_facts.py (my first copy stopped one line short and printed nothing; fixed, 121-627), ran it
   from the worktree root with PYTHONUTF8=1: exit 0, stderr empty.
A2 RIGHT. Output against FACTS.md after stripping CR: sections 1 to 4 (lines 1-115) the same, and the whole file the same.
   Every row, every id (new1...) identical. Differences: none.
A3 RIGHT. script_changes2.diff: (1) drop sets why "short" when went != n; (2) trace 1 binds "torches" first and drops the
   bound ref. FACTS 4 now: step 1 binds A (by name, also none), drops 2 of A: debit pack A x2, credit ground new1 x2;
   pack "A x1, B x3"; step 2 binds new1 (handed on), credits pack A x2; end "A x3, B x3", ground bare.

=====================================================================================================
B. THE LINES doc_changes2.diff ADDS, IN PLACE
=====================================================================================================
B1  CLOSE (above). Callers of take_item: engine/inventory.py:271 (take), folio_seal.py:259, shared_support.py:328,
    inventory_actions.py:316, shop_actions.py:518 (default path, a sale), spell_actions.py:119. inventory.take callers:
    inventory_actions.py:460 (on_drop), 791, 974, 1091 (on_store, def 1085), 1110 (on_retrieve, def 1102);
    field_actions.py:562; services/fight.py:904. "and so on_drop, on_store and on_retrieve" is right. "Two trial paths" is
    a fair name for the two engine modules (Codex features), not checkable as a label.
B2  RIGHT. owner as defined (doc 97-98) agrees with the records in 2, 4, 5 (see D3).
B3  RIGHT. doc 132-136. 72a's Ref has seven fields (store, id, name, extra, n, thing, slot: 72a lines 136-143); the amended
    nine in the order owner, store, place, id, name, extra, n, thing, slot match the declaration (doc 95-105) and
    Ref(owner, store, place, id, name, extra, n, thing, slot). 72a's item_ref(store, it, slot) (72a line 164) becomes
    item_ref(owner, store, place, it, slot): the script's item_ref takes the same four leading values. hand, pack, worn,
    key: owner = actor_id, place ""; ground, lying: owner "", place = player.location. Two characters at one place name
    the same Ref (equality on owner, store, place, id). same_lot adds owner and place.
B4  RIGHT. doc 142-144. inventory.find (engine/inventory.py:246-259) flags a tie only when the tied item is not
    interchangeable_lots with the best; interchangeable_lots needs stack_size(first) > 1 (:239-243), so two identical
    swords are ambiguous and find returns None. alike (:279-281) is what 72a's same_lot adds, so resolve returns the first.
    give_goods (inventory_actions.py:1052-1055): None, then inv.find(pack, ...) non-None, so "Kept.". True.
B5  RIGHT. 3.1. op.lines: one writer, scenes/world.py:1910. op.held: closure :1906; owe_place :1926; show_waiting :2008;
    mark_passage :2027; flush cuts :4196 and re-adds :4217 (def flush :4184); release resets :1959; give_back resets :2443.
    Also :399 sets a field inside a marker entry and :4510 adds to a marker's kwargs: neither adds an entry. No other
    writer in engine, scenes, storage, ui, core, services, tools (non-test). Three entries without a line: marker and
    waited never pass the closure; the PANE pair returns early (:1907-1909).
B6  RIGHT. hold() :1912-1913 calls owe_place only `if self.collecting and self.pending`; owe_place adds a "line" marker only
    if line_mark(op) is none (:1921-1926). release stops at the first marker of any kind (:1945-1958).
B7  RIGHT. engine/operation.py:16 imports field; Operation is a @dataclass (:29); `result_facts: dict = field(default_factory=
    dict)` is the style. record() (:80-95) builds an explicit dict, so neither new field is saved.
B8  RIGHT. result: ledger.add(kind, facts, of=of, **fields) returns the kept dict (engine/ledger.py:85-106), which is also in
    op.rows, so row["shown"] set afterward is in the saved record. console.ledger (ui/console.py:496) and console.note (:475)
    exist. `else if note` binds to `if line`, so line and note are exclusive as the comment says. try/finally clears the flag
    whether or not anything held the line. "kind" or "facts" among **fields would raise TypeError (ledger.add's own names):
    not an issue for the callers in the document.
B9  RIGHT. first_marker "of either kind", line_mark finds only name == "marker" with a[0][0] == "line" (world.py:1919),
    release treats every marker alike (:1945-1958). lines_before: every held name except PANE passes the closure and adds
    a line (:1908-1910), marker and waited do not. Hand-walked insert at m: lines_before counts op.held[:m], which excludes
    the inserted entry, so the two lists stay in step until flush runs (the 3.3 caution is true).
B10 RIGHT. outcome_prose.read takes rows at engine/outcome_prose.py:143-144:
      elif row.get("passage_only") and row.get("facts") and not row.get("told") and row.get("of", actor_id) == actor_id:
          untold.append(row)
    and :156-157:
      if row and not row.get("told"):
          untold.append({"kind": row["kind"], "facts": {"what": what}})
    Two places, as the table says; the second builds a new dict, so the condition must read `row`, which it can.
B11 RIGHT. storage/campaign.py:660-674 character_rows is a @contextmanager generator: each call is a new one, so it can be
    used twice in a row (in_save then save). It yields False (and returns) when the stored record is missing or its
    character id differs from actor_id; otherwise sets _player_row to the row (the actor's own, or FIRST for a renamed first
    character, found because actor_id != FIRST and the FIRST record's id equals actor_id), yields True, resets. save_player
    (:737-742) with who None writes slot = active_player_slot = that row, inside the block. An unheld character: in_save
    False, move raises. A renamed first character: saved to FIRST's row.
B12 RIGHT. move's order: (1) ref.owner not in ("", actor_id); (2) MOVES.get((ref.store, to)) none; (3) to == "pack" and room
    none; (4) not in_save; (5) held is none, return nothing(n, "gone"). The 630 test (lines 130-141; player_reads.py:25-34)
    scans every game file and flags only a function with an actor_id, char_id or character_id parameter that reads the
    attributes player, place or acting off ws, scene or self. In move: ws.player_of (attribute player_of), ws.minutes,
    ws.store, player.location (receiver is a local), c.inventory: none flagged. save, in_save: ws.store, ws.player_of: none.
    bind: calls reach, earlier(ws); earlier takes no actor_id (so is not scanned) and reads ws.line_ops (not a flagged
    attribute): none. reach (72a): ws.player_of, ws.store, ws.minutes, player.location: none. The test would flag any
    ws.acting, ws.player or ws.place inside them, and none is there.
B13 CLOSE (above).
B14 RIGHT. `room` replaces ws.pack_slots() in both adds (doc 369, 418); "short" is set at doc 363 and matches FACTS 2; credited
    is a dict filled by inventory.add (:209-228), so .items() is needed and present (doc 392, 427); the last two lines
    (`op = operation.current()`, `if op is not none and t.credits: op.moved.append(t)`) keep out a move that credited
    nothing; the nothing(...) early returns never reach them. Transfer's seven positional values are in the order of
    section 2 in every constructor of 4.2.
B15 CLOSE (above).
B16 RIGHT. 4.3 pick-up paragraph against take_object (inventory_actions.py:398-432) and to_pack (:61-86): the gained row there
    has item, say, and lots and quantities only when a purchase rule is open (:66-73), no of; the left row has no of; the
    leftover is laid down as a new entry (:78-81) while take_object turns a good into a pack good after objects.change gone
    (:410-414), so a good that does not fit is lost as a loose thing and left as a ground item today; refusal of a thing
    with physical_item (:406-409), the failed row for heavy or full and the two narrations (:417-424) all stay out of move.
B17 RIGHT. 4.4 as headed: every drop and pick-up case of FACTS 2 (its give rows excluded) passes each assertion by hand:
    debits equal credits in all 17 drop and pick-up rows; the "none" rows have no Debit, so "when there is one" is needed
    and present; delivered is credits to the store asked for. Changed 4.5 rows: the no-room-given row (move raises at check 3),
    the short row (FACTS 2 rows 10 and 12: why short), the save-row (character_rows), "each move that credited something adds
    one Transfer" (doc 431) all pass.
B18 RIGHT. bind(ws, actor_id, kind, item, text, among) with `named = strip(item)` agrees with every call: doc 564, 663, 684.
    Handler shape: room is passed only where `to` is the pack (lying to pack, ground to pack); move raises only for those
    (check 3), so on_drop passing none is allowed.
B19 RIGHT. tools/sim/intent_fields_646_test.py:55-76 and 103-106: for each action, told (fills, plus target if targeted)
    minus reads(WorldScene, f"on_{kind}") must equal the declared `unread`. drop and discard both fill ("item", "count") with no
    unread (engine/actions.py:108, 116). reads() counts an attribute load `intent.<field>` on the first parameter and follows
    only `self.<method>(intent, ...)` passed positionally. The new on_drop reads intent.item (in the bind call) and
    intent.count (in max(1, intent.count)) directly, and getattr(intent, "_material_object", none) is not a field: found =
    {} = declared. on_discard: intent.item directly (find_key, bind) and intent via self.on_drop(intent, text, chosen=...)
    at positional index 0, which brings item and count: passes, as the same test requires of "discard".
B20 RIGHT. 5.1 top-up sentence: FACTS 4 step 2 credits "hero's pack, A x2" (A held 1, goes to 3), so the Credit names the
    receiving stack and `handed` binds the whole stack; how many is intent.count in on_drop (n = max(1, intent.count)).
B21 RIGHT. world.py:2240 getattr(self, f"prepare_{plan[i].kind}"); the methods whose name matches an action kind: prepare_ability
    (scenes/field_actions.py:56), prepare_give (inventory_actions.py:861), prepare_talk (world.py:2255). Others named
    prepare_ (prepare_object_inspection, prepare_shop_refresh, prepare_door, prepare_purchase) match no kind in
    engine/actions.py. "with writing fenced off": the comment at world.py:2245 says "the write fence is armed".
B22 RIGHT. _material_object is set at scenes/material_declaration.py:219 (kinds pick_up and drop, value refs[0], an entity ref)
    and scenes/object_inspection.py:331 (pick_up, entity.ref). It holds the entity's ref string. material_declaration.blocked
    (:363-371) requires entity.state == "carried" and owner == scene.acting for a drop. drop_object(..., bound_ref=ref) takes
    next(e for e in objects.carried(store, acting) if e.ref == bound_ref); reach(hand) is objects.carried(ws.store, actor_id)
    with Ref.id = e.ref. Same thing found.
B23 CLOSE (above).
B24 RIGHT. Hand-walks of 6.2 against 6.1 to 6.3:
    "drop the torch", torch in pack: bind ranks hand, pack, key; pack Ref; to ground; take_lots one unit; line "Left here:
      torch x1. Items left behind vanish after 3 days." the same words (row 5 adds a row).
    a thing in hand named: hand Ref; to lying; row with of and cause; new line (rows 2, 6).
    only a key item of that name: key Ref; refusal "<Name> is a quest|key item. You can't drop it." (today refuse_key,
      :143-151, same words).
    nothing: bind none; "You aren't carrying that." (today step 6).
    "drop 5 torches" holding 3: one lot; reach like; got 3; went 3 != 5; status part, why short; narrates torch x3; same
      drop as today (take_item default takes min), no word of it (see B15).
    "discard the torch", one in the pack: find_key none; bind finds it; on_drop(chosen) drops it as drop does.
      One in hand only: bind finds the hand Ref; on_drop(chosen) sets it down (today: carried_named or drop_object).
      A key item of that name: find_key first, the question (today the same, :240-250).
      Nothing: "You don't have that." (today :248).
B25 RIGHT. 6.3 row 10 and the paragraph after the tables. Row 10: today on_drop loads state, leaves the item on it, calls
    salvage -> to_pack, which loads its own copy of the place, lays the leftover there and saves (:78-81), then on_drop
    saves the older state (:468): the leftover is lost. Rare: take_item default removes the dropped gear and frees a slot.
    Paragraph: recovery (world.py:1244-1262) makes lines only from saved rows with facts, and a pack drop has no row today,
    so "Left here" once and nothing more; stood_standin (:2066-2072) gives stood_any ("You manage it.") only when the passage
    cannot be written. As the text now says.
B26 RIGHT. objects_592_test.py:78, 196, 200 (on_drop, on_discard); questions_460_test.py:55-71, 109 (on_discard of a key item,
    the question); outcome_prose_c102_test.py:130-136 (a drop step, "drop it by the door", ground check). Each plays a drop or
    a discard; all three are marked READ in S_MOVE 8.
B27 NOT CHECKABLE. "Three searches for the full list disagreed": it matches doc 72's thirteen, S_MOVE 8 and FC_B C8's nine
    (FC_B.md:247-258) in kind, but "three searches" is a count of the author's own work.
B28 RIGHT. Section 7 against FACTS 4, step by step: 1 bind torches -> A, also none (FACTS 4 line "Step 1 binds"); 2 take_lots
    two from A, a part so a new id new1; 3 saved in the operation; 4 row left, what "torch x2", cause set_down, item new1, count 2,
    line "Left here: torch x2. Items left behind vanish after 3 days." (ground_days 3, data/rules/inventory.yaml:5); 5 Transfer
    asked 2, delivered 2, debit pack A x2, credit ground new1 x2; 7 earlier gives that credit, bind pick_up -> new1, handed on;
    8 pack takes both on A; 9 gained item A, count 2, lots [A]; 10 "A x3, B x3", ground bare. All the same as FACTS 4. The
    "gone" case: nothing(2, "gone") matches FACTS 4 "asked 2, delivered 0, why gone".
B29 RIGHT. Section 8 step 2: contract_asks (inventory_actions.py:980-1003) asks unless `pays and ready`; the question keeps target,
    item and count and text (:1000-1002); on_answer_give_wanted builds ActionIntent from them (:1032), refuses if the resident
    has left (:1037-1040). Step 3: custody_give.authorized calls generate("audit_compare", ..., outside=True)
    (scenes/custody_give.py:73-75); llm/gateway.py:204 sends any call inside a restartable operation to asked.call when
    asked.wanted(task), which is `_here() is not None` (engine/asked.py:164-166); the module header (asked.py:1-14) says
    the operation rolls back, the call is made with no operation open, and it runs again from its start. S_MOVE 6's opposite
    statement is the wrong one. The call is outside the transaction.
B30 RIGHT. Section 10 item 6 agrees with 0.1 rule 4 and 4.3.
B31 CLOSE (above).
B32 RIGHT. CHECKS.md is fair to both reports: FC_A's five faults (owner, the guard, trace numbers, model call, "as every handler")
    are FC_A's seven WRONG (B1, D1, F4 one fault); FC_B's five WRONG (B4, B8, C6, A1, D3) are the five bullets; the "near-misses
    that changed the design" (short, credits-only moves, _material_object, B3's re-stamp) are in the document at 4.3, 4.2,
    6.2 and 4.1.
B33 NOT CHECKABLE. "the owner, 2026-12-03" (bar) in CHECKS.md and "[owner, 2026-12-02]" for 6.3 row 1: owner's words, not
    in any file I read.

=====================================================================================================
D. THE WHOLE DOCUMENT: THINGS THAT AGREE OR DISAGREE
=====================================================================================================
D1  CLOSE (above).
D2  CLOSE (above).
D3  RIGHT. owner for the ground: section 2 (Ref "" for ground and lying; Debit/Credit "" for both), 4.2 (every ground or
    lying Debit/Credit built with ""; check 1 admits ""), 5 (bind's `just` key includes owner, so a ground credit matches
    a ground Ref), 7 (credit "the ground at this place"), the script (item_ref("", "ground", HERE, it)). No disagreement left.
D4  RIGHT. bind's arguments in section 5 (ws, actor_id, kind, item, text, among) against its calls in 5 and 6.2 (twice).
D5  RIGHT. move's arguments (ws, actor_id, ref, to, n, reach_to, room) against the calls in 5 and 6.2. A drop passes no room:
    allowed, since only `to == "pack"` demands one.
D6  RIGHT. Used and defined: nothing, like, merged (signature, rule in comment), line_of, in_save, save, take_lots,
    first_marker, lines_before, earlier, Bound. Existing today: reach/resolve/words/stem/same_lot (72a, B1), cap_first
    (D1), PANE (scenes/world.py, a class attribute).
D7  RIGHT. Test tables against the pseudocode: 3.4 against 3.2; 4.5 against 4.2 (each row buildable and passed by hand);
    5.2 against 5; 6.5 against 6.2.
D8  CLOSE (above).
D9  CLOSE (above).

=====================================================================================================
C. DOES THE CORRECTED DOCUMENT ANSWER THE TWO EARLIER CHECKS
=====================================================================================================
Answered = in the text, and sound. Differently = answered another way, sound. Not = not answered.

| Report item | Fault | Status | Where |
|---|---|---|---|
| FC_A B1/D1/F4, FC_B B4/E1 (WRONG) | ground owner mismatch | Answered | 2 (owner def, reach paragraph), 4.2 check 1, script |
| FC_A C1 (WRONG) | "as every handler" | Answered, one CLOSE left (B1) | 1 |
| FC_A E1 (WRONG) | move guard vs the 630 test | Differently, sound | 4.2, 4.3: guard gone, `room` passed; test claim overstated (B13) |
| FC_A F2 (WRONG) | trace numbers not the script's | Answered | script binds first; 7 equals FACTS 4 |
| FC_A F5 (WRONG) | gift model call inside the operation | Answered | 8 step 3, S_MOVE named wrong |
| FC_A B8 | give script is not a move branch; resident's capacity | Not | 8 step 4 says nothing of capacity |
| FC_A B9 | status never passed | Answered | 2 "worked out, not kept" |
| FC_A B10 | bind script vs doc (key, how string) | Not | doc "r is in just" unchanged (D2) |
| FC_A D2 | place for hand | Answered | 2 reach paragraph |
| FC_A D3 | reach and item_ref signatures | Answered | 2 reach paragraph |
| FC_A D4 | also tuple vs list; unused Transfer.rows, slot | Not | harmless |
| FC_A D5 | find vs also for two swords | Answered | 2, last sentence |
| FC_A E2 | credited needs .items() | Answered | 4.2 both places |
| FC_A E3 | no-credit move put on op.moved | Answered | 4.2 last lines, 4.5 row |
| FC_A E4 | why for a part drop | Differently, sound | "short" in 2, 4.2, 4.3, 4.5 |
| FC_A E6 | 4.4 on empty Debit, give rows | Answered | 4.4 header, "when there is one" |
| FC_A E8 | differences beyond 4.3 and 6.3 | Mostly | _material_object, take_object's three things, good overflow in 4.3/6.2; two _material_object differences still unlisted (B23) |
| FC_A E10 | fence lists live only in doc 72 | Not | 4.4/4.5 still cite doc 72 3.4; E3 part fixed |
| FC_A F6 | "asks first" too wide | Answered | 8 step 2 |
| FC_A F11 | "another character took it" cannot happen yet | Not | 7 keeps it, hedged "when there are several" |
| FC_B A1 (WRONG) | held is not the only adder | Answered | 3.1, 3.3 |
| FC_B B8 (WRONG) | intent_fields_646_test | Answered | 5, 5.1, 6.4 (B19) |
| FC_B C6 (WRONG) | recovery adds "You manage it." | Answered | 6.3 paragraph |
| FC_B D3 (WRONG) | CHECKS.md missing | Answered | file exists; table has one count off (B31) |
| FC_B A4 | marker only when collecting | Answered | 3.1 |
| FC_B A6 | line, note, both given | Answered | result comment; the TypeError case not said |
| FC_B A8 | no try/finally | Answered | 3.2 |
| FC_B A10 | first_marker vs line_mark | Answered | 3.2 comment |
| FC_B A11 | list default | Answered | 3.2 default_factory |
| FC_B A13 | read has two places | Answered | 3.2 table last row |
| FC_B A16 | "no calls key" | Answered | 3.3 |
| FC_B A18 | step that narrates first needs a collecting line | Answered | 3.4 row 4; waited row not said how to build |
| FC_B B7 | prepare_step is not for model calls | Answered | 5.1 last paragraph |
| FC_B B9 | tie test needs two different things | Answered | 5.2 row 4 |
| FC_B C2 | _material_object, stage 0 | Differently, sound | honoured as a choice handed on (6.2, 6.4); see B23 |
| FC_B C5 | row 10 rare | Answered | 6.3 row 10 |
| FC_B C8 | thirteen tests, six do not play a drop | Differently, sound | cut to three READ ones plus the builder's search; intent_fields added |
| FC_B C10 | re-stamp belongs to B3 | Answered | 4.1 last sentence; removed from 6.4 |
| FC_B D4 | script ground refs not as section 2 | Answered | script and section 2 now agree |
| FC_B E2 | handed on names the lot | Answered | 5.1 last sentences |
