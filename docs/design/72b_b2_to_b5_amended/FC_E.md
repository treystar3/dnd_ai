# FC_E: fact check of the changed lines of section 4 (doc 72b, B3)

Tree read: C:/Users/tstil/.codex/worktrees/meravia-trial-62/dnd_ai (codex/trial-62). Nothing dropped for want of a source.

Counts: RIGHT 23, CLOSE 4, WRONG 2, NOT CHECKABLE 0. (29 findings.)

Answer: one statement in the changed lines is false (4.3 and section 10 item 8: "today's default path drops" a lot whose good
is gone; it raises KeyError), one sentence lost a word (4.1 "fewer than three" has no noun), and section 4 holds together as code
except that the startup check as worded would let a {days} line sit on a row whose branch does not pass days, and holding.problems()
has no named table of branches or argument to plant faults with. The must-fix of the reader is answered soundly.

## A. The facts again

A1 RIGHT. Script copied from FACTS.md lines 122-631 into recheck_e/b25_facts.py, run from the worktree root with PYTHONUTF8=1.
   Its output is 632 lines; the first 118 (sections 1 to 4) are identical to FACTS.md 1-118 after stripping CR. The rest is the
   script text printed back, also the same.
A2 RIGHT. git status --short before and after: identical (the document, CHECKS.md, FACTS.md and R_B2B3.md were already changed or
   untracked before; nothing else). The script wrote only to stdout.

## B. The added lines

B1 RIGHT. Section 4 header: engine/data_check.py is where rule-file checks are called (many `bad += x.problems()` lines, e.g. 1202,
   1220-1229).
B2 RIGHT. `told.problems()` is called at engine/data_check.py:1223-1224 (`from engine import told` / `bad += told.problems()`).
B3 RIGHT. scenes/inventory_actions.py:472: `console.ledger(f"Left here: {inv.label(item)}. Items left behind vanish after
   {R['ground_days']} days.")`, R = inv.RULES (line 18), ground_days in data/rules/inventory.yaml:5. The block's line is word for
   word, {what} = inventory.label, {days} = inventory.RULES["ground_days"] as 4.2 passes them.
B4 RIGHT, with a limit on my search. What touches a new file under data/rules/ and would see moves.yaml:
   - data_check.check() (549-556): every data/**/*.yaml must parse; no registration of rule files is required.
   - data_words_problems (data_check.py:1604-1631): every string in every data file must carry no dash (DASHED also catches "--" and
     " - "); a new file is held "without being added anywhere". The five lines have none.
   - storage/statehash: a new data file moves the "data" digest (so the re-stamp the document names is right). moves.yaml is not
     listed in data/rules/wording.yaml (told.yaml is, as ["**"], line 16), so a later rewording of a moves.yaml line would move
     the rules digest and re-stamp recordings; the document does not say which way it should be. Not false; an owner's choice.
   - tools/sim/game_files_788_test.py:61-72: untracked game data is included in the manifest; nothing to register.
   I found no test or check that globs data/rules or requires each rule file to be registered. I read the ones that name rules or
   glob data (about 58 files glob something); I did not read all of them line by line.
B5 RIGHT. tools/sim/told_661_test.py:41: `check("each kind has several lines", all(len(v) >= 3 for k, v in told.T.items() if k not in
   told.WORDS))`. One-line kinds in told.yaml fail it. told.T is loaded only from data/rules/told.yaml (engine/told.py:7), so lines
   kept in moves.yaml do not reach it. The same test (line 38) needs the text "told.problems()" in data_check.py; unchanged.
B6 RIGHT. data/rules/told.yaml:2: "Several lines a kind (pillar 3)"; line 1-4 header. "That file is for lines with several wordings"
   is a fair reading.
B7 RIGHT. docs/design/72_engine_plan.md:514-523 (section 11, "Appendix A. The three new lines"): result_left "Left lying here:
   {what}.", result_carried "Now in hand: {what}.", result_gained "Now in the pack: {what}.", and 525 keeps result_dropped word for word.
   Same words as the block. (Its table header still reads "Key in data/rules/told.yaml": see D3.)
B8 CLOSE. 4.1, 72b lines 306-307: "fails any kind there with fewer than three `[read: R_B2B3]`." The noun is missing.
   Smallest fix: "fewer than three lines `[read: R_B2B3]`."
B9 CLOSE. 4.1 "The file is checked at startup" and 4.5 row 1. It is possible, but as written a builder lacks two things: (a) the five
   branches in 4.2 are inline `if pair == ...` blocks, so "which pairs move has a branch for" needs one named constant (say PAIRS)
   that the runtime check in `move` and holding.problems() both read; (b) a test that plants a faulty row (no branch, other fact,
   dash) needs problems() to take the rows as an argument defaulting to the file's, as told.problems(t=None) does (engine/told.py:25).
   Smallest fix: "`holding.problems(rows=None)` (NEW), with `PAIRS` the five pairs `move` has branches for".
B10 CLOSE. 4.1: "a line that names anything but {what} and {days}". Calls in 4.2 pass days only on (pack, ground) (line 384); the other
   three lines are filled with what alone (403, 424, 434). A {days} in the hand->lying line would pass the startup check and raise
   KeyError in play. Smallest fix: "for a line that names a fact its pair's branch does not pass ({what} for all, {days} only for
   (pack, ground))".
B11 RIGHT. engine/told.py:33-34 checks chr(0x2014) and chr(0x2013) in each line; a dash check in holding.problems() is the same shape.
B12 RIGHT. 4.2 `line_of(rule, **facts) = rule.line.format(**facts) if rule.line else ""`. Calls: (pack,ground) what+days (line 384),
   (ground,pack) what (403), (lying,hand) what (424), (hand,lying) what (434); (lying,pack) makes no call and its row passes no
   `line=` (lines 441-446), as the "" row means. Every placeholder is filled; extra kwargs are ignored by str.format; no KeyError.
B13 RIGHT. told.say capitalises the first character (engine/told.py:19-20); all five lines already begin with a capital ("Left",
   "Now"), so the result is the same. It also draws line n % len, line 0 here; same.
B14 RIGHT. `move` read top to bottom: owner check, MOVES.get raise, the pair-not-coded raise (new line 363), room check, in_save,
   held ("gone"), then one of five blocks; each block ends with `t` set or a `return`; no path reaches `op = ...` without `t`. The
   removed last check cannot be reached once the early one is there, so it is not needed, provided the early list and the blocks
   agree (the point of B9).
B15 RIGHT. 4.3 "a count above one for gear still moves one piece ... "part" and "short"". Run: gear x1 taken with exact=True
   gives one piece; take_lots' `like` is same_stack, which is False for gear (inventory.py:184-185, stack_size 176-181 gives 1), so
   no further lot; went 1 != n so status "part", why "short".
B16 RIGHT. Exact path (inventory.py:347-351 -> plan_lot_move 284-317): refuses (returns None) when a lot's good is not in GOODS
   (line 296-297), when gear has quantity != 1 (301-302; run: gear x2 exact k=1 and k=2 both None), and when any two lots in
   source+destination share an id (292-294; run: two lots under id A, exact None).
B17 WRONG. 4.3: "Today's default path drops both." True for gear of quantity != 1 (default path: stack_size 1, bag.remove(first),
   returns it whole; run: gear x2 taken). Not true for a lot whose good is not in GOODS: the default path raises KeyError, since
   take_item line 352 calls stack_size, which does GOODS[item.good] (inventory.py:177-178); run: inventory.take and take_item
   default both raise KeyError 'nosuch'. (In take_lots with reach "like" and a second lot in the pack, `like` -> same_stack also
   raises KeyError before the exact take is asked.) Smallest fix: "Today's default path drops gear of any quantity, and raises
   KeyError on a lot whose good is gone."
B18 RIGHT. 4.4 comment "for the hand and for loose things: each thing there, by its ref, counted as one". A builder can write it from reach's
   Refs (n is 1 for anything not an item). The note below it already covers trim of loose things.
B19 RIGHT. 4.5 `save` row: "for a first character whose id is not the save's first id (the case `character_rows` exists for)".
   storage/campaign.py:661-672: with no row at actor_id and actor_id != FIRST it reads the FIRST row and accepts it only when that
   record's character id equals actor_id. The setup (a first character whose character.id differs from FIRST) is buildable; the
   code as specified passes.
B20 RIGHT. 4.5 fence row "(doc 72, section 3), in a test file of this build's own": doc 72:296-297 names thing_writes() and
   thing_exempt_missing(), and 347-349 thing_writes_test asserts both empty. A builder can write that test.
B21 WRONG. Section 10 item 8, same sentence as B17: "...is refused by the exact path as a fault, where today it is dropped." For the
   gear case true; for a good gone from the data, today raises KeyError. Smallest fix: "where today the gear is dropped whole
   and the lot of a gone good raises KeyError."
B22 RIGHT. Section 0.3 adds `[read: R_B2B3]`; the file docs/design/72b_b2_to_b5_amended/R_B2B3.md exists and the report is its source.
B23 RIGHT. script_changes4.diff: take_lots now does `raise ValueError("the exact take refused a lot that is there")` where the document
   raises (FACTS.md line 183). Output is identical to before, so no case in FACTS sections 1-4 reaches that line.

## C. Does the change answer the reader (R_B2B3)

| Reader's point | Answered? | Where / whether sound |
|---|---|---|
| Must-fix: told.yaml kinds need 3 lines (told_661_test:41) | Answered differently | 4.1: plain strings in moves.yaml, told.yaml untouched. Sound: the test reads only told.T. Costs: wording.yaml does not list the file (B4) |
| B3: branch check after `held` returns "gone" | Answered | 4.2 new line 363 beside MOVES.get; removed the trailing check; 4.5 row; sound (B14), needs PAIRS (B9) |
| B3: gear count above one, "short" or not | Answered | 4.3 says "part" and "short", matches the code (B15) |
| B3: take_lots comment, what else the exact path refuses | Answered, one half wrong | comment now points to 4.3; 4.3 names the two others; "today's default drops both" is wrong for a gone good (B17); item 8 added |
| B3: "first character renamed" | Answered | 4.5 row spells out the case (B19) |
| B3: define the snapshot for hand and lying | Answered | 4.4 comment (B18) |
| B3: the fence names no test file, nor how code outside a function is keyed | Half | 4.5 puts the lists in a test file of this build's own (B20); how code outside any function is keyed is not said |

The three B2 should-fixes held back: CHECKS.md lines 159-167 list A28 (garbled comment on `fields`, both line and note), A29 (how to
get a `waited` entry), A30 (no row for single action narrated at once). That matches the reader's three. A31 (outcome_prose builds a new
dict, test the row) is from the reader's "what I found correct" notes, not a should-fix; it is fairly listed as an amendment.
Fair account.

## D. The whole document against section 4

D1 RIGHT. No other place in 72b speaks of told.yaml keys, result_left, result_dropped, result_carried, result_gained or told.say for
   the mover. The only told.yaml mentions are 306 and 314. Line 229 "`told` is not touched" is the narrator's mark, unrelated.
D2 RIGHT. Trace lines match the block: 847 "Left here: torch x2. Items left behind vanish after 3 days.", 857 "Now in the pack:
   torch x2.", 6.3 row 2 (line 753) "Left lying here: <name>.". 0.2 and 6.4 do not disagree with section 4 (0.2 says five pairs; 6.4
   needs no change for moves.yaml).
D3 CLOSE. docs/design/72_engine_plan.md:518 still heads the table "Key in `data/rules/told.yaml`" and appendix A names keys. 72b 4.1 says
   they "are not used", which is true, but doc 72 is not marked. Smallest fix: one line in doc 72's appendix A, or leave it, since 72b says
   "where it differs from doc 72, this stands".
D4 RIGHT. Note, not a fault: 4.2's `note=` for no room and the `say=` texts stay literals in the code while the "words live with the
   pairs" paragraph speaks of the line only; 4.3 already says the `say` texts name "the player", and section 10 item 8 covers the note.
