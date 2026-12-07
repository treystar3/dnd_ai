# Objects, equipment and custody

[Implementation plan](../49_top_200_starting_gifts.md) · [All 200 by rank](index.md)

**Prerequisites.** Stable item and holder identities, checked transfer, equipment slots and ordinary bag capacity.

**First delivery.** Build Change Pockets with two real items, then Claim the Hoard across two places. Test removal, stack boundaries, full containers, reloading and ownership. Portable interiors need a real position and explicit occupants.

<a id="pick-018"></a>

## 18. Change Pockets

Cleric · Trickery Domain · Active ability · Cooldown of 1 game day

Touch two unattended objects small enough to fit in your pocket. Each time you snap your fingers before sunset, the two trade places, wherever they've been carried.

**Registration.** `set-cleric-trickery-domain.01` · families rogue, healer · tags object, swap.

**Shared system.** The object store supports item IDs and custody. Bag transfers and loose ground items also have their own inventory operations. Persist two eligible endpoints and swap both objects atomically wherever they later travel. Validate current holders, item stacks and expiry at sunset before committing either half. Apply the day cooldown to designating a pair. Every snap before sunset may swap that same pair again.

**Acceptance test.** Mark two unattended tokens, give one away, and travel with the other. Snapping swaps them between the actual holders. A second snap swaps them back. After sunset neither moves.

[engine/objects.py:155](../../../engine/objects.py#L155) · [engine/objects.py:168](../../../engine/objects.py#L168) · [engine/inventory.py:268](../../../engine/inventory.py#L268) · [engine/clock.py:55](../../../engine/clock.py#L55)

<a id="pick-024"></a>

## 24. Claim the Hoard

Sorcerer · Draconic Sorcery · Active ability

Touch an object you can carry to claim it for your hoard. You feel it whenever someone else picks it up. Once every 24 hours, you can call one claimed object straight back to you. You can claim up to three objects at a time and give up a claim to make room for another.

**Registration.** `set-sorcerer-draconic-sorcery.07` · families mage · tags treasure, retrieval, detection.

**Shared system.** A persistent world object can be found, picked up and dropped. Inventory also supports removal and receiving items. Keep up to three claims per actor and notify them when custody changes. Recalling one must transfer the actual item across locations once and debit only the recall cooldown.

**Acceptance test.** Claim three items, give one away, and recall it. Only that item changes hands. You can sense a later pickup and replace a claim immediately, even while another recall is cooling down.

**Related work.** Perception, evidence and world history.

[engine/objects.py:136](../../../engine/objects.py#L136) · [engine/objects.py:155](../../../engine/objects.py#L155) · [engine/inventory.py:268](../../../engine/inventory.py#L268)

<a id="pick-025"></a>

## 25. Far Pocket

Ranger · Horizon Walker · Active ability

Link one bag to a second bag you've touched. Slip an object through either opening and it comes out the other, as long as it fits through both. Emptying either bag by turning it inside out breaks the link.

**Registration.** `set-ranger-horizon-walker.07` · families ranger, mage · tags storage, portal, objects.

**Shared system.** Goods can move between inventories and persistent objects can have a holder. The field item box opens one existing store remotely. Give two distinct bags linked openings, usable by the people who hold them. Check the object fits both, transfer it once in either direction, and break the link when either bag is turned inside out.

**Acceptance test.** Place the two bags in different towns. A fitting token arrives at the other end exactly once; an oversized object stays put. Inverting one bag prevents transfer in both directions.

[engine/inventory.py:209](../../../engine/inventory.py#L209) · [engine/objects.py:155](../../../engine/objects.py#L155) · [scenes/field_actions.py:606](../../../scenes/field_actions.py#L606)

<a id="pick-031"></a>

## 31. Hand on the Hilt

Warlock · Hexblade · Active ability

When you take this gift, bind a weapon of your choice to your patron. Offer it to a willing creature. While they hold it, you can feel where it points. Once each round, you can let them use your accuracy for one attack.

**Registration.** `set-warlock-hexblade.06` · families warlock, warrior · tags weapon, accuracy, ally.

**Shared system.** Weapons have item IDs, and attack rolls use the attacking fighter’s accuracy. Bind a persistent weapon to the patron and track custody after transfer. Record where the bearer aims and let that bearer opt into the lender’s accuracy for one attack each round.

**Acceptance test.** Give the blade to a less accurate ally. Its first chosen attack uses the lender’s accuracy, its second uses its own, and dropping the blade ends the directional sense.

**Related work.** Companions, doubles and independent bodies.

[core/models.py:187](../../../core/models.py#L187) · [engine/equipment.py:43](../../../engine/equipment.py#L43) · [engine/combat.py:1241](../../../engine/combat.py#L1241)

<a id="pick-039"></a>

## 39. Saber Ribbon

Bard · College of Swords · Starting class perk

When you hit with a blade in melee, you can use the blow to cut the straps of something your foe wears or carries. The item drops at their feet and the hit deals no damage.

**Registration.** `set-bard-college-of-swords.06` · families bard, warrior · tags melee, disarm.

**Shared system.** Sunder changes armor protection and Disarm weakens an armed target. Loose world objects can be dropped at a place. Represent the specific worn or carried item, whether it has accessible straps, and its ground location. Offer the cut before damage; detach that same item and remove its equipment benefits without marking it as normal postfight loot.

**Acceptance test.** On a blade hit select the shield strap. The shield lies at the foe’s feet, its benefit is gone and the foe loses no HP. A ring offers no strap target.

[engine/martial.py:115](../../../engine/martial.py#L115) · [tools/sim/martial_test.py:118](../../../tools/sim/martial_test.py#L118) · [engine/objects.py:168](../../../engine/objects.py#L168)

<a id="pick-056"></a>

## 56. The Hilt First

Monk · Way of the Kensei · Starting class perk

When you land a weapon hit, you can turn your grip and knock your opponent's weapon free without wounding them. If your other hand is empty, you can catch it.

**Registration.** `set-monk-way-of-the-kensei.02` · families monk, warrior · tags weapon, disarm.

**Shared system.** Disarm already checks that a target is armed, but its shipped outcome is weakened. Equipment can distinguish a two-handed grip and an open slot. Add attack-hit replacement and an actual weapon record for the enemy. Move that weapon to the ground or to the defender’s free hand, update attack options and ensure loot cannot duplicate it.

**Acceptance test.** Disarm a sword with one hand free, catch that same sword and deal no damage. With both hands occupied the sword falls and the enemy cannot keep attacking with it.

[tools/sim/martial_test.py:118](../../../tools/sim/martial_test.py#L118) · [engine/martial.py:77](../../../engine/martial.py#L77) · [engine/equipment.py:23](../../../engine/equipment.py#L23)

<a id="pick-072"></a>

## 72. Hollow Within

Sorcerer · Aberrant Sorcery · Active ability

There's room beneath your ribs for a full satchel. Anything you stow there weighs nothing. Once every 24 hours, you can carry a willing person there instead. They can step out beside you whenever they like. If they stay inside, they reappear at your side after a minute.

**Registration.** `set-sorcerer-aberrant-sorcery.07` · families mage, warlock · tags body, storage, transport.

**Shared system.** The inventory counts slots and stacks; portable world objects separately carry size-related tags. Actors traveling with another are identifiable. Introduce a satchel-sized interior and a mutually exclusive willing-passenger mode, with containment that follows the carrier, release on request and automatic exit after one minute. Only carrying a person spends the daily use.

**Acceptance test.** Store ordinary supplies several times in a day, then carry one willing person, move and allow early exit beside the carrier. A second passenger the same day cannot do this.

**Related work.** Spell ownership, linked effects and granted capabilities.

[engine/inventory.py:209](../../../engine/inventory.py#L209) · [engine/objects.py:155](../../../engine/objects.py#L155) · [engine/entities.py:206](../../../engine/entities.py#L206)

<a id="pick-087"></a>

## 87. A Room in Your Hand

Warlock · Genie · Active ability

Choose a vessel you can carry. Once every 24 hours, you can step into the furnished room inside it and take a willing guest with you. The stay lasts an hour. When the hour is up, everyone inside steps out wherever the vessel is.

**Registration.** `set-warlock-genie.01` · families warlock, mage · tags shelter, vessel, transport.

**Shared system.** Shelter makes a camp at the current place. Summon Labor opens an item box, and Word of Recall can move an actor to a recorded town. Create a furnished interior bound to one portable object's identity. Track who opted in, where the vessel is carried, how long they have been inside and where both exit.

**Acceptance test.** Enter with one guest, hand the vessel to a traveler, reload, and emerge at the traveler's destination on the hour.

**Related work.** Companions, doubles and independent bodies · Spell ownership, linked effects and granted capabilities · World geometry, traversal and physical objects.

[scenes/field_actions.py:152](../../../scenes/field_actions.py#L152) · [scenes/field_actions.py:606](../../../scenes/field_actions.py#L606) · [scenes/field_actions.py:924](../../../scenes/field_actions.py#L924) · [engine/objects.py:155](../../../engine/objects.py#L155)
