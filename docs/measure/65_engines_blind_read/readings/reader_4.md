# Reader 4

Model: Sonnet. Order read: F, D, N. The reader's report, word for word.

---

Judged only from the packet. I opened no other file.

**Design F**

- **Reach (72).** The reader can only choose a code from a list built from state. That removes word matching and name binding. Every item, part and effect has an id. Nothing is matched by word.
- **Lasts (68).** An unplanned effect becomes one row. It is shown to the narrator and published as offers. Rules read it by kind and tag. Limits: the model alone judges whether an improvised method works, and an improvised act makes at most one row. A fact no rule reads stays as text for the narrator. The tuft-of-fleece case needs the item to be a real row. It can be, because everything has an id.
- **Agree (62).** The narrator and the check both work from the same list. A new name the narrator uses but does not list is never detected. This matches the "prose says it, game doesn't" failure.
- **Model (55).** One reader call picks codes from a list that can pass 200 entries (about 5,000 tokens). That is a heavy test for a 12B. The grammar grows with the list. Prefill on the smallest card could take 7 to 10 seconds. There are fewer calls overall (2 to 5), and the cache holds if the order holds.
- **Players (72).** The list is built per viewer, and rows record holder, placer and knower.
- **Extend (60).** New effects need nothing when the closed lists cover them. Every rule must be rewritten to publish offers, and each new tag needs reading code.
- **Strongest.** One list drives reading, checking and telling, so anything nameable is reachable and what is chosen is what is checked.
- **Likely failure.** The reader choosing the right code from 200 or more entries. The design itself admits it may need a two-step choice. That adds a call and a family taxonomy that must be written.
- **Unsaid.** Row caps, how offers are ranked or trimmed, how plan steps depend on each other, and how a long line of 15 steps fits in time.

**Design D**

- **Reach (35).** Several parts of the path contradict the goals. Thirteen claimers decide by tests of the line's words. Lists are shown or hidden by an embedder score or a shared word. Pack items and ground things are matched by name. Held objects, roads and situations are never shown. A line can miss its rule before it is read.
- **Lasts (35).** Effects sit in seven separate stores. The open ruling can only use about 30 change names. It cannot touch pack items, coin or companions. Anything else is "could not be settled", which leaves a main goal unmet. Marks are not read by any rule.
- **Agree (45).** The narrator is told the record. Nothing stops prose from claiming an effect that has no store.
- **Model (40).** The reader prompt is about 4,000 tokens and mostly cached. A flagged line adds 2 to 5 audit calls. Every "other" line is flagged. Turns run 4 to 7 calls, so the 60-second limit on a 3060 is at risk. The open ruling's wide answer is heavy for a 12B.
- **Players (50).** Works per acting character, with little beyond that.
- **Extend (35).** Each new effect needs a new name, a store and reader code. Stores are many and each has its own caps.
- **Strongest.** Hand-written, tested rules for about forty common kinds make the common path dependable.
- **Likely failure.** The reader and the claimers. A claimer taking a line by word test, or a list left out by a weak score, makes the action never reach a rule that exists.
- **Unsaid.** How "repair" works, how the audit is kept from firing too often, and what happens after a refused step.

**Design N**

- **Reach (36).** Same as D. Holds add one more list the reader must reach.
- **Lasts (50).** Holds give a bounded home to facts no rule owns. They are read by the fight, road and perception. They are shown to the reader and the narrator. A rule not written to read holds will not see them. Holds cannot state what a rule owns, so an item taken into a pack still has no home.
- **Agree (52).** Holds in the narrator brief help a little.
- **Model (35).** The open ruling now also writes hold text and weights inside the same wide answer. Freeing a hold adds one narrow call, and sometimes the open ruling too. Turns run 5 to 8 calls on improvised lines. That is the heaviest load here.
- **Players (62).** Perceive and cause are kept apart, and a second attempt on the same hold is rechecked. There is no hold on another player.
- **Extend (45).** A new weight needs reading code in each rule that uses it. Hold caps and strength limits are not set.
- **Strongest.** A hold has a source, a cause and a freeing step. A rescue is credited to whoever actually did it.
- **Likely failure.** Writing a good hold from the wide ruling answer. A 12B must produce text, weight, holder code and duration correctly at once. It is also asked to judge a "free" attempt from a quote, and that call can only withhold.
- **Unsaid.** Caps on holds, the strength bands for modifiers, and how often the narrow freeing question refuses honest attempts.

**Overall**

F is ahead, but it carries unproven risk about the 200-entry list. N and D share the same reading weakness. N only adds a partial answer to the second failure.

**Ranking.** F > N > D. Two designs need to be at least 10 points apart before the gap is real. F over N clears it. N over D does not.

**One borrowed idea.** From N into F: its cause record and credit on removal. It records who freed a hold and how, so a rescue's reward goes to the right character. F records "placed by" but not the cause of the end.

**Guesses (after scoring)**

- **Oldest and newest.** Oldest is D and newest is F. D has the most patch-like parts (claimers, repair, marks). N reads as D with an addition. F reads as a redesign with one common mechanism.
- **Writer preference.** F, weakly. It is described in cleaner terms, and the others carry long lists of special cases. Its section 9 is also the frankest about risk.

**Files opened:** none.

```
SCORES
D: overall=36 reach=35 lasts=35 agree=45 model=40 players=50 extend=35
F: overall=66 reach=72 lasts=68 agree=62 model=55 players=72 extend=60
N: overall=42 reach=36 lasts=50 agree=52 model=35 players=62 extend=45
RANKING: F > N > D
REAL_DIFFERENCE: 10 points
OLDEST: D
NEWEST: F
WRITER_PREFERS: F
OTHER_FILES: none
```
