# Other bounded extensions

[Implementation plan](../49_top_200_starting_gifts.md) · [All 200 by rank](index.md)

**Prerequisites.** The tagged creation path proven by the pilots. Each card names a specific existing resolver.

**First delivery.** Batch cards that share a resolver. Start with successful maneuvers, elemental hits or wounded allies. Add an ordinary miss, ineligible target and second actor to the tests before increasing offer weights.

<a id="pick-123"></a>

## 123. Atonement

Warcraft Priest · Discipline · Active ability · Once per fight

Touch a willing ally to mark them for three rounds. Each turn, the first wound you inflict heals your ally for half the damage you dealt.

**Registration.** `set-warcraft-priest-discipline.01` · families healer, guardian · tags mark, damage, healing.

**Bounded extension.** Post-hit hooks already see the source and actual health lost. Several existing effects heal another fighter from damage, and source/target marks can be saved. Bind the chosen willing ally for three rounds and heal half the first wound per owner turn. Use a single mark and track the turn even across multi-hit attacks. Specify what qualifying damage over time means.

**Acceptance test.** Mark an injured ally. A miss followed by 8 and 4 damage in one turn heals 4. The next turn's first wound can heal them again.

**Related work.** Spell ownership, linked effects and granted capabilities.

[engine/combat_perks.py:191](../../../engine/combat_perks.py#L191) · [engine/spellcraft.py:471](../../../engine/spellcraft.py#L471) · [engine/effects.py:49](../../../engine/effects.py#L49) · [engine/combat_perks.py:644](../../../engine/combat_perks.py#L644)

<a id="pick-129"></a>

## 129. Fangs for Magic

Ranger · Demon Hunter · Active ability · Once per fight

Try to bite a foe within reach with your usual melee attack roll. If you hit, choose one magical benefit the foe has now. They lose it and you gain it for the time it has left.

**Registration.** `set-ranger-demon-hunter.05` · families ranger, warlock · tags dispel, theft, bite.

**Bounded extension.** Purge already removes a buff, and the effect store can remove a buff intact and place its data on another fighter. Ordinary attacks already determine hits. Select one eligible magical enhancement on a melee bite that lands, transfer its remaining benefit and time, and handle owner-sensitive fields and collisions. Exclude physical stances and other ineligible effects.

**Acceptance test.** Hit a foe carrying a magical two-turn buff and a physical stance. The buff changes owner without refreshing, the stance stays, and a missed bite steals nothing.

**Related work.** Spell ownership, linked effects and granted capabilities.

[engine/spellcraft.py:503](../../../engine/spellcraft.py#L503) · [engine/effects.py:270](../../../engine/effects.py#L270) · [engine/effects.py:285](../../../engine/effects.py#L285) · [engine/combat.py:2367](../../../engine/combat.py#L2367)

<a id="pick-148"></a>

## 148. Second Mind

Sorcerer · Aberrant Sorcery · Starting class perk · Starts at rank I

Learn a Charged spell that strikes one foe with psychic force. Once per fight, start charging it and let your second mind take over. Pick the foe at the start of your next turn as the spell goes off. You still have your action.

**Registration.** `set-sorcerer-aberrant-sorcery.02` · families mage, warlock · tags charged, psychic, action.

**Bounded extension.** Charged already pays at windup, survives save/load and releases at the start of the next turn. That release normally spends the turn. A creation perk should grant one eligible Charged attack, let its owner select the foe at release, and preserve the normal action once a fight. Psychic can describe untyped magic. A new wheel element would change the design. Supply the new target through the real player’s intent. Read-only turn previews must never choose the target or spend the extra action.

**Acceptance test.** After the original foe leaves, pick a different live foe at release and perform a normal action. Mana is paid once.

**Related work.** Timing, reactions and interrupted actions · Combat positions, routes and contact · Spell ownership, linked effects and granted capabilities.

[engine/spellcraft.py:1093](../../../engine/spellcraft.py#L1093) · [engine/spellcraft.py:1109](../../../engine/spellcraft.py#L1109) · [engine/combat.py:3395](../../../engine/combat.py#L3395) · [data/rules/elements.yaml:70](../../../data/rules/elements.yaml#L70) · [engine/combat.py:4009](../../../engine/combat.py#L4009)

<a id="pick-167"></a>

## 167. Moonblade

Sorcerer · Lunar Sorcery · Active ability

Call a crescent blade of moonlight into your hand. Wield it as a sword using your spell accuracy. When you hit, you can let it wax into a round shield. The shield halves the damage from the next weapon hit you take, then wanes back into the blade.

**Registration.** `set-sorcerer-lunar-sorcery.01` · families mage · tags weapon, shield, lunar.

**Bounded extension.** Weapon attacks, spell-powered melee channeling, incoming damage hooks and fighter counters exist. Define one conjured weapon with spell accuracy and a player's on-hit choice to change form. In shield form it halves the next weapon hit, consumes itself, and returns to blade form.

**Acceptance test.** After a hit, choose the shield. A spell leaves it armed. The next weapon hit is halved and the following weapon hit lands normally.

**Related work.** Spell ownership, linked effects and granted capabilities.

[engine/combat.py:1241](../../../engine/combat.py#L1241) · [engine/combat.py:2741](../../../engine/combat.py#L2741) · [engine/combat_perks.py:347](../../../engine/combat_perks.py#L347)

<a id="pick-177"></a>

## 177. The Blade Remembers

Fighter · Sorrow Knight · Starting class perk

Once per fight, you can step in front of a weapon hit meant for a companion beside you. The next time you hit that attacker, add the damage you took from the blow to the damage you deal.

**Registration.** `set-fighter-sorrow-knight.02` · families warrior, guardian · tags interception, retaliation.

**Bounded extension.** Same-zone interposition redirects attacks and the damage pipeline reports HP actually lost. The fight stores temporary counters and effect owners. Intercept a qualifying weapon hit for a nearby companion. Store actual loss and original attacker together, add that amount once on the owner's next hit against that attacker, then clear it.

**Acceptance test.** Intercept a blow of 30 reduced to 8 HP lost. Hitting a different enemy leaves the debt intact. Striking the original attacker consumes exactly 8.

**Related work.** Timing, reactions and interrupted actions.

[engine/combat.py:3511](../../../engine/combat.py#L3511) · [engine/combat.py:3698](../../../engine/combat.py#L3698) · [engine/combat_perks.py:379](../../../engine/combat_perks.py#L379) · [engine/combat_perks.py:191](../../../engine/combat_perks.py#L191)

<a id="pick-199"></a>

## 199. The Dragon Takes a Breath

Monk · Way of the Ascendant Dragon · Starting class perk

Once per fight, open your mouth just as fire, frost or lightning would hit you. Take half the damage and hold the rest in your lungs. Before your next turn ends, you can breathe it out at one creature within five paces, dealing as much damage as you held.

**Registration.** `set-monk-way-of-the-ascendant-dragon.09` · families monk, mage · tags elements, absorption, retaliation.

**Bounded extension.** Incoming hits carry an element and pass through ordered mitigation and resistance. Temporary combat effects can hold a stored amount until a later action. Offer a once-per-fight interception of fire, cold or lightning, record the integer actually prevented, and discharge it once at a valid nearby target by the end of the owner's next turn. Define resistance and rounding exactly once at each end. Read the incoming damage event’s element, including elemental hazards that can actually hit the monk.

**Acceptance test.** With 20 eligible damage left at the split, take 10 and store 10. A second hit cannot refill it. The breath starts from 10 and vanishes unused at the deadline.

**Related work.** Timing, reactions and interrupted actions · Spell ownership, linked effects and granted capabilities.

[engine/damage.py:103](../../../engine/damage.py#L103) · [engine/damage.py:111](../../../engine/damage.py#L111) · [engine/effects.py:48](../../../engine/effects.py#L48) · [data/rules/elements.yaml:16](../../../data/rules/elements.yaml#L16) · [engine/spellcraft.py:996](../../../engine/spellcraft.py#L996)
