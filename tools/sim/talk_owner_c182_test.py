"""(c182) A follow-up can only refer back to the conversation this shopper heard."""
import sys
from contextlib import closing

sys.path.insert(0, ".")
import simlib


simlib.install(simlib.Stub("warrior", 88))
simlib.quiet_console()
with closing(simlib.campaign("talk_owner_c182", seed=88, minutes=120, location="trading_square")) as game:
    store = game.store
    host = store.load_player()
    host.character.id = "alder"
    store.save_player(host)
    shoppers = ["alder", "birch", "cedar", "dove", "elm"]
    for name in shoppers[1:]:
        guest = host.model_copy(deep=True)
        guest.character.id = name
        store.save_player(guest, name)
    conversations = {}
    for index, name in enumerate(shoppers):
        with store.character_rows(name):
            assert store.load_talk() is None, (name, store.load_talk())
            record = {"speaker": "one_seller", "lines": [["one seller", f"I'll hold {index + 1} for you."]]}
            store.save_talk(record)
            conversations[name] = record
    store = game.reopen(opening=False).store
    for name in reversed(shoppers):
        with store.character_rows(name):
            assert store.load_talk() == conversations[name]
            state = store.load_player()
        scene = game.session.scene(game.catalog, state)
        assert scene._talk_saved["lines"] == conversations[name]["lines"]
    with store.character_rows("cedar"):
        store.clear_talk()
        assert store.load_talk() is None
    for name in ("alder", "dove", "elm"):
        with store.character_rows(name):
            assert store.load_talk() == conversations[name]
print("PASS five conversations with the same seller retain separate references across a save and clearing one conversation")
