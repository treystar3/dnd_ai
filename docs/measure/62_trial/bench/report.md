# Relief checker bench: which model can judge whether a player's line relieves a predicament

**Run and written by Claude Code (Opus 5.5) on 2026-12-01 on a rented RTX 5090, on the owner's go ("Set up a runpod 5090 and test
the candidate models", then "Yes, create it" at $1.39 an hour). Claude proposed the checker this bench measures: read it with that in
mind.** Research for trial 62 and the rebuild; nothing in the game calls a checker. Code at `8f23996` plus the fixes below. Raw
evidence: `~/.codex/scratch/meravia-relief-bench/all/results/` (every answer, every server log, the scripts as run). Scores:
`score.md` beside this file.

## The question

The refusal probe (R1d) showed the game's ruling granting relief on a method the player never stated ("stuff my pack under his
head so hes comfy" freed a pinned merchant). This bench asks a narrower question of each model, with one sentence of scene and no
game state: given the predicament, that sentence, what the character has, and the player's exact words, quote the words that act on the predicament (or
none) and say yes or no. A yes counts only when the quote is a run of the player's own words.

- **Lines:** 100 over six predicaments (a beam, a cart in mud, a snare, a child in a stream, a fever, a goat on a ledge). 84 written
  by a fresh Sonnet session with labels; the trial's 16 beam lines. A blind Opus session labelled all 100 from a shuffled sheet.
  They agree on 96 (48 workable, 48 not); the 4 they do not agree on are scored apart.
- **Asked:** each line under two prompts ("rules", which states what does not count, and "terse"), once at temperature 0 and four
  times at 0.3. Then 24 lines one call at a time for latency.
- **Models, all 4-bit, all Apache 2.0:** Qwen3.5 2B and 4B, Granite 4.1 3B, Ministral 3 3B, Gemma 4 E2B and E4B, the game's own
  Gemma 4 12B file (checked by its sha256), and Gemma 4 31B. Current llama.cpp (`94be107`), not the game's pinned build.

## Result

**The game's own 12B, asked this narrow question, is almost right: 2% false relief and 2% false refusal on the strict prompt,
which is two lines wrong out of 96 (each wrong on all five samples), and it refused all eight probe lines, the pillow and the bare
declaration included.** In R1d the same weights, as the game's ruling in the conditions arm (the measuring variant with the default
check off), answered relief to both; the pillow then settled and the declaration failed its die. R1d ran on another card and an
older llama.cpp.

What this shows is that the same weights refuse those lines when asked a narrow question. It does not show that the game's ruling
prompt is the cause: the bench never asked the ruling prompt anything. And the strict prompt was written after R1d, with rules that
name R1d's failures ("a line that only declares the outcome states no method", comfort that does not act); the 84 writer lines
were written separately and after it, but to cover those same kinds.

| Model (prompt: rules) | False relief | False refusal | Same answer all 5 samples | One call, 5090 |
|---|---|---|---|---|
| **Gemma 4 12B (the game's file)** | **2% (5/240)** | **2% (5/240)** | **96 of 96 lines** | 0.72 s |
| Gemma 4 31B (temperature 0 only, 96 lines) | 2% (1/48) | 0% (0/48) | (one sample) | 1.47 s |
| Qwen3.5 4B | 7% | 20% | 82 of 96 | 0.85 s |
| Granite 4.1 3B | 19% | 12% | 92 of 96 | 0.17 s |
| Qwen3.5 2B | 10% | 58% | 51 of 96 | 0.29 s |
| Ministral 3 3B | 3% | 71% | 69 of 96 | 0.27 s |
| Gemma 4 E4B (a quarter of its answers lost, below) | 9% | 37% | 73 of 96 | 0.72 s |
| Gemma 4 E2B (half its answers lost, below) | 2% | 68% | 64 of 96 | 0.75 s |

False relief counts answers of yes on the 48 lines both labellers called unworkable (240 answers); false refusal counts answers of
no or a broken answer on the 48 called workable. "Same answer" treats a broken answer as an answer of its own; counting it as a no,
Ministral, E4B and E2B would read 73, 80 and 80. The samples differ little (four at 0.3 and one at 0), so steadiness says less than
it seems. The seconds are one call at a time, and those calls repeat prompts already served, so the server's prompt cache saved
part of each (56% of prompt tokens for the 12B): an uncached call is slower. The terse prompt is worse for the 12B (7% false relief,
though it still refused the pillow every time and the declaration four times of five) and for most others.

**What the 12B got wrong (strict prompt):**
- "I pull the stake out of the ground so he can move around" (snare): yes, 5 of 5. Labelled not workable: the trap stays on the
  ankle. A near miss.
- "open the trap" (snare): no, 5 of 5, though it quoted the words. Labelled workable. Terse enough to read as a declaration.
- **On the four disputed lines it said yes every time**, including cutting the harness straps for a fallen beam and jumping a
  stream in armour. Where fair game masters split, it leans toward letting the player try.

**The small models are not close.** The best, Qwen3.5 4B, refuses one workable line in five ("lift it", "push the cart", "open the
trap", "climb up and get it" every time) and accepts "I stand on top of the beam and stamp it down" four times of five. Granite
accepts bare declarations 83% of the time. A LoRA might close part of that gap; nothing here shows how much.

## What went wrong in the run (all mine)

- **Gemma 4 thinks unless told not to in two places.** The first pass sent only the per-request "thinking off" flag, which Gemma's
  template ignores: E2B spent its 200 tokens on a "Thinking Process" and never answered. A second pass added `--reasoning off` on the
  server; E2B still thought inside its thought channel. The third pass added `reasoning_format: none` per request. Then the 12B and
  31B answered at once, but each answer began with an empty thought marker that my parser refused; reading from the first brace
  recovers all of them (1000 of 1000 and 100 of 100), and the scorer now reads every model's answers that way (it changes no other
  model's numbers). **E2B and E4B still thought on many lines** and ran out of room: 244 of 500 (E2B) and 126 of 500 (E4B) broken
  answers on the strict prompt, all of them thinking text with no answer, which count as refusals above. Their numbers are not a
  fair measure of either model.
- **Not run:** Qwen3.5 9B (the slow layer type made it the last in line, and time ran out), a Ministral rerun with thinking off,
  and the 31B at temperature 0.3. The 31B was stopped at 90 of 1000 answers to make room for E2B and E4B and given one temperature-0
  pass on the strict prompt instead.
- A cleanup command killed itself on the pod (its own text matched the process it stopped) and I misread the time by 15 minutes once;
  neither changed a result.
- The committed bench now matches the last passes: thinking off on the server and per request, answers read from the first brace,
  eight requests at once. The first pass (Qwen 2B and 4B, Granite, Ministral) ran with four at once and without those flags; none of
  those models produced reasoning, so the flags would not have changed them (Ministral's 21 broken answers aside).

**Pod:** created 21:53 UTC, deleted 23:30 UTC, one hour 36 minutes, **$2.22** by the balance (27.21 to 24.99). No pod is left on
the account.

## Limits

- **The labels are two Claude models' judgment** (Sonnet wrote, Opus labelled blind), not the owner's. On the disputed lines the
  12B sides with "let them try". The owner reading a sample of labels is still owed.
- **There is no held-out prompt test.** One strict prompt was written once, before the 84 writer lines existed, and not tuned on
  them; but it was written knowing R1d's failures, and the trial's probe lines are in the bench.
- **84 of the lines were written to be easy to label,** by a model asked for clear cases of each kind. Real players are vaguer. The
  trial's 16 lines are the only ones from outside that writer.
- **The checker sees one sentence of scene.** It cannot tell whether "that splintered wagon shaft" exists. In the game a scene fact would have to
  come from the engine, not the checker.
- **One seed per sample, one card.** Seconds are one call at a time on a 5090. The game's minimum card is a 3060; the 12B on it would
  be slower by a factor this bench did not measure.
- **This is not the game's ruling.** The game's ruling has the whole scene, the targets and many more rules in its prompt. This bench
  shows a narrow question answered well, not that the ruling can be made to answer it.

## What it means, my reading

- **A checker may not need a new model.** The 12B already on the card answers the narrow question at 2% and 2% on these lines. A checker
  call on the loaded model costs no memory and, here, under a second on a 5090.
- **It is a second model call**, which the frozen gate blocks ("any added model call"). Allowing a checker is the owner's change to
  `gate.md`.
- **The design it suggests:** the ruling may propose relief; the checker, asked only the predicament, the kit and the player's words,
  must quote the words that act and say yes; the engine checks the quote is the player's own and vetoes relief otherwise. The
  checker can only take relief away. Nothing of that is built.
- **For the rebuild:** the same pattern (a narrow, context-free yes or no with a quote, asked of the main model) may serve other
  judgments the open ruling now makes in one long prompt. That is a hypothesis this bench supports for one judgment, not a finding.

## Checks

A Sonnet reader, given this report and the raw answers and not my scripts, re-derived every number in the table with its own
parser. All false relief and false refusal figures held. It found seven errors, all corrected above: E2B's and E4B's losses swapped
in the table, the steadiness rule unstated, "no scene prose" where one sentence is sent, "the fault is the question, not the model"
claimed without the bench ever asking the ruling prompt, R1d's outcomes overstated, timings flattered by the prompt cache and three
of them 0.01 s high, and the cost a cent high.
