# 75. Two fixes to the shop's Sell button: f872 and f873

**Status: approved by the owner on 2026-12-06; built: f872. f873 and f874 are approved and follow.** Written 2026-12-06 from Codex
investigation c247 and the notes `C:/Users/tstil/Projects/dnd_ai-trial-62/docs/design/sale_fixes_c247.md` (untracked, in the
claude/trial-62 worktree; not in git). Branch
`claude/sale-fixes`, from `b69da3c` (claude/trial-62), in the worktree `C:/Users/tstil/Projects/dnd_ai-sale-fixes`.

Marks: `[read]` read in the code or file named, `[measured]` counted in saved results, `[mine]` my judgment, `[owner]` the
owner's words or ruling.

**Checked before it went to the owner.** A survey and fact check (plan-reader, Sonnet) found no false claim in the first
draft and named the fences below. A plan review (goals-reviewer, Opus) approved it with changes; this draft makes all of
them: the rule 8 test fails only for the right reason, the pricing functions are named under rule 2, the terms are a named
pair, `finish_sale` is no longer touched, f872 is one branch, the rule 1 claim and the `finish_sale` follow-up are corrected,
c247's three cases whose outcome changes are listed, and the stale Buy click is put to the owner.

## The owner's answers, 2026-12-06 `[owner]`

| Question | Answer |
|---|---|
| Which line | The trial branch |
| A better price for the player since the row was drawn | Refuse any change |
| The buyer's name as known, in the check | Drop the name |
| Old pages and three-word `#shopsell` commands | Refuse them |
| A terms check, or an engine-held offer id | Terms are enough |
| This plan (f872, f873) | Approve |
| What a Sell click carries | Count and price (not the fingerprint) |
| The stale Buy click | Add f874 after f873 |
| Commits | Both (now three), then commit: each feature's diff kept apart so the commits stay separate |
| The f874 section | Approve |
| Old four-word Buy commands | Refuse them |

## What happens today, on the trial branch `[read: b69da3c]`

```text
shop_data()        scenes/shop_actions.py:616   one Sell row per pack item (uid): its own qty and its own total
the Sell button    ui/gui/web/app.js:235        sends "#shopsell <buyer id> <uid>": no count, no price
shop_click()       scenes/shop_actions.py:733   count = inv.stacked_count(mine, item): every stack that stacks with it
settle_sale()      scenes/shop_actions.py:496   held = stacked_count; 518: inv.take_item(pack, item, count) walks the
                                                stacks in pack order, so the first stack empties first
finish_sale()      scenes/shop_actions.py:530   prices what was taken, pays the acting character, records the sale
```

So with "bandage x10" and "bandage x2" in the pack, a click on the x2 row sells all 12 `[measured: c247 browser-base.json,
on play/faults; c247 reports 4/12 exact on the trial branch before its patch, not rechecked here]`. Bandages stack to 10, so
twelve added one at a time make exactly those two stacks `[read]`. A click on a piece of gear is already exact today: the
count is 1 and the lot's first piece is the one clicked `[read: shop_actions.py:495, 510]`.

The engine already has a way to take one exact lot and no other: `inv.take_item(bag, item, count, exact=True)`, which goes
through `move_lots(..., eligible_uids={item.uid})` (c169, engine/inventory.py:320 and 347) `[read]`. For a whole lot it returns
the lot itself; for part of one, a copy under a new uid; for more than the lot holds, None. It handles a single piece of gear
too. Four handlers use it today (inventory_actions.py:316, spell_actions.py:119, folio_seal.py:259, shared_support.py:328).
Fix 1 uses it; it adds no new way to take goods.

## f872: a Sell click sells exactly the row clicked (pillar 1)

**The class it covers.** Every sale from a shop row, of a stack or a piece, whatever the pack order and however many stacks
of the same thing the pack holds. A typed sale ("sell twelve bandages") keeps its own path, which spans stacks on purpose.

**Whose `[doc 45 rule 1]`.** The goods and the coin are the selling character's, by id (`seller_id`, which the pane sets to
`self.acting`). The rows are built from `self.pack`, which is `self.player`'s inventory, and priced by `sell_rate`, which reads
`self.player.character` `[read: inventory_actions.py:58, shop_actions.py:156 to 162, 611]`; `self.player` is the record that
`player_of(self.acting)` returns `[read: world.py:230 to 235]`. Nothing new is stored.

```text
scenes/shop_actions.py

settle_sale(seller_id, what, count, buyer_id="", text="", quiet=False, *, exact=False):
    # (f872) exact: the sale is of the one lot whose uid is `what`, as a shop row shows it; nothing else is taken
    if exact and seller_id != self.acting:
        raise ValueError("an exact sale is the acting character's: finish_sale and sell_rate pay and price that one")
    me = player_of(seller_id); pack = its inventory
    item = the pack item whose uid is `what`; with exact, no name lookup (inv.find) after it
    ... every f822 check as today: the buyer, the ask ...
    lot = None if exact else ([item] + every alike piece if item does not stack else None)     # f822's lot, typed sales only
    held = len(lot) if lot else (item.quantity if exact else inv.stacked_count(pack, item))
    ... the short check and the ask, as today ...
    if lot:      the pieces leave as today (typed gear: pieces = lot[:count], one sale, `said` as today)
    else:        sold = inv.take_item(pack, item, count, exact=exact)     # exact: c169's move_lots, this lot only
                 the f822 RuntimeError if less was taken, as today
    finish_sale(sold, buyer, text, quiet, said)                           # unchanged

shop_click, "#shopsell <buyer id> <uid>":
    item = the acting character's pack item with that uid
    settle_sale(self.acting, item.uid, item.quantity, buyer.id, quiet=True, exact=True)
    # was: count = inv.stacked_count(mine, item), no exact
```

The price paid is `sell_total(sold, buyer)` in finish_sale as today; `sold` is now that one lot, so it is the row's own price
when nothing has changed since the row was drawn. Binding the click to the price the row showed is f873.

**Not changed.** Typed sales (`exact` False): the stack path still spans stacks, and gear still sells as a lot of alike
pieces (f822's "one sale" of several pieces, with `said` as "three iron chain shirts"). engine/inventory.py, `finish_sale`,
`shop_data` and the page are not touched. No new `pack.remove` in `settle_sale` (reagent_stack_740 pins the one there).

**Two lots under one uid.** If a pack ever held two lots with the same uid (any two, not only the clicked one: c169's
`plan_lot_move` checks every uid in the pack; it also refuses a piece of gear whose quantity is not 1), c169 refuses the exact take and f822's existing RuntimeError undoes the step
(logged in logs/crash.log), so nothing moves. It cannot arise through the ways goods enter a pack:
`inv.add` gives every new stack a new uid (inventory.py:223) and `move_lots` mints a fresh one for a part (inventory.py:333)
`[read]`. Not tested: it is a state the game does not make.

**One player `[doc 45 rules 2 and 8]`.** `finish_sale` takes no character id: it pays `player_of(self.acting)` and saves
`self.player` `[read: shop_actions.py:538, 540]`. `sell_total` and `sell_rate` take none either and read `self.player`'s
character, barter and abilities `[read: shop_actions.py:156 to 166]`. f872 changes what `settle_sale` takes from the seller's
pack, so it owes rule 8's case. It takes rule 2's first way: the new exact path refuses any seller but the acting one, with
its own message, before `player_of` is asked. The commit's checklist line 8 names `finish_sale`, `sell_total` and `sell_rate`.
A scene acting *as* a second character (c178; market_customer_c131_test.py does it) is served: there the seller is the acting
one. `[mine, corrected by the review]` Giving the sale a seller's id all the way through is not small: `sell_rate`,
`barter_pct`, `use_barter`, `has`, `salvage`, `known_work_sold`, the Traded event's place and `save_player(self.player)` all
read the one player. It belongs to the work that converts handlers (doc 45 rule 2), not here.

**Test, written first: `tools/sim/sale_row_872_test.py`.** Each sale reopens the save after the click and checks the saved
pack and purse equal what is in memory (as c247's sale_scope_c247_test.py does). Red today where marked.

| Case | Fault it catches | Expected |
|---|---|---|
| Bandages x10 then x2; click the x2 row (red today) | the count is every stack's | 2 sold for the row's total; the x10 kept, same uid and count |
| Bandages x2 then x10; click the x10 row (red today) | the same, other order | 10 sold; the x2 kept |
| Bandages x10 then x2; click the x10 row (red today) | the first stack is taken first | 10 sold; the x2 kept |
| Three stacks (10, 10, 3); click the middle row (red today) | a lot between two others | that 10 only |
| Raw hides in two stacks; click the second (red today) | another kind of stack (checklist 4) | that stack only |
| Gear: three alike shirts, click the middle row (pinned) | the exact branch on gear | that uid only; the other two kept |
| One stack only (pinned) | the plain case still works | the whole stack |
| Typed sale of 12 bandages over stacks of 10 and 2 (pinned) | exact leaking into typed sales | all 12 |
| f822's lot on its own: typed sale of 3 alike shirts; then 2 of 3 (pinned) | the lot path changed with the exact one | 3 pieces leave as one sale, one Traded event, the receipt says "three", paid for 3; then 2 leave and 1 stays |
| Second character (rule 8): `stood_beside(ws, "vessa")` with a pack and purse unlike the first's and a lot whose uid is only in vessa's pack; assert `ws.player_of("vessa")` is that record first; then `settle_sale("vessa", uid, qty, buyer, exact=True)` | an id taken and not handed on | ValueError carrying the guard's own message (not `player_of`'s); both packs, both purses and the save as they were |

**Fences the build must keep `[read: survey]`.** sale_settles_822_test's source checks (finish_sale called only in
settle_sale; one `purse.move` of kind "sale"; no take in other handlers; lines 436 to 443), reagent_stack_740 (one
`pack.remove` in settle_sale), actor_632 (no new `self.player`), acting_character_630.

**Files.** scenes/shop_actions.py, the new test. sale_settles_822_test.py and shop_click_test.py sell a single stack or piece
from the pane, which f872 leaves as it was `[read]`.

## f873: a stale Sell click is refused (pillar 1)

**The class it covers.** Every Sell click whose row no longer matches what the game holds when the sale would happen, for any
cause: a request that arrives late, a second window, a purchase merged into the shown stack, a price that moved (barter wears
off as minutes pass `[read: survey]`), and (with multiplayer) another character's act. The check runs inside `settle_sale`,
after the f822 checks and just before anything leaves the pack, so nothing that runs between the click and the sale can slip
past it.

**What the click carries.** The row's own count and price, as numbers the page already holds (`x.qty`, `x.total`; the page
does not show either as words `[read: survey, using page_words_848's own scan]`): `#shopsell <buyer id> <uid> <qty> <total>`.
With the buyer and the uid already in the command, that is the whole deal as the row showed it: who buys, which lot, how many,
for how much. Any difference refuses (the owner: refuse any change). The buyer's name is not in it (the owner: drop the name).

```text
ui/gui/web/app.js, renderShop:
    Sell button sends `#shopsell ${x.buyer} ${x.uid} ${x.qty} ${x.total}`

ui/console.py:
    HANDLES_OF["panel:shop"] gains "qty" and "total"      # (f873) sent back by the Sell button; page_words_848 holds it

scenes/shop_actions.py

class SaleTerms(NamedTuple):                              # (f873) what a seller agreed to: a shop row's count and price
    qty: int
    total: int

stale_offer(actor_id):                                    # (f873) a shop click whose offer is gone, said once
    refuse_for(actor_id, STALE_OFFER, needed_by_rest=False, shown=False, private=True)
    console.action_result(STALE_OFFER)                    # the two calls shop_click makes today (736, 737)
    # reads no self.acting, self.player or self.place (acting_character_630)

shop_click, "#shopsell":
    exactly five words, the last two whole numbers, the buyer present, the uid in the acting character's pack:
        settle_sale(self.acting, uid, item.quantity, buyer.id, quiet=True, exact=True, terms=SaleTerms(qty, total))
        done = True            # settle_sale says why itself when it refuses, once
    anything else (three words, letters for numbers, the buyer gone, the uid gone):
        stale_offer(self.acting)                          # "That is no longer on offer."
    the pane is redrawn, as today

settle_sale(..., *, exact=False, terms=None):
    # (f873) terms: a sale goes ahead on the count and price the seller agreed to, or not at all
    exact = exact or terms is not None
    ... the f872 guard, every f822 check, the f872 held ...
    just before anything leaves the pack:
        if terms is not None and (item.quantity != terms.qty or count != terms.qty
                                  or sell_total(item, buyer) != terms.total):
            stale_offer(seller_id)
            return False                                  # nothing has moved
    ... the f872 withdrawal ...
    if terms is not None and sell_total(sold, buyer) != terms.total:
        raise RuntimeError("a sale's price moved as it settled")     # like f822's check: not reachable, the step is undone
    finish_sale(sold, buyer, text, quiet, said)                      # unchanged: it pays sell_total(sold, buyer)
```

`SaleTerms` is the Sell twin of the Buy side's existing `displayed_price` check (shop_actions.py:231, 273 to 277), which only
c131's switched-off offers feed today. The two Buy sites that already say STALE_OFFER (275, 404) are left as they are: one
speaks only under c131's switch, the other shows the line when not quiet, and changing them is a Buy matter.

**Two departures from c247's final.diff `[read: final.diff]`, both `[mine]`; approve or overrule:**

1. *Plain terms, not a fingerprint.* The prototype sends a SHA-256 of (acting id, buyer id, the buyer's name as known, the
   item's whole record, the price) and pays the checked price through a new `quoted` argument to `finish_sale`. I propose the
   count and the price as numbers, and `finish_sale` untouched. They are what the row shows and what "any change" was asked
   about; the command reads plainly in a log; a field of the item the row does not show and the price does not feel no longer
   refuses a click. Three of the c247 reviewer's cases (review/holdout.py) change outcome under plain terms:

   | c247 case | What it does | Fingerprint | Plain terms |
   |---|---|---|---|
   | `same_price_replacement` (line 56) | another item put in the pack under the clicked uid, same count and price | refused | sells |
   | `buyer_unmet` (59) | the buyer's "met" set back to False | refused | sells |
   | `swap_twin_uid` (64) | a hand-edited command naming the other of two equal stacks | refused | sells that stack |

   None can be reached by a stale click `[read: review]`: a new lot gets a new uid (inventory.py:223, 333), "met" is only ever
   set True (engine/regard.py:55), and the third is a command typed by hand, which the owner's rule of 2026-12-01 says not to
   guard against. If you would rather keep the fingerprint, I keep it, with the name taken out.
2. *One refusal line, not two.* In the prototype `done = settle_sale(...)`, so a click refused by an f822 check (the buyer does
   not buy that kind) prints that reason and then "That is no longer on offer." as well. Here every path where `settle_sale`
   returns False has already said why, once `[read: review, shop_actions.py:451, 474 to 488, 499, 504]`.

Also dropped from the prototype's check, as already held: the buyer-id recheck (f822 makes the buyer the one named:
`settle_target` returns the exact id, world.py:4080) and the "met" check (above).

**Whose.** As f872. The terms are the acting character's view (the row), compared against that character's pack at the moment
of sale. Nothing is stored: no offer id, no quote history (the owner: terms are enough). Rule 6's debt, for the commit's
checklist line 8: `shop_data` builds the rows from `self.pack` and `self.player`, and f873 makes its numbers binding.

**Test, written first: `tools/sim/stale_sale_873_test.py`.** Every refusal checks: the stale line said exactly once, the pack
and purse unchanged, no sale in the ledger, and the pane redrawn. Every sale checks the paid amount equals the row's total and
the saved state after reopening. "Red" means it fails on the tree with f872 built and f873 not.

| Case | Fault it catches | Expected |
|---|---|---|
| The current row, five-word command, for each kind of row: a goods stack, a raw stack, a piece of gear, a legendary piece (pinned) | a current offer refused (c247: 0/17) | each sells its exact lot at the row's price |
| A bandage merged into the shown stack after drawing; then a click on the redrawn row (red) | a grown stack sold whole (c247's reviewer's case) | refused; then the new count sells |
| The shown stack lost one after drawing (red) | a shrunk stack sold short | refused |
| The price rose after drawing, better for the player (red) | the owner's "any change" | refused |
| The price fell (red) | a worse price paid | refused |
| The buyer's name learned after drawing, id the same (pinned) | the owner's "drop the name" | sells |
| A three-word `#shopsell` (red) | the owner's "refuse old commands" | refused |
| Letters for numbers; six words (red) | a malformed command treated as current | refused |
| A buyer who does not buy that kind (pinned) | the prototype's double line | the f822 line only, not the stale line too |
| The buyer gone from the scene (pinned) | a click naming no one present | refused |
| The same click twice (pinned) | one row sold twice | the second refused; the lot is gone |
| A second window: a purchase between drawing and clicking that forms a new stack (pinned) | the new stack swept in | the shown lot sells alone; the new stack kept |
| Typed sales: 12 bandages over two stacks; f822's lot of 3 shirts (pinned) | terms leaking into typed sales | as before |
| Second character (rule 8): as f872's case, with `terms=` | as f872 | the guard's ValueError; nothing moved |

**Tests that change.** Four tests send the three-word command and change to the five-word one, their assertions unchanged
`[read: survey]`: sale_settles_822_test.py (lines 386, 389, 393), shop_click_test.py (83), market_customer_c131_test.py (95),
market_refresh_c131_test.py (72). shop_click_test.py:93 sends `#shopsell nobody nothing`, which stays refused. page_words_848
must pass with the two new handles (not `total_short` or `total_text`, which the page shows). Fences as f872, plus
acting_character_630 on `stale_offer(actor_id)`. No golden or data/ file holds a `#shopsell` or the pane's sell rows
`[read: survey]`, and the rows gain no field, so no golden should move `[mine; the suite confirms]`. No data/ change, so nothing
needs re-stamping.

**Files.** scenes/shop_actions.py, ui/gui/web/app.js, ui/console.py, the new test, the four tests above.

## f874: a stale Buy click is refused (pillar 1)

**Added at the owner's word, 2026-12-06 ("Add f874 after f873"), and approved the same day.**

**What happens today `[read: b69da3c]`.** With c131's switches off (data/rules/inventory.yaml:13, 14, the shipped state), the
Buy button sends `#shopbuy <ware|stock> <seller id> <key>` (app.js:223) and `buy_selection` takes those three words
(shop_actions.py:650 onward) with `displayed_price` left None. The ware path then quotes the price of the moment
(`buy_ware`, 253) and the stock path takes whatever the stock costs now (683). So a Buy row drawn at 12 copper whose price has
since moved buys at the new price. The check that would catch it already exists on both paths: `buy_ware` refuses a ware whose
price is not the displayed one (273 to 277), and the stock path buys only `if displayed_price in (None, current[2])` (683).
Only c131's switched-off offers feed it.

**The class it covers.** Every Buy click on a ware or a piece of stock whose price moved between drawing and clicking, for any
cause (barter, the town's prices, heat, a free room ending). With c131 on, its own offers keep doing this; nothing there changes.

```text
ui/gui/web/app.js, renderShop:
    Buy button sends w.buy_command || `#shopbuy ${w.kind} ${s.id} ${w.key} ${w.price}`      # the row's own price

ui/console.py:
    HANDLES_OF["panel:shop"] gains "price"               # (f874) sent back by the Buy button; the page shows price_short or
                                                          # price_text, never price, as words (to be confirmed by page_words_848)

scenes/shop_actions.py, buy_selection, the branch without c131's offers (today: elif len(parts) >= 4):
    exactly five words and the last a whole number:
        kind, seller_id, key = parts[1:4]; displayed_price = int(parts[4])      # (f874) the price the row showed
    anything else (an old four-word command, letters for a price):
        return False                                      # shop_click says "That is no longer on offer." (f873's stale_offer)
    the rest as today: the ware path's check in buy_ware (273 to 277), the stock path's (683); each refusal is said once
```

**Old four-word Buy commands** are refused, as for Sell `[owner, 2026-12-06]`.

**Whose.** `buy_selection(buyer, ...)` already refuses any buyer but the acting one (shop_actions.py:651). `buy_ware` and
`buy_stock_item` read `self.player`: unchanged, named in the commit's checklist line 8.

**Test, written first: `tools/sim/stale_buy_874_test.py`.** Each refusal checks the stale line said exactly once, the purse
and pack unchanged, and the pane redrawn; each purchase checks the price paid equals the row's.

| Case | Fault it catches | Expected |
|---|---|---|
| A current ware row and a current stock row, five words (pinned) | a current offer refused | each buys at the row's price |
| A free room row (price 0), five words (pinned) | the free room's announcement lost | bought free, announced as today |
| The ware's price moved after drawing (red) | a stale Buy paying the new price | refused |
| The stock piece's price moved after drawing (red) | the same, stock | refused |
| An old four-word command (red) | the owner's answer | refused |
| Letters for the price (red) | a malformed command treated as current | refused |
| `buy_selection("vessa", ...)` for a stood-beside character not acting (pinned) | rule 8 | False; nothing moved |
| c131 switched on: its offer command (pinned) | f874 leaking into c131's path | as today |

**Tests that change `[read: one search]`.** Tests that send a four-word `#shopbuy` with c131 off change to five words:
shop_click_test.py (42, 60, 69, 106, 110), handoff_view_c139_test.py (223), input_outcome_c138_test.py (289),
market_click_c131_test.py (85, and the fallback at 29), and the fallbacks in market_replay_c131_test.py (38),
purchase_pane_c182_test.py (59) and contested_purchase_c179_test.py (73), each only if it runs with c131 off. gui_test.py
(203, 204) checks only that a button is not echoed, and places_test.py (65) only that a fight locks the command: both may stay.
The builder's survey confirms the list before writing.

**Files.** scenes/shop_actions.py, ui/gui/web/app.js, ui/console.py, the new test, the tests above.

## How it is built

- Fix 1, then fix 2, each by `complex-builder` (both change `settle_sale`, which runs inside the turn's operation), each with
  its test written first and seen red for the right reason, `--changed` per feature, then `goals-reviewer` on the diff.
- The full suite on the branch before I ask you to commit. Nothing is pushed or merged.
- No model call is added (f470), no new player-visible line (both refusals use lines that exist), no data change.

## For the owner `[mine]`

- **The stale Buy click is the same fault.** With c131's switches off, a Buy click pays the price of the moment, not the one
  the row showed. The owner chose f874 (section above) on 2026-12-06.
- **Plain terms change three c247 cases** (table above). None is reachable by a stale click; c247's reviewer never attacked
  this version, and goals-reviewer reviewing the diff is not the same as an independent attack.
- `finish_sale` still pays the acting character whoever's goods are taken. Guarded here, not fixed.
- **A small Buy follow-up, found in f874's review `[read]`.** With `verify_purchase_authority` off, a stale ware click is
  refused through `console.action_result` alone (buy_ware, shop_actions.py:278 to 282) and writes no refused row in the turn's
  record, while a stale stock click goes through f873's `stale_offer` and writes one. The player sees the same line either way;
  the turn's record (and so `operation.stood` and the receipts) differs. Making buy_ware use `stale_offer` would also add a row
  under c131's bind-only setting, so it was left out of f874, which keeps buy_ware's check as it was.
- The six typed-sale faults c247 found (sale_fixes_c247.md, last table) are untouched.
- **For doc 76 (the deal card), found while building f873 `[read]`.** `settle_sale` called with `terms` but no buyer named,
  while several buyers are present, would ask who buys, and the stored question does not carry the terms or `exact`, so its
  answer would settle as a typed sale. A pane click always names a buyer, so no click reaches it today. A deal card that
  settles through `terms` must name its buyer, or the question must carry the terms.
