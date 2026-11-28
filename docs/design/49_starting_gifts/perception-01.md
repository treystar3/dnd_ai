# Perception, evidence and world history

[Implementation plan](../49_top_200_starting_gifts.md) · [All 200 by rank](index.md)

**Prerequisites.** Identifiable subjects, a source for each observation, witness access and a capped history or actual current observation.

**First delivery.** Build the production and consumption of evidence together. For sound, deliver hearing before listener reactions. For tracks and memories, keep provenance and allow an honest empty result. Counterfactual visions require an isolated preview with no side effects.

<a id="pick-003"></a>

## 3. Bottle a Sound

Artificer · Alchemist · Active ability

Uncork an empty bottle as a sound begins within five paces. It catches the sound before anyone hears it and seals itself. Pull the cork to release it at its original volume. You can keep one sound bottled at a time.

**Registration.** `set-artificer-alchemist.02` · families artisan, healer · tags sound, storage.

**New world rules.** Inventory can hold an object and a camp can raise its alarm when noise carries. A sound needs a source, listeners, audible range and an instant before listeners react. Save the sound in one bottle and deliver it to listeners at the new location and original volume when uncorked.

**Acceptance test.** Bottle a shouted warning beside one guard and release it in another room. Only the second room hears that warning. An unrelated simultaneous noise still carries.

**Related work.** Objects, equipment and custody.

[scenes/camp_actions.py:428](../../../scenes/camp_actions.py#L428) · [engine/objects.py:84](../../../engine/objects.py#L84) · [engine/inventory.py:209](../../../engine/inventory.py#L209)

<a id="pick-019"></a>

## 19. Speak in Sensations

Sorcerer · Aberrant Sorcery · Active ability

Meet a willing creature's eyes. For 10 minutes the two of you can trade pictures, scents and feelings. This works with beasts as well as people.

**Registration.** `set-sorcerer-aberrant-sorcery.05` · families mage, warlock · tags telepathy, beasts, senses.

**Shared system.** Beastspeak reads the local roster and calms wildlife. NPC dialogue can already limit facts to a speaker’s viewpoint. Provide perceptions belonging to the individual beast and open a consensual ten-minute exchange. Ground each response in the creature’s own experience. Preserve pictures, scents and feelings as the available means of expression and let information flow both ways.

**Acceptance test.** Show a willing animal an image of a traveller. It can return a scent or impression it knows, but cannot identify an unseen culprit. The exchange closes after ten minutes.

**Related work.** Public identity, agreements and social choices · Companions, doubles and independent bodies.

[scenes/field_actions.py:364](../../../scenes/field_actions.py#L364) · [engine/truth.py:71](../../../engine/truth.py#L71) · [engine/truth.py:254](../../../engine/truth.py#L254)

<a id="pick-029"></a>

## 29. The Second Scent

Ranger · Beast Master · Active ability

A tracking badger travels with you. Give it two scents. It finds where their trails cross and digs if one runs underground. A fresh sample lets you replace either scent.

**Registration.** `set-ranger-beast-master.07` · families ranger, leader · tags beast, tracking, scent.

**New world rules.** Scouting can tell the player which creatures inhabit an area. Discovery stores local leads. Neither identifies two beings’ actual intersecting tracks. Record who left a scent sample, where and when each trail went, and where it enters the ground. Let the companion follow two changing samples and return only a crossing or dig site supported by those trails.

**Acceptance test.** Give the badger two samples whose trails never meet. It finds no crossing. After both cross a real location, it leads there and digs only if the relevant trail actually descends.

**Related work.** Combat positions, routes and contact · Companions, doubles and independent bodies · World geometry, traversal and physical objects.

[scenes/field_actions.py:98](../../../scenes/field_actions.py#L98) · [engine/discovery.py:106](../../../engine/discovery.py#L106) · [engine/discovery.py:129](../../../engine/discovery.py#L129)

<a id="pick-038"></a>

## 38. First Domino

Sorcerer · Clockwork Sorcery · Active ability

Point to something you can see within ten paces and say what you'd do to it. You see what would move, open, snap or fall in the next few seconds. You can look ahead this way once every half hour.

**Registration.** `set-sorcerer-clockwork-sorcery.04` · families mage · tags prediction, mechanism, insight.

**New world rules.** World actions can change a feature or object. Combat can preview a particular known move against a telegraph on a copy. An arbitrary proposed interaction needs a causal model of nearby mechanisms and a side-effect-free preview of their immediate physical consequences. Keep the half-hour timer and the preview’s result independent of live state.

**Acceptance test.** Before cutting a rope, see the supported gate fall and the hanging weight rise only if both are actually connected; leave both in place and consume no world roll.

**Related work.** Timing, reactions and interrupted actions · World geometry, traversal and physical objects.

[engine/act.py:48](../../../engine/act.py#L48) · [engine/features.py:102](../../../engine/features.py#L102) · [engine/ground.py:84](../../../engine/ground.py#L84)

<a id="pick-042"></a>

## 42. The Choice Behind the Door

Wizard · Diviner · Active ability · Cooldown of 1 game day

Touch a closed door. You see the next few moments as they'd unfold if you opened it now, including how anyone on the other side would react.

**Registration.** `set-wizard-diviner.01` · families mage · tags foresight, doors, reconnaissance.

**New world rules.** Dungeon scouting reads the actual next chamber and a combat preview can project a specific wind-up response. Identify the actual closed door and occupants; preview their first reactions to opening it against an isolated copy of live world, AI and random state. Arbitrary NPC reactions cannot be inferred from a chamber description.

**Acceptance test.** A guard hidden behind a closed door reacts in the vision. The real door stays closed, the guard remains unaware, and subsequent play uses unchanged randomness.

**Related work.** Timing, reactions and interrupted actions · Combat positions, routes and contact · World geometry, traversal and physical objects.

[scenes/field_actions.py:112](../../../scenes/field_actions.py#L112) · [engine/ground.py:84](../../../engine/ground.py#L84) · [engine/locks.py:44](../../../engine/locks.py#L44)

<a id="pick-045"></a>

## 45. Deathwatch

Rogue · Scion of the Three · Starting class perk

Touch a living creature to learn which of its wounds, poisons or illnesses is most likely to kill it. You know how long it has to live and what would save it. Touch a dead creature to learn what killed it.

**Registration.** `set-rogue-scion-of-the-three.04` · families rogue, warlock · tags diagnosis, death, wounds.

**New world rules.** Combat records the cause of a fall and tracks poison/status ticks. Speak Corpse can report a few stored facts about a recent kill. Retain a reliable cause on every inspectable body. A living prognosis needs modeled injuries, diseases, progression, survival time and a real remedy. Give an honest answer for uncertain or unmodeled cases.

**Acceptance test.** Touch a bleeding, poisoned survivor. Identify the more immediate modeled danger and a remedy that actually works; identify poison on a body killed by its tick without crediting a weapon blow.

[engine/damage.py:637](../../../engine/damage.py#L637) · [engine/afflictions.py:77](../../../engine/afflictions.py#L77) · [scenes/field_actions.py:522](../../../scenes/field_actions.py#L522)

<a id="pick-055"></a>

## 55. Lay Down the Law

Cleric · Order Domain · Active ability · Cooldown of 1 game day

Mark a surface or an object you carry with the sign of your faith. Name one act you forbid within five paces of the sign. For one minute, anyone who tries it there feels a warning and must pass a Resolve check to go through with it.

**Registration.** `set-cleric-order-domain.07` · families paladin, leader · tags prohibition, resolve.

**New world rules.** World acts and combat actions have structured effects; Resolve already gates some control. Ground effects can attach to a zone. A freely named prohibition needs reliable matching before execution on NPC and player actions, a five-pace aura that follows a carried mark, a warning, and a Resolve decision. A fixed catalog of forbidden actions would be a narrower design.

**Acceptance test.** Forbid drawing a weapon. Inside the moving sign’s radius a draw triggers a warning and Resolve before equipping; an already drawn sword and a draw outside the radius leave the rule idle.

**Related work.** Timing, reactions and interrupted actions.

[engine/act.py:48](../../../engine/act.py#L48) · [engine/combat.py:2277](../../../engine/combat.py#L2277) · [engine/effects.py:319](../../../engine/effects.py#L319)

<a id="pick-057"></a>

## 57. The Blade Knows Its Owner

Warlock · Hexblade · Active ability

Hold a weapon for one minute and see its last fight as its wielder saw it. Once every 24 hours, you can show that memory to another person.

**Registration.** `set-warlock-hexblade.02` · families warlock, warrior · tags weapon, memory, witness.

**Shared system.** Gear has stable item IDs, and combat produces attack, fall and position facts with a capped fight history. Persist a bounded last-fight record per weapon and wielder; read it after one minute from what that wielder could observe. Only showing that memory to someone else has a daily recharge. A weapon with no recorded fight needs an honest empty result.

**Acceptance test.** Two identical swords are used in different fights and sold. Each replays only its own last fight. The owner can read both today but can share a memory only once.

**Related work.** Public identity, agreements and social choices · Objects, equipment and custody.

[core/models.py:187](../../../core/models.py#L187) · [engine/facts.py:94](../../../engine/facts.py#L94) · [engine/facts.py:249](../../../engine/facts.py#L249)
