# Stage 4 of doc 72, run in a scratch copy, 2026-12-03 and 2026-12-04

**What this is.** The evidence for sections 8 and 9 of doc 72 (`72_engine_plan.md`): the scripts that played the
design, and their whole output. Doc 72 governs; this file is what its `[run]` marks point to. It was first written
for doc 73's drafts and is written again here for the fourth round of the rehearsal and for the run of stage 4a
alone, and once more on 2026-12-04 for the owner's three rulings of that day (doc 72, 8.15) and for a part named
beside one that lies behind a bar (8.3), once more for the faults a review of that day found, and for those
a review handoff found after it (doc 72, 12).

**Why.** The first draft of the stage 4 design went to a reviewer with pseudocode nobody had run, and the review
found faults a run would have shown at once. Since then the design is typed out and played before it is written
down.

**On what.** Two scratch builds, both in a folder outside the repository, both made on top of the scratch build
of B1 to B5 (the one `72b_b2_to_b5_amended/RUN.md` describes: the trial branch's code with builds B1 to B5 typed
in). No game code differs between that commit and the branch as it stands: only documents changed.

- **Stage 4 whole** (`apply_s4.py`): 86 exact replacements and one more that matches twice, the mover written again, and three
  blocks of new source (231, 421 and 136 lines), with one function more for `engine/magic_sense.py`.
  The act's own path is let through to the placing here, so that a ruling given by the stand-in is carried out.
- **Stage 4a alone** (`apply_s4a.py`, made from the first by `mk_apply_s4a.py`): 67 and one. It leaves out
  everything that changes a request to a model or lets a ruling reach the placing: the contract's field, the
  grammar, the kind `item`, gear in the act's list, the act's checks and its applying. Its `engine/placing.py` is
  `placing_4a.py` (47 lines): `Placing` and `place`, with no caller in play.

`RUN_CODE.md` has all of it.

**How.** Nine scripts, run from the root of a copy with the test library's stand-in model. No model, no card, no
game. Nothing ran in the worktree or the main folder. The project's own tests were run separately, on copies of
the same builds: `SUITE.md`.

## What was played `[run]`

| Script | On | What it plays | The rows of doc 72 it shows |
|---|---|---|---|
| `s4_1_walkthrough.py` | Stage 4 whole | One save and two characters, each in a scene of their own, each step entered as the game enters it. The slide, a close and an open, the second character turned back, a blockage, an attempt to open, the pick-up, the lean, a close and an open, the second character takes it | W1 to W9 |
| `s4_2_edges.py` | Stage 4 whole | Twenty cases, each in a fresh campaign. The script numbers them as it prints | E1 to E20 |
| `s4_3_second_entrance.py` | Stage 4 whole | One doorway with a second way in, three ways | S1 to S3 |
| `s4_4_cases.py` | Stage 4 whole | A: the plaque and the wrong part. B: the crate and the lamp. C1: the open map doors, cellar, corridor. C2: the same with a coal chute, barred from within. D: the narrator's request for a second character who only looks, on each side, after a close and an open | A, B, C1, C2, D |
| `s4a_1_supplied.py` | Stage 4a alone | The ruling supplied as a `Placing`. Part 1: the slide, a close and an open, the second character. Part 2: a typed act against the kept bar, the pick-up, the lean, and a typed slide line in this build. Part 3: the second way in. Part 4: placings that must fail. Part 5: the narrator's request, recorded. Part 6: a thing dropped the ordinary way inside a barred cellar. Part 7: "it" handed on to the pick-up. Part 8: a thing that keeps a bar is broken, mended and picked up. Part 9: an act of today's kind moves a thing that keeps a bar. Part 10: a lantern keeps a dark tunnel lit, a ruling says dark, the lantern is taken. Part 11: doors barred by two things and blocked in themselves. Part 12: behind barred doors, a full pack leaves a find on the ground. Part 13: the staff that already bars the doors is slid again. Last line: a scan for callers of `placing.place` | s4a_1, parts 1 to 13 |
| `s4a_2_cellar.py` | Stage 4a alone | One cellar carried through the owner's three rulings of 2026-12-04, in ten cases. Detect Magic across the bar; a chalk door crossed each way; travel from behind the bar, by a road that forks and by a search for somewhere new; the same with a coal chute known, not known, and blocked; a full pack; a character with neither ability shut in from the other side; travel with nothing kept shut | Doc 72, 8.15 |
| `s4a_3_beside.py` | Stage 4a alone | One bars the doors from outside. Two, in the cellar, names a spring there at the cellar's own depth, walks to it, and tries to take the staff and to travel | Doc 72, 8.3 and 8.13 |
| `s4a_4_review.py` | Stage 4a alone | The cases a review found, A to H: two staffs and the one at the barrel; one torch of a pile; a broken pole; a chute nobody has found; a loose thing made again under the same ref; doors with nothing beyond; a loose good and a full pack; one thing keeping two states | Doc 72, 4.4, 8.3, 8.5, 8.7, 8.8 and 8.13 |
| `s4a_5_handoff.py` | Stage 4a alone, with B1 to B5 in it | The cases a review handoff named: a whole line that names no thing (R1); two piles from one box lot (R2); a brace and a spare at the same doors, a brace and a staff at the barrel, and two free staffs at two parts (R3, R3b); salt, a lantern and a staff put to keep a tunnel lit (R5); a line of two steps with its passage lost (R8) | Doc 72, 4.3, 8.5, 8.7, 8.8, 8.13 and D9 |

In the three earlier scripts, any read of a part with causes that passes no store is recorded. There was none.

## What the runs changed in the design `[run]`

1. **Reach, twice.** The second draft said a thing is in reach when a route to it exists. With a way round, a
   route exists while the character still stands outside. The third draft counted only the doorway's own two
   sides, which refused a pick-up from the corridor with every door open. The rule now: each way that a thing
   keeps shut splits the place in two, and a character is with a thing when no shut way has them on opposite
   sides. Where nothing is shut that is the whole place. Proposed; the owner's to settle (doc 72, D15).
2. **A part shut in itself is left as today.** The third draft made every shut part stop the way behind it. The
   owner left that open, so a walk is stopped only by a way a thing keeps shut (D16).
3. **Only `held_by` makes a cause.** The third draft turned a state that needs an earlier move into a kept state
   ("two forms made one"). The crate and the lamp show why that is wrong: the lamp would go dark when the crate is
   dragged away. That rule is gone (case B, E18, E19).
4. **The check of names.** With the verb list no longer asked for a move, a ruling that moved a thing to a part
   the line never named was carried out. The engine now refuses a placing whose thing or part the typed line does
   not name (case A, E20). It is stage 4b's.
5. **The narrator's own lists.** The act's list told a character's side of a bar; the narrator's list of parts and
   its list of what lies on the ground did not. They do now, by the same rule (case D; `s4a_1`, part 5).
6. **The boundary between 4a and 4b.** Stage 4a alone was built and run: nothing in play calls the placing, an act
   in play behaves as today, and the suite fails the same 18 files as the build of B1 to B5 (`SUITE.md`).
7. **A thing dropped with no part named.** It was recorded as lying in the open place wherever the character
   stood, so a torch dropped inside a barred cellar lay outside the doors. It now lies where the character
   stands (`s4a_1`, part 6). The other four scripts' output did not change by a line when this was mended.
8. **The pick-up binds as every moved kind does.** It was first written with `resolve` and no hand-on; a blind
   reader showed that "drop the torch, then pick it up" then took nothing. It now calls `bind`, which gained a
   test each listed thing must pass (`s4a_1`, part 7).
9. **A broken thing.** A second blind reader showed that a thing lying broken had no position, so it could no
   longer be picked up. It has one again; a cause stands only while its thing lies whole; and a thing that stops
   lying whole loses its placing's number, so mending it brings nothing back (`s4a_1`, part 8).
10. **Today's own act move.** A third blind reader showed that the act's existing code, which moves a lying thing
   by writing its part itself, could move a thing that keeps a bar and leave the record behind. In stage 4a
   alone that code now clears the thing's placing and calls `released` (`s4a_1`, part 9). In stage 4 whole the
   act's move goes through the mover, so that code is not reached.
11. **A kept state and a plain one.** A fourth blind reader showed three gaps. A ruling could write "dark" on a
   tunnel a lantern keeps lit: the page said dark and every list said lit. The guard that refused "opened" while
   a thing holds the way is now one rule: a change is refused while a thing keeps the part in a state that would
   hide it, or that a word which only undoes would have to undo (`s4a_1`, part 10). A stopped walk brought the
   walker up to doors that were also blocked in themselves; it no longer does (part 11). And two bars seen from
   behind were told twice; the same ending is now said once (part 11).
12. **What other code leaves on the ground.** A survey of every existing code path (doc 72, 8.14) showed three
   that leave an item on the ground for a character without the mover: what a full pack leaves, what a purchase
   could not hold, and a find at a road stop. With no position such a thing lay outside every barred way. Each
   now passes where the character stands (`s4a_1`, part 12). The same survey showed that reading a part's states
   with no store can fail outside a bound actor; the two callers in play now pass the store. And it pointed at
   a part saved from a copy read too early: `place` read the part before the move and attached the cause to that
   copy, so a staff slid again where it already barred wrote the dead record back. `place` now reads the part
   again after the move (`s4a_1`, part 13).
13. **The owner's three rulings of 2026-12-04** (doc 72, 8.15). The Chalk Door needed no code: its own check reads
   the far part's plain states, and a bar a thing keeps shuts a way, not a part. Leaving needed a check, `way_out`,
   asked where a journey sets out. As first typed it sat in `travel_route` alone, and a road that forks charges its
   walk before that is reached; it now stands in front of that walk too. Detect Magic is unchanged for the player,
   and the narrator is given one sentence for a thing sensed and not seen. The same run showed what a character
   shut in from the other side can do by ordinary play: nothing (`s4a_2`, case 8).
14. **A part named beside one behind a bar.** A blind reader of the committed text showed that `inside` followed
   only links that go deeper. A part named into being of a kind that does not lie deeper (a spring, a
   pool, a ledge) sits at the depth of the part it was named from, so a spring named in the cellar counted as
   outside the doors: from it Two, shut in from outside, saw the staff, took it and travelled. `inside` now
   follows every link to a part deeper than the barred part, sideways as well as down. From the spring Two is
   refused all three (`s4a_3`). The other six scripts' output did not change by a line.
15. **A review of 2026-12-04** found eight faults. Four were in what 4a's engine does, and each was typed in and
   played (`s4a_4`): a pick-up took a staff that kept the doors barred when the player named the one at the barrel
   (where a thing lies now counts beside its own words, never alone; two lots that lie apart are two lots; and a
   tie across places asks which); a placing moved a whole pile (now one unit, and a cause ends only with its
   placement); a broken pole could be placed to keep the doors barred and its line said so (now refused before
   anything moves); a walk went through a chute nobody had found (a walk now steps through known parts only, as
   leaving does, and falls back to every part only when the known ones give no way). With them: every loose thing
   gets an instance number when it is made, so a thing made again under the same ref is not taken for the one
   chosen; a bar on a part with nothing beyond it is refused; a loose good the pack cannot take gets its note; how
   long a thing keeps follows all its causes; dead records go; and the narrator's list of parts no longer says the
   player can go to each while a way is kept shut. The other scripts' output changed only in that header and in
   placing numbers, which now share their counter with the instance numbers. The edge cases' tunnel was given a
   far end, so that its bar is still one the rules allow (`s4_2`, E10).
16. **A review handoff of 2026-12-04** named more cases, each played (`s4a_5`). Two piles taken from one box lot
   into a full pack lay under one id (R2): `to_pack` now gives what did not fit a fresh id when its own already
   lies on that ground. A brace and a spare at the same doors were one lot, so the first listed was taken (R3): a
   thing that holds something is now never one lot with another and ranks after one that holds nothing, so "the
   quarterstaff" takes the spare, and the brace is taken when the phrase says more of it ("from the handles", the
   ruling's own words); two things that hold nothing at different parts are asked about. Salt could keep a tunnel
   lit (R5): each kept state now names a list of features.yaml's own block `keepers`, and the review's case B was
   changed from a torch barring the doors to a torch lighting a tunnel, a torch being no brace. A first try put
   the brace among the tags of objects.yaml; a re-check showed that the act reads those tags, so it would have
   changed acts in play, and the lists moved. "I set down the lamp" drops raw griffon down (R1); a rule closing
   that cost ordinary lines, so it is put to the owner with D9. The stop line is told from where the walker stands
   (not played). A line of two steps with its passage lost was predicted to say nothing came of it (R8); played,
   it does not. The other seven scripts' output did not change by a line.
17. **Earlier rounds:** a line said twice (the act's note now leaves out what a receipt has said); a row with no
   owner (the row for a stopped walk names the walker); the second character's steps not entered as the game
   enters them (a fault of the script).

## What the runs do not show

- What the real model would rule for any line. Every ruling was supplied.
- A kept ruling read back with an item in it, "go deeper" from a part whose way is shut, a thing hidden while it
  keeps a state, a fight at barred doors, and the startup check of the new data.
- That the builds can be built one at a time on the branch itself. Each scratch copy has all of its stage at once.

## Output of `s4a_1_supplied.py` (stage 4a alone)

```text
################ PART 1: the ruling supplied as a Placing (stage 4a)
   place() returned rows: [('left', 'set_down'), ('changed', 'barred')]
== [player] I slide my quarterstaff through the two handles to keep the doors shut.
   operation: committed | failure: -
   page: [('ledger', 'Left at the doors: ash quarterstaff.'), ('ledger', 'Barred: the doors. The ash quarterstaff keeps it so.')]
   rows: [{'kind': 'left', 'of': 'player', 'cause': 'set_down', 'shown': 'Left at the doors: ash quarterstaff.'}, {'kind': 'changed', 'of': 'player', 'to': 'barred', 'shown': 'Barred: the doors. The ash quarterstaff keeps it so.'}]
   the staff: on the ground: {'minute': 600, 'part': 'doors', 'face': 'near', 'placed': 1, 'holds_until': 0}
   the doors: causes [('barred', 'ash quarterstaff', 'face near', 'placed', 1)] | plain {} | now {'barred': 0} | way shut: True
   the first character's list: ['f1 the doors: tall oak doors with two iron handles Barred: the ash quarterstaff keeps it so.', 'f2 the wine cellar: a cold cellar behind the doors']
== the game closed and opened again
   the staff: on the ground: {'minute': 600, 'part': 'doors', 'face': 'near', 'placed': 1, 'holds_until': 0}
   the doors: causes [('barred', 'ash quarterstaff', 'face near', 'placed', 1)] | plain {} | now {'barred': 0} | way shut: True
   the second character's list, from the cellar: ['f1 the doors: tall oak doors with two iron handles Barred from the other side.', 'f2 the wine cellar: a cold cellar behind the doors']
== [guest] I go to the doors.
   operation: committed | failure: -
   page: ['[The way through the doors is barred from the other side.]']
   rows: [{'kind': 'closed', 'of': 'guest'}]
   now stands at: wine_cellar
== [guest] I take the quarterstaff.
   operation: committed | failure: -
   page: ['[Nothing of that kind is within your reach here.]']
   rows: [{'kind': 'refused', 'of': 'guest'}]
   the staff: on the ground: {'minute': 600, 'part': 'doors', 'face': 'near', 'placed': 1, 'holds_until': 0}
   the doors: causes [('barred', 'ash quarterstaff', 'face near', 'placed', 1)] | plain {} | now {'barred': 0} | way shut: True
== [player] I go to the wine cellar.
   operation: committed | failure: -
   page: [('note', 'The way through the doors is barred. The ash quarterstaff keeps it so.')]
   rows: [{'kind': 'moved', 'of': 'player'}, {'kind': 'closed', 'of': 'player'}]
   now stands at: doors
################ PART 2: what a typed line does in this build (the act's own path, the stand-in ruling)
== [player] I heave the doors open.
   operation: committed | failure: -
   page: [('note', 'Your action could not be settled. Nothing was spent or moved.')]
   rows: [{'kind': 'refused', 'of': 'player'}]
   the staff: on the ground: {'minute': 600, 'part': 'doors', 'face': 'near', 'placed': 1, 'holds_until': 0}
   the doors: causes [('barred', 'ash quarterstaff', 'face near', 'placed', 1)] | plain {} | now {'barred': 0} | way shut: True
== [player] I pull the quarterstaff free.
   operation: committed | failure: -
   page: [('ledger', 'Now in the pack: ash quarterstaff.'), ('ledger', 'No longer barred: the doors.')]
   rows: [{'kind': 'gained', 'of': 'player', 'shown': 'Now in the pack: ash quarterstaff.'}, {'kind': 'changed', 'of': 'player', 'to': 'freed', 'shown': 'No longer barred: the doors.'}]
   the narrator is told: The player picks up ash quarterstaff. No longer barred: the doors.
   the staff: in the first's pack
   the doors: causes [] | plain {} | now {} | way shut: False
== [guest] I go to the doors.
   operation: committed | failure: -
   page: []
   rows: [{'kind': 'moved', 'of': 'guest'}]
   now stands at: doors
== [guest] I go to the wine cellar.
   operation: committed | failure: -
   page: []
   rows: [{'kind': 'moved', 'of': 'guest'}]
   now stands at: wine_cellar
   place() returned rows: [('left', 'set_down')]
== [player] I lean my quarterstaff beside the doors.
   operation: committed | failure: -
   page: [('ledger', 'Left at the doors: ash quarterstaff.')]
   rows: [{'kind': 'left', 'of': 'player', 'cause': 'set_down', 'shown': 'Left at the doors: ash quarterstaff.'}]
   the staff: on the ground: {'minute': 615, 'part': 'doors', 'face': 'near', 'placed': 2}
   the doors: causes [] | plain {} | now {} | way shut: False
== the game closed and opened again
   the staff: on the ground: {'minute': 615, 'part': 'doors', 'face': 'near', 'placed': 2}
   the doors: causes [] | plain {} | now {} | way shut: False
   the second character's list: ['f1 the doors: tall oak doors with two iron handles', 'f2 the wine cellar: a cold cellar behind the doors']
== [guest] I go to the doors.
   operation: committed | failure: -
   page: []
   rows: [{'kind': 'moved', 'of': 'guest'}]
   now stands at: doors
== [guest] I take the quarterstaff.
   operation: committed | failure: -
   page: ['- Now in the pack: ash quarterstaff.']
   rows: [{'kind': 'gained', 'of': 'guest', 'shown': 'Now in the pack: ash quarterstaff.'}]
   the narrator is told: The player picks up ash quarterstaff.
   the staff: in the guest's pack
   the doors: causes [] | plain {} | now {} | way shut: False
   what the act's model is shown for the parts and things (no gear is listed, as today): ['f1 the doors: tall oak doors with two iron handles', 'f2 the wine cellar: a cold cellar behind the doors']
== [player] I slide my quarterstaff through the two handles to keep the doors shut.
   operation: committed | failure: -
   page: [('note', 'The doors is barred now.')]
   rows: [{'kind': 'changed', 'to': 'barred'}]
   the narrator is told: THE GAME HAS DECIDED: the attempt was resolved. Show only what is established and nothing beyond it. WHAT IS DIFFERENT NOW (real from now on; show it): The doors is barred now.
   the staff: worn by the first (main_hand)
   the doors: causes [] | plain {'barred': 0} | now {'barred': 0} | way shut: False
== [player] I go to the wine cellar.
   operation: committed | failure: -
   page: []
   rows: [{'kind': 'moved', 'of': 'player'}]
   now stands at: wine_cellar
################ PART 3: a doorway with a second way in, barred from within; the ruling supplied
== [player] I go to the coal chute.
   operation: committed | failure: -
   page: []
   rows: [{'kind': 'moved', 'of': 'player'}]
   now stands at: coal_chute
== [player] I go to the wine cellar.
   operation: committed | failure: -
   page: []
   rows: [{'kind': 'moved', 'of': 'player'}]
   now stands at: wine_cellar
   place() returned rows: [('left', 'set_down'), ('changed', 'barred')]
== [player] I slide my quarterstaff through the two handles to keep the doors shut.
   operation: committed | failure: -
   page: [('ledger', 'Left at the doors: ash quarterstaff.'), ('ledger', 'Barred: the doors. The ash quarterstaff keeps it so.')]
   rows: [{'kind': 'left', 'of': 'player', 'cause': 'set_down', 'shown': 'Left at the doors: ash quarterstaff.'}, {'kind': 'changed', 'of': 'player', 'to': 'barred', 'shown': 'Barred: the doors. The ash quarterstaff keeps it so.'}]
   the staff: on the ground: {'minute': 610, 'part': 'doors', 'face': 'far', 'placed': 1, 'holds_until': 0}
   the doors: causes [('barred', 'ash quarterstaff', 'face far', 'placed', 1)] | plain {} | now {'barred': 0} | way shut: True
== the game closed and opened again
   the second character's list, from the open place: ['f1 the coal chute: an iron chute down from the yard', 'f2 the doors: tall oak doors with two iron handles Barred from the other side.', 'f3 the wine cellar: a cold cellar behind the doors']
== [guest] I go to the doors.
   operation: committed | failure: -
   page: []
   rows: [{'kind': 'moved', 'of': 'guest'}]
   now stands at: doors
== [guest] I go to the wine cellar.
   operation: committed | failure: -
   page: ['[The way through the doors is barred from the other side.]']
   rows: [{'kind': 'closed', 'of': 'guest'}]
   now stands at: doors
== [guest] I take the quarterstaff.
   operation: committed | failure: -
   page: ['[Nothing of that kind is within your reach here.]']
   rows: [{'kind': 'refused', 'of': 'guest'}]
== [guest] I go to the coal chute.
   operation: committed | failure: -
   page: []
   rows: [{'kind': 'moved', 'of': 'guest'}]
   now stands at: coal_chute
== [guest] I take the quarterstaff.
   operation: committed | failure: -
   page: ['[Nothing of that kind is within your reach here.]']
   rows: [{'kind': 'refused', 'of': 'guest'}]
== [guest] I go to the wine cellar.
   operation: committed | failure: -
   page: []
   rows: [{'kind': 'moved', 'of': 'guest'}]
   now stands at: wine_cellar
   the second character's list, from the cellar: ['f1 the coal chute: an iron chute down from the yard', 'f2 the doors: tall oak doors with two iron handles Barred: the ash quarterstaff keeps it so.', 'f3 the wine cellar: a cold cellar behind the doors']
== [guest] I take the quarterstaff.
   operation: committed | failure: -
   page: ['- Now in the pack: ash quarterstaff.', '- No longer barred: the doors.']
   rows: [{'kind': 'gained', 'of': 'guest', 'shown': 'Now in the pack: ash quarterstaff.'}, {'kind': 'changed', 'of': 'guest', 'to': 'freed', 'shown': 'No longer barred: the doors.'}]
   the narrator is told: The player picks up ash quarterstaff. No longer barred: the doors.
   the staff: in the guest's pack
   the doors: causes [] | plain {} | now {} | way shut: False
################ PART 4: placings that must leave nothing shut
   place() returned rows: []
== [player] [a placing of a thing that is no longer where it was seen]
   operation: committed | failure: -
   page: []
   rows: []
   the staff: in the first's pack
   the doors: causes [] | plain {} | now {} | way shut: False
   place() returned rows: [('left', 'set_down'), ('changed', 'barred')]
== [player] I slide my quarterstaff through the two handles to keep the doors shut.
   operation: committed | failure: -
   page: [('ledger', 'Left at the doors: ash quarterstaff.'), ('ledger', 'Barred: the doors. The ash quarterstaff keeps it so.')]
   rows: [{'kind': 'left', 'of': 'player', 'cause': 'set_down', 'shown': 'Left at the doors: ash quarterstaff.'}, {'kind': 'changed', 'of': 'player', 'to': 'barred', 'shown': 'Barred: the doors. The ash quarterstaff keeps it so.'}]
   the staff: on the ground: {'minute': 600, 'part': 'doors', 'face': 'near', 'placed': 1, 'holds_until': 0}
   the doors: causes [('barred', 'ash quarterstaff', 'face near', 'placed', 1)] | plain {} | now {'barred': 0} | way shut: True
   place() returned rows: [] | the pole is at: (no part)
== [player] [a placing at a part on the other side of the barred doors]
   operation: committed | failure: -
   page: []
   rows: []
   place() raised: nothing set down keeps a part blocked
== [player] [a placing that asks for a state no thing may keep]
   operation: committed | failure: -
   page: []
   rows: []
################ PART 5: after a reload, a second character who only looks, on each side: the narrator's request, recorded
   place() returned rows: [('left', 'set_down'), ('changed', 'barred')]
== [player] I slide my quarterstaff through the two handles to keep the doors shut.
   operation: committed | failure: -
   page: [('ledger', 'Left at the doors: ash quarterstaff.'), ('ledger', 'Barred: the doors. The ash quarterstaff keeps it so.')]
   rows: [{'kind': 'left', 'of': 'player', 'cause': 'set_down', 'shown': 'Left at the doors: ash quarterstaff.'}, {'kind': 'changed', 'of': 'player', 'to': 'barred', 'shown': 'Barred: the doors. The ash quarterstaff keeps it so.'}]
   -- the second character stands outside, in the open place
      the engine holds: [('barred', 'ash quarterstaff', 'face near')] | the staff: ('feature:trading_square:doors', 'near')
      a look: operation committed  | rows: [] | requests sent to the narrator: 1
        | THE PARTS OF THIS PLACE (real: the player knows of each; name no other part of it):
        |   - the doors: tall oak doors with two iron handles Barred: the ash quarterstaff keeps it so.
        |   - the wine cellar: a cold cellar behind the doors
        | LYING ON THE GROUND HERE: ash quarterstaff (at the doors)
        | GAME EVENT: The player looks closely, focusing on what their words ask about. Answer that directly first, from what can actually be seen: if they ask about the people, describe their peoples, looks and manner. Mention only the people relevant to what they are 
        | PLAYER'S WORDS (what they typed; only what the game did happens): "I look at the doors."
      the word 'quarterstaff' is in the request: True
      their page: ['[scene 1]']
   place() returned rows: [('left', 'set_down'), ('changed', 'barred')]
== [player] I slide my quarterstaff through the two handles to keep the doors shut.
   operation: committed | failure: -
   page: [('ledger', 'Left at the doors: ash quarterstaff.'), ('ledger', 'Barred: the doors. The ash quarterstaff keeps it so.')]
   rows: [{'kind': 'left', 'of': 'player', 'cause': 'set_down', 'shown': 'Left at the doors: ash quarterstaff.'}, {'kind': 'changed', 'of': 'player', 'to': 'barred', 'shown': 'Barred: the doors. The ash quarterstaff keeps it so.'}]
   -- the second character stands inside, in the cellar
      the engine holds: [('barred', 'ash quarterstaff', 'face near')] | the staff: ('feature:trading_square:doors', 'near')
      a look: operation committed  | rows: [] | requests sent to the narrator: 1
        | THE PARTS OF THIS PLACE (real: the player knows of each; name no other part of it):
        |   - the doors: tall oak doors with two iron handles Barred from the other side.
        |   - the wine cellar (where the player stands): a cold cellar behind the doors
        | GAME EVENT: The player looks closely, focusing on what their words ask about. Answer that directly first, from what can actually be seen: if they ask about the people, describe their peoples, looks and manner. Mention only the people relevant to what they are 
        | PLAYER'S WORDS (what they typed; only what the game did happens): "I look at the doors."
      the word 'quarterstaff' is in the request: False
      their page: ['[scene 2]']
################ PART 6: a thing dropped the ordinary way lies where the character stands, on their side of a barred way
   place() returned rows: [('left', 'set_down'), ('changed', 'barred')]
== [player] I slide my quarterstaff through the two handles to keep the doors shut.
   operation: committed | failure: -
   page: [('ledger', 'Left at the doors: ash quarterstaff.'), ('ledger', 'Barred: the doors. The ash quarterstaff keeps it so.')]
   rows: [{'kind': 'left', 'of': 'player', 'cause': 'set_down', 'shown': 'Left at the doors: ash quarterstaff.'}, {'kind': 'changed', 'of': 'player', 'to': 'barred', 'shown': 'Barred: the doors. The ash quarterstaff keeps it so.'}]
== [guest] I drop the torch.
   operation: committed | failure: -
   page: ['- Left here: torch. Items left behind vanish after 3 days.']
   rows: [{'kind': 'left', 'of': 'guest', 'cause': 'set_down', 'shown': 'Left here: torch. Items left behind vanish after 3 days.'}]
   the narrator is told: The player sets down torch and leaves it here.
   the ground, raw: [{'minute': 600, 'part': 'doors', 'face': 'near', 'placed': 1, 'holds_until': 0, 'item': 'ash quarterstaff'}, {'minute': 600, 'part': 'wine_cellar', 'face': 'near', 'placed': 2, 'item': 'torch'}]
   the second character (in the cellar) is shown on the ground: ['torch (at the wine cellar)']
   the first character (outside) is shown on the ground: ['ash quarterstaff (at the doors)']
== [player] [first] I take the torch.
   operation: committed | failure: -
   page: [('note', 'Nothing of that kind is within your reach here.')]
   rows: [{'kind': 'refused', 'of': 'player'}]
== [guest] I take the torch.
   operation: committed | failure: -
   page: ['- Now in the pack: torch.']
   rows: [{'kind': 'gained', 'of': 'guest', 'shown': 'Now in the pack: torch.'}]
   the narrator is told: The player picks up torch.
== [player] [first, standing in the open place] I drop my old weapon.
   operation: committed | failure: -
   page: [('ledger', 'Left here: copper longsword. Items left behind vanish after 3 days.')]
   rows: [{'kind': 'left', 'of': 'player', 'cause': 'set_down', 'shown': 'Left here: copper longsword. Items left behind vanish after 3 days.'}]
   the narrator is told: The player sets down copper longsword and leaves it here.
   the ground, raw: [{'minute': 600, 'part': 'doors', 'face': 'near', 'placed': 1, 'holds_until': 0, 'item': 'ash quarterstaff'}, {'minute': 600, 'part': '', 'face': '', 'placed': 3, 'item': 'copper longsword'}]
################ PART 7: the pick-up binds through bind: 'it' is the thing the step just before put down
== [player] I drop two torches
   operation: committed | failure: -
   page: [('ledger', 'Left here: torch x2. Items left behind vanish after 3 days.')]
   rows: [{'kind': 'left', 'of': 'player', 'cause': 'set_down', 'shown': 'Left here: torch x2. Items left behind vanish after 3 days.'}]
   the narrator is told: The player sets down torch x2 and leaves it here.
== [player] then pick it up
   operation: committed | failure: -
   page: [('ledger', 'Now in the pack: torch x2.')]
   rows: [{'kind': 'gained', 'of': 'player', 'shown': 'Now in the pack: torch x2.'}]
   the narrator is told: The player picks up torch x2.
   the pack's torches: [('torch', 4)] | on the ground: []
== [player] I drop a torch
   operation: committed | failure: -
   page: [('ledger', 'Left here: torch. Items left behind vanish after 3 days.')]
   rows: [{'kind': 'left', 'of': 'player', 'cause': 'set_down', 'shown': 'Left here: torch. Items left behind vanish after 3 days.'}]
   the narrator is told: The player sets down torch and leaves it here.
== [player] look at the doors (a step that moves nothing)
   operation: committed | failure: -
   page: []
   rows: []
== [player] then pick it up
   operation: committed | failure: -
   page: []
   rows: []
   the narrator is told: The player reaches to pick up it. It is not anything the game keeps: if an ordinary, worthless bit of the place like that (a stone, a stick, a leaf, a handful of dirt) would plausibly be here, describe them picking it up, turning it over, and keeping it in hand or letting it fall. If it would be anything of worth or use (coin, a
   on the ground still: ['torch']
== [player] I take the torch.
   operation: committed | failure: -
   page: [('ledger', 'Now in the pack: torch.')]
   rows: [{'kind': 'gained', 'of': 'player', 'shown': 'Now in the pack: torch.'}]
   the narrator is told: The player picks up torch.
################ PART 8: a broken thing is still seen and taken, and keeps nothing
   place() returned rows: [('left', 'put'), ('changed', 'barred')]
== [player] [the pole is put through the handles: the placing supplied]
   operation: committed | failure: -
   page: [('ledger', 'Now at the doors: the boat pole.'), ('ledger', 'Barred: the doors. The boat pole keeps it so.')]
   rows: [{'kind': 'left', 'of': 'player', 'cause': 'put', 'shown': 'Now at the doors: the boat pole.'}, {'kind': 'changed', 'of': 'player', 'to': 'barred', 'shown': 'Barred: the doors. The boat pole keeps it so.'}]
   the pole through the handles: causes on record 1 | way shut: True | now {'barred': 0} | the pole: here, placed 2
   the pole broken by a raw write, nothing told: causes on record 1 | way shut: False | now {} | the pole: broken, placed None
   the first character's list: ['f1 the doors: tall oak doors with two iron handles', 'f2 the wine cellar: a cold cellar behind the doors', 'o1 the boat pole (long, iron shod; broken)']
   the pole mended where it lies: causes on record 1 | way shut: False | now {} | the pole: here, placed None
== [player] I take the boat pole.
   operation: committed | failure: -
   page: [('ledger', 'Now in hand: the boat pole.')]
   rows: [{'kind': 'carried', 'of': 'player', 'shown': 'Now in hand: the boat pole.'}]
   the narrator is told: The player picks up the boat pole and carries it.
   the pole now: carried | owner: player
################ PART 9: an act of today's kind moves the pole that keeps the doors barred (the act's own path, the stand-in ruling)
== [player] [the pole is put through the handles: the placing supplied]
   operation: committed | failure: -
   page: [('ledger', 'Now at the doors: the boat pole.'), ('ledger', 'Barred: the doors. The boat pole keeps it so.')]
   rows: [{'kind': 'left', 'of': 'player', 'cause': 'put', 'shown': 'Now at the doors: the boat pole.'}, {'kind': 'changed', 'of': 'player', 'to': 'barred', 'shown': 'Barred: the doors. The boat pole keeps it so.'}]
   barred by the pole: causes on record 1 | way shut: True | the pole: part doors, face near, placed 2, holds_until 0
== [player] I put the boat pole on the rain barrel.
   operation: committed | failure: -
   page: [('ledger', 'No longer barred: the doors.'), ('note', 'the boat pole is at the rain barrel now.')]
   rows: [{'kind': 'changed', 'of': 'player', 'to': 'freed', 'shown': 'No longer barred: the doors.'}]
   the narrator is told: THE GAME HAS DECIDED: the attempt was resolved. Show only what is established and nothing beyond it. WHAT IS DIFFERENT NOW (real from now on; show it): the boat pole is at the rain barrel now.
   after the act moved it: causes on record 0 | way shut: False | the pole: part rain_barrel, face None, placed None, holds_until None
== [player] I put the boat pole on the doors.
   operation: committed | failure: -
   page: [('note', 'the boat pole is at the doors now.')]
   rows: []
   the narrator is told: THE GAME HAS DECIDED: the attempt was resolved. Show only what is established and nothing beyond it. WHAT IS DIFFERENT NOW (real from now on; show it): the boat pole is at the doors now.
   after an act put it back at the doors: causes on record 0 | way shut: False | the pole: part doors, face None, placed None, holds_until None
################ PART 10: a lantern keeps a dark tunnel lit; a ruling then says dark; the lantern is taken
   before: plain {'dark': 0} | causes [] | now {'dark': 0}
      the narrator's line for it: the old tunnel: a low brick tunnel Now dark.
== [player] [the lantern is hung in the tunnel: the placing supplied]
   operation: committed | failure: -
   page: [('ledger', 'Now at the old tunnel: the lantern.'), ('ledger', 'Lit: the old tunnel. The lantern keeps it so.')]
   rows: [{'kind': 'left', 'of': 'player', 'cause': 'put', 'shown': 'Now at the old tunnel: the lantern.'}, {'kind': 'changed', 'of': 'player', 'to': 'lit', 'shown': 'Lit: the old tunnel. The lantern keeps it so.'}]
   the lantern hangs: plain {'dark': 0} | causes [('lit', 1080)] | now {'lit': 1080}
      the narrator's line for it: the old tunnel: a low brick tunnel Lit: the lantern keeps it so.
== [player] I throw my cloak over the light so the tunnel goes dark.
   operation: committed | failure: -
   page: [('note', 'Your action could not be settled. Nothing was spent or moved.')]
   rows: [{'kind': 'refused', 'of': 'player'}]
   after a ruling that says dark: plain {'dark': 0} | causes [('lit', 1080)] | now {'lit': 1080}
      the narrator's line for it: the old tunnel: a low brick tunnel Lit: the lantern keeps it so.
== [player] I take the lantern.
   operation: committed | failure: -
   page: [('ledger', 'Now in hand: the lantern.'), ('ledger', 'No longer lit: the old tunnel. Dark again: the old tunnel.')]
   rows: [{'kind': 'carried', 'of': 'player', 'shown': 'Now in hand: the lantern.'}, {'kind': 'changed', 'of': 'player', 'to': 'freed', 'shown': 'No longer lit: the old tunnel. Dark again: the old tunnel.'}]
   the narrator is told: The player picks up the lantern and carries it. No longer lit: the old tunnel. Dark again: the old tunnel.
   the lantern taken: plain {'dark': 0} | causes [] | now {'dark': 0}
      the narrator's line for it: the old tunnel: a low brick tunnel Now dark.
################ PART 11: the doors barred by two things and blocked in themselves; a walk to the cellar; the far side's list
   place() returned rows: [('left', 'set_down'), ('changed', 'barred')]
== [player] I slide my quarterstaff through the two handles to keep the doors shut.
   operation: committed | failure: -
   page: [('ledger', 'Left at the doors: ash quarterstaff.'), ('ledger', 'Barred: the doors. The ash quarterstaff keeps it so.')]
   rows: [{'kind': 'left', 'of': 'player', 'cause': 'set_down', 'shown': 'Left at the doors: ash quarterstaff.'}, {'kind': 'changed', 'of': 'player', 'to': 'barred', 'shown': 'Barred: the doors. The ash quarterstaff keeps it so.'}]
== [player] [the pole is put through the handles too: the placing supplied]
   operation: committed | failure: -
   page: [('ledger', 'Now at the doors: the boat pole.'), ('ledger', 'Barred: the doors. The boat pole keeps it so.')]
   rows: [{'kind': 'left', 'of': 'player', 'cause': 'put', 'shown': 'Now at the doors: the boat pole.'}, {'kind': 'changed', 'of': 'player', 'to': 'barred', 'shown': 'Barred: the doors. The boat pole keeps it so.'}]
   the first character's list: ['f1 the doors: tall oak doors with two iron handles Barred: the ash quarterstaff keeps it so. Barred: the boat pole keeps it so.', 'f2 the wine cellar: a cold cellar behind the doors', 'o1 the boat pole (long, iron shod; at the doors)']
   the second character's list, from the cellar: ['f1 the doors: tall oak doors with two iron handles Barred from the other side.', 'f2 the wine cellar: a cold cellar behind the doors']
== [player] I go to the wine cellar.
   operation: committed | failure: -
   page: [('note', 'The way through the doors is barred. The ash quarterstaff keeps it so.')]
   rows: [{'kind': 'closed', 'of': 'player'}]
   now stands at: (the open place)
   minutes passed: 0
== [player] I take the boat pole.
   operation: committed | failure: -
   page: [('ledger', 'Now in hand: the boat pole.'), ('ledger', 'The boat pole is free. Still barred: the doors.')]
   rows: [{'kind': 'carried', 'of': 'player', 'shown': 'Now in hand: the boat pole.'}, {'kind': 'changed', 'of': 'player', 'to': 'freed', 'shown': 'The boat pole is free. Still barred: the doors.'}]
   the narrator is told: The player picks up the boat pole and carries it. The boat pole is free. Still barred: the doors.
== [player] I take the quarterstaff.
   operation: committed | failure: -
   page: [('ledger', 'Now in the pack: ash quarterstaff.'), ('ledger', 'No longer barred: the doors. The way to the doors is blocked; it should be passable again in about 24 hours.')]
   rows: [{'kind': 'gained', 'of': 'player', 'shown': 'Now in the pack: ash quarterstaff.'}, {'kind': 'changed', 'of': 'player', 'to': 'freed', 'shown': 'No longer barred: the doors. The way to the doors is blocked; it should be passable again in about 24 hours.'}]
   the narrator is told: The player picks up ash quarterstaff. No longer barred: the doors. The way to the doors is blocked; it should be passable again in about 24 hours.
== [player] I go to the wine cellar.
   operation: committed | failure: -
   page: []
   rows: [{'kind': 'moved', 'of': 'player'}]
   now stands at: wine_cellar
== [player] I go to the doors.
   operation: committed | failure: -
   page: [('note', 'The way to the doors is blocked; it should be passable again in about 24 hours.')]
   rows: [{'kind': 'closed', 'of': 'player'}]
   now stands at: wine_cellar
################ PART 12: behind barred doors, a full pack leaves a find on the ground: it lies with the one it was left for
   place() returned rows: [('left', 'set_down'), ('changed', 'barred')]
== [player] I slide my quarterstaff through the two handles to keep the doors shut.
   operation: committed | failure: -
   page: [('ledger', 'Left at the doors: ash quarterstaff.'), ('ledger', 'Barred: the doors. The ash quarterstaff keeps it so.')]
   rows: [{'kind': 'left', 'of': 'player', 'cause': 'set_down', 'shown': 'Left at the doors: ash quarterstaff.'}, {'kind': 'changed', 'of': 'player', 'to': 'barred', 'shown': 'Barred: the doors. The ash quarterstaff keeps it so.'}]
== [guest] [the second character, in the cellar, is handed a torch the pack cannot hold]
   operation: committed | failure: -
   page: ['[No room in your pack, so you leave torch on the ground here.]']
   rows: [{'kind': 'left'}]
   the ground, raw: [{'minute': 600, 'part': 'doors', 'face': 'near', 'placed': 1, 'holds_until': 0, 'item': 'ash quarterstaff'}, {'minute': 600, 'part': 'wine_cellar', 'face': 'near', 'item': 'torch'}]
   the second character (in the cellar) is shown on the ground: ['torch (at the wine cellar)']
   the first character (outside) is shown on the ground: ['ash quarterstaff (at the doors)']
################ PART 13: the staff already bars the doors, and the same placing is made again without lifting it
   place() returned rows: [('left', 'set_down'), ('changed', 'barred')]
== [player] I slide my quarterstaff through the two handles to keep the doors shut.
   operation: committed | failure: -
   page: [('ledger', 'Left at the doors: ash quarterstaff.'), ('ledger', 'Barred: the doors. The ash quarterstaff keeps it so.')]
   rows: [{'kind': 'left', 'of': 'player', 'cause': 'set_down', 'shown': 'Left at the doors: ash quarterstaff.'}, {'kind': 'changed', 'of': 'player', 'to': 'barred', 'shown': 'Barred: the doors. The ash quarterstaff keeps it so.'}]
   place() returned rows: [('left', 'put'), ('changed', 'freed'), ('changed', 'barred')]
== [player] I push the quarterstaff further through the handles.
   operation: committed | failure: -
   page: [('ledger', 'Now at the doors: ash quarterstaff.'), ('ledger', 'No longer barred: the doors.'), ('ledger', 'Barred: the doors. The ash quarterstaff keeps it so.')]
   rows: [{'kind': 'left', 'of': 'player', 'cause': 'put', 'shown': 'Now at the doors: ash quarterstaff.'}, {'kind': 'changed', 'of': 'player', 'to': 'freed', 'shown': 'No longer barred: the doors.'}, {'kind': 'changed', 'of': 'player', 'to': 'barred', 'shown': 'Barred: the doors. The ash quarterstaff keeps it so.'}]
   the doors' record: [('2', 'barred', 'placed', 2, 'stands')] | way shut: True
   the staff: on the ground: {'minute': 600, 'part': 'doors', 'face': 'near', 'placed': 2, 'holds_until': 0}
   the doors: causes [('barred', 'ash quarterstaff', 'face near', 'placed', 2)] | plain {} | now {'barred': 0} | way shut: True
calls of placing.place outside engine/placing.py, in the game's own folders: []
```

## Output of `s4a_2_cellar.py` (stage 4a alone)

```text
######## 1. One stands in the wine cellar and slides a magic staff through the doors' handles. Two stands outside, at the doors.
   [One] [One, in the cellar] the staff through the handles: the placing supplied
        page: ['Left at the doors: ash quarterstaff.', 'Barred: the doors. The ash quarterstaff keeps it so.']
        rows: ['left', 'changed>barred'] | minutes passed: 0 | now in: trading_square, at wine_cellar
    barred: True | the staff: on the ground at the doors, far face
######## 2. D40: Two, outside, uses Detect Magic. Then One, inside, does.
   [Two] I open my senses to magic.
        page: ['[You sense magic coming from the ash quarterstaff on the ground.]']
        rows: [] | minutes passed: 0 | now in: trading_square, at doors
        the narrator is given: 'You sense magic coming from the ash quarterstaff on the ground. The ash quarterstaff is sensed, not seen: they do not know just where it lies or what it touches, and cannot reach it from where they stand.'
    Two's lists: the doors' line: 'the doors: tall oak doors with two iron handles Barred from the other side.' | on the ground: []
   [Two] I take the quarterstaff.
        page: ['[Nothing of that kind is within your reach here.]']
        rows: ['refused'] | minutes passed: 0 | now in: trading_square, at doors
   [One] I open my senses to magic.
        page: ['You sense magic coming from the ash quarterstaff on the ground.']
        rows: [] | minutes passed: 0 | now in: trading_square, at wine_cellar
        the narrator is given: 'You sense magic coming from the ash quarterstaff on the ground.'
    One's lists: the doors' line: 'the doors: tall oak doors with two iron handles Barred: the ash quarterstaff keeps it so.' | on the ground: ['ash quarterstaff (at the doors)']
######## 3. D38: Two draws a chalk door on the wall beside the doors and steps through
    walls Two could mark: [('the wall toward the wine cellar', 'unwarded', 'may be opened')]
   [Two] I step through the chalk door.
        page: ['[Lea stepped through the chalk door into the wine cellar.]']
        rows: ['moved', 'moved'] | minutes passed: 0 | now in: trading_square, at wine_cellar
    barred: True | the staff: on the ground at the doors, far face
    Two's lists: the doors' line: 'the doors: tall oak doors with two iron handles Barred: the ash quarterstaff keeps it so.' | on the ground: ['ash quarterstaff (at the doors)']
   [Two] I take the quarterstaff.
        page: ['- Now in the pack: ash quarterstaff.', '- No longer barred: the doors.']
        rows: ['gained', 'changed>freed'] | minutes passed: 0 | now in: trading_square, at wine_cellar
    barred: False | the staff: not on the ground
######## 4. D38 the other way: One, outside, bars the doors. Two, in the cellar, has the gift and draws a door on the wall toward the doors.
   [One] [One, outside] the staff through the handles
        page: ['Left at the doors: ash quarterstaff.', 'Barred: the doors. The ash quarterstaff keeps it so.']
        rows: ['left', 'changed>barred'] | minutes passed: 0 | now in: trading_square, at doors
   [Two] I travel to the adventurers' guild house.
        page: ['[The way through the doors is barred from the other side.]']
        rows: ['closed'] | minutes passed: 0 | now in: trading_square, at wine_cellar
    walls Two could mark: [('the wall toward the doors', 'unwarded', 'may be opened')]
   [Two] I step through the chalk door.
        page: ['[Lea stepped through the chalk door into the doors.]']
        rows: ['moved', 'moved'] | minutes passed: 0 | now in: trading_square, at doors
    barred: True | the staff: on the ground at the doors, near face
   [Two] I travel to the adventurers' guild house.
        page: []
        rows: [] | minutes passed: 5 | now in: guild_house, at (no part)
######## 5. D39: One, in the cellar, barred the doors from within; no other way out. One types a travel command.
   [One] [One, in the cellar] the staff through the handles
        page: ['Left at the doors: ash quarterstaff.', 'Barred: the doors. The ash quarterstaff keeps it so.']
        rows: ['left', 'changed>barred'] | minutes passed: 0 | now in: trading_square, at wine_cellar
   [One] I travel to the adventurers' guild house.
        page: ['The way through the doors is barred. The ash quarterstaff keeps it so.']
        rows: ['closed'] | minutes passed: 0 | now in: trading_square, at wine_cellar
    roads out of this town that fork: 2
   [One] I take the road that forks.
        page: ['The way through the doors is barred. The ash quarterstaff keeps it so.']
        rows: ['closed'] | minutes passed: 0 | now in: trading_square, at wine_cellar
   [One] I go back to the overturned cart on the road.
        page: ['The way through the doors is barred. The ash quarterstaff keeps it so.']
        rows: ['closed'] | minutes passed: 0 | now in: trading_square, at wine_cellar
    places on the map before the refused walk to the sight: 191 | after: 191
   [One] I look for an old shrine in the hills.
        page: ['The way through the doors is barred. The ash quarterstaff keeps it so.']
        rows: ['closed'] | minutes passed: 0 | now in: trading_square, at wine_cellar
    One pulls the staff free, then travels with one command:
   [One] I take the quarterstaff.
        page: ['Now in the pack: ash quarterstaff.', 'No longer barred: the doors.']
        rows: ['gained', 'changed>freed'] | minutes passed: 0 | now in: trading_square, at wine_cellar
   [One] I travel to the adventurers' guild house.
        page: []
        rows: [] | minutes passed: 5 | now in: guild_house, at (no part)
######## 6. D39: the same, with a known, usable coal chute. One travels without touching the staff.
   [One] [One, in the cellar] the staff through the handles
        page: ['Left at the doors: ash quarterstaff.', 'Barred: the doors. The ash quarterstaff keeps it so.']
        rows: ['left', 'changed>barred'] | minutes passed: 0 | now in: trading_square, at wine_cellar
   [One] I travel to the adventurers' guild house.
        page: []
        rows: [] | minutes passed: 5 | now in: guild_house, at (no part)
    barred: True | the staff: on the ground at the doors, far face
######## 7. D39: One's pack is full when One wants the staff back.
   [One] [One, in the cellar] the staff through the handles
        page: ['Left at the doors: ash quarterstaff.', 'Barred: the doors. The ash quarterstaff keeps it so.']
        rows: ['left', 'changed>barred'] | minutes passed: 0 | now in: trading_square, at wine_cellar
    in One's pack: 20 of 20
   [One] I take the quarterstaff.
        page: ['No room in your pack, so you leave ash quarterstaff where it lies.']
        rows: ['left', 'failed'] | minutes passed: 0 | now in: trading_square, at wine_cellar
   [One] I travel to the adventurers' guild house.
        page: ['The way through the doors is barred. The ash quarterstaff keeps it so.']
        rows: ['closed'] | minutes passed: 0 | now in: trading_square, at wine_cellar
   [One] I drop a dagger.
        page: ['Left here: copper dagger. Items left behind vanish after 3 days.']
        rows: ['left'] | minutes passed: 0 | now in: trading_square, at wine_cellar
   [One] I take the quarterstaff.
        page: ['Now in the pack: ash quarterstaff.', 'No longer barred: the doors.']
        rows: ['gained', 'changed>freed'] | minutes passed: 0 | now in: trading_square, at wine_cellar
   [One] I travel to the adventurers' guild house.
        page: []
        rows: [] | minutes passed: 5 | now in: guild_house, at (no part)
######## 8. D39: a character with neither ability, shut in from the OTHER side. One, outside, bars the doors; Two is in the cellar.
   [One] [One, outside] the staff through the handles
        page: ['Left at the doors: ash quarterstaff.', 'Barred: the doors. The ash quarterstaff keeps it so.']
        rows: ['left', 'changed>barred'] | minutes passed: 0 | now in: trading_square, at doors
    barred: True | the staff: on the ground at the doors, near face
    Two's lists: the doors' line: 'the doors: tall oak doors with two iron handles Barred from the other side.' | on the ground: []
   [Two] I travel to the adventurers' guild house.
        page: ['[The way through the doors is barred from the other side.]']
        rows: ['closed'] | minutes passed: 0 | now in: trading_square, at wine_cellar
   [Two] I go to the doors.
        page: ['[The way through the doors is barred from the other side.]']
        rows: ['closed'] | minutes passed: 0 | now in: trading_square, at wine_cellar
   [Two] I take the quarterstaff.
        page: ['[Nothing of that kind is within your reach here.]']
        rows: ['refused'] | minutes passed: 0 | now in: trading_square, at wine_cellar
   [Two] I throw my shoulder against the doors until they give.
        page: ['[Your action could not be settled. Nothing was spent or moved.]']
        rows: ['refused'] | minutes passed: 0 | now in: trading_square, at wine_cellar
   [Two] I look for an old shrine in the hills.
        page: ['[The way through the doors is barred from the other side.]']
        rows: ['closed'] | minutes passed: 0 | now in: trading_square, at wine_cellar
    a part named into being: the coal hatch | depth 2 | linked to ['wine_cellar'] | joins the open place: False
   [Two] I go to the coal hatch.
        page: []
        rows: ['moved'] | minutes passed: 5 | now in: trading_square, at coal_hatch
   [Two] I travel to the adventurers' guild house.
        page: ['[The way through the doors is barred from the other side.]']
        rows: ['closed'] | minutes passed: 0 | now in: trading_square, at coal_hatch
    four days later: barred: True | the staff: on the ground at the doors, near face
   [Two] I travel to the adventurers' guild house.
        page: ['[The way through the doors is barred from the other side.]']
        rows: ['closed'] | minutes passed: 0 | now in: trading_square, at coal_hatch
    One, outside, takes the staff back:
   [One] I take the quarterstaff.
        page: ['Now in the pack: ash quarterstaff.', 'No longer barred: the doors.']
        rows: ['gained', 'changed>freed'] | minutes passed: 0 | now in: trading_square, at doors
   [Two] I travel to the adventurers' guild house.
        page: []
        rows: [] | minutes passed: 6 | now in: guild_house, at (no part)
######## 9. D39: the same, with a coal chute Two does not know of; then one Two knows of that is blocked by crates
   [One] [One, outside] the staff through the handles
        page: ['Left at the doors: ash quarterstaff.', 'Barred: the doors. The ash quarterstaff keeps it so.']
        rows: ['left', 'changed>barred'] | minutes passed: 0 | now in: trading_square, at doors
   [Two] I travel to the adventurers' guild house.
        page: ['[The way through the doors is barred from the other side.]']
        rows: ['closed'] | minutes passed: 0 | now in: trading_square, at wine_cellar
   [One] [One, outside] the staff through the handles
        page: ['Left at the doors: ash quarterstaff.', 'Barred: the doors. The ash quarterstaff keeps it so.']
        rows: ['left', 'changed>barred'] | minutes passed: 0 | now in: trading_square, at doors
   [Two] I travel to the adventurers' guild house.
        page: ['[The way through the doors is barred from the other side.]']
        rows: ['closed'] | minutes passed: 0 | now in: trading_square, at wine_cellar
   [Two] I go to the coal chute.
        page: ['[The way to the coal chute is blocked; it should be passable again in about 24 hours.]']
        rows: ['closed'] | minutes passed: 0 | now in: trading_square, at wine_cellar
   [Two] I drag the crates out of the coal chute.
        page: ['[The coal chute is cleared now.]']
        rows: ['changed>cleared'] | minutes passed: 5 | now in: trading_square, at wine_cellar
   [Two] I travel to the adventurers' guild house.
        page: []
        rows: [] | minutes passed: 5 | now in: guild_house, at (no part)
    barred: True | the staff: on the ground at the doors, near face
######## 10. Nothing kept shut: travel from the cellar is as it is today, also when the doors are plainly blocked
   [One] I travel to the adventurers' guild house.
        page: []
        rows: [] | minutes passed: 5 | now in: guild_house, at (no part)
   [One] I go to the doors.
        page: ['The way to the doors is blocked; it should be passable again in about 24 hours.']
        rows: ['closed'] | minutes passed: 0 | now in: trading_square, at wine_cellar
   [One] I travel to the adventurers' guild house.
        page: []
        rows: [] | minutes passed: 5 | now in: guild_house, at (no part)
```

## Output of `s4a_3_beside.py` (stage 4a alone)

```text
######## E. One bars the doors from outside; Two, in the cellar, names a spring beside the cellar, walks to it, and tries
   [One] [One, outside] the staff through the handles
        page: ['Left at the doors: ash quarterstaff.', 'Barred: the doors. The ash quarterstaff keeps it so.']
        rows: ['left', 'changed>barred'] | minutes passed: 0 | now in: trading_square, at doors
    the spring: depth 1 | linked to ['wine_cellar'] | inside the doors: ['cold_spring', 'wine_cellar']
   [Two] I go to the cold spring.
        page: []
        rows: ['moved'] | minutes passed: 5 | now in: trading_square, at cold_spring
    Two's lists: the doors' line: 'the doors: tall oak doors with two iron handles Barred from the other side.' | on the ground: []
   [Two] I take the quarterstaff.
        page: ['[Nothing of that kind is within your reach here.]']
        rows: ['refused'] | minutes passed: 0 | now in: trading_square, at cold_spring
    barred: True | the staff: on the ground at the doors, near face
   [Two] I travel to the adventurers' guild house.
        page: ['[The way through the doors is barred from the other side.]']
        rows: ['closed'] | minutes passed: 0 | now in: trading_square, at cold_spring
```

## Output of `s4a_4_review.py` (stage 4a alone)

```text
######## A. Two plain staffs: one keeps the doors barred, one lies at the barrel
  -- listed first: the barring staff
   [set up] page: ['Left at the doors: ash quarterstaff.', 'Barred: the doors. The ash quarterstaff keeps it so.']
        rows: ['left', 'changed>barred']
    ground: [('ash quarterstaff', 1, 'doors'), ('ash quarterstaff', 1, 'barrel')] | barred: True
   [I take the quarterstaff at the barrel.] page: ['Now in the pack: ash quarterstaff.', '[scene 1]']
        rows: ['gained']
    ground: [('ash quarterstaff', 1, 'doors')] | barred: True
  -- listed first: the barrel staff
   [set up] page: ['Left at the doors: ash quarterstaff.', 'Barred: the doors. The ash quarterstaff keeps it so.']
        rows: ['left', 'changed>barred']
    ground: [('ash quarterstaff', 1, 'barrel'), ('ash quarterstaff', 1, 'doors')] | barred: True
   [I take the quarterstaff at the barrel.] page: ['Now in the pack: ash quarterstaff.', '[scene 2]']
        rows: ['gained']
    ground: [('ash quarterstaff', 1, 'doors')] | barred: True
   [set up again] page: ['Left at the doors: ash quarterstaff.', 'Barred: the doors. The ash quarterstaff keeps it so.']
        rows: ['left', 'changed>barred']
   [I take the quarterstaff.] page: ['Now in the pack: ash quarterstaff.', '[scene 3]']
        rows: ['gained']
   [I take the cup at the barrel.] page: ['[scene 4]']
        rows: []
    ground: [('ash quarterstaff', 1, 'doors')] | barred: True
######## B. One torch of a pile of five on the ground is placed to keep a dark tunnel lit
   [the tunnel dark; a pile of five torches, in the open] page: []
        rows: ['changed>dark']
   [one torch hung to light the tunnel] page: ['Now at the old tunnel: torch.', 'Lit: the old tunnel. The torch keeps it so.']
        rows: ['left', 'changed>lit']
    the four: the same id: True | the same minute: True | at a part: False
    ground: [('torch', 4, '-'), ('torch', 1, 'old_tunnel')] | the tunnel: {'lit': 1080}
   [I take the torches.] page: ['Now in the pack: torch x4.', '[scene 5]']
        rows: ['gained']
   [I take the torch at the old tunnel.] page: ['Now in the pack: torch.', 'No longer lit: the old tunnel. Dark again: the old tunnel.', '[scene 6]']
        rows: ['gained', 'changed>freed']
    ground: [] | the tunnel: {'dark': 0}
######## C. A broken pole is put through the handles
   [a broken pole lies here] page: []
        rows: []
   [the broken pole through the handles] refused by the engine: a thing that is not whole keeps nothing
   [the broken pole leaned at the doors] page: ['Now at the doors: the boat pole.']
        rows: ['left']
    barred: False | the pole: broken | at: doors
   [the pole mended where it lies] page: []
        rows: []
    barred: False
######## D. A chute nobody has found joins the cellar to a yard; the doors are barred from outside
   [the staff through the handles, from outside] page: ['Left at the doors: ash quarterstaff.', 'Barred: the doors. The ash quarterstaff keeps it so.']
        rows: ['left', 'changed>barred']
   [I go to the yard.] page: ['The way through the doors is barred from the other side.']
        rows: ['closed']
    now at: wine_cellar
   [I travel on.] page: ['The way through the doors is barred from the other side.']
        rows: ['closed']
    now in: trading_square
   [(the chute is found) I go to the yard.] page: []
        rows: ['moved']
    now at: yard
######## E. A loose pole is chosen; it is gone, and another is made under the same ref; the choice is then carried out
   [a boat pole lies here] page: []
        rows: []
   [the pole is gone; another is made] page: []
        rows: []
    the same ref: True | instance numbers: 1 2
   [the earlier choice is carried out] page: []
        rows: []
    the transfer: none gone | the new pole: here
######## F. A bar on doors with nothing beyond them
   [the staff through the handles] refused by the engine: nothing lies beyond that part: no way across it to shut
    barred: False | ground: []
######## G. A loose torch and a full pack
   [a loose torch; the pack full] page: []
        rows: []
   [I take the torch.] page: ['No room in your pack, so you leave the torch where it lies.']
        rows: ['failed']
    loose things here: [('the torch', 'here')]
######## H. One staff keeps the doors barred (no end) and lit (eight hours), attached in either order
   [barred, then lit] page: ['Left at the doors: ash quarterstaff.', 'Barred: the doors. The ash quarterstaff keeps it so.', 'Lit: the doors. The ash quarterstaff keeps it so.']
        rows: ['left', 'changed>barred', 'changed>lit']
    holds_until: 0 | ten days on it keeps (does not age): True
   [lit, then barred] page: ['Left at the doors: ash quarterstaff.', 'Lit: the doors. The ash quarterstaff keeps it so.', 'Barred: the doors. The ash quarterstaff keeps it so.']
        rows: ['left', 'changed>lit', 'changed>barred']
    holds_until: 0 | ten days on it keeps (does not age): True
```

## Output of `s4a_5_handoff.py` (stage 4a alone)

```text
######## R1. "I set down the lamp.", the reader naming no thing; raw griffon down in the pack
   [raw griffon down in the pack] page: []
        rows: []
   [I set down the lamp.] page: ['Left here: raw griffon down. Items left behind vanish after 3 days.', '[scene 1]']
        rows: ['left']
   [I set down the raw griffon down.] page: ["You aren't carrying that."]
        rows: ['refused']
    in the pack: [] | on the ground: ['raw griffon down']
######## R2. One torch, then two, taken from one box lot into a full pack
   [five torches in the box; the pack full] page: []
        rows: []
   [I take 1 from the item box.] page: ['No room in your pack, so you leave torch on the ground here.', 'Took from the item box: torch.']
        rows: ['left']
   [I take 2 from the item box.] page: ['No room in your pack, so you leave torch x2 on the ground here.', 'Took from the item box: torch x2.']
        rows: ['left']
    ground: [(1, True), (2, False)] | piles sharing an id: 0
######## R3. A brace through the handles and a spare leaning at the same face of the same doors; each phrase on a fresh map
  -- listed first: the brace
   [the brace and the spare] page: ['Left at the doors: ash quarterstaff.', 'Barred: the doors. The ash quarterstaff keeps it so.', 'Left at the doors: ash quarterstaff.']
        rows: ['left', 'changed>barred', 'left']
   [I take the quarterstaff.] page: ['Now in the pack: ash quarterstaff.', '[scene 2]']
        rows: ['gained']
    left lying: ['brace'] | barred: True
  -- listed first: the brace
   [the brace and the spare] page: ['Left at the doors: ash quarterstaff.', 'Barred: the doors. The ash quarterstaff keeps it so.', 'Left at the doors: ash quarterstaff.']
        rows: ['left', 'changed>barred', 'left']
   [I take the quarterstaff from the handles.] page: ['Now in the pack: ash quarterstaff.', 'No longer barred: the doors.', '[scene 3]']
        rows: ['gained', 'changed>freed']
    left lying: ['spare'] | barred: False
  -- listed first: the spare
   [the brace and the spare] page: ['Left at the doors: ash quarterstaff.', 'Left at the doors: ash quarterstaff.', 'Barred: the doors. The ash quarterstaff keeps it so.']
        rows: ['left', 'left', 'changed>barred']
   [I take the quarterstaff.] page: ['Now in the pack: ash quarterstaff.', '[scene 4]']
        rows: ['gained']
    left lying: ['brace'] | barred: True
  -- listed first: the spare
   [the brace and the spare] page: ['Left at the doors: ash quarterstaff.', 'Left at the doors: ash quarterstaff.', 'Barred: the doors. The ash quarterstaff keeps it so.']
        rows: ['left', 'left', 'changed>barred']
   [I take the quarterstaff from the handles.] page: ['Now in the pack: ash quarterstaff.', 'No longer barred: the doors.', '[scene 5]']
        rows: ['gained', 'changed>freed']
    left lying: ['spare'] | barred: False
######## R3b. A staff barring the doors and a staff at the barrel, in either order; the cup at the barrel, then the quarterstaff
  -- listed first: the barring staff
   [the two staffs] page: ['Left at the doors: ash quarterstaff.', 'Barred: the doors. The ash quarterstaff keeps it so.', 'Left at the barrel: ash quarterstaff.']
        rows: ['left', 'changed>barred', 'left']
   [I take the cup at the barrel.] page: ['[scene 6]']
        rows: []
    left lying: ['the barring staff', 'the barrel staff'] | barred: True
   [I take the quarterstaff.] page: ['Now in the pack: ash quarterstaff.', '[scene 7]']
        rows: ['gained']
    left lying: ['the barring staff'] | barred: True
  -- listed first: the barrel staff
   [the two staffs] page: ['Left at the barrel: ash quarterstaff.', 'Left at the doors: ash quarterstaff.', 'Barred: the doors. The ash quarterstaff keeps it so.']
        rows: ['left', 'left', 'changed>barred']
   [I take the cup at the barrel.] page: ['[scene 8]']
        rows: []
    left lying: ['the barrel staff', 'the barring staff'] | barred: True
   [I take the quarterstaff.] page: ['Now in the pack: ash quarterstaff.', '[scene 9]']
        rows: ['gained']
    left lying: ['the barring staff'] | barred: True
  -- two staffs that hold nothing, one leaning at the doors and one at the barrel (D44's question)
   [one leaned at the doors, one at the barrel] page: ['Left at the doors: ash quarterstaff.', 'Left at the barrel: ash quarterstaff.']
        rows: ['left', 'left']
   [I take the quarterstaff.] page: ['Which one: the ash quarterstaff at the doors, or the ash quarterstaff at the barrel?']
        rows: ['refused']
   [I take the quarterstaff at the barrel.] page: ['Now in the pack: ash quarterstaff.', '[scene 10]']
        rows: ['gained']
    left lying: ['the one at the doors']
######## R5. Salt, a lantern and a staff, each put to keep a dark tunnel lit
   [the tunnel dark; the salt at hand] page: []
        rows: ['changed>dark']
   [the salt put to keep the tunnel lit] refused by the engine: salt is not a thing that can keep a part lit
    the tunnel: {'dark': 0}
   [the tunnel dark; the lantern at hand] page: []
        rows: ['changed>dark']
   [the lantern put to keep the tunnel lit] page: ['Now at the old tunnel: the lantern.', 'Lit: the old tunnel. The lantern keeps it so.']
        rows: ['left', 'changed>lit']
    the tunnel: {'lit': 1080}
   [the tunnel dark; the staff at hand] page: []
        rows: ['changed>dark']
   [the staff put to keep the tunnel lit] refused by the engine: ash quarterstaff is not a thing that can keep a part lit
    the tunnel: {'dark': 0}
######## R8. "I pick up the silverleaf, then drop the brooch", the passage lost
   [silverleaf lies at the doors] page: []
        rows: []
   passage written: page ['Now in the pack: silverleaf.', '[scene 11]', "You aren't carrying that.", "Parth has an adventurers' guild. A badge from the hall costs 3 silver. Only those who wear one can take a contract from "]
    in the pack: ['silverleaf']
   [silverleaf lies at the doors] page: []
        rows: []
   passage lost: page ['Now in the pack: silverleaf.', "You aren't carrying that.", "Parth has an adventurers' guild. A badge from the hall costs 3 silver. Only those who wear one can take a contract from "]
    in the pack: ['silverleaf']
```

## Output of `s4_1_walkthrough.py`

```text
scene set: committed | the first character wears: {'main_hand': 'ash quarterstaff'} | the staff's id: 469f45b1 | the second character stands at: wine_cellar
what the act's model would be shown for the slide line: ['f1 the doors: tall oak doors with two iron handles', 'f2 the wine cellar: a cold cellar behind the doors', 'i1 ash quarterstaff (worn, main hand)']
== [player] I slide my quarterstaff through the two handles to keep the doors shut.
   operation: committed | failure: -
   page: [('ledger', 'Left at the doors: ash quarterstaff.'), ('ledger', 'Barred: the doors. The ash quarterstaff keeps it so.')]
   rows: [{'kind': 'left', 'of': 'player', 'cause': 'set_down', 'shown': 'Left at the doors: ash quarterstaff.'}, {'kind': 'changed', 'of': 'player', 'to': 'barred', 'shown': 'Barred: the doors. The ash quarterstaff keeps it so.'}]
   the narrator is told: THE GAME HAS DECIDED: the attempt was resolved. Show only what is established and nothing beyond it. WHAT IS DIFFERENT NOW (real from now on; show it): The ash quarterstaff is at the doors now. Barred: the doors. The ash quarterstaff keeps it so.
   the staff: on the ground: {'minute': 600, 'part': 'doors', 'face': 'near', 'placed': 1, 'holds_until': 0}
   the doors: causes [('barred', 'ash quarterstaff', 'face near', 'placed', 1, 'until', 0)] | plain {} | now {'barred': 0} | way shut: True | the part itself open: True
   what the first character's own list shows now: ['f1 the doors: tall oak doors with two iron handles Barred: the ash quarterstaff keeps it so.', 'f2 the wine cellar: a cold cellar behind the doors', 'i1 ash quarterstaff (on the ground, at the doors)']
== the game closed and opened again
   the staff: on the ground: {'minute': 600, 'part': 'doors', 'face': 'near', 'placed': 1, 'holds_until': 0}
   the doors: causes [('barred', 'ash quarterstaff', 'face near', 'placed', 1, 'until', 0)] | plain {} | now {'barred': 0} | way shut: True | the part itself open: True
what the second character's own list shows: ['f1 the doors: tall oak doors with two iron handles Barred from the other side.', 'f2 the wine cellar: a cold cellar behind the doors']
== [guest] I go to the doors.
   operation: committed | failure: -
   page: ['[The way through the doors is barred from the other side.]']
   rows: [{'kind': 'closed', 'of': 'guest'}]
   the second character now stands at: wine_cellar
== [guest] I take the quarterstaff.
   operation: committed | failure: -
   page: ['[Nothing of that kind is within your reach here.]']
   rows: [{'kind': 'refused', 'of': 'guest'}]
   the staff: on the ground: {'minute': 600, 'part': 'doors', 'face': 'near', 'placed': 1, 'holds_until': 0}
   the doors: causes [('barred', 'ash quarterstaff', 'face near', 'placed', 1, 'until', 0)] | plain {} | now {'barred': 0} | way shut: True | the part itself open: True
== [player] [first] I go down to the wine cellar.
   operation: committed | failure: -
   page: [('note', 'The way through the doors is barred. The ash quarterstaff keeps it so.')]
   rows: [{'kind': 'moved', 'of': 'player'}, {'kind': 'closed', 'of': 'player'}]
   the first character now stands at: doors
== [player] I pile the crates against the doors.
   operation: committed | failure: -
   page: [('note', 'The doors is blocked now, for a while.')]
   rows: [{'kind': 'changed', 'to': 'blocked'}]
   the narrator is told: THE GAME HAS DECIDED: the attempt was resolved. Show only what is established and nothing beyond it. WHAT IS DIFFERENT NOW (real from now on; show it): The doors is blocked now, for a while.
   the staff: on the ground: {'minute': 600, 'part': 'doors', 'face': 'near', 'placed': 1, 'holds_until': 0}
   the doors: causes [('barred', 'ash quarterstaff', 'face near', 'placed', 1, 'until', 0)] | plain {'blocked': 2050} | now {'blocked': 2050, 'barred': 0} | way shut: True | the part itself open: False
== [player] I heave the doors open.
   operation: committed | failure: -
   page: [('note', 'Your action could not be settled. Nothing was spent or moved.')]
   rows: [{'kind': 'refused', 'of': 'player'}]
   the narrator is told: WHAT DID NOT HAPPEN (the game refused it; never show it happening): the doors: state opened.
   the staff: on the ground: {'minute': 600, 'part': 'doors', 'face': 'near', 'placed': 1, 'holds_until': 0}
   the doors: causes [('barred', 'ash quarterstaff', 'face near', 'placed', 1, 'until', 0)] | plain {'blocked': 2050} | now {'blocked': 2050, 'barred': 0} | way shut: True | the part itself open: False
== [player] I pull the quarterstaff free.
   operation: committed | failure: -
   page: [('ledger', 'Now in the pack: ash quarterstaff.'), ('ledger', 'No longer barred: the doors. The way to the doors is blocked; it should be passable again in about 24 hours.')]
   rows: [{'kind': 'gained', 'of': 'player', 'shown': 'Now in the pack: ash quarterstaff.'}, {'kind': 'changed', 'of': 'player', 'to': 'freed', 'shown': 'No longer barred: the doors. The way to the doors is blocked; it should be passable again in about 24 hours.'}]
   the narrator is told: The player picks up ash quarterstaff. No longer barred: the doors. The way to the doors is blocked; it should be passable again in about 24 hours.
   the staff: in the first's pack
   the doors: causes [] | plain {'blocked': 2050} | now {'blocked': 2050} | way shut: False | the part itself open: False
== [guest] I go to the doors.
   operation: committed | failure: -
   page: ['[The way to the doors is blocked; it should be passable again in about 24 hours.]']
   rows: [{'kind': 'closed', 'of': 'guest'}]
== [player] I drag the crates clear of the doors.
   operation: committed | failure: -
   page: [('note', 'The doors is cleared now.')]
   rows: [{'kind': 'changed', 'to': 'cleared'}]
   the narrator is told: THE GAME HAS DECIDED: the attempt was resolved. Show only what is established and nothing beyond it. WHAT IS DIFFERENT NOW (real from now on; show it): The doors is cleared now.
   the staff: in the first's pack
   the doors: causes [] | plain {} | now {} | way shut: False | the part itself open: True
what the act's model would be shown for the lean line: ['f1 the doors: tall oak doors with two iron handles', 'f2 the wine cellar: a cold cellar behind the doors', 'i1 ash quarterstaff (in your pack)']
== [player] I lean my quarterstaff beside the doors.
   operation: committed | failure: -
   page: [('ledger', 'Left at the doors: ash quarterstaff.')]
   rows: [{'kind': 'left', 'of': 'player', 'cause': 'set_down', 'shown': 'Left at the doors: ash quarterstaff.'}]
   the narrator is told: THE GAME HAS DECIDED: the attempt to lean WORKS. Show only what is established and nothing beyond it. WHAT IS DIFFERENT NOW (real from now on; show it): The ash quarterstaff is at the doors now.
   the staff: on the ground: {'minute': 620, 'part': 'doors', 'face': 'near', 'placed': 2}
   the doors: causes [] | plain {} | now {} | way shut: False | the part itself open: True
== the game closed and opened again, after the lean
   the staff: on the ground: {'minute': 620, 'part': 'doors', 'face': 'near', 'placed': 2}
   the doors: causes [] | plain {} | now {} | way shut: False | the part itself open: True
   what the second character's list shows, from the cellar: ['f1 the doors: tall oak doors with two iron handles', 'f2 the wine cellar: a cold cellar behind the doors', 'i1 ash quarterstaff (on the ground, at the doors)']
== [guest] I go to the doors.
   operation: committed | failure: -
   page: []
   rows: [{'kind': 'moved', 'of': 'guest'}]
   the second character now stands at: doors
   what the second character's list shows now: ['f1 the doors: tall oak doors with two iron handles', 'f2 the wine cellar: a cold cellar behind the doors', 'i1 ash quarterstaff (on the ground, at the doors)']
== [guest] I take the quarterstaff.
   operation: committed | failure: -
   page: ['- Now in the pack: ash quarterstaff.']
   rows: [{'kind': 'gained', 'of': 'guest', 'shown': 'Now in the pack: ash quarterstaff.'}]
   the narrator is told: The player picks up ash quarterstaff.
   the staff: in the guest's pack
   the doors: causes [] | plain {} | now {} | way shut: False | the part itself open: True
reads of a part with causes that passed no store (call sites still to change): []
```

## Output of `s4_3_second_entrance.py`

```text
######## S1. Barred from within. The first character stands in the cellar; the second stands in the open place, outside.
   [player] I slide my quarterstaff through the two handles to keep the doors shut.  ->  committed; page ['Left at the doors: ash quarterstaff.', 'Barred: the doors. The ash quarterstaff keeps it so.']; now stands at: wine_cellar
      the staff: on the ground {'part': 'doors', 'face': 'far', 'placed': 1, 'holds_until': 0} | the doors' way shut: True | causes: [('barred', 'far')]
   [guest] is shown: ['the doors: tall oak doors with two iron handles Barred from the other side.']
   [guest] I go to the doors.  ->  committed; page []; now stands at: doors
   [guest] I take the quarterstaff.  ->  committed; page ['[Nothing of that kind is within your reach here.]']; now stands at: doors
   [guest] I go to the wine cellar.  ->  committed; page ['[The way through the doors is barred from the other side.]']; now stands at: doors
   [guest] I take the quarterstaff.  ->  committed; page ['[Nothing of that kind is within your reach here.]']; now stands at: doors
   [guest] is shown: ['the doors: tall oak doors with two iron handles Barred from the other side.']
   [guest] I go to the coal chute.  ->  committed; page []; now stands at: coal_chute
   [guest] I take the quarterstaff.  ->  committed; page ['[Nothing of that kind is within your reach here.]']; now stands at: coal_chute
   [guest] I go to the wine cellar.  ->  committed; page []; now stands at: wine_cellar
   [guest] is shown: ['the doors: tall oak doors with two iron handles Barred: the ash quarterstaff keeps it so.', 'ash quarterstaff (on the ground, at the doors)']
   [guest] I take the quarterstaff.  ->  committed; page ['- Now in the pack: ash quarterstaff.', '- No longer barred: the doors.']; now stands at: wine_cellar
      the staff: in the guest's pack | the doors' way shut: False | causes: []
   [guest] I go to the doors.  ->  committed; page []; now stands at: doors
######## S2. The same, but the second character says 'I go to the wine cellar' from the open place, never trying the doors.
   [player] I slide my quarterstaff through the two handles to keep the doors shut.  ->  committed; page ['Left at the doors: ash quarterstaff.', 'Barred: the doors. The ash quarterstaff keeps it so.']; now stands at: wine_cellar
   [guest] I take the quarterstaff.  ->  committed; page ['[Nothing of that kind is within your reach here.]']; now stands at: (the open place)
   [guest] I go to the wine cellar.  ->  committed; page []; now stands at: wine_cellar
   [guest] I take the quarterstaff.  ->  committed; page ['- Now in the pack: ash quarterstaff.', '- No longer barred: the doors.']; now stands at: wine_cellar
      the staff: in the guest's pack | the doors' way shut: False | causes: []
######## S3. The mirror: barred from outside. The first character stands at the doors; the second stands in the cellar, inside.
   [player] I slide my quarterstaff through the two handles to keep the doors shut.  ->  committed; page ['Left at the doors: ash quarterstaff.', 'Barred: the doors. The ash quarterstaff keeps it so.']; now stands at: doors
      the staff: on the ground {'part': 'doors', 'face': 'near', 'placed': 1, 'holds_until': 0} | the doors' way shut: True | causes: [('barred', 'near')]
   [guest] is shown: ['the doors: tall oak doors with two iron handles Barred from the other side.']
   [guest] I go to the doors.  ->  committed; page ['[The way through the doors is barred from the other side.]']; now stands at: wine_cellar
   [guest] I take the quarterstaff.  ->  committed; page ['[Nothing of that kind is within your reach here.]']; now stands at: wine_cellar
   [guest] I go to the coal chute.  ->  committed; page []; now stands at: coal_chute
   [guest] I take the quarterstaff.  ->  committed; page ['- Now in the pack: ash quarterstaff.', '- No longer barred: the doors.']; now stands at: coal_chute
   [guest] I go to the doors.  ->  committed; page []; now stands at: doors
   [guest] is shown: ['the doors: tall oak doors with two iron handles', 'ash quarterstaff (in your pack)']
   [guest] I take the quarterstaff.  ->  committed; page []; now stands at: doors
      the staff: in the guest's pack | the doors' way shut: False | causes: []
reads of a part with causes that passed no store: []
```

## Output of `s4_2_edges.py`

```text
######## E1. a loose pole lying in the place keeps the doors barred (the other kind of thing)
   [I shove the boat pole through the handles of the doors.] -> committed
      page: ['Now at the doors: the boat pole.', 'Barred: the doors. The boat pole keeps it so.']
   the pole: ('here', 'part=doors', 'near', 2, 'holds_until', 0) | the doors: {'causes': [('barred', 'the boat pole', 'near', 2, 'stands')], 'plain': {}, 'now': {'barred': 0}, 'way shut': True}
   [I go to the wine cellar.] -> committed
      page: ['The way through the doors is barred. The boat pole keeps it so.']
   [I take the boat pole.] -> committed
      page: ['Now in hand: the boat pole.', 'No longer barred: the doors.']
   the pole: carried | the doors: {'causes': [], 'plain': {}, 'now': {}, 'way shut': False}
######## E2. a ruling that also marks the cellar, so it is rolled: the roll comes out partial (short form)
   [I slide my quarterstaff through the handles and chalk a mark on the cellar wall.] -> committed
      page: []
   the staff: worn | the doors: {} | the cellar: {'marked': 0}
######## E3. a ruling that also marks the cellar, so it is rolled: the roll comes out failure (short form)
   [I slide my quarterstaff through the handles and chalk a mark on the cellar wall.] -> committed
      page: ['Attempt: failure']
   the staff: worn | the doors: {} | the cellar: {}
######## E4. the doors cannot be got to (crates piled before them), and the staff is to be slid through
   [I slide my quarterstaff through the two handles to keep the doors shut.] -> committed
      page: ['Left at the doors: ash quarterstaff.', 'Barred: the doors. The ash quarterstaff keeps it so.']
   the staff: on the ground {'part': 'doors', 'face': 'near', 'placed': 1, 'holds_until': 0} | the doors: {'causes': [('barred', 'ash quarterstaff', 'near', 1, 'stands')], 'plain': {'blocked': 2040}, 'now': {'blocked': 2040, 'barred': 0}, 'way shut': True}
######## E5. the first character stands in the cellar and bars the doors from within
   [I slide my quarterstaff through the two handles to keep the doors shut.] -> committed
      page: ['Left at the doors: ash quarterstaff.', 'Barred: the doors. The ash quarterstaff keeps it so.']
   the staff: on the ground {'part': 'doors', 'face': 'far', 'placed': 1, 'holds_until': 0} | the doors: [('barred', 'ash quarterstaff', 'far', 1, 'stands')]
   [I go to the wine cellar.] -> committed
      page: ['The way through the doors is barred from the other side.']
   [I take the quarterstaff.] -> committed
      page: ['Nothing of that kind is within your reach here.']
######## E6. the staff and a pole both keep the doors barred; one is taken
   the doors: [('barred', 'ash quarterstaff', 'near', 2, 'stands'), ('barred', 'the boat pole', 'near', 3, 'stands')]
   [I take the quarterstaff.] -> committed
      page: ['Now in the pack: ash quarterstaff.', 'The ash quarterstaff is free. Still barred: the doors.']
   the doors: {'causes': [('barred', 'the boat pole', 'near', 3, 'stands')], 'plain': {}, 'now': {'barred': 0}, 'way shut': True}
   [I take the boat pole.] -> committed
      page: ['Now in hand: the boat pole.', 'No longer barred: the doors.']
   the doors: {'causes': [], 'plain': {}, 'now': {}, 'way shut': False}
######## E7. a writer forgets to clear the record: the staff is put back in the pack by a raw write; then the same staff is leaned there
   after the raw write. the staff: in the pack | the doors: {'causes': [('barred', 'ash quarterstaff', 'near', 1, 'DEAD')], 'plain': {}, 'now': {}, 'way shut': False}
   [I lean my quarterstaff beside the doors.] -> committed
      page: ['Left at the doors: ash quarterstaff.']
   the staff: on the ground {'part': 'doors', 'face': 'near', 'placed': 2} | the doors: {'causes': [('barred', 'ash quarterstaff', 'near', 1, 'DEAD')], 'plain': {}, 'now': {}, 'way shut': False}
   [I go to the wine cellar.] -> committed
      page: []
   the first character now stands at: wine_cellar
######## E8. the staff that bars the doors is leaned beside them instead, without being picked up
   shown to the act's model: ['ash quarterstaff (on the ground, at the doors)']
   [I draw the quarterstaff out and lean it beside the doors.] -> committed
      page: ['Now at the doors: ash quarterstaff.', 'No longer barred: the doors.']
   the staff: on the ground {'part': 'doors', 'face': 'near', 'placed': 2} | the doors: {'causes': [], 'plain': {}, 'now': {}, 'way shut': False}
######## E9. the pack is full when the staff is pulled free
   [I take the quarterstaff.] -> committed
      page: ['No room in your pack, so you leave ash quarterstaff where it lies.']
   the staff: on the ground {'part': 'doors', 'face': 'near', 'placed': 1, 'holds_until': 0} | the doors: {'causes': [('barred', 'ash quarterstaff', 'near', 1, 'stands')], 'plain': {}, 'now': {'barred': 0}, 'way shut': True}
######## E10. age and the cap: the staff bars the doors for five days; a pole bars the tunnel for forty, and ten more things are left there
   five days on. the staff: on the ground {'part': 'doors', 'face': 'near', 'placed': 2, 'holds_until': 0} | listed on the ground: ['ash quarterstaff']
   forty days on, ten things made. lying here: 7 | the pole among them: True | the tunnel: {'barred': 0} | the doors: {'barred': 0}
   the pole, set down plainly and left 31 days: seen lying here: False
######## E11. the lantern: a dark tunnel lit while a lantern hangs there, for eight hours at most
   [I hang my lantern from the hook at the tunnel's mouth.] -> committed
      page: ['Left at the old tunnel: the lantern.', 'Lit: the old tunnel. The lantern keeps it so.']
   the tunnel: {'causes': [('lit', 'the lantern', 'near', 2, 'stands')], 'plain': {'dark': 0}, 'now': {'lit': 1080}, 'way shut': False} | what the narrator's list of parts says: ['the old tunnel: a low tunnel behind the stalls Lit: the lantern keeps it so.']
   [I take the lantern.] -> committed
      page: ['Now in hand: the lantern.', 'No longer lit: the old tunnel. Dark again: the old tunnel.']
   the tunnel: {'dark': 0}
   [I hang my lantern from the hook at the tunnel's mouth.] -> committed
      page: ['Left at the old tunnel: the lantern.', 'Lit: the old tunnel. The lantern keeps it so.']
   hung again. lit until (hours from the first hanging): 8.1
   nine hours on. the tunnel: {'causes': [('lit', 'the lantern', 'near', 3, 'stands')], 'plain': {'dark': 0}, 'now': {'dark': 0}, 'way shut': False} | the lantern still hangs there: ('here', 'old_tunnel')
   [I take the lantern.] -> committed
      page: ['Now in hand: the lantern.']
######## E12. the operation that takes the staff fails after the move, and is rolled back
   [I take the quarterstaff. (a fault follows)] -> rolled_back, failure: RuntimeError: a fault after the move
      page: []
   the staff: on the ground {'part': 'doors', 'face': 'near', 'placed': 1, 'holds_until': 0} | the doors: {'causes': [('barred', 'ash quarterstaff', 'near', 1, 'stands')], 'plain': {}, 'now': {'barred': 0}, 'way shut': True}
######## E13. the pole that bars the doors is broken where it lies
   [I break the boat pole.] -> committed
      page: ['No longer barred: the doors.', 'the boat pole is broken now.']
   the pole: broken | the doors: {'causes': [], 'plain': {}, 'now': {}, 'way shut': False}
######## E14. a ruling that only says the doors are barred, and names no thing; features.yaml says a thing is optional for it
   [I slide my quarterstaff through the two handles to keep the doors shut.] -> committed
      page: ['The doors is barred now.']
   the staff: worn | the doors: {'causes': [], 'plain': {'barred': 0}, 'now': {'barred': 0}, 'way shut': False}
######## E15. a ruling that only says the doors are barred, and names no thing; features.yaml says a thing is required for it
   [I slide my quarterstaff through the two handles to keep the doors shut.] -> committed
      page: ['Your action could not be settled. Nothing was spent or moved.']
   the staff: worn | the doors: {'causes': [], 'plain': {}, 'now': {}, 'way shut': False}
######## E16. the die is made to raise if it is asked for; the slide line, then the lean line, each ruled as hard and at a cost
   [I slide my quarterstaff through the two handles to keep the doors shut.] -> committed
      page: ['Left at the doors: ash quarterstaff.', 'Barred: the doors. The ash quarterstaff keeps it so.']
   the staff: on the ground {'part': 'doors', 'face': 'near', 'placed': 1, 'holds_until': 0} | the doors: {'barred': 0} | rolls asked for: 0
   [I lean my quarterstaff beside the doors.] -> committed
      page: ['Left at the doors: ash quarterstaff.']
   the staff: on the ground {'part': 'doors', 'face': 'near', 'placed': 2} | the doors: {} | rolls asked for: 0
######## E17. no staff: crates are piled against the doors (a plain blocked state), and the first character walks to the cellar behind them
   [I go to the wine cellar.] -> committed
      page: []
   the first character now stands at: wine_cellar | the doors: {'causes': [], 'plain': {'blocked': 2040}, 'now': {'blocked': 2040}, 'way shut': False}
######## E18. the pole is moved to the doors, and the doors barred as a state that rests on that move, with no held_by; a thing is optional
   [I shove the boat pole through the handles of the doors.] -> committed
      page: ['Now at the doors: the boat pole.', 'The doors is barred now.']
   the pole: ('here', 'part=doors') | the doors: {'causes': [], 'plain': {'barred': 0}, 'now': {'barred': 0}, 'way shut': False}
   [I take the boat pole.] -> committed
      page: ['Now in hand: the boat pole.']
   the doors, the pole taken: {'causes': [], 'plain': {'barred': 0}, 'now': {'barred': 0}, 'way shut': False}
######## E19. the pole is moved to the doors, and the doors barred as a state that rests on that move, with no held_by; a thing is required
   [I shove the boat pole through the handles of the doors.] -> committed
      page: ['Now at the doors: the boat pole.']
   the pole: ('here', 'part=doors') | the doors: {'causes': [], 'plain': {}, 'now': {}, 'way shut': False}
######## E20. the line names the thing and no part: I shove the boat pole through the handles.
   [I shove the boat pole through the handles.] -> committed
      page: ['Your action could not be settled. Nothing was spent or moved.']
   the pole: here | the doors: {'causes': [], 'plain': {}, 'now': {}, 'way shut': False}
reads of a part with causes that passed no store (call sites still to change): []
```

## Output of `s4_4_cases.py`

```text
######## A. A ruling that moves a thing to a part the line does not name
   [I move the ivory plaque to the door.] -> committed
      page: ['Your action could not be settled. Nothing was spent or moved.', '[scene 1]']
      rows: [{'kind': 'refused', 'of': 'player'}]
      the narrator's GAME EVENT: GAME EVENT: WHAT DID NOT HAPPEN (the game refused it; never show it happening): the ivory plaque: moved.
      the plaque: here | at: (no part)
   [I move the ivory plaque to the slate slab.] -> committed
      page: ['Now at the slate slab: the ivory plaque.', '[scene 2]']
      rows: [{'kind': 'left', 'of': 'player', 'shown': 'Now at the slate slab: the ivory plaque.'}]
      the narrator's GAME EVENT: GAME EVENT: THE GAME HAS DECIDED: the attempt was resolved. Show only what is established and nothing beyond it. WHAT IS DIFFERENT NOW (real from now on; show it): The ivory plaque is at the slate slab now.
      the plaque: here | at: slate_slab
######## B. A crate used to reach a fixed lamp; then the crate is taken away
   the crate's tags: ['cover', 'heavy', 'container']
   [I push the crate under the wall lamp, climb up and light it.] -> committed
      page: ['Now at the wall lamp: the crate.', 'The wall lamp is lit now, for a while.', '[scene 3]']
      rows: [{'kind': 'left', 'of': 'player', 'shown': 'Now at the wall lamp: the crate.'}, {'kind': 'changed', 'to': 'lit'}]
      the narrator's GAME EVENT: GAME EVENT: THE GAME HAS DECIDED: the attempt was resolved. Show only what is established and nothing beyond it. WHAT IS DIFFERENT NOW (real from now on; show it): The crate is at the wall lamp now. The wall lamp is lit now, for a while.
      the lamp: plain {'lit': 1080} | causes [] | lit for (hours): 8.0 | the crate at: wall_lamp
   [I drag the crate over to the doors.] -> committed
      page: ['Now at the doors: the crate.', '[scene 4]']
      rows: [{'kind': 'left', 'of': 'player', 'shown': 'Now at the doors: the crate.'}]
      the narrator's GAME EVENT: GAME EVENT: THE GAME HAS DECIDED: the attempt was resolved. Show only what is established and nothing beyond it. WHAT IS DIFFERENT NOW (real from now on; show it): The crate is at the doors now.
      the lamp, the crate gone from under it: {'lit': 1080} | the crate at: doors
######## C1. doors -> cellar -> corridor, everything open, the staff leaning at the doors
   [I lean my quarterstaff beside the doors.] -> committed
      page: ['Left at the doors: ash quarterstaff.', '[scene 5]']
      rows: [{'kind': 'left', 'of': 'player', 'shown': 'Left at the doors: ash quarterstaff.'}]
      the narrator's GAME EVENT: GAME EVENT: THE GAME HAS DECIDED: the attempt to lean WORKS. Show only what is established and nothing beyond it. WHAT IS DIFFERENT NOW (real from now on; show it): The ash quarterstaff is at the doors now.
      the staff lies at: ('doors', 'near') | the doors' way shut: False
      standing at the open place: sees and can take the staff: True | walks: the doors: goes; the wine cellar: goes; the long corridor: goes
      standing at the doors: sees and can take the staff: True | walks: the wine cellar: goes; the long corridor: goes
      standing at the wine cellar: sees and can take the staff: True | walks: the doors: goes; the long corridor: goes
      standing at the long corridor: sees and can take the staff: True | walks: the doors: goes; the wine cellar: goes
      from the corridor, the game's own pick-up: ['Now in the pack: ash quarterstaff.', '[scene 6]']
######## C2. The same map with a coal chute into the cellar; the doors barred from within
   [I slide my quarterstaff through the two handles to keep the doors shut.] -> committed
      page: ['Left at the doors: ash quarterstaff.', 'Barred: the doors. The ash quarterstaff keeps it so.', '[scene 7]']
      rows: [{'kind': 'left', 'of': 'player', 'shown': 'Left at the doors: ash quarterstaff.'}, {'kind': 'changed', 'of': 'player', 'to': 'barred', 'shown': 'Barred: the doors. The ash quarterstaff keeps it so.'}]
      the narrator's GAME EVENT: GAME EVENT: THE GAME HAS DECIDED: the attempt was resolved. Show only what is established and nothing beyond it. WHAT IS DIFFERENT NOW (real from now on; show it): The ash quarterstaff is at the doors now. Barred: the doors. The ash quarterstaff keeps it so.
      the staff lies at: ('doors', 'far') | the doors' way shut: True
      standing at the open place: sees and can take the staff: False | walks: the doors: goes; the coal chute: goes; the wine cellar: goes; the long corridor: goes
      standing at the doors: sees and can take the staff: False | walks: the coal chute: goes; the wine cellar: stopped at the doors; the long corridor: stopped at the doors
      standing at the coal chute: sees and can take the staff: False | walks: the doors: goes; the wine cellar: goes; the long corridor: goes
      standing at the wine cellar: sees and can take the staff: True | walks: the doors: stopped at the wine cellar; the coal chute: goes; the long corridor: goes
      standing at the long corridor: sees and can take the staff: True | walks: the doors: stopped at the wine cellar; the coal chute: goes; the wine cellar: goes
######## D. A later turn after a reload: a second character who only looks, on each side
   -- the second character stands outside, in the open place. The first slid the staff from outside; the game was closed and opened.
      the engine holds: [('barred', 'ash quarterstaff', 'face near')] | the staff: ('feature:trading_square:doors', 'near')
      what an act of theirs could name: ['the doors: tall oak doors with two iron handles Barred: the ash quarterstaff keeps it so.', 'the wine cellar: a cold cellar behind the doors', 'the long corridor: a passage leading on from the cellar']
      a look: operation committed  | requests sent to the narrator: 1
        | THE PARTS OF THIS PLACE (real: the player knows of each; name no other part of it):
        |   - the doors: tall oak doors with two iron handles Barred: the ash quarterstaff keeps it so.
        |   - the wine cellar: a cold cellar behind the doors
        |   - the long corridor: a passage leading on from the cellar
        | LYING ON THE GROUND HERE: ash quarterstaff (at the doors)
        | GAME EVENT: The player looks closely, focusing on what their words ask about. Answer that directly first, from what can actually be seen: if they ask about the people, describe their peoples, looks and manner. Mention only the people relevant to what they are looking at.
      their page: ['[scene 9]']
   -- the second character stands inside, in the cellar. The first slid the staff from outside; the game was closed and opened.
      the engine holds: [('barred', 'ash quarterstaff', 'face near')] | the staff: ('feature:trading_square:doors', 'near')
      what an act of theirs could name: ['the doors: tall oak doors with two iron handles Barred from the other side.', 'the wine cellar: a cold cellar behind the doors', 'the long corridor: a passage leading on from the cellar']
      a look: operation committed  | requests sent to the narrator: 1
        | THE PARTS OF THIS PLACE (real: the player knows of each; name no other part of it):
        |   - the doors: tall oak doors with two iron handles Barred from the other side.
        |   - the wine cellar (where the player stands): a cold cellar behind the doors
        |   - the long corridor: a passage leading on from the cellar
        | GAME EVENT: The player looks closely, focusing on what their words ask about. Answer that directly first, from what can actually be seen: if they ask about the people, describe their peoples, looks and manner. Mention only the people relevant to what they are looking at.
      their page: ['[scene 11]']
```
