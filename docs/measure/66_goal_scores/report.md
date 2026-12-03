# The proposed engine scored against twelve goals, and what would raise the scores most

**Written by Claude Code (Fable 5.2) on 2026-12-02 for the owner.** The owner asked for blind readers to score my
proposal on how well it serves each goal, and then for what would raise their scores the most, as infrastructure and not
as more testing.

Nothing was run: no game, no model, no card. No code was changed.

**Marks.** `[counted]` a count from the readers' own reports in `readings/`. `[mine]` my judgment.

**What was scored.** The proposal as it now stands: doc 65's recommendation with doc 66's rules for things
(`the_design.md`), against twelve goals drawn from GOALS.md in your words (`goals.md`). Six readers, each alone: three on
Opus, three on Sonnet. They were told nothing of where the design came from. Three were given the design's own list of
open points and three were not.

---

## 1. The scores

Means of the six readers, with the range `[counted]`. On the scale they were given, 70 is "serves the goal well, with
weak spots you can name" and 50 is "serves the goal in part; a main piece is missing or doubtful".

| Goal | Mean | Range |
|---|---|---|
| G8 Infrastructure, not patches; easy to build on | **75.0** | 72 to 78 |
| G7 The engine decides; the model names, describes and speaks | **69.7** | 60 to 78 |
| G1 A world that is real, not a stage set | **62.5** | 55 to 68 |
| G12 Lines of several actions | **62.3** | 55 to 68 |
| G2 The game is a dungeon master: creativity is honoured | **57.0** | 55 to 62 |
| G10 Several players | **56.7** | 52 to 60 |
| G11 Fits the model, the card and the clock | **55.7** | 50 to 62 |
| G6 Writing a reader wants to keep reading | 54.7 | 45 to 65 |
| G9 Flat over a long campaign | **51.8** | 48 to 55 |
| G3 Decisions matter, and creative solutions are rewarded | **50.3** | 42 to 55 |
| G4 No two runs alike | 45.8 | 40 to 55 (four readers; two wrote "neutral") |
| G5 People who feel like people | 45.5 | 40 to 50 |

The mean of all scores is 57.6. **No goal reached 80, and only one passed 70.**

- **The readers agreed with each other.** No goal's range is wider than 20 points. Opus and Sonnet came out the same
  (57.0 and 58.1).
- **The design's own list of open points made no difference** to the scores (58.0 with it, 57.1 without), and the readers
  who did not have it proposed the same changes. So the proposals below are not echoes of my own list.
- **G4, G5 and G6 say little about the design.** It does not cover how places and people are generated, how a person's
  voice is kept, or how the prose is written; the packet said those systems are fixed underneath and did not describe
  them. The readers scored what they could not see as missing. Section 4 has the one point there that is the design's.

**Limits.** I wrote the summary of my own design. The readers are AI models of one family. Nobody scored a revised
design, so every gain below is a reader's own estimate, not a second score.

---

## 2. What would raise the scores most

Seven changes, in order of the gain the readers themselves gave them. For each: how many of the six proposed it, the
mean gain they estimated, and how I would make it.

| | Change | Proposed by | Their mean estimate |
|---|---|---|---|
| 1 | Bound the list: reach, families, a second pick | 6 of 6, in every reader's top three | G9 +18, G11 +15 |
| 2 | Let the world grow, by one rule | 4 of 6; the other two would class each new name at once | G2 +14 (those four); G1 +12 (all six, with a check of the telling) |
| 3 | Ask what in the scene enables the act | 6 of 6 | G3 +19, G2 +5 |
| 4 | A party round | 6 of 6 | G10 +15 |
| 5 | Steps that say what they need, bound when reached | 6 of 6 | G12 +14 |
| 6 | Keep the ruling, the die included | 6 of 6 | G7 +12 |
| 7 | Tags through a table | 5 of 6 | G8 +7 |

`[counted, from each reader's own figures; the grouping is mine]`

### Change 1. Bound the list: reach, families, and a second pick

**The fault.** The list grows with everything the character knows, so the reader's prompt grows as the save ages, and a
12B model must pick from 200 or more codes. "In reach" was never defined.

**The change.**
- **Reach is defined by state:** this place and its parts, the people here, things here and carried, the ways out, the
  lasting effects the character knows of here, an open question's answers, a fight's moves. That is the local list: a few
  dozen entries, the same size on day one and day three hundred.
- **Everything else folds into family offers,** one entry each: go to a place I know; buy or sell here; use an ability;
  speak to or of someone who is elsewhere. The families are a list in data.
- **A step that picks a family gets a second short call,** under a grammar that holds only that family's entries.
- **One judging call for the whole line.** Every step the reader marks "something else" is judged in one batched call, not
  two calls a step. A line of fifteen improvised steps then costs one judging call, not thirty.
- Scenery ids and kept answers belong to their place and fade under a cap.

**Cost.** No extra call when a line stays local; one short call when it picks a family.
**What it might harm.** A line that crosses two families needs both stages and may bind to the wrong one.

**One version I would not take.** Three readers would cut the list by the embedder's score against the typed line. That
decides by the wording of the line what the reader is allowed to see. It is the present engine's cut, and it is the thing
the records most often show hiding the right answer. The version above is decided by state alone.

### Change 2. Let the world grow, by one rule

**The fault.** A thing the narrator names becomes "scenery with no weight". It cannot be entered or used. A player who
asks "is there a back door?" has no path at all: my rule for a thing the engine does not hold covered only taking it.
All six readers noted that such scenery cannot be entered or used, and one called it "the stage set again". It is, and I
had missed it.

**The change.** One kept question for anything named that the engine does not hold, whoever named it:

```
is_it_here(the name, the place and its kind):
    # one short call, asked once per place and name, and kept: a no included
    no, nothing like it here
    a thing                  -> the "what is it?" rule for things (doc 66)
    a part of this place     -> made real: an id, its kind from the place's own kinds, and what it holds
                                rolled by the engine's own tables, as a part's contents are today
    a way out                -> made real, leading where the engine's map rules say
    a person                 -> made real by the engine's own rule for a person appearing
```

The engine makes it, caps it (so many new parts a place, so many a day) and keeps the answer. "Something else" aimed at
nothing on the list comes here too. This is your Stage 4 row: "A plausible request ... is a question put to the world ...
The ruling is kept, a no included ... What is made is real". The present engine has the pieces as three separate rules;
this makes them one.

**It also removes something.** With this rule the narrator no longer has to list the new names it used. A name becomes
real when someone reaches for it. Five readers disliked that list: it puts machinery into the narrator's answer.

**Cost.** One short call the first time a new thing is reached for.
**What it might harm.** Sprawl, which the caps must catch, and rooms that are real but hollow.

**A second half the readers also wanted, which I rank lower.** All six would check the telling against the record. Four
would have the narrator list the events it told, as codes, for the engine to compare; two would ask a separate closed
question about the passage. The first is the narrator reporting on itself, and the second is one more call a turn. I
would keep the engine's existing checks on a passage and add either only if they prove too weak.

### Change 3. Ask what in the scene enables the act

**The fault.** How hard an improvised act is comes from a table, so a clever plan and a lazy one roll the same. Your own
ruling is not in the design: a strong success may match an ability's strength "only when something real in the scene
enables it ... otherwise it lands a tier weaker". Every reader said so.

**The change.**
- The judging call gains two answers. **What it relies on:** up to three codes from the list, or none. And **"this cannot
  happen here",** with a reason from a closed list, for the wings.
- Every thing, part and lasting effect carries tags from the closed list. A table in data says which tags help which
  kind of attempt. A thing the engine did not author gets its tags once, with its kept "what is it?" answer.
- **The engine decides.** If a named code is in reach and its tags fit the kind of attempt, the band eases one step and a
  strong success may land at full strength. If nothing enables it, the result lands one tier weaker.
- The model never sets a band, for an act or for a new lasting effect. Bands come from tables.

**Cost.** No new call; a few more tokens in an answer.
**What it might harm.** A clever act that leans on a thing nobody tagged is under-rewarded.

### Change 4. A party round

**The fault.** "One character acts at a time" is not a table of friends acting together. Shared narration and shared
credit were not designed.

**The change.**
- Each player's line is read on that player's own card, against that character's own list.
- The host merges the plans into **one ordered round** and commits its steps in order.
- Characters whose steps act on the same lasting effect in a round share its credit.
- **One shared passage in the third person,** written from what everyone present can perceive. What only one character
  perceives goes to that player alone.
- The party is a holder, so a lasting effect can be on the party.

**Yours to decide:** the order of steps within a round, and whose card writes the shared passage.

### Change 5. Steps that say what they need, bound when reached

**The fault.** The whole line is bound before step one runs, so "run to the log then lift it" meets a log that is out of
reach. Nothing in the reader's answer says which step needs which.

**The change.** Each step carries its words and a **needs** field: none, or step N. Step one is bound at once. After each
step commits, the engine rebuilds the list and binds the next step against the world as it then is. A step whose need
failed is held back. This is how TADS handles several commands in one line (doc 65, F12).

**Cost.** Up to one short call for each later step that could not be bound at the start.

### Change 6. Keep the ruling, the die included

**The fault.** The design says the die is rolled each time. So a failed attempt, typed again, gets a new roll.

**The change.** A ledger of rulings keyed by the actor, what it was aimed at, the kind of attempt, and the state of what
it was aimed at. Typing the same attempt again returns the kept outcome. A new enabler, or a change in the target,
changes the key, so a better approach earns a new roll and repeating oneself does not.

**Yours to decide.** Your Stage 4 row keeps a ruling on what exists. Whether the outcome of an attempt is kept the same
way is not ruled, and the present engine rolls again on each line.

### Change 7. Tags through a table

**The fault.** A new tag needs code in every rule that should read it. I criticised the prototype for exactly this.

**The change.** One table in data maps each tag to what it does to each family of offers: blocks it, eases it, enables it.
The list builder applies the table once. A rule declares the tags it reads, and a tag that nothing reads fails the
startup check. A new tag is then a row of data.

---

## 3. What the readers proposed that I would not take

- **Cutting the list by the embedder** (three readers): section 2, change 1.
- **A cap on improvised steps in a line, with "not this turn" for the rest** (two readers; one said about four). You set
  fifteen actions a line.
- **A token budget for the narrator** (one reader). You removed length limits.

---

## 4. The three goals outside the design

G4, G5 and G6 scored lowest. All six readers asked for a kept voice record for each person, and four for a check
against repeated wording. The project has systems for both today; the packet did not describe them, because the design
does not change them. So those scores mostly measure what the readers were not shown.

One point there is the design's: the narrator's list of new names, which five readers thought would leak machinery onto
the page. Change 2 removes it.

---

## 5. What this did and did not show

- **It agrees with my own evaluation on three points** (creativity is not rewarded; the list grows; a party is not
  designed) **and found three I had missed:** the world cannot grow, a ruling is not kept, and steps do not say what they
  need.
- **The gains are estimates.** Each reader said what score they would give after their own change. No reader scored a
  design with the changes made, and the gains cannot simply be added.
- **Scores like these have failed to predict play in this project before** (doc 64 section 6.5).
- Change 1 and change 5 pull against each other on time: one saves calls, the other spends them.

**Files.** `goals.md`, `the_design.md` and `brief.md` are the packet, frozen in commit `804ec33` before any reader saw
it. `readings/reader_1.md` to `reader_6.md` hold each report word for word.

---

## 6. Added after reading the LoRA tests (2026-12-02)

The owner asked whether Codex's tests of models before and after LoRA training change any of my answers: "Because
something hasn't worked yet doesn't mean it can't later under a different structure or with more training".

**What the tests measured** `[measured: C:/Users/tstil/.codex/scratch/meravia-reader-next-round/REPORT.md and
eval/final-semantic-results.json, read by me]`. On 2026-11-28 Codex trained two readers on a rented card: Gemma 12B and
Granite 3B, each from 64 reviewed examples, in 94 and 26 seconds of training, for about 47 cents. On 40 held-out lines:

| | Whole reading exactly right | Used only what the scene held, and copied the player's words exactly | Full result for the player |
|---|---|---|---|
| Gemma 12B, before | 0 of 40 | 0 of 40 | 2 of 40 |
| Gemma 12B, after | 27 of 40 | 40 of 40 | 3 of 40 |
| Granite 3B, before | 2 of 40 | 10 of 40 | 2 of 40 |
| Granite 3B, after | 22 of 40 | 38 of 40 | 3 of 40 |

The tuned Granite's median call was 1.06 s against 3.29 s for the ordinary reader, on that card.

**What that shows.** A strict new answer format, which the untrained model could not follow at all, was learned from 64
examples. And the gain barely reached the player: Codex found 16 correct readings that the engine had no way to carry.

**Limits.** Every grader was an AI. The 40 lines are ten families around one seller. The "before" is a model meeting a
format it had never seen, so it is a floor, not the model's understanding: the ordinary reader, in its own format,
reached the intended state on 27 of the same 40. Nothing was trained on judging whether a method works, on the narrator,
or on choosing from a long list.

**Answers of mine that rested on what the untrained model did, and change:**

1. *Fold the kind of attempt into the reader's own answer.* I disagreed, because a narrow question had beaten a wide one.
   That was the untrained model. A trained reader got nine fields a deed right on 27 of 40. **Now: build it so the
   judging can be asked in the reader's call or apart, as one setting in data.**
2. *Two results an act, not three.* I called three a return to the wide ruling that measured badly. **Now: the number is
   data, and can rise as a trained judge earns it.**
3. *The narrator lists the events it told.* I disagreed: the narrator reporting on itself. **Now: not as things stand,
   but it is trainable, and the engine can label the training pairs itself, since it holds the record.**
4. *A separate check of the passage.* I disagreed for use in play, on a helper that got 4 of 8 right. Every checker the
   project measured was untrained. **Now: a small trained checker is a fair candidate, on one condition that does not
   change: it may send prose back, and may never veto an action.**
5. *Copying the player's words.* Doc 65 says word spans "should never again be the binding", because the untrained
   reader dropped words. Tuned Gemma copied them exactly on 40 of 40. **That claim of mine is overturned for a trained
   reader.** A check that demands a quote of the player's own words, which three readers of the first blind reading
   wanted, becomes dependable.
6. *Judging whether a method works.* I called it the weak step that nobody has solved, on the untrained model's 8 wrong
   of 12. It is a small classing task with a labelled bench of 139 lines already written. **It is the most trainable
   thing in the design, and my pessimism about it was about the untrained model.**
7. *Choosing from the list.* I put it at about 40% that the 12B picks well from the whole list. A trained reader kept to
   what the scene held on 40 of 40. **My estimate goes up; I will not put a number on it without a measure.**
8. *Smaller models.* Doc 65 repeats that they were "not close". Untrained. The tuned 3B was within five readings of the
   tuned 12B at a third of the time.

**Answers that do not change,** because they rest on a ruling of yours or on structure, not on what a model can do: the
embedder's cut (a hidden option cannot be chosen, however good the model); caps on improvised steps and a budget for the
narrator; a closed vocabulary and stock phrases for the narrator; binding all later steps at once; filtering a shared
passage for each viewer. And every change in section 2 stands.

**The tests make the structural half stronger.** Understanding went from 0 to 27 of 40 and results for the player went
from 2 to 3. The loss was in the engine: correct readings it could not carry, and a later reader asked to work out again
what an earlier one had already grounded. One list, used by the reading, the check and the telling, is the answer to that.

**One more infrastructure change, which the tests ask for: build it to be trained.**

- **One fixed answer format for each seat** the model has: the reader, the judge, "is it here?", the narrator. An adapter
  learns the format it was trained on, so a format that keeps changing throws the training away.
- **Every call is logged with the engine's own verdict beside it.** In this design the engine often knows the right
  answer afterwards: the aim check passed or failed, the offer was open or not, the passage agreed with the record or was
  sent back. That is a labelled example each time, with nobody writing labels.
- **One adapter for each seat, on the one base model,** named by each request. The game's server can already load an
  adapter beside the base model `[read: tools/LORA.md, f529; I have not checked it on this tree]`. That needs no second
  model in memory, which is what the review of 2026-12-01 feared.
- **Widths in data:** how many answers a question carries, how many results an act may leave, one call or two. A trained
  model can then be given more without a redesign.

---

## 7. Added after reading the Claude sessions' own training work (2026-12-02)

The owner asked for this before the answers were folded into a revised design. A helper took the inventory
(`[checker]`, main folder: `tools/LORA.md`, `tools/lora_dataset.py`, `tools/lora_eval.py`, `tools/lora_train.py`,
`data/tools/lora.yaml`, the night logs counted but not read); I read the server's adapter code myself.

**What it is.** A whole pipeline from logged play to adapters, built from 2026-10-27 on: logged calls become training
files (answers the game accepted, and pairs of a draft sent back with the answer that replaced it); training runs against
a one-line instruction so the long rules can be dropped at play time; an adapter is scored by the game's own measures
with no model as judge; and the game's server loads adapters beside the base model, each request naming the one it wants.

**What state it is in.** It has never been run: no adapter, no scores before and after. Two faults the code audit found
in it were never mended, and its dataset tool drops prose that is not wrapped in JSON. The server's adapter loading has
been tested only against a stand-in server.

**Three things it corrects in section 6.**

1. **"A labelled example each time, with nobody writing labels" was half right.** The engine's verdict marks breaches: a
   draft sent back, a code out of reach. It does not mark a misreading. And of 60,364 logged calls in the main folder,
   only 760 can be used, because an adapter must be trained on the prompt the game now sends and the prompts kept
   changing. A log is a dataset only once the answer formats are frozen.
2. **A smaller trained model is not on offer.** I wrote that the tuned 3B came within five readings of the 12B at a third
   of the time. A second model beside the 12B does not fit a 12 GB card; Claude's review of 2026-12-01 and its own trial
   of a 9B model both say so. The route is one adapter per seat on the one base.
3. **Training comes after the structure, not with it.** Claude's approach review ("Later ... it waits until the reader's
   contract stops changing"), Claude's review of Codex ("Training cannot supply a missing option handle") and Codex's own
   report all say the same. So the design must work untrained first.

**What it adds.** Short instructions for a trained seat, as the lever on time. Pairs of a rejected draft and its
replacement, which the narrator's checks already produce. And your decision that trained adapters are off in group
scenes until a third-person set is trained.

The revised design is `docs/design/67_engine_proposal_revised.md`.
