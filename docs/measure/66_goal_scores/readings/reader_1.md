# Reader 1

Model: Opus. Packet: A (the design with its own list of what it leaves open). The reader's report, word for word.

---

## Part 1. Scores

**G1: 58.** The design serves this goal with one per-viewer list, ids for everything that can be named, one way of holding things, and kept "what is it" answers. Three things hold it down. Names the narrator invents become scenery with no weight. A name the narrator uses but does not list is unknown to the engine. Prose is checked only for new names, not for whether it claims takes, kills or payments that the record does not show. "In reach" is not defined.

**G2: 55.** "Something else", crude goods, other ways out of a hold and refusals in the world's voice all help. But the reader has to find the right code among 200 or more. An improvised act leaves at most one row, mark or thing. Anything that fits no closed kind becomes a mark with no weight, so the world only partly grows to hold the player's idea.

**G3: 42.** Holds with ways out give decisions some weight. The owner's ruling is not built: nothing in the design asks what real thing in the scene enables the act, or drops the result a tier when nothing does. Difficulty comes from a band or a table, not from the idea, so a clever plan and a lazy one roll the same.

**G4: 48.** Player-named trifles and crude goods add some variety. Nothing here generates places, people or threads, refusals reuse each offer's fixed reason, and nothing stops the model from repeating itself.

**G5: 45.** A person's reply is one model call, with a memory window and mood rows. Nothing stores a voice, and nothing makes the reply answer what was actually said.

**G6: 60.** One narrator call per line, a check and one send-back. The list of new names comes after the prose in the same output, so machinery can leak onto the page. Free-text labels of holds are passed through raw.

**G7: 66.** The grammar over codes, closed answers and engine-set bands are strong. Three things hold it down. The answers to the narrow questions are taken unchecked. The die is "rolled each time", and the reading is not kept, so asking again gets a new ruling. The narrator can add things to the world.

**G8: 74.** Every rule publishes offers in one form, and everything that lasts is one store with closed lists, which is real infrastructure. But each new tag or ending needs code in every rule that reads it.

**G9: 48.** Rows and trifles have caps. The list grows with what the character knows (places, wares, abilities), so the reader prompt grows as the save ages. Scenery ids, kept "what is it" answers and source records have no window.

**G10: 52.** Lists per viewer, "known to", and who holds and who placed each thing are all good groundwork. Acting as a party, shared narration and credit between helpers are not designed. "One character acts at a time" works against playing like a table.

**G11: 52.** Keeping the list in the same order helps the cache. But a 3,000 to 5,000 token list on a 3060 takes about 5 to 8 seconds to read, and two slots are shared by the reader, the narrator and people's replies. A 15-step line can call for a re-bind, a1 and a2 at each step. Picking the right code from 200 or more is doubtful for a 12B model.

**G12: 58.** Steps run in order, each in its own transaction, and a step whose offer has gone is bound again. But "a step this one needs" is not stated in the plan. The only link between steps is "the thing step N leaves", so a run that fails does not clearly stop the lift that follows it.

## Part 2. One change for each goal under 80

- **G1:** The narrator writes, as well as its prose, a structured list held to a grammar: each event it tells, as a code from the record. The engine rejects a passage that tells an event not in the record, and classes each new name with "what is it" at once. Score 70.
- **G2:** The two-stage reader from T1, with "something else" allowed to target new names the player types, classed on the spot. Score 66.
- **G3:** The enabling-thing rule from T2. Score 65.
- **G4:** Keep a window of embeddings of recent passages and replies. Send a passage back if it comes too close to a recent one. Places and people are generated with traits from data tables. Score 60.
- **G5:** Each person gets a voice row: traits from a closed list, plus one sample line written by the model and kept. The reply call is given that row, the person's memory rows and the words said to them. Score 62.
- **G6:** New names come from a second call held to a grammar after the prose, never inside it. Labels are given to the narrator as facts to tell, not as text to copy. Score 68.
- **G7:** Keep each ruling, die included, keyed by actor, offer, targets and a version of the state. Asking again returns the same ruling until the state changes. Score 78.
- **G8:** Tags work through a data table that maps a tag to its effect on each family of offers (blocks, modifies, enables). A new tag then needs no code. Score 82.
- **G9:** Define "in reach" as this place, what is carried and the known rows here. Known places and wares sit behind a family offer, and the kept answers have a window for each place. Score 70.
- **G10:** A party round. Each player's line is read on that player's own card. The engine merges the plans into one round record, filtered by who knows what. One shared narrator call writes it in third person. Help offers record each helper. Score 70.
- **G11:** The two-stage reader from T1. Score 66.
- **G12:** Each step in the plan has a "needs" field (step numbers; by default the step before). The offers are rebuilt after each committed step, and only the step that comes next is bound against the new list. Score 74.

## Part 3. Top three

**T1. Read the line in two stages from a short local list.**
- **The change:** The first call sees about 30 local offers plus about 10 family offers ("go to a known place", "buy", "use an ability"). Choosing a family opens a second call held to a grammar over just that family.
- **Lifts:** G11 +14, G9 +18, G2 +8, G12 +5.
- **Costs:** 0 or 1 extra short call, a family field on each offer, and a simple rule for what is in reach.
- **Might harm:** A choice that spans two families may go wrong, and a line can take a little longer.

**T2. Ask what in the scene enables the act.**
- **The change:** a1 also names an enabling code from the list, or "none". The engine checks that thing's tags against the kind of attempt. With "none", a strong success drops one tier, and an enabler moves the band down.
- **Lifts:** G3 +23, G2 +5, G7 +4.
- **Costs:** A few more answer tokens, and a data table of which tags enable which kind of attempt.
- **Might harm:** The model may claim enablers that do not fit. The tag check limits this.

**T3. Check the narrator's events against the record.**
- **The change:** After its prose, the narrator lists the events it told, as codes from the record, held to a grammar. The engine sends back a passage that adds or drops a change of state. New names are classed at once.
- **Lifts:** G1 +12, G6 +6, G7 +4.
- **Costs:** A few hundred tokens written per turn, and more passages sent back.
- **Might harm:** The extra writing time on the 3060, and the plain stand-in line will be shown more often.

```
SCORES
G1: 58
G2: 55
G3: 42
G4: 48
G5: 45
G6: 60
G7: 66
G8: 74
G9: 48
G10: 52
G11: 52
G12: 58
TOP
T1: lifts=G11+14,G9+18,G2+8,G12+5 | Read the line in two stages: first a short list of local offers plus family offers, then a second grammar-held call within the chosen family, with "in reach" defined as this place, what is carried and the known rows here.
T2: lifts=G3+23,G2+5,G7+4 | The improvised-act question also names the enabling code from the list or "none"; the engine checks its tags against the kind of attempt, eases the band if they fit, and drops a strong success one tier when nothing enables it.
T3: lifts=G1+12,G6+6,G7+4 | The narrator lists, as grammar-held codes, the events it told; the engine sends back any passage that adds or drops a state change, and classes each new name at once.
OTHER_FILES: none
```
