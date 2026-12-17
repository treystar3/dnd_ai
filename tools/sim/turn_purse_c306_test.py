"""A completed input accounts for the change in each saved character's copper (c306)."""
import json
import os
import sys
from contextlib import contextmanager
from unittest.mock import patch

sys.path.insert(0, ".")
import simlib
from engine import actor, ledger, operation, purse
from storage.campaign import CampaignStore
from tools.turn_purse import purse_problems, start


class RollBack(Exception):
    pass


@contextmanager
def recorded(store, *, rollback=False, keep=None):
    op = operation.begin("action:test", store.meta.steps, 0, store.revision())
    try:
        with store.transaction():
            yield op
            store.commit_operation(op, keep=keep)
            if rollback:
                raise RollBack()
    except RollBack:
        operation.end("rolled_back")
    else:
        operation.end("committed")


def move(store, slot, amount, why):
    player = store.load_player(slot)
    moved = purse.move(player.character, amount, why, say="")
    assert moved == amount
    store.save_player(player, slot)


def set_balance(store, slot, coins):
    player = store.load_player(slot)
    player.character.coins = coins
    store.save_player(player, slot)


def purse_cases(store):
    first = store.load_player()
    first.character.id = "mira"
    first.character.coins = 500
    store.save_player(first)
    other = first.model_copy(deep=True)
    other.character.id = "fenn"
    other.character.coins = 90
    before = start(store)
    store.save_player(other, "fenn")
    assert not purse_problems(store, before), "a new character's opening money is part of their kit"

    before = start(store)
    set_balance(store, "player", 489)
    ledger.add("given", of="mira", item="reed", say="A purse changed hands.")
    problems = purse_problems(store, before)
    assert len(problems) == 1 and "mira" in problems[0] and "-11" in problems[0], problems
    print("PASS an item row and its words cannot account for 11 missing copper")

    before = start(store)
    with recorded(store) as op:
        move(store, "fenn", 9, "sale")
        op.rows.append(dict(op.rows[-1]))
    problems = purse_problems(store, before)
    assert len(problems) == 1 and "fenn" in problems[0] and "18" in problems[0], problems
    print("PASS a duplicate in the committed receipt is visible even with one live ledger row")

    before = start(store)
    with recorded(store):
        ledger.add("received", of="fenn", why="wage", amount=27)
    problems = purse_problems(store, before)
    assert len(problems) == 1 and "fenn" in problems[0] and "27" in problems[0], problems
    print("PASS a receipt alone reports the unearned 27 copper")

    before = start(store)
    with recorded(store):
        ledger.add("found", of="fenn", why={"map": "surveyed"}, amount=3)
        ledger.add("given", of="fenn", item="reed", why="gift")
        ledger.add("received", of="fenn", why="price", amount=5)
        ledger.add("paid", of="fenn", why="price", amount=0)
    assert not purse_problems(store, before), "items, other directions and zero-price deals move no copper"
    before = start(store)
    with recorded(store):
        ledger.add("received", of=["fenn"], why="loot", amount=3)
        ledger.add("paid", of="mira", why="price", amount=-2)
    problems = purse_problems(store, before)
    assert len(problems) == 2 and any("fenn" in p for p in problems) and any("mira" in p for p in problems), problems
    print("PASS valid coin kinds follow their reason, and malformed owner or amount fields are reported")

    before = start(store)
    with recorded(store) as sent:
        move(store, "player", -13, "gift")
    with recorded(store, rollback=True) as undone:
        move(store, "fenn", 70, "reward")
    with recorded(store) as taken:
        move(store, "fenn", 13, "wage")
    assert store.load_player().character.coins == 476 and store.load_player("fenn").character.coins == 112
    assert not purse_problems(store, before, line_ops=[sent, undone, taken])
    print("PASS both sides of a transfer by ID, including a rolled-back receipt still in memory")

    before = start(store)
    with recorded(store) as op:
        move(store, "player", -6, "gift")
        move(store, "fenn", 6, "wage")
        op.rows[1]["of"] = "mira"
    problems = purse_problems(store, before)
    assert len(problems) == 2 and all(any(who in p for p in problems) for who in ("mira", "fenn")), problems
    print("PASS a transfer attributed to the wrong same-name character reports both IDs")

    loose = actor.ActorContext(registers=actor.Registers())
    with actor.bind(loose):
        move(store, "fenn", 5, "loot")
        ledger.end()
        move(store, "fenn", 5, "loot")
    before = start(store, registers=loose.registers)
    with actor.bind(loose):
        ledger.end()
        move(store, "fenn", 5, "loot")
    assert not purse_problems(store, before)
    before = start(store, registers=loose.registers)
    with actor.bind(loose):
        fresh = ledger.add("received", of="fenn", why="loot", amount=5)
        loose.registers.rows.append(fresh)
        set_balance(store, "fenn", 138)
    problems = purse_problems(store, before)
    assert len(problems) == 1 and "fenn" in problems[0] and "10" in problems[0], problems
    print("PASS direct fight receipts survive a ledger close and repeated rows count independently")

    before = start(store)
    with recorded(store, keep=1) as first_op:
        move(store, "player", -17, "wager")
    with recorded(store, keep=1) as second_op:
        move(store, "player", 8, "wager")
    latest = start(store)
    assert not purse_problems(store, latest, line_ops=[first_op, second_op]), "previous input receipts are stale"
    assert not purse_problems(store, before, line_ops=[sent, undone, first_op, second_op])
    problems = purse_problems(store, before, line_ops=[sent, undone, second_op])
    assert len(problems) == 1 and "history" in problems[0], problems
    print("PASS the saved window can trim a valid input, and missing operation history is reported explicitly")


def shop_cases(game):
    scene, store = game.scene, game.store
    scene.enter("parth")
    for person in scene.present:
        simlib.view(person, scene.acting).met = True
        store.save_npc(person)
    scene.player_of(scene.acting).character.coins = 0
    store.save_player(scene.player_of(scene.acting))
    seller, ware = next((s, w) for s in scene.shop_data()["sellers"] for w in s["wares"]
                        if w["kind"] == "ware" and w["price"] > 0)
    buy = f"#shopbuy ware {seller['id']} {ware['key']} {ware['price']}"
    before = start(store)
    scene.play(buy)
    assert store.load_player().character.coins == 0
    assert not purse_problems(store, before, line_ops=scene.line_ops)
    scene.player_of(scene.acting).character.coins = ware["price"]
    store.save_player(scene.player_of(scene.acting))
    before = start(store)
    scene.play(buy)
    assert store.load_player().character.coins == 0
    assert not purse_problems(store, before, line_ops=scene.line_ops)
    print("PASS refusing an unaffordable shop button and buying the same offer with its exact price")


def concurrent_reader(store):
    writer = CampaignStore.open_or_create(store.root.name, store.root.parent)
    read = store.load_operations

    def commit_between_reads():
        with recorded(writer):
            move(writer, "player", 3, "sale")
        return read()

    try:
        with patch.object(store, "load_operations", commit_between_reads):
            before = start(store)
        assert not purse_problems(store, before), "a concurrent sale must be wholly after the opening snapshot"
        before = start(store)
        with patch.object(store, "load_operations", commit_between_reads):
            problems = purse_problems(store, before)
        assert not problems, problems
        print("PASS a second connection committing between balance and operation reads cannot split either snapshot")
    finally:
        writer.close()


def staged_balance(store):
    player = store.load_player()
    player.character.coins += 40
    before = start(store, character=player.character)
    opening = player.character.coins
    store.save_player(player)
    problems = purse_problems(store, before)
    assert len(problems) == 1 and f"live purse held {opening}" in problems[0], problems
    assert "+40" in problems[0] and "during this input is +0 copper" in problems[0], problems

    player.character.coins -= 12
    before = start(store, character=player.character)
    opening = player.character.coins
    with recorded(store):
        purse.move(player.character, 2, "loot", say="")
        player.character.coins += 8
        store.save_player(player)
    problems = purse_problems(store, before)
    assert len(problems) == 1 and f"live purse held {opening}" in problems[0], problems
    assert "-12" in problems[0] and "during this input is +8 copper" in problems[0], problems
    print("PASS a staged fixture balance is reported separately from any further unreceipted change")


def caller_saves(store):
    player = store.load_player()
    character = player.character
    saved = character.coins
    before = start(store, character=character)
    purse.move(character, -17, "gift", say="")
    assert store.load_player().character.coins == saved and character.coins == saved - 17
    assert not purse_problems(store, before, live_character=character), "a direct action's caller still holds the debit"
    assert purse_problems(store, before), "an ordinary committed input must have saved that debit"

    before = start(store, character=character)
    store.save_player(player)
    assert not purse_problems(store, before, live_character=character), "flushing earlier work does not make a new payment"
    before = start(store, character=character)
    purse.move(character, -3, "price", say="")
    store.save_player(player)
    assert not purse_problems(store, before, live_character=character), "a direct action may also save its own payment"

    before = start(store, character=character)
    character.coins -= 9
    other = store.load_player("fenn")
    other.character.coins += 4
    store.save_player(other, "fenn")
    problems = purse_problems(store, before, live_character=character)
    assert len(problems) == 2, problems
    assert any("mira" in p and "-9" in p and "live" in p for p in problems), problems
    assert any("fenn" in p and "+4" in p for p in problems), problems
    print("PASS direct controls reconcile their own live purse and every other saved purse")


def overlapping_inputs(store):
    other = CampaignStore.open_or_create(store.root.name, store.root.parent)
    try:
        for valid_left, valid_right in ((False, False), (True, True), (True, False), (False, True)):
            left, right = start(store), start(other)
            pair = []
            for handle, delta, valid in ((store, 7, valid_left), (other, -7, valid_right)):
                with recorded(handle) as op:
                    if valid:
                        move(handle, "player", delta, "wager")
                    else:
                        p = handle.load_player()
                        p.character.coins += delta
                        handle.save_player(p)
                pair.append(op)
            for handle, opening, op, expected, valid in ((store, left, pair[0], "+7", valid_left),
                                                         (other, right, pair[1], "-7", valid_right)):
                problems = purse_problems(handle, opening, line_ops=[op])
                if valid:
                    assert not problems, problems
                else:
                    assert len(problems) == 1 and expected in problems[0] and "mira" in problems[0], problems
        print("PASS overlapping inputs cannot conceal opposite missing receipts or borrow another input's valid payment")
    finally:
        other.close()


def interruptions_and_external_writes(store):
    import gc
    import weakref
    for _ in range(3):
        before = start(store)
        journal = weakref.ref(before.journal)
        op = operation.begin("action:interrupt", store.meta.steps, 0, store.revision())
        try:
            with store.transaction():
                move(store, "player", 12, "loot")
                store.commit_operation(op)
                raise KeyboardInterrupt()
        except KeyboardInterrupt:
            operation.end("rolled_back")
        assert not purse_problems(store, before) and store._purse_transaction is None
        del before
        gc.collect()
        assert journal() is None, "an interrupted input kept observations for a finished campaign"

    with patch.dict(os.environ, MERAVIA_CHECK_TURNS=""):
        unwatched = CampaignStore.open_or_create(store.root.name, store.root.parent)
    try:
        before = start(store)
        with recorded(store) as ours:
            move(store, "player", 5, "wage")
        with recorded(unwatched):
            move(unwatched, "player", -5, "fee")
        problems = purse_problems(store, before, line_ops=[ours])
        assert len(problems) == 1 and "cannot attribute" in problems[0], problems
        print("PASS interruption releases operation evidence, and an unseen overlapping writer is reported")
    finally:
        unwatched.close()


def raw_balances(store):
    from engine import inventory
    original = store.player_text("fenn")
    body = json.loads(original)
    item = inventory.make_good("torch", 1).model_dump(mode="json")
    body["character"]["inventory"].append({**item, "quantity": "invalid stack"})
    store._players.put(body, "fenn")
    try:
        before = start(store)
        assert not purse_problems(store, before)
        body["character"].pop("coins")
        store._players.put(body, "fenn")
        assert start(store).balances["fenn"] == 0
        before = start(store)
        body["character"]["coins"] = "7"
        with recorded(store):
            store._players.put(body, "fenn")
        try:
            purse_problems(store, before)
        except ValueError as error:
            assert "fenn" in str(error) and "purse" in str(error), error
        else:
            raise AssertionError("a saved string is not an integer balance")
        print("PASS purse reads isolate unrelated malformed items, recognize omitted starting copper and reject literal strings")
    finally:
        store._players.put(json.loads(original), "fenn")


def writer_lock(store):
    from npc.models import NPC
    other = CampaignStore.open_or_create(store.root.name, store.root.parent)
    try:
        before = start(store)
        player = store.load_player()
        op = operation.begin("action:ordinary", store.meta.steps, 0, store.revision())
        try:
            with store.transaction():
                other.save_npc(NPC(id="purse-c306-smith", name="Smith", people="human", role="smith", location="smithy"))
                store.save_player(player)
                store.commit_operation(op)
        finally:
            operation.end("committed" if store.find_operation(op.id) else "rolled_back")
        assert not purse_problems(store, before, line_ops=[op])
        print("PASS watching a transaction does not pin its snapshot before the game's first read or write")
    finally:
        other.close()


def campaign_identity(store):
    handles = [CampaignStore.open_or_create(f"turn_purse_c306_{name}", store.root.parent) for name in ("left", "right")]
    try:
        for handle in handles:
            handle.shop_scope = "same-replayed-shop"
            handle.save_player(store.load_player())
        starts = [start(handle) for handle in handles]
        for handle in handles:
            op = operation.begin("action:wage", 0, 0, handle.revision(), op_id="same-op-id")
            with handle.transaction():
                move(handle, "player", 5, "wage")
                handle.commit_operation(op)
            operation.end("committed")
        for handle, initial in zip(handles, starts):
            assert not purse_problems(handle, initial), "separate files can replay identical revisions, IDs and shop scopes"
        print("PASS identically replayed operations in two campaign files keep independent observations")
    finally:
        for handle in handles:
            handle.close()


def legacy_receipt_history(store):
    old = store.load_operations()
    old["ops"].insert(0, {"id": "legacy", "kind": "line", "rows": [
        {"kind": "paid", "why": "price", "of": "player", "amount": 999}]})
    store._put("operations", json.dumps(old))
    before = start(store)
    with recorded(store):
        move(store, "player", 3, "sale")
    assert not purse_problems(store, before), "an unnumbered old receipt belongs to an earlier input"
    current = store.load_operations()
    revision = current["ops"][-1].pop("revision")
    assert revision == current["revision"]
    store._put("operations", json.dumps(current))
    problems = purse_problems(store, before)
    assert len(problems) == 1 and "history incomplete" in problems[0], problems
    print("PASS old unnumbered history is ignored and a missing current revision is reported")


if __name__ == "__main__":
    simlib.install(simlib.Stub("warrior", 3))
    simlib.quiet_console()
    game = simlib.campaign("turn_purse_c306_test", seed=7)
    try:
        purse_cases(game.store)
        concurrent_reader(game.store)
        staged_balance(game.store)
        caller_saves(game.store)
        overlapping_inputs(game.store)
        raw_balances(game.store)
        interruptions_and_external_writes(game.store)
        writer_lock(game.store)
        campaign_identity(game.store)
        legacy_receipt_history(game.store)
    finally:
        game.close()
    shop = simlib.campaign("turn_purse_shop_c306_test", seed=7, minutes=0, location="parth")
    try:
        shop_cases(shop)
    finally:
        shop.close()
