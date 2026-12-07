# Public identity, agreements and social choices

[Implementation plan](../49_top_200_starting_gifts.md) · [All 200 by rank](index.md)

**Prerequisites.** Stable actors and witnesses, per-observer knowledge, social checks and a way to report witnessed events.

**First delivery.** Build Masked Cavalier across a town, a guard and a deed first. Reuse observer-specific knowledge and sources for belief, recognition and social claims. Bargains that enforce what someone knowingly did also need verifiable events.

<a id="pick-109"></a>

## 109. Word of Honor

Bard · College of Eloquence · Active ability

Invite someone to exchange promises with you. Either of you can refuse before giving your word. If one of you knowingly breaks that promise, the other feels it at once.

**Registration.** `set-bard-college-of-eloquence.03` · families bard, leader · tags oath, detection.

**New world rules.** An obligation can store parties, terms and a lifecycle. Memory treats hearing a promise as a claim. Specific terms can already have explicit resolution rules. Free-form promises need a defined event predicate and evidence that the promisor knowingly violated it, plus notifications for both signers. A missed deadline cannot reveal intent by itself.

**Acceptance test.** Compare a signer knowingly giving away a promised ring with the ring being stolen from them. Only the knowing breach warns both signers.

**Related work.** Perception, evidence and world history.

[engine/obligations.py:32](../../../engine/obligations.py#L32) · [engine/obligations.py:82](../../../engine/obligations.py#L82) · [engine/memory.py:14](../../../engine/memory.py#L14)

<a id="pick-125"></a>

## 125. Voice of the Wyrm

Sorcerer · Draconic Sorcery · Active ability

Whenever you choose, everyone who hears you can understand you in their own language. Once every 24 hours, before the first blow falls, you can make a hostile group pause long enough for you to speak and for them to answer. You understand their reply.

**Registration.** `set-sorcerer-draconic-sorcery.06` · families mage · tags language, negotiation, truce.

**Shared system.** Parley recognizes which creatures can speak and can make one foe hesitate in combat. Scene hearing already has a recipient list. Introduce meaningful language comprehension and one understood return exchange. Give the user an optional daily group pause before initiative while preserving the always-available outward speech on other occasions.

**Acceptance test.** Address a hostile mixed-language group: all hearers understand, everyone waits for the single reply and combat may resume afterward. Speaking later still translates without a second truce.

[engine/parley.py:17](../../../engine/parley.py#L17) · [engine/parley.py:65](../../../engine/parley.py#L65) · [engine/presence.py:38](../../../engine/presence.py#L38) · [scenes/combat_scene.py:297](../../../scenes/combat_scene.py#L297)

<a id="pick-145"></a>

## 145. The Devil You Know

Warlock · Fiend Patron · Active ability

Offer a creature safe passage past you with words or a gesture it understands. If it accepts, it can understand your speech and neither of you can harm the other. The bargain lasts until one of you is out of the other's sight.

**Registration.** `set-warlock-fiend-patron.05` · families warlock · tags truce, language, passage.

**Shared system.** Parley checks who can speak and resolves an attempt with a named opponent. NPCs have language and fluency profiles. Persist an accepted two-party pact, give directional comprehension, and enforce reciprocal harm denial until sight breaks, including area or indirect attacks.

**Decision before shipping.** Confirm how a creature understands the initial offer. I recommend allowing familiar words or gestures, with magical understanding of your speech beginning only after acceptance.

**Acceptance test.** Two enemies accept. A third can strike either. An area blast cannot harm the protected partner until sight breaks.

[engine/parley.py:17](../../../engine/parley.py#L17) · [engine/parley.py:65](../../../engine/parley.py#L65) · [engine/voice_profile.py:132](../../../engine/voice_profile.py#L132) · [engine/combat.py:1056](../../../engine/combat.py#L1056)

<a id="pick-171"></a>

## 171. Weak Link

Rogue · Mastermind · Active ability

Listen to a group in conversation. You learn which member would be easiest to win over and one thing that could persuade them to break ranks.

**Registration.** `set-rogue-mastermind.05` · families rogue, leader · tags negotiation, insight, allegiance.

**Shared system.** Read the Room already returns one NPC's trust, mood and concern. Persuasion odds also use character and target information. Identify who participated, compare their actual willingness to defect, and surface one reason their persuasion rules will honor. An interesting concern alone does not establish leverage.

**Acceptance test.** A guard who likes the player more is sworn to stay. Another has a negotiable grievance. Revealed leverage must work in the second guard's decision.

**Related work.** Perception, evidence and world history.

[scenes/field_actions.py:427](../../../scenes/field_actions.py#L427) · [engine/checks.py:46](../../../engine/checks.py#L46) · [engine/regard.py:32](../../../engine/regard.py#L32)

<a id="pick-176"></a>

## 176. The Lesson You Can Spare

Cleric · Knowledge Domain · Active ability · Cooldown of 1 game day

Borrow a willing teacher's skill with one ordinary tool for an hour. For that hour, the teacher is as unpracticed with the tool as you were.

**Registration.** `set-cleric-knowledge-domain.04` · families healer, mage · tags skill, transfer.

**Shared system.** Crafting has a practiced skill level and bonuses, and some roles have a craft skill. Everyday checks have a fixed list. Add identifiable tool proficiencies for teachers and learners, their willingness, and a two-sided temporary skill override that restores cleanly after an hour.

**Acceptance test.** Borrow a smith's skill. Smithing improves for the borrower and falls for the teacher. Their other tool skills stay the same and both recover at expiry.

[engine/crafting.py:45](../../../engine/crafting.py#L45) · [world/loader.py:60](../../../world/loader.py#L60) · [engine/checks.py:18](../../../engine/checks.py#L18)

<a id="pick-182"></a>

## 182. First Thought

Rogue · Soulknife · Active ability

Ask someone a question aloud and test your Insight against their Resolve. If you win, you hear the first thought your question brings to mind. If they resist, they know what you tried to do. Win or lose, you must wait 24 hours to try again on that person.

**Registration.** `set-rogue-soulknife.06` · families rogue, monk · tags insight, thoughts, interrogation.

**Shared system.** Insight is a world check, combat uses Resolve, and NPCs store memories, concerns and per-character regard. Determine a grounded thought genuinely prompted by the question, contest it against the target, and record detected failure. Keep a separate 1,440-minute retry clock for each actor and target pair.

**Acceptance test.** A resisted attempt alerts the target. A different person can be tried immediately. Returning after sleep but before 1,440 minutes still cannot retry the first.

**Related work.** Perception, evidence and world history.

[engine/checks.py:46](../../../engine/checks.py#L46) · [engine/combat.py:2277](../../../engine/combat.py#L2277) · [engine/memory.py:97](../../../engine/memory.py#L97) · [engine/regard.py:32](../../../engine/regard.py#L32)

<a id="pick-192"></a>

## 192. Common Ground

Warlock · Celestial Patron · Active ability · Cooldown of 1 game day

Put your hand on the ground and call a truce. Within five paces of that spot, everyone is safe from violence and no one can be forced to leave. Anyone who wants to harm someone must step outside first. The truce ends after a minute or when you lift your hand.

**Registration.** `set-warlock-celestial-patron.10` · families warlock, healer · tags truce, area, protection.

**Shared system.** Parley can end one foe's participation, directed strikes can be gated, and the battlefield tracks area membership. Persist a stationary, hand-maintained sanctuary and enforce its boundary against hostile actions, area damage and forced departures in and out of combat. Define the five-pace boundary for the engine.

**Acceptance test.** An outsider fires inward and tries to shove an occupant out. Neither harms or expels them. Someone who willingly steps out may attack, and lifting the hand ends protection.

[engine/parley.py:100](../../../engine/parley.py#L100) · [engine/combat.py:1056](../../../engine/combat.py#L1056) · [engine/battlefield.py:490](../../../engine/battlefield.py#L490) · [engine/damage.py:706](../../../engine/damage.py#L706)

<a id="pick-195"></a>

## 195. Perfect Mimic

Bard · Class-wide gifts · Starting class perk

Listen to a voice for a minute and you can imitate it until your next rest. If someone who knows the voice listens closely, they can test their ear against your imitation.

**Registration.** `set-bard-class-wide.03` · families bard · tags voice, impersonation.

**Shared system.** NPCs have voice profiles, and bystanders can overhear named speakers. Disguise can already help a camp bluff. Record one minute actually hearing a voice, distinguish apparent speaker from acting identity, and make a listener's familiarity matter to the opposed check. The borrowed voice ends at rest.

**Decision before shipping.** Choose the opposed skills for a familiar listener challenging the imitation. I recommend the listener's Perception against the mimic's Performance. The original and feasibility record specify a contest but leave the skills open.

**Acceptance test.** An unfamiliar listener hears the imitation. A familiar listener can challenge. Neither case transfers the original speaker's true identity or historical deeds.

**Related work.** Perception, evidence and world history.

[engine/voice_profile.py:64](../../../engine/voice_profile.py#L64) · [engine/presence.py:47](../../../engine/presence.py#L47) · [scenes/camp_actions.py:284](../../../scenes/camp_actions.py#L284) · [engine/recognition.py:15](../../../engine/recognition.py#L15)
