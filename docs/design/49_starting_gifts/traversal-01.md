# World geometry, traversal and physical objects

[Implementation plan](../49_top_200_starting_gifts.md) · [All 200 by rank](index.md)

**Prerequisites.** Stable world features, edges and material state. Exact trajectories additionally need distance, heights and endpoints.

**First delivery.** Pick one real route or machine and measure only what the first gift needs. Exercise the same rule on a second route or object. Give the party a way to encounter, manipulate and leave the changed place before offering that card.

<a id="pick-006"></a>

## 6. The Forgotten Road

Warlock · Vestige Patron · Active ability · Cooldown of 1 game day

Name a ruin you can see. For ten minutes, you and one companion can climb its missing stairs and walk across floors and bridges that have fallen away.

**Registration.** `set-warlock-vestige-patron.01` · families warlock · tags ruins, crossing, allies.

**New world rules.** Places have real features, state-dependent entrances and links. They can represent the broken bridge that is there today. Represent where a ruin’s missing floors, stairs and bridges actually connected. Overlay those routes for two identified travellers, keep outsiders off them, and resolve expiry while someone is crossing.

**Acceptance test.** Select a ruin with two broken exits. Both travellers can take the correct former route, a third person cannot follow, and the crossing expires after ten game minutes even after reloading.

**Related work.** Combat positions, routes and contact.

[engine/features.py:119](../../../engine/features.py#L119) · [engine/features.py:165](../../../engine/features.py#L165) · [engine/features.py:346](../../../engine/features.py#L346)

<a id="pick-014"></a>

## 14. Harvest Moon

Sorcerer · Lunar Sorcery · Active ability · Cooldown of 1 game day

Sow herbs, vines or shrubs in a patch of earth five paces wide. Within a minute the plants are full grown and any fruit is ripe. You start with seeds for climbing vines, thorn hedges and berry bushes.

**Registration.** `set-sorcerer-lunar-sorcery.05` · families mage · tags plants, food, growth.

**Shared system.** The map can hold interactive features and inventory can grant actual goods. Terrain and creatures can also be affected by vines in battle. Represent a planted patch with a maturation time, a species and a use. Grant the three starter seeds and connect grown vines to climbing, thorn hedges to passage and ripe fruit to a finite harvest.

**Acceptance test.** Grow each starter seed on suitable soil. At one minute a climber can use the vines, a hedge affects passage, and harvested berries enter inventory. Revisiting the patch cannot duplicate picked berries.

[engine/features.py:165](../../../engine/features.py#L165) · [engine/inventory.py:171](../../../engine/inventory.py#L171) · [engine/battlefield.py:19](../../../engine/battlefield.py#L19) · [engine/spellcraft.py:300](../../../engine/spellcraft.py#L300)

<a id="pick-016"></a>

## 16. Fixed Point

Sorcerer · Clockwork Sorcery · Active ability

Touch a loose object you can lift and fix it in midair. It holds the weight of a loaded wagon for 1 minute or until you tap it again. You can fix one object at a time.

**Registration.** `set-sorcerer-clockwork-sorcery.02` · families mage · tags anchor, weight, objects.

**New world rules.** World objects have ownership and state. Body rules contain lifting limits and falls, and live text recognition has a separate limitation. Represent an anchored point and loads resting on it, with collision, support, and a fall or other outcome when released. An immovable flag on a loose item alone cannot hold up a wagon.

**Acceptance test.** Fix a loose object beneath a supported load. Moving the anchor fails while fixed; releasing it removes support. A second anchor cannot silently leave the first active too.

**Related work.** Objects, equipment and custody.

[engine/objects.py:84](../../../engine/objects.py#L84) · [engine/objects.py:176](../../../engine/objects.py#L176) · [engine/body.py:49](../../../engine/body.py#L49) · [engine/body.py:87](../../../engine/body.py#L87)

<a id="pick-022"></a>

## 22. Thread the Needle

Fighter · Arcane Archer · Starting class perk

Your arrows can curve once in flight by as much as a right angle. You must see the target and the point where the shot changes direction.

**Registration.** `set-fighter-arcane-archer.03` · families warrior, ranger, mage · tags bow, trajectory.

**New world rules.** Ranged access checks concealment and applies cover penalties. Ricochet selects another combat target after impact. Represent a visible bend point, two clear segments and enough geometry to constrain the bend to a right angle. Ordinary cover bypass would also admit shots the printed rule forbids.

**Acceptance test.** Set up two equally visible targets behind partial cover. Only the one reachable through a visible bend of at most 90 degrees can be struck; a concealed target remains ineligible.

**Related work.** Combat positions, routes and contact.

[engine/battlefield.py:271](../../../engine/battlefield.py#L271) · [engine/battlefield.py:301](../../../engine/battlefield.py#L301) · [engine/combat.py:2490](../../../engine/combat.py#L2490)

<a id="pick-037"></a>

## 37. Recoil Rider

Artificer · Artillerist · Active ability

Fire a blast of force from the end of a weapon. It hits as hard as a crossbow bolt. You can ride the recoil five paces the other way. Aim at the ground to go straight up.

**Registration.** `set-artificer-artillerist.06` · families artisan, mage · tags recoil, movement.

**Shared system.** An actual crossbow profile defines ranged damage, and the body rules measure upward jumps. Combat movement is represented through zones and tagged edges. Calculate shot damage from the crossbow profile and attach optional simultaneous recoil. Represent a valid five-pace endpoint opposite the shot, including vertical recoil, clearance and the resulting fall or landing.

**Acceptance test.** Shoot a foe while standing under a reachable ledge. Choosing vertical recoil puts the shooter on it; declining leaves the shooter still for the same shot damage.

**Related work.** Combat positions, routes and contact.

[data/world/items.yaml:33](../../../data/world/items.yaml#L33) · [engine/battlefield.py:36](../../../engine/battlefield.py#L36) · [data/rules/body.yaml:20](../../../data/rules/body.yaml#L20)

<a id="pick-043"></a>

## 43. Borrowed Motion

Artificer · Class-wide gifts · Active ability

Press a piece of metal against a moving part to capture one turn, pull or shove. Fit the metal to another mechanism and tap it. The metal repeats the motion once with the same force.

**Registration.** `set-artificer-class-wide.03` · families artisan, mage · tags mechanism, transfer.

**New world rules.** World objects have stable IDs and bounded lifecycle changes. The body engine tests quantitative physical feats such as lifting. Represent an actual mechanism’s moving part, motion, force and compatible coupling at a second mechanism. The stored motion must replay once against the destination’s resistance.

**Acceptance test.** Capture one revolution of a mill wheel. A compatible unloaded winch turns once; an overloaded winch does not gain arbitrary force and the mill’s location is irrelevant.

**Related work.** Objects, equipment and custody.

[engine/objects.py:94](../../../engine/objects.py#L94) · [engine/features.py:102](../../../engine/features.py#L102) · [engine/body.py:87](../../../engine/body.py#L87)

<a id="pick-047"></a>

## 47. Shared Weight

Fighter · Psi Warrior · Active ability · Cooldown of 1 game day

Choose two creatures or objects within ten paces of you. A creature must be willing and an object must be unattended. For ten minutes, lifting one lowers the other by the same distance. Lowering one lifts the other.

**Registration.** `set-fighter-psi-warrior.06` · families warrior, monk · tags telekinesis, counterweight.

**New world rules.** The body rules measure individual lifts and falls. Actors and ordinary world objects have identities but tactical position is zone and row. Represent vertical displacement, clearance and blocked movement for two arbitrary objects or willing creatures. Apply paired motion atomically, keep its ten-minute expiry separate from recharge, and prevent movement from recursively retriggering itself.

**Decision before shipping.** The proposed collision rule lets both move as far as both have room, then both stop and the link holds. The feasibility test rules out passing through an obstruction. The owner still needs to settle what a blocked link does.

**Acceptance test.** Lower one linked crate three feet and raise the other three. If the rising crate meets a ceiling, use the declared collision rule once and move neither through it.

**Related work.** Combat positions, routes and contact.

[engine/body.py:87](../../../engine/body.py#L87) · [engine/body.py:103](../../../engine/body.py#L103) · [engine/battlefield.py:27](../../../engine/battlefield.py#L27) · [engine/objects.py:94](../../../engine/objects.py#L94)

<a id="pick-052"></a>

## 52. Wear a Shadow

Rogue · Phantom · Active ability · Cooldown of 1 game day

Step into the shadow of a creature within reach. An unwilling host can resist with Resolve. For 10 minutes you travel unseen at its heels, passing through the same openings it does. Step out beside it whenever you choose, or when the time runs out.

**Registration.** `set-rogue-phantom.06` · families rogue, necromancer · tags shadow, transport, concealment.

**Shared system.** Resolve can resist an effect, Shadowmark conceals an actor, and the world has entity links for followers. Track a concealed rider on a host in field and combat for ten minutes. Follow every real passage the host takes, suspend independent targeting, support voluntary exit and place the rider beside the host on expiry or host loss.

**Acceptance test.** An unwilling guard resists and takes no rider. On a failed resistance the rider follows through a barred gate the guard opens, exits on the far side, and leaves the guard unchanged.

**Related work.** Combat positions, routes and contact.

[engine/combat.py:2277](../../../engine/combat.py#L2277) · [engine/movement.py:200](../../../engine/movement.py#L200) · [engine/entities.py:206](../../../engine/entities.py#L206)
