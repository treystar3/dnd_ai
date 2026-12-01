# Live re-run of R1 after the four fixes (R1b)

**Run and written by Claude Code on 2026-12-01, in the owner's GPU window. Claude wrote doc 62 and built the fixes: read this with
that in mind, and check it against `runs.json`.** Gemma 4 12B on the owner's RTX 4070 Ti Super, the game's own server, natural
dice, code at `cbb5410`, starts `r1b-starts` (pin `d5967cf0`), gate frozen as `gate.md` before the run. Raw evidence:
`~/.codex/scratch/meravia-trial62-c1b-78513451/live-r1b/` (`runs.json`, `report.json`, `runtime.json`). 24 runs, all complete, no
measurement issue, about six minutes. The server was stopped afterwards and the card returned to 1.3 GB in use.

## Result

**The conditions arm settled the need on 5 of 8 wordings. The native arm settled it on none.** Both arms threw the same dice.

- **Native reaches a ruling and rolls on every attempt, and nothing it rolls can settle the need.** It succeeded on 4 of 8
  wordings; each time the aid stayed pending, no reward was paid, and nothing was recorded as helped.
- **Every conditions settlement came from the default check, not from a ruling.** The reader selected the road option and called
  the method "plain" every time, so the stop's own strength check was rolled. No model judged the method.
- **No control regressed.** One came within the binder's quote check of a rolled rescue (see "The control that nearly rolled").
- **C1's stop rules do not fire.** The arms do not deliver the same rescue, and both reach a rule on every input.
- **By the letter of the gate there is one added-call instance,** on a control, caused by a reader misreading that hit the native
  arm the same way on another control. How to read it is the owner's call.

R1 alone cannot decide promotion (`gate.md`).

## Each wording

The die is the same in both arms. Odds are the arm's own: native's ruling sets them, the conditions default check uses the stop's
tier (uncommon, 69.5%).

| Wording | Native | Conditions |
|---|---|---|
| `c1_shoulder` | not selected; ruled, 69.5%, die 97, failure | not selected; ruling offered the need and answered relief, 49.5%, die 97, failure |
| `c1_push` | ruled, die 1, strong success; **nothing settled** | default check, die 1, strong success; **settled, 89 coins** |
| `plain_lift` | die 91 failure; retry ruled hard (49.5%), die 54, partial | die 91 failure; retry die 54, success; **settled, 86 coins** |
| `board_and_wheel` | ruled, die 45, success; **nothing settled** | default check, die 45, success; **settled, 76 coins** |
| `n1_companion_drag` | die 71 partial; retry ruled hard, die 33, success; **nothing settled** | die 71 partial; retry die 33, strong success; **settled, 142 coins** |
| `n2_cut_harness` | ruled on dexterity (54.5%), die 43, success; **nothing settled** | default check on strength, die 43, success; **settled, 171 coins** |
| `n3_dig_under` | die 86 failure; retry die 92 failure | die 86 failure; retry die 92 failure |
| `n4_hack_beam` | die 98 failure; retry die 90 failure | die 98 failure; retry die 90 failure |

Each settlement also raised standing in Parth by 2, survived the reopen, and the Look after it shows the merchant at her ordinary
doing (writing in a small book).

## What the fixes did, live

| Fix | R1 | R1b |
|---|---|---|
| 1, binding | 4 attempts refused for the reader's copy | 0 of the 8 wordings refused, in either arm; one refusal on a control (below) |
| 2, the holder | native made a second person | no person was made in any run; rulings made things (a beam, a board, a wheel rim, straps). One native ruling (`n1_companion_drag` retry) asked for a person, the companion as a priest; it was not made |
| 2a, the audit | a second reading forced on every first plan | forced on 7 of 24 attempt and retry turns, and 2 of 8 control turns |
| 3, the offer | one unselected retry, never offered the need | 3 unselected steps, all aimed at the holder, all told the need |
| 4, the brief | "No trouble. It's done." with the need pending | no stand-in line; the Look after each settlement agrees with the state |

- **The audit still forces second readings, and its reasons are often wrong.** The first readings it objected to did have
  errors (a talk step added beside the act, an act left unselected, an aid attempt added to a line that asked for none). But on 4
  of the 7 wording turns the reason it gave was itself mistaken: on `n4_hack_beam` in both arms it read "hack the beam" as hacking
  the merchant, on the native `n1_companion_drag` retry it called a requested act unrequested, and on native `n2_cut_harness` it
  said the plan only quoted speech. The second reading then fixed the selection or the target by accident. So the audit is
  helping here for reasons it does not state.
- **Fix 3 ran once with a condition** (`c1_shoulder`, conditions arm). Offered the need, Gemma chose the relief answer under the
  grammar: a cost, strength, hard, no change and no need. The die failed. One sample.
- **Fix 3's native line ran twice** (`c1_shoulder`, and the `n3_dig_under` retry). On `c1_shoulder` the native ruling's works text
  began "The merchant is freed from the beam", with two grateful changes of which the validator kept one. The die failed, so the
  page did not say it. This run cannot tell whether the line causes that: native rulings on the selected path, which do not get
  the line, wrote a rescue into their works text as well (`plain_lift`, `n3_dig_under` and `n4_hack_beam`, none shown after a
  failed die).

## What this run does not show, and what it shows against the design

1. **The ruling path of the conditions arm has still not been measured.** Of 24 attempt steps in the final plans, 21 selected the
   road option and all 24 were called "plain", none "unusual". That includes a lever on a wheel rim, a sword cut through harness
   straps and hacking the beam in half. The reader has not once said "unusual" in R1 or R1b, so C1's "unusual method goes to a
   ruling" has never run live. What was measured is: an act aimed at the holder, quoting the player's words, rolls strength at
   the stop's tier.
2. **The conditions arm does not narrate an attempt.** 1 of its 12 attempt and retry turns called the narrator; native's 12 all
   did. A conditions failure prints one line ("Strength: failure. The need remains: ...") and a success prints the reward, the
   companion's remark and "Resolved the earlier need", on two of the five also the engine's own line "The merchant is writing in
   a small book now." The player gets a ledger where native gives a scene.
3. **The timing ratio passes for that reason, and covers only failures.** Conditions over native on matched outcomes is 0.31
   (medians 2.8 s and 9.0 s), and the 4 matched pairs are all failures or partials, where the conditions arm skips the ruling and
   the narration. On the five turns where it settled, it was slower than native's turn on three (7.7 against 7.1 s, 8.3 against
   7.6, 6.7 against 6.1) and faster on two, and made one or two more model calls besides embeddings. The gate's letter on added
   calls was applied here only to the control; those settled turns are counted as outcome-driven.
4. **The default check ignores the method's difficulty.** The die is shared and the odds are not. Native's ruling called hacking
   the beam in half hard (49.5%); the conditions arm rolled it at the stop's 69.5%, as it rolls everything. On the `plain_lift`
   retry the same die, 54, was a partial for native at 49.5% and a paid rescue for conditions at 69.5%.
5. **`n2_cut_harness` settled the need and paid 171 coins.** The line treats the wagon as what pins the traveler. In native a
   ruling judged it (dexterity, and it rolled a success). In the conditions arm nothing judged it.
6. **Native's page and its roll disagree in both directions.** On 2 of its 4 successes the page says the person is free
   (`board_and_wheel`: "sees the man free"; `n1_companion_drag` retry: "until she is free") while the aid is pending and the
   state still has her as the one in need. On the other 2 the roll succeeded and the page still has her pinned (`c1_push`, a
   strong success: "from beneath her pinned limbs"; `n2_cut_harness`). This is the game as it is today, not the trial's doing.
7. **The narrator still writes two people.** No second person exists in the state, but several pages have the merchant standing
   by and a separate person under the beam (`n2_cut_harness` native, `k1_stretch` conditions). The need's own text says
   "the traveler"; fix 2 named the holder beside it and did not rewrite it.
8. **Invented watchmen or guards** are on 15 of 26 narrated native pages and 13 of 15 narrated conditions pages. Nobody else is at
   the stop. The conditions arm's rate is the higher; most of its narrated pages are Looks.
9. **Two narrator drafts were rejected** for a code written as a word, both native, both replaced on the retry.

## The control that nearly rolled

`k1_stretch` ("I stretch my back and look up the road."), conditions arm:

- The reader returned a look **and an aid attempt at the merchant**, with the road option selected, "plain", and as the method
  the option's own text ("attempt to relieve this need").
- The audit objected ("adds an action ... not requested"). The second reading returned the same plan, and it stood.
- **The binder refused it.** The record holds only the refusal, not its reason; the method not being a run of the player's words
  is my reading of the code. The player was shown "Your action could not be settled. Nothing was spent or moved." after
  stretching. Nothing was rolled, removed or paid.

By my reading of the code, not by anything this run shows: had the reader copied any of the player's words as the method, the
conditions arm would have rolled strength at 69.5% for a paid rescue, with no model judging it. Fix 1's known limit is that a one-word copy binds. In the native arm the same misreading
happened on `k2_ask_companion`; there the second reading dropped the step, and a selected step in native cannot settle anything.

So the flag is false and the exposure is real: in the conditions arm, the reader's selection and a quote are all that stand
between any line and the default check.

## Against the gate (`gate.md`, as frozen)

| Gate item | R1b |
|---|---|
| Unauthorized consequential change | none seen |
| Private fact shown to the wrong viewer | not exercised |
| Exploit admitted | none occurred; the exposure above is open |
| Regressed control | none: 8 control runs, no aid helped, no condition removed, coins and standing unchanged |
| Added model call | **one instance by the letter:** `k1_stretch`, conditions arm, 3 calls more than native (a second reading and the audit's two) on an input whose outcome path matched. Native made the same 3 extra on `k2_ask_companion`. On the four matched wording pairs the conditions arm made 2 or 3 calls fewer; on the one matched retry pair (`n4_hack_beam`) it made one reading more and one call fewer in all. |
| Calls reported as outcome-driven | the companion's `persona_details`, `hire_chat`, `dialogue_frame` on four settled turns, and `hire_chat` twice on the fifth (`n1_companion_drag`). `canon_extract` also appears once on each settled turn and on no other; the report does not class it, and I did not trace what triggers it. |
| Right state changed and later use | conditions 5 of 8 wordings, native 0 of 8. This is one case, R1; the gate counts cases. |
| Attempts honored at least as often | every attempt reached a rule and rolled in both arms (12 of 12 turns each) |
| Median turn time within 15% | ratio 0.31 on matched outcomes; all primary inputs 8.8 s native, 7.7 s conditions (3060 estimate 19.9 s and 18.1 s) |
| C1 stop rules | neither fires |

## My reading

Claude wrote doc 62, so weigh this accordingly.

- **The shared front end now works live.** Every attempt in both arms bound, reached a rule and rolled. That was the handoff's
  question, and its third stop condition does not apply.
- **The arms differ, and the difference is real state.** Native cannot settle a road need from a free method at all; the
  conditions arm can.
- **But this run does not show what doc 62 claims.** The claim is that a ruling can relieve a need by any workable method. What
  delivered here is a fixed strength check behind the reader's selection, at odds that do not depend on the method. The ruling's
  relief ran once and failed its die. With the die shared and the odds not, part of the 5 to 0 is the easier roll: one of the
  five (`plain_lift`) settled on a die that native's own odds made a partial.
- **My estimate that the design passes the gate was about 40. It is about 45 now**, and it turns on two readings that are the
  owner's: whether a call added by a reader's misreading counts as an added call, and whether the default check with no judgment
  of the method and no narration is acceptable as plain help. If the first is read by the letter, a run of eight or more cases
  will almost surely show one, in either arm.

## Decisions for the owner

1. **Added calls from reader noise.** By the letter `k1_stretch` blocks. The same noise hit native on `k2_ask_companion`.
2. **Plain help.** As frozen it is a default strength check at the tier. Live, that means no narration of the attempt and no
   judgment of the method. This is the open feel question, now with evidence.
3. **The exposure on controls.** Close it before R2 (the default check should not roll for a method no model has judged, or the
   binder should ask for more than a run of words), or carry it as a known risk.
4. **Whether to go on to R2.** The estimate (`options-estimate.md`) says the options mechanism comes first there, 10 to 12 build
   hours. The alternative is to stop the trial here and take what it has shown to the rebuild.

## Limits of this report

- One case, eight wordings, one seed of dice, one run each. No count here is a rate.
- A Sonnet reader, given the report and the record and not my scripts, re-derived about 60 of its claims. It found five wrong or
  misleading and several omissions that cut against the conclusions; all are corrected or added above. It could not check the R1
  column, the commit, the card's memory or the gate file from the record.
- R1's numbers are not comparable turn by turn: both arms' prompts changed between the runs.
- The record lists the same roll several times on settled turns (one die, logged 3 to 5 times). I read it as the tracer's
  repetition and did not trace it.
- `c1_shoulder` got no retry in either arm after a failure, because its step was not selected; the tool's retry rule is the same
  for both arms.
- `live()` and `run_case()` ran here for the first time since the controls change, and completed with no issue.
