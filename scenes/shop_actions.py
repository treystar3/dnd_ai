import hashlib
import json
import re
"""Buying and selling as plain actions: the typed commands ("buy the sword", "sell the pelts") and the shop pane's buttons
both end here, so prices, haggling, merchant memory and saving are the same either way.

Mixed into WorldScene. A button click runs quietly: one line in the log, no narrated scene and no model call."""

from engine import clock, crafting, inventory as inv, items, money, needs, pools, pulse
from engine import regard                                   # (f480)
from engine.names import cap_first
from scenes import trade_narration
from scenes.inventory_actions import quality_name
from typing import NamedTuple
from ui import console

R = inv.RULES


class Seller(NamedTuple):
    """(f845) Who sells the thing a purchase names (ShopActions.seller_of): the person and their listed ware, or their stock's offer
    (npc, item, price); or no one, and the refusal that says so."""
    npc: object = None
    ware: object = None
    stock: tuple | None = None
    why: str = ""
    settled: bool = False                   # decided by the person named or the step's own ware: before a mount or a house is read


class ShopOffer(NamedTuple):
    buyer: str
    place: str
    kind: str
    seller: str
    key: str
    price: int
    quote_ref: str = ""
    quantity: int = 1


class SaleTerms(NamedTuple):                # (f873) what a seller agreed to: a shop row's count and price
    qty: int
    total: int


class Bound(NamedTuple):                    # (f876) what a sale's checks found, so a deal can be shown before anything moves
    item: object
    count: int
    buyer: object
    lot: list | None                        # f822's lot of alike gear pieces, the item first; None for a stack or a row's own lot
    buyer_certain: bool                     # named, or the one choice there was


class ShopActions:

    SHOP_VIEWS = ("shop", "store", "wares", "buy")
    STALE_OFFER = "That is no longer on offer."

    # ---------- what a ware costs / what a pack item fetches ----------

    def price_of(self, base: float, seller=None, kind: str = "", good: str = "") -> int:
        """(f418) What a thing sold here costs the player, now: a ware, a piece of stock, a relic, a mount. Every quote a person gives,
        every list the player or the interpreter is shown, and every charge is this one sum, so the figure named is the figure taken.
        Before, four sums disagreed: a hungry town's bowl was quoted at its old price and charged a third more, the stock left out the
        guild's and the ascetic's discounts, a stable ignored what the town thought of the player. kind: a room or a meal takes the
        discounts that are theirs."""
        c = self.player.character
        off = crafting.mechanic(c, "haggler") + self.barter_pct() + self.guild_perks()["room_discount" if kind == "room" else "shop_discount"]
        if kind in ("room", "meal"):
            off += crafting.mechanic(c, "ascetic")
        if seller is not None and seller.role == "quartermaster":
            off += self.mech("quartermasters_friend")
        return round(base * max(0, 1 - off / 100) * pulse.price_factor(self.store, self.world, self.player.location, self.minutes, good)
                     * self.heat_price() * getattr(self, "haggle_factor", 1.0))                  # (f332) a price a haggle won

    @staticmethod
    def with_level(item, text: str) -> str:
        """(f672) A row's words with the item's level written once: the summary's own when it has one, else put first. The page sets the
        dot after it (app.js tidy): "lv 6 · · lv 6" was the level written by the shop, the summary and the page."""
        return text if text.startswith("lv ") else f"lv {item.item_level} {text}"

    def wares_of(self, npc) -> list:
        """(f545) What this person sells: their trade's list, and what they really hold of a good (a situation's stock, sold until it is
        gone). Every reader of a seller's wares asks here."""
        from engine import situation_parts
        return situation_parts.wares(self.store, self.world, npc)          # (f545's review) what they hold first, a good one ware

    def ware_asked(self, wares, wanted: str):
        """(f545's review) The ware a buyer asks for: by its id, or the words asked being in its name, or what is asked ending in the
        ware's own word ("some rope", "a sack of salt"); never a ware whose word only sits inside another ("clothes", "salted pork", "a
        rope ladder", "grain alcohol")."""
        if not wanted:
            return None
        head = inv.asked_head(wanted)                    # (f655) "a room for the night" asks for a room, never the night
        return next((w for w in wares if w.id == wanted), None) or \
            next((w for w in wares if re.search(rf"\b{re.escape(inv.asked_part(wanted))}\b", inv.asked_part(w.name))), None) or \
            next((w for w in wares if head and head in inv.ware_words(w)
                  and head in {inv._head(w.name), inv.asked_head(w.name), inv._head(w.id.replace("_", " "))}
                  | ({inv._head(inv.GOODS[w.item].name)} if w.kind == "item" and w.item in inv.GOODS else set())), None)

    @staticmethod
    def step_words(ware: str, item: str, line: str) -> str:
        """(f845) What a purchase is read for: the step's ware and item, and the typed line only when the step names neither."""
        return f"{ware or ''} {item or ''}".strip() or (line or "")

    @staticmethod
    def target_hint(intent) -> bool:
        """(f845) The step's target is one the repairs filled in (f824 `_named`, the reader's own), so a hint, never the person named."""
        said = getattr(intent, "_named", None)
        return isinstance(said, str) and said != (intent.target or "")

    def seller_of(self, actor_id: str, ware: str, target: str = "", item: str = "", line: str = "", hint: bool = False) -> Seller:
        """(f845) Who sells the thing a purchase names, chosen once for the haggle, the purchase and the stock alike (on_haggle, on_buy,
        buy_from_stock), for the character `actor_id`, in this order: the person named, when they sell it; a person the reader named who
        sells other things, refused with what they sell, never swapped for another (a target the repairs filled, `hint`, is only
        honoured when they sell it); the first here who lists the step's ware, or who holds its ware or item in stock; then a mount
        (mount_asked: no person sells it, the stable does) or a house (house_terms: the land agent, or why none is sold here), read from
        the line only when the step names no ware or item; last, a stock piece the line names. `ware`, `item` and `target` are the
        step's, `line` the typed line."""
        wanted = (ware or "").lower().strip()
        names_thing = bool(f"{ware or ''} {item or ''}".strip())
        listing = [n for n in self.present if self.wares_of(n)]
        lists = {n.id: w for n in listing if (w := self.ware_asked(self.wares_of(n), wanted))}
        named = next((n for n in self.present if target and n.id == target), None)

        def held(offers):
            hit = inv.find([i for _, i, _ in offers], ware or item or line) if offers else None
            return next((o for o in offers if o[1].uid == hit.uid), None) if hit else None
        if named is not None:
            mine = self.stock_here([named])
            if named.id in lists:
                return Seller(named, lists[named.id], settled=True)
            if (got := held(mine)) is not None:
                return Seller(named, stock=got, settled=True)
            if not hint and (named in listing or mine):
                return Seller(why=self.sells_line(actor_id, named, mine), settled=True)
        no_one = lambda: self.sells_line(actor_id, listing[0]) if listing else "No one here is selling anything."
        if names_thing and lists:
            first = next(n for n in listing if n.id in lists)
            return Seller(first, lists[first.id], settled=True)
        if names_thing and (got := held(self.stock_here())) is not None:
            return Seller(got[0], stock=got, settled=True)
        if (mount := self.mount_asked(actor_id, ware, item, line)) is not None:
            return Seller(why=no_one() if mount[2] else self.MOUNTS_AWAY)
        if (house := self.house_terms(actor_id, self.step_words(ware, item, line), target)) is not None:
            return Seller(why=house[1]) if house[1] else Seller(house[0])
        if not names_thing and (got := held(self.stock_here())) is not None:
            return Seller(got[0], stock=got)
        return Seller(why=no_one())

    def sells_line(self, actor_id: str, npc, stock=()) -> str:
        """(f845) The purchase's refusal that says what this person does sell: their listed wares, else what they hold in stock."""
        wares = self.wares_of(npc)
        sold = ([f"{w.name} ({money.words(self.quote_ware(npc, w).price)})" for w in wares] if wares
                else [f"{i.name} ({money.words(p)})" for _, i, p in stock])
        return f"{npc.label(actor_id)} sells: " + ", ".join(sold)

    def quote_ware(self, seller, ware, announce: bool = False):
        """The ware with its price after haggling, guild discount, the town's prices and your heat (price_of)."""
        ware = ware.model_copy(update={"price": self.price_of(ware.price, seller, ware.kind, ware.item if ware.kind == "item" else "")})
        if ware.kind == "room" and ((self.owns("shelter_earned") and self.town_rep() >= 30)
                                    or self.player.free_room_day == clock.day(self.minutes)):
            ware = ware.model_copy(update={"price": 0})
            if announce:
                console.note("The room is yours tonight, free. " + ("You're well thought of here."
                             if self.player.free_room_day != clock.day(self.minutes) else "Your song paid for it."))
        return ware

    def sell_rate(self, item, buyer) -> float:
        rate = (self.world.roles[buyer.role].buy_rate or R["sell_rate"]) * \
            (1 + (crafting.mechanic(self.player.character, "haggler") + self.barter_pct()) / 100)
        if item.base != "raw_material" and not item.good and self.has("veterans_eye"):
            rate *= 1 + self.has("veterans_eye") / 100
        return rate * self.sell_multiplier(item)

    def sell_total(self, item, buyer, quantity: int | None = None) -> int:
        qty = item.quantity if quantity is None else quantity
        return max(1, round(inv.unit_value(item) * qty * self.sell_rate(item, buyer)))

    @staticmethod
    def sold_together(first, other) -> bool:
        """(f877) Whether a plain sale takes two things as one lot: a stack with the stacks it stacks with (take_item), a piece of gear
        with the pieces alike in all but the uid (f822's lot)."""
        return inv.same_stack(first, other) if inv.stack_size(first) > 1 else inv.stack_size(other) == 1 and inv.alike(first, other)

    def priced_groups(self, pieces, buyer) -> list:
        """(f877) Things to be sold, as (item, count) pairs, grouped as a plain sale takes them (sold_together) and each group priced once,
        sell_total of its first for the group's count: [(group, total)], a group the tuple of its pairs in their order."""
        groups: list = []
        for item, n in pieces:
            group = next((gr for gr in groups if self.sold_together(gr[0][0], item)), None)
            if group is None:
                groups.append([(item, n)])
            else:
                group.append((item, n))
        return [(tuple(gr), self.sell_total(gr[0][0], buyer, sum(n for _, n in gr))) for gr in groups]

    def deal_seller(self, seller_id: str) -> None:
        """(f877) f872's guard on a deal's lots, before player_of is asked: they are the acting character's alone, since sell_rate prices
        with that one's haggler and barter and finish_sale pays that one."""
        if seller_id != self.acting:
            raise ValueError("a deal is the acting character's: sell_rate prices and finish_sale pays that one")

    def price_lots(self, seller_id: str, lots, buyer) -> list:
        """(f877) The one pricing of several lots, on every deal path: the lots ((uid, count), ...) of the seller's pack, grouped and
        priced by priced_groups, so the same goods fetch the same on a card as in a plain sale, and a card's rows (the groups) add up to
        its total. Every uid must be in the pack: a deal's lots are bound (bind_lots) before they are priced."""
        self.deal_seller(seller_id)
        pack = self.player_of(seller_id).character.inventory
        pieces = []
        for uid, n in lots:
            item = next((i for i in pack if i.uid == uid), None)
            if item is None:
                raise LookupError(f"no lot {uid} in the pack to price")
            pieces.append((item, int(n)))
        return self.priced_groups(pieces, buyer)

    def group_words(self, group) -> str:
        """(f877) A group of goods in words, as a plain sale of them says them: "rope", "lamp oil x2", "three iron chain shirts"."""
        first, n = group[0][0], sum(k for _, k in group)
        return self.counted(first, n) if inv.stack_size(first) == 1 and n > 1 else inv.label(first.model_copy(update={"quantity": n}))

    def buys(self, npc, cat: str) -> bool:
        """(f822) Whether this person trades in goods of this kind."""
        return cat in self.world.roles[npc.role].buys or "any" in self.world.roles[npc.role].buys

    def best_buyer(self, item, people=None):
        cat = inv.category(item)
        people = self.present if people is None else people
        buyers = [n for n in people if self.buys(n, cat)]
        return max(buyers, key=lambda n: self.world.roles[n.role].buy_rate or R["sell_rate"], default=None)

    # ---------- doing it ----------

    SINGLY = "That is sold one at a time. Ask for one."
    ROOM_SINGLY = "Rooms go one at a time, for one night. Ask for a room."
    MOST_AT_ONCE = int(R["most_at_once"])                     # (f844) inventory.yaml: how_many's own most too (scenes/inventory_actions.py)

    @staticmethod
    def count_asked(intent) -> int:
        """(f646) How many a purchase asks for: the reading's own count, never a number read out of a name ("a meal for the two of
        us", "Blade of Seven Stars"), which would spend coin nobody offered."""
        return max(1, int(getattr(intent, "count", 1) or 1))

    def one_only(self, intent) -> bool:
        """(f646) A thing sold singly (a piece of gear, a mount, a house) asked for in a number: refused in a line, before anything
        is paid."""
        if self.count_asked(intent) <= 1:
            return False
        self.refuse(self.SINGLY)
        return True

    def held_of(self, seller, ware) -> list:
        """(f646) The rows of what this seller holds of a ware sold from their own stock."""
        from engine import situation_parts
        return situation_parts.held(self.store, seller.id, ware.item)

    @staticmethod
    def several(name: str, n: int, measure: bool = False) -> str:
        """(f646) A ware by its number, as a person would say it: "a jar of wine" is "three jars of wine", "bandage" "two bandages";
        and a good sold by measure under its bare name ("salt") is "three measures of salt"."""
        from engine import mentor, quests
        if n <= 1:
            return name
        bare = re.sub(r"^(?:a|an|the|some)\s+", "", name.strip(), flags=re.I)
        word = next((w for w, k in mentor.WORD_NUM.items() if k == n), str(n))
        if measure:
            return f"{word} measures of {bare}"
        head, of, rest = bare.partition(" of ")
        return f"{word} {head if head.endswith('s') else quests.plural(head)}{of}{rest}"

    def ware_several(self, ware, n: int) -> str:
        """(f646) A seller's ware by its number (several). What they hold goes by the good's bare name ("wine"): it is said as the
        trades sell it ("jars of wine"), or by measure when no trade does and it is a good of that kind."""
        good = inv.GOODS.get(ware.item) if ware.kind == "item" else None
        name = ware.name
        if good is not None and name == good.name:
            name = next((w.name for r in self.world.roles.values() for w in r.sells if w.kind == "item" and w.item == good.id), name)
        return self.several(name, n, measure=good is not None and bool(good.mass) and name == good.name)

    @staticmethod
    def set_down(st, what: str) -> str:
        """(f646) Several bought and the pack too full (f417): none of them fit, or only some."""
        none = st.kept is None
        return f"They have {what}, but no room to carry {'them' if none else 'all of them'}: {'they are' if none else 'the rest is'} set down here."

    def buy_ware(self, seller, ware, text: str = "", quiet: bool = False, count: int = 1, *, displayed_price: int | None = None,
                 promised=None) -> bool:
        """Pay for a seller's listed ware (food, rooms, materials, goods), `count` of it (f646). ware is the unpriced listing."""
        c = self.player.character
        n = held = max(1, int(count))                         # (f646) held: how many of them come out of what the seller holds
        if n > 1 and ware.kind == "room":                     # (f646) before the quote: a free room is not announced and then refused
            self.refuse(self.ROOM_SINGLY)
            return False
        if n > self.MOST_AT_ONCE:                             # (f646) refused, never cut to what is sold and charged for that
            self.refuse(f"No one sells more than {self.MOST_AT_ONCE} of a thing at once.")
            return False
        customer = self.player_of(self.acting)
        if ware.kind == "room" and customer.room == customer.location and customer.room_until > self.minutes:
            if R["bind_typed_trades"]:
                deadline = trade_narration.room_deadline(customer.room_until, self.minutes)
                console.action_result(R["trade_receipts"]["already_booked"].format(until=deadline))
            else:
                console.action_result("You already have a room here until mid-morning tomorrow. No charge.")
            return True
        if promised is not None and (promised.actor, promised.place, promised.seller, promised.kind, promised.key,
                                     promised.count) != (self.acting, customer.location, seller.id, "ware", ware.id, n):
            return False
        ware = self.quote_ware(seller, ware, announce=promised is None and displayed_price in (None, 0))
        if n > 1:                                             # (f646) a count asked for is kept whole, or refused in a line
            total = ware.price * n
            if ware.id.startswith("stock:"):                  # what they hold first; the rest from their trade's own list, at its price
                have = sum(int(e.data.get("count", 0)) for e in self.held_of(seller, ware))
                trade = next((w for w in self.world.roles[seller.role].sells if w.kind == "item" and w.item == ware.item), None)
                if have < n and trade is None:
                    self.refuse(f"{cap_first(seller.label(self.acting))} has only {'the one' if have == 1 else self.ware_several(ware, have)} to sell.")
                    return False
                held = min(have, n)
                if held < n:
                    total = ware.price * held + self.quote_ware(seller, trade).price * (n - held)
            if promised is not None:
                total = promised.total
            if c.coins < total:
                self.refuse(f"{cap_first(self.ware_several(ware, n))} come to {money.words(total)}, and you have {money.words(c.coins)}.")
                return False
            ware = ware.model_copy(update={"price": total, "name": self.ware_several(ware, n)})
        elif promised is not None:
            ware = ware.model_copy(update={"price": promised.total})
        if displayed_price is not None and ware.price != displayed_price:
            if R["verify_purchase_authority"]:
                self.refuse_for(self.acting, self.STALE_OFFER, needed_by_rest=False, shown=False, private=True)
            console.action_result(self.STALE_OFFER)
            return False
        offered = getattr(self, "_coin_ceiling", None)
        if offered is not None and ware.price > offered:     # (f796) coin handed over must cover what is charged, held stock's rest too
            self.refuse(f"That isn't enough: {ware.name} {'come' if n > 1 else 'comes'} to {money.words(ware.price)}, "
                        "and your coin stays in your purse.")
            return False
        if c.coins < ware.price:
            reason = f"You can't afford {ware.name} ({money.fmt(ware.price)}). Purse: {money.fmt(c.coins)}"
            self.refuse_for(self.acting, reason, needed_by_rest=False, shown=False, private=True)
            if quiet:
                console.action_result(reason)
            elif R["bind_typed_trades"] or R.get("verify_purchase_authority"):
                self.narrate(trade_narration.unaffordable(seller.label(self.acting), ware.name, ware.price, c.coins), text)
                self.halted = True
            else:
                self.narrate(f"The player tries to pay {seller.label(self.acting)} for {ware.name}, which costs {money.words(ware.price)}, "
                             f"but they only have {money.words(c.coins)}. Show the awkward moment.", text)
                self.halted = True
            return False
        lot = rule = None
        if R.get("verify_purchase_authority") and ware.kind in ("item", "material") and ware.item:
            from engine import purchase_writes
            lot = self.ware_lot(ware, n)
            rule = purchase_writes.enroll(self, seller, ware.id, ware.name, ware.price, lot,
                                   held=held if ware.id.startswith("stock:") else 0)
        self.use_barter()                                    # (f418) the price it bought was the bargained one
        effect, stowed = self.fulfill_ware(self.acting, seller, ware, n, held, lot=lot)
        from engine.domain_events import Traded
        self.notice(Traded(minute=self.minutes, place=self.player.location, witnesses=(seller.id,), npc=seller.id, name=seller.label(self.acting),
                           item=ware.name, coins=ware.price, bought=True), seller)
        from engine import purse                        # (f417) settled: what the seller says after it, and the passage, read it; (f802) one purse
        paid = -purse.move(c, -ware.price, "price", to=seller.id, say=f"The player has paid {seller.label(self.acting)} for {ware.name}; it is settled.",
                           facts={"who": seller.label(self.acting), "amount": money.fmt(ware.price), "what": ware.name})
        if rule:
            rule.check_delivery(stowed, paid)
        self.store.save_player(self.player)
        paid_line = f"Paid {money.fmt(ware.price)} for {ware.name}. Purse: {money.fmt(c.coins)}"
        console.ledger(paid_line)
        if rule and quiet:
            rule.page = {"type": "ledger", "text": console.as_shown("ledger", paid_line)}
        console.action_result(facts={"bought": ware.id, "quantity": n, "paid": paid, "seller": seller.id})
        if quiet:
            if ware.kind == "room":
                console.note(trade_narration.room_receipt(customer.room_until, self.minutes) if R["bind_typed_trades"]
                             else "A room upstairs is yours until mid-morning tomorrow.")
            elif ware.kind in ("meal", "drink"):
                console.note("You eat, and feel better for it." if ware.kind == "meal" else "You drink.")   # (f712) the player's, not the narrator's
        elif R["bind_typed_trades"] or rule is not None:
            # (c197) Narrate the verified delivery and actual debit through the same trade contract.
            self.narrate(trade_narration.purchase(seller.label(self.acting), ware.name, paid, effect,
                                                  stock_ids=stowed.stock_ids if stowed else (),
                                                  custody=stowed.custody if stowed else ware.kind,
                                                  room_until=customer.room_until if ware.kind == "room" else None,
                                                  now=self.minutes), text)
        else:
            self.narrate(f"The player pays {seller.label(self.acting)} for {ware.name}, and the coins change "
                         f"hands. {effect} Describe the exchange.", text)
        return True

    @staticmethod
    def ware_lot(ware, count):
        if ware.kind == "material":
            return items.make_raw(ware.item).model_copy(update={"quantity": count})
        return inv.make_good(ware.item, count)

    def fulfill_ware(self, actor_id, seller, ware, n, held, *, lot=None):
        """(c130) A ware earned by labor has the same stock, custody or service as one bought with coin."""
        customer = self.player_of(actor_id)
        c = customer.character
        effect = ""
        st = None
        if ware.kind == "room":
            now = clock.absolute(self.minutes)
            nights_end = (now // 1440 + 1) * 1440 + 10 * 60 - clock.absolute(0)
            customer.room, customer.room_until = customer.location, nights_end
            effect = "They are shown a small room upstairs that is theirs until mid-morning tomorrow."
        elif ware.kind == "material" and ware.item:
            st = self.to_pack(lot or self.ware_lot(ware, n))
            effect = (f"They take {ware.name}." if st.left is None
                      else f"They have {ware.name}, but no room to carry it: it is set down here." if n == 1 else self.set_down(st, ware.name))
        elif ware.kind == "item" and ware.item:
            if ware.id.startswith("stock:"):                          # (f545) from what they hold: that many fewer, until it is gone
                from engine import situation_parts
                situation_parts.take_stock(self.store, seller.id, ware.item, held, self.minutes, "sold_out")
            st = self.to_pack(lot or self.ware_lot(ware, n))           # (f417) a full pack: it is bought, and set down here, not pocketed
            what = inv.GOODS[ware.item].name if n == 1 else ware.name
            effect = (f"They put {what} in their pack." if st.left is None
                      else f"They have {what}, but no room in their pack for it: it is set down here." if n == 1 else self.set_down(st, what))
        elif ware.kind in ("meal", "drink"):
            meal = needs.N["meal"]
            share = {"stamina": 0.25, "health": meal["health"] / 100} if ware.kind == "meal" else {"stamina": 0.08, "health": 0.0}
            for _ in range(n):                                        # (f646) each one paid for is eaten or drunk
                for pool, part in share.items():
                    top = pools.maximum(c, pool)
                    setattr(c, pool, min(top, pools.current(c, pool) + top * part))
                needs.eat(c, meal["feeds"] if ware.kind == "meal" else 5)
            effect = "They eat and feel restored." if ware.kind == "meal" else "They drink."
            from engine import world_perks
            if ware.kind in world_perks.P["tavern_ear"]["wares"]:
                self.tavern_ear(seller)
        return effect, st

    def buy_stock_item(self, npc, item, price: int, text: str = "", quiet: bool = False) -> bool:
        """Buy a piece of gear (or a relic) from a merchant's stock at the quoted price."""
        c = self.player.character
        if c.coins < price:
            reason = f"You can't afford {item.name} ({money.fmt(price)}). Purse: {money.fmt(c.coins)}"
            self.refuse_for(self.acting, reason, needed_by_rest=False, shown=False, private=True)
            if quiet:
                console.action_result(reason)
            elif R["bind_typed_trades"] or R.get("verify_purchase_authority"):
                self.narrate(trade_narration.unaffordable(npc.label(self.acting), item.name, price, c.coins), text)
                self.halted = True
            else:
                self.narrate(f"The player wants {item.name} from {npc.label(self.acting)}, which costs {money.words(price)}, but they "
                             f"only have {money.words(c.coins)}. Show the moment.", text)
                self.halted = True
            return False
        rule = None
        if R.get("verify_purchase_authority"):
            from engine import purchase_writes
            rule = purchase_writes.enroll(self, npc, item.uid, item.name, price, item, gear=True)
        if item.uid.startswith("relic_"):
            self.player.relics_bought.append(item.uid[len("relic_"):])
        else:
            item = self.store.take_merchant_stock(npc, item.uid)
            if item is None:
                self.refuse_for(self.acting, self.STALE_OFFER, needed_by_rest=False, shown=not quiet, private=True)
                if quiet:
                    console.action_result(self.STALE_OFFER)
                return False
        self.use_barter()
        from engine.domain_events import Traded
        self.notice(Traded(minute=self.minutes, place=self.player.location, witnesses=(npc.id,), npc=npc.id, name=npc.label(self.acting),
                           item=item.name, coins=price, bought=True), npc)
        st = self.to_pack(item)
        from engine import purse                                                                        # (f802) one purse
        paid = -purse.move(c, -price, "price", to=npc.id, say=f"The player has bought {item.name} from {npc.label(self.acting)}; it is settled.",
                           facts={"who": npc.label(self.acting), "amount": money.fmt(price), "what": item.name})
        if rule:
            rule.check_delivery(st, paid)
        self.store.save_player(self.player)
        console.action_result(f"Bought {quality_name(item)} (lv {item.item_level}) for {money.fmt(price)}. "
                              f"Purse: {money.fmt(c.coins)}", facts={"bought": item.uid, "quantity": 1, "paid": price, "seller": npc.id})
        if rule and quiet:
            from engine import operation
            rule.page = {"type": "note", "text": operation.current().result_note}
        if item.uid.startswith("relic_"):
            self.weight_hint = "major"
        if not quiet:
            if R["bind_typed_trades"] or rule is not None:
                effect = "Their pack is full: it is set down here, not carried." if st.left is not None else "They put it in their pack."
                self.narrate(trade_narration.purchase(npc.label(self.acting), item.name, paid, effect,
                                                      stock_ids=st.stock_ids, custody=st.custody), text)
            else:
                self.narrate(f"The player buys {item.name} from {npc.label(self.acting)}."
                             + (" Their pack is full: it is set down here, not carried." if st.left is not None else ""), text)
        return True

    @staticmethod
    def or_list(names: list[str]) -> str:
        """(f822) Names as a person would list them: "Bram", "Bram or Edda", "Bram, Edda or Cobb"."""
        return "" if not names else names[0] if len(names) == 1 else f"{', '.join(names[:-1])} or {names[-1]}"

    @staticmethod
    def and_list(names: list[str]) -> str:
        """(f877) Goods as a person would list them, as money.words lists coins: "rope", "rope and lamp oil x2", "rope, lamp oil x2 and
        three shirts"."""
        return "" if not names else names[0] if len(names) == 1 else f"{', '.join(names[:-1])} and {names[-1]}"

    def stale_offer(self, actor_id: str) -> None:
        """(f873) A shop click whose offer is gone, refused for the character `actor_id` and said once."""
        self.refuse_for(actor_id, self.STALE_OFFER, needed_by_rest=False, shown=False, private=True)
        console.action_result(self.STALE_OFFER)

    def bind_sale(self, seller_id: str, what: str, count: int, buyer_id: str = "", text: str = "", *, exact: bool = False) -> Bound | None:
        """(f876) A sale's checks, with nothing taken (f822's, in its order): who buys (the person named is the buyer, here, and trades in
        that kind, or the sale is refused and says who does; with no one named, the one buyer here, or a question when there are several),
        then that the pack holds the whole count. `what` is an item's uid or its name; `buyer_id` is a person's id or ''. (f872) `exact`:
        a shop row's sale, of the one lot whose uid is `what` and of nothing else. The Bound a sale settles on, or None when it refused or
        asked (it has said why)."""
        if exact and seller_id != self.acting:                         # (f872) doc 45 rule 2: refused before player_of is asked
            raise ValueError("an exact sale is the acting character's: finish_sale and sell_rate pay and price that one")
        from engine import told
        me = self.player_of(seller_id)
        pack = me.character.inventory
        item = next((i for i in pack if i.uid == what), None)
        if item is None and not exact:                                 # (f872) a row names its lot by uid; a name is a typed sale's
            item = inv.find(pack, what)
        if item is None:
            self.refuse_for(seller_id, "You aren't carrying that.")    # (f876) doc 45 rule 2: a refusal is the seller's, by id
            return None
        count, cat, turn = max(1, int(count or 1)), inv.category(item), self.store.meta.turn
        if buyer_id == seller_id:
            buyer_id = ""                                              # (f822) the reader filling in the speaker: no one is named
        buyers = [n for n in self.present if self.buys(n, cat)]
        choices: dict = {}                                             # (f822) people shown by the same words are one choice to the player: the best payer
        for n in buyers:
            k = n.label(seller_id).lower()
            if k not in choices or self.sell_total(item, n) > self.sell_total(item, choices[k]):
                choices[k] = n
        choices = list(choices.values())
        who_here = self.or_list([n.label(seller_id) for n in choices])
        buyer, ask = None, False
        if buyer_id:                                                   # (f822) anything written but nothing is a person named: never a fallback
            from engine import truth
            t = self.settle_target(buyer_id)
            here = next((n for n in self.present if n.id == t), None)
            near = next((p for p in truth.scene_of(self).present_people() if p.id == t), None)     # a hire, Maren, a companion, a creature
            if here is not None and here in buyers:
                buyer = here
            elif here is not None or near is not None:
                name = here.label(seller_id) if here is not None else near.label
                self.refuse_for(seller_id, told.say("sale_not_buyer", turn, name=name, wares=inv.category_word(cat), who=who_here, Who=cap_first(who_here)) if buyers
                                           else f"No one here buys {inv.category_word(cat)}.")
                return None
            else:
                try:
                    npc = self.store.load_npc(t)                              # a person of the world, somewhere else
                except FileNotFoundError:
                    npc = None
                if npc is None or npc.gone:                                   # (f835) words matching no one, or one gone from the story: no one to find
                    self.refuse_for(seller_id, told.say("sale_no_such", turn))
                    return None
                self.refuse_for(seller_id, told.say("sale_not_here", turn, name=npc.label(seller_id)))
                return None
        elif not buyers:
            self.refuse_for(seller_id, f"No one here buys {inv.category_word(cat)}.")
            return None
        elif len(choices) == 1:
            buyer = choices[0]
        else:
            ask = True
        # gear sells as a lot of pieces the same in everything the player can see; a stack by its count
        lot = None
        if not exact and inv.stack_size(item) == 1:                    # (f872) a row's sale is its own lot; the lot of alike gear is a typed sale's
            lot = [item] + [b for b in pack if b is not item and inv.alike(b, item)]
        held = len(lot) if lot is not None else (item.quantity if exact else inv.stacked_count(pack, item))
        if held < count:
            apart = lot is not None and sum(1 for b in pack if b.base == item.base and inv.stack_size(b) == 1) >= count     # (f822) the same make, not the same piece
            self.refuse_for(seller_id, told.say("sale_unlike", turn) if apart else told.say("sale_short", turn, held=held, count=count))
            return None
        if ask:
            from engine import ruling
            goods = ruling.the_name(re.sub(r"^some\s+", "", self.counted(item, count)))        # "the iron chain shirt", "the two iron chain shirts", "the salt"
            self.ask_next("sale_buyer", told.say("sale_who", turn, names=who_here, goods=goods),
                          actor=seller_id, uid=item.uid, count=count, buyers=[n.id for n in choices], text=text)
            return None
        return Bound(item, count, buyer, lot, buyer_certain=bool(buyer_id) or len(choices) == 1)

    def bind_lots(self, seller_id: str, lots, buyer_id: str) -> list | None:
        """(f877) A deal's lots ((uid, count), ...) checked with nothing taken, the first as every other, before bind_sale could refuse
        for one: the deal's guard (deal_seller); each count at least one; each uid in the seller's pack holding the count asked of it
        (lots naming one uid counted together); each of a kind the buyer buys, the buyer found here by id as bind_sale finds them (one
        not here is bind_sale's to refuse). The lots merged by uid, in their order, or None when any fails. It says nothing."""
        self.deal_seller(seller_id)
        merged: dict = {}
        for uid, n in lots:
            if int(n) < 1:
                return None
            merged[uid] = merged.get(uid, 0) + int(n)
        pack = self.player_of(seller_id).character.inventory
        t = self.settle_target(buyer_id)
        buyer = next((n for n in self.present if n.id == t), None)
        for uid, n in merged.items():
            item = next((i for i in pack if i.uid == uid), None)
            if item is None or item.quantity < n or (buyer is not None and not self.buys(buyer, inv.category(item))):
                return None
        return list(merged.items())

    def settle_sale(self, seller_id: str, what: str, count: int, buyer_id: str = "", text: str = "", quiet: bool = False, *,
                    exact: bool = False, terms: SaleTerms | None = None, lots=None) -> bool:
        """(f822) The one place a sale settles: bind_sale's checks first (f876), with nothing taken until every one has passed, then the
        goods and the coin, in finish_sale. `what`, `buyer_id` and `exact` as bind_sale reads them. (f873) `terms`: the count and price
        the row showed; the sale goes ahead on them or not at all. (f877) `lots`: a deal's exact lots ((uid, count), ...), `what` and
        `count` the first's, `terms` their whole count and the deal's total: every lot, the first as every other, is bound (bind_lots)
        before bind_sale confirms the buyer, a change to any said once with the stale line; then all settle as one sale at price_lots'
        total, or none does. True when it settled."""
        if lots is not None and (not lots or terms is None or not buyer_id or buyer_id == seller_id or tuple(lots[0]) != (what, count)):
            raise ValueError("a sale of lots is a deal's: its first lot as what and count, its buyer named, its terms agreed")
        exact = exact or terms is not None                             # (f873) a sale on a row's terms is that row's lot
        held = None
        if lots is not None:
            held = self.bind_lots(seller_id, lots, buyer_id)
            if held is None or sum(n for _, n in held) != terms.qty:
                self.stale_offer(seller_id)                            # (f877) a lot gone, short or not bought, or the deal's count moved
                return False
        bound = self.bind_sale(seller_id, what, count, buyer_id, text, exact=exact)
        if bound is None:
            return False
        item, count, buyer, lot = bound.item, bound.count, bound.buyer, bound.lot
        pack = self.player_of(seller_id).character.inventory
        if held is not None:
            if sum(t for _, t in self.price_lots(seller_id, held, buyer)) != terms.total:
                self.stale_offer(seller_id)                            # (f877) the deal's price moved
                return False
            pieces = []
            for uid, n in held:
                piece = inv.take_item(pack, next(i for i in pack if i.uid == uid), n, exact=True)
                if piece is None or piece.quantity != n:
                    raise RuntimeError("a sale took fewer than agreed")    # (f877) as f822's: not reachable after bind_lots, the step undone
                pieces.append(piece)
            groups = self.priced_groups([(p, p.quantity) for p in pieces], buyer)
            if sum(t for _, t in groups) != terms.total:
                raise RuntimeError("a sale's price moved as it settled")  # (f877) the pieces taken, priced as price_lots priced their lots
            self.finish_sale(pieces[0], buyer, text, quiet, self.and_list([self.group_words(gr) for gr, _ in groups]),
                             paid=terms.total, pieces=pieces)
            return True
        if terms is not None and (item.quantity != terms.qty or count != terms.qty or self.sell_total(item, buyer) != terms.total):
            self.stale_offer(seller_id)                                # (f873) the row no longer matches the pack or the price: nothing moves
            return False
        said = ""
        if lot is not None:                                            # every check is behind us: the pieces leave, and are one sale
            pieces = lot[:count]
            for one in pieces:
                pack.remove(one)
            for one in pieces[1:]:
                self.salvage(one)
                self.known_work_sold(one)
            sold = item.model_copy(update={"quantity": count}) if count > 1 else item
            said = self.counted(item, count) if count > 1 else ""
        else:
            sold = inv.take_item(pack, item, count, exact=exact)      # (f872) exact: c169's move_lots, this lot only
            if sold is None or sold.quantity < count:
                raise RuntimeError("a sale took fewer than agreed")    # (f822) not reachable after the checks: the operation rolls back
        if terms is not None and self.sell_total(sold, buyer) != terms.total:
            raise RuntimeError("a sale's price moved as it settled")  # (f873) as f822's: not reachable after the check, the step undone
        self.finish_sale(sold, buyer, text, quiet, said)
        return True

    def finish_sale(self, sold, buyer, text: str = "", quiet: bool = False, said: str = "", *, paid: int | None = None, pieces=()) -> int:
        """Pay for an item already taken out of the pack. Returns what was paid. (f822) `said` is the goods in words when they are a lot.
        (f877) `paid`: a deal's total, which settle_sale checked against the pieces taken, not priced again; `pieces`: every piece of a
        deal, `sold` the first, each recorded and salvaged, all paid as one sale."""
        if pieces and paid is None:
            raise ValueError("a deal's pieces are paid its agreed total: never sell_total of the first alone")
        what = said or inv.label(sold)
        every = tuple(pieces) or (sold,)
        from engine import operation
        for piece in every:
            operation.transfer(self.acting, "out", inv.label(piece))     # (f877) one a piece, so a passage may tell each good leaving
        count = sum(p.quantity for p in every)
        them = "them" if count > 1 else "it"                              # (f822) a lot or a stack is more than one
        paid = self.sell_total(sold, buyer) if paid is None else paid
        for piece in every:
            self.salvage(piece)
            self.known_work_sold(piece)
        self.use_barter()
        from engine.domain_events import Traded
        self.notice(Traded(minute=self.minutes, place=self.player.location, witnesses=(buyer.id,), npc=buyer.id, name=buyer.label(self.acting),
                           item=what, coins=paid, bought=False), buyer)
        from engine import purse                                                                          # (f802) one purse
        purse.move(self.player_of(self.acting).character, paid, "sale", by=buyer.id,                       # (f417)
                   say=f"{buyer.label(self.acting)} has bought {what} from the player and paid for {them}; it is settled.")
        self.store.save_player(self.player)
        console.action_result(f"Sold {what} to {buyer.label(self.acting)} for {money.fmt(paid)}. Purse: {money.fmt(self.player_of(self.acting).character.coins)}",
                              facts={"sold": sold.uid, "quantity": count, "paid": paid, "buyer": buyer.id,
                                     **({"lots": [{"uid": p.uid, "qty": p.quantity} for p in every]} if pieces else {})})
        if not quiet:
            self.narrate(f"The player sells {what} to {buyer.label(self.acting)}, who pays for {them}.", text)
        return paid

    # ---------- the shop pane ----------

    def met_sellers(self) -> list:
        roles = self.world.roles
        return [n for n in self.present if regard.of(n, self.acting).met and (self.wares_of(n) or roles[n.role].stock or roles[n.role].relics)]

    def trades_here(self) -> str:
        """(f328) Who sells here that you have not spoken to yet, and what they deal in: 'the smith (gear), Pell the carter (trail ration, torch)'."""
        roles = self.world.roles
        out = []
        for n in self.present:
            r = roles[n.role]
            sells = self.wares_of(n)
            if regard.of(n, self.acting).met or not (sells or r.stock or r.relics):
                continue
            deals = [re.sub(r"^(a|an) ", "", w.name) for w in sells][:3] + (["gear"] if r.stock else []) + (["relics"] if r.relics else [])
            more = "…" if len(sells) > 3 else ""
            out.append(f"{n.label(self.acting)} ({', '.join(deals)}{more})")
        return ", ".join(out)

    def shop_data(self) -> dict:
        """Everything the shop pane shows, as plain data: who sells what at what price, and what each pack item would fetch."""
        c = self.player_of(self.acting).character
        from engine import equipment
        offers = self.stock_here()
        sellers = []
        for n in self.met_sellers():
            role = self.world.roles[n.role]
            lines = []
            for w in self.wares_of(n):
                q = self.quote_ware(n, w)
                lines.append({"kind": "ware", "key": w.id, "name": w.name, "detail": w.kind if w.kind not in ("item", "material") else "",
                              "price": q.price, "price_text": money.fmt(q.price), "price_short": money.short(q.price), "afford": c.coins >= q.price, "note": ""})
            for o_npc, i, price in offers:
                if o_npc.id != n.id:
                    continue
                need = equipment.level_needed(i)
                note = f"needs you at level {need} to equip" if c.level < need else ""
                relic = i.uid.startswith("relic_")
                lines.append({"kind": "stock", "key": i.uid, "name": f"{i.name}, {i.title}" if relic else quality_name(i), "rarity": i.rarity,
                              "detail": self.with_level(i, i.description if relic else items.summary(i)[:90]),
                              "price": price, "price_text": money.fmt(price), "price_short": money.short(price), "afford": c.coins >= price, "note": note})
            sellers.append({"id": n.id, "name": n.label(self.acting), "wares": lines,
                            "buys": [b for b in role.buys if b != "any"] or (["anything"] if "any" in role.buys else [])})
        if R["verify_purchase_authority"]:
            from scenes import typed_market
            shelves = {seller["id"]: seller for seller in sellers}
            listings, goods = typed_market.catalog(self, self.acting, refresh=False)
            for entry, quote in typed_market.binding_offers(self, self.acting, listings):
                shelf = shelves.get(quote.seller)
                if not shelf:
                    continue
                row = next((w for w in shelf["wares"] if (w["kind"], w["key"]) == (quote.kind, quote.key)), None)
                if row is None:
                    continue
                seller_name, label = typed_market.names(self, quote, goods)
                detail = trade_narration.seller_quote(seller_name, label, quote.total).public
                shelf["wares"].append({**row, "name": label, "detail": detail, "quote_ref": entry.ref, "quantity": quote.count,
                                       "price": quote.total, "price_text": money.fmt(quote.total),
                                       "price_short": money.short(quote.total), "afford": c.coins >= quote.total})
        if R["bind_shop_clicks"] or R["verify_purchase_authority"]:
            self.bind_shop_offers(self.acting, sellers)
        sell = []
        present = [n for n in self.present if regard.of(n, self.acting).met]     # (f480)
        for it in self.pack:
            buyer = self.best_buyer(it, present)
            if not buyer:
                continue
            total = self.sell_total(it, buyer)
            sell.append({"uid": it.uid, "name": inv.label(it), "detail": items.summary(it)[:90], "qty": it.quantity, "rarity": it.rarity,
                         "total": total, "total_text": money.fmt(total), "total_short": money.short(total), "buyer": buyer.id, "buyer_name": buyer.label(self.acting),
                         "legendary": it.rarity == "legendary"})
        return {"purse": money.fmt(c.coins), "sellers": sellers, "sell": sell}

    def bind_shop_offers(self, buyer: str, sellers: list) -> None:
        # (c131) Only selections from this pane can authorize one purchase at the displayed total.
        place = self.player_of(buyer).location
        self._shop_generation = getattr(self, "_shop_generation", 0) + 1
        meta = self.store.meta
        origin = (self.store.shop_scope, meta.created, meta.seed, self.store.revision(), self._shop_generation)
        offers = {}
        if not hasattr(self, "_shop_offers"):
            self._shop_offers = {}
        self._shop_offers[buyer] = offers
        for seller in sellers:
            for row in seller["wares"]:
                terms = ShopOffer(buyer, place, row["kind"], seller["id"], row["key"], row["price"],
                                  row.get("quote_ref", ""), row.get("quantity", 1))
                # (c182) Unquoted selections retain their identity in prior recordings.
                identity = terms if terms.quote_ref else terms[:6]
                reference = hashlib.sha256(json.dumps((origin, identity)).encode()).hexdigest()
                cmd = f"#shopbuy offer {reference}"
                offers[cmd] = terms
                row["buy_command"] = cmd

    def shop_input(self, text: str) -> str:
        # (c131) The purchase seeds the turn's dice; its campaign-specific button never does.
        parts = text.split()
        if parts[:2] != ["#shopbuy", "offer"]:
            return text
        offer = getattr(self, "_shop_offers", {}).get(self.acting, {}).get(" ".join(parts))
        return f"#shopbuy {offer.kind} {offer.seller} {offer.key}" if offer else "#shopbuy expired"

    def buy_selection(self, buyer: str, parts: list[str], present: dict) -> bool:
        if buyer != self.acting:
            return False
        displayed_price = None
        if R["bind_shop_clicks"] or R["verify_purchase_authority"]:
            from engine import operation
            op = operation.current()
            if op is None or op.kind != "command:shopbuy" or op.actor != buyer:
                return False
            offer = getattr(self, "_shop_offers", {}).get(buyer, {}).pop(" ".join(parts), None)
            if (offer is None or offer.buyer != buyer or offer.place != self.player_of(buyer).location
                    or self.place.type not in self.BUSINESS_PLACES):
                return False
            if offer.quote_ref:
                from scenes import typed_market
                return typed_market.accept_displayed_offer(self, buyer, offer, op.text)
            kind, seller_id, key, displayed_price = offer.kind, offer.seller, offer.key, offer.price
        elif len(parts) == 5 and parts[4].isascii() and parts[4].isdigit():     # (f874) a click buys at its row's price or not at all
            kind, seller_id, key = parts[1:4]
            displayed_price = int(parts[4])
        else:
            return False
        seller = present.get(seller_id)
        if not seller or (displayed_price is not None and not regard.of(seller, buyer).met):
            return False
        if kind == "ware":
            ware = next((w for w in self.wares_of(seller) if w.id == key), None)
            if ware:
                bought = self.buy_ware(seller, ware, quiet=True, displayed_price=displayed_price)
                if bought and R["bind_typed_trades"]:
                    self.close_bought_quote(buyer, kind, seller_id, key)
                return True
        elif kind == "stock":
            current = next((o for o in self.stock_here() if o[0].id == seller_id and o[1].uid == key), None)
            if current and displayed_price in (None, current[2]):
                bought = self.buy_stock_item(*current, quiet=True)
                if bought and R["bind_typed_trades"]:
                    self.close_bought_quote(buyer, kind, seller_id, key)
                return True
        return False

    def authorize_shop_selection(self, op, submitted: str) -> None:
        from engine import purchase_writes, typed_trade
        from scenes import typed_market
        # (c182) The displayed selection remains authoritative even if checkout skips its usual handler.
        selected = getattr(self, "_shop_offers", {}).get(op.actor, {}).get(" ".join(submitted.split()))
        if (self.combat or selected is None or selected.buyer != op.actor
                or selected.place != self.player_of(op.actor).location or self.place.type not in self.BUSINESS_PLACES):
            purchase_writes.expect(self, None)
            return
        op.purchase_authority = {"source": op.text, "selection": selected._asdict()}
        rows, goods = typed_market.catalog(self, selected.buyer, refresh=False)
        item = goods.get((selected.seller, selected.kind, selected.key))
        if item and selected.kind == "ware" and item[1].kind not in ("item", "material"):
            return
        terms = typed_trade.Quote(selected.buyer, selected.place, selected.seller, selected.kind,
                                  selected.key, selected.quantity, selected.price // selected.quantity)
        if selected.quote_ref:
            valid = any(entry.ref == selected.quote_ref and quote == terms
                        for entry, quote in typed_market.binding_offers(self, selected.buyer, rows))
        else:
            valid = typed_trade.live_quote(terms, rows)
        can_pay = self.player_of(selected.buyer).character.coins >= terms.total
        purchase_writes.expect(self, terms, transfer=valid and can_pay, offer_ref=selected.quote_ref)

    def close_bought_quote(self, buyer, kind, seller_id, key):
        from engine import obligations
        for entry in obligations.open_ones(self.store, "shop_quote", seller_id, buyer):
            terms = entry.data["terms"]["listing"]
            if terms["kind"] == kind and terms["key"] == key:
                obligations.close(self.store, entry, "withdrawn", "purchased", self.minutes, remember=False)

    def shop_click(self, text: str) -> list | None:
        """The pane's hidden commands:  #shopbuy ware|stock <seller id> <key> <price>, the Buy row's own price as a whole number (f874)
        #shopsell <buyer id> <item uid> <qty> <total>, the Sell row's own count and price as whole numbers (f873); any other form is no
        longer on offer. With c131's switches on, #shopbuy offer <reference> instead (bind_shop_offers)."""
        parts = text.split()
        present = {n.id: n for n in self.present}
        done = False
        if parts[0].lower() == "#shopbuy":
            done = self.buy_selection(self.acting, parts, present)
        elif parts[0].lower() == "#shopsell" and len(parts) == 5 and all(p.isascii() and p.isdigit() for p in parts[3:]):   # (f873) old forms refused
            buyer = present.get(parts[1])
            mine = self.player_of(self.acting).character.inventory
            item = next((i for i in mine if i.uid == parts[2]), None)
            if buyer and item:                                          # (f822) the same checks as a typed sale, with the buyer the click names
                self.settle_sale(self.acting, item.uid, item.quantity, buyer.id, quiet=True, exact=True,      # (f872) the row's own lot
                                 terms=SaleTerms(int(parts[3]), int(parts[4])))                               # (f873) at the row's count and price
                done = True                                             # (f873) settle_sale says why itself when it refuses, once
        if not done:
            self.stale_offer(self.acting)
        return self.refresh_shop(after_click=True)

    @staticmethod
    def shop_window_trial() -> bool:
        return (R["bind_shop_clicks"] or R["verify_purchase_authority"]) and console.channel().windowed

    def refresh_shop(self, *, after_click: bool = False) -> list | None:
        from contextlib import nullcontext
        if self.shop_window_trial():
            from engine import operation
            op = operation.current()
            if op is not None:
                return self.prepare_shop_refresh(op)
        with console.scope("#shop") if after_click else nullcontext():
            self.show_shop()

    def prepare_shop_refresh(self, op) -> list:
        # (c131) Build stock inside the command and replace the visible shop only when its operation stands.
        calls = []
        capture = console.Channel()

        def keep(name, *args):
            calls.append((name, args, {}))
            op.repairs.update(console.take_tally())
            return name == "panel"

        capture.set("panel", lambda name, data: keep("panel", name, data))
        capture.set("note", lambda text: keep("note", text))
        with console.use(capture):
            self.show_shop()
        return calls
