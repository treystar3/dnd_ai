"""(f984) A save from the placement trial opens as an ordinary game: its note is picked up and set down like any other thing."""
import sys
from contextlib import closing

sys.path.insert(0, ".")
import simlib
from core.models import Entity
from engine import features, objects, targets

PLACE, NOTE, DRAWER, SHELF = "parth", "object:parth:folded_note", "feature:parth:sliding_drawer", "feature:parth:fixed_writing_shelf"


def trial_rows(store):
    """What the trial saved at a new game's start: a drawer, a shelf, a note pinched in the drawer, and its list of names."""
    part = dict(made_by="authored", part="", kind="overlook", origin="authored", holds="none", depth=1, links=[])
    rows = [Entity(ref=DRAWER, kind="feature", name="sliding drawer", pronoun="it", place=PLACE, state="known",
                   data=dict(part, operable=dict(position="closed", motion="slide"), incarnation=1,
                             physical_support=dict(site="", revision=0, moving_name="drawer front", frame_name="frame"))),
            Entity(ref=SHELF, kind="feature", name="fixed writing shelf", pronoun="it", place=PLACE, state="known",
                   data=dict(part, incarnation=2, physical_support=dict(site="", revision=0))),
            Entity(ref=NOTE, kind="object", name="folded note", pronoun="it", place=PLACE, state="here",
                   data=dict(made_by="authored", part="", incarnation=3,
                             physical_item=dict(revision=1, relation="pinched", support=DRAWER, support_incarnation=1))),
            Entity(ref="placement_pilot:subjects", kind="placement_pilot", name="",
                   data=dict(names={NOTE: ["folded note"], DRAWER: ["sliding drawer"], SHELF: ["fixed writing shelf"]}))]
    for row in rows:
        store.save_entity(row)


stub = simlib.Stub("warrior", 984)
with simlib.install(stub), closing(simlib.campaign("placement_save_984", location=PLACE)) as game:
    simlib.quiet_console()
    trial_rows(game.store)
    ws = game.reopen(opening=True)

    def play(words, **step):
        stub.plan = [step]
        ws.play(words)
        assert not ws.last_crash, (words, ws.last_failure)
        return ws.store.load_entity(NOTE)

    assert any("folded note" in line for line in ws.lying_here()), ws.lying_here()
    seen = {t.ref for t in targets.targets_for(ws, ws.acting).rows}
    assert {NOTE, DRAWER, SHELF} <= seen, seen
    assert any("sliding drawer" in line for line in features.lines(ws))
    note = play("I pick up the folded note.", kind="pick_up", item="folded note")
    assert (note.state, note.owner) == ("carried", ws.acting), note
    ws = game.reopen(opening=True)
    assert [e.ref for e in objects.carried(ws.store, ws.acting)] == [NOTE]
    note = play("I drop the folded note.", kind="drop", item="folded note")
    assert (note.state, note.owner, note.place) == ("here", "", PLACE), note
print("PASS a placement trial's save opens, and its note is an ordinary thing")
