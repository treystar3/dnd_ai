# 88. The answer door

**Status (2027-01-01): the first three questions are built as f1237 on `claude/answer-door`, not merged.** The owner, 2027-01-01: "Yes, door first",
to "Build the answer door first, starting with a test of the real model?", and "Yes, build it", to the plan for the watch, a reforged item and the
Executioner.

Marks: `[owner]` the owner's words, `[mine]` a choice made where the owner had not chosen, `[measured]` counted in a run, `[open]` left for later.

## 1. What it is for

The owner, 2026-12-31: "word matching is not to be added any more to the game whenever it can be helped as it is a never ending chase of finding
holes to fix" `[owner]`. When the game asked something, a word in the next line decided the answer: "how long is the jail time exactly?" went to jail,
"im not paying any fine" paid it, and "whats under the mask" sent the Executioner away `[measured]`.

The class it covers: **a question that stands with its answers printed under it, answered in the player's own words.**

## 2. What the player sees

- The answers are numbered, and say what they cost or what they are.
- A number, the printed words, or the answer's own word alone ("pay", "jail", "new") is taken at once. No model is asked.
- Any other line is read by the model against the printed answers.
- An answer read that way that spends coin, days or an item's rolls, or begins a fight, is said back with what it means, and waits for a yes. So is a plain
  yes to the Executioner's question. **Running from the watch and letting the Executioner go do not wait.**
- A line that gives none of the answers gets the question again, and no other deed is read until it is answered. **The watch is the exception:** the
  third such line in a row is still taken for running, which adds to what the character is wanted for.
- If the purse changes while the watch's question stands, it is asked again with what it costs now before any answer is taken.

## 3. How it works

```
a line is typed while a door question stands, and no fight is on:
    it can no longer be answered (the case closed, the guard gone for good, the item gone;
        for the watch and the Executioner, another place)                          -> it goes, by its own rule
    it would cost this purse something else now                                    -> it is asked anew
    the line is a number of the list, an answer's printed words, or its own word   -> done
    an answer waits for a yes:
        a plain yes -> done        a plain no -> the question again
        other words -> the model: is it a yes?   yes -> done     anything else -> go on with this same line
    the Executioner's question, a plain yes -> said back, and waits for a yes        a plain no -> he goes
    the model: which printed answer does the line give?
        no pick came      -> the question again, nothing changed
        one, for good     -> it is said back and waits for a yes
        one, not for good -> done
        "if"              -> "It has to be one of these as it stands.", and the question again
        "none"            -> the question again; at the watch the third in a row is running
```

- The numbers are always those of the first list, also while a yes is waited for. A typed 1 never means two things.
- The questions, their answers, their costs and every line shown are in `data/rules/questions.yaml` `door`, checked at startup. The door is
  `scenes/answer_door.py`. A kind has its asking (`ask_door`), `stands_<kind>` and `settle_<kind>` on the scene.
- The pick is a short question of its own (`llm/gateway.py choose`, task `answer_pick`): one of the numbers, `if` or `none`, and no other word can come back.
  It is asked outside the line's operation, as the other calls an operation needs are (f485).
- `reads` in the data is the switch: a kind taken out of it still takes numbers, printed words and a plain yes or no, and asks no model.
- **One question at a time (any question since f1260, not only the door's).** The watch and the quest's next step wait while any question stands, a
  companion's errand among them: the watch then asks as soon as it is answered (after one at the door, on the next line), the quest at the end of that line. A companion asks at a later
  arrival. The buttons that walk or trade print it again, as they refuse in a fight. A question a command asks over it (`#allocate`) keeps it
  underneath. **A line is never read for both:** it answers the one shown last or lets it go, and nothing else, and the one underneath is then asked
  again.
- A fight that comes while one stands is fought first. The question is asked again when it is over.

**Tried and taken out:** letting the Executioner wait while other lines are read as usual, which is what the approved plan said. He is told, not a person the
game has in the room, so the narrator was told that nobody was there to answer. Talk with him while he waits needs him in the room as a person, which is
work of its own `[open]`. For the same reason a line read as letting him go is not read a second time for what else it says: the game answered "There's no
one here to let go."

## 4. Why a question of its own

On 121 fresh lines on which two readers agreed `[measured]`:

| Way | Right | Acts wrongly |
|---|---|---|
| The word rules it replaces | 49 | 25 |
| A slot in the line's one big reading | 85 | 5 |
| A short question of its own | 113 | 1 |

The model is as sure when it is wrong, so its odds decide nothing. Hence the yes before coin, days, rolls or a fight `[mine]`.

The build, on 80 new lines on which two labels agree `[measured]`: right on 65, acts wrongly on none. The word rules on the same lines: right on 30, act wrongly
on 30. By place: the watch 23 of 27, a reforged item 25 of 26, **the Executioner 17 of 27**. What is missed gets the question again.

## 5. The rulings it touches

- **One reader** (GOALS.md, 2026-11-22): "The line is read once by the model, for everything the engine needs". This is a second, small reading, made only
  while one of these questions stands. The owner was told so before saying yes.
- **A deed at an open question** (2026-11-24): "Every other question keeps a deed as its answer, as before". At these three a deed that gives none of the
  answers is no longer taken as one.
- **However they want** (2026-11-08): "The goal should be that the player can tackle this however they want". That was said of the world's situations. Here the
  words are free and the answers are not: the Executioner can be pressed or left, and nothing else, until he is a person in the room.

## 6. Left for later, each its own yes `[open]`

Talk with the Executioner while he waits; the foe that gives up, the fork and discarding (tested, each with something of its own to settle first); a companion's errand; the other yes-or-no
questions; the sale, the deal, coin and waiting; doing the second thing in a line.

The test, its lines, the reviews and the played scenes are outside git in `meravia-evidence/2027-01-01_answer_door/`.
