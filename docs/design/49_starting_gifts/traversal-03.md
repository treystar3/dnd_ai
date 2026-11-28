# World geometry, traversal and physical objects

[Implementation plan](../49_top_200_starting_gifts.md) · [All 200 by rank](index.md)

**Prerequisites.** Stable world features, edges and material state. Exact trajectories additionally need distance, heights and endpoints.

**First delivery.** Pick one real route or machine and measure only what the first gift needs. Exercise the same rule on a second route or object. Give the party a way to encounter, manipulate and leave the changed place before offering that card.

<a id="pick-114"></a>

## 114. Gear Ratio

Sorcerer · Clockwork Sorcery · Active ability · Cooldown of 1 game day

Touch an ordinary wheel, crank or lever. For ten minutes, you can work it slowly with the strength of ten people, or drive it ten times as fast with the strength of one. You can switch between the two whenever you stop turning it. A lock or solid obstruction still holds.

**Registration.** `set-sorcerer-clockwork-sorcery.05` · families mage · tags mechanisms, strength, speed.

**New world rules.** A physical object such as a wheel can be tagged as fixed. Body rules include strength limits, although numeric feat reading is inactive in normal play. Represent a mechanism's input force, work rate, lock or obstruction and the state of what it drives. The two ratios and switching only at a stop must affect real completion times and loads.

**Acceptance test.** Lift a heavy unlocked gate slowly, open an unladen one quickly, and try the same lever against a locked gate. Only the first two move.

[data/rules/objects.yaml:9](../../../data/rules/objects.yaml#L9) · [engine/body.py:49](../../../engine/body.py#L49) · [engine/body.py:87](../../../engine/body.py#L87) · [engine/locks.py:44](../../../engine/locks.py#L44)

<a id="pick-120"></a>

## 120. Please Hold This

Wizard · Conjurer · Active ability

Summon a patient pair of hands for 10 minutes. They remain in place and can carry your weight, hold a lever down, or catch an object tossed to them.

**Registration.** `set-wizard-conjurer.08` · families mage, summoner · tags summon, objects, mechanism.

**Shared system.** Fixed objects and climbable supports have tags. The existing summoned laborer grants access to an item box. Create a ten-minute stationary support with load, location, catch and hold interactions. Both an object and an actor must recognize it, and a held mechanism must respond when the hands expire.

**Acceptance test.** Stand on the hands to reach a ledge; in another scene hold down a lever for ten minutes and verify it releases when the hands vanish.

**Related work.** Objects, equipment and custody · Companions, doubles and independent bodies.

[engine/objects.py:84](../../../engine/objects.py#L84) · [data/rules/objects.yaml:16](../../../data/rules/objects.yaml#L16) · [scenes/field_actions.py:606](../../../scenes/field_actions.py#L606) · [engine/act.py:987](../../../engine/act.py#L987)

<a id="pick-128"></a>

## 128. The Green Shaft

Fighter · Arcane Archer · Active ability · Cooldown of 1 game day

Fire an arrow into soil or timber. A vine grows along the path the arrow took and hangs there for an hour. It's strong enough to hold two travelers at a time as they climb.

**Registration.** `set-fighter-arcane-archer.04` · families warrior, ranger, mage · tags bow, climbing.

**New world rules.** A vine can be tagged climbable and a battlefield may already have climb edges. Ordinary combat targeting uses zones. Record the fired arrow's actual route and impact material. Turn that route into a climbable world connection that supports two travelers at once and expires after an hour.

**Acceptance test.** Shoot across a gap into a timber beam and climb the suspended route with a second traveler. A third must wait, and the route is gone an hour later.

[data/rules/objects.yaml:16](../../../data/rules/objects.yaml#L16) · [engine/battlefield.py:72](../../../engine/battlefield.py#L72) · [engine/battlefield.py:271](../../../engine/battlefield.py#L271) · [engine/objects.py:84](../../../engine/objects.py#L84)

<a id="pick-133"></a>

## 133. The Second Door

Warlock · Genie · Active ability

During a rest, choose a room you may freely enter. Until your next rest, you have one chance to open any unlocked door onto that room. It stays open just long enough for one creature to pass. At least 24 hours must pass between openings.

**Registration.** `set-warlock-genie.05` · families warlock, mage · tags portal, travel, preparation.

**Shared system.** Word of Recall relocates the actor to the last recorded town, and a rest has a normal scene entry. Locks and property have persistent records. Attune during a rest to an actual accessible room. Route the first creature crossing an unlocked doorway there, including a guest. Keep the next-rest attunement boundary and enforce a one-day cooldown for the once-between-rests charge.

**Acceptance test.** Attune to a friend's permitted room, then send one guest through a distant unlocked door. A second traveler stays outside, and a short second rest cannot recharge it.

**Related work.** Combat positions, routes and contact.

[scenes/world.py:5073](../../../scenes/world.py#L5073) · [engine/property.py:30](../../../engine/property.py#L30) · [engine/locks.py:44](../../../engine/locks.py#L44) · [scenes/field_actions.py:924](../../../scenes/field_actions.py#L924)

<a id="pick-147"></a>

## 147. Unfurl the Wings

Sorcerer · Draconic Sorcery · Active ability · Cooldown of 1 game day

Grow a pair of dragon wings for 1 minute. Fly as fast as you can run, carrying up to one willing companion. When the minute ends, you can glide to a landing.

**Registration.** `set-sorcerer-draconic-sorcery.02` · families mage · tags wings, flight, ally.

**New world rules.** Flight is an engine-recognized capability, and high ground and pace already influence combat movement. Model a one-minute aerial journey for the caster and a consenting passenger, using run speed and a valid gliding landing. Body feat reading currently returns no feat in play.

**Acceptance test.** Carry one ally across a gap. When time expires over it, both land together at a reachable point and cannot keep flying.

**Related work.** Combat positions, routes and contact.

[data/rules/capabilities.yaml:12](../../../data/rules/capabilities.yaml#L12) · [engine/body.py:49](../../../engine/body.py#L49) · [engine/ways.py:92](../../../engine/ways.py#L92) · [engine/battlefield.py:327](../../../engine/battlefield.py#L327)

<a id="pick-150"></a>

## 150. Pilgrim’s Steps

Sorcerer · Divine Soul · Active ability · Cooldown of 1 game day

Take up to ten steps on air or water. Each footprint hangs in place for 1 minute and will bear the weight of anyone who follows.

**Registration.** `set-sorcerer-divine-soul.02` · families mage, healer · tags crossing, movement, allies.

**New world rules.** Routes and battlefield crossings can represent travel between named places. The engine recognizes flight for rulings. Ten separately placed footprints in air or water must be walkable by other creatures, carry weight, and expire individually after a minute. Named areas alone cannot support this.

**Acceptance test.** A second walker crosses on the later prints after the first has expired. An eleventh unsupported step cannot create a print.

**Related work.** Combat positions, routes and contact.

[engine/ways.py:170](../../../engine/ways.py#L170) · [engine/battlefield.py:42](../../../engine/battlefield.py#L42) · [data/rules/capabilities.yaml:12](../../../data/rules/capabilities.yaml#L12)

<a id="pick-152"></a>

## 152. Pocket Picnic

Ranger · Fey Wanderer · Active ability · Cooldown of 1 game day

Shrink to the height of a thumb, along with your meal and up to two willing guests. The change lasts ten minutes. Each of you can return to your usual size sooner if you wish.

**Registration.** `set-ranger-fey-wanderer.05` · families ranger, bard · tags shrinking, allies, passage.

**New world rules.** Creature sizes affect battle movement, while carried objects have ownership and capacity checks. Scale the caster, up to two willing guests and the meal across movement, carrying and access. Each creature needs its own early exit and safe return to normal scale.

**Acceptance test.** One guest ends the change inside a narrow opening. The others and the meal remain small until their own expiry.

**Related work.** Objects, equipment and custody.

[engine/battlefield.py:327](../../../engine/battlefield.py#L327) · [engine/body.py:76](../../../engine/body.py#L76) · [engine/objects.py:155](../../../engine/objects.py#L155)

<a id="pick-156"></a>

## 156. Catch the Cloud

Artificer · Alchemist · Active ability · Cooldown of 1 game day

Open an empty bottle toward smoke, mist, or poisonous gas within ten paces. The whole cloud streams into the bottle and stays there until someone uncorks it.

**Registration.** `set-artificer-alchemist.08` · families artisan, healer · tags gas, containment.

**Shared system.** Smoke and Toxic Cloud are real timed combat-area effects. Inventory and carried world objects already persist. Model a removable cloud instance and an empty vessel that stores its kind and payload across scenes. Uncorking must release it once, including ordinary mist and poison gas outside combat.

**Acceptance test.** Bottle poison, finish the fight, trade the bottle, then uncork it elsewhere. The original area clears and only one new cloud appears.

**Related work.** Objects, equipment and custody.

[engine/spellcraft.py:868](../../../engine/spellcraft.py#L868) · [engine/spellcraft.py:926](../../../engine/spellcraft.py#L926) · [engine/inventory.py:209](../../../engine/inventory.py#L209) · [engine/objects.py:136](../../../engine/objects.py#L136)
