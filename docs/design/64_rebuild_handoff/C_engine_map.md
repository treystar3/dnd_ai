# Engine map of Meravia, tree codex/trial-62

Tree: C:/Users/tstil/.codex/worktrees/meravia-trial-62/dnd_ai (HEAD 2a2eaf4). All paths below are relative to it.
Read only; nothing was run. Counts come from scripts in this folder (size.py, handlers.py, tasks.py). "Inferred" marks what I did not read.

## A. Size and shape

Python lines per top-level package, tools/sim excluded (size.py):

| package | lines |
|---|---|
| engine/ | 60,669 |
| scenes/ | 42,162 (106 files) |
| tools/ (not sim) | 25,867 |
| llm/ | 11,517 |
| repo root .py (config, main, simlib, simbot, ...) | 3,926 |
| storage/ | 3,637 |
| ui/ (py only; the web page's JS/HTML not counted) | 3,387 |
| npc/ | 1,928 |
| services/ | 1,444 |
| core/ | 964 |
| docs/ (py scripts), world/, character/, data/ (py), .claude/ | 882, 842, 692, 420, 81 |
| Total, non-test python | 158,418 |

Game code proper (engine, scenes, llm, storage, ui, npc, services, core, world, character, root) is about 130,000 lines.
Tests: tools/sim holds 969 .py files (951 named *_test.py), 170,961 lines. Tests are bigger than the engine.

Twenty largest .py files outside tools/sim:
scenes/world.py 7052; engine/combat.py 4329; llm/contracts.py 2603; engine/data_check.py 2362; scenes/combat_scene.py 1923;
engine/situation_parts.py 1872; simbot.py 1866; tools/approaches.py 1746; scenes/inventory_actions.py 1469; engine/events.py 1468;
storage/campaign.py 1451; engine/act.py 1400; tools/nightbot.py 1398; tools/hour_run.py 1321; services/fight.py 1267;
scenes/field_actions.py 1264; llm/runtime.py 1244; scenes/party_actions.py 1240; simlib.py 1176; engine/spellcraft.py 1156.
Largest tests: tools/sim/page_words_848_test.py 1195; approaches_826_test.py 1087; own_words_845_test.py 966.

Data: 158 YAML files under data/, 1,816,615 bytes (about 1.8 MB); 112 of them are data/rules/*.yaml. data/ also has JSON files (opening.json, send_off.json,
goddess_knowledge.json) not counted here. data/replay is 3.8 MB in all.
Design docs: 67 .md files directly in docs/design, 156 .md files under docs/design in all (find).
Sandbox on top of main line (61b06eb to HEAD): 56 commits. `git diff --stat 61b06eb..HEAD -- '*.py'`:
661 files changed, 91870 insertions(+), 2783 deletions(-). Of the added python lines, 45,533 are in tools/sim and 46,337 elsewhere (numstat, my sum).
All file types: 856 files changed, 115,210 insertions, 3,142 deletions.
Ten most changed .py files (added + deleted lines): scenes/world.py 2885; scenes/typed_market.py 998; scenes/part_actions.py 915;
scenes/agreement_reader.py 838; tools/road_rescue_live.py 790; tools/sim/road_rescue_live_relief_c210_test.py 784; scenes/purchase_declaration.py 780;
tools/sim/road_rescue_live_report_c210_test.py 772; tools/sim/road_relief_write_c210_test.py 763; tools/road_rescue_live_report.py 608.
config.py has 45 lines naming DND_ environment switches (grep count); many sandbox features sit behind them (see I).

## B. The path of one typed line

Entry. GUI: ui/gui/server.py (local HTTP, 127.0.0.1, token) takes a POST; ui/gui/bridge.py `submit` (line 571) queues it; `console.ask()` (ui/console.py,
swapped by the bridge) hands it back to the loop. CLI: main.py:207 `scene.run()`. Both go through the same loop.

1. scenes/world.py `run` (1269): `console.ask` then `play` (1525). `play` opens the input (`received_input`, `customer_rows`), starts the turn log, and calls
   `turn(line)` for a typed line, or `command_input` for a `#command` or a pane action (1565-1574).
2. scenes/world.py `turn` (2645): opens `self.input(text, "line")` (write fence, dice, budget), `ledger.begin()` (the turn's record), then optional pilot readers
   (contract_turn.prepare, deed_first.prepare; both behind flags, see I). Then `asked_operation("line", text, _line)` (2708), whose body is `take_line` (3322).
3. `take_line` (3322), inside the "line" operation: an answer to a question the world asked last turn (`on_answer_<kind>`), a fight's round
   (`take_fight_line` -> combat.turn), or one of 13 intercepts in order (scenes/intercepts.py: camp, exit, mentor_*, party, hire, errand, spell_book, trial, farewell).
   Returns True if it took the line. Otherwise the operation is void (nothing written).
4. Reading into steps, outside any transaction: `understood` (2516) -> `understand` (3394) -> `interpret` (4808). `interpret` builds a candidate list for the scene
   (places, people, wares, pack, abilities, recipes, board, road need) and calls task `interpret_action` through `generate` (4940), temperature 0.2, schema `ActionPlan`
   (llm/contracts.py 659; `ActionIntent` 470, `kind` one of 41). Before or instead of that call `understand` may use other readers selected by config flags:
   placement_play, declaration_play, support_inference, pack_observation, local_journey, spoken_commitment, material_declaration, physical_request, agreement_reader.
   Then `repair` (scenes/plan_repairs.py 144) and `audit_plan` (scenes/audit_actions.py 162; tasks `audit_meaning`, `audit_compare`, `clarify`); a failure of any of it means
   the line is not taken (`understood` returns False, 2721, 2735).
5. Binding steps to things: `markers.bind_step` (3671), `typed_market.bound_steps` / `work_barter.prepare` (3681), `deed_history.accept` (2739, "accepted deeds").
   Binding of the step's words to scene things is mostly by the interpreter's slots (target, item, ware, destination) checked against candidate lists, plus string matching
   in engine/candidates.py and the handlers. For an open-ended act, binding is by TARGET CODES (p1, f1, o1, r1, s1.2) built by engine/targets.py `targets_for`.
6. Executing each step: `execute_deed` (2155): `prepare_step` (2198; kinds with `prepare_<kind>`, each its own operation) then
   `asked_operation("action:<kind>", ..., resolve)` (2193), body `run_step` (3705). `run_step` runs the pilot/trial branches, then `run_checks`, then
   `getattr(self, "on_<kind>")(intent, text)` (3861). So the dispatch is by action kind; `on_other` (7029) is the catch-all.
7. Operation, transaction, rollback: `operation()` (1726) opens `store.in_operation()`, a SQLite `BEGIN` (storage/campaign.py `transaction` 450), engine/operation.py `begin`,
   and holds all story output (`hold`/`release`), then `store.commit_operation(op)` (storage/campaign.py 921; appends an operation record and bumps a revision;
   a commit over a stale revision raises StaleOperation). A model failure (LLMError) or any exception rolls back, reloads the store, drops held lines. engine/asked.py: a call
   to a task named in budget.yaml `asked_outside` raises `NeedAnswer` (BaseException) from the gateway; `asked_operation` (2086) rolls back, makes the call with no
   operation open, restores dice (`streams.restore`) and in-memory objects, and runs the body again from its start with the answer served; up to `asked_max` 48 times.
   If the re-run asks something different, `Drift` stops it as a fault.
8. Open-ended act: `on_other` (7029) -> `engine/act.py act` (762): `targets_for`, then the kept ruling for the same act (`kept`, reuse rule) or `ask` (288; task `act_ruling`,
   temperature 0.3, max_tokens 700, schema ActRuling via `shape`), then `decide` (799) -> `validate` (463, engine checks, reading only) -> `_chain` (565, each change checked)
   -> `resolve` (1104): `make_needs` (makes parts/people/things), the die (`ruling.odds`, `checks.roll`), `apply` (1302, writes changes), `ws.advance(time)`, `ws.notice(Acted...)`,
   then `act_outcome.tell` or `ws.narrate` with a "THE GAME HAS DECIDED ..." event string. Other kinds (buy, move, attack...) have their own on_<kind> handlers with their own rules.
9. Dice: engine/streams.py named streams, reseeded each input from campaign seed + input count + typed line (docstring lines 1-30), so a rolled-back line meets the same dice.
   engine/checks.py `roll(odds, rng)` gives degrees (strong success, success, partial, fail).
10. The narrator's brief: handlers call `ws.narrate(event, text)` (4488). Several steps: held in `self.pending` and told by one "passage" operation (2770). `_narrate_now`
    (4608) builds the request with `place_passage_request` (4528: time, place, people, the event with ledger facts "what the engine did this turn", marks, parts, who is who, worn words,
    exemplars). Event text carries the engine's results ("THE GAME HAS DECIDED", "WHAT IS DIFFERENT NOW", "WHAT DID NOT HAPPEN").
11. Narrator call: scenes/voice.py `fresh` (90) -> `generate("narrate", ..., Narration, temperature=0.9)` (world.py 4660). `narrate` is NOT in `asked_outside`: the call runs inside the
    "passage" operation, which is its own operation queued by `mark_passage` and run by `run_passages` (2030). Passage operations are "telling" operations (engine/operation.py TELLING 129),
    not counted by the f470 ratchet. If a passage does not stand, a stand-in line from engine/failures.py is shown and the facts stand (2036-2045).
12. Checks on the model's text: in llm/gateway.py `_generate` (245-486): schema validation (contracts' validators, retried with the error shown to the model); copied-instruction
    check (`copied`, 373); content guard (engine/guard.py script/foreign alphabet, word lists in data/rules/guard.yaml, 382-401); hygiene problems (engine/hygiene.py, data/rules/hygiene.yaml);
    phantom creatures (engine/phantoms.py, 396); coin the purse did not show moving (engine/purse.py `found`, 408); stiff speech (420); evidence checks `passage_check` callbacks
    (llm/passage_checks.py `inspect`, 427); mends: escapes and dashes (`hygiene.undash_answer`, 445). Then in scenes/voice.py `fresh`: stale phrases, worn words, invented speech,
    outcome contradiction -> one rewrite call. In world.py 4667-4678: a "nothing was gained" check (`voice_rules.contradicts_nothing`) -> one rewrite. Every check is a retry or a stand-in, never a state change.
13. Turn's record: `ledger.begin/add/end` (engine/ledger.py, rows per turn, read by the narrator brief), `turnlog.record` (engine/turnlog.py, one row per line, logs/), the operation
    record in kv `operations` (last 200), `presentation` kv (lines held until shown, recovered at load if the game closed between commit and telling: `recover_unshown`),
    `engine/recording.py` (the session recording for replay).
14. Save: there is no separate save step. Every operation's writes are in its SQLite transaction and commit with it (`commit_operation`, `telling.save`, `store.save_player`).
    After the passages the line runs three world operations apart (`world`, `arrival`, `law`; 2785-2792) and a `tail` operation (2802: `turn += 1`, `turn_ticks` 2812, `turn_notes`),
    each all-or-nothing and failing alone; then `take_up_rulings` / `situation_births` (an `act_ruling` waiting, or a situation's parts asked after the tail) and `say_remarks`.

Where each model call sits relative to the transaction:
- Before it, no operation open: `interpret_action`, `audit_meaning`, `audit_compare`, `clarify`, and the other readers of the understanding (2719-2721; engine/operation.py docstring lines 1-12; tools/sim/prepared_470_test.py docstring).
- Asked outside, operation restarted (budget.yaml `asked_outside`, 34 tasks): `act_ruling`, `npc_conversation`, `combat_interpret`, `combat_narrate`, `loot_name`, `situation_parts`, etc. (list in C).
- Inside the transaction ("legacy", the ratchet): 17 task names in tools/sim/prepared_470_test.py RECORDED: road_event, discovery, ruling, plausible_object, classify_field,
  camp_intent, party_intent, pulse_thread, pulse_motive, pulse_cataclysm, thread_telling, board_stakes, moment, arc_story, generate_lessons, lesson_want, narrate (inline uses).
  The passage operation's own `narrate` call is inside its transaction by design (TELLING).
- c-features add `relief_check` (asked outside, 34th entry) and `read_trade_passage` (asked outside, optional).

## C. Model calls

Source: data/rules/budget.yaml `tasks` (66 tasks: 38 required, 23 optional, 5 tool) and `asked_outside` (34 names). All calls go through llm/gateway.py `generate`
(184): `budget.allow` (turn budget), `operation.note_legacy`, `backend.chat` -> llm/llama.py (HTTP to llama-server). Every call is "schema-constrained, validated, retried"
(gateway.py docstring, line 3): the pydantic model's JSON schema is converted to a GBNF grammar (llm/gbnf.py, llm/llama.py `grammar_of` 95, sent as `grammar`, never response_format;
llama.py docstring 7-8). A "plain" answer (task `narrate` and others, llm/plain.py, data/rules/prose.yaml, f793) has no grammar and a stop list (llama.py 125).
Retries: default `retries=2`; each retry is warmer (data/rules/sampling.yaml `retry_temperature_step` 0.15). Seeds per try (`request_seed`, gateway.py 82).
Temperatures are taken from the call sites (tasks.py; `-` = not a literal at the site, so sampling.yaml or default applies):

Understanding (required): interpret_action 0.2 (action_reading.py:405, choice_reader.py:69; the call in world.py passes 0.2); audit_meaning 0.1; audit_compare 0 / default;
clarify 0.4; combat_interpret 0.2 (OUT); party_intent 0.2; camp_intent 0.2; lesson_want 0.1; work_offer_read 0.1 (OUT); work_barter_decide 0.1 (OUT).
Outcome (required): npc_conversation 0.8 (OUT); npc_decide (OUT); npc_profile 0.8 (OUT); populate_place; hire_chat (OUT); canon_extract 0.1 (OUT); canon_check 0.1 (OUT);
mentor_chat, mentor_speech 0.8, mentor_voice 0.8 (all OUT); ruling 0.3 (engine/ruling.py:227, inside); act_ruling 0.3 max_tokens 700 (OUT); relief_check 0.1 (OUT);
plausible_object 0.3; classify_field; discovery 0.9; road_event 0.95; generate_lessons; goddess_line 0.9 (OUT).
Passage (required): narrate 0.9 (world.py 4660; other sites 0.3 and 0.4); combat_opening, combat_narrate, combat_aftermath (all OUT).
Optional: read_trade_passage 0.0 (OUT), dialogue_frame (OUT), exchange 0.9 (OUT), overheard 0.1 (OUT), pair_dynamic 0.9 (OUT), persona_details (OUT), moment 0.9, npc_parting 0.9 (OUT),
npc_remark 0.8 (OUT), arc_story 0.9, event_judge 0.3 (OUT), pulse_thread 0.95, pulse_motive 0.9, pulse_cataclysm 0.9, thread_telling 0.9, situation_parts (OUT),
situation_agree 0.1 (OUT), board_stakes 0.8, loot_name 0.9 (OUT), legendary_name (OUT), accessory_name (OUT), named_spell 0.9 (OUT), spell_rank 0.8 (OUT).
Character creation (required, before any turn, unbudgeted): classify_concept 0.3, generate_actives, generate_passive_mechanics, interpret_creation_input 0.2, starting_kit 0.3.
Tools only: live_judge, feat_reading 0.3, feat_size 0.3, player_line, town_profile.
Total: 66 named tasks. Schemas: one pydantic class per task in llm/contracts.py (2,603 lines, about 100 classes), plus dynamic schemas built at the call (investigation.contract,
agreement_reader.schema_for, road_reading.contract, interpreter_context.independent_contract). I did not map every task to its class; the ones I confirmed: interpret_action -> ActionPlan/EncounterPlan
(or Observed* variants), act_ruling -> ActRuling (OvercomeRuling when a road need is shown), narrate -> Narration, relief_check -> ReliefCheck (contracts 2390).
Temperature table per task beyond the call sites: data/rules/sampling.yaml `tasks` has 16 overrides (repeat_penalty, top_p, temperature for speech tasks).

Typical turn: no doc or code states a number of calls. data/rules/budget.yaml comment lines 1-8 say the required path is "understanding, the outcome, its passage, the embed calls those need"
and must fit 60 s of model time on the minimum card (`limit_seconds: 60`, `margin_seconds` 5, `floor_seconds` 8, `reserve_seconds` 20). Inferred from the code: a plain line is
`interpret_action` (1) + optional `audit_*`/`clarify` + the outcome call for the kind (0 to a few) + `narrate` (1, plus up to 1 rewrite) + optional calls after the passage (pulse, moment, remarks).
tools/turn_counts.py counts send-backs; tools/latency.py summarises a night. I did not read their output.

Thinking: off for every request. `config.THINK = False` (config.py:4); llm/llama.py sets `chat_template_kwargs: {"enable_thinking": thinks(req)}` (129-130).
Tasks chosen to think: env `DND_THINK_TASKS` (config.py 38), each given `THINK_ROOM` (8192) extra tokens (backend.py `think_room` 154). Default no task thinks.

Slots: data/runtime/server.yaml `server`: `slots: 2`, `slot_of: {interpret_action: 0}`, `other_slot: 1`, `slot_ctx: 16384` (server started with twice that), `batch/ubatch 1024`,
`kv_type f16`, `draft_n_max 3` (draft model), `cache_ram_mib 0`, `ctx_checkpoints 32`. llm/llama.py `machine` (361-378) picks `id_slot` by task name: the understanding alone on slot 0
(so the checkpoint at the end of its system message stays reusable), everything else on slot 1. `cache_prompt: True` on every request. Background calls run through llm/worker.py (waits for
`resume_idle_seconds` 2, `max_wait_seconds` 120, `max_cancels` 3) so they give the card back to the turn.

Server start and pin: llm/runtime.py (1,244 lines): `Runtime`, `Spawner`, `chat_argv` (221), `embed_argv` (248), `GameLock` (443), `stop_stale`, `start_for_game` (1188), `attach` (502).
data/runtime/server.yaml pins llama.cpp tag b11963 / commit 39febd2 with sha256 and size for the Windows CUDA, Vulkan and CPU zips and Linux builds; models: gemma4-12b (sha256 bb722270..., 7,381,383,680 bytes),
a draft model (7008a656...), nomic-embed-text (970aa74c...). Chat server and a separate embed server (`embed:` section). Minimum card: 12000 MiB CUDA or 16000 MiB Vulkan.
`runtime_problems()` (runtime.py 86) checks it at startup. tools/fetch_runtime.py fetches and verifies files. data/runtime is outside the state hash (storage/statehash.py).
Two small things the game does around the model: llm/embed.py (embedder calls), llm/backend.py (the interface: sources, layers, `StandIn` for tests).

## D. State

Storage: one SQLite file per campaign, saves/<campaign>/campaign.db (storage/campaign.py docstring 1-18). Tables (CREATE TABLE lines in storage/*.py):
`kv` (key, json: the small blobs: campaign meta, world_state, dungeons, arcs, combat, story, operations, presentation, telling, act_rulings, questions, ...),
`places` (id, json), `npcs` (id, json plus queryable columns), `npc_memory`, `event_log`, `entities` (ref, kind, state, json), `players` (character_id, place, json; storage/playerstable.py),
and since version 17 the world's lists as tables `threads`, `deeds`, `news`, `effects` (storage/worldtables.py, `ord` + json), plus `input_outcomes`, `action_steps`, `contract_pages` (the c-features).
Every body is JSON in a text column. Schema version: PRAGMA user_version; storage/migrations.py has MIGRATIONS up to version 21 (last: 21 input_outcomes, c138); a save from a newer build is refused,
a failed step is rolled back (SaveNotMigrated). Backup is taken before migrating (migrations.py docstring). The owner says past-save compatibility is not wanted (memory file), yet the migrations stay.
Fingerprint: storage/statehash.py `dump`/`digest` reads every table in fixed order; `NOT_STATE_ROWS` excludes operations, presentation, telling.

What is typed (pydantic): CampaignMeta, PlaceState (campaign.py 63), PlayerState (86), Character/Item/Ability/Passive/Companion/Entity (core/models.py, 340 lines), NPC/Memory (npc/models.py, 175 lines),
all model answers (llm/contracts.py). What is a free dict or list inside those typed shells: PlaceState has `ground: list[dict]`, `hidden`, `locks`, `bodies`, `board`, `memory: list[dict]`, `moment: dict`, `chalk_doors`;
PlayerState has `quests: list[dict]`, `commissions`, `prisoners: dict[str, dict]`, `homes`, `party: list[dict]`, `party_relations: dict`, `field: dict`, `heat`, `hunt: dict|None`, `delve`, `road` (a dict; engine/roads.py);
Entity has `data: dict`, `tags: dict[str,int]`, `links: dict`, `history: list[list]`; the world's threads/deeds/news/effects rows are dicts whose shapes are enforced by code and data_check, not by classes. (Observed from the field lists; not every field read.)

How things exist in a scene:
- Real objects with state and lifecycle (core/models.py Entity in the `entities` table; lifecycles in data/rules/lifecycles.yaml: hire, feature, captive, object, ...): parts of a place (`feature`, states unseen/known/explored/changed/gone; engine/features.py),
  things (`object`, ref `object:<place>:<slug>`, states here/broken/hidden/destroyed/carried; engine/objects.py; capped per place; tags read from the thing's words), hires, captives, bodies. Moves are checked against `moves`, every move published as StateChanged.
- Real records: people (npc/models.py NPC, `npcs` table, with a window of memory rows), places (PlaceState), items (core/models.py Item; in pack, `ground`, `stash`), roads (static in data/world, closures in world_state effects), dungeons, quests (dicts), locks, bodies, situations (threads with `parts`, engine/situation_parts.py, 1,872 lines).
- Road stops: engine/roads.py (`is_stop`, `on_road`), the player's `road` dict (id, stop, `aid` dict with who/need/condition/helped), events by the `road_event` task. Not Entities.
- Only words: the place's `marks` (a list of strings, last 12, `add_mark` world.py 4221; "lasting changes the player made here"), the place's description and the narrator's recent narration (`recent_narration`), the intent's `mark` field, an object's `what` text, person `description`/`activity`, a thing named in a ruling's `works` prose that no change names. A mark is shown to the narrator and to the interpreter; no rule reads it as state.

Conditions and triggers as engine concepts:
- `data/rules/triggers.yaml` (177 lines) is not about the world. It is the list of when a character's passive ability applies (id, plain-words condition, `checks` name of engine state, context combat/out_of_combat). The Trigger enum is core/models.py. Used by character creation.
- A "condition" on a person or object: Entity.tags (core/models.py 321 docstring: "a condition and the minute it ends"); engine/objects.py `condition_of`; engine/circumstance.py moods with cause and clock (`set_mood`, `mood_source`, `mood_until`) and concerns with state; engine/afflictions.py (ignite, poison, bleeding, fight only); data/rules/active_effects.yaml (fight effects: 6 families, 33 statuses); PartCondition in llm/contracts.py 1699 (a situation lays closed/danger/prices/mark on a place or road).
- c210 road need condition (the trial 62 work; doc 62 is untracked in the main checkout, see docs/measure/62_trial/handoff-next.md): engine/road_rescue.py `establish` (185 lines) attaches `condition = {id: need:<road>:<npc>, holder, weight: "need", lasts: "until_removed", ...}` to the road stop's `aid` dict when `data/rules/road.yaml condition_needs` is true. It ships OFF: `condition_needs: false` (road.yaml:10). With it on, an act ruling may carry `remove_condition` (OvercomeRuling, contracts 2068); `act.decide` (804-809) and `resolve` (1148-1165) handle it; `engine/road_relief.py` (148 lines, task `relief_check`) must say yes first; engine/road_rescue.py `remove` marks it removed; engine/road_aid_writes.py authorizes the writes. So there is one engine-held, model-pointed condition kind, on road stops only. Not a general conditions system.

## E. What an open-ended act can change

Contract: llm/contracts.py `ActRuling` (1987) with `ActChange` (1960), `Need` (530), `ActStakes`, `PlaceEffect` (1979), and `OvercomeRuling` (2068, `remove_condition`). Closed list of change names: data/rules/changes.yaml (45 lines),
`most_changes: 8` (act.yaml). Checked by `act.validate` (463) and `act._chain` (565); applied by `act.resolve` (1104), `act.apply` (1302), `ruling.make_room` (engine/ruling.py 276), `act.fail` (1276).

What the ruling's answer may carry and where it is applied:
1. `changes` (each on a target code, change name from changes.yaml):
   - on a PART of the place (kind part, ref entity): `state` with `becomes` of lit, dark, blocked, barred, opened, cleared, flooded, collapsed, fouled, marked (data/rules/features.yaml `becomes`, 10 values); `access` open/closed. Applied in act.py 1316-1321 via engine/features.py `change` (timed, `hours`, `undoes`).
   - on an OBJECT (thing): broken, mended, found, destroyed, hidden_here, moved (to a part). Applied 1322-1338 via engine/objects.py `change` / `displace`; each move checked against lifecycle `moves` (data/rules/lifecycles.yaml).
   - on a PERSON outside a situation: only believes, doubts, warmer, colder, afraid, angry, grateful (act.yaml `outside_situation`; _chain 608). Applied by `act._person` (1348): a told belief (situation_parts.keep_belief), a mood with a clock (circumstance.set_mood), or a trust step (regard.step). A companion (code c*) is never changed (_chain 606).
   - on a SITUATION's part (code s1.2): the situation's own change names (open, wary, hostile, refusing, terrified, committed, flees, surrenders, joins, warns, safe, lifted, given_up, lost, tested, moved, broken, mended, found, destroyed, state, access ...), written by `situation_parts.keep_changes` (engine/situation_parts.py 1241) through `act._situation` (1368); "whether it is over" is the world's (events.read_end).
2. `needs` (at most 2; kind feature, way, person, thing; name, what, where): `ruling.make_room` MAKES them if the world lacks them: a new part of the place (`features.adopt`), a new person (`ruling.appear`: engine draws name, people, gender from the role), a new thing (`objects.make`) and a place mark. Goods in `act.yaml carried_goods` (rope, torch, candles, bandage, lamp_oil) are never conjured, they must be carried (`good_lacking`).
3. `stakes` (check, hard) -> the die; `fail` (one of act.yaml fails: time_lost, noise, noticed, object_breaks, hurt, exposed) -> on failure `act.fail` (1276): minutes, health_pct 6 on the character, heat (talk of it, engine/reactions.py), the relied-on thing broken. Success advances 5 minutes (`success_minutes`), partial 10.
4. `place_effect` (block, climb, rig, signal; contracts 1979): a lasting local effect offered to the player to confirm, only when env DND_IMPROVISED_EFFECT_CHOICES=1; world_improv.offer_effect / answer_effect (act.py 1247; world.py 3358-3364).
5. `remove_condition`: a road need (see D), only when road.yaml condition_needs is on and the relief check says yes.
6. Registered openings and placement markers (config flags REGISTERED_OPENING, markers.py `place_marker`): a marker placed at a position in the passage.
7. Also from the step itself, not the ruling: the intent's `mark` -> `add_mark` (a text mark on the place, world.py 3870); the `Acted` domain event (`ws.notice`, act.py 1220) feeds heat, reactions and the law (`operation.touched`, act.py 1364).
8. A deed record (`deed_history`), the kept ruling (kv `act_rulings`, 64 per character, 60 days; the reuse rule), a pending ruling when the model is down (act.yaml `pending`, 3 kept, 3 tries).

What it cannot change (read in `_chain`, `resolve`, ruling prompt and act.yaml): items in the pack or coin (no change kind; `good_lacking` refuses conjured kit goods; purchases and gifts have their own handlers and a purse check in the gateway);
the character's stats, abilities, level, health except through `fail`; time except the fixed minutes; a companion; a person's willingness or deeds outside a situation (only belief and feeling); a whole situation (no change lands on `s1`); the weather, the clock, the map (no road created; `access` on a part, a road is closed only by a situation's condition, changes.yaml 41-42);
a creature to fight ("never treasure, magic items or creatures to fight", act.py SYSTEM 40-43); anything not in the target list for that character at that place (codes are built per call, engine/targets.py).
When nothing in the ruling maps to a writer and the act is not a private action, `resolve` 1138-1139 and 1211-1212 return `act_outcome.unsupported`: the act waits "could not be settled. Nothing was spent or moved" (act.yaml `unsettled`), flagged `_improv_unsettled` so no time or mark follows.
When it works but all its changes were dropped by the engine, the narrator is told "WHAT DID NOT HAPPEN ... never show it happening" (resolve 1228-1229). When the act is a "private action" (sound, gesture, speech, motion, senses; act.yaml `private_actions`) it is narrated and gets `moment`, with no lasting state (act.py 1128, 1250-1252, 1259).
So an act whose method no change kind and no `needs` can express is narrated as "WORKS ... Nothing lasting is different" (resolve 1265-1266) or refused as unsupported. This is the gap the owner describes (inferred from the code path above; I did not run it).

## F. The handlers

Action kinds declared once in engine/actions.py (41): move, explore, look, search, talk, leave_conversation, buy, sell, ability, use, drop, pick_up, give, show, discard, store, retrieve, equip, forage, craft, work, harvest, join_guild, board, accept_quest, abandon_quest, train, learn_ability, delve, leave_dungeon, commission, wait, attack, release, hand_over, steal, unlock, pray, gamble, haggle, other.
Handler methods named on_<kind> in scenes/*.py (handlers.py): 50 distinct `on_` methods that are not answers, plus 18 `on_answer_<question kind>` methods. The 50 include non-kind ones (on_name, on_concept, on_stats, on_passives, on_actives, on_confirm_class, on_confirm_stats, on_their_feet, on_quarry_read, on_look ...), so about 41 kind handlers plus character creation and other prompts.
18 answer handlers: abandon_quest(on_abandon_quest is a kind), answer_allocate, coin_for, discard, enchant, executioner, fork, give_wanted, law, orenna_name, orenna_ruin, reforge_keep, reforge_take, sale_buyer, seal, site_investigation, wait_hours, wait_long, yield.
7 `prepare_<kind>` methods. 13 intercepts (camp, exit, mentor_quoted, mentor_named, mentor_quoted_late, mentor_named_late, party, hire, hire_late, errand, spell_book, trial, farewell). Commands: `#command` handlers in `command()` (world.py 4231) and pane actions (core/typed.py).
Scene methods: scenes/*.py hold 1,382 methods (def count by script); world.py has 292, field_actions 92, combat_scene 86, inventory_actions 75, party_actions 75, mentor_actions 57, arc_actions 53, road_actions 49. WorldScene is one class built from about 40 mixins (INTERCEPT_TABLE gathered by `scenes/intercepts.py gather` over the MRO).
Special cases layered on top of the kinds (c-features, flag-gated): contract_turn, deed_first, compound_turn, declaration_play, support_actions, typed_market (998 lines), purchase_declaration (780), part_actions (915), agreement_reader (838), custody_return, work_barter, physical_request, material_declaration, local_journey, scoped_journey, spoken_commitment, placement_play, pack_observation.
So of 41 kinds, 40 have a named rule and `other` falls to the act ruling; before the act ruling, `on_other` special-cases camp, rest/sleep, and reading marks (`CLUE_WORDS`) (world.py 7029-7046).

## G. Determinism and tests

Replay: engine/recording.py writes a session recording (the save as opened, every input, every model call in order, request hash per call). tools/rerun.py (docstring 1-24) copies the save, builds the scene as main.py does, feeds the inputs and serves each recorded answer to the call the game makes in its place; a call that asks something else is the first sign of a change (`--loose` serves by order and kind). After every input the save's fingerprint (storage/statehash.py), the turn's outcomes and the shown words are compared. Recorded failures are raised again so retries and rollbacks repeat. Goldens: data/replay/sessions has 3 kept recordings (stub_short, stub_fight, stub_party); `python tools/rerun.py --golden [--rebless]`. data/replay/*.yaml are case files for the evals (cases, event_cases, interp_cases, ruling_cases*, gate, approaches); data/replay/saves_v16 is an old-save fixture; data/replay/scripts holds scripts that make recordings. The golden hashes the data (a data key edit moves it; memory note).
Determinism: engine/streams.py named dice reseeded per input; tools/sim/determinism_439_test.py runs the same save and lines in two processes with different PYTHONHASHSEED and demands the same state and words, and scans the source for unseeded or global random use.
Stub: simlib.py `Stub` (line 80, 1,176-line file) answers every model request by schema title (`a_<SchemaTitle>` methods, default `_fill` of the JSON schema); a `bot` supplies the player's choices. "The engine is real; only the model's writing is replaced" (simlib.py line 2). `simlib.install(stub)` swaps the source through llm/backend.py `use`; `simlib.campaign()` is the one constructor of a test campaign (one_constructor_450_test ratchet). A test's saves go to a temp folder (MERAVIA_SAVES), never saves/.
Suite: tools/run_suite.py runs every tools/sim/*_test.py in parallel (`-j`), `--only`, `--changed DIR`, per-test saves and logs folders, a fence refusing writes under the project's logs/ and recordings/ (docstring 1-27). `# suite: serial` tests run alone. 951 test scripts.
Push guard: not a git hook. .claude/settings.json `PreToolUse` on Bash runs .claude/hooks/before_bash.py, which blocks any command containing `git push` unless `.claude/.suite_passed` holds the current HEAD (written by `python .claude/hooks/known.py --mark` after a full run; failures listed in .claude/known_failures.txt are allowed; the list is empty of entries apart from comments in this tree). A `Stop` hook runs .claude/hooks/quick_suite.sh (the memory notes say it is off since 2026-12-01; in this tree's settings.json it is still listed). I did not find a .git/hooks pre-push script (.git is a file in a worktree; I did not look further).
Other guards: main.py `--check` (core/selfcheck.py: data check, world, traits, window files); tools/model_fence.py (no file outside llm/ touches the model's private state); tools/purity.py (pure-module fence); bestiary_check.py and world_check.py at the repo root.

## H. Rules the code enforces on itself

- engine/data_check.py (2,362 lines, 61 top-level defs, `check()` called at startup in main.py:118-119; the game refuses to start on any problem): cross-references of data/ files, each module's `problems()` (e.g. grammar_problems, support_actions.problems, declaration_play.problems ...), every action kind has a handler and an interpreter description, intercept table consistent, budget.yaml tasks, sampling.yaml tasks match them.
- tools/sim/prepared_470_test.py: RECORDED, the 17 model tasks that may still run inside a transaction; only shrinks.
- tools/sim/owned_state_633_test.py: AST scan of every game file; every module-level name written after import must be declared in engine/owned.py STATE with what puts it back; every thread tie listed.
- tools/sim/hp_writes_505_test.py: health is written only by engine/damage.py and engine/combat.py restore (tools/purity.py hp_writes); raw_statuses_810_test.py: fighters' statuses only through engine/effects.py; append_paths_590_test.py: one append path per world list.
- tools/sim/fence_476_test.py with tools/purity.py: pure modules may not reach the save, scene, model, clock, uuid, or unsorted set order.
- tools/sim/imports_514_test.py and tools/model_fence.py: no module outside llm/ reaches the model's internals; importing starts nothing.
- tools/sim/determinism_439_test.py, stream_object_581_test.py: the dice and replay rules (G).
- tools/sim/acting_character_630_test.py: code given a character id reads that character's record through `player_of(id)`, never the scene's one player (multiplayer).
- tools/sim/one_constructor_450_test.py: count of files that build a campaign by hand only falls.
- tools/sim/row_keys_622_test.py: authored data holds no key its model does not know.
- tools/sim/intent_fields_646_test.py: every field the interpreter is told to fill for a kind is read by on_<kind>; `unread` lists only shrink.
- tools/sim/interpret_outside_497_test.py, prepared_talk_485_test.py, prepared_party_488_test.py, naming_502_test.py, tellings_498_test.py: families of calls moved out of the transaction.
- Write fence: `store.in_operation()` lets writes through only inside an operation (operation docstring; fence_*); tools/run_suite.py fences project logs/.
- tools/sim/data_check_once_776_test.py and built_check_775_test.py: check run once, works in a built game.
- Grep counts: 109 test files walk the tree (rglob/os.walk/ast.parse/glob), 27 mention a ratchet or "only shrinks" (names listed by grep; I did not read each).
- In code: llm/gateway.py `CHECKED`, budget.allow (turn budget by task), engine/asked.py `asked_max`, Drift check, `StaleOperation` revision check, engine/purse.py (coin movement checked against narration), engine/phantoms.py (creatures named not present).

## I. What looks fragile or oversized

Observations with evidence; not advice.
1. One class, one file: scenes/world.py is 7,052 lines, 292 methods, plus about 40 mixins (1,382 methods across scenes/). `understand` alone runs from 3394 to 3703 (about 310 lines) with more than 15 flag-selected reading paths (config flags DECLARATION_READING, SUPPORT_READING, PACK_OBSERVATION, SPOKEN_COMMITMENTS, LOCAL_JOURNEY_AUTHORITY, SCOPED_JOURNEYS, INVESTIGATION_EVIDENCE, LODGING_AGREEMENTS, plus the contract_pilot and deed_first trials). `turn` (2645-2810) has two more pilot branches before the operation.
2. The sandbox added 91,870 python lines in 56 commits, about half of it tests, and 2,885 lines to world.py; most of the new modules are alternative readers and special cases for purchases, agreements, custody, support, placement, journeys. config.py has 45 DND_ switches; the default game runs with most of them off, so the code that is read here is mostly not the code the default game runs (inferred from `== "1"` defaults, config.py lines 6-23).
3. Dispatch is by 41 hard-coded action kinds, each with a hand-written on_<kind> handler; the interpreter is a closed-world reader (`kind: Literal[...]`, contracts 470-473). Anything not in the 41 becomes `other` and meets the act ruling, whose effect vocabulary is a fixed list of about 38 change names on 8 target kinds (changes.yaml). The act ruling cannot create state outside those writers, and an act whose result no writer expresses ends as `unsupported` or as "Nothing lasting is different" (act.py 1138, 1211, 1265).
4. The act's targets are a numbered list rebuilt per call from five sources (engine/targets.py 66-125); a change names a code, not a thing; the model must pick from codes shown in the prompt (act.yaml grammar limits: uses 4, needs 2, changes 8). Needs are limited to two; things "made" are small (capped per place; objects.yaml).
5. Free-text "marks" on places (`marks: list[str]`, last 12 kept, campaign.py 71; world.py 4221-4226) are the only place a lasting free-form fact can live; they are read only by the narrator prompt and the interpreter, not by rules.
6. Free dicts inside typed shells (PlaceState, PlayerState, Entity.data, the world's thread rows, `road`/`aid`); their shapes are held by code and data_check, not types. 21 migrations in a game the owner says needs no old-save compatibility.
7. Model calls inside transactions still exist: 17 tasks (RECORDED), among them `ruling`, `road_event`, `discovery`, `pulse_*`, `narrate`. The save waits on the model for those. The restart protocol (asked.py) re-runs a whole operation body once per asked call, up to 48, and relies on the re-run asking the same thing (Drift otherwise); the world.py `asked_operation` snapshot copies residents, present, partner and player deep for each attempt (2101-2105).
8. Operation dataclass (engine/operation.py 29-78) has about 45 fields, many added by single c-features (compound_*, purchase*, deed*, relief...). Operation.record() (80-95) writes a dozen optional keys. The c-features thread state through the operation object rather than the save.
9. The narrator can only be told, not made to obey: correctness of prose against the state rests on retries and checks (hygiene, guard, purse, phantoms, `contradicts_nothing`) and a stand-in line when it fails (gateway.py 245-486; world.py 4667-4678). Each check is one call more.
10. Size of checks: data_check.py is 2,362 lines; llm/contracts.py 2,603 lines (about 100 pydantic classes, validators carrying game rules); tests 170,961 lines against about 130,000 of game code; a suite of 951 scripts. A rebuild has to carry or replace all three.
11. The single-text-line reading depends on a 12B model on a closed list; a turn's required path has a 60 s model-time budget on the minimum card, with `audit_*` and `clarify` calls adding to the understanding (budget.yaml 14-18, 58-61).
12. I did not read: engine/combat.py (4,329 lines) or services/fight.py (the fight), engine/pulse.py / events.py / situations.py (the world's own moves), npc/ (people's lives), the web page's JS, GOALS.md, or any of the 62-trial measurement files beyond handoff-next.md's header. Task-to-schema mapping for most of the 66 tasks was not done.

Claims dropped: I wrote none that I could not tie to a file; two items marked "inferred" in the text (E last paragraph, I.2) are inferences, not dropped. Five numbers I did not verify: "about 100 classes" in contracts.py (counted from a grep list of ~110 class lines, not exact); "about 40 mixins" (inferred from `INTERCEPTS = ` lines and file count, not counted); "about 38 change names" (counted by eye from changes.yaml); "27 ratchet tests" (grep count of filenames printed, not counted); "about 45 fields" in Operation (counted by eye).
