# Timing, reactions and interrupted actions

[Implementation plan](../49_top_200_starting_gifts.md) · [All 200 by rank](index.md)

**Prerequisites.** Ordinary fight intents, actor IDs, saved fight state and deterministic preview.

**First delivery.** Start with a pending attack and one consenting interruption. Keep the interrupted action, remaining movement, actor and cost. Test two reactions to the same event and a save before answering. World triggers also need a verifiable event.

<a id="pick-046"></a>

## 46. Cut the Spell

Fighter · Eldritch Knight · Starting class perk

Once per fight, you can swing at a spell as it passes within reach of your weapon. Pit your weapon skill against the caster’s magic. If you win, the spell breaks before it reaches its target.

**Registration.** `set-fighter-eldritch-knight.04` · families warrior, mage · tags weapon, counterspell.

**Shared system.** Charged casts can be interrupted and combat has graded contests; spell targeting normally resolves as a target list or area. Expose a spell’s path through weapon reach before impact, define which deliveries actually travel, then roll a weapon-versus-caster contest. Success cancels that casting once; preserve normal resolution on a loss.

**Decision before shipping.** The proposed contest uses the weapon's attack attribute against the spell's casting attribute. The feasibility notes establish an opposed contest and leave the caster's side open for an owner decision.

**Acceptance test.** A lance aimed past the Knight at an ally can be cut on a won contest. A different lane or a lost contest leaves the ally facing the original spell.

**Related work.** Spell ownership, linked effects and granted capabilities.

[engine/spellcraft.py:86](../../../engine/spellcraft.py#L86) · [engine/spellcraft.py:1097](../../../engine/spellcraft.py#L1097) · [engine/martial.py:108](../../../engine/martial.py#L108) · [engine/combat.py:2261](../../../engine/combat.py#L2261)

<a id="pick-049"></a>

## 49. Last Vow

Barbarian · Path of the Zealot · Starting class perk

Once every 24 hours, when a wound would take you down, name one deed you still mean to do. You stay conscious until you finish it or three rounds pass, whichever comes first. Healing can keep you conscious after that.

**Registration.** `set-barbarian-path-of-the-zealot.01` · families berserker, paladin · tags vow, survival.

**New world rules.** Deathward can catch lethal damage before the fall, and timed combat effects carry source and expiry. Delay the fall for three rounds and let actual healing keep the actor up. An unrestricted named deed needs an objective success predicate; otherwise the engine cannot know when to end consciousness early.

**Acceptance test.** Pledge to free a particular captive. Opening a different cell leaves the vow active; freeing that captive ends it early, and prior healing determines whether the fighter remains standing.

[engine/damage.py:460](../../../engine/damage.py#L460) · [engine/effects.py:48](../../../engine/effects.py#L48) · [engine/combat.py:1514](../../../engine/combat.py#L1514)

<a id="pick-065"></a>

## 65. The Waiting Blow

Cleric · Peace Domain · Starting class perk

Once per fight, you can delay a weapon blow that hits you. The damage comes at the start of your next turn. If you and your attacker both willingly lower your weapons before then, the blow deals no damage.

**Registration.** `set-cleric-peace-domain.01` · families healer, leader · tags damage-delay, truce.

**Shared system.** Weapon hits and damage are separate stages, and combat surrender has explicit outcomes. Existing held harm settles within existing resolution boundaries. Hold a single pending weapon hit through the defender’s next turn boundary. Record an independent, voluntary decision to lower weapons from each actor; cancel damage only on mutual assent, otherwise apply once with the original source.

**Acceptance test.** The Cleric lowers their weapon and the attacker refuses: stored damage lands once at the next turn. In a second case both consent and the damage disappears without undoing another hit.

**Related work.** Combat positions, routes and contact.

[engine/damage.py:363](../../../engine/damage.py#L363) · [engine/combat.py:1699](../../../engine/combat.py#L1699) · [engine/parley.py:95](../../../engine/parley.py#L95) · [engine/combat.py:3333](../../../engine/combat.py#L3333)

<a id="pick-077"></a>

## 77. The Last Ember

Sorcerer · Spellfire Sorcery · Starting class perk

Once every 24 hours, when a wound would drop you to zero health, you can turn into an unbreakable ember, gear and all. Anyone can carry you in that form. At the start of your next turn, you reappear beside the ember with your gear and one health. If someone carried you away, that's where you return.

**Registration.** `set-sorcerer-spellfire-sorcery.10` · families mage · tags survival, transformation, health.

**Shared system.** Lethal damage can already be intercepted before death or reward, and portable objects can be picked up and dropped. Convert the actor and gear to one invulnerable, carryable ember with the original actor’s next-turn deadline. Track the ember’s holder and location and restore the actor beside it at exactly 1 HP, without a kill, duplicate gear or premature fight end.

**Decision before shipping.** Decide whether the ember remains as an unbreakable object after the sorcerer returns. I recommend that it return to the sorcerer’s body with their gear.

**Acceptance test.** A last standing Sorcerer takes lethal damage, an enemy carries the ember elsewhere, and the Sorcerer returns there on their next turn at 1 HP with the same equipment.

**Related work.** Spell ownership, linked effects and granted capabilities.

[engine/damage.py:460](../../../engine/damage.py#L460) · [engine/objects.py:155](../../../engine/objects.py#L155) · [engine/combat.py:3333](../../../engine/combat.py#L3333) · [engine/combat.py:3300](../../../engine/combat.py#L3300)

<a id="pick-078"></a>

## 78. Plan the Exit

Rogue · Mastermind · Active ability

Spend a minute choosing an exit you can reach. Before your next rest, you can call a retreat. You and any willing companions who hear you can each take your next move now, heading for that exit without drawing a parting blow. Once you call a retreat, you must wait 24 hours to call another.

**Registration.** `set-rogue-mastermind.09` · families rogue, leader · tags retreat, preparation, allies.

**Shared system.** World exits and fork choices have identities. Combat movement computes legal steps, the action cost and who can take parting blows. Save the studied exit and location after a minute. A committed retreat call spends the daily use; keep any separately defined lifetime for the prepared plan. Grant each willing listener one early legal move toward it, debiting their next movement.

**Acceptance test.** Two willing companions hear the call; only one can legally move. Advance that one a normal move without parting blows and debit only their next move; a distant or unwilling ally stays put.

**Related work.** Combat positions, routes and contact.

[engine/exits.py:131](../../../engine/exits.py#L131) · [engine/ways.py:19](../../../engine/ways.py#L19) · [engine/ways.py:193](../../../engine/ways.py#L193) · [engine/presence.py:38](../../../engine/presence.py#L38)

<a id="pick-091"></a>

## 91. Stolen Morning

Wizard · Chronurgy Magic · Active ability · Cooldown of 1 game day

Give a willing creature 10 minutes to itself. Only a heartbeat passes for everyone else. During that time it can read, change clothes or tend its wounds using what it carries.

**Registration.** `set-wizard-chronurgy-magic.04` · families mage · tags time, preparation, healing.

**Shared system.** Wound treatment and timed actions exist. Normal time advancement also drives needs and the wider world. Run an exclusive ten-minute action window for the recipient, limited to carried possessions and permitted personal actions. Keep others, encounter time and unrelated timers still, then reconcile the participant's changes.

**Acceptance test.** A guest uses carried medical supplies and changes clothing in private. Neither a foe charging an attack nor an outside ten-minute timer advances by ten minutes.

**Related work.** World geometry, traversal and physical objects.

[scenes/field_actions.py:569](../../../scenes/field_actions.py#L569) · [engine/needs.py:37](../../../engine/needs.py#L37) · [scenes/world.py:544](../../../scenes/world.py#L544)

<a id="pick-094"></a>

## 94. Beat Them There

Fighter · Champion · Starting class perk

When someone runs for a spot you can reach in one move, you can get there first. Before they arrive, grab a loose object, shut a door, or pull a willing person one step clear. You can do this once per fight or chase.

**Registration.** `set-fighter-champion.06` · families warrior · tags interception, movement.

**New world rules.** Combat exposes reachable zones and engagement. Scene objects can be taken, and a ruling can change a represented door or part. Introduce an announced destination and an interrupt before arrival in fights and chases. Bind the chosen object, door or willing person to that location and settle contested arrival order once per event.

**Acceptance test.** In a foot chase, intercept a runner at the door, shut it before arrival and resolve the blocked route. The same champion cannot interrupt again in that chase.

**Related work.** Combat positions, routes and contact.

[engine/ways.py:170](../../../engine/ways.py#L170) · [engine/battlefield.py:490](../../../engine/battlefield.py#L490) · [engine/objects.py:155](../../../engine/objects.py#L155) · [engine/act.py:987](../../../engine/act.py#L987)

<a id="pick-112"></a>

## 112. Trade the Sting

Cleric · Trickery Domain · Starting class perk

Once per fight, when two foes standing next to each other both attack you, you can turn each blow toward the other foe before either attack is settled. Each attacker can still hit or miss against the other foe's usual defenses.

**Registration.** `set-cleric-trickery-domain.10` · families rogue, healer · tags attack-redirect, melee.

**Shared system.** Enemies take separate turns, choose targets and roll against each defender. Decoys and guards can redirect an individual attack. Coordinate two adjacent foes' qualifying attacks before either becomes final. Redirect both with their original attack parameters, reevaluate each against the new target and prevent double resolution or recursive redirection.

**Decision before shipping.** Decide how two attacks from separate turns can qualify. I recommend offering the exchange when both attacks are declared and neither is resolved. Holding an earlier attack across turns would need a timeout and a saved pending blow.

**Acceptance test.** Two adjacent enemies attack the cleric. One misses the other's defense and the other hits. The cleric takes neither hit, and each foe spent only its own attack.

[engine/combat.py:3442](../../../engine/combat.py#L3442) · [engine/summons.py:229](../../../engine/summons.py#L229) · [engine/combat.py:1809](../../../engine/combat.py#L1809) · [engine/combat.py:3895](../../../engine/combat.py#L3895)
