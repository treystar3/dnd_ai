# Brief: f1002, the act's ruling says what the act leaves and ends (protocol 3, behind the key)

You build ONE feature in your own worktree, following the `feature` skill, and stop with the work UNCOMMITTED and a report. Do not
commit, do not push, do not run the whole suite, do not re-stamp the kept recordings (the main session merges four features built
side by side and does those once). The owner gave this session freedom to build without the plan-approval stop.

## Why
The owner's hardest problem, in the owner's words: "implementing an architecture that can handle unintended inputs from players
and have the game honor and remember it". The one general path for a line no handler was built for is the act's ruling
(`engine/act.py`, reached from `scenes/world.py on_other`). Measured on the real model today, through 14 scripted unintended
inputs judged by two judges each: 0 of 28 judgments a pass; the first fault in 12 was that the result had NO HOME IN STATE. The
ruling is right about what makes sense (49 of 50 verdicts) and has nowhere to put what it rules: it may only write 30 change
words; a ruled yes outside them ends on the fixed line "Your action could not be settled. Nothing was spent or moved." (7 of 8
canonical lines); its own sentence of the result (`works`) is thrown away; nothing a character carries has a code it can name.

Feature f1001 (committed on this branch) built the home: the STANDING FACT (`engine/lasting.py`, `data/rules/lasting.yaml`), with
the character's own things in its custody. THIS feature makes the ruling fill it: one ruling says what the act comes to, what it
LEAVES lastingly true, and which standing facts it ENDS; the engine checks that, rolls when there is a risk, and writes it.
Sister features built beside you make ordinary handlers obey what stands (f1003), tell it to the narrator, the reader and
speakers on later turns (f1004), and remove the audit, the check and the mark that take an improvised step before its ruling
(f1005). Do not build theirs.

## The interface is FROZEN and MEASURED: read it first, whole
`docs/design/80_what_an_act_leaves/PROTOCOL3.md` is your specification: the key, the request, the instructions, the
grammar, what the engine does with an answer, and the eight live iterations behind each choice. The exact text that was measured
(instructions, one whole request, one whole schema) is printed in
`docs/design/80_what_an_act_leaves/bench/frozen_instructions_request_schema.txt`, and the bench that produced it is
`docs/design/80_what_an_act_leaves/bench/bench2.py` (arm `v8`: functions `system`, `request`, `shape`, `scene`): port ITS
wording and ITS schema order into the game. Do not improve the wording or reorder fields: under a grammar this model writes
required fields in schema order with no thinking, an optional field goes unwritten, and each word there was changed for a
measured reason (PROTOCOL3.md section 6). Where the bench and PROTOCOL3.md disagree, PROTOCOL3.md stands; where both are silent,
today's behaviour stands.

Then read: `engine/lasting.py` whole and `tools/sim/lasting_custody_1001_test.py`; `engine/act.py` whole (it is the file you
change most); `llm/contracts.py` `ActRuling`, `ActChange`, `Need`; `engine/ruling.py` (`verdict`, `refuse`, `make_room`);
`engine/targets.py`; `engine/act_outcome.py` and `engine/act_object_scope.py` (the c201 word filters that are NOT on the new
path); `llm/gbnf.py` header (what a grammar can hold); `tools/sim/simlib.py` (how the stub answers an `ActRuling`: its default
must be a valid protocol 3 answer when the key is on, and a test must be able to hand it a ruling); the survey's
`docs/design/80_what_an_act_leaves/survey/S_act.md` (the whole path today, with line numbers, fact-checked) and section 2 of
`docs/design/80_what_an_act_leaves/designs/facts.md` plus its touch list in 7.1 (an independent design against this
checkout: its references are a starting point to VERIFY; its field names differ from the frozen interface and do not apply).

**Then read `docs/design/80_what_an_act_leaves/briefs/F1001_AS_BUILT.md`: the store's real signatures and what its builder
learned. Where it differs from this brief, that page is the code's truth.**

## The key, and the protocol's number (ONE notion: read this twice)
`lasting.enabled()` (`data/rules/lasting.yaml enabled`, false as shipped) is the one key. It is read where a decision is made,
never at import. With the key off EVERYTHING is byte for byte today's: every request, grammar, row, receipt and line; the three
kept recordings replay; hold that with a test of your own and with `golden_replay_test`.

- Every test of the four sister features turns the key on the SAME way, in memory, for a block:
  `with unittest.mock.patch.dict(lasting.L, {"enabled": True}): ...` (`lasting.L` is the data file as loaded; no file is
  written). The tools' `--key` flag does the same for a run.
- The protocol a ruling is asked under NOW is 3 while the key is on, else the module's `act.RULING_PROTOCOL` (2, or what a
  replay set). Give it one small function (`act.protocol()`), use it wherever today's code reads `RULING_PROTOCOL` to choose a
  shape or to key a kept ruling or a recording's meta (`engine/recording.py` writes `act_ruling_protocol`;
  `scenes/contract_ruling.py` keys by it), and branch on "3 or above", never on "equal to 2".
- A fact check found that the three kept recordings hold NO `act_ruling_protocol`, so `tools/rerun.py` replays them at protocol
  1. A replay must set the key from its recording, so that everything the key gates moves together: in `tools/rerun.py`, beside
  the line that sets `act.RULING_PROTOCOL` from the meta, the key is on for the replay exactly when the recording's protocol is
  3 or above, and is put back after. Then a recording made with the key on replays with it on, and the three kept ones replay
  with it off, whatever the data file says. Test both.
- A ruling kept under one protocol is never reused under another (the kept ruling's key holds the number: verify).

## What to build (PROTOCOL3.md sections 2 to 5 are the detail; this is the list)
1. `act.request`, `act.SYSTEM3`, `act.shape3` for protocol 3: the YOUR THINGS and STANDING blocks just before the typed line, the
   five-variant grammar with every field required, built for the scene as today's `shape` is. Codes: `i<n>` for the character's
   things (and the purse), `k<n>` for standing facts (`lasting.lines(ws, actor_id, "ruling")`). What is kept of a ruling is the
   `holding.Ref` and the fact's ref, never a code.
2. The contract `ActRuling3` in `llm/contracts.py` (schema title stays `ActRuling` so the stub, the recordings and the gateway
   route as before; say how you did it): the consistency checks of PROTOCOL3.md 5.3, sent back once with its reason through the
   gateway's ordinary retry, then resolved conservatively. The name matcher runs on the MODEL's sentence (`what`), never on the
   player's words: no word list judges what the player meant.
3. `act.decide` and `act.resolve` on the protocol 3 path (PROTOCOL3.md 5.1 to 5.7): `doing: only asks or plans` writes nothing
   and costs no time; a `no` is refused as today; a `cost` is rolled as today; on a success the facts marked `gone` end through
   `lasting.end` and each leave is written through `lasting.leave`, all inside the act's one operation, after the call (the
   body runs twice: `act_ruling` is asked outside the transaction, f470; there is a list of the older calls allowed inside in
   `tools/sim/prepared_470_test.py` that may only shrink). NONE of c201's word filters is on this path
   (`act_object_scope.allows`, `act_outcome.private_action`, `act_outcome.unsupported`): the fixed "could not be settled" line
   is never told under protocol 3, except by the c210 road-relief calls, which keep protocol 2's rules for their own steps.
4. The reuse rule learns the new codes and the standing facts in scope (PROTOCOL3.md 5.7).
5. The telling (PROTOCOL3.md 5.8): the narrator is told the deed as ruled (`works`), what is true from now on (each fact's
   sentence) and the engine's receipts, and nothing else is gained. Never `reads` (it may hold codes). See how `act.resolve`
   composes what the narrator is told today (the survey's act.md section 4 and narration.md) and replace it on this path only.
6. `Acted` carries the refs of the facts left and ended (PROTOCOL3.md 5.9), so the turn's row says what the act left and ended.
   Two traps a fact check found: `Deed.witness_line`, `Deed.victim_line` and `Acted.text` are METHODS (`engine/domain_events.py`):
   name the new fields otherwise (`left`, `ended`). And the event's extras must be LEFT OUT of its data and its ledger row when
   empty: three recorded inputs write an `acted` journal row, and a new empty key there moves the kept recordings.
7. The measuring tools learn the key: `tools/unintended_run.py` gains `--key` (turns `lasting.enabled()` on for the run: the
   same in-process way the tests use, so the data file on disk is not edited) and writes the key's state into `run.json`;
   `tools/ruling_eval.py` gains the same flag, so the 50 and 99 line verdict corpus can be run under protocol 3 (a field added
   to the ruling once moved 14 to 16 verdicts of 99: this must be measured before any flip).

## Tests (tools/sim, house style: plain script, simlib stub, `check(name, ok, detail)`, exit 1 on failure; each check named by
## the fault it catches; in each file the second case is a second character standing beside the first)
- `leaves_grammar_1002_test.py`: an answer the game cannot use gets through (each variant's required list equals its properties in
  the frozen order; an optional field exists; a `which` code that is not this character's; a `standing` key missing for a fact
  sent; `leaves` offered when `lasting` is no; the grammar builds through `llm/gbnf.py` for a scene with no things, with no
  standing facts, with 14 things and 8 facts, and stays under the gateway's size bound if there is one). And the converse, which
  cost the old path 7, 7 and 11 false refusals: everything the grammar can write, the engine accepts. Enumerate answers from the
  schema for three staged scenes (each variant; each enum value of `on`, `which`, `standing`, `stakes`) and show that
  `ActRuling3` validates each and `act.validate` raises on none for a reason the grammar could have prevented.
- `leaves_made_1002_test.py`, through the real turn with the stub handing the ruling (the plan gives `other`): the act's result
  has no home (the staff slid through the handles: the very uid leaves the hand, the fact is on the doors with `shuts`, the
  receipt is told, the narrator's request holds WHAT HAPPENED and WHAT IS TRUE FROM NOW ON, no "could not be settled" line, no
  second staff anywhere); a thing listed in `which` that the sentence does not name is taken all the same (it must not be); a
  purse left there takes the coin out of the purse; a `cost` that fails leaves nothing and costs what `fail` says; a partial
  leaves the fact and it is not secret; a thing no longer held is refused in the world's voice and nothing is written; a need
  that names a thing the character already carries makes a twin (it must not); after `game.reopen()` everything is as it was.
- `leaves_ends_1002_test.py`: a later act cannot undo what stands (a ruling marking `k1` gone ends the fact; its thing is back
  with the one who left it; ended by the second character, the thing lies there and is not in their pack); a fact not marked
  gone is ended (it must stand); the residue leave is dropped; the kept ruling is not reused once the fact it named is gone.
- `leaves_asks_1002_test.py`: a question or a plan is done (`doing: only asks or plans`: no row but the telling, no time, no
  roll, nothing left, not kept for reuse).
- `leaves_replay_1002_test.py`: the key off changes something (the request, the grammar and the rows of an improvised line equal
  those of the commit before: build both in one test by playing the same line in two campaigns, key off, and against a stored
  expectation taken from today's `act.request` and `act.shape`); a recording made at protocol 2 replays with the key on in data.
- Run with `PYTHONHOME=/usr/local` in the environment every test that fences what you touched: search tools/sim for tests naming
  act, ruling, ActRuling, act_ruling, RULING_PROTOCOL, contracts, gbnf, targets, prepared_470, golden_replay, owned_state,
  acting_character, purity, thing_writes, budget; run them with `python tools/run_suite.py --only <names> --outdir
  /tmp/meravia_f1002`. Also run `python tools/unintended_run.py --stub --key --out <a scratch dir>` and read its summary: no
  scenario may crash or fault.

## Three facts about the item mover that a fact check found (f1001 built on them; do not relearn them the hard way)
- The store `hand` is loose things carried, not the weapon hand: an EQUIPPED staff is in the store `worn`, in its slot. In YOUR
  THINGS show a wielded weapon as `(in hand)` and other worn gear as `(worn)`, from the slot, so the model reads what a player
  would; what is kept is the `holding.Ref` either way.
- A thing that comes back from a fact goes to the pack (an item cannot be put back in a slot by the mover); the receipt says so.
- `holding.move` needs the acting character's bound operation: every write of this feature is inside the act's own operation.

## Rules of this repository that bite here
- A new model call goes before its transaction, never inside (f470). You add no new call: the ruling is the same call.
- New code takes a character id (`actor_id`, `self.acting`), never `self.player` (acting_character_630_test).
- No state on a module written after import (owned_state_633_test). No write of a thing's holder outside `engine/holding.py`.
- Never the dash character in story text or in any line a player reads; no length limit on narrator or speakers.
- Don't add a rule to the narrator's instructions: you change what the narrator is TOLD on this path, not its system prompt.
- A line a player reads lives in data; list each new one in your report (the owner reads each first).
- Comments: one short `(f1002)` line of why. No history in code. Cleanest code you can write: the protocol 3 path should read
  as one straight path beside protocol 2's, sharing what is truly shared, with no flag threaded through helpers that do not
  need it; protocol 2's code is deleted at the flip, so keep the seam where a deletion will be clean.
- If you edit a data file the kept recordings' data key moves. Do NOT re-stamp: show with `python tools/rerun.py` (see the
  `rebless` skill) that nothing but the data key differs, and say so.

## Report (final message, under 500 words)
Files changed; the public seam (function names) of the protocol 3 path; how a test turns the key on; every new line a player or
a model reads; what differs from PROTOCOL3.md and why (anything in the frozen interface you could not port exactly: say so
plainly, do not paper over it); the tests you ran and their result; the stub run's summary; a draft commit message at
`session-scratch/f1002/commit_msg.txt` (subject `f1002: the act's ruling says what it leaves and ends,
behind its key (pillars 1 and 2; checklist 2, 4, 8)`, the eight checklist lines of GOALS.md "Checking a change"). Give the
absolute path of your worktree and confirm `git status --porcelain` there lists only this feature.
