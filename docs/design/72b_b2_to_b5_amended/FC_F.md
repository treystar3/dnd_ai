FC_F: fact check of the changed lines (doc_changes5.diff), tree codex/trial-62

Counts: RIGHT 10, CLOSE 2, WRONG 1 (outside the diff, item 13), NOT CHECKABLE 0.
Is any statement in the changed lines false? No. Two are slightly off (items 8 and 12); one other line outside the diff
still says the old thing (item 13).

Note on git status: before my run it showed docs/design/72_engine_plan.md, 72b_b2_to_b5_amended.md, CHECKS.md, FACTS.md as
staged changes and FC_E.md, R_B2B3.md as staged additions. After my run the tree was clean and HEAD was 3538993 (the doc
commit). I ran no git write command; the commit happened between my two status calls, by someone else. I read the
committed text, which has the same content as the working text I started on.

1. Script rerun. RIGHT. Copied the script from the end of FACTS.md to recheck_f\facts_script.py, ran it from the worktree
   root with PYTHONUTF8=1 (exit 0, empty stderr). Sections 1 to 4 equal FACTS.md after CRLF to LF; the whole output,
   script text included, is equal too. The two new FACTS 1 rows read: good no longer in data: default path "raised
   KeyError", exact "returned None; bag unchanged"; gear x2: default "returned X x2; the bag after: empty", exact
   "returned None; bag unchanged".

2. 4.3 first half, "exact path refuses a lot whose good is no longer in data, and gear whose quantity is not one". RIGHT.
   engine/inventory.py:303 (plan_lot_move: first.good not in GOODS -> "unavailable") and 311-312 (stack_size(first)==1 and
   quantity != 1 -> "unavailable"); take_item exact returns None at :350-351.

3. 4.3 second half, "default path fails outright on the first (a KeyError)". RIGHT. take_item default calls
   stack_size(first) at :352, which does GOODS[item.good] at :177; FACTS 1 row shows KeyError.

4. 4.3 "and drops the second whole". RIGHT. :352-354 for stack_size==1 does bag.remove(first) and returns first; FACTS 1 row:
   returned X x2, bag empty.

5. 4.1 block comment "A line may name {what}; the pack drop's may also name {days}". RIGHT. Only the pack->ground branch
   passes days to line_of (doc 4.2, the "left" row). hand->lying and ground->pack pass what only; lying->pack has no line.

6. 4.1 "fewer than three lines". RIGHT. tools/sim/told_661_test.py:41 requires len(v) >= 3 for each told.T kind not in
   told.WORDS.

7. 4.1 wording.yaml sentence. RIGHT. data/rules/wording.yaml header lines 8-10: "Whatever is not listed here is
   rules"; moves.yaml is not listed. storage/statehash.py data_hashes (:212-240): a file with no listed keys is hashed
   whole into "data". So rewording a line moves "data", as a rule change does (datahash_split_718_test.py:51 shows the
   contrast for a listed file, which moves "words" only).

8. 4.1 PAIRS paragraph against the five rows and the branches of move. CLOSE. Five pairs match the five branches, and {days}
   is passed only by pack->ground, so the "{what} for all; {days} for the pack drop" holds for four. But the lying->pack
   branch (doc lines 418-431) never calls line_of and writes no line, so {what} is not passed there; a non-empty line on
   that row would pass problems() and be silently ignored by move. Fix: say the lying->pack pair passes nothing (its line
   must be ""), or have the branch call line_of.

9. 4.1 "reads the file's rows, or the rows a test hands it ... a dash in a line". RIGHT as a design. Consistent with the
   test row at doc line 564. (A dash is already held by data_words_problems, engine/data_check.py:1602, so the new check
   repeats it; harmless, not false.)

10. 4.2 `if (ref.store, to) not in PAIRS: raise ValueError`. RIGHT. Read move top to bottom: owner check, MOVES.get (a pair
    not in the file raises), PAIRS (a pair in the file with no branch raises), then room, save, reach. Each pair has one
    `if pair ==` branch, so after the PAIRS check t is always set. Consistent with 4.1 and with the 4.3 sentence "a pair in
    the table with no branch raises" (doc :519) and the changed row at doc :564.

11. 4.5 changed row, "holding.problems(rows) gives a fault for a row whose pair is not in PAIRS, ... a fact its pair does
    not pass, and a dash". RIGHT; matches 4.1 (the signature there is rows=none, the row uses the argument).

12. Section 10 item 8 as now read ("gear whose quantity is not one is refused by the exact path as a fault, where today it
    is dropped whole"). CLOSE, small. Refusal by exact take_item is right (:311-312), and take_lots raises ValueError on
    None (doc :340). "Dropped whole" is right for the default take_item. The text drops the gone-good case from the
    question, which is correct now. Off point: for a lot whose good is gone, the mover can raise KeyError before the exact
    take is reached: take_lots builds `others` with like(), whose same_stack/interchangeable_lots call stack_size(first)
    (:177), and I ran both on a gone-good lot: KeyError. That happens when the pack holds any other lot and reach_to is
    "like" or "same". Still a fault, but 4.3's "the exact path refuses" is not the whole of what raises. Not in a changed line.

13. Search for other "drops" of a gone good. WRONG in one place outside the diff: CHECKS.md A24 (line 134) still says "The
    exact path also refuses a good that is no longer in the data, and gear whose quantity is not one. Today's default path
    drops both; the mover would raise". Today's default path raises KeyError on the first (inventory.py:177, FACTS 1).
    CHECKS.md line 161 records that the sentence was corrected, but A24's row was not. The main document has no such
    sentence left (lines 506-507, 789, 952 checked; 789 concerns a pack item vs a key item and is unrelated). CHECKS.md
    A11 (line 121) says only that the exact path refuses, which is true.
