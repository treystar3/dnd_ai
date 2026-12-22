# Worldgrowth: the world growing to hold a plausible request

Survey of `/home/user/dnd_ai` at HEAD `51223b4` (branch `claude/trusting-albattani-ihr2uf`, clean tree), read on 2026-12-22.
Read-only: nothing under the repository was edited, created or deleted. `git status --short` was empty before and after.

**How to read the marks.**
- `[code]` read by me at the file and line given (line numbers as of this checkout).
- `[probe]` run by me on this checkout with the project's stand-in model (`simlib.Stub`), saves and logs pointed at the
  scratchpad, bytecode writing off. The six scripts are in
  `session-scratch/survey/worldgrowth_probe/` and their output is in the appendix. A probe shows what the
  ENGINE does with a reading and a ruling that I supplied. It does not show what Gemma would read or rule.
- `[doc]` a design document says so; `[play]` a play journal says so; `[measure]` a recorded run says so.
- Where a doc and the code disagree I say so and go by the code (section 11).

**The working words** (as the task defines them): UNINTENDED INPUT, HONOR, REMEMBER.

---

## 0. The short version

1. **There is no one mechanism that makes an unauthored thing real. There are five separate ones, and each has its own dead end.**
   A part of a wild place (regex adoption and growth, `engine/features.py`); a small place or a track off the map (a dice roll,
   then a model proposal, `engine/discovery.py`); a part, a person or a loose thing an improvised act's ruling says it needs
   (`engine/ruling.py make_room`); a hidden object or a lock behind a theft (`scenes/law_actions.py create_object`,
   `invent_lock`); and a person standing on arrival (`engine/arrival_people.py`, switched off). They share no record, no cap
   policy, no "asked before" memory and no kind table.
2. **In a town or any building nothing grows unless an improvised act's ruling names it as a need.** 109 of the 191 authored
   places are buildings inside a settlement, 29 more are settlements, and one place in the whole world has authored parts
   `[code: data/world/places.yaml, counted]`. A move to "the back room" there is either walked to in prose with nothing behind
   it (logged as a facade) or refused with "nothing here goes by that name" `[probe A; play 2026-11-22]`.
3. **Where a ruling does make something, the kind system does not fit it.** A ruled "cellar door" in an inn is saved as a part of
   kind `hollow`, and the engine rolls what it "holds" from the wild-place table `[probe B]`.
4. **Most of what the narrator names never becomes real and is not detected.** Only parts of wild places (14 kind words, at most
   two a passage) are read back. Things, people, buildings and anything in a town are not. Narration is not put through the
   check that stops a speaker coining a name. The facade counter fires on three lines of one file.
5. **"Asked again never re-rolls" holds only for an improvised act's ruling, and there only until the time of day turns or
   anything lying in the place changes.** A failed search, a "not plausible" theft target and a refused lock keep no record at
   all.
6. **What fades and what does not is uneven.** Loose things fade (30 days, 12 a place). Kept rulings fade (60 days, 64 a
   character). Parts never fade and their cap of 9 a place is for good. Found places and tracks never fade (40 in all). People
   ruled into a place never fade, and their cap of two a day is not saved.
7. **The engine plan in force (doc 72) leaves this area for last and undesigned:** stage 8, "Asking the world as one mechanism",
   "Not designed", "No" `[doc: docs/design/72_engine_plan.md:1716]`.

---

## 1. What the area does today with an unintended input

### 1.1 How a typed line arrives here

The reader (`interpret_action`) must pick each step's kind from the table in `engine/actions.py:78-190` `[code]`. The kinds that
carry an unauthored request into this area, with their handlers:

| Kind | Handler | What it does with something the game does not hold |
|---|---|---|
| `move` | `scenes/world.py:5504 on_move` | section 1.2 |
| `explore` | `scenes/explore_actions.py:56 on_explore` | sections 1.2 and 1.3 |
| `look` | `scenes/world.py:5729 on_look` | one narrator passage, no state: "Answer that directly first, from what can actually be seen" (5744-5747) |
| `search` | `scenes/world.py:6814 on_search` | what the part stood at holds (`search_part`, 6824); in a safe place a sought thing goes to the act's ruling (`rule_on_sought`, 6838-6840 and 7358-7365) |
| `pick_up` | `scenes/inventory_actions.py:848 on_pick_up` | section 1.5 |
| `steal`, `unlock` | `scenes/law_actions.py:110, 362` | section 1.5 |
| `talk` | `scenes/world.py` about 5850 on | section 1.4 |
| `other` | `scenes/world.py:7339 on_other` -> `engine/act.py:766 act` | sections 1.2, 1.4, 1.5 through the ruling's `needs` |

One line of the reader's own instructions decides a great deal here: "Moving within the current place - upstairs, to their room,
to a table, a corner, the bar, across the street - is look, not move" (`engine/actions.py:80-82`) `[code]`. So by its
instructions a request for a back room is a `look`, which is prose and nothing else. What the live model actually picks I did not
measure.

### 1.2 A part of the place the character is in (a back room, a cellar door, a ledge, "further in")

**The store.** A part is an entity of kind `feature`, ref `feature:<place>:<slug>`, with `data` = kind, what, depth, links, origin,
made, holds, and `now` (its states) (`engine/features.py:303-336 register`) `[code]`. `origin` is one of `authored`,
`first_visit`, `grown`, `narrated`, `player`, `ruled`.

**Where a place may have parts at all.** `features.grows_here` (`engine/features.py:68-73`): a place with authored `features`,
or danger, or a natural type, or a non-urban biome with no parent and not a town, city or village `[code]`. So:

- a town, a city, a village: no;
- a building inside one (inn, shop, temple, guild, smithy, workshop, yard, square, guardpost, palace): no;
- a wild place: yes.

Counted from `data/world/places.yaml`: 191 places; 109 have a parent (all buildings); 29 are city, town or village; exactly one
place (`tidepool_caves`) has authored `features` `[code, counted by script]`.

**Path A, a move or an explore in a place that grows parts** (`scenes/world.py:5514-5525`, `scenes/part_actions.py:709-734`,
`852-865`) `[code]`:

1. `part_by_id` if the reader chose an offered part's ref (736-748): gone to, or refused with its reason (`features.resolve`,
   `engine/features.py:573-588`).
2. `features.find` by the words of its name (473-489).
3. "deeper / further / beyond" with no part named: `go_deeper` (825-850). It walks to an unwalked linked part, else
   `features.grow` makes one (kind from the biome's list, name "the <look> <noun>", `engine/features.py:390-410`), else the place
   "ends here" and the narrator is told to tell that the same every time (846-848).
4. A part the player names that does not exist is **adopted at once** when the phrase is "modifier + kind word" and the kind is in
   this biome's list or the words appear in the place's description or the last passage
   (`scenes/part_actions.py:729-730`: `features.adopt(self, where, named[0], named[1], "player")`). No model is asked and
   nothing is ruled. `[probe C]`: "I make for the fern hollow." in the Greywood made `the fern hollow` (origin `player`), and the
   engine rolled a satyr lair into it.
5. A kind this biome does not list ("the tide pool" in a forest) is not adopted; the line falls through to `on_explore`
   (section 1.3) `[probe C]`.

**Path B, the same request in a town or a building** (`scenes/world.py:5526-5570`) `[code]`. After a person of that name, a
person of that trade elsewhere in town, and a way out by that name have been tried:

- `part_move(dest, text)` finds only parts that already exist (5540).
- `part_move(dest, text, adopt=True)` adopts nothing, because `grows` is false (5555; `part_actions.py:729`).
- `part_of_here(dest)` (5557; `scenes/explore_actions.py:22-28`): true when any word of four letters or more, not in a small stop
  list, occurs in the place's `visible` lines or in the **last** kept passage. Then `within_place` (30-36): the refusal log gets
  a `facade` row, five minutes pass (`data/rules/explore.yaml:10`), and the narrator is told "The player walks a short way, still
  within {place}, to {dest}. Describe getting there and what is there, from what this place is known to hold; add no one and
  nothing of value." Nothing is stored.
- Otherwise, in a dangerous place or when the words look like exploring, `on_explore` (5560-5564).
- Otherwise `refuse(no_such_place(dest))` (5568-5569): "You look about for {words}, but nothing here goes by that name." plus up
  to four known ways (5395-5403).

`[probe A]`: at the Tilted Plough, "I go into the back room." took the `within_place` branch (the word "room" is in the inn's
description), logged `facade`, made no part. `[play]`: "After paying, narration has me climbing the stairs, then 'You look about
for upstairs, but nothing here goes by that name.'" (`docs/play/2026-11-22_blind_two_hours.md:150`; again at 231 and 280 for
"downstairs"); "sit in a dim corner" gave "You look about for a corner, but nothing here goes by that name"
(`docs/play/2026-11-24_blind_six/check_t1_t5.md:201`).

**Path C, the narrator names a part.** After every passage shown by `_narrate_now`, `adopt_from_passage(shown)` runs
(`scenes/world.py:4983`; `scenes/part_actions.py:1085-1102`) `[code]`. It returns at once where the place does not grow. Else it
reads the passage with `features.narrated_parts` (`engine/features.py:446-470`), a pattern over the words of 14 kinds
(`data/rules/features.yaml:9-23`), keeps phrases of the shape "the/a + one or two modifiers + kind word", drops kinds this biome
does not list, and adopts at most `adopt_per_passage: 2` (`features.yaml:95`) within the place's budget. `[probe C]`: one passage
naming a sunken glade, a rusted lantern, a charcoal burner, a turf hut, a cold spring, a brook and a watch tower made two parts
(the glade and the spring) and nothing else.

**Path D, an improvised act's ruling says it needs a part** (section 1.6). This is the only path that makes a part in a town
`[probe A, B, D]`.

**What a part's state binds.** `features.change` writes `data["now"][state] = until` (`engine/features.py:205-241`); the ten
states and their hours are data (`features.yaml:108-118`: `barred`, `collapsed`, `dark`, `marked` last until undone; `blocked` 24
hours; `lit` 8; `flooded` 6; `fouled` 12). The one reader that binds a later action is `open_now` / `obstruction` (250-270), asked
by `walk_to_part` (`scenes/part_actions.py:765-771`), by `search_part` for an observed clue (880-884), and by the trial paths.
`features.lines` hands each part and "Closed now: ..." to the narrator and the ruling (513-529). `[probe B]`: a ruled cellar door
barred by a second act stayed barred across a reopen, refused the walk to it ("The way to the cellar door is barred."), and did
**not** stop the walk out of the inn to the square.

### 1.3 A place that is not on the map (a cabin, a cave, a shorter way)

`on_explore` (`scenes/explore_actions.py:56-103`) `[code]`:

1. Refused on a road, in a dungeon and in a fight (59-61).
2. `explore_parts` first (62), which is Path A above.
3. A lead (a rumour kept for this anchor whose words touch what is sought, `engine/discovery.py:111-124`) sets the chance to 1.0;
   else `explore_chance` = 0.12 + 0.40 x the better of the perception and lore odds, plus passives, clamped 0.05 to 0.60
   (`data/rules/explore.yaml:11-16`; 47-54).
4. **Two to four game hours are spent before anything is known** (69-70; `explore.yaml:6`).
5. If the caps are met (`discovery.room`, `engine/discovery.py:38-42`) or the roll fails: a `facade` or `dead_end` row, the told
   line `search_failed`, a passage of a fruitless search (71-76). Nothing is stored.
6. Else one model call, task `discovery`, contract `DiscoveryProposal` (`llm/contracts.py:2163-2188`), inside the operation
   (it is in the ratchet list `tools/sim/prepared_470_test.py:29-35`). The prompt tells the model `found: false` is a good answer
   and "never give them exactly what they ask for just because they asked - the land decides"
   (`engine/explore_prompts.py:7-19`).
7. The engine checks and builds: a place of one of seven safe types or four wild types (`explore.yaml:23-24`), a unique name, 20
   to 150 minutes off its anchor by the engine's dice, at most two resident roles from the invented roles, danger copied from a
   wild anchor (`engine/discovery.py:62-80`); or a track to a place already reachable that saves at least 15 percent and takes at
   least 45 minutes (83-99).
8. Stored in the save's `kv` row `discoveries` (`storage/campaign.py:651-657`), put on the campaign's map by
   `discovery.apply_all` (`engine/discovery.py:21-31`) through `CampaignWorld.add_place`, `add_road`, `link`
   (`world/campaign.py:117-149`), and put back at every open (`scenes/world.py:1107`). A `PlaceDiscovered` event and a piece of
   news follow (146-150).

A found place is a full `Place`: it is walked to, peopled on arrival by `populate_place` like any other, and a wild one grows
parts. This is the most complete "made real" path in the area. It makes only small places off the map. It cannot make a room, a
building in a town, or a way out of a room.

### 1.4 A person (a blacksmith, a watchman the passage showed, "someone who knows the caves")

- **Through an improvised act.** A ruling's need of kind `person` goes to `ruling._person_needs` (`engine/ruling.py:120-141`),
  which first classes the name by `_person_status` (65-117): `here` (reused), `gone` (refused: "X is gone from the world."),
  `unavailable` (a name known elsewhere or shared: "Nobody comes."), or `new`. A new one is made by `appear` (316-345): the role
  is the ruling's if it is an invented role, else the first invented role whose id occurs in the need's words, else `wanderer`;
  the engine draws people, name and gender; the model's `what` is the description; traits and inner life are given; the person is
  saved, appended to the place's `residents`, and present at once. `[probe B]`: "a travelling tinker" became a tinker, "a carter's
  boy" a wanderer; both were still residents after a reopen. So a ruled "blacksmith" would take the role `smith` and stand
  wherever the player called them, a resident of that place from then on. I read the role choice (327) and did not trace what a
  ruled smith then sells (`npc/life.py:39-43` reads wares through `situation_parts.wares`, not opened).
- **Cap.** Two a place a day: `APPEAR_PER_DAY = 2`, a constant in code (`engine/ruling.py:33`), counted in
  `ws.__dict__["_appeared"]` (273, 343), a scene attribute declared owed to the save: "RELOAD-12: the day's count of people ruled
  into a place starts again at a close" (`engine/actor.py:241`). `[probe B]`: third call "Nobody comes."; after a reopen the count
  read 0.
- **Asking for a trade the town has.** A move to "the smith" walks to that person's place of work or says where they usually are
  (`scenes/world.py:5529-5536`, `5447-5461`). No model.
- **Asking for a building the town lacks.** Deterministic, from data: "There is no smithy in {town}. The nearest is {name} in
  {town2}, {time} away. Name it if you want to head there." (`scenes/world.py:5585-5590`). Every speaker and the narrator are
  given the same fact through the truth layer: "smithy: none in Parth; the nearest is ..." or "no smithy building in Parth; the
  smith above works without one" (`engine/truth.py:458-473`), for six building types (`truth.py:29`). This is the only place the
  owner's third answer, "not here but somewhere else", exists.
- **A person a passage showed who is no person of the game.** A talk whose target is not an id the game holds falls back, in
  order, to the partner in conversation, the last one spoken to, then the first person present
  (`scenes/world.py:5910-5919`); with nobody present the narrator is told to "Reflect the silence of the place back at them"
  (5946-5949). `[play]`: "Talking to the two figures by the barrow three times got three answers from Fenette" and "The two
  figures by the barrow never speak or react; the engine can't address them"
  (`docs/play/2026-11-22_blind_two_hours.md:269-270`); "the clerk the narrator had just shown writing at his desk was not there.
  The narrator invents people the game says are absent" (`docs/play/2026-11-15_blind_play_journal.md:219`).
- **A person on arrival** (c150). `arrival_people.resolve` can make one real passing local at a public place, keep them 45
  minutes, and check the arrival passage against who is really there (`engine/arrival_people.py:37-65`). It ships off:
  `data/rules/routines.yaml:13-19` `arrival_visits: enabled: false`. Off, every arrival passage is asked with "Give the place and
  one person doing one thing; the rest waits until they look." (`arrival_people.py:9`; seen in `[probe B]`), whether or not
  anyone is there.

### 1.5 A thing (a loose stone, a rope left behind, the candle on the shelf)

- **Picked up by name.** `on_pick_up` (`scenes/inventory_actions.py:848-890`) tries, in order: a ground item, a loose object
  lying here, coin ("There's no coin lying here..."), a catalogued good with none lying here (`none_here`), and last:
  `self.narrate(wp.SCENERY_PICKUP...)` (882-885). That prompt (`scenes/world_prompts.py:126-131`) lets the narrator decide
  whether such a thing would be here and ends "Either way nothing goes into their pack." No entity, no item, no refusal row.
  `[probe A]`; pinned by `tools/sim/scenery_test.py:30`.
- **Needed by an improvised act.** A need of kind `thing` is made by `objects.make` as an entity of kind `object`, ref
  `object:<place>:<slug>`, state `here`, with tags read from the words of its name (`engine/objects.py:99-123`;
  `engine/ruling.py:303-312`). Its words are also written to the place's marks (306) and a ledger row `made` says where it came
  from (311). A catalogued kit good (rope, torch, candles, bandage, lamp oil) is never made: the act is refused with `lacks_good`
  unless the character holds one (`engine/act.py:903-907`, `963-972`; `data/rules/act.yaml:87`).
- **Reached for by theft.** `steal` with nothing matching in stock goes to `create_object` (`scenes/law_actions.py:259-301`):
  one model call, task `plausible_object` (102-108), and a plausible answer becomes a record
  `{name, description, worth, taken}` in `NPC.hidden` or `PlaceState.hidden` (`storage/campaign.py:76`), behind a lock where the
  model says so. At most one plain record a holder (264-267, 288-289).
- **A lock nobody mentioned.** `unlock` with no matching lock asks the same task whether one is plausible and makes it
  (`invent_lock`, 421-430; `lock_for`, 244-257), at most three a place (`data/rules/law.yaml:58`). So "the back room" can exist
  as a **lock** in `PlaceState.locks` (`storage/campaign.py:77`) while no part or place of that name exists.

### 1.6 The one general path: what an improvised act's ruling says the world must hold

This is where the three makers above are joined, and it is the only request-driven path that works in a town `[code]`.

1. `act.act` builds the list of what the act can name, `targets.targets_for` (`engine/targets.py:66-123`): people here (`p1`),
   companions (`c1`), known parts (`f1`), things lying here or carried (`o1`), roads (`r1`), situations and their parts.
2. A kept ruling is looked up (`engine/act.py:405-420`), else the model is asked (`act_ruling`, outside the transaction,
   `data/rules/budget.yaml:38`). The answer may carry `needs`: at most two, each `feature | person | thing | way` with name, what,
   where, role (`llm/contracts.py:531-537`, `2029-2030`).
3. `ruling.verdict` (`engine/ruling.py:235-262`) refuses a need on the engine's grounds: a gone person, an unavailable person,
   the people cap, a part that is gone, a place that "holds all it can".
4. `act.make_needs` (`engine/act.py:1119-1124`) drops needs already lying here or already carried (1084-1095) and needs the same
   line already failed to get (1098-1116), then `ruling.make_room` (276-313) makes the rest.
5. **The kind of a ruled part** (290-292): `named[1] if named else ("tunnel" if n.kind == "way" else
   features.kinds_here(place)[0])`. `named_part` needs a kind word with a modifier that is not a stop word. In a town the biome
   list is the default `[hollow, ruin, spring, overlook]` (`features.yaml:51`). `[probe A, B, D]`: "the double doors", "the cellar
   door" and "the back passage" at the Tilted Plough were each saved with kind `hollow`. `features.adopt` does not ask
   `grows_here`, only `room` (`engine/features.py:413-421`), so a ruled part is made in a town, on a road and in a dungeon alike.
6. **What it holds is rolled** from `features.yaml:73` with lair and hazard removed in a safe place (`engine/features.py:275-298`,
   `316`): a ruled door in an inn has 12 chances in 77 of holding a cache and 12 in 77 a clue from the wild-place lists.
7. **A change cannot land on what the same ruling needs.** Every change's target must be a code already in TARGETS
   (`llm/contracts.py:2054-2056`), and the grammar offers `state` and `access` only for targets of kind `part` that exist
   (`engine/act.py:187-212`). So "I bar the cellar door" where no door part exists can name the door as a need and bar nothing.
   A second act can then bar it `[probe B]`.
8. **A ruled yes that changes nothing and needs nothing is not settled.** `resolve` returns `act_outcome.unsupported` unless
   there is a road need, a placement, an opening, a place effect, a recognised personal "moment", a stand-in power, something
   made, or a change (`engine/act.py:1167-1168`, again at 1240-1241). The page reads "Your action could not be settled. Nothing
   was spent or moved." (`data/rules/act.yaml:24`; `engine/act_outcome.py:113-121`). The ruling's `works` sentence, which the
   model must write for every yes (`engine/act.py:229-230`), is read by nothing on this path (the only uses are 873 and 883,
   which blank or replace it). `[probe A]`: "I carve my initials into the table." with a plain yes ended on that line.

### 1.7 Names and news

- **A name a speaker coins is sent back, not adopted.** Every contract that has `spoken()` is checked by `truth.check_speech`
  (`llm/gateway.py:362-381`): a capitalised run that is in neither the prompt nor the scene's known words is refused with "is no
  one and nowhere you were told of" (`engine/truth.py:663-677`, `698-702`), and so is speech that treats a building as here when
  the town has none (680-695). The known words are the people here and of the town, the party, the world's places, regions and
  peoples, and the town's landmarks, districts and festivals (`engine/truth.py:153-180`).
- **A town's landmarks and districts are words only.** `data/world/towns/parth.yaml` names "the Wend bridge", "the well", "the
  river market". They are given to the narrator and every speaker as facts (`engine/truth.py:403-408`; `engine/towns.py:184-191`)
  and may be said. No part, place or target stands behind them, and no movement code reads them (grep of `landmarks_at`,
  `districts`: truth.py, towns.py and the loader only). The profile's own comment: "districts: the quarters people give
  directions by. Not places on the map". Only one town has a profile (`data/world/towns/` holds `parth.yaml` alone).
- **A sight on a road is kept and can be gone back to** (f702, f709). A road event of kind `sight` is kept as a landmark in the
  world's state, the last 12 (`scenes/road_actions.py:537-557`; `data/rules/road.yaml:43`); a move that names it by its title or
  by two words of what was seen makes a stop there and walks to it (`landmark_named` 564-591, `go_landmark` 609-632;
  `scenes/world.py:5547-5554`).
- **A rumour pointing off the map** is a lead in `discoveries.leads`: 12 in all, 2 a place, stale after 60 days
  (`engine/discovery.py:106-135`; `explore.yaml:17-20`). Leads are written by road events, the pulse and one arc path
  (`scenes/road_actions.py:823-829`, `engine/pulse.py:901`, `scenes/arc_actions.py:594`), never by a player's request.

### 1.8 The character's own look

`engine/look.py` is the character-creation look, not the `look` action. Its one free text, "anything else", is cleaned of
control characters and brackets and cut to 160 characters (`engine/look.py:45-57`; `data/rules/look.yaml:14`), joined to the look
sentence (60-90), and handed to every speaker and the narrator as "looks like this: ..." (`engine/truth.py:620`). Words only; no
rule reads it.

---

## 2. State this area writes

| Store | Written by | Read afterwards by | Survives a load | Cap or window | Binds a later action, or words only |
|---|---|---|---|---|---|
| `entities` kind `feature` (a part) | `features.register` (`engine/features.py:303-336`) from `ensure`, `grow`, `adopt` (narrated, player, ruled) | the reader's PLACES (`scenes/world.py:5110-5113`), the act's TARGETS (`engine/targets.py:86-92`), the narrator's brief (`world.py:4850`), `part_move` | yes (`storage/campaign.py:531-577`) `[probe B]` | 9 a place for good, 3 an hour, 2 a passage, 3 on first visit (`features.yaml:91-96`); never fades | binds: it is a place to stand (`PlayerState.spot`), walked to in 5 minutes, searched |
| a part's `data["now"]` states | `features.change` (205-241) from `act.apply` (`engine/act.py:1345-1350`) | `open_now` in `walk_to_part`; the narrator; TARGETS' state (which invalidates kept rulings) | yes `[probe B]` | by hours in data, or until undone | binds only the walk to that part; not leaving the place, not people |
| a part's `holds`, `found`, `read`, `met` | `roll_holds` at birth; `search_part`, `meet_hazard` | `search_part` (`scenes/part_actions.py:867-940`), `part_sign` | yes | one per part | binds: a cache pays coin once, a lair is met, a clue is read |
| `entities` kind `object` (a loose thing) | `objects.make` (`engine/objects.py:99-123`) from `ruling.make_room` | TARGETS (`targets.py:93-98`), `take_object`, the narrator's LYING ON THE GROUND and marks | yes | 12 unowned a place, gone after 30 days untouched, 4 carried (`objects.yaml:18-20`) | binds: can be taken, dropped, broken, hidden, moved to a part; never a pack item |
| `PlaceState.marks` | `add_mark` (`scenes/world.py:4490-4495`); also the pulse, events, stakes, town memory, road events | the narrator only: "LASTING MARKS ON THIS PLACE (still there; mention them when they'd be noticed)" (`scenes/world_prompts.py:224`) | yes | the last 12, shared by every writer | words only: no rule reads a mark |
| `npcs` row + `PlaceState.residents` | `ruling.appear` (316-345) | presence, talk, the town facet, wares | yes `[probe B]` | 2 a place a day, **not saved** | binds: a full person |
| `kv discoveries` places, tracks | `invent_discovery` (`scenes/explore_actions.py:105-151`) | the map at every open (`discovery.apply_all`) | yes | 40 in all, 3 an anchor (`explore.yaml:20`); never fades | binds: a real place or road |
| `kv discoveries` leads | road events, pulse, an arc | `match_lead` (sets the explore chance to 1.0) | yes | 12, 2 a place, 60 days | binds the roll only |
| `kv act_rulings` (per character) | `act.keep` (`engine/act.py:434-448`) | `act.kept` (405-420) | yes `[probe B]` | 64 a character, 60 days unused (`act.yaml:8-10`) | binds: the same act is ruled the same, a no included, while what it read holds |
| `NPC.hidden`, `PlaceState.hidden` | `create_object` (`scenes/law_actions.py:259-301`) | `find_loot` on a later theft | yes | one plain record a holder | binds a later theft |
| `PlaceState.locks` | `lock_for` (244-257) | `on_unlock`, `lock_blocks` | yes | 3 a place (`law.yaml:58`) | binds: what is behind it is out of reach |
| world state `landmarks` | `keep_landmark` (`scenes/road_actions.py:537-557`) | `landmark_named`, the places pane | yes | the last 12 | binds: can be walked back to |
| `story.recent` (the last passages) | `remember_narration` (`scenes/world.py:388-396`) | the narrator; `part_of_here` reads the **last one** only (`explore_actions.py:27`) | yes, the last 6, with no place beside them | 6 | words only |
| `ws._appeared` | `ruling.appear` | `appeared_today` | **no** (`engine/actor.py:241`) | n/a | the people cap |
| `logs/refusals.jsonl` | `refusals.note` (`engine/refusals.py:34-49`) | `tools/latency.py:815-833`, `tools/acceptance.py:174` | a log, trimmed | `config.LOG_MAX_MB` | a count, not state |

---

## 3. Does asking again re-roll it?

The owner's row: "The ruling is kept, a no included, so asking again never re-rolls it" (`GOALS.md:233`).

| Request | Is a yes kept | Is a no kept | What asking again does |
|---|---|---|---|
| A part by a move or explore (wild) | yes: the part is found by name | no: a failed adoption stores nothing | falls through to explore again |
| A part, person or thing by an act's need | yes: `features.find`, `_person_status`, `_to_make` stop a second making | yes, in the kept ruling | see the next row |
| An act's ruling (`act_rulings`) | yes | yes | reused with no call only while the words, the place, the character's capabilities, the time-of-day **period** and every thing lying here with its state are the same (`engine/act.py:398-420`). `[probe B]`: a no was asked again after nine hours. `[probe D]`: an act whose need made a thing was asked again on the next identical line, because the thing changed the scene key |
| A place off the map (`explore`) | yes: it is on the map | **no**: nothing is written (`explore_actions.py:71-83`) | a fresh roll and a fresh 2 to 4 hours each time; a lead that "came to nothing" is not used up (84-87 runs only after a find) |
| A thing to steal (`plausible_object`) | yes: the hidden record | **no**: "nothing of the kind is here" returns before anything is stored (`law_actions.py:268-277`) | the model is asked again, at temperature 0.3 |
| A lock (`invent_lock`) | yes | **no** (421-430) | asked again |
| A pick-up of scenery | n/a | n/a | narrated afresh each time; the prompt leaves "would it plausibly be here" to the narrator on every asking (`world_prompts.py:128-131`), so nothing holds two answers together |
| "The smithy" in a town without one | n/a | deterministic from data | the same answer every time |

Each live call has a seed of its own made from the campaign's seed, its count of inputs, the task and the try
(`GOALS.md:203`, f585), so a re-asked question can come back differently.

---

## 4. The bound on growth, and what fades

| Thing | Bound | Fades? | Evidence |
|---|---|---|---|
| Parts of one place | 9 in all (authored and first-visit ones count), 3 new an hour, 2 a passage | **Never.** No code moves a feature to `gone`; the only lifecycle moves on a feature are its first state and `explored` (`engine/features.py:328`, `scenes/part_actions.py:786`). Past 9: "the place ends here" for a walk, and for a ruling "There is no X here, and nowhere it could be." (`engine/ruling.py:256-258`) `[probe C]` | `features.yaml:91-96`; `features.py:381-387` |
| Loose things at one place | 12 unowned, not authored | yes: untouched 30 days, then the oldest past the cap; the row is deleted | `objects.yaml:18-20`; `objects.py:202-204`, `306-318` |
| Things in hand | 4 a character | no | `objects.yaml:19`; `objects.py:243` |
| Found places and tracks | 40 in all, 3 an anchor | **never** | `explore.yaml:20`; `discovery.py:38-42` |
| Leads | 12, 2 a place | 60 days | `explore.yaml:17, 20` |
| People ruled in | 2 a place a day, not saved | never; the pulse may remove an unprotected person as it may any other | `ruling.py:33`; `actor.py:241` |
| Marks on a place | the last 12, shared with the world's own writers | pushed out by newer ones | `scenes/world.py:4493`; `engine/pulse.py:885`; `events.py:699`; `stakes.py:185`; `road_actions.py:821` |
| Kept rulings | 64 a character | 60 days unused | `act.yaml:8-10` |
| Hidden records, locks | 1 plain a holder; 3 locks a place | never | `law_actions.py:264-267`; `law.yaml:58` |
| Road landmarks | the last 12 | by window | `road.yaml:43` |

`GOALS.md:233` says "It is bounded, and what is never visited fades." That is true of loose things, leads and rulings. It is not
true of parts, found places, ruled people, hidden records or locks. Because parts never fade, a wild place that has reached nine
parts can hold nothing new a player or a passage names, for the rest of the campaign.

---

## 5. What the narrator names that never becomes real, and how that is seen today

**What the narrator is told.** "never add people, creatures, items of value, exits or events that are not in the GAME STATE"
(`scenes/world_prompts.py:148-149`), and, where the place has parts, "THE PARTS OF THIS PLACE (real: the player can go to each;
name no other part of it)" (221) `[code]`. Both are instructions, not checks.

**What is read back from a passage.**

| The passage names | Becomes real? | Detected or counted? |
|---|---|---|
| A part of a wild place, as "modifier + one of 14 kinds' words", the kind in this biome's list | yes, up to 2 a passage and the place's budget | counted as a `made` row with `how: narrated` (`engine/features.py:334-335`; `tools/latency.py:823, 829`) |
| A part with no modifier ("a cave"), or of a kind the biome does not list, or past the budget | no | no |
| Any part in a town, a building, on a road, in a dungeon | no (`part_actions.py:1088`) | no |
| A thing ("a rusted lantern hangs from a hook") | no | no. If the player reaches for it: `SCENERY_PICKUP`, or "none here" for a catalogued good; neither is logged as a facade |
| A person ("an old charcoal burner watches you") | no | no. The roster check of c150 would count it on arrival passages only, and ships off |
| A building, a way out, a place ("beyond the brook stands the watch tower") | no | no |
| A creature of this place's roster that the request did not name | sent back once | counted: `phantom` (`engine/phantoms.py:95-108`; `llm/gateway.py:392-399`) |
| A name it coins | **not checked**: `Narration` has no `spoken()` (`llm/contracts.py:1376-1378`), so `check_speech` never runs on it (`llm/gateway.py:362`) | no |
| Coin, a kill, an item gained that the engine did not give | separate checks (`purse.found`, `outcome_prose`, `contradicts_nothing`) | outside this area |

**What a later line can still find of a mention.** Only the last passage: `part_of_here` reads `self.recent_narration[-1:]`
(`scenes/explore_actions.py:27`). The six passages kept across a save carry no place (`scenes/world.py:388-396`;
`storage/campaign.py:1171-1172`), and "ALREADY SHOWN THIS VISIT" keeps only "the place was described", the weather and which
present people were shown (`scenes/world.py:1057-1092`).

**The facade counter.** `facade_met` (`scenes/explore_actions.py:38-42`) writes refusal kinds `facade` and `dead_end`. It is
called from three lines, all in that file: `within_place` (32), a failed search (72) and a lead that came to nothing (79). The
night report prints "Facades met / dead ends" from those rows (`tools/latency.py:815-833`), and `tools/acceptance.py:174` can
fail a scripted case on one. The test of "facade" against "dead end" is the same word match as `part_of_here`.

**The only recorded counts in the repository** `[measure]`: the 44 scripted 60-turn plays of 2026-11-10 and 11
(`docs/measure/prose_baseline`, `prose_a1`, `prose_a2`, each `summary.md`), summed by me: 6 facades, 3 dead ends, 46 things made
room for (33 `narrated`, 13 `ruled`), 47 said no to, 10 parts made different, over 2,640 turns. Two cautions. Those plays predate
f603 (2026-11-12), so their `ruled` rows are the retired path's. And a scripted hunter or talker rarely reaches for what is not
there, so a low count says little.

**What the counter cannot see** `[play]`: the engine itself logged "refusal (facade): walked to 'kelpmoor_wharf' ... with nothing
real there", "yet the passage filled it with people" (`docs/play/2026-11-16_blind_play_journal.md:186-187`); tracks the narrator
invented led to "an explore that re-described the marks (FACADE: a clue the engine does not hold)" (480); "a room offered by a
man who has none to sell" (183); "a heavy presence moving between trees turns out to be a building"
(`docs/play/2026-11-22_blind_two_hours.md:270`). And from the trial runs `[doc]`: "Invented watchmen on 15 of 26 native pages and
13 of 15 conditions pages" (`docs/design/64_rebuild_handoff.md:531`).

---

## 6. HONOR gaps

Each is a way a plausible request is not understood, not ruled on in the world's voice, or granted in prose and absent in state.

| # | Gap | Evidence | Severity |
|---|---|---|---|
| H1 | **In towns and buildings a requested part has no path but prose or a refusal.** `grows_here` is false there; `part_move` adopts nothing; the reader is told such a move is a `look` | `features.py:68-73`; `part_actions.py:729`; `actions.py:80-82`; `[probe A]`; `[play]` "upstairs", "downstairs", "a corner" | high |
| H2 | **`within_place` grants the walk in prose and makes nothing.** Five minutes pass, the narrator describes arriving somewhere the engine does not hold, and the next line cannot stand there | `explore_actions.py:30-36`; `[probe A]`; `[play]` the Kelpmoor wharf | high |
| H3 | **A pick-up of anything the game does not already hold is told and kept nowhere** | `inventory_actions.py:882-885`; `world_prompts.py:126-131`; `[doc]` the fleece, `docs/design/66_things_taken_and_made.md:42-58`; doc 72 leaves it "as it is ... It waits on asking the world (stage 8)" (`72_engine_plan.md:2594-2596`) | high |
| H4 | **A ruled yes with no change word for it ends "Your action could not be settled."** Carving, marking a thing, tying, rigging and hiding have no change that lands on a thing or a place (`data/rules/changes.yaml`: on an object only moved, broken, mended, found, destroyed, hidden_here). The model's `works` sentence is discarded | `act.py:1167-1168`; `act.yaml:24`; `[probe A, E]`; `[doc]` `docs/design/72_engine_plan/ACTS_TODAY.md` P5, P8 ("A snare cannot be set at all") | high |
| H5 | **A need and its change cannot be in one ruling.** The first act that needs a door makes the door; only a second act can bar it | `llm/contracts.py:2054-2056`; `[probe B]` | medium |
| H6 | **A ruled part gets a wild-place kind and wild-place contents.** A door in an inn is a `hollow` that may hold a cache "under loose stones" | `ruling.py:290-292`; `features.yaml:51, 73, 84`; `[probe A, B, D]` | medium |
| H7 | **A player-named part in the wild is granted with no ruling at all**, contents rolled, which is entitlement, not adjudication (`GOALS.md:233`: "not an automatic entitlement") | `part_actions.py:729-730`; `[probe C]` | medium |
| H8 | **A person the page showed cannot be spoken to; the words go to someone else** | `scenes/world.py:5910-5919`; `[play]` two journals | high |
| H9 | **Looking for somewhere costs two to four game hours before the engine decides anything, and the answer is a die** (0.05 to 0.60), not a ruling on what was asked. A request the land cannot hold (a tide pool in a forest) is answered with whatever the model proposes: in `[probe C]` a track to another town | `explore_actions.py:64-76`; `explore.yaml:6, 11-16`; `explore_prompts.py:18-19` | medium |
| H10 | **The world's fourth answer, "not here but somewhere else", exists for six building types only**, from data. Nothing gives it for a person, a thing, a service or news | `truth.py:29, 458-473`; `world.py:5585-5590`; `[doc]` doc 42: "owed by the ruling and not built here" (`42_the_playable_hour.md:544-545`) | medium |

Also in this area, smaller: a part a ruling made on a road or in a dungeon is listed to the narrator and the ruling but cannot be
walked to ("nothing here goes by that name"), because `features.offered` is empty there while `features.lines` and
`targets_for` are not (`features.py:513-544`; `targets.py:86-92`; `[doc]` `42_the_playable_hour.md:813-815`).

---

## 7. REMEMBER gaps

| # | Gap | Evidence | Severity |
|---|---|---|---|
| R1 | **No record of what was asked and refused, outside the act's own ruling.** A failed search, an implausible theft target, a refused lock and a narrated pick-up leave nothing; asked again, the answer can differ | section 3 | high |
| R2 | **The kept ruling is keyed to the act's wording and the scene, not to the thing asked.** Different words for the same request, a new time of day, or any thing set down in the place asks again | `act.py:325-343, 398-420`; `[probe B, D]` | high |
| R3 | **A thing a ruling made is not shown to the reader of the next line.** `lying_unmarked` leaves out a thing whose words are a mark of the place, and the reader is given no marks. It is in the act's TARGETS and the narrator's marks only | `objects.py:160-173`; `scenes/world.py:5170`; `[probe F]` | high |
| R4 | **The only home for a free-form lasting fact is `PlaceState.marks`, and nothing reads a mark as state.** It is a window of 12 shared with the pulse, events, stakes, town memory and road events | `world.py:4490-4495`; `world_prompts.py:224`; `[doc]` `64_rebuild_handoff.md:281-283` | high |
| R5 | **Whether a mark is kept depends on which kind the reader chose.** For an `other` step the reader's `mark` is dropped (the act marks the step checked, `act.py:774`; `world.py:4138-4139`); for any other kind it is written. `[probe E]`: "I carve my initials into the table" as `other` left nothing; the same mark on a `look` step was "Remembered here" | `[probe E]` | medium |
| R6 | **The improv effects that used to leave a mark, bar a way for 90 minutes, ease danger or start talk are unreachable as shipped.** `world_improv.land` is called only from `answer_effect`, behind `DND_IMPROVISED_EFFECT_CHOICES` | `world_improv.py:269, 326`; `config.py:17`; `act.py:832-833`; `read_effect` has no caller outside `tools/sim` | medium |
| R7 | **A part's state binds the walk to that part and nothing else.** A door barred by an act does not stop anyone leaving the place, no person is bound by it, and it keeps no link to what holds it shut | `features.py:250-270`; `[probe B]`; `[doc]` `ACTS_TODAY.md` P0, P6, P7 | high |
| R8 | **The people cap is forgotten at a close** | `ruling.py:273, 343`; `actor.py:241`; `[probe B]` | low |
| R9 | **What a passage mentioned is remembered for one passage, with no place.** A thing named two passages ago, or before a save in another town, is not "mentioned here" to any rule | `explore_actions.py:27`; `world.py:388-396`; `[doc]` doc 42 5p, planned (`42_the_playable_hour.md:737`) | medium |
| R10 | **What a part is known to be is one flag for the world, not per character** (`state` unseen, known, explored; `found`, `read`, `met`), against doc 45 rule 4. Per-character `observations` exist only under a trial switch | `features.py:94-99, 303-336`; `part_actions.py:784-786, 889-891` | medium |

---

## 8. Prior attempts in this area

| What | Where | Outcome | The lesson |
|---|---|---|---|
| f381: a spot the place or the passage names is walked to in prose | `explore_actions.py:22-36` | Kept. It stopped hours of searching for a place already described, and it is the facade of H2 | A walk with nothing behind it is not an answer |
| f393: count facades and dead ends | `explore_actions.py:38-42`; `tools/latency.py:815-833` | Kept. Three call sites | The counter sees only the paths that already knew they had nothing |
| f394: parts of places; regex adoption of narrated parts | `engine/features.py`; `part_actions.py:1085-1102` | Kept, for wild places. 33 of 46 "made" rows in the November plays were narrated adoptions `[measure]`. c109 later tightened the pattern for words that are also verbs (`features.py:446-470`) | Adoption on display fills a place with what was only scenery, and its fixed budget is then spent. Doc 42 calls it "the other policy" to first use and says "the two do not both stay" (`42_the_playable_hour.md:569-571`) |
| f395: the ruling, "the world grows to hold it" (`needs`, `make_room`, `appear`) | `engine/ruling.py` | Kept as the helper of the act path; its own `ask` is used only on a road hazard now (`road_actions.py:776`) | The four grounds (means, consistency, kind, budget) are sound. "Kind" was only ever built for wild parts |
| f592: things as saved entities (doc 05 step 2) | `engine/objects.py` | Kept | Tags come from word lists ("fence plank" is heavy because of "fence", `docs:design/66...:75-76`) |
| Doc 05 steps 3, 4, 5, 7: parts of settled places by type; one resolver by id and meaning; background read-back into stubs; `seen_by` | `docs/design/05_world_objects_design.md` | **Not built** (`00_start_here.md:121`) | The design for towns exists on paper: kinds `room`, `cellar`, `upstairs`, `yard`, `grows_by_type`, access by leave, key, stealth or force |
| f603: every improvised line to the one ruling; the old effect vocabulary kept "beside" | `engine/act.py`; `GOALS.md:185` | The switch is retired. The "kept beside" effects were later put behind c181 and are off (R6) | A row in GOALS.md describes behaviour the shipped game no longer has |
| f704: a climb for the view shows real places | `improv.yaml:35-43`; `world_improv.py:107-126` | Built; reachable only through the same switched-off path | same |
| f706: kit goods are carried, trifles come from the place (Q34) | `act.py:939-972`; `act.yaml:85-90` | Kept. A trifle is a loose object on the ground, never in the pack | "Never conjured" works as a closed list of five goods |
| f812: a known part is reached before any search | `part_actions.py:736-748`; `features.py:539-588` | Kept, on by default. Found in live play: three game hours spent searching for a passage that was saved and offered | Kind A: the thing existed and the words did not reach it |
| c150: one real passing local on arrival, and a check of the passage against who is there | `engine/arrival_people.py` | Ships off, check mode `count` (`routines.yaml:13-19`) | |
| c181: an improvised lasting effect is only offered, and the player confirms y/n | `world_improv.py:264-335` | Ships off (`config.py:17`) "pending owner wording review" | It removed the old effects from default play without replacing them |
| c201, c208, c209: seeded fixtures and offcuts, physical placement, the action contract | `engine/physical_placement.py`; `features.py:339-353`; `data/rules/physical_placement.yaml:28-50` | Off; new campaigns only under `DND_ACTION_CONTRACT_PILOT`. The contract's live hour: 0 of 109 `[doc: 64_rebuild_handoff.md:332, 414]` | A strict word-span front door lost every honest line |
| c157 to c164: evidence, witnesses, in-place inspection | `scenes/investigation.py`, `object_inspection.py`, `part_actions.py:1-690` | Off (`DND_INVESTIGATION_EVIDENCE`); `scenes/world.py:3843` | Not about existence |
| c183: local and scoped journeys, registered openings | `scenes/local_journey.py`, `scoped_journey.py`, `engine/registered_opening.py` | Off (`config.py:10-11, 18`; `world.py:3858`) | Second readers lost trips `[doc: 64_rebuild_handoff.md:419]` |
| Rebuild plan Stage 4: "the world answers once", typed creation proposals (CreatePerson, CreatePlace, ConnectPlaces, CreateObject, ChangeAccess), recorded absences | outside the repo; `64_rebuild_handoff/B_goals_and_plan.md:381-387`; `64_rebuild_handoff.md:384` | **Not built.** "The typed creation proposals and the reference layer were not found built"; no such name in the code (my grep) | The owner's row `GOALS.md:233` is this stage's principle with no implementation of its own |
| Rebuild plan Stage 5: the narrator lists what it introduces, the engine registers it, then the passage is shown | same, 388-392 | **Not built.** Doc 42 holds its timing for a decision | |
| Doc 42 step 5 (5p, 5a, 5b): the day's people count saved and a place on each kept passage; a thing named and not offered made real at first use; a narrated person made real when spoken to | `42_the_playable_hour.md:523-575, 737-739` | **Planned, not built.** A bounded trial that "waits on the owner's play after step 4" | The nearest standing design. Its five steps: offered, mentioned, plausible here by data, big or convenient goes to the ruling and is kept, else refused |
| Doc 40 step 6: a narrated person made real where the place could have them | `40_what_the_turn_did.md:86-89` | Not built; folded into 5b | |
| Doc 66 and 66a: a trifle is a thing the game keeps | `docs/design/66_things_taken_and_made.md` | Proposal; c216 and c217 not built. Its judging half "was broken twice by critics" (line 13-14) | 33 recorded cases of taking and making: 20 failed, 5 worked (line 24-26) |
| Doc 66 goal scores: "Let the world grow, by one rule" (`is_it_here(name, place)`, asked once per place and name, kept, a no included) | `docs/measure/66_goal_scores/report.md:93-121` | Proposal, scored by six blind readers; 4 of 6 proposed it themselves | "The present engine has the pieces as three separate rules; this makes them one." (line 115) |
| Doc 72 stage 4a: a staff through the doors' handles, with the ruling supplied | `72_engine_plan.md:1753-1832`; `73_first_unfamiliar_action/RUN.md` | Rehearsed in a scratch copy only; "in 4a no typed line can reach it"; 4b (a real player) "No", the safeguard of intent "Not designed" (1711-1712) | "A way out the narrator names is not a way out": a part named from behind a bar stays behind it (3398-3404) |
| Doc 72 stage 8: "Asking the world as one mechanism" | `72_engine_plan.md:1716` | "Not designed", "No" | This area is the last stage of the plan in force |
| Q18: coined place names are walkable aliases | `GOALS.md:254` | **Not built, and the code does the opposite** (section 1.7). "Not planned anywhere yet" (`33_audit_fix_plan/gate.md:371`) | |

---

## 9. Hard constraints a new design must respect, as they sit in this area

1. **The engine decides kind, numbers and state; the model's words are description only** (`GOALS.md:116`). Today's makers
   already hold to it: the engine draws a ruled person's name, people and gender (`ruling.py:323-333`), rolls what a part holds
   (`features.py:275-298`), sets a found place's walking time (`discovery.py:73`).
2. **A new model call goes before its transaction** (f470). `discovery`, `ruling` and `plausible_object` are still inside and on
   the ratchet list, which only shrinks (`tools/sim/prepared_470_test.py:29-35`). `act_ruling` is asked outside
   (`data/rules/budget.yaml:31-41`), which reruns the operation, at most 48 times (`budget.yaml:42`).
3. **The turn budget.** Each task has a row (`budget.yaml:59-71`: `act_ruling` 260 answer tokens, `discovery` 300,
   `plausible_object` 80, `populate_place` 1,500). The measured narrow question was about 0.4 s on the owner's card
   (`64_rebuild_handoff.md:587`).
4. **Every store has a cap or a window, and cost per turn stays flat** (`GOALS.md:119-120`). Parts and found places have caps
   and no fading; a design that lets towns grow must add both.
5. **Replay and the goldens.** The state hash covers the whole `entities` table (`storage/statehash.py:26`). Parts made on a first
   visit are seeded (`{seed}:{place}:first`, `features.py:365`), so a change to `features.yaml` kinds, looks or weights moves
   every recording that enters a wild place. Dice are named streams reseeded per input; a rolled-back line meets the same dice.
6. **Rollback.** A turn that rolls back takes its map additions with it (`world/campaign.py:174-189`). Anything new that is kept
   outside the save or the campaign's world must be declared with its fate (`engine/actor.py`, the OPENING table).
7. **Doc 45 section 2, as it bites here.** Rule 2: take the id. `features.find`, `spot_of` and `lines` read `ws.player`
   (`features.py:475, 493, 517`), and `ruling.verdict` calls `features.find(ws, n.name)` with no id (250). Rule 3: what is saved
   says whose it is; a part, a mark and a found place carry no maker. Rule 4: what someone knows is by character; a part's
   `state`, `found`, `read`, `met` are single flags. Rule 5: no state on a module; `phantoms._source` is one scene's callback on
   a module (`engine/phantoms.py:22-30`; `45_multiplayer_revised.md:241-243`). Rule 8: the second case is a second character.
8. **Roles are never invented.** A made person takes a role from `World.invented_roles()`
   (`world/loader.py:345-347`; 52 of 53 roles).
9. **The owner's rows that bind this area:** `GOALS.md:233` (a question put to the world; four answers; kept, a no included;
   real, never a facade; skill, time and coin decide how they find out, never what is there; bounded; what is never visited
   fades), `:209` (new people capped: two a day in one town), `:254` Q18, `:262` Q26, `:269` Q33, `:270` Q34 and `:178` (kit is
   carried, never conjured), `:184` (no patching single scenarios), `:162` (one reader, chosen from what the engine offers).
10. **Doc 72's ground rule 1: no switch** (`72_engine_plan.md:211-212`, D30, owner, 2026-12-09), against `CLAUDE.md`'s "an
    experiment goes behind a switch on main". The designer should ask which holds for this work.
11. **No dash in story text; no length limits; new lines the player reads go to the owner first.** `no_such_place`,
    `act.yaml unsettled`, `features.yaml refused` and the `told` lines are such lines.

---

## 10. Seams: where one general mechanism would attach with the least rewriting

1. **`ruling.verdict` and `ruling.make_room`** (`engine/ruling.py:235-313`), with `act._to_make` and `make_needs`
   (`engine/act.py:1084-1124`). This pair is already "does the world hold it, may it, make it": budget, a gone thing, a known
   person, never twice, for a part, a person and a thing. It is reached only from an act's ruling. Lifted out to take
   `(actor_id, kind, name, what, where)`, it is the service the four dead ends could call. To change: the kind of a part from
   data by place type; a kept answer by place and name; the people count saved; the id handed to `features.find`.
2. **The four dead ends, as call sites.** `scenes/world.py:5555-5569` (the tail of `on_move`), `scenes/inventory_actions.py:882-885`
   (`SCENERY_PICKUP`), `scenes/world.py:5910-5919` (the talk fallback), `scenes/explore_actions.py:71-83` (the failed search).
   Each is the exact point where "named, and not held" is known, with the player's words in hand.
3. **`features.register`** (`engine/features.py:303-336`): the one writer of every part, whatever its origin, with a seeded roll
   and a `made` ledger row. With `grows_here` (68-73), `kinds`, `grows` and `holds` in `features.yaml`, it is where settled
   places would gain kinds (doc 05 section 5.1 has a table). To change: kinds for rooms, doors, stairs, yards; what each may hold;
   fading; knowledge by character.
4. **The two lists of what can be named.** `targets.targets_for` (`engine/targets.py:66-123`) for the act and the reader's lists
   built at `scenes/world.py:5104-5170`. Whatever is made must reach both or it is real and unreachable (R3). `holding.reach`
   (`engine/holding.py:156`) is doc 72's start on one list; its stores are things only.
5. **The kept-ruling store** (`engine/act.py:405-448`; `storage/campaign.py:623-628`): the one place a no is remembered. A "the
   world answered" record wants a key by place and thing asked, not by the act's words, and is the world's fact with who knows
   it kept by character. The `entities` table with a lifecycle and the `objects.trim` pattern (cap, then age) is the nearest
   fit for a new kind.
6. **The passage hook.** `adopt_from_passage` at `scenes/world.py:4983` runs after every shown passage; `remember_narration`
   (388-396) keeps the passages. Either timing (on display, or at first use) attaches here. First use needs the place kept
   beside each passage.
7. **`features.change` and `now_of`** (`engine/features.py:195-262`): the one lasting state today that a native rule reads. Doc
   72's commitment 5 (`holding.sustain`, `holding.released`) and trial 62's condition are both meant to generalise it. A mark
   (`world.py:4490-4495`) is what it would replace.
8. **`invent_discovery`** (`scenes/explore_actions.py:105-151`) with `discovery.make_place` and `make_track`: the only typed
   creation proposal that exists (a contract, engine validation, a capped store, re-applied at every open, rolled back with the
   turn). It is the pattern for a place; it has no kept no, no fading, and its call is inside the transaction.

---

## 11. Where a document and the code disagree (the code is trusted)

| The document says | The code does |
|---|---|
| `GOALS.md:233`: "The ruling is kept, a no included, so asking again never re-rolls it." | True of `act_rulings` only, and there keyed to wording, period of day and the things lying here (section 3) |
| `GOALS.md:233`: "what is never visited fades" | Parts, found places, ruled people, hidden records and locks never fade (section 4) |
| `GOALS.md:185` (f603): what the old path made true "is kept, beside the act's own changes: the effect an act's words read as ... and the place's mark" | Unreachable unless `DND_IMPROVISED_EFFECT_CHOICES=1` (R6). `data/rules/improv.yaml:1-5` still describes it as current |
| `GOALS.md:254` Q18: coined place names "should be walkable aliases" | A coined name in speech is sent back (`truth.py:698-702`); no alias store exists |
| `GOALS.md:269` Q33: "a real item for improvised acts" | A ruled thing is a loose object on the ground; no change word makes a pack item (`changes.yaml`) |
| `engine/features.py:8-10` docstring: adoption "when a passage of the narrator names one, or the player goes to one" | Only where `grows_here` |
| `docs:design/70_engine_map/S05...:480`, `42_the_playable_hour.md:188`, `66...:132`: 6 loose things a place | `data/rules/objects.yaml:18`: 12 |
| `data/rules/explore.yaml:16`: at a lead "asking after it always finds it" | The roll passes, but the model may answer `found: false` or the engine may refuse the proposal; then "a lead came to nothing" (`explore_actions.py:77-83`) |
| `00_start_here.md:121`: doc 05 "Steps 1, 2 and 6 built; 3, 4, 5 and 7 not" | Agrees with the code |

---

## 12. Open questions for the designer

1. Should a request be answered when the passage is shown (f394's timing) or when the player reaches for the thing (doc 42 step
   5)? The owner has not ruled; doc 42 holds it "for a decision of its own".
2. Is the world's answer the world's (one per place and thing) or the character's (today's `act_rulings` are per character)?
   Doc 45 rule 4 suggests the answer is the world's and the knowing is the character's.
3. May a town grow parts at all, and by which kinds? Doc 05 section 5.1 and its question 1 (leave, a key, stealth or force for a
   private part) were never answered.
4. What should fade, and what should a place's cap do when it is full: refuse, or let the oldest unvisited part go?
5. Does "no switch" (doc 72, D30) or "behind a switch on main" (`CLAUDE.md`) govern a new mechanism here?
6. What does the live model actually pick for "I go into the back room": `look`, `move` or `other`? Nothing in the repository
   measures it, and the three end differently.
7. Is the player-named part in the wild (H7) meant to stay free of any ruling?

---

## Appendix: probe output (HEAD 51223b4, stand-in model, 2026-12-22)

Scripts: `session-scratch/survey/worldgrowth_probe/probe_{a..f}_worldgrowth_test.py`. Each calls a
handler inside an operation, as `tools/sim/act_595_test.py` does. Intents and rulings were supplied by me.

**Probe A, the Tilted Plough (an inn in Parth).** `grows_here: False`, no parts after entering.
- move "the back room" -> narrator event "The player walks a short way, still within the Tilted Plough, to the back room.
  Describe getting there and what is there, from what this place is known to hold; add no one and nothing of value."; refusal log
  `facade`; parts `[]`.
- `adopt_from_passage("...into the back room, and beyond it the cellar stair.")` -> `[]`.
- pick_up "a loose stone" -> the `SCENERY_PICKUP` event; things `[]`; pack `[]`; no refusal row.
- other "I carve my initials into the table." with a plain yes (`works` given, no needs, no changes) -> page "Your action could
  not be settled. Nothing was spent or moved."; marks `[]`.
- the same with the table as a needed thing -> object `the long table` made (`ruled`), mark "the long table: a scarred oak table
  by the hearth", narrator told "the attempt was resolved ... THE WORLD NOW HOLDS ..."; nothing anywhere holds the initials.
- other with a needed feature "the double doors" -> part `('the double doors', 'hollow', 'ruled', 'known')`.

**Probe B.**
- need "the cellar door" -> `feature:tilted_plough:cellar_door`, kind `hollow`, origin `ruled`, depth 1, holds `none`.
- a second act, `access: closed` on its code -> "The cellar door is barred now."; `now: {'barred': 0}`; a move to it: "The way to
  the cellar door is barred."; a move to the trading square: arrived.
- three people called for -> a tinker, a wanderer, then "Nobody comes." (why: "no more people appear here today").
- a no ("I grow wings...") -> model asked 1, again at once 0; after nine hours (evening to deep night) asked 1.
- reopen -> the same parts (the door still barred), marks and 5 residents; `appeared_today` 0; 6 kept rulings.

**Probe C, the Greywood.** Kinds `['clearing', 'grove', 'hollow', 'spring', 'overlook', 'ruin']`; first visit made 3 parts.
- one passage naming a sunken glade, a rusted lantern, a charcoal burner, a turf hut, a cold spring, a brook, a watch tower ->
  adopted `the sunken glade` (holds a cache) and `the cold spring`; no object, no person.
- move "the fern hollow" -> adopted, origin `player`, holds a lair ("There are signs that satyrs den here").
- move "the tide pool" -> not adopted; fell to explore; the stand-in's proposal became a track to Willowmead.
- 14 x "further in" within the hour -> 3 grown, 9 parts, `room: False`; six more hours -> still 9; the narrator told "the place
  ends here".
- a ruled need for "the hunters' ledge" with the place full -> "There is no hunters' ledge here, and nowhere it could be."

**Probe D.** The same line three times: a need that made a thing -> model asked 1, 1, 0. A need that made a part -> 1, 0, 0.

**Probe E.** `other` step with `mark` set and a plain yes -> "Your action could not be settled", marks `[]`. `look` step with the
same `mark` -> "Remembered here: initials carved into the table by the hearth".

**Probe F.** After a ruled "loose hearthstone": the entity exists; the place's marks hold its words; `lying_here()` (the reader's
ON THE GROUND HERE source) is `[]`; the act's TARGETS list `o1 the loose hearthstone`.

---

## Not read

In my scope, not opened or only in part. Nothing here was assumed.

- `scenes/part_actions.py` lines 1 to 690 (the inspection and evidence code of c157 to c164). Read from 690 to the end.
- `scenes/world.py`: read only the ranges cited (about 900 of 7,371 lines). The talk handler before 5868 and after 5967, the
  turn driver, `turn()` and the audit were not read.
- `scenes/road_actions.py`: read 28-70, 285-312, 530-640, 805-845 only. `roads.make_stop` and the stop's people were not read.
- `engine/moments.py`: read 100-250 only. `engine/pulse.py`, `engine/events.py`, `engine/situation_parts.py`: grep only (caps on
  new people, arrivals).
- `engine/physical_placement.py` beyond line 60, `engine/registered_opening.py`, `engine/improv_material.py`,
  `engine/owned_act.py`, `engine/act_object_scope.py`, `engine/markers.py`: switched-off trials; headers or grep only.
- `engine/holding.py`: the header and the function list only.
- `engine/act.py`: read 1-160, 160-262, 280-500, 560-1000, 1080-1429. Not read: 500-560 (falls), 1000-1080 (taking up a waiting
  act).
- `data/rules/look.yaml`: two keys only. `data/rules/improv.yaml`, `features.yaml`, `explore.yaml`, `towns.yaml`, `act.yaml`,
  `objects.yaml`, `changes.yaml`: read whole. `data/rules/truth.yaml`, `interpret.yaml`, `road.yaml`, `situations.yaml`: grep.
- `npc/authored.py`, `npc/prompts.py`: not read.
- Docs: read 05, 51, 55, 66 whole; 66a its head; 42 only its "things" facts and step 5; 40 only the passage on a narrated person;
  64 lines 1 to 666; 72 only the commitments table, the order of work, the start of section 8 and four passages found by grep;
  `72_engine_plan/ACTS_TODAY.md` lines 1 to 140; `66_goal_scores/report.md` lines 1 to 175; `70_engine_map/S05` whole. Not read:
  docs 02, 21, 26, 56, 62, 67 to 71, 73, and the four surveys under `66_things_taken_and_made/`.
- Tests: docstrings only, of the files named in section 8 and appendix; no test body was read in full except the head of
  `act_595_test.py` and one case of `refused_thing_839_test.py`. `tools/nightbot.py:973` (the bot acting on a narrated part) was
  not read.
- Not measured: anything with the real model. Every `[probe]` used the stand-in. The full suite was not run.

**Changes**
`2026-12-22 02:09 +0000 | claude fable 5.2 | first written: the worldgrowth survey for the architecture design`
