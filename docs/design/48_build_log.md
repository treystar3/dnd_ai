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

**The baseline suite** (at a2bb945, before any build): 642 of 644 in 829 s. Two failures, neither from the code:

- rebless_keeps_732_test: fourteen SQLite sidecar files (`start.db-shm`, `start.db-wal` beside the three goldens, and four pairs
  in data/replay/saves_v16) stood untracked in the tree from 19:44 and 19:47 on 2026-11-25, left by something that opened those
  saves in place. Every `-wal` was 0 bytes. The test copies a golden's folder and found them.
- gui_test: a socket aborted (WinError 10053), in the serial lane. Run again alone, it passed.

**Decision made for the owner, 3: the fourteen sidecar files were moved out of the tree,** not deleted, to the session's scratch
folder (`moved_sidecars`). They were among the uncommitted files the owner said to leave alone, and no row could be committed
on a green suite while they stood. They hold no data: an empty write-ahead log and its index. With them moved, both tests pass
(2 of 2). Helpers are told not to open a save under data/replay in place. If the files come back, a helper did that.

So the baseline is green, and a failure after this is a row's own.

## What the surveys found, before the rows they belong to were built

Written as the surveys came back, so that it survives a compaction. Each row's own entry repeats what it used. Briefs,
surveys and draft commit messages are in the session's scratch folder (`survey_M*.md`, `brief_M*.md`, `commit_M*.txt`).

**The order was changed in three places** (an ordering between rows; no decision of the owner's):

- **M4 before M2b.** N5 and N6 name an ally "as the character knows them", and M4 is what keeps that. Built the other way
  round, M2b would have had to read her name through the mentor's own path and be rewritten a row later.
- **M7 is built as two commits,** M7a (the approach comes in, and the old door, the questions' entry points and the walk are
  shut) and M7b (what M7a left unreachable is deleted: the questions' rows and handlers, `stranger_read`, the clerk exchange,
  their tests). The survey counted about 650 lines of code, 160 of data and 1,500 of tests leaving. One build of that size
  cannot be reviewed. Each of the two leaves one of her and plays from the approach to the floor's first hold.
- **Who builds:** M6a and M9 go to `complex-builder`, not `builder`. M6a reaches six prompt menus and three places that make
  a person from a role the model names; M9 reaches five or six modules and the turn's tail. CLAUDE.md's rule (more than two
  modules) decides it. Doc 48's column was an estimate.

**Where doc 48 was wrong about the code, and what the briefs do** (none changes a decision of the owner's):

- *"The turn's record" (doc 48, lines 327 to 328) is three stores,* not one (the ledger's rows, the fight's facts, the
  domain events), so each beat's fact is built by its caller and the remark reads no record of its own.
- *The skinning note* is shown on a win that leaves something to work, never on a trial, not "on every win". Its text is
  computed, so its row has a slot.
- *N0:* a badge does not open the board. Anyone can read it; a badge is what lets a contract be taken
  (scenes/guild_actions.py:155, 408). And nothing is published when a character first stands in a town. N0 is read at the
  turn's end and now reads: "{town} has an adventurers' guild. A badge from the hall costs {fee}. Only those who wear one can
  take a contract from its board."
- *N1:* `clock.walk_words` already says "on foot" or "on the road" in half its forms, so "{walk} from {town} on foot" said it
  twice. Now: "{place} is {walk} from {town}. Contracts held are under Quests."
- *N2* is read at the turn's end too, so a character who takes the hunt while standing in its place is told.
- *N3 could not be confirmed.* The fight's line is read by the model, whose brief names guarding and a step back
  (scenes/combat_prompts.py:5 to 34). No recorded reading of "guard" or "step back" exists in the corpus or under
  data/measured. It ships as written and **is unmeasured: card session 1 must read those two lines.**
- *M5:* the two yeses set both `skipped` and the stage `done`, and no game code reads `skipped`. The creation choice sets
  both. **A trap for M7:** `done` then means both "skipped" and "finished the lesson"; rows that read `done` (the parting,
  her memories, the journal) must read `skipped` to tell them apart. The terminal needs one more line than C1 and C2,
  because neither says what to type: C3, "To skip it, type "skip" here." A draft, like the rest.
- *M6a:* every role in the data is offered to the model in six menus (engine/act.py, engine/ruling.py,
  scenes/road_actions.py, scenes/explore_actions.py), and a role the model names becomes a person in three places. A role
  simply added would have changed two recorded prompts and let the world invent visiting adventurers. The brief adds one
  key on a role ("never made up") read by one helper, so today's prompts are unchanged byte for byte.
- *M6b:* there is no "when a campaign opens" in the code: towns fill when entered and no character exists when the session
  opens. She is made in a step of `open_world()`, which also serves old saves, so no numbered migration is added. "In no
  place" is an empty `location` with an empty `gone`; `gone` would have the game say she "is gone from the world" before
  she came. Two of "the five readers" (storage/migrations.py:96, :106) are steps for saves below version 7 and are left
  alone. A sixth reader the design missed, `journal_line` (scenes/world.py:2489), is where J1 to J3 are chosen by the
  viewer's own record. K1 to K5 are authored in her block and read by nothing until M8.
- *M7:* the approach cannot hang on the turn's arrival step, which runs only for lines the reader read; it hangs on the
  tail's `mentor_tick`, which also runs for an arrival by the pane. The reference at engine/entities.py is lines 62 to 64 and
  does give her name to a character who was not given it, at the stages the old flow carries. Only one of risk 9's three
  corpus lines (1737) changes at M7; line 718 changes at M9 and line 49 at M10a.
- *M8:* at `met` a line to her is already answered as anyone's, because `met` is in none of her own switches. M8 deletes
  nothing (the third review's list already says M10a does). What M8 builds is what she knows when she answers. "The
  adventurer" finds her through the reader and `name_forms`; her look finds her through the reader only, until M8 feeds
  M4's forms to addressing.
- *M9:* the signing is noticed by the tail's poll, not by `JoinedGuild`. The stage must move on the signing whether or not
  she is there (only the remark needs her), or a character who signs while she is away is stuck at `met`. Her row in the
  hire list and "hire Maren" must leave the stage `board` in M9, or there are two of her. The reminder goes with them.
  "Does that make sense so far?" is in no code and no data: it is the model's habit in the lecture M7 removes.
  "(with {name})" on the posting has no row in doc 48; M9 takes it.
- *M11, M13:* a second character's line to a townsperson in a fight is not taken today (pinned as a known fault at
  tools/sim/hunt_rules_847_test.py:513), and the talk step takes no id. No row of doc 48 gives it one, and M8, M10a, M11
  and M13 all need it for their second case. M11 gives the bystander's talk the id (it is where the guard that refuses a
  second character sits). Nobody is recorded as holding a floor: it is a flag on the fight, with her implied. Doc 48 lets
  M12a "apply the pane to her and say so" if a floor's holder cannot be read. I chose the other road: M11 has the fight
  name who holds its floor (one field, left out of the saved row when empty, hers by default for a fight saved before it),
  so M11, M12a, M13 and M14a are each tested on a guard of the test's own and not only on her.

**Decisions made for the owner while briefing** (each repeated in its row's entry):

- *K5, "told only when asked".* The ordinary reply has no such gate; the nearest field (`motive`) is moved by the pulse and
  would make her a mover. M8 keeps today's gate (her line is given to the model only when the typed line is about it,
  by meaning) and makes it a kind of line any authored person may have. Nothing about K5's words changes.
- *A line that reads as leaving sends anyone but the clerk away for half an hour* (scenes/world.py:4261). She gets no
  exemption: she is answered as any person is. If she has stepped away when the character signs, the stage still moves
  and E2 is not said.
- *The remark and the first meeting's trust.* A remark sets `met`, which would have skipped the trust a first talk gives.
  M1 keeps that trust for the first typed line after a remark.

## M1, f850: a person who is present says something about what has just happened, last in the turn

**Landed.** One builder of a person's request, drawn out of the talk step so that a reply and a remark are asked with the
same parts; the reply's request is unchanged by a byte (the three goldens replay every call). A scene notes that a remark is
due (who speaks, the fact, whom it is of, whether the engine has decided they give their name, an optional fallback); the
turn asks each one after its own passages and before it closes, outside any transaction (`asked_operation`), and writes
what was said in the operation: the words on the page, who spoke last, `met`, `name_known` only when the words shown hold
the name, a memory of the words naming the character. No trust moves. A new task `npc_remark` (optional, dropped when the
budget is short). A name the engine decided on and the line lacks is sent back once; the second answer stands, with or
without it. Nothing in the game calls it yet.

**Tests.** tools/sim/remark_850_test.py: a smith, a miller, a farmer, and a guild clerk standing by a fight; none is her.
Asked last and outside a transaction; the request equal to the reply's but for the line; dropped and failed, with and
without a fallback; the cap; a speaker gone before the asking; rollback; the name sent back once; the first meeting's trust
given once by the first typed line after a remark; a fight round; the second character (a remark about the second is built
from the second's regard, and the first's is as it was). Re-blessed for the data hash alone (three data files).

**Written lines added:** none the player reads. One sentence in the remark's system prompt, handed to the model: that what
has just happened is fact.

**Decisions made for the owner:**

1. *A cap of two remarks a turn,* in data (`reply.yaml remark.per_turn`). Doc 48 names none. Those past the cap show nothing,
   their fallback included. Thirteen beats never put more than one in a turn; the cap is for the class.
2. *The first meeting's trust is kept.* A remark marks `met`, which would have skipped what a first talk gives. A flag on the
   speaker's regard (`met_by_remark`, left out of the saved row when false) lets the first typed line after a remark give it.
3. *A remark takes the conversation,* as doc 48 line 178 asks (the next line, if it is words, reaches the one who just
   spoke). So it also ends a talk already going with someone else. With two remarks in a turn the second holds it.
4. *Remarks are also said after a command from the pane* (the builder's addition, kept: a beat hung on a click is still a
   beat).
5. *With no fallback, a dropped or failed remark shows nothing* and leaves no mark and no fault in the turn's log.
6. *The fallback is shown when every answer was refused by the contract's own checks,* not only when the call could not be
   made. Doc 48 says "only when the call fails or the budget drops it". I read a call whose every answer is refused as a
   call that failed: there is no second answer to stand. It is how every reply and parting behaves today. **The owner may
   read it narrower;** the change is one condition.
7. *The memory is of the kind `experienced`,* cut at 240 characters (in data), and names the character.

**Critical.** (a) The remark's request is the reply's, and the reply's "YOUR MEMORIES OF THEM" holds every memory of the
speaker's that is not of their own life, whoever it is about. So a speaker facing a second character is shown their memories
of the first as if of this one. That is not this row's fault and it is an identity risk (checklist item 6) for doc 45's list
of debts; the test pins it. (b) Building a remark's request runs the same side writes as building a reply's: a summons
whose sender speaks is marked as talked about. Row M26 (the one who comes looking says why) must decide whether a remark
answers a summons. (c) The remark's system prompt is made of slices of the reply's. A reword of the reply's prompt now
moves the remark's too; that is wanted, but a slice that stops matching fails only at import.

**Review and suite.** The diff's first review found one blocking fault (the remark's system prompt still carried the reply's
two bullets on answering a line and matching its length; the second is a length rule). Fixed by the same builder; the second
review was clean. Suite: 645 of 645 before the fix; 644 of 645 after, the one failure `gui_test` with WinError 10053, a socket
fault of the serial lane that the baseline run had too and that passes when run alone. Counted as green.

## M2a, f851: a note that teaches a rule is shown once to each character, from a table in data

**Landed.** A table, data/rules/notes.yaml: a row is what the note hangs on, the reading that must hold, and its text. Two
kinds of hang: a deed by its class name (read for the character whose deed it is, by one subscriber beside the world's
reactions), and a moment of a fight (the opening and the end, read for every character fighting; a round's end, read for
the character whose line it was). A reading is a named function handed the character's id; it says whether the note is due
and fills the text's slots. What a character has been shown is kept by their id in one row of the campaign's key/value
table, written in the operation that shows the note, so a rolled-back operation leaves the note owed. Checked at startup.
The skinning note is the table's one row, its words unchanged, and is from now on shown once to each character.

**Tests.** tools/sim/first_notes_851_test.py: a note of the test's own on a deed and on each of the three moments; a reading
that does not hold; a rolled-back deed and a rolled-back round; the skinning note (the first win with something to work, not
the second, not a win with nothing to work, not a trial); what the startup check refuses; an id taken out of the table
dropped from the row; a deed done by a second character; a fight of two characters at the opening, a round's end and the
end. Re-blessed for the data hash alone (a new data file).

**Written lines added:** none. The skinning note's text moved to the table word for word.

**Decisions made for the owner:**

1. *Where the record is kept.* Doc 48 says "the record kept on that character". It is kept by the character's id in the
   campaign's key/value row (as `fall_warned` and `act_rulings` are, the way doc 45's rule 3 names), not as a field of the
   saved character: a new field there would sit in every saved player and move every golden's state for nothing. Whose it
   is does not change.
2. *A trial's opening is a fight's opening.* A note hung on the opening is shown in a trial; a row's reading can turn a
   trial down. The skinning note is still never shown on a trial (a trial's end leaves before it).
3. *A note owed to several characters at once is shown once on the page* and marked for each.
4. *A pinned count moved.* bus_454_test counts the listeners on a session's bus: nine became ten, by the notes' one
   subscriber. The numbers were changed and nothing else in that test.

**Critical.** (a) The end of a fight is not read on a win by taming alone or when the foes got away, because `victory()`
leaves before it. No note of N0 to N6 hangs there, but a later note that does would be missed on those wins; the table's
comment now says so. (b) `first_notes` reads the fight's cast, which holds only the scene's own character unless the service
is handed more: honest, since the fight's player fighters are built from the same list, but it means a second character's
notes in a fight wait on doc 45's work on the fight's cast like everything else there.

**Review and suite.** The diff's review was clean. The first suite was 644 of 646: `turned_side_774` (the new reading compared
a side with "enemy" in the engine, which only the fight's books may) and `bus_454` (decision 4). The builder drew what can be
worked out into one test in services/fight.py that the rewards, the win and the note's reading all use. A second, narrow
review found the two new methods pasted twice; the second copy was deleted and fourteen fight and scan tests run again. Suite:
646 of 646 (before the duplicate was deleted; the deletion changes no behaviour).

**Left for M2b,** which next touches the module: a reading's inputs are keywords that grow with each moment (`worked` is
handed to every reading). M2b's brief reshapes it to one value before it adds seven readings.

## M3, f852: a person goes along with a character by choice, present wherever they are within a range

**Landed.** A new kind of row in data/rules/lifecycles.yaml, `goes_along` (along, waiting, parted), and engine/along.py. A row
names the person and the character by id and holds the range (a list of places; a town covers its parts; a road stop counts
when both its ends do) and the place the person is set down at. While along, the person's record moves with that character
at every arrival and is present where the character stands, at any hour. Outside the range they are set down and wait. They
are taken up again when the character comes to the place they wait at. Ending it leaves an ordinary person at a place. While
along, nothing else in the world moves them: the pulse's "move" and "leave", the drift of travellers and a town's fall each
skip them, drawing the same dice as before. The arrival step now takes the character's id. Nothing in the game uses it yet.

**Tests.** tools/sim/goes_along_852_test.py, on a made-up guide: begun, refused (a range or place the world does not hold, a
road stop as the set-down place, someone already going along); present at each arrival within the range and at any hour; set
down outside it, keeping their trade's hours there, and not taken up there; taken up at the exact place; ended; the four
movers each held off (and each fails with the guard switched off); rollback and reopen; a second character (the guide moves
with the one they go along with and not with the other). Captives' tests unchanged. Re-blessed for the data hash alone.

**Written lines added:** none.

**Decisions made for the owner:**

1. *Taken up again only where they wait.* Doc 48 says "present wherever they are within a range" and does not say how
   someone set down rejoins. I chose the narrowest reading: the character goes to the place the person is at (where
   their own record stands, so if the world moved them while they waited, there), and that place is within the range.
   The other reading (rejoining anywhere in the range) would move a person across the map with no walk.
2. *Nobody is left at a road stop.* A stop cannot be the set-down place, and a going-along ended at a stop with no place
   named puts the person at the set-down place, because a stop's people are cleared when the stop is left.
3. *One person goes along with one character at a time;* a second beginning is refused.
4. *The world's movers are held off by the row, not by `protected`:* `protected` is the story's own flag and means more.

**Critical.** (a) What the builder found and did not fix, because it is not this row's: a captive is not held off the
pulse's "move" or a town's fall, only off drift and "leave". That is a live fault for prisoners today and wants its own
feature. (b) A captive's owner is still written as the one player (`escorted()`, services/fight.py). (c) Other things that
remove people (a situation's cast) do not read the row; if M10a's survey of who can move Maren finds one, M10a guards it.
(d) The scene still builds one `present`: a person going along with a second character elsewhere is not shown to that
character. Pinned in the test; doc 45's later stage.

**Review and suite.** The first review found one blocking fault: a person set down and then removed by the world (a town's
fall, say) was taken up again as if still there. It was fixed as its kind, not as the one case: a going-along row is parted
wherever a person is removed (`pulse.remove_npc`, and a moment's visitor taking the road), and the arrival step and the
taking-up part a row whose person is gone by any other way. The second review was clean. Suite: 647 of 647 before the fix
and 647 of 647 after.

**How the suite is run from here on (a decision).** The `suite-runner` agent cannot wait out a fourteen-minute run: it hands
back "still running" and its report never arrives. From this row's second run on, the same command is run in the background
by the main session and read by its failing lines alone. It is the same suite, with the same check for stray save files.

**Owed by M10a:** the old goodbye at the town wall (`mentor.moved_on`) does not go through `remove_npc`. M10a must end her
going-along there, or the campaign's check finds a row that walks with a gone person.

## M4, f853: an ally is ordered, and handed things, by whatever the character knows them as

**Landed.** The fight keeps a map of what each character in it knows each ally as, where the ally has a person behind them
(`known_as`, by the character's fighter and then the ally; it takes the place of f842's `mentor_known`, which an old save's
fight is read into). It is written when the fight begins, at each round's door, before an order and before an item is used,
and when the fight is saved. An ally not named to the character is ordered and handed things by their look ("the aproned
woman", "aproned woman") or their trade ("the miller"); once the name is given, by the name. The lines that answer (the
order's acknowledgement, "will have to wait", "You give ...", the three refusals of an order, the pane's row for the ally)
keep their words and carry the label where the name stood. A look two allies share finds neither.

**Tests.** tools/sim/ally_by_look_853_test.py: a townsperson (Oda) fighting beside the character, never named: ordered by look
and by trade, with each article and with none; handed a draught by look; the pane shows the look; the first turn of the fight;
the name given mid-fight (the name then works, and the pane changes); two smiths (neither is ordered by "the blacksmith"); a
plain hire by name as before; the fight saved and resumed; a second character who was given her name beside one who was not.
Three older tests restate the map's shape with the same values.

**Written lines added:** none. Existing lines now carry a look where a name stood, and so read, for one known by look:
"You tell an aproned woman to attack wolf 1." and "An aproned woman has no healing to give." The owner may want to read those.

**Decisions made for the owner:**

1. *The label is the stored look as written, capitalised at a line's head* ("an aproned woman", not "the aproned woman"). It is
   what the game does for a person known by look everywhere else (`cap_first(npc.label(...))`). The builder thought "the"
   might read better mid-line; I kept the game's one rule. Changing it is a change to every such line in the game.
2. *The pack stays the scene's own character's* for the four readers of a hand-over (`ally_for_item`, `item_for`, `use_item`,
   and the counter of items used). Moving it to the character whose line it is would also move the self-target, a healer's
   boon, the fact line and Frugal Hands. A second character's hand-over takes from the first's pack; the test pins it, and
   the commit names the four. Doc 45's debt, not built here.
3. *Two allies found by the same words: nobody is ordered,* as today, and no line says so. A line that says "which one?" is
   needed and is the owner's to write.

**Critical.** (a) The narrator's brief of the allies, the reader's list of allies and the fight's facts still carry an ally's
name. So the page can say "You tell an aproned woman to attack" and the narrator, in the same turn, "Oda swings". That was
so for Maren before this row; it is now so for any ally known by look, and it is the larger half of the problem this row's
clause names. It wants a row of its own (the narrator handed each viewer's label), which doc 48 does not have. (b) A
hand-over reads the ally from any mention in the line: "I drink a draught. The miller, guard me." hands the draught to the
miller. First names did this before; looks and trades now do too. The ally should be read from who the giving is to. A debt.
(c) Two smiths: "give the blacksmith a draught" falls back to the character drinking it. Before this row no trade matched
anyone, so the outcome is unchanged, but it is a wrong outcome and (3) is what would right it.

**Review and suite.** The diff's review found nothing blocking. The first suite was 645 of 648: two real failures
(`companion_death_test`, `wonder_test`), both from a change the builder had made to how the fight scene finds its service,
which was outside the row's clause and which the reviewer had flagged; it was put back as it was, and the test hands the
service its cast instead. With it went a swallowed exception. Also fixed in that round: an id the fight's cast does not hold
is refused instead of being read as the first character; the map is written when the fight is saved, so a resume changes
nothing and the watch on a fight out of step with its row stays quiet. The second review was clean. Suite: 648 of 648.

**Owed by M2b,** which next reads it: when the acting character is not in the fight's cast, `viewer` falls back to the first
player silently; it should record the fault as `acting_fighter` does. In M2b's brief.

## M2b, f854: the first-time notes N0 to N6 are in the table

**Landed.** Seven rows in data/rules/notes.yaml and a reading for each in engine/notes.py, each handed the character's id.
A third kind of hang, the turn's end, asked inside the tail's operation and inside a pane command's operation, outside a
fight and before any remark, so a note and its mark commit or roll back together. A row may hang on more than one moment
(N6: a fight's opening and a round's end) and may carry a second text for the terminal (N1). The readings share their tests
with the commands they teach: who takes orders, who can be handed an item, which good heals in a fight, whether a town has a
hall. An order now finds a foe by its kind as well as by its fighter name, because N6 teaches that form. A reading's inputs
are one small value the asker builds.

**Tests.** tools/sim/first_time_notes_854_test.py, every character carrying `never`: each note shown word for word where its
reading holds, once, and not after a reopen; not shown where it does not hold (a village with no hall, a member, a contract
in the town itself, unhurt, nothing to drink, a trial, nobody who takes orders); each phrase a note gives typed back and doing
what the note says; `{quarry}` run over the whole bestiary; two allies of one look; a mixed fight; the pane's command path;
the terminal's wording of N1; the second character's cases. The three goldens were made again and every difference read
before anything was re-recorded: stub_short shows N0, N3 and N4; stub_fight shows N3, N6, N4 and N5; stub_party moves by its
hashes alone. In both, the only state that moved is the row of what was shown.

**Written lines added (drafts for the owner):**

- N0: {town} has an adventurers' guild. A badge from the hall costs {fee}. Only those who wear one can take a contract from its board.
- N1, in the window: {place} is {walk} from {town}. Contracts held are under Quests.
- N1, in the terminal: {place} is {walk} from {town}. Type #quests to see the contracts held.
- N2: What a contract hunts has to be found first. Say "search for {quarry}".
- N3: A fight is played in plain words, such as "attack the nearest {foe}", "guard" or "step back". An ability is used by its name.
- N4: Using an item does not spend the turn. Say "use the {item}".
- N5: An item can be handed to someone fighting alongside. Say "give {name} a {item}". It counts as an item used, and does not spend the turn.
- N6: Someone fighting alongside can be given one order each turn, and it does not spend the turn. Say "{name}, attack the {foe}".

As the goldens now show them: "Parth has an adventurers' guild. A badge from the hall costs 3 silver. Only those who wear one
can take a contract from its board."; "A fight is played in plain words, such as "attack the nearest mastiff", "guard" or
"step back". An ability is used by its name."; "Using an item does not spend the turn. Say "use the healing draught"."; "An
item can be handed to someone fighting alongside. Say "give Ordel a healing draught". It counts as an item used, and does not
spend the turn."

**Decisions made for the owner** (each changes a draft's words or where it hangs; none changes that the note exists):

1. *N0's words.* Doc 48 had a badge "open its board". Anyone can read the board; what a badge opens is taking a contract. And
   nothing is published when a character first stands in a town, so N0 is read at the turn's end from where they stand.
2. *N1's words.* "on foot" dropped: the walk's own words already say "on foot" or "on the road". The terminal has no Quests
   tab, so there it says to type #quests.
3. *N4 says "use", not "drink":* a bandage heals and is not drunk.
4. *N3, N5 and N6 reworded* to plainer sentences with the same facts; N5 no longer says "by naming them", since the ally may be
   known by a look.
5. *An order finds a foe by its kind.* N6 teaches "{name}, attack the {foe}" with the foe's kind, and an order used to match
   only a fighter's own name ("Wolf 1") and otherwise go to the character's last target. The command was made to do what the
   note says, rather than the note bent round the command.
6. *`{foe}` is never a person's name.* A named bandit is "bandit captain". So N3 is not shown in a trial against a person, and
   stays owed until a fight with a creature of a kind.
7. *Tests that pin a page* were not given the notes' words. One helper marks the notes as shown for a test's character; one
   test needed it. Notes are on for every other test, so the readings run in every state the suite builds.
8. *The builder ran the full suite itself for this row,* because every test's page could change.

**Unmeasured.** N3's "guard" and "step back" and N4's "use the {item}" are read by the model, not the engine. The stub answers
them in tests. Card session 1 must read all three on the real model before 1m's gate.

**Critical.** (a) A personal request taken from a person publishes no contract-taken deed, so it never shows N1, though it is
held under Quests like any contract. A gap in the class "every first contract"; closing it means a request publishing the
deed, which other listeners (standing, reputation) would then hear, so it was not done here. (b) N4 and N5 are read only for
the character whose pack the hand-over's code reads, the scene's own; a second character is never shown them. Honest, and
doc 45's debt. (c) Until M12b and M15, a character in Maren's old lesson reads these notes beside what she says: her draught
line, then N4; her search line, then N2. Known, and in doc 48's order. The worst of it is the terminal, where her old line
speaks of a Board tab and N1 says to type #quests. (d) N6 reads stiff ("Someone fighting alongside can be given one order
each turn"). The owner's read.

**Decision 5, said plainly, because it pulls against a goal.** The order's matcher finding a foe by its kind is one more place
the engine reads the typed words, and the One reader decision (GOALS.md, doc 39) says the engine should stop doing that. It
sits in the orders' existing word matcher (f649), which already reads a foe's name from the line, and doc 39's fights group
would take the order's target over as a slot. The alternative needs no new reading: N6 names the foe as the fight shows it
("{name}, attack Wolf 1"), which reads more mechanical and names a person where the kind would say "bandit captain". The
owner was told on 2026-11-26 and may overrule; the change is one reading and one note.

**Review and suite.** The builder's own suite run: 649 of 649, one test given the helper of decision 7. The first review found
one blocking fault (N6 named a kind the order would not go to: decision 5). The second review, of that fix, found one more:
with two kinds of equal length in a line, which won depended on hash order, which replay cannot have. That was the second
round of findings, so a fresh builder took the fix: the kind named first in the line wins, the plural is the game's own, and
the orders' test passes under three hash seeds. Suite: 649 of 649 on the tree before that last fix; the fix's 25 related
tests, the goldens and the fight fixtures after it.

**How rows are checked from here on (the owner, 2026-11-26):** "The full suite seems excessive for each build inside a plan."
From M5 each row is checked by `run_suite.py --changed` against an export of the commit it started from, its own named
tests and the tree-wide scans, and the diff review. The full suite runs at checkpoints (after M6b, M10a, M14b and M19) and
before any push. So a commit between checkpoints may be red without anyone knowing; a failure found at a checkpoint is
fixed in a commit of its own.

**A stall, for the record.** Between about 05:00 and 10:00 on 2026-11-26 nothing was built: the main session ended a turn
waiting for a builder's notice that never came. Every wait now has a timer behind it.

## M5, f855: the first contract can be skipped by one choice at character creation

**Landed.** Creation's last page, the attributes, carries the choice. In the window it is a box under the attributes, unticked
on every new page, sent with the shape only when ticked. In the terminal the advice printed with the attributes tells it, and
the one word `skip`, answered where the game asks whether the attributes are right, is a yes and the skip together. The choice
is held by the creation scene for the one character being made, and before the first save it sets on that character's own
record exactly what the two yeses in the square set today: the lesson marked skipped, its stage done. Nothing is added to a
character who does not choose it; that character's saved row is byte for byte what it was. The three lines are in
data/rules/look.yaml and checked at startup.

**Tests.** tools/sim/skip_at_creation_855_test.py: the window's line with the box ticked and unticked; the terminal's word at
the confirm; the word typed on the page before the confirm, where it is not read and sets nothing; a character made without
the choice saved as before, and walked up to in the square, where the one who chose is not; the ordinary board from the first
visit; nothing carried from one made character to the next in one run; a second character's record stood beside the
first, untouched (a weak check: see Critical). The three goldens and the fight fixtures were re-blessed for the data and words hashes alone; no turn moved.

**Written lines added (drafts for the owner):**

- C1 (the box's label; the terminal's first line): Skip the first contract
- C2 (under it): For those who have played before. The guild's board is open from the start, and no one sees you through your first fight.
- C3 (terminal only): To skip it, answer "skip" in place of yes when asked whether these attributes are right.

**Decisions made for the owner:**

1. *Where the choice sits:* on the last page, with the attributes, not a page of its own. One more page for every new player
   to pass, to serve the few who have played before, seemed the wrong trade.
2. *What it sets:* the same two things the two yeses set, so there is one kind of skipped character, not two. M7 can then
   remove the two yeses without anything else changing for a character who skipped.
3. *The terminal's word.* `skip` is read by the engine, as a whole line, at the one prompt that names it. The reviewer and I
   both read that as a command word (like `quit` or `#menu`), not a new reading of what a typed line means, so not against
   the One reader decision. The owner may read it otherwise; the alternative is the model's reader given a third answer at
   that step, which needs measuring.
4. *C3 was first written as 'To skip it, type "skip" here.'* and printed a page before the word is read. The review caught
   it. The line was changed to say when to answer, instead of the engine reading the word in a second place.
5. *No full suite for this row,* by the owner's change of 2026-11-26: the tests the change could touch (552 of 553 on the
   first run; the one failure, page_echo_671, was this row's own and fixed), the row's named tests, the tree-wide scans.

**Critical.** (a) C2 promises "no one sees you through your first fight". True today because the floor is hers and she is not
there. Once M11 to M14 make the floor a thing any guide can hold, the line stays true only while nobody else offers. Read it
again after M14b. (b) "The guild's board is open from the start" may read as though no badge is needed. The badge still costs
its fee; N0 says so in the guild hall (on the first turn in town until f987, 2026-12-25).
(c) The window's box is checked in the test by reading app.js's text, not by
running it: Node is not installed on this machine. A fault in the page's script would be found in play, not by the suite.
(d) In the window, typing `skip` into the box at the confirm step also skips. Harmless, and unadvertised there.
(e) The second character's case is thin. The pure readers are checked on a second record, and that is real. The check that
the choice lands on no other record cannot fail short of shared state, because creation makes one character in a campaign
of its own. The approach and the board still read the scene's own character; they take the id in M7.

**Review.** The first review found one blocking fault (decision 4). The second was clean. Tests: the row's own (28 checks),
the named tests and scans (126 of 126), the tests the change touches (552 of 553, the one failure this row's own and
fixed), and eleven again after the fix.

## M6a, f856: a visiting adventurer is a role in data, with the guild's knowledge

**Landed.** The role `visiting_adventurer` in data/world/roles.yaml: hours 8 to 22, the guild's knowledge group, armed, its
own doings and tools, no wares. Nobody holds it yet. With it, one key a role may carry, `invented: false`: the world and the
model never make up a holder of such a role; it is held only by people written in data. One helper gives the roles that may
be made up, and every place that offers roles to the model, or takes a role from the model or from chance and makes a
person of it, reads the helper (six menus, the road meeting, a ruling's person, a discovered resident, the pulse's arrival,
a camp, refugees, the event menu, a situation's cast). The loader refuses a place that lists such a role among its
residents. The guild's rules and numbers now go to whoever's role carries the guild group in data, where a hand-kept tuple
named five roles; the five are the same five.

**Tests.** tools/sim/visiting_role_856_test.py, on the new role and on a role of the test's own: the startup checks; a holder
on shift 8 to 22 and off outside; the guild's knowledge and lore; doings that are the role's own and none of the
contractor's; no credit for a settled thread; no vacancy and no replacement when a holder leaves or dies; not offered in any
of the six menus, the request of each the same string with and without the role in the data; not made when the model names
it. The three goldens replayed with no request, state, outcome or shown line changed, and were re-blessed for the data hash
alone.

**Written lines added (drafts for the owner):**

- The role's description: An adventurer from another town, here for a time on business of their own.
- Its doings: "oiling a mail sleeve", "eyeing the door", "writing a short letter", "studying the postings" (in a guild hall),
  "asking the clerk for news" (in a guild hall).
- Its tools: a travel pack, a weapon at the hip, a badge from another hall.

**Decisions made for the owner:**

1. *A key on the role, not more lists.* The brief first had the role added to four hand-kept lists of roles the world must not
   make up. The brief's review found six more places that offer every role to the model. The class is "a role held only by
   people written in data", so it is one key and one helper, and the next such role costs a line of data.
2. *No prompt changed.* No existing role carries the key, so every recorded request is byte for byte what it was.
3. *"eyeing the door" for "watching the door":* the relic dealer already has "watching the door", and a role's doings may
   not repeat another's word for word.
4. *A situation cannot cast a holder of such a role, even one who exists,* as it cannot cast a contractor. So no situation
   will ever bring Maren in. Doc 48 asks for no situation with her in it, so nothing is lost today; but it is now a property
   of the role, and a later row that wants her in a situation would have to open it on purpose.

**Critical.** (a) The loader refuses the role in a place's `residents` only. Other lists in data also make people from roles
(an arc's contacts, a moment's visitors, the road's stop roles, a town's anchors, drift's roles). None names the role, and
nothing stops one from naming it tomorrow; the refusal should cover them all. Not done here: it is five more readers and
this row had already outgrown "routine". (b) `ARMED_ROLES` in code is a second copy of law.yaml's `armed_roles`, and this row
added to both. Older debt. (c) Doc 48 called this row routine work for the Sonnet builder. It was not: it reached ten
modules. The cost of finding that at the brief's review instead of in the survey was one rewritten brief.

**Review and tests.** The diff's review was clean on the first pass. The run of every test the change touches came to all
649 of 649, so this row has, in effect, a full suite behind it.

## M6b, f857: Maren's record is authored in data and made when a campaign opens, in no place yet

**Landed.** The `npc` block of data/world/mentor.yaml now holds what code used to hard-code about her before she has met
anyone: id, name, people, role (the visiting adventurer's), gender, tier, the epithet "an armored woman", her description,
and K1 to K5 (what she knows and wants, word for word from doc 48; nothing reads them until M8). One maker
(npc/authored.py) makes a person's record from such a block and knows nothing of her. The scene's opening makes her record
once, in no place, with no regard and no memories, when the save holds none and at least one character of the campaign does
not carry `never`; a save from before this gets her at its next opening. The old end of the lesson no longer takes "her
record exists" to mean "the lesson is over": it fetches the record, adds what the old end adds for the one character whose
lesson ends (memories appended, that character's regard set, never another's replaced), and she leaves as before. Her join
command is closed: it takes no line. A record that is in no place and not gone is not found by name: a townsperson's reply
that names her writes nothing, the journal does not list her as heard of, and a line that names her is read as naming
nobody.

**Tests.** tools/sim/authored_person_857_test.py: one record at the opening, still one at the next; none when every
character carries `never`; an old save gets her, a save whose lesson is over is untouched; nothing finds her over some days
of the world's clock (present, journal, people elsewhere, the pulse, drift, routines, a typed line that names her, a reply
that names her); the old end run twice for one character and once each for two, the other's regard and memories as they
were; the join command taking no line; the startup check refusing a bad block; and every one of these on a second authored
person of the test's own, made by the same maker. The three goldens replayed unchanged and were re-blessed for the data
hash alone.

**Written lines added:** none a player can read. K1 to K5 are in data and never shown.

**What does change for a player** (all at the old end of the lesson, which M17 replaces): her journal entry's role reads
"visiting adventurer"; to a viewer without her name she is "an armored woman" where she had her old epithet; her record
carries the guild's knowledge groups.

**Decisions made for the owner:**

1. *"When a campaign opens" is the scene's opening, not a numbered migration.* There is no one place where a new campaign's
   people are made, and no character exists when the session opens. The opening's step also serves old saves.
2. *"In no place" is an empty location and an empty `gone`.* `gone` would have the game say she has left the world before
   she has come.
3. *The journal's lines by viewer (J1 to J3) were taken out of this row* at the brief's review: nobody can know her without
   the lesson until M7, so they land there.
4. *Hidden by name while in no place.* The first review found that a townsperson saying "Maren" during the lesson would
   mark her as heard of, and the journal and "where is she" would then show a second her beside the old flow's. The fix is
   one rule for any record in no place, not a rule for her; M7 to M10a lean on the same rule while the old flow carries her.
5. *A truthful change was backed out as out of scope.* The builder shortened "X isn't here. You last saw them at Y." to
   "X isn't here." for a person the character has never met, because the second sentence is false for them. Right, but it
   changes a line for every such person and is a second clause. The false sentence stands, as it stood before this row, and
   wants a feature of its own.

**Critical.** (a) Her block's `personality` says "She took the stranger through their first contract" and now sits on her
record from the first day. Nothing reads a personality for a record in no place, so nothing false is said today. M8, which
brings her into talk at `met`, must change it or the model is told a thing that has not happened. (b) A ruling can still
name any existing id the model makes up (engine/events.py:282), hers included. An older gap, noted, not closed. (c) The old
end still writes its six memories whatever happened, and "fond of the player"; M16 and M17 replace them. (d) Two migration
steps doc 48 listed among "the five readers" (storage/migrations.py:96 and :106) are steps for saves below version 7 and
run before any opening; they were left exactly as they are.

**Review and suite.** The first review of the diff found one blocking fault (decision 4) and the out-of-scope change
(decision 5); the second was clean. The full suite, run as the checkpoint after M6b: 652 of 652, in a little over five
minutes at the runner's own width. That is the first full run since M2b; M5 and M6a are under it too.

## Owed by M1, f858: what a remark's speaker is told keeps a reply's rules whole

**Landed.** Not a row of doc 48: a debt f850 left, paid before M7 gives the remark its first caller in the game. The remark's
instructions are the reply's with the sentences about answering cut out, and three cuts left a rule damaged. They now read:
"Do not explain your own personality, summarise the lesson of the moment, or end on a polished conclusion."; "Never make up a
shop, a craftsman or their name."; and "... beyond what has just happened and what your memories record". A cut may now be a
swap, and a stretch that is no longer in the shared text still fails at import. The reply's own instructions are byte for
byte what they were; no golden moved.

**Tests.** tools/sim/remark_850_test.py gained the three sentences, the reply's text unchanged, and a missing cut or swap
raising. 23 related tests pass. No full suite (the next is the checkpoint after M10a).

**Written lines added:** none the player reads.

**Decisions made for the owner.** *It is its own commit.* M7a's brief first carried it; the brief's review called it a second
clause with no tie to the approach, which it is. *The third change is a swap, not a cut:* a remark is handed what has just
happened and nothing was said to its speaker, so "what they have said or done in this conversation" became "what has just
happened". The reviewer read that as restating a rule the remark already has, not adding one.

**Critical.** The review found two more sentences in the remark's instructions that f850's cuts did not cause and this did
not fix: "Stay true to them:" has nothing for "them" to point at, and "is how you are for this conversation" is said to
someone who is not in one. Small, and every remark carries them. They want a look when the remark is first read on the card.
One check in the new test ("the reply's text is HEAD's") compares against itself once this is committed; the goldens are what
really hold that.

## M7a, f859: her meeting is one approach, said at the end of the turn that first finds the character in Parth

**Landed.** She holds no question and takes no typed line. At the end of a typed turn that leaves a character in Parth, if
she may come to them (not skipped, not `never`, not met, level 12 or under, no contract ever handed in) and she is about
(her record in a place, not gone, in her role's hours, the character not mid-talk), her record is put where they stand,
the narrator is given one passage of her coming over, and she speaks once: a remark, written by the model from the fact E1
alone. The engine decides she gives her name. The character's stage becomes `met`, or `board` if they already carry a
badge. The step that brings her over (`bring_over`, beside the remark in scenes/world.py) knows nothing of her and is tested
on a person of the test's own. The old first-line intercept is out of the table and the tick no longer carries `invite` or
`sign`; the signing is read at `met` from the badge. Migration 19 clears an open question of hers on an old save and moves
`invite` and `sign` to `met`. Her name, her journal entry, the narrator's row for her and the hire list are now by viewer.
The six questions' handlers, `stranger_read`, the walk and the clerk's exchange are still in the tree, reached by nothing:
M7b deletes them.

**One of her at every commit.** The rule this commit keeps, and M8 to M10a lean on: the old flow's her stands beside a
character only while her record stands in no place. While any character is at `board`, `hunt` or `harvest` her record is
out of its place; when none is, it is back at the hall. The test counts her, for each viewer, at every step from the
approach to the floor's first hold.

**Tests.** tools/sim/approach_859_test.py, 74 checks in 13 parts: the first typed line in Parth read as what it says, then
her coming over and one remark; the fallback; who is not approached (skipped, `never`, met, over level 12, a contract
handed in, mid-talk, outside her hours, a pane's tail); the play from the approach to the floor's first hold with her
counted at each step; the journal, her label and what finds her, by viewer; a person of the test's own brought over by the
same step; the join by the pane and the hunt taken at `met` before the tick; migration 19; rule 8's second case (two
characters standing together: one passage, one remark, both regards marked, each stage on its own record); the fact by
what they carry; one she has already met never approached as a stranger; her record dead; the remark's `also=` ids checked
and an old save's journal at `met`. The changed-tree run after the fix round: 632 of 632.

**Written lines added (all drafts for the owner):**
- F1, shown only when the model's call fails, and only to a character with no badge, a weapon in hand, outside the hall:
  "You carry that like you know how, and there's no badge on you. People here notice that lately. I'm Maren Holt. The guild
  hall's up past the square, and {fee} puts your name in the book. I'm stuck in Parth till my own people turn up, so if you
  want company on a first contract, I'll be at the hall."
- J1 "A-rank adventurer out of the capital, waiting in Parth for a party that is late. She is seeing you through your first
  contract."
- J2 "A-rank adventurer out of the capital. She saw you through your first contract and fought a troll beside you in the
  Greywood."
- J3 "An adventurer out of the capital, waiting in Parth for a party that is late."
- The line shown when the narrator's call fails: "{label} comes over to you."
- Never shown, handed to the model: E1 "You have crossed over to an armed stranger who has just come into Parth. You have
  not met." and its form for the empty-handed, "You have crossed over to a stranger who has just come into Parth. You have
  not met."

**Decisions made for the owner, most consequential first:**

1. *E1 has a second form.* E1 is the owner's sentence and says "armed". An older rule (f385) is that nobody empty-handed is
   called armed, and the builder's first pass loosened the test that pins it to let E1 through. I had that undone: an
   empty-handed character's fact is E1 without the one word, and F1 ("You carry that like you know how") is not handed to
   them at all. The owner may prefer one sentence that does not say "armed" for anyone.
2. *She comes over only at the end of a typed line.* A remark noted in a pane command's tail would wait for the next input
   before it is said. That is a gap in f850's remark for any remark, not hers alone. A character who arrives by the map is
   approached at the end of their next typed line.
3. *No fallback where F1 would be false:* with a badge, in the hall, or empty-handed, a failed call shows her walk up and
   nothing more.
4. *The desk rule is kept, read at `met` where it was read at `sign`.* The old `sign` stage had a rule that at the clerk's
   desk "here's the joining fee" or "I hand over the three silver" is joining (f271, f282). With the stage gone the first
   builder removed the rule, then kept the line alive by adding "joining fee" to a word list and bending a corpus case; I
   had that undone. Recording the misreading as owed in the corpus was the next try, and two tests say the owed list never
   grows (line_patterns_648, misread_818), rightly. So the rule stands as it stood, keyed to the stage that replaced
   `sign`: no new word matching, no case bent. One thing differs: `sign` was a moment at the desk and `met` lasts from her
   approach to the badge, so the rule is narrowed to a line aimed at the clerk or at nobody (paying someone else in the
   hall is not joining; at `sign` it was). **This is for the owner, with the open
   question on the order-by-kind match:** the rule is word matching on a typed line, keyed on her stage. A character
   without the lesson who pays the clerk without naming the guild is read as talk, today and before. Keep it, widen it to
   anyone without a badge speaking to the clerk, or drop it and leave the line to the reader: I would drop it once the
   reader is measured on such lines on the card, and not before, because the hour's first step is the join.
5. *One she already knows is not approached as a stranger.* A character who reaches her in the hall by the pane and talks
   to her before any approach is moved to `met` silently.
6. *Her record gone.* Dead before the approach: never approached. Dead at `met`: the character is released to `done` with
   the ordinary board and no line. Doc 48 has no line for it.
7. *The journal:* J3 at `met`, J1 while the old flow carries the lesson, J2 only when the troll was fought. A lesson ended
   without the troll reads J3, though she has moved on by then: doc 48 has no line for that case.
8. *The approach waits while the character is mid-talk,* and the `met` step does not.
9. *The page's order on her turn* is the line's passage, her passage, the note N0, her words. Left as it falls.
10. *Migration 19 touches player records only;* `introduced` is still read as a fallback for "knows her name".
11. *A second character beside one at `board` sees none of her* until M9 and M10a: the old flow's her is per character and
    was not given a second view, since M10a deletes it.

**Critical.**
(a) E1 says "who has just come into Parth". For a character approached the next morning, or on an old save, that is not
true. It is the owner's sentence and I left it; I would cut the clause.
(b) Three lines of the old flow still print her name to a viewer who was not given it: the party row, the gesture words in
`mentor_show`, the pane's floor line. Owed to M10a and M14a.
(c) The board holds her posting from `met` on, also while she is out with someone else. M9's.
(d) This row was two rounds of brief review and one of diff review, and each found things that would have shown a player a
false line. The design's "the approach is a remark at the turn's end" hid a good deal: where her record is at each moment,
who else is standing there, what the old flow shows meanwhile. The class (`bring_over`) is right; the caller is still her
own tick with her own stages, and stays so until M10a.
(e) Two tests doc 48 does not name for this row used her questions as "a question a script answers" (hour_stub_830,
hour_run_819). The first builder's rewrite left hour_stub_830 checking nothing (an `all()` over no rows); the second review
caught it. It now pins the same things on the fork question on the way out east of Parth (seed 722: other seeds meet a
road event first), and adds what was not pinned before: a question left unanswered throws the run out with the question's
words and what was last shown. hour_run_819's case was already covered there by the `discard` question.
(f) "She left alive" against "she died" was told by comparing her record's `gone` words with a line in data. Reword the
line and old saves break. It is now a key in the world's state written when she moves on (`mentor_moved_on`), stamped on
old saves by migration 19 when her record is gone (in a save from before this commit only the old end could make it so).
The first form of that stamp read a character's stage `done` and would have marked a save where the player had only
walked off at her questions; the third review caught it. M17 replaces the old end and must keep or replace that key.
(g) The fact is chosen for all standing together: one empty-handed among them and nobody is called armed.
(h) Four reviews went to this row's diff, and after the third I changed the plan for the two things still failing (the
stamp, the desk rule) instead of patching them again. The first builder's fixes each solved the named case and left a neighbour (a
word list widened, a test narrowed, a check emptied). I gave the second round to a fresh builder, as the rule says, and it
stopped and asked when an instruction of mine collided with a test. That is the behaviour I want and did not get from the
first.
(i) hour_stub_830's held-question pin leans on seed 722 meeting no road event on the way east of Parth. It fails loudly,
with a hint, when the dice change; it does not go quiet.
(j) A save old enough that she died before migration 7 would be marked as "moved on" by migration 19. Those saves are
from before f381; I left it.

**Review and suite.** Brief: two reviews before the build. Diff: four reviews. The first found five blocking faults, the
second two, the third one, the fourth none. The run of every test the change touches, after the last fix: 632 of 632. No
full suite: the next checkpoint is after M10a. Goldens replayed unchanged and were re-blessed for the data hash alone
(mentor.yaml, wording.yaml); each start save was brought on by migration 19 and no turn or call moved.

## M7b, f860: the six questions, the reading of a stranger, the walk she led and the old approach's words are deleted

**Landed.** A deletion: about 2,650 lines out, 180 in, across 57 files. Nothing a player meets changes; f859 had already
shut every way in. Gone: the six questions' handlers and their rows in data/rules/questions.yaml; `stranger_read` (its
contract, its rows in the budget, the audit log, sampling and the guard, the stand-in's answer, and its entry in
prepared_470's list of model calls allowed inside a transaction, which shrinks by one); the walk to the hall and the
clerk's exchange with its data; the old approach's text in data/world/mentor.yaml (138 lines); the yes and no word lists
and `check_ranks` in engine/mentor.py; the parts of the questions' machinery only she used (`through`, `leaves_alone`,
the "going" way of letting go, `going.leaves`, `away`, `keep`, `verbs`); the let-go protocol only she used (the actor's
`letting` field, `let_go_spent`, `said_first`).

**Kept, because something that stays reads it:** everything the sale's question and the waits use (`own_deed_in`,
`_past_asker`, `told_now`, `moving`, `going.asker`, `past`, `toward`, `closer` and `past_tense` whole); `mentor_narrate`
(one test of the method itself reads it; doc 48 does not name it); the five `approach.topic_*` keys her old answering
call still reads at `board`, `hunt` and `harvest`; `knows_her_name`'s fallback for old saves; migration 19.

**Tests.** tools/sim/questions_gone_860_test.py: the names, rows and keys are gone (14 of its checks failed on the tree
before the deletion); a save at the version before 19 with an open question of hers opens with the question gone and a
typed line read as what it says; the sale's question still lets go on a bare command and still claims its buyer; rule 8's
second case on the sale's question; f859's play still passes unchanged. question_lets_go_846 keeps a 16-line sample of her
old battery, played at the sale's question, for the shared machinery (commands, deeds, past the asker, toward the asker).
The nine tests that used `stranger_read` as a convenient cheap task now use `canon_check`, the name alone changed.

**Written lines added:** none.

**Decisions made for the owner:**

1. *The brief was wrong twice and the review caught both before anything was built.* The survey had marked `_past_asker`
   and half the `going:` block as hers; the sale and the waits read them. And it had marked all of `approach` but one key
   for deletion; her old answering call still reads five. As briefed, the deletion would have changed how the sale's
   question reads a line and broken her answers at `board`.
2. *Checks deleted in tests doc 48 does not name for this row,* only where the check called a deleted thing directly:
   banter_test (the clerk exchange, `wants_to_go_on`), unsaid_825 (her question asked directly), prepared_party_488
   (`mentor_talk_means_go`). skip_at_creation_855's two checks were re-pointed at the tick, not deleted: a skipped
   character is still never approached.
3. *`mentor_narrate` stays* with its one test.
4. *The hour runner's record of an open question with no words* lost its `stage` field: only her lecture and waiting
   stages ever set it.

**Critical.** (a) `deed_row` and `deed_problems` in engine/questions.py still accept a row keyed by stage though no kind
has stages now: dead generality, left because the brief did not name it. (b) tools/live_check.py lost its clerk scenarios
and walk line and was only parsed, not run: it is a live-model tool. (c) data/world/mentor.yaml still carries the old
flow's `chat`, `frame`, `board_step`, `joined` and lesson text; those go with M9, M10a and M18.
(d) scenes/inventory_actions.py still reads the stage `sign`, which nothing can be in since migration 19: f859's leftover,
not this row's, noted for a later cleanup.

**Review and suite.** Brief: one review, four blocking faults, all in the brief's list of what to delete. Diff: one
review, clean, with notes; four were fixed before the commit (a dead line in safety_test that doc 48 names, seven more
lines in the sale's sample so the shared machinery keeps the kinds of line the old battery covered, one pin of her old
answering call put back at `hunt`, the commit message's counts). The run of every test the change touches: 651 of 652,
the one a count of sampling rows that had to fall by one; lowered, it passes. No full suite: the next checkpoint is after
M10a. Goldens replayed unchanged and were re-blessed for the data hash alone.

## M8, f861: an authored person who is spoken to answers from what their record says they know

**Landed.** One commit; there is no M8b (decision 1). A person written in data (npc/authored.py: `written()`, the one list of
such people; `written_as(id)`; `known_lines`) is handed, with the lines every person is handed about the moment, the rows
their record says they know: a row without `about` always, a row with `about` only when the line said is about it (the gate
is engine/relevance.py's, an embedding call, the one her old answering call used). She is also handed where the lesson
stands with the one speaking (`mentor.stands_line`, data/world/mentor.yaml `stands`, by that character's own stage). None of
it is shown, revealed or saved. `npc_context_parts` and `talk_request` take the character. Her card's last sentence, "She
took the stranger through their first contract and thinks they did well.", is cut: it was false for everyone before the
end. A remark carries the always rows and no line of where the lesson stands.

**What a player meets:** at `met`, a line to her gets an answer from someone who knows why she is in Parth and that this one
has no badge yet. Nothing else changes: at `board`, `hunt` and `harvest` the old flow still answers for her until M9 and M10a.

**Tests.** tools/sim/authored_knows_861_test.py: a person of the test's own with two always rows and one `about` row; a
person with no block gets byte for byte the request they got before; her at `met` (K1 to K4 and L2, K5 only when asked why
she helps; no old answering task, no old handler; a reply that names K1 as revealed writes nothing); the badge at `met`,
`skipped`, `done`, every stage by the function; her remark at the approach; the reader's request lists her by her look for
a character not given her name and by name for one who was; the startup check; rule 8 with two records, each handed its
own line. Under the stand-in no embedder answers, so the `about` checks prove where the gate runs and not what it means.

**Written lines added:** none of mine. L1 to L5 are the owner's, word for word (doc 48, set 2026-11-25), handed to her and
never shown:
- L1, stage "": "You watch who comes into Parth. An armed stranger with no guild badge gets taken for a bandit here."
- L2, `met`: "You have spoken to this one once. They carry no badge yet."
- L3, `board`: "This one has joined the guild. There is a wolf hunt on the board you would start anyone on, and you mean to go along if they take it."
- L4, `hunt`: "You are along on this one's first contract, a wolf hunt in the Greywood. It is theirs to do. You do not fight their wolves. You will not let a blow kill them."
- L5, `harvest` and `done`: "You saw this one through their first contract."

**Decisions made for the owner:**

1. *No M8b.* Doc 48 has M8 make her answer "by her look" for a character not given her name. The engine's forms of address
   know a role and a name only; a look would be a new word match on a typed line, which the owner steered away from on
   2026-11-26. The reader's request already lists her by her look with her id for such a character (pinned here), so the
   reader can aim a line at "the armored woman". Whether it does is unmeasured: card session 1. If it fails there, forms by
   look are the fallback, and they are word matching.
2. *An L line is handed only where it is true of the listener; where it is false, or the game cannot know, nothing is
   handed.* The lines themselves are not touched. What that rule does:
   - L1 only for a character with no guild rank and a weapon in hand. An empty-handed or badged character at stage "" is
     handed nothing (f859 gave E1 an unarmed form for the same reason; an unarmed L1 would be new wording, the owner's).
   - L2 only with no badge and while she has spoken to this character exactly once. Nothing counts exchanges; her regard
     for the character tells it (met, and no reply of hers to them yet: her approach's remark is the once). So L2 is
     handed at the first reply after the approach and never again. From the second reply at `met` she is handed nothing
     about where they stand. **I think the line is wrong for what it is for:** it describes one moment, and most replies
     at `met` come after it. "You have met this one. They carry no badge yet." would hold for the whole stage. My first
     build shipped that; the review held, rightly, that rewording a line the owner set is the owner's to approve, so it
     was taken back out. I recommend the owner take the rewording.
   - At `met` with the badge already on them (inside the turn that signs): nothing.
   - L5 at `done` only where the character's record shows the lesson ran to its end (`troll_done`). A character released
     at `met` or `board` is at `done` and is handed nothing. Until M17 the first kind cannot speak to her at all (the old
     end sends her away), so this is M17's to revisit with the mark of the end it writes.
3. *K is handed with the lines about the moment, not under WHAT YOU KNOW.* A reply may name what is under that heading as
   revealed, and the game then saves it on the character as told. K is hers to use or not; nothing is saved.
4. *A remark carries the always rows and no L line.* At her approach the stage is already `met` when her words are asked.
5. *"M8 deletes her special case in town" cannot happen at M8.* Her intercepts still serve `board`, `hunt` and `harvest`. M9
   and M10a take the stages; M10a's second commit deletes the code.
6. *A test check re-aimed.* f859's check in playthrough3b_test required the words "armed stranger" once in her data. The
   owner's L1 holds the same words. The check now requires exactly two, each located (E1's fact, L1), and the new test
   checks what is handed to an empty-handed character, which is what the count stood in for.

**For the owner's read, beyond the lines:** her two samples that speak of wolves ("You did alright. Don't let it go to your
head; the next one won't be a wolf." and "They're wolves, kid. They're not going to listen to your chatting.") are shown to
the model as things she has said, before any hunt; K2's second sentence ("One in the Greywood is wrong.") can be used in a
reply at `met`; L5 at `harvest` says the contract is seen through while the troll is still to come.

**Critical.** (a) `authored.written()` is a list of one. The seam is real (the talk step tests no id, and the test's own
person goes through it), but nothing proves a second authored person fits until one exists. (b) The `about` gate is an
embedding call inside the talk's operation. It is not a model task, so f470's list is untouched, but it is a call to the
card per reply to an authored person with `about` rows, and its cost on the 3060 is unmeasured. (c) What the gate lets
through is untested under the stand-in: K5 could be handed when it should not be, or held back when asked. Card session.
(d) `facts()` in engine/mentor.py keeps its own copy of K5's words until M18. (e) `npc_context_parts` still reads the
scene's own character for rank, reputation and the place; only the new lines read the request's character. The test pins
that as a known fault. (f) L4 at `hunt` says "You do not fight their wolves"; in the troll's fight she does fight, and the
stage is `harvest` by then, so L4 is not handed there, but nothing checks the two against each other.

**Review and suite.** Brief: one review, three blocking faults (K under WHAT YOU KNOW would have been saved as told; a
rule 8 case that could not be built; L2 false after the first exchange). Diff: three reviews. The first held four things:
L1 handed to the empty-handed, a missing pin of what still reads the scene's character, false sentences in the commit
message, and my rewording of the owner's L2 without the owner's yes. The second held one: that pin passed whether or not
the fault was there (both characters had the same reputation). A fresh builder made it real; the third review was clean.
The run of every test the change touches: 576 of 576. No full suite: the next checkpoint is after M10a. Goldens replayed
unchanged and were re-blessed for the data hash alone.

**What this row cost and why.** Two of the three rounds were mine: the brief told the builder to reword L2, and the brief's
rule 8 case named no fault to pin. The build and its three reviews took about an hour and forty minutes.

## M9, f862: she says something when the character signs the register

**Landed.** The signing itself carries the beat: `on_join_guild` calls one function of hers by the character's id. At
stage `met`, in her town, it does the engine's half (her posting made, stage `board`) and, where her record stands where
that character stands, notes one remark from E2, with F2 as the line shown if the call fails. The remark is said at the
end of the input that signed, typed or by the pane. `board` is now carried by her record: she stays at the hall as a
person, is answered as anyone is (handed L3), and leaves her place at the taking of the hunt, where the old flow still
puts her in the party. Deleted: the board speech, the hiring lesson, her reminder, the hire of her, and the data and
checks only they used. Migration 20 drops her party row and the reminder's keys from a save at `board`.

**What a player meets:** after signing, with her in the hall, one line from her in her own words about their having
signed. No speech about the board, no lesson in hiring, no Hire button for her, no reminder in town. She is at the hall to
talk to. She joins the party when the hunt is taken, as before, until M10a.

**Tests.** tools/sim/signed_862_test.py plays from the approach to the floor's first hold and counts her for each viewer
at every step; signed by a typed line and by the pane; F2 on a failed call; she stepped away; another town's hall; the
tick's poll for a badge gained another way; the hunt already held at `met`; a badge at the approach; the hire list at
`board`; migration 20 on saves at the version before it; rule 8 with two records standing apart, and its mirror. It failed
first on f861. mentor_test's five checks of her answering were restaged at `hunt`, where the old flow still answers.

**Written lines added (the owner's, word for word from doc 48):**
- E2 (handed to her, never shown): "They have just paid {fee} and signed the guild's register. They wear the badge now."
- F2 (shown only if the call fails): "Good. That badge is worth a lot more than {fee}. There's a wolf hunt on the board.
  Three of them, at the woodcutters' flocks on the edge of the Greywood. Take it, and I'll come along."

**Decisions made for the owner:**

1. *E2 hangs on the signing itself, not on the end-of-turn poll.* Doc 48 says "`JoinedGuild`, at stage `met`, with her
   present". The poll would have noted the remark a turn late for a signing by the pane, and "just paid" would be said
   after its moment. The poll stays for a badge gained any other way: the stage moves, nothing is said.
2. *F2 is handed only while its words are true:* her posting standing on the board, not taken. Otherwise a failed call
   shows nothing.
3. *A signing in another town's hall changes nothing of hers.* The stage stays `met`, as it did before this row, and the
   poll moves it to `board`, with no words, once the character is back in Parth. My first brief moved the stage wherever
   the signing happened; the review found that opened a new road to a false line (her posting taken in another town, and
   the old words that she falls in beside the character while she stands in Parth). An older road to that same false line
   remains: a character already at `board` who walks to another town's hall finds her posting there. M10a closes it (her
   posting only at Parth's hall).
4. *Nothing is said when she has stepped away from the hall.* The stage and the posting move all the same.
5. *Migration 20.* Doc 48 lists none for M9, but its own rule is that each row migrates what it changes: a save at `board`
   made under the old lesson holds her party row, and with her record now at the hall that would be two of her.
6. *The corpus case `maren_asked_where_the_board_is` keeps its line and stage and now expects the reader,* not her door.
   The engine change is what moved it.
7. *The closed roster is untouched* (row M10b is held for the owner). The page's sentence "Nobody else, while Maren is
   showing you the ropes." now stands under a hire list that holds nobody at all, and the console's party list still tells
   the player to say 'hire Maren'. Both are false as they stand and both are M10b's.

**Known gaps, pinned in tests as KNOWN and owed to M10a:** a character at `board` standing beside one at `hunt` sees none
of her (her record is out of its place while anyone is at `hunt`); at `hunt`, a line said to someone else that names the
Greywood is still taken by her "let's go" door (f865 deletes that door).

**Correction to this log's M7a entry.** Its Critical (c) called the board's fall-back for a character at `met` or `board`
"M9's". It is M10a's: M9 moves no board.

**Critical.** (a) Between M9 and M10a the lesson is half one thing and half the other: at `board` she is a person in the
hall, and at the taking she turns into a party member who follows by stage. The rule "one of her" holds at each step, but
a player who watches closely sees her leave the hall's people and appear in the party pane in the same turn. M10a ends
it. (b) E2's remark is one more model call at the signing. Its cost on the 3060 is unmeasured. (c) The first diff review
found my rule 8 case could not fail (both characters stood in the hall). That is the second row running where the brief's
rule 8 case named no fault to pin; from M11 on each brief says which read of the scene's own character the case would
catch.

**Review and suite.** Brief: one review, amended (A to K). Diff: two reviews. The first held two things: the rule 8 case
could not fail, and my amendment A (the stage moves wherever the signing happens) opened a new road to a false line of
hers; it also asked for stronger pins and a truer commit message. The same builder fixed them in one round; the second
review was clean. The run of every test the change touches: 635 of 635. No full suite: the next checkpoint is after M10a.
Goldens replayed unchanged and were re-blessed for the data hash alone; each start save moved by its version and its
made-time only.

**For later rows, from the second review.** (i) No rule 8 case stands the second character in another town, so a read of
the scene's own character in `mentor_in_town` or `has_contract` would pass; M10a's test adds that case. (ii) f850's
`remark` checks the speaker against the scene's own list of who is present, not against the place of the character the
remark is for. It cannot be reached until a turn carries a second character, but it is wrong for multiplayer and M10a's
brief names it.

## M11, f863: someone standing by a fight is told how it stands and what the game decided they do in it

**Landed.** One helper on the fight's scene builds, for a person and a character's id, how that character's fight stands
(the round, the character's condition and statuses, who fights beside them, who against, who is out of it) and what the
game has decided the person does in it. It is handed in every request built for a person answering that character: a free
reply, a decided reply's decision and its speech, and a remark. It is never saved and never named as revealed. The fight
now records who holds the floor (`floor_holder`, a person's id), so "you catch a blow that would kill" is handed to
whoever holds it and to nobody else; nothing in the helper reads her id, her stage or her data. Her own fight facts are
now this helper's lines.

**What a player meets:** a townsperson or her, spoken to in the middle of a fight, answers knowing a fight is going on
and how the speaker is doing in it, and is told it will do nothing in the fight but speak (or, holding the floor, speak
and catch a killing blow). Before this, a townsperson answered mid-fight from a request that did not mention the fight.
Her own answers mid-fight are built from different text than before: she was told "You: <the character>" and is now told
of "the one you are speaking with", and at the wolves she is handed the floor's line.

**Tests.** tools/sim/standing_by_863_test.py: a townsperson of the test's own at a fight the test builds; a floor the
test builds whose holder is that townsperson; her at the wolves and at the troll; a person who is a fighter (no "decided"
line, and never listed to themselves); the fight saved and resumed (holder back, empty holder not in the row, an old row
with the floor and no holder read as hers); a remark's request; after the fight and with no fight (nothing); nothing of
it saved or revealed in any form; another character named to the listener only as the listener knows them; rule 8 with
two characters' fighters in different condition, proved by three mutations.

**Written lines added (all drafts of mine, data/rules/reply.yaml `standing_by`, for the owner's read):**
- "A fight is going on around you. It is in round {round}."
- "The one you are speaking with is {condition}."
- "Fighting beside them: {list}."
- "Against them: {list}."
- "Out of it: {list}."
- list entries: "{name}, who has yielded"; "{name}, who has fled"; "another traveller, whose name you do not know"
- only speaks: "You are not fighting in it. What the game has decided you do in the fight: you speak, and nothing else.
  You strike no one, shield no one, tend no one and lead no one away."
- holds the floor: "You are not fighting in it. What the game has decided you do in the fight: you speak, and you catch a
  blow that would kill the one you are speaking with. You strike no one and lead no one away."

**Decisions made for the owner:**

1. *The floor line does not say "nothing else", and doc 48's sentence needs the owner.* Doc 48 says a floor's holder does
   "nothing but speak and catch a blow that would kill". Its own beats 6 and 7 have her throw a healing draught at first
   blood and give a second after the floor holds, and the game does both today. My first draft of the floor line said
   "and nothing else" and "tend no one", which was false of the only holder there is; the diff review caught it. I made my
   draft true and changed neither the draughts nor doc 48. **The owner's call:** either the draughts stay and the sentence
   becomes "speak, catch a killing blow, and hand over the draughts the game decides", or the draughts go. Until then M13
   (speech that claims an act the game did not decide) must not send back a line of hers about a draught the game did
   have her throw.
2. *The floor's holder is recorded on the fight as a person's id.* Doc 48 has the floor as hers. Recording the holder is
   what lets the telling be built for anyone and tested on someone who is not her. Whether a hire can ever hold a floor
   is M10b's question and stays the owner's.
3. *Another character in the fight is named to the listener only by the name that listener was given;* otherwise as
   "another traveller, whose name you do not know". The first build handed out the character's real name. Allies who are
   people of the world are still named as the speaking character knows them, not as the listener does: owed.
4. *"In the fight" is in both decided lines* because a person standing by can still step away from the place. M13 must
   treat stepping away as outside the fight, or the line is false.
5. *The floor line says "the one you are speaking with".* The floor holds every fighter on the player's side, so with two
   characters the line is true and partial.
6. *A second character's line to a townsperson in a fight is still refused* (`on_talk` is not given the id). The pinned
   KNOWN check stays.
7. *Left out and named in the commit:* a hire held back from the fight is told nothing by this (what a hire in reserve
   does is the party's orders', so "nothing else" would be false of them); a person standing by can still leave a work
   offer on the record mid-fight, so the only-speak line's "nothing else" is not wholly true there.
8. *Her subjects mid-fight are read from the typed line plus the fight's own words,* not from the new telling: its words
   ("fight", "strike") would otherwise have pulled her combat topic into every answer.

**Critical.** (a) The telling is nine lines of mine handed to the model on every mid-fight answer. None is shown to the
player, but they shape what is said, and none has been measured on the card: whether the 12B model keeps "you strike no
one" is card session 1's to find. (b) The class is honest (tested on three people who are not her), but in play the only
floor is hers and the only townspeople spoken to mid-fight are whoever happens to stand where a fight breaks out, which is
rare. Most of this row's worth arrives with M13. (c) A fight built with the floor on and no holder becomes hers after a
save and a resume (the rule for old saves). Only tests build such fights.

**Review and suite.** Brief: one review, four blocking faults, amended (A to H). Diff: two reviews. The first held three
things: another character's real name handed to a listener never given it; the floor line false for her at the wolves;
a fighting listener listed to themselves as a third person. The same builder fixed them in one round; the second review
was clean, and I made two one-line changes it suggested (the name check now uses a given name that is not the real one;
a docstring). The run of every test the change touches: 652 of 652 (it touches the fight engine, so nearly every test).
No full suite: the next checkpoint is after M10a. Goldens replayed unchanged and were re-blessed for the data hash alone.

**For later rows.** M13 must count a draught the game had her throw as decided for her. A name a person was given is put
into a list joined by "; " unchecked; the request's own header has the same gap (a debt of the class, not of this row).

## M10a, in five commits. First: f864, someone set down is found again in the town they were set down in

**Why M10a is five commits.** The brief for the switch (from the taking of the hunt she goes along, outside the party)
failed its review on five things, and three of them were not hers at all: what happens to anyone who is set down and
waits; a door of hers that would have stayed live after the switch; her name in the posting's title. Each is cut out as a
commit of its own before the switch (f864, f865, f866), so the switch (f867) changes one thing, and the deletion of what
the switch leaves dead is the last (f868). Doc 42's status for M10a is set when the last lands.

**Landed (f864).** A person who goes along and is set down (the character walked outside the range) is taken up again
when that character is anywhere in the town the person waits in, not only at the exact place. While they wait, what would
carry them elsewhere leaves them where they are: the world's pulse does not move them, they do not drift off as
travellers, and a town's fall does not send them fleeing. What would remove them still does: the pulse can take them out
of the story, and a town's fall can kill them. Nothing is said when they rejoin and no time passes.

**What a player meets:** today, nothing: no one goes along in play until the switch. After it: a character who walks out
past the Greywood with her and comes back finds her with them again as soon as they are in Parth, wherever in Parth they
come in, instead of having to go to the hall where she waited.

**Tests.** tools/sim/waits_864_test.py, on a guide of the test's own: taken up across town; waiting at the town's own
place and taken up at a part of it; not taken up in another town inside the range, outside the range, or at a part of
the town the range does not name; each mover run against a waiting guide; the pulse's leave still parts her; rule 8 with
two characters in different towns, proved by a mutation. Three of f852's checks pinned the old rule and were rewritten.

**Written lines added:** none.

**Decisions made for the owner:**

1. *Two decisions f852 logged for the owner are reversed, on my reading of doc 48.* f852 built the narrowest reading of
   machinery 3: a person set down is taken up only at the exact place they wait at, and while waiting the world may move
   them like anyone. With her that would have meant a character who came back to Parth by the square never got her back
   unless they walked to the hall, and a pulse could have moved her to another town meanwhile, where she could never be
   taken up (her posting stuck, the first hunt unfinishable). The middle reading built here: found again anywhere in the
   town; held from what relocates. A wider reading (found again anywhere in the range) was not built: it would take her
   up on the Greywood's path while she waits at the hall, which reads as her appearing from nowhere.
2. *The move across town costs no time and nothing is said.* She was at the hall, the character comes in at the square,
   and she is beside them. A line or minutes here would be a new written line and a new rule; neither is in doc 48.
3. *Still owed:* a character who comes back into the range by a road that does not pass through the town walks on
   without the person and nothing says so. Pinned in the test.
4. *In a town's fall a waiting person does not flee.* They stay, alive, in the fallen town, like any survivor the dice
   missed, and are taken up there if the character returns. If the dice say they die, they die.

5. *Also owed:* a going-along can still be begun with a set-down place outside its own range. Someone set down there is
   never taken up, and now never moved either. Only a test builds such a row; the switch's brief sets her down inside her
   range.

**Review and suite.** Brief: one review, amended (A to H; the first draft would have made a waiting person unkillable in
a town's fall). Diff: one review. The code and tests were clean, proved by the reviewer's own mutations; it held two
sentences of the commit message (one claimed a failure on the old code that was a knock-on of another; one did not say
the reversal is logged for the owner), which I corrected, with one docstring. The run of every test the change touches:
611 of 611. No full suite: the next checkpoint is after the last of M10a's commits. No data, golden or fixture moved.

**Note on the environment.** Another process runs a changed-tree suite in this folder after each commit (its output goes
to a folder named meravia_quick). It is not mine and I have not touched it. It holds the suite's lock for some minutes at
a time, which is why two builders and one reviewer ran their named tests as plain scripts.

## M10a, second of five: f865, her "let's go" door is deleted

**Landed.** The door that took any line about being ready or setting out while the hunt was held, and walked the
character and her to the Greywood, is gone with its two functions. Such a line now goes where any line goes: to the
reader, or to her when it is said to her by name and is only words. Nothing new is said and no written line is added.

**What a player meets:** at the hall with the hunt taken, "I'm ready, let's go" used to walk them to the Greywood whatever
the reader made of it. It is now read like any line. "Let's head to the Greywood" walks there as any move does. "Maren,
I'm ready" is hers to answer, and her answer can sound like agreement to leave while no one moves. What she says at the
taking ("The Greywood's about half an hour northwest of Parth. Head out when you're ready, I'll keep up.") tells the
player where to go, and also invites "I'm ready", which on its own names no place.

**Tests.** tools/sim/lets_go_865_test.py: for each line the door took, who answers, that nobody moves and no walk's
minutes pass; "when will it be ready?" moves no one; rule 8 with a second character at the hunt and the first not.
Changed with the engine: three corpus cases, and checks in intercept_test, mentor_test, mentor_addressed_840 (a fault
pinned as KNOWN at M9 is now fixed and its pin deleted), addressing_forms_841, hour_run_819, misread_818,
line_patterns_648 (the count of word patterns in her file falls from 12 to 4).

**Written lines added:** none.

**Decisions made for the owner:**

1. *What "I'm ready, let's go" should be read as is left for the owner.* The corpus held it as the hunt's door (a walk to
   the Greywood). With the door gone the reader has it. I first set the case to "talk, moving no one"; the reviewer
   disagreed with good reason: straight after "Head out when you're ready", a reader that answers "move to the Greywood"
   is doing what the owner decided (the character walks as any character walks), and the case would mark it wrong. The
   case now pins only that the reader takes the line, with a comment that the reading is the owner's. **The owner's
   ruling:** talk, or a move to the Greywood. My recommendation: a move to the Greywood when the hunt is held and the
   line is said in town, read by the model from what it is told of the contract, with no door. Whether the 12B model
   reads it so is card session 1's to measure.
2. *The quoted "Thanks Maren, let's go" is left to the owner in the same way:* its case pins only that the reader takes it.
3. *Three corpus cases were renamed* because their names said "is the hunt", a door that no longer exists. Their lines
   and scenes are unchanged. Offline, these cases carry their own plan, so the offline count tests only who takes the
   line; the readings are tested only in a live run.
4. *This removes one of the game's word-matching doors,* in line with the owner's steer of 2026-11-26. What remains of
   her matching by words (`mentor_addressed`, her named and quoted doors) goes with M15 and M18.

**Critical.** Between this commit and card session 1 nobody knows what the live model does with "I'm ready, let's go".
If it reads talk, a new player's most likely first line after taking the hunt does nothing, and she answers as if they
were leaving. The door was a patch, but it was covering a real stumble. The owner's line F3 ("Good. Head out when you're
ready. I'll keep up.") keeps the invitation.

**Review and suite.** Brief: one review, amended (A to H). Diff: two reviews. The first found the deletion right and held
one check of the new test that passed on the old code for the wrong reason, a weak loop in mentor_test, and the commit
message (who chose which corpus reading; what the player loses). The same builder fixed them in one round. The second held one more corpus case whose reading the builder had pinned; I unpinned it. The run of
every test the change touches: 627 of 627, and after one corpus case was unpinned at the second review the six tests that read the corpus again. No full suite: the next checkpoint is after the last of M10a's commits. No golden
moved.

## M10a, third of five: f867, her posting's title does not name her

**Landed.** The posting reads "Hunt 3 wolves in the Greywood" for every viewer. `make_contract` formats nothing into it.
Migration 21 strikes the old " (with Maren Holt)" from a posting stored on a character's record, from a held contract
marked as hers, and from the open obligation made for it. Journal lines already written keep the old words.

**Why its own commit, and why f867.** Doc 48's table of removals has the title among what M10a removes. Cut out of the
switch so that the switch's diff is about who is present and nothing else. f866 is skipped on purpose: a Codex branch
(codex/market-purchase-pilot, in its own worktree) is building under that number.

**Tests.** tools/sim/posting_title_867_test.py: the title as data and as a made contract; the migration on a stored
posting, a held contract and the obligation, and a second run changing nothing; rule 8 (two characters hold the same
title, neither named in it). authored_knows_861_test's debt check, which leaned on the title carrying her name, now reads
that neither word of her name is in the reader's request for a character not given her name.

**Written lines added:** the title, "Hunt 3 wolves in the Greywood". It is doc 48's, word for word.

**Decisions made for the owner:**

1. *"take the hunt with Maren" no longer matches the posting by its title.* `pick_posting` matched typed words against the
   title, and "with Maren" matched because the title said so. On the new title her full name's words match nothing, so "take the hunt with Maren Holt" picks no posting: the board is shown and nothing is taken. "take the hunt", "the wolf hunt" and (by the reviewer's count of the matcher) "take the hunt with Maren" still pick it. I added her name to nothing to make the old line match: that would be a word match kept alive for one person. The test pins the loss.
2. *An old save's journal keeps the old title* in lines already written. Rewriting a journal is rewriting what was told.
3. *Other postings' titles still name people* (a named asker in a contract's title is shown to every viewer whether or not
   they were given the name). That is the same debt for every contract, not hers: logged, not built. Doc 45 rule 6.

**Critical.** This is a small commit that exists because the switch's brief had grown to thirteen sets of amendments. It
is right to have cut it out, and it should have been cut out at the first review of that brief, not the fourth.

**Review and suite.** Brief: one review, amended (A to E). Diff: one review. It found the engine change, the migration and
the re-bless right (it recomputed the data hash, dumped the three start files and unpacked the fixtures: only the hash, the
save's version and the made-time move) and held text: a check that claimed more than it tested, a scan described as wider
than it is, the commit message still claiming a class, and the history the migration leaves (below). I fixed those myself,
and made the migration strike the old form itself instead of a suffix built from today's data, so it still works if her
name in data ever changes. The run of every test the change touches, after those fixes: 633 of 633 in the tree before the review's fixes; after them 501 of 504 in a copy of the tree, because other runs held the project's suite lock, and the three that failed there (questions_gone_860 and remark_850, which read the repository's history, and long_campaign's timing limit, missed by 7 ms with five other suites running on the machine) each pass in the tree itself, run alone. No full suite: the next
checkpoint is after the last of M10a's commits. The goldens and the fight fixtures were re-blessed for the data hash and
the save's version alone; nothing was re-recorded.

**Found by the review, owed, not built:** a save that handed the hunt in before this commit keeps "(with Maren Holt)" in the
clerk's memory of the hand-in, in the codex line and in the closed obligation's row. The clerk's memory can reach a
character never given her name. Rewriting what a person remembers is a decision, not a migration: left for the owner. And
`pick_posting` counts a known person's name as words the title must hold; the fix for that class is there.

## f1059: what was left of her old script is deleted, and the older tests hold their rules by the new flow

**What went.** The three model tasks of her own (mentor_chat, mentor_speech, mentor_voice) with their contracts, prompts and
rows of data, her lessons and topics, the closed way of joining the party with the party row's flags it needed, the filler of
bracketed slots (engine/slots.py, data/rules/slots.yaml: no written line holds a slot any more), and the old end of her lesson.
Doc 87 is the plan. A fight saved by the old game still opens (services/fight.py resume); the rest of an older save is doc 87's
migration.

**Tests rewritten, with the rule each holds.** By typed lines and clicks through the turn, as day_1056_test does.

- acting_character_630, actor_632, line_patterns_648, one_constructor_450: four counts that may only fall, lowered to what is left.
- actions: the last two doors before the reader are the leaving and the hire's late one.
- addressing_forms_841: on the hunt, a line said to a hire only by the forms sets nobody out.
- ally_by_look_853: a fight's row from the old game, with all it kept of hers, is resumed.
- approach_859: she comes over once, says who she is to whoever stands there, and a name once given stays given.
- arrivals_1035: the one the eye falls on at an arrival never came with the player.
- authored_knows_861: a line to her is answered by the ordinary reply, once.
- authored_person_857: she leaves the town by the world's clock, from the one record there is; asked to come along she is asked as
  anyone is, and joins no party.
- board_click: a click to hire her takes no one.
- carried_faults_781: the two entries for functions that are gone.
- carrier_773b, floor_1056, floor_holds_772, floor_shown_842, outright_kill_773: how often the floor caught a character is counted from
  the fight's facts.
- closing_490, measure_first_475: every speech task has a ceiling and a measure; a task the game no longer has needs neither.
- corpus_834, interp_eval (data/replay/interp_cases.yaml): a line typed beside her is the reader's, which names her as it names anyone.
- exit_aside_884, intercept, lets_go_865: no door takes a line to one who goes along before the reader; what is said is said, and only a
  move walks.
- fight_one_fighter_643: one fighter for each person in a fight; told to attack, she ends it on that line.
- ground_drawn_816: every template of the pane's words is reached by a fight, the hunt's four by the hunt.
- guest_threshold_c122: whoever goes along comes in with the guest.
- holds_report_f922: one who fights by the id the world has them under is that person in the report.
- hour_run_819: a script may name the doors that did not take a line, by the doors there are.
- hunt_rules_847: in the hunt's fights no way out and no words at the foes, told from the first showing; a line to her costs no turn.
- identity: a person written in data is who their own record says.
- kept_lines_dash_620, nightrun_review, plain_world, truth: what each reader of a scene is shown; she is one of its people to all of them.
- know_again, note_kept_986, old_player_row_747, tables_live_640: older saves with a record of her, now made as any written person's is.
- line_stood_644: the contracts that are someone's reply to the player say so themselves.
- mentor: the one posting and its terms; its wolves only in its wood and of the character's level; a draught in a fight takes no round;
  the troll a fight of its own, with no experience and no coin.
- mentor_addressed_840: a line typed beside her is for whoever it names; a talk at no one goes to the talk that is open, then to the last
  one spoken to, then to the first person here, and she comes before nobody.
- page_small_672: the wolves' arrival is told once.
- page_words_848: a reply shown with no frame carries the gesture, under the name the player has for them; a quotation wholly in
  brackets is sent back.
- playthrough3b: she, the town and the place agree on which way the Greywood lies.
- reach: what is within reach of somebody with gear of their own.
- regard_480: the places that make a regard outside its module, one fewer.
- signed_862: the signing, typed or by the pane, is one remark of hers, in her written lines when the call fails, and none when she
  is not there.
- skip_at_creation_855: one who skipped her searches the Greywood as anyone does.
- small_ones_670: a line of hers written for any hour names none.
- standing_by_863: whoever answers from beside a fight is told how it stands and what they do in it.
- stay_1058: one who is in no place has no stay to end.
- troll_1057: the troll's fight, built without the mark that went.
- turn_context_631, turn_fields_628: every field of the turn is declared, the notes kept for last (f1058) among them.
- brackets_836 (new): no written line holds a bracket the page would refuse, nor a command that names an ability. It is what still
  stands of slots_836.

**Parts deleted, the rule gone with what it held or held elsewhere.**

- banter, context, embed, prefs_636, prompt, world_facts: how her own prompts were built, routed and framed.
- decisions_413, quirk: her habits at a rest, and what she let slip. A companion's habit in the rest's passage is companions_412's.
- gravity: asked what comes next she is told it, and asked of her family she is not. It is own_voice_1055's.
- hire_rows_479: the cap of her own log.
- playthrough1, playthrough_1030b: the wording of her goodbye and of her beats.
- questions_gone_860: a reader of quotations that was hers alone.
- stop_people_755: a companion let go at a stop goes home. One who goes along through a stop is goes_along_852's.
- unsaid_825: her "They told me". She is held to it as every townsperson is, by the same checks.

**Tests deleted.**

- slots_836: a slot in a written line is filled with an ability the character has. No line has one.
- mentor_voice: her words come from the model inside limits, and a failed answer means the written lines. It is unasked_1054's and
  approach_859's.
- mercy_first_hunt_c114: what follows when the first hunt's troll is let live. It never is.

gone_937 now holds that what went stays gone.
