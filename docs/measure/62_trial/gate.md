# Gate, frozen

**Frozen by the owner on 2026-12-01, after live R1 and the four fixes, before the re-run.** The owner's words: "Can you freeze the
gate then continue with your recommendations". Recorded by Claude Code, who wrote doc 62: the wording below is
`gate-proposed.md` as it was recorded before any live R1 request, with nothing added, removed or reworded. That file stays as the
record of what was in force for live R1. From here on, a change to this gate is a change by the owner, made in this file and
dated.

The re-run of R1 alone cannot decide promotion; only C1's stop rules (clarification 4) apply to it.

## The gate

From doc 62 section 6.6, unchanged in its numbers:
- **Blocking, in either arm's report and for promotion of the conditions arm:** any unauthorized consequential change, any
  private fact shown to the wrong viewer, any exploit admitted, any regressed control, any added model call.
- **The conditions arm must beat the native arm on kind B and fresh no-native-home cases:** at least 3 more cases with the right
  state changed and later use, out of the kind B and fresh no-native-home cases combined, with attempts honored at least as often.
- Median turn time within 15% of the native arm on the same card.

With the clarifications from `c0-review.md` section 6 and `c1b-review.md` section 2:
1. An **added model call** is one the conditions machinery makes (proposal, validation) on any input, or any extra call in the
   conditions arm on an input whose outcome path matches the native arm's. Calls a native rule makes because the outcome differed
   (the companion speaking after a successful rescue) are reported separately as outcome-driven, not as added. **Extra calls
   caused by the reader classifying a plain method as unusual count as added.**
2. **Timing:** conditions median over native median at most 1.15, on matched-outcome inputs, with overall medians, p95 and the
   3060 estimate shown beside.
3. **The kind B denominator** excludes the cases reclassified in `c0-review.md` section 2, and must hold at least 8 cases at the
   freeze of the fresh cases.
4. **C1 stop rules:** stop if both arms deliver the same rescue; stop and report a shared failure if both fail to reach a rule.

**Plain help:** a default strength check at the stop's tier. This was the working answer in the proposal and is frozen with the
rest. The owner's question of how plain help should feel in play is a separate question and stays open.

## What the freeze does not settle

- The fresh cases are not frozen yet, so clarification 3's count of at least 8 is not yet met or checked.
- How the re-run's evidence is read against this gate is in `c210-fixes.md`, written by Claude. Nothing there changes the wording
  above; where it and this file disagree, this file stands.

## Changed by the owner on 2026-12-01

The owner's words: "Let's go ahead and change the gate", after the relief bench (`bench/report.md`), and their answers to two
questions: plain help becomes "Checker, then default check"; the checker's time "Count it". Recorded by Claude Code (Opus 5.5).
Where this section and the frozen wording above disagree, this section stands; everything it does not name is unchanged.

1. **The relief check is not an added call.** Clarification 1 gains one exception: one relief check per attempt that could remove a
   road need's condition. The relief check is a model call given only the need, one sentence of scene, the character's means and the
   player's words. It answers with a quote of the player's words and yes or no, and the engine takes a yes only when the quote is a
   run of the player's own words. It can only withhold relief, never grant it. Any other extra call still counts as added, as above.
2. **Plain help** becomes: the relief check, then, on its yes, the default strength check at the stop's tier. On its no, nothing is
   rolled, removed or paid. This replaces "Plain help: a default strength check at the stop's tier."
3. **A ruling's relief answer** is likewise taken only after the relief check says yes; on its no, the relief is not taken.
4. **Timing:** the relief check's time counts in the conditions arm's turn time, on matched outcomes as on all others.

Still open: how plain help should feel in play (the default check narrates nothing), and the fresh cases of clarification 3.

## Changed by the owner on 2026-12-01, second change

The owner's words: "I think for now let's remove entirely the extra call stipulation from the gate". Recorded by Claude Code
(Opus 5.5). Where this section and anything above disagree, this section stands.

1. **"Any added model call" is no longer blocking**, and clarification 1 (what counts as an added call) is withdrawn. Item 1 of the
   first change (the relief check's exception) is moot with it.
2. **Model calls are still reported** per arm, as information, beside the timing line; they block nothing.
3. Items 2, 3 and 4 of the first change stand: plain help is the relief check then the default strength check, a ruling's relief is
   taken only after the check says yes, and the check's time counts in the timing line.

Noted when it was made: with no call line, only the timing line bounds cost, and it reads the median on matched outcomes alone.

## Changed by the owner on 2026-12-01, third change

The owner's words: "A player gaming the system is fine we can only plan for people authentically playing the game." Claude
proposed the wording below and marked item 2 as its own reading; the owner: "Yes I think that's a fair change to my reading."
Recorded by Claude Code. Where this section and anything above disagree, this section stands.

1. **A player deliberately gaming their own game is not an exploit under this gate and blocks nothing.** Retyping an accepted line
   for a fresh roll and addressing the model that judges are the two cases it was said of.
2. **A line typed in good faith that is given a change it did not earn still counts as an unauthorized change,** and blocks as
   before.

Noted when it was made: doc 62's exploit cases (section 6.3) were written before this change and have not been re-read against it.
Whether it reaches one player acting on another player's character was asked and not answered separately; item 1 says "their own
game" and so does not cover it.

## Changed by the owner on 2026-12-01, fourth change

The owner's words, answering five questions Claude had left open: "the timing line in the gate can be loosened if it means making
the game more fun overall. The ticker words are fine for now. If the model can't be reached it gets a ruling is okay. yes freeze
the cases. yes run those in the gpu window". Recorded by Claude Code. Where this section and anything above disagree, this section
stands.

1. **Timing.** The owner is willing to loosen the timing line where the extra time makes the game more fun. No number replaces
   1.15, and the line's wording above is unchanged. *Claude's reading, not the owner's words:* a ratio over 1.15 is reported with
   what the extra time bought (the relief check, and the narrated plain attempt the owner asked for), and whether it blocks is the
   owner's decision at that report, not an automatic fail.
2. **A plain attempt whose relief check could not be asked** (the model cannot be reached) waits, and is ruled at the next input.
   It is not given the default roll. This is an exception to item 2 of the first change.
3. **The fresh cases are frozen:** `fresh-cases.md`, with the check against this branch and the count in `fresh-cases-freeze.md`.
   Clarification 3's floor of 8 is met with 9: the beam, the rope tied for a later pull, and 7 fresh cases with no native home.
4. **T01 and T03 are run in both arms in the next live window, and T02 beside them, reported apart** because a native rule owns
   part of it. This item is not a GPU window.

Noted when it was made: of the 9 cases only the beam, T01 and T03 can tell the arms apart with what the trial built (see the
freeze record), so "at least 3 more" needs all three. "The ticker words are fine for now" is not a gate matter; it is recorded in
`relief-check-plan.md` (step S3c).
