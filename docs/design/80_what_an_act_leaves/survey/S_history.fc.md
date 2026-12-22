# history.fc: fact check of the history survey report

Checked `docs/design/80_what_an_act_leaves/survey/S_history.md` against `/home/user/dnd_ai` at `51223b4`
(the tip of `origin/main`), 2026-12-22 UTC. Read-only: I edited, created and committed nothing in the repository, ran
no suite and started no model. Every run used the stand-in model with the reading and the ruling supplied, one file
at a time, each named `_test.py` so `simlib` kept its saves and logs in a temp folder. A run here shows what the
engine does with a given reading and ruling. It never shows what the real model would read or rule.

Marks: RUN (I ran it here), READ (I read the lines), COUNTED (a search or a snippet).

## 0. Verdict in short

- 14 load-bearing claims: 10 confirmed, 4 partly (claims 2, 7, 10, 12), 0 wrong, 0 unverifiable.
- The report's citations are exact. Of the lines I opened, two were off: "doc 64:53" is line 52, and `config.py:2-3`
  is the action contract's switch only (the action graph's is `config.py:6`).
- What the report takes from the 2026-12-03 rehearsals as HEAD's behaviour is HEAD's behaviour: I replayed the three
  recorded scripts at HEAD and the output is the same as the record.
- **Trust: medium.** Trust its citations, its numbers and its timeline. Do not trust its account of the tail of the
  improvised path. It says the reader's mark is added after an improvised act (2b step 9, seam 6); the opposite is
  true. It misses two places where an unintended line is taken before any ruling judges it or after a correct ruling
  judged it (section 3.2 and 3.3), and it misses that what an act changes keeps none of the act's content (3.4).

## 1. What I ran

Scripts and outputs: `session-scratch/fc/`.

| Run | Result |
|---|---|
| `tools/sim/improv_outcome_c201_test.py` | 42 of 42 pass. Every case asserts the reader's mark is not on the place |
| `tools/sim/act_bounded_609_test.py` | 12 of 12 pass. Lines 64 to 70 assert the ruling's `works` text is absent from what the narrator is told |
| `r15_owner_case_today_test.py` a, b, c, d (the script recorded in ACTS_TODAY.md:398-554, unchanged) | Same output as the record (ACTS_TODAY.md:559-608) |
| `r14_acts_today_test.py` (ACTS_TODAY.md:78-281) | Diffed against the recorded output (287-351): no difference |
| `r16_facts_today_test.py` (ACTS_TODAY.md:614-685) | Same as the record (690-707) |
| `mark_probe_test.py` (mine) | A refused `drop` and a plain `look` each write the reader's mark, and it survives a reload. An act that succeeds through the ruling writes none |
| `nochange_probe_test.py` (mine) | A correct yes or cost that names no change: juggle, handstand, sharpen a sword, taste the stew, scratch a tally mark are refused; whistle a tune and climb the wall are told as done |
| `checks_probe_test.py` (mine) | An `other` step on which the reader also names a check never reaches `on_other` or the ruling; its mark is written |
| Snippets | changes.yaml: 30 words, 8 kinds declared, 0 land on `road`. `engine/actions.py`: 41 kinds. Nine remote branches: none holds `engine/placing.py`, none calls `holding.move(` or `holding.bind(` from play, none holds a result for the list-length bench |

## 2. The fourteen claims

| # | Claim | Verdict | Evidence | What is off |
|---|---|---|---|---|
| 1 | Doc 39 unbuilt; free-string slots; no typed slots in the catalog | confirmed | READ `llm/contracts.py:470-481` (destination, target, speech, seek, ware, ability, item, mark are `str`); `engine/actions.py:38-51` (`fills` holds field names only); 00_start_here.md:66; doc 42:100; GOALS.md:162; doc 39's header | A few scenes have closed choices of their own (the encounter plan, `llm/contracts.py:736-780`; the road, investigation and lodging contracts joined in `scenes/world.py:5193-5220`). They are Codex additions for one scene each, not doc 39's slots |
| 2 | 30 change words on 8 kinds; targets hold people, companions, parts, loose things, roads, situation parts; no pack item, coin, creature, mount | partly | COUNTED 30 and 8. READ `engine/targets.py:66-123`; `objects.carried` is "things ... that are no item of the pack" (`engine/objects.py:220-222`); people are `ws.present` (`engine/presence.py:135-145`). RUN r16: with a sword worn and an empty pack an act can name only `part` and `road` | No change lands on a road (`data/rules/changes.yaml:42-43` give `state` and `access` to `part` only), so a ruling can change 7 kinds, though its prompt still offers "a road closed (access)" (`engine/act.py:49`). Outside a live situation the reach is 15 words on 3 kinds: a person here 7 (`act.yaml:113`), a part 2, a loose thing 6. The other 15 words and 4 kinds exist only as parts of a situation near |
| 3 | c201's word check always on; the owner ruled 2026-12-03 to retire it; it stands | confirmed | READ `engine/act.py:602-603`; `source` is the typed line whenever `markers.reading` is None (`act.py:831, 848`), and that is always, since `objects.yaml:21 marker_relations: false`. RUN r15 case a and the c201 test. READ doc 72:3757-3763 | It is stricter than one regex: `act_object_scope._clauses` (25-45) gives nothing for a line that is not wholly letters, spaces, commas, apostrophes, stops and hyphens, that does not open on "i" or "we", or that is conditional. Its standing is by the plan: doc 72:1637-1640 takes the list out in stage 4b "and not before", and D28 (doc 72:3896, 2026-12-09) strikes none of the 45 active Codex features. The ruling keeps three requirements a replacement owes |
| 4 | c181 discards `place_effect`; old world effects never land without the switch; GOALS says kept | confirmed | READ `act.py:832-833` and `233-238` (with the switch off the grammar has no such field); `world_improv.py:264-274`; `config.py:17`; doc 71:126; GOALS.md:185. COUNTED: `world_improv.land` is reached only from `answer_effect` (`world_improv.py:326`, called at `scenes/world.py:3626`), which needs the question `offer_effect` asks | Nothing off. D29 (doc 72:3897) holds the GOALS wording until 4b |
| 5 | The staff case failed both ways on 2026-12-03; stage 4a not built | confirmed, reproduced | RUN at HEAD: case a refused ("Your action could not be settled"), case b doors barred with the staff carried, case d barred through a close and an open, a second character takes the staff and the doors stay barred. No `engine/placing.py` on any branch. Doc 72:83-84 | The 2026-12-03 run was on a clone at `8e2d441`, an ancestor of HEAD; my replay is on HEAD. The rehearsal's staff is a loose thing made for the test. A quarterstaff that is worn gear has no code (r16), so the owner's own line cannot be ruled on even as the rehearsal rules it |
| 6 | B1 to B4 on main; `reach`, `resolve`, `bind`, `move`, `results.result` have no caller in play | confirmed | git: merges `f481004`, `d81f253`, `0d45291`, `2a9b64f`. COUNTED: the four calls appear only in six files of `tools/sim` and inside `engine/holding.py`; `results.result(` only at `holding.py:442, 457, 464, 512, 519` | Pieces of B3 and B4 do run in play: `holding.Said`, `split_verb_object`, `deed_verb`, `words`, `shared_words` (`scenes/inventory_actions.py:101-290`), `missing_lot_name` (`engine/inventory.py:544`), `verify_move_row` (`scenes/world.py:1885`). Doc 72's own table is stale (78-79 still call B3 a candidate) |
| 7 | The only free-form lasting store is a place's last 12 marks; the reader's mark is written with no test of refusal | partly | RUN: a `drop` with nothing to drop is refused and its mark is written and survives a reload. READ `scenes/world.py:4138-4139, 4490-4495`; `llm/contracts.py:480`; `scenes/world_prompts.py:224` | (a) For a step that reaches the act ruling the mark is never written: section 3.1. (b) "The only" is too strong, by the report's own section 4: free text also lasts in a person's memory rows (`npc/life.py:703-710`), the deeds ledger, kept rulings, the name and description of anything a ruling's `needs` made, and the companions' canon: section 3.5. (c) The 12 slots are shared with six other writers that add to a place's marks (pulse effects, town memory, stakes, events twice, road events), each cut to the newest 12, so the world's own marks push a player's out |
| 8 | 135 of 648 with correct readings; the game's reader 168; better readers 178 to 205 | confirmed as recorded | READ `docs/design/engine_faults_c248.md:16-23`; CORRECT_INPUT_TEST.md:13-16. The four place counts add to 135 and to 168 | Not checkable at the source: the results are untracked in another worktree (engine_faults_c248.md:25) and are not in this repository. A stub replay, AI judges, AI-written lines, no live narration (:22). "Owner-checked" is the source's phrase; the owner ruled the disputed items (a 62-item sheet, 49 key-check items), not each of 216 labels (CORRECT_INPUT_TEST.md:4, 57, 152) |
| 9 | Trial 62 missed its gate, 8 wrong of 12; ships off; the hold is in the acting player's road data | confirmed | READ doc 64:43, 536; `docs/measure/62_trial/relief-l0-score.txt` ("8 wrong of 12 (bar: at most 1)", 7 false refusals, 1 false relief); relief-l0.md:22 (L1, L2, L4, L3 not made); `road.yaml:10`; `engine/road_rescue.py:8-22, 125-127, 138, 170`, caller `scenes/road_actions.py:657` | Nothing off. The holder gets only a derived `activity` line (`road_rescue.py:49-52`) |
| 10 | 67 valid of 179 before a grammar, 198 of 198 after; the judgment errors were the same cases in every pass | partly | READ pod:30-31, 171, 195, 245, 254-256 | The counts are attempts on the 99-case corpus (198 is the corpus twice), not play. Play was measured only before the grammar (30 valid of 75, 30 of 41 turns ruled, pod:38) and not again in this record. "The same case in both passes" is the record's sentence about the last session's two passes. Across the four passes after f609 a core recurs (the guild hall jump, the granary's stallholder, the dragon's hoard 4 of 4; the king and the dark tunnel 3 of 4) and four other cases come and go. The record's own figure for the noise: "one to three cases a file either way" (pod:200) |
| 11 | Feats of the body missed all three gate conditions; built, read by nothing | confirmed | READ doc 19:583-590, 665-671; `engine/body.py:49-52`; GOALS.md:183 | `body.judge` is called in play (`act.py:484`, `ruling.py:215`) but always with no feat, so the table decides nothing |
| 12 | Graph 0 of 24, contract 0 of 109; both wired behind switches that ship off | partly | READ doc 64:332, 414, 481. Wired: `scenes/world.py:2920-2928` (contract), `3750-3752` (graph) | The graph's switch is `DND_DECLARATION_READING` at `config.py:6`, not 2-3. `config.py:3` (`DND_ACTION_CONTRACT_DISCOVERY`) ships on; it is read only when the pilot at line 2 opened a fresh campaign (`storage/campaign.py:402-407`). Doc 64:362 and 844 narrow the 109: it counts inputs sent to that pilot's reader, includes attempts to find the controls, and sits beside 204 inputs that worked by other routes |
| 13 | Decide then speak closed at 6 of 18 against 60%; path still in code behind a false switch | confirmed | READ `docs/measure/2026-11-18_blind_reading_owner.md:6-8`; GOALS.md:164; `reply.yaml:8`; `engine/reply.py:19-21`; still consulted at `scenes/world.py:6248` and `scenes/party_actions.py:694` | Nothing off |
| 14 | Doc 65's recommendation; the list-length bench has no result; stages 6 to 8 not designed | confirmed | READ doc 65:397, 583-598; `docs/measure/65_reader_bench/plan.md:9` ("Nothing is built and nothing has been run"); the folder holds two files on every branch; doc 72:1714-1716 | The graded judge was recommended subject to a measure between yes or no and a few named answers (doc 65:594) |

## 3. Missed or backwards (six)

### 3.1 Backwards: the reader's mark is thrown away for every ruled act, and kept where no ruling judged the line

- `engine/act.py:773-774` sets `_improv_outcome_checked` on the step as soon as `act()` is entered. `scenes/world.py:4138`
  skips the mark on that flag. No switch. RUN: "I carve my initials into the oak table", ruled yes with the table
  `marked`: the place's marks stay empty. The c201 test asserts the same in all 42 cases.
- The mark is written when the step never reached the ruling: a native kind even when refused (RUN, the drop), a
  plain look (RUN), an `other` step taken by a check (3.2), the camp, rest and clue exits of `on_other`
  (`scenes/world.py:7342-7354`).
- The reader's prompt still asks for a mark for "marking trees, carving something, hiding an item, building a fire,
  setting a snare" (`scenes/world_prompts.py:53-55`): the acts whose mark is dropped.
- So the report's 2b step 9 is wrong, its seam 6 is not a sink an improvised act reaches today, and R1 and R2 describe
  native steps only. Since c181 and this flag, an improvised act leaves a mark in one case: a thing its ruling's
  `needs` made (`engine/ruling.py:303-308`), and that mark is taken off when the thing leaves
  (`engine/objects.py:141-154`).

### 3.2 Missed path: a check named by the reader takes the whole step, and the act is never ruled

- `scenes/check_actions.py:109`: for `look`, `other` and `search`, `handled` starts true; `:149` returns true when any
  check produced an event (stealth, perception, lore, performance, insight). `scenes/world.py:4110` then skips the
  handler. Whether the check succeeded does not matter.
- RUN: "I sneak into the alley and tie a rope across it" read as `other` with `checks: [stealth]`: `on_other` 0 calls,
  `act.act` 0 calls, the narrator told only "The player is noticed", and the mark "A rope is tied across the alley
  mouth, ankle high." written and kept through a reload. The same line with no check goes to the ruling. A carved
  rune with `checks: [lore]` and juggling with `checks: [performance]` went the same way.
- The reader's prompt invites these checks (`world_prompts.py:44-52`). How often the real reader names one on an
  `other` step is not measured here. `docs/design/70_engine_map/S01_turn.md:318` describes this branch as "a check
  refused it", which is not what the code does.

### 3.3 Missed: a correct ruling that changes nothing is refused unless the typed words fit a second word list, and `works` is never told

- `engine/act.py:1157-1168`: with no change, nothing made and no `moment`, the act ends "Your action could not be
  settled." `moment` comes from `act_outcome.private_action` (`engine/act_outcome.py:7-76`) over the lists of
  `data/rules/act.yaml:27-34` (sound, gesture, speech, senses, motion, manner, quality). This is c201's other half and
  it is always on. The report has the symptom (H4) and names neither the list nor its reach.
- RUN: juggling, a handstand, sharpening a sword, tasting the stew, scratching a tally mark: each refused with a
  correct yes or cost supplied, no time spent. "I whistle a tune" and "I climb the old wall" are told as done.
- The ruling's `works` is required by the grammar (`act.py:229-230`) and never reaches the narrator
  (`act.py:1289-1296`; `tools/sim/act_bounded_609_test.py:64-70` asserts its absence). GOALS.md:186 (the owner,
  2026-11-12) says the narrator "is told that success and nothing beyond it" and counts a bounded cost that "changes
  and makes nothing" as a right ruling. That is a third place where code and GOALS.md disagree; the report's section
  12 lists two.

### 3.4 Missed: what an act changes keeps none of the act's content

- `believes` and `doubts` write one of four fixed lines ("I believe {name} now"), by design "nothing of what they now
  believe" (`engine/situation_parts.py:1232-1238`; `data/rules/situations.yaml:366-367`). On the act path "I tell the
  innkeeper I am a tax collector" leaves no tax collector anywhere.
- A change's `label`, the one free text the model writes for a change, is read by nothing (`act.py:1127-1130,
  1331-1374`; `llm/contracts.py:1967, 1977`).
- A part's state is a bare word. RUN: after the carving the table's data is `now: {'marked': 0}`.
- The lie also has a native route the report does not give: a `talk` step with a deception check
  (`scenes/check_actions.py:111-122, 153-166`), where the person keeps the reply's own `remember` line as a told
  claim (`npc/life.py:707-710`). `engine/memory.py:15` fences claims from every rule ("no rule reads these"), which
  answers the report's open question on that row.

### 3.5 Missed stores

- **The deeds ledger.** A rolled or state-changing act is an `acted` deed with free text (the engine's told lines; on
  a failure the player's own words cut to 80 characters, `act.py:1246-1248`), kept among the newest 300 deeds of the
  whole world, every kind and every character together (`data/rules/events.yaml:35`; `engine/deeds.py:25-32`). Its
  reaction rule is the ledger and heat, no memory (`data/rules/reactions.yaml:86-88`). It is the one route by which an
  act outside a situation can later move one (`engine/reactions.py:152-154`, `engine/events.py:464-472`), and never
  for a situation the act's own ruling listed (`considered`).
- **The companions' canon** (`engine/canon.py:1-10, 22-23, 168-177`): what a hire says of themselves is pulled
  out by a small call, checked once for contradiction and kept as free text in typed buckets with a lifetime and a
  cap each (past 60, traits 20, possessions 8 for 10 days, intentions 6 for 30 days, commitments 6 until ended,
  beliefs about the world 30), the same thing said again matched by meaning. It is this engine's own precedent for
  keeping an invented fact, and it is in neither the store table nor the timeline.
- **The obligations registry** (`engine/obligations.py:1-9`; `data/rules/obligations.yaml`): typed offers and
  obligations as entities with a lifecycle, ended only for a reason. Ten families, none for a promise the player
  makes in free words; that promise is only a `promise_heard` memory row (`npc/life.py:703-706`). The report's 7.3 item 1 proposes a
  typed commitment as if no such store existed.

### 3.6 Missed attempt and switches: the physical placement pilot

- Codex built a placement rule with positions (floor, pinched in a gap, fixed, moving, in the hand), a support and a
  relation: `engine/physical_placement.py` (402 lines), `scenes/placement_play.py`,
  `data/rules/physical_placement.yaml`, behind `DND_PHYSICAL_PLACEMENT` (`config.py:5`, off). Live: a thimble wedged
  in a door gap bound 0 of 4, and "the placement rule existed and worked when the reading was supplied" (doc 64:331;
  appendix A:353-355). It is the nearest precedent for stage 4a and 4b and the report's T9 does not name it.
- Three more switched-off pilots sit inside the act path itself and are in neither the timeline nor the switch table:
  `DND_OWNED_ACT_AUTHORITY` and `DND_OWNED_ACT_SEMANTIC` (c187, `config.py:19-20`, used at `act.py:862-885`),
  `DND_REGISTERED_OPENING` (c183, `config.py:18`, `act.py:862, 929`), `DND_SHARED_CONSEQUENCES` (c198, `config.py:7`).

## 4. Smaller corrections

- "Doc 64:53 says about 38 change names": the phrase is on line 52.
- 7.3 item 7 calls c201 and c181 "the two places where HEAD is knowingly against a recorded ruling". For c201 the
  plan keeps the list until 4b and D28 keeps the feature (claim 3 above).
- Section 3, the stray dog row says "No path". Outside a fight that holds. In a fight a native taming rule exists for
  a companion class and a beaten creature (`data/rules/taming.yaml:1-12`, `engine/taming.py`).
- A c201 refusal of a thing's change does two more things the report does not say: if other changes survive, the
  ruling's `needs` are emptied (`act.py:860`); if none do, the step is marked unsettled and spends no time
  (`act.py:857-859`, `scenes/world.py:4130-4131`).

## 5. Not checked

- The report's quotations from documents outside the fourteen claims, beyond the lines cited above. Opened and found
  as quoted: GOALS.md:159, 162, 164, 183, 185, 186; doc 72:11-12, 78-88, 1637-1640, 1707-1716, 3741-3769, 3896-3903;
  doc 71:125-126, 184-188, 268-269; doc 64:36-56, 322-366, 393-420, 520-550, 838-850; doc 19:560-600, 655-681.
- Everything marked `[branch]` in the report. I listed the branches' files and did not read the review.
- Anything a live model would read or rule, and how often the real reader names a check on an `other` step.
- The raw results behind claim 8, which are not in this repository.

## Changes

2026-12-21 19:30 -0800 | claude fable 5.2 | written as the fact check of the history area's survey report, for the design session
