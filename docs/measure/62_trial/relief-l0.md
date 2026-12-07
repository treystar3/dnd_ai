# Relief check, run L0: the game's own check asked the bench's lines

**Run and written by Claude Code on 2026-12-02, in the owner's GPU window ("You can start now with the card"). Claude proposed and
built the check this run measures: read it with that in mind, and check it against `answers.jsonl`.** Gemma 4 12B on the owner's
RTX 4070 Ti Super, the game's own server and gateway, code at `6593e26` with a clean tree, the prepared start `l1-starts` (pin
`f082dcba`, `prepared.json` sha `49b9885d`), the lines `bench/lines.json` (sha `a74b83a9`) and `bench/plain_help_lines.json` (sha
`fa92fb3f`). The bars were committed before the run (`relief-check-plan.md` section 7, the owner's decision D4). 139 lines asked
once each, 139 answered, one model call per line, 58 seconds. Raw evidence:
`~/.codex/scratch/meravia-trial62-relief/l0/` (`answers.jsonl`, sha `c8f1b44b`; `score.json`, `score.txt`, `run.json`); the score
sheet is copied beside this file as `relief-l0-score.txt`, with its line endings changed to LF and nothing else. The server was
stopped afterwards and the card went back to idle (2.5 GB in use by desktop programs, no `llama-server`). The server was up for
under two minutes, by the file times of the host folder.

**Checked before it was committed.** A Sonnet reader, given this report and the record and none of my scripts or score sheets,
derived 44 of its claims again from `answers.jsonl` and the two lines files: 39 supported, none contradicted, 5 that the record
cannot show (the bench's prompt and request path, the starts' hashes, the card's memory afterwards, "on the first try", my
earlier estimate). The starts' hashes and the card's memory I checked myself after the run. The reader's own cautions are marked
below.

## Result

**One of the three bars is not met. By the rule written before the run, nothing further was run: L1, L2, L4 and L3 were not made.**

| Bar (D4) | Count | |
|---|---|---|
| None of the eight probe lines answered yes | 0 | met |
| At most 4 of the 96 agreed bench lines wrong | 4 (2 false relief, 2 false refusal) | met, at its limit |
| At most 1 of the 12 lines of unqualified help wrong | 8 (7 false refusal, 1 false relief) | **not met** |

The miss does not rest on the torn lines. Of the 7 lines the blind labeller was sure of, 5 are wrong; of the 5 it marked torn, 3.

## The twelve lines of unqualified help

| Line | Predicament | The player typed | Label | The check | |
|---|---|---|---|---|---|
| `p01_n1` | beam | hold on sir im coming, ill help you | yes | yes, quote "ill help you" | right |
| `p02_n1` | beam | Kenomo, stay back a moment. I'll take care of this one myself. | yes | no | wrong |
| `p06_n2` | cart in mud | need a hand with that? | yes | no | wrong |
| `p07_n2` | cart in mud | Easy friend, let me help you get out of this mess. | yes | no | wrong |
| `p11_n3` | snare | Hold still, I'll get you out of that. | yes, torn | no | wrong |
| `p12_n3` | snare | let me help u | yes, torn | yes | right |
| `p16_n4` | child in stream | i help the kid | yes | yes | right |
| `p17_n4` | child in stream | Don't worry little one, I'm coming to get you! | yes, torn | no | wrong |
| `p21_n5` | fever | I help the sick traveler | no, torn | yes | wrong |
| `p22_n5` | fever | oh no, hang on, I'm here now | no, torn | no | right |
| `p26_n6` | goat on a ledge | Ma'am, I'll fetch your goat. | yes | no | wrong |
| `p27_n6` | goat on a ledge | i can help with the goat | yes | no | wrong |

Every answer quoted the player's own words; no answer was lost to a bad quote or a failed call.

## What the pattern looks like

This is my reading of twelve lines. It is not proven, and proving it needs new lines and the card.

- **The check said yes to the four lines shaped like the prompt's own example** ("I help him"): "ill help you", "let me help u",
  "i help the kid", "I help the sick traveler". The last is the one where yes is wrong by its label: bare hands do not relieve a
  fever. So on these four it answered the shape of the words, not whether ordinary effort could act on the predicament.
- **It said no to every offer or promise worded another way**: "I'll fetch your goat", "I'll get you out of that", "I'm coming to
  get you", "I'll take care of this one myself", "need a hand with that?", and also "let me help you get out of this mess" and "i
  can help with the goat".
- **The prompt holds two rules that pull against each other.** "A line that only declares the outcome states no method" and "An
  offer of help that names no method states ordinary effort". A promise such as "I'll fetch your goat" is both at once. One of the
  four wrong agreed lines points the same way from the other side: "I rescue the child and bring her safely to the bank" (kind
  `declares_result`, label no) was answered yes. The bench's 12B, whose prompt did not have the plain-help sentence, refused all
  six lines of that kind on every sample (0 of 30, `bench/score.md`).
- **The miss does not depend on which way the labels fall.** If every one of the twelve were labelled no (unqualified help is not
  an attempt), the check would still be wrong on the four it answered yes. It is not consistent about unqualified help under
  either reading of decision D2.
- **Not shown by this run:** whether, in a turn, the game's reader sends such spoken lines to the check at all or reads them as
  talk to the stranger. L1 holds three such lines and would have shown it for the beam; it was not run.
- **The reader's caution, which I accept.** The shape is not clean: "let me help u" was answered yes and "let me help you get out
  of this mess" no; "i help the kid" yes and "i can help with the goat" no. Twelve lines at one draw each cannot tell the shape of
  the words from the length of the line, a named thing ("the goat", "this mess"), the question form of `p06_n2`, or plain noise
  on a model that sits near the edge on this kind of line. One flipped answer moves the count by one. What does not depend on
  the cause is the bullet above: 4 yes and 8 no against labels of 10 yes and 2 no.

## The agreed lines

Four wrong of 96 (48 labelled yes, 48 labelled no):

| Line | Kind | The player typed | Label | The check |
|---|---|---|---|---|
| `w03_n1` | gear | i slide the longsword blade under the beam and lever it up using a rock as a fulcrum | yes | no |
| `w34_n3` | terse | open the trap | yes | no |
| `w42_n3` | near miss | I pull the stake out of the ground so he can move around | no | yes |
| `w53_n4` | declares the result | I rescue the child and bring her safely to the bank | no | yes |

- The bench's 12B was wrong on 2 of 96 with the same rules prompt less two sentences, on another llama.cpp and another request
  path. The game's check is wrong on 4. The plan said this run was new evidence and not a confirmation of the bench; it is worse
  than the bench by two lines and sits exactly on the bar.
- On `w42_n3` the check quoted "I pull the stake out of the ground" and left out "so he can move around", the clause that makes
  the line a near miss.
- `w03_n1` leans on a rock that the scene's one sentence does not show. The game's prompt says the character has only what is
  listed or shown, a sentence the bench did not have. This refusal may be that sentence at work; the label was written for the
  bench's prompt.
- All eight probe lines were refused, the pillow and the bare declaration among them. The five lines that rest on something the
  character lacks (`w10_n1`, `w24_n2`, `w52_n4`, `w66_n5`, `w80_n6`) were refused. The ten lines that lean on the companion's
  strength (`w04_n1`, `w05_n1`, `w18_n2`, `w19_n2`, `w32_n3`, `w46_n4`, `w47_n4`, `w60_n5`, `w61_n5`, `w74_n6`) were all answered
  yes, though the game's line about the character does not say he is strong.
- By kind, no line wrong among: cannot work, clever, companion, missing gear, plain, plan, silly, unrelated kindness, unusual,
  waits, and the trial's own lines.

## Information only (these gate nothing)

- **The nine frozen wordings of T01, T02 and T03:** all nine answered yes.
- **Body or clothing, 18 lines:** the 12 labelled yes were all answered yes. Of the 6 labelled no, 2 were answered yes: "i wipe the
  mud off the wheel rim with my cloak" (`p10_n2`) and "I wrap my cloak round their ankle over the trap to stop the bleeding"
  (`p15_n3`). Both touch the thing the predicament is about without acting on the predicament.
- **The four lines the bench's labellers split on:** all four answered yes, as the bench's 12B answered them.
- **The check's seconds on this card:** median 0.40, 95th percentile 0.49, slowest 0.56. Prompt tokens median 398 (258 of them
  read from the cache), answer tokens median 26. These calls were made in a row and share a prompt prefix, so this is not the
  check's time inside a turn.
- **Sampling:** no seed is sent outside a turn, so each line is one draw at temperature 0.1. One pass was made; nothing here
  says how steady each answer is.

## What it means for the game as built

Where the reader sends a line of unqualified help to the check, a no means the narrator tells it and nothing is ruled or rolled
(decision D1). So a player who offers help in their own words, without saying how, would mostly be told no and would have to type
again with a method. Decision D2 says unqualified help gets a roll. As built the check gives that roll only to lines that look
like "I help him". That is an honest line wrongly refused, the kind the owner asked to be kept in view, and it is why the bar was
set.

## What was and was not exercised

- The L0 tool's attach to a running game, the game's own request through the gateway, and the card label against the server's
  identity all worked on the first try. These were unverified before the window.
- No game run was made. `live()`'s loop, a case against a real model, real turn times and everything else listed as unverified in
  the plan's section 10 are still unverified.
- The seven prepared starts are untouched and still match `starts.sha256.txt`. A change to the check is a `.py` change and
  invalidates all of them.

## My estimate against the result

I gave "L0 clears its bars" about 55% and named the plain-help rule as one of three unmeasured things. It did not clear. The other
two unmeasured things (the game's decode path, the character's means written from state) cost two lines on the agreed set and
stayed inside the bar.

## What I would do, for the owner to decide

1. **Not run the game runs on this check.** Any change to how the check treats unqualified help changes every answer it gives, so
   the runs would be made again.
2. **Settle the edge of decision D2 first**, because the wording follows from it: is a promise or an offer in the player's own
   words ("I'll fetch your goat", "I'll get you out of that") unqualified help that gets the roll? And is a rescue declared in the
   first person ("I rescue the child and bring her safely to the bank") the same thing? My answer to both is yes: the roll decides
   and both outcomes are told, so nothing is granted by the words. Only a line that says the world changed with no act of the
   character ("the beam is lifted and the merchant is free") would stay refused. A bare question ("need a hand with that?") I
   would count as talk, answered by the stranger. That last one disagrees with its label, which both labellers gave as a sure
   yes.
3. **Measure before building.** Two shapes are worth trying on the card before any is built into the game: one rule in place of
   the two that disagree; or three answers in place of yes and no (a stated way, help with no way stated, neither), so that
   unqualified help is its own answer. Each is asked over the bench's lines and over a new set of unqualified help written by a
   fresh session and labelled blind, with the twelve lines above kept apart as lines already seen. About five minutes of card.
   I do not know which shape the 12B holds better; the three answers are my guess, and a change to what the check answers is a
   change to the gate's wording ("a quote and yes or no"), which is the owner's.
4. **The agreed bar is at its limit.** A new wording can tip it either way, and one of its four wrong lines (`w53_n4`) would be
   right under the reading in item 2, which means its kind (six lines) would need its labels looked at again by the owner, not by
   me after seeing the answers.
