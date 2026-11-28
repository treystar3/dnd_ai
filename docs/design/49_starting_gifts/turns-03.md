# Timing, reactions and interrupted actions

[Implementation plan](../49_top_200_starting_gifts.md) · [All 200 by rank](index.md)

**Prerequisites.** Ordinary fight intents, actor IDs, saved fight state and deterministic preview.

**First delivery.** Start with a pending attack and one consenting interruption. Keep the interrupted action, remaining movement, actor and cost. Test two reactions to the same event and a save before answering. World triggers also need a verifiable event.

<a id="pick-137"></a>

## 137. Spirit Link Totem

Warcraft Shaman · Restoration · Active ability · Cooldown of 1 game day

Shape a totem of pale light between your hands and plant it. For three rounds, creatures who choose to stay within five paces of it share equally in any damage one of them would take.

**Registration.** `set-warcraft-shaman-restoration.02` · families druid, healer · tags totem, damage_sharing, allies.

**Shared system.** The summon catalogue has a stationary totem. Existing damage sharing passes a fraction of harm to another fighter under a recursion guard. Plant a three-round zone, track willing members as they enter, leave or opt out, then split each incoming damage event once among the current group. Define defenses, integer remainders and overlapping links explicitly.

**Acceptance test.** With three consenting allies in range, distribute 12 damage as 4 each. One leaves before the next hit: split it between the remaining two, with no recursive distribution.

**Related work.** Spell ownership, linked effects and granted capabilities.

[data/rules/summons.yaml:33](../../../data/rules/summons.yaml#L33) · [engine/summons.py:198](../../../engine/summons.py#L198) · [engine/combat_perks.py:347](../../../engine/combat_perks.py#L347) · [engine/damage.py:706](../../../engine/damage.py#L706)

<a id="pick-140"></a>

## 140. Swallow a Spell

Sorcerer · Spellfire Sorcery · Active ability · Once per fight

When a spell is aimed at you alone or at just one person beside you, you can swallow it before it hits. You can swallow an ordinary Rank I spell, or a higher rank once you can cast spells of that rank. On your next turn you lose your move. Spend your action that turn to send the spell at a new target with its original power, or let it fade.

**Registration.** `set-sorcerer-spellfire-sorcery.07` · families mage · tags spell, absorb, redirect.

**Shared system.** Spells have rank and named flags, and charged casts save a pending release. Spellmirror returns a share of damage to the striker. Intercept a single-target spell before landing, on self or an adjacent ally. Preserve the original caster's power, exact form and rider. Enforce the swallower's rank limit and next-turn move/action costs, then retarget or expire without recasting it twice.

**Acceptance test.** Catch a legal Rank I spell aimed at an ally, then release it at a new defender on the next turn. Keep the source spell's power, apply the new target's defenses and prevent a normal move that turn.

**Related work.** Spell ownership, linked effects and granted capabilities.

[engine/spells.py:40](../../../engine/spells.py#L40) · [engine/spells.py:86](../../../engine/spells.py#L86) · [engine/spellcraft.py:1093](../../../engine/spellcraft.py#L1093) · [engine/spellcraft.py:1109](../../../engine/spellcraft.py#L1109) · [engine/damage.py:541](../../../engine/damage.py#L541)

<a id="pick-154"></a>

## 154. Cut In

Bard · College of Dance · Starting class perk

Once per round, when one creature moves to strike another and both are within five paces of you, you can step between them before the blow. You can also trade places with either one if they agree. Trade with the defender and the blow comes at you. Trade with the attacker and they still swing at their original target if it’s in reach.

**Registration.** `set-bard-college-of-dance.01` · families bard, monk · tags interception, swap.

**Shared system.** The engine can interpose in the same area and exchange fighter positions and engagements in Soul Swap. Add a before-strike window when two nearby creatures close, with an optional willing swap, preserving the incoming blow's ordering, direction, and once-per-round use.

**Decision before shipping.** The reading draft lets either participant trade with the interposer. If the interposer replaces the defender, the pending attack is aimed at the interposer and still rolls normally. Confirm this target rule, including how reach is rechecked if the attacker swaps.

**Acceptance test.** Two foes close in the same round. Swap with the first willing target before damage and deny a second reaction.

**Related work.** Combat positions, routes and contact.

[engine/combat.py:3698](../../../engine/combat.py#L3698) · [engine/movement.py:228](../../../engine/movement.py#L228) · [engine/battlefield.py:441](../../../engine/battlefield.py#L441)

<a id="pick-158"></a>

## 158. Tell the Ending First

Bard · College of Lore · Starting class perk

Once per fight, when you see a foe winding up for an attack, you can call out where it will land. Everyone who hears your warning can immediately take one step out of its path.

**Registration.** `set-bard-college-of-lore.08` · families bard, mage · tags windup, warning.

**Shared system.** The ground pane already reads who a windup targets, when it lands, who covers them, and whether a move can evade it. At windup, offer one real immediate step to each hearing creature, including foes if eligible. Resolve choices and movement costs before the blow and never offer a second trigger that fight.

**Acceptance test.** Two allies hear the warning and one declines to move. The one who stepped changes position before resolution and the other's exposure stays unchanged.

[engine/combat.py:3639](../../../engine/combat.py#L3639) · [engine/ground.py:12](../../../engine/ground.py#L12) · [engine/ways.py:193](../../../engine/ways.py#L193)

<a id="pick-170"></a>

## 170. The Thought That Eats

Warlock · Great Old One Patron · Active ability · Cooldown of 1 game day

When you see a creature using a weapon, casting a spell or working a mechanism, give it a glimpse of your patron's mind. If it fails its Resolve roll, it forgets how to use that weapon, spell or mechanism for three rounds. You lose that same knowledge for three rounds.

**Registration.** `set-warlock-great-old-one-patron.05` · families warlock · tags memory, weapon, sacrifice.

**Shared system.** Weapons and moves have identities, combat actions record what was used, and hostile effects can be resisted. Catch an observed use, bind both participants to that exact weapon, spell or mechanism, and enforce their three-round lockout on every relevant action path, including use of world mechanisms.

**Acceptance test.** Block one named spell. The caster and target can still use a different spell of the same element, and both recover the blocked spell after three rounds.

**Related work.** Spell ownership, linked effects and granted capabilities.

[engine/facts.py:94](../../../engine/facts.py#L94) · [engine/combat.py:2277](../../../engine/combat.py#L2277) · [engine/combat.py:2332](../../../engine/combat.py#L2332) · [engine/act.py:987](../../../engine/act.py#L987)

<a id="pick-175"></a>

## 175. One More Deed

Warlock · Celestial Patron · Active ability · Once per fight

Let another living creature you can see take an action right now. In exchange, you give up your next action. You can grant this action just as a wound drops them to zero health. If they use it to heal themselves, they stay on their feet.

**Registration.** `set-warlock-celestial-patron.08` · families warlock, healer · tags action, transfer, fallen.

**Shared system.** Damage settlement already has lethal-hit floors and deferred action settlement. Actors have ordered turns and healing moves. Transfer one owed action across actors and suspend a lethal wound while the recipient chooses. If they heal themselves, resolve survival before fall, credit, or victory, and debit the donor exactly once.

**Acceptance test.** At zero HP choose self-healing, then repeat from the same setup with an attack. Only the former saves the recipient, while both cost the donor's next action.

[engine/damage.py:398](../../../engine/damage.py#L398) · [engine/combat.py:1766](../../../engine/combat.py#L1766) · [engine/combat.py:3886](../../../engine/combat.py#L3886) · [engine/healing.py:89](../../../engine/healing.py#L89)

<a id="pick-179"></a>

## 179. Hold the Moment

Sorcerer · Clockwork Sorcery · Active ability · Cooldown of 1 game day

Touch a creature to freeze it in time for up to a minute. It can neither act nor be harmed, and you can release it whenever you like. An unwilling creature can resist with Resolve when you touch it and again at the end of each of its turns.

**Registration.** `set-sorcerer-clockwork-sorcery.10` · families mage · tags stasis, protection, resolve.

**Shared system.** Petrify already prevents action and damage in combat, with boss immunity in its existing rule. The engine can roll Resolve. Use a distinct timed stasis. Include voluntary targets, repeated end-of-turn saves after a skipped turn, caster release, field-time expiry and explicit boss policy. Preserve protection across incoming harm paths.

**Acceptance test.** A hostile fails the touch save and later succeeds on an end-turn save while unable to act. The next blow harms normally. A willing ally need not resist.

**Related work.** Spell ownership, linked effects and granted capabilities.

[data/rules/spellcraft.yaml:835](../../../data/rules/spellcraft.yaml#L835) · [engine/damage.py:98](../../../engine/damage.py#L98) · [engine/combat.py:3409](../../../engine/combat.py#L3409) · [engine/combat.py:2277](../../../engine/combat.py#L2277)

<a id="pick-183"></a>

## 183. Break Their Hold

Warcraft Priest · Class-wide gifts · Active ability · Cooldown of 1 game day

Touch someone under another creature's control. They can act freely on their next turn. If they use that turn to defy an order their controller gave them, they can roll Resolve to break free for good.

**Registration.** `set-warcraft-priest-class-wide.05` · families healer · tags mental_control, release, resolve.

**Shared system.** Dominate and Dread Regent can turn foes and restore their allegiance. Orders already have several mechanical verbs. Keep the controller and specific order with the control effect, suspend it for one turn, then evaluate a chosen act of defiance for a permanent release roll. Restore only the original unexpired control on failure.

**Acceptance test.** Free two controlled creatures. Only the one who defies the order rolls to end control. The other's control resumes if it still has time.

**Related work.** Spell ownership, linked effects and granted capabilities.

[engine/combat_perks.py:912](../../../engine/combat_perks.py#L912) · [engine/combat_perks.py:938](../../../engine/combat_perks.py#L938) · [engine/combat.py:3748](../../../engine/combat.py#L3748)
