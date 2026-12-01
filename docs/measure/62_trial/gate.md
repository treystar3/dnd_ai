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
