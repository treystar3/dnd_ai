# model.fc: fact check of the model survey report

Checked `docs/design/80_what_an_act_leaves/survey/S_model.md` against `/home/user/dnd_ai` at `51223b4`, 2026-12-22.
Read-only on the repository: nothing tracked was edited, nothing was committed. One slip, told in section 5: I removed two
untracked sqlite sidecar files beside a kept recording, taking them for my own; they were another session's.
Probes ran one file at a time with `MERAVIA_NO_SERVER=1` and, where a campaign was made, `MERAVIA_SAVES` and `MERAVIA_LOGS`
in scratch (`session-scratch/survey/model_fc_work/`). In every probe the stand-in supplies the
model's answers and the engine is real: a probe shows what the engine does with a given reading or ruling, never what the
live model would write. No model was run.

## 0. Verdict in short

- 14 load-bearing claims: 11 confirmed, 3 partly (claims 2, 4, 14), 0 wrong, 0 unverifiable.
- Every file and line I opened led where the report said. The numbers (budget, runtime, the kept recordings, the measured
  documents) are sound and can be built on.
- Trust: **medium**. None of the fourteen claims is wrong as worded, but a statement the report leans on beside claim 14 is
  wrong at this checkout, and it is one of its "five facts": it says an effect the change words cannot carry is free text
  "handed to the narrator", so "told and not committed" (sections 0.4, 1.4, H3, H5, R3). The engine does neither. It reads
  `works` nowhere in play, and a yes or a cost that leaves it nothing to write ends "Your action could not be settled.
  Nothing was spent or moved." with no narrator call (3.1). The report says in its section 15 that it did not read
  `validate`, `decide`, `resolve` or `apply`; its conclusions about what follows a ruling should be taken from the act
  area's report and `docs/design/72_engine_plan/ACTS_TODAY.md`, not from this one.

## 1. What I ran

| Run | Result |
|---|---|
| `golden_seq.py`, `golden_answers.py` over `data/replay/sessions/*/calls.jsonl` | The order and sizes of claim 3; every one of the 208 chat rows of the three recordings has `voice` None and `think` False |
| `price.py`: `engine.budget.estimate` under `budget.priced(...)` at both cards' speeds | 40.77, 41.28, 41.28 s at 756.8 and 31.7; 13.76, 13.96, 13.96 s at 1891.3 and 102.9 |
| `llm.runtime.needed_context()`, `runtime_problems()` | 16325; no problems |
| `llm.gbnf.grammar` on two small schemas shaped as `act.shape` shapes them | Required fields first, in the order of `properties`; a required field listed before `sense` is written before it |
| `engine.intent_audit.audit` with a counting asker, five plans | Claim 2's exceptions (section 2) |
| `tools/sim/prepared_470_test.py` (the ratchet) | exit 0, ALL PASS, and it prints `legacy tasks this session: []` |
| `probe_works.py`: `on_other` with a yes or cost ruling that holds only `works` | Three lines out of four end "could not be settled", nothing told; the fourth ("I whistle a tune.") is told with no `works` |
| `probe_kept2.py`: the same line typed twice, the turn's record begun anew each time | Second time: 0 `ActRuling` calls, the same refusal |
| `probe_mark.py`: the real `turn()`, a carving read as `other` with a `mark`, then as `look` with the same `mark` | `other`: 5 calls, refused, no mark. `look`: 2 calls, "Remembered here: initials carved into the corner table" |
| `act_object_scope._clauses`, `act_outcome.private_action` on sample lines | The report's own staff line gives no clause; the three kept improvised lines all match the private-action patterns |
| `tools/latency.py` `gate(every=True)` and `over_limit` | Both empty today; kept 41.2, 41.9, 41.9 against 40.77, 41.28, 41.28 priced now |

## 2. The fourteen claims

| # | Claim (short) | Verdict | Evidence, and what is off |
|---|---|---|---|
| 1 | Every chat call goes through `generate()`; the gateway's one `backend.chat` passes no voice; no adapter in play | confirmed | `llm/gateway.py:184`, `:283` (`backend.chat(messages, schema, samp, max_tokens, deadline=limit, plain=pf)`); the only other `.chat(` in game code are the backend's own (`llm/backend.py:276, 533`; `llm/runtime.py:1027`). The game builds `Runtime()` with no adapters (`llm/runtime.py:1206`); `adapters=` is passed only at `tools/runtime_cli.py:133` and `tools/lora_eval.py:157`; `data/runtime/server.yaml` holds no "lora", "adapter" or "voice". The reader's call can be swapped by a tool through `scenes/inference_trial.py` (`scenes/world.py:5236-5237`), off in play |
| 2 | A plan holding `other` always raises the audit's two calls; a compare that says no leads to up to two more reader calls | partly | True for a lone `other` step, which is the usual improvised act (`engine/intent_audit.py:247-248, 353-356, 364-366`; `config.py:78`; `scenes/audit_actions.py:132-138, 149, 180-185`; `scenes/world.py:3920`). Not "always": (a) when another step of the plan cannot happen (`problems`, `intent_audit.py:125-137`), `if not bad` is false and neither audit call is made: the audit goes straight to up to two re-readings (probe: `['interpret_action', 'interpret_action']`, status failed, the world asks back); (b) `fix` drops an `other` whose summary restates another step before the flags are read (`:192-212`; probe: skipped, no call); (c) `absent_known` returns first (`audit_actions.py:166-176`). The second half holds, with one detail: the first re-reading that repeats the plan ends it and the plan runs (status "repeated", as in the kept recording) |
| 3 | `stub_short` inputs 27, 33, 34 each make exactly `interpret_action, audit_meaning, audit_compare, interpret_action, act_ruling, narrate`, with the sizes given | confirmed | Rows 54-59, 72-77, 78-83. Sizes: 12,486 to 12,997; 371 to 419; 569 to 579; 12,719 to 13,226; 6,112 to 6,218; 7,131 to 7,511 characters (the first read tops out at 13.0k, not 13.2k). Two things to know about these three acts: each ruling is the stand-in's `cost` with `changes: []`, and each is told as a failure ("FAILS: it does not work"), so no kept recording holds an improvised act that changes anything |
| 4 | `act_ruling` is asked outside the step's transaction at 0.3 and 700; a task asked inside a transaction the ratchet does not list fails the suite | partly | First half confirmed: `engine/act.py:316-317`; `data/rules/budget.yaml:38, 67`; `scenes/world.py:2441`; `engine/asked.py:144-145`; the three kept `act_ruling` rows have `op` ''. Second half overstated. The ratchet is not a scan of the source: `tools/sim/prepared_470_test.py:115-133` plays seven lines (the board, look, buy, talk, look, two attacks) and holds `operation.legacy()` to its 17 names (`:29-35`). Run today it prints `legacy tasks this session: []`. No improvised act is among those lines; the two act tests check only that `act_ruling` itself is absent (`step_rulings_885_test.py:296`, `sought_ruled_882_test.py:198, 406`). A new call made inside an `other` step's transaction would pass the suite unless its own test looked |
| 5 | Every answer is under a grammar as shipped; the plain-text path covers four narration tasks and is off | confirmed | `llm/llama.py:123-127`; `data/rules/prose.yaml:17` (`plain_text: []`), `:18-22` (the four tasks); `llm/plain.py:19-27`; nothing else switches it (`engine/data_check.py:1826` only checks it) |
| 6 | Required properties first, then optional, in schema order; the ruling's required fields | confirmed | `llm/gbnf.py:524-567`, the loop at `:541-544`; `engine/act.py:229-232`. As emitted, a no is `sense`, `requires`, `answer` (the order of `properties`), and every optional field may be left out, `changes` included. A third shape exists when a road need with a condition is offered: required `sense`, `remove_condition`, `stakes` (`act.py:240-248`) |
| 7 | Thinking is off for every task and writes nothing under the game's grammar | confirmed | `config.py:4, 38`; `llm/llama.py:72-74, 129`; `llm/sampling.py:70`; no data file turns it on; `docs/measure/2026-11-12_phase2_pod.md:197-200`; `docs/measure/2026-11-18_model_settings_trial.md:215-216`; `GOALS.md:208`. The report's wider wording is too strong: see 3.5 |
| 8 | Priced on the owner's 4070 Ti Super at 1891.3 and 102.9; the 3060's figures are a fallback and the recordings' own prices, scaled from an A4000, never measured | confirmed | `data/tools/cards.yaml:16`; `data/measured/card_profile.yaml:5, 9, 13-14`; `engine/data_check.py:456-473`; `engine/budget.py:31, 43-44`; the three `meta.json` profiles; `docs/measure/2026-11-21_turn_split_4070tis.md:15`; `GOALS.md:160`; "never measured" also at `docs/design/65_infrastructure_research.md:253, 825` and `docs/design/64_rebuild_handoff.md:185, 851`. "Only" undersells one use: the suite's gate still prices every kept input at these speeds (3.4) |
| 9 | The budget's arithmetic | confirmed | `data/rules/budget.yaml:11-15`; `engine/budget.py:84-91, 136-137, 139-159, 161-172, 184-186`. A required call is never priced before it is made; it is refused only when `55 - spent < 8`, and while it runs it may be cut at `max(8, remaining)` |
| 10 | The gate keeps 41.2, 41.9, 41.9 s for the three improvised inputs; `estimate` gives 40.8 to 41.3 s | confirmed | `data/measured/bundle_d_baseline.yaml` `estimates.stub_short` 27, 33, 34 and `:62`; my own pricing gives 40.77, 41.28, 41.28 s. About 8 s of each is the second reader call, which exists only because the stand-in's compare always says no |
| 11 | Live on the owner's card, improvised attempts took 8.8 s at the median and 13.2 s at p95; 20.1 s and 30.3 s on the 3060 estimate | confirmed | `docs/measure/62_trial/r1c-live.md:87-88`; `r1b-live.md:129`. Two limits on its use. It is 8 first attempts (one for each wording: `tools/road_rescue_live_report.py:567`), one seed, one road stop, at commit `a8ea4d1`; a p95 of 8 is the slowest. And "the 3060 estimate" there is not the budget's: the tool scales reads by compute and writes by memory bandwidth from `cards.yaml` (`road_rescue_live_report.py:331-337, 362`: reads 3.47 times slower, writes 1.87), where the budget's speeds make reads 2.5 times slower and writes 3.25. Writing is 64% of the server's time (`2026-11-21_turn_split_4070tis.md:37`), so on the budget's own speeds the same turns come to roughly 25 s and 37 s (my arithmetic, not measured). The report's table 2.2 puts both bases in one column |
| 12 | One slot holds 16,384 tokens, the startup check needs 16,325, `interpret_action` alone on slot 0 | confirmed | `data/runtime/server.yaml:80-84`; `llm/runtime.py:173-185` returns 16325; `data/measured/prompt_ceilings.yaml:16`; `data/measured/answers.yaml:6`; `llm/llama.py:360-379`. One exception in the code: while a background call holds slot 1, a call bound for it takes slot 0 (`llama.py:373-374`); two nights measured none (`phase2_pod.md:116`). The ceilings file measures speech tasks only; nothing sizes the slot from the ruling's prompt |
| 13 | With the per-scene grammar 47 of 50, 27 of 28, 21 of 21 and 198 of 198 valid, medians 182 to 187; before it 67 of 179; `beyond` 0 of 198 | confirmed | `docs/measure/2026-11-12_phase2_pod.md:30-31, 156-171, 239-249`. These are f613's figures on rented 4090s. The grammar's first cut scored 42, 20 and 10 until `requires` was let name a check (`:156-163`). They score the ruling the model wrote, on sense (and on changes for 21 cases). They say nothing of what this checkout's engine then does with a ruling (3.1) |
| 14 | The model's whole durable vocabulary: 30 change words on a coded target, 10 part states, at most two needs; caps of 200, 300 and 600 characters | partly | What the model may write is as stated: `llm/contracts.py:1961-1977, 1988-2004, 2029-2030`; `engine/act.py:82, 94, 185, 190-193`; 30 keys in `data/rules/changes.yaml`, 10 in `features.yaml` `becomes`; `data/rules/act.yaml:12, 14-15`. What commits is narrower, as shipped and behind no switch: a change on a thing stands only when the typed line matches a pattern for that change in `act.yaml` `object_methods` (53 verbs; `act.py:602-603`, `engine/act_object_scope.py:25-58`): the report's own example, "I slide my staff through the handles of the double doors", gives no clause at all; a person outside a situation takes 7 of the 18 person words (`act.py:612-613`, `act.yaml:113`); a companion takes none (`act.py:610-611`); no word lands on a road (`changes.yaml`); a line the private-action lists match has its ruling's changes, needs and stakes wiped (`act.py:843-847`). "Whole" also leaves out `fail` (six kinds, `object_breaks` and `hurt` among them). And the free text the claim caps is not told: see 3.1 |

## 3. What the report missed or got backwards

1. **`works` reaches nobody, and a yes with nothing to write is refused.** Backwards in the report (0.4, 1.4, H3, H5, R3).
   `works` is required of every yes and cost (`engine/act.py:229-230`) and kept in the saved ruling, and nothing in play
   reads it: the only readers are two modules behind trial switches (`engine/improv_material.py`, `engine/owned_act.py`).
   The narrator is told "the attempt to <method> WORKS ... Nothing lasting is different" (`act.py:1289-1296`). When
   the ruling leaves no change, no need made and no "moment" the engine recognises, `resolve` returns
   `act_outcome.unsupported` (`act.py:1167-1168, 1240-1241`; `engine/act_outcome.py:113-120`; `data/rules/act.yaml:24`).
   The suite holds it so: `tools/sim/act_bounded_609_test.py:64-66` (the king: `KING["works"] not in said`), `:82-84`
   (the dragon's hoard, a cost that rolled a strong success: nothing told at all). `docs/design/72_engine_plan/ACTS_TODAY.md`
   rows P2, P5, P8 measured the same on 2026-12-03 ("a ruling that changes nothing is not settled"). My probe, a plain yes:
   the staff through the door handles, a tally scratched on a wall, a claim to be a tax collector each end "Your action
   could not be settled. Nothing was spent or moved." So the report's fact 1 is also off at its end: such a turn makes the
   reader's and the audit's calls and the ruling, and no `narrate`. The phase 2 quotes of `works` (4.2, H5) are from f609 to
   f613, when it was told.
2. **The one durable record of the model's judgment keeps the refusal too.** The ruling is kept (`act.py:890-893`) before
   `resolve` refuses it. Typed again at the same place, time of day and means, the line is refused from the kept row with
   no call (probe: 0 `ActRuling` calls the second time), for up to 60 game days unused, 64 rows a character
   (`act.yaml:8-10`). A ruling refused because its change on a thing was unbound returns before it is kept
   (`act.py:857-859`), so that one is asked again. The report's R2 has the reuse rule but not that it replays the
   engine's no on the model's yes.
3. **The reader has a free-text channel for a lasting change, and the ruled path throws it away.** Not in the report.
   The reader is asked for `mark`: "if this action leaves a lasting physical change in the place ... a short third-person
   note of it" (`scenes/world_prompts.py:53-55`; `llm/contracts.py:481`). The engine writes it to the place's marks, the
   last 12 a place, shown to the narrator and saved (`scenes/world.py:4490-4495, 507, 537, 4814`), but never for a step that
   entered the ruling (`engine/act.py:773-775`; `scenes/world.py:4138`). Probe, the real turn: "I carve my initials into the
   corner table." read as `other` with that mark costs 5 model calls and ends refused with no mark; read as `look` with
   the same mark it costs 2 and prints "Remembered here: initials carved into the corner table". The place's marks are
   also missing from the report's table of state (section 6).
4. **The suite still holds every kept input to its price at the 3060's speeds.** The report says those speeds survive
   "only" as a fallback and as the recordings' own prices. `tools/sim/retold_prices_640_test.py:129-130` requires
   `latency.gate(every=True)` to be empty: each input of the three recordings, priced at `priced_at` 756.8 and 31.7
   (`bundle_d_baseline.yaml:62`; `tools/latency.py:426-453`), may not be dearer than its kept figure, to a tenth of a
   second. Inputs 27, 33 and 34 have 0.4 to 0.6 s of slack today. A dearer input needs the owner's acceptance and a
   `--rekeep`, which refuses any input it would take past 60 s (`latency.py:456-471`): about 18.7 s of room on those
   three at those prices. So a call added to the improvised path in a kept recording parts the replay and fails this
   gate, whatever GOALS.md:160 says of the estimate.
5. **Thinking beside a structured answer is possible; the report says it is not.** Sections 4.5 and 10.9 say reasoning
   is "only" a first field or a separate call, and that thinking is impossible "under the grammar". That holds for the
   raw `grammar` field the game sends. Sent as `response_format`, the server binds the schema after the thinking
   (`tools/situation_ab.py:10-12, 306-309`), and that is how the parts arms thought (54, 86 and 185 s at the median
   against 22: `data/measured/situation_thinking.yaml`). Its price is known: the fence the game left `response_format`
   to avoid (`llm/gbnf.py:1-3`: six tokens a call, 7 of 45 answers lost), fewer parts kept, and the owner's ruling that
   thinking is off for every task (`GOALS.md:208`), which stands.
6. **Two ask-backs running lose the line, and the pending question is a store the report does not list.** The audit's
   failure asks back (`scenes/audit_actions.py:206-213`). The question and the earlier line are kept in the save
   (`scenes/world.py:3534-3545`; `storage/campaign.py:910-938`) and the next line is read joined to it
   (`world.py:3779-3799`). If that reading fails the audit as well, the game writes "Still not sure what you mean. Try
   it in different words.", notes `clarify_failed` and clears the question (`audit_actions.py:280-289`).

## 4. Smaller things

- The report's fact 1 says each of the five calls can "lose the line". A failed `narrate` loses the telling, not the
  act (its own table 1.5 says so).
- Before the ruling, `on_other` sends some lines elsewhere with no ruling: a camp asked for in the wilds, a rest of 12
  words or fewer, a clue word at a readable spot (`scenes/world.py:7342-7354`). A bare repeat read as `other` is asked
  back, never ruled (`world.py:5297-5304`).
- `grammar` caps the report does not list: `uses` 4, `requires` 2, `instead` 2 items of 120, `label` 60, a need's name 40,
  what 160, where 80 (`act.yaml:14-15`).
- Table 2.2's note of plain inputs kept over the limit leaves out `stub_short` input 1 (67.8 s).
- About a fifth of the audited lines got a no from the compare in the 5090 record (180 of 924: the reason was "logged
  only on 744 of 924", `docs/design/32_code_audit/tables/logs_fields.md:491`). The report's H9 gives no rate.
- Seam 12's "schema order as reasoning order" holds: a required field listed first in `properties` is written before
  `sense` (my second grammar).

## 5. Not checked, and one slip

- Nothing marked `[other branch]` was checked beyond seeing that `origin/codex/gemma-tuning-trials` holds the document.
- Sections 3 (beyond slots, context, grammar and thinking), 4.1, 4.3, 4.4, 4.8, 5, 9 and 13 were not checked line by line.
- The slip: `git status` showed two new untracked files, made at 03:18 UTC, `data/replay/sessions/stub_short/start.db-shm` and
  `start.db-wal`. I took them for my gate snippet's and removed them, after checking that no process held the
  database, that the `-wal` was empty and that `start.db` matched the committed blob (`487de75`). A rerun of that snippet
  leaves no such files, so they were another session's. Nothing was lost. The same two files appeared beside
  `stub_fight` and `stub_party` at 03:21 UTC; I left those, and they were gone again by 03:24 UTC (not by my hand). At the
  end `git status --short` shows what it showed at the start: three untracked files of the session's own.

## Changes

2026-12-22 03:24 +0000 | claude fable 5.2 | written as the fact check of the model area's survey report, for the design session
