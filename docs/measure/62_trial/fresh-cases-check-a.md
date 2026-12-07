# Existing-rule check on branch codex/trial-62 (T01 to T05)

Worktree: C:/Users/tstil/.codex/worktrees/meravia-trial-62/dnd_ai (all paths below are relative to it).
Nothing under docs/ was read. condition_needs is false in data/rules/road.yaml:10 and treated as off.
Claims dropped as unconfirmable: 0.

## Road's ordinary need record (condition_needs off)
- Writer: scenes/road_actions.py:654
  `road["aid"] = {"who": who.id, "name": who.label(self.acting), "need": (ev.detail or ev.title).strip(), "tier": tier}`
  Set when an aid stop is entered. Held on player.road, so it is saved with the player (store.save_player at :656).
- The only later fact written is `aid["helped"] = True` in settle_road_aid (:715-716), reached from:
  - perform_road_aid (:660-686): player says "help <name>" / "give a hand to <name>" optionally "with the <phrase>" where phrase must appear in the need text (names_road_aid :688-711, regex deed `help|aid|assist {name}`);
  - stop_step (:725-731): any intent of kind give/use/ability aimed at the holder.
- Readers: perform_road_aid returns None if `aid.get("helped")` (:668), so no second settlement; the departure path (:745-751) pops aid and, if not helped, writes the "walked on past" ledger line and the pass_by deed. Nothing reads the need text except the phrase match at :706.
- It holds no physical fact (no knot, seam, clasp). Help only settles money/reputation/deed (:838-855). Whatever the player physically did is not stored by this record.

## T01 tie skiff to post. Verdict: No. Same as writer.
Writer: none for "boat fast to a post". Nearest owner found and where it stops:
- engine/ferry_order.py (the writer did not mention it; it is new on this branch). It owns a shore rope the PLAYER holds: `OFFERS["hold"] = FerryOffer("tethered", ("launch","hoist"), RULES["rope_hands"])` (:60). _hold (:292) sets `ferry.data["holder"] = who`; _apply launch refuses `if ferry.data["holder"]: return "refused","tethered"` (:~400, in _apply). This is the reader, and it is a real read of saved state, but it is the player's grip (30 minute deadline, hands cost 1, `hold_minutes: 30` in data/rules/ferry_order.yaml), not a rope fast to a post. There is no post, no "tie", no NPC holder; holder must be a character id, and `_ends` ends it when the holder leaves the quay or the deadline passes (:~178).
- Scope: one ferry entity, kind "ferry", enrolled at place parth only (data/rules/ferry_order.yaml:2-3 `place: parth`, `ref: ferry:parth`), created by declaration_play.enroll (scenes/declaration_play.py:34-36) in an enrolled campaign; `_at_quay` requires location == ferry.place. A roadside landing skiff cannot be it. Player verbs are a fixed regex set (engine/declaration_binding.py:20-29: hold, release, amend, cancel, board, leave, launch, moor, hoist, inspect). `moor` there is the passenger bringing the ferry back alongside, with `names[:1]`; no verb for "tie X to Y" or any second object.
- A ferryman who "lets go to pick up his pole" has no counterpart: nothing releases the rope except the holder, expiry or leaving.
- Rig improv: engine/world_improv.py:186-188 `mark = e["mark"].format(what=what)... ws.add_mark(mark)`; data/rules/improv.yaml:~44 `rig: ... mark: "rigged: {what}", changes: [{kind: danger, value: -10, days: 1}]`. A place text mark plus -10 danger for a day; no reader makes a boat stay.
- Placement (engine/physical_placement.py): relations floor/fixed/moving/pinched/hand; `pinched` falls "on opening" (MOTION_RULES :29-34). Authored interior closures only (data/rules/physical_placement.yaml `interior_closures`: inn, guild, guardpost doors), and objects must be in the pilot registry. Not a rope joining two things.
- Road aid: records only helped (see above).
Sure: fairly (80%). Not checked: whether the enrolled-campaign gate (config.LODGING_AGREEMENTS / contract_pilot) could be turned on for a hand-placed landing; the hand-placed skiff would still have no rule. Did not read tools/ tests for ferry (not asked).

## T02 sew split sack. Verdict: Partly. Same as writer.
Writer exists and is reachable:
- data/rules/act.yaml object_methods.effects.mended: `'(?:mend|repair|patch|fix|reseat|stitch|splice) PATIENT(?: (?:by|with|using) NOUN)?'`, `'(?:splice|thread|stitch) NOUN (?:into|through) PATIENT'`, `"close PATIENT's (?:gap|crack|split|seam)(?: with NOUN)?"` (act.yaml ~48-52).
- engine/act.py:616-619 validate: mended only lands on an object whose state is "broken" ("a thing {was} cannot be mended") and only with a physical cause ("mending needs work on the thing"); gated by `config.LODGING_AGREEMENTS` (config.py:16, env DND_LODGING_AGREEMENTS=1).
- Write: engine/act.py:1312-1316 `to = {... "mended": "here" ...}; proof = objects.change(store, e, to, ws.minutes, "an act", actor_id=actor_id, effect=ch.becomes)`; engine/objects.py:284-289 sets `e.data["condition"] = "mended"` when broken -> here with effect mended.
- Binding: engine/object_work.py bind/eligible (:41-70) pin the broken instance and require ("broken","mended","here"); ObjectEffect recorded in the ledger (:73-80).
Later reader of the repaired state: engine/objects.py:195-200 condition_of (visible condition "mended"), and take()/drop() keep condition broken through carrying (:247-249, :270-271). Nothing about contents.
Absent: any container contents, spill or "lifted with the seam down" rule. grep spill/seam/stitch/needle across engine, scenes, services, storage, llm, data/rules found only a part_actions word list (scenes/part_actions.py:27, "stitch" as a book-binding word), the purse regex, features, and prose lists. data/world/goods.yaml:67 grain is a stack good (kind: trade, stack 10), not a container with contents. The pinched-relation fall rule (physical_placement.py:29-34) is the nearest analogue (held shut, falls when opened) but applies to an item pinched between an authored closure's moving face and frame, not to a sack's seam.
Also: a seam "held shut by a farmer's fingers" is not representable; the needle/thread would be an object or carried good only if hand-placed.
Sure: 85%. Not checked: whether a placed sack would be a "broken" object visible to the ruling's target list (objects.here per_place cap) in an aid stop; the NPC (farmer) lifting an object is not a code path I found.

## T03 undo cloak clasp. Verdict: No. Same as writer.
Searched: grep for cloak, clasp, snag, caught, entangle, hedge in engine/, scenes/, data/rules, data/world.
- Person changes: engine/act.py:603-604 `elif t.kind == "person" and not t.code.startswith("s") and ch.becomes not in A["outside_situation"]: why = "one outside a situation is moved only in what they believe and how they feel"`; data/rules/act.yaml `outside_situation: [believes, doubts, warmer, colder, afraid, angry, grateful]` (act.yaml ~125). A wanderer at an aid stop is outside a situation, so no garment, restraint or position change can land on her.
- Equipment (engine/equipment.py) is the player's/hire's own gear; no NPC garment record found.
- engine/worn.py is a prose "worn words" watch (unrelated).
- Hit words only in lists (banter nouns, doings flavour "cleaning mud off a cloak", combat `distract` "throwing sand or a cloak").
- scenes/camp_actions.py:47 `hedge` is only a cover word.
- Road aid: helped flag only.
Sure: 90%. Not checked: engine/custody_* (scenes/custody_give/return/address.py) in detail beyond names; they concern handing items between characters, and no snag/worn relation was visible in grep.

## T04 knock at dawn. Verdict: No. Same as writer.
Searched wake, knock, dawn, alarm, early start. Findings:
- Sleep loop: scenes/world.py on_wait (:6729), steps of 60 minutes `step = min(60, minutes - waited); self.advance(...); hit = self.waiting_hazard(self.acting, step, camped, plain); ... break` (about :6792-6798). Only waiting_hazard (hostile encounter) interrupts. No read of any obligation or owed call. wait_length (:6910) reads the player's words only.
- engine/clock.py:8 WAKE_HOUR = 8 is the wake-hour for day boundaries; "dawn" is a period name (:18); scenes/compound_routing.py:29 `wait_until` literal includes "dawn" as the player's own target.
- Obligations are a closed set of families (data/rules/obligations.yaml: agreement_offer, agreement, shop_quote, work, request, contract, commitment, bribe, errand). obligations.open_ (engine/obligations.py:32) could store any family and terms, and lapse(ws) (:124-157) is called each line (scenes/world.py:3914), but it only closes: "bribe" `if ws.minutes >= terms["until"]: close(... "term_kept")` (:129-132), errand, work. Nothing fires an event or interrupts a wait.
- Lodging agreements (scenes/lodging_agreement.py, scenes/agreement_reader.py) are work-for-room terms with `terms.schema == 1` and a fixed objective/reward shape (:183); no wake term.
- engine/canon.py commitments belong to hires; engine/routines.py is NPC schedule (innkeeper on duty), a reader of whether the keeper is there, not an owed call.
- invitations.knock (engine/invitations.py:123) is the player knocking on a host's door for a spell.
Sure: 85%. Not checked: tools/ for any sleep-alarm sim, and engine/canon.py promises in detail.

## T05 haul rope ladder. Verdict: Partly. Same as writer, but the reader and a writer are both bigger than the writer's note.
Reader (confirmed): engine/battlefield.py:52-60 `adjacent` skips edges tagged "blocked"; `steps` (:72-80) and `connected` read it; `crossing` (:62-70) prices climb edges. Camp's climb edge is data/rules/battlefields.yaml:266-273 `edges: [... [tents, platform, climb] ...]`. Persisted: Combat.battlefield is a model field (engine/combat.py:397) and services/fight.py:402-405 row() does `fight.model_dump(mode="json")`, so edge tags survive save and reopen.
Writer for a blocked edge exists, not named by the writer: engine/spellcraft.py:884-898 `_seal(combat, att, zone, until)`:
```
e = bf.edge(zone, z)
if e is not None and "blocked" not in e.tags:
    e.tags = list(e.tags) + ["blocked"]
...
E.put_ground(combat, zone, "sealed", {"until": until, "edge": s}, key=f"{s[0]}>{s[1]}")
```
with expiry at spellcraft.py:~935-946 (`if d["until"] < combat.round` removes the tag). It is a spell's wall for N rounds. It seals the edges toward the caster, not a chosen edge, and has no object (ladder), no "pull up", no attached-at-top state.
Player-line route for the haul: combat improv only maps to eight fixed effects (data/rules/combat.yaml:~95-125: read_opening, break_engagement, gain_position, create_cover, distract, force_move, disable, damage); engine/combat_improv.py:126-137 gain_position moves the actor, none writes an edge. grep of "ladder|haul|hoist" over engine/battlefield*, combat*, services/fight.py, declaration_effect*, active_effects found only combat.py:2634 "hauled closer" (a hook pull of a foe). declaration_effect.py and declaration_effects.yaml are about decoration and tamper evidence for the folio, nothing on routes.
So: reader and persistence yes; a writer exists only for a spell wall; no rule turns "pull the ladder up" into an edge change. Partly (rule owns a blocked way across save, not this action).
Sure: 85%. Not checked: whether ways.py or movement abilities (engine/ways.py, engine/movement.py) would let Nell cross a blocked edge by another route (e.g. a movement ability); not read.
