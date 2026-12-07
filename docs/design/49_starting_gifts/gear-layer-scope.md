# Material, enchantment and jewelry effects

Part of the [weapon and armor property review](gear-effect-scope.md). The owner chose to tie a blade’s Ignite chance to hits with that blade. The other assignments below are proposals. The six contact properties (Ignite, Envenom, Jolt, life drain, mana siphon and stamina siphon) require a direct weapon hit even on a casting focus. Each assignment describes what should happen when the character also carries another weapon or casts a spell.

## Which item supplies an effect?

| What the item grants | Proposed owner of the effect | Proposed wording for owner review |
| --- | --- | --- |
| Damage against a creature type, accuracy or an explicitly weapon-bound critical effect | The weapon making that attack. Keep the listed condition. A magical staff can attack in its own right. | “Hits with this sword deal {n} extra damage to undead.” |
| An explicitly weapon-bound elemental edge from material or enchantment | Each qualifying hit with this weapon carries the listed element. Its separate damage follows the existing hit, mitigation and resistance rules. | “Hits with this crossbow deal {n} extra cold damage.” |
| General critical chance, critical damage or added elemental damage on a casting focus | On a main-hand magical focus these benefit its own strikes and direct damaging spells it powers. On an off-hand focus they benefit direct damaging spells it supports. A qualifying channel is one hit. | “Your hits with this staff and damaging spells cast through it deal {n} extra cold damage.” |
| Spell power | Equipped casting gear contributes to the spell formula. An off-hand focus supplies its base value to a cast. A main-hand magical weapon also supplies its base to an ordinary attack spell. Preserve the existing coefficient for ranked spells. | “Adds {n} spell power while held.” |
| A pool, attribute, defense, resistance, skill, evasion, recovery, movement or Resolve | The equipped item's wearer, when the condition is satisfied and the relevant system consumes it. Attributes can naturally affect many actions. | “While you wear this, gain {n} maximum health.” |
| An outgoing attack bonus from worn armor or jewelry | The wearer’s eligible attacks, subject to the stat’s actual trigger and target. Check each damage path before using the broader word “hits.” | “Your weapon hits deal {n} extra damage just after you defeat a foe.” |
| Companion damage or durability | The owner’s eligible companions. An equipment change on their keeper must update this bonus. | “Your companions deal {n}% more damage.” |
| A jewelry trait, power or world gift | The wearer, the named companion, or the power itself, as its card specifies. An attack ordered by a relic belongs to the ally actually attacking. | “When you use this ring, each ally strikes with its own weapon.” |

The current fighter builder flattens stats from every equipped item into one bonus list and totals most flags across the same equipment. The hit resolver takes accuracy, criticals and extra elemental damage from that fighter. Even an independently cast attack spell can currently pick up a sword’s elemental edge. Ordinary flat weapon damage already has a separate exclusion for spells. The saved item still identifies its base, material, gem, own properties and enchantments. Derive the applicable source from these fields when resolving an attack and rendering its description. Enchanting preview, inventory display and combat breakdown should agree. [Item effects and flags](../../../engine/items.py#L319) · [Fighter construction](../../../engine/combat.py#L686) · [Elemental damage](../../../engine/combat.py#L2082) · [Spell casting](../../../engine/combat.py#L2795) · [Enchanter preview](../../../scenes/world.py#L2490)

## Materials and their essences

The equipment catalog has 82 materials across four families. A generated base supplies its family. Level determines eligible materials, rarity weights the draw, and the material’s earliest level sets its grade. Grade and the weapon or armor multiplier affect the base number. Weight shifts move weighted armor one step within the light to heavy range. Starmetal and wyrmgold grant an extra rolled property. Effects may apply to every base of that material, to weaponlike bases, or to armor. Native chance effects and flat amounts have different level scaling. The register below uses **raw authoring values**. Item descriptions must use the converted value on that particular item. [Material catalog](../../../data/world/materials.yaml) · [Grade, weight and native effects](../../../engine/items.py#L234) · [Material tuning](../../../data/rules/equipment.yaml)

| Material flag | Current runtime and proposed rule |
| --- | --- |
| `armor_pierce` | The fighter sums it across equipment. Assign it to the striking item, and keep the existing 90% ceiling in physical mitigation. “Hits with this sword ignore {n}% of the target’s armor.” |
| `adaptive` | The fighter inherits it if any equipped item grants it. Mitigation then chooses physical or magical based on the target’s lower armor or ward value. Assign this comparison to hits from the granting weapon. A spell that explicitly makes a channeled strike adaptive keeps its own rule. |
| `crit_resist` | A wearer defense. It multiplies the attacker’s critical chance by the remaining fraction after the reduction, with a 90% equipment cap. “Enemies are {n}% less likely to land a critical hit on you.” |
| `ward_fraction` | Only the supplying item’s physical armor value contributes the listed fraction as extra ward. Plain jewelry has zero base armor, pure ward armor takes another branch and off-hand foci convert their base value into spell power. The current description can still advertise this flag. Show the actual armor and extra ward on eligible pieces. Omit a zero contribution from an existing item and exclude it from new offers when it is the only benefit. |

**Focus discrepancy.** Native material effects and multipliers use `base.weaponlike`, which includes an orb, tome or censer. Native flags, enchantments and their flags classify the same off-hand focus as armor. For example, a silver orb can inherit the weapon material’s flat damage against undead, and a deepsilver orb can display ward from armor while adding zero ward. A defensive flag such as adamantine’s critical resistance can genuinely protect the wielder of an orb. Split eligibility by what a base can do. Keep genuine casting and wearer effects. Apply general critical and elemental rolls through a qualifying focus on direct damaging casts. A weapon-only trait such as silver's bonus against undead retains the weapon action as its trigger. For a strike-only material effect on an off-hand focus, either author an explicitly cast-triggered focus variant or exclude it from generation for this base. Preserve and disclose the existing piece when changing its interpretation. [Base classifications](../../../engine/items.py#L50) · [Native effects](../../../engine/items.py#L290) · [Native flags](../../../engine/items.py#L345) · [Armor, ward and focus accounting](../../../engine/combat.py#L696)

**Three material conditions illustrate why labels alone can mislead.** Silver gets a real target-category check on an attack against undead or a lycanthrope. Ghostwood asks for `damage` with `against_magic`, a trigger set for an incoming magical effect. An ordinary outgoing hit never sets it. Jadesteel armor grants Resolve at low health, while the combat resistance and contest functions ask only for unconditional Resolve. Give ghostwood an observable target or event and wire conditional Resolve into the actual defense roll before promising either benefit. [Conditional attack and defense triggers](../../../engine/combat.py#L1010) · [Outgoing damage lookup](../../../engine/combat.py#L1998) · [Resolve contests](../../../engine/combat.py#L2301) · [Trigger definitions](../../../data/rules/triggers.yaml#L52)

<details>
<summary>Material register covering every native effect and essence branch</summary>

The three effect columns give raw stat points or flag values. Parentheses identify a trigger. An unqualified stat is always active when its owning action or wearer qualifies. W and A in the last column are the branches that produce a weapon or armor essence ID. A listed branch still passes through the enchanter's fit check. Structural adjustments list only multipliers differing from 1, weight shifts and extra rolls. Family, level and rarity also affect base value.

**Metal (25)**

| Material ID | All bases | Weapon row | Armor row | Construction | Essence |
| --- | --- | --- | --- | --- | --- |
| `copper`, `bronze`, `iron`, `steel` |  |  |  |  |  |
| `bog_iron` |  |  |  | weight +1 |  |
| `cold_iron` |  | `damage` 20 (`against_fey`) |  |  |  |
| `silver` |  | `damage` 20 (`against_undead`), `damage` 20 (`against_lycanthropes`) |  | weapon x0.85 |  |
| `gravesteel` |  | `damage` 12 (`after_defeating_foe`) | `damage` 6 (`after_defeating_foe`) |  |  |
| `quicksilver` | `movement` 10 |  |  | armor x0.85 |  |
| `sunsteel` |  | `damage` 15 (`in_daylight`) | `defense` 10 (`in_daylight`) |  |  |
| `moonsilver` |  | `damage` 15 (`at_night`) | `defense` 10 (`at_night`) |  |  |
| `mithril` |  |  |  | weight -1 |  |
| `stormbrass` |  | `damage` 18 (`in_bad_weather`) | `defense` 12 (`in_bad_weather`) |  |  |
| `glassteel` |  | `crit_damage` 10 |  | armor x0.7 |  |
| `wyrmgold` | `persuasion` 10 (`in_settlements`) |  |  | weapon x0.85, armor x0.75, extra rolls +1 |  |
| `adamantine` |  | `armor_pierce` 25 | `crit_resist` 50 |  |  |
| `infernal_iron` |  | `damage` 20 (`against_celestials`) |  |  |  |
| `starmetal` |  |  |  | extra rolls +1 |  |
| `cindersteel` |  | `damage` 14 (`at_low_health`), `armor_pierce` 12 | `recovery` 8 |  | W / A |
| `obsidian_steel` |  | `armor_pierce` 25 |  | weapon x1.1, armor x0.9 | W |
| `stormiron` |  | `lightning_damage` 8 | `lightning_resistance` 8 |  | W / A |
| `deepsilver` | `resolve` 8 | `radiant_damage` 8 | `ward_fraction` 40 |  | W / A |
| `brinesteel` | `max_health` 8 |  | `recovery` 10 |  | W / A |
| `jadesteel` |  | `damage` 12 (`first_round_of_combat`) | `resolve` 8 (`at_low_health`) | weight -1 | W / A |
| `barrowgold` |  | `damage` 12 (`against_large_foes`) | `defense` 6 |  | W / A |

**Hide (23)**

| Material ID | All bases | Weapon row | Armor row | Construction | Essence |
| --- | --- | --- | --- | --- | --- |
| `rawhide` |  |  |  |  |  |
| `wolf_hide` | `stealth` 6 (`in_wilderness`) |  |  |  | W / A |
| `boar_hide` | `defense` 8 (`while_defending`) |  |  |  | W / A |
| `bear_hide` | `max_health` 6 |  |  |  | W / A |
| `dire_wolf_pelt` | `dexterity` 6 |  |  |  | W / A |
| `ankheg_chitin` |  |  |  | armor x1.4 |  |
| `owlbear_hide` |  |  |  | armor x1.3 |  |
| `crocodile_hide` | `stealth` 10 (`in_swamp`) |  |  |  | W / A |
| `winter_wolf_pelt` | `cold_resistance` 12 |  |  |  | W / A |
| `basilisk_hide` | `resolve` 10 |  |  | armor x1.3, weight +1 | W / A |
| `griffon_down` | `evasion` 12 (`while_elevated`) |  |  |  | W / A |
| `manticore_hide` | `physical_resistance` 8 |  |  |  | W / A |
| `drake_scale` | `fire_resistance` 10 |  | `ward_fraction` 50 |  | W / A |
| `troll_hide` | `recovery` 20 |  |  |  | W / A |
| `wyvern_leather` | `acid_damage` 10 |  |  |  | W / A |
| `remorhaz_plate` | `all_elemental_resistance` 6 |  |  |  | W / A |
| `hydra_scale` | `cold_damage` 8, `recovery` 15 |  |  |  | W / A |
| `dragon_scale` |  |  | `ward_fraction` 75 | armor x1.3 | A |
| `scorchhide` | `constitution` 6 |  | `ward_fraction` 30 |  | W / A |
| `thunderhide` | `evasion` 8, `movement` 8 |  |  |  | W / A |
| `umberhide` | `defense` 5 |  | `max_health` 6 |  | W / A |
| `krakenhide` | `max_stamina` 10 |  | `cold_resistance` 10 |  | W / A |
| `jadescale` | `wisdom` 6 |  | `stealth` 8 |  | W / A |

**Cloth (16)**

| Material ID | All bases | Weapon row | Armor row | Construction | Essence |
| --- | --- | --- | --- | --- | --- |
| `wool_linen` |  |  |  |  |  |
| `courtiers_velvet` | `persuasion` 12 (`in_settlements`), `persuasion` 8 (`in_conversation`) |  |  | armor x0.5 |  |
| `spider_silk` | `poison_resistance` 8 |  |  |  | W / A |
| `ettercap_silk` | `poison_damage` 8 |  |  |  | W / A |
| `leafweave` | `recovery` 15 (`in_wilderness`) |  |  |  | W / A |
| `phase_silk` | `evasion` 8 |  |  |  | W / A |
| `wraithcloth` | `necrotic_damage` 6, `stealth` 10 (`at_night`) |  |  |  | W / A |
| `shadowweave` | `stealth` 12, `dexterity` 8 |  |  |  | W / A |
| `stormweave` | `lightning_resistance` 12, `movement` 10 |  |  |  | W / A |
| `ember_silk` | `spell_power` 20, `charisma` 8 |  |  |  | W / A |
| `seraph_silk` | `defense` 8, `radiant_resistance` 12 |  |  |  | W / A |
| `cloudspun` | `movement` 8 (`after_moving`) |  |  |  | W / A |
| `deepweb` | `stealth` 10 |  | `ward_fraction` 40 |  | W / A |
| `tidesilk` | `max_mana` 10 |  | `acid_resistance` 8 |  | W / A |
| `gravelace` | `necrotic_resistance` 10 |  | `ward_fraction` 60 |  | W / A |
| `sunpetal` | `radiant_resistance` 10 |  |  |  | W / A |

**Wood (18)**

| Material ID | All bases | Weapon row | Armor row | Construction | Essence |
| --- | --- | --- | --- | --- | --- |
| `ash` |  |  |  |  |  |
| `willow` |  | `accuracy` 10 (`first_round_of_combat`) |  |  |  |
| `bone` |  |  |  | weapon x0.9, armor x0.9 |  |
| `yew` |  | `crit_chance` 3 |  |  |  |
| `blackthorn` | `damage` 10 (`when_attacked`) |  |  |  |  |
| `whalebone` | `max_stamina` 8 |  |  | weight -1 |  |
| `ironwood` |  |  |  | weapon x1.15, armor x1.15 |  |
| `mammoth_ivory` | `intimidation` 12 |  |  |  | W / A |
| `bog_oak` |  |  |  | armor x1.3 |  |
| `drake_bone` |  | `damage` 8 |  |  | W |
| `ghostwood` |  | `damage` 25 (`against_magic`) |  |  |  |
| `treant_heartwood` |  | `spell_power` 27 |  |  | W |
| `dragonbone` |  | `adaptive` 1 |  |  | W |
| `cinderwood` |  | `fire_damage` 8 |  |  | W |
| `stormoak` | `intelligence` 6 |  |  |  | W / A |
| `glowcap_timber` | `max_mana` 8 | `spell_power` 20 |  |  | W / A |
| `wreckwood` | `strength` 5 |  |  |  | W / A |
| `jadewood` |  | `accuracy` 8 | `magical_resistance` 8 |  | W / A |

</details>

### Enchanter coverage

There are **135 defined options**. An in-memory check across every equippable catalog base, all four jewelry lanes, every raw reagent and a companion keeper with open legendary slots returned **122 selectable IDs**. All 41 general enchantments fit at least one piece. Of the 94 creature essence options from 50 material IDs, 81 fit at least one piece. This measures selection. Six of the selectable options can offer a useless ward flag on an off-hand focus.

A creature essence exists when a material has `drops_from` and supplies a stat or flag to the relevant branch. An option named `<material>_weapon` copies its common and weapon rows plus weapon flags. The armor option uses the common and armor rows plus armor flags. `found_with` alone does not create an essence. The binding copies the material-rarity-adjusted numbers and conditions. The receiver applies its own flat-stat conversion. Native material chance growth, grade, weight, extra rolls and multipliers do not transfer with the reagent. The register records every such branch. [Essence generation](../../../engine/enchanting.py#L31) · [Slot filters](../../../engine/enchanting.py#L82) · [Catalog loading](../../../engine/items.py#L134) · [Magnitude conversion](../../../engine/items.py#L269)

| General enchantment IDs | Granted effect and proposed scope |
| --- | --- |
| `keen`, `sharpness`, `precision`, `savagery` | Accuracy, flat damage, critical chance and critical damage respectively. A weapon uses these on its own strikes. On a casting focus the general critical effects also cover direct damaging spells it powers. Armor and jewelry may grant wearer bonuses where the stat is accepted. Sharpness explicitly requires a weapon. |
| `fire_edge`, `cold_edge`, `lightning_edge`, `poison_edge`, `acid_edge`, `necrotic_edge`, `radiant_edge`, `nature_edge` | These eight explicitly weapon-bound edges add damage on a strike with the enchanted weapon. A focus's general elemental roll can also apply to direct damaging casts it powers. Fire damage alone carries no promise to Ignite. |
| `fire_ward`, `cold_ward`, `lightning_ward`, `poison_ward`, `acid_ward`, `necrotic_ward`, `radiant_ward`, `nature_ward` | The wearer resists the named element. |
| `warding`, `bulwark`, `spellward`, `aegis` | Flat defense, physical resistance, magical resistance and resistance to all elements, respectively. Each protects the wearer. |
| `vigor`, `endurance`, `clarity`, `mending`, `resolve` | Maximum health, stamina, mana, recovery and Resolve, respectively, on the wearer. |
| `swiftness`, `elusion`, `shadow`, `artisan` | Movement, evasion, stealth and crafting, respectively. Combat pace and fleeing ignore movement points. The crafting-quality calculation ignores equipped crafting points. Both reward and paid binding need a working consumer. |
| `strength`, `agility`, `constitution`, `intelligence`, `wisdom`, `charisma` | The six wearer attributes. Agility modifies Dexterity. |
| `kinship`, `guardianship` | Companion damage and durability, respectively, offered to companion keepers. |

The NPC enchanter and the existing workshop perk share selection and binding. The workshop perk waives the fee when the character works without a local enchanter. Each base or jewelry lane accepts its own stat list. An enchantment may add to a rolled or native stat, while an existing enchantment on that stat filters it out. Jewelry drops enchantment flags. The rarity slot limits from crude to legendary are 0, 1, 1, 2, 2 and 3. An ordinary failed attempt spends the fee and reagent and leaves the slot open. Use one eligibility check for the offer, quote and binding, down to the surviving effects. [General enchantment definitions](../../../data/rules/enchanting.yaml) · [Selection and binding](../../../engine/enchanting.py#L98) · [Crafting quality](../../../engine/crafting.py#L44) · [Workshop and NPC routes](../../../scenes/world.py#L2464)

- **Defined and unreachable.** The 13 IDs are `boar_hide_weapon`, `winter_wolf_pelt_weapon`, `manticore_hide_weapon`, `drake_scale_weapon`, `remorhaz_plate_weapon`, `spider_silk_weapon`, `seraph_silk_weapon`, `mammoth_ivory_weapon`, `mammoth_ivory_armor`, `scorchhide_weapon`, `umberhide_weapon`, `gravelace_weapon` and `sunpetal_weapon`. Both mammoth ivory options offer intimidation, which no enchanter lane accepts. Native mammoth ivory still carries its intimidation effect. Other rejected weapon branches can similarly contain defensive or utility stats that have no matching weapon lane.
- **Selectable yet ineffective.** `deepsilver_armor`, `deepweb_armor`, `dragon_scale_armor`, `drake_scale_armor`, `gravelace_armor` and `scorchhide_armor` can pass the option filter on a focus because they include `ward_fraction`. Filter each flag using the recipient’s base. If all permitted effects vanish, remove the offer before the player pays. Apply the same rule to any pure ward piece whose armor grants zero extra ward. Check the native jewelry route separately because it retains its material flags.

## Gems and jewelry

Rings and neck items receive a gem when made. Ordinary weapon and body armor generation has no socketing step. Gem rarity weights which gem is chosen. The item’s rarity sets the gem’s points to 2, 4, 6, 8, 11 or 14 from crude to legendary, before the item-level conversion for flat stats. A diamond gives each of its five stats one third of the points rounded down, with a minimum of one. These are wearer effects from the equipped jewelry. [Gem catalog](../../../data/world/materials.yaml) · [Gem assignment](../../../engine/items.py#L211) · [Gem effects](../../../engine/items.py#L305)

| Gem ID | Effect |
| --- | --- |
| `garnet`, `topaz`, `black_pearl` | Maximum health, stamina and mana, respectively |
| `amethyst`, `sapphire`, `emerald`, `jade` | Resolve, flat defense, recovery and evasion, respectively |
| `ruby`, `fire_opal` | Both grant generic flat damage to eligible attacks. A fire opal has no fire damage component. |
| `onyx`, `pearl`, `moonstone` | Stealth, persuasion and perception, respectively |
| `diamond` | Maximum health, maximum stamina, damage, defense and Resolve |

Jewelry has an additional generator. Its lane supplies ordinary stat rolls, a combat trait from rare onward and an active power with one use per fight at rare and epic or two at legendary. Only epic generates a lane world gift. Normal legendary loot has a separate legendary-effect assignment. The boss-signature constructor builds a legendary ring or neck piece and rolls its lane and signature directly. A boss signature can add a passive, a world gift, or replace the lane’s power. Companion stat entries in the warden and mystic lane generator can roll without the enchanter’s companion-keeper check. Review their eligibility at generation as well. [Jewelry generation](../../../engine/accessories.py#L54) · [Rarity, lanes and power data](../../../data/rules/accessories.yaml) · [Ordinary loot generation](../../../engine/loot.py#L131)

<details>
<summary>Jewelry lanes, powers and boss signatures</summary>

Elemental damage and resistance tokens below each cover fire, cold, lightning, poison, acid, necrotic, radiant and nature. The world column names the authored legendary entries whose world mechanics the lane grants.

| Slot and lane | Stat pool | Combat trait IDs | World gift IDs | Active power IDs |
| --- | --- | --- | --- | --- |
| ring, `striker` | `damage`, `accuracy`, `max_stamina`, `resolve`, `recovery`, `strength`, `dexterity`, `crit_chance`, `crit_damage`, `elemental_damage` | `relentless`, `executioner`, `opportunist`, `flurry`, `bloodlust`, `battle_rhythm`, `follow_through` | `fortunes_favor`, `warden_wage`, `reapers_tally`, `wreckers_mark` | `smite`, `frenzy`, `rend` |
| ring, `trickster` | `evasion`, `stealth`, `accuracy`, `movement`, `damage`, `dexterity`, `charisma`, `crit_chance`, `crit_damage`, `elemental_damage` | `phantom`, `windwalker`, `deflect`, `terrify`, `blinding`, `riposte` | `trapseer`, `farsight`, `honeyed`, `brokers_seal`, `dread` | `vanish`, `dazzle`, `sleight` |
| neck, `warden` | `defense`, `resolve`, `max_health`, `recovery`, `max_stamina`, `constitution`, `physical_resistance`, `magical_resistance`, `elemental_resistance`, `companion_durability` | `regeneration`, `aegis`, `stoneskin`, `deflect`, `second_wind`, `hardening`, `triumph`, `plating`, `spellward` | `hearthfire`, `jade_physician`, `gale_ward`, `vigil` | `barrier`, `mend`, `bastion` |
| neck, `mystic` | `max_mana`, `damage`, `accuracy`, `resolve`, `recovery`, `intelligence`, `wisdom`, `charisma`, `magical_resistance`, `elemental_resistance`, `crit_chance`, `crit_damage`, `elemental_damage`, `companion_damage`, `companion_durability` | `soul_harvest`, `ward_conversion`, `mana_shield`, `unburdened`, `echoing`, `spellblade`, `arcane_recall` | `whisperer`, `wellspring`, `sages_memory`, `arcane_bargain` | `font`, `nova`, `veil` |

| Boss kit | Signature and actual effect |
| --- | --- |
| undead | `thrall` (`thrall`) and `gravecold` (nova power, `slowed`) |
| aberration | `unmasking` (`lie_sense`) and `unseen_eye` (dazzle power, all enemies) |
| giant | `earthshaker` (`earthshaker`) and `titan_stride` (buff power, `stoneskin`, `unyielding`, `follow_through`) |
| elemental | `attunement` (`attunement`) and `stormcall` (nova power) |
| construct | `iron_will` (`iron_will`) and `steelheart` (barrier power) |
| monstrosity | `many_heads` (`many_heads`) and `rending_bite` (mark power) |
| dragon | `wyrmfire` (nova power, `frightened`) and `dread` (`fearsome`, `terrify`) |
| fiend | `bargain` (buff power, `blood_pact`, `vampiric`, ends with `weary`, drains health) and `bloodpact_ring` (`bloodlust`, `vampiric`) |
| person | `rally` (rally power) and `duelist` (`riposte`, `hex`) |
| default | `deathless` (buff power, `deathless`, ends with `spent`) and `quickened` (reset power) |

</details>

A ring trait such as `flurry` belongs to its wearer. A weapon that awards a similar strike on contact must recognize its own hits. An attack granted by either can select a weapon, and each follow-up must resolve from the one actually used. Relic `smite` calls the damage resolver with `weapon=False`. Relic `nova` uses magical side damage. `rally` asks each ally to attack. These are three different regression cases for any source-sensitive property. Keep the focus-specific direct-spell treatment of elemental and critical rolls consistent across material, jewelry and enchanter paths. Verify defensive effects between attacks and inspect a newly enchanted item, the enchanter's preview and the same item loaded from an existing save. [Relic power dispatch](../../../engine/relics.py#L21) · [On-hit handling](../../../engine/combat.py#L2082)
