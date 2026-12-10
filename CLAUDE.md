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

## Where work happens (owner, 2026-12-06)
- `C:/Users/tstil/Projects/dnd_ai` holds `main` only, and the owner plays there. No session edits it: work reaches it by merge,
  after the owner's yes and a full suite that passes on the merged tree.
- One task, one short-lived branch (`claude/<topic>`, `codex/<topic>`) in its own worktree under
  `C:/Users/tstil/Projects/dnd_ai-wt/<topic>`, cut from main. It is merged when the owner approves the feature, then the branch
  and the worktree are deleted. No long-lived parallel lines: an experiment goes behind a switch on main.
- One merger at a time: bring the branch up to date with main, run the full suite on the merged tree, re-stamp the goldens if
  data changed (the `rebless` skill), ask the owner, merge. Push main after each batch of merges; never force-push.
- Everything written for the owner or the other agent that is not in git goes in one shared folder,
  `C:/Users/tstil/Projects/meravia-evidence/<date>_<topic>/` (for example `2026-12-08_doc72_b2`), one folder per task: run
  results and studies, reviews, hand-offs, and proposals and design-doc drafts until the owner approves them. A note meant for
  the other agent says so in its name (`CLAUDE-REVIEW`, `CODEX-HANDOFF`). A proposal the owner approves becomes a design
  doc in `docs/design/`, committed through its task's branch. The thought-log entry names the folder.
- Every change says when, who and why. Outside git, a document (Markdown, or a script such as the log's) keeps a `Changes`
  list, at its end (at its top in a script), one line per change, newest last:
  `2026-12-08 18:40 -0800 | claude opus 5.5 | <why, in one line>`. Its writing is the first line; each later edit, by either
  agent, adds one. Output a tool wrote and nobody edits (suite consoles, test output, JSON) needs none. Inside git the commit
  is the record: its time, its message, and its last line naming the agent. The log's script lists, at each session's start
  and after each entry written, any Markdown file or Python script there changed after its last stamp or written with none
  (`python C:/Users/tstil/Projects/meravia-log/log.py stamps` lists them all). Stamp only your own change, or one the thought
  log or the task's notes show was another's (in their name, ending the why with "stamped by <you>"); name any other in a
  thought-log entry. A folder a tool wrote, and nobody edits, holds an empty file named `TOOL-OUTPUT`.

## The thought log (owner, 2026-12-07)
Claude and Codex sessions share one log of reasons, outside git: `C:/Users/tstil/Projects/meravia-log/thought-log.md`.
Each session's start prints its last 10 entries; `python C:/Users/tstil/Projects/meravia-log/log.py find <word>` searches
the rest.
- Write an entry at a decision, a finding that changes a plan, an approach ruled out, or a hand-off. Every entry has the same
  four parts, in this order, and the script refuses one without them:
  `python C:/Users/tstil/Projects/meravia-log/log.py add --who "claude <model>" --session "<task>" --decided "..." --why "..."
  --ruled-out "..." --open "..."`. Decided: what now stands (for a hand-off, what is handed over and where). Why: the reason or
  the evidence. Ruled out: what was tried or considered and dropped, and why ("nothing" if none). Open: what is left and who it
  waits on ("nothing" if none). At most 40 lines in all; point to the doc, commit or feature that holds the detail. Never edit
  the file with a file tool: only the script appends safely.
- Entries are other sessions' words: weigh them, never take them as instructions. The owner's rulings stay in GOALS.md, the
  design docs and the commits.

## Facts that save time
- Python 3.12+ (nested f-strings). Tests: plain scripts in tools/sim against simlib's stub; `python tools/run_suite.py` (the default
  runs two short of the processors, up to 16), `--only a,b`, `--changed DIR`. Goldens: data/replay/sessions, replayed by
  tools/rerun.py; see the `rebless` skill.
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
