# Combat positions, routes and contact

[Implementation plan](../49_top_200_starting_gifts.md) · [All 200 by rank](index.md)

**Prerequisites.** Existing zones, engagement, cover, crossings and which participant is moving.

**First delivery.** Start with a specific guard, the person under protection and a traversable route. Add a positional relation when two valid moves inside one zone have different outcomes. Publish crossings once so hazards and reactions resolve consistently.

<a id="pick-017"></a>

## 17. Walk Them Back

Fighter · Battle Master · Starting class perk

When you hit a foe your size in melee, you can give up the damage to drive them back three paces. You advance with them. If someone else is attacking you, you can keep the foe between you and that attacker.

**Registration.** `set-fighter-battle-master.02` · families warrior, leader · tags melee, push.

**Shared system.** The existing shove can break contact within a zone. Battlefield access already distinguishes a protected target, engagements and reach. Offer displacement instead of damage, advance both fighters, and remember which attacker the foe screens. The ordinary shove does not establish a three-pace displacement or put the foe between this specific pair.

**Acceptance test.** Shove an equal-sized opponent toward a doorway. Both fighters advance, deal no hit damage, and only the chosen attacker loses its direct approach. A larger foe remains in place.

**Related work.** Timing, reactions and interrupted actions.

[engine/combat.py:2535](../../../engine/combat.py#L2535) · [engine/battlefield.py:239](../../../engine/battlefield.py#L239) · [engine/battlefield.py:271](../../../engine/battlefield.py#L271)

<a id="pick-023"></a>

## 23. Carry Them Out

Artificer · Battle Smith · Starting class perk

When you lift someone your size or smaller, touch their clothes to yours. The fabric takes their weight. You can run at full speed and fight with one hand free until you set them down.

**Registration.** `set-artificer-battle-smith.06` · families artisan, warrior, summoner · tags carrying, rescue.

**Shared system.** Bodies expose size and carrying limits. Battlefield movement computes pace. Rescue already checks for an eligible fallen ally. Maintain a carrier/passenger relation across movement, combat and setting down. Carrying the ally must consume one hand while preserving speed, and the passenger must move with the carrier without an accidental heal.

**Acceptance test.** Carry an equal-sized ally across a boundary and fight one-handed at full pace. A two-handed action is unavailable, and setting the ally down restores independent movement at that location.

**Related work.** Companions, doubles and independent bodies.

[engine/body.py:87](../../../engine/body.py#L87) · [engine/battlefield.py:328](../../../engine/battlefield.py#L328) · [engine/healing.py:86](../../../engine/healing.py#L86)

<a id="pick-053"></a>

## 53. Turn the Edge

Warlock · Hexblade · Starting class perk

Once per round, when you parry an armed foe, choose where their weapon goes. Knock it harmlessly aside or guide the swing so it hits an object within their reach.

**Registration.** `set-warlock-hexblade.08` · families warlock, warrior · tags parry, redirect, weapon.

**Shared system.** A blocked or missed melee swing can feed an existing riposte. Armed eligibility is currently inferred from the fighter’s category. Record the actual parry and wielded weapon. Let the defender redirect that one attack into a reachable object and apply its durability or interaction, with a knock-aside option and a once-per-round limit.

**Decision before shipping.** Recommended reading: a normal deflection lets the parried attack finish harmlessly. Steering it into a reachable object is the perk’s added benefit. Confirm how the object takes the impact.

**Acceptance test.** Parry a swordsman beside a hanging rope. Redirect the blade into the rope rather than the Warlock; a second parry that round and an ordinary dodge offer no redirection.

**Related work.** Objects, equipment and custody · Timing, reactions and interrupted actions.

[engine/combat.py:1910](../../../engine/combat.py#L1910) · [engine/martial.py:77](../../../engine/martial.py#L77) · [engine/objects.py:176](../../../engine/objects.py#L176)

<a id="pick-060"></a>

## 60. Invite the Cut

Bard · College of Swords · Active ability · Once per round

Give a foe in melee what looks like a clear opening. If they attack you on their next turn and miss, you can slip to either side of them and strike back at once.

**Registration.** `set-bard-college-of-swords.04` · families bard, warrior · tags feint, riposte.

**Shared system.** Riposte already attacks a melee foe after a miss once per round. Position uses rows, guard lines and engagements. Let the Bard invite a particular foe, then choose an available near-side or far-side tactical position before the free strike. Preserve normal reach and resolve possible movement hazards before damage. Establish which side of this individual the Bard occupies and how that affects access after the riposte. A generic “in melee” position loses this choice.

**Decision before shipping.** The reading draft offers the foe an opening on its next turn. I recommend that taking the bait use its ordinary attack. Confirm that the perk does not grant an immediate attack, and expire the opening after that turn.

**Acceptance test.** Invite the front guard. A different foe’s miss does nothing. The guard’s miss offers both legal positions; choosing the far side changes the Bard’s actual position before the strike.

**Related work.** Timing, reactions and interrupted actions.

[engine/combat.py:1910](../../../engine/combat.py#L1910) · [engine/battlefield.py:490](../../../engine/battlefield.py#L490) · [engine/battlefield.py:511](../../../engine/battlefield.py#L511) · [engine/battlefield.py:36](../../../engine/battlefield.py#L36)

<a id="pick-061"></a>

## 61. The Spare Hand

Fighter · Class-wide gifts · Starting class perk

When a foe misses you in melee, use your free hand to catch their shield, grab their sleeve or seize their weapon arm. A shield caught this way can’t block. Grabbing an arm or its sleeve keeps them from using that arm. They have to break your grip first.

**Registration.** `set-fighter-class-wide.01` · families warrior · tags melee, grapple.

**Shared system.** Melee misses, engagements and equipment hand occupancy are already resolved. A generic grapple can tie two fighters together. Persist a limb- or gear-specific hold tied to the free hand and the opponent. Deny only the use of what was seized, and release the hand on escape, separation or incapacitation.

**Decision before shipping.** The proposal treats holding a sleeve as pinning the arm inside it. The feasibility notes limit the hold to the part seized and give a shield example. The owner still needs to settle what a sleeve grip prevents.

**Acceptance test.** Seize the shield arm after a missed swing. The foe can still swing its other weapon but cannot use the held shield until it escapes; holding a two-handed weapon prevents the grab.

**Related work.** Timing, reactions and interrupted actions.

[engine/combat.py:1897](../../../engine/combat.py#L1897) · [engine/equipment.py:23](../../../engine/equipment.py#L23) · [engine/martial.py:129](../../../engine/martial.py#L129) · [engine/battlefield.py:457](../../../engine/battlefield.py#L457)

<a id="pick-070"></a>

## 70. Night Ferry

Sorcerer · Shadow Sorcery · Active ability · Cooldown of 1 game day

Choose two patches of shade you can see, both within 20 paces of you. For one round, anyone can step into either patch and walk out of the other. You can close the passage early.

**Registration.** `set-sorcerer-shadow-sorcery.04` · families mage, warlock · tags portal, shadow, movement.

**Shared system.** Concealment and illumination are real terrain/effect properties, and entering a zone already resolves movement consequences. Create a temporary two-ended passage between genuinely shaded, visible locations. Let every actor traverse either way for one round, including enemies; apply exit hazards once, allow early closure, and remove both endpoints together.

**Acceptance test.** An ally crosses from A to B and an enemy returns from B to A before closure. A lit patch is invalid and neither endpoint remains after closure or expiry.

**Related work.** World geometry, traversal and physical objects.

[engine/spellcraft.py:913](../../../engine/spellcraft.py#L913) · [engine/battlefield.py:490](../../../engine/battlefield.py#L490) · [engine/ways.py:170](../../../engine/ways.py#L170)

<a id="pick-071"></a>

## 71. Pass Their Guard

Rogue · Swashbuckler · Starting class perk

Once on your turn, when you hit a foe in melee, you can slip straight past them without taking a parting blow from that foe. Go to their far side, or reach someone they were guarding if you can get there in one move.

**Registration.** `set-rogue-swashbuckler.01` · families rogue, warrior · tags melee, movement, guard.

**Shared system.** Breach already reaches a protected enemy within one tactical step. Parting blows have an explicit list of attackers and Shift can end an engagement cleanly. Unlock an optional once-on-own-turn movement immediately after the successful melee hit. Bypass only the struck guard’s parting blow, preserve other guards, and select the far side or the person actually guarded within one move. Represent the opposite side and the specific protected person. Use explicit cover assignments when available. General zone protection does not identify whom the struck guard was protecting.

**Decision before shipping.** Decide whether slipping past spends normal movement. I recommend granting the reposition on the hit, with the printed one-move distance and usual hazards. Only the foe struck loses its parting blow.

**Acceptance test.** Hit one of two guards and pass through to the mage in one move. The struck guard gets no parting blow; the other guard retains any otherwise legal response.

**Related work.** Timing, reactions and interrupted actions.

[engine/movement.py:90](../../../engine/movement.py#L90) · [engine/movement.py:151](../../../engine/movement.py#L151) · [engine/combat.py:3006](../../../engine/combat.py#L3006) · [engine/combat.py:3618](../../../engine/combat.py#L3618) · [engine/battlefield.py:239](../../../engine/battlefield.py#L239) · [engine/battlefield.py:260](../../../engine/battlefield.py#L260)

<a id="pick-075"></a>

## 75. A Thief's Exit

Rogue · Thief · Active ability · Once per fight

When a foe misses you in melee, slip through its space. You may shut a door, overturn a chair or pull a companion after you as part of the move.

**Registration.** `set-rogue-thief.09` · families rogue · tags evasion, movement, ally.

**Shared system.** Melee misses, disengagement and ground interactions already resolve independently. A named zone can be reached only through a real connection. Add one reactive movement bundle: slip past the specific attacker and commit one legal door, furniture or willing-companion interaction during that movement. Persist the resulting obstacle or ally position instead of giving only a narration or balance penalty.

**Acceptance test.** Guard misses at a doorway. Slip across with a companion or shut the door behind you, not both. The closed door then affects pursuit; an inaccessible door is never offered.

**Related work.** Timing, reactions and interrupted actions.

[engine/combat.py:1897](../../../engine/combat.py#L1897) · [engine/ways.py:170](../../../engine/ways.py#L170) · [engine/combat_improv.py:90](../../../engine/combat_improv.py#L90) · [engine/features.py:102](../../../engine/features.py#L102)
