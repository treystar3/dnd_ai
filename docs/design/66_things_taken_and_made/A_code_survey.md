# T1: how things come to exist, are taken, carried, shown and made (tree codex/trial-62, default switches)

Tree root: C:/Users/tstil/.codex/worktrees/meravia-trial-62/dnd_ai. All paths below are relative to it. Read only; nothing was run.
Default game = every switch in config.py:2-26 off (all `DND_*` env defaults are off, except ACTION_CONTRACT_DISCOVERY, which only matters under the pilot,
config.py:3). Claims checked in source; things I did not read are marked "not read". Claims from the lead (docs/design/64_rebuild_handoff/C_engine_map.md
D, E, F) that I tried to confirm: all that I used were confirmed; I dropped 0 of them. Lines I could not verify are said so, not asserted.

---------------------------------------------------------------------------------------------------------------------------------------

## 1. Two kinds of thing (and a third: key items)

### ITEM (core/models.py `Item`, 185-206)
- Fields: `uid` and `base` and `name` (no defaults, 187-189); `rarity`="common", `item_level`=1, `source`, `material`, `gem`, `properties`, `description`, `title`,
  `legendary_effect`, `trait`, `relic`, `enchantments`, `good` (id in goods.yaml), `origin`, `quantity`=1, `reforged`, `spell` (190-206).
- Stored: inside the character record: `Character.inventory: list[Item]`, `Character.equipment: dict[str, Item]` (core/models.py:299-300); the item box
  `PlayerState.stash: list[Item]` (storage/campaign.py:95); the place's `ground: list[dict]` = `{"item": Item dump, "minute": n}` (campaign.py:72;
  engine/inventory.py:413-422); an NPC's `possessions` (inventory_actions.py:1061). Not in the `entities` table.
- Id: yes, `uid` = `streams.new_id(10)` (engine/inventory.py:173, engine/items.py:224/230); a stack split gets a fresh uid (inventory.py:223).
- Who holds: the pack of a character, an NPC (`npc.possessions`), a place's ground, the stash.
- Weight/value/uses: no weight field. Armor weight is a base property (`BaseItem.weight`, items.py:42; `items.weight` 262-268). Value is derived
  (`items.price` 367-381; a good's price from goods.yaml `Good.price`, inventory.py:22-37). A good has `stack` (inventory.py:27) and `mass`; "uses" exist only as
  goods consumed by `on_use` (inventory_actions.py:292-333) and a relic's `uses` dict (models.py:200).
- Caps: pack slots 20 (data/rules/inventory.yaml:3, plus passives, scenes/passive_hooks.py:186-189); stash 40 (inventory.yaml:4, inventory_actions.py:94-95);
  ground items vanish after 3 days (inventory.yaml:5; inventory.py:413-417). A pack that is full leaves the overflow on the ground
  (inventory_actions.py:61-86). Stacks: `stack_size` (inventory.py:176-181).
- Tags: a BaseItem has `tags: list[str]` from data/world/items.yaml (items.py:45). An Item has no tags field of its own; no generator sets any.

### OBJECT (engine/objects.py; an `Entity` of kind `object`, core/models.py:321-339)
- Fields (Entity): `ref`, `kind`, `name`, `pronoun`, `people`, `look`, `state`, `since`, `deadline`, `place`, `owner`, `tags: dict[str,int]` (unused here),
  `links`, `data: dict`, `history`. What `objects.make` puts in `data` (objects.py:112-114): `what` (the model's sentence), `tags` (a list of tag names),
  `made_by`, `part` (ref of the part the player stood at, or ""), `touched` (minute), `how`, `mark` (the place-mark text).
- Stored: the `entities` table (ref, kind, state, json), storage/campaign.py (listed in the lead D; `store.save_entity`/`find_entities`).
- Id: yes, the `ref` `object:<place>:<slug>`; a second of the same name gets `:2`, `:3` (objects.py:106-110). Slug = name without article, 40 chars (objects.py:97-98).
- Who holds: nobody (`state` here/broken/hidden, `place` set, `owner` ""), or one character (`state` carried, `owner` = character id) (objects.py:221-223, 250).
  Lifecycle data/rules/lifecycles.yaml:75-83: states here, carried, hidden, broken, destroyed, gone; start here; final destroyed, gone; moves: here to
  carried/hidden/broken/destroyed/gone; carried to here/destroyed/gone ("a thing is broken where it lies, never in hand", line 81); hidden to here/carried/gone;
  broken to here/carried/destroyed/gone. Destroyed or gone: the row is deleted (objects.py:296-301).
- Weight/value/uses: none. No weight, no price, no use count. Only the tag `heavy` (a refusal to lift) and the other tags below.
- Caps and cleanup (data/rules/objects.yaml:18-20): `per_place: 6` unowned, non-authored things at a place (objects.py:307-317 `trim`, called at the end of `make` and
  `drop`: the oldest untouched go, `change(... "gone", "faded")`); `fade_days: 30` untouched, unowned (objects.py:203-205); `carried_most: 4` per character
  (objects.py:244-245). A carried thing never fades (`_faded` needs `not e.owner`). I found no other cleanup of carried things (no death/leave handler; searched
  `objects.carried(` callers).
- Tags: `tags_for(name, what)` (objects.py:82-85): the words of `"{name} {what}"` (lower-cased, 's' stripped when longer than 3 letters, stop words dropped,
  objects.py:25-29) intersected with the word lists in objects.yaml:7-16: cover, heavy, flammable, sharp, container, light_source, climbable. So the tags come from the
  words the MODEL wrote for name and `what`. Note `fence` and `door`, `wall`, `post`, `gate`, `table`, `tree` etc. are in `heavy` (objects.yaml:9-11), so a "plank
  off the fence" named "fence plank" is tagged heavy (the word `fence` is in the name) and would be refused by `take` ("heavy", objects.py:242-243).
- Pack interplay: an object is "no item of the pack" (objects.py:222 docstring); it is shown in the inventory pane (world.py:4279, 4313) and the narrator's
  gear line "holding ..." (world.py:375-376).

### KEY ITEM (third kind; core/models.py:214-223, `Character.key_items`)
`id`, `name`, `description`, `kind` key/quest, `source`, `day`, `for_whom`, `opens`. "Takes no pack slot, can't be sold or dropped, survives death" (docstring 215).
Made by: story gifts (inventory_actions.py:163-169, 171-180) and by a successful `steal` of a model-named record (law_actions.py:193-200, see section 4).

---------------------------------------------------------------------------------------------------------------------------------------

## 2. Can one become the other?

- Object to pack Item: only when the object's own NAME is a good. `take_object` (inventory_actions.py:398-429): `good = inv.is_good(obj.name)`; if it is a
  good of goods.yaml (`good in inv.GOODS`) the object is deleted (`objects.change(... "gone", "taken into the pack")`) and `to_pack(inv.make_good(good))`
  (410-415). `is_good` (inventory.py:119-145) wants a word of a good's name and a head that is that good's head or a `good_forms` word, and refuses a "trifle" first word
  (`scrap, length, stub, shred, strip, splinter, sliver, fragment, thread, twist, swatch`, inventory.yaml:73). "a scrap of cloth" is no good. A name that matches a raw
  MATERIAL ("wool" is `wool_linen`'s name, materials.yaml:358-359) makes `is_good` return `"material:wool_linen"`, which is truthy but `not in inv.GOODS`, so such an object falls through to
  `objects.take` and is carried as an object (inventory_actions.py:410-417). I found no code that turns an object into a gear Item, a raw-material Item, or a key item.
- How an object becomes `carried`: only `objects.take(store, e, cid, minute)` (objects.py:240-256), reached from `take_object` (inventory_actions.py:417),
  `physical_placement.execute` take (physical_placement.py:380, pilot only) and `enroll_fixture` (pilot only). `objects.change(... to="carried")` raises (objects.py:278-279).
  No act-ruling change writes `carried` (act.apply 1322-1338 maps changes to broken/here/hidden/destroyed or a `moved` to a part; changes.yaml has no pick-up change).
  `take` refuses when the thing has tag `heavy` ("heavy") or the character already carries 4 things ("full").
- What a carried object can then be used for: (a) it is an `o<n>` target "carried by you" in the open ruling (targets.py:93-98), so a ruling can `uses` it and its tags
  count (`Checked.enabled`, act.py:492); (b) it counts toward the kit goods an act leans on: `kit_held` (act.py:929-936) adds `_good_of(name)` for carried things, so "a coil of rope"
  carried is the rope; (c) it can be set down (`drop_object`, inventory_actions.py:437-449; `on_drop` 451-473; `on_discard` 239-247); (d) it shows in the inventory pane
  (world.py:4279/4313) and the narrator's gear line (375-376). It cannot be: shown (`on_show` looks only at key items and the pack, 275-281), given (`give_goods` looks only in the pack,
  1044-1055), used (`on_use` looks only at the pack, 292-310), stored, sold (not read: `on_sell` not opened). It can be broken only after it is set down (lifecycle, line 81).
- Item to object: none found. `objects.make` callers are `ruling.make_room` (ruling.py:308), `markers.place_marker` (markers.py:196, only for the marker feature, off:
  objects.yaml:21 `marker_relations: false`) and `objects.station_offcut` (objects.py:127-139, called only under the contract pilot, features.py:342-344). Dropping an Item
  leaves a dict on `place.ground`, not an object (`inv.leave_on_ground`, inventory_actions.py:466-467).

---------------------------------------------------------------------------------------------------------------------------------------

## 3. Making things today

All four are reached from ONE place: an act ruling's `needs` (llm/contracts.py `Need`, 530-536: `kind` feature/person/thing/way, `name`, `what`, `where`, `role`).

How a ruling is reached: interpreter kind `other` -> `on_other` (scenes/world.py:7029-7046) -> `act.act` (engine/act.py:762-796) -> model task `act_ruling` (asked outside the
transaction, budget.yaml:38) with act.SYSTEM (act.py:28-59) -> `decide` (799) -> `validate` (463-493) -> `make_needs` (911) -> `resolve` (1104).
Caps on the ruling (act.yaml:14; contracts.py:2028-2031): at most 2 needs, each with a name (40 chars), what (160), where (80); `most_changes` 8.
The prompt (act.py:39-44) tells the model: a need is what is NOT in TARGETS; "a thing (kind 'thing': a loose rock, a fallen branch)"; a KIT good by its own name ("the game looks in
the pack"); "any other small thing (a stick of charcoal, a scrap of cloth) with where it comes from (from the cold hearth)"; "never treasure, magic items or creatures to fight".

### ruling.make_room (engine/ruling.py:276-313) - called through `act.make_needs` (act.py:1090-1095, which first drops what is already here or carried, `_to_make` 1055-1066, and what an earlier step of the same line failed to get, `denied` 1069-1082)
- feature/way: `features.find` (skips if the part exists); else `named_part` reads a part kind out of the name ("the rear tunnel" -> tunnel) or falls back to a kind the biome grows
  (`kinds_here`, features.py:377-378); calls `features.adopt(ws, here, name, kind, "ruled")`; the model's `what` replaces the default sentence (ruling.py:295-297).
- person: `ruling.appear` (below).
- thing: `ws.add_mark("{name}: {what}")` (the place's marks, last 12, world.py:4221-4226) AND `objects.make(store, here, name, what, "ruled", minute, part=<spot ref>, mark=mark)`
  (ruling.py:304-309). The `where` text is only told to the narrator and the ledger (`ledger.add("made", ..., say="{name} is here: {what}, {where}")`, 310-311); it is NOT saved on the
  object (objects.make has no `where`).
- Returns text lines that become `made` -> "THE WORLD NOW HOLDS (made for this, and real from now on; show it)" in the event (act.py:1226).

### objects.make (objects.py:101-124)
Makes: an Entity kind `object`, state `here`, `place`=here, `owner`="", name = `name_of(name)` ("the " + the name with count/article words stripped, 91-94).
Model writes: `name`, `what`. Engine decides: ref/slug, tags (tags_for), `made_by`="ruled", `touched`, `part`, state here. Not made: weight, value, stats, any Item. Cap: per_place 6 via `trim`.
Mark: the place mark `"{name}: {what}"` (ruling.py:305-306); it is removed when the thing is taken, hidden, destroyed or moved off (`_unmark`, objects.py:142-155, called in take 247, change 292-293).
Under the contract pilot only (`store.contract_pilot`, objects.py:105/115): wrapped in a transaction and given a `physical_item` position (physical_placement.initialize_item) (OFF by default, see 9).

### features.adopt (features.py:413-421) -> `register` (303-336)
Makes: an Entity kind `feature` (lifecycle features: unseen/known/explored/changed/gone, lifecycles.yaml:14-22), state `known`, `data` = kind, what, depth, links to the part the player stands at,
origin ("ruled"), `made` minute, plus what `roll_holds` draws for it (lair/cache/clue/hazard/resource/none by weight with the engine's rng, features.py:275-298: the engine, not the model, decides what a new part holds).
Caps: None when the place has no `room`: 9 parts in all (`most`) and 3 grown per hour (`per_hour`) (features.yaml:91-94; features.py:381-387). Kinds are the data's (`F["kinds"]`, features.yaml:9-19).
Mark: a ledger row `made` "is real now" unless origin is authored/first_visit (features.py:334-335).
Also adopted from the narrator's prose and from the player going to a named part (section 10).

### ruling.appear (ruling.py:316-345)
Makes a real NPC record: the engine draws people (weighted by the place's peoples), name and gender (`names.pick`), traits (`assign_traits`), inner life; id `life._unique_id`;
role from the need's `role` only if it is one of `ws.world.invented_roles()`, else guessed from the words, else "wanderer"; description = the model's `what`. Saved to `npcs`, appended to the place's
residents and present. Cap: `APPEAR_PER_DAY = 2` per place per day (ruling.py:33, 139-140; `_person_needs` 120-141 settles people before anyone is made). A named person who exists, is gone, or is ambiguous makes nobody.

### carried_goods (data/rules/act.yaml:85-90; engine/act.py:915-948)
"must be carried, never conjured" is enforced by string match, not by a model. `_good_of(name)` (act.py:915-926): for each id in `carried_goods` (rope, torch, candles, bandage, lamp_oil),
take the good's own words from goods.yaml (`inv.GOODS[gid].name`, stemmed) and require them to be a subset of the need's name words AND every other word of the name to be in `good_filler` (act.yaml:90:
a, an, the, some, my, your, own, spare, coil, length, bundle, roll, stick, few, pair, piece, bit, of, little, short, long, good, new, old, fresh). "a coil of rope" is rope; "the bell rope" and
"the torch in the wall bracket" are not (an extra word). `kit_held` (929-936): kit goods in pack or worn (`Item.good`), plus `_good_of` of any object here or carried (so a rope-named object lying here counts).
`good_lacking` (939-948): for each `thing` need whose `_good_of` is a kit good not held and with no part of that name here (`features.find`), the act is refused with `told.say("lacks_good")` (act.py:879-883),
BEFORE `make_needs`. `_to_make` (1063) also skips making it if carried. Only these five goods; every other small thing is conjured by `objects.make`. A `person` or `feature` need is never tested.

### ruling.appear / `ruling.ask` side note
`ruling.ask` (ruling.py:221-232, task `ruling`, older SYSTEM at 35-57) is the earlier ruling used on the road; the open act uses `act.SYSTEM`. Both end in `ruling.make_room`.

---------------------------------------------------------------------------------------------------------------------------------------

## 4. The four model tasks

All four are listed in data/rules/budget.yaml:69-71, 100. `plausible_object`, `classify_field`, `discovery` are `required` and NOT in `asked_outside` (budget.yaml:31-41), so they run inside the
transaction (the ratchet list RECORDED, tools/sim/prepared_470_test.py:31 names all three). `loot_name` is optional, `later: dropped`, and IS `asked_outside`.

- plausible_object (scenes/law_actions.py:102-108, 21-30; schema `ObjectVerdict`, contracts.py:499-508). Asks: "does a thing the player went looking for plausibly exist on this holder (a person or the place)?"
  gives plausible, name (2-4 words), description (one sentence), worth (trinket/ordinary/valuable/priceless), locked + behind, is_key. Runs only from `on_steal` when `find_loot` finds no stock, ware or hidden
  record matching (mode "new", law_actions.py:93-100, 119-120 -> `create_object` 259-301). Says no to money, food, drink, weapons, armor (PLAUSIBLE_SYSTEM 24). The engine also requires `story_object(name)`
  (inventory_actions.py:157-161: not a NOT_STORY word, not a good). Makes: a record dict `{"name","description","worth","taken"}` (+ `lock`/`opens`) appended to the place's `hidden` list (or the person's `hidden`)
  (law_actions.py:278-299), not an entity and not an item. On a successful theft roll it becomes a `KeyItem` (kind key, no pack slot) in `character.key_items` (law_actions.py:193-200).
- discovery (scenes/explore_actions.py:105-151; schema `DiscoveryProposal`, contracts.py:2162-2170). Asks: after an `explore` roll succeeds, "invent a small place or a shorter track off this anchor". Makes: a PLACE
  or a TRACK (road) added to the world map (`discovery.make_place`, `make_track`, saved with `save_discoveries`). Never an item or object.
- classify_field (engine/field.py:102-128; schema `FieldAssignments`, contracts.py:173-174). Asks: which "field use" (an out-of-combat function) each non-combat ability has. Called from
  scenes/field_actions.py:274. Makes: nothing in the world; sets `Ability.field_use`/`context`. Not about things.
- loot_name (scenes/combat_scene.py:1892-1920 `ask_name`; schema `LootName` contracts.py:1449-1451: `name`, `description`). Asks: name (2-4 words) and one sentence for a found item whose rarity, base, properties and
  the creature it fell from are ALREADY decided by the engine (`FOUND ON: {source}`). Runs after a fight for a dropped item (call site 1915). Makes: only overwrites `item.name` and `item.description` on an Item the engine
  already minted from tables (loot). Siblings: `legendary_name` (1900), `accessory_name` (1872) the same way. It decides no stat.

---------------------------------------------------------------------------------------------------------------------------------------

## 5. Taking: on_pick_up, on_show, on_give

### on_pick_up (scenes/inventory_actions.py:475-498)
Reader side: the interpreter is told pick_up means "they pick up or take something listed ON THE GROUND HERE" (engine/actions.py:110-111); that list is `ground_here()` (place.ground Items) + `lying_here()` (objects
lying here, 4872 in world.py). 
1. If the step carries `_material_object` (a bound ref from the INVESTIGATION_EVIDENCE readers, off by default): `take_object(..., bound_ref)` and return (476-478).
2. `inv.pick_up(place_state, words)` (inventory.py:425-435): the place's `ground` list, Items only; matches with `inv.find` (246-259: word overlap of the typed words with `"{name} {good} {material} {base name}"`; the best score
   wins, any one shared word counts). Found: removed from ground, `to_pack` (496), narrated "The player picks up ...".
3. Coin word and none found: "There's no coin lying here..." (481-483).
4. `take_object` (398-429): `objects.here(store, place)` (objects in state here/broken, not faded) matched by `objects.find` (objects.py:226-237: 3 points per word shared with the NAME, 1 per word in `what`; needs score 3, so ONE name
   word is enough, a word only in `what` is not). An OBJECT: if its name is a good -> object deleted, Item made (see 2). Else `objects.take`: refused "heavy" (tag) or "full" (4 carried) with narrated lines
   (`failed()` marks the turn, 419-424); else owner set, state `carried`, ledger `carried`, `operation.transfer(..."in")`, "The player picks up X and carries it." An ITEM never comes from an object here except a good.
   (`physical_item` things are refused outside the pilot, 406-409.)
5. A good named, none lying here: told "none here" (486-489, `told.say("none_here")`).
6. Nothing found: NOT a refusal. `wp.SCENERY_PICKUP` (scenes/world_prompts.py:128-131) is narrated: if an ordinary worthless bit of the place "(a stone, a stick, a leaf, a handful of dirt)" would plausibly be here, describe them
   picking it up and "keeping it in hand or letting it fall"; anything of worth "they find nothing like that here". "Either way nothing goes into their pack." (inventory_actions.py:491-494). No `failed()`, no ledger row, no state.

### on_show (inventory_actions.py:275-288)
Looks in: `find_key` (key items by word overlap, 134-141) then `inv.find(self.pack, ...)` (the pack only). Not the ground, not carried objects, not the stash, not equipment. If neither: `self.refuse("You don't have that to show.")` (281).
The same sentence is not produced by anything else I found. With someone present it becomes a talk line "[They show you X.]" (286-288).

### on_give (inventory_actions.py:866-961, giving 1044-1075)
Looks in: pack (`inv.find(pack, ..., unambiguous=True)`, 1052), key items (`find_key`, 927/937), coin by word (934-935). No one here: "There's no one here to give that to." (931). Item not in the pack: "You aren't carrying that." (1054,
or "Kept." when something matches but is ambiguous). Carried objects and ground things are not considered. A key item not meant for this person is turned into a `show` (938-941). The stock phrase for a missing thing in on_drop is
"You aren't carrying that." (464) and in on_discard "You don't have that." (247); `drop_object` is tried for carried objects first (457-462).

---------------------------------------------------------------------------------------------------------------------------------------

## 6. Native rules that create items

- forage (`on_forage`, inventory_actions.py:1131-1185). Needs: the place's `biome`; goods with `grows_in` that biome (data/world/goods.yaml `Good.grows_in`, inventory.py:32). Mints: `inv.make_good(gid, n)` from a roll per herb (1160-1163),
  meat goods for a hunter perk (1165-1168), `items.make_raw(ore)` for a prospector perk (1169-1171: bronze, bog_iron, iron). Everything minted is in goods.yaml or materials.yaml; nothing the data does not list.
  A named plant not growing here is refused in narration (1135-1139).
- harvest (`on_harvest`, scenes/work_actions.py:330-386). Needs: `place.carcasses` (written by fights: services/fight.py:1162,1167, and arc_actions.py:107; fresh for `carcass_hours`, work_actions.py:155-156);
  else "There's nothing here to skin or butcher." (335). Mints per carcass: materials whose `drops_from` lists that creature (`items.make_raw`), goods whose `drops_from` lists it, `loot.found_materials(category, level)` (loot.py:207-219), bone for a perk.
  Only listed things; a creature the player did not kill leaves no carcass.
- craft (`on_craft`, inventory_actions.py:1187-1224; `craft_gear` 1226+). Needs: a recipe `inv.find_recipe(name)` (recipes.yaml: id, makes, ingredients; inventory.py:46-49, 405-410) with the ingredients in the pack, or a gear base
  (`crafting.find_base`) plus a station and materials of one family (1245-1249). Else "You don't know how to make that. You can make: ..." (1194). Mints: `inv.make_good` of the recipe's goods, or `crafting.make_gear` (a gear Item from a base). Nothing outside recipes.yaml/items.yaml.
- search (`on_search`, scenes/world.py:6510-6610). Branches: `search_part` (part_actions.py:867-940) finds what the part the player stands at HOLDS, once: a clue text, a cache (coins only, `purse.move`, 916-927), a resource (`make_good(e.data["good"], 2)`, 928-939) or a lair creature (encounter).
  What a part holds is rolled by the engine at the part's birth (`roll_holds`, features.py:275-298: resource only a good with `grows_in` the biome). The other branches: a plant sought is forage (6525), a person sought (6528), then creature signs/encounters (6530+). Dungeon search is `dungeon_search` (6517-6519; not read).
  Plain search never mints an Item from the model's words.
- the `found` change (changes.yaml:39, lands_on evidence/object): applied for objects as `to = "here"` from hidden (act.py:1333, `{"found": "here", ...}`); `objects.change` (objects.py:275-304) moves a hidden thing to here. Mints nothing; it only reveals an object that already exists
  (state hidden). Nothing in the default game creates a hidden object except a ruling's `hidden_here` change on an existing one.
- Also: `steal` can mint a KeyItem from the model (section 4). That is the only path from a model-named noun to a held record other than object `carried`.

---------------------------------------------------------------------------------------------------------------------------------------

## 7. Pieces of things (a part of a creature, person, object or place)

No general mechanism. What exists:
- Creature parts: only `harvest` from a CARCASS after a fight (section 6): materials/goods listed in the data with `drops_from: <creature id>` (e.g. hide, meat). A live sheep or ram is not harvestable; `on_harvest` needs `place.carcasses`.
  I found no "ram", "sheep" or "fleece" in data/world bestiary.yaml, goods.yaml or materials.yaml (grep); "wool" exists as a material (materials.yaml:358-359, id wool_linen) but is not tied to a creature in what I read.
- Person: no. `steal` takes an item from stock/wares/hidden records or a model-made record (law_actions.py:75-100), never a part of a body.
- Object: an object cannot be split. `objects.displace` (objects.py:320-329) only clears a placement/anchor, it removes nothing; `moved` changes a thing's `part` ref (act.py:1326-1331). The ruling's `broken`/`destroyed` change the whole object.
- Part of a place: `features` are parts of a place with `holds` rolled by the engine (cache coins, resource good, clue, lair, hazard). `search_part` yields exactly those (6). No change takes a piece of a feature. A feature can be changed in state only (lit, dark, blocked, barred, opened, cleared, flooded, collapsed, fouled, marked; features.yaml `becomes`).
- Ash from a hearth, water from a pool, a plank from a fence: only reachable as an improvised act whose ruling names a `thing` need ("a stick of charcoal ... from the cold hearth", act.py:42); that makes an object (3) at the place, not carried; then `pick up` carries it (as an object, subject to `heavy`). Nothing takes the fence's plank out of the fence object.

---------------------------------------------------------------------------------------------------------------------------------------

## 8. What a new Item must have to be valid

- Pydantic: `uid`, `base`, `name` (core/models.py:187-189). Everything else defaults.
- `base` must be a row of data/world/items.yaml: `base_of(item)` is `CATALOG[item.base]` (items.py:182-183); an unknown base raises KeyError wherever the item is summed, priced or listed (e.g. `items.summary` 412, `inv.category` 203).
  There are two "no-stats" bases: `raw_material` and `goods` (slot none, base 0, price 0; data/world/items.yaml:105-106).
- `uid`: `streams.new_id(10)` (streams.py:83-86, 152-153).
- Names/stats: gear is made by `items.make` (items.py:213-225): name from rarity/material/base unless given; engine/loot decides rarity, level, properties; the model only renames via `loot_name` (section 4), never sets numbers.
  A good is `inv.make_good(good_id)` (inventory.py:171-173): `name` from goods.yaml, `good` id. A raw material is `items.make_raw` (items.py:228-231): `"raw {material name}"`.
- An Item with no stats and no value is legal as a type but gets treated oddly: base `goods` with an empty `good`: `items.price` falls to `b.price * ...` = 0 and is floored by `max(1, round(value))` (items.py:376-381) so price 1;
  `items.summary` returns "trade good" for slot none (418-420); `stack_size` is 1 (no good, base not raw_material, inventory.py:176-181); `inv.category` returns "armor" for any base that is not a weapon or neck/ring slot (inventory.py:197-206),
  i.e. a stat-less goods-base item with no good id would be classed as armor. (I read these functions; I did not run anything.) `inv.find` matches by `"{display_name} {good} {material} {base name}"` (inventory.py:252) so a name alone is enough to be found.
- Nothing in the code creates an Item whose name came from the player's or ruling's words, except via an existing good/material/base or a KeyItem (steal).

---------------------------------------------------------------------------------------------------------------------------------------

## 9. Codex's physical work (all OFF in the default game)

Gating facts: `config.PHYSICAL_PLACEMENT` = env `DND_PHYSICAL_PLACEMENT == "1"` (config.py:5); `config.ACTION_CONTRACT_PILOT` = env `DND_ACTION_CONTRACT_PILOT == "1"` (config.py:2); `store.contract_pilot` is true only for a campaign created fresh
with that env set (storage/campaign.py:388-394); `config.INVESTIGATION_EVIDENCE` = env `DND_INVESTIGATION_EVIDENCE == "1"` (config.py:23).
- engine/physical_placement.py (402 lines). Positions a loose object relative to a movable closure or a support (a "writing table", slide/swing/lift motions, pinched/moving/fixed/floor/hand relations); `REGISTRY = "placement_pilot:subjects"` (line 14), an index entity
  holding up to `RULES["max_subjects"]` named fixtures; `enroll_fixture` (116-166) attaches `physical_support`/`physical_item` data to real named features and ONE named object; `execute` (346-402) runs look/inspect/open/close/take/place offers.
  OFF: nothing calls it until `placement_pilot.enroll` (scenes/placement_pilot.py:38-48) runs at the world's opening only when `config.PHYSICAL_PLACEMENT` (scenes/world.py:1154-1156). It creates no new kind of thing: its item and supports are named in
  data/rules/placement_pilot.yaml (a writing table) and, if absent, it makes the Entity rows for them (physical_placement.py:131-134). Moving: it moves only those registered objects (take/place with a relation), via `objects.take`/`drop`. It cannot make a thing the data did not list.
  Also `objects.make` gives every newly made object a `physical_item` when `store.contract_pilot` (objects.py:115-122), so a ruling's made thing would be positioned (pilot only); `features.ensure` makes a seeded storage closure and `station_offcut` makes a workshop offcut from data/rules/physical_placement.yaml (features.py:342-353; objects.py:127-139), both pilot only.
- scenes/placement_play.py (163 lines). The reader for the above: `prepare(ws, words)` (102-135) returns None unless the REGISTRY index entity exists (103-105), so in a default game it is called on every line (scenes/world.py:3472-3475) and always returns None.
  When active: parses "inspect/open/close X", "take X from Y" literally or asks `placement_reading`; `execute` (145-163) calls `physical.execute`. It moves only registered objects; makes nothing.
- scenes/physical_request.py (343 lines; I read 1-130 and the call sites). A reader for a conditional declaration ("check X; if ..., set it so") on an existing visible object with a `what`; model tasks include `canon_check` (124). Gated by `config.INVESTIGATION_EVIDENCE` (scenes/world.py:3576-3581), OFF.
  Its only writer is `objects.configure` (physical_request.py:323; objects.py:183-193) which rewrites the object's public `what` text (one setting changed). It makes nothing and moves nothing.
- scenes/material_declaration.py (398 lines; I read 1-80 and the call sites). Splits a declaration into clauses (private message, action, other) with `Condition`s (held, on_ground, at, accessible, present, broken ...) and routes them; also gated by INVESTIGATION_EVIDENCE for `prepare` (world.py:3583).
  `blocked`/`withhold` are called on every step (world.py:3760-3763) but only act on a step that carries a `_material_guard`. It makes nothing. Its helper `conditional(text)` is used in the default path by engine/act_outcome.py:84, engine/world_improv.py:200 and engine/act_object_scope.py:27 (as a text test).
- `physical.REGISTRY` appears only as `physical_placement.REGISTRY` (and the alias `physical` in placement_play.py:4). I found no other registry.

---------------------------------------------------------------------------------------------------------------------------------------

## 10. How the narrator's inventions become real today

- Parts of a place, by name in prose: after every narrator passage, `adopt_from_passage(shown)` (scenes/part_actions.py:1085-1102, called at scenes/world.py:4688) runs `features.narrated_parts(passage)` (features.py:446-470: "the <modifier> <kind word>" phrases with an article or a proper name, kinds from features.yaml `kinds` such as tunnel, clearing, overlook)
  and `features.adopt(..., "narrated")` each (at most `budget.adopt_per_passage`, only kinds the place grows, only if no part of that name is found, within the 9-part/3-per-hour budget). So "what the narrator names becomes real" holds for PARTS only.
- Parts by the player going to a named part: `part_move(... adopt=True)` (part_actions.py:709-734) -> `features.adopt(..., "player")` (730).
- Creatures not present: engine/phantoms.py (112 lines) makes nothing. `found(task, text, request)` (95-108) reads a narrator passage for a creature of the place's roster that the request did not name, and the gateway sends the passage back once with the reason (llm/gateway.py per the lead; the module docstring 1-12 says so).
  It is a check, never a creator.
- Coin: engine/purse.py `found` (89-97) sends a narrator passage back when it tells coin moving that did not move. A check.
- Taken/given claims: engine/outcome_prose.py (c102; verbs at 9-12, 20) checks a passage's "you take/pocket/pick up X" and "give/drop" claims against this character's failed transfers (`Facts`, 36-60; read at world.py:493, 4648). A check on prose against the record; it creates nothing. (I read lines 1-60.)
- The player's own words: `intent.mark` is added to the place's marks (world.py:3870-3871) unless the act already handled it: text only, no thing.
- Any noun in a passage to an object or an item: not found. Passage nouns that are not parts and not creatures stay prose. The only noun-to-object path is the act ruling's `needs` kind thing (3).

---------------------------------------------------------------------------------------------------------------------------------------

## 11. Where things appear to the reader and to the open ruling: confirmed

- Open ruling targets: `targets.targets_for` (engine/targets.py:66-123). Line 93: `things = [(e, "") for e in objects.within_reach(ws, actor_id)] + [(e, "carried by you") for e in objects.carried(store, actor_id)]`, then each becomes `Target("o<i>", "object", e.ref, "<name> (<what>; <condition>; carried by you)", tags=...)` (94-98). So carried OBJECTS (and objects lying here) are targets o1.. . The module docstring (targets.py:9) says the same: "o1 a thing lying here, or carried". (Under the pilot `within_reach` also filters by physical position, objects.py:214-218.) Pack Items and key items are NOT targets; the pack is given to the ruling as a line in `act.request` ("in the pack ...", pack text: act.py request, ruling.py:151 the same for the older one).
- Reader (scenes/world.py `interpret`, 4808+): lists given to the interpreter: `pack_all = [inv.label(i) for i in self.pack]` (4843, pack Items only), the key item names `k.name for k in self.player.character.key_items` (4873), `ON THE GROUND HERE` = `[inv.label(i) for i in self.ground_here()] + self.lying_here()` (4872; world_prompts.py:105), the item box (4846), wares, recipes, buyers, abilities (4837-4846).
  `ground_here()` is `inv.ground_items(place)`, Items on `place.ground` (inventory_actions.py:88-92). `lying_here()` (world.py:183-188) is `objects.lying_unmarked(...)` (objects.py:158-180): objects lying here whose words are NOT among the place's marks, plus unconscious fallen; so a thing a ruling made (it set a mark equal to its own mark, ruling.py:305, objects.py:173) is NOT listed there while its mark stands; one the player set down is listed.
  Carried OBJECTS are in none of these lists: confirmed by the sources of `pack_all`, `ground_here`, `lying_here` (the last two read only objects in state here/broken at the place: `objects.here`, objects.py:208-211, 164) and by `carried_things()` (world.py:190-193) being used only for the inventory pane and narrator, not `interpret` (callers: 375, 4279, 4313 and the c-pilot readers deed_first.py:95, pack_observation.py:31/93, inference_frame.py:130, off by default).
  The place's marks are in the narrator prompt (world_prompts.py:218) but not in `interpret_request` (79-123).
- Consequence: a carried object can be used in an act ruling but the reader never offers it for `show`/`give`/`use`/`drop` by listing; the reader sees only the player's words. `on_drop` and `on_discard` do find it (inventory_actions.py:457-462, 242-247); `on_show` and `on_give` do not (275-281, 1052-1054).

---------------------------------------------------------------------------------------------------------------------------------------

## Trace of "I pocket a tuft of the ram's fleece" through the default game

Setting: a place where a ram has been narrated. No ram, sheep or fleece in data/world bestiary/goods/materials (grep), so the ram is prose only (I did not verify whether `presence.people_for`, used by targets.py:76, lists wildlife).
Reading (model call, not run; I cannot say which it will pick): the interpreter prompt offers pick_up ("something listed ON THE GROUND HERE", actions.py:110-111), steal ("secretly take something that is not theirs", 168-172), harvest (carcass only, 132-134), forage (herbs, 124-125) and other ("anything else", 186-189). Not listed in the verb lists: "pocket" is no verb of any kind (grep).
Most likely reading: pick_up with item "tuft of the ram's fleece" (the verb is a taking verb and the object is not a person; the ground list shows no fleece), then `other` as second choice, steal third.

Path A (pick_up; the most likely):
1. understand/interpret -> ActionIntent(kind=pick_up, item="tuft of the ram's fleece").
2. run_step -> `on_pick_up` (inventory_actions.py:475). `inv.pick_up(place.ground, ...)` (480): None; not a coin word; `take_object` (484): `objects.find(objects.here(...), words)` finds no object (none exists): False; `inv.is_good("tuft of the ram's fleece")` is "" (no good has "fleece"; "tuft" is not a trifle word; `material` "wool" needs the word "wool"); no good named.
3. FAILS HERE: inventory_actions.py:491-494. The line falls to `SCENERY_PICKUP` narration: "describe them picking it up ... keeping it in hand or letting it fall ... Either way nothing goes into their pack." Nothing is made: no object, no item, no ledger row, no `failed()` mark. The narrator may write the fleece in the hand; the state holds no fleece. Next turn "show it to X" meets `on_show` -> "You don't have that to show." (281).

Path B (other -> act ruling):
1. kind other -> `on_other` (world.py:7029) -> `act.act` (act.py:762): `targets_for` (no fleece target, no ram unless a person record), `ask` -> act_ruling. The model may rule yes/cost with needs [thing "tuft of fleece", what, where "from the ram"], or no, or a `works` only.
2. `validate` (463): the engine drops nothing for a thing need except `good_lacking` (fleece is no kit good, `_good_of` "" -> not refused) and `denied` (an earlier step of this line failed to get it).
3. `make_needs` -> `make_room` -> `objects.make` (ruling.py:303-309): an object "the tuft of fleece" is made at the place, state `here`, tags from its words, plus a mark on the place. THE FLEECE EXISTS AS A THING HERE BUT NOT CARRIED. `resolve` (act.py:1104) tells the narrator "THE WORLD NOW HOLDS ...".
4. FAILS to become held: no change writes `carried` (act.apply 1322-1338; objects.change 278-279 refuses it). The player must say "pick up the tuft" next; then Path A's step 4 (`take_object`, inventory_actions.py:398-429) finds it by name words (`objects.find`, one name word is enough) and `objects.take` carries it (state carried, owner the character; refused only if tagged heavy or 4 things already carried). It is then an OBJECT in hand, not a pack Item: shown in the inventory pane, usable as target o<n> in later rulings, not showable/giveable/usable by the on_show/on_give/on_use handlers. If the ruling is "no" (act.SYSTEM line 43: never creatures; a ram is a creature) nothing is made.
5. The ledger's `where` ("from the ram") is not saved on the object (ruling.py:310-311); the object does not know it is a ram's fleece.

Path C (steal, if the ram has an owner or the reader treats it as a theft):
1. `on_steal` (law_actions.py:110): `find_loot` (75-100) finds no stock/ware/hidden record: mode "new". `create_object` (259-301) asks `plausible_object` (law_actions.py:102-108) for a record named by the model; the engine needs `story_object(name)` (not a good, not a NOT_STORY word).
2. A theft roll (law.attempt, 138) follows; on success `take_loot` (174-203) writes a `KeyItem` (kind key) with the model's name and description to `character.key_items`: a held record, no pack slot, "can't be sold or dropped" (models.py:215), with theft heat/`Theft` event (205-209). This is the only path on which the fleece becomes something the player holds in one step, and it is a story token, not a pack item; it does carry theft consequences and fails when the model says not plausible ("nothing of the kind is here").

Where it fails in each reading: A at inventory_actions.py:491-494 (narrated, never minted). B after `make_room` (the thing exists on the ground; pickup is a second turn, and what is carried is an object, not an Item). C at `plausible_object`/`story_object` or the stealth roll; success yields a KeyItem.

Not read / unverified: `on_sell`, `dungeon_search`, `presence.people_for` (whether wildlife appears as `p<n>` targets), the rest of physical_request.py/material_declaration.py beyond the first 130/80 lines, llm/gateway.py (phantoms call site cited from the lead and from phantoms.py's own docstring), data/rules/physical_placement.yaml and placement_pilot.yaml contents.
