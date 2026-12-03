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
