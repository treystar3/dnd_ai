# Perception, evidence and world history

[Implementation plan](../49_top_200_starting_gifts.md) · [All 200 by rank](index.md)

**Prerequisites.** Identifiable subjects, a source for each observation, witness access and a capped history or actual current observation.

**First delivery.** Build the production and consumption of evidence together. For sound, deliver hearing before listener reactions. For tracks and memories, keep provenance and allow an honest empty result. Counterfactual visions require an isolated preview with no side effects.

<a id="pick-115"></a>

## 115. Green Speech

Druid · Class-wide gifts · Active ability

Touch a living plant and ask what touched it today. It answers by letting you feel the pressure and warmth of the contact and catch the scent.

**Registration.** `set-druid-class-wide.02` · families druid · tags plant, testimony.

**New world rules.** Plants can be grounded objects. NPC memory records witnesses and Beastspeak returns facts about local wildlife. For individual living plants, keep a bounded history of actual contact during the current day with grounded sensory details. Do not infer contact from everything merely present at their location.

**Acceptance test.** One traveler brushes a hedge and another walks past. The hedge supplies the first touch's sensory traces and cannot report the second or yesterday's contact.

**Related work.** Public identity, agreements and social choices.

[engine/objects.py:84](../../../engine/objects.py#L84) · [engine/memory.py:97](../../../engine/memory.py#L97) · [scenes/field_actions.py:360](../../../scenes/field_actions.py#L360)

<a id="pick-121"></a>

## 121. Eavesdropper

Rogue · Inquisitive · Starting class perk

If you can hear someone's voice at all, you can make out their words through a door or over the noise of a crowd. You can also read lips in any language you understand.

**Registration.** `set-rogue-inquisitive.05` · families rogue, ranger · tags hearing, lipreading, speech.

**New world rules.** Speech can be distributed to people in the same scene. Some facts and names are already delivered to actual hearers. Track source utterances, minimal audibility through a door or crowd, mouth visibility and languages known. Provide the words only if the listener could hear something or see the speaker's lips.

**Acceptance test.** Recover a whispered sentence through a thin door and lip-read a visible speaker of a known language. A silent speaker hidden behind the same door yields no words.

[engine/presence.py:38](../../../engine/presence.py#L38) · [engine/presence.py:53](../../../engine/presence.py#L53) · [engine/presence.py:72](../../../engine/presence.py#L72) · [scenes/listening.py:86](../../../scenes/listening.py#L86)

<a id="pick-124"></a>

## 124. Case the Place

Rogue · Mastermind · Active ability

Watch a building or camp for ten minutes. You learn which entrance leaves you least exposed, when it's least watched and who you'll still have to get past.

**Registration.** `set-rogue-mastermind.03` · families rogue, leader · tags infiltration, scouting, schedule.

**New world rules.** Hideout camps keep guards and alert, and scouting grants an edge. NPC visits vary with time and place. For buildings and camps expose real entrances, observation windows and the people guarding each route. Rank them from that state and let the party subsequently use exactly the opening revealed.

**Acceptance test.** Case a guarded camp, then try the recommended gate at the stated time. The identified remaining sentry is actually there. A later reassignment can change that result.

**Related work.** Public identity, agreements and social choices · World geometry, traversal and physical objects.

[scenes/camp_actions.py:105](../../../scenes/camp_actions.py#L105) · [scenes/camp_actions.py:349](../../../scenes/camp_actions.py#L349) · [engine/routines.py:89](../../../engine/routines.py#L89) · [world/loader.py:65](../../../world/loader.py#L65)

<a id="pick-134"></a>

## 134. The Shape of Morning

Monk · Way of the Sun Soul · Active ability · Cooldown of 1 game day

Draw a circle with your foot and fill it with sunlight. For one minute, each ally who steps inside casts a solid shadow. As they walk away from you, it stretches along the ground from the circle to their feet. They can step back along it to the circle in a single stride.

**Registration.** `set-monk-way-of-the-sun-soul.10` · families monk, paladin · tags sunlight, return.

**New world rules.** Persistent zone circles and enter/exit effects exist, and a saved personal shadow can return its owner to a prior battlefield position. A minute-long circle must register entering allies and track the direction and ground path of the solid shadow each casts away from the monk. Define and support that path for a legal one-step return.

**Decision before shipping.** The reading draft keeps the circle as the fixed origin of the shadow and the ally’s feet as its moving end. I recommend a continuous path along the ground. Decide what severs that path at corners, gaps or a change of elevation before release.

**Acceptance test.** Two allies enter from different directions and each walks back along their own shadow. A bystander and an ally moving off their shadow cannot claim that return.

[engine/effects.py:323](../../../engine/effects.py#L323) · [engine/spellcraft.py:1013](../../../engine/spellcraft.py#L1013) · [engine/movement.py:268](../../../engine/movement.py#L268) · [engine/battlefield.py:27](../../../engine/battlefield.py#L27)

<a id="pick-141"></a>

## 141. The Hunting Moon

Sorcerer · Lunar Sorcery · Active ability · Cooldown of 1 game day

Call up a full moon for ten minutes. Every creature within twenty paces of you casts a shadow, even an invisible one. A shapeshifter casts two, one for the shape it wears now and one for the shape it wore last.

**Registration.** `set-sorcerer-lunar-sorcery.07` · families mage · tags moonlight, reveal, shapeshifting.

**New world rules.** Reveal strips concealment in a battle area. Invisibility is also a recognized world capability. A moving ten-minute light needs invisible actors, previous animal or assumed forms, and a shadow visible to each observer out to the stated range.

**Acceptance test.** Place one disguised shapeshifter and one invisible non-shifter together. Only the former shows its previous silhouette.

[engine/spellcraft.py:873](../../../engine/spellcraft.py#L873) · [data/rules/capabilities.yaml:42](../../../data/rules/capabilities.yaml#L42) · [engine/battlefield.py:42](../../../engine/battlefield.py#L42)

<a id="pick-149"></a>

## 149. The Listening Shrine

Cleric · Class-wide gifts · Active ability

Touch a shrine of your faith. Until your next rest, whenever someone there addresses a prayer to you, you hear it and can answer with one sentence.

**Registration.** `set-cleric-class-wide.03` · families healer, paladin · tags shrine, prayer.

**Shared system.** Towns have patron gods and resident speech draws on local faith. Rest has a typed event. Link a specific shrine, faith and cleric until rest. Give actual distant visitors an addressed prayer event, then route exactly one answer to each sender.

**Acceptance test.** Two petitioners use the shrine. Each gets at most one reply, a prayer to someone else is ignored, and rest breaks the link.

**Related work.** Public identity, agreements and social choices.

[engine/faith.py:1](../../../engine/faith.py#L1) · [engine/faith.py:42](../../../engine/faith.py#L42) · [engine/domain_events.py:655](../../../engine/domain_events.py#L655)

<a id="pick-155"></a>

## 155. Ghost Lanterns

Druid · Circle of Spores · Active ability

Touch a creature or object to dust it with the glowing spores on your fingertips. For an hour its trail glows in the dark, right down to the handprints it leaves.

**Registration.** `set-druid-circle-of-spores.06` · families druid, necromancer · tags spores, tracking.

**New world rules.** Objects remember their last touch time, ownership and place. Discovery can create tracks between actual places and the clock knows darkness. Track ordered movements and hand contact for dusted entities, including carried objects, and expose marks only in darkness for an hour. Transfer of ownership alone misses mere touch.

**Acceptance test.** Dust a glove, press it to a door without picking the door up, and move away. A print remains readable there only in the dark until expiry.

[engine/objects.py:155](../../../engine/objects.py#L155) · [engine/discovery.py:83](../../../engine/discovery.py#L83) · [engine/clock.py:51](../../../engine/clock.py#L51)

<a id="pick-157"></a>

## 157. Last Words of an Oath

Paladin · Oathbreaker · Active ability

Touch something given deliberately as a pledge. Once every 24 hours, you can hear the words spoken when it changed hands and learn whether the giver believes they kept their word.

**Registration.** `set-paladin-oathbreaker.09` · families paladin, necromancer · tags pledge, memory, evidence.

**New world rules.** Obligations store parties and terms. NPC memories distinguish promises heard from established facts. Record the original pledge words, the actual object, the giver, and their current belief about performance. A quest completion flag cannot answer what the giver believes.

**Acceptance test.** Two similar pledges have different wording. A giver mistakenly believes theirs was kept. The vision reports that person's belief.

**Related work.** Public identity, agreements and social choices · Objects, equipment and custody · Spell ownership, linked effects and granted capabilities.

[engine/obligations.py:32](../../../engine/obligations.py#L32) · [engine/obligations.py:82](../../../engine/obligations.py#L82) · [engine/memory.py:15](../../../engine/memory.py#L15)
