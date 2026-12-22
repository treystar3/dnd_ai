# Brief: f1003, a standing fact binds the ordinary handlers (a shut way, a thing it holds)

You build ONE feature in your own worktree, following the `feature` skill, and stop with the work UNCOMMITTED and a report. Do not
commit, do not push, do not run the whole suite, do not re-stamp the kept recordings (the main session merges four features built
side by side and does those once). The owner gave this session freedom to build without the plan-approval stop.

## Why
The owner's hardest problem: the game must HONOR and REMEMBER what a player improvises. Feature f1001 (already committed on this
branch) gave what an act leaves a home: a STANDING FACT (`engine/lasting.py`, `data/rules/lasting.yaml`), with the character's own
things in its custody. A sister feature (f1002, being built beside you) makes the act's ruling write those facts. A fact that nothing
READS is a note, not state. This feature is the reading: the ordinary, purpose-built handlers a player's NEXT line goes through are
bound by what stands, with no model call.

Measured today on the real model (docs/design/80_what_an_act_leaves.md section 1): a staff slid through door handles left the
doors "barred for good with nothing holding them"; a second character could not be stopped by anything real; a purse hidden under
a floorboard could not be taken back because it had never left the belt.

## Read first
- `engine/lasting.py` and `data/rules/lasting.yaml` whole, and its three tests `tools/sim/lasting_*_1001_test.py` (they show how a
  fact is left, ended and read in a test).
- `docs/design/80_what_an_act_leaves/designs/facts.md` sections 4.1 to 4.3 and
  `docs/design/80_what_an_act_leaves/designs/free.md` section 4 part B: two independent designs of this binding made against
  this checkout. Their file and line references are a starting point to VERIFY, never to trust. Where they differ from this brief,
  this brief stands.
- `docs/design/80_what_an_act_leaves/survey/S_things.md` sections 2 and 6 and
  `docs/design/80_what_an_act_leaves/survey/S_lasting.md` (how parts, their states and loose things are kept today).
- The code: `engine/features.py` `obstruction` and `open_now` (the one reader of a shut way) and every caller of either (search);
  `scenes/part_actions.py` `walk_to_part`; `scenes/inventory_actions.py` `on_pick_up` and `take_object`; `engine/holding.py`
  `reach`, `resolve`, `bind`, `move` and the store `kept` f1001 added.

**Then read `docs/design/80_what_an_act_leaves/briefs/F1001_AS_BUILT.md`: the store's real signatures and what its builder
learned. Where it differs from this brief, that page is the code's truth.**

## The key
Everything this feature changes in play happens only when a fact stands. With no standing fact in scope every line, row, request
and receipt is byte for byte what it is today, whether `lasting.enabled()` is on or off: facts are only ever written under the key
(by f1002), so the readers need no key of their own. Hold that with a test (below) and with `golden_replay_test`.

A test that needs a fact leaves one through `lasting.leave` directly; a test that needs the key on turns it on the SAME way as
every sister feature, in memory, for a block: `with unittest.mock.patch.dict(lasting.L, {"enabled": True}): ...`.

## What to build

### 1. A shut way
A standing fact with `shuts` true on a part of a place shuts that part exactly as the part's own states `blocked` and `barred` do
(`data/rules/features.yaml becomes`), for every reader of a shut way.

- `features.obstruction` is the one reader. It takes the entity and the minute today; it must learn of the facts, so give it what
  it needs to ask `lasting.shuts(store, part_ref)` (the cleanest way you find: an argument every caller already has in hand is
  better than a second reader beside the first; do not add a module global). Every caller of `obstruction` and `open_now` passes
  it: list them all by search in your report, with what each does when the way is shut by a fact. `engine/crossings.py` (the Chalk
  Door) is NOT bound: the owner ruled it stays another way in. Say so in a comment there.
- The refusal is told in the world's words and names what holds the way shut: one line in `data/rules/lasting.yaml`
  (`way_shut: "The way to {name} is shut. {what}"`, where `{what}` is the fact's own sentence) through the handler's ordinary
  refusal, so the turn's row and the narrator's NOT DONE fact are today's. A character who is stopped by a secret fact learns of
  it (`known` gains their id, inside the step's operation; `lasting.py` is the one writer, so add the small function there).
- The part's own states stay as they are, and are checked first.
- A fight's ground, the tide, the pulse: untouched.

### 2. A thing a fact holds can be taken back
- The pick-up (`on_pick_up`, and `take_object` if a loose thing can be held by a fact): the things standing facts HERE hold, that
  this character can perceive (`lasting.held(store, place, viewer_id)`), are within reach of a pick-up beside what lies here, by the
  same resolver and the same rules of naming as everything else in reach (`holding.reach` with the store `kept`). Taking one goes
  through `lasting.take(ws, actor_id, fact, ref)`: the very item, by its own id, back to the hand or the pack by the mover's rules,
  and a fact that then holds nothing ends in the same operation. The receipt is the mover's own line. A full pack refuses as it
  does for anything else, and the fact stands.
- A secret fact this character does not know of offers nothing to the pick-up.
- Coin a fact holds: if `lasting.py` offers a way to take it (read what f1001 built: `end`, `take`, and how coin is kept), a
  pick-up that names it by the engine's own name matcher takes it all back through the purse's one function. If that needs more
  than a small change, leave coin to the act's ruling (f1002 ends a fact and returns its coin) and say so in your report.
- Dropping, selling, giving, equipping: a thing in a fact's custody is not in the pack, the hand or on the body, so every native
  rule already refuses it by absence. Show that with one check for each of two of them, and change no handler for it.

### 3. Entering a place
When a character comes to a place (the point where today's code already works out what lies there), call `lasting.fade(ws,
actor_id, place)` so the caps and the 60 days are worked out then, never by a sweep of the world. One call, at the one place
where a character's arrival is already handled; if there is no single such point, name the candidates in your report and add none.

## Tests (tools/sim, house style: plain script, simlib stub, `check(name, ok, detail)`, exit 1 on failure; each check is named by
## the fault it catches; in each file the second case is a second character standing beside the first)
- `leaves_shut_1003_test.py`: a way shut by a fact is walked through (the walk to the part is refused, in the line of data, with
  the fact's sentence, and nothing moved and no time beyond the refusal's passed); the fact's thing taken back opens the way in
  that same line; a second character is stopped by the same fact and can end it by taking the thing; the part's own `barred`
  state still shuts with its own line; after `game.reopen()` the way is still shut; every other caller of `open_now` you changed
  has one check; with no fact standing the walk's rows and lines equal what they are on the commit before (compare against a
  second campaign played with no fact).
- `leaves_taken_1003_test.py`: a thing a fact holds cannot be had back (pick-up by name returns the very uid to the hand or pack,
  the fact is ended, its row says why); a thing a secret fact holds is offered to one who does not know of it (it must not be); a
  full pack refuses and the fact stands; a thing in custody is sold or dropped all the same (it must be refused by absence); the
  item checker (`tools/turn_items.py`) reports nothing after each step.
- Run with `PYTHONHOME=/usr/local` in the environment (this container needs it for one unrelated test) every test that fences
  what you touched: search tools/sim for tests naming features, open_now, obstruction, pick_up, holding, part_actions, crossings,
  registered_opening, deed_marks, world_improv, golden_replay, owned_state, acting_character, purity, thing_writes; run them
  with `python tools/run_suite.py --only <names> --outdir /tmp/meravia_f1003`.

## Rules of this repository that bite here
- New code takes a character id (`actor_id`, `viewer_id`, `self.acting`), never `self.player` (acting_character_630_test).
- No state on a module written after import (owned_state_633_test). No write of a thing's holder outside `engine/holding.py`
  (tools/purity.py, thing_writes_c269_test).
- A line a player reads lives in data, has no dash character in it, and is listed in your report: the owner reads each first.
- Comments: one short `(f1003)` line of why. No history in code.
- If you edit a data file the kept recordings' data key moves. Do NOT re-stamp: show with `python tools/rerun.py` (see the
  `rebless` skill) that nothing but the data key differs, and say so.

## Report (final message, under 400 words)
Files changed; every caller of the shut-way reader and what it now does; the new line(s) a player reads; what differs from this
brief and why; the tests you ran and their result; a draft commit message at
`session-scratch/f1003/commit_msg.txt` (subject `f1003: what stands shuts a way and gives back what it
holds (pillars 1 and 2; checklist 2, 8)`, the eight checklist lines of GOALS.md "Checking a change"); anything the sister
features must know. Give the absolute path of your worktree and confirm `git status --porcelain` there lists only this feature.
