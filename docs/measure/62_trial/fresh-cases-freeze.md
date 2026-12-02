# Fresh cases, frozen

**Frozen by the owner on 2026-12-01.** The owner's words: "yes freeze the cases". Recorded by Claude Code.

## What is frozen

- `fresh-cases.md` in this folder: twelve cases, T01 to T12. It is a byte-for-byte copy of `docs/measure/fresh_cases/cases.md` in
  the main checkout (untracked there), sha256 `0239bfb0cdc79112210fce3e136b03f81d674b8f68a75f7771d71b24ca73c769`. It is not edited
  here and must not be: a correction goes in this file, dated.
- It was written on 2026-12-01 by another session, from a prompt Claude wrote in this one. The prompt told that session not to read
  doc 62, the trial's folder or this branch. Its own closing note ("Uncertainties and access") says what it opened.
- Its "Existing rule" answers were checked against the main checkout (`play/faults`, `61b06eb`), not against this branch. This
  branch differs from that one in 820 files, so the answers were checked again here.

## The check against this branch

Two read-only Sonnet readers, one for T01 to T05 and one for T06 to T09 and T11. Each was told to read nothing under `docs/`, to
answer from the code with `condition_needs` off, and to use the cases' own definitions of Yes, Partly and No. Their notes are
`fresh-cases-check-a.md` and `fresh-cases-check-b.md`, as they wrote them. Nothing was run.

| Case | The writer's answer | Against this branch | No native home here |
|---|---|---|---|
| T01 skiff tied for the ferryman | No | No. A ferry rule exists here (`engine/ferry_order.py`), but for the one enrolled ferry at Parth and a rope the player holds; nothing joins a boat to a post. The reader: about 80% sure | yes |
| T02 split grain sack | Partly | Partly. A broken object can be mended; nothing holds contents or reads the seam when the sack is lifted | no |
| T03 cloak on the thorn hedge | No | No | yes |
| T04 knock at dawn | No | No | yes |
| T05 rope ladder in a camp fight | Partly | Partly. A blocked edge is saved and read, and a spell's wall can write one; nothing hauls a ladder | no |
| T06 two whistles for Pip | No | No | yes |
| T07 dough by the oven | No | No. Where an enrolled object rests is saved (c201); nothing reads an hour in the warmth | yes |
| T08 rubbing of an inscription | No | No | yes |
| T09 crooked scales | No | No, borderline. `scenes/physical_request.py` can save a setting on an object, but only for a conditional line, which none of the case's three lines is, and the later reader is only the description | yes |
| T10 bandage for the companion | Yes | not checked here | no |
| T11 the clerk's seal | No | **Partly.** `engine/folio_seal.py` owns a wax closure that is intact until opened and broken after. It has no stamp, no impression and no recipient who sees it | no |
| T12 driftwood at the tidal beach | Yes | not checked here | no |

## The count for clarification 3 of the gate

- Fresh cases with no native home on this branch: **7** (T01, T03, T04, T06, T07, T08, T09).
- Kind B cases left after `c0-review.md` section 2: the beam, the rope tied for a later pull, and the boar only if that boar has an
  identity a later rule can read (not established, so not counted).
- Together: **9**. The floor is 8. It is still met if T09 is moved to Partly (8), and not met if a second case is.

## What the count does not show (Claude's notes, not the owner's)

1. **Only three of the nine can tell the arms apart.** The trial built the road stop and nothing else. The rope case of doc 62 was
   never built. T04, T06, T07, T08 and T09 have no road stop, and neither arm has anything to attempt them with, so both arms are
   expected to fail them alike. "At least 3 more cases" can therefore be met only if the conditions arm gets the beam, T01 and T03
   all right and the native arm gets none of them.
2. **T02 is Partly.** It is run and reported apart and does not count toward the 3.
3. **Every "existing rule" answer is from reading code.** No case was played. T10 and T12 were not read against this branch; they
   are marked as having a rule and are not in the count either way.
4. **The setups ask for things the live tool may not give:** one player character, a level 1 helper with neutral reputation, the aid
   reward fixed at 32 copper, hand-placed things (a skiff and its post, a sack and a tray, a cloak and a hedge), and a later event in
   the world rather than a later line (the ferryman lets go; the farmer lifts the sack; the courier walks three paces). The run's
   report must say, per case, what the tool set up, what it could not, and what was typed to stand for the later event.
5. **The later event is the hard part.** In neither arm is there a skiff, a sack or a cloak in the game's state. What the
   conditions arm holds is the stranger's predicament as a condition; what the native arm holds is that the stranger was helped.
   Whether either shows up rightly on the page after reopening is what the run can observe.

## To be run

The owner on 2026-12-01: "yes run those in the gpu window", of T01 and T03, and T02 reported apart. Both arms, each case's three
wordings. The expectations for each run are written and committed before the window. This note is not a GPU window.
