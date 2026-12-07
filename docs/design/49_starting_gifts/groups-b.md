# Spells, turns and the physical world

[Build plan](../49_top_200_starting_gifts.md) · [All 200 assignments](assignments.md)

<a id="c117"></a>

## c117 · Spell sources, delivery and temporary powers

**What the player gains.** A Warlock can trade the unpaid damage on one particular curse for a teleport. A Sorcerer can pay for a spell now and let an ally cast it later.

Carry spell line, rank, cast identity, granting character, payer, acting caster, origin and target through existing spell and effect resolution. Usually several roles belong to the same actor. Existing curse rows identify the caster but omit the originating move ID, and a live row number alone can be reused. Select an exact live effect before transferring, duplicating or spending it. Keep ranked costs, wheel, forms, riders and each recipient’s own defenses. A shape describes delivery. Apply a change to a hit at the stage where that hit resolves. Add a shape or rider only when it supplies distinct targeting or resolution that another authored rule can exercise.

**First pair.** Walk the Curse casts normally, ticks once, then surrenders only its remaining ticks on legal arrival. Try an unrelated effect from the same caster, a second caster’s curse and a blocked teleport. For Lend Your Flame, the lender pays once, the recipient chooses the target, and the unused grant expires at rest. Then try Spellthread. One payment must resolve against two real defenses. Second Mind adds a release choice from c118. A stored spell on a hinge adds c116 custody and an observed trigger from c123. Define non-creature spell releases before offering the hinge card. [Ranks and forms](../../../engine/spells.py) · [Spellcraft](../../../engine/spellcraft.py) · [Effect rows](../../../engine/effects.py) · [Teleport](../../../engine/movement.py)

<a id="c118"></a>

## c118 · Interruptions and action order

**What the player gains.** A character can bank an action or take a turn ahead of an incoming blow. On returning to the fight, everyone still has the correct turn, resources and movement.

A player may need to choose when an action is declared, after its roll but before settlement, between route segments, or as a turn starts or ends. Start with the boundary needed for the first pair and add others when a second scenario needs them. A pending choice needs an action ID, unpaid/paid costs, already-rolled results, eligible responders, who has answered, remaining action or route, and the round cursor. Today the fight service runs the rest of the round in a call, and the acted set lives on the call stack. Store a continuation before asking for a human answer. NPC decisions and deterministic previews use the same legality check. Flush settled facts to the existing event system afterward. Revalidate the interrupted act if the board changes.

**First pair.** For Change the Order, pull an ally forward, then test both a still-legal and an impossible original attack. For Bank a Beat, spend a banked action between two movement segments. Compare uninterrupted play, save/reload pending an answer, duplicate answer, and two eligible responders. Damage, payment, RNG, upkeep and end-of-turn effects agree in all four cases. Then reuse the pending-outcome mechanism for Plan B’s world check before spending a failure consequence. [Round service](../../../services/fight.py) · [Round order and previews](../../../engine/combat.py) · [Check outcomes](../../../scenes/check_actions.py) · [Operation records](../../../engine/operation.py) · [Committed events](../../../engine/domain_events.py)

<a id="c119"></a>

## c119 · World terrain, mechanisms and physics

**What the player gains.** A character can fix an object under a gate, send a companion over a real temporary bridge, or steer to a ledge that is physically reachable.

Settlements and roads, navigable local features, and tactical zones describe movement at different scales. Use shared endpoint and crossing queries where they ask the same question. Enrich a location with material, local measurements, clearance, support, paired endpoints or a mechanical connection only when play needs that fact. Reuse body limits and real place features. The live free-text body reader supplies no measured feat on its own. A typed ability can read an authored measurement or register an adjudicated, persistent feature. Doors, footholds, plant growth, temporary passages and moving parts must be used by ordinary travel and interactions as well as gifts. A blocker, release or expiry should update the affected route and its occupants predictably.

**First pair.** Fix a support under a load, release it and verify only the supported load moves. Then connect a lever and a gate, delay pulling it, reload and see the same gate open exactly once. Prove distance-sensitive gifts on two distinct ledges in one zone. For The Forgotten Road, record where a ruin’s former route led so the gift can recover the correct crossing. Agree collision, falling, intermediate travel and expiry outcomes before shipping the affected definitions. [Place features](../../../engine/features.py) · [World objects](../../../engine/objects.py) · [Body limits](../../../engine/body.py) · [Roads](../../../engine/roads.py) · [Battlefield](../../../engine/battlefield.py)

<a id="c120"></a>

## c120 · Companions, doubles and bodily forms

**What the player gains.** An independently located creature or double can carry out a real command, bring back what it found, or lend its position to its owner. A changed body can affect which actions and routes are available.

Extend existing companions, summons, mounts and body capabilities. Separate the owning character’s identity, the active body, who pays for a command, whose senses supply information, and what can be carried. Define deployment, control range, action budget, cargo or passenger, duration, dismissal and return. A double that shares one action with two other bodies needs one shared budget. A drawing that scouts needs its own sensory viewpoint in c121 and a valid route in c119. Use ordinary custody for anything it picks up. Save the minimum live state and settle cargo and occupants when the form ends.

**First pair.** Compare an action-commanded Flying Sword with three Wild Imps sharing a command. Verify that neither gets an extra autonomous attack. Then use a returning blink dog to pick up a named passenger and check that a nearer ally stays where they were. Test refusal, expiry in transit and reload with both a willing passenger and an unconscious one. For transformations, compare the same narrow opening before and after changing size. [Summons](../../../engine/summons.py) · [Mounts](../../../engine/mounts.py) · [Body capabilities](../../../engine/body.py) · [Fight service](../../../services/fight.py)
