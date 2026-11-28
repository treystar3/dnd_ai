# Public identity, agreements and social choices

[Implementation plan](../49_top_200_starting_gifts.md) · [All 200 by rank](index.md)

**Prerequisites.** Stable actors and witnesses, per-observer knowledge, social checks and a way to report witnessed events.

**First delivery.** Build Masked Cavalier across a town, a guard and a deed first. Reuse observer-specific knowledge and sources for belief, recognition and social claims. Bargains that enforce what someone knowingly did also need verifiable events.

<a id="pick-001"></a>

## 1. Masked Cavalier

Rogue · Swashbuckler · Starting class perk

Choose a disguise and a name to go with it. Your deeds in disguise earn that name its own reputation and bounty. Anyone who learns who you are can put the two names together.

[Read the playable trial, including the watch's response after thirty days](masked_cavalier_trial.md)

**Registration.** `set-rogue-swashbuckler.02` · families rogue, warrior · tags disguise, reputation, bounty.

**Shared system.** NPCs already remember the name a character gave them, and bystanders can overhear it. Deeds record witnesses, standing news travels, and town heat drives guard confrontations. Give the character a persistent public persona. Attribute witnessed deeds to the face each witness saw, make recognition personal knowledge, and give the watch a subject for a bounty and its settlement. Guild creature bounties and fines serve different purposes.

**Acceptance test.** Two guards see a masked theft. Only one later sees the unmasking. Meet each in plain clothes after a reload. Only the informed guard can connect the theft until the news actually travels. Settling it clears the same debt under either name.

**Related work.** Perception, evidence and world history.

[npc/life.py:636](../../../npc/life.py#L636) · [engine/presence.py:53](../../../engine/presence.py#L53) · [engine/reactions.py:153](../../../engine/reactions.py#L153) · [engine/standing.py:100](../../../engine/standing.py#L100) · [engine/law.py:133](../../../engine/law.py#L133) · [scenes/law_actions.py:474](../../../scenes/law_actions.py#L474) · [engine/quests.py:303](../../../engine/quests.py#L303)

<a id="pick-004"></a>

## 4. A Question for a Question

Warlock · Archfey Patron · Active ability · Cooldown of 1 game day

Offer to trade questions with someone. They hear the offer in their own language and know the magic binds you both to answer honestly. If they agree, they ask first. You each understand every question and answer.

**Registration.** `set-warlock-archfey-patron.07` · families warlock, bard · tags truth, bargain, language.

**Shared system.** Dialogue can obtain facts from the speaker’s viewpoint. The speech checker screens the resulting line against supplied facts. Record a consensual two-question exchange with speaker order and translation. Restrict each answer to what its speaker believes, support an honest “I do not know”, and present the player’s half of the bargain as a real choice.

**Acceptance test.** Ask an informed and an uninformed witness the same question. Both can answer honestly. A refusal starts no exchange, and the player must answer the other party’s question first.

**Related work.** Perception, evidence and world history.

[engine/truth.py:71](../../../engine/truth.py#L71) · [engine/truth.py:254](../../../engine/truth.py#L254) · [engine/truth.py:648](../../../engine/truth.py#L648)

<a id="pick-012"></a>

## 12. Put the Word Out

Rogue · Mastermind · Active ability · Once per day

Start a rumor in a settlement. By tomorrow the people there have heard it, and you hear who challenged it or tried to find out where it started.

**Registration.** `set-rogue-mastermind.07` · families rogue, leader · tags rumor, information, social.

**Shared system.** The standing system records and propagates a report, tracks its carriers and can correct it. Let a player originate a specific rumor, record which NPC disputed it or sought its source, and arrange a return report by the following day. The rumor’s spread must not establish its content as an actual world fact.

**Acceptance test.** Spread a false claim. By tomorrow townspeople have heard the claim and the player can learn who queried it. The named event never becomes part of world history merely because the rumor spread.

**Related work.** Perception, evidence and world history.

[engine/standing.py:100](../../../engine/standing.py#L100) · [engine/standing.py:136](../../../engine/standing.py#L136) · [engine/standing.py:187](../../../engine/standing.py#L187) · [engine/town_memory.py:68](../../../engine/town_memory.py#L68)

<a id="pick-051"></a>

## 51. The Haggler’s Ear

Warlock · Genie · Starting class perk

When someone willingly offers you a trade, the two of you understand each other's words. You both know whether each item belongs to the person offering it.

**Registration.** `set-warlock-genie.07` · families warlock, mage · tags trade, language, ownership.

**Shared system.** People have language-fluency profiles; trade-related obligations have parties. A loose object’s owner field changes when someone merely picks it up. Define a willing two-party offer, make their words mutually intelligible only for it, and track rightful title distinctly from custody across theft, gifts and stock. Expose title without revealing unrelated secrets.

**Acceptance test.** Two traders who lack a common language offer a stolen ring and a legitimately purchased one. They understand the offer, and ownership is false only for the stolen ring.

**Related work.** Objects, equipment and custody · Perception, evidence and world history.

[engine/voice_profile.py:160](../../../engine/voice_profile.py#L160) · [engine/obligations.py:32](../../../engine/obligations.py#L32) · [engine/objects.py:162](../../../engine/objects.py#L162)

<a id="pick-054"></a>

## 54. The Nameless Pilgrim

Warlock · Celestial Patron · Active ability · Cooldown of 1 game day

Wear a stranger's face for an hour. Anyone who loses sight of you for a full minute will take you for a different stranger when you meet again. They still remember what you did. You can choose to let someone recognize you.

**Registration.** `set-warlock-celestial-patron.09` · families warlock, healer · tags disguise, memory, identity.

**Shared system.** An NPC recognizes an individual from actor-specific regard and timestamps; memories already store events independently. Add a temporary face and per-observer sight history. After a full minute unseen, detach recognition of that face from past deeds while preserving what occurred. Support recognition exceptions and reconcile crime, dialogue and departure on expiry.

**Acceptance test.** Two witnesses see the Pilgrim take a ring. One watches throughout; the other loses sight for a minute. Both remember the theft, but only the first identifies the returning Pilgrim unless exempted.

**Related work.** Perception, evidence and world history.

[engine/recognition.py:31](../../../engine/recognition.py#L31) · [engine/recognition.py:43](../../../engine/recognition.py#L43) · [engine/memory.py:14](../../../engine/memory.py#L14) · [engine/truth.py:534](../../../engine/truth.py#L534)

<a id="pick-069"></a>

## 69. Ear for the Truth

Rogue · Inquisitive · Active ability

Choose one claim someone just made to you. You can tell whether they believe it and whether they witnessed it firsthand. You can do this once a day for each speaker.

**Registration.** `set-rogue-inquisitive.07` · families rogue, ranger · tags truth, insight, testimony.

**Shared system.** NPC memory distinguishes firsthand experience, witness, hearsay and claims. Recent replies are stored, and some field uses already remember a per-person limit. Associate the specific spoken claim with its speaker’s belief and memory source, including an intentionally false claim and an ungrounded one. Keep a speaker-specific daily usage record; sincerity and firsthand evidence must be answered separately.

**Acceptance test.** One speaker repeats a rumor sincerely; another lies about what they personally saw. The two answers differ on belief and witness, and reading one speaker leaves the other eligible.

**Related work.** Perception, evidence and world history.

[engine/memory.py:14](../../../engine/memory.py#L14) · [engine/memory.py:32](../../../engine/memory.py#L32) · [npc/models.py:145](../../../npc/models.py#L145) · [tools/sim/field_functions_test.py:238](../../../tools/sim/field_functions_test.py#L238)

<a id="pick-096"></a>

## 96. Spare the Hand

Paladin · Oath of Vengeance · Active ability

Let a defeated foe at your mercy go free and name someone they serve. Until sunset, you can tell whenever those two come close enough to speak to each other.

**Registration.** `set-paladin-oath-of-vengeance.04` · families paladin, ranger · tags quarry, surveillance, mercy.

**New world rules.** Defeated foes can be spared. Some persistent people have schedules and a place where they can be found. Identify both a surviving foe and an actual superior. Track them after release and notify on each distinct physical meeting before sunset. Generic defeated enemies lack that persistent relationship and route.

**Acceptance test.** The spared lieutenant meets a subordinate first and the named captain twice before sunset. Only the two captain meetings reach the paladin.

**Related work.** Perception, evidence and world history.

[scenes/arc_actions.py:52](../../../scenes/arc_actions.py#L52) · [scenes/arc_actions.py:83](../../../scenes/arc_actions.py#L83) · [engine/routines.py:89](../../../engine/routines.py#L89) · [engine/clock.py:55](../../../engine/clock.py#L55)

<a id="pick-107"></a>

## 107. The Expected Guest

Warlock · Archfey Patron · Active ability · Cooldown of 1 game day

Knock on a door. Unless the person who answers resists with Resolve, they remember inviting you and the companions at your side. Ten minutes later, they realize they never invited you. They still remember what they saw you do.

**Registration.** `set-warlock-archfey-patron.02` · families warlock, bard · tags illusion, invitation, social.

**Shared system.** Influence changes an NPC's disposition. NPCs record personal memories and hearing, and combat uses a Resolve resistance check. Add a ten-minute false invitation with guest identities, an answering person, a field Resolve contest and temporary access they recognize. On expiry expose the deception without erasing what they actually witnessed.

**Acceptance test.** The porter admits the party, sees it take a book, then remembers both the visit and that the invitation was false after ten minutes. A resisting porter admits no one.

**Related work.** Perception, evidence and world history.

[scenes/field_actions.py:191](../../../scenes/field_actions.py#L191) · [engine/memory.py:97](../../../engine/memory.py#L97) · [engine/combat.py:2277](../../../engine/combat.py#L2277)
