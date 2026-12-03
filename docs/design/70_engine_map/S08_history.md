# S08 History: where the work went (worktree meravia-trial-62, branch codex/trial-62)

Method note. Every figure below came from one of three read-only sources: `git log`/`git diff` run with
`git -C <worktree>`, Python scripts that only read files (kept at
`C:/Users/tstil/AppData/Local/Temp/claude/dad68772ed0cbd02/d5265a0b-08c1-42c5-a93b-e8c1c08b1e5d/scratchpad/s08a.py`,
`s08b.py`, `s08c.py`, `s08d.py`), and grep. Labels: COUNTED = produced by a command; READ = I read the source line;
GUESSED = my reading of intent (kept to a minimum and marked).

Scope facts (COUNTED, `git log --oneline | wc -l` = 909; `git log --reverse --format='%ad %s' --date=short | head -3`):
- 909 commits on this branch, first on 2026-10-09 ("Initial commit"). So "since 2026-10-01" (section 1b) is the
  whole history: the two top-N lists in section 1 are identical for the first 25 rows. (COUNTED, script s08a.py:
  `nsince = 909`.)
- 45 of the 909 are merge commits (`git log --format=%s | grep -c '^Merge'`).
- Commits per month (all commits): 2026-10: 229, 2026-11: 604, 2026-12 (to the 3rd): 76.
- HEAD is 7a91655 dated 2026-12-03 (`git log -1 --format='%h %ad' --date=short`).
- The python counts below count ".py outside tools/" as: any .py path in a commit's file list that does not start
  with `tools/`. That includes root scripts (main.py, simlib.py, config.py, simbot.py) and files since deleted
  (their "lines now" is shown as deleted). All top-40 files exist now.
- Line count = number of newline-separated lines in the working-tree file (`sum(1 for _ in open(f))`).
- Renames are not followed (`git log --name-only` without `--follow`): a file moved under a new path starts a
  new count. (READ: method.)


# Sections 1 to 3 (output of s08a.py, COUNTED)

How produced:
- Section 1: `git log --name-only --format=@@%H|%ad|%s --date=short` parsed in Python; per file, the number of
  distinct commits listing it (a commit counts once per file). Filter: path ends `.py` and does not start `tools/`.
  1b filters commits with date >= 2026-10-01 (which is all 909, see scope facts).
- Section 2a: subject matches `^([fc])(\d+)\b` (case-insensitive). 2b: subject matches the pattern printed below.
- Section 3: group commits by the lower-cased `f`/`c` plus digits from that same prefix.

Caveat on 2a (COUNTED): October 2026 shows 0 because October subjects have no "fNNN:" prefix; they carry the number
as a suffix, e.g. "Road stops that never strand a run (f426)" (READ: `git log --format=%s` for 2026-10). Counting a
subject that holds `\b[fc]\d{2,}\b` anywhere (command: python regex over `git log --format='%ad %s' --date=short`)
gives per month: 2026-10: 84 of 229; 2026-11: 521 of 604; 2026-12: 27 of 76. Subjects ending `(fNNN)` anywhere:
`git log --format=%s | grep -cE '\(f[0-9]+\)'` = 123 (81 of them in October).
Subjects starting `f`/`c` + digits: `git log --format=%s | grep -ciE '^(f|c)[0-9]+'` = 478.

Other counts (COUNTED, `git log --format=%s | grep -ciE "review found|fix what|findings of its review|what its review...
34 commits have a subject that says they fix what a review found. With the wider `review|findings`
(`grep -ciE 'review|findings'`): 49 (2026-10: 1, 2026-11: 42, 2026-12: 6). "docs:" subjects per month:
2026-11: 56, 2026-12: 50 (`^docs:`).

Per day, busiest (COUNTED, `git log --format=%ad --date=short | sort | uniq -c`): 2026-10-27: 49; 2026-11-19: 48;
2026-11-16: 43; 2026-12-01: 41; 2026-11-10: 38; 2026-10-22: 38.

Note on 2b files list: the three replay sessions (`data/replay/sessions/stub_*`) rank first because each re-record of
a golden touches meta.json, start.db and calls.jsonl.gz; that is a count of commits touching them, not of edits made
by hand. (READ: the file names in the list.) The list is repeated
after the first with only `.py` outside `tools/`.


total commits: 909
## 1a churn all
| rank | file | commits | lines now |
|--|--|--|--|
| 1 | scenes/world.py | 225 | 7052 |
| 2 | engine/data_check.py | 141 | 2362 |
| 3 | scenes/combat_scene.py | 89 | 1923 |
| 4 | llm/contracts.py | 74 | 2603 |
| 5 | engine/combat.py | 71 | 4329 |
| 6 | scenes/party_actions.py | 57 | 1240 |
| 7 | llm/gateway.py | 57 | 610 |
| 8 | scenes/road_actions.py | 54 | 942 |
| 9 | engine/pulse.py | 54 | 1078 |
| 10 | scenes/inventory_actions.py | 52 | 1469 |
| 11 | scenes/guild_actions.py | 51 | 847 |
| 12 | storage/campaign.py | 50 | 1451 |
| 13 | simlib.py | 46 | 1176 |
| 14 | npc/life.py | 45 | 784 |
| 15 | engine/events.py | 44 | 1468 |
| 16 | config.py | 40 | 123 |
| 17 | scenes/mentor_actions.py | 40 | 869 |
| 18 | main.py | 38 | 259 |
| 19 | engine/act.py | 37 | 1400 |
| 20 | ui/console.py | 37 | 1092 |
| 21 | services/fight.py | 36 | 1267 |
| 22 | engine/truth.py | 34 | 706 |
| 23 | scenes/arc_actions.py | 34 | 988 |
| 24 | engine/recording.py | 32 | 462 |
| 25 | engine/actor.py | 31 | 549 |
| 26 | npc/prompts.py | 31 | 499 |
| 27 | engine/situation_parts.py | 31 | 1872 |
| 28 | scenes/shop_actions.py | 28 | 768 |
| 29 | engine/situations.py | 28 | 910 |
| 30 | scenes/world_prompts.py | 28 | 326 |
| 31 | scenes/audit_actions.py | 27 | 358 |
| 32 | engine/mentor.py | 27 | 842 |
| 33 | scenes/banter_actions.py | 27 | 862 |
| 34 | engine/session.py | 26 | 286 |
| 35 | engine/matters.py | 26 | 635 |
| 36 | scenes/quirk_actions.py | 24 | 502 |
| 37 | storage/migrations.py | 22 | 435 |
| 38 | scenes/combat_prompts.py | 22 | 157 |
| 39 | engine/operation.py | 21 | 253 |
| 40 | engine/turnlog.py | 21 | 338 |
## 1b churn since 2026-10-01
| rank | file | commits | lines now |
|--|--|--|--|
commits since 2026-10-01: 909
| 1 | scenes/world.py | 225 | 7052 |
| 2 | engine/data_check.py | 141 | 2362 |
| 3 | scenes/combat_scene.py | 89 | 1923 |
| 4 | llm/contracts.py | 74 | 2603 |
| 5 | engine/combat.py | 71 | 4329 |
| 6 | scenes/party_actions.py | 57 | 1240 |
| 7 | llm/gateway.py | 57 | 610 |
| 8 | scenes/road_actions.py | 54 | 942 |
| 9 | engine/pulse.py | 54 | 1078 |
| 10 | scenes/inventory_actions.py | 52 | 1469 |
| 11 | scenes/guild_actions.py | 51 | 847 |
| 12 | storage/campaign.py | 50 | 1451 |
| 13 | simlib.py | 46 | 1176 |
| 14 | npc/life.py | 45 | 784 |
| 15 | engine/events.py | 44 | 1468 |
| 16 | config.py | 40 | 123 |
| 17 | scenes/mentor_actions.py | 40 | 869 |
| 18 | main.py | 38 | 259 |
| 19 | engine/act.py | 37 | 1400 |
| 20 | ui/console.py | 37 | 1092 |
| 21 | services/fight.py | 36 | 1267 |
| 22 | engine/truth.py | 34 | 706 |
| 23 | scenes/arc_actions.py | 34 | 988 |
| 24 | engine/recording.py | 32 | 462 |
| 25 | engine/actor.py | 31 | 549 |
## 2a feature commits per month (subject starts with f/c + digits)
| month | all commits | f/c commits |
|--|--|--|
| 2026-10 | 229 | 0 |
| 2026-11 | 604 | 453 |
| 2026-12 | 76 | 25 |
total f/c: 478
## 2b correction-like commits; pattern (case-insens, on subject): no longer|again|still|wrongly|twice|fix|never|not ....
total: 166
| month | count | of all commits |
|--|--|--|
| 2026-10 | 30 | 229 |
| 2026-11 | 128 | 604 |
| 2026-12 | 8 | 76 |
of those starting f/c+number: 108
### top 20 files touched by correction commits (all files)
- data/replay/sessions/stub_short/meta.json: 50
- data/replay/sessions/stub_party/meta.json: 47
- data/replay/sessions/stub_fight/meta.json: 47
- data/replay/sessions/stub_short/start.db: 44
- data/replay/sessions/stub_short/calls.jsonl.gz: 43
- data/replay/sessions/stub_party/start.db: 40
- scenes/world.py: 40
- data/replay/sessions/stub_fight/start.db: 40
- data/replay/sessions/stub_party/calls.jsonl.gz: 39
- data/replay/sessions/stub_fight/calls.jsonl.gz: 39
- engine/data_check.py: 25
- llm/gateway.py: 18
- engine/situation_parts.py: 18
- data/rules/situations.yaml: 18
- engine/situations.py: 18
- engine/pulse.py: 15
- engine/events.py: 14
- scenes/inventory_actions.py: 14
- llm/contracts.py: 13
- scenes/combat_scene.py: 11
### top 20 .py files outside tools/ touched by correction commits
- scenes/world.py: 40
- engine/data_check.py: 25
- llm/gateway.py: 18
- engine/situation_parts.py: 18
- engine/situations.py: 18
- engine/pulse.py: 15
- engine/events.py: 14
- scenes/inventory_actions.py: 14
- llm/contracts.py: 13
- scenes/combat_scene.py: 11
- scenes/guild_actions.py: 11
- scenes/road_actions.py: 10
- npc/life.py: 10
- scenes/party_actions.py: 9
- main.py: 9
- storage/campaign.py: 9
- scenes/arc_actions.py: 8
- engine/combat.py: 8
- llm/runtime.py: 8
- engine/pulse_prompts.py: 7
## 3 same feature number in >1 commit
distinct f/c numbers: 379; with >1 commit: 47; extra commits beyond first: 99
count distribution (commits per number -> how many numbers): [(1, 332), (2, 35), (3, 8), (5, 1), (7, 1), (15, 1), (25...
### c210: 25 commits
- 2026-12-01 0a9fe8a c210: resolve ordinary road aid with the need's check (pillar 2)
- 2026-12-01 1988593 c210: the narrator's brief tells a pending road need alike in both arms, and its settled status ...
- 2026-12-01 2e231dc c210: restore a space lost from ruling.py in the last commit
- 2026-12-01 396478a c210: settle a road need from its rescuer's verified attempt (pillar 2)
- 2026-12-01 50673d3 c210: a ruling is offered a road need's relief only after the relief check said yes (pillars 1, 2)
- 2026-12-01 60cb33d c210: plain help asks the relief check first; a no is told and nothing is ruled or rolled (pilla...
- 2026-12-01 69cc224 c210: a road aid's method binds when the reader's copy is a run of the player's own words (pilla...
- 2026-12-01 6fd5da2 c210: the live road-rescue tool takes a second inputs file with control lines (pillar 2)
- 2026-12-01 7c9069b c210: replay the live R1 drafts offline and reproduce its faults (pillar 1)
- 2026-12-01 8f23996 c210: a bench that measures candidate models as a relief checker, outside the game (pillar 1)
- 2026-12-01 9ece31c c210: the stop's default check tells its result to the narrator, a success and a failure both (p...
- 2026-12-01 a2dd718 c210: the relief check exists and gives an engine-checked verdict; nothing calls it yet (pillars...
- 2026-12-01 a8ea4d1 c210: a switch turns off the conditions arm's default check so every attempt reaches the ruling ...
- 2026-12-01 b13f84f c210: a ruling on a step aimed at a road need's holder is told the need is here; relief is the c...
- 2026-12-01 b88ff42 c210: declare the road need trial in data (pillar 1)
- 2026-12-01 bd50771 c210: the audit and the ruling are told what a selected road option does and who holds it (pilla...
- 2026-12-01 ce3ebe0 c210: a relief check that cannot be asked leaves the act waiting, and take-up asks it on the sto...
- 2026-12-01 de92bf0 c210: freeze the paired live road rescue protocol (pillar 2)
- 2026-12-01 fb2a41e c210: the one who holds a road need has that need as their doing while it is pending (pillar 1)
- 2026-12-02 05a52ef c210: the road's lines in the ticker tell the need's status and never the die (pillar 2)
- 2026-12-02 153a8f9 c210: a need is removed only with a yes of its relief check, at the write and before any die (pi...
- 2026-12-02 6885d60 c210: the live tool runs a named case on its own stop, in both arms (tools)
- 2026-12-02 e5b4738 c210: the live tools' command lines work from a clean process, for the beam and for a case (tools)
- 2026-12-02 e885fa1 c210: the bench's lines can be asked of the game's own relief check and counted against their la...
- 2026-12-02 e911339 c210: the live record and report show the relief check, the route and the plan of each attempt (...
### f545: 15 commits
- 2026-11-07 1627383 f545 part 1: fix what its review found
- 2026-11-07 dbed216 f545 part 1: the proposal's own fixes: every condition can be met, a wanted good names its wante...
- 2026-11-08 0e9cffd f545 part 4: a situation's parts are ways through it
- 2026-11-08 1076867 f545: room for a situation's whole answer (1,400 tokens)
- 2026-11-08 1d80010 f545 part 3: the ferryman's and carpenter's doings kept to five words
- 2026-11-08 39e1890 f545 part 3: fix what its review found
- 2026-11-08 5dddaa1 f545 part 5: read what the model writes as it meant
- 2026-11-08 6cb4cb6 f545 part 2: fix what its review found
- 2026-11-08 71ce1f2 f545: fix what the third review found
- 2026-11-08 7fd1bd0 f545: fix what the fourth review found
- 2026-11-08 92f36d3 f545: fix what the fifth review found
- 2026-11-08 98b07c4 f545 part 3: a situation's parts written into the world; what a person holds is a real stock
- 2026-11-08 a8abe1c f545 part 2: trade goods; a situation turns on them, never on the player's kit
- 2026-11-08 ecb604f f545 part 4: fix what its review found
- 2026-11-08 f0b2458 f545: fix what the second review found
### f547: 7 commits
- 2026-11-08 2f928af f547: fix what the fourth review found
- 2026-11-08 3354c4f f547: fix what its review found
- 2026-11-08 59ac937 f547: fix what the third review found
- 2026-11-08 8ad2221 f547: fix what the second review found
- 2026-11-08 a25828e f547: fix what the fifth review found
- 2026-11-08 d3c2524 f547: the dungeon master's ruling, checked as a chain
- 2026-11-10 7d9ffe1 f547: fix what the sixth review found
### f546: 5 commits
- 2026-11-08 3f9bf5b f546: fix what the third review found
- 2026-11-08 4f7940d f546: fix what the second review found
- 2026-11-08 b738d3b f546: fix what its review found
- 2026-11-08 caeb162 f546: fix what the fourth review found
- 2026-11-08 eab7a14 f546: births after the prose, agreeing with it, and every situation's original facts
### f493: 3 commits
- 2026-11-03 d6d5848 f493: the night bot's continuity steps say only what reached the page
- 2026-11-04 70e3fd9 f493 (part 2 of 2): what the post-D night found: an operation run again reads what it read the f...
- 2026-11-04 a8499ae f493 (part 1 of 2): what the post-D night found: the townsfolk reply asks what was promised only...
### f526: 3 commits
- 2026-11-06 8979c1d f526: the load screen and slow machines, the lines waiting for the owner's reading
- 2026-11-06 db8bb84 f526: the real llama-server says how many layers went to the card only at verbosity 4
- 2026-11-06 e24e933 f526: what its review found, fixed: a failed load always reaches its page, an integrated card is...
### f527: 3 commits
- 2026-11-06 00cf985 f527: GOALS rows reworded for the two minimum cards and the sampling data
- 2026-11-06 203cbd6 f527: the one re-bless: sampling as data, the GGUF ids, neutral rows, the grammar, the owner's l...
- 2026-11-06 7ef03b3 f527: fix the findings of its review
### f533: 3 commits
- 2026-11-05 94a8d69 f533: what the second review found, fixed: no relaxed retry after a thinking overrun, a room of ...
- 2026-11-05 b0d00ad f533: what its review found, fixed: the thinking measure cannot flatter a setting, waste the pod...
- 2026-11-05 c921516 f533: thinking on and off, task by task, and a tool that measures what it costs and changes
### f540: 3 commits
- 2026-11-07 5ddb129 f540-f549: the owner's Stage 4 decisions in GOALS.md
- 2026-11-07 740d46c f540: what its review found, fixed: a fallout never shuts a road for good, the only way judged o...
- 2026-11-07 85b8e30 f540: roads hold state: a situation that shuts a road shuts it
### f544: 3 commits
- 2026-11-07 60f2376 f544: the runner keeps each proposal whole: the answer, every dropped part beside its reason, wh...
- 2026-11-07 dcfa880 f544: the measurement: thinking stays off in a situation's proposal (data/measured/situation_thi...
- 2026-11-07 e822daf f544: the answer's shape sent so the model can think: response_format to every arm, the fence it...
### f575: 3 commits
- 2026-11-10 1f59412 f575: the prose measures, per task, from any call log, and a one-command live baseline (pillar 3...
- 2026-11-10 75e809a f575: the prose baseline, measured twice on the live model, and what it says about the measuring
- 2026-11-10 b44a190 f575: the live baseline goes on when interp_eval counts wrong readings (it exits non-zero then)
### f779: 3 commits
- 2026-11-20 45259ea f779: the pulse log is trimmed as the other logs are, and the audit folder keeps a window of ses...
- 2026-11-20 dd33542 f779: no test writes or trims the owner's logs (infrastructure; checklist 4, 5)
- 2026-11-21 350ce31 f779: the test-write fence reads a name given with an open folder against that folder, so Linux'...
### f476: 2 commits
- 2026-11-03 0b45d3d f476 (part 1 of 2): the proof bench's helpers, the fence around pure modules, a keyed die, the e...
- 2026-11-03 26b5239 f476 (part 2 of 2): a second kept recording (stub_party), each input's changed rows recorded, an...
### f481: 2 commits
- 2026-11-03 33fad86 f481 (part 1 of 2): work offers, requests and contracts are offers and obligations that end for ...
- 2026-11-03 ae73dc6 f481 (part 2 of 2): a hire's promises held until kept or let go; bribes and errands end for a re...
### f483: 2 commits
- 2026-11-03 04e02d6 f483 (part 2 of 2): habits that stay, knowing by where you live, and what someone knows of a mat...
- 2026-11-03 bd1eff1 f483 (part 1 of 2): moods and worries with a cause and an end; one way a person changes; a hire'...
### f488: 2 commits
- 2026-11-03 3bfd46b f488: the hires and Maren asked outside; a promise to a hire kept; the fallen by state, for thos...
- 2026-11-04 caba040 f488 (part 2 of 2): the hire's brief rebuilt: what holds first, the talk, then the tail; the tow...
### f516: 2 commits
- 2026-11-05 2e13e7b f516: a model source's failures on the neutral kinds, and a cancel that is never a failure
- 2026-11-05 e6579be f516: what its review found in its own code and test, fixed
### f517: 2 commits
- 2026-11-05 0c1183e f517: the recorder, the night's counter and the busy light become layers of the model interface;...
- 2026-11-05 90edfe2 f517: what its review found in its own code and tests, fixed
### f518: 2 commits
- 2026-11-05 92a920b f518: what its review found, fixed: real play's own paths tested again, and the live tools' call...
- 2026-11-05 97c0b75 f518: the suite's stand-in, the replayer and every test answer through the model interface; noth...
### f521: 2 commits
- 2026-11-06 c010067 f521: the llama-server adapter, behind a switch: every sampler sent, thinking off, each answer o...
- 2026-11-06 de17339 f521: what its review found, fixed: the deadline and a cancel hold to the last byte, no adapter ...

# 4. How the branches differ in code

Merge base (COUNTED, `git merge-base play/faults codex/trial-62`) = e3171af (matches the brief).
`git merge-base main e3171af` = f752d1f, so e3171af is NOT an ancestor of main.

Commit counts (COUNTED, `git rev-list --count A..B`):
- `e3171af..codex/trial-62` = 80 commits (53 start with "docs:", 27 do not).
- `e3171af..play/faults` = 1 commit (61b06eb 2026-11-27 "f867: her posting's title does not name her (pillar 2)").
- `play/faults..e3171af` = 0 (play/faults contains e3171af).
- `e3171af..main` = 8 commits; `main..e3171af` = 125 commits (main lacks 125 commits that e3171af has).
  The 8 main-only commits (COUNTED, `git log e3171af..main`): 16fbd7d docs "reserve shared feature IDs for Codex
  worktrees" (2026-11-27) and 7 "Merge pull request #46 .. #52" merges (2026-11-14 to 2026-11-19).

## 4a. codex/trial-62 against e3171af
Command: `git diff --stat e3171af codex/trial-62 -- '*.py' data`
Summary line (COUNTED): 719 files changed, 92814 insertions(+), 2859 deletions(-).
Split by area (COUNTED, `git diff --numstat e3171af codex/trial-62 -- '*.py' data` summed by path prefix in awk):
- tools/ (all .py under tools/): 387 files, +51385 -322. Of the added files, 294 are in tools/sim
  (`git diff --diff-filter=A --name-only ... -- '*.py' | grep -c '^tools/sim'`).
- data/: 62 files, +948 -279.
- other .py (code outside tools/): 270 files, +40481 -2258; 137 of them are new files
  (`--diff-filter=A --name-only | grep -vc '^tools/'`).

25 files with most change (added + deleted lines; numstat, sorted desc, all paths):
| lines | +added | -deleted | file |
|--|--|--|--|
| 2885 | 2378 | 507 | scenes/world.py |
| 998 | 998 | 0 | scenes/typed_market.py |
| 915 | 882 | 33 | scenes/part_actions.py |
| 838 | 838 | 0 | scenes/agreement_reader.py |
| 790 | 790 | 0 | tools/road_rescue_live.py |
| 784 | 784 | 0 | tools/sim/road_rescue_live_relief_c210_test.py |
| 780 | 780 | 0 | scenes/purchase_declaration.py |
| 772 | 772 | 0 | tools/sim/road_rescue_live_report_c210_test.py |
| 763 | 763 | 0 | tools/sim/road_relief_write_c210_test.py |
| 608 | 608 | 0 | tools/road_rescue_live_report.py |
| 600 | 600 | 0 | tools/sim/action_contract_c208_test.py |
| 586 | 586 | 0 | scenes/investigation.py |
| 571 | 571 | 0 | llm/action_occurrences.py |
| 561 | 561 | 0 | tools/sim/input_outcome_c138_test.py |
| 543 | 543 | 0 | tools/sim/road_rescue_live_cases_c210_test.py |
| 540 | 540 | 0 | tools/sim/road_relief_c210_test.py |
| 530 | 530 | 0 | tools/sim/road_offer_c210_test.py |
| 524 | 524 | 0 | tools/sim/relief_game_check_c210_test.py |
| 518 | 518 | 0 | llm/observation_reading.py |
| 510 | 510 | 0 | llm/declaration_graph.py |
| 507 | 414 | 93 | engine/act.py |
| 500 | 500 | 0 | tools/action_inference.py |
| 496 | 496 | 0 | tools/sim/road_relief_routes_c210_test.py |
| 493 | 493 | 0 | tools/sim/road_rescue_c210_test.py |
| 491 | 491 | 0 | tools/reader_eval.py |

Same, code outside tools/ only (numstat filtered to paths not starting `tools/`; data/ files are included in the
filter but none rank in the top 25):
scenes/world.py 2885 (+2378 -507); scenes/typed_market.py 998; scenes/part_actions.py 915 (+882 -33);
scenes/agreement_reader.py 838; scenes/purchase_declaration.py 780; scenes/investigation.py 586;
llm/action_occurrences.py 571; llm/observation_reading.py 518; llm/declaration_graph.py 510; engine/act.py 507
(+414 -93); ui/gui/bridge.py 478 (+408 -70); scenes/work_barter.py 470; engine/purchase_writes.py 469;
storage/campaign.py 465 (+425 -40); engine/ferry_order.py 455; engine/quarry_evidence.py 452;
scenes/compound_routing.py 422; llm/action_reading.py 410; engine/physical_placement.py 402;
scenes/trade_narration.py 400; scenes/material_declaration.py 398; engine/interpreter_context.py 398;
scenes/lodging_agreement.py 397; scenes/contract_physical.py 396; scenes/inventory_actions.py 383 (+315 -68).
(All COUNTED.) scenes/world.py went from the base's size to 7052 lines now (COUNTED, section 1 table).

## 4b. main against e3171af
Command: `git diff --stat e3171af main -- '*.py' data`
Summary (COUNTED): 467 files changed, 4313 insertions(+), 55928 deletions(-).
Split: tools/ 260 files +1031 -43739; data/ 62 files +387 -1435; other .py 145 files +2895 -10754.
Reading note (READ from the commit counts above): main has 125 fewer commits than e3171af, so the large deletions
are content e3171af has and main lacks, not removals made on main.
25 files with most change (numstat sum, all paths):
| lines | +added | -deleted | file |
|--|--|--|--|
| 1724 | 0 | 1724 | tools/approaches.py |
| 1445 | 302 | 1143 | engine/combat.py |
| 1321 | 0 | 1321 | tools/hour_run.py |
| 1195 | 0 | 1195 | tools/sim/page_words_848_test.py |
| 1087 | 0 | 1087 | tools/sim/approaches_826_test.py |
| 1065 | 152 | 913 | engine/data_check.py |
| 964 | 0 | 964 | tools/sim/own_words_845_test.py |
| 890 | 466 | 424 | scenes/mentor_actions.py |
| 887 | 0 | 887 | tools/sim/floor_holds_772_test.py |
| 815 | 0 | 815 | tools/sim/hour_run_819_test.py |
| 772 | 0 | 772 | tools/sim/fall_once_768_test.py |
| 751 | 0 | 751 | tools/sim/turned_side_774_test.py |
| 725 | 0 | 725 | tools/sim/ground_815_test.py |
| 721 | 144 | 577 | scenes/world.py |
| 710 | 0 | 710 | tools/sim/approach_859_test.py |
| 706 | 0 | 706 | tools/sim/recall_827_test.py |
| 698 | 0 | 698 | tools/sim/carried_faults_781_test.py |
| 677 | 0 | 677 | tools/sim/breaks_after_action_770_test.py |
| 631 | 0 | 631 | tools/sim/first_time_notes_854_test.py |
| 625 | 0 | 625 | tools/sim/turn_counts_820_test.py |
| 588 | 0 | 588 | tools/sim/remark_850_test.py |
| 567 | 0 | 567 | tools/sim/own_logs_779b_test.py |
| 563 | 0 | 563 | tools/sim/refused_thing_839_test.py |
| 543 | 0 | 543 | tools/sim/slots_836_test.py |
| 543 | 0 | 543 | tools/sim/mentor_addressed_840_test.py |

## 4c. play/faults against e3171af
Command: `git diff --stat e3171af play/faults -- '*.py' data`
Summary (COUNTED): 11 files changed, 212 insertions(+), 13 deletions(-).
Files (COUNTED, numstat): tools/sim/posting_title_867_test.py 162 (+162); storage/migrations.py 37 (+37);
data/replay/sessions/stub_short/meta.json 6; stub_party/meta.json 6; stub_fight/meta.json 6;
tools/sim/authored_knows_861_test.py 3; engine/mentor.py 3 (+1 -2); data/world/mentor.yaml 2 (+1 -1);
the three start.db files are binary (0 lines). That is 11 files (fewer than 25 to list).

## 4d. Subjects of non-"docs:" commits on codex/trial-62 since e3171af
Command: `git log --format='%h %ad %s' --date=short e3171af..codex/trial-62 | grep -v ' docs:'`. 27 commits (COUNTED):
- 2026-11-28 9df9f86 c171: unite the Codex worktrees and preserve player actions across screens (pillar 2)
- 2026-12-01 092ca27 chore: pin the c172-c209 sandbox for the doc 62 comparison
- 25 commits all numbered c210 (listed in section 3, 2026-12-01 and 2026-12-02), subjects:
  b88ff42 declare the road need trial in data; 396478a settle a road need from its rescuer's verified attempt;
  0a9fe8a resolve ordinary road aid with the need's check; de92bf0 freeze the paired live road rescue protocol;
  7c9069b replay the live R1 drafts offline and reproduce its faults; bd50771 the audit and the ruling are told
  what a selected road option does and who holds it; 2e231dc restore a space lost from ruling.py in the last commit;
  fb2a41e the one who holds a road need has that need as their doing while it is pending; 69cc224 a road aid's
  method binds when the reader's copy is a run of the player's own words; 1988593 the narrator's brief tells a
  pending road need alike in both arms; b13f84f a ruling on a step aimed at a road need's holder is told the need
  is here; 6fd5da2 the live road-rescue tool takes a second inputs file with control lines; a8ea4d1 a switch turns
  off the conditions arm's default check; 8f23996 a bench that measures candidate models as a relief checker;
  a2dd718 the relief check exists and gives an engine-checked verdict; nothing calls it yet; 50673d3 a ruling is
  offered a road need's relief only after the relief check said yes; ce3ebe0 a relief check that cannot be asked
  leaves the act waiting; 60cb33d plain help asks the relief check first; 9ece31c the stop's default check tells its
  result to the narrator; 153a8f9 a need is removed only with a yes of its relief check; 05a52ef the road's lines
  in the ticker tell the need's status and never the die; e885fa1 the bench's lines can be asked of the game's own
  relief check; e911339 the live record and report show the relief check, the route and the plan; 6885d60 the live
  tool runs a named case on its own stop, in both arms; e5b4738 the live tools' command lines work from a clean
  process.
- Commit "c171" says it unites Codex worktrees; the "chore" pins "the c172-c209 sandbox" (subject text, READ). The
  numbers c172 to c209 do not appear as commit prefixes on this branch's `git log` (COUNTED: section 3 lists 379
  distinct f/c numbers; no c172..c209 prefix among the 80 commits) although tools/sim holds tests named
  `*_c1xx_test.py`/`*_c2xx_test.py` (e.g. action_contract_c208_test.py, input_outcome_c138_test.py): GUESSED that
  their history was squashed into c171; READ only the c171 subject.

The 53 "docs:" commits since e3171af: not listed (not asked); count from
`git log e3171af..codex/trial-62 --format=%s | grep -c '^docs:'`.

# 5. Switches

Scope: data/rules/*.yaml, 112 files (COUNTED, `ls data/rules | wc -l`). Found by parsing every file with PyYAML
(`yaml.safe_load`, script s08b.py) and listing every scalar leaf whose value is boolean false (PyYAML reads off and
no as false): 48 leaves. Then by grep for the string forms
(`grep -nE ':\s*["']?(off|none|disabled)["']?\s*(#.*)?$' data/rules/*.yaml`), and numeric zero leaves whose key name
looks like a switch (473 zero leaves in all; only 4 had a switch-like name and none is a switch, see below).
"Reads as an on/off switch" is my judgment (GUESSED, stated per row); excluded rows are listed after the table.

Reader count method (COUNTED, script s08c.py): lines in .py files outside tools/ (425 files: every .py not under
tools/, docs/, saves/, sim_out/; includes root scripts) that match the word of the key (`grep -nw key`, regex in the
script). Column "lines" = all matching lines; "ex" = excluding engine/data_check.py and comment-only lines. A switch
read through a small wrapper function also lists the wrapper's call sites (separate grep, shown).

| key | file | shipped | comment beside it | lines | ex | where the reads are |
|--|--|--|--|--|--|--|
| rep_matters | arcs.yaml:132 (template_defaults) | false | none | 2 | 2 | scenes/arc_actions.py:543-544 |
| move_names_zone | combat.yaml:9 | false | (f828) the key: on, the fight's reading may name the zone a move goes to | 12 | 10 | combat_scene 4, combat 3, ground 2, data_check 1, combat_prompts 1, fight 1; wrapper `combat.move_names_zone()` in engine/combat.py:37 |
| conditional_rolls | combat.yaml:355 (loot) | false | true: some rolled properties only work in daylight, at night, in bad weather | 1 | 1 | engine/loot.py:74 |
| lit_after_dark | ferry_order.yaml:5 | false | (file head) (c200) the experimental ferry lies within a single local landing | 2 | 2 | engine/ferry_order.py:21,161 |
| bind_typed_trades | inventory.yaml:12 | false | (c132) Trial: a typed purchase needs the buyer's own order or a seller's quote | 28 | 26 | shop_actions 8, world 7, inventory_actions 4, data_check 2, recording 1, audit_actions 1, others 1 each (compound_turn, custody_give, mount_actions, spoken_commitment, work_actions) |
| bind_shop_clicks | inventory.yaml:13 | false | (c131) Trial: a Buy button can settle only its displayed offer | 7 | 6 | shop_actions 3, recording 2, data_check 1, world 1 |
| verify_purchase_authority | inventory.yaml:14 | false | (c182) Compare ordinary orders and selections against their authorized terms | 44 | 43 | world 15, typed_market 13, shop_actions 9, recording 3, data_check 1, compound_turn 1, custody_return 1, campaign 1 |
| attributed | memory.yaml:47 (recall) | false | none | 10 | 10 | engine/memory.py 8, npc/prompts.py 2; wrapper `attributed()` memory.py:140, 1 caller found |
| enabled | needs.yaml:9 | false | none beside it; file head describes hunger and fatigue | 1 | 1 | engine/needs.py:13 inside `on()`; `on()` is called 4 times inside needs.py (21,39,56,67) and 1 time elsewhere (scenes/world.py:6883) |
| marker_relations | objects.yaml:21 | false | (c151) Scoped placement and examination of a deliberate landmark | 4 | 4 | engine/objects.py 3 (incl. check at 336), engine/markers.py:9; wrapper `markers.enabled()` called at markers.py 34,64,72,83 and objects.py:175 |
| decide_then_speak | reply.yaml:8 | false | block above: "The switch. false: people speak as they did ... The owner turns it on once the measures say so (f728 ...)" | 4 | 4 | engine/reply.py 4; wrapper `on()` reply.py:19; callers scenes/party_actions.py:694, scenes/world.py:5944 |
| note_when_due | reply.yaml:20 | false | (f850 block) "Off until its pair is measured." | 7 | 7 | reply.py 5, npc/life.py:470, npc/prompts.py:125; wrapper note_when_due() |
| condition_needs | road.yaml:10 | false | (c210) Trial campaigns can attach the need to its present holder | 2 | 1 | engine/road_rescue.py:10; data_check.py:842 validates |
| enabled | routines.yaml:14 (arrival_visits) | false | (c150) A passing local keeps one identity at each public meeting place | 5 | 5 | arrival_people.py 3 (39,81 and one more), routines.py 2 |
| enabled | legendary_effects.yaml:44 (id soulbound, list item 33) | false | none; engine/legendary.py:5-6 says an enabled effect nothing runs must say enabled: false | 2 | 2 | engine/items.py 1, engine/legendary.py 1 (the read is `e.enabled`; this row's count is for that attribute, GUESSED to be the field) |

String-valued switches whose shipped value is "off" (COUNTED same way):
| key | file | shipped | comment | lines | ex | where |
|--|--|--|--|--|--|--|
| position_passage | combat.yaml:11 | "off" | (c149) count uncertain position claims first; retry sends a contradictory passage back once | 4 | 3 | combat_scene 2, combat_position 1, data_check 1 |
| journey_clock | road.yaml:9 | "off" | (c152) off, count, or retry once against the traveled stretch | 12 | 11 | road_actions 5, exit_actions 4, journey_clock 2, data_check 1 |
| observation_answers.mode | voice.yaml:8 | "off" | (c125) The same playable observations can be compared with the current telling | 52 | 50 | the count is for the word `observation_answers`, a larger set than the one key: world 32, observation_answers 5, trail_writer 4, camp_actions 4, hunt_actions 3, data_check 2, and two more files |

Totals (COUNTED, s08c.py output "TOTAL lines 199 excl 188"):
- Boolean switches: 15 rows in the first table (keys: 12 distinct names plus "enabled" in 3 files).
  Their "lines" column sums to 2+12+1+2+28+7+44+10+1+4+4+7+2+5+2 = 131.
- The three string "off" rows: 4+12+52 = 68 (the 52 is the looser word `observation_answers`).
- 131 + 68 = 199 lines over all 18 rows; 188 excluding engine/data_check.py and comment-only lines.
- Wrapper call sites, not in those numbers: needs.on 1 outside needs.py (4 inside); markers.enabled 5; reply on() 2;
  move_names_zone() 6 (`grep -rnE 'move_names_zone\(\)'` over engine scenes npc llm storage services ui core);
  attributed() 1.

Nothing is read by NO code: every boolean switch above has at least one read outside data_check.py (COUNTED,
"ex" column; minimum 1). Not counted: tools/ and tests that set the switches.

False leaves excluded as data, not switches (COUNTED: 48 false leaves less the 15 switch rows = 33; the
classification is my reading of the key names, GUESSED): accessories.yaml rarity.*.world (5); features.yaml
kinds.*.deeper (8); situations.yaml rulings.changes.*.better (12); the four tongue `contracts: false` keys
(quirks.yaml rime, sunscar; speech.yaml eldervale, cinderhold; comment "(f714) speaks without contractions") (4);
ability_traits.yaml buffs.manashield.allies; bosses.yaml tiers.captain.last_stand; improv.yaml effects.pose.roll;
situations.yaml thinking.arms.off.think (4). 5+8+12+4+4 = 33.
Zero leaves: `needs.yaml stages[3].checks: 0`, `accessories.yaml rarity.{crude,common,uncommon}.uses: 0` are values of
a quantity, not switches (READ by key name). The 473 zero leaves were not each reviewed; only those with
switch-like key names (regex in s08b.py) were.
Other places that read as switches but are not in data/rules false/off: `config.py` (123 lines) and
`core/updates.py` (UPDATE_CHECK) hold environment switches; not surveyed (NOT COVERED).

# 6. The tests

- Files in tools/sim: 966 .py files, of which 948 end `_test.py` (COUNTED: `ls tools/sim/*.py | wc -l`; the
  s08d.py script uses glob `tools/sim/*.py` = 966, `_test.py` = 948). Total lines in them: 170,314 (COUNTED, s08d.py).
- Lines of code outside tools/ for comparison: 412 .py files outside tools/ docs/ saves/ data/ installer/
  (s08d.py `PYFILES`; section 5 used a slightly different filter and counted 425 because it included `data/` and
  `installer/` dirs, a filter difference).
- 20 largest by lines (COUNTED, s08d.py):
| lines | file |
|--|--|
| 1195 | page_words_848_test.py |
| 1087 | approaches_826_test.py |
| 966 | own_words_845_test.py |
| 903 | situation_ruling_547_test.py |
| 887 | floor_holds_772_test.py |
| 816 | hour_run_819_test.py |
| 784 | road_rescue_live_relief_c210_test.py |
| 772 | road_rescue_live_report_c210_test.py |
| 772 | fall_once_768_test.py |
| 763 | road_relief_write_c210_test.py |
| 751 | turned_side_774_test.py |
| 725 | ground_815_test.py |
| 710 | approach_859_test.py |
| 706 | recall_827_test.py |
| 698 | carried_faults_781_test.py |
| 677 | breaks_after_action_770_test.py |
| 631 | first_time_notes_854_test.py |
| 630 | turn_counts_820_test.py |
| 623 | server_522_test.py |
| 608 | perks_combat_test.py |
- Recorded sessions under data/replay (COUNTED, `ls data/replay/sessions`): 3 sessions: stub_fight, stub_party,
  stub_short, each with calls.jsonl, inputs.jsonl, meta.json, start.db, turns.jsonl. `git ls-files |
  grep -c '^data/replay/sessions'` = 15 tracked files. Also under data/replay (COUNTED, `ls data/replay`): scripts/,
  saves_v16/, and YAML case files (approaches, cases, event_cases, gate, interp_cases, ruling_cases,
  ruling_cases_act, ruling_cases_complex, ruling_cases_feat, scenes). Total files under data/replay:
  `find data/replay -type f | wc -l` = 32.
- How the suite is run (READ tools/run_suite.py:1-40): plain scripts in tools/sim, run several at a time
  (`-j N`, default two short of the processors, at least 2, at most 16, f791); `--only a,b` by name substring;
  `--changed DIR` picks tests touched by a change since DIR (a copy of the last release) using a record of what
  each test ran (tools/suite_ran, kept in tools/sim/.ran.json, git ignored); `--passed` exits 0 if a full run passed
  on the files as they are; `--busy`. A test with the line `# suite: serial` runs alone, after the others. One lock
  on saves/.suite_running; a full run waits (1200 s), a --changed run waits 2 s and exits 75. Each test runs with a
  saves folder of its own under <outdir>/saves_of and logs under <outdir>/logs_of (MERAVIA_LOGS); a fence refuses a
  write to the project's own logs/ and recordings/ (f741, f779). Walked file types: .py .yaml .js; skipped
  folders include saves, logs, .git, .claude, .venv, models, build, dist.
- `assert ` statements in tools/sim (COUNTED, `grep -rn "assert " tools/sim/*.py | wc -l`) = 4789 lines. The
  suite's tests are plain scripts, so many checks go through helpers, not assert; those were not counted
  (NOT COVERED: helper-based checks such as `ok(...)`).
- Test files that assert on exact prose (COUNTED, method: Python `ast`, a test file counts when at least one
  `assert` statement's test expression contains a string constant longer than 30 characters; s08d.py): 38 files,
  120 such assert statements in all; 4 files hold 5 or more. This undercounts (helper-based checks, comparisons
  against names bound to variables, and `in`/`==` on text read from data are not seen) and overcounts nothing
  that I checked; I did not read the 38 files to confirm each compares told wording (GUESSED that these are
  prose assertions; the string could also be a path or a message to a failing test: the test expression only,
  not the assert message, was inspected).

# 7. Comments that mark unfinished or stand-in code

Command: s08d.py, regex per pattern over every line of the 412 .py files outside tools/ docs/ saves/ data/ installer/.
Case-insensitive except TODO/FIXME/HACK (case-sensitive, word-bounded). Lines are counted per pattern, then
distinct lines overall.

| pattern | regex | lines | top files |
|--|--|--|--|
| TODO | `\bTODO\b` | 0 | |
| FIXME | `\bFIXME\b` | 0 | |
| HACK | `\bHACK\b` | 0 | |
| "for now" | `\bfor now\b` | 19 | engine/battlefield.py 3, scenes/party_actions.py 2, scenes/world.py 2 |
| "temporary" | `\btemporar(y\|ily)\b` | 9 | llm/contracts.py 2, llm/support_reader.py 2, engine/battlefield.py 1 |
| "legacy" | `\blegacy\b` | 60 | llm/action_reading.py 17, scenes/world.py 8, llm/backend.py 5 |
| "old path" | `\bold path\b` | 0 | |
| "until f" | `\buntil f\d+` | 2 | llm/gateway.py 1, llm/launch.py 1 |
| "stand-in" | `\bstand-in\b\|\bstand in\b\|\bstandin\b` | 98 | simlib.py 18, scenes/world.py 15, llm/backend.py 13 |
| "not yet" | `\bnot yet\b` | 52 | npc/prompts.py 4, engine/matters.py 3, engine/situations.py 3 |

Distinct lines across all patterns: 240 (COUNTED). Top 20 files by distinct matching lines (COUNTED):
scenes/world.py 27; simlib.py 20; llm/backend.py 18; llm/action_reading.py 17; engine/combat.py 7;
engine/operation.py 7; services/fight.py 6; engine/actor.py 6; scenes/combat_scene.py 6; llm/gateway.py 5;
llm/contracts.py 4; npc/prompts.py 4; storage/saves.py 4; engine/battlefield.py 4; llm/errors.py 4;
scenes/party_actions.py 3; engine/budget.py 3; scenes/contract_turn.py 3; engine/matters.py 3; storage/campaign.py 3.

Reading note (READ): most "stand in", "for now", "legacy", "not yet", "temporary" hits are ordinary English or
domain words (a person "stands in" a place; "legacy" is a field name on an operation's register and on action reading;
"stand-in" is also the test model's name, simlib.py's StandIn). Counts therefore overstate unfinished code. The
quotes below are the ones whose text reads as a stand-in, a stopgap, a pending switch, or old versus new code.

30 quoted lines (READ, path:line):
1. llm/gateway.py:279  `try:   # (f515) through the game's own interface; until f528`
2. llm/launch.py:2  "on a machine below the minimum card. Behind the switch until f528 (only DND_BACKEND=runtime reac...
3. engine/actions.py:26  "or worn at a time, a person where the handler finds its own. The player is not yet told; th...
4. engine/combat.py:157  `position_tags: list[str] = []  # temporary personal facts of position: elevated, covered, c...
5. engine/encounters.py:126  `"""Maybe produce an encounter: (creature, fighters). Fighters are all of one kind for n...
6. scenes/arc_actions.py:192  `out["plain"] = True   # (f469) plain for now: a later turn's tail dresses it (redress_...
7. scenes/party_actions.py:332  `console.note("  (only Maren, for now: say 'hire Maren')" if mentor.tutorial_on(self....
8. engine/actor.py:317  `"legacy": list,   # the tasks asked for while an operation held the save's transaction open`
9. engine/actor.py:89  `"line_untold": _f(LINE, fresh=list),   # the passage operations told by a stand-in`
10. engine/turnlog.py:148  `rows[-1]["stand_in"] = True   # (f464) a passage of the line could not be written; a stan...
11. engine/interpreter_context.py:75  `"""A stand-in or an input's closing notice goes directly through the gate, out...
12. engine/interpreter_context.py:195  `"""(c160) Older pending pages have no projection marker. Recover only from th...
13. engine/features.py:151  `"""A legacy journal belonged to the original save slot. Its undated entries cannot prove...
14. scenes/world.py:1190  `# (c154) Legacy entries without a recipient belong to the original character.`
15. scenes/world.py:134  `self.passages: list = []   # (f464) the passages the line's operations queued: [kind, fn, s...
16. scenes/world.py:2067  `"""(f464) What the player reads when the line's passage could not be written: one plain li...
17. scenes/contract_turn.py:102  `return Decision("legacy", text, previous, legacy=tuple(reading.legacy))`
18. scenes/world.py:2670  `if decision and decision.legacy:`
19. llm/action_reading.py:59  `legacy: tuple[ActionIntent, ...] = ()`
20. llm/action_reading.py:88  "method must retain that scope. Never supply a default. A legacy move uses a visible pl...
21. llm/action_occurrences.py:45  "For physical or compound declarations, use occurrences INSTEAD OF effects/legacy. ...
22. llm/backend.py:26  "whatever source answered; a stand-in's answer in the old client's shape is read into a Reply ...
23. llm/backend.py:119  `"""(f518) The one way a request in the old client's shape is sent to a stand-in's function: ...
24. llm/backend.py:271  `raise Failure("unreachable", "this stand-in answers no chat")`
25. llm/errors.py:23  "... legacy is the (type, text) of the error the [old client raised]"
26. simlib.py:606  `"""(f518) A stand-in put in as the model's source (llm/backend.py use): call it ... to take exactly`
27. simlib.py:640  `"""(f518) The stand-in answering now, in the old client's shape (.chat(**k), .embed(**k)): ...`
28. simbot.py:1  `"""Plays a character from level 1 toward level 75 with the real engine and a stand-in model.`
29. storage/campaign.py:1238  `"""(f478) Whether npc_memory has its typed columns (an older save on its way through i...
30. data/rules/reply.yaml:19-20 (not .py; for contrast, READ)  "Off until its pair is measured."

Observation (READ): nothing in the code uses TODO, FIXME or HACK; the "pending" marks are feature numbers
("until f528", "dormant until f527"), switches in data/rules (section 5) and phrasing like "Off until its pair is
measured".

# 8. Largest functions outside tools/

Method (COUNTED, s08d.py, read-only): `ast.parse` every .py file outside tools/ docs/ saves/ data/ installer/
(412 files, 0 parse errors); for every `FunctionDef` or `AsyncFunctionDef` (including methods and nested defs) length =
`end_lineno - lineno + 1` (so docstrings and comments inside count). 7591 functions in all.
Functions of 100 lines or more: 56; 200 or more: 10; 300 or more: 6; 500 or more: 1.

| rank | lines | function | file:line |
|--|--|--|--|
| 1 | 690 | check | engine/data_check.py:549 |
| 2 | 374 | _apply_damage | engine/combat.py:1875 |
| 3 | 369 | _act_ability | engine/combat.py:2712 |
| 4 | 363 | on_talk | scenes/world.py:5532 |
| 5 | 336 | ruled | engine/situation_parts.py:880 |
| 6 | 310 | understand | scenes/world.py:3394 |
| 7 | 249 | _express_more | engine/spellcraft.py:314 |
| 8 | 239 | _generate | llm/gateway.py:245 |
| 9 | 235 | interpret | scenes/world.py:4808 |
| 10 | 213 | make_server | ui/gui/server.py:128 |
| 11 | 182 | check | engine/situations.py:213 |
| 12 | 180 | on_wait | scenes/world.py:6729 |
| 13 | 179 | command | scenes/world.py:4231 |
| 14 | 178 | run_step | scenes/world.py:3705 |
| 15 | 171 | operation | scenes/world.py:1726 |
| 16 | 170 | resolve | engine/act.py:1104 |
| 17 | 166 | turn | scenes/world.py:2645 |
| 18 | 166 | start_cataclysm | engine/events.py:977 |
| 19 | 166 | enemy_turn | engine/combat.py:3590 |
| 20 | 154 | plan | engine/ability_slots.py:82 |
| 21 | 148 | material_inspection | scenes/part_actions.py:358 |
| 22 | 141 | road_event | scenes/road_actions.py:367 |
| 23 | 136 | problems | engine/situations.py:775 |
| 24 | 130 | play | main.py:90 |
| 25 | 130 | build_min_max_int | llm/gbnf.py:289 |
| 26 | 129 | problems | engine/threads.py:569 |
| 27 | 129 | start_thread | engine/pulse.py:336 |
| 28 | 128 | capture | engine/observation_answers.py:187 |
| 29 | 126 | observed_page | scenes/witness_publication.py:94 |
| 30 | 126 | _bind | llm/action_occurrences.py:306 |

Eight of the thirty are in scenes/world.py (COUNTED from the table: on_talk, understand, interpret, on_wait,
command, run_step, operation, turn).

# What I did not cover
- Renames: churn counted per path without `--follow`, so moved files split their counts.
- Churn of tools/ files, and of data/ files, except as they appear in section 2b and 4.
- c172 to c209 history: not in this branch's log as prefixed commits (section 4d).
- Config/environment switches outside data/rules (config.py, core/updates.py, env vars); zero-valued numeric
  switches were screened by key name only.
- Helper-based test checks (not `assert`), and whether each of the 38 prose-assert files truly asserts told wording.
- The 53 docs commits since e3171af; the 8 main-only commits beyond subject and date.
- Line count of what a function does or its complexity; only line spans.
