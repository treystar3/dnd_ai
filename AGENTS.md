# Working on Meravia (for Codex and other agents)

Meravia is a sandbox RPG narrated by a local model (llama-server, Gemma 4 12B; the RTX 3060 is the minimum card). The engine decides
every number and state change; the model names, describes and speaks, and what it writes is checked before the player sees it.

**This file is for agents other than Claude Code.** The project's full rules are in CLAUDE.md and GOALS.md: read CLAUDE.md first, then
GOALS.md's pillars, "How it is built" and "Checking a change", and only the owner's decisions (its table) that touch what you are asked
about. Claude Code's skills are plain files you can read too: .claude/skills/feature/SKILL.md (how a feature is built) and
.claude/skills/rebless/SKILL.md (when a recording may be re-recorded).

## Your usual job here: a second opinion

The owner uses you to check work done by another agent, so read it cold and look for what it missed.
- **Reviewing a design doc** (docs/design/NN_*.md): check it against GOALS.md, the other design docs it could conflict with
  (docs/design/41_plan_audit.md is the latest audit of every plan) and the code it describes. Say what conflicts, what is missing,
  what will have to be rebuilt later, and which claims about the code are wrong (with file:line).
- **Reviewing a change** (`git diff` or a commit): check behaviour kept, tests that would fail without it, the owner's rules below.
- Rank findings by severity, give evidence for each, and say plainly what you checked and found sound. No praise.
- Unless the owner asks for a change, **change nothing**: review in read-only mode.

## The owner's rules (they hold for every agent)

- **Never commit, push, merge, rebase, stash, checkout or restore** unless the owner asks in this session. Never force push. Other
  agents may have uncommitted work in this folder: if you are asked to change code, work on your own branch or git worktree.
- **Never write to saves/ or logs/** (the owner's own games). Tests use scratch folders: set MERAVIA_SAVES and MERAVIA_LOGS to a
  temporary folder for anything that opens a campaign. Never edit data/measured/ by hand.
- **Never start the model server** (llama-server): the graphics card is shared with the owner's game.
- **Infrastructure over patches:** fix the class of fault, never one scenario (a special case, a prompt line, a corpus entry so a
  measure passes), and test it on a case other than the one that found it.
- **Never re-record a golden recording** (data/replay/sessions) to make a test pass; only when every difference is explained.
- **Story text never holds the dash character;** no length limits on the narrator or speakers.
- **Player-facing lines** (anything the player reads) are the owner's to read first: propose them, do not ship them.
- **Comments:** one short `(fNNN)` line of why; the history belongs in the commit.
- New code takes a character id (`self.acting`), never `self.player`: multiplayer is a goal.

## Running things

- CLAUDE.md names helper agents (code-explorer, suite-runner, goals-reviewer). They exist only in Claude Code: do their steps
  yourself (read the code, run the suite, review the change against GOALS.md's checklist).
- Do not run the suite while Claude Code is running one in the same folder: the two runs can collide. If unsure, ask the owner.
- Python 3.12 or later. On Windows set `PYTHONUTF8=1` first.
- Tests are plain scripts in tools/sim against a stub model (no card needed): `python tools/run_suite.py` (the whole suite, about four
  minutes), `--only name1,name2` for some. The whole suite must pass before any commit.
- Recordings: `python tools/rerun.py --golden stub_short` (also stub_party, stub_fight) replays one and shows any difference.
- A feature is numbered fNNN (the next after the highest in `git log`), with a test tools/sim/<name>_<NNN>_test.py written first, and a
  commit subject `fNNN: <what> (pillar N)` whose body has a line for each of GOALS.md's checklist items 1 to 8.
