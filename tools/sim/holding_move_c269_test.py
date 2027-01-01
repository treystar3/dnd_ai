"""(c269) Reconcile the chosen lot, the actual debit and credit, the receipt, and the reopened save."""
import sys
from dataclasses import replace
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path.cwd()))
import simlib
from core.interrupts import Interrupt
from engine import actor, holding, inventory, objects, operation
from llm.gateway import LLMError
from ui import console

simlib.install(simlib.Stub("warrior", 4))
page = simlib.quiet_console()
PLACE = "trading_square"


def lot(uid, count, origin="", good="torch"):
    return inventory.make_good(good, count).model_copy(update={"uid": uid, "origin": origin})


def seed(ws, *lots):
    player = ws.player_of(ws.acting)
    player.character.inventory = list(lots)
    ws.store.save_player(player)


def selected(ws, store, uid):
    return next(r for r in holding.reach(ws, ws.acting, (store,)) if r.id == uid)


def move(ws, ref, to, **options):
    with actor.bind(ws.actor), ws.store.character_rows(ws.acting) as saved:
        assert saved
        with ws.operation("test:c269", "Move the chosen thing") as op:
            transfer = holding.move(ws, ws.acting, ref, to, **options)
        assert op.state == "committed", op.failure
        assert op.moved == ([transfer] if transfer.credits else [])
        assert list(transfer.rows) == op.rows
        return transfer


def counts(lots):
    return {it.uid: it.quantity for it in lots}


def ground(ws):
    return inventory.ground_items(ws.store.load_place(PLACE), ws.minutes)


def chosen(game):
    ws = game.scene
    seed(ws, lot("A", 3), lot("B", 3))
    t = move(ws, selected(ws, "pack", "B"), "ground", n=1, reach_to="none")
    assert t.status == "all" and t.asked == t.delivered == 1 and not t.why
    assert t.debits == (holding.Debit(ws.acting, "pack", "", "B", 1),)
    uid = t.credits[0].id
    assert uid not in {"A", "B"} and t.credits == (holding.Credit("", "ground", PLACE, uid, 1),)
    row, = t.rows
    assert (row["kind"], row["of"], row["item"], row["count"], row["cause"]) == ("left", ws.acting, uid, 1, "set_down")
    assert row["shown"] == f"Left here: torch. Items left behind vanish after {inventory.RULES['ground_days']} days."
    assert ("ledger", row["shown"]) in page and row["say"] and row["carry"]
    assert t.things[0].uid == uid
    ws = game.reopen(opening=False)
    assert counts(ws.store.load_player().character.inventory) == {"A": 3, "B": 2}
    assert counts(ground(ws)) == {uid: 1}


def cap(game):
    ws = game.scene
    assert objects.O["per_place"] == 12
    def make(name):
        return objects.make(ws.store, PLACE, name, minute=ws.minutes)
    others = [make(f"stone {n}") for n in range(objects.O["per_place"])]
    new = make("almond bead")
    assert ws.store.load_entity(new.ref), "the newest object was evicted on creation at the tied cap"
    assert not ws.store.load_entity(others[0].ref)
    assert not objects.take(ws.store, new, ws.acting, ws.minutes)
    extra = make("stone spare")
    t = move(ws, selected(ws, "hand", new.ref), "lying", n=2)
    assert (t.status, t.asked, t.delivered, t.why) == ("part", 2, 1, "short")
    assert t.debits == (holding.Debit(ws.acting, "hand", "", new.ref, 1),)
    assert t.credits == (holding.Credit("", "lying", PLACE, new.ref, 1),)
    assert t.rows[0]["shown"] == "Left here: the almond bead."
    ws = game.reopen(opening=False)
    assert {o.ref for o in objects.here(ws.store, PLACE)} == {o.ref for o in [new, extra, *others[2:]]}
    ref = selected(ws, "lying", new.ref)
    t = move(ws, ref, "hand", n=3)
    assert (t.status, t.asked, t.delivered, t.why) == ("part", 3, 1, "short")
    assert t.debits == (holding.Debit("", "lying", PLACE, new.ref, 1),)
    assert t.credits == (holding.Credit(ws.acting, "hand", "", new.ref, 1),)
    assert t.rows[0]["shown"] == "Now in hand: the almond bead."
    assert game.reopen(opening=False).store.load_entity(new.ref).owner == ws.acting


def stale(game):
    ws = game.scene
    def ordinary():
        return objects.make(ws.store, PLACE, "spindle", minute=ws.minutes)
    def numbered():                                    # a thing an older save holds under the other name of its number
        e = objects.make(ws.store, PLACE, "folio", minute=ws.minutes)
        e.data["incarnation"] = e.data.pop("instance")
        ws.store.save_entity(e)
        return e
    def held():
        e = objects.make(ws.store, PLACE, "peg", minute=ws.minutes)
        e.data["incarnation"] = e.data.pop("instance")
        assert not objects.take(ws.store, e, ws.acting, ws.minutes)
        return e
    for make, store, to, field in ((ordinary, "lying", "hand", "instance"), (numbered, "lying", "hand", "incarnation"),
                                   (held, "hand", "lying", "incarnation")):
        old = make()
        ref = selected(ws, store, old.ref)
        ws.store.delete_entity(old.ref)
        new = make()
        assert old.ref == new.ref and type(old.data[field]) is int and old.data[field] != new.data[field]
        def gone():
            t = move(ws, ref, to, n=3)
            assert (t.asked, t.delivered, t.why, t.status) == (3, 0, "gone", "none")
            assert not (t.rows or t.credits or t.debits or t.things)
            assert ws.store.load_entity(new.ref).state == new.state
        gone()
        new.data.pop(field)
        other = "incarnation" if field == "instance" else "instance"
        new.data[other] = old.data[field]
        ws.store.save_entity(new)
        gone()
        ref = selected(ws, store, old.ref)
        t = move(ws, ref, to)
        assert t.delivered == 1
    e = ordinary()
    e.data.pop("instance")
    ws.store.save_entity(e)
    ref = selected(ws, "lying", e.ref)
    assert move(ws, ref, "hand").why == "gone"
    for invalid in (None, False, 0, -1, "1"):
        e.data.update(instance=invalid, incarnation=1)
        ws.store.save_entity(e)
        assert move(ws, selected(ws, "lying", e.ref), "hand").why == "gone"


def rules(game):
    rows = list(holding.MOVES.values())
    assert len(rows) == 5 and not holding.problems()
    assert holding.MOVES["lying", "pack"]["line"] == holding.MOVES["ground", "pack"]["line"]
    assert holding.problems(rows[:-1]) and holding.problems(rows + rows[:1])
    assert holding.problems(rows + [{"from": "worn", "to": "pack", "line": "{what}"}])
    for line in ("", "{", "{price}", "{}", "{what!r}", "{what:>10}", "{what} —"):
        assert holding.problems([dict(rows[0], line=line), *rows[1:]]), line


def origins(game):
    ws = game.scene
    for reach, credited, debited in (("none", [("B", 3, "boar")], [("B", 3)]),
            ("same", [("B", 5, "boar")], [("B", 3), ("C", 2)]),
            ("like", [("B", 5, "boar")], [("B", 3), ("C", 2)])):
        seed(ws, lot("A", 2, "wolf", "venison"), lot("B", 3, "boar", "venison"), lot("C", 4, "boar", "venison"))
        state = ws.store.load_place(PLACE)
        state.ground.clear()
        inventory.leave_on_ground(state, lot("old", 2, "boar", "venison"), ws.minutes - 1)
        ws.store.save_place(state)
        t = move(ws, selected(ws, "pack", "B"), "ground", n=5, reach_to=reach)
        assert [(d.id, d.n) for d in t.debits] == debited
        assert [(c.id, c.n, p.origin) for c, p in zip(t.credits, t.things, strict=True)] == credited
        assert t.delivered == sum(d.n for d in t.debits) == sum(c.n for c in t.credits)
        assert (t.why, t.status) == (("short", "part") if reach == "none" else ("", "all"))
        ws = game.reopen(opening=False)
        assert [(i.uid, i.quantity, i.origin) for i in ground(ws)] == [("old", 2, "boar"), *credited]
        assert counts(ws.store.load_player().character.inventory) == {
            i: n for i, n in (("A", 2-dict(debited).get("A", 0)), ("C", 4-dict(debited).get("C", 0))) if n}
    seed(ws, lot("old", 1))
    t = move(ws, selected(ws, "pack", "old"), "ground")
    assert t.credits[0].id not in {"old", "A", "B"} and counts(ground(ws))["old"] == 2


def rejects(fn, kind=ValueError):
    try:
        fn()
    except kind:
        return
    raise AssertionError(f"expected {kind.__name__}")


def faults(game):
    ws = game.scene
    seed(ws, lot("A", 2))
    ref = selected(ws, "pack", "A")
    rejects(lambda: holding.move(ws, ws.acting, ref, "ground"))
    with ws.operation("test:unbound") as unbound:
        assert not unbound.actor
        rejects(lambda: holding.move(ws, ws.acting, ref, "ground"))
    assert unbound.state == "committed" and not unbound.rows
    with actor.bind(ws.actor):
        op = operation.begin("test:bare", 0, 0, 0)
        try:
            rejects(lambda: holding.move(ws, ws.acting, ref, "ground"))
        finally:
            operation.end("rolled_back")
        with ws.operation("test:invalid") as op:
            for bad in (0, -1, True, 1.5):
                rejects(lambda: holding.move(ws, ws.acting, ref, "ground", n=bad))
            rejects(lambda: holding.move(ws, ws.acting, ref, "hand"))
            rejects(lambda: holding.move(ws, "another", ref, "ground"))
            rejects(lambda: holding.move(ws, ws.acting, replace(ref, owner="another"), "ground"))
            rejects(lambda: holding.move(ws, ws.acting, ref, "ground", reach_to="near"))
            e = objects.make(ws.store, PLACE, "pin", minute=ws.minutes)
            loose = selected(ws, "lying", e.ref)
            for bad in (None, -1, False, 3.5):
                rejects(lambda: holding.move(ws, ws.acting, loose, "pack", room=bad))
            rejects(lambda: holding.move(ws, ws.acting, loose, "pack", room=1))
            assert ws.store.load_entity(e.ref).state == "here"
            for qty in (-1, 0, 2):
                gear = next(iter(ws.player_of(ws.acting).character.equipment.values())).model_copy(update={"quantity": qty})
                seed(ws, gear)
                rejects(lambda: holding.move(ws, ws.acting, selected(ws, "pack", gear.uid), "ground", n=1))
            seed(ws, lot("A", 1), lot("A", 2))
            rejects(lambda: holding.move(ws, ws.acting, ref, "ground"))
            seed(ws, lot("A", 2).model_copy(update={"good": "unknown"}))
            rejects(lambda: holding.move(ws, ws.acting, ref, "ground"))
            seed(ws, lot("A", 2))
            t = holding.move(ws, ws.acting, replace(ref, id="missing"), "ground", n=7)
            assert (t.asked, t.delivered, t.why) == (7, 0, "gone")
        assert op.state == "committed" and not op.rows and not op.moved
    assert counts(ground(ws)) == {} and counts(ws.store.load_player().character.inventory) == {"A": 2}


def unsaved_seat(game):
    ws = game.scene
    ref = selected(ws, "lying", objects.make(ws.store, PLACE, "spool", minute=ws.minutes).ref)
    other = game.session.scene(game.catalog, game.store.load_player(), out=console.channel())
    other.player_of(other.acting).character.id = "unsaved"
    with actor.bind(other.actor), other.operation("test:unsaved") as op:
        rejects(lambda: holding.move(other, other.acting, ref, "hand"))
    assert op.state == "rolled_back" and game.store.player_text("unsaved") is None
    assert game.store.load_player().character.id == ws.acting
    assert game.store.load_entity(ref.id).state == "here" and not game.store.find_operation(op.id)


def two_scenes(game):
    ws = game.scene
    seed(ws, lot("A", 2))
    other = game.session.scene(game.catalog, game.store.load_player(), out=console.channel())
    with actor.bind(ws.actor), ws.operation("test:foreign-scene") as op:
        with actor.bind(other.actor):
            rejects(lambda: holding.move(other, other.acting, selected(other, "pack", "A"), "ground"))
    assert op.state == "committed" and not op.rows and not op.moved
    assert counts(ground(ws)) == {} and counts(game.store.load_player().character.inventory) == {"A": 2}


def corrupt_contributor(game):
    ws = game.scene
    seed(ws, lot("A", 1), lot("B", 0))
    with actor.bind(ws.actor), ws.operation("test:corrupt-later-lot") as op:
        rejects(lambda: holding.move(ws, ws.acting, selected(ws, "pack", "A"), "ground", n=2))
    assert op.state == "committed" and not op.rows
    assert counts(game.store.load_player().character.inventory) == {"A": 1, "B": 0} and not ground(ws)


def stale_seat(game):
    first = game.scene
    seed(first, lot("A", 2))
    second = game.session.scene(game.catalog, game.store.load_player(), out=console.channel())
    old = selected(second, "pack", "A")
    move(first, selected(first, "pack", "A"), "ground")
    with actor.bind(second.actor), second.operation("test:outdated-stock") as op:
        old_coins = second.player_of(second.acting).character.coins
        second.player_of(second.acting).character.coins += 1
        second.store.save_player(second.player_of(second.acting))
        holding.move(second, second.acting, old, "ground", n=2)
    assert op.state == "rolled_back" and not game.store.find_operation(op.id)
    assert counts(second.player_of(second.acting).character.inventory) == {"A": 1}
    assert game.store.load_player().character.coins == old_coins
    fresh = selected(second, "pack", "A")
    with actor.bind(second.actor), second.operation("test:retry-stock") as retry:
        second.player_of(second.acting).character.inventory.append(lot("other", 1, good="salt"))
        t = holding.move(second, second.acting, fresh, "ground", n=2)
    assert retry.state == "committed" and (t.asked, t.delivered, t.why) == (2, 1, "short")
    ws = game.reopen(opening=False)
    assert counts(game.store.load_player().character.inventory) == {"other": 1}
    assert sum(it.quantity for it in ground(ws)) == 2


def refusals(game):
    ws = game.scene
    def make(name):
        return objects.make(ws.store, PLACE, name, minute=ws.minutes)
    heavy = make("anvil")
    heavy.data["tags"] = ["heavy"]
    ws.store.save_entity(heavy)
    for i in range(objects.O["carried_most"]):
        assert not objects.take(ws.store, make(f"ribbon {i}"), ws.acting, ws.minutes)
    light = make("small spoon")
    for obj, why in ((heavy, "heavy"), (light, "full")):
        t = move(ws, selected(ws, "lying", obj.ref), "hand", n=2)
        assert (t.asked, t.delivered, t.why, t.rows, t.debits, t.credits) == (2, 0, why, (), (), ())
        assert ws.store.load_entity(obj.ref).state == "here"


def guest_scene(game, guest_id):
    return game.session.scene(game.catalog, game.store.load_player(guest_id), out=console.channel())


def guest(game):
    host = game.scene
    guest_id = "rowan"
    seed(host, lot("host", 4))
    other = simlib.copy_for_guest(host.player_of(host.acting), guest_id)
    other.character.inventory = [lot("guest", 3)]
    game.store.save_player(other, guest_id)
    ws = guest_scene(game, guest_id)
    ref = selected(ws, "pack", "guest")
    def check_seats(n, total):
        assert counts(host.player_of(host.acting).character.inventory) == counts(game.store.load_player().character.inventory) == {"host": 4}
        assert counts(ws.player_of(guest_id).character.inventory) == counts(game.store.load_player(guest_id).character.inventory) == {"guest": n}
        assert sum(it.quantity for it in ground(ws)) == total
    with ws.operation("test:unbound-guest") as op:
        rejects(lambda: holding.move(ws, guest_id, ref, "ground"))
    assert op.state == "rolled_back" and ws.acting == guest_id
    check_seats(3, 0)
    with actor.bind(ws.actor):
        with ws.operation("test:wrong-slot") as op:
            with ws.store.character_rows(guest_id):
                holding.move(ws, guest_id, ref, "ground")
        assert op.state == "rolled_back", "binding just the inner save must not commit a guest move into the host slot"
    check_seats(3, 0)
    with actor.bind(ws.actor), ws.store.character_rows(guest_id):
        with ws.operation("test:interrupt") as op:
            with patch.object(inventory, "leave_on_ground", side_effect=LLMError("stopped after debit")):
                holding.move(ws, guest_id, ref, "ground")
        assert op.state == "rolled_back" and not game.store.find_operation(op.id) and not game.store.unshown()
    check_seats(3, 0)
    ws.crash_after_commit = "test:retry"
    page.clear()
    try:
        with actor.bind(ws.actor), ws.store.character_rows(guest_id), ws.operation("test:retry") as retry:
            t = holding.move(ws, guest_id, ref, "ground")
    except Interrupt:
        pass
    else:
        raise AssertionError("missed the boundary between commit and display")
    row, = t.rows
    receipt = row["shown"]
    check_seats(2, 1)
    assert row["of"] == guest_id and game.store.unshown()[retry.id]["actor"] == guest_id and not page
    assert any(e["say"] == row["say"] for e in game.store.load_player(guest_id).carried)
    host = game.reopen(opening=False)
    assert not host.recover_unshown() and retry.id in game.store.unshown()
    ws = guest_scene(game, guest_id)
    with actor.bind(ws.actor), game.store.character_rows(guest_id):
        assert ws.recover_unshown() and page.count(("ledger", receipt)) == 1
        assert not ws.recover_unshown()
        assert ws.turn("I look around.") is True
    host = game.reopen(opening=False)
    assert not game.store.load_player(guest_id).carried and not game.store.unshown()
    ws = guest_scene(game, guest_id)
    check_seats(2, 1)


def put_ground(ws, *lots):
    state = ws.store.load_place(PLACE)
    state.ground = []
    for it in lots:
        inventory.leave_on_ground(state, it, ws.minutes - 17)
    ws.store.save_place(state)


def incoming(game):
    ws = game.scene
    for owned, available, ask, room, delivered, why, blocked in (
            (8, 4, 6, 1, 2, "no_room", 2), (6, 4, 6, 1, 4, "short", 0),
            (8, 5, 2, 1, 2, "", 0), (10, 5, 2, 1, 0, "no_room", 2),
            (9, 8, 7, 2, 7, "", 0)):
        seed(ws, lot("pack", owned))
        put_ground(ws, lot("ground", available), lot("neighbor", 2, "other"))       # not just like it (f1177)
        source = selected(ws, "ground", "ground")
        t = move(ws, source, "pack", n=ask, room=room)
        assert (t.asked, t.delivered, t.why) == (ask, delivered, why)
        assert t.debits == ((holding.Debit("", "ground", PLACE, "ground", delivered),) if delivered else ())
        quantities = {c.id: c.n for c in t.credits}
        assert sum(quantities.values()) == delivered and all(c.owner == ws.acting and c.store == "pack" for c in t.credits)
        assert list(quantities) == [i.uid for i in t.things] and "ground" not in quantities
        rows = {r["kind"]: r for r in t.rows}
        assert set(rows) == ({"gained"} if delivered else set()) | ({"left"} if blocked else set())
        if delivered:
            r = rows["gained"]
            assert (r["of"], r["count"], r["item"], r["lots"], r["quantities"]) == (ws.acting, delivered, "pack", list(quantities), quantities)
            assert r["shown"] == "Now in the pack: " + r["facts"]["what"] + "." and r["say"] and r["carry"]
        if blocked:
            r = rows["left"]
            assert (r["of"], r["cause"], r["count"], r["item"]) == (ws.acting, "no_room", blocked, "ground")
            assert r["facts"]["what"] == inventory.label(lot("x", blocked))
        ws = game.reopen(opening=False)
        saved = ws.store.load_place(PLACE).ground
        assert all(row["minute"] == ws.minutes - 17 for row in saved)
        remains = counts(ground(ws))
        assert remains.get("ground", 0) == available - delivered and remains["neighbor"] == 2
        assert sum(counts(ws.player_of(ws.acting).character.inventory).values()) == owned + delivered
        if not remains.get("ground"):
            assert move(ws, source, "pack", n=5, room=room).why == "gone"


def identity_on_entry(game):
    ws = game.scene
    gear = next(iter(ws.player_of(ws.acting).character.equipment.values())).model_copy(update={"uid": "gear"})
    for source, bag, ask, intact in ((lot("intact", 2), [], 2, True), (lot("partial", 3), [], 2, False),
            (lot("big", 12), [], 12, False), (lot("collision", 2), [lot("collision", 1, "other")], 2, False),
            (gear, [], 1, True)):
        seed(ws, *bag)
        put_ground(ws, source, lot("reserved", 3))
        ref = selected(ws, "ground", source.uid)
        with patch.object(inventory.streams, "new_id", side_effect=["reserved", "fresh1", "fresh2"]):
            t = move(ws, ref, "pack", n=ask, room=3)
        assert t.delivered == ask and (t.credits[0].id == source.uid) == intact
        assert all(c.id != "reserved" for c in t.credits) and len({c.id for c in t.credits}) == len(t.credits)
    seed(ws)
    put_ground(ws, lot("repeat", 1), lot("repeat", 2))
    with actor.bind(ws.actor), ws.store.character_rows(ws.acting), ws.operation("test:duplicate") as op:
        holding.move(ws, ws.acting, selected(ws, "ground", "repeat"), "pack", room=3)
    assert op.state == "committed" and counts(ground(ws)) == {"repeat~2": 2}       # (f1177) two piles under one id are two piles


def loose_good(game):
    ws = game.scene
    seed(ws, lot("existing", 10))
    obj = objects.make(ws.store, PLACE, "torch", minute=ws.minutes)
    ref = selected(ws, "lying", obj.ref)
    t = move(ws, ref, "pack", n=3, room=1)
    assert (t.asked, t.delivered, t.why, t.debits, t.credits) == (3, 0, "no_room", (), ())
    assert not any(r["kind"] == "gained" for r in t.rows) and ws.store.load_entity(obj.ref).state == "here"
    with actor.bind(ws.actor), ws.store.character_rows(ws.acting), ws.operation("test:rollback") as op:
        with patch.object(objects, "change", side_effect=LLMError("interrupted at conversion")):
            holding.move(ws, ws.acting, ref, "pack", n=3, room=2)
    assert op.state == "rolled_back" and counts(ws.player_of(ws.acting).character.inventory) == {"existing": 10}
    t = move(ws, ref, "pack", n=3, room=2)
    assert (t.asked, t.delivered, t.why) == (3, 1, "short")
    assert t.debits == (holding.Debit("", "lying", PLACE, obj.ref, 1),)
    assert t.rows[0]["item"] == t.credits[0].id and t.rows[0]["shown"] == "Now in the pack: torch."
    ws = game.reopen(opening=False)
    assert not ws.store.load_entity(obj.ref) and counts(ws.player_of(ws.acting).character.inventory)[t.credits[0].id] == 1
    assert move(ws, ref, "pack", n=4, room=3).why == "gone"


def ground_record(game):
    ws = game.scene
    seed(ws)
    put_ground(ws, lot("valid", 1), lot("other", 1), lot("other", 2))
    state = ws.store.load_place(PLACE)
    del state.ground[0]["item"]["quantity"]
    ws.store.save_place(state)
    assert move(ws, selected(ws, "ground", "valid"), "pack", room=1).delivered == 1
    put_ground(ws, lot("next", 2))
    with actor.bind(ws.actor), ws.store.character_rows(ws.acting), ws.operation("test:caught-mismatch") as op:
        with patch.object(inventory, "take_from_ground", side_effect=ValueError("ground changed")):
            rejects(lambda: holding.move(ws, ws.acting, selected(ws, "ground", "next"), "pack", room=2))
    assert op.state == "rolled_back"
    assert counts(game.store.load_player().character.inventory) == {"valid": 1} and counts(ground(ws)) == {"next": 2}


def caught_writes(game):
    ws = game.scene
    seed(ws, lot("pack", 2))
    token = objects.make(ws.store, PLACE, "amber button", minute=ws.minutes)
    for source, target, uid, module, call in (
            ("pack", "ground", "pack", inventory, "leave_on_ground"),
            ("lying", "hand", token.ref, holding.results, "result"),
            ("hand", "lying", token.ref, holding.results, "result")):
        ref = selected(ws, source, uid)
        with actor.bind(ws.actor), ws.store.character_rows(ws.acting), ws.operation("test:caught-write") as op:
            with patch.object(module, call, side_effect=ValueError("after debit")):
                rejects(lambda: holding.move(ws, ws.acting, ref, target))
        assert op.state == "rolled_back" and not game.store.find_operation(op.id) and not game.store.unshown()
        assert selected(ws, source, uid)
        if source == "pack":
            assert counts(game.store.load_player().character.inventory) == {"pack": 2} and not ground(ws)
        transfer = move(ws, ref, target)
        assert transfer.delivered == 1 and len(transfer.rows) == len(transfer.credits) == 1
    ws = game.reopen(opening=False)
    assert counts(game.store.load_player().character.inventory) == {"pack": 1}
    assert sum(item.quantity for item in ground(ws)) == 1 and selected(ws, "lying", token.ref)


def guest_pickups(game):
    host = game.scene
    seed(host, lot("host", 2))
    who = "second"
    other = host.player_of(host.acting).model_copy(deep=True)
    other.character.id = who
    other.character.inventory = [lot("guest", 3)]
    game.store.save_player(other, who)
    for source in ("ground", "lying"):
        ws = guest_scene(game, who)
        if source == "ground":
            put_ground(ws, lot("selected", 2))
            uid = "selected"
            writer, name = inventory, "take_from_ground"
        else:
            uid = objects.make(ws.store, PLACE, "torch", minute=ws.minutes).ref
            writer, name = objects, "change"
        ref = selected(ws, source, uid)
        before = counts(ws.player_of(who).character.inventory)["guest"]
        with actor.bind(ws.actor), ws.store.character_rows(who):
            with ws.operation("test:before-credit") as op:
                with patch.object(writer, name, side_effect=LLMError("interrupted after credit")):
                    holding.move(ws, who, ref, "pack", room=1)
            assert op.state == "rolled_back" and counts(ws.player_of(who).character.inventory) == {"guest": before}
            assert selected(ws, source, uid) == ref
            ws.crash_after_commit = "test:committed-pickup"
            try:
                with ws.operation("test:committed-pickup") as saved:
                    t = holding.move(ws, who, ref, "pack", room=1)
            except Interrupt:
                pass
            else:
                raise AssertionError("expected a committed, unshown receipt")
        assert ws.store.unshown()[saved.id]["actor"] == who
        host = game.reopen(opening=False)
        assert not host.recover_unshown() and counts(game.store.load_player().character.inventory) == {"host": 2}
        ws = guest_scene(game, who)
        with actor.bind(ws.actor), ws.store.character_rows(who):
            page.clear()
            assert ws.recover_unshown() and not ws.recover_unshown()
            assert page.count(("ledger", t.rows[0]["shown"])) == 1
        assert counts(game.store.load_player(who).character.inventory) == {"guest": before + 1}
        assert t.rows[0]["say"] in [entry["say"] for entry in game.store.load_player(who).carried]
        if source == "ground":
            assert counts(ground(ws)) == {uid: 1}
        else:
            assert not game.store.load_entity(uid)


CASES = (chosen, cap, stale, rules, origins, faults, unsaved_seat, two_scenes, corrupt_contributor, stale_seat,
         refusals, guest, incoming, identity_on_entry, loose_good, guest_pickups, ground_record, caught_writes)
for case in CASES:
    if len(sys.argv) > 1 and case.__name__ not in sys.argv[1:]:
        continue
    game = simlib.campaign(f"holding_move_{case.__name__}_c269", seed=4, location=PLACE)
    try:
        case(game)
        print("ok", case.__name__)
    finally:
        game.close()
print("ALL PASS")
