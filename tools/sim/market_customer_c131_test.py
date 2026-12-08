"""A second shop customer keeps their saved purse and pack through a purchase, sale, rollback and reopen."""
import json
import sys
from contextlib import redirect_stdout
from io import StringIO
from unittest.mock import patch
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, ".")

import simlib
from engine import inventory
from ui import console

simlib.install(simlib.Stub("warrior", 3))
inventory.RULES["bind_shop_clicks"] = True
game = simlib.campaign("market_customer_c131_test", seed=7, minutes=0, location="parth")
pages = []
console.put("panel", lambda name, data: pages.append(data) is None if name == "shop" else False)


def row(kind):
    return next(item for seller in pages[-1]["sellers"] for item in seller["wares"] if item["kind"] == kind)


def saved(who):
    return json.loads(game.store.player_text(who))["character"]


def exercise():
    scene = game.scene
    scene.enter("parth")
    first = scene.player_of(scene.acting)
    first.character.id = "vessa"
    first.character.coins = 100_000
    second = simlib.stood_beside(scene, "second")
    second.character.coins = 250_000
    del scene.player_of
    for person in scene.present:
        for who in (first.character.id, second.character.id):
            simlib.view(person, who).met = True
        game.store.save_npc(person)
    game.store.save_player(first)
    game.store.save_player(second, second.character.id)
    scene.play("#shop")
    assert game.store.player_text("vessa") is None, "renamed primary customer must keep the established row"
    primary_text = game.store.player_text()
    unknown = second.model_copy(deep=True)
    unknown.character.id = "unregistered"
    scene.player = unknown
    revision = game.store.revision()
    for cmd in ("#shop", row("ware")["buy_command"]):
        with patch.object(game.store, "commit_operation", side_effect=AssertionError("unknown customer started a command")):
            assert scene.play(cmd) and scene.stood is False
    assert game.store.revision() == revision and scene.acting == "unregistered"
    assert game.store.player_text() == primary_text and game.store.player_text("unregistered") is None
    with game.store.character_rows("second") as present, ThreadPoolExecutor(max_workers=1) as pool:
        assert present and game.store.load_player().character.id == "second"
        assert pool.submit(game.store.load_player).result().character.id == first.character.id
    scene.player = second
    scene.play("#shop")
    assert game.store.player_text() == primary_text, "viewing the shop as the second customer replaced the primary row"
    gear = row("stock")
    before = game.store.player_text("second")
    people = {person.id: person for person in scene.present}
    assert not scene.buy_selection("second", gear["buy_command"].split(), people), "a button settled outside its command"
    assert game.store.player_text() == primary_text and game.store.player_text("second") == before
    opening_purse = second.character.coins
    original_pack = list(second.character.inventory)
    before = game.store.player_text("second")
    commit = game.store.commit_operation
    tentative = []

    def fail_after_write(op):
        result = commit(op)
        if op.kind == "command:shopbuy":
            tentative.append((game.store.player_text("player"), saved("second")["coins"]))
            raise RuntimeError("injected shop commit failure")
        return result

    with patch.object(game.store, "commit_operation", fail_after_write):
        scene.play(gear["buy_command"])
    assert tentative == [(primary_text, opening_purse - gear["price"])]
    assert scene.stood is False and scene.acting == "second" and scene.player_of("second").character.coins == opening_purse
    assert game.store.player_text() == primary_text and game.store.player_text("second") == before
    assert scene.player_of("second").character.inventory == original_pack

    scene.play("#wares")
    gear = row("stock")
    scene.play(gear["buy_command"])
    customer = saved("second")
    assert scene.stood and game.store.player_text() == primary_text
    assert customer["coins"] == opening_purse - gear["price"] and len(customer["inventory"]) == len(original_pack) + 1
    received, = set(i["uid"] for i in customer["inventory"]) - {i.uid for i in original_pack}
    sale = next(item for item in pages[-1]["sell"] if item["uid"] == received)
    scene.play(f"#shopsell {sale['buyer']} {received} {sale['qty']} {sale['total']}")
    following = saved("second")
    assert following["coins"] == customer["coins"] + sale["total"] and all(i["uid"] != received for i in following["inventory"])
    assert game.store.player_text() == primary_text

    scene = game.reopen(opening=False)
    assert scene.acting == "vessa" and game.store.player_text() == primary_text
    assert saved("second") == following
    scene.player = game.store.load_player("second")
    scene.restore(scene.player_of(scene.acting).location)
    scene.play("#shop")
    ware = row("ware")
    scene.play(ware["buy_command"])
    assert scene.stood and saved("second")["coins"] == following["coins"] - ware["price"]
    assert game.store.player_text() == primary_text
    assert sorted(p.character.id for p in game.store.characters()) == ["second", "vessa"]
    assert scene.play("#menu") is False and game.store.player_text() == primary_text
    assert saved("second")["coins"] == following["coins"] - ware["price"]
    with patch.object(scene, "opening"), patch("builtins.input", return_value="quit"):
        scene.run()
    assert game.store.player_text() == primary_text and saved("second")["coins"] == following["coins"] - ware["price"]


try:
    with redirect_stdout(StringIO()):
        exercise()
finally:
    game.close()
print("PASS two saved customers, renamed primary, rollback, gear, sale, reopened ware")
