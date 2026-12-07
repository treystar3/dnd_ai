# Combat positions, routes and contact

[Implementation plan](../49_top_200_starting_gifts.md) · [All 200 by rank](index.md)

**Prerequisites.** Existing zones, engagement, cover, crossings and which participant is moving.

**First delivery.** Start with a specific guard, the person under protection and a traversable route. Add a positional relation when two valid moves inside one zone have different outcomes. Publish crossings once so hazards and reactions resolve consistently.

<a id="pick-084"></a>

## 84. Stay Where I Was

Fighter · Echo Knight · Starting class perk

Once per fight, when you move, you can leave a double standing where you were. Until your next turn, you can make a melee attack or catch an object as if you were still standing there.

**Registration.** `set-fighter-echo-knight.03` · families warrior, mage · tags double, movement.

**Shared system.** Shadowmark records the old zone and row. Familiar’s Eyes already checks spell reach from a proxy, and the usual melee rules determine legal targets. Leave a short-lived echo when movement starts, use its old position as an optional origin for a melee attack, and support an actual object catch and custody from there without returning or granting another action.

**Acceptance test.** Move out of melee, then attack a guard reachable only from the echo. In a separate fight catch a thrown key at the previous position, transfer it exactly once and expire the echo by the next turn.

**Related work.** Companions, doubles and independent bodies.

[engine/movement.py:200](../../../engine/movement.py#L200) · [engine/combat_perks.py:1000](../../../engine/combat_perks.py#L1000) · [engine/battlefield.py:271](../../../engine/battlefield.py#L271) · [engine/objects.py:155](../../../engine/objects.py#L155)

<a id="pick-095"></a>

## 95. Running Shot

Rogue · Scout · Starting class perk

On a turn when you move and make a ranged attack, you can fire from anywhere along your path and finish the move afterward. Your shot uses the cover and sight lines of the place you fired from.

**Registration.** `set-rogue-scout.01` · families rogue, ranger · tags ranged, movement, cover.

**Shared system.** Weapon access, cover and hit modifiers use the attacker's current battlefield zone. Movement can move a fighter between zones. Support committing a legal route, pausing at a chosen point, firing there and resuming the unspent move. Track hazards, engagement changes and the one attack through interruption or save.

**Acceptance test.** Move from cover through a clear firing position to cover again. Roll the shot from the middle position and apply hazards encountered on the final leg.

**Related work.** World geometry, traversal and physical objects.

[engine/battlefield.py:271](../../../engine/battlefield.py#L271) · [engine/battlefield.py:300](../../../engine/battlefield.py#L300) · [engine/battlefield.py:490](../../../engine/battlefield.py#L490) · [engine/combat.py:3074](../../../engine/combat.py#L3074)

<a id="pick-102"></a>

## 102. Embrace of Iron

Barbarian · Path of the Battlerager · Starting class perk

You can stud armor you wear with ordinary nails or spikes. While you wear it, a creature you grapple takes a wound each round. Once during that grapple, you can pin its weapon against the spikes. The weapon comes free when the grapple ends.

**Registration.** `set-barbarian-path-of-the-battlerager.01` · families berserker, warrior · tags grapple, spikes.

**Shared system.** Pin inflicts grappled. Disarm currently applies weakened. Equipment can identify which armor is worn. Turn actual nails or spikes into a persistent armor modification. Track the specific grapple and its owner, tick the wound once per round, and suppress the pinned weapon until that grapple ends.

**Acceptance test.** Grapple two armed enemies in succession. Only the enemy currently held bleeds, each weapon can be pinned once per grapple, and doffing the spiked armor ends the benefit.

[data/rules/martial.yaml:52](../../../data/rules/martial.yaml#L52) · [data/rules/martial.yaml:56](../../../data/rules/martial.yaml#L56) · [engine/equipment.py:43](../../../engine/equipment.py#L43) · [engine/combat.py:2532](../../../engine/combat.py#L2532)

<a id="pick-111"></a>

## 111. At the End of the String

Fighter · Arcane Archer · Active ability · Cooldown of 1 game day

Fire an arrow into a surface you can see. For the next minute, as long as the arrow stays there, you can trade places with it. Your equipment goes with you.

**Registration.** `set-fighter-arcane-archer.09` · families warrior, ranger, mage · tags bow, teleportation.

**Shared system.** A shadow mark can save a battlefield position to return to. World objects have independent identity and can be taken or destroyed. Anchor an embedded arrow to a visible, reachable landing surface in either scene type. Set a one-minute timer, invalidate removal and atomically exchange the equipped actor with the arrow at its two positions.

**Acceptance test.** Fire into a ledge, move away, then swap: the archer and carried pack arrive on the ledge and the arrow appears at their old position. Removing it early prevents the swap.

**Related work.** Objects, equipment and custody · World geometry, traversal and physical objects.

[engine/movement.py:268](../../../engine/movement.py#L268) · [engine/objects.py:84](../../../engine/objects.py#L84) · [engine/objects.py:155](../../../engine/objects.py#L155) · [scenes/world.py:825](../../../scenes/world.py#L825)

<a id="pick-116"></a>

## 116. Keep the High Seat

Barbarian · Path of the Battlerager · Starting class perk

When you grapple a creature larger than you, hook your legs around it or catch a knee behind a ridge on its body. You ride wherever it goes with one hand free. It can throw you off by winning a Strength contest.

**Registration.** `set-barbarian-path-of-the-battlerager.09` · families berserker, warrior · tags grapple, mounting.

**Shared system.** Grapple status tracks a source, fighter size exists, and normal control and movement already change positions. Track a rider attached to a particular larger creature. Follow all its voluntary and forced movement, preserve a hand free and supply a Strength-based dislodge contest plus safe detach when either falls.

**Acceptance test.** Hook onto an ogre, move with it when it is shoved, attack with the free hand, then separate only when it wins the Strength contest or the hold ends.

[engine/combat.py:2532](../../../engine/combat.py#L2532) · [engine/combat.py:104](../../../engine/combat.py#L104) · [engine/battlefield.py:490](../../../engine/battlefield.py#L490) · [engine/combat.py:2261](../../../engine/combat.py#L2261)

<a id="pick-119"></a>

## 119. Lead the Dance

Warlock · Archfey Patron · Active ability · Once per fight

Catch the eye of a foe within ten paces. If they fail a Resolve check, they must follow your next move step for step, even onto dangerous ground. Back away and they advance toward you. Step sideways and they move in the same direction you did.

**Registration.** `set-warlock-archfey-patron.01` · families warlock, bard · tags movement, compulsion, fey.

**Shared system.** A Resolve check can resist control. Fighter movement can enter zones, and crossing or standing on hazardous ground can trigger effects. Bind the two actors for the caster's next move after eye contact and resistance. Translate each legal step into the foe's mirrored step and process crossings, obstruction and hazardous terrain normally.

**Decision before shipping.** The reading draft uses the same direction across the ground for both creatures, including a sidestep. I recommend that interpretation because backing away then draws the foe toward the caster, as the original specifies. Confirm it against blocked terrain.

**Acceptance test.** Back away from the linked foe across a boundary. It advances onto burning ground and takes the ordinary hazard effect. A resisting foe stays put.

**Related work.** World geometry, traversal and physical objects.

[engine/combat.py:2277](../../../engine/combat.py#L2277) · [engine/battlefield.py:490](../../../engine/battlefield.py#L490) · [engine/spellcraft.py:1013](../../../engine/spellcraft.py#L1013) · [engine/spellcraft.py:961](../../../engine/spellcraft.py#L961)

<a id="pick-127"></a>

## 127. Trade Your Shadows

Barbarian · Path of Wild Magic · Active ability · Cooldown of 1 game day

When your shadow touches that of a creature you can see, you can trade places with them. An unwilling creature can resist with Resolve. Whatever each of you was holding goes with you.

**Registration.** `set-barbarian-path-of-wild-magic.03` · families berserker, mage · tags shadow, swap.

**New world rules.** Soul Swap exchanges positions and engagements with the caster's summon. Resolve is a real control resistance, and battlefield positions use zones. Generalize the swap to any eligible visible creature, including one that resists. Contact between actual cast shadows needs a light/direction and relative-position rule in both fight and field scenes.

**Acceptance test.** Two enemies occupy the same zone: only the one whose shadow touches the caster's is eligible. Swap their positions without swapping the objects each holds.

[engine/movement.py:228](../../../engine/movement.py#L228) · [engine/combat.py:2277](../../../engine/combat.py#L2277) · [engine/battlefield.py:27](../../../engine/battlefield.py#L27) · [engine/clock.py:51](../../../engine/clock.py#L51)

<a id="pick-138"></a>

## 138. Saddle Rescue

Fighter · Cavalier · Starting class perk

Steer your mount with your legs as you lean out of the saddle. Once per pass, you can scoop a willing or unconscious person off the ground and carry them across your saddle.

**Registration.** `set-fighter-cavalier.02` · families warrior, guardian · tags mount, rescue.

**Shared system.** A mount is owned and selected by character, with travel benefits. Fighter movement and position are simulated separately. Represent a mounted pass, a real eligible passenger, a shared mount location and pickup while moving. Scope one pickup to the pass and persist both bodies through travel, dismount and unconsciousness.

**Acceptance test.** Ride past two fallen companions, scoop up one and continue out of reach. The rescued companion goes with the mount and the other remains on the ground.

**Related work.** Companions, doubles and independent bodies · World geometry, traversal and physical objects.

[engine/mounts.py:54](../../../engine/mounts.py#L54) · [data/rules/mounts.yaml:7](../../../data/rules/mounts.yaml#L7) · [engine/battlefield.py:490](../../../engine/battlefield.py#L490) · [engine/party.py:188](../../../engine/party.py#L188)
