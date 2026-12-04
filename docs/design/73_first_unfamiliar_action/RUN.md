# Doc 73's design, run in a scratch copy, 2026-12-03

**Why.** The first draft of doc 73 went to a reviewer with pseudocode nobody had run, and the review found faults
a run would have shown at once. Since then the design is typed out and played before the document is written.

**On what.** A copy of the scratch build of builds B1 to B5 (the one doc 72b's `RUN.md` describes: the trial
branch's code at `7917f51` with docs 72a and 72b typed in), made in a folder outside the repository. Into it went
this design: 47 exact one-match replacements in twelve files, one function cut out, and 634 lines of
new source in three blocks. `RUN_CODE.md` has all of it. No game code differs between `7917f51` and the branch as
it stands `[measured: only documents changed]`.

**How.** Three scripts, run from the root of that copy with the test library's stand-in model. The stand-in
supplies every ruling. That is the stage's scope by the owner's ruling: the engine's half, given a correct ruling.
Rolls are forced only where a row says so. No model, no card, no game. Nothing ran in the worktree or the main
folder. The project's own tests were run separately, on copies of the same build: `SUITE.md`.

## What was played, and what it showed `[run]`

- `s4_1_walkthrough.py`: one save and two characters, each in a scene of their own, each step entered as the game
  enters it (the character's actor bound, and the save's rows theirs). Nine steps: the table W1 to W9 of doc 73,
  section 6. The game is closed and opened twice in it: after the slide (W2), and after the lean (W8).
- `s4_3_second_entrance.py`: one doorway with a second entrance, three ways: the table S1 to S3 there.
- `s4_2_edges.py`: nineteen cases, each in a fresh campaign: the table E1 to E19 there. The script numbers the
  cases itself as it prints them; the comments in its source count the two-form cases once, so their numbers
  differ.

Every row came out as the design says. The owner's two lines, with a correct ruling supplied for each:

- **The slide line.** The staff leaves the main hand and lies at the doors under its own id. The doors' way is
  shut by one cause tied to that placing. It is so after the game is closed and opened. A second character in
  the cellar is turned back, is told only that the doors are barred from the other side, and cannot find the
  staff. The first character takes it by the ordinary pick-up, and in that one operation the cause is gone and a
  separate blockage is still there.
- **The lean line.** The staff leaves the pack and lies at the doors. No cause. The way is open. It is so after
  the game is closed and opened. The second character walks through and takes it.

## What the runs changed in the design `[run]`

1. **The rule for reach was wrong, and the owner's second entrance showed it.** The second draft said a thing is
   in reach when a route to it exists. With a way round, a route exists while the character still stands outside:
   they could have taken a staff through barred doors. Walking and reach are now two rules. A walk takes a
   shortest way and never a longer way round by itself. Seeing and taking are from where the character stands,
   and no walking is counted. All nineteen edge cases and the walk-through came out the same under the new rule;
   the second entrance came out as the owner set it down.
2. **A line said twice.** An act with no roll prints what changed as a note. The receipt had printed it already.
   The note now leaves out what a receipt has said.
3. **A row with no owner.** The row for a stopped walk named no character. It names the walker now.
4. **The second character's steps were not entered as the game enters them.** The script called their handlers
   bare. Their record was then saved into the first character's row. With the actor bound and the rows theirs,
   each character's record is their own. A fault of the script, not of the design.

The project's tests found five more, all mended in what `RUN_CODE.md` holds: `SUITE.md` has them.

In the rehearsal scripts, any read of a part with causes that passes no store is recorded. In these runs there
was none. Four callers of `now_of` were not reached by the runs and still pass no store (doc 73, section 8).

## What the runs do not show

- What the real model would rule for either line. Every ruling was supplied. That is milestone 4b of doc 73.
- A kept ruling read back with an item in it, "go deeper" from a part whose way is shut, the narrator's own list
  of parts for a second character, a thing hidden while it keeps a state, and a fight at barred doors.
- That the three builds can be built one at a time. The scratch copy has all of it at once.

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
######## E1. the longer form of the ruling, with a loose pole from the ground (the other kind of thing)
   [I shove the boat pole through the handles of the doors.] -> committed
      page: ['Now at the doors: the boat pole.', 'Barred: the doors. The boat pole keeps it so.']
   the pole: ('here', 'part=doors', 'near', 1, 'holds_until', 0) | the doors: {'causes': [('barred', 'the boat pole', 'near', 1, 'stands')], 'plain': {}, 'now': {'barred': 0}, 'way shut': True}
   [I go to the wine cellar.] -> committed
      page: ['The way through the doors is barred. The boat pole keeps it so.']
   [I take the boat pole.] -> committed
      page: ['Now in hand: the boat pole.', 'No longer barred: the doors.']
   the pole: carried | the doors: {'causes': [], 'plain': {}, 'now': {}, 'way shut': False}
######## E2. a ruling that also marks the cellar, so it is rolled: the roll comes out partial (short form)
   [I slide my quarterstaff through the handles and chalk a mark on the cellar wall.] -> committed
      page: []
   the staff: worn | the doors: {} | the cellar: {'marked': 0}
######## E3. a ruling that also marks the cellar, so it is rolled: the roll comes out partial (longer form)
   [I slide my quarterstaff through the handles and chalk a mark on the cellar wall.] -> committed
      page: []
   the staff: worn | the doors: {} | the cellar: {'marked': 0}
######## E4. a ruling that also marks the cellar, so it is rolled: the roll comes out failure (short form)
   [I slide my quarterstaff through the handles and chalk a mark on the cellar wall.] -> committed
      page: ['Attempt: failure']
   the staff: worn | the doors: {} | the cellar: {}
######## E5. a ruling that also marks the cellar, so it is rolled: the roll comes out failure (longer form)
   [I slide my quarterstaff through the handles and chalk a mark on the cellar wall.] -> committed
      page: ['Attempt: failure']
   the staff: worn | the doors: {} | the cellar: {}
######## E6. the doors cannot be got to (crates piled before them), and the staff is to be slid through
   [I slide my quarterstaff through the two handles to keep the doors shut.] -> committed
      page: ['Your action could not be settled. Nothing was spent or moved.']
   the staff: worn | the doors: {'causes': [], 'plain': {'blocked': 2040}, 'now': {'blocked': 2040}, 'way shut': False}
######## E7. the first character stands in the cellar and bars the doors from within
   [I slide my quarterstaff through the two handles to keep the doors shut.] -> committed
      page: ['Left at the doors: ash quarterstaff.', 'Barred: the doors. The ash quarterstaff keeps it so.']
   the staff: on the ground {'part': 'doors', 'face': 'far', 'placed': 1, 'holds_until': 0} | the doors: [('barred', 'ash quarterstaff', 'far', 1, 'stands')]
   [I go to the wine cellar.] -> committed
      page: ['The way through the doors is barred from the other side.']
   [I take the quarterstaff.] -> committed
      page: ['Nothing of that kind is within your reach here.']
######## E8. the staff and a pole both keep the doors barred; one is taken
   the doors: [('barred', 'ash quarterstaff', 'near', 1, 'stands'), ('barred', 'the boat pole', 'near', 2, 'stands')]
   [I take the quarterstaff.] -> committed
      page: ['Now in the pack: ash quarterstaff.', 'The ash quarterstaff is free. Still barred: the doors.']
   the doors: {'causes': [('barred', 'the boat pole', 'near', 2, 'stands')], 'plain': {}, 'now': {'barred': 0}, 'way shut': True}
   [I take the boat pole.] -> committed
      page: ['Now in hand: the boat pole.', 'No longer barred: the doors.']
   the doors: {'causes': [], 'plain': {}, 'now': {}, 'way shut': False}
######## E9. a writer forgets to clear the record: the staff is put back in the pack by a raw write; then the same staff is leaned there
   after the raw write. the staff: in the pack | the doors: {'causes': [('barred', 'ash quarterstaff', 'near', 1, 'DEAD')], 'plain': {}, 'now': {}, 'way shut': False}
   [I lean my quarterstaff beside the doors.] -> committed
      page: ['Left at the doors: ash quarterstaff.']
   the staff: on the ground {'part': 'doors', 'face': 'near', 'placed': 2} | the doors: {'causes': [('barred', 'ash quarterstaff', 'near', 1, 'DEAD')], 'plain': {}, 'now': {}, 'way shut': False}
   [I go to the wine cellar.] -> committed
      page: []
   the first character now stands at: wine_cellar
######## E10. the staff that bars the doors is leaned beside them instead, without being picked up
   shown to the act's model: ['ash quarterstaff (on the ground, at the doors)']
   [I draw the quarterstaff out and lean it beside the doors.] -> committed
      page: ['Now at the doors: ash quarterstaff.', 'No longer barred: the doors.']
   the staff: on the ground {'part': 'doors', 'face': 'near', 'placed': 2} | the doors: {'causes': [], 'plain': {}, 'now': {}, 'way shut': False}
######## E11. the pack is full when the staff is pulled free
   [I take the quarterstaff.] -> committed
      page: ['No room in your pack, so you leave ash quarterstaff where it lies.']
   the staff: on the ground {'part': 'doors', 'face': 'near', 'placed': 1, 'holds_until': 0} | the doors: {'causes': [('barred', 'ash quarterstaff', 'near', 1, 'stands')], 'plain': {}, 'now': {'barred': 0}, 'way shut': True}
######## E12. age and the cap: the staff bars the doors for five days; a pole bars the tunnel for forty, and ten more things are left there
   five days on. the staff: on the ground {'part': 'doors', 'face': 'near', 'placed': 1, 'holds_until': 0} | listed on the ground: ['ash quarterstaff']
   forty days on, ten things made. lying here: 7 | the pole among them: True | the tunnel: {'barred': 0} | the doors: {'barred': 0}
   the pole, set down plainly and left 31 days: seen lying here: False
######## E13. the lantern: a dark tunnel lit while a lantern hangs there, for eight hours at most
   [I hang my lantern from the hook at the tunnel's mouth.] -> committed
      page: ['Left at the old tunnel: the lantern.', 'Lit: the old tunnel. The lantern keeps it so.']
   the tunnel: {'causes': [('lit', 'the lantern', 'near', 1, 'stands')], 'plain': {'dark': 0}, 'now': {'lit': 1080}, 'way shut': False} | what the narrator's list of parts says: ['the old tunnel: a low tunnel behind the stalls Now lit.']
   [I take the lantern.] -> committed
      page: ['Now in hand: the lantern.', 'No longer lit: the old tunnel. Dark again: the old tunnel.']
   the tunnel: {'dark': 0}
   [I hang my lantern from the hook at the tunnel's mouth.] -> committed
      page: ['Left at the old tunnel: the lantern.', 'Lit: the old tunnel. The lantern keeps it so.']
   hung again. lit until (hours from the first hanging): 8.1
   nine hours on. the tunnel: {'causes': [('lit', 'the lantern', 'near', 2, 'stands')], 'plain': {'dark': 0}, 'now': {'dark': 0}, 'way shut': False} | the lantern still hangs there: ('here', 'old_tunnel')
   [I take the lantern.] -> committed
      page: ['Now in hand: the lantern.']
######## E14. the operation that takes the staff fails after the move, and is rolled back
   [I take the quarterstaff. (a fault follows)] -> rolled_back, failure: RuntimeError: a fault after the move
      page: []
   the staff: on the ground {'part': 'doors', 'face': 'near', 'placed': 1, 'holds_until': 0} | the doors: {'causes': [('barred', 'ash quarterstaff', 'near', 1, 'stands')], 'plain': {}, 'now': {'barred': 0}, 'way shut': True}
######## E15. the pole that bars the doors is broken where it lies
   [I break the boat pole.] -> committed
      page: ['No longer barred: the doors.', 'the boat pole is broken now.']
   the pole: broken | the doors: {'causes': [], 'plain': {}, 'now': {}, 'way shut': False}
######## E16. a ruling that only says the doors are barred, and names no thing; features.yaml says a thing is optional for it
   [I slide my quarterstaff through the two handles to keep the doors shut.] -> committed
      page: ['The doors is barred now.']
   the staff: worn | the doors: {'causes': [], 'plain': {'barred': 0}, 'now': {'barred': 0}, 'way shut': False}
######## E17. a ruling that only says the doors are barred, and names no thing; features.yaml says a thing is required for it
   [I slide my quarterstaff through the two handles to keep the doors shut.] -> committed
      page: ['Your action could not be settled. Nothing was spent or moved.']
   the staff: worn | the doors: {'causes': [], 'plain': {}, 'now': {}, 'way shut': False}
######## E18. the die is made to raise if it is asked for; the slide line, then the lean line, each ruled as hard and at a cost
   [I slide my quarterstaff through the two handles to keep the doors shut.] -> committed
      page: ['Left at the doors: ash quarterstaff.', 'Barred: the doors. The ash quarterstaff keeps it so.']
   the staff: on the ground {'part': 'doors', 'face': 'near', 'placed': 1, 'holds_until': 0} | the doors: {'barred': 0} | rolls asked for: 0
   [I lean my quarterstaff beside the doors.] -> committed
      page: ['Left at the doors: ash quarterstaff.']
   the staff: on the ground {'part': 'doors', 'face': 'near', 'placed': 2} | the doors: {} | rolls asked for: 0
######## E19. no staff: crates are piled against the doors (a plain blocked state), and the first character walks to the cellar behind them
   [I go to the wine cellar.] -> committed
      page: ['The way to the doors is blocked; it should be passable again in about 24 hours.']
   the first character now stands at: (the open place) | the doors: {'causes': [], 'plain': {'blocked': 2040}, 'now': {'blocked': 2040}, 'way shut': False}
reads of a part with causes that passed no store (call sites still to change): []
```
