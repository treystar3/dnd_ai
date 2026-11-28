# Other bounded extensions

[Implementation plan](../49_top_200_starting_gifts.md) · [All 200 by rank](index.md)

**Prerequisites.** The tagged creation path proven by the pilots. Each card names a specific existing resolver.

**First delivery.** Batch cards that share a resolver. Start with successful maneuvers, elemental hits or wounded allies. Add an ordinary miss, ineligible target and second actor to the tests before increasing offer weights.

<a id="pick-005"></a>

## 5. Tell It Backwards

Bard · College of Lore · Starting class perk

Once per fight, when you see a foe pull off a physical maneuver, you can talk a companion through it. If they can hear you, they can try the same move once before the fight ends.

**Registration.** `set-bard-college-of-lore.03` · families bard, mage · tags maneuver, imitation.

**Bounded extension.** Martial maneuvers already have IDs, target restrictions and a result indicating whether the maneuver took effect. On a witnessed successful maneuver, offer a nearby hearing companion one temporary use of that exact maneuver. Run its usual eligibility and contest, then clear the grant on use or fight end.

**Acceptance test.** A companion copies a successful trip once. An unsuccessful disarm offers nothing. Taking the copied maneuver against an ineligible target cannot bypass its size or equipment rules.

**Related work.** Timing, reactions and interrupted actions.

[engine/martial.py:65](../../../engine/martial.py#L65) · [engine/martial.py:86](../../../engine/martial.py#L86) · [engine/martial.py:139](../../../engine/martial.py#L139)

<a id="pick-007"></a>

## 7. Packed for This

Rogue · Mastermind · Active ability · Cooldown of 1 game day

Reach into your pack for an ordinary tool or supply you could have bought in the last settlement you visited. Pay its usual price and take it out.

**Registration.** `set-rogue-mastermind.01` · families rogue, leader · tags supplies, tools, preparation.

**Bounded extension.** The game already keeps the actor’s visited settlements in order. Shops compute prices and expose a seller’s wares. Goods have stable definitions, stack counts and bag capacity. Use the existing last settlement and retain or reconstruct which ordinary supplies were actually on sale there at what price. Resolve the retroactive purchase with one debit and one inventory addition, including when away from the town.

**Acceptance test.** Leave a town selling rope but no lanterns. With enough money and space, buy the rope on the road at its recorded price. Asking for a lantern or trying with a full pack consumes neither money nor the daily use.

**Related work.** Objects, equipment and custody.

[scenes/field_actions.py:907](../../../scenes/field_actions.py#L907) · [scenes/shop_actions.py:31](../../../scenes/shop_actions.py#L31) · [scenes/shop_actions.py:52](../../../scenes/shop_actions.py#L52) · [engine/inventory.py:171](../../../engine/inventory.py#L171) · [engine/inventory.py:226](../../../engine/inventory.py#L226)

<a id="pick-010"></a>

## 10. Make the Crossing

Rogue · Scout · Starting class perk

When you cross dangerous ground, you can mark the footholds and handholds you used. While the route holds, your companions can make the same crossing without a roll.

**Registration.** `set-rogue-scout.09` · families rogue, ranger · tags climbing, crossing, allies.

**Bounded extension.** A place feature can change state and the game can resolve a risky crossing as a check. Store a successful crossing against that route, direction and current feature state. Permit companions to repeat it safely until the holds change. Loose ground described only in prose needs a persistent route reference first.

**Acceptance test.** Mark a crossing, let two companions use it without rolling, then collapse the handholds. The same exemption cannot apply to the ruined crossing or a different nearby route.

**Related work.** Combat positions, routes and contact · World geometry, traversal and physical objects.

[engine/features.py:97](../../../engine/features.py#L97) · [engine/features.py:102](../../../engine/features.py#L102) · [scenes/check_actions.py:23](../../../scenes/check_actions.py#L23)

<a id="pick-011"></a>

## 11. Show Them How

Fighter · Champion · Starting class perk

When someone sees you pull off a physical feat, you can coach them through it. One observer who accepts can try it right away using the higher of your two skill scores.

**Registration.** `set-fighter-champion.05` · families warrior · tags coaching, skill.

**Bounded extension.** Checks already calculate an actor’s attribute contribution, situational modifiers and outcome. Capture the successful physical feat, its relevant score and who saw it. Offer one immediate attempt to a consenting observer using the better skill score while retaining the observer’s own situational modifiers.

**Acceptance test.** A strong observer keeps their better score. A weaker observer borrows the champion’s score for that climb, keeps their own equipment penalty, and cannot bank the lesson for another feat.

[engine/checks.py:22](../../../engine/checks.py#L22) · [engine/checks.py:46](../../../engine/checks.py#L46) · [scenes/check_actions.py:23](../../../scenes/check_actions.py#L23)

<a id="pick-021"></a>

## 21. Spell Thief

Rogue · Arcane Trickster · Active ability · Cooldown of 1 game day

When you see a friend or foe cast a ranked spell, you can copy it. At first you can copy spells at Rank I. As you gain levels, you can copy them at higher ranks. If a spell is too strong for you, you get the strongest version you can cast. Cast your copy once before your next rest and pay that version’s usual mana cost.

**Registration.** `set-rogue-arcane-trickster.06` · families rogue, mage · tags spell, copying, mana.

**Bounded extension.** Ranked spells have a form, rank ceiling, mana calculation and spell-line identities. Learning higher ranks normally persists them. Observe the actual ranked cast and grant the witness one temporary copy, capped at the witness’s rank. Charge ordinary mana when the copy is cast, expire it at rest, and keep it out of permanent spell progression.

**Acceptance test.** At Rank I, copy a higher-rank spell. Cast its Rank I effect once for Rank I mana. Resting erases an unspent copy; it does not refresh the acquisition’s 24-hour cooldown.

**Related work.** Spell ownership, linked effects and granted capabilities.

[engine/spells.py:40](../../../engine/spells.py#L40) · [engine/spells.py:72](../../../engine/spells.py#L72) · [engine/spells.py:93](../../../engine/spells.py#L93) · [engine/spells.py:178](../../../engine/spells.py#L178)

<a id="pick-032"></a>

## 32. Lay the Shadow Low

Sorcerer · Shadow Sorcery · Active ability · Once per fight

Draw a foe's shadow to your feet from up to twenty paces away. Until the end of your next turn, the next two melee attacks against the shadow can wound the foe. Roll each attack against the foe's usual defenses.

**Registration.** `set-sorcerer-shadow-sorcery.10` · families mage, warlock · tags shadow, melee, reach.

**Bounded extension.** Melee access checks location and engagement separately from the defender’s hit roll. Active effects already record source, target, expiry and charges. Store a targetable shadow at the caster’s feet linked to the owner. Check melee reach against the shadow, roll against the owner, and spend one of two attacks even on a miss. Expire at the end of the caster’s next turn.

**Acceptance test.** Two allies attack the local shadow of an armored foe across the field. The first misses, the second can wound the owner, and a third cannot use the shadow.

**Related work.** Combat positions, routes and contact.

[engine/battlefield.py:271](../../../engine/battlefield.py#L271) · [engine/combat.py:1276](../../../engine/combat.py#L1276) · [engine/effects.py:48](../../../engine/effects.py#L48)

<a id="pick-034"></a>

## 34. Follow My Lead

Rogue · Assassin · Starting class perk

When you lead your companions past a lookout, roll Stealth as if you were alone. If you get through unseen, everyone following you does too. They have to take the same route while it's still clear.

**Registration.** `set-rogue-assassin.10` · families rogue · tags stealth, allies, infiltration.

**Bounded extension.** The encounter Stealth check explicitly applies party and scout adjustments. World Stealth already resolves a degree against a witness. Give a leading Assassin a solo Stealth roll. Carry that one result through the companions’ passage at the same lookout and route while clear, including the world and encounter entries.

**Acceptance test.** An Assassin with noisy followers passes the same lookout on one solo success. A companion taking another route or approaching after the lookout returns receives no cover.

[engine/party.py:339](../../../engine/party.py#L339) · [scenes/camp_actions.py:181](../../../scenes/camp_actions.py#L181) · [scenes/check_actions.py:160](../../../scenes/check_actions.py#L160)

<a id="pick-040"></a>

## 40. Latchjaw

Barbarian · Path of the Beast · Starting class perk

Your jaw lengthens when you bite. On a hit, you can clamp your teeth around your target without dealing damage. Your hands stay free. The target stays in your jaws until you let go or they break free.

**Registration.** `set-barbarian-path-of-the-beast.01` · families berserker, druid · tags bite, grapple.

**Bounded extension.** A successful martial control effect can tag a target grappled, record the source and engage both fighters. Offer a bite-hit replacement before damage. Make the hold jaw-specific, leave both hand slots available and provide a break or release condition rather than a fixed-round pin.

**Acceptance test.** Bite and hold a foe while both hands remain usable. Deal no bite damage, prevent escape until the grip breaks, then allow ordinary movement.

[engine/martial.py:129](../../../engine/martial.py#L129) · [engine/effects.py:129](../../../engine/effects.py#L129) · [engine/equipment.py:23](../../../engine/equipment.py#L23)
