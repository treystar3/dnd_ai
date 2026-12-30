"""(f1150) A part's clue is found once, by a search of the part itself, and a save from the investigation trial opens as an ordinary game:
its questions are read as plain ones, a private record stays unread, and a clue its trial kept by reader can be found again."""
import json
import sys
from contextlib import closing

sys.path.insert(0, ".")
import simlib
from engine import features
from scenes import markup

SECRET = "The steward sold the river gate."
ANSWER = "I walk to the trading square."
stub = simlib.Stub("warrior", 7)


def play(scene, line, **step):
    stub.plan = [step]
    scene.play(line)
    stub.plan = None
    assert scene.stood and not scene.last_crash, (line, scene.last_failure)


def journal(scene, part):
    return [line for line in scene.journal_data()["facts"] if line.lower().startswith(part.name.lower() + ",")]


def ordinary(game):
    scene, store = game.scene, game.store
    scene.enter("tidepool_caves")
    dry = features.find(scene, "the dry chamber")
    me = scene.player_of(scene.acting)
    me.spot = dry.ref
    store.save_player(me)
    guest = simlib.copy_for_guest(me, "corin")
    store.save_player(guest, "corin")
    assert "Something here could be read" in scene.part_sign(dry, False)
    play(scene, "I look closely at the scratches.", kind="search", seek="scratches")
    found = store.load_entity(dry.ref)
    assert found.data["read"] and len(journal(scene, dry)) == 1 and not scene.part_sign(found, False)
    scene.player = store.load_player("corin")
    assert not journal(scene, dry), "a second character inherited the first one's journal"
    scene.player = store.load_player()

    scene.enter("trading_square")
    alcove = features.register(scene, "trading_square", "the weighing alcove", "ledge", "A balance stands on a stone shelf.", "known",
                               "authored", 1, extra={"holds": "cache", "clue": "An old seal on the one pound weight is chipped."})
    for seek, line, about in (("wolves", "I look around here for wolves.", False), ("", "I search this spot.", True),
                              ("alcove", "I search the alcove.", True), ("writing", "I read the writing.", True)):
        assert scene.about_spot(alcove, seek, line) is about, seek
    scene.player_of(scene.acting).spot = alcove.ref
    purse = scene.player.character.coins
    play(scene, "I search this spot.", kind="search")
    assert store.load_entity(alcove.ref).data["read"] and scene.player.character.coins == purse
    play(scene, "I search this spot.", kind="search")
    assert store.load_entity(alcove.ref).data["found"] and scene.player.character.coins > purse


def trial_save(game):
    scene, store = game.scene, game.store
    scene.enter("tilted_plough")
    who, keeper = scene.acting, next(n for n in scene.present if n.role == "innkeeper")
    here = scene.player_of(who).location
    nail = features.register(scene, here, "the enamel nail", "marks", "A nail sits in the rail.", "known", "authored",
                             extra={"holds": "clue", "clue": "Its head is stamped with a crown.", "interview_contact": keeper.id})
    book = features.register(scene, here, "the dispatch book", "ledge", "A bound book sits on the stand.", "known", "authored",
                             extra={"holds": "none", "confidence_source": nail.ref, "private_account": SECRET, "account_by": keeper.id,
                                    "readings": {who: {"text": SECRET, "contact": keeper.id, "by": "the innkeeper", "name": "the dispatch book",
                                                       "place": here, "minute": scene.minutes}}})
    nail.data["confidence"] = {"record_ref": book.ref, "motive": "care", "requires": "evidence", "risk": "exposure"}
    nail.data["observations"] = {who: {"text": nail.data["clue"], "minute": scene.minutes,
                                       "record_access": {"contact": keeper.id, "record_ref": book.ref, "minute": scene.minutes}}}
    with store.transaction():
        store.save_entity(nail)
        store._put("talk", json.dumps({"speaker": keeper.id, "stance": "", "lines": [["Stranger", "Good evening."]], "last_spoken": keeper.id,
                                       "conversation_origin": [who, here, keeper.id]}))
        store._db.execute("CREATE INDEX IF NOT EXISTS feature_interview_contact ON entities (json_extract(json, '$.data.interview_contact')) "
                          "WHERE kind = 'feature' AND json_extract(json, '$.data.interview_contact') IS NOT NULL")
    for asked in (dict(text="", material_actor=who), dict(text="I read it", inspection_actor=who),
                  dict(text="I tell them", witness_actor=who, witness_words="I tell them")):
        with store.transaction():
            store.save_question(dict(kind="clarify", question="Which?", speaker="", turn=store.meta.turn,
                                     data=dict(question="Which?", **asked)), who)
        scene = game.reopen(opening=True)
        store = game.store
        seen = []
        stub.a_ActionPlan = lambda u, k: seen.append(u) or {"actions": [{"kind": "look"}]}
        scene.play("The second one.")
        del stub.a_ActionPlan
        assert scene.stood and not scene.last_crash and store.load_question(who) is None, (asked, scene.last_failure)
        assert any("Which?" in u for u in seen), (asked, seen)

    shown.clear()
    scene.player_of(who).spot = book.ref
    play(scene, "I read the dispatch book.", kind="search", seek=book.ref)
    scene.player_of(who).spot = nail.ref
    play(scene, "I examine the enamel nail.", kind="search", seek="nail")
    assert SECRET not in str(shown) and SECRET not in str(scene.journal_data()), "a private record was read out"
    assert store.load_entity(nail.ref).data["read"] and len(journal(scene, nail)) == 1
    chest = features.register(scene, here, "the salt chest", "ledge", "A chest stands open.", "known", "authored",
                              extra={"holds": "cache", "clue": "Its hinge is new brass.", "found": True, "observations": {who: {}}})
    scene.player_of(who).spot = chest.ref
    purse = scene.player.character.coins
    play(scene, "I search this spot.", kind="search")
    chest = store.load_entity(chest.ref)
    assert chest.data["read"] and not scene.part_sign(chest, False) and scene.player.character.coins == purse


for line, held in (("I open the chest if the clerk nods.", True), ("Once she leaves, I lift the lid.", True),
                   ("I look to see if the lid is loose.", False), ("I tell her, 'Come when you can.'", False), ("I lift the lid.", False)):
    assert markup.conditional(line) is held, line

with simlib.install(stub):
    shown = simlib.quiet_console()
    for name, case, place in (("ordinary", ordinary, "tidepool_caves"), ("trial_save", trial_save, "tilted_plough")):
        with closing(simlib.campaign("investigation_save_1150_" + name, seed=7, minutes=720, location=place)) as game:
            case(game)
        print("ok  ", name, file=sys.__stdout__)
