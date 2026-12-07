# Companions, doubles and independent bodies

[Implementation plan](../49_top_200_starting_gifts.md) · [All 200 by rank](index.md)

**Prerequisites.** Persistent actors, a place or zone, ownership, legal command targets and a view from the acting body.

**First delivery.** Give one companion a concrete task in an ordinary location. Then prove a second actor can follow, observe or carry a real object. Define what the owner spends, when the proxy ends, and who keeps what it carried.

<a id="pick-008"></a>

## 8. Living Illustration

Wizard · Order of Scribes · Active ability · Cooldown of 1 game day

Draw a creature no larger than a cat. It climbs off the page and can scout for you, carry something small or follow someone. Ten minutes later it returns to the page and draws what it saw.

**Registration.** `set-wizard-order-of-scribes.02` · families mage, artisan · tags summon, scouting, drawing.

**Shared system.** Scouting can obtain real facts about a dungeon chamber or local roster. The object store tracks who carries a particular thing. Give the drawing a temporary position, a followed target and a small cargo slot. Record what it actually observes in its own location and return that record and any cargo to its owner on expiry.

**Acceptance test.** Send the drawing after a traveller carrying a parcel. Its final sketch contains only places it reached and people present there. The drawing expires once and the parcel has one location.

**Related work.** Objects, equipment and custody · Combat positions, routes and contact · Perception, evidence and world history.

[scenes/field_actions.py:83](../../../scenes/field_actions.py#L83) · [engine/objects.py:136](../../../engine/objects.py#L136) · [engine/truth.py:163](../../../engine/truth.py#L163)

<a id="pick-033"></a>

## 33. Empty Suit

Artificer · Armorer · Active ability

Slip out of a coat or suit of armor. While you keep your feet planted, you can send it walking up to twenty paces away. Work your hands and shoulders to make it grip, lift, or push with your strength.

**Registration.** `set-artificer-armorer.01` · families artisan, guardian · tags construct, manipulation.

**Shared system.** Armor can be unequipped. Physical feats use the acting body’s strength, and movable world objects have stable identities. Provide a controllable suit linked to the actual armor, with its own position and reachable objects. Use the wearer’s strength, enforce the twenty-pace tether and end control when the wearer moves.

**Acceptance test.** Leave the suit by a lever, operate it at nineteen paces, then step away. The suit stops responding and the caster never receives its armor benefit while outside it.

**Related work.** Objects, equipment and custody · Combat positions, routes and contact.

[engine/equipment.py:61](../../../engine/equipment.py#L61) · [engine/body.py:87](../../../engine/body.py#L87) · [engine/objects.py:84](../../../engine/objects.py#L84)

<a id="pick-035"></a>

## 35. The Other Door

Fighter · Echo Knight · Active ability · Cooldown of 1 game day

At a fork in the path, send a double of yourself down the other way. You can see through its eyes for one minute. At any point in that minute you can trade places with it. When you do, the double disappears.

**Registration.** `set-fighter-echo-knight.01` · families warrior, mage · tags double, exploration, swap.

**Shared system.** A scout reads actual chamber contents, and Shadowmark already saves a combat position to return to. Give the double its own world position and limited view down a chosen branch. A single swap relocates the caster there without replaying the journey; expiry removes the double even across a scene change.

**Acceptance test.** Scout the left fork while standing at the right. The double sees the actual left branch, a swap moves the caster there once, and an unused double expires after a minute.

**Related work.** Combat positions, routes and contact · Spell ownership, linked effects and granted capabilities · Perception, evidence and world history.

[scenes/field_actions.py:89](../../../scenes/field_actions.py#L89) · [engine/movement.py:200](../../../engine/movement.py#L200) · [engine/exits.py:131](../../../engine/exits.py#L131)

<a id="pick-041"></a>

## 41. The Borrowed Minute

Cleric · Death Domain · Active ability · Cooldown of 1 game day

Ask a creature that has recently died for one more minute. If it agrees, it can sit up, speak in its own voice and use its hands. When the minute is up, it falls still.

**Registration.** `set-cleric-death-domain.02` · families necromancer, paladin · tags corpse, speech.

**Shared system.** Speak Corpse selects a fresh local body and returns a few stored facts. Entity lifecycles already distinguish living, fallen and dead actors. Keep the dead individual’s identity, knowledge and willingness. Temporarily enable its speech and hand actions for one minute without reviving it or awarding an extra kill, then return it to the same corpse state.

**Decision before shipping.** The proposed cutoff is less than 24 hours since death, matching the existing fresh-body threshold for Speak Corpse. That spell can question older remains. The owner still needs to set the cutoff for this gift.

**Acceptance test.** A willing dead locksmith opens a familiar latch and speaks in their own voice, then falls still. A refusing body stays dead and cannot operate the latch.

**Related work.** Public identity, agreements and social choices.

[scenes/field_actions.py:507](../../../scenes/field_actions.py#L507) · [scenes/field_actions.py:522](../../../scenes/field_actions.py#L522) · [engine/entities.py:187](../../../engine/entities.py#L187)

<a id="pick-074"></a>

## 74. What My Mother Knew

Barbarian · Path of the Ancestral Guardian · Active ability · Cooldown of 1 game day

Borrow a trade from an ancestor who has died. For ten minutes, you have a practiced worker's knowledge and your hands know the work. You recognize the trade's signs and understand the words its workers use.

**Registration.** `set-barbarian-path-of-the-ancestral-guardian.05` · families berserker, guardian · tags ancestor, skill.

**New world rules.** Crafting has a concrete effective skill and the world recognizes named trades. Work offers commit specific jobs. Represent an ancestor’s actual trade, practiced tasks, knowledge and signs sufficiently for the engine to distinguish good work and true terminology. A ten-minute bonus to existing crafting alone omits most of the card.

**Acceptance test.** Borrow a cooper ancestor’s trade. Interpret a cooper’s mark and perform a relevant practiced task for ten minutes; a smith’s mark or a task after expiry gains nothing.

**Related work.** Spell ownership, linked effects and granted capabilities · Perception, evidence and world history.

[engine/truth.py:32](../../../engine/truth.py#L32) · [engine/crafting.py:44](../../../engine/crafting.py#L44) · [scenes/work_actions.py:136](../../../scenes/work_actions.py#L136)

<a id="pick-082"></a>

## 82. The Wolf Goes Wide

Ranger · Beast Master · Active ability

A wolf hunts beside you and follows your hand signals. Spend your action to send it around a foe and drive them toward you or an ally waiting in their path. As the foe passes, one of you can strike.

**Registration.** `set-ranger-beast-master.04` · families ranger, leader · tags beast, flank, ally.

**Shared system.** The engine can bind an actual beast companion, issue combat orders, and shove a foe in combat. Grant a persistent wolf, or explicitly assign the existing wolf slot, and add a player-action command that routes it around the foe. Resolve the forced passage and allow exactly one eligible waiting attacker, Ranger or ally, to strike as the target passes.

**Decision before shipping.** Decide whether the waiting ally needs to have readied an attack. I recommend letting one ally already in the foe’s path make the strike when the wolf drives it past.

**Acceptance test.** Signal the wolf to drive a bandit past a waiting ally. If the wolf has a legal route that ally can strike once; a boxed-in wolf cannot create the opening or cause a distant ally to strike.

**Related work.** Combat positions, routes and contact.

[engine/taming.py:69](../../../engine/taming.py#L69) · [engine/combat.py:3748](../../../engine/combat.py#L3748) · [engine/martial.py:121](../../../engine/martial.py#L121) · [engine/battlefield.py:271](../../../engine/battlefield.py#L271)

<a id="pick-086"></a>

## 86. Ridgeback

Ranger · Drakewarden · Active ability

A lesser drake trained to climb travels with you. It can dig its claws into an ordinary wall and carry one rider up or down at walking pace. It can cling there while its rider works with both hands. Its claws slip on smooth glass and metal.

**Registration.** `set-ranger-drakewarden.09` · families ranger, guardian · tags drake, climbing, mount.

**Shared system.** The codex has a lesser drake and a character can own and ride a mount. Current mount records chiefly affect travel speed and fatigue. Give that individual climbing and rider support. Record a climbable route, wall material, mounted position and ability to stop halfway with both hands available.

**Acceptance test.** Stop on masonry halfway up, operate a latch with both hands, then descend. Smooth glass supplies no route.

**Related work.** Combat positions, routes and contact · World geometry, traversal and physical objects.

[data/world/bestiary.yaml:1546](../../../data/world/bestiary.yaml#L1546) · [engine/mounts.py:54](../../../engine/mounts.py#L54) · [scenes/field_actions.py:940](../../../scenes/field_actions.py#L940) · [data/rules/objects.yaml:16](../../../data/rules/objects.yaml#L16) · [engine/battlefield.py:72](../../../engine/battlefield.py#L72)

<a id="pick-104"></a>

## 104. A Raven Remembers

Ranger · Beast Master · Active ability

A raven travels with you. Show it up to three faces to watch for. When it sees one, it comes back, imitates that person's voice or gesture, and leads you to where it saw them.

**Registration.** `set-ranger-beast-master.06` · families ranger, leader · tags beast, pursuit, recognition.

**Shared system.** Ravens exist in the codex. NPCs can have predictable visits, and a field scout reveals a nearby chamber or local threats. Give a persistent raven up to three known identities and an explicit area to watch. Ground each sighting in presence there, remember its place and time, and support return, recognizable report and leading the owner back.

**Acceptance test.** Show three faces. One visits the watched site and leaves. The raven reports that particular person's remembered gesture or voice and leads to the sighting site, even after reload.

**Related work.** Public identity, agreements and social choices · Perception, evidence and world history.

[data/world/bestiary.yaml:327](../../../data/world/bestiary.yaml#L327) · [engine/routines.py:89](../../../engine/routines.py#L89) · [scenes/field_actions.py:79](../../../scenes/field_actions.py#L79)
