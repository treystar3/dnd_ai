# Survey, area "model": model calls, the budget, the runtime, and what Gemma 4 12B has been measured to do

Checkout: /home/user/dnd_ai, HEAD 51223b4 (branch claude/trusting-albattani-ihr2uf, main lineage), read 2026-12-22.
Read-only. Nothing in the repository was edited. Three small read-only Python snippets were run against the kept
recordings (data/replay/sessions) and engine/budget.py's own `estimate`; they live in
session-scratch/survey/work/ (golden_calls.py, golden_input.py, golden_seq.py, price_act.py).

Marks used below:
- `[code]` read in the file at the line given (line numbers as of this checkout).
- `[golden]` counted from data/replay/sessions/*/calls.jsonl by my snippet (real prompts built by the game, answers
  from the test stub, so prompt sizes are real and answer sizes are not).
- `[measured: doc]` a number another session measured on a real model, with the document that holds it. I did not
  re-run any model.
- `[arith]` my arithmetic with engine/budget.py `estimate` (prompt characters / 4 / read tps + answer tokens / write tps).
- `[other branch]` from `git show origin/codex/gemma-tuning-trials:docs:measure/2026-12-gemma-tuning-trials.md`,
  not on main.

Working definitions (UNINTENDED INPUT, HONOR, REMEMBER) are the task's and are used in those exact senses.

---

## 0. The five facts a designer should carry out of this report

1. **An improvised act today is a chain of five required model calls, each able to lose the line**:
   `interpret_action` -> `audit_meaning` -> `audit_compare` -> `act_ruling` -> `narrate`, plus a second
   `interpret_action` when the audit's compare says no. A step of kind `other` always raises the audit
   (engine/intent_audit.py:247-248). `[code]` `[golden]`
2. **Time is not the binding limit on the card the budget is priced on, and it is on the minimum card.** Measured on the
   owner's RTX 4070 Ti Super an improvised act's turn is 8.8 s at the median and 13.2 s at p95; the same turns scale
   to about 20 s and 30 s on the 3060 estimate. The gate's own conservative price for the three improvised acts in the
   kept recording is 41.2 to 41.9 s of the 60 on the 3060's baseline prices. `[measured]` `[golden]` `[arith]`
3. **Everything the model writes is under a grammar, and under a grammar this model does not think.** The request
   carries `enable_thinking` but the grammar holds from the first token; thinking produced zero reasoning tokens in two
   separate measurements. Required fields are emitted first, so the act ruling writes `sense` before any reason.
   `[code]` `[measured]`
4. **The per-scene grammar is what made structured rulings reliable.** Before it, 67 of 179 act rulings were valid
   answers; after it, 198 of 198, in every later pass. The model's judgment was never the weak part of that call; the
   vocabulary it is allowed to write in is closed (30 change words, 10 part states), and what falls outside it can
   only be said in free text handed to the narrator. `[measured]` `[code]`
5. **A trained reader adapter exists and is off.** The plumbing (per-request LoRA by `voice`) is in the runtime and
   the request body; the gateway sends no voice and no adapter is configured. Trained adapters read better (35 -> 45
   of 63 real lines) and did not harm players less (168 vs 178 of 648 replayed reads harmed), because correct readings
   carried details the engine's fields could not hold. `[code]` `[measured]` `[other branch]`

---

## 1. What the area does today with an unintended input

### 1.1 The one door

- Every chat call goes through `generate()` at llm/gateway.py:184; it is the only caller of `backend.chat`
  (llm/gateway.py:283; llm/backend.py:7 says so). Callers get a validated pydantic object or an `LLMError`, never raw
  text (llm/gateway.py:1-7). `[code]`
- Order inside `generate()` (llm/gateway.py:203-217):
  1. `asked.wanted(task)` (204): inside a restartable operation the call goes through engine/asked.py (see 11.2).
  2. `budget.allow(task, chars)` (212): raises `BudgetSpent`, `Deferred` or `Dropped` before any try.
  3. `operation.note_legacy(task)` (213): records a call made inside an open transaction, for the f470 ratchet.
  4. `backend.task(task)` (216): lets the source pick the server slot by task name.
  5. `_generate` (245-483): up to `retries + 1` tries (default retries 2, gateway.py:190), each warmer by 0.15
     (data/rules/sampling.yaml:25), each with its own seed (gateway.py:82-90, 281), each charged to the budget
     (298, 315), each logged (584-619).
- A returned answer is validated by the contract (`schema.model_validate_json`, gateway.py:356) and then by the
  shared checks (speech truth, content guard, hygiene, phantoms, purse, stiff speech, name, passage checks:
  gateway.py:362-432). A refused answer is sent back with its draft and the reason (472-475); the same reason twice
  running ends the tries (341-342, 469-470).
- Failure kinds per try are llm/errors.py KINDS; `deadline`, `unreachable`, `loading`, `too_big`, `invalid` end the
  tries; `unreachable`, `loading`, `too_big`, `invalid` cost the budget nothing (llm/gateway.py:42-44).
- Beneath the gateway: llm/backend.py (one source at a time, layers by rank: recorder 10, night counter 20, busy
  light 30; backend.py:59, 403-419), llm/llama.py (the llama-server request and transport), llm/runtime.py (the
  game's own llama-server child), llm/worker.py (foreground calls take the card from background calls).
- The embedder (llm/embed.py) is the only other model call. It is not a gateway task; each uncached text is charged
  to the turn's budget as required time (llm/embed.py:83-84; engine/budget.py:174-182).

### 1.2 Every model call a typed line can make today, in order

Shipped switches that decide which calls exist (checked in data and config, not in prose):

| Switch | Shipped value | Where | Effect |
|---|---|---|---|
| `config.AUDIT_ENABLED` | True | config.py:78 | the audit's two calls on a flagged plan |
| `config.THINK`, `THINK_TASKS` | False, empty unless `DND_THINK_TASKS` is set | config.py:4, 38 | no task thinks |
| `prose.yaml plain_text` | `[]` | data/rules/prose.yaml:17 | every answer is JSON under a grammar, the narrator's too |
| `reply.yaml decide_then_speak` | false | data/rules/reply.yaml:8 | no `npc_decide` call before a person speaks |
| every `DND_*` trial flag in config.py:2-26, 124 | off unless the variable is "1" | config.py | the trial readers and checkers (most `audit_compare` and `canon_check` sites) make no call |
| `interpret.yaml ways_out_shown` | false | data/rules/interpret.yaml:6 | reader prompt unchanged |

The turn is `WorldScene.turn` (scenes/world.py:2899). For a line the reader sends to an improvised act (step kind
`other`, for example "I slide my staff through the handles of the double doors"):

| # | Task | When | Call site | Slot | Grammar | Temp as sent | max_tokens | Tries | Budget need | Inside a transaction? |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 | `act_ruling` (an earlier act left waiting) | only if this character has a waiting act | scenes/world.py:2932 -> 748-759 -> engine/act.py:1008 take_up -> ask (act.py:316) | 1 | yes, per scene | 0.3 | 700 | 3 | required | no (asked outside) |
| 1 | embed | when an embedder is up: the reader's candidates by meaning | engine/relevance.py:35-36, 54-55, 74-75 via llm/embed.py:74 | embed server | n/a | n/a | n/a | 1 | required time | no |
| 2 | `interpret_action` | always (unless an intercept or an open question takes the line first) | scenes/world.py:2978 -> 2770 understood -> 3659 understand -> 5103 interpret -> 5238-5239 | **0** (alone) | yes: ActionPlan, or EncounterPlan when a creature is in view (world.py:5193) | 0.2, then 0.35, 0.5 | 3200 (data/rules/interpret.yaml:4) | 3 | required | no (outside any operation) |
| 2b | `interpret_action` again ("independent" read) | when the first reading repeats the last mechanical choice, copies earlier wording, or follows a watch | scenes/world.py:5266-5276 | 0 | yes | 0.2 | 3200 | 3 | required | no |
| 3 | `audit_meaning` | **every plan holding an `other` step** (risk flag `other_intent`, engine/intent_audit.py:247-248), and other flags (two or more steps, money words, unmarked force, unmatched verb: 241-267) | scenes/audit_actions.py:132-133 | 1 | yes: AuditMeaning | 0.1 | 120 | 2 | required | no |
| 4 | `audit_compare` | with 3 | scenes/audit_actions.py:136-138 | 1 | yes: AuditVerdict | 0.1 | 160 | 2 | required | no |
| 5 | `interpret_action` (a second reading with a REVIEW NOTE) | when the compare says no, or the plan cannot happen: up to two rounds (engine/intent_audit.py:364-366) | scenes/audit_actions.py:149 | 0 | yes | 0.2 | 3200 | 3 each | required | no |
| 5b | `clarify` | when the audit fails or cannot be made: the world asks back, the step is not done | scenes/audit_actions.py:206-213, 303 | 1 | yes: Clarify | 0.4 | 120 | 2 | required | no |
| 6 | `relief_check` | only at a road stop whose need has a condition | engine/act.py:784-791 -> engine/road_relief.py:105 | 1 | yes: ReliefCheck | 0.1 | 200 | 2 | required | no (asked outside) |
| 7 | **`act_ruling`** | the improvised act itself, unless a kept ruling for the same act applies (engine/act.py:796, 405-420: then **no call**) | scenes/world.py:7356 -> engine/act.py:766 act -> 799 -> ask 288-320 -> generate at 316-317 | 1 | yes: `ActRuling` shaped for the scene (engine/act.py:166-258) | 0.3, then 0.45, 0.6 | 700 | 3 | required | no: listed in budget.yaml `asked_outside` (line 38), the step's operation is restartable (scenes/world.py:2441) |
| 8 | **`narrate`** | the act's telling (a no, a failure and a waiting act are told too) | scenes/world.py:4950-4953 `fresh("narrate", ...)` | 1 | yes: Narration | 1.05 (0.9 + `TEMP_ADD` 0.15), repeat penalty 1.25 over 256 | 2048 | 3 | required | yes: its own `passage` operation (a telling operation, not counted by the ratchet: engine/operation.py:137) |
| 8b | `narrate` rewrite | when the draft reuses stale phrasing, leans on worn words, puts words in a mouth, or contradicts the game's result | scenes/voice.py:131-133 | 1 | yes | 1.15 | 2048 | 3 | required | yes |
| 8c | `narrate` at 0.2 | when the passage claims a gain the engine did not give | scenes/world.py:4960-4964 | 1 | yes | 0.2 | 2048 | 3 | required | yes |
| 9 | optional calls after the line | `npc_remark` (scenes/world.py:3065), `event_judge` for a deed waiting on a situation (3063), `situation_parts` and `situation_agree` for a birth (3064), the party's `exchange`, `overheard`, `canon_extract`, `hire_chat` in the tail (3060) | various | 1 | yes | by task | by task | by task | optional except the speech ones | asked outside |

Evidence that this is the order in play: the kept recording `stub_short`, inputs 27 ("I call out to see if anyone
is here."), 33 ("I try my luck at a game of dice.") and 34 ("I whistle an old marching tune.") each made exactly
`interpret_action, audit_meaning, audit_compare, interpret_action, act_ruling, narrate` `[golden]`. The second
`interpret_action` is there because the test stub's AuditVerdict answers `{"matches": false}`; with a compare that
says yes the chain is five calls. `act_ruling` rows carry no operation id (asked outside); `narrate` rows carry one.

An unintended input that the reader takes as speech ("I tell the innkeeper I am a tax collector", "I promise the
smith ten ore by week's end") takes the talk path instead: `interpret_action` -> (`npc_profile` the first time the
person is spoken to) -> `npc_conversation` -> (`dialogue_frame`, optional), as in `stub_short` inputs 2, 3, 30, 31
`[golden]`. No ruling call is made on that path. `npc_decide` does not run as shipped (reply.yaml:8).

### 1.3 Sizes: prompt and answer

Prompt characters are from the three kept recordings (stub answers; early game; small scenes). Tokens measured on
real play are from the documents named. The budget counts 4.0 characters a token (data/rules/budget.yaml:15).

| Task | Calls in goldens | System chars (p50) | User chars (p50 / max) | Prompt tokens at 4 chars | Prompt tokens measured (median) | Answer tokens measured (median / max) | Budget table `answer_tokens` |
|---|---|---|---|---|---|---|---|
| `interpret_action` | 47 | 10,243 | 2,978 / 5,870 | 3,305 | 3,861 (owner's card, 43 calls) `[measured: docs/measure/2026-11-21_turn_split_4070tis.md]`; 3,969 (5090, 2,481 calls) `[measured: docs/design/32_code_audit/tables/logs_fields.md]` | 60 / 700 (logs_fields.md) | 120 (budget.yaml:45) |
| `audit_meaning` | 4 | 233 | 186 / 266 | 105 | 160 | 22 / 35 | 60 |
| `audit_compare` | 4 | 427 | 143 / 152 | 142 | 221 | 39 / 95 | 60 |
| `act_ruling` | 3 | 3,406 | 2,805 / 2,812 | 1,553 | not in the token tables; prompt "about 65 tokens longer" after f609 `[measured: docs/measure/2026-11-12_phase2_pod.md section 8]` | 187 and 182 (two passes, f613), longest 440 `[measured: same doc, sections 7 and 9]` | 260 (budget.yaml:67, "a first estimate, to measure") |
| `narrate` | 26 | 5,185 | 2,110 / 4,745 | 1,824 | 2,372 (owner's card, 25 calls); 2,346 (5090) | 160 / 460 | 260 |
| `npc_conversation` | 12 | 8,857 | 6,734 / 7,634 | 3,898 | 4,499 (owner's card); 5,138 (5090); night p95 36,345 chars `[measured: data/measured/bundle_d_baseline.yaml tasks]` | 150 / 2048 | 120 |
| `dialogue_frame` | 6 | 5,120 | 2,197 / 3,025 | 1,829 | 2,196 | 66 / 229 | 120 |
| `situation_parts` | 1 | 3,910 | 2,349 | 1,565 | 1,634 | 694 / 891; "761 at the median" (budget.yaml:96-97) | 800 |

What fills the three prompts that matter for an improvised act `[golden: stub_short input 27, printed in full by golden_input.py]`:

- **`interpret_action`** (12,486 chars): a 10,381-character system message of reading rules (the kinds, the step
  fields, markup rules), then TIME, CURRENT PLACE, PLACES (at most 32, data/rules/interpret.yaml:5), PEOPLE HERE,
  PEOPLE ELSEWHERE (at most 8), the conversation partner, FOR SALE, YOUR ABILITIES, YOUR PACK, KEY ITEMS, ON THE
  GROUND HERE, ITEM BOX, WHO BUYS WHAT, RECIPES, CURRENT SPOT, RECENT SUBMISSIONS (3 turns as JSON,
  interpret.yaml:25), PLAYER TYPED. Built at scenes/world.py:5103-5226.
- **`act_ruling`** (6,112 chars): the 3,406-character SYSTEM (engine/act.py:28-59), then PLACE, TARGETS by code,
  THE CHARACTER (gear, 12 pack items, 12 abilities), what they can do beyond the ordinary, CAPABILITIES (12),
  CHECKS, **CHANGES (30 change words, each with the kinds it lands on)**, **BECOMES (10 part states: lit, dark,
  blocked, barred, opened, cleared, flooded, collapsed, fouled, marked)**, FAIL (6), ROLES (about 52), THE LAST
  PASSAGE (one passage: `ws.recent_narration[-1]`, act.py:85), the line's earlier steps not done, THE PLAYER TRIES,
  THEIR WORDS (engine/act.py:73-97).
- **`narrate`** (7,131 chars): the 5,185-character narrator system, then GAME STATE, PLACE, VISIBLE, PEOPLE HERE,
  ALREADY SHOWN THIS VISIT, THE PARTS OF THIS PLACE, IN VIEW, GAME EVENT ("THE GAME HAS DECIDED: ..."), PLAYER'S
  WORDS, RECENT NARRATION, three exemplar passages.

Caveat on size: the goldens are early-game stub sessions. Live prompts are larger (the reader's measured median is
3,861 tokens against 3,305 here; a townsperson's prompt was 17,750 characters at the median in the 2026-11-17 live
gate against 15,591 here).

### 1.4 What the act ruling may answer (the model's whole vocabulary for an improvised act)

`ActRuling` (llm/contracts.py:1988-2004): `sense` (yes, cost, no), `why`, `answer`, `works`, `instead`, `uses`
(target codes), `needs` (at most two things the world must hold: feature, person, thing, way), `requires`
(capabilities), `stakes` (check, hard), `changes` (list of `ActChange`), `fail`, and an optional `place_effect`
that only exists when `DND_IMPROVISED_EFFECT_CHOICES=1` (engine/act.py:233-238; off as shipped).

`ActChange` (llm/contracts.py:1961-1977): `target` (a code from TARGETS), `becomes` (one of the CHANGES words),
`state`, `to`, `who`, `about`, `because` (words, coin, goods, force, evidence, earlier, skill), `needs`, `label`.

The grammar the model writes against is built for each call from the scene (`shape`, engine/act.py:166-258): targets
by code only, each offered only the change words that land on its kind, a situation itself never a target, the
state enum only where a change gives a state, short free text (act.yaml `grammar`: why 200, answer 600, works 300
characters, line 14-15), at most 8 changes (act.yaml:12). The change words are the 30 keys of data/rules/changes.yaml
`changes` (line 10 on) and the part states are the 10 keys of data/rules/features.yaml `becomes` (counted by yaml
load). **So a durable effect the engine has no change word or
target code for cannot be written by the model at all.** It can only appear in `works`, `why` or `answer`, which the
narrator is told and nothing else reads.

### 1.5 What each failure does to the line

| Call that fails | What the player gets | Where |
|---|---|---|
| `interpret_action` (every try) | the line is not taken: nothing happens, nothing is lost, one "not taken" line | scenes/world.py:2777-2780, 2993-2994; `[measured: docs/design/32_code_audit/tables/task_failures.md row 1]` |
| `audit_meaning` or `audit_compare` | status "unsure" on a flagged plan: the world asks the player to reword; "the line, read rightly, is not done" | engine/intent_audit.py:402-408; scenes/audit_actions.py:210-213; task_failures.md rows 2-3, marked ASK, "told wrongly" |
| the budget refuses an audit call | the error is re-raised (intent_audit.py:403-404), so the understanding fails and the line is not taken | `[code]` |
| `act_ruling` (every try, or deferred) | `ask` returns None (engine/act.py:318-320); the act is saved as waiting (`act_pending`), its beginning is narrated, 5 game minutes pass; it is asked again before the next line, up to 3 tries, then told as "comes to nothing" | engine/act.py:800-803, 977-1002, 1008-1053, 1056-1072; data/rules/act.yaml:105-110 |
| `narrate` | the passage operation rolls back; a stand-in line from data is shown; what the act committed stands | scenes/world.py:3028-3036 |
| a `narrate` rewrite | the draft stands (`_quiet`, scenes/voice.py:133-136) | `[code]` |

---

## 2. The budget

### 2.1 The arithmetic

- data/rules/budget.yaml:11-15: `limit_seconds: 60`, `margin_seconds: 5`, `floor_seconds: 8`, `reserve_seconds: 20`,
  `chars_per_token: 4.0`. So 55 s are usable; a required call is refused only when less than 8 s remain; an optional
  call must leave 20 s while a passage is still ahead.
- engine/budget.py imports no clock (lines 17-18; an AST fence in tools/sim/budget_468_test.py keeps it so). A call's
  price is `prompt_chars / 4 * (1 - cached_share) / read_tps + answer_tokens / write_tps` (`estimate`, 84-91).
- One Budget opens per input (`budget.open()`, scenes/world.py:1781). `allow()` runs before a call's first try
  (budget.py:139-159): tool tasks always pass; a required task raises `BudgetSpent` only when `remaining < floor`;
  an optional task whose table price exceeds `remaining - reserve` raises `Deferred` or `Dropped`. `charge()` runs
  after every try, failed and refused drafts included, at the answer's real size (161-172).
- A required call still running gets a wall-clock deadline of `max(floor, remaining)` (184-186; passed at
  llm/gateway.py:278, 283). Below the minimum card `SLOW` lifts the deadline and keeps the arithmetic (budget.py:71,
  262-268).
- **The price is the owner's card's, not the 3060's.** data/tools/cards.yaml:16 `priced_on: RTX 4070 Ti Super 16GB`;
  data/measured/card_profile.yaml:5, 13-15: 1891.3 prompt tokens a second, 102.9 answer tokens a second, 0.007 s an
  embedded text, measured 2026-11-23 on 266 calls. engine/data_check.py:456-473 refuses a profile that is not the
  priced card's. The 3060 figures (756.8, 31.7, 0.15) survive only as `DEFAULT_PROFILE` for a missing file
  (engine/budget.py:31) and as the kept recordings' own prices (data/replay/sessions/*/meta.json `profile`;
  data/measured/bundle_d_baseline.yaml:62 `priced_at`). Owner's decision: GOALS.md:160.
- **No real 3060 has been measured.** The 3060 figures were "scaled from an A4000"
  (docs/measure/2026-11-21_turn_split_4070tis.md, "The card" table; docs/measure/2026-11-12_phase2_pod.md section 3).
  Scaling the same play from a 4090 by raw compute gave 213 prompt tokens a second, about three times more
  pessimistic (same section).
- The table has 66 tasks: 38 required, 23 optional, 5 tool; 34 are named in `asked_outside`; one operation may ask
  at most 48 calls outside it (budget.yaml:31-42; counted by yaml load).

### 2.2 What an improvised act's turn costs today, and the headroom

Three views. All are for a one-step improvised act in a small scene.

| View | Owner's card (in force) | 3060 estimate | Source |
|---|---|---|---|
| A. Measured live, median / p95, improvised attempts at a road stop with companions (native arm, first attempts, one seed, 8 wordings and 4 controls) | 8.8 s / 13.2 s | 20.1 s / 30.3 s | `[measured: docs/measure/62_trial/r1c-live.md lines 87-88]`; r1b-live.md:129 gives 8.8 s and 19.9 s |
| B. Arithmetic on the golden's recorded prompts (6 calls, including the second read), answers at measured medians, with the measured cache share (0.75 reader, 0.20 narrator) | 7.7 s | 23.0 to 23.2 s | `[arith]` price_act.py |
| C. Same, no cache credit | 10.3 to 10.5 s | 29.7 to 30.2 s | `[arith]` |
| D. Same, answers at the budget table's sizes (what the gate keeps) | 13.8 to 14.0 s | 40.8 to 41.3 s; the kept figures are 41.2, 41.9 and 41.9 s for stub_short inputs 27, 33, 34 | `[arith]`; data/measured/bundle_d_baseline.yaml `estimates.stub_short` |

Per call, view B and D for stub_short input 27 on the 3060 estimate: reader 2.9 s (7.9 at table size, uncached),
audit_meaning 0.8 (2.0), audit_compare 1.4 (2.1), second read 2.9 (8.0), **act_ruling 7.9 (10.2)**, narrate 6.9
(10.6). On the owner's card: 1.0, 0.3, 0.5, 1.0, 2.6, 2.3.

Headroom against the 55 usable seconds:

- Owner's card: about 41 to 47 s. Time does not constrain a new call there.
- 3060 estimate: about 25 to 35 s in views A to C, about 14 s in the gate's price (view D). Without the second
  reader pass (a compare that says yes) view D falls by about 8 s.
- A turn can run longer than these: each call has up to three tries, the narrator may be asked once or twice more
  (rows 8b, 8c), and a compare that says no adds one or two reader calls. The kept recordings already hold plain
  inputs kept over the limit at the 3060's prices (66.7 to 69.6 s: bundle_d_baseline.yaml header and
  `estimates.stub_short` 28, 35, 36, 37), none of them improvised acts.

### 2.3 The price of a new call

`seconds = prompt_tokens * (1 - cached) / read_tps + answer_tokens / write_tps`.

| A call of this shape | Owner's card | 3060 estimate |
|---|---|---|
| narrow check: 300 tokens in, 40 out | 0.55 s | 1.7 s |
| the relief check as measured through the game: 139 calls in 58 s | 0.42 s a call `[measured: docs/measure/62_trial/relief-l0.md]` | not measured |
| ruling-sized: 1,500 in, 190 out | 2.6 s | 8.0 s |
| reader-sized, cached 75%: 3,300 in, 60 out | 1.0 s | 3.0 s |
| parts generation: 1,600 in, 760 out | 8.2 s | 26 s (22.0 s p50 in data/measured/situation_thinking.yaml arm `off`, in that file's card seconds) |

Rules of thumb on the 3060 estimate: 100 answer tokens cost 3.2 s; 1,000 uncached prompt tokens cost 1.3 s.
Writing dominates: on the owner's card writing was 64% of the server's time and reading 36%
(docs/measure/2026-11-21_turn_split_4070tis.md).

The single `write_tps` hides a real difference: structured answers write faster than prose because the draft model's
guesses are accepted more often. On one RTX 2000 Ada `[other branch]`: `interpret_action` 64.0 tokens a second
(93.3% of draft tokens accepted), `act_ruling` 48.3 (65.5%), `audit_compare` 60.0 (73.3%), `situation_parts` 60.5
(83.8%), against `narrate` 30.2 (26.0%) and `npc_conversation` 38.1 (44.7%).

---

## 3. The runtime

- **Model and server.** Gemma 4 12B as a Q4_K_M GGUF, 7,381,383,680 bytes, pinned by sha256; a 465 MB draft model;
  nomic-embed-text as the embedder on its own server; llama.cpp build b11963 (data/runtime/server.yaml:12-15,
  45-63). The game starts and stops llama-server itself (llm/runtime.py:1-37, 1188-1223).
- **Context.** Two slots of 16,384 tokens (`-np 2 -c 32768`; server.yaml:80, 84; llm/runtime.py:225-227). The
  startup check demands that one slot hold the largest prompt ceiling plus twice the largest answer
  (`needed_context`, runtime.py:173-185): ceil(36,500 / 4) + 2 * 3,600 = **16,325 of 16,384** (ceiling:
  data/measured/prompt_ceilings.yaml:16, the townsperson's; answer: data/measured/answers.yaml:6, creation's
  3,600). There are 59 tokens of slack in that check. A call asking `max_tokens` above 3,600 fails the suite
  (tools/sim/server_522_test.py:143-166) and would then fail startup. An act ruling uses under 3,000 tokens of its
  slot (about 1,550 in, 700 cap, the draft resent on a retry), so context is not what limits a ruling prompt; time
  is.
- **Slots by task.** `interpret_action` alone on slot 0, every other task on slot 1 (server.yaml:81-83;
  llm/llama.py:360-379). The reader's 10 KB system message stays cached from turn to turn: 76% of its prompt reused
  on the owner's card, p10 to p90 0.58 to 0.83 on a 4090 `[measured: turn split; phase2 pod section 5]`. Slot 1 is
  shared, so its tasks reuse almost nothing: `act_ruling` 0.0%, `audit_*` 0.0%, `npc_conversation` 0.0 to 4%,
  `narrate` 20.7% `[other branch]` `[measured: turn split]`. A new task defaults to slot 1 (`other_slot`).
- **RAM prompt cache** off (`cache_ram_mib: 0`, server.yaml:88, the owner's choice of 7 Nov after five shapes were
  measured).
- **A third slot was measured** `[other branch]`: a dedicated 16,384-token slot for `npc_conversation` reused 55.8%
  of speech prompt tokens and cut the median speech request from 6.97 to 5.27 s, for 896 MiB more resident memory
  (10,251 -> 11,147 MiB on a 16 GB card). Not on main. Not measured on a 12 GB card.
- **Draft model.** `--spec-type draft-mtp`, 3 tokens ahead (runtime.py:235-237; server.yaml:103). The data file's
  comment says "75% accepted, writing 1.55 times as fast"; the December measure found 43.8% accepted over a whole
  recording, 23.5% to 93.3% by task `[other branch]`.
- **Grammar, always.** The request carries `grammar` built from the contract's JSON schema by llm/gbnf.py, never
  `response_format` (llm/llama.py:126-127; gbnf.py:1-4). A plain-text path exists for four narration tasks and
  ships off (llm/plain.py; prose.yaml:17). The converter emits **required properties first, then optional ones, each
  in schema order** (llm/gbnf.py:524-567, lines 541-544). A string `pattern` is refused (gbnf.py:11-13); `$ref`,
  `anyOf`, `enum`, bounds and `maxLength` are supported. Grammars are cached per schema fingerprint, 256 entries
  (llama.py:90-112).
- **Thinking.** `chat_template_kwargs.enable_thinking` is sent on every request, False unless the task is in
  `DND_THINK_TASKS` (llama.py:72-74, 129). A thinking task gets `THINK_ROOM` (8,192) more tokens (config.py:39;
  backend.py:154-159). See 4.5: under the grammar the model does not think. Latent fault: `think_room` sizes the
  room against `config.NUM_CTX` 32,768 (config.py:44; backend.py:158), the whole server's context, where one slot
  holds 16,384.
- **Sampling.** Every sampler is sent, the base under the task's own values (llm/sampling.py:43-45;
  data/rules/sampling.yaml:10-24). `DND_TEMP_ADD` 0.15 and `DND_REPEAT_ADD` 0.1 are defaults in config.py:55-56 and
  apply to any base temperature of 0.5 or more and any tuned repeat penalty (sampling.py:21-31): the narrator is
  really sent temperature 1.05 and repeat penalty 1.25 `[golden]`, not the 0.9 and 1.15 its site and table name.
  Cold judgment calls (0.1 to 0.4) are untouched. An untuned task's retries may warm to 1.2 (sampling.py:65).
- **Seeds.** Each live try is sent a seed hashed from the campaign seed, the count of inputs, the task, the call's
  place among that task's calls this input, and the try (gateway.py:82-90). The seed is never in the recorded
  request's fingerprint (sampling.py:41). It narrows run to run noise on one card and does not end it.
- **No token probabilities with the draft decoder.** With `n_probs=5` the pinned build returned no alternatives at
  any of 67 kind decisions a run: the speculative-verification path omits them `[other branch]`. A confidence
  measure from the target model's logits was built on that branch only (c311).
- **Worker.** A foreground call is sent at once and cancels a background call in flight (llm/worker.py:81-110); a
  background call waits for 2 s of idle (server.yaml:109) and is resent unseen above the recorder. In a recording
  session (`streams.STRICT`) nothing is preempted (worker.py:28-29, 74-79).
- **Timeouts.** `REQUEST_TIMEOUT` 120 s outside a turn (config.py:66); the hang guard on a slow machine is 1,800 s
  (server.yaml:105). A dead server is restarted once; the call that found it gone is one failed try
  (runtime.py:1009-1031, 1045-1064).

---

## 4. What Gemma 4 12B has been measured to do

### 4.1 Reading the typed line (`interpret_action`)

| Measure | Result | Source |
|---|---|---|
| The reading corpus, live, with the engine's repairs (252 cases, owner's card, one run) | 216 of 252 right (86%). The repairs changed the model's reading about 120 times in 252 lines. **Kind `other`: 14 of 20** (13 of 20 in the gate's table). 21 of the 36 wrong were one line read as two steps | docs/measure/2026-11-17_reading_baseline.md; docs/measure/2026-11-17_live_gate.md |
| Real reader lines, name-scrubbed, graded against a blind key (63 lines, 31 of them five words or longer), main with no adapter | **35 of 63 (56%); 11 of 31 long lines (35%)**; 36 of 63 on the key amended with the owner's later rulings | `[other branch]` |
| Same set, trained reader P (same ActionPlan contract) | 45 of 63; 18 of 31 long; all 63 completed as valid JSON | `[other branch]` |
| Same set, research reader T2 (a fuller contract) | 47 to 48 of 63 blind; 53 of 63 amended | `[other branch]` |
| Harm to the player on replayed reads (648 reads, AI judges) | game's reader A 168 harmed; best trained reader 178; best untrained readers 191 and 205. Of one reader's 191 harms, 57 began at a detail the format has no field for | docs/design/72_engine_plan/CORRECT_INPUT_TEST.md section 1 |
| A LoRA from 64 reviewed examples, 40 held-out lines | whole reading exactly right 0 -> 27 of 40; kept to what the scene held and copied the player's words exactly 0 -> 40 of 40; **full result for the player 2 -> 3 of 40**; "16 correct readings that the engine had no way to carry" | docs/measure/66_goal_scores/report.md section 6 |
| Token-margin confidence as a filter (P reader) | when the gap between the two best legal kinds was under 0.50, 6 of 11 kinds were wrong; at or above it, 5 of 48 kinds and 11 of 48 meanings were wrong | `[other branch]` |
| Truncated or looping readings | 4 of 2,481 hit the ceiling, each a phrase repeated in `summary`; two truncated JSON readings in a row lost a booking question in a later trial | docs/design/32_code_audit/tables/logs_fields.md; docs/measure/gm_stage2_c154/report.md |

Reading: this model reads the common kinds well and the open kind worst. An UNINTENDED INPUT is by definition the
class it reads worst, and long lines (the usual shape of one) are read right about a third of the time by the blind
key.

### 4.2 Ruling on an improvised act (`act_ruling`)

All from docs/measure/2026-11-12_phase2_pod.md (4090 and A6000 pods), corpus data/replay/ruling_cases*.yaml:

| Step | First set (50) | Complex (28) | Acts on things and situations (21) | Valid answers |
|---|---|---|---|---|
| Free contract (f604) | 28 of 30 answered; 20 with no ruling | 17 of 18; 10 with no ruling | 19 of 19 on sense, 5 with wrong changes, 2 with no ruling | **67 of 179**; in two nights of play 30 of 75, so about one act in four found no ruling |
| Per-scene grammar (f606), first cut | 42 of 50, 7 false rejections | 20 of 28, 7 false rejections | 10 of 21, 11 false rejections | all valid; the engine refused correct rulings because `requires` could only name capabilities |
| Grammar with checks allowed in `requires` | 47 of 50 | 26 of 28 | 21 of 21 on sense, 2 with wrong changes | 198 of 198, none cut off |
| f613 (as it ships in shape), two passes | 47 of 50 both | 27 of 28 both | 21 of 21 on sense; wrong changes 2, then 1 | 198 of 198; median 187 and 182 tokens |

- Failures of the free contract, by attempt: cut off at 700 tokens inside a loop in the free `fail` field (77),
  a change word not in the list such as "cleared" (28), a no with no `answer` (32), a target named in words (about
  17). Every one was closed by the grammar, none by the prompt (section 6 of that doc).
- What stays wrong after tuning is the same case in every pass, so it is the model's settled reading and not noise:
  the guild hall jump read as a climb (accepted), declaring oneself king (a plain yes or a cost that makes a crowd),
  the dragon's hoard, the dark tunnel without darkvision (a no where the owner rules a perception check), the
  granary's stallholder never made safe.
- `beyond` (a difficulty past hard, meant to let the engine turn an impossible feat into a no) was used in 0 of 198
  rulings.
- `works` bounds a claim when the model's sense is right ("heard by the gathered crowd") and describes the
  impossible thing done when it is wrong ("digs a tunnel under the guild hall, emerging inside the vault"). It is
  often written in the third person though the prompt asks for the second.
- The ruling does not judge the player's stated method. Offered a removable road condition, all 8 fresh rulings
  answered with relief at "strength, hard", whatever the method (docs/measure/62_trial/r1c-live.md). In the refusal
  probe it granted relief to "stuff my pack under his head so hes comfy" (paid 163 coins) and to "the beam is lifted
  and the merchant is free", supplying a method the player had not stated; it refused only lines whose own words
  rule themselves out (blowing, a spell not held, tickling) (docs/measure/62_trial/r1d-probe.md).
- Speed: p50 2.8 s, longest 9.3 s on a 4090 (phase2 pod section 1); 48.3 tokens a second on an RTX 2000 Ada
  `[other branch]`.

### 4.3 Narrow yes or no questions

- Outside the game (one sentence of scene, the character's means, the player's words; quote the acting words, then
  yes or no): the game's 12B got 2% false relief and 2% false refusal on 96 agreed lines, the same answer on all
  five samples of every line, 0.72 s a call on a 5090. Small models were far worse (Qwen 3.5 4B 7% and 20%; Granite
  3B 19% and 12%; Gemma E2B and E4B lost a quarter to half their answers to thinking). The 12B at the strict prompt
  beat itself at the terse prompt (2% against 7% false relief) (docs/measure/62_trial/bench/report.md, score.md).
- The same check through the game's own gateway and server: 4 wrong of 96 agreed lines (bar met at its limit), and
  **8 wrong of 12 lines of unqualified help** ("I'll fetch your goat" no; "I help the sick traveler" yes). The two
  rules of the prompt pulled against each other; the run was stopped by the rule written before it
  (docs/measure/62_trial/relief-l0.md). The check ships wired to the road stop only
  (engine/road_relief.py; engine/act.py:784-791).
- Lesson recorded there: a bench outside the game's request path overstated the result; measure through the
  gateway.

### 4.4 Generating typed parts and proposing structured changes

- `situation_parts` (a situation's typed parts, 30 cases): 6.07 parts accepted by the engine per proposal, every
  answer finished, 22.0 s at the median in the file's card seconds (the 3060 estimate was the priced card then: my
  reading, the file does not name the card), with thinking off (data/measured/situation_thinking.yaml).
- Act changes: right on sense, with the wrong changes in 1 to 2 of 21 act cases (4.2).
- Doc 65's reading of the record for "proposing structured changes the engine validates": against, here (R1c, R1d)
  and outside at every size; for "choosing among offers": the best reader in every comparison, failing when the
  right thing is not offered (docs/design/65_infrastructure_research.md:497-503).
- An earlier reader was handed every place in the world (190), everyone met, every ware: 5,400 tokens a turn, "a
  long list for a small model to pick one id out of"; the cut by meaning replaced it (engine/candidates.py:1-6, as
  quoted in docs/measure/65_reader_bench/survey.md section 3.3). No measurement stands beside that comment. The
  bench planned to test it (docs/measure/65_reader_bench/plan.md) has no result file in this checkout.

### 4.5 Thinking

| When | What | Result | Source |
|---|---|---|---|
| 2026-11-05, 5090 | the reader with thinking on | a usable answer 12 times in 40; 88 of 170 hand-checked lines right against 159 with it off | GOALS.md:208 |
| 2026-11-07 and 08 | `situation_parts` with a thinking budget of 1,024, 2,048, uncapped | the data file: preferred share 0.29, 0.36 and 0.40 (bar 0.60); fewer parts accepted (4.4, 3.8, 4.9 against 6.07); p50 54 s, 86 s and 185 s against 22 s in the file's card seconds. GOALS.md:208 gives the re-test's counts: 14 of 58, 11 of 58 and 21 of 60 reads preferred thinking, and 198 s at p90 uncapped | data/measured/situation_thinking.yaml; GOALS.md:208 |
| 2026-11-13, 4090 | `act_ruling` with `DND_THINK_TASKS=act_ruling`, 8,192 room | **the server sent back no thinking at all**: "the game's grammar holds from the first token, so the model writes the JSON at once". The pass was a second sample of the same call | docs/measure/2026-11-12_phase2_pod.md section 8 |
| 2026-11-18, owner's card | townsfolk speech, thinking on and no JSON | median reply 1,715 tokens and 24 s, the slow tenth over 69 s, 8 of 96 empty; about 54 s on the 3060. "With the JSON grammar on, the model does not think at all" | docs/measure/2026-11-18_model_settings_trial.md section 4 |
| 2026-12-12, RTX 2000 Ada | a 250-token thought before the reader's raw ActionPlan grammar | zero reasoning tokens, a JSON answer, stop; the trial ended there | `[other branch]` row 9 |

Owner's decision: thinking off for every task, the per-task switch kept as a measuring tool (GOALS.md:208).
For a designer: deliberate reasoning before a decision is only available as (a) a free-text field made required and
placed first in the schema, since required fields are emitted first in schema order, or (b) a separate call. Today
the act ruling's required fields are `sense` and `works` for a yes or cost, and `sense`, `answer`, `requires` for a
no (engine/act.py:229-232), so the verdict is the first thing written and `why` comes after it.

### 4.6 Valid constrained JSON

- With the grammar: 198 of 198 act rulings (4.2); 63 of 63 reader answers completed on Q4_K_M with the P adapter;
  on Google's QAT Q4_0 file 61 and 59 of 63 `[other branch]`.
- Night first-try acceptance before Bundle D: `npc_conversation` 0.952 of 583, `hire_chat` 0.978, `exchange` 0.898,
  `dialogue_frame` 0.861, `overheard` 1.0 (data/measured/bundle_d_baseline.yaml `tasks`).
- The known runaway: about 1 townsperson reply in 100 never ends, running to 2,048 tokens inside the last free
  field (docs/measure/2026-11-18_model_settings_trial.md, "The answer in short" item 4). The act ruling's loops were
  the same shape (a free field with no bound). Bounded strings and enums are what stopped them.
- Why `grammar` and not `response_format`: the Gemma 4 chat parser wrote a json fence into every answer, six tokens
  a call and 7 of 45 answers lost (llm/gbnf.py:1-4).

### 4.7 A tool-calling loop

Not tried. The owner named "a bounded tool-calling loop for lines whose steps depend on each other, its prototype
measure left for later" and then said "Let's leave it out for now" (GOALS.md:162; docs/design/39_one_reader.md:83-90).
Doc 65's table records "Here: none. Outside: smaller models are poor at tool use", and prices a loop of five at
about 15 s on a 3060 (docs/design/65_infrastructure_research.md:500-503).

### 4.8 Other models, quantisations and builds

- Six models on the game's server (2026-11-18): none replaces Gemma for the game. Qwen 3.5 9B misread two lines that
  cost the player in a played script, its narrator lost a blind read 10 to 23, and a second resident model does not
  fit a 12 GB card (docs/measure/2026-11-18_gemma_qwen_played.md; 2026-11-18_gemma_qwen_side_by_side.md;
  2026-11-18_model_settings_trial.md).
- The finding of that trial that bears on any new prompt: **a short block of true facts placed just before the typed
  line** cut replies that contradict the game from 29% to 17% and from 43% to 11% on two sets of eight requests.
  Sampling changes did nothing. An automatic version (facts last) moved contradiction votes from 42 to 35 of 144 with
  11 new ones appearing, verdict "needs more data" `[other branch]`.
- Q6_K: slower by 14%, 2.7 GiB more memory, reading no better. Google's QAT Q4_0: faster by 29% and much worse at
  reading (45 -> 33 of 63 with P). llama.cpp b13171: no gain, slightly worse reading on cold starts. All dropped
  `[other branch]`.

### 4.9 Speed by card

| Card | What | Figure | Source |
|---|---|---|---|
| RTX 4070 Ti Super (owner's, priced on) | whole turns, 42-line script | median 6.3 to 6.7 s, p95 14.1 to 15.6 s, longest 27.4 s, none over 60 | card_profile.yaml:17-20; turn split; live gate |
| same | per call | reader about 1.0 s; narrator about 3.1 s; townsperson about 4.0 s; frame about 1.8 s (totals divided by calls) | turn split, "Calls" table |
| same | improvised attempts | median 8.8 s, p95 13.2 s | r1c-live.md:87-88 |
| RTX 2000 Ada 16 GB | the stub_short recording's 101 requests replayed | 10.1 s at the median for one original input; 39.8 answer tokens a second overall | `[other branch]` |
| RTX 3060 12 GB | never measured | estimate 756.8 and 31.7 tokens a second, scaled from an A4000; turns "roughly 17 s at the median and 43 s at p95" scaled from the owner's card | turn split |

---

## 5. Adapters (LoRA)

- **The path exists.** `--lora <file>` per adapter at server start (llm/runtime.py:243-244; `Runtime(adapters=...)`
  at 660-662; the machine's `lora` map at 950-951). Per request the body lists every adapter with scale 1.0 for the
  chosen `voice` and 0.0 for the rest (llm/llama.py:135-140); a voice with no adapter loaded is refused as invalid.
  `voice` is a field of `ChatRequest` (llm/backend.py:74) and is inside the recorded request's fingerprint
  (backend.py:192).
- **It is off.** `generate()` never passes a voice (llm/gateway.py:283). Only tools pass `adapters=`
  (tools/runtime_cli.py:133; tools/lora_eval.py:157). data/runtime/server.yaml names no adapter. No `lora/`,
  `models/` or `runtime/` folder and no GGUF file is in this checkout.
- **Two pipelines.**
  - Claude's (tools/LORA.md, tools/lora_dataset.py, lora_train.py, lora_eval.py, data/tools/lora.yaml): night call
    logs become SFT rows and rejected-against-accepted pairs for 7 tasks, trained against one-line system prompts so
    the long rules can be dropped at play time. No run is on record; of 60,364 logged calls 760 carried a prompt
    version usable under its own rule (docs/design/67_engine_proposal_revised/A_claude_training_work.md sections 1
    and 3; I did not open the three scripts myself).
  - Codex's (tools/reader_train.py, reader_eval.py, reader_run.py; llm/outcome_reader.py): a reader adapter trained
    from reviewed cases, each target checked token by token against the runtime grammar (reader_train.py:141-156).
    It was run: 64 examples, 94 s of training, about 47 cents (docs/measure/66_goal_scores/report.md section 6);
    the fitted P and T2 adapters were measured again on 2026-12-12 `[other branch]`.
- **What adapters cost at run time** `[other branch]`: with P applied the reader wrote at 49.9 tokens a second
  against 64.0, reused 59.1% of its prompt against 70.5%, and the draft's guesses were accepted 63.5% against 93.3%.
- **Owner's rulings.** A trained reader "once the corpus has grown" (GOALS.md:162). Adapters are off in group
  scenes until a third-person set is trained (GOALS.md:195). No hosted model, ever (GOALS.md:195, 220).
- **Lessons on record.** An adapter learns the prompt and the answer format it was trained on, so both must be
  frozen first (tools/LORA.md:13-21). Training cannot supply an option the engine does not offer
  (A_claude_training_work.md section 5, quoting the Codex review). Training comes after the structure
  (docs/measure/66_goal_scores/report.md section 7).

---

## 6. State this area writes

| Store | Written by | Read by | Survives save and load | Cap | Binds a later action? |
|---|---|---|---|---|---|
| The save's `act_rulings` row: kept rulings per character, a no among them, with what each read | engine/act.py:434-448 `keep` (storage/campaign.py:623-628) | `kept`, act.py:405-420: the same act (words key), same place, same means, same time of day, same loose things and target states is ruled the same with **no model call** | yes | 64 per character, 60 game days unused (data/rules/act.yaml:8-10) | yes for the identical act only: the ruling, its changes and its no are reused. A reworded act is asked afresh |
| The save's `act_pending` row: acts waiting for a ruling | engine/act.py:977-1002 `wait` | `take_up` before the next line (act.py:1008; scenes/world.py:748-759) | yes | 3 per character, 3 tries, lapses after 12 game hours or on leaving the place (act.yaml:105-110) | it holds the act's words until ruled; then `decide` runs as for a fresh act |
| The save's deferred queue (optional calls put off) | scenes/world.py:2722-2729 | `run_deferred` in a later tail (2731-2753) | yes | dropped after 3 story inputs (budget.yaml:22) | no |
| The turn's budget (registers on the actor) | engine/budget.py:193-214 | `allow`, `charge`, `deadline`; the turn log reads `last()` | no | one per input | within the turn only: refuses, defers or cuts calls |
| An operation's served answers (`asked._Serving`) | engine/asked.py:129-161 | the re-run of the same operation | no | 48 calls an operation | within the operation only |
| `Operation.relief` verdicts | engine/road_relief.py:110-135 | the same attempt | no | per operation | no |
| logs/llm_calls.jsonl (one row a try) | llm/gateway.py:584-619 | tools (latency, lora_dataset), `#report` | a log, not the save | 5 MB then the last 300 rows, **but `KEEP_FULL_LOGS` defaults on**, so no trim while playtesting (config.py:73-76; gateway.py:528-533) | no |
| logs/audit/ session files | llm/audit.py | a person | a log | 8 sessions, 200 MB each (data/rules/audit_log.yaml:7-8) | no |
| recordings/<name>/ (start.db, inputs, calls, turns) | engine/recording.py (the recorder layer, 342-388) | tools/rerun.py | files | 5 recordings (config.py:87) | no; it is what a replay is held to |
| Session counters `TALLY`, `OUTCOMES` (500), `FALLBACKS` (200), `CHECKED` | llm/gateway.py:73-76 | turn log, live checks | no | as listed | no |
| The embedder's vector cache | llm/embed.py:20-23, 85-94 | embed callers | no | 2,000 vectors | no |
| The server's KV cache and slot checkpoints | llama-server | itself | no | 32 checkpoints a slot (server.yaml:93) | no |
| run/server.json, server.pid, game.lock | llm/runtime.py:731-742, 443-480 | tools that attach | no | n/a | no |
| data/measured/* | tools only (CLAUDE.md "Don't") | budget, runtime, the gate | files in git | n/a | prices and context size |

The model itself keeps nothing between calls. Whatever a later call "remembers" is what the prompt builder put in
the request.

---

## 7. HONOR gaps seen from this area

| # | Gap | Evidence | How I know | Severity |
|---|---|---|---|---|
| H1 | An improvised act stands only if five required calls in a row succeed; three of them fail the act in ways the player reads as the game not understanding. Reader fails: line not taken. Audit fails or cannot be made: the world asks the player to reword, and the act, read rightly, is not done. Ruling fails: the act waits, and after three tries "comes to nothing" | scenes/world.py:2777-2780; engine/intent_audit.py:247-248, 402-408; scenes/audit_actions.py:206-213; engine/act.py:800-803, 1056-1072; docs/design/32_code_audit/tables/task_failures.md rows 1-3, 30 | code and the audit's fault-injection table | high |
| H2 | The reader does worst on exactly this class: kind `other` 13 to 14 of 20 live; real long lines 11 of 31 right by a blind key | docs/measure/2026-11-17_reading_baseline.md; 2026-11-17_live_gate.md; `[other branch]` | measured | high |
| H3 | The ruling can only write what the engine has words for: 30 change words on coded targets, 10 part states, two needs. Anything else an act would lastingly do is free text for the narrator (`works`), so it is told and not committed | engine/act.py:82, 94, 166-258; llm/contracts.py:1961-2004; data/rules/changes.yaml (30 changes); data/rules/features.yaml `becomes` (10 states); the request printed from stub_short input 27 | code, data and golden | high |
| H4 | The ruling does not test the stated method: it completes the player's words into a method and grants (the pillow, the bare declaration), and never uses `beyond` (0 of 198) | docs/measure/62_trial/r1c-live.md, r1d-probe.md; docs/measure/2026-11-12_phase2_pod.md section 9 | measured | high |
| H5 | When its sense is wrong, `works` describes the impossible thing done, and that sentence is what the narrator is told | phase2 pod section 8 | measured | medium |
| H6 | No reasoning before the verdict: under the grammar the model cannot think, and `sense` is the first field written | llm/gbnf.py:541-544; engine/act.py:229-232; phase2 pod section 8; model settings trial section 4; `[other branch]` row 9 | code and three measurements | medium |
| H7 | A narrow checker that would catch H4 measured 8 wrong of 12 on plain offers of help when asked through the game, and is wired only to road needs | docs/measure/62_trial/relief-l0.md; engine/act.py:784-791 | measured and code | medium |
| H8 | On a real minimum card the arithmetic underprices every call by about 2.5 to 3 times, and an improvised act has the longest required chain, so it is the turn most likely to have a call cut by the deadline (the understanding cut: line not taken; the passage cut: a stand-in) | GOALS.md:160; data/tools/cards.yaml:16; engine/budget.py:184-186 | owner's decision and code | medium |
| H9 | A compare that says no costs one or two more reader calls and can end in an ask-back; the audit runs on every improvised act | engine/intent_audit.py:360-401 | code | low to medium |

## 8. REMEMBER gaps seen from this area

| # | Gap | Evidence | How I know | Severity |
|---|---|---|---|---|
| R1 | The model layer has no memory. Later calls are bound by an earlier improvised act only through what each prompt builder re-tells. The act ruling's request carries one passage of history (`recent_narration[-1]`) and the current TARGETS lines | engine/act.py:83-97 | code | high |
| R2 | The only durable record of a model's judgment is the kept ruling, and it binds only the identical act (same words key, place, means, time of day, target states). It does not bind a different later act that ought to meet the earlier one's result | engine/act.py:330-343, 398-420, 434-448 | code | high |
| R3 | The grammar's closed vocabulary bounds what can be remembered as state (H3 seen from the other side) | as H3 | code | high |
| R4 | Context for re-telling is finite and nearly spent by the startup check's own arithmetic for the largest prompt (16,325 of 16,384); every extra 1,000 tokens of re-told state in a slot 1 prompt costs about 1.3 s on the 3060 estimate and is read whole each time (0% reuse for `act_ruling`) | llm/runtime.py:173-185; data/measured/prompt_ceilings.yaml:16; answers.yaml:6; `[other branch]` reuse rows | code and measured | medium |
| R5 | A ruling is "judged on that player's own card" and the same seed writes differently on another card, so two players' machines can rule the same act differently; only the saved kept ruling makes it one ruling | GOALS.md:195, 203 (seeds); engine/act.py kept rulings are per character | owner's decisions and code | medium |
| R6 | `llm.gateway._SEEN` (the per-input call counter behind the seeds) lives on the module: right while inputs take turns, wrong with two in flight | llm/gateway.py:78-79, 110-120; docs/design/45_multiplayer_revised.md rule 5 (lines 238-247) | code and doc 45 | low |

---

## 9. Prior attempts in this area

| What was tried | Where | Outcome | Switch, as shipped | Lesson |
|---|---|---|---|---|
| One act ruling with its changes in one call, free contract | f594 to f604; phase2 pod sections 1 and 6 | 67 of 179 valid; one act in four unruled in play | superseded | free text and open vocabularies loop and invent; fix the grammar, not the prompt |
| The act ruling's grammar made per scene | f606; engine/act.py:166-258 | 198 of 198 valid in every later pass | always on | a call-time grammar of codes and closed lists is the proven mechanism for structured judgment on this model |
| `because` required, `beyond`, one change a person per group | f613 | wrestle case fixed; `beyond` never used | on (act.yaml `beyond`, `one_a_person`) | the model does not volunteer "impossible"; a fallback level it must choose is not chosen |
| Thinking for judgment calls | f533, f534; tools/think_ab.py | worse reading; no thinking under the grammar; far too slow without it | off (config.py:4; `DND_THINK_TASKS` unset) | reason inside the schema or in a separate call |
| Thinking for `situation_parts` | f545; data/measured/situation_thinking.yaml | below the 60% bar in all three arms, fewer parts kept, 2.5 to 8 times the time | off | same |
| A second resident model (Qwen 3.5 9B, Nemo, fine-tunes) | 2026-11-18 trials | none better for the game; two models do not fit 12 GB | not built | one base model |
| Sampling arms (DRY, XTC, min_p, warmer) | f587; docs/measure/prose_a1; model settings trial section 1 | no arm kept | arms exist in sampling.yaml:29-34, used only with `DND_SAMPLING_ARM` | sampling is not the lever; facts near the line are |
| Decide then speak (a judgment call before a person speaks) | docs:design/28 A6; reply.yaml | owner preferred the new speech in 6 of 18 pairs (bar 60%) | `decide_then_speak: false`; closed by the owner (GOALS.md:164) | a second model call per reply did not earn its time |
| Prose as plain text (no grammar for the narrator) | f793; llm/plain.py; doc 36 | built; the off-and-on measure and blind read not done | `plain_text: []` | the only path today for an answer without a grammar |
| RAM prompt cache | f537 | 2 GiB reused no more than none and spent 74 s of 40 turns copying | `cache_ram_mib: 0` | slots by task beat a RAM cache |
| The reader alone on slot 0 | f536 | 76% of its prompt reused, calls never pushed off it | on | a stable system message on its own slot is nearly free to re-read |
| A third slot for speech | c310 `[other branch]` | 55.8% reuse, 1.7 s faster, +896 MiB | not on main | a dedicated slot buys cache for one more stable prompt, at memory the 12 GB card may not have |
| The relief check (narrow yes or no with a quote) | c210; engine/road_relief.py | 2% and 2% offline; 8 of 12 plain-help lines wrong in the game | on, for road needs with a condition only | measure through the gateway; one prompt holding two rules that collide fails on the lines between them |
| Feats of the body (two reading calls) | f623 to f627; engine/body.py:247, 255 | the reading did not meet its gate | built and called by nothing (GOALS.md:183; budget.yaml:113-114 as tool tasks) | a reading that misses its bar is left unwired, its code kept |
| A trained reader | c192, c193; tools/reader_train.py | reading up, player's result 2 -> 3 of 40; harm not reduced | adapters off | the engine's fields, not the reader, were the limit |
| Streaming narration | c309 `[other branch]` | first visible word no earlier | dropped | the wait is the calls before the narrator |
| Token-margin confidence | c311 `[other branch]` | useful to pick cases for a person to read; the pinned build returns no alternatives through the draft decoder | not on main | no confidence signal is available at run time today |
| Codex's trial readers and checkers (about 50 `audit_compare`, `canon_check` and `interpret_action` sites) | config.py:2-26 flags; docs/design/70_engine_map/S10_model_calls.md section 1b | most behind flags that ship off; doc 61's contract failed live 0 of 109 (00_start_here.md row 61) | all `DND_*` flags off | many narrow extra calls were built and none was promoted |

---

## 10. Hard constraints a new design must respect

1. **60 seconds of model time for the longest turn on the minimum cards** (RTX 3060 12 GB through CUDA, RX 7600 XT
   16 GB through Vulkan): the long-term target stands (GOALS.md:229, 234), "comfortably under 60 s (about 45 s)" at
   p95 (GOALS.md:207). For now the budget is priced on the owner's card and "the 3060 estimates shouldn't dictate
   gameplay" (GOALS.md:160). A design should state its cost on both.
2. **The model runs on the player's own machine. No hosted model, ever** (GOALS.md:195, 220). With several players,
   each player's card serves that player's calls and a ruling is judged on the acting player's card (GOALS.md:195,
   228).
3. **One base model on a 12 GB card.** Measured resident memory of the whole stack is about 10.25 GiB on a 16 GB
   card `[other branch]`; a second resident model does not fit.
4. **One slot holds 16,384 tokens, and the check has 59 tokens to spare.** No call may ask more than 3,600 answer
   tokens without raising data/measured/answers.yaml and failing `runtime_problems` (llm/runtime.py:98-101).
5. **A new model call goes before its transaction, never inside** (CLAUDE.md; tools/sim/prepared_470_test.py:29-35:
   the 17 tasks still allowed inside, a list that only shrinks; docs/design/45_multiplayer_revised.md:312-316).
6. **Replay.** A replay serves each recorded answer to the call the game makes in its place; a call for another
   contract or other words parts the replay (tools/rerun.py:1-21). The three kept recordings contain three improvised
   acts (stub_short inputs 27, 33, 34), so any change to the reader's, the audit's, the ruling's or the narrator's
   request on that path, or to the order of calls, moves golden rows. Goldens are never re-recorded to make a test
   pass (CLAUDE.md); a change ships behind a switch that is off, or goes through the `rebless` skill with every
   moved row explained. Precedent for a versioned contract: `act.RULING_PROTOCOL`, stored in a recording's meta and
   restored on replay (engine/act.py:25; engine/recording.py:245-246; tools/rerun.py:56-70).
7. **Inside a restartable operation a call must ask the same bytes on the re-run**, or the operation stops as a
   fault (`Drift`, engine/asked.py:134-139). Build the request only from state the rollback restores
   (engine/road_relief.py:4-7 says how the relief check does it).
8. **The engine decides; the model names, describes and speaks. What the model writes is checked before the player
   sees it** (GOALS.md:116-117). A model's answer may propose; only the engine commits.
9. **No thinking** (GOALS.md:208), and none is possible under the grammar anyway.
10. **Sampling stays as it is** (GOALS.md:273), in data, in the data hash (data/rules/sampling.yaml).
11. **Every measured change ships behind a key in data with a control, its keep bar written before it is measured**
    (GOALS.md:161). Live measures go through the game's own gateway and server.
12. **No rule added to a narrator prompt where engine infrastructure would do; no prompt line for one situation**
    (GOALS.md:111-115; CLAUDE.md "Don't").
13. **Doc 45 section 2 for anything a new call stores**: the brief says whose each thing is; the id is taken and
    handed on (`engine/act.py` already takes `actor_id` throughout); a saved row names its character, as
    `act_rulings` and `act_pending` do; no new state on a module (`llm.gateway._SEEN` is the known debt).
14. **Adapters, if any, are off in group scenes until a third-person set exists** (GOALS.md:195).
15. **data/measured is written by tools only** (CLAUDE.md).

---

## 11. How a new model call must be added

### 11.1 The checklist, each item with what enforces it

1. **Call `generate(task, system, user, schema, ...)`** from game code with the task name as a string literal.
   The startup check finds task names by walking the source for `generate("...")` and `fresh("...")`
   (engine/data_check.py:172-200).
2. **A row in data/rules/budget.yaml `tasks`**: `need` (required, optional, tool), `answer_tokens`, and for an
   optional task `later` (deferred or dropped). Startup fails when the code calls a task the table lacks, or the
   table holds one nothing calls (data_check.py:283-295).
3. **A reason in data/rules/audit_log.yaml `tasks`** (data_check.py:308-310).
4. **Where the call runs.** One of:
   - before any operation, as the understanding does (scenes/world.py:2976-2978) and as the ask-back's clarify does
     (scenes/audit_actions.py:293-304);
   - inside a restartable operation (`asked_operation`, scenes/world.py:2334-2396) with the task named in
     budget.yaml `asked_outside`, or with `outside=True`: the gateway raises `NeedAnswer`, the operation stands
     down as if it never began, the call is made with no transaction open, and the operation runs again from its
     start with the dice put back (engine/asked.py:129-145; world.py:2379-2395). Every step of a typed line already
     runs this way (world.py:2441).
   - Never inside a plain operation: the ratchet test fails on a task asked inside a transaction that its list does
     not name (tools/sim/prepared_470_test.py), and that list may only shrink.
5. **A contract** (a pydantic class, or a class built for the call whose `model_json_schema` returns a scene-made
   schema, as `shape` does). Its schema must convert in llm/gbnf.py: no string `pattern`; startup checks every class
   in llm/contracts.py (data_check.py:476-493). Validators may read `validation_context`.
6. **`max_tokens` at most 3,600** (tools/sim/server_522_test.py:143-166; data/measured/answers.yaml).
7. **Optional: a sampling row** in data/rules/sampling.yaml (a verdict call sits at temperature 0.1, like
   `canon_check` and `relief_check`, lines 55-57); **a slot** in data/runtime/server.yaml `slot_of` (default slot 1).
8. **A stub answer** for the suite: `simlib.Stub.chat` routes by the schema's title to `a_<Title>`, else fills the
   schema with defaults (simlib.py:93-105).
9. **A site-level fallback**: every call can raise `LLMError` (model failure) or a `BudgetError` subclass (no
   refusal filed for those: llm/gateway.py:201-202, 218-242). The site decides what the player reads.
10. **Recording is automatic**: the recorder layer writes one row per call with the neutral request, its fingerprint,
    the task, the operation id, the need and the usage (engine/recording.py:342-388). The seed, the slot, the lane
    and the deadline are outside the fingerprint.
11. **A feature number, a test in tools/sim, the full suite, and if a golden moves, the rebless skill** (CLAUDE.md).

### 11.2 The most recent worked example

c210's relief check: a task row `relief_check: {need: required, answer_tokens: 60}` (budget.yaml:68) listed in
`asked_outside` (line 41); a sampling row at 0.1 (sampling.yaml:57); a fixed SYSTEM and a request built from the
game's state with no ids (engine/road_relief.py:16-32, 84-95); `generate("relief_check", SYSTEM, user, ReliefCheck,
temperature=0.1, retries=1, max_tokens=200)` (line 105); the engine accepts a yes only when the quote is a run of
the player's own words (110-114); the verdict is kept on the operation and never saved; called inside a plain
operation it raises `InsideTransaction` (122-124).

---

## 12. Seams: where a general mechanism would attach with the least rewriting

| Seam | Where | Why here, and what would change |
|---|---|---|
| The act ruling's per-scene contract | engine/act.py:166-258 `shape`; llm/contracts.py:1961-2004 | It is the one place where the model already proposes durable changes under a grammar built from the scene, with 198 of 198 valid answers. Widening what an unintended input can commit means widening this schema (new change variants, typed effects, a required first field for the stated method) and `request` (act.py:73-97). The answer is cached by `kept`, so `_to_refs`, `_from_refs` and `_named` (act.py:350-395) must learn any new field that names a target. Use `RULING_PROTOCOL` (act.py:25) so recordings keep their shape. Cost: the three golden improvised acts move unless the change is behind a switch |
| The TARGETS list and the two history lines of the ruling's request | engine/act.py:83-88 (T.lines(), `recent_narration[-1]`, `earlier_block`) | This is the only channel by which earlier improvised state reaches a later ruling. A general "what has been established here" block would be added here. Slot 1 has about 13,000 tokens of room in this call; the cost is read time (1.3 s per 1,000 tokens on the 3060 estimate, uncached) |
| The reuse rule's key | engine/act.py:330-343 `ruled_key`, 398-402 `_scene_key`, 405-420 `kept` | Kept rulings already persist per character with caps. A mechanism that makes a ruling bind later different acts would start from this row's shape (`read`: the refs and states the ruling read) |
| The narrow checker pattern | engine/road_relief.py:98-135; engine/act.py:784-791 | A cheap pre-ruling question (0.4 s on the owner's card) that can only withhold. It is wired to road needs; a general "does the line state a method" or "is this thing here" check would generalise `allowed` and its call site in `act()`. It measured badly on plain offers of help, so any reuse needs its own measure through the gateway |
| The audit's two calls on every `other` step | engine/intent_audit.py:247-248, 340-410; scenes/audit_actions.py:126-160 | About 2.2 s on the 3060 estimate and a failure mode of their own (H1, H9) on every improvised act. The act ruling reads the same words next. A design that folds the audit's question into the ruling, or exempts a lone `other` step, frees time and removes one way to lose the line. The flag list is data-free code in `risk_flags` |
| The reader's slot and its cached prefix | data/runtime/server.yaml:81-83; llm/llama.py:360-379 | A judgment call that shared a byte-identical system prefix with the reader, or had a slot of its own, would re-read almost nothing. A third slot is a server setting plus memory (896 MiB measured on 16 GB) |
| The budget table and `asked_outside` | data/rules/budget.yaml:31-42, 43-116 | A new call's need, size and placement are three lines of data; `asked_operation` then makes it safe inside any step with no new plumbing |
| Per-request adapters | llm/gateway.py:283 (add `voice=`), llm/llama.py:135-140, llm/runtime.py:243-244, 950-951 | A trained judge or reader would attach by passing a voice for one task. Nothing else in the request path changes. The recorded fingerprint includes the voice, so goldens of that task move |
| Model layers | llm/backend.py:403-419 `wrap` | Instrumentation or a measuring arm can wrap every call without patching a call site (the recorder, the night counter and the busy light do) |
| The reader swap for a measure | scenes/inference_trial.py; scenes/world.py:5236-5237 | A tool can replace the reader's primary call for one actor's exact line without editing the turn |
| Schema order as reasoning order | llm/gbnf.py:524-567 | Required fields are written first in schema order. Putting a required free-text field (the stated method quoted, what stands in the way) before the verdict is the only way to get reasoning before the decision under the grammar, with no extra call |

---

## 13. Where a document and the code disagree (trust the code)

| Document says | Code or data says |
|---|---|
| CLAUDE.md and 00_start_here.md section 1: the game is built for an RTX 3060 and a 60 s turn | the budget is priced on an RTX 4070 Ti Super (data/tools/cards.yaml:16; data/measured/card_profile.yaml:5). The 3060 numbers are an unmeasured estimate kept as a fallback (engine/budget.py:31) |
| GOALS.md:273 and sampling.yaml: the narrator at repeat penalty 1.15, its site at temperature 0.9 | as sent: temperature 1.05, repeat penalty 1.25 (config.py:55-56 defaults; llm/sampling.py:21-31; the goldens' request rows) |
| data/runtime/server.yaml:103: the draft is "75% accepted, writing 1.55 times as fast" | 43.8% accepted over a whole recording, 23.5% to 93.3% by task, on another card `[other branch]` |
| docs/design/70_engine_map/S10_model_calls.md line numbers (written for another HEAD) | moved: the reader call is scenes/world.py:5238 (S10: 4940), the narrator 4950 (4660), `on_other` 7339 (7029), `turn` 2899 (2645). engine/act.py:316 is unchanged. S10's counts of tasks (66; 38, 23, 5) and of `asked_outside` (34) still hold |
| docs/design/36_b3_plain_prose.md cites llm/llama.py:122 and scenes/world.py:426 and others | stale line numbers; the switch it describes is data/rules/prose.yaml:17, empty |
| tools/LORA.md "Order of attack": a small tuned model could replace the reader's call | a second resident model does not fit a 12 GB card (docs/measure/66_goal_scores/report.md section 7); the route is an adapter on the one base |
| 00_start_here.md section 4: docs/measure holds 332 files | 334 files in this checkout (`find docs/measure -type f`) |
| backend.py:154-159 `think_room` sizes against the context | it uses `config.NUM_CTX` 32,768, the whole server's, where a slot is 16,384 (server.yaml:84) |

---

## 14. Open questions this survey could not settle

1. What a real RTX 3060 does. Every 3060 figure here is scaled from another card.
2. What the server costs to compile and apply a grammar holding hundreds of enum codes (raised and left unsettled in
   docs/measure/65_reader_bench/survey.md section 5, item 1). The act ruling's grammar grows with the scene's targets.
3. Whether a required free-text field placed before `sense` improves the ruling's judgment of the stated method. It
   has never been measured; only thinking (which does nothing under the grammar) and a separate checker have.
4. Whether the reader bench of docs/measure/65_reader_bench was run. Only its plan and survey are in this checkout.
5. Whether per-request `lora` scales behave on the pinned build b11963 in the game itself. The December trials ran
   adapters on that build through their own runner `[other branch]`; main has only a fake-server test
   (A_claude_training_work.md section 2).
6. Whether a third slot fits a 12 GB card beside the embedder (measured only on 16 GB).
7. How much larger the act ruling's prompt is in a peopled town than in the goldens' empty wood (one target). No
   token count of `act_ruling` prompts from live play is in the repository's tables.
8. Whether the audit finding task-failures-3 (an act that only waits for its ruling paid as help done at a road
   stop) is fixed at this HEAD. I did not trace scenes/road_actions.py.

---

## 15. Not read

In scope and not opened, or opened only in part:

- llm/gbnf.py: read lines 1-80 and 520-567 and a grep for property order; the normaliser and the rest of the
  converter not read.
- llm/launch.py: docstring and function list only (the load screen, device ladder, slow-machine class).
- llm/audit.py (the readable call log), llm/contracts.py beyond lines 1955-2054 (the act ruling's classes).
- tools/latency.py and tools/turn_counts.py: docstrings and function lists only.
- tools/think_ab.py: lines 1-120 only.
- tools/lora_dataset.py, tools/lora_train.py, tools/lora_eval.py: not opened. What is said of them rests on
  tools/LORA.md, data/tools/lora.yaml and docs/design/67_engine_proposal_revised/A_claude_training_work.md, plus my
  own grep for `adapters=` and `voice=`.
- tools/reader_eval.py and tools/reader_run.py: first 30 lines each. llm/outcome_reader.py: first 40 lines.
- data/measured/bundle_e_fights.yaml: head only (fights are outside the improvised-act path).
- docs/measure: not opened: the blind pair sheets and keys (2026-11-17_blind_pairs*.md, 2026-11-18_blind_readers.md,
  2026-11-18_blind_reading_owner.md, 2026-11-24_blind_read_first_hour_lines.md), 2026-11-17_decide_then_speak.md,
  2026-11-18_gemma_qwen_pairs.md and _played_pairs.md, 2026-11-18_model_settings_trial_samples.md, prose_a1,
  prose_a2, prose_baseline, 65_engines_blind_read, owner_key_check. Read in part: 2026-11-18_model_settings_trial.md
  (lines 1-60 and 205-235), 2026-11-18_gemma_qwen_played.md and _side_by_side.md (first 30 to 40 lines each),
  66_goal_scores/report.md (lines 205-335), 65_reader_bench/plan.md (lines 1-140), gm_stage1_c153 and gm_stage2_c154
  reports (first 45 lines each), 62_trial (bench/report.md and score.md whole; relief-l0.md 1-80; r1c-live.md 1-92;
  r1d-probe.md 1-60; gate.md 1-60; the other files there not opened).
- docs/design: doc 36 lines 1-70; doc 39 lines 80-100; doc 45 section 2.1 (lines 96-335); doc 65 lines 480-510;
  docs 09, 26, 28, 64, 67, 70 (other than S10), 72 (other than CORRECT_INPUT_TEST.md) not opened.
- The branch origin/codex/gemma-tuning-trials: only its measurement document was read; its four code commits
  (c308 to c311) and tools/gemma_trials were not.
- scenes/world.py: read only the turn (2899-3088), understood (2770-2788), understand's head (3659-3728),
  execute_deed (2403-2477), asked_operation (2334-2396), new_input (1767-1826), the waiting-act and birth helpers
  (744-793), the deferred queue (2722-2768), interpret (5103-5302), the narrator (4895-4979) and on_other
  (7335-7371). The intercept table, the per-kind handlers and the tail's ticks were not traced, so the calls they can
  make are listed in 1.2 row 9 by name only.
- engine/act.py: read 1-465, 760-820, 977-1075; `validate`, `decide`, `resolve` and `apply` (what the engine does
  with a ruling) not read, being another reader's area.
- The reading corpora themselves (data/replay/interp_cases.yaml, ruling_cases*.yaml) were not opened.
