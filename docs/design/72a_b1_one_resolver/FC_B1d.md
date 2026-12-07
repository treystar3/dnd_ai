# FC_B1d: fact check of the changes made after the fresh reader (doc 72a)

Marks: RIGHT 38, CLOSE 9, WRONG 1, NOT CHECKABLE 1. Claims dropped for lack of a source: 0.

Is any statement in the changed lines false? No. Nine near-misses (CLOSE) are in or beside the changed lines. The one WRONG is in
a line the diff did not change (section 10, last line), and it is false only because of the changes.

(Doc = docs/design/72a_b1_one_resolver.md, line numbers from the file as read. Tree = codex/trial-62 worktree.)

## What was run, and one thing to say about my own hands
- The script was copied from FACTS.md lines 284 to 808 into scratchpad/b1/recheck4/b1_facts.py and run from the worktree root
  with PYTHONUTF8=1. Probes: recheck4/probe.py, probe2.py, cases.py (all read only; they import the same pure modules).
- `git status --short` before and after: the same three entries for 72a (M doc, M FACTS.md, ?? R1_build_reader.md), plus
  ` M docs/design/72_engine_plan.md`, which was NOT modified when I started and became modified while I worked. I did not touch it.
- I wrote one file outside recheck4/: scratchpad/gs_before.txt (a copy of the first git status). Nothing in the tree.

## Part A. The facts made again
A1. RIGHT. Output of the copied script, CRLF removed, against FACTS.md CRLF removed: identical, all 809 lines, i.e. sections 1
    to 10 and the script text at the end. No difference to list.
A2. RIGHT. Script reads only (imports, one yaml, ast, git ls-files via game_files.py), writes stdout only. See the note above
    on 72_engine_plan.md.

## Part B. The script against the pseudocode of section 3
B1. RIGHT. `words`: the three conditions (len(w) > 1, w not in SMALL, stem(w) not in SMALL) are the same in both (script line
    332, doc 133-134). Run: words("leave") empty, "leaves" -> {leaf}, "picks" empty, "pick" empty, "picked" -> {picked}, "its" ->
    {its}. No name word of the 190 is dropped by the new condition (probe: empty set).
B2. RIGHT. `Ref`: fields store, id, name, extra, n, thing, slot, same order. Differences are of form only: the script's Ref is not
    frozen and has defaults (extra "", n 1, thing None, slot ""); its hand Refs are built with six arguments. No behaviour differs.
B3. RIGHT. `same_lot`: both require same store, both Items, and (interchangeable_lots or alike). The script calls
    same_lot(x, r), the pseudocode says "r is same_lot with x": both tests are symmetric, so no difference.
B4. RIGHT. Tie line: "neither best_ref nor anything already in also is same_lot with r" is `not any(same_lot(x, r) for x in
    [best_ref] + also)` (script line 362).
B5. RIGHT. `item_ref`: pseudocode takes (store, it, slot); script's takes (store, it) and leaves slot at its default. Same strings
    for extra (title, good, material, base name). The script never worn-lists, so slot is never exercised there.
B6. RIGHT. The script has no `reach`. Nothing in FACTS 1 to 10 depends on it: FACTS 3 and 5 build Refs with item_ref("pack", ...),
    FACTS 8 builds hand Refs directly (script line 667). `Found` is a tuple (ref, also) in the script, a record in the doc: form only.

## Part C. Every line the diff adds, in place

C1. Section 2, list of functions called (doc 85-87). RIGHT. The ten: inventory._stem, ground_items, interchangeable_lots, alike,
    items.base_of, objects.carried, objects.here, ws.player_of, ws.minutes, ws.store.load_place. Each is in FACTS 1 (inventory.py
    76, 413, 239, 279; items.py 182; objects.py 221, 208; world.py 230, 266; campaign.py 1125). The pseudocode calls exactly
    these (stem, reach, item_ref, same_lot) and no other existing function.
C2. Section 2, the 630 bullet (doc 99-103). RIGHT. tools/sim/acting_character_630_test.py:137 selects functions whose args or
    kwonlyargs include actor_id, char_id or character_id (player_of excepted); it fails on players_read(fn, also=("place",
    "acting")) (player_reads.py:25-28: attribute player, place or acting read off a Name in ws, scene, self or an attribute named
    ws). `reach` as written reads ws.player_of, ws.store, ws.minutes, none of which is in that set, and `player.location` has the
    receiver `player`. It would pass. It also holds no literal "player", so the LITERALS fence does not see it.
C3. Section 2, the 632 parenthesis. RIGHT. actor_632_test.py:214 `LEFT = {"scenes": 792, "services": 61}`.
C4. Section 2, "Test files are named as the project names them: a name, the feature's number, `_test.py`" (doc 81). CLOSE.
    451 of the 948 files in tools/sim match name_NNN_test.py; 497 do not (updates_test.py, actions_test.py, mentor_test.py).
    Newer tests are numbered. Correction: "...as the newer ones are named: a name, the feature's number, `_test.py`."
C5. Section 0.1 item 1 (doc 18-20). CLOSE. Six functions (stem, words, reach, item_ref, same_lot, resolve), two of them one
    expression: RIGHT. But "two records: a way to reduce a word, a list ..., and a rule" names three things after "two records";
    the records are Ref and Found. Correction: "and two records (Ref, Found); with them: a way to reduce a word, ...".
C6. Section 0.1 item 2 "two test files", item 3. RIGHT. Section 2 table has two test files and no tool.
C7. Section 0.2 and 0.3 (doc 33, 40). RIGHT. `ws.acting` exists (630 test line 46); R1_build_reader.md exists beside the doc.
C8. Status line (doc 7-8): "CHECKS.md records what has checked it, and its amendments". CLOSE. CHECKS.md lists amendments A1 to A7
    under "waiting, not applied" and says the text is frozen at sha 086546c8 "unchanged since"; both are now untrue, and the
    reader's amendments are not in it. Correction: update CHECKS.md, or say "records the checks, and the amendments up to FC_B1c".
C9. Section 3 `reach` sources (doc 149-163). RIGHT. objects.carried(store, cid) objects.py:221 returns Entity rows;
    c.equipment is dict[str, Item] (models.py:299) so .items() gives (slot, Item); c.key_items list[KeyItem] (300-301);
    ground_items(state, now) inventory.py:413 and load_place campaign.py:1125; objects.here(store, place, now) objects.py:208;
    player.location (models.py:316); Item.uid, KeyItem.id, Entity.ref and .name all exist (FACTS 1 field lists).
C10. `raise ValueError` and `ws.player_of` (doc 153, 245). RIGHT. world.py:233-235 raises ValueError for any id but self.acting.
C11. `inventory.alike` and `interchangeable_lots` (doc 169-172). RIGHT. alike (inventory.py:279): model_dump equal but for uid,
    "nothing a player can see tells them apart". interchangeable_lots (239-243): stack_size > 1, same base and good, all else equal
    but uid and quantity. The doc's comment says this.
C12. Section 3.1, "picks" and "leaves" (doc 198-200). RIGHT. Run through the copied words: "picks" empty, "leaves" {leaf}.
    Without the third condition (probe2) "picks up the stone" and "He picks up the stone" pick a pickaxe in hand; with it, nothing.
C13. "in a pack whose only sword it is" (doc 225). RIGHT. FACTS 8: "the sword", pack of one longsword: longsword. FACTS 10: on the big
    pack "sword" gives shortsword and 2 tied.
C14. Section 3.1, the `inventory.alike` sentence (doc 240-241). RIGHT. FACTS 8: two plain longswords, "the longsword": pack:
    longsword, no tie. Without alike, stack_size of a longsword is 1 so they would tie, as R1 said.
C15. "reach only reads" paragraph (doc 243-246). RIGHT. ground_items assigns state.ground on the loaded PlaceState only
    (inventory.py:416); simlib.py:1128 stood_beside exists and does what section 6 says (deep copy under that id, setattr of
    fields, ws.player_of replaced; `del ws.player_of` restores); player_of raises ValueError.
C16. "The item box is not listed" paragraph, facts (doc 248-250). RIGHT. can_store (inventory_actions.py:97) reads self.place
    (world.py: places[self.player.location]), guild_perks() -> self.rank -> self.player.guild_rank (guild_actions.py:22-26) and
    box_open() -> self.fld = self.player.field (field_actions.py:923-928, 268); box_open pops a run-out box from memory.
C17. Same paragraph, last sentence: "It lands with the `store` kind (doc 72, 3.7), where the box is first needed". CLOSE. In doc
    72 3.7 the `store` row has among = pack, key (the box is its destination); the first row whose `among` lists the box is
    `retrieve` (box, pack). Correction: "It lands with the `store` and `retrieve` kinds (doc 72, 3.7); `retrieve` is the first to
    list it."
C18. "Ref.thing is for reading" paragraph (doc 253-256). CLOSE. Pack, worn, key live: RIGHT (c.inventory, c.equipment, c.key_items
    are ws.player's own objects). Ground copies (Item.model_validate, inventory.py:417): RIGHT. Loose things copies
    (store.find_entities builds Entity.model_validate_json, campaign.py:541-555): RIGHT. A rollback replaces ws.player: RIGHT
    (630 test line 50-51). Off: things in hand also come from objects.carried, which is the same fresh load, and the paragraph
    does not name them. Correction: "for the ground, for things in hand and for loose things it is a copy".
C19. Section 4, "47 of them", "fourteen", "one that shows a limit, and three where nothing changes" (doc 271-272). RIGHT. FACTS 8
    table has 47 rows (lines 159 to 205); 14 marked differs; the doc's table has 18 rows: 14 differs, the griffon down row (same,
    wrong both ways), and three "same" (axe, leather, seer's cowl). Eleven plain fixes + "the leaves" + two losses = 14.
C20. "an ability" (doc 301). RIGHT. Case an_ability_used_as_an_item_is_the_ability, step use / "Mending Light"; its scene has
    abilities [fireball, mending_light] (interp_cases.yaml ~410-415), so the thing named is an ability, not an item. 72 steps, 35
    phrases, 12 both-nothing: FACTS 7.
C21. The five places using unambiguous=True (doc 306-309, 410). RIGHT. grep over the whole tree outside tools/sim: compound_turn.py:118,
    custody_give.py:123, custody_return.py:294, inventory_actions.py:991 and 1052. Five. The added sentence (rank settles ties
    find refuses) is true: find(unambiguous=True) returns None on an equal score between lots that are not interchangeable.
C22. Section 5, three recordings (doc 319-320). RIGHT. data/replay/sessions holds stub_fight, stub_party, stub_short.
C23. "a replay writes a scratch save" (doc 320-321). RIGHT. tools/rerun.py:423-427: start.db copied into saves.scratch(name).
C24. "Only drop's is written down (FACTS 8)" (doc 323). CLOSE. FACTS 8 records only on_drop's order. But doc 72 3.7 writes the
    stores (`among`) for store, retrieve and pick_up, and 3.6 for drop. What is not written is the order each handler asks today's
    finders in, for any but drop. Correction: "Only drop's finder order is written down (FACTS 8); doc 72 3.7 gives the stores for
    three more."
C25. Section 6 set-up (doc 334-340). RIGHT for `simlib.campaign`, `stood_beside(ws, "another", location=...)` (location is set
    through **fields), `del ws.player_of` (630 test, the finally block). Note for the builder, not a falsehood: the copy carries the
    first character's pack with the same uids; the second-character row says "its own pack", so the test must replace it.
C26. Same paragraph, the plural rule and 173 (doc 339-340). CLOSE. The script (plural_name, line 527) tests whether the part
    before " of " ends in "s", not the whole name. Both rules leave out the same 17 names (probe), so 173 of 190 stands. Correction:
    "a name whose part before ' of ' already ends in 's' is left out".
C27. Changed rows of the table, rule tests (doc 347, 353, 358). RIGHT. Row 4: words("leave") and ("picks") empty, ("leaves")
    {leaf}: passes. "picks up the stone" does not match a pickaxe: FACTS 8, passes both as a name and whole. Two plain longswords:
    FACTS 8 pack: longsword, no tie. A builder can write each from the text.
C28. Changed or new `reach` rows (doc 363-367). RIGHT, reasoned from code. List per store in order of among, each Ref with store,
    id, n, thing, worn slot: yes. Unknown store: ValueError by the pseudocode. Unchanged digest and ws.player.model_dump(): reach
    mutates only the throwaway PlaceState (ground_items) and calls no save; objects.here/find_entities only read. Second character:
    player_of("another") gives the copy, whose pack is c.inventory of that copy, carried is owner "another", ground and lying are
    read at the copy's location; none of the first's appear if the test gives the copy its own pack. Unknown id: player_of raises
    ValueError first, before any store is read (also for an empty `among`).
C29. Section 7 (doc 376-392). RIGHT. `==`; the quoted words are in acting_character_630_test.py:153, 161, 208; the same file
    fails both for a count over (153) and a count that fell, and line_patterns_648_test.py:231-232 lowers its table when one
    goes. 57 in 13 files, 38 in inventory_actions.py: FACTS 2.
C30. Sections 8 and 9 as changed (doc 399, 404, 423-433). RIGHT. The slot bullet matches the Ref; item 4 matches section 5 and
    3.1; "item 3" cross-references (doc 228, 427) point at the right item; doc 72 section 9 item 6 exists (72_engine_plan.md:937).
C31. Section 10, first bullet heading "Measuring changed the design six times before the freeze, and four more after the fresh
    reader" (doc 448-454). CLOSE. Counts match the lists: six (the "-ies" rule, the "-ff" rule, whole_words, the one-letter
    word, the title kept out of the name, stacks kept out of also) and four (a small word's other forms, identical gear, the box,
    the parameter's name). But the box and the parameter's name came from the reader's reading, not from a measurement.
    Correction: "Measuring and reading changed ...".
C32. The same bullet's list items. RIGHT, as above; "One rule I added (for 'axe') ... out [FACTS 10]": FACTS 10 last paragraph.
C33. Section 2 (doc 105-108), "I expect no count to move; the builder runs this test". NOT CHECKABLE: a prediction about code that
    does not exist; nothing calls holding.py, so by the test's header (a census from the doors a line comes in by) it is likely.

## Part D. Does the amended document answer the reader (R1_build_reader.md)?

| R1 item | Answer | Where | Sound? |
|---|---|---|---|
| Must-fix 1, the comparison tool | Answered, as R1's smallest fix (take it out) | Section 5; 2 table; 8; 9 item 4 | Yes. The three reasons given are true (C22, C23, C24). |
| SF1 parameter `actor` | Answered | 0.2; 2 (630 bullet); 3 `reach(ws, actor_id, among)` | Yes (C2). |
| SF2 second-character test | Answered | 6 set-up and two rows; 3.1 | Yes (C25, C28). |
| SF3 `<=` against `==` | Answered, equality | 7 pseudocode and paragraph | Yes (C29). |
| SF4 plural helper | Answered, named | 6 set-up (quests.plural of the part before " of ") | Yes, with the wording point in C26. |
| SF5 inflected verbs | Answered, second condition in `words` | 3 words; 3.1 SMALL; 6 rows 4 and 9 | Yes (B1, C12). |
| SF6 digest row | Answered | 6 `reach changes nothing` row | Yes: adds ws.player.model_dump() (C28). |
| SF7 unstated details | Answered in part | ValueError (3, 6); frozen records (3); test file naming (2) | Mostly. Naming gives a pattern, and the fence test is still called finder_census_test with no number (C4); numbers come at build (doc 72 3.1). |
| DC1 `reach("box")` reads the scene's one player | Answered differently: the box is taken out of reach, not rebuilt from player | 3.1 box paragraph; 9 item 4 | Sound. Rebuilding from player would write a second copy of can_store's rule (place storage, guild perks, field box), against "call it and do not write a second one"; the cost is an edit later. Wording point C17. |
| DC2 `Ref.thing` live or copy | Answered | 3 Ref; 3.1 "Ref.thing is for reading" | Yes, with the omission in C18. |
| DC3 worn Ref lacks slot | Answered | 3 Ref slot, reach worn line; 8 | Yes. |
| DC4 identical gear ties | Answered | 3 same_lot with alike; 3.1 also; 6 row | Yes (C14). |
| DC5 five unambiguous places | Answered | 4 last paragraph; 8 | Yes (C21). |

R1's questions for the owner 1 to 4 are answered by the document's choices (tool out, box out, alike, equality) and each cut
is offered for reversal (9 item 4). Its "did not check" items are not in the list asked.

## Part E. One pass for things that disagree
E1. RIGHT. "seven" stores: none left in the doc; six everywhere (0.1 item 1 aside, 3 Ref, reach, 6).
E2. RIGHT. `actor` alone: none; `actor_id` throughout (0.2, 2, 3, 6).
E3. RIGHT. The tool is out of the build in 0.1, 2, 8, 9 item 4; later mentions (3.1? no; 5, 9 items 2 and 3, 10) speak of it as a
    later thing ("once the first move build has made it", "until the tool exists").
E4. RIGHT. No box in any test row (6); the 6 setup paragraph no longer describes a box.
E5. RIGHT. FACTS cites checked: 1 (functions, SMALL), 2 (57), 3 and 5 (190, 173), 4 (230, 11, 5, 3, 3), 7 (72 steps), 8 (rows,
    47), 9 (48 tests), 10 (cost, axe rule) all land on the section that holds them.
E6. RIGHT. `<=` appears once in the doc (doc 183, a subset test in resolve); section 7 is `==`.
E7. WRONG. Section 10 last line (doc 456-457): "This is the text that follows the second check's corrections." The text now also
    follows the fresh reader's amendments (this check is the third round). Correction: "This is the text that follows the fresh
    reader's amendments (R1_build_reader.md); the checks and amendments are in CHECKS.md."
E8. CLOSE, outside the doc. doc 72 (72_engine_plan.md:797) still shows `assert count <= CENSUS` and line 914 "The tool of 3.2"
    for the comparison; doc 72a says it stands where they differ (doc 72a line 4; 72 line 144), so no contradiction in force, but a
    reader of doc 72 alone sees the old version. CHECKS.md "frozen, unchanged since" is stale (see C8).
