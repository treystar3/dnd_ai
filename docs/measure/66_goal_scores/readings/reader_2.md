# Reader 2

Model: Opus. Packet: A (the design with its own list of what it leaves open). The reader's report, word for word.

---

I read only packet_A.md. I opened no other file and did not use the web.

## Part 1. Scores

- **G1 (world real), 60.** Ids exist from birth, there is one way of holding things, rows persist, and new names the narrator uses become scenery ids. But "in reach" is not defined. A name the narrator does not list is lost. Scenery "with no weight" cannot really be entered or used. Nothing checks that the prose's claims (taken, killed, paid) match the record.
- **G2 (DM creativity), 55.** "Something else" plus a narrow kind-of-attempt call lets the player try anything, and refusals come in the world's voice. But no answer means "cannot happen in this world", so "I grow wings" gets a kind of attempt and a roll. An improvised act leaves at most one row, mark or thing, and a wrong offer from the right list goes uncaught.
- **G3 (decisions matter), 45.** Rolls give full, partial or failed results, and failure costs something real. The owner's ruling is not built: difficulty comes from a band or a table, not from what in the scene enables the act, and no rule caps an unaided strong success one tier weaker.
- **G4 (no two runs alike), neutral.** The design covers reading and ruling, not how places, people or threads are generated.
- **G5 (people), 50.** There is a reply call, a memory window, and mood kept as a row. Nothing stores a person's voice, and nothing says what the reply call is shown, so voice and memory of what was said are left to chance.
- **G6 (writing), 65.** The narrator works from a record and the names on the list, and ids never reach it. The rule that it may use only names on the list, plus the trailing list of new names, pulls the prose toward an inventory. The plain stand-in line reads as jarring.
- **G7 (engine decides), 72.** This is strong: codes are held to a grammar, answers come from closed lists, the engine rolls, and a rule's writes are compared with what it may change. Against that, "the die is rolled each time", so asking again gets a new outcome. The narrow answers are also "taken as given".
- **G8 (infrastructure), 78.** One store, one offer list, and rules that publish their own offers make a real backbone. A new tag still needs code in every rule that reads it.
- **G9 (flat over a long campaign), 55.** Rows, trifles and memory are capped. But the list "grows with what the character knows" (200+ entries), so the reader prompt grows as the save ages. Scenery ids and records have no stated cap.
- **G10 (several players), 55.** Per-viewer lists, a "known to" on each row, and holder and placer on everything are right. But a party acting together, shared narration and shared credit are all undesigned, and "one character acts at a time" is not a table.
- **G11 (fits the card), 55.** A 5k-token reader prompt is about 8 s on a 3060 before the cache helps. A 12B model picking correctly among 200 codes is doubtful. Fifteen improvising steps could take 30 or more narrow calls. A narrator with no length limit at about 35 tokens a second can by itself approach 60 s.
- **G12 (multi-step lines), 65.** Steps run in order, each in its own transaction, offers that have gone are bound again, and "in sight but out of reach" handles the run-then-lift case. But the grammar has no field saying which step a step needs; only "the thing step N leaves" links them. So "a step this one needs has failed" has nothing to read.

## Part 2. One change per goal

- **G1, to 70:** After the prose, the narrator writes a block held to a grammar, listing each outcome it told (taken, killed, paid, found) as a record code. The engine compares that block with the record and sends the passage back on a mismatch. Each new name is classed through what_is_it as it is written.
- **G2, to 68:** The first narrow call (a1) gets one more answer, "cannot happen here", with a reason from a closed list: the body cannot, nothing here allows it, or it is beyond the character. The engine refuses in the world's voice and keeps the ruling. An improvised act may also place up to two results.
- **G3, to 65:** a1 also returns up to three codes the act relies on. The engine checks their tags and states against the kind of attempt. With a real enabler, a strong success may reach an ability's tier and the band eases; without one, the result lands one tier weaker.
- **G5, to 65:** Each person keeps a voice row made once when the person is created: speech traits from a closed list plus three sample lines. A rolling store of what was said to them keeps the last few exchanges. Both are given to the reply call.
- **G6, to 72:** The narrator is given its own previous passage and the person's reply word for word. Its list of new names goes in a separate block held to a grammar, which the engine strips. When the resend also fails, the stand-in is a template filled from the record in the scene's terms.
- **G7, to 85:** A ruling row is kept, keyed by actor, target, kind of attempt and the target's state version, holding the roll's tier. Repeating the act returns that tier until the state changes. Each a1 answer is checked against the target's tags: force on an abstract thing is refused.
- **G8, to 85:** Each tag gets a data table saying how it affects each kind of offer (blocks it, adds a modifier, enables it). The list builder applies that table once, so a new tag needs no code in each rule.
- **G9, to 75:** Distant places, wares and abilities fold into one family offer each, and a second short call picks inside the family. The list is capped at about 80 entries, and scenery ids end with their scene.
- **G10, to 70:** Add a party round. Each player's line is read on their own card against their own list. The host merges the plans into one ordered round, one narrator call writes the round in shared third person, and the engine redacts each player's view to what that character perceives.
- **G11, to 70:** Use the bounded two-stage list from G9, and batch the narrow questions for every improvised step in a line into one grammar-held call. The narrator gets a soft token budget set by the engine.
- **G12, to 80:** Each step in the grammar gets a "needs" field: step N, or none. Steps on the same target default to needing the step before. Movement offers declare their destination, which later steps must be at.

## Part 3. Top three

1. **Bounded two-stage reading, with narrow questions batched.** The list is capped; distant places, wares and abilities fold into family codes that a second short call opens; all improvised steps share one narrow call. Lifts G11 +15, G9 +20, G12 +5, G2 +3. Cost: about one extra short call on some lines, plus a small change to the list builder. Harm: a line that crosses families may need both stages, or may bind to the wrong family.
2. **A plausibility and enabler answer in the improvisation call.** a1 returns the kind of attempt, or "cannot happen here" with a reason, plus up to three enabling codes, and the engine applies the tier rule. Lifts G3 +20, G2 +13, G7 +3. Cost: no new call, a larger grammar, a tag check. Harm: the 12B model may answer "cannot happen here" too readily, which refuses fair ideas.
3. **Kept rulings for rolls.** A ruling row keyed by actor, target, kind of attempt and state version stores the outcome, and a repeat returns it until the world changes. Lifts G7 +13, G3 +5. Cost: one row per attempt, capped and ending with the scene. Harm: a fair retry after the situation really changed may be blocked if the state version misses that change.

```
SCORES
G1: 60
G2: 55
G3: 45
G4: neutral
G5: 50
G6: 65
G7: 72
G8: 78
G9: 55
G10: 55
G11: 55
G12: 65
TOP
T1: lifts=G11+15,G9+20,G12+5,G2+3 | Cap the offer list by folding distant places, wares and abilities into family codes opened by a second short call, and batch all improvised steps' narrow questions into one grammar call.
T2: lifts=G3+20,G2+13,G7+3 | The improvisation call also answers "cannot happen here" with a closed reason and names up to three enabling codes, and the engine applies the tier-weaker rule when none enable it.
T3: lifts=G7+13,G3+5 | Keep a ruling row per actor, target, attempt kind and state version that stores the roll's tier, so repeating an attempt returns the kept outcome until the world changes.
OTHER_FILES: none
```
