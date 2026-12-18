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

## Job 4 · December 16 · Turn-state checker, stopped on runner output

### Triage on the new main

Main at `01e3f2604a50e917409a5e99f65757961a38cb76` had no checker. Before editing engine code, I tested the unmodified c306 checker from `codex/turn-state-check` at `2cd8a18653123ad7aa4c49ef0ea54262227204f1` with that main in an isolated clone. The 14 checker files gave tree `97dbe0164ff462ee5ba62cde5851dbca2b63906a`. I reported the results, then merged main into the checker branch as `9c5c42301761d58c759c77de589cfe907801a6d3`. The trees matched.

The baseline passed **921/995 in 1,969 seconds**. All 74 failures had state reports. Only `quarry_replay_c121_test.py` also exited nonzero on its own. Strict replay stopped on the first input because the test's second walker already held the same equipment ID as the ranger.

| Baseline observations | What the traces showed |
| --- | --- |
| 1,321 present before input | 1,304 copied character holdings, seven after a test renamed a character, three after guest data was written to the host slot, two deliberately missing holders, one ambiguous parcel, three prebuilt material collisions and one old torch duplicate. Several tests intentionally construct incomplete or copied records. The checker saw real inconsistencies in this setup. |
| 19 marked first seen | Fifteen copied holdings first became visible to the checker. Three were already on a guest whose live record had been skipped. Twelve first entered the save on the tested input. The other four reports came from moving existing duplicate torches in c307. |
| 11 purse reports without a timing label | Seven opening differences were fully explained by the live starting balance and receipts. Four new differences occurred in tests that override the normal action or ledger. |
| Seven wrong actor labels within those observations | Four guest fight calls in `hunt_rules_847_test.py` and `standing_by_863_test.py` were attributed to the host. |

The 1,351 observations compare with 1,348 in the earlier 919/992 run. The new `by_name_c307_test.py` contributed eight. In `transfer_shadow_c166_test.py`, c313 prevented ten reports of a wine lot reusing an equipment ID. Five reports of already copied equipment remained visible in their place. This accounts for the net difference of three. I found no ordinary player action that produced the new faults independently of test setup.

### What changed

- **c314** in the working tree separates warnings from failures in the checker, suite and strict replay. Closing duplicate reports consume the opening count of extra copies for the same ID. Key IDs retain their owner scope. A move alone can change both location names. A further copy fails. Other item findings still compare their full diagnostics.
- An opening purse gap warns when all further movement is explained. New differences, failed inspections and failures in the test script itself still fail. The suite prints warning details, a count for every script and a total including warnings from failing scripts. Strict replay still compares state, outcomes and words.
- **c315** in the working tree passes the fight caller's character ID to the check. A guest's live record is inspected at both ends, with the entry object available if the guest leaves. When another record saved changes, the checker refreshes a detached copy using the store's existing field rules. It reads a separately saved balance from the save. No changes to combat actions, player messages, game rules or the save format.
- I changed two c306 test injections to create the fault during the input. One checks a caught assertion and one checks a new fault in strict replay. Both now exercise the same failure guarantees under the owner's warning rule. No failed gameplay fixture was edited.

### Checks and independent reading

Seven of the eight c314 methods failed on the old checker. The unreadable-record control already passed. Both initial guest tests failed. Three additional guest tests failed on my first correction. They exposed a stale guest object hiding a separate save, a guest leaving before the closing inspection and separate saved and pending changes to different fields. A further assertion caught saved copper being described as live. All eight c314 and five c315 methods passed after the corrections.

Focused runs with `python tools/run_suite.py -j 4 --only <scripts>` passed 10/10 for c314 and 17/17 for the combined checker, with 16 and 29 warnings respectively. I also isolated the five scripts with new findings. The result was 0/5 as expected, with one warning and 16 new reports. The independent reader checked 225 combinations of duplicate counts and location changes, including two owners, and a strict replay that warned at the first input and stopped at the second when a new fault appeared. The reviewer repeated the saved-only and departing-guest probes. Each caught both the new duplicate and the missing three copper under `actor second`. The last probe confirmed that the saved record held 997 and the live record still held 1,000.

In blind stub play, the reader used the inventory pane and the Use action for a meal, then typed “I drop the rope.” The stub read `drop/rope`. Operation `ef9cb1fa44f2` put the rope on the ground and the narrator received its location. The ledger said “Left here: rope. Items left behind vanish after 3 days.” The stub showed `[scene 3]`. I checked the turn record, narrator request and reopened save. One meal remained, the rope was on the ground, and the two stored torches still shared their earlier ID. The three inputs produced three warnings. There was no live model run.

### Isolated suite and the reason for stopping

Both full checks used `python tools/run_suite.py -j 4 --outdir <scratch-output>` on separate isolated copies with scratch save and log roots. The child processes kept the same effective Git configuration across environment restoration. The second run on candidate tree `d4185c6ca7d492baa7f43646b0f9f83da7687f24` passed **991/997 in 1,936 seconds**. There were **1,350 warnings in 73 scripts**, **16 first-seen observations across five scripts**, and **one additional failing script**. I reconciled all 997 script outputs, the console counts and the state reports. The source fingerprint matched the worktree before and after the run. The 69 earlier failures that now pass include the complete four-input quarry replay.

**The unexpected failure is in my runner output.** `suite_loop_717_test.py` line 82 recognizes a completed script only if the status line ends in `s)`. I printed the warning count after the elapsed time. Its own miniature suite passed 3/3, but its parser counted none. This is the only script that went from passing to failing and it produced zero state findings. December 13 requires a stop for an unexpected failure. The owner authorized publishing with first-seen findings, which leaves this separate failure to resolve. I asked to put the warning count before the elapsed time, keep the existing test unchanged and rerun the isolated suite.

There were 15 more observations than in the baseline. Guest inspection exposed 12 more existing copies across `ally_by_look_853` (4), `first_notes_851` (1), `first_time_notes_854` (1), `hunt_rules_847` (5) and `standing_by_863` (1). Completing strict replay added three more warnings in `quarry_replay_c121`. All eight c307 findings warned, including the four that changed their location text.

All 76 recorded inputs matched state, outcomes and words, with 41 in `stub_short`, 15 in `stub_party` and 20 in `stub_fight`. I did not re-record anything. `road_rescue_live_inputs_c210_test.py` and `town_memory_484_test.py` passed unchanged. The finder census remained at 60 and the scene actor count at 764.

The two isolated copies contained the runner lock `saves/.suite_running` and writes under relative `saves/` from `budget_data_459_test.py` (`budget_459_shown_out`) plus the 27 scripts listed in Job 3 above except `continuity_474_test.py`. The sampling can miss brief writes. Neither run touched the owner's save or log folders. I left these tests alone.

Evidence under `2026-12-15_roadmap_steps_2_to_5/checks` includes `job4-baseline-findings.csv`, `job4-stopped-first-seen.csv`, `job4-stopped-findings.csv`, `job4-stopped-script-totals.csv`, `job4-stopped-summary.json`, `job4-blind-check.json`, both suite consoles (`job4-baseline.txt` and `job4-final.txt`) and their path samples.

### First-seen findings to read

All five scripts returned zero before the state check. These are 16 observations across 5 scripts. Four repeat a child script's results. Input numbers are the campaign counter the checker saw at closing. A direct test input can keep the previous counter.

| Script and input | New reports | Trace |
| --- | ---: | --- |
| `approach_859_test.py` · 1 · “I look around.” | 4 | In `approach_859_two_a`, `approach_859_two_b`, `approach_859_two_c` and `approach_859_met_second`, `simlib.stood_beside` copied the host for Vessa. The approach first saved her with the host's equipped ID `3ab5b2d1bc`. See lines 509–517 and 585–593. |
| `questions_gone_860_test.py` · 1 · “I look around.” | 4 | The child process started at line 198 runs the same four approach cases and inherits this script's findings file. |
| `carried_fact_875_test.py` · 1 · `#stats` | 4 | The carried-fact setup at lines 490–506 also copied Vessa. Her first save retained equipped ID `3ab5b2d1bc` and pack IDs `b2cd9da49d`, `a2382aa058` and `726988efeb` from the host. |
| `coin_direction_806_test.py` · 0 · `#buy loaf` | 1 | Lines 97–106 add 45 and subtract 20. The test clears the ledger while the live purse keeps the net 25. The balance goes from 9,900 to 9,925 with no remaining receipt. |
| `coin_direction_806_test.py` · 1 · “I look round.” | 1 | In the direct input at lines 128–138, the +30 receipt survives the simulated failed purchase. The reload puts the active purse back at 9,940, a net change of zero. An earlier full turn with identical words has a separate explained opening gap of 8,910 and only warns. |
| `coin_direction_806_test.py` · 2 · “I give her two silver.” | 1 | Lines 143–152 debit a character object held over from before the reload. The gift receipt records −200. The active purse stays at 9,940. |
| `prepared_talk_485_test.py` · 3 · `I say, "I have your herbs."` | 1 | The hand-in stub at lines 113–126 directly adds 77, taking saved copper from 1,000 to 1,077 with no receipt. The later failed reply leaves the hand-in committed. |

The first mismatch in the item cases is the copied test character's identity. The checked input makes it durable. In the accounting cases, direct test overrides break the tie between purse and ledger. These reports establish faults in the tested states. They give no evidence that an ordinary purchase, gift or hand-in has the same defect. I left all five scripts and the actions they test untouched.

### Limits and next decision

Two injected cases mark the boundary of this check. In c306, a live opening gap of +12 followed by an unreceipted loss of 12 can leave the saved change exactly equal to receipts. The saved comparison then sees no discrepancy. A refresh that discards a stale live balance can give the same numbers. In a guest fight, two records can edit the very same field. The store refresh uses the saved value for that field. In a probe with two different stash edits, a duplicate only in the superseded live list was invisible in the refreshed view. The probes did not reproduce in ordinary stub play. The checker follows the existing refresh rules and does not attempt to reconcile competing versions of one list.

**Waiting for the owner on the runner format.** The checker branch has the local merge above. The two changes are uncommitted at this stop. Its remote remains at `2cd8a18653123ad7aa4c49ef0ea54262227204f1`. The earlier main merge report was pushed to `codex/roadmap-steps-2-to-5-notes` at `71c4a3278b1c9303ef21686806e8b210faa445bb`. Only this notes branch receives a further push for the stop. Main remains at `01e3f2604a50e917409a5e99f65757961a38cb76`. No checker merge is requested. I left all worktrees and branches intact. Stage 0 has not begun.

## Job 4 · December 16 · Checker published for review

**The isolated rerun passed 992/997 in 1,862 seconds.** The only change in script status was `suite_loop_717_test.py`, which now passes. The five failing scripts produced exactly the same 16 first-seen findings as before. These reports are byte-for-byte identical in each script's findings file. All 1,350 warnings in 73 scripts also match after normalizing the process ID in the quarry replay's temporary campaign name. The owner approved publication with these findings.

| Commit on `codex/turn-state-check` | Tree | Work |
| --- | --- | --- |
| [`9c5c42301761d58c759c77de589cfe907801a6d3`](https://github.com/treystar3/dnd_ai/commit/9c5c42301761d58c759c77de589cfe907801a6d3) | `97dbe0164ff462ee5ba62cde5851dbca2b63906a` | Brought main into the original checker branch. |
| [`d352a3a83fe5c15727d95321b082c4d7fc748608`](https://github.com/treystar3/dnd_ai/commit/d352a3a83fe5c15727d95321b082c4d7fc748608) | `9e2f6e622d4d89bc129f00463c562e419ae229a0` | c314 changes severity, preserves strict replay checks and prints warning counts before elapsed time. |
| [`526338bcd6a3dd019c68a24266d38e4171a399d3`](https://github.com/treystar3/dnd_ai/commit/526338bcd6a3dd019c68a24266d38e4171a399d3) | `ed733725ae6861ae5d148d498235c13f539cc71d` | c315 checks the guest who submitted the fight input. |

I confirmed the previous remote tip `2cd8a18653123ad7aa4c49ef0ea54262227204f1` was an ancestor and pushed the branch normally. The published tip's tree and source fingerprint match the candidate tested in the fresh clone. I verified `origin/main` remained at `01e3f2604a50e917409a5e99f65757961a38cb76`. The preceding stop report is on `codex/roadmap-steps-2-to-5-notes` at `0748ff76a1ad0f0f2bdc3160a919e216cc878502`. This report extends that file on the same notes branch.

The unchanged parser test failed on its own before the fix. The only difference from the stopped candidate was [the status line at tools/run_suite.py line 545](https://github.com/treystar3/dnd_ai/blob/526338bcd6a3dd019c68a24266d38e4171a399d3/tools/run_suite.py#L545). `python tools/run_suite.py -j 4 --only suite_loop_717,turn_warnings_c314,guest_turn_c315,turn_state_c306` passed 4/4. The isolated full command was `python tools/run_suite.py -j 4 --outdir <scratch-output>`. All 997 outputs were reconciled. The test scripts' own exit codes were zero before applying the five sets of findings. The finder count stayed at 60, the scene actor count at 764. Road rescue, town memory and all 76 recorded inputs passed. No recording changed. No player text or game rule changed.

The relative `saves/` sample contained the runner lock and paths from 26 scripts. They were `budget_data_459_test.py` and the Job 3 list above except `log_rows_628_test.py` and `measure_first_475_test.py`. All observed writes were inside the isolated copy. Sampling can miss short-lived paths. Those tests were left alone.

### Classification of the 16 first-seen reports

**All 16 are test setup faults.** The checker correctly identified 12 newly saved duplicate IDs and four mismatches between receipts and balances. Four observations come from a child process repeating a test. None of these 16 is a checker mistake or a live engine fault. The runner's separate formatting fault is fixed. The numbers below follow the order in `job4-publish-first-seen.csv`. The proposed changes are for the fixtures only. I made none of them.

| # | Script, closing input and words | Finding | Smallest fix |
| ---: | --- | --- | --- |
| 1 | `approach_859` · 1 · “I look around.” · `two_a` | Vessa shares equipped ID `3ab5b2d1bc`. | Give her copied main-hand item its own fixture ID after line 514. |
| 2 | `approach_859` · 1 · “I look around.” · `two_b` | Same equipped ID. | Same setup at line 514. |
| 3 | `approach_859` · 1 · “I look around.” · `two_c` | Same equipped ID. | Same setup at line 514. |
| 4 | `approach_859` · 1 · “I look around.” · `met_second` | Same equipped ID in the separate prior-meeting case. | Give the copied item its own fixture ID after line 586. |
| 5 | `carried_fact_875` · 1 · `#stats` | Vessa shares pack ID `b2cd9da49d`. | Start Vessa with an empty pack after line 490. |
| 6 | `carried_fact_875` · 1 · `#stats` | Shared pack ID `a2382aa058`. | Same pack setup. |
| 7 | `carried_fact_875` · 1 · `#stats` | Shared pack ID `726988efeb`. | Same pack setup. |
| 8 | `carried_fact_875` · 1 · `#stats` | Shared equipped ID `3ab5b2d1bc`. | Clear her copied equipment in the same setup. Keep her carried facts and coin rows. |
| 9 | `coin_direction_806` · 0 · `#buy loaf` | A sale of 45 and a fee of 20 leave +25 when the fixture clears the ledger. | On the simulated full rollback at line 104, restore the purse to its input opening balance as well. |
| 10 | `coin_direction_806` · 1 · “I look round.” | The loose +30 receipt survives a failed purchase. The reload discards the unsaved 30. | Put the find at line 131 in its own committed operation before starting the intentionally failing purchase. |
| 11 | `coin_direction_806` · 2 · “I give her two silver.” | A receipt for 200 commits against an unchanged active purse. | Pass `ws.player_of(ws.acting).character` to `purse.move` inside each invocation of `body` at line 148. |
| 12 | `prepared_talk_485` · 3 · `I say, "I have your herbs."` | The hand-in override adds 77 with no receipt. | At line 114, use `purse.move(ws.player_of(ws.acting).character, 77, "reward", by=nid, say="")`. Keep the failed reply and the hand-in assertion. |
| 13 | `questions_gone_860` · 1 · “I look around.” · `two_a` | Child process repeats #1. | Fix #1 at source. |
| 14 | `questions_gone_860` · 1 · “I look around.” · `two_b` | Child process repeats #2. | Fix #2 at source. |
| 15 | `questions_gone_860` · 1 · “I look around.” · `two_c` | Child process repeats #3. | Fix #3 at source. |
| 16 | `questions_gone_860` · 1 · “I look around.” · `met_second` | Child process repeats #4. | Fix #4 at source. |

[`questions_gone_860_test.py` line 198](https://github.com/treystar3/dnd_ai/blob/526338bcd6a3dd019c68a24266d38e4171a399d3/tools/sim/questions_gone_860_test.py#L198) starts the child with the same reporting destination. It needs no edit. In #10, the earlier full `ws.turn` with identical words was a separate, fully explained opening gap. The new difference arises in the later direct `ws.input`. In #12, the production [hand-in handler](https://github.com/treystar3/dnd_ai/blob/526338bcd6a3dd019c68a24266d38e4171a399d3/scenes/guild_actions.py#L795) already writes the reward through the purse. The failure belongs to its test replacement.

### Can an ordinary guest join with the host's item IDs?

**No, in this build.** There is no player-facing path to enrol a second character in the campaign. The distinction matters because the guest API can reopen a row that a caller already populated incorrectly.

- [Home choices](https://github.com/treystar3/dnd_ai/blob/526338bcd6a3dd019c68a24266d38e4171a399d3/scenes/home.py#L97) lead to [main.py lines 139–181](https://github.com/treystar3/dnd_ai/blob/526338bcd6a3dd019c68a24266d38e4171a399d3/main.py#L139). Continue and Load read the default saved character. New Game creates a new save and its own character. [Lines 198–207](https://github.com/treystar3/dnd_ai/blob/526338bcd6a3dd019c68a24266d38e4171a399d3/main.py#L198) open one scene and bind the screen to its actor. The [phone](https://github.com/treystar3/dnd_ai/blob/526338bcd6a3dd019c68a24266d38e4171a399d3/ui/gui/phone.py#L69) uses the desktop seat's character ID. A [screen seat](https://github.com/treystar3/dnd_ai/blob/526338bcd6a3dd019c68a24266d38e4171a399d3/ui/gui/bridge.py#L478) creates an input gate and a view. It creates no character.
- [CampaignSession.scene](https://github.com/treystar3/dnd_ai/blob/526338bcd6a3dd019c68a24266d38e4171a399d3/engine/session.py#L135) takes a supplied record and makes a guest context for a different ID. Lines 147–149 require a saved row for that ID before building the scene. The [row lookup](https://github.com/treystar3/dnd_ai/blob/526338bcd6a3dd019c68a24266d38e4171a399d3/storage/campaign.py#L679) checks the ID even on the fallback to the first slot. The normal [player lookup](https://github.com/treystar3/dnd_ai/blob/526338bcd6a3dd019c68a24266d38e4171a399d3/scenes/world.py#L236) refuses other IDs and [characters()](https://github.com/treystar3/dnd_ai/blob/526338bcd6a3dd019c68a24266d38e4171a399d3/scenes/world.py#L2500) lists one character.
- In a disposable campaign, submitting an unsaved Vessa to that API raised `No campaign character for 'vessa'` and left only the host row. I then deliberately used [save_player](https://github.com/treystar3/dnd_ai/blob/526338bcd6a3dd019c68a24266d38e4171a399d3/storage/campaign.py#L784) to insert a deep copy with a changed character ID. The guest scene accepted the pre-seeded record. Both records still held `3ab5b2d1bc` after reopening. The storage call serializes supplied gear. c313 guards [new ID draws](https://github.com/treystar3/dnd_ai/blob/526338bcd6a3dd019c68a24266d38e4171a399d3/engine/items.py#L219), and a copied item makes no draw.
- [simlib.stood_beside](https://github.com/treystar3/dnd_ai/blob/526338bcd6a3dd019c68a24266d38e4171a399d3/simlib.py#L1130) copies the host and overrides the scene lookup in the tests. The copies already exist in memory at setup. These host inputs first write them into the saved holdings under Vessa's ID. I observed [mentor_save](https://github.com/treystar3/dnd_ai/blob/526338bcd6a3dd019c68a24266d38e4171a399d3/scenes/mentor_actions.py#L487) at line 493 from lines 560 and 485, and [carry_out](https://github.com/treystar3/dnd_ai/blob/526338bcd6a3dd019c68a24266d38e4171a399d3/scenes/world.py#L2192) at line 2192. The existing [empty-handed control](https://github.com/treystar3/dnd_ai/blob/526338bcd6a3dd019c68a24266d38e4171a399d3/tools/sim/approach_859_test.py#L559) removes the copied item and commits without a duplicate. Giving the other cases distinct IDs preserves their armed state.

### Can an ordinary payment debit a detached character?

**No current player action carries a detached character into a debit.** The low-level [purse.move](https://github.com/treystar3/dnd_ai/blob/526338bcd6a3dd019c68a24266d38e4171a399d3/engine/purse.py#L130) accepts a character object, adds a receipt using its ID and changes that object at lines 165–166. The caller supplies the active object. Passing a stale object can therefore create the mismatch. The test does so.

The [test at line 91](https://github.com/treystar3/dnd_ai/blob/526338bcd6a3dd019c68a24266d38e4171a399d3/tools/sim/coin_direction_806_test.py#L91) keeps `c` through the failed purchase at lines 133–135. [give_back](https://github.com/treystar3/dnd_ai/blob/526338bcd6a3dd019c68a24266d38e4171a399d3/scenes/world.py#L2638) loads a replacement player. I observed the old character at 9,960 and the active one at 9,940. The [test callback](https://github.com/treystar3/dnd_ai/blob/526338bcd6a3dd019c68a24266d38e4171a399d3/tools/sim/coin_direction_806_test.py#L147) uses the old object on both attempts, taking it to 9,760 and then 9,560. One 200-copper gift receipt survives, while both the active and saved balances stay at 9,940. The test inspects a returned frame. It does not establish that an ordinary player saw that frame.

I checked the production callers of `purse.move`. Of 40 calls, 24 pass negative amounts and the wager can go either way. Those 25 sites comprise 20 scene handlers, two party service calls and three engine functions for death, enchantment and mounts. They read the current actor in the attempt or receive the character from a caller doing so. The [player property](https://github.com/treystar3/dnd_ai/blob/526338bcd6a3dd019c68a24266d38e4171a399d3/scenes/world.py#L209), [party service](https://github.com/treystar3/dnd_ai/blob/526338bcd6a3dd019c68a24266d38e4171a399d3/services/party.py#L40) and [fight service](https://github.com/treystar3/dnd_ai/blob/526338bcd6a3dd019c68a24266d38e4171a399d3/services/fight.py#L206) read the actor's current record. The apparent second subtraction in [purchase verification](https://github.com/treystar3/dnd_ai/blob/526338bcd6a3dd019c68a24266d38e4171a399d3/engine/purchase_writes.py#L322) builds an expected result on a deep copy.

[asked_operation](https://github.com/treystar3/dnd_ai/blob/526338bcd6a3dd019c68a24266d38e4171a399d3/scenes/world.py#L2275) can replace nested character objects between attempts. [Whole-line replies](https://github.com/treystar3/dnd_ai/blob/526338bcd6a3dd019c68a24266d38e4171a399d3/scenes/world.py#L2876) and [planned steps](https://github.com/treystar3/dnd_ai/blob/526338bcd6a3dd019c68a24266d38e4171a399d3/scenes/world.py#L2362) dispatch again. The [gift handler](https://github.com/treystar3/dnd_ai/blob/526338bcd6a3dd019c68a24266d38e4171a399d3/scenes/inventory_actions.py#L966) gets the giver on each attempt at lines 967–968, debits at 982 and saves at 986.

In a scratch campaign using the stub, I deliberately rolled back a purchase. The old character was left at 990 and the active one at 1,000. “I give her two silver.” produced “What's the 2 silver for?” with zero debit. “It's a gift.” reached the active character on all four attempts. One 200-copper receipt committed in `b9efff4767a3`. The NPC received the accepted gift as a fact, the ledger reported two silver given and eight left, and both the current and reopened purse held 800. The detached one stayed at 990. A separate direct tip to the farmer also retried and committed once in `7e15dc9bb992`. An independent reader repeated the rollback and gift control. These checks used the real dispatcher with a stub reader and speakers.

### Before a clean merge

Repair the fixtures in `approach_859_test.py`, `carried_fact_875_test.py`, `coin_direction_806_test.py` and `prepared_talk_485_test.py`. Preserve the child run, original assertions and full reporting. The test boundary should still catch the first invalid saved copy and any receipt the balance does not back. A fresh full run on the intended merge tree must have zero failures, with all recordings unchanged. At the current script count that means 997/997. Inherited warnings can remain. A checker merge needs a separate owner decision.

The evidence folder `2026-12-15_roadmap_steps_2_to_5/checks` holds `job4-publish.txt`, `job4-publish-summary.json`, `job4-publish-script-totals.csv`, `job4-publish-first-seen.csv`, `job4-publish-findings.csv` and `job4-publish-paths.json`. The guest and debit checks are in `job4-guest-api.json`, `job4-approach_859-writes.json`, `job4-carried_fact_875-writes.json`, `job4-debit-test-806.json`, `job4-purse-call-sites.json`, `job4-after-rollback.json` and `job4-live-gift.json`, with the corresponding turn and narrator extracts. The earlier injected limits still apply. No merge, cleanup or Stage 0 work followed.

## Job 4 · December 16 · Fixture fixes held for a warning decision

**The isolated candidate passed 997/997 with zero first-seen findings.** The owner required warning stability outside the five failing scripts. Giving the copied guest separate items also cleared 69 inherited duplicate-ID warnings in 13 other scripts. The fixes remain uncommitted in the `codex/turn-state-check` worktree. Local and remote HEAD remain `526338bcd6a3dd019c68a24266d38e4171a399d3`. The tested tree was `ebc7ecc521050f34f8c518d9a6666b55fac0d68e`. Main remains `01e3f2604a50e917409a5e99f65757961a38cb76`.

### What changed in the tests

Before editing, I reproduced all 16 findings in isolation. The five reports matched the published run byte for byte. The same five scripts now pass. No original behavioural assertion changed. The only edited files in the candidate are `simlib.py`, `tools/sim/coin_direction_806_test.py` and `tools/sim/prepared_talk_485_test.py`.

| Reserved ID | Findings | Verified outcome |
| --- | --- | --- |
| c316 | 1–8 and 13–16 | `stood_beside` assigns each copied pack and equipment item a repeatable ID from the guest ID, position and original ID. The host, random streams and explicit character overrides stay intact. All four approach scenarios use this helper, including line 586. The child process at `questions_gone_860_test.py` lines 198–201 still runs the original approach script with the checker enabled. |
| c317 | 9 | On input 0, the simulated rollback restores the opening 9,900 copper along with the ledger. The 45 received and 20 paid leave no balance change. |
| c318 | 10 | The fixture commits the 30-copper find before the deliberately failed 10-copper purchase. Both saved and live purses held 9,945 before and after that rollback. |
| c319 | 11 | Each gift attempt looks up the current acting character. Both attempts began at 9,945 and reached 9,745. One gift committed and the saved purse held 9,745. |
| c320 | 12 | The test hand-in uses `purse.move` with the issuer and a 77-copper reward. The failed reply left the hand-in committed and both purses at 1,077. No talk operation committed for that reply. |

All 58 scripts with 74 direct helper calls passed in a focused run. No test depended on inheriting the host's IDs from the helper. The deliberate same-ID case in `deal_change_901_test.py` sets `hideS00003` itself at line 730, after copying. An independent review confirmed the guest IDs were distinct and repeatable, the random streams stayed unchanged and the original checks still ran. These were stub tests. The engine, checker, thresholds, runner, game rules, player text and recordings are unchanged.

### The warning difference

The suite went from 1,350 warnings in 73 scripts to 1,281 in 60. The 13 changes outside the five named scripts were all removals. Equipped ID `3ab5b2d1bc` accounts for 63 reports and pack ID `37a0237139` for six. These are repeated observations across inputs. There were no new warnings in those scripts. Every other outside warning matched the published run after normalising the replay process number.

| Script | Previous warnings | Candidate warnings |
| --- | ---: | ---: |
| `ally_by_look_853_test.py` | 4 | 0 |
| `first_notes_851_test.py` | 1 | 0 |
| `first_time_notes_854_test.py` | 1 | 0 |
| `hunt_rules_847_test.py` | 13 | 0 |
| `market_click_c131_test.py` | 2 | 0 |
| `market_customer_c131_test.py` | 12 | 0 |
| `market_turn_c132_test.py` | 1 | 0 |
| `purchase_quote_c182_test.py` | 2 | 0 |
| `question_lets_go_846_test.py` | 1 | 0 |
| `result_narration_c268_test.py` | 18 | 0 |
| `standing_by_863_test.py` | 2 | 0 |
| `transfer_shadow_c166_test.py` | 11 | 0 |
| `work_consent_c147_test.py` | 1 | 0 |

Within the five scripts, `coin_direction_806` still has one explained opening-gap warning. Reversing the stray 25-copper gain reduced the opening gap from +8,910 to +8,885. The 30-copper receipt still explains the entire input change. The remaining four scripts have zero warnings.

### Verification and open items

The isolated four-worker suite took 2,093 seconds. The runner's pass record matches the worktree fingerprint `3f4bcec4f46cfd9f3c89d8948a20fb397b14c972532225c8c9a2fc23347b0a89`. All 76 inputs matched state, outcomes and words across `stub_short` (41), `stub_party` (15) and `stub_fight` (20). The finder census is 60 and the scene actor count is 764. Both `road_rescue_live_inputs_c210` and `town_memory_484` passed unchanged. No recording was re-recorded.

Sampling under the isolated copy's relative `saves/` found the runner lock and output from 24 scripts. They were `budget_data_459_test.py` plus the 27 listed in Job 3 above except `continuity_474_test.py`, `measure_first_475_test.py`, `narrow_reads_641_test.py` and `night_measure_602_test.py`. Sampling can miss brief writes. No changes to those scripts or the owner's saves and logs.

- **Future guest enrolment must give guests their own item IDs.** It must never copy the host's item IDs into the guest record. The fixture fix applies to the guest's copied pack and equipment only.
- **`purse.move` trusts the caller for the character object.** Reacquire the acting character after a rollback or retry. A stale object can still produce a receipt while the active purse stays unchanged.
- The owner must decide whether to accept these 69 warning removals before publishing the five fixes. A merge needs a separate yes. No cleanup or Stage 0 work started.

Local evidence is in `2026-12-15_roadmap_steps_2_to_5/checks`. See `job4-fixtures-red.txt`, `job4-fixture-callers.txt`, `job4-fixture-coins.txt`, `job4-fixture-ids.json`, `job4-fixture-coin_direction_806.json`, `job4-fixture-prepared_talk_485.json` and the `job4-fixture-suite` console, summary, per-script results, warning changes, findings and sampled paths.

## Job 4 · December 16 · Fixture fixes published

The owner accepted the 69 removed warnings. I pushed the five commits below to `codex/turn-state-check` from `526338bc` by a normal fast-forward. The branch is 9 commits ahead of `origin/main` and 0 behind. Main stayed at `01e3f2604a50e917409a5e99f65757961a38cb76`. A merge still needs the owner's yes. No cleanup or Stage 0 work started.

| ID | Commit | Fixture change |
| --- | --- | --- |
| c316 | [`8a9f6cd989d831b0c1e9eb46f5ec881211c07c37`](https://github.com/treystar3/dnd_ai/commit/8a9f6cd989d831b0c1e9eb46f5ec881211c07c37) | Give copied guest items distinct fixture IDs |
| c317 | [`906fb07c0304f76ea89bfc0e15ff1a0e1237d29f`](https://github.com/treystar3/dnd_ai/commit/906fb07c0304f76ea89bfc0e15ff1a0e1237d29f) | Restore the purse on the simulated full rollback |
| c318 | [`eba54a94b817ce7628cbccca5e88eb983a69471f`](https://github.com/treystar3/dnd_ai/commit/eba54a94b817ce7628cbccca5e88eb983a69471f) | Commit the find before the failed purchase |
| c319 | [`b4d98f6fe5a6a66f0224ca619e16938f69cd05a7`](https://github.com/treystar3/dnd_ai/commit/b4d98f6fe5a6a66f0224ca619e16938f69cd05a7) | Reacquire the acting character on every gift attempt |
| c320 | [`8ed4f90b5929ac1b85153ab20b23cc4b5317639e`](https://github.com/treystar3/dnd_ai/commit/8ed4f90b5929ac1b85153ab20b23cc4b5317639e) | Record the simulated hand-in reward through the purse |

The final tree `ebc7ecc521050f34f8c518d9a6666b55fac0d68e` matches the isolated 997/997 pass with zero first-seen findings and 76/76 matching replay inputs. I verified the tree and used that run as directed. There was no rerun or re-recording.

[c316](https://github.com/treystar3/dnd_ai/blob/8ed4f90b5929ac1b85153ab20b23cc4b5317639e/simlib.py#L1134-L1138) assigns `fixture-{actor_id}-{index}-{original_uid}` in pack-then-equipment order. The prefix contains non-hexadecimal characters. [The engine's item mint](https://github.com/treystar3/dnd_ai/blob/8ed4f90b5929ac1b85153ab20b23cc4b5317639e/engine/items.py#L219-L225) draws [hexadecimal digits only](https://github.com/treystar3/dnd_ai/blob/8ed4f90b5929ac1b85153ab20b23cc4b5317639e/engine/streams.py#L83-L86), so those two sets of IDs cannot overlap.

### Remaining inherited warnings

**1,281 inherited warnings remain across 60 scripts.** These counts include repeated observations of the same state across inputs. I grouped the saved diagnostics by what the checker observed at entry and reconciled them with the per-script totals.

| Condition present before the input | Reports |
| --- | ---: |
| Different characters have the same main-hand item ID, `3ab5b2d1bc` | 1,140 |
| Different characters have the same ID in their packs | 120 |
| The live purse differs from the save at entry and receipts explain the full change during the input | 7 |
| The same ID appears twice on the ground | 5 |
| The same character has one ID in both pack and main hand | 3 |
| A carried object names a missing holder | 3 |
| The same ID appears twice in one main-hand slot | 2 |
| The same ID appears twice in one character's keys | 1 |

The largest sources copy player records independently of `stood_beside`. [Physical placement](https://github.com/treystar3/dnd_ai/blob/8ed4f90b5929ac1b85153ab20b23cc4b5317639e/tools/sim/physical_placement_c201_test.py#L23-L27) accounts for 199 main-hand reports, [contested purchases](https://github.com/treystar3/dnd_ai/blob/8ed4f90b5929ac1b85153ab20b23cc4b5317639e/tools/sim/contested_purchase_c179_test.py#L12-L22) for 137 and [physical contracts](https://github.com/treystar3/dnd_ai/blob/8ed4f90b5929ac1b85153ab20b23cc4b5317639e/tools/sim/contract_physical_c209_test.py#L19-L23) for 94. The [ferry setup in declaration binding](https://github.com/treystar3/dnd_ai/blob/8ed4f90b5929ac1b85153ab20b23cc4b5317639e/tools/sim/declaration_binding_c200_test.py#L98-L105) copies the player for Bel and Oda. Its two repeated pack IDs account for 112 of the 120 cross-character pack reports. That script also accounts for 56 main-hand reports. I left these fixtures unchanged.

The source files for this count are `job4-fixture-suite-findings.csv` and `job4-fixture-suite-script-totals.csv` in `2026-12-15_roadmap_steps_2_to_5/checks`.

## Job 4 · December 17 · Merged into main

The owner approved the merge. I verified both tips and the ancestry, merged with two parents and pushed main normally. [Merge `acda4371`](https://github.com/treystar3/dnd_ai/commit/acda43716521a0904ccfe832dc7d48541d3ad503) has the same tree as the isolated 997/997 pass, including zero first-seen findings and 76/76 matching replay inputs. No suite rerun or re-recording.

| Git object | Full hash |
| --- | --- |
| Merge on local and remote main | `acda43716521a0904ccfe832dc7d48541d3ad503` |
| First parent, previous main | `01e3f2604a50e917409a5e99f65757961a38cb76` |
| Second parent, `codex/turn-state-check` | `8ed4f90b5929ac1b85153ab20b23cc4b5317639e` |
| Verified tree | `ebc7ecc521050f34f8c518d9a6666b55fac0d68e` |

The checker branch and worktree remain. After separate approval I would remove the clean `turn-state-check` worktree and its merged local and remote branch. Keep this notes branch, the evidence and unrelated worktrees. Stage 0 awaits the owner.

### Where the inherited IDs came from

The 1,281 warnings in 60 scripts are observations at input boundaries. They include repeated observations of the same ID. I reconciled all of them against the saved suite findings and per-script results. No test, helper, recording, checker or engine change was made for this analysis.

**Main hand, 1,140 observations.** In 1,133, a second record inherited the original equipment ID. The remaining seven are one character renamed only in memory. The shared ID `3ab5b2d1bc` comes from the [stub's starting weapon](https://github.com/treystar3/dnd_ai/blob/acda43716521a0904ccfe832dc7d48541d3ad503/simlib.py#L829). The fixes below preserve the equipment, the amount carried and the tests' ability to detect acting on another character.

**Pack, 120 observations.** Four of the same setups copied the pack as well. Use the same change for both stores on that copy. The counts come from the duplicate ID and its two reported holders.

| Copy site | Pack reports | Smallest test-only change |
| --- | ---: | --- |
| [declaration_binding_c200 L98–105](https://github.com/treystar3/dnd_ai/blob/acda43716521a0904ccfe832dc7d48541d3ad503/tools/sim/declaration_binding_c200_test.py#L98-L105) | 112 | Assign separate IDs to Bel's and Oda's inherited items before saving them. Both ferry arms repeat the two copied IDs, `ae60b153b0086bf4` and `6fc335eac478f09d`, 56 reports each. Leave the player's kit intact. |
| [deed_handover_c204 L22–29](https://github.com/treystar3/dnd_ai/blob/acda43716521a0904ccfe832dc7d48541d3ad503/tools/sim/deed_handover_c204_test.py#L22-L29) | 4 | Give Reed's copied salt and flour new IDs before the snapshot. Keep the quantities and the [job setup](https://github.com/treystar3/dnd_ai/blob/acda43716521a0904ccfe832dc7d48541d3ad503/tools/sim/deed_handover_fixture_c204.py#L13-L19). |
| [shared_actor_c198 L79–84](https://github.com/treystar3/dnd_ai/blob/acda43716521a0904ccfe832dc7d48541d3ad503/tools/sim/shared_actor_c198_test.py#L79-L84) | 2 | Change the guest copy's IDs after the original player has been renamed. Keep the renamed player's saved grain and row checks intact. |
| [support_publication_c199 L31–35](https://github.com/treystar3/dnd_ai/blob/acda43716521a0904ccfe832dc7d48541d3ad503/tools/sim/support_publication_c199_test.py#L31-L35) | 2 | Give the traveler's copy of the planks its own ID. Preserve the worker's lot and both points of view. |

**Proposed change for the guest copies.** Extract the existing [c316 ID loop](https://github.com/treystar3/dnd_ai/blob/acda43716521a0904ccfe832dc7d48541d3ad503/simlib.py#L1134-L1138) into a test helper for a copied character. Give inherited items `fixture-{actor_id}-{index}-{original_uid}` in pack then equipment order. Apply it after assigning the guest ID and before saving or adding purpose-built lots. Preserve deliberate ID collisions, explicit replacements and the host's items. This keeps the tests repeatable and avoids spending a campaign draw. The stored guest tests need real rows, so keep their normal saves and scene creation. Clearing the guests' packs would weaken checks of which character was charged or moved.

- **Shared trial setup** accounts for 150 main-hand reports across seven scripts. Change the non-primary copies once at [prepare_fixture L130–139](https://github.com/treystar3/dnd_ai/blob/acda43716521a0904ccfe832dc7d48541d3ad503/tools/declaration_trial.py#L130-L139). The trial subprocess calls it at [L319](https://github.com/treystar3/dnd_ai/blob/acda43716521a0904ccfe832dc7d48541d3ad503/tools/declaration_trial.py#L319). The other six scripts reach it through [seed_station L19–20](https://github.com/treystar3/dnd_ai/blob/acda43716521a0904ccfe832dc7d48541d3ad503/tools/sim/deed_marks_c204_test.py#L19-L20).
- **Shared seat setup** accounts for the three reports in `contract_lineage_c209` in addition to 94 in `contract_physical_c209`. Change only [seat L19–23](https://github.com/treystar3/dnd_ai/blob/acda43716521a0904ccfe832dc7d48541d3ad503/tools/sim/contract_physical_c209_test.py#L19-L23) for both.
- **Saved JSON copy** accounts for one report. At [off_map_open_736 L58–62](https://github.com/treystar3/dnd_ai/blob/acda43716521a0904ccfe832dc7d48541d3ad503/tools/sim/off_map_open_736_test.py#L58-L62), give the second record its own item IDs before writing the raw row. Keep the test's raw insertion and both off-map locations.
- **Rename in place** accounts for seven reports. At [floor_shown_842 L232–240](https://github.com/treystar3/dnd_ai/blob/acda43716521a0904ccfe832dc7d48541d3ad503/tools/sim/floor_shown_842_test.py#L232-L240), save Vessa back to the existing primary slot after the rename and before combat. There is one character here. [The holdings check](https://github.com/treystar3/dnd_ai/blob/acda43716521a0904ccfe832dc7d48541d3ad503/tools/turn_items.py#L7-L22) otherwise reads the saved player and the renamed live character separately. A scratch probe reproduced the overlap and confirmed that saving the rename removes it.

#### Source index for all 54 reporting scripts

The links name each setup or its call to the shared source above. Counts are per script, so the pack column repeats the four counts already explained. The two c187 fixtures have an additional row-selection issue described below.

| Fixture in tools/sim and source lines | Main hand | Pack | Setup |
| --- | ---: | ---: | --- |
| [physical_placement_c201 L24–26](https://github.com/treystar3/dnd_ai/blob/acda43716521a0904ccfe832dc7d48541d3ad503/tools/sim/physical_placement_c201_test.py#L24-L26) | 199 | 0 | Guest copy |
| [contested_purchase_c179 L20–22](https://github.com/treystar3/dnd_ai/blob/acda43716521a0904ccfe832dc7d48541d3ad503/tools/sim/contested_purchase_c179_test.py#L20-L22) | 137 | 0 | Guest copy |
| [contract_physical_c209 L20–22](https://github.com/treystar3/dnd_ai/blob/acda43716521a0904ccfe832dc7d48541d3ad503/tools/sim/contract_physical_c209_test.py#L20-L22) | 94 | 0 | Guest copy |
| [declaration_binding_c200 L103–105](https://github.com/treystar3/dnd_ai/blob/acda43716521a0904ccfe832dc7d48541d3ad503/tools/sim/declaration_binding_c200_test.py#L103-L105) | 56 | 112 | Guest copy |
| [shared_consequence_c198 L108–113](https://github.com/treystar3/dnd_ai/blob/acda43716521a0904ccfe832dc7d48541d3ad503/tools/sim/shared_consequence_c198_test.py#L108-L113) | 50 | 0 | Guest copy |
| [offer_controls_c205 L50](https://github.com/treystar3/dnd_ai/blob/acda43716521a0904ccfe832dc7d48541d3ad503/tools/sim/offer_controls_c205_test.py#L50) | 45 | 0 | Shared trial setup |
| [pack_observation_c190 L57–60](https://github.com/treystar3/dnd_ai/blob/acda43716521a0904ccfe832dc7d48541d3ad503/tools/sim/pack_observation_c190_test.py#L57-L60) | 40 | 0 | Guest copy |
| [registered_opening_c183 L37–40](https://github.com/treystar3/dnd_ai/blob/acda43716521a0904ccfe832dc7d48541d3ad503/tools/sim/registered_opening_c183_test.py#L37-L40) | 30 | 0 | Guest copy |
| [action_contract_c208 L233–236](https://github.com/treystar3/dnd_ai/blob/acda43716521a0904ccfe832dc7d48541d3ad503/tools/sim/action_contract_c208_test.py#L233-L236) | 29 | 0 | Guest copy |
| [local_journey_authority_c183 L57–59](https://github.com/treystar3/dnd_ai/blob/acda43716521a0904ccfe832dc7d48541d3ad503/tools/sim/local_journey_authority_c183_test.py#L57-L59) | 28 | 0 | Guest copy |
| [purchase_handoff_c197 L87–94](https://github.com/treystar3/dnd_ai/blob/acda43716521a0904ccfe832dc7d48541d3ad503/tools/sim/purchase_handoff_c197_test.py#L87-L94) | 28 | 0 | Guest copy |
| [deed_marks_c204 L85](https://github.com/treystar3/dnd_ai/blob/acda43716521a0904ccfe832dc7d48541d3ad503/tools/sim/deed_marks_c204_test.py#L85), [L160–160](https://github.com/treystar3/dnd_ai/blob/acda43716521a0904ccfe832dc7d48541d3ad503/tools/sim/deed_marks_c204_test.py#L160) | 27 | 0 | Shared trial setup |
| [character_context_c178 L36–38](https://github.com/treystar3/dnd_ai/blob/acda43716521a0904ccfe832dc7d48541d3ad503/tools/sim/character_context_c178_test.py#L36-L38), [L75–77](https://github.com/treystar3/dnd_ai/blob/acda43716521a0904ccfe832dc7d48541d3ad503/tools/sim/character_context_c178_test.py#L75-L77) | 24 | 0 | Guest copy |
| [prepared_offer_turn_c205 L22](https://github.com/treystar3/dnd_ai/blob/acda43716521a0904ccfe832dc7d48541d3ad503/tools/sim/prepared_offer_turn_c205_test.py#L22) | 24 | 0 | Shared trial setup |
| [private_record_c158 L100–102](https://github.com/treystar3/dnd_ai/blob/acda43716521a0904ccfe832dc7d48541d3ad503/tools/sim/private_record_c158_test.py#L100-L102) | 24 | 0 | Guest copy |
| [support_axis_c199 L62–66](https://github.com/treystar3/dnd_ai/blob/acda43716521a0904ccfe832dc7d48541d3ad503/tools/sim/support_axis_c199_test.py#L62-L66) | 24 | 0 | Guest copy |
| [route_policy_c186 L47–49](https://github.com/treystar3/dnd_ai/blob/acda43716521a0904ccfe832dc7d48541d3ad503/tools/sim/route_policy_c186_test.py#L47-L49) | 23 | 0 | Guest copy |
| [rule_offers_c205 L96](https://github.com/treystar3/dnd_ai/blob/acda43716521a0904ccfe832dc7d48541d3ad503/tools/sim/rule_offers_c205_test.py#L96), [L126–126](https://github.com/treystar3/dnd_ai/blob/acda43716521a0904ccfe832dc7d48541d3ad503/tools/sim/rule_offers_c205_test.py#L126) | 21 | 0 | Shared trial setup |
| [keeper_account_c164 L107–109](https://github.com/treystar3/dnd_ai/blob/acda43716521a0904ccfe832dc7d48541d3ad503/tools/sim/keeper_account_c164_test.py#L107-L109) | 20 | 0 | Guest copy |
| [deed_turn_c204 L21](https://github.com/treystar3/dnd_ai/blob/acda43716521a0904ccfe832dc7d48541d3ad503/tools/sim/deed_turn_c204_test.py#L21) | 18 | 0 | Shared trial setup |
| [improv_material_c187 L34–36](https://github.com/treystar3/dnd_ai/blob/acda43716521a0904ccfe832dc7d48541d3ad503/tools/sim/improv_material_c187_test.py#L34-L36) | 18 | 0 | Guest copy |
| [deed_history_c175 L32–37](https://github.com/treystar3/dnd_ai/blob/acda43716521a0904ccfe832dc7d48541d3ad503/tools/sim/deed_history_c175_test.py#L32-L37) | 16 | 0 | Guest copy |
| [owned_act_c187 L21–23](https://github.com/treystar3/dnd_ai/blob/acda43716521a0904ccfe832dc7d48541d3ad503/tools/sim/owned_act_c187_test.py#L21-L23) | 15 | 0 | Guest copy |
| [chalk_door_c119 L63–66](https://github.com/treystar3/dnd_ai/blob/acda43716521a0904ccfe832dc7d48541d3ad503/tools/sim/chalk_door_c119_test.py#L63-L66) | 14 | 0 | Guest copy |
| [interpreter_context_c160 L84–86](https://github.com/treystar3/dnd_ai/blob/acda43716521a0904ccfe832dc7d48541d3ad503/tools/sim/interpreter_context_c160_test.py#L84-L86) | 13 | 0 | Guest copy |
| [purchase_dispatch_c182 L31–33](https://github.com/treystar3/dnd_ai/blob/acda43716521a0904ccfe832dc7d48541d3ad503/tools/sim/purchase_dispatch_c182_test.py#L31-L33) | 10 | 0 | Guest copy |
| [declaration_question_c200 L86–88](https://github.com/treystar3/dnd_ai/blob/acda43716521a0904ccfe832dc7d48541d3ad503/tools/sim/declaration_question_c200_test.py#L86-L88) | 9 | 0 | Guest copy |
| [feature_observation_c157 L38–40](https://github.com/treystar3/dnd_ai/blob/acda43716521a0904ccfe832dc7d48541d3ad503/tools/sim/feature_observation_c157_test.py#L38-L40) | 9 | 0 | Guest copy |
| [selective_offer_c206 L26](https://github.com/treystar3/dnd_ai/blob/acda43716521a0904ccfe832dc7d48541d3ad503/tools/sim/selective_offer_c206_test.py#L26), [L151–151](https://github.com/treystar3/dnd_ai/blob/acda43716521a0904ccfe832dc7d48541d3ad503/tools/sim/selective_offer_c206_test.py#L151) | 9 | 0 | Shared trial setup |
| [quarry_replay_c121 L28–30](https://github.com/treystar3/dnd_ai/blob/acda43716521a0904ccfe832dc7d48541d3ad503/tools/sim/quarry_replay_c121_test.py#L28-L30) | 8 | 0 | Guest copy |
| [floor_shown_842 L232–240](https://github.com/treystar3/dnd_ai/blob/acda43716521a0904ccfe832dc7d48541d3ad503/tools/sim/floor_shown_842_test.py#L232-L240) | 7 | 0 | Rename in place |
| [lodging_opening_c154 L41–43](https://github.com/treystar3/dnd_ai/blob/acda43716521a0904ccfe832dc7d48541d3ad503/tools/sim/lodging_opening_c154_test.py#L41-L43) | 7 | 0 | Guest copy |
| [declaration_trial_c200 L19](https://github.com/treystar3/dnd_ai/blob/acda43716521a0904ccfe832dc7d48541d3ad503/tools/sim/declaration_trial_c200_test.py#L19) | 6 | 0 | Shared trial setup |
| [deed_handover_c204 L26–28](https://github.com/treystar3/dnd_ai/blob/acda43716521a0904ccfe832dc7d48541d3ad503/tools/sim/deed_handover_c204_test.py#L26-L28) | 5 | 4 | Guest copy |
| [grounded_inspection_c161 L204–206](https://github.com/treystar3/dnd_ai/blob/acda43716521a0904ccfe832dc7d48541d3ad503/tools/sim/grounded_inspection_c161_test.py#L204-L206) | 5 | 0 | Guest copy |
| [declaration_play_c200 L58–60](https://github.com/treystar3/dnd_ai/blob/acda43716521a0904ccfe832dc7d48541d3ad503/tools/sim/declaration_play_c200_test.py#L58-L60) | 4 | 0 | Guest copy |
| [displayed_price_c195 L103–105](https://github.com/treystar3/dnd_ai/blob/acda43716521a0904ccfe832dc7d48541d3ad503/tools/sim/displayed_price_c195_test.py#L103-L105) | 4 | 0 | Guest copy |
| [improvised_effect_c181 L97–99](https://github.com/treystar3/dnd_ai/blob/acda43716521a0904ccfe832dc7d48541d3ad503/tools/sim/improvised_effect_c181_test.py#L97-L99) | 4 | 0 | Guest copy |
| [lodging_room_use_c154 L93–96](https://github.com/treystar3/dnd_ai/blob/acda43716521a0904ccfe832dc7d48541d3ad503/tools/sim/lodging_room_use_c154_test.py#L93-L96) | 4 | 0 | Guest copy |
| [purchase_pane_c182 L196–198](https://github.com/treystar3/dnd_ai/blob/acda43716521a0904ccfe832dc7d48541d3ad503/tools/sim/purchase_pane_c182_test.py#L196-L198) | 4 | 0 | Guest copy |
| [contract_lineage_c209 L45](https://github.com/treystar3/dnd_ai/blob/acda43716521a0904ccfe832dc7d48541d3ad503/tools/sim/contract_lineage_c209_test.py#L45) | 3 | 0 | Shared seat setup |
| [ferry_order_c200 L24–26](https://github.com/treystar3/dnd_ai/blob/acda43716521a0904ccfe832dc7d48541d3ad503/tools/sim/ferry_order_c200_test.py#L24-L26) | 3 | 0 | Guest copy |
| [lodging_guest_c154 L21–23](https://github.com/treystar3/dnd_ai/blob/acda43716521a0904ccfe832dc7d48541d3ad503/tools/sim/lodging_guest_c154_test.py#L21-L23) | 3 | 0 | Guest copy |
| [object_work_c155 L175–178](https://github.com/treystar3/dnd_ai/blob/acda43716521a0904ccfe832dc7d48541d3ad503/tools/sim/object_work_c155_test.py#L175-L178) | 3 | 0 | Guest copy |
| [physical_presence_c177 L86–90](https://github.com/treystar3/dnd_ai/blob/acda43716521a0904ccfe832dc7d48541d3ad503/tools/sim/physical_presence_c177_test.py#L86-L90) | 3 | 0 | Guest copy |
| [arc_owner_c202 L18–21](https://github.com/treystar3/dnd_ai/blob/acda43716521a0904ccfe832dc7d48541d3ad503/tools/sim/arc_owner_c202_test.py#L18-L21) | 2 | 0 | Guest copy |
| [meal_choice_c273 L157–161](https://github.com/treystar3/dnd_ai/blob/acda43716521a0904ccfe832dc7d48541d3ad503/tools/sim/meal_choice_c273_test.py#L157-L161) | 2 | 0 | Guest copy |
| [shared_actor_c198 L82–84](https://github.com/treystar3/dnd_ai/blob/acda43716521a0904ccfe832dc7d48541d3ad503/tools/sim/shared_actor_c198_test.py#L82-L84) | 2 | 2 | Guest copy |
| [support_publication_c199 L33–35](https://github.com/treystar3/dnd_ai/blob/acda43716521a0904ccfe832dc7d48541d3ad503/tools/sim/support_publication_c199_test.py#L33-L35) | 2 | 2 | Guest copy |
| [actor_reactions_c180 L27–30](https://github.com/treystar3/dnd_ai/blob/acda43716521a0904ccfe832dc7d48541d3ad503/tools/sim/actor_reactions_c180_test.py#L27-L30) | 1 | 0 | Guest copy |
| [holding_move_c269 L306–309](https://github.com/treystar3/dnd_ai/blob/acda43716521a0904ccfe832dc7d48541d3ad503/tools/sim/holding_move_c269_test.py#L306-L309) | 1 | 0 | Guest copy |
| [lodging_quest_panel_c154 L44–46](https://github.com/treystar3/dnd_ai/blob/acda43716521a0904ccfe832dc7d48541d3ad503/tools/sim/lodging_quest_panel_c154_test.py#L44-L46) | 1 | 0 | Guest copy |
| [off_map_open_736 L58–62](https://github.com/treystar3/dnd_ai/blob/acda43716521a0904ccfe832dc7d48541d3ad503/tools/sim/off_map_open_736_test.py#L58-L62) | 1 | 0 | Saved JSON copy |
| [spoken_destination_c183 L57–59](https://github.com/treystar3/dnd_ai/blob/acda43716521a0904ccfe832dc7d48541d3ad503/tools/sim/spoken_destination_c183_test.py#L57-L59) | 1 | 0 | Guest copy |
| **Total** | **1,140** | **120** | |

### Could normal play produce these warnings?

**All 1,281 reports trace to test setup or state that the test deliberately carried into an input.** I found a real way to overwrite a character row through the engine API when a caller bypasses dispatch. I reproduced it with valid, distinct item IDs. The current game gives a player no route to that unbound guest call.

**The two largest groups.** [Load and creation](https://github.com/treystar3/dnd_ai/blob/acda43716521a0904ccfe832dc7d48541d3ad503/main.py#L167-L182) read the existing primary character or save one newly created character. [The game loop](https://github.com/treystar3/dnd_ai/blob/acda43716521a0904ccfe832dc7d48541d3ad503/main.py#L198-L207) opens one scene and uses its actor for the screen. [CampaignSession.scene](https://github.com/treystar3/dnd_ai/blob/acda43716521a0904ccfe832dc7d48541d3ad503/engine/session.py#L135-L152) requires an existing row for another character. It can read a previously copied record. It does not enrol a guest by copying a host. [Item minting](https://github.com/treystar3/dnd_ai/blob/acda43716521a0904ccfe832dc7d48541d3ad503/engine/items.py#L219-L225) checks [live and saved holdings](https://github.com/treystar3/dnd_ai/blob/acda43716521a0904ccfe832dc7d48541d3ad503/storage/campaign.py#L703-L720) for collisions. A direct deep copy skips minting. A pre-existing bad save would still carry its old IDs.

**A real save-row hazard behind three of the other 21 reports.** Two reports show the same weapon twice under a single character name, once for Sora and once for Erlen. The third names the missing holder of the copper seal. After reopening, [improv_material_c187 L81–86](https://github.com/treystar3/dnd_ai/blob/acda43716521a0904ccfe832dc7d48541d3ad503/tools/sim/improv_material_c187_test.py#L81-L86) and [owned_act_c187 L90–96](https://github.com/treystar3/dnd_ai/blob/acda43716521a0904ccfe832dc7d48541d3ad503/tools/sim/owned_act_c187_test.py#L90-L96) call a guest operation directly. [Operation commit](https://github.com/treystar3/dnd_ai/blob/acda43716521a0904ccfe832dc7d48541d3ad503/scenes/world.py#L1830) saves its player without a slot argument. [save_player](https://github.com/treystar3/dnd_ai/blob/acda43716521a0904ccfe832dc7d48541d3ad503/storage/campaign.py#L784-L814) uses the active slot, which [defaults to the first player](https://github.com/treystar3/dnd_ai/blob/acda43716521a0904ccfe832dc7d48541d3ad503/storage/campaign.py#L334). In these saves [versioned actor rows](https://github.com/treystar3/dnd_ai/blob/acda43716521a0904ccfe832dc7d48541d3ad503/storage/campaign.py#L726-L738) were off. The guest overwrites the primary row, leaving two guest records. The seal assigned to the primary character during that operation then has no saved holder.

In an isolated stub campaign, I gave Erlen a distinct weapon ID first. The unbound operation changed the two saved identities from `player, erlen` to `erlen, erlen`. The duplicate and missing holder persisted after reopening. Wrapping the same transfer in [store.character_rows(guest_id)](https://github.com/treystar3/dnd_ai/blob/acda43716521a0904ccfe832dc7d48541d3ad503/storage/campaign.py#L678-L692) preserved both rows and cleared both reports. The smallest test correction is to bind the guest row and check it exists around both direct operations, in addition to separating copied IDs. Replacing the weapon ID alone cannot fix a wrong-row write.

[WorldScene.run](https://github.com/treystar3/dnd_ai/blob/acda43716521a0904ccfe832dc7d48541d3ad503/scenes/world.py#L1285-L1292) and [WorldScene.play](https://github.com/treystar3/dnd_ai/blob/acda43716521a0904ccfe832dc7d48541d3ad503/scenes/world.py#L1564-L1573) use [customer_rows](https://github.com/treystar3/dnd_ai/blob/acda43716521a0904ccfe832dc7d48541d3ad503/scenes/world.py#L1503-L1511) to select a saved guest. In a separate control, a stub guest submitted “I look around.” through `play`. All seven guest saves went to Erlen's slot. After reopening, both characters remained and the host still held the seal. These are scratch storage and dispatch checks. They do not establish that a player encountered a misleading reply.

**The remaining 18 reports**

| Reports | Source and live comparison |
| ---: | --- |
| 7 | Opening purse gaps. [coin_direction_806 L91–96](https://github.com/treystar3/dnd_ai/blob/acda43716521a0904ccfe832dc7d48541d3ad503/tools/sim/coin_direction_806_test.py#L91-L96) sets the purse before the test moves. [own_words_845 L116–120](https://github.com/treystar3/dnd_ai/blob/acda43716521a0904ccfe832dc7d48541d3ad503/tools/sim/own_words_845_test.py#L116-L120) resets it at [L487](https://github.com/treystar3/dnd_ai/blob/acda43716521a0904ccfe832dc7d48541d3ad503/tools/sim/own_words_845_test.py#L487-L490). [grounded_coins](https://github.com/treystar3/dnd_ai/blob/acda43716521a0904ccfe832dc7d48541d3ad503/data/replay/scenes.yaml#L167-L170) supplies 500 to [the acceptance setup](https://github.com/treystar3/dnd_ai/blob/acda43716521a0904ccfe832dc7d48541d3ad503/tools/acceptance.py#L92-L101). [shared_actor_c198 L37–44](https://github.com/treystar3/dnd_ai/blob/acda43716521a0904ccfe832dc7d48541d3ad503/tools/sim/shared_actor_c198_test.py#L37-L44) deliberately leaves seven copper unsaved twice. [whole_plan_849 L96–97](https://github.com/treystar3/dnd_ai/blob/acda43716521a0904ccfe832dc7d48541d3ad503/tools/sim/whole_plan_849_test.py#L96-L97) sets 5,000 ahead of two reported inputs. [All seven have zero unexplained change](https://github.com/treystar3/dnd_ai/blob/acda43716521a0904ccfe832dc7d48541d3ad503/tools/turn_purse.py#L211-L220) during the input. [purse.move](https://github.com/treystar3/dnd_ai/blob/acda43716521a0904ccfe832dc7d48541d3ad503/engine/purse.py#L165-L166) records the receipt and changes the supplied character. A caller can create an opening gap by handing over unsaved edits. None of these seven shows a missing payment in play. |
| 5 | [by_name_c307 L225–249](https://github.com/treystar3/dnd_ai/blob/acda43716521a0904ccfe832dc7d48541d3ad503/tools/sim/by_name_c307_test.py#L225-L249) and [by_name_c307 L253–270](https://github.com/treystar3/dnd_ai/blob/acda43716521a0904ccfe832dc7d48541d3ad503/tools/sim/by_name_c307_test.py#L253-L270) repeatedly insert a torch with ID `light` in the same campaign after drops. [An ordinary drop](https://github.com/treystar3/dnd_ai/blob/acda43716521a0904ccfe832dc7d48541d3ad503/scenes/inventory_actions.py#L833-L840) removes the lot or [splits it with a new ID](https://github.com/treystar3/dnd_ai/blob/acda43716521a0904ccfe832dc7d48541d3ad503/engine/inventory.py#L666-L680) before placing it. The checker follows the existing excess copies as their locations change. |
| 3 | [by_name_c307 L93](https://github.com/treystar3/dnd_ai/blob/acda43716521a0904ccfe832dc7d48541d3ad503/tools/sim/by_name_c307_test.py#L93) constructs raw material before [opening the campaign and replacing its pack](https://github.com/treystar3/dnd_ai/blob/acda43716521a0904ccfe832dc7d48541d3ad503/tools/sim/by_name_c307_test.py#L53-L60). A probe reproduced `3ab5b2d1bc` on both the outside material and [the fresh character](https://github.com/treystar3/dnd_ai/blob/acda43716521a0904ccfe832dc7d48541d3ad503/simlib.py#L972-L981). Minting the material inside that campaign yielded `469f45b126`. The [live collision check](https://github.com/treystar3/dnd_ai/blob/acda43716521a0904ccfe832dc7d48541d3ad503/engine/session.py#L51-L64) needs an open session. [Equipping and removing gear](https://github.com/treystar3/dnd_ai/blob/acda43716521a0904ccfe832dc7d48541d3ad503/engine/equipment.py#L65-L83) move the item between stores. |
| 2 | [improv_material_c187 L40–43](https://github.com/treystar3/dnd_ai/blob/acda43716521a0904ccfe832dc7d48541d3ad503/tools/sim/improv_material_c187_test.py#L40-L43) and [improv_material_c187 L82–85](https://github.com/treystar3/dnd_ai/blob/acda43716521a0904ccfe832dc7d48541d3ad503/tools/sim/improv_material_c187_test.py#L82-L85) supply `other-owner-private-code` with no saved holder. [objects.take](https://github.com/treystar3/dnd_ai/blob/acda43716521a0904ccfe832dc7d48541d3ad503/engine/objects.py#L239-L255) trusts the supplied ID. [Normal pickup](https://github.com/treystar3/dnd_ai/blob/acda43716521a0904ccfe832dc7d48541d3ad503/scenes/inventory_actions.py#L745-L764) passes the acting character. An arbitrary API caller can create this fault. |
| 1 | [key_identity_c267 L173–186](https://github.com/treystar3/dnd_ai/blob/acda43716521a0904ccfe832dc7d48541d3ad503/tools/sim/key_identity_c267_test.py#L173-L186) deliberately saves two legacy keys with one quest ID. [Release](https://github.com/treystar3/dnd_ai/blob/acda43716521a0904ccfe832dc7d48541d3ad503/engine/quests.py#L154-L160) preserves ambiguous keys, so an existing duplicate can survive real play. [New parcels](https://github.com/treystar3/dnd_ai/blob/acda43716521a0904ccfe832dc7d48541d3ad503/scenes/guild_actions.py#L436-L441) use [a free key ID](https://github.com/treystar3/dnd_ai/blob/acda43716521a0904ccfe832dc7d48541d3ad503/scenes/inventory_actions.py#L464-L475). Keep this test case intact. |

The figures come from `job4-fixture-suite-findings.csv` and `job4-fixture-suite-script-totals.csv` in the evidence folder named above. This is a source review with isolated stub probes. No live model was run. The proposed fixture changes remain unimplemented.

## Job 5 · December 17 · Isolated suite stopped publication

**996/998 passed.** Two scripts failed and the two proposed corrections await the owner. Codex left the Job 5 changes uncommitted on `codex/job5-fixtures-and-guest-saves`, based on `acda43716521a0904ccfe832dc7d48541d3ad503`. The isolated copy tested tree `c13dfc972bf2912ebbbf6d5230ad9dc18bb13331`. The code branch has no remote tip. Main stayed at `acda4371`. No merge or Stage 0 work started.

### Failures and decisions

1. **[reader_numbers_844, lines 403–427](https://github.com/treystar3/dnd_ai/blob/acda43716521a0904ccfe832dc7d48541d3ad503/tools/sim/reader_numbers_844_test.py#L403-L427)** swaps an unsaved second character into the host scene and runs both through one physical save row. The guest's wait was interpreted as waiting until night. The guest saw “How long?” The host's “3” became a look and left the guest's question open. When the guest tried “3” at line 423, c329 found no saved row for `another` and raised `StalePlayer` before the answer could commit or reach narration. The failed scratch database contains only `player`. This fixture needs separate rows. It has no dependency on shared item IDs. The proposed correction saves the second character under its own ID immediately after `stood_beside`, keeping every original assertion. This setup falls outside the approved 54-script index.
2. **[rollback_declared_720, lines 81–88](https://github.com/treystar3/dnd_ai/blob/acda43716521a0904ccfe832dc7d48541d3ad503/tools/sim/rollback_declared_720_test.py#L81-L88)** caught a c329 implementation error. I moved the reloads into `_reload_after_operation`. The existing check inspects `WorldScene.give_back` itself for the player, combat, residents and present characters. Its runtime rollback cases passed. The proposed correction keeps the row binding around those reads inside `give_back` and removes the helper. Leave the test unchanged.

Both failing scripts remain unchanged. The next step after approval is to verify both corrections and run the complete suite again in a fresh isolated copy before committing the separate changes. No checker threshold, player wording, save format or recording changed.

### Approved cleanup

Remote main matched `acda4371` and contained the checker tip `8ed4f90b` and both earlier tips. I removed the clean turn-state-check and live-fault-fixes worktrees and local branches. The B4 worktree and local branch were already absent. I deleted the three merged remote branches and kept the notes, other branches, worktrees and evidence. The verified archive `turn-state-check-ignored-test-output.zip` preserves 13 ignored outputs from the checker checkout.

### Candidate changes

The 60 affected scripts on the unmodified base reproduced all 1,281 inherited warnings. Only four scratch campaign names changed with the replay process ID. The count below attributes each removed warning once. The test changes and the engine guard have separate candidate trees.

| Part | ID | Change | Removed |
| --- | --- | --- | ---: |
| A | c321 | Reuse the c316 ID loop in the guest helper, 45 direct copies in 44 scripts and the shared declaration setup. | 1,252 |
| A | c322 | Save the renamed primary before the floor fight. | 7 |
| A | c323 | Give the off-map traveller distinct gear while retaining the raw second row. | 1 |
| A | c324 | Return the same dropped torch between readings and assign pre-open down an independent ID. | 8 |
| A | c325 | Save the pane charges before the typed coin test. | 1 |
| A | c326 | Save the reset purse before the own-words sale. | 1 |
| A | c327 | Include the declared purse in the first acceptance scene save. | 1 |
| A | c328 | Save the whole-plan audit balance before dispatch. | 2 |
| B | c329 | Reject operations opened in the wrong row and restore the opening character on retry. | 0 |
| B | c330 | Bind both direct c187 custody transfers and check the host after reopening. | 3 |
| B | c331 | Give the sextant's private holder a saved character. | 2 |

The helper derives copied pack and equipment IDs from the guest ID, position and source ID. The `fixture-` prefix falls outside the engine's hexadecimal stream and no draws are spent. The shared trial setup serves seven scripts and the contract seat serves two. The four pack fixtures are declaration_binding_c200, deed_handover_c204, shared_actor_c198 and support_publication_c199. All 54 indexed scripts passed. None depended on shared IDs. The owner included the five setup purse gaps and two missing private holders. The syntax comparison found the original assertions and checks intact.

### Guest row evidence

The failing direct-operation test showed `erlen` replacing `player`. Binding the actor alone still allowed a write inside the operation to overwrite the host. A host operation inside the guest binding also overwrote the wrong character. I chose refusal because redirecting only the last save would leave the earlier write in place. The transaction rolls back on a wrong row and records the failure. An unavailable or replaced guest stops before the body runs. The rollback code uses the ID from entry, even if the failed body changed it or had to pause to ask the model.

The nine c329 tests pass, including early writes, a model-answer retry, changed IDs, stale bindings, a valid guest and a renamed primary. Each additional failure reproduced before its correction. Both c187 scripts first failed with the guard alone. They passed once their transfers bound the guest row. Saving the private holder removed their last two warnings.

A blind reader used the stub. Lin used one of two meals and typed “I drop my rope.” The reader chose drop and rope. Operation `7740cb984f45` committed for Lin. The narration facts said the rope lay on the ground. The ledger showed “Left here: rope. Items left behind vanish after 3 days.” All nine operations identified Lin. Reopening showed one meal, the rope on the ground and a byte-identical host. The reviewer independently reproduced and rechecked the rollback and stale-row cases.

**Separate caller risk.** A caller that deliberately switches the binding inside a valid guest operation can save the guest into the host row before switching back. The operation's opening and closing checks cannot police such an intermediate write. No ordinary caller doing that was found. A fixture binding only a row also keeps the existing empty operation actor. Normal submitted play binds both actor and row.

### Evidence and three remaining warnings

The isolated four-worker suite ran for 2,218 seconds. All 76 golden inputs matched, with 41 short, 15 party and 20 fight. The finder count was 60 and the scene actor count was 764. The road rescue test passed. The checker reported zero first-seen findings. It removed 1,278 warnings and added none.

| Script | Input | Why it remains |
| --- | --- | --- |
| key_identity_c267 | 1 | A sealed letter and quest tag deliberately share `quest_9f45b126`. Both must survive abandonment and reopening. This file stayed untouched. |
| shared_actor_c198 travel | 2 | The live purse holds 1,007 copper against 1,000 saved. The travel refresh must preserve the independent seven copper. This input adds no unexplained amount. |
| shared_actor_c198 unrelated | 2 | The same seven unsaved copper must survive `#places`. The unexplained change during the input is zero. |

The relative `saves/` sample in the isolated copy saw the runner lock, `budget_data_459_test.py` and the 27 scripts listed in Job 3 except `measure_first_475_test.py` and `night_measure_602_test.py`. Source inspection also found `rollback_declared_720_test.py` writing relative turn logs. Sampling can miss short-lived files. I left these paths unchanged.

The folder `2026-12-17_roadmap_job_5/checks` holds `job5-verified.txt`, its summary, per-script totals, findings, warning comparison, paths, the candidate patch and tree list. The two earlier runs in `job5-suite.txt` and `job5-final.txt` stopped on superseded copies during review. The baseline is `job5-red.txt`. The guest, retry, owner, stale and custody probes record the red and green results. The failed scripts have separate output files and `reader-numbers-844-before.json` holds the saved row IDs and the last two completed turns. No live model ran.

## Job 5 · December 17 · Fixture corrections and publication stop

**Two blockers remain.** The isolated run passed 997/998 and the new owner check can end a sitting. The Job 5 branch remains local and uncommitted on `codex/job5-fixtures-and-guest-saves`. HEAD and `origin/main` both hold `acda43716521a0904ccfe832dc7d48541d3ad503`, zero commits ahead and zero behind. No code or notes were pushed in this continuation. Stage 0 remains on hold.

**Candidate tree** `d254f852b9a466578a706bf1b4b8d7c0088ed1d9`. The old worktree was absent at the start. I recreated it on the existing branch, applied the prior evidence patch and verified the 55 starting files byte for byte against the prior isolated candidate. The new 66-file candidate includes the two approved corrections and the additional fixtures below. The final copy and the worktree had identical suite fingerprints. All 2,142 existing checks in the edited files survived the comparison.

### Suite outcome

The previous two failures passed. The single new failure was [nights_529_test.py, lines 62–74](https://github.com/treystar3/dnd_ai/blob/acda43716521a0904ccfe832dc7d48541d3ad503/tools/sim/nights_529_test.py#L62-L74). All three fake-runtime runs reached their two-turn limit. All three server logs reported loading, all three runs closed, and the test's recording replayed. The launch list contained only two chat launches on ports 52777 and 52778. The test expects three launches and three distinct ports. The test cleans its temporary layout at line 205, so the missing entry is unexplained. This script was unchanged. I stopped without a rerun.

The 2,224-second run had zero first-seen findings and exactly the previous three warnings, compared line by line. They are the intentional legacy key collision and the two independent seven-copper changes listed above. Replays matched all 76 inputs, with 41 short, 15 party and 20 fight. The finder and scene actor censuses were 60 and 764. The road rescue test passed and no golden changed.

### StalePlayer on the input paths

The exception handler in `WorldScene.operation` handles `StalePlayer` once the operation exists. The new c329 check in `scenes/world.py` also runs before one exists. A stale record at this point can leave the entire sitting. I exercised the main paths on isolated saves with stub inputs. I deliberately changed a saved record while its scene was still holding the earlier identity. This models stale state. It establishes the behavior of those entry points without claiming an ordinary command renames characters.

| Path | What catches it | What reaches the player |
| --- | --- | --- |
| A saved guest's ID differs from the one in its row at admission | `customer_rows` and `character_rows` reject the binding at `world.py` 1288–1290 and 1567–1571. No exception is needed. | `run` returns before opening. `play` shows “That is no longer on offer.” The menu command returns false. |
| An already open operation fails its current-player check | The transaction rolls back in `storage/campaign.py` 473–480. `world.py` 1914–1919 calls `abandon` and `give_back`. The input closes at 1494–1498 and 1647–1654. | A wholly failed turn or command uses the existing retry line. I saw “Not quite. Say it once more.” on a look and “Nothing happens. Try that again.” on the command and pane. A partial turn uses the existing partial result. The world opening failure is recorded silently. |
| Unresolvable renamed primary before the operation opens | With the default settings `customer_rows` can fall through at 1511. The guard at 1795 raises and the `op is None` branch at 1915–1916 re-raises. No scene-level handler catches it. | No retry or narration. The session ends through the outer handling below. |
| A rollback cannot resolve the owner it must reload | `give_back` can raise at 2651 during exception handling. The sibling handler in `operation` cannot catch an exception raised in another handler. | Same outer failure if reached. This follows from the code. The stale-entry tests fail earlier. |
| Versioned saves outside the operation | `save_player` calls `require_current_player` at `storage/campaign.py` 789–790, which raises at 771. Opening at `world.py` 1330, quit at 1306 and return to menu at 1679 have no local catch. | An intervening save ended all three tested paths. The menu had already printed “Saved.” before its last write. |

**Default-settings reproduction.** Save the first character as `erlen` in the first physical row, reopen the scene, then save that same row as `other` through a separately loaded record. With the scene still acting as `erlen`, the following six calls raised and preserved the newer row and input count across reopening.

- Opening a sitting through `run` → `opening` → `_open_character` → `open_world` → `operation`.
- Responding to the prompt in `run` with a look after changing the row during the prompt.
- A typed look in `play` → `turn` → `asked_operation` → `operation`.
- `#places`, `#menu` and a character pane selection through `play` → `command_input` → `asked_operation` → `operation`.

The `#useitem` control always looked up the character and showed the existing offer refusal. On the same six stale cases the base tree silently replaced the newer identity with the old one. The candidate preserves it, but the session still ends.

**Outer handling.** The actor binding restores its context and propagates the error. In `main.py` 207–215 the session closes in `finally`. The generic handler in `main.guarded` at 241–252 logs it. The GUI sets the bridge failure flag, reports that the game must stop and that the save is current up to that point, points to the crash log and prints a traceback. The terminal re-raises. I checked both with the existing guard and a simulated GUI bridge.

**Separate pre-existing risk.** I simulated a newer name saved for the same character just before the opening, quit and menu writes. On both `acda4371` and the candidate, versioned storage preserved the newer name and raised. Without version checking, both trees silently overwrote the newer name on all three paths. The host stayed unchanged. This requires the staged intervening write and does not establish that another ordinary player changed a live save. The earlier hazard of deliberately switching to another row inside a valid operation remains recorded only.

**Rollback proof.** `test_binding_the_actor_alone_cannot_commit_an_early_save_to_the_host` in `tools/sim/guest_operation_c329_test.py` writes the changed guest record inside the transaction. `check_refusal` compares both raw saved rows, requires a rolled-back operation with a row failure and verifies that the operation ID has no durable record. The direct guest test repeats the comparison after reopening. Four additional probes confirmed a provisional write was visible inside the transaction before a real stale-version check rejected it. No failed operation or provisional name survived. The world opening continued with its own later work.

### Fixture corrections

The scan covered 1,095 Python files under `tools`, including scene and actor assignments, inner character swaps and the shared setup functions. Fourteen swaps across eleven fixtures now start with a saved guest. I reproduced the missing row in each fixture before correcting it. For direct calls I bound the appropriate row for the duration. The independent check found all 524 original assertions and checks in those files intact. It also found the inner swap in `regard_480` and verified the correction. The unregistered buyer in `market_customer_c131` and the deliberately unsaved seat in `holding_move_c269` remain negative controls. No other accidental swap was found.

| Reserved ID | Script | Situation |
| --- | --- | --- |
| c333 | reader_numbers_844 | Answering the guest's wait question |
| c334 | actor_632 | Changing the active record for party and combat services |
| c335 | addressing_forms_841 | Each speaker's knowledge of names |
| c336 | approach_859 | Both guild desk readings |
| c337 | mentor_addressed_840 | Vessa's conversation |
| c338 | observation_answers_c125 | Switching the observer on the actor |
| c339 | refused_thing_839 | Direct guest theft and refusal |
| c340 | repair_keeps_843 | The stopped turn |
| c341 | sought_ruled_882 | The guest's searches, previously saved in the host row |
| c342 | wage_agreement_c101 | The second worker's answer |
| c343 | regard_480 | Bel Hart's first meeting and the second character's visit |

The separate save audit holds c332. The c329 correction keeps the reloads directly in `WorldScene.give_back` under the guest binding. `rollback_declared_720_test.py` is unchanged. The only runtime file changed in Part B is `scenes/world.py`, 42 added lines and 28 removed against main. The main changes are the operation guard, the actor ID passed through failure and retry, and the bound reload. No code addresses the deliberate nested switch. No save format, checker, recording or player line changed.

### Evidence

`2026-12-17_roadmap_job_5/checks` holds `job5-rows.txt`, its summary, script totals, findings, warning comparison, sampled paths, assignment scan, candidate patch and per-change tree list. `job5-corrected.txt` was superseded when the independent reader located the inner character swap. The two swap probes and the separate regard probes preserve the failing and corrected cases. The full suite used the actual candidate, without the scratch assertions.

The failed test output is `job5-nights-529-failure.txt`. Compare `job5-baseline-entries.json` with `job5-candidate-entries.json` and `job5-baseline-outside.json` with `job5-candidate-outside.json`. `job5-stale-at-entry.json`, `job5-live-active.json` and `job5-error-ui.json` cover the refusal, rollback and terminal or GUI outcomes. No live model ran.

The sample saw the suite lock and relative `saves/` paths from 25 scripts in the isolated copy. These are `budget_data_459_test.py` and the Job 3 list except `continuity_474_test.py`, `measure_first_475_test.py` and `narrow_reads_641_test.py`. The sample can miss short-lived files. No path changes were made.

## Job 5 · December 18 · Published for review

**The owner cleared both publication stops.** The remote branch `codex/job5-fixtures-and-guest-saves` now points to [`4abf0ae01fa5f6a780d6cfd1c392c8e70d2ec860`](https://github.com/treystar3/dnd_ai/commit/4abf0ae01fa5f6a780d6cfd1c392c8e70d2ec860), 22 commits ahead of `origin/main` and 0 behind. Main stayed at `acda43716521a0904ccfe832dc7d48541d3ad503`. The committed tree `d254f852b9a466578a706bf1b4b8d7c0088ed1d9` matches the tested candidate exactly. All 22 intermediate trees matched the saved sequence. The fixture commits precede the operation guard and its two dependent fixtures. The separate save audit holds c332.

| Part | ID | Commit | Change |
| --- | --- | --- | --- |
| A | c321 | [`dc16a9963f`](https://github.com/treystar3/dnd_ai/commit/dc16a9963fed88521ed8c5b9786ec47f4034c0ab) | Give copied guest equipment and packs their own IDs |
| A | c322 | [`051662d9c7`](https://github.com/treystar3/dnd_ai/commit/051662d9c7e1e392d7f090a2c0591da78d88ae2f) | Save the renamed primary before the floor fight |
| A | c323 | [`a6df1558f3`](https://github.com/treystar3/dnd_ai/commit/a6df1558f3f4fdc9b1157fbbfe2ae2229db87f8a) | Separate the off-map traveller's belongings |
| A | c324 | [`bcaa477729`](https://github.com/treystar3/dnd_ai/commit/bcaa4777295a590ab3deb8594771b19635c2887b) | Reuse the dropped torch between binder readings |
| A | c325 | [`c3cd1631c2`](https://github.com/treystar3/dnd_ai/commit/c3cd1631c211f9463369fe1fd1b3ee4ad2d45d9d) | Save pane charges before the typed coin test |
| A | c326 | [`54ebe503dc`](https://github.com/treystar3/dnd_ai/commit/54ebe503dca288c15d5548c4844e86b78a5e855a) | Save the reset purse before the own-words sale |
| A | c327 | [`c42a748c28`](https://github.com/treystar3/dnd_ai/commit/c42a748c28eb8758de3f4648315f6a6449e1635e) | Save the declared starting purse in acceptance scenes |
| A | c328 | [`77c04548dc`](https://github.com/treystar3/dnd_ai/commit/77c04548dc3c5c2e188b0d3585a2d647d6ecb118) | Save the starting balance before audited plans |
| A | c333 | [`66f249dcee`](https://github.com/treystar3/dnd_ai/commit/66f249dcee060d599ed0d9556d00ea86f7a1f45c) | Save the guest before answering the wait question |
| A | c334 | [`8ed8a4ce60`](https://github.com/treystar3/dnd_ai/commit/8ed8a4ce6077afab6112f0c56ebf95f6f513e955) | Save the guest before switching actor services |
| A | c335 | [`e49155d2a3`](https://github.com/treystar3/dnd_ai/commit/e49155d2a3bbc82bd282941a9e49e195a9de03e6) | Give the second speaker a saved record |
| A | c336 | [`b5ff9f7dd2`](https://github.com/treystar3/dnd_ai/commit/b5ff9f7dd28d6c40aee32a471ef8e44099ae268f) | Save Vessa before the guild desk checks |
| A | c337 | [`afe817cb3a`](https://github.com/treystar3/dnd_ai/commit/afe817cb3aa3378de6f66901098c5f8a4101f242) | Save the mentor's second speaker separately |
| A | c338 | [`ecce120d38`](https://github.com/treystar3/dnd_ai/commit/ecce120d3837c3ef2355f980a37f5716a4960114) | Save the second observer before changing the actor |
| A | c339 | [`4fa9bd2c01`](https://github.com/treystar3/dnd_ai/commit/4fa9bd2c01cd6ffafbde86adaa677cb9b6b24d17) | Bind the second speaker's refused actions |
| A | c340 | [`d3ed855e74`](https://github.com/treystar3/dnd_ai/commit/d3ed855e74add647b77d16dc5751d7fc6425042e) | Bind the guest's stopped turn during plan repair |
| A | c341 | [`b056b4e7fd`](https://github.com/treystar3/dnd_ai/commit/b056b4e7fdf65f93b7ff0be615ba7c7ddba7848b) | Keep Brin's searches off the host row |
| A | c342 | [`5e2090f1b5`](https://github.com/treystar3/dnd_ai/commit/5e2090f1b5fc83534845517707766d088d484215) | Bind the second worker's answer to their own row |
| A | c343 | [`00cc26dabd`](https://github.com/treystar3/dnd_ai/commit/00cc26dabd4ca11e6254dff7da1eefc36771d340) | Use a saved second character for meetings and visits |
| B | c329 | [`11ac0a3171`](https://github.com/treystar3/dnd_ai/commit/11ac0a31712826ed6a9e8372cae5c98ddaaa90ae) | Reject guest operations bound to another save row |
| B | c330 | [`9469eef87b`](https://github.com/treystar3/dnd_ai/commit/9469eef87b4432e377fe0b564a87bab7784c8371) | Bind direct custody transfers to the guest row |
| B | c331 | [`4abf0ae01f`](https://github.com/treystar3/dnd_ai/commit/4abf0ae01fa5f6a780d6cfd1c392c8e70d2ec860) | Save the sextant's private holder in the fixture |

### Five standalone checks of the night launcher

The isolated suite result remains **997/998**. The owner accepted the single failure as an intermittent launcher race unrelated to Job 5 after five consecutive passes on this same tree. We did not rerun the full suite. The three simulated runs in the original failure each finished two turns and logged a successful load. The shared launch list showed only two chat launches. The original launcher directory was already gone, so the exact reason for the missing entry remains undetermined.

The full output below comes from `2026-12-17_roadmap_job_5/checks/job5-nights-529-failure.txt`.

```text
PASS three runs at once, on the game's own server, each to its turn limit
FAIL three servers on three ports, one a run (and an embedder each)  (2, {'52778', '52777'})
PASS each run's server log sits with its logs, and each server loaded
PASS no child is left after the night: each run closed its own
PASS --record reaches the first run alone; the measuring runs play unrecorded
PASS run.json carries what the model ran on: the source, the build, the class, the model's sha, no warning at the minimum
PASS ...and the sampling base and table as data has them
PASS the recorded run replays exactly
PASS no tool sends the old client's keywords (model=, format=, options=, keep_alive=) to anything
PASS the night script names no Ollama
PASS the bot's line is asked for on the input lane
PASS an input-lane call never takes the card from a background call; a foreground call does, and the call is sent again unseen
PASS --attach with no game open is refused in plain words
PASS while the game is open a tool is told to use --attach, and starts no server
PASS missing files are refused with the fetch to run
PASS a load in this process: the source is the game's own server, its run files under the tool's folder, one line said
PASS ...reported: the build, the class, the model's sha, the embedder, the threads
PASS ...and closed whole: the child gone, the source taken away, the default back

FAILED: three servers on three ports, one a run (and an embedder each)
```

The standalone runs used the unchanged `tools/sim/nights_529_test.py` in a verified scratch copy, one process at a time. Each had its own temporary directory, saves and logs. An external wrapper skipped only deletion of that run's launcher directory. Every run passed the check for three chat servers on three distinct ports and three embedders, closed its children and replayed its recording exactly.

| Run | Result | Checks | Seconds | Console in the same evidence folder |
| ---: | --- | ---: | ---: | --- |
| 1 | Pass | 18/18 | 36.99 | `job5-nights-alone-1.txt` |
| 2 | Pass | 18/18 | 36.11 | `job5-nights-alone-2.txt` |
| 3 | Pass | 18/18 | 34.19 | `job5-nights-alone-3.txt` |
| 4 | Pass | 18/18 | 33.76 | `job5-nights-alone-4.txt` |
| 5 | Pass | 18/18 | 38.35 | `job5-nights-alone-5.txt` |

`job5-nights-alone.json` lists the retained launcher paths. `job5-commits.json` records each parent, commit, tree and file list. The original suite had zero first-seen findings and three intentional warnings, one duplicate key and two unsaved seven-copper edits. All 76 recorded inputs matched. Finder and actor counts stayed at 60 and 764. No recording, launcher, test or engine file changed during publication.

### StalePlayer decision

The owner accepted that a stale row can end the session to protect the newer saved identity. In the six stale-entry probes the newer row survived reopening. On main the older identity replaced it. The probes deliberately introduced a second write. No ordinary command was found that creates this condition.

**Before adding any second writer, second seat or Stage 0 path that can change a saved row while its scene is open, add a handler for stale rows.** Three paths can still let `StalePlayer` escape the scene.

| Where | Why it escapes |
| --- | --- |
| [Operation entry, world.py 1795](https://github.com/treystar3/dnd_ai/blob/4abf0ae01fa5f6a780d6cfd1c392c8e70d2ec860/scenes/world.py#L1789-L1796) | The saved owner cannot be resolved. No operation exists yet, so [1915–1916](https://github.com/treystar3/dnd_ai/blob/4abf0ae01fa5f6a780d6cfd1c392c8e70d2ec860/scenes/world.py#L1914-L1919) re-raises. |
| [Rollback, world.py 2651](https://github.com/treystar3/dnd_ai/blob/4abf0ae01fa5f6a780d6cfd1c392c8e70d2ec860/scenes/world.py#L2646-L2653) | `give_back` cannot resolve the original owner to reload. An exception raised inside a handler escapes the other handlers on the same try. This case follows from the code. The probes stopped earlier. |
| Saves outside the operation on [opening, 1330](https://github.com/treystar3/dnd_ai/blob/4abf0ae01fa5f6a780d6cfd1c392c8e70d2ec860/scenes/world.py#L1330), [quit, 1306](https://github.com/treystar3/dnd_ai/blob/4abf0ae01fa5f6a780d6cfd1c392c8e70d2ec860/scenes/world.py#L1306) and [return to menu, 1679](https://github.com/treystar3/dnd_ai/blob/4abf0ae01fa5f6a780d6cfd1c392c8e70d2ec860/scenes/world.py#L1678-L1679) | With version checking enabled, an intervening change to the saved name raises on all three paths and preserves the newer name. `#menu` shows “Saved.” before its final write can fail. **With version checking off, all three paths overwrite the newer name** on main and on this branch. |

[Session cleanup](https://github.com/treystar3/dnd_ai/blob/4abf0ae01fa5f6a780d6cfd1c392c8e70d2ec860/main.py#L207-L215) closes the session. [The outer guard](https://github.com/treystar3/dnd_ai/blob/4abf0ae01fa5f6a780d6cfd1c392c8e70d2ec860/main.py#L241-L252) records the exception. The GUI marks the bridge failed, shows “Something went wrong and the game has to stop. Your game is saved up to where it stopped.” and “The details are written to logs/crash.log.” It then displays the traceback. The terminal re-raises `StalePlayer` with a traceback and no in-game retry. These were stub probes with a simulated GUI bridge.

A separate risk remains if code inside a correctly bound operation temporarily selects a different row, writes through it and switches back before the commit check. The owner requested documentation only. No additional guard was added.

**Waiting for the owner's merge decision.** Main is unchanged. Stage 0 has not started.

## Job 5 · December 18 · Merged into main

Pushed [`2b8fc042f5000209b098c3995876d5aa11c1c546`](https://github.com/treystar3/dnd_ai/commit/2b8fc042f5000209b098c3995876d5aa11c1c546) to `origin/main` with the owner's approval. The merge tree matches the tested tree exactly. The suite was not rerun.

| Git object | Hash |
| --- | --- |
| First parent, prior main | `acda43716521a0904ccfe832dc7d48541d3ad503` |
| Second parent, Job 5 | `4abf0ae01fa5f6a780d6cfd1c392c8e70d2ec860` |
| Merged tree | `d254f852b9a466578a706bf1b4b8d7c0088ed1d9` |

**A `StalePlayer` handler is still required before any second writer, second seat or Stage 0 path can change a saved row while its scene is open.** Stage 0 has not started.
