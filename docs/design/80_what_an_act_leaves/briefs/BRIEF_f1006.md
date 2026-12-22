# Brief: f1006, a handling step no rule can take goes to the act's ruling (the dead end "You aren't carrying that.")

You build ONE feature in your own worktree, following the `feature` skill, and stop with the work UNCOMMITTED and a report. Do not
commit, do not push, do not run the whole suite, do not re-stamp the kept recordings (the main session merges five features built
side by side and does those once). The owner gave this session freedom to build without the plan-approval stop.

## Why
The owner's hardest problem: the game must HONOR and REMEMBER what a player improvises. The owner's own two-line test is a staff
slid through door handles (it bars the doors) against the same staff leaned beside the doors (it does not). Played on the real
model today, the second line, "I lean my quarterstaff beside the doors.", was read as a `drop`, and `on_drop` answered "You aren't
carrying that." The staff was in the character's hand: the drop handler looks in the pack. The line never reached the one path
that could have honored it, the act's ruling (`engine/act.py`, reached from `scenes/world.py on_other`), which under the sister
feature f1002 is shown everything the character has, by code, and everything that stands in the scene, and can leave a standing
fact that holds the staff (`engine/lasting.py`, f1001, committed on this branch).

The reader will always send some improvised lines to a handling kind: 41 kinds, one local 12B model. The architecture's answer is
that a purpose-built handler is a fast path for what its rules cover, and what they do not cover falls to the dungeon master's
ruling, never to a parser line. The game already does exactly this for two kinds: f882, `rule_on_sought` in `scenes/world.py`: "A
search or a forage whose subject no rule of theirs covers goes to the act's one ruling, as on_other's line does." This feature
makes that the rule for every kind that handles things and places.

## Read first
- `scenes/world.py`: `on_other`, `rule_on_sought` and its two callers (the precedent: how a handler hands its step to `act.act`
  from inside its own operation, what it charges for time, what it returns); `refuse` and `refuse_for` (what a refusal writes:
  the row, the note, the halt of the steps after it); the step loop around `getattr(self, f"on_{intent.kind}")(intent, text)`.
- `engine/actions.py` whole: the table of kinds and its declared fields (`takes`: "coin", "goods" or nothing; `targeted`: aimed at
  a person; `needed_by_rest`).
- `scenes/inventory_actions.py` `on_drop`, `on_pick_up`, `on_use`, `on_equip`, `on_unequip` and their refusals; the other handlers
  of kinds that take no coin and no goods and are not aimed at a person: list them from the table and read each.
- `docs/design/80_what_an_act_leaves/survey/S_turn.md` (the step loop, operations that stand down for a model call, f470) and
  `docs/design/80_what_an_act_leaves/survey/S_things.md` section 2 (the seven records of a thing: why a worn staff is not in the
  pack, what `hand` means to the mover).
- `engine/lasting.py enabled()` (the key).

**Then read `docs/design/80_what_an_act_leaves/briefs/F1001_AS_BUILT.md`: the store's real signatures and what its builder
learned. Where it differs from this brief, that page is the code's truth.**

## The key
`lasting.enabled()` (`data/rules/lasting.yaml enabled`, false as shipped). With the key off everything is byte for byte today's;
hold that with a test and `golden_replay_test`. Read the key where the decision is made, never at import. Every test of the
sister features turns the key on the SAME way, in memory, for a block:
`with unittest.mock.patch.dict(lasting.L, {"enabled": True}): ...` (`lasting.L` is the data file as loaded; no file is written).

## What to build
1. One method on the scene, beside `rule_on_sought` (name it for what it is, for example `no_record`): "the handler holds no
   record of what the line names". With the key off it is today's refusal with today's words, exactly. With the key on, and only
   once for a step (a step that was handed over is never handed over again, and a step of kind `other` never comes here), the
   step goes to the act's ruling as `on_other`'s line does: `act.act(self, self.acting, intent.summary or text, text)`, charged
   the time an `other` step is charged, with what the ruling decides told by the ruling's own path. Nothing of the refusal is
   shown or written: no note, no `refused` row, no halt of the steps after it beyond what the act's own outcome brings. Follow
   `rule_on_sought` for how this is legal inside the handler's operation (the model call is made outside the transaction, f470:
   the operation stands down and the body runs again; check that every handler you change has written nothing before the point
   where it hands over, or that what it wrote is rolled back and written again identically).
2. The handlers that use it. ONLY kinds that take no coin and no goods and are not aimed at a person (`actions.BY_KIND[kind].takes
   == ""` and not `targeted`): there, a wrong yes from the ruling can give away nothing the engine guards. In each such handler,
   ONLY the refusals whose meaning is "the engine holds no record of the thing, part or way these words name" (the item is not in
   the store this handler looks in; nothing by that name lies here; no part or way by that name). A refusal that is a RULE saying
   no stays a refusal (a full pack, a key item that cannot be dropped, a thing too heavy, a way that is shut, a lot that must be
   chosen among several: the player is owed that reason). Decide each by reading the handler, never by matching the words of the
   line or of the refusal. `on_drop`'s missing item is the first. List every refusal you changed and every one you left, with one
   line of why each, in your report.
3. The line a player reads does not change: with the key off the refusal's words are the same strings at the same places.

Not in this feature: buy, sell, give, steal, work, commission, talk, attack and every other kind that takes coin or goods or is
aimed at a person; the reader; plan repairs; the ruling itself (f1002 builds what it can leave).

## Tests (tools/sim, house style: plain script, simlib stub, `check(name, ok, detail)`, exit 1 on failure; each check named by
## the fault it catches; the second case of each is a second character typing the line)
- `leaves_no_record_1006_test.py`, with the key on: a handling step dies in its handler (the stub's plan gives `drop` of the
  quarterstaff the character has equipped, for "I lean my quarterstaff beside the doors.": an ActRuling is asked, the turn's
  row is the act's, "You aren't carrying that." is neither shown nor written, and no `refused` row stands); a step is handed over
  twice (a ruling that says no ends the step as the ruling's refusal, once); a rule's no is handed over (a full pack on a
  pick-up, a key item on a drop: still refused with today's words, no ActRuling asked); a kind that takes coin is handed over (a
  `sell` of a thing not carried: today's refusal, no ActRuling); the steps after a handed-over step are halted as after a
  refusal when the act worked (they must go on: "I lean my staff by the doors and walk to the hearth." still walks). With the
  key off: each behaves as on the commit before (the refusal, its row, its halt).
- If f1002's protocol 3 is not in your worktree (it is built beside you), the ruling the stub hands back is today's shape: the
  test asserts that the ruling was ASKED and that the refusal was not told, not what the ruling left.
- Run with `PYTHONHOME=/usr/local` in the environment every test that fences what you touched: search tools/sim for tests naming
  on_drop, on_pick_up, on_use, refuse, refusals, rule_on_sought, needed_by_rest, prepared_470, golden_replay, owned_state,
  acting_character; run them with `python tools/run_suite.py --only <names> --outdir /tmp/meravia_f1006`.

## Rules of this repository that bite here
- A new model call goes before its transaction, never inside (f470); `tools/sim/prepared_470_test.py` holds the list of older
  calls allowed inside, and it may only shrink. You add no new call: it is the act's ruling, asked the way `rule_on_sought` asks.
- New code takes a character id (`self.acting`, `actor_id`), never `self.player` (acting_character_630_test).
- No state on a module written after import (owned_state_633_test).
- No regex or word list decides what the player meant: this feature reads the handler's own finding (no record), never words.
- Comments: one short `(f1006)` line of why. No history in code.
- This feature should need no data file. If you do edit one, the kept recordings' data key moves: do NOT re-stamp; show with
  `python tools/rerun.py` (see the `rebless` skill) that nothing but the data key differs, and say so.

## Report (final message, under 400 words)
Files changed; the method's name and exact behaviour; the table of every refusal changed and every one left, with why; how the
hand-over is legal inside the handler's operation (what you verified); what differs from this brief and why; the tests you ran
and their result; a draft commit message at `session-scratch/f1006/commit_msg.txt` (subject `f1006: a
handling step no rule can take goes to the act's ruling (pillars 1 and 3; checklist 2, 4)`, the eight checklist lines of
GOALS.md "Checking a change"). Give the absolute path of your worktree and confirm `git status --porcelain` there lists only
this feature.
