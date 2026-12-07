# Raw facts: what codex/trial-62 adds over the merge base e3171af

Made by scratchpad/trees/raw.py (read-only git and file reads). HEAD: 84da6d1 2026-12-03

- Code and data outside tools and docs: 323 files changed, +40613 -2537; 138 are new files.
- tools/: 387 files changed, +51385 -322.
- Files whose added lines carry at least one cNNN tag: 224 (+38041 lines). Files with none: 99 (+2572 lines).

## A. By feature number

| feature | code files tagged in added lines (tagged lines) | new files among them | tests (files, lines) |
|---|---|---|---|
| c100 | 2 files: engine/ruling.py (2), storage/campaign.py (1) | none | 1, 105 |
| c101 | 2 files: engine/wages.py (5), scenes/work_actions.py (2) | engine/wages.py | 1, 106 |
| c102 | 5 files: data/rules/objects.yaml (1), engine/objects.py (1), engine/operation.py (1), engine/outcome_prose.py (1), scenes/world.py (1) | engine/outcome_prose.py | 1, 171 |
| c103 | 2 files: scenes/world.py (2), llm/contracts.py (1) | none | 1, 79 |
| c104 | 5 files: data/measured/bundle_d_baseline.yaml (2), engine/combat.py (1), scenes/combat_scene.py (1), scenes/part_actions.py (1), storage/campaign.py (1) | none | 2, 387 |
| c105 | 3 files: engine/battlefield_builder.py (2), scenes/party_actions.py (2), services/fight.py (1) | none | 1, 166 |
| c106 | 1 files: scenes/guild_actions.py (1) | none | 1, 113 |
| c107 | 3 files: data/measured/bundle_d_baseline.yaml (1), data/rules/creatures.yaml (1), scenes/encounter_watch.py (1) | scenes/encounter_watch.py | 1, 94 |
| c108 | 5 files: engine/actions.py (2), scenes/encounter_watch.py (2), scenes/plan_repairs.py (2), engine/field.py (1), scenes/world_prompts.py (1) | scenes/encounter_watch.py | 1, 190 |
| c109 | 1 files: engine/features.py (1) | none | 1, 57 |
| c110 | 1 files: scenes/camp_actions.py (3) | none | 1, 96 |
| c111 | 6 files: engine/encounter_prose.py (2), data/measured/bundle_d_baseline.yaml (1), data/rules/creatures.yaml (1), engine/data_check.py (1), engine/hunt_opening.py (1), engine/outcome_prose.py (1) | engine/encounter_prose.py, engine/hunt_opening.py, engine/outcome_prose.py | 1, 327 |
| c112 | 1 files: scenes/world.py (3) | none | 1, 89 |
| c114 | 6 files: engine/combat.py (2), data/rules/ability_slots.yaml (1), data/rules/stages.yaml (1), engine/mercy.py (1), engine/quarry_evidence.py (1), scenes/character_controls.py (1) | engine/mercy.py, engine/quarry_evidence.py, scenes/character_controls.py | 12, 1162 |
| c118 | 2 files: engine/combat.py (3), services/fight.py (2) | none | 2, 275 |
| c119 | 1 files: engine/crossings.py (2) | engine/crossings.py | 1, 184 |
| c121 | 6 files: core/typed.py (1), engine/magic_sense.py (1), engine/quarry.py (1), engine/quarry_evidence.py (1), scenes/combat_scene.py (1), scenes/field_actions.py (1) | engine/magic_sense.py, engine/quarry.py, engine/quarry_evidence.py | 10, 929 |
| c122 | 12 files: engine/law.py (3), engine/public_identity.py (3), engine/standing.py (2), scenes/world.py (2), storage/playerstable.py (2), core/models.py (1), engine/combat.py (1), engine/invitations.py (1) and 4 more | engine/invitations.py, engine/public_identity.py | 9, 1126 |
| c125 | 14 files: engine/observation_answers.py (4), llm/observation_reading.py (4), engine/clock.py (3), data/rules/voice.yaml (2), scenes/camp_actions.py (2), scenes/world.py (2), data/rules/time_words.yaml (1), engine/canon.py (1) and 6 more | engine/observation_answers.py, llm/observation_reading.py, scenes/encounter_watch.py | 4, 577 |
| c126 | 5 files: llm/observation_reading.py (8), engine/observation_answers.py (2), engine/trail_writer.py (2), scenes/encounter_watch.py (1), scenes/world.py (1) | engine/observation_answers.py, engine/trail_writer.py, llm/observation_reading.py, scenes/encounter_watch.py | 8, 764 |
| c128 | 3 files: scenes/trade_narration.py (4), data/rules/budget.yaml (2), data/rules/inventory.yaml (2) | scenes/trade_narration.py | 2, 187 |
| c129 | 2 files: engine/typed_trade.py (4), scenes/typed_market.py (2) | engine/typed_trade.py, scenes/typed_market.py | 1, 175 |
| c130 | 4 files: scenes/work_barter.py (2), data/rules/work.yaml (1), npc/models.py (1), scenes/shop_actions.py (1) | scenes/work_barter.py | 1, 257 |
| c131 | 5 files: scenes/shop_actions.py (3), storage/campaign.py (2), data/rules/inventory.yaml (1), engine/recording.py (1), scenes/world.py (1) | none | 4, 460 |
| c132 | 3 files: data/rules/inventory.yaml (1), data/rules/obligations.yaml (1), scenes/world.py (1) | none | 5, 482 |
| c133 | 2 files: engine/loot.py (1), scenes/world.py (1) | none | 1, 155 |
| c134 | 3 files: engine/combat.py (1), engine/equipment.py (1), engine/sets.py (1) | none | 1, 109 |
| c135 | 4 files: engine/effects.py (2), engine/accessories.py (1), engine/combat.py (1), engine/relics.py (1) | none | 1, 122 |
| c136 | 2 files: engine/combat.py (1), services/fight.py (1) | none | 3, 239 |
| c137 | 2 files: ui/gui/handoff.py (2), ui/gui/bridge.py (1) | ui/gui/handoff.py | 1, 311 |
| c138 | 10 files: data/rules/budget.yaml (2), storage/input_outcomes.py (2), engine/actor.py (1), engine/operation.py (1), engine/session.py (1), scenes/world.py (1), storage/campaign.py (1), storage/migrations.py (1) and 2 more | storage/input_outcomes.py, ui/gui/handoff.py | 1, 561 |
| c139 | 8 files: ui/gui/projection.py (3), storage/input_outcomes.py (2), core/typed.py (1), data/runtime/phone.yaml (1), engine/actor.py (1), storage/campaign.py (1), ui/console.py (1), ui/gui/bridge.py (1) | data/runtime/phone.yaml, storage/input_outcomes.py, ui/gui/projection.py | 1, 420 |
| c140 | 7 files: ui/gui/phone.py (2), ui/gui/phone_http.py (2), ui/gui/phone_profile.py (2), data/runtime/phone.yaml (1), main.py (1), ui/gui/desktop.py (1), ui/gui/phone_keys.py (1) | data/runtime/phone.yaml, ui/gui/desktop.py, ui/gui/phone.py, ui/gui/phone_http.py, ui/gui/phone_keys.py, ui/gui/phone_profile.py | 3, 730 |
| c147 | 1 files: scenes/work_barter.py (2) | scenes/work_barter.py | 1, 186 |
| c148 | 2 files: scenes/trade_narration.py (2), scenes/typed_market.py (2) | scenes/trade_narration.py, scenes/typed_market.py | 1, 142 |
| c149 | 5 files: engine/combat_position.py (3), data/rules/combat.yaml (1), llm/gateway.py (1), llm/passage_checks.py (1), scenes/combat_scene.py (1) | engine/combat_position.py, llm/passage_checks.py | 1, 210 |
| c150 | 4 files: data/rules/routines.yaml (1), engine/arrival_people.py (1), engine/moments.py (1), scenes/world.py (1) | engine/arrival_people.py | 1, 118 |
| c151 | 4 files: engine/markers.py (3), data/rules/objects.yaml (1), engine/objects.py (1), scenes/world.py (1) | engine/markers.py | 2, 216 |
| c152 | 4 files: data/rules/road.yaml (1), engine/journey_clock.py (1), engine/passage_facts.py (1), scenes/world.py (1) | engine/journey_clock.py, engine/passage_facts.py | 1, 208 |
| c153 | 0 files:  | none | 1, 119 |
| c154 | 9 files: scenes/lodging_agreement.py (3), scenes/world.py (3), scenes/work_barter.py (2), config.py (1), data/rules/obligations.yaml (1), engine/recording.py (1), scenes/agreement_reader.py (1), scenes/work_actions.py (1) and 1 more | scenes/agreement_reader.py, scenes/lodging_agreement.py, scenes/work_barter.py | 7, 847 |
| c155 | 5 files: scenes/agreement_reader.py (2), engine/act.py (1), engine/object_work.py (1), engine/objects.py (1), storage/campaign.py (1) | engine/object_work.py, scenes/agreement_reader.py | 2, 307 |
| c156 | 3 files: scenes/agreement_reader.py (10), engine/intent_audit.py (1), scenes/world.py (1) | scenes/agreement_reader.py | 3, 617 |
| c157 | 5 files: engine/features.py (2), config.py (1), scenes/investigation.py (1), scenes/world.py (1), storage/campaign.py (1) | scenes/investigation.py | 4, 414 |
| c158 | 6 files: scenes/investigation.py (5), scenes/part_actions.py (5), scenes/world.py (2), engine/features.py (1), llm/gateway.py (1), scenes/witness_publication.py (1) | scenes/investigation.py, scenes/witness_publication.py | 10, 1559 |
| c159 | 6 files: data/rules/interpret.yaml (2), engine/intent_audit.py (2), llm/contracts.py (2), data/replay/interp_cases.yaml (1), scenes/audit_actions.py (1), scenes/world.py (1) | none | 1, 152 |
| c160 | 7 files: engine/interpreter_context.py (4), engine/operation.py (2), data/rules/interpret.yaml (1), engine/actions.py (1), engine/features.py (1), engine/questions.py (1), storage/campaign.py (1) | engine/interpreter_context.py | 2, 411 |
| c161 | 6 files: scenes/part_actions.py (6), engine/operation.py (2), config.py (1), engine/interpreter_context.py (1), scenes/world.py (1), storage/campaign.py (1) | engine/interpreter_context.py | 3, 648 |
| c162 | 10 files: scenes/object_inspection.py (5), scenes/part_actions.py (5), scenes/material_declaration.py (4), scenes/investigation.py (3), scenes/physical_request.py (2), scenes/witness_publication.py (2), scenes/world.py (2), engine/actor.py (1) and 2 more | scenes/investigation.py, scenes/material_declaration.py, scenes/object_inspection.py, scenes/physical_request.py, scenes/witness_publication.py | 4, 944 |
| c163 | 1 files: scenes/physical_request.py (1) | scenes/physical_request.py | 1, 76 |
| c164 | 5 files: scenes/witness_publication.py (3), engine/passage_facts.py (2), scenes/witness_confidence.py (2), scenes/object_inspection.py (1), scenes/world.py (1) | engine/passage_facts.py, scenes/object_inspection.py, scenes/witness_confidence.py, scenes/witness_publication.py | 2, 466 |
| c165 | 0 files:  | none | 1, 101 |
| c166 | 0 files:  | none | 1, 172 |
| c167 | 0 files:  | none | 1, 66 |
| c168 | 1 files: llm/runtime.py (1) | none | 1, 57 |
| c169 | 8 files: engine/inventory.py (2), scenes/custody_return.py (2), npc/models.py (1), scenes/custody_address.py (1), scenes/custody_give.py (1), scenes/inventory_actions.py (1), scenes/world.py (1), simlib.py (1) | scenes/custody_address.py, scenes/custody_give.py, scenes/custody_return.py | 3, 352 |
| c170 | 13 files: scenes/compound_routing.py (4), scenes/custody_return.py (3), scenes/party_actions.py (2), config.py (1), engine/inventory.py (1), engine/streams.py (1), scenes/agreement_reader.py (1), scenes/compound_turn.py (1) and 5 more | scenes/agreement_reader.py, scenes/compound_routing.py, scenes/compound_turn.py, scenes/custody_give.py, scenes/custody_return.py, scenes/trade_narration.py, scenes/typed_market.py | 5, 902 |
| c171 | 2 files: scenes/field_actions.py (1), scenes/world.py (1) | none | 2, 144 |
| c172 | 3 files: scenes/world.py (2), engine/interpreter_context.py (1), llm/observation_reading.py (1) | engine/interpreter_context.py, llm/observation_reading.py | 1, 93 |
| c175 | 4 files: engine/actor.py (1), engine/deed_history.py (1), llm/contracts.py (1), storage/campaign.py (1) | engine/deed_history.py | 3, 248 |
| c176 | 2 files: scenes/typed_market.py (2), scenes/audit_actions.py (1) | scenes/typed_market.py | 1, 171 |
| c177 | 1 files: engine/presence.py (2) | none | 1, 170 |
| c178 | 3 files: engine/actor.py (2), engine/session.py (1), ui/console.py (1) | none | 1, 125 |
| c179 | 1 files: storage/campaign.py (4) | none | 1, 197 |
| c180 | 2 files: engine/actor.py (1), engine/domain_events.py (1) | none | 1, 75 |
| c181 | 5 files: engine/world_improv.py (5), engine/act.py (2), config.py (1), engine/recording.py (1), storage/campaign.py (1) | none | 3, 283 |
| c182 | 19 files: scenes/typed_market.py (9), scenes/purchase_declaration.py (7), scenes/world.py (5), engine/purchase_writes.py (4), storage/campaign.py (3), scenes/counter_occurrence.py (2), scenes/inventory_actions.py (2), scenes/shop_actions.py (2) and 11 more | engine/purchase_writes.py, engine/typed_trade.py, scenes/checkout_choice.py, scenes/checkout_tender.py, scenes/counter_occurrence.py, scenes/custody_return.py, scenes/purchase_declaration.py, scenes/purchase_terms.py, scenes/trade_narration.py, scenes/typed_market.py, storage/material_writes.py | 17, 2281 |
| c183 | 8 files: scenes/local_journey.py (6), config.py (5), engine/registered_opening.py (3), scenes/spoken_destination.py (3), scenes/journey_motion.py (2), scenes/journey_sequence.py (2), engine/features.py (1), scenes/scoped_journey.py (1) | engine/registered_opening.py, scenes/journey_motion.py, scenes/journey_sequence.py, scenes/local_journey.py, scenes/scoped_journey.py, scenes/spoken_destination.py | 6, 779 |
| c185 | 0 files:  | none | 3, 181 |
| c186 | 9 files: llm/contrast_reader.py (3), scenes/inference_frame.py (2), llm/choice_reader.py (1), llm/invoice_reader.py (1), llm/preview_reader.py (1), llm/route_policy_reader.py (1), scenes/inference_trial.py (1), scenes/purchase_terms.py (1) and 1 more | llm/choice_reader.py, llm/contrast_reader.py, llm/invoice_reader.py, llm/preview_reader.py, llm/route_policy_reader.py, scenes/inference_frame.py, scenes/inference_trial.py, scenes/purchase_terms.py, scenes/route_policy.py | 13, 1204 |
| c187 | 3 files: engine/improv_material.py (3), config.py (2), engine/owned_act.py (2) | engine/improv_material.py, engine/owned_act.py | 2, 259 |
| c188 | 2 files: scenes/seller_product.py (3), config.py (1) | scenes/seller_product.py | 2, 195 |
| c189 | 2 files: config.py (1), scenes/check_actions.py (1) | none | 1, 62 |
| c190 | 4 files: config.py (1), engine/turnlog.py (1), scenes/world.py (1), ui/console.py (1) | none | 1, 222 |
| c191 | 2 files: scenes/spoken_commitment.py (3), config.py (1) | scenes/spoken_commitment.py | 1, 104 |
| c192 | 0 files:  | none | 3, 485 |
| c193 | 0 files:  | none | 2, 290 |
| c194 | 0 files:  | none | 1, 74 |
| c195 | 1 files: scenes/inference_frame.py (1) | scenes/inference_frame.py | 1, 164 |
| c196 | 0 files:  | none | 1, 55 |
| c197 | 6 files: scenes/purchase_proposal.py (2), scenes/purchase_declaration.py (1), scenes/purchase_reference.py (1), scenes/shop_actions.py (1), scenes/trade_narration.py (1), scenes/typed_market.py (1) | scenes/purchase_declaration.py, scenes/purchase_proposal.py, scenes/purchase_reference.py, scenes/trade_narration.py, scenes/typed_market.py | 1, 283 |
| c198 | 10 files: storage/campaign.py (3), engine/shared_support.py (2), scenes/support_actions.py (2), config.py (1), data/rules/shared_support.yaml (1), data/rules/support_actions.yaml (1), data/rules/wording.yaml (1), engine/roads.py (1) and 2 more | data/rules/shared_support.yaml, data/rules/support_actions.yaml, engine/shared_support.py, scenes/shared_road.py, scenes/support_actions.py | 4, 555 |
| c199 | 7 files: llm/support_reader.py (5), llm/support_axis.py (4), scenes/support_axis.py (3), scenes/support_inference.py (3), scenes/support_terms.py (2), config.py (1), engine/operation.py (1) | llm/support_axis.py, llm/support_reader.py, scenes/support_axis.py, scenes/support_inference.py, scenes/support_terms.py | 8, 861 |
| c200 | 16 files: llm/declaration_graph.py (5), engine/declaration_binding.py (4), engine/ferry_order.py (3), scenes/declaration_play.py (3), engine/folio_seal.py (2), config.py (1), data/rules/declaration_actions.yaml (1), data/rules/declaration_effects.yaml (1) and 8 more | data/rules/declaration_actions.yaml, data/rules/declaration_effects.yaml, data/rules/ferry_order.yaml, data/rules/folio_seal.yaml, engine/declaration_binding.py, engine/declaration_effect.py, engine/ferry_order.py, engine/folio_seal.py, llm/declaration_graph.py, scenes/declaration_play.py, scenes/declaration_question.py, ui/gui/projection.py | 9, 1057 |
| c201 | 15 files: engine/act_object_scope.py (4), engine/act_outcome.py (4), scenes/placement_reading.py (4), engine/act.py (3), data/rules/act.yaml (2), scenes/placement_play.py (2), config.py (1), data/rules/physical_placement.yaml (1) and 7 more | data/rules/physical_placement.yaml, data/rules/placement_pilot.yaml, engine/act_object_scope.py, engine/act_outcome.py, engine/owned_act.py, engine/physical_placement.py, scenes/placement_pilot.py, scenes/placement_play.py, scenes/placement_reading.py | 6, 555 |
| c202 | 4 files: core/typed.py (1), data/rules/arcs.yaml (1), engine/data_check.py (1), scenes/field_actions.py (1) | none | 4, 439 |
| c203 | 0 files:  | none | 1, 55 |
| c204 | 6 files: llm/deed_reading.py (4), engine/deed_marks.py (3), scenes/deed_first.py (2), config.py (1), scenes/quest_handover.py (1), scenes/world.py (1) | engine/deed_marks.py, llm/deed_reading.py, scenes/deed_first.py, scenes/quest_handover.py | 6, 551 |
| c205 | 5 files: llm/offer_selection.py (3), engine/deed_marks.py (2), scenes/offer_controls.py (2), scenes/rule_offers.py (2), config.py (1) | engine/deed_marks.py, llm/offer_selection.py, scenes/offer_controls.py, scenes/rule_offers.py | 4, 447 |
| c206 | 1 files: llm/offer_verification.py (2) | llm/offer_verification.py | 1, 168 |
| c207 | 5 files: core/typed.py (1), engine/recording.py (1), ui/gui/handoff.py (1), ui/gui/server.py (1), ui/help_reference.py (1) | ui/gui/handoff.py, ui/help_reference.py | 2, 294 |
| c208 | 10 files: llm/action_reading.py (5), scenes/contract_dialogue.py (4), npc/life.py (2), scenes/pastime_actions.py (2), config.py (1), data/rules/budget.yaml (1), engine/action_contracts.py (1), engine/presence.py (1) and 2 more | engine/action_contracts.py, llm/action_reading.py, scenes/contract_dialogue.py, ui/gui/projection.py | 1, 600 |
| c209 | 13 files: llm/action_occurrences.py (4), scenes/contract_ruling.py (4), data/rules/physical_placement.yaml (2), engine/action_planner.py (2), scenes/contract_physical.py (2), scenes/seat_speech.py (2), config.py (1), data/rules/action_contracts.yaml (1) and 5 more | data/rules/action_contracts.yaml, data/rules/physical_placement.yaml, engine/action_planner.py, engine/contract_limits.py, engine/deed_history.py, llm/action_occurrences.py, scenes/contract_physical.py, scenes/contract_ruling.py, scenes/seat_speech.py, storage/action_programs.py | 11, 1394 |
| c210 | 19 files: engine/act.py (18), engine/road_rescue.py (10), scenes/road_reading.py (10), engine/road_relief.py (7), data/rules/road.yaml (4), engine/intent_audit.py (3), engine/road_aid_writes.py (3), llm/contracts.py (3) and 11 more | engine/road_aid_writes.py, engine/road_relief.py, engine/road_rescue.py, scenes/encounter_watch.py, scenes/road_reading.py | 20, 8510 |

## B. Every code or data file changed, largest first

| file | +lines | -lines | new | tags in its added lines |
|---|---|---|---|---|
| scenes/world.py | 2378 | 507 |  | c102 x1, c103 x2, c112 x3, c122 x2, c125 x2, c126 x1, c131 x1, c132 x1, c133 x1, c138 x1, c150 x1, c151 x1, c152 x1, c154 x3, c156 x1, c157 x1, c158 x2, c159 x1, c161 x1, c162 x2, c164 x1, c169 x1, c171 x1, c172 x2, c182 x5, c190 x1, c198 x1, c201 x1, c204 x1, c208 x1, c210 x3 |
| scenes/typed_market.py | 998 | 0 | new | c129 x2, c148 x2, c170 x1, c176 x2, c182 x9, c197 x1 |
| scenes/part_actions.py | 882 | 33 |  | c104 x1, c158 x5, c161 x6, c162 x5 |
| scenes/agreement_reader.py | 838 | 0 | new | c154 x1, c155 x2, c156 x10, c170 x1 |
| scenes/purchase_declaration.py | 780 | 0 | new | c182 x7, c197 x1 |
| scenes/investigation.py | 586 | 0 | new | c157 x1, c158 x5, c162 x3 |
| llm/action_occurrences.py | 571 | 0 | new | c209 x4 |
| llm/observation_reading.py | 518 | 0 | new | c125 x4, c126 x8, c172 x1 |
| llm/declaration_graph.py | 510 | 0 | new | c200 x5 |
| scenes/work_barter.py | 470 | 0 | new | c130 x2, c147 x2, c154 x2 |
| engine/purchase_writes.py | 469 | 0 | new | c182 x4 |
| engine/ferry_order.py | 455 | 0 | new | c200 x3 |
| engine/quarry_evidence.py | 452 | 0 | new | c114 x1, c121 x1 |
| storage/campaign.py | 425 | 40 |  | c100 x1, c104 x1, c131 x2, c138 x1, c139 x1, c154 x1, c155 x1, c157 x1, c160 x1, c161 x1, c175 x1, c179 x4, c181 x1, c182 x3, c198 x3 |
| scenes/compound_routing.py | 422 | 0 | new | c170 x4 |
| engine/act.py | 414 | 93 |  | c155 x1, c181 x2, c201 x3, c210 x18 |
| llm/action_reading.py | 410 | 0 | new | c208 x5 |
| ui/gui/bridge.py | 408 | 70 |  | c137 x1, c139 x1 |
| engine/physical_placement.py | 402 | 0 | new | c201 x1 |
| scenes/trade_narration.py | 400 | 0 | new | c128 x4, c148 x2, c170 x1, c182 x1, c197 x1 |
| engine/interpreter_context.py | 398 | 0 | new | c160 x4, c161 x1, c172 x1 |
| scenes/material_declaration.py | 398 | 0 | new | c162 x4 |
| scenes/lodging_agreement.py | 397 | 0 | new | c154 x3 |
| scenes/contract_physical.py | 396 | 0 | new | c209 x2 |
| scenes/custody_return.py | 375 | 0 | new | c169 x2, c170 x3, c182 x1 |
| engine/observation_answers.py | 371 | 0 | new | c125 x4, c126 x2 |
| scenes/witness_publication.py | 370 | 0 | new | c158 x1, c162 x2, c164 x3 |
| scenes/object_inspection.py | 355 | 0 | new | c162 x5, c164 x1 |
| scenes/contract_dialogue.py | 345 | 0 | new | c208 x4 |
| scenes/contract_program.py | 343 | 0 | new | NONE |
| scenes/physical_request.py | 343 | 0 | new | c162 x2, c163 x1 |
| engine/typed_trade.py | 341 | 0 | new | c129 x4, c182 x1 |
| engine/shared_support.py | 338 | 0 | new | c198 x2 |
| scenes/local_journey.py | 333 | 0 | new | c183 x6 |
| scenes/compound_turn.py | 331 | 0 | new | c170 x1 |
| scenes/declaration_play.py | 327 | 0 | new | c200 x3 |
| engine/action_planner.py | 326 | 0 | new | c209 x2 |
| engine/quarry.py | 326 | 0 | new | c121 x1 |
| scenes/field_actions.py | 322 | 11 |  | c121 x1, c171 x1, c202 x1 |
| llm/support_reader.py | 321 | 0 | new | c199 x5 |
| scenes/inventory_actions.py | 315 | 68 |  | c169 x1, c170 x1, c182 x2 |
| ui/gui/phone.py | 306 | 0 | new | c140 x2 |
| scenes/witness_confidence.py | 298 | 0 | new | c164 x2 |
| scenes/encounter_watch.py | 295 | 0 | new | c107 x1, c108 x2, c125 x1, c126 x1, c210 x1 |
| scenes/camp_actions.py | 294 | 55 |  | c110 x3, c125 x2 |
| scenes/placement_reading.py | 293 | 0 | new | c201 x4 |
| scenes/shop_actions.py | 290 | 51 |  | c130 x1, c131 x3, c182 x2, c197 x1 |
| engine/folio_seal.py | 284 | 0 | new | c200 x2 |
| llm/deed_reading.py | 280 | 0 | new | c204 x4 |
| ui/gui/handoff.py | 272 | 0 | new | c137 x2, c138 x1, c207 x1 |
| engine/features.py | 271 | 36 |  | c109 x1, c157 x2, c158 x1, c160 x1, c183 x1, c200 x1, c209 x1 |
| engine/markers.py | 267 | 0 | new | c151 x3 |
| scenes/support_inference.py | 266 | 0 | new | c199 x3 |
| scenes/purchase_terms.py | 265 | 0 | new | c182 x1, c186 x1 |
| scenes/deed_first.py | 261 | 0 | new | c204 x2 |
| engine/road_aid_writes.py | 246 | 0 | new | c210 x3 |
| engine/combat.py | 236 | 83 |  | c104 x1, c114 x2, c118 x3, c122 x1, c134 x1, c135 x1, c136 x1 |
| scenes/combat_scene.py | 232 | 76 |  | c104 x1, c121 x1, c125 x1, c149 x1 |
| scenes/contract_turn.py | 224 | 0 | new | NONE |
| engine/encounter_prose.py | 210 | 0 | new | c111 x2 |
| scenes/party_actions.py | 208 | 42 |  | c105 x2, c170 x2 |
| scenes/work_actions.py | 203 | 55 |  | c101 x2, c154 x1 |
| engine/crossings.py | 201 | 0 | new | c119 x2 |
| llm/contrast_reader.py | 201 | 0 | new | c186 x3 |
| scenes/contract_ruling.py | 200 | 0 | new | c209 x4 |
| scenes/quest_site.py | 198 | 0 | new | NONE |
| llm/contracts.py | 196 | 21 |  | c103 x1, c125 x1, c159 x2, c175 x1, c210 x3 |
| scenes/guild_actions.py | 196 | 52 |  | c106 x1, c170 x1 |
| scenes/road_actions.py | 196 | 56 |  | c201 x1, c210 x3 |
| engine/deed_marks.py | 193 | 0 | new | c204 x3, c205 x2 |
| engine/invitations.py | 192 | 0 | new | c122 x1 |
| llm/support_axis.py | 191 | 0 | new | c199 x4 |
| engine/road_rescue.py | 185 | 0 | new | c210 x10 |
| scenes/shared_road.py | 185 | 0 | new | c198 x1 |
| scenes/support_actions.py | 185 | 0 | new | c198 x2 |
| engine/improv_material.py | 178 | 0 | new | c187 x3 |
| engine/outcome_prose.py | 176 | 0 | new | c102 x1, c111 x1 |
| storage/input_outcomes.py | 174 | 0 | new | c138 x2, c139 x2 |
| scenes/support_axis.py | 171 | 0 | new | c199 x3 |
| engine/data_check.py | 170 | 8 |  | c111 x1, c125 x1, c202 x1, c210 x2 |
| engine/combat_position.py | 168 | 0 | new | c149 x3 |
| scenes/offer_controls.py | 168 | 0 | new | c205 x2 |
| scenes/placement_play.py | 163 | 0 | new | c201 x2 |
| engine/trail_writer.py | 162 | 0 | new | c126 x2 |
| services/fight.py | 162 | 23 |  | c105 x1, c118 x2, c136 x1 |
| engine/objects.py | 158 | 16 |  | c102 x1, c151 x1, c155 x1, c162 x1, c201 x1, c209 x1 |
| scenes/spoken_destination.py | 156 | 0 | new | c183 x3 |
| ui/console.py | 156 | 43 |  | c138 x1, c139 x1, c178 x1, c190 x1 |
| engine/action_contracts.py | 155 | 0 | new | c208 x1 |
| engine/world_improv.py | 155 | 16 |  | c181 x5 |
| scenes/custody_give.py | 150 | 0 | new | c169 x1, c170 x1 |
| engine/road_relief.py | 148 | 0 | new | c210 x7 |
| ui/gui/projection.py | 147 | 0 | new | c139 x3, c200 x1, c208 x1 |
| engine/registered_opening.py | 145 | 0 | new | c183 x3 |
| scenes/inference_frame.py | 142 | 0 | new | c186 x2, c195 x1 |
| llm/outcome_reader.py | 140 | 0 | new | NONE |
| llm/route_policy_reader.py | 140 | 0 | new | c186 x1 |
| scenes/arc_actions.py | 140 | 106 |  | NONE |
| scenes/journey_motion.py | 140 | 0 | new | c183 x2 |
| ui/help_reference.py | 139 | 0 | new | c207 x1 |
| scenes/quest_handover.py | 138 | 0 | new | c204 x1 |
| engine/wages.py | 132 | 0 | new | c101 x5 |
| scenes/support_terms.py | 132 | 0 | new | c199 x2 |
| engine/mercy.py | 131 | 0 | new | c114 x1 |
| llm/preview_reader.py | 131 | 0 | new | c186 x1 |
| scenes/road_reading.py | 131 | 0 | new | c210 x10 |
| engine/arrival_people.py | 130 | 0 | new | c150 x1 |
| engine/declaration_binding.py | 129 | 0 | new | c200 x4 |
| engine/law.py | 122 | 7 |  | c122 x3 |
| scenes/purchase_proposal.py | 122 | 0 | new | c197 x2 |
| engine/act_outcome.py | 121 | 0 | new | c201 x4 |
| llm/offer_selection.py | 120 | 0 | new | c205 x3 |
| scenes/rule_offers.py | 120 | 0 | new | c205 x2 |
| ui/gui/phone_http.py | 119 | 0 | new | c140 x2 |
| scenes/hunt_actions.py | 117 | 0 | new | NONE |
| engine/deed_history.py | 116 | 0 | new | c175 x1, c209 x1 |
| engine/public_identity.py | 116 | 0 | new | c122 x3 |
| scenes/spoken_commitment.py | 116 | 0 | new | c191 x3 |
| engine/presence.py | 115 | 5 |  | c177 x2, c208 x1 |
| scenes/route_policy.py | 114 | 0 | new | c186 x1 |
| engine/hunt_opening.py | 106 | 0 | new | c111 x1 |
| scenes/seat_speech.py | 101 | 0 | new | c209 x2 |
| ui/gui/server.py | 99 | 13 |  | c207 x1 |
| scenes/journey_sequence.py | 98 | 0 | new | c183 x2 |
| scenes/pack_observation.py | 98 | 0 | new | NONE |
| scenes/counter_occurrence.py | 97 | 0 | new | c182 x2 |
| npc/life.py | 93 | 40 |  | c208 x2 |
| llm/choice_reader.py | 91 | 0 | new | c186 x1 |
| engine/act_object_scope.py | 90 | 0 | new | c201 x4 |
| scenes/scoped_journey.py | 90 | 0 | new | c183 x1 |
| engine/ruling.py | 89 | 10 |  | c100 x2, c210 x1 |
| ui/gui/phone_profile.py | 89 | 0 | new | c140 x2 |
| data/world/places.yaml | 88 | 1 |  | NONE |
| engine/inventory.py | 88 | 6 |  | c169 x2, c170 x1 |
| engine/object_work.py | 88 | 0 | new | c155 x1 |
| engine/owned_act.py | 88 | 0 | new | c187 x2, c201 x1 |
| engine/clock.py | 82 | 2 |  | c125 x3 |
| llm/invoice_reader.py | 81 | 0 | new | c186 x1 |
| scenes/audit_actions.py | 81 | 14 |  | c159 x1, c162 x1, c176 x1, c210 x1 |
| engine/encounters.py | 80 | 8 |  | NONE |
| engine/journey_clock.py | 80 | 0 | new | c152 x1 |
| storage/action_programs.py | 80 | 0 | new | c209 x1 |
| ui/gui/phone_keys.py | 80 | 0 | new | c140 x1 |
| data/replay/sessions/stub_short/calls.jsonl | 79 | 71 |  | NONE |
| scenes/law_actions.py | 79 | 59 |  | NONE |
| scenes/purchase_reference.py | 79 | 0 | new | c197 x1 |
| ui/gui/desktop.py | 78 | 0 | new | c140 x1 |
| engine/standing.py | 77 | 24 |  | c122 x2 |
| storage/material_writes.py | 77 | 0 | new | c182 x2 |
| scenes/character_controls.py | 74 | 0 | new | c114 x1 |
| scenes/gear_actions.py | 74 | 10 |  | c122 x1 |
| llm/offer_verification.py | 73 | 0 | new | c206 x2 |
| scenes/declaration_question.py | 72 | 0 | new | c200 x1 |
| engine/passage_facts.py | 68 | 0 | new | c152 x1, c164 x2 |
| engine/magic_sense.py | 67 | 0 | new | c121 x1 |
| engine/truth.py | 67 | 19 |  | c122 x1 |
| scenes/checkout_choice.py | 67 | 0 | new | c182 x1 |
| scenes/dungeon_actions.py | 67 | 22 |  | NONE |
| engine/session.py | 66 | 8 |  | c138 x1, c178 x1 |
| scenes/custody_address.py | 66 | 0 | new | c169 x1 |
| engine/battlefield_builder.py | 64 | 7 |  | c105 x2 |
| scenes/seller_product.py | 61 | 0 | new | c188 x3 |
| data/rules/ferry_order.yaml | 60 | 0 | new | c200 x1 |
| engine/quests.py | 60 | 6 |  | NONE |
| scenes/pastime_actions.py | 59 | 10 |  | c208 x2 |
| scenes/world_prompts.py | 59 | 31 |  | c108 x1 |
| core/typed.py | 58 | 0 |  | c121 x1, c139 x1, c202 x1, c207 x1 |
| scenes/checkout_tender.py | 56 | 0 | new | c182 x1 |
| data/rules/inventory.yaml | 52 | 0 |  | c128 x2, c131 x1, c132 x1, c182 x1 |
| scenes/standing_actions.py | 52 | 24 |  | NONE |
| data/rules/physical_placement.yaml | 50 | 0 | new | c201 x1, c209 x2 |
| scenes/inference_trial.py | 50 | 0 | new | c186 x1 |
| scenes/placement_pilot.py | 49 | 0 | new | c201 x1 |
| engine/intent_audit.py | 45 | 9 |  | c125 x1, c156 x1, c159 x2, c210 x3 |
| engine/operation.py | 45 | 2 |  | c102 x1, c138 x1, c160 x2, c161 x2, c199 x1, c200 x1, c210 x1 |
| data/rules/declaration_actions.yaml | 44 | 0 | new | c200 x1 |
| scenes/mentor_actions.py | 40 | 17 |  | NONE |
| data/rules/act.yaml | 39 | 0 |  | c201 x2 |
| engine/declaration_effect.py | 39 | 0 | new | c200 x1 |
| scenes/check_actions.py | 39 | 1 |  | c189 x1 |
| storage/contract_pages.py | 39 | 0 | new | NONE |
| engine/actor.py | 37 | 4 |  | c138 x1, c139 x1, c162 x1, c175 x1, c178 x2, c180 x1, c200 x1 |
| engine/obligations.py | 37 | 5 |  | c122 x1, c182 x1 |
| engine/reactions.py | 36 | 16 |  | NONE |
| character/kit.py | 35 | 8 |  | NONE |
| engine/ability_slots.py | 35 | 2 |  | NONE |
| simlib.py | 34 | 0 |  | c169 x1 |
| data/replay/sessions/stub_short/turns.jsonl | 33 | 33 |  | NONE |
| config.py | 31 | 0 |  | c154 x1, c157 x1, c161 x1, c170 x1, c181 x1, c182 x1, c183 x5, c187 x2, c188 x1, c189 x1, c190 x1, c191 x1, c198 x1, c199 x1, c200 x1, c201 x1, c204 x1, c205 x1, c208 x1, c209 x1 |
| data/rules/shared_support.yaml | 31 | 0 | new | c198 x1 |
| llm/passage_checks.py | 30 | 0 | new | c149 x1 |
| data/rules/voice.yaml | 29 | 0 |  | c125 x2 |
| data/measured/bundle_d_baseline.yaml | 27 | 19 |  | c104 x2, c107 x1, c111 x1 |
| engine/actions.py | 27 | 9 |  | c108 x2, c160 x1 |
| engine/damage.py | 27 | 6 |  | NONE |
| data/rules/folio_seal.yaml | 26 | 0 | new | c200 x1 |
| engine/domain_events.py | 26 | 17 |  | c180 x1 |
| data/rules/support_actions.yaml | 25 | 0 | new | c198 x1 |
| engine/court.py | 25 | 14 |  | NONE |
| engine/field.py | 25 | 3 |  | c108 x1 |
| main.py | 24 | 6 |  | c140 x1 |
| data/rules/field.yaml | 23 | 1 |  | NONE |
| scenes/exit_actions.py | 23 | 11 |  | NONE |
| scenes/goddess.py | 23 | 3 |  | NONE |
| scenes/mount_actions.py | 23 | 9 |  | NONE |
| scenes/passive_hooks.py | 22 | 20 |  | NONE |
| data/rules/creatures.yaml | 21 | 0 |  | c107 x1, c111 x1 |
| data/rules/declaration_effects.yaml | 21 | 0 | new | c200 x1 |
| engine/sets.py | 21 | 9 |  | c134 x1 |
| llm/runtime.py | 21 | 5 |  | c168 x1 |
| scenes/plan_repairs.py | 21 | 5 |  | c108 x2 |
| data/replay/sessions/stub_fight/turns.jsonl | 20 | 20 |  | NONE |
| data/rules/objects.yaml | 20 | 0 |  | c102 x1, c151 x1 |
| engine/battlefield.py | 20 | 8 |  | NONE |
| engine/martial.py | 20 | 1 |  | NONE |
| engine/recording.py | 20 | 2 |  | c131 x1, c154 x1, c181 x1, c207 x1 |
| engine/streams.py | 20 | 0 |  | c170 x1 |
| llm/gateway.py | 20 | 3 |  | c149 x1, c158 x1 |
| engine/items.py | 19 | 4 |  | NONE |
| npc/models.py | 19 | 3 |  | c122 x1, c130 x1, c169 x1 |
| scenes/spell_actions.py | 19 | 10 |  | NONE |
| storage/playerstable.py | 19 | 1 |  | c122 x2 |
| engine/accessories.py | 18 | 2 |  | c135 x1 |
| engine/contract_limits.py | 18 | 0 | new | c209 x1 |
| data/rules/features.yaml | 17 | 0 |  | NONE |
| data/runtime/phone.yaml | 17 | 0 | new | c139 x1, c140 x1 |
| engine/effects.py | 17 | 2 |  | c135 x2 |
| engine/questions.py | 17 | 3 |  | c160 x1 |
| data/replay/sessions/stub_fight/calls.jsonl | 16 | 16 |  | NONE |
| data/replay/sessions/stub_short/inputs.jsonl | 16 | 16 |  | NONE |
| data/rules/work.yaml | 16 | 0 |  | c130 x1 |
| engine/entities.py | 16 | 5 |  | c182 x1 |
| engine/loot.py | 16 | 10 |  | c133 x1 |
| engine/targets.py | 16 | 7 |  | c210 x1 |
| scenes/camp_prompts.py | 16 | 1 |  | NONE |
| scenes/quirk_actions.py | 16 | 6 |  | NONE |
| engine/turnlog.py | 15 | 4 |  | c190 x1 |
| data/rules/arcs.yaml | 14 | 2 |  | c202 x1 |
| data/rules/time_words.yaml | 14 | 0 |  | c125 x1 |
| engine/canon.py | 14 | 5 |  | c125 x1 |
| engine/enchanting.py | 14 | 13 |  | NONE |
| engine/equipment.py | 14 | 0 |  | c134 x1 |
| engine/party.py | 14 | 1 |  | NONE |
| engine/ledger.py | 13 | 3 |  | c125 x1 |
| data/replay/sessions/stub_party/calls.jsonl | 11 | 11 |  | NONE |
| data/rules/road.yaml | 11 | 0 |  | c152 x1, c210 x4 |
| engine/moments.py | 11 | 5 |  | c150 x1 |
| data/rules/budget.yaml | 10 | 2 |  | c128 x2, c138 x2, c208 x1, c210 x2 |
| engine/pools.py | 10 | 6 |  | NONE |
| npc/prompts.py | 10 | 4 |  | NONE |
| services/party.py | 10 | 3 |  | NONE |
| data/measured/bundle_e_fights.yaml | 9 | 48 |  | NONE |
| engine/locks.py | 9 | 3 |  | NONE |
| engine/purse.py | 9 | 8 |  | NONE |
| engine/roads.py | 9 | 5 |  | c198 x1 |
| data/rules/ability_slots.yaml | 8 | 0 |  | c114 x1 |
| data/rules/legendary_effects.yaml | 8 | 8 |  | NONE |
| data/rules/placement_pilot.yaml | 8 | 0 | new | c201 x1 |
| scenes/voice.py | 8 | 2 |  | NONE |
| core/models.py | 7 | 0 |  | c122 x1 |
| data/rules/martial.yaml | 7 | 0 |  | NONE |
| data/rules/routines.yaml | 7 | 0 |  | c150 x1 |
| engine/routines.py | 7 | 1 |  | NONE |
| storage/migrations.py | 7 | 0 |  | c138 x1 |
| data/rules/stages.yaml | 6 | 5 |  | c114 x1 |
| core/paths.py | 5 | 3 |  | NONE |
| data/measured/prompt_ceilings.yaml | 5 | 5 |  | NONE |
| data/rules/action_contracts.yaml | 5 | 0 | new | c209 x1 |
| data/rules/wording.yaml | 5 | 1 |  | c198 x1 |
| data/world/arcs.yaml | 5 | 0 |  | NONE |
| engine/crafting.py | 5 | 10 |  | NONE |
| engine/doings.py | 5 | 3 |  | c210 x1 |
| engine/exits.py | 5 | 1 |  | NONE |
| engine/relics.py | 5 | 3 |  | c135 x1 |
| scenes/combat_prompts.py | 5 | 0 |  | NONE |
| core/selfcheck.py | 4 | 3 |  | NONE |
| data/replay/sessions/stub_fight/meta.json | 4 | 4 |  | NONE |
| data/replay/sessions/stub_party/meta.json | 4 | 4 |  | NONE |
| data/replay/sessions/stub_short/meta.json | 4 | 4 |  | NONE |
| data/rules/interpret.yaml | 4 | 0 |  | c159 x2, c160 x1 |
| data/rules/passive_families.yaml | 4 | 0 |  | NONE |
| engine/mentor.py | 4 | 0 |  | NONE |
| scenes/banter_actions.py | 4 | 2 |  | NONE |
| data/rules/audit_log.yaml | 3 | 0 |  | NONE |
| data/rules/combat.yaml | 3 | 0 |  | c149 x1 |
| data/rules/obligations.yaml | 3 | 0 |  | c132 x1, c154 x1 |
| data/rules/passive_mechanics.yaml | 3 | 0 |  | NONE |
| engine/combat_perks.py | 3 | 3 |  | NONE |
| engine/events.py | 3 | 0 |  | NONE |
| engine/failures.py | 3 | 0 |  | NONE |
| engine/forge.py | 3 | 8 |  | NONE |
| engine/situation_parts.py | 3 | 2 |  | NONE |
| engine/world_perks.py | 3 | 2 |  | NONE |
| core/rules.py | 2 | 0 |  | NONE |
| data/replay/interp_cases.yaml | 2 | 2 |  | c159 x1 |
| data/replay/scripts/stub_fight.py | 2 | 2 |  | NONE |
| engine/abilities.py | 2 | 2 |  | NONE |
| engine/ambient.py | 2 | 2 |  | NONE |
| engine/asked.py | 2 | 2 |  | NONE |
| engine/checks.py | 2 | 7 |  | NONE |
| engine/combat_improv.py | 2 | 2 |  | NONE |
| engine/pulse.py | 2 | 0 |  | NONE |
| engine/slots.py | 2 | 2 |  | NONE |
| scenes/trial_actions.py | 2 | 0 |  | NONE |
| ui/gui/__init__.py | 2 | 0 |  | NONE |
| data/replay/scripts/stub_party.py | 1 | 1 |  | NONE |
| data/rules/accessories.yaml | 1 | 1 |  | NONE |
| data/rules/active_effects.yaml | 1 | 1 |  | NONE |
| data/rules/guard.yaml | 1 | 1 |  | NONE |
| data/rules/law.yaml | 1 | 0 |  | NONE |
| data/rules/lifecycles.yaml | 1 | 0 |  | NONE |
| data/rules/questions.yaml | 1 | 0 |  | NONE |
| data/rules/sampling.yaml | 1 | 0 |  | c210 x1 |
| data/rules/towns.yaml | 1 | 0 |  | NONE |
| engine/bosses.py | 1 | 1 |  | NONE |
| engine/matters.py | 1 | 1 |  | NONE |
| engine/owned.py | 1 | 0 |  | NONE |
| engine/property.py | 1 | 0 |  | NONE |
| engine/spellcraft.py | 1 | 1 |  | NONE |
| world/loader.py | 1 | 0 |  | NONE |
| data/replay/sessions/stub_fight/start.db | 0 | 0 |  | NONE |
| data/replay/sessions/stub_party/start.db | 0 | 0 |  | NONE |
| data/replay/sessions/stub_short/start.db | 0 | 0 |  | NONE |

## C. Settings read from the environment in config.py (trial branch)

| line | name | on the working line too | the line |
|---|---|---|---|
| 2 | DND_ACTION_CONTRACT_PILOT | NO | `ACTION_CONTRACT_PILOT = __import__("os").environ.get("DND_ACTION_CONTRACT_PILOT") == "1"  # (c208) Enroll new campaigns only.` |
| 3 | DND_ACTION_CONTRACT_DISCOVERY | NO | `ACTION_CONTRACT_DISCOVERY = __import__("os").environ.get("DND_ACTION_CONTRACT_DISCOVERY") != "0"  # (c209) Compare direct offers on the same reader.` |
| 5 | DND_PHYSICAL_PLACEMENT | NO | `PHYSICAL_PLACEMENT = __import__("os").environ.get("DND_PHYSICAL_PLACEMENT", "") == "1"  # (c201) Enroll the physical placement trial.` |
| 6 | DND_DECLARATION_READING | NO | `DECLARATION_READING = __import__("os").environ.get("DND_DECLARATION_READING", "")  # (c200) Enroll the actor-scoped declaration trial.` |
| 7 | DND_SHARED_CONSEQUENCES | NO | `SHARED_CONSEQUENCES = __import__("os").environ.get("DND_SHARED_CONSEQUENCES", "") == "1"  # (c198) Enroll physical support and its travel consumer.` |
| 8 | DND_SUPPORT_READING | NO | `SUPPORT_READING = __import__("os").environ.get("DND_SUPPORT_READING", "")  # (c199) Compare readings at an enrolled physical site.` |
| 9 | DND_SPOKEN_COMMITMENTS | NO | `SPOKEN_COMMITMENTS = __import__("os").environ.get("DND_SPOKEN_COMMITMENTS", "") == "1"  # (c191) Verify work and gaming choices before rewriting speec` |
| 10 | DND_LOCAL_JOURNEY_AUTHORITY | NO | `LOCAL_JOURNEY_AUTHORITY = __import__("os").environ.get("DND_LOCAL_JOURNEY_AUTHORITY", "") == "1"  # (c183) Compare chosen travel with a route mentione` |
| 11 | DND_SCOPED_JOURNEYS | NO | `SCOPED_JOURNEYS = __import__("os").environ.get("DND_SCOPED_JOURNEYS", "") == "1"  # (c183) Admit only independently bound travel policies.` |
| 12 | DND_SPOKEN_DESTINATIONS | NO | `SPOKEN_DESTINATIONS = __import__("os").environ.get("DND_SPOKEN_DESTINATIONS", "") == "1"  # (c183) Bind a journey to the actor's preceding conversatio` |
| 13 | DND_PACK_OBSERVATION | NO | `PACK_OBSERVATION = __import__("os").environ.get("DND_PACK_OBSERVATION", "") == "1"  # (c190) An inventory inspection uses this character's actual pack` |
| 14 | DND_RESOLVED_JOURNEY_SEQUENCE | NO | `RESOLVED_JOURNEY_SEQUENCE = __import__("os").environ.get("DND_RESOLVED_JOURNEY_SEQUENCE", "") == "1"  # (c183) Link a departure to this actor's comple` |
| 15 | DND_PERCEPTION_SUBJECT_AUTHORITY | NO | `PERCEPTION_SUBJECT_AUTHORITY = __import__("os").environ.get("DND_PERCEPTION_SUBJECT_AUTHORITY", "") == "1"  # (c189) Retain the subject of a perceptio` |
| 16 | DND_LODGING_AGREEMENTS | NO | `LODGING_AGREEMENTS = __import__("os").environ.get("DND_LODGING_AGREEMENTS", "") == "1"  # (c154) Isolate the agreement trial from existing play.` |
| 17 | DND_IMPROVISED_EFFECT_CHOICES | NO | `IMPROVISED_EFFECT_CHOICES = __import__("os").environ.get("DND_IMPROVISED_EFFECT_CHOICES", "") == "1"  # (c181) Preview the scoped choices pending owne` |
| 18 | DND_REGISTERED_OPENING | NO | `REGISTERED_OPENING = __import__("os").environ.get("DND_REGISTERED_OPENING", "") == "1"  # (c183) Enroll authored passage positions in the physical rul` |
| 19 | DND_OWNED_ACT_AUTHORITY | NO | `OWNED_ACT_AUTHORITY = __import__("os").environ.get("DND_OWNED_ACT_AUTHORITY", "") == "1"  # (c187) Ground an improvised act's existing possessions bef` |
| 20 | DND_OWNED_ACT_SEMANTIC | NO | `OWNED_ACT_SEMANTIC = __import__("os").environ.get("DND_OWNED_ACT_SEMANTIC", "") == "1"  # (c187) Compare source-bound material roles with the ownershi` |
| 21 | DND_SELLER_PRODUCT_FACTS | NO | `SELLER_PRODUCT_FACTS = __import__("os").environ.get("DND_SELLER_PRODUCT_FACTS", "") == "1"  # (c188) Keep a public product answer when its draft price` |
| 22 | DND_CHECKOUT_CHOICE_SHADOW | NO | `CHECKOUT_CHOICE_SHADOW = __import__("os").environ.get("DND_CHECKOUT_CHOICE_SHADOW", "") == "1"  # (c182) Record a compact second opinion on declined p` |
| 23 | DND_INVESTIGATION_EVIDENCE | NO | `INVESTIGATION_EVIDENCE = __import__("os").environ.get("DND_INVESTIGATION_EVIDENCE", "") == "1"  # (c157) Enroll new witness conversations only during ` |
| 24 | DND_OBSERVATION_PAGE_TRIAL | NO | `OBSERVATION_PAGE_TRIAL = __import__("os").environ.get("DND_OBSERVATION_PAGE_TRIAL", "") == "1"  # (c161) Measure stricter public evidence publication ` |
| 25 | DND_DEED_FIRST_TRIAL | NO | `DEED_FIRST_TRIAL = __import__("os").environ.get("DND_DEED_FIRST_TRIAL", "") == "1"  # (c204) Preview voluntary acts on enrolled rules before rollout.` |
| 26 | DND_PREPARED_OFFER_TRIAL | NO | `PREPARED_OFFER_TRIAL = __import__("os").environ.get("DND_PREPARED_OFFER_TRIAL", "") == "1"  # (c205) Compare complete rule offers on enrolled interact` |
| 38 | DND_THINK_TASKS | yes | `THINK_TASKS = frozenset(t.strip() for t in __import__("os").environ.get("DND_THINK_TASKS", "").split(",") if t.strip())` |
| 39 | DND_THINK_ROOM | yes | `THINK_ROOM = int(__import__("os").environ.get("DND_THINK_ROOM", "").strip() or 8192)       # an explicit 0 is no room` |
| 44 | DND_NUM_CTX | yes | `NUM_CTX = int(__import__("os").environ.get("DND_NUM_CTX", "0") or 0) or 32768` |
| 48 | DND_NUM_THREAD | yes | `NUM_THREAD = int(__import__("os").environ.get("DND_NUM_THREAD", "0") or 0)` |
| 55 | DND_TEMP_ADD | yes | `TEMP_ADD = float(__import__("os").environ.get("DND_TEMP_ADD", "0.15") or 0)` |
| 56 | DND_REPEAT_ADD | yes | `REPEAT_ADD = float(__import__("os").environ.get("DND_REPEAT_ADD", "0.1") or 0)` |
| 71 | DND_BACKEND | yes | `BACKEND = (__import__("os").environ.get("DND_BACKEND", "") or "runtime").strip().lower()` |
| 73 | DND_LOG_MAX_MB | yes | `LOG_MAX_MB = float(__import__("os").environ.get("DND_LOG_MAX_MB", "5") or 5)   # past this, logs/llm_calls.jsonl is trimmed; (f575) a measuring run ra` |
| 85 | DND_RECORD | yes | `RECORD = bool(int(__import__("os").environ.get("DND_RECORD", "0") or 0))` |
| 119 | DND_SAMPLING_ARM | yes | `SAMPLING_ARM = __import__("os").environ.get("DND_SAMPLING_ARM", "").strip()` |
| 123 | DND_COMPOUND_ROUTING | NO | `COMPOUND_ROUTING = __import__("os").environ.get("DND_COMPOUND_ROUTING", "") == "1"  # (c170) Enroll ordinary mixed-company input in the routing trial.` |

## D. Reservation notes in the shared git folder (117 files)

- c100.md: c100 | Codex | codex/meravia | Existing assignment evidenced by person_need_c100_test.py.
- c101.md: c101 | Codex | codex/meravia | Existing assignment evidenced by wage_agreement_c101_test.py.
- c102.md: c102 | Codex | codex/meravia | Existing assignment evidenced by outcome_prose_c102_test.py.
- c103.md: c103 | Codex | codex/meravia | Existing assignment evidenced by arrival_listener_c103_test.py.
- c104.md: c104 | Codex | codex/meravia | Existing assignment evidenced by hunted_quarry_c104_test.py, scouted_road_c104_test.py.
- c105.md: c105 | Codex | codex/meravia | Existing assignment evidenced by prepared_ground_c105_test.py.
- c106.md: c106 | Codex | codex/meravia | Existing assignment evidenced by first_outing_c106_test.py.
- c107.md: c107 | Codex | codex/meravia | Existing assignment evidenced by encounter_watch_c107_test.py.
- c108.md: c108 | Codex | codex/meravia | Existing assignment evidenced by quarry_intent_c108_test.py.
- c109.md: c109 | Codex | codex/meravia | Existing assignment evidenced by narrated_landmarks_c109_test.py.
- c110.md: c110 | Codex | codex/meravia | Existing assignment evidenced by camp_observation_c110_test.py.
- c111.md: c111 | Codex | codex/meravia | Existing assignment evidenced by encounter_prose_c111_test.py.
- c112.md: c112 | Codex | codex/meravia | Existing assignment evidenced by interrupted_wait_c112_test.py.
- c113-c124-starting-gifts.md: # Reserved Codex features c113 through c124 / Implementer for every group: Codex, Meravia top 200 starting gifts, task 01a21035-e725-73f3-b8d8-fb480937e451.
- c113.md: c113 | Codex | codex/c113-c124-starting-gifts | Borrow a skill or gain a class perk with the right availability and cooldown. See c113-c124-starting-gifts.md.
- c114.md: c114 | Codex | codex/c113-c124-starting-gifts | Study a weakness and exploit it on a hit, or heal someone from a wound. See c113-c124-starting-gifts.md.
- c115.md: c115 | Codex | codex/c113-c124-starting-gifts | Choose cover and reposition yourself, a foe or a companion. See c113-c124-starting-gifts.md.
- c116.md: c116 | Codex | codex/c113-c124-starting-gifts | Find or exchange a particular physical object after it changes hands. See c113-c124-starting-gifts.md.
- c117.md: c117 | Codex | codex/c113-c124-starting-gifts | Spend, copy or hand off a specific casting of a ranked spell. See c113-c124-starting-gifts.md.
- c118.md: c118 | Codex | codex/c113-c124-starting-gifts | Interrupt an incoming action and resume with the correct costs and turn order. See c113-c124-starting-gifts.md.
- c119.md: c119 | Codex | codex/c113-c124-starting-gifts | Alter a particular crossing, support or mechanism and see the consequence in ordinary play. See c113-c124-starting-gifts.md.
- c120.md: c120 | Codex | codex/c113-c124-starting-gifts | Command another body or take a form with different physical capabilities. See c113-c124-starting-gifts.md.
- c121.md: c121 | Codex | codex/c113-c124-starting-gifts | Catch a sound or uncover what a particular witness, object or place perceived. See c113-c124-starting-gifts.md.
- c122.md: c122 | Codex | codex/c113-c124-starting-gifts | Earn a distinct reputation under an alias and let one witness recognize you. See c113-c124-starting-gifts.md.
- c123.md: c123 | Codex | codex/c113-c124-starting-gifts | Bind a promise or prepared action to an observable event. See c113-c124-starting-gifts.md.
- c124.md: c124 | Codex | codex/c113-c124-starting-gifts | See a committed opening move or preview the consequences of a physical choice. See c113-c124-starting-gifts.md.
- c125.md: c125 | Codex | codex/meravia | Existing assignment evidenced by observation_answers_c125_test.py, observation_camp_c125_test.py, observation_reader_c125_test.py, observation_wait_c125_test.py.
- c126.md: c126 | Codex | codex/meravia | Existing assignment evidenced by attentive_time_c126_test.py, deed_c126_test.py, trail_evidence_c126_test.py, trail_maker_c126_test.py, trail_writer_c126_test.py, trail_writer_prepared_c126_test.py, watch_audit_c126_test.py, watc
- c127.md: c127 | Codex | codex/meravia | Improvised actions and partial success on the player page. Reserved in docs/design/52_from_resolved_action_to_player_page.md.
- c128.md: c128 | Codex | codex/market-purchase-pilot | Protect player-visible trade outcomes and failed attempts
- c129.md: c129 | Codex | codex/market-purchase-pilot | Preserve trade conditions, recipients and conversational sellers in typed input
- c130.md: c130 | Codex | codex/market-purchase-pilot | Negotiate and settle in-kind work through real stock and explicit agreements
- c131.md: c131 | Codex | codex/market-purchase-pilot | Shop buttons bound to the displayed purchase, previously recorded as Codex f866
- c132.md: c132 | Codex | codex/market-purchase-pilot | Typed offers and purchase narration, previously recorded as Codex f867
- c133.md: c133 | Codex | codex/c113-c124-starting-gifts | Equipment generation, reforging, and enchantment fit
- c134.md: c134 | Codex | codex/c113-c124-starting-gifts | Worn gear, armor sets, and field stat consumers
- c135.md: c135 | Codex | codex/c113-c124-starting-gifts | Legendary equipment descriptions and trigger eligibility
- c136.md: c136 | Codex | codex/c113-c124-starting-gifts | Combat item conditions, on-hit ownership, and companion protections
- c137.md: c137 | Codex | codex/phone-handoff-plan | Exclusive screen ownership and prompt admission per campaign character
- c138.md: c138 | Codex | codex/phone-handoff-plan | Durable input outcomes across handoff, partial commit and host restart
- c139.md: c139 | Codex | codex/phone-handoff-plan | Character-scoped event replay, takeover snapshot and last fight
- c140.md: c140 | Codex | codex/phone-handoff-plan | Gameplay-only local phone connection and desktop handoff integration
- c141.md: c141 | Codex | codex/phone-handoff-plan | Portrait reading, touch details and safe actions on refreshed panes
- c142.md: c142 | Codex | codex/phone-handoff-plan | Frozen Windows and real-phone transport comparison for remote play
- c143.md: c143 | Codex | codex/phone-handoff-plan | Campaign-scoped device pairing, revocation and recovery
- c144.md: c144 | Codex | codex/phone-handoff-plan | Remote handoff to an already-running game with a version-compatible phone page
- c145.md: c145 | Codex | codex/phone-handoff-plan | Opt-in unattended start of an existing approved campaign and idle GPU release
- c146.md: c146 | Codex | codex/phone-handoff-plan | Update-safe shutdown and restart for unattended phone play
- c147.md: c147 | Codex | codex/market-purchase-pilot | Work agreement timing, condition and employer authorization
- c148.md: c148 | Codex | codex/market-purchase-pilot | Purchase custody, time-bound lodging and protected narration
- c149.md: c149 | Codex | codex/market-purchase-pilot | Combat destinations, actual occupancy and narrative accuracy
- c150.md: c150 | Codex | codex/market-purchase-pilot | Arrival people with usable identities and presence
- c151.md: c151 | Codex | codex/market-purchase-pilot | Durable player-created markers and their targets
- c152.md: c152 | Codex | codex/market-purchase-pilot | Travel chronology for each actual journey leg
- c153.md: c153 | Codex | codex/market-purchase-pilot | Reproducible game-master baseline evidence and blind reading packets (pillars 1, 2, 5).
- c154.md: c154 | Codex | codex/market-purchase-pilot | versioned actor-bound lodging agreement and settlement
- c155.md: c155 | Codex | codex/market-purchase-pilot | durable evidence from an actual changed object for accepted terms
- c156.md: c156 | Codex | codex/market-purchase-pilot | conditional structured meaning on the normal interpreter
- c157.md: c157 | Codex | codex/market-purchase-pilot | actor-specific observed evidence and its use in a witness interview
- c158.md: c158 | Codex | codex/market-purchase-pilot | A witness may let the acting character inspect a specific private account after grounded testimony.
- c159.md: ?c159 | Codex | codex/market-purchase-pilot | Raise the ordinary world action plan cap to fifteen and retain accurate overflow reporting.
- c160.md: ?c160 | Codex | codex/market-purchase-pilot | Give the ordinary action interpreter bounded actor-specific recent-turn context and grounded current position.
- c161.md: c161 | Codex | codex/market-purchase-pilot | Carry a grounded subject across local inspections for the acting character and recheck current scope and access.
- c162.md: c162 | Codex | codex/market-purchase-pilot | Preserve clear requests, recipients and prerequisites from the original declaration to the engine and the player's page.
- c163.md: c163 | Codex | codex/market-purchase-pilot | Preserve inconsequential model-written detail in physical prose while rejecting changes that matter to play.
- c164.md: c164 | Codex | codex/market-purchase-pilot | Give the opt-in physical narrator and keeper exchange a recipient-scoped account of authorized actions, observations, committed effects and remaining uncertainty.
- c165.md: ?c165 | Codex | codex/market-purchase-pilot | Advisory evidence-grounded prose review using a separate call to the existing interpretation model through the native Meravia gateway.
- c166.md: c166 | Codex | codex/market-purchase-pilot | First merged-plan transfer or refusal with actual recipient-visible inventory evidence for the helper.
- c167.md: c167 | Codex | codex/market-purchase-pilot | Bind advisory reader citations to the facts visible on that page and test the semantic value on unseen cards.
- c168.md: c168 | Codex | codex/market-purchase-pilot | Preserve unassessed turn coverage when the native model attachment descriptor is malformed.
- c169.md: c169 | Codex | codex/market-purchase-pilot | Persist ordinary non-companion gift custody and support a grounded subsequent handover after reload.
- c170.md: c170 | Codex | codex/market-purchase-pilot | Switched compound action routing with source, audience, dependencies and recoverable handovers.
- c171.md: c171 - Codex, codex/integration. Preserve all four Codex working trees in one tested local integration, including cross-screen compound turn recovery.
- c172.md: # c172 / Implementer: Codex / Branch: codex/integration / Preserve verified repeat authority across encounter reading and the actor's committed consequential approach.
- c173.md: # c173 / Implementer: Codex / Branch: codex/commission-design / Status: reserved in design 59 for owner review
- c174.md: # c174 / Implementer: Codex / Branch: codex/commission-design / Status: reserved in design 59 for owner review
- c175.md: # c175 / Implementer: Codex / Branch: codex/commission-design / The turn engine links each understood deed to its actual operation and fate across interpretation, execution and recovery.
- c176.md: # c176 / Implementer: Codex / Branch: codex/commission-design / The bound-market route respects independent deeds in the same submission, with purchase authority scoped to its own clause.
- c177.md: # c177 / Implementer: Codex / Branch: codex/commission-design / World rulings and passive assistance consult physical party presence for the acting character after party separation.
- c178.md: # c178 / Implementer: Codex / Branch: codex/commission-design
- c179.md: # c179 / Implementer: Codex / Branch: codex/commission-design
- c180.md: # c180 / Implementer: Codex / Branch: codex/commission-design
- c181.md: # c181 / Implementer: Codex / Branch: codex/commission-design
- c182.md: c182 / Implementer: Codex / Branch: codex/commission-design / Status: reserved in design 59 for owner review
- c183.md: c183 / Implementer: Codex / Branch: codex/commission-design / Status: reserved in design 59 for owner review
- c184.md: c184 / Implementer: Codex / Branch: codex/commission-design / Status: reserved in design 59 for owner review
- c185.md: c185 | Codex | codex/commission-design | Run a sealed cross-domain action inference check with actor-visible play, source attribution, state and reopen before expanding engine rules.
- c186.md: c186 | Codex | codex/commission-design | Prototype actor-scoped outcome-first interpretation on normal controls and compare blind semantic reads and durable effects with live Gemma.
- c187.md: c187 | Codex | codex/commission-design | Verify custody and supported material outcomes before an improvised act can create a claimed possession or report a state it never wrote.
- c188.md: c188 ? Codex, codex/commission-design. On a mixed merchant question, publish the actual public goods description separately from rejected financial or action claims. Pillars 2 and 3. Planned regression tools/sim/seller_product_fact_c188_test.py.
- c189.md: c189 Codex, codex/commission-design. Preserve the acting character's actual observation subject through perception checks and the narrator handoff. Independent of the previous speaker.
- c190.md: c190 | Codex | codex/commission-design | Actor-scoped read-only inventory observations through canonical pack, equipment and carried-object presentation.
- c191.md: c191 | Codex reference_authority | codex/commission-design | Preserve real questions and independently bound work or gaming commitments in player-addressed conversation.
- c192.md: c192 | Codex | codex/commission-design | Train and evaluate reader-specific adapters from reviewed intentions, then distinguish recognition errors from committed and persisted outcomes. Offline tools only.
- c193.md: c193 | Codex | codex/commission-design | Validate reader supervision against the actor-scoped runtime grammar before loading weights and protect held-out evaluation.
- c194.md: c194 | Codex | codex/commission-design | Carry an actor's grounded request for a listed lot price to the market's read-only quote authority and verify it through play. Pillars 1 and 6.
- c195.md: c195. Codex native_gate, codex/commission-design. Expose a previously displayed nonbinding merchant quote to the same acting character on the immediate follow-up, scoped to the seller and place. Pillars 1 and 2.
- c196.md: c196 | Codex | codex/commission-design | Preserve a source-bound wait prerequisite across fallback before the clock can advance. Pillars 1, 2.
- c197.md: c197 | Codex | codex/commission-design | Carry a source-bound purchase proposal from the experimental reader into verified engine settlement for a listed physical lot, including a ceiling or previously displayed terms. Regression tools/sim/purchase_handoff_c19
- c198.md: c198 | Codex | codex/commission-design | Shared consequences from unfamiliar methods, actor-scoped observation, travel and a sealed transfer trial. First regression tools/sim/shared_consequence_c198_test.py. Pillars 1, 2, 4, 6. Planning only.
- c199.md: c199 | Codex | codex/commission-design | Compare source-grounded interpretations of unfamiliar physical actions with direct dispatch, preserving method, scope, actor and actual downstream effects.
- c200.md: c200 | Codex | codex/commission-design | Actor-scoped declarations bind paid effects to ordinary consumers, durable seal and standing order, compared with direct offers.
- c201.md: c201 Codex on codex/commission-design. Confirm lasting improvised effects from committed evidence, and measure physical placement through reopening and cross-seat retrieval. Pillars 1, 2, 6.
- c202.md: c202 | Codex | codex/commission-design | Quest-site arrival reveals an owned lead. Searches, retries, questioning the dead and extended legwork require the acting player to choose them.
- c203.md: c203, Codex, codex/commission-design. Research prototype: bind a comparative inquiry to the acting character's displayed evidence without authorizing a follow-up deed.
- c204.md: c204, Codex, codex/commission-design. Deed-first experimental physical and voluntary-settlement admission, matched ordinary play, durable results.
- c205.md: c205 | Codex | codex/commission-design | Actor-bound, complete rule offers selected by players or Gemma and exercised through normal play.
- c206.md: c206 ? Codex ? codex/commission-design ? Opt-in selective intent verification and one bounded pre-commit repair, compared against native unassisted play and exact-intent controls.
- c207.md: c207 ? Codex ? codex/commission-design ? Private #help <question> lookup for documented game mechanics and controls without entering the story, spending a turn, or answering a pending in-world question.
- c208.md: c208 ? Codex ? codex/commission-design ? Shared action contracts: preserve the acting player's method and authority through native rule execution and subsequent play. First build and regression specified in docs/design/61_action_contract_build_plan.md.
- c209.md: c209 ? Codex ? codex/commission-design ? Ground unfamiliar player methods in native effects, bounded search, and actor-owned compound receipts and choices.
- c210.md: c210 ? Codex ? codex/trial-62 ? doc 62 R1 / Honor an unfamiliar outdoor rescue, verify earned credit and later use after reopening in both arms.
- c211.md: c211 ? Codex ? codex/trial-62 ? doc 62 R2 / Bound condition weights and reject unauthorized effects, including conditions on another player.
- c212.md: c212 ? Codex ? codex/trial-62 ? doc 62 R3 / Consume supported conditions in combat while preserving native equipment and combat authority.
- c213.md: c213 ? Codex ? codex/trial-62 ? doc 62 R4 / Fire a condition trigger atomically and disclose only what each observer could know.
- c214.md: c214 ? Codex ? codex/trial-62 ? doc 62 R5 / Separate each local seat?s knowledge and credit, including joint and competing attempts.
- c215.md: c215 ? Codex ? codex/trial-62 ? doc 62 R6 / Compare frozen fresh and control cases across arms, score later use and report the outcome.

