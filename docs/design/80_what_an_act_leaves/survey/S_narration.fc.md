# narration.fc: fact check of the narration survey report

Checked `docs/design/80_what_an_act_leaves/survey/S_narration.md` (unchanged since 02:15) against `/home/user/dnd_ai`
at `51223b4`, 2026-12-22. Read-only: I edited, created and committed nothing in the repository. Three untracked files
appeared there while I worked (`tools/unintended_run.py`, `tools/sim/unintended_run_1000_test.py`,
`data/replay/unintended.yaml`); they are another session's, and I did not touch them.

Everything I ran, I ran in a scratch copy of the tree (`git archive HEAD`), with `MERAVIA_SAVES` and `MERAVIA_LOGS` in
scratch and `MERAVIA_NO_SERVER=1`. Scripts and outputs: `session-scratch/survey/fc_narration/`
(`fc_probe1.py` to `fc_probe10.py`, each with an `_out.txt`). In every probe the stub supplies the model's answers and
the engine is real, so a probe shows what the engine does with a given reading and ruling and what the narrator is
SENT. No live model ran: nothing here says what Gemma would write. Unlike most of the report's runs, my probes go
through the real `turn()`, so the turn's record is opened and closed and the audit runs as in play.

## 0. Verdict in short

- 14 load-bearing claims: 7 confirmed (1, 2, 4, 7, 8, 9, 10), 7 partly (3, 5, 6, 11, 12, 13, 14), 0 wrong, 0 unverifiable.
- The report's file and line citations are good: of the ones in the 14 claims, one is off by a line
  (`data/rules/memory.yaml` caps are on line 16, not 17). Its four runs reproduce line for line.
- Trust: medium. Nothing in the 14 is false as far as it goes, but seven are stated more strongly than the code
  supports, and three of those would mislead a design: towns and buildings do hold parts (claim 11), the save does hold
  how the player did it (claim 6), and the fixed refusal can come with a narrator call (claim 3). Outside the 14, the
  report's model-call counts for an improvised line are wrong (section 3.3 below).
- Section 3 lists six things in this area the report missed. The two I would act on first: the "could not be settled"
  answer is replayed from a kept ruling when the player types the line again (3.1), and an improvised change to a thing
  or a person writes no row of the turn's record at all (3.2).

## 1. What I ran

| Run | Result |
|---|---|
| The report's own four scripts (`exp_brief_test.py`, `exp_brief2_test.py`, `exp_brief3_test.py`, `exp_brief4_test.py`), run again in my scratch copy | Each exits 0 and its output matches the report's `_out.txt` line for line (204, 83, 15 and 5 lines; outputs in `fc_narration/rerun/`) |
| `tools/sim/act_bounded_609_test.py` | ALL PASS (12 checks); line 66 pins `KING["works"] not in said` |
| `tools/sim/claims_482_test.py` (after `git init` in the scratch copy; its fence calls `git ls-files`) | ALL PASS, "no rule reads a claim (the fence)" among them |
| `tools/sim/features_test.py`, `tools/sim/known_part_812_test.py` | ALL PASS |
| `fc_probe1`: the staff line through `turn()`, with an interpreter `mark`; a look next turn; a walk to the doors; a later ruling; close and reopen; a ruling that opens them | No PLAYER'S WORDS and no `works` in the request; marks `[]`; "Closed now" next turn and after reopen; the walk refused by a note; the later ruling's request never says barred; `state: opened` clears it |
| `fc_probe2`, `fc_probe3`: the Tilted Plough inn | A dropped change gives the fixed line AND a narrator call; a plain yes gives the fixed line alone; a feature need makes a part in the inn; a second ruling blocks it; the block is gone 25 hours later |
| `fc_probe4`: where the method is still held | The kept ruling row holds `works`, `why` and the change's `label`; the next reader sees the typed line and one outcome |
| `fc_probe5`, `fc_probe6`: a look's passage that swings the barred doors open | Shown as written after one call, kept, and handed to the next ruling as THE LAST PASSAGE; with coin added, sent back once |
| `fc_probe6`: counts and flags | 53 of 191 places grow parts; risk flags `['other_intent']` for an improvised step, `[]` for a look; `narrate_with` carries no parts |
| `fc_probe7`: three exchanges with the innkeeper, then an improvised line | RECENT NARRATION is two lines of her speech; the ruling's THE LAST PASSAGE is `the innkeeper: "Ask the thatcher, not me."` |
| `fc_probe8`: a change to a person, a thing made, a thing broken | Rows `[]` for the person and the broken thing; `made` row for the need; the next reader's outcomes `[]`, one, `[]` |
| `fc_probe9`: an unsettled step followed by a look in one line | The line goes on; the look's request carries "NOT DONE, never show it done: snuff every candle..." |
| `fc_probe10`: the unsettled line typed again | No ruling call the second time; the fixed line again; other wording gets a fresh ruling |

## 2. The fourteen claims

| # | Claim (short) | Verdict | Evidence, and what is off |
|---|---|---|---|
| 1 | A worked improvised act's request has no PLAYER'S WORDS line | confirmed | `engine/act_outcome.py:108-110`, `scenes/world.py:4933`, `scenes/world_prompts.py:210` read as cited. Ran through `turn()` for a part change, a person change and a thing change: none carries the line, and the only "staff" in the request is the gear line. The no, the failure and the wait carry it (`engine/ruling.py:355-357`, `engine/act.py:1299-1301`, `:1000-1001`). The exceptions are behind switches that ship off: `road_rescue.tell_attempt` puts "METHOD ATTEMPTED (the player's words): {text}" in the event (`engine/road_rescue.py:158-162`; `data/rules/road.yaml:10` `condition_needs: false`), and a placement's `_placement_sight` (`scenes/world.py:4778-4780`; `data/rules/objects.yaml:21`). In a line of several steps a catalogued step's own passage still carries the whole typed line |
| 2 | `works` is required and never told to the narrator; GOALS.md's f609 row says otherwise | confirmed | `engine/act.py:229-230` (the grammar requires it, minLength 1), `:55-56`, `:1289-1296`. Readers of `.works` outside tests: `act.py:873`, `:883` (under `OWNED_ACT_SEMANTIC`, `OWNED_ACT_AUTHORITY`, `config.py:19-20`, off), `engine/improv_material.py`, `engine/owned_act.py:88`, `scenes/contract_ruling.py:69` (excluded), `tools/ruling_eval.py:470`. `GOALS.md:186` is the f609 row; `llm/contracts.py:1992` repeats the stale wording. One addition: `works` is not discarded, it is saved with the kept ruling (3.1) |
| 3 | A yes or cost with no change, need or private act ends in the fixed line with no narrate call | **partly** | `engine/act.py:1167-1168`, `:1240-1241`, `engine/act_outcome.py:113-121`, `data/rules/act.yaml:24` as cited; ran: a plain yes gives `ActRuling` then the note alone. Off: (a) when the ruling proposed changes and the engine dropped them all, `unsupported` also asks the narrator for a passage whose whole event is "WHAT DID NOT HAPPEN (the game refused it; never show it happening): ..." (`act_outcome.py:118-120`). Ran: calls end `ActRuling`, `Narration`; the page is the fixed line and then a passage. The suite pins it (`act_bounded_609_test.py:87-92`). (b) The same line is reached, with shipped switches, from two more exits that the ruling's changes and needs do not prevent: `act.py:852-855` (the ruling chose `fail: object_breaks` and the typed words match no "load" pattern on a used thing) and `:857-859` (a thing's change the c201 word patterns do not bind, and no other change kept) |
| 4 | The turn's record lives one turn and is the only source of WHAT THE GAME DID THIS TURN | confirmed | `engine/ledger.py:14`, `:49-50`, `:132-150`; `scenes/world.py:2914`, `:3067`. Every such header is filled from the ledger (`world_prompts.py:232` from `world.py:508`, `:538`, `:4851`; `scenes/combat_scene.py:1791-1792`; `scenes/trade_narration.py:78` from `world.py:4912-4915`). Ran: the turn after the barring has no such line. Two things a design needs beside it: the rows outlive the turn in the operations record and the next reader is shown them for 3 turns (ran, `fc_probe4`); and the record does not hold every committed change (3.2) |
| 5 | A part's shut state is told to the narrator on every later turn and survives a close and reopen | **partly** | `engine/features.py:230-236`, `:513-529` as cited; ran through `turn()`: "Closed now: The way to the double doors is barred." next turn and after a reopen. Off: it is told on every later ORDINARY PLACE PASSAGE at that place, not every turn. `features.lines` has one narrator caller, `place_passage_request` (`scenes/world.py:4850`). No parts block in `narrate_with` (`world.py:491-519`: a sighting, a hunt's start; ran, no "Closed now"), `opening_telling` (`:521-553`: a fight's opening), a fight's round and aftermath (`scenes/combat_scene.py:1326-1334`, `:1776-1801`), or a talk's frame (`world.py:6476-6489`). And only `barred`, `dark`, `collapsed`, `marked` last until undone: `blocked` (24 h), `flooded` (6 h), `lit` (8 h), `fouled` (12 h) end on the clock, half as long on a partial, with no row and nothing told (`data/rules/features.yaml:109-118`; ran, `fc_probe3` D). What ends `barred`: a ruling naming `state: opened` or `cleared` on that part (ran), nothing else |
| 6 | Nothing records what keeps a part barred; the staff stays equipped and "carrying ash quarterstaff" | **partly** | `engine/act.py:1345-1350`, `engine/features.py:205-241` as cited. Ran: entity `now {'barred': 0}`, the staff equipped, the gear line unchanged. Off: nothing that the narrator, a later ruling or a rule READS holds the cause, but the save holds it. The kept ruling (`act_rulings`, state for replay) keeps the act's words as its key, the ruling's `works` and `why`, and the change's `label` ("barred with the staff" in my run): `engine/act.py:434-448`. The operations record keeps the typed line, shown to the next reader for 3 turns. Also: the staff cannot be the recorded means today by construction, see 3.5 |
| 7 | A walk to a shut part is refused; the ruling's TARGETS line does not show a part's state | confirmed | `scenes/part_actions.py:765-771`; `engine/targets.py:88-92`. Ran through `turn()`: the walk shows only the note, with a `closed` row and no narrator call; a later ruling's request has `f1 the double doors: tall doors with iron handles` and the word barred nowhere outside the BECOMES and CHANGES lists. The reader's PLACES line shows no state either. The report's "the one consumer" (section 0, point 6) is too narrow: with shipped switches the shut state is also read by `go_deeper` (`part_actions.py:834-841`), a companion's post (`scenes/party_actions.py:1024-1027`), the fight's ground at the actor's spot, tagged "narrow" (`engine/battlefield_builder.py:125-129`, c105), and closing in on quarry (`scenes/encounter_watch.py:227-229`) |
| 8 | Marks are free text capped at 12, read only by the narrator's LASTING MARKS line | confirmed | `scenes/world.py:4490-4495`. Readers of a place's marks outside tools and tests: the three narrator request builders (`world.py:507`, `:537`, `:4814`, into `world_prompts.py:224`), `objects._unmark` and `lying_unmarked` (`engine/objects.py:141-160`), `town_memory`'s dedupe (`engine/town_memory.py:62`). `docs/design/64_rebuild_handoff.md:281-283`, `:313`. Addition: the 12 are shared with the world's own writers (`engine/events.py:699`, `:1238`; `engine/stakes.py:185`; `engine/pulse.py:885`; `engine/town_memory.py:63`; `scenes/road_actions.py:821`), newest kept, so a player's mark can be pushed out by the town's events with nothing told |
| 9 | The interpreter's `mark` is not applied when the step is an improvised act | confirmed | `scenes/world.py:4138-4139`; `engine/act.py:774`. The report's case A does not isolate it: that act was unsettled, and `world.py:4130-4131` returns before the mark line for any unsettled act. I ran the clean case: a WORKED act (the doors barred) whose step carried `mark: "a quarterstaff slid through the handles of the double doors"` left marks `[]`. The reader's own prompt makes the gap exact: kind `other` is "barring a door, rigging a snare, ... carving a mark" (`engine/actions.py:186-189`) and `mark` is for "carving something, ... setting a snare" (`scenes/world_prompts.py:53-55`). Not skipped: `on_other`'s camp, rest and clue-reading exits (`world.py:7342-7354`), which never reach `act.act` |
| 10 | Place effects are stripped unless `DND_IMPROVISED_EFFECT_CHOICES=1`, which ships off | confirmed | `engine/act.py:832-833` (the grammar and the prompt offer `place_effect` only with the switch: `:233-238`, `:295-301`); `config.py:17`; `land` has one caller, `engine/world_improv.py:326`, reached only from `scenes/world.py:3626`; `docs/design/71_two_trees.md:126`; `docs/design/72_engine_plan.md:3749-3754`. Detail: the contract's effects are block, climb, rig, signal (`llm/contracts.py:1981`); only rig leaves a mark, block writes a part's `blocked` for 90 minutes, climb and signal have empty marks (`data/rules/improv.yaml:28-55`). improv.yaml's "hidden here", "moved" and "broken" marks can land on no path, switch or no: the report's R2 is wrong on that detail |
| 11 | Named parts are adopted only in wild places; a town or building never grows parts; one authored list | **partly** | `engine/features.py:68-73`; `scenes/part_actions.py:1085-1102`; `scenes/world.py:4983`; `data/world/places.yaml:2157` is the only authored list. By the engine's own test 53 of 191 places grow parts, none a city, town, village, square, inn, shop, smithy, temple, guild, workshop, yard, guardpost or palace. Off: a town or a building does come to hold parts, through a ruling's need. `ruling.make_room` adopts a feature or way need with no `grows_here` test (`engine/ruling.py:287-298`), within 9 a place and 3 an hour. Ran in the Tilted Plough (`grows_here` False): "the rafters" made (origin `ruled`), listed in the narrator's parts and as TARGETS `f1`, then blocked by a second ruling and shown "Closed now". The report's own run E made the same part. A known part is walked to wherever it was made (`part_actions.py:709-734`, f812). So the report's "Parts exist where `grows_here` is true" (2.4) is wrong, and R4 is a two-ruling gap, not an absence |
| 12 | The only model-free checks of a passage against state: roster creatures, coin when none moved, locks, refused or failed transfers, encounter observations, trade terms | **partly** | `llm/gateway.py:392-399`, `:407-412`; `engine/outcome_prose.py:81-127`; `scenes/trade_narration.py:319-357`. Ran through `turn()`: a look's passage that swings the barred doors open and drops the staff was shown as written after one call. Off, and minor: the list leaves out `contradicts_nothing` on an event carrying the NOTHING marker (`engine/voice_rules.py:182-195`, `scenes/world.py:4957-4972`; set only by `scenes/law_actions.py:216`, `:224`), which the report's own 4.2 has. Outside the ordinary passage, a fight's passage is tied to the engine's blows by its `[hN]` markers (`scenes/voice.py:141-144`) and a frame to its speaker by its contract (`llm/contracts.py:1495-1528`). The thrust stands: no check reads a part's, a thing's or a person's state |
| 13 | `recent_narration` keeps 6 passages, shows the narrator 3 and the ruling 1, carries no place, is state | **partly** | `scenes/world.py:395-396`; `scenes/world_prompts.py:235`; `engine/act.py:85-86`; `storage/campaign.py:1171-1172`; `engine/actor.py:185`; `storage/statehash.py:35-36` (ran: `story` is among the kv keys counted as state). Off: the six are entries, not narrator passages. Every unframed spoken reply is one (`world.py:6459`), and so are frames (`:6503`), camp and mentor lines, the stay's line and engine fact lines. Ran: after three exchanges the narrator's RECENT NARRATION was two lines of the innkeeper's speech and the ruling's THE LAST PASSAGE was `the innkeeper: "Ask the thatcher, not me."`. The passage that told an improvised act leaves the narrator's three after two or three replies |
| 14 | A spoken promise or claim is kept as that person's memory, shown in their later request; no rule may read it | **partly** | `npc/life.py:703-710`; `engine/memory.py:15`; `data/rules/memory.yaml:16` (not 17) and `:23-25`; `npc/prompts.py:414-428`, `:498`. The fence ran and passes. Off: "is kept" is conditional on the replying model. `they_promised` is in the reply's schema only when the player's words hold one of the promise words (`data/rules/brief.yaml:46-48`; `engine/brief.py:89-93`; `npc/life.py:465`, `:543`), and is cut to its first clause, 16 words, 120 characters; a claim is kept only if the model fills `remember`. The engine reads nothing from the player's words itself. The 12 shown are the last 12 of a 24-row window (`storage/campaign.py:211`, `:1363-1372`) |

## 3. What the report missed or put backwards

### 3.1 The "could not be settled" answer is replayed from a kept ruling (a path that swallows a line)

`decide` keeps the ruling before `resolve` runs (`engine/act.py:890-893`), so a ruling that then ends in the fixed line
is kept like any other. The same line typed again at the same place and time of day is answered from the kept row with
no model call (`act.py:405-420`, the reuse rule).

Ran (`fc_probe10`): "I snuff every candle in the room." ruled a plain yes gives the fixed line. Typed again, with the
stub now ready to give a ruling the engine could write, the calls are `ActionPlan, AuditMeaning, AuditVerdict,
ActionPlan` and no `ActRuling`: the fixed line again. "I pinch out all the candles in the room." gets a fresh ruling and
works. So a player who repeats a sensible line is refused for as long as the row lasts (64 a character, 60 days unused,
`data/rules/act.yaml:8-10`), and the model never gets a second try at that wording.

### 3.2 An improvised change to a thing, a person or a situation's part writes no row of the turn's record

Only a part's state (`changed`, `engine/features.py:240`) and a made need (`made`, `engine/ruling.py:311`, `:344`,
`features.py:335`) are rows. A thing broken, mended, hidden, found, destroyed or moved (`engine/act.py:1351-1367`,
`engine/objects.py:274-303`) and a person's change (`act.py:1377-1394`) add to the event string and nothing else.

Ran (`fc_probe8`): "the innkeeper is afraid now." and "the dry stick is broken now." each left the turn's rows `[]`, no
WHAT THE GAME DID line, and `outcomes: []` in the next reader's RECENT SUBMISSIONS. So a person answering that turn
(`ledger.decided`), the stand-in for a lost passage, the operations record and any check "built from the turn's
committed rows" (the report's seams S4 and S6) see nothing of them. The change itself is in state (the thing's state,
the person's mood); of the event, the journal's deed is the only record (`act.py:1244-1251`).

### 3.3 The audit fires on every line with an improvised step; the report's call counts are too low

`engine/intent_audit.py:247-248` flags any plan holding an `other` step ("other_intent"). Ran: `risk_flags` gives
`['other_intent']` for "I whistle a tune." and `[]` for "I look around.". With `config.py:78` `AUDIT_ENABLED = True` the
path for an unintended input is read, audit meaning, audit compare, ruling, passage: 5 calls when the audit agrees, 6
when it does not. The report says 3, "5 when the audit fires" (section 1), and "2 in play when the audit does not fire"
(H1). For this class it always fires. When the audit's calls cannot be made, or its second reading does not stand, the
line is asked back and nothing is done (`scenes/audit_actions.py:206-213`): an improvised line can be lost before any
ruling. `tools/acceptance.py:82` turns the audit off, so that tool does not measure this.

### 3.4 An uncaught contradiction becomes the next ruling's evidence

The passage that contradicts a standing fact is not only shown: it is kept in state (`scenes/world.py:4982`), read for
parts to adopt (`:4983`), shown for the next three entries as RECENT NARRATION, and handed to the next ruling as THE
LAST PASSAGE (`engine/act.py:85-86`), while that ruling's TARGETS line shows no state.

Ran (`fc_probe6` e): after a look's passage swung the barred doors open, the next ruling's request held
`f1 the double doors: tall doors with iron handles`, `THE LAST PASSAGE: You lean on the double doors and they swing
open onto the street. ...`, and the word barred nowhere. The entity still held `{'barred': 0}`. The ruling's only word
on the doors was the false one.

### 3.5 The ruling cannot name the character's own gear or pack

TARGETS lists people, companions, parts, things of the world lying here or carried in hand, roads and situations
(`engine/targets.py:76-122`). Worn gear and pack items appear only as words in THE CHARACTER line
(`engine/act.py:77-78`, `:89`). So "with my staff" can be neither a `uses` code nor the target of a change; no change
word takes an item out of the hand or the pack; and the five kit goods are checked as held and never spent
(`act.py:963-972`, `:1084-1095`). The staff still reading "carrying ash quarterstaff" is by construction, not one
handler's omission. Doc 72 stage 4a's mover is the planned answer; a design cannot assume the ruling can say it today.

### 3.6 The kept rulings are a store the report does not list, and they already hold the method

Save row `act_rulings`, per character (`engine/act.py:405-448`): the act's words, the place, what the character could
do, the time of day and the things lying here, the targets the ruling read with their states, and the whole ruling.
The model already writes two fields that say how the act was done: `works` (300 characters) and each change's `label`
(60; `llm/contracts.py:1967` calls it "a few words for it, for the telling only"; `data/rules/act.yaml:14`). Both are
saved, neither is read by any code but the pilots, and the row is state for replay (ran: `act_rulings` is among the kv
keys the state hash counts). A ruling that named no target is not let go when a part's state changes, since only the
states of the targets it named are compared (`act.py:411-416`).

## 4. Smaller errors in the report, outside the 14 claims

- Section 0 point 2 and H2 say `works` is "discarded": it is saved (3.6).
- Section 2.2 row E, "No narrator call": not when changes were dropped (claim 3).
- Section 2.4, "Parts exist where `features.grows_here` is true": no (claim 11).
- R2: improv.yaml's "hidden here" mark is not reachable behind the switch either (claim 10).
- The header of the narrator's parts block reads "the player can go to each" above a line that says "Closed now"
  (`scenes/world_prompts.py:221`): the brief contradicts itself for a shut part. The report quotes the block and does
  not say so; doc 72 stage 4a plans a second header.
- In a line of several steps an unsettled step does not stop the rest (`engine/actions.py:186-189`,
  `needed_by_rest=False`), and the line's other passage is told "NOT DONE, never show it done: <summary>" (ran,
  `fc_probe9`). The report shows this row only as an artifact of its `handle()` probes.

## 5. Limits

- Stub model throughout. Nothing here measures what the real model rules or writes.
- Not checked: sections 8 to 11 of the report beyond the switches and the two doc citations in claim 10; the figures it
  quotes from design docs; anything under `C:/Users/tstil/`.
- By reading, not run: the fight's opening and round requests (claim 5), the c105 readers of a shut part (claim 7),
  the two extra exits to the fixed line (claim 3 b).

## Changes

2026-12-22 03:04 +0000 | claude fable 5.2 | written as the fact check of the narration area's survey report, for the design session
