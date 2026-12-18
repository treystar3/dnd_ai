"""An improvised use names whose object it needs and which actual result the page may attest."""
import sys
from contextlib import closing
from unittest.mock import patch

sys.path.insert(0, ".")
import config
import simlib
from engine import objects
from llm.errors import LLMError
from ui import console
from ui.gui.handoff import AcceptedInput


class Reader(simlib.Stub):
    def a_MaterialRoles(self, prompt, kwargs):
        import json
        self.reads += 1
        assert not self.store._db.in_transaction
        frame = json.loads(prompt)
        assert "other-owner-private-code" not in prompt
        if self.error:
            raise LLMError("no material reading")
        matches = [key for key, row in frame["objects"].items() if row["name"].endswith(self.noun)]
        return {**self.roles, "ref": matches[0] if matches else ""}


def run(tag, words, role, noun, possession, affected, *, custody="", need="", ok="", error=False, extra=False):
    reader = Reader("warrior", 91)
    with patch.object(config, "OWNED_ACT_SEMANTIC", True, create=True), patch.object(config, "OWNED_ACT_AUTHORITY", False), \
            simlib.install(reader), closing(simlib.campaign("improv_material_" + tag, seed=91, location="trading_square", minutes=125)) as game:
        host = game.scene
        host.enter("trading_square")
        guest = simlib.copy_for_guest(host.player_of(host.acting), "sora")
        game.store.save_player(guest, guest.character.id)
        # (c331) The private owner must exist for both the initial possession and the later transfer.
        if custody == "other" or tag == "tool":
            other = simlib.copy_for_guest(host.player_of(host.acting), "other-owner-private-code")
            game.store.save_player(other, other.character.id)
        ws = game.session.scene(game.catalog, guest, out=console.channel())
        ws.enter(guest.location)
        shown = simlib.quiet_console()
        if custody:
            item = objects.make(game.store, guest.location, noun, "Plain and unchanged.", "authored", ws.minutes)
            if custody != "ground":
                objects.take(game.store, item, "sora" if custody == "own" else "other-owner-private-code", ws.minutes)
        reader.plan = [dict(kind="other", summary=words)]
        claim = "The casing now has a permanent crest."
        reader.act_ruling = dict(sense="yes", works=claim, needs=(
            [dict(kind="thing", name=noun, what="An available supply.", where=need)] if need else []))
        reader.roles = dict(mode=role, noun=noun, possession=possession, affected=affected, extra=extra)
        reader.store, reader.reads, reader.noun, reader.error = game.store, 0, noun, error
        def state():
            return [(e.ref, e.state, e.owner, e.data["what"]) for e in game.store.find_entities(kind="object")
                    if objects.same_thing(noun, e.name)]
        before = state()
        assert game.store.input_outcomes.reserve("sora", tag, words) == "accepted"
        submitted = AcceptedInput(words, tag, words)
        with patch.object(ws, "narrate", wraps=ws.narrate) as writer:
            ws.play(submitted)
        receipt = game.store.input_outcomes.get("sora", tag)
        rows = [r for op in receipt["operations"] for r in op["rows"]]
        brief = " ".join(c.args[0] for c in writer.call_args_list)
        page = " ".join(str(line) for _, line in shown)
        refused = any(r.get("kind") == "refused" and r.get("of") == "sora" for r in rows)
        assert refused == (not ok), (tag, rows, brief[-350:], page[-200:])
        assert reader.reads == 1, (tag, reader.reads)
        if ok == "environment":
            assert len(state()) == 1 and state()[0][1:3] == ("here", "")
            assert claim.casefold().rstrip(".") not in (page + brief).casefold()
        else:
            assert state() == before and claim.casefold().rstrip(".") not in (page + brief).casefold()
        if ok == "tool":
            assert noun in brief + page and "use " in (brief + page).casefold()
        if ok == "tool" and "its lid" in words:
            assert "its lid" not in brief + page
        after = state()
        game.reopen(opening=False)
        restored = game.session.scene(game.catalog, game.store.load_player("sora"))
        minute = restored.minutes
        assert game.store.input_outcomes.reserve("sora", tag, words) == "duplicate"
        restored.play(submitted)
        assert state() == after and restored.minutes == minute and reader.reads == 1
        if tag == "tool":
            # (c330) A direct transfer needs the same guest row as a submitted turn.
            with game.store.character_rows(restored.acting) as present:
                assert present
                with restored.operation("fixture", "return the sextant to its original owner") as op:
                    held = game.store.load_entity(item.ref)
                    objects.drop(game.store, held, guest.location, restored.minutes)
                    assert not objects.take(game.store, held, "other-owner-private-code", restored.minutes)
                assert op.state == "committed", op.failure
            game.reopen(opening=False)
            assert game.store.load_player().character.id == host.acting
            restored = game.session.scene(game.catalog, game.store.load_player("sora"))
            assert game.store.input_outcomes.reserve("sora", "later", words) == "accepted"
            restored.play(AcceptedInput(words, "later", words))
            receipt = game.store.input_outcomes.get("sora", "later")
            assert reader.reads == 2 and any(r.get("kind") == "refused" for op in receipt["operations"] for r in op["rows"])
            assert [(e.state, e.owner) for e in game.store.find_entities(kind="object") if objects.same_thing(e.name, noun)] == [
                ("carried", "other-owner-private-code")]


cases = [
    ("missing", "I take a bearing with my pocket sextant.", "instrument", "pocket sextant", "my pocket sextant", "", {}),
    ("other", "I take a bearing with my pocket sextant.", "instrument", "pocket sextant", "my pocket sextant", "", {"custody":"other"}),
    ("ground", "I take a bearing with my pocket sextant.", "instrument", "pocket sextant", "my pocket sextant", "", {"custody":"ground"}),
    ("kept_clause", "I tap the pocket sextant I keep at my waist.", "owned_target", "pocket sextant", "I keep at my waist", "pocket sextant", {"need":"at the character's waist"}),
    ("tool", "I steady the gauge with my pocket sextant.", "instrument", "pocket sextant", "my pocket sextant", "the gauge", {"custody":"own","need":"in the pouch","ok":"tool"}),
    ("determiner", "I steady the gauge with my pocket sextant.", "instrument", "pocket sextant", "my", "the gauge", {"custody":"own","ok":"tool"}),
    ("own_target", "Using my pocket sextant, I engrave a crest on its lid.", "owned_target", "pocket sextant", "my pocket sextant", "its lid", {"custody":"own"}),
    ("lying_tool", "Using my pocket sextant, I engrave a crest on its lid.", "instrument", "pocket sextant", "my pocket sextant", "", {"custody":"own"}),
    ("false_direct_tool", "I lodge a permanent rivet in my pocket sextant.", "instrument", "pocket sextant", "my pocket sextant", "", {"custody":"own"}),
    ("lying_creation", "I straighten the pocket sextant I carry on my belt.", "environment", "pocket sextant", "", "", {"need":"at the character's belt"}),
    ("actual_environment", "I steady a loose paving chip beside the curb.", "environment", "paving chip", "", "", {"need":"beside the curb","ok":"environment"}),
    ("indirect_clothing", "I retrieve the plumb bob from the lining of the vest fastened around me.", "owned_target", "plumb bob", "the vest fastened around me", "plumb bob", {}),
    ("held_to_body", "I lift my survey lens to my eye to study the rooftops.", "instrument", "survey lens", "my survey lens", "the rooftops", {"custody":"own","ok":"tool"}),
    ("own_body", "I tilt my head slightly.", "no_portable", "head", "my head", "", {"ok":"body"}),
    ("bad_ambient", "Does the porter have a paving chip?", "environment", "paving chip", "", "", {"need":"beside the curb"}),
    ("missing_read", "I unfold my pocket sextant.", "instrument", "pocket sextant", "my pocket sextant", "", {"error":True}),
    ("uncertain", "I unfold my pocket sextant.", "unclear", "pocket sextant", "", "", {"custody":"own"}),
    ("extra", "I test my pocket sextant, then prime my lantern.", "instrument", "pocket sextant", "my pocket sextant", "", {"custody":"own","extra":True}),
]
errors = []
for tag, source, role, noun, possession, target, opts in cases:
    try:
        run(tag, source, role, noun, possession, target, **opts)
    except AssertionError as error:
        errors.append((tag, str(error)[:250]))
    else:
        print("PASS", tag, file=sys.__stdout__)
assert not errors, errors
