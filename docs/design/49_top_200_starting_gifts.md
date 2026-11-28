# 49. Building Meravia’s 200 starting gifts in 12 groups

**Design proposal · November 26, 2026.** Reserve **c113–c124**. Each number belongs to a rule the engine can use for many gifts. Each of the 200 designs keeps its existing catalogue key, original rank and class tags. A future addition that uses an existing rule needs a definition and a playable example. It does not need its own resolver.

[Find a gift and its build group](49_starting_gifts/assignments.md) · [Read the original cards by rank](49_starting_gifts/index.md) · [Open card rulings](49_starting_gifts/rulings.md)

The c114 equipment plan records the owner's per-weapon Ignite rule and proposes how to handle every generated weapon and armor effect, including existing gear. [Equipment audit and build order](49_starting_gifts/gear-effect-scope.md) · [Dual wielding and Ignite](49_starting_gifts/groups-a.md#dual-wielding-and-the-ignite-weapon-property)

**Pre-build results.** Three checks at revision `2afd0c3` found that the watch applies the same fine to guards with different knowledge, a fight accepts the next input after the runner has completed both crossings, and the world can resolve a matching key but cannot yet predict that action or make a gate fall when its support goes. The build order below starts with those verified boundaries. [Test results and reproduction](49_starting_gifts/prebuild_checks.md)

## What each group delivers

For gifts the player activates, support a typed request and a choice in the Character pane. Both inputs resolve the same rule. Include a short example in the pane so players can see what to type.

**First playable trial.** Masked Cavalier now has a creation-to-reload test covering a witnessed crime, a privately resumed disguise, settlement under either face and a gift to the temple. [Read the trial](49_starting_gifts/masked_cavalier_trial.md)

| ID | What becomes possible in play | Gifts owned |
|---|---|---:|
| [c113](49_starting_gifts/groups-a.md#c113) | Pick a class perk, lend a skill, or use one part of a gift on its own cooldown. | 6 |
| [c114](49_starting_gifts/groups-a.md#c114) | Change how a particular hit lands, share a wound, or act on the damage actually prevented. | 18 |
| [c115](49_starting_gifts/groups-a.md#c115) | Choose actual cover, move two creatures together, or change who can reach whom. | 24 |
| [c116](49_starting_gifts/groups-a.md#c116) | Mark, trade, recall or exchange the same physical object wherever it goes. | 19 |
| [c117](49_starting_gifts/groups-b.md#c117) | Copy, lend, redirect or spend a particular casting of a spell. | 19 |
| [c118](49_starting_gifts/groups-b.md#c118) | Interrupt an action at a legal moment and resume what remains of the turn. | 13 |
| [c119](49_starting_gifts/groups-b.md#c119) | Create or alter a real crossing, support, opening or mechanical connection. | 30 |
| [c120](49_starting_gifts/groups-b.md#c120) | Direct a companion, act through another body, or use the capabilities of a changed form. | 20 |
| [c121](49_starting_gifts/groups-c.md#c121) | Catch a sound, read a trace, or learn something a particular witness could know. | 27 |
| [c122](49_starting_gifts/groups-c.md#c122) | Earn standing or a bounty under another name and let individual witnesses connect the identities. | 6 |
| [c123](49_starting_gifts/groups-c.md#c123) | Make a promise, set a condition, or bind an effect to a specific event in the world. | 13 |
| [c124](49_starting_gifts/groups-c.md#c124) | Read a committed intent or preview the consequence of a possible choice. | 5 |

The count is the number of gifts each group owns end to end. For example, **Walk the Curse** belongs to c117 because the defining choice is to give up the rest of *your* curse. It also uses c115 to land in a legal position. The c117 owner proves the whole exchange works. Both groups keep their numbers as more of their assigned gifts become playable.

## Four additional starting abilities

These four additions sit alongside the original 200 ranked picks. The names below are working titles for the mechanics. The usual tags and naming pool apply when an ability is offered.

| Working title | Approved card text | Build group |
|---|---|---|
| **Defer Your Action** | Skip your turn. On your next turn, you can take one extra action. | [c118 · Action order](49_starting_gifts/groups-b.md#c118) |
| **Rain of Arrows** | Choose an area within bowshot. Make one bow attack at 70% damage against everyone there, including allies. | [c114 · Weapon hits](49_starting_gifts/groups-a.md#c114) |
| **Detect Magic** | You sense active magic nearby and can tell where it’s coming from. | [c121 · Perception](49_starting_gifts/groups-c.md#c121) |
| **Chalk Door** | Draw the outline of a door on a wall with chalk. Your magic turns the drawing into a real door. For 15 minutes, anyone can open it from either side and step through. | [c119 · World terrain](49_starting_gifts/groups-b.md#c119) |

- **Defer Your Action.** A fighter skips a turn while an enemy holds up its shield. When the shield drops, the fighter chooses each action in turn and pays its usual cost. Check that saving between turns preserves exactly one extra action and that ordinary turn effects happen once. Share the saved-action rule with Bank a Beat, whose distinctive benefit is interrupting another creature. [Bank a Beat](49_starting_gifts/turns-01.md#pick-009)
- **Rain of Arrows.** Start at 70% of the technique’s base damage per target, before armor. Roll separately against each creature using its usual cover and defenses. Spend the action and stamina once for the volley. For the playtest, place an allied Fighter and two bandits at the gate, with a scout by the wagon. A volley aimed at the gate makes three attack rolls, one against the Fighter and one against each bandit. The scout stays clear. Use a distinct ground-targeted technique so the existing single-target Barrage keeps its behavior. [Barrage](../../data/rules/ability_traits.yaml#L106) · [Martial damage shares](../../data/rules/martial.yaml#L16) · [Area targeting](../../engine/spellcraft.py#L80)
- **Detect Magic.** In a room with two identical chests, the spell should point out the chest under a ward. Its maker and trigger are separate discoveries. A second cast after someone dispels the ward should find that the magic is gone. Use the effects the engine can locate. [A Spell’s Handwriting](49_starting_gifts/magic-02.md#pick-146)
- **Chalk Door.** Use the room or passage directly beyond the wall as the destination. Let a companion return through the same door at minute 14. Reopen the save and check that the opening vanishes at minute 15, with everyone still on the side they reached. A wall needs a recorded space on the far side. A ward prevents the caster from opening a door there. The spell supplies the chalk. [Temporary crossings](49_starting_gifts/groups-b.md#c119) · [The Door on the Left](49_starting_gifts/traversal-02.md#pick-103)

## Build order

1. **Deliver three gifts through normal character creation.** Start with the offer and grant path in c113. Use just enough of c117 and c115 for **Walk the Curse**, c114 for **Name the Weakness**, and c115 for **Drag to Cover**. The Warlock gives up damage for position, the Ranger spends a turn studying a foe and can exploit a real weakness on a later hit, and the Scout chooses whom to save and where to take them. Finish each through normal input and a reopened campaign. Open the matching pool to a card only when its full promise works.
2. **Build Masked Cavalier early.** Take the smallest usable piece of c121, what a named witness saw, directly into c122. Let a Rogue earn a bounty under an alias and return to the same guard in plain clothes. Check two guards who know different things, a helpful deed under the same alias, and a second player. This also proves a build-defining creation perk all the way through. In parallel, c116 can prove durable object identity with **Change Pockets** and **Claim the Hoard**.
3. **Build demanding rules in pairs.** Prove action order in c118 before enabling optional mid-action choices. Establish measured endpoints and support in c119 before enabling cards that distinguish two ledges in one zone. Start c120 with simple commands and add passenger travel or a remote viewpoint after its movement and perception prerequisites work. Expand c121 from the first witness into sound and evidence. The linked group pages give a second use and a failure case for each rule.
4. **Combine working rules, then expand the pools in batches.** Start c123 with conditions the engine already observes. Add identity, title or knowledge conditions as c116, c121 and c122 can answer them. Start c124 with a foe’s actual committed intention. Add hypothetical outcomes as the relevant world operations support a read-only preview. In every group, add the remaining definitions together when they share proven targets, timing and costs. Cards waiting on a ruling or another system stay assigned to their original group. Other cards can ship independently.

The engine keeps ownership of the outcome. A terrain rule belongs beside navigation or the world objects it affects. A reaction belongs at the point in an action where a player can still change its outcome. A published fact such as “the guard heard an alarm” is too late for an ability that catches the sound before anyone hears it. [Campaign events](../../engine/domain_events.py) · [Fight resolver](../../engine/combat.py) · [Navigation](../../engine/ways.py)

## How to author the next gift

Extend the existing data definitions and validate them on load. The proposed common fields are a stable mechanic key, active or creation-perk kind, eligibility families and theme tags, required grants, and a reference to the rule that owns resolution. Add only the fields that rule needs, such as effect source, legal target, timing, cost, who pays, when a use is consumed, and when the result expires. Each group supplies a small set of allowed values and the executor for the domain it knows. Runtime records carry the acting character and instance IDs when two similar items or spells can coexist. [Offer planner](../../engine/ability_slots.py) · [Active materialization](../../engine/abilities.py) · [Data checks](../../engine/data_check.py)

| Definition choice | Walk the Curse | Change Pockets |
|---|---|---|
| Registration | Warlock active, with curse, teleport and necrotic tags. Grant its ranked necrotic Curse. | Trickery active, with object and swap tags. |
| What the player selects | One foe bearing a live instance of that character’s granted Curse, with a legal landing beside the foe. | Two distinct, unattended, pocket-sized objects at binding. Each later snap uses that same pair. |
| What the engine commits | On a successful step, spend the action and once-per-fight use, move the caster, and cancel the selected curse’s remaining ticks. | On binding, persist both object identities, sunset expiry and the daily deadline. On each snap, exchange both locations together. |
| What a failed attempt proves | A blocked landing leaves the use and the remaining curse intact. A second caster’s curse still ticks. | A namesake cannot stand in for a destroyed object. Reopening the campaign cannot swap the pair a second time for one snap. |

For a future example, suppose an Artificer lends a willing ally a ward until sunset that halves the next weapon hit. Once temporary grants, expiry and the weapon-hit damage stage exist, an author selects those rules, sets one use, chooses the class tags, and supplies a test with a spell hit followed by a weapon hit. A new Python rule is justified when a proposed gift needs a genuinely new decision, such as steering the incoming weapon into an object. Name that decision, place it in the responsible group, and prove it with a second situation before adding more definitions.

Use the existing eight-element wheel, effective defenses, rank, mana, attack and spell resolvers. Shapes specify how a cast reaches its targets. Riders specify what happens at a stated point as it resolves. Reuse the current vocabulary wherever it delivers the card. A new shape or rider needs a targeting or resolution example the existing options cannot express, plus a preview and a normal-play test. Keep a gifted or copied spell’s rank and provenance distinct from the character’s right to acquire a named boss spell. [Spell rules](../../data/rules/spells.yaml) · [Elements](../../data/rules/elements.yaml) · [Martial rules](../../engine/martial.py)

## When two groups interact

- **Ownership and promises.** Mark one of two identical rings, then lend, sell or lose it to a thief. Reopen the campaign after each. Claim the Hoard must retrieve the same ring. Word of Honor must distinguish choosing to give it away from having it stolen. This exercises c116 and c123 through ordinary inventory actions.
- **Physics and foresight.** Use First Domino on a support under a gate. The vision must leave the support, the gate and the campaign’s random stream untouched. Use Clockwork Delay to release the mechanism for real, reload before it fires, and check that the connected gate moves once and an unrelated load stays up. This exercises c119 and c124 through a real interaction.

## Character creation, saves and release

- **Keep the two passive pools distinct.** There are 144 actives and 56 starting class perks here. Route the perks through the creation draw. Instructors use their existing taught pool. Eligibility and tags select the mechanics before naming. Keep the chosen mechanic through generated names and fallback names, and make the same three active and three perk selections available. Check the matching subclass, a neighboring one and an unrelated build across seeded menus for repetition, crowding and gifts whose prerequisites the character lacks. [Creation](../../character/creation.py) · [Trainer lessons](../../engine/lessons.py)
- **Separate cooldown from duration.** The 71 former once-per-rest use limits take 1,440 elapsed campaign minutes to recharge. Apply the timer to the exact subaction, and include the target when the card charges independently per person. Binding the objects in Change Pockets starts its cooldown. A snap spends no new daily use. A loan that ends at rest still ends at rest. Test just before and at the deadline, including a reload. [Field timers](../../engine/field.py) · [Spell cooldowns](../../engine/spells.py)
- **Keep existing campaigns playable.** Add compatible defaults for an older save. Allocate durable tracked-item or cast IDs on a defined migration or first safe use. A legacy effect with ambiguous provenance must never be silently claimed by a new power. Validate the whole transfer or grant before settlement, and give retried commands one outcome and one charge. Expire used grants and temporary traces without evicting an active promise or a known alias. If a gift is withdrawn from new draws, keep its owned rule key resolvable. [Character records](../../core/models.py) · [World operations](../../engine/operation.py)
- **Test through play.** Start each group with a failing scenario under its c-number, then a second gift or unrelated situation. Exercise creation, field or combat input, NPC or second-player use, refusal, resource cost, and save/reload at the awkward point. For field gifts, find two ordinary situations where the outcome changes. Give an independent player the situation and their goal before showing them the design. Check the observed outcome against the card. Run the stub suite and golden comparisons using isolated scratch saves, logs and suite output. Explain each replay difference. [Suite](../../tools/run_suite.py) · [Replay tool](../../tools/rerun.py)
- **Keep decisions visible.** The original feasibility estimates were 25 bounded changes, 117 gifts needing shared systems and 58 needing new world rules or facts. The twelve groups identify who builds those prerequisites. They do not turn the 58 into cheap data entries. Bring changed game rules, save behavior, architecture and player wording to the owner before implementation. The 20 existing card rulings remain open where marked. A blocked card can wait without holding up the rest of its group. [Card rulings](49_starting_gifts/rulings.md) · [Project checklist](../../GOALS.md) · [Plan audit](41_plan_audit.md) · [Combat ruling](43_combat_on_the_ruling.md) · [Multiplayer](45_multiplayer_revised.md)

Working branch `codex/c113-c124-starting-gifts`. The shared Git reservation records the same twelve outcomes. This task releases its former claims on c125–c312.
