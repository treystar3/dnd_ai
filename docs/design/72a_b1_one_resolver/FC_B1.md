# Fact check of docs/design/72a_b1_one_resolver.md (tree codex/trial-62, de525bd)

Marks: RIGHT, CLOSE, WRONG, NOT CHECKABLE. Each finding starts with its mark. Files are in the worktree unless a full path is
given.
My probes are in the scratchpad b1\recheck\ folder: b1_facts.py (copy of the script), out.md (its output), trials.py, t2.py
to t5.py,
grep.txt. All read-only. Python used: 3.14.6.

## SUMMARY

Counts over the 40 numbered findings A1 to D9: RIGHT 20, CLOSE 15, WRONG 4, NOT CHECKABLE 1. Claims dropped for lack of a
source: 0 (what I could not attribute is marked NOT CHECKABLE, A2). The numbered list below (1 to 13) is the worst-first list.

Faults that would stop a builder or mislead the owner, worst first:

1. WRONG, section 8 last bullet: "A possessive leaves a stray 's' ... It did no harm in any case run." It does harm. The
   stray
   "s" is a shared word, so every possessive-named item matches every possessive phrase, even with whole_words true. With
   archmage's raiment and traveler's clothes in the pack, "the seer's cowl", "the miller's boy" and "my brother's sword" all
   pick
   the raiment (clothes in `also`). Today's inventory.find returns nothing for all three. This is a regression the cases did
   not
   happen to hit (D8). Fix: words() drops one-letter stems (keep only len > 1 or split "'s" off), and a test pins it.
2. WRONG, section 3.1 last paragraph: wares are not listed by targets.targets_for (engine/targets.py:66-120 lists people,
   companions, parts, lying and carried objects, roads, situations). Only wares are listed by `ware_asked` / `wares_of`.
3. CLOSE, section 2 "all of them reads" and section 6 row "reach writes nothing": ws.can_store() calls box_open()
   (scenes/inventory_actions.py:97-99 -> scenes/field_actions.py:923-928), which POPS player.field["box"] when it has
   expired.
   That is an in-memory write to the player record. A test that compares the save's digest (storage/statehash.py:73) before
   and
   after cannot see it. Also can_store() reads the scene's own player (self.place -> self.player.location, world.py:262), not
   `actor`, so "reads through the actor" is true only for the other stores.
4. CLOSE, section 3 reach "lying": objects.here (engine/objects.py:208) is not what the reader's list uses. targets_for uses
   objects.within_reach (objects.py:214-218), which also filters by physical placement (physical_placement.item_here). reach
   would list things the reader's list hides. The two lists disagree on the first thing they are meant to share.
5. CLOSE, section 7: the census test as specified ("every .py file outside tools/", "under whatever name the file imports the
   module") is weaker in the script: glob depth <= 3 (12 tracked .py files at depth 4 or 5 missed, none game code), and only
   `from engine import X [as Y]` / `import engine.X as Y` forms are seen. Today's number is unaffected (grep agrees, B3). The
   test
   should read files through tools/sim/game_files.py (f788; game_files_788_test forbids a test keeping its own folder list).
   Also uncounted routes to the same matcher: `inv.pick_up` (scenes/inventory_actions.py:480 -> engine/inventory.py:428) and
   bare
   `find(` calls inside engine/inventory.py (270, 428).
6. CLOSE, section 4 "reader named it" column: not measured. It is a prefix convention in the script (b1_facts.py `WHOLE = ("I
   ",
   "she ", "pick up ")`, FACTS script line 627). Every "I ..." row is called "no, the whole line" by that rule. A real reader
   given "I drop the axe" would probably return item "axe", and then today and the rule both find the battleaxe: "a loss"
   would
   vanish. The doc presents the column as fact.
7. CLOSE, section 4 / 6 plural figure "173 of 173": the plural is quests.plural (engine/quests.py:134), which gives non-
   English
   forms for -f words: "quarterstafves", "stafves", "runestafves". A player's "quarterstaves" reduces to "quarterstaf", not
   "quarterstaff"; it is found only as a part of a word, and with whole_words true not at all (t5.py). Section 8 says this
   for
   "staves" only.
8. CLOSE, section 4 "72 things typed ... the same answer every time": true (72 same, 0 differ) but the 72 steps are 35
   distinct
   phrases; 12 steps find nothing both ways, 12 steps are ties (`also` non-empty), and several picks are wrong both ways
   ("1 silver" picks silverleaf; "sealed letter" picks sealed codex; "wolf contract" picks wolf meat; "leather jerkin" picks
   leather
   armor). "Same" there means "equally wrong", which the doc's own hedge does not say.
9. CLOSE, section 3 rank: a titled item can lose to a plain one that the phrase names less well. Pack: Dawnbreaker, Bane of
   Wyrms (a longsword) and a plain longsword. "Dawnbreaker longsword" picks the PLAIN longsword (t2.py). Cause: `own`
   includes the
   title words, so a titled item is never "said in full" unless the whole title is typed; the plain item is.
10. CLOSE, `also` on identical stacks: two lots of the same good rank equal, so `also` is non-empty (D3). Today's
    inventory.find(unambiguous=True) treats such lots as no ambiguity (engine/inventory.py:239-243, 256-258; 5 call sites use
    unambiguous=True: compound_turn.py:118, custody_give.py:123, custody_return.py:294, inventory_actions.py:991, 1052). The
    doc
    never mentions `unambiguous`, so the tool's "how many times also was not empty" count would be noise, and a later "which
    did you mean" would ask about identical stacks.
11. WRONG, section 10 last bullet: "The checks. See the note below, added after them." Nothing follows; the file ends at line
   340.
12. CLOSE, sections 0.1 and 1: "five functions each match a name" but the table has four rows and one of them (`_stem`) is
   not a
    matcher; the table omits `equipment.find` (engine/equipment.py:83-91: substring of the name, or a 1-based number) and
    `ware_asked` (scenes/shop_actions.py:75-90: id, then word-boundary, then head word). The five matchers are
    inventory.find,
    equipment.find, objects.find, find_key, ware_asked. B1's resolver has no number form ("drop 2") and no head-word rule.
13. CLOSE, section 2 tests: the three named are right in what they say but actor_632_test counts `self.player` only under
   scenes/
    and services/ (tools/sim/actor_632_test.py:213-217), so it cannot see engine/holding.py. The fence that does look at
    engine
    code is acting_character_630_test.py:130-166 (engine_reads of ws.player; any function with a parameter named actor_id,
    char_id or character_id that reads the scene's player, place or acting). The doc's `actor` parameter name avoids the
    second
    rule; `actor_id` plus a read of ws.place would trip it. Name this test.

## A. The facts made again

A1. RIGHT. Copied the script out of FACTS.md (everything between the python fence), ran it from the worktree root with
    PYTHONUTF8=1 into recheck\out.md. Sections 1 to 9 compared line by line with FACTS.md before "## The script": 225 lines
    each, 0 differences (difflib). Nothing in the tree was read except the files the script names; it prints to stdout only.

A2. NOT CHECKABLE (attribution). `git status --short` BEFORE my run: only the two untracked items
    (docs/design/72a_b1_one_resolver.md, docs/design/72a_b1_one_resolver/). AFTER my probes: the same two plus
    ` M docs/design/00_start_here.md` and ` M docs/design/72_engine_plan.md` (mtimes 09:33:31 and 09:33:35, 1 and 15 lines
    changed).
    My commands only read (python scripts that import modules and open files for reading; stdout redirected to the
    scratchpad), so
    I believe another process edited those two docs; I cannot prove it from here. Nothing else changed (python bytecode
    folders
    are ignored).

## B. Is the script an honest test of the document?

B1. RIGHT. SMALL, stem, words, Ref, item_ref, resolve against section 3, line by line. SMALL: same 18 words. stem: same three
    steps and guards (> 4 for ies; >= 4 for ve and fe). words: same (lower, "_" and "-" to space, runs of a-z, not in SMALL,
    stem).
    Ref: same six fields in the same order. item_ref: same four texts. resolve: same shared, full, rank, tie rule.
    Differences,
    all cosmetic: words() guards `text or ""` (doc does not; None would raise); resolve returns a tuple, not Found; item_ref
    builds the extra with an f-string (a None good or material would print "None"; both default to "" in Item,
    core/models.py:202
    and 193); the doc's Ref.n/thing are carried but never read by resolve.

B2. CLOSE. `today_drop` against on_drop (scenes/inventory_actions.py:451-473). Same order for the three finds: carried_named
    (457; function 431-435 is copied exactly), inv.take = find + take_item (460), drop_object's `carried_named or
    objects.find`
    (441-442; the script's third step is equivalent because carried_named already failed). Left out: (a) refuse_key (452,
    143-151),
    which refuses first when the pack has no match and a key item does (doc says "less key items": stated); (b) the
    `_material_object` bound-ref branch (454-456), not stated in the doc; (c) the count passed to take (max(1,
    intent.count)),
    which does not change which item is picked; (d) take_item's stack bookkeeping (can return None only when nothing moves).
    No row of FACTS 8 involves a key item or a bound object, so none would change if it were exact. Smallest correction: in
    section 4's lead sentence add "less key items and a reader-bound object".

B3. RIGHT for the number, CLOSE for the rule.
    Number: ran `grep -rnE "..." --include=*.py .` minus tools/: 52 lines (recheck\grep.txt). The census lists 52 distinct
    (file, line) pairs. The two line sets are IDENTICAL (checked by set difference). The census is 4 higher because four
    lines hold
    two counted calls each: scenes/inventory_actions.py 242 (inv.find + carried_named), 244 (same), 442 (carried_named +
    objects.find), 937 (inv.find + find_key). 52 + 4 = 56. Per file: grep 33 for inventory_actions vs census 37 (the 4);
    every
    other file equal. Grep false positives: none (the definitions are `def x(` and do not match `.x(`; comments do not
    match).
    Per function: 4+5+3+4+27+9+4 = 56. 13 files, sum 56 again.
    Rule (section 7 vs the script): section 7 says "every .py file outside tools/ ... under whatever name the file imports
    the
    module". The script (a) globs only `*.py`, `*/*.py`, `*/*/*.py`: 12 tracked non-tools .py files at depth 4-5 are missed
    (data/replay/scripts/stub_*.py, docs/measure/62_trial/...), none game code, none holds a finder call; (b) also reads
    docs/ and
    data/ scripts, which game_files() would not; (c) resolves aliases only for `from engine import X [as Y]` and
    `import engine.X as Y`. `import engine.inventory` plain, or `from engine.inventory import find`, would be missed. Grep
    finds
    none today. (d) a file with a SyntaxError is skipped silently. And the fence misses two routes to the same matcher (see
    summary 5). Smallest correction in section 7: "count = ... over the files tools/sim/game_files.py game_files() lists,
    with the
    imports it resolves named in the test; engine/inventory.py's own calls of find, and inv.pick_up, are counted as one
    each".

B4. RIGHT for the 48, CLOSE for the other two lines of FACTS 9. All 48 files contain a call `game_files(` (checked file by
   file);
    each reads the list through the shared function, which includes every .py under engine/ that git lists (tracked or
    untracked
    and not ignored; the new file counts even before it is added). Two exclude a folder (channel_580 leaves out ui/,
    worldstate_589 leaves out storage/); game_files_788 uses scratch repos. Engine is read by all. The 12 "purity." users do
    not read every file: they run named lists (PURE, DICE) or scan WRITE_SCAN_DIRS for one pattern (spatial writes, health
    writes, damage calls, leave writes, side compares, effect writes). Heading of FACTS 9 ("read every game file") overstates
    for
    those 12. line_patterns_648_test uses line_census, which reaches only code reachable from the line's doors; it does not
    read
    every file either. The doc itself says only "48", which is right.

## C. Every claim in the document

C1. CLOSE (0.1 item 4 and section 1). "Today five functions each match a name ... at 56 places" against a table of four rows.
   See
    summary 12. The five are the matchers named there; `_stem` is a helper of is_good/_plain_words/_head, not a matcher.

C2. RIGHT (section 1 table, rows).
    - inventory.find (engine/inventory.py:246-259): `w.rstrip("s")` for every word not in the six small words; score counts
       typed
      words found by `in` anywhere in "display_name good material base name"; strict `>` so the first best wins.
    - inventory._stem (76-82): "ves" to "f" (len > 4), "ches/shes/sses/xes" drop two letters (len > 4), else drop one "s"
       unless
      "ss" (len > 3). Doc compresses the length guards; used by is_good via _plain_words (85-87, 119-126), not by find:
      right.
    - objects.find (objects.py:226-237, _words 28-29): trailing s stripped for len > 3; 3 per name word, 1 per description
       word not
      in the name; needs >= 3. "description" is `e.data["what"]`.
    - find_key (inventory_actions.py:134-141): rstrip("s"), only five small words (the, my, a, an, of), substring of k.name.

C3. RIGHT. 188/190, 165/173, 190/190, 173/173 are FACTS 5 (and my rerun). "torc picks the torch", "raw iron picks raw bog
   iron",
    "torches finds nothing", "raw ashes picks raw copper": all four rows are in FACTS 5 and I reproduced the first two by
    hand
    (inventory.find("torc") finds the earlier "torch"; the ties go to the first because of strict >). But see summary 7.

C4. RIGHT (section 2, "Existing files changed: none"). Section 3 to 7 need no edit of an existing file. tools/run_suite.py
    picks tests by glob "*_test.py" (run_suite.py:491). tools/sim/.ran.json is git-ignored (.gitignore:33). engine/owned.py:
    a
    module-level constant SMALL needs no row (owned_state_633 flags only written names). No data_check entry is needed.
    Caveats:
    run_suite's `--changed` picks tests by whether their text mentions the module name; "holding" is a common word, 59 tests
    in
    tools/sim mention it, so `--changed` after this build picks many unrelated tests (not a fault, a note for the builder).

C5. CLOSE (section 2, "all of them reads"). Every function exists (FACTS 1, lines verified by me: inventory.py 76/413,
    items.py 178/182, objects.py 208/221, world.py 230/266, inventory_actions.py 97, campaign.py 1125). Not all are pure
    reads:
    inventory.ground_items assigns `state.ground` (inventory.py:416) on the loaded copy (doc says so in 3.1), and can_store
    may
    pop player.field["box"] (summary 3).

C6. RIGHT (section 2, owned_state_633_test). Header: fails on a module-level name written after import; SMALL as a constant
   set
    that nothing mutates passes; a module-level compiled regular expression passes (not a write); a cache would fail. A new
    engine/holding.py with a set, a regex and no `self.player` passes it. (The test also needs engine/owned.py STATE to have
    no
    dead row: unaffected.)

C7. CLOSE (section 2, actor_632_test). Right that it counts `self.player` (regex `\bself\.player\b`), but only under scenes/
   and
    services/ (LEFT = {"scenes": 792, "services": 61}, actor_632_test.py:213-217). A file under engine/ is outside it, so it
    "passes" trivially, and the doc's reason ("so the new code reads a character only through ws.player_of") is not enforced
    by
    this test. Summary 13.

C8. RIGHT (section 2, line_patterns_648_test). Header says every search of a pattern or word over the typed line is counted
   from
    the doors a line comes in by, file by file, and a count only falls. Exception the doc leaves out: a RAISE is allowed
    beside a
    line in RAISED naming a feature (header, third bullet). holding.py is unreachable from any door in B1, so no count moves:
    the
    doc's expectation is right. A module-level regex over text passes.

C9. CLOSE (section 2, "other tests"). Tests a new uncalled engine module, or tools/resolve_compare.py, could fail that the
   doc
    does not name: acting_character_630_test (summary 13); determinism_439_test (source: no unseeded random, uuid or
    entropy);
    imports_514_test (no tracked file imports ollama or httpx); built_check_775_test (a game module other than data_check
    that
    reads game source by name); kept_lines_dash_620_test (scans game files for `.story` writers and hire-memory writers, and
    keeps
    dashes out of kept lines; a dash in an engine string would matter only if it reached those lines); channel_580 (no game
    code
    prints); stand_in_518 / model_fence.py (every .py outside llm/ for model-client state); the purity fences that scan whole
    directories (spatial writes: names zone_id, row, engaged_with, position_tags, band, elevated; health writes; damage
    calls;
    leave writes; side compares; effect writes), so holding.py must not use those names as written attributes; data_check's
    modules("engine") reader (a syntax error in the new file breaks startup). For tools/resolve_compare.py: audit_log_test,
    updates_test, turn_context_631_test and built_check_775 read game_files(with_tools=True). I found no fence on "files
    without a
    test" or on docstrings that applies to engine/ (docstring checks I saw are slots_836 and speech_stiff_714, unrelated).

C10. CLOSE (section 3, reach). Checked every call: objects.carried(store, cid) (objects.py:221) ok; objects.here(store,
   place,
     now) (208) ok; inventory.ground_items(state, now) (413) ok, and ws.store.load_place (campaign.py:1125) returns a fresh
     PlaceState each call (a new object from the database row), so the mutation is private; ws.player_of(actor)
     (world.py:230)
     returns the scene's player, raises ValueError for another id (233-234); player.stash (campaign.py:95), player.location
     (89),
     player.character (88) exist; c.inventory (300), c.equipment dict of Item (299), c.key_items (301); items.display_name
     (items.py:178) returns "name, title" when title is set; items.base_of(it).name is CATALOG[it.base].name (KeyError for an
     unknown base, as inventory.find has today); Item has uid, good, material, quantity (core/models.py:187-204); KeyItem has
     id,
     name (216-218); Entity has ref, name (326-329). What is off: ws.can_store() has no actor argument and reads the scene's
     own
     player (summary 3), and `lying` differs from targets_for (summary 4). A store name outside the seven is silently ignored
     (returns nothing, no error); no test pins that.

C11. WRONG (section 3.1 "What reach does not list"). "People, parts of a place, a shop's wares, roads. Those are listed for
   the
     reader by targets.targets_for": targets_for (engine/targets.py:66) does exist and does list people (76-80), companions
     (81-85), parts of the place (86-91), things lying here and carried (92-99), roads (100-109) and live situations; it does
     not
     list a shop's wares. Smallest correction: delete "a shop's wares" from the list, or write "(a shop's wares are listed by
     ware_asked's callers, not by targets_for)".

C12. RIGHT (section 3.1 "reach reads only ... drops what has lain too long from that loaded copy only; nothing is saved").
     inventory.py:415-417 assigns to the loaded state only; load_place returns a new model each call (campaign.py:1125-1128).
     ws.ground_here (inventory_actions.py:88-92) does the same and its docstring says "read and never written". The "reads
     only"
     word in the section heading is the part that is off (C5).

C13. CLOSE (section 3.1 "Of the 230 different words"). The 230 is FACTS 4: words of three letters or more, not in SMALL
     (b1_facts.py line 421), taken from the 190 names. Say "230 different words of three letters or more".

C14. RIGHT (section 3.1 counts). 11 differ under inventory._stem alone (FACTS 4 lists them); the -ve rule mends glaive,
   leafweave,
     shadowweave, stormweave, weave = 5; the -ies rule mends hearty, ivory, reliquary = 3; 11 - 8 = 3 left (battleaxe,
     greataxe,
     handaxe, each one letter longer than its plural's key); no name word ends in "ie" (FACTS 4: 0). "They are still found
     because
     the shorter key sits inside the longer" is right for whole_words false (checked, t5.py "the axe" vs battleaxe: found;
     with
     whole_words true: nothing, as the doc says in the next paragraph).

C15. RIGHT (section 3.1 "SMALL"). 17 words from objects._STOP (objects.py:25) plus "leave"; "leave" -> "leaf" under the rule
     (stem("leave") = inv._stem("leave") "leave" -> "ve" rule -> "leaf"). Note SMALL is tested on the raw word before
     stemming,
     so "leaves" is not dropped; it becomes "leaf" (the doc's "she leaves it" and "the leaves" rows depend on that, and are
     right).

C16. RIGHT (section 3.1 word inside a word and whole_words). "I look around" finds raw iron today (FACTS 8: today "pack: raw
   iron";
     inventory.find has no floor, so "i" is inside "iron"). Under the rule it finds nothing even without whole_words, because
     "i"
     has length 1 (floor of three); so the "differs" for that row comes from the floor, not from whole_words. "she leaves it"
     with whole_words false picks silverleaf (confirmed by t5.py; the doc's counterfactual is right, though FACTS 8 shows
     only the
     whole_words true result "nothing"). "I drop the axe": nothing under the rule (confirmed).

C17. RIGHT (section 4 table). All 14 rows agree with FACTS 8 (held, typed, today, rule, same/differs). 11 differ (rope,
   torches,
     longsword, torc, raw iron, reliquaries, staves, leaves, look around, leave the rest, drop the axe); 3 are the limit rows
     (griffon down, handaxe/battleaxe, studded leather). Count "eleven" and "three" right.

C18. CLOSE (section 4 "The reader named it"). Summary 6.

C19. CLOSE (section 4 "72 things"). Summary 8. FACTS 7 asked: for each plan step with a non-empty `item` in the 307 cases,
   old_find
     (inventory.find on the 190-item pack, shown by display name) against new_find; equal names counted as same. Distinct
     phrases:
     35. Both none: 12. Ties: 12.

C20. CLOSE (section 6, could a builder write each test and would the pseudocode pass).
     - Rows 1-3 (every name as itself, as plural, word and plural same key): writable and the pseudocode passes (FACTS 5, 6;
        the
       three-exception list is the three axe words). Row 2's plural is the game's pluraliser (summary 7).
     - Row 4 ("the rope ladder", a rope ladder and a rope): passes (FACTS 8 row 1). Row 5 passes (FACTS 8 rows 2, 12).
     - Row 6 ("pick up the stone" does not match a pickaxe): passes (FACTS 8 rows 13-14, whole_words true there; with
        whole_words
       false "stone" vs "pickaxe" also nothing).
     - Row 7: "I look around" finds nothing passes through the floor; "axe"/"bow" pass (rows 6-7 of FACTS 8, as typed alone).
     - Row 8: passes (FACTS 8). Row 9 (tie, first listed, other in also): passes (t1: duplicate torch). Row 10 (no shared
        word:
       ref none and also empty): passes (D1).
     - Rows 11-14 (reach): a builder cannot write them from the document alone. It never says how to build a scene with a
        second
       character, what "the save's digest" is (storage/statehash.py:73 digest(store) exists), how to make a box open or
       closed
       (field_actions.py:923, `player.field["box"]` with an "until" minute, or place.storage), or what store names `among`
       takes
       beyond the seven. Row 12 is the only one that tests the box gate. Row 13 (digest equal) cannot see the in-memory pop
       in
       box_open (summary 3). Row 14 ("a second character from their own things") conflicts with the doc's own sentence that
       ws.player_of answers only for the scene's own character: it must be a second scene, and can_store/ws.minutes would
       then
       speak for that scene's player, which is the thing under test.
     Faults the tables name that no test catches: the possessive "s" (it is a fault and not in section 6); a titled item
     losing to a
     plain item (summary 9); identical lots reported in `also` (summary 10).
     Behaviour of resolve or reach that no row pins: the rank's third tier (more words shared, when neither name is said in
     full); the use of `extra` (a name found only through good, material or base name, e.g. "my old longsword" picking the
     iron
     longsword by base); the title comma case; the exact floor (a two-letter word never counts as a part of a word; three
     does);
     `stem` rules "ies" guard (len > 4) and "fe"; that SMALL is checked before stemming; unknown store names in `among`;
     `reach`
     fields id, n, thing; the `lying` visibility filter.

C21. RIGHT (section 7 numbers). 56 calls, 13 files, 37 in scenes/inventory_actions.py: B3.

C22. RIGHT (section 8 bullets 1 to 3). "It moves no handler": nothing in the tree calls holding (grep, none). "I set down the
   lamp"
     picks raw griffon down today and under the rule (FACTS 8; reproduced: "down" is a shared word with whole_words true).
     Loose
     thing's description: objects.find reads `data["what"]` at 1 point against 3 per name word (objects.py:234); the rule
     reads
     names only: right.

C23. CLOSE (section 8 bullet 4). "Three plurals are found only as a part of a word (handaxes, battleaxes, greataxes)": right
   for the
     game's pluraliser (FACTS 4). "staves finds a staff the same way": "staves" reduces to "staf", found inside
     "quarterstaff",
     "runestaff" and "arcane staff" (not as a whole word); with whole_words true "staves" and "staff" find a quarterstaff in
     no
     case. Also "quarterstaves" (the English plural) is found only as a part of a word. See summary 7.

C24. WRONG (section 8 bullet 5). See summary 1.

C25. WRONG (section 10 last bullet). See summary 11. The other bullets of section 10 are statements about method; not
   checkable
     here except "reach has been read against the code and not run": consistent with summary 3 and 4 (read, but not closely).

C26. CLOSE (section 0.1 item 1 and section 2 table). "four functions and two records": the pseudocode defines stem, words,
   reach,
     resolve and item_ref (five functions). The section 2 table lists `SMALL, stem, words, Ref, Found, reach, resolve` and
     omits
     item_ref. Add `item_ref` to the table and say "five functions".

## D. The pseudocode read as code (run with the copied functions)

D1. RIGHT. Empty phrase: resolve(refs, "") returns ref none, also empty, for both whole_words values (words("") is the empty
   set,
    so nothing is shared). words(None) raises in the doc's text (the script guards it); callers pass strings.
D2. RIGHT. Phrase of only SMALL words ("take it"): words() is empty; ref none, also empty. With whole_words true also none.
D3. CLOSE. Two items with the same name in the pack (two lots of torch, uids a and b): ref a, also [b]. Identical lots count
   as a
    tie (summary 10); inventory.interchangeable_lots(a, b) is True for them (engine/inventory.py:239-243).
D4. CLOSE. A thing whose whole name is SMALL words ("it", "up", "of"): words(name) is empty, so shared is empty for every
   phrase
    and it can never be found, even when typed exactly ("it" -> none). No name in the 190 is only SMALL words ("tome of the
    second circle" keeps three words), so the measured cases do not show it. A loose object is named by the model or the
    world and could be called "pick" or "lift" in principle; the rule would then never find it. No test pins this.
D5. RIGHT. whole_words true with a hyphenated phrase and an underscore material: words() splits "-" and "_" on both sides, so
    "wolf-hide", "wolf_hide" and "wolf hide" all find raw wolf hide (name "raw wolf hide", extra " wolf_hide raw material"),
    and
    "wolf hide" finds "wolf-hide cloak". "hides" also (stem "hide"). No surprise.
D6. RIGHT. Key item "old iron key" against "the key": found with whole_words false and true (key is a whole word); "the keys"
    too. Next to raw iron: "the key" picks the key, "iron key" picks the key, bare "iron" picks the first listed (raw iron)
    with
    the key in `also`. Same as find_key's results for these words.
D7. CLOSE. Item whose title makes display_name return "name, title" (Dawnbreaker, Bane of Wyrms; a longsword; iron): Ref.name
   is
    "Dawnbreaker, Bane of Wyrms"; words(name) = bane, dawnbreaker, wyrm (the comma is not a letter, so it splits); extra
    "iron
    longsword". "the longsword" picks it when alone. With a plain longsword also held, "the longsword" picks the plain one,
    and
    so does "Dawnbreaker longsword" (summary 9). "Dawnbreaker" alone, "the bane", "wyrms" and the whole title all pick the
    titled
    item.
D8. WRONG (behaviour against the doc's claim). Possessive: archmage's raiment and traveler's clothes held; phrase "the seer's
   cowl"
    gives the raiment, with clothes in `also` (whole_words false and true); "the miller's boy" and "my brother's sword" the
    same.
    Cause: "s" (one letter) is in words() of both, and the exact-word test `w in more` has no length floor. Today's
    inventory.find returns None for all three. Section 8's "did no harm in any case run" is true only of the cases run.
D9. Other probes, all RIGHT as the doc describes: digits are dropped ("2 torches" -> torch); non-ASCII letters split a word
    ("cafe" with an accent -> caf); two same-named things in different stores tie, hand first ("the wolf hide": wolf hide
    cloak,
    also raw wolf hide); a thing with an empty name is skipped; a name of digits only can never be found; no path of resolve
    returns nothing (always a Found); no variable is used before it is set in reach or resolve.

## Tally
RIGHT 20, CLOSE 15, WRONG 4 (C11, C24, C25, D8), NOT CHECKABLE 1 (A2); dropped 0.
