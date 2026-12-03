# R_B3B5: the blind build reader of builds B3 and B5

An Opus reader who had seen nothing of the project. It was given doc 72b as frozen after `FC_C` (sha256
`eace219d...`), `FACTS.md`, doc 72a's section 3, the fence text kept in doc 72 and the code; it was told not to read
`CHECKS.md` or any fact check. It was asked whether B3 and B5 could be built as written, and if not, why not. Its
report, as it gave it:

---

**Verdict.** B3: buildable with small fixes. B5: buildable with small fixes.

**Must-fix**

1. **B5, 6.5, row "`on_drop` reached by a typed line and by a pane's command gives the same result".** Nothing in the
   code lets a pane reach `drop`. The only pane action `command_input` handles is `mark_quarry`; everything else is
   refused (scenes/world.py:1591-1595). The web pane tells the player to type it ("say 'drop' to set one down",
   ui/gui/web/app.js:813). A builder cannot write this row. Fix: name the second way in (for example the trial path's
   `_material_object` step, or `on_discard` handing on to `drop`), or delete the row.

**Should-fix**

1. **B5, 6.4 leaves out two count tests that will fail.**
   - `actor_632_test` requires the count of `self.player` in scenes/ to equal `LEFT["scenes"] = 792` exactly
     (tools/sim/actor_632_test.py:214-218). Today's `on_drop` and `drop_object` read `self.player`, and the new code
     does not (scenes/inventory_actions.py:445, 466, 471), so the count drops and the test fails until the number is
     lowered.
   - The fence's `THING_EXEMPT` (built in B3, keyed by file and function) will hold `on_drop` and `drop_object`. Once
     B5 deletes or empties them, `thing_exempt_missing()` is no longer empty.
   - Fix: add both to 6.4.
2. **B3, 4.4: "assert no other lot changed" can be false on correct code.** `leave_on_ground` and `take_from_ground`
   remove expired ground entries (engine/inventory.py:416, 421). `objects.drop` runs `trim`, which can delete other
   loose things, and `displace`, which can save other entities (engine/objects.py:261, 272, 320-329). Fix: say the
   cases start fresh (nothing near expiry, the place under its cap), or leave expiry, trim and displacement out of
   the assert.
3. **B3, 4.3: "A drop of more than is held ... says so" is not what B5 builds.** The new `on_drop` never reads `t.why`
   or `t.status`. The player sees only the label "torch x3", which is also what they see today
   (engine/inventory.py:364). Fix: either drop the claim or add a line in `on_drop`. Related: "drop 2 longswords" with
   two held gives `why="short"`, because `like` never reaches a second piece of gear (stack size 1,
   engine/inventory.py:185, 242). The comment "fewer were held" is then false.
4. **B5, 6.3 leaves out three differences.**
   - When the reader gives no item, `bind` sets `whole_words = not named`. So "I drop my sword" drops the longsword
     today and is refused after. Doc 72a, 3.1 and 9.3 left this choice to the owner.
   - When the `_material_object` thing is not carried, today `drop_object` returns False and `on_drop` returns without
     a word (scenes/inventory_actions.py:454-456). After, the player is told "You aren't carrying that."
   - In a later step of a line, "Salvaged:" still waits behind the passage while "Left here" now goes ahead of it,
     because `salvage` calls `console.ledger` directly (scenes/passive_hooks.py:291).
5. **B3, 4.1 does not give all the line texts.** It defers to doc 72 appendix A. In this document only "Left lying
   here: <name>." (6.3) and "Now in the pack: ..." (trace step 9) can be found; `result_carried` cannot. Quote all
   four keys with their placeholders.
6. **B3, 4.2: a pair with no branch crashes.** A pair in moves.yaml with no branch in `move` leaves `t` unbound and
   raises `UnboundLocalError`. Add a final `else: raise ValueError`.
7. **B3, (lying, pack) branch: the order is reversed from today, with a risk.** The pack is changed (`inventory.add`)
   before `objects.change`. Today `take_object` changes the object first (scenes/inventory_actions.py:412-413).
   `change` can raise (engine/objects.py:280-281). For every state `objects.here` lists, the move to "gone" is allowed
   (data/rules/lifecycles.yaml:80-83), so it does not raise today. But a raise there would leave the pack changed in
   memory with an error raised. Do the change first, or say that a rollback covers it.

**Design concerns**

- **Walking `move` against today's helpers.**
  - `take_lots` with `exact=True` debits the chosen lot first and then lots in pack order. Units are conserved, and
    `merged` gives the id the ground holds.
  - `(ground, pack)` takes only what was credited off the ground, under the entry's own id.
  - `save` goes through `character_rows`, which binds the row (storage/campaign.py:661-674). `save_player` then writes
    `active_player_slot` (737-740), so a renamed first character's row is the one written.
  - I found no wrong debit, no lost unit and no unsaved change on the five branches.
- **Duplicate ids.** `take_item(exact=True)` goes through `plan_lot_move`, which refuses if any two lots in the pack
  share an id (engine/inventory.py:289-291). A save holding duplicate ids would therefore make every drop answer
  "gone", which the player reads as "You aren't carrying that." The ground can hold duplicate ids, from today's
  partial drops (FACTS 1, row 4). `reach`, `lying` and `take_from_ground` all take the first such entry, consistently.
- **The 4.3 claim about `acting_character_630_test` is misleading.** The test catches only `.player`, `.place` and
  `.acting` (tools/sim/player_reads.py:25-28). It would not catch `ws.pack_slots()`. The guard is the new 4.5 row that
  reads `move`'s source; keep it.
- **Walking the new `on_drop` and `on_discard`.**
  - Torch in the pack: dropped correctly.
  - Loose thing in hand: set down, with a new line.
  - Key item only: refused in today's words.
  - Nothing: refused in today's words.
  - More asked than held: drops what is held, but nothing tells the player (should-fix 3).
  - Gear with the salvage perk: correct. The place is saved before the perk runs, so 6.3 row 10's fix holds
    (passive_hooks.py:285-291 against inventory_actions.py:466-471).
- **As a base for the other kinds.**
  - `move` has no recipient or slot parameter, so `give` (whose possessions), `equip` (which slot, and a swap) and
    `sell` (coin, which `Transfer` does not model) need its signature reshaped.
  - `room` is named for the pack. `store` needs the box's capacity, and `stash_cap` reads `self.player`
    (inventory_actions.py:95), the same problem as `pack_slots`. Make `room` "the destination's capacity".
  - `save` writes the actor's row only. A gift needs the NPC or a second character saved in the same move.
  - Each pair is a hand-written branch, and moves.yaml only holds the line keys. The table will look complete while
    the code is not.
  - The `say` texts hard-code "the player". With several players, the narrator would need the character's name.

**Questions for the owner**

1. When the reader names no item, should a whole line match whole words only? This decides whether "I drop my sword"
   works (doc 72a 9.3, settled silently by 72b's `bind`).
2. Which feature number goes on the `RAISED` line in `line_patterns_648_test`? It must match `[fc]\d{3}:` (line 228).
3. Should a drop of more than is held say so in a line?
4. For the pane-command test, which second way in do you mean?
5. Should a marked thing that is no longer carried be refused, or stay silent as today?

**What I did not check**

- B2's held-output change and the five readers it edits, and the six B5 test rows that depend on them.
- Doc 72 appendix A.
- The claims taken from the surveys S_OUT and S_MOVE (6.3 rows 11-12: the reader's recent turns and the narrator's
  prompts).
- `ws.line_ops`.
- The census and `line_patterns` numbers.
- Whether real saves hold packs with duplicate ids.
- The full list of tests that play a drop.
- I ran nothing.
