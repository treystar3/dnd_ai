# World geometry, traversal and physical objects

[Implementation plan](../49_top_200_starting_gifts.md) · [All 200 by rank](index.md)

**Prerequisites.** Stable world features, edges and material state. Exact trajectories additionally need distance, heights and endpoints.

**First delivery.** Pick one real route or machine and measure only what the first gift needs. Exercise the same rule on a second route or object. Give the party a way to encounter, manipulate and leave the changed place before offering that card.

<a id="pick-159"></a>

## 159. Growing Pains

Sorcerer · Wild Magic Sorcery · Active ability · Cooldown of 1 game day

Touch a willing creature. Shrink it small enough to ride in a pocket, or make it twice as tall and able to carry twice as much. The change lasts ten minutes, and the creature can switch to the other size once during that time.

**Registration.** `set-sorcerer-wild-magic-sorcery.08` · families mage · tags size, strength, transformation.

**New world rules.** Enlarge raises combat maneuver size by one step. Ordinary objects also have carry restrictions. Represent a willing target's pocket-size traversal and transport, or doubled height and carrying strength, in combat and exploration. Persist one switch and the original ten-minute expiry.

**Acceptance test.** Shrink an ally into a pocket, carry them elsewhere, then switch. The ally grows at the new location and the original effect timer continues.

[engine/martial.py:57](../../../engine/martial.py#L57) · [engine/body.py:49](../../../engine/body.py#L49) · [engine/objects.py:155](../../../engine/objects.py#L155)

<a id="pick-160"></a>

## 160. Thorn Hedge

Warlock · Archfey Patron · Active ability · Cooldown of 1 game day

Grow a thorn hedge ten paces long and tall enough to hide a rider. For ten minutes you can open a gap anywhere along it. Move the gap and the old one grows shut. A blade can cut another way through.

**Registration.** `set-warlock-archfey-patron.09` · families warlock, bard · tags plants, terrain, cover.

**New world rules.** Earthen Barricade adds climbable edges and Seal the Way temporarily blocks real crossings. A free ten-pace hedge with cover, a relocatable opening and independently cut passages needs identifiable segments on the ground and world navigation around them.

**Decision before shipping.** Decide what happens to the hedge when control of the gap ends. I recommend that the whole hedge wither after ten minutes. The original sets a duration only for moving the gap.

**Acceptance test.** Cut one gap and shift the magical gap twice. Only the old magical gap reseals. The cut passage remains usable.

**Related work.** Combat positions, routes and contact.

[engine/spellcraft.py:845](../../../engine/spellcraft.py#L845) · [engine/spellcraft.py:882](../../../engine/spellcraft.py#L882) · [engine/battlefield.py:36](../../../engine/battlefield.py#L36)

<a id="pick-162"></a>

## 162. Ashen Body

Warlock · Undead Patron · Active ability · Cooldown of 1 game day

Your body crumbles to ash for a minute. The wind can carry you, or a companion can gather you up. When the minute ends, your body takes shape wherever the largest share of the ash lies.

**Registration.** `set-warlock-undead-patron.04` · families warlock, necromancer · tags ash, transformation, travel.

**New world rules.** The shadow movement form stores a fighter's return point. Portable objects and broad weather states persist. Represent divided ash, its quantities and carriers, wind transport, and the largest pile's real location at reformation. Specify how equally large piles are resolved.

**Acceptance test.** Split the ash 60/40, move both parts and save. Exactly one caster reforms at the larger pile.

**Related work.** Objects, equipment and custody.

[engine/movement.py:200](../../../engine/movement.py#L200) · [engine/objects.py:155](../../../engine/objects.py#L155) · [engine/weather.py:32](../../../engine/weather.py#L32)

<a id="pick-184"></a>

## 184. Clockwork Delay

Artificer · Class-wide gifts · Active ability

Touch an unattended latch, lever or trigger. Choose when it will move, from one heartbeat to ten minutes from now. At that moment it moves once with the force of your hand. Only one device at a time can be waiting to go off.

**Registration.** `set-artificer-class-wide.07` · families artisan, mage · tags mechanism, delay.

**Shared system.** Locks, movable objects and feature state changes have persistent identities. The world clock supports minute deadlines. Create a saved one-shot actuator on a real latch, lever or trigger with a defined mechanical result. Fire once even offscreen. Enforce one armed device and define how a heartbeat works below clock resolution.

**Acceptance test.** Arm a latch for ten minutes, leave and reload. It moves once at the due time. An intervening jam is respected.

**Related work.** Objects, equipment and custody.

[engine/locks.py:22](../../../engine/locks.py#L22) · [engine/features.py:102](../../../engine/features.py#L102) · [engine/objects.py:176](../../../engine/objects.py#L176) · [engine/clock.py:30](../../../engine/clock.py#L30)

<a id="pick-185"></a>

## 185. A Tame Fire

Druid · Circle of Wildfire · Active ability · Cooldown of 1 game day

Send a low fire across a patch of ground up to ten paces wide. Choose which ordinary fuel it burns, such as webs, thorns or fallen timber. Within a minute the fuel you chose is ash. The fire leaves people and anything you choose to spare unharmed.

**Registration.** `set-druid-circle-of-wildfire.06` · families druid, summoner · tags fire, terrain.

**Shared system.** World objects can carry flammable tags and change state. Battlefield burning ground affects occupants by different rules. Select a represented patch and ordinary fuel type, then burn only matching material and update any obstruction it supported. Add fuel classification and standing vegetation where needed, and leave occupants unharmed.

**Acceptance test.** Burn the web across a passage while the tree, rope and traveler in the same patch remain intact. The path becomes traversable when the web is gone.

[data/rules/objects.yaml:12](../../../data/rules/objects.yaml#L12) · [engine/objects.py:176](../../../engine/objects.py#L176) · [engine/features.py:102](../../../engine/features.py#L102) · [engine/spellcraft.py:961](../../../engine/spellcraft.py#L961)

<a id="pick-186"></a>

## 186. Take the Helm

Warcraft Rogue · Outlaw · Active ability

Take the controls of a moving vehicle, even one you've never driven. As long as the controls are ordinary, you can steer and set the speed for a minute. You can make one hard turn or sudden stop without throwing anyone from their seat.

**Registration.** `set-warcraft-rogue-outlaw.05` · families rogue, warrior · tags vehicle, steering, passengers.

**New world rules.** Routes have lengths and progress. Mounts have speed, and carts and wagons can appear as world objects. Moving vehicles need controls, speed, heading, passengers and turn or braking consequences. Training immunity only has meaning once unfamiliar controls and hard maneuvers affect play.

**Acceptance test.** Take control of a moving wagon and brake hard twice. Only the first maneuver protects seated passengers, and movement updates the wagon's location.

[engine/roads.py:132](../../../engine/roads.py#L132) · [engine/mounts.py:65](../../../engine/mounts.py#L65) · [data/rules/objects.yaml:8](../../../data/rules/objects.yaml#L8)

<a id="pick-191"></a>

## 191. Flying Catch

Sorcerer · Storm Sorcery · Starting class perk

Once per round, call a gust to catch someone falling or being hurled away. You can catch yourself or a willing creature up to ten paces from you. From there the gust can carry its passenger up to ten more paces to land safely on open ground you can see.

**Registration.** `set-sorcerer-storm-sorcery.07` · families mage · tags wind, rescue, fall.

**New world rules.** Forced displacement exists in combat. A fall-damage calculator exists, but the live body reader returns no feat in ordinary play. Introduce a pre-fall or pre-hurl event, consent and available open landing positions in sight. Check both ten-pace limits and cancel the original harm or displacement exactly once per round.

**Acceptance test.** Catch an ally hurled off a ledge, choose a valid landing and apply no fall damage. A second hurled ally that round receives no catch.

**Related work.** Timing, reactions and interrupted actions · Combat positions, routes and contact.

[engine/body.py:49](../../../engine/body.py#L49) · [engine/body.py:103](../../../engine/body.py#L103) · [engine/martial.py:86](../../../engine/martial.py#L86) · [engine/battlefield.py:42](../../../engine/battlefield.py#L42)

<a id="pick-193"></a>

## 193. Broadside Wind

Barbarian · Path of the Storm Herald · Active ability

On a raft, sled or anything else free to move beneath your feet, turn broadside to the wind and spread your arms like a sail. You can steer by turning your shoulders. The wind carries you for up to a minute, until you jump off or the wind dies. You can do this once per fight or crossing.

**Registration.** `set-barbarian-path-of-the-storm-herald.06` · families berserker, druid · tags wind, steering.

**New world rules.** Seeded weather changes over time. Named objects, mounts and road travel have location or movement support. Rafts, loose slabs and sleds need support relationships, movable passengers and steering relative to the wind. Define when a crossing begins and ends, distinct from one fight.

**Acceptance test.** Start on a raft with another passenger and steer. Both move with it until the wind dies or the caster jumps. Restarting on the same crossing cannot refresh the use.

**Related work.** Combat positions, routes and contact.

[engine/weather.py:32](../../../engine/weather.py#L32) · [engine/objects.py:84](../../../engine/objects.py#L84) · [engine/roads.py:132](../../../engine/roads.py#L132)
