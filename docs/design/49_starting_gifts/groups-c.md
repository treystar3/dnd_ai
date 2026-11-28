# What characters perceive, believe and foresee

[Build plan](../49_top_200_starting_gifts.md) · [All 200 assignments](assignments.md)

<a id="c121"></a>

## c121 · Perception, signals and evidence

**What the player gains.** An Alchemist can catch a warning before the guard hears it and release it somewhere else. A Druid can question a hedge about the traveler who brushed it that morning.

**Know Your Quarry** is a Ranger creation perk. “When you see a creature or its tracks, you can make it your quarry. While it’s your quarry, you always know which direction it’s in.” Choosing a new quarry replaces the old one. The player can type “Mark the guard as my quarry” or select the creature or its prints in the Character pane. To get a bearing, they can ask “Which way is my quarry?” The bearing follows the individual through movement and reloads. Prints reveal no one's name. This supports pillars 1 and 6.

In a Greywood playthrough, a Ranger marked dire wolf tracks, reopened the game, and followed them into an encounter with two dire wolves. The original track maker kept the mark. The regression tests also cover a moving guard, concealed combatants, roadside signs and tracks at a den. [Bearings](../../../tools/sim/quarry_bearing_c121_test.py) · [Evidence](../../../tools/sim/quarry_evidence_c121_test.py) · [Dens and roads](../../../tools/sim/quarry_track_sources_c121_test.py)

A sound needs a source, a place, a time and a volume. Let the engine determine which listeners can hear it before dispatching reactions such as the camp alarm. An observation can carry just what that sense supplies. Touch might leave scent and warmth while revealing nothing about a traveler’s name. Give each observer or object the history its rule can read, with a source and a retention window. The same records should supply the field action, any witness memory and the facts handed to the narrator. A missing trace yields an empty answer.

**First pair.** With Bottle a Sound, uncork an empty bottle as a shout begins within five paces. Ring a separate bell at the same instant. The first guard hears the bell alone. Carry the sealed bottle elsewhere, reload and open it. Listeners there hear the shout once at its original volume. For Green Speech, have a traveler brush a living hedge and another walk past. Touch the hedge that day and recover only the first traveler’s pressure, warmth and scent. Ask the next day and yesterday’s contact is gone. [Bottle a Sound](perception-01.md#pick-003) · [Green Speech](perception-03.md#pick-115) · [Hearers](../../../engine/presence.py#L38) · [Camp alarm](../../../scenes/camp_actions.py#L428) · [Memory](../../../engine/memory.py#L97) · [Viewer access](../../../engine/truth.py#L71)

<a id="c122"></a>

## c122 · Public identity, reputation and recognition

**What the player gains.** A Swashbuckler can earn fame or a bounty under a chosen name. A Mastermind can circulate a rumor and learn who took the trouble to challenge it.

Keep the actual actor on a deed for possessions, costs and rewards. Record the face and name each witness could identify when it happened. Today witness memories point directly to the actor and town heat sits on the player. Give public standing and wanted notices an identifiable subject, keep each observer’s sources for connecting two names, and settle a legal incident by its own ID. Let news carry a claim, its origin and who challenged or investigated it. Dialogue, trade and the watch should use the knowledge available to that person.

**First pair.** In Masked Cavalier, two guards see the same masked theft and one sees the unmasking. Reload and approach each in plain clothes before they exchange news. Only the informed guard connects the theft. Settle the bounty, then return in disguise and check that the incident is settled there too. For Put the Word Out, seed a false rumor. By tomorrow it has reached people in town and the character hears who disputed it or sought its source. Looking up the alleged deed still yields no incident. [Masked Cavalier](identity-01.md#pick-001) · [Put the Word Out](identity-01.md#pick-012) · [Witness memories](../../../engine/reactions.py#L153) · [Standing and news](../../../engine/standing.py#L100) · [Town heat](../../../engine/law.py#L133)

<a id="c123"></a>

## c123 · Agreements, conditions and commitments

**What the player gains.** A Bard can bargain for someone’s word and feel a knowing breach. A Rogue can decide in advance what event is worth spending a particular item on.

Use the existing obligation record for parties, terms and how an agreement ends. When a gift must enforce a freely named condition, resolve those words at preparation into a test against events the engine can observe. Check the parties, consent where required, subject, timing and whose decision caused the act. Clarify an unresolved term before binding anyone or setting aside an item. Ordinary spoken promises remain claims in the listener’s memory. A knowing breach needs evidence of the signer’s knowledge and choice. Read the particular item through c116 and use the ordinary item action at the right moment through c118.

**First pair.** For Word of Honor, offer an exchange of promises to keep a particular ring. Try refusal, then mutual agreement. After reload, knowingly giving the ring away alerts the other signer. Having it stolen produces no breach. For Contingency, set aside one carried healing item for an ally’s fall, then reload. The first qualifying fall uses that item immediately without spending an action. A second fall cannot spend it again. Rest before the fall in a separate run and the item stays available in the pack. [Word of Honor](identity-02.md#pick-109) · [Contingency](turns-01.md#pick-002) · [Obligations](../../../engine/obligations.py#L32) · [Deed events](../../../engine/domain_events.py#L182) · [Fight item use](../../../services/fight.py#L750) · [Owner’s memory rules](../../../GOALS.md#owners-decisions)

<a id="c124"></a>

## c124 · Intent, forecasts and alternate outcomes

**What the player gains.** A Rogue can act on a foe’s disclosed opening plan. A Diviner can see what opening a particular door would set in motion and still choose to leave it shut.

Enemy turns currently select their move when they execute. An intent that the player can act on needs an actor, action, target and the moment it was declared. Save it once disclosed. Recheck legality when it comes due. For a hypothetical action, extend the existing fight preview pattern to the particular world resolver involved. Run the action and the first affected actors’ responses on a copy, including their random streams, clock, facts and pending reactions. Return only what the gift reveals. Commit the real use or recharge separately from the events inside the vision.

**First pair.** In Pick Your Moment, choose a visible foe and learn its opening move and target. Let a willing companion take their first turn just before it. If the target remains in reach, the disclosed attack happens once. If the companion moves the target out of reach, the engine rechecks the attack. Declining preserves the ordinary order. For The Choice Behind the Door, place a guard behind a closed door. Touch it and see the guard’s immediate reaction to opening it. The real door stays closed and the guard unaware. Open it under the same conditions and compare the reaction and subsequent random draws against an equivalent run. [Pick Your Moment](turns-01.md#pick-015) · [The Choice Behind the Door](perception-01.md#pick-042) · [Enemy turns](../../../engine/combat.py#L3442) · [Preview on a copy](../../../engine/combat.py#L4038) · [Ground forecast](../../../engine/ground.py#L12) · [Locks](../../../engine/locks.py#L44)
