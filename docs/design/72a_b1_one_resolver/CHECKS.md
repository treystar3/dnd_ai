# The checks of doc 72a

Kept apart from the document so that it is not edited to record them. Each fact check was made by a fresh
`plan-reader` helper with the code open (Sonnet, by the project's rule for helpers that only read). Each report is in
this folder under the name given.

The bar (the owner, 2026-12-03): a fact check that finds no false claim, then one fresh reader who finds no must-fix,
both on text not edited since. After that the text is frozen, and changes are numbered amendments.

| Check | What it read | The script's output made again | Right | Close | Wrong | Not checkable |
|---|---|---|---|---|---|---|
| `FC_B1` | The first text, whole | The same, line for line | 20 | 15 | 4 | 1 |
| `FC_B1b` | The text after the first corrections: every changed line, and the script against the pseudocode | The same | 32 | 15 | 3 | 1 |
| `FC_B1c` | The text after the second corrections: every changed line, and one pass for sections that disagree | The same | 33 | 8 | 1, in this file and not in the document | 1 |

## What each found wrong, and what was done

**`FC_B1`.**

- A possessive's "s" was counted as a word, so "the seer's cowl" picked an archmage's raiment (counted twice in the
  report). A word of one letter is now dropped; the case is in FACTS 8.
- A sentence said `targets.targets_for` lists a shop's wares. It does not. Corrected.
- A pointer to a note that was not there. Removed.

Among its fifteen near-misses were four that changed the design: a titled item lost to a plain one (the title is now
kept out of the name); two stacks of one thing were reported as a tie (now left out of `also`); `ws.can_store` is not
a pure read (now said); the census missed `inventory.pick_up` (now counted, 57).

**`FC_B1b`.**

- A stack could be listed twice in `also` when the best pick was a different thing. `also` is now checked against
  everything already in it; the case is in FACTS 8.
- "Five small functions": there are six. Corrected.
- My account of the first check miscounted its findings. It is replaced by this file.

Among its fifteen near-misses, one changed the design and five more changed wording or tests. The one: `whole_words`
gives up more than one case. A short word that is only the end of a longer name ("sword" for a longsword) finds
nothing under it. That is now measured (FACTS 10) and put to the owner (section 9, item 3).

**`FC_B1c`.** Its answer to "is any statement in the changed lines false?" was no. Its one wrong finding was a
sentence of this file (the count of near-misses that changed the text), corrected above.

## The text is frozen from here

The document as `FC_B1c` read it, unchanged since:

- `72a_b1_one_resolver.md`, sha256 `086546c89fd57a3e8c74d0a631740a088db65de53c82c3c9eed1826f55bc44a6`
- `72a_b1_one_resolver/FACTS.md`, sha256 `d9b6c4c89ab0e82a6ebacf0f8f628f2f3206cc2fbea03359ae7ea6a80fee051c`

## Amendments waiting, not applied

`FC_B1c`'s near-misses. None is a false statement. They are held back so that the fresh reader reads the text the
check passed.

| | Where | What is off | The amendment |
|---|---|---|---|
| A1 | 0.1, item 1 | "two of them one line long": `item_ref` and `same_lot` are each one expression, written over two or three lines | Say "a single expression each" |
| A2 | 3.1 and 9, item 3 | "she leaves it" picking the silverleaf when matched loosely is true (the check ran it) but FACTS 8 prints only the strict result | Add the loose run of that line to the script |
| A3 | 3.1 | "handed sword as a name, the rule finds the longsword" holds for a pack whose only sword it is (FACTS 8). On the big pack "sword" gives the shortsword, the first of three that tie (FACTS 10) | Say "in a pack whose only sword it is" |
| A4 | 4 | "four that show a limit": one row shows a limit (the griffon down); the other three show ties and a case with no change | Say "one that shows a limit and three that show what stays the same" |
| A5 | 4 | "a spell": the thing the case names is an ability | Say "an ability" |
| A6 | 2 | The mark `[checked: the test's own header]` is not one of those defined in 0.3 | Define it, or write `[checked]` |
| A7 | 3, the tie line of `resolve` | "r is not same_lot with best_ref or with anything already in also" can be misread | Say "neither best_ref nor anything already in also is same_lot with r" |

## Where it stands

The fact-check half of the bar is met for this text. The fresh reader's half is recorded below when it is done.
