# Reader 5

Model: Sonnet. Packet: B (the design without its own list of what it leaves open). The reader's report, word for word.

---

I read only packet_B.md and opened no other file.

## Part 1. Scores

**G1: 66.** Everything has an id, and the offer list, check and briefing all come from one list. The narrator is also given the record of what changed. Nothing checks the finished prose against that record, so "he took the key" can appear with no state behind it. Scenery names the narrator invents get an id with "no weight", but it is not said how the player can enter or act on them.

**G2: 60.** "Something else", marks, crude goods and trifles give creative acts somewhere to land. Refusals come in the world's voice. The player can only aim at things already on the list. A player who invents a feature ("is there a back door?") has no path, because `what_is_it` covers only taking things.

**G3: 55.** Effects persist as rows, and failures cost something. The owner's ruling is not implemented: nothing checks whether a real tag in the scene enables a strong success. In `a2` the model chooses a row's "how hard" band, which the model should not set. Depth and room to grow are only partly there.

**G4: 40.** Generated places, people and items are not described anywhere. Only the "what is it?" answers are kept per place. Nothing stops the narrator repeating itself, and there is no similarity check.

**G5: 48.** A window of memory per person and one reply call per speaker. Nothing keeps a person's voice steady from line to line, and nothing says how memory reaches the reply prompt.

**G6: 48.** The design says very little about prose quality. The narrator ends its passage with a list of new names, which risks machinery reaching the page. Nothing is said about length, tone or scene-to-scene continuity.

**G7: 72.** The engine decides every number and state change. Choices are held to a grammar, answers are closed lists, and "what is it?" is kept. Weaknesses: "the answers are kept with the act" but "the die is rolled each time", so a failed attempt asked again gets a fresh roll. The model also sets the band of a new row.

**G8: 76.** One store, closed lists and one rule form make it extensible. Weak spots: free-text "holds" that no rule reads sit outside the rules. A new kind, tag or ending needs code in each rule that reads it.

**G9: 48.** Caps exist on rows, trifles, carried trifles and lying trifles. Quests, people, places known, marks, narrator-made scenery and provenance chains are not capped. The offer list grows to 200 or more entries, so reader cost rises as the save ages.

**G10: 60.** Per-viewer lists, "known to" and "placed by", a host that orders commits, and a place-wide "what is it?" answer are good groundwork. The shared table is missing. "One character acts at a time" and one narrator call per actor give no party turn, no shared third-person narration, no split-and-rejoin, and no rule for where a fight between players could fit.

**G11: 60.** The list order is kept stable for prompt caching, and a typical turn is 2 to 5 calls. Nothing bounds the worst case. A 15-step line whose steps each improvise can make up to 30 narrow calls plus a reader prompt of up to 5,000 tokens and a narrator pass. On a 3060 that can exceed 60 seconds. Three narrow calls per improvising step are also a serial chain.

**G12: 68.** Steps run one at a time, each in its own transaction, and a step that needs a failed one is held back. The plan is read once before any state changes, and an offer that is blocked at reading time is "not open". So "run to the log, then lift it" may be refused rather than held. The dependency rests only on the `with` codes.

## Part 2. One change each (goals under 80)

- **G1 (66 to 78):** The narrator lists the state claims it made (taken, killed, paid, found), each tied to an id. The engine compares them with the record and sends the passage back once on a mismatch. Unnamed scenery becomes enterable through a bounded "look closer" that adds a part of the place.
- **G2 (60 to 74):** Add a general "does this exist here?" question with closed answers: no, scenery, a part of the place, a way out. The engine adds a capped part of the place with an id. Its type and plausibility come from the place's kind in the data.
- **G3 (55 to 72):** Let the `a1` call also pick which listed rows or tags in the scene enable the act. The engine checks that a real enabling tag exists on a present thing. If none does, the result is capped one tier lower. The model never sets difficulty: `a2` picks a band only from a table keyed by kind and target.
- **G4 (40 to 55):** Keep an embedding window of recent passages and openers. Send the passage back once when it is too close to a recent one. Seed a per-run set of place and person traits from data tables, kept as rows.
- **G5 (48 to 65):** Give each person a voice row (traits and two sample lines, written at creation and kept) plus their memory rows. Both go into that person's reply prompt.
- **G6 (48 to 62):** Take the new-names list out of the prose, as a separate structured answer. Run a leak check for codes and ids on the passage. Keep a per-scene tone row that the narrator is shown each turn.
- **G7 (72 to 82):** Key each ruling by actor, thing, way and a state version, and keep the roll with it. Asking again returns the same result until the state changes.
- **G8 (76 to 82):** Make kind and tag handling table-driven, so a new tag maps to its reader in data. Replace free-text holds with a closed "fact" kind that the narrator reads.
- **G9 (48 to 70):** Cap the offers shown to a fixed token budget, ranked by nearness and recency, with a "more" offer for the rest. Cap scenery, marks, quests and known places, and archive untouched records out of the live set.
- **G10 (60 to 78):** Add a party scene as the holder. Each player's card reads that player's line. The host merges the plans into one ordered record, and one narrator pass writes shared third person, built for each member's knowledge. A split is two scenes.
- **G11 (60 to 76):** Add a per-line model-time budget. Merge `a1` and `a2` into one grammar-held call. Cap improvising steps per line at about four, and answer the rest in the world's voice with "not this turn".
- **G12 (68 to 80):** The reader writes an explicit "needs step N" per step. After each commit, rebuild the list and re-resolve later steps by id. Offers that depend on an earlier step stay pending instead of refused.

## Part 3. Top three

1. **Budget and cap the model work and the list (G11, G9).** Cap the offer list to a token budget by relevance. Cap scenery, marks and known places. Merge `a1` and `a2`, and limit improvising steps per line. Lifts G11 by 16 and G9 by 22, and helps G12 by 3. It costs a ranking rule, a few caps and a budget counter in state. It may make the world feel less complete when relevant offers are dropped, or when late steps in a long line get "not this turn".
2. **A party turn (G10).** Add a party scene holding the shared state. Each player's line is read on their own card, the host merges and orders the plans, and one narrator pass covers the party. Lifts G10 by 18, and G5 and G1 by 2 each. It costs a new holder type, a merge step and per-viewer narration inputs. It risks a slower table turn and more room for ordering conflicts.
3. **An enabler rule with a kept ruling (G3, G7, G2).** The model names the enabling rows or tags, and the engine checks them. The band comes from a table, and the roll is kept per state version. Lifts G3 by 17, G7 by 10 and G2 by 4. It costs one more field in the `a1` grammar and a stored ruling per act. It may under-reward clever play when the enabling tag was never written.

```
SCORES
G1: 66
G2: 60
G3: 55
G4: 40
G5: 48
G6: 48
G7: 72
G8: 76
G9: 48
G10: 60
G11: 60
G12: 68
TOP
T1: lifts=G9+22,G11+16,G12+3 | Cap the offer list to a ranked token budget, cap scenery, marks and known places, merge the two narrow calls, and limit improvising steps per line.
T2: lifts=G10+18,G5+2,G1+2 | Add a party scene as holder: each card reads its player's line, the host merges the plans into one record, and one shared third-person narrator pass is built per viewer.
T3: lifts=G3+17,G7+10,G2+4 | The model names the enabling rows or tags, the engine verifies them and sets difficulty from a table, and the roll is kept per state version.
OTHER_FILES: none
```
