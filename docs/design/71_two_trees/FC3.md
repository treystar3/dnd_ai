# FC3: fact check of docs/design/71_two_trees.md, sections 0.1, 1, 3, 6

Worktree: C:/Users/tstil/.codex/worktrees/meravia-trial-62/dnd_ai (codex/trial-62). Read-only. All paths below are relative to it.
Verdicts: RIGHT, CLOSE, WRONG, NOT CHECKABLE. Claims dropped for lack of a confirming source: 0 (the few cells I could not confirm are marked).

## 1. Section 1, the table

### 1a. Arithmetic

| Claim | Verdict | Evidence |
|---|---|---|
| Counts sum to 111 | RIGHT | 45 (34+11) + 37 + 13 + 16 = 111. |
| Every number c100..c210 in exactly one group | RIGHT | A script collected the c-numbers in the first column of the section 2 tables (lines 79-148): 45 distinct numbers (c100-c112, c114, c118, c119, c121, c122, c130-c140, c159, c160, c169-c172, c175, c177-c181, c201, c202, c207, c210). Against the 37 named in section 3, the 13 tools-only and the 16 never-built: no number is in two groups, none is missing, none is outside 100..210. Note c114, c119, c121, c122 appear in more than one section 2 row (same group, no clash). |
| 34 on for everyone / 11 on in part | CLOSE | Section 2 does not mark which are "in part"; the 45 total is right. The helpers' reports label exactly 11 as MIXED: c101, c112, c130, c131, c132, c140, c170, c172, c181, c201, c210 (T1.md:174, T2.md:44, T3.md:137, T4.md:46, T5.md:36), so 34 + 11 is reproducible from T1 to T5, but not from the report itself. |
| 37 off | RIGHT | 37 distinct numbers in the section 3 table (c125, c126, c128, c129, c147-c152, c154-c158, c161-c164, c176, c182, c183, c187-c191, c195, c197-c200, c204-c206, c208, c209 and the rest of the list; script count = 37). |

### 1b. The 13 "tools or tests only"

Searched `engine scenes llm storage services character ui npc core world data` and the root *.py for each tag (word-bounded), then the imports of each feature's test.

| Feature | Verdict | Evidence |
|---|---|---|
| c124 | RIGHT | Only tools/sim/prebuild/first_domino_c124_test.py carries the tag; no tag anywhere else outside docs/. |
| c153 | RIGHT | tools/turn_evidence_pack.py:1,123; test turn_evidence_pack_c153_test.py. No game-dir hit. |
| c165 | RIGHT | tools/page_helper.py:1,149; test page_helper_c165_test.py. |
| c166 | RIGHT | tools/transfer_shadow.py:189; test imports `tools.page_helper, tools.transfer_shadow` (and engine/ui for fixtures). |
| c167 | RIGHT | tools/page_helper.py:66; test imports page_helper, llm.gbnf. |
| c168 | CLOSE | One tagged line is in a game directory: llm/runtime.py:520 (inside `attach()`, runtime.py:502). Its callers are all developer tools: tools/action_inference.py:462, tools/page_helper.py:160, tools/relief_game_check.py:421, tools/road_rescue_live.py:722, tools/runtime_cli.py:116. So no code a player's turn runs, but "no game code" is not literal: it is a function in llm/ that only tools call. |
| c185 | RIGHT | tools/action_inference.py:154,196,270 only; no game-dir tag. |
| c186 | CLOSE | Not tools only in where its lines sit: tagged lines are in scenes/inference_frame.py:32,128; scenes/inference_trial.py:45; scenes/purchase_terms.py:257; scenes/route_policy.py:49; llm/choice_reader.py:63; llm/contrast_reader.py:1,82,131; llm/invoice_reader.py:59; llm/preview_reader.py:1; llm/route_policy_reader.py:48 (9 new files in scenes/ and llm/, 1,215 lines; `git diff --stat e3171af HEAD`). They are reached only through the trial context `inference_trial.current()` (scenes/inference_trial.py:41-50), which is set only by `inference_trial.use()`, called only at tools/outcome_adapter.py:199, or through code behind verify_purchase_authority / bind_typed_trades (scenes/typed_market.py:650, purchase_proposal.py:33, same keys). So it does not run for a player as shipped, but 9 game-directory files belong to it. |
| c192 | RIGHT | tools/reader_eval.py, reader_run.py, reader_train.py only. |
| c193 | RIGHT | tools/reader_run.py:36,138,230; reader_train.py:95. |
| c194 | RIGHT | tools/posted_checkout.py:24 only. |
| c196 | RIGHT | tools/outcome_adapter.py:16 only. |
| c203 | RIGHT | tools/evidence_comparison.py:166 only. |

### 1c. The 16 "never built"

Command: word-bounded grep for each tag over *.py, *.yaml, *.json, *.bat, *.sh, excluding ./docs/ and .git. Also `ls tools/sim | grep cNNN`.

| Feature | Verdict | Evidence |
|---|---|---|
| c113, c115, c116, c117, c120, c123, c127, c141, c142, c143, c144, c145, c146, c173, c174, c184 (all 16) | RIGHT | Zero matches outside docs/ for every one; no tools/sim file carries any of the 16 numbers. |

### 1 lines

Ran: `git diff --numstat e3171af HEAD -- '*.py' data` summed by a Python script (paths starting docs/ left out, none were in the *.py/data pathspec; "-" binary rows skipped for line sums); `git diff --diff-filter=A --name-only e3171af HEAD -- '*.py' data`.

| Claim | Verdict | Evidence |
|---|---|---|
| 323 files changed outside tools and docs | RIGHT | 320 files with line counts plus 3 binary rows (data/replay/sessions/stub_fight/start.db, stub_party, stub_short) = 323. |
| 40,613 added, 2,537 removed | RIGHT | Exactly 40,613 and 2,537 (the 320 text files). |
| 138 files new outside tools and docs | RIGHT | 138 (of 461 new .py/data files in all). |
| 51,385 lines added in tools | RIGHT | 51,385 added over 387 files under tools/ (322 removed). |
| 297 of tools' files new tests | CLOSE | 292 new tools/sim/*_test.py files. 297 is the count of all new files under tools/sim/ (any type: `git diff --diff-filter=A --name-only e3171af HEAD | grep -c "tools/sim/"` = 297); 5 of those are not tests (tools/sim/deed_handover_fixture_c204.py, tools/sim/road_rescue_faults.py and three non-.py fixtures). Should say 292 new test files (297 new files in tools/sim). Also 20 new non-test files in tools/ itself, 314 new .py/data under tools/. |
| About 17,800 of 40,613 reachable only through a switch | NOT CHECKABLE | Cites doc 70 section 3.10 and module sizes; outside my sections. |
| Working line moved one commit (f867, 11 files) | NOT CHECKABLE | git on play/faults only; not asked. |

## 3. Section 3: every feature named as off

"Test" = the line where the ordinary turn is stopped. Shipped value from config.py or data. Every `config.X` below is `environ.get("DND_X") == "1"` (config.py:2-26), so off unless set, except where noted.

| Feature | Verdict | Switch test (path:line) and shipped value |
|---|---|---|
| c125, c126 | RIGHT | data/rules/voice.yaml:8 `mode: "off"`; read at engine/observation_answers.py:13; tests scenes/world.py:4905 (reader schema), :3520, :3544, :6856, :6917; engine/observation_answers.py:38 (trace) and :362 (for_step); scenes/camp_actions.py:293. Gate list in the report says "off": true. |
| c128 | RIGHT | data/rules/inventory.yaml:12 `bind_typed_trades: false`; tests scenes/world.py:3677, :3785; scenes/shop_actions.py:324 (`R["bind_typed_trades"] or rule is not None`). inventory.yaml:14 false is the second route. |
| c129 | RIGHT | Same: scenes/world.py:3677, :3688 (verify_purchase_authority); typed_market is entered only there. |
| c147 | RIGHT | scenes/work_actions.py:260 (`inv.RULES["bind_typed_trades"]`); world.py:3677, :3785; also reached from lodging (DND_LODGING_AGREEMENTS). The `job.get("reward")` branch (work_actions.py:264) needs an in-kind job created only by work_barter.offer / lodging_agreement.py:185. |
| c148 | RIGHT | world.py:3677, :3785 (bind_typed_trades false); typed_market tagged lines at :860, :978 reached from there. |
| c149 | RIGHT | data/rules/combat.yaml:11 `position_passage: "off"` (:9 `move_names_zone: false`, an f828 key); tests scenes/combat_scene.py:1033 and :1302 (`in ("count","retry")`); engine/combat_position.py:167 only called from there. |
| c150 | RIGHT | data/rules/routines.yaml:14 `enabled: false`; engine/arrival_people.py:81 (addressed returns ""), :38 (resolve returns Arrival(LEGACY)), bind returns the event at :69-70. Note: engine/moments.py:226-247 `make_visitor` was refactored into `visitor_identity` and runs for every player, same result. |
| c151 | RIGHT | data/rules/objects.yaml:21 `marker_relations: false`; engine/markers.py:8-9 `enabled()`, tested at markers.py:34, :64, :72, :83, :238; engine/objects.py:175. |
| c152 | RIGHT | data/rules/road.yaml:9 `journey_clock: "off"`; engine/journey_clock.py:74 `span()` returns None unless count/retry; `passage()` returns the event unchanged at :78-79; callers scenes/road_actions.py:119,133,272,310, scenes/exit_actions.py:134-146. |
| c154 | RIGHT | config.py:20-ish `LODGING_AGREEMENTS` (DND_LODGING_AGREEMENTS) unset; tests e.g. scenes/lodging_agreement.py:17,27,65; engine/object_work.py:23,32,75; engine/act.py:592-620; scenes/world.py:3517,3525,4897; storage/campaign.py:400. |
| c155 | RIGHT | Same switch: engine/object_work.py:23; engine/act.py:592,616-620,1200; engine/objects.py:173,200,248-302. |
| c156 | RIGHT | Same switch: scenes/world.py:4897 (agreement_reader.scene), :3517-3526; scenes/audit_actions.py:39. |
| c157 | RIGHT | config.py `INVESTIGATION_EVIDENCE` (DND_INVESTIGATION_EVIDENCE) unset; scenes/investigation.py:109,332,523,557; scenes/world.py:3576, :4610; engine/features.py:91; scenes/part_actions.py:363. |
| c158 | RIGHT | Same: scenes/world.py:4610-4613 (witness_publication); part_actions.py:363. Callers that are not switch-tested but attribute-guarded: world.py:5718, 5769, 5785 (set only on switched paths, scenes/investigation.py:528). |
| c161 | RIGHT | DND_INVESTIGATION_EVIDENCE and DND_OBSERVATION_PAGE_TRIAL both unset (config.py); scenes/world.py:4610,4612. |
| c162 | RIGHT | scenes/world.py:3576 (`config.INVESTIGATION_EVIDENCE`) around object_inspection, material_declaration, physical_request; later uses are attribute-guarded (world.py:3764-3770 `blocked()` reads step attributes set only by those). |
| c163 | RIGHT | scenes/physical_request.py reached only from scenes/world.py:3576-3582 (switch) and attribute `_physical_request` (physical_request.py:188). |
| c164 | RIGHT | scenes/world.py:4610-4613 and :5718 (witness_confidence guarded by `_presented_observation`, investigation.py:528); passage_facts is shared with c152 (off). |
| c176 | RIGHT | inventory.yaml:12,14 both false; scenes/world.py:3677, :3688; scenes/audit_actions.py:184. |
| c182 | RIGHT | data/rules/inventory.yaml:14 `verify_purchase_authority: false`; tests scenes/world.py:3688, :2232, :3559; scenes/shop_actions.py:297 (makes `rule`); second key config.py `CHECKOUT_CHOICE_SHADOW` unset. Size claim (19 code files, 17 tests) is T4.md:34's reading, not rechecked. |
| c183 | RIGHT | five switches, all unset: LOCAL_JOURNEY_AUTHORITY, SCOPED_JOURNEYS, SPOKEN_DESTINATIONS, RESOLVED_JOURNEY_SEQUENCE, REGISTERED_OPENING (config.py); tests scenes/world.py:3591, :2206; scenes/local_journey.py:223, :250; engine/act.py:838, :905. Five is right. |
| c187 | RIGHT | DND_OWNED_ACT_AUTHORITY, DND_OWNED_ACT_SEMANTIC unset; engine/act.py:842, :852. |
| c188 | RIGHT | DND_SELLER_PRODUCT_FACTS unset; scenes/typed_market.py:324, :434; scenes/world.py:5916. |
| c189 | RIGHT | DND_PERCEPTION_SUBJECT_AUTHORITY unset; scenes/check_actions.py:103. |
| c190 | RIGHT | DND_PACK_OBSERVATION unset; scenes/world.py:3536, :3693. |
| c191 | RIGHT | DND_SPOKEN_COMMITMENTS unset; scenes/world.py:3609. |
| c195 | RIGHT | scenes/inference_frame.py `last_price_answer` called from scenes/purchase_proposal.py:33 and scenes/typed_market.py:650, behind inventory.yaml:12/14 (both false). |
| c197 | RIGHT | scenes/shop_actions.py:324-325 (`bind_typed_trades or rule is not None`), :297; world.py:2232, :3559. |
| c198 | CLOSE | Switch DND_SHARED_CONSEQUENCES unset; tests scenes/shared_road.py:18, engine/shared_support.py:104, scenes/world.py:1148. But three edits carry no switch: engine/roads.py:59-64 (`way_key`), :70-73 (`on_road`), :81, :96 (`far_side`, `barrier_frac`) and :183-185 (`anchor`, tagged c198); scenes/world.py:1089 `shared_road.restore` (returns early, shared_road.py:28). `git diff e3171af HEAD -- engine/roads.py` shows they run on every journey. They give the old answer only for a stop joined to exactly two real places; I could not show from shipped data that no stop has other links (engine/roads.py:22-33 `spot()` already allows stop-to-stop links). So "None of this runs" is not strictly true for c198. |
| c199 | RIGHT | DND_SUPPORT_READING unset; scenes/world.py:3500. |
| c200 | RIGHT | DND_DECLARATION_READING unset (config.py:6, a string, "" is off); scenes/world.py:1151, :1751, :3484, :5448; scenes/declaration_question.py:39. |
| c204 | RIGHT | DND_DEED_FIRST_TRIAL unset; all uses via `config.deed_rules_enabled()` (config.py:29): scenes/world.py:2282, :2298, :3874, :5439; guild_actions.py:689; inventory_actions.py:880, :989; part_actions.py:752; quest_handover.py:123. |
| c205 | RIGHT | DND_PREPARED_OFFER_TRIAL unset; scenes/offer_controls.py:20; scenes/deed_first.py:42; also makes deed_rules_enabled() true (config.py:29), so it turns c204's paths on. |
| c206 | RIGHT | Doubly off: reached from scenes/deed_first.py (behind c205), and llm/offer_verification.py:43 `_verifier.get()` is None unless `offer_verification.trial()` installs one; the only caller of `trial` is a test (tools/sim/selective_offer_c206_test.py). |
| c208 | RIGHT | DND_ACTION_CONTRACT_PILOT unset (config.py:2); storage/campaign.py:388 `fresh and config.ACTION_CONTRACT_PILOT` stamps new campaigns only; later uses ask `store.contract_pilot` (campaign.py:394). Ordinary-code refactors (npc/life.py draft_reply, pastime settle_wager) run for all, T5.md:27 says same result. |
| c209 | RIGHT, with a catch | config.py:3 is `DND_ACTION_CONTRACT_DISCOVERY != "0"`, so the switch itself is ON by default, not off; it only takes effect in a campaign stamped by the c208 pilot (storage/campaign.py:388-396, :393 stores it, contract_turn.py:100 reads `ws.store.contract_discovery`, default False at campaign.py:315). The report should say "gated by c208" not "ships off". |
| Last row: "One switch each, or shared" for c176, c187, c188, c189, c190, c191, c195, c197, c198, c199, c200, c204, c205, c206 (14) | RIGHT (14 is right; c198 see above) | c176 inventory.yaml:12/14 (shared with c182/c132); c187 OWNED_ACT_AUTHORITY + OWNED_ACT_SEMANTIC (two switches, not one); c188 SELLER_PRODUCT_FACTS; c189 PERCEPTION_SUBJECT_AUTHORITY; c190 PACK_OBSERVATION; c191 SPOKEN_COMMITMENTS; c195 inventory.yaml:12/14 (shared); c197 inventory.yaml:12/14 (shared); c198 SHARED_CONSEQUENCES; c199 SUPPORT_READING; c200 DECLARATION_READING; c204 DEED_FIRST_TRIAL; c205 PREPARED_OFFER_TRIAL (also turns on c204's paths); c206 PREPARED_OFFER_TRIAL plus an installed verifier. |
| Other rows' counts | RIGHT | "Five journey switches" = 5 (above). c149-c152 "one key each in data/rules" = 4 keys in 4 files (combat, routines, objects, road). `observation_answers.mode` "off" at voice.yaml:8. The list in the table covers exactly the 37. |

### 3, the passage_checks paragraph

Command: `grep -rn passage_checks --include=*.py .` (tools/sim and docs left out).

| Claim | Verdict | Evidence |
|---|---|---|
| llm/passage_checks.py came with c149 | RIGHT | Not in e3171af (`git cat-file -e e3171af:llm/passage_checks.py` fails); its docstring is tagged (c149) at llm/passage_checks.py:6. |
| Wired into three callers | CLOSE | One caller: llm/gateway.py:429-430 `passage_checks.inspect(...)`, run only when `validation_context["passage_check"]` is set (gateway.py:427). That context is set at four sites in three files: scenes/combat_scene.py:1327, scenes/road_actions.py:450, scenes/world.py:4663 and :4674. The report should say "one caller, fed from three scenes". |
| Each is behind one of the switches; as shipped changes nothing a player sees | RIGHT | combat_scene.py:1327 sends context only when `evidence is not None`, and evidence exists only when `combat.RULES.get("position_passage") in ("count","retry")` (combat_scene.py:1302; shipped "off", data/rules/combat.yaml:11) = c149. road_actions.py:450 only when `interval is not None`, i.e. `journey_clock.span()` (engine/journey_clock.py:74; shipped "off", road.yaml:9) = c152. world.py:4663/4674 pass `checks = getattr(event, "checks", ())` (world.py:4641); the only non-empty checks come from `arrival_people.bind` (engine/arrival_people.py:72, returns the event unchanged when `arrival_visits.enabled` is false, routines.yaml:14 = c150) and `journey_clock.passage` (journey_clock.py:78-80, c152). The other `passage_facts.bind(event)` calls pass no checks (scenes/world.py:4496, engine/act_outcome.py:108, scenes/part_actions.py:182). To get a check to run you need: for the gateway, a non-empty `passage_check` in the call's validation_context; for that, position_passage = count or retry, or journey_clock = count or retry, or arrival_visits.enabled = true. |

## 0.1 and 6 numbers

| Claim | Verdict | Evidence |
|---|---|---|
| 34, 11, 37, 13, 16 | RIGHT (34/11 split via T files; 37, 13, 16 as above) | See section 1. 13 and 16 correct by list; c168 and c186 are in the 13 with game-directory lines but unreachable from a player's turn. |
| 45 (0.1 items 2, 3, 6; 6 table) | RIGHT | 34 + 11 = 45 = the 45 distinct c-numbers in section 2. |
| 50 "off or tools-only" | RIGHT | 37 + 13 = 50. |
| "38,000 fewer lines" (6) | RIGHT | 40,613 - 2,537 = 38,076 net, outside tools and docs, .py and data only (tools add 51,385 more, so "fewer" is true only for the part outside tools). |
| "25 fewer switches" (6) | RIGHT | `grep -c 'environ.get("DND_' config.py`: 35 on codex/trial-62, 10 on play/faults (`git show play/faults:config.py`), difference 25. |
| 0.1 item 2 "every switch at its shipped value" | RIGHT given c209 note | One config switch ships on (config.py:3 ACTION_CONTRACT_DISCOVERY) but only matters after the pilot (see c209). |
| 0.1 item 5 "Features c100 to c171 arrived as one commit" | NOT CHECKABLE | Not in my brief; not checked. |
| "2,400-line difference in the turn" (6) | NOT CHECKED | Needs scenes/world.py diff only; not part of the counts I was given. |

## Every WRONG and CLOSE, and what the report should say

WRONG: none.

CLOSE:
1. Section 1, "297 of their files new tests": say "292 new test files (297 new files in tools/sim; 314 new .py and data files under tools)".
2. Section 1 tools-only row, c168: one tagged function in a game directory (llm/runtime.py:502-520, `attach()`), called only by tools. Say "no code a player's turn reaches" rather than "no game code".
3. Section 1 tools-only row, c186: nine new files in scenes/ and llm/ carry its tag (inference_frame, inference_trial, purchase_terms, route_policy, choice_reader, contrast_reader, invoice_reader, preview_reader, route_policy_reader); they run only inside `inference_trial.use()` (tools/outcome_adapter.py:199) or behind the c182/c132 keys. Say that, or move c186 to "off".
4. Section 3, c198: not wholly switched. engine/roads.py:59-64, 70-73, 81, 96, 183-185 and scenes/world.py:1089 run for everyone; unchanged results only if every road stop has exactly two links (not shown from shipped data).
5. Section 3, c209: the switch ships ON (config.py:3 `!= "0"`); it is inert unless a campaign was stamped by the c208 pilot. Say "gated by c208's switch".
6. Section 3 closing paragraph: passage_checks has one caller (llm/gateway.py:429), fed by three scenes (combat_scene.py:1327, road_actions.py:450, world.py:4663/4674), not three callers.
7. Section 0.1 item 1 / section 1: the 11 "in part" are not named in section 2; name them (c101, c112, c130, c131, c132, c140, c170, c172, c181, c201, c210 per T1 to T5).
8. Section 3 last row: c187 has two switches (OWNED_ACT_AUTHORITY and OWNED_ACT_SEMANTIC); c176, c195, c197 have no switch of their own and ride the c132/c182 keys; c205 also turns on c204's paths.
