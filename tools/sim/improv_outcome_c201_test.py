"""A generic ruling can report what its writers did and what the actor personally did (c201)."""
import sys
from contextlib import closing
from unittest.mock import patch

sys.path.insert(0, ".")
import simlib
from engine import features, objects, targets
from ui.gui.handoff import AcceptedInput


def run(tag, words, *, works="", changes="", roll="", need=False, private="", unbound=False, ambiguous=False, object_name="the ivory plaque"):
    stub = simlib.Stub("warrior", 201)
    with simlib.install(stub), closing(simlib.campaign("improv_outcome_" + tag, seed=201, location="trading_square")) as game:
        ws, store = game.scene, game.store
        ws.enter("trading_square")
        actor = ws.acting
        slab = features.register(ws, ws.place.id, "the slate slab", "tunnel", "A flat slab.", "known", "authored")
        plaque = objects.make(store, ws.place.id, object_name, "A plain object.", "authored", ws.minutes)
        if ambiguous:
            objects.make(store, ws.place.id, "the brass plaque", "Unmarked brass.", "authored", ws.minutes)
        offered = targets.targets_for(ws, actor)
        code = lambda ref: next(t.code for t in offered.rows if t.ref == ref)
        moves = []
        if "mark" in changes:
            moves.append(dict(target=code(slab.ref), becomes="state", state="marked"))
        if "break" in changes:
            moves.append(dict(target=code(plaque.ref), becomes="broken"))
        for effect in ("hidden_here", "destroyed"):
            if effect in changes:
                moves.append(dict(target=code(plaque.ref), becomes=effect))
        if "move" in changes:
            moves.append(dict(target=code(plaque.ref), becomes="moved", to=code(slab.ref)))
        if "drop" in changes:
            road = next(t for t in offered.rows if t.kind == "road")
            moves.append(dict(target=road.code, becomes="access", state="closed"))
        claim_mark = "A rubbing of the ivory plaque belongs to the traveler."
        stub.plan = [dict(kind="other", summary=words, mark=claim_mark)]
        stub.act_ruling = dict(sense="cost" if roll else "yes", works=works, changes=moves, fail="time_lost",
                               stakes=dict(check="strength", hard="fair") if roll else {},
                               needs=[dict(kind="thing", name="a loose reed", what="A dry stem.")] if need else [])
        shown = simlib.quiet_console()
        before, coins = ws.minutes, store.load_player(actor).character.coins
        assert store.input_outcomes.reserve(actor, tag, words) == "accepted"
        with patch("engine.checks.roll", return_value=(roll or "success", 1)), patch.object(ws, "narrate", wraps=ws.narrate) as narrate, \
                patch.object(ws, "place_passage_request", wraps=ws.place_passage_request) as requests, \
                patch.object(ws, "on_other", wraps=ws.on_other) as handled:
            ws.play(AcceptedInput(words, tag, words))
        assert getattr(handled.call_args.args[0], "_improv_personal", False) == bool(private), (tag, "actor-local outcome")
        calls = " ".join(str(arg) for call in narrate.call_args_list for arg in call.args).lower()
        for call in requests.call_args_list:
            if calls:
                assert words not in call.args[:2], (tag, call.args[:2])
        page = " ".join(line for _, line in shown).lower()
        receipt = store.input_outcomes.get(actor, tag)
        rows = [row for op in receipt["operations"] for row in op["rows"]]
        refused = any(row.get("kind") == "refused" and row.get("of") == actor for row in rows)
        after = ws.minutes
        game.reopen(opening=False)
        store = game.store
        assert store.load_player(actor).character.coins == coins
        expected_state = "here"
        if not private and not unbound and roll != "partial":
            expected_state = next((state for change, state in (("break", "broken"), ("hidden_here", "hidden"), ("destroyed", "destroyed"))
                                   if change in changes), "here")
        saved = store.load_entity(plaque.ref)
        if expected_state == "destroyed":
            assert saved is None, (tag, saved)
        else:
            assert saved and saved.state == expected_state, (tag, saved)
            assert saved.data.get("part", "") == (slab.ref if "move" in changes and not unbound else "")
        assert ("marked" in features.now_of(store.load_entity(slab.ref), after)) == (not private and "mark" in changes)
        assert not any("rubbing" in e.name for e in store.find_entities(kind="object"))
        assert claim_mark not in store.load_place("trading_square").marks
        deeds = [r for r in (store.load_world_state() or {}).get("deeds", []) if r["kind"] == "acted"]
        combined = " ".join((calls, page, repr(deeds).lower()))
        assert not works or works.lower().rstrip(".") not in combined, (tag, calls, page, deeds)
        if unbound:
            assert refused and not deeds and before == after and "attempt: success" not in page
            assert not any("reed" in e.name for e in store.find_entities(kind="object"))
        elif private:
            assert private in calls and private in page, (tag, calls, page)
            assert not refused and not deeds
            assert not any("reed" in e.name for e in store.find_entities(kind="object"))
        elif need or "mark" in changes or "move" in changes or expected_state != "here":
            expected = "loose reed" if need else "slate slab" if "mark" in changes else object_name.removeprefix("the ")
            assert expected in calls and "take a rubbing" not in combined, (tag, combined)
        else:
            assert refused and not deeds and after == before, (tag, after - before, calls, page, deeds)


bad = []
CLAIM = "An ivory rubbing rests in your pocket."
cases = [
    ("coin", "I balance one copper on the slate slab.", dict(works="The copper rests on the slab.")),
    ("blank", "I take a rubbing of the ivory plaque.", {}),
    ("rolled", "I take a rubbing of the ivory plaque.", dict(works=CLAIM, roll="success")),
    ("half", "I take a rubbing of the ivory plaque.", dict(works=CLAIM, roll="partial")),
    ("rejected", "I take a rubbing of the ivory plaque.", dict(works=CLAIM, changes="drop")),
    ("side_effect", "I take a rubbing of the ivory plaque.", dict(works=CLAIM, changes="mark")),
    ("partial_mark", "I take a rubbing of the ivory plaque.", dict(works=CLAIM, changes="mark break", roll="partial")),
    ("only_need", "I take a rubbing of the ivory plaque.", dict(works=CLAIM, need=True)),
    ("genuine_break", "I break the ivory plaque.", dict(works=CLAIM, changes="break")),
    ("precise_name", "I break the ivory plaque.", dict(changes="break", ambiguous=True)),
    ("shared_name", "I break the plaque.", dict(changes="break", ambiguous=True, unbound=True)),
    ("move", "I move the ivory plaque to the slate slab.", dict(changes="move")),
    ("wrong_place", "I move the ivory plaque to the door.", dict(changes="move", unbound=True)),
    ("look_inside", "I crack the clay jar open to examine its contents.", dict(changes="break", object_name="the clay jar", works="There are pearls inside.")),
    ("look_beside", "I crack a seed pod open to inspect the clay jar.", dict(changes="break", object_name="the clay jar", unbound=True)),
    ("conceal", "I stash the ivory plaque out of view beneath the floorboards.", dict(changes="hidden_here")),
    ("burn_and_crush", "I set the wicker basket on fire and smash it to pieces.", dict(changes="destroyed", object_name="the wicker basket")),
    ("light_only", "I light the wax candle.", dict(changes="destroyed", object_name="the wax candle", unbound=True)),
    ("uncertain_fire", "I set the wicker basket on fire, then kick it apart if it catches.", dict(changes="destroyed", object_name="the wicker basket", unbound=True)),
    ("different_fuel", "I set the rag on fire, then tear it apart beside the wicker basket.", dict(changes="destroyed", object_name="the wicker basket", unbound=True)),
    ("music", "I whistle a tune.", dict(works=CLAIM, private="whistle")),
    ("pose", "I lean against the wall.", dict(works=CLAIM, private="lean")),
    ("senses", "I listen carefully.", dict(works="You discover a concealed stair.", private="listen")),
    ("body", "I tilt my head slightly.", dict(works=CLAIM, private="tilt")),
    ("orientation", "I squint down at the ivory plaque.", dict(works=CLAIM, private="squint down")),
    ("enumerate", "I count the grooves on the ivory plaque.", dict(works="There are seventeen grooves.", private="count")),
    ("listen_at", "I hold my ear against the slate slab.", dict(works="You can hear a hidden guard.", private="listen")),
    ("two_moments", "I exhale and bow briefly.", dict(works=CLAIM, private="exhale and bow briefly")),
    ("count", "I breathe in and count to three.", dict(works=CLAIM, private="breathe in and count to three")),
    ("quotation", 'I say, "The plaque is mine."', dict(works=CLAIM, private="speak")),
    ("quoted_transfer", 'I say, "The plaque is mine." Then I put it in my coat.', dict(works=CLAIM)),
    ("foreign_break", "I bow briefly.", dict(works=CLAIM, private="bow briefly", changes="break", need=True)),
    ("foreign_mark", "I hum a melody.", dict(works=CLAIM, private="hum", changes="mark", need=True)),
    ("wrong_patient", "I scrape the resin from my glove.", dict(changes="break", works=CLAIM, unbound=True, need=True)),
    ("landmark", "I break a twig beside the ivory plaque.", dict(changes="break", works=CLAIM, unbound=True)),
    ("tool", "I crush a nutshell with the ivory plaque.", dict(changes="break", works=CLAIM, unbound=True)),
    ("wrong_method", "I dust the ivory plaque.", dict(changes="break", works=CLAIM, unbound=True)),
    ("other_actor", "I ask Alin to shatter the ivory plaque.", dict(changes="break", works=CLAIM, unbound=True)),
    ("message", "I carry a message asking Alin to stand and break the ivory plaque.", dict(changes="break", unbound=True)),
    ("qualifier", "I break the ivory plaque only if Mara agrees.", dict(changes="break", works=CLAIM, unbound=True)),
    ("two_deeds", "I whistle a tune and take a rubbing of the ivory plaque.", dict(works=CLAIM)),
    ("condition", "I whistle if the ivory plaque is mine.", dict(works=CLAIM)),
]
for tag, words, options in cases:
    try:
        run(tag, words, **options)
    except AssertionError as err:
        bad.append(tag)
        print("FAIL", tag, str(err)[:550], file=sys.__stdout__)
    else:
        print("PASS", tag, file=sys.__stdout__)
assert not bad, bad
