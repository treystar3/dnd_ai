"""A prior speaker may be present while the character examines scenery."""
from contextlib import closing
from unittest.mock import patch
import sys

sys.path.insert(0, ".")
import config
import simlib
from ui.gui.handoff import AcceptedInput


def observe(tag, place, words, *, target="", expect_person=False, surface="", checks=("perception",)):
    reader = simlib.Stub("warrior", 88)
    with simlib.install(reader), closing(simlib.campaign("perception_subject_" + tag, location=place,
                                                       minutes=120, seed=88)) as game:
        ws = game.scene
        ws.opening()
        actor = ws.acting
        keeper = next(n for n in ws.present if n.role == "innkeeper")
        ws.partner = keeper
        keeper.tier = "known"
        keeper.concern = "a missing shipment of blue glass"
        game.store.save_npc(keeper)
        reader.plan = [dict(kind="look", checks=list(checks), target=keeper.id if target else "", summary=words)]
        displayed = []
        subjects = []
        def roll(check, npc=None, **kwargs):
            subjects.append(npc.id if npc else "")
            return "strong success"
        def narrate(facts, player_text=""):
            displayed.append((facts, player_text))
        request = AcceptedInput(words, tag, words)
        assert game.store.input_outcomes.reserve(actor, tag, words) == "accepted"
        with patch.object(ws, "narrate", side_effect=narrate), patch.object(ws, "resolve", side_effect=roll):
            ws.play(request)
        assert subjects == [keeper.id if expect_person else ""], (tag, subjects, displayed)
        assert len(displayed) == 1 and displayed[0][1] == words, (tag, displayed)
        facts = displayed[0][0]
        assert ("blue glass" in facts) == expect_person, (tag, facts)
        if surface:
            assert surface in facts, (tag, facts)
        assert game.store.input_outcomes.get(actor, tag)["state"] == "complete"
        ws = game.reopen(opening=False)
        assert game.store.input_outcomes.reserve(actor, tag, words) == "duplicate"
        ws.play(request)
        assert game.store.load_player(actor).location == place


simlib.quiet_console()
config.PERCEPTION_SUBJECT_AUTHORITY = True
observe("fixture", "riverhaven_inn", "I study the lamps swinging from the eaves.", surface="lamps swinging from the eaves")
observe("misdirected", "ironvein_inn", "I examine the benches scarred by dropped tools.", target="wrong",
        surface="Benches scarred")
observe("nearby", "riverhaven_inn", "I examine the lamps swinging from the eaves beside the innkeeper.", target="wrong",
        surface="lamps swinging from the eaves")
observe("person", "riverhaven_inn", "I study the innkeeper.", target="correct", expect_person=True)
observe("hands", "riverhaven_inn", "I examine the innkeeper's hands.", target="correct", expect_person=True)
observe("two_subjects", "riverhaven_inn", "I study the innkeeper. Then I examine the lamps swinging from the eaves.",
        target="correct", expect_person=True, surface="lamps swinging from the eaves")
observe("mixed_guess", "riverhaven_inn", "I study the lamps swinging from the eaves. I leave the innkeeper alone.",
        target="wrong", surface="lamps swinging from the eaves", checks=("perception", "insight"))
print("PASS perception roll and narration agree on the public subject, private concern excluded from a scenery inspection")
