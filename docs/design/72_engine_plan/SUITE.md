# The whole suite on the trial branch, 2026-12-03

**Why it was run.** The owner chose the trial branch for the engine's rewrite on one condition: its whole test suite
is run first, on a scratch copy with the stand-in model, and the choice is final only if the suite passes or each
failure is explained (doc 72, section 9).

**How.** A fresh clone of `codex/trial-62` at commit `8e2d441` was made in a scratch folder outside the repository.
The project's own runner was started there with no arguments: `python tools/run_suite.py`, on a machine with 28
processors, with `PYTHONUTF8=1`. The runner uses the stand-in model. No model server, no card and no game were
started, and the runner reported the project's logs and recordings untouched. Nothing ran in the worktree or in the
main folder.

**Result `[measured]`.** 941 of 948 test files passed, in 480 seconds. Seven failed. Each has one failing check or
one error, and each is traced below.

| Test | Why it failed | Does it fail on the branch itself | What mends it |
|---|---|---|---|
| `questions_gone_860` | The test leaves out every file whose path holds the word "scratch", and the clone sat in a folder of that name. So it read no game code at all. In a clone under another name it passes `[measured]` | No | Nothing: an artefact of this run |
| `phone_lan_c140` | The package `segno` was not installed on this machine. The trial branch asks for it (`requirements.txt`, c140). The test stopped at its import. The owner installed the package the same day, and run again the test passes, all 42 of its checks `[measured]` | No, now | Done |
| `imports_514` | One line of `tools/relief_bench_models.txt`, a download address, names the old model server. The same address in `data/runtime/server.yaml` is let through by the test | Yes | Moving the address, or letting the test pass that file |
| `rebless_527` | The test expects fifteen tasks in `data/rules/sampling.yaml`. Trial 62 added a sixteenth, `relief_check` (commit `a2dd718`), and did not raise the number in the test | Yes | The number in the test |
| `one_constructor_450` | A count that may only fall is over by two tests and one tool. The three newest files that open the world their own way are trial 62's: two of its tests and `tools/road_rescue_live.py` | Yes | Moving them onto the shared helper, or raising the count |
| `game_files_788` | Two of trial 62's tests keep a list of the game's code of their own, where every test is to read the shared list | Yes | Making them read the shared list |
| `cited_files_787` | Fourteen paths that tracked files cite are not in git. Eight are documents that exist only in the main folder, untracked: design docs 44, 62 and 62a, four reviews, and the fresh cases of trial 62. Five are paths cut short, or a placeholder, in helper reports that this line of sessions committed. One is a file name with a wildcard in a trial 62 test | Yes | Bringing the eight documents into the branch or rewording the lines that cite them; mending the five; the last is the test's own |

**What this says.**

- **No test of play failed.** The seven are: the run's own folder name (one), a package this machine lacks (one),
  upkeep that trial 62's last commits left undone (three), one line of a tool's file (one), and citations in
  documents, most of them mine (one).
- **Five of the seven fail on the branch itself today.** (Six did, until the missing package was installed.) So
  the trial branch's suite is not green as it stands, and the project's rule is that it passes before a push.
  Three of the mends are a number or a list in a test, one is a line in a tool's file, and one is a set of
  documents and citations.
- **What it does not say.** It ran with the stand-in model: nothing here measures how the real model reads or
  writes. It ran once, on one machine, under Windows with Python 3.14. And it is the suite as the trial branch has
  it: 292 of its test files were added there and have never been reviewed for the main line (doc 71, section 4).

**The condition.** Each of the seven failures is explained above. The owner read them on 2026-12-03 and said:
"Yes, tree is final". The five that stand on the branch itself are still to be mended before it is pushed.

**Since.** On 2026-12-04 the owner said "Yes, mend them". f871 (commit `f6fc7b7`) mended all five on the
branch itself, and the whole suite then passed there, 948 of 948 `[measured]`. At the owner's "Yes, push it"
the branch was pushed; it is not merged (doc 72, 0.1 and 11.1, item 19).
