# Reader 6

Model: Opus. Order read: N, F, D. The reader's report, word for word.

---

**Design D**

D has about forty hand-written kinds of action, one open ruling with a closed list of about 30 change names, and separate stores for lasting effects.

- **Reach:** weak. Before the reader runs, thirteen claimers decide by testing the line's words, and the audit's flags also test words. Both break the sheet's "no word list" rule. Items on the ground and in the pack reach the reader as text only and are bound by matching names. Things held in the hand, roads and situations are never listed at all. "Pick up the sword" depends on name matching and on the ground list being included.
- **Lasts:** weak. A fact that fits no store becomes a mark, and no rule reads marks. The fleece case fails: the open ruling has no change name for pack items, and the fleece is not a listed thing.
- **Model:** a flagged line costs 4 to 7 calls, because the audit adds 2 to 5. That likely fits 60 seconds on a 3060 for most lines. Long multi-step lines with "other" steps may not.
- **Strongest:** every change from the open ruling is closed and checked against a target that exists and is in reach.
- **Most likely to fail:** the claimers and the name binding. A plain line taken by the wrong claimer, or an item that fails to match by name, is an honest line wrongly refused, and nothing structural catches it.
- **Unsaid:** how often the audit's re-asks actually converge, and the real turn time on a 3060.

**Design N**

N is D plus "holds": facts no rule owns, carrying weights chosen from a fixed menu and ended by a narrow "does this attempt free it" call.

- **Lasts:** clearly better than D. Pinned, tied and needing-help facts now persist and can be read. But only the fight, the road and perception read holds. Every other rule is blind to them, so the rules that do not read holds will treat it as if it never happened.
- **Reach:** the same weaknesses as D. A hold also adds one more thing the reader has to reach.
- **Model:** one wide ruling answer has to write a hold's text, choose its weights and decide whether the act works, all at once. That is heavy for a 12B model. Caps on modifier strength, hold length and hold count are not set.
- **Strongest:** the engine's guards on holds. An attempt must be checked by a roll that can fail, and a hold may not state what a rule owns.
- **Most likely to fail:** the open ruling's wide answer. A 12B model with thinking off will pick weights inconsistently, so equal acts get different weights, and the "beyond band" checks will reject or flatten many holds.
- **Unsaid:** the bands and caps, and how the reader chooses "overcome" over another kind.

**Design F**

F builds one list of offers per character, published by rules and by rows of the store. The reader chooses codes under a grammar, and everything that lasts is a row in one store.

- **Reach:** strongest of the three. The sword on the ground has an id and a "take" offer, and the grammar allows no code outside the list. There are no claimers and no word tests. Fights, open questions and companions all take the same path.
- **Agree:** best of the three. The reading, the check and the telling share one list, and names the narrator adds get ids. The design admits a gap: a name the narrator uses but does not list goes undetected.
- **Lasts:** one store that rules read by kind and tag is a good home. But an improvised act writes at most one row and cannot make a new thing. The pocketed fleece may still have nowhere to land unless scenery can be taken.
- **Model:** choosing one right code from 200 or more entries is the open risk for a 12B model. Prefill of about 5,000 tokens is fine. Cache misses when the list's order shifts will cost time on a 3060.
- **Players and extend:** a view per viewer and owner fields on every row come built in. A new rule fits one form.
- **Strongest:** reading, checking and telling all work from one list, so whatever can be named can be chosen and checked.
- **Most likely to fail:** choosing a code from a long list. The model will often pick a code that is plausible but wrong, such as the wrong one of two similar items, and the aim check will not catch it. The fallback of choosing in two steps adds a call and has not been tested.
- **Unsaid:** measured accuracy at 200 offers, the cap numbers, and whether "take" applies to scenery.

**Together**

- **Ranking:** F > N > D. A difference is real at about 10 points.
- **One idea to borrow:** take N's or D's open ruling, with its "needs" step and several checked changes, into F. That would let an improvised act make a thing, such as the fleece, through its owning rule, instead of leaving at most one row.

**After scoring**

- **Oldest and newest:** D looks oldest and F newest. N reads as D with holds added; most of its text is word for word the same. F rebuilds the whole path.
- **Writer's preference:** cannot tell. All three list their own limits candidly.
- **Other files:** none.

```
SCORES
D: overall=35 reach=40 lasts=25 agree=40 model=60 players=40 extend=35
F: overall=60 reach=65 lasts=60 agree=70 model=50 players=70 extend=70
N: overall=48 reach=40 lasts=55 agree=50 model=50 players=55 extend=50
RANKING: F > N > D
REAL_DIFFERENCE: 10 points
OLDEST: D
NEWEST: F
WRITER_PREFERS: cannot tell
OTHER_FILES: none
```
