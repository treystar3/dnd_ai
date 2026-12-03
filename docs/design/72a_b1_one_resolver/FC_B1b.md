# Second fact check of docs/design/72a_b1_one_resolver.md (tree codex/trial-62)

Marks: RIGHT, CLOSE, WRONG, NOT CHECKABLE. Probes and their outputs are in scratchpad b1\recheck2\ :
b1_facts.py (copy of the script), out.md (its output), lib.py (loads the rule and the 190-item pack from the copy),
d1.py to d8.py
with d1.out to d4.out. All read-only. Nothing was written to the tree by me except Python's own __pycache__ (git-ignored).

## SUMMARY

Counts over 51 numbered findings (A 2, B 7, C 32, D 10): RIGHT 32, CLOSE 15, WRONG 3, NOT CHECKABLE 1. Dropped for lack of a
source: 0 (the one claim with no trace, the tried "axe" rule, is marked NOT CHECKABLE, C17).

Faults that would stop a builder or mislead the owner, worst first:

1. WRONG (D4, C15) `also` still holds two stacks of one thing when the best match is a different thing. The pseudocode and
   script compare a later tie only with `best_ref`. Pack: raw iron, raw bog iron lot b1, raw bog iron lot b2; phrase "iron":
   ref = raw iron, also = [b1, b2], and b1, b2 are the same lot. The text says "less other lots of the same thing" and the
   test table has only the case where the stack is the best itself. A later "which did you mean" would ask "raw bog iron or
   raw bog iron". Fix text: "less any Ref that is the same lot as the best or as one already in `also`"; fix code:
   `not any(same_lot(x, r) for x in [best_ref] + also)`; add a test row for it.
2. WRONG (C33) Section 10 says the first check marked "4 wrong: the possessive fault, a list that named a shop's wares, a
   count of functions, and a pointer to a note that was not there". FC_B1 marked the count of functions CLOSE (C1). Its 4 WRONG
   were C11 (wares), C24 and D8 (both the possessive), C25 (pointer): three faults. Also 20 + 15 + 4 is 39 of 40; one was NOT
   CHECKABLE. Fix: "it marked 20 right, 15 close, 4 wrong (the possessive fault twice, a list that named a shop's wares, a
   pointer to a note that was not there) and 1 not checkable. The count of functions it marked close."
3. WRONG (C4) 0.1 item 1 says "five small functions". The pseudocode defines six: stem, words, reach, item_ref, same_lot,
   resolve. The section 2 table row for holding.py lists `SMALL, stem, words, Ref, Found, reach, resolve` and leaves out
   item_ref and same_lot. Fix: "six small functions" and add `item_ref`, `same_lot` to the table row.
4. CLOSE (C18, D2, D3) `whole_words` costs more than "I drop the axe". With whole_words true every bare head word of a
   one-word compound finds nothing: "sword" (shortsword, longsword, greatsword), "bow" (4 names), "axe" (3), "leaf" or
   "leaves" for silverleaf, "helm", "hide" (6), "wood" (7); and every plural of the three axes ("the battleaxes", "the axes").
   Today's `inventory.find` finds all of these. Section 3.1 says the three axe plurals "are still found" and section 8 says
   "found only as a part of a word"; true only with whole_words false. The doc's one named cost is the axe. Fix 3.1: after
   "The cost is paid only when..." add: "It is paid for every one-word compound said by its last part (the sword, the bow,
   the leaves) and for the plurals handaxes, battleaxes, greataxes, when the whole line is handed over."
5. CLOSE (B7) The census as written in section 7 ("under whatever name the file imports the module") is wider than the
   script, which sees only `from engine import X [as Y]` and `import engine.X as Y`. `from engine.inventory import find`
   then a bare `find(` call, or `engine.inventory.find(...)`, is not counted by the script. grep finds none today, so 57
   holds. Fix: write the rule as "through `from engine import X [as Y]` or `import engine.X as Y`" or widen the script.
6. CLOSE (C1, C30) "eight functions look a name up among held things": `ware_asked` looks among a seller's wares
   (scenes/shop_actions.py:75), `inventory.pick_up` among what lies on the ground. Fix: "eight finders look a name up among
   what is held, lying, worn or sold". Same words in section 9 item 3 ("which held thing a name names, as eight functions do").
7. CLOSE (C24) Section 6: "An item box is here when the place has storage, or when the character's field["box"] holds a
   time not yet reached". `can_store` (scenes/inventory_actions.py:97) also has a guild case: a guild place whose rank gives
   the storage perk. `field` is the player's (`self.player.field`, scenes/field_actions.py:268), and box_open is at
   scenes/field_actions.py:923. Fix: add "or the place is a guild and the character's rank gives storage".
8. CLOSE (C23) "that pack lacks the key items and quest things those cases hold, so both find nothing for 12 of the steps".
   The 12 are accept_quest x4 ("hunt three merrows", "bandit captain", "1" twice), show "guild badge" x2, steal "purse" x2,
   give "receipt" x2, unlock "the back room", use "Mending Light". Only the badge and receipt are key or quest things; the
   rest are a quest's title, a purse, a room, a spell. Fix: "things the pack does not hold (key items, quest titles, a room,
   a spell)".
9. CLOSE (C13) `[read: FC_B1]` and `[checked: the test's own header]` are used but 0.3 defines only measured, checked, owner,
   mine. Add one line to 0.3: "`[read: FC_B1]` read in the first fact check, folder 72a_b1_one_resolver/FC_B1.md".
10. CLOSE (C26) Section 6 table: a builder can write every row and the pseudocode passes all 21 as written. Behaviour no row
   pins: "-" and "_" turned to spaces in `words`; the one-letter word dropped other than via the possessive ("candles x3");
   `same_lot` across stores (a torch in the pack and one in the box is a tie, `also` = [box]); the whole_words loss of
   part-of-word names (finding 4); two lots of one thing behind a different best (finding 1). Add rows for them.

## A. The facts made again

A1. RIGHT. Copied the script out of FACTS.md (lines after "## The script", inside the python fence) to recheck2\b1_facts.py,
    ran `PYTHONUTF8=1 python b1_facts.py` from the worktree root, output to recheck2\out.md. Compared with FACTS.md:
    identical, byte for byte apart from CRLF versus LF line ends (my redirect wrote CRLF; after removing CR, `diff` is empty;
    this includes sections 1 to 9 and the script text at the end). Differences: none.
A2. RIGHT. `git status --short` before and after: identical (the five lines you named: 00_start_here.md, 72_engine_plan.md,
    72a_b1_one_resolver.md, 72a_b1_one_resolver/ and nothing else). Python writes __pycache__ for the modules it imports;
    those are git-ignored and do not show. The script itself opens no save and writes only to stdout.

## B. The script against section 3, line by line

B1. RIGHT. SMALL: 18 words in both (17 of objects._STOP at engine/objects.py:25 plus "leave"); FACTS 1: missing: none.
B2. RIGHT. `stem`: "ies" rule (len > 4, last three letters off, then "y"), `inventory._stem`, "ve" rule (len(r) >= 4, two off,
    then "f"), else "ff" rule (len(r) >= 4, one off). Same order, same thresholds, `elif` is "else if". The `fired` list ignored.
B3. RIGHT. `words`: lower, "_" and "-" to spaces, runs of a-z, `len(w) > 1`, `w not in SMALL` tested on the raw word before
    the stem, set of stems. Same. (The script also accepts None as text; harmless.)
B4. RIGHT. `Ref` fields and `item_ref` (name = it.name; extra = title + good + material + base name; n = quantity; thing = it).
B5. RIGHT. `same_lot`: same store, both Items, `inventory.interchangeable_lots`. Same.
B6. RIGHT. `resolve`: shared uses `w in more` or (not whole_words, len(w) >= 3, `w in m` for some m: substring, equal included);
    skip when empty; full = own non-empty and own <= asked; rank tuple (1 or 0, size(own) if full else 0, size(shared));
    greater rank replaces and clears also; equal rank and not same_lot(best_ref, r) appends. Same. Only differences:
    the script returns a tuple, the text a `Found`; the script has no `reach` and so no raise (nothing to compare).
B7. CLOSE. The census rule. Section 7 pseudocode: files = game_files() less engine/holding.py (same as the script); calls of
    find/take/pick_up of engine/inventory.py, find of engine/equipment.py, find of engine/objects.py "under whatever name the
    file imports the module", and any method named find_key, carried_named, ware_asked. The script: MODS and ANY the same; but
    the alias map is built only from `from engine import X [as Y]` and `import engine.X as Y`, and only `Name.attr(` calls
    are matched. Not seen: `import engine.inventory` plus `engine.inventory.find(`, `from engine.inventory import find`.
    grep (engine scenes services core npc storage ui llm and root): no such form exists today, so 57 is not affected. The
    syntax-error skip (`except SyntaxError: continue`) would also hide a file silently. Smallest fix in C section, finding 5.
    Independent grep of `inv.find(` 23, `inventory.find(` 4, `inv.take(` 8, `inventory.take(` 1, `inv.pick_up(` 1,
    `objects.find(` 4, `equipment.find(` 4 gives 45, plus the script's 4 + 5 + 3 methods = 57. Agrees.

## C. The lines the spec diff adds

C1. CLOSE (0.1 item 4). "eight functions look a name up among held things". The eight are: inventory.find, inventory.take,
    inventory.pick_up, equipment.find, objects.find, find_key, carried_named, ware_asked (FACTS 2 table: 27, 9, 1, 4, 4, 5, 4,
    3). Their sum is 57, so the count is of exactly those eight. But ware_asked looks among a seller's wares
    (scenes/shop_actions.py:75-90) and pick_up among the ground (engine/inventory.py:425). "held things" is off.
C2. RIGHT. 57 = 27 + 9 + 1 + 4 + 4 + 5 + 4 + 3 (FACTS 2) and my grep (B7).
C3. CLOSE (0.1 item 4 and section 1: "at least four different rules for matching a word"). True as a floor, but the table's
    four rows are not four matchers: `_stem` is a word rule, not a finder (the table says so), and `find` and `find_key`
    reduce a word identically (rstrip every "s", inventory.py:249, inventory_actions.py:135); they differ in text searched
    (display name, good, material, base versus the key's name), stop words (find_key has no "some") and "-" handling
    (find splits it, find_key does not). The two finders the doc says it has not read are different again: equipment.find
    (engine/equipment.py:83) is a substring of the whole query or a base id or a 1-based number; ware_asked a word-boundary
    regex then a head-word rule. So there are at least five matching rules; the doc's number is safe, its table is not that.
    Smallest fix: "at least four" stays; in section 1 change "four rules for a word" to "four ways to reduce and match a
    word".
C4. WRONG (0.1 item 1, section 2 table). See summary 3. Six functions are defined in section 3: stem, words, reach, item_ref,
    same_lot, resolve (plus constant SMALL and records Ref, Found).
C5. RIGHT. Section 2 list of existing functions: inventory._stem, ground_items, interchangeable_lots, items.base_of,
    objects.carried, objects.here, ws.player_of, ws.can_store, the ws.minutes property, ws.store.load_place. Each is called in
    section 3 (stem; reach "ground"; same_lot; item_ref; reach "hand"; reach "lying"; reach first line; reach "box"; reach
    "ground" and "lying"; reach "ground"). The pseudocode calls nothing else (record attribute reads and the constructors
    aside). FACTS 1 has file, line, signature of each (inventory.py 76, 413, 239; items.py 182; objects.py 221, 208;
    world.py 230, 266; inventory_actions.py 97; campaign.py 1125). items.display_name is still in FACTS 1 but no longer listed
    or called: correct.
C6. RIGHT. "All are reads but one: ws.can_store can drop a run-out item box from memory (3.1)". can_store
    (scenes/inventory_actions.py:97) calls box_open (scenes/field_actions.py:923) which pops self.fld["box"] (self.player.field)
    when b["until"] <= minutes. Strictly `ground_items` also assigns `state.ground` (engine/inventory.py:416), but on a
    fresh copy from load_place (storage/campaign.py:1125 builds a new PlaceState from the row), as 3.1 says.
C7. RIGHT. owned_state_633_test header: fails on a module-level name written after import. SMALL a constant and no cache is
    right.
C8. RIGHT. acting_character_630_test (read in full). It holds: (a) player_of answers only for the scene's own id and refuses
    others; (b) behaviours of act/ruling/targets for a second record; (c) fences over game_files(): no function with a
    parameter named actor_id, char_id or character_id reads ws.player, ws.place or ws.acting (self too) ; engine files read
    `ws.player`/`scene.player` only in the recorded counts (READS, a count only falls); the string "player" only in the
    recorded places (LITERALS). Would engine/holding.py as designed pass: yes. `reach(ws, actor, among)` has a parameter named
    `actor`, which fence (c) does not match, and even as `actor_id` it reads only `ws.player_of`, `ws.can_store`, `ws.minutes`,
    `ws.store` (attributes other than player/place/acting); the READS fence matches the attribute `player` only, not
    `player_of`; the local name `player` is not a string constant. The doc's description ("the fence on code that should ask
    for a character and reads the one player instead") is fair. Note `ws.can_store()` reads the scene's own player inside
    (3.1 says so).
C9. RIGHT. actor_632_test counts `\bself\.player\b` only under scenes and services (LEFT = {"scenes": 792, "services": 61},
    tools/sim/actor_632_test.py:213-217). It does not see engine/holding.py.
C10. RIGHT. line_patterns_648_test header: census from each door a line comes in by, followed into what it is handed to,
    counted per file, "a count only falls", a rise only beside a RAISED line naming the feature (RAISED at line 134 of the test).
    holding.py is not reached from any door, so no count moves. "doc 72, 3.5" does have the RAISED text (72_engine_plan.md:619,
    section 3.5 at 567).
C11. RIGHT. determinism_439_test: source rule over game_files(): no unseeded generator, global random, entropy draw, uuid.
    channel_580_test: game code outside ui/ does not print. imports_514_test: no tracked or untracked file imports ollama or
    httpx (git ls-files, plus --others). built_check_775_test: syntactic guard over game_files() (not the tools): only the
    reader calls ast.parse or inspect.getsource, globs *.py, opens a .py by name. holding.py as designed does none. The doc
    gives no content for imports_514 and built_check_775; harmless. One catch for the later census test file: it is a test
    (tools/sim), which these guards do not read.
C12. RIGHT. audit_log_test, updates_test, turn_context_631_test each call `game_files(with_tools=True)` (audit_log_test.py:243,
    updates_test.py:322, turn_context_631_test.py:63), so tools/resolve_compare.py is read. Headers: audit_log: no config read
    that falls back to a data table; updates: nothing outside core/updates reads the update switch; turn_context_631: no field
    of the turn named as a key of an object's __dict__. The tool as described (reads recordings and saves, prints) breaks none
    of them provided it reads no config switch with a fallback. Also 48 tests read the list (FACTS 9): 46 import it, 2 call
    `simlib.game_files` (floor_figures_842, page_words_848); all read it, so the 48 is right.
C13. CLOSE. See summary 9.
C14. RIGHT. Section 3 pseudocode against the code: stem (B2), words (B3), Ref.name ("without its title or a count": Item.name is
    the bare name; the count is added only by label(), engine/inventory.py:188; display_name adds ", title" at
    engine/items.py:178), Ref.extra (title, good, material, base name; "" for hand, key, lying), the raise in `reach`
    (seven store names listed in the Ref block: hand, pack, worn, key, box, ground, lying), item_ref, same_lot,
    the tie line in `resolve`. `inventory.interchangeable_lots(first, other)` exists (engine/inventory.py:239): true when
    stack_size(first) > 1, same (base, good), and equal model_dump apart from uid and quantity. It is what
    `inventory.find(unambiguous=True)` calls at engine/inventory.py:256-258. Comment correct. `inventory.find` reads
    "name and title as one": its text is f"{display_name} {good} {material} {base name}", display_name = "name, title". Right.
    Consequence worth saying: two identical gear pieces (stack_size 1) are never one lot, so two identical longswords are a
    tie in `also` (probe d3: also = [q2]) and `inventory.find(unambiguous=True)` answers None for them (same result).
C15. CLOSE. `Found.also` ("less other lots of the same thing"). Only lots of the same thing as the returned Ref are left out.
    See summary 1 and D4.
C16. RIGHT. 3.1 `stem` paragraph against FACTS 4: 230 different words; 11 differ under inventory._stem alone (battleaxe, glaive,
    greataxe, handaxe, hearty, ivory, leafweave, reliquary, shadowweave, stormweave, weave); "ve" acts on 5 (glaive,
    leafweave, shadowweave, stormweave, weave = glaive, weave and three ending in weave); "ies" on 3 (hearty, ivory,
    reliquary); "ff" on 3 (quarterstaff, runestaff, staff); "Three words are left" = handaxe, battleaxe, greataxe; "no
    name word ends in ie" (FACTS 4: 0) and "in fe" (0). 5 + 3 + 3 = 11. Note the "ff" three are not among the 11: the
    game's pluraliser gives "stafves", which `_stem` already maps to "staff"; the "ff" rule is there for the typed "staves".
    The doc says "three rules over today's one, each for names the game has" and does not claim the 3 staff words are among
    the 11. Fine.
C17. NOT CHECKABLE. "A rule for them [the axe words] was tried and taken out: it stopped 'the axe' from finding a battleaxe."
    No such rule is in the script or in either diff; nothing to run. I tried one plausible shape ("-xe" to "-x" for 4 or more
    letters) in probe d6; its patched `stem` did not take (it was not applied to the loaded `words`), so my probe says nothing.
C18. CLOSE. See summary 4. Probe d1 (whole_words true, pack of handaxe, battleaxe, greataxe): "axe" -> None, "axes" -> None,
    "handaxes", "battleaxes", "greataxes" -> None; today finds handaxe, battleaxe, greataxe. Probe d4 (pack longsword, whole
    true): "I drop the sword" -> None, today longsword; crossbow "I drop the bow" -> None; silverleaf "I drop the leaves",
    "I drop the leaf" -> None, today silverleaf. With whole_words false all are found.
C19. RIGHT. 3.1 `reach saves nothing`: ground_items assigns state.ground on the copy `load_place` just built
    (campaign.py:1125-1128, a new object from JSON each time); can_store takes no actor (inventory_actions.py:97) and reads
    the scene's own place and player; `ws.player_of` raises ValueError for any id but `self.acting` (scenes/world.py:230-235).
C20. RIGHT. "`take_object` reads `objects.here`" (scenes/inventory_actions.py:402) "and so does `reach`"; the reader's list
    `targets.targets_for` reads `objects.within_reach` (engine/targets.py:93), which hides physical items not at hand
    (engine/objects.py:214-218). "What reach does not list. People, parts of a place, roads, situations": targets_for lists
    people and companions (targets.py:76-85), parts (86-91), lying and carried things (92-99), roads (100-109), situations
    (112-). A shop's wares are listed in neither (wares_of, scenes/shop_actions.py:71).
C21. RIGHT. Section 4 paragraph: FACTS 8 has 40 rows (lines 158-197 of FACTS.md); 13 are marked "differs" (rope, torches,
    iron longsword, Dawnbreaker "the longsword", torc, raw iron, reliquaries, staves, quarterstaves, the leaves, I look
    around, I leave the rest here, I drop the axe); four "limit" rows (I set down the lamp, the axe, the leather, the seer's
    cowl). "Run as" is said to be the author's choice (the script's WHOLE prefix rule, "I ", "she ", "pick up ").
    The on_drop order is as stated (scenes/inventory_actions.py:451-473: refuse_key, _material_object, carried_named, then
    inv.take on the pack, then drop_object loosely).
C22. RIGHT. Every row of the table against FACTS 8 (held, typed, today, rule): all 17 agree, in text and in same or differs.
C23. CLOSE. See summary 8. 72 steps, 35 phrases, same 72, different 0, both nothing 12, ties 12 (FACTS 7): right. "both pick
    a wrong thing for some others": true ("1 silver" and "silver" -> silverleaf, "sealed letter" -> sealed codex, "dead wolf"
    and "wolf contract" -> wolf meat, "leather jerkin" -> leather armor; probe d4).
C24. CLOSE. See summary 7. `simlib.campaign(...)` gives a scene and store as acting_character_630_test uses it
    (`g = simlib.campaign("acting_character_630", cls="warrior", seed=3, location="trading_square")`, then `g.scene`, `g.store`):
    RIGHT. `digest(store)` is in storage/statehash.py:73: RIGHT.
C25. RIGHT. Row 2 of the tests table with "by quests.plural": with the script's plural_name (pluralises the head before " of ")
    173 of 173; with quests.plural on the whole name also 173 typed, 173 right, 17 unchanged (probe d5). Either reading passes.
C26. CLOSE. See summary 10. Row by row: 1 (190 own names) passes; 2 passes; 3 passes with the 3 exceptions; 4 passes
    (`words("leave")` empty, `words("leaves")` = {"leaf"}); 5 passes (hand ladder + pack rope: ladder wins by rank step 2);
    6 passes; 7 passes; 8 passes; 9 passes (needs a pair the builder must choose; "obsidian steel" over raw steel works);
    10 passes; 11 passes (a two-letter row needs a built name); 12 passes; 13 passes; 14 passes; 15 passes only when
    the stack is the best itself; 16 passes; 17 to 21 pass by reading (reach is not in the script, so not run). A builder can
    write every row from this text; row 9 and row 11 leave the data to the builder.
C27. RIGHT. Section 7 numbers: 57, 13 files, 38 in scenes/inventory_actions.py (FACTS 2). "What a store module calls inside
    itself (`take` calls `find`) is not counted": engine/inventory.py:270 `take` calls bare `find`, :428 `pick_up` too; the
    script counts only attribute calls.
C28. RIGHT. Section 8: `unambiguous=True` "used at five places": compound_turn.py:118, custody_give.py:123,
    custody_return.py:294, inventory_actions.py:991 and :1052. "None of the 190 is" a name of small words only: FACTS 4
    "Names the rule reduces to no word at all: 0". "A loose thing named 'the pick' would be, and objects.find has the same
    limit": objects._STOP holds "pick" (objects.py:25) and `find` returns None on no words (objects.py:228). The description
    bullet: objects.find scores 3 per name word and 1 per description word and needs 3 (objects.py:226-236): right. "It moves
    no handler" and the equipment.find / ware_asked bullet: right.
C29. (merged into C18.)
C30. CLOSE. Section 9 item 3 "as eight functions do today": same fault as C1.
C31. RIGHT. Sections 4 and 9 agree: thirteen differ, eleven plain fixes, one ruled either way ("the leaves"), one loss ("I drop
    the axe"); 11 + 1 + 1 = 13. Eleven are: rope, torches, iron longsword, Dawnbreaker "the longsword", torc, raw iron,
    reliquaries, staves, quarterstaves, I look around, I leave the rest here.
C32. RIGHT. "changed the design six times": the ies rule, the ff rule, whole_words, the one-letter word, the title kept out of
    the name, stacks kept out of `also` = six. (The earlier text said twice; the diff replaced the "fe" rule with the "ff" rule
    and added four.) The "axe rule shown wrong" is C17.
C33. WRONG. See summary 2. The other half of the bullet is right: the first check's output was the same as the script's, line
    for line (FC_B1 A1: 225 lines each, 0 differences), and the first text got 40 numbered findings.
    FC_B1.md is in the folder 72a_b1_one_resolver/ beside the doc, so the pointer resolves.

## D. Trying to break the rule

Run with: `cd` to the worktree root, `PYTHONUTF8=1 python -I <recheck2>\d1.py` etc. Each file prints old (today's
inventory.find) and new (resolve) for each input; "w=1" is whole_words true.

D1. RIGHT. Axe names (handaxe, battleaxe, greataxe) and staff names (quarterstaff, arcane staff, runestaff), whole_words false
    (d1.out): each name and its plural pick that item, and "axe", "axes", "staff", "staffs", "staves" pick the first listed
    with the others in `also`. "staves" and "the staves": today None, rule quarterstaff (tie also arcane staff, runestaff).
    "quarterstaves", "runestaves": today None, rule right. Better than today throughout.
D2. CLOSE. Same, whole_words true (d1.out): "axe" over the 3-axe pack -> None (today handaxe); "handaxes", "battleaxes",
    "greataxes", "axes" -> None (today found); "staff" over quarterstaff alone -> None (today found), over the 3-staff pack ->
    arcane staff with `also` empty, because it is the only whole-word match: quarterstaff and runestaff are passed over
    silently, a tie that is not reported. "staves" over quarterstaff alone or runestaff alone -> None (today None). Worse than
    today. Doc: summary 4.
D3. CLOSE. Lines naming a part of a compound (d4.out): "I drop the sword" (longsword), "I drop the bow" (crossbow), "I drop
    the leaves" and "I drop the leaf" (silverleaf) -> nothing with whole_words true; today finds each. Names that hold a
    shorter word as part of one word: sword 3, bow 4, axe 3, helm 1, hide 6, wood 7 of the 190. Worse than today.
D4. WRONG. `also` duplicates (d3.out): pack [raw iron (a1), raw bog iron (b1), raw bog iron (b2)], phrase "iron": ref raw iron,
    also = [b1, b2]; same_lot(b1, b2) is True, same_lot(a1, b1) False. Today's `inventory.find(unambiguous=True)` would report
    one ambiguity here, not a tie of three. Two identical non-stackable pieces (two longswords, uids q1 q2): also [q2]
    (consistent with today: find(unambiguous) answers None). Same torch in pack and box: also [box] (different store, by
    design).
D5. RIGHT. Titles: a longsword named "Stormbringer" with title "Torch of the Dawn" and a torch in the pack: "the torch" ->
    the torch (full name beats title word). Titled sword alone: "the torch" and "the dawn" -> the sword (same as today).
    "Stormbringer" -> the sword. "Dawnbreaker longsword" and "the longsword" as in FACTS 8.
D6. RIGHT. Material: iron longsword and steel longsword: "my steel sword" -> steel, "the iron one" -> iron (with raw bone in
    the pack "the iron one" also lists raw bone, because "one" is inside "bone"; today the same word does the same).
    Items both named "longsword", material iron and steel, in either order: "the iron longsword" -> the iron one, "my steel
    sword" -> the steel one, whole "I drop the iron longsword" -> the iron one, `also` empty; today the same (d8.py). The
    material in `extra` does the telling apart.
D7. RIGHT. Counts: "3 candles", "candles x3", "3x candles", "ten candles", "torch x2" -> right. "two torches", "five torches",
    "both torches", "a few torches" -> the torch (today None). "I drop two torches" with whole -> torch (today None).
    Number words that are substrings of names: "one" in 4 names (bone ...), "two" in 2 (ghostwood, heartwood), "six" in
    "tome of the sixth circle", "pair" in "paired stilettos", "her" in 7 (leather...), "old" in cold, gold, "all" in alloy:
    these match only with whole_words false and match today too.
D8. RIGHT. Hyphen and underscore: "wolf-hide" -> raw wolf hide (today also); "raw_wolf_hide" -> raw wolf hide (today None);
    whole "I drop wolf_hide" -> raw wolf hide.
D9. CLOSE. A modifier that is itself a name wins as "said in full" over the head word: "the cloth armor" with cloth and leather
    armor held -> cloth in either order; today it gives leather armor when that is listed first. "the rope ladder" with only a
    rope -> rope (as today). A line naming a thing the player does not hold picks its modifier; the doc has no case for it.
D10. CLOSE. Short fragments, not named in the doc, as today: "the iron helmet" with raw bog iron and iron helm -> raw bog iron
    (helmet is not inside helm; `also` = iron helm); "my old longsword" with an iron longsword and raw barrowgold -> the
    sword, but with raw barrowgold in `also` ("old" is inside "gold"). With a raw cold iron first, "my old iron helm": today
    raw cold iron, rule iron helm (better). "raw iron" with only raw ironwood held -> raw ironwood (as today).

## Notes

- `reach` is not in the script, so its rows (17 to 21) are judged by reading only, as the doc itself says.
- The "same" cases are the project's own: nothing I ran changed a case the doc reports.
