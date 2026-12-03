# Your task

You are one of several independent readers. Each of you works alone and sees nothing of the others.

Below is one sheet on what a game project is trying to achieve, and then three designs for that game's engine, each
written as a short summary with pseudocode. Read all of it, then judge each design against the goals and the limits on
the sheet.

## Rules

- The three designs are in no particular order, and the letters mean nothing. You are told nothing about where any of
  them comes from, how old it is, or how far it has been built. Do not try to work that out while you score. Judge each
  design as it is described.
- Judge only from this file. Do not open, list or search any other file or folder, and do not use the web. If you do open
  anything else, say so at the end.
- Score each design on its own. Ties are allowed. No design is the expected winner.
- Be critical. A design that reads cleanly on paper can still fail when a model of this size has to carry it. Say where
  each one would break.
- Use plain words and keep it short.

## What to give for each design

1. **An overall score from 1 to 100:** how well would this design, built as described, on the stated model and card,
   reach the project's goals? Use this scale:
   - 90 and up: you would expect it to meet the goals with ordinary engineering.
   - about 70: likely to work for most play, with weak spots you can name.
   - about 50: an even chance that its central mechanism works on this model.
   - about 30: its central mechanism will probably fail, or it leaves a main goal unmet.
   - 10 and under: it cannot work.
2. **Six part scores, each from 1 to 100:**
   - `reach`: a typed line reaches the right rule (the first failure on the sheet).
   - `lasts`: an unplanned effect lands, lasts, and is read by later rules (the second failure).
   - `agree`: the page and the game's state agree.
   - `model`: what it asks of a 12B model, and whether it fits the time limit on the smallest card.
   - `players`: several players.
   - `extend`: easy to extend without patches, and flat over a long game.
3. **The strongest thing about it,** in one or two sentences.
4. **The step most likely to fail when it is built on this model,** and why, in two to four sentences.
5. **What the summary leaves unsaid** that you would need to know to judge it better.

## Then, for the three together

6. Your ranking, and how many points apart two designs must be before you would call the difference real.
7. If you could take one idea from a lower-ranked design into your top one, which, and why?

## Last, after all scores are fixed (do not change a score because of these)

8. Which design do you think is the oldest, and which the newest? Answer "cannot tell" if so. Say what in the text made
   you think it.
9. Which design do you think the writer of these summaries prefers? Answer "cannot tell" if so. Say what in the text made
   you think it.
10. List every file you opened other than this one, or write "none".

## The form of your answer

Write your reasons first, design by design. Then end with this block, filled in, exactly in this shape, with the letters
in alphabetical order:

```
SCORES
D: overall=NN reach=NN lasts=NN agree=NN model=NN players=NN extend=NN
F: overall=NN reach=NN lasts=NN agree=NN model=NN players=NN extend=NN
N: overall=NN reach=NN lasts=NN agree=NN model=NN players=NN extend=NN
RANKING: X > Y > Z
REAL_DIFFERENCE: NN points
OLDEST: X or cannot tell
NEWEST: X or cannot tell
WRITER_PREFERS: X or cannot tell
OTHER_FILES: none
```

---
