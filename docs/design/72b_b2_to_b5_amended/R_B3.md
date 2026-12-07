# R_B3: the third blind build reader of build B3

An Opus reader who had seen nothing of the project. It was given doc 72b as it stood after `FC_F` (sha256
`47c4b8f5...`), `FACTS.md`, doc 72a's section 3, the fence text kept in doc 72 and the code; it was told not to read
`CHECKS.md`, any fact check or any earlier reader. It was asked whether B3 could be built as written, whether it would
break anything that exists, and if not buildable, why not. Its report, as it gave it:

---

**Verdict for B3:** Buildable with small fixes.

**Must-fix**

None. I found nothing that would stop a competent builder, lead them to build wrong code, or turn an existing test
red without the specification saying what to do.

**Should-fix**

1. **4.5, the `save` row.** The test it describes cannot fail. It uses a first character whose id is not `FIRST`, with
   no other row in the save. `save_player` with no row named writes the active row, which is `FIRST` by default
   (storage/campaign.py:324, 740). So a plain `ws.store.save_player(player)` also passes. The fault only shows when
   the character named has a row of its own: `character_rows` uses `self._players.text(actor_id)` first
   (campaign.py:663-664). Fix: "Stand a second character beside the first (`simlib.stood_beside(ws, "another")`), give
   it a saved row (`save_player(other, who="another")`), then `move(ws, "another", ...)` into the pack. The `another`
   row changes and the `FIRST` row does not."
2. **4.1, `holding.problems`.** It does not catch a pair in `PAIRS` that has no row in the file, or two rows for one
   pair. A missing row passes the startup check, and then `MOVES.get` makes `move` raise during play. A repeated row
   is silently overwritten when the rows are keyed. Fix: add "and a fault for a pair of `PAIRS` with no row, and for a
   pair given twice."
3. **Section 4 header and section 2, `Ref.owner` and `Ref.place`.** Doc 72a's own text has a `Ref` without them (72a
   lines 136-143, 154-166), and its `same_lot` compares only the store (line 168). `move` reads `ref.owner`,
   `ref.place` and `r.place`. The B3 file list does not mention them, so a builder whose B1 followed 72a's text alone
   would be stuck. Fix: add to section 4's edited list "if B1 was built without A21, add `owner` and `place` as section
   2 gives them."
4. **4.2, `take_lots`.** With reach "like" or "same", a later lot can be refused by the exact take after earlier lots
   were already taken out of the pack in memory. A lot with quantity 0 does this: `k = 0`, then `plan_lot_move`
   refuses when count <= 0 (inventory.py:287), and `take_lots` raises. Inside an operation the rollback mends it;
   outside one it does not. Fix: leave lots whose quantity is below 1 out of `others`. Also say what `n` below 1 means:
   today it gives `got == []`, and so "gone", which is false.
5. **Section 2, `Transfer`.** It is a frozen dataclass whose fields are "a tuple", but the pseudocode passes lists. A
   frozen dataclass with list fields raises `TypeError` if anything hashes it. Fix: say "tuples; convert at
   construction."
6. **4.1, how `moves.yaml` is loaded.** The text should say: through `core.yamlio.safe_load` at import, as
   `engine/told.py:8` does, and kept as plain dicts. `data_check_once_776_test` fails a game module that calls
   PyYAML's loaders directly. `row_keys_622_test` fails a pydantic model built from authored rows outside
   `yamlio.row`. The dash check should be told's own, because `holding` cannot import `data_check`, which imports it.

**Design concerns**

- **Duplicate ids on the ground.** Today's default drop leaves a ground entry under an id the pack still holds
  (FACTS 1, row 4). If the mover later moves that whole stack to the same place, the ground holds two entries under
  one id. The `(ground, pack)` branch and `take_from_ground` both take "the first with this uid", so they agree with
  each other. But the `Debit`, the check of meaning and a `Ref` cannot tell the two entries apart. This lasts at most
  `ground_days` after a pre-B3 drop. Minting a fresh id for every ground entry would close it.
- **`objects.drop` and the place's cap.** `objects.drop` calls `trim`, which orders things by (touched, ref)
  (objects.py:313). If several things are set down in the same minute at a place at its cap, the thing just dropped
  can be trimmed, and the `Credit` then names a thing no store holds. The check of meaning assumes this away.
- **An id drawn before the room check.** `(lying, pack)` calls `make_good` before `fits`, so an id is drawn even when
  nothing moves.
- **Pairs and branches by hand.** Each pair is a hand-written branch plus a data row, with the facts declared again
  in `PAIRS`. That is three places to keep in step for every kind moved later. It is acceptable while there are five
  pairs.
- **Several players.** `in_save`/`save` and the ground as nobody's store suit several players. `room` handed in by the
  caller is the one piece of per-character state left over, as section 4.3 says. `objects.drop` still reads
  `actor.current().player` on its `physical_item` path (objects.py:264). That is outside the mover, but the mover
  inherits it.

**Behaviour no test row pins:** the refusal of a `ref.owner` that is someone else's; `reach_to="none"`; `(lying,
pack)` refusing a thing that is not a good (`is_good` can return `material:...`); and the happy path of `(lying,
pack)` (its `gained` row's `item` is a pack stack, and it has no line).

**Checked and sound**

- **Calls into existing code.** Every existing function the pseudocode calls matches its signature in the code. That
  covers `take_item(exact=True)` going through `move_lots` with capacity 1, `add(credited=)`, `fits`,
  `leave_on_ground`, `ground_items`, `objects.take`/`drop`/`change` (the lifecycle allows "here" or "broken" to
  "gone"), `character_rows`, `save_player`, `load_place`/`save_place`, `operation.transfer` and `ledger.add`.
- **The five branches.** Walking each one, I found no wrong lot debited, no unit lost or made, no line placeholder
  left unfilled, and no status or `why` that misleads, apart from item 4. Every branch that changes the pack saves it
  through the named row.
- **Existing tests and checks the additions touch:**
  - `datahash_tools_785` needs every data file named by game code; `holding.py` naming "moves.yaml" satisfies it.
  - `data_words_problems` and `slot_problems` pass: there is no dash, and braces are not brackets.
  - `owned_state_633` passes if `MOVES` and `PAIRS` stay constants.
  - `acting_character_630` passes: `move`, `in_save` and `save` read the character only through
    `ws.player_of(actor_id)`, and `ws.minutes` is not among the reads it fails.
  - `data_check_once_776` passes, given item 6.
  - The data hash moves. `budget_data_459:94`, `isolation_456:127` and `recorder_440` compare it with the goldens;
    ground rule 5's re-stamp covers that. `console_bytes_579` reports the change and carries on.
- **Sections 1 and 4.3 against the code.** Their claims about the code are accurate: the four `exact=True` callers,
  `credited` used only by a purchase, `save_player`'s default row, `pack_slots` reading the scene's own character,
  and today's re-laying of an overflow with a new minute (under the same uid).

**Questions for the owner**

1. Was B1 built with A21, with `owner` and `place` on `Ref` and `same_lot` comparing them? If not, does B3 add them?
2. Should a stack that goes to the ground keep its pack id, or always get a fresh one there, given the ground entries
   today's code leaves under ids the pack still holds?
3. A raw material lying loose (`is_good` gives `material:...`): `(lying, pack)` raises, so `pick_up` must route it to
   `(lying, hand)` as today. Is that the intended rule, or should a material become a pack item?

**What I did not check**

- B2's own correctness: the `held` closure, the five readers, and whether `engine/results.py` may import the console.
- The full first-run exemption list of the fence, which is long and left to the builder.
- Every one of the 48 tests that read all game files.
- `datahash_crlf_560` against a file saved with CRLF line endings.
- The real fixture headers of the fight fixtures.

I ran nothing.
