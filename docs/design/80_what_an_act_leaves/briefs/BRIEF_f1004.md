# Brief: f1004, what stands is told and remembered (the narrator, the reader, people who speak, people who saw)

You build ONE feature in your own worktree, following the `feature` skill, and stop with the work UNCOMMITTED and a report. Do not
commit, do not push, do not run the whole suite, do not re-stamp the kept recordings (the main session merges four features built
side by side and does those once). The owner gave this session freedom to build without the plan-approval stop.

## Why
The owner's hardest problem: the game must HONOR and REMEMBER what a player improvises. Feature f1001 (committed on this branch)
gave what an act leaves a home: a STANDING FACT (`engine/lasting.py`, `data/rules/lasting.yaml`): one sentence that stays true of
a part, a thing, a person or the place, with the things it holds, whether it shuts a way, whether it is secret and who knows it,
and which people of the world saw it made (`data.seen`). Sister features, built beside you, make the act's ruling write facts
(f1002) and make the ordinary handlers obey them (f1003). This feature makes everyone who TELLS or SPEAKS know what stands:

- Measured today on the real model (docs/design/80_what_an_act_leaves.md section 1): after "I carve my initials into the table"
  nothing later mentioned them; after a reload "I call Biscuit" was answered "Who is Biscuit?"; the page said "You grip your ash
  quarterstaff" while the staff was through the door handles; a witness of a barricade "remembered nothing of it" (doc 64).
- A fact with no engine force (the room is dark, initials in the table, the dog answers to Biscuit) binds ONLY by being shown to
  whoever writes the next words. So this feature is half of "remember".

## Read first
- `engine/lasting.py` and `data/rules/lasting.yaml` whole (`lines(ws, viewer_id, to)` for `to` in ruling, narrator, speaker; `here`;
  the `shown` caps; the `words`), and `tools/sim/lasting_custody_1001_test.py` for how a fact is left in a test.
- `docs/design/80_what_an_act_leaves/designs/facts.md` sections 4.4 and 4.5 and
  `docs/design/80_what_an_act_leaves/designs/free.md` section 5 (two independent designs of this telling, made against this
  checkout: their file and line references are a starting point to VERIFY). Where they differ from this brief, this brief stands.
- `docs/design/80_what_an_act_leaves/survey/S_narration.md` (how the narrator's request is built, what it is told, where a
  block of true facts is best placed), `docs/design/80_what_an_act_leaves/survey/S_reading.md` sections on the reader's request,
  `docs/design/80_what_an_act_leaves/survey/S_lasting.md` section 6 (people's memory rows, their kinds, how a row is keyed so
  a repeat does not count up, how a prompt shows the last rows).
- The code: `scenes/world_prompts.py` (`interpret_request`, the narrator's request around `GAME EVENT`), `scenes/world.py`
  `place_passage_request` and whoever calls `interpret_request`; `npc/prompts.py` (the typed facts right before `THEY SAY`);
  `engine/memory.py`, `engine/reactions.py remember`; `engine/truth.py` (who may know what: `Viewer.sees`).

**Then read `docs/design/80_what_an_act_leaves/briefs/F1001_AS_BUILT.md`: the store's real signatures and what its builder
learned. Where it differs from this brief, that page is the code's truth.**

## The key
A fact is only ever written under the key `lasting.enabled()` (by f1002). With no standing fact in scope every request this
feature touches must be BYTE FOR BYTE what it is today, key on or off: the kept recordings replay against the exact request
text. Every block below is added only when it has at least one line. Hold that with a test and with `golden_replay_test`.

A test that needs a fact leaves one through `lasting.leave` directly; a test that needs the key on turns it on the SAME way as
every sister feature, in memory, for a block: `with unittest.mock.patch.dict(lasting.L, {"enabled": True}): ...`.

## What to build

### 1. The narrator knows what stands
The narrator's request for a passage at a place gains, when anything stands there that the acting character can perceive, one
block placed just before `GAME EVENT` (a short block of true facts just before the event is the placement measured to cut
contradictions: narration.md):

```
STANDING HERE (true, and still so; show it when it would be noticed, and write nothing against it):
  A quarterstaff is slid through both door handles, holding the doors shut. (at the double doors)
  Initials are carved into the table by the hearth. (at the table by the hearth)
```

From `lasting.lines(ws, viewer_id, "narrator")` (no codes in what the narrator reads; the sentence, then where). The heading's
words live in `data/rules/lasting.yaml`. A secret fact is shown only when the acting character knows it, marked `(hidden; known
only to them)`.

### 2. The reader knows what stands
The reader's request (`interpret_request`) gains, in the same case, one block just before `PLAYER TYPED`:

```
STANDING HERE (what earlier acts left; real, and still so):
  A quarterstaff is slid through both door handles, holding the doors shut.
```

No codes, no change to the reader's schema or instructions (any change to the reader's instructions moves every recorded reader
call: do not touch them). The purpose: "I pull the staff out" and "I call Biscuit" can only be read rightly by a reader that
knows the staff is in the handles and that a dog here answers to Biscuit.

### 3. People who speak know what stands
A person's request to speak gains, when a fact in their scope stands, one typed fact part right before `THEY SAY`:
`WHAT STANDS HERE (true; you know it):` with at most `shown.speaker` lines, and `(you saw the stranger do it)` after a line whose
`seen` holds this person. In a person's scope: a fact on that person; a public fact at the place they are in. Never a secret fact
unless they are in `seen`. Use the one rule of knowledge the game has (`engine/truth.py`) if a fact can be handed to it as a
`truth.Fact` with who may know it; otherwise ask `lasting.py` for the lines for a person (add the small reader there: `lasting.py`
is the one module that knows a fact's shape) and say which you did.

### 4. People who saw it remember
When a fact is left with people of the world present (`data.seen`), each keeps ONE first-hand memory row of it: kind and
importance by the house rules for something witnessed (lasting.md section 6: find the kind the game already uses for what a
person saw happen; do not invent a kind if one fits), the text built from the fact's own sentence in the engine's words ("I saw
the stranger do this: <sentence>" with the line in data), keyed to the fact's ref so a second fact never counts up on the
first's row and the same fact is never remembered twice. Written inside the operation that leaves the fact. The cleanest seam:
`lasting.leave` publishes a domain event (see how `StateChanged` and the deeds in `engine/domain_events.py` are published and
heard through `ws.notice` and the event bus) and the memory keeper hears it; do not make `lasting.py` import the memory module.
When a fact ends, the row stays (they did see it), and the speaker's block no longer lists the fact.

The owner declined on 2026-11-23 "witnesses remembering an act first hand from its applied effects". This feature goes back on
that for a fact left, at the owner's invitation of 2026-12-22 to go back on any decision with evidence; the design doc lists it
for the owner's yes. So it is built ONLY under the key: no fact is written with the key off, so no row is.

### 5. Not in this feature
The act's own telling of the deed in the turn it happens (f1002 builds that). The town's "lately" lists. Journal entries.

## Tests (tools/sim, house style: plain script, simlib stub, `check(name, ok, detail)`, exit 1 on failure; each check named by
## the fault it catches; in each file the second case is a second character standing beside the first)
- `leaves_told_1004_test.py`: the narrator is not told what stands (the request of the next line's passage holds the block, with
  the sentence, before GAME EVENT); a secret fact is told to one who does not know it (the second character's request must not
  hold it; the maker's does, marked hidden); the reader is not told (its request holds the block before PLAYER TYPED); an ended
  fact is still told (it must not be); more facts than the cap are shown (never more than `shown.narrator`, a shutting fact
  first); with nothing standing each of the three requests equals, byte for byte, the request of a campaign played the same way
  with no fact ever left (compare the recorded request texts of two games).
- `leaves_seen_1004_test.py`: a person present keeps nothing of it (one row, of the witnessed kind, keyed to the fact, text from
  the sentence); the row counts up or doubles when a second fact is left; a person elsewhere keeps a row (must not); a person
  present at a SECRET fact's making: decide by `seen` exactly as f1001 fills it, and say what you found; the speaker's request
  holds WHAT STANDS HERE with "(you saw the stranger do it)" for a witness and without it for one who came later; after
  `game.reopen()` the row and the block are as they were.
- Use the stub's recorded calls to read a request's text (see how other tests read what the narrator was sent; a test may not
  read the turn log's `calls.jsonl` by name: there is a fence, tools/sim/recording_log_732_test.py).
- Run with `PYTHONHOME=/usr/local` in the environment every test that fences what you touched: search tools/sim for tests naming
  world_prompts, interpret_request, place_passage, npc/prompts, memory, reactions, truth, golden_replay, owned_state,
  acting_character, prompt size or budget; run them with `python tools/run_suite.py --only <names> --outdir /tmp/meravia_f1004`.

## Rules of this repository that bite here
- New code takes a character id (`actor_id`, `viewer_id`, `self.acting`), never `self.player` (acting_character_630_test).
- No state on a module written after import (owned_state_633_test).
- No rule may be added to the narrator's or a speaker's INSTRUCTIONS (GOALS.md "Infrastructure over patches"): this feature adds
  facts to requests, never a rule to a system prompt. The block's heading is the only new wording.
- A line a model or a player reads lives in data and has no dash character in it; list each new one in your report.
- The prompt budget: the survey's model.md gives the sizes; the caps in `lasting.yaml shown` bound what you add. If a test fences
  a request's size, say what the block costs at its cap.
- Comments: one short `(f1004)` line of why. No history in code.
- If you edit a data file the kept recordings' data key moves. Do NOT re-stamp: show with `python tools/rerun.py` (see the
  `rebless` skill) that nothing but the data key differs, and say so.

## Report (final message, under 400 words)
Files changed; exactly where each block goes and its text; the memory row's kind, key and text; the new wording a model reads;
what differs from this brief and why; the tests you ran and their result; a draft commit message at
`session-scratch/f1004/commit_msg.txt` (subject `f1004: what stands is told to whoever writes or speaks,
and kept by who saw it (pillars 1 and 2; checklist 2, 8)`, the eight checklist lines of GOALS.md "Checking a change"). Give the
absolute path of your worktree and confirm `git status --porcelain` there lists only this feature.
