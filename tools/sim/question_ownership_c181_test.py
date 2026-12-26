"""(c181) A question, including a legacy question, can be read or cleared only by its character."""
import sys
from contextlib import closing

sys.path.insert(0, ".")
import simlib
from storage.playerstable import FIRST


def question(label, **data):
    return dict(kind="clarify", question=label, data=data)


simlib.install(simlib.Stub("warrior", 3))
simlib.quiet_console()
with closing(simlib.campaign("question_ownership_c181", seed=9)) as game:
    store = game.store
    player = store.load_player()
    player.character.id = "ada"
    store.save_player(player)
    host, guests = "ada", ("ben", "coral", "di", "eli")
    for who in guests:
        other = player.model_copy(deep=True)
        other.character.id = who
        store.save_player(other, who)
    original = question("A question from the old single-character save")
    store.save_question(original)
    assert store.load_question(host) == original
    assert store.load_question(FIRST) is None
    for who in guests:
        assert store.load_question(who) is None, (who, store.load_question(who))
        store.clear_question(who)
        store.save_question(question("Only " + who), who)
    assert store.load_question(host) == original
    store = game.reopen(opening=False).store
    for who in guests:
        assert store.load_question(who) == question("Only " + who)
        store.clear_question(who)
        assert store.load_question(who) is None
    assert store.load_question(host) == original

    legacy = question("Old guest's unresolved deed", place_effect={"actor": "coral"})
    store.save_question(legacy)
    store.save_question(question("Host's new question"), host)
    assert store.load_question("coral") == legacy
    assert store.load_question("ben") is None and store.load_question(host) == question("Host's new question")
    store.save_question(question("Guest's next ordinary question"), "coral")
    store.clear_question("coral")
    assert store.load_question("coral") is None and store.load_question(host) == question("Host's new question")

print("PASS five private questions, saved character with a renamed primary slot, legacy owner and reopen")
