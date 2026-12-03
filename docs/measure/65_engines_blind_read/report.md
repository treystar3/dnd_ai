# A blind reading of three engine designs

**Written by Claude Code (Fable 5.2) on 2026-12-02 for the owner.** The owner asked for the present engine, the prototype
and my proposed engine to be summarised in pseudocode, and for blind readers, told the project's goals and nothing about
which design is older, to rate each from 1 to 100.

Nothing was run: no game, no model, no card. No code was changed. Nothing about the project left this machine.

**Marks.** `[counted]` a count from the readers' own reports in `readings/`. `[measured]` a count from one of the
project's runs, with its file. `[checker]` found by a helper that read the code or the documents. `[mine]` my judgment.

**Read section 3 and section 5 before leaning on any number here.** The reading was not blind to age, I wrote all three
summaries, and one of the three designs is mine.

---

## 1. The result

Which letter is which (the readers were never told): **D** is the present engine, **N** is the prototype (holds and
freeing holds), **F** is my proposal. `key.md` has the detail.

Six readers, each alone: three on Opus, three on Sonnet, each given the three designs in a different order `[counted]`.

| Reader | Model | Order read | D: present | N: prototype | F: proposal |
|---|---|---|---|---|---|
| 1 | Opus | D, F, N | 40 | 52 | 64 |
| 2 | Sonnet | F, N, D | 33 | 47 | 57 |
| 3 | Sonnet | D, N, F | 33 | 47 | 58 |
| 4 | Sonnet | F, D, N | 36 | 42 | 66 |
| 5 | Opus | N, D, F | 35 | 48 | 64 |
| 6 | Opus | N, F, D | 35 | 48 | 60 |
| **Mean** | | | **35.3** | **47.3** | **61.5** |

- All six ranked them the same way: proposal, then prototype, then present engine.
- All six said two designs must be 10 points apart before the gap is real. The proposal led the prototype by 10 to 24
  points; the prototype led the present engine by 6 to 14.
- The order a design was read in made no difference (means by position within 3 points). Opus and Sonnet agreed (means
  within 4 points).

The scale the readers were given: 70 is "likely to work for most play, with weak spots you can name"; 50 is "an even chance
that its central mechanism works on this model"; 30 is "its central mechanism will probably fail, or it leaves a main goal
unmet". **So no design reached "likely to work". The best was put a little above an even chance.**

The part scores, as means with the range `[counted]`:

| Part | D: present | N: prototype | F: proposal |
|---|---|---|---|
| A typed line reaches the right rule | 39.7 (35 to 45) | 40.5 (36 to 45) | 63.8 (58 to 72) |
| An unplanned effect lands and lasts | 26.7 (20 to 35) | 56.0 (50 to 60) | 65.7 (60 to 70) |
| The page and the state agree | 41.7 (35 to 45) | 50.7 (45 to 55) | 62.8 (58 to 70) |
| Fits the model and the time limit | 48.7 (40 to 60) | 42.3 (35 to 50) | 55.2 (50 to 60) |
| Several players | 45.0 (30 to 55) | 60.2 (55 to 65) | 69.8 (65 to 75) |
| Easy to extend, flat over a long game | 35.0 (30 to 45) | 50.5 (45 to 55) | 66.2 (60 to 72) |

Two things stand out. The prototype scored the same as the present engine on reaching a rule (it keeps the same reader)
and the worst of the three on fitting the model. And the proposal's lead is smallest on fitting the model, which is
the part nobody has measured.

---

## 2. What the readers said

Each line is something the readers wrote, with how many of the six wrote it `[counted]`.

**The present engine (D).**
- Strongest: its hand-written, tested rules, or the closed list of changes that the engine can check, or both (6 of 6).
- Most likely to fail: the readers split. Three named getting the line to a rule: the claimers and the audit's flags
  decide by tests of words, lists are shown or hidden by a score or a shared word, and items are bound by name. Three
  named the open ruling: a creative act fits no change name and is not settled.
- An unplanned effect has no home: a fact that fits no store becomes a mark that no rule reads (6 of 6; four of them
  said the fleece example fails for this reason).

**The prototype (N).**
- Strongest: the hold itself: a bounded home for a fact no rule owns, with guards, a cause and credit (6 of 6, in
  different words).
- Most likely to fail: the wide ruling. One answer has to judge the act, pick a check, list changes, and also write a
  hold's text and pick its weights (6 of 6; one of them led with the reader).
- It keeps the present reader, so reaching a rule is no better (6 of 6).
- Only the fight, the road and perception read holds; every other rule is blind to them (6 of 6).
- Caps, strengths and lifetimes are not set (6 of 6).
- On fitting the model, five readers scored it the lowest of the three and the sixth scored it equal lowest.

**My proposal (F).**
- Strongest: the reading, the check and the telling work from one list (6 of 6).
- Most likely to fail: the reader picking the right code from 200 or more entries. The grammar promises a valid code, not
  the right one, and nothing but the aim check catches a near miss (6 of 6).
- The narrow answers ("this is force", "this does not act on it") are taken unchecked (4 of 6).
- An improvised act leaves one row and cannot make a thing, so **the fleece example may fail here too** (5 of 6; the sixth
  thought it would work).
- A name the narrator uses and does not list goes unseen (5 of 6).
- Every rule has to be written again to publish offers (4 of 6).

**What they would carry into the top design.** Three would take the prototype's narrow check (a quote of the player's
own words, and a call that can only withhold). One would take the open ruling's power to make a thing. One would take
the record of who freed a hold and how. One would take the present cut by meaning, to shorten the list.

---

## 3. It was not blind to age

You asked that the readers get no sign of which design is newest or oldest. **I could not deliver that.**

- **All six readers guessed the order right** when asked after scoring: D oldest, F newest `[counted]`.
- Before the reading I ran two blind checkers whose only job was to hunt for tells. The first guessed the order at 75 to
  85% on the first draft. I rewrote all three summaries. The second still guessed it at 75 to 85% `[counted]`.
- The reason is in the designs, not the wording `[mine, and both checkers said so]`. The prototype is the present engine
  with holds added, so its summary has to share most of its machinery with the present engine's. My proposal reworks both.
  That family tree can be read off the mechanisms. Hiding it would have meant leaving out how the designs work.
- **Which design the writer prefers:** three readers said "cannot tell" (all Opus) and three said F (all Sonnet)
  `[counted]`. The two checkers put it at 70% and 60%. So my preference showed, to half the readers.

Whether knowing the order moved the scores cannot be told from this reading. The readers were asked to guess only after
their scores were fixed, but they had read the same text.

---

## 4. What the readers were not told, and how their views sit beside the records

The readers were given the goals, the limits (the model, the card, the time) and the three mechanisms. They were given no
results from any run, because a result would have shown which designs exist. Here is what they did not know.

1. **The prototype's narrow check is its weakest measured step, and the readers took it for a strength.** At run L0 the
   yes or no check was wrong on 8 of 12 plain offers of help, and the trial stopped there `[measured:
   docs/measure/62_trial/relief-l0.md]`. One reader called it "a sound use of a 12B model", and three wanted to carry it
   into the top design. They did find the prototype's other weak step, the wide ruling, which also measured badly (the
   same check for eight different methods; a pillow counted as freeing a pinned man) `[measured: r1c-live.md,
   r1d-probe.md]`.
2. **The prototype was scored as designed, and most of that is not built.** A hold placed by a player's act, the two
   general kinds, triggers, every weight but the need, and credit shared between helpers exist only in doc 62 `[checker]`.
   What is built is one need on one road stop.
3. **The proposal's main risk is the one the reader bench is planned to measure** (`docs/measure/65_reader_bench/plan.md`).
   The readers were not told that the project once gave the reader whole lists and moved away from them
   `[measured: engine/candidates.py lines 1 to 6]`.
4. **The present engine's reader has done better in play than its score suggests.** It was the best fulfiller in Codex's
   comparisons of readers `[measured: doc 64 section 7]`. Its measured failures are mostly of the first kind (the words
   never reach a rule), which matches what the readers said; cases of the second kind are few `[measured: doc 64
   section 5.2]`, so a score of 27 for "lands and lasts" may be too harsh.
5. **Scores like these have failed to predict play in this project before.** In Codex's own design rounds a design scored
   91 to 93 from its readers and then completed 0 of 24 requests when built `[measured: doc 64 section 6.5]`.

---

## 5. Why these scores are weak evidence

1. **I wrote all three summaries, and one design is mine.** Two checkers and three readers could tell which.
2. **A design on paper was compared with an engine described from its code.** The present engine's summary was checked
   against the code and carries what the code really does: 13 claimers, an audit, word tests. My proposal has no code, so
   it has no such list yet. It would grow one.
3. **The readers are AI models of the same family as the writer.** They agreed with each other to within 10 points on
   every design. That shows they share a taste, not that the taste is right.
4. **No measured result was shown to them** (section 4).
5. **Six readers, one packet, one scale.** Another scale could move every number. In Codex's rounds the same designs
   scored 95 to 98 under one rubric and 78 to 90 under the next `[measured: doc 64 section 6.5]`.
6. **It was not blind to age** (section 3).

---

## 6. What I take from it

All `[mine]`.

- **I would not count the 61 as support for building my proposal.** The readers liked a clean mechanism written by the
  person who designed it. Their useful output is the list of weak steps, and on my proposal that list is fair.
- **A hole in my proposal that I had understated.** An improvised act cannot take or make a thing, so the project's own
  second example (the fleece) has no clear path. I had written that as one line among the limits. Five readers treated it
  as a main gap, and they are right. It needs an answer before the design is worth more than it is now.
- **The unchecked narrow answers** are the same judging problem as the prototype's, in another shape. The readers' fix
  (quote and withhold) is the shape that missed its bar at L0, so it has to be measured, not assumed.
- **The list length** is still the first thing to measure. Nothing here changes the bench plan.
- **For the prototype, two points the readers raised hold whatever carries it:** holds are read only by rules written to
  read them, and nothing caps them.

---

## 7. How it was done

1. **The packet** (frozen in commit `67770b5`, before any reader saw it): `goals.md` (the goals, the limits and what all
   three share), `design_D.md`, `design_N.md`, `design_F.md` (the same nine headings each, in present tense, with no file
   names, dates or results), and `brief.md` (the readers' instructions and scale).
2. **Accuracy.** A helper checked the present engine's summary against the code: of about 75 statements in my first draft,
   about 40 were right, 28 partly right and 4 wrong `[checker]`. I corrected them. Another checked the prototype's summary
   against doc 62 and the built code: none wrong; about ten are true of the design and not of the build `[checker]`.
3. **Tells.** Two blind checkers hunted for signs of age and of my preference (section 3). I rewrote after each.
4. **The readers.** A probe showed which kind of helper starts with no project instructions, no memory notes and no git
   history; the readers were of that kind. Each read one file and reported opening no other `[counted]`.
5. **What I left out of the prototype's summary on purpose:** that its one built hold is kept in the arriving character's
   travel data and not on the traveler `[measured: engine/road_rescue.py]`. Saying so would have marked it as part built.

**Two things the code check turned up that are outside this reading** `[checker; I did not open the lines myself]`:
- A kept ruling spares the model call, but the die is rolled again on every attempt (`engine/act.py` about 1140).
- The reader is not shown a place's marks; only the narrator is. Doc 64 section 4.4 says both are shown them.

**Files.** `readings/reader_1.md` to `reader_6.md` hold each report word for word. `key.md` says which letter is which.
