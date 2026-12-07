# Timing, reactions and interrupted actions

[Implementation plan](../49_top_200_starting_gifts.md) · [All 200 by rank](index.md)

**Prerequisites.** Ordinary fight intents, actor IDs, saved fight state and deterministic preview.

**First delivery.** Start with a pending attack and one consenting interruption. Keep the interrupted action, remaining movement, actor and cost. Test two reactions to the same event and a save before answering. World triggers also need a verifiable event.

<a id="pick-002"></a>

## 2. Contingency

Rogue · Mastermind · Active ability

Set aside one item you carry and name the moment you're saving it for. The first time that happens before your next rest, use the item on the spot without spending an action.

**Registration.** `set-rogue-mastermind.04` · families rogue, leader · tags item, preparation, reaction.

**New world rules.** Combat can validate and use an item, and the fight service can save a round in progress. Save the particular item, owner and agreed trigger. Introduce an interrupt that can use it through the normal item path in a fight or in the world, without consuming a second action. For the literal open-ended rule, turn the player’s event into a verifiable condition and tell them before arming it if the world cannot observe it. A menu of authored triggers would be a smaller version.

**Acceptance test.** Prepare a healing item for when an ally falls. Reload before the fall. The first matching event uses one item immediately, later falls do nothing, and resting first expires it.

**Related work.** Objects, equipment and custody · Perception, evidence and world history.

[services/fight.py:750](../../../services/fight.py#L750) · [services/fight.py:762](../../../services/fight.py#L762) · [services/fight.py:396](../../../services/fight.py#L396) · [engine/domain_events.py:15](../../../engine/domain_events.py#L15)

<a id="pick-009"></a>

## 9. Bank a Beat

Sorcerer · Clockwork Sorcery · Active ability · Once per fight

Save your action this turn. You can take it later in the same fight, between any two actions or even between one step and the next as a creature moves.

**Registration.** `set-sorcerer-clockwork-sorcery.01` · families mage · tags action, reserve, interrupt.

**Shared system.** The fight has an explicit round order and movement resolves between zones. Ordinary turns execute in phases. Allow an actor to bank the action without skipping the turn’s upkeep, and resume play at legal boundaries, including during another creature’s move. Persist the pending choice and discard it when the encounter ends.

**Acceptance test.** Save an action, spend it between two parts of an enemy move, and end the fight. The enemy finishes only its remaining movement and the banked action cannot be used again.

**Related work.** Combat positions, routes and contact.

[engine/combat.py:3886](../../../engine/combat.py#L3886) · [engine/combat.py:3895](../../../engine/combat.py#L3895) · [services/fight.py:433](../../../services/fight.py#L433) · [services/fight.py:740](../../../services/fight.py#L740)

<a id="pick-013"></a>

## 13. Borrow Tomorrow's Arrow

Druid · Circle of the Stars · Starting class perk

When someone within ten paces misses a shot, offer to turn it into a hit. If they accept, their next successful shot before dawn misses instead. You can offer this once per fight.

**Registration.** `set-druid-circle-of-the-stars.10` · families druid · tags ranged-hit, trade.

**Shared system.** Weapon hits and misses have a common roll and a damage-resolution path. The campaign clock can compute dawn. Offer this once per fight, after a creature in range misses a shot and before its consequences. On consent record a debt against the shooter that flips exactly their next otherwise successful shot before dawn, even across fights.

**Acceptance test.** A converted miss deals normal hit damage. A later natural miss leaves the debt intact, the next natural hit discharges it once, and sleeping past dawn lets unused debt expire.

**Related work.** Combat positions, routes and contact · Spell ownership, linked effects and granted capabilities.

[engine/combat.py:1276](../../../engine/combat.py#L1276) · [engine/combat.py:1638](../../../engine/combat.py#L1638) · [engine/clock.py:55](../../../engine/clock.py#L55)

<a id="pick-015"></a>

## 15. Pick Your Moment

Rogue · Mastermind · Starting class perk

At the start of a fight, choose a foe you can see. You learn what they plan to do and who their target is. You can move your first turn to just before or just after their first turn, or give a willing companion that choice.

**Registration.** `set-rogue-mastermind.06` · families rogue, leader · tags initiative, prediction, ally.

**Shared system.** Turn order and a forward simulation already exist. Enemies select targets and actions when their turns execute. Commit the visible foe’s opening intent, reveal it, and move one willing actor’s first turn to the chosen side of that foe. Revalidate an impossible action without secretly rerolling the disclosed plan.

**Acceptance test.** Choose an ally to act just before the foe. The revealed attack still targets the stated victim if legal. The ally’s ordinary first turn is consumed and declining leaves the order intact.

[engine/combat.py:3442](../../../engine/combat.py#L3442) · [engine/combat.py:3895](../../../engine/combat.py#L3895) · [engine/combat.py:4009](../../../engine/combat.py#L4009) · [services/fight.py:521](../../../services/fight.py#L521)

<a id="pick-020"></a>

## 20. Blade Held Back

Fighter · Samurai · Starting class perk

When a weapon blow would wound a creature, you can stop with your weapon resting against them. If they move before your next turn, you can finish the blow or let them go. If they hold still, they take no damage.

**Registration.** `set-fighter-samurai.06` · families warrior, monk · tags weapon, mercy.

**Shared system.** A hit is resolved before HP changes, and separate damage stages already handle effects around a blow. Let the attacker defer the wound, saving its resolved value and participants. Watch the target’s next movement, offer cut or release, and expire the pending strike on the attacker’s turn without rerolling the original hit.

**Acceptance test.** Defer a would-be wound. The foe first stays still and loses no HP. On moving, it takes the stored cut only if the attacker chooses it. Ending the hold cannot trigger a second strike.

**Related work.** Combat positions, routes and contact.

[engine/combat.py:1638](../../../engine/combat.py#L1638) · [engine/damage.py:481](../../../engine/damage.py#L481) · [services/fight.py:740](../../../services/fight.py#L740)

<a id="pick-026"></a>

## 26. Plan B

Rogue · Mastermind · Active ability

Before a risky skill check, say how you'd tackle the task with a different skill if the check fails. Once every 24 hours, you or a companion can try that backup plan after a failure. If it succeeds, you get through. If it fails, you face the consequences of the first check.

**Registration.** `set-rogue-mastermind.10` · families rogue, leader · tags skills, retry, contingency.

**Shared system.** Checks already have success degrees and a separate path for consequences of failure. Before the first roll, record the alternate approach and skill. Defer the first failure’s consequences while one eligible actor decides whether to use the daily fallback. Commit exactly one outcome.

**Acceptance test.** Fail a risky climb and succeed with a companion’s different skill. The first fall never occurs. With two failures the original fall occurs exactly once, including after a save and reload.

**Related work.** Spell ownership, linked effects and granted capabilities.

[scenes/check_actions.py:23](../../../scenes/check_actions.py#L23) · [scenes/check_actions.py:45](../../../scenes/check_actions.py#L45) · [engine/checks.py:95](../../../engine/checks.py#L95)

<a id="pick-027"></a>

## 27. Change the Order

Fighter · Battle Master · Active ability · Once per fight

The moment a foe declares an attack, you can let a willing ally take their next turn. The foe then finishes the attack if it can. Skip the ally's turn when their usual place in the order comes round.

**Registration.** `set-fighter-battle-master.03` · families warrior, leader · tags initiative, interrupt.

**Shared system.** Combat resolves turns in order and records who has acted. It can refuse actions that have become impossible. Pause a declared hostile attack, insert a willing ally’s next full turn and mark it spent. Resume and revalidate the original attack, avoiding a second ally turn or duplicated foe action.

**Acceptance test.** Pull an ally’s later turn forward. If they move the intended victim out of reach the foe cannot complete the attack. If they leave the victim in reach the original attack happens once.

[engine/combat.py:3886](../../../engine/combat.py#L3886) · [engine/combat.py:3895](../../../engine/combat.py#L3895) · [services/fight.py:548](../../../services/fight.py#L548)

<a id="pick-044"></a>

## 44. Counterplan

Rogue · Mastermind · Active ability · Once per fight

Say whether a foe you can see will attack with a weapon, cast a spell or retreat. If they start the move you predicted before your next turn, you can strike first with a free weapon attack. A hit interrupts that swing, spell or retreat.

**Registration.** `set-rogue-mastermind.02` · families rogue, leader · tags prediction, interrupt, weapon.

**Shared system.** Readied counters already have an owner and round; Stagger can break a wind-up or charged cast. Retreats and escapes take separate paths. Introduce a before-action prediction for a named foe and declared category. A legal free attack can interrupt exactly the matching swing, cast or retreat on hit; settle the original action normally on a miss or timeout.

**Acceptance test.** Predict a cast. A weapon swing proceeds, a timely matching cast is interrupted only if the reaction hits, and the reaction does not cancel the rest of a multiattack.

[engine/martial.py:282](../../../engine/martial.py#L282) · [engine/martial.py:103](../../../engine/martial.py#L103) · [engine/combat.py:2984](../../../engine/combat.py#L2984) · [engine/combat.py:3196](../../../engine/combat.py#L3196)
