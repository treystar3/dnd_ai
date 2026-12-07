# Root causes of the prose faults across the six blind plays (t1 to t6)

Sources: B\tN\logs\turns.jsonl (the shown lines), llm_calls.jsonl (the prompts and raw answers), and SRC = wt822 (db7fd88). Cites are SRC file:line.
Scans were run over every shown line of all six testers (scan.py, tagpos.py in the scratchpad; nothing written in B or the repo). "#n" = 0-based row of that
tester's turns.jsonl. Only what the record or the code shows is claimed; "not planned" means no row in docs/design/42_the_playable_hour.md, 37_prose_the_engine_backs.md
or GOALS.md names it (greps for pronoun, floorboard, hull, backslash, [ability] found nothing in 42 or 37; GOALS.md:66 and :134 state the aim only).

The checks that exist for a model's prose are these and no others (llm/gateway.py:353-392, in this order): the contract's own validators; for a person's speech a
"copied from the instructions" test and `truth.check_speech` (names not told); then for the narrator's and speakers' tasks `guard.foreign` (another alphabet) and
`guard.check`; `hygiene.problem` (engine/hygiene.py:92-117: a literal backslash-n, control characters, JSON bits, `{braces}`, codes with underscores, 'the player', square-bracket
notes, first person); `phantoms.found` (a creature not here); `purse.found` (coin told moving, data/rules/purse.yaml patterns); stiff speech. After a pass:
`hygiene.undash`, `names.mend_answer` (a misspelt name), and at the screen `hygiene.clean` which includes `names.mend_pronouns`. contracts.py has no check on narration: its
narration contract is `class Narration: text: str` (llm/contracts.py:1217-1219). Nothing compares a sentence's claim with a blow's result, a price with a price, a pronoun with
a person's pronoun, or a word with the setting.

---------------------------------------------------------------------------------------------------------------------------------

## 1. Pronoun flips

Seen: t1 #25 "providing an immovable core for Tomas to lean on. With his weight locked firm by your new form, the first wolf crowds inward ... The other two beasts flank him"
(Tomas is "they", save: pronoun they; the "his" is a dangling modifier that reads as the player's or the wolf's, and the narrator names the player in the third person);
wolves "his fangs" / "its teeth" in one paragraph (t1 notes #35); t5 #1 "darkly polished plates ... Gold filigree traces thin lines along the rim of the metal where his shoulder
meets his chest" (about Maren, who is "she", one sentence after "her breastplate"); t6 #8 "Nelwise Bolock sits hunched over her desk, his spectacles sliding toward the tip of her
nose"; t6 #10 "the baker: she, dwarf leans against his oven door ... falling over her shoulder" (the baker is female: populate_place prompt "baker ... Diswyn Thulf; female").

**Where it enters, three ways:**
* (a) The narrator is told a person's pronoun only inside a label. The PEOPLE HERE line is `{label}: {desc} Right now: {doing}` (scenes/world_prompts.py:172) and the pronoun sits in the
  description as "(she, dwarf)" (engine/truth.py:295, 300; t6 #10 prompt: "the soot-stained dwarf: the baker. (she, dwarf) A stout dwarf ... Right now: leaning against his oven door ...").
  The model copied "the baker. (she, dwarf)" into the sentence as "the baker: she, dwarf" (a label read as prose). The prompt block that does carry a rule, "WHO IS WHO (each one's pronoun and
  people: never write them otherwise)" (engine/entities.py:115), lists only the people travelling with the player: `cast_lines` takes Maren, hires, companions and captives
  (engine/entities.py:87-100); every townsperson (the baker, the clerk, the guild master, the butcher) is outside it. In the t6 #10 prompt it names Maren alone.
* (b) A model-written moment sets the doing. "leaning against his oven door with an arm raised for balance" is not in any data file (grep: none); it is the `moment` task's answer
  (turn 10, "the morning trot"). That prompt lists "baker: the soot-stained dwarf. A stout dwarf with a flour-dusted apron, thick braided beard ..." with NO pronoun at all
  (engine/moment_prompts.py:51), so the model guessed "his" from the beard. The contract's `MomentProposal` (llm/contracts.py:702-776) refuses a doing that STARTS with he/she/they
  (llm/contracts.py:745-746) and says nothing of "his" or "her" anywhere in it. The doing was then handed to the narrator as fact ("Right now: ...") and the baker kept it for the
  moment's length. (data/world/doings.yaml, the engine's own pool, is written with no pronoun by rule, file header lines 7 to 10; the moment's doings are the one place that rule is not held.)
* (c) The narrator's own slip after a correct tag (Nelwise "her desk, his spectacles", Maren "her breastplate ... his shoulder", the clerk "the halfling").

**What should have stopped it and why it did not:** `names.mend_pronouns` (engine/names.py:154-177, run at the screen from engine/hygiene.py:235) is the only pronoun check in the tree. It
(i) knows only the party's pronouns: `set_cast` is fed from the player's permanent hires (scenes/world.py:1345), so Maren and hires, never a townsperson and never the player (a "they"
needs no mending, names.py:140-142); (ii) mends only a pattern "{Name [Capitalized]} {verb}s his|himself" for a she, or "herself" for a he (names.py:164-165), so "her desk, his spectacles", "the metal where
his shoulder meets his chest" (no name before it), and the baker line (a label, not a name) never match; (iii) never reaches a "they" person (t1's "his weight"). No gateway check reads a
pronoun against a person, and the moment contract has none.

**Planned:** nothing. No row in doc 42, 37 or the owner's decisions table; GOALS.md:66 and :134 (checklist item 6) state the aim. f392/f412/f420 built who_is_who and mend_pronouns; they have not been widened.

**Fix as a class:** (1) every person the passage may name, not only the party, gets one line in WHO IS WHO with pronoun and people (built from the same `identity()` that already knows the
pronoun for any npc, engine/entities.py:70-86): the present scene's people, the person spoken to, and the player ("you"; for a "they" player, never "he"). (2) The moment prompt is given
each person's pronoun in its PEOPLE HERE lines and its contract refuses a doing that contains a pronoun ("his", "her", "their", "its") the way it already refuses a leading "he", or
the engine rewrites the pronoun from the person, as data/world/doings.yaml's rule says doings carry none. (3) One gateway check on narration, counted before it cuts (doc 42's pass, 4b): a possessive or object
pronoun that agrees in sentence with a named person or a role word and contradicts that person's pronoun is sent back once; and the PEOPLE HERE line stops using the "(she, dwarf)" shape
the model can copy as prose (give the pronoun in a "WHO IS WHO" line instead, and leave a label out of descriptions).

---------------------------------------------------------------------------------------------------------------------------------

## 2. Damage tags in the middle of a sentence, and tags that contradict their sentence

Seen: t6 #42 "fur bristling under the crackle of ozone ⟦(miss)⟧." and "fangs snap just inches from your chest without finding purchase ⟦(9 damage, bleeding)⟧."; t4 #28 "its jaws
clattering shut against the fabric of your tunic without breaking skin ⟦(12 damage)⟧."; t3 #42 "sliding off uselessly ⟦(10 damage)⟧."; t5 #31 "fangs slide uselessly across your ribs without breaking
the surface ⟦(graze, 3 damage)⟧." (t1 #39 "without finding purchase ⟦(graze, 5 damage)⟧" is a graze, so not a contradiction).

**Counts over all six (tagpos.py):** 168 figure tokens shown; 13 followed by more of the sentence (t1 4, t2 3, t4 3, t6 3), i.e. truly mid-sentence ("... a crushing bite ⟦(7 damage +2 ...)⟧ which leaves
you gasping"); 4 clear cases of the sentence saying "no harm" over a figure of damage (t3 #42, t4 #28, t5 #31, t6 #42) by a crude word list, so likely more. The tester's "ozone miss" reading is mostly the
design: the tag is meant to be the last thing before the full stop.

**Where it enters:** is the tag appended by code to a model sentence? Mostly NO: the model writes the marker. The narrator is told "Some events end with a marker such as [h2]. ... Copy each marker exactly once
... as the last thing in the sentence that tells that blow, just before its full stop: never in the middle of a sentence" (scenes/combat_prompts.py:94-96) and each EVENTS line ends "[h2]" (engine/combat.py:597). In every raw answer read
(t6 #42: ozone [h1]. / purchase [h2]. / force [h3],; #43 [h1] ... [h6]) the model puts the marker where it chooses, sometimes before a comma. `combat_scene.place_figures` (scenes/combat_scene.py:94-117) swaps each tag for its figure
exactly where it stands (`TAG_N.sub`, :29, :106-110); in the window the figure is a token with no punctuation of its own (:111, :1086), so it reads as part of the clause. CODE does insert a tag in one case:
`seat_missing` (scenes/combat_scene.py:67-92, f377) puts a tag the model left out "at the end of the sentence that shares most words with the blow's event, before its full stop"; and any tag still unplaced is appended after the
whole passage (:114-116). Both choose a sentence by word overlap, not by whether the sentence says a hit.
The contradiction is the model's: the EVENTS line for t4 #28 was "The first wolf hits you with its bite: a solid hit, you are barely touched [h1]" and the draft wrote "without breaking skin [h1]".

**What should have stopped it:** (i) for position, `voice._marked` (scenes/voice.py:157-160) only counts markers and sentences with a marker when a rewrite is compared with its draft; nothing rejects a marker not at a sentence's end,
though the prompt says never. (ii) for contradiction, nothing: `hygiene.problem` and `phantoms.found` do not read blows; the narration contract is `text: str` (llm/contracts.py:1217); `purse.found` reads coin only.

**Planned:** the contradiction is partly doc 42's 4d: "a creature told dead, fled or taken is one the fight's facts say", "a step the record holds as refused or not done is not told as done"
(docs/design/42_the_playable_hour.md:408-415), status planned; a blow told as a miss or a hit against its degree is not named in the exact or the "likely" rank there (hit/miss is not in the list). 2e (the pane, built f816)
and doc 42's recap work change the pane, not the passage. Nothing plans the marker's position.

**Fix as a class:** the engine owns the figure's place, not the model: either (a) the model writes NO markers and the engine appends each figure to the end of the sentence that
`seat_missing` already finds, fixing the order from the EVENTS list (one writer, no prompt rule to copy right); or (b) keep the markers but reject a draft whose marker is not the last thing before a full stop
(one regex on `_MARK`, a counted send-back like phantoms), and add a "a miss is told as a miss, a hit as a hit" check from the blow's degree (the facts rows doc 42 4c writes), counted before it cuts. In the window, render the token
with its own separator (a chip after the sentence), not run into the clause.

---------------------------------------------------------------------------------------------------------------------------------

## 3. Setting slips (sea words from a landlocked sentry, "floorboards" in a forest)

Seen: t3 #26 the heavy-set sentry at the watch tower: "The hull of this town isn't deep enough for people taking risks out past the perimeter without a clear heading." and #28 "The tide isn't turning on this rule";
"floorboards" in a wood: t6 #42 "electricity coils around the floorboards like thin wires" (the Greywood; the other four floorboards hits are indoors: t1 #7, t3 #35, t5 #22, t6 #36 at the guild's granary). Waves/anchor
figures in fights (t1 #25, #32, t3 #42, t5 #31, #38) and "anchor" for a person holding (t2 #35, t5 #22, #40, t6 #43) are the narrator's stock simile, not a place error.

**Where it enters:**
* The sentry's sea language is DATA given as an instruction, with the home left out. A person's first tongue is rolled by their people, not by where they live: `voice_profile.roll(rng, people)` picks the culture from
  `S["peoples"]["human"]` (engine/voice_profile.py:29-34; data/rules/speech.yaml:11, :41 "saltmarches"), and the culture's tongue "salt" (data/rules/quirks.yaml:94-100, "home: the Saltmarches on the coast", "manner: borrows the language of boats and weather for
  moods and plans without noticing") was the one drawn for a Parth watchman. So a coast-born watchman is possible by design; the fault is what reaches the prompt. The speaker's prompt (t3 turn 26 npc_conversation, both attempts) carries only the manner (the words "Saltmarches" and "coast" appear nowhere in it; quirks.py:161-166 formats home and manner, but the prompt shown has no home): "His Common, in every line and the same each time ...: borrows the language of boats
  and weather for moods and plans without noticing", under "YOUR PEOPLE: A human; Common is their second language, still being learned". The sayings ("A calm sea never made a sailor") ride with it. The model took the manner at its word, in a tower by a road.
* "Floorboards" in a forest: the combat narrator's prompt names the ground as one zone ("the deep wood (hard to see into ...)") and the weapon, and nothing else about what the ground is made of; the model reached for the stock
  word.

**What should have stopped it:** nothing in the gateway reads setting; `phantoms.found` (f701) is creatures only. Doc 42 4e is the one planned check: "a passage that names a kind of ground from the battlefield data's own zone names (a ledge,
a ridge, a rise, a gully, plus cliff, precipice, ravine) that this fight's field does not hold is sent back once" (docs/design/42_the_playable_hour.md:442-446), status planned, counting first. It is built on the zone names, so
"floorboards" and "hull" are not in its vocabulary ("incidental detail ... is left alone").

**Fix as a class:** (1) for the speech quirk, give the place-bound culture only to people whose home it is (a culture carries its `home`, and a townsperson's profile is rolled among cultures that fit the town; a coast culture is for a person
the game says came from the coast) or, when it is drawn, tell the speaker "you now live in {place}, which has no sea" beside the manner; (2) a vocabulary check of the kind 4e already designs, extended from ground names to a short per-biome "does not
belong here" list in data (indoor: floorboards, rafters, hearth in a forest; sea: hull, tide, deck, anchor in an inland place), sent back once and counted, with the place's kind taken from the scene (`place.type`, `biome`).

---------------------------------------------------------------------------------------------------------------------------------

## 4. The literal "[ability]" placeholder (t1 #23, t6 #41)

Seen: Maren, at the first wolf round: "Name an ability and who it's for: 'use [ability] on the nearest wolf', 'use [ability] on myself'." in both t1 (a Traveling Mender, support) and t6 (a Clockwork Tinker, support).

**Where it enters:** the authored line itself. data/world/mentor.yaml:122 (the `start` beat for the `support` archetype; the caster beat at :119 has the same "cast [spell]") holds the brackets as a slot nothing fills. `grep "\[ability\]"` over the
code finds no substitution. The mentor says her lines in her own words but the "WORD FOR WORD" list makes the model keep exact phrases: engine/mentor.py:738 `"you must include the words '{phrase}' exactly as written"` (the phrase is the line's
quoted command), so the model must emit "use [ability] on the nearest wolf" (t6 turn 41's request failed first on hygiene's note check, "no note to yourself in square brackets", data/rules/hygiene.yaml:58, and on the second attempt on mentor.py:738).
The two checks contradict each other and the stricter one (the exact phrase) won, the third try shipped the brackets.

**What should have stopped it:** `hygiene.NOTE` (engine/hygiene.py:50) is meant to catch exactly this and does on attempt 1; the "exactly as written" demand overrides it. A line authored with a slot should be filled by the engine before it is sent.

**Planned:** not in doc 42 or 37 (doc 42's Phase 1 gate notes list it as "prompt/code text that reached the player" in the t1 to t5 check, check_t1_t5.md section (j)).

**Fix as a class:** the engine fills any authored slot from the character before the line is given to the model or the player: "use {ability} on the nearest wolf" from the character's own prepared actives (here: Static Field), "cast {spell}"
likewise; and a data-check (engine/data_check.py) that no authored line shipped to the player or to a "word for word" list contains `[`...`]` text that is not a slot the engine fills.

---------------------------------------------------------------------------------------------------------------------------------

## 5. The stray backslash (t5 #25)

Seen: "feeling for moisture seep through your tunic where the wood meets skin.\ The air here smells less of forest pine ..."

**Where it enters:** the model wrote "\n" as two characters; the gateway rejected the first answer ("write real line breaks, never a backslash and an n", engine/hygiene.py:92-97 `"\\n" in t`), and the second answer
wrote a backslash followed by a real newline (raw call turn 23, attempt 1: `skin.\\\nThe air`), which `hygiene.problem` does not test: it looks for the two-character "\n", the control range (hygiene.py:307 `CONTROL`), and none matches a lone backslash.
`hygiene.clean` (the screen's last resort, hygiene.py:178-256) has no rule for a lone backslash either. t6 #1 had the opposite outcome: both answers carried the escape ("boot.\\n\\nBeyond them") and the arrival at Parth was lost to the written fallback "You get it done." (check_t6.md).

**Planned:** not planned (data/rules/hygiene.yaml:1-9 lists the output gate's cases; a lone backslash is not among them).

**Fix as a class:** one rule at both gates, tested on any backslash in a prose field: reject and, at the screen, remove it (a backslash is never the story's); and normalise `\n` pairs in a draft the way `undash_answer` mends dashes, so a model that writes an escape twice
is mended rather than costs the whole passage (t6 #1).

---------------------------------------------------------------------------------------------------------------------------------

## 6. A spoken or told price against the shop's (the chandler)

Seen: t6 #17: the chandler's speech "A coil of rope would be 12 copper." (right) and the narration of the same line "It sits at thirty silver pieces for a single high-grade taper" against the list: candles 6 copper (a bundle), bandage 20,
torch 8, ration 15, lamp oil 10, rope 12. t5 notes #8: prices told in a story ("Longsword 15 gold crowns, Shortsword 8, Basic Breastplate 20", not checked against any stock here); t6 #25: the tinker's "cost 26 silver and 40 copper to produce" (this one is the real stock price, spoken as a cost).

**Where it enters:** the narrator is never given wares or prices. The GAME STATE the narrator reads (scenes/world_prompts.py:160-185) holds the place, the town and PEOPLE HERE with look and doing; the stock and prices are in the interpreter's prompt and (as "FOR SALE ... quote them exactly") in the seller's own speech prompt (npc/prompts.py:328, per doc 42:123),
not in the narrator's. When the player asks "what's the priciest thing on your stall?" the engine runs a `talk` (the chandler answers, correctly) and a `look`, and the look's passage invents what is on the table and its price. The first narrate draft put "six silver pieces apiece" in her mouth;
the second, written after the "words in a mouth" send-back (scenes/voice.py:117-120), said "thirty silver pieces". Maren's "another five silver pieces" (t6 #15) is the third voice: a mentor line about a price she was never told.

**What should have stopped it:** no check reads a price. `purse.found` (engine/purse.py:90-100, data/rules/purse.yaml:20-30) is for coin told moving to or from the player. In t6 #35 it also missed a passage that does tell coin moving
("she peels away a few coins and slides them across ... towards you"): the gain patterns need "into your hand/purse" or "gives|slides you ..." with a coin right after, and `claimed()` returned '' on that shown text. The mentor's lines go through `mentor.check_figures` (a number not in the material is
rejected, t6 #6 shows it working for the guild's own figures), which has no list of the shop's.

**Planned:** doc 42 4h: "A speaker's price is held to an open quote or a listed price ... A price a person says that is no open quote's and no listed price is caught in the pass; a retry, then the quote's own line stands in place of the reply"
(docs/design/42_the_playable_hour.md:417-418, :511-512), and 4d: "every sum of coin the passage states is one the step's rows moved, the purse's balance, or a price among the scene's facts (a listed price, an open quote)" (:410-412); both status planned, both behind keys. Doc 37's f798 (the offer check on speech) was never built (docs/design/42_the_playable_hour.md:33-34). The
look/narration path is covered by 4d only if the passage is protected and the listed price is among the scene's facts; the narrator is still not given the stock, so it must be told it (or the check's "a price among the scene's facts" will reject every price it invents).

**Fix as a class:** (1) give the narrator the stall as facts when a person is looked at or asked about their goods ("FOR SALE: ... prices"), from the same list the seller speaks from, so it has something to say; (2) one gateway check on every narration and speech: every coin sum stated in a passage must be a listed price,
an open quote, or a sum the rows moved (doc 42 4d/4h), counted before it cuts; (3) widen purse.yaml's claim patterns from verb lists to "coin(s) + a verb of giving + you/your" (and "them ... towards you"), so told-but-unmoved coin (t6 #35, the Nelwise advance) is caught by the same function.

---------------------------------------------------------------------------------------------------------------------------------

## Summary table

| class | enters at | check that exists | why it missed | planned |
|---|---|---|---|---|
| pronoun flips | label-only pronoun in PEOPLE HERE (world_prompts.py:172, truth.py:295); WHO IS WHO excludes townspeople (entities.py:87-100); moment prompt has no pronouns (moment_prompts.py:51), contract checks only a leading pronoun (contracts.py:745) | names.mend_pronouns (names.py:154) | party only, name+verb+his pattern only, never "they" | no |
| damage tag | model places [hN] (combat_prompts.py:94-96); code swaps in place (combat_scene.py:94-117) and seats missing ones by word overlap (:67-92) | voice._marked counts markers (voice.py:157) | no position rule, no hit/miss check | 4d partly (contradiction), position no |
| setting slips | speech quirk rolled by people, not home (voice_profile.py:29-34; quirks.yaml:94-100); fight prompt has one zone name | phantoms (creatures only) | no vocabulary check | 4e (ground names only, planned) |
| [ability] | data/world/mentor.yaml:122; mentor.py:738 forces the literal | hygiene NOTE (hygiene.py:50) | the exact-words rule overrides it | no |
| backslash | model's escape; hygiene.py:92-97 tests the two-char "\n" only | hygiene.problem | lone backslash not tested | no |
| spoken/told price | narrator given no stock; Maren given no shop | purse.found (coin moving only) | patterns too narrow; no price check | 4d and 4h (planned, behind keys) |
