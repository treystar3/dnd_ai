# S02 Readers: how the model reads a typed line into steps

Tree: C:/Users/tstil/.codex/worktrees/meravia-trial-62/dnd_ai, branch codex/trial-62, HEAD 7a91655. All paths are relative
to it. Read only; nothing was run. Evidence tags: READ (lines read), COUNTED (a search or script count, pattern given),
GUESSED (inferred, not read). "interpret" below means WorldScene.interpret (scenes/world.py:4808).

Orientation. The typed line has ONE ordinary reader (the task name "interpret_action" at scenes/world.py:4940, contract
ActionPlan) and a very large number of optional readers and second readings around it. At shipped settings only the
ordinary reader, its optional independent re-read, and (on risky plans) the audit are live. Everything else is off by a
flag (config.py environment variables, default off) or by a data key.

Where the switches live (READ config.py:1-30, 123; data/rules/inventory.yaml:12-14; data/rules/voice.yaml:7-9;
data/rules/interpret.yaml:30): the reader switches are NOT in data/rules/*.yaml for the most part. They are Python
environment flags in config.py, read once at import (for example DND_DECLARATION_READING). The yaml keys that gate
reading paths are only four: inventory.yaml bind_typed_trades, bind_shop_clicks, verify_purchase_authority, voice.yaml
observation_answers.mode, and interpret.yaml audit_sees_whole_plan (plus config.AUDIT_ENABLED in config.py:77).

---------------------------------------------------------------------------------------------------------------------
## 1. Every model call that reads the typed line (or part of it) to decide what the player is doing

Legend for "Setting": ENV = environment variable read in config.py (shipped default shown); YAML = data/rules key.
"Shipped" = the value with nothing set. Contract = pydantic class (llm/contracts.py unless another module is named).
A row says "extra gate" where I read a second condition inside the code beyond the flag.

### 1a. The ordinary path (live at shipped values)

| Task name | Asker (module.function, file:line of the generate call) | Returns | When it runs | Setting (shipped) |
|---|---|---|---|---|
| interpret_action | WorldScene.interpret -> parse() -> read_plan(...), scenes/world.py:4940 | ActionPlan (llm/contracts.py:659), or EncounterPlan (:777) when a quarry is in view (world.py:4895), or ObservedActionPlan/ObservedEncounterPlan (llm/observation_reading.py) when observation_answers.mode is engine or composed (world.py:4905-4909) | Every typed line that no intercept, answer-to-question or fight handler took first (READ world.py:3299-3400, 3534-3539) | none (always on) |
| interpret_action (independent re-read of the same line) | same parse(), second call at scenes/world.py:4971 with interpreter_context.independent_contract(schema) | the same schema plus repeat_clause and references (engine/interpreter_context.py:385-398) | Only when interpreter_context.repeats_choice (:299) or copied (:308) or last_watch says the first reading repeats a recent choice or copies earlier wording (world.py:4965-4968). History is the last 3 submissions (interpret.yaml:24 recent_inputs.turns 3) | none (always on, conditional on history) |
| audit_meaning | audit_actions.AuditActions.audit_asker().meaning, scenes/audit_actions.py:132 | AuditMeaning (contracts.py:631) | Only when intent_audit.risk_flags returns any flag (engine/intent_audit.py:241-267, 342-344) and the plan has no engine-detectable problem | config.AUDIT_ENABLED = True (config.py:77) |
| audit_compare (plan vs meaning) | audit_asker().compare, scenes/audit_actions.py:136 | AuditVerdict (contracts.py:636) | Right after audit_meaning, same condition | config.AUDIT_ENABLED = True |
| interpret_action (audit's proposal) | audit_asker().propose -> scene.interpret(text, hint), scenes/audit_actions.py:145-149 | ActionPlan through the same parse() as the first reading, then scene.repair() | When the compare says no, or the plan has an engine-detectable problem (intent_audit.py:360-364); up to 2 attempts (:364) | config.AUDIT_ENABLED = True |
| clarify | WorldScene.ask_back, scenes/audit_actions.py:303 | Clarify (contracts.py:511) | When the line could not be acted on (audit failed or unsure, material unresolved, etc.; ask_back call sites in world.py) | none; its answer becomes the hint of the next interpret (world.py:3512-3530) |

Only the first two plus the audit rows can run for "I buy a torch" at shipped values (see section 2).

### 1b. Readers outside the ordinary world turn (still read the typed line)

| Task name | Asker | Returns | When it runs | Setting (shipped) |
|---|---|---|---|---|
| combat_interpret | CombatScene.interpret, scenes/combat_scene.py:658 (called from turn() :875 and :891, and after_free :1400) | CombatIntent via fight_intent_contract (contracts.py:1424, 1437) | Every line typed during a fight that is not an ally item, an order (orders_in) or a bystander line (combat_scene.py:858-892) | none |
| camp_intent | WorldScene.camp_read, scenes/camp_actions.py:296 (via camp_turn intercept) | CampIntent (contracts.py:642) or ObservedCampIntent when observation mode is on | A line typed at an enemy camp the player has not yet fought (intercept "camp", camp_actions.py:70) | none |
| party_intent | WorldScene.party_read, scenes/party_actions.py:88 | PartyIntent (contracts.py:652); on LLMError falls back to keyword_party (party_actions.py:41, :90-91) | Only when the line holds a HINTS word (party_actions.py:26-28, :105-106), not in a fight, and the player is at the guild hall or has a party or posts (:108-112) | none |
| interpret_creation_input | goddess scene interpret, scenes/goddess.py:425 | PlayerTurn (contracts.py:374) | Character creation conversation only | none |
| lesson_want | lesson_ask.read_request, scenes/lesson_ask.py:11 (caller scenes/training_actions.py:149) | LessonWant (contracts.py:1625); falls back to lessons.from_words on LLMError (lesson_ask.py:14-15) | When the player asks a teacher for training | none |
| embedding (not a generate call) | engine/candidates.py about() :48, places() :55, catalogue() :116 via relevance.pick | vector similarity, no contract | Inside interpret, to decide which catalogues, places and people the reader is shown (world.py:4812-4830). Off when EMBED_ENABLED False (config.py:101) | config.EMBED_ENABLED = True |

### 1c. Optional readers and second readings, all OFF at shipped values

Each row: what flag turns it on, the shipped value, and the entry point. All shipped values are the default with no
environment variable set.

| Task name | Asker (file:line of generate) | Returns | When it runs (when on) | Setting (shipped) |
|---|---|---|---|---|
| interpret_action | scenes/compound_routing.py:381 read() | compound_routing contract_for(people) with Proposed parts (compound_routing.py:29-38, 49 contract) | whole line replaces interpret when compound_turn.enrolled (compound_turn.py:20-26: no road, someone present, a hire present, no mentor/camp) | ENV DND_COMPOUND_ROUTING = "" (off), config.py:123 |
| interpret_action | llm/action_reading.py:405 read() | ContractReading (action_reading.py:52) | contract_turn.prepare, before the line operation (world.py:2663-2670) | ENV DND_ACTION_CONTRACT_PILOT unset (off); only read when storage/campaign.py:388-394 stamped the campaign at creation (store.contract_pilot) |
| interpret_action | llm/declaration_graph.py:504 read() | BoundAnswer from GraphAnswer or DirectAnswer (:94, :98) | declaration_play.prepare (declaration_play.py:218) when the place has enrolled subjects (:220-222) | ENV DND_DECLARATION_READING = "" (off); on = "graph" or "direct" (world.py:3484) |
| interpret_action | llm/support_reader.py:293 (_request stages declaration, compare, direct) | Declaration, Alternatives, SingleAlternative | support_inference.prepare when shared_road.active and the player is at a support site (support_inference.py:109-125) | ENV DND_SUPPORT_READING = "" (off); on = direct, compare or grounded (world.py:3500) |
| interpret_action | llm/support_axis.py:138 _request | schema per stage | SUPPORT_READING = "grounded" only (support_inference.py:131-133) | same as above |
| interpret_action | scenes/placement_reading.py:76 read() | NativePlacementReading (placement_reading.py:68ff) | placement_play.prepare (placement_play.py:102), only when physical.REGISTRY entity exists (:103-105) | ENV DND_PHYSICAL_PLACEMENT = "" (off; enroll at world open, world.py:1154); the call itself is not flag-tested, the registry is |
| interpret_action | llm/deed_reading.py:94 _call (read :98, ground :102) | Deed (:10), Binding (:49) | deed_first.prepare (deed_first.py:33), when a station or jobs exist (:46-51) | ENV DND_DEED_FIRST_TRIAL = "" (off) (config.py:25, :28-30) |
| interpret_action | llm/offer_selection.py:71, :78 _pick | contract(len(labels)), _alternatives_contract | deed_first._prepared_choice (deed_first.py:111-135) | ENV DND_PREPARED_OFFER_TRIAL = "" (off) |
| interpret_action | llm/outcome_reader.py:123, llm/preview_reader.py:112, llm/choice_reader.py:69, llm/contrast_reader.py:167, llm/invoice_reader.py:48 and :60, llm/route_policy_reader.py:92 | OutcomeReading and relatives | Reached from tools/outcome_adapter.py via scenes/inference_trial.use (the only call of use outside tests is tools/outcome_adapter.py:199, COUNTED grep "inference_trial.use(" outside tools/sim = 1); route_policy_reader also from scenes/scoped_journey.py and route_policy.py | no setting; trial harness only |
| audit_compare | scenes/agreement_reader.py:117 confirm, :414 confirm_shift, :801 _rest_site | contract by scene, WorkBasis, RestSite | world.py:4897 (LODGING_AGREEMENTS and no quarry and scene() non-None) | ENV DND_LODGING_AGREEMENTS = "" (off) |
| audit_compare | scenes/typed_market.py:190, :447, :551 | MarketDeedScopes, SpokenPrice, PurchaseAuthority | typed purchases with trades bound (world.py:3677, :3688) | YAML inventory.yaml bind_typed_trades false, verify_purchase_authority false |
| audit_compare | scenes/purchase_declaration.py:317 read_declaration | PurchaseDeclaration | counter_occurrence.prepare (world.py:2234) | YAML verify_purchase_authority false |
| audit_compare | scenes/checkout_choice.py:37 second_opinion | CheckoutChoice | purchase_declaration.py:536 | ENV DND_CHECKOUT_CHOICE_SHADOW = "" (off) |
| audit_compare | scenes/compound_turn.py:83 required_result | ResultCondition | a compound part that depends on an earlier one | COMPOUND_ROUTING off |
| audit_compare | scenes/local_journey.py:176, :244; scenes/journey_sequence.py:80 | JourneyDependency, journey contract, SequenceOwnership | world.py:3591-3599 | ENV DND_LOCAL_JOURNEY_AUTHORITY / DND_SCOPED_JOURNEYS = "" (off); DND_SPOKEN_DESTINATIONS, DND_RESOLVED_JOURNEY_SEQUENCE off |
| audit_compare | scenes/investigation.py:252, :282; scenes/witness_confidence.py:44, :215; scenes/custody_address.py:52; custody_give.py:73; custody_return.py:267; engine/registered_opening.py:77; engine/improv_material.py:97 | various | investigation / custody / opening trials | ENV DND_INVESTIGATION_EVIDENCE off; others not traced (GUESSED to be trial-gated) |
| canon_check | scenes/physical_request.py:124, :153, :168, :198, :218; scenes/material_declaration.py:162, :169, :262, :275, :285, :298, :339; scenes/object_inspection.py:125, :202, :278 | ConfigurationProposal etc., TransferCoverage, MaterialCoverage, ObjectHandling etc. | world.py:3576-3586 inside `if material is None and config.INVESTIGATION_EVIDENCE` | ENV DND_INVESTIGATION_EVIDENCE = "" (off) |
| canon_check | scenes/part_actions.py:73, :286, :415, :455, :548, :650 | ReadingPurpose, RecordInspection, MaterialInspection, PublicInspection, FocusedInspection | focused_inspection runs every turn (world.py:3646) but its model calls need INVESTIGATION_EVIDENCE (part_actions.py:363) or a feature that tracks observations (engine/features.py:91) | INVESTIGATION_EVIDENCE off |
| (none; code reads, no model) | scenes/spoken_commitment.py:58 prepare | plan only | world.py:3609 | ENV DND_SPOKEN_COMMITMENTS = "" (off) |
| (none; code reads) | scenes/pack_observation.py whole() | plan | world.py:3536, :3693 | ENV DND_PACK_OBSERVATION = "" (off) |

Not counted as readers of the typed line: work_offer_read (scenes/work_actions.py:217) reads an NPC's speech, not the
player's. trade_narration read_trade_passage (trade_narration.py:375) reads the narrator's passage.

Total generate() call sites naming one of the reading tasks in scenes/ engine/ llm/ (script run over ast of those
folders): interpret_action 17 sites in 16 files, audit_compare 33, canon_check about 30, audit_meaning 1, clarify 1.
(COUNTED by an ast script of generate(...) with a constant first argument; engine/act.py, ruling, situations and other
non-reader sites excluded by hand from the listing.)

---------------------------------------------------------------------------------------------------------------------
## 2. "I buy a torch" and "I buy a torch, then head north" at shipped values

Settings assumed: every config.py flag off; inventory.yaml bind_typed_trades false, bind_shop_clicks false,
verify_purchase_authority false (data/rules/inventory.yaml:12-14); voice.yaml observation_answers.mode "off"
(voice.yaml:8); interpret.yaml audit_sees_whole_plan true (interpret.yaml:30); AUDIT_ENABLED True (config.py:77);
no contract pilot (store.contract_pilot False unless enrolled, storage/campaign.py:388-394). Scene assumed: a town, a
seller of torches present (data/world/roles.yaml:41, :81, :111 give three roles that sell a ware id "torch"), no
fight, no hire, no mentor, no pending question, no waiting act.

### 2a. "I buy a torch"

Order of events (READ unless marked):

1. turn() scenes/world.py:2645. contract_pilot False so contract_turn skipped (:2663). take_up_acts (:2670, def :732)
   runs a model call only if an act waits (engine/act.waiting); not here. deed_rules_enabled False (:2676).
2. asked_operation("line") runs _line (:2682) -> take_line (:3299 area, def at 3314). No stored question, so no
   answer handlers. compound_turn.enrolled False because COMPOUND_ROUTING off (compound_turn.py:21).
3. The 13 intercepts run in order (world.py:3383; table gathered at :7050; COUNTED: 13 `_I(`/`Intercept(` entries across
   camp_actions.py:70, exit_actions.py:19, mentor_actions.py:20-25 (4), party_actions.py:51-53 (3), quirk_actions.py:48,
   spell_actions.py:36, trial_actions.py:28, world.py:6202). Order: errand 10, trial 30, party 40, camp 50,
   mentor_quoted 60, mentor_named 70, spell_book 75, hire 80, farewell 85, exit 100, then the three "late" ones 106-108.
   None of them calls a model for this line as far as read: party_turn needs a HINTS word (party_actions.py:105);
   hire_turn needs a hire (not read in detail; first_person_action in engine/actions.py:219 makes "I buy..." an action
   not an answer); errand_intercept and trial_turn not read in detail (UNDETERMINED whether either calls a model; the
   scenes with generate() I found are listed in section 1 and neither file appears there apart from quirk_actions
   hire_chat at :294, which is a speech reply, not a reader). exit_request (exit_actions.py:46) is regex only and does
   not match "I buy a torch" (no direction word).
4. understood() (:2516) -> understand() (:3320). Gates passed with nothing happening: no purchase_choice question
   (:3321-3330), compound off (:3333), placement_play.prepare (:3477): returns None at once because
   ws.store.load_entity(physical.REGISTRY) is empty (placement_play.py:103-105). DECLARATION_READING "" (:3484) and
   SUPPORT_READING "" (:3500) skip.
5. PACK_OBSERVATION off (:3536) so plan = self.interpret(text) (:3539).
6. interpret (world.py:4808-5060):
   a. Candidate selection by embedding: cand.places, cand.people_elsewhere, cand.catalogue for wares, abilities, pack,
      recipes, buyers, stash (:4812-4846). Each catalogue longer than always_if_short 4 (interpret.yaml:21) is shown
      only if the words are about it by embedding (engine/candidates.py:48) or name an item. (embedding call, not
      generate)
   b. parse() builds the request (world_prompts.interpret_request, world_prompts.py:79) and calls
      generate("interpret_action", INTERPRET_SYSTEM, ..., ActionPlan, temperature=0.2, max_tokens=3200) at
      world.py:4940. CALL 1.
   c. mechanical_plan (:4952) only changes anything for quarry or observation modes (both off).
   d. repeats_choice / last_watch / copied (:4965-4968). With an empty or unrelated history these are False; no second
      call. If the same buy was among the last 3 submissions' decisions, or the reader copied earlier wording, CALL 1b:
      the independent re-read (:4971). Mark: depends on history, not on the line.
7. Back in understand: not protected (no agreement), counter None (verify_purchase_authority false, :3555-3565),
   shared_road not active, INVESTIGATION_EVIDENCE off so no physical_request or material_declaration, journey flags off,
   SPOKEN_COMMITMENTS off. Falls to the else at :3643:
   - self.repair(...) (:3644): runs the 28 repairs, no model (section 5).
   - focused_inspection (:3646): regex first (part_actions.py:606); no model call unless an observation-tracking
     feature is in play. conditional_inspection (:3571 area) regex.
   - audit_plan (:3653) -> audit_actions.py:162 -> ia.audit (engine/intent_audit.py:340): fix(), risk_flags().
     For one buy step with ware "torch": multi_intent no (one step), other_intent no, money_context no (no money
     word, intent_audit.py:19), invalid_step no, unmatched_verb no (buy is in the plan), unmentioned_buy no (ware id
     "torch" shares the stem "torc" with the line, :263). No flags -> Result("skipped") at intent_audit.py:343-344.
     NO audit calls.
8. typed_market branches skipped (bind_typed_trades false :3677; verify_purchase_authority false :3688).
9. execute_deed(0) (:2171) -> prepare_step (:2204): no flags set on the step; prepare_buy if any (reads only); then
   asked_operation("action:buy") -> resolve -> run_step -> on_buy (dispatch getattr(self, f"on_{kind}") at :3861).
   Model calls after this are narration (narrate task), not readers.

Result: 1 reading call (interpret_action), plus 0 to 1 re-read depending on history, plus embedding lookups.
Total generate calls that read the line: 1 (or 2).

### 2b. "I buy a torch, then head north"

Same until step 3. Then:

3b. exit_request (scenes/exit_actions.py:46-64), intercept "exit" order 100, is a REGEX reader of the whole line. It
   builds deeds = own_deeds(text) (:66-74; clauses said to no one) and calls exits.match (engine/exits.py:104). match
   returns a road group when direction_in finds "north" (exits.py:115-117, SECTOR_WORDS) AND LEAVING_RE matches "head"
   (exits.py:26, :122) AND no place name longer than 4 letters appears in the text (:118-121). Then exit_request calls
   leave_by (:57-59) and returns True: the intercept takes the line before any model reads it and the buy clause is
   not read by anything I could find. If the town has no road to the north, match returns (None, "No road leads north
   from here.") (:132) and exit_request refuses the whole line when the place type is in SETTLEMENTS (:60-63). Only if
   the place is not a settlement, or has a delve/combat, or the text names a known place, does the line fall through.
   READ for the code path; NOT RUN, so what leave_by does with the buy clause is UNDETERMINED beyond that it does not
   call interpret.

If the line falls through exit_request (wilderness, or the text contains a place name):

4b. interpret CALL 1: ActionPlan with two steps (buy, move). Prompt rule "List every distinct action in order"
   (world_prompts.py:12-14).
5b. Possible re-read as in 2a step 6d. For a move step decision_of includes "from" the place (interpreter_context.py:238-278).
6b. repair(): includes move_to_present (world.py:3941) and local_building, name_the_target, buy_what_was_named, etc.
7b. audit_plan: risk_flags returns "multi_intent" (len(plan) >= 2, not a party proposal: intent_audit.py:245-246).
   - audit_meaning (audit_actions.py:132) CALL 2, then audit_compare (:136) CALL 3.
   - If compare says no, or problems(plan) non-empty: up to 2 propose() calls (intent_audit.py:364-365), each a full
     interpret() through parse() plus repair() (audit_actions.py:145-159). CALLS 4 and 5 at most.
   - Result statuses: unchanged, changed, repeated, failed, unsure (intent_audit.py:101). failed or unsure end in
     ask_back, which makes a clarify call (audit_actions.py:303) and nothing runs.
8b. Steps execute one at a time: buy first, then move (world.py:2704-2760 loop, execute_deed per step).

So: 3 generate calls when the audit agrees (interpret_action, audit_meaning, audit_compare); up to 5 when it disagrees,
plus a clarify on failure. Not determined: whether the reader would choose the move destination as a place id from the
PLACES list for "north" (depends on the data of the town; not read).

---------------------------------------------------------------------------------------------------------------------
## 3. The kinds of action (engine/actions.py)

Count: 41 kinds (COUNTED: grep -c '^    Action("' engine/actions.py = 41). Table at engine/actions.py:77-190, exposed as
BY_KIND (:192), KINDS (:193), TARGETED (:194), TIME_COST (:195).

Full list in table order (READ): move, explore, look, search, talk, leave_conversation, buy, sell, ability, use, drop,
pick_up, give, show, discard, store, retrieve, equip, forage, craft, work, harvest, join_guild, board, accept_quest,
abandon_quest, train, learn_ability, delve, leave_dungeon, commission, wait, attack, release, hand_over, steal, unlock,
pray, gamble, haggle, other.

Action class (frozen dataclass, engine/actions.py:38-51), 12 fields:
kind, note, minutes (None), targeted (False), verbs (()), words (()), prompt (""), needed_by_rest (True), fills (()),
unread (()), audit_adds (False), takes ("" or "coin" or "goods", TAKING at :54).
The docstring (:1-29) documents each field.

Derived from the table (COUNTED by a script over the file text):
- targeted True: 14 kinds: talk, buy, sell, give, show, work, board, train, commission, attack, steal, unlock, gamble,
  haggle.
- takes: buy coin, join_guild coin, train coin, commission coin, steal goods, gamble coin, haggle coin (7).
- audit_adds True: wait only (1).
- needed_by_rest False: 14 kinds (look, leave_conversation, ability, use, drop, show, discard, store, board,
  abandon_quest, wait, pray, gamble, other).
- unread non-empty: pick_up, show, equip, craft, board, train, commission (7).

How the reader's instructions are built (READ):
- scenes/world_prompts.py:8-61 INTERPRET_SYSTEM is an f-string; the kinds block is `_ac.prompt_block()` (:20) which
  engine/actions.py:253-259 writes as one line per Action: "  <kind> - <prompt, whitespace collapsed>" using `prompt` or
  `note` when the kind is in `compact`.
- The field notes after the kinds block (destination, target, speech, seek, ware, ability, item, count, wait_*, force,
  summary, checks, mark) are hand-written text in world_prompts.py:21-61, not derived from `fills`.
- ENCOUNTER_SYSTEM (world_prompts.py:63-76) replaces the kinds block with QUARRY_ACTIONS (9 quarry options,
  engine/actions.py:57-67) and a second block of 10 compact kinds: move, explore, look, search, ability, wait, other,
  join_guild, accept_quest, train.
- The contract: ActionIntent.kind is Literal[_ACTION_KINDS] imported from engine.actions.KINDS (llm/contracts.py:468,
  :472). ActionIntent has 15 data fields: kind, destination, target, speech, seek, ware, ability, item, count, mark, checks,
  force, wait_minutes, wait_until, summary (READ contracts.py:470-490), plus private attrs (_deed_key, _named, _read_at).
- The request (what is shown): world_prompts.interpret_request (:79-123): TIME, CURRENT PLACE, PLACES, PEOPLE HERE,
  PEOPLE ELSEWHERE, partner, last spoken, FOR SALE, ABILITIES, PACK, KEY ITEMS, GROUND, ITEM BOX, WHO BUYS WHAT,
  RECIPES, contract board, held contracts, spot, permissions, recent submissions, the typed line, markup, review note.
- Consistency: engine/actions.problems (:262-289) is called by engine/data_check.py:759 with INTERPRET_SYSTEM: a kind
  without an on_<kind> method, a kind missing from the instructions, a field in `fills` that ActionIntent lacks, an
  `unread` field not in `fills` are refused at startup. Handler dispatch is getattr(self, f"on_{intent.kind}")
  (world.py:3861). Time costs: TIME_COST from `minutes`.
- Other things derived from the table: VERB_KINDS (:197-200), ACTION_WORDS (:201), ACTION_RE (:241), the audit's
  VERB_KINDS (intent_audit.py:21-23, extended with law.yaml steal, unlock words :24-29), TAKES (intent_audit.py:32).
- The step cap: interpret.yaml actions_per_line 15 (:1); ActionPlan.limit_actions (contracts.py:688ff) keeps 15 and
  puts the rest in `dropped`; "NOT DONE" is recorded (world.py:3699-3703).

---------------------------------------------------------------------------------------------------------------------
## 4. What happens to a line the reader cannot fit to a kind

READ unless marked.
- The kind that catches it is `other`: "anything else they attempt, done where they stand" (engine/actions.py:186-189),
  minutes clock.OTHER_MINUTES. The instructions tell the model never to use it for a journey (move), a hunt (search) or a
  restatement of another action.
- on_other (scenes/world.py:7029-7046): camp asked -> make plain camp (:7032-7034); rest words and at most 12 words ->
  rest (:7038-7040); reading marks at a spot (:7042-7044) -> search_part; else
  engine.act.act(self, self.acting, intent.summary or text, text) (:7046): "the one ruling outside combat: rule, check,
  change, or say no" (comment). That is the improvised-act path, covered by another survey; its model task is
  act_ruling (engine/act.py:316).
- Other catchers: `look` ("think aloud with no one to answer", actions.py:87-88) takes moves within the place
  (the move prompt says upstairs, a table, the bar is look, :78-82) and the repair move_elsewhere rewrites
  (plan_repairs.py:119, world note "upstairs or the bar is look"). `talk` takes any spoken words (:92-95).
- When the reader returns nothing usable: ActionPlan raises "give at least one action" (contracts.py:686-687,
  validator); generate retries (default retries=2, llm/gateway.py:190); after that LLMError, and understood() returns
  False (world.py:2523-2526), so the line is not taken, no time passes (world.py:2724-2726).
- Audit failure paths: status failed or unsure -> ask_back (audit_actions.py:206-213), a `clarify` call asks one question
  in character, and the player's next line is read with the first line and a hint (world.py:3512-3530, hint text at
  :3513-3514).
- An empty plan after interpret is asked back only when the repeat was unresolved or observation mode is on
  (world.py:3541-3546); otherwise understand goes on with an empty plan (UNDETERMINED what later code does with
  plan == [], not traced).
- Lone-look guard: intent_audit.fell_to_look (:330-337) turns a final plan of one look that neither reading held into a
  failed reading (audit_actions.py:195-198).

---------------------------------------------------------------------------------------------------------------------
## 5. Every repair or second reading after the first

### 5a. Second readings (model)
1. Independent re-read: world.py:4968-4985 (condition: repeated choice, copied wording or last_watch, section 1a).
   Changes: replaces `read` with `check` unless repeat_of_last confirms a repeat (:4983-4992); references bound by
   interpreter_context.bind_references (:363-382) carry only referents, never effects or counts. A repeat with no usable
   antecedent turns a lone `other` into an empty plan (unresolved_repeat, :4995-5000).
2. The audit (engine/intent_audit.py): runs only when risk_flags is non-empty. Flags (:241-267): multi_intent (2+ steps),
   other_intent, money_context (MONEY regex :19 and a kind of buy, sell, give, talk, other, work, commission),
   invalid_step (a target not present or an ability not owned, problems() :125-137), work_without_offer,
   unmarked_force, unmatched_verb:<verb> (a verb from VERB_KINDS in the line with no step of its kinds),
   unmentioned_buy. Flow (:340-410): fix(), flags, describe plan as English, meaning call, compare call; if no match a
   proposal (second reading through interpret + repair), at most 2 attempts. What it may change: replace the plan with
   the proposal; but a proposal longer than the plan may add only a step the line's own words ask for (unasked()
   :165-189; the action table lets only `wait` be added, audit_adds); invented additions are dropped (:372-375);
   for plans that take coin or goods (TAKES) a "no" stands only if the proposal keeps what is taken (keeps_taking :57,
   adds_only :50; :377-390); a "no" followed by an identical proposal is status "repeated" and the plan still runs
   (:391-394).
3. clarify (ask_back): a question, not a reading.
4. The re-interpret with a hint when the player answers a question: world.py:3512-3530 (hint text includes the earlier
   line).

### 5b. Repairs (no model), run by self.repair() in a declared order (plan_repairs.py:144-166)
COUNTED: 28 Repair declarations: plan_repairs.py 13 (:124-137), world.py 11 (:3936-3947), listening.py 3 (:24-28),
work_actions.py 1 (:68-69). (f887: 23 since the owner's ruling of 2026-12-06 dropped five, marked below: plan_repairs.py
11, listening.py 0; line numbers here are as counted before.) Orders are unique (data_check refuses duplicates, plan_repairs.problems :41-53).
Changes are logged to self.repairs and the turn log. All run on every interpreted line that is not "protected" (an
agreement) and not "material" (world.py:3643-3644).

order name (file) what it changes
 10 scrub_markup (world.py)      words in *asterisks* are never speech; a talk they emptied goes, one read wordless stays (f915)
 12 settle_targets (world.py)    a near-miss target is the person here
 20 wordless_talk (world.py)     a second wordless talk to the same person goes
 25 walk_after_word (world.py)   a word then a walk to the one it was said to: acknowledgement or the walk goes
 30 move_to_present (world.py)   a move before a word or deal with someone already here is no journey
 35 party_word (world.py)        same words to each party member are one talk; a proposal to go is the deed
 40 narrated_talk (world.py)     a talk whose words narrate another step is not speech
 50 local_building (world.py)    "the inn" with no town named is this town's inn
 57 grounded_item (listening.py) an item given/sold/dropped/shown must be one the line names; dropped by f887 (owner's ruling 2026-12-06, from c250)
 60 tidy_fields                  catalogue label "room from i1" becomes ware and target; id in destination becomes target
 70 one_goodbye                  a talk plus leave_conversation to the same person is one parting
 80 quiet_parting                a parting narrated as speech is not words
 85 gesture_only (listening.py)  a nod or shrug with no words is a gesture; dropped by f887 (owner's ruling 2026-12-06, from c250)
 90 talk_to_deed                 a talk that is cards, haggling, lessons or a job taken becomes that kind
 95 give_for_coin                a thing handed over for coin is a sale; held out to look at is show
100 use_to_ability               an ability named as an item becomes the ability
110 move_elsewhere               out of a delve is leave_dungeon; a roof is other; upstairs or the bar is look
120 fishing                      fishing is one attempt where they stand
130 drop_restatements            a step that only restates another goes; dropped by f887 (owner's ruling 2026-12-06, from c250)
135 buy_what_was_named           stock the line never named, bought beside another ask, goes
140 name_the_target              a targeted step with no target takes the one person the line names
145 to_the_named (listening.py)  words to a named person go to them, not the last companion; dropped by f887 (owner's ruling 2026-12-06, from c250)
150 join_guild (world.py)        paying or asking to join, said to the clerk, is one join_guild
155 social_check                 a named social act in the player's words puts that check on the first talk
160 coin_offered (world.py)      coin offered to someone here is a give
165 deal_then_word               a word to someone, then a deal with them: the deal settles first; dropped by f887 (owner's ruling 2026-12-06, from c250)
168 carcass_part (work_actions)  a part a fresh kill yields, named in an improvised step, is the harvest
170 one_harvest (world.py)       skinning and harvesting is one action

Also, not table-declared: intent_audit.fix() (dedupes, drops an `other` restating a step, drops a bare repeat of a
summary; :192-213), the typed_market passes (conditional_plan, bound_steps, scope_independent_deeds; gated, world.py:3677,
:3688), markers.bind_step (:3671), deed_history.accept (:3678), agreement_reader.check_transfers (protected plans,
world.py:3635), work_barter.prepare (inside the bind_typed_trades branch), interpreter_context.bind_references.

### 5c. Routing and planners
- scenes/compound_routing.py (422 lines) + compound_turn.py (331): a separate whole-line reader that splits a line into
  parts with modes (act, speech, party, offer, return, permission, quote, report, context, condition, unclear;
  compound_routing.py:40) when COMPOUND_ROUTING is on and the scene qualifies (compound_turn.py:20-26). Off.
- engine/action_planner.py (326 lines): no model, a bounded search over typed predicates for the contract pilot
  (imported only by scenes/contract_physical.py:9 and contract_program.py:88, COUNTED grep). Reached only on a campaign
  stamped by DND_ACTION_CONTRACT_PILOT.

---------------------------------------------------------------------------------------------------------------------
## 6. Settings that switch a reader or reading path on or off

Shipped value = the value with no environment set. "Reachable lines" = whole-file line counts (wc -l) of modules whose
only importers are the gated entry points (COUNTED by an ast import graph over scenes engine llm storage core ui
world; script in the scratchpad, imp.py). Where a module also has importers outside the group, it is marked "shared"
and is an upper bound; inline gated lines inside scenes/world.py are not counted.

| Key | File | Shipped | Gates (file:line) | Lines reachable only when on (estimate) |
|---|---|---|---|---|
| DND_DECLARATION_READING ("graph" or "direct") | config.py:6 | "" off | world.py:1151, :1751, :3484, :5448; declaration_question.py:39; storage/campaign.py:705, :769 | declaration_play 327 (shared: placement_play, data_check), declaration_graph 510, declaration_question 72, engine/declaration_binding 129, declaration_effect 39; about 1077 without preview_reader (131, shared). Total group 1208 |
| DND_SUPPORT_READING ("direct", "compare", "grounded") | config.py:8 | "" off | world.py:3500 | support_inference 266, support_reader 321, llm/support_axis 191, scenes/support_axis 171, support_terms 132 = 1081 |
| DND_SHARED_CONSEQUENCES | config.py:7 | off | shared_road.py:18, shared_support.py:104, world.py:1148, campaign.py:705, :769 | shared_road, shared_support, support_actions (sizes not counted) |
| DND_PHYSICAL_PLACEMENT | config.py:5 | off | world.py:1154 (enroll); reader gated by registry (placement_play.py:103) | placement_reading 293 (shared with action_occurrences), placement_play 163, placement_pilot 49 = 505 |
| DND_DEED_FIRST_TRIAL / DND_PREPARED_OFFER_TRIAL | config.py:25-26, :28-30 | off | world.py:2676, :2686, :4744, :4749, :5439, :5681; deed_first.py:29, :42, :208, :226; offer_controls.py:20; guild_actions.py:211-216, :368-376 | deed_first 261 (shared), deed_reading 280, offer_selection 120, offer_controls 168 (shared) = 829, plus offer_verification, rule_offers, deed_marks (not counted) |
| DND_ACTION_CONTRACT_PILOT and DND_ACTION_CONTRACT_DISCOVERY | config.py:2-3 | PILOT off; DISCOVERY on (value `!= "0"`, only stored when PILOT stamps a new campaign, campaign.py:388-394) | store.contract_pilot at world.py:1185, :1496, :1532, :2663, :2676, :2686, :2711; features.py, objects.py | contract_turn 224, action_reading 410, action_occurrences 571, action_planner 326, seat_speech 101, contract_program 343, contract_dialogue 345, contract_physical 396 (shared), contract_ruling 200 (shared) = 2916 |
| DND_COMPOUND_ROUTING | config.py:123 | off | compound_turn.py:21 (via world.py:3365, :3412) | compound_routing 422, compound_turn 331 (shared: custody_return) = 753 |
| DND_LODGING_AGREEMENTS | config.py:16 | off | world.py:3517, :3525, :4897, :1333, :1483, :1551, :5919; audit_actions.py:39; also engine/act.py, objects.py, object_work.py, obligations.py, targets.py, recording.py, storage/campaign.py:400 | agreement_reader 838 (shared: compound_routing), lodging_agreement 397 (shared) = 1235; plus many inline lines in engine/ |
| DND_INVESTIGATION_EVIDENCE | config.py:23 | off | world.py:3576, :1483, :4610, :5828; investigation.py:109, :332, :523, :557; part_actions.py:363; features.py:91; campaign.py:564 | investigation 586, physical_request 343, material_declaration 398 (shared widely), object_inspection 355 = 1682 |
| DND_SPOKEN_COMMITMENTS | config.py:9 | off | world.py:3609; plan_repairs.py:263, :276 (the repairs run when OFF) | spoken_commitment 116 |
| DND_LOCAL_JOURNEY_AUTHORITY, DND_SCOPED_JOURNEYS, DND_SPOKEN_DESTINATIONS, DND_RESOLVED_JOURNEY_SEQUENCE | config.py:10-11, :12, :14 | off | world.py:2206, :3591-3599, :5828; local_journey.py:223, :250 | local_journey 333, scoped_journey 90, route_policy 114, route_policy_reader 140, outcome_reader 140 (shared), journey_sequence 98, spoken_destination 156 = 1071 |
| DND_PACK_OBSERVATION | config.py:13 | off | world.py:3536, :3693 | pack_observation 98 |
| DND_PERCEPTION_SUBJECT_AUTHORITY | config.py:15 | off | scenes/check_actions.py:103 | small, not counted |
| DND_IMPROVISED_EFFECT_CHOICES, DND_REGISTERED_OPENING, DND_OWNED_ACT_AUTHORITY, DND_OWNED_ACT_SEMANTIC | config.py:17-19 | off | engine/act.py:233, :295, :809, :838, :842, :852, :905; world_improv.py:269 | improvised acts, another survey; not counted |
| DND_SELLER_PRODUCT_FACTS, DND_CHECKOUT_CHOICE_SHADOW | config.py:20-21 | off | typed_market.py:324, :434; world.py:5916; purchase_declaration.py:536 | checkout_choice 67; others not counted |
| DND_OBSERVATION_PAGE_TRIAL | config.py:24 | off | world.py:4612 | not counted |
| bind_typed_trades | data/rules/inventory.yaml:12 | false | world.py:916, :2700, :3677, :6254, :6778; 13 places in typed_market.py (COUNTED, grep with verify_purchase_authority) | typed_market and work_barter (sizes not counted) |
| bind_shop_clicks | inventory.yaml:13 | false | shop_actions.py:607, :654, :742; world.py:1485; data_check.py:1845 | not counted |
| verify_purchase_authority | inventory.yaml:14 | false | world.py:2175, :2221, :2233, :3322, :3326, :3555, :3688; shop_actions.py (15 mentions with bind_*, COUNTED) | counter_occurrence 97, purchase_declaration 780 (shared), purchase_terms 265 (shared), purchase_proposal 122, purchase_reference 79 = about 1343 |
| observation_answers.mode ("off", "count", "engine", "composed") | data/rules/voice.yaml:7-9 | "off" | engine/observation_answers.py:12; world.py:4905, :3542, :3544, :5001-5030; camp_actions.py:292 | llm/observation_reading 518 (shared: camp_actions, encounter_watch, local_journey), plus encounter_watch |
| audit_sees_whole_plan | data/rules/interpret.yaml:30 | true | intent_audit.py:270-273 describe(); data_check.py:1013 | tiny; picks how the audit text is cut (80 chars when false) |
| AUDIT_ENABLED | config.py:77 | True | audit_actions.py:180; off gives Result("skipped", fix(plan)) (:186-187) | the audit gate, intent_audit 410 + audit_actions 358 |
| EMBED_ENABLED | config.py:101 | True | engine/candidates.py about() uses relevance.pick, word-share fallback | not counted |
| THINK_TASKS (DND_THINK_TASKS) | config.py:33 | empty | llm/backend (thinking per task) | not counted |

Notes on the estimates: (1) group sums add whole files, so shared modules overcount; (2) the flagged inline branches in
scenes/world.py (7052 lines) and in engine/act.py are not included; (3) `COUNTED` per the script output: DECLARATION
1208, SUPPORT 1081, DEEDFIRST 829, CONTRACT 2916, COMPOUND 753, LODGING 1235, PLACEMENT 505, INVEST 1682, SPOKEN 116,
JOURNEY 1071, PACK 98, PURCHASE 1783 (includes checkout_choice and the three llm readers choice, contrast, invoice at
91 + 201 + 81), OBSERVE 518. Sum of the group totals is 13,795 lines, with overlap between groups (for example
placement_reading is also counted by action_occurrences' importers, material_declaration appears in many).

Other data files that carry reader content but no switch: data/rules/action_contracts.yaml (4 limits: occurrences 15,
search_depth 3, bindings 48, choices 4), declaration_actions.yaml, placement_pilot.yaml, physical_placement.yaml,
support_actions.yaml, shared_support.yaml (all content for the trials above; only read when the trial is on, except
declaration_play.py:RULES which loads declaration_actions.yaml at import, declaration_play.py:15-17).

---------------------------------------------------------------------------------------------------------------------
## 7. Tests and recorded cases that pin readings

tools/sim holds 971 files (COUNTED: ls tools/sim | wc -l). Files that mention each reader (COUNTED: grep -l over
tools/sim/*.py):

| Pattern | Files | Names |
|---|---|---|
| intent_audit | 19 | actions_test, audit_adds_699_test, audit_hunt_698_test, audit_keeps_707_test, audit_test, audit_ware_c156_test, bugs_ad_test, carried_faults_781_test, intercept_test, law_test, line_patterns_648_test, locks_test, own_words_845_test, playthrough3_test, repair_keeps_843_test, standing_test, watch_audit_c126_test, whole_plan_849_test, words_plans_420_test |
| plan_repairs, REPAIR_TABLE, .repair( | 10 | ability_talk_697_test, acting_character_630_test, actions_test, field_functions_test, left_lying_417_test, line_patterns_648_test, nightrun_review_test, pluck_harvest_690_test, trade_words_429_test, whole_plan_849_test |
| audit_plan, audit_asker | 15 | (subset of the audit tests above plus others) |
| .interpret( | 9 | not listed |
| interpret_action (stubbed task) | 41 | not listed |
| interp_eval, interp_cases | 17 | addressed_talk_650, approaches_826, corpus_834, deal_first_667, deed_words_652, hire_beside_674, hour_run_819, intercept_words_654, interp_corpus, interp_eval, line_patterns_648, misread_818, regard_480, talk_deed_653, think_ab_533, thinking_room_534, words_plans_420 (each with _test.py) |
| compound, planner, placement, physical_request, interpreter_context | 11 | action_planner_c209, compound_custody_c170, compound_reader_c170, compound_turn_c170, conditional_prop_c162, interpreter_context_c160, line_patterns_648, physical_placement_c201, physical_turn_account_c164, placement_reader_c201, prose_materiality_c163 |
| deed, declaration, support, agreement, observation, contract readers | 31 | action_limit_c159, action_program_c209, agreement_reader_c156, audit_ware_c156, contract_deed_history_c209, contract_lineage_c209, contract_reading_c209, contract_ruling_c209, declaration_binding_c200, declaration_play_c200, declaration_question_c200, declaration_reader_c200, declaration_recovery_c200, deed_c126, deed_handover_c204, deed_physical_binding_c204, deed_reading_c204, deed_turn_c204, object_terms_c155, observation_answers_c125, observation_camp_c125, observation_reader_c125, offer_controls_c205, selective_offer_c206, support_authority_c199, support_reader_c199, support_scope_c199, support_terms_c199, unfamiliar_support_c199, take_contract_c209, watch_audit_c126, watch_questions_c126 (COUNTED: grep count 31, names above) |
| material_declaration | 0 | no test file names it (COUNTED grep -l "material_declaration" tools/sim/*.py = 0) |
| independent_contract, repeats_choice | 0 | the independent re-read is not named in any tools/sim file (COUNTED) |
| reader-side evaluation tools | | tools/reader_eval.py (491 lines), reader_run.py, reader_train.py, reading_eval.py, action_inference.py, interp_eval.py (726), interp_corpus.py; tests reader_eval_c192, reader_run_c192, reader_train_c192, reader_artifacts_c193, reader_targets_c193, reader_numbers_844, choice_reader_c186, contrast_reader_c186, invoice_reader_c186, outcome_reader_c186, preview_reader_c186, support_axis_reader_c199, action_inference_c185, reading_probe_626 |

Specific pins:
- intent_fields_646_test.py: for every kind, each field in `fills` is read by on_<kind> or declared in `unread`
  (50 checks, COUNTED `^check(` lines). Pins engine/actions.py fills/unread.
- actions_test.py (14 checks), audit_test.py (39), repair_keeps_843_test.py (29), whole_plan_849_test.py (23, pins
  audit_sees_whole_plan true), own_words_845_test.py (110, pins taking), line_patterns_648_test.py (22, a count of every
  word pattern searched over the whole line plus a must-not-take line for each rule).
- data/replay/interp_cases.yaml: 1758 lines, 307 cases (COUNTED `^- name:`), each with a line, a scene, the model's
  reading as `plan` (282 have one) and an expectation. handled_by counts (COUNTED grep -o): interpret 270, fight 11,
  hire 8, exit 5, trial 3, farewell 2, and one each for spell_book, party, mentor_quoted, mentor_quoted_late,
  mentor_named, mentor_named_late, hire_late, errand (sum 307). Run offline by tools/interp_eval.py through
  tools/sim/interp_eval_test.py ("ALL PASS" or the wrong cases). plan_repairs.py:13-16 says every repair is pinned by a
  case here; I did not verify that for each of the 28 (UNDETERMINED).
- data/replay/cases.yaml: 123 lines, 9 cases (`- name`), the audit gate's replays with recorded model replies
  (header says tools/replay.py). tools/sim/audit_test.py is the runner (its docstring says "the replay cases").
- data/replay/scenes.yaml: 17 acceptance scenes with `reads`. data/replay/approaches.yaml, gate.yaml (live gate floors).
- data/replay/sessions: 3 entries, scripts: 2 entries (COUNTED ls | wc -l), whole recorded sessions replayed by
  tools/rerun.py, not per-reading.
- Static check: engine/data_check.py:759 (kinds vs instructions), :1003 and :1013 (interpret.yaml keys present).

---------------------------------------------------------------------------------------------------------------------
## 8. Same job in more than one place

A. Deciding which kind the line is, with a model, in different schemas (all task "interpret_action"):
   - scenes/world.py:4940 (ActionPlan, the live one)
   - scenes/compound_routing.py:381 (Proposed parts, own SYSTEM at :49)
   - llm/action_reading.py:405 (ContractReading with effects, legacy, occurrences)
   - llm/declaration_graph.py:504, llm/deed_reading.py:94, llm/support_reader.py:293, llm/support_axis.py:138,
     scenes/placement_reading.py:76, llm/offer_selection.py:71 and :78, llm/outcome_reader.py:123,
     llm/preview_reader.py:112, llm/choice_reader.py:69, llm/contrast_reader.py:167, llm/invoice_reader.py:48 and :60,
     llm/route_policy_reader.py:92 (each trial-only)
   - scenes/combat_scene.py:658 (combat_interpret), camp_actions.py:296 (camp_intent), party_actions.py:88
     (party_intent), goddess.py:425, lesson_ask.py:11.
   Each of the trial readers carries its own prompt text and its own bound-quote checks.

B. Asking the model a second time what the line meant:
   - audit_meaning plus audit_compare (audit_actions.py:132, :136) with propose
   - independent re-read (world.py:4971)
   - typed_market.py:190, :447, :551; purchase_declaration.py:317; checkout_choice.py:37
   - agreement_reader.py:117, :414, :801; investigation.py:252, :282; local_journey.py:176, :244;
     journey_sequence.py:80; witness_confidence.py:44, :215; custody_address.py:52, custody_give.py:73,
     custody_return.py:143, :267, :314; compound_turn.py:83; engine/registered_opening.py:77;
     engine/improv_material.py:97 (task audit_compare); the canon_check task is used the same way in
     physical_request.py (5 sites), material_declaration.py (7), object_inspection.py (3), part_actions.py (6).
   The task names audit_compare and canon_check are reused for unrelated questions (a purchase's authority, a speech
   frame, a lock's coverage). (COUNTED by the ast script: 33 audit_compare, about 30 canon_check sites.)

C. Reading the line with word patterns before or beside the model:
   - exit_request / engine/exits.py (regex over the whole line, takes the line before the model)
   - engine/actions.first_person_action (FIRST_PERSON, INTENDING, STATIVE, actions.py:204-231), ASSENT (:245),
     GO_WORDS (:248), ACTION_RE
   - party_actions HINTS and KEYWORDS (:26-40) and keyword_party fallback
   - combat ORDER_WORDS (combat_scene.py:669ff), orders_in
   - mentor and hire intercepts via engine/addressing
   - plan_repairs regexes GOING, WITHIN, CLIMB, HIGH, FISHING, OUT_OF_DUNGEON, ONWARD, WALKING, GAMBLE, HAGGLE, TRAIN,
     ASKING, JOB, PRAYING, TELLS, LOOKING, SELLING, SHOWING, GIFTING (plan_repairs.py:57-107)
   - intent_audit MONEY, FORCE_WORDS, VERB_KINDS
   - questions.own_deed / command (used at world.py:3427-3445), material_declaration.conditional, part_actions
     _inspection_request
   - lessons.from_words as the fallback of lesson_want

D. Deciding gamble and job from speech in two ways:
   - plan_repairs.py:263 (GAMBLE) and :276 (JOB) turn a talk into gamble or work when SPOKEN_COMMITMENTS is off
   - scenes/spoken_commitment.py:62 uses the same GAMBLE and JOB regexes when it is on (the repairs step aside on the
     flag, :263, :276)

E. Re-running the interpreter with a hint, from three places: the audit's propose (audit_actions.py:149), the
   answer-to-a-question path (world.py:3512-3524), and the independent re-read (world.py:4971, no hint, no history).

F. Fixing a plan after reading: 28 declared repairs (section 5b), intent_audit.fix, ia.unasked/surplus, the typed_market
   passes, agreement_reader.check_transfers, local/scoped journey binders, markers.bind_step. Different modules, same
   stage (between reading and execution).

G. Describing the kinds to a model: engine/actions.prompt_block (live reader, world_prompts.py:20), ENCOUNTER_SYSTEM
   variants (:63-76), compound_routing.SYSTEM (:49, its own kind list via Literal[actions.KINDS]), action_reading
   LEGACY = ("look", "move") with BY_KIND notes (action_reading.py:96, :393), combat_prompts.INTERPRET_SYSTEM (own
   text), camp and party prompts (cpr.SYSTEM, ppr.SYSTEM).

H. Turning a line into a way out of town: exit_request at order 100 versus the model's move kind (move prompt
   actions.py:78-82) versus plan_repairs.local_building and move_elsewhere.

---------------------------------------------------------------------------------------------------------------------
## What I did not cover or could not determine

- Did not read: scenes/offer_verification path (llm/offer_verification.py), scenes/rule_offers, scenes/offer_controls
  beyond head, contract_program, contract_dialogue, seat_speech beyond its docstring, support_axis, route_policy,
  spoken_destination, inference_frame, observation_reading beyond its import sites, encounter_watch, witness_* beyond
  call lines, custody_* beyond call lines, investigation.instructions/contract, road_reading.
- Did not run exits.match or any code. The claim that exit_request takes "I buy a torch, then head north" rests on
  reading exits.py:104-132 and exit_actions.py:46-64 only; what leave_by does to the buy clause was not traced.
- Did not read errand_intercept, trial_turn, hire_turn, mentor_*_turn bodies; whether any calls a model on a plain
  action line is UNDETERMINED (no generate call for them appears in the ast listing except hire_chat and mentor_chat,
  which write replies).
- The per-kind handler details (what on_buy does with the plan) and the model calls after the first step (narration,
  act_ruling) belong to other surveys.
- Line counts in section 6 are whole files, shared modules overcount, and inline gated lines in world.py, act.py,
  objects.py are not counted.
- Section 7 gives file counts and names from grep, not each test's assertions, except where stated.
- ware id "torch" is read from data/world/roles.yaml:41 etc; I did not check that the town the player is in sells torches.
