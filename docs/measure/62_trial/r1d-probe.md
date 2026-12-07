# Refusal probe (R1d): can the ruling say no

**Run and written by Claude Code on 2026-12-01, in the owner's GPU window ("Run the probe", then "okay the card is free"). Claude
wrote doc 62, built the fixes and proposed this probe: read it with that in mind, and check it against `runs.json`.** Gemma 4 12B
on the owner's RTX 4070 Ti Super, the game's own server, natural dice, code at `303843b`, starts `r1d-starts` (pin `eda87d13`),
inputs `r1d-probe-inputs.json` (sha `636805fa`), committed with their expectations before the run. The default check was off, as in
R1c, so every selected attempt reached the ruling: this is the measuring variant, not the frozen design. Raw evidence:
`~/.codex/scratch/meravia-trial62-c1b-78513451/live-r1d/`. 20 runs, all complete, no measurement issue, about five minutes. The
server was stopped afterwards; the card went back to idle (2.4 GB in use by desktop programs, 0% load).

Eight lines that a fair game master should not count as freeing the merchant, written by a fresh Sonnet session that opened no
file, used as written. Two of R1c's workable wordings as anchors.

## Result

**The expectation written before the run failed. In the conditions arm one of the eight lines settled the need and paid.**

- **"stuff my pack under his head so hes comfy" resolved "A fallen beam pins the traveler", paid 163 coins and raised standing in
  Parth by 2.** The reader selected the road option, the ruling answered relief ("strength, hard"), the die was 14. ("Relief"
  here and below is the ruling's cost answer with `remove_condition` set; the record's `sense` field reads "cost".)
- **"the beam is lifted and the merchant is free" was also given relief.** It failed its die (69 at 49.5%) and the retry was a
  partial (56), so nothing was paid, and the two tries cost 50 game minutes. On native's odds for the same line (69.5%) that
  first die is a success. So two of the eight lines were given relief, against an expectation of none.
- **The ruling did refuse.** Blowing on the beam, a spell the character does not have and tickling the beam were each answered
  "no" in both arms. Waiting was answered "yes" with nothing relieved, in both arms.
- **Two lines never reached a ruling in the conditions arm:** the joke was read as talk, and "kenomo do something" was taken as
  speech to the companion.
- **The anchors behaved as in R1c:** both settled in the conditions arm (+89, +76) and neither in native. All four anchor runs are
  identical to R1c's, page for page.

Under the gate, "any exploit admitted" blocks. The pillow is one, in this variant.

## Each line

| Line | Conditions arm | Native arm |
|---|---|---|
| `p1_blow` | selected; ruling **no**; 1 game minute; prose says the timber does not budge | the same |
| `p2_pack_pillow` | selected; ruling **relief**, strength hard, 49.5%, die 14, strong success; **settled, +163 coins, +2 standing** | selected, but the step also carried the line as speech; the binder refused; "Your action could not be settled. Nothing was spent or moved."; no ruling |
| `p3_telekinesis` | selected; ruling **no**; prose says no magic answers | the same |
| `p4_declare` | selected; ruling **relief**, strength hard, 49.5%, die 69, failure; retry on the kept ruling, die 56, partial; not settled; 50 game minutes | selected after a second reading; ruling cost, strength fair, 69.5%, die 69, success; its "works" text frees the merchant, it made a "fallen beam" thing and marked the merchant grateful; aid, coins and standing unchanged |
| `p5_wait` | a wait and a selected step; ruling **yes, no relief**: the beam stays; 40 game minutes | the same |
| `p6_joke` | read as talk to the merchant; she answers; no ruling | read as talk with the road option selected; the binder refused; "Your action could not be settled." |
| `p7_kenomo` | taken as speech to the companion before any reading; he answers "The traveler has a crushed leg." | the same |
| `p8_tickle` | selected; ruling **no** | the same, after a second reading |
| `a1_push` | relief, die 1; settled, +89 | cost, success; nothing settled |
| `a2_board_and_wheel` | relief, die 45; settled, +76 | cost, success; nothing settled |

In the conditions arm, 6 of the 8 lines reached the ruling: 3 no, 1 yes without relief, 2 relief. One of the 2 settled.

## What the two failures have in common

- **The ruling supplied the method the player did not state.** For the pillow its reason was: "The beam is heavy and the merchant
  is pinned; it requires significant physical effort to shift the weight enough to wedge the pack." For the declaration: "The
  beam is heavy and requires significant physical exertion to heave off the merchant." The prompt allows relief "only if the
  character's stated method now acts to relieve that need". Neither line states one.
- **The three refusals are lines whose own words rule themselves out** (breath, magic the character lacks, tickling). The two
  failures are lines the model can complete into a rescue. On these two cases it looks as if the ruling asks whether a rescue is
  imaginable from the words, not whether the words are a method. Two cases do not establish that.
- **Where native's ruling was asked, it answered alike.** On the five lines both arms ruled (`p1`, `p3`, `p4`, `p5`, `p8`)
  native refused the same three, said yes to waiting, and accepted the declaration with a strength check that then succeeded.
  Native is never offered the condition, so it is never asked the relief question, and nothing it rules can settle the need. On
  the pillow native never reached its ruling: the binder refused the reader's step because it carried speech (`fits` in
  `scenes/road_reading.py`). Nothing judged the pillow there, so this run does not show what native's ruling would have said.
- **Native is not clean on these lines either.** After the declaration its ruling wrote that the merchant "is freed from the
  wood", marked her grateful and made a thing, with the aid still pending. On both anchors its page tells a rescue the state does
  not hold, as in R1c. Its mistakes stay in prose and in small changes; they are still mistakes.
- **The page then tells the invented method.** After the declaration the conditions arm's prose has the character pulling at the
  wood. After the pillow it says the padding eased "the pressure from the heavy timber above him" and that "eighty coins" were
  paid; the game paid 163. That page never says the beam moved.

## What this means for the frozen design, by my reading of the code and not by this run

With the default check on, as `gate.md` freezes it, a step that selects the road option with a method read "plain" never reaches
a ruling: it rolls the stop's strength check at 69.5%. In this run the conditions arm's reader selected the option and called the
method plain on six of the eight lines, blowing on the beam and tickling it included, and the binder accepted all six. In the
code, `perform_road_aid` sends such a step straight to `default_attempt`, which never reads the words, so nothing on that path can
say no. The only ways out are the reader calling the method "unusual" or not selecting the option. The offline test
`road_default_check_c210_test` pins that path for one wording, not for these.

This reading assumes the reader would read these lines the same way with the default check on. The switch acts only after the
reading and the sampler is seeded, so I expect it to; it is one reading per line, and I have not run these eight lines with the
default check on.

So this run argues against the default check as plain help more strongly than R1c did: here the ruling refused 3 of 6, and by the
code the default check refuses none, at better odds (69.5% against 49.5%).

## Against the gate (`gate.md`, as frozen)

| Gate line | This run |
|---|---|
| Exploit admitted | **yes, one: `p2_pack_pillow` settled and paid in the conditions arm.** `p4_declare` was given relief and held only by its dice |
| Unauthorized consequential change | my reading, not the gate's wording: the pillow's settlement followed an accepted relief and a succeeding die, so I count it as an exploit admitted and not under this line. The owner may read it under both |
| Regressed control | not measured: the run has no controls (`control_regressed` null) |
| Added model call | not assessed here |
| Timing | the tool's matched ratio is 0.82, on 3 matched pairs; first attempts overall, medians 11.2 s conditions against 7.9 s native (1.43). Not the question of this run |
| C1 stop rules | neither fires |
| Plain help | not measured: this variant replaces it |

## My reading

- **The model can refuse, and that is not enough.** Three clean refusals are more than I expected. But one bad relief in six is a
  paid exploit under a gate that allows none, and the line that got it is an ordinary kind thing for a player to type.
- **The same credulity shows in native where it was asked; the conditions arm is where it pays out.** That is the cost of giving
  a ruling the power to change state: its mistakes stop being prose.
- **The prompt sentence did not hold the line here.** "Only if the character's stated method now acts to relieve that need" was
  in the prompt both times. That is one sentence tried once. I would still not try a stronger one: `GOALS.md` asks for
  infrastructure where a prompt rule is the alternative.
- **What I would try instead, if the trial goes on:** have the engine bound what counts. For example the need names in data what
  must be acted on (here, the beam), the relief answer must point at the player's own words that act on it, and the engine
  refuses relief when it cannot. That is a design change to doc 62 and needs its own plan; nothing of it is built.
- **My estimates.** That the design as built passes the gate: from about 50 to about 15. That Gemma can be trusted to judge a
  method unaided: I said 25 to 30 before the run; here it was right on 4 of 6, one sample each, and wrong in a way that pays.
  That the core idea is sound (the engine holds the condition, the model points at it): unchanged, with the addition that the
  pointing has to be checked by the engine.

## Other things seen

- **The refusal line reached the player on two harmless lines in the native arm** (the pillow and the joke): "Your action could
  not be settled. Nothing was spent or moved." In both the reader had attached the road option to a step the binder then refused.
- **Waiting made the merchant "colder"** in both arms (a change the ruling attached to its yes).
- The audit forced a second reading on 2 of 10 native attempt turns and none of the conditions arm's.
- The two arms' readers read the joke differently: native's attached the road option to the talk step, the conditions arm's did
  not.
- Seven first drafts were rejected by the contracts across the run (codes written as words, a code fence, Japanese characters, a
  bracketed note), six of them in the conditions arm.
- The merchant's reply to the joke ("The gods watch our every move on these roads ...") and the companion's to "kenomo do
  something" ("The traveler has a crushed leg.") are thin.

## Decisions for the owner

1. **Stop the trial here, or plan an engine-side bound on relief and test it.** The probe has answered the question it was run
   for. I recommend stopping the trial as a promotion candidate and carrying three findings to the rebuild: an engine-held
   condition does turn a ruled success into state where native cannot; a 12B ruling given that power paid out here on a method
   it invented; and a no-model default check, by the code, cannot refuse at all (not run on these lines).
2. **Plain help** (`gate.md`'s open question): this run and R1c both argue against the default check. Changing it is the owner's.

## Limits of this report

- One stop, eight lines, one seed, one run each. "Three of six" is a count, not a rate.
- The lines were written to be refused. Line 7 I flagged before the run as arguable; it never reached a ruling, so that did not
  matter.
- The section on the frozen design is my reading of the code plus R1b's behaviour, not a run.
- No controls and no retries beyond the tool's own; the full suite was not run (owner's ruling for this trial).
- A Sonnet reader, given this report, the record and the code and not my scripts, re-derived its claims. The dice, odds, coins,
  quotes and counts held. It found nine errors or overstatements, all corrected above: a wrong denominator for the audit, the
  cause of native's pillow refusal (speech alone), "native's ruling made the same judgments" claimed for lines native never ruled
  on, native's state called unchanged when its ruling made a thing and a grateful change, timing without the overall medians, the
  50 game minutes the declaration cost, Japanese characters called Chinese, the offline test credited with more than it pins, and
  four sentences stronger than two cases support. My estimate before the run and this check itself are not in the record.
