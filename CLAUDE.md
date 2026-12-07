# Working on Meravia

Meravia is a sandbox RPG narrated by a local model (llama-server, Gemma 4 12B, RTX 3060 minimum). The engine decides every number and
state change; the model names, describes and speaks, and what it writes is checked (llm/contracts.py) before the player sees it.

**Read `docs/design/00_start_here.md` first**: where the work is, which plan is in force, what waits on the owner, and what to
read for the task.

**Read GOALS.md before building**: the pillars, "How it is built" and "Checking a change". Read only the owner's decisions that
touch the systems you change (search the table). If a request pulls against a goal, ask before building.

**The owner's decisions and answers can be challenged** (owner, 2026-11-24): when a different answer would be better for the
project, say so, with the evidence and what you would do instead. The answer stands, and nothing is built against it, until the
owner approves the change.

## How to work
- Use the `feature` skill for any change. Each change is a numbered feature (fNNN) with a test in tools/sim.
- Plan first for anything touching more than two modules; wait for approval. Design docs live in docs/design/.
- Use the `suite-runner` agent for the suite and `goals-reviewer` before committing. `code-explorer` for unfamiliar systems.
- Models by role (owner, 2026-11-23): the main session plans and oversees (Fable 5.2); `builder` (Sonnet) builds routine features;
  `complex-builder` (Opus) builds anything touching the turn, operations, rollback, saves, the turn's record, the gateway or the one
  reader, or more than two modules; `goals-reviewer` (Opus) reviews every build before commit; read-only helpers (`plan-reader`,
  `code-explorer`, `suite-runner`) run on Sonnet.
- Commit subject: `fNNN: <what> (pillar N)`. The full suite passes before any push (a hook enforces it).
- A commit that changes the state of a plan changes its row in `docs/design/00_start_here.md` in the same commit.

## Facts that save time
- Python 3.12+ (nested f-strings). Tests: plain scripts in tools/sim against simlib's stub; `python tools/run_suite.py -j 4`,
  `--only a,b`, `--changed DIR`. Goldens: data/replay/sessions, replayed by tools/rerun.py; see the `rebless` skill.
- Numbers and content live in data/ (YAML), checked at startup by engine/data_check.py. data/measured is written by tools only.
- The turn: scenes/world.py turn() -> operations (engine/operation.py). A new model call goes before its transaction, never
  inside (f470); the older ones allowed inside are listed in tools/sim/prepared_470_test.py (RECORDED), and that list only
  shrinks.
- New code takes a character id (`self.acting`), not `self.player`: multiplayer is a goal (GOALS.md checklist 8; the rules are
  docs/design/45 section 2).
- Never put the dash character in story text; no length limits on narrator or speakers (owner's rules).

## Don't
- Don't patch one scenario (a special case, a prompt line, a corpus entry so a measure passes): build what covers every case of its
  kind, and test it on a case other than the one that found it (GOALS.md "Infrastructure over patches", checklist item 4).
- Don't re-record a golden to make a test pass. Don't edit data/measured by hand. Don't add rules to narrator prompts where engine
  infrastructure would do (GOALS.md "Infrastructure over patches").
- Comments: one short `(fNNN)` line of why. The history belongs in the commit, not the code.
