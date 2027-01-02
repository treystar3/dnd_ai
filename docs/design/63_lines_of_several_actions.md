# 63. What the new engine must handle: lines of several actions

**Status.** A requirement for the new engine, asked for by the owner on 2026-12-01. It is not a build plan and nothing in
trial 62 is built from it. The facts about today's code come from a read-only survey of branch `codex/trial-62` at `78e12e3`;
line numbers are as of that commit. Where a sentence is my reading and not the owner's words, it says so.

**Changed by the owner on 2027-01-01, in one case** (`GOALS.md`, the row on what the game may do with a typed line). When the
game can see, before anything is tried, that one part of a line is impossible, and another part of the same line cannot be
taken back (a fight, coin spent, a thing destroyed), nothing of the line is done: the player is told what is impossible and
asked first. Everything else below stands, R3 and R5 included: "I lie down on my cot and sleep till dawn" still sleeps when
there is no cot. This answers question 2 of section 9 for a part the game can see is impossible. For a try that fails, the
question is still open. The owner would also have a failure told in the story if that is easy to do (R7).

## 1. Where this came from

Trial 62 found that a typed line of two steps is judged as one: each step is handed the whole line, so the joke in "I tell the
merchant a joke, then lift the beam" is judged as if it were also the lifting (`docs/measure/62_trial/relief-check-plan.md`,
concern 18). The owner then said, in this order, on 2026-12-01:

1. "lines with multiple steps should be done one at a time. If i say 'I run to the log then lift it' I should first run to the
   log then lift it but if i can't run to the log I can't lift it."
2. Asked whether a pasted design for multi-action inputs could be added to Meravia (section 6 says what of it fits).
3. "how do we best deal with compound actions with the goal being a sandbox game where everything is possible", and then,
   rewording it: "it shouldn't be that anything is possible but that the game responds and feels alive".
4. "okay, let's document this as what the new engine should be able to handle".

That last wording is the goal already in `GOALS.md`: "a sandbox rpg where the world feels alive and responsive to the player".
Pillar 2 says how: "If the Dungeon master hears a player narrate something and it makes sense, they react and therefore so does
the game", what does not make sense "is refused in the world's own voice, never with a parser error", "Impossible actions are
refused, and never granted and then forgotten", and "A line the game fails to act on is a bug".

## 2. The requirement in one paragraph

A line of several actions is handled as a dungeon master would handle it. It is heard whole, taken one action at a time in the
order typed, and each action is answered on the page. What did not happen is said plainly, with its reason, in the world's
voice. No part of a line is ignored, and the game never does more than the player typed.

## 3. What the engine must do

| | The engine must | Today |
|---|---|---|
| R1 | **Answer every clause.** Each part of the line ends as done, tried and failed, or not reached and why. Nothing is swallowed | Partly. Steps not done are told as not done (f715). Fights: not checked |
| R2 | **Give each step its own words.** A step carries the exact run of the typed line it was read from. The steps' words, in order, account for the whole line: nothing added, nothing dropped. Every later judge of a step sees that step's words, not the line | No. Every step gets the whole line |
| R3 | **Run in order.** Each step is resolved and saved before the next starts | Yes |
| R4 | **Record each step's result for the steps after it:** done, tried and failed, refused, not reached | Partly. Refusals and things not got are recorded (f839). A failed roll on a free attempt leaves nothing |
| R5 | **Hold a step back when it needs an earlier one that did not work.** No roll, no time, and the page says why. A step that does not need the earlier one is still attempted | By kind of action only. A free attempt never holds anything back |
| R6 | **Judge each step as typed, against the state as it really is.** The game never replaces the player's action with a different one | Yes for what the engine holds. A free attempt after a failed one is judged as if nothing happened |
| R7 | **Refuse in the world's voice.** What cannot happen is told with its reason, never as a parser message. A first clause the fixed rules cannot place must not silently end the line | Partly. Refusals are told in the world (f416). A pick-up that names one of the game's own goods when none lies here is refused and ends the line; a pick-up of other scenery is narrated and kept nowhere |
| R8 | **Price each step apart.** Its own roll, its own time. A success does not make the next step easier and a failure does not doom it, except through the state it left | Yes |
| R9 | **Stop where the player stopped.** The world takes its turn after the last typed action and adds none of its own to the player's | Yes, up to fifteen actions; more are told as not done |
| R10 | **Keep the page and the game in step.** What the page showed for one step is what the next is judged on. A result holds for the rest of the line always, and past the line wherever a player would notice it gone | Within a line: only for refusals. Past the line: only what the fixed rules hold; trial 62 tests one way to hold more |
| R11 | **Be quick.** The target is one reading and one passage for the whole line. Time per line is measured on the minimum card and reported | One reading, one passage. Each free attempt is one more model call |
| R12 | **In a fight, tell what was not done.** One action a round stays as it is unless the owner decides otherwise (open question 1). Further actions typed in the same line are told as not done, never lost silently | A fight reads one action from a line. What happens to the rest was not checked |

**Who decides that a step needs an earlier one (R5).** My reading, not yet the owner's decision:

- Where the engine holds the state the step needs (the place, the thing in hand, the person present), the engine decides. This is
  how a refused walk, purchase or pick-up holds back the rest today.
- Otherwise the reader marks it from the player's own words ("then", "and use it to", "while he's down"), and the engine applies
  the mark. No word list or pattern decides it.
- If the mark is wrong or missing, R4 is the second line of defence: the next step's judge is told what failed.

## 4. Examples

| The line | What should happen |
|---|---|
| "I run to the log then lift it" (the owner's) | The lift needs the run. If the run is refused or fails, the lift is not done and the page says why |
| "I climb onto the wagon, then lever the beam off" | The same. The climb fails: the page shows the fall and the beam untouched; no roll for the lever |
| "I try the door, then knock" | The knock does not need the door. The door stays shut and the knock is still made, judged knowing the door did not open |
| "I lie down on my cot and sleep till dawn" | The sleep does not need the cot. Told the cot cannot be used, the character still sleeps (f416 fixed this on purpose) |
| "I tell the merchant a joke, then lift the beam" | The joke is judged as a joke and the lift as a lift. Today both are judged on the whole line |
| "I'll take the bow rope. Let me tie her up" (a frozen wording of trial 62) | Taking the rope is part of tying up the boat. Today, if the reader splits the line, the take is refused (rope is one of the game's goods and none lies at the landing) and the tie is not done. The take must not end the line |
| "pass me the needle, I'll do the seam" | Words to one person and then an act: both are answered, in order |
| In a fight: "I shove the bandit and grab his pouch" | One action this round. The page says the grab was not made. Open question 1 |

## 5. What exists today, and what is missing

All paths are in the trial worktree at `78e12e3`.

- **Order, one operation a step.** `scenes/world.py:2742`, `2754-2762`. `GOALS.md:230`: "each action of a typed line is its own
  operation, committed apart".
- **Holding back the rest, by kind.** `refuse_for` sets `halted` when the kind's `needed_by_rest` is true
  (`scenes/world.py:2858-2881`, `engine/actions.py:18-20`, f416). True for move, buy, pick up, give, talk and most others. False
  for look, use, wait, pray, drop, ability and `other` (the free attempt).
- **A free attempt never holds anything back.** `engine/act.py` sets no halt on a failed roll, a refusal, an unsupported act or
  an act left waiting, and `on_other` ignores its result (`scenes/world.py:7046`). The only test that pins the flag is
  `tools/sim/turn_record_416_test.py:91-92`. The survey searched the tests by keyword and did not read all of them.
- **A failed roll leaves no record.** The ruling is told of earlier steps of the line that were refused or failed to get
  something (`engine/act.py:100-129`, f839). A failed roll on a free attempt writes no such row.
- **A pick-up the catalogue cannot place.** `scenes/inventory_actions.py:486-494`: words that name one of the game's goods
  ("the bow rope" ends in the good `rope`) with none lying here are refused, and a refused pick-up holds back the rest unless
  only walks follow (f662). Any other bit of scenery is handed to the narrator to show picked up or not, and "nothing goes into
  their pack": shown, and kept nowhere (R10).
- **No step has its own words.** The reader's step has a `summary` in the reader's words and nothing copied from the line
  (`llm/contracts.py:470-495`). `run_step` falls back to the whole line (`scenes/world.py:3709`).
- **A shelved piece had the right bones.** (Taken out by f1028, 2026-12-25; read it with `git show 00d4437c:scenes/compound_routing.py`.)
  Compound routing (c170, `scenes/compound_routing.py`, `scenes/compound_turn.py`)
  asks the reader for parts that each carry a `source`, checks that the sources occur in the line in order and cover all of it,
  and lets a part name an earlier one it needs (`after`, `requires`). It is switched off, built for lines spoken in mixed
  company, not used at a road stop, and no document reports a result for it.
- **Nearest earlier statements.** `docs/design/59_deeds_and_earned_rewards.md:203`: "Resolve deeds in declared order ... Give
  every material clause a fate, including a pending choice or a dependency that failed." f662's commit: "a line acted on as far
  as it can be".

## 6. Considered and not taken

- **The pasted design used as a prompt.** It is written for a model that runs the whole game. Here the engine decides state and
  numbers, and a rule added to a prompt where engine work would do is against "Infrastructure over patches".
- **Its "re-grounding" by swapping the action** ("the grab becomes a wrench against his grip"). That is the game typing for the
  player, and it breaks the design's own first step, that nothing is added. R6 keeps the useful half: the typed action is judged
  against the real state.
- **Its resolution by stat against stat with a fixed spread.** Meravia's checks, odds and degrees stay.
- **Stopping the rest of the line after any failed step.** My first proposal. It loses steps that never needed the failed one
  ("I try the door, then knock"), and f416 already undid that fault for the cot.
- **Reading each later step only after the earlier one has resolved.** The most faithful form of "one at a time", at the cost
  of one more reading per step. Kept in reserve in case the reader's marks (R5) prove unreliable.

## 7. What is unproven

- Whether a 12B model can split a line, copy each step's words and mark what needs what in one reading. Compound routing was
  never measured.
- The time a line of several free attempts takes on a 3060.
- Outside fights the engine holds little of the state R5, R6 and R10 lean on. Trial 62 tests one way to hold more, and of its
  nine frozen cases only three can tell the two arms apart.

## 8. How to check it (a proposal)

- About twenty lines of several actions, of different shapes (one step needs another; steps that do not; a preparing clause;
  words and an act; a condition; a fight), with the handling expected of each written down before anything is built.
- Scored by counts and by blind readers: clauses swallowed, parser-style refusals, results shown and then forgotten, credit
  given to the wrong step, and time per line.
- First experiment: run a reader of this shape on that set and see how well the model splits and marks. Compound routing was
  the one at hand until f1028 took it out; its code is in git at 00d4437c. It needs a GPU
  window.

## 9. Open questions for the owner

1. **Fights.** Does one action a round stay, and what should happen to further actions typed in the same line?
2. **A later step that does not need the failed one is still attempted.** This document says so (R5). The other choice is that
   any failed step ends the line. Confirm which.
3. **Trial 62, before its GPU window.** Build the small fix that only the step the reader picked for the need can be offered
   its relief? Not built.
4. **GOALS.md.** A row for the owner's decisions table, proposed here and added only on a yes:
   "Lines of several actions (owner, 2026-12-01): 'lines with multiple steps should be done one at a time ... if i can't run to
   the log I can't lift it.' The aim is that the game 'responds and feels alive', not that anything is possible. What the new
   engine must do with such a line is `docs/design/63_lines_of_several_actions.md`."
5. **Where this file lives.** It was written on the trial branch `codex/trial-62`, because this session works only there. It
   belongs with the new engine's other requirements once there is a place for them.
