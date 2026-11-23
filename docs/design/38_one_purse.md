# 38. One purse: every coin moves through one engine function

A plan for the owner, 2026-11-22 ("Let's plan how to do one engine function that handles all coin movement"). Pillar 1 (the
prose and the engine agree), checklist item 2 (no facade), "infrastructure over patches". It follows f797 (class A of
docs/design/37), whose review found the class underneath it: coin moves in many places, and most of them tell nobody. Written
against play/faults at a18b72e. **Approved:** the owner on 2026-11-22, "I approve with the recommended answers" (GOALS.md's row).

## What the code does now

A character's coins are changed in **41 statements in 22 files**:
- **15 bring coin in:** wages and work pay, loot after a fight, rewards for contracts, arcs and dungeons, tips for a performance, a
  sale to a merchant, coin found in the field or on the road.
- **23 take it out:** prices (goods, rooms, mounts, houses and their upgrades, enchanting, training), fees (the guild's joining fee,
  a hire's fee, a companion's), fines and bail, gifts, bribes, and the upkeep of quirks.
- **3 are their own kind:** a wager (either way, scenes/pastime_actions.py), the coin lost at a death (engine/death.py), and a new
  character's starting coin (character/kit.py, made before any turn).

What each one writes (read around each statement):

| Writes | Sites |
|---|---|
| A row in the turn's record (engine/ledger.py), the one a narrator and a person answering read | 3 (a gift taken, a bribe taken, a found purse); the shop writes its rows further down the same functions |
| A purse line the player sees (console.ledger: "Paid ...", "Tips: ...") | about 10 |
| A domain event (a Gift, a Fine, a Wage) | about 14 |
| Nothing | about 18: the narrator and the people never hear of it, and the player sees only the number in the status block change |

Each site checks the purse in its own way first (or does not: engine/death.py and the wager clamp at zero), and words its own
line.

## The function

One function in engine/purse.py moves coin, and nothing else does:

```
purse.move(character, amount, why, *, who="", what="", line=None, say=True) -> bool
```

- **amount** is signed: more than 0 is coin received, less than 0 is coin paid out.
- **It refuses to go below zero** and returns False, the purse untouched. A cost the caller has already checked never meets this.
  A loss that may be larger than the purse (a death, a wager) passes `upto=True` and takes what there is.
- **why** is one of a closed list in data/rules/purse.yaml (wage, loot, reward, tips, sale, find, price, fee, fine, bail, gift,
  bribe, upkeep, wager, loss), checked at startup. It names the row and fills its words.
- **One row in the turn's record:** "received", "paid" or "given" (kinds that exist, with their stand-in lines), holding the amount,
  the why, the counterpart, and `say`: the fact the narrator and a person answering are told ("The player was paid 2 silver for the
  job at the mill; it is settled."), worded from a template per why in purse.yaml. These words go to the model only.
- **The player's purse line stays each site's own,** passed as `line`. No line a player reads changes in this work. Unifying them
  is a later step, once the owner has read the proposed lines.
- **The input's gross in and out** are kept beside `_purse_at` (scenes/world.py), so the purse check of f797 can read each
  direction, not only lines where no coin moved. **As built (f806):** `_purse_at` is the count of rows the input found, and what came
  and what left are read from the input's own rows (purse.flows); the direction in the prose is not read (the owner, 2026-11-22: "Yes
  keep the facts half"; docs/design/40).
- **Multiplayer:** it takes the character, and the row goes to that character's registers (engine/actor.py), never `self.player`.

**As built (f802):** `purse.move(character, amount, why, *, say=None, who="", facts=None, upto=False, **fields) -> int` returns the
amount moved. `say` left out takes purse.yaml's words for the direction, filled with `who`; `''` tells nobody (for coin an event
already tells). A deal settled at no coin (0, with words) is still a row. A refusal is written to the fault log. The row is written
before the coin moves, names whose purse it was (`of`), and a caller's field may not be one of the row's own keys. There is no `line`
parameter: each site prints its own purse line, as before.

## The guard

A test in tools/sim reads the game's code, as actor_632 and line_patterns_648 do. It finds every statement that changes `.coins`
outside engine/purse.py, against a count that may only fall. Two places are exempt and say why: making a character
(character/kit.py, before any turn) and a save's migration. It reaches zero exempt-free sites at the last slice, and no new code
can move coin any other way.

**As built (f805):** the guard is at zero; character/kit.py is the one exemption (no save migration changes coins). Every coin move
writes its row; three of them (a braggart's round paid after the turn's passages, an errand's coin at an intercept, the enchanter's
fee at a # answer) are on paths with no passage, so no narrator reads them yet (f804).

## The order: each slice a feature, the suite green at every step

| | What | Sites |
|---|---|---|
| f802 | The function, the guard (counting the sites still left), purse.yaml's whys, and the sites that already write rows: the shop, the gift, the bribe | 6 |
| f803 | Coin in: wages, loot, rewards, tips, sales, finds | 15 |
| f804 | Coin out: prices, fees, fines, bail, upkeep | 17 |
| f805 | The wager, the death's loss, the creation exemption; the guard at zero | 3 |
| f806 | The purse check reads what came and what left from the input's rows (the owner on 2026-11-22: "Yes keep the facts half"; reading each direction in the prose is set aside, docs/design/40 step 1) | |

f798 to f801 (the rest of docs/design/37) can go before, after or between these. They touch other code.

## What it changes, and what it costs

- **The narrator and the people will be told every coin move** of the turn, once (ledger.told marks what it hands over). That is
  the point. It also means narration prompts change wherever coin moved, so **each slice re-blesses the goldens whose requests
  change**, every row explained, as the rebless skill asks.
- **Prompts grow a little:** one line per coin move in that turn, which is rare in most turns.
- **Some events tell coin already** (a performance's tips since f797, a fight's loot under its own heads). A row's words and an
  event's words saying the same thing twice is to be avoided. Where an event already tells it, the site passes `say=False`, or
  better, the event takes its coin from the row. Each slice lists which.
- **Rollback is unchanged:** a row carries its operation's id (f462), and the character is restored by the operation's own
  rollback, as now.

## Risks

- **A site whose check differs from the function's** (the death and the wager clamp at zero; a few costs check after a quote) is
  where behaviour could change. Each slice's tests hold the old outcome for each site it moves, beside the new row.
- **The guard reads code,** so a coin change made through `setattr` or a helper would slip past it. The guard also looks for
  writes to `coins` by name, as owned_state_633 does for module state.
- **NPCs' purses are not modelled** (a bribe reads a role's wealth table): coin paid to a person is not added anywhere. That stays
  so; this work is the player's purse only.

## Questions for the owner

1. **Every coin move told to the narrator and to a person answering, once, as a fact of the turn?** Recommended: yes. It is what
   stops "coins in the hat" and "I don't take charity" at the source, and it costs a line in the turns where coin moved.
2. **Each site keeps its own purse line for now,** with a unified set of lines proposed to you to read later? Recommended: yes, so
   this work changes no line a player reads.
3. **The order above** (the function and guard with the shop, then coin in, coin out, the special kinds, then the check)?
   Recommended: yes.
4. **Before or after f798 to f801?** Recommended: after f799 (small, independent), then this, since f798's "what a person buys" and
   f800's "one outcome told once" both lean on the turn's record being whole.
