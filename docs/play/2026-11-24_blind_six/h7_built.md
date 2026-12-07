# h7: the lone-look rule over every line at hand, before and as built (f843)

The rule as the owner approved it (doc 46, "H7 as the owner approved it", part 2): a repair, the audit's or the world's own, that
leaves a lone `look` where the first reading held none is a failed repair, and the player is asked to put it another way.

**What f843 builds is the audit's road only, a strict subset of that rule.** At the one place the plan that will run is settled
(scenes/audit_actions.py audit_plan, after the world's repairs and the audit), a plan that is a single `look` is a failed reading when
neither the reader's first reading (the turn row's `raw`) nor the plan the audit was shown (after the world's repairs and
intent_audit.fix) held a `look`. The world's own road is not built: section 2 shows it stops six right readings and no lost deed.
Judgments below are mine. Scripts: scratchpad f843_run (evidence.py, corpus_probe.py, replay38.py, loose11.py, replay_315.py).

## 1. The six blind games (t1 .. t6, logs/turns.jsonl)

| item | count |
|---|---|
| lines read by the reader (handled_by interpret) | 140 |
| final plan a single `look` | 11 |
| stopped by the rule as worded | 1 |
| stopped by the rule as built | 1 (the same) |

Stopped: **5.16** "I ease the crooked shutter open on its good hinge, wriggle through, and take a shortsword from the rack inside."
First reading: unlock (target "the door", item "crooked shutter"); pick_up shortsword. No world rule changed it. The audit flagged it
(multi_intent, invalid_step: "the door" is not here), asked the reader again, and the second reading was a lone `look`, which ran.
As built, the reading fails on the audit's own `failed` road (ask_back "audit_failed"): the clarify call's one line question, in
character; when that call gives nothing, "I'm not sure what you meant. Could you say it another way?"; when a question is already
pending, "Still not sure what you mean. Try it in different words." No step runs, no minute passes, the turn is not counted, and the
next line is read with this one. The turn row says audit "failed", reason "a repair ended at a lone look: the line was first read as
unlock, pick_up, and the second reading kept none of it", and so does the refusal log. The clarify call is asked on the reason the
audit itself asked again, as that branch's failed road words it: "step 1 (unlock) is aimed at 'the door', who is not here" (on the
compare branch, the audit_unsure road's own sentence, "the line looked like it might mean something else, and it could not be
checked": the verdict describes the first plan and is never handed on). My judgment: right (the deed was lost, and the narration then told a shortsword in the
hand).

Not stopped (first reading held a `look`, or was one): 1.0 look around; **1.15** "I look for the other mender, the one who sells gear"
(first: look; talk); 4.9; 5.19; 5.22; 5.23; 6.0; 6.11; 6.29; 6.39.

**Every "no" and every invalid step, replayed through the built audit with the recorded answers** (31 where compare said no, 7 where a
step could not happen; the plan the audit was shown rebuilt from the first reading and the recorded repairs):
- 5.16: stopped, as above.
- 35 others: the same status and the same plan as recorded; none stopped.
- 2 differ in the replay only, and neither is stopped or near a look: 1.9 (the replay cannot rebuild narrated_talk's change to the
  talk's words, so the re-read compares equal and is called unchanged; recorded changed, the same two steps), and 2.42 (the second
  reading walks to Parth and speaks to Bea Lockhope; the game found her there by the place's people, which the replay has no world
  for, so it calls the step invalid). In the game both run as recorded: the f843 check reads only a lone look.

## 2. The corpus, offline (data/replay/interp_cases.yaml, interp_eval's bench, the audit off as the bench has it)

| item | count |
|---|---|
| cases read by the reader outside a fight | 253 |
| final plan a single `look` | 11 |
| stopped by the rule as worded | 6 |
| stopped by the rule as built | 0 (the corpus reads right, every case) |

The six the rule as worded would stop all expect a `look`, and all six are made a look by the world's own rule move_elsewhere (a move
within the place is a look):
- our_rooms_at_the_inn_is_not_a_journey: "I head up to our rooms for the night" (move "our rooms" to look)
- upstairs_read_as_a_move_is_look: "I go upstairs to my room" (move "upstairs" to look)
- going_up_to_the_room_is_still_a_look: "I head up to my room for the night." (move "my room" to look)
- turning_in_said_in_the_walk_is_a_look: "I turn in for the night." (move "bed" to look)
- upstairs_to_sleep_said_only_in_the_line_is_a_look: "I go upstairs to sleep." (move "bed" to look)
- sitting_by_the_fire_is_a_look: "I sit by the fire." (move "hearth" to look)

My judgment: each is a right reading (the game keeps no place inside a place; the corpus names them looks on purpose).

## 3. Every road to a lone `look` from a first reading without one

| road | how | my reading | built |
|---|---|---|---|
| move_elsewhere (scenes/plan_repairs.py, order 110) | the only world rule that makes a `look`: a move whose own words are within the place (upstairs, a room, the bar, the corner, the hearth) and whose destination is no place and no one here | right when the move was alone (the six corpus cases); a deed lost only if another step beside it were then dropped, and no such case is in the records or the corpus | not built: the plan the audit is shown holds the look |
| every other world rule | drops steps, moves fields, reorders, or changes a kind to one that is not `look` | cannot make a lone look unless one was already there | nothing to build |
| intent_audit.fix | drops repeats only | same | nothing to build |
| the audit's second reading (compare said no, or a step could not happen) | the reader asked again; any kinds may come back, then fix and the f707 drop of unasked steps | 5.16: a deed lost | built |
| the same, a first reading of `search` or `explore` re-read as a lone `look` | as above | stopped as built (the approved wording; a search is a deed of its own). No recorded case backs this kind, and the corpus never runs the audit offline | built |
| the audit failed, unsure, or answered (absent_known) | nothing runs already | not reached | nothing to build |

**Narrowings of the world's road, mine, for the owner:** (A) "first reading" read as the plan the audit was shown, after the world's
repairs: over the records and the corpus it stops 5.16 and nothing else, which is what f843 builds in effect. (B) a move that
move_elsewhere reads as within the place counts as a look in the first reading. Either leaves the world's road with nothing to stop
today.

## 4. The lines the rule does not reach (first reading held a look)

- **4.9** "I walk over to the quartermaster and ask what he has for sale: armour, a better blade." First: talk wilran_burwood (speech:
  the whole typed line); look wilran_burwood. **move_to_present** (scenes/world.py, order 30), its f384 branch: the line opens "I walk",
  and a talk whose speech is the line itself (80 percent of its words or more) is taken for "the line put in a mouth" and dropped,
  though the plan held no move for that branch to keep. After: look wilran_burwood. Audit skipped (a lone look raises no flag).
- **6.11** "I walk over to the wandering tinker and look over the gear laid out on the cart." The same branch: talk mald_marhurst
  (speech: the whole line); look, to look. There the look is what the line meant.
- **5.22** "I creep to the corner of the alley behind a stack of crates and listen to what the two of them say." First: move "the corner
  of the alley behind a stack of crates"; look. **move_elsewhere** (order 110): the destination is no place and its words hold "the
  corner", so the move becomes a look: look; look. Then **audit_fix** (intent_audit.fix in audit_plan): the two looks are one step by
  `_key` and one goes. After: look. Audit skipped.

## 5. Why eleven second readings are recorded as `changed` (for H9; nothing changed here)

The audit compares the reader's second reading with the plan it was shown, and that plan is the first reading after the world's
repairs; the second reading is the reader's raw answer and never passes those repairs. In the eleven (2.15, 3.15, 3.16, 3.20, 3.27,
4.15, 4.19, 4.22, 6.20, 6.25, 6.26) the second reading repeats the first reading, so it differs from the repaired plan by exactly what
the repairs did: scrub_markup's trimmed speech (a quoted line loses its closing stop) and deal_then_word's order (2.15, 3.16, 4.19).
`changed` follows, and the plan that runs is the unrepaired second reading: the repairs are undone, f417's deal first order with them.
Replayed through the real `intent_audit.audit` for 3.15 (speech "Isice Gage? Thank you" audited, "Isice Gage? Thank you." run) and
3.16 (work then talk audited, talk then work run).

## 6. The verb test

Nothing runs the verb test on a repaired plan: `risk_flags` is called once in `intent_audit.audit`, on the plan it was shown, and
nowhere on a second reading. tools/sim/repair_keeps_843_test.py holds it with a line whose speech asks "What gear do you sell", re-read
to the talk alone: it runs.

## 7. Recorded for the owner, not built

**What "whole" shows, and what stays hidden from the audit.** With the key on, `describe` shows each step's speech and summary uncut;
nothing else changes. It never shows, in either arm: `seek`, `wait_until`, `wait_minutes`, `count`, `checks` and `mark` (a target, item,
ware, ability, destination and the force mark are shown). Two recorded "no"s had a seek the audit could not see: **5.21** (search with
seek "aldley_salgate", described as a bare "search"; the verdict: "The plan includes a 'search' action which was not requested, and it
specifies a destination ('eldervale') that was not mentioned") and **5.28** (search with seek "wolves", described as "search (quietly
following fresh prints toward the wolves)"; the verdict complained of the talk: "includes a 'talk' action where the player speaks
their intent aloud ... contradicts the instruction to act 'quietly'"). In 5.21 the hidden seek is the one the line asked for (the
official), and the compare called the search unasked.

**An edge of the rule as built.** A first reading of kind `other` whose words are looking ("I press my ear to the door and listen"),
called not matching by the compare and read again as a lone `look`, is now asked back where the look would have been right. No
recorded line does this: 6 of the 140 read lines had a first reading holding an `other` (2.42, 4.25, 4.27, 6.33, 6.36, 6.40), all
audited, none re-read to a lone look. The action table keeps the look words in engine/actions.py, the `look` row:
`words=("look", "examine", "inspect", "listen")`; whether a first reading whose `other` is said in those words counts as holding a
look is the owner's to decide. Not built.

**A deed the reader keeps misreading.** 5.16's reader read "the door" both times. Typed again after the question, the line meets the
question, then "Still not sure what you mean. Try it in different words." (the question is let go), then the question again on the
next try, for as long as the reader misreads it.

**How the key can be measured.** Only by tools/hour_run.py (the gate script's lines, an arm set by its switch). tools/interp_eval.py
sets `config.AUDIT_ENABLED = False` in its bench, live as well as offline, so the corpus reaches neither arm. What would count the
keep bar today is only a word match on the turn row's `verdict` over the rows where the compare said no (a `meaning` and `calls` of 3
or more). Over the six games the match `cuts? off` (any case) finds 12 of the 31: 3.9, 3.15, 3.17, 3.20, 3.21, 3.27, 4.13, 4.19,
4.24, 6.20, 6.25, 6.26. (The count file's 11 was read by hand, not by this match.)
