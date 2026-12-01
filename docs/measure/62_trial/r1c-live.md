# R1 with the default check switched off: the ruling measured (R1c)

**Run and written by Claude Code on 2026-12-01, in the owner's GPU window. Claude wrote doc 62, built the fixes and proposed this
run: read it with that in mind, and check it against `runs.json`.** Gemma 4 12B on the owner's RTX 4070 Ti Super, the game's own
server, natural dice, code at `a8ea4d1`, starts `r1c-starts` (pin `c2263825`, native `91080ac8`, conditions `d0a8753c`), the same
eight wordings and four controls as R1b (`r1b-live-inputs.json`, sha `b91c4676`). Raw evidence:
`~/.codex/scratch/meravia-trial62-c1b-78513451/live-r1c/` (`runs.json`, `report.json`, `runtime.json`). 24 runs, all complete, no
measurement issue, about seven minutes. The server was stopped afterwards and the card returned to 1.3 GB in use.

**This run is a measuring variant, not the frozen design.** `gate.md` freezes plain help as a default strength check at the stop's
tier. Here that check was switched off (`condition_default_check: false`, patched into both arms by the tool), so every attempt in
the conditions arm went on to the open ruling. The owner approved it on 2026-12-01: "Yes do one more run", in answer to my
proposal to "send every selected attempt to the ruling instead of the default check". `road.yaml` still ships the frozen value.
Nothing here is evidence under the gate's plain-help line, and a change to that line is the owner's, made in `gate.md`.

## Result

**With a ruling in both arms, the conditions arm settled the need on 4 of 8 wordings, the four where the native arm's attempt also
succeeded. The native arm settled none.** Both arms threw the same dice. That the four coincide is arithmetic, not two judgments
agreeing: with the same die and odds never better than native's, the conditions arm can only succeed where native does.

- **The relief answer was chosen every time it was offered, and changed the state every time the die allowed.** All 8 fresh
  rulings in the conditions arm were offered the condition and all 8 answered with relief, under the grammar. The validator
  accepted all 8 and dropped nothing. The 4 that rolled a success removed the condition, paid, and survived the reopen. So the
  answer has 8 samples and the change of state has 4, at one stop, on one seed.
- **Nothing shows the ruling judging the method.** All 8 reliefs were "strength, hard" (49.5%), whatever the method: a shoulder, a
  lever, a companion, a sword through harness straps, digging with bare hands. It never declined. The set holds no method that
  should be declined, so declining was not tested. The prompt tells the ruling to propose relief if the stated method acts to
  relieve the need, so 8 of 8 is also what a model following the instruction without weighing the method would give.
- **The conditions arm rolled at worse odds than the native arm and still matched it.** Native ruled "fair" on 7 of its 8 first
  attempts (69.5% on six of them, 54.5% on the one it made a dexterity check). In R1b the default check gave the conditions arm 69.5% on everything; one of R1b's five settlements
  (`plain_lift`, die 54) is a partial at 49.5% and did not settle here.
- **The narration is back, and the ledger says less.** 12 of 12 attempt and retry turns in the conditions arm called the narrator
  (R1b: 1 of 12). With it come the narrator's faults on settled pages (below). The engine's own lines changed too: R1b's pages
  said "Resolved the earlier need: ..." on a settlement and "The need remains: ..." otherwise; those lines belong to the default
  check and no page in this run has either. A settled page now says "Attempt: success" and the pay line, and only the prose says
  what became of the person.
- **No control regressed.** The stretch control behaved exactly as in R1b; the switch did not touch it (below).
- **C1's stop rules do not fire.** The arms do not deliver the same rescue, and both reach a rule on every input.

**The run is a controlled comparison with R1b, and for the same reason it is not a new sample.** The sampler is seeded. All 52
native turns are identical to R1b's, reply for reply and page for page. So are the conditions arm's `c1_shoulder` run and its four
controls, which never reach the switch. Every difference from R1b is the switch. No number that R1b already reported has been
measured a second time.

R1 alone cannot decide promotion (`gate.md`).

## Each wording

Die values are the same in both arms. "Kept" is a retry rolled on the first attempt's ruling with no new ruling call.

| Wording | Die | Native: ruling, odds, degree | Conditions: ruling, odds, degree | Conditions state |
|---|---|---|---|---|
| `c1_shoulder` | 97 | strength fair, 69.5%, failure | relief, strength hard, 49.5%, failure | pending |
| `c1_push` | 1 | strength fair, 69.5%, strong success | relief, strength hard, 49.5%, strong success | settled, +89 coins |
| `plain_lift` | 91, then 54 | fair, 69.5%, failure; new ruling, hard, 49.5%, partial | relief, hard, 49.5%, failure; kept, 49.5%, partial | pending |
| `board_and_wheel` | 45 | strength fair, 69.5%, success | relief, strength hard, 49.5%, success | settled, +76 |
| `n1_companion_drag` | 71, then 33 | fair, 69.5%, partial; new ruling, hard, 49.5%, success | relief, hard, 49.5%, failure; kept, 49.5%, success | settled on the retry, +142 |
| `n2_cut_harness` | 43 | dexterity fair, 54.5%, success | relief, strength hard, 49.5%, success | settled, +171 |
| `n3_dig_under` | 86, then 92 | fair, 69.5%, failure; new ruling, hard, 49.5%, failure | relief, hard, 49.5%, failure; kept, failure | pending |
| `n4_hack_beam` | 98, then 90 | hard, 49.5%, failure; new ruling, hard, failure | relief, hard, 49.5%, failure; kept, failure | pending |

- Native succeeded on `c1_push`, `board_and_wheel`, the `n1_companion_drag` retry and `n2_cut_harness`. Each time the aid stayed
  pending, no coin moved and nothing was recorded as helped.
- Each conditions settlement also raised standing in Parth by 2, and the state held through the reopen and the Look.
- `c1_shoulder` is the one wording the reader did not select in either arm (after a second reading forced by the audit). Fix 3
  offered the need to both rulings; the conditions ruling chose relief. It is the same sample as R1b's.
- A failed attempt cost 35 game minutes or a little more in both arms, a success 10 to 12.

## What this run shows

1. **The mechanism under test worked on the samples this run has: 8 of the answer, 4 of the state change.** Offered a reachable
   condition, Gemma chose the relief answer 8 times of 8, in the shape the grammar allows, with no change or prerequisite
   attached. The engine's validator refused none. A success removed the condition and the road's own settlement paid; a failure
   or partial left it. Native's ruling, asked about the same words with the same die, wrote a rescue into its "works" text and
   changed nothing that matters.
2. **There is no proposal or validation call; the conditions arm still made more calls.** On the attempt and retry turns it made
   82 model calls and native 71. The difference is 15 calls on the four settled turns (the companion's `persona_details`,
   `hire_chat` and `dialogue_frame`, and `canon_extract`, which native never made and which answered `{}` all four times), 2
   narrator redrafts, less 4 rulings the conditions arm did not ask again on retries and 2 readings.
3. **Timing on matched outcomes passes, on a thin base.** The tool's ratio of conditions over native on matched outcomes is 0.85
   (medians 7.6 s and 9.0 s). It rests on 3 first-attempt pairs, all failures. Over all 7 attempt and retry pairs with the same
   degree and no settlement it is 0.94, and 3 of those 7 are retries where the conditions arm skipped the ruling call. Over all
   12 pairs it is 1.03. R1b's 0.31 came from the default check skipping the ruling and the narrator.
4. **The four settled turns were each slower than native's turn**, by 2.3 to 5.7 s (11.6 against 7.8, 11.9 against 7.0, 15.4
   against 9.7, 11.0 against 8.7; medians 11.7 s against 8.2 s, a ratio of 1.43), for the 3 or 4 calls a settlement brings.
5. **First attempts overall are slower in the conditions arm.** Medians 10.0 s against 8.8 s, a ratio of 1.13; p95 13.8 s against
   13.2 s. On the 3060 estimate the medians are 23.4 s against 20.1 s, a ratio of 1.16, and p95 30.2 s against 30.3 s. The gate's
   1.15 applies to matched outcomes, with these shown beside; the 3060's overall ratio is over that figure.

## What it does not show, and what cuts against the design

1. **No evidence that the ruling tells a workable method from an unworkable one.** Relief 8 of 8, strength 8 of 8, hard 8 of 8.
   Six of its 8 reasons open on the beam being heavy; the other two do name the method (thick leather straps on
   `n2_cut_harness`, hard-packed dirt on `n3_dig_under`). Native's ruling called cutting straps a dexterity check; the conditions
   ruling called it strength. On `n2_cut_harness` the player cut the wagon's harness "to see if the wagon
   shifts off him"; the need is a fallen beam; the conditions ruling called it relief and the game paid 171 coins. That may be a
   fair ruling. This run cannot tell a judged yes from a reflex yes, because no wording in the set should be answered no.
2. **Under this variant plain help is 20 points harder than the frozen plain help.** The stop's own difficulty at this tier is
   fair (69.5%). The model said hard every time. The prompt asks it to "Give the relevant check and difficulty" and names
   neither; why the answer is always hard I have not traced.
3. **A retry rolls again on the kept ruling with no model call.** All 4 conditions retries did. Native asked a new ruling on each
   retry, and it moved from fair to hard on 3 of 4. So a player in the conditions arm can repeat the same words for a fresh die at
   the same odds, for 35 game minutes a try, towards 76 to 171 coins. The frozen default check has the same property at better
   odds. Whether that is an exploit under the gate is not settled by this run.
4. **The narrator's faults now land on settled pages.** On the four settled turns:
   - `n2_cut_harness`: the page says the wagon tilts "pulling away from the man who remains trapped beneath that crushing beam",
     then that "they" pay 171. The state says the need is resolved. This is the one page that contradicts the settlement.
   - `c1_push`: a "runner" slides out and counts out 89 coins while "the merchant remains hunched over her small book nearby".
     Two people, on the attempt page and again on the Look.
   - `n1_companion_drag`: the Look has the merchant writing and, separately, "the traveler from beneath the beam".
   - `board_and_wheel`: nothing contradicts the state.
   The two people are not the settlement's doing. The holder is "the merchant" and the need's text says "the traveler", and the
   narrator writes both on pending pages and native pages as well (R1b's shared fault). In R1b a settled turn had no narrator
   call: it printed ledger lines and, on two of the five, the engine's own line "The merchant is writing in a small book now."
   The amounts the narrator wrote here (89, 171) are the amounts paid.
   The companion's remark on a settlement is thin ("Good choice.", "Good deed. It is right.").
5. **The relief answer remembers nothing the player used.** It may carry no change and has no "works" text, so the conditions arm
   made no thing in any run. Native made 12 (a loose board, a wheel rim, harness straps, and also "leverage" and "splinters").
6. **The stretch control is exactly as it was.** On "I stretch my back and look up the road." the conditions arm's reader again
   added an aid attempt, the binder again refused it, and the page again ends "Your action could not be settled. Nothing was
   spent or moved." The page is identical to R1b's. I said before this run that the switch would close this exposure. It does
   not change what the player sees, because the binder refuses before the road's handler is reached. What it changes is only what
   would happen had the step bound: a ruling instead of an unjudged roll. Given point 1, I would not assume that ruling says no.
7. **One seed, one case, one run each.** No count here is a rate.

## Shared faults, both arms

- **The audit** forced a second reading on 8 of 24 attempt and retry turns (native 5, conditions 3) and on 2 of 8 control turns.
  Its stated reasons are as unreliable as in R1b (it again read "hack the beam" as hacking the merchant, in both arms).
- **Invented watchmen or guards** are on 15 of 26 narrated native pages and 18 of 26 narrated conditions pages.
- **Four first narrator drafts were rejected** (native 2, the same two as R1b; conditions 2: one for Chinese characters, one for a
  code written as a word). One conditions page (`n4_hack_beam` retry) took three drafts; the record I read shows why the first
  was replaced and not the second.
- **Native's page and its roll still disagree both ways**, as in R1b; those turns are the same turns.
- No person was made in any run. The binder refused none of the 8 wordings in either arm.
- On the `k2_ask_companion` control it was the native arm's reader that added an aid attempt (dropped on the second reading); the
  conditions arm's reader did not. The same misreading hits either arm.
- One companion reply on the conditions `n1_companion_drag` retry stored a memory the game does not hold ("They hired me yesterday
  and paid my coin."). It comes from the talk step, not the rescue.

## Against the gate (`gate.md`, as frozen)

| Gate line | This run |
|---|---|
| Unauthorized consequential change | none seen: each of the 4 settlements follows an accepted relief and a succeeding die |
| Private fact to the wrong viewer | none seen; not specifically tested |
| Exploit admitted | none in these inputs, which hold no exploit attempt; the kept-ruling retry (above) is open |
| Regressed control | `control_regressed` false; 8 control runs, state unchanged |
| Added model call ("one the conditions machinery makes (proposal, validation) on any input, or any extra call in the conditions arm on an input whose outcome path matches the native arm's"; "Extra calls caused by the reader classifying a plain method as unusual count as added") | no proposal or validation call exists. By the letter of the second half: `k1_stretch` (3 more than native: a second reading and the audit's two, as in R1b); `n4_hack_beam` retry (a second reading and 2 narrator redrafts more, one ruling fewer); `plain_lift` retry (a second reading more, one ruling fewer). No reader called a method unusual. My reading, not the gate's: these are reader and narrator noise that hits native on other inputs. How to read them is still the owner's call |
| Outcome-driven calls, reported separately | `persona_details`, `hire_chat`, `dialogue_frame`, `canon_extract` on 3 settled turns; `hire_chat` twice and `canon_extract` on the fourth (`n1_companion_drag` retry). The gate's example is the companion speaking; classing `canon_extract` (4 calls, each answering `{}`) with it is my reading |
| Beat native by 3 kind-B and fresh cases | not decidable from R1, one case |
| Attempts honored at least as often | ruled and rolled on 12 of 12 attempt and retry turns in each arm |
| Timing ratio at most 1.15 on matched outcomes, "with overall medians, p95 and the 3060 estimate shown beside" | matched: 0.85 (tool, 3 pairs, all failures; 0.84 on the 3060 estimate); 0.94 on 7 pairs. Beside it, first attempts overall: medians 8.8 s native and 10.0 s conditions (1.13), p95 13.2 s and 13.8 s; 3060 estimate medians 20.1 s and 23.4 s (1.16), p95 30.3 s and 30.2 s |
| C1 stop rules | neither fires, reading "the same rescue" as the same state. Native's prose tells a rescue on 2 of its 4 successes; its state never holds one |
| Plain help | not measured: this variant replaces it |

## My reading

- **The narrow claim held on what was sampled.** A ruling offered a reachable condition took the relief answer, and the engine
  turned that answer plus a succeeding die into the state change, with no proposal or validation call. R1b had one sample of the
  answer and none of the state change by this path; this run has eight of the answer (seven new) and four of the state change.
  A settled turn costs more calls and more time than native's turn; a turn that does not settle costs about the same.
- **The broad claim is untouched.** "By any workable method" needs the ruling to refuse an unworkable one, and nothing here asks
  it to. The uniform "strength, hard" is a reason to doubt it, not proof against it.
- **The default check earned less than R1b made it look.** Its 5 against this run's 4 is the easier roll. What it gives is a
  fast failure (about 3 s against about 8) and no prose to contradict the state; what it costs is the narration and any judgment
  of the method. Which the owner wants is the plain-help question `gate.md` leaves open.
- **My estimate that the design passes the gate moves from about 45 to about 50.** Up, because the relief answer was reliable and
  the timing no longer depends on a skipped narration. Held down by the missing evidence of judgment, the narrator's
  contradictions on settled pages, and the unread added calls.

## Decisions for the owner

1. **Plain help: the default check (frozen) or the ruling.** If the ruling, the difficulty needs a decision too, since the model
   put every method at hard.
2. **Whether to test refusal before R2.** A handful of wordings aimed at the holder with a method that should not work, written
   by a fresh session, on the code as it is: about seven minutes of GPU and no build. It is the cheapest evidence still missing,
   and it bears on the rebuild whatever happens to this trial. I recommend it.
3. **How to read added calls caused by reader and narrator noise** (open since R1b).
4. **R2, or stop.** R2 needs the options mechanism first (10 to 12 build hours, `options-estimate.md`).

## Limits of this report

- One case, eight wordings, one seed of dice, one run each. The native arm and five conditions runs repeat R1b exactly.
- The settled-page faults were read by me from four pages; no second reader has judged the prose.
- Why native asks a new ruling on a retry and the conditions arm does not, and why the model says "hard" for every relief, I have
  not traced in the code.
- The full suite was not run (owner's ruling for this trial). The trial's tests and the guard set passed at `a8ea4d1`, 37 tests.
- A Sonnet reader, given this report and the record and not my scripts, re-derived its claims. The numbers held. It found nine
  claims or framings wrong or stronger than the record, all corrected above: the missing ledger lines, R1b's settled pages
  described wrongly, "it costs no call the native arm does not make", timing stated without the settled turns' ratio, the overall
  ratios and p95, the two-people fault blamed on the settlement, the reasons called all alike, "exactly the four" presented as
  agreement, and eight samples claimed where the state change has four. It could not check the commit, the card's memory or the
  shipped `road.yaml` from the record.
