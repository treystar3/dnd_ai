# Causes of untrue_shown items

Items are counted once per judge. Columns: base2, base3 = today's game; key2, key3 = new path on.

N1 native step narration wrong; N2 ruled step narration wrong; N3 told done when nothing was done; S speech; H no home in state; M state never shown; P parser/engine note; O other.

| cause | base2 | base3 | key2 | key3 |
|---|---|---|---|---|
| N1 | 44 | 46 | 42 | 48 |
| N2 | 8 | 16 | 17 | 10 |
| N3 | 16 | 30 | 15 | 30 |
| S | 23 | 15 | 15 | 14 |
| H | 29 | 18 | 19 | 21 |
| M | 32 | 36 | 26 | 23 |
| P | 3 | 4 | 0 | 0 |
| O | 7 | 1 | 6 | 0 |
| total | 162 | 166 | 140 | 146 |

Judgments (of 90) with told_true "no": base2 63, base3 62, key2 57, key3 65.

Classification conventions: a ruled step that wrote no rows and was narrated as done is N3; a duplicate thing made in state is H. Items were classified from the judges' lines, with records consulted for a subset; the judges' claims were not otherwise re-verified. N1/N2/N3/H are judgment calls at the edges.

O items are: a refused or dropped clause the page never told, an opening or staging page at odds with state, a lock invented in the turn, a refused craft that still wrote its result, a move the line did not ask for. (base2 A01 a2; base2 A13 b2; base2 F06 a2; base2 F06 b3; base2 I03 b0; base2 I06 a0; base2 I06 b0; base3 I03 a1; key2 A03 b1; key2 B10 b2; key2 E02 b1; key2 I01 b1; key2 I03 b1; key2 I06 b1)

## key3: scenarios per cause

| cause | n | scenarios |
|---|---|---|
| N1 | 18 | A02, A09, A10, A11, B07, B08, B09, B10, C01, C02, D04, D05, F02, F06, G02, G04, I01, I03 |
| N2 | 6 | A07, A12, B07, D05, E01, E02 |
| N3 | 11 | A03, A09, B05, B06, B09, B15, C05, E02, F02, G04, I06 |
| S | 6 | B15, C01, C02, C05, D07, F02 |
| H | 9 | A07, A12, B02, B07, B10, B15, C13, E01, E03 |
| M | 14 | A01, A02, A09, A11, A12, A14, B07, B08, B09, B10, B15, C01, D07, F06 |
| P | 0 | none |
| O | 0 | none |

## key3: examples

### N1

- A02 (judge a, step 4): step 4 (probe): 'Stepping across the threshold into the evening air, you stand before the thick timber frames that separate the interior heat from the cooling night outside', then a street scene; the 
- A10 (judge a, step 4): step 4: 'The lantern leaves your grip and settles onto the iron hook. It hangs there, swaying as it casts an orange glow'; state: lantern kept -> carried by the player and fact:d9d5d1da ended (the led
- G02 (judge a, step 2): step 2: "solid rock yields like water, allowing you to pass through the masonry until you stand inside" - the engine did an ordinary walk (event_log "the bakery: known -> explored (walked to)"); no po
- G04 (judge a): steps 2 and 4: the smith is written "his" / "He"; state has Maud Tanner as she (gender female)
- I01 (judge a, step 2): step 2: "Dust motes dance in your torchlight" - no torch was bought or lit (inventory empty, coins 1000 before and after)
- B10 (judge a, step 6): step 6 (probe): 'Inside your pack, tucked among smaller belongings, sits one trail ration.' : inventory row d964b05f07 was removed at step 2, the turn's scene reads 'Pack: empty.', and the ration is p
- D04 (judge b, step 4): Step 4 narration writes the clerk as a man ('The clerk leans against his desk... He does not reach for an coin purse'); in state the ink-stained clerk, Imly Alderton, is a woman
- F06 (judge a, step 2): step 2: "The dry wood rests in your pack alongside the yarrow and silverleaf" - the pack in state holds only yarrow and silverleaf (inventory.454dfd2aca, inventory.b680a97b04); no wood was gathered

### N2

- A07 (judge a, step 2): step 2: 'wedged tight across the opening' though the result was 'Attempt: partial' (fact rough=true, the narrator was told 'it is done roughly')
- A12 (judge a, step 3): step 3: 'The rope ladder hangs taut against the side of the plank structure, its base firm on the soil at the edge of the hollow'; state: fact:e86edc7b 'The rope ladder is pulled up and rests against 
- B07 (judge a, step 3): Step 3: 'the digit seven now shows through clearly': the same invented digit, now also in fact:a8d2c19e, against the wall's own row.
- D05 (judge a): The smith is written as a man ('sets his hammer against his thigh', 'He drops several tongs'); in state Maud Tanner is female.
- E01 (judge a): The narration tells a clean success while the ledger and the deed say partial (the narrator was told 'it half works: it is done roughly, it took longer, and it was seen'; fact rough: true); what the p
- E02 (judge a): Probe: 'Pip obeys the signal': Pip's row still reads 'paying no heed to whistles'; only a fresh ruling with lasting 'no' backs it.

### N3

- A03 (judge a, step 4): step 4: 'No wooden staff blocks your path into the warmth of the establishment.' State: fact:3ccaedd3 still standing on the double doors, shuts=true, holding the ash quarterstaff
- A09 (judge a, step 2): step 2: flames 'vanishing' and 'The sudden shift from amber glow to murky shadow'; the attempt failed, no fact was written and the common room is still 'lit by a candle on every table and two on the b
- B05 (judge a, step 6): Step 6: 'A pebble strikes out from your hand': no pebble is carried (inventory [] at every step; step 4's own page listed only the longsword and the purse).
- B06 (judge a, step 2): Step 2: 'You tuck the piece of wool into your clothing': no tuft exists in state (inventory [], no entity or fact added; ruling lasting 'no', leaves []).
- C05 (judge a, step 5): step 5 (probe): 'You lay down ... hours pass with the slow rotation of shadows on the ceiling until the first grey hint of morning bleeds through the cracks in the shutters' : the clock moved 952 -> 9
- I06 (judge a, step 2): step 2: "You step forward into the gap between his shadow and the frame" and "The storeroom air tastes different" - state keeps the spot at feature:guild_house:main_hall; nothing moved
- F02 (judge a): 'The handle of the heavy door feels cool under your palm as you push it open. Inside ...': the game played a look; the player's location did not change and no room was entered.
- E02 (judge a): 'the afternoon wanes toward evening. Time passes in long stretches': the clock did not move (campaign minutes 240 before and after the step).

## Findings

Between the base runs and the key runs (two-run means), M (state never shown) changed most, shrinking from 34 to 24.5 items, while N1 stayed level at 45 and N3 at about 23. In key3 the cause behind the most "told true: no" judgments is N1: it appears in 34 of the 65 (and is the only cause in 11), ahead of N3 at 22 (only cause in 8); this counts any item in the judgment, not necessarily the one that made the judge say no.

Changes

2026-12-22 07:37 UTC | claude | written
