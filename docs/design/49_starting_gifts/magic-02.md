# Spell ownership, linked effects and granted capabilities

[Implementation plan](../49_top_200_starting_gifts.md) · [All 200 by rank](index.md)

**Prerequisites.** Granted spell or capability, a source actor, the current recipients, and the original mana and duration rules.

**First delivery.** Start with lending a finite spell grant. Preserve the payer, rank and caster separately, then resolve linked recipients through their own defenses. For remote requests record who consents and when the benefit is spent.

<a id="pick-105"></a>

## 105. Edge of Silence

Warlock · Hexblade · Active ability

When you take this gift, choose a blade and bind it to your patron. Whenever you draw it, choose one sound. For a minute, that sound can't travel across its edge. Hold the blade between a ringing bell and a sentry, and the sentry can hear your voice but can't hear that bell.

**Registration.** `set-warlock-hexblade.04` · families warlock, warrior · tags weapon, silence, sound.

**New world rules.** Blade equipment has an identity and can be equipped. The hearing system distributes speech to people present, and camp alarms can trigger combat. Bind an actual blade, identify the chosen ongoing sound, and represent which listeners lie across its edge. Alarm events and speech must both honor directional filtering for one minute.

**Acceptance test.** Put the blade between a bell and a sentry. The sentry misses that bell, hears a shouted order, and hears the bell again when it moves to their side.

**Related work.** Objects, equipment and custody · Timing, reactions and interrupted actions · Perception, evidence and world history.

[engine/equipment.py:43](../../../engine/equipment.py#L43) · [engine/presence.py:38](../../../engine/presence.py#L38) · [scenes/camp_actions.py:336](../../../scenes/camp_actions.py#L336)

<a id="pick-108"></a>

## 108. Write It on the Hinge

Cleric · Arcana Domain · Active ability · Cooldown of 1 game day

For eight mana, trace a healing prayer on an ordinary hinge. The first person to open the door or lift the lid before dawn receives a Rank I Mend. To put a different spell on the hinge, choose one you know and pay its usual cost instead. It takes effect on the opener.

**Registration.** `set-cleric-arcana-domain.04` · families healer, mage · tags spell, trigger.

**New world rules.** Rank I Mend has an engine-defined heal, and combat spells have distinct effects, criteria and costs. Field spells use a separate dispatch path. Arm a specific hinge until dawn, charge 8 mana for Mend or the replacement spell's own cost, and consume it on its first opener. The any-known-spell promise needs defined field outcomes for summons, areas and spells with other target requirements.

**Decision before shipping.** A creature-targeted spell affects the opener, who does not learn it. Decide the legal release for each other spell form. I recommend anchoring an area or summon at the hinge and validating the remaining targets when inscribing it. Show what will happen before mana is paid.

**Acceptance test.** A wounded stranger opens the inscribed door: it heals once at Rank I strength. Test a non-healing spell with its actual cost and an area spell when no fight exists.

**Related work.** Objects, equipment and custody.

[engine/healing.py:30](../../../engine/healing.py#L30) · [engine/healing.py:89](../../../engine/healing.py#L89) · [scenes/field_actions.py:66](../../../scenes/field_actions.py#L66) · [engine/combat.py:2571](../../../engine/combat.py#L2571)

<a id="pick-146"></a>

## 146. A Spell's Handwriting

Cleric · Arcana Domain · Starting class perk

Once you have watched someone cast, you recognize their active magic by sight. Touching a magical object tells you whether they cast any spell still on it.

**Registration.** `set-cleric-arcana-domain.03` · families healer, mage · tags spell, identification.

**Shared system.** Combat facts record the caster and move. Ground effects can retain the caster. Enchanted items carry their own effects. Attach stable caster provenance to each ongoing spell on an entity or object, record who witnessed the cast, and let only that observer identify the matching caster.

**Acceptance test.** Two casters use identically named spells on one item. An observer who saw only one caster correctly identifies only that contribution.

**Related work.** Perception, evidence and world history.

[engine/facts.py:94](../../../engine/facts.py#L94) · [engine/spellcraft.py:872](../../../engine/spellcraft.py#L872) · [engine/enchanting.py:136](../../../engine/enchanting.py#L136)

<a id="pick-166"></a>

## 166. Enough for One Journey

Cleric · Peace Domain · Active ability · Cooldown of 1 game day

Split one traveler's ration among travelers willing to share their supplies. Up to six can eat their fill. Until sunset, everyone who ate can understand each of the others.

**Registration.** `set-cleric-peace-domain.05` · families healer, leader · tags food, language.

**Shared system.** Inventory consumes a chosen good, food reduces hunger, and the clock can find a time-of-day boundary. Speech profiles include Common fluency. Spend one ration, feed up to six consenting sharers, then grant only this group mutual comprehension until sunset. NPC hunger and actual language comprehension need rules for all recipient types.

**Acceptance test.** Six participants eat from one ration. A seventh stays hungry, and a guest loses the shared understanding at sunset.

[engine/inventory.py:252](../../../engine/inventory.py#L252) · [engine/needs.py:62](../../../engine/needs.py#L62) · [engine/clock.py:55](../../../engine/clock.py#L55) · [engine/voice_profile.py:132](../../../engine/voice_profile.py#L132)

<a id="pick-190"></a>

## 190. Ghost Edge

Rogue · Phantom · Active ability

As you attack, you can turn your weapon ghostly. It passes through armor, but your target's Ward still protects them. It can even strike a creature without a solid body. If you hit one, you can make it solid until your next turn.

**Registration.** `set-rogue-phantom.07` · families rogue, necromancer · tags weapon, ward, incorporeal.

**Shared system.** Mitigation already selects Ward or armor. Ghost is a real spectral-family creature, but that family grants drain and fear immunity, while Phantom separately phases one hit. Add a material or incorporeal state and a temporary solidity visible to everyone's attacks. Allow a weapon hit to select Ward without inheriting unrelated spell bonuses.

**Acceptance test.** Against a high-armor, low-Ward ghost, hit using Ward, choose solidity, and let a physical ally strike before the rogue's next turn. A skeleton stays distinct.

[engine/combat.py:1356](../../../engine/combat.py#L1356) · [engine/combat.py:1836](../../../engine/combat.py#L1836) · [data/world/families.yaml:138](../../../data/world/families.yaml#L138) · [data/world/bestiary.yaml:4440](../../../data/world/bestiary.yaml#L4440)

<a id="pick-200"></a>

## 200. Answer a Prayer

Sorcerer · Divine Soul · Active ability · Starts at rank I

Learn the healing spell Mend. Touch one willing person to bless them. If they need healing before your next rest, they can speak your name. You feel their need and can immediately cast Mend on them from any distance for its usual mana cost. Calling your name uses up the blessing.

**Registration.** `set-sorcerer-divine-soul.03` · families mage, healer · tags healing, distance, blessing.

**Shared system.** Mend is an actual heal form and normal casts charge mana. The world also resolves ranked out-of-fight healing, and rest is a typed event. Grant the Mend line. Save the consenting recipient, route their single plea to the right caster anywhere, and allow an immediate paid heal across locations or fight boundaries. Consume the blessing on the call even if the caster declines.

**Acceptance test.** A distant ally calls while the caster lacks mana. The ally receives no free healing and cannot call again. With mana available a fresh blessing pays and heals once.

**Related work.** Companions, doubles and independent bodies.

[engine/healing.py:89](../../../engine/healing.py#L89) · [engine/combat.py:2680](../../../engine/combat.py#L2680) · [scenes/world.py:4648](../../../scenes/world.py#L4648) · [engine/domain_events.py:655](../../../engine/domain_events.py#L655)
