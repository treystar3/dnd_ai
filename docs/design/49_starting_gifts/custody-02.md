# Objects, equipment and custody

[Implementation plan](../49_top_200_starting_gifts.md) · [All 200 by rank](index.md)

**Prerequisites.** Stable item and holder identities, checked transfer, equipment slots and ordinary bag capacity.

**First delivery.** Build Change Pockets with two real items, then Claim the Hoard across two places. Test removal, stack boundaries, full containers, reloading and ownership. Portable interiors need a real position and explicit occupants.

<a id="pick-101"></a>

## 101. Two of a Kind

Sorcerer · Wild Magic Sorcery · Active ability · Cooldown of 1 game day

Touch an ordinary key, tool or weapon you can carry and make an exact copy. Both work for an hour. When the hour ends, or when you dismiss the spell, you choose which one stays.

**Registration.** `set-sorcerer-wild-magic-sorcery.06` · families mage · tags duplication, objects, choice.

**Shared system.** Gear has unique item records. Ordinary objects have owners and locations. Lock keys have their own fit logic. Link a functional temporary twin to its original, covering keys, tools and weapons. Follow both across inventory, trades and drops, then preserve the selected instance wherever it is and expire the other without duplication.

**Acceptance test.** Lend the twin key to a companion in another place, choose that copy at expiry, and verify it still opens the lock while the original disappears.

[core/models.py:185](../../../core/models.py#L185) · [engine/objects.py:84](../../../engine/objects.py#L84) · [engine/locks.py:48](../../../engine/locks.py#L48) · [scenes/inventory_actions.py:712](../../../scenes/inventory_actions.py#L712)

<a id="pick-118"></a>

## 118. A Place at the Table

Cleric · Life Domain · Active ability · Cooldown of 1 game day

Set a place at a meal for an absent friend. If they're awake and willing, whatever you put at their place arrives warm in their hands. You could send them a serving of supper or the key beside their plate.

**Registration.** `set-cleric-life-domain.09` · families healer · tags meal, delivery.

**Shared system.** Items can be handed to local recipients and food affects needs. Remote inventory access exists for a personal box. Place an actual item or serving into a remote recipient's custody once per day at a meal. Verify the named friend is awake and willing, resolve transfer exactly once, and avoid consuming the offering on a declined delivery.

**Acceptance test.** At a meal, send a portion to a willing awake friend in another town. The recipient owns one portion and can eat it. An asleep friend receives none.

[scenes/inventory_actions.py:712](../../../scenes/inventory_actions.py#L712) · [scenes/field_actions.py:606](../../../scenes/field_actions.py#L606) · [engine/needs.py:62](../../../engine/needs.py#L62) · [engine/presence.py:38](../../../engine/presence.py#L38)

<a id="pick-122"></a>

## 122. Dismantle

Sorcerer · Clockwork Sorcery · Active ability · Cooldown of 1 game day

Touch an ordinary object no larger than a door. Its joints and fastenings come apart cleanly. If you touch one of the pieces within an hour, any pieces within 10 paces fit themselves back together.

**Registration.** `set-sorcerer-clockwork-sorcery.08` · families mage · tags dismantle, repair, objects.

**New world rules.** An object can become broken. Salvage converts gear to raw material, and world objects can have independent positions. Represent recoverable component identities, their original joints and authoritative locations. Take the object out of use, reassemble nearby pieces on touch within the hour and leave missing or distant pieces where they are.

**Acceptance test.** Dismantle a door, carry one hinge beyond ten paces and touch a remaining piece. Nearby pieces reassemble without teleporting the absent hinge.

[engine/objects.py:84](../../../engine/objects.py#L84) · [engine/objects.py:176](../../../engine/objects.py#L176) · [scenes/field_actions.py:853](../../../scenes/field_actions.py#L853)

<a id="pick-126"></a>

## 126. Small Change

Barbarian · Path of Wild Magic · Active ability · Cooldown of 1 game day

Turn a loose object you can lift into another ordinary object of the same material and weight. Ten minutes later, wherever it is, it takes its old shape again.

**Registration.** `set-barbarian-path-of-wild-magic.09` · families berserker, mage · tags transformation, object.

**New world rules.** Equipment may have named crafting materials and categorical weight. Ordinary scene objects mostly have derived tags and an identity. Give arbitrary everyday objects an authoritative material, mass and usable form. Validate the replacement, retain the original identity and restore it after ten minutes wherever ownership or location has changed.

**Acceptance test.** Turn an iron spike into an equal-weight iron hook and use it. After someone carries it away it reverts there. A larger brass hook is refused.

[core/models.py:193](../../../core/models.py#L193) · [engine/items.py:260](../../../engine/items.py#L260) · [engine/objects.py:65](../../../engine/objects.py#L65) · [engine/objects.py:84](../../../engine/objects.py#L84)

<a id="pick-130"></a>

## 130. Palm Switch

Rogue · Arcane Trickster · Active ability

Swap an object in your hand for a loose one you can see within 10 paces. Each must fit in one hand. Roll Stealth if you want the swap to go unnoticed.

**Registration.** `set-rogue-arcane-trickster.04` · families rogue, mage · tags swap, objects, stealth.

**Shared system.** Loose scene objects can be picked up and dropped. Normal theft resolves actual goods, watchers and detection, and Stealth has a check. Add one atomic ranged exchange between a held item and a visible one-hand-sized loose item. Support both world objects and pack equipment. The optional Stealth result changes who notices, not whether the swap took place.

**Acceptance test.** With a full inventory, exchange a held token for a nearby loose key. On failed Stealth the guard sees it, while each item still ends up in the correct place exactly once.

[engine/objects.py:155](../../../engine/objects.py#L155) · [scenes/inventory_actions.py:331](../../../scenes/inventory_actions.py#L331) · [scenes/law_actions.py:57](../../../scenes/law_actions.py#L57) · [engine/checks.py:95](../../../engine/checks.py#L95)

<a id="pick-135"></a>

## 135. The Last Work of a Good Blade

Cleric · Forge Domain · Starting class perk

Once per fight, you can block a melee blow with the weapon in your hand. Your weapon breaks and you take no damage from the blow. If your attacker used an ordinary weapon, theirs breaks too.

**Registration.** `set-cleric-forge-domain.03` · families artisan, paladin · tags weapon, sacrifice.

**Shared system.** Incoming blows have mitigation stages and a combatant has weapon stats. A monster's attack is often a name in its fighter stats. Martial Disarm applies weakened rather than destroying gear. Offer the interrupt before a melee hit lands. Destroy the defender's actual held item and a mundane enemy weapon if present, update both kits, and prevent the blow and its on-hit effects. Preserve magical attacker weapons.

**Acceptance test.** Sacrifice a sword against a mundane spear. Neither weapon is usable or later looted intact and no damage lands. Against an enchanted spear only the sacrificed sword breaks.

**Related work.** Timing, reactions and interrupted actions.

[engine/damage.py:103](../../../engine/damage.py#L103) · [engine/combat.py:119](../../../engine/combat.py#L119) · [engine/combat.py:956](../../../engine/combat.py#L956) · [engine/equipment.py:61](../../../engine/equipment.py#L61) · [data/rules/martial.yaml:52](../../../data/rules/martial.yaml#L52)

<a id="pick-136"></a>

## 136. The Dream You Drop

Druid · Circle of Dreams · Active ability · Cooldown of 1 game day

When you wake, you can bring one ordinary object out of your dream. It must fit in one hand. Until sunset it works just as you remember it. Then it vanishes.

**Registration.** `set-druid-circle-of-dreams.09` · families druid, healer · tags dream, creation.

**New world rules.** Objects can persist in the world and regular equipment has functional templates. The clock can identify sunset and rest uses a normal waiting path. At genuine waking identify an object the character dreamed of, validate mundane hand-sized scope and supply its remembered use. Expire that same object at sunset even after lending it. Arbitrary imagined mechanisms or keys need a ruling backed by real state.

**Acceptance test.** Wake with a dreamed sewing needle and use it for its ordinary purpose. Lend it to another person and advance to sunset: it disappears from their possession.

[engine/objects.py:84](../../../engine/objects.py#L84) · [core/models.py:185](../../../core/models.py#L185) · [scenes/world.py:5073](../../../scenes/world.py#L5073) · [engine/clock.py:55](../../../engine/clock.py#L55)

<a id="pick-144"></a>

## 144. Wane to Nothing

Sorcerer · Lunar Sorcery · Active ability · Cooldown of 1 game day

Touch an object no larger than a door to make it disappear. Someone holding or wearing it can resist with Resolve. It returns a minute later, or sooner if you call it back. If it no longer fits in its old spot, it appears in the nearest place it fits.

**Registration.** `set-sorcerer-lunar-sorcery.06` · families mage · tags objects, banishment, access.

**New world rules.** Named loose objects have stable references, locations and carried states. Locks and worn gear have separate representations. Phase the actual door, equipment or object out and restore it once. Size, occupied space, attached doors, and nearest fitting return position need world representation. Resolve applies to a holder or wearer.

**Acceptance test.** Remove a locked door, occupy its old space, then recall it early. It returns once at the closest valid space with its original lock.

**Related work.** World geometry, traversal and physical objects.

[engine/objects.py:84](../../../engine/objects.py#L84) · [engine/objects.py:176](../../../engine/objects.py#L176) · [engine/equipment.py:43](../../../engine/equipment.py#L43) · [engine/locks.py:22](../../../engine/locks.py#L22)
