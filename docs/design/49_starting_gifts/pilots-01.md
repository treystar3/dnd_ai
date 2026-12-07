# Three playable pilots

[Implementation plan](../49_top_200_starting_gifts.md) · [All 200 by rank](index.md)

**Prerequisites.** Creation grant, stable mechanic identity, the existing spell, hit and movement paths.

**First delivery.** Build these in the order Walk the Curse, Name the Weakness, Drag to Cover. Exercise each from a new character through a saved fight. Check that a blocked move does not grant a rescue.

<a id="pick-132"></a>

## 132. Walk the Curse

Warlock · Class-wide gifts · Active ability · Starts at rank I

You learn a necrotic Curse. Cast it on a foe to wound them on each of their next three turns. Once per fight, while your curse lasts, you can spend your action to step out of that foe's shadow beside them. The curse ends as you step through, and any wounds it had yet to deal are lost.

**Registration.** `set-warlock-class-wide.03` · families warlock · tags curse, teleport, necrotic.

**Bounded extension.** A ranked Curse already deals damage on the target's next three turns. Malefic Step already moves its caster to the cursed enemy. Its current eligibility includes any status the caster applied. Grant the necrotic Curse and a once-per-fight full-action option bound to this particular cast. Require that exact live curse, remove its remaining ticks on travel, and leave other casters' curses intact.

**Acceptance test.** After the first tick, teleport and cancel exactly the two remaining ticks. A foe with only the warlock's unrelated slow is ineligible for this gift.

**Pilot prerequisite.** Persist the granted spell line and source on the ticking curse, then identify that live cast when it is spent. Exercise the ordinary three-round cooldown in the playable test. A refused teleport leaves both curse and use intact. Test two spell lines on the same foe in a separate seeded case.

**Related work.** Spell ownership, linked effects and granted capabilities.

[data/rules/spells.yaml:45](../../../data/rules/spells.yaml#L45) · [engine/spellcraft.py:1026](../../../engine/spellcraft.py#L1026) · [engine/movement.py:61](../../../engine/movement.py#L61) · [engine/movement.py:208](../../../engine/movement.py#L208) · [engine/effects.py:298](../../../engine/effects.py#L298)

<a id="pick-062"></a>

## 62. Name the Weakness

Ranger · Monster Slayer · Active ability

Spend one turn studying a creature you can see. You learn what it resists best and one type of damage it's weak to, if it has one. You can use that damage type on your next ordinary hit.

**Registration.** `set-ranger-monster-slayer.02` · families ranger, warrior · tags weakness, analysis, weapon.

**Bounded extension.** The engine computes the actual elemental resistance multiplier, with values above one indicating weakness. Size Up currently gives a different location-based benefit. Spend a turn to report the strongest real resistance and one present weakness, including ties or none. Let the next ordinary hit optionally carry that element through normal mitigation; a miss does not consume a hit. Use effective damage factors. Neutral damage is not a weakness. Some creatures legitimately have no weakness to lend the next hit.

**Acceptance test.** Study a foe resistant to fire and weak to radiant. A miss leaves the benefit intact; a normal hit using radiant changes real damage. A neutral foe never yields a fabricated weakness.

[engine/combat.py:1465](../../../engine/combat.py#L1465) · [engine/combat.py:1505](../../../engine/combat.py#L1505) · [engine/combat.py:2367](../../../engine/combat.py#L2367) · [scenes/field_actions.py:686](../../../scenes/field_actions.py#L686) · [engine/combat.py:2395](../../../engine/combat.py#L2395) · [data/rules/elements.yaml:7](../../../data/rules/elements.yaml#L7)

<a id="pick-163"></a>

## 163. Drag to Cover

Rogue · Scout · Active ability · Once per fight

Drag a companion from your side to cover within one move. They must be willing or down at zero health. Enemies get no free swing at either of you on the way. A companion who was down gets back up with 1 health when you reach cover.

**Registration.** `set-rogue-scout.10` · families rogue, ranger · tags rescue, cover, healing.

**Bounded extension.** The battlefield can check reachable cover and move fighters, and Rescue recognizes a fallen ally eligible to rise. Build a paired move to a valid cover destination, waive both parting blows, and raise an eligible fallen companion to exactly 1 HP only after both arrive. Validate dynamic cover, blocked crossings, and entry hazards for both participants. Existing Rescue recognizes fallen ally-side companions. Extending the rule to fallen player characters would need a separate eligibility decision.

**Acceptance test.** Select blocked cover with a fallen companion. Neither moves or revives. Reach valid cover together and the companion rises at 1 HP.

**Pilot prerequisite.** The fight command must carry a companion and destination to the executor. Test two reachable covers, select the farther one within one legal move, then block the passenger. Both participants must reach the chosen cover before healing. Decide whether the ordinary Rescue lockout should also exclude a companion who falls again.

**Related work.** Combat positions, routes and contact · Companions, doubles and independent bodies.

[engine/spellcraft.py:920](../../../engine/spellcraft.py#L920) · [engine/ways.py:170](../../../engine/ways.py#L170) · [engine/healing.py:83](../../../engine/healing.py#L83) · [engine/combat.py:3006](../../../engine/combat.py#L3006) · [engine/battlefield.py:490](../../../engine/battlefield.py#L490)
