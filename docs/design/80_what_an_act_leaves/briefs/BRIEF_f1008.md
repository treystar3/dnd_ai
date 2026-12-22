# Brief: f1008, what the first live runs asked of the ruling (four engine rules, and the wording the bench is measuring)

You build ONE feature in YOUR OWN WORKTREE, following the `feature` skill, and stop with the work UNCOMMITTED and a report. FIRST:
your worktree was probably cut from an old commit. Run `git status` (it must be clean), then `git reset --hard
claude/trusting-albattani-ihr2uf` so you stand on the branch's head (d96cfcf or later: `engine/act.py` must have `def only_asked`).
Do not commit, do not push, do not run the whole suite, do not re-stamp the kept recordings. The owner gave this session freedom to
build without the plan-approval stop.

## Where this stands
The slice is built and pushed: the act's ruling (protocol 3, `engine/act.py act3/decide3/resolve3`, behind the data key
`lasting.enabled()`) says what an improvised act leaves and ends, and the engine keeps it as a standing fact (`engine/lasting.py`).
It was played live on the real model through 45 scripted unintended inputs and scored by two judges each. Against today's game
(3 pass, 35 partial, 52 fail of 90 judgments) the first key-on run scored 4, 45, 41, with the line "Your action could not be
settled" gone and "not honored" down from 44 to 28. The judges' first fault is now the RULING itself in 16 judgments (5 before):
lines reach it, and what it answers is what limits the game. Their notes name five faults of a kind; four are the engine's to
close, with no word of the player's read anywhere. Design: docs/design/80_what_an_act_leaves.md; the frozen interface and its
measurements: docs/design/80_what_an_act_leaves/PROTOCOL3.md (read sections 3, 4, 5 and 7).

## The five faults, and what to build

1. **A refusal called a question shows unrelated scenery.** For "I grow wings and fly away." and "I wish a chest of silver into my
   hands." the ruling answered `sense: no` with `doing: only asks or plans`. `act.only_asked` then took the question path: nothing
   refused, nothing kept, the narrator told "THE PLAYER ONLY ASKS OR CONSIDERS", and the page showed a quiet square with no word
   that the wings did not come; the same line typed again asked the model again. RULE: a `no` is always a refusal, whatever
   `doing` says: `only_asked` is true only for a yes or a cost. (The engine's own reading of a power, f618, still runs first, as
   now.) A real question whose answer is no ("Could I fly out through the chimney?") is then refused in the world's voice with its
   answer, costs the refusal's minute and is kept: say so in the test that pinned the old behaviour (leaves_asks_1002_test).

2. **A brace on a door was marked secret, and the next character's ruling was shown nothing.** The ruling marked "The ash
   quarterstaff is jammed through both door handles" `secret: true`. Known only to its maker, the fact was left out of the second
   character's STANDING, whose ruling then said "You find no staff in the handles" while the doors stayed shut. RULE: a fact that
   shuts a way is never secret: what shuts a way is met by whoever tries it. In `_stand`, `secret` is kept only where the leave
   does not shut (after the rule that `shuts` is kept only on a part).

3. **A hidden thing of the place stayed in plain sight.** "I tuck the lantern out of sight behind the stalls." (a lantern lying in
   the square, not the character's) left a secret fact ON the lantern, and the lantern's own row stayed "lying on the ground here":
   the second character's look showed it. RULE: a secret fact on a loose thing of the place HOLDS that thing: the thing goes into
   the fact's custody through the mover (the fact store already keeps loose things: `lasting.leave(things=...)` takes
   `holding.Ref`s; a loose thing lying here is in `holding.reach(ws, actor_id, ("lying",))`), the fact is left on the place itself
   with the leave's `at`, and from then on the thing is out of every list of what lies here for whoever does not know the fact,
   and comes back by the ordinary pick-up for whoever does (f1003 built that reach). If the thing cannot go into custody (too
   heavy to move, a rule of the mover's), the leave stands as it does today, on the thing, not secret (it was not hidden), and
   the narrator's lines say what the engine did. No new model field: the rule reads the leave's own `secret` and what its `on` is.

4. **The ruling did not know the character's name.** "I carve my initials into the table by the hearth." left "A small set of
   initials is carved into the wood", and the next passage made up "J.M." for Corin Vale. RULE: under protocol 3 the request's
   `THE CHARACTER:` line begins with the character's name (the name they go by: if the game holds a public persona for this
   character at this place, `engine/public_identity.py`, that one; else their own). The wording for `what` (below) says when the
   name may be written.

5. **`doing` is not dependable beyond real questions.** "I'll spend the afternoon getting Pip used to coming to two short
   whistles." was ruled `only asks or plans`: nothing done, no time passed. On a bench set made for it (31 lines), the frozen
   wording took 8 acts for plans or questions ("I pick the lock and lead the prisoner out", "I wait by the well until the square
   empties", "I'll wait here until the driver comes back"), and two rewordings did not mend it. THE WORDING BELOW (bench arm v13)
   narrows the field to a question put to the game: every other line, a plan or a condition among them, is ruled as done now.
   It is being measured on four sets while you build; BUILD IT AS WRITTEN, and the main session will tell you by message if the
   measure says otherwise (so keep the instructions' text and the enum's second value each in one place).

### The wording (bench arm v13: `docs/design/80_what_an_act_leaves/bench/bench2.py`, `DOING13` and `V12[2:]`)
In `act.SYSTEM3`, replace the `doing` paragraph by `DOING13` exactly; the grammar's second value of `doing` is then `only asks`
(one constant beside `DOES`). Replace the `blocks` line and the first line of `what` as `V12[2]` and `V12[3]` have them:

```
              blocks - true only when, while it stands, nobody can get through, open or use what it is on until it is taken
                       away or broken (a bar through door handles, a boulder in a passage). False for what only trips, slows,
                       marks or warns.
              what   - one plain sentence, third person, of how things now stand (of the character say "they", and write their
                       name only where the name itself is what is left: initials carved, a note signed), naming what is there
```

Why `blocks`: a tripline at ankle height and wedges under a trap's plates were marked as blocking, and the engine, which reads
`blocks` as a shut way, refused every walk to the alley and to the plate chamber.

## Tests (tools/sim, house style; each check named by the fault it catches; the second case of each is a second character)
- `leaves_answer_1008_test.py`, through the real turn with the stub handing the ruling (import the staged inn of
  tools/sim/leaves_stage_1002.py): a refusal called a question is not told (rule 1: the narrator is told the refusal's answer, a
  `refused` row stands, the ruling is kept and the same line asks no second call); a way shut in secret is unknown to who meets it
  (rule 2: the fact is not secret, the second character's request lists it under STANDING, and their ruling can end it); a thing
  hidden in plain sight (rule 3: after the act the lantern is in no list of what lies here for the second character, in the
  fact's custody by its own ref, back in the maker's hand by a pick-up, and the item checker `tools/turn_items.py` reports
  nothing); a thing too heavy to hide is hidden in words (it must stay listed and the fact not secret); the ruling is not told
  who acts (rule 4: the request's THE CHARACTER line begins with the name; with a public persona, that name); a line that says
  what they will do is not done (rule 5: with `doing: only asks` the question path, with `does it now` the act; and the grammar
  offers exactly those two values).
- Update what the change makes untrue in leaves_grammar_1002_test (the enum's value), leaves_asks_1002_test (rule 1 and the
  value), and any test that pins `only asks or plans`, `blocks` or the SYSTEM3 text (search). `tools/ruling_eval.py` prints
  "(only asked)" from `doing`: keep it right.
- Run with PYTHONHOME=/usr/local in the environment every test that fences what you touched (search tools/sim for act, ruling,
  ActRuling, lasting, leaves_, golden_replay, owned_state, acting_character, purity, thing_writes, prepared_470), with
  `python tools/run_suite.py --only <names> --outdir /tmp/meravia_f1008 -j 3`. With the key off everything is byte for byte as
  before: the three kept recordings must still replay whole (they replay with the key off).

## Rules of this repository that bite here
- Every line a model or a player reads lives where the others of its kind do (SYSTEM3 is in engine/act.py; the telling's lines in
  act.yaml); no dash character in any of them.
- New code takes a character id, never `self.player`; no module state written after import; no write of a thing's holder outside
  engine/holding.py; comments one short `(f1008)` line of why; the cleanest code you can write.
- If you edit a data file the kept recordings' data key moves: do NOT re-stamp; say so.

## Report (final message, under 350 words)
Files changed; each rule as built in one line; anything you chose differently and why; the tests you ran and their result; a
draft commit message at `session-scratch/f1008/commit_msg.txt` (subject `f1008: a refusal is told as
one, a shut way is no secret, a hidden thing is held, and the ruling knows who acts (pillars 1 and 2; checklist 2, 8)`, the
eight checklist lines of GOALS.md "Checking a change"). Give the absolute path of your worktree and `git status --porcelain`.
