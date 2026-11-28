# Armor sets and named equipment

[Equipment audit](gear-effect-scope.md) · [Legendary mechanics](gear-legendary-scope.md)

## What a matching armor set grants

All 64 sets have a two-piece and a four-piece reward. Four pieces grant both. Each reward belongs to the character wearing the set. For example, a damage bonus from a set can help either hand. A retaliatory effect uses whatever incoming attack its rule calls for. Each threshold applies once across the whole outfit. There are no wood sets. [Definitions and era caps](../../../data/world/sets.yaml) · [Threshold and reward resolution](../../../engine/sets.py#L32)

| Family | Materials with both rewards |
|---|---|
| metal (25) | `copper`, `bronze`, `bog_iron`, `iron`, `cold_iron`, `silver`, `steel`, `gravesteel`, `quicksilver`, `sunsteel`, `moonsilver`, `cindersteel`, `mithril`, `stormiron`, `brinesteel`, `jadesteel`, `deepsilver`, `obsidian_steel`, `barrowgold`, `stormbrass`, `glassteel`, `wyrmgold`, `adamantine`, `infernal_iron`, `starmetal` |
| hide (23) | `rawhide`, `wolf_hide`, `boar_hide`, `bear_hide`, `dire_wolf_pelt`, `ankheg_chitin`, `owlbear_hide`, `crocodile_hide`, `winter_wolf_pelt`, `basilisk_hide`, `griffon_down`, `manticore_hide`, `drake_scale`, `scorchhide`, `umberhide`, `jadescale`, `thunderhide`, `krakenhide`, `troll_hide`, `wyvern_leather`, `remorhaz_plate`, `hydra_scale`, `dragon_scale` |
| cloth (16) | `wool_linen`, `courtiers_velvet`, `spider_silk`, `ettercap_silk`, `leafweave`, `phase_silk`, `cloudspun`, `deepweb`, `tidesilk`, `sunpetal`, `gravelace`, `wraithcloth`, `shadowweave`, `stormweave`, `ember_silk`, `seraph_silk` |

| Reward type | Effects that occur in the 128 thresholds | Proposed handling |
|---|---|---|
| Stats | `accuracy`, `damage`, `defense`, `evasion`, `max_health`, `max_mana`, `max_stamina`, `movement`, `persuasion`, `recovery`, `resolve`, `stealth` | Apply once to the wearer when the individual condition holds. Use the applicable weapon attack, incoming hit, pool or field check. |
| Combat mechanics | `aegis`, `deflect`, `guardian`, `hardening`, `last_stand`, `phantom`, `plating`, `regeneration`, `retribution`, `riposte`, `sanctified`, `second_wind`, `spellmirror`, `spellward`, `triumph`, `unyielding`, `ward_conversion`, `windwalker` | Register the wearer as the source. Preserve the named target, duration, frequency and event. A counterattack can use the defender's weapon. Use the set's own magnitude where the mechanic supports one. |
| World mechanics | `campaigner`, `danger_sense`, `dark_charisma`, `field_medic`, `forager`, `haggler`, `mana_well`, `tracker`, `trailblazer`, `trap_sense`, `wayfinder`, `weather_wise` | Keep the existing world action and beneficiary. Resolve it once for the character with the active threshold. |

Three discrepancies affect the player.

1. **An orb can complete the outfit.** An iron helm and an iron scrying orb activate the iron two-piece bonus. The counter accepts a nonweapon in the off hand, while the set definition allows a shield. Count an actual shield in that slot. After the change, an outfit relying on a focus would need another armor piece. [Counter](../../../engine/sets.py#L20) · [Equipment bases](../../../engine/items.py#L30)
2. **Some field bonuses disappear at the roll.** A wolf-hide cap and wolf-hide body armor each gave +4 wilderness Stealth. The two-piece bonus adds another +5. The field check read +8, so the set contributed zero. Include the active threshold when scoring the named check, under its actual condition. Use a single contribution per piece and per threshold. [Check scoring](../../../engine/checks.py#L35) · [Wolf-hide rule](../../../data/world/sets.yaml#L54)
3. **A set preview can show different units from the reward.** The engine scales a flat set stat using the mean level of all equipped items with a level. The summary formats the unconverted points. Use the effective amount for a worn set and clearly label an estimate for an unearned threshold. Keep the existing scaling formula in this pass. [Scaling](../../../engine/sets.py#L45) · [Display](../../../engine/sets.py#L72)

A future test should compare the same outfit with a shield, a focus and an empty hand, check a threshold before and after re-equipping, and resolve a field roll inside and outside the stated condition. Sets and legendaries can grant the same named mechanic. Keep their existing stacking rule explicit for scalar values, boolean immunities and limited reactions. A second source must respect any limit defined per wearer.

## The 32 named dealer weapons and armor pieces

The dealer has 52 authored relics. These 32 fall under weapon and armor generation. The other 20 are rings or necklaces. The dealer builds a fixed base, material, level, legendary effect and property list. All 32 use a legendary effect eligible for their base. Each row below assigns the fixed properties to their proposed beneficiary. Their saved magnitudes and conditions come directly from the relic definition. The linked legendary table covers the separate named mechanic. [Dealer records](../../../data/world/relics.yaml) · [Dealer constructor](../../../engine/property.py#L69) · [Legendary rulings](gear-legendary-scope.md)

| Named item and base | Strike with this weapon | Character while equipped | Legendary mechanic |
|---|---|---|---|
| Kingsfall (`longsword`) | damage, accuracy | persuasion (in settlements), resolve | `executioner` |
| Sunwarden's Mail (`chainmail`) | — | defense, max health, recovery, evasion (in daylight) | `sanctified` |
| the Deepforge Aegis (`tower_shield`) | — | defense, max stamina, defense (against large foes), damage | `aegis` |
| Whisperstring (`longbow`) | accuracy | stealth, perception, evasion (in wilderness) | `rending` |
| the Frostwolf Mantle (`studded`) | — | max health, defense (in arctic), resolve, intimidation | `last_stand` |
| the Tidecaller's Staff (`arcane_staff`) | damage | max mana, lore, recovery | `spellblade` |
| Stoneheart (`plate`) | — | defense, max health, resolve | `stoneskin` |
| Bloodletter (`shortsword`) | damage, accuracy | max health, intimidation | `vampiric` |
| the Starfall Staff (`arcane_staff`) | damage | max mana, lore, recovery | `starfall` |
| the First Word (`wand`) | damage, accuracy | max mana, insight | `archmage` |
| the Tidemage's Robe (`robe`) | — | max mana, defense (against magic), resolve, recovery | `ward_conversion` |
| Emberfang (`falchion`) | damage, accuracy | max stamina, intimidation (in settlements) | `blinding` |
| the Calderaplate (`warplate`) | — | defense, max health, recovery, resolve | `stoneskin` |
| the Pyrewalker Greaves (`greaves`) | — | defense, movement, evasion, max health | `elementward` |
| Skysplitter (`greataxe`) | damage, accuracy | max health, intimidation | `thunderous` |
| the Giantskin Mantle (`dragonhide`) | — | defense, max health, intimidation, evasion | `giantward` |
| Voltstring (`warbow`) | accuracy, damage | perception, evasion | `stormcaller` |
| the Runebreaker Maul (`warmaul`) | damage, accuracy | max stamina, resolve | `runebreaker` |
| the Deepvault Bulwark (`bulwark_shield`) | — | defense, max health, max stamina, resolve | `unbroken` |
| the Lightless Cowl (`seers_cowl`) | — | defense, resolve, stealth, insight | `mindward` |
| the Gloomneedles (`stilettos`) | damage, accuracy | stealth, evasion | `mindbane` |
| the Glowcap Runestaff (`runestaff`) | damage | max mana, lore, recovery | `arcane_recall` |
| the Sunken Glaive (`glaive`) | damage, accuracy | max health, evasion | `rending` |
| the Krakenhide Coat (`shadowleathers`) | — | evasion, stealth, max stamina, defense | `phantom` |
| the Siren's Raiment (`archmage_raiment`) | — | max mana, defense, persuasion, recovery | `mana_shield` |
| the Jaguar-Lord's Fangs (`stilettos`) | damage, accuracy | stealth, evasion | `opportunist` |
| the Vinewarden's Coat (`dragonhide`) | — | max health, recovery, defense, stealth | `regeneration` |
| Hushbolt (`arbalest`) | accuracy, damage | stealth, perception | `first_blood` |
| the Barrow King's Crown (`war_crown`) | — | defense, resolve, intimidation, max health | `graveward` |
| the Last Legion Blade (`falchion`) | damage, accuracy | resolve, max stamina | `gravewarden` |
| the Shroud of the Wailing (`archmage_raiment`) | — | defense, resolve, max mana, stealth | `spellward` |
| the Soul-Reaper's Scepter (`scepter`) | damage | max mana, lore, intimidation | `soul_harvest` |

**Kingsfall** shows why an entire item cannot have one scope. Its damage and accuracy apply to a strike with the sword. Its wielder can draw on its reputation in a settlement when making a Persuasion check. A sword swing plays no part in that check. **The Deepforge Aegis** has an authored damage bonus on a shield. Treat that bonus as support for the wearer's weapon attacks. It needs neither a shield bash nor a block to work. Fixed exceptions like these need to remain available to the dealer even when a random item of that base could never roll them. [Kingsfall and the Aegis](../../../data/world/relics.yaml#L6)
