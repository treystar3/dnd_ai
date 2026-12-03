# B1 facts, made by script

Made by `b1_facts.py` (its text is at the end of this file) from the tree it was run in. Nothing here is typed by hand.

## 1. The existing functions B1 calls or is compared with

| File | Line | As written |
|---|---|---|
| `engine/inventory.py` | 76 | `def _stem(w: str) -> str:` |
| `engine/inventory.py` | 246 | `def find(bag: list[Item], name: str, *, unambiguous: bool = False) -> Item | None:` |
| `engine/inventory.py` | 268 | `def take(bag: list[Item], name: str, count: int = 1) -> Item | None:` |
| `engine/inventory.py` | 425 | `def pick_up(state, name: str, now: int) -> Item | None:` |
| `engine/inventory.py` | 239 | `def interchangeable_lots(first: Item, other: Item) -> bool:` |
| `engine/inventory.py` | 279 | `def alike(a: Item, b: Item) -> bool:` |
| `engine/inventory.py` | 413 | `def ground_items(state, now: int) -> list[Item]:` |
| `engine/inventory.py` | 188 | `def label(item: Item) -> str:` |
| `engine/inventory.py` | 119 | `def is_good(name: str) -> str:` |
| `engine/inventory.py` | 171 | `def make_good(good_id: str, quantity: int = 1) -> Item:` |
| `engine/objects.py` | 28 | `def _words(text: str) -> set[str]:` |
| `engine/objects.py` | 32 | `def _own_words(name: str) -> str:` |
| `engine/objects.py` | 226 | `def find(things: list, phrase: str):` |
| `engine/objects.py` | 208 | `def here(store, place: str, now: int | None = None) -> list[Entity]:` |
| `engine/objects.py` | 221 | `def carried(store, cid: str) -> list[Entity]:` |
| `engine/objects.py` | 214 | `def within_reach(ws, actor_id):` |
| `engine/objects.py` | 60 | `def same_thing(a: str, b: str, head: bool = True) -> bool:` |
| `engine/items.py` | 178 | `def display_name(item: Item) -> str:` |
| `engine/items.py` | 182 | `def base_of(item: Item) -> BaseItem:` |
| `engine/items.py` | 228 | `def make_raw(material_id: str) -> Item:` |
| `engine/quests.py` | 134 | `def plural(name: str) -> str:` |
| `scenes/world.py` | 230 | `def player_of(self, actor_id: str):` |
| `scenes/world.py` | 266 | `def minutes(self) -> int:` |
| `scenes/inventory_actions.py` | 97 | `def can_store(self) -> bool:` |
| `scenes/inventory_actions.py` | 94 | `def stash_cap(self) -> int:` |
| `scenes/inventory_actions.py` | 134 | `def find_key(self, name: str) -> KeyItem | None:` |
| `scenes/inventory_actions.py` | 143 | `def refuse_key(self, name: str, what: str) -> bool:` |
| `scenes/inventory_actions.py` | 431 | `def carried_named(self, words: str):` |
| `scenes/inventory_actions.py` | 198 | `def counted(item, n: int) -> str:` |
| `scenes/passive_hooks.py` | 186 | `def pack_slots(self) -> int:` |
| `storage/campaign.py` | 1125 | `def load_place(self, place_id: str) -> PlaceState:` |
| `storage/campaign.py` | 541 | `def find_entities(self, kind: str = "", state: str | tuple = "", owner: str = "", place: str = "") -> list:` |
| `engine/objects.py` | 25 | `_STOP = {"the", "a", "an", "of", "some", "my", "that", "this", "it", "up", "pick", "take", "grab", "lift", "and", "to", "from"}` |

Fields of the records B1 reads (`core/models.py`):

- `Item` (line 185): uid, base, name, rarity, item_level, source, material, gem, properties, description, title, legendary_effect, trait, relic, enchantments, good, origin, quantity, reforged, spell
- `KeyItem` (line 214): id, name, description, kind, source, day, for_whom, opens
- `Entity` (line 321): ref, kind, name, pronoun, people, look, state, since, deadline, place, owner, tags, links, data, history

`objects._STOP` holds 17 words: a, an, and, from, grab, it, lift, my, of, pick, some, take, that, the, this, to, up.
`SMALL` in the rule holds 18: the same and leave; missing from it: none.

## 2. The finder census (the fence's starting number)

Calls, in the game's files as `tools/sim/game_files.py` lists them and other than `engine/holding.py`, of `inventory.find`, `inventory.take`, `inventory.pick_up`, `equipment.find`, `objects.find` (under whatever name the file imports the module), and of any `.find_key(`, `.carried_named(`, `.ware_asked(`: **57** in 13 files (403 files parsed).

| Function | Calls |
|---|---|
| `.carried_named` | 4 |
| `.find_key` | 5 |
| `.ware_asked` | 3 |
| `equipment.find` | 4 |
| `inventory.find` | 27 |
| `inventory.pick_up` | 1 |
| `inventory.take` | 9 |
| `objects.find` | 4 |

| File | Calls | Lines |
|---|---|---|
| `engine/act.py` | 1 | 1061 |
| `scenes/audit_actions.py` | 1 | 57 |
| `scenes/compound_turn.py` | 1 | 118 |
| `scenes/custody_give.py` | 1 | 123 |
| `scenes/custody_return.py` | 1 | 294 |
| `scenes/field_actions.py` | 1 | 562 |
| `scenes/inventory_actions.py` | 38 | 145, 147, 240, 277, 434, 460, 480, 974, 1009, 1091, 1110, 1419, 297, 316, 403, 457, 743, 927, 937, 937, 998, 1052, 1103, 1421, 242, 279, 442, 442, 791, 908, 934, 991, 1104, 242, 244, 1054, 244, 772 |
| `scenes/plan_repairs.py` | 1 | 357 |
| `scenes/shop_actions.py` | 3 | 449, 114, 110 |
| `scenes/spell_actions.py` | 1 | 119 |
| `scenes/work_actions.py` | 1 | 183 |
| `scenes/world.py` | 5 | 3033, 2588, 3051, 2585, 3035 |
| `services/fight.py` | 2 | 888, 904 |

## 3. The names the rule was run against

One item of each: 30 goods, 78 base items named by their base, 82 raw materials named as `items.make_raw` names them ("raw <material>"). 190 items in one pack, in that order. A real pack holds far fewer, and real gear carries a longer name; this is the hardest case for telling names apart, not a picture of play.

## 4. Does a word and its plural reduce to the same key?

230 different words in those names, leaving out the words of `SMALL` and words under three letters. The plural is the game's own (`quests.plural`); it is wrong for a word ending in f ("staff" gives "stafves").
Which of the rule's own steps act on those words or their plurals: `ies` on 3 (hearty, ivory, reliquary); `ve` on 5 (glaive, leafweave, shadowweave, stormweave, weave); `ff` on 3 (quarterstaff, runestaff, staff).
Words ending in fe: 0 (none).
Names the rule reduces to no word at all: 0.
Words ending in a consonant and y: 3 (hearty, ivory, reliquary). Words ending in ie: 0 (none).

- With the rule's `stem`: 3 words differ from their plural.
  - battleaxe -> battleaxe; battleaxes -> battleax
  - greataxe -> greataxe; greataxes -> greatax
  - handaxe -> handaxe; handaxes -> handax
- With today's `inventory._stem` alone: 11 differ.
  - battleaxe -> battleaxe; battleaxes -> battleax
  - glaive -> glaive; glaives -> glaif
  - greataxe -> greataxe; greataxes -> greatax
  - handaxe -> handaxe; handaxes -> handax
  - hearty -> hearty; hearties -> heartie
  - ivory -> ivory; ivories -> ivorie
  - leafweave -> leafweave; leafweaves -> leafweaf
  - reliquary -> reliquary; reliquaries -> reliquarie
  - shadowweave -> shadowweave; shadowweaves -> shadowweaf
  - stormweave -> stormweave; stormweaves -> stormweaf
  - weave -> weave; weaves -> weaf

## 5. Each name typed as itself, and as its plural

**Typed as itself** (190 names): today's `inventory.find` picks the right item for 188; `resolve` for 190.

| Typed | The item meant | `inventory.find` | `resolve` | `resolve` also ranked the same |
|---|---|---|---|---|
| torc | torc | torch | right |  |
| raw iron | raw iron | raw bog iron | right |  |

**Typed as its plural** (173 names): today's `inventory.find` picks the right item for 165; `resolve` for 173.

| Typed | The item meant | `inventory.find` | `resolve` | `resolve` also ranked the same |
|---|---|---|---|---|
| silverleaves | silverleaf | None | right |  |
| torches | torch | None | right |  |
| quarterstafves | quarterstaff | None | right |  |
| runestafves | runestaff | None | right |  |
| reliquaries | reliquary | None | right |  |
| torcs | torc | torch | right |  |
| raw irons | raw iron | raw bog iron | right |  |
| raw ashes | raw ash | raw copper | right |  |

## 6. Names whose words are all inside a longer name

5 pairs. For each, the shorter name typed must pick the shorter, and the longer the longer.

| Shorter | Longer | Typing the shorter: find / resolve | Typing the longer: find / resolve |
|---|---|---|---|
| raw iron | raw bog iron | raw bog iron / raw iron | raw bog iron / raw bog iron |
| raw iron | raw cold iron | raw bog iron / raw iron | raw cold iron / raw cold iron |
| raw iron | raw infernal iron | raw bog iron / raw iron | raw infernal iron / raw infernal iron |
| raw steel | raw obsidian steel | raw steel / raw steel | raw obsidian steel / raw obsidian steel |
| raw bone | raw drake bone | raw bone / raw bone | raw drake bone / raw drake bone |

## 7. The typed things in the kept reading cases

307 cases; 72 steps name a thing, in 35 different phrases. Each was asked of the one big pack of section 3, not of the case's own scene, so a thing the case holds and the pack lacks (a key item, a quest thing) is answered wrongly by both. Same answer from both, right or wrong: 72. Different: 0. Both find nothing: 12. `resolve` reports a tie: 12.

Steps by kind: give 22, use 8, show 5, sell 5, accept_quest 4, craft 4, steal 4, gamble 3, drop 2, pick_up 2, equip 2, forage 2, commission 2, store 1, retrieve 1, discard 1, abandon_quest 1, unlock 1, buy 1, harvest 1.

## 8. The worked cases of doc 72a, run

The third column is how each case was run, by a rule of this script: a line beginning "I ", "she ", "He " or "pick up " is taken as a whole typed line for which the reader named no thing. It is a choice, not a measurement of the reader.
`Today` is `on_drop`'s order, less key items and less its trial branch (`_material_object`).

| Held | Typed | Run as | Today (`on_drop`'s order) | `resolve` | |
|---|---|---|---|---|---|
| a rope ladder in hand; rope in the pack | "the rope ladder" | a name the reader gave | in hand: rope ladder | in hand: rope ladder | same |
| a rope ladder in hand; rope in the pack | "the rope" | a name the reader gave | in hand: rope ladder | pack: rope | **differs** |
| a torch in the pack | "torches" | a name the reader gave | nothing | pack: torch | **differs** |
| an iron longsword in the pack | "my old longsword" | a name the reader gave | pack: iron longsword | pack: iron longsword | same |
| a torch in the pack | "I drop the torch by the door" | the whole line | pack: torch | pack: torch | same |
| a handaxe and a battleaxe in the pack | "the axe" | a name the reader gave | pack: handaxe | pack: handaxe (tied with battleaxe) | same |
| a crossbow in the pack | "bow" | a name the reader gave | pack: crossbow | pack: crossbow | same |
| raw iron in the pack | "I look around" | the whole line | pack: raw iron | nothing | **differs** |
| leather gloves in the pack | "glove" | a name the reader gave | pack: leather gloves | pack: leather gloves | same |
| a wolf hide thing in hand; raw wolf hide in the pack | "the wolf hide" | a name the reader gave | in hand: wolf hide cloak | in hand: wolf hide cloak (tied with raw wolf hide) | same |
| a longsword, then an iron longsword, in the pack | "the iron longsword" | a name the reader gave | pack: iron longsword | pack: iron longsword | same |
| an iron longsword, then a longsword, in the pack | "the longsword" | a name the reader gave | pack: iron longsword | pack: longsword | **differs** |
| a stone in hand | "pick up the stone" | the whole line | in hand: stone | in hand: stone | same |
| a pickaxe in hand | "pick up the stone" | the whole line | nothing | nothing | same |
| candles in the pack | "a candle" | a name the reader gave | pack: candles | pack: candles | same |
| cloth and traveler's clothes in the pack | "my clothes" | a name the reader gave | pack: traveler's clothes | pack: traveler's clothes | same |
| cloth and traveler's clothes in the pack | "the cloth" | a name the reader gave | pack: cloth | pack: cloth | same |
| studded leather and leather armor in the pack | "the leather armor" | a name the reader gave | pack: leather armor | pack: leather armor | same |
| studded leather and leather armor in the pack | "the leather" | a name the reader gave | pack: studded leather | pack: studded leather (tied with leather armor) | same |
| a reliquary in the pack | "reliquaries" | a name the reader gave | nothing | pack: reliquary | **differs** |
| a battleaxe in the pack | "battleaxes" | a name the reader gave | pack: battleaxe | pack: battleaxe | same |
| a quarterstaff in the pack | "staves" | a name the reader gave | nothing | pack: quarterstaff | **differs** |
| a torch, then a torc, in the pack | "the torc" | a name the reader gave | pack: torch | pack: torc | **differs** |
| silverleaf in the pack | "I leave the rest here" | the whole line | pack: silverleaf | nothing | **differs** |
| silverleaf in the pack | "she leaves it" | the whole line | nothing | nothing | same |
| silverleaf in the pack | "the leaves" | a name the reader gave | nothing | pack: silverleaf | **differs** |
| raw iron, then raw bog iron, in the pack | "the bog iron" | a name the reader gave | pack: raw bog iron | pack: raw bog iron | same |
| raw bog iron, then raw iron, in the pack | "the raw iron" | a name the reader gave | pack: raw bog iron | pack: raw iron | **differs** |
| nothing held | "the torch" | a name the reader gave | nothing | nothing | same |
| archmage's raiment and traveler's clothes in the pack | "the seer's cowl" | a name the reader gave | nothing | nothing | same |
| Dawnbreaker, Bane of Wyrms (a longsword) and a plain longsword in the pack | "Dawnbreaker longsword" | a name the reader gave | pack: Dawnbreaker, Bane of Wyrms | pack: Dawnbreaker, Bane of Wyrms | same |
| Dawnbreaker, Bane of Wyrms (a longsword) and a plain longsword in the pack | "the longsword" | a name the reader gave | pack: Dawnbreaker, Bane of Wyrms | pack: longsword | **differs** |
| Dawnbreaker, Bane of Wyrms (a longsword) and a plain longsword in the pack | "the bane of wyrms" | a name the reader gave | pack: Dawnbreaker, Bane of Wyrms | pack: Dawnbreaker, Bane of Wyrms | same |
| two stacks of torches in the pack | "a torch" | a name the reader gave | pack: torch | pack: torch | same |
| two plain longswords in the pack | "the longsword" | a name the reader gave | pack: longsword | pack: longsword | same |
| a pickaxe in hand | "picks up the stone" | a name the reader gave | nothing | nothing | same |
| a pickaxe in hand | "He picks up the stone" | the whole line | nothing | nothing | same |
| raw iron, then two stacks of raw bog iron, in the pack | "the iron" | a name the reader gave | pack: raw iron | pack: raw iron (tied with raw bog iron) | same |
| a longsword in the pack | "the sword" | a name the reader gave | pack: longsword | pack: longsword | same |
| a longsword in the pack | "I drop my sword" | the whole line | pack: longsword | nothing | **differs** |
| raw wolf hide in the pack | "wolf-hide" | a name the reader gave | pack: raw wolf hide | pack: raw wolf hide | same |
| a quarterstaff in the pack | "quarterstaves" | a name the reader gave | nothing | pack: quarterstaff | **differs** |
| a battleaxe in the pack | "the axe" | a name the reader gave | pack: battleaxe | pack: battleaxe | same |
| a battleaxe in the pack | "I drop the axe" | the whole line | pack: battleaxe | nothing | **differs** |
| raw griffon down in the pack | "I set down the lamp" | the whole line | pack: raw griffon down | pack: raw griffon down | same |
| traveler's clothes in the pack | "my clothes" | a name the reader gave | pack: traveler's clothes | pack: traveler's clothes | same |
| archmage's raiment and seer's cowl in the pack | "the seer's cowl" | a name the reader gave | pack: seer's cowl | pack: seer's cowl | same |

Words of the typed lines above, as the rule reduces them:

- "Dawnbreaker longsword" -> dawnbreaker, longsword
- "He picks up the stone" -> he, stone
- "I drop my sword" -> drop, sword
- "I drop the axe" -> axe, drop
- "I drop the torch by the door" -> by, door, drop, torch
- "I leave the rest here" -> here, rest
- "I look around" -> around, look
- "I set down the lamp" -> down, lamp, set
- "a candle" -> candle
- "a torch" -> torch
- "battleaxes" -> battleax
- "bow" -> bow
- "glove" -> glof
- "my clothes" -> clothe
- "my old longsword" -> longsword, old
- "pick up the stone" -> stone
- "picks up the stone" -> stone
- "quarterstaves" -> quarterstaf
- "reliquaries" -> reliquary
- "she leaves it" -> leaf, she
- "staves" -> staf
- "the axe" -> axe
- "the bane of wyrms" -> bane, wyrm
- "the bog iron" -> bog, iron
- "the cloth" -> cloth
- "the iron" -> iron
- "the iron longsword" -> iron, longsword
- "the leather" -> leather
- "the leather armor" -> armor, leather
- "the leaves" -> leaf
- "the longsword" -> longsword
- "the raw iron" -> iron, raw
- "the rope" -> rope
- "the rope ladder" -> ladder, rope
- "the seer's cowl" -> cowl, seer
- "the sword" -> sword
- "the torc" -> torc
- "the torch" -> torch
- "the wolf hide" -> hide, wolf
- "torches" -> torch
- "wolf-hide" -> hide, wolf

## 9. The tests that read every game file

948 test files in `tools/sim`. A new file under `engine/` is read by each of these without being named in them.

- 48 read the shared list of game files (`tools/sim/game_files.py`): acting_character_630_test.py, actor_632_test.py, append_paths_590_test.py, audit_log_test.py, bare_log_writes_809_test.py, built_check_775_test.py, carried_faults_781_test.py, channel_580_test.py, circumstances_483_test.py, claims_482_test.py, coin_in_803_test.py, coin_out_804_test.py, crash_log_781b_test.py, danger_hidden_647_test.py, data_check_once_776_test.py, datahash_tools_785_test.py, determinism_439_test.py, floor_figures_842_test.py, fresh_world_434_test.py, game_files_788_test.py, kept_lines_dash_620_test.py, leaving_said_664_test.py, log_caps_779_test.py, log_is_facts_817_test.py, logs_beside_exe_777_test.py, move_rule_guard_814_test.py, names_vocab_786_test.py, one_purse_802_test.py, own_logs_779b_test.py, owned_state_633_test.py, page_words_848_test.py, raw_statuses_810_test.py, reagent_stack_740_test.py, regard_480_test.py, rounds_fought_813_test.py, row_keys_622_test.py, server_522_test.py, slots_836_test.py, stop_left_736_test.py, story_dice_639_test.py, stream_object_581_test.py, telling_memory_761_test.py, tools_door_785b_test.py, town_memory_484_test.py, turn_context_631_test.py, updates_test.py, wager_death_805_test.py, worldstate_589_test.py.
- 12 call `tools/purity.py`, each for one kind of write, over the folders or files that tool names: battlefield_test.py, cause_first_757_test.py, closing_510_test.py, dice_501_test.py, fence_476_test.py, fight_service_fence_test.py, hp_writes_505_test.py, leaves_fight_766_test.py, marks_499_test.py, outright_kill_773_test.py, status_507_test.py, turned_side_774_test.py.
- 1 use the census of searches over the typed line (`tools/line_census.py`): line_patterns_648_test.py.

## 10. What `whole_words` gives up, and a rule that was rejected

Eleven short words a player might type for a longer name, chosen by hand as probes. Each was asked of the one big pack of section 3: by today's `inventory.find`, by `resolve` as a name the reader gave, and by `resolve` with `whole_words`.

| Typed | `inventory.find` | `resolve`, a name | `resolve`, `whole_words` |
|---|---|---|---|
| sword | shortsword | shortsword and 2 tied | None |
| bow | shortbow | shortbow and 3 tied | None |
| axe | handaxe | handaxe and 2 tied | None |
| helm | iron helm | iron helm and 1 tied | iron helm |
| hide | hide armor | hide armor and 14 tied | hide armor and 8 tied |
| wood | wooden shield | wooden shield and 6 tied | None |
| leaf | silverleaf | silverleaf and 1 tied | None |
| staff | quarterstaff | quarterstaff and 2 tied | arcane staff |
| mail | scale mail | scale mail and 1 tied | scale mail |
| shield | wooden shield | wooden shield and 1 tied | wooden shield and 1 tied |
| armor | padded armor | padded armor and 3 tied | padded armor and 3 tied |

The line "she leaves it", asked of a pack that holds silverleaf: as a name the reader gave, silverleaf; with `whole_words`, nothing.

The rejected rule: reduce a word ending in "xe" by its last letter, so that "battleaxe" and "battleaxes" share a key. With it, 0 words differ from their plural, not 3. But "the axe", asked of a pack that holds a battleaxe, finds nothing; without the rule it finds battleaxe.

## The script

```python
"""Read-only facts for build B1 (doc 72a). Run from the root of the tree it reads:

    PYTHONUTF8=1 python <this file> > FACTS.md

It imports three pure modules (engine.inventory, engine.items, engine.objects) and engine.quests for the game's own
pluraliser, reads data/replay/interp_cases.yaml, and parses source files with ast. It opens no save and writes nothing.
The functions stem, words and resolve below are the pseudocode of doc 72a section 3, typed out so that it can be run
against the game's own names. They are a rehearsal on paper's behalf. They are not the build.
"""
import ast
import glob
import re
import sys

sys.path.insert(0, ".")
import yaml  # noqa: E402

from core.models import Item  # noqa: E402
from engine import inventory as inv, items, objects, quests  # noqa: E402

out = []
P = out.append

# ------------------------------------------------------------------ the rule under rehearsal (doc 72a, section 3)
SMALL = {"the", "a", "an", "of", "some", "my", "that", "this", "it", "up", "pick", "take", "grab", "lift", "and", "to",
         "from", "leave"}
TRY_XE = False                                # a rule that was tried and rejected; section 10 of the output shows why


def stem(w, fired=None):
    fired = [] if fired is None else fired
    if len(w) > 4 and w.endswith("ies"):
        w = w[:-3] + "y"
        fired.append("ies")
    r = inv._stem(w)
    if len(r) >= 4 and r.endswith("ve"):
        r = r[:-2] + "f"
        fired.append("ve")
    elif len(r) >= 4 and r.endswith("ff"):
        r = r[:-1]
        fired.append("ff")
    elif TRY_XE and len(r) >= 4 and r.endswith("xe"):
        r = r[:-1]
    return r


def words(text):
    low = (text or "").lower().replace("_", " ").replace("-", " ")
    return {stem(w) for w in re.findall(r"[a-z]+", low) if len(w) > 1 and w not in SMALL and stem(w) not in SMALL}


class Ref:
    def __init__(self, store, id, name, extra="", n=1, thing=None, slot=""):
        self.store, self.id, self.name, self.extra, self.n, self.thing, self.slot = store, id, name, extra, n, thing, slot


def item_ref(store, it):
    return Ref(store, it.uid, it.name, f"{it.title} {it.good} {it.material} {items.base_of(it).name}", it.quantity, it)


def same_lot(a, b):
    return (a.store == b.store and isinstance(a.thing, Item) and isinstance(b.thing, Item)
            and (inv.interchangeable_lots(a.thing, b.thing) or inv.alike(a.thing, b.thing)))


def resolve(refs, phrase, whole_words=False):
    asked = words(phrase)
    best_ref, best_rank, also = None, None, []
    for r in refs:
        own = words(r.name)
        more = own | words(r.extra)
        shared = {w for w in asked if w in more or (not whole_words and len(w) >= 3 and any(w in m for m in more))}
        if not shared:
            continue
        full = bool(own) and own <= asked
        rank = (1 if full else 0, len(own) if full else 0, len(shared))
        if best_rank is None or rank > best_rank:
            best_ref, best_rank, also = r, rank, []
        elif rank == best_rank and not any(same_lot(x, r) for x in [best_ref] + also):
            also.append(r)
    return best_ref, also


# ------------------------------------------------------------------ 1. signatures
WANT = {
    "engine/inventory.py": ["_stem", "find", "take", "pick_up", "interchangeable_lots", "alike", "ground_items", "label", "is_good", "make_good"],
    "engine/objects.py": ["_words", "_own_words", "find", "here", "carried", "within_reach", "same_thing"],
    "engine/items.py": ["display_name", "base_of", "make_raw"],
    "engine/quests.py": ["plural"],
    "scenes/world.py": ["player_of", "minutes"],
    "scenes/inventory_actions.py": ["can_store", "stash_cap", "find_key", "refuse_key", "carried_named", "counted"],
    "scenes/passive_hooks.py": ["pack_slots"],
    "storage/campaign.py": ["load_place", "find_entities"],
}
P("# B1 facts, made by script")
P("")
P("Made by `b1_facts.py` (its text is at the end of this file) from the tree it was run in. Nothing here is typed by hand.")
P("")
P("## 1. The existing functions B1 calls or is compared with")
P("")
P("| File | Line | As written |")
P("|---|---|---|")
for path, names in WANT.items():
    src = open(path, encoding="utf-8").read()
    lines = src.split("\n")
    tree = ast.parse(src)
    found = {}
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name in names:
            found.setdefault(node.name, []).append(node.lineno)
    for name in names:
        for ln in found.get(name, []):
            P(f"| `{path}` | {ln} | `{lines[ln - 1].strip()[:110]}` |")
        if name not in found:
            P(f"| `{path}` | NOT FOUND | `{name}` |")
src = open("engine/objects.py", encoding="utf-8").read().split("\n")
for i, l in enumerate(src, 1):
    if l.startswith("_STOP"):
        P(f"| `engine/objects.py` | {i} | `{l.strip()[:150]}` |")
P("")
P("Fields of the records B1 reads (`core/models.py`):")
P("")
tree = ast.parse(open("core/models.py", encoding="utf-8").read())
for node in ast.walk(tree):
    if isinstance(node, ast.ClassDef) and node.name in ("Item", "KeyItem", "Entity"):
        fields = [n.target.id for n in node.body if isinstance(n, ast.AnnAssign) and isinstance(n.target, ast.Name)]
        P(f"- `{node.name}` (line {node.lineno}): {', '.join(fields)}")
P("")
P(f"`objects._STOP` holds {len(objects._STOP)} words: {', '.join(sorted(objects._STOP))}.")
P(f"`SMALL` in the rule holds {len(SMALL)}: the same and {', '.join(sorted(SMALL - objects._STOP)) or 'none'}; "
  f"missing from it: {', '.join(sorted(objects._STOP - SMALL)) or 'none'}.")
P("")

# ------------------------------------------------------------------ 2. finder census
P("## 2. The finder census (the fence's starting number)")
P("")
MODS = {"engine.inventory": {"find", "take", "pick_up"}, "engine.equipment": {"find"}, "engine.objects": {"find"}}
ANY = {"find_key", "carried_named", "ware_asked"}
sys.path.insert(0, "tools/sim")
from game_files import game_files  # noqa: E402  the project's own list of the game's files (f788). It asks git; it writes nothing.
files = [str(f).replace("\\", "/") for f in game_files()]
files = [f for f in files if f != "engine/holding.py"]
hits = []
for f in files:
    try:
        tree = ast.parse(open(f, encoding="utf-8").read())
    except SyntaxError:
        continue
    alias = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and node.module == "engine":
            for a in node.names:
                if f"engine.{a.name}" in MODS:
                    alias[a.asname or a.name] = f"engine.{a.name}"
        if isinstance(node, ast.Import):
            for a in node.names:
                if a.name in MODS and a.asname:
                    alias[a.asname] = a.name
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
            fn = node.func
            if fn.attr in ANY:
                hits.append((f, node.lineno, "." + fn.attr))
            elif isinstance(fn.value, ast.Name) and fn.value.id in alias and fn.attr in MODS[alias[fn.value.id]]:
                hits.append((f, node.lineno, alias[fn.value.id].split(".")[1] + "." + fn.attr))
by_fn, by_file = {}, {}
for f, ln, fn in hits:
    by_fn[fn] = by_fn.get(fn, 0) + 1
    by_file[f] = by_file.get(f, 0) + 1
P(f"Calls, in the game's files as `tools/sim/game_files.py` lists them and other than `engine/holding.py`, of "
  f"`inventory.find`, `inventory.take`, `inventory.pick_up`, `equipment.find`, `objects.find` "
  f"(under whatever name the file imports the module), and of any `.find_key(`, `.carried_named(`, `.ware_asked(`: "
  f"**{len(hits)}** in {len(by_file)} files ({len(files)} files parsed).")
P("")
P("| Function | Calls |")
P("|---|---|")
for fn in sorted(by_fn):
    P(f"| `{fn}` | {by_fn[fn]} |")
P("")
P("| File | Calls | Lines |")
P("|---|---|---|")
for f in sorted(by_file):
    P(f"| `{f}` | {by_file[f]} | {', '.join(str(ln) for g, ln, _ in hits if g == f)} |")
P("")

# ------------------------------------------------------------------ 3. the names
bag = []
for i, (gid, g) in enumerate(inv.GOODS.items()):
    bag.append(Item(uid=f"g{i}", base="goods", name=g.name, good=gid))
for i, (bid, b) in enumerate(items.CATALOG.items()):
    if bid not in ("goods", "raw_material"):
        bag.append(Item(uid=f"b{i}", base=bid, name=b.name))
for i, (mid, m) in enumerate(items.MATERIALS.items()):
    bag.append(Item(uid=f"m{i}", base="raw_material", name=f"raw {m.name}", material=mid))
refs = [item_ref("pack", it) for it in bag]
P("## 3. The names the rule was run against")
P("")
P(f"One item of each: {len(inv.GOODS)} goods, {len(items.CATALOG) - 2} base items named by their base, "
  f"{len(items.MATERIALS)} raw materials named as `items.make_raw` names them (\"raw <material>\"). {len(bag)} items in one pack, "
  f"in that order. A real pack holds far fewer, and real gear carries a longer name; this is the hardest case for telling names apart, "
  f"not a picture of play.")
P("")

# ------------------------------------------------------------------ 4. one word, singular and plural
P("## 4. Does a word and its plural reduce to the same key?")
P("")
vocab = sorted({w for it in bag for w in re.findall(r"[a-z]+", it.name.lower()) if w not in SMALL and len(w) > 2})
bad_new, bad_old = [], []
for w in vocab:
    pl = quests.plural(w)
    if stem(pl) != stem(w):
        bad_new.append((w, pl, stem(w), stem(pl)))
    if inv._stem(pl) != inv._stem(w):
        bad_old.append((w, pl, inv._stem(w), inv._stem(pl)))
P(f"{len(vocab)} different words in those names, leaving out the words of `SMALL` and words under three letters. "
  f"The plural is the game's own (`quests.plural`); it is wrong for a word ending in f (\"staff\" gives \"stafves\").")
use = {}
for w in vocab:
    for form in (w, quests.plural(w)):
        fired = []
        stem(form, fired)
        for r in fired:
            use.setdefault(r, set()).add(w)
P("Which of the rule's own steps act on those words or their plurals: "
  + "; ".join(f"`{r}` on {len(use.get(r, ()))} ({', '.join(sorted(use.get(r, ()))[:8])}{' ...' if len(use.get(r, ())) > 8 else ''})"
              for r in ("ies", "ve", "ff")) + ".")
fe = [w for w in vocab if w.endswith("fe")]
P(f"Words ending in fe: {len(fe)} ({', '.join(fe) or 'none'}).")
empty = [it.name for it in bag if not words(it.name)]
P(f"Names the rule reduces to no word at all: {len(empty)}.")
ie = [w for w in vocab if w.endswith("ie")]
cy = [w for w in vocab if w.endswith("y") and w[-2] not in "aeiou"]
P(f"Words ending in a consonant and y: {len(cy)} ({', '.join(cy)}). Words ending in ie: {len(ie)} ({', '.join(ie) or 'none'}).")
P("")
P(f"- With the rule's `stem`: {len(bad_new)} words differ from their plural.")
for w, pl, a, b in bad_new:
    P(f"  - {w} -> {a}; {pl} -> {b}")
P(f"- With today's `inventory._stem` alone: {len(bad_old)} differ.")
for w, pl, a, b in bad_old:
    P(f"  - {w} -> {a}; {pl} -> {b}")
P("")


def plural_name(name):
    head, of, rest = name.partition(" of ")
    return name if head.endswith("s") else quests.plural(head) + of + rest


# ------------------------------------------------------------------ 5. each name typed as itself and as its plural
P("## 5. Each name typed as itself, and as its plural")
P("")


def old_find(phrase):
    it = inv.find(bag, phrase)
    return items.display_name(it) if it else None


def new_find(phrase):
    r, also = resolve(refs, phrase)
    return (r.name if r else None), [a.name for a in also]


rows = {"self": [0, 0, []], "plural": [0, 0, []]}
for it in bag:
    name = items.display_name(it)
    for kind, phrase in (("self", name), ("plural", plural_name(name))):
        if kind == "plural" and phrase == name:
            continue
        o = old_find(phrase)
        n, also = new_find(phrase)
        rows[kind][0] += o == name
        rows[kind][1] += n == name
        if o != name or n != name or also:
            rows[kind][2].append((phrase, name, o, n, also))
for kind in ("self", "plural"):
    okold, oknew, bad = rows[kind]
    total = len(bag) if kind == "self" else sum(1 for it in bag if plural_name(items.display_name(it)) != items.display_name(it))
    P(f"**Typed as {'itself' if kind == 'self' else 'its plural'}** ({total} names): today's `inventory.find` picks the right item "
      f"for {okold}; `resolve` for {oknew}.")
    P("")
    if bad:
        P("| Typed | The item meant | `inventory.find` | `resolve` | `resolve` also ranked the same |")
        P("|---|---|---|---|---|")
        for phrase, name, o, n, also in bad:
            P(f"| {phrase} | {name} | {o if o != name else 'right'} | {n if n != name else 'right'} | {', '.join(also) or ''} |")
        P("")

# ------------------------------------------------------------------ 6. names inside names
P("## 6. Names whose words are all inside a longer name")
P("")
pairs = []
for a in refs:
    for b in refs:
        wa, wb = words(a.name), words(b.name)
        if a is not b and wa and wa < wb:
            pairs.append((a.name, b.name))
P(f"{len(pairs)} pairs. For each, the shorter name typed must pick the shorter, and the longer the longer.")
P("")
if pairs:
    P("| Shorter | Longer | Typing the shorter: find / resolve | Typing the longer: find / resolve |")
    P("|---|---|---|---|")
    for a, b in pairs:
        P(f"| {a} | {b} | {old_find(a)} / {new_find(a)[0]} | {old_find(b)} / {new_find(b)[0]} |")
    P("")

# ------------------------------------------------------------------ 7. the kept reading cases
P("## 7. The typed things in the kept reading cases")
P("")
cases = yaml.safe_load(open("data/replay/interp_cases.yaml", encoding="utf-8"))
steps = []
for c in cases:
    for s in c.get("plan") or []:
        if isinstance(s, dict) and str(s.get("item") or "").strip():
            steps.append((c.get("name"), s.get("kind"), str(s["item"])))
same, diff = 0, []
for cname, kind, phrase in steps:
    o = old_find(phrase)
    n, also = new_find(phrase)
    if o == n:
        same += 1
    else:
        diff.append((cname, kind, phrase, o, n, also))
distinct = sorted({p for _, _, p in steps})
none_both = sum(1 for _, _, p in steps if old_find(p) is None and new_find(p)[0] is None)
tied = sum(1 for _, _, p in steps if new_find(p)[1])
P(f"{len(cases)} cases; {len(steps)} steps name a thing, in {len(distinct)} different phrases. Each was asked of the one big pack "
  f"of section 3, not of the case's own scene, so a thing the case holds and the pack lacks (a key item, a quest thing) is answered "
  f"wrongly by both. Same answer from both, right or wrong: {same}. Different: {len(diff)}. Both find nothing: {none_both}. "
  f"`resolve` reports a tie: {tied}.")
P("")
if diff:
    P("| Case | Kind | Typed | `inventory.find` | `resolve` | also |")
    P("|---|---|---|---|---|---|")
    for cname, kind, phrase, o, n, also in diff:
        P(f"| {cname} | {kind} | {phrase} | {o} | {n} | {', '.join(also)} |")
    P("")
kinds = {}
for _, kind, _ in steps:
    kinds[kind] = kinds.get(kind, 0) + 1
P("Steps by kind: " + ", ".join(f"{k} {v}" for k, v in sorted(kinds.items(), key=lambda kv: -kv[1])) + ".")
P("")

# ------------------------------------------------------------------ 8. the worked cases of the spec
P("## 8. The worked cases of doc 72a, run")
P("")


class E:
    def __init__(self, name, what=""):
        self.name, self.data, self.ref = name, {"what": what}, "e:" + name


def good(gid, uid):
    return Item(uid=uid, base="goods", name=inv.GOODS[gid].name, good=gid)


def gear(bid, name, uid, material=""):
    return Item(uid=uid, base=bid, name=name, material=material)


def carried_named(hand, phrase):
    o = objects.find(hand, phrase)
    return o if o is not None and objects._words(phrase) <= objects._words(o.name) else None


def today_drop(hand, pack, phrase):
    """on_drop's order today, less key items: a thing in hand named in full, the pack, a thing in hand loosely."""
    o = carried_named(hand, phrase)
    if o is not None:
        return "in hand: " + o.name
    it = inv.find(pack, phrase)
    if it:
        return "pack: " + items.display_name(it)
    o = objects.find(hand, phrase)
    return "in hand: " + o.name if o is not None else "nothing"


def shown(r):
    return items.display_name(r.thing) if isinstance(r.thing, Item) else r.name


def after_drop(hand, pack, phrase, whole=False):
    rs = [Ref("hand", e.ref, e.name, "", 1, e) for e in hand] + [item_ref("pack", it) for it in pack]
    r, also = resolve(rs, phrase, whole_words=whole)
    if r is None:
        return "nothing"
    return ("in hand: " if r.store == "hand" else "pack: ") + shown(r) + (" (tied with " + ", ".join(shown(a) for a in also) + ")" if also else "")


FIX = [
    ("a rope ladder in hand; rope in the pack", [E("rope ladder")], [good("rope", "p1")], "the rope ladder"),
    ("a rope ladder in hand; rope in the pack", [E("rope ladder")], [good("rope", "p1")], "the rope"),
    ("a torch in the pack", [], [good("torch", "p1")], "torches"),
    ("an iron longsword in the pack", [], [gear("longsword", "iron longsword", "p1", "iron")], "my old longsword"),
    ("a torch in the pack", [], [good("torch", "p1")], "I drop the torch by the door"),
    ("a handaxe and a battleaxe in the pack", [], [gear("handaxe", "handaxe", "p1"), gear("battleaxe", "battleaxe", "p2")], "the axe"),
    ("a crossbow in the pack", [], [gear("crossbow", "crossbow", "p1")], "bow"),
    ("raw iron in the pack", [], [Item(uid="p1", base="raw_material", name="raw iron", material="iron")], "I look around"),
    ("leather gloves in the pack", [], [gear("leather_gloves", "leather gloves", "p1")], "glove"),
    ("a wolf hide thing in hand; raw wolf hide in the pack", [E("wolf hide cloak")],
     [Item(uid="p1", base="raw_material", name="raw wolf hide", material="wolf_hide")], "the wolf hide"),
    ("a longsword, then an iron longsword, in the pack", [],
     [gear("longsword", "longsword", "p1"), gear("longsword", "iron longsword", "p2", "iron")], "the iron longsword"),
    ("an iron longsword, then a longsword, in the pack", [],
     [gear("longsword", "iron longsword", "p1", "iron"), gear("longsword", "longsword", "p2")], "the longsword"),
    ("a stone in hand", [E("stone")], [], "pick up the stone"),
    ("a pickaxe in hand", [E("pickaxe")], [], "pick up the stone"),
    ("candles in the pack", [], [good("candles", "p1")], "a candle"),
    ("cloth and traveler's clothes in the pack", [], [good("cloth", "p1"), gear("clothes", "traveler's clothes", "p2")], "my clothes"),
    ("cloth and traveler's clothes in the pack", [], [good("cloth", "p1"), gear("clothes", "traveler's clothes", "p2")], "the cloth"),
    ("studded leather and leather armor in the pack", [],
     [gear("studded", "studded leather", "p1"), gear("leather", "leather armor", "p2")], "the leather armor"),
    ("studded leather and leather armor in the pack", [],
     [gear("studded", "studded leather", "p1"), gear("leather", "leather armor", "p2")], "the leather"),
    ("a reliquary in the pack", [], [gear("reliquary", "reliquary", "p1")], "reliquaries"),
    ("a battleaxe in the pack", [], [gear("battleaxe", "battleaxe", "p1")], "battleaxes"),
    ("a quarterstaff in the pack", [], [gear("quarterstaff", "quarterstaff", "p1")], "staves"),
    ("a torch, then a torc, in the pack", [], [good("torch", "p1"), gear("torc", "torc", "p2")], "the torc"),
    ("silverleaf in the pack", [], [good("silverleaf", "p1")], "I leave the rest here"),
    ("silverleaf in the pack", [], [good("silverleaf", "p1")], "she leaves it"),
    ("silverleaf in the pack", [], [good("silverleaf", "p1")], "the leaves"),
    ("raw iron, then raw bog iron, in the pack", [],
     [Item(uid="p1", base="raw_material", name="raw iron", material="iron"),
      Item(uid="p2", base="raw_material", name="raw bog iron", material="bog_iron")], "the bog iron"),
    ("raw bog iron, then raw iron, in the pack", [],
     [Item(uid="p1", base="raw_material", name="raw bog iron", material="bog_iron"),
      Item(uid="p2", base="raw_material", name="raw iron", material="iron")], "the raw iron"),
    ("nothing held", [], [], "the torch"),
    ("archmage's raiment and traveler's clothes in the pack", [],
     [gear("archmage_raiment", "archmage's raiment", "p1"), gear("clothes", "traveler's clothes", "p2")], "the seer's cowl"),
    ("Dawnbreaker, Bane of Wyrms (a longsword) and a plain longsword in the pack", [],
     [Item(uid="p1", base="longsword", name="Dawnbreaker", title="Bane of Wyrms", material="iron"), gear("longsword", "longsword", "p2")],
     "Dawnbreaker longsword"),
    ("Dawnbreaker, Bane of Wyrms (a longsword) and a plain longsword in the pack", [],
     [Item(uid="p1", base="longsword", name="Dawnbreaker", title="Bane of Wyrms", material="iron"), gear("longsword", "longsword", "p2")],
     "the longsword"),
    ("Dawnbreaker, Bane of Wyrms (a longsword) and a plain longsword in the pack", [],
     [Item(uid="p1", base="longsword", name="Dawnbreaker", title="Bane of Wyrms", material="iron"), gear("longsword", "longsword", "p2")],
     "the bane of wyrms"),
    ("two stacks of torches in the pack", [], [good("torch", "p1"), good("torch", "p2")], "a torch"),
    ("two plain longswords in the pack", [], [gear("longsword", "longsword", "p1"), gear("longsword", "longsword", "p2")],
     "the longsword"),
    ("a pickaxe in hand", [E("pickaxe")], [], "picks up the stone"),
    ("a pickaxe in hand", [E("pickaxe")], [], "He picks up the stone"),
    ("raw iron, then two stacks of raw bog iron, in the pack", [],
     [Item(uid="p1", base="raw_material", name="raw iron", material="iron"),
      Item(uid="p2", base="raw_material", name="raw bog iron", material="bog_iron"),
      Item(uid="p3", base="raw_material", name="raw bog iron", material="bog_iron")], "the iron"),
    ("a longsword in the pack", [], [gear("longsword", "longsword", "p1")], "the sword"),
    ("a longsword in the pack", [], [gear("longsword", "longsword", "p1")], "I drop my sword"),
    ("raw wolf hide in the pack", [], [Item(uid="p1", base="raw_material", name="raw wolf hide", material="wolf_hide")], "wolf-hide"),
    ("a quarterstaff in the pack", [], [gear("quarterstaff", "quarterstaff", "p1")], "quarterstaves"),
    ("a battleaxe in the pack", [], [gear("battleaxe", "battleaxe", "p1")], "the axe"),
    ("a battleaxe in the pack", [], [gear("battleaxe", "battleaxe", "p1")], "I drop the axe"),
    ("raw griffon down in the pack", [], [Item(uid="p1", base="raw_material", name="raw griffon down", material="griffon_down")],
     "I set down the lamp"),
    ("traveler's clothes in the pack", [], [gear("clothes", "traveler's clothes", "p1")], "my clothes"),
    ("archmage's raiment and seer's cowl in the pack", [],
     [gear("archmage_raiment", "archmage's raiment", "p1"), gear("seers_cowl", "seer's cowl", "p2")], "the seer's cowl"),
]
WHOLE = ("I ", "she ", "He ", "pick up ")        # lines where the reader is taken to have named no thing: the whole line is used
P("The third column is how each case was run, by a rule of this script: a line beginning \"I \", \"she \", \"He \" or \"pick up \" is "
  "taken as a whole typed line for which the reader named no thing. It is a choice, not a measurement of the reader.")
P("`Today` is `on_drop`'s order, less key items and less its trial branch (`_material_object`).")
P("")
P("| Held | Typed | Run as | Today (`on_drop`'s order) | `resolve` | |")
P("|---|---|---|---|---|---|")
for held, hand, pack, phrase in FIX:
    whole = phrase.startswith(WHOLE)
    t, a = today_drop(hand, pack, phrase), after_drop(hand, pack, phrase, whole)
    P(f"| {held} | \"{phrase}\" | {'the whole line' if whole else 'a name the reader gave'} | {t} | {a} | "
      f"{'same' if t == a.split(' (tied')[0] else '**differs**'} |")
P("")
P("Words of the typed lines above, as the rule reduces them:")
P("")
for phrase in sorted({f[3] for f in FIX}):
    P(f"- \"{phrase}\" -> {', '.join(sorted(words(phrase))) or '(nothing)'}")
P("")
P("## 9. The tests that read every game file")
P("")
tests = sorted(glob.glob("tools/sim/*_test.py"))
gf = [t.replace("\\", "/").split("/")[-1] for t in tests if "game_files" in open(t, encoding="utf-8").read()]
pu = [t.replace("\\", "/").split("/")[-1] for t in tests if "purity." in open(t, encoding="utf-8").read()]
lc = [t.replace("\\", "/").split("/")[-1] for t in tests if "line_census" in open(t, encoding="utf-8").read()]
P(f"{len(tests)} test files in `tools/sim`. A new file under `engine/` is read by each of these without being named in them.")
P("")
P(f"- {len(gf)} read the shared list of game files (`tools/sim/game_files.py`): " + ", ".join(gf) + ".")
P(f"- {len(pu)} call `tools/purity.py`, each for one kind of write, over the folders or files that tool names: " + ", ".join(pu) + ".")
P(f"- {len(lc)} use the census of searches over the typed line (`tools/line_census.py`): " + ", ".join(lc) + ".")
P("")
P("## 10. What `whole_words` gives up, and a rule that was rejected")
P("")
P("Eleven short words a player might type for a longer name, chosen by hand as probes. Each was asked of the one big pack of "
  "section 3: by today's `inventory.find`, by `resolve` as a name the reader gave, and by `resolve` with `whole_words`.")
P("")
P("| Typed | `inventory.find` | `resolve`, a name | `resolve`, `whole_words` |")
P("|---|---|---|---|")
for w in ("sword", "bow", "axe", "helm", "hide", "wood", "leaf", "staff", "mail", "shield", "armor"):
    a = resolve(refs, w)
    b = resolve(refs, w, whole_words=True)
    P(f"| {w} | {old_find(w)} | {a[0].name if a[0] else None}{' and ' + str(len(a[1])) + ' tied' if a[1] else ''} | "
      f"{b[0].name if b[0] else None}{' and ' + str(len(b[1])) + ' tied' if b[1] else ''} |")
P("")
leaf = [item_ref("pack", good("silverleaf", "p1"))]
loose, strict = resolve(leaf, "she leaves it")[0], resolve(leaf, "she leaves it", whole_words=True)[0]
P(f"The line \"she leaves it\", asked of a pack that holds silverleaf: as a name the reader gave, "
  f"{loose.name if loose else 'nothing'}; with `whole_words`, {strict.name if strict else 'nothing'}.")
P("")
one = [item_ref("pack", gear("battleaxe", "battleaxe", "p1"))]
before = resolve(one, "the axe")[0]
TRY_XE = True
after = resolve(one, "the axe")[0]
left = [w for w in vocab if stem(quests.plural(w)) != stem(w)]
TRY_XE = False
P(f"The rejected rule: reduce a word ending in \"xe\" by its last letter, so that \"battleaxe\" and \"battleaxes\" share a key. "
  f"With it, {len(left)} words differ from their plural, not 3. But \"the axe\", asked of a pack that holds a battleaxe, finds "
  f"{after.name if after else 'nothing'}; without the rule it finds {before.name if before else 'nothing'}.")
P("")
P("## The script")
P("")
P("```python")
P(open(__file__, encoding="utf-8").read().rstrip())
P("```")
sys.stdout.write("\n".join(out) + "\n")
```
