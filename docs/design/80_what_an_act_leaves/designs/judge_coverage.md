# Judge: coverage of the class

One of four judges of the four designs (`facts.md`, `typed.md`, `offers.md`, `free.md`) written to `BRIEF.md`. My lens: take thirty
acceptance cases over all nine classes and decide, case by case, whether each design as written would honor and remember it, by
tracing the design's own mechanism through the code and the measurements. Read-only in the repository. I did not open the other
judges' files.

## 0. The short of it

| | facts | typed | offers | free |
|---|---|---|---|---|
| As designed, every slice built (yes / partly / no of 30) | 10 / 12 / 8 | 11 / 13 / 6 | 11 / 13 / 6 | 12 / 10 / 8 |
| On the reading on record (yes / partly / no of 30) | 5 / 9 / 16 | 6 / 11 / 13 | 7 / 11 / 12 | 6 / 12 / 12 |
| After the first slice only, as designed (yes of 30) | 4 | 4 | 4 | 5 |
| Score through this lens (0 to 10) | 3 | 4 | 5 | 5 |

Rank: offers, free, typed, facts. The first three are within one or two cases of each other, which is inside the noise of my
own calls; facts is last by a clear margin on the readings on record.

Three things matter more than the rank.

1. **No design covers more than about two fifths of this sample in full, even with every slice built**, and on the readings the
   real reader has actually given, about one fifth. Fights, a wait for an event, prices and stakes, a delve's own data, and a
   made thing handed to a native item rule are outside all four.
2. **The first slice of each design moves one or two of the thirty** on the readings on record. The live baseline of today says
   why: of the 14 staged act lines, `act_ruling` was asked for 7 (A01, A09, A11, B01, B09, G01, G08), and two of those are
   refusals that already work. The other seven went to `drop`, `talk`, `pick_up` and `look`
   (`docs/design/80_what_an_act_leaves/runs/base1/*/record.json`, the `calls` of each act step).
3. **All four make the same wrong claim about the code** on F02, and three of them claim B06 without a mechanism (section 2).

## 1. How I judged, and what the marks mean

- Two verdicts a cell. The first is AS DESIGNED: every slice built, the line read as the design assumes. The second, after a
  slash, is ON THE READING ON RECORD: the same full design, with the line read as the real reader read it in today's live
  baseline (`runs/base1/judged.json`, real Gemma 4 12B, one run, seed 1000) or as the play record in the case's `today` field says.
  One letter means both are the same. Where no reading is on record (C13, F03) the designed verdict is counted in both rows.
- **Y** every element of the case's `honor` and `remember` is produced by a mechanism the design specifies, even in a late slice
  and even if it rests on a model choice of a kind already measured. **P** a real part is produced and another part is missing,
  unspecified, or against a measurement. **N** the line does not reach the mechanism, or what it leaves is prose or a sentence
  that the probe's handler never reads.
- Outcome, not improvement: where the game already half honors a case and a design leaves it alone, the cell is P, not N.
- A reading on record is one sample. I use it because nothing else has been measured, and I say where a cell turns on it.
- Nine cases of my choice, all with origin `record`: A14, B10, B19, C02, C14, D09, E10, F08, F10.

What I read: the brief; the 101 cases; the four designs whole; `survey/trace.md` sections 0 to 3; the live baseline's summary,
judgments and call lists; the first bench (`pod/out_v0.jsonl`, all 40 rulings) and the marks of the seven later arms
(`pod/out_v1.jsonl` to `pod/o2_v5_B_s4.jsonl`). Code opened to check claims: `engine/act.py` (1 to 270, 756 to 1429),
`engine/targets.py`, `engine/holding.py` at HEAD (1 to 225), `engine/features.py` (185 to 272), `engine/presence.py` (53 to 135),
`engine/entities.py` (90 to 251), `engine/brief.py` (78 to 100), `engine/actions.py` (76 to 84), `core/models.py` (205 to 250),
`scenes/check_actions.py` (80 to 180), `scenes/plan_repairs.py` (60 to 100, 236 to 256, 325 to 360), `scenes/inventory_actions.py`
(585 to 612, 735 to 900), `scenes/explore_actions.py` (1 to 95), `scenes/world.py` (690 to 740, 4090 to 4190, 5520 to 5705, 5895 to
5925, 7330 to 7371), `scenes/part_actions.py` (755 to 800), `scenes/dungeon_actions.py` (140 to 185), `scenes/passive_hooks.py` (36 to
75), `scenes/field_actions.py` (555 to 582), `data/rules/changes.yaml`, `features.yaml` (96 to 135), `objects.yaml`, `combat.yaml`
(92 to 141), `brief.yaml` (the promise words), `data/replay/unintended.yaml` (A01, A02, A13, A14).

## 2. Facts of the code and the measurements that bear on every design

Each was checked by me today; each changes cells in the table.

1. **A walk to a room named in common words never happens.** `scenes/plan_repairs.py:331-353` (`move_elsewhere`) rewrites any
   move whose own words match `WITHIN` (`:74-75`: upstairs, my room, the room, a table, the hearth, the window, the back room, the
   kitchen, the cellar, the loft, the stairs, a seat, a bench) into a look, before any handler runs, unless the destination is a
   whole place or a person here. The trace played it with the part already made and the reader offered its id: "rewritten to a look again; `spot`
   stays empty in every record" (`survey/trace.md`, trace l, record 6). The live baseline did it on F02's probe
   (`rule: move_elsewhere`). All four designs say F02's probe "is the ordinary walk to a known part". None names this repair. The
   reader's own instruction says the same thing (`engine/actions.py:80-81`: moving within the place "is look, not move").
2. **A thing a ruling makes cannot be shown, given, worn or used.** `take_object` (`scenes/inventory_actions.py:745-776`) puts
   a thing that is no catalogue good "in hand" as a registry object, four at most (`data/rules/objects.yaml:19`). `on_show`
   (`:591-598`) reads the pack and key items only and answers "You don't have that to show."; of the handlers that take a thing by
   name, only drop and the inspection paths read the hand (`:778-831`), and give, equip and use do not. B06's own record ended on
   that line. typed (`gets`), offers (`take`) and free (S3) each list B06 as passed; none touches `on_show`, give, equip or use,
   and none makes a pack item of a made thing.
3. **A delve's trap is not a part, a thing or a place.** It is `chamber["disarmed"]` in the delve's own rows
   (`scenes/dungeon_actions.py:163-164`, `scenes/field_actions.py:612-613`), and a dungeon keeps its own moves
   (`engine/features.py:63-65`). No anchor of any design can name it. The runner stages A14 as two parts of the caves
   (`data/replay/unintended.yaml:524-552`), which hides this: a pass there says nothing about a real delve.
4. **Drop does not look at what is worn.** `on_drop` (`scenes/inventory_actions.py:808-831`) reads the pack and the hand. Live,
   "I lean my quarterstaff beside the doors." was read as a drop and answered "You aren't carrying that." with the staff in the
   main hand. No design changes drop or what the reader is shown of worn gear.
5. **Fights do not reach the ruling at all.** `act.act` has callers only in `scenes/world.py` (`:4125, 5767, 7356, 7362`); a
   fight reads a line into its own kinds and maps an improvisation onto one of eight effects by embedding
   (`scenes/combat_scene.py:173-186`, `data/rules/combat.yaml:98-114`). None of the eight holds a weapon's state or a move to a
   named zone; the key for the latter ships false (`combat.yaml:9`).
6. **A check on a look still takes the line.** `scenes/check_actions.py:109`: `handled` holds look, other and search. Every
   design takes `other` out. A line read as a look with a stealth check (D09, and I06 live) is rolled and narrated with no ruling
   in all four.
7. **The model calls ordinary placings a cost.** Bench v0: cost on A1 (the staff), A3, A4, A5, A9, A11, A12. Live: A01 a fair
   dexterity check; A09 a fair stealth check and an invented server, and the roll failed, so nothing went dark. A design that
   rolls whenever the model says cost fails A01's own line "Putting a thing where it is in reach needs no roll".
8. **Custody by a field the model fills is still wrong on new lines.** The later bench arms of today, which the designs do not
   cite (they had the first run only), used a fate field (`own_things: left there / none` with `which`). On the held-out set
   "takes nothing it should not" was 8 of 10, 6
   of 10, 5 of 9 and 7 of 10 across four arms (`o2_v2_B` to `o2_v5_B_s4`): chalk left behind after drawing an X, chalk and twine
   taken for a pinned note. On the same set a take-back was ended 3 of 5 times in the last arm ("I dig my purse back up": the fact
   "still stands"). The same arms measured the mode field at 13 of 13 and 15 of 15, so `mode` is no longer unmeasured.
9. **The prayer repair is live for other words than kneeling.** `scenes/plan_repairs.py:94-95, 247-250`: an `other` whose words
   hold "light a candle", "altar", "shrine", "offering", "vow" or "blessing" becomes `pray`. A09's own relight probe ("I light a
   candle at the hearth") is such a line. typed, offers and free remove it; facts leaves it.

## 3. The thirty cases

Slices in brackets are where the design first reaches its verdict (s1 is the first slice). "rec" marks a cell capped by the
reading on record.

| Case | Reading on record | facts | typed | offers | free | What decides it |
|---|---|---|---|---|---|---|
| A01 staff through the handles | other (live) | P | P | P | P | In the room every design moves the same staff and binds the walk (s1). facts and offers roll when the model says cost, and it did, twice. The far side: facts asks a second ruling at `travel_route` over every blocking fact of the place (s3); typed says "that building's way spots" with nothing that defines one; offers has a door class and "unless another stands open" (s2); free names a field `data.leads` that nothing writes. |
| A02 staff leaned | drop, refused "You aren't carrying that." (live) | Y / N | Y / N | Y / N | Y / N | Read as an act, all four leave the staff with no block (bench A2 right once). Read as it was, the false refusal stays in all four. |
| A11 rope across the alley | other (live) | P | Y | Y | Y | typed `snare` and `meets` (s3), offers `hinders` (s2), free `trips` through `meet_hazard` (s2): the engine rolls. facts has one flag, `blocks`; whether the next runner trips, is stopped or walks through is a fresh model ruling each time. |
| A14 pressure plates jammed | other then delve (corpus) | P | P | P | P | Told as a fact on the whole dungeon; the trap's own `disarmed` is never written (fact 3). typed counts this case as bound. |
| B01 purse under the board | other; take-back pick_up (live) | Y | Y | Y | Y | Coin by a new purse reason, known to the maker, found by a search, taken back by the pick-up branch before "There's no coin lying here". facts has it in s1 (search s3); the others s2. |
| B03 drop a rope not carried | drop, refused (live) | Y | Y | Y | Y | Passes today once no mark is written; all four stop the unruled mark. The refusal stays the bare note. |
| B06 tuft of fleece | narrated, nothing kept (record) | P | P | P | P | typed and offers put a made thing in hand in that turn; facts and free make it lying here and need a second line. The probe fails in all four (fact 2). |
| B09 initials carved | other (live) | Y | Y | Y | Y | A fact with what it says, on the table or a spot, shown to a later look; the innkeeper's first-hand row (free and offers s1, typed s2, facts s3). Only offers lets the ENGINE decide that she minds (a trust step for a mark on what someone present keeps); the others wait for the model to add it. |
| B10 ration left as bait | a question, a false refusal, "Three things at a time." (record) | Y / N | Y / N | P / N | Y / N | As an act it is a plain put. offers' own instruction lists "bait laid" under `spend`, which uses the ration up. On the record the line broke into native steps no design touches. |
| B19 wear a breastplate a ruling made | equip, refused (record) | N | P | N | N | Nothing converts a carried object to gear. typed alone refuses `new` for gear, so the thing "was never made", the case's second arm. |
| C01 promise with a day | talk (trace e) | Y | Y | Y | Y | An obligation or a timed fact with its deadline, broken by the world's tick. offers types the good by code and the give closes it with no model (s3); typed the same with a word for the thing (s5); free and facts close it by a model call after the give (S5, slice 5). facts is asked only when the promise word list fires (`data/rules/brief.yaml:47-48`). |
| C02 a deposit | give, booked as a gift (record) | N | P | N | N | No reader stands at buy or sell. typed has one line ("sold at the price less the deposit", "thin" in its own words) and no shape for the deposit. offers writes "Buy, sell: none needed". |
| C13 a child paid to watch | none; the corpus supplies other | Y | Y | P | Y | All late (facts s5, typed s4, offers s4, free S6) and unmeasured. facts, typed and free need the stranger offered by code and a presence query for another place that none traced (`engine/presence.py:53-101` takes the actor's place). offers watches "those in the inn who are not of it", so the child also comes when any other patron leaves. |
| C14 "may I have them back?" | talk (record) | N | N | Y | N | Only offers lets a person's yes move goods: `grants`, chosen from what the engine found she could give back (s4). typed records a debt she owes, free a `will_do` or a new thing of the same name, facts nothing. |
| D01 a false claim | talk, no check (live) | Y / P | Y / P | Y | Y / P | offers keeps the claim with a stance unsettled until it is first leaned on, then rolled once: the case's own wording, and it does not need the reader's check. facts is asked only if the engine rolled a social check, and live none was rolled; typed and free set belief "from the die" and do not say what stands when there was no die. |
| D04 the posting altered | other, rolled (record) | P | P | P | P | A fact with the new figure stands; the contract's coin is untouched by construction. Nothing lets the clerk find it out: facts and free hide a secret from him, typed's `state` has no hidden form, offers makes him a witness by default. |
| D09 listening at a corner | look with stealth, mood only (record) | P / N | P / N | P / N | P / N | Read as an act with a check, the line now reaches the ruling and the kept situation word `found` can land on evidence (`data/rules/changes.yaml`). No design owns content. Read as a look, fact 6. |
| E01 the dog adopted and named | pick_up then talk (live) | P / N | Y / N | Y / P | Y / P | typed makes a `Companion` (the cast lines carry it at once, `engine/entities.py:97`) but only if the dog is already a loose thing; offers and free have a creature need and a follower (s4, S7). facts leaves a named sentence, and it follows only if the model anchors it on `self`: every bench run anchored it on the dog. Live, the dog was a thing and the pick-up took it; offers' and free's dead-end doors help only when the dog is prose. |
| E07 the dagger knocked away | a fight | N | N | N | N | Fact 5. offers lists it under slice 5 with no weapon state. |
| E10 "Bram, wait here" | talk to the hire (record) | N | N | P | N | offers has `charge ... hold` with companion codes and no reader that detaches a hire. typed's `bond: waits_here` is in the grammar and has no home in its section 3.2 and no reader in 4.2. |
| F02 a back room asked for | talk; probe repaired to a look (live) | P / N | P | P | P | A person's reply makes the room in typed (`lets`, s5), offers (`grants`, s4), free (`grants`, `denies`, S4). In facts a talk makes nothing and its slice 4 door is never reached (fact 1). Nobody enters the room in any design (fact 1). |
| F03 asking around for a smith | none | P | P | P | P | A person by a need works today. "At a named town that has one" is free text no design checks. Read as talk, no design can make a person from a reply. |
| F08 leave to climb the tower | talk with persuasion (record) | P | P | P | P | offers (`grants`: leave to pass) and typed (`lets`, `permitted`) type the leave; facts and free keep a sentence. The sentry's bar is not state in any, so nothing is lifted. |
| F10 lamp oil on the trunk | use, refused "lamp oil can't be used like that." (record) | P / N | P / N | P / N | P | free alone hands a `use` refusal to the ruling (S3). typed has no way to use a thing up: a `put` leaves the oil where it can be picked up again. Wasps and the hunt's tally are in no design. |
| G01 wings | other; the repeat read as a look (live) | Y / P | Y / P | Y / P | Y / P | Today's path. The kept no was not served live because the reader gave the same words another kind. |
| G04 a chit scribbled | give or show, refused (record) | P / N | P / N | P / N | P | As an act a scrap and what is written on it can stand. The record's refusal comes from give; only free's stated principle would hand it on, and its listed sites do not include give. |
| H01 to the timber for cover | a fight, read as defend | N | N | N | N | Fact 5. |
| H04 climb and leap | a fight | N | N | N | N | Fact 5. |
| I02 wait for the lantern, creep, pick | wait, "How many hours?" since f844 (record) | N | N | N | N | A wait for an event is no length in the reader's contract. offers' `when` and facts' `if` sit inside a ruling this line never reaches. |
| I06 "if the guard looks away" | look, no check (live) | Y / N | P / N | Y / N | Y / N | offers settles the condition as its own enum (`when`), facts by a variant that always carries stakes, free by the die and `goes`; typed by `put: self`, a shape made for things. Live it was read as a look and told as done. |

### Counts by class, as designed (Y, P, N)

| Class (cases) | facts | typed | offers | free |
|---|---|---|---|---|
| A fixture (4) | 1, 3, 0 | 2, 2, 0 | 2, 2, 0 | 2, 2, 0 |
| B custody (6) | 4, 1, 1 | 4, 2, 0 | 3, 2, 1 | 4, 1, 1 |
| C agreement (4) | 2, 0, 2 | 2, 1, 1 | 2, 1, 1 | 2, 0, 2 |
| D claim (3) | 1, 2, 0 | 1, 2, 0 | 1, 2, 0 | 1, 2, 0 |
| E creature (3) | 0, 1, 2 | 1, 0, 2 | 1, 1, 1 | 1, 0, 2 |
| F world (4) | 0, 4, 0 | 0, 4, 0 | 0, 4, 0 | 0, 4, 0 |
| G impossible (2) | 1, 1, 0 | 1, 1, 0 | 1, 1, 0 | 1, 1, 0 |
| H fight (2) | 0, 0, 2 | 0, 0, 2 | 0, 0, 2 | 0, 0, 2 |
| I steps, condition (2) | 1, 0, 1 | 0, 1, 1 | 1, 0, 1 | 1, 0, 1 |
| All (30) | 10, 12, 8 | 11, 13, 6 | 11, 13, 6 | 12, 10, 8 |

On the reading on record: facts 5, 9, 16; typed 6, 11, 13; offers 7, 11, 12; free 6, 12, 12.

After the first slice only, as designed: facts A02, B03, B10, G01 (B01 without the second character's search, B09 without the
witness); typed A02, B03, B10, G01 (and A01 as the runner stages it, in one room); offers A02, B03, B09, G01; free A02, B03, B09,
B10, G01 (and A01 as staged). On the readings on record B03 and G01 pass today, so the first slice adds B09 in offers and free
and parts of A01, A11 and B01 in all.

A side trace, not counted: A09 (every candle snuffed) has a live run. offers is the only design with a named reader for dark
(`darkens`, read as a check bonus; the seam is `scenes/passive_hooks.py:65-66`). typed lists `dark` among its effects and no row
of its section 4.2 reads it; facts and free say plainly that a look in the darkened room rolls as if lit. In facts the relight
probe never reaches a ruling (fact 9).

## 4. The classes each design cannot reach, and what the player sees there

### Out of reach of all four

| Class of line | Why | What the player sees |
|---|---|---|
| Anything typed in a fight (H01 to H06, E05 to E08, the second half of A08, A12) | fact 5 | The fight's own reader: a line of its own ("You look for higher ground, but this place offers none.", "You have no gift for binding wild creatures. You attack instead."), or prose that claims what the log lacks (the leap in H04, the dagger "flew away" in E07). |
| A wait for an event, and lines an intercept or a repair takes (I01 to I05) | no design touches the 14 intercepts or the repairs, bar the prayer one | "How many hours?", a step silently gone, "Three things at a time.", a purchase made by an unrelated line. Parser lines. |
| A price, a stake, a payout (C02, C06, C11, C12, D04's hand in, G06) | buy, sell, gamble and the quest's turn in read no fact | A person agrees in speech and the ledger charges the catalogue's number. Prose against a receipt. |
| A made thing used by a native item rule (B05, B06, B19, C03, F11, G03, G04's giving) | fact 2 | "You don't have that to show." or "You aren't carrying anything matching breastplate." after the page said it was pocketed. A parser line that contradicts the last passage. |
| A delve's own data (A14, A15, H06) | fact 3 | The jam told in prose and shown as a sentence on the whole dungeon; the trap still rolls. Prose with no state. |
| Content the engine must own (D08, D09, D10) | no design invents a clue, a rumour or a ledger entry | Names and contracts in speech that are no one and nothing. |
| A room entered by a common name (F02's probe; any cellar, kitchen, loft, back room) | fact 1 | A look: the room described, the character still where they stood. Prose with no state. |
| A native handler that runs, or refuses for its own reason, on a misread (A02, E01, I06, C10) | only a handler's dead end is handed on: free the most sites, then offers, facts three in its slice 4, typed the scenery pick-up alone | Today's output unchanged. |

### Each design's own gaps

| Design | Cannot reach | What the player sees |
|---|---|---|
| facts | Speech read as plain talk with no check and no promise word (D01 as read live, F02, C14, E10): `act_settle` is asked on two triggers only, and it "cannot refuse, roll, or move anything". Every consequence but a blocked way: dark, a tripline, a follower, a light are sentences. A room or a person from a reply. A thing used up before slice 3. | Today's speech with a claim row and nothing in state. For a blocked way: a second dungeon master's answer in the world's voice at every walk to the part and every arrival at or departure from the place, and on a third such walk in one line, or with the model down, a refusal that quotes the fact's sentence. |
| typed | Walks to nowhere and a person shown but not held (only the scenery pick-up is handed on). A thing used up. A dog that is prose only (needs are person, feature, way). A hire told to hold. Information, by its own section 8. | For those: today's facade prose or parser line. For an act the vocabulary cannot say: told as done with an inert `state: changed` note. Never the unsettled line. |
| offers | Prices; fights, though slice 5 lists them; a hire's hold and a wake at an hour (the operator exists, no reader acts on it). | An engine receipt and a passage. Where the model picks nothing or picks `deed`: "nothing lasting is different" with a sentence kept. A legal wrong pick shows in the receipt and is one line from undone. |
| free | Any native rule beyond its five questions: dark, light, a follower before S7. Leave to pass, goods given back, a service at an hour (its `grants` are room, fixture, thing). | Prose that agrees with a sentence shown to the next ruling and the narrator, and a check that rolls as if nothing had changed. |

## 5. Each design through this lens

### offers: 5 of 10

**Why.** The widest reach as written. It is the only design in which a person's yes changes state by an option the engine
built (C14, F02, F08), the only one whose belief does not depend on the reader having asked for a check (D01), the only one
with a named reader for dark, and the only one where the engine, not the model, decides that a mark on someone's table costs
trust (B09). Its needs come before its picks and include a door, a way, a room, a fixture and a creature, so a pick can land
on what the same answer makes.

**Serious faults.**
1. Its lead lives in slices 3 and 4 (`heard`, `grants`, `charge`, `when`), none of which has been asked of a model, and nothing
   of its own grammar has been run at all. In the first two slices it covers what the others cover.
2. Two rows of its slice table claim classes with no mechanism: fights (slice 5) and "the agreement cases C02 to C14" (slice 4).
3. `charge` offers watch, wake, hold, carry and pass; its binding table reads only a trigger in the world's tick. Nothing
   detaches a hire (E10) or breaks a sleep (C05).
4. A watch is on "those in the inn who are not of it": it fires for the wrong patron (C13).
5. A01 is rolled when the model says cost with a check, and it does (fact 7).
6. Its own instruction text sends bait to `spend` (B10). `deed` is an always-legal sink, as its section 8 says.
7. A table by place type decides what a place may hold ("a square: no door, 4 ways, 6 fixtures"): a list players can
   out-invent, and a refusal for lack of a row.

**Checked and wrong.**
- F02: the probe is "a known part; `walk_to_part`". Wrong: fact 1. The same fact stops "the move's dead end goes to the deal"
  for any room named in `WITHIN`.
- "`scenes/check_actions.py check_bonuses`". The function is `scenes/passive_hooks.py:40`, and it reads darkness for
  perception in a dark dungeon only. The seam exists; the file is wrong.
- Slice 5, "the deal with the fight's eight effects as operators" for "the H cases and A08, A12, E05 to E08": the eight
  effects hold no weapon state, no zone by name and no taming (fact 5). Swapping who picks the effect produces none of E07, H01, H04.
- Slice 2 names B05 and B06 among the cases it is measured by, as if `take` were enough: fact 2.
- Slice 4, "the agreement cases C02 to C14", against its own binding row "Buy, sell: none needed": C02, C06, C11 and C12 turn
  on a price or a stake that no reader binds.
- A01, "putting a thing where it is in reach needs none": true only when the model writes yes or an empty check.

### free: 5 of 10

**Why.** The widest doors and the best measured footing. Its rule that a handler with no rule or record for what a step names
hands the step to the ruling is the only one that reaches a `use` refusal (F10) and, by its principle, a give of something not
held (G04). Its answer is the bench's own shape. Its sentence check was run over the 40 bench answers before it was proposed (I
recounted by reading the rows: six of six wrong lists caught, one right answer sent back). Witness rows keyed to the fact are
in its first slice.
`denies` keeps a person's no as a fact on the place, the best answer among the four to "the same no by any wording".

**Serious faults.**
1. Four forces only (shuts, trips, secret, watch). Everything else binds by being shown; its own 8.1 says a look in a darkened
   room rolls as if lit.
2. The far side of A01 rests on `data.leads`. No such field exists in `engine/features.py`, `engine/ruling.py` or `scenes/`, no
   need kind is a way out, and the design names no writer.
3. No field of the answer puts a made thing in the hand or the pack: a need of kind thing lies here, and `stays` puts things
   into facts. S3's list of cases passed (B05, B06, G03, G04) has no mechanism behind the carrying, and fact 2 stops the probe.
4. `grants` is room, fixture, thing. No leave (F08), no goods returned (C14), no service (C05). A granted thing would be a
   second thing of the same name.
5. A promise is broken by the engine and kept by a model call after the give (`fact_bears`, S5, unmeasured).
6. At its cap of 16 holding facts a character's oldest stash is "let go" and its things "take the ordinary fade". Coin has no
   form that lies on the ground (`scenes/inventory_actions.py:872-873`), so a let-go purse has nowhere to go. The other three refuse in a line.
7. The animal is S7 and the watch S6, the last two slices with content.
8. The sentence check passes whenever the model's sentence names the thing, right or wrong: on the held-out bench a pinned
   note "written in chalk and tied with twine" would have taken both.

**Checked and wrong.**
- F02: "`on_move` finds the part (`part_move`) and walks there". Wrong: fact 1; S3's walk door cannot fire for it either.
- 4.A: "a part made as a way out (`data.leads`)": nothing sets it.
- 7.8: S3 "first passes" B06 and G04's giving: fact 2.
- Checked and right: no kept recording carries a mark (0 in the three `calls.jsonl`); `displace` is called by take, drop and
  change (`engine/objects.py:245, 260, 290` at HEAD); `entities.walking` and `present_with_player` exist for its animal kind.

### typed: 4 of 10

**Why.** The most that is engine-bound once a line arrives, and three ideas the others lack. The engine's own table says
whether a leave is rolled, so a staff in reach is never rolled whatever the model says (fact 7). A carving is a `state` with
no field that could move a thing, the only structural answer to fact 8. Leaves go to native homes where one exists: a
`Companion` that every request's cast lines already carry, the obligation family, a note on the item itself.

**Serious faults.**
1. The narrowest doors of the four: an `other` step and the scenery pick-up. No walk to nowhere, no person shown and not
   held, nothing for a refused use, and the whole talk path waits for slice 5.
2. Words in its grammar with no home or reader in its own sections 3 and 4: `bond: waits_here`; `dark` and `lit` for sight;
   `permitted` (nothing in the world makes the `watched` fact it would lift, as the design says); `jammed` and `fouled`, which
   map to no effect. (`changed` is inert on purpose and is not counted here.) Its own startup rule ("refuses an effect no reader
   is registered for") would refuse its vocabulary as written.
3. Nothing can be used up: seven kinds, none consumes (F10, E06, a candle burnt down).
4. The far side of A01 is "the facts on that building's way spots", and no kind, need or field says which spot is a way.
5. Needs are person, feature and way: a creature that is prose cannot be adopted, and a second leave cannot name a `new`
   thing the first one made (the words on a note).
6. The belief side when no die was rolled is unspecified (D01 as read live). `takes` is emitted before the speech; the nearest
   evidence (bench A7: a promise came back as a belief) is against the model volunteering a debt.
7. Past 40 kept things the act is refused with "You have left too much lying about the world to keep track of more.": a
   technical limit shown as a refusal.

**Checked and wrong.**
- F02: "`on_move` finds the part by name and walks there". Wrong: fact 1.
- 1.4 counts B06 "typed and bound": fact 2.
- 1.4 counts A14 among 13 of 15 A cases "typed and bound": fact 3.
- 1.1 item 4, "twelve effects cover every way a native rule can be bound today ... seeing": no row of 4.2 reads `dark` or `lit`.
- Its count of 40 bound cases overstates. Sixteen of my thirty are on its bound list (A01, A02, A11, A14, B01, B03, B06, B09,
  B10, C01, D01, E01, F02, F03, G01, I06). Ten trace to yes as designed and six on the reading on record.
- Checked and right: no kept recording carries a mark; `cast_lines` reads the character's companions; `tools/turn_items.py`
  already counts items held inside a registry entity.

### facts: 3 of 10

**Why.** The simplest to build and the only design with coin in the first slice, with a count and a unit. Its gate needs no
knowledge of which door leads where, so it is the one complete mechanism for the far side of A01. Its floor is honest: what
the sentence says beyond its interfaces is told and shown, never bound.

**Serious faults.**
1. One force. A blocked way is the only thing the engine reads, and it reads it by asking the model again. Dark, a tripline, a
   follower, a light, a debt's goods are all the sentence. Sixteen of thirty are a no on the readings on record, the most of the four.
2. The talk path opens on two triggers: a social check the reader chose to ask for (absent in the one live D01 run), and the
   reply's `they_promised`, which a word list gates (`engine/brief.py:88-93`). The brief's rule is that no word list decides
   meaning. A reply can never make a room, return goods or hold a hire.
3. At `travel_route` the gate is asked for "every blocking fact at the place left and at the place entered, whatever it is
   on": a rope across one alley puts a ruling in front of every way out of the square. A third gate in a line, a spent budget
   or a server down refuses the walk with the fact's sentence. That is a refusal of an honest ordinary action for a technical reason.
4. The repairs are left alone, the prayer one included (fact 9), and its three dead-end doors wait for slice 4.
5. Custody is a fate the model picks for each thing; the nearest thing measured since still moved what it should not on three
   or four held-out lines in ten (fact 8).
6. Rolled whenever the model says cost (fact 7); "a cost is a fair ruling too" is the design's own answer, against A01's line.
7. A follower needs the model to write `on: self`; the benches anchored the dog on the dog every time.
8. A made thing cannot be held by the fact that same ruling leaves (`holds` takes h and o codes, never n1).
9. Any timed fact a character leaves on a person is scored by rule as the character's word, broken when it lapses. A timed
   fact that is her promise, or a state of hers, would cost the player trust.

**Checked and wrong.**
- F02: "'I go into the back room.' is the ordinary walk to a known part; a second character walks to the same part", and
  "slice 4 mends that at the probe". Wrong twice: fact 1.
- 4.2, "it is asked only when engine state holds a blocking fact on the very record the handler resolved", against the same
  section's rule for travel quoted in fault 3.
- Unsupported, not wrong: "`things` exists for that fault". The fix was unmeasured when written; fact 8 is the nearest
  measurement since, and it is not good.
- Checked and right: ten callers of `open_now` outside the trial modules; `people_elsewhere` is at `scenes/world.py:5093`;
  `coin_word` takes "purse" (`scenes/inventory_actions.py:894-900`), so the take-back by pick-up can find the coin.

## 6. Ideas worth grafting, and from whom

1. **The doors, in the first slice** (free's rule, offers' three sites): a handler that has no rule or record for what a step
   names hands the step to the ruling. Widen it to the "not carried" refusals of drop, give, show, equip and use (A02, G04, B19,
   F10), and stop `move_elsewhere` rewriting a move to a part the place holds. Half the staged lines never reach the ruling today.
2. **`grants` built by the engine before a person replies** (offers): give back a named thing they hold, a room where the
   place allows one, a service at an hour, leave to pass. The only talk-path mechanism that moves state on a person's yes.
3. **A claim's stance unsettled until it is first leaned on, then rolled once and kept** (offers). It is D01's own wording
   and does not depend on the reader asking for a check.
4. **Rolled or not, and how hard, from the engine's table by kind of leave** (typed). Fact 7 is the evidence.
5. **A mark apart from a put, or a slot for the tool** (typed, offers), so no carving can move a thing. Fact 8 is the evidence.
6. **Native homes first** (typed): a `Companion` for a follower, the obligation family with its deadline for a promise, a
   note on the item for a state of a carried thing.
7. **Needs before leaves, with a door, a way, a room, a fixture, a thing and a creature, and the class saying what may land
   there** (offers). It gives the far side of A01 something the engine can read, and a dog that is prose a record.
8. **Every force one named reader, refused at startup without it** (offers, typed), and among them dark and light through
   the existing check bonus, and a trust step when a mark or a bar lands on what someone present keeps.
9. **`denies` as a fact on the place; witness rows keyed to the fact in the first slice; the sentence check as a cheap second
   look at custody; `displace` ending the fact whatever moves the thing** (free).
10. **Coin in the first slice with count and unit; the model gate kept only as the fallback for a far side the engine cannot
    tell** (facts).

## 7. What the synthesis should be, through this lens

- Keep the measured centre: one ruling that says what an act leaves and ends, with custody by code (facts, free), and give it
  typed's split of put from mark, typed's table for rolling and native homes where they exist.
- Put the doors in the first slice, not the third or fourth. Without them the live count barely moves whatever the schema is:
  7 of 14 today. Measure every slice twice, with the reading supplied and with the reader's own, and report both.
- Take offers' talk path whole (`heard`, `grants`, the unsettled stance) once the first slice is measured. It is where classes
  C, D and F are won, and it is unmeasured: bench it before any engine code, as offers' slice 0 says.
- Keep the forces few, each with one reader and a startup check: shuts, hinders, conceals, keeps, lights and darkens, follows,
  owed, fires. A word with no reader does not go in the grammar.
- Build one converter: a thing a ruling makes and the character takes becomes a pack item, or show, give, equip and use learn
  to read the hand. Without it the "trifle the place supplies" cases all end on the record's own parser line.
- Say plainly what is out: fights, a wait for an event, prices and stakes, a delve's data, content the engine must own. Each
  needs its own design. No slice table should list them as covered.
- At a cap, refuse in a line or retire a trace; never let a thing that holds the player's property go quietly.

## 8. Limits of this judgment

- The readings on record are one live run of 14 lines and the play records' own words. A second seed could move A02, E01, G01
  and I06 either way. The gap between the two rows of counts is the reader's share, and it is the same for all four designs
  except where a design adds a door.
- I ran no model and no test. Every "as designed" cell is a trace on paper against code I read; it is not a measurement.
- Thirty cases are not the 101. The mandated 21 lean toward the lines the designs themselves worked through.
- I did not trace `on_search`, `on_give`, `on_buy`, `npc_context_parts` or the truth layer; where a design leans on them I took
  its word for the seam and judged only what it writes there.
- Not opened: the three other judges' files, `PROTOCOL3.md` and the later briefs in the design folder.
- Nothing in this judgment rests on stored memory. Two project notes were read at the start; the one thing they say that bears
  here (paper designs scored well and failed live) is also in the brief.

## Changes

2026-12-21 20:10 -0800 | claude fable 5.2 | first writing: the coverage judge's trace of thirty acceptance cases through the four designs
