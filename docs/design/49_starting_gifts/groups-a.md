# Rules shared by the first gifts

[Build plan](../49_top_200_starting_gifts.md) · [All 200 assignments](assignments.md)

<a id="c113"></a>

## c113 · Creation offers, skill grants and cooldowns

**What the player gains.** A build can learn a permanent perk, lend a skill for a while, or copy a maneuver for one fight. What the player picked still works after the model gives it a different name or the campaign is reopened.

Start with the existing offer planner, active materializer, creation-perk draw and trainer filter. Keep the slot choices at three actives and three perks. Keep a stable catalogue rule key, an owner, and any individually granted spell or capability as separate fields. Family membership admits a candidate. Subclass themes and prerequisites determine whether it is a good offer. Give the model the chosen rule for naming and description. Use the same resolution after fallback generation.

For each limited grant, record the recipient, the check or maneuver it changes, its source, when it starts and ends, and its number of uses. Use the normal skill or maneuver resolver for the actual attempt. For daily uses, save a deadline on the limited subaction: acting character, rule, use, and target where the card requires it. A rest-based effect expiry remains a separate condition. Rejected targets, revisiting a menu and loading a save do not spend a second use.

**First pair.** Show Them How grants one observer the better skill score for an immediate attempt. A Talent on Loan lets the Warlock use a borrowed score for ten minutes. Every attempt at the surrendered skill fails until rest and still has its usual failure consequences. Save and reopen during the loan, try both skills after minute ten, then rest and try again. Check Show Them How with two observers so only the one who accepted gets the benefit. Also draw a creation-only perk on a matching concept, then try the same draw as a trainer. For a per-target deadline, try a second person immediately and the first person at +1,439 and +1,440 minutes. [Creation](../../../character/creation.py) · [Slots](../../../engine/ability_slots.py) · [Checks](../../../engine/checks.py) · [Lessons](../../../engine/lessons.py) · [Field deadlines](../../../engine/field.py) · [Named spells](../../../engine/spells.py)

<a id="c114"></a>

## c114 · Hits, wounds and damage sharing

**What the player gains.** A Ranger can discover and exploit a real weakness. A Discipline Priest can turn the first wound they inflict each turn into healing for an ally. Both read the same hit that combat resolves.

Extend the ordered damage stages. Keep source actor, intended and actual recipient, attack origin (weapon, spell or ongoing hazard), damage type, element, amount after mitigation, actual HP lost, and amount prevented where meaningful. Those are different inputs. Ghost Edge can remain a weapon hit while Ward supplies its defense. Reuse the existing calculation and elemental wheel. Add a bounded reaction to the right stage for a new damage interaction. Preserve one damage and defeat record per result. Derived damage or healing needs its parent event so a linked effect cannot feed itself indefinitely.

**First pair.** For Name the Weakness, study a weak creature and a neutral one. A miss keeps the optional attack benefit, and a hit uses the normal elemental factor. For Atonement, one wound from a multi-hit turn heals the marked ally once. Then try Moonblade against a weapon hit followed by a damage tick. Its shield should distinguish the two. An optional decision at a lethal hit, such as What You Spare, also needs the saved choice window from c118. [Combat](../../../engine/combat.py) · [Damage pipeline](../../../engine/damage.py) · [Stages](../../../data/rules/stages.yaml) · [Elements](../../../data/rules/elements.yaml) · [Healing](../../../engine/healing.py)

### Dual wielding and the Ignite weapon property

**Owner decision.** A weapon's Ignite chance belongs to that individual weapon. If you carry a plain dagger and an enchanted dagger, only a hit with the enchanted dagger can trigger its Ignite. Switching hands moves the chance with the dagger. If both weapons have Ignite, each uses its own percentage on its own hits.

**Proposed item text.** “When this weapon hits and deals damage, it has an 11% chance to set the target burning.”

**Proposed hit rules.** A damaging basic attack, a weapon technique, or a strike that channels magic through the weapon can trigger its Ignite. A shot from an enchanted crossbow and a wand's basic magical attack both count. Casting a separate spell while holding that weapon gives the spell no item Ignite roll, even when the weapon adds spell power. Burning ticks give no further rolls. A technique that lands several weapon hits rolls on each eligible hit using the weapon that delivered it. Keep the usual damage and Burning eligibility checks. A fire spell with its own Ignite effect follows its spell rules.

**Implementation.** Today combat pools the weapon property with the wielder's bonuses, which lets an ordinary damage spell trigger it even with just one weapon equipped. Read the existing roll from each equipped item's saved properties. Carry its item ID and Ignite chance into the fight and identify the weapon used by each direct hit. Resolve the roll once at the existing on-hit stage. Use the same source after a save and reload. For an older in-progress fight, recover the equipped character's weapon roll on load and avoid counting the old pooled value a second time. The equipment audit gives the proposed rule for each other property and the treatment of older cache items. [Equipment audit](gear-effect-scope.md) · [Item wording](../../../engine/items.py) · [Fighter construction and hit resolution](../../../engine/combat.py) · [Fight saves](../../../services/fight.py)

**Acceptance tests.** Use fixed rolls to make the plain dagger hit while the enchanted dagger misses, then reverse the outcomes. Repeat after a hand swap. Give the blades 5% and 15% Ignite and use a 10% roll on both hits. Only the 15% blade should ignite the target. Repeat across a saved fight. Check a weapon-channelled strike, a normal spell, a wand attack, a burn tick, and a spell with its own Ignite effect. Replace the existing assertion about pooled bonuses with tests of what actually burns. [Current weapon property tests](../../../tools/sim/weapon_onhit_test.py)

<a id="c115"></a>

## c115 · Routes, reach and moving together

**What the player gains.** A Scout can drag a particular companion to the particular cover they named. A battle master can walk a foe back and keep them between the fighter and one attacker.

Use the existing movement-legality query and zone-entry executor. Pass mover, passenger or target, real destination, route segments and the source of any exemption through input, fallback, preview and resolution. Represent relative cover or contact when it changes access to one specific opponent. Validate a linked move for all participants before moving the first. Resolve each crossing and its hazards once, then apply any benefit contingent on arrival. Some cards waive one foe’s parting blow, others waive every one for two movers. The rule definition specifies which.

**First pair.** Drag to Cover must distinguish two covers within reach. Try it again with the passenger blocked and with a hazard at the destination. Only a completed rescue raises the companion to 1 HP. Decide how an ally already raised by Rescue qualifies. Pair it with Walk Them Back, with a third attacker who can still approach. Geometry that distinguishes two bends or landing points within a zone comes from c119. Movement that pauses for another actor’s choice comes from c118. [Fight input](../../../scenes/combat_scene.py) · [Fight execution](../../../services/fight.py) · [Ways](../../../engine/ways.py) · [Zone entry](../../../engine/battlefield.py) · [Fallen companions](../../../engine/healing.py)

<a id="c116"></a>

## c116 · Objects, custody and transfers

**What the player gains.** A pair of marked tokens can trade places after someone carries them to different towns. Recalling a weapon brings back the particular weapon that was claimed.

Give an individually tracked item an enduring identity when a rule needs it. Ordinary stacks can stay fungible. Bag insertion currently allocates a new item UID and can combine quantities. Loose world-object references can be reused after deletion, and pickup/drop can overwrite the owner field. Preserve tracked identity through bag, ground, equipment, shop, NPC, container and remote transfer. Distinguish the holder and location from lawful title. Replacing a destroyed object with a namesake must never revive its claims. Make both halves of a swap and its payment one committed operation, and check capacity and permission before moving either item.

**First pair.** Mark one of two identical rings. Give it away, sell it, reopen the campaign, and recall it. Then test Change Pockets in both directions before sunset. One daily use binds the pair. Repeated snaps move the actual two items. Run the same transfers with no gift active to protect inventory stacking, prices and capacity. A portable room can reuse a tracked vessel but also needs c119 for its interior and c115 for moving occupants. [Inventory](../../../engine/inventory.py) · [World objects](../../../engine/objects.py) · [Equipment](../../../engine/equipment.py) · [Transactions](../../../engine/operation.py)
