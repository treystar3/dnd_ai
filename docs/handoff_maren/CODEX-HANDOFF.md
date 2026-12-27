# CODEX-HANDOFF: Maren, a mentor worth missing (f1054 to f1059)

From: Claude (cloud thread "Make Maren a memorable mentor"). For: Codex, until Claude is back. The owner asked on 2026-12-26 for a handoff that lets Codex go on with this work, and for all of it to be on GitHub.

Everything you need is in this repository, on the branch `claude/project-thread-0mgz12`. **This folder is for the handoff only: take it out (`git rm -r docs/handoff_maren`) before the branch is merged.**

## 1. What the owner asked for

"I also want a large effort to be put into fixing Maren. She often barely works and when she does she's annoying, confusing, or completely forgettable. ... The player should both learn about the game and ideally create some lasting affection for Maren before she leaves." (2026-12-26)

Done means four things: she works every time, she is interesting, she teaches the game, and a player is sorry to see her go.

**Nothing of this goes to main without the owner's own typed words that name it.**

## 2. Start

The game's code is finished at `44eadc0`, on main at cd315f95; the commit after it only adds this folder. Work on a branch of your own from the tip of this one, `codex/maren-mentor`.

| Commit | What |
|---|---|
| 77c8b7e | The first plan, docs/design/87. It is out of date: `doc/87_as_built.md` here replaces it (job 4) |
| fc50a57 | f1054: what somebody says unasked is written as a passage |
| 7a71a23 | f1055 to f1057: her own voice, her days as a table, the troll that waits on one word |
| 703d5b9 | f1058: her stay, her letter, migration 23 for older saves |
| 81e4515 | f1059: her old script deleted |
| 44eadc0 | What reviews, blind readings and plays found, mended |

Only 44eadc0 is meant to pass as a whole. The ones before it are cuts of one joined tree, for reading.

**Where you run decides what you can do.**

| Job (section 5) | In a cloud container | On the owner's PC |
|---|---|---|
| 1 Whole suite | Yes, on Linux | Yes, and it must pass there before a merge |
| 2 Blind score of the thirteen plays there are | Yes | Yes |
| 3 Recordings | Done; the stamp waits for the owner's yes | The same |
| 4 Doc 87 | Yes | Yes |
| 5 New plays, and their score | No: they need the local model | Only when the owner says that the model server may run: AGENTS.md forbids starting it, as the card is shared with their game |
| 6 The owner's answers | Yes | Yes |

Two rules of AGENTS.md cannot be kept to the letter here, so ask the owner once, at the start, if their message has not settled it: whether you may commit to `codex/maren-mentor` and push it, and whether a commit may stand while the 14 tests that wait for the stamp fail (section 4).

`C:/Users/tstil/...` paths in CLAUDE.md and AGENTS.md exist on the owner's PC only. In the cloud, write what you would put in the thought log or the evidence folder into this folder instead: `thought-log-entries.md` holds mine, for a session on the PC to add with log.py.

## 3. How it is built, in six lines

Read `doc/87_as_built.md` first (sections 1 to 4 for the owner, 5 to 7 for you; places written `{{...}}` are figures still to come).

- Her days are rows in `data/world/mentor.yaml` (`day`), one picker (`engine/mentor.py` now, true_of, moment_of), one sayer (`npc/unasked.py`), one door in the scene (`scenes/mentor_actions.py` mentor_event).
- She answers by the townspeople's two calls. The second writes in her voice from WHO, AROUND, KNOW, FOR and SHAPE, after her own sample exchanges (`npc.own`).
- What she knows is `npc.knows`: a row is handed over when it is true and either the first call picks it or the line is close to one of the row's `asked` questions.
- `stands` says where the two of them stand, and is always told.
- She is told of as "she" everywhere, and "you" is always the player. The old "you are Maren, they are the player" made the model swap the two.
- The first thing to try when an answer is wrong is what she was handed, not the wording of a prompt. Nearly every fault below was a fact she did not have.

## 4. Where it stands

**Tests.** A whole run in the cloud (Linux) of the version just before the last small mends: 1,005 passed, 20 failed. Of the 20:
- 5 were real and are mended in the head, each passing on its own since: acting_character_630, board_click, ground_drawn_816, signed_862, start_here_rows_f933. Four were tests or a word in a table to bring up to date; the first was one word in scenes/combat_scene.py.
- `phone_lan_c140` never passes on Linux, on main either.
- 14 wait for the recordings to be stamped again: budget_cached_538, budget_data_459, datahash_split_718, golden_replay, imports_514, isolation_456, layers_517, load_and_slow_526, narrow_reads_641, rebless_527, rebless_keeps_732, rerun_end_731, stand_in_518, think_ab_533. Why the recordings differ is known (job 3); I looked into layers_517 only and take the others to have the same cause.

**So no whole run has been made of 44eadc0 itself. That is job 1;** anything outside those 14 (and `phone_lan_c140` on Linux) is real.

**Plays on the real model.** Thirteen games on the version before the last mends (`plays_new/`, 63 to 101 typed lines each): all thirteen reached the pay with her there, got the carving and found her letter after she left; no deaths, no lesson that stopped. These are the bot's counts and the game's end state, not a judgement of how good she is. Today's game for comparison is in `plays_today/`: 0 of 12 reached the pay with her. Nobody has scored the new ones blind yet.

**What those plays showed, all mended in 44eadc0 but not played since:**
- She sniped at a player who said "I don't need help". She now takes no offence and says the guild house is there whenever they want it.
- She thought the player was the one carving wood. What she is at is now told before the lines about "you".
- At the pay she only said why it was a badger. She now says it is for you, and that she has cut at it since you met.
- She counted days by the hour, so coming back a few minutes earlier the next morning got silence. Days go by the calendar now.
- Asked how her brother is, she said he was dead. The row about him now answers that question.
- On her last day "Good luck out there" got "See you at the gate". She now always knows that it is her last day and that she goes alone, and has a row for goodbyes.

## 5. What is left, in this order

**1. The whole suite** on your branch: `python tools/run_suite.py` (in the cloud `python3 tools/run_suite.py -j 4 --no-record`, about 25 minutes on four cores). Mend what is real. Done when only the 14 of section 4 fail (and `phone_lan_c140` on Linux).

**2. Score the thirteen plays blind** (`plays_new/`) against today's (`plays_today/`). Take off what tells the two sets apart (title lines, "[the fight pane closes]", the end state), give them random codes, and have fresh readers who know nothing of the work answer for each game: what does she say that could only be said to this player; what would you remember of her tomorrow; how sorry are you to see her go, 1 to 5; which moments annoyed or confused you, quoted; what did you learn about playing. `play/hers.py FILE.md` prints only what concerns her. The bars are the table in section 2 of `doc/87_as_built.md`: 5 or more such lines a game, 4 or more of 5, and 2 above today's. If she misses them, that is the finding to work on, not the bars. These plays are older than the last mends (section 4), so faults listed there as mended do not count twice.

**3. The recordings: every difference is explained, only the stamp is left.** I replayed the three on main (cd315f95) and on 44eadc0 to their ends and compared the whole state, every word shown and every request:
- stub_party: no difference.
- stub_short and stub_fight: every call is made and every outcome is the same. A saved fight no longer has three fields of hers (`mentor_in`, `mentor_line`, `mentor_saved`), all empty there. "Using an item does not spend the turn" comes at half health and no longer at the first wound (f1058; decision 4 in doc 87). The fight reader is told that an item can be handed to an ally (f1057), and in stub_short one request says whom you last spoke to.
- To see it again: `python docs/handoff_maren/compare/whole.py CHECKOUT stub_short OUT.pkl loose` for each of the two checkouts, then `whole_diff.py A.pkl B.pkl`; `reqs.py` and `reqs_diff.py` do the same for the requests.

They are stamped with the `rebless` skill, only on the owner's yes, once, on the tree that is merged. Compare again if you change data or a request.

**4. Doc 87.** Edit `doc/87_src.md`, not the filled one; `python docs/handoff_maren/doc/make.py` fills each file and line from this checkout. Fill the `{{...}}`, replace docs/design/87_maren_a_mentor.md with the filled one, and commit. `doc/check_87.md` lists what a check against the code found; all of it is corrected in the source. If a line of hers changes, `doc/sentences.py` makes `sentences.md` again.

**5. One more round of plays, on the version with the last mends.** `play/route2.py` is a player with one of seven tempers who reads the game's state between lines; `serve_game2.py` serves a game for it through the window's own bridge; `keeper.py` holds one model server up; `batch2.sh` shows how a set was started (it reads the folders from `W`; I ran it on Linux with two servers, never on Windows). One game at a time is right for the PC. Tempers, classes and seeds to repeat: curious mage 32, gruff ranger 34, warm warrior 31, joker bard 33, terse priest 35, warm monk 36, hand warrior 11, ignore warrior 61. If time is short: curious, warm, gruff and ignore. Rent no machine without asking the owner.
   Look for: a past she makes up; an answer that goes against her record; "you" and "she" swapped; the goodbyes on her last day; the first visit the morning after the pay (she should offer you Dov's cold mug). Then score them as in job 2.

**6. The owner's answers.** Section 4 of doc 87 holds seven questions, each built the way I recommend. They have not been shown to the owner yet. `doc/sentences.md` sets each sentence the owner approved in November beside what it is now. GOALS.md:152 asks that new lines are read blind, mended and read blind again before the owner reads them; that is done for her lines (`doc/lines_report.md`), but not for the plan itself: have a fresh reader go through it first. Then ask, in one short message, with one line to type that names the merge.

## 6. Known and not mended

Hers:
- When none of her rows bears on a question, the plain answer of the first call is dropped and the second call may make something up. That is how the brother died. I tried handing the plain answer over for every such question (`plain_for: [asks_place, asks_them]` in data/rules/voiced.yaml) and took it back: it is not measured, and four checks of own_voice_1055 hold the other way. Worth measuring; look at truth first and at flat answers second.
- "Morning. Any carts?" was answered by a clerk and not by her, in a room where she had not spoken yet that day.
- "Run, Maren!" while she holds the troll can be taken as the word to strike. "Can I hold it?" (her sword) can lose her answer.

The whole game's, seen on the way: a bet is read as dice and paid at once ("Bet you five silver I get more wolves than you"); the narrator had her wiping tables at the inn when she was at the guild house; the help says nothing of stamina, mana or healing.

One idea for the owner, not built, because it comes near their answer that no favour is asked at the parting (doc 48:36): on her last day, "If they come in behind me, tell them which way I went." A blind reader said that being trusted with something was what the ending lacked.

## 7. The owner's decisions about her that bind the work

- Points to tell: yes (2026-12-26). Each moment tells her what has happened and what to say; the model finds the words; what she leaves out is asked for once more, and the second answer stands.
- She does not fight the wolves; she fights the troll only. The first hunt can be neither lost nor run from.
- She never stops the player on arrival, joins no party, and asks no favour at the hand-in. She stays some days and leaves by the place's clock.
- No new rule that matches the player's typed words: the reader decides ("one reader").
- No dash character in story text, no length limits on what she says, no line for one scenario only.
- Any sentence the owner approved (K1 to K5, L1 to L5, E1 to E13 in doc 48) is shown to them, old beside new, before it changes on main.

Other work that waits for the owner's typed yes, and that you should not merge without it: f1050 (cut 8, with its stamp) and f1052 (it touches the same places in on_talk and voice_for; whichever lands second runs standing_by_863, voiced_1033, remark_850 and f1052's tests again). f1053 is set aside. If main moves, bring main into this work first. The next free feature number is f1060.

## 8. Things that cost me time

- Never edit a tree while a suite runs in it. Run suites in a second worktree at a fixed commit, and check that the checkout really moved.
- `python tools/run_suite.py --only a,b` for a few tests. gone_937 takes about five minutes.
- `whole.py` and `reqs.py` leave a pickle you name; keep it out of the repository.
- The gateway refuses "I" in the passage call; her letter is a call of its own.
- A change to what the reader of typed lines is told is measured on the corpus before and after (town: 280 of 349; fight: 28 of 32).
- "The capital" lies north of Parth: the map's y runs downward.
- What the model is told in one sentence it mixes into the next: put what is hers before what is yours.

## 9. When Claude is back

Leave a note in this folder whose name begins with `CLAUDE-REVIEW`: your branch and head, which of the six jobs are done with their figures, what you changed in her lines (old and new), and what the owner has answered in their own words. I read it first and go on from your branch.

## What is in this folder

| Folder | What |
|---|---|
| `doc/` | `87_as_built.md`, the plan as it stands, with its source and `make.py`; `sentences.md`, the approved sentences old beside new; `her_lines.md`, every line of hers from the data; `lines_report.md` and `check_87.md`, what two readings found |
| `plays_new/`, `plays_today/` | The thirteen new games; today's twelve, with a README and `counts.py` |
| `play/` | The bot, the game server for it, `ab.py` (asks logged calls again with words changed) and `hers.py` |
| `compare/` | The recordings on two checkouts, whole and by request; `check_data.py CHECKOUT` runs the start-up check on the data |
| `thought-log-entries.md` | My entries for the thought log on the PC |

## Changes

- 2026-12-26 18:56 -0800 | claude opus 5.6 | Written, on the owner's request
- 2026-12-26 19:25 -0800 | claude opus 5.6 | Moved into the repository and made to work from GitHub alone; job 3's differences explained
