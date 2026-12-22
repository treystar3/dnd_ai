# trace.fc: fact check of the trace survey report

Checked `docs/design/80_what_an_act_leaves/survey/S_trace.md` (reader 15 of 15, the one who ran the game) on
2026-12-22. Read-only: I edited, created and committed nothing in the repository.

**The checkout moved while I worked.** The report is written against `51223b4`. At 03:38 and 03:43 UTC another
session committed twice (`c6c66c7` f1000, the runner of unintended inputs; `3a3b679` f1009, the phone listener; neither
touches a file the report cites) and left f1001 in progress in the working tree: `engine/lasting.py`,
`data/rules/lasting.yaml`, `docs/design/80_what_an_act_leaves.md`, three `lasting_*_1001_test.py`, and edits to
`engine/objects.py`, `engine/holding.py`, `engine/purse.py`, `storage/campaign.py`, `data/rules/lifecycles.yaml`,
`data/rules/moves.yaml`. So every line number below was read in a clean export of `51223b4`
(`git archive`, in `session-scratch/survey/trace_fc_work/head/`), not in the working tree.
Two files the report cites no longer have its line numbers in the working tree: `engine/objects.py` after line 255
(its `:309` is now `:318`) and `storage/campaign.py`.

In every run here the model is scripted and the engine is real, as in the report. A probe shows what the engine does
WITH a given reading, ruling or verdict. It says nothing of how often the live model gives it.

## 0. Verdict in short

- 14 load-bearing claims: 10 confirmed (3, 4, 5, 6, 7, 9, 10, 11, 13, 14), 3 partly (1, 2, 12), 1 wrong (8),
  0 unverifiable.
- About 60 `file:line` citations opened for the 14 claims: all lead where the report says, at `51223b4`. Five are a
  line or two off at one end (`engine/act.py:868, :877`; `npc/life.py:689-694`; `engine/features.py:215-222` and
  `:341-351`; `engine/truth.py:572-577`).
- The driver works from a clean state and every record reproduces: 264 of 264 records identical to the reader's in
  every field; the evidence tables, the switch matrix and the seam probe identical. It writes nothing into the
  checkout it plays (section 5).
- Trust: **medium**. Trust the records and the code citations: they are exact. Do not trust the report's universals
  ("every", "exactly one", "no other", "only"): two of them are false, and both were stated without the list by
  search that doc 70 section 0.2 asks for (`docs/design/00_start_here.md:51`). The traces played only readings with
  no check, an audit that agrees, and wordings that pass two word gates the report never opened, so three ways a
  line is lost before or inside `act()` are not in it (section 3.1 to 3.3). It read no decision of the owner's
  beyond `GOALS.md` lines 1 to 145, and four rulings bear directly on its seams (sections 2 claim 4, 3.3, 3.4, 3.5).

## 1. What I ran

Everything is under `session-scratch/survey/trace_fc_work/`: `head/` (the export),
`trace_copy/` (byte-identical copies of the reader's six scripts, and `out/` from my full run), `trace_copy_live/`
(the same copies played on the live checkout), `out_reader/` (the reader's `out/` as I found it),
`scripts/probes.py` and `scripts/probe_seam2.py` (my probes, on the reader's driver), `probe_out/*.json` (every
probe's records in full), `run_*.log`. I ran copies so that the reader's kept `out/`, which the report cites, was
never overwritten; the scripts take every path from their own folder.

| Run | Result |
|---|---|
| `driver.py` self test, on the export and on the live checkout | exit 0; 5.1 s and 4.3 s; the same output both times |
| `traces.py`, all traces, on the export | exit 0; 60 s here (the report says 45); 264 rows, each equal to the reader's `summary.json` in kind, line, actor, operations, calls, page and changed paths |
| `evidence.py` | output identical to the reader's `out/evidence.txt` |
| `switches.py` | exit 0; 91 s; 19 processes; `switches.json` identical |
| `seam_probe.py` | exit 0; 15 s; `seam_probe.json` identical |
| `control.py --rerun` | exit 0; 191 s (run beside my probes); 1 of 264 records differs, `e_promise_to_smith#20`, the same one for the same cause |
| `traces.py --digest a2 c` on the live checkout | exit 0; 7 s; 33 records equal to the reader's except the stand-in narrator's "Moment N." counter |
| My own recount of evidence checks 1, 2 and 4 from the raw records | 47 lines of one `other` step: 44 with an `act_ruling` call, 3 on a kept ruling, none with neither; 9 lines end in the system note; `works` is in no narrator request (also no five-word run of it) |
| `probes.py` p1 to p12, `probe_seam2.py` (mine) | sections 2 and 3 |
| `tools/sim/claims_482_test.py`, `tools/sim/act_bounded_609_test.py`, output redirected to scratch | 14 ok, "no rule reads a claim (the fence)"; 12 ok |
| Not run | the full suite; the report's `evidence.py lines` listing; any live model |

## 2. The fourteen claims

| # | Claim, in short | Verdict | What I found |
|---|---|---|---|
| 1 | Every `other` line is handled by `act.act`; nothing general behind it | **partly** | `on_other` is as cited (`scenes/world.py:7339-7356`, dispatch `:4129`) and `act.act` is the only general ruling: true for all 47 traced lines. False as "every line". Before the dispatch, `run_checks` runs (`scenes/world.py:4110`): for an `other` step that carries one of the reader's own checks it answers the step itself and the dispatch is skipped (`scenes/check_actions.py:109`, `:146-149`); with a social check and a person present it turns the step into a talk (`:119`). Played: section 3.1. The audit can also replace the step or ask back: section 3.2. None of the 49 traced `other` steps carried a check and the audit was scripted to agree on all 48 lines. |
| 2 | A ruled yes with no listed change, need, body feat, stand-in or private-action match gets the system note | **partly** | True as far as it goes: `engine/act.py:1167-1168`, `:1240-1241`, `engine/act_outcome.py:113-117`, `data/rules/act.yaml:24`; `place_effect` stripped at `:832-833`; nine lines, recounted. Incomplete both ways. A listed change or need does not save an act: two more exits on the default path give the same note (`engine/act.py:855`, `:859`; section 3.3). A change that changes nothing does save it (section 3.6). And one more thing saves it that the claim leaves out: words addressed to a person present (`engine/act_outcome.py:79-103`, `engine/act.py:1158-1159`). `act_outcome.unsupported` has 11 call sites in `engine/act.py`, not two. |
| 3 | A change may name only an existing code; the inn ships with no parts; the first act can only ask for the fixture | **confirmed** | `engine/act.py:190`; `engine/features.py:68-73`, `:354`; `data/world/places.yaml:83-93`. Stronger than stated: of 191 places in `places.yaml` one has authored parts (`tidepool_caves`), so every building and town starts with none. |
| 4 | The narrator never gets `works`, nor the typed line when the act stands; nothing on the default path reads `works` | **confirmed** | `engine/act_outcome.py:106-110`, `scenes/world.py:4933`, `engine/act.py:1289-1296`; the only reads are `engine/act.py:883` and `engine/improv_material.py:72, 87`, under the c187 switches (the tests are at `:866` and `:876`). Recounted: 31 passages, `works` in none, the line absent in the 27 that stood. Not in the report: this is the opposite of the owner's decision f609 (`GOALS.md:186`, 2026-11-12: "the narrator is told that success and nothing beyond it"). At `7aa843b` the code did it (`comes = (r.works or "")...`, "this is what it comes to: {comes}", with the typed line). Today a test pins the absence under a c201 label (`tools/sim/act_bounded_609_test.py:66-75`, passing) while its docstring still states f609. |
| 5 | The reader's `mark` is discarded for every step that entered `act()` | **confirmed** | `engine/act.py:774`, `scenes/world.py:4138-4139`, `scenes/world_prompts.py:53`; `c1#3` against `p2#3`. Exact as worded. The report's next sentence ("which is where every unintended line goes") is claim 1's error: when a check answers the step the mark IS kept (section 3.1). |
| 6 | The ruling is not shown a part's state; only the reuse key and the last passage carry it | **confirmed** | `engine/targets.py:92`, `:55-56`, `:35`; `engine/act.py:85-86`; the last passages are kept per character (`storage/campaign.py:1171-1172`). One caution on the evidence: in `a2#8` and `a3#9` the second character's request reads "THE LAST PASSAGE: (none)" and lists no people because she was seated with no opening passage (`driver.py seat`), not because a second player can never have read of the bar. `a3#10` (a refusal from stale prose) stands. |
| 7 | `opened` removes `barred` with no condition, roll or check | **confirmed** | `data/rules/features.yaml:113`; `engine/features.py:230-231`; `engine/act.py:598-631`; `a2#8` diff. The c183 guard is as cited (`engine/features.py:215-223`), and no data file gives a part `operable` (none in `data/world` or `data/rules`), so only the contract pilot seeds one (`:341-353`). |
| 8 | A part's shutting state binds exactly one action, walking to it; no other handler reads it | **wrong** | Leaving the place is unaffected: true (`a2#6`). "Exactly one" and "no other handler" are false at `51223b4`, on the default path: the ground a fight opens on (`engine/battlefield_builder.py:125-128`, c105, called at `scenes/combat_scene.py:337`), going further in (`scenes/part_actions.py:834-839`), posting a companion at a part (`scenes/party_actions.py:1024`), closing in on quarry (`scenes/encounter_watch.py:227`), a chalk door through a wall (`engine/crossings.py:96`), a road need's fit (`engine/road_rescue.py:106-107`). Played (p10): standing at the doors, the fight's home zone is `('the street', ['open'])` before the bar and `('the double doors', ['narrow'])` after it. So a state written by an improvised act already changes a later fight. The same builder gives "cover" for a made thing lying at the part (`:129`). |
| 9 | What is wielded, in the pack or coin is no act target | **confirmed** | `engine/targets.py:93`; `engine/act.py:1092-1093`, `:77-78`, `:89`; `a2#4`, `f2#4-#5`, `b3` (coins 1000 in all nine records), `o#4`. More than stated (p3): the intended drop handler cannot set a wielded item down either. "I drop my staff." and "I set my quarterstaff down by the double doors.", read as a drop, both answer "You aren't carrying that." (`scenes/inventory_actions.py:808-837` looks in the pack and at carried things only; `data/rules/moves.yaml` has no route out of what is worn). |
| 10 | A thing hidden by an act cannot be reached again; asking makes a duplicate | **confirmed** | `engine/objects.py:22`, `:207-210`, `:309`; `engine/targets.py:93`; `engine/act.py:1090`, `:1362-1367`; `b3#6`, `#9`. Two small corrections. "The only readers of state hidden" leaves out two behind `LODGING_AGREEMENTS`: `scenes/lodging_agreement.py:333`, `engine/act.py:620`. And `b3#8`'s refusal is the coin branch ("purse" is a coin word, `scenes/inventory_actions.py:872-873`, `:894`), which fires before any thing is looked for; the code settles the claim (`take_object` reads `objects.here`, `:749`). |
| 11 | Parts made for an act come from the wilderness grower; contents are rolled; the doors paid coin | **confirmed** | `engine/ruling.py:290-291`; `data/rules/features.yaml:51`, `:73`; `engine/features.py:316`; `scenes/part_actions.py:916-925`; `a1#3`, `#7` (1000 to 1006). The kind is the place's first only when the name holds no kind word: "the common room" is a chamber by its own word. |
| 12 | Nobody present remembers an improvised act; supplying witnesses makes the `lately` facet tell those who were there | **partly** | For onlookers, confirmed: `engine/act.py:1249-1251`; `engine/domain_events.py:187`, `:591-604`, `:215-217`; `data/rules/reactions.yaml:86-88`; `engine/truth.py:572-578`; `data/rules/truth.yaml:46-52`; the seam rerun gives the same three results. Not true of a person the ruling changes: `act._person` (`engine/act.py:1377-1394`) writes a first hand memory, a mood or trust (section 3.5, played). And the seam's second step (s2) has a flaw the report does not show: section 3.5. |
| 13 | What is said to a person is a claim no rule reads; a promise makes no obligation | **confirmed** | `npc/life.py:689-695`, `:703-710`; `engine/memory.py:15`; `data/rules/memory.yaml:16`, `:23-27`; `e#3`, `#6`, `#20`, `#45`; `d3#4-#5`. The fence test passes (14 ok). Every `obligations.open_` caller is a work offer, a guild request or contract, a hire's errand, a shop quote or the lodging trial: none reads a player's promise. Two edges: the name also sets `regard.knows_as`, a field code does read; and a lie the reader marks `deception` that fails its roll does have engine consequences (trust, a `lie_caught` deed: `scenes/check_actions.py:170-178`, `data/rules/reactions.yaml:77-79`). The traces pinned that roll to success. |
| 14 | A kept ruling is reused with no call, and its key ignores the place's parts | **confirmed** | `engine/act.py:398-402`, `:405-420`, `:330-343`; `data/rules/act.yaml:4-10`; `a1#5`, `c1#5`. One limit on R8's "for 60 days" (p12): the key holds the period of the day. The same words eight hours later (evening to deep night) were ruled afresh, and the new ruling replaced the kept one, since one row is kept per words and place (`engine/act.py:441-444`). |

## 3. What the report missed or has backwards

### 3.1 A check on an `other` step takes the line away from the ruling

The reader's prompt asks for `checks` on any action (`scenes/world_prompts.py:40-52`: stealth is "sneaking, hiding",
perception "searching carefully", performance "showing off a skill"), and the contract allows them on every kind
(`llm/contracts.py:482`). Played on the warm doors, the staff line read as `other` with one check
(`probe_out/p1_other_with_*.json`):

- stealth, perception, lore, performance: four calls, no `act_ruling`; `act()` never runs; the doors are not barred.
  The narrator is given the check's own event ("The player stays unnoticed.") AND the typed line, so it may tell the
  deed with nothing behind it. The reader's mark IS saved ("Remembered here: a staff wedged through the handles of
  the double doors"). With performance the character is paid: "Tips: 13 copper", coins 1000 to 1013. With lore a
  piece of knowledge is granted.
- deception with a person present (`p2`): handled by `on_talk`; the innkeeper answers; no ruling.

How often the live reader does this is not known here. A text search of the repository's logged plans finds 133
`other` steps under `docs/` and none with such a check, so it looks uncommon. It is still the exact opposite of
H3 and of claim 5 on the same typed words, and "sneak", "hide" and "search" lines are where it would show.

### 3.2 The audit's no: a second reading that can replace the step or end in a question

The report says every `other` line pays the two audit calls. It does not say what a no does
(`engine/intent_audit.py:340-410`, `scenes/audit_actions.py:185-214`). Played with `audit_compare` answering no
(`p4a` to `p4c`): the reader is asked again with the audit's reason, then

- the second reading repeats the plan: it runs, six calls;
- the second reading is a lone look: status failed (`LONE_LOOK`), the world asks back, "I'm not sure what you
  meant. Could you say it another way?", a `clarify` question is left pending, nothing happens;
- the second reading is a talk: status changed, the talk runs and the innkeeper answers; the act is never ruled.

The driver's own comment (`driver.py:181-182`) notes that the stub's default verdict is "matches: false", which is
why it was overridden. So the path was known and left unplayed. Call counts in section 8 of the report are the
agreeing case: with a no, an `other` line is 6 to 7 calls.

### 3.3 Two word gates inside `decide`, both c201, both on the default path

The report lists `engine/act_object_scope.py` as not opened. It decides two things (`probe_out/p11*.json`):

- **A change to a thing stands only if the typed line matches a hand-written verb pattern**
  (`engine/act.py:602-603`, `engine/act_object_scope.py:25-58`, `data/rules/act.yaml:36-61`). The same valid
  ruling, `hidden_here` on a note lying in the inn: "I hide the note under the bench." hides it; "I slip the note
  under the bench.", "I carefully hide the note under the bench." and "I wedge the note behind the crate where
  nobody will look." all end "Your action could not be settled. Nothing was spent or moved." (`:857-859`). The
  report's `b3#4` ("I tuck the coin purse out of sight under ...") happens to fit the pattern, so it never met this.
- **A cost ruling whose `fail` is `object_breaks` is unsettled unless the typed line matches a load pattern**
  (`engine/act.py:852-856`). "I stand on the crate and chalk a cross on the beam above the door.": with
  `fail: object_breaks` the note, no roll, no passage; the same ruling with `fail: time_lost` stands. The model
  picks `fail` from six words.

The owner has ruled on this (doc 72 section 11.1, item 7, 2026-12-03; `docs/design/72_engine_plan.md:1637-1640`,
`:3757`): "I'd retire the verb-pattern check as the judge of what the player meant. I'd keep the requirement it was
trying to enforce". The list goes in stage 4b, "in the build that puts something in its place, and not before".
Doc 71 records that c201 runs for every player with no row of the owner's (`docs/design/71_two_trees.md:125`,
`:186-188`).

### 3.4 Stores and rulings on what an act leaves, none of them in the report

- **By the owner's decision f603** (`GOALS.md:185`, 2026-11-12) a success keeps "the effect an act's words read as
  ... (a way barred closed for a while, a snare making the wood a little safer, a signal talked of) and the place's
  mark". The stores are there and have readers: the world's timed effects and its news. An improvised `closed`
  effect was told to every speaker and to the narrator as "The player has barred the way here themselves, and can
  unbar it: ..." (`engine/pulse.py:141-143`, through the `happenings` facet, `engine/truth.py:497-502`, which every
  profile lists), and by f386 it never shut the player in (`engine/pulse.py:99-103`); `danger` moves encounter odds
  (`:96`); news reaches every speaker by group (`engine/truth.py:510-516`). So the facet S4 asks for has a line for
  the owner's own example already. At `51223b4` the writer for an act (`engine/world_improv.py:68-96`, `:170-193`)
  has one caller, the c181 answer (`:326`), behind a switch that is off, and its `block` now writes a part's state
  instead, so nothing writes an improvised closure at all. Doc 71 says so in bold: "An improvised act no longer bars
  a way, makes a place safer or spreads news by itself on a success ... takes away", "against a recorded decision"
  (`71_two_trees.md:126`, `:184`).
- **The owner has ruled on the replacement** (doc 72 section 11.1, item 5; `72_engine_plan.md:3749-3754`): the
  ruling names the change, the engine "keeps a lasting fact that records what sustains it and how it ends. No
  question is asked for an ordinary act." And on 2026-12-09 kept all 45 trial features that run for every player
  (D28, `:3896`). So the report's lesson 2 on c181 ("added a question to the player") describes a thing already
  ruled out, and "pending owner wording review" (`config.py:17`) is out of date.
- **No change lands on a road** (`data/rules/changes.yaml:42-43`: "a road is shut or opened by a situation's own
  condition, never by hand"), though the ruling's own prompt offers "a road closed (access)"
  (`engine/act.py:49`). Played (p5): such a change is outside the grammar and the engine answers with the note. So
  nothing an act can write stops anyone leaving a place; that is the other half of claim 8.
- **The town's memory** (`engine/town_memory.py`, `PlaceState.memory`, `storage/campaign.py:80`): typed rows with a
  term, a cap by kind and a lasting mark, given to every speaker of the town through the `town` facet
  (`engine/truth.py:436`). Written today only when a matter, a job or a moment ends. It is the existing "everyone
  here knows" store and the report's S4 and S5 do not name it.

### 3.5 Remembering by people: one writer the report leaves out, and two limits on its seam

- **An act already writes into a person it changes.** `outside_situation` allows seven words on a person present
  (`data/rules/act.yaml:111-113`). Played (p9, `afraid` and `doubts` on the innkeeper): a memory row of kind
  `experienced` ("{them} made me wonder", `engine/situation_parts.py:1232-1238`), a mood "uneasy and watchful" for
  about six days, and the next request shows it under YOUR MEMORIES OF THEM. Section 4's table of stores has no
  row for these writes. (The engine's line for it reads "the innkeeper is doubts now.")
- **The s2 seam keeps one row for all acts.** The memory's key is `deed:acted:` plus nothing
  (`engine/reactions.py:163`), and a row with the same key only counts up, its words unchanged
  (`storage/campaign.py:1321-1334`). Played with the report's own patch and two different acts before the same
  three people (`probe_seam2.py`): after the doors were barred and the table carved, each witness still holds one
  row, "Saw {them} at it: The double doors is barred now.", times 2. The carving is in no memory. (s1's facet does
  list both, for its ten days.)
- **The owner declined this once.** `GOALS.md:159` (2026-11-23, the improvisation review): "Not taken: witnesses
  remembering an act first hand from its applied effects, the larger change the review asks for." The `lately`
  facet also returns nothing in a dangerous place (`engine/truth.py:558`).

### 3.6 A change that changes nothing is told as a change, and counts as settled

`features.change` returns its line whenever the word is in the list (`engine/features.py:213`, `:237-241`). Played
(p8): on barred doors, a ruling with `cleared` (which does not undo `barred`, `data/rules/features.yaml:114`) puts
"The double doors is cleared now." on the page, writes a deed and keeps the ruling, and the doors' line still ends
"Closed now: The way to the double doors is barred." Barring twice tells it twice. `a1#4` is the same thing: "is
opened now" on doors that were never shut. So "did not end in the system note" is not "was honored", and any count
built on it will read these as honored.

## 4. Smaller things

- The waiting act, which the report lists as not played: played (p7). With no ruling to be had the act is kept
  (`kv/act_pending`), and the next line rules it first in an operation of its own and bars the doors. When its
  passage failed twice the page said "No trouble. It's done." of an act not yet decided: H7's fault again.
- Place marks have six more writers than the unintended path's (`engine/town_memory.py:62-63`,
  `engine/stakes.py:185`, `engine/pulse.py:885`, `engine/events.py:699, 1238`, `scenes/road_actions.py:821`), all
  into the same 12 slots.
- A reworded second line costs a sixth call that section 8 does not count: the reader is asked twice (once with the
  last three lines, once without, the c160 repeat check), as in `b3#4`, `c2#5`, `g#5`.
- Doc 72 keeps the system note on purpose for some stage 4 refusals ("Today's line, word for word",
  `72_engine_plan.md:3614`, D25 and D41), so H1 is not simply a defect in the plan in force.
- Section 3c says what was carved is "nowhere in the save except the journal's copy"; R7 rightly adds the kept
  ruling, whose `works` and key hold it too.
- Not checked: sections 3d to 3l beyond the records cited by a claim; section 7's rows for trials other than c181,
  c183 and c201; the report's budget arithmetic; anything under `C:/Users/tstil/`.

## 5. The driver

- From a clean folder (no `out`, `run` or `pycache`) each command runs as given. Timings here: self test 5 s,
  all traces 60 s (stated 45), switches 91 s (stated 100), seam probe 15 s (stated 13), `control.py --rerun` 191 s
  while other runs shared the machine.
- It leaves the checkout alone. After every run the export was byte for byte what it was (2,417 files, sizes, times
  and hashes), with no `saves`, `logs`, `run` or byte code in it. On the live checkout, the list of every file
  outside `.git` with its size and time, and `git status --porcelain --ignored`, were the same before and after the
  self test and the two traces. `git status` is not literally clean there, because of the other session's work.
- Two small departures from its header: one more folder appears beside the scripts, `__pycache__` (the scripts'
  own byte code, written before the prefix is set); and a partial run writes `summary_a2_c.json`, not
  `summary.json`.
- The two traces rerun on the live checkout, against the report's text: `a2`/`a3` (the bar written as
  `{"barred": 0}`, the deed row, the staff still in hand and "carrying ash quarterstaff" in the narrator's brief,
  "Closed now" in the next request and after the reload, the refused walk, the unhindered way out, the second
  character's plain yes, the refusal from stale prose) and `c1`/`c2` (the note, no mark kept, the kept ruling
  reused with no call, the table made and the carving dropped, `{"marked": 0}` on the reworded line, "Now marked."
  for both characters and after a reload): all as the report says.

## Changes

2026-12-22 04:05 +0000 | claude fable 5.2 | written as the fact check of the trace area's survey report, for the design session
