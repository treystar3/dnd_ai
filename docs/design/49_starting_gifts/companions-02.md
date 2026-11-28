# Companions, doubles and independent bodies

[Implementation plan](../49_top_200_starting_gifts.md) · [All 200 by rank](index.md)

**Prerequisites.** Persistent actors, a place or zone, ownership, legal command targets and a view from the acting body.

**First delivery.** Give one companion a concrete task in an ordinary location. Then prove a second actor can follow, observe or carry a real object. Define what the owner spends, when the proxy ends, and who keeps what it carried.

<a id="pick-117"></a>

## 117. Storm, Earth and Fire

Warcraft Monk · Windwalker · Active ability · Cooldown of 1 game day

Split into three visible bodies for one turn. Each can move on its own, but only one of the three can take an action. When they come back together, you choose which body stays.

**Registration.** `set-warcraft-monk-windwalker.06` · families monk, warrior · tags duplicates, movement, choice.

**Shared system.** Summons can have separate positions, and a saved shadow can provide a return location. Current summons may act on their own turns. Give three targetable bodies one owner and one shared action budget. Move each once, specify what hits or effects do during the split, and merge into the selected surviving position without triplicating equipment or turns.

**Acceptance test.** Move all three into different areas, use one action from the middle body, reload and retain only the chosen end position with the same gear and health policy.

**Related work.** Timing, reactions and interrupted actions · Combat positions, routes and contact · Spell ownership, linked effects and granted capabilities.

[engine/summons.py:69](../../../engine/summons.py#L69) · [engine/summons.py:198](../../../engine/summons.py#L198) · [engine/movement.py:268](../../../engine/movement.py#L268) · [engine/combat.py:3895](../../../engine/combat.py#L3895)

<a id="pick-131"></a>

## 131. Wild Imps

Warcraft Warlock · Demonology · Active ability · Once per fight

Call three imps for three turns. Spend your action to have one strike, have all three lift a load, or send them swarming over a foe. An imp’s strike uses your level and spell power. A swarmed foe must spend its next action shaking them off or give up one loose item it carries.

**Registration.** `set-warcraft-warlock-demonology.06` · families warlock, summoner · tags summon, theft, labor.

**Shared system.** The swarm summon actually creates three bodies, and there are standard summon attacks and turns. Use three-turn imps sharing the summoner's action. Supply attack-one, lift-together and harry choices, a real loose item to surrender and the foe's next-action alternative. Prevent their ordinary autonomous turns from adding attacks.

**Acceptance test.** Summon three imps and command one strike. On the next turn harry a foe with a loose pouch: surrender transfers it, while shaking them off consumes that foe's action.

**Related work.** Combat positions, routes and contact.

[data/rules/summons.yaml:32](../../../data/rules/summons.yaml#L32) · [engine/summons.py:112](../../../engine/summons.py#L112) · [engine/summons.py:198](../../../engine/summons.py#L198) · [scenes/law_actions.py:169](../../../scenes/law_actions.py#L169)

<a id="pick-142"></a>

## 142. Hawk's Exchange

Ranger · Beast Master · Active ability

You share a trained hawk's sight. Stand still and you can look through its eyes from up to a mile away. Whistle once and it returns to your arm.

**Registration.** `set-ranger-beast-master.02` · families ranger, leader · tags beast, sight, scouting.

**Shared system.** Scout already looks into a real adjoining chamber or checks local threats. A scouting summon can preview dungeon floors. Give the hawk its own location and selectable viewpoint. Enforce the mile and stationary owner, then return that same hawk without relocating the owner or discovering unseen rooms.

**Acceptance test.** Send the hawk down the east route, recall it, and verify nothing behind the west door was revealed.

**Related work.** Combat positions, routes and contact · Perception, evidence and world history.

[scenes/field_actions.py:79](../../../scenes/field_actions.py#L79) · [data/rules/passive_mechanics.yaml:176](../../../data/rules/passive_mechanics.yaml#L176) · [engine/discovery.py:50](../../../engine/discovery.py#L50)

<a id="pick-153"></a>

## 153. Homeward Bound

Fighter · Cavalier · Active ability

A trained mount joins you. Show it one safe place. At your word it will carry a willing or unconscious passenger back there, even if you stay behind.

**Registration.** `set-fighter-cavalier.07` · families warrior, guardian · tags mount, rescue.

**Shared system.** Owned mounts can be selected and ridden. Roads expose route legs and recall already moves the acting character to a known town. Give the mount a home and its own trip with a consenting or unconscious passenger. Save the passenger and mount locations independently of their owner and handle arrival while the owner stays behind.

**Acceptance test.** Send the mount home with a fallen ally, save en route, and verify only mount and passenger arrive.

**Related work.** Combat positions, routes and contact · World geometry, traversal and physical objects.

[engine/mounts.py:50](../../../engine/mounts.py#L50) · [engine/roads.py:132](../../../engine/roads.py#L132) · [scenes/field_actions.py:924](../../../scenes/field_actions.py#L924)

<a id="pick-161"></a>

## 161. An Honest Double

Wizard · Illusionist · Active ability · Once per fight

Place an illusory double of yourself beside an ally you can see. For three rounds it mirrors your movements, and you can speak through it. You can also cast one spell you know as if you stood in the double's place. Casting that spell ends the illusion.

**Registration.** `set-wizard-illusionist.03` · families mage · tags illusion, spell, projection.

**Shared system.** Familiar's Eyes already checks cast reach from a summon's position. Summons have owners, positions and lifetimes. Create a three-round double beside the chosen ally. Route speech and one cast's targeting, range, area origin and cost through that double. Consume the double on a committed cast.

**Acceptance test.** Cast a self-centered burst from the double beside an ally. Only creatures at that origin are eligible. The caster pays mana and the double disappears.

**Related work.** Combat positions, routes and contact · Spell ownership, linked effects and granted capabilities.

[engine/combat_perks.py:1000](../../../engine/combat_perks.py#L1000) · [engine/summons.py:69](../../../engine/summons.py#L69) · [engine/spellcraft.py:80](../../../engine/spellcraft.py#L80)

<a id="pick-194"></a>

## 194. Hound of the Thorn Court

Warlock · Archfey Patron · Active ability · Cooldown of 1 game day

Call a blink dog for three turns. Each turn it can bite, or vanish and reappear up to ten paces away in a spot it sees. Instead, it can return to you from up to twenty paces away, bringing a willing or unconscious creature beside it. Delivering that creature sends the dog home.

**Registration.** `set-warlock-archfey-patron.05` · families warlock, bard · tags summon, teleport, rescue.

**Shared system.** Blink Dog exists in the codex with Bite and Teleport listed. Summons already have owner, lifetime, turns and dismissal. Movement can bring allies to the caster. Give this summon a persistent command choice and verified blink destinations, or one consenting or unconscious passenger transfer to its owner. Specify legal short distances in fight and exploration and end the summon on rescue.

**Acceptance test.** Summon for three turns, blink on the first, bring an unconscious ally back on the second. Dog vanishes immediately without attacking or leaving the ally at the old location.

**Related work.** Combat positions, routes and contact.

[data/world/bestiary.yaml:2351](../../../data/world/bestiary.yaml#L2351) · [engine/summons.py:69](../../../engine/summons.py#L69) · [engine/summons.py:198](../../../engine/summons.py#L198) · [engine/movement.py:256](../../../engine/movement.py#L256)
