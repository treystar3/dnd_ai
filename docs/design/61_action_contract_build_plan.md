# Building the action contract for Meravia

**Decision for the Codex prototype · 30 November 2026 · c208.** Build one route from a player's declaration to the game rule that can carry it out. Start with ordinary speech and gambling in the first hour. Extend the same route to a physical act whose result a different character can discover and use. Keep the native rules for what happens. Put the authority to choose *which* rule runs in one place, before anything can spend, reveal, roll or move.

### Implementation checkpoint after c209

On `codex/commission-design`, a fresh campaign created with `DND_ACTION_CONTRACT_PILOT=1` uses the recognition prototype. Set `DND_ACTION_CONTRACT_DISCOVERY=0` before creating a second fresh campaign to compare the same reader, controls and rules with a direct choice of method. Both settings persist across reopening. Existing ordinary campaigns retain their original routing.

The reader supplies verbatim evidence for subjects, methods, qualifiers, dependencies and delegated decisions. The game can recover offsets from uniquely matching passages. For a supported future effect, `engine/action_planner.py` works backward to a single present action. Its native rule must establish a consequence that another rule will actually consume. Direct placement goes through the same checks with all operands fixed. The present implementation covers two future physical consequences, falling or traveling with a moving support. Other native entries include pickup, inspection, moving a closure, speaking, asking and wagering. Exact native movement and looking around remain available.

`scenes/contract_program.py` freezes material alternatives and commits selected occurrences separately. The actor’s original source and native results are available in `storage/action_programs.py`. A later act can use the earlier act’s exact entity change. An intervening writer invalidates that chain. An observation guard needs the observer’s own result for the same item, site and incarnation. When a native ruling can offer a different physical effect, accepting it records the alternative. A later act requiring the unresolved original method stays undone.

A controlled four-character run followed ordinary workshop pickup, travel to an inn, placement, another character opening the door, inspection after reopening, and delivery of a witnessed statement. The comparison needed one extra declaration specifying the position. Both used five explicit choices. See `tools/sim/contract_physical_c209_test.py`. `tools/sim/contract_ruling_c209_test.py` distinguishes recognition from accepting an alternate act. `tools/sim/contract_lineage_c209_test.py` reproduces interruption and an intervening writer. These are controlled model responses. Live recognition, first-hour coverage, player preference, playability on the target hardware and narration accuracy still require evaluation.

The discovery mechanism in C is implemented for the enrolled rules. B’s broader dialogue migration, D’s later instructions, consent, cancellation and independent recovery, and E’s first-hour migration and promotion remain open. Four separate character IDs, saved state and per-viewer pages are exercised today. No new network or lobby is needed to exercise the prototype.

**How to use this plan.** Start at [the build order](#build-order) for the first change. Use sections 1–4 as the interface specification at each checkpoint. A delivers an action from a real player input to a durable answer. B adds multi-act authority. C decides whether backward discovery deserves its cost. D adds future instructions and four-seat recovery. E is the decision about ordinary rollout. A and B are useful independently of C.

### Starting point and player outcome

Use the `codex/commission-design` worktree, `C:/Users/tstil/.codex/worktrees/meravia-commission-design/dnd_ai`. Its base is `9df9f863`. It also contains local prototype files including `engine/physical_placement.py`. The commit alone does not reproduce this starting tree. Paths and line numbers below refer to this tree. Work separately from Claude. The first feature reservation is `c208`. Preserve other contributors' work.

A player can address a dice player without staking money, commit to a wager when they mean to, or devise a method whose consequences cross several systems. They can find out which part worked. A second character can later discover an effect through ordinary play, with their own knowledge. These are consequences of pillars 1 and 2. A short question should get a natural reply (pillars 4 and 7). Keep the seeded world's variation, the speaker's voice and Gemma's room to write (pillars 3 and 5). Preserve costs, meaningful failures, and resistance (pillar 6). The first playable hour, up to fifteen requested actions per input, recent turns available to interpretation, the engine deciding state, and per-character authority are design constraints. The owner reads proposed player-facing wording before release. [Project goals and owner decisions](../../GOALS.md) · [Multiplayer ownership](45_multiplayer_revised.md)

**Why change this boundary?** Earlier first-hour reviews reported a question becoming a wager and a rescue refusal becoming a rescue on the published page. These are earlier play observations. This planning pass inspected source. The wager repair can replace speech and the wager rule can fill in an opponent and stake. On the other side of execution, even accurate engine facts need a final publishing decision. More interpreter training could improve the first reading, but it cannot stop a later substitution or retract a published disclosure. Plans 58–60 and their prototypes supplied scoped clauses, actor-owned offers, native receipts, and physical results that change later play. Their coverage depends on the route or enrolled object. There is no ordinary whole-game action contract today. [Earlier engine plan](58_one_game_master_plan.md) · [Deeds and rewards](59_deeds_and_earned_rewards.md) · [Shared consequences](60_shared_consequences_in_play.md) · [Earlier stop decision](60_shared_consequences_review.md)

**Strongest alternative.** Keep the existing handlers and offer exact actions with all terms bound. Use this as the direct path inside the design and as the comparison for continuing it. A single explicit wager needs no search. The extra machinery earns its cost only when a new combination of existing mechanics works, or consequential ambiguity can be resolved without repeatedly interrupting clear declarations. If native offers produce the same later options and private pages with fewer questions and less new domain code, keep them and stop extending the solver. A catalog of phrase-specific fixes, a new physics engine, and further LoRA training would each leave a key part of this boundary unaddressed. Revisit LoRA when a stable input/output contract makes remaining language errors distinguishable from rule, storage and publication errors.

## 1. Put the boundary on the real input path

| Existing seam | Build here and preserve this behavior |
| --- | --- |
| `scenes/world.py:1486,1514,1560` and `ui/gui/handoff.py:169,199` | `WorldScene.play` is the common entry. Keep private `#help <question>` ahead of gameplay and the existing log/header lifecycle. Type an envelope for raw text, a structured pane action, or an authenticated reply to an issued choice. Mint a request ID once for raw terminal input. Network/desktop retries must keep their original ID. Intentional retyping is a new input. |
| `scenes/world.py:2603,2622,2656,3227,3250`, `engine/questions.py:140,270` | Dispatch the enrolled declaration before the legacy line operation, combat or specialty intercept, repair, or journey audit can act. Keep actor-owned pending questions and their release rules. A short answer goes only to its owning exchange. An unrelated imperative can leave that exchange according to the existing rule. No generic yes accepts a paid choice. |
| `scenes/plan_repairs.py:248`, `scenes/audit_actions.py:153`, `scenes/world.py:2131,2158,2213,2259,3763` | The repair can turn talk into a wager. Audit/preparation can travel or hand in work. Generic post-dispatch can apply time, marks and quests. For an enrolled occurrence, the frozen plan is the last authority. Extract useful native work from these places. Never surround the entire legacy dispatcher with a precheck and then allow it to choose another act. |
| `engine/actions.py:39,76,262`, `scenes/intercepts.py:36`, `scenes/plan_repairs.py:41`, `engine/data_check.py:753` | Keep `Action` and its native owner. Add domain-owned contract registrations and validate the registry at startup alongside the existing action and hook checks. `scenes/rule_offers.py:111` is a useful offers prototype with specific domains. |
| `scenes/world.py:1712,1808,1838,2062`, `storage/input_outcomes.py:86` | Reuse the native operation boundary and input receipts. Add typed results and publication rows inside its commit. The legacy code can release a voided passage and rerun an operation after asking a question. The enrolled path instead prepares outside the writer and publishes only committed facts. |

**Ownership during rollout.** Persist the enabled rule families and contract version on the campaign. An opt-in flag selects the initial families when creating a pilot campaign. A save reopened with different process flags still reads its recorded plans, controls and receipts. Use one router for `play` and gameplay callers that currently enter `turn` directly. Refactor shared entry without recursing from `play` into classification twice. Log the owning path. Private help and read-only UI keep their current routes. The router classifies each gameplay input once.

```python
def route(envelope, seat, manifest):
    source = immutable_input(seat.actor_id, envelope)   # seat is assigned by the game
    if is_private_help(source): return private_help(seat, source)
    request = reserve_or_match_digest(source)           # desktop may already have reserved it
    if not claim_reserved_as_running(request): return recover_status_or_pages(request)
    if is_issued_selection(source): return resolve_owned_control(request)
    if recorded_exchange_owns_entire_input(source): return dispatch_to_recorded_owner(request)
    if is_read_only_control(source): return finish_with_existing_view(request, seat, source)
    readings = read_once_if_needed(source, actor_view(seat), manifest)
    if all_scopes_have_positive_legacy_ownership(readings, manifest):
        return dispatch_existing_once(request, readings, allowed_families=manifest.legacy)
    return prepare_owned(request, readings)             # includes mixes and uncertain boundaries
```

For text, call the owner’s semantic reader once with the actor’s recent public context, live exchange owner and available native actions. It returns scoped candidates for both enrolled and legacy families. The pilot can use a captured completion in place of that call. Pending replies and exact UI commands already have an owner. An ordinary input wholly owned by a disjoint legacy family can pass the existing reader’s result to its dispatcher. Fence the enrolled writers in that campaign so a later legacy repair cannot invoke one without a frozen occurrence. If an unconverted path might write during audit or preparation before the fence, treat that whole path as unresolved or keep that family outside pilot enrollment. A mixed declaration stays with the planner. Present the unresolved clause or offer its separable supported part on new terms. Never feed leftovers back through a second interpretation. Pending legacy questions and fights keep an explicit owner until their actionable entries are migrated. A stale or foreign selection ends at its owning handler.

## 2. Define the interface the reader and native rules share

The proposed modules divide the work by responsibility. `engine/action_contracts.py` owns immutable data, types and a registry. `engine/action_planner.py` is pure. `llm/action_reading.py` produces untrusted readings. `scenes/contract_turn.py` coordinates inputs and native operations. `storage/action_contracts.py` owns SQL. Put adapters beside the domain whose existing rules decide the consequences. Connect them through a small explicit registration list in `scenes/contract_rules.py`. Keep YAML for configurable limits and game tuning, Python for native writers/validators. These are new names. Use existing equivalents where indicated above.

```python
Source = (campaign, actor, request, original_text_or_control, actor_context_revision)
Occurrence = (id, ranges, parent_scope, mode, actor, chosen_method, role_bindings,
              delegated_slots, quoted_words_or_topic, required_effect, purpose,
              allowed_cost_risk, audience_constraint, when, needs, grouping)
# mode: Do | Attempt | Say | AskPerson | If | Future | Quoted | Negated | Hypothetical
# needs: predecessor occurrence + typed result + actor/subject/time constraint
# grouping: ordered together, expressly independent, or atomic condition
Rule = (id, version, native_action, role_types, method_signature, input_predicates,
        possible_branches, result_types, ordinary_consumers, prepare, apply, observe)
Branch = (outcome_kind, mandatory_results, permitted_writes, ordinary_exposures,
          upper_costs, time_bounds, contested_by)
Offer = (rule_version, bound_actor_and_roles, source_basis, branch_terms,
         relevant_reads, effect_links, expiry, digest)
Result = (occurrence, rule_version, branch, exact_subjects, changed, paid, elapsed,
          typed_facts, actual_exposures)  # identity, provenance, observer and time on each fact
```

Keep the original Unicode string unchanged. Offsets are half-open Unicode code-point intervals. Panes carry stable field IDs and issued terms instead. Preserve negations, quotation, condition scope, sequence, retries, different mentions of the same act, and ordinary reported speech. Every substantive span must belong to a scope or be explicitly unresolved. Covariant types alone are insufficient for joins. For example, `Observed(A, item7, on_floor, site9, at=t)` cannot satisfy `Observed(B, item8, ...)`. Separate `Said`, `Heard`, `Observed`, `Consent`, `Transferred` and `WorldState`. Give each effect needing later use a native producer, storage home and ordinary consumer. A brief gesture can finish with its actual exposure alone.

**Implement the reading boundary.** Use the actor's visible handles and recent turns as in `scenes/compound_routing.py:94,135,252,319,374`. Extract a finite list of alternative scopes, role bindings, exact source ranges, means, purpose and explicit limits. Give the model local aliases and public rule descriptions only. Reject invented identifiers, wrong offsets, duplicate occurrences masquerading as different acts, silent parameter defaults, and orphaned qualifiers. On malformed output, a matching previously issued control can still resolve. Otherwise produce a scoped choice with the original input attached. Do not call an extra meaning reader. No model response supplies authorization, probabilities of success, prices or custody.

Native rule validation checks the single reader’s proposed slot values against the immutable submission and the actor’s actual options. A submitted control is an independent witness only for the terms the server displayed and bound to that seat. A verb, an amount somewhere in the text, or agreement between models cannot authorize a money movement. In A, an entirely free-text new wager becomes an exact offer, which the player can accept in one step. A selected wager control with the bound opponent and stake can execute immediately. Ordinary addressed speech through the reader proceeds directly when it has a bound listener, a source-backed topic/utterance and ordinary permitted exposure. Private, conditional or disputed delivery may require an exact choice. Resolved free-text contracts in later families can execute directly when native evidence independently resolves the consequential slots under the relevant owner decision, such as accepting a previously issued exact quote. Never apply the pilot's wager-confirmation policy to the owner's ordinary one-line purchase at a listed price. Keep the source spans and the specific authority for each step in its receipt.

**Define authorization in domain terms.** Distinguish asking the GM for help, asking a character in the world, making a claim in dialogue, and ordering another person. `#help` reads only the actor's view, outside the turn. A quote creates attributable speech. A voluntary transfer requires appropriate custody and consent. An explicitly chosen theft licenses a contested attempt with that rule's failure and exposure. The victim need not consent to the attempt. A player order can be heard without establishing obedience. An express condition on paying or privacy is binding in *every* applicable branch. Treat a stated goal as a purpose unless the player makes it an indispensable condition. When those readings materially differ and both fit the source, present that difference before acting.

**What counts as evidence of a reading.** The model reads meaning once. Native validators check exact offsets, role types, quote boundaries, commitments and prior engine-issued terms. They do not classify the sentence again. If the reader proposes only an incoherent act, retain the source and show the narrowest actor-owned choice that can restore progress. If it proposes two coherent meanings, compare their material effects. A reader can still attach a well-formed quote to the wrong listener. This boundary limits the damage of that error and preserves the evidence needed to improve the reader later.

| State of a candidate | Decision and concrete effect in A |
| --- | --- |
| Contradicted by source scope | Discard and record why. In “I ask the dice player what they are called”, a wager proposal that offers the addressee as its stake, or marks that question as acceptance of terms never issued, has no witness. A valid addressed-question candidate can proceed. When the reader supplied no valid speech candidate, recover through a choice of publicly available acts. Correct speech on that turn is a recognition issue which the boundary alone cannot repair. |
| Plausible but blocked by world state | Retain the source meaning. “I wager one silver with Nera” with an empty purse still means a wager. Reaching the counter or switching to free conversation would require fresh authority. |
| Genuine ambiguity or incomplete slots | If the addressee, commitment, stake, or allowed disclosure changes, show the smallest *public* distinction. Let the actor choose, specify a missing term, revise, or abandon at zero gameplay cost. An open or hypothetical “would you play?” to an NPC stays conversation when that scope is clear. |
| One source-backed reading, one equivalent procedure | Execute on admitted terms. A selected wager with exact recipient and amount can settle directly. A newly composed wager in text may require one selection. The NPC remains free to answer an ordinary question in character. |

Enroll ordinary present-NPC speech and the wager family in A. Source meaning comes from the shared reader, including its candidate for a legacy family. Exact commands and recorded exchanges retain their existing owners. Track clarifications on otherwise clear lines, especially those caused by a reader omitting speech. Narrow pilot enrollment if it breaks neighboring ordinary play. Honor the owner’s one-reader decision and adoption gate in GOALS.md:162.

## 3. Compile chosen acts and discover their supporting effects

```python
def prepare_owned(req, readings):
    interpretations = preserve_material_alternatives(readings, req.original)
    for meaning in interpretations:
        graph = symbolic_occurrences_and_guard_edges(meaning)    # build before binding effects
        for act in graph.authorized_acts():
            candidates = registry.by_method_signature(act.method, act.public_roles)
            if act.has_grounded_effect and (act.has_unbound_slots or not candidates):
                found = discover(act.effect, act.authority, view, graph, budget)
                if found.incomplete: mark_incomplete_for(act)  # partial offers cannot auto-execute
                candidates += found.offers
            for candidate in candidates:
                symbolic = unify(candidate, act.roles, graph.earlier_result_ports)
                verdict = candidate.prepare_known_operands(view, symbolic)
                retain_typed_verdict_and_all_branch_terms(meaning, act, verdict)
        keep_meaning_and_reason_even_if_it_has_no_plan(meaning)
    meanings = discard_source_contradictions(interpretations)  # retain infeasible plausible meanings
    if unexplained_material_scope(meanings) or distinct_material_meanings(meanings):
        mark_materially_disputed_groups_held(req, meanings)  # retain explicitly independent common acts
    agreed_meaning = common_authorized_occurrences_plus_held_groups(meanings)
    for group in agreed_meaning.source_groups:
        for act in group:
            v = resolve_verdict_for_this_occurrence(act, registered_domain_owners)
            if v == SearchIncomplete: freeze_hold(act)
            elif v in (Forbidden, MechanicallyImpossible): freeze_native_refusal(act)
            elif v in (NeedsTerm, Stale, UnsupportedGuard, ProposalOnly): freeze_hold_or_issued_choice(act)
            elif v == DomainConfirmsNoApplicableRule: try_one_scoped_ruling_and_freeze_verdict(act)
            else: freeze_bound_or_symbolic_offer(act)    # deferred operands name required ports
        propagate_blockage_within_group_by_declared_dependencies(group)
    return persist_graph(req, topological_order_with_source_tiebreak())
```

Resolve native verdicts per occurrence. Domain ownership comes from the registered method and typed roles. A denial by the owning rule binds that method even when another adapter returns Inapplicable. If several owners remain plausible, preserve the material difference. Only the absence of any covering rule after complete search may reach an improvised ruling. A refusal freezes that node and its dependents. An expressly independent valid node can still run. The solver unifies typed predicates against (1) admissible facts, (2) the precisely bound result of an earlier authorized occurrence, and (3) the ordinary mechanical consequences of a chosen act. For an unmet effect, look up producer signatures indexed by predicate and role types. Unify subject identities, relevant time, actor/observer, origin and any negative constraints. Search breadth-first with deterministic tie-break on rule ID and bound IDs. Memoize normalized predicates plus their bindings, scope and available authority. Detect cycles on the active path. Share a producer only when it represents the *same intended occurrence*. Two requested knocks stay two knocks. Bind a result-dependent operand at execution from its committed producer. A new voluntary inspection, purchase, movement, disclosure or consent cannot be inserted for free. An available but unchosen voluntary method may be shown as a distinct offer. Its terms require a new choice.

A material signature includes method, subject identity, attempt versus guaranteed outcome, ownership, debits, audience/exposure, durable obligations, time/order, dependencies and partial/failure terms. Compare source interpretations **before** filtering on feasibility. Keep distinct readings even when only one can succeed. Coalesce different derivations of the same authorized signature. An unknown material qualifier, an exhausted search, or lack of a native rule yields an unresolved outcome. An engine refusal needs an established impediment the actor could learn. Put public explanations on pages and private diagnostics in scratch traces. Set the pilot limits in `data/rules/action_contracts.yaml`. Use the existing cap of 15 requested occurrences, depth 3 and 48 producer bindings per request for backward search, up to 4 materially distinct example choices per page. Saturation marks the input unresolved with its original terms, including any excess occurrences. These limits bound internal search and choice display, never story length or possible campaign actions.

**Represent a creative method as a symbolic offer.** In addition to the direct method index, register conditional consequences with typed holes. A rule record distinguishes the voluntary writer, an automatic transition on some *future* event, and a registered later observer. Store a rule version and required consumer on each link. Only the common registry reasons about those links. The native domain still decides whether the relation exists and changes it. Implement `discover` with the following bounded search.

```python
discover(goal, allowed, view, graph, budget):
    # Work items: predicate, substitutions, still-needed prerequisites, derivation, chosen writers
    frontier = queue(initial(goal, bindings_from_visible_handles_and_source(allowed)))
    offers, truncated = [], False
    while frontier:
        node = frontier.pop_in_depth_then_rule_order()
        for edge, binding in lazy_indexed_candidates(node):  # meter each candidate before unification
            if not budget.take_one(): return Incomplete(offers)
            subst = unify_slots_and_provenance(edge, binding, node)
            if subst is None or visited_equivalent(node, edge, subst): continue
            if edge.is_voluntary and not allowed.covers(edge.method, subst, delegated=allowed.slots):
                child = expand_as_proposal_only(node, edge, subst)  # inherited through descendants
            else:
                child = expand(node, edge, subst)         # preserve branch conditions
            # A complete proposal-only derivation can yield a choice. It cannot enter execution.
            child.discharge_from(view.visible_evidence, graph.admissible_predecessors(child))
            if child.adds_dependency_cycle: continue
            if child.complete: offers.append(symbolic_offer(child))
            elif child.within_depth_limit: frontier.push(child)
            else: truncated = True
    return Incomplete(offers) if truncated else Complete(offers)
```

The search goal can be a conditional capability. From `On(OpenTransition(D), StillPlaced(I, pinched, D, incarnation) => FallsTo(I, floor_at(D)))` unify the registered closure-motion consequence, which requires `Placed(I, pinched, D)` and an operable closed D. Placement has an authorizable writer and the player delegated its relation. This yields one executable step, `Place(I, D, pinched)`, and a *conditional* future effect. Opening and observation remain future events. If someone removes the object or replaces the support first, that later opening cannot displace it. Guard the transition against the current item and support incarnation. Check exact item/support identities, current lawful reach and terms. Frozen evidence includes both rule versions and the native future consumer. A request for a guaranteed alert or proof of the opener's identity has additional predicates and fails this derivation. If two placements satisfy the goal but differ materially in damage, secrecy or custody, present their actual difference. If the actor chose no method or materials and granted no means, discovered voluntary acts stay unaccepted offers. No central noun list, phrase fixture, or inferred grant of permission is required.

**Improvisation and world generation.** For a chosen uncertain method, try the existing native ruling/ability or world-extension seam. In `engine/act.py:397,499,975` validation may remove proposed changes. Verify the surviving effect covers the indispensable paid-for effect and the declared success/failure branches before charging. A supported attempt may cost on failure when the player authorized the risk. In `engine/ruling.py:231,272`, an allowed persistent feature can create an examinable part of the world. Record its stable object and normal examining/entering consumer. World generation cannot create the evidence, consent, discovery or success that was a prerequisite of the player's request. Where no physical or social principle supports a claimed benefit, offer only representable progress and its actual terms. Aesthetic detail remains free within the narrator's normal remit.

## 4. Commit, reopen and publish

Use the existing campaign SQLite store as the single authority for all seats. `storage/input_outcomes.py:11,86,110,130,143` already reserves one running input per actor and detects changed payloads. It reconciles unfinished input as interrupted. `engine/deed_history.py:19` and the bounded operation history in `storage/campaign.py:904` are summaries. A resumable plan or a later condition requires its own record. Add tables on fresh installation (`storage/campaign.py:360`) and the next registered schema step (`storage/migrations.py:372`). Previous-version player saves are outside this milestone. The current build must reopen its own campaigns.

| Proposed store and uniqueness within one campaign | Meaning and lifetime |
| --- | --- |
| `action_request(actor, request_id)` PK, `seat_epoch, seq, payload_digest, plan_version, frozen_plan, state` | Companion to the existing input receipt. The immutable plan ID is its originating request ID scoped to the actor. Keep the original input privately while needed. A frozen plan contains occurrence IDs derived from request plus source ordinal, scope, offer terms, dependencies and read sets. Use versioned canonical JSON, sorted keys and stable IDs to digest terms. Never use a mutable label or Python's process-local hash. |
| `action_step(actor, plan_id, ordinal)` PK, `outcome, result, native_op_id` | One final receipt per occurrence for committed, refused or guard-false outcomes. An interrupted *attempt* lives on the plan cursor and has no final step row. The explicitly authorized resume can therefore settle its original ordinal. A dependent consumes the typed result, never a generic success flag, narration, or the fact that an operation existed. |
| `action_choice(choice_id)` PK and `action_wait(wait_id)` PK | Store owner, source occurrence, bound terms/guard, relevant revisions, creation, expiry/cancel policy and state. Selection verifies its actor, digest, expiry and the exact option ID, then consumes it once. A change of terms requires new authority. A future wait also indexes event kind and subject and records the authorized writer and scope. |
| `action_page(op_id, viewer_id, ordinal)` PK, `facts, message_id, render, delivery_state` | Audience determined from actual exposures in the writer. Durable obligation even for an offline seat. Use a stable message ID at the client for redisplay/dedup. Text is visible only to its recipient. A global operation acknowledgement is insufficient. |
| `action_seat(actor)` PK, `epoch, admitted_seq` | Bind a monotonically issued request sequence to the authenticated seat. Keep the high watermark after pruning. On a retry, return the matching live receipt, reject a mismatched payload, or report retired/unknown if below the watermark with no receipt. A repeated retired packet cannot become a new deed. |

For a local or desktop client with only a transport UUID, issue its epoch/sequence at input capture, preserve both across retries and bind that token to the verified actor. Do not silently remint a supplied UUID on a cache miss. On reconnect, re-read outstanding requests, choices and pending pages before admitting a new epoch. Delayed unknown packets from older epochs cannot execute. A fresh deliberate terminal line gets its own token. Do not rely on a single global input counter or current GUI focus. Serialize admission per seat, report busy/out-of-order for future sequence gaps, and revalidate across seats under the campaign writer.

```python
def execute_frozen(plan):
    for step in plan.ready_in_source_order():
        snapshot = read_only_bind_committed_predecessors_and_guard(step)
        # A false guard or absent result cannot generate words for the other person.
        reply = prepare_reply_if_needed_and_guard_true(step, snapshot)  # outside writer
        with scene.operation_for_contract(step.actor, step.native_kind) as op:
            prior = store.final_step(step.key)
            if prior: abort_duplicate_step_and_continue(prior)  # coordinator catches, skips this step
            verify_terms_and_relevant_positive_and_negative_reads(step, current_world)
            bound = bind_result_operands_from_stored_receipts(step)
            decision = evaluate_scope_consent_and_guards(bound, current_world)
            if decision.blocks: commit_nonexecution(step, decision)  # no game charges
            else:
                out = registry[step.rule].apply(op, bound, reply)
                if out in (HoldBeforeWrite, ReprepareBeforeWrite): abort_without_game_commit(out)
                verify_present_emissions_and_stage_final_precommit_check(out, op)
                write_step_and_input_progress(step, op, out)
                persist_publication_obligations(op, project_per_viewer(out))
        # This is the single native commit for this step. No second financial/quest writer.
    finish_request_when_all_occurrences_accounted_for(plan)
    deliver_committed_pages()
```

Implement the duplicate fast return before opening the operation and repeat the identity check under the write lock, with a no-op abort on a race. The pseudocode's nonexecution branch also records an actor-only explanation and dependency status. A plan request progresses `reserved → ready | needs_choice | settled`, `ready → executing → settled | interrupted`. A choice consumes a new authenticated input and resumes only the exact held plan if still valid. Release the original input's one-running-per-actor lease when it starts waiting. A normal false immediate guard settles that clause. If a writer rolls back, restore DB, in-memory state and RNG. Drop held text. An unexpected contract violation interrupts the suffix and records a private diagnostic outside the rolled-back operation. Known changes to material terms pause before spend. A different global revision alone cannot invalidate a second step which follows a valid first. Validate the relevant item, purse, location, occupancy and absence/version predicates under lock. A changed value with identical legal terms may rebind only if the original offer allowed it.

**Which input owns a commit?** Distinguish an immutable `plan_id` from the current transport `lease=(actor, request_id)`. The initial desktop reservation goes through compare-and-set `reserved → running` exactly once, including when a GUI already reserved it. After a host restart, reconcile abandoned leases per `storage/input_outcomes.py:143`. A waiting plan atomically records its choice and closes that input lease using an allowed terminal receipt state and a link to the waiting plan. A selected choice acquires a new running lease, consumes the choice by compare-and-set, and binds the resumed plan to it. Each child writes `action_step(original_actor, plan_id, ordinal)` and advances `input_outcomes.progress(current_lease)` in the same transaction. Selection committed with no first child before a crash leaves an interrupted plan recoverable only by fresh explicit resume. Completion and outstanding status are queryable by both IDs. Implement any transition that also modifies a plan through a transaction-local equivalent of `finish` or `start`. Their existing `_separate_write` rejects calls at active transaction depth. Use the same transaction and notify listeners after it commits.

**Partial completion.** Stop children requiring missing results. Honor explicit independent acts, but stop at consequential ambiguity before executing anything in an inseparable group. For an explicitly atomic request, require one native transaction that can mute *all* irreversible exposure until commit. If unsupported, hold the group and offer separable terms. An interrupted request on startup displays the committed prefix and interrupted remainder. Resuming the remainder requires a fresh actor selection bound to the stored prefix, with a unique claim on that remainder. A second resume cannot repeat it. Never run an interrupted suffix merely because the player opened the save.

**Native write and delivery details.** `storage/campaign.py:435` joins nested transactions. `scenes/world.py:1712` owns in-memory rollback and `engine/session.py:257` restores its snapshot. Introduce an enrolled mode on that operation with a precommit hook and one output path. Avoid nesting `WorldScene.operation`. Place final verification after holder cleanup, automatic save_talk/save_visitors/save_fight/save_player and material flush, before the SQLite commit. Audit declared game writes plus their result and authorized exposure, then permit only the exact receipt/outbox keys expected for this actor and step. Isolate preexisting deferred world generation under its own world operation before binding the offer. Enforce these checks even when the older purchase-verification switch is off. Preserve clock/purse/domain event semantics, include ordinary costs and consequences in the rule branches, and suppress generic console release for enrolled operations. `storage/material_writes.py:42` measures net DB writes and `scenes/world.py:1787` audits selected writes. Install the new tables before instrumentation, verify exact receipt bookkeeping separately and retain domain write verification. A momentary disclosure needs an actual observer record even if no world row changes. Overflow or an undeclared side effect rolls back the operation. Enable actor row concurrency checks for these campaigns even without legacy pilot fixture rows (`storage/campaign.py:674`).

Derive actual hearers/viewers from place, spot, line of sight/hearing rules, permissions and character records, including absent/offline clients. Actual *characters* must be in sensory range at the event. `WorldScene.characters` at `scenes/world.py:2269` and the specialized `scenes/compound_turn.py:193` are insufficient for this purpose. Project the actor's seed facts from immutable original input, authorized acts, actual branch, results and unresolved limits. Another viewer gets only their perceived words/effects or separately acquired evidence. An NPC LLM prompt gets only what that NPC could receive. Hidden intent and offscreen identity must not leak through choice wording, reply generation, witnesses or recovery. Keep game truth, a character's statement and another character's inference separate.

Use `engine/passage_facts.py:65` and `scenes/physical_request.py:194,269` as publication seams. Project viewer facts *before* constructing model input. A protected claim (trade, item, kill or refusal) gets the engine's approved result first. If its passage fails the combined check twice, print the result alone. For unprotected prose, send back once with all detected mismatches and let the second draft stand, logging discrepancies as the owner decided (GOALS.md:161,163,166). Compatible sensory detail is welcome (GOALS.md:149). Even a printed, unprotected prose error confers no typed result, new fact, consent or price on subsequent game actions. Prose alone cannot meet the owner's truthfulness goal. Preserve the boundaries on who receives a page and which facts go into its prompt on every attempt. Keep separate records for rejected drafts, unprotected drafts published with a known mismatch, and the exact text each viewer actually saw.

Store the accepted render under its page ID on first render. Use compare-and-set so competing renderers both deliver the single stored version. A crash after send but before acknowledgement can resend the same ID. Deduplicate that ID in the viewer transcript. Acknowledging seat A never drains seat B.

**Long campaigns and future acts.** Use the existing input receipt window for terminal diagnostic payloads with no dependents. Pin summaries with live guards, offers, outcomes needed for another actor and outstanding pages. Keep durable world changes and knowledge in their domain stores. Plan history eventually expires. Page queues are bounded per recipient. Before an action whose durable page cannot be queued, hold it without game cost, or compact already delivered pages into an actor-owned transcript within the project's history limits. Never drop a pending page privately owed to a different viewer. Index waits by subject/event, prune terminal rows incrementally. Keep the gameplay-bearing world/knowledge/active-wait projection in the state digest (`storage/statehash.py:20`), omit transport timestamps and UUIDs. Starting pilot limits are 4 active choices, 8 active waits and 128 pending page entries per character, tunable in YAML. A reserved explanation for the acting seat can display a full-queue hold without enqueuing the rejected act. Permit acknowledgement, cancellation and draining while at capacity. At capacity return a resolvable hold before spend, offer cancellation of an existing wait where applicable, retain its physical effects until the native rule changes them. A four-seat page backlog must not block unrelated play that owes it no page.

Only explicit future instructions create active waits. Pin the expected event, subject, actor, predicate, expiration policy, resource-hold terms and cancellation right. On a matching committed event enqueue `(wait_id, event_id)` uniquely in the same transaction. A worker checks the guard and applies the already authorized act through the normal writer under a unique firing claim. A one-shot wait is consumed only on its specified terminal outcome. A stale/unknown permission pauses it. Cancelling future release does not undo an earlier physical hold. A newly observed old fact, a live fact, and a report about a fact have different provenance. Use the predicate's declared freshness rule at fire time.

<a id="build-order"></a>

## 5. Build order and decisions at each handoff

Each increment ends in an ordinary player action with a verifiable outcome. Check off a row only when the described native path exists. New test names below are proposed. Use scratch `MERAVIA_SAVES`/`MERAVIA_LOGS`, Python UTF-8, ordinary `play` input, and a stub for deterministic coverage. Reserve subsequent feature IDs when starting separate features. Do not start the model server or use the GPU for these increments without its applicable authorization. This plan adds no new player-facing copy.

### □ A. Ship one complete internal pilot slice with two genuinely different authorities

**Implementation checkpoint, November 30, 2026.** Feature `c208` now reaches normal text input in fresh campaigns created with `DND_ACTION_CONTRACT_PILOT=1`. Reopening preserves enrollment. A public question can reach a present person and their checked reply can become the subject of a follow-up. An exact wager requires an actor-owned choice with native stakes, time and possible payouts. Both paths use the native operation, and the transaction checks the resulting purse, possessions, position, quest fields and owed witness pages before commit. See [source and effect binding](../../llm/action_reading.py), [native transaction entry](../../scenes/contract_turn.py), [public dialogue](../../scenes/contract_dialogue.py), [protected writes](../../engine/action_contracts.py) and [ordinary-input regressions](../../tools/sim/action_contract_c208_test.py).

The first cold player found two faults despite passing positive tests. An ordinary loan and an explicit refusal could each be presented as a wager when the model forced that reading. A speaker could invent a current table price and repeat it into memory. The current wager rule requires an affirmative, independently recognizable staking construction with the actual opponent and amount. Exact source spans alone cannot authorize that offer. The price speaker and reviewer now receive the same public table rules, and unsupported currency claims can exhaust the reply and leave the NPC silent. Legitimate unsupported phrasing can still stall here. This restriction bounds the paid pilot while it is evaluated.

A remains open. The current writer verifies selected protected fields. The complete per-rule write and exposure set, acknowledgement by a remote client, default first-hour coverage, live semantic reliability and the promotion comparison have yet to be demonstrated. Simple free-text looking and direct movement retain a route. Most other free-text actions in this pilot need clarification. This is a scratch-campaign build with provisional player-facing copy.

Start with a failing `tools/sim/action_contract_c208_test.py` through `WorldScene.play` on a fresh campaign with neither a special fixture nor a preselected conversation. Arrange a present eligible NPC and an affordable real wager. Send a question about that person through ordinary text while a controlled reader proposes gambling. Capture the player's text, proposed scope, owning rule, native mutations, per-viewer facts and final visible page. Exercise an expressly authorized wager too. One working half is insufficient.

Implement the common envelope, direct `Speak/AskPerson` and `Wager` signatures, bounded choice, frozen single occurrence, native transaction and durable page first. Use the new shapes in §§2–4. At this stage an occurrence can have zero predecessors and there is no backward expansion or future worker. Put the wager adapter alongside `scenes/pastime_actions.py:52`. Extract a native settle function that accepts actor, present eligible opponent and exact stake expressed in `engine.money` units. Use `data/rules/pastimes.yaml` and existing purse, check, clock and `Gambled` logic. Have both old and enrolled callers share the native settlement where behavior agrees. The legacy caller may choose or clamp its stake before calling. The enrolled text route issues a seat-bound choice through the ordinary prompt or pane. The offer binds the exact amount and opponent, explicitly discloses the rule's ordinary attempt cost and possible gains/losses, and rechecks affordability and the rule's maximum under lock. If an explicit amount becomes illegal, hold without rolling. Dispatch never calls the old parser again.

```python
prepare_wager(view, act):
    who = bind_visible_eligible_person(view, act.target)
    stake = authorized_amount(act.amount, act.delegated_slots, pastimes_rule)
    return offer_if_legal(who, stake, purse_version, opponent_presence, branch_terms)
apply_wager(op, terms):
    receipt = settle_native_wager(op.actor, terms.who, terms.stake, op.rng)
    return native_result(receipt.branch, receipt.debit_or_credit, receipt.minutes, receipt.event)

prepare_speech(view, act):
    return bind_addressed_topic_or_words(view, act.listener, act.spoken_scope, act.audience)
apply_speech(op, terms, response):
    if material_terms_changed(terms, op): return HoldBeforeWrite
    if response.reads_stale(op): return ReprepareBeforeWrite  # discard snapshot, release lock
    # Ready(reply) and explicit NoAnswer are supported, different outcome branches.
    emit_spoken_to_actual_audience(op, terms)
    if response.has_reply: record_npc_response_and_authorized_memory(op, response.reply)
    return speech_result(op, response.branch)           # includes ordinary speech time if applicable
```

Keep a *real* NPC conversation, including who said what, NPC voice, the next conversational referent and permitted knowledge. Split the native dialogue pipeline at `scenes/world.py:5421,5554,5655,5728,5751` into exact recipient and topic preparation, scoped generation outside the writer, then native recording of reply, meeting and legitimately revealed name/memory, time and actual listeners inside. `npc/life.py:445,491,549,558` separates reply preparation from some of its state changes today. Extract the draft-producing portion before the native memory/relationship update. Calling `converse` during preparation already saves an NPC. Avoid mutating live actor/NPC objects or consuming game RNG while preparing a draft. Declare optional greeting/name or reply facts in its branch schema, preserve the existing NPC's agency to decline, and attach an attributed answer for the player's next turn. When the reply's world reads are stale, reprepare outside the writer, or hold if terms changed. Provide the existing approved truthful stand-in when generation fails, with an explicit status that no NPC answer was obtained if appropriate. `answer_only=True` alone still runs recipient and conversation routing. It is insufficient for this contract. Do not allow auto-walk, hand-in, merchant settlement, another recipient or a secret disclosure as an incidental implementation detail.

**Slice exit.** With a valid question candidate, a casual question and follow-up reach the same NPC with zero wager, gambling time or quest hand-in. When the controlled reader supplies only an invalid wager, no coin moves and the actor can recover the speech through a scoped choice. Count that extra choice as a recognition failure. A positive text wager yields exact terms and its issued selection settles by the native rules once across retries and reopen. A question may incur ordinary conversation time. A witness sees only facts they could perceive. An earnest offer, quote, reported action or question about odds cannot grant financial authority. Review player-facing strings with the owner before promotion.

### □ B. Implement source scope, receipts and choices across several acts

Generalize A's frozen single occurrence to up to fifteen. Implement source alternatives, source spans, native evidence and control witnesses, effect matching, material signatures, ordered typed dependencies, group semantics and `needs_choice`. Migrate native dialogue plus selections from all their ordinary entrances. Use actor-bound terms from `scenes/offer_controls.py:64,93,129` as precedent. Add durable option IDs/digests and expiry. Move consequential repairs to candidate production before admission. Reconcile the same committed prefix after save reopen, repeat selection, or two simultaneous seats changing a bound item. Extend `storage/input_outcomes.py`. `engine/operation.py:78` stores only selected extra fields, so use the new typed step row. Existing regression examples: `tools/sim/input_outcome_c138_test.py:273,419`. Exit when paid, quoted, conditional and explicitly independent occurrences can coexist without duplicated execution or a swallowed clause.

### □ C. Bind one unexpected method across physical and social rules

Add the backward index and typed joins in §3. Adapt existing `Place(item, support, relation)`, `MoveClosure(support, setting)`, `Inspect(site, subject)` and the speech rule from A. Preserve instance IDs even for two identical-looking items. Author the rules once. The plan contains **no combined physical-plus-conversation handler**.

```python
Place.prepare     = physical_placement.prepare           # bind actor, actual object and support
Place.apply       = physical_placement.execute           # return Placed(item, relation, support)
MoveClosure.apply = native_feature_transition            # existing motion can produce Displaced(item, site)
Inspect.apply     = inspect_perceptible_subjects         # emits Observed(viewer, item, relation, site, time)
guard_on_Cs_speech = consumes(Observed, same_actor_subject_and_site, permitted_freshness)
# A world relation can support inspection; that relation alone cannot authorize the observer's speech.
```

Player A wedges a portable object against a moving support. B opens it through the ordinary control. That opening displaces the pinched object. An otherwise similar object resting on a fixed surface stays. Reopen. C inspects the area and asks to tell D something only if C sees the named object on the floor. Compile `Inspect(C, site, item)` then `Speak(C, D, words)` guarded by this exact observation. Both acts come from C's source, even if the conditional appears first. The next actor can use what they personally saw or heard. Neither finding the object nor hearing C establishes who moved it. This example uses four character IDs, with zero network lobby work. Inspection accepts a public site or visible object handle. Query perceptible subjects at execution. Hidden floor position cannot determine whether to offer an inspection. C’s guarded speech refers to the inspection's symbolic output port even when there is no observation yet. At runtime an observation of a different object, an unseen item or a false relation yields guard-false and no speech. Ordinary unconditional speech has no such prerequisite.

**The discovery exit for C.** Give the player a reachable portable object and an ordinary shut operable door. The player specifies that opening this door should drop this object at its foot, authorizes positioning it there and delegates *where* to place it. Feed the compiler the actor, chosen item/support and public effect, leaving the method ID and placement relation empty. The reader may describe the chosen activity as positioning. The authorized action envelope licenses placement of this object at this support, and supplies no authority to open it or use other materials. Require the §3 derivation to produce the relation, the one native placement receipt, and a future opening that actually changes ordinary inspection. With the backward producer index disabled, identical input cannot pass by having the reader fill the missing position or by selecting a pre-authored recipe. Repeat with an independently authored composition or alternate registered producer and record how the exact-offer alternative fares. If an exact affordance picker achieves the same player outcome more comfortably, that is evidence to stop solver expansion.

`engine/physical_placement.py:212,249,279` already binds and displaces enrolled objects. `engine/features.py:198,222` is an ordinary closure consumer. `engine/physical_placement.py:180,193` and `scenes/placement_play.py:145` expose inspections. Add the typed, storable actor observation there. In the pilot create relevant affordances through ordinary item/feature creation with stable IDs by factoring the per-entity initialization in `engine/physical_placement.py:55` out of the three-object fixture. Initialize the position at ordinary portable-object birth (`engine/objects.py:98`) and attach a support profile when an ordinary native feature already has compatible operability (`engine/features.py:237`). Key by native reference and incarnation. Do not spawn a fixture or infer operability from an object’s displayed name. Preserve the previous opt-in fixture for comparisons. Label in the campaign inventory exactly which generated supports/items have a real native mechanic. A hand-seeded object proves the adapter but cannot satisfy this increment's ordinary-play exit. Add one independently chosen composition of the same primitives without registering a phrase or a composite rule. If this requires adding a scenario-specific branch to the planner, pause expansion.

### □ D. Finish deferred authority, exposure and four-seat recovery

Implement §4's event-keyed waits, canceled continuations, four independent acknowledgements, offline queues, active-row limits and versioned revalidation. Use the same result relation for an immediate guard and a later observed event. Distinguish historical versus current evidence explicitly. Grant consent and bargains by issuer, beneficiary, subject, constraints, expiry and revocation. Build one actual later instruction with cancellation and one contested attempt using the native law rule (`scenes/law_actions.py:110`). Compare its authority with voluntary giving (`scenes/inventory_actions.py:1044`). Exit when the independently acting characters can return in different orders after a save reopen and obtain only their own pages, with exactly the already committed custody, costs and choices. No new network, account, lobby or client stack is a prerequisite.

### □ E. Migrate the playable hour, then decide the default

Inventory every ordinary entry by native `engine.actions.ACTIONS` kind, legacy `INTERCEPTS`/`REPAIRS` owner, textual command, pane, pending exchange, combat turn and pre/post handler. Keep a migration manifest per row: entry owner, enrolled rule IDs/version, source footprint, mutations and exposures, later consumer, recovery, remaining legacy paths. Prioritize starter-route dialogue, market/quotes and property, travel/inspection and quests, then combat and other consequential commands in actual use. For example `#shopbuy` has its own writer in `scenes/world.py:1563`. `data/rules/inventory.yaml:12,14` flags for typed trade and verification default off. `config.py:23` and `scenes/placement_play.py:102` also guard previous prototypes. A flag, registered method, or passing fixture does not convert ordinary play. Do not retire a family until every reachable mutating entry for it is enrolled or explicitly isolated outside the pilot. Remove duplicate authority at the point of cutover, keep one native writer, and continue to render receipts made by the previous rule version. If a saved rule version has no valid handler, allow reading its past results, hold unfinished work, and require a newly issued choice for changed terms.

At each cutover compare the direct exact-offer/native path on the same unfamiliar input and first-hour options. Record actual player inputs, first mismatching stage, committed results and published pages. The reader change uses a switch in data and a control, with a live corpus baseline taken first. Keep a reader group only when the live pass rate improves and no action kind loses more than two cases (GOALS.md:162). Price the turn on the owner's 4070 Ti Super until the owner confirms the game is fun. Show the 3060 estimate separately under GOALS.md:160. Before enabling protected rendering, count protected turns that exhausted both drafts and showed only the engine result. Record the numerator, all protected turns as denominator, and the acceptable share on the owner-priced hardware before making the promotion decision. The owner explicitly deferred fixing that numeric bar until counts exist. Use the project’s separate first-hour promotion process, including the owner's play and approval of new player-facing lines. A few clean turns establish the narrower behavior. Assess both the narrator's draft accuracy and delivered end-to-end truthfulness on fresh representative play before claiming the above-98% goal. The owner judges whether the hour is fun. [Project truth measures](53_a_narrator_for_the_whole_game.md)

Promote a persisted pilot family to the new-campaign default only after its ordinary routes are covered and it improves the player outcome relative to the simpler alternative. Retain the planner for composition if a player gains reachable consequences without excessive interruptions or loss of truthful narration. If C cannot earn its cost, keep A/B's direct authority and delivery improvements and stop expanding the solver.

**What to do first.** Start at `WorldScene.play` with A's wrong-reader regression and positive native wager. Trace the chosen NPC through the question, reply and follow-up. Bring that one complete slice back before enrolling another family. It can disprove the proposed placement of authority quickly and the result is a better ordinary conversation even if the composition design stops here.

**Cold handoff review.** Two fresh readers received this plan and access to the named code. The first traced the normal wager, stale dialogue, independent acts and interruption recovery. The second tried to satisfy the creative-method milestone using ordinary direct dispatch alone. Their critiques changed the input-lease rules, the order of speech preparation, the native-refusal fallback, and the requirement for C to derive an unprovided placement. Both rechecked their corrections. This establishes that those implementation decisions are recoverable from the document. Live recognition, prose quality and player preference remain unmeasured by this review.
