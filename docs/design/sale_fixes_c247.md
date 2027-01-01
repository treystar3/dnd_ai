# Two sale fixes found by investigation c247: notes for the session that plans and builds them

**Status: notes, not a plan and not approved.** Written 2026-12-06 on claude/trial-62 from Codex investigation c247
("Debug Meravia action mismatches"). The owner decided on 2026-12-06: "both fixes should be notated and a separate
session will plan and fix them." Nothing here is built. The planning session writes the plan, the owner approves it,
then the build follows CLAUDE.md.

Marks: `[read]` read in the file named beside it, `[measured]` counted in saved results, `[mine]` my judgment,
`[owner]` the owner's words or ruling, `[open]` a question for the owner.

## Where the evidence is

All untracked. Since 2027-01-01 in C:/Users/tstil/Projects/meravia-evidence/2026-12-06_outcomes_c247, at the same paths as in the
c247 worktree they came from (branch codex/meravia-outcomes at 61b06eb, since deleted with that worktree).

| File (under docs/measure/outcomes_c247/ unless named) | What it holds |
|---|---|
| REPORT.md | The decision and the button results |
| EVIDENCE.md | Code traces of the button and of six typed sales |
| LOG.md | Every hypothesis tried, the commands to repeat them, the RunPod accounting |
| results.txt | All counts, recounted from the raw files |
| final.diff | The prototype of both fixes together (SHA-256 715cd255...9bf96bf) |
| review/verdict-v4.txt | An independent reviewer's attacks on the prototype |
| browser-base.json, browser-v4.json, delayed-*.json | The real shop in Edge, before and after |
| tools/sim/sale_scope_c247_test.py (worktree root) | A regression test: red before, green after |
| tools/sim/sale_plan_c247_test.py (worktree root) | A typed-sale diagnostic, red on purpose; not part of these fixes |

## Fix 1: a Sell click sells exactly the row that was clicked

**What the player sees today** `[read: browser-base.json]`. A character buys 12 bandages one click at a time. The pack
holds two stacks, so the shop shows two rows: "bandage x10, 60 copper" and "bandage x2, 12 copper". The player clicks
Sell beside the x2 row. The game sells all 12 for 72 copper. The receipt says so truthfully. No model is called.

**Why** `[read: c247 worktree at 61b06eb]`:

```text
shop_data()                       scenes/shop_actions.py ~466   one row per item uid, with that uid's own quantity and price
the Sell button                   ui/gui/web/app.js ~231        sends "#shopsell <buyer id> <uid>"; no count, no price
shop_click()                      scenes/shop_actions.py ~524   count = inv.stacked_count(mine, item)   # every matching stack
settle_sale() -> inv.take_item()  engine/inventory.py ~250      takes from the FIRST compatible stack in pack order
finish_sale()                     scenes/shop_actions.py ~426   recomputes the price from what was taken, pays, records
```

**The fix, in words.** The click's count is the clicked row's own quantity; only that uid leaves the pack; the price
paid is the price the row showed.

```text
on "#shopsell <buyer> <uid>":
    item  = the pack item whose uid is <uid>                  # the row the player clicked
    count = item.quantity                                     # not stacked_count
    settle_sale(acting, item.uid, count, buyer)               # the existing f822 buyer and count checks, unchanged
    inside settle_sale, for a pane sale:
        withdraw exactly [item]                               # not take_item from the first stack
        pay sell_total(item, buyer)                           # the row's own price
```

**What c247 measured** `[measured: LOG.md, results.txt]`: the right count alone, 5 of 9 current rows exact (another
stack was still emptied); taking the clicked lot first alone, 3 of 9; both together, 9 of 9. Typed sales keep their
own count path, which still spans stacks on purpose.

## Fix 2: a stale Sell click is refused

**What can happen today** `[measured: delayed-base.json, review/verdict-v4.txt]`. The row the player clicked may no
longer be the row the game holds: a delayed request, a second window, a purchase merged into a quoted stack, or (with
multiplayer) another player's act. In c247's delayed test the player clicked a row for 2 while a 13th bandage was
bought in another window; the game sold all 13 for 78. In the reviewer's test a bandage bought after a quote of 8
merged into that stack; the old click sold 9.

**The fix as prototyped** `[read: final.diff]`:

```text
shop_data():  each sell row also carries terms = sha256(acting id, buyer id, the buyer's name as the actor knows it,
              the item's full record, the price)
the button:   "#shopsell <buyer> <uid> <terms>"
settle_sale(..., terms):  after the existing checks and just before anything leaves the pack, recompute terms;
              if the seller is not the acting character, or the item, count, buyer, acquaintance or terms differ:
                  refuse, change nothing; the player reads "That is no longer on offer." and the pane redraws
              else withdraw the item and pay the checked price once
ui/console.py: "terms" is registered as a shop handle the page sends back (f848)
```

**What c247 measured** `[measured: REPORT.md, results.txt]`, both fixes together: current offers exact 9/9 and 8/8 on
independent cases; changed offers left alone 3/3 and 4/4; unwanted sales 0 of 24 (17 of 24 today); no current offer
refused; the suite 661/661 on an isolated copy with two fixture payloads updated and no golden changed; 26 repeated
attacks by an independent reviewer all held.

**Questions for the owner before planning fix 2** `[open]`:

1. A change in the player's favour (a better price) also refuses the click and redraws the pane. Accept that, or
   refuse only changes against the player?
2. The terms include the buyer's name as the actor knows it, so learning a name between showing and clicking forces
   a redraw. Keep, or drop the name from the terms?
3. Old pages and recorded three-word "#shopsell" commands stop working. The owner ruled on 2026-12-01 that early
   development needs no compatibility with old saves `[owner]`; does that cover old pages too?
4. A hash of the terms is not a quote history: identical terms can become valid again. Enough, or should the engine
   hold an offer id instead? `[mine]` The hash is enough for single play and a first party.

## Rules for the session `[mine, from CLAUDE.md and the owner's standing rules]`

- Two features, one clause each: fix 1 first, then fix 2. Each with its own test in tools/sim (c247's
  sale_scope_c247_test.py shows the shape) and its own commit subject `fNNN: <what> (pillar N)`.
- Plan first: fix 2 touches three modules (scenes/shop_actions.py, ui/gui/web/app.js, ui/console.py), and both touch
  settle_sale, which runs inside the turn's operation. Wait for the owner's approval. complex-builder builds;
  goals-reviewer reviews before any commit.
- `[open]` Which line: play/faults (where c247 built it, at 61b06eb) or the trial branch (c247 also measured it there:
  9/9). The owner has not ruled which line engine fixes branch from; ask first.
- Work in a fresh worktree. The main folder holds about 50 uncommitted changes that are not this work; leave them.
- New code takes the acting character's id (self.acting), as the prototype does: doc 45, multiplayer.
- Commit only with the owner's yes. Never push or merge.
- Do not copy final.diff blindly: it is a prototype. In particular `said` and the lot path in settle_sale changed
  together; check the lot case (f822 "one sale" of several pieces) with its own test.

## Also found, not part of these two fixes

Each needs the owner's ruling before any work; most overlap the reading work Codex owns and doc 72.
`[read: EVIDENCE.md; measured live on a rented RTX 4090, constructed scenes]`

| Fault | Where it starts | What the player got |
|---|---|---|
| A repair overwrote a correct reading | scenes/listening.py ~35, grounded_item | "The healing draught stays with me. Sell the rest": the draught was sold |
| The three-step cap drops requested acts | llm/contracts.py ~673 | "Sell everything except the bandage": two goods never offered |
| A minimum price cannot be carried | inventory_actions.py ~1169; ActionIntent has no limit | "only for at least 50 copper" sold for 5 |
| The narrator is not told the amount | scenes/world.py ~3439, engine/ledger.py ~123 | 38 copper narrated as "three silver" |
| A buyer is briefed with selling prices only | the speaker brief | asked what she would pay, the tinker asked the player for 2 |
| Pack slot numbers do not reach the reader | engine/inventory.py ~234 | "sell #4" refused as a missing item |
