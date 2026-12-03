# Reader 3

Model: Sonnet. Packet: A (the design with its own list of what it leaves open). The reader's report, word for word.

---

I opened only packet_A.md. No other file, folder or web page.

## Part 1. Scores

- G1 (68): Ids for everything and one list for the reader, the check and the narrator keep prose and state close. Scenery the narrator invents has "no weight" and is classed at an unsettled time, so something the narration names may not be enterable. Nothing checks that the prose matches the record. The narrow-answer results are unchecked.
- G2 (62): "Something else" plus a closed list of effects lets sensible acts land, and refusals use the world's voice. The reader can only pick from the offer list. An act leaves at most one row, mark or thing, and the "does this make sense" answer is taken on trust.
- G3 (55): Rows with ways out, bands and crude goods give real depth. Difficulty comes from a table by kind of attempt, not from the idea. Nothing implements the owner's ruling that a strong success needs a real enabler in the scene.
- G4 (55): Generated places, people and items vary, and the narrator is free. Nothing guards against repeated wording. Refusals reuse each offer's fixed reason text. Crude goods have a single grade.
- G5 (45): Replies come from the model, and people have a memory window. Nothing covers voice stability, what a person is told, or how memory is written and read. Replies are 0 or 1 call with no stated brief.
- G6 (45): The design says little about prose quality. The narrator must list its new names after the prose, so a missed or leaked name can put machinery on the page. A single send-back is the only guard.
- G7 (70): The engine owns state, the grammar blocks invented codes, and answers are kept with the act. Narrow answers are unchecked and a wrong offer can pass the aim check. The die is rolled again each time, which breaks "asking again never gets a new ruling".
- G8 (75): One store, closed lists and a standard form for a rule make additions mostly data. A new kind, tag or ending needs code in every rule that reads it. The "mark" fallback is a quiet patch route.
- G9 (55): Rows, trifles and carried items are capped. The offer list grows with everything the character knows, "in reach" is undefined, and known places and rows have no cap. Turn cost therefore rises with the save.
- G10 (58): The list is built per viewer, and every row records holder, placer and knower. Party play, shared passages, shared credit and shared narration are undesigned. One-at-a-time commits do not make a party act together.
- G11 (62): A typical turn of 2 to 5 calls is fine, and the 1,000 to 5,000 token read costs seconds. The worst case of 15 improvising steps is unbounded in calls. Picking one code from 200 or more offers is doubtful for a 12B model, and the design admits it.
- G12 (68): Steps are ordered, each is its own transaction, and a dependent step is held back. Dependency exists only where the reader wrote a "with step N" link. Offers are built before step 1, so later steps often need rebinding, and each rebind costs a call.

## Part 2. One change each (goals under 80)

- G1 (to 78): Classify every name the narrator adds at the time it is listed, using the same what_is_it call. The result is a real entry with a family and a way to take it, so it can be entered or acted on. Give each narrator passage a closed-list audit: for each record fact, "stated / contradicted / not mentioned". A contradiction triggers the existing send-back.
- G2 (to 75): Let an improvised act's result leave up to three rows or things when the narrow answer asks for them, with the engine capping the total. Also make "grow the world" a closed answer: a new part of a place that is added as a real child of the current place, with an id.
- G3 (to 75): Ask the narrow call a closed question: "which listed row, thing or tag in this scene enables this act?" The engine gives the top tier only when the code it names has a matching tag. Otherwise the result lands one tier weaker. The band then comes from the enabler's own band.
- G4 (to 68): Store a short list of recent opening phrases and refusal wordings per place. Pass it to the narrator as "avoid". Give refusal reasons as tags, so the narrator words them instead of reciting stored text.
- G5 (to 65): Store for each person a voice row of a few traits, plus a written one-line memory per event they witnessed, bounded by the window. Pass both to the reply call and to the narrator.
- G6 (to 62): Give the narrator the names with display forms only, never the codes. Have the engine strip or reject any code-shaped token and any unlisted name before showing the passage. Have it write the new-name list first, then the prose.
- G7 (to 80): Key each ruling on (actor, target, kind of attempt, world version) and store the outcome tier with it. Repeating the act replays the stored outcome until the world changes. Make the narrow answers pass a second check: reject any that name a holder out of reach, then ask once more.
- G8 (to 82): Make kinds, tags and endings data-driven. A rule declares which tags it reads, and the engine rejects any row whose tag no rule reads, so there is no silent mark fallback.
- G9 (to 75): Define reach as what is perceivable now, plus a fixed top-N of known places and rows chosen by recency. Cap the list at a fixed number of entries and drop the rest to a lookup the reader reaches through a general offer.
- G10 (to 72): Add a party record (members, shared place, one shared passage). Run one narrator call per party turn from the record, and show each viewer only the facts their own character can perceive. Let a party step be several characters' steps in the same line.
- G11 (to 72): Set a model-time budget per line. Narrow calls for steps past the budget default to "does not act on it" with a plain stand-in. Also do the two-step shortlist the design already names.
- G12 (to 76): Have the engine compute dependencies from state: a step "needs" an earlier step if its offer's open condition read something that step changes. Rebind calls then come only where needed.

## Part 3. Top three

1. **Enabler tag for improvised acts.** The narrow call names the enabling real thing in the scene from a closed list of codes. The engine gives the top tier only if the code's tag matches. Lifts G3 +20 and G2 +5. Costs no extra call, since it goes in the existing narrow question, plus one data field per row. It may make creative acts feel tier-capped if the model names enablers poorly.
2. **Shortlist the offer list.** Define reach, cap the offers at about 40, and choose them by the embedder's similarity to the line, with the general offers always kept. The reader sees only that shortlist. Lifts G11 +10, G9 +20 and G2 +3. Costs embedder calls (cheap) and a reach definition. It could drop the right offer, so keep a "see more" general offer.
3. **Classify narrator names and audit the passage.** Classify every added name at once, and check the record against the prose by closed-list audit. Lifts G1 +10, G6 +17 and G7 +5. Costs one narrow call per new name and one audit call per turn. It might trigger send-backs that add time.

```
SCORES
G1: 68
G2: 62
G3: 55
G4: 55
G5: 45
G6: 45
G7: 70
G8: 75
G9: 55
G10: 58
G11: 62
G12: 68
TOP
T1: lifts=G3+20,G2+5 | The narrow call names a real enabler from a closed list of scene codes, and the engine gives the top tier only when that code's tag matches.
T2: lifts=G11+10,G9+20,G2+3 | Define reach and cap the offer list at about 40, chosen by embedder similarity to the line, with the general offers always kept.
T3: lifts=G1+10,G6+17,G7+5 | Classify every narrator-added name at once and audit the passage against the record with a closed-list check before it is shown.
OTHER_FILES: none
```
