# R_B2B4: the blind build reader of builds B2 and B4

An Opus reader who had seen nothing of the project. It was given doc 72b as frozen after `FC_C` (sha256
`eace219d...`), `FACTS.md`, doc 72a's section 3 and the code; it was told not to read `CHECKS.md` or any fact check.
It was asked whether B2 and B4 could be built as written, and if not, why not. Its report, as it gave it:

---

**Verdict, B2:** Buildable with small fixes.
**Verdict, B4:** Buildable with small fixes.

**Must-fix**

1. B4, section 5.2, rows 5, 6 and 7 (a handler called with or without `chosen`; an intent changed and passed on; a
   thing gone before the move). B4 adds only `bind` and `earlier` to `engine/holding.py` (section 5, "Edited"). No
   handler has the shape of section 5 until B5 (6.2). Nothing calls `move` before B5 (section 4, line 273). So in B4
   these rows have no code to test. A builder must guess whether to write a stand-in handler inside the test or to put
   the rows off. Row 6 cannot really fail in either build, because nothing stores a binding on the intent. Smallest
   fix: move rows 5 and 7 to 6.5 and state them against `on_drop` and `on_discard`. Either drop row 6, or restate it
   as "after `on_drop`, the intent has no attribute it did not have before".

**Should-fix**

1. B2, the readers in 3.2. The table does not say where the new condition goes in `stood_standin`
   (world.py:2069-2071) or in `receipt_with_rows` (trade_narration.py:397-399). Both mark the rows they read as
   `told`. If the condition goes in the filter, a shown row stays untold. A later passage in the same turn is then
   handed it again through `ledger.told()` (for example `narrate_with`, world.py:503), so the prose may tell the drop
   a second time. Say whether a skipped shown row is still marked `told`.
2. B2's header says `engine/outcome_prose.py` gets "one filter". The table says the condition goes on both places
   (outcome_prose.py:143 and :156). Make the two agree.
3. B4, section 5.1 and FACTS 3, rows 4 and 5 (item none, "pick it up"). A handler's `text` is the whole typed line
   unless `_source_clause` is set (world.py:3709, with the line passed from 2742). `line_ops` is emptied at each input
   (engine/actor.py:85, world.py:1453). A one-step line "pick it up" therefore has no earlier credit. In a line of
   several steps, a blank item hands `bind` the words of every step, so the "nothing but verbs" test fails. In
   practice the handed-on rule fires only when the reader's `item` is "it" or another word in `SMALL`. The FACTS rows
   rehearse per-step words that no handler receives. Say so.
4. B4, `earlier(ws)`. It takes no `actor_id`, although `bind` has one. It reads `ws.line_ops`, which is a turn field
   of the acting character (engine/actor.py:85). Give it `actor_id`.
5. B2, section 3.4, row 10, and section 7 ("shown once"). The test closes the game through `crash_after_commit`,
   which fires before `release` (world.py:1849-1853). Suppose instead the game closes after `release` and before the
   line's passage. The operation's entry is still unshown (`unshown_ops`, 1855-1856). `recover_unshown` replays every
   saved call (1244-1256), so the line that went ahead of the marker is shown a second time. This already happens
   today to whatever stands before a marker, but B2 extends it to every later step. Add the test, or narrow the claim.

**Design concerns**

- **Order while kinds move one at a time.** In a later step, a legacy line waits behind the passage (owe_place at
  hold, world.py:1912-1913). A moved kind's line goes ahead of it. Example: "look around, buy bread, drop the rope".
  Step 2's "Left here" is shown at its commit. Step 1's purchase line waits behind the passage. The page no longer
  follows the order of the steps. Within one step, B5's "Salvaged:" also lands behind the passage while "Left here"
  goes ahead of it. That is not what 6.3, row 3 describes.
- **`first_marker` of either kind** also puts the line ahead of a fight round's or an aftermath's marker queued in the
  same operation. That is probably intended, but nothing states it or tests it.
- **The closure itself.** I checked it against `release`, `flush`, `owe_place`, `mark_passage`, `show_waiting`,
  `remember_receipt` (world.py:392-399), the observation count (2026) and `action_result` (console.py:485-490). I
  found no order in which `first_next` survives or is taken by the wrong call: `result` clears it in `finally`, and
  the closure belongs to the operation that is current. Every code path that indexes `op.held` looks the index up
  again after an insert. Nothing in the closure goes wrong.
- **`bind`: two credits from one pick-up.** `inventory.add` can split one pick-up across two stacks (FACTS 1, "More
  than a stack holds": D x2, new1 x3). That gives two credits, so "drop it" right after an ordinary pick-up is
  refused. Count transfers, or the newest transfer, rather than credits.
- **`bind`: verb-only items.** The handed-on rule also fires for a reader item made only of verbs or small words
  ("drop", "leave", "some"), whatever the player meant.
- **Several players.** Ground and lying credits have owner "". Once `earlier` is read for a named actor, it must be
  that actor's line. Today it relies on the scene's acting character.
- **Nothing found to tear out.** `result` and `Bound` are general enough. The ordering policy in the first point is
  the part most likely to need reshaping as more kinds move.

**False or misleading about the code**

- 3.1, 3.3 and the closure comment check out: `held` (world.py:1905-1911), the three kinds of entry with no line,
  `flush` (4184-4217), rows saved as the same dicts (operation.py:83), and `op.lines` read back only for entries
  without `calls` (world.py:1240).
- 5.1's claim about two-argument dispatch is true (world.py:3861, inventory_actions.py:245, :555). `on_give` already
  takes a keyword (inventory_actions.py:392).
- The example "or the whole line 'pick it up'" in 5.1 is misleading, as in should-fix 3.

**Questions for the owner**

1. In a line of several steps, should a moved kind's engine line go ahead of lines that earlier legacy steps left
   waiting behind the passage? Or should the order of the steps win?
2. Should a row the player has already been shown still be marked told, so that no later passage in the same turn
   tells it again?
3. Is the unit for "handed on" one transfer or one lot?

**What I did not check**

- B3's internals, beyond what B4 relies on.
- The hygiene gate's behaviour on a `ledger` call.
- Whether `simlib` can set up a line that is being collected with something pending, for B2's tests.
- The listed existing tests.
- The window's bridge and the recorder's handling of rows that gain `shown` and `cause`.
