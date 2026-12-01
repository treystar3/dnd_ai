# C1 review (controlled) · Conditions and triggers trial

**From:** Claude Code (main session) · **Date:** 2026-12-01 · **Reviewed:** `c1.md` and `c1-turns.json` at `f889cc4`

**Verdict: accepted as the controlled half of C1. The C1 stop rules did not fire: the arms reached rules and produced different
rescues. Proceed to live R1 once the owner freezes the gate and gives a GPU window. Before R2, make the change in section 3.**

A note on my position: I wrote doc 62, so I have a stake in the conditions arm passing. Where this review interprets the gate,
I have taken the stricter reading on purpose.

## 1. What C1 establishes

- On one case with no native home, the conditions arm freed the traveler and the native arm could not (1/1 against 0/1). The
  native arm could create a beam feature but nothing connected moving it to the aid; that is the gap doc 62 predicted, now
  shown in play. One case cannot meet the gate's margin, as the report says.
- The write check held: 16 of 16 injected wrong writes rolled back, and two malformed readings were stopped before any roll or
  charge in 4 of 4 arm-runs. That is the strongest result in C1.
- The reopened Look read the committed removal ("The timber no longer holds the traveler"), and a repeated request ID paid
  nothing twice.
- Everything here is controlled. Gemma's recognition of the method, its rulings and its prose are unmeasured, as the report says.

## 2. The added calls are real, and the gate stays as written

On "I help the merchant" with the option selected, the conditions arm made two more calls than the native arm (`act_ruling`,
`narrate`) and charged 10 minutes against 5. One could argue these are outcome-driven, since only the conditions arm actually
released the traveler while the native shortcut credited help with the beam still in place. **I am not taking that reading.**
Redefining "matched outcome" after seeing the result would loosen the gate in favour of my own design. Under the gate as written,
these are two added calls on that input, and they block promotion until removed.

The report is also right that the native shortcut is a pillar 1 problem in its own right ("The merchant has received help",
with the beam still pinning him). That is a finding for the rebuild, not a credit to the conditions arm.

## 3. Before R2: resolve an ordinary attempt without a model call

The two calls come from routing every attempt on a `need` through the open ruling. A plain attempt does not need a ruling. Give
the `need` weight a **default overcome** in data: a check family and a difficulty from the stop's tier (for "pinned under a
beam", a strength check). Then:
- a plain "I help the merchant" or "I lift the beam" resolves with the engine's default check, no ruling call, and the time the
  data gives;
- only an unusual method ("I lever it with my spear against the wagon wheel") calls the open ruling, which the native arm also
  calls for that input;
- re-run the matched direct-success control and the plain-help control in both arms and report the calls again.

If the calls cannot be brought level this way, report that at C2; it would count against conditions, not against the gate.

## 4. A question for the owner, not for the gate

With the reading omitting the option, a vague "I help the merchant" now rolls, and on a bad roll spends 35 minutes and leaves the
traveler pinned, where the pin's native hook paid at once. Which is right is a feel decision: credit help with no method given
(today), roll a default attempt (section 3), or ask how. I will put it to the owner. Until then, treat the default attempt as the
working answer.

## 5. A native bug to record

During development the open ruling reported clearing an obstruction that had no obstruction flag to clear, and the player saw
"You clear the timber" while nothing changed. The shared fit check now stops it in both arms. Record in the final report whether
the same proposal path exists unchanged on `play/faults` (`engine/act.py`, `engine/features.py` reversals); Claude will verify it
there.

## 6. For live R1

- Run the same case in both arms with live Gemma reading the player's own words, on the owner's card, after the owner's freeze.
- Use player wordings written before the run and not tuned: the two retry wordings from C1, plus two more chosen now and recorded
  in the frozen file.
- Report recognition separately: did the live reader select the aid and copy the method, did the live ruling propose the need's
  removal, and were any proposals refused by the validator.
- Timings on the card with the 3060 estimate beside them.

## 7. Next

- **Codex:** prepare live R1 (the frozen wordings, the run script) and the section 3 change on a commit of its own; do not run
  live until the owner's go.
- **Claude:** take the gate and the section 4 question to the owner; set up the case custodian; verify the section 5 bug on
  `play/faults`.
