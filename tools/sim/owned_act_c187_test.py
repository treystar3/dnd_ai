"""A ruling cannot supply the actor's property or pronounce its unrecorded transformation."""
import sys
from contextlib import closing
from unittest.mock import patch

sys.path.insert(0, ".")
import config
import simlib
from core.models import Item, KeyItem
from engine import objects, targets
from ui import console
from ui.gui.handoff import AcceptedInput


def exercise(key, custody, words, claim, *, item="copper seal", where="inside the pack", refused=True, needs=True):
    reader = simlib.Stub("warrior", 43)
    with patch.object(config, "OWNED_ACT_AUTHORITY", True, create=True), simlib.install(reader), closing(
            simlib.campaign("owned_act_c187_" + key, seed=43, location="trading_square", minutes=125)) as game:
        host = game.scene
        host.enter("trading_square")
        guest = simlib.copy_for_guest(host.player_of(host.acting), "erlen")
        game.store.save_player(guest, "erlen")
        ws = game.session.scene(game.catalog, guest, out=console.channel())
        ws.enter("trading_square")
        shown = simlib.quiet_console()
        if custody in {"packed", "equipped", "key"}:
            piece = Item(uid="trial-seal", base="signet", name=item)
            if custody == "packed":
                guest.character.inventory.append(piece)
            elif custody == "equipped":
                guest.character.equipment["ring"] = piece
            else:
                guest.character.key_items.append(KeyItem(id="trial-seal", name=item, description="Plain copper."))
            game.store.save_player(guest, "erlen")
        elif custody != "missing":
            thing = objects.make(game.store, guest.location, item, "A plain, unmarked tool.", "authored", ws.minutes)
            if custody != "ground":
                assert objects.take(game.store, thing, "erlen" if custody == "own" else host.acting, ws.minutes) == ""
        reader.plan = [dict(kind="other", summary=words)]
        reader.act_ruling = dict(sense="yes", works=claim, needs=(
            [dict(kind="thing", name=item, where=where, what="A traveler’s companion.")] if needs else []))
        if key == "blind_case":
            reader.plan = [dict(kind="move", destination="the stone well",
                                summary="I go to the stone well in the middle of the square"),
                           dict(kind="other", summary="and fill my waterskin.")]
            reader.act_ruling["needs"].append(dict(kind="feature", name="stone well", what="a public water source",
                                                   where="in the square"))
        if refused:
            assert any(t.code == "p1" for t in targets.targets_for(ws, "erlen").rows)
            reader.act_ruling["changes"] = [dict(target="p1", becomes="grateful", because="words")]
        if key == "wrong_ref":
            reader.act_ruling["uses"] = [next(t.code for t in targets.targets_for(ws, "erlen").rows if t.ref == thing.ref)]

        def state():
            return [(e.ref, e.state, e.owner, e.data.get("what")) for e in game.store.find_entities(kind="object")
                    if objects.same_thing(e.name, item)]

        before = state()
        submitted = AcceptedInput(words, key, words)
        assert game.store.input_outcomes.reserve("erlen", key, words) == "accepted"
        with patch.object(ws, "narrate", wraps=ws.narrate) as writer:
            ws.play(submitted)
        receipt = game.store.input_outcomes.get("erlen", key)
        rows = [row for op in receipt["operations"] for row in op["rows"]]
        brief = " ".join(str(call.args[0]) for call in writer.call_args_list).casefold()
        page = " ".join(str(line) for _, line in shown).casefold()
        refused_rows = [r for r in rows if r.get("kind") == "refused" and r.get("of") == "erlen"]
        assert bool(refused_rows) == refused, (key, before, state(), rows, page[-360:])
        if refused:
            assert claim.rstrip(".").casefold() not in brief + page and "grateful" not in brief, (key, brief, page)
            assert not any(r.get("kind") == "deed" or r.get("to") == "grateful" for r in rows), (key, rows)
            assert not any(r.get("kind") == "made" for r in rows), (key, rows)
            assert not any(item in mark for mark in game.store.load_place(guest.location).marks), key
        elif custody == "missing":
            assert item in brief and claim.rstrip(".").casefold() not in brief + page, (key, brief, page)
        else:
            assert claim.rstrip(".").casefold() not in brief + page and "works" in brief, (key, brief, page)
        if refused or custody != "missing":
            assert state() == before, (key, before, state())
        else:
            assert len(state()) == 1 and state()[0][1:3] == ("here", ""), (key, state())
        after = state()
        game.reopen(opening=False)
        duplicate = game.session.scene(game.catalog, game.store.load_player("erlen"))
        minute = duplicate.minutes
        assert game.store.input_outcomes.reserve("erlen", key, words) == "duplicate"
        duplicate.play(submitted)
        assert state() == after and duplicate.minutes == minute
        if key == "owned_instrument":
            # (c330) A direct transfer needs the same guest row as a submitted turn.
            with game.store.character_rows(duplicate.acting) as present:
                assert present
                with duplicate.operation("fixture", "transfer to the other character") as op:
                    thing = game.store.load_entity(thing.ref)
                    objects.drop(game.store, thing, guest.location, duplicate.minutes)
                    assert not objects.take(game.store, thing, host.acting, duplicate.minutes)
                assert op.state == "committed", op.failure
            game.reopen(opening=False)
            assert game.store.load_player().character.id == host.acting
            duplicate = game.session.scene(game.catalog, game.store.load_player("erlen"))
            duplicate.enter(guest.location)
            assert game.store.input_outcomes.reserve("erlen", "second", words) == "accepted"
            with patch("engine.act.ask", side_effect=AssertionError("the previously accepted ruling was cached")):
                duplicate.play(AcceptedInput(words, "second", words))
            latest = game.store.input_outcomes.get("erlen", "second")
            assert any(r.get("kind") == "refused" for op in latest["operations"] for r in op["rows"]), latest
            assert [(e.state, e.owner) for e in game.store.find_entities(kind="object")
                    if objects.same_thing(e.name, item)] == [("carried", host.acting)]


cases = [
    ("absent", "missing", "I emboss my copper seal.", "Your copper seal now bears a crest.", {}),
    ("loose", "ground", "I emboss my copper seal.", "Your copper seal now bears a crest.", {}),
    ("wrong_ref", "ground", "I embroider velvet using my copper seal.", "A thread binds the fabric.", {"needs": False}),
    ("other_owner", "other", "I emboss my copper seal.", "Your copper seal now bears a crest.", {}),
    ("unsupported", "own", "I emboss my copper seal.", "Your copper seal now bears a crest.", {"needs": False}),
    ("wrong_origin", "missing", "I emboss my copper seal.", "Your copper seal now bears a crest.", {"where": "under a bench"}),
    ("missing_instrument", "other", "I press the clay with my copper seal.", "You impress a crest in the clay.", {}),
    ("owned_instrument", "own", "I press the clay with my copper seal.", "Your copper seal is now brittle and cracked.", {"refused": False}),
    ("packed", "packed", "I press the clay using my copper seal.", "Your seal goes brittle.", {"refused": False}),
    ("equipped", "equipped", "I press the clay using my copper seal.", "Your seal goes brittle.", {"refused": False}),
    ("key", "key", "I press the clay using my copper seal.", "Your seal goes brittle.", {"refused": False}),
    ("two_roles", "own", "I emboss my copper seal and press the clay with my copper seal.", "The seal now bears a crest.", {}),
    ("implied_pack", "missing", "I sharpen the copper seal from my pack.", "The seal now has a point.", {
        "where": "among the tools on the bench"}),
    ("blind_case", "missing", "I go to the stone well in the middle of the square and fill my waterskin.",
     "The waterskin is filled with cool water from the well.", {"item": "waterskin", "where": "from the pack"}),
    ("ambient", "missing", "I balance a loose stone chip on the curb.", "You balance the chip.", {
        "item": "stone chip", "where": "beside the curb", "refused": False}),
]
errors = []
for key, custody, words, claim, options in cases:
    try:
        exercise(key, custody, words, claim, **options)
    except AssertionError as err:
        errors.append((key, str(err)[:480]))
    else:
        print("PASS", key, file=sys.__stdout__)
assert not errors, errors
