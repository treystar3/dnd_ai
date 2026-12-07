# Perception, evidence and world history

[Implementation plan](../49_top_200_starting_gifts.md) · [All 200 by rank](index.md)

**Prerequisites.** Identifiable subjects, a source for each observation, witness access and a capped history or actual current observation.

**First delivery.** Build the production and consumption of evidence together. For sound, deliver hearing before listener reactions. For tracks and memories, keep provenance and allow an honest empty result. Counterfactual visions require an isolated preview with no side effects.

<a id="pick-164"></a>

## 164. The Forbidden Index

Cleric · Knowledge Domain · Active ability

Open a book and name a person, place, or event. Every page that once mentioned it lifts from the rest, including pages where the passage has been erased. Lay a finger on one erasure to restore its original words until you close the book.

**Registration.** `set-cleric-knowledge-domain.06` · families healer, mage · tags writing, restoration.

**New world rules.** Spell books and purchasable books are real items. The engine records particular clues and the people who hold them. Books need addressable pages and versions of passages, including erased wording, subject indexing, and temporary restoration tied to the open copy.

**Acceptance test.** Erase one passage in one copy of a book. It lifts for the correct subject and restores its exact previous text only until that copy closes.

**Related work.** Objects, equipment and custody.

[engine/spells.py:289](../../../engine/spells.py#L289) · [engine/items.py:401](../../../engine/items.py#L401) · [engine/matters.py:165](../../../engine/matters.py#L165)

<a id="pick-168"></a>

## 168. Yesterday’s Shadow

Sorcerer · Shadow Sorcery · Active ability · Cooldown of 1 game day

Touch a spot and name an event from the past day, such as the last time someone opened a door. If it happened there, the shadows play it out for you in silence.

**Registration.** `set-sorcerer-shadow-sorcery.06` · families mage, warlock · tags shadow, memory, evidence.

**New world rules.** A bounded deed log stores particular happenings with time and place. A fight also records typed facts. Answer an arbitrary event description at a precise spot with recorded participants and movements over the past 1,440 minutes. Unrecorded events, especially incidental acts, cannot be reconstructed reliably.

**Acceptance test.** Open two doors in the same place hours apart. A query at one door replays only its actual last opening. An event absent there produces no scene.

**Related work.** Public identity, agreements and social choices.

[engine/deeds.py:25](../../../engine/deeds.py#L25) · [engine/deeds.py:49](../../../engine/deeds.py#L49) · [engine/facts.py:94](../../../engine/facts.py#L94)

<a id="pick-169"></a>

## 169. Sanctuary Lamp

Warcraft Priest · Class-wide gifts · Active ability

Light a small flame that stays where you put it for an hour. Any wounded or frightened creature within a hundred paces can choose to see its glow through walls and follow it to the flame.

**Registration.** `set-warcraft-priest-class-wide.09` · families healer · tags beacon, navigation, shelter.

**New world rules.** HP and fear are mechanical, places contain identifiable features, and travel can find a reachable place. Give a stationary flame a real position. Identify wounded or frightened observers within 100 paces through barriers and provide an actual navigable route. Include distant NPCs with those conditions.

**Acceptance test.** A wounded creature behind a wall sees the lamp, a healthy creature beside it does not, and the route leads around the wall.

**Related work.** Companions, doubles and independent bodies · World geometry, traversal and physical objects.

[engine/combat.py:554](../../../engine/combat.py#L554) · [engine/afflictions.py:32](../../../engine/afflictions.py#L32) · [engine/features.py:165](../../../engine/features.py#L165) · [engine/discovery.py:50](../../../engine/discovery.py#L50)

<a id="pick-174"></a>

## 174. Speak Across the Years

Warlock · Undying · Active ability

Touch a living elder and name a place they remember. With their consent, you can spend a minute in their memory of walking there, following even the turns they have since forgotten.

**Registration.** `set-warlock-undying.10` · families warlock, necromancer · tags memory, navigation, witness.

**New world rules.** NPC memories distinguish first-hand experience from claims. Roads have actual junctions and directions. Store a consenting elder's personal route through the named place, including once-known turns now forgotten. A current map cannot reconstruct that particular person's past walk.

**Acceptance test.** Two elders took different routes to the same place. The remembered walk follows the selected elder, including a turn absent from their current recall.

**Related work.** Public identity, agreements and social choices.

[engine/memory.py:55](../../../engine/memory.py#L55) · [engine/memory.py:117](../../../engine/memory.py#L117) · [engine/roads.py:132](../../../engine/roads.py#L132)

<a id="pick-187"></a>

## 187. After the Blaze

Druid · Circle of Wildfire · Starting class perk

You see through ordinary smoke and breathe it freely. By touching charred ground, you can tell which way the fire traveled and how long ago it passed.

**Registration.** `set-druid-circle-of-wildfire.10` · families druid, summoner · tags smoke, tracking.

**New world rules.** Magical smoke affects attacks into and out of battle areas. Objects can be tagged flammable. Ordinary smoke needs sight and breathing effects that this owner can ignore. Record where and when actual fire passed and its direction before offering that information from charred ground.

**Acceptance test.** Two adjoining areas burned at different times. Touch each to recover its own direction and age. A fire that never reached a third area leaves no trail.

[engine/spellcraft.py:926](../../../engine/spellcraft.py#L926) · [data/rules/objects.yaml:12](../../../data/rules/objects.yaml#L12) · [engine/features.py:102](../../../engine/features.py#L102)

<a id="pick-197"></a>

## 197. Find the Thread

Wizard · Diviner · Active ability

Once every 24 hours, touch two clues at the same time. You learn whether anyone handled both in the past day. If someone did, you learn which clue they touched first.

**Registration.** `set-wizard-diviner.10` · families mage · tags clues, divination, evidence.

**Shared system.** Clues can be attached to actual holders. World objects retain a current owner and last-touch time. The deed sequence can order events within the same minute. Give tangible clues ordered contact records containing handler, time and sequence. Include touch without pickup, limit queries to the prior 1,440 minutes and distinguish missing history from evidence of no match.

**Decision before shipping.** Decide whose handling order the gift reveals when several creatures qualify. I recommend the creature who most recently completed a pair of touches during the past day, with the handling order taken from that pair. Learning the order need not reveal the creature's identity.

**Acceptance test.** One creature touches clue B then A in the same minute. Another owns both later. The first pair's ordering is B then A, even after a reload.

**Related work.** Public identity, agreements and social choices.

[engine/matters.py:112](../../../engine/matters.py#L112) · [engine/objects.py:155](../../../engine/objects.py#L155) · [engine/deeds.py:17](../../../engine/deeds.py#L17)
