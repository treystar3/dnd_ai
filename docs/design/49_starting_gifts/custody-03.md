# Objects, equipment and custody

[Implementation plan](../49_top_200_starting_gifts.md) · [All 200 by rank](index.md)

**Prerequisites.** Stable item and holder identities, checked transfer, equipment slots and ordinary bag capacity.

**First delivery.** Build Change Pockets with two real items, then Claim the Hoard across two places. Test removal, stack boundaries, full containers, reloading and ownership. Portable interiors need a real position and explicit occupants.

<a id="pick-165"></a>

## 165. Tavern Rules

Rogue · Swashbuckler · Active ability

Any object you can swing in one hand hits as hard as a club of your level. Once per fight, when you hit a foe your size or smaller with an improvised weapon, you can break the weapon to knock them off their feet.

**Registration.** `set-rogue-swashbuckler.09` · families rogue, warrior · tags improvised, weapon, prone.

**Shared system.** Clubs have a real weapon profile, world props can be broken, and Trip has a size test and a prone effect. Bridge one-handed world objects to level-scaled improvised combat equipment, then offer destruction of that exact object on a hit for an eligible knockdown.

**Acceptance test.** Swing a bottle twice. A miss leaves it intact. Break it on a hit against an equal-size foe, then verify it is gone from the world and cannot attack again.

[data/world/items.yaml:17](../../../data/world/items.yaml#L17) · [engine/items.py:251](../../../engine/items.py#L251) · [engine/objects.py:176](../../../engine/objects.py#L176) · [engine/martial.py:86](../../../engine/martial.py#L86)

<a id="pick-172"></a>

## 172. Catch and Return

Monk · Class-wide gifts · Starting class perk

Once per round, if you have a hand free, you can catch an ordinary arrow or thrown knife that would hit you. Keep it or throw it back on your next action.

**Registration.** `set-monk-class-wide.03` · families monk · tags projectile, catch.

**Shared system.** Bows and thrown daggers have distinct equipment tags. The engine knows hand occupancy and has defensive hit hooks. Carry an incoming projectile identity through the hit, catch only ordinary arrows or thrown knives with a free hand, then transfer it or consume it on the next-action throw. Enforce one catch per round.

**Acceptance test.** Arrow followed by knife in one round: catching the arrow leaves the knife live. Keeping the arrow places one real item in the owner's possession.

**Related work.** Timing, reactions and interrupted actions.

[data/world/items.yaml:19](../../../data/world/items.yaml#L19) · [data/world/items.yaml:31](../../../data/world/items.yaml#L31) · [engine/equipment.py:23](../../../engine/equipment.py#L23) · [engine/combat_perks.py:95](../../../engine/combat_perks.py#L95)

<a id="pick-173"></a>

## 173. Drop the Evidence

Rogue · Class-wide gifts · Active ability

Once per scene, when someone starts searching you, palm one item small enough to hide in your hand. When the search ends, decide whether you still have it or left it on a surface you touched during the search.

**Registration.** `set-rogue-class-wide.04` · families rogue · tags stealth, search, evidence.

**New world rules.** Arrest and stealing have real actions. Owned items and loose world objects can be transferred. Represent a search in progress, hand-concealable contents and the surfaces the rogue actually touched. Reserve exactly one item until the after-search choice and enforce the scene limit.

**Acceptance test.** During a search touch a desk but never the shelf. Permit keeping the item or leaving it on the desk only, with exactly one copy after reload.

[scenes/law_actions.py:529](../../../scenes/law_actions.py#L529) · [scenes/field_actions.py:458](../../../scenes/field_actions.py#L458) · [engine/inventory.py:268](../../../engine/inventory.py#L268) · [engine/objects.py:168](../../../engine/objects.py#L168)

<a id="pick-178"></a>

## 178. A Good Enough Key

Cleric · Trickery Domain · Active ability · Cooldown of 1 game day

Show an ordinary locked door a key. The door accepts it for one opening if anyone present sincerely believes the key belongs to that door.

**Registration.** `set-cleric-trickery-domain.09` · families rogue, healer · tags lock, deception.

**New world rules.** Locks have identities and keys with a real fit check. NPC memories distinguish hearsay and promises from known facts. Record a witness's sincere belief about this particular key and door, including false beliefs. Then grant exactly one opening without revising key ownership or permanently unlocking it.

**Acceptance test.** A witness lies about the wrong key and it fails. A sincerely mistaken witness makes the same key open that door once.

**Related work.** World geometry, traversal and physical objects · Perception, evidence and world history.

[engine/locks.py:22](../../../engine/locks.py#L22) · [engine/locks.py:48](../../../engine/locks.py#L48) · [engine/memory.py:15](../../../engine/memory.py#L15)
