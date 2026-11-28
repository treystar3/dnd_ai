# Combat positions, routes and contact

[Implementation plan](../49_top_200_starting_gifts.md) · [All 200 by rank](index.md)

**Prerequisites.** Existing zones, engagement, cover, crossings and which participant is moving.

**First delivery.** Start with a specific guard, the person under protection and a traversable route. Add a positional relation when two valid moves inside one zone have different outcomes. Publish crossings once so hazards and reactions resolve consistently.

<a id="pick-139"></a>

## 139. Tide Pool Door

Druid · Circle of the Sea · Active ability · Cooldown of 1 game day

Link two pools you have touched today. For one minute a swimmer can dive into either pool and surface in the other.

**Registration.** `set-druid-circle-of-the-sea.06` · families druid · tags water, portal.

**Shared system.** Real places and world objects can serve as saved anchors, the clock tracks game days, and relocation can enter another place. Record distinct traversable pools physically touched by the caster that day. Attach a temporary two-way passage to them for swimmers, validating each entry, expiry and destination for travelers other than the caster.

**Acceptance test.** Touch two pools, link them and let another swimmer travel out and back. Yesterday's pool cannot be selected, and the passage closes after one minute.

**Related work.** World geometry, traversal and physical objects.

[engine/objects.py:84](../../../engine/objects.py#L84) · [world/loader.py:65](../../../world/loader.py#L65) · [engine/clock.py:34](../../../engine/clock.py#L34) · [scenes/world.py:825](../../../scenes/world.py#L825)

<a id="pick-143"></a>

## 143. Under the Giant

Ranger · Hunter · Starting class perk

When a creature larger than you misses you with a melee attack, you can move through its space and strike from the far side. You can do this once per round.

**Registration.** `set-ranger-hunter.05` · families ranger · tags counter, giants, movement.

**New world rules.** Melee resolves hit or miss, fighters have sizes and can engage, and flanking is already checked. Offer the once-a-round reaction after a larger foe's miss. The field lacks spaces on opposite sides of an individual. Define a real positional result before promising one.

**Acceptance test.** Two larger foes miss in one round. Only one can be crossed and countered, and crossing changes the attacker's side.

[engine/combat.py:1276](../../../engine/combat.py#L1276) · [engine/martial.py:57](../../../engine/martial.py#L57) · [engine/combat.py:2421](../../../engine/combat.py#L2421) · [engine/battlefield.py:42](../../../engine/battlefield.py#L42)

<a id="pick-151"></a>

## 151. The Dome Gives Way

Warcraft Priest · Discipline · Active ability · Once per fight

Raise a dome five paces across for three rounds. Attacks coming in deal half damage. The first attack going out gets through, then the dome falls.

**Registration.** `set-warcraft-priest-discipline.05` · families healer, guardian · tags barrier, damage_reduction, area.

**Shared system.** A barricade alters edges around a fight zone, and combat damage passes through a mitigation pipeline. Record a three-round directional barrier, decide which actors are inside a five-pace dome, and distinguish attacks crossing in from those crossing out. End after the first outward attack resolves.

**Acceptance test.** An incoming hit is halved, two occupants attacking each other do normal damage, and the first outward strike ends protection before the next hit.

[engine/spellcraft.py:845](../../../engine/spellcraft.py#L845) · [engine/battlefield.py:42](../../../engine/battlefield.py#L42) · [engine/damage.py:103](../../../engine/damage.py#L103)

<a id="pick-180"></a>

## 180. Let It Run

Ranger · Hunter · Starting class perk

When a creature you've been hunting flees after you've wounded it, you can let it pass without striking at it. If you do, you can follow its trail at a run for an hour without losing it.

**Registration.** `set-ranger-hunter.04` · families ranger · tags tracking, quarry, pursuit.

**Shared system.** Combat tracks a quarry, who wounded whom, retreat and parting attacks. World search can find a contracted prey and discovery has actual tracks. Capture the choice to forgo the attack on a wounded quarry's departure, preserve that creature's identity across scenes, and record its real route for an hour of pursuit.

**Acceptance test.** Wound one of two identical wolves. Only voluntarily sparing the escaping wounded wolf gives a trail to that individual for the next hour.

**Related work.** Public identity, agreements and social choices · Perception, evidence and world history.

[engine/combat_perks.py:128](../../../engine/combat_perks.py#L128) · [engine/combat.py:3006](../../../engine/combat.py#L3006) · [engine/discovery.py:83](../../../engine/discovery.py#L83) · [scenes/world.py:4789](../../../scenes/world.py#L4789)

<a id="pick-181"></a>

## 181. A Shield for Two

Paladin · Class-wide gifts · Starting class perk

When a willing person holds your shield arm, both of you gain your shield's protection and can move together at the slower person's pace.

**Registration.** `set-paladin-class-wide.03` · families paladin, guardian · tags shield, escort, guard.

**Shared system.** Shields contribute equipment defenses and battle movement has pace. Interpose already ties a guardian to one nearby ally. Model the willing person's grip, a shared shield contribution and paired movement at the slower pace. Break the link if they release the arm, separate, or the shield is removed.

**Acceptance test.** A fast bearer moves with a slow ally and both gain the one shield's benefit. Releasing the arm restores separate speed and defense.

[engine/combat.py:695](../../../engine/combat.py#L695) · [engine/combat.py:3698](../../../engine/combat.py#L3698) · [engine/battlefield.py:327](../../../engine/battlefield.py#L327)

<a id="pick-188"></a>

## 188. Falling Star

Warlock · Celestial Patron · Active ability · Once per fight

Call down a falling star on your area or an adjoining one. Everyone can see where it will land. It strikes at the start of your next turn, dealing a radiant hit to each creature still there. Any one of those creatures can choose to take double damage to spare the rest.

**Registration.** `set-warlock-celestial-patron.06` · families warlock, healer · tags radiant, area, sacrifice.

**Shared system.** Spellcraft targets real areas, and turn-start and windup logic provides delayed resolution. Radiant is a wheel element. Place a visible mark in the caster's or an adjoining area, resolve from current occupancy at the caster's next turn, and collect at most one volunteer before damage. Include both sides.

**Acceptance test.** One foe leaves and one ally enters before impact. If a remaining creature volunteers it takes the doubled hit and every other occupant takes zero.

[engine/spellcraft.py:80](../../../engine/spellcraft.py#L80) · [engine/combat.py:3333](../../../engine/combat.py#L3333) · [engine/ground.py:12](../../../engine/ground.py#L12) · [data/rules/elements.yaml:70](../../../data/rules/elements.yaml#L70)

<a id="pick-189"></a>

## 189. Twin Orbits

Wizard · Graviturgy Magic · Active ability · Once per fight

For one round, link two willing creatures you can see. Whenever one moves, the other can move the same distance toward it, even across open air.

**Registration.** `set-wizard-graviturgy-magic.04` · families mage · tags ally, gravity, movement.

**Shared system.** Movement can relocate and exchange fighters, while the battlefield computes distances between areas. Link two consenting creatures for one round. On a move offer the other a bounded follow toward the mover, including an otherwise unwalkable air crossing. Never retrigger on the granted follow.

**Acceptance test.** Have A move once and B choose to follow across a gap. Verify A gets no follow from B's granted motion and a later normal move can still trigger the link.

**Related work.** World geometry, traversal and physical objects.

[engine/movement.py:228](../../../engine/movement.py#L228) · [engine/battlefield.py:422](../../../engine/battlefield.py#L422) · [engine/battlefield.py:490](../../../engine/battlefield.py#L490)

<a id="pick-198"></a>

## 198. Brimstone Toll

Warlock · Fiend Patron · Active ability · Once per fight

Curse a doorway or narrow passage for three rounds. To cross safely, a creature must leave one item it carries at the threshold. Anyone who crosses without paying takes heavy fire damage.

**Registration.** `set-warlock-fiend-patron.06` · families warlock · tags fire, boundary, toll.

**Shared system.** A battle edge can be sealed, crossing effects already fire on zone entry, and inventory can put a real item on the ground. Attach a three-round toll to a specific edge. Pause before crossing for payment from the traveler's own belongings or inflict the heavy fire hit. Make deposited items retrievable and give NPCs a choice.

**Acceptance test.** Two creatures cross in opposite directions. A payer leaves exactly one retrievable item and takes no damage. The other takes fire once for that crossing.

[engine/spellcraft.py:882](../../../engine/spellcraft.py#L882) · [engine/spellcraft.py:1013](../../../engine/spellcraft.py#L1013) · [engine/inventory.py:338](../../../engine/inventory.py#L338) · [engine/damage.py:706](../../../engine/damage.py#L706)
