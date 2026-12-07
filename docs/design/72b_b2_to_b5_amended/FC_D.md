FC_D: fact check of docs/design/72b_b2_to_b5_amended.md after the amendments of the two build readers' reports
Tree read: C:/Users/tstil/.codex/worktrees/meravia-trial-62/dnd_ai (codex/trial-62). Nothing in it was changed.
Paths are relative to that tree. "doc N" is a line of 72b. Dropped for lack of a source I could confirm: 0
(one item is marked NOT CHECKABLE instead). Nothing was run except the script of FACTS.md and small read-only probes.

SUMMARY
Findings 47: RIGHT 37, CLOSE 9, WRONG 0, NOT CHECKABLE 1.
(A: 3 right, 1 close. B: 2 right, 1 close. C: 29 right, 3 close, 1 not checkable. E: 3 right, 4 close.)
Doc line numbers below are approximate, taken from the diff; the quoted words find the place.

Answer: no statement in the changed lines is false, and the amended pseudocode holds together as code: the script's
output is the same as FACTS.md, `bind` is the script's `bind`, all eleven rows of FACTS 3 come out the same by hand, and
nothing is read before it is set. Nine near-misses are left, all small, and none changes what a builder would write.

THE CLOSE ITEMS, with the smallest correction
 C5  doc 226-232 (3.2) "The condition goes in each reader's filter, so a shown row is passed over there and is not marked
     told by it." True for stood_standin (scenes/world.py:2069-2071), line_standin (2548) and recover_unshown (1262). Not
     true as worded for receipt_with_rows (scenes/trade_narration.py:383-400): it has no filter. It is a chain of four
     branches, and each sets row["told"] = True (lines 388, 392, 396, 399). Only the last (`elif row.get("facts")`)
     reads a row that no earlier branch owns. Say: "In receipt_with_rows the condition goes on the last branch
     (`elif row.get("facts") and not row.get("shown")`); the first three, which are a purchase's own rows, are as today."
 C10 doc 342 (4.2) comment "the lot is there and the exact take refused it: two lots share an id". plan_lot_move
     (engine/inventory.py:284-309) also answers "unavailable" for a lot whose `good` is not in GOODS (line 292), for
     a piece of gear with quantity other than one (line 302), and for a lot with quantity below one (line 311). Duplicate
     ids (289-291) are the only one a save can reach in practice. Say: "(two lots share an id; or the lot's good is no
     longer in the data)". The doc 4.3 sentence "refuses any take from such a pack" is right as written.
 C14 doc 496-498 (4.3) "One case of it is not a shortage: a count above one for gear still moves one piece". The move is
     as today (run: inventory.take(bag, "longsword", 2) on two longswords returns A x1 and leaves B; the doc's take_lots
     with reach "like" returns [(A, A, 1)] and leaves B, because same_stack is False and alike is True). But the doc's own
     line `Transfer(n, went, ..., "" if went == n else "short", rows)` gives asked 2, delivered 1, status "part", why
     "short" for it. Say: "...is no real shortage, though the Transfer says "short" for it, because ...".
 A4  FACTS 3 (script line 419-420) prints "of `pick_up`, ." because actions.BY_KIND['pick_up'].verbs is () (words are
     ('pick up','loot')). Rows 3 to 5 bind only because "pick", "up" and "it" are in SMALL (doc 72a, 3.1). 5.1 says "once
     the kind's own verbs are taken out"; for pick_up there are none. Say so in 5.1, or print "none" in the script.
 B2  Script `take_lots` still reads `if piece is None: continue` (script line 66-67); doc 342 now raises ValueError. The
     script's output cannot differ (no case reaches it) but it no longer is the doc's code. Change the script's line.
 E1  doc 852 (trace 1, step 7): "`earlier` gives the one credit: new1 ...". `earlier(ws, actor_id)` now returns a list of
     Transfer (doc 582); `bind` takes the credits of each. Say: "`earlier` gives the one Transfer, with one credit: new1".
 E2  doc 841 (trace 1, step 2): "It finds A again by owner, store and id." 4.2 (doc 285-289) refuses a foreign owner first,
     then finds by store, place and id through `reach`; 5.1 (doc 634) says "by store, place and id ... and checks whose".
     Say the same words in all three.
 E3  doc 47 (0.2 table), doc 676 (section 6 title): B5 "drop and discard moved". 6.2 (doc 725) says of on_discard: "not a
     moved kind. Only its use of drop_object changes." Say: "`drop` moved; `discard` hands its thing to `drop`".
 E4  The trial path's marked thing (`_material_object`) is built in 6.2 (doc 706-711), listed in 6.4 (doc 807) and in
     difference 14, but 6.1 step 2 is excluded from the first row of 6.5 ("each step of 6.1 but the second") and no row
     of 6.5 tests it. A builder may skip it. Add a row: "a marked thing in hand is set down; a marked thing not carried:
     no word, nothing moved | the trial path lost or made loud". (Fault: untested branch.)

PART A. The facts made again
A1 RIGHT  Script copied from the end of FACTS.md (recheck_d/b25_facts_d.py), run from the worktree root with
          PYTHONUTF8=1 and `python -I`. rc 0, no stderr. Output sections 1 to 4: 12496 characters, line for line the same
          as sections 1 to 4 of FACTS.md (CRLF ignored). Differences: none.
A2 RIGHT  The script in FACTS.md equals scratchpad/b25/b25_facts.py (diff after CR removal: none).
A3 RIGHT  `git status --short` before and after: identical (three modified under docs/design/72b_*, two untracked R_ files).
A4 CLOSE  See above.

PART B. The script's bind against the document's bind (doc 5)
B1 RIGHT  Same behaviour. Both: named = strip(item); phrase = named or text; just = keys of the credits of every earlier
          Transfer; refs reordered just-first, order kept; resolve(refs, phrase, whole_words = not named); by name if a
          ref; else verbs = stems of the kind's verbs; last = keys of the newest Transfer's credits ("" set when none);
          handed = refs in last; "handed on" only if words(phrase) - verbs is empty, handed is not empty, and every
          member is handed[0] or same_lot with it. Differences, none of behaviour: the script returns (ref, also, how)
          with [] where the doc returns a Bound with (); the script gets `before` as a list of Transfers and does not
          filter by actor (the doc's `earlier` does); the script's empty set is set(), the doc's is {} (pseudocode).
          `before[-1]` is guarded in both. `same_lot` on a Ref whose thing is not an Item (a loose thing) returns False
          in the script (it tests isinstance Item) and in 72b section 2's description; no crash.
B2 CLOSE  See above (take_lots).
B3 RIGHT  The eleven rows of FACTS 3 hand-walked through the document's pseudocode, all as FACTS prints them:
          1 drop/torch/"I drop a torch", nothing before: by name, T.   2 lantern: no name matches; before empty so last is
          empty; "nothing".   3 pick_up/"it", G put: "it" is in SMALL so no name; last = {G}; words empty; G, "handed on".
          4 item none, "pick it up": words empty (pick, it, up all SMALL); G handed on.   5 "then pick it back up": words
          {then, back} not empty; nothing.   6 "lantern": nothing.   7 drop/"it", T put: T handed on.   8 T and S put:
          handed = [T, S], same_lot(T, S) false; nothing.   9 T and N put (two torch stacks): handed = [T, N], N is
          same_lot with T; T handed on.   10 nothing put: nothing.   11 "drop the torch", U put: refs U, T, S; U and T
          rank the same and are not the same lot (origin "x"); U by name, also T.
          Also run: a pick-up that tops D x8 by 5 gives credited D x2 and new x3; `bind` of "it" gives D, "handed on".

PART C. Every added line, in its place
C1  RIGHT  doc 69-70 (1): four exact=True callers. engine/folio_seal.py:259 and engine/shared_support.py:328 pass it
           unconditionally. scenes/inventory_actions.py:295-316 passes it when intent._compound_returned_lots is set
           (`returned is not None`); scenes/spell_actions.py:119 when `exact`, which inventory_actions.py:302 sets from
           `returned is not None`. (scenes/placement_play.py:119 has an `exact=True` of another function.)
C2  RIGHT  4.1 table of four lines. "Left here: {what}. Items left behind vanish after {days} days." is
           scenes/inventory_actions.py:472 word for word, with R['ground_days']. The other three are doc 72 section 11
           (Appendix A) lines 521-523 word for word. Doc 72 lists six keys; 72b builds four (item box left out): consistent.
C3  RIGHT  doc 181 (3.2) comment on `fields`. result(kind, facts, *, of, ...) binds kind and facts by name, so a keyword
           kind= or facts= raises TypeError (multiple values), as does ledger.add(kind, facts=None, **fields)
           (engine/ledger.py:87) called the same way. ledger.add returns the row it keeps (line 104).
C4  RIGHT  doc 211-212 comment on first_marker. mark_passage (scenes/world.py:2013-2028) appends a ("marker", (entry,), {})
           to op.held when an operation is open and the line is collecting; its callers pass "round"
           (scenes/combat_scene.py:1304, 1306), "opening" (396, 398), "naming" (1655), "aftermath" (1656), "goddess"
           (scenes/world.py:330), "passage" (camp, hunt, world.py:4518). The only other appender is owe_place (1926, kind
           "line"). release (world.py:1940-1960) sets current at the first marker of any kind; what follows goes into that
           marker's own list and waits, except pane entries; only a "line" marker joins self.waiting. line_mark (1919)
           finds only a "line" marker. So the comment is true.
C5  CLOSE  See above (receipt_with_rows).
C6  RIGHT  The same paragraph for stood_standin: it selects rows by `facts and not told` and sets told on the selected
           ones (world.py:2069-2071); a shown-row condition in that filter leaves a shown row unselected and untold.
           ledger.told() (engine/ledger.py:133-142) marks every row with a `say` that is not told, shown or not, so a
           later passage in the turn is handed it. outcome_prose.py:143 and :156 are the two places (header and table now agree).
C7  RIGHT  doc 253-255 "A second caution". world.py:1849-1858: crash_after_commit fires before release; after release an
           operation with segments (a marker) is put in unshown_ops and mark_shown is called only when the passages have run
           (show_after 1993-1997). recover_unshown (1175-1262) replays every saved call of an unshown entry (1244-1256) and the
           saved calls hold the lines that stood before the marker. So the pre-marker lines are shown again. True today.
C8  RIGHT  doc 257-261: hold() calls owe_place when `self.collecting and self.pending` (world.py:1913), so every line of a
           later step follows a marker and waits; a line placed by result goes ahead of the first marker and is shown at
           commit. A later step's moved line can therefore show before an earlier unmoved step's waiting line (needs at
           least two later steps, or a first step that said its line after its narrate). Stated as a possibility: right.
C9  RIGHT  doc 279 test row. simlib.Game.crash_after_commit(kind) exists (simlib.py:857) and sets
           scene.crash_after_commit; it fires at world.py:1849-1853, after _op.end("committed") and before
           self.release(op). So "after the commit and before anything is shown" is exact; "before the telling" was loose.
C10 CLOSE  See above (take_lots raise comment).
C11 RIGHT  doc 441-447 (lying, pack). inventory.fits(bag, item, capacity) exists (engine/inventory.py:231) and changes
           nothing (run: the bag's length and counts are unchanged after the call). Then objects.change(store, e, "gone",
           minute, why) (engine/objects.py:275), as take_object does first today (scenes/inventory_actions.py:412). Then
           credited = {} is set and inventory.add fills it; `credited` is defined before the row and the Transfer use it.
           add cannot leave anything after fits was true (same room test). Nothing is changed before the only raise
           (`good not in GOODS`), and save's own ValueError is excluded by in_save at the top of move.
C12 RIGHT  doc 456 "if none of the five branches took the pair: raise ValueError": t would be unbound otherwise (the
           reader's finding); moves.yaml has five rows and move has five branches. Placed before op.moved: right.
C13 RIGHT  doc 483-485 (4.3): tools/sim/acting_character_630_test.py:130-141 with tools/sim/player_reads.py:25-28 fails a
           function with an actor_id, char_id or character_id parameter that reads player, place or acting off ws, scene or
           self. It does not see ws.pack_slots(); the 4.5 row on move's source holds that. Reworded text is true.
C14 CLOSE  See above (fewer than asked, gear).
C15 RIGHT  doc 500-503 "A pack that holds two lots under one id": plan_lot_move returns "unavailable" for any take when
           len(ids) != len(source) + len(destination) (inventory.py:289-291); take_item(exact=True) then returns None
           (run: two torch lots under the id A, take 1 of the first: None). The operation handler catches Exception, rolls
           back, logs to crash.log and shows the narrator's stand-in (world.py:1881-1893): a fault, not "You aren't carrying that".
C16 RIGHT  doc 505-509 "What move does not have yet": move has no recipient or slot; `room` is passed whatever the caller
           chooses; save(ws, actor_id) writes one row; five hand-written branches and a final raise; the rows' say texts
           say "the player" (and so do today's: scenes/inventory_actions.py:421, 456, 457).
C17 NOT CHECKABLE  "coin has its own mover" (same paragraph): a statement about a build that does not exist.
C18 RIGHT  doc 536-538 (4.4 comment): ground_items (inventory.py:413-418) drops what has lain too long, and
           leave_on_ground calls it (421); objects.drop runs trim and displace (engine/objects.py:259-272, 320-329) that
           can remove or save other loose things. "The cases start clean" is the right cure.
C19 RIGHT  doc 582-584 earlier(ws, actor_id). Operation has `actor: str = ""` "the character whose entry opened it
           (engine/actor.py who); "" when none was bound" (engine/operation.py:45, set at 174 from _actor.who()).
           ws.line_ops is appended at the commit only (world.py:1852), so only operations that stood; it is a per-actor
           LINE register (engine/actor.py:85). Risk, not a falsehood: a test harness that opens an operation outside any
           entry gets actor "", and `earlier` then returns nothing; the 5.2 tests must run through an entry.
C20 RIGHT  doc 586-601 bind as code. Every name is set before it is read (named, phrase, before, just, refs, found, verbs,
           last, handed). `before[-1]` is behind `if before`. `{ key(c) for t in before for c in t.credits }` is a set of
           4-tuples; Ref, Debit and Credit all carry owner, store, place, id (Credit and Debit by the doc 2 records).
           `same_lot(handed[0], r)` on a loose thing's Ref is False, not an error.
C21 RIGHT  doc 615 handler shape: `if t.status == "none": <say why not, by t.why, ...>`. status is derived (doc 2).
C22 RIGHT  doc 641-652 (5.1). run_step (world.py:3709): text = intent._source_clause or self.line_text or text, so the
           whole typed line unless a clause is set (clauses are set only on compound, material, journey, agreement and
           contract paths; a plain interpreted step has none). With item "it" or "some" or "drop": words(phrase) is empty
           after SMALL or equals verbs {drop, discard} (BY_KIND['drop'].verbs = ('drop','discard'), 'discard' =
           ('discard','drop')); "pick_up" has verbs () (see A4). "then pick it back up" is not bound: right.
C23 RIGHT  doc 667-668 the two new rows of 5.2: a builder can write both (the first by calling holding.move for the
           pick-up and bind after, in B4 as B3's move exists; the second with simlib.stood_beside, simlib.py:1128). The
           pseudocode passes the first (run: D x8 plus 5 torches gives credited D and a new lot; bind gives D by "handed on").
           Edge, not a falsehood: a mixed-origin top-up (a wolf stack topped with a boar's venison) credits only the old
           stack, so it is one credit and binds; two credits of unlike origin would be refused, which is a refusal.
C24 RIGHT  doc 706-711 and 6.1: today, a marked thing not carried: refuse_key runs first, then drop_object(bound_ref)
           finds nothing and returns False and on_drop returns at once (scenes/inventory_actions.py:454-456): no word. The
           new text `if ref is none: return` is "as today". (The key check that comes first today is difference 14.)
C25 RIGHT  doc 738-740: cap_first is imported from engine.names (inventory_actions.py:16; engine/names.py:138).
C26 RIGHT  doc 752 row 3: salvage (scenes/passive_hooks.py:285-291) calls self.to_pack and then console.ledger directly,
           not through result: today it runs before the "Left here" ledger line (inventory_actions.py:470-472); after,
           "Left here" is the held-first line and "Salvaged" is an ordinary held line (it waits behind the passage in a
           later step). True.
C27 RIGHT  doc 768 row 14: today on_drop runs refuse_key first (453), then the marked branch (454); 6.2 skips the key
           check when a marked thing is chosen. The marked thing is by construction in hand (reach among "hand"); a key
           item is never carried in hand. True.
C28 RIGHT  doc 774-780 whole typed line. Run: inventory.find(bag, "I drop my sword") finds a longsword today;
           resolve(refs, "I drop my sword", whole_words=True) finds nothing. Doc 72a 3.1 (line 217-224) and section 9
           item 3 (line 427-431) leave the choice to the owner and lean strict. Doc 72b takes strict: as stated.
C29 RIGHT  doc 794-796 actor_632_test: tools/sim/actor_632_test.py:214-218 counts `\bself\.player\b` in scenes/ and
           requires found == LEFT ("a count that fell is lowered here"). Today's on_drop reads self.player (lines 463, 471)
           and drop_object reads self.player.location (466); the new code reads none. So the number falls and is lowered.
C30 RIGHT  doc 797-799 fence exemptions: doc 72 3.4 asserts thing_exempt_missing() == [] (doc 72 lines 297, 349). on_drop
           and drop_object call writers (inventory.leave_on_ground, store.save_place, objects.drop), so a first list would
           name them. By inference from the rule; the list does not exist yet.
C31 RIGHT  doc 817-821 four 6.5 rows: each can be written (typed drop and discard handed on; on_drop with a `chosen`
           argument and a patched bind; intent compared before and after; a stale `chosen`). The 6.2 pseudocode passes
           each: discard passes chosen=b.ref (737); bind runs only when chosen is none; no attribute is set on the intent
           (only getattr); a stale ref gives status "none" and "You aren't carrying that."
C32 RIGHT  doc 936-945 section 10 items 6 and 7: item 6 is doc 72a section 9 item 3 as quoted and `bind` is written
           strict; item 7 restates 3.3. Numbering of the old item 6 (now 8) is consistent.
C33 RIGHT  CHECKS.md whole. Reader verdicts, must-fix counts and which rows they were match R_B2B4.md and R_B3B5.md.
           FC_C counts (34, 9, 0, 2) match FC_C.md line 6. The sha256 prefix eace219d is the file 72b_frozen1.md in the
           scratchpad (sha256 eace219ddb56...). The list of what was done after the readers matches the diff. It says
           "The amended lines have not been checked": true until this report. One omission: it does not say R_B3B5's
           question 2 (the feature number of the RAISED line) is left to the build.

PART E. One pass for things that now disagree
E1 CLOSE   See above.
E2 CLOSE   See above.
E3 CLOSE   See above.
E4 CLOSE   See above.
E5 RIGHT   "five readers": 0.2 (doc 44), 3 header (3 filters in world.py, 1 in trade_narration.py, outcome_prose.py at two
           places) and the table in 3.2 list five readers: stood_standin, line_standin, recover_unshown, receipt_with_rows,
           read. The header of 3 and the table agree on outcome_prose now.
E6 RIGHT   `bind`'s rule: doc 5 code, 5.1 ("the newest move put one thing there, or lots of one thing"), doc 7 step 7 (but
           see E1), FACTS 3 (header "newest move") and the script are one rule.
E7 RIGHT   The tests tables: no row stands in both 5.2 and 6.5; the three moved rows are in 6.5 only; 4.5 holds the move rows.
           Section 6.2's code agrees with 6.1 (steps 1, 2, 4 to 7), 6.3 (rows 2, 3, 14) and 6.5, except E4.

PART D. Do the amendments answer the two readers?
Where "answered" is a place in the text.

R_B2B4
| Item | Mark | Where, and is it sound |
|---|---|---|
| Must-fix 1: B4 rows 5, 6, 7 test handlers that do not exist | Answered | The rows are in 6.5 now (doc 819-821), against on_drop and on_discard; row 6 is restated as "the intent has no attribute it did not have before". Sound. |
| Should-fix 1: where the condition goes; is a skipped shown row told | Answered, one gap | 3.2 (doc 226-232): not marked told; a later passage is handed it. Sound for the stand-in and the two others; wrong for receipt_with_rows as worded (C5). |
| Should-fix 2: header says one filter, table says two places | Answered | Doc 153-154 now says "the same filter at two places". |
| Should-fix 3: handler's text is the whole line; rule fires only for small-word items | Answered | 5.1 "Its limits" (doc 646-652). Sound, A4 aside. |
| Should-fix 4: `earlier` needs an actor_id | Answered | `earlier(ws, actor_id)` (doc 582) and a 5.2 row. Sound. line_ops is already per actor; the filter is belt and braces. |
| Should-fix 5: the post-release crash is untested and claimed once | Answered differently | The test row is narrowed to "before anything is shown" and "A second caution" says the other case. Sound: the harness cannot stop after release. |
| Design: order while kinds move one at a time | Answered | Paragraph (doc 257-261), owner item 7 (doc 942), 6.3 row 3 changed. Sound. |
| Design: first_marker of either kind not stated or tested | Answered in part | Stated in the comment (doc 211-212). No test row for a round or aftermath marker. |
| Design: closure | No action needed | None asked. |
| Design: two credits from one pick-up refuse "drop it" | Answered differently | Newest Transfer, and all handed lots one lot (doc 596-600); a 5.2 row. Sound (run). |
| Design: verb-only items fire the rule | Answered | Said (doc 650). |
| Design: several players | Answered | actor_id on earlier and a test row. |
| Questions 1, 2, 3 | Answered by decision | 1 to owner item 7; 2 "not marked told" (3.2); 3 newest transfer. |
| Misleading "whole line 'pick it up'" example | Answered | The example is gone from 5.1. |

R_B3B5
| Item | Mark | Where, and is it sound |
|---|---|---|
| Must-fix 1: pane command row cannot be written | Answered differently | Replaced by typed drop versus discard handing on (doc 817). Sound: both exist. |
| Should-fix 1: two count tests (actor_632_test, fence exemptions) | Answered | 6.4 (doc 794-799). Sound (C29, C30). |
| Should-fix 2: "no other lot changed" can be false | Answered | Comment on 4.4 (doc 536-538). Sound. |
| Should-fix 3: "drop of more than held says so"; gear says "short" | Answered differently | Claim cut to "the player reads what was dropped, as today"; comment "fewer went than asked"; gear case said. The gear sentence says "not a shortage" while the Transfer says "short" (C14). |
| Should-fix 4: three differences missing | Answered | Whole line (doc 774-780, item 6); marked thing (6.2 and row 14); salvage (row 3). |
| Should-fix 5: quote all four line keys | Answered | 4.1 table (doc 304-312). |
| Should-fix 6: a pair with no branch crashes | Answered | Final raise (doc 456), a 4.5 row. |
| Should-fix 7: order reversed in (lying, pack) | Answered | fits, then change, then add (doc 441-447). Sound (C11). |
| Design: duplicate ids answer "gone" | Answered | take_lots raises; a paragraph and a 4.5 row. Comment incomplete (C10). |
| Design: 630 claim misleading | Answered | Reworded (doc 483-485); the 4.5 row holds it. |
| Design: base for other kinds (recipient, slot, room, save, hand-written branches, "the player") | Answered | "What move does not have yet" (doc 505-509). |
| Question 1 (whole line) | Answered | Owner item 6; written strict. |
| Question 2 (feature number on the RAISED line) | Not answered | 6.4 says "adds that line"; the number comes with the feature. Harmless. |
| Question 3 (say a short drop in a line) | Answered by decision | Not added; "as today". |
| Question 4 (second way for the pane row) | Answered | Row replaced. |
| Question 5 (marked thing not carried) | Answered | Silent, as today (6.2, doc 706-711). |
