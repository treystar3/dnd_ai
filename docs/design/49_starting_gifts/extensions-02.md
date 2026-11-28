# Other bounded extensions

[Implementation plan](../49_top_200_starting_gifts.md) · [All 200 by rank](index.md)

**Prerequisites.** The tagged creation path proven by the pilots. Each card names a specific existing resolver.

**First delivery.** Batch cards that share a resolver. Start with successful maneuvers, elemental hits or wounded allies. Add an ordinary miss, ineligible target and second actor to the tests before increasing offer weights.

<a id="pick-050"></a>

## 50. Blackwater Veil

Warlock · Fathomless · Active ability

Black ink billows from your palm and fills the zone where you release it, in air or water. The cloud stays there for two rounds, hiding everyone inside. You can feel the movements of every creature touching the ink.

**Registration.** `set-warlock-fathomless.07` · families warlock · tags ink, concealment, sense.

**Bounded extension.** Concealing ground already restricts sight into a zone; ground effects and zone crossings are engine events. Register a two-round ink field that works in air and water. Send each movement inside or across it to its maker, including allies and hidden creatures, without granting general sight or keeping the cloud alive afterward.

**Acceptance test.** In an ink-filled zone the Warlock senses a hidden ally moving and an enemy entering. An outside observer cannot aim through it normally; both benefits end after two rounds.

**Related work.** Combat positions, routes and contact · Perception, evidence and world history.

[engine/spellcraft.py:913](../../../engine/spellcraft.py#L913) · [engine/spellcraft.py:1013](../../../engine/spellcraft.py#L1013) · [engine/effects.py:319](../../../engine/effects.py#L319) · [engine/battlefield.py:500](../../../engine/battlefield.py#L500)

<a id="pick-064"></a>

## 64. Wrestle the Colossus

Barbarian · Path of the Giant · Active ability · Once per fight

Catch a larger creature by a limb within reach. As long as you hold on, you can grapple or throw it as if you were its size. You still have to beat its Strength with yours.

**Registration.** `set-barbarian-path-of-the-giant.10` · families berserker, warrior · tags grapple, size.

**Bounded extension.** Maneuvers already compare creature size and reject oversized targets. A pin engages its target and shove already displaces. Add a target-bound effective-size override while contact lasts and a Strength-versus-Strength grapple or throw contest. The generic control contest uses defender Wisdom and Resolve, so it cannot be reused unchanged.

**Acceptance test.** Catch the larger giant’s limb and contest its actual Strength on equal size terms. A different giant remains too large, and losing contact restores the ordinary limit.

[engine/martial.py:64](../../../engine/martial.py#L64) · [engine/martial.py:121](../../../engine/martial.py#L121) · [engine/combat.py:2261](../../../engine/combat.py#L2261)

<a id="pick-067"></a>

## 67. A Talent on Loan

Warlock · Class-wide gifts · Active ability · Cooldown of 1 game day

Choose two different noncombat skills before you roll. Say you borrow Persuasion for Stealth. For ten minutes, Stealth uses your Persuasion score. Your patron takes Persuasion in payment, so every Persuasion check fails until your next rest.

**Registration.** `set-warlock-class-wide.09` · families warlock · tags skills, exchange, pact.

**Bounded extension.** Noncombat checks have stable IDs and calculate the character’s attribute and skill-specific bonuses. A central roll can already modify a result for a world perk. Store distinct borrowed and surrendered skill IDs before the roll. Substitute the defined score for ten minutes and force failures of the surrendered skill until the next rest across ordinary checks and secondary entries.

**Acceptance test.** Borrow Persuasion for Stealth. Stealth uses the agreed Persuasion score for ten minutes; Persuasion checks fail until rest. After ten minutes Stealth is normal even though the debt remains.

**Related work.** Spell ownership, linked effects and granted capabilities.

[engine/checks.py:18](../../../engine/checks.py#L18) · [engine/checks.py:46](../../../engine/checks.py#L46) · [engine/checks.py:95](../../../engine/checks.py#L95) · [engine/world_perks.py:42](../../../engine/world_perks.py#L42)

<a id="pick-076"></a>

## 76. The Flying Sword

Warlock · Celestial Patron · Active ability

Your patron lends you a flying sword. Spend your action to send it anywhere within 10 paces of you. It can strike like a longsword using your spell accuracy, or guard someone beside it. If a weapon hits the person it guards before your next turn, the sword halves the damage from that first hit.

**Registration.** `set-warlock-celestial-patron.02` · families warlock, healer · tags weapon, guard, remote.

**Bounded extension.** Summons have positions and owner-derived stats. Interpose and sentinel redirection already protect someone, and the longsword has an actual weapon profile. Define an action-commanded sword with no independent attack. Within its ten-pace tether choose a longsword strike with caster accuracy or one half-damage guard against a weapon hit on an adjacent ally before the caster’s next turn.

**Acceptance test.** Send the sword to guard the rear ally. A spell passes normally, the first weapon hit is halved, and the second lands normally. On an attack command the sword never also attacks autonomously.

**Related work.** Combat positions, routes and contact · Companions, doubles and independent bodies.

[engine/summons.py:69](../../../engine/summons.py#L69) · [engine/summons.py:229](../../../engine/summons.py#L229) · [engine/combat.py:3618](../../../engine/combat.py#L3618) · [data/world/items.yaml:25](../../../data/world/items.yaml#L25)

<a id="pick-081"></a>

## 81. Mist at Your Heels

Warcraft Monk · Mistweaver · Starting class perk

Once per fight, a wounded ally you pass can get to their feet and follow in your footsteps for the rest of that move. If they choose to follow, the mist at your heels restores four health to them.

**Registration.** `set-warcraft-monk-mistweaver.07` · families monk, healer · tags movement, healing, ally.

**Bounded extension.** Zone crossings record who moves; combat can remove prone and restore a bounded amount of HP. At the point a Mistweaver passes a wounded ally, offer that ally an optional stand-and-follow for the unused portion of this move. Heal exactly four up to maximum, account for crossing hazards, and consume the once-per-fight trigger only on its committed use.

**Acceptance test.** Pass a prone ally halfway through a move. On acceptance they stand, recover four HP and follow only the remaining distance. Do not revive a dead ally or duplicate the healing by retracing the same route.

**Related work.** Timing, reactions and interrupted actions · Combat positions, routes and contact.

[engine/battlefield.py:500](../../../engine/battlefield.py#L500) · [engine/effects.py:182](../../../engine/effects.py#L182) · [engine/combat.py:1514](../../../engine/combat.py#L1514)

<a id="pick-089"></a>

## 89. What You Spare

Cleric · Discipline Domain · Starting class perk

Once per fight, when your weapon would defeat a living foe, you can pull the blow and leave them standing with one health. Give an ally within reach a barrier that absorbs as much damage as you held back.

**Registration.** `set-cleric-discipline-domain.04` · families healer, guardian · tags mercy, barrier.

**Bounded extension.** The damage pipeline already supports a one-health floor and an absorbing shield. Normal hit resolution knows its source and victim. At a lethal weapon hit let the owner spend the fight use, select an ally within reach and transfer the withheld damage. Define whether lethal overkill counts and apply the floor before death and kill triggers.

**Decision before shipping.** For a foe on 5 health struck for 12 after mitigation, I recommend 4 damage to the foe and a barrier of 8. That counts the damage the attacker actually gives up. Counting only health spared would yield a barrier of 1 on every qualifying blow. Test overkill and chaining before setting any cap.

**Acceptance test.** Against a foe at 12 HP, a 12-point hit leaves 1 HP and awards 1 shield. Declining spends nothing and a second lethal hit cannot award a second shield that fight.

**Related work.** Timing, reactions and interrupted actions.

[engine/damage.py:470](../../../engine/damage.py#L470) · [engine/damage.py:481](../../../engine/damage.py#L481) · [engine/damage.py:211](../../../engine/damage.py#L211) · [engine/battlefield.py:271](../../../engine/battlefield.py#L271)

<a id="pick-092"></a>

## 92. Give Ground

Rogue · Swashbuckler · Starting class perk

Once per round, when a melee attack hits you, you can take one step back onto open ground to halve the damage. Your attacker can follow you for free.

**Registration.** `set-rogue-swashbuckler.07` · families rogue, warrior · tags retreat, defense, melee.

**Bounded extension.** Retreat and pursuit already inspect adjacent routes. Ordinary pursuit only offers it to fast enemies. Incoming damage has a mitigation stage. On a successful melee hit, offer a free legal retreat once per round, halve the blow on commitment and offer this attacker a free follow even at ordinary pace. Do not grant unrelated parting blows.

**Acceptance test.** A normal-paced ogre follows the defender's chosen retreat after a 10-point hit becomes 5. A second hit in that round stays at full damage.

**Related work.** Timing, reactions and interrupted actions · Combat positions, routes and contact.

[engine/combat.py:2984](../../../engine/combat.py#L2984) · [engine/ways.py:223](../../../engine/ways.py#L223) · [engine/ways.py:228](../../../engine/ways.py#L228) · [engine/damage.py:103](../../../engine/damage.py#L103)

<a id="pick-106"></a>

## 106. Fruit of the Wound

Druid · Circle of Spores · Starting class perk

Once per fight, when you wound a living creature with a melee hit, you can grow a mushroom on the wound. Pluck its cap on your next turn to heal yourself for the same amount of damage that hit dealt.

**Registration.** `set-druid-circle-of-spores.07` · families druid, necromancer · tags melee, healing.

**Bounded extension.** The hit callback receives actual damage, vampiric effects already heal from a wound, and marks can survive to the next turn. Store the living target and actual melee damage once per fight. On the druid's next turn offer plucking in reach and expire the mark on use or when the opportunity passes.

**Acceptance test.** Deal 9 actual damage through armor. On the next turn pluck the cap to recover up to 9 missing HP. A miss creates no cap, and an abandoned cap expires.

[engine/combat_perks.py:191](../../../engine/combat_perks.py#L191) · [engine/combat.py:2103](../../../engine/combat.py#L2103) · [engine/effects.py:49](../../../engine/effects.py#L49) · [engine/battlefield.py:271](../../../engine/battlefield.py#L271)
