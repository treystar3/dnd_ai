# R_B4B5: the second blind build reader of builds B4 and B5

An Opus reader who had seen nothing of the project. It was given doc 72b as frozen after `FC_D` (sha256
`8750f600...`), `FACTS.md`, doc 72a's section 3, the fence text kept in doc 72 and the code; it was told not to read
`CHECKS.md`, any fact check or any earlier reader. It was asked whether B4 and B5 could be built as written, and if
not, why not. Its report, as it gave it:

---

**Verdicts**
- **B4:** Buildable with small fixes.
- **B5:** Buildable with small fixes.

**Must-fix**

None. I found nothing that would stop a competent builder or lead them to build the wrong thing. The specification
and the code together are enough to write `Bound`, `key`, `earlier`, `bind`, the new `on_drop` and `on_discard`, and
the two deletions. I walked every case you listed against today's code: a torch in the pack, a loose thing in hand, a
key item only, nothing, more asked than held, gear with the salvage perk, a marked thing, and each kind of discard.
Each one matches today or is named in 6.3, apart from the two notes in should-fix 4 and 5.

**Should-fix**

1. **B4, 5.2, last row ("In a line of two steps, step 2 binds against the pack as step 1 left it").** In B4 no handler
   calls `bind` or `move`, so this cannot be played as a line. The builder has to stage it by hand: open an operation,
   call `holding.move`, commit, then call `bind`. There is also a trap. `ws.operation` is not an actor-bound entry
   (`scenes/world.py:1725`; compare `turn` at `:2644`). So `op.actor` is `who()` (`engine/operation.py:174`), and that
   is "" when no actor is bound (`engine/actor.py:453-458`). `earlier` then filters out every operation, and "handed
   on" never fires in such a test.
   - Fix: say "stage with `actor.bind(actor.actor_of(ws))` around `ws.operation`, or play through `ws.turn`". Or move
     the row to B5.
2. **B5, 6.4, the `line_patterns_648_test` line.** Every `RAISED` entry must match `[fc]\d{3}: `
   (`tools/sim/line_patterns_648_test.py:228`). The specification gives no feature number for B5.
   - Fix: give the id to write.
3. **B5, 6.5, first row ("Each step of 6.1 but the second, played before and after").** Today's code is deleted in the
   same build, so "before" cannot be run afterwards.
   - Fix: say the expected stores and words are recorded from today's code before the edit, then asserted after.
   - Also, no row anywhere covers the `_material_object` path, which 6.2 changes. Add one.
4. **B5, 6.3, row 14, and the claim "The marked thing is in hand".** That is not guaranteed. `physical_step` marks any
   anchored "object" (`scenes/material_declaration.py:213-219`), including one lying here. Today, if the pack has no
   match and a key item loosely matches the name, the player is refused with the key-item line
   (`scenes/inventory_actions.py:452`). Otherwise nothing is said (`:441-444`). After the build, nothing is said
   either way.
   - Fix: reword the row.
5. **B5, 6.3, "When the passage cannot be written the page reads as it does today".** This is true for a pack drop but
   not for setting down a thing in hand.
   - Today that `left` row has facts and is not shown (`scenes/inventory_actions.py:447`), so the stand-in makes a
     line from it.
   - After, the page shows "Left lying here: X." and then "You manage it."
   - Fix: name this difference.
6. **B5, raises where today drops.** `take_lots` raises whenever an exact take refuses. Besides duplicate ids (named in
   4.3), `plan_lot_move` also refuses in two other cases (`engine/inventory.py:294,300-301`):
   - a good no longer in `GOODS`;
   - a non-stacking item whose quantity is not 1.
   Today's `take_item` drops both (`:352-354`). Fix: name them, or have the mover say "gone" for them.
7. **B5, 6.5, behaviour no row pins:**
   - more asked than held (`status` "part", and what the narration says);
   - gear asked for with a count above one;
   - the strict whole-line matching ("I drop my sword" is refused) once 10.6 is ruled.
8. **B4, 5 (comment on `earlier`).** `ws.line_ops` also holds the world's own operations (`scenes/world.py:1852`, which
   appends whether or not `world` is set). It is reset by every input, commands included (`:1453`), not only by a
   typed line. Those world operations carry the same `actor` as the player's steps. So once any world operation calls
   `move`, "handed on" could bind to the world's move.
   - Fix: say this, or filter `earlier` to `action:` operations.

**Design concerns**

- **In B5, the parts of `bind` that read the line's earlier moves never fire in play.**
  - The only moved kind is `drop`, which credits only "ground" and "lying".
  - `drop` and `discard` bind among hand, pack and key.
  - So `just` and "handed on" are dead in play until `pick_up` (or another move into the pack or hand) is moved. Until
    then they are tested only on transfers made by hand.
- **`before[-1]` is the newest move anywhere in the line, not the step just before.** "Pick up the torch, look around,
  then drop it" still hands on the torch. That is probably intended, but it is unstated.
- **Only the last `Transfer` counts.** A future step that makes several Transfers hands on only its last.
- **`also` is ignored by `on_drop`.** This is consistent with "takes the first" today, but a tie between hand and key
  or hand and pack now resolves by the order of the stores.
- **Fixed by checking:** `Operation.actor` exists (`engine/operation.py:45`). `intent_fields_646_test` still passes,
  because `on_discard` passes `intent` positionally and `chosen` is keyword-only. `actions.problems` checks no
  signatures. `acting_character_630_test` is unaffected, because `bind` reads `line_ops`, not the player, place or
  acting id. `refuse_key` stays, used by `store` and `sell` (`scenes/inventory_actions.py:1086,1417`). No kept
  recording holds a drop.

**Questions for the owner**

1. 10.6: strict or loose matching of a whole typed line when the reader names nothing? It changes `bind` and the
   tests in 6.5.
2. Which feature id goes on the `RAISED` line?
3. Should `earlier` count only the player's own `action:` steps, or every operation of the line?
4. Since "handed on" cannot fire until `pick_up` is moved, should that part of B4 land with `pick_up` instead?
5. Is today's behaviour for unknown goods and for non-stacking items with a quantity other than 1 a case to keep
   (drop them) or a fault (raise)?

**What I did not check**

- Sections 3 and 4 in full. I read only what B5 calls: `result`, `move`, `take_lots`, `merged`, `save` and `in_save`.
- `S_OUT.md` and `S_MOVE.md`.
- The stand-in and recovery code (`stood_standin`, `recover_unshown`).
- Whether `line_census` actually follows `text` into `holding.words`, and so whether the counts for
  `scenes/inventory_actions.py` and `engine/holding.py` move as 6.4 says.
- The finder census numbers.
- Every test that plays a drop or a discard. I read only `objects_592_test` and the discard calls in
  `questions_460_test`; their drop and discard calls look compatible with the new handlers.

I ran nothing.
