# World geometry, traversal and physical objects

[Implementation plan](../49_top_200_starting_gifts.md) · [All 200 by rank](index.md)

**Prerequisites.** Stable world features, edges and material state. Exact trajectories additionally need distance, heights and endpoints.

**First delivery.** Pick one real route or machine and measure only what the first gift needs. Exercise the same rule on a second route or object. Give the party a way to encounter, manipulate and leave the changed place before offering that card.

<a id="pick-058"></a>

## 58. Glide on Ragged Wings

Warcraft Demon Hunter · Class-wide gifts · Starting class perk

Unfold spectral wings as you fall. For every pace you drop, you can glide up to one pace sideways. Choose where to land within that reach. You land on your feet.

**Registration.** `set-warcraft-demon-hunter-class-wide.02` · families berserker, warlock · tags falling, glide, landing.

**New world rules.** Drops already take a measured height and produce scaled landing damage. Battlefield edges already distinguish jumps. Add a constrained glide landing selector using the drop distance and a real endpoint; land upright without treating this as unrestricted flight. A landing beyond the horizontal allowance remains unreachable. Steering to any spot within the horizontal limit requires a measured drop, reachable landing locations and a landing event. The live body reader supplies none of these on its own.

**Decision before shipping.** The card guarantees an upright landing within glide range. I recommend that a controlled landing there prevent fall damage. That gives steering to a safe ledge a concrete payoff. Compare with an obstructed descent when deciding how much harm a failed landing causes.

**Acceptance test.** From a 20-foot drop select a real ledge 18 feet across and land on your feet. Do not grant a 24-foot crossing or an ascent from level ground.

**Related work.** Combat positions, routes and contact.

[engine/body.py:103](../../../engine/body.py#L103) · [data/rules/body.yaml:37](../../../data/rules/body.yaml#L37) · [engine/battlefield.py:20](../../../engine/battlefield.py#L20) · [tools/sim/body_feats_623_test.py:99](../../../tools/sim/body_feats_623_test.py#L99) · [engine/body.py:49](../../../engine/body.py#L49) · [engine/battlefield.py:36](../../../engine/battlefield.py#L36)

<a id="pick-068"></a>

## 68. Palmful of Weather

Warlock · Genie · Active ability

Catch wind, rain, fog or sunlight in your palm. Open your hand within an hour to fill one room with that weather for a minute. You can hold one kind of weather at a time.

**Registration.** `set-warlock-genie.06` · families warlock, mage · tags weather, storage, terrain.

**Shared system.** Outdoor weather is deterministic for seed and time. Timed combat ground effects can already modify a single area. Expose which weather is genuinely present, store one capture with a one-hour expiry, and introduce a one-minute local override for the recipient room. Its visibility or other declared effects must reach world and combat readers without changing the regional weather.

**Acceptance test.** Capture fog outdoors, release it in a clear room 50 minutes later and obscure just that room for a minute. Opening the hand in a second room supplies no fog.

[engine/weather.py:32](../../../engine/weather.py#L32) · [engine/clock.py:51](../../../engine/clock.py#L51) · [engine/effects.py:319](../../../engine/effects.py#L319) · [engine/spellcraft.py:913](../../../engine/spellcraft.py#L913)

<a id="pick-073"></a>

## 73. A Hunter's Leap

Warcraft Demon Hunter · Class-wide gifts · Active ability

Leap a second time while you're still in the air. You can change direction once, and the second leap can carry you as far as the first. Land before you leap again.

**Registration.** `set-warcraft-demon-hunter-class-wide.09` · families berserker, warlock · tags jump, airborne, movement.

**Shared system.** The body engine distinguishes upward jumps, gaps and measured landing distance; hard combat edges include jumps. Add a committed two-leg jump with a midair choice of direction, a second-leg limit equal to the first, and an airborne-use latch reset only by an actual landing. Avoid granting unrestricted flight. Track actual airborne movement and the first leg’s distance before offering the second leg. The live body reader does not measure that jump.

**Acceptance test.** Leap eight feet outward, turn in midair and leap eight more toward a reachable sill. A nine-foot second leg or a third bound before landing is refused.

[data/rules/body.yaml:20](../../../data/rules/body.yaml#L20) · [data/rules/body.yaml:28](../../../data/rules/body.yaml#L28) · [engine/body.py:123](../../../engine/body.py#L123) · [engine/battlefield.py:20](../../../engine/battlefield.py#L20) · [engine/body.py:49](../../../engine/body.py#L49) · [engine/battlefield.py:36](../../../engine/battlefield.py#L36)

<a id="pick-079"></a>

## 79. The Blue Margin

Artificer · Cartographer · Active ability

Sketch the shoreline on a sheet and set it on still water. The sheet unfolds into a boat for four. When you take it ashore, it folds back into a map of the route you sailed.

**Registration.** `set-artificer-cartographer.08` · families artisan, ranger · tags boat, navigation.

**New world rules.** World features can identify tide-restricted passages; existing travel records progress and legs along routes. A beached boat can appear among coastal scenery. Represent still water, launch and land points, legal navigable water routes and a four-person vessel with passengers. Record its actual path and construct the resulting map when the vessel returns ashore.

**Acceptance test.** Launch a sheet on still water, board four travelers, refuse a fifth, take a detour and land on another shore. The recovered sheet shows the detour rather than the shortest possible route.

[engine/features.py:126](../../../engine/features.py#L126) · [engine/roads.py:132](../../../engine/roads.py#L132) · [engine/roads.py:152](../../../engine/roads.py#L152) · [data/rules/reach.yaml:91](../../../data/rules/reach.yaml#L91)

<a id="pick-080"></a>

## 80. Over the Tables

Bard · College of Dance · Starting class perk

You can run across narrow furniture, rails and other footholds without slowing as long as you keep moving. The next foothold can be as much as waist height above or below the last.

**Registration.** `set-bard-college-of-dance.08` · families bard, monk · tags balance, traversal.

**Shared system.** Combat knows narrow/difficult terrain and hard crossings; physical feats can measure a person’s jumps. Mark a usable chain of furniture or footholds, bound the rise or drop per step to waist height, and grant ordinary movement cost while the dancer keeps moving. A generic narrow zone must not make every hard edge free. A marked chain must refer to furniture at different heights in the current place. Several abilities could reuse those traversal facts.

**Acceptance test.** Cross a bench and a rail while moving at full speed, then meet a shoulder-high break. The exemption ends at that break; standing on the bench grants no lasting movement buff.

**Related work.** Combat positions, routes and contact.

[engine/battlefield.py:19](../../../engine/battlefield.py#L19) · [engine/ways.py:30](../../../engine/ways.py#L30) · [data/rules/body.yaml:20](../../../data/rules/body.yaml#L20) · [engine/body.py:123](../../../engine/body.py#L123) · [engine/body.py:49](../../../engine/body.py#L49) · [engine/battlefield.py:27](../../../engine/battlefield.py#L27)

<a id="pick-098"></a>

## 98. Two Stones, One Weight

Fighter · Rune Knight · Active ability · Cooldown of 1 game day

Mark two stones you can lift with matching runes. For ten minutes, you can set either stone down to make it as heavy as a loaded wagon. The other becomes light as chalk. Lift the light stone and tap it twice to switch their weights. On the second tap, you're holding the heavy one. If you can't hold that weight, it drops.

**Registration.** `set-fighter-rune-knight.04` · families warrior, artisan · tags rune, weight.

**Shared system.** World objects have persistent identities, and their heavy tag prevents taking them. Current tags are derived from the object description. Link the two stones, override their effective weights in carrying and obstruction checks, and switch the pair atomically on the specified gestures. Restore both weights after ten minutes.

**Acceptance test.** Prop a door with the heavy stone, carry its twin away and tap twice. The door loses its prop, and only the newly light stone can be lifted normally.

**Related work.** Objects, equipment and custody · Combat positions, routes and contact.

[engine/objects.py:65](../../../engine/objects.py#L65) · [engine/objects.py:84](../../../engine/objects.py#L84) · [engine/objects.py:155](../../../engine/objects.py#L155) · [data/rules/objects.yaml:9](../../../data/rules/objects.yaml#L9)

<a id="pick-099"></a>

## 99. Seam of Light

Sorcerer · Spellfire Sorcery · Active ability

Press two ordinary objects together and run a finger along the join. A line of light binds them as firmly as the weaker material. Trace it again to part them. You can keep one seam at a time.

**Registration.** `set-sorcerer-spellfire-sorcery.04` · families mage · tags binding, objects, repair.

**New world rules.** Objects can be created, taken, dropped or broken. Ordinary objects have coarse tags such as heavy and flammable. Add attachments that affect lifting, moving and separating two actual objects. The weaker material must have an enforceable breaking threshold. Replace or release the owner's single seam without orphaning either object.

**Acceptance test.** Join a wooden bar to iron hardware. Moving the hardware moves the bar until the wood fails or the caster traces the seam again.

**Related work.** Objects, equipment and custody.

[engine/objects.py:84](../../../engine/objects.py#L84) · [engine/objects.py:176](../../../engine/objects.py#L176) · [data/rules/objects.yaml:7](../../../data/rules/objects.yaml#L7)

<a id="pick-103"></a>

## 103. The Door on the Left

Barbarian · Path of Wild Magic · Active ability

Touch two closed doors within ten paces of each other. Once every 24 hours, you can swap where they lead for one minute. Step through either door to reach the other’s destination. You can come back the same way.

**Registration.** `set-barbarian-path-of-wild-magic.07` · families berserker, mage · tags portal, doors.

**New world rules.** Places expose connections. Door-like objects can exist separately as world objects, and the routing engine follows stored travel links. Model each physical doorway with two directed endpoints and open/closed state. Overlay an expiring bidirectional swap for the exact two nearby doors, including passage by another actor and save/reload.

**Acceptance test.** Swap a pantry and a courtyard door. Enter through either side of both, then verify the normal four directions return at expiry.

**Related work.** Combat positions, routes and contact.

[world/loader.py:65](../../../world/loader.py#L65) · [engine/objects.py:84](../../../engine/objects.py#L84) · [scenes/exit_actions.py:138](../../../scenes/exit_actions.py#L138)
