# Third fact check of docs/design/72a_b1_one_resolver.md (tree codex/trial-62), changed lines only

Probes: scratchpad b1\recheck3\ (b1_facts.py = the copied script, out.md = its output, probe.py, bare.py). All read-only.

## SUMMARY

Counts over 43 numbered findings: RIGHT 33, CLOSE 8, WRONG 1, NOT CHECKABLE 1 (dropped for lack of a source: 0).

Is any statement in the changed lines false?  No. The one WRONG is in CHECKS.md (a new file), not in the lines of
spec_changes3.diff. No line the diff adds is false as written; six are loose (CLOSE: C1, C10, C13, C16, C20, C27). D1 and D2 are outside the diff.

WRONG
- C32 (CHECKS.md, last paragraph of "What each found wrong"): "Among its fifteen near-misses, one changed what the
  document says". FC_B1b near-misses 4, 6, 7, 8, 9 and 10 each changed the text (diff: "eight functions ... lying or for
  sale", the guild case in section 6, "a key item, a quest's title, a room, a spell", the 0.3 mark, three test rows).
  Smallest fix: "one changed the design (`whole_words` gives up more than one case); five more changed wording or tests".

CLOSE (smallest correction)
- C1 0.1 item 1 "two of them one line long": item_ref is written over 3 lines (doc 159-161) and same_lot over 2 (163-164).
  They are single expressions. Say "two of them a single expression".
- C10 3.1 "she leaves it would pick the silverleaf through the word inside a word": FACTS 8 prints only the strict result
  (nothing). The loose result (silverleaf) is true (I ran resolve without whole_words: silverleaf) but is not in FACTS.
  Fix: add the loose row to the script, or drop the claim of measurement for it.
- C13 3.1 "handed 'sword' as a name, the rule finds the longsword", cited FACTS 8, 10: FACTS 8 has "the sword" against a pack
  holding only a longsword (finds it); FACTS 10 asks "sword" of the big pack and gets shortsword and 2 tied. Fix: "handed
  'the sword' with only a longsword in the pack, the rule finds the longsword".
- C16 Section 4 "four that show a limit": the count is right (rows 274 to 277) but only the griffon row is a limit; two are
  ties shown by `also`, one is the possessive guard (seer's cowl, nothing both ways). Fix: "four more, which agree".
- C20 Section 4 "a key item, a quest's title, a room, a spell": Mending Light is an ability (interp_cases.yaml:413, scene
  `abilities:`; case name an_ability_used_as_an_item), not a spell. "purse" and "receipt" are in none of the four kinds
  (the text says "much of", so it stays true). Fix: "an ability" for "a spell".
- C27 Section 9 item 3, "she leaves it drops the silverleaf" (loose): same point as C10; FACTS 8 has the row but not that answer.
- D2 0.3 defines five marks; line 101 uses `[checked: the test's own header]`, a sixth form. Fix: "[checked]" there, or add the form.

## A. The facts made again

A1. RIGHT. Script copied from FACTS.md (lines 276 to 791) to recheck3\b1_facts.py, run from the worktree root with
    PYTHONUTF8=1. Its output against the whole of FACTS.md (sections 1 to 10 and the script text), CR removed: identical, `diff`
    empty. Differences: none.
A2. RIGHT. `git status --short` before and after: identical (00_start_here.md, 72_engine_plan.md modified; 72a_b1_one_resolver.md
    and 72a_b1_one_resolver/ untracked). My own files are all under the scratchpad.

## B. The script against the pseudocode

B1. RIGHT. Tie line. Doc (179): "r is not same_lot with best_ref or with anything already in also". Script:
    `not any(same_lot(x, r) for x in [best_ref] + also)`. Same behaviour on the reading "neither". same_lot is symmetric in
    effect: inventory.interchangeable_lots (engine/inventory.py:239) needs stack_size(first) > 1 and equal (base, good), so
    argument order does not matter. Case run: raw iron, raw bog iron lot, raw bog iron lot, "the iron": ref raw iron, also
    [raw bog iron] once. (A reader could parse the doc's sentence as "(not same with best_ref) or (same with also)"; the
    script is the intended one. Not marked CLOSE since the plain reading is "neither".)
B2. RIGHT. TRY_XE is False at b1_facts.py:27, read only at line 42 inside stem, set True at line 503 and False again at 506,
    around the two lines that compute `after` and `left`. Everything printed before (sections 1 to 9, the section 10 table)
    is computed before 503, and `words`/`resolve` keep no cache. FACTS sections 1 to 9 equal the second check's, so no other
    number is touched.

## C. Added lines

C1. CLOSE (above). 0.1 item 1.
C2. RIGHT. "six small functions": FACTS has no count; section 3 defines stem, words, reach, item_ref, same_lot, resolve (six);
    records Ref and Found (two); SMALL is a constant.
C3. RIGHT. 0.1 item 4, "eight functions ... at 57 places" (FACTS 2: 57 calls in 13 files). The eight: .carried_named (things in
    hand, scenes/inventory_actions.py:431), .find_key (key items held, :134), .ware_asked (wares for sale,
    scenes/shop_actions.py:75), equipment.find (worn or pack, engine/equipment.py:83), inventory.find (a bag, :246),
    inventory.pick_up (what lies on the ground, :425), inventory.take (a bag, :268), objects.find (things lying or carried).
    Each is a look-up among things held, lying or for sale.
C4. RIGHT. 0.3 mark: FC_B1.md and FC_B1b.md exist beside the document in 72a_b1_one_resolver/. (See D2 for the one other form.)
C5. RIGHT. Section 1 opening: four table rows are marked [checked]; equipment.find and ware_asked are counted in FACTS 2 and in
    section 7; the text says only that the author has not read them.
C6. RIGHT. Section 2 row: SMALL, stem, words, Ref, Found, reach, item_ref, same_lot, resolve; section 3 defines exactly these nine.
C7. RIGHT. 3.1 "As a name the reader gave they are still found": handaxes, battleaxes, greataxes each find their axe (run:
    handax, battleax, greatax lie inside the longer keys). "with whole_words they are not found": run, all three give none.
    (Not printed in FACTS, but true by the copied functions.)
C8. RIGHT. "A rule for them was tried and taken out: it stopped 'the axe' from finding a battleaxe": FACTS 10 last paragraph
    (with the rule: nothing; without: battleaxe). "No name word ends in fe": FACTS 4, 0.
C9. RIGHT. 3.1 whole_words heading and the second sentence of its first paragraph "with whole_words it finds nothing": FACTS 8
    row "she leaves it", nothing.
C10. CLOSE (above).
C11. RIGHT. "'I drop my sword' finds a longsword today and nothing under it": FACTS 8 row (today pack: longsword; rule nothing).
C12. RIGHT. "the same holds for bow, axe, wood and leaf": FACTS 10, inventory.find gives shortbow, handaxe, wooden shield,
    silverleaf; whole_words gives None for each.
C13. CLOSE (above).
C14. RIGHT. 3.1 "B1 builds both ways ... decided when the first handler moves (section 9, item 3)": item 3 is that question.
C15. RIGHT. Section 4 "44 of them": FACTS 8 table has 44 rows (counted by script over the table). "the fourteen that differ": 14 rows
    marked differs in FACTS 8; the doc table lists the same 14 (rows 260 to 273), each with the same Today and Rule answers.
C16. CLOSE (above).
C17. RIGHT. New row "A longsword in the pack / I drop my sword / the whole line / The longsword / Nothing / differs, and a loss":
    FACTS 8, same.
C18. RIGHT. "eleven of the fourteen plain fixes, 'the leaves' either way, the two whole lines ... losses": 11 + 1 + 2 = 14; the two
    losses are "I drop the axe" and "I drop my sword" (whole-line rows ending in a name end).
C19. RIGHT. "both find nothing for 12 of the steps": FACTS 7 (12). The 12 (run): hunt three merrows, bandit captain, guild badge x2,
    "1" x2, purse x2, the back room, Mending Light, receipt x2. "both pick a wrong thing for some others": run, e.g.
    "sealed letter" -> sealed codex, "wolf contract" -> wolf meat, "1 silver" -> silverleaf, both rules.
C20. CLOSE (above).
C21. RIGHT. Section 6 set-up: can_store (scenes/inventory_actions.py:97) = place.storage, or place.type == "guild" and
    guild_perks()["storage"] (perks of the rank, guild_actions.py:25), or box_open(); box_open (scenes/field_actions.py:923)
    reads self.fld = self.player.field (:268), true while "until" is later than the minute.
C22. RIGHT. Row "One thing, then two stacks of another that ties with it: also names the other thing once": ran the copied
    functions, ref raw iron, also [raw bog iron] (once); the pseudocode as written (with "or with anything already in also")
    passes; the earlier tie line would have given two.
C23. RIGHT. Row "wolf-hide finds raw wolf hide": run, ref raw wolf hide; also with "wolf_hide". Pseudocode passes.
C24. RIGHT. Row "sword finds a longsword as a name, nothing with whole_words": run, longsword / none. Pseudocode passes.
C25. RIGHT. Section 7: no file in game_files() (403) has `from engine.inventory|objects|equipment import find|take|pick_up`
    (ast over the list: none; grep over the tree: the only `from engine.inventory import` lines import _stem, Good, GOODS).
    FC_B1b.md:37 and :86 say the same.
C26. RIGHT. Section 8 bullet "Three plurals ... So with whole_words they are not found": as C7.
C27. CLOSE (above).
C28. RIGHT. Section 8 bullet "It does not choose how a whole typed line is matched. Both ways are built and tested (3.1)": test
    rows for whole_words and for "sword" exist in section 6.
C29. RIGHT. Section 9 item 2: eleven of the fourteen, one ("the leaves"), the other two = whole_words losses, agrees with section 4
    and FACTS 8.
C30. RIGHT. Section 9 item 3: "I drop my sword" backed by a FACTS 8 row; the refusal ("You aren't carrying that.",
    scenes/inventory_actions.py:464) is today's text for nothing found. Section 9 item 4 "as eight functions do today": eight, C3.
C31. RIGHT. Section 10 as it stands: six design changes listed (-ies, -ff, whole_words, one-letter word, title kept out,
    stacks kept out of also); the axe rule is FACTS 10; "reach read against the code and not run" is true; CHECKS.md exists.
C32. WRONG (above). CHECKS.md.
C33. RIGHT. CHECKS table: FC_B1 20 + 15 + 4 + 1 = 40 (FC_B1.md summary); FC_B1b 32 + 15 + 3 + 1 = 51 (FC_B1b.md summary);
    "output made again: the same" in both (FC_B1.md A1, FC_B1b.md A1). The account of FC_B1's wrongs (possessive twice, wares,
    pointer), of its four design changes (titled item #9, two stacks #10, can_store #3, pick_up #5) and of FC_B1b's three wrongs
    (stack in also, five/six functions, the miscount) agree with the reports.
C34. NOT CHECKABLE. CHECKS.md "Each check was made by a fresh Sonnet helper": neither report names its model.
C35. RIGHT. CHECKS says the document's section 10 follows the second check's corrections: the diff is the set of FC_B1b fixes.

## D. Whole document

D1. CLOSE. docs/design/72_engine_plan.md:796 still says "56 when B1 lands"; 72a says 57 (FACTS 2). 72a:4 says 72a stands where
    they differ, so 72a is right; doc 72 line is stale (outside the document, so not counted against 72a).
D2. CLOSE. See the list above: `[checked: the test's own header]` at 72a line 101 is a mark 0.3 does not define.
D3. RIGHT. No stale text found for: display_name as a name, an "fe" rule, a second-character test (only "A test with a true second
    character waits", line 346, which is meant), 56 calls, 13 differences, 40 rows, "five functions". Numbers agree across
    sections: 57 and 13 files and 38 (0.1, 7, FACTS 2); 190, 188, 165/173, eight of 173 (1, 6, FACTS 5); 44, fourteen, eleven
    (4, 9); 18 words in SMALL (3, 3.1); 48 tests (2, FACTS 9); "five places" for unambiguous=True (8; grep: five call sites).
D4. RIGHT. Every function named is defined in section 3 or is an existing one in FACTS 1; FACTS cites (1, 2, 3, 4, 5, 7, 8, 9, 10)
    point at the sections that hold the thing cited.
