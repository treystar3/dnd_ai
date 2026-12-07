"""Physical evidence belongs to the character who inspected it, with what the feature said at that time."""
import contextlib
import io
import sys

sys.path.insert(0, ".")
import simlib

stub = simlib.Stub("warrior", 7)
simlib.install(stub)
simlib.quiet_console()
import config
from engine import features


def inspect(scene, seek="the marks on the wall", raw="I look closely at the marks on the wall."):
    stub.plan = [{"kind": "search", "seek": seek}]
    try:
        scene.play(raw)
        assert scene.stood is True
    finally:
        stub.plan = None


def journal(scene, feature):
    return [line for line in scene.journal_data()["facts"] if line.lower().startswith(feature.name.lower() + ",")]


def exercise(game):
    scene = game.scene
    scene.enter("tidepool_caves")
    store = game.store
    dry = features.find(scene, "the dry chamber")
    first = scene.player_of(scene.acting)
    first.character.id = "linn"
    first.spot = dry.ref
    store.save_player(first)
    second = first.model_copy(deep=True)
    second.character.id = "corin"
    store.save_player(second, "corin")

    # (c157) The old flag keeps its existing single-character journal, without establishing a witness.
    config.INVESTIGATION_EVIDENCE = False
    inspect(scene, "scratches")
    old = store.load_entity(dry.ref)
    assert old.data.get("read") and "observations" not in old.data and journal(scene, dry), (
        dry.ref, first.spot, old.data, scene.line_plan, journal(scene, dry))
    print("ok   stock inspection keeps the original entity format", file=sys.__stdout__)
    config.INVESTIGATION_EVIDENCE = True
    scene.player = store.load_player("corin")
    assert not journal(scene, dry), "a second character inherited the primary character's old journal"
    assert features.observation(old, "corin") is None and features.observation(old, "linn") is None
    assert scene.part_sign(old, False), "the marks no longer invited an independent inspection"
    minute = scene.minutes
    expected = dry.data["clue"].replace("{low_tide}", features.low_tide_text(minute))
    inspect(scene)
    row = {"text": expected, "minute": minute}
    assert features.observation(store.load_entity(dry.ref), "corin") == row
    print("ok   a second character inspected the physical clue independently", file=sys.__stdout__)

    scene = game.reopen()
    store = game.store
    assert scene.acting == "linn" and journal(scene, dry)
    assert features.observation(store.load_entity(dry.ref), "linn") is None
    store.meta.minutes = next(n for n in range(scene.minutes + 20, scene.minutes + 1500)
                              if features.low_tide_text(n) != features.low_tide_text(minute))
    store.save_meta()
    first_time = scene.minutes
    first_text = dry.data["clue"].replace("{low_tide}", features.low_tide_text(first_time))
    config.INVESTIGATION_EVIDENCE = False
    inspect(scene)
    assert features.observation(store.load_entity(dry.ref), "linn") == {"text": first_text, "minute": first_time}
    assert journal(scene, dry)[0].endswith(first_text)
    scene.player = store.load_player("corin")
    assert journal(scene, dry)[0].endswith(expected) and first_text != expected
    config.INVESTIGATION_EVIDENCE = True
    assert not scene.part_sign(store.load_entity(dry.ref), False)
    inspect(scene)
    assert features.observation(store.load_entity(dry.ref), "corin") == row
    assert len(journal(scene, dry)) == 1 and journal(scene, dry)[0].endswith(expected)
    print("ok   observations survive reopen, flag changes and repeat inspection with the original tide and time", file=sys.__stdout__)

    scene.enter("trading_square")
    tablet = features.register(scene, "trading_square", "the weighing alcove", "ledge",
                               "A balance and a row of reference weights stand on a stone shelf.", "known", "authored", 1,
                               extra={"holds": "cache", "clue": "An old seal on the one pound weight is chipped through the crown."})
    scene.player_of("corin").spot = tablet.ref
    unrelated = "Keeping my eyes closed and facing away from the balance, I search the floor here for my dropped earring."
    assert not scene.about_spot(tablet, "my dropped earring", unrelated), "here in the sentence overrode the target the reader identified"
    assert not scene.about_spot(tablet, "wolves", "I search for wolves.")
    assert scene.about_spot(tablet, "the old seal", "I search the old seal."), "old in the seal's name matched a kobold or gold dragon"
    assert scene.about_spot(tablet, "writing", "I examine the writing.") and scene.about_spot(tablet, "the markings", "I examine the markings.")
    for seek, raw in (("my dropped earring", unrelated), ("wolves", "I look around here for wolves.")):
        purse = scene.player_of("corin").character.coins
        inspect(scene, seek, raw)
        assert features.observation(store.load_entity(tablet.ref), "corin") is None and not journal(scene, tablet)
        assert scene.player_of("corin").character.coins == purse
    print("ok   searches for a lost earring or wolves here grant no evidence or cache", file=sys.__stdout__)
    inspect(scene, "the old seal", "I search the old seal.")
    assert features.observation(store.load_entity(tablet.ref), "corin")["text"] == tablet.data["clue"]
    before = scene.player_of("corin").character.coins
    stub.plan = [{"kind": "search"}]
    scene.play("I search this spot carefully.")
    stub.plan = None
    assert scene.player_of("corin").character.coins > before and store.load_entity(tablet.ref).data.get("found")
    scene.player = store.load_player()
    config.INVESTIGATION_EVIDENCE = False
    assert not journal(scene, tablet) and features.observation(store.load_entity(tablet.ref), "linn") is None
    print("ok   a fresh clue stays private to its observer with the switch off", file=sys.__stdout__)
    scene.enter("trading_square")
    scene.player_of("linn").spot = tablet.ref
    purse = scene.player_of("linn").character.coins
    inspect(scene, "clue", "I search the weighing alcove and read its markings.")
    assert features.observation(store.load_entity(tablet.ref), "linn")["text"] == tablet.data["clue"]
    assert scene.player_of("linn").character.coins == purse
    print("ok   taking a cache leaves the evidence inspectable and the coins cannot be awarded twice", file=sys.__stdout__)


with contextlib.redirect_stdout(io.StringIO()):
    game = simlib.campaign("feature_observation_c157", seed=7, minutes=720, location="tidepool_caves")
    try:
        exercise(game)
    finally:
        game.close()
print("ALL PASS")
