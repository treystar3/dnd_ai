# Brief: f1010, one line, one voice (three doors that still kept a line from its ruling)

You build ONE feature in YOUR OWN WORKTREE, following the `feature` skill, and stop with the work UNCOMMITTED and a report. FIRST:
your worktree was probably cut from an old commit. Run `git status` (it must be clean), then `git reset --hard
claude/trusting-albattani-ihr2uf` so you stand on the branch's head (d96cfcf or later: `scenes/world.py` must have `def no_record`
and `engine/actions.py` must have `falls_back`). Do not commit, do not push, do not run the whole suite, do not re-stamp the kept
recordings. The owner gave this session freedom to build without the plan-approval stop.

Another builder's f1008 (engine/act.py `_stand`, `only_asked`, `SYSTEM3`, engine/holding.py, engine/objects.py, engine/lasting.py)
is being reviewed and will be merged beside yours: do not touch those functions; if you must touch engine/act.py at all, keep it to
one small addition and say so in the report.

## Where this stands
Behind the data key `lasting.enabled()` (data/rules/lasting.yaml, false as shipped) an improvised act goes to one ruling
(engine/act.py, protocol 3) that says what it comes to and what it leaves, and the engine keeps what is left as standing facts
(engine/lasting.py). The design is docs/design/80_what_an_act_leaves.md: its fourth part is "every native dead end falls to the
ruling, never a parser line or a question" (f1005: `gives_way`, f1006: `falls_back` and `WorldScene.no_record`). The slice was
played live on the real model through 45 scripted unintended inputs with the key on. The parser's lines that are left, and the
lines lost before any ruling, are of three kinds. Each is a door of the turn, and each fix reads no word of the player's that the
game does not already read there.

### Door A: a walk that goes nowhere is an act here
Typed live: "I walk through the alley mouth." (a tripline stands across it), "I walk past the mastiff to the gate.", "I go back to
where I left the rope." The reader has no way to say "within this place", so it answers `move` with the destination the place the
character already stands in. `WorldScene.on_move` (scenes/world.py, its first branch: `dest == self.player.location or
dest.lower() in here_names`) returns without a word, and the line closes with the parser's "Nothing comes of that here. Try it
another way, or say plainly what you want to happen." (`SILENT`, `closing_line`). Three of 45 scenarios, and once with the key off.

RULE: with standing facts on, a `move` step whose destination is the place its character stands in is ruled on as an improvised
act here, once, as `no_record` hands a step over (`rule_on_sought`; the step must be the live step and not already ruled). The
character is not moved, and the narrator is told so by the engine: the event the ruling tells gains one engine line when the step
it rules was a `move`, saying the character is still in this place by its name (the line lives in data/rules/act.yaml
`leaves.telling` beside `still_with_them`, checked by `act.problems()` like its neighbours; no dash). That branch of `on_move`
reads `self.player`: the new code takes the acting character (`self.player_of(self.acting)`), and the old test of "here" must be
by that character too (multiplayer: the second character's walk within the place they stand in).
With the key off the branch is byte for byte as it is.
Why this is safe where f1006's review withdrew `move` from `falls_back`: that was a move to ANOTHER place, where a ruling's
"it works" was told as an arrival with nobody moved. Here the character is where the line puts them.

### Door B: a step the line's own ruling answers for is not refused aloud
Typed live: "I wedge driftwood across the way into the dry chamber." was read as `pick_up` + `other`. The pick-up found a thing it
could not match and the page showed "I'm not sure what you meant. Could you say it another way?"; then the `other` step was ruled,
shown what was not done (f839 `earlier`), and the driftwood was wedged and shut the way. The act was honored and the page still
carried the parser's question. (f1005's follow-up made `refuse_for` not halt the line when every later step is `other`.)

RULE: in `WorldScene.refuse_for`, with standing facts on, when every step after the refused one in the plan is `other` (the same
test the halt uses, computed once), the refusal's line is not shown: its row is written as now (the ruling reads it, and it must
never be shown done), but the page hears of it from the ruling's telling alone. `shown=False` already means exactly that there.
Nothing else changes: a refused step with a native step after it, or with nothing after it, is told as ever.

### Door C: the way out by road no longer swallows the rest of a line
Typed live (both from the owner's recorded play): "I pick up a few pebbles and follow the dirt track north toward the rooftops."
and "I buy a torch and light it, then head down the salt road." The `exit` intercept (scenes/exit_actions.py `exit_request`,
order 100 in the table of scenes/intercepts.py) matches a road's name or a compass word with a leaving word anywhere in the line
(engine/exits.py `match`), takes the whole line before the reader sees it, and leaves by that way: the pebbles, the torch and the
lighting are dropped without a word.

RULE: with standing facts on, the way out is one step of a line like any other:
- the `exit` intercept is not tried before the reader (declare it on the `Intercept` row, a field like `after_reader`, read in
  `take_line`'s loop with the key; do not test the name `"exit"` in the loop);
- a `move` step first asks the intercept's own matcher about ITS OWN words (`intent.summary`, the clause the reader gave the
  step; the whole line only when the plan is that one step) and leaves by that way if it matches, before any other reading of
  its destination; `exit_request` already does the leaving, the landmark on the road (f709) and the refusal with the roads out
  (f880): reuse it, do not copy it;
- a line the reader read as ONE step of another kind, which the matcher takes whole, still leaves by that way as today (so a plain
  "I head out by the north road" read as `explore` or `other` is not lost): do this where the plan is settled (a declared repair
  in scenes/plan_repairs.py is the house way), turning the step into the `move` that the second bullet answers.
With the key off the intercept runs exactly as now. Count the model calls in your test: a plain way-out line costs one reader call
more under the key than today, and that is accepted; say the number in the report.

## Tests (tools/sim, house style; each check named by the fault it catches; a second character in each door)
`leaves_voice_1010_test.py`, through the real turn with simlib's stub (the reader's plan and the ruling handed by the stub; see
tools/sim/leaves_doors_1005_test.py and leaves_no_record_1006_test.py for the pattern and `simlib.Stub._ruled3`):
- Door A: a walk within the place is answered by the parser (key on: no `SILENT` line, one ruling asked, the request carries the
  standing fact on the part, the telling carries the still-here line, the character's place unchanged; the same for the second
  character; the same line a second time in one plan is not ruled twice; key off: the line closes as today).
- Door B: the parser speaks beside the ruling (key on: `pick_up` refused + `other`: no refusal line shown, its `refused` row
  written, the ruling's request shows what was not done; `pick_up` refused + `move`: shown as ever; refused with nothing after it:
  shown as ever; key off: shown as ever).
- Door C: a way out swallows the line (key on: a two-step plan [`buy` or `pick_up`, `move` whose summary names a road out] runs
  both in order and ends on the road; a one-step plan of kind `other` whose line names a way out leaves by it; a plain way-out
  line leaves by it; a line that only talks of a road, f654, does not leave; key off: the intercept takes the line as today and the
  first step is lost, which pins today's behaviour).
Run with PYTHONHOME=/usr/local in the environment every test that fences what you touched (search tools/sim for exit_request,
intercept, refuse_for, on_move, leave_named_way, no_record, plan_repairs, closing_line, SILENT, golden_replay, owned_state,
acting_character, purity, prepared_470, intercepts), through `python tools/run_suite.py --only <names> --outdir /tmp/meravia_f1010 -j 3`.
The three kept recordings replay with the key off and must replay whole. If you edit a data file the recordings' data key moves:
do NOT re-stamp; say so.

## Rules of this repository that bite here
- New code takes a character id (`self.acting`, `self.player_of(...)`), never `self.player`; no module state written after import;
  a new model call goes before its transaction, never inside (f470: the ruling's `ask` is already outside; do not move it).
- Every line a player or a model reads lives in data where its kind does; no dash in any of them.
- Comments: one short `(f1010)` line of why. The cleanest code you can write: three small rules at three choke points, no new
  layer.

## Report (final message, under 350 words)
Files changed; each door as built in one line; anything you chose differently and why; the tests you ran and their result; the
count of model calls for a plain way-out line with the key on and off; a draft commit message at
`session-scratch/f1010/commit_msg.txt` (subject `f1010: a walk that goes nowhere is ruled, a ruled line
is not refused aloud, and a way out is one step of its line (pillars 1 and 2; checklist 2, 4)`, then the eight checklist lines
of GOALS.md "Checking a change"). Give the absolute path of your worktree and `git status --porcelain`.
