# H4 (f846): what lets each of Maren's questions go, counted against the tree before it

Round four. "HEAD" is 066299c, the tree f846 is built on (an archive of it, run the same way). Each line is read at its stage by the
turn's question rule as the turn reads it (`engine/questions.py letting`, her claim, the scene's reading of what is here `line_here`),
and at her first two also by the leaving that is hers to take (`leaves_alone`), in Parth, at a fresh character. On HEAD the rule is
f833's (`lets_go`). This table reads the rule only; whether a line let through at her first two ends in a walk-off is decided by the
turn (the player stands in another place), proved through the real turn in tools/sim/question_lets_go_846_test.py.

What a line should do, a person's reading: H her answer; at her first two, L a line she lets go to the turn (a command or a going) or
takes as a leaving; from her third stage on, D she lets the question go.

## The battery: 594 lines at their stages (all of it in the test)

| stage | lines | right on HEAD | right now |
|---|---|---|---|
| first | 186 | 149 | 176 |
| proof | 106 | 74 | 94 |
| know | 85 | 58 | 75 |
| sure | 61 | 36 | 52 |
| lecture | 86 | 57 | 76 |
| waiting | 70 | 45 | 60 |
| all | 594 | 419 | 533 |

| lines | count | right on HEAD | right now |
|---|---|---|---|
| the first review's | 179 | 163 | 178 |
| the fault's own (t1#4, t1#5, t1#6, t2#5, t6#5, t6#7) | 6 | 0 | 6 |
| the builder's own of round two | 89 | 74 | 89 |
| the 32 typed at her questions in the six plays | 32 | 22 | 28 |
| the 48 speech-like lines, at all six stages | 288 | 160 | 232 |

Right on HEAD and wrong now: none. Newly right: 114. Still wrong, 61, by kind:
- words to her and a going to her hall in one line, she takes the player there (doc 46, known): t2#7, t2#9, t4#4, t4#7 (4);
- a leaving with more said after it than a way, hers and typed again to go (the allowed miss): "I head off without answering" (1);
- a command or going nothing here anchors (missed: one more line), the 48's "buy a ration", "read the board", "head to the smithy" and
  "I go to the smithy" (Parth has no smithy), "sit down", "drink the healing draught", "pick up the stone", "walk away", "sleep", "rest
  here" (56).

The three expectations the second review questioned are kept as they were: "Leaving, actually." at her first is H (no "I", nothing
told now: by the leaving's own rule it is no leaving, and a person may read it either way); "I wait here" at her lecture and wait is D
(a deed of the player's own, which her third stage on lets go); "Rest a moment first" at her lecture is H (nothing here anchors it, and
it reads as asking her to wait).

## Bar D: answers and approaches that must never walk off

Through the real turn, every line the second review listed as walking off in round two is her answer, her question standing (16 lines
at her first and second), and so are the third review's 23 answers, read by a reader that turns any place word into a move and by
the roads' own intercept, and the fourth review's (a time with no preposition after a place, a clause carrying a gesture word):
71 lines of its own probe, 57 her answer and the 14 walk-offs the row's own. 22 fresh lines of round five are her answer too. Over
45 more answers and approaches neither review has written, none is let through to the turn and none is
taken as a leaving. Known, the row's own meaning: a going told now walks the player off when they truly leave, an answer of that shape
included ("I go to the inn.", "I walk to the temple.", "I walk the north road"), and R2's own forms "I go on." and "I keep moving.".

Round six: only a leaving with a way (a word of going, then one of going.away) may name a second thing after its place. Known misses
on the safe side, her question asked again: a plain going naming a second place or thing ("I go to the market and the temple", "I head
to the temple and the shrine", "I go to the market and the docks", "I walk to the market and the notice board", "I nod and walk to the
market and the stalls"). Known leak: "I head out to the market and the stalls daily" (a time inside the second thing's two words).
No battery line moved from round five.

## The 32 lines typed at her questions in the six plays

HEAD right on 22, now on 28: t1#4 (a command, run, her question kept), t1#5 (a going with its purpose at know: she lets them go),
t1#6 (a command at her lecture, let go), t2#5 (said of her with a way after it: she lets them by, the going tried), t6#5 (a going
toward the market and the notice board with a nod beside it: let through, a walk-off once the player stands in the square), t6#7 (a
deed at sure) are newly right. Still misses, the plays' own: the four lines that are words to her and a going to her hall (t2#7, t2#9,
t4#4, t4#7).

## The hire's test of a bare command

3233 lines (the round-one evidence, the battery, and the second review's 42): 14 move from HEAD, each right:
- command to talk, by the guard on "me" and "us" and the assent forms: "Buy me a drink and tell me", "Leave me alone", "Leave me be",
  "Run me through it", "Search me", "Search me, I don't know", "Sell me on it", "Walk me there", "Walk me through it" (two cases),
  "follow me", "go for it";
- talk to command, by an added word anchored here: "check my pack", "inspect my sword".
The words f846 added (check, inspect, abandon, set out, discard, give, hand) are taken by the hire's test only where the whole bare
command holds. Known and not tuned: "Hand over the map" said while carrying a map is a command for the hire.

## The corpus

tools/interp_eval.py offline, 307 cases, HEAD and now: the same output.
