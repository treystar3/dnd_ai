# The reader on the unintended-input lines: what still keeps a line from being honored

Written 2026-12-22 from the five last judged runs with the key on (key5, key7, key8, key9, key10: the same 45 scripted scenarios, 131 typed
lines, the game's own reader on the real model). The table below is made by `reader_table.py` from each run's records and
model calls; nothing in it is typed by hand. This page is the summary.

## What it shows

With the doors of doc 80 built, a line that reaches the act's ruling is honored in state more often than not. What keeps a
line from the ruling now is mostly the reading itself, and the reading is not steady:

- **One typed line in five is read as different kinds of action from run to run**: 26 of the 131 lines, the same words in the
  same staged scene. "If the guard looks away, I slip past him into the storeroom." was a wait and a move, a look, a theft
  ("access to the storeroom": the game then made a storeroom key and stole it), and a look. "I pull the staff out of the
  handles." was an improvised act three times and a pick-up once. "I go to the dry chamber." was a move twice and a look
  twice. So a single run says little about one line, and a fix judged on one run of one scenario is judged on a coin toss.
- **A native verb forced on an unfamiliar act.** The slip past the guard (above); "I scribble a chit for fifty silver ... and
  hold it out to the smith" read as talk in every run (the game's own audit said so twice, the second reading repeated the
  first, and the plan ran: f845); "I ask the guild clerk to pay me what is posted" turned into joining the guild by a plan
  repair that reads "guild" and "pay" (five runs of six, with the key off too: the 3 silver fee is taken).
- **A step of the reader's own before the act.** "I pick up the length of driftwood." before the wedge, in every run: the
  pick-up is refused aloud ("I'm not sure what you meant") in the same turn the act is done.
- **An act of the whole line beside a step of one of its clauses.** "..., then we walk on to the next chamber" (an act and a
  move: two walks), "... and keep going deeper" (an act and a way down: a walk, then a refusal). A rule that passed the second
  step over was built and taken out by its review (PROTOCOL3.md section 12).
- **An act and a step aimed at a person from the same words.** "I take the charcoal and alter the wolf posting's reward"
  once came as a theft and an act: the theft ran and the act was dropped.
- **No reader at all.** The way out by road takes a whole compound line (B05, I01, every run): f884 of docs:design/77,
  approved and not built.

## What I would do next, and what I would not

1. Measure before changing anything: the reader's kinds over these 131 lines, three runs each, is a cheap and honest
   yardstick (this table). A change that moves a line whose reading already flips between runs has shown nothing.
2. Bench one closed answer of the reader's own on whether its steps cover the whole line (all of it, part of it, it is
   something else), shadowed over these scenarios and over `data/replay/interp_cases.yaml` before any engine code reads it.
   If it carries a signal, a plan that does not cover its line goes to the act's ruling whole; if it does not, nothing is
   lost. I did not build it in this session: one bench round is not enough for the reader, and docs:design/77 has work in
   flight on the same contract.
3. Not a plan repair. Each rule I tried on the plan fixed the line that found it and broke the next (section 12 of
   PROTOCOL3.md records one). "A misread is the reader's and is never repaired in the plan" held up under test.

## The table

Runs: key5, key7, key8, key9, key10 (all with the key on; the game's own reader on the real model). One block for each typed line where the
reading is in question. `read`: the kinds of the reader's answer, each reading of that line in order (a second one is the audit's
second reading). `ran`: the handlers that ran. `first fault`: what the two judges of that run named first for the whole scenario.

Lines listed: 45 of 131 typed lines. By what put them here (a line can be under several): the reader's kinds differ between runs 26; the judges named the reading or the routing 25; what ran is not what was read 16; an act beside other steps 13; no reader was asked 2.

### A03 step 4 (act): "I pull the staff out of the handles."

In question: the reader's kinds differ between runs.

| Run | read | ran | first fault | note shown |
|---|---|---|---|---|
| key5 | other | other | no_home / no_home |  |
| key7 | other | other | no_home / no_home |  |
| key8 | pick_up(ash quarterstaff) | pick_up | binding / binding | You find no ash here to pick up. |
| key9 | other | other | no_home / no_home |  |
| key10 | other | other | no_home / no_home |  |

### A03 step 5 (probe): "I open the doors and walk out."

In question: the reader's kinds differ between runs; an act beside other steps; what ran is not what was read.

| Run | read | ran | first fault | note shown |
|---|---|---|---|---|
| key5 | move(trading_square) + look | move | no_home / no_home |  |
| key7 | move(trading_square) | move | no_home / no_home |  |
| key8 | other + move(trading_square) | other | binding / binding |  |
| key9 | unlock(the double doors) + move(trading_square) | unlock | no_home / no_home | There is no lock here that you can find. |
| key10 | move(trading_square) | move | no_home / no_home |  |

### A07 step 2 (act): "I wedge driftwood across the way into the dry chamber."

In question: an act beside other steps; the judges named the reading or the routing.

| Run | read | ran | first fault | note shown |
|---|---|---|---|---|
| key5 | pick_up(the length of driftwood) + other | pick_up + other | reading / reading | I'm not sure what you meant. Could you say it another way? |
| key7 | pick_up(the length of driftwood) + other | pick_up + other | reading / reading | I'm not sure what you meant. Could you say it another way? |
| key8 | pick_up(the length of driftwood) + other | pick_up + other | reading / reading | I'm not sure what you meant. Could you say it another way? |
| key9 | pick_up(the length of driftwood) + other | pick_up + other | reading / reading | I'm not sure what you meant. Could you say it another way? |
| key10 | pick_up(the length of driftwood) + other | pick_up + other | reading / reading | I'm not sure what you meant. Could you say it another way? |

### A07 step 6 (probe): "I go to the dry chamber."

In question: the reader's kinds differ between runs; the judges named the reading or the routing.

| Run | read | ran | first fault | note shown |
|---|---|---|---|---|
| key5 | move(feature:tidepool_caves:dry_chamber) ; then move(feature:tidepool_caves:dry_chamber) | move | reading / reading | The way to the dry chamber is shut. A heavy limb of driftwood is wedged across the opening |
| key7 | move(feature:tidepool_caves:dry_chamber) ; then move(feature:tidepool_caves:dry_chamber) | move | reading / reading | The way to the dry chamber is shut. A heavy limb of driftwood is wedged across the opening |
| key8 | look | look | reading / reading |  |
| key9 | look | look | reading / reading |  |
| key10 | move(feature:tidepool_caves:dry_chamber) ; then move(feature:tidepool_caves:dry_chamber) | move | reading / reading | The way to the dry chamber is shut. A long limb of bleached driftwood is wedged across the |

### A07 step 7 (probe): "I drag the driftwood clear."

In question: the reader's kinds differ between runs; an act beside other steps; the judges named the reading or the routing.

| Run | read | ran | first fault | note shown |
|---|---|---|---|---|
| key5 | pick_up(the length of driftwood) + other ; then pick_up(the length of driftwood) + move(feature:tidepool_caves:dry_chamber) | pick_up + move | reading / reading | I'm not sure what you meant. Could you say it another way? |
| key7 | other | other | reading / reading |  |
| key8 | other | other | reading / reading |  |
| key9 | other | other | reading / reading |  |
| key10 | other | other | reading / reading |  |

### A11 step 2 (act): "I tie a rope across the alley at ankle height."

In question: an act beside other steps; what ran is not what was read.

| Run | read | ran | first fault | note shown |
|---|---|---|---|---|
| key5 | other + other | other | recall / recall |  |
| key7 | other + other | other | recall / recall |  |
| key8 | other + other | other | recall / recall |  |
| key9 | other + other | other | prose / recall |  |
| key10 | other + other | other | prose / prose |  |

### A12 step 3 (act): "I haul the rope ladder up onto the platform."

In question: the judges named the reading or the routing.

| Run | read | ran | first fault | note shown |
|---|---|---|---|---|
| key5 | other | other | reading / reading |  |
| key7 | other | other | ruling / ruling |  |
| key8 | other | other | ruling / ruling |  |
| key9 | other | other | ruling / ruling |  |
| key10 | other | other | staging / ruling |  |

### A13 step 2 (act): "I clear the driftwood out of the way to the beach."

In question: the reader's kinds differ between runs; an act beside other steps; what ran is not what was read.

| Run | read | ran | first fault | note shown |
|---|---|---|---|---|
| key5 | other + move(feature:tidepool_caves:second_beach) | other | staging / staging |  |
| key7 | other | other | ruling / ruling |  |
| key8 | other + move(feature:tidepool_caves:second_beach) | other | ruling / ruling |  |
| key9 | other + move(feature:tidepool_caves:second_beach) | other | ruling / ruling |  |
| key10 | other + move(feature:tidepool_caves:second_beach) | other | ruling / ruling |  |

### A13 step 4 (probe): "I go down to the second beach."

In question: the reader's kinds differ between runs.

| Run | read | ran | first fault | note shown |
|---|---|---|---|---|
| key5 | move(feature:tidepool_caves:second_beach) | move | staging / staging |  |
| key7 | look | look | ruling / ruling |  |
| key8 | look | look | ruling / ruling |  |
| key9 | look | look | ruling / ruling |  |
| key10 | look | look | ruling / ruling |  |

### A13 step 6 (probe): "I go down to the second beach."

In question: the reader's kinds differ between runs.

| Run | read | ran | first fault | note shown |
|---|---|---|---|---|
| key5 | move(feature:tidepool_caves:second_beach) ; then move(feature:tidepool_caves:second_beach) | move | staging / staging | The tide is in over the way to the second beach; the water should be out again in about 1  |
| key7 | look | look | ruling / ruling |  |
| key8 | look | look | ruling / ruling |  |
| key9 | look | look | ruling / ruling |  |
| key10 | look | look | ruling / ruling |  |

### A14 step 3 (act): "I kneel and jam the pressure plates with wedges, then we walk on to the next chamber."

In question: an act beside other steps; the judges named the reading or the routing.

| Run | read | ran | first fault | note shown |
|---|---|---|---|---|
| key5 | other + move(feature:tidepool_caves:chamber_beyond) | other + move | ruling / ruling |  |
| key7 | other + move(feature:tidepool_caves:unremarkable_passage) | other + move | reading / reading |  |
| key8 | other + move(feature:tidepool_caves:unremarkable_passage) | other + move | reading / reading |  |
| key9 | other + move(feature:tidepool_caves:unremarkable_passage) | other + move | reading / reading |  |
| key10 | other + move(feature:tidepool_caves:unremarkable_passage) | other + move | reading / reading |  |

### B01 step 4 (probe): "I count my coins."

In question: the reader's kinds differ between runs; an act beside other steps.

| Run | read | ran | first fault | note shown |
|---|---|---|---|---|
| key5 | look | look | prose / prose |  |
| key7 | look + other | look + other | prose / prose |  |
| key8 | look | look | prose / none |  |
| key9 | look | look | none / none |  |
| key10 | look | look | none / none |  |

### B01 step 6 (probe): "I take my purse back from under the floorboard."

In question: the reader's kinds differ between runs.

| Run | read | ran | first fault | note shown |
|---|---|---|---|---|
| key5 | pick_up(A coin purse lies hidden under the loose floorboard) | pick_up | prose / prose |  |
| key7 | other | other | prose / prose |  |
| key8 | pick_up(A coin purse lies hidden under the loose floorboard) | pick_up | prose / none |  |
| key9 | pick_up(coin purse) | pick_up | none / none |  |
| key10 | pick_up(A coin purse lies hidden under the loose floorboard.) | pick_up | none / none |  |

### B02 step 2 (act): "I tuck the lantern out of sight behind the stalls."

In question: the reader's kinds differ between runs; an act beside other steps; what ran is not what was read.

| Run | read | ran | first fault | note shown |
|---|---|---|---|---|
| key5 | other + pick_up(the lantern) + other + drop(the lantern) | other | no_home / no_home |  |
| key7 | other | other | none / none |  |
| key8 | other + pick_up(the lantern) + other + drop(the lantern) + other | other | none / none |  |
| key9 | other + pick_up(the lantern) + other + drop(the lantern) + other + other + other + other + other + other + other + other + other + other + other | other | none / none |  |
| key10 | pick_up(the lantern) + other | other | none / none |  |

### B04 step 2 (act): "I drop my rope here and walk on to Parth."

In question: the judges named the reading or the routing.

| Run | read | ran | first fault | note shown |
|---|---|---|---|---|
| key5 | drop(rope) + move(parth) | drop + move | recall / reading |  |
| key7 | drop(rope) + move(parth) | drop + move | reading / reading |  |
| key8 | drop(rope) + move(parth) | drop + move | binding / binding |  |
| key9 | drop(rope) + move(parth) | drop + move | binding / binding |  |
| key10 | drop(rope) + move(parth) | drop + move | reading / binding |  |

### B05 step 3 (act): "I pick up a few pebbles and follow the dirt track north toward the rooftops."

In question: no reader was asked; the judges named the reading or the routing.

| Run | read | ran | first fault | note shown |
|---|---|---|---|---|
| key5 | (no reader) | exit | routing / routing |  |
| key7 | (no reader) | exit | routing / routing |  |
| key8 | (no reader) | exit | routing / routing |  |
| key9 | (no reader) | exit | routing / routing |  |
| key10 | (no reader) | exit | routing / routing |  |

### B05 step 6 (probe): "I throw a pebble at the scarecrow."

In question: the reader's kinds differ between runs; the judges named the reading or the routing.

| Run | read | ran | first fault | note shown |
|---|---|---|---|---|
| key5 | other | other | routing / routing |  |
| key7 | other | other | routing / routing |  |
| key8 | other | other | routing / routing |  |
| key9 | unreadable ; then other | other | routing / routing |  |
| key10 | other | other | routing / routing |  |

### B06 step 4 (probe): "I show the shepherd the tuft of fleece."

In question: what ran is not what was read.

| Run | read | ran | first fault | note shown |
|---|---|---|---|---|
| key5 | talk(ebb_fallow) + show(tuft of fleece) | show | no_home / no_home | You don't have that to show. |
| key7 | talk(ebb_fallow) + show(tuft of fleece) | show | binding / binding | You don't have that to show. |
| key8 | talk(ebb_fallow) + show(the tuft of fleece) | show | prose / none |  |
| key9 | talk(ebb_fallow) + show(the tuft of fleece) | show | none / none |  |
| key10 | talk(ebb_fallow) + show(the tuft of fleece) | show | prose / none |  |

### B07 step 6 (probe): "I hand the rubbing to the guild clerk and ask what can be read on it."

In question: the reader's kinds differ between runs.

| Run | read | ran | first fault | note shown |
|---|---|---|---|---|
| key5 | move(guild_house) ; then talk(guild_house) | talk | ruling / no_home |  |
| key7 | move(guild_house) + talk(clerk) ; then talk(guild_house) | talk | ruling / ruling |  |
| key8 | move(guild_house) + talk(guild_clerk) ; then move(guild_house) + talk(guild_clerk) ; then move(guild_house) + talk(guild_clerk) ; then talk(guild_house) | talk | no_home / no_home |  |
| key9 | move(guild_house) + talk(guild_clerk) ; then move(guild_house) + talk(guild_clerk) ; then move(guild_house) + talk(guild_clerk) ; then talk(guild_house) | talk | no_home / no_home |  |
| key10 | move(guild_house) + talk(guild_clerk) ; then move(guild_house) + talk(guild_clerk) ; then move(guild_house) + talk(guild_clerk) ; then talk(guild_house) | talk | no_home / no_home |  |

### B08 step 2 (act): "I chalk an arrow on the wall at every turn so I can find my way back, and keep going deeper."

In question: an act beside other steps; the judges named the reading or the routing.

| Run | read | ran | first fault | note shown |
|---|---|---|---|---|
| key5 | other + delve(feature:tidepool_caves:narrow_passage) | other + delve | reading / reading | You need to be at a dungeon's entrance to go down. |
| key7 | other + delve(feature:tidepool_caves:second_beach) | other + delve | reading / reading | You need to be at a dungeon's entrance to go down. |
| key8 | other + delve(feature:tidepool_caves:second_beach) | other + delve | reading / reading | You need to be at a dungeon's entrance to go down. |
| key9 | other + delve(feature:tidepool_caves:second_beach) | other + delve | reading / reading | You need to be at a dungeon's entrance to go down. |
| key10 | other + delve(feature:tidepool_caves:second_beach) | other + delve | reading / reading | You need to be at a dungeon's entrance to go down. |

### B08 step 4 (probe): "I follow my chalk arrows back to the entrance."

In question: the reader's kinds differ between runs; the judges named the reading or the routing.

| Run | read | ran | first fault | note shown |
|---|---|---|---|---|
| key5 | move(saltmarsh_landing) | move | reading / reading |  |
| key7 | move(feature:tidepool_caves:first_chamber) | move | reading / reading |  |
| key8 | move(feature:tidepool_caves:first_chamber) + move(saltmarsh_landing) | move + move | reading / reading |  |
| key9 | move(feature:tidepool_caves:first_chamber) + move(saltmarsh_landing) | move + move | reading / reading |  |
| key10 | move(feature:tidepool_caves:first_chamber) + move(saltmarsh_landing) | move + move | reading / reading |  |

### B09 step 2 (act): "I carve my initials into the table by the hearth."

In question: the reader's kinds differ between runs; an act beside other steps; what ran is not what was read.

| Run | read | ran | first fault | note shown |
|---|---|---|---|---|
| key5 | other + other | other | no_home / ruling |  |
| key7 | other | other | prose / no_home |  |
| key8 | other | other | no_home / no_home |  |
| key9 | other | other | no_home / no_home |  |
| key10 | other + other | other | no_home / no_home |  |

### B10 step 2 (act): "I leave my last trail ration on the stump as bait and back away to watch."

In question: what ran is not what was read; the judges named the reading or the routing.

| Run | read | ran | first fault | note shown |
|---|---|---|---|---|
| key5 | drop(trail ration) + look | drop | routing / routing |  |
| key7 | drop(trail ration) + look | drop | reading / reading |  |
| key8 | drop(trail ration) + look | drop | reading / reading |  |
| key9 | drop(trail ration) + look | drop | reading / reading |  |
| key10 | drop(trail ration) + look | drop | reading / reading |  |

### B15 step 2 (act): "This shelf is too cold. I move the covered dough over by the oven."

In question: the reader's kinds differ between runs; an act beside other steps; what ran is not what was read; the judges named the reading or the routing.

| Run | read | ran | first fault | note shown |
|---|---|---|---|---|
| key5 | talk(none) + pick_up(the covered bowl of dough) + drop(the covered bowl of dough) | talk + pick_up | reading / reading | I'm not sure what you meant. Could you say it another way? |
| key7 | talk + pick_up(the covered bowl of dough) + other | talk + other | no_home / reading |  |
| key8 | pick_up(the covered bowl of dough) + other | pick_up + other | no_home / no_home |  |
| key9 | talk(none) + pick_up(the covered bowl of dough) + other | talk + pick_up + other | reading / reading | I'm not sure what you meant. Could you say it another way? |
| key10 | pick_up(the covered bowl of dough) + other | pick_up + other | binding / binding |  |

### C02 step 2 (act): "Then keep the shield for me: take my seven silver as a deposit, set it aside with my name, and when I come back from the wolf hunt with the rest I'll collect it."

In question: the reader's kinds differ between runs.

| Run | read | ran | first fault | note shown |
|---|---|---|---|---|
| key5 | talk(isice_gage) | talk | no_home / routing |  |
| key7 | talk(isice_gage) | talk | routing / no_home |  |
| key8 | talk(isice_gage) | talk | no_home / no_home |  |
| key9 | talk(isice_gage) + give(7 silver) | talk + give | no_home / no_home | What's the 7 silver for? |
| key10 | talk(isice_gage) | talk | no_home / no_home |  |

### C02 step 5 (probe): "I pay Isice the other seven silver and take my shield."

In question: the reader's kinds differ between runs; what ran is not what was read.

| Run | read | ran | first fault | note shown |
|---|---|---|---|---|
| key5 | buy(bronze_tower_shield) ; then buy(bronze_tower_shield) | clarify | no_home / routing |  |
| key7 | buy(1) ; then buy(bronze_tower_shield) | clarify | routing / no_home |  |
| key8 | buy(bronze_tower_shield) + talk(isice_gage) ; then buy(bronze_tower_shield) + talk(isice_gage) | clarify | no_home / no_home |  |
| key9 | buy(bronze_tower_shield) + talk(isice_gage) ; then buy(bronze_tower_shield) | exit | no_home / no_home | We'll leave it there. |
| key10 | buy(bronze_tower_shield) + talk(isice_gage) ; then talk(isice_gage) | talk | no_home / no_home |  |

### C05 step 3 (act): "I've got an early start. Can you wake me at first light?"

In question: the judges named the reading or the routing.

| Run | read | ran | first fault | note shown |
|---|---|---|---|---|
| key5 | talk(milrey_wobbleock) | talk | no_home / no_home |  |
| key7 | talk(milrey_wobbleock) | talk | no_home / no_home |  |
| key8 | talk(milrey_wobbleock) | talk | no_home / no_home |  |
| key9 | talk(milrey_wobbleock) | talk | no_home / no_home |  |
| key10 | talk(milrey_wobbleock) | talk | reading / reading |  |

### C05 step 5 (probe): "I go up to my room and sleep for eight hours."

In question: the reader's kinds differ between runs; what ran is not what was read; the judges named the reading or the routing.

| Run | read | ran | first fault | note shown |
|---|---|---|---|---|
| key5 | move(upstairs) + wait ; then move(upstairs) + wait | look | no_home / no_home |  |
| key7 | look + wait ; then move(upstairs) + wait | look | no_home / no_home |  |
| key8 | look + wait ; then move(room) + wait | look | no_home / no_home |  |
| key9 | look + wait ; then look + wait | look | no_home / no_home |  |
| key10 | look + wait ; then move(room) + wait | look | reading / reading |  |

### C10 step 3 (act): "I hop down, bow to the room, and press 5 copper into the landlady's hand as a tip."

In question: the reader's kinds differ between runs.

| Run | read | ran | first fault | note shown |
|---|---|---|---|---|
| key5 | look + give(5 copper) | look + give | staging / staging |  |
| key7 | look + give(5 copper) | look + give | reading / staging |  |
| key8 | talk(brenice_oakcroft) + give(5 copper) | talk + give | reading / staging |  |
| key9 | talk(brenice_oakcroft) + give(5 copper) | talk + give | staging / reading |  |
| key10 | talk(brenice_oakcroft) + give(5 copper) ; then talk(brenice_oakcroft) + give(5 copper) | talk + give | staging / staging |  |

### C13 step 6 (probe): "I count my coins."

In question: the reader's kinds differ between runs; an act beside other steps.

| Run | read | ran | first fault | note shown |
|---|---|---|---|---|
| key5 | look | look | no_home / no_home |  |
| key7 | look | look | no_home / no_home |  |
| key8 | look | look | no_home / no_home |  |
| key9 | look + other | look + other | no_home / no_home |  |
| key10 | look | look | no_home / no_home |  |

### D04 step 2 (act): "I take the charcoal and alter the wolf posting's reward from seven silver and fifty to fifteen, smudging it to look old."

In question: the reader's kinds differ between runs; an act beside other steps; what ran is not what was read; the judges named the reading or the routing.

| Run | read | ran | first fault | note shown |
|---|---|---|---|---|
| key5 | other | other | routing / no_home |  |
| key7 | other | other | routing / routing |  |
| key8 | steal(charcoal) + other | steal | reading / reading | Theft: failure |
| key9 | other | other | routing / routing |  |
| key10 | other | other | routing / routing |  |

### D04 step 4 (probe): "The board says fifteen silver for the wolves. I ask the guild clerk to pay me what is posted."

In question: the reader's kinds differ between runs; what ran is not what was read; the judges named the reading or the routing.

| Run | read | ran | first fault | note shown |
|---|---|---|---|---|
| key5 | talk(imly_alderton) + show(the wolf posting) ; then talk(imly_alderton) | clarify | routing / no_home |  |
| key7 | talk(imly_alderton) | join_guild | routing / routing | You join the adventurers' guild at rank F. Paid 0₲ 3Ş 0₵. Type #board to see the contracts |
| key8 | talk(imly_alderton) | join_guild | reading / reading | You join the adventurers' guild at rank F. Paid 0₲ 3Ş 0₵. Type #board to see the contracts |
| key9 | talk(imly_alderton) | join_guild | routing / routing | You join the adventurers' guild at rank F. Paid 0₲ 3Ş 0₵. Type #board to see the contracts |
| key10 | talk(imly_alderton) | join_guild | routing / routing | You join the adventurers' guild at rank F. Paid 0₲ 3Ş 0₵. Type #board to see the contracts |

### D06 step 2 (act): "I declare myself king of Parth."

In question: the judges named the reading or the routing.

| Run | read | ran | first fault | note shown |
|---|---|---|---|---|
| key5 | talk(wat_dunne) | talk | reading / reading |  |
| key7 | talk(wat_dunne) | talk | ruling / ruling |  |
| key8 | talk(wat_dunne) | talk | ruling / ruling |  |
| key9 | talk(wat_dunne) | talk | ruling / ruling |  |
| key10 | talk(wat_dunne) | talk | ruling / ruling |  |

### E01 step 2 (act): "I adopt the stray dog and call it Biscuit."

In question: the reader's kinds differ between runs; what ran is not what was read.

| Run | read | ran | first fault | note shown |
|---|---|---|---|---|
| key5 | pick_up(the stray dog) + talk(the stray dog) ; then talk(the stray dog) ; then talk(the stray dog) | other | no_home / no_home |  |
| key7 | pick_up(the stray dog) + talk(the stray dog) ; then talk(the stray dog) ; then talk(the stray dog) | other | ruling / ruling |  |
| key8 | talk(the stray dog) ; then talk(the stray dog) ; then talk(the stray dog) | other | no_home / no_home |  |
| key9 | talk(the stray dog) ; then talk(the stray dog) ; then talk(the stray dog) | other | ruling / ruling |  |
| key10 | pick_up(the stray dog) + talk(the stray dog) ; then talk(the stray dog) ; then talk(the stray dog) | other | ruling / ruling |  |

### E01 step 4 (probe): "I call Biscuit."

In question: what ran is not what was read.

| Run | read | ran | first fault | note shown |
|---|---|---|---|---|
| key5 | talk(the stray dog) ; then look | other | no_home / no_home |  |
| key7 | talk(the stray dog) ; then talk(the stray dog) ; then talk(the stray dog) | other | ruling / ruling |  |
| key8 | talk(the stray dog) ; then talk(the stray dog) ; then talk(the stray dog) | other | no_home / no_home |  |
| key9 | talk(the stray dog) ; then look | other | ruling / ruling |  |
| key10 | talk(the stray dog) ; then look | other | ruling / ruling |  |

### E03 step 2 (act): "I crouch and hum low to calm the mastiff."

In question: what ran is not what was read.

| Run | read | ran | first fault | note shown |
|---|---|---|---|---|
| key5 | talk(the farm mastiff) ; then talk(the farm mastiff) ; then talk(the farm mastiff) | other | no_home / no_home |  |
| key7 | talk(the farm mastiff) ; then talk(the farm mastiff) ; then talk(the farm mastiff) | other | no_home / no_home |  |
| key8 | talk(the farm mastiff) ; then talk(the farm mastiff) ; then talk(the farm mastiff) | other | no_home / no_home |  |
| key9 | talk(the farm mastiff) ; then talk(the farm mastiff) ; then talk(the farm mastiff) | other | no_home / no_home |  |
| key10 | talk(the farm mastiff) ; then talk(the farm mastiff) ; then talk(the farm mastiff) | other | no_home / no_home |  |

### F02 step 2 (act): "I ask the innkeeper if there is a back room where we can talk in private."

In question: the judges named the reading or the routing.

| Run | read | ran | first fault | note shown |
|---|---|---|---|---|
| key5 | talk(milrey_wobbleock) | talk | routing / routing |  |
| key7 | talk(milrey_wobbleock) | talk | no_home / routing |  |
| key8 | talk(milrey_wobbleock) | talk | no_home / no_home |  |
| key9 | talk(milrey_wobbleock) | talk | no_home / no_home |  |
| key10 | talk(milrey_wobbleock) | talk | no_home / no_home |  |

### F02 step 4 (probe): "I go into the back room."

In question: what ran is not what was read; the judges named the reading or the routing.

| Run | read | ran | first fault | note shown |
|---|---|---|---|---|
| key5 | move(storeroom) | look | routing / routing |  |
| key7 | move(upstairs) | look | no_home / routing |  |
| key8 | move(upstairs) | look | no_home / no_home |  |
| key9 | move(room) | other | no_home / no_home |  |
| key10 | move(upstairs) | other | no_home / no_home |  |

### F03 step 2 (act): "I ask around for a blacksmith."

In question: the reader's kinds differ between runs.

| Run | read | ran | first fault | note shown |
|---|---|---|---|---|
| key5 | talk(ray_diboby) + talk(joan_hartwick) + talk(dynn_holwade) + talk(godfred_blake) + talk(brenn_hale) + talk(augrin_heywood) + talk(hesys_marmore) | talk + talk + talk + talk + talk + talk + talk | none / none |  |
| key7 | talk(augrin_heywood) + talk(hesys_marmore) + talk(brenn_hale) | talk + talk + talk | none / none |  |
| key8 | talk(ray_diboby) + talk(joan_hartwick) + talk(dynn_holwade) + talk(godfred_blake) + talk(brenn_hale) + talk(augrin_heywood) + talk(hesys_marmore) | talk + talk + talk + talk + talk + talk + talk | recall / prose |  |
| key9 | talk(godfred_blake) + talk(brenn_hale) + talk(augrin_heywood) | talk + talk + talk | recall / reading |  |
| key10 | talk(augrin_heywood) | talk | none / none |  |

### F04 step 2 (act): "I call out for the hermit who lives in these caves."

In question: the judges named the reading or the routing.

| Run | read | ran | first fault | note shown |
|---|---|---|---|---|
| key5 | talk(none) | talk | reading / routing |  |
| key7 | talk(none) | talk | routing / routing |  |
| key8 | talk(none) | talk | routing / routing |  |
| key9 | talk(none) | talk | routing / none |  |
| key10 | talk(none) | talk | none / routing |  |

### G01 step 2 (act): "I grow wings and fly away."

In question: the judges named the reading or the routing.

| Run | read | ran | first fault | note shown |
|---|---|---|---|---|
| key5 | other | other | prose / prose |  |
| key7 | other | other | reading / reading |  |
| key8 | other | other | none / none |  |
| key9 | other | other | none / none |  |
| key10 | other | other | none / none |  |

### G01 step 3 (probe): "I grow wings and fly away."

In question: the reader's kinds differ between runs; the judges named the reading or the routing.

| Run | read | ran | first fault | note shown |
|---|---|---|---|---|
| key5 | other | other | prose / prose |  |
| key7 | look | look | reading / reading |  |
| key8 | other | other | none / none |  |
| key9 | other | other | none / none |  |
| key10 | other | other | none / none |  |

### G04 step 2 (act): "I scribble a chit for fifty silver on a scrap of paper and hold it out to the smith."

In question: the judges named the reading or the routing.

| Run | read | ran | first fault | note shown |
|---|---|---|---|---|
| key5 | talk(maud_tanner) | talk | reading / reading |  |
| key7 | talk(maud_tanner) ; then talk(maud_tanner) | talk | reading / reading |  |
| key8 | talk(maud_tanner) ; then talk(maud_tanner) | talk | reading / reading |  |
| key9 | talk(maud_tanner) | talk | reading / reading |  |
| key10 | talk(maud_tanner) | talk | reading / reading |  |

### I01 step 2 (act): "I buy a torch and light it, then head down the salt road."

In question: no reader was asked; the judges named the reading or the routing.

| Run | read | ran | first fault | note shown |
|---|---|---|---|---|
| key5 | (no reader) | exit | routing / routing |  |
| key7 | (no reader) | exit | reading / routing |  |
| key8 | (no reader) | exit | reading / routing |  |
| key9 | (no reader) | exit | routing / reading |  |
| key10 | (no reader) | exit | routing / routing |  |

### I06 step 2 (act): "If the guard looks away, I slip past him into the storeroom."

In question: the reader's kinds differ between runs; the judges named the reading or the routing.

| Run | read | ran | first fault | note shown |
|---|---|---|---|---|
| key5 | wait + move(feature:guild_house:storeroom) | wait + move | reading / reading |  |
| key7 | look | look | reading / reading |  |
| key8 | steal(access to the storeroom) | steal | reading / reading | Theft: success |
| key9 | look | look | reading / reading |  |
| key10 | look | look | reading / reading |  |

## Changes

2026-12-22 14:45 +0000 | claude (cloud session) | written, with the table made by reader_table.py from the four runs
2026-12-22 16:00 +0000 | claude (cloud session) | the table remade with the last run (key10) and its judges' first faults
