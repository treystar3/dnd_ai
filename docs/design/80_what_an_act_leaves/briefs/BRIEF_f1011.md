# Brief: f1011 and f1012, two rules that read the wrong part of a plan (found by the live runs)

You build TWO small features in YOUR OWN WORKTREE, each following the `feature` skill (its own test in tools/sim, its own draft
commit message), and stop with the work UNCOMMITTED and a report. FIRST: your worktree was probably cut from an old commit. Run
`git status` (it must be clean), then `git reset --hard claude/trusting-albattani-ihr2uf` so you stand on the branch's head
(d96cfcf or later). Do not commit, do not push, do not run the whole suite, do not re-stamp the kept recordings. The owner gave
this session freedom to build without the plan-approval stop.

Both are faults of TODAY'S game (no data key): each was seen on the real model in four live runs of
data/replay/unintended.yaml (scenarios F06 and I03, both taken from the owner's recorded play).

## f1011: a forage is ruled on by what it names, in whichever field the reader named it
"I gather some dry wood for the fire." The reader answers `{"kind": "forage", "item": "dry wood"}` (four runs of four).
`on_forage` (scenes/inventory_actions.py) hands a forage "whose subject no rule of theirs covers" to the act's ruling (f882: "dry
wood, mushrooms, moss: ruled on, never other plants"), but it looks for the subject only in `intent.seek`. `forage` declares no
`fills` (engine/actions.py), so the subject arrives in `item`, the hand-over never happens in play, and the page showed
"Gathered: 1 yarrow, 1 silverleaf." with a narrator who then wrote that dry wood was in the pack.
RULE: what a forage is after is `seek`, else `item`, read once at the top of `on_forage` and used wherever it reads `seek` today
(the hand-over, `plant_sought`). Do not change the reader's schema or prompt (the kept recordings pin every request).
TEST `forage_subject_1011_test.py`: a forage whose subject comes in `item` is ruled on, not gathered as herbs (dry wood: the
ruling is asked, no herb enters the pack); a named herb in `item` is looked for first ("silverleaf"); a forage with neither
gathers as today; and the same three with the subject in `seek` (today's behaviour, pinned). Use a second case than dry wood for
the hand-over as well (moss, or mushrooms).

## f1012: the fishing repair mends a plan that fishes, not a line that says the word
"I ask the smith about fishing. Next I enter the Tilted Plough." The reader answered `talk` + `move`, rightly. The plan repair
`fishing` (scenes/plan_repairs.py: "fishing is one attempt where they stand, not a hunt for fish or a journey to the water") fires
when the word is anywhere in the LINE, and drops every `move` unless the line has a going word: the walk to the inn was dropped
(`repairs: fishing, before talk + move, after talk`) and the character never went.
RULE: the repair applies to a plan in which some step that is not `talk` is itself about fishing (the pattern it already uses on
`seek`, `summary` and `item`, on that step's own fields), and it drops only a `move` that is itself about the fishing (its own
summary or destination names it, or it comes before the fishing step with no step of its own to do): a `move` whose own words are
another deed stays. Keep the repair's original cases working: "I fish in the river for my supper" read as search or forage is one
attempt where they stand; read as `move` to the river + `other`, the walk to the river is dropped unless they said they go.
TEST `fishing_repair_1012_test.py`: words about fishing told to someone drop a walk the line asks for (the smith line; and a
second, "I tell the fisher I hate fishing, then I walk to the docks."); the repair's own cases still hold (read the repair's
existing tests first: search tools/sim for `fishing` and keep them passing; add the river cases above if none pins them).

## For both
- Run with PYTHONHOME=/usr/local in the environment every test that fences what you touched (search tools/sim for forage,
  rule_on_sought, plan_repairs, fishing, golden_replay, finder_census), through
  `python tools/run_suite.py --only <names> --outdir /tmp/meravia_f1011 -j 2`. The three kept recordings must replay whole.
- New code takes a character id, never `self.player`; comments one short `(f1011)` or `(f1012)` line of why; no dash in any line
  a player reads; the cleanest code you can write (f1011 is about three lines).
- If `finder_census_c267_test` counts calls to the old finder and your change moves the count, say so with the number and why.

## Report (final message, under 250 words)
Files changed for each feature; the rule as built in one line each; the tests you ran and their result; draft commit messages at
`session-scratch/f1011/commit_msg.txt` (subject `f1011: a forage is ruled on by what it names, in
whichever field the reader named it (pillar 1; checklist 2)`) and `session-scratch/f1012/commit_msg.txt`
(subject `f1012: the fishing repair mends a plan that fishes, not a line that says the word (pillar 1; checklist 4)`), each with
the eight checklist lines of GOALS.md "Checking a change". Give the absolute path of your worktree and `git status --porcelain`.
