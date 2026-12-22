# Fact-check of the worldgrowth survey

Checked: `docs/design/80_what_an_act_leaves/survey/S_worldgrowth.md` against `/home/user/dnd_ai` at HEAD `51223b4`
(branch `claude/trusting-albattani-ihr2uf`), on 2026-12-22. Read-only on the repository: nothing in it was edited, created or
committed by this check. Three untracked files appeared in the repository while I worked (`data/replay/unintended.yaml`,
`tools/unintended_run.py`, `tools/sim/unintended_run_1000_test.py`) and a suite was running; they are another session's, not
mine, and I did not open or touch them.

How: every cited line was opened; switches were read in the data files and `config.py`; the survey's six probes were re-run in a
folder of my own; seven new probes were written and run (stand-in model `simlib.Stub`, saves and logs in the scratchpad, bytecode
writing off). Scripts and saves: `session-scratch/fc_worldgrowth/`. A probe shows what the ENGINE does
with a reading and a ruling that I supplied. Nothing here was measured with the real model. The full suite was not run.

**Trust: medium.** No claim is flatly wrong. Every line reference I opened leads where the survey says, all six of its probes
reproduce exactly, and its counts reproduce exactly. But five of the fourteen claims are overstated as universals, and the survey
missed one engine rule that swallows requests (the "never made twice" test), a consequence that punishes a refused theft, and two
owner rulings of 2026-12-03 that bind this area.

---

## 1. The fourteen claims

| # | Claim (short) | Verdict | Evidence, and what is off |
|---|---|---|---|
| 1 | Towns, cities, villages and their buildings grow no parts; a move, an explore and a passage make nothing there | **confirmed** | `engine/features.py:68-73`; `scenes/part_actions.py:729`, `:1088`. I ran `grows_here` over the loaded world: 191 places, 138 settled (29 town, city or village, 109 with a parent), all 138 False, all 53 others True; one place with authored `features` (`tidepool_caves`). Probe A re-run: no part. One caveat, carried under claim 2: an explore step from inside a building makes no part, but it can add a track off the building. |
| 2 | A move to something a town place does not hold ends either as a 5-minute prose walk logged `facade`, or as "You look about for X, but nothing here goes by that name." | **partly** | Both endings are real and the lines are right (`scenes/explore_actions.py:22-36`; `scenes/world.py:5557-5558`, `5568-5569`, `5395-5403`; `data/rules/explore.yaml:10`; play journal lines 150 and 231 read as quoted). But the same function has at least two more endings for the same kind of request (probe `fc1_moves_test.py`, at the Tilted Plough). (a) `world.py:5539` skips the whole block when the words are a substring of ANY place name in the world; the line then falls to `travel_route` (`5593`) and is told "You don't know a way there from here." (`5640`). "the hearth", "hall", "yard", "bar", "well" all end this way in the probe ("the hearth-hall of the marshal", "Dustwell", "the Hollow Barrows"...); "gate", "tower", "market", "forge" and "the river" sit inside place names the same way (not probed). (b) `world.py:5560-5563`: words holding "follow", "trail", "track", "path", "explore", "hidden", "wander", "shortcut" send it to `on_explore`. "I follow the alley behind the inn." spent 227 game minutes and made a track from the inn to Willowmead. Also: the facade test is a prefix match of words of 4+ letters against the place's `visible` lines and the last kept passage, whichever place that passage was written at. |
| 3 | The only request-driven path that turns an unauthored part, person or thing into saved state is an act ruling's needs, made by `ruling.make_room` | **partly** | True in a town or building for a part and a person, and true that `make_room` is called from `engine/act.py:1124` and tests only (grep). Lines right: `llm/contracts.py:531-537`, `2029-2030`; `engine/act.py:1119-1124`; `engine/ruling.py:276-313` (293, 300, 308). False as a universal, by the survey's own sections 0, 1.2 and 1.5: a move or explore in a wild place adopts a player-named part with no ruling (`scenes/part_actions.py:729-730`, origin `player`; probe C re-run made `the fern hollow`) and `go_deeper` grows one (`:836`); an explore makes a saved place or track (`scenes/explore_actions.py:105-151`), in a town too (claim 2); a theft makes a saved hidden record that becomes a key item when taken (`scenes/law_actions.py:259-301`, `193-198`), and `invent_lock` a saved lock (`421-430`). The road's old ruling (`scenes/road_actions.py:776`) makes nothing. |
| 4 | A ruled part with no kind word and modifier takes the first kind of the biome list, `hollow` in a town, and its contents are rolled from the wild-place weights | **confirmed** | `engine/ruling.py:290-292`; `data/rules/features.yaml:51`, `73`; `engine/features.py:275-298`, `316`. `kinds_here` returns `hollow` first for all 138 settled places (biome None or `urban`, neither in `grows`). Probes A, B, D re-run: `hollow`. Three details: a need of kind `way` takes `tunnel`, not the biome's first kind (`ruling.py:291`); "back" is a stop word (`features.py:38`), so "the back room", "the back passage", "the back stairs" all fall to `hollow`, while "the store room" is a `chamber` and "the cellar stairs" and "the bell tower" are a `ruin`; no good grows in `urban`, so in a settlement the roll is in effect none 53, cache 12, clue 12 of 77. |
| 5 | A change must target a code already in TARGETS, so it cannot land on a need; a ruled yes with no change, need or recognised personal action is told "Your action could not be settled. Nothing was spent or moved."; `works` is not read on that path | **confirmed** | `llm/contracts.py:2054-2056`; the grammar offers existing codes only (`engine/act.py:187-213`); `engine/act.py:1167-1168`, `1240-1241`; `engine/act_outcome.py:113-121`; `data/rules/act.yaml:24`; `.works` in `engine/act.py` only at 873 and 883. Probes A and E re-run. Three additions. A body feat and a stand-in power also save the act from that line (`act.py:1164-1167`). `works` is read by nothing on ANY shipped path: `tools/sim/act_bounded_609_test.py:66` asserts it is not in what the narrator is told. Through real turns (probe `fc7_kept_test.py`) the page shows that one note and no passage; the same line typed again replays it with no model call (the yes is kept), and only a rewording is asked again. |
| 6 | Picking up something the game holds no item or object for is narrated, stored nowhere, and no refusal row is written | **partly** | True of the last branch (`scenes/inventory_actions.py:882-885`; `scenes/world_prompts.py:126-131`; `tools/sim/scenery_test.py:30`; probe A re-run). Not true of every absent thing: a name that reads as coin (`:872-874`) or as one of the 30 catalogued goods or a raw material is refused by the engine, with a refusal row (`:877-881`). `inventory.is_good` says "a rope", "a torch", "a candle", "a plank", "a bone", "wool" are goods; "a loose stone", "a stick", "a lantern", "a knife", "a key", "a bucket", "a fleece" are not. |
| 7 | People ruled in: two a place a day, a code constant and a scene attribute that is not saved; the people persist as residents | **confirmed** | `engine/ruling.py:33`, `139`, `273`, `343`; `engine/actor.py:241`. Probe B re-run: third call "Nobody comes."; after a reopen the count is 0 and the 5 residents remain. See missed item 6: the count is by place, not by town. |
| 8 | Parts never fade and the cap of 9 is permanent; loose things fade (30 days, 12 a place); found places and tracks never fade (40, 3 an anchor) | **confirmed** | `data/rules/features.yaml:91-96`; `engine/features.py:381-387`; no code moves a feature to `gone` or deletes one (`entities.move` on a feature only at `features.py:328` and `part_actions.py:786`; `delete_entity` is called at `engine/objects.py:300` and `engine/obligations.py:183` only; grep finds no direct state assignment on an entity). `data/rules/objects.yaml:18-20`; `engine/objects.py:202-204`, `306-318`. `data/rules/explore.yaml:20`; `engine/discovery.py:38-42`; places and tracks are only appended. Probe C re-run. Details: the 9 counts unseen first-visit parts too; a thing's fading is lazy (`trim` runs only in `make` and `drop`, `here(now)` hides a faded one before then); once an anchor holds 3 finds every later search there fails without a roll and still costs 2 to 4 hours (`explore_actions.py:69-71`; probe `fc2_explore_test.py`). |
| 9 | A kept act ruling, a no included, is per character and reused only while words, place, capabilities, period of day and every thing lying here are unchanged; 64 a character, 60 days | **confirmed** | `engine/act.py:325-343`, `398-420`, `434-448`; `data/rules/act.yaml:8-10`. Probes B and D re-run (a no re-asked after nine hours; calls 1, 1, 0). Details: the words are the whole typed line less filler (`act.py:793` passes `text`); the key also holds a hash of the line's earlier refused steps and the step's ordinal; every target the ruling named must be in the same state (`:415`); there are eight periods a day (`engine/clock.py:15-26`), so a no can be re-asked eight times a day. |
| 10 | Outside the act ruling no refusal is remembered: a failed search stores nothing and each new one costs 2 to 4 hours and rolls again; a not-plausible theft target and a refused lock return before anything is stored | **partly** | Search and lock: confirmed (`scenes/explore_actions.py:69-87`; `data/rules/explore.yaml:6`; `scenes/law_actions.py:421-430`; probes `fc2` and `fc4`: ten searches in the inn cost about 31 game hours, the model was asked again for the lock each time, nothing stored). Theft: the object is not stored (`law_actions.py:268-277`), but the attempt is. `on_steal` forces `degree = "failure"` when nothing is there (`:141`), the person robbed always notices a failure (`data/rules/law.yaml:26`), and a `Theft(took=False)` event is published (`:161`). Probe `fc4_theft_test.py`, three asks for "a silver flute" from the innkeeper: trust 50, 35, 20, 5; heat 0, 15, 30, 45; a memory written; the model asked each time; no refusal-log row at all (`self.failed` writes the turn's record only). |
| 11 | As shipped the improv effects never land: `world_improv.land` is reachable only through a confirmation that needs `DND_IMPROVISED_EFFECT_CHOICES=1` | **confirmed** | `config.py:17` (off unless the variable is "1"); `engine/world_improv.py:269` returns before any question is asked; `land` is called at `:326` and in `tools/sim` only; `engine/act.py:832-833` strips `place_effect`, `:233-238` leaves it out of the grammar, `:1276`; `world_improv.read_effect` is called from `tools/sim` only (the fight has its own in `scenes/combat_scene.py:173`). `apply_changes` and `vantage` are reached from `land` only. |
| 12 | Narration is not checked for invented people, things or places; the coined-name check needs `spoken()`, which `Narration` lacks; the only invention check is bestiary creatures | **confirmed** | `llm/gateway.py:362` (`hasattr(result, "spoken")`), `:378`, `:396`; `llm/contracts.py:1376-1378`; `engine/truth.py:663-706`; `engine/phantoms.py:95-108`. What else a passage is read for, none of it people, things or places: coin (`gateway.py:407-412`), words put in someone's mouth (`scenes/voice.py:117-120`), a result the engine contradicts (`scenes/world.py:4942-4943`, `4955-4972`), the journey's clock. The arrival roster check is off in data (`data/rules/routines.yaml:13-15`: `enabled: false`, `check_mode: count`). |
| 13 | Facades are counted at three call sites, all in `scenes/explore_actions.py`; the only recorded counts are 44 scripted 60-turn plays of 2026-11-10/11: 6 facades, 3 dead ends, 46 made (33 narrated, 13 ruled) | **confirmed** | grep of `facade_met`, `"facade"`, `dead_end`: lines 32, 72, 79 and the readers `tools/latency.py:815-833`, `tools/acceptance.py:174-175`. My own script over every file holding "Facades met": 44 files (prose_a1 25, prose_baseline 14, prose_a2 5), each "60 turns", sums 6 / 3 / 46 (narrated 33, ruled 13) / 47 said no to / 10 changed; commits of 2026-11-10 and 11; f603 is 2026-11-12. |
| 14 | A thing a ruling made is not listed to the reader of the next typed line: left out of ON THE GROUND HERE because its words are a mark, and the reader is given no marks | **partly** | The list: confirmed (`engine/objects.py:160-173`; `scenes/world.py:190-195`, `5170`; probe F re-run; probe `fc5_reader_test.py` through real turns: "ON THE GROUND HERE: nothing" on every later line). But the reader of the next line IS told of it, in RECENT SUBMISSIONS (c160, on by default; `data/rules/interpret.yaml:25`: 3 turns): `"outcomes":[{"kind":"made","detail":"the loose hearthstone is here: a flat stone, loose in the hearth, from the hearth"}]` and the page's "Remembered here: ..." line, for the next three submissions, then nothing. And the engine takes the thing by its words whether or not it was listed (`scenes/inventory_actions.py:875`; probe `fc6_misc_test.py`: carried, its mark taken off). A ruled PART is listed under PLACES by its ref for good. So the gap is narrower than R3 says: no code for the reader to choose, and no word of the thing after three lines while its mark stands. |

---

## 2. What the survey missed or has backwards (most important first)

1. **"Never made twice" is a loose word match, and it swallows a second thing of the same head word.** `features.find`
   (`engine/features.py:473-489`) takes a part when one own word is shared (score 3); `objects.find`
   (`engine/objects.py:225-236`) the same for a thing. `ruling.verdict` (`engine/ruling.py:250`), `make_room` (`:288`) and
   `act._to_make` (`engine/act.py:1090`) all use them to decide the world "already holds" a need. Probe
   `fc3_second_test.py`: with "the cellar door" made, a need for "the front door" and one for "the kitchen door" made nothing
   and the page read "Your action could not be settled."; with "the long table" made, "the round table" and "a table leg" the
   same; a move to "the front door" walked the character to the cellar door. The survey's seam 1 lists "never twice" as a sound
   part of the existing service. It is the opposite: one door, one table, one window a place.
2. **A refused theft is punished, every time it is asked, and is counted nowhere.** See claim 10. The world's "nothing of the
   kind is here" costs 15 trust and 15 heat a time with the person named, and writes no `facade`, `dead_end` or `refused` row.
   The survey calls this path "asked again"; it left out the cost.
3. **Two owner rulings of 2026-12-03 that bind this area are not in the survey's constraints.**
   `docs/design/72_engine_plan.md:3749-3754` (and `:1655`): "What an improvised act may change by itself on a success. Its
   ruling names the change and what it is done to. The engine checks that against the world, sets how hard and how long from
   its own tables, and keeps a lasting fact that records what sustains it and how it ends. No question is asked for an ordinary
   act." It replaces `world_improv.land` and c181's question, and `GOALS.md` is not reworded until the owner has seen the
   wording. And `:3757-3763`, on c201, the source of "could not be settled": "I'd retire the verb-pattern check as the judge of
   what the player meant. I'd keep the requirement it was trying to enforce". Also there: doors get two sides in stage 4
   (item 8); the new placing is held back from live play until the safeguard of intent is ready (item 10); whether a shut part
   also stops the way to the parts behind it is left open (D16, item 12). The survey says it read doc 72 only in part.
4. **In a town building a line can cost hours and write map state.** See claim 2. An explore step, or a move with "follow",
   "path", "hidden" and the like, runs the off-the-map search from inside the inn: probe `fc2_explore_test.py` made three tracks
   whose `from` is `tilted_plough` (to Willowmead, the Willowmead wetlands, Kelpmoor), after which the inn's three finds are
   spent for good and every later search there costs 2 to 4 hours and fails. The reader's own instruction for `explore`
   (`engine/actions.py:83-86`: "look for a shortcut or a hidden way") points lines such as "I look for a hidden cellar" at it.
5. **The place-name guard at `scenes/world.py:5539`.** See claim 2 (a). A bare noun that happens to sit inside any of 191 place
   names never reaches adoption, the facade walk or `no_such_place`; it is told "You don't know a way there from here." and
   logged as an ordinary refusal. The survey lists this function's tail as a seam (section 10, item 2) without this branch.
6. **The people cap is by place, not by town, against the row the survey cites.** `engine/ruling.py:273`, `343` key the count
   by `(location, day)`. Probe `fc6_misc_test.py`: two people called at the inn, then two more at the trading square, same day,
   same town. `GOALS.md:209`, which the survey lists as binding (constraint 9), says "2 a day in one town". With the count also
   lost at a close, the owner's cap does not hold in either direction.

Smaller: `docs/design/meravia_review.md` (2026-11-08; listed at `docs/design/00_start_here.md:203`) is a prior proposal for
exactly H1, H2 and R1 (its recommendations 1 and 2: adopt a real part when `part_of_here` matches, and make a failed search
leave a lead or a cost) and is not in the survey's section 8. And claim 14's finding means R3's "high" should be re-weighed.

---

## 3. What held up

- All 14 claims' line references lead where the survey says (about 60 opened).
- Probes A to F re-run in my own folder: the same output as the appendix, line for line where I compared.
- The counts: 191 / 109 / 29 / 1; 44 summaries and their sums; 64 and 60; 12, 4 and 30; 40 and 3; 9, 3, 2 and 3.
- Switches read in data or `config.py`, not prose: `arrival_visits.enabled: false`, `marker_relations: false`,
  `IMPROVISED_EFFECT_CHOICES` off, `ACTION_CONTRACT_PILOT` off.

## 4. Not checked

- Anything with the real model: what Gemma reads "I go into the back room" as, or what it rules.
- The survey's sections 8 and 11 beyond the rows the claims rest on; its doc quotations other than those named above.
- `engine/holding.py`, the switched-off trials, the fight, and the road.

**Changes**
`2026-12-22 03:05 +0000 | claude fable 5.2 | first written: the fact-check of the worldgrowth survey, for the architecture design`
