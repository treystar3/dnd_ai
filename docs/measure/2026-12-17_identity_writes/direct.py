"""Call boundaries directly. These deliberately supply identities an ordinary caller should reject."""
from random import Random
from types import SimpleNamespace

from scratch import finish, game, guest, merchant, play
from core.models import Entity
from engine import (act, along, enchanting, entities, equipment, inventory, items, mounts,
                    objects, obligations, pulse, quests, shared_support, situation_parts)
from llm.contracts import ActionIntent


def owners():
    with game("owners") as (g, s, _, _):
        p = s.player_of(s.acting)
        other = guest(g)
        mount = min((m for m in mounts.CATALOG.values() if m.get("price")), key=lambda m: m["price"])
        price = mount["price"]
        other.character.level = mount["min_level"]
        other.character.coins = price + 17
        g.store.save_player(other, "guest")
        with s.operation("audit") as op:
            assert mounts.buy(p, other.character, mount, price) == ""
            g.store.save_player(other, "guest")
        assert op.state == "committed"
        p = g.reopen(False).player
        other = g.store.load_player("guest")
        assert p.mount == mount["id"] and not other.mounts and other.character.coins == 17
        print("Mount", p.mount, "host received, guest paid", price)


def kit():
    with game("gear") as (g, s, _, _):
        p = s.player_of(s.acting)
        c = p.character
        c.coins = 5000
        other = guest(g)
        hood = items.make("warded_hood", "rare", 1)
        other.character.inventory.append(hood)
        g.store.save_player(other, "guest")
        g.store.save_player(p)
        option = enchanting.available(c, hood)[0]
        with s.operation("audit") as op:
            won, words = enchanting.enchant(c, hood, option, Random(1))
            assert won, words
            assert not equipment.check(c, hood)
            equipment.equip(c, hood)
        assert op.state == "committed"
        c = g.reopen(False).player.character
        other = g.store.load_player("guest")
        their = inventory.by_uid(other.character.inventory, hood.uid)
        assert their and not their.enchantments and c.equipment["head"].enchantments and c.coins < 5000
        assert c.equipment["head"].uid == their.uid
        print("Gear", their.uid, "host equipped and enchanted a guest lot, spent", 5000-c.coins)


def rewards():
    with game("wages", location="trading_square") as (g, s, _, _):
        guest(g)
        b = g.store
        n = merchant(s)
        person = merchant(s, "Ruth")
        order = obligations.open_(b, "work", n.id, "guest", "Carry boxes", s.minutes,
                                  terms=dict(task="Carry boxes", minutes=20, pay=73))
        with s.operation("audit") as op:
            s.finish_wage_work(s.acting, person, order, "Carry boxes")
        assert op.state == "committed", s.last_failure
        assert b.load_entity(order.ref).state == "taken"
        assert b.load_player().character.coins == 1073
        print("Wage", "guest order for", n.id, "credited to host under", person.id)
        # No preceding sale or debit. Pass an item that stays in the pack.
        p = s.player_of(s.acting)
        lot = inventory.make_good("torch")
        p.character.inventory.append(lot)
        b.save_player(p)
        with s.operation("audit") as op:
            s.finish_sale(lot, person, quiet=True, paid=21)
        assert op.state == "committed", s.last_failure
        c = g.reopen(False).player.character
        assert c.coins == 1094 and inventory.by_uid(c.inventory, lot.uid)
        print("Sale", "credited 21 for", lot.uid, "still held")


def collections():
    with game("bags") as (g, s, _, _):
        p = s.player_of(s.acting)
        other = guest(g)
        lot = inventory.make_good("torch")
        p.character.inventory.append(lot)
        g.store.save_player(p)
        # Detached source plus a real destination. No actual campaign debit.
        shadow = g.store.load_player().character.inventory
        assert inventory.move_lots(shadow, other.character.inventory, lot.uid, 1, 20)
        g.store.save_player(other, "guest")
        remote = g.store.load_place("parth")
        inventory.leave_on_ground(remote, lot, s.minutes)
        g.store.save_place(remote)
        g.reopen(False)
        holders = [slot for slot in ("player", "guest")
                   if inventory.by_uid(g.store.load_player(slot).character.inventory, lot.uid)]
        assert len(holders) == 2 and inventory.by_uid(inventory.ground_items(g.store.load_place("parth"), 600), lot.uid)
        print("Bags", lot.uid, holders, "and Parth ground")
        assert not inventory.move_lots([lot, lot], [], lot.uid, 1, 20)
        try:
            inventory.take_from_ground(remote, "missing", 1)
        except ValueError:
            pass
        else:
            raise AssertionError("missing local lot debited")


def trades():
    with game("trades", location="trading_square") as (g, s, _, _):
        p = s.player_of(s.acting)
        n = merchant(s)
        actual = next(w for w in s.wares_of(n) if w.id == "healing_draught")
        stale = n.model_copy(deep=True)
        n.location = "parth"
        g.store.save_npc(n)
        s.residents = s.present = []
        with s.operation("audit") as op:
            assert s.buy_ware(stale, actual, quiet=True)
        assert op.state == "committed" and g.store.load_player().character.coins < 1000
        print("Ware", "absent seller saved at", g.store.load_npc(n.id).location)
        n.location = "parth"
        g.store.save_npc(n)
        g.store.save_merchant_restock(n)
        lot = items.make("leather_cap")
        n.stock_day += 1
        n.stock = [lot.model_dump()]
        g.store.save_merchant_restock(n)
        with s.operation("audit") as op:
            assert s.buy_stock_item(n, lot, 12, quiet=True)
        assert op.state == "committed", s.last_failure
        assert not g.store.load_npc(n.id).stock
        assert g.store.take_merchant_stock(n, lot.uid) is None
        n = g.store.load_npc(n.id)
        n.location = "parth"
        g.store.save_npc(n)
        gift = inventory.make_good("torch")
        p.character.inventory.append(gift)
        g.store.save_player(p)
        with s.operation("audit") as op:
            s.give_goods(ActionIntent(kind="give", item="torch", target=n.id), "give Lina the torch",
                         n, held=gift, confirmed=True)
        assert op.state == "committed", s.last_failure
        c = g.reopen(False).player.character
        assert any(it.base == "leather_cap" for it in c.inventory)
        assert inventory.by_uid(g.store.load_npc(n.id).possessions, gift.uid)
        print("Stock and gift", "remote shelf emptied and remote torch delivered", gift.uid)


def objects_and_places():
    with game("objects") as (g, s, _, _):
        b = g.store
        at = s.player_of(s.acting).location
        guest(g)
        old = objects.make(b, at, "bronze bell", "a red ribbon", minute=s.minutes)
        assert objects.configure(b, old, "a red ribbon", "red", "blue", s.minutes)
        saved = b.load_entity(old.ref)
        objects.change(b, saved, "gone", s.minutes)
        new = objects.make(b, at, "bronze bell", "a fresh ribbon", minute=s.minutes)
        assert old.ref == new.ref and old.data["instance"] != new.data["instance"]
        objects.change(b, old, "gone", s.minutes)
        assert b.load_entity(new.ref) is None
        print("Objects", old.ref, "old instance removed new", old.data["instance"], new.data["instance"])
        placed = objects.make(b, at, "clay jar", "red clay", minute=s.minutes)
        stale = b.load_entity(placed.ref)
        placed.owner = "guest"
        entities.move(b, placed, "carried", s.minutes)
        objects.configure(b, stale, "red clay", "red", "green", s.minutes)
        assert not b.load_entity(placed.ref).owner
        objects.drop(b, placed, "missing-hall", s.minutes)
        assert b.load_entity(placed.ref).place == "missing-hall"
        print("Holder", "stale edit stripped guest, drop accepted missing-hall")
        far = objects.make(b, "parth", "clay bowl", minute=s.minutes)
        assert at != far.place
        target = SimpleNamespace(ref=far.ref, code="o1", kind="object")
        delta = SimpleNamespace(target="o1", becomes="broken")
        assert act.apply(s, s.acting, {"o1": target}, [delta], "success")
        assert b.load_entity(far.ref).state == "broken"
        print("Act", "caller-supplied remote target broken")
        first = objects.make(b, "parth", "red ball", minute=0)
        second = objects.make(b, "greywood", "green ball", minute=0)
        objects.trim(b, "", (int(objects.O["fade_days"])+1)*1440)
        assert not any(b.load_entity(x.ref) for x in [first, second])
        print("Trim", "empty place deleted balls in two places")
        e = entities.begin(b, "object", "reused", "first", 1, place=at)
        entities.begin(b, "object", e.ref, "replacement", 2, place="parth")
        assert b.load_entity(e.ref).name == "replacement"
        entities.move(b, e, "broken", 3)
        assert b.load_entity(e.ref).name == "first"
        ghost = objects.make(b, "missing-hall", "tongs", owner="unknown", minute=s.minutes)
        st = b.load_place("missing-hall")
        b.save_place(st)
        cart = Entity(ref="cart", kind="support_carrier", name="Cart", owner="guest", place=at)
        b.save_entity(cart)
        shared_support.move_carrier(b, "guest", at, "missing-hall")
        g.reopen(False)
        assert g.store.load_entity(ghost.ref).owner == "unknown"
        assert g.store.load_entity("cart").place == "missing-hall"
        assert "missing-hall" in g.store.list_places() and "missing-hall" not in g.world.places
        print("Registry", "unregistered holder, place and carrier destination persisted")


def residents():
    with game("people", location="trading_square") as (g, s, _, _):
        b = g.store
        n = merchant(s)
        stale = b.load_npc(n.id)
        pulse.move_npc(b, n, "parth")
        pulse.move_npc(b, stale, "greywood")
        assert all(n.id in b.load_place(place).residents for place in ("parth", "greywood"))
        print("Residents", "one person listed at Parth and Greywood")
        pulse.take_out(b, n)
        assert not b.load_npc(n.id).location and n.id in b.load_place("greywood").residents
        s.ensure_stock(stale)
        stale = b.load_npc(n.id)
        stale.location = "greywood"
        b.save_npc_later(stale)
        pulse.move_npc(b, n, "parth")
        b.flush_later()
        assert b.load_npc(n.id).location == "greywood"
        print("Queue", "later save undid a move to Parth")
        e = along.begin(b, s.world, stale, "missing", ["parth", "greywood"], "parth", s.minutes)
        along.set_down(b, e, s.minutes)
        assert b.load_npc(n.id).location == "parth"
        along.end(b, s.world, e, s.minutes, "greywood")
        assert b.load_npc(n.id).location == "greywood"
        phantom = stale.model_copy(update={"id": "missing"})
        lot = situation_parts.give_stock(b, phantom, "torch", 2, "unknown", s.minutes)
        assert situation_parts.take_stock(b, phantom.id, "torch", 1, s.minutes) == 1
        g.reopen(False)
        assert g.store.load_entity(lot.ref).data["count"] == 1 and not g.store.npc_exists("missing")
        print("People", "unknown escort owner and absent stock holder accepted")
        phantom.stock_day = 8
        g.store.save_merchant_restock(phantom)
        assert g.store.npc_exists("missing")
        print("Restock", "missing seller created")


def custody():
    with game("custody") as (g, s, _, _):
        b = g.store
        other = guest(g)
        n = merchant(s)
        n.role = "prisoner"
        b.save_npc(n)
        other.prisoners[n.id] = {"escort": True}
        b.save_player(other, "guest")
        e = entities.begin(b, "captive", "captive:" + n.id, n.name, s.minutes,
                           place=n.location, owner="guest", links={"npc": n.id})
        assert n.id not in s.player_of(s.acting).prisoners
        with s.operation("audit") as op:
            s.drop_prisoner(n, "released", state="released")
        assert op.state == "committed", s.last_failure
        g.reopen(False)
        assert g.store.load_entity(e.ref).state == "released" and g.store.load_npc(n.id).gone
        assert n.id in g.store.load_player("guest").prisoners
        print("Custody", "guest still lists the prisoner released by the host")


def keys():
    with game("keys") as (g, s, _, _):
        b = g.store
        p = s.player_of(s.acting)
        other = guest(g)
        q = quests._quest("hunt", "F", "Hunt a wolf", s.minutes, creature="wolf")
        p.quests.append(q)
        other.quests.append(dict(q, title="Hunt a boar", creature="boar"))
        b.save_player(other, "guest")
        b.save_player(p)
        def open_for(who, job, when):
            return obligations.open_(b, "contract", "guild", who, job["title"], when,
                                     terms={"quest": job["id"]}, key=job["id"])
        theirs = open_for("guest", other.quests[0], 5)
        mine = open_for(s.acting, q, 6)
        play(s, "#questabandon " + q["id"])
        assert not g.reopen(False).player.quests
        assert g.store.load_entity(theirs.ref).state == "broken" and g.store.load_entity(mine.ref).state == "active"
        assert g.store.load_player("guest").quests
        print("Shared quest key", "host abandoned, guest obligation broken")


def use_and_credit():
    with game("consumable") as (g, s, _, _):
        other = guest(g)
        medicine = inventory.make_good("healing_draught")
        gift = inventory.make_good("torch")
        other.character.inventory.extend([medicine, gift])
        g.store.save_player(other, "guest")
        p = s.player_of(s.acting)
        def torches(c):
            return sum(x.quantity for x in c.inventory if x.good == "torch")
        before = torches(p.character)
        p.character.health = 1
        g.store.save_player(p)
        with s.operation("audit") as op:
            s.consume(medicine)
            s.to_pack(gift)
        assert op.state == "committed", s.last_failure
        c = g.reopen(False).player.character
        theirs = g.store.load_player("guest").character.inventory
        assert c.health > 1 and inventory.by_uid(theirs, medicine.uid)
        assert inventory.by_uid(theirs, gift.uid) and torches(c) == before + 1
        print("Use", "host healed, guest kept medicine, host gained one torch without a guest debit")


if __name__ == "__main__":
    try:
        owners()
        kit()
        rewards()
        collections()
        trades()
        objects_and_places()
        residents()
        custody()
        keys()
        use_and_credit()
    finally:
        finish()
