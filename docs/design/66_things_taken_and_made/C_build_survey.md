# T3: build survey for "a kept trifle" (pick-up of an ordinary worthless bit of the place becomes a real pack Item)

Read only; nothing was run. M = MAIN (C:/Users/tstil/Projects/dnd_ai, play/faults, uncommitted edits present). T = TRIAL (C:/Users/tstil/.codex/worktrees/meravia-trial-62/dnd_ai, codex/trial-62).
Paths are relative to each tree. Lines differ between trees; both are given where they differ. Lead T1_code.md sections 1, 5, 8 were re-checked
against the source: every claim I used held; one line number was off by one (T1 gives items.summary at 412; it is 411 in T). I dropped 0 claims
as unconfirmable. What I did not read is said where it comes up. Note: M also holds a nested checkout at .claude/worktrees/confident-mahavira-57a946/
(its own copy of engine/); ignored here.

Headline findings (details below):
- The handler runs INSIDE the transaction of the step's operation, and that operation is restartable (asked_operation), so a new model task named in
  budget.yaml `asked_outside` can be asked from inside on_pick_up exactly as act_ruling is asked from on_other.
- Everything the verbs need already works for a no-stats base EXCEPT four places that would misname or misprice the trifle: `items.price` (floors to 1),
  `items.summary` ("trade good"), `inv.category` ("armor"), and `ui/console.py` `item_rows` (value "0" shown, group "Materials"). Plus two verbs
  with real holes: sell (three roles buy `any`) and equip (nothing stops slot "none").
- Existing word list collision: data/rules/inventory.yaml already has a `trifles:` list (M line 21, T line 73) = the words ("scrap", "length", "stub"...)
  that make `inv.is_good` say a thing is NOT a good (engine/inventory.py:114, 131 in M). It is a different notion from the new base; name the base
  differently or say so in the commit.

---------------------------------------------------------------------------------------------------------------------------------------

## 1. The pick-up rule

### on_pick_up, MAIN (scenes/inventory_actions.py:395-415), whole function
```
    def on_pick_up(self, intent, text: str) -> None:
        state = self.store.load_place(self.player.location)
        item = inv.pick_up(state, intent.item or text, self.minutes)
        if not item and self.coin_word(intent.item or text):        # (f384) loot coin goes straight to the purse
            self.refuse(f"There's no coin lying here. Any worth taking is already in your purse ({money.fmt(self.player.character.coins)}).")
            return
        if not item and self.take_object(intent.item or text, text):
            return                                           # (f592) a thing lying here, made real by a ruling
        good = inv.is_good(intent.item or "")
        if not item and good:                                # (f677) one of the game's own goods, and none lies here: the engine says so
            from engine import told                          # (f680) in the good's own name, never the line's words
            self.refuse(told.say("none_here", self.store.meta.turn, thing=inv.good_name(good)))
            return
        if not item:                                         # not an item the game keeps: an ordinary bit of the scenery is narrated, and kept nowhere
            from scenes import world_prompts as wp
            self.narrate(wp.SCENERY_PICKUP.format(thing=(intent.item or "it").strip()), text)
            return
        self.store.save_place(state)
        self.to_pack(item)
        self.store.save_player(self.player)
        self.narrate(f"The player picks up {inv.label(item)}.", text)
```
### on_pick_up, TRIAL (scenes/inventory_actions.py:475-498)
Identical body from `state = ...` to the end, plus one new first branch (475-478), and the last-branch line is 491-494:
```
    def on_pick_up(self, intent, text: str) -> None:
        if ref := getattr(intent, "_material_object", None):
            self.take_object(intent.item, text, bound_ref=ref)
            return
        ... (the rest as in M, lines 479-498)
```
Differences M vs T: (a) T's `_material_object` bound-ref branch (INVESTIGATION_EVIDENCE readers, off by default per T1 section 5; not re-verified here);
(b) T's take_object (T 398-429) takes `bound_ref`, reads the place through `self.player_of(self.acting).location` (T 402), refuses a `physical_item`
(T 406-409), and records `operation.transfer(self.acting, "in", obj.name, row)` (T 427); M's take_object (M 331-356) reads `self.player.location`
(M 335) and has none of those; (c) T's to_pack (T 61-86) also writes `operation.transfer(self.acting, "in"/"left", ...)` (T 77, 85) and a `credited`
stack argument (T 66-73); M's to_pack (M 40-56) does not. The on_pick_up body itself uses `self.player.location` in both trees (M 396, T 479).

### SCENERY_PICKUP text (scenes/world_prompts.py, M 100-103 / T 128-131), same in both trees
```
SCENERY_PICKUP = ("The player reaches to pick up {thing}. It is not anything the game keeps: if an ordinary, worthless bit of the place like that "
                  "(a stone, a stick, a leaf, a handful of dirt) would plausibly be here, describe them picking it up, turning it over, and keeping "
                  "it in hand or letting it fall. If {thing} would be anything of worth or use (coin, a weapon, gear, food, "
                  "something someone owns), they find nothing like that here; say so plainly. Either way nothing goes into their pack.")
```
Only used at inventory_actions.py:410 (M) / 493 (T) (grep of *.py).

### Which operation is open
The handler is reached from `run_step` (M scenes/world.py:2772, `getattr(self, f"on_{intent.kind}")(intent, text)` at 2794; T 3705) which the turn runs
inside `asked_operation("action:pick_up", ...)`: M world.py:2159 (first step, `_first`) and 2175 (later steps); T world.py:2193 (the `resolve` closure
2173-2186). `asked_operation` (M 1700-1747, T 2086) runs the body in `self.operation(...)` (M 1452-1478: `with self.store.in_operation(), self.store.transaction():`)
= ONE TRANSACTION IS OPEN while on_pick_up runs. The same body can be run again from its start when it reaches an asked-outside call (engine/asked.py:129-147).
Direct calls (tests' `ws.on_pick_up(...)`, `handle`, M/T) run with no operation (T world.py:3283-3296 docstring "no operation around it").

### refuse / failed / what follows
- `self.refuse(say, needed_by_rest=None)` (M world.py:2261-2266, T 2851-2856) = `refuse_for(self.acting, say, ...)` (M 2268-2290, T 2858-2881): adds a ledger
  row kind "refused" with `step=kind, what=summary, why, after=after_of(step), of=actor_id` and `say="NOT DONE, never show it done: ..."` (M 2277-2278); if `shown`,
  prints the note and files it in refusals (M 2279-2282); then `needed_by_rest` defaults from the action's table (`actions.BY_KIND[kind].needed_by_rest`, M 2283-2284;
  T also forces False for a `_compound` step, T 2875) and, if true, sets `self.halted = True` (M 2289-2290).
- pick_up's Action row (engine/actions.py M:90-91, T:110-111) does not set `needed_by_rest`, so the dataclass default True applies (M/T actions.py:47): a refused
  pick-up HALTS the later steps of the line. Exception (f662): when the refused step is pick_up and every later step is a walk (`WALKS` = move, delve, leave_dungeon,
  explore, look, wait; M 2259, T 2849) the line goes on (M 2287-2288, T 2878-2879). The turn loop stops on `self.halted` (M world.py:2169; T the same loop).
- `self.failed(actor_id, step=None, after=None, why="")` (M 2301-2308, T 2892-2899): ONLY a ledger row kind "failed" (step, what, why, after, of); no telling, no halt, no
  refusal-log entry. Used by take_object for "heavy"/"full" (M 347, T 419).
- Today's scenery branch calls neither: it narrates and returns, nothing is recorded, the line goes on. tools/sim/refused_thing_839_test.py:300-308 pins exactly that
  ("a scenery pick_up writes no `failed` row ... not a refusal"). So the NEW outcomes "fixed" and "not here" are a design choice: `refuse` halts the rest of the line (except a
  walk) and is read by the ledger as NOT DONE; `failed` records "tried and did not get" without halting.

---------------------------------------------------------------------------------------------------------------------------------------

## 2. A new base with no numbers

### The two existing no-stats bases (data/world/items.yaml:105-106, identical in both trees: `diff` = 0 lines)
```
- {id: raw_material, name: raw material, slot: none, base: 0, price: 0, tags: [material]}
- {id: goods, name: goods, slot: none, base: 0, price: 0, tags: [goods]}
```
### Schema of a base row (engine/items.py BaseItem, M 30-45; T same plus `reaches` on the Effect model, not the base)
`id: str`, `name: str`, `family: Literal[metal,hide,cloth,wood] | None = None`, `label: str = ""`, `slot: Literal[main_hand, off_hand, head, body, hands, feet, neck, ring, none]`,
`hands: int = 1`, `reach: ... | None`, `attribute: str|list|None`, `damage: Literal[physical,magical]|None`, `base: float = 0`, `ward: bool = False`, `weight: ... | None`, `requires: dict = {}`,
`price: int = 0`, `tags: list[str] = []`, `min_level: int = 0`. A row is built through `yamlio.row(BaseItem, entry, "items.yaml")` (items.py:124): an unknown key is refused
(f622, tools/sim/row_keys_622_test.py). `_load` checks only: duplicate id, unknown attribute, main_hand needs damage (items.py:125-131). No other start-up check names the bases
(grep of engine/data_check.py for raw_material/goods/CATALOG: none). New row: `- {id: trifle, name: trifle, slot: none, base: 0, price: 0, tags: [trifle]}`.
Item (core/models.py:185-206): only `uid`, `base`, `name` required; the rest default (T1 section 1, confirmed `base: str`).

### Trace for Item(base="trifle", name="a tuft of fleece", good="", material="", rarity="common", quantity=1)
| call | what it does (M line; T line) | for a trifle |
|---|---|---|
| `items.display_name` | `f"{name}, {title}" if title else name` (items.py:176-177; T 178) | "a tuft of fleece". Fine. |
| `items.price` | good? no. `b.slot == "none" and m`: m is None (MATERIALS.get("")), so not taken; `value = b.price*...` = 0; `max(1, round(value))` (M 357-371, last line 371; T 367-381) | RETURNS 1, never 0. NEEDS A LINE (trifle -> 0). |
| `items.summary` | good? no; `if b.slot == "none": return f"trade good{...}"` (M 396/403-405; T 411/417-419) | "trade good". NEEDS A LINE (a base-tag test, e.g. `"trifle" in b.tags` -> "a keepsake"), before the slot-none branch. |
| `inv.label` | `display_name` + ` xN` if quantity > 1 (inventory.py:188-190; T 188) | fine. |
| `inv.unit_value` | `GOODS[good].price if good else items.price` (inventory.py:193-194; T 193) | follows items.price: 1 today. Fixed by the items.price line. |
| `inv.category` | good -> kind; raw_material -> family; weapon -> "weapon"; neck/ring -> "jewelry"; ELSE "armor" (inventory.py:197-206; T 197-206) | RETURNS "armor". NEEDS A LINE (return "trifle" for the tag/base), above the armor fall-through. |
| `inv.stack_size` | good -> stack; raw_material -> RAW_STACK (10); else 1 (inventory.py:176-181; T 176) | 1: each trifle takes a pack slot, none stack (same_stack needs stack_size > 1, inventory.py:184-185). Two pebbles = two slots. A design point, not a bug. |
| `inv.find` | scores shared words of the typed words against `"{display_name} {good} {material} {base name}"`, one shared word counts (inventory.py:234-243; T 246-266 adds `unambiguous`) | works by the item's name; the base name "trifle" is also matched. |
| `inv.add` / `to_pack` | add: stack merge only if stack_size > 1; else append while `len(bag) < capacity` (inventory.py:209-223); to_pack puts the leftover on the ground with a note and a ledger "left" row "never show it taken" (M inventory_actions.py:40-56; T 61-86) | full pack: the trifle is left on the ground, told (M 53-55). Works unchanged. |
| inventory pane | `ui/console.py` `item_rows` (M 789-801, T 853-865): `cat = inv.category(item)`; `group = next((g for g, kinds in PACK_GROUPS if cat in kinds), "Materials")`; `"value": money.short(inv.unit_value(item))`; PACK_GROUPS (M 785, T 849) = Gear(weapon, armor, jewelry), Consumables, Food & herbs, Trade goods(trade); `show_inventory` (M 813-801, T 911) passes `groups = [g for g,_ in PACK_GROUPS] + ["Materials"]` | With category "trifle" the row lands in "Materials" and shows value "0" + coin symbol (money.short(0) returns "0<symbol>", engine/money.py:42-45, truthy). NEEDS: a PACK_GROUPS entry (e.g. ("Keepsakes", ("trifle",))) and `value` "" for a trifle. |
| text pane | `print(... items.summary ... " worth " money.fmt(inv.unit_value(item)))` (M console.py:837, T 935) | "worth 0 each"-style line; same fix (skip the worth for a trifle). |
| web pane | ui/gui/web/app.js `renderInventory` (app.js:733-748) iterates `d.groups` and filters `x.group === g`; `itemRow` (713-727) shows `x.value` only if truthy and `x.detail` | NO app.js change needed if the group is added to PACK_GROUPS in console.py (the list is sent as `d.groups`) and `value` is "". app.js does not switch on category. |
| world.py callers of the pane | `console.show_inventory(self.player.character, self.carried_things())` M world.py:3182, 3216; T 4279, 4313; the stash pane `console.item_rows(self.player.stash)` M 3275, T 4376 | follow console.py. |
| reader's pack list | `pack_all = [inv.label(i) for i in self.pack]` (M world.py:3603; T 4843), told to the interpreter as the pack candidates (M 3608, T 4848) | the trifle appears by its name, so "show / give / drop / store the fleece" can read it. Works unchanged. |

Lines to change for "a keepsake, never armor, never a trade good worth 1": engine/items.py `price` (return 0 for the trifle) and `summary`; engine/inventory.py `category`
(+ `category_word`, M/T inventory.py:156, so a refusal says "keepsakes", not "trifle"); ui/console.py `PACK_GROUPS` and `item_rows` value (and the text pane's worth, M 837 / T 935).
A tag test (`"trifle" in items.base_of(item).tags`) is one rule for all four, and it is how `forge`/`crafting` already test families.

---------------------------------------------------------------------------------------------------------------------------------------

## 3. Verbs on such an item (works unchanged / needs a guard / not reached)

All checks below were read in M; T has the same code at the lines given.

- on_show: WORKS, with the summary fix. Looks in key items then `inv.find(self.pack, ...)` (M inventory_actions.py:231-244; T 275-288); writes `f"{display_name} ({items.summary})"`
  (M 235) = "a tuft of fleece (trade good)" until `items.summary` is fixed. Not found: `self.refuse("You don't have that to show.")` (M 237, T 281).
- on_give / give_goods: WORKS. `give_goods` (M 823-838) does `inv.take(self.pack, name, how_many)`; no category test. T `give_goods` (T 1044-1083) uses `inv.find(..., unambiguous=True)` and
  `inv.move_lots(pack, npc.possessions, uid, n, R["pack_slots"])`; `plan_lot_move` rejects only a good not in GOODS and a stack_size-1 item whose quantity is not 1 (T inventory.py:~284-312) - a
  trifle passes. The remark is `f"[They hand you {self.counted(item, n)}...]"`; `counted` (M 154-166) for n == 1 returns the name. contract tests: `quests.wants` needs `item.good` or
  base raw_material (M engine/quests.py:397-401), so a trifle never counts toward a contract. A give to a hire (`give_to_hire`, M 673-710) takes one item and files its label in `m["given"]`: works.
- on_drop: WORKS. `inv.take` -> `inv.leave_on_ground` -> `self.salvage(item)` (M 364-393) ; `salvage` returns at once without `item.material` (passive_hooks.py:280-282; T 285). The ground keeps
  it `ground_days` = 3 days (data/rules/inventory.yaml:5; `ground_items` M inventory.py:331-335) then it is dropped from the row; while it lies there `inv.pick_up` (M 343-353) takes it back by name
  BEFORE the new model question is reached (the question is only for "nothing found"). It is also listed in the reader's ON THE GROUND HERE (M world_prompts.py:82, T 105).
- on_discard: WORKS (calls on_drop for a pack item: M 195-206, T 239-250).
- on_store / on_retrieve: WORKS (M 840-871, T 1085-1116): `inv.take`, `inv.add(stash)`; stash cap 40 (inventory.yaml:4). No category test.
- on_equip: NEEDS A GUARD (existing hole, the trifle widens it). `equip_command` (M world.py:2429-2446, T 3028) -> `equipment.find(c, query, "inventory")` matches `q in name` or `q == i.base`
  (engine/equipment.py:69-77; T 83) then `equipment.equip` (M 43-58; T 57): `check` only skips the level test for slot none (M 30; T 44), `_target_slot` returns b.slot = "none"; the item goes into
  `c.equipment["none"]`. Goods have the same hole today (not caused by this feature). The gear pane already skips slot none (scenes/gear_actions.py:47); `#enchant` filters slot != "none"
  (M world.py:2367, T 2959). Fix: one refusal in `equipment.check` (or `equip`) for slot "none".
- on_use: WORKS (refused). `if not item or not item.good or kind in (herb, trade): self.refuse("... can't be used like that.")` (M 256-258; T 292-312 block, refusal line in T ~308).
- on_sell / settle_sale: NEEDS A GUARD. Who buys is `buys(npc, cat)` = `cat in role.buys or "any" in role.buys` (M shop_actions.py:150-152; T 167-169). Three roles buy `any`: tinker (buy_rate 0.25,
  data/world/roles.yaml:51), quartermaster (0.3, :78), merchant (0.4, :108). `sell_total` = `max(1, round(unit_value*qty*rate))` (M 146-148) so a trifle would sell for 1 copper to them (and to every
  `any` buyer once price is fixed to 0, still `max(1, ...)`). There is no "unsellable" notion today: a thing is refused only through category -> "No one here buys {category_word}." (M 376-377, 390;
  settle_sale M 343-414; T 441-488) or key items "can't be sold" (core/models.py:210; refuse_key M 104-112). One place decides every sale path (typed sale, the pane's #shopsell, `best_buyer`,
  the shop pane's `sell` list M 490-499): `buys()`. Return False for the trifle category there and every path says "No one here buys keepsakes."; no other line needed.
- on_craft: WORKS (cannot be eaten). `can_craft`/`remove_goods`/`count_of` all go through `matches(item, good, kind, meat)` which returns False when `not item.good` (inventory.py:285-308); gear crafting
  reads only `base == "raw_material"` items (crafting.py:93, 109; enchanting.py:112, 131).
- reforge / salvage / enchant: WORKS (not reached). `forge.slot_ok` = `b.slot not in ("none","ring","neck")` (engine/forge.py:9-11) refuses; `enchanting` refuses slot none (engine/enchanting.py:125); `#enchant` list filters slot none.
- death / defeat: WORKS (nothing lost). `engine/death.py:1-20` takes only coin ("levels and gear are kept"); `combat_scene.defeat` (M 1776-1777) calls `service.fall`/threshold, no pack loop found.
- hire / companion gear logic: not reached. Companions' gear is `m["given"]` labels (M 701) or their own kit; nothing reads `inventory` bases except the lists below.
- loot comparison / auto-equip: not reached. `loot.pick_bases` filters `b.slot != "none"` before any rng draw (engine/loot.py:173-176, short-circuit so no extra die); `crafting.CRAFTABLE`
  (crafting.py:15), `dungeon_actions.py:175`, `accessories.py:96` all filter slot none or family. `passive_hooks.study_overnight` (M 427-451) skips `family` None.
- walk of loops over the pack that read a base: `combat_scene.py:448,574` and `services/fight.py:758-761` read `item.good` only; `camp_actions.py:283` counts "has anything" (a trifle would count as
  something to make a distraction with: harmless); `world.py:1264`, `party_actions.py:590` only match labels.

Also a coupling to note (not a verb): a later step of the same line whose act ruling "needs" the same stone is judged by `act._to_make` (M engine/act.py:818-832), which looks at objects
lying here and at kit goods (`kit_held` = good ids), NOT at pack Items. After the change, "I pick up a stone and throw it" would keep a trifle in the pack AND `make_room` would make a stone object
for the throw (T1 section 3: ruling.make_room). tools/sim/refused_thing_839_test.py:300-308 asserts today that the act makes the stone.

---------------------------------------------------------------------------------------------------------------------------------------

## 4. Every loop over pack items that reads `CATALOG[...]` / `base_of(` / `.base ==` (grep over *.py, both trees alike except lines)

Would misbehave for base "trifle" (slot none, base 0, no family, no good):
- `items.price`, `items.summary` (M 357, 396): wrong text/price, section 2.
- `inv.category` (M 197): "armor", section 2.
- `equipment.equip` / `_target_slot` (M equipment.py:16-20, 43-58): slot "none" key, section 3.
- `shop_actions.buys` + `sell_total` (M 146-152): any-buyers pay 1, section 3.
- `ui/console.item_rows` (M 789): group/value, section 2.
- `scenes/gear_actions.gear_compare` (M 16-35): reached only for `gear_data` rows, which skip slot none (M 47). Not reached.
- `scenes/field_actions.pick_gear` (M 747-761): scores `display_name`/`material`/`base_of().name`/`label` of a pool the caller gives; a trifle named "the pebble" could match a word of an ability line; the pool
  is not read here (not read). Low risk, flagged.
- `world.py` `equip_command` already-worn text (M 2436-2441): reads `base_of(i).name` only of worn items.
Do not misbehave (guarded by slot/family/good tests or reading only equipment): `character/kit.py:109,127`, `accessories.py:22,58,96`, `combat.py:685,776`, `crafting.py:15,93,109`, `enchanting.py:110-131`,
`forge.py:11,54,65`, `loot.py:117-185`, `mentor.py:260,272`, `sets.py:25`, `truth.py:578`, `combat_scene.py:1718,1747`, `services/fight.py:1089`, `passive_hooks.py:73,261,275,282,434`,
`quests.py:401`, `law_actions.py:81`, `inventory_actions.py:162,235,1059-1060`. simbot.py (tool) lines 149, 549-606, 798, 1727, 1797-1822: the night bot's own pack reading (not read in full);
`simbot.py:549,560` calls `items.price`, `:606` `inv.category`: unchanged behaviour except the new values.
Test loops over CATALOG all skip slot none (gear_clean_test.py:7-9, gear_rolls_test.py:8-10, weapon_onhit_test.py:15-17, monk_wraps_test.py:16, companion_test.py:71, resist_attr_test.py:20,73) or pick by is_weapon/family
(sets_test.py:110, spell_power_test.py:79-83, gear_test.py:16); `sale_settles_822_test.py:59` takes the FIRST non-weapon non-jewelry base: keep the new row after the existing ones (end of items.yaml).
Data hash: items.yaml is under data/world, so it moves the data hash (section 7).

---------------------------------------------------------------------------------------------------------------------------------------

## 5. Asking a model question from a handler

### How an "asked outside" task works
- engine/asked.py (same in both trees except the signature `call(task, k, ask, *, outside=False)` in T, line 129, with `if outside or task in tasks()` at T 144; M 129/144 `if task in tasks()`).
  `tasks()` reads data/rules/budget.yaml `asked_outside` (asked.py:27-33). `llm/gateway.py generate(...)` (M 184-208): `if asked.wanted(task):` (true on the turn's thread inside a restartable operation,
  asked.py:164-166) it keys the request (`asked.key(task, system, user_text, schema.__name__)`, gateway 204) and `return asked.call(task, k, lambda: generate(...))`. First reach of a task in `asked_outside`:
  `raise NeedAnswer(k, ask)` (asked.py:144-145; NeedAnswer is a BaseException so no `except Exception` in a body swallows it, asked.py:48-54). `asked_operation` (M world.py:1700-1747) catches it via
  `op.__dict__.pop("need")`, restores streams/records/clock (1730-1740), calls `need.ask()` WITH NO OPERATION OPEN (1742), stores the answer or the failure, and runs the body again from its start (loop capped by
  `asked_max` 48, budget.yaml:37; asked.py:39-45). The second run gets the answer at the same point; the request must be byte-identical or it is a Drift (asked.py:134-139, 57-59): the handler may read only
  what is the same on both runs (the place, the typed words), never a die, a clock reading or anything the first run wrote.
- A task NOT in `asked_outside` runs inside the transaction and is noted by `operation.note_legacy(task)` (gateway 210), which is what prepared_470_test's RECORDED list ratchets (below).

### An existing handler that asks from inside its body
`on_other` (M scenes/world.py:5163-5180; T 7029-7046) -> `act.act(self, self.acting, intent.summary or text, text)` -> `ask` (M engine/act.py:240-250):
```
    try:
        return generate("act_ruling", SYSTEM, request(ws, actor_id, T, words, text), shape(ws, T), temperature=0.3, max_tokens=700,
                        validation_context=context(ws, T))
    except LLMError as e:
        console.debug(f"act ruling: none ({e})")
        return None
```
(T: engine/act.py:316 `generate("act_ruling", instructions, message, shape(...), ...)`.) The site catches `LLMError` only (the model's failure) and falls back (None: the act is never rolled unruled). The
same shape for a small classifier in T: `engine/road_relief.py:99-105` `generate("relief_check", SYSTEM, user, ReliefCheck, temperature=0.1, retries=1, max_tokens=200)` (c210; T has no such task in M).
`on_pick_up` is the same kind of handler (run inside `asked_operation("action:pick_up")`), so the call can go straight in its body before the last branch, with an `except LLMError` fallback = today's behaviour
(narrate SCENERY_PICKUP, keep nothing).

### What a new task must add (everything below confirmed in M; T identical unless said)
1. data/rules/budget.yaml `tasks:` row (M 38-108): `name: {need: required|optional|tool, [later: deferred|dropped], answer_tokens: N}`. Example, M 92: `  loot_name:                {need: optional, later: dropped, answer_tokens: 60}`;
   a required one, M 61: `  act_ruling:               {need: required, answer_tokens: 260}     # (f594) ...`. Checked by `engine/data_check.py budget_problems` (M data_check.py:203-245): need must be one of the three, answer_tokens a whole
   number > 0, an optional task must say `later`, and ONLY an optional one may; "the code calls tasks the table does not know" and "nothing in the code calls X" both fail the startup check (243, 245), the code
   being scanned by `task_literals` (M 172-200: the first argument of any `generate(`/`fresh(` call that is a string literal; the task name MUST be a literal at the call).
2. budget.yaml `asked_outside:` list (M 27-36): name the task there (precedent for a small optional one: `loot_name` etc., M 32). Checked: `asked.problems` (asked.py:193-197) fails a name no code calls.
3. data/rules/audit_log.yaml `tasks:` row with a reason (M 59-76 region; e.g. M 72 `act_ruling: "the dungeon master's ruling..."`): REQUIRED by data_check.py:258-260 ("audit_log.yaml tasks: no reason is given for ...").
4. data/rules/sampling.yaml: NOT required. A task not listed uses the temperature its caller gives plus `base` (sampling.yaml header lines 2-9; act_ruling has no row). Only a key that IS listed is checked against budget (data_check.py:249-257).
   T example: `relief_check: {temperature: 0.1}` (T sampling.yaml:57).
5. data/rules/guard.yaml `skip_tasks` (M 22-23, T 22): the text guard (engine/guard.py:35) skips tasks whose answer is a reading, not prose. Not checked by data_check; a classifier answer (an enum) should be listed
   as T did for relief_check (T guard.yaml:22). Judgement, flagged, not a requirement.
6. llm/contracts.py schema class (examples: M 496-505 `ObjectVerdict`, M 1312-1314 `LootName`, M 1842 `ActRuling`; T has `ReliefCheck` at T contracts.py:2390). The class name is what `asked.key` hashes and what the
   stub dispatches on.
7. simlib.py stub answer: the stub answers `a_<SchemaTitle>(u, k)` if it has the method (simlib.py:96), else `_fill(k["format"], k["format"])` (M simlib.py:97; T 99): a minimal valid instance of the schema,
   REQUIRED fields only, the FIRST enum value of a required Literal field, "x" for a required string, False for a bool, and a field with a default is left out (so the default is used) (simlib.py:60-77).
   So a `kind: Literal["trifle","worth","fixed","absent"]` with no default is answered "trifle" by every test that does not set it: order the Literal so the first value is the one the old tests should see
   ("absent"/ "worth" keeps today's behaviour of "nothing kept"), or give the field a default. A test that wants another answer adds `a_<Title>` on its stub or sets an attribute the method reads
   (pattern: `Stub.a_ActRuling` reads `self.act_ruling`, simlib.py:112-126).
8. Tests that read the task lists: `tools/sim/prepared_470_test.py` (RECORDED, line 29-35; the ratchet check at 133: `legacy <= RECORDED`): a task asked OUTSIDE is not in `legacy`, so do not add to RECORDED. `budget_data_459_test.py`
   (loads and checks the table). `data_check_once_776_test.py`, `closing_510_test.py:59/89-91` (measured file names only budget tasks; RECORDED holds none of the fight tasks). No test that counts tasks or schemas by number was found.

---------------------------------------------------------------------------------------------------------------------------------------

## 6. Tests that pin today's pick-up / scenery behaviour

M (grep of tools/ for SCENERY_PICKUP, "nothing goes into their pack", scenery, on_pick_up, pick_up); T has the same files plus the extras listed. Whether it would have to change:
- tools/sim/scenery_test.py (M/T 29-41): `on_pick_up(SimpleNamespace(item="a smooth grey rock"))` with a plain `WorldScene` and the stub; asserts told[-1] holds the thing and "nothing goes into their pack" and "anything of worth or use",
  pack unchanged (31), `not w.halted` (32). MUST CHANGE (the whole point of the feature: the pack grows; the text constant is gone or reworded). Note it calls the handler with no operation.
- tools/sim/objects_592_test.py:208-211 (T 210-213): "scenery that is no thing in the world is narrated, as before": `on_pick_up("a smooth grey pebble")`, asserts "nothing goes into their pack" in told[-1]. MUST CHANGE (same assertion).
  Lines 54-123, 192-199 (rope ladder, boulder, a good): the object/good branches before the new branch: UNCHANGED.
- tools/sim/pickup_goods_677_test.py:54-55: `pick("smooth stone")` asserts `not refused and told` (a narration, no refusal). Would pass if the trifle outcome narrates and does not refuse (stub default answer decides, section 5.7);
  would FAIL if the stub's default answer makes it "fixed"/"not here" and the handler refuses. Review. Lines 37-53 (goods refused with none_here, taken when lying): UNCHANGED.
- tools/sim/refused_thing_839_test.py:300-308 (I.): "a scenery pick_up writes no `failed` row ... and the act whose ruling needs the stone has it made, as before" (`len(lying("stone")) == 1 and len(rows(got,"made")) == 1`).
  MUST CHANGE or be re-reasoned: with a kept trifle the step may add rows, and `_to_make` does not see pack Items (section 3 coupling).
- tools/sim/repair_keeps_843_test.py:166, 218-223 and the shutter lines: plan steps `{"kind":"pick_up","item":"shortsword"}` run the real handler (asserts only `got["ran"]`); "shortsword" is no good and lies nowhere, so it now reaches
  the new question; it should still pass (asserts the kinds run, not the telling) but the stub's answer affects `halted`. Check.
- tools/sim/safety_test.py:44: "I pick up a rock" but `take_line` is replaced by a stub that raises (42-43): UNCHANGED.
- tools/sim/road_stops_427_test.py:79 (picks up a find that lies there), playthrough3_test.py:89-91 ("pick up coins": coin branch), walk_on_matter_662_test.py:33 (coins), purse_claims_797_test.py:47 (text only),
  pluck_harvest_690_test.py:50-68 (harvest routing, not on_pick_up), body_feats_623_test.py:181 (goes through act, not on_pick_up), intercept_test.py:138, candidates_test.py:47-49: UNCHANGED.
- T extras (not in M): history_authority_c160_test.py:104 (patches `on_pick_up` with wraps), conditional_prop_c162_test.py (9 mentions), material_condition_c162_test.py (8), material_inspection_c162_test.py (13), outcome_prose_c102_test.py (6),
  agreement_topic_c156_test.py, marker_authority_c151_test.py, placed_marker_c151_test.py, physical_placement_c201_test.py, placement_reader_c201_test.py, take_contract_c209_test.py, trail_writer_c126_test.py,
  watch_audit_c126_test.py, road_rescue_live_*_c210_test.py: these use pick_up lines for objects/placement; I did NOT read them; a pick-up of something not held reaches the new branch. Run `--only` on them.
- tools/sim/.ran.json lines match the greps but is a run record, not a test.

---------------------------------------------------------------------------------------------------------------------------------------

## 7. Goldens and the data hash

- data/replay/sessions in both trees: stub_short, stub_fight, stub_party (each calls.jsonl, inputs.jsonl, meta.json, start.db, turns.jsonl). The typed lines (inputs.jsonl, read) contain NO pick-up: M stub_short is travel, buy,
  scout, fight, rest; stub_fight is strikes and `#useitem`; stub_party is talk, a work offer, "I slip a trinket off the merchant's stall" (a steal), "Come with me". The word "pick_up" in calls.jsonl is the interpreter's action
  list in the prompt, not a step; turns.jsonl has no pick_up. T's stub_short inputs differ from M's (T: "I call out...", "I try my luck at a game of dice", "I walk over to the Knotted Rope", ...; first 36 lines read; no pick-up in them).
  So no golden runs the scenery branch; a golden fails only because of the DATA HASH.
- Eval case files: data/replay/interp_cases.yaml (M 446-454, T 442-450) has two pick_up cases ("pick up the draught lying on the ground", "grabbing what lies there": expect `kinds: [pick_up]`): they test the READING only. ruling_cases_feat.yaml:46
  ("I pick up the sack of flour", kind feat): the ruling's feat. Nothing expects the scenery behaviour (grep of data/replay for pick_up in both trees: only those two files).
- The hash: storage/statehash.py `data_hashes` (M 212-238) hashes every file under data/ except the folders in NOT_GAME (replay, measured, runtime, tools; statehash.py:186-199), plus the model name and
  `migrations.CURRENT`. data/world/items.yaml, data/rules/budget.yaml, data/rules/audit_log.yaml, data/rules/sampling.yaml, data/rules/guard.yaml and data/rules/inventory.yaml are all in the hash (a comment edit moves it
  too, except the strings data/rules/wording.yaml lists, which hash as "words" instead). So ANY of those edits moves the data hash, every golden's meta and the fight fixtures' headers.
  Per .claude/skills/rebless/SKILL.md: run `python tools/rerun.py --golden <name>` first (expect only the hash to differ, no state change since no recorded line reaches the branch), then `--rebless`, say in the commit that the
  data hash moved; then `python tools/sim/fight_fixtures.py` with MERAVIA_SAVES/MERAVIA_LOGS on a scratch folder and `--record` to refresh headers (check each body unchanged); re-run golden_replay_test, budget_data_459_test,
  isolation_456_test, layers_517_test, load_and_slow_526_test (the skill's step 4). Memory note: re-stamp last. The new task's prompt text lives in Python (not data) and is not in the hash; but the stub's `_fill`
  answer, if the new schema is asked by a recorded line, would change calls.jsonl; none is.
- M has uncommitted edits to data/rules/*.yaml and data/replay/interp_cases.yaml already (git status), so the M data hash is already moved from the last blessed state: the goldens in M may be stale before this change.
  Not checked.

---------------------------------------------------------------------------------------------------------------------------------------

## 8. engine/outcome_prose.py

Only in TRIAL (T engine/outcome_prose.py, 177 lines; c102). Absent from MAIN (file does not exist; no `outcome_prose` in M's grep). Wired at T scenes/world.py:485-493 and 4646-4648 (`outcome_prose.read(self, self.acting, site)`).
It scans a passage for "you take/pocket/pick up/grab ..." claims (`_TAKE` regex line 11) and "give/drop/sell" (`_HAND`, 12) against this character's FAILED OR REFUSED steps this turn: `read` collects ledger rows kind "failed" or
"refused" `of` the actor whose `after.item` or `.ware` exists and whose `step` is in `_IN = {pick_up, steal, buy}` or `_OUT` (T 128-142). So a refused pick-up (`self.refuse`, which writes `after=after_of(step)` with `item`) AND a `failed()`
one are both seen: the narrator is sent back with "The player did not obtain X. Keep it out of this transfer." (T 69). A SUCCESSFUL transfer is the other half: `operation.transfer(who, "in", what, row)` clears the matching failed one
(T 145-159), which to_pack and take_object already record in T (T 77, 427). Held names for the "is in your pack" claim include the pack Items' names (T 171), so a kept trifle is "held". Consequence for the design: in T a "not
here" / "fixed" outcome should be a `refuse` or `failed` (so the check protects the narration); in M nothing reads it, the narration is protected only by the ledger's "NOT DONE" row.

---------------------------------------------------------------------------------------------------------------------------------------

## 9. Feature numbers

- MAIN: highest committed is f867 (HEAD 61b06eb "f867: her posting's title does not name her (pillar 2)"; `git log` subjects f864, f865, f867 in the last 300). In the working tree f868 already appears in uncommitted files
  (tools/sim/hunt_taken_868_test.py untracked; "f868" in data/rules/wording.yaml, data/world/mentor.yaml, engine/mentor.py, scenes/combat_scene.py, scenes/guild_actions.py, scenes/mentor_actions.py, engine/data_check.py,
  docs/design/48_build_log.md). So the next free fNNN in MAIN is f869 (confirm with the owner/main session that f868 is the one in progress).
- TRIAL: Codex uses cNNN. Highest reservation note in the shared git folder (`git rev-parse --git-common-dir` = C:/Users/tstil/Projects/dnd_ai/.git, from either tree) is `.git/info/c215.md`
  ("c215 · Codex · codex/trial-62 · doc 62 R6 ... Planned test: tools/sim/condition_comparison_c215_test.py"; c100-c215 present, plus c113-c124-starting-gifts.md). Next free = c216.
  The rule, T AGENTS.md:11-26 (M AGENTS.md:13-22 has the same text): "The `cNNN` series is reserved for Codex and other non-Claude agents across all Meravia branches. Claude Code uses `fNNN`." / "Before assigning an ID in a plan,
  check commit subjects across branches, active worktree assignments and the reservation notes in the shared Git directory's `info` folder. Find that directory with `git rev-parse --git-common-dir`." /
  "Reserve the next number after the highest assigned or reserved `cNNN` (the series began at `c100`). Create the `info/cNNN.md` reservation note only if it does not already exist. Record the ID, implementer, branch and intended outcome.
  If another agent claimed it first, recheck the reservations." / test as `tools/sim/<name>_cNNN_test.py`, `(cNNN)` in comments, commit subject `cNNN: <what> (pillar N)`.
  M CLAUDE.md has no cNNN text (grep: only AGENTS.md and the commit e3171af). T's last f-numbered commit subject is f865.

---------------------------------------------------------------------------------------------------------------------------------------

## 10. Tree-wide scan tests this build must run (tools/sim, both trees have all of these; T also has masked_cavalier_play_c122_test.py)

- prepared_470_test: RECORDED ratchet (lines 29-35, 133). Catches a NEW task asked INSIDE a transaction. Asking it outside (asked_outside) keeps it out; do not touch RECORDED.
- owned_state_633_test: every module-level name written after import must be declared in engine/owned.py STATE. Catches any new module-level cache/list/dict the trifle code writes. Keep the code stateless (no module cache of the
  answer); the keyed answers live on the serving (asked.py), not on a module.
- row_keys_622_test: items.yaml (and every authored file) rows built through `yamlio.row`: a mistyped key in the new `trifle` row (or a comma in a description, f622's own fault) fails. Also covers any new row in budget/audit_log through their loaders.
- intent_fields_646_test: every field the interpreter is told to fill for a kind is read by that kind's handler or declared `unread`. pick_up fills `item, count` with `count` unread (engine/actions.py:90 `unread=("count",)`).
  Do not add a field to the pick_up kind; if the handler starts using `count` for "a few pebbles" the declared `unread` count falls and the test (a count only falls) must be lowered, which is a data change in actions.py.
- budget_data_459_test + engine/data_check.py (startup): the three per-task tables (budget.yaml tasks, asked_outside, audit_log.yaml tasks), the code-calls-it/table-has-it match through `task_literals` (the call must use a LITERAL task name
  string); sampling/guard names must be budget tasks. data_check_once_776_test, closing_510_test.
- imports_514_test: "the game imports and passes its startup data check"; no import of the old client's packages. Catches an import a new module adds; keep engine/ imports to what is there.
- fence_476_test / tools/purity.py: applies to the PURE modules (engine modules declared pure: no save, scene, model, clock, uuid). A new engine module that asks the model is not pure; put the ask in scenes/ (inventory_actions.py) or in a non-pure engine module.
- acting_character_630_test / actor_632_test: the multiplayer fences (section 11).
- golden_replay_test, isolation_456_test, layers_517_test, load_and_slow_526_test (rebless skill step 4), fight_fixtures: the data hash (section 7).
- scenery_test, objects_592_test, pickup_goods_677_test, refused_thing_839_test, repair_keeps_843_test (section 6): the behavioural pins.
- gear_clean_test, gear_rolls_test, weapon_onhit_test, sets_test, gear_test, sale_settles_822_test: loops over CATALOG (section 4); slot none is skipped, so they should not move; run `--only` on them because items.yaml changed.
- No "one line per task" test was found.

---------------------------------------------------------------------------------------------------------------------------------------

## 11. Where the acting character matters

- on_pick_up uses the scene's one player, not an id: `self.store.load_place(self.player.location)` (M 396; T 479), `self.pack` = `self.player.character.inventory` (M inventory_actions.py:37-38; T 57-59),
  `self.store.save_player(self.player)` (M 414), `self.coin_word`, `self.minutes`. `self.acting` appears in take_object (M 345, 351; T 417, 423, 427) and T's take_object reads the place by `self.player_of(self.acting).location` (T 402).
  `to_pack` uses `self.pack`, `self.player.location` (M 50; T 79) and T adds `operation.transfer(self.acting, ...)`.
- The rule: docs/design/45_multiplayer_revised.md section 2.1 rule 2 (lines 100-175 of that doc): "New code in scenes/ follows the same rule, as CLAUDE.md has it: it reads `self.player_of(self.acting)`, and where it serves
  anyone else ... it uses that one's id from its first line to its last. Handlers already written keep `self.player`, the facade over the actor's record, until a stage of their own converts them." Rule 3: "What is saved or recorded says
  whose it is" (so `failed(self.acting, ...)` / `refuse` rows carry `of=`); rule 5: no state on a module; rule 8: "The second case is a second character" (the feature's test also pins what a second character gets).
- The fences (tools/sim/acting_character_630_test.py): 133-141 no function that takes `actor_id`/`char_id`/`character_id` reads the scene's player/place/acting id (it asks `player_of` for that id) - on_pick_up takes `(intent, text)` so it is not
  caught, but ANY new helper that takes an id must call `ws.player_of(id)`; 142-143 engine/act.py, ruling.py, targets.py read `ws.player` nowhere; 145-153 `ws.player` reads in engine/ are counted per file and may only fall (a new engine module reading
  `ws.player` fails); 176-211 the exact string "player" outside a fight's side is counted per file and may only fall (`ast.Constant == "player"` exactly, not a substring: prompt prose is fine).
- actor_632_test.py: `ws.player` is a property over the actor (WorldScene.__dict__["player"]); "no rebind of the record can leave one holding the old one" - after a NeedAnswer restart the handler must re-read `self.player_of(self.acting)`
  rather than keep a reference across the restart (asked_operation restores records in place, M world.py:1731-1733, so the same objects stay; the handler re-reads place state each run anyway).
- Practical rule for the build: in the new branch read the place and pack through `self.player_of(self.acting)` (keeping the handler's older lines as they are is allowed), pass `self.acting` to `self.refuse`/`self.failed`, and keep the model
  question's request free of anything but the typed words, the place and the thing.

---------------------------------------------------------------------------------------------------------------------------------------

## Files a builder would have to edit, smallest set

### MAIN (play/faults; f869 if f868 is taken)
1. data/world/items.yaml: one row `trifle` (slot none, base 0, price 0, tags [trifle]) at the END.
2. engine/items.py: `price` (0 for the trifle) and `summary` (a keepsake line).
3. engine/inventory.py: `category` (trifle) and `category_word`; a `make_trifle(name)` constructor beside `make_good` (M 171-173).
4. scenes/inventory_actions.py: `on_pick_up` (the ask before the last branch; keep the item via `to_pack`; the fixed / not here outcomes via `refuse` or `failed`; LLMError falls back to today's scenery narration).
5. scenes/world_prompts.py: SCENERY_PICKUP becomes the question's system/prompt text (or is replaced) and the telling strings.
6. llm/contracts.py: the schema class (a Literal kind, and a name for the thing).
7. data/rules/budget.yaml (tasks row + asked_outside), data/rules/audit_log.yaml (a reason), optionally data/rules/guard.yaml (skip_tasks) and sampling.yaml.
8. simlib.py: nothing required (the `_fill` default answers the first enum value); add `a_<Title>` only if a test needs a given answer.
9. scenes/shop_actions.py: `buys()` False for the trifle (one line, covers every sale path); engine/equipment.py: refuse slot none in `check`; ui/console.py: PACK_GROUPS and `item_rows` value (and the text pane's worth).
10. Tests: tools/sim/<name>_f869_test.py (new), and edits to scenery_test.py, objects_592_test.py:208-211, refused_thing_839_test.py:300-308, pickup_goods_677_test.py (review).
11. Re-stamp after the data edits: data/replay/sessions/*/meta.json (rerun.py --rebless), tools/sim/fixtures/fights headers (fight_fixtures.py --record).

### TRIAL (codex/trial-62; c216)
Same set, at the T lines: data/world/items.yaml; engine/items.py (price 367-381, summary 411-420); engine/inventory.py (category 197-206, category_word 156, make_good 171); scenes/inventory_actions.py (on_pick_up 475-498; to_pack 61-86 already
records `operation.transfer`); scenes/world_prompts.py:128-131; llm/contracts.py; data/rules/budget.yaml (T asked_outside line 27-41), audit_log.yaml, sampling.yaml, guard.yaml:22; scenes/shop_actions.py `buys` 167-169; engine/equipment.py `check` 42-55;
ui/console.py (PACK_GROUPS 849, item_rows 853-865, text pane 935). Extra work only in T: the `_material_object` branch (T 476-478) is before the new code and untouched; engine/outcome_prose.py needs no change (a refused/failed pick-up is seen,
a kept trifle is "held"); more tests mention pick-up (section 6 T extras) and should be run `--only`. Reserve `info/c216.md` in C:/Users/tstil/Projects/dnd_ai/.git/info before planning.
