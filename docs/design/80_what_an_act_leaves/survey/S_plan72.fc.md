# Fact-check of `plan72.md` (the engine plan in force and what is built of it)

Checked against `/home/user/dnd_ai` at HEAD `51223b4` (also `main` and `origin/main`), 2026-12-22. Read-only: nothing in the
repository was edited or committed by this check. Every code and data line cited below was opened. Switches were read in
`config.py` and the YAML files, not in documents. Where a run could settle a claim, it was run.

**Runs.** Folder `session-scratch/survey/plan72_fc_work/`.
- The report's own probes, re-run unchanged (`probe_head.py` cases a, b, c, snare, lie, carve, hide, hide2, hide3, and
  `probe_mark.py`): every case reproduced the report's `probe_output.txt` line for line
  (`rerun_report_probes.txt`; cases a and b are in the console of this check).
- My own cases, script `fc_probe.py`, output `fc_output.txt`: `carried_put`, `lying_put`, `rig`, `kit_need` (twice: the
  first run had a loose rope lying there too and proves nothing; the second removes it), `worn_need`, `coin_need`,
  `carve_kept`, `mark_other`, `mark_look`, `deeds`, `bar_readers`, `mark_checked`.
- Same stand as the report's: the test stand-in supplies each ruling and each reading and every roll is a success unless
  said. So a run shows what the engine does with that answer, never what Gemma would answer. Saves and logs went to the
  scratch folder (`MERAVIA_SAVES`, `MERAVIA_LOGS`), bytecode off.

**The working tree.** `git status --short` lists three untracked files (`data/replay/unintended.yaml`,
`tools/sim/unintended_run_1000_test.py`, `tools/unintended_run.py`), all written at 02:50 to 02:59 UTC, after the report
(02:32). Another session wrote them. The report's "status was empty" is consistent with that.

**Verdict in one line.** No load-bearing claim is wrong. Nine are confirmed as written, five are right in the main and
stated more strongly or more narrowly than the code allows (3, 4, 5, 10, 11). Two statements of the report outside the list
are wrong and a design would lean on one of them (section 3). Trust: medium.

---

## 1. The fourteen claims

| # | Claim (short) | Verdict | What I found |
|---|---|---|---|
| 1 | `holding.bind`, `holding.move`, `results.result` have no caller in play; zero of 41 handlers moved | confirmed | `results.result(` occurs only at `engine/holding.py:442, 457, 464, 512, 519`, all inside `_drop_pack`, `_move_object`, `_into_pack`, which only `move` calls. `holding.move(` and `holding.bind(` occur only under `tools/sim` (`holding_move_c269_test.py`, `reopened_item_ids_c313_test.py:286`, `by_name_c307_test.py:54`). The only uses of the module in play are `problems` (`engine/data_check.py:1267`), `missing_lot_name` (`engine/inventory.py:545`), `verify_move_row` (`scenes/world.py:1886`, reached only when `move` set the flag) and the word helpers in `scenes/inventory_actions.py:101-290`. `on_drop` at `:808-846` is the old handler. `actions.BY_KIND` holds 41 kinds |
| 2 | B1 to B4 merged without a switch; B5, B6, stage 0, c272, stage 4a not built | confirmed | `f481004` (12-08 14:00), `d81f253` (12-08 17:58), `0d45291` (12-11), `2a9b64f` (12-15) are ancestors of HEAD. No switch guards them in `config.py` or `data/rules`. `carried_named` `:778` and `drop_object` `:784` exist. No `tools/holds_report.py`, no `engine/placing.py` on HEAD or on any of the nine remote branches. `config.py:2-3, 5-26, 124` is 25 environment switches. `git log --all --grep=c272` is empty; the only files named c272 anywhere are two check outputs on `origin/codex/project-review-2026-12-18`. `features.yaml` has no `held`, `kept_by`, `keepers` |
| 3 | Stage 4b is not designed; nothing about the model's part measured; the placing is held out of live play | **partly** | The three quotes are exact (`72:3446-3448`, `:3659-3667`, `:1760-1761`, `:3768-3769`). But "not designed" is the report's shortening. Doc 72 says "Not ready to build. The interface between a ruling and the placing is designed, and the engine's half of it was played in the scratch copy" (`:3446-3447`), and its table says "The engine's checks are designed and run; the safeguard of intent is not designed" (`:1712`). What has no design: the safeguard of intent (D27), the far-side attempt (D41), the engine's difficulty table (D45) |
| 4 | An act can commit only the words of `changes.yaml` | **partly** | The list of changes is right: 10 states (`features.yaml:109-118`), `access`, six on a loose thing, seven on a person outside a situation (`act.yaml:113`, enforced at `engine/act.py:612-613`), the situation's own words; `kinds` (`changes.yaml:8`) has no item or held. "Only" is too strong. A ruling's `needs` also make real, and keep, up to two new things, people, parts or ways an act (`act.yaml:14-15`, `engine/act.py:1119-1124`, `engine/ruling.py:276-313`), which is the one open-ended making the act has. See section 2 |
| 5 | Nothing worn, packed or kept has a code; a ruling that names such a thing as a need makes a new loose thing | **partly** | First half confirmed (`engine/targets.py:66-123`). Second half is true for worn gear (run `worn_need`: "the my copper longsword" made lying in the square, the worn sword untouched) and false for the five kit goods of `act.yaml:87` (run `kit_need`: nothing made). The report's probe c does not test it: there the character has no quarterstaff at all. See section 2 |
| 6 | c201's verb grammar gates every change to a loose thing in live play; "hide" stands and "slip" is refused | confirmed | `engine/act.py:602-603` runs for any target of kind object whenever `source` is given; `decide` gives `source=text` unless a marker placement was read (`:848`), and `markers.reading` returns None while `objects.yaml:21 marker_relations: false`. No switch. `act_object_scope._clauses` (`:25-45`) admits a clause only when its first word is in `act.yaml:38`; "slip" is not. Re-ran hide and hide2: as reported |
| 7 | The owner's slide line: unsettled with the fuller ruling; with the thin ruling the doors keep `{'barred': 0}`, staff stays carried, the cellar stays walkable, all survives close and open | confirmed | Re-ran a and b: identical. `features.py:230-236` writes `{state: until}` and nothing else; `scenes/part_actions.py:765-771` asks only the part walked to. One thing the report leaves out matters here: the fuller ruling is refused twice over (section 4, first row) |
| 8 | A ruling's `place_effect` is deleted on main as shipped | confirmed | `engine/act.py:832-833`; `config.py:17` reads off. The report's snare probe supplied no `place_effect`, so it showed only that a ruling with no change is unsettled (`engine/act.py:1167-1168`). Run `rig` supplies one (`effect: rig`, the rope, unconditional): same fixed line, nothing kept. With the switch off the grammar does not offer the field at all (`engine/act.py:233-238`; run prints `the grammar offers place_effect: False`) |
| 9 | After `hidden_here` a thing has no code, is not in `reach`, cannot be picked up by its hider, and `trim` deletes it | confirmed | `engine/objects.py:22, 207-217`; `take_object` reads only `objects.here` (`scenes/inventory_actions.py:749`); `trim` `:306-318` counts hidden rows. Two notes: `trim` runs only when a thing is made or set down at that place (`objects.py:122, 271`), so the row goes at the first such moment after 30 days, or sooner under the cap of 12; and the only readers of a hidden object's row are `trim` and two switched-off modules (`engine/markers.py:169, 183`; `scenes/lodging_agreement.py:333`) |
| 10 | The reader's `mark` is stored (last 12) after a step that is not `other`, even when the handler refused; only the narrator reads marks | **partly** | The write and the cap are right (`scenes/world.py:4138-4139, 4490-4495`; re-ran `probe_mark.py`). The narrator is the only reader (`scenes/world.py:507, 537, 4814` into `world_prompts.py:224`; `objects.lying_unmarked` uses them to decide what else to tell the narrator). The test is not the step's kind. It is whether the step entered the act's ruling (`_improv_outcome_checked`, set at `engine/act.py:774` and `scenes/world.py:4119`). An `other` step that carries a check never enters it and stores its mark. See section 2 |
| 11 | No writer keeps the content of an act's change | **partly** | True of the three writers in `apply` (`engine/act.py:1345-1367`): `features.change` keeps `{state: until}`, `keep_belief` keeps a fixed sentence (`engine/situation_parts.py:1232-1238`), `label` is read by none of them. But the content is in the save: `act.keep` (`engine/act.py:434-448`) stores the whole ruling, each change's `label` and the ruling's `works` included. See section 2 |
| 12 | Trial 62's hold ships off and lives in the acting player's record; f894 to f897 are not on main and ship off on their branch | confirmed | `data/rules/road.yaml:10 condition_needs: false`; `engine/road_rescue.py:16-22` builds the condition and puts it at `road["aid"]["condition"]`. `git log main..origin/claude/elegant-dirac-342b9d` lists `337079f` f894, `c33d7f1` f897, `c96d949` f895, `53401e0` f896. On that branch `act.yaml:93, 99, 103, 112` read `held_codes`, `held_changes`, `own_claims`, `own_rows`, each false. None of the four keys is in `act.yaml` on HEAD |
| 13 | Through 4b the plan covers one shape; the general lasting fact is stage 6, one line, no design | confirmed | `72:1874-1877` (only `lit` and `barred` gain `held`), `:2944-2959`, `:1714` ("Not designed", "No"), `:1742-1744`, `:1728-1730`; `ACTS_TODAY.md:71-73` |
| 14 | Pace: four plan builds merged 12-08 to 12-15, none since; 132,551 to 135,809 lines; finder count 59 to 60 | confirmed | Merge dates as in row 2; the merges after `2a9b64f` are `01e3f26` (c312, c313), `acda437` (c306, c314 to c320), `2b8fc04` (c321 to c343), then f921. Lines of tracked Python outside `tools/`: 135,809 at HEAD, and exactly 132,551 at `ece29ea`, main's last commit of 2026-12-03 (so doc 70's figure is like for like). `finder_census_c267_test.py:9` reads 60; it read 59 at `4a69d2b` and changed in `7c50566`. 123 commits on main since 12-03 |

---

## 2. The five claims that are partly right

**Claim 3.** A design that reads "4b is not designed" may throw away what is: the ruling's change gains `held_by`, held
gear is offered a code when the line names it, `placing.check` runs before any roll, a placing needs no roll, and the two
name checks C1 and C2 (`72:3455-3587`). That half was played in a scratch copy with stand-in rulings. Nothing of it is on
any branch here.

**Claim 4: what else an act commits.**
- Up to two needs made real: a part (`features.adopt`), a person (`ruling.appear`, saved as a resident of the place), a
  thing (`objects.make`, with a place mark) (`engine/ruling.py:276-313`). Runs `worn_need` and `coin_need` each wrote a
  `made` row and told the narrator "THE WORLD NOW HOLDS".
- What a failure costs: minutes, health, heat, and the thing relied on broken (`act.yaml:76-82`, `engine/act.py:1305-1324`).
- A deed in the world's ledger (section 4, fifth row).
The report says the first of these itself, at its 3.1 step 6. Its summary line 6 and this claim do not.

**Claim 5: kit goods.** The ruling is asked to name a thing the act uses as a need, "carried or not", and is told the five
kit goods by name (`engine/act.py:41-44`). For a need whose name is one of those goods:
- held anywhere (pack, worn, in hand, lying here): the need is met and nothing is made (`engine/act.py:953-960, 1084-1095`).
  Run `kit_need`, rope in the pack and none lying: doors barred, no rope made, the pack's rope still 1, not moved, not
  spent, not linked to the doors.
- not held: the act is refused with `lacks_good` (`engine/act.py:963-972, 903-907`), the owner's Q34 (`GOALS.md:178, 270`).
So the pack is read by an act today, for five goods, by name. Also: the request already lists what the character wears
and the first 12 pack items by name, with no code (`engine/act.py:77-78, 89`).

**Claim 10: which steps store the reader's mark.**
- A step that entered `act.act`: the mark is dropped, even when the ruling's change stood. Run `mark_other`: the reader's
  mark "The initials T.S. are carved into the long table" on an `other` step, ruled `marked`; the table keeps
  `{'marked': 0}` and the place's marks are empty.
- Any step that did not: stored whatever happened. Run `mark_look`: the line "I set a snare of cord across the alley
  mouth." read as `look` with a mark; page "Remembered here: A snare of cord is set across the alley mouth"; nothing made.
- An `other` step with a check is in the second group. `scenes/world.py:4110` runs `run_checks` before the handler. Run
  `mark_checked`: "I hide the coil of rope under the loose floorboard." read as `other` with `checks: [stealth]`: page
  "Stealth: success", then "Remembered here: A coil of rope is hidden under the loose floorboard"; `ActRuling` calls 0;
  the rope still lies in plain sight (`state: here`). The reader's own instruction names "sneaking, hiding" under stealth
  and "hiding an item" as its example of a mark (`scenes/world_prompts.py:45, 53`). How often the live reader does this
  was not measured.
So the one open store records best when the engine did least. The report's 3.1 step 2 ("`on_other` calls `act.act`") also
misses this road and the three word tests at the head of `on_other` (`scenes/world.py:7342-7354`: camp words, rest words
in a line of 12 words or fewer, clue words at a readable spot).

**Claim 11: where the words of a change survive.** Run `carve_kept`: after the carve the character's `act_rulings` row
holds `works: "the initials are cut into the table"` and the change's label `"the initials T.S. cut into its top"`, keyed
by the act's words and the place, and it is there after close and open. Its cap is 64 a character and 60 days unused
(`act.yaml:8-10`). Only `act.kept` reads it, to answer the same words at the same place again with no model call. Nothing
reads it as a fact of the world. A design that changes the ruling's contract must change the key too, or old rows answer
(f894 did this, by its commit message).

---

## 3. Two statements of the report, outside the list, that are wrong

**"A part's state binds one rule" and "its one asker `scenes/part_actions.py:765-771`"** (the report's store table, R5,
and its seam table). Searching `open_now`, `obstruction` and `now_of` finds these askers that run for every player:

| Asker | What it does with a shut part |
|---|---|
| `scenes/part_actions.py:766` `walk_to_part` | refuses the walk |
| `scenes/part_actions.py:834-839` `go_deeper` | skips a shut part ahead, and goes to it (to be refused) only when nothing else is ahead |
| `scenes/party_actions.py:1024` `party_post` | refuses a post at a shut part the character is not standing at |
| `engine/battlefield_builder.py:127` | a shut part is "narrow" ground in a fight |
| `engine/crossings.py:96` (the Chalk Door) | refuses with the part's own reason |
| `scenes/encounter_watch.py:227` | sends a watch at a shut part to the refused walk |
| `engine/features.py:520-521` `lines` | tells narrator and reader "Closed now: The way to the doors is barred." (run `bar_readers`) |
| `engine/targets.py:89` | puts the state in the target's signature, so a kept ruling is asked again (run: `known` before the bar, `known` plus `barred` after) |

What no asker does is stop the way to the parts behind (D16, and doc 72's table at `:3125-3146`, which is about exactly
that). So "the first list of askers" for a general query already exists in code.

**"`held_by` exists only as a word of fight movement."** It is also a key of the situations' phrase table
(`data/rules/situations.yaml:111`; `engine/situations.py:478, 646`), where a situation's resource has a `holder`. Small,
but doc 72's 4b uses the same name for a new field.

---

## 4. Missed, or stated backwards

| # | What | Evidence |
|---|---|---|
| 1 | **A thing in the hand can never be `moved` by an act, whatever the words.** The report (item 5, H1, H2, its case a) lays the refusal of the fuller ruling on c201 alone. There is a second rule behind it. So retiring c201 does not honor the owner's own line; the owner said so in the ruling the report quotes | `engine/act.py:628-629`. Run `carried_put`: staff in hand, "I put the quarterstaff on the doors." (a line c201's grammar accepts), same fuller ruling: move dropped with "a thing lying here is moved to a part of this place", bar dropped with it, fixed line. Run `lying_put`: the same line with the staff lying: both land, and after a pick-up the doors stay barred and the staff still records the doors as its part. Owner, `72:3760-3761`: "Removing the word check alone still leaves a separate rule that only moves an object already lying on the ground." `ACTS_TODAY.md:41-44` |
| 2 | **Coin can be conjured and "spent" with the purse untouched.** The report says only that no act touches coin. On HEAD a coin need is made as a loose thing, and a change the ruling rests on coin applies unpaid. The mend, f893, is on the unmerged branch beside f894 to f897 and, unlike them, behind no key | Run `coin_need`: "I give the baker five silver to look the other way.", need "five silver coins", change `warmer` because `coin`: row `made` "the silver coins is here", purse 1000 before and after, "the baker is warmer now". Commit `b6c4bd5` (f893) describes the same from live play of 2026-12-06. `git log main..origin/claude/elegant-dirac-342b9d` also holds f884, f886, f888 to f892; none of f884 to f897 is on main |
| 3 | **A shut part already has eight askers, not one** (section 3). The gap is the way behind it, not the number of rules that read it | section 3 |
| 4 | **A road that takes an improvised line before the ruling, and a store that runs backwards** (section 2, claim 10): an `other` step with a check is rolled and never ruled; the reader's mark is kept for it and for any native step, and dropped for a ruled step even when the change stood | Runs `mark_checked`, `mark_look`, `mark_other`; `scenes/world.py:4110, 4138` |
| 5 | **Three stores an act writes that the report's table does not list.** (a) The world's deed ledger: every act that was rolled, applied a change or made something leaves an `acted` deed (what, degree, change words, place, by), 300 kept, read by situations' rulings and the events judge. (b) Acts waiting for a ruling: 3 a character, 3 tries, 12 hours, let go when the character leaves the place. (c) The kept ruling, which holds the label (claim 11) | (a) `engine/act.py:1244-1251`; `data/rules/reactions.yaml:86-88`; `engine/reactions.py:139-154`; `data/rules/events.yaml:34-35`. Run `deeds`: `{'kind': 'acted', 'what': 'The long table is marked now.', 'degree': 'success', 'changes': ['state'], 'by': 'player'}`, there after close and open. (b) `data/rules/act.yaml:105-110`; `engine/act.py:977-1081`. Both are covered by other readers of this survey; this report's table should not be taken as the full list |
| 6 | **Owner rulings on REMEMBER and HONOR in `GOALS.md` that the report does not carry.** (a) 2026-11-23: "Not taken: witnesses remembering an act first hand from its applied effects". People present keep no memory of an improvised act: the `acted` rule has a ledger and heat and no memory. (b) Review Q33: "this should be possible to create a real item for improvised acts". (c) Review Q34, built as f706 (claim 5) | (a) `GOALS.md:159`; `data/rules/reactions.yaml:86-88`. (b) `GOALS.md:269`. (c) `GOALS.md:178, 270` |

---

## 5. Line numbers that are a little off (each still leads to the right function)

- `engine/ruling.py:298-308` for the made thing: the branch is `:303-312`; `make_room` is `:276-313`.
- `data/rules/changes.yaml:8-46`: the file ends at line 45.
- `engine/road_rescue.py:14-24`: the condition is built at `:16-20` and stored at `:22`.
- `tools/sim/actor_632_test.py:213` is the clock's check; the count of `self.player` is pinned just below it.

Checked and exact: `engine/holding.py:24, 25-26, 57-68, 156-180, 199-221, 330-381, 541-577`; `engine/results.py:6-25`;
`engine/operation.py:81`; `scenes/world.py:2205`; `storage/campaign.py:211`; `core/models.py:337`; `engine/ledger.py:14`;
`scenes/inventory_actions.py:886`; `engine/events.py:577-590`; `Entity.tags` has no writer and no reader.

## 6. Not checked

- Anything with a real model.
- The report's counts taken from documents: doc 71's 45, 37 and 13; doc 70's "18 more keys"; the correct-input study; trial
  62's live and bench figures; the 2026-12-18 review's findings other than A6 (which I reproduced) and the two c272 files.
- The weekly feature counts of the report's section 13, beyond the four merge dates and the totals in claim 14.
- The amendment, the decision record and the thought log, which are outside git and not in this session.
- `go_deeper`, `party_post`, the fight's ground and the Chalk Door were read, not run.

## For the main session

- From memory (the project note on this goal, saved 2026-12-22): the owner granted, for this task, going back on any
  earlier decision when it helps the project. That bears on the report's constraint 3 and its open question 5 (D30, no
  switch for new work). CLAUDE.md still says an owner's answer stands until the owner approves the change, so name the
  change when the design asks for it.
- Worth keeping, learned here by run: a thing in the hand cannot be moved by an act even with c201 gone
  (`engine/act.py:628`); a coin need is conjured on main and f893 is unmerged; an `other` step with a check never reaches
  the ruling.

## Changes

2026-12-22 03:20 +0000 | claude fable 5.2 | first writing: fact-check of the plan72 survey at HEAD 51223b4, fourteen claims and six misses, with runs
