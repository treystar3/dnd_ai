# Meravia build roadmap, steps 2 to 5

The owner selected 1, 13, 14, 15 and 18 on December 13. This is the handoff for the four authorized jobs. The [history of this file](https://github.com/treystar3/dnd_ai/commits/codex/roadmap-steps-2-to-5-notes/docs/measure/2026-12-13_roadmap_steps_2_to_5_handoff.md) identifies each notes commit, including the one carrying the latest section. Keep `codex/roadmap-steps-2-to-5-notes` separate from main. It began at `0d452914` and contains only this added file.

## Job 1 · December 14 · Three local branches published

**The c272 repair remains on the PC.** All three branch names now resolve on GitHub to the exact local tips verified below. No branch received a new commit, update from main or rebase. The comparison is against local and GitHub main at `0d45291455696314589a3482738ec030062289a5`.

| Branch published | Verified tip | Ahead | Behind | Feature commits absent from main |
| --- | --- | ---: | ---: | --- |
| [claude/elegant-dirac-342b9d](https://github.com/treystar3/dnd_ai/tree/claude/elegant-dirac-342b9d) | `53401e0680b815c144b5692189413cd947f99d48` | 16 | 14 | f884, f886, f888 through f897 |
| [codex/doc72-b2-receipts](https://github.com/treystar3/dnd_ai/tree/codex/doc72-b2-receipts) | `e2a4c38782a914d3eb679c7b9aa8060bc245f142` | 0 | 14 | None. This commit is already on main. |
| [claude/suite-speed](https://github.com/treystar3/dnd_ai/tree/claude/suite-speed) | `f47c57fc78c00ce7784fd6fce51d4257400b9489` | 3 | 6 | f908 |

### Commit inventory checked before publication

The fault branch includes the entire earlier `claude/engine-faults` line through `ca5fb31e`. That older name lacks the later ten features and was left local. The following commits make up the 16 ahead, in history order.

| Commit | Work |
| --- | --- |
| `a4dce4de` | f884, exit reading |
| `73eea683` | f886, forage target |
| `ca5fb31e` | Doc 77 planning for f888 |
| `87c1e241` | f888, putting gear away |
| `7f03b088` | f889, measured restoration |
| `76936f08` | f890, no spend on ineffective use or healing |
| `041b79d4` | f891, account of completed actions |
| `096df6da` | f892, fallback text for past actions |
| `b6c4bd56` | f893, payment for acts |
| `607ca146` | Earlier merge from main at `fd9f6cc` |
| `288fa154` | Earlier merge from main at `f481004` |
| `337079fb` | f894, identifying held items |
| `c33d7f17` | f897, handling changes to held items |
| `93bd9681` | Earlier merge from main at `e2a4c38` |
| `c96d949a` | f895, claims about missing items |
| `53401e06` | f896, identifying the character's own animals and places |

The suite branch adds `5446a274` (runner guidance), `b598a25c` (f908, schedule the longest tests first) and `f47c57fc` (earlier merge from main with f907).

The receipt branch has no ahead commits. Its local worktree had 12 modified tracked files and the untracked `tools/sim/receipt_facts_c272_test.py` before and after the push. The no-commit instruction leaves all 13 local. Publishing c272 itself would require a separate decision. Both other worktrees were clean.

### Checks and handoff

- Compared the refs, worktrees and commit history. Checked all 19 new commit objects and 287 new file versions, including intermediate versions and 55 compressed JSON fixtures. No credentials, private saves or logs, model files or large binaries were found. The three stub starting databases already match public main. The largest compressed fixture was 32,138 bytes.
- No new suite was run for these unchanged branch pushes. Verified the existing full `python tools/run_suite.py` results by file fingerprint or archived commit. The fault branch passed 983/983, the committed receipt base 971/971 and the suite branch 975/975. The uncommitted receipt candidate separately passed 972/972. The notes branch matches the archived 988/988 pass on main in 546 seconds.
- Used explicit refspecs and read back each GitHub tip with `git ls-remote --heads origin`. The first notes commit is titled `docs: record the three roadmap branch pushes`. Local evidence is in `2026-12-14_roadmap_steps_2_to_5/checks`.
- **No decision is needed to start Job 2.** Main is unchanged. No new game code or player text was written.

## Job 2 · December 14 · B4 (c307) merge check

**Stopped. The proposed B4 tree passed 988 of 989 scripts in 546 seconds.** One Git subprocess failed. The full traceback and a separate issue with the test output paths are below.

The Job 1 notes reached `codex/roadmap-steps-2-to-5-notes` at [68a37f32](https://github.com/treystar3/dnd_ai/commit/68a37f324334523fa7ad549d35f58a9eaecdb61f). This section is the next notes commit on that same branch. No game branch was pushed during this check.

### What would reach main

Local and GitHub main both resolve to `0d45291455696314589a3482738ec030062289a5`. [codex/doc72-b4-binding](https://github.com/treystar3/dnd_ai/tree/codex/doc72-b4-binding) is two commits ahead and zero behind. Both were already on GitHub.

| Commit | Change |
| --- | --- |
| [8b62ae98](https://github.com/treystar3/dnd_ai/commit/8b62ae985a484468d1a04f59de7d864f49e0a60f) | Binds reachable items by name and the words of the relevant action. |
| [6918a3aa](https://github.com/treystar3/dnd_ai/commit/6918a3aa48744aad86717c9727651d712956daa9) | Rejects negated actions and conflicting item names in the binder. |

Main is a direct ancestor. No update of B4 was needed. `git merge-tree --write-tree main HEAD` and `git rev-parse HEAD^{tree}` both returned `3fa714d5d65a7e423a72e77f4861b54d4d5ddff2`. This computed the proposed content without merging.

The three ordinary handlers have the same bodies as on main. They get their words from a changed helper. [lot_clause](https://github.com/treystar3/dnd_ai/blob/6918a3aa48744aad86717c9727651d712956daa9/scenes/inventory_actions.py#L98-L102) returns the text from `step_words`. [Drop](https://github.com/treystar3/dnd_ai/blob/6918a3aa48744aad86717c9727651d712956daa9/scenes/inventory_actions.py#L808-L819) and [sell](https://github.com/treystar3/dnd_ai/blob/6918a3aa48744aad86717c9727651d712956daa9/scenes/inventory_actions.py#L1913-L1917) call it directly. [Give](https://github.com/treystar3/dnd_ai/blob/6918a3aa48744aad86717c9727651d712956daa9/scenes/inventory_actions.py#L1302-L1349) also goes through [lot_for_action](https://github.com/treystar3/dnd_ai/blob/6918a3aa48744aad86717c9727651d712956daa9/scenes/inventory_actions.py#L337-L343).

The [c307 test](https://github.com/treystar3/dnd_ai/blob/6918a3aa48744aad86717c9727651d712956daa9/tools/sim/by_name_c307_test.py#L31-L50) observes `holding.bind` before ordinary dispatch. That is its only Python call site. A passing binder test does not establish that ordinary play prevents an incorrect transfer. The separate live fault check waits for Job 3.

### Full suite

The run used `python -B -u -` to call `tools.run_suite.main(["--outdir", <temporary output directory>])` with the normal 16 workers, all serial scripts and no filters. The wrapper held the worktree's operating system lock while directing the PID write to a temporary file. The runner supplied temporary campaign and log paths to each test. Some tests also wrote to relative paths, as detailed below. The exact command is in the local `SUITE-COMMAND.md`. The model was the stub.

I matched all 989 reported scripts to 989 individual output files. The 14 protected scripts and the 26 c307 tests passed. The runner recorded 74 scripts reaching both clause helpers. Excluding the c307 test, 8 of those scripts also ran drop, 23 ran give and 15 ran sell. These counts overlap. All 41 short, 15 party and 20 fight inputs replayed with the same state, outcomes and displayed text. Data, recordings and fight fixtures match main.

### Failure and evidence

The failure was in [road_rescue_live_inputs_c210_test.py, lines 246 to 260](https://github.com/treystar3/dnd_ai/blob/6918a3aa48744aad86717c9727651d712956daa9/tools/sim/road_rescue_live_inputs_c210_test.py#L246-L260). The test temporarily patches `os.environ`, restores it and then prepares a manifest. [The manifest builder](https://github.com/treystar3/dnd_ai/blob/6918a3aa48744aad86717c9727651d712956daa9/tools/road_rescue_live.py#L48-L54) calls `git ls-files`. Git could no longer parse the inherited configuration and exited with status 128. Both files are byte-identical on main and B4.

I reproduced the same error in a separate Windows Python 3.14.6 process with no game imports. Before an empty `with patch.dict(os.environ): pass`, Git returned 0. Afterward, the child process still expected ten settings but lacked the previously empty `GIT_CONFIG_VALUE_0` and `GIT_CONFIG_VALUE_5`. The same Git read returned 128. This isolates the observed failure to environment restoration. No B4 inventory code is needed to produce it.

The prior December 11 B4 console began with a check for equivalent child Git configuration and recorded a pass for this script. I ran with the inherited configuration this time. The earlier full-pass stamp remains dated December 11. It cannot certify this run.

### Complete failure output

The public copy uses `<B4>` for the worktree and `<Python>` for the interpreter directory. The original output is in the local archive.

`road_rescue_live_inputs_c210_test.py`

```text
error: missing config value GIT_CONFIG_VALUE_0
fatal: unable to parse command-line config
Traceback (most recent call last):
  File "<B4>\tools\sim\road_rescue_live_inputs_c210_test.py", line 310, in <module>
    main()
    ~~~~^^
  File "<B4>\tools\sim\road_rescue_live_inputs_c210_test.py", line 164, in main
    default_check_switch(where)
    ~~~~~~~~~~~~~~~~~~~~^^^^^^^
  File "<B4>\tools\sim\road_rescue_live_inputs_c210_test.py", line 260, in default_check_switch
    live.prepare(out, default_check=value)
    ~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "<B4>\tools\road_rescue_live.py", line 177, in prepare
    prepare_folder(out, inputs, default_check)
    ~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "<B4>\tools\road_rescue_live.py", line 237, in prepare_folder
    manifest = dict(version=1, setup="controlled", pin=pin(inputs), pre_event_sha256=source,
                                                       ~~~^^^^^^^^
  File "<B4>\tools\road_rescue_live.py", line 51, in pin
    paths = subprocess.check_output(git + ["ls-files", "-z", "--cached", "--others", "--exclude-standard",
                                    "*.py", "data/runtime/*.yaml", "data/tools/cards.yaml", "data/measured/card_profile.yaml",
                                    relative(inputs)])
  File "<Python>\Lib\subprocess.py", line 473, in check_output
    return run(*popenargs, stdout=PIPE, timeout=timeout, check=True,
           ~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
               **kwargs).stdout
               ^^^^^^^^^
  File "<Python>\Lib\subprocess.py", line 578, in run
    raise CalledProcessError(retcode, process.args,
                             output=stdout, stderr=stderr)
subprocess.CalledProcessError: Command '['git', '-C', '<B4>', 'ls-files', '-z', '--cached', '--others', '--exclude-standard', '*.py', 'data/runtime/*.yaml', 'data/tools/cards.yaml', 'data/measured/card_profile.yaml', 'docs/measure/62_trial/r1-live-inputs.json']' returned non-zero exit status 128.
```

### Deviation from the folder rule

I set `MERAVIA_SAVES` and `MERAVIA_LOGS` to temporary locations, but I missed tests that use literal paths relative to the worktree. The run wrote under the B4 worktree's `saves/` directory. The two tests below left ten files there after the run.

| Test source | Files still present |
| --- | --- |
| [card_profile_443_test.py, line 44](https://github.com/treystar3/dnd_ai/blob/6918a3aa48744aad86717c9727651d712956daa9/tools/sim/card_profile_443_test.py#L44-L62) | `saves/card_profile_443_stub/timed.jsonl`, 4,115 bytes |
| [layers_517_test.py, line 56](https://github.com/treystar3/dnd_ai/blob/6918a3aa48744aad86717c9727651d712956daa9/tools/sim/layers_517_test.py#L56-L83) | `errors.log`, `transcript.md` and `turns.jsonl` in each of `saves/layers_517/night`, `night2` and `night3`, all empty |

These are test outputs in the separate B4 worktree. The owner's main checkout was never used for the suite. The runner reported its own logs and recordings unchanged. The separate folder comparison also checked saves and caught the writes. Other scripts use relative paths too, so the final inventory cannot count every temporary write. I left the files in place and published no file contents from those folders.

### What waits on the owner

**Stopped after the failed full suite.** Main remains at `0d452914`. B4 remains at `6918a3aa`. No merge, main push, cleanup, test edit, retry or recording change was made. No new player text was added. Jobs 3 and 4 have not started. The owner’s direction on another full run is pending. There is no merge request.

Local evidence is in `2026-12-14_roadmap_steps_2_to_5`. It includes the runner invocation, console, original output for every script, merge-tree check, environment diagnostic and verified branch tips.

## Job 2 · December 15 · B4 merged and pushed

The owner approved the merge and main push. GitHub showed main at `0d45291455696314589a3482738ec030062289a5` and `codex/doc72-b4-binding` at `cbf4b1b23257a28556a270cd9f4b94b3c5269f09` before the push. Main was the branch's ancestor. B4 now includes the object-word repair in addition to the earlier binder and owner-rulings commits.

| Ref or object | Verified Git identity |
| --- | --- |
| Pushed `main` merge | [2a9b64f728cfea4ea3ed3c8870b0afe07fd0bd1a](https://github.com/treystar3/dnd_ai/commit/2a9b64f728cfea4ea3ed3c8870b0afe07fd0bd1a) |
| First parent | `0d45291455696314589a3482738ec030062289a5` |
| Second parent and published B4 tip | `cbf4b1b23257a28556a270cd9f4b94b3c5269f09` |
| Tested and merged tree | `7f817198bdbb1de2114993497bb34e0e5fe7fe70` |

The local merge was already in place with these two parents. The merge brought in `8b62ae98`, `6918a3aa` and `cbf4b1b2`. The December 15 isolated run passed 34/34 c307 methods, 14/14 protected scripts and **989/989 scripts in 1,694 seconds** using `python tools/run_suite.py -j 4 --outdir <system-temp>/reviewed-full`. The source fingerprint and all 1,673 tracked source and data inputs matched the resulting main tree. The owner's exact-tree rule allowed reuse of this pass.

The test launcher preserved the effective Git settings byte for byte across an environment restore. The previously failing `road_rescue_live_inputs_c210_test.py` passed. The suite used a separate checkout under system Temp so relative save writes also landed there. The December 14 relative writers were `card_profile_443_test.py` and `layers_517_test.py`. The runner itself uses `saves/.suite_running`. Recordings were preserved. Drop, give and sell use the revised clause supplier. Only the c307 test calls the binder.

The earlier local merge session had already retired its B4 worktree and local branch after archiving 15 generated test files. The published B4 branch remains at the reviewed tip. Further cleanup awaits the owner. Local verification is under `2026-12-15_doc72_b4_object_words` and `2026-12-15_doc72_b4_merge`. The documentation branch contains only this handoff and retains its previously verified 988-script source tree.

## Job 1 follow-up · December 15 · Receipt repair held locally after a timing failure

The owner authorized a new branch for the existing c272 repair. I created `codex/doc72-c272-receipt-repair` in the receipts worktree from `codex/doc72-b2-receipts` at `e2a4c38782a914d3eb679c7b9aa8060bc245f142` and committed all 12 modified tracked files plus the new test as they stood. The local commit is `b0f27cd2d8ba38e874888161c97ad4b6a85dc89c`, tree `bacd21a37a70197bdceb7c96836660390ce372ce`. Its one new commit is 18 commits behind main `2a9b64f7`. The B2 branch is unchanged. No rebase, merge or push of the receipt branch took place.

The 13 files matched the earlier review's content hashes. The publication check found no credentials, saves, logs, models or binaries. Two existing documentation links point to local evidence. The links include no file contents. Five paths also changed from B3 to B4. Overlap alone does not establish a merge conflict.

| File on the receipt branch | Also changed by B4 |
| --- | --- |
| `docs/design/00_start_here.md` | Yes |
| `docs/design/72_engine_plan.md` | Yes |
| `engine/failures.py` |  |
| `engine/ledger.py` |  |
| `engine/operation.py` |  |
| `engine/outcome_prose.py` |  |
| `engine/purse.py` |  |
| `scenes/combat_scene.py` |  |
| `scenes/inventory_actions.py` | Yes |
| `scenes/shop_actions.py` | Yes |
| `scenes/world.py` | Yes |
| `tools/sim/receipt_facts_c272_test.py` |  |
| `tools/sim/result_narration_c268_test.py` |  |

### Verification and stop

The receipts worktree had a prior 972/972 pass. The fresh `python tools/run_suite.py -j 4 --outdir <system-temp>/receipts-output` run in a clean isolated copy of the commit gave **971/972 in 1,984 seconds**. The script `receipt_facts_c272_test.py` passed all six methods. The environment check preserved the effective Git configuration. `road_rescue_live_inputs_c210_test.py` passed unchanged. The runner reported logs and recordings untouched.

Only `tools/sim/town_memory_484_test.py:85` failed. Its first hundred writes took 0.153151 seconds. The last hundred took 1.096991 seconds, above the required limit of three times the first hundred plus 0.05 seconds, or 0.509453 seconds. All other assertions in the script passed, including its memory caps. The repair changed neither this test nor the town memory writer. I ran two Job 3 suite checks in distinct temporary copies during the receipt suite. Their load could have affected the timing. This run does not establish the cause. No timing threshold or recording was changed.

The isolated copy was clean after the run. All 1,652 code and data inputs in it matched the receipts checkout. A raw fingerprint of the older worktree also counts 38 ignored local files outside the commit, 37 in the settings trials and one in earlier play evidence. None was included. Logs of the checks and the failed script's output are in `2026-12-15_roadmap_steps_2_to_5/checks`.

**Stopped for the December 13 unexpected-failure rule.** The specific decision pending is whether to rerun c272 alone with unchanged tests and publish only on a full pass. The earlier Job 2 update on `codex/roadmap-steps-2-to-5-notes` was pushed at `2ffde9e1624ac8b2ffff796ca555d96f8bc71e0b`. This stop adds only to that file. Main is still `2a9b64f728cfea4ea3ed3c8870b0afe07fd0bd1a`. No other ref was pushed for this job.

### Relative saves paths

The runner's lock occupied `saves/.suite_running` inside the temporary copy. I observed output from `card_profile_443_test.py` and `layers_517_test.py`, a directory created by `failure_kinds_516_test.py` and a temporary folder from `rerun_441_test.py`. No test was edited. A source scan on both branches found the following 30 scripts with literal relative `saves/` paths in assignments or file and directory calls. These are references, including temporary paths and paths that may be redirected elsewhere. This list does not imply every script left files behind.

- `actor_caches_634_test.py`, `budget_468_test.py`, `budget_data_459_test.py`, `card_profile_443_test.py`, `continuity_474_test.py`
- `deferral_469_test.py`, `draft_towns_test.py`, `eventrun_test.py`, `executor_463_test.py`, `failure_kinds_516_test.py`
- `gargoyle_467_test.py`, `interp_corpus_test.py`, `layers_517_test.py`, `log_rows_628_test.py`, `lora_test.py`
- `measure_first_475_test.py`, `night_crashes_492_test.py`, `night_record_442_test.py`, `output_channel_635_test.py`, `own_logs_779b_test.py`
- `prefs_636_test.py`, `registers_633_test.py`, `rerun_441_test.py`, `retention_471_test.py`, `rollback_455_test.py`
- `row_keys_622_test.py`, `think_ab_533_test.py`, `thinking_room_534_test.py`, `who_acted_629_test.py`, `worldtables_caps_637_test.py`

## Job 3 · December 15 · Work in progress at the receipt stop

After B4 reached GitHub main, I cut `codex/live-fault-fixes` at `2a9b64f7` and reserved c312 and c313. While c272 ran, I reproduced Fault A and prepared c312 locally. Nothing on this branch has been committed or pushed.

- **c312** began with failing tests in `tools/sim/wrong_lot_c312_test.py`. On the merged main tree, the stub reader turned “I drop the lamp.” into a rope drop. The engine selected the substituted rope, persisted it on the ground and told the narrator it had been set down. The displayed receipt named the rope and reopening confirmed the debit. “I store the bandage.” read as torch put the torch into the item box and displayed that transfer. The first mismatch was interpretation. Lot selection let that mismatch change the save.
- The local guard in `inventory.select_lot` uses the shared object and public name checks in `holding` to return the existing unavailable result. Both examples now keep the same item ID after reopening, show the existing missing-item note and send no transfer event to the narrator. No handler calls the binder. No text was added to the game.
- The first draft passed 17 targeted scripts. Further checks exposed partial names, trailing context and modifiers. A complete tome name now distinguishes the circles and “lamp” cannot spend lamp oil. A lamp in “I drop it as the lamp flickers” cannot veto an accurate rope reading. `python -B tools/sim/wrong_lot_c312_test.py -v` passed all 12 methods on the revised copy. All 2,610 ordered-pair checks over 30 catalog goods and three phrasings passed, plus 760 controls. A second reader checked 44 ordinary stub turns through reopening. No live model was used.
- Two separate `python tools/run_suite.py -j 4` checks were already running on the earlier and corrected candidate when the c272 timing failure appeared. Their outcomes will be distinguished in the follow-up. No further implementation or publication proceeds pending direction.
- **c313** is reserved. The session reset, ID draw, later world opening and input counter were located. The reopen test and seeding trial have not begun. Job 4 remains gated on a separate Job 3 merge approval.

## Job 1 complete · December 15 · c272 published after the approved retry

The owner approved a separate retry and continuation on a full pass. Both c312 runs had ended. I waited for other active suite processes to exit before starting `python tools/run_suite.py -j 4 --outdir <system-temp>/receipts-alone-output` in a fresh copy of the same receipt commit. This was my only running suite. Other sessions subsequently started their own suites, including one that overlapped the timing check. No game, test, data or configuration file changed between the two receipt runs.

**972/972 scripts passed in 2,647 seconds.** The prior failure in `town_memory_484_test.py` passed unchanged. This result does not isolate the cause of the earlier timing miss. The receipt test and `road_rescue_live_inputs_c210_test.py` passed. The pass stamp matched the same clean-copy fingerprint as the 971/972 run. All 1,652 tested inputs again matched the receipts checkout. The 38 ignored files stayed outside the commit. The same relative-path precautions applied and the runner reported logs and recordings untouched.

I pushed [`codex/doc72-c272-receipt-repair`](https://github.com/treystar3/dnd_ai/tree/codex/doc72-c272-receipt-repair) at [`b0f27cd2d8ba38e874888161c97ad4b6a85dc89c`](https://github.com/treystar3/dnd_ai/commit/b0f27cd2d8ba38e874888161c97ad4b6a85dc89c), tree `bacd21a37a70197bdceb7c96836660390ce372ce`. GitHub confirmed the original B2 branch at `e2a4c38782a914d3eb679c7b9aa8060bc245f142` and main at `2a9b64f728cfea4ea3ed3c8870b0afe07fd0bd1a`. The receipt branch is **one ahead and 18 behind**. The table above lists all 13 published files and identifies the five also changed by B4. No merge or rebase took place, and no receipt merge is requested. The earlier stop report was pushed to `codex/roadmap-steps-2-to-5-notes` at `1813e9af91e75770f4573da0096aaca2b30f2496`.

The two isolated candidate runs already in progress at the stop finished with 990/990 each. The earlier candidate took 1,844 seconds. The revised c312 candidate passed in 1,824 seconds and matched the live-fixes checkout's source fingerprint. Both used `python tools/run_suite.py -j 4` with separate output folders. Job 3 resumes under the owner's approval.

## Job 3 · December 15 · Stop on the seed-only ID collision

### Fault A, c312

The corrected candidate was committed on local `codex/live-fault-fixes` as `89bdf110d28178942f98e4d354f2bec74b3a17c2` with parent `2a9b64f728cfea4ea3ed3c8870b0afe07fd0bd1a` and tree `b0e5d07afda28222186455dae81f129df1863bf4`. Only `engine/inventory.py`, `engine/holding.py` and `tools/sim/wrong_lot_c312_test.py` changed. The guard in `select_lot` compares the step's object against public and held names. An absent public name that contradicts the reader returns the existing unavailable result. The stub drop and storage traces, additional counterexamples, 12 passing methods and the pre-commit 990/990 pass are recorded above. The post-commit command `python tools/run_suite.py -j 4 --outdir <system-temp>/fault-a-post-output` was already running in a separate clean copy of this commit when the c313 stop condition was demonstrated.

### Fault B, c313

**Seeding from the campaign seed and input count alone still produces duplicate physical IDs.** I stopped after testing those two inputs. The one new uncommitted file in the live-fixes checkout is `tools/sim/reopened_item_ids_c313_test.py`. The seed-only change was tried exclusively in a disposable copy of `89bdf110`. There is no c313 commit.

The stub test starts a single-character campaign with seed 7, opens the scene and plays “I look around.” It checks for distinct IDs before the experiment. It reopens the played campaign, mints boots through `items.make`, saves the player, reopens, mints a ring the same way, saves and reopens to inspect persisted custody. It counts pack entries, equipment, stash and current ground across the saved characters. The input control plays one further look between the two mints. The mints are direct engine calls, so the test establishes a saved-state collision. It does not demonstrate an ordinary player command or narration that exposes it.

`python -B tools/sim/reopened_item_ids_c313_test.py -v` ran first without the patch, then with just `streams.begin(store.meta.seed, store.meta.steps)` after the session reset when the input count is nonzero. The first run passed **1/4** methods. The trial passed **2/4**.

| Reopen path | Before | With seed and count |
| --- | --- | --- |
| Zero inputs | Original unseeded key | Same original key |
| Session only, counts 1 then 2 | Both new items and the equipped item shared `3ab5b2d1bc` | Boots `2f3459864e`, ring `413fae257c`. All three saved IDs distinct |
| Session only, counts 1 then 1 | Same three-way collision | Boots and ring both `2f3459864e` |
| Full scene opening, counts 1 then 1 | Boots and ring both `7d8be1376b` | Same duplicate `7d8be1376b` |

At `engine/session.py:102`, reset uses the campaign registry in `engine/owned.py:97`. The item constructor at `engine/items.py:230` uses the next ten-digit ID from the stream without reserving existing IDs. `save_player` persists the current count, while `new_input` advances it at `scenes/world.py:1723`. The direct save kept 1 at 1. That reused key `7:1:` on the trial's next session open. Normal scene opening already sets its own key `7:1:#start` at `scenes/world.py:1158`, which overrides the earlier session seed and also repeats at the same count.

The two remaining failing methods are `test_saving_between_opens_must_not_reuse_an_id_without_another_input` and `test_world_opening_must_not_reissue_an_id_already_in_the_pack`. Local evidence under `2026-12-15_roadmap_steps_2_to_5/checks` includes `fault-b-red.txt`, `c313-seed-only.patch` and `fault-b-seed-only.txt`.

**Waiting on the owner's decision about equal-count reopens.** I did not change the allocator, save format, input accounting or opening rules. No c313 suite was started for the failing experiment. The two-fault branch remains local. There is no merge request and Job 4 has not started. No re-recording, cleanup or player-facing wording change took place. The preceding c272 handoff was pushed on `codex/roadmap-steps-2-to-5-notes` at `8c608e05d3f0908c882d0298ae1d9421462835f8`.

### Job 3 verification at the c313 stop

The post-commit run already in progress at the stop completed **990/990 in 1,897 seconds**. It used `python tools/run_suite.py -j 4 --outdir <system-temp>/fault-a-post-output` on a clean isolated copy of `89bdf110d28178942f98e4d354f2bec74b3a17c2`, tree `b0e5d07afda28222186455dae81f129df1863bf4`. The pass stamp and source fingerprint match the corrected pre-commit run. This result covers c312 only. The c313 test and seed-only trial were outside this copy.

All 12 methods in `wrong_lot_c312_test.py` and 34 in `by_name_c307_test.py` passed. The finder census remained at 60 and the scene actor count at 764. Both `town_memory_484_test.py` and `road_rescue_live_inputs_c210_test.py` passed. The temporary copy contained the runner lock, the card profile output, the failure-kinds directory and the layers output under relative `saves/`. No recording changed. The first receipt run and its approved successful retry are recorded above.

The c313 stop report was pushed on `codex/roadmap-steps-2-to-5-notes` at `aac5fe697092144897dd495d836821195bc6eeba`. GitHub main still points to `2a9b64f728cfea4ea3ed3c8870b0afe07fd0bd1a`, the remote B4 tip to `cbf4b1b23257a28556a270cd9f4b94b3c5269f09` and the published receipt branch to `b0f27cd2d8ba38e874888161c97ad4b6a85dc89c`. The live-fixes branch is local at c312. Waiting on an owner decision for item IDs when no input separates the two saves. No merge is requested.

## Job 3 · December 15 · Publication and saved item IDs

### Fault A, c312

The owner approved publication on its own. I checked local `codex/live-fault-fixes` at `89bdf110d28178942f98e4d354f2bec74b3a17c2`, tree `b0e5d07afda28222186455dae81f129df1863bf4`, and confirmed its parent and the remote main tip both equalled `2a9b64f728cfea4ea3ed3c8870b0afe07fd0bd1a`. I pushed that branch tip before editing the c313 work. The untracked test stayed out of the push. The isolated run on that commit passed **990/990 in 1,897 seconds**.

### Fault B, c313

Commit `646bb09dd87081c34ccac00e1add9cb660b40de0` has tree `c304abb6676de72526be36e6545d068eeda22237` and sole parent `89bdf110d28178942f98e4d354f2bec74b3a17c2`. It changes seven production files and adds `tools/sim/reopened_item_ids_c313_test.py`. The signature of `items.make` stays the same.

The owner chose to keep the existing seed, session reset, opening key, input count and save format. A newly drawn item ID must skip anything still held. This supersedes the seed-only experiment above.

`engine/items.py` now provides `new_uid`. Each call starts with the same stream and width it used before. The check covers `items.make`, `items.make_raw`, `inventory.make_good`, new stacks in `inventory.add`, splits in `move_lots` and `take_item`, and 16-digit folio materials. I also found the replacement draw in `holding._drop_pack` when a lot's ID collides at the destination. That path uses the same check. It keeps each move's reservations, including the other just-created folio material. The ordinary split in `take_item` still uses `lot_splits`. Whole lots that move intact keep their identity.

`property.relic_item` sets a catalogue identity of the form `relic_{rid}`. I left that convention in place. The blank IDs in `scenes/guild_actions.py` describe stock, and the copy in `scenes/inventory_actions.py` reuses a credited ID. I found no further random item draws. This work leaves existing saved IDs and unrelated identities alone.

A bound scene identifies the session during play. A weak reference to the open campaign covers construction between turns, with one entry in `engine/owned.py` for the existing reset to clear. The allocator keeps no ID history. It checks both pending live items and saved character rows, including other characters' packs, equipment and stashes. It tests all stored places for unexpired ground items using the campaign clock. The lookup checks exact item IDs after narrowing saved rows by the drawn digits. A name or an expired entry alone cannot block a draw. No new field goes into the save. The lookup scans saved rows on each draw, so its cost can increase with campaign size.

### Evidence from the stub and direct engine tests

The original four methods ran on c312 before the fix. Only the fresh-campaign control passed. The extra tests then failed for held draws, including a real operation rollback and retry. `tools/sim/reopened_item_ids_c313_test.py` now has 17 passing methods. It checks the four original cases, a retry, unchanged following dice, every character store, another place's ground and expiry, live additions and removals, separate sessions, stale rows, independent saves, folio stock, new stacks, both split paths and drop replacement.

| Reopen or retry | IDs and result |
| --- | --- |
| Session reopen after input 1, then input 2 | Boots `469f45b126` and ring `d964b05f07`. The original equipped item kept `3ab5b2d1bc`. |
| Two session opens at input 1 | Same three distinct IDs. Both direct saves left the input count at 1. |
| Two world openings at input 1 | Key `7:1:#start` both times. Boots `7d8be1376b`, ring `d15c112bde`. |
| Real operation retried after rollback | Both attempts skipped the stashed ID and drew the same free ID. One copy survived reopening and the next draw matched the control. |

The independent reader found two ways a guest could keep an ID still held by the host on my first version. An unsaved removal hid the saved rope. A separate change to coins hid a pending rope addition that survived player refresh. Both tests failed before the correction. I stopped the superseded candidate run and counted both sources together. Repeating both sequences at seed 23 kept rope `469f45b126` and guest boots `d964b05f07` in the reopened save. A removal frees its ID once it is absent from both sources.

The blind reader used the stub, followed the exits from the south fields to Parth, waited until the trading square opened, spoke to the chandler and used the shop's Buy actions. The first purchase cost 6 copper for candles. After reopening, lamp oil cost 10 more. The shown ledger and saved purse agreed at 994 and then 984. I checked the two committed shop operations `5838ea8ef5bd` and `5941807bfa2e`, their gained and paid facts, and the final save. The candles kept `44cfdb9244` and the oil kept `f445a0eee6`. The purchases used the ledger without a narrator call. This route advanced inputs. The direct tests above cover a repeated input count.

For a forced collision during ordinary play, the reviewer put the next stack ID on a Salvager's boots and typed “I drop my boots.” The engine committed `action:drop` at `0f40297c112a`. The ledger reported one rawhide salvaged and the boots left behind. The stub showed its scene placeholder. The reopened ground in Parth held boots `fdbdc31c5b` and the pack held material `83da713708`, matching the gained row. The reviewer also checked six raw copper mints over six reopens and a rollback retry that skipped four held IDs.

### Verification and publication

| Isolated check | Result |
| --- | --- |
| Focused scripts after the independent corrections | 17/17 in 69 seconds |
| Final candidate before commit | 991/991 in 1,867 seconds |
| Clean copy of `646bb09d` after commit | 991/991 in 1,962 seconds |

Both full runs used `python tools/run_suite.py -j 4` with separate temporary clones and output directories. Both pass stamps match source fingerprint `f9a96a349c5764816e74511949dc739513bd6f280713b897387ac986a5f690db`. The original 990 scripts kept their results. Only `reopened_item_ids_c313_test.py` was added. The post-commit console put the two successes for `turn_context_631_test.py` and `turn_fields_628_test.py` on one line. I checked the individual outputs and reconciled all 991 with the pass stamp.

`wrong_lot_c312_test.py` passed all 12 methods. The finder census is 60 and the scene actor count is 764. `town_memory_484_test.py` and `road_rescue_live_inputs_c210_test.py` passed unchanged. The launcher kept the effective Git configuration identical across an environment restore. The three kept recordings `stub_short`, `stub_party` and `stub_fight` matched for state, outcomes and words. No recording was re-recorded. No change to player text, game rules, handlers or save format.

The runner created `saves/.suite_running`. Sampling the two temporary copies during these runs also found relative `saves/` output from the following 27 scripts. Some removed the output as they finished. The per-run observations are in `c313-precommit-paths.json` and `c313-postcommit-paths.json`. The list is observational and can miss brief writes. I left these tests unchanged.

- `budget_468_test.py`, `card_profile_443_test.py`, `continuity_474_test.py`, `deferral_469_test.py`, `eventrun_test.py`
- `executor_463_test.py`, `failure_kinds_516_test.py`, `gargoyle_467_test.py`, `interp_corpus_test.py`, `layers_517_test.py`
- `log_rows_628_test.py`, `measure_first_475_test.py`, `narrow_reads_641_test.py`, `night_measure_602_test.py`, `night_record_442_test.py`
- `open_twice_733_test.py`, `rerun_441_test.py`, `retention_471_test.py`, `rollback_455_test.py`, `row_keys_622_test.py`
- `stop_left_736_test.py`, `stop_ways_734_test.py`, `think_ab_533_test.py`, `thinking_room_534_test.py`, `town_behind_735_test.py`
- `who_acted_629_test.py`, `worldtables_caps_637_test.py`

The local evidence folder is `2026-12-15_roadmap_steps_2_to_5/checks`. It includes the failing and passing tests, both verification reports, suite consoles and the independent reader's operation and save checks. The checks used the stub. I did not start the live server.

I pushed `codex/live-fault-fixes` first at c312 and then at c313. I verified the final remote branch at `646bb09dd87081c34ccac00e1add9cb660b40de0` and remote main at `2a9b64f728cfea4ea3ed3c8870b0afe07fd0bd1a`. The branch is two commits ahead of main with nothing behind. **Job 3 awaits the owner's yes to merge.** Job 4 remains gated on that merge. I left branches and worktrees in place.

## Job 3 · December 15 · Approved merge into main

The owner approved both fixes. I verified the remote tips of `main` at `2a9b64f728cfea4ea3ed3c8870b0afe07fd0bd1a` and `codex/live-fault-fixes` at `646bb09dd87081c34ccac00e1add9cb660b40de0`, then merged with `--no-ff --no-squash`. I pushed and verified [main at `01e3f2604a50e917409a5e99f65757961a38cb76`](https://github.com/treystar3/dnd_ai/commit/01e3f2604a50e917409a5e99f65757961a38cb76). Its parents, in order, are those two tips. The prospective tree and the resulting merge tree both matched `c304abb6676de72526be36e6545d068eeda22237`, the exact c313 tree that passed **991/991** in the isolated post-commit run of `python tools/run_suite.py -j 4`. The owner requested reuse of that result. No additional suite ran for this merge.

**Open measurement for c313.** Each item draw checks live holdings and can scan all saved player rows and the saved places for the candidate ID. A collision can repeat the scan. On disposable copies of a large, well-travelled save and a small control, record the numbers of characters, saved places, active ground lots and bytes scanned. Time repeated free draws and a repeatable single-collision case separately. Capture median and 95th percentile lookup time, the number of calls per input and total time in a turn that creates several stacks. Measure a cold open and warmed runs on the same machine. No optimization or benchmark was performed in this job.

The earlier publication handoff was pushed to `codex/roadmap-steps-2-to-5-notes` as `a0be363d298668ff55c77ad79b991edf99ada76f`. I left the clean `live-fault-fixes` worktree and local and remote branches in place. After separate cleanup approval I would verify the tips and worktree contents again, remove that worktree, then delete the merged local and remote topic branches. The checker still needs its own merge decision.
