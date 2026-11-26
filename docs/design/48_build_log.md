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

**The third review** (`goals-reviewer`, of what doc 48's second revision changed, at 59941af; it read the code and ran
nothing). Sixteen findings. The corrected lines K1, E11 and D1 were clean, and so was M18's list of the rows it follows.

Fixed in doc 48, none changing a decision of the owner's (the added list under "Order", the rows' cells, the doc 45 table, risk
1, and a paragraph in "The review, for the record"):

- *Two of her at the hall from M7.* The old flow stands her beside a character at `board` and `hunt`
  (scenes/mentor_actions.py:287) while M7 has put her record at the hall. Now: her record goes to no place when a stage the
  old flow carries begins, and M7's and M9's tests count one of her with two characters at different stages.
- *A line to her unanswered at `board` after M8.* The reviewer proposed moving M8 after M9. I kept the order and narrowed the
  row: M8 takes her own answering away only for the stages her record carries. Moving M8 would not have covered `hunt` in town,
  which the old flow carries until M10a. The code is deleted by M10a, as doc 48's table of removals already said.
- *The journal loses her from M6b.* The five readers that take her record's existence to mean the lesson is over are rewritten
  by M6b as readers of the stage or `never`. Doc 48 had this as "to confirm"; the review confirmed the answer.
- *She goes along for ever from M10a to M17.* Until M17 the old goodbye ends her going along and her record goes to no place.
  The reviewer proposed setting her down at the hall instead. I chose no place: the old goodbye's words say she leaves, and a
  woman who has just said "this is where we part" standing in the hall is prose the state does not back.
- *M11 moved before M10a*, which removes what tells her of the fight today.
- *M13:* the resend made unconditional, as the owner's row words it ("is sent back once"), and the floor's exception worded
  for whoever holds a floor and not for her.
- *Rows with no case that is not hers:* M6a (a role of the test's own), M10c (a posting marked in data as not taken back), M12a
  (its survey settles whether a floor's holder can be read generally; if not, it says it applies the pane to her).
- *Rule 8 cases owed:* M8, M10b, M10c, M12a.
- *engine/entities.py:61 may give her name early from M7:* made a "to confirm" of M7's survey.

Not taken: splitting M10a's stage moves into M12b, M15 and M17. M10a moves no stage. It changes who is present, and the stages
stay where the old flow sets them on each character's record. Doc 48 now says so.

**Left for the owner** (each would change wording or a decision that is the owner's):

1. Doc 42 says no phase starts before its gate passes "unless the owner says so" (its line 588), and 1h's gate has not been
   called. Its text does not record a yes to building 1m first. I read the owner's order for this session as that yes.
   *Recommended:* one sentence in doc 42's paragraph of 2026-11-25 saying so, and whether 1h's two blind plays are the same two
   as 1m's.
2. Doc 42 does not say whether phase 2 waits on the gate of M20 to M26. *Recommended:* say it does; that is doc 42's own rule.
3. The gate's "each row's test on a case that is not hers" (doc 42's 1m row, doc 48's gates) cannot be met by rows that only
   apply the machinery to her: M2b, M9, M12b, M15, M17, M19. *Recommended:* word it "each row that builds machinery".
4. Doc 48's bar for a line of hers that says she will fight (the gate fails, "M13's declaration is replaced by a read") may meet
   the owner's standing rule that "no model read is added to each line typed while she is beside the player". A read of her
   reply is not a read of the typed line, but it is a model call on every reply. *Recommended:* decide it only if the bar fails.

**The baseline suite:** written below when it comes in.
