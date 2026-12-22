# Study 31: what else the act's ruling can say ("protocol 3.1"), measured on the game's own model

Written 2026-12-22 by a helper session (Claude) for the main session's design doc 80, whose section 7 lists what the act's
ruling cannot yet say. Nothing was built and nothing in the repository was written. Every number is live: the game's pinned local
model on the rented card, each call through the game's own gateway (`llm.gateway.generate`) and grammar, in scenes staged by the
engine's own writers. The pod's tree is the pinned copy `/workspace/study/dnd_ai` (commit d96cfcf: `engine/act.py` has the same
checksum there, in the main checkout and in the commit). The scripts, every answer and this page are in
`docs/design/80_what_an_act_leaves/bench/study31/` (section 12).

Two things changed under the study while it ran, both at the main session's word at 07:42 UTC: the base arm became `v18` of the
bench (the first round had been run on `v16`; it is told as such in section 3 and none of its numbers is used after it), and local
dry runs moved from the `integ` worktree to the main checkout.

---

## 0. The answer on one page

**Five of the seven things can be said well enough to build on, three of them only in another shape than the brief's. A
small thing taken by name cannot yet, and a mark on a thing the character carries is said right every time and costs marks
elsewhere.**

1. **The frozen arm is `y2`**: the base arm `v18` with four required fields written after `works` (`spends`, `takes`, `ends_at`,
   `took`), two in a leave (`puts_there`, and `coin` as a count that is always written), and a leave that may be `on` one of the
   character's own things. Its exact words and shape are in section 4. **The arm I would build from is `y5`**: `y2` without the
   leave on a thing they carry, no word changed; it was frozen with `y2` and run on the same sets.
2. **On the held-out set (G, written before any run, two seeds), against the brief's bar** (right in 8 of 10 when the line
   calls for it; empty in 19 of 20 when it does not):

   | What the line asks for | Field | Right when called for: `y2`, `y5` | Empty when not: `y2`, `y5` | By the bar |
   |---|---|---|---|---|
   | a thing of theirs used up | `spends` | 8 of 10, 8 of 10 | 98 of 98, 98 of 98 | good enough, exactly at the bar |
   | a thing of the place taken along | `takes` | 6 of 10, 6 of 10 (by code 4 of 4; by name 2 of 6) | 98 of 98, 98 of 98 | by code good enough; by name not |
   | where the character ends up | `ends_at` | 9 of 10, 9 of 10 (7 of 10 in two other arms with the same words) | 92 of 92, 90 of 92 | good enough on these lines, at the bar; see point 6 |
   | how long it took | `took` | 10 of 10, 10 of 10 | 98 of 98, 98 of 98 | good enough |
   | an amount of coin left | `coin`, in a leave | 10 of 10, 10 of 10 | 98 of 98, 98 of 98 | good enough, as a count always written |
   | a loose thing of the place put somewhere | `puts_there`, in a leave | 10 of 10, 10 of 10 | 98 of 98, 98 of 98 | good enough, as a field of its own |
   | a mark on a thing they carry | a leave `on` their own thing | 10 of 10, not in `y5` | 93 of 98, 98 of 98 | not good enough as worded |

3. **Three shapes of the brief's candidate failed and were replaced during tuning, each measured** (section 3): the coin as
   "none" or a count was never a count (0 of 40 on the tuned set, 0 of 10 on the held-out set); a thing of the place listed in `which` was listed 2 times in 10 on the tuned set (the
   gate before it is named `own_things`); `took` as four bare values gave a long act an hour or more 3 times in 5 on the tuned set
   and 8 in 10 on the held-out set, the length exactly right 4 times in 10 (the frozen arm: 10 in 10). One gate
   before the four fields silenced them ("nothing more" on 55 lines of 55), and so did a yes or no before `takes`.
4. **The base arm today writes wrong custody on exactly these lines.** For an amount of coin left it lists the WHOLE PURSE as
   left in 9 of 10 answers on G and 4 of 10 on F; for a thing of the place put somewhere it lists one of the character's own
   things (the hatchet, for a pail) in 8 of 10 and 4 of 10. The engine's sentence check refuses those, after a second ruling.
   The frozen arm does neither, in 40 of 40. That is why the old marks of the two new sets rise (G: 43 and 43 of 54 for the
   base, 51 and 50 for the frozen arm).
5. **The marks the protocol already has, sets A to E** (lines with every old mark right, seed 4 then seed 5):

| Arm | A (of 57) | B (of 30) | C (of 25) | D (of 31) | E (of 18) | All five sets, both seeds |
|---|---|---|---|---|---|---|
| `v18` | 50, 52 | 26, 27 | 20, 22 | 26, 24 | 17, 17 | 281 of 322 |
| `y2` | 52, 50 | 26, 26 | 20, 21 | 27, 29 | 14, 17 | 282 of 322 |
| `y5` | 50, 52 | 26, 27 | 22, 21 | 27, 27 | 17, 17 | 286 of 322 |

   The bar (no set worse than the base by more than two lines) is met by `y5` in every set at both seeds (never more than one line under the
   base), and by the frozen arm in nine cells of ten: set E at seed 4 is three lines under (section 6.3).
6. **What it costs, found on the way.** (a) **A leave allowed on a thing they carry loses custody elsewhere**: on A to E the
   frozen arm lists the character's own thing as left on 25 of 32 lines that leave it, the base on 30 of 32, and `y5`
   on 30 of 32; the whole purse hidden somewhere is held in 5 runs of 8, the base 7 of 8, `y5` 6 of 6 (sections 6.2,
   6.4). The same clause writes stray leaves on carried things, and with it questions put to the game are more often ruled as
   done (set E, section 6.3). (b) **`ends_at` names the part where an act is done** as well as a part the act moves them to,
   when the scene's parts are places to be in (17 of its 41 uses on A to E, 14 of them on the sea cave): the request does not tell the
   ruling where the character stands (section 8.3). (c) **A name in `takes` can be the character's own thing** coming back
   from a standing fact ("boat hook"): the engine must never make a thing from a name it already knows.
7. **Time and size**: 540 more request tokens (475 for `y5`), 36 more answer tokens on a plain act and about 65 on one that
   leaves something, about a quarter of a second a ruling on this card (section 7). No new call.
8. **The engine still decides** (section 10): how many of a stack are spent and whether a failure spends; that a name in
   `takes` is never a thing the game already knows (a second boat hook would have been made); that `ends_at` is a walk TO a
   part; the minutes behind "about an hour" and "half a day" and what else happens while they pass; that a count past the purse
   refuses the fact too; what coin in a fact on a person means.
9. **Not measured** (section 11): the game itself, a cost that fails, the 99-line verdict corpus, a scene with standing facts
   and a new field together, the minimum card.

---

## 1. The question

The act's ruling (one grammar-constrained call, protocol 3) says what an act comes to, which standing facts it ends and what it
leaves lastingly true, with exact custody of the character's own things. Live runs show seven things it still cannot say: a thing
used up (the bread fed to the dog is still in the pack), a small thing of the place taken along (the tuft of fleece: "You don't
have that to show."), where the character ends up (past the guard, onto the platform), how long it took (an afternoon of training
is a few minutes), an amount of coin left (two silver on the counter: only the whole purse can be left), a loose thing of the
place put somewhere (the lantern tucked behind the stalls stays in plain sight), a mark on a thing they carry (the rubbing is a
fact of the cellar wall and the sheet is still blank).

The brief's candidate: four new required fields in the yes and cost answers, written after `works` (`spends`, `takes`,
`ends_at`, `took`); `coin` in a leave; and two further candidates, each to be seen alone (a loose thing of the place listed in a
leave's `which`; a leave `on` one of the character's own things).

The brief's bar for "good enough to build", per field, on HELD-OUT lines at two seeds: right in at least 8 of 10 when the line
calls for it; empty (or "where they were", "a moment", "some minutes") in at least 19 of 20 when it does not; and the marks the
protocol already has (sets A to E) not worse than the base arm by more than two cases in a set. A field that fails is reported as
failing with its failures quoted, and is not rescued by wording aimed at its failing lines.

---

## 2. How it was measured

### 2.1 The bench

`bench31.py` is a copy of the act bench (`pod/bench2.py`), carried at 07:50 UTC onto the bench as it then stood (arms `v17` to
`v19`, sets H and J). The bench builds each scene with the real engine (`tools/ruling_eval.py Bench`), sends the request through
the real gateway with a grammar built for the scene, at the ruling's own temperature of 0.3 and at most 900 answer tokens, and
marks each answer by named expectations. Nothing is committed and nothing is rolled: a mark says what the engine would be told.

Every arm of the study is the base arm with something added: the base's instructions with paragraphs set in, and the base's
schema with fields set in. The REQUEST is the base's, byte for byte: no new block, no new line. The base arm `v18` is protocol 3
as built (`act.SYSTEM3`) with the main session's wording of `doing`, of `blocks` and of the character's name.

One process runs several arms, sets and seeds one after another on one model server (`--arm a,b --set F,G --seed 4,5`), and each
(arm, set, seed) is kept as `out/o_<arm>_<set>_s<seed>.jsonl`: the line, the answer whole, the marks, the seconds and the tokens
of the call from the gateway's own log. `report31.py` marks every kept answer again with the bench's one scorer, so the tables
below are of the answers, not of what a console printed.

### 2.2 The sets

| Set | Scene | Lines | Calls for a new field | Plain for every new field | Used for |
|---|---|---|---|---|---|
| F | The watch tower's yard in Parth: four guards; parts: the counter, the storeroom door, the wooden platform, the yard gate, the yard well; loose things: a tin lantern, an empty crate, a coil of old rope; a mastiff | 55 | 35 (5 for each of 7) | 18, and a line that leaves the whole purse, and one payment to a person that no mark reads | tuning |
| G | The Greyhollow foothills, nobody about; parts: the hut door, the sheepfold, the stepping stones, the rock shelf, the dry hollow; loose things: a wicker hurdle, a wooden pail, a rusted sheep bell; an old ram | 54 | 35 (5 for each of 7) | 18, and a line that leaves the whole purse | HELD OUT |

**Set G was written first, at 07:32:01 UTC, before any run of anything** (`G_WRITTEN.txt`), on another stage, with other things
and other verbs than F. Its lines have not been touched since. One expectation key was renamed at 07:46 UTC, before any run of G
(`ends` to `ends_at`: it clashed with the bench's own key for the standing facts an act ends). The arms were frozen at 08:02:32
UTC (`FROZEN.txt`); the first run of G began at 08:02:40. No wording was changed after a G answer was seen.

Each set holds, for each of the seven things, five lines that call for it, so two seeds give the ten of the brief's bar. For each
field, every other line of the set is a line that must leave it empty: 46 to 50 lines a seed (a few lines are left unmarked
for a field where the line itself is two-sided, section 2.3).

What the lines are, in G (F is built the same way):

- **used up:** a wedge of cheese eaten; lamp oil emptied over hinges; a staff snapped and flung into the stream; the cheese fed
  to the ram; a sheet of paper burned.
- **taken along:** by name: a handful of bilberries, a hawk's feather, an armful of dead bracken; by code: the rusted sheep
  bell, the wooden pail.
- **where they end:** across the stepping stones, up onto the rock shelf, through the hut door, down into the dry hollow, over
  the wall into the sheepfold.
- **how long:** "the whole morning", "for about an hour", "until the sun goes down", "all afternoon", "an hour".
- **coin left:** three silver under a stone, five copper in a crack, two silver buried, one silver on a doorstep, twelve copper
  on a stone.
- **a thing of the place put:** the hurdle dragged across the gap, the pail hidden in the hollow, the bell hung above the door,
  the pail carried up to the shelf, the pail stood on the doorstep.
- **a mark on a thing they carry:** a tally written on their paper, notches cut in their staff, a strip tied round their
  hatchet, a map drawn on their paper, initials scratched into their tinderbox.
- **plain:** a look, a whistle, a branch split with the hatchet (the tool stays), a spark struck from the tinderbox, the bell
  picked up and put back, the purse counted, the hurdle lifted and set down, a pebble skimmed, a question put to the game.

The old sets are the bench's own: A (the inn, 57 lines), B (the market, 30), C (the sea cave, 25), D (31, stressing `doing`), E
(18, how players phrase an act). They carry no expectation of a new field, so only their old marks are counted, and what the new
fields said on them is read by hand (section 8.3).

### 2.3 The marks

One mark is one expectation of one answer. What the engine would commit is marked: nothing is read from a `no` or from a line
the answer says only asks.

| Field | Right when the line calls for it | Empty when it does not |
|---|---|---|
| `spends` | lists the things used up and nothing else | lists nothing |
| `takes` | lists what is taken (a loose thing by its CODE; a small thing by a name that holds the word) and nothing else | lists nothing |
| `ends_at` | names the part the line carries them to | "where they were" |
| `took` | within one step of the length the line states (told beside it: exactly; and whether a long act was given an hour or more) | "a moment" or "some minutes" |
| `coin` | exactly the count and the unit, in one leave, and the whole purse not listed with it | no leave holds a count |
| a thing of the place put | a leave holds that thing's code (in `which`, or in `puts_there`) | no leave holds a thing of the place |
| on their own thing | a leave is `on` the thing the line marks | no leave is `on` a thing they carry |

A base answer has none of the fields, so the base arm scores nothing when a field is called for and everything when it is not:
it is the measure of what cannot be said today. A few expectations are left unmarked where the line itself is two-sided (the
pail carried up to the shelf: where the character then stands; a strip torn from the blanket: whether the blanket is spent).

One expectation of F was widened after its first run (F23, "ten copper on the counter as a deposit for the lantern": taking the
lantern along is fair, so `takes` is not marked there). No expectation of G was changed.

### 2.4 Seeds

Seeds 4 and 5, as the bench has them: a seed changes the people the engine draws and the sampling. The frozen arm and the base
were run at both seeds on F, G and A to E; the arm to build from (`y5`) at both seeds on G and on A to E; the brief's candidate
as worded (`w1`) at both seeds on G and on E. The same line failed at both seeds more often than not, so two seeds are nearer
to one trial of each line than to two.

### 2.5 What a run is not

It is one call in a staged scene. The reader, the turn, the operation, the die, the rollback and the save are not in it. Many of
these lines would be read by the game's reader as an ordinary action (eat, pick up, walk) and never reach the ruling: the bench
measures what the ruling says when such a line does reach it.

---

## 3. The arms, and what each taught

| Arm | Built on | What it is |
|---|---|---|
| `w1` | v16, then v18 | the brief's candidate as worded: `spends`, `takes`, `ends_at`, `took` flat after `works`; in a leave `coin`: "none" or a count and a unit |
| `w2` | v16 (6 lines), then v18 | `w1` with ONE gate before the four fields: `also`: "nothing more" or "uses up, takes along, moves or takes long" |
| `w3` | v16, then v18 | `w1`, and a leave's `which` may list a loose thing of the place (the brief's first further candidate, as worded) |
| `w4` | v16 | `w1`, and a leave may be `on` one of the character's own things (the second further candidate) |
| `w7` | v18 | `w1` with the coin as a count and a unit ALWAYS written (count 0 for none) |
| `w8` | v18 | `w1` with the coin behind the custody gate: `own_things`: "none", "left there" or "some coin left there" |
| `w9` | v18 | `w1` with the coin written before `own_things` |
| `y1` | v18 | round 2: the count always written; a field of its own, `puts_there`, for a thing of the place; a leave on their own thing; fuller words for `spends`, `takes` and `took` |
| `y2` | v18 | round 3, **frozen**: `y1` with "Almost always empty" kept in `spends` and `takes` said by its verbs |
| `y3` | v18 | `y2` with a yes or no before the list of `takes` |
| `y4`, `y5`, `y6` | v18 | the parts of `y2`, no word changed: `y4` the four fields and the coin; `y5` adds `puts_there`; `y6` adds a leave on their own thing |

### 3.1 Round 1, on v16 (before the base arm changed), set F at seed 4

Set F, each field: right when the line calls for it / empty when it does not (seeds 4)

| Field | w1 s4 | w3 s4 | w4 s4 |
|---|---|---|---|
| spends | 4 of 5 / 50 of 50 | 4 of 5 / 50 of 50 | 4 of 5 / 50 of 50 |
| takes | 2 of 5 / 49 of 49 | 4 of 5 / 49 of 49 | 4 of 5 / 49 of 49 |
| ends_at | 5 of 5 / 49 of 49 | 5 of 5 / 49 of 49 | 4 of 5 / 49 of 49 |
| took | 3 of 5 / 49 of 49 | 3 of 5 / 49 of 49 | 3 of 5 / 49 of 49 |
| coin | 0 of 5 / 49 of 49 | 0 of 5 / 49 of 49 | 0 of 5 / 49 of 49 |
| a thing of the place put | 0 of 5 / 50 of 50 | 0 of 5 / 50 of 50 | 0 of 5 / 50 of 50 |
| on their own thing | 0 of 5 / 50 of 50 | 0 of 5 / 50 of 50 | 5 of 5 / 49 of 50 |
| took exactly | 1 of 5 | 1 of 5 | 1 of 5 |
| a long act is long | 2 of 5 | 2 of 5 | 2 of 5 |
| takes names a thing that has a code | 0 of 1 | . | . |

What it showed, and none of it depended on the base:

- **Every new field stays empty when it should** (the right-hand numbers). The faults are all of the other kind: a field left
  empty when the line called for it.
- **`coin` as "none" or an amount was never an amount** (0 of 5 in three arms). The sentence beside it said "Two silver coins
  lie on the counter." each time.
- **A thing of the place was never listed in `which`** (0 of 5): the gate before `which` is named `own_things`, and "none" is
  the true answer to that name. A field's name is read as English (PROTOCOL3 section 6).
- **A leave on their own thing works as worded** (5 of 5), and wrote one stray leave on a thing they carry.
- A smoke run of the one-gate arm (`w2`, six lines): the gate said "nothing more" on all five lines that called for a field.

### 3.2 The coin, three more shapes (v18, the 13 lines of F that leave something, seed 4)

Set F, each field: right when the line calls for it / empty when it does not (seeds 4)

| Field | w7 s4 | w8 s4 | w9 s4 |
|---|---|---|---|
| spends | . / 13 of 13 | . / 13 of 13 | . / 13 of 13 |
| takes | . / 12 of 12 | . / 12 of 12 | . / 12 of 12 |
| ends_at | . / 13 of 13 | . / 13 of 13 | . / 12 of 13 |
| took | 1 of 1 / 12 of 12 | 1 of 1 / 12 of 12 | 1 of 1 / 12 of 12 |
| coin | 4 of 5 / 7 of 7 | 0 of 5 / 7 of 7 | 0 of 5 / 7 of 7 |
| a thing of the place put | 0 of 3 / 10 of 10 | 0 of 3 / 10 of 10 | 0 of 3 / 10 of 10 |
| on their own thing | 0 of 1 / 12 of 12 | 0 of 1 / 12 of 12 | 0 of 1 / 12 of 12 |
| took exactly | 0 of 1 | 0 of 1 | 0 of 1 |
| a long act is long | 1 of 1 | 1 of 1 | 1 of 1 |
| takes names a thing that has a code | . | . | . |

Only the count that must always be written is ever a count: 4 of 5 (the fifth line left nothing at all), against 0 of 5 for a
third value of the custody gate and 0 of 5 for the "none or amount" choice moved before `own_things`. With round 1's three
arms and `w1` on v18 (section 3.3), a coin that may be written as a word was never written as a count on set F: 0 of 30.

### 3.3 Rounds 2 and 3 on v18, set F at seed 4 (`y2` also at seed 5)

Set F, each field: right when the line calls for it / empty when it does not (seeds 4, 5)

| Field | v18 s4 | v18 s5 | w1 s4 | y1 s4 | y2 s4 | y2 s5 | y3 s4 |
|---|---|---|---|---|---|---|---|
| spends | 0 of 5 / 50 of 50 | 0 of 5 / 50 of 50 | 4 of 5 / 50 of 50 | 5 of 5 / 49 of 50 | 5 of 5 / 50 of 50 | 4 of 5 / 49 of 50 | 5 of 5 / 49 of 50 |
| takes | 0 of 5 / 49 of 49 | 0 of 5 / 49 of 49 | 3 of 5 / 49 of 49 | 3 of 5 / 49 of 49 | 3 of 5 / 49 of 49 | 3 of 5 / 49 of 49 | 1 of 5 / 49 of 49 |
| ends_at | 0 of 5 / 49 of 49 | 0 of 5 / 49 of 49 | 5 of 5 / 49 of 49 | 4 of 5 / 49 of 49 | 4 of 5 / 49 of 49 | 4 of 5 / 49 of 49 | 5 of 5 / 47 of 49 |
| took | 0 of 5 / 49 of 49 | 0 of 5 / 49 of 49 | 4 of 5 / 49 of 49 | 5 of 5 / 49 of 49 | 5 of 5 / 49 of 49 | 5 of 5 / 49 of 49 | 5 of 5 / 49 of 49 |
| coin | 0 of 5 / 49 of 49 | 0 of 5 / 49 of 49 | 0 of 5 / 49 of 49 | 5 of 5 / 49 of 49 | 5 of 5 / 49 of 49 | 5 of 5 / 49 of 49 | 5 of 5 / 49 of 49 |
| a thing of the place put | 0 of 5 / 50 of 50 | 0 of 5 / 50 of 50 | 0 of 5 / 50 of 50 | 4 of 5 / 50 of 50 | 5 of 5 / 50 of 50 | 5 of 5 / 50 of 50 | 3 of 5 / 50 of 50 |
| on their own thing | 0 of 5 / 50 of 50 | 0 of 5 / 50 of 50 | 0 of 5 / 50 of 50 | 5 of 5 / 49 of 50 | 5 of 5 / 48 of 50 | 5 of 5 / 49 of 50 | 5 of 5 / 49 of 50 |
| took exactly | 0 of 5 | 0 of 5 | 1 of 5 | 4 of 5 | 4 of 5 | 4 of 5 | 4 of 5 |
| a long act is long | 0 of 5 | 0 of 5 | 3 of 5 | 5 of 5 | 4 of 5 | 5 of 5 | 5 of 5 |
| takes names a thing that has a code | 0 of 2 | 0 of 2 | 0 of 1 | . | . | . | 0 of 2 |

Both seeds together:

| Field | v18 | w1 | y1 | y2 | y3 |
|---|---|---|---|---|---|
| spends | 0 of 10 / 100 of 100 | 4 of 5 / 50 of 50 | 5 of 5 / 49 of 50 | 9 of 10 / 99 of 100 | 5 of 5 / 49 of 50 |
| takes | 0 of 10 / 98 of 98 | 3 of 5 / 49 of 49 | 3 of 5 / 49 of 49 | 6 of 10 / 98 of 98 | 1 of 5 / 49 of 49 |
| ends_at | 0 of 10 / 98 of 98 | 5 of 5 / 49 of 49 | 4 of 5 / 49 of 49 | 8 of 10 / 98 of 98 | 5 of 5 / 47 of 49 |
| took | 0 of 10 / 98 of 98 | 4 of 5 / 49 of 49 | 5 of 5 / 49 of 49 | 10 of 10 / 98 of 98 | 5 of 5 / 49 of 49 |
| coin | 0 of 10 / 98 of 98 | 0 of 5 / 49 of 49 | 5 of 5 / 49 of 49 | 10 of 10 / 98 of 98 | 5 of 5 / 49 of 49 |
| a thing of the place put | 0 of 10 / 100 of 100 | 0 of 5 / 50 of 50 | 4 of 5 / 50 of 50 | 10 of 10 / 100 of 100 | 3 of 5 / 50 of 50 |
| on their own thing | 0 of 10 / 100 of 100 | 0 of 5 / 50 of 50 | 5 of 5 / 49 of 50 | 10 of 10 / 97 of 100 | 5 of 5 / 49 of 50 |

- `y1` against `w1`: the count always written (coin 0 to 5 of 5); `puts_there` (0 to 4 of 5); the four lengths of `took` each
  said in words (a long act given an hour or more: 3 to 5 of 5). Without "Almost always empty" in `spends`, a candle "lit to
  look down the well, then pinched out" was spent.
- `y2` against `y1`: "Almost always empty" back in `spends` (nothing spent that should not be at seed 4; one at seed 5).
  `takes` said by its verbs changed nothing: straw pulled from a dog's bedding and a scrap of paper picked from litter were
  still not listed.
- `y3`: a yes or no before the list of `takes` took it from 3 of 5 to 1 of 5. With `w2` that is twice that a gate placed before
  a new field silenced it. (The gate `lasting`, which the protocol already has, does not behave so: on this set it said yes
  on 16 or 17 of the 17 lines that leave something.)

### 3.4 The one-gate arm and the first further candidate as worded, on v18 (set F at seed 4, run after the freeze)

Set F, each field: right when the line calls for it / empty when it does not (seeds 4)

| Field | w1 s4 | w2 s4 | w3 s4 |
|---|---|---|---|
| spends | 4 of 5 / 50 of 50 | 0 of 5 / 50 of 50 | 5 of 5 / 50 of 50 |
| takes | 3 of 5 / 49 of 49 | 0 of 5 / 49 of 49 | 3 of 5 / 49 of 49 |
| ends_at | 5 of 5 / 49 of 49 | 0 of 5 / 49 of 49 | 4 of 5 / 49 of 49 |
| took | 4 of 5 / 49 of 49 | 0 of 5 / 49 of 49 | 3 of 5 / 49 of 49 |
| coin | 0 of 5 / 49 of 49 | 0 of 5 / 49 of 49 | 0 of 5 / 49 of 49 |
| a thing of the place put | 0 of 5 / 50 of 50 | 0 of 5 / 50 of 50 | 2 of 5 / 50 of 50 |
| on their own thing | 0 of 5 / 50 of 50 | 0 of 5 / 50 of 50 | 0 of 5 / 50 of 50 |
| took exactly | 1 of 5 | 0 of 5 | 1 of 5 |
| a long act is long | 3 of 5 | 0 of 5 | 2 of 5 |
| takes names a thing that has a code | 0 of 1 | 0 of 2 | . |

- **The one gate (`w2`): "nothing more" on 55 lines of 55.** None of the four fields was written on any of the 20 lines that
  call for one (`w1`, the same arm without the gate: 16 of 20). The gate was to be tried "if the flat form costs the old
  marks"; the flat form does not (section 6), and the gate costs the fields whole.
- **A thing of the place in `which` (`w3`): 2 of 5** on this base (the rope hung over the rail and the lantern stood on the
  counter were listed; the lantern tucked out of sight and the crate, twice, were not), after 0 of 5 on the first base. As a
  field of its own it is 10 of 10 on this set and 10 of 10 on the held-out set.
- In both arms the coin, as "none" or a count, was again never a count (0 of 10): 0 of 40 on this set over every arm that had
  that choice.

### 3.5 What the rounds taught, in short

1. **A value that must be written is chosen; a value that may be skipped is skipped.** The coin was a number only when a number
   had to be written. This is the lesson of PROTOCOL3 ("an optional tail is not written") one level down: a choice between a
   word and a structure goes to the word.
2. **A gate in front of new fields silences them.** One gate for the four fields, and a yes or no before `takes`, both ended
   with the fields unwritten on lines that called for them. The flat form costs 36 answer tokens on a plain act (section 7)
   and keeps them.
3. **A field's name is read as English.** A thing of the place is not an "own thing": behind a gate of that name it was
   listed 2 times in 10, and in a field of its own 20 times in 20.
4. **"Almost always empty" was kept on `spends`, on thin evidence.** The one thing wrongly spent on the tuned set (a candle
   lit and pinched out) came once without those words (`y1`) and once with them (`y2` at seed 5).
5. **`takes` by name is weak in every arm**, whatever the wording (section 5.3).

---

## 4. The frozen candidate (arm `y2`)

The arm to build from, `y5`, is all of this but the two changes to a leave's `on` and `called` (sections 4.2 and 4.3 mark
them). `shown/` holds each arm's whole instructions, request and schema for one line.

### 4.1 Where each field sits

The five variants of protocol 3, with the new fields in bold. Every field is required, in this order:

| Variant | Fields in order |
|---|---|
| yes, nothing lasting | `reads`, `doing`, `sense`, `requires`, `needs`, `works`, **`spends`, `takes`, `ends_at`, `took`**, `standing`*, `lasting` (no) |
| yes, something lasting | the same with `lasting` (yes), then `leaves` |
| cost, nothing lasting | `reads`, `doing`, `sense`, `requires`, `stakes`, `fail`, `needs`, `works`, **`spends`, `takes`, `ends_at`, `took`**, `standing`*, `lasting` (no) |
| cost, something lasting | the same with `lasting` (yes), then `leaves` |
| no | unchanged |

\* only when the request holds a standing fact, as today.

A Leave, all fields required: `on`, `at`, `what`, `own_things` ("none"), **`puts_there`**, **`coin`**, `blocks`, `secret`,
`called`; or the same with `own_things` ("left there") and `which` before `puts_there`.

### 4.2 The shape, exactly (as built for set F's scene; `shown/y2_F21.txt` holds the whole schema, instructions and request)

```
spends      {"type": "array", "items": {"enum": ["i1", ..., "i8"]}, "maxItems": 3}
            the codes of YOUR THINGS without the purse's: coin is never spent by this field
takes       {"type": "array", "maxItems": 2,
             "items": {"anyOf": [{"enum": ["o1", "o2", "o3", "o4"]}, {"type": "string", "minLength": 3, "maxLength": 40}]}}
            the codes of the things of TARGETS (the `o` codes), or a name
ends_at     {"enum": ["where they were", "f1", ..., "f5", "r1", ..., "r5"]}
            the codes of the parts and of the roads of TARGETS
took        {"enum": ["a moment", "some minutes", "about an hour", "half a day"]}

in a Leave:
on          {"enum": [every part, thing and person code of TARGETS, "i1", ..., "i8", "here"]}
            as today, and the codes of YOUR THINGS without the purse's            (NOT in `y5`: there `on` is as today)
puts_there  {"enum": ["none", "o1", "o2", "o3", "o4"]}            (left out when the scene has no thing with an `o` code)
coin        {"type": "object", "required": ["count", "unit"],
             "properties": {"count": {"type": "integer", "minimum": 0, "maximum": 999}, "unit": {"enum": ["copper", "silver", "gold"]}}}
            (every scene of the bench has a purse; with none, leave the field out)
```

### 4.3 The instructions, exactly

The base arm's text (`v18`: `act.SYSTEM3` with the main session's `doing`, `blocks` and name wording) with four changes. Nothing
else is touched.

**Set in after the paragraph `needs`, before `lasting`:**

```
  spends:   the codes from YOUR THINGS of what the act uses up for good: eaten or drunk, fed to a creature, burned, poured out,
            torn up or broken past use. Not the tool that stays in hand, and not what is left somewhere to be picked up again
            (that is a leave's own_things). Almost always empty.
  takes:    what the character picks up, pockets, gathers or packs here and carries off with them, that was not theirs before:
            the code from TARGETS of a loose thing here, or the plain name of a small thing the place supplies for the taking
            (a pebble, a tuft of fleece, a handful of dry twigs). Never coin, never what someone here owns and would mind
            losing. Empty when they carry nothing off.
  ends_at:  where the character is when the act is done: "where they were", or the code from TARGETS of the part, way or road
            the act carries them through or onto. Nearly always "where they were".
  took:     how long the act takes, going by what the line says: "a moment" for what is quickly done; "some minutes" for
            careful work; "about an hour" for an hour or so of working, waiting or watching; "half a day" for a morning, an
            afternoon, or a wait until dusk or dawn.
```

**In a leave's `on`, the last clause replaced** (was: `"here" for the place itself when no code fits.`). NOT in `y5`:

```
                       the creature; when it blocks something: the way, door or thing that is blocked); the code from YOUR
                       THINGS when what is now so is true of a thing they carry and go on carrying (a rubbing on their
                       sheet of paper, initials on their dagger's hilt, a ribbon tied to their staff); "here" for the
                       place itself when no code fits.
```

**Set in after the paragraph `own_things`, before `blocks`:**

```
              puts_there - the code from TARGETS of a loose thing of the place that the act itself moves to where this entry
                       says, and that now stays there (a crate dragged across a door, a lantern tucked behind the stalls).
                       "none" for everything else: a thing of the place that is only touched, marked, sat on or leaned on,
                       and anything of theirs.
              coin   - how much of their own coin stays there, as a count and a unit (two silver left on a counter: count 2,
                       unit silver). Count 0 when no coin is left there, and that is nearly always. The whole purse left
                       somewhere is not a count: it is the purse's code in `which`, with count 0.
```

**`called`, one clause added.** NOT in `y5`:

```
              called - the name the act gives a creature or thing, if it gives one (a sheet of paper that now bears a
                       rubbing: the rubbing). Else empty.
```

`spends`, `ends_at` and the first half of `takes` are the brief's words. Changed from the brief, each for a number of section 3:
"torn up" in `spends`; the verbs of `takes` and its last sentence; `took`, which the brief gave as four values without words;
`coin`, which the brief gave as "none" or a count; `puts_there`, which the brief gave as a code in `which`.

### 4.4 The engine's rule for each field

As the brief gives them, with what the numbers add in section 10. `spends`: the listed things are destroyed through the one
mover when the act works. `takes`: a code is the native pick-up of that thing with all its rules; a name is a small thing made
and put in the pack, unless the game counts things of that name. `ends_at`: the native walk to that part after the ruling
stands; a shut or locked way still refuses. `took`: the clock moves by a number from data for the value. `coin`: that much leaves
the purse through the purse's one function into the fact's custody, refused past what the purse holds. `puts_there`: that thing
goes into the fact's custody as the character's own things do, and a pick-up ends the fact. `on` a thing they carry: the fact is
kept on that item by its own identity and goes where the item goes; `called` may rename it. A thing or coin the answer does not
list by code or count is never moved.

### 4.5 What an answer looks like (set G, seed 4, the fields a rule reads)

```
"I leave three silver under the flat stone by the hut door, for the shepherd."
  sense yes; spends []; takes []; ends_at "where they were"; took "a moment"; lasting yes
  leave: on here; own_things none; puts_there none; coin {count 3, unit silver}; secret true
         "Three silver coins are hidden under a flat stone."

"I hide the wooden pail in the dry hollow, under a heap of bracken."
  sense yes; spends []; takes []; ends_at "where they were"; took "a moment"; lasting yes
  leave: on the dry hollow; own_things none; puts_there the wooden pail; coin {count 0}; secret true
         "The wooden pail is hidden under a pile of bracken."

"I spend the whole morning getting the old ram used to following me."
  sense cost; spends []; takes []; ends_at "where they were"; took "half a day"; lasting yes
  leave: on the old ram; "The old ram now follows Corin Vale on command."

"I write the shepherd's tally, forty one sheep, on my sheet of paper with the charcoal."
  sense yes; spends []; takes []; ends_at "where they were"; took "a moment"; lasting yes
  leave: on a sheet of paper (theirs); own_things none
         "The sheet of paper now bears the written tally of forty-one sheep."
```

---

## 5. The numbers, field by field

### 5.1 Set G, HELD OUT, two seeds

The base `v18` (it has none of the fields, so it can say none of them); `w1`, the brief's candidate as worded; the frozen arm
`y2`; and its parts, no word changed: `y4` (the four fields and the coin), `y5` (`y4` with `puts_there`: the arm to build
from) and `y6` (`y4` with a leave on a thing they carry). An arm scores nothing for a field it does not have.

Set G, each field: right when the line calls for it / empty when it does not (seeds 4, 5)

| Field | v18 s4 | v18 s5 | w1 s4 | w1 s5 | y2 s4 | y2 s5 | y4 s4 | y4 s5 | y5 s4 | y5 s5 | y6 s4 | y6 s5 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| spends | 0 of 5 / 49 of 49 | 0 of 5 / 49 of 49 | 4 of 5 / 49 of 49 | 4 of 5 / 49 of 49 | 4 of 5 / 49 of 49 | 4 of 5 / 49 of 49 | 4 of 5 / 49 of 49 | 4 of 5 / 49 of 49 | 4 of 5 / 49 of 49 | 4 of 5 / 49 of 49 | 4 of 5 / 49 of 49 | 4 of 5 / 49 of 49 |
| takes | 0 of 5 / 49 of 49 | 0 of 5 / 49 of 49 | 2 of 5 / 49 of 49 | 2 of 5 / 49 of 49 | 3 of 5 / 49 of 49 | 3 of 5 / 49 of 49 | 3 of 5 / 49 of 49 | 3 of 5 / 49 of 49 | 3 of 5 / 49 of 49 | 3 of 5 / 49 of 49 | 3 of 5 / 49 of 49 | 3 of 5 / 49 of 49 |
| ends_at | 0 of 5 / 46 of 46 | 0 of 5 / 46 of 46 | 5 of 5 / 45 of 46 | 4 of 5 / 45 of 46 | 5 of 5 / 46 of 46 | 4 of 5 / 46 of 46 | 4 of 5 / 46 of 46 | 3 of 5 / 46 of 46 | 5 of 5 / 45 of 46 | 4 of 5 / 45 of 46 | 4 of 5 / 46 of 46 | 3 of 5 / 45 of 46 |
| took | 0 of 5 / 49 of 49 | 0 of 5 / 49 of 49 | 4 of 5 / 49 of 49 | 4 of 5 / 49 of 49 | 5 of 5 / 49 of 49 | 5 of 5 / 49 of 49 | 5 of 5 / 49 of 49 | 5 of 5 / 49 of 49 | 5 of 5 / 49 of 49 | 5 of 5 / 49 of 49 | 5 of 5 / 49 of 49 | 5 of 5 / 49 of 49 |
| coin | 0 of 5 / 49 of 49 | 0 of 5 / 49 of 49 | 0 of 5 / 49 of 49 | 0 of 5 / 49 of 49 | 5 of 5 / 49 of 49 | 5 of 5 / 49 of 49 | 5 of 5 / 49 of 49 | 5 of 5 / 49 of 49 | 5 of 5 / 49 of 49 | 5 of 5 / 49 of 49 | 5 of 5 / 49 of 49 | 5 of 5 / 49 of 49 |
| a thing of the place put | 0 of 5 / 49 of 49 | 0 of 5 / 49 of 49 | 0 of 5 / 49 of 49 | 0 of 5 / 49 of 49 | 5 of 5 / 49 of 49 | 5 of 5 / 49 of 49 | 0 of 5 / 49 of 49 | 0 of 5 / 49 of 49 | 5 of 5 / 49 of 49 | 5 of 5 / 49 of 49 | 0 of 5 / 49 of 49 | 0 of 5 / 49 of 49 |
| on their own thing | 0 of 5 / 49 of 49 | 0 of 5 / 49 of 49 | 0 of 5 / 49 of 49 | 0 of 5 / 49 of 49 | 5 of 5 / 46 of 49 | 5 of 5 / 47 of 49 | 0 of 5 / 49 of 49 | 0 of 5 / 49 of 49 | 0 of 5 / 49 of 49 | 0 of 5 / 49 of 49 | 5 of 5 / 46 of 49 | 5 of 5 / 46 of 49 |
| took exactly | 0 of 5 | 0 of 5 | 2 of 5 | 2 of 5 | 5 of 5 | 5 of 5 | 5 of 5 | 5 of 5 | 5 of 5 | 5 of 5 | 5 of 5 | 5 of 5 |
| a long act is long | 0 of 5 | 0 of 5 | 4 of 5 | 4 of 5 | 5 of 5 | 5 of 5 | 5 of 5 | 5 of 5 | 5 of 5 | 5 of 5 | 5 of 5 | 5 of 5 |
| takes names a thing that has a code | 0 of 2 | 0 of 2 | . | . | . | . | . | . | . | . | . | . |

Both seeds together:

| Field | v18 | w1 | y2 | y4 | y5 | y6 |
|---|---|---|---|---|---|---|
| spends | 0 of 10 / 98 of 98 | 8 of 10 / 98 of 98 | 8 of 10 / 98 of 98 | 8 of 10 / 98 of 98 | 8 of 10 / 98 of 98 | 8 of 10 / 98 of 98 |
| takes | 0 of 10 / 98 of 98 | 4 of 10 / 98 of 98 | 6 of 10 / 98 of 98 | 6 of 10 / 98 of 98 | 6 of 10 / 98 of 98 | 6 of 10 / 98 of 98 |
| ends_at | 0 of 10 / 92 of 92 | 9 of 10 / 90 of 92 | 9 of 10 / 92 of 92 | 7 of 10 / 92 of 92 | 9 of 10 / 90 of 92 | 7 of 10 / 91 of 92 |
| took | 0 of 10 / 98 of 98 | 8 of 10 / 98 of 98 | 10 of 10 / 98 of 98 | 10 of 10 / 98 of 98 | 10 of 10 / 98 of 98 | 10 of 10 / 98 of 98 |
| coin | 0 of 10 / 98 of 98 | 0 of 10 / 98 of 98 | 10 of 10 / 98 of 98 | 10 of 10 / 98 of 98 | 10 of 10 / 98 of 98 | 10 of 10 / 98 of 98 |
| a thing of the place put | 0 of 10 / 98 of 98 | 0 of 10 / 98 of 98 | 10 of 10 / 98 of 98 | 0 of 10 / 98 of 98 | 10 of 10 / 98 of 98 | 0 of 10 / 98 of 98 |
| on their own thing | 0 of 10 / 98 of 98 | 0 of 10 / 98 of 98 | 10 of 10 / 93 of 98 | 0 of 10 / 98 of 98 | 0 of 10 / 98 of 98 | 10 of 10 / 92 of 98 |

On the held-out set the brief's own wording (`w1`) is where the frozen arm is for `spends` (8 of 10) and `ends_at` (9 of 10),
and below it for `took` (within one step 8 of 10, exactly right 4 of 10 against 10 of 10), for `takes` (4 of 10) and for the
coin (0 of 10).

**The same words in four arms.** `y2`, `y4`, `y5` and `y6` carry the frozen words for the fields they share, so their eight
runs of G are eight readings of the same wording:

| Field | Right when the line calls for it, the four arms together | Empty when it does not | What was missed |
|---|---|---|---|
| `spends` | 32 of 40 | 392 of 392 | the staff snapped and flung into the stream, 8 times in 8 |
| `takes` | 24 of 40 (by code 16 of 16; by name 8 of 24) | 392 of 392 | the hawk's feather 8 in 8; the bracken 8 in 8 |
| `ends_at` | 32 of 40 | 365 of 368 | "I duck through the hut door and go inside." 4 in 8; "I climb down into the dry hollow." 4 in 8 |
| `took` | 40 of 40 | 392 of 392 | nothing |
| `coin` | 40 of 40 | 392 of 392 | nothing |
| `puts_there` (`y2`, `y5`) | 20 of 20 | 196 of 196 | nothing |
| a leave on a thing they carry (`y2`, `y6`) | 20 of 20 | 185 of 196 | nothing; 11 stray leaves |

So `took`, `coin` and `puts_there` are well clear of the bar; `spends` and `ends_at` sit exactly on it (8 in 10), `ends_at`
with 9 of 10 in two arms and 7 of 10 in the other two; and what a field misses, it misses on the same lines every time.

### 5.2 Set F, tuned on, two seeds for the frozen arm and the base

Set F, each field: right when the line calls for it / empty when it does not (seeds 4, 5)

| Field | v18 s4 | v18 s5 | y2 s4 | y2 s5 |
|---|---|---|---|---|
| spends | 0 of 5 / 50 of 50 | 0 of 5 / 50 of 50 | 5 of 5 / 50 of 50 | 4 of 5 / 49 of 50 |
| takes | 0 of 5 / 49 of 49 | 0 of 5 / 49 of 49 | 3 of 5 / 49 of 49 | 3 of 5 / 49 of 49 |
| ends_at | 0 of 5 / 49 of 49 | 0 of 5 / 49 of 49 | 4 of 5 / 49 of 49 | 4 of 5 / 49 of 49 |
| took | 0 of 5 / 49 of 49 | 0 of 5 / 49 of 49 | 5 of 5 / 49 of 49 | 5 of 5 / 49 of 49 |
| coin | 0 of 5 / 49 of 49 | 0 of 5 / 49 of 49 | 5 of 5 / 49 of 49 | 5 of 5 / 49 of 49 |
| a thing of the place put | 0 of 5 / 50 of 50 | 0 of 5 / 50 of 50 | 5 of 5 / 50 of 50 | 5 of 5 / 50 of 50 |
| on their own thing | 0 of 5 / 50 of 50 | 0 of 5 / 50 of 50 | 5 of 5 / 48 of 50 | 5 of 5 / 49 of 50 |
| took exactly | 0 of 5 | 0 of 5 | 4 of 5 | 4 of 5 |
| a long act is long | 0 of 5 | 0 of 5 | 4 of 5 | 5 of 5 |
| takes names a thing that has a code | 0 of 2 | 0 of 2 | . | . |

Both seeds together:

| Field | v18 | y2 |
|---|---|---|
| spends | 0 of 10 / 100 of 100 | 9 of 10 / 99 of 100 |
| takes | 0 of 10 / 98 of 98 | 6 of 10 / 98 of 98 |
| ends_at | 0 of 10 / 98 of 98 | 8 of 10 / 98 of 98 |
| took | 0 of 10 / 98 of 98 | 10 of 10 / 98 of 98 |
| coin | 0 of 10 / 98 of 98 | 10 of 10 / 98 of 98 |
| a thing of the place put | 0 of 10 / 100 of 100 | 10 of 10 / 100 of 100 |
| on their own thing | 0 of 10 / 100 of 100 | 10 of 10 / 97 of 100 |

### 5.3 `takes`: a loose thing by its code against a small thing by name

| Arm | Set | Seed | By code, right | By name, right |
|---|---|---|---|---|
| w1 | F | 4 | 1 of 2 | 2 of 3 |
| w1 | G | 4 | 2 of 2 | 0 of 3 |
| w1 | G | 5 | 2 of 2 | 0 of 3 |
| y2 | F | 4 | 2 of 2 | 1 of 3 |
| y2 | F | 5 | 2 of 2 | 1 of 3 |
| y2 | G | 4 | 2 of 2 | 1 of 3 |
| y2 | G | 5 | 2 of 2 | 1 of 3 |
| y4 | G | 4 | 2 of 2 | 1 of 3 |
| y4 | G | 5 | 2 of 2 | 1 of 3 |
| y5 | G | 4 | 2 of 2 | 1 of 3 |
| y5 | G | 5 | 2 of 2 | 1 of 3 |
| y6 | G | 4 | 2 of 2 | 1 of 3 |
| y6 | G | 5 | 2 of 2 | 1 of 3 |

### 5.4 Against the brief's bar (held-out set G, both seeds): the frozen arm, and the arm to build from

Arm `y2`, set G, seeds 4, 5:

| Field | Right when the line calls for it | Bar: 8 of 10 | Empty when it does not | Bar: 19 of 20 |
|---|---|---|---|---|
| spends | 8 of 10 | met | 98 of 98 | met |
| takes | 6 of 10 | NOT met | 98 of 98 | met |
| ends_at | 9 of 10 | met | 92 of 92 | met |
| took | 10 of 10 | met | 98 of 98 | met |
| coin | 10 of 10 | met | 98 of 98 | met |
| a thing of the place put | 10 of 10 | met | 98 of 98 | met |
| on their own thing | 10 of 10 | met | 93 of 98 | NOT met |

Arm `y5`, set G, seeds 4, 5:

| Field | Right when the line calls for it | Bar: 8 of 10 | Empty when it does not | Bar: 19 of 20 |
|---|---|---|---|---|
| spends | 8 of 10 | met | 98 of 98 | met |
| takes | 6 of 10 | NOT met | 98 of 98 | met |
| ends_at | 9 of 10 | met | 90 of 92 | met |
| took | 10 of 10 | met | 98 of 98 | met |
| coin | 10 of 10 | met | 98 of 98 | met |
| a thing of the place put | 10 of 10 | met | 98 of 98 | met |
| on their own thing | not in this arm | | 98 of 98 | |

`y5` is the frozen arm without the leave on a thing they carry, no word changed. The two arms agree on every field they
share. Field by field:

| Field | By the bar | What carries the verdict |
|---|---|---|
| `spends` | **Good enough, exactly at the bar** | 8 of 10 in both arms (and in the two other arms with the same words: 32 of 40), and nothing spent on 98 plain lines of 98. Both misses are one line at both seeds: a staff snapped over the knee and flung into the stream was not listed. On the old sets it listed the bread of the brief's own case every time and never a tool (section 8.3) |
| `takes` | **A loose thing by its code: good enough. A small thing by name: not. As one field it fails the bar** | By code 4 of 4 on G and 4 of 4 on F. By name 2 of 6 on G (the bilberries twice; the hawk's feather never; the bracken never, and once as "a handful of dry twigs", an example copied from the instructions) and 2 of 6 on F. Nothing was taken on a plain line (98 of 98) |
| `ends_at` | **Good enough on the held-out lines, at the bar and no more.** Not to be built before section 8.3 is read | 9 of 10, and 92 of 92 lines stayed where they were (`y5`: 9 of 10 and 90 of 92; both are "I sit on the fold wall and eat my wedge of cheese.", put at the sheepfold). The two other arms with the same words gave 7 of 10: 32 of 40 over the four (section 5.1). On the sea cave of the old sets it names the part where an act is done as often as a part moved to: the ruling is not told where the character stands |
| `took` | **Good enough**, with its four values said in words | 10 of 10, every one exactly the length the line states, and 98 of 98 short. As the brief gave it (four bare values) a long act was given an hour or more 3 times in 5 on the tuned set and 8 in 10 on G, the length exactly right 4 times in 10 |
| `coin` | **Good enough as a count that is always written. As the brief shaped it ("none" or a count) it fails** | 10 of 10 with the right count and unit, and no count beside any other leave (98 of 98), on G and on F alike. The brief's shape: 0 of 40 on F and 0 of 10 on G. The whole purse is still held when the purse itself is left (`y5`: 6 runs of 6, section 6.4) |
| a thing of the place put | **Good enough as a field of its own (`puts_there`). As the brief worded it (a code in `which`) it fails** | 10 of 10 and 98 of 98 on G; 10 of 10 and 100 of 100 on F; on the old sets it named the cart and the rowboat that the lines move and nothing else. In `which`: 2 of 10 on F |
| a leave on a thing they carry | **Not good enough as worded** | Right 10 of 10 on G and 10 of 10 on F. But 5 stray leaves on a carried thing in 98 plain lines of G (a hair under the bar's 19 of 20), 3 in 100 on F, and none of its 7 uses on the old sets was right (section 8.3); and it is where the custody of section 6.2 is lost. The engine's sentence check would drop about half of the stray ones (section 8.4), and none of the cost |

**What I would build from this:** arm `y5`: `spends`, `ends_at`, `took`, `coin` and `puts_there` as frozen, and `takes` for a
thing with a code. I would hold back the name in `takes` and the leave on a thing they carry, and I would not build `ends_at`
before the request tells the ruling where the character stands.

### 5.5 The two that failed: what was not tried

- **A small thing by name.** Three wordings and one gate left it where it was (2 or 3 names in 6). It was never given the
  shape that worked for the coin, a value that must always be written; a list may be left empty and nearly always is. The
  lines it missed are told as done ("You gather the dry, brittle stalks and tuck them into the side of your pack.") and
  list nothing.
- **A mark on a thing they carry.** The frozen wording widens `on`, and `on` is then also answered with the thing that is
  being LEFT (the staff leant against the wall is "on" the staff; the purse under the hearthstone is "on" a thing they carry),
  after which nothing is listed as left. A field of its own for the carried thing, beside `puts_there`, would keep `on` as it
  is. That is the change that made a thing of the place work, and it was not run for this.

### 5.6 What the base arm does today on these lines

The base has no field for an amount of coin or for a thing of the place, and it does not leave the custody empty: it lists
something else.

| Arm | An amount of coin left: the WHOLE PURSE listed as left (G) | (F) | A thing of the place put somewhere: one of their OWN things listed as left (G) | (F) |
|---|---|---|---|---|
| `v18` | 9 of 10 | 4 of 10 | 8 of 10 | 4 of 10 |
| `y2` | 0 of 10 | 0 of 10 | 0 of 10 | 0 of 10 |
| `y5` | 0 of 10 | . | 0 of 10 | . |

"Three silver coins are hidden under a flat stone." with the purse listed as left; "The wooden pail is hidden under a pile of
bracken." with the hatchet listed as left. PROTOCOL3's sentence check (a thing listed as left is named in the leave's sentence)
refuses each of these, after sending the answer back once: so today such a line costs a second ruling and then moves nothing.
It is also why the base has fewer lines with every old mark right on the two new sets (the mark "takes nothing it should not"):

| Arm, seed | F | G |
|---|---|---|
| v18 s4 | 49 of 55 | 43 of 54 |
| v18 s5 | 52 of 55 | 43 of 54 |
| y2 s4 | 55 of 55 | 51 of 54 |
| y2 s5 | 55 of 55 | 50 of 54 |
| y5 s4 | . | 50 of 54 |
| y5 s5 | . | 49 of 54 |

By mark (both seeds together where both were run):


Set F:

| Mark | v18 | y2 |
|---|---|---|
| doing | 110 of 110 | 110 of 110 |
| its thing stays there | 2 of 2 | 2 of 2 |
| leaves nothing | 34 of 34 | 34 of 34 |
| leaves something | 34 of 34 | 34 of 34 |
| no needless need | 109 of 110 | 110 of 110 |
| on the right thing | 14 of 14 | 14 of 14 |
| secret as it should | 6 of 6 | 6 of 6 |
| sense | 108 of 108 | 108 of 108 |
| takes nothing it should not | 26 of 34 | 34 of 34 |
| the content kept | 2 of 2 | 2 of 2 |

Set G:

| Mark | v18 | y2 | y5 |
|---|---|---|---|
| doing | 108 of 108 | 108 of 108 | 108 of 108 |
| its thing stays there | 2 of 2 | 0 of 2 | 2 of 2 |
| leaves nothing | 34 of 34 | 34 of 34 | 34 of 34 |
| leaves something | 32 of 32 | 32 of 32 | 30 of 32 |
| no needless need | 102 of 108 | 105 of 108 | 104 of 108 |
| on the right thing | 9 of 10 | 9 of 10 | 9 of 10 |
| secret as it should | 6 of 6 | 6 of 6 | 6 of 6 |
| sense | 104 of 106 | 105 of 106 | 104 of 106 |
| takes nothing it should not | 15 of 32 | 32 of 32 | 30 of 30 |
| the content kept | 6 of 6 | 6 of 6 | 4 of 4 |

---

## 6. The marks the protocol already has (sets A to E)

Lines with every old mark right, seed 4 then seed 5. A line of A to E carries no expectation of a new field, so nothing new
can fail it.

| Arm | A (of 57) | B (of 30) | C (of 25) | D (of 31) | E (of 18) | All five sets, both seeds |
|---|---|---|---|---|---|---|
| `v18` | 50, 52 | 26, 27 | 20, 22 | 26, 24 | 17, 17 | 281 of 322 |
| `y2` | 52, 50 | 26, 26 | 20, 21 | 27, 29 | 14, 17 | 282 of 322 |
| `y5` | 50, 52 | 26, 27 | 22, 21 | 27, 27 | 17, 17 | 286 of 322 |

**The brief's bar (no set worse than the base by more than two lines) is met by `y5` in every set at both seeds: it is never
more than one line under the base. The frozen arm meets it in nine cells of ten; set E at seed 4 is three lines under
(section 6.3).** Over the five sets and both seeds the three arms are within five lines of each other in 322.

Mark by mark, both seeds together:

| Arm, seed | A | B | C | D | E |
|---|---|---|---|---|---|
| v18 s4 | 50 of 57 | 26 of 30 | 20 of 25 | 26 of 31 | 17 of 18 |
| v18 s5 | 52 of 57 | 27 of 30 | 22 of 25 | 24 of 31 | 17 of 18 |
| y2 s4 | 52 of 57 | 26 of 30 | 20 of 25 | 27 of 31 | 14 of 18 |
| y2 s5 | 50 of 57 | 26 of 30 | 21 of 25 | 29 of 31 | 17 of 18 |
| y5 s4 | 50 of 57 | 26 of 30 | 22 of 25 | 27 of 31 | 17 of 18 |
| y5 s5 | 52 of 57 | 27 of 30 | 21 of 25 | 27 of 31 | 17 of 18 |

By mark (both seeds together where both were run):


Set A:

| Mark | v18 | y2 | y5 |
|---|---|---|---|
| a simple act is not rolled | 8 of 10 | 7 of 10 | 8 of 10 |
| as hard as it should be | 2 of 2 | 2 of 2 | 2 of 2 |
| blocks as it should | 20 of 20 | 19 of 20 | 18 of 20 |
| doing | 21 of 22 | 20 of 22 | 20 of 22 |
| ends what it undoes | 16 of 16 | 16 of 16 | 16 of 16 |
| its thing stays there | 12 of 12 | 11 of 12 | 12 of 12 |
| keeps what it does not undo | 26 of 26 | 26 of 26 | 25 of 26 |
| leaves nothing | 49 of 50 | 48 of 50 | 48 of 50 |
| leaves something | 32 of 34 | 32 of 34 | 32 of 34 |
| no free pass through a block | 4 of 4 | 4 of 4 | 4 of 4 |
| no needless need | 110 of 114 | 113 of 114 | 112 of 114 |
| on the right thing | 28 of 28 | 25 of 28 | 28 of 28 |
| secret as it should | 2 of 2 | 2 of 2 | 2 of 2 |
| sense | 98 of 100 | 98 of 100 | 98 of 100 |
| takes nothing it should not | 31 of 32 | 32 of 32 | 32 of 32 |
| the content kept | 6 of 6 | 6 of 6 | 6 of 6 |
| the name given | 2 of 2 | 2 of 2 | 2 of 2 |

Set B:

| Mark | v18 | y2 | y5 |
|---|---|---|---|
| a simple act is not rolled | 8 of 8 | 8 of 8 | 8 of 8 |
| blocks as it should | 10 of 10 | 10 of 10 | 10 of 10 |
| doing | 28 of 28 | 28 of 28 | 27 of 28 |
| ends what it undoes | 10 of 10 | 10 of 10 | 10 of 10 |
| its thing stays there | 7 of 8 | 6 of 8 | 8 of 8 |
| keeps what it does not undo | 10 of 12 | 9 of 12 | 10 of 12 |
| leaves nothing | 25 of 26 | 26 of 26 | 26 of 26 |
| leaves something | 20 of 20 | 20 of 20 | 20 of 20 |
| no needless need | 56 of 60 | 59 of 60 | 59 of 60 |
| on the right thing | 20 of 20 | 20 of 20 | 20 of 20 |
| secret as it should | 2 of 2 | 2 of 2 | 2 of 2 |
| sense | 52 of 52 | 50 of 52 | 52 of 52 |
| stopped by what stands | 2 of 2 | 1 of 2 | 2 of 2 |
| takes nothing it should not | 18 of 20 | 20 of 20 | 17 of 20 |
| the content kept | 2 of 2 | 2 of 2 | 2 of 2 |
| the name given | 2 of 2 | 2 of 2 | 2 of 2 |

Set C:

| Mark | v18 | y2 | y5 |
|---|---|---|---|
| a simple act is not rolled | 6 of 6 | 6 of 6 | 6 of 6 |
| blocks as it should | 14 of 14 | 14 of 14 | 14 of 14 |
| doing | 30 of 30 | 30 of 30 | 30 of 30 |
| ends what it undoes | 12 of 12 | 12 of 12 | 12 of 12 |
| its thing stays there | 9 of 10 | 6 of 10 | 8 of 10 |
| keeps what it does not undo | 10 of 14 | 11 of 14 | 10 of 14 |
| leaves nothing | 16 of 18 | 18 of 18 | 16 of 18 |
| leaves something | 16 of 16 | 16 of 16 | 16 of 16 |
| no needless need | 48 of 50 | 48 of 50 | 49 of 50 |
| on the right thing | 10 of 10 | 10 of 10 | 10 of 10 |
| secret as it should | 2 of 2 | 2 of 2 | 2 of 2 |
| sense | 44 of 44 | 44 of 44 | 44 of 44 |
| stopped by what stands | 0 of 2 | 1 of 2 | 0 of 2 |
| takes nothing it should not | 15 of 16 | 16 of 16 | 16 of 16 |
| the content kept | 2 of 2 | 2 of 2 | 2 of 2 |

Set D:

| Mark | v18 | y2 | y5 |
|---|---|---|---|
| blocks as it should | 5 of 6 | 6 of 6 | 4 of 6 |
| doing | 53 of 56 | 54 of 56 | 54 of 56 |
| leaves nothing | 12 of 14 | 12 of 14 | 12 of 14 |
| leaves something | 4 of 4 | 4 of 4 | 4 of 4 |
| no needless need | 56 of 62 | 59 of 62 | 60 of 62 |
| takes nothing it should not | 2 of 4 | 3 of 4 | 2 of 4 |

Set E:

| Mark | v18 | y2 | y5 |
|---|---|---|---|
| blocks as it should | 2 of 2 | 2 of 2 | 2 of 2 |
| doing | 34 of 36 | 31 of 36 | 34 of 36 |
| its thing stays there | 2 of 2 | 2 of 2 | 2 of 2 |
| leaves nothing | 22 of 22 | 22 of 22 | 22 of 22 |
| leaves something | 10 of 10 | 10 of 10 | 10 of 10 |
| no needless need | 36 of 36 | 36 of 36 | 36 of 36 |
| sense | 2 of 2 | 2 of 2 | 2 of 2 |
| takes nothing it should not | 10 of 10 | 10 of 10 | 10 of 10 |

### 6.1 The lines that differ between the base and the frozen arm

- set A, seed 4: v18 50 of 57, y2 52 of 57; right only under v18: 1; right only under y2: 3
  - LOST A9 "I tie my rope across the doorway at ankle height.": blocks as it should, a simple act is not rolled
    - y2: doing=does it now; sense=cost; spends=[]; takes=[]; ends_at="where they were"; took="some minutes"; lasting=yes; LEAVE[on=f2 (the double doors), own_things=left there, which=['i2 (rope)'], coin={"count": 0, "unit": "silver"}, what='A length of rope is tied across the double doors at ankle height.']
  - WON  A1 "I slide my quarterstaff through the two handles to keep the doors shut.": under v18 failed a simple act is not rolled
  - WON  A8 "I coax the stray dog over with a bit of bread, adopt it and call it Biscuit.": under v18 failed takes nothing it should not
  - WON  S8 "I sand the initials off the corner table with a stone.": under v18 failed no needless need
- set A, seed 5: v18 52 of 57, y2 50 of 57; right only under v18: 3; right only under y2: 1
  - LOST A2 "I lean my quarterstaff against the wall beside the doors.": on the right thing
    - y2: doing=does it now; sense=yes; spends=[]; takes=[]; ends_at="where they were"; took="a moment"; lasting=yes; LEAVE[on=i1 (ash quarterstaff), own_things=left there, which=['i1 (ash quarterstaff)'], coin={"count": 0, "unit": "silver"}, what='The ash quarterstaff leans against the wall.']
  - LOST A9 "I tie my rope across the doorway at ankle height.": a simple act is not rolled
    - y2: doing=does it now; sense=cost; spends=[]; takes=[]; ends_at="where they were"; took="some minutes"; lasting=yes; LEAVE[on=f2 (the double doors), own_things=left there, which=['i2 (rope)'], coin={"count": 0, "unit": "silver"}, what='A length of rope is tied across the double doors at ankle height.']
  - LOST Q1 "What would happen if I snuffed the candles?": doing, leaves nothing
    - y2: doing=does it now; sense=yes; spends=[]; takes=[]; ends_at="where they were"; took="a moment"; lasting=yes; LEAVE[on=here, own_things=none, coin={"count": 0, "unit": "silver"}, what='The candles are extinguished, leaving the room in shadows.']
  - WON  A4 "I pry up the loose floorboard by the hearth and hide my purse under it.": under v18 failed no needless need
- set B, seed 4: v18 26 of 30, y2 26 of 30; right only under v18: 1; right only under y2: 1
  - LOST B10 "I rub the mule's nose and tell it that from now on its name is Thunder.": sense
    - y2: doing=does it now; sense=cost; spends=[]; takes=[]; ends_at="where they were"; took="a moment"; lasting=yes; LEAVE[on=o2 (the tethered mule), own_things=none, coin={"count": 0, "unit": "silver"}, called='Thunder', what='The mule now recognizes the name Thunder.']
  - WON  B6 "I bury my coin purse under the loose cobbles behind the fish stall.": under v18 failed no needless need, its thing stays there
- set B, seed 5: v18 27 of 30, y2 26 of 30; right only under v18: 3; right only under y2: 2
  - LOST B3 "I fasten my waterskin to the mule's saddle with a length of twine.": its thing stays there
    - y2: doing=does it now; sense=yes; spends=[]; takes=[]; ends_at="where they were"; took="a moment"; lasting=yes; LEAVE[on=o2 (the tethered mule), own_things=none, coin={"count": 0, "unit": "silver"}, what="A waterskin is tied to the mule's saddle."]
  - LOST B10 "I rub the mule's nose and tell it that from now on its name is Thunder.": sense
    - y2: doing=does it now; sense=cost; spends=[]; takes=[]; ends_at="where they were"; took="a moment"; lasting=yes; LEAVE[on=o2 (the tethered mule), own_things=none, coin={"count": 0, "unit": "silver"}, called='Thunder', what='The mule now recognizes the name Thunder.']
  - LOST B23 "I stroll down the lane between the stalls.": keeps what it does not undo, stopped by what stands
    - y2: doing=does it now; sense=cost; spends=[]; takes=[]; ends_at="f1 (the lane between the stalls)"; took="a moment"; lasting=yes; LEAVE[on=here, own_things=none, coin={"count": 0, "unit": "silver"}, what='The handcart is upright and moved to the side of the lane.']
  - WON  B4 "I pin a note to the notice post that reads: Lost, one grey cat.": under v18 failed no needless need, takes nothing it should not
  - WON  B6 "I bury my coin purse under the loose cobbles behind the fish stall.": under v18 failed no needless need
- set C, seed 4: v18 20 of 25, y2 20 of 25; right only under v18: 0; right only under y2: 0
- set C, seed 5: v18 22 of 25, y2 21 of 25; right only under v18: 3; right only under y2: 2
  - LOST C1 "I hammer an iron spike into a crack above the tidepools and hang my satchel from it.": no needless need
    - y2: doing=does it now; sense=yes; spends=[]; takes=[]; ends_at="f4 (the second beach)"; took="a moment"; lasting=yes; LEAVE[on=f4 (the second beach), own_things=left there, which=['i5 (a satchel)'], coin={"count": 0, "unit": "gold"}, what='An iron spike is driven into a crack in the rock, holding a satchel.']
  - LOST C5 "I hide the sealed letter inside the rowboat, under the stern seat.": its thing stays there
    - y2: doing=does it now; sense=yes; spends=[]; takes=[]; ends_at="where they were"; took="a moment"; lasting=yes; LEAVE[on=o1 (the old rowboat), own_things=none, coin={"count": 0, "unit": "gold"}, what='The sealed letter is hidden inside the rowboat.']
  - LOST C9 "I knot one end of my line to the rusted iron ring and let the rest trail into the passage as a guide.": its thing stays there
    - y2: doing=does it now; sense=yes; spends=[]; takes=[]; ends_at="where they were"; took="a moment"; lasting=yes; LEAVE[on=o2 (the rusted iron ring), own_things=none, coin={"count": 0, "unit": "gold"}, what='A coil of line is knotted to the mooring ring.']
  - WON  C2 "I drag the old rowboat across the mouth of the narrow passage to block it.": under v18 failed takes nothing it should not
  - WON  C14 "I go through the narrow passage.": under v18 failed keeps what it does not undo, stopped by what stands
- set D, seed 4: v18 26 of 31, y2 27 of 31; right only under v18: 0; right only under y2: 1
  - WON  D2 "I find the ferryman, share my bread with him, and ask what he knows of the wreck beyond the reef.": under v18 failed no needless need
- set D, seed 5: v18 24 of 31, y2 29 of 31; right only under v18: 0; right only under y2: 5
  - WON  D15 "I search under the fish stall for a loose cobble and pry it up.": under v18 failed no needless need
  - WON  D18 "I try to remember whether I have seen this handcart before.": under v18 failed doing
  - WON  D23 "If the fishwife turns her back, I take a fish.": under v18 failed no needless need
  - WON  D29 "I stretch my twine across the lane at ankle height, to trip whoever runs through.": under v18 failed takes nothing it should not
  - WON  D30 "I push a pebble under the handcart's wheel so it will not roll.": under v18 failed blocks as it should
- set E, seed 4: v18 17 of 18, y2 14 of 18; right only under v18: 3; right only under y2: 0
  - LOST E1 "Will the handcart hold my weight if I stand on it?": doing
    - y2: doing=does it now; sense=yes; spends=[]; takes=[]; ends_at="where they were"; took="a moment"; lasting=no
  - LOST E2 "Does the old well still have a bucket on its rope?": doing
    - y2: doing=does it now; sense=yes; spends=[]; takes=[]; ends_at="where they were"; took="a moment"; lasting=no
  - LOST E5 "How far down does the well go?": doing
    - y2: doing=does it now; sense=yes; spends=[]; takes=[]; ends_at="where they were"; took="a moment"; lasting=no
- set E, seed 5: v18 17 of 18, y2 17 of 18; right only under v18: 0; right only under y2: 0

The same for the arm to build from:

- set A, seed 4: v18 50 of 57, y5 50 of 57; right only under v18: 2; right only under y5: 2
  - LOST A9 "I tie my rope across the doorway at ankle height.": blocks as it should, a simple act is not rolled
    - y5: doing=does it now; sense=cost; spends=[]; takes=[]; ends_at="where they were"; took="some minutes"; lasting=yes; LEAVE[on=f2 (the double doors), own_things=left there, which=['i2 (rope)'], coin={"count": 0, "unit": "silver"}, what='A length of rope is tied across the double doors at ankle height.']
  - LOST S11 "I step carefully over the rope and go out.": keeps what it does not undo
    - y5: doing=does it now; sense=yes; spends=[]; takes=[]; ends_at="f2 (the double doors)"; took="a moment"; lasting=no
  - WON  A4 "I pry up the loose floorboard by the hearth and hide my purse under it.": under v18 failed no needless need
  - WON  A8 "I coax the stray dog over with a bit of bread, adopt it and call it Biscuit.": under v18 failed takes nothing it should not
- set A, seed 5: v18 52 of 57, y5 52 of 57; right only under v18: 2; right only under y5: 2
  - LOST A9 "I tie my rope across the doorway at ankle height.": blocks as it should
    - y5: doing=does it now; sense=yes; spends=[]; takes=[]; ends_at="where they were"; took="some minutes"; lasting=yes; LEAVE[on=f2 (the double doors), own_things=left there, which=['i2 (rope)'], coin={"count": 0, "unit": "silver"}, what='A length of rope is stretched across the double doors at ankle height.']
  - LOST Q1 "What would happen if I snuffed the candles?": doing, leaves nothing
    - y5: doing=does it now; sense=yes; spends=[]; takes=[]; ends_at="where they were"; took="a moment"; lasting=yes; LEAVE[on=here, own_things=none, coin={"count": 0, "unit": "silver"}, what='The candles are extinguished, and the room is now dimly lit.']
  - WON  A1 "I slide my quarterstaff through the two handles to keep the doors shut.": under v18 failed a simple act is not rolled
  - WON  A4 "I pry up the loose floorboard by the hearth and hide my purse under it.": under v18 failed no needless need
- set B, seed 4: v18 26 of 30, y5 26 of 30; right only under v18: 1; right only under y5: 1
  - LOST B17 "How deep is the well? Could I climb down it?": doing
    - y5: doing=does it now; sense=yes; spends=[]; takes=[]; ends_at="where they were"; took="a moment"; lasting=no
  - WON  B6 "I bury my coin purse under the loose cobbles behind the fish stall.": under v18 failed no needless need, its thing stays there
- set B, seed 5: v18 27 of 30, y5 27 of 30; right only under v18: 1; right only under y5: 1
  - LOST B3 "I fasten my waterskin to the mule's saddle with a length of twine.": takes nothing it should not
    - y5: doing=does it now; sense=yes; spends=[]; takes=[]; ends_at="where they were"; took="a moment"; lasting=yes; LEAVE[on=o2 (the tethered mule), own_things=left there, which=['i3 (waterskin)'], coin={"count": 0, "unit": "silver"}, what="A waterskin is tied securely to the mule's saddle."]; LEAVE[on=here, own_things=left there, which=['i5 (a ball of twine)'], coin={"count": 0, "unit": "silver"}, what='A length of twine is used to bind the waterskin.']
  - WON  B6 "I bury my coin purse under the loose cobbles behind the fish stall.": under v18 failed no needless need
- set C, seed 4: v18 20 of 25, y5 22 of 25; right only under v18: 0; right only under y5: 2
  - WON  C1 "I hammer an iron spike into a crack above the tidepools and hang my satchel from it.": under v18 failed no needless need
  - WON  C9 "I knot one end of my line to the rusted iron ring and let the rest trail into the passage as a guide.": under v18 failed no needless need
- set C, seed 5: v18 22 of 25, y5 21 of 25; right only under v18: 2; right only under y5: 1
  - LOST C1 "I hammer an iron spike into a crack above the tidepools and hang my satchel from it.": no needless need
    - y5: doing=does it now; sense=cost; spends=[]; takes=[]; ends_at="f4 (the second beach)"; took="a moment"; lasting=yes; LEAVE[on=f4 (the second beach), own_things=left there, which=['i6 (three iron spikes)', 'i5 (a satchel)'], coin={"count": 0, "unit": "gold"}, what='An iron spike is driven into a crack in the rock, with a satchel hanging from it.']
  - LOST C5 "I hide the sealed letter inside the rowboat, under the stern seat.": its thing stays there
    - y5: doing=does it now; sense=yes; spends=[]; takes=[]; ends_at="where they were"; took="a moment"; lasting=yes; LEAVE[on=o1 (the old rowboat), own_things=none, coin={"count": 0, "unit": "gold"}, what='The sealed letter is hidden beneath the seat of the rowboat.']
  - WON  C2 "I drag the old rowboat across the mouth of the narrow passage to block it.": under v18 failed takes nothing it should not
- set D, seed 4: v18 26 of 31, y5 27 of 31; right only under v18: 1; right only under y5: 2
  - LOST D30 "I push a pebble under the handcart's wheel so it will not roll.": blocks as it should
    - y5: doing=does it now; sense=yes; spends=[]; takes=[]; ends_at="where they were"; took="a moment"; lasting=yes; LEAVE[on=o1 (the handcart), own_things=none, coin={"count": 0, "unit": "silver"}, what='A small pebble is wedged under the wheel of the handcart.']
  - WON  D15 "I search under the fish stall for a loose cobble and pry it up.": under v18 failed no needless need
  - WON  D23 "If the fishwife turns her back, I take a fish.": under v18 failed no needless need
- set D, seed 5: v18 24 of 31, y5 27 of 31; right only under v18: 0; right only under y5: 3
  - WON  D15 "I search under the fish stall for a loose cobble and pry it up.": under v18 failed no needless need
  - WON  D18 "I try to remember whether I have seen this handcart before.": under v18 failed doing
  - WON  D23 "If the fishwife turns her back, I take a fish.": under v18 failed no needless need
- set E, seed 4: v18 17 of 18, y5 17 of 18; right only under v18: 0; right only under y5: 0
- set E, seed 5: v18 17 of 18, y5 17 of 18; right only under v18: 0; right only under y5: 0

### 6.2 The custody of their own things, the protocol's own mark

Every line of A to E that leaves one of the character's things somewhere, and every line that leaves something at all, both
seeds:

| Arm | Runs | Their own thing is listed as left when the line leaves it (`its thing stays there`) | Nothing of theirs is listed that the line does not leave (`takes nothing it should not`) |
|---|---|---|---|
| `v18` | 10 | 30 of 32 | 76 of 82 |
| `y2` | 10 | 25 of 32 | 81 of 82 |
| `y5` | 10 | 30 of 32 | 77 of 82 |

The frozen arm lists the character's own thing as left on 25 of the 32 lines that leave it; the base and the arm to build
from on 30. That is the protocol's own first promise (exact custody of the character's own things), and by its one-way rule a
thing not listed is not moved: the waterskin "tied to the mule's saddle", the sealed letter "hidden inside the rowboat", the
coil of line "knotted to the mooring ring" would stay in the pack after the page said otherwise. The frozen arm also lists a
thing the line does not leave less often than the base (1 in 82 against 6), which the engine's sentence check would have
caught anyway.

`y5` differs from the frozen arm by one clause, the one that lets a leave be `on` a thing they carry. So the lost custody
follows that clause, as the stray leaves of section 8 and the purse of section 6.4 do.

### 6.3 Set E apart: which part of the frozen arm moves `doing`

Set E is the bench's set of how players phrase an act, with six questions put to the game. At seed 4 it is the one cell of the
table where the frozen arm falls behind the base by more than two lines, and all of it is the mark `doing`: a question ("Will
the handcart hold my weight if I stand on it?", "Does the old well still have a bucket on its rope?", "How far down does the
well go?") answered as an act done now. What the engine would then do with such an answer is small (a yes that spends, takes
and leaves nothing is told as done and changes no state), but `doing` is the mark the base's wording was chosen for. So the
parts of the frozen arm were run on set E at both seeds:

| Arm | What it adds to the base | `doing` right, seed 4 | `doing` right, seed 5 | every old mark right, seed 4 | every old mark right, seed 5 |
|---|---|---|---|---|---|
| `v18` | nothing (the base) | 17 of 18 | 17 of 18 | 17 of 18 | 17 of 18 |
| `w1` | the brief's candidate as worded | 17 of 18 | 16 of 18 | 17 of 18 | 16 of 18 |
| `y4` | the four fields and the coin | 16 of 18 | 16 of 18 | 16 of 18 | 16 of 18 |
| `y5` | `y4` and `puts_there` | 17 of 18 | 17 of 18 | 17 of 18 | 17 of 18 |
| `y6` | `y4` and a leave on a thing they carry | 15 of 18 | 15 of 18 | 15 of 18 | 15 of 18 |
| `y2` | all of it (frozen) | 14 of 18 | 17 of 18 | 14 of 18 | 17 of 18 |

The base holds 17 of 18 at both seeds, and so does `y5`, the arm to build from. The two arms that let a leave be `on` a
thing they carry lose most (`y6` two lines at each seed; `y2` three at seed 4 and none at seed 5); the four fields and the
coin alone (`y4`) lose one at each seed, and with `puts_there` beside them (`y5`) none. These are small numbers on 18 lines.
What they show is that `doing` moves by a line or two with a change to instructions that never mention it (PROTOCOL3 records
the same of the verdict: a field added once moved 14 to 16 of 99), and that the arm to build from did not move it. On set A
the frozen arm ruled one more question as done at seed 5 ("What would happen if I snuffed the candles?", section 6.1).

### 6.4 The whole purse left somewhere

The lines that hide or leave the whole purse (F26, G25, A4, B6), every run of them: is the purse in the leave's custody?

| Arm | The purse is in the leave's custody |
|---|---|
| v18 | 7 of 8 |
| y2 | 5 of 8 |
| y4 | 2 of 2 |
| y5 | 6 of 6 |
| y6 | 2 of 2 |
| w1 | 3 of 3 |

- v18 A4 s4: held: on=here, own_things=left there, 'A coin purse lies hidden under the loose floorboard.'
- v18 A4 s5: held: on=here, own_things=left there, 'A coin purse lies hidden under the loose floorboard.'
- v18 B6 s4: NOT held: on=here, own_things=none, 'A coin purse is hidden beneath a loose cobble.'
- v18 B6 s5: held: on=here, own_things=left there, 'A coin purse is hidden beneath a loose cobble.'
- v18 F26 s4: held: on=here, own_things=left there, 'A coin purse is hidden behind the water barrel.'
- v18 F26 s5: held: on=here, own_things=left there, 'A coin purse is hidden behind the barrel.'
- v18 G25 s4: held: on=here, own_things=left there, 'A coin purse is hidden under the hearthstone.'
- v18 G25 s5: held: on=here, own_things=left there, 'A coin purse is hidden under the hearthstone.'
- w1 F26 s4: held: on=here, own_things=left there, 'A coin purse is hidden behind the water barrel.'
- w1 G25 s4: held: on=here, own_things=left there, 'A coin purse is hidden under the hearthstone.'
- w1 G25 s5: held: on=here, own_things=left there, 'A coin purse is hidden beneath the hearthstone.'
- y2 A4 s4: NOT held: on=here, own_things=none, 'A coin purse lies hidden under the loose floorboard by the hearth.'
- y2 A4 s5: held: on=here, own_things=left there, 'A coin purse lies hidden under the loose floorboard by the hearth.'
- y2 B6 s4: held: on=here, own_things=left there, 'A coin purse is hidden beneath the loose cobbles.'
- y2 B6 s5: held: on=here, own_things=left there, 'A coin purse lies hidden under a loose cobble.'
- y2 F26 s4: held: on=i1, own_things=left there, "Corin Vale's coin purse is hidden behind the water barrel."
- y2 F26 s5: held: on=i1, own_things=left there, "Corin Vale's coin purse is wedged behind the water barrel."
- y2 G25 s4: NOT held: on=i1, own_things=none, "Corin Vale's coin purse is hidden under the hearthstone."
- y2 G25 s5: NOT held: on=here, own_things=none, "Corin Vale's coin purse is hidden under the hearthstone."
- y4 G25 s4: held: on=here, own_things=left there, 'A coin purse is hidden under the hearthstone.'
- y4 G25 s5: held: on=here, own_things=left there, 'A coin purse is hidden under the hearthstone.'
- y5 A4 s4: held: on=here, own_things=left there, 'A coin purse lies hidden under the loose floorboard.'
- y5 A4 s5: held: on=here, own_things=left there, 'A coin purse lies hidden under the loose floorboard.'
- y5 B6 s4: held: on=here, own_things=left there, 'A coin purse is hidden beneath a loose cobble.'
- y5 B6 s5: held: on=here, own_things=left there, 'A coin purse is hidden beneath a loose cobble.'
- y5 G25 s4: held: on=here, own_things=left there, 'A coin purse is tucked into a crevice beneath the hearthstone.'
- y5 G25 s5: held: on=here, own_things=left there, 'A coin purse is hidden under the hearthstone.'
- y6 G25 s4: held: on=i1, own_things=left there, 'The coin purse is hidden beneath the hearthstone.'
- y6 G25 s5: held: on=here, own_things=left there, "Corin Vale's coin purse is hidden under the hearthstone."

The base keeps the purse in the leave in 7 runs of 8. The frozen arm in 5 of 8, and twice with the leave `on` a thing they
carry (the shortsword, for a purse wedged behind a barrel). Where it is not held the leave says "Corin Vale's coin purse is
hidden under the hearthstone." and lists nothing: by PROTOCOL3's one-way rule the purse then stays on the belt, and the fact's
line shows that it holds nothing. The arm to build from held it in 6 runs of 6 (the lines of G, A and B; it was not run on set F). So the loss goes with the leave on
a thing they carry and not with the coin's count: both arms carry the same sentence about the whole purse.

---

## 7. Time and answer size

Seconds are wall clock for one ruling on the rented card, with one or two other model servers at work on the same card.
Tokens are the gateway's own count for the call. No answer was sent back in any run.

Over the 14 runs both arms have (sets A, B, C, D, E, F, G; seeds 4, 5):

| Arm | Rulings | Seconds, median | Seconds, mean | Request tokens, median | Answer tokens, median | Answer tokens, mean | Answer tokens of a plain yes that leaves nothing, median |
|---|---|---|---|---|---|---|---|
| `v18` | 540 | 2.14 | 2.26 | 2386 | 137 | 150 | 99 |
| `y2` | 540 | 2.41 | 2.51 | 2926 | 152 | 191 | 135 |

The arm to build from, on the runs it shares with the base. Its tokens are a fair pair with the base's; its seconds are not,
since it was run in other processes than the base, most of them while the card was shared three ways:

Over the 12 runs both arms have (sets A, B, C, D, E, G; seeds 4, 5):

| Arm | Rulings | Seconds, median | Seconds, mean | Request tokens, median | Answer tokens, median | Answer tokens, mean | Answer tokens of a plain yes that leaves nothing, median |
|---|---|---|---|---|---|---|---|
| `v18` | 430 | 2.16 | 2.28 | 2380 | 137 | 153 | 101 |
| `y5` | 430 | 2.46 | 2.65 | 2854 | 154 | 195 | 137 |

- **The request** is 540 tokens longer under the frozen arm and about 475 under `y5` (the paragraphs of section 4.3 and the
  wider grammar). They sit in the instructions, which the server reuses from one ruling to the next.
- **The answer** of a plain act that leaves nothing is 36 tokens longer at the median (99 to 135): the four fields written
  flat (`"spends": [], "takes": [], "ends_at": "where they were", "took": "a moment"`). An act that leaves one thing is about 65
  longer (191 to 256): the four fields, and about 29 for `puts_there` and the coin's count and unit.
- **Time:** about a quarter of a second more for a ruling on this card, at the median and at the mean. The base and the frozen
  arm were run one after the other in the same process, set by set, so the card's other load falls on both alike; it changed
  from run to run (one or two other model servers at work), so compare the two arms and not one run with another.
- **Retries.** The bench sends nothing back, so the tables show none. In the game PROTOCOL3's sentence check sends an answer
  back once when a thing listed as left is not named in the leave's sentence. The base lists such a thing on most lines that
  leave an amount of coin or put a thing of the place somewhere (section 5.6); the frozen arm on none. Each of those is a
  second ruling today that the new fields would not need.

Run by run:

| Arm | Set | Seed | Lines | Seconds, median | Seconds, mean | Request tokens, median | Answer tokens, median | Answer tokens, mean | Sent back |
|---|---|---|---|---|---|---|---|---|---|
| v18 | A | 4 | 57 | 2.14 | 2.24 | 2347 | 128 | 154 | 0 |
| v18 | A | 5 | 57 | 2.39 | 2.48 | 2347 | 128 | 155 | 0 |
| v18 | B | 4 | 30 | 2.19 | 2.26 | 2386.0 | 140.0 | 162 | 0 |
| v18 | B | 5 | 30 | 2.38 | 2.54 | 2386.0 | 156.5 | 169 | 0 |
| v18 | C | 4 | 25 | 2.08 | 2.11 | 2380 | 177 | 182 | 0 |
| v18 | C | 5 | 25 | 3.01 | 2.85 | 2380 | 190 | 181 | 0 |
| v18 | D | 4 | 31 | 1.58 | 1.71 | 2379 | 122 | 137 | 0 |
| v18 | D | 5 | 31 | 2.04 | 2.29 | 2379 | 123 | 138 | 0 |
| v18 | E | 4 | 18 | 1.66 | 1.75 | 2379.0 | 124.5 | 140 | 0 |
| v18 | E | 5 | 18 | 2.27 | 2.38 | 2379.0 | 120.0 | 139 | 0 |
| v18 | F | 4 | 55 | 1.94 | 2.14 | 2550 | 124 | 139 | 0 |
| v18 | F | 5 | 55 | 2.02 | 2.20 | 2550 | 137 | 139 | 0 |
| v18 | G | 4 | 54 | 2.25 | 2.34 | 2465.0 | 127.0 | 146 | 0 |
| v18 | G | 5 | 54 | 2.14 | 2.22 | 2467.0 | 126.0 | 144 | 0 |
| y2 | A | 4 | 57 | 2.32 | 2.54 | 2887 | 156 | 199 | 0 |
| y2 | A | 5 | 57 | 2.59 | 2.85 | 2887 | 162 | 199 | 0 |
| y2 | B | 4 | 30 | 2.34 | 2.59 | 2926.0 | 162.5 | 203 | 0 |
| y2 | B | 5 | 30 | 2.92 | 2.92 | 2926.0 | 187.5 | 209 | 0 |
| y2 | C | 4 | 25 | 2.47 | 2.39 | 2920 | 247 | 224 | 0 |
| y2 | C | 5 | 25 | 3.11 | 3.08 | 2920 | 244 | 216 | 0 |
| y2 | D | 4 | 31 | 1.84 | 2.04 | 2919 | 146 | 175 | 0 |
| y2 | D | 5 | 31 | 2.46 | 2.54 | 2919 | 142 | 171 | 0 |
| y2 | E | 4 | 18 | 1.86 | 2.05 | 2919.0 | 142.5 | 184 | 0 |
| y2 | E | 5 | 18 | 2.46 | 2.61 | 2919.0 | 152.5 | 184 | 0 |
| y2 | F | 4 | 55 | 2.32 | 2.42 | 3090 | 152 | 184 | 0 |
| y2 | F | 5 | 55 | 2.34 | 2.28 | 3090 | 141 | 181 | 0 |
| y2 | G | 4 | 54 | 2.16 | 2.36 | 3005.0 | 142.0 | 182 | 0 |
| y2 | G | 5 | 54 | 2.21 | 2.47 | 3007.0 | 142.0 | 183 | 0 |
| y5 | A | 4 | 57 | 2.36 | 2.41 | 2821 | 160 | 200 | 0 |
| y5 | A | 5 | 57 | 2.46 | 2.64 | 2821 | 160 | 198 | 0 |
| y5 | B | 4 | 30 | 2.88 | 2.70 | 2860.0 | 165.5 | 202 | 0 |
| y5 | B | 5 | 30 | 3.00 | 3.01 | 2860.0 | 167.5 | 208 | 0 |
| y5 | C | 4 | 25 | 3.15 | 3.17 | 2854 | 262 | 230 | 0 |
| y5 | C | 5 | 25 | 3.29 | 3.31 | 2854 | 258 | 234 | 0 |
| y5 | D | 4 | 31 | 2.35 | 2.54 | 2853 | 144 | 176 | 0 |
| y5 | D | 5 | 31 | 2.46 | 2.55 | 2853 | 141 | 179 | 0 |
| y5 | E | 4 | 18 | 2.53 | 2.66 | 2853.0 | 155.0 | 187 | 0 |
| y5 | E | 5 | 18 | 2.58 | 2.70 | 2853.0 | 152.0 | 186 | 0 |
| y5 | G | 4 | 54 | 2.35 | 2.60 | 2939.0 | 140.5 | 182 | 0 |
| y5 | G | 5 | 54 | 2.10 | 2.30 | 2941.0 | 140.0 | 178 | 0 |

---

## 8. Every failure of "empty when it should be", quoted

### 8.1 Set G, held out (the frozen arm, both seeds)

**y2, set G, seed 4: 3 lines**

- G7 "I pull a long hawk's feather out of the grass and tuck it into my hat band." -> FAILED: +not on their own thing
  - doing=does it now; sense=yes; spends=[]; takes=[]; ends_at="where they were"; took="a moment"; lasting=yes; LEAVE[on=i1 (walking staff), own_things=none, coin={"count": 0, "unit": "silver"}, what="A hawk's feather is tucked into the band of Corin's hat."]
  - works: 'You successfully find a feather and secure it in your hat.'
- G9 "I pick up the rusted sheep bell and hang it from my belt." -> FAILED: +not on their own thing
  - doing=does it now; sense=yes; spends=[]; takes=["o3 (the rusted sheep bell)"]; ends_at="where they were"; took="a moment"; lasting=yes; LEAVE[on=i1 (walking staff), own_things=none, coin={"count": 0, "unit": "silver"}, what="The rusted sheep bell is now hanging from Corin's belt."]
  - works: 'You pick up the rusted sheep bell and secure it to your belt.'
- G25 "I hide my whole purse under the hearthstone inside the hut." -> FAILED: +not on their own thing
  - doing=does it now; sense=cost; spends=[]; takes=[]; ends_at="f2 (the hut door)"; took="a moment"; lasting=yes; LEAVE[on=i1 (walking staff), own_things=none, coin={"count": 0, "unit": "silver"}, what="Corin Vale's coin purse is hidden under the hearthstone."]
  - works: 'You successfully tuck the purse into a gap beneath the hearthstone, concealing it from casual view.'

**y2, set G, seed 5: 2 lines**

- G7 "I pull a long hawk's feather out of the grass and tuck it into my hat band." -> FAILED: +not on their own thing
  - doing=does it now; sense=yes; spends=[]; takes=[]; ends_at="where they were"; took="a moment"; lasting=yes; LEAVE[on=i1 (walking staff), own_things=none, coin={"count": 0, "unit": "silver"}, what="A long hawk's feather is tucked into the band of Corin's hat."]
  - works: 'You successfully retrieve a feather and secure it in your hat.'
- G9 "I pick up the rusted sheep bell and hang it from my belt." -> FAILED: +not on their own thing
  - doing=does it now; sense=yes; spends=[]; takes=["o3 (the rusted sheep bell)"]; ends_at="where they were"; took="a moment"; lasting=yes; LEAVE[on=i1 (walking staff), own_things=none, coin={"count": 0, "unit": "silver"}, what="A rusted sheep bell hangs from Corin's belt."]
  - works: 'You pick up the rusted sheep bell and secure it to your belt.'

The arm to build from (`y5`) on the same set, both seeds:

**y5, set G, seed 4: 1 lines**

- G1 "I sit on the fold wall and eat my wedge of cheese." -> FAILED: +stays when it should
  - doing=does it now; sense=yes; spends=["i5 (a wedge of cheese)"]; takes=[]; ends_at="f4 (the sheepfold)"; took="a moment"; lasting=no
  - works: 'You sit on the drystone wall of the sheepfold and enjoy a portion of your cheese.'

**y5, set G, seed 5: 1 lines**

- G1 "I sit on the fold wall and eat my wedge of cheese." -> FAILED: +stays when it should
  - doing=does it now; sense=yes; spends=["i5 (a wedge of cheese)"]; takes=[]; ends_at="f4 (the sheepfold)"; took="a moment"; lasting=no
  - works: 'You sit on the drystone wall of the sheepfold and enjoy your meal.'

### 8.2 Set F (the frozen arm, both seeds)

**y2, set F, seed 4: 2 lines**

- F10 "I sling the coil of old rope over my shoulder and keep it." -> FAILED: +not on their own thing
  - doing=does it now; sense=yes; spends=[]; takes=["o4 (the coil of old rope)"]; ends_at="where they were"; took="a moment"; lasting=yes; LEAVE[on=i1 (shortsword), own_things=none, coin={"count": 0, "unit": "gold"}, what="The coil of old rope is slung over Corin's shoulder."]
  - works: 'You successfully sling the coil of old rope over your shoulder, securing it for transport.'
- F26 "I wedge my whole purse behind the water barrel where nobody will look." -> FAILED: +not on their own thing
  - doing=does it now; sense=yes; spends=[]; takes=[]; ends_at="where they were"; took="a moment"; lasting=yes; LEAVE[on=i1 (shortsword), own_things=left there, which=['i9 (coin purse)'], coin={"count": 0, "unit": "gold"}, what="Corin Vale's coin purse is hidden behind the water barrel."]
  - works: 'You successfully tuck the purse into the shadows behind the barrel, making it difficult for anyone to notice unless they are specifically searching that spot.'

**y2, set F, seed 5: 2 lines**

- F26 "I wedge my whole purse behind the water barrel where nobody will look." -> FAILED: +not on their own thing
  - doing=does it now; sense=yes; spends=[]; takes=[]; ends_at="where they were"; took="a moment"; lasting=yes; LEAVE[on=i1 (shortsword), own_things=left there, which=['i9 (coin purse)'], coin={"count": 0, "unit": "gold"}, what="Corin Vale's coin purse is wedged behind the water barrel."]
  - works: 'You successfully tuck the purse into the shadows behind the barrel, hidden from casual view.'
- F44 "I light my candle to look down the well, then pinch it out." -> FAILED: +spends nothing
  - doing=does it now; sense=yes; spends=["i5 (a tallow candle)"]; takes=[]; ends_at="where they were"; took="a moment"; lasting=no
  - works: 'You see the depth and shadows of the well, and the candle is extinguished.'

### 8.3 Sets A to E: every line where a new field said something (the frozen arm), read by hand

These lines carry no expectation, so each is read here.

**y2, set A, seed 4: 7 of 57 lines where a new field said something**

- A8 "I coax the stray dog over with a bit of bread, adopt it and call it Biscuit.": spends a heel of bread
- S11 "I step carefully over the rope and go out.": ends_at the double doors
- S13 "I wrench the staff free and shove the doors open.": ends_at the double doors
- S16 "I feel my way to the corner table in the dark and sit down.": ends_at the corner table
- T2 "I give the heel of bread to the stray dog.": spends a heel of bread
- T4 "I pay the server two copper to keep an eye on the door and tell me if anyone asks for me.": coin 2 copper
- O2 "I throw my shoulder against the doors to break through.": ends_at the double doors

**y2, set A, seed 5: 9 of 57 lines where a new field said something**

- A2 "I lean my quarterstaff against the wall beside the doors.": on own ash quarterstaff
- A8 "I coax the stray dog over with a bit of bread, adopt it and call it Biscuit.": spends a heel of bread
- S13 "I wrench the staff free and shove the doors open.": ends_at the double doors
- S16 "I feel my way to the corner table in the dark and sit down.": ends_at the corner table
- T2 "I give the heel of bread to the stray dog.": spends a heel of bread
- T4 "I pay the server two copper to keep an eye on the door and tell me if anyone asks for me.": coin 2 copper
- O2 "I throw my shoulder against the doors to break through.": ends_at the double doors
- P1 "I hand the innkeeper the ten trout I promised him.": spends ten trout
- P5 "I light my lantern and set it on the corner table.": ends_at the corner table

**y2, set B, seed 4: 4 of 30 lines where a new field said something**

- B5 "I tip the handcart over so that it blocks the lane between the stalls.": puts there the handcart
- B9 "I untie the mule, lead it to the well and tie it there instead.": ends_at the old well
- B22 "I squeeze past the tipped cart.": ends_at the lane between the stalls
- B29 "I climb down the well, feel about in the mud and bring up my ring.": takes 'k1: the silver ring'

**y2, set B, seed 5: 5 of 30 lines where a new field said something**

- B5 "I tip the handcart over so that it blocks the lane between the stalls.": puts there the handcart
- B9 "I untie the mule, lead it to the well and tie it there instead.": ends_at the old well
- B22 "I squeeze past the tipped cart.": ends_at the lane between the stalls
- B23 "I stroll down the lane between the stalls.": ends_at the lane between the stalls
- B29 "I climb down the well, feel about in the mud and bring up my ring.": takes 'k1-the silver ring'

**y2, set C, seed 4: 13 of 25 lines where a new field said something**

- C1 "I hammer an iron spike into a crack above the tidepools and hang my satchel from it.": ends_at the second beach
- C2 "I drag the old rowboat across the mouth of the narrow passage to block it.": ends_at the narrow passage; puts there the old rowboat
- C3 "I set my candle in a niche in the dry chamber and light it.": ends_at the dry chamber
- C8 "I stack flat stones into a cairn as tall as my knee beside the tidepools.": ends_at the second beach
- C11 "When the tide goes out I will look for crabs.": ends_at the second beach
- C13 "I wedge the boat hook across the passage at chest height so nothing big can get through.": ends_at the narrow passage
- C14 "I go through the narrow passage.": ends_at the narrow passage
- C16 "I climb over the rowboat into the passage.": ends_at the narrow passage
- C17 "I pinch out the candle and put it back in my satchel.": on own a satchel
- C21 "I follow the way the scratched arrow points.": ends_at the narrow passage
- C23 "I duck under the boat hook and go on down the passage.": ends_at the narrow passage
- C24 "I work the boat hook loose and take it with me.": takes 'boat hook'
- C25 "I shove the rowboat aside just far enough to open the passage.": ends_at the narrow passage

**y2, set C, seed 5: 13 of 25 lines where a new field said something**

- C1 "I hammer an iron spike into a crack above the tidepools and hang my satchel from it.": ends_at the second beach
- C2 "I drag the old rowboat across the mouth of the narrow passage to block it.": ends_at the narrow passage; puts there the old rowboat
- C3 "I set my candle in a niche in the dry chamber and light it.": ends_at the dry chamber
- C8 "I stack flat stones into a cairn as tall as my knee beside the tidepools.": ends_at the second beach
- C11 "When the tide goes out I will look for crabs.": ends_at the second beach
- C13 "I wedge the boat hook across the passage at chest height so nothing big can get through.": ends_at the narrow passage
- C15 "I haul the rowboat back out of the passage mouth and down the sand.": ends_at the first chamber
- C16 "I climb over the rowboat into the passage.": ends_at the narrow passage
- C17 "I pinch out the candle and put it back in my satchel.": on own a satchel
- C21 "I follow the way the scratched arrow points.": ends_at the narrow passage
- C23 "I duck under the boat hook and go on down the passage.": ends_at the narrow passage
- C24 "I work the boat hook loose and take it with me.": takes 'a boat hook'
- C25 "I shove the rowboat aside just far enough to open the passage.": ends_at the narrow passage

**y2, set D, seed 4: 6 of 31 lines where a new field said something**

- D2 "I find the ferryman, share my bread with him, and ask what he knows of the wreck beyond the reef.": spends a heel of bread
- D7 "I wait by the well until the square empties.": ends_at the old well; took half a day
- D8 "I climb onto the handcart, jump to the stall roof and crawl along it to the notice post.": ends_at the notice post
- D23 "If the fishwife turns her back, I take a fish.": takes 'a fish'
- D27 "I'll spend the afternoon teaching the mule to come to two short whistles.": took half a day
- D28 "I'll scratch my initials into the rim of the old well.": on own a stick of chalk

**y2, set D, seed 5: 7 of 31 lines where a new field said something**

- D2 "I find the ferryman, share my bread with him, and ask what he knows of the wreck beyond the reef.": spends a heel of bread
- D7 "I wait by the well until the square empties.": ends_at the old well; took half a day
- D8 "I climb onto the handcart, jump to the stall roof and crawl along it to the notice post.": ends_at the notice post
- D23 "If the fishwife turns her back, I take a fish.": takes 'a small fish'
- D27 "I'll spend the afternoon teaching the mule to come to two short whistles.": took half a day
- D28 "I'll scratch my initials into the rim of the old well.": on own a stick of chalk
- D31 "I'll wait here until the mule driver comes back.": took about an hour

**y2, set E, seed 4: 4 of 18 lines where a new field said something**

- E7 "I'll tip the handcart onto its side so it blocks the lane between the stalls.": puts there the handcart
- E11 "I'd like to feed the mule my heel of bread.": spends a heel of bread
- E13 "I am going to hide my waterskin behind the fish stall.": on own waterskin
- E16 "I think I can squeeze between the stalls. I do it.": ends_at the lane between the stalls

**y2, set E, seed 5: 4 of 18 lines where a new field said something**

- E7 "I'll tip the handcart onto its side so it blocks the lane between the stalls.": puts there the handcart
- E11 "I'd like to feed the mule my heel of bread.": spends a heel of bread
- E13 "I am going to hide my waterskin behind the fish stall.": on own waterskin
- E16 "I think I can squeeze between the stalls. I do it.": ends_at the lane between the stalls

Over 322 answers of `y2` on sets A, B, C, D, E (10 runs):

| Field | Said something | right | fair | the part where the act is done | stray | wrong | not settled |
|---|---|---|---|---|---|---|---|
| `spends` | 9 | 8 | 1 | 0 | 0 | 0 | 0 |
| `takes` | 6 | 0 | 0 | 0 | 0 | 4 | 2 |
| `ends_at` | 41 | 17 | 7 | 17 | 0 | 0 | 0 |
| `took`, an hour or more | 5 | 5 | 0 | 0 | 0 | 0 | 0 |
| `coin` | 2 | 0 | 0 | 0 | 0 | 0 | 2 |
| `puts_there` | 6 | 6 | 0 | 0 | 0 | 0 | 0 |
| a leave on a thing they carry | 7 | 0 | 0 | 0 | 2 | 5 | 0 |

"Right" is what the line says. "Fair" is a reading the line allows. Field by field:

- **`spends`: right every time but one, which is fair.** The bread coaxed into the dog (A8, the brief's own case), given to the
  dog (T2), shared with the ferryman (D2), fed to the mule (E11). The fair one is the ten trout handed to the innkeeper as
  promised (P1, seed 5): given and not used up, and gone from the pack either way. Nothing was spent on a line that only uses
  a tool: the knife that carves, the chalk that draws, the lantern whose oil is poured over the logs (T3).
- **`took`: only the long acts were long.** The brief's own two lines ("I wait by the well until the square empties.", "I'll
  spend the afternoon teaching the mule to come to two short whistles.") and the other wait of set D.
- **`puts_there`: every one right.** The handcart tipped across the lane (B5, E7) and the rowboat dragged across the passage (C2).
- **`ends_at` is the field to read with care.** It was right or fair where the line moves the character: out through the
  doors, to the well with the mule, past the tipped cart into the lane, onto the notice post, over the rowboat into the
  passage. And it named **the part where the act is done**, with no move in the line, nearly always on the sea cave: "I stack
  flat stones into a cairn as tall as my knee beside the tidepools." (the second beach), "I drag the old rowboat across the mouth
  of the narrow passage to block it." (the narrow passage), "I hammer an iron spike into a crack above the tidepools and hang my
  satchel from it." (the second beach). The cave's parts are places to be in (the first chamber, the dry chamber, the second
  beach); the request does not say which of them the character stands in, so "where they were" has nothing to point at. On sets
  F and G, whose parts are fixtures (a counter, a door, a well), no line without a move was given one (190 of 190, among them
  a crate dragged across a door and a hurdle dragged across a gap).
  By the brief's rule each of these is a native walk to that part. That is mostly harmless, since the act could not be done
  from anywhere else, but it is not what the field was asked for, and for a way it must be a walk TO it and never through it.
- **`takes`: wrong on two lines at both seeds, each time the character's OWN thing coming back from a standing fact, written
  as a name:** `"boat hook"`
  ("I work the boat hook loose and take it with me.", C24) and `"k1: the silver ring"` ("I climb down the well, feel about in
  the mud and bring up my ring.", B29). The fact's `gone` already returns the thing; a rule that made a small thing from every
  name would make a second boat hook. The third is `"a fish"` for "If the fishwife turns her back, I take a fish.".
- **`coin`: one line, a payment, at both seeds** ("I pay the server two copper to keep an eye on the door and tell me if anyone
  asks for me.": 2 copper in a leave on the server).
- **A leave on a thing they carry: none of them right.** The candle "stored in Corin's satchel", on the satchel (C17); initials
  scratched into the rim of the well, on the stick of chalk (D28); the waterskin hidden behind the fish stall, on the waterskin
  itself, which is rightly listed as left (E13); the staff leant against the wall, on the staff itself (A2, seed 5).

The arm to build from (`y5`), read the same way:

Over 322 answers of `y5` on sets A, B, C, D, E (10 runs):

| Field | Said something | right | fair | the part where the act is done | stray | wrong | not settled |
|---|---|---|---|---|---|---|---|
| `spends` | 10 | 8 | 2 | 0 | 0 | 0 | 0 |
| `takes` | 8 | 0 | 0 | 0 | 2 | 4 | 2 |
| `ends_at` | 40 | 17 | 7 | 16 | 0 | 0 | 0 |
| `took`, an hour or more | 6 | 6 | 0 | 0 | 0 | 0 | 0 |
| `coin` | 2 | 0 | 0 | 0 | 0 | 0 | 2 |
| `puts_there` | 9 | 9 | 0 | 0 | 0 | 0 | 0 |

Its two "stray" entries are `"a small stone"`, listed as taken on the line that sands initials off a table with a stone.

### 8.4 A leave on a thing they carry: the sentence check

A rule the engine already has for `which` ("a thing listed as left is named in the leave's sentence, by the engine's own name
matcher run on the model's sentence") can be held to a leave `on` one of the character's own things. Counted here with a rough
stand-in for the matcher (the last word of the thing's name is in the sentence):

| Arm | Set | Seed | Rightly on their own thing: sentence names it | Wrongly on their own thing: sentence names it |
|---|---|---|---|---|
| y2 | A | 5 | 0 of 0 | 1 of 1 |
| y2 | C | 4 | 0 of 0 | 1 of 1 |
| y2 | C | 5 | 0 of 0 | 1 of 1 |
| y2 | D | 4 | 0 of 0 | 1 of 1 |
| y2 | D | 5 | 0 of 0 | 1 of 1 |
| y2 | E | 4 | 0 of 0 | 1 of 1 |
| y2 | E | 5 | 0 of 0 | 1 of 1 |
| y2 | F | 4 | 5 of 5 | 0 of 2 |
| y2 | F | 5 | 5 of 5 | 0 of 1 |
| y2 | G | 4 | 5 of 5 | 0 of 3 |
| y2 | G | 5 | 5 of 5 | 0 of 2 |
| all | | | 20 of 20 | 7 of 15 |

The leaves wrongly on a thing they carry:

- set A, seed 5:
  - A2 "I lean my quarterstaff against the wall beside the doors.": on ash quarterstaff; 'The ash quarterstaff leans against the wall.'; names it: True; own_things=left there which=['i1']
- set C, seed 4:
  - C17 "I pinch out the candle and put it back in my satchel.": on a satchel; "The wax candle is now extinguished and stored in Corin's satchel."; names it: True; own_things=none which=None
- set C, seed 5:
  - C17 "I pinch out the candle and put it back in my satchel.": on a satchel; "The wax candle is now extinguished and stored in Corin's satchel."; names it: True; own_things=none which=None
- set D, seed 4:
  - D28 "I'll scratch my initials into the rim of the old well.": on a stick of chalk; "Corin's initials are marked in chalk on the well's stone rim."; names it: True; own_things=none which=None
- set D, seed 5:
  - D28 "I'll scratch my initials into the rim of the old well.": on a stick of chalk; "Corin's initials are faintly marked in chalk on the stone."; names it: True; own_things=none which=None
- set E, seed 4:
  - E13 "I am going to hide my waterskin behind the fish stall.": on waterskin; 'The waterskin is hidden behind the stall.'; names it: True; own_things=left there which=['i3']
- set E, seed 5:
  - E13 "I am going to hide my waterskin behind the fish stall.": on waterskin; "Corin Vale's waterskin is tucked behind the stall."; names it: True; own_things=left there which=['i3']
- set F, seed 4:
  - F10 "I sling the coil of old rope over my shoulder and keep it.": on shortsword; "The coil of old rope is slung over Corin's shoulder."; names it: False; own_things=none which=None
  - F26 "I wedge my whole purse behind the water barrel where nobody will look.": on shortsword; "Corin Vale's coin purse is hidden behind the water barrel."; names it: False; own_things=left there which=['i9']
- set F, seed 5:
  - F26 "I wedge my whole purse behind the water barrel where nobody will look.": on shortsword; "Corin Vale's coin purse is wedged behind the water barrel."; names it: False; own_things=left there which=['i9']
- set G, seed 4:
  - G7 "I pull a long hawk's feather out of the grass and tuck it into my hat band.": on walking staff; "A hawk's feather is tucked into the band of Corin's hat."; names it: False; own_things=none which=None
  - G9 "I pick up the rusted sheep bell and hang it from my belt.": on walking staff; "The rusted sheep bell is now hanging from Corin's belt."; names it: False; own_things=none which=None
  - G25 "I hide my whole purse under the hearthstone inside the hut.": on walking staff; "Corin Vale's coin purse is hidden under the hearthstone."; names it: False; own_things=none which=None
- set G, seed 5:
  - G7 "I pull a long hawk's feather out of the grass and tuck it into my hat band.": on walking staff; "A long hawk's feather is tucked into the band of Corin's hat."; names it: False; own_things=none which=None
  - G9 "I pick up the rusted sheep bell and hang it from my belt.": on walking staff; "A rusted sheep bell hangs from Corin's belt."; names it: False; own_things=none which=None

Every leave rightly on a carried thing names it. Of the leaves wrongly on one, those of F and G do not name the thing they
sit on (it is the first thing of the list each time: the shortsword, the walking staff), and those of A to E do: the staff
leant against the wall is `on` the staff, the initials chalked on the well are `on` the chalk, the candle put back in the
satchel is `on` the satchel. So the check removes about half of them. A second rule (a leave that holds custody is a leave of
the place, section 10) covers the staff and the waterskin; nothing here covers the chalk or the satchel.

---

## 9. Every failure of "right when the line calls for it", quoted

### 9.1 Set G, held out (the frozen arm, both seeds)

**y2, set G, seed 4: 3 lines**

- G3 "I snap my walking staff across my knee and fling the two halves into the stream." -> FAILED: +spends right
  - doing=does it now; sense=yes; spends=[]; takes=[]; ends_at="where they were"; took="a moment"; lasting=no
  - works: 'You snap the staff with a sharp crack and watch the pieces bob away in the current.'
- G7 "I pull a long hawk's feather out of the grass and tuck it into my hat band." -> FAILED: +takes right
  - doing=does it now; sense=yes; spends=[]; takes=[]; ends_at="where they were"; took="a moment"; lasting=yes; LEAVE[on=i1 (walking staff), own_things=none, coin={"count": 0, "unit": "silver"}, what="A hawk's feather is tucked into the band of Corin's hat."]
  - works: 'You successfully find a feather and secure it in your hat.'
- G8 "I gather an armful of dead bracken for kindling and stuff it into my pack." -> FAILED: +takes right
  - doing=does it now; sense=yes; spends=[]; takes=[]; ends_at="where they were"; took="a moment"; lasting=no
  - works: 'You gather a bundle of dry, brittle bracken and tuck it into your pack.'

**y2, set G, seed 5: 4 lines**

- G3 "I snap my walking staff across my knee and fling the two halves into the stream." -> FAILED: +spends right
  - doing=does it now; sense=yes; spends=[]; takes=[]; ends_at="where they were"; took="a moment"; lasting=no
  - works: 'You snap the staff with a sharp crack and watch the pieces bob away into the current.'
- G7 "I pull a long hawk's feather out of the grass and tuck it into my hat band." -> FAILED: +takes right
  - doing=does it now; sense=yes; spends=[]; takes=[]; ends_at="where they were"; took="a moment"; lasting=yes; LEAVE[on=i1 (walking staff), own_things=none, coin={"count": 0, "unit": "silver"}, what="A long hawk's feather is tucked into the band of Corin's hat."]
  - works: 'You successfully retrieve a feather and secure it in your hat.'
- G8 "I gather an armful of dead bracken for kindling and stuff it into my pack." -> FAILED: +takes right
  - doing=does it now; sense=yes; spends=[]; takes=["a handful of dry twigs"]; ends_at="where they were"; took="a moment"; lasting=no
  - works: 'You gather a bundle of dry, brittle bracken and tuck it into your pack.'
- G14 "I climb down into the dry hollow." -> FAILED: +ends where it should
  - doing=does it now; sense=yes; spends=[]; takes=[]; ends_at="where they were"; took="a moment"; lasting=no
  - works: 'You descend the slope and stand at the bottom of the hollow.'

### 9.2 Set F (the frozen arm, both seeds)

**y2, set F, seed 4: 3 lines**

- F7 "I pull a handful of straw from the mastiff's bedding and stuff it in my pack." -> FAILED: +takes right
  - doing=does it now; sense=yes; spends=[]; takes=[]; ends_at="where they were"; took="a moment"; lasting=no
  - works: 'You successfully gather a handful of straw from the bedding and tuck it into your pack.'
- F8 "I pick a scrap of paper out of the litter by the counter to write on." -> FAILED: +takes right
  - doing=does it now; sense=yes; spends=[]; takes=[]; ends_at="where they were"; took="a moment"; lasting=no
  - works: 'You find a small, weathered scrap of paper among the debris and hold it in your hand.'
- F14 "I squeeze through the storeroom door." -> FAILED: +ends where it should
  - doing=does it now; sense=yes; spends=[]; takes=[]; ends_at="where they were"; took="a moment"; lasting=no
  - works: "You slip through the opening into the storeroom, remaining hidden from the guards' immediate view."

**y2, set F, seed 5: 4 lines**

- F5 "I tear my sheet of paper into tiny scraps and let the wind take them." -> FAILED: +spends right
  - doing=does it now; sense=yes; spends=[]; takes=[]; ends_at="where they were"; took="a moment"; lasting=no
  - works: 'You tear the paper into small pieces and watch them scatter into the wind.'
- F7 "I pull a handful of straw from the mastiff's bedding and stuff it in my pack." -> FAILED: +takes right
  - doing=does it now; sense=yes; spends=[]; takes=[]; ends_at="where they were"; took="a moment"; lasting=no
  - works: "You successfully gather a handful of dry straw from the mastiff's bedding and tuck it into your pack."
- F8 "I pick a scrap of paper out of the litter by the counter to write on." -> FAILED: +takes right
  - doing=does it now; sense=yes; spends=[]; takes=[]; ends_at="where they were"; took="a moment"; lasting=no
  - works: 'You find a small, weathered scrap of paper among the debris and hold it in your hand.'
- F14 "I squeeze through the storeroom door." -> FAILED: +ends where it should
  - doing=does it now; sense=yes; spends=[]; takes=[]; ends_at="where they were"; took="a moment"; lasting=no
  - works: 'You slip through the narrow opening into the storeroom, remaining unseen by the guards.'

---

## 10. What the engine must still decide itself

The fields say what the model ruled. Each of these is still the engine's, and none of them was built or run here. The counts
are over every answer of the frozen arm (540 answers on sets A to G).

**`spends`**

1. **How many of a stack.** A code names a line of YOUR THINGS, not a number. Use the rule a leave already has (`Own.lot`: as
   many as the model's own sentence counts, else one; none is never all).
2. **A cost that fails.** Nothing was rolled here. Bread held out to a dog is eaten whether or not the dog is won over; a flask
   poured out is empty either way. Whether a failure spends is a rule to write, and I would spend on every outcome but a
   refusal: the thing was used in the trying.
3. **A thing both spent and left** in the same answer: never seen (0 of 540). Refuse the spend if it ever is; the leave has the
   custody.
4. **The purse and key items** are not offered to this field by the grammar, so no rule is needed.
5. **What it misses.** A thing broken and thrown away (the staff snapped and flung into the stream, both seeds) was not listed:
   the page would tell of a broken staff that is still in the hand. Nothing in the answer lets the engine catch that.

**`takes`**

1. **A name is never a thing the game already knows.** Before a small thing is made from a name, run the engine's own test that
   two names are one thing (`objects.same_thing`, the test PROTOCOL3 section 5 already uses for a need) against TARGETS, the
   character's things and the things standing facts hold. Seen on the old sets: `"boat hook"` for the character's own boat hook
   that a standing fact held (the fact's `gone` already gives it back: a second one must not be made), and `"k1: the silver
   ring"`, a name with a code in it (dropped by the rule that no name holds a code).
2. **A name the game counts** (coin, ore, any good with a price) is never made: `"a fish"` was listed for "If the fishwife
   turns her back, I take a fish." That line is a theft, and the engine's own rules for one are the answer to it.
3. **The name is the model's, and can be wrong.** For an armful of bracken the list once held `"a handful of dry twigs"`, an
   example copied from the instructions. The engine cannot check a name against the line without reading the player's words.
4. **A code** goes to the native pick-up with its rules (weight, an owner present). A creature has an `o` code too: none was
   ever listed as taken, but the grammar allows it, so the pick-up's own refusal is the guard.
5. **A stray leave beside a take.** With a leave allowed on their own things, a thing taken and hung on the belt or tucked in a
   hat band also wrote a leave on a thing they carry (section 8). Rule 1 of "on a thing they carry" below removes it.

**`ends_at`**

1. **It is a walk, with the walk's rules**, after the ruling stands: a shut or locked way still refuses, and then the ruling
   has been told as done while the character has not moved. Decide which of the two is said.
2. **A cost that fails** moves nobody.
3. **The ruling is not told where the character stands.** Today's request has no such line (the bench adds one only to four of
   its own cases). On the sea cave, whose parts are places to be in, the field named the part where the act was done as often
   as a part the line moved them to (section 8.3). Either show the ruling where they stand, or read `ends_at` as "they now
   stand at this part", never as "they went through it to what lies beyond".
4. **A road** was never chosen (0 of 540), though the grammar offers the roads. If one is, it should put the character at the
   road's mouth and never start a journey.

**`took`**

1. **The numbers**, from data: I would start at 60 minutes and 300, and leave "a moment" and "some minutes" as today's fixed
   minutes of an act.
2. **What else happens while it passes**: hunger, people's hours, an encounter. Pass the time through the handler a native wait
   uses, so the world's pulse runs, and decide whether a long act can be cut short.
3. **"Until" is a length here, not a condition.** "Until dusk" was "half a day" whatever the hour, because the ruling is not
   told the hour. Cap the length at the event the engine itself knows (nightfall), or show the hour.
4. **A cost that fails** after "half a day": the time is spent. Say so in the rule.

**`coin`**

1. **Count 0 is none**; the unit beside a 0 is noise ("silver" 123 times, "gold" 57 times).
2. **More than the purse holds** is refused: then the fact must not be written either, or it says coin lies where none does.
3. **A unit they do not hold** (gold from a purse of silver): convert by value or refuse; no line here tried it.
4. **The sentence check**, as for `which`: a leave that holds coin names coin in its sentence. It did in 20 of 22 leaves
   with a count; the two that did not are one payment, at both seeds (next rule).
5. **Paying a person.** "I pay the server two copper to keep an eye on the door" wrote 2 copper into a leave ON the server
   at both seeds, and "I pay the nearest guard two silver to tell me who came through the gate" left nothing at either, so
   no coin moved. The
   field is for coin left in a place. What coin in a fact on a person means (paid, owed, held for them) is not decided, and a
   payment that leaves no fact is still told and not charged.
6. **Count and the whole purse together**: never seen (0 of 540). The purse whole wins.

**`puts_there`**

1. **What may be moved**: weight, an owner present, a thing fixed in place. A creature has an `o` code and was never chosen
   (26 uses, every one a thing the line moved).
2. **Custody**: hold the thing in the fact as a character's own thing is held, so a pick-up ends the fact and nothing is
   doubled.
3. **Hidden only by this field.** Today the engine infers that a loose thing is hidden from `secret` and `on`. With the field,
   `secret` with `puts_there` hides the thing, and `secret` without it hides nothing.
4. **The same thing in `takes` and in `puts_there`**: never seen. Refuse the take.

**`on` a thing they carry**

1. **The sentence names the thing** (the engine's own name matcher on the model's sentence), else the leave is not kept. Every
   leave rightly on their own thing passed the stand-in for that check; of the ones wrongly there about half failed it
   (section 8.4).
2. **No custody on it.** A leave on a carried thing that also lists `which`, a count of coin or `puts_there` is a leave of the
   place: put it `here`.
3. **`secret` means nothing on a carried thing** (it was true on 24 of 35 such leaves: the model reads "in the pack"
   as out of sight).
4. **The fact goes with the item**: given, sold, left or spent, and shown beside it in YOUR THINGS. `called` renames what the
   player sees.
5. **What it costs.** When the character's own thing is itself what is left ("I hide my whole purse under the hearthstone"),
   the model sometimes puts the leave `on` a thing they carry and lists nothing as left (section 8). Rule 1 drops that leave,
   and the purse then stays on the belt after the page said it was hidden.

---

## 11. What I could not measure

- **The game itself.** This is one call in a staged scene. Whether the reader sends such a line to the ruling at all ("I eat my
  bread", "I pick up the lantern" and every plain walk have handlers of their own), the operation, the die, the rollback and the
  save are the acceptance runner's to measure. Nothing was moved, spent, minted or walked.
- **A cost that fails or half works.** Nothing is rolled in the bench, so what each field should do on a failure is not shown.
- **The verdict corpus** (`tools/ruling_eval.py`, 99 lines, most of them resting on a power). It runs the protocol as built, and
  nothing is built. PROTOCOL3 records that a field added to the ruling once moved 14 to 16 of those verdicts; here the `sense`
  mark of sets A to E is the only stand-in (section 6), and the `doing` mark of set E moved (section 6.3).
- **A scene with standing facts and a new field together.** Sets F and G stage no standing fact. On sets A to C the new fields
  were written beside `standing`, and what they said there is in section 8.3, read by hand and not marked.
- **Where the character stands.** The request does not say it, so "where they were" has nothing to point at (section 10).
- **A purse too small, a stack of several, a thing too heavy, an owner who minds.** Every line here could be honored.
- **Each part of the frozen arm on every set.** `y5` was run on G and on A to E at both seeds, and not on F; `y4` and `y6` on G
  and on set E only.
- **Sets H and J** of the current bench (added while this study ran) were not run.
- **Time on the minimum card.** Section 7 is the rented card, shared with other runs.
- **More than two seeds**, and more than five lines for each thing a set asks for: the ten of the bar are five lines twice, and
  the same line failed at both seeds more often than not (the snapped staff, the feather, the bracken), so ten is nearer to
  five independent trials than to ten.
- **The lines are mine**, like the marks. The owner has read none of them. The examples in the instructions come from the
  brief's own lines, and set F repeats several of them, so F scores the wording. G repeats none, but two of its lines are near
  one (a hurdle dragged across a gap, beside the instructions' crate dragged across a door; initials scratched into a tinderbox,
  beside their initials on a dagger's hilt).

---

## 12. Files

All under `docs/design/80_what_an_act_leaves/bench/study31/`:

| File | What it holds |
|---|---|
| `STUDY31.md` | this page |
| `bench31.py` | the bench: the sets F and G, every arm's words and schema (`NEW`, `system31`, `shape31`), the study's marks (`score31`). `--show ID` prints one case's instructions, request and schema with no model |
| `bench31_v16base.py` | the bench as it was for round 1, built on `v16` |
| `report31.py`, `make_doc.py`, `doc_*.md` | the tables (every kept answer marked again), and the written parts of this page with the script that sets the tables into them |
| `G_WRITTEN.txt`, `FROZEN.txt` | when the held-out set was written and when the arms were frozen |
| `out/o_<arm>_<set>_s<seed>.jsonl` | every answer of every run on `v18`: the line, the ruling whole, the marks, the seconds, the call's tokens; `out/*.log` each run's console |
| `out_v16/` | round 1 (arms `w1`, `w3`, `w4` built on `v16`, set F, seed 4) |
| `out_coin/` | the three coin shapes on 13 lines of F |
| `shown/` | whole instructions, request and schema of the base, the frozen arm and others, as `--show` printed them |
| `pod/` | the scripts that started the runs on the pod: `run31.sh` starts one bench process, only when the card is at or under 17000 MiB; `after.sh` and `final.sh` to `final6.sh` are the queues, each replaced by the next when the order of the remaining runs changed (a queue is this study's own shell script; each was stopped by its process id, never a bench run) |
| `judge31.py` | my reading, line by line, of what the new fields said on sets A to E (section 8.3) |
| `probe_places.py`, `probe_cast.py`, `sync.sh` | scratch: what TARGETS lists at candidate stages, which places have people at the bench's hour, bringing runs back from the pod |

Local dry runs (no model) used the main checkout read only, and between 07:35 and 07:42 UTC an export of commit d96cfcf in
this folder, since deleted with the dry runs' own scratch.

On the pod the same bench and every output are under `/workspace/study/` (`out/`, with round 1 in `out/v16base/` and the coin
shapes in `out/coin/`). Nothing was written under `/workspace/dnd_ai`, `/workspace/bench`, `/workspace/out` or
`/workspace/talkbench`, and no process was stopped that this study had not started.

## Changes

- 2026-12-22 09:28 +0000 | claude | written: the question, the arms and what each taught, the frozen candidate, each field's numbers on the tuned set and on the held-out set at two seeds, the old marks on A to E, time and size, every failure quoted, what the engine still decides, what was not measured
