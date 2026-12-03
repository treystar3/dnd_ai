# Reader 6

Model: Sonnet. Packet: B (the design without its own list of what it leaves open). The reader's report, word for word.

---

I opened only packet_B.md.

**Part 1. Scores and reasons**

G1 (68): One store and ids for everything, offers built from state, and a record of what changed for the narrator all help. But names the narrator invents become "scenery with no weight". Nothing says the player can go into or examine them. Nothing checks prose claims ("you pay him") against the record beyond the narrator being told the facts.

G2 (55): The grammar-held reader and the "something else" path with closed answers make refusals orderly. But only what is already on the list can be chosen. Nothing lets the world grow to hold a sensible new thing (a side tunnel, a loose stone) except taking. "This does not act on it" is the only world-growth refusal path.

G3 (55): Rows with ways out and difficulty bands give real consequences and lasting effects. The owner's ruling that strong success needs something real in the scene is not built. How hard the act is comes from a default table or the row. Rewards for creativity are mostly "a crude good or a row".

G4 (40): Generating places, people and threads is not described at all. Crude goods named by player words add a little variety. Nothing checks that narrator moments do not repeat.

G5 (40): People have a memory window and replies come from the model. There is no voice record, so nothing holds a voice from line to line. Memory feeds the reply call only loosely.

G6 (45): The narrator is told names and facts, which helps agreement. The "list new names after prose" step puts machinery in the narrator's job. Nothing serves quality, flow or the avoidance of jarring prose.

G7 (78): The engine owns the numbers, the grammar bars invalid codes, and the narrow answers are closed lists and kept. Weak spots: the die is "rolled each time", so retrying gets a new roll. The model picks the kind of effect row in the second narrow call, and the engine only checks it.

G8 (72): One list, one store and closed lists mean a new rule fits one form. Weak spots: a new kind, tag or ending needs code in each rule that reads it. The take-a-thing table is a branchy special case.

G9 (55): Rows, trifles and carry are capped. But scenery ids from the narrator, kept "what is it" answers per thing and place, and kept narrow answers per act have no cap. The offer list can reach 200 or more entries, and the prompt grows to about 5,000 tokens.

G10 (60): Per-viewer lists, known-to and holder on every row, answers recorded for the host, and nothing ruling out player-versus-player all serve it. But one-at-a-time turns do not play "the party all doing the same thing". Shared narration and splitting up are not described.

G11 (50): Grammar, stable list order for caching and short answers fit the model. But a 15-step line where steps improvise costs up to two narrow calls each, plus rebinds, plus the reader prefill of about 5,000 tokens on a card at a third to half speed. That can pass 60 seconds.

G12 (55): Steps run in order, each in its own transaction, and a step that needs a failed one is held back. But the whole plan is read once from the list as it stood before step 1. "Run to the log, then lift it" has lift shown out of reach at read time. Rebinding fires only when an offer is gone, not when one newly opens.

**Part 2. One change per goal under 80**

G1: Give narrator-named scenery a kept "what is it" ruling (placed on first mention) with the same take, examine and enter options as engine things. Check each narrator claim of take, kill, pay or find against the record using a closed-answer question. To about 80.

G2: Let "something else" with no target ask a place-level narrow question: "could this place hold X?", answers closed (yes, as scenery part / no / needs effort), kept per place. The engine adds a part with an id. To about 72.

G3: Add an enabler check. The narrow call must name the codes in reach that enable the act. The engine allows a strong tier only if one carries a matching tag from a closed list, otherwise one tier weaker. To about 72.

G4: Roll a seeded set of traits and themes from data tables when each place or person is made. Store the last N passages and compare the new passage by embedder similarity. Resend the narrator call once if it is too close. To about 62.

G5: Add a voice record per person, written once at creation from engine-rolled traits and a few example lines, kept and always sent with the reply call. Keep facts told to them in the memory window. To about 65.

G6: Take new names out of the prose: the narrator fills a separate grammar-held names field. Send the previous passage's tail and a tone line. To about 58.

G7: Keep the roll with the ruling for the same act, so asking again repeats the result. Let the engine pick the row kind from the closed lists. To about 85.

G8: Put the take-a-thing branches into a data table keyed by family and outcome. To about 78.

G9: Add a cap with oldest-first fade to scenery, kept answers and the offer list. Rank offers by relevance and cut to a top N with a "more" offer. To about 75.

G10: Make the party a holder with its own row. Build narration once from the shared record, then filter it for each viewer. Let several players' lines in one scene be ordered together. To about 70.

G11: Batch all the narrow questions for a line into one call, with a grammar listing each step. Cut the list with an embedder pre-filter before the reader. Cap improvising steps per line. To about 72.

G12: After each commit, rebuild the offers and bind later steps against the new list. If several steps need rebinding, do it in one batched call. Mark a step's need as a "requires" edge in the plan. To about 72.

**Part 3. Top three**

T1: Rebuild offers after every committed step and rebind remaining steps against the new list, batched into one call. Lifts G12 by 17 and G1 by 3. Cost: one more narrow call on lines that change the scene, plus list rebuilds. Harm: more latency, which G11 feels.

T2: Batch narrow questions per line into one grammar-held call, and use an embedder pre-filter to shrink the list. Lifts G11 by 22 and G9 by 10. Cost: some build work and one embedder pass. Harm: a batched answer lets one bad step spoil others; the pre-filter can drop a valid offer.

T3: Give scenery and place-level growth a kept ruling ("could this place hold X?"). Lifts G2 by 17, G1 by 12 and G3 by 5. Cost: one narrow call per new thing, plus stored rulings, which need a cap for G9. Harm: more state, and more chance the engine admits things that make the world feel inconsistent.

```
SCORES
G1: 68
G2: 55
G3: 55
G4: 40
G5: 40
G6: 45
G7: 78
G8: 72
G9: 55
G10: 60
G11: 50
G12: 55
TOP
T1: lifts=G12+17,G1+3 | After each committed step rebuild the offers and rebind the remaining steps against the new list in one batched call.
T2: lifts=G11+22,G9+10 | Batch all narrow questions for a line into one grammar-held call and pre-filter the offer list with the embedder before the reader.
T3: lifts=G2+17,G1+12,G3+5 | Add a kept place-level ruling ("could this place hold X?") that adds engine-owned parts and gives narrator-named scenery the same take, examine and enter options.
OTHER_FILES: none
```
