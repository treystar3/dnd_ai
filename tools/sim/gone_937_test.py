"""(f937) The gone test: what a Stage 0 cut removed is really gone, and the game still starts. Every cut
appends what it removed, and the test then holds for good.

  1. GONE_FILES: no path exists; no tracked Python file imports the module (real import, relative import, a tools/ script imported by
     its bare name, or the dotted name anywhere in code or a string, as __import__ and importlib.import_module take it); no tracked
     text file (launchers, YAML, JS, instructions) names the path with either slash.
  2. GONE_SWITCHES: no name appears as a whole word in any scanned file, as the name, as DND_<NAME> (how config.py reads the
     environment: DND_ plus the same name) or in lowercase (how data/ rule keys are written).
  3. GONE_KEYS: no key appears, outside ALLOWED_STALE_WRITERS, as: a Python string constant that is the key or holds it as a whole
     word (so f-string and concatenation parts too); an annotated field (`key: int`, a pydantic field or dataclass field); an
     attribute (`x.key`); a keyword argument (`f(key=1)`); a quoted string or a `.key` read in ui/gui/web/*.js; a quoted string or
     a mapping key in data/**/*.yaml. NOT caught: a key built at run time from parts that do not hold it whole, a plain local
     variable or function name equal to the key, a key in a dict literal's non-string form, and a key inside a JSON/other data file.
  4. a fresh process imports main, simlib, tools.rerun, tools.turn_state and engine.data_check, and data_check.check() returns an
     empty list (its answer to a problem is a list of messages).
  5. the lists hold no duplicates, and GONE_FILES entries are repo-relative with forward slashes.
  6. self-check: each scanner finds a name known to be present, so none passes only because it finds nothing.

Run: python tools/sim/gone_937_test.py"""

import ast
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
THIS = Path(__file__).resolve().relative_to(ROOT).as_posix()

# a cut appends the repo-relative path (forward slashes) of each file it deleted
GONE_FILES: list[str] = [      # (f962) the action-contract pilot (c208, c209)
    "engine/action_planner.py", "engine/action_contracts.py", "engine/contract_limits.py", "llm/action_reading.py",
    "llm/action_occurrences.py", "scenes/contract_dialogue.py", "scenes/contract_physical.py", "scenes/contract_program.py",
    "scenes/contract_ruling.py", "scenes/contract_turn.py", "scenes/seat_speech.py", "storage/action_programs.py",
    "storage/contract_pages.py", "data/rules/action_contracts.yaml", "tools/sim/action_contract_c208_test.py",
    "tools/sim/action_planner_c209_test.py", "tools/sim/action_program_c209_test.py",
    "tools/sim/contract_deed_history_c209_test.py", "tools/sim/contract_lineage_c209_test.py",
    "tools/sim/contract_physical_c209_test.py", "tools/sim/contract_reading_c209_test.py",
    "tools/sim/contract_ruling_c209_test.py", "tools/sim/contract_source_alignment_c209_test.py",
    "tools/sim/exact_placement_c209_test.py", "tools/sim/seat_speech_c209_test.py", "tools/sim/take_contract_c209_test.py",
    # (f983) the trial marker's block (c162 to c164)
    "scenes/object_inspection.py", "tools/sim/conditional_prop_c162_test.py", "tools/sim/material_condition_c162_test.py",
    # (f984) the placement trial, the off part of c201
    "engine/physical_placement.py", "scenes/placement_pilot.py", "scenes/placement_play.py", "scenes/placement_reading.py",
    "data/rules/physical_placement.yaml", "data/rules/placement_pilot.yaml",
    "tools/sim/physical_placement_c201_test.py", "tools/sim/placement_pilot_c201_test.py", "tools/sim/placement_reader_c201_test.py",
    # (f985) deed first and prepared offers (c204 to c206)
    "engine/deed_marks.py", "scenes/deed_first.py", "scenes/quest_handover.py", "scenes/rule_offers.py", "scenes/offer_controls.py",
    "llm/deed_reading.py", "llm/offer_selection.py", "llm/offer_verification.py", "tools/sim/deed_handover_c204_test.py",
    "tools/sim/deed_handover_fixture_c204.py", "tools/sim/deed_marks_c204_test.py", "tools/sim/deed_physical_binding_c204_test.py",
    "tools/sim/deed_reading_c204_test.py", "tools/sim/deed_turn_c204_test.py", "tools/sim/offer_controls_c205_test.py",
    "tools/sim/offer_selection_c205_test.py", "tools/sim/prepared_offer_turn_c205_test.py", "tools/sim/rule_offers_c205_test.py",
    "tools/sim/selective_offer_c206_test.py",
    # (f1028) compound routing, the off part of c170
    "scenes/compound_routing.py", "scenes/compound_turn.py", "tools/sim/compound_custody_c170_test.py",
    "tools/sim/compound_domains_c170_test.py", "tools/sim/compound_hearing_c170_test.py", "tools/sim/compound_reader_c170_test.py",
    "tools/sim/compound_turn_c170_test.py",
    # (f1030) lodging agreements, spoken commitments and object work (c154 to c156, c191)
    "engine/object_work.py", "scenes/agreement_reader.py", "scenes/lodging_agreement.py", "scenes/spoken_commitment.py",
    "tools/sim/lodging_agreement_c154_test.py", "tools/sim/lodging_guest_c154_test.py", "tools/sim/lodging_opening_c154_test.py",
    "tools/sim/lodging_quest_panel_c154_test.py", "tools/sim/lodging_replay_c154_test.py", "tools/sim/lodging_room_use_c154_test.py",
    "tools/sim/lodging_speaker_c154_test.py", "tools/sim/object_terms_c155_test.py", "tools/sim/object_work_c155_test.py",
    "tools/sim/agreement_reader_c156_test.py", "tools/sim/agreement_topic_c156_test.py", "tools/sim/audit_ware_c156_test.py",
    "tools/sim/spoken_commitments_c191_test.py",
    # (f1049) the declaration and support trials (c199, c200)
    "data/rules/declaration_actions.yaml", "data/rules/declaration_effects.yaml", "data/rules/ferry_order.yaml",
    "data/rules/folio_seal.yaml", "engine/declaration_binding.py", "engine/declaration_effect.py", "engine/ferry_order.py",
    "engine/folio_seal.py", "llm/declaration_graph.py", "llm/support_axis.py", "llm/support_reader.py",
    "scenes/declaration_play.py", "scenes/declaration_question.py", "scenes/support_axis.py", "scenes/support_inference.py",
    "scenes/support_terms.py", "tools/declaration_trial.py", "tools/sim/declaration_binding_c200_test.py",
    "tools/sim/declaration_effect_c200_test.py", "tools/sim/declaration_play_c200_test.py",
    "tools/sim/declaration_question_c200_test.py", "tools/sim/declaration_reader_c200_test.py",
    "tools/sim/declaration_recovery_c200_test.py", "tools/sim/declaration_trial_c200_test.py", "tools/sim/ferry_order_c200_test.py",
    "tools/sim/folio_seal_c200_test.py", "tools/sim/support_authority_c199_test.py", "tools/sim/support_axis_c199_test.py",
    "tools/sim/support_axis_reader_c199_test.py", "tools/sim/support_reader_c199_test.py", "tools/sim/support_scope_c199_test.py",
    "tools/sim/support_terms_c199_test.py", "tools/sim/unfamiliar_support_c199_test.py", "tools/support_inference_trial.py",
    # (f1050) the shared road and the support acts (c198, and the c199 test that was kept for them)
    "data/rules/shared_support.yaml", "data/rules/support_actions.yaml", "engine/shared_support.py", "scenes/shared_road.py",
    "scenes/support_actions.py", "tools/sim/shared_actor_c198_test.py", "tools/sim/shared_consequence_c198_test.py",
    "tools/sim/shared_road_c198_test.py", "tools/sim/support_declaration_c198_test.py",
    "tools/sim/support_publication_c199_test.py",
    # (f1085) the journey trials and the passage opened by a ruling (c183), and the route policy only they read (c186)
    "engine/registered_opening.py", "scenes/journey_sequence.py", "scenes/local_journey.py", "scenes/route_policy.py",
    "scenes/scoped_journey.py", "scenes/spoken_destination.py", "tools/sim/consequential_authority_c183_test.py",
    "tools/sim/local_journey_authority_c183_test.py", "tools/sim/registered_opening_c183_test.py",
    "tools/sim/route_policy_c186_test.py", "tools/sim/scoped_journeys_c183_test.py", "tools/sim/spoken_destination_c183_test.py",
    # (f963) research tools the game never calls (c124, c165 to c167, c192, c193, c203)
    "tools/evidence_comparison.py", "tools/page_helper.py", "tools/reader_eval.py", "tools/reader_run.py", "tools/reader_train.py",
    "tools/transfer_shadow.py", "tools/sim/prebuild/first_domino_c124_test.py", "tools/sim/bound_citations_c167_test.py",
    "tools/sim/displayed_evidence_c203_test.py", "tools/sim/page_helper_c165_test.py", "tools/sim/reader_artifacts_c193_test.py",
    "tools/sim/reader_eval_c192_test.py", "tools/sim/reader_run_c192_test.py", "tools/sim/reader_targets_c193_test.py",
    "tools/sim/reader_train_c192_test.py", "tools/sim/transfer_shadow_c166_test.py", "tools/sim/fixtures/reader_cases_c192.json",
    # (f1086) the market trials (c128 to c132, c148, c176, c182, c185, c186, c188, c194 to c197) and the readers only they called
    "engine/purchase_writes.py", "engine/typed_trade.py", "llm/choice_reader.py", "llm/contrast_reader.py",
    "llm/invoice_reader.py", "llm/outcome_reader.py", "llm/preview_reader.py", "llm/route_policy_reader.py",
    "scenes/checkout_choice.py", "scenes/checkout_tender.py", "scenes/counter_occurrence.py", "scenes/inference_frame.py",
    "scenes/inference_trial.py", "scenes/journey_motion.py", "scenes/purchase_declaration.py", "scenes/purchase_proposal.py",
    "scenes/purchase_reference.py", "scenes/purchase_terms.py", "scenes/seller_product.py", "scenes/trade_narration.py",
    "scenes/typed_market.py", "scenes/work_barter.py", "tools/action_inference.py", "tools/checkout_recovery.py",
    "tools/outcome_adapter.py", "tools/posted_checkout.py", "tools/turn_evidence_pack.py",
    "tools/sim/action_inference_c185_test.py", "tools/sim/checkout_choice_c182_test.py",
    "tools/sim/checkout_recovery_c186_test.py", "tools/sim/checkout_tender_c182_test.py", "tools/sim/choice_reader_c186_test.py",
    "tools/sim/contrast_reader_c186_test.py", "tools/sim/counter_occurrence_c182_test.py", "tools/sim/custody_topic_c182_test.py",
    "tools/sim/displayed_price_c195_test.py", "tools/sim/fallback_wait_c196_test.py", "tools/sim/inference_evidence_c185_test.py",
    "tools/sim/inference_frame_c186_test.py", "tools/sim/inference_isolation_c186_test.py",
    "tools/sim/inference_objects_c186_test.py", "tools/sim/invoice_concession_c186_test.py",
    "tools/sim/invoice_reader_c186_test.py", "tools/sim/journey_motion_c183_test.py", "tools/sim/listed_price_c194_test.py",
    "tools/sim/market_click_c131_test.py", "tools/sim/market_deeds_c176_test.py", "tools/sim/market_language_c129_test.py",
    "tools/sim/market_outgoing_c132_test.py", "tools/sim/market_refresh_c131_test.py", "tools/sim/market_selection_c182_test.py",
    "tools/sim/market_telling_c182_test.py", "tools/sim/market_turn_c132_test.py", "tools/sim/outcome_adapter_c186_test.py",
    "tools/sim/outcome_passage_c132_test.py", "tools/sim/outcome_reader_c186_test.py", "tools/sim/payment_purpose_c182_test.py",
    "tools/sim/payment_routing_c182_test.py", "tools/sim/posted_checkout_c186_test.py", "tools/sim/preview_reader_c186_test.py",
    "tools/sim/purchase_authority_c182_test.py", "tools/sim/purchase_dispatch_c182_test.py",
    "tools/sim/purchase_handoff_c197_test.py", "tools/sim/purchase_pane_c182_test.py", "tools/sim/purchase_quote_c182_test.py",
    "tools/sim/purchase_writes_c182_test.py", "tools/sim/reopened_checkout_c185_test.py",
    "tools/sim/seller_arithmetic_c182_test.py", "tools/sim/seller_knowledge_c188_test.py",
    "tools/sim/seller_product_fact_c188_test.py", "tools/sim/seller_publication_c182_test.py",
    "tools/sim/seller_purpose_c182_test.py", "tools/sim/stay_outcome_c148_test.py", "tools/sim/trade_funds_c128_test.py",
    "tools/sim/trade_narration_c132_test.py", "tools/sim/trade_publication_c128_test.py",
    "tools/sim/turn_evidence_pack_c153_test.py", "tools/sim/typed_trade_c132_test.py", "tools/sim/work_barter_c130_test.py",
    "tools/sim/work_consent_c147_test.py",
    # (f1150) the investigation: a witness told of an inspected thing, a private record, and the inspection's own reader
    "scenes/investigation.py", "scenes/material_declaration.py", "scenes/physical_request.py", "scenes/witness_confidence.py",
    "scenes/witness_publication.py", "tools/investigation_start.py", "tools/sim/bystander_witness_c158_test.py",
    "tools/sim/confidence_start_c158_test.py", "tools/sim/feature_observation_c157_test.py",
    "tools/sim/grounded_inspection_c161_test.py", "tools/sim/inspection_focus_c161_test.py",
    "tools/sim/inspection_routing_c161_test.py", "tools/sim/interview_evidence_c157_test.py",
    "tools/sim/interview_play_c157_test.py", "tools/sim/investigation_start_c157_test.py",
    "tools/sim/keeper_account_c164_test.py", "tools/sim/material_inspection_c162_test.py",
    "tools/sim/physical_turn_account_c164_test.py", "tools/sim/private_record_c158_test.py",
    "tools/sim/prose_materiality_c163_test.py", "tools/sim/record_denial_c158_test.py",
    "tools/sim/record_exterior_c158_test.py", "tools/sim/record_referent_c158_test.py",
    "tools/sim/witness_address_c158_test.py", "tools/sim/witness_page_play_c158_test.py",
    "tools/sim/witness_publication_c158_test.py", "tools/sim/witness_ruling_c158_test.py",
    # (f1059) what filled the slots of Maren's old lines, and the tests of her old script
    "engine/slots.py", "data/rules/slots.yaml", "tools/sim/slots_836_test.py", "tools/sim/mentor_voice_test.py",
    "tools/sim/mercy_first_hunt_c114_test.py",
    # (f1151) the small switched-off trials (c125, c126, c149 to c152, c187, c189, c190)
    "engine/arrival_people.py", "engine/improv_material.py", "engine/journey_clock.py", "engine/markers.py",
    "engine/observation_answers.py", "engine/trail_writer.py", "llm/observation_reading.py", "llm/passage_checks.py",
    "scenes/pack_observation.py", "tools/sim/arrival_people_c150_test.py", "tools/sim/attentive_time_c126_test.py",
    "tools/sim/deed_c126_test.py", "tools/sim/improv_material_c187_test.py",
    "tools/sim/journey_clock_c152_test.py", "tools/sim/marker_authority_c151_test.py",
    "tools/sim/observation_answers_c125_test.py", "tools/sim/observation_camp_c125_test.py",
    "tools/sim/observation_reader_c125_test.py", "tools/sim/observation_wait_c125_test.py", "tools/sim/owned_act_c187_test.py",
    "tools/sim/pack_observation_c190_test.py", "tools/sim/perception_subject_c189_test.py",
    "tools/sim/placed_marker_c151_test.py", "tools/sim/trail_evidence_c126_test.py", "tools/sim/trail_maker_c126_test.py",
    "tools/sim/trail_writer_c126_test.py", "tools/sim/trail_writer_prepared_c126_test.py", "tools/sim/watch_audit_c126_test.py",
    "tools/sim/watch_questions_c126_test.py",
]
# a cut appends each config switch name (as config.py names it) or data/ rule key it removed
GONE_SWITCHES: list[str] = ["ACTION_CONTRACT_PILOT", "ACTION_CONTRACT_DISCOVERY",      # (f962)
                            "PHYSICAL_PLACEMENT",      # (f984)
                            "DEED_FIRST_TRIAL", "PREPARED_OFFER_TRIAL",      # (f985)
                            "COMPOUND_ROUTING",      # (f1028)
                            "LODGING_AGREEMENTS", "SPOKEN_COMMITMENTS",      # (f1030)
                            "DECLARATION_READING", "SUPPORT_READING",      # (f1049)
                            "FREE_MENTOR",      # (f1059)
                            "SHARED_CONSEQUENCES",      # (f1050)
                            "LOCAL_JOURNEY_AUTHORITY", "SCOPED_JOURNEYS", "SPOKEN_DESTINATIONS", "RESOLVED_JOURNEY_SEQUENCE",
                            "REGISTERED_OPENING",      # (f1085)
                            "BIND_TYPED_TRADES", "BIND_SHOP_CLICKS", "VERIFY_PURCHASE_AUTHORITY", "SELLER_PRODUCT_FACTS",
                            "CHECKOUT_CHOICE_SHADOW",      # (f1086)
                            "INVESTIGATION_EVIDENCE", "OBSERVATION_PAGE_TRIAL",      # (f1150)
                            "PACK_OBSERVATION", "PERCEPTION_SUBJECT_AUTHORITY", "OWNED_ACT_AUTHORITY", "OWNED_ACT_SEMANTIC",      # (f1151)
                            "IMPROVISED_EFFECT_CHOICES"]      # (f1174)
# a cut appends each saved key (kv key, record field) the removed code wrote
GONE_KEYS: list[str] = [       # (f962) action_contract_version is left out: the refusal reads it
    "action_contract", "action_program", "action_steps", "contract_pages", "contract_status", "contract_pilot",
    "contract_discovery", "contract_offer_minutes", "contract_witness_pages", "workshop_offcut_born", "_contract_turn",
    "_contract_played",
    # (f983) the marks and the saved question of the same block
    "_material_object", "_physical_request", "inspection_choice", "inspection_choice_actor", "inspection_objects",
    "inspection_method", "inspection_detail",
    # (f984) the placement trial's marks on a thing, a part and a step
    "physical_item", "physical_support", "physical_motion", "_placement_choice",
    # (f985) the deed-first and offer trials' saved questions, marks and arrival
    "deed_first", "prepared_offers", "quest_handover", "offer_op", "deed_arrival", "deed_surface", "deed_mark", "deed_medium",
    "deed_evidence", "prepared_choices", "_deed_first", "_replaces_question",
    # (f1028) the compound line's marks, its saved question and what its operations kept
    "_compound", "compound_restate", "compound_occurrence", "compound_effect", "heard_utterance", "requested_effect",
    "_compound_purchase", "_compound_returned_lots", "_scoped_gift", "_resumed_submission", "custody_status",
    # (f1030) the lodging trial's step marks, the site of a wait, its proof of a repair and its recording's stamp
    "_agreement", "_spoken_job", "room_at", "other_site", "object_effect", "lodging_agreements", "agreements_on_object", "agreement_object",
    # (f1049) the two trials' saved questions, step mark, page note, audit trace and fixtures
    "declaration_actor", "support_actor", "_declaration_choice", "declaration_note", "support_read", "ferry_order", "folio_material",
    "closure_fixture",
    # (f1050) the support's rows, its step mark, page note and page line, and the strict player rows it switched on
    "shared_support", "support_bank", "_support_choice", "support_note", "support_result", "versioned_actor_rows", "_shared_actor_rows",
    # (f1085) the journeys' step marks, what a finished wait and a choice to stay kept, and an opened passage's old words
    "_route_guard", "_settle_alternative", "_sequence_interval", "_route_question", "_local_route_authority", "_local_route_source",
    "_local_route_blocked", "waited_minutes", "route_decision", "initial_description",
    # (f1086) the market trials' saved question, quote, bargain and proof of a payment, and their step marks
    "shop_scope", "purchase_choice", "payment_focus", "purchase_authority", "speech_hash", "payment_reference", "quote_ref", "offer_ref",
    "buy_command", "declined_work", "saved_payment", "purchase_expected", "purchase_route", "last_price_answer",
    "seller_publication", "read_trade_passage", "barter_receipts", "_shop_offers", "_material_guard", "_work_bargain",
    "_counter_occurrence", "_confirmed_purchase", "_confirmed_offer_ref", "_confirmed_fee", "_purchase_declaration",
    "_market_deed", "_market_question",
    # (f1150) the investigation's saved questions, what it kept on a part, in the talk and in the telling, and its step marks
    "material_actor", "inspection_actor", "witness_actor", "witness_words", "interview_contact", "record_access", "confidence_source",
    "private_account", "account_by", "conversation_origin", "keeper_reply", "keeper_journal", "inspection_ref", "inspection_source",
    "physical_publication", "_private_delivery", "_presented_observation", "_witness_question", "_witness_listening",
    "_witness_cited_sources", "_focused_inspection",
    # (f1059) Maren's own model tasks and her contracts; mentor_in, mentor_line and mentor_saved are left out: an older fight's row is read
    "mentor_chat", "mentor_speech", "mentor_voice", "MentorReply", "MentorLines", "MentorSpeech",
    # (f1151) the small trials' marks on a step and what their rows and saves held
    "_pack_viewer", "_unconfirmed_placement", "inventory_observation", "inventory_inspection", "observation_display", "passage_check",
    "wait_row", "wait_shown", "wait_tokens", "trail_evidence", "trail_questions", "trail_find", "follow_trail",
    "duration_source", "concealment_source", "until_rest", "owned_instrument", "owned_target",
    # (f1174) a recording's stamp; the saved question's own mark is left out: it is read to be let go, and for whose it is
    "improvised_effect_choices",
    # (f1175) the settings and words of the removed trials in data/
    "observation_answers", "observation_speech", "wait_receipt", "marker_relations", "marker_text", "marker_words", "arrival_visits",
    "journey_clock", "position_passage", "unclear_words", "distant_words",
]
# tools/sim test paths that write an old key on purpose (a stale-save test)
ALLOWED_STALE_WRITERS: list[str] = ["tools/sim/stale_question_936_test.py", "tools/sim/placement_save_984_test.py",
                                    "tools/sim/deed_save_985_test.py", "tools/sim/agreement_save_1030_test.py",
                                    "tools/sim/declaration_save_1049_test.py", "tools/sim/road_save_1050_test.py",
                                    "tools/sim/journey_save_1085_test.py", "tools/sim/market_save_1086_test.py",
                                    "tools/sim/investigation_save_1150_test.py",
                                    "tools/sim/small_trials_save_1151_test.py"]

# (f937) The one place of exclusions, from every scan below (the test itself is excluded too); each is history, not live code.
EXCLUDED_PREFIXES = {
    "docs/": "design docs and measure notes are history",
    "data/measured/": "written by tools only, never by hand",
    "data/replay/": "recordings, stamped again by each cut that moves the hash",
}
EXCLUDED_FILES = {
    "GOALS.md": "the owner's decisions are history",
}

bad: list[str] = []


def check(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name + ("" if ok else f"  {detail}"))
    if not ok:
        bad.append(name)


def tracked_files() -> list[str]:
    # (f937) Untracked, non-ignored files are read too, so a cut's leftovers are seen before the commit as well as after.
    out = subprocess.run(["git", "ls-files"], cwd=ROOT, capture_output=True, text=True).stdout.split("\n")
    out += subprocess.run(["git", "ls-files", "--others", "--exclude-standard"], cwd=ROOT, capture_output=True, text=True).stdout.split("\n")
    return sorted({r for r in out if r and (ROOT / r).is_file()})


def excluded(rel: str) -> bool:
    return rel == THIS or rel in EXCLUDED_FILES or rel.startswith(tuple(EXCLUDED_PREFIXES))


def read(rel: str) -> str | None:
    try:
        return (ROOT / rel).read_text(encoding="utf-8")
    except (UnicodeDecodeError, OSError):
        return None


def whole_word(name: str) -> re.Pattern:
    return re.compile(r"(?<![A-Za-z0-9_])" + re.escape(name) + r"(?![A-Za-z0-9_])")


def module_of(path: str) -> str:
    p = path[:-3] if path.endswith(".py") else path
    p = p[:-9] if p.endswith("/__init__") else p
    return p.replace("/", ".")


def parse(text):
    try:
        return ast.parse(text)
    except (SyntaxError, ValueError):
        return None


# ---- scanners: each takes {path: text} and returns hit descriptions

def scan_modules(modules: list[str], sources: dict[str, str]) -> list[str]:
    """Python files that import, or hold the dotted name of, a module in `modules` (dotted names)."""
    hits = []
    pats = {m: whole_word(m) for m in modules}
    for f, text in sources.items():
        if not f.endswith(".py"):
            continue
        for m, pat in pats.items():
            if m in text and pat.search(text):      # (f963) the plain look first: the list grows with each cut
                hits.append(f"{f} names the module {m}")
        tree = parse(text)
        if tree is None:
            continue
        pkg = f.split("/")[:-1]
        for n in ast.walk(tree):
            if isinstance(n, ast.Import):
                names = [a.name for a in n.names]
            elif isinstance(n, ast.ImportFrom):
                base = n.module or ""
                if n.level:
                    up = pkg[:len(pkg) - (n.level - 1)] if n.level - 1 <= len(pkg) else []
                    base = ".".join(up + ([base] if base else []))
                names = [base] + [f"{base}.{a.name}" if base else a.name for a in n.names]
            else:
                continue
            for m in modules:
                stem = m.rsplit(".", 1)[-1]
                bare = m == f"tools.{stem}" or m == f"tools.sim.{stem}"       # (f937) a script in tools/ is imported by its bare name
                if any(x == m or x.startswith(m + ".") or (bare and x == stem) for x in names):
                    hits.append(f"{f}:{n.lineno} imports {m}")
    return hits


def scan_paths(paths: list[str], texts: dict[str, str]) -> list[str]:
    """Files that name a path, with either slash. (f937) The bare basename is not matched: names like world.py or app.js sit in
    prose and comments everywhere, so it would drown the test; a launcher run from inside the folder (`cd tools` then `python x.py`) is
    what this misses, and the module scan above still catches a Python import of it."""
    hits = []
    for p in paths:
        forms = {p, p.replace("/", "\\")}
        for f, text in texts.items():
            for form in forms:
                if form in text:
                    hits.append(f"{f} names the path {p}")
                    break
    return hits


def switch_pats(name: str) -> dict[str, re.Pattern]:
    # (f937) config.py reads DND_<SAME NAME>; data/ rule keys are lowercase. Whole-word treats _ as a word character, so each spelling is its own pattern.
    return {sp: whole_word(sp) for sp in {name, "DND_" + name.upper(), name.lower()}}


def scan_switches(names: list[str], texts: dict[str, str]) -> list[str]:
    hits = []
    for s in names:
        for spelling, pat in switch_pats(s).items():
            for f, text in texts.items():
                if spelling in text and pat.search(text):
                    hits.append(f"{s} ({spelling}) in {f}")
    return hits


def scan_keys(keys: list[str], texts: dict[str, str], allowed: list[str]) -> list[str]:
    hits = []
    kset = set(keys)
    pats = {k: whole_word(k) for k in keys}
    for f, text in texts.items():
        if f in allowed:
            continue
        if f.endswith(".py"):
            tree = parse(text)
            if tree is None:
                continue
            for n in ast.walk(tree):
                if isinstance(n, ast.Constant) and isinstance(n.value, str):
                    for k, pat in pats.items():
                        if k in n.value and pat.search(n.value):
                            hits.append(f"'{k}' in a string at {f}:{n.lineno}")
                elif isinstance(n, ast.AnnAssign) and isinstance(n.target, ast.Name) and n.target.id in kset:
                    hits.append(f"'{n.target.id}' as a declared field at {f}:{n.lineno}")
                elif isinstance(n, ast.Attribute) and n.attr in kset:
                    hits.append(f"'{n.attr}' as an attribute at {f}:{n.lineno}")
                elif isinstance(n, ast.keyword) and n.arg in kset:
                    hits.append(f"'{n.arg}' as a keyword argument at {f}:{n.value.lineno}")
        elif f.startswith("ui/gui/web/") and f.endswith(".js"):
            for k in keys:
                m = re.search(r"""['"`]%s['"`]|\.%s(?![A-Za-z0-9_])""" % (re.escape(k), re.escape(k)), text)
                if m:
                    hits.append(f"'{k}' in {f} ({m.group(0)})")
        elif f.startswith("data/") and f.endswith((".yaml", ".yml")):
            for k in keys:
                m = re.search(r"""['"]%s['"]|(?m:^[ \t-]*%s[ \t]*:)""" % (re.escape(k), re.escape(k)), text)
                if m:
                    hits.append(f"'{k}' in {f} ({m.group(0).strip()})")
    return hits


def main_checks() -> None:
    files = [f for f in tracked_files() if not excluded(f)]
    texts = {f: t for f in files if (t := read(f)) is not None}
    pytexts = {f: t for f, t in texts.items() if f.endswith(".py")}

    # ---- 5. the lists are clean
    for label, lst in (("GONE_FILES", GONE_FILES), ("GONE_SWITCHES", GONE_SWITCHES), ("GONE_KEYS", GONE_KEYS),
                       ("ALLOWED_STALE_WRITERS", ALLOWED_STALE_WRITERS)):
        dup = sorted({x for x in lst if lst.count(x) > 1})
        check(f"{label} holds no duplicates", dup == [], dup)
    badpath = [p for p in GONE_FILES if "\\" in p or p.startswith("/") or re.match(r"^[A-Za-z]:", p) or ".." in p.split("/")]
    check("GONE_FILES entries are repo-relative with forward slashes", badpath == [], badpath)

    # ---- 1. files
    check("no file in GONE_FILES exists", [p for p in GONE_FILES if (ROOT / p).exists()] == [], [p for p in GONE_FILES if (ROOT / p).exists()])
    mods = [module_of(p) for p in GONE_FILES if p.endswith(".py")]
    hits = scan_modules(mods, pytexts)
    check("no tracked Python file imports or names a module in GONE_FILES", hits == [], hits[:10])
    hits = scan_paths(GONE_FILES, texts)
    check("no tracked text file names a path in GONE_FILES", hits == [], hits[:10])

    # ---- 2. switches
    hits = scan_switches(GONE_SWITCHES, texts)
    check("no name in GONE_SWITCHES appears (as itself, DND_ or lowercase) in any scanned file", hits == [], hits[:10])

    # ---- 3. keys
    hits = scan_keys(GONE_KEYS, texts, ALLOWED_STALE_WRITERS)
    check("no key in GONE_KEYS appears in scanned code, web or data files", hits == [], hits[:10])

    # ---- 6. self-check: each scanner finds what is there. Names chosen as old and unrelated to any trial feature.
    check("self-check: the module scan finds engine.battlefield, imported by string in engine/combat.py",
          any(h.startswith("engine/combat.py") for h in scan_modules(["engine.battlefield"], pytexts)))
    check("self-check: the module scan finds a relative import and a string import",
          len(scan_modules(["pkg.gone"], {"pkg/a.py": "from . import gone", "pkg/b.py": "from .gone import x", "c.py": "__import__('pkg.gone')"})) >= 3)
    check("self-check: the module scan finds a tools script imported by its bare name",
          scan_modules(["tools.rerun"], {"tools/x.py": "import rerun"}) != [])
    check("self-check: the path scan finds tools/nightrun.py named with a backslash in nightrun.bat",
          any(h.startswith("nightrun.bat") for h in scan_paths(["tools/nightrun.py"], texts)))
    live = scan_switches(["NUM_CTX"], texts)
    check("self-check: the switch scan finds NUM_CTX, its DND_ spelling and its lowercase spelling",
          any("(NUM_CTX) in config.py" in h for h in live) and any("(DND_NUM_CTX)" in h for h in live) and any("(num_ctx)" in h for h in live), live[:3])
    check("self-check: the switch scan finds a name set only through its DND_ spelling",
          scan_switches(["ZZ_ONLY"], {"a.bat": "set DND_ZZ_ONLY=1"}) != [])
    live = scan_keys(["campaign_id"], texts, [])
    check("self-check: the key scan finds campaign_id as a string and in ui/gui/web/phone.js",
          any("in a string at" in h for h in live) and any("ui/gui/web/phone.js" in h for h in live), live[:3])
    live = scan_keys(["max_party"], texts, [])
    check("self-check: the key scan finds max_party in data/rules/party.yaml",
          any("data/rules/party.yaml" in h for h in live), live[:3])
    synth = scan_keys(["zk"], {"a.py": "class M:\n    zk: int = 0\n",
                               "b.py": "v = obj.zk\n", "c.py": "f(zk=1)\n", "d.py": "s = f'x_{n} zk'\n"}, [])
    check("self-check: the key scan finds a declared field, an attribute, a keyword and an f-string part",
          len(synth) == 4, synth)


def fresh_process() -> None:
    # ---- 4. a fresh process imports the entry points and the data check finds nothing
    with tempfile.TemporaryDirectory(prefix="gone937_") as tmp:
        env = dict(os.environ, PYTHONUTF8="1", PYTHONDONTWRITEBYTECODE="1", PYTHONPATH=str(ROOT), MERAVIA_NO_SERVER="1",
                   MERAVIA_SAVES=tmp + "/saves", MERAVIA_LOGS=tmp + "/logs")
        for k in [k for k in env if k.startswith("DND_")]:
            env.pop(k)
        mods = ["main", "simlib", "tools.rerun", "tools.turn_state", "engine.data_check"]
        code = ("import importlib, sys\nfor m in %r:\n    importlib.import_module(m)\n    print('IMPORTED', m)\n"
                "from engine import data_check\nproblems = data_check.check()\nprint('PROBLEMS', len(problems))\n"
                "for p in problems[:10]:\n    print('PROBLEM', p)\n") % (mods,)
        r = subprocess.run([sys.executable, "-c", code], cwd=ROOT, env=env, capture_output=True, text=True, timeout=900)
    out = (r.stdout + r.stderr).strip()
    for m in mods:
        check(f"a fresh process imports {m}", f"IMPORTED {m}" in out, out[-600:])
    check("engine.data_check.check() returns no problem", r.returncode == 0 and "PROBLEMS 0" in out, out[-800:])


main_checks()
fresh_process()
print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad))
sys.exit(1 if bad else 0)
