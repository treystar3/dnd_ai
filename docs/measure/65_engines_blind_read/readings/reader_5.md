# Reader 5

Model: Opus. Order read: N, D, F. The reader's report, word for word.

---

**Design D**
- **Strongest:** Every rule is hand-written and tested, and the open ruling's ~30 change names can all be checked by the engine. Nothing the model invents gets written unchecked.
- **Most likely to fail:** Failure 2. The fleece case has no home: the open ruling cannot touch the pack, and a mark is read by no rule. "Show the shepherd the fleece" will then answer "you don't have that." Reach is weak too. Thirteen claimers, the audit flags and list inclusion all decide on the line's words, which breaks the "no word list" limit. Things held in the hand or left off a list can only be matched by name afterwards.
- **Model:** 4 to 7 calls is fine for a one-step line. A flagged multi-step line adds 2 to 5 audit calls plus per-step calls. On a 3060 writing about 35 to 55 tokens a second, that can pass 60 seconds.
- **Extend:** Each new effect needs a new store and new readers, and the repair rules are patches. That is a patch-shaped design.
- **Left unsaid:** How often lines are flagged. The real failure rate of the claimers' word tests.

**Design N**
- **Strongest:** The hold gives an unowned fact a bounded, typed home that rules can read. Freeing a hold goes through one narrow, quote-checked yes/no call that can only withhold, which is a sound use of a 12B model.
- **Most likely to fail:** The wide open-ruling answer. In one grammar-bound call the model must decide works/check/changes/needs/fail and also write a hold's text and pick its weights. A 12B model will over-weight or mis-pick weights often, and the caps on weights, duration and count are not set. Only the fight, road and perception read holds, so a hold's "blocks" is ignored everywhere else.
- **Lasts and agree:** The fleece still probably fails, because "where an item is" is owned by a rule and a hold may not state it. Holds do fix many other cases, such as pinned, tied or wary. They inherit all of D's reader weaknesses.
- **Players:** Better than D, with perception split three ways and holds that may not be placed on other players.
- **Left unsaid:** Caps per holder and place. Whether a "found" change can create a carried item. How often the audit plus a hold call blows the time budget.

**Design F**
- **Strongest:** One per-viewer offer list drives the reading, the check and the telling. Everything has an id, pack items included, and nothing is filtered by the line's words. Any thing that can be named can be chosen, which goes straight at failure 1. The narrator registering new names (the sword by the road) closes the page/state gap from the other side.
- **Most likely to fail:** The single reader call picking the right code from 200+ entries, read once with no audit. The grammar guarantees a valid code, not the right one, and the aim check is narrow. A 12B model with thinking off will pick near-miss offers in crowded towns and markets. The fallback of choosing in two steps is unbuilt and costs another call. Cache reuse depends on the list keeping its order, which may not hold as the scene changes.
- **Lasts:** One store with slots, caps and closed tags is the cleanest answer to failure 2. It still limits an improvised act to one row and no new thing, and difficulty is a generic band. Whether scenery the narrator names gets a "take" offer (the fleece) is implied, not stated.
- **Model:** 2 to 5 calls with short outputs. Likely within 60 seconds on a 3060.
- **Extend:** Every rule must publish offers, which is a heavy one-time refactor but uniform after that. Caps make it flat over a long game.
- **Left unsaid:** Measured accuracy on code picking. How a list of 200+ entries is ordered and grouped. Whether scenery can be taken. The cap numbers. How the unchecked narrow judgments are bounded.

**Together**
- **Ranking:** F > N > D. A gap of about 10 points is real.
- **Borrow for F:** N's quote-check on narrow answers: require a quote of the player's own words and let the call only withhold. That adds a cheap check to F's unchecked "does this act on it" judgment.

**After scoring**
- **Oldest and newest:** Oldest D. N is D almost word for word with holds added. Newest F, a rewrite that drops the claimers and audit that D and N both carry. Low confidence.
- **Writer prefers:** Cannot tell. All three have candid limits sections of similar weight.
- **Other files:** None.

```
SCORES
D: overall=35 reach=40 lasts=20 agree=35 model=55 players=30 extend=30
F: overall=64 reach=60 lasts=68 agree=65 model=58 players=72 extend=70
N: overall=48 reach=40 lasts=55 agree=45 model=48 players=55 extend=50
RANKING: F > N > D
REAL_DIFFERENCE: 10 points
OLDEST: D
NEWEST: F
WRITER_PREFERS: cannot tell
OTHER_FILES: none
```
