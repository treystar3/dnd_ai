# R_B2B3: the second blind build reader of builds B2 and B3

An Opus reader who had seen nothing of the project. It was given doc 72b as frozen after `FC_D` (sha256
`8750f600...`), `FACTS.md`, doc 72a's section 3, the fence text kept in doc 72 and the code; it was told not to read
`CHECKS.md`, any fact check or any earlier reader. It was asked whether B2 and B3 could be built as written, and if
not, why not. Its report, as it gave it:

---

**Verdict for B2:** Buildable with small fixes.
**Verdict for B3:** Buildable with small fixes.

**Must-fix**

1. B3, section 4.1 (the four lines table), "each one line under its key in data/rules/told.yaml". This breaks an
   existing test. `tools/sim/told_661_test.py:41` checks `all(len(v) >= 3 for k, v in told.T.items() if k not in
   told.WORDS)`, so every told kind needs at least three lines. A builder who follows the text adds four one-line
   kinds and the suite goes red, with no rule for what to do next. `line_of` always draws line 0
   (`told.say(rule.line, 0, ...)`, `engine/told.py:15`), so extra lines would never be shown in any case. Smallest
   fix: either "each key holds three lines; `line_of` draws the first, and the other two are for the owner to write
   (`result_dropped`'s first is today's line, word for word)", or "told_661_test's rule is relaxed for the `result_*`
   keys", with the owner choosing which.

**Should-fix**

B2:
- Section 3.2, `result`: the line "One named kind or facts is an error, as it is for ledger.add" is garbled.
  `ledger.add` only refuses an undeclared kind (`engine/ledger.py:91`). The text also never says what happens when
  both `line` and `note` are given. Say "a kind not in ledger.KINDS raises; both line and note raises ValueError."
- Section 3.4, row 3 ("a `waited` entry held before the marker"). The only way to get one is for a later step to call
  `ws.flush()` inside its own operation and then narrate again (`flush`, `scenes/world.py:4190-4217`). If anything is
  said before that flush in the same operation, `op.lines` is already out of order (the caution in 3.3), and the
  row's check on `op.lines` fails. The row should say how to set it up: nothing is said before the flush. Every other
  row can be written. A replacement step handler with `stub.plan`, as in `page_order_722_test.py:50-62`, gives "a
  later step". Making `stub.a_Narration` raise `LLMError` gives "a passage that cannot be written".
  `crash_after_commit` gives the recovery case.
- Section 3.4 has no row for a single action whose narrate runs at once (not collecting, `world.py:4523`). There the
  line comes after the narration. That is acceptable, but nothing pins it.

B3:
- Section 4.2, `move`: the check "no branch took the pair" runs after the lookup `held`, which returns "gone" first
  (lines 366-367). The 4.5 row "a pair in it that move has no branch for raises" therefore needs a real thing in a
  store that `reach` lists, for example a worn item with a patched `MOVES`. Move the branch check up beside the
  `MOVES.get`.
- Section 4.3 says a count above one for gear "is not a shortage". The code returns `why` "short" with status "part"
  (`take_lots` takes 1, and `"" if went == n else "short"`). Pick one and write it.
- Section 4.2, `take_lots`: "raise ValueError # ... two lots share an id". The exact take also refuses when any two
  lots anywhere in the pack share an id, when the lot's good is not in GOODS, and when gear has a quantity other than
  1 (`inventory.py:289-301`). The comment should say so. The FACTS script `continue`s at this point (FACTS.md,
  `take_lots`), so the cases that were measured did not run the specified code path.
- Section 4.5, "with the first character renamed": say this means the first character's `character.id` differs from
  FIRST, which is what `character_rows` handles (`storage/campaign.py:661-667`).
- Section 4.4, "every lot ... in every store": loose things are entities, not counted lots, and `objects.drop` runs
  `trim` (`engine/objects.py:272`). Define what is snapshotted for `hand` and `lying`.
- The fence (doc 72, 3.3 to 3.6) names no test file for `thing_writes()` and `thing_exempt_missing()`, and does not
  say how code outside any function is keyed.

**What I found correct**

- The new `held` closure keeps the real order: append or insert, then the tally, the pane's early return and the
  lines (`world.py:1905-1910`).
- Only `ledger` consumes `first_next`, and `action_result` reads `op.held[mark]` only for `note`
  (`ui/console.py:485-490`).
- `release` shows everything before the first marker, `line_mark` and `owe_place` still find the line's marker,
  `held[-1]` at `world.py:4521` is unaffected, and the marker count used by `mark_passage` is unchanged.
- `presentation` keeps the inserted call in order, so recovery replays it once.
- I found no reader the table of five misses. `custody_return.py:353` reads its own row, `interpreter_context` feeds
  the model, and `world.py:4604` is fed by the outcome_prose `read` filter. Note that `outcome_prose.py:156` builds a
  new dict, so the condition must test `row`, not the appended dict.
- Every branch of B3 saves what it changes. `(ground, pack)` with no room changes nothing. An error raised inside an
  operation is undone by `give_back`'s reload (`world.py:2449`).

**Design concerns**

- `move(..., to)` names a store and no destination owner, and every Credit's owner is the actor or "". Moving `give`
  (to a resident's possessions) will reshape the signature to an (owner, store) destination and add recipient saves.
  Better to settle the shape now.
- "One mover" is five hand-written branches, and each new kind adds one. Expect the size to grow with each kind.
- Only `ledger` lines go first. The no-room `note` still waits behind the passage, so one pick-up can put its two
  lines on either side of the prose.
- `Transfer` is frozen but holds mutable rows and items. It will fail if anything hashes it.
- The `say` texts name "the player", which is wrong once there are several players.
- `in_save` and `player_of` refuse a stood-beside character, so `move` can never be exercised for a second character
  until storage holds several.

**Questions for the owner**

1. The told lines: three lines per key, or exempt these keys from told_661?
2. Gear asked for with a count above one: should `why` be "short" or ""?
3. Should a mover's `note` lines (no room) also go ahead of the passage, as its `ledger` lines do?

**What I did not check**

- The whole of doc 72a beyond section 3, and the surveys `S_OUT.md` and `S_MOVE.md`.
- B4 and B5 in depth.
- How recordings and fixtures are re-stamped.
- The internals of `tools/purity.py`, and whether a new data file needs registering in `engine/data_check.py`.
- I ran nothing.
