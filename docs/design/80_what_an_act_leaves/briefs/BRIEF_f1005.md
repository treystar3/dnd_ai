# Brief: f1005, an improvised line reaches its ruling (five things that take it away before, and are not to)

You build ONE feature in your own worktree, following the `feature` skill, and stop with the work UNCOMMITTED and a report. Do not
commit, do not push, do not run the whole suite, do not re-stamp the kept recordings (the main session merges four features built
side by side and does those once). The owner gave this session freedom to build without the plan-approval stop.

## Why
The owner's hardest problem: the game must HONOR and REMEMBER what a player improvises. The one general path for a line no
handler was built for is the act's ruling (`engine/act.py`, reached from `scenes/world.py on_other` for a step the reader gave the
kind `other`). Sister features built beside you give that ruling a home for what an act leaves (f1001, committed: the standing
fact, `engine/lasting.py`) and make the ruling write it (f1002). This feature removes the five things that today take an
improvised step BEFORE or BESIDE its ruling, so that the ruling is what answers it. The first three were found by the survey
of 2026-12-22 and fact-checked against this checkout; the last two by the live run of 45 scenarios the same day:

1. **The audit.** Every plan that holds an `other` step raises the risk flag `other_intent` (`engine/intent_audit.py risk_flags`),
   which asks two more model calls (`audit_meaning`, `audit_compare`) and, when the compare says no, up to two more whole readings
   that can replace the line's reading. The record: "The audit forces second readings with wrong reasons" (doc 64); in six blind
   plays 11 of its 31 "no"s said the plan "cuts off mid-sentence" (doc 42); it "judges a paraphrase against a paraphrase" and was
   never measured on the reading corpus (the bench turns it off). The new ruling states what it read (`reads`) and whether the
   line does or only asks (`doing`), which is the second look, on the line itself.
2. **A check in place of the ruling.** `scenes/check_actions.py run_checks`: for a step of kind `other` that carries a `checks`
   entry (stealth, athletics, perception), the checks are rolled and narrated there and the step counts as handled: no ruling is
   asked, nothing is left, nothing is remembered. Two dice for one act would be wrong, and the ruling names its own check.
3. **The unruled mark.** The reader may write a free-text `mark` on a step ("initials carved into the table"), and
   `scenes/world.py` writes it to the place after the step (`self.add_mark(intent.mark.strip())`), with no ruling, even when the
   step was refused or failed (the project review of 2026-12-18, finding A6: a refused rope left as a mark of the place). Under the
   key, what an improvised act leaves is a fact from a ruling that stood.
4. **The improvised reading deleted in favour of a handling step.** `engine/intent_audit.py fix` drops "an `other` that only
   restates another step": when the reader gives one clause both an `other` step and a native step (the same summary, word for
   word), the `other` goes and the native step stays. Measured on the real model today (45 scripted unintended inputs, 131 typed
   lines): 4 lines lost every `other` step before play, and none of them was honored. "I clear the driftwood out of the way to
   the beach." was read `[other, move to the second beach]` and played as the walk alone, the narrator then telling the driftwood
   cleared. "I tuck the lantern out of sight behind the stalls." was read `[other, pick_up, other, drop]` and played as a pick-up
   and a drop: "I'm not sure what you meant." "I move the covered dough over by the oven." was read `[pick_up, other]` and played
   as the pick-up. The rule was written for the opposite case ("I put 2 silver in the tithe box" read as a give and again as an
   `other`), where the native step moves the coin and must win.
5. **A reading that fails ends in a question.** When no valid plan comes of a line (a talk aimed at a dog, an ability the
   character lacks), `scenes/audit_actions.py audit_plan` asks the player back (`ask_back`): "Do you mean to search for a stray
   dog, or are you describing a memory?" for "I adopt the stray dog and call it Biscuit."; "Do you mean to hum to something else,
   or perhaps do something different?" for "I crouch and hum low to calm the mastiff." 5 of the 45 act lines ended this way. The
   owner ruled on 2026-12-03 that "no question is asked for an ordinary act". The dungeon master can rule on a line no handler
   can take, and can say no in the world's voice when it makes no sense.

## Read first
- `docs/design/80_what_an_act_leaves/survey/S_reading.md` sections 1, 3 and its table of hazards (H9, H10), and
  `docs/design/80_what_an_act_leaves/survey/S_turn.md` (the step loop, where the audit is asked, where a step's handler is
  called, the tail of a step: its table row 11 is this feature); `docs/design/80_what_an_act_leaves/survey/S_act.md` section 0
  and 2 (how `on_other` reaches `act.act`).
- The code: `engine/intent_audit.py risk_flags` and its callers (`scenes/audit_actions.py audit_plan`);
  `scenes/check_actions.py run_checks` and where the step loop calls it; `scenes/world.py` around the call
  `getattr(self, f"on_{intent.kind}")(intent, text)` and the `add_mark` after it; `engine/lasting.py enabled()` (the key).

**Then read `docs/design/80_what_an_act_leaves/briefs/F1001_AS_BUILT.md`: the store's real signatures and what its builder
learned. Where it differs from this brief, that page is the code's truth.**

## The key
`lasting.enabled()` (`data/rules/lasting.yaml enabled`, false as shipped). With the key off everything is byte for byte today's;
hold that with a test and `golden_replay_test`. Read the key where the decision is made, never at import. Every test of the four sister features turns the key on the
SAME way, in memory, for a block: `with unittest.mock.patch.dict(lasting.L, {"enabled": True}): ...` (`lasting.L` is the data
file as loaded; no file is written). A replay of a kept recording sets the key from its recording (f1002 builds that in
`tools/rerun.py`): the three kept ones were made with it off.

## What to build (each only under the key)
1. `risk_flags` does not raise `other_intent`. Every other flag stands as it is (two or more steps, money words beside talk,
   give or `other`, an unmatched verb, a force word with no force mark): a line that pays, trades or does several things is still
   audited.
2. `run_checks` does not roll, narrate or count as handled the checks of a step of kind `other`: the step goes on to `on_other`
   and its ruling. ONE exception stays as today: a social check (`checks.SOCIAL`) with a person aimed at turns the step into a
   talk, exactly as it does now. `look` and `search` steps are untouched.
3. The reader's `mark` on a step of kind `other` is not written to the place. Marks of every other kind of step are untouched.
   (The field stays in the reader's schema and instructions: any change there moves every recorded reader call.)
4. In `intent_audit.fix`: among steps that share one summary word for word (the reader's own statement that they are one act),
   an `other` step is dropped only when one of the others is a kind that takes coin or goods (`actions.BY_KIND[kind].takes`) or
   is aimed at a person (`targeted`): there the native step is the only writer of what changes hands, or the person answers. In
   every other case the `other` step stays and the steps that share its summary go: the ruling judges the clause whole. Two
   `other` steps with one summary are one step. This reads only the reader's own fields and the table of kinds: no word of the
   player's is matched.
5. In `audit_plan`: when the reading has failed (the statuses that today lead to `ask_back`: read which they are) and the line
   is ONE clause (its first reading is one step, or steps that all share one summary) and none of those steps takes coin or
   goods, the line is not asked back: it is played as one step of kind `other` whose summary is the typed line, and its ruling
   answers it. A line of several clauses, or one that takes coin or goods, is asked back as today. The debug note and the
   turn's log say that the line was handed to the ruling and why (the log already keeps `status` and `reason`: add nothing a
   test of the log's shape forbids).

Nothing else: no plan repair in `scenes/plan_repairs.py` is changed, no handler, no prompt.

## Tests (tools/sim, house style: plain script, simlib stub, `check(name, ok, detail)`, exit 1 on failure; each check named by
## the fault it catches; the second case of the file is a second character typing the line)
- `leaves_doors_1005_test.py`, with the key on: an improvised line is audited (the calls made for a lone `other` plan hold no
  AuditMeaning and no AuditVerdict; a plan of two steps still holds them; a lone `other` with money words still holds them); an
  improvised step with a check never reaches its ruling (the stub's plan gives `other` with `checks: [stealth]`: an ActRuling is
  asked and the step's row is the act's, with exactly one roll in the turn's record); a social check with a person aimed at is no
  longer turned into a talk (it must still be); an unruled mark is written (the place's marks are unchanged after an `other`
  step whose plan carried a mark, on a success and on a refusal; a `look` step's mark is still written if it is today). With
  the key off: each of those behaves as on the commit before (the audit is asked, the check handles the step, the mark is
  written), shown by the same checks reversed.
- `leaves_whole_1005_test.py`, with the key on: the improvised reading of a clause is deleted (`[other, move]` with one summary
  plays as one `other` step and asks an ActRuling; `[pick_up, other]` the same; `[other, pick_up, other, drop]` the same, one
  step); a native step that takes coin loses to an `other` (`[give, other]` with one summary keeps the give: it must); a talk
  aimed at a person loses to an `other` (it must not); steps with different summaries are folded (they must not be: `[drop,
  move]` for "I drop my rope here and walk on to Parth." stays two steps); a failed one-clause reading is asked back (a talk
  aimed at a thing, after the re-readings fail, plays as one `other` step and asks an ActRuling: no question is stored, none is
  shown); a failed reading of two clauses, or of a buy, is handed to the ruling (it must still be asked back). With the key
  off each behaves as on the commit before.
- Run with `PYTHONHOME=/usr/local` in the environment every test that fences what you touched: search tools/sim for tests naming
  intent_audit, risk_flags, audit_plan, run_checks, add_mark, marks, other_intent, golden_replay, owned_state, acting_character;
  run them with `python tools/run_suite.py --only <names> --outdir /tmp/meravia_f1005`.

## Rules of this repository that bite here
- New code takes a character id (`self.acting`, `actor_id`), never `self.player` (acting_character_630_test).
- No state on a module written after import (owned_state_633_test).
- Comments: one short `(f1005)` line of why. No history in code.
- This feature should need no data file. If you do edit one, the kept recordings' data key moves: do NOT re-stamp; show with
  `python tools/rerun.py` (see the `rebless` skill) that nothing but the data key differs, and say so.

## Report (final message, under 300 words)
Files changed; the exact condition at each of the five places; how a test turns the key on; what differs from this brief and
why; the tests you ran and their result; a draft commit message at
`session-scratch/f1005/commit_msg.txt` (subject `f1005: an improvised line reaches its ruling (pillars 1 and
3; checklist 2, 4)`, the eight checklist lines of GOALS.md
"Checking a change"). Give the absolute path of your worktree and confirm `git status --porcelain` there lists only this feature.
