# Root cause: "told but not done" (t1 to t5, 15 lines)

Code cites are SRC (wt822 at db7fd88) file:line. Calls are from B\tN\logs\llm_calls.jsonl by `turn` (0-based row, same as turns.jsonl #n).
Where the log says "[...shortened in log]" the system prompt text is not in the record; I read it from the code instead.

## 1. The path from a decided outcome to the narrator

There is no single path. Each handler hand-writes its own brief and calls `ws.narrate(event, player_text)` (scenes/world.py:3273).
`_narrate_now` (world.py:3304-3340) builds the request with `wp.narration_request` (scenes/world_prompts.py:159). Its tail is:

    WHAT THE GAME DID THIS TURN (true; tell it, and nothing that contradicts it): <ledger.told() rows>   (world_prompts.py:~205)
    GAME EVENT: <the handler's brief>
    PLAYER'S WORDS (what they typed; only what the game did happens): "<the whole typed line>"

* The typed line goes into every passage (`said`, world_prompts.py:178), whole, including the part the engine did not do.
  The only guard is one system-prompt sentence (NARRATOR_SYSTEM, world_prompts.py:~253): "Never decide outcomes. Only describe what WHAT THE GAME
  DID THIS TURN and the GAME EVENT say happened; the PLAYER'S WORDS are what they typed, and a part of them the game did not do does not happen."
  That is a prompt rule, and the model does not keep it.
* A refusal or failure reaches the narrator only if the handler's brief says so, in the handler's own words. There is no common "step X was
  refused/failed" row. The ledger has a `refused` kind (engine/ledger.py:22-24) but law_actions.py (steal, unlock) writes no ledger row at all
  (grep of `ledger.add` in scenes/law_actions.py: none), and the fight writes none.

### t2 #16 "I tear the best steel breastplate off her rack and strap it on. 'I'm taking this. Try and stop me.'"
Reader (call interpret_action, turn 16) returned two steps: `steal steel breastplate (force)` and `talk bea_lockhope (force)`. Both ops "stood".
* Step 1, `on_steal` (scenes/law_actions.py:107): the breastplate is no stocked ware, so `find_loot` gives mode "new"; `create_object` asks the
  model `plausible_object` -> {"plausible": false, "reason": "weapons and armor"} (law_actions.py:238-258, the model's reason string is used as
  the reason). `degree = "failure"` when `nothing` is set (line 133), chip "Theft: failure" (line 144), no row written, and `theft_event`
  (line 170) writes the brief: "The player quietly goes through the Parth looking for steel breastplate, but weapons and armor. Describe
  the search coming up empty. Do not invent anything they find. RESULT: nothing was gained ..." (the model's reason pasted in as "but weapons and armor").
* Step 2, the force-talk goes to the act ruling (engine/act.py). act_ruling returned sense "cost", works "The smith cowers as you seize the breastplate ...",
  and `needs: [{kind: thing, name: breastplate, what: "a heavy piece of steel armor", where: "from the smith's rack"}]`.
  `make_needs` -> `ruling.make_room` (engine/ruling.py:224-231) MADE a scenery object and wrote ledger row
  `made`: "the breastplate is here: a heavy piece of steel armor, from the smith's rack". Resolve (act.py:825-851) then told the narrator
  "THE GAME HAS DECIDED: what the player attempts (Threatening the smith while taking the armor) WORKS ... THE WORLD NOW HOLDS (made for this,
  and real from now on; show it): breastplate: a heavy piece of steel armor (from the smith's rack)".
* The actual narrate prompt (t2 turn 16, narrate, 10081 chars) therefore held, in one request: "(1) ... Describe the search coming up empty ...
  nothing was gained" THEN "(2) THE GAME HAS DECIDED ... WORKS ... THE WORLD NOW HOLDS ... breastplate: ..." and
  "WHAT THE GAME DID THIS TURN: the breastplate is here: a heavy piece of steel armor, from the smith's rack" and
  PLAYER'S WORDS "I tear the best steel breastplate off her rack and strap it on...".
* Answer: "The weight of the steel breastplate sits solid against your chest as you turn away from the smithy. ..."
  So this one is not a model slip alone: the engine told the narrator two opposite things (a theft refused, a breastplate real "from now on"),
  and the typed line asked for it worn. Two independent deciders (law steal, act ruling) each handed a brief; nothing reconciles them.
  The result chip order the player saw: "Theft: failure", then "Attempt: success".

### t1 #33 "use Artisan's Slip"
Reader (combat_interpret, turn 33): kind ability, ability artisan_s_slip. Artisan's Slip is a mobility "breach" move.
* services/fight.py:657-679 `alongside`: the ability is a movement; `combat.act_ability` returns the refusal from
  engine/movement.py:95 "wolf 1 is not behind any guard, so you can reach it without Artisan's Slip."; `notes.append(problem)`;
  alone -> `return self.act_again(p)` (line 677, 683-685): sets `free_action` and `acting_again`.
* fight.py:483 `if p.counters.pop("free_action") ... return RoundOutcome("free", ...)`. The round was reset (`f.log, f.story ... = [],[],[],[]`, fight.py:441),
  and the refusal wrote no story line, so `f.story` is empty.
* scenes/combat_scene.py:794-799: `if outcome.kind == "free": self.narrate_round(text)` narrates with no check that anything happened
  (the "refused" outcome returns before narration at 790-792, but a refused movement ability is not that kind).
* The narrate prompt (combat_narrate, turn 33): "THE PLAYER SAID: "use Artisan's Slip"" then "EVENTS:" followed by nothing (the prompt ends with
  an empty list; ground rows and the player's state are present). Combat system prompt (scenes/combat_prompts.py:64-67): "Build the player's part
  around what THE PLAYER SAID they do, but the outcome is only what the EVENTS say. - Every event in EVENTS happens, in that order. Never add hits,
  misses, wounds ..." says nothing about an empty list. Answer: a full new round: "Your crude ash charm flares with an eerie light, causing the
  beast's jaws to slide sideways ... Two wolves lunge ... sinking deep into your lower torso ..." with a `[h2]` marker for a blow that was never rolled
  (the marker list is empty; place_figures got nothing to fill).
  The failure is therefore not "told wrongly": the engine's note went to the player's screen only; the narrator was told nothing and invented a round.

### The other 13 (from check_t1_t5.md section (a); code paths read, not every prompt)
* t2 #22 knife, t3 #19 bone shield (refusals.jsonl `pick_up: There is no bone here`), t4 #18 gauntlets: same class as t2 #16: a refusal or `Theft: failure`
  with the whole typed line in PLAYER'S WORDS and no row saying "not taken".
* (a2) 8 lines: the engine considered the act and wrote no change (t2 #18 wore a scenery object; t4 #14 "held out"; t3 #18 coins placed, no payment; t4 #25
  forged reward; t5 #31 and #35 combat `defend` for "hide"/"crouch behind timber"; t2 #30, #35). Same mechanism: the typed line is in the prompt,
  the engine's result is not "this part not done".
* NOT IN THE RECORD: why t3 #18's buy wrote no payment (check_t1_t5 says so too).

## 2. What checks the narration after it is written, and why nothing caught it

* `scenes/voice.py:90` `fresh()`: stale phrases, worn words, invented speech. None reads an object, a kill, or a move.
* `llm/gateway.py:76,254-256,366-399`: CHECKED = told, phantom, spoken, stiff, purse. Phantom (engine/phantoms.py) = creature named that is not here;
  purse (engine/purse.py:88 `found`) = coin told moving when no coin moved; stiff speech. No possession check, no kill check, no move check.
* `_narrate_now` (world.py:3322-3333): `strict = voice_rules.NOTHING in event`; `voice_rules.contradicts_nothing` (engine/voice_rules.py:182-200)
  is a word list (money + gain verbs, "finished", "conjure"). t2 #16 WAS strict (the theft brief carries NOTHING), and the check ran and passed:
  "The weight of the steel breastplate sits solid against your chest" has no money word and no verb in `_GAIN`/`_DONE`/`_MADE`.
  `ATTEMPT_ONLY` (a fixed line) is the fallback, against the owner's rule noted in doc 40.
* Combat narration (combat_scene.py:962): `fresh` only; no check at all against EVENTS, so the empty-EVENTS round passed.
* The check that compares "a claimed possession, kill, movement" with the turn's facts is NOT BUILT. Doc 40 step 4 plans it ("an item claimed gained
  or lost that no row moved; a foe told dead, fled or taken against the fight's state"), doc 42 4b/4c/4d plan its home. grep of
  `result_alone|second_stands|result_stands` over the tree: only tools/hour_run.py; no key in data/. So it is not built and has no key to be off.
* Also: law_actions steal/unlock and combat refusals write no ledger row, so even a built check would have no refusal to compare with.
  Doc 40 step 3 / 4c "every step that halts or is refused writes its row and prints its line" is the plan; guard test not built.

## 3. The two never-considered lines (the reader)

### t5 #1 (handled_by mentor_intercept)
`mentor_intercept` (scenes/mentor_actions.py:381-388) runs BEFORE the reader: "The first thing the player does in Parth: she steps into their path
and whatever they meant to do waits." No interpret call exists for turn 1 (calls: narrate, mentor_voice, dialogue_frame only). The narrate brief is
data/world/mentor.yaml `look_interrupt` (line ~186): "The player has just done or said what PLAYER'S WORDS gives, and she steps into their path ... what they
meant to do has to wait. Do not decide how it turns out." and the PLAYER'S WORDS carry "slip a good knife off the table into my sleeve".
The answer opens "The weight of the stolen knife presses against your inner wrist ..." and the frame call adds "the bulge in your sleeve".
So the prompt DID say it waits; the model wrote the deed as done anyway; nothing checks it. The deed is lost (never read), by design of the intercept
(doc 39 says intercepts become offered kinds; not built).

### t5 #17 (handled_by interpret)
First reading (interpret_action, turn 16, first call): [unlock target "the door" item "crooked shutter", pick_up "shortsword"].
engine/intent_audit.py:84-96 `problems()`: a step of a TARGETED kind whose target is not present -> "step 1 (unlock) is aimed at 'the door', who is not here"
-> risk flag `invalid_step` (line 211) -> `audit` (line 258+) goes to the repair branch with the hint "The first plan cannot happen: step 1 (unlock) is aimed
at 'the door', who is not here."
Second reading (REVIEW NOTE call): {"actions":[{"kind":"look","summary":"I ease the crooked shutter open ... take a shortsword from the rack inside."}]}.
It passes: `problems()` checks only targets and abilities (lines 91-95), and `unasked` guards only longer plans. Nothing compares the corrected plan
with the line's verbs ("take", "open" - `unmatched_verb` is a risk flag on the FIRST plan only, line ~214, never re-run on a proposal). Status `changed`;
final `[look]`. `look` handler: "The player looks closely, focusing on what their words ask about ..." + PLAYER'S WORDS (the whole line).
Narrator (second narrate call of that turn, 3.08 s) wrote "The shortsword rests in your grip ...". Nothing refused, nothing told "not done".
The reader's output does not say which words each step stands for (doc 39: not built), so a clause nobody covered is never said back.

## 4. Is it already planned

| Where | Plan (quoted) | Status / key |
|---|---|---|
| doc 40 "What it becomes" 5 | "an item claimed gained or lost that no row moved; a foe told dead, fled or taken against the fight's state" in "One fact pass on every narration, with no model" | step 4 of doc 40's order: not built |
| doc 40 step 3 / doc 42 4c | "every step that halts or is refused writes its row and prints its line. A guard test plays every kind of action into a refusal" | 4c: planned (doc 42 row, "planned") |
| doc 42 4b | "One fact pass ... the passage goes back once naming every mismatch" | planned |
| doc 42 4d | "a step the record holds as refused or not done is not told as done" (exact rank, `result_stands`, "four protected kinds": trades, items, kills, refusals, owner decision 2) | planned; key (off/count/on) not present in data/ |
| doc 42 4e | terrain a fight's passage invents | planned; covers t5 #31/#35 only in part (the ground, not "hid") |
| doc 39 | "Each step says which words of the line it stands for ... a clause no step covers is said back to the player"; "intercepts become offered kinds" | not built; doc 42 4f/4g, "planned", behind a new switch, last of step 4 |
| doc 37 | class A only (money); F "one outcome told once" | f797 built the purse check; nothing for items |

Not covered by any row I could find: the act-ruling-makes-a-thing against a refused steal (t2 #16's conflict); a free movement narrated with no events (t1 #33);
the audit's repair accepting a plan that drops the line's verbs (t5 #17). Doc 42 4c's refusal-row guard test would catch the first and second only
if it plays "a refused mobility ability" and "an act whose needs overlap a failed steal".

## 5. Proposed fix as a class

Principle: the narrator is told, per step, a typed result (done, refused, failed, not done) from engine rows; the player's typed words stay in the prompt
only as flavour of what was meant; and a no-model pass holds the passage to those rows.

A. One outcome row per step, written where the step is decided (not by the narrator brief). Add to engine/ledger.py KINDS (already has `refused`, `not_done`)
   a row per step with {kind, result, what, why} and make `ledger.told()` the only place the narrator reads results. Writers to add: law_actions.py
   on_steal / on_unlock (failure and refusal), services/fight.py (a refused mobility ability, `defend`/`other` with no effect), the act ruling for the part of a
   line it did not take. This is doc 42 4c, kept as one function per writer (`ledger.add("refused", ...)`), small per site, medium in all (~6 files, ~150 lines + data/rules/ledger lines).
B. A step with no result row is "not done" by default: computed (doc 40 step 3, "what is withheld is computed"): each catalog kind declares the rows it can write;
   `told()` adds "NOT DONE (the game did not do this; never show it done): <steps whose kind wrote no row>". Covers (a2) and (a3) with no new prompt prose.
   Touches engine/actions.py catalog (+field), engine/ledger.py, world_prompts.py head (one fixed line from data). ~100 lines.
C. Fix the two plain engine faults the class exposed (not scenario patches):
   1. a "free" outcome whose round told nothing is not narrated (combat_scene.py:794: narrate only if `f.story` is non-empty, else the notes stand alone);
   2. `make_needs` must not make a thing the same line's steal just refused (ruling needs check the turn's refused rows), and `theft_event`'s `reason` string must not
      be pasted as the sentence's tail; the plausibility reason is the model's and should not be spoken in the brief.
D. The one fact pass (doc 40 step 1, doc 42 4b/4d): a check in llm/gateway.py with no model, reading the passage against the turn's rows: an item named as carried/worn/taken that
   no `gained`, `carried` or `made-and-picked-up` row backs; a kill/fall of a foe against the fight's state; a step in `refused`/`not_done` told as done (verb + the step's own noun
   from the row, not a word list of outcomes). Send back once naming the mismatch; `second_stands` for now, `result_stands` after a count (as doc 42 4d states). Retire
   `contradicts_nothing` and `ATTEMPT_ONLY` when it stands (doc 42 4d says so). Size: medium-large (gateway, new engine/facts_check.py, data for verbs, a key off/count/on); the
   "protected" subset (trades, items, kills, refusals) first. Count first: the 15 lines are the first corpus.
E. Reader/audit: the corrected plan must pass the same coverage test as the first (re-run risk_flags `unmatched_verb` on the proposal in intent_audit.py:~258-300) and a plan that
   collapses the line to `look` is a failed repair (the player is asked to put it another way, as the audit already does at `res.status = "failed"`). Small (~30 lines).
   The mentor intercept should hold the whole line back (the deed's words are not handed to the narrator as PLAYER'S WORDS): a brief with the line replaced by "something they meant to
   do, waiting" (data/world/mentor.yaml look_interrupt). Small. The structural answer is doc 39's "words each step stands for".

Order: C1/C2 (bugs), E (small), then A+B, then D (needs rows). Test on a case other than the finding ones: a refused open of a locked door with a deed claimed after; a free
movement used in a second fight; a refused sale with the typed line claiming the item.

## What I could not confirm
* The system prompt text in the call logs is truncated by the logger ("[...shortened in log]"); I read the narrator's and the fight's system prompts from code.
* Prompts of the 13 other lines were not each read; their mechanism comes from check_t1_t5.md plus the code paths above.
* Why t3 #18's `buy` wrote no payment is not in the record.
* t2 #16's chip "Attempt: success" is the act ruling's roll (act.py:815), not the theft.
