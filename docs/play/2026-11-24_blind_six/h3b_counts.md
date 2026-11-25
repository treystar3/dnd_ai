# H3b (f841): who each typed line speaks to, before and after addressing's three forms are mended

The row's bar (docs/design/46_blind_play_faults.md, H3b): none gains a wrong addressee. `engine/addressing.addressed` was run over
every typed line at hand with the people who were present, three times: on the code before f841 (b5f57ef), on that code with only
f841's one change to the comma path (the player's own part also begins at "now I"), and on f841 whole. The answers were compared line
by line: who is spoken to, what is said to them (`said`) and what is kept as the player's own (`mine`). Scripts (scratch, not kept):
counts.py writes each run's answers, diff.py compares them.

## Sources, and how "present" was built

| source | lines | runs | how the people were built |
|---|---|---|---|
| the reader's corpus, data/replay/interp_cases.yaml (cases with anyone present) | 200 | 400 | each case's `present` as scenes/listening.py addressees_here builds them (role whole, "~role"), its party by name, Maren's forms when a mentor stage is set; run twice, names unknown (as tools/interp_eval.py stands a stranger) and names known |
| the six blind plays, blindplay/t1..t6/logs/turns.jsonl (all six were there) | 265 | 265 | a scene line: the row's `present` (or the nearest row's that has one, as rc_addressing.md did), roles from the reader's request, a name known when the People-here label is a name; a fight line: Maren by name, as an ally |
| every string in the tests that name addressing's callers (15 files) | 2432 | 4864 | each string run against a company (Kennard, Raerei, Almund, a companion called Wolf beside foes Wolf 0 and Wolf 1, Bram, Maren) and a scene (a guard, a smith, a guild clerk, a quartermaster, Maren by role and name, Bram) |

Most of the 2432 strings in the tests are not typed lines (names, ids, forms, fragments); they are run because a string that is a
name alone is exactly the third form.

**No typed line in the six plays or in the corpus uses the no-comma form** (a word of greeting, thanks or assent, then a name with no
comma before it). That form rests on its rule, on the test's battery (15456 generated lines: every word of the list, six names and
roles, twenty eight continuations among them pairs of names and colons, in and out of quotes) and on its table of literal answers.

How a line is read now: as typed first, exactly as before f841 but for the "now I" change below (addressing.as_typed). Only when as
typed it speaks to no one are f841's forms read: a name set off after a word of the list (read as the comma typed; after a colon as
"Kennard: hold back" is, the word said first; never when another part of the sentence opens on someone here), a role's last word set
off by a comma, and a line that is a name and nothing more.

## Every generated line against its own reading before f841 (evidence, run once)

Run from the worktree: `python <scratch>/probe/evidence_r4.py <scratch>/addressing_b5f57ef.py`, the second file being
engine/addressing.py as it stood at b5f57ef (kept in the scratch folder, not in the repository). Each line is read on both and
compared whole (who, said, mine).

| lines | count | read by someone before f841 | of those, read otherwise now | of those, a "now I" line | read by no one before, by someone now |
|---|---|---|---|---|---|
| the test's battery | 15456 | 656 | 8 | 8 | 6568 |
| the battery's twins (the same with the comma typed) | 15456 | 8832 | 552 | 552 | 0 |
| the second review's t3 probe, regenerated | 5244 | 855 | 49 | 49 | 2648 |

Lines whose reading before f841 addressed anyone and that now read otherwise, other than the "now I" lines: **0**.

## The one change to the comma path, alone (b5f57ef against b5f57ef with "now I")

| | lines whose who changes | said or mine changes |
|---|---|---|
| all 5529 runs | 0 | 0 |

No line at hand holds "now I" after a name it speaks to. The review's probe (f841_review, p3) holds five, each read differently now,
and each right in my reading:

| line | before | now |
|---|---|---|
| "Kennard, now I strike wolf 0" (in a fight) | Kennard told to attack wolf 0, the strike lost | no order; the strike is the player's own |
| "Thanks, Kennard, now I strike wolf 0" (in a fight) | the same | the same as the line above |
| "Bram, now I search the cart" | the hire's talk, the search lost | not the hire's talk: the reader reads the search |
| "Sorry, Bram, now I search the cart" | the same | the same as the line above |
| "Thanks, Hollis, now I head out the north gate" | all said to Hollis: no way out | the leaving reads "I head out the north gate" |

## f841 whole (b5f57ef against f841)

On f842's base (0a7821f) the same sources hold more (the corpus 213 cases with anyone present, 426 runs; the tests' strings 2778,
5556 runs; the plays' 265 lines unchanged): 6247 runs, addressed by 298 before and 364 after; 45 lines gain an addressee, 0 lose one,
0 change one, 0 change only what is said or kept. The 11 more gains are f841's own lines to Maren in mentor_addressed_840_test and
names alone in intercept_test, each right. The tables below are the count on b5f57ef's sources (5529 runs).

The order rule of round six (a line read only through f841's forms gives an order only where the order's word opens the words said)
lives in the callers and reads the mark; addressed's answers are unchanged by it, so the counts above and the side-by-side run hold.

| | runs addressed before | after | lines that gain an addressee | lose one | change one | said or mine change |
|---|---|---|---|---|---|---|
| corpus | 80 | 82 | 1 | 0 | 0 | 0 |
| blind plays | 20 | 23 | 3 | 0 | 0 | 0 |
| tests' strings | 136 | 178 | 30 | 0 | 0 | 0 |
| all | 236 | 283 | 34 | 0 | 0 | 0 |

### Every gained line, with who it now speaks to (the reading of each is mine)

| source | line | now speaks to, said | right? |
|---|---|---|---|
| corpus `a_companion_called_alone_is_theirs` | "Bram!" (the whole line) | Bram, nothing said | right: the case's own expectation is the hire |
| t3 #32 | "That's exactly why I'm asking, Captain. Livestock going missing ..." | Lamrin Greenling (watch captain, by the last word of his role after a comma at the sentence's end), "that's exactly why i'm asking" | right: the row's partner and the reader's target |
| t3 #33 | "Thank you, Captain." I climb the tower and study the Greywood edge ... | Lamrin, "thank you"; the climb stays the player's | right: the reader's target |
| t3 #34 | "No wolf sign from up here, Captain, only ox tracks and cart ruts. ..." I head back to the guild hall ... | Lamrin (the last word between commas), "no wolf sign from up here, only ox tracks and cart ruts."; the walk stays the player's | right: the row's partner and the reader's target |
| tests, mentor_test.py | "hello Maren" | Maren, "hello" | right |
| tests, mentor_test.py | "Hey Maren, how do i get my hit chance up?" | Maren, "hey, how do i get my hit chance up?" | right |
| tests, mentor_test.py | "Maren." | Maren, nothing said | right |

Strings of the tests that are a name or a form alone, each now the one it names, with nothing said: "Kennard", "kennard",
"Kennard Holt", "kennard holt", "Raerei", "raerei", "Raerei Wynn", "raerei wynn", "Almund", "Almund Pell", "Wolf", "wolf", "Wolf ",
"wolf " (the companion called Wolf; a foe "Wolf 1" alone stays no one's), "Bram", "bram", "Bram Voss", "bram voss", "my companion",
"my friend" (Bram, the one hire), "Maren", "maren", "Maren Holt", "Garran Holt" (the guard so named in the scene set), "guard",
"the guard" (the guard, whose role "guard" is passed whole), "smith" (the smith, likewise). Right by the rule: a line that is a name
and nothing more is said to that one.

None of the gained lines is wrong.

## A role's last word that is also a common word

The roles of two words in data/world/roles.yaml give these last words: master (guild master, caravan master: no one's when both
stand here), warden, clerk, contractor, instructor, agent, keeper, dealer, guard (royal guard), player (traveling player), captain,
priest (water priest). The test holds the end-of-sentence rule on them ("Well met, warden.", "Thank you, keeper.", "Thanks,
captain!"), "I'll take the first watch." as no one's, and a plain priest beside a water priest as the one called "priest".

The one real risk: a sentence that ends ", guard." with a royal guard present and no plain guard ("Stay on your toes, guard.") is
read as said to the royal guard, though it may be a word to a companion. Likewise ", player." with a traveling player present. A
last word after a comma at a sentence's end reads as a call, as a name there does; a common word in that place is not told apart.
