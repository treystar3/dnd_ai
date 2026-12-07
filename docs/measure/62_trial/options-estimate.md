# Estimate: a generic options mechanism in the reader, before R6

**Written by Claude Code on 2026-12-01, for the handoff's "also estimate, without building". Nothing here is built.** The survey
behind it read this worktree only (branch `codex/trial-62`); line numbers are from that read and will drift.

## What is asked

Today the road's option is wired into the reader by hand: `scenes/road_reading.py` adds three fields to every step
(`road_option`, `method_source`, `road_method`), its own instruction text, its own binding and its own fit check. The handoff
asks what it would cost for the scene to offer its real options with IDs from any domain, the reader to pick one and give the
method, and one binding to check faithfulness to the input, so a fresh case is data and not a new reader patch.

## What exists today

Seven modules offer the reader something to choose. Nothing is shared between them: no base class, no registry, no common helper.

| Module | Lines | How it offers | How the choice is carried |
|---|---|---|---|
| `scenes/road_reading.py` | 100 | text + three fields on every step | `_road_binding` on the step |
| `scenes/investigation.py` | 586 | text + `evidence` list on the plan | `_presented_observation` |
| `scenes/agreement_reader.py` | 838 | replaces the whole plan schema | `_agreement` after the steps are rebuilt |
| `scenes/support_actions.py` | 185 | text only; the engine matches phrases | `_support_choice` |
| `llm/observation_reading.py` | 518 | fields on every step, no option list | several private attributes |
| `scenes/quest_site.py` | 198 | text only, reuses `seek` | none, the handler matches the key again |
| `scenes/contract_physical.py` | 396 | a separate reader, not `interpret` | its own contract |

Total about 2,820 lines. Each is wired into `scenes/world.py interpret` by appending to one string and wrapping the schema in
turn (about 70 of that method's 235 lines), plus about 12 other sites in `world.py` that look for one module's private attribute.

## What makes it expensive

1. **Steps are copied and rebuilt in about 20 places after the read**, and a rebuild from a dump drops any field the target class
   does not know. `scenes/encounter_watch.py` already special-cases `road_option` at six sites for this reason; the agreement
   reader drops every non-base field on purpose. A generic field has to survive all of them or be carried beside the step.
2. **The goldens are pinned by the full request hash**, schema included. A field that is present only when a scene offers an
   option keeps them byte-identical, which is how the road, investigation and agreement readers avoid moving them today. A field
   added to the base step for every scene moves all three recordings (47 reader rows).
3. **Two tests pin the base step's shape**: `tools/sim/rebless_527_test.py:182` (against a file pinned from llama.cpp's own
   converter) and `tools/sim/intent_fields_646_test.py:40` (every field the reader fills must be read by a handler).
   `observation_reader_c125_test.py` pins the plan's shape as well.
4. **Every contract must convert to a grammar** (`engine/data_check.py grammar_problems`), so the option list has to stay inside
   the supported schema subset: an enum of the scene's live IDs, not free text.
5. **The audit, the plan repairs and the deed record** each render or key a step from its fields (`engine/intent_audit.py
   describe` and `_key`, `scenes/plan_repairs.py`, `engine/deed_history.py`). Fix 2a had to teach the audit about the road option
   by hand; a generic mechanism needs one hook there, not one per domain.

## What it would be

- One registry: a domain registers `offers(ws, actor_id) -> [Option(id, holder, label, text, facts)]` and `settle(option, method,
  step)`.
- One pair of step fields, present only when at least one option is offered: `option` (an enum of the IDs offered now) and
  `method_source` (the player's words). The plain/unusual judgment becomes the option's own business, not a third global field.
- One binding (who, where, which option, the submitted text) and one faithfulness check: the one fix 1 builds for the road.
- One hook each in the audit's plan line, the ruling's request and the narrator's brief, fed by the option's label and text.
- One carrier that survives the step rebuilds, in place of a private attribute per module.

## Size

**10 to 12 build hours, range 8 to 14, with the road moved onto it and no other domain moved.** That is build and review time at
this trial's pace (one complex build with two review rounds is about two hours), not wall-clock days.

| Piece | Hours |
|---|---|
| Registry, the two fields, schema wrapper, grammar check | 2 |
| Binding and faithfulness check, lifted from the road | 1 |
| Carrier through the step copy sites (the unknown: only grepped, not each read) | 2 to 4 |
| Hooks in audit, ruling and narrator brief | 1.5 |
| The road moved onto it, its tests kept passing unchanged | 2 |
| A second, different domain offered through it as the proof (not a move of an existing one) | 1.5 to 2.5 |

Moving investigation, agreements or observation onto it is not in this figure and I would not do it in the trial: each has its
own shape (a plan-level list, a replaced schema, no option list at all) and each is behind a switch that is off by default.

## Recommendation

**Do not build it before the live re-run.** The re-run on the four fixes answers whether the two arms differ at all. If they do
not, the trial stops at R1 and the mechanism is never needed here. If they do, build it as the first part of R2, where the second
domain it needs as proof is the next real case anyway. The lesson it carries for the rebuild holds either way: options, their
binding and their place in the audit, the ruling and the narrator's brief are one mechanism, and seven hand-wired copies of it
are why each new case in this trial has been a reader patch.

## Not determined

- Which step copy sites matter (about 20 found by search, not each read): the widest part of the range.
- How `tools/sim/gbnf_pinned_527.json` is regenerated, if the base schema ever has to move.
- Whether two options offered in one step (two domains at one place) should be allowed; today the code never does it.
