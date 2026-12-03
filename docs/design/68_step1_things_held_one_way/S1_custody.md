# S1 custody: survey of the containers, moves and records (tree codex/trial-62)

All paths relative to C:/Users/tstil/.codex/worktrees/meravia-trial-62/dnd_ai. Read only; nothing was run. Surveys A and C (docs/design/66_things_taken_and_made/) read first and not redone (survey A section 1 gives the field list in prose, section 5 on_pick_up/on_show/on_give; survey C section 1 on_pick_up, section 5 asking from a handler). Claims dropped as unconfirmable: 0; a few not-read items are listed in the last section.

## 1. core/models.py Item, `origin`, `source`, `quantity`

Class Item at core/models.py:185-206 (line: field):
- 187 uid: str (no default); 188 base: str (no default); 189 name: str (no default)
- 190 rarity: str = "common"; 191 item_level: int = 1; 192 source: str = ""; 193 material: str = ""; 194 gem: str = ""; 195 properties: list[ItemProperty] = []; 196 description: str = ""; 197 title: str = ""; 198 legendary_effect: str = ""
- 199 trait: dict = {}; 200 relic: dict = {}; 201 enchantments: list[Enchantment] = []; 202 good: str = ""; 203 origin: str = ""; 204 quantity: int = 1; 205 reforged: bool = False; 206 spell: dict = {}
Item has no field for a holder, a place, a weight or tags.

### source (core/models.py:192, comment: "your own work" for gear the player crafted)
- WRITES: one place, scenes/inventory_actions.py:1269 `item.source = "your own work"` (craft_gear). Default "" everywhere else (make_good engine/inventory.py:173, items.make, loot).
- READS: one place, engine/world_perks.py:97 `item.source == "your own work" and owns(c, "shaped_to_you")`.
- Values today: "" or "your own work". NOTE other classes also have a `source` field and are not this one: KeyItem.source (core/models.py:220; written at scenes/guild_actions.py:429, 503; read at inventory_actions.py:948) and Companion.source (character/kit.py:148, engine/arcs.py:242, engine/taming.py:72). The many `.source` grep hits are those, memories and effects; I confirmed no other on an Item.

### origin (core/models.py:203, comment: the family of the beast meat came from when the player hunted it, Symbiosis)
- WRITES: scenes/work_actions.py:360 `meat.origin = creature.family if creature else ""` (harvest); scenes/inventory_actions.py:1209 and 1213 (a meal keeps the origin of the first cooked ingredient that has one: `made.origin = origin`).
- READS: scenes/inventory_actions.py:122 (`item.origin and g.kind == "food" ... owns("symbiosis")`), 124 and 128-129 (the gift text, family name), 325 (frugal hands: `used.model_copy(update={"quantity": 1})` instead of make_good when origin is set, so origin survives). engine/inventory.py:239-243 `interchangeable_lots` compares whole dumps minus uid and quantity, so it separates lots by origin.
- Values today: "" or a creature family id (from the bestiary `family`).
- Surprise: `same_stack` (engine/inventory.py:184-185) compares only (base, good, material, rarity), so `inv.add` merges stacks of different origin; `interchangeable_lots` (239) does not.

### quantity (core/models.py:204, default 1)
- WRITES at making: engine/inventory.py:173 make_good(quantity); engine/loot.py:218 `raw.quantity = rng.randint(*F["quantity"])`; scenes/field_actions.py:1182 `raw.quantity = n`; engine/folio_seal.py:88. Changed in place: engine/inventory.py:217 (add merges into a stack), 342 (move_lots splits), 358-360 and 382-386 (take_item, remove_goods), engine/crafting.py:110-112, scenes/inventory_actions.py:327 (frugal use +1).
- READS: engine/inventory.py:190 (label, `x{n}` when > 1), 211-235 (add, fits), 276, 297-308 (plan_lot_move), 375; scenes/inventory_actions.py:68 (to_pack leftover math), 802, 815, 1072; scenes/shop_actions.py:164, 519, 529; engine/quests.py:464; plus shared_support, purchase_writes, folio_seal, custody_return:257, inference_frame:123, shared_road (grep).
- Values: 1 for gear and any non-stacking thing; stack_size is good.stack (goods.yaml), RAW_STACK (10) for raw_material, else 1 (engine/inventory.py:176-181).

## 2. scenes/inventory_actions.py (full quotes)

### to_pack
scenes/inventory_actions.py:61-86
```
61:     def to_pack(self, item: Item, why: str = "") -> Stowed:
62:         """Add to the pack; anything that does not fit is left on the ground here. (f417) It says which, and the turn's record keeps both,
63:         so no passage pockets what lies on the ground: a night's after-fight passage slid an amulet into a pocket a line after the game
64:         had left it on the ground, and the player reached for it later and was told it was not there."""
65:         # (c182) Reference the stacks that actually received the goods, including a partly filled existing stack.
66:         credited = {} if getattr(operation.current(), "purchase_rule", None) else None
67:         leftover = inv.add(self.pack, item, self.pack_slots(), credited=credited)
68:         kept = item if leftover is None else item.model_copy(update={"quantity": item.quantity - leftover.quantity}) \
69:             if leftover.quantity < item.quantity else None
70:         fields = {}
71:         if credited:
72:             kept = item.model_copy(update={"uid": next(iter(credited)), "quantity": sum(credited.values())})
73:             fields = dict(lots=list(credited), quantities=credited)
74:         if kept is not None:
75:             row = ledger.add("gained", item=kept.uid, **fields,
76:                              say=f"{inv.label(kept)} is in the player's pack now.")
77:             operation.transfer(self.acting, "in", inv.label(kept), row)
78:         if leftover:
79:             state = self.store.load_place(self.player.location)
80:             inv.leave_on_ground(state, leftover, self.minutes)
81:             self.store.save_place(state)
82:             console.note(f"No room in your pack, so you leave {inv.label(leftover)} on the ground here.")
83:             ledger.add("left", item=leftover.uid, say=f"{inv.label(leftover)} is LEFT LYING here: there was no room in the player's pack. "
84:                                                        "Never show it taken, pocketed or carried.")
85:             operation.transfer(self.acting, "left", inv.label(leftover))
86:         return Stowed(kept, leftover, tuple(credited or ()))
```

### take_object
scenes/inventory_actions.py:398-429
```
398:     def take_object(self, words: str, text: str, *, bound_ref: str = "") -> bool:
399:         """(f592) A thing lying here (engine/objects.py) picked up: one that names a good becomes that good in the pack; any other is
400:         carried as itself, unless it is too heavy to carry off or the character's hands are full. False when no thing here is meant."""
401:         from engine import objects
402:         here = objects.here(self.store, self.player_of(self.acting).location, self.minutes)
403:         obj = next((e for e in here if e.ref == bound_ref), None) if bound_ref else objects.find(here, words)
404:         if obj is None:
405:             return False
406:         if "physical_item" in obj.data:
407:             from engine import physical_placement
408:             self.refuse_for(self.acting, physical_placement.refusal()["text"], private=True)
409:             return True
410:         good = inv.is_good(obj.name)
411:         if good and good in inv.GOODS:
412:             objects.change(self.store, obj, "gone", self.minutes, "taken into the pack")
413:             self.to_pack(inv.make_good(good))
414:             self.store.save_player(self.player)
415:             self.narrate(f"The player picks up {obj.name}.", text)
416:             return True
417:         why = objects.take(self.store, obj, self.acting, self.minutes)
418:         if why:
419:             self.failed(self.acting, why=why)   # (f839) not got: its mark on the turn's record
420:         if why == "heavy":
421:             self.narrate(f"The player tries to lift {obj.name}, but it is far too heavy to carry off; it stays where it lies.", text)
422:         elif why == "full":
423:             held = ", ".join(o.name for o in objects.carried(self.store, self.acting))
424:             self.narrate(f"The player's hands are already full ({held}); {obj.name} stays where it lies.", text)
425:         else:
426:             row = ledger.add("carried", {"what": obj.name}, ref=obj.ref, say=f"The player carries {obj.name} now, in hand.")
427:             operation.transfer(self.acting, "in", obj.name, row)
428:             self.narrate(f"The player picks up {obj.name} and carries it.", text)
429:         return True
```

### drop_object
scenes/inventory_actions.py:437-449
```
437:     def drop_object(self, words: str, text: str, *, bound_ref: str = "") -> bool:
438:         """(f592) A thing the character carries set down where they stand. False when they carry no such thing."""
439:         from engine import objects
440:         carried = objects.carried(self.store, self.acting)
441:         obj = (next((e for e in carried if e.ref == bound_ref), None) if bound_ref else
442:                self.carried_named(words) or objects.find(carried, words))
443:         if obj is None:
444:             return False
445:         objects.drop(self.store, obj, self.player.location, self.minutes)
446:         operation.transfer(self.acting, "out", obj.name)
447:         ledger.add("left", {"what": obj.name}, ref=obj.ref, say=f"{obj.name} lies here now, set down by the player.")
448:         self.narrate(f"The player sets down {obj.name} and leaves it here.", text)
449:         return True
```

### on_drop
scenes/inventory_actions.py:451-473
```
451:     def on_drop(self, intent, text: str) -> None:
452:         if self.refuse_key(intent.item or text, "drop"):
453:             return
454:         if ref := getattr(intent, "_material_object", None):
455:             self.drop_object(intent.item, text, bound_ref=ref)
456:             return
457:         if self.carried_named(intent.item or text) is not None:       # (f592) a thing in hand named in full comes before the pack's
458:             self.drop_object(intent.item or text, text)
459:             return
460:         item = inv.take(self.pack, intent.item or text, max(1, intent.count))
461:         if not item and self.drop_object(intent.item or text, text):
462:             return
463:         if not item:
464:             self.refuse("You aren't carrying that.")
465:             return
466:         state = self.store.load_place(self.player.location)
467:         inv.leave_on_ground(state, item, self.minutes)
468:         operation.transfer(self.acting, "out", inv.label(item))
469:         self.salvage(item)
470:         self.store.save_place(state)
471:         self.store.save_player(self.player)
472:         console.ledger(f"Left here: {inv.label(item)}. Items left behind vanish after {R['ground_days']} days.")
473:         self.narrate(f"The player sets down {inv.label(item)} and leaves it here.", text)
```

### on_show
scenes/inventory_actions.py:275-289
```
275:     def on_show(self, intent, text: str) -> None:
276:         npc = next((n for n in self.present if n.id == intent.target), None) or self.partner
277:         key = self.find_key(intent.item or text)
278:         thing = (f"{key.name} ({key.description})" if key else
279:                  (lambda i: f"{items.display_name(i)} ({items.summary(i)})" if i else "")(inv.find(self.pack, intent.item or text)))
280:         if not thing:
281:             self.refuse("You don't have that to show.")
282:             return
283:         if not npc or npc not in self.present:
284:             self.narrate(f"The player takes out {thing} and looks it over.", text)
285:             return
286:         intent.target = npc.id
287:         intent.speech = (intent.speech.strip() + " " if intent.speech.strip() else "") + f"[They show you {thing}.]"
288:         self.on_talk(intent, text)
289: 
```

### give_goods
scenes/inventory_actions.py:1044-1083
```
1044:     def give_goods(self, intent, text: str, npc, *, held=None, confirmed=False) -> None:
1045:         """An ordinary gift transfers custody before the recipient answers."""
1046:         who = self.acting
1047:         player = self.player_of(who)
1048:         pack = player.character.inventory
1049:         bound = held is not None
1050:         n = intent.count if bound else self.how_many(intent)
1051:         if held is None:
1052:             held = inv.find(pack, intent.item or text, unambiguous=True)
1053:         if held is None:
1054:             self.refuse("Kept." if inv.find(pack, intent.item or text) else "You aren't carrying that.")
1055:             return
1056:         if not bound and not confirmed:
1057:             from scenes import custody_give
1058:             if not custody_give.authorized(self, self.last_text or text, npc, items.display_name(held), n):
1059:                 self.refuse("Kept.")
1060:                 return
1061:         moved = inv.move_lots(pack, npc.possessions, held.uid, n, R["pack_slots"])
1062:         if not moved:
1063:             self.refuse("Kept.", needed_by_rest=False if getattr(intent, "_compound", None) else None)
1064:             return
1065:         # (c169) The recipient's memory and next action must refer to the same physical gift.
1066:         npc.possession_givers.update({lot.uid: who for lot in moved})
1067:         if who not in npc.known_givers:
1068:             npc.known_givers.append(who)
1069:         self.store.save_npc(npc)
1070:         self.store.save_player(player)
1071:         from engine.domain_events import Gift
1072:         n = sum(lot.quantity for lot in moved)
1073:         item = moved[0].model_copy(update={"quantity": n})
1074:         operation.transfer(who, "out", inv.label(item))
1075:         self.notice(Gift(minute=self.minutes, place=player.location, witnesses=(npc.id,), npc=npc.id, name=npc.label(who),
1076:                          item=self.counted(item, n), count=n), npc)
1077:         if getattr(intent, "_compound", None):
1078:             ledger.add("given", of=who, to=npc.id, item=item.uid, count=n, lots=[i.uid for i in moved],
1079:                        say=f"The player gave {self.counted(item, n)} to {npc.label(who)}.", told=True)
1080:         console.ledger(f"Gave {inv.label(item)} to {npc.label(who)}.")
1081:         intent.target = npc.id
1082:         intent.speech = (intent.speech.strip() + " " if intent.speech.strip() else "") + f"[They hand you {self.counted(item, n)}, asking nothing for it.]"
1083:         self.on_talk(intent, text)
```

### on_give: finds the person and the thing (the function is 866-961; quoted trimmed to the finding lines)
scenes/inventory_actions.py:917-931
```
917:         hire = self.hire_by_id(intent.target) if str(intent.target).startswith("hire:") else None
918:         if hire is None and not any(n.id == intent.target for n in self.present):
919:             hire = self.hire_named(text)
920:         if hire is not None and self.player.party_mode == "with":
921:             if not self.contract_asks(intent, text, f"hire:{hire['id']}", hire["name"]):
922:                 self.give_to_hire(hire, intent, text)             # (f420) a companion is someone to give to as well
923:             return
924:         npc = next((n for n in self.present if n.id == intent.target), None) or \
925:             (self.partner if self.partner in self.present else None)
926:         if not npc:
927:             key = self.find_key(intent.item or text)
928:             if key and key.for_whom:
929:                 npc = next((n for n in self.present if self.meant_for(n, key, self.acting)), None)
930:         if not npc or npc not in self.present:
931:             self.refuse("There's no one here to give that to.")
```
... (lines 932-960: the key-item branch: `key = None if inv.find(self.pack, intent.item or text) else self.find_key(...)` at 937, delivered or turned into a `show` at 938-941; coin by word at 934-935) ...
scenes/inventory_actions.py:961-961
```
961:             self.give_goods(intent, text, npc, confirmed=confirmed_use)
```
The compound branch (866-893) takes the held thing from `custody_give.live(self, intent)` (scenes/custody_give.py, not read); the `_merchant_gift` branch (896-905) takes it from the actor's inventory by `gift.uid`. In give_goods the thing is found by `inv.find(pack, intent.item or text, unambiguous=True)` at 1052 unless `held` is passed in.

### find_key (the key-item finder used by on_show, on_give, on_discard)
scenes/inventory_actions.py:134-141
```
134:     def find_key(self, name: str) -> KeyItem | None:
135:         words = [w.rstrip("s") for w in name.lower().split() if w not in ("the", "my", "a", "an", "of")]
136:         best, score = None, 0
137:         for k in self.player.character.key_items:
138:             hit = sum(1 for w in words if w and w in k.name.lower())
139:             if hit > score:
140:                 best, score = k, hit
141:         return best
```

### on_use: finds, and refuses
scenes/inventory_actions.py:293-297
```
293:         player = self.player_of(self.acting)
294:         pack = player.character.inventory
295:         returned = getattr(intent, "_compound_returned_lots", None)
296:         item = (next((i for uid in returned for i in pack if i.uid == uid), None) if returned is not None
297:                 else inv.find(pack, intent.item or text))
```
scenes/inventory_actions.py:308-310
```
308:             console.action_result(facts={"item": item.uid if item else None, "consumer": None, "consumed": False})
309:             self.refuse("You have nothing like that you can use." if not item else f"{items.display_name(item)} can't be used like that.")
310:             return
```
scenes/inventory_actions.py:317-319
```
317:         if used is None:
318:             self.refuse("You have nothing like that you can use.")
319:             return
```

### on_store: finds, refuses
scenes/inventory_actions.py:1086-1094
```
1086:         if self.refuse_key(intent.item or text, "store"):
1087:             return
1088:         if not self.can_store():
1089:             self.refuse("There's no item box here.")
1090:             return
1091:         item = inv.take(self.pack, intent.item or text, max(1, intent.count or 99))
1092:         if not item:
1093:             self.refuse("You aren't carrying that.")
1094:             return
```

### on_retrieve: finds, refuses
scenes/inventory_actions.py:1103-1113
```
1103:         held = inv.find(self.pack, intent.item or text) if (intent.item or "").strip() else None
1104:         if held is not None and not inv.find(self.player.stash, intent.item or text):
1105:             console.note(f"{cap_first(inv.label(held))} is already in your pack.")     # (f429) "I pocket the wand" just picked up: a yes
1106:             return
1107:         if not self.can_store():
1108:             self.refuse("There's no item box here.")
1109:             return
1110:         item = inv.take(self.player.stash, intent.item or text, max(1, intent.count or 99))
1111:         if not item:
1112:             self.refuse("That isn't in your item box.")
1113:             return
```

### on_discard: finds, refuses
scenes/inventory_actions.py:239-248
```
239:     def on_discard(self, intent, text: str) -> None:
240:         key = self.find_key(intent.item or text)
241:         if not key:
242:             if inv.find(self.pack, intent.item or text) or self.carried_named(intent.item or text) is not None \
243:                     or self.drop_object(intent.item or text, text):
244:                 if inv.find(self.pack, intent.item or text) or self.carried_named(intent.item or text) is not None:
245:                     self.on_drop(intent, text)
246:                 return
247:             self.refuse("You don't have that.")
248:             return
```

Surprise: the moves use different primitives. on_store (1092, 1095) and on_retrieve (1110) use `inv.take`/`inv.add` between `self.pack` and `self.player.stash`; give_goods uses `inv.move_lots` (1061); on_drop uses `inv.take` then `inv.leave_on_ground` (458, 466); take_object makes an Item via `inv.make_good` or sets an object's state (415-417). Only to_pack and give_goods write `operation.transfer`; store and retrieve write none.

## 3. engine/inventory.py (signature, what it does)

- `add(bag, item, capacity, *, credited=None) -> Item | None  (209-228)`: puts an item or stack in a bag: merges into same_stack stacks that have room (only when stack_size > 1), then appends copies with a FRESH uid (`streams.new_id(10)`, 222-223, even for a non-stacking thing) while len(bag) < capacity; returns the leftover Item (quantity = what did not fit) or None. `credited` collects {uid: amount} received.
- `take(bag, name, count=1) -> Item | None  (268-271)`: find(bag, name) then take_item; removes up to count across stacks and returns the removed Item.
- `find(bag, name, *, unambiguous=False) -> Item | None  (246-259)`: best word-overlap match against `display_name good material base-name` (one shared word counts); with unambiguous=True returns None when two non-interchangeable items tie.
- `pick_up(state, name, now) -> Item | None  (425-438)`: finds the named Item among the place's `ground` rows with `find`, removes that row, returns the Item (Items only; objects are not here).
- `leave_on_ground(state, item, now) -> None  (420-422)`: first drops expired rows (ground_items), then appends `{"item": item.model_dump(), "minute": now}` to `state.ground`. The caller saves the place.
- `ground_items(state, now) -> list[Item]  (413-417)`: rewrites state.ground without rows older than RULES["ground_days"]*1440 minutes (3 days, data/rules/inventory.yaml:5) and returns the rest as Items. It writes to the state passed.
- `move_lots(source, destination, uid, count, capacity, *, eligible_uids=None) -> list[Item]  (320-344)`: plan_lot_move, then moves the exact quantity between two bags keeping provenance: a whole lot keeps its uid, a part gets a new uid via model_copy(deep=True); returns the moved lots, [] when nothing changed.
- `plan_lot_move(source, destination, uid, count, capacity, *, eligible_uids=None) -> tuple[str, list[tuple[Item,int]]]  (284-317)`: changes nothing; returns ("unavailable"|"capacity"|"ready", plan). Unavailable: same bag, count not a positive int, duplicate uids across the two bags, uid not among eligible lots, a good not in GOODS, a non-stacking item whose quantity != 1, or not enough quantity. Capacity: len(destination)+len(plan) > capacity.
- `make_good(good_id, quantity=1) -> Item  (171-173)`: Item(uid=new_id(10), base="goods", name=g.name, good=good_id, quantity=quantity).
- `stack_size(item) -> int  (176-181)`: GOODS[good].stack if item.good; RAW_STACK if base == raw_material; else 1.
- `same_stack(a, b) -> bool  (184-185)`: stack_size(a) > 1 and (base, good, material, rarity) equal.
- `label(item) -> str  (188-190)`: display name, plus ` xN` when quantity > 1.
- `take_item(bag, first, count=1, *, exact=False) -> Item | None  (347-364)`: the removal half of take for an Item already found: exact=True goes through move_lots(bag, [], uid, count, 1); otherwise a non-stacking one is removed whole, a stackable is drawn down across same_stack stacks.
- A function that splits a stack: none has that name. A stack is split in three places: `add` (222-223, copy with new uid and quantity=moved), `move_lots` (333-337, `lot.model_copy(deep=True, update={"uid": new_uid, "quantity": amount})`, then `lot.quantity -= amount` at 342), and `take_item` (354-364, reduces `have.quantity` and returns `first.model_copy(update={"quantity": got})` with the SAME uid as `first`).
- Surprise: two split rules exist (take_item keeps the source stack's uid on the copy it returns; move_lots gives a part a fresh uid).

## 4. engine/objects.py (signature, one line)

- `make(store, place, name, what="", made_by="ruled", minute=0, part="", owner="", mark="") -> Entity  (101-124)`: creates an Entity kind object with ref `object:<place>:<slug>` (:2, :3 on repeat), state `here`, name = name_of(name), data {what, tags, made_by, part, touched, how, mark}; then `trim`; returns the entity.
- `here(store, place, now=None) -> list[Entity]  (208-211)`: objects in state here or broken (LYING) at the place; with `now`, leaves out faded ones.
- `carried(store, cid) -> list[Entity]  (221-223)`: `find_entities(kind="object", state="carried", owner=cid)`.
- `within_reach(ws, actor_id)  (214-218)`: `here(...)` at the actor's location, filtered by physical position only when the object has a `physical_item` (pilot).
- `find(things, phrase)  (226-237)`: best match: 3 points per phrase word in the name plus 1 per word only in `what`; needs score >= 3; returns the entity or None.
- `take(store, e, cid, minute) -> str  (240-256)`: 'heavy' if tagged heavy, 'full' if the character already carries O["carried_most"] (4), else displaces, unmarks, sets e.owner = cid, touched, `entities.move(... "carried")`, returns ''. It does NOT change e.place.
- `drop(store, e, place, minute) -> None  (259-272)`: sets owner "" and place, touched, moves state to `here` (or `broken` if conditioned), then `trim`.
- `change(store, e, to, minute, why="", *, actor_id="", effect="")  (275-304)`: moves the state along the lifecycle (ValueError for `carried` or an illegal move); on a final state (destroyed, gone) deletes the row.
- `lying_unmarked(store, place, now=None, *, viewer=None) -> list[str]  (158-180)`: text lines for the things lying here whose mark is not among the place's marks (`name (condition): what`), as the narrator and reader are given them.
- `trim(store, place, minute) -> int  (307-317)`: removes unowned, unauthored things past fade_days (30), then the oldest past per_place (6), via change(..., "gone", "faded"); returns how many.
- `name_of(name) -> str  (91-94)`: "the " + the name with leading count or article words removed; "the thing" if empty.
- `tags_for(name, what="") -> list[str]  (82-85)`: tag names (objects.yaml tags) whose word lists meet the words of `name what`.

## 5. engine/operation.py transfer

engine/operation.py:188-191
```
188: def transfer(actor_id: str, flow: str, name: str, row: dict | None = None) -> None:
189:     op = current()
190:     if op is not None:
191:         op.transfers.append((actor_id, flow, name, row))
```
- Records: appends a tuple `(actor_id, flow, name, row)` to `op.transfers` of the operation open now on this thread (`current()`, 229-234); nothing if none is open. `flow` values in use: "in", "out", "left". `row` is the ledger row or None.
- Where it lives: the field `Operation.transfers: list` (engine/operation.py:50, comment: "(c102) actual transfers in this operation, for its turn's narration only"). It is NOT in `Operation.record()` (operation.py:80-91; no transfers), so it is not saved.
- How long: the Operation object's life; the scene keeps the committed operations of the line being played in `ws.line_ops` (scenes/world.py:131, appended at 1852) until the line ends. Not kept across lines or loads.
- Readers: one, engine/outcome_prose.py:148-157 (`for who, flow, what, row in op.transfers` over `[*ws.line_ops, operation.current()]`): only the actor's; flow "left" is counted as an "in" denial (153); other flows go to `succeeded`, which cancels a matching failed or refused row (158-159); a row without `told` becomes an untold fact (155-156). Its output feeds the narrator check at scenes/world.py:493 and 4648. (grep of `.transfers` outside tools/sim: nothing else; tools/transfer_shadow.py reads npc.possessions, not this.)
- Callers (every `operation.transfer(` site): inventory_actions.py:77 (in), 85 (left), 427 (in, object), 446 (out, object), 468 (out, on_drop), 814 (out, give to hire), 945 (out, key item), 1074 (out, give_goods); law_actions.py:200 (in, theft); shop_actions.py:528 (out, sale); physical_placement.py:384 (in), 392 (out); deed_marks.py:180 (out). Not called by: inv.add itself, store, retrieve, equip, craft, forage, harvest.
- Other functions of the module that record something about a step (one line each):
  - `did(what)  (180-185)`: appends what the step did, in the player's terms, to `op.did` (what a line that stood in part names).
  - `touched(who, change)  (194-198)`: appends (person id, change) to `op.changed`, what an act's ruling wrote, for the law; not saved.
  - `not_done(why)  (201-205)`: sets `op.undone` once: the step was not done though nothing refused it; not saved.
  - `spoke(said)  (208-214)`: sets `op.unsaid` = whether the step said anything aloud; returns `said`.
  - `stood(op=None)  (223-226)`: reads: true when no `undone` and no `refused` row in `op.rows`.
  - `note_legacy(task)  (132-139)`: records the name of a model task asked while an operation is open (the prepared_470 ratchet).
  - `present(op_id, how)  (148-152)`: records that an operation's outcome reached the page (shown, stand_in, recovered); capped PRESENTED_KEEP 400.
- Also: `ledger.add` appends each row to `op.rows` (engine/ledger.py:100-104), and `op.rows` IS saved in `record()` (operation.py:80-83) into kv row `operations` (storage/campaign.py:935-945), last 200 operations (data/rules/budget.yaml:19).

## 6. The ledger (engine/ledger.py, 175 lines)

- Module: engine/ledger.py (`from engine import ledger`).
engine/ledger.py:87-105
```
87: def add(kind: str, facts: dict | None = None, **fields) -> dict:
88:     """A row of the turn's record. (f462) `facts` are the labels a stand-in line is filled from when the row's telling cannot be written
89:     (engine/failures.py stood_lines: what, who, amount), never ids; and when an operation is open (engine/operation.py) the row carries
90:     its id and the operation keeps the row, so a rollback of that one operation takes back its rows alone (rollback_op)."""
91:     if kind not in KINDS:
92:         raise ValueError(f"ledger row of an undeclared kind: {kind}")
93:     row = {"kind": kind, **fields}
94:     if facts:
95:         row["facts"] = {k: str(v) for k, v in facts.items() if v not in (None, "")}
96:     from engine import operation
97:     op = operation.current()
98:     if op is not None:
99:         row["op"] = op.id
100:         op.rows.append(row)
101:     mine = actor.registers()
102:     mine.rows.append(row)
103:     mine.totals[kind] += 1
104:     return row
105: 
```
- Shape of a row: a dict `{"kind": kind, **fields}` plus `"facts"` (labels only, values stringified, empties dropped) when given, plus `"op"` = the open operation's id when one is open (ledger.py:96-103). Fields are free per call; the ones with meaning: `say` (the line the narrator is told), `of` (character id), `visible_to` (list of `character:<id>`), `passage_only`, `told`, `step`, `what`, `why`, `after`, `item`/`lots`/`count`, `ref`.
- Where stored: in the turn's registers (engine/actor.py `rows`, `last`, `totals`): `begin()` (49) clears, `end()` (53-59) moves rows to `last()` (61). Rows live one turn (module docstring, ledger.py:17). Persistence: only through the operation's record: `op.rows` is saved by `commit_operation` (storage/campaign.py:935) into kv `operations`, last 200 operations.
- Marked as told: `told(but=())` (ledger.py:132-143) returns the `say` of every row with `say` and no `told`, and sets `r["told"] = True` on each (a second passage in the turn does not tell it again; kinds in `but` are marked told and not returned). `untold()` (158) and `untold_deeds()` (163) read without marking. `decided(viewer)` (169-172) returns every `say` regardless of told, filtered by `visible_to`. `untell(found)` (150-155) un-marks rows told by a rolled-back operation. `mark_wait_shown(row)` (119-124) sets told for a wait row. A row with no `say` is never handed to the narrator.
- Rollback: `rollback()` (ledger.py:79-85) and `rollback_op(op_id)` (107-112) remove rows and decrement totals.
- Declared kinds (ledger.py:23-47; `add` raises ValueError for any other): made, refused, failed, not_done, changed, moved, found, closed, hurt, end, tended, took, gained, arrived, happened, carried, left, paid, given, received, departed, worked, gathered, ended.
- Kinds in use, one example call site and its `say` text (grep of `ledger.add(`):
  - made: engine/ruling.py:311; say: `{obj.name} is here: {n.what}` plus `, {came}` (the where)
  - refused: scenes/world.py:2867; say: `NOT DONE, never show it done: {what} ({reason}).`
  - failed: scenes/world.py:2897; say: no `say` (told by its handler); fields step, what, why, after, of
  - not_done: scenes/compound_turn.py:181; say: no `say` in that call (fields steps, visible_to); compound_turn.py:189 gives `say=fact`
  - changed: engine/features.py:240; say: `say=said` (the feature's change line)
  - moved: scenes/part_actions.py:787; say: `The player is now at {e.name}, within {self.place.name}.`
  - found: scenes/part_actions.py:936; say: `The player gathers {inventory.label(item)} at {e.name}.`
  - closed: scenes/part_actions.py:769; say: `say=why`
  - hurt: scenes/part_actions.py:822; say: `The player is caught by {hazard} and hurt ({lost} health).`
  - end: scenes/part_actions.py:846; say: `There is no way further in than {where}.`
  - tended: scenes/party_actions.py:1192; say: `After the fight, {healer['name']} tended the player's wounds` ...
  - took: scenes/guild_actions.py:846; say: `The player has taken on {npc}'s request, '{title}'. It is theirs now.`
  - gained: scenes/inventory_actions.py:75; say: `{inv.label(kept)} is in the player's pack now.`
  - arrived: scenes/world.py:5991; say: `say.format(label=...)`, of=who; engine/court.py:137 and matters.py:370 carry facts only
  - happened: engine/matters.py:303; say: facts only (title); most `happened` rows carry no say, e.g. scenes/world.py:5539
  - carried: scenes/inventory_actions.py:426; say: `The player carries {obj.name} now, in hand.`
  - left: scenes/inventory_actions.py:447; say: `{obj.name} lies here now, set down by the player.` (and :83 `... is LEFT LYING here: there was no room in the player's pack. Never show it taken, pocketed or carried.`)
  - paid / received: engine/purse.py:165 (`ledger.add(kind, facts, amount=..., why=..., of=...)`, kind chosen from a table); say: say from the data's `say` in/out table `.format(amount, why, who)` (purse.py:152-155); purse.yaml not opened
  - given: scenes/inventory_actions.py:1078 (also 816); say: `The player gave {counted} to {npc}.` with told=True (only when `_compound`)
  - departed: scenes/road_actions.py:760; say: `The player walked on past {aid['name']}, who needed help ({need}), ...`
  - Declared with no `ledger.add("...")` call found by grep: worked, gathered, ended. A kind passed by variable was searched only at engine/purse.py:165.

## 7. Refusals, console, told

### scenes/world.py refuse, refuse_for, failed (in full)
scenes/world.py:2851-2856
```
2851:     def refuse(self, say: str, needed_by_rest: bool | None = None) -> None:
2852:         """(f416) The game says no to a step. The player reads why; the turn's record keeps what did not happen, so the passage that tells
2853:         the rest of the line never shows it done (a whetstone the player did not have rasped along their blade, a dungeon they were not
2854:         at was walked into); the refusal log keeps it, so the night's count of refusals is every one the page shows; and the steps after
2855:         it are not done only when they rest on this one (engine/actions.py needed_by_rest), unless the handler says otherwise."""
2856:         self.refuse_for(self.acting, say, needed_by_rest)
```
scenes/world.py:2858-2882
```
2858:     def refuse_for(self, actor_id: str, say: str, needed_by_rest: bool | None = None, shown: bool = True, *, private: bool = False) -> None:
2859:         """(f839) refuse() for this character's step: its row keeps what the step was after and whose it was (engine/act.py reads them);
2860:         `shown` False when the page has already been told why, so the reason is not read twice: a ledger row alone, never the refusal log
2861:         (which keeps the refusals the page shows)."""
2862:         from engine import actions, refusals
2863:         st = self.step
2864:         kind = getattr(st, "kind", "") if st is not None else ""
2865:         what = (getattr(st, "summary", "") or "").strip() if st is not None else ""
2866:         reason = hygiene.undash(" ".join(say.split())).rstrip(".")
2867:         ledger.add("refused", step=kind, what=what, why=reason, after=self.after_of(st), of=actor_id,
2868:                    **({"visible_to": [f"character:{actor_id}"]} if private or getattr(st, "_compound", None) else {}),
2869:                    say=(f"NOT DONE, never show it done: {what} ({reason})." if what else f"NOT DONE, never show it done: {reason}."))
2870:         if shown:
2871:             console.note(say)
2872:             refusals.note("refused", self.last_text or "", f"{kind or 'outside a plan'}: {reason}", self.player_of(actor_id).location,
2873:                           self.store.meta.turn)
2874:         if needed_by_rest is None:
2875:             needed_by_rest = False if getattr(st, "_compound", None) else (actions.BY_KIND[kind].needed_by_rest if kind in actions.BY_KIND else True)
2876:         plan = list(self.plan_now or ())
2877:         after = plan[plan.index(st) + 1:] if st is not None and any(p is st for p in plan) else []
2878:         if needed_by_rest and kind == "pick_up" and after and all(a.kind in self.WALKS for a in after):
2879:             needed_by_rest = False                      # (f662) a walk on never needs a thing not picked up
2880:         if needed_by_rest:
2881:             self.halted = True
2882: 
```
scenes/world.py:2892-2898
```
2892:     def failed(self, actor_id: str, step=None, after: dict | None = None, why: str = "") -> None:
2893:         """(f839) This character's step tried for a thing and did not get it, with no refusal: its mark on the turn's record beside
2894:         refuse_for's, with what it was after. No telling of its own: the handler that ran it has told it. `step`: the live one when
2895:         not given."""
2896:         st = step if step is not None else self.step
2897:         ledger.add("failed", step=getattr(st, "kind", "") if st is not None else "",
2898:                    what=(getattr(st, "summary", "") or "").strip() if st is not None else "", why=why,
```
### ui/console.py
- `console.note(message)` (ui/console.py:475-477, `@_out`): `with kind("note"): print(f"\n[{message}]")`. A bracketed line in the main column; the GUI shows kind "note" as a plain line with the brackets stripped (ui/gui/web/app.js:100). `refuse_for` shows its refusal this way (world.py:2872). Under an operation, console output is held until commit (operation.py `held`, 46).
- `console.ledger(message)` (ui/console.py:496-500, `@_out`): `with kind("ledger"): print(f"  . {message}")` (the source prints a middle dot). Docstring: a mechanical fact (coins, a contract's state, a thing taken, a check's result) kept out of the story's column; the terminal shows it small, the GUI folds it into the ticker under the status strip until the next line is typed (app.js:159 `tickerAdd`).
- Difference from narrated prose: `console.narrate(text)` (ui/console.py:421-426) prints wrapped paragraphs under kind "narration". note and ledger are other kinds: fixed engine text, not model text, not checked by llm/contracts.py, and not in `recent_narration` (the narrator's memory is only `remember_narration`, world.py:381-389). Neither call writes a ledger row; the ledger row is the separate `ledger.add` a handler also makes.
### engine/told.py say
engine/told.py:12-17
```
12: def say(kind: str, n: int = 0, **facts) -> str:
13:     """One line of this kind, the n-th of its lines (round, turn or minute: any count that moves), with the facts in it."""
14:     lines = T[kind]
15:     s = lines[n % len(lines)].format(**facts)
16:     return s[:1].upper() + s[1:]
17: 
```
- Choice among several lines: `lines[n % len(lines)]`, no die. `n` is a count the caller passes (turn, round or minute): scenes/inventory_actions.py:489 `told.say("none_here", self.store.meta.turn, thing=inv.good_name(good))`. Default n=0 picks the first line. `.format(**facts)` fills the facts; the first letter is capitalised. Start-up check `told.problems` (told.py:24-37): each kind a non-empty list of strings, no long dash, bands rise to 100 for `flight_words`.
- data/rules/told.yaml, two entries (shape: a key, a comment, a list of lines with `{fact}` slots):
data/rules/told.yaml:46-49
```
46: lacks_good:          # (f706) an act that needs a catalogued good the character does not carry (Q34: goods are carried)
47:   - "You have no {thing} with you."
48:   - "That needs {thing}, and you carry none."
49:   - "Without {thing} in your pack, that cannot be done."
```
data/rules/told.yaml:66-69
```
66: none_here:           # (f677) one of the game's own goods taken up where none lies
67:   - "No {thing} lies here to take."
68:   - "There is no {thing} here for the taking."
69:   - "You find no {thing} here to pick up."
```

## 8. NPC possessions, stash, find_key, KeyItem

- Model field: `NPC.possessions: list[Item] = Field(default_factory=list, exclude_if=lambda bag: not bag)` at npc/models.py:147, with `possession_givers: dict[str, str]` (item uid -> giving character id, 148) and `known_givers: list[str]` (149). Stored in the NPC's `json` column of the `npcs` table (`store.save_npc`, storage/campaign.py:1218-1222); the exclude_if keeps empty ones out of the dump.
- Readers and writers of `possessions` (grep, non-test): scenes/inventory_actions.py:1061 (give_goods writes via move_lots); scenes/custody_give.py:128 (destination for authorising a give); scenes/custody_return.py:230 (lots this actor gave), 304 (plan_lot_move back), 336-337 (move_lots back to the player); tools/transfer_shadow.py:64-65 (a shadow checker). The interpreter reads only `known_givers` and `possession_givers` (scenes/world.py:4891-4892) to add one instruction line; no prompt lists the possessions themselves (grep found no other reader).
- Stash (the item box): `PlayerState.stash: list[Item] = []` at storage/campaign.py:95, per player; cap `R["stash_slots"]` 40 plus a property bonus (inventory_actions.py:94-95 `stash_cap`; data/rules/inventory.yaml:4); reachable where `can_store()` (inventory_actions.py:97-100). Pane: scenes/world.py:4373-4379; the interpreter's `stash_all` at 4846 (labels, only when the box is reachable).
- find_key: scenes/inventory_actions.py:134-141 (quoted in section 2). Word overlap on `k.name` over `self.player.character.key_items` (self.player, not self.acting); the best hit count wins.
- KeyItem (core/models.py:214-223): id: str; name: str; description: str = ""; kind: Literal["key","quest"] = "key"; source: str = "" (who gave it or where from); day: int = 0; for_whom: str = "" (quest items: who it is meant to reach); opens: str = "" (a key: id of the lock it opens). Held in `Character.key_items`; docstring: takes no pack slot, can't be sold or dropped, survives death.

## 9. Kept rulings (the reuse rule)

- Store: kv table row `act_rulings` of the campaign save (storage/campaign.py:601-606 `load_act_rulings` / `save_act_rulings`; `_kv`/`_put` at 474-486 read and write `kv(key, json)`). Value: `{character_id: [row, ...]}`. Only engine/act.py reads and writes it; engine/ruling.py keeps no ruling (grep).
- Row shape (engine/act.py:439-442 in `keep`): `{"key": ruled_key, "place": place id, "means": sha1[:12] of the sorted means, "scene": sha1[:12] of the time-of-day period and the objects lying here with their state, "read": {target ref: state}, "minute": now, "used": now, "ruling": the ActRuling dump with every target code replaced by "@<ref>"}`. `key` = `words_key(text)` (lower-cased words minus filler), plus `|<sha1[:12]>` of the block of earlier steps not done (when any), plus road or offered-need hashes (act.py:331-345).
- Caps and window: data/rules/act.yaml:8-10 `kept: {per_character: 64, days: 60}`. `keep` drops rows unused for 60 days (`now - used < days*1440`, act.py:440), replaces the row with the same key and place, and keeps the last 64 per character (443). `use` (421-429) resets `used` when a kept ruling stands again. Checked at act.py:693-697.
- A no is kept: `keep` is called at act.py:866-867 BEFORE the `if not v.ok` branch (870).
- Reader: `kept(...)` called once, engine/act.py:788 in `act()`; a hit skips the model call (`fresh = r is None`, 789-791).
The lookup:
engine/act.py:403-419
```
403: def kept(ws, actor_id: str, T, text: str, *, key=None):
404:     """The ruling this character was given for the same act here, if all it read is as it was; else None. Reads only: the act that
405:     stands on it marks it used (use)."""
406:     rows = ws.store.load_act_rulings().get(actor_id) or []
407:     key = ruled_key(ws, actor_id, text) if key is None else key
408:     place, m, scene = ws.player_of(actor_id).location, _means_key(ws, actor_id), _scene_key(ws, actor_id, T)
409:     states = {t.ref: t.state for t in T.rows}
410:     for row in reversed(rows):
411:         if (row["key"], row["place"], row["means"], row["scene"]) != (key, place, m, scene):
412:             continue
413:         if any(ref not in states or states[ref] != st for ref, st in row["read"].items()):
414:             continue
415:         r = _from_refs(row["ruling"], T, context(ws, T))
416:         if r is not None:
417:             return r
418:     return None
419: 
```
The save:
engine/act.py:432-444
```
432: def keep(ws, actor_id: str, T, text: str, r, *, key=None) -> None:
433:     """Keep a ruling for this character with all it read, in place of an older one for the same act here; past per_character, or
434:     after days unused, the oldest go."""
435:     data = ws.store.load_act_rulings()
436:     key = ruled_key(ws, actor_id, text) if key is None else key
437:     place, now = ws.player_of(actor_id).location, int(ws.minutes)
438:     read = {T.get(c).ref: T.get(c).state for c in _named(r) if T.get(c)}
439:     rows = [x for x in data.get(actor_id) or [] if not (x["key"] == key and x["place"] == place)
440:             and now - int(x.get("used", x["minute"])) < int(A["kept"]["days"]) * 1440]
441:     rows.append({"key": key, "place": place, "means": _means_key(ws, actor_id), "scene": _scene_key(ws, actor_id, T), "read": read,
442:                  "minute": now, "used": now, "ruling": _to_refs(r, T)})
443:     data[actor_id] = rows[-int(A["kept"]["per_character"]):]
444:     ws.store.save_act_rulings(data)
```
Note: a hit needs each recorded target ref to still exist in the same state (act.py:412-413) and the same `scene` key, which includes the state of every object lying here, so a new object lying at the place changes the key and the ruling is asked again.

## 10. Passages kept

The two sites the prompt names (in this tree: scenes/world.py:381-389 and storage/campaign.py:1109-1119):
scenes/world.py:381-389
```
381:     def remember_narration(self, text: str, shown: dict | None = None) -> None:
382:         """Keep what the model should remember, and what the player saw (as pieces, so a reload draws it the same way)."""
383:         from engine import hygiene
384:         text = hygiene.undash(hygiene.unstage(hygiene.unnote(text)))   # (f396) what the narrator is shown of itself carries no dashes to copy; (f404) no notes; (f449) no stage directions
385:         if shown:
386:             shown = {k: hygiene.undash(hygiene.unstage(hygiene.unnote(v))) if k in ("text", "before", "after") and isinstance(v, str) else v for k, v in shown.items()}
387:         if text.strip():
388:             self.recent_narration = (self.recent_narration + [text])[-6:]
389:             self.store.save_story(self.recent_narration, shown or {"type": "narration", "text": text})
```
storage/campaign.py:1109-1119
```
1109:     def save_story(self, recent: list[str], shown: dict) -> None:
1110:         self._put(self.character_key("story"), json.dumps({"recent": recent, "shown": shown}))
1111: 
1112:     def load_story(self) -> tuple[list[str], dict]:
1113:         try:
1114:             data = self._kv(self.character_key("story")) or {}
1115:             recent = [t for t in data.get("recent", []) if isinstance(t, str)]
1116:             shown = data.get("shown", {})
1117:             if isinstance(shown, str):
1118:                 shown = {"type": "narration", "text": shown}
1119:             return recent, shown if isinstance(shown, dict) else {}
```
- Shape of one kept passage: a plain `str` (cleaned of dashes, stage directions and notes). `recent_narration` is `list[str]`, the last 6 (world.py:388; also 1334, 1336, 1552 `[-6:]`). It carries NO place id, character id or turn number. The kv row `story` (or `story:<slot>` for a non-first player slot, campaign.py:1104-1107 `character_key`) is `{"recent": [str,...], "shown": {the last page piece}}`; `shown` is a dict like `{"type": "narration", "text": ...}` or `{"type": "receipt", ...}`, also with no place or turn.
- Readers of `recent_narration` (grep): the narrator's request and repeat check (`fresh("narrate", ..., Narration, self.recent_narration, ...)` scenes/world.py:498, 502, 524-528, 4554, 4632, 4660); dialogue frames (world.py:6176-6183, banter_actions.py:196-201, mentor_actions.py:91-96, party_actions.py:776-781); combat_scene.py:1322-1326, 1785-1787, 1857; the open ruling's request `last = ws.recent_narration[-1]` (engine/act.py:85) and the older ruling (engine/ruling.py:156); explore_actions.py:27; world.py:6627; purchase_declaration.py:311 (last 2); typed_market.py:861; audit_actions.py:258. The `story` row is read back by `load_story` (world.py:1334-1336, 1552).
- The interpreter's "last few turns" (c159/c160) is NOT this list. It is `ws.store.recent_inputs(actor, input_count, decisions=True)` (storage/campaign.py:905-909; called at scenes/world.py:4869) through `interpreter_context.previous` and `visible` (engine/interpreter_context.py:137-144, 213-226). That projection is per ACTOR id, kept in the `operations` kv row under `recent_inputs[actor]` (interpreter_context.py:161, 209). Each turn is `{"steps": input count, "submitted": typed text (240 chars), "outcomes": [{"kind", "detail"}] (last 3, built from that actor's ledger rows, 120-131), "page": [[op_id, kind, words], ...] (what was published to that actor, 2 per kind, `published` 165-183), optional single_action, inspection, decisions}`. Bounds: data/rules/interpret.yaml:24 `recent_inputs: {turns: 3, input_chars: 240, excerpt_chars: 240, excerpts_per_kind: 2, outcomes: 3}`. Other actors' rows, and rows whose `visible_to` omits the actor, are skipped (accumulate 121-122).
- Is there a record of what one character was shown at one place? Not as such. `recent_inputs[actor].page` records what was shown to one actor per typed input (op id, kind, text) with no place id; `recent_narration` is one list for the scene with no actor or place; `story` is keyed by player slot only.

## 11. scenes/world.py interpret: the lists the reader gets (4808+)

scenes/world.py:4843-4851
```
4843:         pack_all = [inv.label(i) for i in self.pack]
4844:         recipes_all = [inv.GOODS[next(iter(r.makes))].name for r in inv.RECIPES.values()]
4845:         buyers_all = [f"{n.id} ({n.label(self.acting)}) buys {', '.join(self.world.roles[n.role].buys)}" for n in self.present if self.world.roles[n.role].buys]
4846:         stash_all = [inv.label(i) for i in self.player.stash] if self.can_store() else None
4847:         shown = {"wares": cand.catalogue(text, "wares", wares_all, short), "abilities": cand.catalogue(text, "abilities", abilities_all, short),
4848:                  "pack": cand.catalogue(text, "pack", pack_all, short), "recipes": cand.catalogue(text, "recipes", recipes_all, short),
4849:                  "buyers": cand.catalogue(text, "buyers", buyers_all, short),
4850:                  "stash": cand.catalogue(text, "stash", stash_all, short) if stash_all is not None else None}
4851:         left_out = [k for k, full in (("wares", wares_all), ("abilities", abilities_all), ("pack", pack_all), ("recipes", recipes_all),
```
scenes/world.py:4869-4875
```
4869:         history = self.store.recent_inputs(self.acting, self.input_count[0] if self.input_count else None, decisions=True)
4870:         arguments = (self.time_label(), self.place.name, shown_places, people, elsewhere,
4871:                      self.partner.id if self.partner else None, last, text, shown["wares"], shown["abilities"], shown["pack"],
4872:                      [inv.label(i) for i in self.ground_here()] + self.lying_here(), shown["stash"] if stash_all is not None else None,
4873:                      shown["buyers"], shown["recipes"], [k.name for k in self.player.character.key_items],
4874:                      markup.describe(text) if markup.has_markup(text) else "")
4875:         offers = self.board_data() if self.clerk_here() else {}
```
- pack: `pack_all = [inv.label(i) for i in self.pack]` (4843); `cand.catalogue(text, "pack", pack_all, short)` into `shown["pack"]` (4848); passed as the 11th argument (4871).
- key items: `[k.name for k in self.player.character.key_items]` (4873, passed last but one before the markup).
- ON THE GROUND HERE: `[inv.label(i) for i in self.ground_here()] + self.lying_here()` (4872). `ground_here()` is inventory_actions.py:88-92 (Items in `place.ground`); `lying_here()` is world.py:183-188 (objects.lying_unmarked plus unconscious fallen). The prompt writes it as `ON THE GROUND HERE: ...` (scenes/world_prompts.py:105); the narrator's own list is `LYING ON THE GROUND HERE` (world_prompts.py:220).
- item box: `stash_all = [inv.label(i) for i in self.player.stash] if self.can_store() else None` (4846); `shown["stash"]` (4850); argument at 4872; prompt line `ITEM BOX: here - ...` at scenes/world_prompts.py:106.
- carried_things: NOT in `interpret`. `carried_things()` (world.py:190-193) is used only at 375 (the narrator's gear line), 4279 and 4313 (the inventory pane). Confirmed by grep of the name in scenes/world.py.

## 12. Tests in tools/sim (ten opened by head/grep only)

- tools/sim/objects_592_test.py: (f592) an object a ruling made is picked up (state carried, owner the actor, no pack slot, shown by carried_things), set down elsewhere, picked up again, survives a reload; heavy and full cases; a thing naming a good becomes that good in the pack; lines 208-211 pin that a pebble is narrated as scenery.
- tools/sim/left_lying_417_test.py: (f417) `ws.to_pack` says what it kept and what it left (43-52); the turn's record keeps both; no passage pockets what lies on the ground.
- tools/sim/outcome_prose_c102_test.py: (c102) failed and refused rows against the passage: a failed steal or take stays failed (99); 124 pins a `gained` row beside a failed one, 135-136 a refused drop with the torch still on the ground.
- tools/sim/custody_lots_c169_test.py: (c169) `inv.move_lots`/`plan_lot_move` conserve lots, origins and both holders' inventories; an empty npc.possessions is not dumped (31-32); line 40 a move into possessions.
- tools/sim/gift_handover_c169_test.py: (c169) an ordinary gift settles into the named recipient's saved possessions and `possession_givers` (57, 65).
- tools/sim/pickup_goods_677_test.py: (f677) taking up a good that does not lie here is refused (none_here told) and taken when lying; 54-55 pin a scenery pick up as narration, no refusal.
- tools/sim/refused_thing_839_test.py: (f839) a ruling never makes what the same line's step was refused or failed to get; 300-308 pin that a scenery pick_up writes no `failed` row and the act makes the stone.
- tools/sim/line_stood_644_test.py: (f644) what a line says it did is read from what was committed; 221-237 replace `on_give` with refusing and `to_pack` a good, checking a gift whose reply fails is not taken.
- tools/sim/own_words_845_test.py: (f845) goods and coin move only on the line's own words: drives `ws.on_give(A(kind="give" ...))` with `to_pack` setup (127, 305, 488, 757).
- tools/sim/scenery_test.py: pick up ordinary scenery: narrated, pack unchanged, line not halted; a real item on the ground is still picked up.
- Showing an item: no test in tools/sim exercises `on_show` for its behaviour (grep: assault_824_test.py:331-334 only swaps it for a handler that asks back).
- Listed by grep, not opened: held_stock_545_test.py, hunt_rules_847_test.py, mentor_test.py, purchase_handoff_c197_test.py, purchase_writes_c182_test.py, sale_settles_822_test.py (to_pack); declaration_binding_c200_test.py, deed_marks_c204_test.py, object_work_c155_test.py, pack_observation_c190_test.py (objects); coin_out_804_test.py, deed_handover_c204_test.py, compound_domains_c170_test.py (give).

## Not read or not verified

- engine/outcome_prose.py lines 1-119 (only 120-176 read here; survey C section 8 read more). scenes/custody_give.py and custody_return.py (grep lines only). data/rules/purse.yaml (the `say` texts of paid and received). scenes/shop_actions.py on_sell. engine/actor.py Registers (the ledger's registers, by name only). Who calls `ledger.begin()` and `end()`, and the recorder's write of `ledger.last()` (taken from ledger.py's own docstring, not traced).
- Q6: kinds `worked`, `gathered`, `ended` have no `ledger.add("...")` site by grep; a kind passed by variable was searched only at engine/purse.py:165. Q1: item `.source` was not grepped outside engine, scenes, character, core, storage, ui, npc, llm, services (tools/ skipped).
- No quote was altered except that long dashes, if any, were turned to hyphens; the middle dot in console.ledger's source is described, not copied.