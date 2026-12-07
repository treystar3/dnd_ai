# 76. The deal card: a typed trade settles on a card in the shop pane

**Status: direction and section 9 decided by the owner on 2026-12-06; nothing built.** Written 2026-12-06 on
claude/trial-62. The owner chose, between "a deal card that typed trade lines fill in" and "the pane as the only way
to trade": **"Deal card"** `[owner]`; then, on the seven questions of section 9: **"Yes, all"**, taking each
suggestion `[owner]`. The rest is the design those answers settle; the session that builds it writes its own plan
for the owner's approval first.

Marks: `[read]` read in the file named beside it, `[measured]` counted in saved results, `[mine]` my judgment,
`[owner]` the owner's words or ruling, `[open]` a question for the owner (section 9).

## 1. The idea in one paragraph

A player still types trades in their own words. The game reads the line as today, works out the exact deal (which
goods, how many, who with, the engine's price), and for anything beyond a plain purchase or sale it shows that deal
as a card at the top of the shop pane. The person traded with answers in the scene in their own voice. Nothing moves
until the player presses Settle (or types "deal"). A misread line, or an engine mistake, shows on the card before it
costs the player anything, and the player can change it or walk away.

## 2. Why

- **Most harm in market scenes is misreading.** With correct readings, harm in the market scenes fell from 38 to 9 of
  141 replays; in town and on the road it rose `[measured: c248 checks.md, provisional, 174 of 216 lines]`.
- **Trades also break after the reader.** In c247's live typed sales, 5 of 6 traced failures began in the engine: a
  repair overwrote a correct reading, a cap dropped requested sales, a minimum price could not be carried, the
  narrator was not told the amount `[read: c247 EVIDENCE.md]`. A card shows the deal the engine is about to make, so
  it catches both kinds before anything moves.
- **The pane is exact.** With the row fix the pane sold the right goods on 9 of 9 current offers `[measured: c247]`.
- **Pillar 2 stays whole.** The typed line is acted on, in the player's words; the card is its result, not a refusal
  or a pointer elsewhere `[read: GOALS.md pillar 2]`.
- **The label specification gets somewhere to go.** Its limit, excluding and terms fields have no slot in today's
  ActionIntent `[measured: c248 step 4]`; on a card they become lines the player reads and the engine checks.

## 3. What exists today

Working line at 61b06eb (play/faults), with the trial branch's differences. Checked by a survey and by me where marked.

| Part | Today `[read]` |
|---|---|
| The shop pane | One row per ware and per pack item, with the engine's price (`shop_data`, scenes/shop_actions.py:466) |
| A Buy click | `#shopbuy ware\|stock <seller> <key>`: buys one, at the price worked out at the click, not checked against the row |
| A Sell click | Sells every matching stack; built as f872 to f874 (docs/design/75_sale_click_fixes.md; the notes it began from, C:/Users/tstil/Projects/dnd_ai-trial-62/docs/design/sale_fixes_c247.md, are untracked) |
| Clicks are quiet | A receipt line and the ledger row; no narrated passage `[read: survey; unchecked whether the next turn's narrator hears of it]` |
| Opening the pane | By the Shop tab, by typing `#shop`, after each click, or when pinned (ui/gui/bridge.py:226). A typed trade line cannot open it |
| Typed buy, sell | buy goes to `on_buy`; sell to `on_sell` and `settle_sale`, which asks "who?" when several buyers fit (f822) |
| Haggling | `on_haggle` (scenes/pastime_actions.py:96): the engine rolls; a landing roll buys at once at 0.75, 0.85 or 0.95 of the price (data/rules/pastimes.yaml); a miss costs 2 trust and buys nothing. Nothing is held between turns `[read, checked]` |
| Swaps | No swap or trade kind on the working line; the owner added trade to the label kinds on 2026-12-06 `[owner]` |
| The world's question | `ask_next` (scenes/world.py:2639): one question kept in the save; the next typed line answers it first; a `#` command leaves it standing `[read, checked]`. One slot on the working line, one per character on the trial |
| Trial prior art | c131 (Buy buttons bound to the shown offer), c132 (a seller's quote kept per character, one per seller, ending at the seller's shift, accepted by typing or a click; scenes/typed_market.py, 998 lines), c182 (purchase authority). All off by default (data/rules/inventory.yaml) `[read, checked]` |

## 4. The design `[proposed]`

### 4.1 The deal

```text
Deal                                  # kept in the save, one record per open deal
    id          short id, unique in the save
    actor       the acting character's id                  # doc 45: every deal belongs to one character
    party       the other side: a person present, or another player's character (4.6)
    gives       what leaves the actor: pack lots {uid, count}, or coin {amount}
    gets        what comes to the actor: a listing {key, count}, pack lots of the other side, or coin {amount}
    kept        pack items the player said to keep ("except the green bottle"), shown on the card
    price       the engine's number, never the model's
    source      typed | haggled | pane
    words       the player's line, copied
    terms       a fingerprint of everything above that can change   # the stale check of the Sell fix
    opened      the game minute
```

A deal ends when it settles, when the player says no, when the other side leaves or their shift ends, when the actor
leaves the place, or when a new deal with the same person replaces it.

### 4.2 From a typed line to a card

```text
for each step of a typed line, in order:
    if the step is buy, sell, trade or haggle:
        deal = bind(step)                       # exact lots, the counterparty, the engine's price
        if deal cannot be made (no one sells that, nothing to sell, a minimum price the offer misses):
            the world says so in its own voice, as today; no card
        elif simple(deal):                       # 4.3
            settle(deal) now, as today, with the exact lots
        else:
            save deal; show the card at the top of the shop pane; open the pane
            the other side answers in the scene: the model speaks, the engine's numbers
            a later step of the same line that depends on this trade waits for it (label spec 5.6)
    else:
        run the step as today
```

### 4.3 What settles at once and what shows a card

A deal is **simple**, and settles at once with no card, when all of these hold `[owner: 9.1]`:

- one step, one listed ware or one pack row;
- the other side is certain (named, or the only one who trades in it);
- the posted price, with no limit, exclusion, condition or terms from the player;
- a count the player gave, or one.

Examples, from the correct-input test's lines: "buy lampoil frm wolfe" settles at once. "Sell everything in my bag
except the green bottle" shows a card. "Offer Chase ten silver flat for the charm" is a haggle (4.5).

This line is what keeps the card from becoming a confirm click on every purchase. c209 found that asking the player
to confirm in general makes valid choices unusable `[read: c247 PROJECT.md on c209]`.

### 4.4 The card

```text
+-----------------------------------------------+
|  Meroina Chase will buy                        |
|    rope x1, lamp oil x1                        |
|  You get 7 copper                              |
|  You keep: healing draught                     |
|  [ Settle ]   [ Change ]   [ No deal ]         |
+-----------------------------------------------+
```

- **Settle** sends `#deal settle <id> <terms>` and settles through the same function as a pane sale after the Sell
  fixes: the exact lots, the checked price, paid once. If anything changed, the card redraws with the new terms and
  says "That is no longer on offer." Nothing moves.
- **Change** lets the player adjust counts within what the pack and the stock hold; the engine redraws the price.
- **No deal** closes the card.
- **Typing works too.** "deal", "yes, settle it" settle the newest open card; "no", "never mind" close it (the label
  spec's cancel). A world question that is open takes a bare "yes" first.
- Every word on the card is a line a player reads: the owner reads them before they ship `[owner: standing rule]`.

### 4.5 Haggling

```text
"Five for the barrel? I'll give you four."      -> a haggle step
the engine rolls, as today
    landed:  a deal at the haggled price; the card shows it; the seller agrees in her own voice
    missed:  no card; the seller refuses in her own voice; trust -2, as today
```

The change a player sees: a landed haggle no longer buys at once; it opens a card `[owner: 9.2]`.

### 4.6 Swaps, with anyone

- **With a person of the game:** the engine prices both sides (what the person would pay for the actor's goods, what
  they ask for theirs) and shows gives, gets and the coin to settle the difference. Whether the person wants the goods
  is the world's answer, as the owner ruled for sales `[owner: key check batch 2]`. Needs a swap handler: none exists
  on the working line.
- **Between two players' characters** `[doc 45]`: one card, seen by both. Each adds goods; each presses Settle on the
  same terms; any change clears both presses; the swap happens once, inside one operation. This is the trade the owner
  asked for "especially for multiplayer" `[owner, 2026-12-06]` `[owner: 9.7]`.

### 4.7 What the narrator and people are told

- The turn that opens a card is narrated as a proposal, never as a sale: prose and state agree `[read: pillar 1]`.
- A settle click is quiet, as pane clicks are today: a receipt line and the ledger row. The next narrated turn, and
  anyone answering, hear it once, as every coin move must be `[read: GOALS.md, one purse]`. Whether that already
  happens for a quiet click is unchecked; the build tests it first.

### 4.8 What gets no card

- Gifts, donations and bribes (give): nothing comes back, so there is no deal to show. Unchanged.
- Asking a price ("what would you pay for this?") is talk. `[owner: 9.5]` It could show a **quote card** with the
  engine's real number and no Settle, so a spoken price can never be wrong (c247's tinker asked the player to pay her).

## 5. Multiplayer and the phone

- Every deal carries the actor's id; the pane is built for its viewer; another player's act between showing and
  settling is caught by the terms check `[read: doc 45 section 2, rules 3 and 6]`.
- On a phone the pane opens as a sheet over the story, and its buttons are typed lines like every pane's
  `[read: docs/design/44_phone_play.md]`. A sheet that opens by itself would cover the passage the player is reading
  (pillar 7: nothing jumps while the player reads). `[proposed]` On a phone, a small "deal waiting" mark opens the
  sheet on a tap instead; on the desktop the card opens in the side pane, beside the story.
- **Cost on the minimum card:** no new model call. The turn that opens a card is the turn the line already takes; a
  settle click calls no model `[mine, from section 3: clicks are quiet]`.

## 6. How it fits the other work `[mine]`

| Work | Relation |
|---|---|
| The Sell fixes (f872, f873, own session) | Build first: the card settles through that exact-lot, checked-terms function |
| The label specification | Its limit, excluding and terms become card lines and engine checks |
| Codex's reading work | The reader still proposes the deal; a misread shows on the card before it costs anything |
| Doc 72 | Designs no buy or sell stage yet; the Deal is a candidate input for that stage |
| c132 on the trial | Seller quotes kept per character; reuse it if the trial becomes the line `[owner: 9.6]` |

## 7. Build order `[proposed]`

After the Sell fixes, one feature each, a plan before each, in this order:

1. The Deal record and the card, for typed sales only.
2. Typed purchases.
3. Haggling onto the card.
4. Price questions: the quote card.
5. Swaps with people of the game.
6. Swaps between players, with the party work.

## 8. How we check `[proposed]`

- Replay the correct-input test's market lines with correct readings and with the game's reader: unwanted trades
  must be 0; count lost attempts and cards shown.
- Re-run c247's typed sale cases: no unwanted sale; every protected item kept.
- A short owner playtest in Parth: how many trades show a card, and whether the card feels like friction.

## 9. The owner's answers (2026-12-06, "Yes, all")

1. **The line between "settle at once" and "card"** (4.3). If drawn too wide, players click to confirm routine
   purchases; too narrow, misread trades slip through. My suggestion is the four conditions in 4.3.
   **Decided:** the four conditions of 4.3 `[owner]`.
2. **A landed haggle opens a card** instead of buying at once (4.5)? One more click, but the player sees the
   haggled price before paying.
   **Decided:** yes `[owner]`.
3. **"No deal" costs nothing** in the seller's regard? My suggestion: nothing, since the player only declined.
   **Decided:** nothing `[owner]`.
4. **A card stays open** while the player does other things, until the seller leaves, the shift ends or the player
   leaves (like c132's quotes)? Or does it close at the next typed line?
   **Decided:** it stays open until the seller leaves, the shift ends or the player leaves `[owner]`.
5. **Price questions show a quote card** with no Settle (4.8)?
   **Decided:** yes, a quote card with the engine's number and no Settle `[owner]`.
6. **Which line** this is built on: play/faults, or the trial branch, where c132 already keeps quotes per character.
   **Decided:** the same line the Sell fixes are built on, so the two stay together `[owner]`. The owner put the Sell
   fixes on the trial branch (f872, f873, branch claude/sale-fixes, plan docs/design/75_sale_click_fixes.md there)
   `[read: that session's record]`, so this is built on the trial branch too, where c132 already keeps a seller's
   quote per character. The build reads c132 first and uses its quote store where it fits.
7. **Player-to-player swaps:** build with this work, or with the party work that doc 45 puts first?
   **Decided:** with the party work; swaps with people of the game come first `[owner]`.
