# Existing-rule re-check against codex/trial-62 (worktree meravia-trial-62/dnd_ai)

All paths below are relative to C:/Users/tstil/.codex/worktrees/meravia-trial-62/dnd_ai. Nothing was run. Writer's answer for all five was "No".

Scoring bar used: the case's own definition (Yes = writer + later reader of the fact; Partly = a rule owns a specific part; No = neighbours only).

## Summary table

| Case | Verdict | Differs from writer? |
|---|---|---|
| T06 whistle cue for one pony | No | no |
| T07 dough to warm stone | No (one half, the placement, is recorded for enrolled fixtures) | no |
| T08 charcoal rubbing | No | no |
| T09 crooked scales | No (a generic "setting" writer exists but its reader is only description text and the case lines do not reach it) | no |
| T11 clerk's seal | **Partly** | **yes** |

## T06 - Two whistles for Pip: No (same as writer)

Writer: none found. Mounts are a flat list of owned mounts on the player row, with no place, no loose state and no per-animal learning.
- engine/mounts.py:50-76: `owned(player)` returns `list(player.mounts)`; `ride()` sets `player.mount`; `buy()` appends an entry. Nothing else is stored per mount.
- scenes/mount_actions.py:25,36: the only reads of `player.mounts` are display, `#mount` selection and purchase.
- No animal has a location: grep for paddock / loose / grazing / pony / palfrey in engine, scenes, services, storage, llm, data/rules, data/world finds only the stable catalogue (data/rules/events.yaml:53-54), the mount-word regex (engine/mounts.py:14) and a bestiary entry.
- engine/taming.py is combat binding (`bind`, `release`, `tamed`, `check`, chance from data/rules/taming.yaml); it has no cue, no training and no non-combat call.
Nearest rules and where they stop:
- Practice: data/rules/improv.yaml `practise` effect (needs regex includes train/training/drill) has `mark: ""` and no `changes`, so nothing is recorded.
- Whistle: improv.yaml `signal` effect (needs regex includes whistle/whistling) has `changes: [{kind: news, text: "A signal was raised at {place}: {what}.", groups: [locals]}]`. That is a place news item for people, not a learned cue on an animal, and nothing reads it as a pony command.
- engine/domain_events.py:641 `Trained` is "was taught {ability} by {name}", a character ability from a mentor.
- data/rules/routines.yaml / engine/routines.py are townsperson placement, "kept nowhere" (engine/routines.py docstring).
Later reader: none (there is nothing to move a riderless animal toward a caller).
Sure: high. Not checked: storage/ column list beyond grep for `.mounts` (storage/invariants.py:140 only checks `p.mount` is in `p.mounts`).

## T07 - Dough by the oven: No (same as writer), with one caveat

Writer for "move the bowl to the warm stone": c201 physical placement exists, but only for enrolled fixtures.
- engine/physical_placement.py:101-105 `initialize_item` gives a loose, non-heavy object `physical_item = {relation: "hand"|"floor", support, support_incarnation}`. `enroll_fixture` (116-166) registers closure + support + item by ref, capped by `max_subjects: 32` (data/rules/physical_placement.yaml:2). Data file for the one authored fixture: data/rules/placement_pilot.yaml (parth, sliding drawer, writing shelf, folded note).
- Relations are floor / pinched / fixed / moving / hand (physical_placement.yaml:3-8). A "warm stone" would be a `fixed` support. The position is saved and read back by `whereabouts`/`observed` (physical_placement.py:223-250).
Later reader of anything time-dependent: none. The only consequences defined are two MotionRules, both on a closure opening (physical_placement.py:29-35: `FallsOnOpening`, `TravelsOnOpening`).
- Object lifecycle has no rising/aging state: data/rules/lifecycles.yaml:75-83 `object: here, carried, hidden, broken, destroyed, gone`.
- Rulings can only change an object to broken or mended: scenes/contract_ruling.py:12 `TRANSITIONS = {"broken": ("here","broken"), "mended": ("broken","here")}`. data/rules/changes.yaml has no "rise"/"warm" change.
- Only time effect on objects is fading of unowned made things (data/rules/objects.yaml `fade_days: 30`, engine/objects.py:203).
- grep dough|rise|ferment|leaven|proof|warm in engine/scenes/services/storage/llm/core finds nothing relevant; "kneading dough" is flavour text (data/world/doings.yaml:79,137).
Caveat for the owner: the "at once" half (bowl rests on warm stone, shown after reopening) is owned by c201 for enrolled objects. Nothing reads "sat on warm stone for an hour". I rate that the neighbour, not the fact.
Sure: high. Not checked: scenes/placement_play.py and scenes/placement_reading.py line by line (the rule file and engine confirm no time/heat field).

## T08 - Take the writing out of the mine: No (same as writer)

Writer candidates and why each stops:
- Make a new object from a ruling: engine/ruling.py:305-312 (`n.kind == "thing"` -> `objects.make(ws.store, here, n.name, n.what, "ruled", ...)`). It creates a new thing whose `what` is whatever text the model wrote in the ruling. It does not copy the source carving and does not change the player's sheet. data/rules/changes.yaml has no "copied"/"inscribed" change (kinds listed lines 8-45).
- Change the appearance text of an existing object: engine/objects.py:183-193 `configure(...)` replaces one `old_value` with `new_value` in `e.data["what"]`, called only from scenes/physical_request.py:323. `new_value` must be quoted from the player's own deed (physical_request.py:131 `new = _quote(proposal.deed, proposal.new_value)`), so the carved text cannot flow in; and the request must be a conditional line (physical_request.py:99 `material_declaration.conditional(text)`), which "take a rubbing" is not.
- Chalk marks: engine/deed_marks.py writes a mark onto a surface (shapes arrow/line/dot, `site.data["deed_mark"] = mark`, line 177), the reverse direction (player writes onto the wall), consuming chalk.
- Wall writing as a feature: data/rules/features.yaml:23 `marks: {words: [marks, carvings, scratches, writing, ...]}`; features hold a `what` text and can be inspected, but nothing carries it to another object.
Later reader (clerk reads a carried sheet): none specific. Carried things reach rulings through engine/targets.py:95 (`what`, condition, "carried by you"), so a description would be visible to the model, which is the neighbour "keeping a description".
grep rubbing|transcri|legible|inscription|lettering|engrav in engine/scenes/services/storage/llm/core: no hit that is relevant.
Sure: high. Not checked: llm/observation_reading.py and engine/quarry_evidence.py in full (grep shows no copy mechanism; quarry evidence is hunt tracks).

## T09 - The crooked scales: No (same as writer), with a borderline

Writer found: scenes/physical_request.py (c162, "Set one intrinsic, reversible configuration on a visible object under the player's stated condition") plus objects.configure (engine/objects.py:183-193).
- It does persist a setting change: `e.data.update(what=appearance, configured=True, touched=minute)` then `store.save_entity(e)`; a ledger "changed" row is added (physical_request.py:312-313).
- Why I still rate No:
  1. The later reader is only the text. `what` is shown to rulings and narration (engine/targets.py:95). Nothing compares two loads against a stored zero, and nothing makes equal weights balance or not except the model reading the description. That is the "keeping a description" neighbour.
  2. The player's lines do not reach it. `prepare` returns None unless the line is conditional: scenes/physical_request.py:99 `if not material_declaration.conditional(text) ... return None`. None of the three T09 lines is conditional. It also needs `config.INVESTIGATION_EVIDENCE` (DND_INVESTIGATION_EVIDENCE=1; scenes/world.py:3575-3581), and the object must be an Entity with a `what` that shows the old setting verbatim (physical_request.py:105-106).
  3. The object must be an unowned or own-carried entity (physical_request.py:`_nearby`); the merchant's scales are by default only a reach prop (data/rules/reach.yaml:48; engine/reach.py), which the case setup replaces by hand-placing.
- Object repair is separate and does not cover this: engine/object_work.py `_broken_here` needs `state == "broken"` and `config.LODGING_AGREEMENTS`; scales off by a small bias are not broken.
If the owner wants a different answer: a conditional wording ("if the left pan is hanging low, set it level") would reach configure and would change the saved description; the later weighing would still be model prose. I would call that Partly at the very most, and only for that wording.
Sure: medium-high. Not checked: scenes/trade_narration.py and shop_actions.py for any weighing use (grep for balance|scales|tare|calibrat in engine/scenes found none; "scales" there are creature scales or town scale).

## T11 - The clerk's seal: Partly (differs from writer's No)

A rule exists that owns the specific part "wax closure that is intact until opened, then broken, and inspectable".
Writer: engine/folio_seal.py (c200).
- engine/folio_seal.py:13 `PROPERTIES = {"seal": "tamper_evidence", "decorate": "decoration", "open": "open", "close": "closed", "inspect": "seal_condition"}`.
- execute, seal: lines 263-265 `if offer.action == "seal": state["indicator"] = "intact"`; spends one wax lot and one horsehair lot (257-262); takes `work_minutes: 2` (data/rules/folio_seal.yaml:4); saved with `ws.store.save_entity(thing)` (280), so it survives reopening.
- Reached by a player line through scenes/declaration_play.py: exact commands (`requested_control`, 104-120) or the model reading the declaration (`declaration_graph.read`, 235) -> `_terms` (141-164) -> `folio_seal.prepare`. Data file for wording: data/rules/declaration_actions.yaml:6 (`seal: [tamper_evidence, "Leave evidence of a later opening with sealing wax and hair.", ...]`).
- Enrolment: scenes/world.py:1151-1153 calls `declaration_play.enroll(self)` -> `folio_seal.enroll_fixture` (engine/folio_seal.py:105-117), which creates ONE authored object `object:parth:dispatch_folio` ("dispatch folio") and grants two pack items (sealing wax, horsehair) once. Only when `DND_DECLARATION_READING` is `graph` or `direct` (config.py:6).
Later reader: same file, `execute` for `open` (lines 269-274):
```
elif offer.action == "open":
    state["position"] = "open"
    reason = "opened"
    if state["indicator"] == "intact":
        state["indicator"] = "broken"
        reason = "opened_seal"
```
and `inspect` (253-254 -> `render`, 208-219) reads the saved indicator ("The strand still lies across the opening in unbroken wax." / "The wax across the opening has split."; data/rules/folio_seal.yaml:11,16,17). `_terms` also refuses re-sealing an intact seal (185-186).
Where it stops, relative to T11:
- Materials are wax + horsehair from the pack, not a clerk's stamp. `_terms` (declaration_play.py:151-154) requires `lots.keys() == {"wax","hair"}`; a line pressing a stamp has no such means, so it is held with "limits"/"unsupported" (declaration_play.py:277, 266-267). The stamp is never an object (data/rules/reach.yaml:38 lists it only as a prop).
- No impression/design field exists: the closure dict is `dict(revision=0, position="closed", indicator="none", decorated=False)` (folio_seal.py:64). "Two ears of barley", who owns the stamp and whose mark it is are not recorded.
- The object is the enrolled "dispatch folio" fixture at Parth, not the guild dispatch to the watch captain (data/rules/guild.yaml:61; engine/quests.py:462-520 `to_role`/`item_description`, scenes/inventory_actions.py:216 `meant_for`). No code links the folio's `closure` to a quest item; a hand-placed dispatch would need `folio_seal.enroll(store, place, ref=...)`, which is callable but not wired to quests.
- Reader is the acting player's own `open`/`inspect`. No NPC (the captain) sees or reacts to the seal before opening; `meant_for` checks the recipient only.
So the part owned: "an intact wax closure on a folio that breaks on opening and stays broken". The part not owned: the clerk's stamp impression, its identity, and the recipient seeing it.
Sure: high that the rule exists and is saved/read; medium on whether a hand-placed dispatch could be enrolled by the trial harness (I did not read tools/ or tests). Not checked: llm/declaration_graph.py (how a "stamp" line is classified), and docs (barred).
Note on gating: all of this needs DND_DECLARATION_READING=graph|direct.

## Dropped

I dropped no claim that I could not confirm in code. Items I could only partly confirm are marked "Not checked" above.
