# Perception, evidence and world history

[Implementation plan](../49_top_200_starting_gifts.md) · [All 200 by rank](index.md)

**Prerequisites.** Identifiable subjects, a source for each observation, witness access and a capped history or actual current observation.

**First delivery.** Build the production and consumption of evidence together. For sound, deliver hearing before listener reactions. For tracks and memories, keep provenance and allow an honest empty result. Counterfactual visions require an isolated preview with no side effects.

<a id="pick-059"></a>

## 59. Mindlink

Rogue · Soulknife · Active ability

Link your mind with up to three willing companions you've touched. Until your next rest, any two of you within a mile of each other can trade words and images in silence.

**Registration.** `set-rogue-soulknife.02` · families rogue, monk · tags telepathy, allies, communication.

**Shared system.** Local speech already distinguishes hearers, and the travel engine stores position along routes. Keep up to three consenting linked companions, resolve distance between the actual pair, and deliver private words and images without ordinary bystander memory. Expire the link at the specified rest; it has no stated once-per-rest use limit.

**Acceptance test.** Two linked companions far from the caster pass an image at half a mile without anyone nearby hearing it; the same pair cannot communicate beyond one mile or after the link ends.

**Related work.** Companions, doubles and independent bodies · Spell ownership, linked effects and granted capabilities.

[engine/presence.py:38](../../../engine/presence.py#L38) · [engine/presence.py:72](../../../engine/presence.py#L72) · [engine/roads.py:152](../../../engine/roads.py#L152)

<a id="pick-083"></a>

## 83. The Second Reflection

Cleric · Light Domain · Active ability

Angle a mirror toward a distant object with light falling on it. For a minute, you can turn, press or tap the object itself by touching its reflection with one finger.

**Registration.** `set-cleric-light-domain.10` · families healer, mage · tags reflection, manipulation.

**New world rules.** Interactive world objects and feature changes are already real, and the field engine knows whether a dungeon is lit. Represent the reflected object, its illumination and line of sight plus the particular button, pivot or other one-finger affordance. Execute remote contact against that real target for a minute; an object name alone provides none of those facts.

**Acceptance test.** Angle a mirror at a lit switch across a barred gate and press it to operate the actual latch. Turning the mirror away or trying to lift a heavy bar with one finger fails.

**Related work.** Objects, equipment and custody · World geometry, traversal and physical objects.

[engine/objects.py:94](../../../engine/objects.py#L94) · [engine/features.py:102](../../../engine/features.py#L102) · [scenes/field_actions.py:285](../../../scenes/field_actions.py#L285)

<a id="pick-085"></a>

## 85. Eyes on Me

Rogue · Soulknife · Starting class perk

You can pinpoint anyone watching you within 20 paces, even if you can't see them. Forming a blade of thought in an empty hand costs no action, and you can aim it at a watcher by feel. Stab with it or throw it up to 10 paces as your normal attack. It hits as hard as a dagger at your level, and the target's ward can soften the blow.

**Registration.** `set-rogue-soulknife.07` · families rogue, monk · tags detection, psychic, ward.

**Shared system.** Dagger weapon data includes the thrown tag, item power scales with level, and magical damage can use ward. The engine tracks people present and witnesses to some deeds. Track who is actively watching this actor within twenty paces, including watchers unseen by the target. Give an empty hand a free thought-blade stance with melee or ten-pace throw, dagger-scaled damage and ward mitigation; sensing a watcher does not silently extend attack range.

**Acceptance test.** An unseen watcher at fifteen paces is pinpointed but beyond throwing range. At eight paces the free-formed blade can target them and their ward reduces damage; a nearby non-watcher is never revealed.

[data/world/items.yaml:19](../../../data/world/items.yaml#L19) · [engine/items.py:234](../../../engine/items.py#L234) · [engine/combat.py:1356](../../../engine/combat.py#L1356) · [engine/truth.py:534](../../../engine/truth.py#L534)

<a id="pick-093"></a>

## 93. Quiet Aside

Bard · College of Eloquence · Active ability

Choose a listener within twenty paces who can see your face. Only they understand your next sentence. Everyone else hears ordinary conversation on a subject you choose.

**Registration.** `set-bard-college-of-eloquence.06` · families bard, leader · tags privacy, speech.

**Shared system.** The game identifies addressees and present listeners and can record what bystanders heard. Ordinary spoken facts are distributed from one utterance. Route two distinct versions of the next sentence by listener, including memory and later retellings. Validate face visibility and define twenty paces in the scene.

**Acceptance test.** Tell the chosen guard the secret and everyone else about the weather. Later only the guard can repeat the secret.

**Related work.** Public identity, agreements and social choices.

[scenes/listening.py:86](../../../scenes/listening.py#L86) · [engine/presence.py:38](../../../engine/presence.py#L38) · [engine/presence.py:72](../../../engine/presence.py#L72) · [engine/memory.py:97](../../../engine/memory.py#L97)

<a id="pick-097"></a>

## 97. Steal the Sound

Rogue · Arcane Trickster · Active ability

Choose a sound you can hear and a spot you can see within 10 paces. For one minute, the sound comes only from that spot. You can send the sound of your footsteps down the other passage or whisper in someone's ear from across the room.

**Registration.** `set-rogue-arcane-trickster.07` · families rogue, mage · tags sound, disguise, misdirection.

**New world rules.** Hearing presently follows who is in the scene. Camps have alarm state, and concealment can affect encounters. Represent a particular continuing sound, its original and substitute location and its audience. Suppress the real source and let witnesses or guards react to the false one for one minute.

**Acceptance test.** Redirect footsteps down one passage while someone speaks beside the caster. A guard follows the footsteps there and still hears the nearby speech normally.

[engine/presence.py:38](../../../engine/presence.py#L38) · [scenes/camp_actions.py:336](../../../scenes/camp_actions.py#L336) · [scenes/field_actions.py:219](../../../scenes/field_actions.py#L219)

<a id="pick-100"></a>

## 100. Call the Departed

Rogue · Phantom · Active ability

Say a dead person's name or touch something they carried in life. Wherever they died, their shade hears you. If they answer, the two of you can talk for a minute. Once a shade answers, you must wait 24 hours before calling another.

**Registration.** `set-rogue-phantom.08` · families rogue, necromancer · tags spirits, testimony, communication.

**New world rules.** Speak with Corpse reads one fresh local body and reports stored facts such as gear and time of death. Permanent companions can remember their dead. Index named dead and former possessions beyond the corpse's lifetime and location. A willing shade needs a one-minute conversation grounded in what that person knew. Start the day cooldown only after an answer.

**Acceptance test.** Contact a known dead guide from another town using their former compass. They can report a remembered landmark but cannot reveal something learned after death. Silence spends no day use.

**Related work.** Public identity, agreements and social choices · Companions, doubles and independent bodies.

[scenes/field_actions.py:507](../../../scenes/field_actions.py#L507) · [scenes/field_actions.py:522](../../../scenes/field_actions.py#L522) · [engine/party.py:102](../../../engine/party.py#L102) · [engine/memory.py:55](../../../engine/memory.py#L55)

<a id="pick-110"></a>

## 110. Silent Ambush

Rogue · Assassin · Starting class perk

Your first attack from hiding each fight makes no sound. Only your target learns where you are, and they can't raise the alarm until the end of your next turn. Leaving cover gives you away as usual.

**Registration.** `set-rogue-assassin.05` · families rogue · tags ambush, silence, concealment.

**Shared system.** The engine can start a rogue hidden, identify an attack from concealment, reveal an attacker and raise a camp alarm. Track awareness per observer so only the target discovers the attacker. Suppress that target's alarm through the end of the next owner turn and consume the use on the first hidden attack, including a miss. Leaving cover must still reveal normally.

**Acceptance test.** Attack one sentry from cover with another watching the area. The first knows where to retaliate but cannot alert the second until the specified turn boundary.

[engine/combat.py:1823](../../../engine/combat.py#L1823) · [engine/combat.py:2407](../../../engine/combat.py#L2407) · [engine/movement.py:307](../../../engine/movement.py#L307) · [scenes/camp_actions.py:336](../../../scenes/camp_actions.py#L336)

<a id="pick-113"></a>

## 113. Long Fingers

Rogue · Arcane Trickster · Active ability

Send an invisible hand up to 10 paces away. For one minute, you can feel what it touches even when it's out of sight. It fits wherever your own hand would fit, carries up to five pounds and can use your tools. To pick a lock with it, make your usual roll.

**Registration.** `set-rogue-arcane-trickster.01` · families rogue, mage · tags telekinesis, tools, locks.

**New world rules.** World objects can be carried and locked caches can be opened. Physical feat tables exist, but the live reader returns no measured feat. Represent the hand's location, aperture, reach, touch-only information and five-pound limit. Let tools and normal lock checks act at that point for a minute without giving the caster sight or personal access there.

**Acceptance test.** Send the hand through a grille to feel for an unseen lock. Roll the usual check with tools, recover a light key, and leave a six-pound object behind.

**Related work.** Objects, equipment and custody · Companions, doubles and independent bodies · World geometry, traversal and physical objects.

[engine/objects.py:155](../../../engine/objects.py#L155) · [scenes/field_actions.py:627](../../../scenes/field_actions.py#L627) · [engine/locks.py:61](../../../engine/locks.py#L61) · [engine/body.py:49](../../../engine/body.py#L49)
