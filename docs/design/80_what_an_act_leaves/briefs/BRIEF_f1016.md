# Brief: f1016, what else an act comes to (six closed fields beside what it leaves)

You build ONE feature in YOUR OWN WORKTREE, in TWO PARTS, following the `feature` skill; after PART 1 you stop with the work
UNCOMMITTED and report, and go on to PART 2 only when the main session says so. FIRST: your worktree was probably cut from an old
commit. Run `git status` (it must be clean), then `git reset --hard integ-leaves` (a local branch; `git log --oneline -1` must
show "191582c f1015: ..."; `engine/act.py` must have ONE `SYSTEM3 = `, and `def _stand`). Do not commit, do not push, do not run
the whole suite, do not re-stamp the kept recordings. The owner gave this session freedom to build without the plan-approval stop.

## Where this stands
Behind the data key `lasting.enabled()` (data/rules/lasting.yaml, false as shipped) an improvised act goes to one ruling
(protocol 3: engine/act.py `SYSTEM3`, `shape3`, `request`, `act3`, `decide3`, `resolve3`, `_stand`; llm/contracts.py `ActRuling3`,
`Leave`) that says what the act comes to and what it LEAVES, with exact custody of the character's own things. The design is
docs/design/80_what_an_act_leaves.md; the interface is docs/design/80_what_an_act_leaves/PROTOCOL3.md (read sections 2 to 5, 8).
Live runs of 45 scripted unintended inputs showed what the ruling still cannot say, and a bench study measured an answer to each
on the real model: `docs/design/80_what_an_act_leaves/bench/study31/STUDY31.md`. READ its sections 0, 4 (the frozen candidate:
4.1 where each field sits, 4.2 the shape, 4.3 the instructions word for word, 4.5 what an answer looks like) and 10 (what the
engine must decide for each field). You build its arm **y5** (the frozen arm without the leave on a carried thing and without the
`called` clause: sections 4.2 and 4.3 mark the two parts that are NOT in y5), on today's `act.SYSTEM3`.

On held-out lines (two seeds) the fields scored: `took` 10 of 10, `coin` 10 of 10, a thing of the place put (`puts_there`) 10 of
10, `ends_at` 9 of 10, `spends` 8 of 10, `takes` by code 4 of 4 and by name 2 of 6; each empty when the line does not call for it
in at least 92 of 92; the marks the protocol already had: 286 of 322 against the base's 281. On today's wording (a run this
hour): coin 5 of 5, puts 5 of 5, spends 4 of 5, ends 4 of 5, took 4 of 5, every "empty" mark whole.

## The interface (both parts; build it once, in part 1)
Exactly the study's y5: the instructions' four insertions of section 4.3 that belong to y5 (`spends`, `takes`, `ends_at`, `took`
after the paragraph `needs` and before `lasting`; `puts_there` and `coin` after `own_things` and before `blocks`), word for
word, into `act.SYSTEM3`; the grammar of section 4.2 in `act.shape3` (every new field REQUIRED, in the order of 4.1; `spends`
offers the codes of YOUR THINGS without the purse's; `takes` the `o` codes of TARGETS or a short string; `ends_at` "where they
were" or the code of a PART of TARGETS, and NOT the roads: none was ever chosen in 540 answers and a road is a journey;
`puts_there` "none" or an `o` code, left out when the scene has no such thing; `coin` a count 0 to 999 and a unit, left out when
the character has no purse line); the contract (`ActRuling3`, `Leave`) with the new fields and their checks; the kept ruling's
key (`_key3`) gains a mark so that a ruling kept in the old shape is never read as one of the new. The protocol number stays 3
(no recording of protocol 3 is kept); say so in PROTOCOL3.md. `tools/ruling_eval.py` and `simlib.Stub._ruled3` (the stub's
protocol 3 answers: search tools/sim/simlib.py and tools/sim/leaves_stage_1002.py `ruling(...)`) must give the new fields their
empty values by default, so every existing leaves_ test still passes unchanged.
The request (protocol 3 only) says where the character stands: on the `THE CHARACTER:` line or beside it, the code and name of
the part they stand at when they stand at one (the character's `spot`), so that "where they were" has something to point at.

## PART 1: the four fields whose rule lives in the ruling's own operation
Each rule reads only the answer's closed fields and the engine's state; none reads a word of the player's. One-way custody
holds for all of them: a thing or coin the answer does not list by code or count is never moved, and where a check fails the
thing stays and the narrator is told so by an engine line (as `still_with_them` and `in_plain_sight` do today).

1. **`took`**: the clock. `a moment` and `some minutes`: today's minutes, unchanged. `about an hour` and `half a day`: minutes
   from data (data/rules/act.yaml, start at 60 and 300, checked by `act.problems()`), in place of today's, on a success, a half
   success and a failure alike (the time was spent in the trying); never on a refusal or a line that only asks. Find how a
   native wait passes a long time (hunger, people's hours, the world's pulse) and pass it the same way.
2. **`coin`** in a leave: count 0 is none (the unit beside it is noise). A count goes from the purse into the fact's custody
   (`lasting.leave(coin=...)` already takes copper; the value of a unit is engine/money.py's). The sentence must name coin as
   `which` things must be named (the same contract check: sent back once under `strict`, then the coin is not taken). More than
   the purse holds: sent back once with the reason, then the whole leave is not kept and the narrator is told it did not happen
   (a fact must never say coin lies where none does). A leave ON A PERSON takes no coin (what coin in a fact on a person means
   is undecided: paid, owed, held): the count is ignored and the purse is told as still with them. The whole purse in `which`
   wins over a count.
3. **`spends`**: each listed thing is used up through the one mover (engine/holding.py; find how the native `use` consumes an
   item and go the same way; if no route exists, add one with its line in data/rules/moves.yaml, "Used up: {what}."), one of a
   stack unless the ruling's own sentence counts more (`Own.lot`), when the act works or half works; not on a failure, a
   refusal or a question. `works` must name the thing (`Own.named_in`), else it is not spent and is told as still with them.
   A thing both spent and left: the leave has it, the spend is dropped.
4. **`puts_there`**: the loose thing of the place goes into THAT leave's custody through the mover (f1008 built the route
   `lying` to `kept`, `holding.movable`, and the receipt "Put by at {where}: {what}."). This REPLACES f1008's inference in
   `_stand` (a secret leave on a loose thing hid the thing): take the inference out. From now on `secret` with `puts_there`
   hides the thing, `secret` without it hides nothing, and a thing put without `secret` is simply held where the leave says
   (out of the loose list, back by an ordinary pick-up, which ends the fact). When the leave's `on` is that same thing, the fact
   stands on the place with the leave's `at`, as f1008 does. A thing too heavy to move, or not lying in reach, stays; the leave
   then is not secret, and the narrator is told it is in plain sight (f1008's `in_plain_sight`). The same thing in `takes` and
   in `puts_there`: the put has it.
In part 1 `takes` and `ends_at` are read and kept on the checked ruling but NOT acted on; when either says something, the
narrator is told by an engine line that the game did not do it (so nothing is shown taken or reached). Part 2 replaces that.

TEST (part 1): `tools/sim/leaves_more_1016_test.py`, through the real turn with the stub handing the ruling (stage: import
tools/sim/leaves_stage_1002.py; pattern: tools/sim/leaves_answer_1008_test.py), a second character in each: an hour's work takes
five minutes (60 and 300 on the clock; a failure spends the time too; a refusal and a question none); two silver left on a
counter never leave the purse (count into the fact, receipt shown, back by a pick-up, the fact ended); a count past the purse
writes a fact (sent back once, then no fact, told as not happening); coin left on a person moves coin (it must not; told as
still with them); bread fed to a dog stays in the pack (spent once; one of a stack of three leaves two; not named in `works`:
kept and told; on a failed roll: kept); a thing spent and left is in two places (left wins); a pail hidden under bracken stays
on the ground (in the fact's custody, in nobody's list who does not know it when secret, back by a pick-up; with `tools/turn_items.py`
reporting nothing); a secret mark on a loose thing hides the thing (it must stay listed: no `puts_there`); a thing too heavy to
put stays and is told in plain sight; the stub's old answers still validate (default empties); the grammar offers no road for
`ends_at` and no purse for `spends`.

## PART 2 (after the main session's go): the two fields that end in a native step
5. **`takes`** by code: the loose thing goes to the character's hand through the mover with all its rules (too heavy, hands
   full, an owner: as `WorldScene.take_made` and `holding.move(..., "hand")` do for a ruled pick-up), when the act works or half
   works, BEFORE the telling is written, so the telling carries the mover's receipt or the engine's line of why it did not
   happen. By name: nothing is made (2 of 6 on the bench; a name the model can get wrong): the narrator is told the game did not
   put it in their hands. A creature's code is refused by the mover's own rules.
6. **`ends_at`** a part: the character now STANDS AT that part of the place they are in (their `spot`; read scenes/part_actions.py
   `part_move` and engine/features.py `try_way` / `obstruction`): never "through it to what lies beyond", never another place.
   The walk's own rules hold: a way a standing fact shuts refuses it (f1003), and then the telling says the act was done and
   that they did not get there, by the engine's line. Only when the act works or half works; a failure moves nobody. Decided
   before the telling is written, like `takes`.
TEST (part 2): `tools/sim/leaves_goes_1016_test.py`: a thing the ruling takes stays on the ground (in hand by the mover, its
receipt in the telling; too heavy: told, not taken; a name: nothing made, told); a slip past the guard leaves them where they
stood (spot is the part; the request of the NEXT ruling says they stand there); a shut way is walked through (refused, told);
a failed roll moves them; a second character in each.

## Rules of this repository that bite
- With the key off everything is byte for byte as before and the three kept recordings replay (run
  `PYTHONHOME=/usr/local MERAVIA_SAVES=/tmp/meravia_f1016/s MERAVIA_LOGS=/tmp/meravia_f1016/l python tools/rerun.py --golden stub_short`
  and the same for `stub_party` and `stub_fight`; only the data-hash warning may differ). Data files change: do NOT re-stamp.
- New code takes a character id, never `self.player`; no module state written after import; no write of a thing's holder or of
  coin outside the mover and the purse's own functions (tools/purity.py); a model call never inside a transaction.
- Every line a player or a model reads lives in data where its kind lives (the instructions are in engine/act.py as today; the
  narrator's lines in data/rules/act.yaml `leaves.telling`; receipts in moves.yaml or lasting.yaml), with no dash.
- Comments: one short `(f1016)` line of why. The cleanest code you can write: the new fields are rows of one small table (field,
  when it applies, what the engine does, what is told when it cannot), not six special cases threaded through `resolve3`.
- Fence: every tools/sim test that matches leaves_, lasting_, ruling, act_, holding, purity, owned_state, acting_character,
  prepared_470, line_patterns_648, moving_parts_628, actor_632, golden_replay, datahash, budget_data, layers_517, through
  `PYTHONHOME=/usr/local python tools/run_suite.py --only <names> --outdir /tmp/meravia_f1016 -j 3`.

## Report after each part (under 350 words)
Files changed; each field as built in one line; anything chosen differently and why; what a player newly reads (every new
line, quoted); the tests run and their result; the three replay lines; for part 1 a draft commit message at
`session-scratch/f1016/commit_msg.txt` (subject `f1016: what an act uses up, puts, pays and takes the
time for (pillars 1 and 2; checklist 2, 4)`, the eight checklist lines of GOALS.md "Checking a change"); for part 2 at
`.../f1016/commit_msg_part2.txt` (subject `f1017: what an act takes up and where it ends (pillars 1 and 2; checklist 2)`).
Give the absolute path of your worktree and `git status --porcelain`.
