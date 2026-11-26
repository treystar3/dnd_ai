# 48. Maren refined: the build log

The log of step 1m's build (docs/design/48_maren_refined.md, rows M1 to M19), kept by the session that builds it. One entry per
row, written as the row is worked. The owner was not watching: every decision made for the owner is written here with its
reason, and gathered in the morning report at the end.

**To find where the build stands** (after a compaction, or a new session): read the last entry here, then the status column of
the 1m table in docs/design/42_the_playable_hour.md ("Added by the owner on 2026-11-25: step 1m"), then `git log --oneline -30`
and `git stash list`. A row's survey and brief are scratch files and may be gone; the entry names what they settled.

The owner's rules for this session, in short: one row at a time in doc 48's order; a Sonnet survey, a brief, `goals-reviewer`
on the brief, the builder doc 48 names, `goals-reviewer` on the diff, the full suite, then the commit with the row's status. No
push. M20 to M26 are not built. No gate is called. Every written line is a draft. A row that would change a decision of the
owner's is not built: its evidence and a recommendation are logged and the build goes on to rows that do not depend on it.

## Before M1

**The design committed.** 59941af: docs 47 and 48, doc 42's two timeline rows and paragraph, GOALS.md's row. Four files, as
asked. Every other uncommitted file was left as it was.

**Decision made for the owner, 1: a held-back line in .gitignore for docs/play/2026-11-25_blind_five.** With the design
committed, tools/sim/cited_files_787_test.py fails: docs 42 (line 595), 47 and 48 cite that folder, it is on disk and not in
git, and the owner's word was to leave every other uncommitted file alone. The suite cannot be green with it so, and no row may
be committed on a red suite. f787's own way for a cited file that waits on the owner is a line in .gitignore under a comment
saying why, so that is what was done. The folder is untouched. **Owed by the owner:** commit the folder (as
docs/play/2026-11-24_blind_six was) and drop the two lines, or keep it out. Note that while the line stands the folder no longer
shows in `git status`.

**Decision made for the owner, 2: a status table for 1m in doc 42.** The owner's words were that each row's commit carries "doc
42's status for the row" and that doc 42 is edited "in its status column only". Doc 42 held no status column for M rows: 1m is
one row of the timeline, whose two cells are dates the owner fills. So a table was added under the H rows, in the form of the
tables above it, whose Feature and Who cells point at doc 48 and hold nothing of their own. It adds no scope and says nothing
doc 48 does not. From here doc 42 is edited in that table's Status column only. If the owner meant something else, the table is
one block to delete.

**The baseline suite, the second revision's review:** written below as they come in.
