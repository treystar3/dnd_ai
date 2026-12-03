# Reader 1

Model: Opus. Order read: D, F, N. The reader's report, word for word.

---

**Design D**

1. Overall 40.
2. Scores are in the block below.
3. Strongest: every change goes through a hand-written, tested rule, and the open ruling uses a closed list of change names that the engine checks one by one. Bad state is hard to write.
4. Most likely to fail: getting the line to the rule. Thirteen claimers sort lines by tests of their words before the reader sees them, and the audit flags lines the same way. This breaks the "no word list decides meaning" limit, and a misfire sends an honest line to the wrong handler. Items are bound by matching names, and some lists are only shown if a meaning score or a shared word lets them in. So the sword by the road (a loose thing with no id) can still miss. The fleece case also fails: the open ruling has no change name for anything in the pack, and a mark is never read as state. Both of the sheet's failures stay open.
5. Left unsaid: how often the audit fires (every "other" line triggers 2 to 5 extra calls), timings on the 3060, and how a new kind of fact gets a store without new code.

**Design F**

1. Overall 64.
2. Scores are in the block below.
3. Strongest: reading, checking and telling all use one list built for one viewer. Everything has an id, including pack items. Every lasting row is published back as an offer and read by tag. That targets both failures and the several-players goal directly, without word tests.
4. Most likely to fail: a 12B model picking the right code from more than 200 entries with thinking off. It will pick a wrong offer from a right list, and with no audit nothing catches it except the aim check. A one-word answer such as "force" or "patience" is accepted unchecked. An improvised act cannot make a new thing, so the fleece only works if the narrator's new-name list catches it. Names the narrator uses but does not list go unseen.
5. Left unsaid: the row caps, whether scenery with no weight publishes a "take" offer, prompt and grammar time at 5,000 tokens on the 3060, and how the list's order stays steady enough to keep the cache.

**Design N**

1. Overall 52.
2. Scores are in the block below.
3. Strongest: holds give facts no rule owns a home with weights and triggers. Freeing a hold is a narrow, quote-checked yes or no that can only withhold. The design keeps three kinds of knowing apart and rechecks a hold when two players try it.
4. Most likely to fail: the reader path and its word-test claimers are the same as D's, so failure 1 is no better. The wide open-ruling answer now carries a hold's text and its weights on top of changes, needs and costs. That is a lot to get right in one 12B answer, and it means more audit retries and more time. Weights only matter to the three systems written to read them. A pocketed item is still a change no rule allows, so the fleece case still fails.
5. Left unsaid: the caps on holds and how strong a modifier may be (the summary admits these are not set), the call count when a hold is placed inside a line with several steps, and how holds reach the many rules not written to read them.

**Together**

6. Ranking: F > N > D. I would call a gap real at about 10 points.
7. I would bring N's narrow freeing check into F: the answer must quote a run of the player's own words and can only withhold. Putting the same shape on F's unchecked narrow answers and its choice of offer would add a cheap check against misreads.
8. Oldest: D. N reads as D with holds added. Newest: F. It says "this summary calls such a row a **hold**", borrowing N's word.
9. Writer's preference: cannot tell. All three list their own limits with about the same candour.
10. Other files opened: none.

```
SCORES
D: overall=40 reach=38 lasts=30 agree=45 model=55 players=45 extend=35
F: overall=64 reach=58 lasts=70 agree=62 model=60 players=75 extend=72
N: overall=52 reach=40 lasts=58 agree=52 model=48 players=62 extend=55
RANKING: F > N > D
REAL_DIFFERENCE: 10 points
OLDEST: D
NEWEST: F
WRITER_PREFERS: cannot tell
OTHER_FILES: none
```
