"""(c181) An act's ruling and source govern lasting consequences, including improvised scenery."""
import sys
from contextlib import closing
from unittest.mock import patch

sys.path.insert(0, ".")
import simlib
import config
from engine import act, features, objects, pulse, targets
from ui.gui.handoff import AcceptedInput


def check_case(name, text, summary, works, expected="", proposal=None, *, roll="success", answer=None, stale=False, preview=True,
               overlap=False, travel=False):
    reader = simlib.Stub("warrior", 43)
    reader.plan = [dict(kind="other", summary=summary)]
    if travel:
        reader.plan.append(dict(kind="move", destination="watch_tower", summary="walk to the watch tower"))
    reader.act_ruling = dict(sense="cost", stakes={"check": "strength", "hard": "fair"}, works=works, fail="time_lost")
    with patch.object(config, "IMPROVISED_EFFECT_CHOICES", preview), simlib.install(reader), closing(simlib.campaign("improvised_effect_c181_" + name, seed=43, minutes=600,
                                                       location="trading_square")) as g:
        shown = simlib.quiet_console()
        ws = g.scene
        ws.enter("trading_square")
        state = {**pulse.empty_state(ws.minutes), **(ws.store.load_world_state() or {})}
        ws.store.save_world_state(state)
        place = ws.player_of(ws.acting).location
        gate = features.register(ws, place, "the gate", "tunnel", "The stone entry into the yard.", "known", "authored")
        bell = objects.make(ws.store, place, "the bell", "The bronze alarm bell.", minute=ws.minutes)
        book = objects.make(ws.store, place, "my notebook", "A small journal.", minute=ws.minutes)
        refs = {"gate": gate.ref, "bell": bell.ref, "notebook": book.ref}
        if proposal:
            kind, target, subject = proposal
            ref = refs[target]
            code = next(t.code for t in targets.targets_for(ws, ws.acting).rows if t.ref == ref)
            reader.act_ruling["place_effect"] = dict(effect=kind, target=code, subject=subject, source=text, eligibility="unconditional")
            if overlap:
                reader.act_ruling["changes"] = [{"n": 1, "target": code, "becomes": "state", "state": "blocked", "because": "force"}]
                if overlap == "needed":
                    reader.act_ruling["place_effect"]["target"] = "needed"
                    reader.act_ruling["needs"] = [{"kind": "way", "name": subject}]
        prior_marks = list(ws.store.load_place(place).marks)
        prior_time = ws.minutes
        with patch.object(ws, "narrate", wraps=ws.narrate) as narrate, patch("engine.checks.roll", return_value=(roll, 1)):
            ws.play(text)
        facts = " ".join(str(call.args[0]) for call in narrate.call_args_list)
        unresolved = any(line == act.A["unsettled"] for _, line in shown)
        assert unresolved == (name in {"negated", "ordinary_forgery"}), (name, unresolved, shown)
        assert ws.ran == (["other", "move"] if travel else ["other"]) and ws.stood and (facts or proposal or unresolved), (name, ws.ran, facts)
        if proposal and roll == "success":
            assert works not in facts and not any(works in line for _, line in shown), (name, "unconfirmed ruling was published")
        ws = g.reopen(opening=False)
        assert features.open_now(ws.store.load_entity(gate.ref), ws.minutes)[0], (name, "unconfirmed closure")
        assert not any("signal was raised" in n["text"] for n in ws.store.load_world_state()["news"]), (name, "unconfirmed news")
        assert "the way through here is barred" not in facts and "word of it will go round" not in facts, (name, facts)
        assert "the player barred the way through" not in facts and "word of it was bound to go round" not in facts, (name, facts)
        ask = ws.store.load_question(ws.acting)
        if travel:
            assert not ask and ws.player_of(ws.acting).location == "watch_tower", (name, "interrupted unrelated deed")
        if not preview and not proposal:
            assert "attempt to count" in facts and works not in facts, (name, "unverified count or missing action", facts)
        if not preview:
            assert not ask, (name, "preview copy on ordinary route")
        if expected or answer:
            assert ask and (gate.name if proposal[1] == "gate" else bell.name) in ask["question"], (name, ask)
            if stale == "faded":
                ws.advance(objects.O["fade_days"] * 1440)
            elif stale:
                ws.enter("watch_tower")
            with patch.object(ws, "narrate", wraps=ws.narrate) as confirmed:
                ws.play(answer or "y")
            facts = " ".join(str(call.args[0]) for call in confirmed.call_args_list)
            assert not ws.store.load_question(ws.acting), (name, "choice not consumed")
            ws = g.reopen(opening=False)
        state = ws.store.load_world_state()
        closures = [e for e in state.get("effects", []) if e.get("kind") == "closed" and e.get("cause") == "improvised"]
        signals = [e for e in state.get("news", []) if "signal was raised" in e.get("text", "")]
        marks = [m for m in ws.store.load_place(place).marks if m not in prior_marks]
        closed = not features.open_now(ws.store.load_entity(gate.ref), ws.minutes)[0]
        assert not closures and not pulse.closed_reason(ws.store, place, ws.minutes), (name, "place-wide closure", closures)
        assert closed == (expected == "block") and bool(signals) == (expected == "signal"), (name, closures, signals, marks)
        assert ("the gate is blocked now" in facts.lower()) == closed and ("word of it will go round" in facts) == bool(signals), (name, facts)
        assert not marks, (name, "unscoped mark", marks)
        assert (ws.minutes == prior_time) if unresolved else (ws.minutes > prior_time), (name, ws.minutes)
        if expected:
            record = next((row for op in ws.store.load_operations()["ops"] for row in op["rows"] if row.get("place_effect") == expected), None)
            assert record, (name, "missing effect receipt")
            assert (record["ref"], record["actor"], record["source"]) == (refs[proposal[1]], ws.acting, text)


def shared_choices():
    reader = simlib.Stub("warrior", 47)
    with patch.object(config, "IMPROVISED_EFFECT_CHOICES", True), simlib.install(reader), closing(
            simlib.campaign("improvised_effect_c181_shared", seed=47, minutes=600, location="trading_square")) as game:
        simlib.quiet_console()
        host = game.scene
        host.enter("trading_square")
        guest_state = host.player_of(host.acting).model_copy(deep=True)
        guest_state.character.id = "copper"
        game.store.save_player(guest_state, "copper")
        guest = game.session.scene(game.catalog, guest_state)
        bell = objects.make(game.store, "trading_square", "the bell", made_by="authored", minute=host.minutes)
        gate = features.register(host, "trading_square", "the gate", "tunnel", "A narrow way in.", "known", "authored")
        game.store.save_world_state({**pulse.empty_state(host.minutes), **(game.store.load_world_state() or {})})
        for scene, text, effect, subject in ((host, "I brace the gate shut.", "block", gate), (guest, "I strike the bell.", "signal", bell)):
            assert not game.store.load_question(scene.acting)
            code = next(t.code for t in targets.targets_for(scene, scene.acting).rows if t.ref == subject.ref)
            reader.plan = [dict(kind="other", summary=text)]
            reader.act_ruling = dict(sense="cost", stakes={"check": "strength", "hard": "fair"}, works="It works.",
                                     place_effect=dict(effect=effect, target=code, subject=subject.name, source=text, eligibility="unconditional"))
            with patch("engine.checks.roll", return_value=("success", 1)):
                scene.play(text)
            assert game.store.load_question(scene.acting)["data"]["place_effect"]["ref"] == subject.ref
        host = game.reopen(opening=False)
        guest = game.session.scene(game.catalog, game.store.load_player("copper"))
        assert game.store.input_outcomes.reserve("copper", "selection-1", "yes") == "accepted"
        choice = AcceptedInput("yes", "selection-1", "yes")
        guest.play(choice)
        assert not game.store.load_question("copper") and gate.name in game.store.load_question(host.acting)["question"]
        host.play("n")
        host = game.reopen(opening=False)
        guest = game.session.scene(game.catalog, game.store.load_player("copper"))
        guest.play(choice)
        assert features.open_now(game.store.load_entity(gate.ref), host.minutes)[0]
        assert sum("signal was raised" in n["text"] for n in game.store.load_world_state()["news"]) == 1
        effects = [r for op in game.store.load_operations()["ops"] for r in op["rows"] if r.get("place_effect")]
        assert [(r["ref"], r["actor"]) for r in effects] == [(bell.ref, "copper")]
        print("PASS two actors choose independently, reopen and retry")


def run():
    cases = [
        ("listen", "I put my ear against the courtyard gate.", "listen at the courtyard gate",
         "You can hear the horses on the other side."),
        ("inspect", "I count the dents in the bell.", "count the dents in the bell",
         "You count seven dents."),
        ("negated", "I test the catch without barring the hatch.", "test the catch without barring the hatch",
         "The catch moves freely."),
        ("different", "I inspect the hinges of the gate.", "bar the gate",
         "The hinges are sound."),
        ("barricade", "I bar the gate with the cart.", "bar the gate with the cart",
         "The cart bars the way.", "block", ("block", "gate", "the gate")),
        ("creative", "I lean my weight into the gate, jamming it shut.", "jam the gate shut with my body",
         "The gate jams shut.", "block", ("block", "gate", "the gate")),
        ("alarm", "I ring the bell.", "ring the bell", "The alarm rings out.", "signal", ("signal", "bell", "the bell")),
        ("wrong_object", "I close my notebook beside the gate.", "close the notebook", "Your notebook shuts.",
         "", ("block", "notebook", "my notebook")),
        ("beside", "I close my notebook beside the gate.", "close the notebook", "Your notebook shuts.",
         "", ("block", "gate", "the gate")),
        ("guard", "I bar the gate only when the lantern burns blue.", "bar the gate when the lantern burns blue",
         "You examine the lantern.", "", ("block", "gate", "the gate")),
        ("rope", "I move the bell rope without ringing it.", "move the bell rope without ringing it",
         "The rope shifts silently.", "", ("signal", "bell", "the bell")),
    ]
    failures = []
    for args in cases:
        try:
            check_case(*args)
            print("PASS", args[0])
        except AssertionError as e:
            failures.append((args[0], str(e)))
            print("FAIL", args[0], e)
    check_case("failed", "I bar the gate with the cart.", "bar the gate with the cart",
               "The cart bars the way.", proposal=("block", "gate", "the gate"), roll="failure")
    check_case("copy", "I copy a date from the gate.", "copy a date", "Your paper now holds the date.",
               proposal=("block", "gate", "the gate"), answer="n")
    check_case("porter", "I ask the porter to bar the gate tomorrow.", "ask the porter a question", "He nods.",
               proposal=("block", "gate", "the gate"), answer="n")
    check_case("stale", "I ring the bell.", "ring the bell", "The bell sounds.",
               proposal=("signal", "bell", "the bell"), answer="yes", stale=True)
    check_case("faded", "I ring the bell.", "ring the bell", "The bell sounds.",
               proposal=("signal", "bell", "the bell"), answer="yes", stale="faded")
    check_case("ordinary_forgery", "I copy the date on the gate.", "copy the date on the gate", "The gate is barred.",
               proposal=("block", "gate", "the gate"), preview=False)
    check_case("overlap", "I copy the date on the gate.", "copy the date on the gate", "The gate is barred.",
               proposal=("block", "gate", "the gate"), overlap=True, answer="n")
    check_case("alias", "I copy the date on the gate.", "copy the date on the gate", "The gate is barred.",
               proposal=("block", "gate", "the gate"), overlap="needed", answer="n")
    check_case("ordinary_action", "I count the rivets in the gate.", "count the rivets", "Seven rivets hold the plate.",
               preview=False)
    check_case("later_deed", "I touch the gate, then walk to the watch tower.", "touch the gate",
               "The gate is barred.", proposal=("block", "gate", "the gate"), travel=True)
    shared_choices()
    if failures:
        raise AssertionError([name for name, _ in failures])


if __name__ == "__main__":
    run()
