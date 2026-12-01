# C1 live · The beam rescue on live Gemma

**Run by Claude Code in Codex's place, at the owner's request, 2026-12-01.** Codex's runner `tools/road_rescue_live.py` and its
frozen inputs and starts, unchanged. Gemma 4 12B on the owner's RTX 4070 Ti SUPER, the game's own server hosted by
`runtime.start_for_game()` from a scratch run folder; the server was stopped afterwards and the card's memory returned to its
baseline. Gate recorded beforehand as `gate-proposed.md`. Raw evidence: `~/.codex/scratch/meravia-trial62-c1b-78513451/live-r1/`
(`runs.json`, `report.json`, `runtime.json`). Claude wrote doc 62; read this with that in mind, and check it against `runs.json`.

## Result: inconclusive on the design, conclusive on a shared fault

**No live rescue in either arm: conditions 0 of 4, native 0 of 4.** The design question (does a condition let the game honor a
method native rules cannot) was not reached, because the shared front end failed first. This is doc 62 section 5 item 2: "the
reader never reaches any rule ... the trial says nothing about conditions until that is fixed."

| Wording | Native | Conditions |
|---|---|---|
| `c1_shoulder` "I wedge my shoulder beneath the timber and heave until the traveler can crawl clear." | Bound; open ruling; failed roll (97). Retry: open ruling, success (21); aid still pending | Bound as plain; default check failed (97). Retry: the reading did not select the aid, so a generic ruling with no condition offered; success (21); **need still present** |
| `c1_push` "I push against the underside of the fallen beam until the traveler can slide free." | **Misread**: the sentence put in `speech`, destination `parth`. Refused | Selected the aid; method copied without "I " and the full stop. **Refused at binding** |
| `plain_lift` "I lift the beam." | Selected the aid; copied "lift the beam". **Refused at binding** | Same reading, same refusal |
| `board_and_wheel` "I slide a loose board ... use the wheel rim as a fulcrum." | Bound; open ruling made the board and wheel rim real; success (45); aid still pending | Selected the aid; copied without "I ". **Refused at binding** |

## What failed, in order of importance

1. **The binder demands a verbatim copy** (`scenes/road_reading.py:70`, `step.method_source == text`). Gemma selected the right
   option and the right person in every first reading, and copied the method faithfully but without the leading "I" in 5 of 8
   runs. All 5 were refused with "Your action could not be settled. Nothing was spent or moved." One further native run was a
   genuine misread. This is the c209 failure (strict word spans) rebuilt in the part shared by both arms. Compare normalized text
   (case, the subject pronoun, surrounding punctuation), or accept a faithful clause that the input contains; keep the refusal
   for a method that is not in the input.
2. **The pinned person is "the merchant" while the need says "the traveler".** Nenn Locke's role is merchant; the scene lists "the
   merchant"; the need reads "A fallen beam pins the traveler." On every input the audit's second reading flagged the first plan
   as "an action involving a merchant, which is unrelated to the player's intent", forcing a second interpret call (four calls
   before any rule). A fixture inconsistency shared by both arms. Name the holder as the scene names them.
3. **Prose claimed release that did not happen, in both arms, live.** Native retry: "gratitude shows clearly in his eyes for the
   help rendered today" with the aid pending; its Look then said "No trouble. It's done." Conditions retry: "the heavy timber that
   pinned a man down lies motionless" with the need still present; its Look then said "the traveler remains trapped under the
   timber beam". The narrator protection that held under supplied answers did not hold on live drafts. A pillar 1 failure that
   reached the page.
4. **A retry can leave the option it needs.** On the conditions retry the reading did not select the aid, so the open ruling ran
   without the need's ID and its success changed nothing. The need should stay offered to the ruling while it is present at that
   stop, whatever the reader chose.
5. Pages also invented "two watchmen" who are not in the scene's people (the c209 watchman problem again).

## Cost (live, matched-outcome inputs)

Median wall time on the card: native 4.86 s, conditions 4.49 s (ratio 0.92); 3060 estimates 10.6 s and 9.9 s; worst primary
input 12.6 s native (30 s estimated on a 3060). Not meaningful for the gate: the conditions arm is faster mostly because it was
refused earlier. The repeat/copied second read fired 0 times.

## What C1's stop rules say

Neither arm delivered a rescue live, and the failures are shared front-end faults. Treat it as the shared-failure stop: **R2 does
not start.** Fix items 1, 2 and 4 in both arms, and item 3's narration check against live drafts; then re-run live R1 on the four
frozen wordings **plus four new ones written before the re-run**, so the fix is not tuned to these sentences.

## Confidence after this run (Claude's)

- The front end is fixable: item 1 is a one-line strictness choice and items 2 and 4 are small. High confidence.
- The narration protection failing live (item 3) is the more serious finding, and it is not about conditions at all.
- Whether conditions add anything is untested live. My estimate that the design passes the gate stays about 40.
