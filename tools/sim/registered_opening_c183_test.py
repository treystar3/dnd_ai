"""Open a registered passage, then inspect it through a second character and a transport retry."""
import sys
from contextlib import closing
from unittest.mock import patch

sys.path.insert(0, ".")
import config
import simlib
from engine import act, features, targets
from ui import console
from ui.gui.handoff import AcceptedInput


class Reader(simlib.Stub):
    def a_OpeningIntent(self, request, kwargs):
        assert not self.store._db.in_transaction
        if self.unavailable:
            from llm.errors import LLMError
            raise LLMError("no registered opening read")
        return self.reading


def run(key, words, verb, subject, result, *, success=False, jam=False, near=True, wrong=False, proposed=False,
        unavailable=False, roll=None, actor_claim="I", no_ref=False, need=""):
    reader = Reader("warrior", 43)
    with patch.object(config, "REGISTERED_OPENING", True, create=True), simlib.install(reader), closing(
            simlib.campaign("registered_opening_c183_" + key, seed=43, location="trading_square", minutes=125)) as game:
        host = game.scene
        host.enter("trading_square")
        shown = simlib.quiet_console()
        place = host.player_of(host.acting).location
        features.register(host, place, "the upper landing", "overlook", "A level floor.", "known", "authored")
        hatch = features.register(host, place, "the loading hatch", "tunnel", "The loading hatch is shut in its tracks.", "known", "authored",
                                  extra={"operable": {"position": "closed", "motion": "slide"}, "holds": "none"})
        grate = features.register(host, place, "the iron grille", "tunnel", "Metal slats.", "known", "authored",
                                  extra={"operable": {"position": "closed", "motion": "lift"}, "holds": "none"})
        guest = host.player_of(host.acting).model_copy(deep=True)
        guest.character.id = "erlen"
        guest.spot = hatch.ref if near else features.ref_of(place, "upper_landing")
        game.store.save_player(guest, guest.character.id)
        ws = game.session.scene(game.catalog, guest, out=console.channel())
        if jam:
            features.change(ws, hatch, "blocked")
        reader.store = game.store
        reader.unavailable = unavailable
        source = grate if wrong else hatch
        reader.plan = [dict(kind="other", summary="open " + source.name)]
        reader.reading = dict(mode="open_now", source=words, ref=source.ref, actor_words=actor_claim, verb_words=verb,
                              subject_words=subject, result_words=result)
        if no_ref:
            del reader.reading["ref"]
        reader.act_ruling = dict(sense="yes", works="The hatch slides clear.", fail="time_lost")
        if roll:
            reader.act_ruling.update(sense="cost", stakes=dict(check="strength", hard="fair"))
        if proposed:
            code = next(t.code for t in targets.targets_for(ws, "erlen").rows if t.ref == source.ref)
            reader.act_ruling["changes"] = [dict(n=1, target=code, becomes="state", state="opened", because="force")]
        if need:
            code = next(t.code for t in targets.targets_for(ws, "erlen").rows if t.ref == source.ref)
            reader.act_ruling.update(uses=[code], needs=[dict(kind=need, name="the running track", what="a guide",
                                                              where="part of " + code)])

        def states():
            return tuple(game.store.load_entity(r).data["operable"]["position"] for r in (hatch.ref, grate.ref))

        assert game.store.input_outcomes.reserve("erlen", key, words) == "accepted"
        submission = AcceptedInput(words, key, words)
        with patch.object(ws, "narrate", wraps=ws.narrate) as writer, \
                patch.object(ws, "advance", wraps=ws.advance) as advance, \
                patch("engine.checks.roll", return_value=(roll or "success", 1)) as die:
            ws.play(submission)
        if key == "failed_roll":
            costs = [call.args[0] for call in advance.call_args_list]
            assert costs.count(act.A["fails"]["time_lost"]["minutes"]) == 1, costs
        if jam and roll:
            assert not die.called, "an obstruction consumed a physical roll"
        brief = " ".join(str(call.args[0]) for call in writer.call_args_list)
        seen = " ".join(str(line) for _, line in shown)
        expected = ("open" if success else "closed", "closed")
        assert states() == expected, (key, states(), seen[-360:], brief[-450:])
        assert game.store.load_player("erlen").spot == guest.spot
        assert "The hatch slides clear" not in brief + seen, (key, "ungrounded ruling prose reached output", brief, seen)
        if success:
            assert "loading hatch is opened now" in (seen + brief).casefold(), (key, seen, brief)
        game.reopen(opening=False)
        assert states() == expected and features.open_now(game.store.load_entity(hatch.ref), game.scene.minutes)[0] == success
        assert features.open_now(game.store.load_entity(grate.ref), game.scene.minutes)[0] is False
        with patch.object(config, "REGISTERED_OPENING", False):
            inactive = game.reopen(opening=False)
            assert features.open_now(game.store.load_entity(grate.ref), inactive.minutes)[0] is False, "disabled pilot opened a closed grille"
            assert features.open_now(game.store.load_entity(hatch.ref), inactive.minutes)[0] == success
        assert bool(features.now_of(game.store.load_entity(hatch.ref), game.scene.minutes).get("blocked")) == jam
        minute = game.scene.minutes
        ws = game.session.scene(game.catalog, game.store.load_player("erlen"))
        assert game.store.input_outcomes.reserve("erlen", key, words) == "duplicate"
        ws.play(submission)
        assert game.scene.minutes == minute and states() == expected
        if success:
            rows = [row for op in (game.store.input_outcomes.get("erlen", key) or {})["operations"]
                    for row in op["rows"] if row.get("to") == "opened"]
            assert len(rows) == 1 and rows[0]["ref"] == hatch.ref and rows[0]["actor"] == "erlen", rows
            host = game.scene
            host.enter(place)
            reader.plan = [dict(kind="move", destination=hatch.ref)]
            with patch.object(host, "narrate", wraps=host.narrate) as arrival:
                host.play("I walk to the loading hatch.")
            view = " ".join(str(call.args[0]) for call in arrival.call_args_list).lower()
            assert "loading hatch is opened now" in view and "shut in its tracks" not in view, view
            assert game.store.load_player(host.acting).spot == hatch.ref
            reader.plan = [dict(kind="look", item=hatch.name)]
            host.play("I examine the loading hatch.")
            game.reopen(opening=False)
            assert states() == expected


cases = [
    ("slide", "I slide it open.", "slide", "it", "open", dict(success=True)),
    ("direct", "I open the loading hatch.", "open", "the loading hatch", "", dict(success=True, proposed=True)),
    ("inspect", "I sketch the loading hatch.", "sketch", "the loading hatch", "", dict(proposed=True)),
    ("future", "I slide it open if the watch arrives.", "slide", "it", "open", dict(proposed=True)),
    ("blocked", "I slide it open.", "slide", "it", "open", dict(jam=True, proposed=True, roll="success")),
    ("distant", "I open the loading hatch.", "open", "the loading hatch", "", dict(near=False, proposed=True)),
    ("wrong", "I open the loading hatch.", "open", "the loading hatch", "", dict(wrong=True, proposed=True)),
    ("unavailable", "I slide it open.", "slide", "it", "open", dict(unavailable=True)),
    ("failed_roll", "I slide it open.", "slide", "it", "open", dict(roll="failure")),
    ("hold_ground", "I'll slide the loading hatch wide, but I stay where I am.", "slide", "the loading hatch", "wide",
     dict(success=True, actor_claim="erlen")),
    ("no_crossing", "I slide it open without stepping through.", "slide", "it", "open", dict(success=True)),
    ("told_me", "The porter told me to slide it open and stay here.", "slide", "it", "open", dict(proposed=True)),
    ("quotation", "I read aloud: 'slide it open', but I stay here.", "slide", "it", "open", dict(proposed=True)),
    ("conditional_stay", "I slide it open if the porter nods and I remain here.", "slide", "it", "open", dict(proposed=True)),
    ("different_side", "I slide it open and stand on the far side.", "slide", "it", "open", dict(proposed=True)),
    ("named_no_id", "I slide the loading hatch wide.", "slide", "the loading hatch", "wide",
     dict(success=True, no_ref=True, need="way", roll="success")),
    ("pointed_no_id", "I slide it open.", "slide", "it", "open", dict(success=True, no_ref=True)),
    ("unmet_thing", "I slide it open.", "slide", "it", "open", dict(no_ref=True, need="thing")),
]
errors = []
for key, line, verb, noun, result, options in cases:
    try:
        run(key, line, verb, noun, result, **options)
    except AssertionError as err:
        errors.append((key, str(err)[:620]))
    else:
        print("PASS", key, file=sys.__stdout__)
assert not errors, errors
