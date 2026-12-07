# S03: things and who holds them (worktree codex/trial-62)

Root of all paths: C:/Users/tstil/.codex/worktrees/meravia-trial-62/dnd_ai. Nothing was run. Marks: READ = I read the
lines; COUNTED = a search count (pattern given); GUESSED = inferred, not read. "prod" = every .py outside tools/sim.
Counts were made with a small read-only Python scanner (regex per line, .py files only, skipping __pycache__, saves,
logs, sim_out). A count of a call pattern that includes the `def` line is said so.

## 0. Reading notes

- Two aliases of the same module are used: `inv` (scenes/inventory_actions.py:12, scenes/shop_actions via import) and
  `inventory` (services/fight.py, scenes/custody_*.py, scenes/compound_turn.py). I counted both.
- `console.ledger(...)` is a UI line (ui/console), not a row of engine/ledger.py. Where I say "no ledger row" I mean no
  `ledger.add(`. The rows have declared kinds (engine/ledger.py:21-46, READ): made, refused, failed, not_done, changed,
  moved, found, closed, hurt, end, tended, took, gained, arrived, happened, carried, left, paid, given, received,
  departed, worked, gathered, ended. `ledger.add(` has 62 prod call sites (COUNTED: `ledger\.add\(`).
- `operation.transfer(actor, flow, name, row)` (engine/operation.py:188-191, READ) only appends a tuple to the open
  operation's `transfers`. Flows used: "in", "out", "left". Its readers: engine/outcome_prose.py:75,101,110,115,148
  (READ by grep lines), which compare prose claims to the tuples. It has 13 prod call sites (COUNTED:
  `operation\.transfer\(`, section 3 lists them all).
- Several features are switched by env vars in config.py (not yaml): see section 6.

## 1. Every store a thing can be in

Columns: store | class.field (file:line) | saved where | id of a thing there.

| store | class.field | saved where | id |
|---|---|---|---|
| Pack | Character.inventory: list[Item] (core/models.py:300) | player row: store.save_player -> self._players.put (storage/campaign.py:767; TablePlayers, storage/playerstable.py not read) | Item.uid, 10 hex digits from streams.new_id(10) (engine/inventory.py:173,223,333); stacks share one uid per stack; a split gets a new uid (inventory.py:333) |
| Worn gear and the two hands | Character.equipment: dict[str, Item] keyed by slot (models.py:299); slots main_hand, off_hand, head, body, hands, feet, neck, ring_1, ring_2 (data/rules/equipment.yaml:7) | same player row | Item.uid |
| Key and quest items | Character.key_items: list[KeyItem] (models.py:301); KeyItem models.py:214-223; Character.item_history: list[str] (302) is a text log | same player row | KeyItem.id = slug of the name (scenes/inventory_actions.py:167); a duplicate is refused by name, not id (165) |
| Item box (stash) | PlayerState.stash: list[Item] (storage/campaign.py:95) | same player row | Item.uid; cap R["stash_slots"]=40 + property.stash_bonus (inventory_actions.py:94) |
| Ground of a place (Items) | PlaceState.ground: list[dict] {"item": Item dump, "minute": n} (campaign.py:72) | places table (campaign.py:240), save_place | the uid inside the dumped item; rows older than ground_days=3 dropped on read/write (inventory.py:413-422, data/rules/inventory.yaml:5) |
| Things lying in a place that are not Items | Entity kind "object", state here/carried/hidden/broken/destroyed/gone (data/rules/lifecycles.yaml:75-; engine/objects.py:1-9) | entities table (campaign.py:229-236) | ref `object:<place>:<slug of name>`, `:2`, `:3` for a repeat (objects.py:98,106-110) |
| Things carried in hand that are no Item | the same Entity, state "carried", owner = character id (objects.py:221-223, 250-255); cap carried_most=4 (data/rules/objects.yaml:19; objects.py:244) | entities table | same ref |
| Fixed things of a place | Entity kind "feature", ref `feature:<place>:<slug>` (engine/features.py docstring, READ); states unseen/known/explored/changed/gone (lifecycles.yaml:14-); "physical_support" in data (physical_placement.py:108-113) | entities table | feature ref |
| Fixed/lying position of an object | Entity.data["physical_item"] {revision, relation floor/pinched/fixed/moving/hand, support, support_incarnation} (physical_placement.py:101-105,270-273); Entity.data["incarnation"] from store.next_object_incarnation() (physical_placement.py:96-99) | inside the object's entity json | support ref + incarnation number |
| Place notes, not things | PlaceState.marks: list[str] (campaign.py:71); locks (77); carcasses (73); bodies (78, "carried" is a label string, services/fight.py:1157 area); board (74); hidden (76) | places table | none (dicts/strings) |
| Hidden story objects | PlaceState.hidden (campaign.py:76) and NPC.hidden (npc/models.py:145): list[dict] {"name","description","worth","taken"}; a theft turns one into a KeyItem (scenes/law_actions.py:192-199) | places / npcs tables | none; `name` slugged into KeyItem.id at law_actions.py:193 |
| A merchant's gear stock | NPC.stock: list (Item dumps), NPC.stock_day (npc/models.py:150-151); laid out by engine/crafting.py:124-139 | inside the npc json; own write paths storage/campaign.py:1181-1217 (refresh_merchant_stock, save_merchant_restock, take_merchant_stock) | Item.uid |
| Named relics for sale | not stored: computed by property_rules.relics_in (scenes/inventory_actions.py:1362); bought list PlayerState.relics_bought (campaign.py:113) | player row | uid "relic_<id>" (shop_actions.py:399-400, law_actions.py:177-178) |
| A trade's listed wares | Role.sells: list[Ware] (world/loader.py:42-48 Ware, Role.sells at 55), static data | data/world (yaml), not saved | Ware.id; kind room/meal/drink/item/material/other; `item` = good id |
| What a person really holds of a good | Entity kind "stock", ref `stock:<npc>:<good>:<thread>`, data {good,count,thread}, links {npc} (engine/situation_parts.py:217-228); states held/sold_out/lost/released (lifecycles.yaml:55-59) | entities table | the ref; wares from it get Ware.id "stock:<good>" (situation_parts.py:195-206) |
| What a person has been given | NPC.possessions: list[Item]; NPC.possession_givers: dict uid -> giver character id; NPC.known_givers: list[str] (npc/models.py:147-149) | npcs table | Item.uid; giver recorded per uid |
| Companion / hire | Companion (core/models.py:226-248): no item or coin field (READ all of it). A hire is a dict in PlayerState.party (campaign.py:114); gifts to it are kept as label strings m["given"], last 10 (inventory_actions.py:806-807) | player row | companion id; the gift has no id |
| Mount | PlayerState.mounts: list[dict] {"id","name","speed","stamina"} (campaign.py:123); PlayerState.mount = id ridden (124) | player row | mount id; no cargo field |
| Coin purse | Character.coins: int, in copper (models.py:298) | player row | none. NPCs have no coin field (COUNTED: `coin` in npc/models.py = 0 hits) |
| Gear on order | PlayerState.commissions: list[dict] {npc, npc_name, item: Item dump, ready} (campaign.py:96; inventory_actions.py:1318) | player row | item uid inside the dump |
| Cart cargo (trial) | Entity kind "support_carrier", data.cargo = list of Item dumps (engine/shared_support.py:169-173) | entities table | cargo lot uids; ref passed in by caller |
| Folio kit (trial) | goods lots added straight to the pack with uid from new_id(16); Entities "folio_kit", "folio_material:<uid>" (engine/folio_seal.py:84-100) | player row + entities | uid (16 hex) |
| Loot in flight | services/fight.py Rewards(found list) (fight.py:1195, READ), not stored until to_pack | nowhere | none until stowed |

Other Entity kinds seen in code that hold no thing: hire, captive, offer, obligation, shared_support, support_bank,
placement_pilot, closure_fixture, ferry, ferry_order (COUNTED by grep of `Entity(ref=..., kind=` and `entities.begin`).

Item field list (core/models.py:185-206, READ): uid, base, name, rarity, item_level, source, material, gem, properties,
description, title, legendary_effect, trait, relic, enchantments, good, origin, quantity, reforged, spell.
Catalog: 80 bases (data/world/items.yaml), 30 goods (data/world/goods.yaml), materials and gems in materials.yaml
(COUNTED with a read-only yaml load: goods kinds trade 10, book 6, consumable 5, herb 4, food 4, codex 1).

Capacity facts (READ): pack = R["pack_slots"] 20 + mechanics light_pack and pack_beast
(scenes/passive_hooks.py:186-189);
a stack holds GOODS[g].stack (default 10) or RAW_STACK 10 (inventory.py:19,176-181); gear stacks 1.

## 2. Finders: from a name or words to a thing

### 2.1 The finders

| function | what it compares | prod call sites (COUNTED) |
|---|---|---|
| engine/inventory.py:246 find(bag, name, unambiguous=False) | words = name lowercased, "-" to space, dropping the, my, a, an, some, of; each word `.rstrip("s")` (strips ALL trailing s); score = number of words that are SUBSTRINGS of "display_name good material base_name" per item; highest wins, first on ties; `unambiguous` returns None on a tie unless interchangeable_lots (c169) | `\binv\.find\(` 23 in 5 files; `\binventory\.find\(` 4 in 4 files; total 27 |
| engine/inventory.py:268 take(bag, name, count) | find() then take_item() | `\binv\.take\(` 8 in 3 files; `\binventory\.take\(` 1 (services/fight.py) |
| engine/inventory.py:347 take_item(bag, first, count, exact) | by an item already found (uid) | 5 prod sites: folio_seal.py:259, shared_support.py:328, inventory_actions.py:316, shop_actions.py:518, spell_actions.py:119 |
| engine/inventory.py:62 good_named(name) | same word rule as find(), over every good's "name id  base" | 0 prod call sites: the only prod hit is the def (COUNTED `good_named\(`); 2 in tools/sim |
| engine/inventory.py:119 is_good(name) | stemmed words (_plain_words); the thing IS a good when it holds a word of the good's name and ends in that good's head word or in a good_forms word (data/rules/inventory.yaml:70); a trifle word before "of" refuses (yaml:73); then raw materials by whole name | 8 hits incl. def: inventory.py 1(def), quests.py:508, situation_parts.py x2, contract_physical.py:61, inventory_actions.py x3 (story_object 161, take_object 410, on_pick_up 486) |
| engine/inventory.py:404 find_recipe(name) | `name.lower().replace(" ","_").rstrip("s")` and substring both ways against recipe id and made goods' names | 2 hits incl. def (inventory_actions.py:1188) |
| engine/inventory.py:425 pick_up(state, name, now) | find() over the place's ground list | 3 hits incl. def and `on_pick_up`; one real call inventory_actions.py:480 |
| engine/inventory.py:161 ware_words(ware) | stemmed words of the ware's id, its good's name and its own name less measure words (FORMS), words > 2 letters | 5 hits incl. def: shop_actions.py:84, inventory_actions.py, law_actions.py, plan_repairs.py |
| engine/inventory.py:107 asked_head / :99 asked_part | the last stemmed word of what is asked, cut at for/with/to/until/... ("rope to climb with" -> rope) | asked_head 5 hits incl. def (audit_actions x2, shop_actions x2) |
| engine/inventory.py:90 _head | last stemmed word, or the one before "of" | used inside inventory.py and shop_actions.py:85-86 (calls a private name from another module) |
| engine/inventory.py:76 _stem | plural to singular: -ves -> -f, -ches/-shes/-sses/-xes drop "es", other plain -s dropped (not -ss, len > 3) | 6 hits incl. def and `from engine.inventory import _stem` in engine/act.py:919 |
| scenes/inventory_actions.py:134 find_key(name) | words as find() (no "-" split, no "some"), each `.rstrip("s")`, substring in KeyItem.name; most hits wins | `\.find_key\(` 5 calls (147, 240, 277, 927, 937) |
| scenes/inventory_actions.py:431 carried_named(words) | objects.find over carried objects, then requires objects._words(words) subset of the object's name words | 4 uses (242, 244, 457, 442) |
| engine/equipment.py:83 find(c, query, where) | digit = 1-based pack position; else the WHOLE query as a substring of item.name, or equal to item.base id; first match; no stemming | `\bequipment\.find\(` 4 calls: inventory_actions.py:1421, world.py:3033, 3035, 3051 |
| engine/objects.py:226 find(things, phrase) | objects._words sets; score 3 per phrase word in the name, 1 per word only in `what`; needs score >= 3 (so one name word is enough) | `\bobjects\.find\(` 4 prod: act.py:1061, inventory_actions.py:403, 434, 442 |
| engine/objects.py:60 same_thing(a, b, head=True) | every word of the shorter name (after dropping "X's") is in the longer; and (head) _head equal | 31 hits in 12 files incl. def (act, act_object_scope, improv_material, markers, objects, outcome_prose, owned_act, world_improv, material_declaration, object_inspection, party_actions, physical_request) |
| engine/objects.py:69 needs_failed_item(tried, needed) | same_thing, or tried is "<vessel> of <contents>" and needed is the vessel | outcome_prose.py:110,115; act.py:1077 |
| engine/objects.py:82 tags_for(name, what) | _words of name + what intersect the tag word lists | objects.py:113 (make), markers.py:179, physical_placement.py:76 |
| engine/markers.py:153 matching(ws, actor, name) | same_thing over objects.here + objects.carried | markers.prepare (markers.py:164) |
| scenes/object_inspection.py:78-122 _addressed, _shared_subject, _noun_answer | objects._words subset; same_thing per word; or the typed words as a subset of the name's words | local to object_inspection |
| engine/act.py:915 _good_of(name) | inv._stem words; the thing is a kit good (act.yaml carried_goods) only when the good's words are in it and every other word is in good_filler | kit_held (act.py:929), good_lacking (939) |
| engine/owned_act.py:27 _answers | same_thing and objects._words(asked) subset of name's | owned_act.check |
| engine/quests.py:451 wants(q, item) | by good id or raw material id, no words | quests.held (458), inventory_actions.py:1014 |
| scenes/shop_actions.py:75 ware_asked(wares, wanted) | in order: id equal; asked_part as a whole-word regex inside the ware's asked_part(name); or the asked head is in ware_words and equals _head/asked_head of the ware name, id or good | `\.ware_asked\(` 3 calls: audit_actions.py:57, shop_actions.py:110, world.py:2585 |
| scenes/shop_actions.py:113 held(offers) (local) | inv.find over the gear stock offered | seller_of |
| engine/typed_trade.py:84 item_names(key, name) and :124 _names_lot | whole label equal (casefold, article dropped); with a count > 1 also equal to quests.plural(label) | typed_market.catalog (typed_market.py:35-46) and typed_trade |
| engine/mounts.py:38 find(candidates, words) | regex `\b<key>s?\b` for id words and name words (minus a skip list) | mount_actions (not counted) |
| engine/crafting.py:97 pick_material(bag, family, text, need) | material's name as substring of the text, else most held | inventory_actions.py:1246, 1295 |
| engine/crafting.py:27 find_base(text, families) | not read in detail | inventory_actions.py:1189, 1229, 1288 |
| scenes/field_actions.py:1060 pick_gear(text, pool, ability) | words minus STOP; hit when word or word.rstrip("s") is one of the item's name words | reforge/salvage path |
| scenes/custody_return.py:294 and scenes/custody_give.py:123 | inventory.find(..., unambiguous=True) over a person's possessions / the pack | one each |
| engine/situation_parts.py:189 held(store, npc_id, good) | entity links npc and data good equal | wares(), held_wares(), shop_actions.py:200 |

Lookups by uid or ref (not by words) exist as well: `next((i for i in pack if i.uid == uid))` in settle_sale
(shop_actions.py:449), purchase_writes.py:229-235, custody_return.py:230, give_goods via move_lots(uid). Not counted.

### 2.2 Normalisers of words (stems, plurals, heads) outside the finders

| helper | rule | used by |
|---|---|---|
| inventory._stem (inventory.py:76) | -ves -> -f; -ches/-shes/-sses/-xes -> drop 2; -s dropped if not -ss and len > 3 | is_good, ware_words, asked_head, FORMS/TRIFLES, act._good_of |
| `w.rstrip("s")` inline | strips every trailing "s", any length | 11 prod lines (COUNTED `rstrip\(.s.\)`): inventory.py:65,248,405,408; locks.py:15; objects.py:29,85; field_actions.py:1065; inventory_actions.py:135; law_actions.py:35; plan_repairs.py:467 |
| objects._words (objects.py:28) | drops _STOP words; rstrip("s") only when len > 3 | objects.find, same_thing, tags_for, owned_act, object_inspection |
| objects._head (objects.py:37) | last word before a join word (name_joins), skipping a measure (name_measures), through objects._words | same_thing |
| locks.words (locks.py:13) | rstrip("s"), words > 2 letters, own stop list | locks |
| law_actions._words (law_actions.py:34) | rstrip("s"), words > 2 letters, own stop list | steal loot match |
| situation_parts._words (situation_parts.py:1534) | drops a final s when len > 3 and not "ss"; words of 2+ letters | clue telling |
| relevance.stem (relevance.py:15) | strips ing, ed, es, s in that order when 4+ letters remain | retrieval, not things |
| quests.plural (quests.py:134) | f -> ves, fe -> ves, consonant+y -> ies, s/sh/ch/x -> es, else s | typed_trade._plural (107), inventory_actions.counted (206) |
| situations._head (situations.py:84), situation_parts.clue_head (1545) | head word of a person label / a clue label | situations |
| plan_repairs.plain (plan_repairs.py:467) | non-letters to "_", then rstrip("s") | buy_what_was_named |
| worn._stem (worn.py:37) | seed-word suffix stripping for the prose watch | not about things |
Other `_words`/`words` helpers exist in engine/brief.py:26, candidates.py:39, discovery.py:102, exits.py:87,
intent_audit.py:216, interpreter_context.py:229, clock.py:261, registered_opening.py:42, prompt.py:82: NOT READ, so I
do not say whether they touch things.

### 2.3 "torches", "knives", "rope ladder" versus "rope", worked by hand from the code

Data used (READ): goods.yaml:39 torch (name "torch"), :74 rope (name "rope", mass), :75 candles (name "candles");
there is no knife good and no knife base (items.yaml has dagger at :19; COUNTED: grep knif|knive in goods.yaml,
items.yaml, materials.yaml = 0). objects.yaml:7-16 tag word lists include torch, rope, ladder, knife. act.yaml:87
carried_goods = rope, torch, candles, bandage, lamp_oil. The goods base item "goods" has name "goods" (items.yaml:106).

| helper | "torches" | "knives" | "rope ladder" vs "rope" |
|---|---|---|---|
| inventory._stem | "torch" (ends -ches) | "knif" (ends -ves: "kni"+"f"); "knife" stays "knife", so the two never meet | "ladder" stays; "rope" stays; two different words |
| inventory.find (rstrip s, substring) | word "torche"; the torch item's text is "torch torch  goods": "torche" is not in it, score 0, None. "torch" matches | word "knive"; would not be inside "knife" either | words "rope","ladder"; the rope item scores 1 on "rope", so find("rope ladder") RETURNS the rope. find("rope") also returns it |
| inventory.good_named | same rule as find: "torches" scores 0 on torch | none | "rope ladder" gives rope (score 1) |
| inventory.is_good | words ["torch"], head "torch" equals the good's head: returns "torch" | words ["knif"]: no good, no material: "" | head "ladder" is neither rope's head nor a FORMS word: "" (not a good). "rope": "rope" |
| inventory.asked_head | "torch" | "knif" | "ladder" versus "rope" |
| objects._words | {"torche"} (rstrip s, len > 3) | {"knive"}; "knife" gives {"knife"} | {"rope","ladder"} versus {"rope"} |
| objects.same_thing(a, b) | ("torches","torch") False: {"torche"} is not inside {"torch"} | ("knives","knife") False | head=True: _head "ladder" vs "rope" so False; head=False: True (subset) |
| objects.find over things | "torches" does not find "the torch": score 0 | same | find("rope") over a "rope ladder" thing: score 3, so it RETURNS the ladder; find("rope ladder") over a "rope" thing: score 3, returns the rope |
| inventory_actions.carried_named | needs find() hit first | same | ("rope" asked, ladder carried): subset test passes, so it returns the ladder; ("rope ladder" asked, rope carried): subset test fails, None. The docstring at inventory_actions.py:432 says the reverse for "the rope" |
| objects.tags_for | no tags (word "torche" is not "torch") | no tags (the sharp list has "knife") | {flammable, climbable} for "rope ladder"; same for "rope" |
| act._good_of | "torch" (stemmed) | "" | "rope ladder": "ladder" is not in good_filler, so ""; "rope" gives "rope" |
| equipment.find (whole query as substring of the name) | n/a (no gear) ; a gear plural such as "daggers" is not inside "dagger" | n/a | n/a |
| find_key | "torche" not in a key name | same | same shape as find() on the key names |
| typed_trade._names_lot | with count > 1, equal to quests.plural(label): plural("torch") = "torches" matches the label "torch" | plural("knife") = "knives" (its own plural rule) | whole-label equality only: "rope" never equals "rope ladder" |
| shop_actions.ware_asked | stemmed via asked_head: "torch" | "knif" | "a rope ladder" is not the ware "rope": the head rule requires "ladder" to be rope's head (its comment at :77 says so) |
| situation_parts._words | {"torche"} | {"knive"} | two words versus one |
| locks.words / law_actions._words | "torche" | "knive" | two words versus one |

What the table shows (READ and hand-worked): the same plural is handled by at least four different rules.
quests.plural("knife") makes "knives", but inventory._stem("knives") gives "knif", not "knife", so the two do not
round-trip. Finders that use `rstrip("s")` (inventory.find, find_key, objects._words, locks.words, law_actions._words)
never reduce "-es" plurals. This is derived from the code by hand; nothing was run.

## 3. Moves, creations and destructions

Legend. L = ledger.add row kind. T = operation.transfer flow. "none" = I read the function and found no such call.

| where (path:line) | from -> to | L | T |
|---|---|---|---|
| scenes/inventory_actions.py:61-86 to_pack | outside -> pack (inv.add 67); overflow -> ground (leave_on_ground 80) | gained (75) for the kept part; left (83) for overflow | in (77); left (85) |
| inventory_actions.py:451-473 on_drop | pack -> ground (inv.take 460, leave_on_ground 467); salvage hook may add material to pack (469) | none | out (468) |
| inventory_actions.py:475-498 on_pick_up | ground -> pack (inv.pick_up 480, to_pack 496) | via to_pack | via to_pack |
| inventory_actions.py:398-429 take_object | object entity -> pack as a good (objects.change gone 412, to_pack 413) or -> hand (objects.take 417) | carried (426) in the hand case | in (427) in the hand case |
| inventory_actions.py:437-449 drop_object | hand -> place (objects.drop 445) | left (447) | out (446) |
| inventory_actions.py:1085-1100 on_store | pack -> stash (inv.take 1091, inv.add 1095); overflow back to pack with capacity +1 (1097) | none | none |
| inventory_actions.py:1102-1116 on_retrieve | stash -> pack (inv.take 1110, to_pack 1114) | via to_pack | via to_pack |
| inventory_actions.py:1044-1083 give_goods | pack -> NPC.possessions (move_lots 1061), possession_givers (1066) | given (1078) only when the step is compound; else none | out (1074) |
| inventory_actions.py:766-817 give_to_hire | pack -> destroyed: used on the hire (hp_frac 802) or kept as a label string (806); coin via purse.move (781) | given (816) | out (814) for a thing; coin row comes from purse.move |
| inventory_actions.py:942-959 (inside on_give) | key item -> destroyed on delivery (key_items.remove 944), item_history (948) | none | out (945) |
| inventory_actions.py:252-273 on_answer_discard | key item -> destroyed (267) | none | none |
| inventory_actions.py:171-180 receive_key_item | creates a KeyItem in key_items (176) | none | none |
| guild_actions.py:427, 501, 840; orenna_actions.py:143 | create a KeyItem (key_items.append) | none seen | none seen |
| law_actions.py:190-200 take_loot | hidden record -> KeyItem (196); stock -> pack via to_pack (184, 191) | via to_pack | in (200) for the key |
| scenes/custody_return.py:329-375 execute | NPC.possessions -> pack (move_lots 337), possession_givers popped (344) | gained (350) | none (COUNTED: not among the 13 call sites) |
| scenes/guild_actions.py:700-740 | pack -> destroyed on a contract hand-in (move_lots to [] 716; remove_goods 720; crafting.use_material 723) | given (733) for a bound delivery | none |
| scenes/shop_actions.py:231-377 buy_ware, fulfill_ware | seller (trade list, or stock entity via situation_parts.take_stock 360) -> pack (to_pack 354, 361); coin out (purse.move 308) | via to_pack; coin row paid | via to_pack |
| shop_actions.py:379-434 buy_stock_item | NPC.stock (store.take_merchant_stock 402) or relic (relics_bought 400) -> pack (to_pack 412); coin out (414) | via to_pack; paid | via to_pack |
| engine/purchase_writes.py:180-262 Purchase (only with verify_purchase_authority) | precomputes the pack, ground, shelf and stock writes (inventory.add on a copy 213, leave_on_ground 224) and later verifies them (verify 314) | checks rows | checks transfers (see verify_without_transfer 404) |
| shop_actions.py:441-545 settle_sale, finish_sale | pack -> destroyed (take_item 518 or pack.remove 511); the buyer gets nothing stored; coin in (purse.move 538) | received (via purse) | out (528) |
| engine/purse.py:130-167 move | the one way coin moves: Character.coins += amount (166) | per purse.yaml whys: paid, received or given (purse.yaml:42-58) | none |
| scenes/inventory_actions.py:292-333 on_use | pack -> destroyed (inv.take 316 or take_item); frugal perk re-adds one by to_pack (325) | via to_pack only | none for the use |
| services/fight.py:888-904 use_item | pack -> destroyed (inventory.take 904) in a fight | none | none |
| scenes/spell_actions.py:119 | pack -> destroyed (a spell book read) | none | none |
| scenes/field_actions.py:562 ensure_light | pack -> destroyed (inv.take "torch") | none | none |
| inventory_actions.py:1131-1185 on_forage | creates goods and raw materials into the pack (to_pack 1177, 1180) | via to_pack | via to_pack |
| inventory_actions.py:1187-1224 on_craft | pack -> destroyed (remove_goods 1207); creates goods (to_pack 1214) | via to_pack | via to_pack |
| inventory_actions.py:1226-1282 craft_gear | pack -> destroyed (use_material 1261); creates gear (to_pack 1274); fee purse.move (1258) | gained | in |
| inventory_actions.py:1284-1340 on_commission, collect_commissions | pack -> destroyed (use_material 1315); creates item into commissions (1318); later -> pack (to_pack 1337); coin out (1312) | via to_pack at collection | via to_pack |
| engine/equipment.py:57-80 equip, unequip | pack <-> Character.equipment (69-70, 78-79) | none | none |
| engine/inventory.py:413-422 ground_items, leave_on_ground | ground rows past ground_days dropped (416); item added (422) | none | none |
| engine/pulse.py:896 | creates a drop onto a place's ground (the world's "loot" event) | none | none |
| scenes/road_actions.py:641 stop_waits | creates a find on the ground | found (644) | none |
| scenes/road_actions.py:883-897 loot_camp | creates coin (purse 888) and an item straight into the pack (inv.add 891, bypassing to_pack) | gained or left (895) | none |
| scenes/combat_scene.py:1636 | fight finds -> pack (to_pack); coin via services/fight.py:1191 purse.move "loot" | via to_pack | via to_pack |
| other to_pack call sites (30 prod, 14 files; COUNTED `to_pack\(`) | engine/events.py:797; combat_scene.py:1636; dungeon_actions.py:183; field_actions.py:872,1183; guild_actions.py:762; inventory_actions.py (10); law_actions.py:184,191; mentor_actions.py:705,722,727; part_actions.py:933; passive_hooks.py:290,316; property_actions.py:175; shop_actions.py:354,361,412; work_actions.py:371 | each gets gained/left and in/left | each |
| engine/objects.py:101-124 make | creates an object entity (entities.begin 112); trims the place (123) | none here; ruling.py:311 writes "made" | none |
| objects.py:240-256 take / 259-272 drop | entity here <-> carried (entities.move 255, 269) | callers write them | callers |
| objects.py:275-304 change | entity state change; gone or destroyed deletes the row (store.delete_entity 301) | none here | none here |
| objects.py:307-317 trim | oldest unowned unauthored things at a place removed (change gone 316) | none | none |
| engine/physical_placement.py:346-402 execute (take 377-384, place 385-401) | object here <-> hand <-> a support | carried (383), left (401) | in (384), out (392) |
| engine/deed_marks.py:170-182 | consumes a carried material object (objects.change gone 178) | not read | out (180) |
| engine/shared_support.py:150-185 enroll cart; :320-335 reinforce | pack lots -> cart entity cargo (move_lots 168); work material -> destroyed (take_item 328) | none seen | none |
| engine/folio_seal.py:84-100, 245-262 | creates two goods lots in the pack; later destroys by take_item (259) | none seen | none |
| engine/situation_parts.py:217-247 give_stock, take_stock | creates / reduces a stock entity (count), ends it sold_out or lost | none | none |
| scenes/work_barter.py:388-420 take | pays a ware for work: fulfill_ware (shop_actions.py:342) | via to_pack | via to_pack |
| engine/mounts.py:74-76; engine/events.py:832; scenes/field_actions.py:1255 | creates a mount entry in PlayerState.mounts; the first also moves coin (purse.move 74) | via purse | none |
| engine/death.py:16 | coin out on death (purse.move "loss") | paid | none |
| character/kit.py:119, 128, 136 | the starting purse, gear and spare pack item written straight into the character | none | none |
| scenes/passive_hooks.py:285-291 salvage | destroys nothing, adds one raw material by to_pack on a sale or drop | via to_pack | via to_pack |

Coin: `purse.move(` has 40 prod call sites in 21 files (COUNTED `purse\.move\(`). The only other writes to
`.coins` in prod are purse.py:166 and character/kit.py:119 (COUNTED `\.coins *[-+]?= `, 2 prod lines). Rewards are
purse.move with whys reward, find, loot, tips, wage, theft, sale, wager (purse.yaml:42-58).

## 4. Direct name lookups in the pack, by handler (COUNTED, listed in full)

Pattern: `\b(inv|inventory)\.(find|take)\(`, `equipment.find(`, `objects.find(`, `.find_key(`, `carried_named(`,
`.ware_asked(`, found with a line scanner that records the enclosing def. Handler = enclosing def.

inv.find / inventory.find (27 call sites):
- refuse_key (inventory_actions.py:145); on_discard (242, 244); on_show (279); on_use (297); tithe_box (743);
  give_to_hire (772); on_give (908, 934, 937); contract_asks (991, 998); contract_wanting (1009); give_goods
  (1052, 1054); on_retrieve (1103, 1104); on_sell (1419): 18 in inventory_actions.py.
- scenes/plan_repairs.py:357 opens_with; scenes/shop_actions.py:114 (held in seller_of) and 449 (settle_sale);
  scenes/work_actions.py:183 names_part (over the ground list); scenes/world.py:2588 thing_named.
- inventory.find: scenes/compound_turn.py:118 condition; scenes/custody_give.py:123 prepare;
  scenes/custody_return.py:294 prepare; services/fight.py:888 item_for.

inv.take / inventory.take (9 call sites): inventory_actions.py:316 on_use (else branch), 460 on_drop, 791
give_to_hire, 974 tend_fallen, 1091 on_store, 1110 on_retrieve (stash); scenes/field_actions.py:562 ensure_light;
scenes/spell_actions.py:119 read_spell_book (else branch); services/fight.py:904 use_item.

equipment.find (4): inventory_actions.py:1421 on_sell; scenes/world.py:3033 and 3035 equip_command; 3051
unequip_command.

objects.find (4): engine/act.py:1061 _to_make; inventory_actions.py:403 take_object, 434 carried_named, 442
drop_object.

find_key (5): inventory_actions.py:147 refuse_key, 240 on_discard, 277 on_show, 927 on_give, 937 on_give.

carried_named (4 uses): inventory_actions.py:242, 244 (on_discard), 457 (on_drop), 442 (drop_object).

ware_asked (3): scenes/audit_actions.py:57 audit_purchase_listing; scenes/shop_actions.py:110 seller_of;
scenes/world.py:2585 thing_named.

Not looked up by words: take_item by object (5 sites, section 2.1), move_lots by uid (7 prod hits incl. def).
Handlers that look up in more than one store with different finders: on_discard (find_key, inv.find, carried_named,
drop_object); on_drop (find_key via refuse_key, carried_named, inv.take, objects.find via drop_object); on_pick_up
(inv.pick_up, objects.find via take_object, is_good); on_sell (inv.find, equipment.find); equip_command
(equipment.find x2 plus a base/slot comparison inline).

## 5. Tags and properties a thing can carry, and who reads them

### 5.1 Object tags (data/rules/objects.yaml:7-16; set once by objects.make at objects.py:113 from name + what)

| tag | words | readers (READ unless said) |
|---|---|---|
| heavy | 42 words (boulder, table, door, well...) | objects.take 242 (refuses "heavy"); markers.py:177, 179; physical_placement.py:76, 102, 155; contract_physical.py:61; data check objects.py:360 requires it |
| cover | crate, barrel, cart, table... | engine/battlefield_builder.py:129 |
| climbable | rope, ladder, vine, chain, net, trellis | engine/world_improv.py:239 |
| container | barrel, crate, chest, sack, bag, box, jar, bucket, basket, pot, urn | objects.py:77 (needs_failed_item), outcome_prose.py:28, scenes/seller_product.py:34 |
| flammable, sharp, light_source | word lists | COUNTED: the quoted names occur 0 times in engine/scenes/services/llm. They reach only Target.tags (engine/targets.py:98) and the truthiness test at engine/act.py:492 (`t.kind == "object" and t.tags`) |

Other per-object data keys (READ in objects.py): what, tags, made_by (ruled, workshop, authored, approaches), part
(spot), touched, how, mark, condition (only when config.LODGING_AGREEMENTS), configured, incarnation, placement,
physical_item. Caps: per_place 6, carried_most 4, fade_days 30 (objects.yaml:18-20); "authored" objects never fade
(objects.py:204, 311).

### 5.2 Item base fields (engine/items.py:30-65, data/world/items.yaml, 80 bases)

| field | reader |
|---|---|
| slot | equipment._target_slot (equipment.py:18), check (44, 49); inventory.category (206); jewelry test neck/ring |
| hands | equipment.two_handed_equipped (25), equip (67) |
| requires | equipment.check (46); COUNTED `requires` read in 3 prod files |
| weight | items.weight; equipment.armor_weights (28-39); 2 prod hits |
| tags | "focus" items.py:55 (is_offhand_focus) and loot.py:136; "shield" engine/sets.py:26; "unarmed" mentor.py:253; "light" is named in engine/equipment.py:13 as OFF_HAND_WEAPON_TAG: COUNTED 1 prod hit, the definition itself, no reader and no test |
| min_level | 8 prod hits in 7 files (COUNTED `\.min_level`), e.g. crafting.lay_out_stock (crafting.py:127-132) |
| family | items.choose_material (196-205); crafting bases; stock rule families |
| damage / reach / attribute / base / ward | is_weapon (49), loot.gear_kind, combat (not traced) |
| price | items.price (367); sell_total via inventory.unit_value (193) |

### 5.3 Item instance fields (core/models.py:185-206) and good fields (engine/inventory.py:22-36)

COUNTED prod hits (pattern, hits/files): `\.legendary_effect` 20/11; `\.enchantments` 16/6; `\.relic\b` 21/8;
`\.trait\b`
13/9; `\.properties\b` 13/7; `\.gem\b` 7/3; `\.reforged` 3/2 (forge.py, field_actions.py); `item.spell|.spell[` 7/4;
`\.good\b` 104/28 (includes non-Item objects with a `good` field, so an upper bound); `\.origin\b` 28/11 (upper
bound). `source == "your own work"` is set at inventory_actions.py:1269 and read at passive_hooks.py:294.
Item.material: same_stack (inventory.py:185), category (203), items.material_of (186; 14 prod hits in 6 files).

Good.kind readers (READ): "book" inventory_actions.py:301; "codex" 304; "herb"/"trade" 307 (carried, never used); "food"
109, 122, 1166. Good.restores consume (110); Good.feeds (117); Good.cures services/fight.py:926 and combat_scene.py:499;
Good.combat inventory.fight_healer (265); Good.stack stack_size (176); Good.mass inventory_actions.py:206,
shop_actions.py:223, typed_market.py:243; Good.grows_in quests.py:346, features.py:296, inventory_actions.py:1133;
Good.drops_from loot.py:230-251, work_actions.py:162, 354, 357; Good.rank spells. Data holds kinds trade (10) and
codex (1) although the comment at inventory.py:25 lists herb | food | consumable | book.

## 6. Settings in data/rules/*.yaml that switch a path about things or trades

Shipped values read from the files (READ). Counts of reads are COUNTED prod lines (includes data_check lines).

| key | file:line | shipped | code gated | roughly reachable only when on |
|---|---|---|---|---|
| bind_typed_trades | data/rules/inventory.yaml:12 | false | 31 prod lines in 12 files: scenes/world.py:916, 1485, 2700, 3677, 3785, 6254, 6778; shop_actions.py:244, 288, 320, 324, 387, 427, 678, 685; inventory_actions.py:625, 884, 1027, 1435; compound_turn.py:307; custody_give.py:127; mount_actions.py:117; work_actions.py:260; spoken_commitment.py:102; audit_actions.py:184; recording.py:251 | typed_market.py (998 lines) and typed_trade.py (341) are entered from world.py:3785-3794 and 6254-6256 behind this switch; scenes/work_barter.py (470) from world.py:3790. Lines of those modules: about 1800 (GUESSED that none is reached otherwise; typed_market.catalog is also called from shop_actions.py:594 under verify_purchase_authority) |
| bind_shop_clicks | inventory.yaml:13 | false | 10 prod lines in 5 files: shop_actions.py:607, 654, 742; world.py:1485; recording.py:255-256 | the window-only Buy/Sell selection path in shop_actions.py:621-740 (about 120 lines, GUESSED boundaries) |
| verify_purchase_authority | inventory.yaml:14 | false | 52 prod lines in 11 files: shop_actions.py:274, 297, 396, 591, 607, 654, 742; world.py:1485, 1589, 1742, 2174-2232, 3346-3411, 3560, 3688, 5781, 5864, 6259; compound_turn.py:165; custody_return.py:239; recording.py:253-254 | engine/purchase_writes.py (469), scenes/purchase_declaration.py (780), purchase_terms.py (265), purchase_proposal.py (122), purchase_reference.py (79), checkout_choice.py (67), checkout_tender.py (56), counter_occurrence.py (97), inference_frame.py (142): about 2000 lines, GUESSED reachable only through these gates (not traced); trade_narration.py (400) is used by both the flagged and the unflagged branches |
| marker_relations | data/rules/objects.yaml:21 | false | engine/markers.py:8 enabled(), read at markers.py:34, 64, 72, 83, 238 and engine/objects.py:175 | markers.py (267 lines) is almost all behind it; plus act.py:808-812, 900, 1176-1181 |
| condition_needs | data/rules/road.yaml:10 | false | engine/road_rescue.py:10 | road_rescue.py (185 lines) path attaching a need to its holder (not read further) |
| condition_default_check | road.yaml:11 | true | scenes/road_actions.py:672 | one branch |
| verify of aid coin | (no key) | n/a | engine/road_aid_writes.py:203 verify compares Character.coins before and after a road aid (lines 112-119, 232-241) | always when called from engine/act.py:895, 1000 (not traced further) |

Switches that are env vars in config.py, not yaml (READ, all default off): ACTION_CONTRACT_PILOT (sets
store.contract_pilot at storage/campaign.py:388-394; 22 prod lines read `contract_pilot`: objects.py:105,115,262;
features.py; contract_physical.py:48; contract_ruling.py; pastime_actions.py:86), PHYSICAL_PLACEMENT (world.py:1154),
SHARED_CONSEQUENCES (shared_support.py:104; shared_road.py:18; world.py:1148; campaign.py:705,769),
LODGING_AGREEMENTS (41
prod lines in 16 files; condition on objects: objects.py:173,200,248,270,283,297,302), PACK_OBSERVATION (world.py:3536,
3693), OWNED_ACT_AUTHORITY / OWNED_ACT_SEMANTIC (act.py:838-852), DEED_FIRST_TRIAL / PREPARED_OFFER_TRIAL via
config.deed_rules_enabled() (31 prod lines in 8 files; inventory_actions.py:880, 989; guild_actions.py:689; world.py
2282, 2298, 5439, 5681).

## 7. Tests in tools/sim that pin these

The directory has 971 files; 406 mention one of: inventory, objects, purse, typed_trade, typed_market, purchase_writes,
physical_placement, markers, custody, possessions, equipment, stash, key_item, ground, take_merchant_stock,
leave_on_ground, make_good, same_thing (COUNTED by grep -l). The ones below were chosen by their opening docstring.

- objects_592_test: things as saved entities, carry, tags, fade (f592).
- carried_706_test: what an act uses is carried, found here or refused (kit goods).
- refused_thing_839_test: a ruling never makes what the same line's step failed to get.
- pickup_goods_677_test: taking up a good that does not lie here is refused by the engine.
- left_lying_417_test: what the turn leaves on the ground is told as left.
- sale_settles_822_test: one function settles a sale; the named buyer or a refusal.
- one_purse_802_test: all coin moves through purse.move, one row each.
- coin_direction_806_test: the purse check reads flows from the turn's rows.
- purse_claims_797_test: prose that claims coin the engine never moved is sent back.
- own_words_845_test: goods and coin move only on the line's own words.
- trade_goods_545_test: trade goods, sold by merchants.
- held_stock_545_test: situation stock entities, sold until gone or lost.
- ware_head_655_test: a ware is named by the head of what is asked.
- trade_words_429_test: trade and item words misread (gave away what the player meant to sell).
- used_on_645_test: an item used on someone goes to them.
- contract_goods_676_test: goods a contract asks for are handed in or asked about.
- reagent_stack_740_test: stacks leave the pack only through a counting writer.
- custody_lots_c169_test, custody_return_c169_test, gift_handover_c169_test, compound_custody_c170_test,
  transfer_shadow_c166_test: transfer conserves lots; NPC possessions; return of a real gift.
- typed_trade_c132_test, purchase_writes_c182_test, purchase_authority_c182_test, market_click_c131_test,
  shop_click_test, shop_view_test, trade_funds_c128_test, work_barter_c130_test: the typed and verified purchase paths
  and the shop pane (the first six set the switches of section 6; not verified one by one).
- physical_placement_c201_test, exact_placement_c209_test, marker_authority_c151_test, placed_marker_c151_test,
  contract_physical_c209_test, folio_seal_c200_test, shared_consequence_c198_test: placement, markers, support, seals.
- owned_act_c187_test, inference_objects_c186_test, pack_observation_c190_test, object_terms_c155_test: the reader sees
  real custody, own pack, hand-held objects.
- gear_test, gear_pane_test, equip_level_test, worn_gear_c134_test: gear, equip margin, worn rolls.
- No test names OFF_HAND_WEAPON_TAG (COUNTED 0). No test of good_named in tools/sim names a production caller:
  `good_named\(` has 2 hits in tools/sim and 0 prod callers.

## 8. Same job in more than one place

Side by side, with the places listed in full.

1. Find an item in the pack from words: inventory.find (inventory.py:246); find_key (inventory_actions.py:134, key
   items); equipment.find (equipment.py:83, worn gear, whole-phrase substring); objects.find (objects.py:226, things
   lying or carried); mounts.find (mounts.py:38); good_named (inventory.py:62, a good); pick_gear
   (field_actions.py:1060); ware_asked (shop_actions.py:75); held() in seller_of (shop_actions.py:113);
   _names_lot (typed_trade.py:124); find_recipe (inventory.py:404); pick_material (crafting.py:97); wants
   (quests.py:451). Different rules for stemming, tie-breaking and thresholds (section 2.3).
2. Decide "is this the same thing / a good": objects.same_thing (f839), inventory.is_good (f545), act._good_of
   (f706), owned_act._answers, inventory.ware_words, objects._head vs inventory._head vs inventory.asked_head vs
   situations._head vs situation_parts.clue_head (five head-word functions).
3. Plural and singular: inventory._stem; inline rstrip("s") at 11 prod lines; objects._words; locks.words;
   law_actions._words; situation_parts._words; relevance.stem; quests.plural (singular to plural, used by two callers);
   mounts.find regex `s?`.
4. Put something in the pack: to_pack (30 call sites) versus direct inv.add (inventory_actions.py:67 inside to_pack,
   1095 and 1097 stash/retrieve, road_actions.py:891; purchase_writes.py:213 on a copy), plus folio_seal.py:84-100 and
   shared_support.py:176-180 which assign `character.inventory = pack` after editing a copy.
5. Remove from the pack: inventory.take (find + take_item), take_item by item, move_lots to a destination or to [],
   remove_goods (by good), crafting.use_material (by material), pack.remove(one) in settle_sale (shop_actions.py:511),
   equipment.equip's list rebuild (equipment.py:69).
6. Move a lot between holders keeping identity: move_lots (inventory.py:320) with plan_lot_move (284): used by
   give_goods, give_to_hire (788), custody_return, guild_actions:716, shared_support:168, take_item(exact=True) (350).
   Versus the older take()/add() pair, which does not keep uids across stacks (inventory.py:223,355-364).
7. Leave things on the ground: leave_on_ground (inventory.py:420; 7 prod sites: pulse.py:896, purchase_writes.py:224,
   inventory_actions.py:80, 467, road_actions.py:641, inventory.py def, tools/interp_eval.py:289), versus objects.drop
   (objects.py:259) for entity things; two stores for "lying here": PlaceState.ground (Items) and object entities.
   The ground view for the player: ground_items (inventory.py:413; 9 hits incl. def) and objects.here / within_reach.
8. Pick up from a place: inventory.pick_up (ground Items) and take_object / objects.take (entities), tried one after the
   other in on_pick_up (inventory_actions.py:480, 484); physical_placement.execute "take" (physical_placement.py:377)
   for objects with a physical_item.
9. Carried-in-hand: Character.equipment main_hand/off_hand (Items) versus objects with state "carried" (Entities, cap 4)
   versus physical_item relation "hand".
10. Selling: shop_actions.settle_sale (the one sale function, f822); inventory_actions.on_sell calls it; the shop pane
   click (shop_actions.py:650-690) calls it as well (not read to the end). The sold item is destroyed; the buyer holds
   nothing. Giving: give_goods (NPC.possessions), give_to_hire (hire label), tithe_box and pay_with_coins (coin),
   guild hand-in (guild_actions.py:716), quest_handover.py (not read).
11. Buying: buy_ware (trade list/stock entity), buy_stock_item (NPC.stock gear, relics), typed_market.settle (calls the
   first two plus mount_buy), purchase_writes.Purchase (verifier), work_barter.take (fulfill_ware),
law_actions.take_loot
   (the same items taken by theft), mounts.py:74 (a mount).
12. Coin parsing: inventory_actions.COIN regex and coin_word (inventory_actions.py:502-508), coin_amount (512),
   typed_trade.coin_amount (typed_trade.py:99), purse.py _COIN/_GAIN/_SPEND regexes (purse.py:19-21, prose claims),
   money.* (engine/money.py, not read).
13. Quantity: inventory_actions.how_many (183), shop_actions.count_asked (184), typed_trade._quantity (112),
   inventory_actions.counted (198) vs shop_actions.several (203) and ware_several (216) vs typed_trade._plural (107):
   three plural/count phrasers.
14. Stock sources for a ware: Role.sells (static list), NPC.stock (gear), stock entities (situation_parts), relics
   (property_rules.relics_in), mounts (mounts.stock via mount_actions.py:16); merged by situation_parts.wares (shop),
   stock_here (inventory_actions.py:1350) and typed_market.catalog (typed_market.py:17).
15. Capacity: pack_slots() (passive_hooks.py:186) used by to_pack; R["pack_slots"] raw used by give_goods
   (inventory_actions.py:1061) and the NPC possessions cap; len(c.inventory) used by give_to_hire (788) and guild
   hand-in (716) as "no cap"; stash_cap (94); carrier_slots (shared_support.py:168).

## 9. Not covered

- scenes/quest_handover.py, custody_give.py (beyond lines read), scenes/purchase_declaration.py, purchase_terms.py,
  checkout_*.py, counter_occurrence.py, mount_actions.py, property_actions.py (house/garden stock), engine/money.py,
  storage/playerstable.py: not read in full. Their "reachable only when on" sizes are file line counts, not traced.
- Whether scenes/compound_turn.py's compound path (not behind a yaml switch I could find) calls typed_market for buys
  when bind_typed_trades is off: I read compound_turn.py:268-282 only; the gate for the whole path was not traced.
- engine/trade_narration and llm/contracts checks of item prose; ui/console item_rows and panels; the gear pane
  (scenes/gear_actions.py read by def names only, equip/unequip calls at 139-141).
- Item numbers (items.value, price, effects, enchanting, forge, accessories, relics, spells) were not read: only
  which fields exist.
- Test files were listed by docstring; none was read for what it asserts beyond its first line.
