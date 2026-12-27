# Windows checks for Maren

I tested the handoff at d1c73f0e and the corrections in c1e81544 on Windows with Python 3.14.6. The game and its data are still those of 44eadc0e. Main was cd315f95. The owner allowed branch commits and pushes with the outstanding recording failures. There is no approval to stamp or merge.

## Two suite runs

- First run, 1,009 of 1,025 scripts passed in 702 seconds. I chose an output directory outside system temp, which failed the masked cavalier scratch guard. The normal directory works. The road trial argument test restored the entire environment, losing empty Git settings on Windows before calling Git. Restoring an empty patch reproduced exit 128 without the game. A private environment copy kept exit 0.
- The other unexpected cause was inside the list of 14. The only failing assertion in rebless_527 expected 18 sampling tasks. The live table had 17 before, one letter task was added and two old tasks were removed. The recording stamp has no bearing on that count. c1122 tests the 16 names, keeps the runtime comparison to YAML and checks that voices and letters resolve to the same settings with repetition disabled. A same-size substitution and two changes to the repetition window failed the new check. Independent review found no weakened check.
- Default output, 1,013 of 1,026 passed in 592 seconds. All four focused scripts passed. Three warnings described state present before a turn in key_identity_c267 and shared_actor_c198. Both runs left the game's logs and recordings untouched. All five fixes named in the handoff and phone_lan_c140 passed.

The remaining 13 scripts all exercise the kept recordings. These are the observed causes, pending a full run after a future stamp.

| Failure | Evidence |
|---|---|
| budget_data_459, isolation_456 | Stored data hash begins with 26ae507af2c4. The branch begins with 40d092d3c1a8. |
| datahash_split_718, golden_replay, load_and_slow_526 | Hash warnings on all three, and the two fight state mismatches below. |
| budget_cached_538, imports_514, narrow_reads_641, stand_in_518, think_ab_533 | Each expects a whole replay. The short one stops at input 11. The narrow read also stops in the fight at input 2. |
| rerun_end_731 | The first state mismatches preempt the tests of deliberately missing or trailing rows. |
| layers_517, rebless_keeps_732 | Regeneration in the tests' scratch copies changes headers, starting schema, requests, state and the timing of notes. The ordinary identity checks fail before the deliberate changes can be isolated. |

## What the recordings contain

The strict replays stopped at the first changed state in two cases. For the full comparison I used the supplied whole.py and reqs.py against the two checkouts, using the same recorded answers even when a prompt differed. These comparison runs do not constitute passing replays. Operations and outcomes were still checked. I compared the states and displayed words after every input, and the request text and hashes for every call.

| Recording | Inputs | Calls | First strict difference | Other differences |
|---|---:|---:|---|---|
| stub_party | 15 | 97 | Data warning only | No request, outcome, per-turn state or displayed word differs. |
| stub_short | 41 | 105 | Fight state at 11 | The item-use note moves from 13 to 17. Eleven CombatIntent requests and one ActionPlan change. |
| stub_fight | 20 | 62 | Fight state at 2 | The item-use note moves from 4 to 13. The hand-to-an-ally note moves from 6 to 11. Fifteen CombatIntent requests change. |

The removed fight fields are mentor_in, mentor_line and mentor_saved, respectively false, empty and zero in both games. They disappear from 11 short-game snapshots and 14 fight snapshots with the old script. The two note histories follow the new half-health threshold for the player and 70 percent threshold for an ally. Their words are unchanged. All 26 combat request changes explain who should receive a carried item. The other request changes the last speaker from nobody to bramny_merkin. No request differed by hash alone.

Each kept start.db still has schema version 22. The build uses migration 23. Comparing the fight fixtures without recording found 24, 24, 23 and 23 unchanged cases. All four headers warn of different data. Keep the originals until the owner's decision and repeat the comparison if the merge tree changes.

The local evidence folder is 2026-12-26_maren_mentor. See suite.txt, windows.txt, the script outputs in test and windows, envcheck.txt, negative.txt and temp/replay for the individual comparisons.

## Changes

2026-12-26 20:04 -0800 | codex | Account for the Windows failures and compare full replays before any stamp.
