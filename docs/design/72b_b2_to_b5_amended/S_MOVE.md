SURVEY S_MOVE: what the inventory helpers do to ids and quantities, and how a character is saved
Tree: C:/Users/tstil/.codex/worktrees/meravia-trial-62/dnd_ai (branch codex/trial-62). All paths below are relative to it.
Tags: READ = lines I opened (cited). RUN = a read-only script, /scratchpad/b25/probe.py (values built in the script, no save
   opened).
COUNTED = a grep count. GUESSED = my inference, not seen. A statement with no tag is READ at the lines quoted next to it.
The quotes are cut at 126 columns where the source line is longer (continuation lines start with "     |").

SUMMARY (12 lines: what each inventory helper does to ids)
1. make_good: always a NEW uid (streams.new_id(10)); quantity as asked.
2. stack_size, same_stack, interchangeable_lots, alike, stacked_count, label, fits, find: read only, touch no id; find
   returns the FIRST best.
3. add: merges into existing stacks that same_stack (their uid kept, quantity raised); every NEW slot gets a NEW uid; the
   input uid never enters.
4. add(credited=): fills {uid: moved} for merged and new lots; its only caller is to_pack (inventory_actions.py:67), and only
   on a purchase.
5. take / take_item (default): debits stacks in BAG order, not the selected one; returns first.model_copy: first's uid, total
   counted.
6. take_item (default, partial): the returned record carries first.uid while first (or other lots) may still sit in the bag.
   RUN-confirmed.
7. take_item(exact=True): move_lots with eligible_uids={first.uid}: one lot only; whole lot keeps its uid, a split gets a NEW
   uid.
8. plan_lot_move: read only; refuses ("unavailable" / "capacity") before anything; plan lists (lot, amount) in bag order.
9. move_lots: whole lot moves with its uid AND the same Python object; a split makes a NEW uid, source keeps old uid; no
   top-up of destination.
10. remove_goods: debits lots in place, returns the LIVE lot objects (some at quantity 0); no ids made, no per-lot amounts
   returned.
11. ground_items / leave_on_ground / pick_up: ground rows hold a dump of the item with its uid kept; pick_up returns it
   whole, uid kept.
12. objects.take/drop/change, equipment.equip/unequip: no uid at all for objects (refs); equip/unequip keep the Item (same
   uid).

====================================================================================================
SECTION 1. engine/inventory.py
====================================================================================================
Item model (core/models.py:185-206): uid, base, name, rarity, item_level, source, material, gem, properties, description,
   title,
legendary_effect, trait, relic, enchantments, good, origin, quantity (default 1), reforged, spell.
RUN: RAW_STACK = 10, RULES["pack_slots"] = 20, silverleaf stack = 10.

1.1 make_good, stack_size, same_stack, label (READ)

--- engine/inventory.py:171-190
  171| def make_good(good_id: str, quantity: int = 1) -> Item:
  172|     g = GOODS[good_id]
  173|     return Item(uid=streams.new_id(10), base="goods", name=g.name, good=good_id, quantity=quantity)
  174|
  175|
  176| def stack_size(item: Item) -> int:
  177|     if item.good:
  178|         return GOODS[item.good].stack
  179|     if item.base == "raw_material":
  180|         return RAW_STACK
  181|     return 1
  182|
  183|
  184| def same_stack(a: Item, b: Item) -> bool:
  185|     return stack_size(a) > 1 and (a.base, a.good, a.material, a.rarity) == (b.base, b.good, b.material, b.rarity)
  186|
  187|
  188| def label(item: Item) -> str:
  189|     name = items.display_name(item)
  190|     return f"{name} x{item.quantity}" if item.quantity > 1 else name

make_good: pure creation. A NEW uid every call: streams.new_id(10) (RUN: a 10 character id). Nothing stored. quantity is not
   capped by
the stack size (a caller may make 25 of a stack-10 good; add() later splits it).
stack_size: read only. A good: GOODS[good].stack; raw_material: RAW_STACK; anything else (all gear) 1.
same_stack: read only; true when stack_size(a) > 1 and (base, good, material, rarity) match. It ignores origin, trait,
   source, description,
 enchantments. RUN: two silverleaf lots, one with origin="wolf": same_stack True, interchangeable_lots False.
label: read only; "name xN" when quantity > 1.

1.2 add (READ, RUN)

--- engine/inventory.py:209-228
  209| def add(bag: list[Item], item: Item, capacity: int, *, credited: dict[str, int] | None = None) -> Item | None:
  210|     """Put an item (or stack) into a bag. Returns whatever did not fit, or None."""
  211|     left = item.quantity
  212|     if stack_size(item) > 1:
  213|         for have in bag:
  214|             if left and same_stack(have, item) and have.quantity < stack_size(have):
  215|                 room = stack_size(have) - have.quantity
  216|                 moved = min(room, left)
  217|                 have.quantity += moved
  218|                 if credited is not None:
  219|                     credited[have.uid] = moved
  220|                 left -= moved
  221|     while left and len(bag) < capacity:
  222|         moved = min(stack_size(item), left)
  223|         stack = item.model_copy(update={"uid": streams.new_id(10), "quantity": moved})
  224|         bag.append(stack)
  225|         if credited is not None:
  226|             credited[stack.uid] = moved
  227|         left -= moved
  228|     return item.model_copy(update={"quantity": left}) if left else None

add: changes `bag` (a list of Item) in place and nothing else; the passed `item` is never put into the bag and never changed.
 Step 1 (stackable only): walks the bag IN ORDER, topping up each same_stack lot that has room: have.quantity += moved. The
   existing lot
 keeps its uid. credited[have.uid] = moved (assignment, not +=).
 Step 2: while left and len(bag) < capacity: appends item.model_copy(uid=NEW streams.new_id(10), quantity=min(stack, left)).
   A NEW uid for
 every new slot, even when the whole item fits in one slot. credited[new uid] = moved.
 Returns: None when all fit; else item.model_copy(quantity=left), which still carries the INPUT item's uid (a uid that is in
   no bag).
 capacity counts lots (slots), not units. A stack-1 item with quantity 3 would make three separate lots (stack_size 1,
   moved=1 each).
RUN: bag [A x8], add X x5, capacity 1 -> bag [A x10], leftover ('X', 3), credited {'A': 2}.
RUN: bag [A x8], add X x25, capacity 2 -> bag [A x10, new x10], leftover ('X', 13), credited {'A': 2, '<new uid>': 10}.
Callers of add(..., credited=...) (COUNTED by grep over *.py outside tools/sim): exactly one, scenes/inventory_actions.py:67
   (to_pack), and
 credited is {} only when operation.current() has a `purchase_rule`, else None (inventory_actions.py:66). Callers of add
   WITHOUT credited:
 engine/purchase_writes.py:213 (inventory.add(packed, lot, ws.pack_slots())), inventory_actions.py:1095 (stash) and :1097
   (pack, capacity
 +1), scenes/road_actions.py:891, tools/nightrun.py:421.
Consequence in to_pack (inventory_actions.py:61-86, quoted in 1.8): when credited is None (every non-purchase gain) `kept` is
   the INPUT item
 with its ORIGINAL uid, and ledger.add("gained", item=kept.uid) names a uid that was never put in the pack if a new slot was
   made
 (GUESSED from the code, not run: add() mints new uids for new slots, to_pack does not read them back when credited is None).

1.3 fits, interchangeable_lots, find (READ)

--- engine/inventory.py:231-259
  231| def fits(bag: list[Item], item: Item, capacity: int) -> bool:
  232|     """(f417) Whether all of it would go in, without putting it there: a road find is told as taken only when it will
     |       be."""
  233|     left = item.quantity
  234|     if stack_size(item) > 1:
  235|         left -= sum(max(0, stack_size(have) - have.quantity) for have in bag if same_stack(have, item))
  236|     return left <= 0 or (capacity - len(bag)) * stack_size(item) >= left
  237|
  238|
  239| def interchangeable_lots(first: Item, other: Item) -> bool:
  240|     """(c169) Units drawn from distinct lots can substitute for one another only with their full provenance intact."""
  241|     ignored = {"uid", "quantity"}
  242|     return (stack_size(first) > 1 and (first.base, first.good) == (other.base, other.good)
  243|             and first.model_dump(exclude=ignored) == other.model_dump(exclude=ignored))
  244|
  245|
  246| def find(bag: list[Item], name: str, *, unambiguous: bool = False) -> Item | None:
  247|     """The best match for something the player named: 'the draught', 'wolf hides', 'my old sword'."""
  248|     words = [w.rstrip("s") for w in name.lower().replace("-", " ").split() if w not in ("the", "my", "a", "an",
     |       "some", "of")]
  249|     best, best_score = None, 0
  250|     ambiguous = False
  251|     for it in bag:
  252|         text = f"{items.display_name(it)} {it.good} {it.material} {items.base_of(it).name}".lower().replace("_", " ")
  253|         score = sum(1 for w in words if w and w in text)
  254|         if score > best_score:
  255|             best, best_score, ambiguous = it, score, False
  256|         elif unambiguous and score == best_score and best is not None:
  257|             if not interchangeable_lots(best, it):
  258|                 ambiguous = True
  259|     return None if ambiguous else best

fits: read only. Whether the whole item would go in (room in same_stack lots plus free slots * stack size). Used before
   adding.
interchangeable_lots: read only. Needs stack_size > 1, same (base, good), and equal model_dump apart from uid and quantity
   (so origin,
 trait, source, description all must match). Stricter than same_stack.
find: read only. Scores words against display name, good, material, base name; the FIRST item with the strictly highest score
   wins (a
 later equal score does not replace it). With unambiguous=True a later equal-score item makes it ambiguous unless
   interchangeable with
 the best so far; returns None when ambiguous. RUN: [A x4, B x7 origin wolf], unambiguous -> None; plain tie of identical
   lots -> first (A).
 It returns an item OF THE BAG (the live object), never a copy.

1.4 take, take_item, stacked_count, alike (READ, RUN)

--- engine/inventory.py:268-281
  268| def take(bag: list[Item], name: str, count: int = 1) -> Item | None:
  269|     """Remove up to count of the named item from a bag (across stacks). Returns what was removed."""
  270|     first = find(bag, name)
  271|     return take_item(bag, first, count) if first else None
  272|
  273|
  274| def stacked_count(bag: list[Item], item: Item) -> int:
  275|     """(f822) How many of this item the bag holds, across the stacks it stacks with (one for a thing that does not
     |       stack)."""
  276|     return sum(b.quantity for b in bag if same_stack(b, item)) if stack_size(item) > 1 else 1
  277|
  278|
  279| def alike(a: Item, b: Item) -> bool:
  280|     """(f822) Two pieces of gear the same in everything but the uid: nothing a player can see tells them apart."""
  281|     return a.model_dump(exclude={"uid"}) == b.model_dump(exclude={"uid"})

--- engine/inventory.py:347-364
  347| def take_item(bag: list[Item], first: Item, count: int = 1, *, exact=False) -> Item | None:
  348|     """(f822) take() for an item already found: up to count of it, across the stacks it stacks with."""
  349|     if exact:
  350|         moved = move_lots(bag, [], first.uid, count, 1, eligible_uids={first.uid})
  351|         return moved[0] if moved else None
  352|     if stack_size(first) == 1:
  353|         bag.remove(first)
  354|         return first
  355|     wanted, got = max(1, count), 0
  356|     for have in [b for b in bag if same_stack(b, first)]:
  357|         moved = min(have.quantity, wanted - got)
  358|         have.quantity -= moved
  359|         got += moved
  360|         if have.quantity <= 0:
  361|             bag.remove(have)
  362|         if got >= wanted:
  363|             break
  364|     return first.model_copy(update={"quantity": got}) if got else None

take(bag, name, count=1): find(bag, name) (first best), then take_item(bag, first, count) with exact=False. None when nothing
   is named.
take_item, exact=False (the default; callers: take, inventory_actions.py:316 only when not `returned`, shop_actions.py:518,
   spell_actions
 .py:119 when not exact, services/fight.py:904 via take):
 - stack_size(first) == 1: bag.remove(first); returns `first` itself (same object, same uid). count is ignored.
 - stackable: wanted = max(1, count); walks EVERY lot in the bag that same_stack(b, first) in BAG ORDER, not starting at
   `first`:
   have.quantity -= moved; a lot at 0 is removed. Stops at wanted. Returns first.model_copy(quantity=got): first's uid,
   first's every
   other field, the TOTAL got, or None if got == 0. It never errors when fewer than wanted exist (returns what it got).
 - So the debit goes to the first compatible stack(s), not the selected one. RUN:
   bag [A x4, B x7], first=B, count 2 -> returned ('B', 2); bag [A x2, B x7]  (B untouched, A debited, returned record
   carries B's uid).
   bag [A x4, B x3], first=B, count 5 -> returned ('B', 5); bag [B x2] (A drained, B lost 1, the record says B x5).
   bag [B x7], first=B, count 2 -> returned ('B', 2); bag [B x5]  (the returned uid is still held by the stack left behind).
 - It also draws across lots that same_stack but differ in origin or trait: provenance of the other lots is lost, because the
   returned
   copy takes `first`'s fields.
take_item, exact=True (callers COUNTED: engine/folio_seal.py:259, engine/shared_support.py:328, inventory_actions.py:316 and
 spell_actions.py:119 when the lot is bound): move_lots(bag, [], first.uid, count, 1, eligible_uids={first.uid}); returns
   moved[0] or None.
 Only that one lot is eligible, so count above that lot's quantity gives None (RUN: [A x4, B x7], first=B, count 9 -> None,
   bag unchanged).
 A whole-lot take returns the lot object itself (uid kept); a partial take returns a copy with a NEW uid and the lot stays
   with its uid.
 RUN: B x7, count 2 -> returned new uid x2, bag [A x4, B x5].
 Capacity 1 and a [] destination: the destination is thrown away, so the debit is the only effect.
stacked_count: read only: sum of quantities over same_stack lots (1 for a non stackable). alike: read only: model_dump equal
   but for uid.

1.5 plan_lot_move, move_lots (READ, RUN)

--- engine/inventory.py:284-344
  284| def plan_lot_move(source: list[Item], destination: list[Item], uid: str, count: int, capacity: int,
  285|                   *, eligible_uids: set[str] | None = None) -> tuple[str, list[tuple[Item, int]]]:
  286|     """(c170) Before requesting consent, distinguish available custody from enough space for its actual lots."""
  287|     if source is destination or not uid or type(count) is not int or count <= 0:
  288|         return "unavailable", []
  289|     ids = {lot.uid for lot in source + destination}
  290|     if len(ids) != len(source) + len(destination):
  291|         return "unavailable", []
  292|     eligible = [lot for lot in source if eligible_uids is None or lot.uid in eligible_uids]
  293|     first = next((lot for lot in eligible if lot.uid == uid), None)
  294|     if first is None or (first.good and first.good not in GOODS):
  295|         return "unavailable", []
  296|     candidates = [first]
  297|     if stack_size(first) > 1 and count > first.quantity:
  298|         candidates.extend(lot for lot in eligible if lot.uid != uid
  299|                           and interchangeable_lots(first, lot))
  300|     elif stack_size(first) == 1 and first.quantity != 1:
  301|         return "unavailable", []
  302|
  303|     plan = []
  304|     left = count
  305|     for lot in candidates:
  306|         if lot.quantity < 1:
  307|             return "unavailable", []
  308|         amount = min(left, lot.quantity)
  309|         plan.append((lot, amount))
  310|         left -= amount
  311|         if left == 0:
  312|             break
  313|     if left:
  314|         return "unavailable", []
  315|     if len(destination) + len(plan) > capacity:
  316|         return "capacity", []
  317|     return "ready", plan
  318|
  319|
  320| def move_lots(source: list[Item], destination: list[Item], uid: str, count: int, capacity: int,
  321|               *, eligible_uids: set[str] | None = None) -> list[Item]:
  322|     """(c169) Move an exact quantity between holders, keeping each lot's identity and provenance. Empty means neither
     |       bag changed."""
  323|     _, plan = plan_lot_move(source, destination, uid, count, capacity, eligible_uids=eligible_uids)
  324|     if not plan:
  325|         return []
  326|     ids = {lot.uid for lot in source + destination}
  327|
  328|     moved = []
  329|     for lot, amount in plan:
  330|         if amount == lot.quantity:
  331|             moved.append(lot)
  332|         else:
  333|             new_uid = streams.new_id(10)
  334|             while new_uid in ids:
  335|                 new_uid = streams.new_id(10)
  336|             moved.append(lot.model_copy(deep=True, update={"uid": new_uid, "quantity": amount}))
  337|
  338|     for lot, amount in plan:
  339|         if amount == lot.quantity:
  340|             source.remove(lot)
  341|         else:
  342|             lot.quantity -= amount
  343|     destination.extend(moved)
  344|     return moved

plan_lot_move(source, destination, uid, count, capacity, *, eligible_uids=None) -> (status, plan)
 Arguments: source and destination are lists of Item; uid names the SELECTED lot in source; count is an exact quantity;
   capacity is the
 destination's slot limit (compared with len(destination) + len(plan), so only slots, not stack room); eligible_uids, when
   not None,
 restricts which source lots may be used (the selected lot must be in it, and so must any lot drawn on to make up the count).
 Read only: changes nothing, makes no id. Returns ("unavailable", []) when: source is destination; uid empty; count not an int
 (bool and float are refused: type(count) is int) or <= 0; any uid appears twice across source+destination; the selected lot
   is not
 found among eligible lots; its good is unknown; a stack-1 lot has quantity != 1; a lot has quantity < 1; or the total of the
   selected
 lot plus interchangeable eligible lots is short. Returns ("capacity", []) when the slots do not fit. Else ("ready", plan)
   where plan is
 [(lot, amount), ...]: the selected lot FIRST, then other eligible lots that are interchangeable_lots with it (full
   provenance equal),
 in source order, only if count exceeds the selected lot's quantity. The lots in the plan are the LIVE source objects.
move_lots(...) -> list[Item]  (same arguments)
 All or nothing: [] means neither list changed (the c169 test patches new_id to raise and compares dumps:
   tools/sim/custody_lots_c169_test.py
 :21-26). It does not tell WHY it is empty (it drops plan_lot_move's status). For each planned lot: amount == lot.quantity ->
   the lot
 object itself moves (same uid, same Python object, now in both the old reference and destination until removed from source);
   amount <
 quantity -> a deep copy with a NEW uid (re-drawn while it collides with any uid in source or destination) and
   quantity=amount, and the
 source lot keeps its uid and loses `amount`. Then source whole lots are removed, destination.extend(moved). There is NO
   top-up of
 destination stacks: a moved lot is always its own slot (RUN: dst [C x10] + move of B x7 and A x2 -> dst [C x10, B x7, new
   x2]).
 The returned list holds the lots as they are NOW in destination, in plan order (selected first). The returned list is the
   only report
 of the DEBIT: a debited lot's uid is in it only when the whole lot moved; a split's debit is the source lot (old uid,
   reduced) while the
 credit is the new uid. The caller must combine the two (GUESSED how a new function would report it).
 RUN: src [A x4, B x7], dst [C x10], uid B, count 9 -> "ready"; moved [B x7, new x2]; src [A x2]; dst [C x10, B x7, new x2].
 The split came from A: the plan is [(B, 7), (A, 2)], B whole, A cut (RUN above).
eligible_uids: the one switch that makes it bind to named lots. quest, return and gift callers pass a set; the plain ones
   pass None.
Callers of move_lots / plan_lot_move outside the module (COUNTED by grep, all READ):
 engine/shared_support.py:168  move_lots(pack, [], lot_uid, count, RULES["carrier_slots"], eligible_uids={lot_uid}) on a COPY
   of the pack
 scenes/custody_give.py:130    plan_lot_move(player.character.inventory, destination, held.uid, intent.count, capacity)
   (status only)
 scenes/custody_return.py:304  plan_lot_move(npc.possessions, player.character.inventory, item.uid, read.count,
   ws.pack_slots(),
                               eligible_uids=set(lots))
 scenes/custody_return.py:337  move_lots(npc.possessions, player.character.inventory, request.uid, request.count,
   ws.pack_slots(),
                               eligible_uids=eligible)   (eligible = lots whose possession_givers is this actor)
 scenes/guild_actions.py:716   move_lots(c.inventory, [], delivery.uid, delivery.count, len(c.inventory))   (a hand-in: debit
   only)
 scenes/inventory_actions.py:788  move_lots(c.inventory, [], held.uid, intent.count, len(c.inventory))   (give_to_hire, held
   path)
 scenes/inventory_actions.py:1061 move_lots(pack, npc.possessions, held.uid, n, R["pack_slots"])   (give_goods)
 scenes/quest_handover.py:54   plan_lot_move(pack, [], good.uid, job["count"], len(pack))  (status and plan only, in _debit)
 engine/inventory.py:350       take_item(exact=True) -> move_lots(bag, [], first.uid, count, 1, eligible_uids={first.uid})
 tests: tools/sim/custody_lots_c169_test.py:24,40,67; tools/sim/folio_seal_c200_test.py:144.

1.6 remove_goods (READ, RUN)

--- engine/inventory.py:367-390
  367| def matches(item: Item, good: str = "", kind: str = "", meat: bool = False) -> bool:
  368|     if not item.good:
  369|         return False
  370|     g = GOODS[item.good]
  371|     return item.good == good or bool(kind and g.kind == kind) or bool(meat and g.kind == "food" and g.drops_from)
  372|
  373|
  374| def count_of(bag: list[Item], good: str = "", kind: str = "", meat: bool = False) -> int:
  375|     return sum(i.quantity for i in bag if matches(i, good, kind, meat))
  376|
  377|
  378| def remove_goods(bag: list[Item], good: str = "", kind: str = "", count: int = 1, meat: bool = False) -> list[Item]:
  379|     """Take the ingredients out of the bag. Returns the stacks they came from, for whatever the product inherits from
     |       them (an origin)."""
  380|     taken = []
  381|     for have in [i for i in bag if matches(i, good, kind, meat)]:
  382|         moved = min(have.quantity, count)
  383|         have.quantity -= moved
  384|         count -= moved
  385|         taken.append(have)
  386|         if have.quantity <= 0:
  387|             bag.remove(have)
  388|         if count <= 0:
  389|             break
  390|     return taken

remove_goods(bag, good="", kind="", count=1, meat=False): `matches` = same good id, or the kind, or food that drops from a
   beast. It
 walks the matching lots in bag order, lowers each lot's quantity in place, removes lots at 0, stops at count. Returns the
   LIVE lot
 objects it touched: a drained lot is returned with quantity 0 (and is gone from the bag); a partly used one is returned
   still in the bag
 at its reduced quantity. So the return does not say how much came from each lot. No id is made. It does not check that count
   was
 available: it takes what exists. RUN: [A x4, B x7], count 6 -> returned [A x0, B x5]; bag [B x5].
 Callers (COUNTED): scenes/guild_actions.py:720 (gather hand-in), scenes/inventory_actions.py:1207 (craft, `taken` kept for
   an origin).

1.7 ground_items, leave_on_ground, pick_up (READ, RUN)

--- engine/inventory.py:413-435
  413| def ground_items(state, now: int) -> list[Item]:
  414|     """Items still lying in a place; drops ones that have been there too long."""
  415|     limit = RULES["ground_days"] * 1440
  416|     state.ground = [g for g in state.ground if now - g["minute"] < limit]
  417|     return [Item.model_validate(g["item"]) for g in state.ground]
  418|
  419|
  420| def leave_on_ground(state, item: Item, now: int) -> None:
  421|     ground_items(state, now)                     # (f492) what has lain too long goes whenever the ground is written,
     |       not when it is read
  422|     state.ground.append({"item": item.model_dump(), "minute": now})
  423|
  424|
  425| def pick_up(state, name: str, now: int) -> Item | None:
  426|     ground_items(state, now)
  427|     bag = [Item.model_validate(g["item"]) for g in state.ground]
  428|     found = find(bag, name)
  429|     if not found:
  430|         return None
  431|     for g in state.ground:
  432|         if g["item"]["uid"] == found.uid:
  433|             state.ground.remove(g)
  434|             break
  435|     return found

The ground is PlaceState.ground: list[dict] of {"item": <Item dump>, "minute": when} (storage/campaign.py:72; PlaceState :63).
ground_items(state, now): REASSIGNS state.ground without rows older than RULES["ground_days"]*1440 minutes (a write to the
   state object;
 the caller must save_place for it to persist); returns NEW Item objects validated from the dumps (a fresh copy each call,
   uid kept).
leave_on_ground(state, item, now): prunes the same way, then appends {"item": item.model_dump(), "minute": now}. The dump
   keeps the item's
 uid and quantity as given. No merge with a ground stack of the same good (each call is a new row), no cap on rows, no new
   id. It does not
 save the place (the caller does). A uid that is still held by a stack in a pack can therefore lie on the ground too (see
   1.4).
pick_up(state, name, now): prunes, builds a bag of validated copies, find() the best match (first best), removes the FIRST
   ground row whose
 item.uid equals the found uid (so two rows with the same uid come out one at a time), returns the validated copy: the whole
   row's
 quantity, uid kept. No count argument: it cannot take part of a ground stack. Does not save the place.
 RUN: leave_on_ground(A x3) then pick_up -> ('A', 3), ground empty. The new uid appears only when to_pack's add() makes a new
   slot.

1.8 to_pack and Stowed (the one writer that uses credited) (READ)

--- scenes/inventory_actions.py:27-46
   27| class Stowed:
   28|     """(f417) What to_pack did with a thing: the part that went into the pack, and the part left on the ground for
     |       want of room."""
   29|     kept: Item | None
   30|     left: Item | None
   31|     packed_ids: tuple[str, ...] = ()
   32|
   33|     def __iter__(self):
   34|         return iter((self.kept, self.left))
   35|
   36|     @property
   37|     def stock_ids(self) -> tuple[str, ...]:
   38|         packed = self.packed_ids or ((self.kept.uid,) if self.kept else ())
   39|         return packed + ((self.left.uid,) if self.left else ())
   40|
   41|     @property
   42|     def custody(self) -> str:
   43|         if self.left is None:
   44|             return "pack"
   45|         return "split" if self.kept is not None else "ground"
   46|

--- scenes/inventory_actions.py:61-86
   61|     def to_pack(self, item: Item, why: str = "") -> Stowed:
   62|         """Add to the pack; anything that does not fit is left on the ground here. (f417) It says which, and the
     |       turn's record keeps both,
   63|         so no passage pockets what lies on the ground: a night's after-fight passage slid an amulet into a pocket a
     |       line after the game
   64|         had left it on the ground, and the player reached for it later and was told it was not there."""
   65|         # (c182) Reference the stacks that actually received the goods, including a partly filled existing stack.
   66|         credited = {} if getattr(operation.current(), "purchase_rule", None) else None
   67|         leftover = inv.add(self.pack, item, self.pack_slots(), credited=credited)
   68|         kept = item if leftover is None else item.model_copy(update={"quantity": item.quantity - leftover.quantity}) \
   69|             if leftover.quantity < item.quantity else None
   70|         fields = {}
   71|         if credited:
   72|             kept = item.model_copy(update={"uid": next(iter(credited)), "quantity": sum(credited.values())})
   73|             fields = dict(lots=list(credited), quantities=credited)
   74|         if kept is not None:
   75|             row = ledger.add("gained", item=kept.uid, **fields,
   76|                              say=f"{inv.label(kept)} is in the player's pack now.")
   77|             operation.transfer(self.acting, "in", inv.label(kept), row)
   78|         if leftover:
   79|             state = self.store.load_place(self.player.location)
   80|             inv.leave_on_ground(state, leftover, self.minutes)
   81|             self.store.save_place(state)
   82|             console.note(f"No room in your pack, so you leave {inv.label(leftover)} on the ground here.")
   83|             ledger.add("left", item=leftover.uid, say=f"{inv.label(leftover)} is LEFT LYING here: there was no room in
     |       the player's pack. "
   84|                                                        "Never show it taken, pocketed or carried.")
   85|             operation.transfer(self.acting, "left", inv.label(leftover))
   86|         return Stowed(kept, leftover, tuple(credited or ()))

to_pack: add() into self.pack with capacity self.pack_slots(); leftover goes to the ground here via leave_on_ground +
   save_place.
 With credited (a purchase only): kept = item copy with uid=next(iter(credited)) (the FIRST credited lot) and quantity = the
   SUM over all
 credited lots; the ledger row keeps lots=list(credited) and quantities=credited, the full map. Stowed.packed_ids =
   tuple(credited).
 Without credited: kept = item (input uid) or a copy of it with the reduced quantity (same input uid).
 The leftover record carries the input item's uid (add's return), and that uid goes into the ground row and the "left" ledger
   row.

====================================================================================================
SECTION 2. engine/objects.py (things that are not Items: entities of kind "object")
====================================================================================================
Module doc (objects.py:1-9): an object is an Entity, ref object:<place>:<slug>; states here, carried, hidden, broken;
   destroyed or gone =
 its row is deleted. Every function takes the character's id. Lifecycle (data/rules/lifecycles.yaml:75-83):

--- data/rules/lifecycles.yaml:75-83
   75| object:
   76|   states: [here, carried, hidden, broken, destroyed, gone]
   77|   start: here
   78|   final: [destroyed, gone]
   79|   moves:
   80|     here: [carried, hidden, broken, destroyed, gone]
   81|     carried: [here, destroyed, gone]                # a thing is broken where it lies, never in hand
   82|     hidden: [here, carried, gone]
   83|     broken: [here, carried, destroyed, gone]

--- core/models.py:321-340
  321| class Entity(BaseModel):
  322|     """(f392) One person or thing the player has to do with, in the registry (engine/entities.py, the save's
     |       `entities` table): who it is
  323|     and what has become of it. Townsfolk keep their own records (npc/models.py) and are read through the same
     |       identity; what is kept
  324|     here is what had no home of its own, or lost it: a companion who fell, a captive, a body, a beast at the player's
     |       side.
  325|     ref: 'hire:<id>', 'captive:<npc id>', 'companion:<id>', 'corpse:<n>'. state: a state of its kind's lifecycle
     |       (data/rules/lifecycles.yaml)."""
  326|     ref: str
  327|     kind: str
  328|     name: str
  329|     pronoun: str = "they"
  330|     people: str = ""                       # a people's id (data/world/peoples.yaml), or a creature's for a beast
  331|     look: str = ""
  332|     state: str = ""
  333|     since: int = 0                         # the minute it came to this state
  334|     deadline: int = 0                      # the minute something happens unless the player acts first (0: nothing is
     |       due)
  335|     place: str = ""
  336|     owner: str = ""                        # 'player' while it is the player's (a hire, a captive, a beast)
  337|     tags: dict[str, int] = {}              # a condition and the minute it ends (0: until it is lifted)
  338|     links: dict[str, str] = {}             # its other records: npc, fighter, creature, corpse_of
  339|     data: dict = {}                        # what its kind keeps: role, how they died, what the captive knows...
  340|     history: list[list] = []               # [minute, from, to, why], the newest last, a few kept

2.1 make, here, within_reach, carried, find (READ)

--- engine/objects.py:101-124
  101| def make(store, place: str, name: str, what: str = "", made_by: str = "ruled", minute: int = 0, part: str = "", owner:
     |       str = "",
  102|          mark: str = "") -> Entity:
  103|     """A thing, kept where it lies; a second of the same name at the same place gets its own ref. Unowned ones past
     |       the place's cap go,
  104|     the oldest untouched first. `mark`: the words the place keeps of it (its marks), taken off when it leaves."""
  105|     with store.transaction() if getattr(store, "contract_pilot", False) else nullcontext():
  106|         base = f"object:{place}:{_slug(name_of(name))}"
  107|         ref, n = base, 1
  108|         while store.load_entity(ref) is not None:
  109|             n += 1
  110|             ref = f"{base}:{n}"
  111|         name = name_of(name)
  112|         e = entities.begin(store, "object", ref, name, minute, place=place, owner=owner,
  113|                            data={"what": (what or "").strip(), "tags": tags_for(name, what), "made_by": made_by,
     |       "part": part,
  114|                                  "touched": minute, "how": made_by, "mark": mark})
  115|         if getattr(store, "contract_pilot", False):
  116|             from engine import physical_placement
  117|             physical_placement.initialize_item(store, e)
  118|             if "physical_item" in e.data:
  119|                 e.data["physical_item"]["birth"] = "native"
  120|                 # (c209) A room-wide mark would disclose a loose object's position outside the viewer's reach.
  121|                 _unmark(store, e)
  122|                 store.save_entity(e)
  123|         trim(store, place, minute)
  124|         return store.load_entity(ref) or e

--- engine/objects.py:208-223
  208| def here(store, place: str, now: int | None = None) -> list[Entity]:
  209|     """The things lying at a place that can be seen, oldest first; with `now`, never one that has faded (trim takes
     |       its row later)."""
  210|     rows = store.find_entities(kind="object", state=LYING, place=place)
  211|     return [e for e in rows if not _faded(e, now)] if now is not None else rows
  212|
  213|
  214| def within_reach(ws, actor_id):
  215|     """A mounted object's supporting room limits what this actor can see on the ground (c201)."""
  216|     from engine import physical_placement
  217|     return [e for e in here(ws.store, ws.player_of(actor_id).location, ws.minutes)
  218|             if "physical_item" not in e.data or physical_placement.item_here(ws, actor_id, e)]
  219|
  220|
  221| def carried(store, cid: str) -> list[Entity]:
  222|     """The things a character carries that are no item of the pack."""
  223|     return store.find_entities(kind="object", state="carried", owner=cid)

--- engine/objects.py:226-237
  226| def find(things: list, phrase: str):
  227|     """The thing a phrase means among these, by the words of its name, then of what it is; None when none is meant."""
  228|     words = _words(phrase)
  229|     if not words:
  230|         return None
  231|     best, score = None, 0
  232|     for e in things:
  233|         own, said = _words(e.name), _words(e.data.get("what", ""))
  234|         s = 3 * len(words & own) + len(words & said - own)
  235|         if s > score:
  236|             best, score = e, s
  237|     return best if score >= 3 else None

make: store.load_entity(ref) in a loop for a free ref (base ref, then ref:2, ref:3 ...); entities.begin(store, "object", ref,
   name, minute,
 place=place, owner=owner, data=...) -> store.save_entity(e) (engine/entities.py:178-187; publishes an event); then trim()
   (see 2.3), which
 may store.save_entity / store.delete_entity other rows via change(); finally store.load_entity(ref). Under
   store.contract_pilot it also
 wraps in store.transaction(), calls physical_placement.initialize_item and _unmark (store.load_place / store.save_place) and
 store.save_entity again. State after make: "here" (lifecycle start), place = the place, owner = the `owner` argument ("" by
   default).
 NOTE (READ): an object made with an owner is state "here" with owner set (not "carried"), and _faded() (objects.py:203-205)
   never fades an
 owned one. No Item and no uid exist for an object; its identity is its ref.
here(store, place, now=None): store.find_entities(kind="object", state=("here","broken"), place=place); with `now` drops the
   faded (read
 only). within_reach: here() filtered by physical_placement.item_here for ws.player_of(actor_id).location (player_of raises
   for any id
 but the scene's acting character, scenes/world.py:230-236). carried(store, cid): find_entities(kind="object",
   state="carried",
 owner=cid). find(things, phrase): scoring on words of name and of data["what"]; None when the best score is below 3.

2.2 take, drop, change (READ)

--- engine/objects.py:240-272
  240| def take(store, e, cid: str, minute: int) -> str:
  241|     """A character picks a thing up: '' when carried, else why not ('heavy', 'full')."""
  242|     if "heavy" in e.data.get("tags", []):
  243|         return "heavy"
  244|     if len(carried(store, cid)) >= int(O["carried_most"]):
  245|         return "full"
  246|     displace(store, e)
  247|     _unmark(store, e)
  248|     if config.LODGING_AGREEMENTS and e.state == "broken":
  249|         e.data["condition"] = "broken"
  250|     e.owner = cid
  251|     if "physical_item" in e.data:
  252|         from engine import physical_placement
  253|         physical_placement._set(e, "hand")
  254|     e.data["touched"] = minute
  255|     entities.move(store, e, "carried", minute, "picked up")
  256|     return ""
  257|
  258|
  259| def drop(store, e, place: str, minute: int) -> None:
  260|     """A character sets a thing down where they stand: it lies there, nobody's (the cap and the fading apply to it
     |       again)."""
  261|     displace(store, e)
  262|     if "physical_item" in e.data and getattr(store, "contract_pilot", False) and e.owner:
  263|         from engine import actor
  264|         live = actor.current().player
  265|         holder = live if live and live.character.id == e.owner else store.load_player(e.owner)
  266|         e.data["part"] = holder.spot if holder and holder.location == place else ""
  267|     e.owner, e.place = "", place
  268|     e.data["touched"] = minute
  269|     entities.move(store, e, "here", minute, "set down")
  270|     if config.LODGING_AGREEMENTS and e.data.get("condition") == "broken":
  271|         entities.move(store, e, "broken", minute, "set down")
  272|     trim(store, place, minute)

--- engine/objects.py:275-304
  275| def change(store, e, to: str, minute: int, why: str = "", *, actor_id: str = "", effect: str = ""):
  276|     """A thing broken, hidden, found or destroyed, as its lifecycle allows (ValueError when it does not; picking up is
     |       take()).
  277|     Destroyed or gone, its row is deleted: nothing of it is left to find."""
  278|     if to == "carried":
  279|         raise ValueError("a thing is carried by take(), which names who carries it")
  280|     if to not in (entities.L["object"].get("moves") or {}).get(e.state, []):
  281|         raise ValueError(f"an object cannot go from {e.state} to {to}")
  282|     before = e.state
  283|     if config.LODGING_AGREEMENTS:
  284|         if to == "broken":
  285|             e.data["condition"] = "broken"
  286|         elif before == "broken" and to == "here":
  287|             if effect == "mended":
  288|                 e.data["condition"] = "mended"
  289|             else:
  290|                 e.data.pop("condition", None)
  291|     displace(store, e)
  292|     if to in ("gone", "destroyed"):
  293|         _unmark(store, e)
  294|     e.data["touched"] = minute
  295|     entities.move(store, e, to, minute, why)
  296|     if entities.final(e):
  297|         if config.LODGING_AGREEMENTS and e.data.get("incarnation"):
  298|             from scenes import lodging_agreement
  299|             cause = "faded" if to == "gone" and why == "faded" else to
  300|             lodging_agreement.release_object(store, e.ref, e.data["incarnation"], cause, minute)
  301|         store.delete_entity(e.ref)
  302|     if config.LODGING_AGREEMENTS and actor_id and effect and e.data.get("incarnation"):
  303|         from engine import object_work
  304|         return object_work._record(actor_id, e, before, effect)

take(store, e, cid, minute): returns '' or 'heavy' / 'full' (the limit is objects.yaml carried_most, a number I did not
   read). On success:
 displace(store, e) (save_entity on other rows that anchored to it), _unmark (load_place/save_place if the mark must go),
   e.owner = cid,
 data touched, entities.move(store, e, "carried", ...) -> store.save_entity(e). e.place is NOT cleared: it keeps the place
   where it was
 lifted (READ, objects.py:250-255: no assignment to e.place). So a carried thing has owner = cid and place = its last place.
drop(store, e, place, minute): displace; with contract_pilot loads the holder (store.load_player(e.owner) when the owner is
   not the live
 actor) to set data["part"]; e.owner, e.place = "", place; entities.move(store, e, "here", ...) -> store.save_entity;
   optionally "broken";
 trim(). So a loose thing set down: state here, owner "", place = where it was set down.
change(store, e, to, minute, why, ...): ValueError for "carried" (use take) or a move the lifecycle forbids; displace;
   entities.move ->
 save_entity; when the new state is final (destroyed, gone) store.delete_entity(e.ref) (and a lodging release when
   LODGING_AGREEMENTS).
 entities.transition (entities.py:199-208) sets owner "" and deadline 0 when entering a final state.
States a loose thing can be in, with Entity.owner / Entity.place (READ from the code above):
 here     : owner "" (or the maker's id if made with owner), place = where it lies.         [make, drop, change(... "here")]
 carried  : owner = the character id, place = the last place it lay (take does not blank it). [take]
 hidden   : place where it lies; owner as before; found by change(..., "here") or take (lifecycle allows hidden -> carried).
 broken   : lies at place (LYING = ("here","broken")); owner as before; from here via change.
 destroyed / gone: the row is deleted by change(); nothing is left to read.

2.3 trim, displace (READ)

--- engine/objects.py:307-329
  307| def trim(store, place: str, minute: int) -> int:
  308|     """Unowned, unauthored things at a place: those untouched past fade_days go, then the oldest untouched past
     |       per_place. Returns how
  309|     many went."""
  310|     rows = [e for e in store.find_entities(kind="object", state=("here", "hidden", "broken"), place=place)
  311|             if not e.owner and e.data.get("made_by") != "authored"]
  312|     gone = [e for e in rows if _faded(e, minute)]
  313|     keep = sorted((e for e in rows if e not in gone), key=lambda e: (int(e.data.get("touched", e.since)), e.ref))
  314|     gone += keep[:max(0, len(keep) - int(O["per_place"]))]
  315|     for e in gone:
  316|         change(store, e, "gone", minute, "faded")
  317|     return len(gone)
  318|
  319|
  320| def displace(store, e) -> None:
  321|     """A sign ceases to mark its spot when the sign or its anchor is displaced (c151)."""
  322|     e.data.pop("placement", None)
  323|     if "physical_item" in e.data:
  324|         from engine import physical_placement
  325|         physical_placement.displaced(e)
  326|     for other in here(store, e.place):
  327|         if (other.data.get("placement") or {}).get("anchor") == e.ref:
  328|             other.data.pop("placement")
  329|             store.save_entity(other)

====================================================================================================
SECTION 3. engine/equipment.py
====================================================================================================

--- engine/equipment.py:57-95
   57| def equip(c: Character, item: Item) -> str:
   58|     """Equip an item from the inventory. Returns a message. Displaced items go back to the inventory."""
   59|     error = check(c, item)
   60|     if error:
   61|         return error
   62|     b = items.base_of(item)
   63|     slot = _target_slot(c, item)
   64|     displaced = []
   65|     if slot in c.equipment:
   66|         displaced.append(c.equipment.pop(slot))
   67|     if b.hands == 2 and "off_hand" in c.equipment:
   68|         displaced.append(c.equipment.pop("off_hand"))
   69|     c.inventory = [i for i in c.inventory if i.uid != item.uid] + displaced
   70|     c.equipment[slot] = item
   71|     put_away = f" You put away the {', '.join(d.name for d in displaced)}." if displaced else ""
   72|     return f"You equip the {item.name}.{put_away}"
   73|
   74|
   75| def unequip(c: Character, slot: str) -> str:
   76|     if slot not in c.equipment:
   77|         return f"Nothing is equipped in your {slot.replace('_', ' ')}."
   78|     item = c.equipment.pop(slot)
   79|     c.inventory.append(item)
   80|     return f"You put away the {item.name}."
   81|
   82|
   83| def find(c: Character, query: str, where: str) -> Item | None:
   84|     """Find an item by number (1-based) or by name in the inventory or equipment."""
   85|     pool = c.inventory if where == "inventory" else list(c.equipment.values())
   86|     q = query.strip().lower()
   87|     if q.isdigit() and where == "inventory":
   88|         n = int(q)
   89|         return pool[n - 1] if 1 <= n <= len(pool) else None
   90|     matches = [i for i in pool if q and (q in i.name.lower() or q == i.base)]
   91|     return matches[0] if len(matches) >= 1 else None
   92|
   93|
   94| def slot_of(c: Character, item: Item) -> str | None:
   95|     return next((s for s, i in c.equipment.items() if i.uid == item.uid), None)

equip(c, item): check(c, item) may refuse (level, attributes, two-hander, glass cannon) and returns the error string, nothing
   changed.
 Else: slot = _target_slot (ring_1 else ring_2 for rings; the base's slot otherwise). If the slot is taken,
   c.equipment.pop(slot) is
 displaced; a two-hander also pops off_hand. Then c.inventory = [every i whose uid != item.uid] + displaced (the displaced
   items are
 APPENDED, no capacity check, no merge) and c.equipment[slot] = item. The same Item object and the same uid move from the
   list to the dict.
 It never checks that `item` was in c.inventory: an item not in the pack is simply equipped (and filtering removes nothing).
   The whole
 stack would move for a stackable item, but gear stacks at 1 (stack_size).
unequip(c, slot): pops c.equipment[slot], c.inventory.append(item): same object, same uid, no capacity check, no merge.
find(c, query, where): read only; where "inventory": a 1-based digit string is an index, else the first item whose name
   contains the query or
 whose base equals it; where anything else: the same over c.equipment.values(). Returns the live item. slot_of: slot of a uid.

====================================================================================================
SECTION 4. Saving a character (storage/campaign.py, storage/playerstable.py)
====================================================================================================

--- storage/playerstable.py:21-21
   21| FIRST = Character.model_fields["id"].default           # the save's first character: the one that row has always held

--- storage/campaign.py:652-683
  652|     def player_exists(self) -> bool:
  653|         return self._players.exists()
  654|
  655|     @property
  656|     def active_player_slot(self) -> str:
  657|         """(c182) The physical row follows the bound character even if the first character was renamed."""
  658|         return self._player_row.get()
  659|
  660|     @contextmanager
  661|     def character_rows(self, actor_id: str):
  662|         # (c131) A renamed first character still owns the original slot; every other customer owns their own.
  663|         row = actor_id
  664|         record = self._players.text(actor_id)
  665|         if record is None and actor_id != FIRST:
  666|             row, record = FIRST, self._players.text(FIRST)
  667|         if not record or json.loads(record)["character"].get("id", FIRST) != actor_id:
  668|             yield False
  669|             return
  670|         token = self._player_row.set(row)
  671|         try:
  672|             yield True
  673|         finally:
  674|             self._player_row.reset(token)
  675|
  676|     def player_text(self, who: str | None = None) -> str | None:
  677|         """(f638) A character's record as it is stored, or None: for a caller that asks only whether it changed."""
  678|         return self._players.text(self._player_row.get() if who is None else who)
  679|
  680|     def characters(self) -> list[PlayerState]:
  681|         """(f733) Every character's record the save holds, in the order they were first saved (the one player's
     |       today), as written: for
  682|         what is read of them all at once, as the map an open puts back. The acting character's own is load_player's."""
  683|         return [self._player_from_row(slot, raw) for slot in self._players.ids() if (raw := self._players.text(slot))]

--- storage/campaign.py:688-724
  688|     @property
  689|     def versioned_actor_rows(self) -> bool:
  690|         if self.contract_pilot:
  691|             return True
  692|         if self._shared_actor_rows is None:
  693|             with self._lock:
  694|                 # (c198) Migration reads the character before it creates the entity registry.
  695|                 registry = self._db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND
     |       name='entities'").fetchone()
  696|                 present = bool(registry and self._db.execute(
  697|                     "SELECT 1 FROM entities WHERE kind IN ('shared_support','folio_kit','ferry') LIMIT 1").fetchone())
  698|                 if not self._depth:
  699|                     self._shared_actor_rows = present
  700|                 return present
  701|         return self._shared_actor_rows
  702|
  703|     def _player_from_row(self, slot, raw):
  704|         player = PlayerState.model_validate_json(raw)
  705|         if config.SHARED_CONSEQUENCES or config.DECLARATION_READING in {"graph", "direct"} or
     |       self.versioned_actor_rows:
  706|             player._host_row = (slot, raw)
  707|         return player
  708|
  709|     def load_player(self, who: str | None = None) -> PlayerState:
  710|         slot = self.active_player_slot if who is None else who
  711|         player = self._player_from_row(slot, self.player_text(slot) or "")
  712|         if self._memory_typed():                     # (f479) each hire's window, from their rows
  713|             from engine import memory
  714|             for m in player.party:
  715|                 if m.get("id") and "memories" not in m:
  716|                     m["memories"] = memory.hire_window(memory.records(self, f"hire:{m['id']}"))
  717|         return player
  718|
  719|     def require_current_player(self, player: PlayerState, slot: str, *, creating: bool = False) -> None:
  720|         seen = player._host_row
  721|         current = self.player_text(slot)
  722|         if seen == (slot, current) or (creating and current is None and (seen is None or seen[0] != slot)):
  723|             return
  724|         raise StalePlayer("The character's saved state changed while this action was being prepared.")

--- storage/campaign.py:737-771
  737|     def save_player(self, player: PlayerState, who: str | None = None) -> None:
  738|         """The acting character's record, the first; (f736) another the save holds by its id (`who`), as characters()
     |       reads it."""
  739|         with self.transaction():                     # the clock and turn count live beside the player; one without
     |       the other lost the time on reload
  740|             slot = self.active_player_slot if who is None else who
  741|             owner = player.character.id
  742|             if self.versioned_actor_rows:
  743|                 self.require_current_player(player, slot, creating=slot in {FIRST, owner})
  744|             body = json.loads(player.model_dump_json())
  745|             if body.get("hunt") is None:
  746|                 body.pop("hunt", None)
  747|             from engine import quarry
  748|             if any(p.mechanic in quarry.PERKS for p in player.character.passives):
  749|                 from engine import quarry_evidence
  750|                 quarry_evidence.keep_owner(self, owner, getattr(player, "quarry_ref", ""))
  751|             if player.public_persona:
  752|                 warrants = [r for r in body["heat"].values() if r.get("issued") and r.get("open")]
  753|                 if warrants:
  754|                     from engine import world_perks
  755|                     day_only = world_perks.owns(player.character, "nobody")
  756|                     for warrant in warrants:
  757|                         if day_only:
  758|                             warrant["day_only"] = True
  759|                         else:
  760|                             warrant.pop("day_only", None)
  761|             if self._memory_typed():                 # (f479) a hire's memories are rows; the player's record carries
     |       none of them
  762|                 for m, out in zip(player.party, body.get("party") or []):
  763|                     if m.get("id"):
  764|                         self._save_hire_memories(m, owner)
  765|                     out.pop("memories", None)
  766|                     out.pop("memories_unsaved", None)
  767|             self._players.put(body, slot)
  768|             self.save_meta()
  769|             if config.SHARED_CONSEQUENCES or config.DECLARATION_READING in {"graph", "direct"} or
     |       self.versioned_actor_rows:
  770|                 self._player_versions.setdefault(id(player), (player, player._host_row))
  771|                 player._host_row = (slot, text_of(body))

--- storage/campaign.py:324-324
  324|         self._player_row = contextvars.ContextVar("campaign_player_row", default=FIRST)

--- storage/playerstable.py:44-68
   44|     def __init__(self, store):
   45|         self._store = store
   46|
   47|     def other_warrant_heat(self, actor_id: str, alias_prefix: str, town: str, day: int) -> int:
   48|         return 0
   49|
   50|     def text(self, who: str = FIRST) -> str | None:
   51|         return self._store._kv_text(KEY) if who == FIRST else None
   52|
   53|     def exists(self, who: str = FIRST) -> bool:
   54|         return self.text(who) is not None
   55|
   56|     def ids(self) -> list[str]:
   57|         return [FIRST] if self.exists() else []
   58|
   59|     def put(self, body: dict, who: str = FIRST) -> None:
   60|         if who != FIRST:
   61|             raise ValueError(f"this save keeps one character's record: there is no row for '{who}'")
   62|         self._store._put(KEY, text_of(body))
   63|
   64|
   65| class TablePlayers:
   66|     """(f638) A row for each character. The same port as RowPlayers, answered the same for the first."""
   67|
   68|     def __init__(self, store):

--- storage/playerstable.py:82-102
   82|     def text(self, who: str = FIRST) -> str | None:
   83|         with self._store._lock:
   84|             row = self._store._db.execute(f'SELECT json FROM "{TABLE}" WHERE character_id = ?', (who,)).fetchone()
   85|         return row[0] if row else None
   86|
   87|     def exists(self, who: str = FIRST) -> bool:
   88|         return self.text(who) is not None
   89|
   90|     def ids(self) -> list[str]:
   91|         """The characters the save holds, in the order they were first saved."""
   92|         with self._store._lock:
   93|             return [r[0] for r in self._store._db.execute(f'SELECT character_id FROM "{TABLE}" ORDER BY rowid')]
   94|
   95|     def put(self, body: dict, who: str = FIRST) -> None:
   96|         with self._store._lock:
   97|             if body.get("public_persona") and any(r.get("issued") and r.get("open") for r in body.get("heat",
     |       {}).values()):
   98|                 self._store._db.execute(WARRANT_INDEX)
   99|             self._store._db.execute(f'INSERT INTO "{TABLE}" (character_id, place, json) VALUES (?, ?, ?) '
  100|                                     "ON CONFLICT(character_id) DO UPDATE SET place = excluded.place, json =
     |       excluded.json",
  101|                                     (who, place_of(body), text_of(body)))
  102|

In plain words, how a slot is chosen from a character id:
 - A "slot" is the key of a row in the players table (character_id). FIRST is Character.model_fields["id"].default, which is
   "player"
   (core/models.py:257: id: str = "player"). The slot is NOT derived from the Character.id inside the record.
 - save_player(player, who=None): slot = active_player_slot when who is None, else `who` itself, used as the row key.
   active_player_slot is a
   ContextVar (campaign.py:324 default FIRST), set only inside `with store.character_rows(actor_id) as ok:`, which picks row
   = actor_id when
   that row exists, else FIRST for a renamed first character, and yields False (no binding) when the stored record's
   character id is not
   actor_id (campaign.py:661-674).
 - For the first character: who may be omitted (slot FIRST = "player"), or "player". If the first character was renamed, the
   slot is STILL
   FIRST ("player"): who must be "player" (not the new id), or the call must run inside character_rows(<new id>), which maps
   to FIRST.
   GUESSED from the code at 661-674 and 737-742 (not run): passing who=<renamed id> would address a row that does not exist
   and
   TablePlayers.put would INSERT a second row for the same person.
 - For a second character: who = that character's id (its own row; TablePlayers.put inserts it on conflict-update). The table
   form is
   needed: RowPlayers.put raises ValueError for any who != FIRST (playerstable.py:59-62: "this save keeps one character's
   record").
 - What goes wrong if save_player(player) is called with no who for a character that is not the active one (READ and
   reasoned):
   slot = active_player_slot = FIRST (outside character_rows). owner = player.character.id (the second character's). The
   write goes to
   row FIRST: the second character's record OVERWRITES the first character's row. Guard: only when versioned_actor_rows is
   true is
   require_current_player(player, slot="player", creating=slot in {FIRST, owner}) run; the second player's _host_row is
   (second id, raw) != (FIRST, current text), and current is not None so the `creating` escape does not apply: StalePlayer is
   raised
   and nothing is written. When versioned_actor_rows is false (no shared_support/folio_kit/ferry entity and not
   contract_pilot) there is no
   check: the first row is silently replaced. (versioned_actor_rows, campaign.py:688-701.) The same call also does
   save_meta().
 - load_player(who): slot = who or active slot, reads the text; _player_from_row sets player._host_row = (slot, raw) when
   SHARED_CONSEQUENCES or DECLARATION_READING in {graph, direct} or versioned_actor_rows (campaign.py:703-707); save_player
   refreshes
   _host_row to (slot, new text) at its end (:769-771).
 - characters() exists (campaign.py:680-683): every row's PlayerState, in the order first saved, as written (reading only).
 - player_text(who): the stored text for who (or the active slot): campaign.py:676-678; require_current_player: :719-724
   (above).
Every caller that passes a character id to save_player (COUNTED by grep outside tools/sim; a call spanning lines might be
   missed):
 engine/court.py:84 (ws.acting)   engine/mercy.py:114 (actor_id)   engine/quarry.py:153 (actor_id)   engine/standing.py:255
   (actor_id)
 scenes/arc_actions.py:468 (self.acting)   scenes/dungeon_actions.py:276 (self.acting)   scenes/field_actions.py:148
   (actor_id), :216
 (self.acting)   scenes/gear_actions.py:31 (actor_id)   scenes/inventory_actions.py:975 (self.acting)
   scenes/law_actions.py:497 (actor)
 scenes/mentor_actions.py:326 (who, the other character, f836), :493 (cid), :766, :787, :854 (self.acting)
   scenes/road_actions.py:685
 (actor_id)   scenes/work_actions.py:301, :325 (actor_id)   scenes/work_barter.py:409 (actor)   scenes/world.py:1124 (cid,
   f736 "another
 character the save holds, under their own id")   tools/action_inference.py:124,139   tools/declaration_trial.py:139,159.
 tests: tools/sim/folio_seal_c200_test.py:148-149 saves both a giver (ws.acting) and a recipient (receiver.acting) in one
   transaction.
Note: giving ws.acting as who is the id of the acting character, which equals the slot only while the acting character is the
   first
 ("player") or its row is keyed by its own id (GUESSED for a renamed first character; see above).
 save_player with NO who is used by give_goods (inventory_actions.py:1070), on_drop (:471), on_store (:1099), on_retrieve
   (:1115),
 take_object (:414), on_pick_up (:497): all of them rely on the active slot being the acting character's.
Other stores (READ):

--- storage/campaign.py:1125-1133
 1125|     def load_place(self, place_id: str) -> PlaceState:
 1126|         with self._lock:
 1127|             row = self._db.execute("SELECT json FROM places WHERE id = ?", (place_id,)).fetchone()
 1128|         return PlaceState.model_validate_json(row[0]) if row else PlaceState(id=place_id)
 1129|
 1130|     def save_place(self, state: PlaceState) -> None:
 1131|         with self._lock:
 1132|             self._db.execute("INSERT INTO places (id, json) VALUES (?, ?) ON CONFLICT(id) DO UPDATE SET json =
     |       excluded.json",
 1133|                              (state.id, state.model_dump_json()))

--- storage/campaign.py:1145-1146
 1145|     def load_npc(self, npc_id: str) -> NPC:
 1146|         with self._lock:

--- storage/campaign.py:1218-1219
 1218|     def save_npc(self, npc: NPC) -> None:
 1219|         idx = _npc_index(npc)

save_place(state: PlaceState) keyed by state.id (INSERT ... ON CONFLICT UPDATE of the json); load_place(place_id) returns
   PlaceState(id=)
 when there is no row. save_npc(npc: NPC) keyed by npc.id (excludes memories, memory_total from json; stock is kept from the
   old row);
 load_npc(npc_id) raises FileNotFoundError when absent. NPC.possessions: list[Item] and possession_givers: dict uid ->
   character id,
 known_givers: list (npc/models.py:147-149). PlayerState.stash: list[Item] (campaign.py:95). PlaceState.ground: list[dict]
   (campaign.py:72).

====================================================================================================
SECTION 5. Capacity and the box: what reads the scene's own player
====================================================================================================

--- scenes/passive_hooks.py:28-36
   28|     def mech(self, mid: str) -> float:
   29|         return self.has(mid) or 0
   30|
   31|     def owns(self, mid: str) -> bool:
   32|         return self.has(mid) is not None
   33|
   34|     def companion_here(self) -> bool:
   35|         actor = self.player_of(self.acting)
   36|         return bool(presence.companions_here(actor) or (actor.character.bound_summon and not
     |       actor.character.bound_broken))

--- scenes/passive_hooks.py:186-189
  186|     def pack_slots(self) -> int:
  187|         from scenes.inventory_actions import R
  188|         extra = self.mech("light_pack") + (self.mech("pack_beast") if self.companion_here() else 0)
  189|         return R["pack_slots"] + round(extra)

--- scenes/world.py:545-548
  545|     def has(self, mechanic: str) -> float | None:
  546|         from engine import presence
  547|         actor = self.player_of(self.acting)
  548|         return pools.mechanic(actor.character, mechanic, companions=presence.companions_here(actor))

--- scenes/world.py:230-236
  230|     def player_of(self, actor_id: str):
  231|         """(f630) The record of a character in this scene, by id: where they stand, their sheet, their party. Code
     |       handed an id asks
  232|         here, never the scene's player; an id the scene holds no character for is refused."""
  233|         if actor_id != self.acting:                      # one character a scene until multiplayer M1
  234|             raise ValueError(f"this scene holds no character {actor_id!r}")
  235|         return self.player
  236|

--- engine/presence.py:48-50
   48| def companions_here(state) -> list:
   49|     """(c177) Only an active animal at the acting character's exact station lends its own abilities."""
   50|     return [c for c in state.character.companions if c.active and party.stationed_here(state, c.station)]

--- engine/pools.py:180-194
  180| def mechanic(c: Character, mechanic_id: str, *, companions: list[Companion] | None = None) -> float | None:
  181|     """Total value of a passive mechanic the character has, or None if they don't have it."""
  182|     found = [p.value for p in c.passives if p.mechanic == mechanic_id]
  183|     from engine import items
  184|     for item in c.equipment.values():
  185|         le = items.LEGENDARY.get(item.legendary_effect)
  186|         if le and le.world == mechanic_id:
  187|             found.append(le.value)
  188|         found += [v for k, v in ((item.trait or {}).get("world") or {}).items() if k == mechanic_id]
  189|     animals = c.companions if companions is None else companions
  190|     found += [comp.perks[mechanic_id] for comp in animals if mechanic_id in comp.perks]
  191|     from engine import sets
  192|     if mechanic_id in sets.world(c.equipment):
  193|         found.append(sets.world(c.equipment)[mechanic_id])
  194|     return sum(found) if found else None

--- scenes/inventory_actions.py:94-99
   94|     def stash_cap(self) -> int:
   95|         return R["stash_slots"] + property_rules.stash_bonus(self.player)
   96|
   97|     def can_store(self) -> bool:
   98|         return bool(getattr(self.place, "storage", False)) or \
   99|             (self.place.type == "guild" and self.guild_perks()["storage"]) or self.box_open()

--- engine/property.py:56-58
   56| def stash_bonus(player) -> int:
   57|     ups = {u for h in player.homes.values() for u in h["upgrades"]}
   58|     return sum(P["upgrades"][u].get("stash_bonus", 0) for u in ups)

--- scenes/field_actions.py:267-270
  267|     @property
  268|     def fld(self) -> dict:
  269|         return self.player.field
  270|

--- scenes/field_actions.py:923-928
  923|     def box_open(self) -> bool:
  924|         b = self.fld.get("box")
  925|         if b and b["until"] <= self.minutes:
  926|             self.fld.pop("box", None)
  927|             return False
  928|         return bool(b)

--- scenes/guild_actions.py:25-27
   25|     def guild_perks(self) -> dict:
   26|         return quests.perks(self.rank)
   27|

--- engine/quests.py:35-45
   35| def perks(rank: str) -> dict:
   36|     """Every perk from F up to this rank, added together."""
   37|     total = {"board": 0, "active": 0, "room_discount": 0, "shop_discount": 0, "reward_bonus": 0, "storage": False}
   38|     if not rank:
   39|         return total
   40|     for letter in LETTERS[:LETTERS.index(rank) + 1]:
   41|         for k, v in G["ranks"][letter]["perks"].items():
   42|             total[k] = (total[k] or v) if isinstance(v, bool) else total[k] + v
   43|     return total
   44|
   45|

--- scenes/world.py:261-263
  261|     @property
  262|     def place(self):
  263|         return self.world.places[self.player.location]

Which reads are of the scene's own player (READ), and what a by-id computation needs:
 mech(mid) = has(mid) or 0. has(): actor = self.player_of(self.acting) (always the scene's acting character), then
   pools.mechanic(
   actor.character, mid, companions=presence.companions_here(actor)). By id: pools.mechanic needs the Character record
   (passives,
   equipment, companions); companions_here needs the PlayerState (character.companions and party.stationed_here(state,
   c.station), so
   the state's station/spot). Pass in: the PlayerState of that character (not player_of(id), which raises for any id but the
   acting one).
 companion_here(): player_of(self.acting): presence.companions_here(actor) or character.bound_summon and not bound_broken. By
   id: same
   PlayerState.
 pack_slots(): R["pack_slots"] (global rule) + round(mech("light_pack") + (mech("pack_beast") if companion_here())). By id:
   the character's
   PlayerState; the rule number R is global.
 stash_cap(): R["stash_slots"] (global) + property_rules.stash_bonus(self.player): reads self.player.homes (the scene's own).
   By id:
   the PlayerState's .homes.
 can_store(): self.place.storage or (self.place.type == "guild" and self.guild_perks()["storage"]) or self.box_open().
   self.place is
   self.world.places[self.player.location], the scene's player's place. By id: the place of THAT character (state.location),
   the rank
   (guild_perks reads self.rank = self.player.guild_rank), and the field box. box_open() reads fld = self.player.field and
   self.minutes
   (the acting actor's clock); it also WRITES: fld.pop("box") when expired (in memory only, unless the player is then saved).
 fld: self.player.field (a dict on the scene's own PlayerState). By id: that character's PlayerState.field and the clock
   (self.minutes is
   actor.actor_of(self).clock.minutes, the acting actor's).
 guild_perks(): quests.perks(self.rank) = perks summed from F up to the rank (storage is a bool). By id: the rank string only.
 In short: everything above can be computed from (PlayerState of the character, world rules, minutes). The only scene state
   read is
 self.player / self.acting and self.minutes; nothing else. The by-id caller must hand in the PlayerState (loaded with
 store.load_player(who) or the live one), not rely on player_of.

====================================================================================================
SECTION 6. The handlers (scenes/inventory_actions.py unless noted)
====================================================================================================
Dispatch (READ, engine/actions.py:108-121): kinds drop (needed_by_rest=False), pick_up (default True), give (default True),
   store
 (False), retrieve (default True), discard (False); each is run by an on_<kind> handler (GUESSED name rule from the handler
   names) in an operation (scenes/world.py execute_deed).

6.1 to_pack: quoted in 1.8 (inventory_actions.py:61-86).

6.2 salvage (scenes/passive_hooks.py)

--- scenes/passive_hooks.py:285-291
  285|     def salvage(self, item) -> None:
  286|         """Salvager: gear sold or dropped gives back one unit of its material."""
  287|         if not self.owns("salvager") or item.good or item.base == "raw_material" or not item.material:
  288|             return
  289|         from engine import items
  290|         self.to_pack(items.make_raw(item.material))
  291|         console.ledger(f"Salvaged: 1 {items.MATERIALS[item.material].name}.")

6.3 on_drop, on_discard, on_pick_up

--- scenes/inventory_actions.py:451-498
  451|     def on_drop(self, intent, text: str) -> None:
  452|         if self.refuse_key(intent.item or text, "drop"):
  453|             return
  454|         if ref := getattr(intent, "_material_object", None):
  455|             self.drop_object(intent.item, text, bound_ref=ref)
  456|             return
  457|         if self.carried_named(intent.item or text) is not None:       # (f592) a thing in hand named in full comes
     |       before the pack's
  458|             self.drop_object(intent.item or text, text)
  459|             return
  460|         item = inv.take(self.pack, intent.item or text, max(1, intent.count))
  461|         if not item and self.drop_object(intent.item or text, text):
  462|             return
  463|         if not item:
  464|             self.refuse("You aren't carrying that.")
  465|             return
  466|         state = self.store.load_place(self.player.location)
  467|         inv.leave_on_ground(state, item, self.minutes)
  468|         operation.transfer(self.acting, "out", inv.label(item))
  469|         self.salvage(item)
  470|         self.store.save_place(state)
  471|         self.store.save_player(self.player)
  472|         console.ledger(f"Left here: {inv.label(item)}. Items left behind vanish after {R['ground_days']} days.")
  473|         self.narrate(f"The player sets down {inv.label(item)} and leaves it here.", text)
  474|
  475|     def on_pick_up(self, intent, text: str) -> None:
  476|         if ref := getattr(intent, "_material_object", None):
  477|             self.take_object(intent.item, text, bound_ref=ref)
  478|             return
  479|         state = self.store.load_place(self.player.location)
  480|         item = inv.pick_up(state, intent.item or text, self.minutes)
  481|         if not item and self.coin_word(intent.item or text):        # (f384) loot coin goes straight to the purse
  482|             self.refuse(f"There's no coin lying here. Any worth taking is already in your purse
     |       ({money.fmt(self.player.character.coins)}).")
  483|             return
  484|         if not item and self.take_object(intent.item or text, text):
  485|             return                                           # (f592) a thing lying here, made real by a ruling
  486|         good = inv.is_good(intent.item or "")
  487|         if not item and good:                                # (f677) one of the game's own goods, and none lies here:
     |       the engine says so
  488|             from engine import told                          # (f680) in the good's own name, never the line's words
  489|             self.refuse(told.say("none_here", self.store.meta.turn, thing=inv.good_name(good)))
  490|             return
  491|         if not item:                                         # not an item the game keeps: an ordinary bit of the
     |       scenery is narrated, and kept nowhere
  492|             from scenes import world_prompts as wp
  493|             self.narrate(wp.SCENERY_PICKUP.format(thing=(intent.item or "it").strip()), text)
  494|             return
  495|         self.store.save_place(state)
  496|         self.to_pack(item)
  497|         self.store.save_player(self.player)
  498|         self.narrate(f"The player picks up {inv.label(item)}.", text)

--- scenes/inventory_actions.py:239-250
  239|     def on_discard(self, intent, text: str) -> None:
  240|         key = self.find_key(intent.item or text)
  241|         if not key:
  242|             if inv.find(self.pack, intent.item or text) or self.carried_named(intent.item or text) is not None \
  243|                     or self.drop_object(intent.item or text, text):
  244|                 if inv.find(self.pack, intent.item or text) or self.carried_named(intent.item or text) is not None:
  245|                     self.on_drop(intent, text)
  246|                 return
  247|             self.refuse("You don't have that.")
  248|             return
  249|         kind = "quest" if key.kind == "quest" else "key"
  250|         self.ask_next("discard", f"{cap_first(key.name)} is a {kind} item. Discard it for good? (y/n)", item=key.name,
     |       text=text)   # (f460) the next line answers

on_drop for a pack item: inv.take(self.pack, name, max(1, intent.count)) (non exact, 1.4): the debit may be from another
   stack than the
 one found, the record carries first.uid and the TOTAL taken; leave_on_ground writes that record (uid kept) into the place's
   ground;
 operation.transfer(self.acting, "out", label) (a label, no uid); salvage(item) may call to_pack for a raw material (the SAME
   `item`
 argument is read, not reduced); save_place; save_player(self.player) with no `who`. No ledger.add row for the drop itself
   (only
 console.ledger text), so no uid reaches the turn's record. Count 0 or missing means 1.
on_pick_up: inv.pick_up(state, ...) (whole ground row, uid kept) then store.save_place(state) BEFORE to_pack(item); to_pack
   does add()
 which may split or merge (new uid on a new slot) and any leftover goes back on the ground. save_player. The ground row's uid
   and the pack
 uid are therefore normally different after a pick up (new slot) or the stack's (merge).
on_discard: for a KEY ITEM only (find_key); for an ordinary pack or carried thing it just calls on_drop (line 245). A key
   item asks a
 yes/no question: ask_next("discard", ..., item=key.name, text=text); on_answer_discard (:252-273) removes it from
   c.key_items and saves.

6.4 take_object, carried_named, drop_object (loose objects)

--- scenes/inventory_actions.py:398-449
  398|     def take_object(self, words: str, text: str, *, bound_ref: str = "") -> bool:
  399|         """(f592) A thing lying here (engine/objects.py) picked up: one that names a good becomes that good in the
     |       pack; any other is
  400|         carried as itself, unless it is too heavy to carry off or the character's hands are full. False when no thing
     |       here is meant."""
  401|         from engine import objects
  402|         here = objects.here(self.store, self.player_of(self.acting).location, self.minutes)
  403|         obj = next((e for e in here if e.ref == bound_ref), None) if bound_ref else objects.find(here, words)
  404|         if obj is None:
  405|             return False
  406|         if "physical_item" in obj.data:
  407|             from engine import physical_placement
  408|             self.refuse_for(self.acting, physical_placement.refusal()["text"], private=True)
  409|             return True
  410|         good = inv.is_good(obj.name)
  411|         if good and good in inv.GOODS:
  412|             objects.change(self.store, obj, "gone", self.minutes, "taken into the pack")
  413|             self.to_pack(inv.make_good(good))
  414|             self.store.save_player(self.player)
  415|             self.narrate(f"The player picks up {obj.name}.", text)
  416|             return True
  417|         why = objects.take(self.store, obj, self.acting, self.minutes)
  418|         if why:
  419|             self.failed(self.acting, why=why)   # (f839) not got: its mark on the turn's record
  420|         if why == "heavy":
  421|             self.narrate(f"The player tries to lift {obj.name}, but it is far too heavy to carry off; it stays where
     |       it lies.", text)
  422|         elif why == "full":
  423|             held = ", ".join(o.name for o in objects.carried(self.store, self.acting))
  424|             self.narrate(f"The player's hands are already full ({held}); {obj.name} stays where it lies.", text)
  425|         else:
  426|             row = ledger.add("carried", {"what": obj.name}, ref=obj.ref, say=f"The player carries {obj.name} now, in
     |       hand.")
  427|             operation.transfer(self.acting, "in", obj.name, row)
  428|             self.narrate(f"The player picks up {obj.name} and carries it.", text)
  429|         return True
  430|
  431|     def carried_named(self, words: str):
  432|         """(f592) The thing carried in hand these words name in full ("the rope ladder", not "the rope"), or None."""
  433|         from engine import objects
  434|         obj = objects.find(objects.carried(self.store, self.acting), words)
  435|         return obj if obj is not None and objects._words(words) <= objects._words(obj.name) else None
  436|
  437|     def drop_object(self, words: str, text: str, *, bound_ref: str = "") -> bool:
  438|         """(f592) A thing the character carries set down where they stand. False when they carry no such thing."""
  439|         from engine import objects
  440|         carried = objects.carried(self.store, self.acting)
  441|         obj = (next((e for e in carried if e.ref == bound_ref), None) if bound_ref else
  442|                self.carried_named(words) or objects.find(carried, words))
  443|         if obj is None:
  444|             return False
  445|         objects.drop(self.store, obj, self.player.location, self.minutes)
  446|         operation.transfer(self.acting, "out", obj.name)
  447|         ledger.add("left", {"what": obj.name}, ref=obj.ref, say=f"{obj.name} lies here now, set down by the player.")
  448|         self.narrate(f"The player sets down {obj.name} and leaves it here.", text)
  449|         return True

take_object: objects.here(...) finds an entity by bound_ref or words; a physical_item refuses (private refuse_for). A name
   that is a good
 (inv.is_good) becomes goods: objects.change(... "gone") deletes the entity row and to_pack(inv.make_good(good)) creates ONE
   new Item
 (new uid, quantity 1) in the pack: so loose-thing to pack = delete + create, no id carried over. Otherwise objects.take
   (state carried).
 failed(...) when objects.take returns a reason. ledger "carried" row with ref=obj.ref. drop_object: objects.drop(store, obj,
   location,
 minutes), operation.transfer, ledger "left" row with ref=obj.ref. Neither calls save_player (take_object's goods branch
   does, line 414).

6.5 on_store, on_retrieve

--- scenes/inventory_actions.py:1085-1116
 1085|     def on_store(self, intent, text: str) -> None:
 1086|         if self.refuse_key(intent.item or text, "store"):
 1087|             return
 1088|         if not self.can_store():
 1089|             self.refuse("There's no item box here.")
 1090|             return
 1091|         item = inv.take(self.pack, intent.item or text, max(1, intent.count or 99))
 1092|         if not item:
 1093|             self.refuse("You aren't carrying that.")
 1094|             return
 1095|         leftover = inv.add(self.player.stash, item, self.stash_cap())
 1096|         if leftover:
 1097|             inv.add(self.pack, leftover, self.pack_slots() + 1)
 1098|             console.note(f"The item box is full, so you keep {inv.label(leftover)} in your pack.")
 1099|         self.store.save_player(self.player)
 1100|         console.ledger(f"Stored: {inv.label(item)}. Item box {len(self.player.stash)}/{self.stash_cap()}.")
 1101|
 1102|     def on_retrieve(self, intent, text: str) -> None:
 1103|         held = inv.find(self.pack, intent.item or text) if (intent.item or "").strip() else None
 1104|         if held is not None and not inv.find(self.player.stash, intent.item or text):
 1105|             console.note(f"{cap_first(inv.label(held))} is already in your pack.")     # (f429) "I pocket the wand"
     |       just picked up: a yes
 1106|             return
 1107|         if not self.can_store():
 1108|             self.refuse("There's no item box here.")
 1109|             return
 1110|         item = inv.take(self.player.stash, intent.item or text, max(1, intent.count or 99))
 1111|         if not item:
 1112|             self.refuse("That isn't in your item box.")
 1113|             return
 1114|         self.to_pack(item)
 1115|         self.store.save_player(self.player)
 1116|         console.ledger(f"Took from the item box: {inv.label(item)}.")

on_store: inv.take(self.pack, name, max(1, intent.count or 99)) (non exact; count missing means up to 99, i.e. everything
   that stacks with
 the found one); then inv.add(self.player.stash, item, self.stash_cap()): merges into stash stacks (uid kept) or new slots
   (NEW uids);
 leftover is added back to the pack with capacity pack_slots()+1 (the return of that second add is ignored: GUESSED, a
   leftover that
 still does not fit would be lost; one slot was freed by the take for a single stack, so normally it fits). No ledger row, no
   credited, no
 transfer label. save_player (no who). The stash is PlayerState.stash (the player's own, not per place).
on_retrieve: the early return when the name is already in the pack and not in the box; can_store();
   inv.take(self.player.stash, ...)
 (non exact); then to_pack(item): so retrieving into a full pack puts the overflow on the ground here (to_pack's rule), told
   by a note.
 uid after retrieve: merged lot's uid or a NEW slot uid (add). The pack's `credited` is None here.

6.6 give_goods, give_to_hire

--- scenes/inventory_actions.py:1044-1083
 1044|     def give_goods(self, intent, text: str, npc, *, held=None, confirmed=False) -> None:
 1045|         """An ordinary gift transfers custody before the recipient answers."""
 1046|         who = self.acting
 1047|         player = self.player_of(who)
 1048|         pack = player.character.inventory
 1049|         bound = held is not None
 1050|         n = intent.count if bound else self.how_many(intent)
 1051|         if held is None:
 1052|             held = inv.find(pack, intent.item or text, unambiguous=True)
 1053|         if held is None:
 1054|             self.refuse("Kept." if inv.find(pack, intent.item or text) else "You aren't carrying that.")
 1055|             return
 1056|         if not bound and not confirmed:
 1057|             from scenes import custody_give
 1058|             if not custody_give.authorized(self, self.last_text or text, npc, items.display_name(held), n):
 1059|                 self.refuse("Kept.")
 1060|                 return
 1061|         moved = inv.move_lots(pack, npc.possessions, held.uid, n, R["pack_slots"])
 1062|         if not moved:
 1063|             self.refuse("Kept.", needed_by_rest=False if getattr(intent, "_compound", None) else None)
 1064|             return
 1065|         # (c169) The recipient's memory and next action must refer to the same physical gift.
 1066|         npc.possession_givers.update({lot.uid: who for lot in moved})
 1067|         if who not in npc.known_givers:
 1068|             npc.known_givers.append(who)
 1069|         self.store.save_npc(npc)
 1070|         self.store.save_player(player)
 1071|         from engine.domain_events import Gift
 1072|         n = sum(lot.quantity for lot in moved)
 1073|         item = moved[0].model_copy(update={"quantity": n})
 1074|         operation.transfer(who, "out", inv.label(item))
 1075|         self.notice(Gift(minute=self.minutes, place=player.location, witnesses=(npc.id,), npc=npc.id,
     |       name=npc.label(who),
 1076|                          item=self.counted(item, n), count=n), npc)
 1077|         if getattr(intent, "_compound", None):
 1078|             ledger.add("given", of=who, to=npc.id, item=item.uid, count=n, lots=[i.uid for i in moved],
 1079|                        say=f"The player gave {self.counted(item, n)} to {npc.label(who)}.", told=True)
 1080|         console.ledger(f"Gave {inv.label(item)} to {npc.label(who)}.")
 1081|         intent.target = npc.id
 1082|         intent.speech = (intent.speech.strip() + " " if intent.speech.strip() else "") + f"[They hand you
     |       {self.counted(item, n)}, asking nothing for it.]"
 1083|         self.on_talk(intent, text)

--- scenes/inventory_actions.py:766-817
  766|     def give_to_hire(self, m: dict, intent, text: str, *, held=None) -> None:
  767|         """(f420) Coin or a thing from the pack handed to a companion: it is theirs, they remember it, and what
     |       restores health, given
  768|         to one who is hurt, is used at once."""
  769|         from engine import party as rules
  770|         player = self.player_of(self.acting)
  771|         c, first, day = player.character, m["name"].split()[0], clock.day(self.minutes)
  772|         coin = held is None and bool(self.coin_word(intent.item or "") and not inv.find(self.pack, intent.item or ""))
  773|         if coin:
  774|             amount = self.coin_amount(intent.item or "") or self.coin_amount(text)
  775|             if not amount:
  776|                 self.refuse("How much? Say an amount.")
  777|                 return
  778|             if c.coins < amount:
  779|                 self.refuse(f"You only have {money.words(c.coins)}.")
  780|                 return
  781|             purse.move(c, -amount, "gift", to=m["id"], say=f"The player has handed {first} {money.words(amount)}; it
     |       is theirs now.")   # (f804) the amount told
  782|             console.ledger(f"Gave {first} {money.fmt(amount)}. Purse: {money.fmt(c.coins)}")
  783|             rules.remember(m, day, f"The player gave me {money.words(amount)}.", 2)
  784|             what, used = "some coin", False
  785|         else:
  786|             if held is not None:
  787|                 # (c170) Take the exact authorized lots; a hire's gift stays in their own existing gift memory.
  788|                 moved = inv.move_lots(c.inventory, [], held.uid, intent.count, len(c.inventory))
  789|                 item = moved[0].model_copy(update={"quantity": intent.count}) if moved else None
  790|             else:
  791|                 item = inv.take(self.pack, intent.item or text, 1)
  792|             if not item:
  793|                 if held is not None:
  794|                     self.refuse_for(self.acting, "Kept.", needed_by_rest=False)
  795|                 else:
  796|                     self.refuse("You aren't carrying that.")
  797|                 return
  798|             g = inv.GOODS.get(item.good) if item.good else None
  799|             used = bool(g and g.restores.get("health") and m.get("hp_frac", 1.0) < 1.0)
  800|             if used:
  801|                 before = m.get("hp_frac", 1.0)
  802|                 m["hp_frac"] = min(1.0, before + item.quantity * g.restores["health"] / 100)
  803|                 console.action_result(facts={"item": item.uid, "good": item.good, "consumer": m["id"], "consumed":
     |       True,
  804|                                              "health_fraction": {"before": before, "after": m["hp_frac"]}})
  805|             else:
  806|                 m.setdefault("given", []).append(inv.label(item))
  807|                 del m["given"][:-10]
  808|             console.ledger(f"Gave {first} {inv.label(item)}.")
  809|             rules.remember(m, day, f"The player gave me {inv.label(item)}" + (" when I was hurt, and I used it." if
     |       used else "."), 2)
  810|             what = inv.label(item)
  811|         m["bond"] = m.get("bond", 0) + 1
  812|         self.store.save_player(player)
  813|         if not coin:                                                     # (f804) coin's row is the move's, written
     |       where it moved
  814|             operation.transfer(self.acting, "out", what)
  815|             receipt = dict(of=self.acting, item=item.uid, count=item.quantity) if held is not None else {}
  816|             ledger.add("given", to=m["id"], **receipt, say=f"The player has handed {first} {what}" + (", and they use
     |       it at once." if used else "; it is theirs now."))
  817|         self.narrate(f"The player hands {first} {what}." + (f" {first} uses it at once." if used else ""), text)

give_goods: n = intent.count when bound (held passed by the compound path), else how_many(intent). held = the bound lot, or
   inv.find(pack,
 name, unambiguous=True). Unbound and not confirmed: custody_give.authorized(...) is called (see 6.8). Then
 move_lots(pack, npc.possessions, held.uid, n, R["pack_slots"]): NOTE the capacity passed is the player's BASE pack_slots
   rule (20), used
 as the NPC's slot limit. [] -> refuse "Kept.". The NPC's possessions get the whole lot (same uid, same object) or a split
   (new uid);
 possession_givers[lot.uid] = who for every moved lot; known_givers; save_npc then save_player (no who). Then item = moved[0]
   copy with
 quantity n = sum of moved quantities (uid of the first moved lot); only on a compound line is a ledger "given" row written,
   with
 item=item.uid, count=n, lots=[uid of every moved lot], of=who, to=npc.id. The ordinary line has only operation.transfer (a
   label) and
 console.ledger text. NOTE: the debit side (which source lot lost what) is not in any row.
give_to_hire: coin path moves purse (purse.move). Item path: held path: move_lots(c.inventory, [], held.uid, intent.count,
   len(c.inventory)):
 the destination is a throwaway list, so the goods vanish from the pack with no holder; item =
   moved[0].model_copy(quantity=intent.count).
 Unbound path: inv.take(self.pack, name, 1): count is fixed at 1 (intent.count ignored). A hire keeps only a label:
   m["given"].append(
 inv.label(item)) (last 10), or the item is "used" at once (health restored, hp_frac). console.action_result(facts={item,
   good, consumer,
 consumed, health_fraction}) is written when it is used. ledger.add("given", to=m["id"], of, item=item.uid, count) only on
   the held path.
 save_player(player) (no who).

6.7 contract_asks, on_answer_give_wanted, how_many, counted, find_key, refuse_key

--- scenes/inventory_actions.py:980-1003
  980|     def contract_asks(self, intent, text: str, to: str, name: str) -> bool:
  981|         """(f676) Goods a held contract asks for: given to the one who pays and enough of them, they hand it in; given
     |       to anyone else
  982|         (a companion too), or too few, the game asks first. False when no contract asks for them: the giving goes
     |       on."""
  983|         wanted = self.contract_wanting(intent.item or text, to)
  984|         if wanted is None:
  985|             return False
  986|         q, pays, ready, have = wanted
  987|         if pays and ready:                                    # (f676) to the one who pays: on_talk's turn_in hands it
     |       in
  988|             import config
  989|             if config.deed_rules_enabled():
  990|                 from scenes import quest_handover
  991|                 held = inv.find(self.player_of(self.acting).character.inventory, intent.item, unambiguous=True)
  992|                 quest_handover.propose_give(self, to, held, intent.count, str(q["id"]))
  993|                 return True
  994|             intent.target = to
  995|             self.on_talk(intent, text)
  996|             return True
  997|         from engine import told
  998|         goods = self.counted(inv.find(self.pack, intent.item or text), max(1, self.how_many(intent) or 1))
  999|         whose = f"{q['issuer_name']}'s" if not q["guild"] else "the guild's"
 1000|         self.ask_next("give_wanted", told.say("give_short" if pays else "give_wanted", self.store.meta.turn,
     |       goods=goods, whose=whose,
 1001|                                               title=q["title"], name=name, held=have, count=q["count"]),
 1002|                       target=to, item=intent.item or text, count=intent.count or 0, text=text)
 1003|         return True

--- scenes/inventory_actions.py:1021-1042
 1021|     def on_answer_give_wanted(self, asked: dict, text: str):
 1022|         """(f676) The answer to 'give a contract's goods to them anyway?': yes gives them, no keeps them."""
 1023|         from engine import questions
 1024|         yes = questions.yes_no(text)
 1025|         if yes is None:
 1026|             return None
 1027|         if not yes or (R["bind_typed_trades"] and self.market_people_here()):
 1028|             console.note("Kept.")
 1029|             return True
 1030|         d = asked["data"]
 1031|         from llm.contracts import ActionIntent
 1032|         intent = ActionIntent(kind="give", target=d.get("target") or "", item=d.get("item") or "",
     |       count=d.get("count") or 0)
 1033|         hire = self.hire_by_id(intent.target) if intent.target.startswith("hire:") else None
 1034|         if hire is not None and self.player_of(self.acting).party_mode == "with":
 1035|             self.give_to_hire(hire, intent, d.get("text") or text)
 1036|             return True
 1037|         npc = next((n for n in self.present if n.id == intent.target), None)
 1038|         if npc is None:
 1039|             self.refuse("There's no one here to give that to.")
 1040|             return True
 1041|         self.give_goods(intent, d.get("text") or text, npc, confirmed=True)
 1042|         return True

--- scenes/inventory_actions.py:182-210
  182|     @staticmethod
  183|     def how_many(intent) -> int:
  184|         """(f545's review) How many of a thing the player asks to hand over: the understanding's own count when it
     |       gives one, else a figure
  185|         in the item's own words ("3 candles", "three candles"); 1 otherwise - never a figure the line says of
     |       something else ("the 2nd
  186|         guard", "I paid twenty copper", "at ten bells")."""
  187|         from engine import mentor
  188|         n = int(getattr(intent, "count", 1) or 1)
  189|         if n > 1:
  190|             return min(int(R["most_at_once"]), n)
  191|         for w in re.findall(r"\d+|[a-z]+", re.sub(r"\s+x\d+\s*$", "", (intent.item or "").lower())):   # "draught x3"
     |       is what is carried
  192|             k = int(w) if w.isdigit() else mentor.WORD_NUM.get(w)
  193|             if k:
  194|                 return max(1, min(int(R["most_at_once"]), k))
  195|         return 1
  196|
  197|     @staticmethod
  198|     def counted(item, n: int) -> str:
  199|         """A thing handed over, as a person would say it: "a candle"'s name alone for one, "three candles" for more."""
  200|         from engine import items as _items, mentor
  201|         from engine import quests
  202|         name = _items.display_name(item)
  203|         if n <= 1:
  204|             return name
  205|         good = inv.GOODS.get(item.good or "")
  206|         if (good is not None and good.mass) or item.base == "raw_material":
  207|             return f"some {name}"                                       # (f545's review) "some salt", "some raw iron"
  208|         word = next((w for w, k in mentor.WORD_NUM.items() if k == n), str(n))
  209|         head, of, rest = name.partition(" of ")                         # "three tomes of the second circle"
  210|         return f"{word} {head if head.endswith('s') else quests.plural(head)}{of}{rest}"

--- scenes/inventory_actions.py:134-155
  134|     def find_key(self, name: str) -> KeyItem | None:
  135|         words = [w.rstrip("s") for w in name.lower().split() if w not in ("the", "my", "a", "an", "of")]
  136|         best, score = None, 0
  137|         for k in self.player.character.key_items:
  138|             hit = sum(1 for w in words if w and w in k.name.lower())
  139|             if hit > score:
  140|                 best, score = k, hit
  141|         return best
  142|
  143|     def refuse_key(self, name: str, what: str) -> bool:
  144|         """If the player names a key item for something key items can't do, say so. Returns True if refused."""
  145|         if inv.find(self.pack, name):
  146|             return False
  147|         key = self.find_key(name)
  148|         if key:
  149|             self.refuse(f"{cap_first(key.name)} is a {'quest' if key.kind == 'quest' else 'key'} item. You can't
     |       {what} it.")
  150|             return True
  151|         return False
  152|
  153|     NOT_STORY = ("stew", "soup", "bread", "meal", "food", "ale", "beer", "wine", "drink", "meat", "potion", "draught",
  154|                  "tonic", "bandage", "salve", "coin", "gold", "silver", "copper", "money", "sword", "axe", "spear",
     |       "bow",
  155|                  "dagger", "armor", "armour", "shield", "helm", "hammer", "mace", "staff")

how_many: reads intent.count (capped at R["most_at_once"]), else a number word or digit in the item words, else 1. counted: a
   display
 string only. find_key / refuse_key: key items (c.key_items) only; refuse_key returns False when inv.find(pack, name) hits
   first.
give_wanted question data (READ, 6.7 and ask_next below): {"kind": "give_wanted", "question": <text>, "speaker": "", "turn":
   meta.turn,
 "data": {"target": to, "item": intent.item or text, "count": intent.count or 0, "text": text}}. No uid, no lot, no quantity
   read from the pack.
 on_answer_give_wanted rebuilds ActionIntent(kind="give", target, item, count) and calls give_to_hire (hire) or
   give_goods(confirmed=True),
 which FINDS the lot again by name (held None): the lot is re-chosen at answer time, not remembered.

6.8 custody_give.authorized, ask_next, question storage

--- scenes/custody_give.py:34-80
   34| def authorized(scene, declaration, npc, item_name, count, *, recipient=None, clarified="", prior=None, contract=None):
   35|     who = scene.acting
   36|     visible = custody_address.visible_people(scene, who)
   37|     target = recipient if recipient is not None else npc.id
   38|     if target not in visible or (npc is not None and not any(n.id == target and not n.gone for n in scene.present)):
   39|         return False
   40|     refs = {key: f"p{i}" for i, key in enumerate(visible)}
   41|     intended = refs[target]
   42|     people = {refs[key]: [s.lstrip("~") for s in aliases] for key, aliases in visible.items()}
   43|     partner = refs.get(scene.partner.id, "") if scene.partner else ""
   44|     # (c169) The reader must find the addressee without being told which NPC the original plan selected.
   45|     context = {"declaration": declaration, "people": people,
   46|                "current_interlocutor": partner, "proposed_transfer": {"item": item_name, "count": count}}
   47|     if contract is not None:
   48|         context["ready_contract"] = {"work": contract["title"], "item": item_name, "count": contract["count"]}
   49|     if prior:
   50|         context["prior_result"] = prior
   51|         context["prior_target_ref"] = refs.get(prior.get("target"), "")
   52|     if clarified:
   53|         if custody_address.public_id(visible, clarified) != target:
   54|             return False
   55|         context["player_answer_to_who"] = clarified
   56|     try:
   57|         system = SYSTEM.format(conditional="still conditional" if prior else "conditional")
   58|         if clarified:
   59|             system += " Use player_answer_to_who only to fill the previous request's missing recipient."
   60|         if contract is not None:
   61|             system += (" Giving these contracted goods directly to the payer ordinarily surrenders them for the "
   62|                        "existing job and its established reward. A plain immediate handover can authorize that. "
   63|                        "Withhold if the player expressly intends a separate personal gift, declines the settlement, "
   64|                        "or proposes a different deal. Independently identify the actual addressee.")
   65|         if recipient is not None:
   66|             system += (" In count independently identify how many are actually being given, one for an "
   67|                        "unqualified singular article. If withholding, return zero.")
   68|         if prior:
   69|             system += (" For an action governed by an earlier outcome, compare every stated condition to "
   70|                        "prior_result. Choose give_now if those facts establish the entire condition as "
   71|                        "written and the gift is outright and immediate. A different or uncertain event, "
   72|                        "opposite result or additional unsettled term calls for withhold.")
   73|         answer = generate("audit_compare", system, json.dumps(context, ensure_ascii=False),
   74|                           ScopedGiftInstruction if recipient is not None else GiftInstruction,
   75|                           temperature=0.0, retries=0, max_tokens=90, outside=True)
   76|     except LLMError:
   77|         return False
   78|     return (answer.decision == "give_now" and custody_address.public_id(people, answer.recipient) == intended
   79|             and (recipient is None or answer.count == count)
   80|             and custody_address.bound(people, clarified or declaration, intended, answer.addressed_as,
     |       partner=partner))

authorized(): YES it calls the model. generate("audit_compare", SYSTEM, <json context>, GiftInstruction or
   ScopedGiftInstruction,
 temperature=0.0, retries=0, max_tokens=90, outside=True) at custody_give.py:73-75, through llm/gateway.py generate (the
   gateway task
 "audit_compare"); LLMError returns False. Is "audit_compare" under asked_outside in data/rules/budget.yaml? NO (COUNTED: the
   word appears
 in budget.yaml only in the tasks table at line 47, need: required; the asked_outside list at lines 31-41 does not contain
   it):

--- data/rules/budget.yaml:31-41
   31| asked_outside: [npc_conversation, npc_decide, npc_profile, work_offer_read, work_barter_decide, dialogue_frame,
     |       npc_parting,
   32|                 hire_chat, mentor_chat, mentor_speech, mentor_voice, canon_extract, canon_check,            # (f488)
     |       the hires' and Maren's
   33|                 exchange, overheard, pair_dynamic, persona_details,                                          # (f489)
     |       the party among themselves
   34|                 combat_interpret,                                                                            # (f497)
     |       the fight's reading of the line
   35|                 combat_opening, combat_narrate, combat_aftermath, goddess_line,                              # (f498)
     |       the fight's tellings
   36|                 loot_name, legendary_name, accessory_name, named_spell, spell_rank,                           # (f502)
     |       the naming of finds and spells
   37|                 situation_parts, situation_agree,                                                            # (f546)
     |       a situation's parts, at its birth
   38|                 act_ruling,                                                                                  # (f594)
     |       an act's ruling
   39|                 event_judge,                                                                                 # (f597)
     |       a situation's ruling
   40|                 npc_remark, read_trade_passage,                                                              # (c128)
     |       the reading of a proposed trade passage
   41|                 relief_check]                                                                                # (c210)
     |       whether a line could relieve a road need

--- llm/gateway.py:204-213
  204|     if asked.wanted(task):                          # (f485) an operation needs it: asked outside its transaction, and
     |       the operation run again
  205|         from engine.prompt import Prompt
  206|         k = asked.key(task, system, user.render() if isinstance(user, Prompt) else str(user), getattr(schema,
     |       "__name__", ""))
  207|         from engine import hygiene, purse
  208|         seen = purse.reading() if task in hygiene.NARRATOR else None   # (f806) what its operation moved, before the
     |       stand-down takes it back
  209|         return asked.call(task, k, lambda: purse.held(seen, lambda: generate(task, system, user, schema, temperature,
     |       retries,
  210|                                                                              validation_context, max_tokens,
     |       relaxed_context, _quiet)),
  211|                           outside=outside)  # (c158) A checked page may need the ordinary narrator before its action
     |       can be committed.
  212|     budget.allow(task, _chars(system, user))
  213|     operation.note_legacy(task)                     # (f470) made inside an operation's transaction: the ratchet's
     |       residue

 Effect (READ): asked.wanted(task) is false for audit_compare, so `outside=True` changes nothing; the call runs inline, and
   when an
 operation is open it is recorded by operation.note_legacy(task) (gateway.py:213). Where authorized runs: (a) compound path:
   from
 custody_give.prepare(), reached from prepare_give (inventory_actions.py:861-864) which prepare_step runs BEFORE the
   operation (world.py
 :2198-2253); on_give then only calls custody_give.live() and give_goods(held=held), so no call inside. (b) ordinary line:
 give_goods(...) at inventory_actions.py:1058, in the handler, INSIDE the action's operation (execute_deed's resolve,
   world.py:2173-2194), when
 not bound and not confirmed. That is a model call made inside a transaction (the thing f470 says new code must not do). The
   test
 tools/sim/prepared_470_test.py:36 lists audit_compare as an understanding task it expects NOT to be asked inside an
   operation (line 132);
 whether any test drives path (b) was not checked (GUESSED that it is not driven).

--- scenes/world.py:3254-3267
 3254|     def ask_next(self, kind: str, question: str, show: bool = True, speaker: str = "", data: dict | None = None,
     |       **more) -> None:
 3255|         """(f460) The world asks the player something, and the question ends the line: nothing more of the line is
     |       done (halted), the
 3256|         question is kept in the save (storage/campaign.py save_question: a rollback takes it back, a save closed on it
     |       asks again when it
 3257|         opens, a #command typed meanwhile runs and leaves it standing), and the next line typed answers it: handle()
     |       hands that line to
 3258|         on_answer_<kind>(asked, text) before anything else reads it. A handler returns True when the line was the
     |       answer (the turn is
 3259|         spent on it), False when it was not and the handler has said so in the world's words, None when it was not and
     |       nothing was said
 3260|         (handle() lets the question go with a line from data/rules/questions.yaml); either way the line is then read
     |       as new. `data` is
 3261|         what the handler needs to finish, JSON only: ids and names, never objects. `show` False when the site has
     |       spoken the question
 3262|         itself (in someone's voice); the question is kept for the re-ask at open either way. engine/questions.py has
     |       the whole of it."""
 3263|         if show:
 3264|             console.note(question)
 3265|         self.store.save_question({"kind": kind, "question": question, "speaker": speaker, "turn":
     |       self.store.meta.turn,     # (f461) speaker: whose voice it is re-asked in
 3266|                                   "data": {**(data or {}), **more}}, self.acting)
 3267|         self.halted = True

--- storage/campaign.py:850-882
  850|     def load_question(self, who=None) -> dict | None:
  851|         question = self._kv("question")
  852|         if who is None:
  853|             return question
  854|         own = self._kv(f"pending_question:{who}")
  855|         if own or not question:
  856|             return own
  857|         return question if (self._question_owner(question) or self._first_question_actor()) == who else None
  858|
  859|     def save_question(self, question: dict, who=None) -> None:
  860|         with self.transaction():
  861|             key = "question"
  862|             if who is not None:
  863|                 old_owner = self._question_owner(self._kv(key))
  864|                 if who != self._first_question_actor():
  865|                     if old_owner == who:
  866|                         self._drop(key)
  867|                     key = f"pending_question:{who}"
  868|                 elif old_owner not in (None, who) or self._kv(f"pending_question:{who}"):
  869|                     key = f"pending_question:{who}"
  870|             self._put(key, json.dumps(question, ensure_ascii=False))
  871|
  872|     def clear_question(self, who=None) -> None:
  873|         with self.transaction():
  874|             if who and self._kv(f"pending_question:{who}"):
  875|                 self._drop(f"pending_question:{who}")
  876|             elif who is None:
  877|                 self._drop("question")
  878|             else:
  879|                 question = self._kv("question")
  880|                 if question and (self._question_owner(question) or self._first_question_actor()) == who:
  881|                     self._drop("question")
  882|

ask_next stores {"kind", "question", "speaker", "turn", "data": {**data, **more}} via store.save_question(question,
   self.acting), sets
 self.halted = True. The question is a kv row: key "question", or "pending_question:<who>" for a character who is not the
   first (rules
 in save_question at 859-870); a rollback of the operation takes it back (comment at campaign.py:796-798). load_question(who)
   reads it,
 clear_question(who) drops it. It is cleared by the next typed line's handler (handle() routes the line to on_answer_<kind>).

====================================================================================================
SECTION 7. What step 1 of a line did, as step 2 can learn it
====================================================================================================

--- ui/console.py:480-492
  480| def action_result(message: str | None = None, *, facts: dict | None = None) -> None:
  481|     """(c138) An action's own result can follow its character, including an update shown only by a pane."""
  482|     from engine import operation
  483|     op = operation.current()
  484|     if message is not None:
  485|         mark = len(op.held) if op is not None else 0
  486|         note(message)
  487|         if op is not None and len(op.held) > mark:
  488|             name, args, _ = op.held[mark]
  489|             if name == "note":
  490|                 op.result_note = args[0]
  491|     if op is not None and facts:
  492|         op.result_facts = facts

--- engine/operation.py:54-55
   54|     result_note: str = ""           # (c138) Only explicit game results can follow this actor to another screen.
   55|     result_facts: dict = field(default_factory=dict)

console.action_result(message=None, *, facts=None): optional note text (also stored as op.result_note: the first held "note"
   call) and
 `facts` stored as op.result_facts = facts (REPLACES the dict). Who reads it (COUNTED by grep, all READ):
   storage/input_outcomes.py:118-119
 puts result_note and result_facts (only for the actor's own operation) into the finished input's receipt;
   engine/operation.py:79-95
 (Operation.record) keeps ONLY action_contract and shared_support out of result_facts into the saved record;
   engine/deed_history.py:28,
 engine/action_contracts.py:116, scenes/road_actions.py:91, scenes/pack_observation.py:97 and purchase_writes.py:396 read
   specific keys.
 The facts given in the inventory handlers (give_to_hire, on_use) are {"item": uid, "good", "consumer", "consumed", ...}: a
   uid of the
 lot but not the debit lots. Nothing in the compound code reads result_facts["item"] (not seen in my greps).

7.1 receipt_of, receipt, condition, _compound_returned_lots

--- scenes/compound_turn.py:36-70
   36|     part = step._compound
   37|     if not part.depends_on:
   38|         return None
   39|     for prior in reversed(ws.line_ops):
   40|         if (prior.actor == ws.acting and getattr(prior, "compound_occurrence", 0) == part.depends_on
   41|                 and prior.state == "committed"):
   42|             return receipt_of(prior)
   43|     return getattr(step, "_compound_receipts", {}).get(str(part.depends_on))
   44|
   45|
   46| def receipt_of(op):
   47|     moved = any(row["kind"] in {"given", "gained"} and row.get("count", 0) > 0 for row in op.rows)
   48|     refused = op.undone or any(row["kind"] in {"not_done", "refused", "failed"} for row in op.rows)
   49|     effect = getattr(op, "compound_effect", "")
   50|     success = None
   51|     if effect == "tend":
   52|         success = any(r["kind"] == "tended" and r.get("of") == op.actor for r in op.rows)
   53|     elif effect in {"give", "return", "handin"}:
   54|         success = moved
   55|     elif effect in {"buy", "hold", "follow"}:
   56|         success = bool(op.did)
   57|     lots = [uid for row in op.rows if effect == "return" and row["kind"] == "gained" and row.get("of") == op.actor
   58|             for uid in row.get("lots", [])]
   59|     status = next((r["custody_status"] for r in op.rows if r.get("custody_status")), "")
   60|     declined = status == "keep" if moved or status in {"keep", "give_now"} else None
   61|     result = dict(operation=op.id, actor=op.actor, effect=effect, target=getattr(op, "compound_target", ""),
   62|                   source=getattr(op, "compound_source", ""),
   63|                   item=getattr(op, "compound_item", ""), count=getattr(op, "compound_count", 0),
   64|                   transfer=moved, success=False if refused else success, declined=declined, returned_lots=lots,
   65|                   returned_name=getattr(op, "compound_item", "") if lots else "")
   66|     if effect == "handin":
   67|         result["contract"] = next((r["contract"] for r in op.rows if r["kind"] == "given" and r.get("contract")), "")
   68|         result["reward_copper"] = sum(r["amount"] for r in op.rows if r["kind"] == "received" and r.get("why") ==
     |       "reward"
   69|                                      and r.get("by") == result["target"])
   70|     return result

--- scenes/compound_turn.py:102-123
  102|     part = step._compound
  103|     if part.depends_on:
  104|         proof = receipt(ws, step)
  105|         if part.requires not in {"transfer", "success"} or proof is None:
  106|             return "question"
  107|         gate = required_result(step, proof)
  108|         if gate != "ready":
  109|             return gate
  110|         step._compound_prerequisite_met = True
  111|         if part.uses_result and not proof.get("returned_lots"):
  112|             return "unperformed"
  113|         if step.kind == "use" and part.requires == "transfer" and proof.get("returned_lots"):
  114|             from engine import inventory
  115|             lots = proof["returned_lots"]
  116|             pack = ws.player_of(ws.acting).character.inventory
  117|             returned = [item for item in pack if item.uid in lots]
  118|             if part.uses_result or step.item == proof.get("returned_name") or inventory.find(returned, step.item,
     |       unambiguous=True):
  119|                 step._compound_returned_lots = tuple(lots)
  120|                 if not returned:
  121|                     return "unperformed"
  122|     if part.requires == "unresolved" or (step.kind == "give" or part.mode == "return") and not part.target:
  123|         return "question"

intent._compound is a Part (scenes/compound_routing.py:315, assigned to each step when the line was read as a compound of
   several
 deeds): fields used: depends_on, requires, uses_result, mode, target, item, count, source, terms, guard, occurrence, deed.
 receipt(ws, step): the receipt of the step this one depends on: the latest committed operation in ws.line_ops by this actor
   whose
 compound_occurrence == part.depends_on, passed to receipt_of; else step._compound_receipts (restored from a question).
 receipt_of(op): a dict built ONLY from the operation's ledger ROWS (op.rows): transfer = any "given"/"gained" row with count
   > 0;
 success; returned_lots = the `lots` of "gained" rows of this actor, only when effect == "return" (custody_return.py:350
   writes lots=);
 declined; contract and reward for a handin. It carries NO debited lots and NO credited ids of a give, a drop or a store.
 _compound_returned_lots (set at compound_turn.py:119): a tuple of uids from the PRIOR step's receipt returned_lots, set on a
   "use" step
 whose prerequisite is a "return": inventory_actions.py:295-297 (on_use) picks the pack item with that uid (so the later step
   uses
 the exact lot that came back), :316 uses take_item(exact=True) on it, and :386 passes held=item to give_to_hire. Only the
   "return" effect
 fills returned_lots, so only a return can name a lot to a later step; a give, a drop, a pickup, a store do not.
 required_result(): a second model reading (generate("audit_compare", ...)) of the guard against this receipt
   (compound_turn.py:73-97).

7.2 line_ops, failure and halting

--- scenes/world.py:130-132
  130|         self.halted = False           # an action failed or the situation changed: stop the chain
  131|         self.line_ops: list = []      # (f463) the operations of the line being played that committed, in order
  132|         self.line_failed: list = []   # (f463) ...and the one that did not, if any

--- scenes/world.py:1852-1852
 1852|             self.line_ops.append(op)

--- scenes/world.py:2074-2083
 2074|     def abandon(self, op, pending0: list, world: bool = False, fight0=None) -> None:
 2075|         """(f463) An operation did not stand: its rows go (the rest of the line's stay), the session gives back what
     |       the database never
 2076|         held, the store is reloaded, the narration it queued for the passage is dropped, its held lines with it, and
     |       the line is halted:
 2077|         what came before it stands, nothing after it is done. (f466) A world operation's failure halts nothing: the
     |       world's operations
 2078|         after it run all the same, each apart."""
 2079|         if op is not None:
 2080|             (self.line_world_failed if world else self.line_failed).append(op)
 2081|         self.give_back(op, pending0, fight0)
 2082|         if not world:
 2083|             self.halted = True

--- scenes/world.py:2858-2881
 2858|     def refuse_for(self, actor_id: str, say: str, needed_by_rest: bool | None = None, shown: bool = True, *, private:
     |       bool = False) -> None:
 2859|         """(f839) refuse() for this character's step: its row keeps what the step was after and whose it was
     |       (engine/act.py reads them);
 2860|         `shown` False when the page has already been told why, so the reason is not read twice: a ledger row alone,
     |       never the refusal log
 2861|         (which keeps the refusals the page shows)."""
 2862|         from engine import actions, refusals
 2863|         st = self.step
 2864|         kind = getattr(st, "kind", "") if st is not None else ""
 2865|         what = (getattr(st, "summary", "") or "").strip() if st is not None else ""
 2866|         reason = hygiene.undash(" ".join(say.split())).rstrip(".")
 2867|         ledger.add("refused", step=kind, what=what, why=reason, after=self.after_of(st), of=actor_id,
 2868|                    **({"visible_to": [f"character:{actor_id}"]} if private or getattr(st, "_compound", None) else {}),
 2869|                    say=(f"NOT DONE, never show it done: {what} ({reason})." if what else f"NOT DONE, never show it
     |       done: {reason}."))
 2870|         if shown:
 2871|             console.note(say)
 2872|             refusals.note("refused", self.last_text or "", f"{kind or 'outside a plan'}: {reason}",
     |       self.player_of(actor_id).location,
 2873|                           self.store.meta.turn)
 2874|         if needed_by_rest is None:
 2875|             needed_by_rest = False if getattr(st, "_compound", None) else (actions.BY_KIND[kind].needed_by_rest if
     |       kind in actions.BY_KIND else True)
 2876|         plan = list(self.plan_now or ())
 2877|         after = plan[plan.index(st) + 1:] if st is not None and any(p is st for p in plan) else []
 2878|         if needed_by_rest and kind == "pick_up" and after and all(a.kind in self.WALKS for a in after):
 2879|             needed_by_rest = False                      # (f662) a walk on never needs a thing not picked up
 2880|         if needed_by_rest:
 2881|             self.halted = True

--- scenes/world.py:2892-2899
 2892|     def failed(self, actor_id: str, step=None, after: dict | None = None, why: str = "") -> None:
 2893|         """(f839) This character's step tried for a thing and did not get it, with no refusal: its mark on the turn's
     |       record beside
 2894|         refuse_for's, with what it was after. No telling of its own: the handler that ran it has told it. `step`: the
     |       live one when
 2895|         not given."""
 2896|         st = step if step is not None else self.step
 2897|         ledger.add("failed", step=getattr(st, "kind", "") if st is not None else "",
 2898|                    what=(getattr(st, "summary", "") or "").strip() if st is not None else "", why=why,
 2899|                    after=after if after is not None else self.after_of(st), of=actor_id)

--- scenes/world.py:2752-2761
 2752|             self.run_passages()
 2753|             if plan is not None:
 2754|                 for i in range(1, len(plan)):
 2755|                     if self.combat or self.halted:
 2756|                         console.debug(f"stopping after {i} of {len(plan)} actions")
 2757|                         break
 2758|                     stood = self.execute_deed(i, plan, text)
 2759|                     self.run_passages()
 2760|                     if not stood:
 2761|                         break                              # what stood stands; the rest of the line is not done

--- engine/ledger.py:87-104
   87| def add(kind: str, facts: dict | None = None, **fields) -> dict:
   88|     """A row of the turn's record. (f462) `facts` are the labels a stand-in line is filled from when the row's telling
     |       cannot be written
   89|     (engine/failures.py stood_lines: what, who, amount), never ids; and when an operation is open
     |       (engine/operation.py) the row carries
   90|     its id and the operation keeps the row, so a rollback of that one operation takes back its rows alone
     |       (rollback_op)."""
   91|     if kind not in KINDS:
   92|         raise ValueError(f"ledger row of an undeclared kind: {kind}")
   93|     row = {"kind": kind, **fields}
   94|     if facts:
   95|         row["facts"] = {k: str(v) for k, v in facts.items() if v not in (None, "")}
   96|     from engine import operation
   97|     op = operation.current()
   98|     if op is not None:
   99|         row["op"] = op.id
  100|         op.rows.append(row)
  101|     mine = actor.registers()
  102|     mine.rows.append(row)
  103|     mine.totals[kind] += 1
  104|     return row

ws.line_ops: list of the operations of this line that COMMITTED, in order (world.py:131); filled by the operation machinery
   at the end
 of a successful operation, `self.line_ops.append(op)` (world.py:1852), then `release`. Readers (COUNTED, READ):
   compound_turn.py:39,244;
 custody_return.py:198; outcome_prose.py:145; journey_sequence.py:35; world.py:1777,1978,2151,2540,2626,2741,2747.
   ws.line_failed: the ones
 that did not stand (appended in abandon, world.py:2080, together with halted = True for a player's operation).
 refuse_for(actor, say, needed_by_rest=None): writes a ledger "refused" row (step kind, what, why, of=actor), prints the
   note, writes the
 refusal log; then needed_by_rest defaults to False for a compound step, else actions.BY_KIND[kind].needed_by_rest; if True,
   self.halted =
 True. (A walk that follows a pick_up is exempt, world.py:2878-2879.) failed(actor_id, step, after, why): a ledger "failed"
   row only; it
 does not halt (no assignment to halted in it) and prints nothing.
 The loop in turn() (world.py:2754-2761): for steps 1..n-1: break if self.combat or self.halted; stood = execute_deed(i);
   run_passages; break
 if not stood. The first step runs at 2742 beforehand. So a refused step whose needed_by_rest is True halts the line; a
   failed() mark
 alone does not; a rolled back operation (abandon) always halts; ask_next halts (world.py:3267).
 Each step is its own operation (own transaction); step 2 reads committed state from the store, as saved by step 1.
How can step 2 of a line learn today what step 1 actually moved (summary of the above, READ):
 (1) Through the stores: step 2 reads the pack, the npc, the ground as step 1 saved them. It finds a thing again by name
   (inv.find) unless
     it is a compound step with a lot bound by uid (_compound_returned_lots or the Gift's uid via custody_give.live, which
   needs the uid in
     the pack to be the one authorized).
 (2) Through ws.line_ops rows (receipt_of): only whether anything moved (given/gained count > 0), success, and lots of a
   "return".
     The "given" row of a compound give carries item uid, count, lots (the credited uids at the NPC) but receipt_of does not
   copy them.
 (3) Through op.result_facts / result_note, but nothing in the step path reads them.
 (4) There is no record of which lots were DEBITED from the source (move_lots returns only the moved/credited side;
   take_item's record
     names the selected uid, not the lots drawn on).

====================================================================================================
SECTION 8. Tests in tools/sim that play a drop, discard, pick up, store, retrieve or give
====================================================================================================
(Read by grepping for the handlers and action kinds, then reading the matching assertions; the line is what the test asserts
   about
ids, quantities or rows. Tags: READ = I opened the assertion; GUESSED = from the grep line and the file name only.)
 custody_lots_c169_test.py    READ move_lots: whole lot keeps uid and identity (new_id patched to raise), split makes a new
   uid, no change
                              on any refusal (snapshots equal), colliding id redrawn ("spare" -> "cut"), eligible_uids
   honoured.
 folio_seal_c200_test.py      READ (:144-149) move_lots of the wax and hair lots by uid between two characters and both saved
   with
                              save_player(who); spent rows are {uid: quantity} (:70).
 compound_custody_c170_test.py READ a compound give of "torch": proof has actor/target/item/count; saved pack count falls by
   1 and the
                              NPC's possessions are unchanged on a refused one.
 compound_turn_c170_test.py   READ a given badge's uid is gone from the player's pack and is in the NPC's possessions; two
   gifts leave each
                              uid exactly once.
 deed_recovery_c175_test.py   READ each given item uid is counted exactly once in what was received.
 compound_domains_c170_test.py READ (:286-296) _compound_returned_lots with a uid in the pack, and with a uid no longer in it.
 compound_reader_c170_test.py GUESSED reads compound "give" parts; no inventory assertion seen.
 deed_handover_c204_test.py   GUESSED a plain give of flour (count 1) through the deed path.
 objects_592_test.py          READ pick up (take_object), drop (drop_object): a ruled thing is an entity here/carried, no
   pack slot
                              used while carried, mark removed, set elsewhere lies there with owner ""; a good-named thing
   becomes
                              a pack good and its row is gone (:126).
 pickup_goods_677_test.py     READ a good not lying here: refused, pack length unchanged; one lying here taken:
   count_of(pack) == 2.
 scenery_test.py              READ a scenery pick up leaves len(inventory) unchanged; a real ground item adds one (len + 1).
 road_stops_427_test.py       READ a stop's thing lies on the ground with the pack unchanged, then pick up adds one slot,
   ground empty.
 left_lying_417_test.py       READ a full pack: Stowed.kept None, left set (the leftover on the ground); inv.fits asked
   without adding.
 outcome_prose_c102_test.py   READ a dropped torch is in ws.ground_here() and a "left" ledger row exists; a full pack leaves
   it on the
                              ground and out of the inventory.
 questions_460_test.py        READ on_discard of a key item asks the question and the answer keeps/removes (:55-71).
 trade_words_429_test.py      READ on_retrieve of something already in the pack is a "yes" note, not "no item box" (:65-66).
 turn_record_416_test.py      GUESSED a retrieve step in a line; asserts refused/ledger rows of a use, not the retrieve's ids.
 panels_test.py               READ the stash pane: ws.player.stash = [venison x3]; count 1, cap == stash_cap(),
   items[0]["qty"] == 3.
 reagent_stack_740_test.py    READ pack stack counts: five picked one at a time are one stack; twelve are [10, 2]; (:126-140)
   a source
                              scan names every place that removes from a pack/stash list, including take_item's bag.remove
   lines.
 words_plans_420_test.py      READ a draught given to a hurt hire is drunk (hp_frac rises, none left in the pack); coin to a
   hire.
 coin_out_804_test.py         READ give_to_hire of coin writes exactly one purse row (kind, reason, amount, whose purse), no
   facts.
 ways_545_test.py             READ how_many (counts in words); a gift of candles is said as a count in words, not a stack
   count.
 own_words_845_test.py        GUESSED on_give (:127) with item and count through the interpreter's words.
 mercy_survivors_c114_test.py GUESSED on_give of a healing draught to a fallen person (:75).
 used_on_645_test.py          READ the pack's Use button spends one draught (carrying == had - 1) and heals.
 intent_fields_646_test.py    READ a buy into a pack with room for only some: coins paid for three, `fit` carried, the rest
   lie on the
                              ground (on_ground == lay + 3 - fit), told in the passage.
 purchase_writes_c182_test.py READ (:113-116) the gained row's item == the last inventory lot's uid, quantities as (good,
   quantity)
                              pairs; (:152-156) ground_items rows (uid, name) and op.purchase observed ground/inventory
   counts.
 purchase_handoff_c197_test.py GUESSED a purchase hand-off through to_pack and the ground.
 history_authority_c160_test.py GUESSED wraps scene.on_pick_up (:104) to see it called.
 agreement_topic_c156_test.py, conditional_prop_c162_test.py, material_condition_c162_test.py,
   material_inspection_c162_test.py,
 physical_placement_c201_test.py, active_sources_c121_test.py, inference_objects_c186_test.py, night_crashes_492_test.py,
 pluck_harvest_690_test.py, walk_on_matter_662_test.py, road_rescue_*_c210_test.py
                              GUESSED put things on the ground (leave_on_ground) or pick them up as part of a ruling, a
   harvest, or
                              a line; they assert pages and kinds, not item ids (I did not read each assertion).
 sale_settles_822_test.py     READ (:442) a source scan that the sale path calls take / take_item / take_stack / finish_sale.
 trade_goods_545_test.py, used_on_645_test.py, intent_fields_646_test.py use inv.take only to empty a bag before a test.
Not listed: tests that only say "drop" for a fall or a table drop (hour_stub_830_test.py ("on_dropped"), ground_815/816
   (terrain ground)).
No test I found asserts that take_item (non exact) debits the selected stack and not the first (COUNTED: no grep hit for it in
 custody_lots_c169_test.py, reagent_stack_740_test.py or any test above; GUESSED for the rest, I did not read all 58 files in
   full).
Count: 58 files match a broad grep of the handlers and kinds (COUNTED); the ones above are those I read or judged relevant.

NOT DONE / DROPPED: I dropped no claim for lack of a source (0 dropped); those I could not confirm in code are marked
   GUESSED, listed in this
report: the renamed first character slot, to_pack's ledger uid, on_store's leftover, the test coverage of give path (b), how
   a new
function would report the debit, and every test line marked GUESSED in section 8.
