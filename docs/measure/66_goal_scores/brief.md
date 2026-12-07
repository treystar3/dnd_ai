# Your task

You are one of several independent readers. Each of you works alone and sees nothing of the others.

Below is a sheet of twelve goals for a game project, and then one design for that game's engine, written as a summary
with pseudocode. Read all of it. Score the design on each goal. Then say which changes to the design would raise its
scores the most.

## Rules

- You are told nothing about where the design comes from or how far it has been built. Judge it as it is described.
- Judge only from this file. Do not open, list or search any other file or folder, and do not use the web. If you do open
  anything else, say so at the end.
- Be critical. A design that reads cleanly on paper can still fail a goal. Do not praise.
- Use plain words and keep it short.

## Part 1. A score for each goal

For each of G1 to G12 give a score from 1 to 100 for how well this design, built as described, serves that goal:

- 90 and up: it would meet the goal with ordinary engineering.
- about 70: it serves the goal well, with weak spots you can name.
- about 50: it serves the goal in part; a main piece is missing or doubtful.
- about 30: it mostly leaves the goal unmet, or works against part of it.
- 10 and under: it cannot meet the goal.

If the design neither helps nor hinders a goal, write `neutral` and no number. With each score give one or two sentences:
what in the design serves the goal, and what holds the score down.

## Part 2. What would raise each score the most

For each goal you scored under 80, name **the one change to the design** that would raise that score the most, and the
score you would then give.

**A change must be infrastructure:** a change to what the engine keeps, to a rule or mechanism, to what the model is
asked, or to how the parts fit. Say it concretely: what is stored, who decides, what the model is asked and with what
answers. "Measure it", "test it", "benchmark the model", "tune it" and "write more content" are not changes to the design
and will be ignored. A change must stay inside the limits of G7 and G11: the engine decides every number and state
change, and the model is a 12B model on the player's own card.

## Part 3. Your top three

Across all goals, the three changes you would make first. For each: the change in two or three sentences; which goals it
lifts and by how many points each; what it costs (model calls, state, work to build); and what it might harm.

## The form of your answer

Write your reasons first, under the three parts. Keep the whole answer under 1,000 words. Then end with this block,
filled in, exactly in this shape:

```
SCORES
G1: NN
G2: NN
G3: NN
G4: NN
G5: NN
G6: NN
G7: NN
G8: NN
G9: NN
G10: NN
G11: NN
G12: NN
TOP
T1: lifts=G2+10,G3+20 | the change in one sentence
T2: lifts=G10+15 | the change in one sentence
T3: lifts=G9+15,G11+5 | the change in one sentence
OTHER_FILES: none
```

Write `neutral` in place of a number where you gave none.

---
