# Spell ownership, linked effects and granted capabilities

[Implementation plan](../49_top_200_starting_gifts.md) · [All 200 by rank](index.md)

**Prerequisites.** Granted spell or capability, a source actor, the current recipients, and the original mana and duration rules.

**First delivery.** Start with lending a finite spell grant. Preserve the payer, rank and caster separately, then resolve linked recipients through their own defenses. For remote requests record who consents and when the benefit is spent.

<a id="pick-028"></a>

## 28. The Quiet Caster

Sorcerer · Aberrant Sorcery · Starting class perk

Learn a Rank I spell of your choice. You can cast all your spells without speaking or moving your hands. Once per fight, you can cast from hiding and keep your position secret.

**Registration.** `set-sorcerer-aberrant-sorcery.10` · families mage, warlock · tags casting, stealth, silence.

**Shared system.** Spell ranks and access checks exist. Attacking from hiding already records that the attacker’s location can be exposed. Grant the chosen Rank I spell at creation. Give spells enforceable voice/gesture requirements in situations where those matter, and an owner-specific once-per-fight exception to revealing the caster’s position.

**Acceptance test.** Cast from hiding while unable to speak or gesture. Bystanders can perceive the effect, yet the first cast keeps its origin secret; a later cast uses the usual reveal rule.

[engine/spells.py:178](../../../engine/spells.py#L178) · [engine/combat.py:1824](../../../engine/combat.py#L1824) · [engine/movement.py:307](../../../engine/movement.py#L307) · [character/creation.py:46](../../../character/creation.py#L46)

<a id="pick-030"></a>

## 30. Spellthread

Sorcerer · Spellfire Sorcery · Active ability

Once per fight, join two creatures within ten paces of you with a bright thread. The next spell anyone aims at just one of them travels along the thread and reaches both. Work out the spell's effect on each creature separately. The thread snaps when it carries a spell or after one minute.

**Registration.** `set-sorcerer-spellfire-sorcery.09` · families mage · tags spell, link, targeting.

**Shared system.** Spell dispatch selects recipients and computes form, cost and effect. One fight can already hold multiple distinct targets. Store a time-limited pair and intercept the next single-target spell from any caster. Keep its source, pay and trigger once, and resolve the second recipient’s own resistance, healing or immunity. Area spells must leave the link intact.

**Acceptance test.** Link an ally and a resistant foe. An area spell leaves the thread intact. A later single-target spell costs its caster once, resolves both recipients independently, and consumes the link once.

[engine/spellcraft.py:86](../../../engine/spellcraft.py#L86) · [engine/combat.py:2571](../../../engine/combat.py#L2571) · [engine/healing.py:94](../../../engine/healing.py#L94) · [engine/clock.py:9](../../../engine/clock.py#L9)

<a id="pick-036"></a>

## 36. Lend Your Flame

Sorcerer · Spellfire Sorcery · Active ability · Cooldown of 1 game day

Choose a spell you know or the basic Mend spell. Pay its mana cost and put the spell in a willing person's palm. Before your next rest, they can cast it once using your power. They choose the target and sustain the spell.

**Registration.** `set-sorcerer-spellfire-sorcery.01` · families mage · tags spell, sharing, healing.

**Shared system.** Mend resolves normally, and charged spells already persist paid-for move and target data on their caster. Store the donor’s paid spell, including its power, on a willing recipient. On use let the recipient aim, own any ongoing channel and expend the grant once; donor rest expires the grant separately from the daily recharge.

**Acceptance test.** A low-power ally receives a high-power charged spell, runs out of mana, chooses a new target and is interrupted while sustaining it. No mana is charged twice; a second cast fails.

[engine/healing.py:89](../../../engine/healing.py#L89) · [engine/spellcraft.py:1097](../../../engine/spellcraft.py#L1097) · [engine/combat.py:2574](../../../engine/combat.py#L2574)

<a id="pick-048"></a>

## 48. Call My Name

Warlock · Celestial Patron · Active ability · Cooldown of 1 game day

Touch a willing person. Once before your next rest, they can speak your name to call you to their side. You hear the call from any distance and can step straight to them.

**Registration.** `set-warlock-celestial-patron.01` · families warlock, healer · tags teleport, rescue, ally.

**Shared system.** Word of Recall relocates the caster to a known town. Speech and summons currently use explicit actors, locations and hearers. Persist a willing caller’s token with both identities until the caster’s next rest. Support an actual distant invocation and the caster’s choice of arrival, including a dungeon or road. Prevent double redemption and move the intended character only.

**Acceptance test.** Grant the token in town, then travel to a dungeon. The caller invokes from town, the caster can accept and arrive at that caller, and a second invocation fails.

**Related work.** Public identity, agreements and social choices · Companions, doubles and independent bodies.

[scenes/field_actions.py:924](../../../scenes/field_actions.py#L924) · [tools/sim/field_functions_test.py:341](../../../tools/sim/field_functions_test.py#L341) · [engine/presence.py:38](../../../engine/presence.py#L38)

<a id="pick-063"></a>

## 63. A Breath to Spare

Warlock · Fathomless · Starting class perk

You can breathe underwater. Touch someone and lend them that gift until you reclaim it. While they have it, you need air as usual.

**Registration.** `set-warlock-fathomless.02` · families warlock · tags underwater, breathing, ally.

**Shared system.** Water breathing is a recognized capability and already bypasses ordinary breath limits during an adjudicated physical feat. Track a reclaimable, exclusive loan identified by donor and recipient. Every capability query for either actor must see the transfer, including an NPC recipient; suppress only the gift’s own contribution.

**Acceptance test.** Underwater, lend the gift to an ally. The ally can breathe and the donor needs air; reclaim it and their roles reverse. Independent water breathing from another source survives.

[data/rules/body.yaml:75](../../../data/rules/body.yaml#L75) · [engine/body.py:130](../../../engine/body.py#L130) · [engine/ruling.py:91](../../../engine/ruling.py#L91)

<a id="pick-066"></a>

## 66. The Unruly Spark

Barbarian · Path of Wild Magic · Active ability · Cooldown of 1 game day

Touch a magical effect within reach while it's still active. Its creator loses control of it for one round. During that round, you can make one choice the creator could normally make.

**Registration.** `set-barbarian-path-of-wild-magic.10` · families berserker, mage · tags magic, commandeer.

**Shared system.** Ongoing effects know their source, target and duration. Some charged casts already have a fixed pending target and release procedure. Enumerate the choices each ongoing effect actually gives its creator, temporarily hand off only that choice, and restore control next round. Automatic effects must not acquire an invented control just because they can be touched.

**Acceptance test.** Seize a steerable effect and make one legal redirection. The original caster cannot also steer it that round; touching a fixed damage-over-time effect grants no targeting decision.

**Related work.** Timing, reactions and interrupted actions.

[engine/effects.py:48](../../../engine/effects.py#L48) · [engine/spellcraft.py:1097](../../../engine/spellcraft.py#L1097) · [engine/summons.py:198](../../../engine/summons.py#L198)

<a id="pick-088"></a>

## 88. A Hunter's Mercy

Ranger · Hunter · Starting class perk

When your weapon would bring a living quarry to zero health, you may leave it unconscious and breathing. It wakes after an hour or when healed.

**Registration.** `set-ranger-hunter.08` · families ranger · tags quarry, capture, mercy.

**Shared system.** A quarry mark can identify a foe. A surrendering enemy can survive lethal damage and be spared after combat. Offer nonlethal intent on the weapon hit, identify living quarry without requiring a second starting gift, and persist a healable unconscious individual for an hour. Defeat, loot and kill credit must respect survival.

**Acceptance test.** Subdue a marked living opponent, end the fight and heal them thirty minutes later. They wake alive and never generated a corpse or kill deed.

**Related work.** Timing, reactions and interrupted actions.

[engine/combat_perks.py:128](../../../engine/combat_perks.py#L128) · [engine/damage.py:470](../../../engine/damage.py#L470) · [scenes/arc_actions.py:52](../../../scenes/arc_actions.py#L52)

<a id="pick-090"></a>

## 90. Mind Duel

Rogue · Soulknife · Active ability

Form a blade of thought in an empty hand for free. Stab with it or throw it up to 10 paces. It hits as hard as a dagger at your level, and the target's ward can soften the blow. On a hit, you can leave the point in the foe's thoughts. If they attack one of your allies before your next turn, they lose the same amount of health a second time. The point then fades. You can mark one foe at a time.

**Registration.** `set-rogue-soulknife.10` · families rogue, monk · tags psychic, mark, protection.

**Shared system.** Weapons distinguish hands, melee and ranged reach, and magical damage can meet ward. Combat effects already remember source and target. Produce a free thought blade that checks an empty hand and uses level-appropriate dagger power in either mode. Keep one mark containing actual HP lost, trigger it once on that foe attacking an ally, and clear it before the owner's next turn.

**Acceptance test.** Throw with one empty hand, deal 6 actual HP through ward, then have the target attack an ally twice. Only the first attack costs it 6 HP.

[engine/equipment.py:23](../../../engine/equipment.py#L23) · [engine/combat.py:1362](../../../engine/combat.py#L1362) · [engine/combat.py:2367](../../../engine/combat.py#L2367) · [engine/effects.py:49](../../../engine/effects.py#L49)
