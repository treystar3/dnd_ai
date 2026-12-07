# 71. What the trial branch adds, feature by feature

**What this is.** A report for the first decision of doc 70: which tree the engine stands on. It lists what the trial
branch (`codex/trial-62`) holds that the working line (`play/faults`) does not, one Codex feature at a time, and says
for each whether it runs for every player or sits behind a switch that ships off.

**Status.** A report, made on 2026-12-03. It changes no code. Its recommendation is mine; the choice is the owner's.

---

## 0. Read this first

### 0.1 The answer in seven lines

1. Codex reserved 111 feature numbers, c100 to c210. **34 run for every player, 11 run in part,** 37 are behind a
   switch that ships off, 13 are tools or tests only, and 16 were never built.
2. So the trial branch is not the working line with trials bolted on. It plays differently, in 45 ways, with every
   switch at its shipped value.
3. Two of those 45 are **your own decisions** that exist nowhere else: fifteen actions for one typed line, and the
   reader being shown the last few turns.
4. One of them **takes away something you had ruled to keep:** what an improvised act used to do to the world by
   itself on a success.
5. **Nothing can be brought across piece by piece.** Features c100 to c209 arrived as two commits, and they change the
   same files.
6. So the choice is not "which code". It is: **do you accept those 45 as part of the game?** If mostly yes, the engine
   stands on the trial branch and the 50 that are off or tools-only are taken out first. If mostly no, it stands on
   the working line and what you want is built again by hand.
7. I now recommend the trial branch. In doc 70 I leaned the other way, because I believed the additions were mostly
   switched-off trials. They are not.

### 0.2 How it was made, and how claims are marked

A script listed every file the trial branch changed since it left the working line (commit `e3171af`, 2026-11-27),
which feature tags its added lines carry, every switch, and each feature's reservation note. Six helpers then read
the features range by range and one read the changed files that carry no tag. **Nothing was run.** Whether a feature
is on for every player was decided by reading who calls its code, not by playing.

- `[counted]` by the script or by a search; the files in `docs/design/71_two_trees/` give the command.
- `[read: T3]` read in the code by the helper whose report is `T3.md` in that folder.
- `[mine]` my judgment.

| Report | Covers |
|---|---|
| `RAW.md` | The script's output: every feature number, every changed file, every switch, every reservation note |
| `T1.md` | c100 to c112 and c125 to c127 |
| `T2.md` | c113 to c124 and c128 to c136 |
| `T3.md` | c137 to c164 |
| `T4.md` | c165 to c189 |
| `T5.md` | c190 to c210, and what c210 leans on |
| `T6.md` | The 99 changed files that carry no feature tag |

---

## 1. The count

| | Features | Which |
|---|---|---|
| **On for every player** | 34 | Section 2 |
| **On in part** | 11 | c101, c112, c130, c131, c132, c140, c170, c172, c181, c201, c210. Section 2 says which part |
| Behind a switch that ships off | 37 | Section 3 |
| Tools or tests only | 13 | c124, c153, c165 to c168, c185, c186, c192, c193, c194, c196, c203. Two of them, c168 and c186, keep code in the game's folders that only tools call |
| Reserved and never built | 16 | c113, c115, c116, c117, c120, c123, c127, c141 to c146, c173, c174, c184 |
| | 111 | c100 to c210 `[read: T1 to T5]` |

**In lines `[counted]`.** Outside the tools and the documents the trial branch changes 323 files: 40,613 lines added,
2,537 removed, 138 files new. The tools gain another 51,385 lines, 292 of their files new tests. By the sizes of
whole modules, about 17,800 of the 40,613 can be reached only through a switch that ships off (doc 70, section 3.10);
the rest, more than half, is in code a player's turn can reach.

**The working line has moved one commit since** (f867, 11 files), plus uncommitted work in the main checkout
`[read: T6]`.

---

## 2. What every player gets on the trial branch and not on the working line

"Changed" means the working line did this another way. "Added" means it did not do it. `[read: T1 to T6]`

### 2.1 Hunting and the wild

| Feature | What it does | |
|---|---|---|
| c104 | A quarry that flees alive leaves tracks to follow; a hunt and its wounds carry across turns and saves | added |
| c105 | A fight's ground carries the hunter's terrain; companions can be posted at known spots | changed, added |
| c107 | A hunter can watch, shadow, approach or withdraw from a group in sight | added |
| c108 | The reader of a hunting line gets a fixed set of quarry deeds | added |
| c110 | A second scouting of a camp is refused earlier than before; only someone present and awake supplies camp words | changed |
| c111 | A passage is checked against what the hunter can see of the quarry | added |
| c112 | "Attack the wolf" with none in view attacks the one found. Its other half is off | changed |
| c121 | For a character with Know Your Quarry or Hunter's Mercy, each creature met has an identity and tracks of its own, saved. For anyone else the call at every fight's start does nothing | added, with the gift |
| c114 | Hunter's Mercy: a spared foe lies unconscious where it fell. The new stage sits in every path that deals damage and acts only for a character with that gift | added, with the gift |

### 2.2 Starting gifts, and gear

| Feature | What it does | |
|---|---|---|
| c114, c118, c119, c121, c122 | Gifts offered at character creation when the draw lands on them: Hunter's Mercy, Rain of Arrows, Defer Your Action, Chalk Door, Know Your Quarry, Detect Magic, an alias with its own standing and warrants, Expected Guest | added |
| c133 | Reforging and enchanting fit what the item can carry | changed |
| c134 | Armor weight, set thresholds and field rolls read worn gear in one way | changed |
| c135 | A legendary item's text matches what the engine does | changed |
| c136 | An on-hit effect belongs to the weapon that carries it | changed |
| no tag | A starting kit adds a spare weapon when the abilities chosen need two kinds; some classes may draw a volley or a deferring form | added |

### 2.3 People, gifts and speech

| Feature | What it does | |
|---|---|---|
| c100 | An improvised act settles each person it names (here, gone, unavailable, new) before anyone appears | changed |
| c101 | An offer of work and the "work" action are checked against the terms spoken. Its other half is off | changed |
| c103 | Speech after a move goes to the listener who is there on arrival | changed |
| c106 | A fresh character opening the contract board is given a first request and a nearby expedition | added |
| c169 | A gift to a townsperson is kept in their possessions, costs one more model call, and can be asked back | changed, added |
| c177 | Rulings and passive help use the acting character's real neighbours. The same as before for one player with nobody posted; it differs with a second character or a companion at a station | changed |
| no tag | Law, standing and court are worked for each character, and for each face only when a character has the disguise gift | changed |

### 2.4 The reader, the turn and improvised acts

| Feature | What it does | |
|---|---|---|
| **c159** | **Fifteen actions for one typed line, where the working line allows three.** The reader's answer ceiling rises from 700 to 3,200 tokens. **Your decision of 2026-11-27,** recorded in the trial branch's `GOALS.md` only | changed |
| **c160** | **The reader is shown this character's last three turns.** A line that repeats a recent choice costs one more model call. You asked for it in the same decision | added |
| c172 | A line that proposes a recent choice again, or copies earlier words, with nothing to repeat makes no improvised turn. Its other half is off | changed |
| c175 | Each accepted step has a saved receipt. Nothing in the game reads them back yet; only tests do | added |
| c171 | An ability step is worded by the ability's name | changed |
| c201 | A ruling's changes to things that can be carried are checked against the player's own words, and one that does not match is refused; an act on oneself changes nothing. Its other half is off | changed |
| **c181** | **An improvised act no longer bars a way, makes a place safer or spreads news by itself on a success.** The preview that was to replace it is off. The row for f603 in `GOALS.md` says what the old path made true on a success is kept | **takes away** |
| c202 | Reaching a quest's search site no longer searches by itself; the player chooses to | changed |
| c207 | `#help` with a question answers it privately, without spending a turn | added |
| c102 | A passage that contradicts a failed lock or a refused handing-over is caught and rewritten. This is `operation.transfer` and `engine/outcome_prose.py` | added |
| c109 | A place the narrator names with one of 29 listed words becomes real only when the word is a noun there | changed |

### 2.5 Screens, saves and several players

| Feature | What it does | |
|---|---|---|
| c137 | Only one screen holds a character; typed input goes through a gate for that character | changed |
| c138 | Each typed line is saved as a receipt before the game reads it. This is where `console.action_result` comes from. It adds save version 21 | changed, added |
| c139 | A kept view of passages, panes and fights for each character | added |
| c140 | The first window opened holds the character; a second waits, and can take over. The phone itself needs a campaign enrolled in its trial | changed |
| c178 | A scene for each character over one campaign. Nothing in the game opens a second one yet | no visible change |
| c179 | Gear is claimed from the saved shelf inside the paying transaction | changed |
| c180, c130, c131, c132, c170 | Internal changes with no visible difference for one player. Their trade and routing halves are off | none seen |

### 2.6 The road, where trial 62 sits

| Feature | What it does | |
|---|---|---|
| c210 | With its switch off, every stop where someone needs help still gets a new event and prompt, a "need" as that person's doing, a road option in the reader's request, and a check of what was written that can roll the step back. The need itself, the relief check and its roll are off | changed, added |

---

## 3. What is off, by its switch

All 37 `[read: T1 to T5]`. None of this runs for a player as shipped.

| Switch | Ships | Features |
|---|---|---|
| `observation_answers.mode` in `data/rules/voice.yaml` | "off" | c125, c126 |
| `bind_typed_trades` in `data/rules/inventory.yaml` | false | c128, c129, c147, c148 |
| `verify_purchase_authority`, same file | false | c182, the largest: 19 code files and 17 tests |
| One or other of those two keys | false | c176, c195, c197 |
| One key each in `data/rules` | off | c149, c150, c151, c152 |
| `DND_LODGING_AGREEMENTS` | off | c154, c155, c156 |
| `DND_INVESTIGATION_EVIDENCE` | off | c157, c158, c161, c162, c163, c164 |
| Five journey switches | off | c183 |
| `DND_ACTION_CONTRACT_PILOT` | off | c208, c209. c209's own switch ships on, and does nothing in a campaign the pilot did not mark |
| One switch each (c187 has two) | off | c187, c188, c189, c190, c191, c198, c199, c200, c204, c205, c206 |

**One of the 37 leaves edits outside its switch.** c198 changed how every journey reads the road's stops
(`engine/roads.py`, `scenes/world.py`). The checker could not confirm from the shipped data that the result is the
same as before.

The module `llm/passage_checks.py`, which doc 69 leans on, came with c149. Its one caller is the model's door, fed by
three scenes, and each of those feeds is behind one of these switches (c149, c150, c152). So as shipped it changes
nothing a player sees `[read: T4]`.

---

## 4. Six things to know before choosing

1. **Two of your decisions live only on the trial branch.** Its `GOALS.md` has two rows the working line lacks: the
   fifteen actions with the reader's view of earlier turns (c159, c160), and that harmless inventions in a passage are
   not grounds to refuse it (c163, which is off) `[counted]`.
2. **c181 removed behaviour against a recorded decision** (section 2.4). I have not found a ruling of yours that allows
   it. It was read, not run.
3. **Several features change what the working line does, with no row in `GOALS.md`:** quest sites no longer search by
   themselves (c202), a gift costs a model call and can be refused (c169), an improvised change to a thing is refused
   when it does not match the player's words (c201). Each may be what you want. None is recorded as your decision.
4. **It cannot be taken apart with git.** Features c100 to c172 are one commit (`9df9f86`, "unite the Codex
   worktrees"), c173 to c209 are another (`092ca27`), and both edit the same files. `scenes/world.py` alone differs
   by 2,378 lines added and 507 removed `[counted]`.
5. **The save versions collide.** c138 adds version 21 and so does the working line's f867 `[read: T3]`. You have ruled
   that old saves need no migration, so this is a renumbering, not a problem.
6. **Its tests were added, not replaced:** 292 new test files, 72 changed, none deleted `[read: T6]`. Whether the whole
   suite passes on the trial branch I do not know. Nothing was run.

---

## 5. What trial 62 itself leans on

c210 is 1,080 lines of game code and 11,823 lines of tools and tests `[read: T5]`. Its game code calls into these, none
of which the working line has:

| It uses | From |
|---|---|
| `scenes/shared_road.py` | c198, which is off |
| `engine/act_outcome.py` | c201 |
| `presence.people_for`, `presence.companions_here` | c177 |
| `storage/material_writes.py` | c182, which is off |
| `scenes/encounter_watch.py` | c107 and later |
| `standing_account` in `scenes/standing_actions.py` | An untagged change |

So on the working line c210 could not be carried over alone. Doc 70 moves where its hold is kept in any case
(section 3.9 there), so on either tree its game code is rewritten in part. Its method is what stays.

---

## 6. The two choices, side by side `[mine]`

| | Stand on the working line | Stand on the trial branch |
|---|---|---|
| What you get at once | Only code you approved feature by feature. 38,000 fewer lines; 25 fewer switches | Everything in section 2, your two decisions, trial 62 as built |
| What must be done first | Build again, by hand, each thing wanted from section 2. Nothing merges | Take out the 37 that are off and the 13 that are tools only. Bring in f867 and the uncommitted work |
| What needs your ruling | Which of the 45 you want | Whether you accept the 45, and c181 |
| The pieces doc 70 uses (the declared result, the record of moves, a scene for each character) | Built again | Present |
| Risk | The rebuilding is the kind of rework you want to stop | 45 features never reviewed for the main line become the game |
| Size of the first job | Unknown, and large: 45 features across one 2,400-line difference in the turn | Bounded: each of the 50 is unreachable as shipped, so taking it out cannot change play. Some leave small pieces in the turn that run and do nothing, which must go too |

---

## 7. What I recommend, and why it changed `[mine]`

**Stand on the trial branch, on three conditions.**

1. **You read section 2 and say which of the 45 you do not want.** Each one you strike has to be unpicked by hand, so
   the fewer the better; but this is the approval your sandbox rule asks for, and nobody has given it.
2. **The 50 features that are off or tools-only are removed before anything else is built.** Each removal deletes its
   switch, its modules and its tests. This is stage 0 of doc 70 made concrete, and it is the one place where the
   "about 17,800 lines" leave the tree.
3. **c181 is ruled on:** restore what an improvised act did on a success, or record that it is gone.

**Why I changed.** In doc 70 I leaned to the working line because I took the additions to be mostly trials behind
switches, with a short list of pieces worth carrying over. The count says otherwise: 45 of 95 built features are on
for every player, two are your own decisions, and nothing can be carried over without rebuilding it. Rebuilding by
hand what already exists is the rework this planning is meant to end.

**What would change my mind again.** If you strike most of section 2. If the suite does not pass on the trial branch.
If a look at the always-on features finds them as fragile as the trials.

---

## 8. Yours to decide

These replace decision 1 of doc 70.

1. **Do you accept the features of section 2 as part of the game,** with any you name struck out?
2. **c181:** is what an improvised act did by itself on a success restored, or gone?
3. **May the suite be run on the trial branch** before the choice is final? It uses the stand-in model and no card.
   This session has run nothing, by your rule.

**Answered by the owner on 2026-12-03** (recorded in doc 72, section 9).

1. The engine stands on the trial branch, once its whole suite has run on a scratch copy and passed, or each
   failure is explained. Which of the 45 are struck is still to be said, feature by feature. The run was made the
   same day: 941 of 948 test files passed, and the seven failures are each traced in doc 72's folder, in
   `SUITE.md`. That answers what section 4, item 6 of this report could not: the suite had never been run. The
   owner read the seven and said the tree is final.
2. Neither restored nor simply gone. An improvised act's change is named by its ruling, checked by the engine and
   kept as a lasting fact that records what sustains it and how it ends. It is not built yet.
3. Yes, on a scratch copy.

---

## 9. How far to trust this

- **Read, not run.** "On for every player" means a helper found a path from the turn to the feature's code with no
  switch on it. A path that exists is not a path a player often takes.
- **Seven helpers on a smaller model.** Each report lists what it could not determine. Three features have a part
  marked as not determined (how often c107, c108 and c172 matter in play).
- **Features are tied to code by their tags.** 99 changed files carry no tag (2,572 lines); one helper read the 40
  largest and found 25 on for every player.
- **I have not judged the quality of any of the 45.** The only review of Codex's work is of its approaches (doc 64,
  section 6.2), not of these features one by one.
- **Many of the 45 matter only to some players.** Several act only for a character who took a particular gift
  (section 2 says which), or only with a second character. "On for every player" means no switch stands in the way.
- **The fact check, 2026-12-03.** Three more helpers checked about 140 claims against the code, each feature's path
  among them. Their reports are `FC1.md`, `FC2.md` and `FC3.md` in the same folder.

  | | Right | Close | Wrong | Could not be checked |
  |---|---|---|---|---|
  | Sections 2.1 to 2.3 (22 rows) | 16 | 5 | 1 | 0 |
  | Sections 2.4 to 2.6, 4 and 5 (34 claims) | 25 | 8 | 0 | 1 |
  | Sections 0.1, 1, 3 and 6 (about 85 claims) | about 75 | 7 | 0 | 3 |

  No feature listed as on turned out to be behind a switch that ships off, and no feature listed as off turned out to
  be reachable, with one caution: c198 (section 3). The one wrong claim was mine: I wrote that c121 gives every
  creature an identity, and it does so only for a character with one of two gifts. It and the 20 close ones are
  corrected above. The five counts were confirmed to sum to 111 with every number in exactly one group.
