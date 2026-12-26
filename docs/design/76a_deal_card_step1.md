# 76a. The deal card, step 1: f875 to f879, f900 and f901

**Status: approved by the owner on 2026-12-06 ("Approve, build in order"), amended by A1 on 2026-12-07 (section 12); built: f875 to f879, f900 and f901.** Written 2026-12-06 on branch
`claude/sale-fixes` (the trial branch b69da3c plus f872 to f874, at 859fee7), worktree
`C:/Users/tstil/Projects/dnd_ai-sale-fixes`. It plans step 1 of the deal card (doc 76, untracked at
`C:/Users/tstil/Projects/dnd_ai-trial-62/docs/design/76_deal_card.md`).

Marks: `[read]` read in the code (file:line on 859fee7), `[measured]` counted in a run, `[mine]` my judgment, `[owner]`
the owner's words or ruling, `[open]` a question for the owner (section 9).

**How it was checked.** Four surveys and two fact checks (survey_76.md, survey_875.md, survey_876.md, survey_76a2.md,
factcheck_76a.md, factcheck_76a2.md, in the session's scratchpad), and two plan reviews by goals-reviewer, each of which
sent its draft back. Section 10 lists every finding of the second review and the second fact check and where this draft
answers it. The first review's findings were answered in the second draft and stay answered here.

**On approval, one docs commit before any build:** doc 76 (unchanged, so this plan and the GOALS row can cite it), this
plan, the GOALS.md:161 amendment the owner approved, and both documents' rows in docs/design/00_start_here.md.

## 0. What is decided

| Decision | Source |
|---|---|
| A deal card, which typed trade lines fill in; doc 76 section 9 ("Yes, all") | `[owner, doc 76]` |
| A typed sale settles at once only when simple; anything else waits on a card | `[owner, doc 76 9.1]` |
| "Simple" by engine signals: one sale step; the reader's item is the one the player named (no repair rewrote it, nothing dropped by the step cap); no money named in the line; the buyer certain | `[owner, 2026-12-06]` |
| Settle, Change and No deal in step 1 | `[owner, 2026-12-06]` |
| The narrator never hearing of a quiet click: fixed first, as its own feature | `[owner, 2026-12-06]` |
| Step 1 split into features, one clause each | `[owner, 2026-12-06]` |
| GOALS.md:161: "selling always quotes first, and the quote's line says so plainly" becomes "a typed sale settles at once only when it is simple (docs/design/76, 9.1); any other sale quotes first, on a card that says plainly what would be sold, to whom and for how much" | `[owner, 2026-12-06, "Amend as worded"]` |
| A waiting card is shown by a mark on the Shop button; the pane does not open by itself | `[owner, 2026-12-06]` |
| A card settles as one sale: priced once, paid once, one receipt | `[owner, 2026-12-06]` |
| Typed "deal" is narrated: the buyer answers in her own voice | `[owner, 2026-12-06]` |
| Carried facts go to the narrator and to anyone answering | `[owner, 2026-12-06]` |
| A card opening mid-line does not stop the line's later steps (a departure from doc 76 4.2: the engine cannot tell which later step depends on the sale) | `[owner, 2026-12-06]` |
| A card that lapses: the narrator is told (deals with people of the game); a game note for trades between players (step 6, not here) | `[owner, 2026-12-06]` |
| The words that close a card: "no deal", "never mind", "forget it"; no bare "no" | `[owner, 2026-12-06]` |
| No deal costs nothing; a card stands until the buyer leaves, their shift ends or the player leaves | `[owner, doc 76 9.3, 9.4]` |
| The words of section 8, and the settle words with their whole-line matching, as drafted | `[owner, 2026-12-06]` |
| Typed "no deal" is narrated too; the No deal button stays quiet | `[owner, 2026-12-06]` |
| "deal" with two cards standing asks which | `[owner, 2026-12-06]` |
| The coin check (f797) stays as it is for an earlier sale retold as new | `[owner, 2026-12-06]` |
| This plan, to be built in order | `[owner, 2026-12-06, "Approve, build in order"]` |

The features, in build order, every one built by `complex-builder` (each touches the turn, its record or its
operations) and reviewed by `goals-reviewer`:

| # | Feature, one clause | Pillar |
|---|---|---|
| f875 | A fact no passage told is told by the next one, once | 1 |
| f876 | A sale's checks are split from its settling (no change in behaviour) | 1 (the ground f877 and f878 stand on) |
| f877 | Several exact lots settle as one sale | 1, 6 |
| f878 | A typed sale that is not simple waits on a card | 1, 2 |
| f879 | Typed card words settle or close the card in a narrated turn | 2, 4 |
| f900 | A card lapses when its buyer, their shift or the player is gone | 1 |
| f901 | Change on the card | 6, 7 |

f878 and f879 go together: a phone has no buttons and settles by typing. f878 stays one clause `[mine]`: the card is
what "waits on a card" means; split off, a deal nobody can see or settle would be committed alone.

## 1. f875: a fact no passage told is told by the next one, once

**What happens today `[read; measured]`.** A pane click runs as its own operation (`command_input`, scenes/world.py:1578)
and never ends the turn's record: in the game only `turn()` calls `ledger.begin()` (2657) and `ledger.end()` (2745, 2809).
A sale's `received` row, carrying purse.move's `say` (engine/purse.py:164), waits untold until the next typed line's
`begin()` clears it (engine/ledger.py:49). The ledger's docstring promises "add() outside a turn still counts, and is told
with the next" (ledger.py:9). A probe on this tree: after a pane sale, the next narrated turn is not told; the buyer,
spoken to, is (from the journal, engine/truth.py:551 to 586).

**The class.** A fact the engine owes a passage that no passage told by the end of its input: every coin move (a row of
a purse flow kind with a `say`: the pane's Sell and Buy at shop_actions.py:563, 313, 419; a typed intercept that pays with
no passage, as the errand at scenes/quirk_actions.py:439; a card's Settle) and any row written with `carry=True` (f900's
lapse fact). Other untold rows stay as they are: a quiet refusal is not news for a later passage. The ledger's promise for
every other kind stays a named debt.

**The shape.** Carried facts never go back into the turn's rows. They live on the character's record; every request
builder reads them from there; the operation whose passage carried them records which, so only a passage that committed
counts as telling them. Nothing in the ledger, the coin checks, the stand-ins or the recorder changes.

**Whose `[doc 45 rules 1, 2, 3, 8]`.** A character's, on their saved record, by the row's `of`; every function takes the
character's id.

```text
storage/campaign.py, PlayerState:
    carried: list[dict] = Field(default_factory=list, exclude_if=lambda v: not v)
        # (f875) facts no passage told yet; excluded when empty, as PlaceState.chalk_doors is (campaign.py:66), so a
        # game without one saves as before and no golden's state hash moves
        # entry: {id, say, town, coin, visible_to}
        #   id: the row's operation id and its index in that operation (never a stream draw, so no dice move)
        #   town: the town the fact happened in (top_of, engine/mapview.py:39)   [mine: a town, not the exact place, so a walk
        #         across town after a pane sale does not drop it]
        #   coin {why, amount} for a coin row, else absent; visible_to as the row had it (c157), else absent

data/rules/purse.yaml:
    carried_kept: 8                # (f875) most entries a character holds; the oldest goes first
    earlier_header: "..."          # (f875) the narrator's block header (section 8)
    earlier_heard: "..."           # (f875) the header for a person answering (section 8)

engine/operation.py, Operation:
    earlier: list = field(default_factory=list)      # (f875) ids of carried entries this operation's passage carried

scenes/world.py:
    earlier_lines(who) -> [(id, say, visible_to)]:
        the entries of player_of(who).carried from the town that character stands in (engine/mapview.py:39 top_of)
    every narrator request (world.py 500 narrate_with, 526 opening_telling, 4566 place_passage_request,
    4623 to 4640 the trade outcome, scenes/combat_scene.py:1779 the aftermath):
        only when an operation is open (operation.current() is not None; mark_passage runs a telling directly when none
        is, world.py:2020 to 2023): lines = earlier_lines(acting); when any, a block "<earlier_header>" + their says,
        after the turn's own block and before "GAME EVENT" (narration_request in scenes/world_prompts.py gains
        `earlier=`; the fight's and the trade outcome's builders the same)
        the ids are recorded on the operation that SHOWS the passage, right after console.narrate shows it
        (world.py:506 narrate_with, 536 opening_telling, 4685 _narrate_now): operation.current().earlier += ids. Never
        where the request is built (opening_telling builds it when the fight begins, world.py:522 to 527, and shows it
        later in its own passage operation), and never when show_conflict or a failed draft shows a stand-in instead
        (world.py:489 to 491, 503 to 504, 4666, 4677): those leave the facts untold
        the trade outcome records them only when its draft is accepted (4637), never for the receipt fallback
    the person answering (world.py:5936, talk_request's own id at 5904): a block "<earlier_heard>" + the says of
        earlier_lines(that id) whose visible_to is absent or holds f"npc:{the person}" (as decided() filters), and not one
        whose row decided() already returns in this request; not recorded
    carry_plan(who) -> new carried list or None:      # (f875) reads only; called with an id
        me = player_of(who); town = the town that character stands in
        told = every id in op.earlier for op in line_ops                  # this input's committed operations only
        kept = [e for e in me.carried if e.id not in told and e.town == town]
        rows = the rows of this input's committed operations (row.op in line_ops' ids), read from ledger.this_turn()
               and ledger.last() (a typed line that reached ledger.end() has moved its rows there), of == who, with a
               say, not told, and (of a purse flow kind or carry=True)
        plan = (kept + [entry of each row])[-carried_kept:]
        return plan if plan != me.carried else None
    input(), after the body, on a normal exit of a typed input (a line or a command):
        plans = {who: carry_plan(who) for every `of` among this input's committed rows, and the acting character,
                 that player_of serves}                                   # several characters: each their own
        if any plan is not None:                                          # else no operation at all
            with operation("carry", world=True):
                for who, plan: player_of(who).carried = plan; store.save_player(player_of(who), who)
            only once that operation has committed: mark every row it carried told
                # so a later command, a stand-in or told() never tells it again. Marked after the commit, not inside the
                # operation: a typed line's rows are in ledger.last() by then, where a rollback's un-telling
                # (ledger.untell, rollback_op) does not reach, so a carry that rolled back must leave them unmarked
        # one place for every exit of a line (the early returns at 2735 and 2748 too) and every command; after
        # run_passages (1606) and say_remarks (1607, 2805), so what is untold then is truly untold. The operation opens
        # only when a record changes: an input with nothing to carry adds no operation, so no golden's operations move
        # (rerun.py:450 to 459 compares them; executor_463_test.py:47 reads line_ops' kinds) and f753's give-back of the
        # count (1468) is untouched
```

- **Once.** An entry leaves the record only in the operation that ends an input in which a committed passage told it. A
  passage that fails is rolled back with its operation, which never joins line_ops, so its entries stay. A rolled-back
  input reloads the record (give_back, world.py:2446).
- **Never as now.** The header tells the narrator the fact is past and settled. f797 (engine/purse.py:89 to 98) still
  sends back a passage that tells coin moving in an input where none moved; `[ran]` "The herbalist paid you three copper
  for the bandages." passes it and "You received three copper for the bandages earlier." does not. Whether f797 should
  yield when the request carried that coin is question 9.4.
- **Town.** An entry from a town the character has left is dropped at the next carry, untold `[mine]`.

**Test, written first: `tools/sim/carried_fact_875_test.py`** (a stub that records each request's text).

| Case | Fault it catches | Expected |
|---|---|---|
| A pane sale, then a typed "look" (red) | the click's sale never told | the request holds the sale once, under the earlier header, not under "WHAT THE GAME DID THIS TURN" |
| ...then another typed line (red) | told twice | not in the next request; the record's carried list empty |
| A pane Buy of a ware, and of stock, then a line (red) | the other quiet sites | each told once |
| A typed errand payment with no passage (the quirk intercept), then a line (red) | the class's typed case | told once by the next passage |
| Two clicks, then a board hire (a narrated command) (red) | a sale told twice, or as the hire's own | the hire's request holds each sale once, under the earlier header |
| Ten clicks (red) | the store grows | eight kept, the newest |
| The passage after a click fails (forced, as stale_sale_873 forces one) (red) | lost on a failed passage | still carried; told by the next passage |
| Reopen between the click and the line (red) | lost at a close | told after the reopen |
| A pane sale, a walk across town, then a line (red) | a fact dropped on a short walk | told once |
| The character walks to another town first (red) | an old sale told in another town | dropped, untold |
| A person answering in the next line (red) | the one-purse rule's second reader | the talk request holds the sale once, under the person's header |
| A line that moves no coin, its stub passage "You received three copper" (pinned) | f797 switched off by a carried fact | sent back, as today |
| A silent line (no passage) after a click (pinned) | a silent turn narrated for a carried fact | no passage asked; the fact stays carried |
| A game with no clicks (pinned) | a saved shape changed | the saved player JSON has no `carried` key |
| An input with nothing to carry (pinned) | an operation added to every input | no carry operation; line_ops and the recorded operations as before |
| A click, then a second click, then a remark at the end of that command (red) | the first sale told again by a later command | told once, under the earlier header only |
| A bystander answering after a fact carried with visible_to (red) | a private fact told to anyone (c157) | the bystander's request does not hold it; the named person's does |
| Rule 8: `carry_plan("vessa")` and the carry for a stood_beside record, with the registers holding coin rows of the acting character and of vessa (red) | an id taken and not handed on | vessa's record carries vessa's row only; the acting character's record unchanged |
| Rule 8: vessa's record holds a carried entry; the acting character's passage (pinned) | another's fact told | not in the request |

**Files.** scenes/world.py, scenes/world_prompts.py, scenes/combat_scene.py, scenes/trade_narration.py,
engine/operation.py, storage/campaign.py, data/rules/purse.yaml, engine/data_check.py, the test. **Data:** new keys move
the golden data hash: re-stamp goldens and fight fixtures last (rebless). **Fences:** coin_in_803, coin_out_804,
coin_direction_806, one_purse_802, purse_claims_797, log_is_facts_817, turn_counts_820, turn_record_416 (the order of the
blocks), registers_633, actor_632, acting_character_630, owned_state_633, rollback_declared_720, reopen_declared_751,
prepared_470 (no model call added), golden_replay (no golden ends an input with an untold coin row: only the data hash re-stamp), executor_463 (line_ops kinds).

## 2. f876: a sale's checks are split from its settling

```text
scenes/shop_actions.py:
    bind_sale(seller_id, what, count, buyer_id="", text="", *, exact=False) -> Bound | None
        # (f876) f822's checks moved verbatim out of settle_sale: the seller guard (f872), the item, the buyer or the
        # question "who buys?", the count held. None when it refused or asked; it has said why
        Bound(item, count, buyer, lot, buyer_certain)       # buyer_certain: named, or the one choice there was
    settle_sale(...): bound = bind_sale(...); None -> return False; then the f873 terms check, the withdrawal and
        finish_sale exactly as today
```

No behaviour changes. **Test: `tools/sim/bind_sale_876_test.py`.** For a sale that would settle, bind_sale changes no
pack, purse, registry row or ledger row; for one it refuses or asks, it writes only what f822 writes today (the refusal's
row, the saved question) and moves nothing (pinned); settle_sale's first five parameters unchanged; finish_sale called only
inside settle_sale; the existing sale tests (sale_settles_822, sale_row_872, stale_sale_873, shop_click) pass unchanged.
**Files:** scenes/shop_actions.py, the test.

## 3. f877: several exact lots settle as one sale

**Why `[read; owner]`.** `sell_rate` reads `barter_pct()` (shop_actions.py:161 to 163) and `finish_sale` calls
`use_barter()` (558), which ends the bonus (scenes/field_actions.py:685 to 688): paid lot by lot, the first payment would
change the second lot's price. And a lot of alike pieces is priced today as one (`sold` with `quantity=count`,
shop_actions.py:538, 555, by `sell_total`'s `max(1, round(value x qty x rate))`, 168 to 170), so a card must price the
same way or the same goods would fetch one price on a card and another in a plain sale.

```text
scenes/shop_actions.py:
    price_lots(seller_id, lots, buyer) -> [(group, total)]:   # (f877) the one pricing of several lots, every deal path
        the f872 guard: refuses any seller but the acting one (sell_rate prices with that one's haggler and barter)
        group the lots as a plain sale would take them: alike gear pieces together, stacks of one good together;
        each group priced once: sell_total(its first item, buyer, quantity=the group's count)
        a deal's total is the sum of its groups' totals; a card shows the groups as its rows, so its rows add up
    settle_sale gains `lots`:
        settle_sale(seller_id, what, count, buyer_id="", text="", quiet=False, *, exact=False, terms=None, lots=None)
        lots: ((uid, qty), ...); terms = SaleTerms(qty=sum of qty, total=the agreed total); what, count = the first lot's
        bind_sale on the first lot (the buyer named and present; the f872 guard); then, before anything leaves, every
        lot: the acting character's pack holds qty of that uid, and the buyer buys its kind
        total = the sum of price_lots(seller_id, lots, buyer)
        any lot fails, or total != terms.total, or sum(qty) != terms.qty: stale_offer(seller_id); return False
        each lot leaves through take_item(exact=True); a shortfall raises RuntimeError (unreachable after the checks)
        finish_sale(sold=the first lot, buyer, text, quiet, said=the goods in words, paid=total, pieces=every piece)
        # with lots, settle_sale's own salvage of pieces[1:] (the typed gear branch) does not run: finish_sale does all
    finish_sale gains `paid=None` and `pieces=()`:
        paid given: not recomputed; the check after the take prices the pieces taken (grouped as price_lots groups them)
                    and compares that with terms.total, never sell_total(sold), and never looks up uids already gone
        pieces given: salvage and known_work_sold over each piece, in place of salvage(sold);
                      one operation.transfer per piece; the action_result facts list every lot
        one Traded notice, one purse.move, one receipt, use_barter once
```

The receipt is the existing line with the goods in words: "Sold rope and lamp oil x2 to Meroina Chase for 7 copper.
Purse: ...". **Test: `tools/sim/lots_one_sale_877_test.py`.**

| Case | Fault it catches | Expected |
|---|---|---|
| Two lots with a barter bonus up (red) | the second lot repriced by the first payment | one sale at the bonus price; one purse row, one Traded event, one receipt |
| Ten alike daggers as lots of one, and as a plain typed sale (red) | a card pricing per piece | the same price both ways |
| A stale lot among three (red) | half a deal | refused; nothing moves |
| A lot the buyer does not buy (red) | | refused; nothing moves |
| Part of a stack (red) | | sells the part; the rest kept under its uid |
| Two lots naming one uid, from two sale steps of one line (red) | a take that falls short after the checks passed | merged into one lot when the deal is built (4.2); settles once |
| Three alike shirts as lots (red) | salvage twice | salvage once per piece |
| Source (pinned) | f822's fences | finish_sale only in settle_sale; one purse.move of kind sale |
| Rule 8: lots for a stood_beside seller not acting (pinned) | an id taken and not handed on | the f872 guard's ValueError; nothing moves |

**Files:** scenes/shop_actions.py, the test.

## 4. f878: a typed sale that is not simple waits on a card

**The class.** Every typed sale the engine cannot take as one plain sale (several sale steps, a repaired item, steps
dropped by the cap, money named): the exact deal is shown before anything moves.

**Whose.** A deal is the acting character's (`with` and `owner` its id) and held by the buyer (`links.npc`), read with
`open_ones(..., who=)` `[rule 3]`; cards are built for a viewer's id `[rule 6]`; proposing and settling take the seller's
id and refuse any but the acting one `[rule 2's first way]`. Left for one player, named for the commit: finish_sale (pays
`player_of(self.acting)`, saves `self.player`, shop_actions.py:565), sell_rate and sell_total (the one player's haggler and
barter). The deal's shift is read on the buyer's place's clock.

**Why a new family and not c132's `shop_quote`** (doc 76 9.6 asks): `shop_quote` is a purchase quote (`typed_trade.Quote`,
buy kinds only), closed by c132 on any unrelated line ("interrupted", which 9.4 rules out) and run only under a switch
whose fate is unruled. A `deal` family reuses the same store (engine/obligations.py) and lifecycle without them.

### 4.1 Is the sale simple?

```text
llm/contracts.py, ActionIntent: a declared private attribute _read_item, beside _named (492)
scenes/plan_repairs.py, repair(), beside the `_named` copy (148): step._read_item = step.item
    # (f878) what the reader said, before a repair rewrites it. Steps that never pass repair() (the
    # agreement, support and material branches) have none, so their sales show a card: the safe side
scenes/shop_actions.py:
    sale_is_simple(intent, bound) -> bool:
        sells = [s for s in plan_now if s.kind == "sell"]
        words = line_text with the step's own item words taken out          # "the silver wire" names no money
        return (len(sells) == 1 and not dropped_steps
                and intent._read_item is not None and intent._read_item == intent.item
                and not intent_audit.MONEY.search(words)
                and bound.buyer_certain)
```

The money and item tests are stop-gaps until the reader carries the label specification's terms and exclusions (Codex's
reading work); then the engine stops reading the words again (GOALS.md:162, one reader). They catch repairs and named
money, not a misreading the engine did not repair.

### 4.2 The typed sale

```text
scenes/inventory_actions.py, on_sell:
    bound = bind_sale(acting, item.uid, count, target, text)            # was settle_sale
    if bound is None: return
    if sale_is_simple(intent, bound): settle_sale(the same arguments)    # today's sale, unchanged
    else: propose_sale(acting, intent, bound, text)

propose_sale(seller_id, intent, bound, text):        # (f878) refuses any seller but the acting one, as f872's guard does
    lots = the exact lots this sale would take, in settle_sale's order: gear, each piece of bound.lot[:count] at 1;
           a stack, the stacks that stack with the item, in pack order, up to count
    deal = this character's open deal with this buyer opened by this input (input_count), extended (a lot naming a uid
           the deal already holds is merged into it, its count capped at what the pack holds);
           else any open deal of this character with this buyer is closed ("withdrawn", "replaced"), and a new one opened
    deal.terms: kind "sale", lots [{uid, qty}], total = the sum of price_lots(seller_id, lots, buyer), words, place,
           input, opened
    for each lot: failed(seller_id, intent, after={"item": its name}, proposed=True)     # failed() gains `proposed`
        # the step object, so the row's step is "sell": outcome_prose (engine/outcome_prose.py:128 to 142) sends back a
        # passage saying "you hand / sell / give the rope"; failed() writes no say and halts nothing (world.py:2893);
        # proposed=True: act.earlier (engine/act.py:100 to 129), not_got (884 to 887) and the reading context
        # (engine/interpreter_context.py:127) skip the row, so a later act step is not told "tried, and it failed", is not
        # refused for an item still in the pack, and the next line's reader does not see the sale as failed
    ledger.add("not_done", of=seller_id, steps=[the step's clause], visible_to=[character:seller, npc:buyer],
               say=the proposal fact)                                    # of: doc 45 rule 3
        # the narrator and the buyer both have it: the goods, the engine's total, nothing changed hands yet
    operation.not_done("waits on the player's choice"); operation.current().deed_effect = "clarification"
        # the deed's fate is awaiting_choice (engine/deed_history.py outcomes), as a price question of purchase_declaration.py does
    console.action_result(the card's title, its rows and total, its hint)   # (f878) the engine states the proposal
        # before the prose, as GOALS.md:161 has it for trades: the phone and the terminal read it there too
    narrate(the proposal event, data/rules/deal.yaml; with the amount, so the buyer can name the real price)
```

- **Several sale steps in one line** add their lots to that buyer's deal; two buyers in one line make two deals.
- **Later steps run as today** `[owner]`.
- **The buyer uncertain:** f822's question "who buys?" stays. When it asks, the three other signals are stored with the
  question; the answer settles at once if they were simple, and proposes otherwise. With c132's switch on, the answer is
  declined as today (scenes/inventory_actions.py:1435), unchanged.
- **The buyer as the subject** ("she takes the rope") is not caught by outcome_prose's patterns (outcome_prose.py:21),
  which read only "you ..." `[read]`; the proposal fact and event say nothing changed hands. A known gap, named.

### 4.3 The record, and one test of whether a deal stands

```text
data/rules/obligations.yaml:  deal: {kind: offer, reasons: {}, remember: {}}
    # (f878) one family for doc 76's deals: terms.kind "sale" now; purchases, haggles and swaps in later steps.
    # remember {}: no deal costs anything in anyone's regard. One open deal per (character, buyer), kept by hand.
scenes/shop_actions.py:
    deal_stands(deal, who) -> bool:     # (f878) one test, used by the cards, Settle, typed words and the lapse
        the buyer is present (ws.present), not gone, not away; within the buyer's working hours, by the work offers'
        in-hours test (engine/obligations.py:146), moved into one shared helper; the character is at the deal's place
    views only filter: deal_cards and the Shop count leave out a deal that does not stand and change nothing
        (doc 45 rule 6; header_key builds the count outside any operation, world.py:1562)
    a deal is closed only inside an operation: Settle, the typed words, the lapse, enter(); one that no longer stands
        is closed there ("withdrawn"; the cause buyer_left, day_over or left_place); f900 adds the narrator's fact
```

Final rows are trimmed after 30 days by `obligations.trim`, as every family's are.

### 4.4 The card and the Shop mark

```text
scenes/shop_actions.py:
    deal_cards(viewer_id) -> [card]:    # (f878) built for the viewer, from their open deals that stand
        card: {id: the deal's ref, title, rows: [{name, total}], lots: [{uid, qty}], text, note}
              rows: price_lots' groups, so the rows add up to the total; name: the goods with their count
              ("lamp oil x2"), so the phone, which shows only strings, shows counts
              title, text, note: told lines, picked by the deal's opened minute, so a card never changes its words
              id, uid, qty, total are existing page handles (ui/console.py:214)
    shop_data(): "deal": deal_cards(self.acting)
    show_shop (scenes/inventory_actions.py:1375 to 1388): draws the pane when a card stands, even outside a business
              place or with no seller met

ui/gui/web/app.js, renderShop, before the purse line, for each card:
    the title; each row's name and total; the text; the note
    [Settle]  sends  #deal settle <id> <uid>:<qty> ... <total>      ("Sure?" second click if a lot is legendary)
    [No deal] sends  #deal no <id>

the Shop mark (a count, not words):
    ui/console.py status_block and ui/gui/bridge.py status_block (420 to 427) gain a keyword `deals` (how many of the
        viewer's deals stand), passed by world.py show_header (3227 to 3239) and added to header_key (3217 to 3225) so a
        command that opens or closes a card redraws the status. A keyword on the existing status event, not a new event
        kind: page_words_848 lists status_block as a seam (641, 366)
    app.js case "status": keep the count, then renderButtons (976 to 998): the Shop button reads "Shop (1)" while one waits
    phone.js status (121 to 130): adds "deal waiting" while one does. The phone has no Shop button and no buttons at all:
        there the passage that proposed tells the goods, the buyer and the price, and typed "deal" settles (f879)
    the terminal: the engine's proposal line, the proposing passage and typed words; no mark (named as a gap)

#deal reaches shop_click: "deal" added to ui/gui/bridge.py:28 HIDDEN, core/typed.py:17 PANE_ACTIONS,
    scenes/world.py:4228 FIGHT_LOCKED, the dispatch tuple (4355) and customer_rows (1486)
#deal settle <id> <uid>:<qty> ... <total>:
    the deal must be the acting character's and open; not standing: closed in this operation (4.3), the stale line,
        the card gone
    the shown lots must equal the deal's
    settle_sale(acting, first uid, first qty, buyer, quiet=True, lots=the deal's lots, terms=SaleTerms(sum qty, total))
    True: close ("taken", "settled")
    False (a lot changed): refresh the deal (lots gone dropped, a count above what is held cut to it, the total
        repriced by price_lots; no lot left: closed "withdrawn", "gone"), in this operation; the stale line was said;
        the card redraws
#deal no <id>:  close ("released", "no_deal"); the sale_declined line (existing); nothing else changes
```

**Test, written first: `tools/sim/deal_card_878_test.py`.**

| Case | Fault it catches | Expected |
|---|---|---|
| "sell the rope to Chase" (pinned) | a card on a plain sale | sold at once, as today |
| "sell the rope and the lamp oil to Chase" (red) | a several-item sale settled unseen | nothing moves; one deal with both lots and price_lots' total; the Shop mark shows 1 |
| c247's "the healing draught stays with me; sell the rest", read as sales the repair rewrote (red) | a repaired reading selling the protected item | a card showing what would be sold; nothing moves |
| "sell the sword for 10 silver" (red) | a price the reading cannot carry | a card at the engine's price |
| "sell the silver wire to the smith" (pinned) | the money test on an item's own name | sold at once |
| Steps dropped by the cap (red) | a sale with a lost part | a card |
| The proposing turn (red) | prose saying it sold | the proposal fact with the amount in the request; a stub passage "You hand Chase the rope" sent back (outcome_prose); the deed's fate awaiting_choice |
| A later act step in the same line, and the next line's reading context (red) | the proposal read as a failure | act is not told the sale "failed"; a later step needing the rope is not refused; the reader's context shows no failed sale |
| The proposing line's result lines (red) | a proposal stated only in prose (GOALS.md:161) | an action result holds the card's title, rows, total and hint, before the passage |
| The pane drawn, and the status built, after the buyer has left (red) | a view that writes (doc 45 rule 6) | no card and a count of 0; the deal still open in the store until an operation closes it |
| A person answering in the proposing turn (red) | the buyer not knowing the price | the buyer's request holds the proposal fact |
| Settle on a standing card (red) | | one sale of exactly those lots (f877); the deal closed; the mark gone |
| Settle after a lot shrank or the price moved (red) | a stale card | refused once, nothing moves, the deal refreshed, the card redrawn |
| Settle after the buyer left (red) | a lapsed card settled | refused once, nothing moves, the deal closed |
| No deal (red) | declining costing something | closed, the existing line, regard and trust unchanged |
| A later input proposing to the same buyer (red) | two cards for one buyer | the old deal "replaced" |
| Two buyers in one line (red) | lots mixed across buyers | two deals; the mark shows 2 |
| The buyer uncertain (pinned; red for the answer) | the question lost | "who buys?" as today; an answer to a line that was not simple opens a card |
| A card outside a business place (a hunter buying hides on the road) (red) | an invisible card | the pane draws it |
| A command that opens no card and moves no coin, after one that did (red) | a stale mark | the status redraws with the right count |
| Reopen with a card open (red) | lost at a close | the deal and the mark are there |
| Rule 8: `simlib.stood_beside(w, "second")` with a deal of its own beside the acting character's; asked for "second" (red) | a deal found by the wrong id, or keyed "player" | open_ones(who="second") gives the second's only; closing it leaves the first's open; deal_cards("second") shows only the second's |
| Rule 8: propose_sale for "second", not acting (pinned) | an id taken and not handed on | refused by the guard; nothing written |
| Source (pinned) | the fences | finish_sale only in settle_sale; one purse.move of kind sale; "deal" in all five command lists |

**Files.** scenes/shop_actions.py, scenes/inventory_actions.py, scenes/plan_repairs.py, llm/contracts.py, engine/act.py,
scenes/world.py, engine/obligations.py (the shared in-hours helper), engine/interpreter_context.py, ui/console.py, ui/gui/bridge.py, core/typed.py,
ui/gui/web/app.js, ui/gui/web/phone.js, data/rules/obligations.yaml, data/rules/told.yaml, data/rules/deal.yaml (new: the
proposal fact and event), engine/data_check.py, the test. **Data:** moves the hash: re-stamp last. **Fences:**
sale_settles_822, sale_row_872, stale_sale_873, stale_buy_874, shop_click, obligations_481, told_661 (three lines a kind),
line_voice_712 (no "told", "telling", "story", "passage", "narrat", no semicolons, no dashes), page_words_848,
owned_state_633, actor_632, acting_character_630, prepared_470, budget_data_459 (no new ledger kind), reagent_stack_740,
outcome_prose's tests, act's tests.

## 5. f879: typed card words settle or close the card in a narrated turn

```text
data/rules/questions.yaml:
    deal: {settle: [deal, it's a deal, settle it, yes settle it], close: [no deal, never mind, forget it]}
    # matched on the whole line, as the sale's answer is (scenes/inventory_actions.py:1445 to 1453: the courtesy words of
    # questions.yaml sale_tail, "please", "thanks", "thank you", set aside after it), plus one thing that matcher does
    # not do and this feature writes: a standing deal's buyer named after the word (any of the names the who-buys answer
    # compares: their trade, a first name the player knows, the label, the full name once known) is set aside too.
    # Punctuation ignored. So "Deal, Chase." and "it's a deal, thanks" count; "deal with the bandits", "settle the bill",
    # "settle in for the night" and "Never mind the rain, how much is the room?" do not. No bare "settle", "yes" or "no"

scenes/shop_actions.py, an intercept (scenes/intercepts.py table, order 20; after the world's question, world.py:3365):
    deal_intercept(text):
        standing = the acting character's open deals that stand; none: return False       # the line reads as before
        a settle word:
            several standing: ask which (ask_next("deal_which", ..., actor=acting, deals=their refs), the buyers'
                names); answered by on_answer_deal_which, whose answer is matched as "who buys?" is (sale_lead,
                sale_tail), with claims_deal_which as sale_buyer has one (scenes/inventory_actions.py:1465), so "settle
                with Chase" is its answer and not a command that lets the question go; the question's rows in data/rules/questions.yaml: a deed row ("deal_which: [command, deed]",
                as sale_buyer's, f833; the startup check engine/questions.py:386 to 407 requires it) and open_questions
                [open: 9.3]
            one: settle_sale(..., quiet=False, lots=its lots, terms=its recorded terms, text)
                 # not quiet: finish_sale narrates it as a typed sale is narrated today, so the buyer answers in the
                 # passage; the passage is asked after the operation, as every typed sale's is (f470)
                 True: close ("taken", "settled")
                 False: refresh as Settle does; the stale line said; the player reads the new card
        a close word: close the newest ("released", "no_deal"); narrate the declining (data/rules/deal.yaml) so the buyer
                 answers in her own voice   [open: 9.2]
        else: return False
        return True
```

The intercept is a word test ahead of the reader: a stop-gap until the label specification's accept and cancel labels
(Codex's reading work). With the deed rules switched on (config.deed_rules_enabled(): the deed-first or prepared-offer
trial) and no contract pilot, `_line` skips `take_line` and its intercepts when the trial has a candidate or a selection
for the line (world.py:2676 to 2699): there typed card words read as ordinary lines and only the buttons settle. Named,
not fixed; it ended when f985 took both trials out.

**Test: `tools/sim/deal_words_879_test.py`.**

| Case | Fault it catches | Expected |
|---|---|---|
| "deal" with one standing card (red) | | one sale; the deal closed; a passage asked, holding the sale |
| "Deal, Chase." (red) | the match too narrow | the same |
| "no deal", "never mind", "forget it" (red) | | closed, nothing moves, a passage asked |
| "no" alone, "yes" alone (pinned) | the owner's ruling; an explicit acceptance (GOALS.md:161) | ordinary lines; the card stands |
| "I never mind the rain", "deal with the bandits", "settle the bill", "settle in for the night" (pinned) | a sentence that only starts with or contains the words | ordinary lines; the card stands |
| "deal" with no standing card (pinned) | the word swallowed | the interpreter reads it as before |
| "deal" with a world question open (pinned) | the question skipped | the question takes it |
| "deal" with two cards standing (red) | the wrong one settled | asked which; the answer settles that one only |
| "deal" after the price moved (red) | a stale settle | refused once, the deal refreshed, nothing moves |
| Rule 8: a stood_beside "second" with a standing deal; the acting character says "deal" (red) | another's deal settled | the acting character's deal settles; the second's untouched |

**Files.** scenes/shop_actions.py, scenes/inventory_actions.py (on_answer_deal_which, claims_deal_which), the mixin's INTERCEPTS,
data/rules/questions.yaml (the words, deed and open_questions rows), data/rules/told.yaml (the which question),
data/rules/deal.yaml, the test. **Fences:** the questions' startup check (deed_problems), actions_test (intercepts), the
f878 fences. **Data:** moves the hash.

## 6. f900: a card lapses when its buyer, their shift or the player is gone

```text
engine/obligations.py, lapse (run every line from world_tick, scenes/world.py:3914), a deal loop for the acting
character: a deal that no longer stands (deal_stands) is closed as 4.3 says, and
    ledger.add("not_done", of=acting, visible_to=[character:acting, npc:buyer], say=the lapse fact, carry=True)
        # of: doc 45 rule 3, and f875 carries only rows of a character; carry=True: f875 carries it, so the next
        # passage tells it although lapse runs after this line's passage; the carried entry keeps visible_to, so only
        # the buyer among the people answering hears it (c157)
scenes/world.py, enter(), the not-same-place block (915 to 922), unflagged: the same close and row, "left_place"
the closes at use (4.3: the cards, Settle, typed words) write the same row
```

c132's "interrupted" close is not copied: an unrelated line leaves the card standing `[owner, 9.4]`.
**Test: `tools/sim/deal_lapse_900_test.py`.**

| Case | Fault it catches | Expected |
|---|---|---|
| The buyer leaves; the next line (red) | a lapse untold | the deal closed, nothing moves, the next request holds the lapse fact under the earlier header |
| The buyer's shift ends (red) | | the same |
| The player walks away (red) | | closed; the walk's passage holds the lapse fact |
| Settle clicked after the buyer left, then a line (red) | the click's close untold | refused; closed; the next passage holds the fact |
| An unrelated typed line (pinned) | c132's "interrupted" copied | the card stands |
| Rule 8: a stood_beside "second" with a deal; the acting character leaves (red) | another's deal closed | the second's deal untouched |

**Files.** engine/obligations.py, scenes/world.py, scenes/shop_actions.py, data/rules/deal.yaml, the test.

## 7. f901: Change on the card

```text
app.js: beside each lot, [-] and [+], sending  #deal change <id> <uid> <qty>
#deal change: the deal stands and is the acting character's; qty within 0 and what the pack holds of that lot;
              0 drops the lot; no lot left closes the deal ("released", "no_deal")
              the total repriced by price_lots; the deal saved; the pane redraws
```

**Test: `tools/sim/deal_change_901_test.py`.** Down and up within the lot (red); above what is held refused (red); to 0
drops the lot (red); the last lot to 0 closes the deal (red); the new total is price_lots' (red); Settle after a change
sells the changed counts, a part of a stack as a part (red); rule 8, a change for a stood_beside "second" refused (red).
**Files:** scenes/shop_actions.py, ui/gui/web/app.js, the test.

## 8. Every word, for the owner to read `[owner: standing rule]`

New lines in data/rules/told.yaml, three each (told_661); a card keeps the one its deal's minute picks. No "you" as a
subject where a form without one exists (doc 45 rule 7):

| Key | Lines |
|---|---|
| deal_title | "{Buyer} will buy:" / "{Buyer} would take:" / "{Buyer} offers to buy:" |
| deal_gets | "Comes to {amount}." / "{Buyer} pays {amount}." / "For {amount}." |
| deal_hint | "Type deal to settle, or no deal to walk away." / "Say deal to agree, or no deal to keep the goods." / "Deal settles it. No deal keeps the goods." |
| deal_which | "Which deal: {names}?" / "Settle with whom, {names}?" / "{names} are waiting. Which one?" |

New words written in the page, as Buy and Sell are today: the buttons **Settle**, **No deal**, **-**, **+**; the Shop
button reading **Shop (1)** while a deal waits; the phone's status adding **deal waiting**.

The engine's proposal line (f878, an action result before the passage) is built from these lines and the receipt's way
of naming goods and coin: no line of its own, e.g. "Meroina Chase will buy: rope, lamp oil x2. Comes to 7 copper. Type
deal to settle, or no deal to walk away."

The typed card words (f879, data/rules/questions.yaml): settle "deal", "it's a deal", "settle it", "yes settle it";
close "no deal", "never mind", "forget it" (the close words are the owner's); matched as the whole line with only a
buyer's name and "please", "thanks", "thank you" after them.

Reused, already shipped: "That is no longer on offer." (STALE_OFFER); the receipt "Sold {what} to {buyer} for {amount}.
Purse: ..." (several goods in {what}, f877); sale_declined; f822's "who buys?" lines.

Words the player does not see but which shape prose, in data (no semicolons, so line_voice_712 stays content wherever it
reads):
- earlier_header (f875): "EARLIER, ALREADY SETTLED (true. It happened before this moment. Never tell it as happening now,
  and say nothing against it): "
- earlier_heard (f875): "SETTLED EARLIER (true. Say nothing against it): "
- the proposal fact (f878): "{Buyer} has been offered {goods} for {amount}. Nothing has changed hands. The player has not
  agreed yet."
- the proposal event (f878): "The player offers {goods} to {buyer}, who would pay {amount}. Nothing changes hands yet."
- the declining event (f879): "The player decides not to sell {goods} to {buyer}. Nothing changes hands."
- the lapse fact (f900): "The offer of {goods} to {buyer} has lapsed. Nothing changed hands."

## 9. Questions for the owner: all four answered on 2026-12-06 (section 0)

1. **The words** in section 8, the player's and the narrator's, and the settle words with their whole-line matching:
   as drafted, or your wording?
2. **Typed "no deal" narrated**, as you ruled for typed "deal" (my reading of that ruling; a model call each time, as a
   typed sale already makes), while the No deal button stays quiet? Or typed "no deal" quiet too?
3. **"deal" with two cards standing:** ask which, with the new deal_which lines (my recommendation), or settle none and
   say to name the buyer?
4. **The coin check (f797) and an earlier sale:** keep it as it is, so a passage that tells the earlier coin as if it
   moved now ("you received three copper") is sent back and written again (my recommendation: rare, and the header says
   not to), or let it pass when the passage's request carried that coin?

## 10. What the second review and the second fact check found, and where this draft answers it

| Finding | Answer |
|---|---|
| N1 the carry ran after ledger.end() for typed lines; the typed case untested | carry_out reads this input's committed operations' rows from this_turn() and last(); the errand payment is a test case, 1 |
| N2 decided() and the earlier facts | carried facts are never rows: decided() is unchanged and the person reads them once, in their own block, 1 |
| N3 carry_in duplicated rows across commands | nothing is loaded back into the rows; entries are read from the record by id, 1 |
| N4 the lapse not told | rows with carry=True are carried; f900 writes its fact so, 1, 6 |
| N5 failed() given a string | the step object is passed, 4.2 |
| N6 bare "yes"; the word "deal" twice; the matching rule | no bare "yes"; the list fixed; matched as is_answer, 5 |
| N7 "deal" with two cards | asked which (question 9.3), 5 |
| N8 per-piece pricing; the post-take check | price_lots, grouped as a plain sale is, used everywhere; the check compares price_lots, 3 |
| S1 f797 and past mentions | tested (pinned); question 9.4 |
| S2 a carry operation on an input not taken | only when the input ran an operation, 1 |
| S3 the trade outcome's fallback | records carried ids only on an accepted draft, 1 |
| S4 rule 8 cases | carry_out takes an id and is run for "vessa"; stood_beside for "second" where a record is needed; propose_sale takes the seller's id and guards it |
| S5 f876's "writes nothing" | corrected: only what f822 writes today, 2 |
| S6 f877's records of the first lot only; salvage twice | one transfer per piece, facts list every lot, finish_sale's pieces replace salvage(sold), 3 |
| S7 "buyer left: refreshed" against "closed" | a deal not standing is closed, wherever it is found, 4.3 |
| S8 clauses; f876's pillar; f878 with f879 | f879 and f900 reworded to one clause; f876 serves pillar 1; f878 kept whole, with the reason, 0 |
| S9 phone and terminal | counts in the lot's name; the phone settles by typing; the terminal's gap named, 4.4 |
| S10 why not shop_quote | 4 |
| S11 word tests; the trials | marked stop-gaps; the trials' bypass named, 5 |
| S12 the failed row's other readers | proposed=True; act.earlier and not_got skip it; tested, 4.2 |
| S13 who builds | complex-builder for every feature, 0 |
| S14 a minute with no use | dropped |
| S15 the commit for the GOALS amendment | the docs commit on approval, top |
| S16 rule 7 and semicolons | "you" lines rewritten; no semicolons in the narrator's words, 8 |
| Fact check: wrong citations (purse.py:89 to 98, 164; inventory_actions.py:1435; shop_actions.py:563, 313, 419; app.js:976; tools/nightrun.py also calls begin) | corrected |
| Fact check: save_player for another character | store.save_player(me, who), 1 |

## 11. What the third review and the third fact check found, and where this draft answers it

The third review approved the draft with named changes and asked for no fourth round; A to D change what a builder builds
and were re-checked by the fact checker on the changed lines only.

| Finding | Answer |
|---|---|
| A a carry operation on every input would move every golden and executor_463 | carry_plan reads only; the operation opens only when a record changes; entry ids from the operation id and row index, no stream draw, 1 |
| B a carried row told again by a later command, a stand-in or decided() | the carry marks every row it carries told; the person's block skips what decided() already returns, 1 |
| C views closing deals (rule 6) | deal_cards and the Shop count only filter; closes only inside operations, 4.3 |
| D the settle words matching honest lines | the whole line, with only a buyer's name and sale_tail after it; no bare "settle", 5 |
| E the proposal and lapse rows without `of` | both carry of, 4.2, 6 |
| F a carried entry losing visible_to (c157) | kept on the entry; the person's block filters by npc id, 1, 6 |
| G the fight opening's ids recorded at build time | recorded inside tell(), on the telling's own operation; no block when no operation is open, 1 |
| H deal_which without its question rows | a deed row, open_questions, actor, on_answer_deal_which, answers matched as "who buys?" is, 5 |
| I price_lots without a seller id; one uid twice; rows not adding up; the post-take check | the seller's id and the guard; lots merged by uid; the card's rows are the groups; the check prices the pieces taken, 3, 4.2, 4.4 |
| J the person's block for the acting id | the talk's own id, 1 |
| K a place, not a town | a town `[mine]` (top_of, engine/mapview.py:39), 1 |
| L no engine line for the proposal | an action result with the card's lines before the passage `[mine]`, 4.2, 8 |
| M the reading context seeing a failed sale | interpreter_context skips proposed rows, 4.2 |
| N the carry for the acting character only | every character among the input's rows whom player_of serves, 1 |
| Fact check: is_answer is the errand's (quirk_actions.py:22), too loose; the trials' gate | the sale answer's whole-line match instead; deed_rules_enabled() with a candidate or selection, 5 |

The diff-only re-check of those changes (factcheck_76a4.md) found three more, answered: the ids are recorded after the
passage is shown, never in a request builder or when a stand-in is shown; carried rows are marked told only after the
carry operation commits; and setting aside a buyer's name after a settle word is new code this feature writes, the sale
answer's matcher does not do it. Also: top_of is in engine/mapview.py; deal_which gets claims_deal_which. The proposal's
not_done row still shows in the next reader's outcomes, as the true fact it is (a sale offered, not agreed).

## 12. Amendments after approval

### A1 (2026-12-07): a line's sales to one buyer are one deal, written once, at its first sale step

**Approved by the owner on 2026-12-07 ("Approve A1").**

**Why `[measured; read]`.** f878 as built extended a deal step by step. Its review found the player saw one growing card
per step; the correction deferred the card to the line's flush and rewrote rows in place. Its re-check found the saved
record and the next reader kept the first step's partial offer, because a row was changed after its operation committed.
The third correction (a fresh builder) stopped before building: a row written at flush is not read by the next reader
(engine/interpreter_context.py accumulate reads only "line" and "action:*" operations, ~122), a buyer spoken to later in
the same line has her request built before the flush (world.py ~5866 and ~6041 against ~5956, and repair f417
deal_then_word, plan_repairs.py:228, moves a talk to a person after the sales aimed at that person, up to a journey), and
a world operation's result never reaches the receipt (storage/input_outcomes.py:117). By the owner's rule (re-plan after
round three), the deferral is dropped.

**The change, replacing 4.2's "Several sale steps in one line add their lots to that buyer's deal":**

```text
bind_sale(..., silent=False):           # (A1) silent: the same checks, saying nothing and writing nothing
    every refusal and the "who buys?" question are skipped when silent: it returns None where it would have refused or
    asked, and the same Bound where it would have bound. So a silent bind accepts exactly what a loud one accepts

propose_sale(seller_id, intent, bound, text), at a sale step that is not simple:
    place = the index i in plan_now with plan_now[i] is intent       # by identity: ActionIntent compares by value
            (none, as in the "who buys?" answer, whose step is built outside run_step and whose plan_now is stale:
             no look-ahead and no covered steps, the deal is this step's alone)
    if this input's open deal with this buyer (read from the store, so a step that rolled back left none) lists this
       step among those it was written for (deal.terms.steps: (input_count, place) pairs): return at once, with no row,
       no line and no event, operation.not_done and deed_effect "clarification"   # a later step of a deal already written
    lots = this step's exact lots (as 4.2), plus, LOOKING AHEAD over plan_now after place, every sale step that
           bind_sale(silent=True) binds to THIS buyer (named so, or the one buyer there is): its exact lots, merged by
           uid with what is already taken, each count capped at what the pack holds (the card shows what would truly be
           sold). A later step bind_sale would refuse or ask about binds to nothing silently: it is left out and runs
           itself when its turn comes, with its own refusal line or question, or its own deal with another buyer. So a
           left-out step never reaches propose_sale for this buyer, and no second deal with this buyer opens in the input
    the deal is written once, in final form, in THIS step's operation: the store (terms.steps listing this step and
       every step taken in), the per-lot failed(..., proposed=True) rows, the one proposal row (of, visible_to
       [character, npc:buyer]), the engine's card line (console.action_result), the one narrate event, deed_effect
       "clarification"
```

- One card per buyer per line, stated once, in its final form, by the first sale step to that buyer: before the passage
  (it is that step's own result), in an `action:sell` operation the next reader reads, and with the row in the ledger
  before any later talk to the buyer builds her request.
- Every committed record says what stood at its commit: no row is changed after it.
- A later input proposing to the same buyer replaces the deal, as 4.2 says.
- Removed from f878 as built: the Offer event, offers_told, the flush hook, the in-place rewrites of the row and the
  event, and the touch to turn()'s failed-passage branch. Kept: everything else of f878, and the test's record and reader
  checks (they hold under A1 too).
- What a player sees changes in one case only: a line that sells to one buyer, then does something else, then sells to
  that buyer again ("sell the bandage to the herbalist, ask the smith about work, sell the torch to the herbalist") now
  shows one card with both lots, at the first sale, where f878 as reviewed showed two.
- bind_sale's `silent` is new code in f878 (f876's function gains a keyword); its test: a silent bind returns what a loud
  one returns, and writes and says nothing where a loud one refuses or asks.
- **The owner's rulings on what the build of A1 found (2026-12-07).** (1) In a line whose first told step is not a sale
  ("look around, then sell ..."), the card's line shows after the line's passage, where f722 puts every later step's
  result, plain receipts too: accepted for now; a feature of its own later moves every result line GOALS.md:161 names
  (trades, items, kills, refusals) before the passage, for all steps ("Accept for now; own feature later"). (2) A later
  sale to the same buyer that the line never reached (a step refused before it halts the line) stays on the card: it shows
  what the line asked to sell, and nothing moves until Settle ("Yes, keep it on the card"). (3) Built as the build found
  best and the review judged sound: a good bought mid-line and then sold to the same buyer grows that input's deal in its
  own step, with its own row and card line, so the player reads two cards, each true when written, and no second deal.
  (4) The answer to "who buys?" that names a buyer the asking line already has a deal with joins that line's deal, with
  its own row and card line in the answer's operation, and never replaces it ("Join the line's card", 2026-12-07; this
  replaces A1's "the deal is this step's alone" for that case). (5) Built after the review: claims are counted across
  every deal the line writes, whatever the buyer, so two buyers named for one alike lot or one good in two stacks never
  both hold the same piece. (6) A step that names a piece passes over pieces the line's cards already hold when another
  piece answers its words, so two pieces of one name that are not alike (mixed-level loot) are each offered, as a plain
  sale of them was before f878 ("Fix inside f878 first", 2026-12-07). (7) For f879: "never mind" and "forget it" close a
  card only when they name its buyer, or when nobody else spoke to the player last; "no deal" always closes ("Narrow
  them", 2026-12-07), so a "never mind" said to a hire or to another person is theirs, not the card's.
- Checked by a fact check of this amendment (factcheck_A1.md in the session's scratchpad): the reasons above hold; its five
  points (no silent bind existed, a step's place by identity, the "who buys?" answer's stale plan, a left-out step that
  could replace the deal, the wording of f417's reach) are answered in the text above.

