# Stage 0 removal review at acda4371

17 December 2026 · Codex · Report only · Base `origin/main` at `acda43716521a0904ccfe832dc7d48541d3ad503`

**Deleting whole groups in §6.3 order would break dependencies.** A fresh game loads parts of five candidate modules before its first command. Ordinary interpretation imports a “tools only” experiment. The new checker imports the marker implementation. A saved campaign can turn some paths back on with every environment switch cleared. Cutting a provider, its tests and its key in one pass could leave a game that cannot start, lose an ordinary action or hide the regression by removing its detector.

The first runtime cut can still be **c208 and c209 together**, once the treatment of unfinished pilot turns is explicit. Move callers ahead of the market and investigation libraries they use. Isolate **c198** from all other road work. Keep the turn-state checker on for **every** cut. A clean checker result covers only the inputs and invariants it inspected.

[Findings](#findings-in-severity-order) · [Old saves](#what-happens-to-an-old-save) · [New main](#what-landed-since-the-plan) · [Removal slices](#removal-slices-and-merge-evidence) · [Recordings](#recordings-and-prompts) · [Limits](#uncertainty) · [Reference index](#reference-index)

## Scope and decision record

The player outcome is to keep the exact thing, price, person, time and account of the deed across interruption and reopening. The engine owns the change. The reader proposes it. The narrator receives the result and the page can still reject the draft. A pass on the final balance alone cannot establish that chain. See `GOALS.md:10–45,104–138,149,156,161` and [doc 72 §§6–7](../design/72_engine_plan.md).

- I started with the [December 1 review](../design/64_rebuild_handoff.md) at lines 332, 398–417, 762 and 841–847, the December 7 audit and December 9 reader review referenced by the working plan. The two 109-submission arms produced zero playable pilot offers or executions on those inputs. Ordinary actions still ran. That limits the demonstrated benefit of a second reader. It says little about shared infrastructure, deliberate enrollment or which path a different live input would take.
- [The stage 1 baseline](gm_stage1_c153/report.md) and [the room trial](gm_stage2_c154/report.md) show the difference between an implemented rule and a player finding it. A shift or repair could earn a room that survived reopening, yet a blind guest still went without pay or a bed. Preserve that evidence and test normal paid lodging, work and hand-in independently. It does not establish ordinary access to the experimental bargain.
- The owner chose the trial-based tree. [Doc 71](../design/71_two_trees.md) lines 54–65 and 152–175, its T1–T6 surveys and RAW, [S02](../design/70_engine_map/S02_readers.md) lines 336–362 and the December 9 working plan describe historical boundaries. I checked the actual landing tree against them. The [working plan](C:/Users/tstil/Projects/meravia-evidence/2026-12-09_b3_fixes/STAGE0_PLAN.md) used `cbec232` with pending B3 changes. Its order and examples were proposals. No Stage 0 cut is implemented here.
- D28 preserves 34 wholly active and 11 mixed features. D32 keeps c169 gift consent and c202 player-initiated quest search. Preserve c210 rescue, c175 history, c138 outcomes, the ordinary parts of c130–132, c170, c181 and c201. D34 permits repairs on handlers about to move. D36 places Stage 0 after combined B3 and before B5. D37 defers the new hand-in work. The original hand-in must work throughout. See `72_engine_plan.md:47,80–85,1620–1699,1707–1721,3810–3827,3903`. D30's f894–f897 are separate. Their proposed switches/tests and a presumed doc 77 replacement for c187 cannot be counted as landed safeguards here.
- Leaving every switch dormant minimizes immediate risk to experimental saves and preserves easy reruns. It also makes B5 carry extra producers and validators into the first move. The cheaper lasting boundary is to retain the pinned build, inputs and measurements, and keep each ordinary function where its last real caller needs it. An independent read of the order also put consumer checks before deleting providers, kept the paired contract cut first among runtime changes and isolated the road cut. A retained caller, a changed ordinary trace or evidence of a supported enrolled save would narrow or stop the affected cut. No new persistence scheme follows from D36.

## Findings in severity order

### 1. Blocker · Removing supposedly exclusive modules or keys can stop startup, recording or the next ordinary input

In a fresh Python process with the 25 environment keys absent, importing `scenes.world` loaded `engine.journey_clock`, `engine.shared_support`, `scenes.encounter_watch`, `scenes.shared_road` and `scenes.trade_narration`. Importing `tools.turn_items` also loaded `engine.markers`. These are observed imports. Whether a pilot action runs depends on the later guards.

| Failure boundary | What a whole-file or key deletion misses |
|---|---|
| Configuration | `config.py:2–3,5–26,29–30,124` reads the environment on import. c209 defaults **true**, c199 and c200 default to empty strings, the other 22 names default false. `deed_rules_enabled()` is an OR. Deleting one attribute can leave the wrapper, an inverse test, a monkeypatch or a direct subscript faulting on the normal path. |
| World construction and turn input | The encounter mixin supplies ordinary methods. Road, exit and custody modules import their helpers at module level. See `scenes/world.py:48,2455,3754–3759,3848,3865,5158,5172–5175`, `scenes/exit_actions.py:5`, `scenes/road_actions.py:11`, `scenes/custody_return.py:11`. The last two world imports of c186 are reached to choose **ordinary** generation. Removing `inference_trial.py` first can fail before a request reaches the interpreter. The same applies to c162's material import even when its branch is skipped. |
| Data and grammar checks | `engine/data_check.py:271,479,484,623–624,810–821,877,988,1003,1192,1222–1223,1275–1276,1872–1900` reaches contracts, observation, shared support, ferry, folio, placement, declarations, clocks, routines, objects, obligations, combat and market data. `engine/contract_limits.py:6–7` reads contract rules at module load. See also `engine/routines.py:129–134`, `engine/objects.py:336–349`, `engine/obligations.py:217–220`. Remove the retired registration with its last consumer. Leave unrelated validators intact. |
| Prose and task registration | `data/rules/wording.yaml:20–25` names support, voice, camp and time text. `storage/statehash.py:212–238,251–269` walks that split. A dangling wording path can break fingerprinting. Check `data/rules/budget.yaml:17–18,31,40,54,77`, `data/rules/audit_log.yaml:17,36`, `read_trade_passage`, `work_barter_decide` and prepared task/grammar tests. An uncalled prompt can still be registered. |
| Default recording and replay | `engine/recording.py:245–257` reads preview, lodging and three inventory switches even to decide to omit metadata. `tools/rerun.py:58–71,434–437,529–550` restores protocol and shop settings. A missing key can stop a completely ordinary recording. Preserve old protocol defaults. |
| Test runner | `tools/turn_items.py:4,98–124` imports c151 and calls `markers.visible` for disagreeing supports. `tools/turn_state.py:28–34,46,71–79` needs c198-era guest refresh and c200-era `actor.participant`. Losing this import can disable the observation of unrelated failures or fail every checked input. |

### 2. Blocker · Saved state can bypass a disabled switch

The highest-consequence paths are a **stored enrollment**, a **question without nested text**, a **saved place that disappears** and **private facts in retained input outcomes**. The next section traces each to its first failure. The failure can be a crash, a durable relocation, information shown to another viewer or a missing page after an already committed deed. The three checked-in replay starts contain none of the enrollment needed to rule these out.

### 3. High · The proposed single producer and the market-first order both miss callers

1. **D14 has two writers.** `scenes/material_declaration.py:219,337,353–391` and `scenes/object_inspection.py:331` supply `_material_object`. It is read by `scenes/inventory_actions.py:809–811,849–851` and the early routing check in `scenes/shop_actions.py:52–53`. Search the step and any copied step. Remove both producers and all conditional uses atomically. Keep the ordinary deliberate `bound_ref` route at lines 822 and 863, discard delegation and the step's own `_source_clause`. A blanket removal of object binding would send a different article to the mover. No marker is required for B4 to use the clause.
2. **Market and investigation still serve later cuts.** See `scenes/contract_turn.py:7`, `contract_program.py:9`, `contract_dialogue.py:22`, `contract_physical.py:7–8`, `seat_speech.py:2`, `llm/action_occurrences.py:283`, `scenes/compound_routing.py:16,136,253`, `compound_turn.py:274`, `local_journey.py:15–16`, `route_policy.py:6,44`, `scoped_journey.py:5–7`, `support_inference.py:8`, `support_terms.py:5`, `llm/support_reader.py:10`, `scenes/lodging_agreement.py:6` and `agreement_reader.py:437–493`. An off caller can still import its provider. A later test can still select the caller. Remove a caller or keep that provider to its last cut.
3. **The tools are on both sides of the boundary.** `tools/declaration_trial.py:89,298` crosses into support and the inference bench. `llm/declaration_graph.py:11` and `llm/support_axis.py:10` share reader code with c186. `scenes/purchase_proposal.py:33` and `scoped_journey.py:5–7,68` need it too. “All tools last” leaves missing imports. “All tools first” takes the reader away from still-running comparisons.
4. **Old and new placement share state.** `engine/physical_placement.py:10–14,101–122,180–204,341,366,399`, `engine/registered_opening.py:36`, `scenes/placement_play.py:6,102–105` and `engine/features.py:209–229,319–347,523–536` join c201 to c183, c200 and c209. Retire the placement entry and its imports before the ferry and journey providers. Remove the last shared definitions only when the corresponding imports go.

### 4. High · Deleting the evidence can hide a regression

The tagged tests are a reading list. They include negative controls, guest and recovery tests and source-inspection fixtures. Others have no matching ID. The checker is sensitive to the test setup itself. Preserve each ordinary assertion under a surviving test before dropping the pilot case. Compare discovered names and assertions, including tests whose manifests scan source.

## What happens to an old save

**Conditional on the cut.** There is no post-removal executable in this tree. These are the outcomes of deleting the named writers/readers while leaving the cited ordinary code in place. A boot/import failure above can precede all of them. Simply clearing switches on **today's** build gives different results. The early-development decision permits starting fresh across builds. It neither adds a migration nor licenses changing a current-build save during reopen. Do not open a real pilot save to test the predictions.

### Storage survives unevenly

`storage/campaign.py:372–410,448–452,492–500,527–573` opens or migrates the database and reads specific keys and entities. `storage/migrations.py:430–434,455–471` keeps c138 input outcomes at v21 and f867 posting titles at v22. No step purges unknown keys, tables, indexes or pilot rows. `core/models.py:321–340` gives an entity an open string kind and dictionary payload. A row can still be fetched, indexed or seen by a generic scan after the action that made it vanishes. Removing a reader supplies no undo, refund, translation into an ordinary quest or guarantee of safe dismissal.

In contrast, `storage/campaign.py:86,103,740–742,784–817` validates player JSON through a typed model and serializes it on save. If the optional `deed_arrival` field itself is dropped with default extra-value handling, old JSON can still contain it until the row is rewritten. The in-memory player no longer exposes it. The same distinction applies to the per-relationship `declined_work` field and its custom serializer (`npc/models.py:63,70–71`, `storage/campaign.py:1266`). Remove a field while leaving a direct attribute read and the reader can fail. Leaving the field defined preserves it under today's serializer. A migration test would still have to verify this projection.

### Unfinished input is the first dangerous read

`storage/campaign.py:886–923` resolves the global `question` and `pending_question:{who}`, including compound or effect ownership and first-seat fallback. `scenes/world.py:1395–1404,3464–3473` can show the **outer** question again but returns only **data** to the generic clarification path. These five writers save a specialized answer contract without the generic nested `text`.

| ID | Data and writer | Current interception to inspect before removal |
|---|---|---|
| c208 | `action_contract` in `scenes/contract_turn.py:199–206` | Saved enrollment selects the contract turn at `scenes/world.py:2855–2866,2903`. |
| c209 | `action_program` in `scenes/contract_program.py:173–176` | Same dispatch, then the program resumes against saved step evidence. |
| c205 | `prepared_offers` in `scenes/offer_controls.py:93–97` | Offer/deed selection at `scenes/world.py:2868–2881` depends on the current gates. |
| c204 | `quest_handover` in `scenes/quest_handover.py:105–106` | `scenes/world.py:3534–3543` clears first. The answer handler at `quest_handover.py:121–126` can decline when disabled. |
| c182 | `purchase_choice` in `scenes/purchase_declaration.py:732–741` | `scenes/world.py:3544–3557,3603–3614` can consume, repeat or clear the choice even though the verification gate decides whether settlement can proceed. |

**Reproduction at the fallback boundary.** With the pilot interceptors bypassed, I called today's `WorldScene.understand` against an in-memory stand-in returning each of the five outer `clarify` shapes. I used a short “yes” and “No” for each and an interpreter sentinel. All ten reached `KeyError('text')` at `scenes/world.py:3715–3717`. `questions.own_deed` did not classify either answer as a new action (lines 3666–3670). An ordinary nested `text` plus `question` reached the sentinel. Including a nested question alone did not save the purchase case.

The first fault is the continuation handoff before interpretation. No valid new plan, settlement, narrator facts or rejected draft follows that failed read. The enclosing failure/retry paths are `scenes/world.py:2705–2723,2817–2822,2913,2928–2929,1652,1685–1697`. Expect normal crash handling if the exception reaches them. I did not drive the outer loop or observe an exact failure page. Do not promise the question vanishes on retry. A surviving interceptor can still handle it, and a new independent deed can follow another branch.

Other answers carry earlier text and a question, for example `scenes/support_inference.py:240` and `scenes/declaration_question.py:23,39–40`. Without their original guards, a reply can enter ordinary interpretation with earlier words and lose the exact authority or cancellation it used to answer. Check `inspection_choice_actor`, `material_actor`, lodging, `witness_words`, `compound`, `compound_restate` and `place_effect` separately at `scenes/audit_actions.py:327–336`, `scenes/world.py:3558–3566,3615–3666,3715–3724`. Keep the seat selection and ordinary clarification semantics. No evidence says an old affirmative reply should spend money or transfer an item.

### Persistent effects by family

| IDs | With switches cleared today | After losing the relevant reader or cleanup |
|---|---|---|
| c208, c209 | Only new enrollment uses the environment. `storage/campaign.py:324–325,398–409` stores `action_contract_version=1` and discovery, reloads version 1 independently and treats missing discovery as on. `storage/action_programs.py:26–51` installs/uses `action_steps` and its index. `storage/contract_pages.py:7–10,22–39` keeps per-viewer pages. `scenes/world.py:1201–1203,1555–1557`, `scenes/contract_turn.py:218–223` deliver them. | The version, steps, viewer rows and any saved physical changes remain. With all dispatch removed there is no program resume, witness delivery or acknowledgement. Leaving the version check but deleting its imports makes opening an enrolled save fail instead. Old operations still feed c175 through `engine/deed_history.py:7,28–37,63–64,114` and `engine/operation.py:88–101`. Compare actor history and interrupted step identity separately. |
| c208, c209, c200 | `storage/input_outcomes.py:117–126,161–174`, `ui/gui/bridge.py:435,455,527` can pass earlier outcomes back to a screen. `ui/gui/projection.py:13–45` selects the seat, omits world operations, whitelists contract evidence, reduces declaration costs and empties raw rows and deeds. | Deleting those reductions while still serving the old records can forward private witness/draft material or bound lot IDs. A synthetic receipt through today's `public_receipts` lost the private evidence and raw rows/did, the stored input still had them. I observed the protection in the current projection. No player leak was observed. Retain the read-side protection for any old results the host can serve. |
| c198 | `engine/session.py:151–152`, `scenes/world.py:1099–1115`, `scenes/shared_road.py:13–41` rebuild saved road banks before the off-map check. `data/rules/shared_support.yaml:3–9` names both. Presence in the map can make the site active. | If bank restoration goes away and the locations are absent, `scenes/world.py:350–357,1117–1144,1173–1188` selects a valid last rest outside a road stop, otherwise the town behind the character if they had rested, otherwise the start, clears `delve` and saves **each** displaced character on successful opening. The current seat gets the place-gone notice. In a fake map with only the fallback home, today's `stand_read` and `stand_on_map` saved both the Parth and Willowmead bank occupants at home with no delve. This was a missing-map probe. The current restore normally prevents it. Cargo in `support_carrier.data.cargo` does not move back with them (`engine/shared_support.py:118–123,138–171,213–220`). |
| c198, c199, c200, c208 | `storage/campaign.py:726–738` enables versioned player rows for a contract campaign **or any** `shared_support`, `folio_kit` or `ferry` row. See cache invalidation at 529–530, player write at 789–790 and `scenes/world.py:1503–1511,1572,2299`. | Dropping those checks can let a stale seat follow a different refresh/write path. Retaining entity data while losing actor version checks changes concurrency semantics. Preserve c269's `_host_row`, refresh, rollback and live/saved distinctions at `storage/campaign.py:264,322,477–485,740–782,816–817`. Test opposing seats and a retry. The probe did not demonstrate an ordinary overwrite. |
| c200, c201 pilot, c209, c183 | `engine/folio_seal.py:51,75–115`, `engine/ferry_order.py`, `engine/physical_placement.py:101–122,180–204,341,366,399`, `scenes/placement_play.py:102–105`, `engine/features.py:209–229,319–347,503–508,523–536` join closure, position, order, fixtures and saved supports. Some readers accept existing records. Departure also depends on configuration at `scenes/world.py:1164–1172,1778–1820`. | Removal leaves the seal, payment/input consumption, departure/order facts and `physical_item` or `physical_support` data until another rule changes them. No automatic refund, new passage or ordinary equivalent. Access checks may still keep an item out of pickup (`scenes/inventory_actions.py:753–755`) or be lost if removed wholesale. Inspect both sides of a closure and positions after open. |
| c128, c129, c147, c148, c176, c182, c188, c195, c197 and mixed market | Quotes are offer entities, ordinary rooms use `room_until`, and a receipt or answer can also live in an operation, prior page or pending call. `scenes/world.py:4118` runs `engine/obligations.py:163–184`. An offered `shop_quote` beyond expiry **plus** the history window is closed and final rows can be trimmed. | Removing just the YAML family leaves `close → reason → family` at `engine/obligations.py:28–29,94–112` able to raise before moving the row, even with `remember=False`. Removing the quote cleanup too can leave an offered row indefinitely. No automatic purchase or reversal. Current payment, stock, room expiry and ordinary deal card remain separate. I found no independent persistent store for the c176, c188, c195 or c197 reading itself. |
| c154–156 | The `agreement_object` index is created conditionally at `storage/campaign.py:410–413`. Agreement lapse at `engine/obligations.py:165–167` is gated. Agreement terms can point to an object incarnation and the room and work state can already have changed. | Existing index and entries remain. Active ones lose their specialist fulfillment/lapse path, final ones are still subject to general trimming. Deleting just the family has the same lookup hazard **if called**. I reproduced missing-family errors for `shop_quote`, `agreement_offer` and `agreement` by removing only that entry in memory before calling `reason`. Only the quote has the demonstrated ungated trim caller. Keep the ordinary families in `data/rules/obligations.yaml:10–12,15`. |
| c157, c158, c161–164 | `storage/campaign.py:394–396,521–532,575–588` indexes interview contacts even on old data. `engine/features.py:84–125,150–165,554` reads per-actor `observations`, `readings`, `confidence_source`, `private_account`, `record_access` and older `read` clues. With the switch off, an empty `observations` dictionary alone switched tracking on in the probe. | Removing these branches can lose an actor's journal entry, repeat a clue or erase an access distinction. A legacy first-seat fact is no substitute for each reader's grant. Saved `what` and `configured` survive a c162 action (`engine/objects.py:174–191`). Removing only the mutator cannot restore the old description. Recheck privacy and what a second character can actually see. |
| c125, c126, c149–152, c187, c189–191 | `scenes/world.py:717–726` calls `engine/arrival_people.py:116–130` for normal visitors too. Expired `arrival:` NPCs are removed on assignment. `engine/objects.py:161–176,215–217,245–269,290,321–330` reads and displaces marks and anchors. Watch evidence, waiting, ordinary movement and visible results have independent readers. | Deleting visitor maintenance can strand a temporary NPC. Removing displacement can leave a moved object supporting a stale placement. Old location, time, combat, holdings and known facts do not revert. No independent c149, c152, c187, c189 or c191 enrollment ledger found. Preserve existing operation, waiting and page history and compare the next prompt. c190's pending call is special below. |
| c204–206, c170 and c181 pilot halves | `engine/deed_marks.py:12–18,61–62` clears/sets the arrival tuple. `scenes/part_actions.py:702,704,779,781` calls it. Prepared offers and quest handovers live in pending questions. c206 needs a supplied verifier. Compound and place-effect ownership can survive their switches. | Losing the tuple removes a previous-direction hint. A recorded offer cannot authorize a fresh hand-in or another seat's action. The earlier clarification cases apply. Keep the ordinary step, question owner and current ruling protocol. |
| Thirteen tools/test IDs | No extra campaign enrollment found just from using these names. Bench scripts can make real scratch operations, pages, files and reports. c168 and c186 have shared imports. | Historical output files remain. Reproducing their original experiments can require this commit and the original model or input files. A scratch turn they committed has the same data rules as its underlying feature. |

### Already committed, still owed to a player

`engine/operation.py:53–65,77–101`, `storage/campaign.py:991,1035–1056`, `scenes/world.py:1204–1214,1245–1279` and `engine/interpreter_context.py:23–45` separate a saved change from delivery. Recovery filters by actor (untagged goes to the original character), reconstructs price, support and declaration excerpts, and can call `trade_narration.recovered` for a marker receipt. Deleting that function while leaving receipt recovery can raise. Deleting a console method such as c190's `inventory_observation` allows the dynamic `getattr` to skip its call and the operation can still be marked shown. A dropped excerpt can also change the next interpreter request without changing coins. Compare saved calls, actual emitted page, acknowledgement and the following prompt separately. Do not replay a purchase to reconstruct its narration.

## What landed since the plan

| Landed work | Change to the removal test |
|---|---|
| B3 `0d452914`, then B4 c307 `2a9b64f7` (`8b62ae98`, `6918a3aa`, `cbf4b1b2`) | The step's object words, clause provenance, negation, conflicting names, reachable lots and veto of a sibling's item are in the baseline. Check `scenes/inventory_actions.py:101–125,196–295,1963` and `engine/holding.py:86,259–271,330–371`. Retain `_compound` source where applicable, `_source_clause`, `line_read_steps`, item IDs and refusal when no clause belongs to the step. The B4 coordination paragraph is superseded. Do not restore the B3-only finder or introduce D10 pronouns early. |
| c312 `89bdf110` merged at `01e3f260` | `engine/holding.py:303–327`, `scenes/inventory_actions.py:535–546`, `tools/sim/wrong_lot_c312_test.py:52–119`. “I drop the lamp.” with a supplied rope reading is an **interpretation issue**. The engine now refuses substitution if the named thing is missing. A rope moved and correctly narrated would still be an engine binding regression. Check unchanged exact holdings, no successful transfer facts or success page and reopen. Also test lamp oil, a missing bandage and a real rope by a lamp. These distinguish the veto from an overly broad refusal. |
| c313 `646bb09d` merged at `01e3f260` | `engine/items.py:219–225`, `engine/session.py:48–64`, `storage/campaign.py:703–720`, `scenes/inventory_actions.py:174,237,649,675` protect creation and split draws against reserved IDs, live and stored packs, equipment, stash and unexpired ground. Check multiple seats, stream sequence, expiry, reopen, collision then redraw and rollback. The check covers those holders. It creates no global registry and leaves existing duplicates in place. Keep c155's object incarnation distinct from the item UID. |
| c306 `2cd8a186`, c314 `d352a3a8`, c315 `526338bc`, merged at `acda4371` | The test/replay boundary now checks the outermost completed or rolled-back input, separates opening defects from new ones, and attributes a guest fight input to the acting guest. Preserve actor selection, live guest refresh and saved-only comparison. Removing shared map or actor code can break the detector itself. |
| c316–c320 `8a9f6cd9`, `906fb07c`, `eba54a94`, `b4d98f6f`, `8ed4f90b` | Retain distinct IDs in the copied guest (`simlib.py:1136`), restoration of coins with ledger rollback, a committed find before the failed purchase, reacquisition of the actor on each gift attempt (`tools/sim/coin_direction_806_test.py:106,133,151`) and hand-in through the purse (`prepared_talk_485_test.py:114`). These repaired fixtures. Copying older pilot setup can reintroduce the defects even when gameplay has not changed. |

### Should the checker gate each removal?

**Yes, including a tools-only slice.** Keep the checker-enabled integration suite and strict replays for each proposed merge. For a script that never drives a scene, record zero checked inputs for that script and pair it with a retained gameplay control. The checker cannot certify a file deletion by itself.

1. Verify instrumentation first. `simlib.py:41` defaults checking on. `storage/campaign.py:305–315`, `engine/actor.py:425–437`, `scenes/world.py:1470,1530,1614,2848,3483,4435`, `scenes/combat_scene.py:864` select checked paths. `tools/run_suite.py:341,368–378` collects reports and can fail a child that exited zero. `tools/rerun.py:434–435` installs strict mode. Preserve `turn_state_c306`, `turn_items_c306`, `turn_purse_c306`, `turn_warnings_c314` and `guest_turn_c315`. Demonstrate that a seeded new duplicate and an unexplained guest debit still fail.
2. Block on any new fault, failed inspection, unmatched balance/receipt, missing checked actor or loss of intended coverage. `tools/turn_state.py:19–34,38–108` matches opening defects by multiplicity, including duplicate identity, and warns for inherited ones. `tools/turn_items.py:24–124` covers holdings, ground, NPC possessions/stock, carrier cargo, held stock and object state. `tools/turn_purse.py:58–101,110–129,139–220` compares balances and receipts across transaction boundaries. Reconcile warnings by surviving script, actor, input and cause. Explain every change, including a disappearance after dropping a fixture or holder scan. Do not require zero inherited warnings.
3. The [earlier handoff, jobs 4 and 5](https://github.com/treystar3/dnd_ai/blob/7bf3d124/docs/measure/2026-12-13_roadmap_steps_2_to_5_handoff.md) records **997/997**, **76/76**, zero first-seen faults and **1,281 inherited warnings in 60 scripts** for tree `ebc7ecc521050f34f8c518d9a6666b55fac0d68e`, the tree at this base. The counts include repeated observations of the same state. The subsequent warning-cleanup experiment used another tree. These are historical results. This review ran no suite.
4. A balanced transfer of the wrong lot or to the wrong seat, an offsetting pair of errors, a wrong lawful price, missed route, forgotten offer, hidden page, duplicate line or private disclosure can pass. Capture the submitted words and control, actual plan and step source, resolved actor and lot, committed rows and money/time, exact narrator request, draft rejection or acceptance, page actually released, next prompt and reopened state. The first deviation identifies interpretation, engine, handoff or narration. A rejected draft alone is no player-facing error.

### Surviving tests and guards especially easy to lose

Here and below a short test name denotes `tools/sim/<name>_test.py`. Check these alongside the full file index.

| Risk | Evidence and disposition |
|---|---|
| Source counts appear to improve | `tools/purity.py:27–39,66,638–644`, `thing_writes_c269:37–40`, `finder_census_c267:9,132–140` (60, including `typed_trade.py:196`, `audit_actions.py:57`, `compound_turn.py:118`), `actor_632:214–218` (764/61), `acting_character_630:151–161,208`, `owned_state_633:285–287`, `line_patterns_648:135,142–173,195,232–239`. Account for every removed call, writer, reader and exception. Rebuild the expected set from the surviving functions. A changed integer by itself proves little. |
| An ordinary test opens a deleted file | `deal_card_878:1691–1759` scans sources including `material_declaration.py` and checks negative settings. Keep the ordinary no-bypass assertions on remaining routes. `action_limit_c159:17,39–62`, `result_narration_c268:10,57–71` (ActionOutcome), `lot_actions_c273:225,306,486–492`, `phone_pane_clarity_c296:12–14,44–75`, `console_bytes_579:117` and `page_words_848:640` also reach candidate code, flags or event names. |
| Setup silently stops testing the real defect | `holding_move_c269:10,97–138` uses folio/placement. `reopened_item_ids_c313:10,243–252` exercises the 16-digit stash path. `turn_items_c306:12,49,185–201` uses placement and marker state. Preserve the collision, stale move, mismatched support and owner tests with realistic surviving fixtures. Never make a checker pass by removing the holder from its census. |
| Pilot file contains the off comparison | Keep or move the ordinary assertions in `feature_observation_c157:43,70,107–109`, `bystander_witness_c158:77–131`, `private_record_c158:176,239`, `inspection_focus_c161:43,74`, `keeper_account_c164:211,226`, `audit_ware_c156:54–55`, `shared_actor_c198:97–112`, `shared_road_c198:80`, `combat_position_c149:46,97`, `journey_clock_c152:64`, `seller_knowledge_c188:78` and `spoken_destination_c183:128`. Keep c163's harmless-detail/refusal distinction at `prose_materiality_c163:59–75`. |
| Shared harness sets old flags | `road_rescue_c210:20–29,331–345` sets 23 gates off and unsets two. `road_default_check_c210:16` and other rescue scripts import the harness. Remove each retired name only when the branch goes. Keep `condition_needs`, ordinary road controls and the material observer. `gift_handover_c169` imports `transfer_shadow`. Preserve the real source, recipient, refusal and reopened state before that helper goes. |

## Recordings and prompts

I inspected the tracked recording files and opened the seven SQLite fixtures read-only and immutable. None of the starts showed pilot enrollment or the distinctive pilot-only state identifiers scanned. No replay was executed.

| Under `data/replay/sessions/` | Start | Inputs | Recorded calls | Relevant shared text |
|---|---|---:|---:|---|
| `stub_short/` | v22 | 41 | 101 | `calls.jsonl:20,22,39,41,55,58,61` carries `current_quarry`. |
| `stub_party/` | v22 | 15 | 86 | Ordinary seat and room data. No matching pilot request. |
| `stub_fight/` | v22 | 20 | 62 | `calls.jsonl:4,54` carries `current_quarry`. Combat prose mentioning markers is not a c151 placement. |
| **Total** | | **76** | **249** | The three recordings cannot test an enrolled reopen. |

The three `start.db` files and `data/replay/saves_v16/{stub_short,stub_party,stub_fight,world_script}.db` include ordinary `room_until`. Keep it. The session metadata names `cbec232b`. Computed data and wording hash prefixes `dd9b63956099` and `6e2021bc3200` matched the three recordings on this tree. `storage/statehash.py:20–36,51` hashes specified state including key/value and entity rows. It excludes operational/presentation history and unlisted tables such as pilot pages and program steps. Matching that hash cannot prove page delivery, private projection or step identity.

Check `data/replay/interp_cases.yaml:1579` separately for ordinary f828 zone wording. It is a reader case. The compressed fixture search found no distinctive pilot enrollment or command switch. For example `c131-2-1`-style combat IDs in `tools/sim/fixtures/moves_814.json.gz` are instance IDs. Keep historical source lists such as `docs/measure/62_trial/base-files.sha256` as evidence of their own build.

The index covers embedded prompt modules as whole files. Additional surfaces to compare are the interpreter's recent-page excerpts, NPC and seller context, world and combat prompts, model contracts, grammar checks and the gateway. Preserve the exact default system and user messages, evidence, allowed replies, call order, retry and fallback. Compare recorded input, calls and arguments, committed rows, emitted lines, state and fight results. If YAML retirement alone changes a fingerprint, attribute the changed keys and compare replay bodies and combat fixtures before any restamp under the rebless procedure. No recording change belongs in this review.

### Prompt and schema locations that cross the cuts

A feature can change a shared model call without owning a new task name. The numbers below locate prompt definitions, schema builders or submission sites. The full files and their upstream users appear again under the IDs. Capture the actual arguments on the baseline, including when no extra model call is made.

| Family | Check these inputs and outputs |
|---|---|
| c208, c209 | `llm/action_reading.py:74,405` with `llm/action_occurrences.py:44`, `scenes/contract_dialogue.py:159,204` and `scenes/contract_ruling.py:78,120`. Verify ordinary `interpret_action`, speech and rulings after both contracts and their budgets go. |
| c128, c129, c147, c148, c176, c182, c188, c195, c197 | `scenes/typed_market.py:190,447,551,609,794,972`, `work_barter.py:293,366`, `checkout_choice.py:37`, `purchase_declaration.py:317,696,710`, `trade_narration.py:45,60,75,228,376`, `world.py:4843–4864,6152–6154`. Compare the typed audit, seller catalog, displayed price in prior context, outcome and gesture check, rejected reading and fallback with the ordinary deal's actual facts. |
| c157, c158, c161–164 | `scenes/investigation.py:252,282,351,363,369`, `material_declaration.py:162,169,262,275,285,298,339`, `object_inspection.py:125,202,278,354`, `physical_request.py:124,153,168,198,218,250,275`, `witness_confidence.py:44,215`, `witness_publication.py:26,41,111,122,137,165,230,300`. Check evidence passed to the interpreter, audit and canon checks. `world.py:4832–4839` also accepts `deed_evidence` independently of the two configuration tests before publishing and recording the actual line. |
| c154–156 | `scenes/agreement_reader.py:117,144,184,236,245,414,801` can replace the ordinary schema, instructions and system prompt at `scenes/world.py:5130–5137`. Keep the ordinary and encounter baselines distinct. |
| c198–200, c201 trial | `scenes/support_actions.py:63`, `llm/support_axis.py:125,133,138`, `support_reader.py:288,293`, `declaration_graph.py:70,116,253,266,500,504`, `scenes/placement_reading.py:32,76`. `scenes/world.py:3673–3676` calls placement preparation on an ordinary new line. Its first check is the saved registry at `placement_play.py:102–105`. A saved site can change what is offered even after an environment change. |
| c183, c204–206, c170 and c187 | `engine/registered_opening.py:77`, `llm/route_policy_reader.py:53,57,92`, `scenes/journey_sequence.py:80`, `local_journey.py:30,39,176,244`, `llm/deed_reading.py:94`, `offer_selection.py:12,43,56,71,78`, `offer_verification.py:12,33,42`, `scenes/compound_routing.py:56,342,381`, `compound_turn.py:83,190`, `engine/improv_material.py:28,93,97`. Preserve the ordinary guard at `engine/act.py:602,845–859,1157–1159`. It asks c162 whether the source is conditional. |
| c125, c126 and c149–152 | `llm/observation_reading.py:11,45,317,413,471,498`, `scenes/camp_actions.py:296,477–479`, `world.py:5138–5143`, `engine/observation_answers.py:65`, `trail_writer.py:101,118,120`, `combat_position.py:111`, `arrival_people.py:9,37–40,68–75`, `journey_clock.py:73–80` and `engine/passage_facts.py:43–65`. Keep camp's default instructions, quarry context and movement descriptions. Marker display at `engine/markers.py:265` is console output. |
| c189–191 | Inspect the subjects and facts reaching existing calls at `scenes/check_actions.py:67–79,103–105,132`, the pack viewer and interpreter context, and the work/gamble repair before normal dialogue. Their switches can change an existing request or bypass it without adding a model task. |
| Offline and diagnostic requests | `tools/page_helper.py:30,111`, `action_inference.py:195,466`, `evidence_comparison.py:95`, `reader_eval.py:123,141,186–195`, `reader_run.py:41,232`, `reader_train.py:65`, `outcome_adapter.py:122,166`. Follow `llm/choice_reader.py:16,19,69`, `contrast_reader.py:41,44,57,167`, `invoice_reader.py:48,60`, `outcome_reader.py:81,84,95,123`, `preview_reader.py:73,76,89,112`. Keep the distinction between a held-out prediction, an injected reading, and a real player's ordinary prompt. |

## Removal slices and merge evidence

**Each row groups related work.** Where a row specifies separate cuts, apply the evidence requirements to each one. An arrow inside a row gives the internal order. The “keep” column identifies ordinary outcomes or read-side dependencies to carry through that slice. The index below supplies its file list. A mixed ID in parentheses keeps its ordinary behavior. The linked plan's order works for the first pair. After that use incoming imports, including test setup, to choose the next unit. Keep a still-needed helper until its last caller moves. Recompute the index on the actual parent after each merge.

**Before any cut**, record the base tree, effective gates, complete script list and pre-cut positive results in isolated scratch campaigns. For every row compare the exact ordinary turn record described above, then interrupt before and after commit, retry the same control and reopen as both seats for lasting changes. Require surviving import and startup/config validation, the enabled checker, a reconciled test inventory, the full suite on the proposed integration tree and all three strict recordings. These are future merge requirements. The extra evidence below is specific to the slice. A difference on an ordinary path stops that cut at the first changed input, writer, prompt or page. Keep an actual fault repair separate from the retirement.

| Order and IDs | Remove together or isolate, and what to keep | Additional evidence before merging |
|---|---|---|
| 1 · c208 + c209 | One unit. The reader, discovery, planner, program, steps, seats, grammar, page delivery and two keys are mutually dependent. Preserve ordinary interpretation, actor-specific records, private filtering, real presence and ordinary reply paths. Inspect `engine/presence.py:119–130`, `npc/life.py:253,499`, `scenes/pastime_actions.py:25,87` and `engine/objects.py:114–126`. | Start clean, then compare synthetic version 1 with discovery false, true and absent. Check an interrupted multi-step turn, stale choice, two viewers and an undelivered page. Show no extra turn, repeat debit or private witness detail. Capture the intended disposition of unsupported pilot saves before distributing this cut. |
| 2 · c124 + c203 | Independent leaf cases. The First Domino prebuild and displayed map/shop comparison may go together. Neither owns the live map, price panel or ordinary act rule. | Confirm no surviving command/test imports them, compare discovery totals and retain archived input/output. Open the ordinary map and shop and compare what is displayed with the engine's current data. |
| 3 · c166 → c165 + c167 → c153 | Retire the transfer shadow before the page helper and its bound-citation mode. Keep the evidence pack while `tools/action_inference.py` imports it. Finish c153 after row 5. Keep the historical offline study reproducible. | Move c169's dependency first. Exercise an accepted and refused gift, exact lots, both seats and reopen. Check archived source-hidden cards and citations remain interpretable from the pinned revision. |
| 4 · c168 alone | Remove only the retired attachment experiment and coverage case. Keep `llm/runtime.py:502–520` and its live clients in `tools/runtime_cli.py:116`, `road_rescue_live.py:722` and `relief_game_check.py:421`. | Test missing/broken attachment reporting with a stub. Preserve ordinary attach, server/slots and rescue-tool checks. A broken attachment must not count as an assessed page. |
| 5 · c192 + c193, then c185 + c194 + c196 | Two merges. Freeze reader cases, targets and artifact provenance first. Retire `tools/declaration_trial.py` and associated bench entry/test dependencies with the c185 bench before retiring its listed-price and conditional-wait adapters. Take only unused tool portions of c186 here. Finish c153. | Check the reader fixture and historical invocation chain, declaration/support comparison imports, no purchase on a price inquiry, no wait on an unmet condition, real scratch-checkout recovery and ordinary fallback. Run surviving tools' import/argument checks. Retain c186 runtime readers still needed below. |
| 6 · c206 → c205 + c204 | One deed/offer unit with the verifier first. `scenes/deed_first.py:112,130` imports and calls the review function even when no verifier is installed. Preserve ordinary guild, payer, selection, direction and conversation paths at `scenes/world.py:2471,2487,4078,5917,5928`, `guild_actions.py:730–732`, `inventory_actions.py:1272–1273,1428–1429`. Retire stale GUI offers at `ui/gui/web/game_panes.js:316–319` only. | Run `contract_goods_676` and `handin_payer_691`. Drive one selected lot through the ordinary issuer, reward, completion, released result and reopen. Repeat the old control. Check both answer shapes, ordinary quest-site search, movement back to the previous part and B4/c312's no-substitution case. |
| 7 · (c170) alone | Remove only `COMPOUND_ROUTING` authority and its trial dispatch before cutting its providers. Preserve ordinary multi-action sequencing, scoped clauses, source selection, custody, questions, interruption and return of the right lot. `scenes/world.py:3533,3565` still imports and calls the helpers. | `compound_custody_c170`, `by_name_c307`, `lot_actions_c273`, `wrong_lot_c312`, `gift_handover_c169`. Use drop then look, two items with a shared modifier, a negation, a withheld sibling and a two-character pending reply. Check rows, minutes and exactly one page per result. |
| 8 · (c201) placement portion alone | Disconnect physical trial enrollment, authored demo sites and imports in both directions with c183/c200. Retain live object and marker cleanup, normal improvised act checks, rescue restrictions, c313 fixture behavior and any saved-reader dependency still needed. D24 defers placing. The ordinary verb guard stays until 4b. | Test unreachable object, unsuccessful closure, moved anchor, refusal with no debit, and a surviving placement-shaped row in the checker. Reopen a stash with a reserved 16-digit UID. Show that a failed act leaves nothing shut. |
| 9 · c200 alone | Remove the declaration graph and effect trial, order, ferry and seal enrollment only after the placement and contract callers have gone. Preserve `engine/actor.py:520–525`, guest refresh, projection and independent actor binding. | Compare saved closed/open folio, pending choice, interrupted ferry/spend and actor versus bystander. Check unavailable fixtures, departure once, private receipts, unchanged holdings after refusal and the reopened-ID test. |
| 10 · c199 alone | Remove support-axis readers, terms, trial and publication before their physical site. Keep c198's existing consequences until row 11. Keep ordinary non-support speech and recipient-specific notes. | Check two seats, ambiguous and cancelled reply, wrong actor, retry of a committed support action and next-page context. Compare the ordinary road rescue and passage before removing physical state. |
| 11 · c198 alone | Separate the pilot banks and carriers from **ordinary** stop geometry. Preserve endpoint filtering, link repair, departure cost, normal relocation, row freshness and c210 rescue. Compare `engine/roads.py:28–29,40–44,182–185`, `scenes/world.py:5601–5666`, `road_actions.py:40–93,174,229,266,284`, `exit_actions.py:189,202`, `engine/road_rescue.py:33–39`. | For each shipped stop compare endpoint IDs and distances, both directions, an intermediate stop, alternate path, stranded traveler, wait, rescue, departure and reopening. Run `road_default_check_c210`, `road_rescue_c210`, `road_relief_write_c210` plus two saved banks, carrier cargo, concurrent guest and failed rollback. Require an explanation for any relocation. |
| 12 · c183 alone | Remove the five journey authorities as one family after the placement cross-imports and the c186 contrast-reader dependency are broken. Keep ordinary move, spoken mention, clock, saved route and the actor's own context. `engine/act.py:862–876,930,1152` also reaches the registered opening. | Show a mentioned destination does not trigger travel on the baseline, a real move still does, travel after waiting spends the correct minutes, and a refused opening or route leaves geometry intact. Compare off-control travel, interrupted arrival and a guest conversation. |
| 13 · c191 alone | Retire the spoken commitment veto before barter. In `scenes/plan_repairs.py:232,245` the **negative** tests enable ordinary gamble and job repairs. Keep both and their negation checks. | Compare offered work, a question, a refusal, a wager, unrelated talk and a second clause. Verify speaker, funds, job, time and subsequent memory. |
| 14 · c154 + c155 + c156 | Retire agreement and objective enrollment, agreement-specific room gates and audit proposal as a unit before barter. Keep real paid rooms, guest-specific expiry, work/deal obligations, ordinary audit intent and object identity. `storage/campaign.py:538–546` supplies `engine/objects.py:103–114` with **instance**. See `engine/holding.py:384–388,566–569`. Do not fold it into agreement `incarnation`. | `obligations_481`, ordinary room sleep and held-room cases, `audit_ware_c156`, repair → move → reopen, two guests with different checkouts, interrupted work, offer expiry, wait crossing checkout and the ordinary quest panel (`ui/gui/web/game_panes.js:662–664`). |
| 15 · c187 alone, (c181) separately | Detach only the owned-act and semantic trials. Retain c201's method/scope checks, c181's question ownership and recorded ruling protocol. `engine/act_object_scope.py:5,27`, `engine/act_outcome.py:4,42,51–52,82–84` use c162 and c187 helpers. `engine/improv_material.py:54–62` reads `data/rules/inventory.yaml:33` for ordinary motion words. Preserve those dependencies before any market/inspection cleanup. | A body gesture with no inventory change, using something really carried, absent item, rejected effect, no change of holder on failed placement, independent guest clarification and historical protocol replay. No new preview question or presumed f899 behavior. |
| 16 · c147 with (c130), then the market below | Retire the in-kind proposal/consent path and `_work_bargain` first. Keep paid work, ordinary offer terms and the actual reward. The work and agreement readers share calls. Keep current refusal memory behavior. | Exercise immediate start versus an inquiry, an offered job refused, a changed task, and real payout once. Compare `work_consent_c147:177`, ordinary wages, `work_actions.py:95,132–138,261–265` and NPC state. |
| 17 · c182 + c197 as an isolated pair | Remove the verifier, shadow, tender, quote and proposal references together with their incoming calls. c197 supplies cap/total and handoff logic. Keep `storage/material_writes.py` for travel, waiting and aid at `scenes/world.py:1768–1788,1867–1868`. Keep `storage/campaign.py:674,746–787,848–856,1152–1162` for seat-specific story and talk. | Run the continuous two-lot case below, unsupported choice and expired quote, same seller with a changed price, declined fee, separately funded guest, wrong recipient, failed debit/rollback, payment and rescue observer. Check `purchase_writes_c182`, `coin_direction_806`, `turn_purse_c306`. Compare each price **and** total. |
| 18 · c188 + c195 + c176 with the remaining typed-market callers | Trim product-fact and displayed-price reading and separate-deed authorization before deleting their underlying readers. Preserve ordinary seller answers, duplicate-buy prevention and step ownership. Inspect `scenes/world.py:6017,6064,6100,6152`, `scenes/audit_actions.py:183–185`, `scenes/inference_frame.py:69,135`, `tools/reader_eval.py:97,105`. Keep any still-used types until row 19. | Ask the price with no order, follow a rejected seller draft, change the posted price and request two independent deeds. Record exact price evidence, refusal without purchase and genuine repeat orders. Verify who heard the answer and whose money changed. |
| 19 · c128 + c129 + c148 with (c131, c132) | Retire typed parsing, trade-only prose and stay outcome together. Keep the ordinary Buy action, stock, room note, real `fulfill_ware`, sales ahead and deal settlement at `scenes/shop_actions.py:383–402,846–857,1345–1383`, GUI `game_panes.js:60`. Preserve any outstanding recovery/return rendering at `scenes/custody_return.py:11,196,356` and `scenes/world.py:1263,1365,4406–4411,4721–4722,4843–4864,7057`. Distinguish the gated merchant gift at `world.py:3987–4005`, `inventory_actions.py:1222–1249` from c169. | Repeat the full continuous deal and stale card, normal Buy, a typed sale, mount with insufficient money, a room payment, custody return/refusal and a resumed receipt. Check `deal_card_878`, `deal_change_901`, `result_narration_c268`, phone shop and meal tests. Preserve the ordinary fallback on failed narration. |
| 20 · c186 residual alone | Remove any remaining readers and context manager after all surviving clients have switched to their existing default arm. Strip incoming dependencies from c186 **at each earlier provider cut**, including `llm/contrast_reader.py:12`, `choice_reader.py:9`, `invoice_reader.py:26`, `scenes/inference_frame.py:3`, `tools/checkout_recovery.py:3`. c186 is counted once. | Import the retained runtime and tools in clean processes, compare ordinary interpreter prompt, contract, generation function, answer and fallback. Test isolation across two seats. No ordinary input may need an experimental module to find the default generator. |
| 21 · c162 + c163 | Cut the two marker writers and conditional consumers together after all service callers have gone. Keep c201 method validation, visual description, ordinary object examination and the harmless-detail policy. `engine/world_improv.py:198`, `scenes/world.py:2390,3758,3962` also depend on material helpers. | Search for zero remaining executable `_material_object` references. Compare drop and pickup, deliberately bound discard, unrelated source clause, same-name objects, conditional movement, refused configuration, a soft detail and a contradicted state. A retried or replaced draft is distinct from an incorrect page. |
| 22 · c164 + c158, then c161 + c157 | One coordinated investigation cut with two internal checkpoints. Remove private-account publication before the last shared source reader. Preserve `features.can_observe`, the ordinary clue/journal, c160 position, actor grants and ordinary examination. `scenes/part_actions.py:212–213,362–363,507–520,532,606–640,874–890,963,993–1020,1064` has several distinct guards. Previously discussed evidence still reaches `scenes/investigation.py:318–332` and `witness_confidence.py:143–154` through `world.py:5146–5150,5954–5962`. | A fresh public clue, prior subject, spoken reference, private refusal, bystander, other reader after reopening and an ordinary keeper conversation. Compare `world.py:4833–4837,6021–6064`, `llm/gateway.py:211`, the actual model facts, allowed draft and viewer pages. Keep separate tests for the independent `OBSERVATION_PAGE_TRIAL` flag. |
| 23 · c151 alone | Delete deliberate landmark enrollment and sight branches only. Keep `objects.displace`, ordinary take/drop/break and checker visibility wherever a marker can still be read. Keep its import until the detector no longer relies on it. | Move an anchor, take the marked thing, drop a different lot, reopen, check visibility and demonstrate a contradictory live support still fails `turn_items_c306`. Pair `objects_592` and `holding_move_c269` with the B4 and c313 cases. |
| 24 · c149 + c152, then c150 alone | Two cuts. The combat and travel claim checks feed `llm/gateway.py:429–465` with arrival. Keep the shared passage layer until the last feed goes. Preserve f828 `move_names_zone` (`engine/combat.py:37–39`, `scenes/combat_scene.py:1040–1051,1307–1309`), clock passthrough (`engine/journey_clock.py:73–80`, `scenes/exit_actions.py:165–177`) and c150's ordinary arrival directive and visitors (`engine/arrival_people.py:9,38–40,116–130`, `scenes/road_actions.py:307–311`). | Fight zone choice and guest turn, travel past midnight, arrival description with no visit, active and expired visitors, return to the place and the next look/talk. Compare request, retry count, elapsed time, seen people, state and strict fight replay. |
| 25 · c126 → c125 | Retire composed watch/answer machinery. Preserve the live encounter mixin and c172 repeat restriction. Keep `scenes/encounter_watch.py:7–73,89–108,199,268`, `scenes/camp_actions.py:293–307,473–570`, `engine/clock.py:121,449`, `engine/observation_answers.py:12,361–364`, `llm/contracts.py:671` where needed by ordinary quarry, speech or wait handling. | Compare talk with no addressee, camp and interrupted sleep, quarry inspection and pursuit, repeated watch without fresh evidence, a wait receipt delivered once, and the next prompt. Test `camp_observation_c110`, `quarry_handoff_c171`, `encounter_history_c172`, trail age, hazards and clock. |
| 26 · c189 + c190 | Independent perception/pack switches can share a review. Keep the ordinary speaker/subject fallback in `scenes/check_actions.py:67–79,103–105,132`, ordinary inventory page, saved calls, `ui/console.py:888–912`, `engine/turnlog.py:42,257–258,291` for retained events. | Examine scenery with an earlier speaker, inspect a guest's pack, eat the correct lot, retry after interrupted publication. Check `lot_prompt_c273`, `meal_choice_c273`, console bytes, page words, GUI and the following interpreter's view. |

**Where a cycle crosses rows**, remove the earlier feature's incoming call sites in the same change. For example c182 and c197 import one another through purchase selection. `scenes/typed_market.py:10,325,361,398,650,788`, `scenes/seller_product.py:5` and the inference readers still import market code. Retain a shared type or function through rows 18–20 if its consumer survives. Do not leave a broken intermediate commit. The rows isolate the risky behavior. An ID alone cannot justify deleting a file.

**Continuous deal control.** Start from `deal_card_878`'s `proposed`, `settle_words`, `click` and open-card recovery setup (including lines 717 and 726). Use two distinct lots, open one normal card, close the campaign, reopen with it standing, settle that very card, retry the old control, reopen again. Compare exact lots, recipient, current terms, balances, row count and card state on both trees. Run a stale-price variant. Separate reopen and settlement examples do not demonstrate this sequence. I did not execute it or the issuer cutover in row 6.

**Exit to B5.** D36 is still binding. B4 has landed. [Doc 72 §4.6](../design/72_engine_plan.md) lines 1265–1281 requires Stage 0, c272 integration and its exact-tree suite plus two receipt findings. The reviewed `b0f27cd2` lies outside the ancestry of this base. Show a fact-only row already named by fallback exactly once through two rejected drafts beside payment or watch `found`. Check the shop's `own_receipt` for buying and selling alone and beside an unrelated shown receipt, including offline narration and the next input's outstanding facts. The owner decides any changed standalone purchase page. Keep `receipt_facts_c272` on that build and `budget_data_459`. Inventory still-reachable ground writers and test two successive one-unit splits and their reopened IDs. Leave incoming duplicates, denied-transfer narration and protected pickup to their specified S3/S4/D44 gates. B6 remains independent. Before B5, have a blind player try an ordinary trade, two-step item action and road stop against the reopened state.

## Uncertainty

- Some shared methods are proven imports or reads. Their ordinary **frequency** and whether a real reader reaches every conditional are unknown. Examples include a legacy return refusal in `custody_return`, a saved focus changing an inspection and a pending passage reaching its exact fallback. Treat an unproved gameplay effect as a test target. The line index distinguishes imports from other leads.
- The old-save predictions depend on which read-side protections remain. D36 permits a new campaign. It does not specify the user experience for an unsupported enrolled save, whether such saves are in use or what to do with undelivered private results. A decision to support them would change rows 1, 8–11, 17 and 21–22. Preserve confidentiality for any data still reachable.
- Doc 72 §6.2 retains the page-checking idea offline while §6.3 removes all 13 tool/test IDs. I read that as keeping the studies and the ability to reproduce their old version. If an actively used offline command must remain on main, keep its imports until its owner identifies the retained command. A trained reader remains a later research direction.
- Shared tokens can name unrelated things. For example an ordinary time, stock or quarry prompt is not evidence a pilot was selected. Exact references, imports, shared vocabulary and historical citations have different evidential weight. I cannot infer a deletion count from them.

## What I could not check

- There is no Stage 0 build here to boot, reopen or replay. I did not run the full suite, individual simulation scripts, live model, GUI sessions, a real campaign, an end-to-end post-cut migration, the continuous two-lot deal or the issuer hand-in. No production behavior was edited. The in-memory probes below are narrower than those checks.
- I could not verify external consumers outside this tree, unpublished scratch saves, every possible constructed name or prose paraphrase, the contents of untracked local assets used by other operators, or future code on another branch. Seven binary image/font assets were classified by path only. No claim of exhaustive semantic reachability follows from a text match.
- The exact final script count, post-cut warning list, replay differences and any needed fingerprint changes depend on the eventual patches. None of the historical pass counts are a pass for those patches.

## Reference index

### Jump to a feature

- **Contracts**  [c208](#c208) · [c209](#c209)
- **Market**  [c128](#c128) · [c129](#c129) · [c147](#c147) · [c148](#c148) · [c176](#c176) · [c182](#c182) · [c188](#c188) · [c195](#c195) · [c197](#c197)
- **Investigation**  [c157](#c157) · [c158](#c158) · [c161](#c161) · [c162](#c162) · [c163](#c163) · [c164](#c164)
- **Lodging**  [c154](#c154) · [c155](#c155) · [c156](#c156)
- **Declarations and support**  [c200](#c200) · [c198](#c198) · [c199](#c199)
- **Journey and deed**  [c183](#c183) · [c204](#c204) · [c205](#c205) · [c206](#c206)
- **Smaller switches**  [c125](#c125) · [c126](#c126) · [c149](#c149) · [c150](#c150) · [c151](#c151) · [c152](#c152) · [c187](#c187) · [c189](#c189) · [c190](#c190) · [c191](#c191)
- **Tools and tests**  [c124](#c124) · [c153](#c153) · [c165](#c165) · [c166](#c166) · [c167](#c167) · [c168](#c168) · [c185](#c185) · [c186](#c186) · [c192](#c192) · [c193](#c193) · [c194](#c194) · [c196](#c196) · [c203](#c203)
- **Mixed boundaries kept under D28**  [c130](#c130) · [c131](#c131) · [c132](#c132) · [c170](#c170) · [c181](#c181) · [c201](#c201)

### How to read it

I counted **37 switched features** in the first seven groups and **13 tool/test features** in the eighth. The final six entries are mixed neighbors, counted in the retained 45. Each feature has its own section. A filename may occur under several IDs because both users of a shared implementation must be checked. There is no proposal here to delete every indexed line.

**Reading the locators**

- Paths are relative to the repository at `acda4371`. `Focus files` cover the entire implementation, embedded instructions, schema, data or dedicated test. A whole file may be shared. In those files only imports of the indexed family are called out again. Elsewhere, `^12` marks a top-level Python import, `@74` a nested or conditional import. Unprefixed positions are other matching lines or shared checks. Slashes separate these sets. A filename alone is a file-level hit. The database and compressed-file findings are in [Recordings and prompts](#recordings-and-prompts).
- **Omissions from the touch list** are marked on the paths. `+` means the filename stem was absent from §6, D36 and the linked working plan but present in the older surveys. `++` means it was absent from both sets. No prefix means the stem was already named. This is a conservative word comparison, ignoring case, directory and optional `_test`, expanding the plan's grouped filenames and linked document names. Generic stems such as `world` can over-credit the plan. A named file can still contain a missed caller. The findings and slices identify those cases. A historical citation is a reference to preserve, even where it has a plus.
- Cross-check shared switches once for the entire family. `data/rules/inventory.yaml:13–15` controls typed trading (c132, c128, c129, c147, c148), button binding (c131) and verification (c182). Read both routes for c176, c195 and c197. `SELLER_PRODUCT_FACTS` is independent. `data/rules/voice.yaml:7–8` covers c125 and c126. `combat.yaml:11`, `routines.yaml:13–16`, `objects.yaml:21` and `road.yaml:9` cover c149–152. `config.py:16` covers c154–156, line 23 covers c157, c158 and c161–164, line 24 is a separate publication gate. Each configuration name in the index also has the `DND_` environment spelling. c206 depends on c205 plus an installed verifier. No independent enable key was found for the 13 tool IDs.
- The index is for following incoming references. For example read the c132 index as well as c129 for a typed-trade cut. Read c157 with c158 and c161–164, c154 with c155–156, c186 with c194–197, c201 with c183/c200/c209, and the three passage feeds together. A direct import or data subscript has more weight than an alias, broad survey range or shared state name. A test named for another feature can still be a required control.

### Search and reconciliation

I enumerated **2,415 tracked paths** at the base. I scanned 2,340 text files, inspected seven SQLite dumps via read-only immutable connections and searched 61 decompressed fixtures for distinctive identifiers. The other seven paths were image/font assets. I parsed Python imports including aliases, local imports, mixins and tool entry points. I followed flag names, wrappers and negative checks, dedicated filenames, feature tags and short documented ranges, module and class names, saved fields, intent attributes, operation keys, data paths, model tasks, prompt constructors, GUI commands, source tests and recording keys. The locators also include shared callers and regression checks from the traces above. This static search and targeted follow-up leave runtime branches unexercised. The probes used fresh Python processes with bytecode disabled, environment gates cleared, scratch paths, and process-local guards against writes, SQLite opens, network connections and subprocesses. Those guards were for the function probes only.

| Check on the base | Result | Consequence |
|---|---|---|
| The 25 named configuration gates, one hit per matching Python line, bare names | 125 lines in 28 production files, 174 in 97 tools files | Production matches the plan. Tools were 173 in 96. `tools/sim/lot_actions_c273_test.py:486–492` sets `DEED_FIRST_TRIAL` for every case, true only for `contract_card`. Removing the attribute breaks even ordinary cases until setup changes. |
| Include the prefixed environment spellings | 125 in 28 and 179 in 100 | The additional paths are `tools/investigation_start.py`, `tools/sim/action_inference_c185_test.py` and `tools/sim/road_rescue_live_cli_c210_test.py`. Dynamic concatenation in rescue setup needs a separate read. |
| Exact `_cNNN_` test filenames among the 37 | 134 files, 18,787 physical lines | Same count as the plan. |
| Same search among the 13 | 30 files, 3,051 lines | `tools/sim/prebuild/first_domino_c124_test.py` is outside the nonrecursive glob in `tools/run_suite.py:506`. Only 163 of the 164 tagged scripts enter the 997-file discovery list that way. Subtracting 163 would lose retained assertions and omit affected scripts under other names. |

The focus list and references below are arranged in the working plan's order for lookup. The recommended merge order is in [Removal slices and merge evidence](#removal-slices-and-merge-evidence).

I checked the index against the base. All 56 ID headings, all 164 tagged scripts and every Python file with a literal reference to a listed configuration name are accounted for. The appendix has 643 distinct paths and 12,777 numbered positions across the ID sections, including 972 import positions checked against Python syntax. Counts repeat shared locations by feature. The `receipt_facts_c272_test.py` prerequisite exists on `b0f27cd2`, outside this base.

### Contracts

#### c208

**Campaign action contracts**  Enrollment is off for new campaigns. A saved version wins on reopen. Inspect the witness page table, actor history, host redaction and world input loop before retiring the reader and schema. `ACTION_CONTRACT_PILOT`.

- **Focus files**  `data/rules/action_contracts.yaml` · `engine/action_contracts.py` · `llm/action_reading.py:^12` · `scenes/contract_dialogue.py:^15` · `scenes/contract_turn.py:^4–5,7–8`
  · `+storage/contract_pages.py` · `tools/sim/action_contract_c208_test.py:^22,24`
- **Imports and uses**  `engine/data_check.py:@479 / 271,484,1275–1276` · `+engine/deed_history.py:@29 / 7,28,33,37,63,69`
  · `llm/action_occurrences.py:@232,251–252 / 235,253,260,267,270,272–273,275,277–278`
  · `scenes/contract_program.py:^7,9 / @20,49,89,263 / 26,35,38,43–44,64,74,77,96,129,175,236,255,272,275,281,299,302,317,326`
  · `scenes/seat_speech.py:^3,5–6 / @26 / 16,18,31,36,43,59,66–68,77,91–92`
  · `scenes/world.py:@1202,1556,1865,2347,2856 / 1201,1203,1395,1400,1519,1555,1557,1753,1788,1796,1802–1803,1864,1866,2346,2352,2356,2358,2855,2861,2868,2878,2899,2903–2904,2908,2921,2923,2936–2937,3464–3465,3472–3473,3666,3715–3716`
  · `storage/campaign.py:@399 / 324–325,398,401–406,726–738`
- **Other code and UI**  `config.py:2` · `++engine/contract_limits.py:6,13,15,17` · `engine/features.py:308,319,342,523` · `engine/objects.py:114,261` · `engine/operation.py:95`
  · `+engine/presence.py:119–120` · `+npc/life.py:246,252–253,498–499,550` · `scenes/contract_physical.py:48,260` · `scenes/contract_ruling.py:106` · `+scenes/pastime_actions.py:25,63,86–87`
  · `+scenes/shop_actions.py:53` · `+simlib.py:41,1136` · `storage/action_programs.py:48,66` · `+storage/input_outcomes.py:117,126,161,174` · `+ui/gui/bridge.py:435,455,527`
  · `ui/gui/projection.py:13,26–27,34–35,43`
- **Data and recordings**  `+data/rules/budget.yaml:17–18`
- **Tests and fixtures**  `tools/sim/action_program_c209_test.py:^15–16 / 38–39,52,83,85,111,132` · `+tools/sim/contract_deed_history_c209_test.py:^9–10 / 21,46,49,73,81`
  · `+tools/sim/contract_lineage_c209_test.py:^10 / 32–33,59` · `++tools/sim/contract_physical_c209_test.py:@236 / 44,97,239,262–263,273,277,287,289–290,296,309`
  · `+tools/sim/contract_reading_c209_test.py:^14 / 16,40–41` · `+tools/sim/contract_ruling_c209_test.py:@93,141 / 28,96,116,133–134,144,161` · `++tools/sim/exact_placement_c209_test.py:42`
  · `tools/sim/road_rescue_c210_test.py:21` · `++tools/sim/seat_speech_c209_test.py:^14,17 / 45,57,59,61,65,74,83,89,91,95` · `+tools/sim/take_contract_c209_test.py:30`
- **Other tools**  `tools/rerun.py:434–435`
- **Documents and evidence**  `++docs/design/00_start_here.md:181` · `++docs/design/00_start_here/D3.md:27` · `++docs/design/00_start_here/FC_front.md:5,140`
  · `++docs/design/61_action_contract_build_plan.md:3,7,21,60,135,231,237` · `docs/design/64_rebuild_handoff.md:414,454,486` · `+docs/design/64_rebuild_handoff/A_codex_docs.md:245,254,476`
  · `++docs/design/64_rebuild_handoff/C_engine_map.md:54,117,157,212,246` · `++docs/design/64_rebuild_handoff/D_codex_design_rounds.md:294,300–301,332,378,383,385,390,411,480,483,524,531,535`
  · `++docs/design/66_things_taken_and_made/A_code_survey.md:102,225,231` · `++docs/design/66_things_taken_and_made/B_records_survey.md:153,165` · `++docs/design/70_engine_map/FC_A.md:11,23`
  · `++docs/design/70_engine_map/FC_B.md:61,107` · `++docs/design/70_engine_map/S01_turn.md:39,44,63,69,91–92,259,262,264,320,433,454,740–741,835,837,905`
  · `docs/design/70_engine_map/S02_readers.md:57,91,99,329,346,373,423,471–472,482` · `++docs/design/70_engine_map/S03_things.md:317–318`
  · `++docs/design/70_engine_map/S05_improvised_and_world.md:40–41,570` · `++docs/design/70_engine_map/S07_several_players.md:29,69,152–153,294,322,465,621`
  · `+docs/design/70_engine_map/S08_history.md:336,359,432,570,577,580,604,606–607` · `++docs/design/70_engine_map/S09_prior_audits.md:43,128`
  · `++docs/design/70_engine_map/S10_model_calls.md:63,83,133,158,185–186,200,288,644,668` · `docs/design/71_two_trees.md:49,166` · `+docs/design/71_two_trees/FC1.md:38`
  · `+docs/design/71_two_trees/FC3.md:15,99–100,136` · `+docs/design/71_two_trees/RAW.md:104–105,112,128,140,170,200,204,230,238,276,292,300,359,379,440,587`
  · `docs/design/71_two_trees/T1.md:24,26,196` · `+docs/design/71_two_trees/T2.md:27,30` · `+docs/design/71_two_trees/T3.md:49,54,114` · `+docs/design/71_two_trees/T4.md:29,66`
  · `+docs/design/71_two_trees/T5.md:1,16,24,27–28,33,68,70` · `docs/design/71_two_trees/T6.md:7,15–16,30,51` · `docs/design/72_engine_plan.md:943,1660,1670,3163`
  · `++docs/design/72_engine_plan/FC_P1.md:16` · `++docs/design/72_engine_plan/FC_P2.md:43–44` · `++docs/design/72_engine_plan/FC_Q2.md:125`
  · `++docs/design/72_engine_plan/PATHS_PARTS.md:58,80,119–120,133–134` · `++docs/design/72_engine_plan/PATHS_STANDING.md:361,363–364,441,443,459,467,477,529`
  · `++docs/design/72_engine_plan/PATHS_THINGS.md:29,31–32,60,80,119` · `++docs/design/72_engine_plan/R1.md:67`
  · `++docs/design/72b_b2_to_b5_amended/S_MOVE.md:573,584,633,674,726,877,1043,1961,1963` · `++docs/design/72b_b2_to_b5_amended/S_OUT.md:436,462–464,821,1365`
  · `++docs/design/73_first_unfamiliar_action/FC_DRAFT.md:61` · `++docs/design/73_first_unfamiliar_action/RUN_CODE.md:123`
  · `++docs/measure/62_trial/base-files.sha256:88,686,887,949,953,1050,1139` · `++docs/measure/62_trial/c0-review.md:38` · `+docs/measure/62_trial/c0.md:29,43,54`
  · `++docs/measure/62_trial/fresh-cases-check-a.md:25`

#### c209

**Discovery and action programs**  Discovery defaults on inside c208. Steps, ordinal evidence, stamps and physical changes survive enrollment. Keep ordinary station and location facts. `ACTION_CONTRACT_DISCOVERY`.

- **Focus files**  `engine/action_planner.py:^10` · `++engine/contract_limits.py` · `llm/action_occurrences.py:^11` · `scenes/contract_physical.py:^9–10`
  · `scenes/contract_program.py:^8,10–11 / @55,71,79,88,209,231,250,293,305,308` · `scenes/contract_ruling.py:@16,129` · `scenes/seat_speech.py` · `storage/action_programs.py`
  · `+tools/sim/action_planner_c209_test.py:^7` · `tools/sim/action_program_c209_test.py:@72,89,106` · `+tools/sim/contract_deed_history_c209_test.py:^10`
  · `+tools/sim/contract_lineage_c209_test.py:^11–12` · `++tools/sim/contract_physical_c209_test.py:@27,63,215,235–236` · `+tools/sim/contract_reading_c209_test.py`
  · `+tools/sim/contract_ruling_c209_test.py:@27,94,142` · `++tools/sim/contract_source_alignment_c209_test.py` · `++tools/sim/exact_placement_c209_test.py:^12`
  · `++tools/sim/seat_speech_c209_test.py:^16` · `+tools/sim/take_contract_c209_test.py:^8–9`
- **Imports and uses**  `engine/action_contracts.py:@112,125,127 / 117,128,136–137` · `engine/data_check.py:@1275 / 271,479,484,1276`
  · `llm/action_reading.py:^13 / @377,391 / 48,286,291–292,379,392,400,405,408` · `scenes/contract_turn.py:@71,143 / 8,32,37,39,74,76,100,145,167,182,191,219,223`
  · `scenes/world.py:@2351 / 1395,1400,2346,2350,2352,2358,2899,2921,2923,2936,3464–3465,3472–3473,3666,3715–3716`
  · `storage/campaign.py:@407 / 325,399,401,403,406,409,886,889,896,900,903,905,922`
- **Other code and UI**  `config.py:3` · `+engine/deed_history.py:7,33,63,69,114` · `engine/features.py:209,227,322,344–345,347,523,533` · `engine/objects.py:117–119,126,164,168,217,250,261,324`
  · `engine/physical_placement.py:68,71–74,77,102–103,109–110,137,151,154,162,176,181,184,187,192,196,199,204,209,224,248,266,271,277,283,287,334–335,396` · `engine/registered_opening.py:35`
  · `+scenes/inventory_actions.py:753` · `+scenes/placement_play.py:97` · `+scenes/shop_actions.py:53` · `+storage/contract_pages.py:8,16–17,27,33,39`
  · `+storage/input_outcomes.py:117,126,161,174` · `+ui/gui/bridge.py:435,455,527` · `ui/gui/projection.py:13,26–27,35,43`
- **Data and recordings**  `data/rules/action_contracts.yaml:1,3` · `+data/rules/budget.yaml:17` · `data/rules/physical_placement.yaml:27–28,37,39–40`
- **Tests and fixtures**  `tools/sim/action_contract_c208_test.py:24,192,196,203–204,381,387,393,399,431,435,438,536,567,572` · `+tools/sim/physical_placement_c201_test.py:37`
  · `++tools/sim/placement_pilot_c201_test.py:13` · `tools/sim/road_rescue_c210_test.py:21` · `++tools/sim/turn_items_c306_test.py:130`
- **Other tools**  `++tools/purity.py:39` · `tools/rerun.py:434–435` · `++tools/turn_items.py:98–99,102–103,111–112,118,121–123`
- **Documents and evidence**  `++docs/design/00_start_here.md:181` · `++docs/design/00_start_here/D3.md:27,76` · `++docs/design/00_start_here/FC_front.md:25,140`
  · `++docs/design/61_action_contract_build_plan.md:5,7,9,11,13,60` · `++docs/design/62_conditions_and_triggers_trial.md:4,36,50,365` · `++docs/design/62a_codex_trial_brief.md:30,43`
  · `docs/design/64_rebuild_handoff.md:136,239,328–332,342,356,362,393,395,414,454,483,486,571,757,762,786,841,844`
  · `+docs/design/64_rebuild_handoff/A_codex_docs.md:17,20,25–26,245,251,254–256,263,310–312,330,332,341,420,426,434,437,439,441,476,478,484,551–552,560–561,565,588–590`
  · `++docs/design/64_rebuild_handoff/C_engine_map.md:157` · `++docs/design/64_rebuild_handoff/E_handoff_check.md:161`
  · `++docs/design/66_things_taken_and_made/A_code_survey.md:4,74,102,161,228,231` · `++docs/design/66_things_taken_and_made/B_records_survey.md:5,48–50,153,161,165–166`
  · `++docs/design/66_things_taken_and_made/C_build_survey.md:57,263` · `++docs/design/66_things_taken_and_made/D_fact_check_of_first_draft.md:23,40`
  · `++docs/design/68_step1_things_held_one_way/S1_custody.md:73,341` · `docs/design/70_engine_map.md:124,508` · `++docs/design/70_engine_map/FC_A.md:25,38,78`
  · `++docs/design/70_engine_map/S01_turn.md:91,229,259,262,320,433,454` · `docs/design/70_engine_map/S02_readers.md:327–328,344,346,371,374,392–393,482`
  · `++docs/design/70_engine_map/S03_things.md:35–36,74,262,270,319,355–356,394,396` · `++docs/design/70_engine_map/S04_lasting_facts.md:257`
  · `++docs/design/70_engine_map/S05_improvised_and_world.md:37,40,334,341,343,570–571,613` · `++docs/design/70_engine_map/S07_several_players.md:31,69,153,160,293–294,322,388–389,480,621`
  · `+docs/design/70_engine_map/S08_history.md:338,356,361,410,429–431,608,661,669` · `++docs/design/70_engine_map/S09_prior_audits.md:43,128`
  · `++docs/design/70_engine_map/S10_model_calls.md:132,187,288,625–626` · `docs/design/71_two_trees.md:23,49,166,190` · `+docs/design/71_two_trees/FC2.md:6,17,51,86`
  · `+docs/design/71_two_trees/FC3.md:15,100,123,136` · `+docs/design/71_two_trees/RAW.md:105,118,135,141,148,162,176,197,227,233,253,282,292,300,335,379,441,588`
  · `+docs/design/71_two_trees/T2.md:27` · `+docs/design/71_two_trees/T3.md:49,94` · `+docs/design/71_two_trees/T4.md:27,33,77` · `+docs/design/71_two_trees/T5.md:1,3,17,19–20,24,27–28,33,68,70`
  · `docs/design/71_two_trees/T6.md:9,15,30` · `docs/design/72_engine_plan.md:943,956,1660,1670,2165,2351,2542,3163` · `++docs/design/72_engine_plan/FC_P2.md:43–44,48,130`
  · `++docs/design/72_engine_plan/FC_Q2.md:72,124–125` · `++docs/design/72_engine_plan/FC_Q3.md:49,51,336,391` · `++docs/design/72_engine_plan/FC_Q4.md:31,163`
  · `++docs/design/72_engine_plan/PATHS_PARTS.md:78,119–120,133,164,168,170` · `++docs/design/72_engine_plan/PATHS_STANDING.md:52,348,360,440,442–443,460,466`
  · `++docs/design/72_engine_plan/PATHS_THINGS.md:45,80,82,91,108,119,129–130,132,189,191` · `++docs/design/72b_b2_to_b5_amended.md:523` · `++docs/design/72b_b2_to_b5_amended/FC_A.md:208–209`
  · `++docs/design/72b_b2_to_b5_amended/FC_C.md:128` · `++docs/design/72b_b2_to_b5_amended/R_B3.md:65` · `++docs/design/72b_b2_to_b5_amended/S_MOVE.md:587–589,607,662,674,763,1373,1420`
  · `++docs/design/72b_b2_to_b5_amended/S_OUT.md:1366` · `++docs/design/73_first_unfamiliar_action/FC_DRAFT.md:61–62,65–67,81,121,127,130`
  · `++docs/design/73_first_unfamiliar_action/FC_DRAFT2.md:109` · `++docs/design/73_first_unfamiliar_action/RUN_CODE.md:123,151,154,158,162,380` · `++docs/design/76_deal_card.md:103–104`
  · `docs/design/77_engine_fault_fixes.md:611` · `++docs/measure/62_trial/base-files.sha256:687,717,886,950–952,1014,1048,1050,1142–1143,1284,1286–1290,1368,1892,1974`
  · `+docs/measure/62_trial/c0.md:13,29,54,66,68,71,75` · `++docs/measure/62_trial/c1-live.md:27,42` · `++docs/measure/62_trial/fresh-cases-check-a.md:23`
  · `++docs/measure/62_trial/fresh-cases-check-b.md:35,39` · `++docs/measure/62_trial/handoff-claude.md:12` · `++docs/measure/62_trial/options-estimate.md:25`

### Market

#### c128

**Trade results and publication**  The typed path is off. Default imports, ActionOutcome type checks, marker recovery, ordinary narration tests and motion vocabulary still refer to its data and code.

- **Focus files**  `+scenes/trade_narration.py` · `+tools/sim/trade_funds_c128_test.py:^8` · `+tools/sim/trade_publication_c128_test.py:^8`
- **Imports and uses**  `llm/action_reading.py:@174,194 / 177,260` · `+llm/contrast_reader.py:^12 / 162` · `+llm/invoice_reader.py:@26 / 32` · `llm/support_reader.py:^10 / 151`
  · `scenes/compound_routing.py:@231 / 246` · `scenes/contract_dialogue.py:^22 / 118` · `+scenes/custody_return.py:^11 / 196,356` · `+scenes/inference_frame.py:^3 / 58,81`
  · `scenes/lodging_agreement.py:^6 / 368–370` · `+scenes/mount_actions.py:^4 / 121` · `scenes/purchase_declaration.py:^12 / 74,177,687,695–696,710,725,734,769`
  · `scenes/purchase_reference.py:^6 / 29` · `scenes/purchase_terms.py:^6 / 9,34,154` · `+scenes/shop_actions.py:^12 / 316–317,360,391,397,459,500,1296`
  · `+scenes/spoken_commitment.py:@49,98 / 50,100` · `scenes/support_terms.py:^5 / 36` · `scenes/typed_market.py:^13 / 237,367,372,425,456,591,603,605,794,867,869–870,972,985,998`
  · `scenes/work_actions.py:@133 / 139` · `+scenes/work_barter.py:^13 / 287–288,292`
  · `scenes/world.py:^41 / @7056 / 1204,1206–1208,1245,1248–1251,1254,1260,1263,1265,1279,1365,2028,2032,2035,4406,4411,4721–4722,4843,4851,4853,4856,4864,6501,7057`
- **Other code and UI**  `engine/actor.py:207` · `engine/data_check.py:1875,1879,1889` · `+engine/improv_material.py:55` · `+engine/interpreter_context.py:23,32–33`
  · `+engine/purchase_writes.py:145` · `engine/recording.py:251–252` · `+engine/telling.py:72,82` · `+scenes/check_actions.py:74` · `++storage/statehash.py:212,238,251,269`
- **Data and recordings**  `+data/rules/audit_log.yaml:17` · `+data/rules/budget.yaml:40,77` · `data/rules/inventory.yaml:17–69`
- **Tests and fixtures**  `++tools/sim/agreement_topic_c156_test.py:^8 / 57` · `+tools/sim/compound_turn_c170_test.py:@115 / 119` · `+tools/sim/line_patterns_648_test.py:167`
  · `++tools/sim/lodging_room_use_c154_test.py:^9 / 75,77,141` · `++tools/sim/lodging_speaker_c154_test.py:^8 / 39,88,94,106` · `++tools/sim/outcome_passage_c132_test.py:^7 / 41,59`
  · `++tools/sim/result_narration_c268_test.py:^10 / 57,59,64,67,71` · `+tools/sim/stay_outcome_c148_test.py:^7 / 44–46,56,84,92,94,96–97,99,101–102,104`
  · `++tools/sim/telling_memory_761_test.py:329,332` · `++tools/sim/trade_narration_c132_test.py:^58 / 60`
- **Other tools**  `tools/rerun.py:536`
- **Documents and evidence**  `++docs/design/54_game_master_build_plan.md:25,160` · `++docs/design/64_rebuild_handoff/C_engine_map.md:106,123` · `++docs/design/69_step2_result_first.md:746`
  · `++docs/design/69_step2_result_first/R4_build_reader.md:134,287,294` · `++docs/design/69_step2_result_first/R4_quality_reader.md:251`
  · `++docs/design/69_step2_result_first/S2_telling.md:34,61,107–108,128–129,173,359` · `++docs/design/70_engine_map/FC_B.md:84,97` · `++docs/design/70_engine_map/S01_turn.md:551`
  · `docs/design/70_engine_map/S02_readers.md:78` · `++docs/design/70_engine_map/S03_things.md:311,353,425` · `++docs/design/70_engine_map/S05_improvised_and_world.md:458`
  · `++docs/design/70_engine_map/S06_record_and_page.md:30,112,115,226,241,252,268,387,411,485,487,520,535–536,676,682–683,686,727` · `+docs/design/70_engine_map/S08_history.md:360`
  · `++docs/design/70_engine_map/S10_model_calls.md:93,108,231,263,293,501,679` · `docs/design/71_two_trees.md:46,159` · `+docs/design/71_two_trees/FC3.md:15,66`
  · `+docs/design/71_two_trees/RAW.md:33,47,69,79,93,131,280,359,507` · `+docs/design/71_two_trees/T2.md:1,30–32,34,43,74` · `+docs/design/71_two_trees/T3.md:17,70–71`
  · `+docs/design/71_two_trees/T4.md:34` · `+docs/design/71_two_trees/T5.md:10,14,16,27` · `docs/design/72_engine_plan.md:713,746` · `++docs/design/72_engine_plan/FC_P1.md:51,78`
  · `++docs/design/72_engine_plan/FC_Q4.md:56,59,179` · `++docs/design/72_engine_plan/R1.md:42,44,47–48,119,178` · `++docs/design/72b_b2_to_b5_amended.md:160,231`
  · `docs/design/72b_b2_to_b5_amended/CHECKS.md:125` · `++docs/design/72b_b2_to_b5_amended/FC_B.md:90` · `++docs/design/72b_b2_to_b5_amended/FC_D.md:18,20,96,193–194,208`
  · `++docs/design/72b_b2_to_b5_amended/FC_REVIEW2.md:14` · `++docs/design/72b_b2_to_b5_amended/FC_RUN.md:23` · `++docs/design/72b_b2_to_b5_amended/RUN_CODE.md:10,551`
  · `++docs/design/72b_b2_to_b5_amended/R_B2B4.md:25` · `++docs/design/72b_b2_to_b5_amended/S_MOVE.md:1824`
  · `++docs/design/72b_b2_to_b5_amended/S_OUT.md:180,184,187,345,350,369,398,404,406,409,417,441,512,524,1128,1277,1368` · `++docs/design/72c_build_sheet.md:93,188`
  · `++docs/design/76a_deal_card_step1.md:178` · `++docs/measure/62_trial/base-files.sha256:1027,1997,2001` · `++docs/measure/62_trial/fresh-cases-check-b.md:66`

#### c129

**Trade language**  Uses the typed market family. The trade parser, conditional clauses and merchant gift reader have other importing domains. Keep ordinary custody, sale and compound behavior.

- **Focus files**  `+engine/typed_trade.py` · `scenes/typed_market.py:^10` · `+tools/sim/market_language_c129_test.py`
- **Imports and uses**  `+engine/purchase_writes.py:^7 / @68,91 / 39,69,99–102` · `+llm/contrast_reader.py:^9 / 73,75,137` · `scenes/agreement_reader.py:@437,467 / 440,468`
  · `+scenes/checkout_choice.py:^7 / 23` · `+scenes/checkout_tender.py:^4 / 40,51` · `scenes/compound_turn.py:@274 / 279,307` · `scenes/counter_occurrence.py:^5,7 / 34,46,49,53,68–69,82,88`
  · `+scenes/inference_frame.py:^2–3 / 12,15,54,76,78–79,99,106–107` · `+scenes/inventory_actions.py:@1224 / 1017,1215,1222,1232,1241,1247,1276,1287,1471,1508`
  · `scenes/purchase_declaration.py:^9,12 / 54,68,76,88,101,152,165,340,413,415,445,462,464,476,480,499,546,554,560,593–594,602,608,613–614,628,643–644,675,677,681–682,690,692,702,704,708–709,715,723,764–765`
  · `scenes/purchase_proposal.py:^5–6 / 11,15,30,44,94–95` · `scenes/purchase_reference.py:^5 / 47–48` · `scenes/purchase_terms.py:^5 / 95` · `+scenes/seller_product.py:^4 / 20,28`
  · `+scenes/shop_actions.py:@1285,1359,1387–1388 / 1287–1288,1295,1360,1396,1400,1404,1406` · `+scenes/trade_narration.py:@191 / 201` · `+scenes/work_barter.py:^10 / 175,239,333`
  · `scenes/world.py:@932,2405,2893,3880,3892,3989,6018,6101,6495 / 933,2408,2894,3883,3893,3992,3996,4003–4004,6019,6102,6496`
- **Other code and UI**  `engine/recording.py:251–252` · `+scenes/custody_give.py:129`
- **Data and recordings**  `data/rules/inventory.yaml:13`
- **Tests and fixtures**  `tools/sim/compound_custody_c170_test.py:122` · `++tools/sim/compound_domains_c170_test.py:87` · `++tools/sim/inference_frame_c186_test.py:^10,12 / 39–40,42–43`
  · `++tools/sim/invoice_concession_c186_test.py:^10,12 / 27–28,49` · `+tools/sim/line_patterns_648_test.py:161,170` · `+tools/sim/listed_price_c194_test.py:^10 / @45 / 44,46–47`
  · `++tools/sim/market_deeds_c176_test.py:^10 / 144–145,148–149,153` · `++tools/sim/market_telling_c182_test.py:^8 / 46` · `++tools/sim/phone_pane_clarity_c296_test.py:^12,14 / 45,49,52`
  · `++tools/sim/posted_checkout_c186_test.py:^8,10 / 40–41,83` · `++tools/sim/purchase_dispatch_c182_test.py:^9 / 85,109` · `++tools/sim/purchase_handoff_c197_test.py:^8,10 / 168–169,204–205`
  · `++tools/sim/purchase_pane_c182_test.py:^9–10 / 51,75,77,94` · `++tools/sim/purchase_quote_c182_test.py:^10 / 242,278,281` · `++tools/sim/purchase_writes_c182_test.py:^8 / 14`
  · `+tools/sim/stay_outcome_c148_test.py:^6–7 / 79,87–88,90` · `++tools/sim/typed_trade_c132_test.py:^6 / 19–20,24,31,40,68,72,81–86,88–90,92–95,98,103–108`
- **Other tools**  `++tools/checkout_recovery.py:^2 / 10,50,72` · `tools/posted_checkout.py:^5,7 / 25,31,71,99,118,133,146,162`
- **Documents and evidence**  `++docs/design/54_game_master_build_plan.md:77,137` · `++docs/design/59_deeds_and_earned_rewards.md:24,26,213,260,262`
  · `++docs/design/64_rebuild_handoff/C_engine_map.md:41,64,212` · `++docs/design/68_step1_things_held_one_way/S1_custody.md:234,594` · `++docs/design/69_step2_result_first/S2_telling.md:403`
  · `++docs/design/70_engine_map/FC_A.md:57` · `++docs/design/70_engine_map/FC_B.md:84` · `++docs/design/70_engine_map/S01_turn.md:271–272,312,314,735,844,847,906`
  · `docs/design/70_engine_map/S02_readers.md:66,141,319,355,357,435,466` · `++docs/design/70_engine_map/S03_things.md:95,118,148,299,309,329,371,401,406,408–409,413,423`
  · `++docs/design/70_engine_map/S04_lasting_facts.md:227,248` · `++docs/design/70_engine_map/S07_several_players.md:161` · `+docs/design/70_engine_map/S08_history.md:327,354,460`
  · `++docs/design/70_engine_map/S10_model_calls.md:59,143,155,197` · `docs/design/71_two_trees.md:46,159` · `+docs/design/71_two_trees/FC3.md:15,30,67,69,87,91`
  · `+docs/design/71_two_trees/RAW.md:34,47,69,73,79,93,113,143,508` · `docs/design/71_two_trees/T1.md:26` · `+docs/design/71_two_trees/T2.md:1,30–32,34,43,74`
  · `+docs/design/71_two_trees/T3.md:17,67,70–71,94` · `+docs/design/71_two_trees/T4.md:21–22,27–29,34,40` · `+docs/design/71_two_trees/T5.md:13–14,16`
  · `++docs/design/72_engine_plan/FC_P1.md:29` · `++docs/design/72_engine_plan/FC_P2.md:33` · `++docs/design/72_engine_plan/PATHS_THINGS.md:136,274`
  · `++docs/design/72b_b2_to_b5_amended/S_MOVE.md:1654` · `++docs/design/76_deal_card.md:49` · `++docs/design/76a_deal_card_step1.md:264`
  · `++docs/measure/62_trial/base-files.sha256:871,1030,1577` · `docs/measure/gm_stage1_c153/report.md:33`

#### c147

**Work proposal and consent**  Shares c130 work barter and the typed gate. Keep the ordinary work offer, matching task, wages and the current relationship serializer.

- **Focus files**  `+scenes/work_barter.py` · `++tools/sim/work_consent_c147_test.py:^7`
- **Imports and uses**  `scenes/agreement_reader.py:@438,474,493 / 439–440,479,481,494,509–510,512` · `scenes/lodging_agreement.py:^6 / 38,46,58,108,112,210,226,260,274,277,279`
  · `+scenes/spoken_commitment.py:@103 / 104` · `scenes/work_actions.py:@95,261,265 / 99–100,262,266–268` · `scenes/world.py:@3880,3991 / 2419,3884,3990,3993,5964,6073`
- **Other code and UI**  `engine/data_check.py:1896` · `engine/recording.py:251–252` · `+npc/life.py:608,633` · `+npc/models.py:63,70–71` · `+npc/prompts.py:119–120,233–234`
  · `scenes/contract_dialogue.py:201` · `+scenes/custody_return.py:173,179,217` · `+scenes/shop_actions.py:53` · `scenes/typed_market.py:320,339,813` · `+scenes/witness_publication.py:346,362`
- **Data and recordings**  `+data/rules/audit_log.yaml:36` · `+data/rules/budget.yaml:31,54` · `data/rules/inventory.yaml:13` · `data/rules/work.yaml:13`
- **Tests and fixtures**  `++tools/sim/coin_direction_806_test.py:106,133,151` · `+tools/sim/line_patterns_648_test.py:169`
  · `+tools/sim/wage_agreement_c101_test.py:54,58,60,64,66,68,70,72,74,76` · `+tools/sim/work_barter_c130_test.py:^158 / 161`
- **Documents and evidence**  `++docs/design/54_game_master_build_plan.md:23,77,131,178` · `++docs/design/54_game_master_build_review.md:14`
  · `+docs/design/64_rebuild_handoff/A_codex_docs.md:127` · `++docs/design/64_rebuild_handoff/C_engine_map.md:64,118,212` · `++docs/design/70_engine_map/FC_B.md:84`
  · `++docs/design/70_engine_map/S01_turn.md:312,426,547` · `docs/design/70_engine_map/S02_readers.md:321,357` · `++docs/design/70_engine_map/S03_things.md:209,309,402`
  · `++docs/design/70_engine_map/S04_lasting_facts.md:222` · `++docs/design/70_engine_map/S07_several_players.md:162,565` · `+docs/design/70_engine_map/S08_history.md:357`
  · `++docs/design/70_engine_map/S10_model_calls.md:117,220,262,290,651` · `docs/design/71_two_trees.md:159` · `+docs/design/71_two_trees/FC3.md:15,68`
  · `+docs/design/71_two_trees/RAW.md:35,46,53,121,526` · `+docs/design/71_two_trees/T2.md:27,30–32` · `+docs/design/71_two_trees/T3.md:1,16,23,65–67,94,100,138,143,157`
  · `+docs/design/71_two_trees/T5.md:10` · `++docs/design/72_engine_plan/FC_P1.md:31` · `++docs/design/72b_b2_to_b5_amended/S_MOVE.md:1063,1806`
  · `++docs/measure/62_trial/base-files.sha256:1035,2063` · `docs/measure/gm_stage1_c153/report.md:18–19,21`

#### c148

**Stay and room outcome**  The typed receipt is gated. The room deadline, debit, wait, checkout and lodging recovery are shared. See the seven database fixtures in the recording section.

- **Focus files**  `+scenes/trade_narration.py` · `scenes/typed_market.py:^13` · `+tools/sim/stay_outcome_c148_test.py:^7`
- **Imports and uses**  `+engine/purchase_writes.py:@68,91 / 69,99,101–102` · `llm/action_reading.py:@174,194 / 177,260` · `+llm/contrast_reader.py:^12 / 162` · `+llm/invoice_reader.py:@26 / 32`
  · `llm/support_reader.py:^10 / 151` · `scenes/compound_routing.py:@231 / 246` · `scenes/compound_turn.py:@274 / 279` · `scenes/contract_dialogue.py:^22 / 118`
  · `scenes/counter_occurrence.py:^7 / 53,68–69,88` · `+scenes/custody_return.py:^11 / 196,356` · `+scenes/inference_frame.py:^3 / 15,78–79,81,99,107`
  · `scenes/lodging_agreement.py:^6 / 56,204,269,279,305,365,367–371` · `+scenes/mount_actions.py:^4 / 121`
  · `scenes/purchase_declaration.py:^12 / 74,177,340,413,415,445,462,480,546,560,593–594,602,608,613–614,628,675,677,681–682,687,690,692,695–696,702,704,708–710,715,723,725,769`
  · `scenes/purchase_proposal.py:^6 / 30,44,95` · `scenes/purchase_reference.py:^6 / 29` · `scenes/purchase_terms.py:^6 / 9,34,154`
  · `+scenes/shop_actions.py:^12 / @1285,1359,1388 / 314,316,360,391,397,400,422,459,500,1287–1288,1295–1296,1360,1396,1404` · `+scenes/spoken_commitment.py:@49,98 / 50,100`
  · `scenes/support_terms.py:^5 / 36` · `scenes/work_actions.py:@133 / 139–140` · `+scenes/work_barter.py:^13 / 283,286–289,292,348,397,417`
  · `scenes/world.py:^41 / @932,2405,2893,3880,3892,3989,6018,6101,6495,7056 / 933,1204,1206–1208,1245,1248–1251,1254,1260,1263,1265,1279,1365,2408,2894,3883,3893,3992,3996,4003,4406,4411,4721–4722,4843,4851,4853,4856,4864,6019,6102,6490,6496,6501,6969,7004,7057`
- **Other code and UI**  `engine/data_check.py:1892` · `+engine/deed_history.py:75` · `engine/recording.py:251–252` · `scenes/agreement_reader.py:229` · `storage/campaign.py:94`
- **Data and recordings**  `data/rules/inventory.yaml:13,19–21`
- **Tests and fixtures**  `++tools/sim/agreement_topic_c156_test.py:^8 / 53–54,57–58,62,120` · `+tools/sim/compound_turn_c170_test.py:@115 / 119`
  · `++tools/sim/inference_frame_c186_test.py:^12 / 39,42–43` · `+tools/sim/intent_fields_646_test.py:339` · `++tools/sim/invoice_concession_c186_test.py:^12 / 28,49`
  · `+tools/sim/line_patterns_648_test.py:167,170` · `+tools/sim/listed_price_c194_test.py:^10 / 44,46–47` · `++tools/sim/lodging_agreement_c154_test.py:51,104`
  · `++tools/sim/lodging_room_use_c154_test.py:^9 / 52,62,75,77,95,101,126,135,140–141,158` · `++tools/sim/lodging_speaker_c154_test.py:^8 / 37,39,42,62,82,88,90,94–95,102,106`
  · `++tools/sim/market_deeds_c176_test.py:^10 / 144–145,148–149,153` · `++tools/sim/object_work_c155_test.py:201,207` · `++tools/sim/outcome_passage_c132_test.py:^7 / 41,59`
  · `++tools/sim/phone_pane_clarity_c296_test.py:^14 / 45,52` · `++tools/sim/posted_checkout_c186_test.py:^10 / 41,83` · `++tools/sim/purchase_dispatch_c182_test.py:^9 / 85,109`
  · `++tools/sim/purchase_handoff_c197_test.py:^10 / 169,205` · `++tools/sim/purchase_pane_c182_test.py:^10 / 51,77,94` · `++tools/sim/purchase_quote_c182_test.py:^10 / 278,281`
  · `++tools/sim/result_narration_c268_test.py:^10 / 57,59,64,67,71` · `++tools/sim/room_held_730_test.py:49,51` · `++tools/sim/room_sleep_656_test.py:33`
  · `++tools/sim/room_sleep_695_test.py:42` · `++tools/sim/stale_buy_874_test.py:74` · `++tools/sim/told_661_test.py:84` · `+tools/sim/trade_funds_c128_test.py:^8 / 34,38,47`
  · `++tools/sim/trade_narration_c132_test.py:^58 / 60` · `+tools/sim/trade_publication_c128_test.py:^8 / 63–64` · `+tools/sim/work_barter_c130_test.py:236`
- **Other tools**  `tools/action_inference.py:101` · `tools/posted_checkout.py:^7 / 118,133,146`
- **Documents and evidence**  `++docs/design/54_game_master_build_plan.md:25,77,137,160,178` · `++docs/design/59_deeds_and_earned_rewards.md:26,213,260,262`
  · `+docs/design/64_rebuild_handoff/A_codex_docs.md:128` · `++docs/design/64_rebuild_handoff/C_engine_map.md:41,64,212` · `++docs/design/68_step1_things_held_one_way/S1_custody.md:594`
  · `++docs/design/69_step2_result_first.md:746` · `++docs/design/69_step2_result_first/R4_build_reader.md:134,287,294` · `++docs/design/69_step2_result_first/R4_quality_reader.md:251`
  · `++docs/design/69_step2_result_first/S2_telling.md:34,61,107–108,128–129,173,359,403` · `++docs/design/70_engine_map/FC_B.md:84,97`
  · `++docs/design/70_engine_map/S01_turn.md:271–272,312,735,844,847,906` · `docs/design/70_engine_map/S02_readers.md:66,78,141,319,355,357,435,466`
  · `++docs/design/70_engine_map/S03_things.md:95,299,309,311,329,401,413,423,425` · `++docs/design/70_engine_map/S04_lasting_facts.md:109,227,248,549`
  · `++docs/design/70_engine_map/S06_record_and_page.md:30,112,115,226,241,252,268,387,411,485,487,520,535–536,676,682–683,686,727` · `++docs/design/70_engine_map/S07_several_players.md:161`
  · `+docs/design/70_engine_map/S08_history.md:327,354,360,460` · `++docs/design/70_engine_map/S10_model_calls.md:59,93,108,143,155,197,231,501,679` · `docs/design/71_two_trees.md:159`
  · `+docs/design/71_two_trees/FC3.md:15,30,67,69,87,91` · `+docs/design/71_two_trees/RAW.md:33–34,47,69,73,79,93,113,131,527` · `docs/design/71_two_trees/T1.md:26`
  · `+docs/design/71_two_trees/T2.md:30–32,34` · `+docs/design/71_two_trees/T3.md:1,17,67,69–71,138,143,157` · `+docs/design/71_two_trees/T4.md:21–22,27–29,34,40`
  · `+docs/design/71_two_trees/T5.md:10,13–14,16,27` · `docs/design/72_engine_plan.md:713,746` · `++docs/design/72_engine_plan/FC_P1.md:29,51,78` · `++docs/design/72_engine_plan/FC_P2.md:33`
  · `++docs/design/72_engine_plan/FC_Q2.md:80` · `++docs/design/72_engine_plan/FC_Q4.md:56,59` · `++docs/design/72_engine_plan/PATHS_STANDING.md:243`
  · `++docs/design/72_engine_plan/PATHS_THINGS.md:136,274` · `++docs/design/72_engine_plan/R1.md:42,44,48,178` · `++docs/design/72b_b2_to_b5_amended.md:160,231`
  · `++docs/design/72b_b2_to_b5_amended/FC_B.md:90` · `++docs/design/72b_b2_to_b5_amended/FC_D.md:18,193` · `++docs/design/72b_b2_to_b5_amended/FC_REVIEW2.md:14`
  · `++docs/design/72b_b2_to_b5_amended/FC_RUN.md:23` · `++docs/design/72b_b2_to_b5_amended/RUN_CODE.md:10,551` · `++docs/design/72b_b2_to_b5_amended/R_B2B4.md:25`
  · `++docs/design/72b_b2_to_b5_amended/S_OUT.md:345,350,369,398,404,406,409,417,441,524,1128,1277` · `++docs/design/72c_build_sheet.md:188` · `++docs/design/76_deal_card.md:49`
  · `++docs/design/76a_deal_card_step1.md:178` · `++docs/measure/62_trial/base-files.sha256:1027,1030,1948` · `++docs/measure/62_trial/fresh-cases-check-b.md:66`
  · `docs/measure/gm_stage1_c153/report.md:33`

#### c176

**Independent market deeds**  Typed or verified routing scopes repeats. The ordinary audit and the number and order of separate purchases still matter.

- **Focus files**  `scenes/typed_market.py` · `++tools/sim/market_deeds_c176_test.py:^10`
- **Imports and uses**  `+engine/purchase_writes.py:@68,91 / 69,99,101–102` · `scenes/compound_turn.py:@274 / 279` · `scenes/counter_occurrence.py:^7 / 53,68–69,88`
  · `+scenes/inference_frame.py:^3 / 15,78–79,99,107`
  · `scenes/purchase_declaration.py:^12 / 340,413,415,445,457,462,480,546,560,593–594,602,608,613–614,628,675,677,681–682,690,692,702,704,708–709,715,723`
  · `scenes/purchase_proposal.py:^6 / 30,44,95` · `+scenes/shop_actions.py:@1285,1359,1388 / 1287–1288,1295,1360,1396,1404`
  · `scenes/world.py:@932,2405,2893,3880,3892,3989,6018,6101,6495 / 146,933,1806,2342,2408,2894,2922,2924,2931–2932,3882–3883,3886,3893,3992,3996,4003,6019,6102,6496`
- **Other code and UI**  `engine/actor.py:97` · `+engine/intent_audit.py:192,199,340–341,365` · `engine/recording.py:253–254` · `+scenes/audit_actions.py:183,185`
- **Data and recordings**  `data/rules/inventory.yaml:15`
- **Tests and fixtures**  `++tools/sim/inference_frame_c186_test.py:^12 / 39,42–43` · `++tools/sim/invoice_concession_c186_test.py:^12 / 28,49` · `+tools/sim/line_patterns_648_test.py:170`
  · `+tools/sim/listed_price_c194_test.py:^10 / 44,46–47` · `++tools/sim/phone_pane_clarity_c296_test.py:^14 / 45,52` · `++tools/sim/posted_checkout_c186_test.py:^10 / 41,83`
  · `++tools/sim/purchase_dispatch_c182_test.py:^9 / 85,109` · `++tools/sim/purchase_handoff_c197_test.py:^10 / 169,205` · `++tools/sim/purchase_pane_c182_test.py:^10 / 51,77,94`
  · `++tools/sim/purchase_quote_c182_test.py:^10 / 278,281` · `+tools/sim/stay_outcome_c148_test.py:^7 / 79` · `++tools/sim/turn_context_631_test.py:43`
  · `++tools/sim/turn_fields_628_test.py:27,64,104,109,111`
- **Other tools**  `tools/posted_checkout.py:^7 / 118,133,146`
- **Documents and evidence**  `++docs/design/00_start_here.md:179` · `++docs/design/00_start_here/D3.md:24,72` · `++docs/design/00_start_here/FC_front.md:138`
  · `++docs/design/54_game_master_build_plan.md:77,137` · `++docs/design/59_deeds_and_earned_rewards.md:26,163,213,260,262` · `+docs/design/64_rebuild_handoff/A_codex_docs.md:211,215`
  · `++docs/design/64_rebuild_handoff/C_engine_map.md:41,64,212` · `++docs/design/68_step1_things_held_one_way/S1_custody.md:594` · `++docs/design/69_step2_result_first/S2_telling.md:403`
  · `++docs/design/70_engine_map/FC_B.md:84` · `++docs/design/70_engine_map/S01_turn.md:89,271–272,312,657,735,844,847,906`
  · `docs/design/70_engine_map/S02_readers.md:66,141,319,355,357,435,466` · `++docs/design/70_engine_map/S03_things.md:95,299,309,329,401,413,423`
  · `++docs/design/70_engine_map/S04_lasting_facts.md:227,248` · `++docs/design/70_engine_map/S07_several_players.md:161,263,507` · `+docs/design/70_engine_map/S08_history.md:327,354,460`
  · `++docs/design/70_engine_map/S10_model_calls.md:59,143,155,197` · `docs/design/71_two_trees.md:161` · `+docs/design/71_two_trees/FC3.md:15,30,67,69,83,87,91,101,139`
  · `+docs/design/71_two_trees/RAW.md:34,47,69,73,79,93,113,250,555` · `docs/design/71_two_trees/T1.md:26` · `+docs/design/71_two_trees/T2.md:30–31,34`
  · `+docs/design/71_two_trees/T3.md:17,67,70–71` · `+docs/design/71_two_trees/T4.md:21–22,27–29,34,40,47` · `+docs/design/71_two_trees/T5.md:13–14,16` · `docs/design/72_engine_plan.md:1652`
  · `++docs/design/72_engine_plan/FC_P1.md:29` · `++docs/design/72_engine_plan/FC_P2.md:33,122` · `++docs/design/72_engine_plan/PATHS_THINGS.md:136,274` · `++docs/design/76_deal_card.md:49`
  · `++docs/measure/62_trial/base-files.sha256:1030,1576` · `docs/measure/gm_stage1_c153/report.md:33`

#### c182

**Purchase authority and checkout shadow**  The verification data key and diagnostic shadow are distinct. Preserve the road write observer, player slot, per-seat story/talk, unshown calls, real deal card and quote cleanup on reachable records. `CHECKOUT_CHOICE_SHADOW`.

- **Focus files**  `+engine/purchase_writes.py:@68` · `+scenes/checkout_choice.py:^9 / @22` · `+scenes/checkout_tender.py:^5` · `scenes/counter_occurrence.py:^7`
  · `scenes/purchase_declaration.py:^9,12 / @537` · `scenes/purchase_terms.py` · `storage/material_writes.py` · `++tools/sim/checkout_choice_c182_test.py:^10`
  · `++tools/sim/checkout_tender_c182_test.py:^9` · `++tools/sim/counter_occurrence_c182_test.py` · `++tools/sim/custody_topic_c182_test.py` · `++tools/sim/market_selection_c182_test.py:^9`
  · `++tools/sim/market_telling_c182_test.py:^8` · `++tools/sim/payment_purpose_c182_test.py` · `++tools/sim/payment_routing_c182_test.py` · `tools/sim/purchase_authority_c182_test.py`
  · `++tools/sim/purchase_dispatch_c182_test.py:^9` · `++tools/sim/purchase_pane_c182_test.py` · `++tools/sim/purchase_quote_c182_test.py` · `++tools/sim/purchase_writes_c182_test.py:^8`
  · `++tools/sim/seller_arithmetic_c182_test.py` · `++tools/sim/seller_publication_c182_test.py` · `++tools/sim/seller_purpose_c182_test.py` · `++tools/sim/talk_owner_c182_test.py`
- **Imports and uses**  `+llm/choice_reader.py:^9 / 30,58` · `+llm/contrast_reader.py:^12 / 81,83,103,162` · `llm/support_reader.py:^10 / 141` · `scenes/compound_turn.py:@274 / 165,275–276`
  · `scenes/purchase_proposal.py:^6 / @92 / 14,63,73–74,78,85,99,105,108,114,116,119` · `scenes/purchase_reference.py:^6 / 20,28,36–37,70` · `+scenes/seller_product.py:^5 / 59`
  · `+scenes/shop_actions.py:@369,468,1387 / 53,345,359,368,371,458,467,469,849,853,1284,1302,1319,1321,1323–1325,1330,1335,1342,1349,1354,1389–1390,1393,1395,1408,1412,1443`
  · `scenes/typed_market.py:^10 / @325,361,398,788 / 53,55,58,66,69,116,134,136,250–251,267–268,302,327,338,362,368,381,402,404,408,411,419,428,458,472,492,515,569,579,588–589,597,602–603,618,667,683,699,719,735,737,742,746,748,756,760,762,765,791,837,905`
  · `scenes/world.py:@1768,1842,1870,2364,2410,2422,3545,3606,3763,3982 / 934,1204,1206–1208,1245,1248–1251,1254,1260,1263,1265,1279,1508,1616,1746–1747,1769,1772,1788,1793,1797,1807,1839–1840,1845,1849,1852,1856,1874–1876,1878,2028,2032,2035,2269,2300,2363,2365,2406–2407,2409,2411,2421,2423–2424,2625–2626,2630,2858,3544,3546–3547,3551,3604–3605,3608,3610–3612,3762,3767,3830,3890,3981,3983,3985,5805,5965,6016–6017,6019–6020,6064,6088,6099–6100,6499–6500`
- **Other code and UI**  `config.py:22` · `engine/actor.py:215` · `engine/data_check.py:1891,1900` · `+engine/entities.py:200` · `++engine/holding.py:530,533`
  · `+engine/interpreter_context.py:23,32–33` · `engine/obligations.py:28–29,94,97,101,109,111–112,163,165–167,178–184,217–220` · `engine/operation.py:78,94` · `engine/recording.py:245–257`
  · `+engine/typed_trade.py:319` · `+npc/life.py:533,546,553–554,582,619–620` · `+scenes/custody_return.py:216,239,241` · `+scenes/inference_frame.py:8,47,51,58`
  · `+scenes/inventory_actions.py:1848` · `+scenes/trade_narration.py:361` · `+simlib.py:41,1136` · `storage/action_programs.py:45`
  · `storage/campaign.py:316,674–675,746,755–756,764,775,787,848,852,856,1152–1154,1158,1162,1309,1311–1313` · `+storage/input_outcomes.py:122–123` · `++storage/statehash.py:212,238,251,269`
  · `++ui/gui/web/game_panes.js:60`
- **Data and recordings**  `data/rules/inventory.yaml:15,24` · `data/rules/obligations.yaml:12`
- **Tests and fixtures**  `+tools/sim/action_inference_c185_test.py:102` · `++tools/sim/checkout_recovery_c186_test.py:^10 / 42,51,55,79` · `++tools/sim/coin_direction_806_test.py:106,133,151`
  · `++tools/sim/contested_purchase_c179_test.py:78,94,152` · `++tools/sim/contract_physical_c209_test.py:@28 / 31` · `+tools/sim/contract_ruling_c209_test.py:^15 / 65,69`
  · `tools/sim/deal_card_878_test.py:1692,1751` · `++tools/sim/displayed_price_c195_test.py:32,54–55,76,121` · `tools/sim/finder_census_c267_test.py:9,132,140`
  · `++tools/sim/inference_evidence_c185_test.py:18–19` · `++tools/sim/inference_frame_c186_test.py:41,44` · `+tools/sim/inference_isolation_c186_test.py:^12 / 31,104–105,108,113`
  · `++tools/sim/invoice_concession_c186_test.py:30,66,72` · `+tools/sim/invoice_reader_c186_test.py:51,70` · `+tools/sim/line_patterns_648_test.py:162–163,166–167,171`
  · `+tools/sim/listed_price_c194_test.py:37,57–58,63` · `++tools/sim/local_journey_authority_c183_test.py:37` · `++tools/sim/market_click_c131_test.py:29,65`
  · `tools/sim/market_customer_c131_test.py:51,65,81,89,107` · `+tools/sim/market_language_c129_test.py:56,132,136` · `++tools/sim/market_refresh_c131_test.py:51,58,84,106,112`
  · `++tools/sim/market_replay_c131_test.py:38` · `++tools/sim/market_turn_c132_test.py:68,97,115,118` · `tools/sim/outcome_adapter_c186_test.py:38`
  · `++tools/sim/phone_pane_clarity_c296_test.py:44` · `++tools/sim/posted_checkout_c186_test.py:^10 / 61,66,78–79,102` · `++tools/sim/purchase_handoff_c197_test.py:^10 / 34,240`
  · `++tools/sim/reopened_checkout_c185_test.py:9,21,25` · `tools/sim/road_rescue_c210_test.py:24,335` · `++tools/sim/seller_knowledge_c188_test.py:35,77`
  · `++tools/sim/seller_product_fact_c188_test.py:16,60,69` · `++tools/sim/stale_buy_874_test.py:314,318,321` · `++tools/sim/turn_purse_c306_test.py:360`
- **Other tools**  `tools/action_inference.py:107–108,152,155,415–416,419,425,433,448` · `++tools/checkout_recovery.py:^3 / 7,11,23,28–29,65,75` · `tools/outcome_adapter.py:49`
  · `tools/posted_checkout.py:^7 / 33,42,53,56,61,72,124,130,139,177` · `++tools/purity.py:35` · `tools/rerun.py:434–437,531,537–538,550` · `++tools/turn_state.py:31`
- **Documents and evidence**  `++docs/design/00_start_here.md:179` · `++docs/design/00_start_here/D3.md:24,72` · `++docs/design/00_start_here/FC_front.md:138`
  · `++docs/design/59_deeds_and_earned_rewards.md:20,22,70,126,142,144,148,152,154,156,176,279,285` · `++docs/design/61_action_contract_build_plan.md:211`
  · `++docs/design/62a_codex_trial_brief.md:34` · `docs/design/64_rebuild_handoff.md:402` · `+docs/design/64_rebuild_handoff/A_codex_docs.md:212,215,217,225,433,461,471`
  · `++docs/design/64_rebuild_handoff/C_engine_map.md:42,212` · `++docs/design/68_step1_things_held_one_way/S1_custody.md:26,38–39,582,586,593–594,641`
  · `++docs/design/69_step2_result_first/R4_build_reader.md:294` · `++docs/design/69_step2_result_first/S2_telling.md:32,359` · `++docs/design/70_engine_map/FC_B.md:22,38,84`
  · `++docs/design/70_engine_map/S01_turn.md:78,204,271–272,276,278,311,615,745,811,907` · `docs/design/70_engine_map/S02_readers.md:15,66–68,89,113,130,141,355,357,359,369,435`
  · `++docs/design/70_engine_map/S03_things.md:104,182,309,311,329,352,380,388,402,420–421` · `++docs/design/70_engine_map/S04_lasting_facts.md:70,227,571`
  · `++docs/design/70_engine_map/S06_record_and_page.md:219,696` · `++docs/design/70_engine_map/S07_several_players.md:57,77,95,151,154,158,303,526,528–530,557`
  · `+docs/design/70_engine_map/S08_history.md:332,355,357,460` · `++docs/design/70_engine_map/S10_model_calls.md:59,144,155,196–197` · `docs/design/71_two_trees.md:160,209`
  · `+docs/design/71_two_trees/FC2.md:35,42,64` · `+docs/design/71_two_trees/FC3.md:15,30,67,84,101,134,139`
  · `+docs/design/71_two_trees/RAW.md:79,82,93,112–113,116,122,125,131,136,143,152,158,165,237,260,268,279–280,294,300,343,459,561` · `+docs/design/71_two_trees/T2.md:27,30–31,33–34,64–65,73`
  · `+docs/design/71_two_trees/T3.md:70–71,119,126,132,143` · `+docs/design/71_two_trees/T4.md:7,21–22,28–31,33–35,38,40,47` · `+docs/design/71_two_trees/T5.md:10,13–14,16,18,29,54`
  · `docs/design/72_engine_plan.md:1650,1691,2250,2269,2847,3105` · `++docs/design/72_engine_plan/FC_P1.md:38,45` · `++docs/design/72_engine_plan/FC_P2.md:30,44,122`
  · `++docs/design/72_engine_plan/FC_Q2.md:126` · `++docs/design/72_engine_plan/FC_Q3.md:227,267,288` · `++docs/design/72_engine_plan/FC_Q4.md:71–72,85,93,115`
  · `++docs/design/72_engine_plan/PATHS_THINGS.md:136,156,233,270,274` · `++docs/design/72_engine_plan/R1.md:18,81,150,221,229,254` · `++docs/design/72b_b2_to_b5_amended/FC_A.md:101–102,154,214`
  · `++docs/design/72b_b2_to_b5_amended/FC_C.md:107` · `++docs/design/72b_b2_to_b5_amended/R_B3B5.md:65`
  · `++docs/design/72b_b2_to_b5_amended/S_MOVE.md:112,114,485–486,844–845,899,921,1015–1016,1035,1963,2253` · `++docs/design/72b_b2_to_b5_amended/S_OUT.md:180,184,187,509,512,801,820`
  · `++docs/design/73_first_unfamiliar_action/RUN_CODE.md:416` · `++docs/design/75_sale_click_fixes.md:269,305,325` · `++docs/design/76_deal_card.md:49`
  · `++docs/design/76a_deal_card_step1.md:264,599`
  · `++docs/measure/62_trial/base-files.sha256:819,943–944,954,1003,1006,1053,1242,1244,1295,1303,1581–1582,1703–1704,1770–1771,1773–1775,1895,1898–1899,1976`
  · `++docs/measure/62_trial/c0-review.md:41` · `+docs/measure/62_trial/c0.md:38,47` · `++docs/measure/62_trial/fresh-cases-check-a.md:52`

#### c188

**Seller product facts**  A separate switch changes seller evidence after a rejected price. Preserve ordinary NPC product context and inspect which answer was released. `SELLER_PRODUCT_FACTS`.

- **Focus files**  `+scenes/seller_product.py` · `++tools/sim/seller_knowledge_c188_test.py` · `++tools/sim/seller_product_fact_c188_test.py`
- **Imports and uses**  `scenes/typed_market.py:@325,435 / 324,328,434,436` · `scenes/world.py:@6153 / 6016,6019–6020,6064,6088,6099,6152,6154`
- **Other code and UI**  `config.py:21` · `+npc/life.py:533,546,553–554,582,619–620`
- **Tests and fixtures**  `tools/sim/road_rescue_c210_test.py:24`
- **Other tools**  `tools/action_inference.py:434`
- **Documents and evidence**  `++docs/design/00_start_here.md:179` · `++docs/design/00_start_here/FC_front.md:138` · `++docs/design/59_deeds_and_earned_rewards.md:68`
  · `++docs/design/70_engine_map/FC_B.md:84` · `docs/design/70_engine_map/S02_readers.md:355` · `++docs/design/70_engine_map/S03_things.md:265`
  · `++docs/design/70_engine_map/S10_model_calls.md:155` · `docs/design/71_two_trees.md:167` · `+docs/design/71_two_trees/FC3.md:15,87,101`
  · `+docs/design/71_two_trees/RAW.md:84,273,300,458,567` · `+docs/design/71_two_trees/T2.md:31` · `+docs/design/71_two_trees/T4.md:34,38,40,47` · `+docs/design/71_two_trees/T5.md:16`
  · `++docs/design/72_engine_plan/PATHS_STANDING.md:446` · `++docs/measure/62_trial/base-files.sha256:1015,1896–1897` · `+docs/measure/62_trial/c0.md:38`

#### c195

**Displayed price**  Reads posted or prior price evidence through the shared frame. A price answer alone cannot demonstrate permission to buy. Compare real shelf and next-turn excerpts.

- **Focus files**  `+scenes/inference_frame.py` · `++tools/sim/displayed_price_c195_test.py:^10`
- **Imports and uses**  `scenes/purchase_proposal.py:@33 / 34` · `scenes/scoped_journey.py:^7 / 64` · `scenes/typed_market.py:@650 / 158,653`
- **Other code and UI**  `+engine/interpreter_context.py:33,224` · `engine/recording.py:253–254` · `+llm/outcome_reader.py:67,69–71`
  · `+scenes/shop_actions.py:302,324,344,1348,1361,1364,1368,1373,1379`
- **Data and recordings**  `data/rules/inventory.yaml:15`
- **Tests and fixtures**  `++tools/sim/checkout_recovery_c186_test.py:^10 / 35` · `++tools/sim/inference_frame_c186_test.py:^12 / 33,50–51,73,75,78–79`
  · `++tools/sim/inference_objects_c186_test.py:^8 / 39` · `+tools/sim/listed_price_c194_test.py:^10 / 24,40,49` · `++tools/sim/posted_checkout_c186_test.py:^10 / 42,62`
  · `++tools/sim/purchase_dispatch_c182_test.py:87,89–90` · `++tools/sim/purchase_handoff_c197_test.py:^10 / 24,35` · `++tools/sim/purchase_pane_c182_test.py:133`
  · `++tools/sim/route_policy_c186_test.py:^11 / 50` · `tools/sim/scoped_journeys_c183_test.py:^10 / 61`
- **Other tools**  `tools/outcome_adapter.py:@97 / 93,129,185–186` · `tools/posted_checkout.py:88,101` · `tools/reader_eval.py:97,101–102,105`
- **Documents and evidence**  `++docs/design/59_deeds_and_earned_rewards.md:46,50,70` · `++docs/design/66_things_taken_and_made/A_code_survey.md:261`
  · `++docs/design/66_things_taken_and_made/D_fact_check_of_first_draft.md:52` · `++docs/design/68_step1_things_held_one_way.md:244,551,1079`
  · `++docs/design/68_step1_things_held_one_way/S1_custody.md:26` · `docs/design/70_engine_map/S02_readers.md:483` · `++docs/design/70_engine_map/S03_things.md:311`
  · `++docs/design/70_engine_map/S04_lasting_facts.md:228` · `++docs/design/70_engine_map/S07_several_players.md:155,485` · `docs/design/71_two_trees.md:49,161`
  · `+docs/design/71_two_trees/FC3.md:15,30,33,91,101,134,139` · `+docs/design/71_two_trees/RAW.md:82,91,206,574` · `+docs/design/71_two_trees/T2.md:30–31`
  · `+docs/design/71_two_trees/T3.md:119` · `+docs/design/71_two_trees/T4.md:29,35,38` · `+docs/design/71_two_trees/T5.md:1,13–14,16,33,67,70` · `docs/design/72_engine_plan.md:997,2786`
  · `++docs/design/72_engine_plan/FC_P1.md:23,26,86` · `++docs/design/72_engine_plan/FC_P2.md:33` · `++docs/design/72_engine_plan/FC_Q2.md:113`
  · `++docs/design/72_engine_plan/PATHS_STANDING.md:373,544` · `++docs/design/72_engine_plan/PATHS_THINGS.md:86,131,152` · `docs/design/72b_b2_to_b5_amended/RUN.md:222`
  · `++docs/design/72b_b2_to_b5_amended/S_OUT.md:1366` · `++docs/design/75_sale_click_fixes.md:189,258,261,277` · `++docs/measure/62_trial/base-files.sha256:972,1100,1345`

#### c197

**Purchase handoff**  Proposal and tender paths carry disclosed terms, maximum and total into purchase authority. Preserve the real deal total, settlement and retry behavior.

- **Focus files**  `scenes/purchase_proposal.py:^6` · `scenes/purchase_reference.py` · `++tools/sim/purchase_handoff_c197_test.py`
- **Imports and uses**  `scenes/purchase_declaration.py:^13 / 12,58,309,526,605,631,716`
- **Other code and UI**  `engine/recording.py:253–254` · `+llm/choice_reader.py:61,83` · `+llm/contrast_reader.py:106` · `+llm/invoice_reader.py:37,40,44` · `+llm/outcome_reader.py:70,77`
  · `+scenes/checkout_tender.py` · `scenes/counter_occurrence.py:7,29` · `+scenes/inference_frame.py:18,56,83` · `+scenes/shop_actions.py:396` · `+scenes/trade_narration.py:142`
  · `scenes/typed_market.py:545,655`
- **Data and recordings**  `data/rules/inventory.yaml:15`
- **Tests and fixtures**  `+tools/sim/choice_reader_c186_test.py:39,44` · `+tools/sim/contrast_reader_c186_test.py:16,57` · `++tools/sim/displayed_price_c195_test.py:55,57,68`
  · `++tools/sim/inference_frame_c186_test.py:66,70` · `++tools/sim/invoice_concession_c186_test.py:63` · `+tools/sim/invoice_reader_c186_test.py:32` · `+tools/sim/listed_price_c194_test.py:42`
  · `++tools/sim/posted_checkout_c186_test.py:71`
- **Other tools**  `++tools/checkout_recovery.py:79` · `tools/posted_checkout.py:^7 / 53,61,120,175` · `tools/reader_eval.py:103,109,116`
- **Documents and evidence**  `++docs/design/68_step1_things_held_one_way/S1_custody.md:641` · `++docs/design/70_engine_map/FC_B.md:84` · `docs/design/70_engine_map/S02_readers.md:359`
  · `++docs/design/70_engine_map/S03_things.md:311` · `++docs/design/70_engine_map/S07_several_players.md:159,527` · `docs/design/71_two_trees.md:49,161`
  · `+docs/design/71_two_trees/FC3.md:15,30,91–92,101,139` · `+docs/design/71_two_trees/RAW.md:79,93,113,116,131,158,221,257,279,576` · `+docs/design/71_two_trees/T2.md:30–31,73`
  · `+docs/design/71_two_trees/T3.md:71` · `+docs/design/71_two_trees/T4.md:34,38` · `+docs/design/71_two_trees/T5.md:1,10,14,16,27,33,70` · `++docs/design/72_engine_plan/FC_P2.md:33`
  · `++docs/design/72b_b2_to_b5_amended/S_MOVE.md:2257` · `++docs/design/72b_b2_to_b5_amended/S_OUT.md:1367` · `++docs/measure/62_trial/base-files.sha256:944,1004–1005,1772`

### Investigation

#### c157

**Source observations and interviews**  The environment gates new evidence. Presence of observations or earlier discussion can keep a source active. The interpreter imports its schema provider. `INVESTIGATION_EVIDENCE`.

- **Focus files**  `scenes/investigation.py` · `++tools/investigation_start.py` · `++tools/sim/feature_observation_c157_test.py` · `++tools/sim/interview_evidence_c157_test.py:^9`
  · `++tools/sim/interview_play_c157_test.py` · `tools/sim/investigation_start_c157_test.py`
- **Imports and uses**  `scenes/compound_routing.py:^16 / 153,156,203,277` · `scenes/material_declaration.py:^13 / 193,232,239,283,295,311–313,318,325,373`
  · `scenes/object_inspection.py:@71,176 / 72,183`
  · `+scenes/part_actions.py:@362 / 172,174,213,363,373,380,387,434,532,544,687,805,874–875,880,886,889,899,904,907,949,977,980,985,1006,1008–1009,1036,1046,1064,1071`
  · `scenes/physical_request.py:^15 / 107–108` · `scenes/support_inference.py:^8 / 50`
  · `scenes/world.py:@3659,5146,5791,5956 / 1506,3334,3660,3778,4833,5147,5149–5150,5262–5263,5266,5792,5955,5957,5972,6064,6172,7288`
- **Other code and UI**  `config.py:23` · `engine/features.py:84,86,89–91,94–95,97,102,104,106,109,113–115,122,133,138,150,155–157,162,564,567–568` · `+engine/passage_facts.py:59,61`
  · `+scenes/custody_return.py:216` · `+scenes/witness_confidence.py:99–100,102,111,120,148,151,162,170,175` · `storage/campaign.py:395–396,521–525,531–532,575,582–583,586`
- **Tests and fixtures**  `+tools/sim/action_limit_c159_test.py:^17 / 40,42` · `++tools/sim/bystander_witness_c158_test.py:77,79,81,93,115,135` · `++tools/sim/carried_fact_875_test.py:458`
  · `+tools/sim/conditional_prop_c162_test.py:84` · `++tools/sim/confidence_start_c158_test.py:@73 / 52,68,72,75` · `tools/sim/deal_card_878_test.py:451`
  · `+tools/sim/grounded_inspection_c161_test.py:69,76,101,121,123,145` · `++tools/sim/inspection_routing_c161_test.py:46,57,97,105,143` · `+tools/sim/interpreter_context_c160_test.py:121,127`
  · `++tools/sim/keeper_account_c164_test.py:88,99,105,118,153,211,220` · `+tools/sim/line_patterns_648_test.py:152` · `++tools/sim/material_condition_c162_test.py:51`
  · `++tools/sim/material_inspection_c162_test.py:76,101,218,221` · `++tools/sim/material_message_c162_test.py:^11 / 60,199,203` · `+tools/sim/physical_turn_account_c164_test.py:72`
  · `++tools/sim/private_record_c158_test.py:84,94,106,176,193,196` · `++tools/sim/record_denial_c158_test.py:65,89` · `++tools/sim/record_exterior_c158_test.py:66,117,132`
  · `++tools/sim/record_referent_c158_test.py:48,55,74,79` · `tools/sim/road_rescue_c210_test.py:25` · `+tools/sim/support_terms_c199_test.py:64`
  · `++tools/sim/witness_address_c158_test.py:81,92,97,147` · `++tools/sim/witness_page_play_c158_test.py:68,78,98,116`
  · `++tools/sim/witness_ruling_c158_test.py:^13 / 20–21,36,39,52–53,57,62,67,90,109,138,151,183,185,190,195,197,200,205,208–209,212,214,230`
- **Other tools**  `tools/action_inference.py:434`
- **Documents and evidence**  `++docs/design/00_start_here.md:177` · `++docs/design/00_start_here/D3.md:22` · `++docs/design/00_start_here/FC_front.md:136`
  · `++docs/design/57_the_dungeon_master.md:5,33,45,47,95,111,306,347` · `+docs/design/64_rebuild_handoff/A_codex_docs.md:167,176,496,584`
  · `++docs/design/64_rebuild_handoff/C_engine_map.md:128,246` · `++docs/design/66_things_taken_and_made/A_code_survey.md:154,226,234,236`
  · `++docs/design/66_things_taken_and_made/C_build_survey.md:56` · `++docs/design/70_engine_map/S01_turn.md:744` · `docs/design/70_engine_map/S02_readers.md:71–73,131,349,436,484`
  · `++docs/design/70_engine_map/S05_improvised_and_world.md:19–20,573,689` · `++docs/design/70_engine_map/S07_several_players.md:30,33,155,486,632`
  · `+docs/design/70_engine_map/S08_history.md:337,355` · `++docs/design/70_engine_map/S10_model_calls.md:59,149` · `docs/design/71_two_trees.md:164` · `+docs/design/71_two_trees/FC2.md:48`
  · `+docs/design/71_two_trees/FC3.md:15,77–80,82` · `+docs/design/71_two_trees/RAW.md:56–57,61,112,117,125,162,300,460,536` · `+docs/design/71_two_trees/T2.md:34`
  · `+docs/design/71_two_trees/T3.md:1,26–27,30–33,102–103,107–108,122–123,126,138,143,157` · `+docs/design/71_two_trees/T4.md:35` · `+docs/design/71_two_trees/T5.md:18`
  · `docs/design/71_two_trees/T6.md:61` · `docs/design/72_engine_plan.md:1685,3142` · `++docs/design/72_engine_plan/FC_P1.md:23` · `++docs/design/72_engine_plan/FC_P2.md:56`
  · `++docs/design/72_engine_plan/FC_Q2.md:13,49` · `++docs/design/72_engine_plan/PATHS_PARTS.md:29,111,144` · `++docs/design/72_engine_plan/PATHS_STANDING.md:416–418`
  · `++docs/design/72_engine_plan/PATHS_THINGS.md:36,60` · `++docs/design/72_engine_plan/R1.md:225` · `++docs/design/72b_b2_to_b5_amended/S_OUT.md:1370`
  · `++docs/design/75_sale_click_fixes.md:4` · `++docs/design/76a_deal_card_step1.md:91,174,496,621` · `++docs/design/sale_fixes_c247.md:3`
  · `++docs/measure/62_trial/base-files.sha256:976,1082,1384,1516–1518` · `+docs/measure/62_trial/c0.md:39` · `++docs/measure/62_trial/fresh-cases-check-b.md:62`
  · `++docs/measure/62_trial/options-estimate.md:20,71`

#### c158

**Witnesses and private records**  Uses the investigation family. Confidence, readings and actor-specific grants survive, as do listener clarification and access checks. Keep the public/private boundary.

- **Focus files**  `+scenes/witness_publication.py` · `++tools/sim/bystander_witness_c158_test.py` · `++tools/sim/confidence_start_c158_test.py` · `++tools/sim/private_record_c158_test.py`
  · `++tools/sim/record_denial_c158_test.py` · `++tools/sim/record_exterior_c158_test.py` · `++tools/sim/record_referent_c158_test.py` · `++tools/sim/witness_address_c158_test.py`
  · `++tools/sim/witness_page_play_c158_test.py` · `++tools/sim/witness_publication_c158_test.py:^9` · `++tools/sim/witness_ruling_c158_test.py`
- **Imports and uses**
  `+scenes/part_actions.py:@993 / 94,213,263,312,314,322,328,343,380,663,665,682–683,942,946,951,955,959,971–972,991,998,1003–1004,1006,1008,1020,1026,1028,1031–1032,1038,1046`
  · `scenes/world.py:@4836,6005,6021 / 1395,1400,2421,2453,2512,2602,3334,3464–3465,3472–3473,3658,3663,3666,3715–3716,3820–3822,3824,3987,4006,4014,4837,5050,5266,5280,5786,5800,5802,5901,5955,5972,5977,6013,6024,6030,6033–6034,6065`
- **Other code and UI**  `config.py:23` · `engine/actor.py:188` · `engine/features.py:84,86,89,91,94–95,102,104,106,109,113–115,118,122–123,129,150,155–158,162,554,560,564,567`
  · `+llm/gateway.py:211` · `+scenes/audit_actions.py:275,296,306,335` · `scenes/contract_dialogue.py:171,332,334` · `scenes/counter_occurrence.py:21` · `+scenes/custody_return.py:215–216`
  · `+scenes/inference_frame.py:27,119` · `scenes/investigation.py:81,111,179,328,330,413,434–435,438,469,476,480,484,497,524,528,535,537,548–549,576,578`
  · `scenes/material_declaration.py:318,322,325,372,384` · `+scenes/shop_actions.py:53` · `scenes/spoken_destination.py:71`
  · `+scenes/witness_confidence.py:91,99,120,133,150–151,164,170,175,265` · `storage/campaign.py:394–396,521–522,524–525,531,575,586,588`
- **Tests and fixtures**  `++tools/sim/counter_occurrence_c182_test.py:46` · `+tools/sim/grounded_inspection_c161_test.py:76,78–79,98,145,191`
  · `++tools/sim/inference_frame_c186_test.py:37,46,72` · `++tools/sim/inspection_focus_c161_test.py:165` · `++tools/sim/inspection_routing_c161_test.py:57–59,138,145,150,154,160,186`
  · `+tools/sim/interpreter_context_c160_test.py:121,123–124,127` · `++tools/sim/interview_evidence_c157_test.py:18,28,47,63,65,94` · `++tools/sim/interview_play_c157_test.py:61`
  · `tools/sim/investigation_start_c157_test.py:53` · `++tools/sim/keeper_account_c164_test.py:@231 / 99,101–102,105,118,153,160–161,172,202,208,220,223,233,239,242`
  · `+tools/sim/line_patterns_648_test.py:152` · `++tools/sim/material_inspection_c162_test.py:324` · `++tools/sim/material_message_c162_test.py:199`
  · `+tools/sim/physical_turn_account_c164_test.py:^12 / 139,143,146,153,156,159` · `++tools/sim/prepared_offer_turn_c205_test.py:@41 / 48,67` · `++tools/sim/rule_offers_c205_test.py:@120 / 154`
- **Other tools**  `++tools/investigation_start.py:47,58,81,95,98,105,110,113–114`
- **Documents and evidence**  `++docs/design/00_start_here.md:177` · `++docs/design/00_start_here/D3.md:22,72` · `++docs/design/00_start_here/FC_front.md:136`
  · `++docs/design/57_the_dungeon_master.md:5,7,28–31,33,39,109,143,151,306` · `+docs/design/64_rebuild_handoff/A_codex_docs.md:167–168,176,403,496,584`
  · `++docs/design/70_engine_map/S01_turn.md:315` · `++docs/design/70_engine_map/S06_record_and_page.md:414–415,727` · `++docs/design/70_engine_map/S07_several_players.md:282,336,521,564`
  · `+docs/design/70_engine_map/S08_history.md:660` · `++docs/design/70_engine_map/S10_model_calls.md:63,93,156,202,664,680` · `docs/design/71_two_trees.md:164`
  · `+docs/design/71_two_trees/FC3.md:15,78,82` · `+docs/design/71_two_trees/RAW.md:57,61,63,112,114,117,138,162,329,537`
  · `+docs/design/71_two_trees/T3.md:1,26–27,31,33,104,106–107,122–123,126,132,138,143,157` · `+docs/design/71_two_trees/T4.md:35` · `+docs/design/71_two_trees/T5.md:18`
  · `++docs/design/72_engine_plan/PATHS_PARTS.md:29,111,144–145` · `++docs/design/72_engine_plan/PATHS_STANDING.md:346,415,417` · `++docs/design/72b_b2_to_b5_amended/S_MOVE.md:1842`
  · `++docs/design/72b_b2_to_b5_amended/S_OUT.md:1367,1369` · `++docs/measure/62_trial/base-files.sha256:1033,1212,1277,1754,1814–1816,2055–2058`
  · `++docs/measure/62_trial/options-estimate.md:20`

#### c161

**Inspection focus and page check**  The publication switch is separate from investigation. Ordinary input invokes subject and conditional checks. Old observations or a private record can satisfy their guards. `OBSERVATION_PAGE_TRIAL`.

- **Focus files**  `+tools/sim/grounded_inspection_c161_test.py` · `++tools/sim/inspection_focus_c161_test.py` · `++tools/sim/inspection_routing_c161_test.py`
- **Other code and UI**  `config.py:23–24` · `engine/features.py:84,86,89,91,94–95,102,104,106,109,113–115,122,150,155–157,162`
  · `+engine/interpreter_context.py:115–117,119–120,122,147,152–154,168–169,173,176,186–187,190` · `engine/operation.py:63–65,101`
  · `+scenes/audit_actions.py:268–269,272,275,281–282,301–302,304,309,314,316,328–332` · `+scenes/check_actions.py:69,71,82` · `scenes/deed_first.py:189` · `+scenes/inventory_actions.py:809,849`
  · `scenes/object_inspection.py:14,149,164,169,185,245,251,256,266,269,304,347,349`
  · `+scenes/part_actions.py:54,64,69,125,132,147,154,172,181,192–193,203–204,212,220,232,268,292,354–356,358,384–385,396,433,445,479–480,482,485,507–510,515,517,519–520,522,537,562,606–609,612,614,621,629–630,634,640,651,665,871,899,907,948–949,957,961,963–965,977,983,1036`
  · `+scenes/shop_actions.py:52` · `+scenes/witness_confidence.py:257` · `+scenes/witness_publication.py:97,151,202,212`
  · `scenes/world.py:2225–2226,2248,3635–3638,3641,3650–3653,3655,3754–3756,3779,3781,3787–3790,3847–3848,3850,3862,3864,3980,4008,4010–4011,4014–4015,4019,4073,4833–4835,4837,5669,6172,6753`
  · `storage/campaign.py:394–396,521–522,575,588,957,961,984,991–992,1035–1036,1055`
- **Tests and fixtures**  `tools/sim/deal_card_878_test.py:1494,1603,1628` · `++tools/sim/feature_observation_c157_test.py:116` · `++tools/sim/keeper_account_c164_test.py:274`
  · `++tools/sim/material_inspection_c162_test.py:60,76,122,138,141,143,160,271,312,354` · `+tools/sim/physical_turn_account_c164_test.py:38,107,134,148`
  · `tools/sim/road_rescue_c210_test.py:25` · `++tools/sim/witness_address_c158_test.py:169`
- **Other tools**  `tools/action_inference.py:434`
- **Documents and evidence**  `++docs/design/00_start_here.md:177` · `++docs/design/00_start_here/D3.md:22,72` · `++docs/design/00_start_here/FC_front.md:136`
  · `++docs/design/49_starting_gifts/perception-01.md:109` · `++docs/design/52_from_resolved_action_to_player_page.md:76` · `++docs/design/57_the_dungeon_master.md:39,41,43,53,153,308`
  · `++docs/design/59_deeds_and_earned_rewards.md:62,72` · `+docs/design/64_rebuild_handoff/A_codex_docs.md:167,177` · `++docs/design/70_engine_map/S01_turn.md:266–268,315`
  · `docs/design/70_engine_map/S02_readers.md:73,134–135,356,455` · `++docs/design/70_engine_map/S05_improvised_and_world.md:573` · `++docs/design/70_engine_map/S07_several_players.md:495`
  · `++docs/design/70_engine_map/S10_model_calls.md:156` · `docs/design/71_two_trees.md:164` · `+docs/design/71_two_trees/FC3.md:15,79`
  · `+docs/design/71_two_trees/RAW.md:60,112,114,125,132,286,300,461,540` · `+docs/design/71_two_trees/T3.md:1,30,104,108,119,121–122,138,143,157` · `+docs/design/71_two_trees/T4.md:24,41`
  · `+docs/design/71_two_trees/T5.md:18` · `docs/design/72_engine_plan.md:3141` · `++docs/design/72_engine_plan/PATHS_PARTS.md:111` · `++docs/design/72_engine_plan/PATHS_STANDING.md:414–417`
  · `++docs/design/72_engine_plan/PATHS_THINGS.md:138,217,276` · `++docs/design/72_engine_plan/R1.md:225`
  · `++docs/design/72b_b2_to_b5_amended/S_OUT.md:255–256,282,786–788,803,827,878,897,904–905,945–946,965,1356,1402–1403,1423,1428–1430`
  · `++docs/measure/62_trial/base-files.sha256:1455,1506–1507` · `+docs/measure/62_trial/c0.md:39` · `++docs/measure/62_trial/fresh-cases-check-b.md:70`

#### c162

**Physical requests and material objects**  Investigation gates new proposals. Both marker writers, audit questions, method checks and configured appearance have other readers. Keep ordinary clause ownership and remove the marked route together.

- **Focus files**  `scenes/material_declaration.py:@390` · `scenes/object_inspection.py` · `scenes/physical_request.py:^15` · `+tools/sim/conditional_prop_c162_test.py:^13`
  · `++tools/sim/material_condition_c162_test.py` · `++tools/sim/material_inspection_c162_test.py` · `++tools/sim/material_message_c162_test.py`
- **Imports and uses**  `+engine/act_object_scope.py:^5 / 27` · `+engine/act_outcome.py:@82 / 4,42,51–52,83–84` · `+engine/world_improv.py:@198 / 200` · `+scenes/checkout_choice.py:^9 / 50`
  · `scenes/compound_routing.py:@253 / 292,294,315,338` · `scenes/declaration_play.py:@240 / 100,228,242,311` · `scenes/local_journey.py:^16 / 56–58,69,83,150,152,189,204,209,248,313,316`
  · `+scenes/part_actions.py:@355,963 / 54,69,148,176,232,354,356,358,371,445,450,478,509–510,608–609,948,964–965`
  · `scenes/purchase_declaration.py:^12 / 20,131–132,135,187,208,212,382,545,558,656` · `scenes/route_policy.py:^6 / @44 / 34,62,78–79,108,110–111`
  · `+scenes/spoken_commitment.py:^8 / 76,111–113` · `scenes/support_terms.py:^5 / 21` · `scenes/typed_market.py:@187,709 / 203–204,208,713`
  · `scenes/world.py:@2390,3636,3644,3758,3779,3962,3967 / 2415,2421,2428,2453–2454,2512,2602,3635,3637–3638,3641,3643,3645–3647,3652–3653,3781,3783,3785,3787–3788,3790,3818,3825,3832,3868,3885,3911,3951,3963–3964,3966,3968,3987,4833,4835,4837,5266,5280,5786,5800,5802,5901,5955,5972,6065`
- **Other code and UI**  `config.py:23` · `engine/actor.py:188` · `+engine/deed_history.py:18` · `engine/objects.py:172,175,183,190` · `scenes/agreement_reader.py:292,725,746,761,778,821`
  · `+scenes/audit_actions.py:281–282,296,304,306,315,327,329,333` · `+scenes/check_actions.py:69,71,82` · `scenes/compound_turn.py:147,174,188–190,238`
  · `scenes/contract_dialogue.py:171,332,334` · `scenes/contract_turn.py:33` · `scenes/counter_occurrence.py:21,54` · `+scenes/custody_return.py:215–216` · `scenes/deed_first.py:23,223`
  · `+scenes/inference_frame.py:27` · `+scenes/inventory_actions.py:111,809,849,1963` · `scenes/investigation.py:81,140,196,483,528,532,535,537,546` · `scenes/journey_sequence.py:93,97`
  · `scenes/pack_observation.py:67,86–88` · `+scenes/placement_play.py:141,156–157` · `scenes/scoped_journey.py:45–46,48` · `+scenes/shop_actions.py:51–53,962`
  · `scenes/spoken_destination.py:71,150,153,155` · `+scenes/support_actions.py:154` · `scenes/support_inference.py:264` · `+scenes/witness_publication.py:117,199`
  · `storage/campaign.py:886,889,896,900,903,905,922`
- **Tests and fixtures**  `++tools/sim/ability_traits_test.py:154` · `+tools/sim/audit_ware_c156_test.py:46` · `++tools/sim/by_name_c307_test.py:1,245`
  · `++tools/sim/compound_domains_c170_test.py:53,84,87,89,148` · `+tools/sim/compound_reader_c170_test.py:40` · `++tools/sim/counter_occurrence_c182_test.py:46`
  · `tools/sim/deal_card_878_test.py:1315,1693,1697,1705,1709` · `++tools/sim/inference_frame_c186_test.py:46,72` · `++tools/sim/interview_evidence_c157_test.py:47,63,65`
  · `+tools/sim/line_patterns_648_test.py:153–154,156` · `++tools/sim/new_traits_test.py:292` · `+tools/sim/physical_turn_account_c164_test.py:^12 / 111–112,123,125,129–130`
  · `tools/sim/prose_materiality_c163_test.py:^9 / 31,36,50–51,74` · `++tools/sim/route_policy_c186_test.py:67` · `++tools/sim/wrong_lot_c312_test.py:52,55,58,72,76`
- **Other tools**  `tools/outcome_adapter.py:194` · `tools/posted_checkout.py:^7 / 69`
- **Documents and evidence**  `++docs/design/00_start_here.md:177` · `++docs/design/00_start_here/D3.md:22,72` · `++docs/design/00_start_here/FC_front.md:136`
  · `++docs/design/52_from_resolved_action_to_player_page.md:83` · `++docs/design/57_the_dungeon_master.md:45,47,49,51,87,111,143` · `++docs/design/58_one_game_master_plan.md:17,84,88`
  · `++docs/design/61_action_contract_build_plan.md:215` · `+docs/design/64_rebuild_handoff/A_codex_docs.md:167,177,180,405` · `++docs/design/64_rebuild_handoff/C_engine_map.md:61,212`
  · `++docs/design/66_things_taken_and_made/A_code_survey.md:154,234–237,291` · `++docs/design/66_things_taken_and_made/C_build_survey.md:51,56,262,371`
  · `++docs/design/68_step1_things_held_one_way/S1_custody.md:123` · `++docs/design/69_step2_result_first/S2_telling.md:384` · `++docs/design/70_engine_map/FC_B.md:22,86,133`
  · `++docs/design/70_engine_map/S01_turn.md:307–308,461` · `docs/design/70_engine_map/S02_readers.md:72,131,349,371,392,394,440,454–455`
  · `++docs/design/70_engine_map/S03_things.md:85,89,112,269` · `++docs/design/70_engine_map/S04_lasting_facts.md:257,499`
  · `++docs/design/70_engine_map/S05_improvised_and_world.md:436,438,678,690` · `++docs/design/70_engine_map/S06_record_and_page.md:116,153,427,501,687,728`
  · `++docs/design/70_engine_map/S07_several_players.md:156–157,282,413` · `+docs/design/70_engine_map/S08_history.md:360,652` · `++docs/design/70_engine_map/S09_prior_audits.md:128`
  · `++docs/design/70_engine_map/S10_model_calls.md:63,93,149,200–202,663` · `docs/design/71_two_trees.md:164` · `+docs/design/71_two_trees/FC2.md:33,48`
  · `+docs/design/71_two_trees/FC3.md:15,80–82` · `+docs/design/71_two_trees/RAW.md:61–63,112,114,117,133,138–139,142,197,250,293,541`
  · `+docs/design/71_two_trees/T3.md:1,31–33,104,108,114,122–123,125–126,129,132,138,143,157` · `+docs/design/71_two_trees/T4.md:29,41` · `+docs/design/71_two_trees/T5.md:10,18–20`
  · `docs/design/72_engine_plan.md:1266,1290,1696,2786,3142` · `++docs/design/72_engine_plan/FC_P1.md:29,31` · `++docs/design/72_engine_plan/FC_Q1.md:132`
  · `++docs/design/72_engine_plan/FC_Q2.md:13,27,49,68` · `++docs/design/72_engine_plan/FC_Q3.md:475,477` · `++docs/design/72_engine_plan/FC_Q4.md:126–127,132,141,254`
  · `++docs/design/72_engine_plan/PATHS_PARTS.md:41,110,168,170` · `++docs/design/72_engine_plan/PATHS_STANDING.md:373,378,413,445–446`
  · `++docs/design/72_engine_plan/PATHS_THINGS.md:83,132,136–139,152,223–224,275` · `++docs/design/72_engine_plan/R1.md:91,238` · `docs/design/72a_b1_one_resolver/FACTS.md:155,748`
  · `++docs/design/72a_b1_one_resolver/FC_B1.md:123` · `++docs/design/72a_b1_one_resolver/FC_B1b.md:191` · `++docs/design/72b_b2_to_b5_amended.md:696,719,779,818`
  · `docs/design/72b_b2_to_b5_amended/CHECKS.md:56,133` · `++docs/design/72b_b2_to_b5_amended/FC_A.md:201` · `++docs/design/72b_b2_to_b5_amended/FC_B.md:194,201–202,204,249,277`
  · `++docs/design/72b_b2_to_b5_amended/FC_C.md:12,29,141,148,150–151,197,244,262` · `++docs/design/72b_b2_to_b5_amended/FC_D.md:44,146`
  · `++docs/design/72b_b2_to_b5_amended/RUN_CODE.md:612,1675,1682` · `++docs/design/72b_b2_to_b5_amended/R_B2B4.md:32` · `++docs/design/72b_b2_to_b5_amended/R_B3B5.md:18,43`
  · `++docs/design/72b_b2_to_b5_amended/R_B4B5.md:38,40` · `++docs/design/72b_b2_to_b5_amended/S_MOVE.md:1276,1299,2259–2260` · `++docs/design/72b_b2_to_b5_amended/S_OUT.md:978,1132–1133,1300`
  · `++docs/design/73_first_unfamiliar_action/FC_DRAFT.md:66` · `++docs/measure/62_trial/base-files.sha256:985,988,997,1276,1587–1589`
  · `++docs/measure/62_trial/fresh-cases-check-b.md:49,58–59,62–63` · `++docs/measure/62_trial/fresh-cases-freeze.md:31` · `++docs/measure/62_trial/options-estimate.md:20`

#### c163

**Materiality of descriptions**  Uses the physical publication path. Keep the owner’s distinction between harmless detail and a false lasting change, including the retry and final fallback tests.

- **Focus files**  `scenes/physical_request.py` · `tools/sim/prose_materiality_c163_test.py:^9`
- **Imports and uses**  `scenes/material_declaration.py:@390 / 398` · `scenes/route_policy.py:@44 / 62` · `scenes/world.py:@3779,3967 / 3783,3968,4833,4835,4837`
- **Other code and UI**  `config.py:23`
- **Tests and fixtures**  `+tools/sim/conditional_prop_c162_test.py:^13 / 69,118,130,132,153` · `+tools/sim/line_patterns_648_test.py:154` · `++tools/sim/material_condition_c162_test.py:26,72`
  · `+tools/sim/physical_turn_account_c164_test.py:^12 / 50,125–126,129–130` · `++tools/sim/route_policy_c186_test.py:117`
- **Documents and evidence**  `+GOALS.md:149` · `++docs/design/00_start_here.md:177` · `++docs/design/00_start_here/D3.md:72` · `++docs/design/00_start_here/FC_front.md:136`
  · `++docs/design/57_the_dungeon_master.md:45,111` · `++docs/design/58_one_game_master_plan.md:17,84` · `++docs/design/61_action_contract_build_plan.md:215`
  · `+docs/design/64_rebuild_handoff/A_codex_docs.md:167` · `++docs/design/64_rebuild_handoff/B_goals_and_plan.md:15,581` · `++docs/design/64_rebuild_handoff/C_engine_map.md:61,212`
  · `++docs/design/66_things_taken_and_made/A_code_survey.md:234–235,291` · `++docs/design/66_things_taken_and_made/B_records_survey.md:146`
  · `++docs/design/69_step2_result_first/S2_telling.md:384` · `++docs/design/70_engine_map/S01_turn.md:308,461` · `docs/design/70_engine_map/S02_readers.md:72,131,349,392,440`
  · `++docs/design/70_engine_map/S03_things.md:85` · `++docs/design/70_engine_map/S06_record_and_page.md:116,153,427,501,687,728` · `++docs/design/70_engine_map/S07_several_players.md:157,413`
  · `++docs/design/70_engine_map/S09_prior_audits.md:128` · `++docs/design/70_engine_map/S10_model_calls.md:63,93,149,202,663` · `docs/design/71_two_trees.md:164,183`
  · `+docs/design/71_two_trees/FC2.md:48–50` · `+docs/design/71_two_trees/FC3.md:15,80–81` · `+docs/design/71_two_trees/RAW.md:61–62,142,542`
  · `+docs/design/71_two_trees/T3.md:1,31–32,126,128–129,132,138,143,157–158` · `+docs/design/71_two_trees/T5.md:70` · `++docs/design/72_engine_plan/PATHS_THINGS.md:83,139,224`
  · `++docs/design/72_engine_plan/R1.md:91` · `++docs/design/72b_b2_to_b5_amended/S_OUT.md:978,1132–1133,1298–1300` · `++docs/measure/62_trial/base-files.sha256:997,1761`
  · `++docs/measure/62_trial/fresh-cases-check-b.md:49,58–59,62–63` · `++docs/measure/62_trial/fresh-cases-freeze.md:31`

#### c164

**Keeper accounts**  Shared witness and publication path. Existing interview data can bound an ordinary reply even with no new enrollment. Check the journal and actual speaker.

- **Focus files**  `+scenes/witness_confidence.py` · `+scenes/witness_publication.py` · `++tools/sim/keeper_account_c164_test.py:@231,250,269`
  · `+tools/sim/physical_turn_account_c164_test.py:^12`
- **Imports and uses**  `scenes/investigation.py:^14 / 85,303,315,336,526,531,577,585` · `+scenes/part_actions.py:@993 / 998,1020`
  · `scenes/world.py:@4836,5954,6005,6021 / 2313,4833,4835,4837,5950–5951,5960,5963,5966,5969,5971–5973,6004,6011,6013–6014,6017,6024,6030,6033–6035,6051,6062,6064,6072,6093,6097,6100,6371,6385–6386,6392–6393,6398,6406,6418,6428,6431,6435–6436`
- **Other code and UI**  `config.py:23` · `engine/features.py:84,86,89,91,94–95,102,104,106,109,113–115,118,122,150,155–157,162` · `+engine/passage_facts.py:8,27–28,65–66`
  · `+npc/life.py:557,618,622` · `+scenes/custody_return.py:93` · `scenes/object_inspection.py:196,350` · `scenes/physical_request.py:60,209,274,276,297,302`
  · `storage/campaign.py:394–396,521–522,575,588`
- **Tests and fixtures**  `++tools/sim/bystander_witness_c158_test.py:83,100` · `+tools/sim/conditional_prop_c162_test.py:118,153` · `++tools/sim/confidence_start_c158_test.py:40,68,92,96`
  · `+tools/sim/grounded_inspection_c161_test.py:78` · `++tools/sim/inspection_focus_c161_test.py:165` · `++tools/sim/inspection_routing_c161_test.py:59`
  · `+tools/sim/interpreter_context_c160_test.py:124` · `+tools/sim/line_patterns_648_test.py:157` · `++tools/sim/material_condition_c162_test.py:72`
  · `++tools/sim/prepared_offer_turn_c205_test.py:@41 / 48,67` · `++tools/sim/private_record_c158_test.py:97,136,140,144` · `tools/sim/prose_materiality_c163_test.py:53,60,67,71,73`
  · `++tools/sim/record_denial_c158_test.py:67` · `++tools/sim/record_exterior_c158_test.py:68` · `++tools/sim/record_referent_c158_test.py:58` · `++tools/sim/route_policy_c186_test.py:117`
  · `++tools/sim/rule_offers_c205_test.py:@120 / 154` · `++tools/sim/witness_address_c158_test.py:94` · `++tools/sim/witness_page_play_c158_test.py:80`
  · `++tools/sim/witness_publication_c158_test.py:^9 / 13,18,28,46` · `++tools/sim/witness_ruling_c158_test.py:^13 / 47,77,103,106,166,168,216,219,224,233,239,241`
- **Other tools**  `++tools/investigation_start.py:81,95,114`
- **Documents and evidence**  `++docs/design/00_start_here.md:177` · `++docs/design/00_start_here/D3.md:22,72` · `++docs/design/00_start_here/FC_front.md:136`
  · `++docs/design/57_the_dungeon_master.md:39,109,111` · `+docs/design/64_rebuild_handoff/A_codex_docs.md:167,178` · `++docs/design/70_engine_map/S01_turn.md:277,585`
  · `docs/design/70_engine_map/S02_readers.md:71,392,437` · `++docs/design/70_engine_map/S06_record_and_page.md:414–415,727` · `++docs/design/70_engine_map/S07_several_players.md:161,500`
  · `+docs/design/70_engine_map/S08_history.md:660` · `++docs/design/70_engine_map/S10_model_calls.md:59,63,93,156,197,202,664,680` · `docs/design/71_two_trees.md:47,164`
  · `+docs/design/71_two_trees/FC3.md:15,78,82` · `+docs/design/71_two_trees/RAW.md:57,61,63,112,138–139,154,265,543`
  · `+docs/design/71_two_trees/T3.md:1,27,31,33,86,104,108,114,119,123,126,131–132,138,143,157` · `+docs/design/71_two_trees/T5.md:23` · `++docs/design/72b_b2_to_b5_amended/S_OUT.md:1298–1299`
  · `++docs/measure/62_trial/base-files.sha256:1032–1033,1526,1718`

### Lodging

#### c154

**Lodging agreements**  Agreement proposals are off. Room use, waiting, work, recovery by seat, recording parameters and the ordinary obligations list remain. `LODGING_AGREEMENTS`.

- **Focus files**  `scenes/agreement_reader.py:@213` · `scenes/lodging_agreement.py` · `++tools/sim/lodging_agreement_c154_test.py:^8` · `tools/sim/lodging_guest_c154_test.py:^8`
  · `++tools/sim/lodging_opening_c154_test.py:^9` · `++tools/sim/lodging_quest_panel_c154_test.py:@31` · `tools/sim/lodging_replay_c154_test.py` · `++tools/sim/lodging_room_use_c154_test.py`
  · `++tools/sim/lodging_speaker_c154_test.py:^8`
- **Imports and uses**  `engine/act.py:@1266 / 596,620,622,624,1229,1269` · `engine/objects.py:@297 / 172,199,247,269,282,296,299,301`
  · `engine/obligations.py:@166 / 28–29,94,97,101,109,111–112,163,165,167,178–184,217–220` · `scenes/compound_routing.py:@136 / 140` · `+scenes/guild_actions.py:@372 / 371,373,378,380`
  · `scenes/work_actions.py:@74,138 / 72,80,84,87,90–91,103,113,116,121,128,132,139–140,142,146,148,267`
  · `scenes/world.py:@3837,5132,6971 / 404,1204,1206–1208,1245,1248–1251,1254,1260,1263,1265,1279,1350,1506,1574,2419,3718,3721,3726–3727,3730,3732,3759,3835,3838,3843–3844,3976–3977,3987,3990,5131,5133,5135–5137,5242,5964,6072,6155,6490,6964,6969,6972,6975–6976,6981,6983–6985,7004–7006,7017,7019,7049,7051,7053–7055,7073,7086,7209`
- **Other code and UI**  `config.py:16` · `engine/data_check.py:1892` · `+engine/deed_history.py:75` · `engine/object_work.py:23,32,75` · `engine/recording.py:245–257` · `engine/targets.py:96`
  · `+scenes/audit_actions.py:39` · `scenes/contract_ruling.py:76,191` · `+scenes/custody_return.py:217` · `scenes/investigation.py:457` · `+scenes/shop_actions.py:52–53,314,316,391,400,422`
  · `+scenes/trade_narration.py:23,31,35,100,107,110,112,116,120–121,127,291,293,329` · `scenes/typed_market.py:813,853,866–867,870–871,891`
  · `+scenes/work_barter.py:276,283,286–287,289,291,308,348,397,417` · `storage/campaign.py:94,410–411,590–591,886,889,896,900,903,905,922` · `++ui/gui/web/game_panes.js:662–664`
- **Data and recordings**  `data/rules/inventory.yaml:19` · `data/rules/obligations.yaml:10`
- **Tests and fixtures**  `+tools/sim/action_limit_c159_test.py:^17 / 39,41,49,56,61,69`
  · `+tools/sim/agreement_reader_c156_test.py:^7 / 20,33,35,53,57,94–95,97,99–101,106,111,124–125,129–130,134,136–137,146,150,186,189,194,207,214,217–218,223,236,257,262,282–283,285,288,295,297,301–302,304,306,308,310,312–314,316–317,319,329,334–335,337,339,344–345,362,364,367,369,373,376,381,383,385,387,389,403,405,413–415,417,423,425,428`
  · `++tools/sim/agreement_topic_c156_test.py:11,53–54,58,62,120` · `+tools/sim/audit_ware_c156_test.py:^9 / 32,48,54` · `+tools/sim/intent_fields_646_test.py:339`
  · `+tools/sim/line_patterns_648_test.py:159` · `+tools/sim/object_terms_c155_test.py:^9 / 13–14,17,37,65` · `++tools/sim/object_work_c155_test.py:^89 / 31,91,146,154,157,162,201,207`
  · `tools/sim/road_rescue_c210_test.py:23` · `++tools/sim/room_held_730_test.py:49,51` · `++tools/sim/room_sleep_656_test.py:33` · `++tools/sim/room_sleep_695_test.py:42`
  · `++tools/sim/stale_buy_874_test.py:74` · `+tools/sim/stay_outcome_c148_test.py:38,40,55,132` · `++tools/sim/told_661_test.py:84` · `+tools/sim/work_barter_c130_test.py:236`
  · `++tools/sim/work_consent_c147_test.py:78,133,161`
- **Other tools**  `tools/action_inference.py:101,433` · `++tools/investigation_start.py:133` · `++tools/purity.py:66` · `tools/rerun.py:434–435,532,535,547`
- **Documents and evidence**  `++docs/design/00_start_here/D3.md:18,62,70` · `++docs/design/55_open_ended_actions.md:5,15,49,110`
  · `++docs/design/56_persistent_physical_results.md:5,13,63,132,168` · `++docs/design/57_the_dungeon_master.md:13,284` · `++docs/design/59_deeds_and_earned_rewards.md:229`
  · `++docs/design/62_conditions_and_triggers_trial.md:364` · `+docs/design/64_rebuild_handoff/A_codex_docs.md:128` · `++docs/design/64_rebuild_handoff/C_engine_map.md:42,61,129,212,246`
  · `++docs/design/66_things_taken_and_made/B_records_survey.md:80` · `++docs/design/69_step2_result_first/R4_build_reader.md:91` · `++docs/design/70_engine_map/FC_B.md:22`
  · `++docs/design/70_engine_map/S01_turn.md:48,310,431,461,744` · `docs/design/70_engine_map/S02_readers.md:65,320,348,436,467` · `++docs/design/70_engine_map/S03_things.md:269,321`
  · `++docs/design/70_engine_map/S04_lasting_facts.md:70,109,182,196,231,247,549,605` · `++docs/design/70_engine_map/S05_improvised_and_world.md:125,288,341,569`
  · `++docs/design/70_engine_map/S07_several_players.md:30,33,151,156,502–503` · `+docs/design/70_engine_map/S08_history.md:329,355,361,601`
  · `++docs/design/70_engine_map/S10_model_calls.md:59,152,195` · `docs/design/71_two_trees.md:163` · `+docs/design/71_two_trees/FC1.md:37` · `+docs/design/71_two_trees/FC3.md:15,68,74,76`
  · `+docs/design/71_two_trees/RAW.md:53–55,69,112,115,121,125,134,173,300,327,397,453,533` · `+docs/design/71_two_trees/T2.md:30–32,34`
  · `+docs/design/71_two_trees/T3.md:1,23–25,67,71,92–93,97,100,138,143,156–157` · `+docs/design/71_two_trees/T4.md:22` · `+docs/design/71_two_trees/T5.md:10`
  · `docs/design/71_two_trees/T6.md:25,31,36,41,53` · `docs/design/72_engine_plan.md:3175` · `++docs/design/72_engine_plan/FC_P1.md:31` · `++docs/design/72_engine_plan/FC_Q2.md:80`
  · `++docs/design/72_engine_plan/PATHS_STANDING.md:53,242–243,534` · `++docs/design/72_engine_plan/PATHS_THINGS.md:35,60,84,91,116,135,172,196`
  · `++docs/design/72b_b2_to_b5_amended/S_MOVE.md:659,682,696,710–711,713,715,734` · `++docs/design/72b_b2_to_b5_amended/S_OUT.md:116,467,1369`
  · `++docs/design/73_first_unfamiliar_action/RUN_CODE.md:116,121` · `docs/design/73_first_unfamiliar_action/SUITE.md:156` · `++docs/measure/62_trial/base-files.sha256:409,935,983,1555–1561`
  · `+docs/measure/62_trial/c0.md:35` · `++docs/measure/62_trial/fresh-cases-check-a.md:25,30,52–53` · `++docs/measure/62_trial/fresh-cases-check-b.md:64`
  · `++docs/measure/62_trial/options-estimate.md:21` · `docs/measure/gm_stage2_c154/report.md:5,11,86,97`

#### c155

**Work on an object**  Agreement effects are gated. Creation of ordinary object instances, saved target identity, displacement and holding tests remain.

- **Focus files**  `engine/object_work.py` · `+tools/sim/object_terms_c155_test.py` · `++tools/sim/object_work_c155_test.py:@26`
- **Imports and uses**  `engine/objects.py:@302 / 113,171,195–196,299,303` · `scenes/agreement_reader.py:@212 / 233,404,732`
  · `scenes/lodging_agreement.py:@173,207,284 / 174,208,283,286,298–299,311` · `scenes/work_actions.py:@94 / 96`
- **Other code and UI**  `config.py:16` · `engine/act.py:1230,1269` · `+engine/ferry_order.py:125` · `+engine/folio_seal.py:63` · `++engine/holding.py:386`
  · `engine/obligations.py:28–29,94,97,101,109,111–112,163,165–167,178–184,217–220` · `engine/physical_placement.py:98` · `engine/shared_support.py:120,173` · `engine/targets.py:95`
  · `scenes/material_declaration.py:133` · `scenes/physical_request.py:165,314` · `storage/campaign.py:410–413,538–539,544`
- **Tests and fixtures**  `++tools/sim/deed_marks_c204_test.py:34,46,113` · `+tools/sim/offer_controls_c205_test.py:66,85` · `++tools/sim/reopened_item_ids_c313_test.py:10,243,252`
- **Documents and evidence**  `++docs/design/00_start_here.md:177` · `++docs/design/00_start_here/D3.md:22,72` · `++docs/design/00_start_here/FC_front.md:136`
  · `++docs/design/54_game_master_build_plan.md:49` · `++docs/design/55_open_ended_actions.md:30,34` · `++docs/design/56_persistent_physical_results.md:97,132,168`
  · `++docs/design/57_the_dungeon_master.md:153` · `++docs/design/59_deeds_and_earned_rewards.md:229` · `++docs/design/60_shared_consequences_in_play.md:48`
  · `++docs/design/61_action_contract_build_plan.md:65` · `+docs/design/64_rebuild_handoff/A_codex_docs.md:128,161,465,584` · `++docs/design/64_rebuild_handoff/C_engine_map.md:176`
  · `++docs/design/68_step1_things_held_one_way/S1_custody.md:641` · `++docs/design/69_step2_result_first/S2_telling.md:384` · `++docs/design/70_engine_map/S01_turn.md:435`
  · `docs/design/70_engine_map/S02_readers.md:348,393` · `++docs/design/70_engine_map/S03_things.md:36,357` · `++docs/design/70_engine_map/S06_record_and_page.md:124,153`
  · `++docs/design/70_engine_map/S07_several_players.md:146,510` · `docs/design/71_two_trees.md:163` · `+docs/design/71_two_trees/FC3.md:15,74–75`
  · `+docs/design/71_two_trees/RAW.md:54,115,125,127,197,246,534` · `+docs/design/71_two_trees/T3.md:1,24,94,96–97,138,143,157` · `docs/design/72_engine_plan.md:1845,2229,2326,4150`
  · `++docs/design/72_engine_plan/PATHS_THINGS.md:45,84,116,172,223` · `++docs/design/72b_b2_to_b5_amended/S_MOVE.md:713,716–717` · `++docs/design/72b_b2_to_b5_amended/S_OUT.md:1288`
  · `++docs/design/73_first_unfamiliar_action/RUN_CODE.md:312,314,495,1094` · `docs/design/73_first_unfamiliar_action/SUITE.md:156` · `++docs/measure/62_trial/base-files.sha256:795,1645–1646`
  · `++docs/measure/62_trial/fresh-cases-check-a.md:32–33` · `++docs/measure/62_trial/fresh-cases-check-b.md:64` · `docs/measure/gm_stage2_c154/report.md:12,97`

#### c156

**Agreement reading and audit**  The lodging reader also imports barter/typed parsing. Keep ordinary ware listing, audit repair and a second unrelated clause.

- **Focus files**  `scenes/agreement_reader.py` · `+tools/sim/agreement_reader_c156_test.py:^7` · `++tools/sim/agreement_topic_c156_test.py` · `+tools/sim/audit_ware_c156_test.py:^9`
- **Imports and uses**  `scenes/compound_routing.py:@136 / 140` · `scenes/world.py:@3837,5132 / 2419,3730,3732,3759,3835,3838,3843–3844,3976,5133,5135–5137,5242,5964,6072`
- **Other code and UI**  `config.py:16` · `+engine/intent_audit.py:80,308` · `engine/obligations.py:28–29,94,97,101,109,111–112,163,165–167,178–184,217–220` · `+scenes/audit_actions.py:39,53`
  · `+scenes/custody_return.py:217` · `scenes/investigation.py:457` · `scenes/lodging_agreement.py:11` · `+scenes/shop_actions.py:52` · `storage/campaign.py:410–413,538–539`
- **Data and recordings**  `data/rules/obligations.yaml:10`
- **Tests and fixtures**  `+tools/sim/action_limit_c159_test.py:^17 / 39,41,49,56,61` · `+tools/sim/line_patterns_648_test.py:159` · `+tools/sim/object_terms_c155_test.py:^9 / 13–14,17`
- **Documents and evidence**  `++docs/design/00_start_here.md:177` · `++docs/design/00_start_here/FC_front.md:136` · `++docs/design/56_persistent_physical_results.md:63`
  · `++docs/design/64_rebuild_handoff/C_engine_map.md:42,61,129,212` · `++docs/design/66_things_taken_and_made/C_build_survey.md:263` · `++docs/design/66a_trifles_kept_build_plan.md:151`
  · `++docs/design/69_step2_result_first/R4_build_reader.md:91` · `++docs/design/70_engine_map/FC_B.md:22` · `++docs/design/70_engine_map/S01_turn.md:310`
  · `docs/design/70_engine_map/S02_readers.md:65,320,348,386,393,436,467` · `++docs/design/70_engine_map/S03_things.md:247` · `++docs/design/70_engine_map/S04_lasting_facts.md:70,247`
  · `++docs/design/70_engine_map/S07_several_players.md:151` · `+docs/design/70_engine_map/S08_history.md:329,355` · `++docs/design/70_engine_map/S10_model_calls.md:59,152,195`
  · `docs/design/71_two_trees.md:163` · `+docs/design/71_two_trees/FC3.md:15,76` · `+docs/design/71_two_trees/RAW.md:53–55,69,112,115,285,535` · `+docs/design/71_two_trees/T2.md:31–32`
  · `+docs/design/71_two_trees/T3.md:1,23–25,67,94,97,99–100,138,143,157` · `+docs/design/71_two_trees/T4.md:22` · `++docs/design/72_engine_plan/FC_P1.md:31`
  · `++docs/design/72b_b2_to_b5_amended/S_MOVE.md:2259` · `++docs/design/72b_b2_to_b5_amended/S_OUT.md:1328` · `++docs/measure/62_trial/base-files.sha256:935,1155–1156,1179`
  · `++docs/measure/62_trial/fresh-cases-check-a.md:52–53` · `++docs/measure/62_trial/options-estimate.md:21` · `docs/measure/gm_stage2_c154/report.md:11,86,97`

### Declarations and support

#### c200

**Declarations, folio and ferry**  Empty reader selection at import. Existing fixtures feed actor versioning and result projection. The checker still calls participant. `DECLARATION_READING`.

- **Focus files**  `+data/rules/declaration_actions.yaml` · `++data/rules/declaration_effects.yaml` · `+data/rules/ferry_order.yaml` · `+data/rules/folio_seal.yaml`
  · `engine/declaration_binding.py` · `engine/declaration_effect.py` · `+engine/ferry_order.py` · `+engine/folio_seal.py:^9` · `llm/declaration_graph.py` · `scenes/declaration_play.py:^6–7`
  · `scenes/declaration_question.py:^5 / @13,32` · `+tools/declaration_trial.py:@124,296` · `+tools/sim/declaration_binding_c200_test.py:^10–11`
  · `++tools/sim/declaration_effect_c200_test.py:^6` · `+tools/sim/declaration_play_c200_test.py:^11–12` · `+tools/sim/declaration_question_c200_test.py:^14–16`
  · `+tools/sim/declaration_reader_c200_test.py:^7` · `tools/sim/declaration_recovery_c200_test.py:^9–10` · `++tools/sim/declaration_trial_c200_test.py`
  · `++tools/sim/ferry_order_c200_test.py:^12` · `++tools/sim/folio_seal_c200_test.py:^11`
- **Imports and uses**  `engine/data_check.py:@814–815 / 818–819,821` · `engine/physical_placement.py:^10 / 172,180,182,191,197,233,341,366` · `scenes/contract_physical.py:^7 / 34–35`
  · `+scenes/placement_play.py:^6 / 152,163` · `scenes/seat_speech.py:^2 / 14,42`
  · `scenes/world.py:@1168,1819,3617,3686,3690,3937,5685 / 1167,1169,1204,1206–1208,1245,1248–1251,1253–1254,1260,1263,1265,1279,1778,1807,1818,1820,2028,2034,2036,3616,3618,3685,3687,3691–3692,3698,3938,5684,5686`
- **Other code and UI**  `config.py:6` · `engine/actor.py:520–521` · `engine/features.py:503–504` · `+engine/interpreter_context.py:23,36–37` · `engine/operation.py:57,98`
  · `engine/shared_support.py:142,151,203,231,245,274` · `scenes/contract_program.py:161–162,169–170,178,237` · `scenes/contract_turn.py:164–165,205–206,211` · `+simlib.py:41,1136`
  · `storage/campaign.py:529,726–738,755` · `+storage/input_outcomes.py:117,126,161,174` · `+ui/gui/bridge.py:435,455,527` · `ui/gui/projection.py:13,35–37,43`
- **Tests and fixtures**  `++tools/sim/deed_marks_c204_test.py:^10 / 20,27,54–55,83,86–88,139,158,161,165,170–171` · `tools/sim/deed_turn_c204_test.py:^13 / 18,22,54,64`
  · `tools/sim/holding_move_c269_test.py:^10 / 102` · `+tools/sim/offer_controls_c205_test.py:^14 / 25,48,51,75,92,101` · `++tools/sim/prepared_offer_turn_c205_test.py:^14 / 18,23,47,54`
  · `++tools/sim/relief_game_check_c210_test.py:460,462` · `++tools/sim/reopened_item_ids_c313_test.py:^10 / 243,250,252` · `tools/sim/road_rescue_c210_test.py:28,334`
  · `++tools/sim/road_rescue_live_relief_c210_test.py:607` · `++tools/sim/rule_offers_c205_test.py:^13 / 23,26,60,93,97,109,123,131,136`
  · `tools/sim/selective_offer_c206_test.py:^17 / 23,27,63,67,148,152`
- **Other tools**  `++tools/purity.py:28–29` · `+tools/relief_game_check.py:43,415` · `tools/rerun.py:434–435` · `tools/road_rescue_live.py:684,715`
  · `++tools/turn_items.py:98–99,102–103,111–112,118,121–123` · `++tools/turn_state.py:28,31,33,46,54,72,75`
- **Documents and evidence**  `docs/design/64_rebuild_handoff.md:414,477,481,789` · `+docs/design/64_rebuild_handoff/A_codex_docs.md:384,480`
  · `++docs/design/64_rebuild_handoff/C_engine_map.md:61,212,226,246` · `++docs/design/64_rebuild_handoff/D_codex_design_rounds.md:19,148–149,331–332,377,440,525`
  · `++docs/design/66_things_taken_and_made/B_records_survey.md:104,153,163` · `++docs/design/68_step1_things_held_one_way/S1_custody.md:25–26,641` · `++docs/design/70_engine_map/FC_A.md:23,26`
  · `++docs/design/70_engine_map/FC_B.md:61` · `++docs/design/70_engine_map/S01_turn.md:261–262,301,404,425–426,743` · `docs/design/70_engine_map/S02_readers.md:14,58,115,341,374,376,393,424`
  · `++docs/design/70_engine_map/S03_things.md:49,53,72,207,356,380` · `++docs/design/70_engine_map/S05_improvised_and_world.md:574`
  · `++docs/design/70_engine_map/S07_several_players.md:29,32,67,145,154,347–348,481–483,487,491` · `+docs/design/70_engine_map/S08_history.md:345,356,358,457`
  · `++docs/design/70_engine_map/S10_model_calls.md:83,145,188,191,645` · `docs/design/71_two_trees.md:49,167` · `+docs/design/71_two_trees/FC2.md:10`
  · `+docs/design/71_two_trees/FC3.md:15,95,101` · `+docs/design/71_two_trees/RAW.md:96,120,123,147,159,162,204,219,264,274,286–287,290,293,300,307,319,443,579`
  · `+docs/design/71_two_trees/T2.md:27,33` · `+docs/design/71_two_trees/T3.md:54,126` · `+docs/design/71_two_trees/T4.md:34,37–38,66` · `+docs/design/71_two_trees/T5.md:1,17,19–21,28,33,68,70`
  · `docs/design/72_engine_plan.md:996,1660,3167` · `++docs/design/72_engine_plan/FC_P1.md:16` · `++docs/design/72_engine_plan/FC_P2.md:43–44` · `++docs/design/72_engine_plan/FC_Q3.md:130,225`
  · `++docs/design/72_engine_plan/FC_Q4.md:16,105,107,115` · `++docs/design/72_engine_plan/PATHS_PARTS.md:29,134` · `++docs/design/72_engine_plan/PATHS_STANDING.md:204–205,341,463–464,512,532`
  · `++docs/design/72_engine_plan/PATHS_THINGS.md:37,60,109–110,224` · `++docs/design/72_engine_plan/R1.md:67` · `++docs/design/72b_b2_to_b5_amended/FC_A.md:21,90,105`
  · `++docs/design/72b_b2_to_b5_amended/FC_C.md:16,62` · `++docs/design/72b_b2_to_b5_amended/FC_D.md:79` · `docs/design/72b_b2_to_b5_amended/RUN.md:221`
  · `++docs/design/72b_b2_to_b5_amended/S_MOVE.md:229,363,885,893,951,1042,1047,1065–1066,2204` · `++docs/design/72b_b2_to_b5_amended/S_OUT.md:180,186,188,511,514,781,824,1366`
  · `++docs/design/73_first_unfamiliar_action/FC_DRAFT.md:61` · `++docs/design/75_sale_click_fixes.md:52`
  · `++docs/measure/62_trial/base-files.sha256:106–107,117,119,726–727,750,752,893,958–959,1071,1317–1323,1387,1423` · `+docs/measure/62_trial/c0.md:30,65`
  · `++docs/measure/62_trial/fresh-cases-check-a.md:19–20,69` · `++docs/measure/62_trial/fresh-cases-check-b.md:71–75,85,87–89,92–93` · `++docs/measure/62_trial/fresh-cases-freeze.md:23,33`

#### c198

**Shared physical support and roads**  Enrollment is off. Existing sites, endpoint filtering, non-pilot stop repair, saved actor versions and the checker’s carrier scan cross the switch. `SHARED_CONSEQUENCES`.

- **Focus files**  `data/rules/shared_support.yaml` · `+data/rules/support_actions.yaml` · `engine/shared_support.py` · `scenes/shared_road.py:^8` · `+scenes/support_actions.py:^7`
  · `++tools/sim/shared_actor_c198_test.py:^7,10–11` · `++tools/sim/shared_consequence_c198_test.py:@101–102,176` · `++tools/sim/shared_road_c198_test.py:^13–14`
  · `tools/sim/support_declaration_c198_test.py:^14–15`
- **Imports and uses**  `engine/data_check.py:@810–811 / 812–813` · `engine/road_rescue.py:@36 / 37` · `+scenes/exit_actions.py:^8 / 189–190,202`
  · `scenes/road_actions.py:^16 / @75 / 40–41,74,76,80–81,92–93,130,164,174–175,183,229–230,266,284,648,731` · `scenes/support_axis.py:^4,6 / 75–76,92,106,153–155`
  · `scenes/support_inference.py:^5,8 / 65,74,81–82,87,104,110,114,126,136–138,140,182,185,199,263`
  · `scenes/world.py:@1104,1165,3773,3775,3941,5119,5121–5122,5601 / 1105,1164,1166,1204,1206–1208,1245,1248–1252,1254,1260,1263,1265,1279,1506,1572–1573,1807,2028,2033,2035,2299–2300,2415,2844,3265,3396,3774,3776,3940,3942,4488,5120,5123–5124,5602,5604,5611,5614`
- **Other code and UI**  `config.py:7` · `+engine/folio_seal.py:82,241` · `+engine/interpreter_context.py:23,34–35` · `engine/operation.py:56,96–97` · `engine/physical_placement.py:351`
  · `+engine/road_aid_writes.py:103` · `engine/roads.py:36,185` · `+engine/session.py:151–152` · `+scenes/combat_scene.py:1472` · `scenes/contract_physical.py:262` · `+scenes/shop_actions.py:50`
  · `+simlib.py:41,1136` · `storage/campaign.py:87,264–265,271,322–323,477–479,485,529–530,726–738,742,755,757,764,766–767,773,778,780–782,789–790,816–817`
  · `++storage/statehash.py:212,238,251,269`
- **Data and recordings**  `+data/rules/wording.yaml:20–21`
- **Tests and fixtures**  `++tools/sim/relief_game_check_c210_test.py:22` · `++tools/sim/reopened_item_ids_c313_test.py:10,200,243,252` · `++tools/sim/road_brief_c210_test.py:12`
  · `tools/sim/road_default_check_c210_test.py:16` · `++tools/sim/road_default_told_c210_test.py:16` · `+tools/sim/road_holder_c210_test.py:12,219,333` · `++tools/sim/road_offer_c210_test.py:23`
  · `++tools/sim/road_quoted_c210_test.py:11` · `++tools/sim/road_relief_c210_test.py:14` · `++tools/sim/road_relief_plain_c210_test.py:17` · `++tools/sim/road_relief_routes_c210_test.py:21`
  · `++tools/sim/road_relief_waiting_c210_test.py:13` · `tools/sim/road_relief_write_c210_test.py:26` · `tools/sim/road_rescue_c210_test.py:21`
  · `++tools/sim/road_rescue_live_cases_c210_test.py:26` · `++tools/sim/road_rescue_live_drafts_c210_test.py:16` · `++tools/sim/road_rescue_live_inputs_c210_test.py:238`
  · `++tools/sim/road_rescue_live_relief_c210_test.py:23` · `++tools/sim/road_ticker_c210_test.py:18,30` · `+tools/sim/support_authority_c199_test.py:^15 / 37,41,54,61`
  · `++tools/sim/support_axis_c199_test.py:^16 / 34,51,56–57,150` · `++tools/sim/support_publication_c199_test.py:^15 / 24,28,56` · `++tools/sim/turn_items_c306_test.py:49`
  · `+tools/sim/unfamiliar_support_c199_test.py:^15–16 / 38,55,59`
- **Other tools**  `++tools/purity.py:37–38` · `tools/rerun.py:434–435` · `tools/road_rescue_live.py:186` · `++tools/support_inference_trial.py:@78,192 / 97–98,139,203,205,210–211,213–214`
  · `++tools/turn_items.py:98–99,102–103,111–112,118,121–123` · `++tools/turn_state.py:28,31,33,46,54,72,75`
- **Documents and evidence**  `++docs/design/00_start_here.md:180` · `++docs/design/00_start_here/D3.md:24–25` · `++docs/design/00_start_here/FC_front.md:5,139,179`
  · `++docs/design/32_code_audit/findings_bugs.md:1032–1033,1037–1038,1040` · `++docs/design/33_audit_fix_plan/fight_scene.md:11` · `++docs/design/33_audit_fix_plan/travel_places.md:11`
  · `++docs/design/60_shared_consequences_in_play.md:3,15,52,66` · `docs/design/64_rebuild_handoff.md:849` · `+docs/design/64_rebuild_handoff/A_codex_docs.md:227,230,238,570,572`
  · `++docs/design/64_rebuild_handoff/C_engine_map.md:212,226` · `++docs/design/66_things_taken_and_made/B_records_survey.md:153,159`
  · `++docs/design/68_step1_things_held_one_way/S1_custody.md:26` · `++docs/design/70_engine_map/FC_B.md:22` · `++docs/design/70_engine_map/S01_turn.md:47,261–262,302,426,607,743,794`
  · `docs/design/70_engine_map/S02_readers.md:59,131,343,375` · `++docs/design/70_engine_map/S03_things.md:48,52,72,206,320,356,381,386,416`
  · `++docs/design/70_engine_map/S04_lasting_facts.md:52,67–68,178–179,181,403,438,500,509,605` · `++docs/design/70_engine_map/S05_improvised_and_world.md:615,650`
  · `++docs/design/70_engine_map/S07_several_players.md:29,32,69,150,160,348,546–547,633` · `++docs/design/70_engine_map/S10_model_calls.md:159`
  · `docs/design/71_two_trees.md:49,167,169,206,296` · `+docs/design/71_two_trees/FC2.md:61` · `+docs/design/71_two_trees/FC3.md:15,93,101,135`
  · `+docs/design/71_two_trees/RAW.md:94,112,125,144,185–186,300–301,309,366,380,444,577` · `+docs/design/71_two_trees/T2.md:33` · `+docs/design/71_two_trees/T4.md:21`
  · `+docs/design/71_two_trees/T5.md:1,17–18,29,33,37,50,58,65,70` · `docs/design/71_two_trees/T6.md:8,38` · `docs/design/72_engine_plan.md:1674,1682`
  · `++docs/design/72_engine_plan/FC_P1.md:31,40` · `++docs/design/72_engine_plan/FC_Q3.md:130,227` · `++docs/design/72_engine_plan/FC_Q4.md:16,105,107,115`
  · `++docs/design/72_engine_plan/PATHS_STANDING.md:201–203,472–473,512,545` · `++docs/design/72b_b2_to_b5_amended/FC_A.md:22,90,104` · `++docs/design/72b_b2_to_b5_amended/FC_C.md:16,62`
  · `++docs/design/72b_b2_to_b5_amended/FC_D.md:79`
  · `++docs/design/72b_b2_to_b5_amended/S_MOVE.md:229,346,876,879,881,885,887,889,893–895,908–909,923–924,951–954,1037,1039,1042,1044,1046–1047,1049,1051,1961`
  · `++docs/design/72b_b2_to_b5_amended/S_OUT.md:180,185,187,510,513,780,822–823` · `++docs/design/73_first_unfamiliar_action/RUN_CODE.md:457,460` · `++docs/design/75_sale_click_fixes.md:52`
  · `++docs/measure/62_trial/base-files.sha256:168,180,844,1016,1023,1906–1908,1966` · `+docs/measure/62_trial/c0.md:31,65,79` · `++docs/measure/62_trial/options-estimate.md:22`

#### c199

**Support interpretation**  Empty reader selection at import. Text, decisions, support notes and choice ownership can survive. Remove the reader before its physical site. `SUPPORT_READING`.

- **Focus files**  `llm/support_axis.py` · `llm/support_reader.py` · `scenes/support_axis.py:^5–6` · `scenes/support_inference.py:^6,8 / @148,206` · `scenes/support_terms.py`
  · `+tools/sim/support_authority_c199_test.py:^16` · `++tools/sim/support_axis_c199_test.py:^17` · `+tools/sim/support_axis_reader_c199_test.py:^7`
  · `++tools/sim/support_publication_c199_test.py` · `+tools/sim/support_reader_c199_test.py:^7` · `+tools/sim/support_scope_c199_test.py:^6–7` · `+tools/sim/support_terms_c199_test.py:^5–6`
  · `+tools/sim/unfamiliar_support_c199_test.py:@27` · `++tools/support_inference_trial.py`
- **Imports and uses**
  `scenes/world.py:@3627,3702 / 1204,1206–1208,1245,1248–1252,1254,1260,1263,1265,1279,2028,2033,2035,2415,3626,3628–3629,3632,3671,3673,3685,3701,3703–3704,3706–3710,3712–3713,3754,3762,3770–3771,3829–3830,3940`
- **Other code and UI**  `config.py:8` · `+engine/interpreter_context.py:23,34–35` · `engine/operation.py:56,97` · `+scenes/shop_actions.py:50` · `+scenes/support_actions.py:152,159,184`
  · `+simlib.py:41,1136` · `storage/campaign.py:886,889,896,900,903,905,922` · `++storage/statehash.py:212,238,251,269`
- **Tests and fixtures**  `+tools/sim/line_patterns_648_test.py:143,145` · `tools/sim/road_rescue_c210_test.py:28,334` · `++tools/sim/road_rescue_live_relief_c210_test.py:607`
  · `++tools/sim/shared_actor_c198_test.py:62`
- **Other tools**  `+tools/declaration_trial.py:@89 / 94` · `+tools/relief_game_check.py:43,415` · `tools/road_rescue_live.py:684,715`
- **Documents and evidence**  `++docs/design/00_start_here.md:180` · `++docs/design/00_start_here/D3.md:25` · `++docs/design/00_start_here/FC_front.md:139`
  · `docs/design/64_rebuild_handoff.md:789` · `+docs/design/64_rebuild_handoff/A_codex_docs.md:239,392,489` · `++docs/design/64_rebuild_handoff/C_engine_map.md:61,246`
  · `++docs/design/64_rebuild_handoff/D_codex_design_rounds.md:122` · `++docs/design/66_things_taken_and_made/B_records_survey.md:153,162` · `++docs/design/70_engine_map/FC_A.md:23`
  · `++docs/design/70_engine_map/FC_B.md:22,61` · `++docs/design/70_engine_map/S01_turn.md:262,302,405` · `docs/design/70_engine_map/S02_readers.md:59–60,116,342,393,396,424,482`
  · `++docs/design/70_engine_map/S07_several_players.md:30,161,555–556` · `+docs/design/70_engine_map/S08_history.md:569` · `++docs/design/70_engine_map/S10_model_calls.md:83,146,191–192,647`
  · `docs/design/71_two_trees.md:49,167` · `+docs/design/71_two_trees/FC2.md:10` · `+docs/design/71_two_trees/FC3.md:15,94,101`
  · `+docs/design/71_two_trees/RAW.md:95,151,164,183,190,214,286,300,445,578` · `docs/design/71_two_trees/T1.md:148` · `+docs/design/71_two_trees/T2.md:30`
  · `+docs/design/71_two_trees/T3.md:104,119` · `+docs/design/71_two_trees/T4.md:38` · `+docs/design/71_two_trees/T5.md:1,16–18,33,68,70` · `++docs/design/72_engine_plan/FC_P1.md:16,31`
  · `++docs/design/72_engine_plan/FC_Q4.md:142,147` · `++docs/design/72_engine_plan/R1.md:68,239` · `++docs/design/72b_b2_to_b5_amended/FC_B.md:250,252`
  · `++docs/design/72b_b2_to_b5_amended/S_OUT.md:180,185,187,510,513,780,823,1367` · `++docs/measure/62_trial/base-files.sha256:914–915,1024–1026,1963–1965,1967–1970,2028,2081`
  · `+docs/measure/62_trial/c0.md:31` · `++docs/measure/62_trial/options-estimate.md:22`

### Journey and deed

#### c183

**Spoken travel, scope, sequence and openings**  Five separate switches. Route and opening readers cross-import placement and inference. Preserve the actual walk, waiting clock and conversation source. `LOCAL_JOURNEY_AUTHORITY`, `SCOPED_JOURNEYS`, `SPOKEN_DESTINATIONS`, `RESOLVED_JOURNEY_SEQUENCE`, `REGISTERED_OPENING`.

- **Focus files**  `engine/registered_opening.py` · `llm/route_policy_reader.py:^11` · `+scenes/journey_motion.py` · `scenes/journey_sequence.py:^11` · `scenes/local_journey.py:^16 / @224,251`
  · `scenes/route_policy.py:^5–6` · `scenes/scoped_journey.py:^5,7` · `scenes/spoken_destination.py:^7` · `++tools/sim/consequential_authority_c183_test.py`
  · `++tools/sim/journey_motion_c183_test.py:^4` · `++tools/sim/local_journey_authority_c183_test.py` · `++tools/sim/registered_opening_c183_test.py`
  · `tools/sim/scoped_journeys_c183_test.py:^10` · `++tools/sim/spoken_destination_c183_test.py`
- **Imports and uses**  `engine/act.py:@864,930,1152 / 862,865,929,932,1153,1200` · `engine/features.py:@217 / 216,219,221` · `engine/physical_placement.py:^10 / 42,369`
  · `+llm/contrast_reader.py:^12 / 144` · `scenes/world.py:@2396,3794,3797,5941 / 2395,2397–2398,2512,2602,3793,3796,3798,3801–3802,3804,3831,3949,5280,5802,5901,5940,5942,6064–6065`
- **Other code and UI**  `config.py:10–12,14,18` · `engine/actor.py:188` · `scenes/contract_dialogue.py:171,332,334` · `scenes/contract_physical.py:13` · `scenes/counter_occurrence.py:21`
  · `+scenes/inference_frame.py:27` · `scenes/investigation.py:81` · `scenes/material_declaration.py:356,379` · `+scenes/shop_actions.py:51`
- **Tests and fixtures**  `+tools/sim/action_inference_c185_test.py:42` · `++tools/sim/contract_physical_c209_test.py:136` · `++tools/sim/counter_occurrence_c182_test.py:46`
  · `++tools/sim/inference_frame_c186_test.py:46,72` · `+tools/sim/line_patterns_648_test.py:165` · `+tools/sim/physical_placement_c201_test.py:^9 / 143`
  · `tools/sim/road_rescue_c210_test.py:22–24` · `++tools/sim/route_policy_c186_test.py:41,67,92,98–99`
- **Other tools**  `tools/action_inference.py:276,278,433,435` · `tools/outcome_adapter.py:@14,79,110,133,183 / 28,60–61,63,72,81,111,134,184`
- **Documents and evidence**  `++docs/design/00_start_here.md:179` · `++docs/design/00_start_here/D3.md:24,72` · `++docs/design/00_start_here/FC_front.md:138`
  · `++docs/design/59_deeds_and_earned_rewards.md:50,66,122,124,176,279,285` · `++docs/design/60_shared_consequences_in_play.md:17,22,52` · `docs/design/64_rebuild_handoff.md:848`
  · `+docs/design/64_rebuild_handoff/A_codex_docs.md:212,216,570` · `++docs/design/64_rebuild_handoff/C_engine_map.md:61,194,212,246` · `++docs/design/70_engine_map/FC_A.md:23`
  · `++docs/design/70_engine_map/FC_B.md:22,61` · `++docs/design/70_engine_map/S01_turn.md:265,304,744` · `docs/design/70_engine_map/S02_readers.md:64,70–71,351,354,360,427,436–438,482–483`
  · `++docs/design/70_engine_map/S03_things.md:123` · `++docs/design/70_engine_map/S04_lasting_facts.md:254`
  · `++docs/design/70_engine_map/S05_improvised_and_world.md:132–134,231–232,435,566,691` · `++docs/design/70_engine_map/S06_record_and_page.md:108,163`
  · `++docs/design/70_engine_map/S07_several_players.md:149,155–156,159–160,282,414,432,540,552` · `++docs/design/70_engine_map/S10_model_calls.md:59,83,150,154,189–191,195–196,631–632,647`
  · `docs/design/71_two_trees.md:165` · `+docs/design/71_two_trees/FC2.md:48` · `+docs/design/71_two_trees/FC3.md:15,30,85,134`
  · `+docs/design/71_two_trees/RAW.md:80,82,145,162,198,205,208,210,231,235,241,300,447–449,451,455,562` · `docs/design/71_two_trees/T1.md:148,158` · `+docs/design/71_two_trees/T3.md:119,126`
  · `+docs/design/71_two_trees/T4.md:27,35,38,47` · `+docs/design/71_two_trees/T5.md:14,20,28,59` · `docs/design/71_two_trees/T6.md:8,18,38` · `docs/design/72_engine_plan.md:3169`
  · `++docs/design/72_engine_plan/FC_P1.md:16,29,31` · `++docs/design/72_engine_plan/FC_Q2.md:128` · `++docs/design/72_engine_plan/PATHS_PARTS.md:32,118,121,167,170,200`
  · `++docs/design/72_engine_plan/PATHS_STANDING.md:54,461–462,532` · `++docs/design/72_engine_plan/PATHS_THINGS.md:131,136,152,274` · `++docs/design/72b_b2_to_b5_amended/S_MOVE.md:2163`
  · `++docs/design/72b_b2_to_b5_amended/S_OUT.md:1494` · `++docs/design/73_first_unfamiliar_action/FC_DRAFT.md:66,84,86` · `++docs/design/73_first_unfamiliar_action/FC_DRAFT2.md:140`
  · `docs/design/77_engine_fault_fixes.md:753` · `++docs/measure/62_trial/base-files.sha256:832,910,977–978,982,1011,1013,1020,1279,1524,1553,1822,1888,1932`
  · `+docs/measure/62_trial/c0.md:32–34,36`

#### c204

**Deed-first and handover**  The wrapper also returns true for c205. Clearing an arrival tuple and inverse checks for ordinary payer and hand-in have off-path effects. `DEED_FIRST_TRIAL`.

- **Focus files**  `+engine/deed_marks.py` · `llm/deed_reading.py` · `scenes/deed_first.py:^5–6,9` · `+scenes/quest_handover.py` · `+tools/sim/deed_handover_c204_test.py:@17,106`
  · `++tools/sim/deed_marks_c204_test.py:^9` · `+tools/sim/deed_physical_binding_c204_test.py:^6` · `+tools/sim/deed_reading_c204_test.py:^6` · `tools/sim/deed_turn_c204_test.py:^11–12 / @23`
- **Imports and uses**  `+scenes/guild_actions.py:@730 / 649,667,731–732` · `+scenes/inventory_actions.py:@1273,1429 / 1272,1274,1428,1430`
  · `scenes/offer_controls.py:@41,101 / 45,47,50,52,54,56,118,122,124,126,131,135` · `+scenes/part_actions.py:@702,756,779 / 704,752,755,757,781`
  · `+scenes/rule_offers.py:^6–7 / 14,78,80–81,116,118`
  · `scenes/world.py:@2869,3535,3929,5676 / 1395,1400,2366,2393,2471,2487,2868,2873–2875,2878,2880,2926–2927,3464–3465,3472–3473,3534,3537,3666,3715–3716,3928,3930,4078,5675,5677,5917,5928`
- **Other code and UI**  `config.py:25–26,29–30` · `+scenes/shop_actions.py:50` · `storage/campaign.py:103,886,889,896,900,903,905,922`
- **Tests and fixtures**  `tools/sim/action_contract_c208_test.py:^22 / 168` · `++tools/sim/coin_direction_806_test.py:106,133,151` · `tools/sim/deal_card_878_test.py:1697`
  · `++tools/sim/deed_handover_fixture_c204.py` · `++tools/sim/lot_actions_c273_test.py:492` · `+tools/sim/offer_controls_c205_test.py:@53 / 11–12,57–58,114,132`
  · `++tools/sim/prepared_offer_turn_c205_test.py:^11 / 10,20,33,39,50,52,72` · `++tools/sim/prepared_talk_485_test.py:114` · `tools/sim/road_rescue_c210_test.py:25`
  · `++tools/sim/rule_offers_c205_test.py:^11 / 14–15,28,39,66,103,160` · `tools/sim/selective_offer_c206_test.py:^13 / @122 / 12,68,139,144`
- **Other tools**  `++tools/purity.py:27`
- **Documents and evidence**  `++docs/design/32_code_audit/tables/typed_patterns.md:205` · `+docs/design/64_rebuild_handoff/A_codex_docs.md:38,396,441`
  · `++docs/design/64_rebuild_handoff/C_engine_map.md:54,212,246` · `++docs/design/64_rebuild_handoff/D_codex_design_rounds.md:431`
  · `++docs/design/66_things_taken_and_made/A_code_survey.md:261` · `++docs/design/66_things_taken_and_made/B_records_survey.md:177`
  · `++docs/design/68_step1_things_held_one_way/S1_custody.md:364,641` · `++docs/design/69_step2_result_first/S2_telling.md:221,386` · `++docs/design/70_engine_map/FC_A.md:11,23`
  · `++docs/design/70_engine_map/FC_B.md:22,61` · `++docs/design/70_engine_map/S01_turn.md:69–70,78,259,299,436,741,744,793,835,838,856,905`
  · `docs/design/70_engine_map/S02_readers.md:62–63,100,345,393,424` · `++docs/design/70_engine_map/S03_things.md:205,323–324,400,420` · `++docs/design/70_engine_map/S04_lasting_facts.md:254`
  · `++docs/design/70_engine_map/S07_several_players.md:127,144,155` · `++docs/design/70_engine_map/S10_model_calls.md:83,157,188–189,645` · `docs/design/71_two_trees.md:49,167`
  · `+docs/design/71_two_trees/FC2.md:53` · `+docs/design/71_two_trees/FC3.md:15,55,96–98,101,139` · `+docs/design/71_two_trees/RAW.md:100–101,112,160,166,181,212,300,462,583`
  · `+docs/design/71_two_trees/T4.md:21,34` · `+docs/design/71_two_trees/T5.md:1,23–25,33,68,70` · `docs/design/72_engine_plan.md:3170–3171`
  · `++docs/design/72_engine_plan/FC_P1.md:16,23,26,31,39,86` · `++docs/design/72_engine_plan/FC_P2.md:57` · `++docs/design/72_engine_plan/FC_Q2.md:113,128`
  · `++docs/design/72_engine_plan/PATHS_PARTS.md:32,36,101,105,117,145,167,169` · `++docs/design/72_engine_plan/PATHS_STANDING.md:51,66,86–87,450–454`
  · `++docs/design/72_engine_plan/PATHS_THINGS.md:91,107,270` · `++docs/design/72b_b2_to_b5_amended/FC_A.md:106` · `++docs/design/72b_b2_to_b5_amended/S_MOVE.md:361,1630–1631,1633,2216`
  · `++docs/design/73_first_unfamiliar_action/FC_DRAFT.md:66` · `++docs/design/76a_deal_card_step1.md:463,630`
  · `++docs/measure/62_trial/base-files.sha256:729,894,960,1007,1326–1327,1329–1331,1333` · `+docs/measure/62_trial/c0.md:40` · `++docs/measure/62_trial/fresh-cases-check-b.md:50`

#### c205

**Prepared offers**  Shares the deed wrapper, GUI controls and the saved offer selection. Guard against a repeated stale choice. `PREPARED_OFFER_TRIAL`.

- **Focus files**  `llm/offer_selection.py` · `scenes/offer_controls.py:@30,101,130` · `+scenes/rule_offers.py` · `+tools/sim/offer_controls_c205_test.py:^13 / @53`
  · `++tools/sim/offer_selection_c205_test.py:^11` · `++tools/sim/prepared_offer_turn_c205_test.py:^12–13` · `++tools/sim/rule_offers_c205_test.py:^12 / @91,119`
- **Imports and uses**  `scenes/contract_program.py:^9 / 24,27,36` · `scenes/contract_turn.py:^7 / 78–80`
  · `scenes/deed_first.py:@112–113,227 / 29,42,115,118,123,125,128,134,136,138,141,191–192,208,226,229–230,241–242,247`
  · `+scenes/guild_actions.py:@212,369 / 211,213,216–217,368,370,376–377,731–732,794`
  · `scenes/world.py:@4976 / 1395,1400,2471,2487,2868,2878,3464–3465,3472–3473,3666,3715–3716,4078,4975,4977,4980–4981,5675,5917,5928`
- **Other code and UI**  `config.py:25–26,29–30` · `+engine/deed_marks.py:124,159` · `+llm/offer_verification.py:29` · `+scenes/inventory_actions.py:1272,1428`
  · `+scenes/part_actions.py:752,755` · `+scenes/quest_handover.py:39,106,124,140` · `storage/campaign.py:886,889,896,900,903,905,922` · `++ui/gui/web/game_panes.js:316–317,319`
- **Tests and fixtures**  `+tools/sim/deed_handover_c204_test.py:151` · `tools/sim/road_rescue_c210_test.py:25`
  · `tools/sim/selective_offer_c206_test.py:^14,16 / 15,24,28,72,92,95–96,101,115,120,137,149,153–154,158,163`
- **Documents and evidence**  `++docs/design/61_action_contract_build_plan.md:36,267` · `docs/design/64_rebuild_handoff.md:478,847`
  · `+docs/design/64_rebuild_handoff/A_codex_docs.md:36,38,396–397,441,481` · `++docs/design/64_rebuild_handoff/D_codex_design_rounds.md:336,344,532`
  · `++docs/design/66_things_taken_and_made/B_records_survey.md:177` · `++docs/design/70_engine_map/FC_A.md:11,23` · `++docs/design/70_engine_map/FC_B.md:61`
  · `++docs/design/70_engine_map/S01_turn.md:69,259,741,745,762,838` · `docs/design/70_engine_map/S02_readers.md:63,100,345,393,425,481` · `++docs/design/70_engine_map/S03_things.md:323–324`
  · `++docs/design/70_engine_map/S10_model_calls.md:83,157,189,645` · `docs/design/71_two_trees.md:49,167` · `+docs/design/71_two_trees/FC1.md:40`
  · `+docs/design/71_two_trees/FC3.md:15,96–98,101,139` · `+docs/design/71_two_trees/RAW.md:101,181,193,223–224,300,463,584` · `docs/design/71_two_trees/T1.md:76`
  · `+docs/design/71_two_trees/T5.md:1,23–25,33,69–70` · `docs/design/72_engine_plan.md:3170` · `++docs/design/72_engine_plan/FC_P1.md:16`
  · `++docs/design/72_engine_plan/PATHS_PARTS.md:32,101,117` · `++docs/design/72_engine_plan/PATHS_STANDING.md:87–88,453` · `++docs/design/72_engine_plan/PATHS_THINGS.md:107`
  · `++docs/design/72b_b2_to_b5_amended/S_MOVE.md:1630` · `++docs/design/72b_b2_to_b5_amended/S_OUT.md:1370` · `++docs/design/76a_deal_card_step1.md:463,630`
  · `++docs/measure/62_trial/base-files.sha256:903,989,1012,1655–1656,1748,1869` · `+docs/measure/62_trial/c0.md:40`

#### c206

**Selective offer verification**  No independent environment switch. An injected verifier changes a prepared choice. The import remains while that choice can run.

- **Focus files**  `+llm/offer_verification.py` · `tools/sim/selective_offer_c206_test.py:^14`
- **Imports and uses**  `scenes/deed_first.py:@112 / 130`
- **Other code and UI**  `config.py:26,30`
- **Tests and fixtures**  `tools/sim/owned_state_633_test.py:285`
- **Documents and evidence**  `++docs/design/66_things_taken_and_made/B_records_survey.md:177` · `docs/design/70_engine_map/S02_readers.md:345,393,481` · `docs/design/71_two_trees.md:49,167`
  · `+docs/design/71_two_trees/FC3.md:15,98,101` · `+docs/design/71_two_trees/RAW.md:102,263,585` · `+docs/design/71_two_trees/T5.md:1,23–25,33,67,70`
  · `++docs/measure/62_trial/base-files.sha256:904,1894`

### Smaller switches

#### c125

**Observation answers**  Voice mode is off. Ordinary speech, unaddressed actions, quarry context, receipts, camp and waiting still use parts of this family.

- **Focus files**  `engine/observation_answers.py:@364` · `+llm/observation_reading.py` · `tools/sim/observation_answers_c125_test.py:^8` · `+tools/sim/observation_camp_c125_test.py:^8,10`
  · `+tools/sim/observation_reader_c125_test.py:^7–8` · `++tools/sim/observation_wait_c125_test.py:^8`
- **Imports and uses**  `engine/data_check.py:@623 / 606,608,611,613,624,933–934` · `+engine/trail_writer.py:@93 / 86,89,96,157,161`
  · `+scenes/camp_actions.py:@279–280,365,497 / 38,289,293–294,296,298–299,302–303,305,307,374,387,399–400,410,438,444–445,447,456,473,475,482,485,492,496,500–503,509,514,532–533,535,539,541,544,558,564–566,570,572,575,582,585,590,593,603–604,622–623`
  · `+scenes/encounter_watch.py:@8,205 / 9–11,14,108,157,173–174,195,206,255` · `+scenes/hunt_actions.py:@82 / 83–84` · `scenes/local_journey.py:^15 / 191,293,296`
  · `scenes/world.py:@491,614,1558,2455,2956,3720,3743,3748,4402,4712,5138,5141,5771,6803,6835,7100,7162 / 494,496,554,616,1204,1206–1208,1213,1245,1248–1251,1254,1260,1263,1265,1279,1587,1598,1835–1836,2456,2957–2958,3721,3745,3749,3874,4022,4032–4033,4405,4415–4416,4713,4731,4795,5139,5142–5143,5190,5217,5246,5248,5254,5772,5776,5778,6791,6805,6836–6837,7102,7106,7134–7135,7163–7165`
- **Other code and UI**  `+engine/canon.py:103,113–114,124` · `+engine/clock.py:121–122,130,280–281,292–293,299–300,318–319,449,458` · `+engine/intent_audit.py:118–119,290`
  · `+engine/interpreter_context.py:257,342` · `+engine/ledger.py:119–120,125` · `+engine/passage_facts.py:27` · `+engine/world_improv.py:50` · `llm/action_reading.py:118,146,153`
  · `llm/contracts.py:671,748` · `llm/support_reader.py:236` · `+scenes/combat_scene.py:394` · `scenes/journey_sequence.py:76` · `scenes/physical_request.py:209` · `scenes/scoped_journey.py:79`
  · `scenes/support_axis.py:44` · `scenes/support_inference.py:224` · `+scenes/witness_publication.py:324` · `+scenes/world_prompts.py:61,63,110–111` · `+simlib.py:99,137`
  · `++storage/statehash.py:212,238,251,269`
- **Data and recordings**  `data/replay/sessions/stub_fight/calls.jsonl:4,54` · `data/replay/sessions/stub_short/calls.jsonl:20,22,39,41,55,58,61` · `+data/rules/arcs.yaml:163–174`
  · `++data/rules/improv.yaml:73` · `+data/rules/time_words.yaml:60–61` · `data/rules/voice.yaml:6–25,167–177` · `+data/rules/wording.yaml:23–25`
- **Tests and fixtures**  `+tools/sim/agreement_reader_c156_test.py:217` · `++tools/sim/attentive_time_c126_test.py:47` · `+tools/sim/camp_observation_c110_test.py:91–92,94`
  · `+tools/sim/deed_c126_test.py:^7–8 / 24–25,28,35–37,43,46,48,55,59,61,63,66–67,70,81,84–85,87–88,92,95,99,104,120,133,142,148,153`
  · `++tools/sim/encounter_history_c172_test.py:^8 / 44,47,63,71,76–77,83` · `++tools/sim/market_outgoing_c132_test.py:70`
  · `++tools/sim/mentor_addressed_840_test.py:20,26,232,244,281,289,296,465` · `++tools/sim/quarry_handoff_c171_test.py:^9 / 16,41,43` · `+tools/sim/quarry_intent_c108_test.py:88,92,180`
  · `++tools/sim/trail_evidence_c126_test.py:^8 / 23,41,60–61,76–77,83,90–91,97–98,119,128` · `++tools/sim/trail_maker_c126_test.py:^7 / 18,30,32` · `++tools/sim/trail_writer_c126_test.py:25,76`
  · `++tools/sim/trail_writer_prepared_c126_test.py:^7 / 40,60–61,67` · `++tools/sim/typed_trade_c132_test.py:55`
  · `+tools/sim/watch_audit_c126_test.py:^7–8 / 19,21–24,27,42,48,53–54,77,81–82,99,105` · `tools/sim/watch_questions_c126_test.py:^5 / 19–21,23–24,26,30–32,35,38,40,43–44`
- **Other tools**  `tools/outcome_adapter.py:27,80`
- **Documents and evidence**  `++docs/design/00_start_here.md:170–171` · `++docs/design/00_start_here/D3.md:13–15` · `++docs/design/00_start_here/FC_front.md:129–130`
  · `++docs/design/32_code_audit/findings_bugs.md:1089,1091` · `++docs/design/49_top_200_starting_gifts.md:87` · `++docs/design/50_the_narrator_answers_the_player.md:3,111`
  · `++docs/design/51_from_player_intent_to_a_playable_scene.md:7,9,32,39,59` · `++docs/design/52_from_resolved_action_to_player_page.md:9,15,19,48,64`
  · `++docs/design/60_shared_consequences_in_play.md:20` · `++docs/design/61_action_contract_build_plan.md:27` · `+docs/design/64_rebuild_handoff/A_codex_docs.md:47,57–58,69–70,78,458`
  · `++docs/design/68_step1_things_held_one_way/S1_custody.md:402` · `++docs/design/69_step2_result_first/R4_build_reader.md:91`
  · `++docs/design/69_step2_result_first/S2_telling.md:99–100,116,384` · `++docs/design/70_engine_map/FC_A.md:26` · `++docs/design/70_engine_map/S01_turn.md:50,54,316`
  · `docs/design/70_engine_map/S02_readers.md:16,29,43,89,360,393,483` · `++docs/design/70_engine_map/S05_improvised_and_world.md:15–16,576`
  · `++docs/design/70_engine_map/S06_record_and_page.md:88,102–103,112,114,128,132,163,212,281,285,287–289,389,424,549,684–685`
  · `++docs/design/70_engine_map/S07_several_players.md:147,401,403,421,511` · `+docs/design/70_engine_map/S08_history.md:344,356,475,480,659`
  · `++docs/design/70_engine_map/S10_model_calls.md:62,93,123,142,666` · `docs/design/71_two_trees.md:45,158` · `+docs/design/71_two_trees/FC1.md:14,16,18`
  · `+docs/design/71_two_trees/FC2.md:6,15–16,80` · `+docs/design/71_two_trees/FC3.md:15,65,102`
  · `+docs/design/71_two_trees/RAW.md:31–32,71,112,119,137,155–156,169,178,191,248,285,303,350–351,355,504`
  · `docs/design/71_two_trees/T1.md:1,56,84,86,96,114,116,126,136,138,142–143,145–148,150,155–156,158,175,192` · `+docs/design/71_two_trees/T2.md:74` · `+docs/design/71_two_trees/T3.md:132`
  · `+docs/design/71_two_trees/T4.md:8,24,61` · `+docs/design/71_two_trees/T5.md:29,55` · `++docs/design/72_engine_plan/FC_P1.md:52` · `++docs/design/72_engine_plan/PATHS_STANDING.md:133`
  · `++docs/design/72_engine_plan/R1.md:18,25,69,71,142,224` · `++docs/design/72b_b2_to_b5_amended/S_OUT.md:341,354–355,378,474,1057–1058,1063,1113–1114,1117,1126,1130,1286,1297,1312,1366,1370`
  · `docs/design/77_engine_fault_fixes.md:775` · `++docs/measure/62_trial/base-files.sha256:798,902,1650–1653` · `++docs/measure/62_trial/fresh-cases-check-b.md:54`
  · `++docs/measure/62_trial/options-estimate.md:23,40` · `++docs/measure/prose_a2/live_check_report.md:904`

#### c126

**Watch, trail and attentive time**  Shares voice mode. The encounter mixin, trail evidence and c172’s repeat control have active callers. Retain those methods.

- **Focus files**  `+engine/trail_writer.py` · `+scenes/encounter_watch.py` · `++tools/sim/attentive_time_c126_test.py` · `+tools/sim/deed_c126_test.py`
  · `++tools/sim/trail_evidence_c126_test.py` · `++tools/sim/trail_maker_c126_test.py` · `++tools/sim/trail_writer_c126_test.py` · `++tools/sim/trail_writer_prepared_c126_test.py`
  · `+tools/sim/watch_audit_c126_test.py` · `tools/sim/watch_questions_c126_test.py`
- **Imports and uses**
  `scenes/world.py:^48 / 107,158–159,599–600,625,628,664–665,1204,1206–1208,1213,1245,1248–1251,1254,1260,1263,1265,1279,1619–1620,1835–1836,2960,3748–3749,3874,4022,4027,4030,4033,4035–4036,4038,4041,5036,5193,5200,5216–5217,5224–5225,5248,5251,6605,6791,6806,6840,6862–6863,6994,7041`
- **Other code and UI**  `engine/actions.py:59` · `+engine/clock.py:121–122,281,293,449` · `+engine/encounter_prose.py:194` · `+engine/intent_audit.py:290`
  · `+engine/interpreter_context.py:241,244,257,324,342,346,350` · `+engine/ledger.py:125` · `engine/observation_answers.py:123–124,148,162,179,194–195,221,235,335,342`
  · `+engine/quarry.py:76,94,118,127,137,296,322–323`
  · `+engine/quarry_evidence.py:8,14,47,56,64,69,82,93,105,139,144,152,164,167,183,201,242,258,272,305,311,318,321,328,336,344,351,355,372,374,382,398,425,436,444,452` · `+engine/truth.py:348`
  · `llm/contracts.py:737,748` · `+llm/observation_reading.py:104,116,126–128,134,136–138,205,244,291,296,311,324,328,342,353,369,372,382,423,426,433,437,439`
  · `+scenes/camp_actions.py:133,141,143,147,149,163,171,285,573,701` · `+scenes/combat_scene.py:317,330–331,1110,1112–1113,1177–1178,1514–1515` · `+scenes/hunt_actions.py:2,15,20,34,45`
  · `+scenes/part_actions.py:794–795` · `+scenes/world_prompts.py:61,63,110–111` · `storage/campaign.py:664–665,667–668,796–797` · `++storage/statehash.py:212,238,251,269`
- **Data and recordings**  `data/replay/sessions/stub_fight/calls.jsonl:4,54` · `data/replay/sessions/stub_short/calls.jsonl:20,22,39,41,55,58,61` · `data/rules/voice.yaml:7–8`
- **Tests and fixtures**  `+tools/sim/camp_observation_c110_test.py:58,63,72,88` · `tools/sim/deal_card_878_test.py:1699` · `++tools/sim/encounter_history_c172_test.py:44,47,63,76`
  · `+tools/sim/encounter_prose_c111_test.py:174` · `+tools/sim/observation_camp_c125_test.py:63,73,79,97,131` · `+tools/sim/observation_reader_c125_test.py:54,75,82,84,89`
  · `++tools/sim/quarry_evidence_c121_test.py:17,19,23,121` · `++tools/sim/quarry_handoff_c171_test.py:9,31,36,41,43,51`
  · `+tools/sim/quarry_intent_c108_test.py:54,68,76,84,86,88,90,92,94–95,122,149,153,180,183,185,187,189`
- **Documents and evidence**  `++docs/design/00_start_here/D3.md:16,63` · `++docs/design/50_the_narrator_answers_the_player.md:48`
  · `++docs/design/51_from_player_intent_to_a_playable_scene.md:9,26,28,115` · `++docs/design/52_from_resolved_action_to_player_page.md:5,9,15,19,64`
  · `+docs/design/64_rebuild_handoff/A_codex_docs.md:69,78` · `++docs/design/66_things_taken_and_made/B_records_survey.md:19` · `++docs/design/66_things_taken_and_made/C_build_survey.md:263–264`
  · `++docs/design/69_step2_result_first/S2_telling.md:384` · `++docs/design/70_engine_map/FC_B.md:97` · `++docs/design/70_engine_map/S01_turn.md:140,316,389,391,422,438,598,727,762`
  · `docs/design/70_engine_map/S02_readers.md:30,127,262,360,386,393,483` · `++docs/design/70_engine_map/S04_lasting_facts.md:27,177,256,268,309,332,349–351,557,559,579`
  · `++docs/design/70_engine_map/S06_record_and_page.md:88,103,110,125–127,151,155,163,212,287–288,428` · `++docs/design/70_engine_map/S07_several_players.md:108,148,407,619`
  · `+docs/design/70_engine_map/S08_history.md:358,475` · `++docs/design/70_engine_map/S10_model_calls.md:63,93,169,199,664,679` · `docs/design/71_two_trees.md:45,158,210`
  · `+docs/design/71_two_trees/FC1.md:14,19,49` · `+docs/design/71_two_trees/FC2.md:16,65` · `+docs/design/71_two_trees/FC3.md:15,65`
  · `+docs/design/71_two_trees/RAW.md:20–21,26,29,31–32,106,112,119,124,137,155,195,505` · `docs/design/71_two_trees/T1.md:1,56,83–86,93–94,96,116,126,138,146,148,152–153,155–156,158–159,175`
  · `+docs/design/71_two_trees/T2.md:19,26,74` · `+docs/design/71_two_trees/T3.md:93` · `+docs/design/71_two_trees/T4.md:23–24` · `+docs/design/71_two_trees/T5.md:29,49,55–56`
  · `docs/design/72_engine_plan.md:3137` · `++docs/design/72_engine_plan/FC_P1.md:61` · `++docs/design/72_engine_plan/PATHS_PARTS.md:107,168,170`
  · `++docs/design/72_engine_plan/PATHS_STANDING.md:28–29,130,334,336,439` · `++docs/design/72_engine_plan/R1.md:69` · `++docs/design/72b_b2_to_b5_amended/S_OUT.md:474,1063,1114,1297,1312`
  · `++docs/design/73_first_unfamiliar_action/FC_DRAFT.md:66` · `++docs/measure/62_trial/base-files.sha256:669,822,867,962,1173,1325,2003–2006,2045–2046`
  · `++docs/measure/62_trial/fresh-cases-check-a.md:50` · `++docs/measure/62_trial/options-estimate.md:33` · `++docs/play/2026-11-26_c126_trail_playtest.md:1,34,36`

#### c149

**Combat position passage**  Extra passage checking is off. Existing movement zone naming, model context, fight controls and the two other passage feeds survive.

- **Focus files**  `+engine/combat_position.py` · `llm/passage_checks.py` · `tools/sim/combat_position_c149_test.py:@124`
- **Imports and uses**  `+llm/gateway.py:@429 / 265,348,427,430,432,437–438,465` · `+scenes/combat_scene.py:@1042,1307 / 646,668,1040–1041,1043,1067,1308–1309,1334`
- **Other code and UI**  `engine/combat.py:37–39` · `engine/data_check.py:1222–1223` · `engine/ground.py:92,126` · `+scenes/combat_prompts.py:41` · `services/fight.py:112`
- **Data and recordings**  `+data/replay/interp_cases.yaml:1579` · `data/rules/combat.yaml:9,11`
- **Tests and fixtures**  `++tools/sim/ground_815_test.py:101` · `++tools/sim/ground_drawn_816_test.py:44`
  · `+tools/sim/hour_run_819_test.py:164,208,220,283,298,300–301,307,315,490,501–502,509,515,560,711,757` · `++tools/sim/hour_stub_830_test.py:202,223,225,237`
  · `+tools/sim/misread_818_test.py:157,159` · `tools/sim/road_rescue_c210_test.py:338` · `++tools/sim/turn_counts_820_test.py:179,536` · `++tools/sim/zone_choice_828_test.py:1,42–43,88,141`
- **Other tools**  `++tools/hour_run.py:15,437,450` · `+tools/interp_eval.py:413,415,422,424,478,485,712` · `++tools/live_gate.py:347`
- **Documents and evidence**  `++docs/design/42_the_playable_hour.md:639` · `++docs/design/57_the_dungeon_master.md:41,143` · `++docs/design/64_rebuild_handoff/C_engine_map.md:90–91`
  · `++docs/design/69_step2_result_first.md:87,313,321,323` · `++docs/design/69_step2_result_first/R4_build_reader.md:295`
  · `++docs/design/69_step2_result_first/S2_telling.md:36,38,252–253,262–263,373,397` · `docs/design/70_engine_map.md:131,481` · `++docs/design/70_engine_map/FC_A.md:13,26,41`
  · `++docs/design/70_engine_map/FC_B.md:112` · `++docs/design/70_engine_map/S06_record_and_page.md:471–472,500,710` · `+docs/design/70_engine_map/S08_history.md:455,473,483`
  · `++docs/design/70_engine_map/S10_model_calls.md:175,483,584,678` · `docs/design/71_two_trees.md:162,173–174` · `+docs/design/71_two_trees/FC3.md:15,70,102,104,106,110–112,137`
  · `+docs/design/71_two_trees/RAW.md:48,169,192,302,329,396,528` · `+docs/design/71_two_trees/T3.md:1,18,73–74,138,143,157` · `+docs/design/71_two_trees/T4.md:8,68`
  · `++docs/design/72_engine_plan/R1.md:94,213,227` · `++docs/measure/62_trial/base-files.sha256:714,906,1264` · `+docs/measure/62_trial/c0.md:50`
  · `++docs/play/2026-11-24_blind_six/rc_fight.md:23,40,52`

#### c150

**Arrival visitors**  Creation is off. The legacy directive and current visitor upkeep run, including expiry of old arrivals.

- **Focus files**  `+engine/arrival_people.py` · `tools/sim/arrival_people_c150_test.py:^68`
- **Imports and uses**  `scenes/road_actions.py:@307 / 308,311,451` · `scenes/world.py:@717,4266,4882,5667,5976 / 726,2458,4267,4795,4883,4889,4900,5680,5711,5813,5977–5978`
- **Other code and UI**  `+engine/moments.py:227,233–234` · `engine/routines.py:54,129,134` · `+llm/gateway.py:427,429–430,432,437–438,465` · `llm/passage_checks.py`
- **Data and recordings**  `data/rules/routines.yaml:13–19`
- **Tests and fixtures**  `tools/sim/combat_position_c149_test.py:119,158` · `+tools/sim/line_patterns_648_test.py:172` · `tools/sim/road_rescue_c210_test.py:336`
- **Documents and evidence**  `++docs/design/57_the_dungeon_master.md:41,143` · `++docs/design/64_rebuild_handoff/C_engine_map.md:90–91` · `++docs/design/69_step2_result_first.md:87,313,321,323`
  · `++docs/design/69_step2_result_first/R4_build_reader.md:295` · `++docs/design/69_step2_result_first/S2_telling.md:36,38,252–253,262,373,397` · `docs/design/70_engine_map.md:131,481`
  · `++docs/design/70_engine_map/FC_A.md:13,41` · `++docs/design/70_engine_map/FC_B.md:112` · `++docs/design/70_engine_map/S06_record_and_page.md:471–472,500,710`
  · `++docs/design/70_engine_map/S07_several_players.md:143` · `+docs/design/70_engine_map/S08_history.md:467` · `++docs/design/70_engine_map/S10_model_calls.md:175,483,584,678`
  · `docs/design/71_two_trees.md:162,173–174` · `+docs/design/71_two_trees/FC1.md:39` · `+docs/design/71_two_trees/FC3.md:15,71,102,104,106,110–112,137`
  · `+docs/design/71_two_trees/RAW.md:48–49,112,218,302,358,373,529` · `docs/design/71_two_trees/T1.md:44,46` · `+docs/design/71_two_trees/T3.md:1,18–19,74,77–78,86,138,143,156–157`
  · `+docs/design/71_two_trees/T4.md:9,68` · `++docs/design/72_engine_plan/R1.md:94,213,227` · `++docs/measure/62_trial/base-files.sha256:696,906,1170` · `+docs/measure/62_trial/c0.md:48`

#### c151

**Deliberate markers**  Creation is off. Object displacement and the checker’s cross-support visibility test read marker state.

- **Focus files**  `engine/markers.py` · `++tools/sim/marker_authority_c151_test.py` · `tools/sim/placed_marker_c151_test.py:^56`
- **Imports and uses**  `engine/act.py:@825,1205 / 831,834–835,924,1207,1210,1357` · `+engine/improv_material.py:^10 / 150` · `engine/objects.py:@161 / 174,176,322,328,336–337,340,343,349`
  · `engine/owned_act.py:^6 / 63,70,72,83` · `scenes/world.py:@1061,3752,3971,5667,6751 / 944,989,1062–1063,1082,3873,3970,3972,4714,4716,4770,4869,5668–5669,6752–6753`
- **Other code and UI**  `+engine/act_outcome.py:109` · `engine/actor.py:228` · `++engine/holding.py:17` · `engine/physical_placement.py:394,399` · `scenes/contract_physical.py:308,311`
  · `scenes/contract_ruling.py:26–27` · `+scenes/shop_actions.py:52`
- **Data and recordings**  `data/rules/objects.yaml:21–39`
- **Tests and fixtures**  `tools/sim/finder_census_c267_test.py:9,132,140` · `+tools/sim/line_patterns_648_test.py:173` · `++tools/sim/outcome_passage_c132_test.py:36,54,75`
  · `tools/sim/road_rescue_c210_test.py:336` · `+tools/sim/take_contract_c209_test.py:41,55,63` · `++tools/sim/turn_items_c306_test.py:^12 / 191,193`
- **Other tools**  `++tools/purity.py:30` · `tools/rerun.py:434–435` · `++tools/turn_items.py:^4 / 98–99,102–103,111–112,118,121–123`
- **Documents and evidence**  `++docs/design/55_open_ended_actions.md:147` · `++docs/design/58_one_game_master_plan.md:17,74` · `++docs/design/64_rebuild_handoff/C_engine_map.md:64,194`
  · `++docs/design/66_things_taken_and_made/A_code_survey.md:73–74` · `++docs/design/66_things_taken_and_made/C_build_survey.md:263`
  · `++docs/design/66_things_taken_and_made/D_fact_check_of_first_draft.md:26` · `++docs/design/68_step1_things_held_one_way.md:199,831`
  · `++docs/design/69_step2_result_first/S2_telling.md:101–102` · `++docs/design/70_engine_map/FC_B.md:22` · `++docs/design/70_engine_map/S01_turn.md:309`
  · `docs/design/70_engine_map/S02_readers.md:320,467` · `++docs/design/70_engine_map/S03_things.md:87–88,262,312,355` · `++docs/design/70_engine_map/S04_lasting_facts.md:258`
  · `++docs/design/70_engine_map/S05_improvised_and_world.md:93–95,229–230,480,575,667` · `++docs/design/70_engine_map/S06_record_and_page.md:165`
  · `++docs/design/70_engine_map/S07_several_players.md:146,282,519` · `+docs/design/70_engine_map/S08_history.md:463,482` · `++docs/design/70_engine_map/S09_prior_audits.md:128`
  · `docs/design/71_two_trees.md:162` · `+docs/design/71_two_trees/FC3.md:15,72,102` · `+docs/design/71_two_trees/RAW.md:50,112,163,197,324,530`
  · `+docs/design/71_two_trees/T3.md:1,20,81–83,138,143,157` · `+docs/design/71_two_trees/T5.md:20` · `docs/design/72_engine_plan.md:944,1694,2165–2166,3168,3483`
  · `++docs/design/72_engine_plan/FC_Q4.md:81,146` · `++docs/design/72_engine_plan/PATHS_PARTS.md:59,132` · `++docs/design/72_engine_plan/PATHS_STANDING.md:51,362,400–401,532`
  · `++docs/design/72_engine_plan/PATHS_THINGS.md:33–34,84,90,93,112–115,187,223` · `++docs/design/72_engine_plan/R1.md:257` · `++docs/design/72b_b2_to_b5_amended/FC_B.md:8,255`
  · `++docs/design/72b_b2_to_b5_amended/S_MOVE.md:761,767` · `++docs/design/72b_b2_to_b5_amended/S_OUT.md:1329` · `++docs/design/73_first_unfamiliar_action/FC_DRAFT.md:59,61,85`
  · `++docs/design/73_first_unfamiliar_action/FC_DRAFT2.md:109` · `++docs/measure/62_trial/base-files.sha256:780,1573,1721` · `+docs/measure/62_trial/c0.md:48`

#### c152

**Journey clock passage**  Clock verification is off. Exit and road code calls the passthrough for ordinary movement. Keep the elapsed interval and wording.

- **Focus files**  `engine/journey_clock.py` · `tools/sim/journey_clock_c152_test.py:^81`
- **Imports and uses**  `+scenes/exit_actions.py:^5 / 150,165,176–177` · `scenes/road_actions.py:^11 / 104–105,120,134,273,311,451`
- **Other code and UI**  `engine/data_check.py:877` · `+engine/passage_facts.py:52` · `+llm/gateway.py:265,348,427,429–430,432,437–438,465` · `llm/passage_checks.py`
  · `scenes/world.py:4404,4889,4900`
- **Data and recordings**  `data/rules/road.yaml:9`
- **Tests and fixtures**  `tools/sim/combat_position_c149_test.py:119,158`
- **Documents and evidence**  `++docs/design/57_the_dungeon_master.md:41,143` · `++docs/design/64_rebuild_handoff/C_engine_map.md:90–91` · `++docs/design/69_step2_result_first.md:87,313,321,323`
  · `++docs/design/69_step2_result_first/R4_build_reader.md:295` · `++docs/design/69_step2_result_first/S2_telling.md:36,38,252–253,262–263,373,397` · `docs/design/70_engine_map.md:131,481`
  · `++docs/design/70_engine_map/FC_A.md:13,26,41` · `++docs/design/70_engine_map/FC_B.md:112` · `++docs/design/70_engine_map/S06_record_and_page.md:471–472,500,710`
  · `+docs/design/70_engine_map/S08_history.md:474` · `++docs/design/70_engine_map/S10_model_calls.md:175,483,584,678` · `docs/design/71_two_trees.md:162,173–174`
  · `+docs/design/71_two_trees/FC3.md:15,73,82,102,104,106,110–112,137` · `+docs/design/71_two_trees/RAW.md:48,51,112,252,265,302,357,531`
  · `+docs/design/71_two_trees/T3.md:1,18,21,74,79,85–86,138,143,157` · `+docs/design/71_two_trees/T4.md:8,68` · `+docs/design/71_two_trees/T5.md:23`
  · `++docs/design/72_engine_plan/R1.md:94,213,227` · `++docs/design/72b_b2_to_b5_amended/S_OUT.md:343` · `docs/design/77_engine_fault_fixes.md:209,273`
  · `++docs/measure/62_trial/base-files.sha256:768,906,1523`

#### c187

**Improvised ownership and semantic roles**  Both trial flags are off. Actor scope, body-motion helpers, inventory prose data and c201’s ordinary guard share implementation. `OWNED_ACT_AUTHORITY`, `OWNED_ACT_SEMANTIC`.

- **Focus files**  `+engine/improv_material.py:^10` · `engine/owned_act.py` · `tools/sim/improv_material_c187_test.py` · `++tools/sim/owned_act_c187_test.py`
- **Imports and uses**  `engine/act.py:@867,877 / 774,862,866,868,876,878,1280` · `+engine/act_outcome.py:^4 / 42,51–52,82–84`
- **Other code and UI**  `config.py:19–20` · `engine/data_check.py:1875,1879` · `+scenes/check_actions.py:74` · `+scenes/field_actions.py:37,42,45,794,807,814` · `scenes/road_actions.py:745`
  · `+scenes/trade_narration.py:223` · `scenes/world.py:4054,4073`
- **Data and recordings**  `data/rules/inventory.yaml:33`
- **Tests and fixtures**  `tools/sim/deal_card_878_test.py:1698` · `++tools/sim/improv_outcome_c201_test.py:49` · `+tools/sim/line_patterns_648_test.py:149`
  · `tools/sim/road_rescue_c210_test.py:24`
- **Other tools**  `tools/action_inference.py:433,435`
- **Documents and evidence**  `++docs/design/00_start_here.md:179` · `++docs/design/00_start_here/FC_front.md:138` · `++docs/design/59_deeds_and_earned_rewards.md:68`
  · `++docs/design/70_engine_map/S01_turn.md:794` · `docs/design/70_engine_map/S02_readers.md:71,354,439` · `++docs/design/70_engine_map/S03_things.md:85,91,112,323,357,374`
  · `++docs/design/70_engine_map/S05_improvised_and_world.md:44,130–131,134,431,433,567–568,612,678,691` · `++docs/design/70_engine_map/S07_several_players.md:145,147,497,513`
  · `++docs/design/70_engine_map/S09_prior_audits.md:128` · `++docs/design/70_engine_map/S10_model_calls.md:59,154,195,631,636` · `docs/design/71_two_trees.md:167`
  · `+docs/design/71_two_trees/FC3.md:15,86,101,139` · `+docs/design/71_two_trees/RAW.md:83,97,187,247,300,456–457,566` · `+docs/design/71_two_trees/T3.md:83`
  · `+docs/design/71_two_trees/T4.md:39,47,75` · `+docs/design/71_two_trees/T5.md:20,59` · `++docs/design/72_engine_plan/PATHS_THINGS.md:111,118,222`
  · `++docs/measure/62_trial/base-files.sha256:762,803,1493,1681` · `+docs/measure/62_trial/c0.md:37`

#### c189

**Perception subject**  The switched subject override is off. Preserve the NPC and scenery fallback branches and source-pattern controls. `PERCEPTION_SUBJECT_AUTHORITY`.

- **Focus files**  `tools/sim/perception_subject_c189_test.py`
- **Other code and UI**  `config.py:15` · `+scenes/check_actions.py:67,79,103–104`
- **Tests and fixtures**  `+tools/sim/line_patterns_648_test.py:158` · `tools/sim/road_rescue_c210_test.py:23`
- **Other tools**  `tools/action_inference.py:435`
- **Documents and evidence**  `++docs/design/00_start_here.md:179` · `++docs/design/00_start_here/FC_front.md:138` · `docs/design/70_engine_map/S02_readers.md:353`
  · `++docs/design/70_engine_map/S05_improvised_and_world.md:573` · `++docs/design/70_engine_map/S10_model_calls.md:159` · `docs/design/71_two_trees.md:48,167`
  · `+docs/design/71_two_trees/FC3.md:15,88,101` · `+docs/design/71_two_trees/RAW.md:85,291,300,452,568` · `+docs/design/71_two_trees/T4.md:1,41,47`
  · `++docs/measure/62_trial/base-files.sha256:1706` · `+docs/measure/62_trial/c0.md:35`

#### c190

**Pack observations**  New inspection is off. Recovery resolves the console event by name. Turn logging, inventory and meal controls use the same output vocabulary. `PACK_OBSERVATION`.

- **Focus files**  `scenes/pack_observation.py` · `tools/sim/pack_observation_c190_test.py`
- **Imports and uses**  `scenes/world.py:@3738,3896,3945 / 1204,1206–1208,1245,1248–1251,1254,1260,1263,1265,1279,1733,3737,3739,3768,3830,3895,3897,3944,3946`
- **Other code and UI**  `config.py:13` · `+engine/interpreter_context.py:42` · `+engine/turnlog.py:42,257–258,291` · `+scenes/shop_actions.py:50` · `+ui/console.py:888–889,912`
- **Tests and fixtures**  `++tools/sim/console_bytes_579_test.py:116–117` · `++tools/sim/lot_prompt_c273_test.py:41` · `tools/sim/meal_choice_c273_test.py:51,174,179`
  · `++tools/sim/page_words_848_test.py:640` · `tools/sim/road_rescue_c210_test.py:22`
- **Other tools**  `tools/action_inference.py:435`
- **Documents and evidence**  `++docs/design/00_start_here.md:179` · `++docs/design/00_start_here/FC_front.md:138` · `++docs/design/59_deeds_and_earned_rewards.md:68`
  · `++docs/design/64_rebuild_handoff/C_engine_map.md:61,212,246` · `++docs/design/66_things_taken_and_made/A_code_survey.md:261` · `++docs/design/68_step1_things_held_one_way.md:908`
  · `++docs/design/68_step1_things_held_one_way/S1_custody.md:641` · `++docs/design/69_step2_result_first/R4_build_reader.md:294` · `++docs/design/69_step2_result_first/R4_quality_reader.md:92`
  · `++docs/design/70_engine_map/S01_turn.md:303` · `docs/design/70_engine_map/S02_readers.md:75,117,352` · `++docs/design/70_engine_map/S03_things.md:322,357`
  · `++docs/design/70_engine_map/S06_record_and_page.md:321,326,350` · `++docs/design/70_engine_map/S07_several_players.md:157,514` · `++docs/design/70_engine_map/S10_model_calls.md:159`
  · `docs/design/71_two_trees.md:49,167` · `+docs/design/71_two_trees/FC2.md:10` · `+docs/design/71_two_trees/FC3.md:15,89,101`
  · `+docs/design/71_two_trees/RAW.md:86,112,199,236,300,348,450,569` · `+docs/design/71_two_trees/T5.md:1,9,33,67,70` · `docs/design/71_two_trees/T6.md:7,21`
  · `++docs/design/72_engine_plan/FC_P1.md:23,26` · `++docs/design/72b_b2_to_b5_amended/FC_B.md:39` · `++docs/design/72b_b2_to_b5_amended/S_MOVE.md:1963`
  · `++docs/design/72b_b2_to_b5_amended/S_OUT.md:60,681,1367` · `++docs/measure/62_trial/base-files.sha256:991,1683` · `+docs/measure/62_trial/c0.md:34`

#### c191

**Spoken jobs and wagers**  The normal repairs are behind inverted checks. Removing the entire conditional would suppress them. `SPOKEN_COMMITMENTS`.

- **Focus files**  `+scenes/spoken_commitment.py` · `tools/sim/spoken_commitments_c191_test.py`
- **Imports and uses**  `scenes/world.py:@3812 / 3811,3813,3830`
- **Other code and UI**  `config.py:9` · `scenes/material_declaration.py:354` · `+scenes/plan_repairs.py:232,245` · `+scenes/shop_actions.py:51`
- **Tests and fixtures**  `+tools/sim/line_patterns_648_test.py:147` · `tools/sim/road_rescue_c210_test.py:22`
- **Other tools**  `tools/action_inference.py:435`
- **Documents and evidence**  `++docs/design/00_start_here.md:179` · `++docs/design/00_start_here/FC_front.md:138` · `++docs/design/59_deeds_and_earned_rewards.md:74`
  · `++docs/design/64_rebuild_handoff/C_engine_map.md:61,212,246` · `docs/design/70_engine_map/S02_readers.md:74,132,350,459–460` · `++docs/design/70_engine_map/S03_things.md:309`
  · `++docs/design/70_engine_map/S04_lasting_facts.md:223` · `++docs/design/70_engine_map/S07_several_players.md:133` · `+docs/design/70_engine_map/S08_history.md:458`
  · `++docs/design/70_engine_map/S10_model_calls.md:151` · `docs/design/71_two_trees.md:49,167` · `+docs/design/71_two_trees/FC3.md:15,90,101`
  · `+docs/design/71_two_trees/RAW.md:87,229,300,446,570` · `+docs/design/71_two_trees/T2.md:30,32,34` · `+docs/design/71_two_trees/T3.md:66–67`
  · `+docs/design/71_two_trees/T5.md:1,10,16,33,67,70` · `++docs/design/72_engine_plan/PATHS_THINGS.md:274` · `++docs/measure/62_trial/base-files.sha256:1019,1931`
  · `+docs/measure/62_trial/c0.md:32`

### Tools and tests

#### c124

**First Domino prebuild**  Prebuild only. Outside normal script discovery. No runtime switch, campaign enrollment or ordinary call found.

- **Focus files**  `tools/sim/prebuild/first_domino_c124_test.py`
- **Documents and evidence**  `++docs/design/00_start_here/D3.md:13` · `++docs/design/00_start_here/FC_front.md:128` · `++docs/design/49_starting_gifts/assigned-c.md:80,82,84`
  · `++docs/design/49_starting_gifts/assignments.md:20` · `++docs/design/49_starting_gifts/groups-c.md:39,41` · `+docs/design/49_starting_gifts/index.md:21,44,48,130,164`
  · `++docs/design/49_starting_gifts/prebuild_checks.md:31,37,53` · `++docs/design/49_top_200_starting_gifts.md:3,30,55,77,87` · `++docs/design/66_things_taken_and_made/C_build_survey.md:306`
  · `docs/design/71_two_trees.md:46,61` · `+docs/design/71_two_trees/FC3.md:23` · `+docs/design/71_two_trees/RAW.md:491–503,512–515` · `+docs/design/71_two_trees/T2.md:1,29,45,70,74`
  · `++docs/design/73_first_unfamiliar_action/FC_DRAFT2.md:140` · `++docs/measure/62_trial/base-files.sha256:1742`

#### c153

**Turn evidence packs**  Offline cards. Both the page and action benches consume the pack. Retire the pack last among those clients.

- **Focus files**  `+tools/sim/turn_evidence_pack_c153_test.py` · `tools/turn_evidence_pack.py`
- **Other tools**  `tools/action_inference.py:20` · `tools/page_helper.py:^27 / 137`
- **Documents and evidence**  `++docs/design/00_start_here/D3.md:62,70` · `++docs/design/55_open_ended_actions.md:160` · `++docs/design/56_persistent_physical_results.md:176`
  · `++docs/design/57_the_dungeon_master.md:14` · `++docs/design/59_deeds_and_earned_rewards.md:281` · `++docs/design/62_conditions_and_triggers_trial.md:363`
  · `+docs/design/64_rebuild_handoff/A_codex_docs.md:128` · `docs/design/71_two_trees.md:61` · `+docs/design/71_two_trees/FC3.md:24` · `+docs/design/71_two_trees/RAW.md:52,532`
  · `+docs/design/71_two_trees/T2.md:30,32,34` · `+docs/design/71_two_trees/T3.md:1,22,89–90,139` · `++docs/measure/62_trial/base-files.sha256:403–408,2018,2088`
  · `++docs/measure/gm_stage1_c153/blind_courier.md` · `++docs/measure/gm_stage1_c153/blind_inn.md` · `++docs/measure/gm_stage1_c153/freeze.json:8` · `docs/measure/gm_stage1_c153/report.md:3,47`
  · `+docs/measure/gm_stage1_c153/sources.json` · `++docs/measure/gm_stage1_c153/supplement.json` · `docs/measure/gm_stage2_c154/report.md:99`

#### c165

**Page helper**  Offline model review of captured pages. A shadow tool imports it. Keep its input definition and historical interpretation accessible.

- **Focus files**  `tools/page_helper.py` · `tools/sim/page_helper_c165_test.py:^8`
- **Tests and fixtures**  `++tools/sim/attachment_coverage_c168_test.py:50` · `++tools/sim/bound_citations_c167_test.py:^8 / 27,45–46` · `++tools/sim/transfer_shadow_c166_test.py:^13 / 110,142`
- **Other tools**  `tools/transfer_shadow.py:@248 / 253`
- **Documents and evidence**  `++docs/design/00_start_here.md:178` · `++docs/design/00_start_here/D3.md:23,72` · `++docs/design/00_start_here/FC_front.md:137`
  · `++docs/design/58_one_game_master_plan.md:106,110,113,123` · `+docs/design/64_rebuild_handoff/A_codex_docs.md:194` · `++docs/design/70_engine_map/S06_record_and_page.md:653`
  · `++docs/design/70_engine_map/S09_prior_audits.md:42,210` · `docs/design/71_two_trees.md:48,61` · `+docs/design/71_two_trees/FC3.md:25–28` · `+docs/design/71_two_trees/RAW.md:64,544`
  · `+docs/design/71_two_trees/T4.md:1,17–20,48` · `++docs/measure/62_trial/base-files.sha256:1098,1685`

#### c166

**Transfer shadow**  A retained gift test imports this offline collector. Preserve that setup and its ordinary assertions before removal.

- **Focus files**  `++tools/sim/transfer_shadow_c166_test.py:^13` · `tools/transfer_shadow.py`
- **Tests and fixtures**  `tools/sim/gift_handover_c169_test.py:^12 / 45,66`
- **Documents and evidence**  `++docs/design/00_start_here.md:178` · `++docs/design/00_start_here/D3.md:23,72` · `++docs/design/00_start_here/FC_front.md:137`
  · `++docs/design/58_one_game_master_plan.md:106,109,113,135` · `+docs/design/64_rebuild_handoff/A_codex_docs.md:194` · `++docs/design/68_step1_things_held_one_way/S1_custody.md:363,512`
  · `++docs/design/70_engine_map/S03_things.md:351` · `++docs/design/70_engine_map/S07_several_players.md:560` · `++docs/design/70_engine_map/S09_prior_audits.md:42,210`
  · `docs/design/71_two_trees.md:61` · `+docs/design/71_two_trees/FC3.md:26` · `+docs/design/71_two_trees/RAW.md:65,545` · `+docs/design/71_two_trees/T4.md:17–18,48`
  · `++docs/measure/62_trial/base-files.sha256:2007,2083`

#### c167

**Bound citations**  A mode of the shared page helper. Check both its command-line name and its evidence fields.

- **Focus files**  `tools/page_helper.py` · `++tools/sim/bound_citations_c167_test.py:^8`
- **Tests and fixtures**  `++tools/sim/attachment_coverage_c168_test.py:50–51` · `tools/sim/page_helper_c165_test.py:^8 / 57–58,69,74,76–77,79–83,85,89,91,97`
  · `++tools/sim/transfer_shadow_c166_test.py:^13 / 110,142`
- **Other tools**  `tools/transfer_shadow.py:@248 / 253`
- **Documents and evidence**  `++docs/design/00_start_here.md:178` · `++docs/design/00_start_here/D3.md:23,72` · `++docs/design/00_start_here/FC_front.md:137`
  · `++docs/design/58_one_game_master_plan.md:110,113,123` · `+docs/design/64_rebuild_handoff/A_codex_docs.md:194` · `++docs/design/70_engine_map/S09_prior_audits.md:42,210`
  · `docs/design/71_two_trees.md:61` · `+docs/design/71_two_trees/FC3.md:25–28` · `+docs/design/71_two_trees/RAW.md:66,546` · `+docs/design/71_two_trees/T4.md:17–20,48`
  · `++docs/measure/62_trial/base-files.sha256:1098,1198`

#### c168

**Attachment coverage**  Test and runtime attach support cross the tool boundary. Keep the retained runtime/CLI and rescue clients.

- **Focus files**  `++tools/sim/attachment_coverage_c168_test.py`
- **Other code and UI**  `llm/runtime.py:520`
- **Tests and fixtures**  `+tools/sim/approaches_826_test.py:711,731,765,770,774,837,839` · `tools/sim/page_helper_c165_test.py:95` · `++tools/sim/relief_game_check_c210_test.py:5`
  · `++tools/sim/server_522_test.py:241` · `++tools/sim/slots_536_test.py:121,125`
- **Other tools**  `tools/action_inference.py:462` · `tools/page_helper.py:160` · `+tools/relief_game_check.py:421` · `tools/road_rescue_live.py:722` · `tools/runtime_cli.py:116`
- **Documents and evidence**  `++docs/design/00_start_here.md:178` · `++docs/design/00_start_here/D3.md:23,72` · `++docs/design/00_start_here/FC_front.md:137`
  · `++docs/design/58_one_game_master_plan.md:123` · `+docs/design/64_rebuild_handoff/A_codex_docs.md:194` · `++docs/design/70_engine_map/S09_prior_audits.md:42,210`
  · `docs/design/71_two_trees.md:61` · `+docs/design/71_two_trees/FC3.md:28,118,133` · `+docs/design/71_two_trees/RAW.md:67,321,547` · `+docs/design/71_two_trees/T4.md:17,20,37,48`
  · `++docs/measure/62_trial/base-files.sha256:1172`

#### c185

**Action inference bench**  Its frozen-input evaluation and reopened checkout use the other diagnostic adapters. The declaration trial imports it.

- **Focus files**  `tools/action_inference.py` · `+tools/sim/action_inference_c185_test.py` · `++tools/sim/inference_evidence_c185_test.py:^12` · `++tools/sim/reopened_checkout_c185_test.py:^5`
- **Tests and fixtures**  `tools/sim/outcome_adapter_c186_test.py:10`
- **Other tools**  `+tools/declaration_trial.py:@298 / 312` · `tools/reader_run.py:265`
- **Documents and evidence**  `++docs/design/00_start_here.md:179` · `++docs/design/00_start_here/D3.md:24,72` · `++docs/design/00_start_here/FC_front.md:138`
  · `++docs/design/59_deeds_and_earned_rewards.md:34,36,38,48` · `+docs/design/64_rebuild_handoff/A_codex_docs.md:213,215` · `++docs/design/70_engine_map/S01_turn.md:404`
  · `docs/design/70_engine_map/S02_readers.md:396` · `+docs/design/70_engine_map/S08_history.md:347` · `docs/design/71_two_trees.md:61` · `+docs/design/71_two_trees/FC3.md:28–29`
  · `+docs/design/71_two_trees/RAW.md:81,564` · `+docs/design/71_two_trees/T4.md:20,37–38,48` · `docs/design/72_engine_plan.md:2855` · `++docs/design/72_engine_plan/PATHS_PARTS.md:159`
  · `++docs/design/72b_b2_to_b5_amended/S_MOVE.md:1065` · `++docs/design/73_first_unfamiliar_action/FC_DRAFT2.md:140` · `++docs/measure/62_trial/base-files.sha256:1063,1070,1140,1499,1829`

#### c186

**Diagnostic reader and recovery family**  Tools enable the comparison, yet normal interpreter code imports the wrapper. The reader and preview modules also serve several still-enrolled trials.

- **Focus files**  `+llm/choice_reader.py:^7` · `+llm/contrast_reader.py:^10` · `+llm/invoice_reader.py:^8` · `+llm/outcome_reader.py` · `+llm/preview_reader.py:^8`
  · `llm/route_policy_reader.py:^9` · `+scenes/inference_frame.py` · `scenes/inference_trial.py` · `scenes/route_policy.py:^5` · `++tools/checkout_recovery.py`
  · `tools/outcome_adapter.py:@94,97,101,104,107,110,113,133,179,183,185` · `tools/posted_checkout.py:@152` · `++tools/sim/checkout_recovery_c186_test.py:^9–11`
  · `+tools/sim/choice_reader_c186_test.py:^7` · `+tools/sim/contrast_reader_c186_test.py:^8` · `++tools/sim/inference_frame_c186_test.py:^11–12`
  · `+tools/sim/inference_isolation_c186_test.py:^11–13` · `++tools/sim/inference_objects_c186_test.py:^8` · `++tools/sim/invoice_concession_c186_test.py:^11,13`
  · `+tools/sim/invoice_reader_c186_test.py:^10–11` · `tools/sim/outcome_adapter_c186_test.py` · `+tools/sim/outcome_reader_c186_test.py:^7` · `++tools/sim/posted_checkout_c186_test.py:^9–11`
  · `+tools/sim/preview_reader_c186_test.py:^6,42` · `++tools/sim/route_policy_c186_test.py:^10–12`
- **Imports and uses**  `llm/declaration_graph.py:^11 / 122` · `llm/support_axis.py:^10 / 23` · `scenes/purchase_declaration.py:@528 / 530` · `scenes/purchase_proposal.py:@33 / 34`
  · `scenes/scoped_journey.py:^5,7 / @68 / 59,64–65,70–71,73` · `scenes/typed_market.py:@650 / 653` · `scenes/world.py:@3758,5158 / 3764–3766,3795,3830,3865,5172`
- **Other code and UI**  `llm/contracts.py:1395` · `scenes/purchase_terms.py:257` · `+scenes/trade_narration.py:9,376`
- **Tests and fixtures**  `++tools/sim/declaration_trial_c200_test.py:19` · `++tools/sim/deed_marks_c204_test.py:10` · `tools/sim/deed_turn_c204_test.py:13`
  · `++tools/sim/displayed_price_c195_test.py:^9–10,12 / 25,50–51,131–132,144–145` · `++tools/sim/fallback_wait_c196_test.py:^8–9 / 19,22,24,53` · `++tools/sim/fixtures/reader_cases_c192.json:3`
  · `+tools/sim/listed_price_c194_test.py:^9–11 / 24,27,33,40,49` · `+tools/sim/offer_controls_c205_test.py:14` · `tools/sim/owned_state_633_test.py:286–287`
  · `++tools/sim/prepared_offer_turn_c205_test.py:14` · `++tools/sim/purchase_handoff_c197_test.py:^9–10,12 / 24,33,35` · `+tools/sim/reader_artifacts_c193_test.py:55`
  · `+tools/sim/reader_eval_c192_test.py:^11 / 45,65` · `+tools/sim/reader_run_c192_test.py:43` · `+tools/sim/reader_targets_c193_test.py:^11 / 42–43`
  · `tools/sim/reader_train_c192_test.py:^15 / 92` · `++tools/sim/rule_offers_c205_test.py:13` · `tools/sim/scoped_journeys_c183_test.py:^9–11 / 61,70,91`
  · `tools/sim/selective_offer_c206_test.py:17`
- **Other tools**  `tools/action_inference.py:@266,421,427 / 267,269,276–278,280,392,422,424,428,437,439` · `+tools/declaration_trial.py`
  · `tools/reader_eval.py:^29 / 1,76,136–138,158,160,265–266,392` · `tools/reader_run.py:@257 / 1,83,85,247,277` · `tools/reader_train.py:@84,130 / 106–107,134,293`
- **Documents and evidence**  `++docs/design/00_start_here.md:179` · `++docs/design/00_start_here/D3.md:24,72` · `++docs/design/00_start_here/FC_front.md:138`
  · `++docs/design/59_deeds_and_earned_rewards.md:42,44,46,48,50,66,70,96` · `+docs/design/64_rebuild_handoff/A_codex_docs.md:213,215,481`
  · `++docs/design/64_rebuild_handoff/C_engine_map.md:117` · `++docs/design/66_things_taken_and_made/A_code_survey.md:261`
  · `++docs/design/66_things_taken_and_made/D_fact_check_of_first_draft.md:52` · `++docs/design/67_engine_proposal_revised/A_claude_training_work.md:108,112`
  · `++docs/design/68_step1_things_held_one_way.md:244,551,1079` · `++docs/design/68_step1_things_held_one_way/S1_custody.md:26` · `++docs/design/70_engine_map/FC_A.md:11,23`
  · `++docs/design/70_engine_map/FC_B.md:61` · `++docs/design/70_engine_map/S01_turn.md:265,404` · `docs/design/70_engine_map/S02_readers.md:64,341,351,396,425–427,482–483`
  · `++docs/design/70_engine_map/S03_things.md:311,357` · `++docs/design/70_engine_map/S04_lasting_facts.md:228` · `++docs/design/70_engine_map/S06_record_and_page.md:108,163`
  · `++docs/design/70_engine_map/S07_several_players.md:155,159,414,432,633` · `++docs/design/70_engine_map/S10_model_calls.md:83,108,150,187–191,644–647` · `docs/design/71_two_trees.md:61`
  · `+docs/design/71_two_trees/FC2.md:10,48` · `+docs/design/71_two_trees/FC3.md:30,33–34,91,118,134` · `+docs/design/71_two_trees/RAW.md:82,91,165,175,206–208,216,231,239,249,283,565`
  · `+docs/design/71_two_trees/T2.md:30–31` · `+docs/design/71_two_trees/T3.md:71,119,126` · `+docs/design/71_two_trees/T4.md:29,34–35,37–38,48` · `+docs/design/71_two_trees/T5.md:13–16,18–19`
  · `docs/design/71_two_trees/T6.md:18` · `docs/design/72_engine_plan.md:997,2786` · `++docs/design/72_engine_plan/FC_P1.md:16,23,26,86` · `++docs/design/72_engine_plan/FC_Q2.md:113`
  · `++docs/design/72_engine_plan/PATHS_STANDING.md:373,544` · `++docs/design/72_engine_plan/PATHS_THINGS.md:86,131,136,152,274` · `docs/design/72b_b2_to_b5_amended/RUN.md:222`
  · `++docs/design/72b_b2_to_b5_amended/S_MOVE.md:1065,2261`
  · `++docs/measure/62_trial/base-files.sha256:890,892,899,905,908,910,972–973,1011,1070–1071,1097,1100,1243,1245,1292,1500–1502,1519–1520,1671,1674,1741,1751,1865`

#### c192

**Reader evaluation, run and training**  Offline code and case fixture. Preserve schema, inputs and experiment provenance. These files do not establish a deployed reader.

- **Focus files**  `tools/reader_eval.py` · `tools/reader_run.py:@42,47,134,152,168,177,258` · `tools/reader_train.py:@25,85,131` · `+tools/sim/reader_eval_c192_test.py:^10`
  · `+tools/sim/reader_run_c192_test.py:^8` · `tools/sim/reader_train_c192_test.py:^13–14`
- **Tests and fixtures**  `++tools/sim/displayed_price_c195_test.py:@59 / 60,63,71` · `++tools/sim/fixtures/reader_cases_c192.json`
  · `+tools/sim/reader_artifacts_c193_test.py:^12 / 40,42–43,46–47,49,74,81–82,96–98,111,115–116,121–122,131,134–135,139,144`
  · `+tools/sim/reader_targets_c193_test.py:^12 / 22,28,45–47,57,59,64,76,96,98–99,101,120,125,128,130,134`
- **Documents and evidence**  `++docs/design/00_start_here.md:179` · `++docs/design/00_start_here/D3.md:24` · `++docs/design/00_start_here/FC_front.md:138`
  · `++docs/design/59_deeds_and_earned_rewards.md:94,98,100,102,104,109–113` · `+docs/design/64_rebuild_handoff/A_codex_docs.md:214,216,507`
  · `++docs/design/67_engine_proposal_revised/A_claude_training_work.md:83` · `docs/design/70_engine_map/S02_readers.md:396` · `+docs/design/70_engine_map/S08_history.md:350`
  · `docs/design/71_two_trees.md:49,61` · `+docs/design/71_two_trees/FC2.md:53` · `+docs/design/71_two_trees/FC3.md:31–32` · `+docs/design/71_two_trees/RAW.md:88,571`
  · `+docs/design/71_two_trees/T4.md:37` · `+docs/design/71_two_trees/T5.md:1,11–12,34,68,70` · `++docs/measure/62_trial/base-files.sha256:1105–1107,1418,1803,1805,1807`

#### c193

**Reader targets and artifacts**  Same offline run/train files as c192. Preserve supervised wire format and artifact checks until their consumers go.

- **Focus files**  `tools/reader_run.py:@134,168,177` · `tools/reader_train.py` · `+tools/sim/reader_artifacts_c193_test.py:^12` · `+tools/sim/reader_targets_c193_test.py:^12`
- **Tests and fixtures**  `++tools/sim/fixtures/reader_cases_c192.json` · `+tools/sim/reader_run_c192_test.py:^8 / 23,31,36,38,50,57,60,68,72,76,83,91`
  · `tools/sim/reader_train_c192_test.py:^13 / 68–69,80–83,94,102–103,120,122,124,126,133,137–138,143–146,150`
- **Documents and evidence**  `++docs/design/00_start_here.md:179` · `++docs/design/00_start_here/D3.md:24` · `++docs/design/00_start_here/FC_front.md:138`
  · `++docs/design/59_deeds_and_earned_rewards.md:100,104,109–111,113,118` · `+docs/design/64_rebuild_handoff/A_codex_docs.md:214,216,507`
  · `++docs/design/67_engine_proposal_revised/A_claude_training_work.md:83` · `docs/design/70_engine_map/S02_readers.md:396` · `docs/design/71_two_trees.md:49,61`
  · `+docs/design/71_two_trees/FC2.md:53` · `+docs/design/71_two_trees/FC3.md:31–32` · `+docs/design/71_two_trees/RAW.md:89,572` · `+docs/design/71_two_trees/T4.md:37`
  · `+docs/design/71_two_trees/T5.md:1,11–12,34,68,70` · `++docs/measure/62_trial/base-files.sha256:1106–1107,1418,1802,1806`

#### c194

**Listed-price inquiry**  Diagnostic posted checkout. Frame references can be shared. Keep ordinary displayed prices and an inquiry with no debit.

- **Focus files**  `tools/posted_checkout.py` · `+tools/sim/listed_price_c194_test.py`
- **Other code and UI**  `+engine/interpreter_context.py:33,224` · `+scenes/inference_frame.py:60` · `scenes/inference_trial.py:19,34–35` · `scenes/world.py:3765–3766,3830`
- **Tests and fixtures**  `++tools/sim/displayed_price_c195_test.py:51,96–97,102` · `++tools/sim/invoice_concession_c186_test.py:55` · `+tools/sim/invoice_reader_c186_test.py:46`
  · `++tools/sim/posted_checkout_c186_test.py:62` · `++tools/sim/purchase_handoff_c197_test.py:35`
- **Other tools**  `tools/action_inference.py:@427 / 269,392,424,428,437` · `tools/outcome_adapter.py:@185 / 93,186`
- **Documents and evidence**  `++docs/design/59_deeds_and_earned_rewards.md:50,70` · `docs/design/71_two_trees.md:49,61` · `+docs/design/71_two_trees/FC3.md:33`
  · `+docs/design/71_two_trees/RAW.md:90,573` · `+docs/design/71_two_trees/T5.md:1,13,34,67,69–70` · `++docs/measure/62_trial/base-files.sha256:1100,1546`

#### c196

**Conditional fallback wait**  Diagnostic outcome adapter. Preserve default wait routing and the distinction between a condition and an unconditional wait.

- **Focus files**  `tools/outcome_adapter.py` · `++tools/sim/fallback_wait_c196_test.py:^9`
- **Tests and fixtures**  `++tools/sim/checkout_recovery_c186_test.py:^11 / 43` · `++tools/sim/displayed_price_c195_test.py:^12 / 51,132,145`
  · `+tools/sim/inference_isolation_c186_test.py:^13 / 55` · `++tools/sim/invoice_concession_c186_test.py:^13 / 55` · `+tools/sim/invoice_reader_c186_test.py:^11 / 45`
  · `+tools/sim/listed_price_c194_test.py:^11 / 33` · `++tools/sim/posted_checkout_c186_test.py:^11 / 62` · `++tools/sim/purchase_handoff_c197_test.py:^12 / 35`
  · `++tools/sim/route_policy_c186_test.py:^12 / 88` · `tools/sim/scoped_journeys_c183_test.py:^11 / 70`
- **Other tools**  `tools/action_inference.py:@266 / 267,439`
- **Documents and evidence**  `++docs/design/59_deeds_and_earned_rewards.md:46` · `docs/design/70_engine_map/S02_readers.md:64` · `docs/design/71_two_trees.md:49,61`
  · `+docs/design/71_two_trees/FC3.md:30,34,134` · `+docs/design/71_two_trees/RAW.md:92,575` · `+docs/design/71_two_trees/T4.md:37–38` · `+docs/design/71_two_trees/T5.md:1,15,34,67,70`
  · `++docs/measure/62_trial/base-files.sha256:1097,1378`

#### c203

**Displayed evidence comparison**  Optional offline map or shop comparison. No ordinary enrollment found. Keep the real displays.

- **Focus files**  `tools/evidence_comparison.py` · `++tools/sim/displayed_evidence_c203_test.py:^5`
- **Documents and evidence**  `++docs/design/66_things_taken_and_made/B_records_survey.md:177` · `docs/design/71_two_trees.md:49,61` · `+docs/design/71_two_trees/FC3.md:35`
  · `+docs/design/71_two_trees/RAW.md:99,582` · `+docs/design/71_two_trees/T5.md:1,22,34,67,70` · `++docs/measure/62_trial/base-files.sha256:1076,1344`

### Mixed boundaries kept under D28

#### c130

**Mixed work barter**  Only the pilot branch is in scope. Keep ordinary work and per-person memory.

- **Focus files**  `+scenes/work_barter.py` · `+tools/sim/work_barter_c130_test.py:^158`
- **Imports and uses**  `scenes/agreement_reader.py:@438,474,493 / 439–440,479,481,494,509–510,512` · `scenes/lodging_agreement.py:^6 / 38,46,58,108,112,210,226,260,274,277,279`
  · `+scenes/spoken_commitment.py:@103 / 104` · `scenes/work_actions.py:@95,261,265 / 99–100,262,266–268` · `scenes/world.py:@3880,3991 / 2419,3884,3990,3993,5964`
- **Other code and UI**  `engine/data_check.py:1896` · `+npc/models.py:63,70–71` · `+scenes/custody_return.py:217` · `+scenes/shop_actions.py:53,414` · `scenes/typed_market.py:813`
  · `++storage/statehash.py:212,238,251,269`
- **Data and recordings**  `+data/rules/audit_log.yaml:36` · `+data/rules/budget.yaml:31,54` · `data/rules/work.yaml:12–28`
- **Tests and fixtures**  `+tools/sim/line_patterns_648_test.py:169` · `++tools/sim/work_consent_c147_test.py:^7 / 76,78,126,133,156,161`
- **Documents and evidence**  `++docs/design/54_game_master_build_plan.md:23,77,131` · `++docs/design/54_game_master_build_review.md:14`
  · `++docs/design/64_rebuild_handoff/C_engine_map.md:64,118,212` · `++docs/design/70_engine_map/FC_B.md:84` · `++docs/design/70_engine_map/S01_turn.md:312,426,547`
  · `docs/design/70_engine_map/S02_readers.md:321,357` · `++docs/design/70_engine_map/S03_things.md:209,309,353,402` · `++docs/design/70_engine_map/S04_lasting_facts.md:222`
  · `++docs/design/70_engine_map/S05_improvised_and_world.md:456` · `++docs/design/70_engine_map/S07_several_players.md:162` · `+docs/design/70_engine_map/S08_history.md:357`
  · `++docs/design/70_engine_map/S10_model_calls.md:117,220,262,290,651` · `docs/design/71_two_trees.md:46,59,142` · `+docs/design/71_two_trees/FC2.md:36`
  · `+docs/design/71_two_trees/FC3.md:13–14,68,138` · `+docs/design/71_two_trees/RAW.md:35,46,53,121,158,331,342,509` · `+docs/design/71_two_trees/T2.md:1,27,30–32,34,44,63,69,73–74`
  · `+docs/design/71_two_trees/T3.md:16,23,66–67,94` · `+docs/design/71_two_trees/T5.md:10` · `docs/design/72_engine_plan.md:1629` · `++docs/design/72_engine_plan/FC_P1.md:31`
  · `++docs/design/72_engine_plan/FC_P2.md:10` · `++docs/design/72b_b2_to_b5_amended/S_MOVE.md:1063,1806` · `++docs/design/72b_b2_to_b5_amended/S_OUT.md:1330`
  · `++docs/measure/62_trial/base-files.sha256:1035,2062` · `docs/measure/gm_stage1_c153/report.md:18–19,21`

#### c131

**Mixed shop buttons**  Keep the ordinary Buy control and recipient. The trial scope, generation and offer binding have separate replay metadata.

- **Focus files**  `++tools/sim/market_click_c131_test.py` · `tools/sim/market_customer_c131_test.py` · `++tools/sim/market_refresh_c131_test.py` · `++tools/sim/market_replay_c131_test.py`
- **Other code and UI**  `engine/actor.py:215` · `engine/data_check.py:1900` · `engine/recording.py:245–257`
  · `+scenes/shop_actions.py:1302–1303,1316–1317,1319,1321,1323–1325,1335,1338,1342,1345,1349,1354,1390,1421,1426,1442–1443,1447,1456` · `scenes/world.py:934,1474,1508`
  · `storage/campaign.py:316,680` · `++ui/gui/web/game_panes.js:60`
- **Data and recordings**  `data/rules/inventory.yaml:14`
- **Tests and fixtures**  `++tools/sim/contested_purchase_c179_test.py:68,78` · `tools/sim/lodging_guest_c154_test.py:11` · `++tools/sim/market_turn_c132_test.py:108,115,128`
  · `tools/sim/owned_state_633_test.py:266` · `++tools/sim/purchase_pane_c182_test.py:64,91,97,137,149–150,165,212,237,258` · `tools/sim/road_rescue_c210_test.py:335`
  · `++tools/sim/stale_buy_874_test.py:3,14,281,289,299–300,308,310,312,314,318,321,324` · `++tools/sim/turn_purse_c306_test.py:360`
- **Other tools**  `tools/rerun.py:434–437,530,537,549`
- **Documents and evidence**  `++AGENTS.md:37–38` · `++docs/design/44a_phone_handoff.md:60` · `++docs/design/69_step2_result_first/S2_telling.md:222,410`
  · `++docs/design/70_engine_map/S01_turn.md:746` · `docs/design/70_engine_map/S02_readers.md:15,88,358` · `++docs/design/70_engine_map/S03_things.md:310,352`
  · `++docs/design/70_engine_map/S07_several_players.md:505–506` · `+docs/design/70_engine_map/S08_history.md:459` · `docs/design/71_two_trees.md:46,59,142`
  · `+docs/design/71_two_trees/FC2.md:36,90` · `+docs/design/71_two_trees/FC3.md:13–14,138` · `+docs/design/71_two_trees/RAW.md:36,112,125,158,280,327,510`
  · `+docs/design/71_two_trees/T2.md:1,32–34,44,64,69,73–74` · `+docs/design/71_two_trees/T4.md:7,34` · `docs/design/72_engine_plan.md:1629` · `++docs/design/72_engine_plan/FC_P2.md:10`
  · `++docs/design/72b_b2_to_b5_amended/S_MOVE.md:850` · `++docs/design/72b_b2_to_b5_amended/S_OUT.md:1329`
  · `++docs/design/75_sale_click_fixes.md:107,190–191,243–244,256–257,262,265,269,275,285,299–300,302,304–305,320,329` · `++docs/design/76_deal_card.md:49`
  · `++docs/measure/62_trial/base-files.sha256:1574–1575,1579–1580` · `+docs/measure/62_trial/c0.md:47`

#### c132

**Mixed typed trade**  Keep real shop and deal actions. Follow the shared typed switch even from IDs with no direct configuration reference.

- **Focus files**  `+engine/typed_trade.py` · `scenes/typed_market.py:^10` · `++tools/sim/market_outgoing_c132_test.py` · `++tools/sim/market_turn_c132_test.py`
  · `++tools/sim/outcome_passage_c132_test.py` · `++tools/sim/trade_narration_c132_test.py` · `++tools/sim/typed_trade_c132_test.py:^6`
- **Imports and uses**  `+engine/purchase_writes.py:^7 / @68,91 / 39,69,80,99–102,104,282,435–436` · `+llm/contrast_reader.py:^9 / 73,75,137` · `scenes/agreement_reader.py:@437,467 / 440,468`
  · `+scenes/checkout_choice.py:^7 / 23` · `+scenes/checkout_tender.py:^4 / 40,51` · `scenes/compound_turn.py:@274 / 279,307` · `scenes/counter_occurrence.py:^5,7 / 34,46,49,53,68–69,82,88`
  · `+scenes/inference_frame.py:^2–3 / 8,12,15,54,58,76,78–79,99,106–107` · `+scenes/inventory_actions.py:@1224 / 1017,1241,1276,1471,1949`
  · `scenes/purchase_declaration.py:^9,12 / 54,68,76,88,101,152,165,340,413,415,445,462,464,476,480,499,546,554,560,593–594,602,608,613–614,628,643–644,675,677,681–682,690,692,702,704,708–709,715,723,734,764–765`
  · `scenes/purchase_proposal.py:^5–6 / 11,15,30,44,94–95` · `scenes/purchase_reference.py:^5 / 47–48` · `scenes/purchase_terms.py:^5 / 95` · `+scenes/seller_product.py:^4 / 20,28`
  · `+scenes/shop_actions.py:@1285,1359,1387–1388 / 315,317,359,391,395,458,498,849,853,1287–1288,1295,1360,1374,1381,1396,1400,1404,1406,1412` · `+scenes/trade_narration.py:@191 / 82,201`
  · `+scenes/work_barter.py:^10 / 175,239,333`
  · `scenes/world.py:@932,2405,2893,3880,3892,3989,6018,6101,6495 / 931,933,1251,1287,1508,2028,2032,2035,2408,2892,2894,3879,3883,3893,3987,3992,3996,4003,6019,6102,6494,6496,7024`
- **Other code and UI**  `engine/data_check.py:1872–1873,1889` · `+engine/deed_history.py:75` · `+engine/interpreter_context.py:23,32–33` · `engine/obligations.py:178`
  · `engine/recording.py:245–257` · `+scenes/audit_actions.py:184` · `+scenes/custody_give.py:129` · `scenes/lodging_agreement.py:369` · `+scenes/mount_actions.py:117`
  · `+scenes/spoken_commitment.py:102` · `scenes/work_actions.py:260`
- **Data and recordings**  `data/rules/inventory.yaml:13,18` · `data/rules/obligations.yaml:12`
- **Tests and fixtures**  `+tools/sim/action_inference_c185_test.py:42` · `++tools/sim/agreement_topic_c156_test.py:12` · `++tools/sim/carried_fact_875_test.py:310,316,320,324`
  · `tools/sim/compound_custody_c170_test.py:18` · `++tools/sim/compound_domains_c170_test.py:62` · `+tools/sim/compound_turn_c170_test.py:36,103`
  · `++tools/sim/counter_occurrence_c182_test.py:70` · `tools/sim/deal_card_878_test.py:917,922–923,927–928,1691,1751` · `++tools/sim/deal_lapse_900_test.py:10,337`
  · `++tools/sim/displayed_price_c195_test.py:76,121` · `tools/sim/gift_handover_c169_test.py:71,104` · `++tools/sim/inference_evidence_c185_test.py:18–19`
  · `++tools/sim/inference_frame_c186_test.py:^10,12 / 39–40,42–43` · `++tools/sim/invoice_concession_c186_test.py:^10,12 / 27–28,30,49,66` · `+tools/sim/line_patterns_648_test.py:161,170`
  · `+tools/sim/listed_price_c194_test.py:^10 / @45 / 44,46–47,57` · `tools/sim/lodging_guest_c154_test.py:11` · `++tools/sim/lodging_room_use_c154_test.py:15`
  · `++tools/sim/lot_actions_c273_test.py:225,306` · `++tools/sim/market_deeds_c176_test.py:^10 / 24,144–145,148–149,153` · `+tools/sim/market_language_c129_test.py:16,56,132,136`
  · `++tools/sim/market_telling_c182_test.py:^8 / 46` · `++tools/sim/payment_purpose_c182_test.py:94` · `++tools/sim/payment_routing_c182_test.py:35`
  · `++tools/sim/phone_pane_clarity_c296_test.py:^12,14 / 45,49,52` · `++tools/sim/posted_checkout_c186_test.py:^8,10 / 40–41,79,83` · `tools/sim/purchase_authority_c182_test.py:46`
  · `++tools/sim/purchase_dispatch_c182_test.py:^9 / 78,85,109` · `++tools/sim/purchase_handoff_c197_test.py:^8,10 / 168–169,204–205`
  · `++tools/sim/purchase_pane_c182_test.py:^9–10 / 51,75,77,94,258` · `++tools/sim/purchase_quote_c182_test.py:^10 / 32,69,242,261,278,280–281`
  · `++tools/sim/purchase_writes_c182_test.py:^8 / 14` · `tools/sim/road_rescue_c210_test.py:335` · `++tools/sim/seller_arithmetic_c182_test.py:46`
  · `++tools/sim/seller_knowledge_c188_test.py:77` · `++tools/sim/seller_product_fact_c188_test.py:60,69` · `++tools/sim/seller_publication_c182_test.py:55`
  · `++tools/sim/seller_purpose_c182_test.py:50` · `+tools/sim/stay_outcome_c148_test.py:^6–7 / 11,79,87–88,90` · `+tools/sim/trade_funds_c128_test.py:19`
  · `++tools/sim/transfer_shadow_c166_test.py:24` · `+tools/sim/work_barter_c130_test.py:25` · `++tools/sim/work_consent_c147_test.py:23`
- **Other tools**  `tools/action_inference.py:107–108` · `++tools/checkout_recovery.py:^2 / 10,50,72` · `tools/posted_checkout.py:^5,7 / 25,31,71,99,118,133,146,162`
  · `tools/rerun.py:434–435,529,536,548`
- **Documents and evidence**  `++AGENTS.md:38` · `++docs/design/54_game_master_build_plan.md:77,137` · `++docs/design/59_deeds_and_earned_rewards.md:24,26,213,260,262`
  · `++docs/design/62a_codex_trial_brief.md:34` · `++docs/design/64_rebuild_handoff/C_engine_map.md:41,64,212` · `++docs/design/68_step1_things_held_one_way/S1_custody.md:594`
  · `++docs/design/69_step2_result_first/R4_build_reader.md:287` · `++docs/design/69_step2_result_first/S2_telling.md:32,359,403` · `++docs/design/70_engine_map/FC_A.md:57`
  · `++docs/design/70_engine_map/FC_B.md:84` · `++docs/design/70_engine_map/S01_turn.md:271–272,312,735,745,844,847,906`
  · `docs/design/70_engine_map/S02_readers.md:15,66,88,141,319,321,355,357,435,466` · `++docs/design/70_engine_map/S03_things.md:95,118,148,299,309,329,352,371,401,406,408–409,413,423–424`
  · `++docs/design/70_engine_map/S04_lasting_facts.md:70,227,248,571` · `++docs/design/70_engine_map/S06_record_and_page.md:655` · `++docs/design/70_engine_map/S07_several_players.md:161,508`
  · `+docs/design/70_engine_map/S08_history.md:327,354,458,460` · `++docs/design/70_engine_map/S10_model_calls.md:59,143,155,197` · `docs/design/71_two_trees.md:46,59,142,159`
  · `+docs/design/71_two_trees/FC2.md:36` · `+docs/design/71_two_trees/FC3.md:13–14,30,66–69,87,91–92,101,134,138–139`
  · `+docs/design/71_two_trees/RAW.md:34,37,47,69,73,79,93,112–113,143,280,397,511` · `docs/design/71_two_trees/T1.md:26` · `+docs/design/71_two_trees/T2.md:1,30–32,34,44,63,65,69,73–74`
  · `+docs/design/71_two_trees/T3.md:16–17,66–67,70–71,94,143` · `+docs/design/71_two_trees/T4.md:7,21–22,27–29,34,40` · `+docs/design/71_two_trees/T5.md:13–14,16`
  · `docs/design/71_two_trees/T6.md:40` · `docs/design/72_engine_plan.md:1629` · `++docs/design/72_engine_plan/FC_P1.md:29` · `++docs/design/72_engine_plan/FC_P2.md:10,33,122`
  · `++docs/design/72_engine_plan/PATHS_THINGS.md:136,274` · `++docs/design/72b_b2_to_b5_amended/S_MOVE.md:1654` · `++docs/design/72b_b2_to_b5_amended/S_OUT.md:180,184,187,512,1369`
  · `++docs/design/76_deal_card.md:49,180,211,215,218–219` · `++docs/design/76a_deal_card_step1.md:264–265,325,501,510,599`
  · `++docs/measure/62_trial/base-files.sha256:871,1030,1578,1583,1672,2000,2026` · `+docs/measure/62_trial/c0.md:47` · `++docs/measure/62_trial/fresh-cases-check-a.md:52`
  · `docs/measure/gm_stage1_c153/report.md:33`

#### c170

**Mixed compound actions**  Keep ordinary multi-step actions, actor ownership and the source words B4 uses. `COMPOUND_ROUTING`.

- **Focus files**  `scenes/compound_routing.py` · `scenes/compound_turn.py:@128,156` · `tools/sim/compound_custody_c170_test.py:^10` · `++tools/sim/compound_domains_c170_test.py`
  · `++tools/sim/compound_hearing_c170_test.py` · `+tools/sim/compound_reader_c170_test.py:^10` · `+tools/sim/compound_turn_c170_test.py`
- **Imports and uses**  `+scenes/custody_return.py:@187 / 49,97,177,185–186,188–189,191,214,251,259,359`
  · `scenes/world.py:@2401,3533,3602,3950,3955,5838,6104 / 1395,1400,2400,2402,2408,2448,3064,3071,3464–3465,3472–3473,3565,3584,3613–3614,3666,3715–3716,3952,3954,3956,5787,5837,5839,6105`
- **Other code and UI**  `config.py:124` · `+engine/deed_history.py:12,14` · `engine/inventory.py:602` · `+engine/streams.py:165` · `scenes/agreement_reader.py:646`
  · `+scenes/audit_actions.py:275,298,334` · `+scenes/custody_give.py:84,90–91,95,136,138–139` · `+scenes/inventory_actions.py:110,612,1226,1253,1258,1515,1532` · `scenes/journey_sequence.py:60`
  · `scenes/pack_observation.py:86` · `+scenes/party_actions.py:894,1087` · `scenes/purchase_declaration.py:510,525,543–544,549,566–567,592,594` · `+scenes/shop_actions.py:51`
  · `+scenes/trade_narration.py:190` · `scenes/typed_market.py:489,491,548–549,568,571,580` · `storage/campaign.py:886,889,896,900,903,905,922`
- **Tests and fixtures**  `++tools/sim/by_name_c307_test.py:1` · `++tools/sim/coin_direction_806_test.py:106,133,151` · `++tools/sim/deed_recovery_c175_test.py:14`
  · `tools/sim/finder_census_c267_test.py:9,132,140` · `++tools/sim/purchase_quote_c182_test.py:240` · `++tools/sim/question_ownership_c181_test.py:42` · `tools/sim/road_rescue_c210_test.py:25`
  · `++tools/sim/road_rescue_live_cli_c210_test.py:92` · `++tools/sim/wrong_lot_c312_test.py:52,55,58,72,76`
- **Other tools**  `tools/outcome_adapter.py:194`
- **Documents and evidence**  `++docs/design/00_start_here/D3.md:28` · `++docs/design/59_deeds_and_earned_rewards.md:203` · `++docs/design/61_action_contract_build_plan.md:82,213`
  · `++docs/design/63_lines_of_several_actions.md:89` · `+docs/design/64_rebuild_handoff/A_codex_docs.md:296–297,445,500` · `++docs/design/64_rebuild_handoff/C_engine_map.md:212`
  · `++docs/design/66_things_taken_and_made/C_build_survey.md:82` · `++docs/design/68_step1_things_held_one_way.md:217,243,518,524,544,615,867,920`
  · `++docs/design/68_step1_things_held_one_way/S1_custody.md:187,201,254,409,424,452,459,641` · `++docs/design/69_step2_result_first.md:304,618`
  · `++docs/design/69_step2_result_first/R4_build_reader.md:175,199,294` · `++docs/design/69_step2_result_first/R4_quality_reader.md:56,247`
  · `++docs/design/69_step2_result_first/S2_telling.md:189,195,382` · `docs/design/70_engine_map.md:133` · `++docs/design/70_engine_map/FC_A.md:11,23,41–42`
  · `++docs/design/70_engine_map/FC_B.md:22–23,49–50,61,93,111` · `++docs/design/70_engine_map/S01_turn.md:269–270,304–305,325,432,793`
  · `docs/design/70_engine_map/S02_readers.md:56,69,102,324,326,347–348,392,422,438,471` · `++docs/design/70_engine_map/S03_things.md:11,230,309,311,350,423–424`
  · `++docs/design/70_engine_map/S06_record_and_page.md:108,152,221–222,247,257,266,273,277,284,702` · `++docs/design/70_engine_map/S07_several_players.md:30,152,425,431`
  · `+docs/design/70_engine_map/S08_history.md:359,458,460` · `++docs/design/70_engine_map/S09_prior_audits.md:128` · `++docs/design/70_engine_map/S10_model_calls.md:59,83,148,193,196,648`
  · `docs/design/71_two_trees.md:59,142` · `+docs/design/71_two_trees/FC2.md:36` · `+docs/design/71_two_trees/FC3.md:13–14,138`
  · `+docs/design/71_two_trees/RAW.md:69,113,115,126,131,136,146,152,172,179,202,245,300,328,474,549` · `+docs/design/71_two_trees/T2.md:30,34`
  · `+docs/design/71_two_trees/T3.md:94,100,104,114,119,126` · `+docs/design/71_two_trees/T4.md:21–22,27,34,46,60` · `+docs/design/71_two_trees/T5.md:10,16`
  · `docs/design/72_engine_plan.md:1629,2786` · `++docs/design/72_engine_plan/FC_P1.md:16` · `++docs/design/72_engine_plan/FC_P2.md:10,57` · `++docs/design/72_engine_plan/FC_Q2.md:128`
  · `++docs/design/72_engine_plan/FC_Q3.md:286,290` · `++docs/design/72_engine_plan/FC_Q4.md:69–70,74` · `++docs/design/72_engine_plan/PATHS_STANDING.md:373,544`
  · `++docs/design/72_engine_plan/PATHS_THINGS.md:152,169` · `++docs/design/72_engine_plan/R1.md:18,67,75,146,223,228` · `docs/design/72a_b1_one_resolver/FACTS.md:71`
  · `++docs/design/72a_b1_one_resolver/FC_B1.md:68` · `++docs/design/72a_b1_one_resolver/FC_B1b.md:211` · `++docs/design/72a_b1_one_resolver/FC_B1d.md:96`
  · `++docs/design/72a_b1_one_resolver/R1_build_reader.md:73` · `++docs/design/72b_b2_to_b5_amended/FC_A.md:269` · `++docs/design/72b_b2_to_b5_amended/FC_D.md:80`
  · `++docs/design/72b_b2_to_b5_amended/S_MOVE.md:246,1505,1520,1553,1969,1971–1972,1979,2009–2010,2018,2028,2034,2039,2045,2053,2094,2103,2162,2182,2207,2210,2214–2215`
  · `++docs/design/72b_b2_to_b5_amended/S_OUT.md:1494` · `++docs/design/76a_deal_card_step1.md:316` · `docs/design/77_engine_fault_fixes.md:369`
  · `++docs/measure/62_trial/base-files.sha256:947–948,1271–1275` · `+docs/measure/62_trial/c0.md:41` · `++docs/measure/62_trial/fresh-cases-check-a.md:51`

#### c181

**Mixed improvised effects**  Preserve the default act behavior, pending question owner and historical ruling protocol. `IMPROVISED_EFFECT_CHOICES`.

- **Focus files**  `++tools/sim/improvised_effect_c181_test.py` · `++tools/sim/question_ownership_c181_test.py` · `++tools/sim/ruling_recording_c181_test.py`
- **Other code and UI**  `config.py:17` · `engine/act.py:25,233,237–238,295,301,355–356,365–366,387–388,585,829,832–833,843,846,915,1167,1232,1271` · `+engine/improv_material.py:72,125,170`
  · `engine/recording.py:245–257` · `engine/registered_opening.py:111` · `engine/road_rescue.py:96` · `+engine/world_improv.py:2,199,245,256,265,268–269,298,308,310,331`
  · `llm/contracts.py:2003,2006` · `scenes/contract_ruling.py:41,77` · `scenes/world.py:1395,1400,3464–3465,3472–3473,3558,3561,3666,3715–3716`
  · `storage/campaign.py:886,889,892,896,900,903,905,922`
- **Tests and fixtures**  `++tools/sim/act_595_test.py:19,196` · `+tools/sim/act_grammar_606_test.py:53,55,74,77,80,84–85,172–174,207` · `+tools/sim/act_switch_603_test.py:13,51,72,147`
  · `+tools/sim/append_paths_590_test.py:81` · `+tools/sim/contract_ruling_c209_test.py:21` · `+tools/sim/improv_test.py:7,51` · `+tools/sim/nightrun_review_test.py:121`
  · `++tools/sim/road_offer_c210_test.py:463` · `tools/sim/road_rescue_c210_test.py:23`
- **Other tools**  `tools/action_inference.py:434` · `tools/rerun.py:59,63,65–66,71,434–435`
- **Documents and evidence**  `++docs/design/00_start_here.md:179` · `++docs/design/00_start_here/D3.md:24,72` · `++docs/design/00_start_here/FC_front.md:138`
  · `++docs/design/59_deeds_and_earned_rewards.md:170,172,241` · `++docs/design/60_shared_consequences_in_play.md:22` · `+docs/design/64_rebuild_handoff/A_codex_docs.md:212,215`
  · `++docs/design/64_rebuild_handoff/C_engine_map.md:192` · `++docs/design/67_engine_proposal_revised.md:260,523,1246,1258,1639,2044` · `++docs/design/70_engine_map/FC_B.md:85`
  · `++docs/design/70_engine_map/S01_turn.md:78,856` · `docs/design/70_engine_map/S02_readers.md:354` · `++docs/design/70_engine_map/S04_lasting_facts.md:139,499,605`
  · `++docs/design/70_engine_map/S05_improvised_and_world.md:68,70,97,148,221,223,323,341,565,579,605,612` · `++docs/design/70_engine_map/S07_several_players.md:498,535`
  · `++docs/design/70_engine_map/S10_model_calls.md:153` · `docs/design/71_two_trees.md:59,126,184,224,240,257` · `+docs/design/71_two_trees/FC1.md:37`
  · `+docs/design/71_two_trees/FC2.md:20,49,73,90` · `+docs/design/71_two_trees/FC3.md:13–14,138` · `+docs/design/71_two_trees/RAW.md:78,125,127,201,300,327,454,560`
  · `+docs/design/71_two_trees/T4.md:33,39,46,62` · `+docs/design/71_two_trees/T5.md:20,59` · `docs/design/72_engine_plan.md:1630,1632,1655,3173,3753`
  · `++docs/design/72_engine_plan/ACTS_TODAY.md:31,85,108,243` · `++docs/design/72_engine_plan/FC_P1.md:62` · `++docs/design/72_engine_plan/FC_P2.md:10–11,23,50,89,112`
  · `++docs/design/72_engine_plan/PATHS_PARTS.md:35,92–94,134` · `++docs/design/72_engine_plan/PATHS_STANDING.md:406,408,532` · `++docs/design/72_engine_plan/PATHS_THINGS.md:122`
  · `++docs/design/72b_b2_to_b5_amended/S_OUT.md:1290` · `++docs/measure/62_trial/base-files.sha256:1497,1793,1875` · `+docs/measure/62_trial/c0.md:36`

#### c201

**Mixed physical placement**  Preserve the ordinary verb guard and the limits it enforces until the stage 4b replacement. Keep shared object and observer behavior. `PHYSICAL_PLACEMENT`.

- **Focus files**  `data/rules/physical_placement.yaml` · `+data/rules/placement_pilot.yaml` · `engine/physical_placement.py` · `+scenes/placement_pilot.py:^7` · `+scenes/placement_play.py:^4,6`
  · `+scenes/placement_reading.py` · `++tools/sim/improv_outcome_c201_test.py` · `+tools/sim/physical_placement_c201_test.py:^9–10 / @76` · `++tools/sim/placement_pilot_c201_test.py`
  · `+tools/sim/placement_reader_c201_test.py:^7` · `++tools/sim/road_aid_c201_test.py` · `++tools/sim/ruling_source_c201_test.py`
- **Imports and uses**  `engine/data_check.py:@814,816 / 817,820` · `engine/features.py:@228,320,343,524,535 / 209,227,229,322–323,344–345,523,526,533,536`
  · `engine/objects.py:@115,165,215,251,325 / 116–118,164,166–168,214,217,250,252,261,324,326` · `engine/registered_opening.py:@36 / 35,37`
  · `llm/action_occurrences.py:@283,405,453 / 290,409,458`
  · `scenes/contract_physical.py:^8 / 13,22–23,27,50,60,66,115,172–173,177,188–190,195,215,220,222–223,225,230–231,233,238–239,261,275,278,281–282,298,314,319,323,327,339,346,348,350,362,365–366`
  · `scenes/contract_ruling.py:^8 / 25,48,66,75,193` · `+scenes/inventory_actions.py:@754 / 753,755`
  · `scenes/world.py:@1171,3674,3933 / 1170,1172,3675,3682,3922,3926,3934,4054,4065–4066,4073,7299`
- **Other code and UI**  `config.py:5` · `engine/act.py:570,602–603,731,737–739,774,825,830,842,845,850,853,855,857,859,889,916,1139,1146,1148,1157,1159,1168,1182,1233,1241,1275,1280,1296`
  · `+engine/act_object_scope.py:1,29,34,42,79,82,85,89` · `+engine/act_outcome.py:1,26,90,107,116` · `engine/owned_act.py:86` · `engine/road_rescue.py:160–161`
  · `scenes/road_actions.py:704,745` · `+simlib.py:41,1136`
- **Data and recordings**  `data/rules/act.yaml:26–27,36–37`
- **Tests and fixtures**  `++tools/sim/act_bounded_609_test.py:65` · `++tools/sim/act_done_703_test.py:5` · `++tools/sim/by_name_c307_test.py:1` · `++tools/sim/carried_706_test.py:55`
  · `++tools/sim/contract_physical_c209_test.py:^14 / 53,133,135–136,146` · `tools/sim/deal_card_878_test.py:1698` · `++tools/sim/exact_placement_c209_test.py:38`
  · `++tools/sim/feat_out_624_test.py:90` · `tools/sim/finder_census_c267_test.py:9,132,140` · `tools/sim/holding_move_c269_test.py:^10 / 105` · `++tools/sim/lacked_power_618_test.py:129`
  · `+tools/sim/line_patterns_648_test.py:139–142,217` · `++tools/sim/purse_claims_797_test.py:142` · `++tools/sim/reopened_item_ids_c313_test.py:10,243,252`
  · `++tools/sim/road_default_told_c210_test.py:19,77,107` · `++tools/sim/road_offer_c210_test.py:379` · `tools/sim/road_relief_write_c210_test.py:7,32,86,97`
  · `tools/sim/road_rescue_c210_test.py:21` · `++tools/sim/road_rescue_live_relief_c210_test.py:604,608` · `++tools/sim/sought_ruled_882_test.py:26,76`
  · `++tools/sim/turn_items_c306_test.py:^12 / 130,187,195` · `++tools/sim/turn_record_416_test.py:77` · `++tools/sim/wrong_lot_c312_test.py:52,55,58,72,76`
- **Other tools**  `++tools/purity.py:31–32` · `tools/road_rescue_live.py:427,501` · `++tools/turn_items.py:98–99,102–103,111–112,118,121–123`
- **Documents and evidence**  `++docs/design/61_action_contract_build_plan.md:21,274–275,286,294` · `++docs/design/62_conditions_and_triggers_trial.md:48,364`
  · `++docs/design/62a_codex_trial_brief.md:40` · `docs/design/64_rebuild_handoff.md:480` · `+docs/design/64_rebuild_handoff/A_codex_docs.md:239,332`
  · `++docs/design/64_rebuild_handoff/C_engine_map.md:61,79,201–202,212` · `++docs/design/64_rebuild_handoff/D_codex_design_rounds.md:168,357,364,366,530`
  · `++docs/design/66_things_taken_and_made/A_code_survey.md:65,102,161,225,227–233,237–238,291` · `++docs/design/66_things_taken_and_made/B_records_survey.md:56,59,124,153,164,176`
  · `++docs/design/66_things_taken_and_made/C_build_survey.md:57,263` · `++docs/design/66_things_taken_and_made/D_fact_check_of_first_draft.md:39–40,91`
  · `++docs/design/68_step1_things_held_one_way.md:199,831` · `++docs/design/68_step1_things_held_one_way/S1_custody.md:73–75,341,364`
  · `++docs/design/69_step2_result_first/R4_build_reader.md:166` · `++docs/design/69_step2_result_first/R4_quality_reader.md:44,251` · `++docs/design/69_step2_result_first/S2_telling.md:380,386`
  · `++docs/design/70_engine_map/FC_A.md:23` · `++docs/design/70_engine_map/FC_B.md:61` · `++docs/design/70_engine_map/S01_turn.md:261,298,300,333,427,743`
  · `docs/design/70_engine_map/S02_readers.md:61,114–115,341,344,371,374,392,425` · `++docs/design/70_engine_map/S03_things.md:35–36,53,85,87,204,262,270,319,330,355,393–394,396`
  · `++docs/design/70_engine_map/S04_lasting_facts.md:509` · `++docs/design/70_engine_map/S05_improvised_and_world.md:44,98,115,126,148,178,341,572,605,612,676–677,681,691`
  · `++docs/design/70_engine_map/S06_record_and_page.md:164–165` · `++docs/design/70_engine_map/S07_several_players.md:147,158,517` · `+docs/design/70_engine_map/S08_history.md:359`
  · `++docs/design/70_engine_map/S09_prior_audits.md:81,128` · `++docs/design/70_engine_map/S10_model_calls.md:83,147,192–193,648` · `docs/design/71_two_trees.md:49,59,125,188,207`
  · `+docs/design/71_two_trees/FC2.md:19,50,62,74,82,85,90` · `+docs/design/71_two_trees/FC3.md:13–14,112,138`
  · `+docs/design/71_two_trees/RAW.md:97,105,112,127,130,157,180,194,197,222,240,247,282,284,289,300,369,442,580` · `docs/design/71_two_trees/T1.md:26` · `+docs/design/71_two_trees/T3.md:83,126`
  · `+docs/design/71_two_trees/T4.md:35,39,66,75` · `+docs/design/71_two_trees/T5.md:1,17,19–20,28–29,36,42,51,59,66,70`
  · `docs/design/72_engine_plan.md:945,956,1628,1637,2166,2351,2542,3166–3167,3524,3596,3607,3757` · `++docs/design/72_engine_plan/ACTS_TODAY.md:26,45,47`
  · `++docs/design/72_engine_plan/FC_P1.md:16,36,39` · `++docs/design/72_engine_plan/FC_P2.md:10,12,14` · `++docs/design/72_engine_plan/FC_Q2.md:72`
  · `++docs/design/72_engine_plan/FC_Q3.md:49–51,336,391` · `++docs/design/72_engine_plan/FC_Q4.md:31,81,163` · `++docs/design/72_engine_plan/PATHS_PARTS.md:33,119,121,133–134,200`
  · `++docs/design/72_engine_plan/PATHS_STANDING.md:52,54,348,360,362,364,458–460,467,503,510–512,532`
  · `++docs/design/72_engine_plan/PATHS_THINGS.md:38,60,79,81–82,86,89–90,93,119,129–130,132,140,187,224` · `++docs/design/72_engine_plan/R1.md:257`
  · `++docs/design/72a_b1_one_resolver/FC_B1.md:34` · `++docs/design/72b_b2_to_b5_amended.md:523` · `++docs/design/72b_b2_to_b5_amended/FC_A.md:208–209`
  · `++docs/design/72b_b2_to_b5_amended/FC_C.md:128` · `++docs/design/72b_b2_to_b5_amended/FC_D.md:82` · `++docs/design/72b_b2_to_b5_amended/R_B3.md:65`
  · `++docs/design/72b_b2_to_b5_amended/S_MOVE.md:585–588,604–605,607,634,642,662–664,674,763–765,1373–1375,1420,2261` · `++docs/design/72c_build_sheet.md:258`
  · `++docs/design/73_first_unfamiliar_action.md:332,459` · `++docs/design/73_first_unfamiliar_action/FC_DRAFT.md:61–62,78–84,86,110,112,121`
  · `++docs/design/73_first_unfamiliar_action/FC_DRAFT2.md:83,109,140` · `++docs/design/73_first_unfamiliar_action/FC_DRAFT3.md:41,48–49,157`
  · `++docs/design/73_first_unfamiliar_action/RUN_CODE.md:123,151,154,158,162,380–382,1078,1134` · `docs/design/73_first_unfamiliar_action/SUITE.md:30,74,137`
  · `++docs/measure/62_trial/base-files.sha256:148–149,684–685,810,998–1000,1495,1716,1722–1723,1842,1876` · `+docs/measure/62_trial/c0.md:30,65–66` · `++docs/measure/62_trial/c210-fixes.md:92`
  · `++docs/measure/62_trial/fresh-cases-check-a.md:23,29,34` · `++docs/measure/62_trial/fresh-cases-check-b.md:34–37,42–43` · `++docs/measure/62_trial/fresh-cases-freeze.md:29`
  · `++docs/measure/62_trial/handoff-next.md:76` · `++docs/measure/62_trial/relief-check-plan.md:110,186,361` · `docs/measure/62_trial/scripts/guard.sh:11`
