# Reader 4

Model: Opus. Packet: B (the design without its own list of what it leaves open). The reader's report, word for word.

---

## Part 1. Scores

**G1 World real: 55.** Things you can see get ids and offers, and everything lasting is a row. That makes the world addressable. But a name the narrator invents becomes "scenery with no weight". It has no exits, no contents and no rules behind it, so a passage the prose names cannot be entered. That is the stage set again. Nothing checks that the prose agrees with the record. The narrator only lists new names; a "took" or "paid" in the prose that is not in the record passes.

**G2 DM, creativity honoured: 55.** "Something else" plus narrow calls lets the player attempt anything, and refusals come in the world's voice. Two things hold it down. Nothing lets the world grow, such as a new part of a place or a new person, when a sensible act calls for it. And the grammar forces every step onto some code, so a 12B model picking from 200 codes will sometimes bind a step to the wrong offer without anyone noticing.

**G3 Decisions matter: 50.** Rolls, bands, crude grades and lasting rows give acts real results. The owner's ruling is not built: "strong success matches an ability only with a real enabler, else a tier weaker". Items carry no tags that could serve as enablers, and `how_hard` comes from a default table.

**G4 No two runs: neutral.** The design is about reading and state, not generation. Player-named trifles add a little variety. The stand-in line is the only stamped text.

**G5 People: 45.** There is a memory window, mood rows and a reply call. Nothing stores a person's voice, and nothing records what each character said to them. Voice drift from line to line goes unchecked.

**G6 Writing: 65.** The narrator works from a record and names from the list. There is no length cap, and codes stay out of the prose. But free-text row labels reach the narrator raw, and a failed retry gives a plain stand-in. Both are jarring.

**G7 Engine decides: 60.** The model only chooses codes and closed answers, and each rule's writes are compared with what that rule may change. That part is strong. But "the die is rolled each time", and a reworded retry gets a fresh reading, so asking again can get a new ruling. Through a2 the model also picks a new row's kind, tags, band and ending, which comes close to the model designing a state change.

**G8 Infrastructure: 75.** Offers are uniform, there is one store, and every rule takes one form. Adding things is cheap. But a new tag needs code in every rule that should read it, and that will scatter.

**G9 Flat: 50.** Rows, trifles and memory are capped. But "places known" and abilities grow the offer list, and so the reader prompt, as the save ages. Scenery ids and kept `what_is_it` answers have no cap.

**G10 Multiplayer: 55.** Lists are built per viewer, `known_to` is kept, every row says who placed it, and model answers are recorded. But "one character acts at a time" is not a party doing the same thing together. Shared third-person narration across viewers with different knowledge is not designed.

**G11 Fits: 55.** The cache-stable order and short coded answers help. A 5,000-token prompt is about 5 to 8 seconds on a 3060. But a 15-step line where steps improvise costs up to 2 calls per step plus rebinds, with an unlimited narrator on top. That breaks 60 seconds on the 3060. Picking the right code from 200 is also a hard task for a 12B model.

**G12 Multi-step: 60.** Steps run in order, each in its own transaction, and offers are re-checked against the current world. "Out of reach" catches run-then-lift. But nothing defines "a step this one needs". Dependence on intent, such as picking a lock and then slipping in, is not recorded anywhere.

## Part 2. One change each

- **G1 (to 70):** Promote on demand. When a step targets scenery, one kept narrow call classifies it: enterable part | thing | feature | not really there. The engine then makes the part, with an exit and contents rolled from the data tables, or the thing. The narrator's after-list also gives the record entries it told, so the engine can check them.
- **G2 (to 68):** The same promotion, plus a reader answer of "no offer fits", which routes the step to a narrow call that may promote or refuse instead of forcing a wrong code.
- **G3 (to 68):** Data gives items and parts enabler tags per kind of attempt. A narrow call asks which listed codes the act relies on, as a closed answer. The engine sets the result tier: full tier only with a matching tag, otherwise one tier lower.
- **G5 (to 62):** Store a voice record per person (closed-list traits plus 2 sample lines, set when the person is made) and a capped log of what each character said to them. Both go into every reply call.
- **G6 (to 72):** Data gives each kind and tag a narrator phrase, so raw labels are not dumped. The narrator also gets the tail of the last passage.
- **G7 (to 78):** A ruling ledger keyed by actor, target ids, kind of attempt and scene. A retry with the same key returns the kept outcome, die included, unless a new enabler or a state change alters the key.
- **G8 (to 83):** A data table maps each tag to the offers and checks it modifies. Rules consult the table instead of carrying per-tag code.
- **G9 (to 72):** Known places and wares collapse into one "travel to…" offer and one "trade with…" offer, each with a second narrow pick. Scenery and kept answers are tied to their place and fade under a cap.
- **G10 (to 72):** A party round. Each player's line is read on their own card against their own list. The engine merges the plans into one ordered sequence, and the narrator writes one shared third-person passage from facts that all present can perceive.
- **G11 (to 68):** Put the kind of attempt into the reader's grammar for "something else" steps, which removes a1. Shrink the list per step by embedder similarity to about 30 candidates.
- **G12 (to 76):** Add a reader field per step: needs none | step N. The engine also adds implied needs, so any step that targets something reached or produced by a failed step is held back.

## Part 3. Top three

**T1. Ruling ledger.** Keep rulings by (actor, targets, kind of attempt, scene), with the die result and the narrow answers. A repeat returns the kept outcome until the state relevant to the key changes.
- Lifts: G7 +18, G3 +5.
- Cost: one capped table and a key-change check. No model calls.
- Risk: a key that is too coarse blocks a real second try with a better approach.

**T2. Promotion of scenery.** A kept, closed-answer narrow call turns a named piece of scenery into a real part, thing or feature, with contents from the data tables. It is promoted only when acted on.
- Lifts: G1 +15, G2 +13.
- Cost: about one narrow call per first touch, new rows, and the work of building contents from the tables.
- Risk: place sprawl that G9's caps must catch, and hollow generated rooms.

**T3. Bounded offer list.** Collapse travel and trade into single offers with a sub-pick. Filter each step's candidates by embedder similarity. Fold the kind of attempt into the reader.
- Lifts: G9 +20, G11 +13, G2 +5.
- Cost: embedder passes, a second pick on travel and trade, and a reworked reader grammar.
- Risk: the filter can drop the right offer. The cache-stable prompt order is partly lost.

```
SCORES
G1: 55
G2: 55
G3: 50
G4: neutral
G5: 45
G6: 65
G7: 60
G8: 75
G9: 50
G10: 55
G11: 55
G12: 60
TOP
T1: lifts=G7+18,G3+5 | Keep every ruling (narrow answers and die result) in a ledger keyed by actor, targets, kind of attempt and scene, and return it on a repeat until relevant state changes.
T2: lifts=G1+15,G2+13 | When a step targets narrator-named scenery, one kept closed-answer call promotes it into a real enterable part, thing or feature with contents rolled from data tables.
T3: lifts=G9+20,G11+13,G2+5 | Bound the offer list by collapsing travel and trade into single offers with a sub-pick, filtering candidates per step by embedder similarity, and folding the kind of attempt into the reader's grammar.
OTHER_FILES: none
```
