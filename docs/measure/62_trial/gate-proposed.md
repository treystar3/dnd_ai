# Gate, as proposed, recorded before live R1

**Recorded by Claude Code on 2026-12-01, before any live R1 request. Status: proposed, awaiting the owner's freeze.** The owner
asked Claude to run live R1 in Codex's place without yet answering the freeze. This file fixes the wording in force before the
run, so any later change by the owner shows against it. Live R1 alone cannot decide promotion; only C1's stop rules apply to it.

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

**Working answer on plain help** (the owner's feel question, still open): a default strength check at the stop's tier.
