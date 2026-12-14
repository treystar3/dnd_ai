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
