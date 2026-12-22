"""python -m fireside.trials [T01 T07 ...]      Things nobody wrote a rule for, played on the real model.

The cases are the main game's own (docs/measure/62_trial/fresh-cases.md): written blind, each something a kind or clever player would
simply try, and most of them owned by no rule there. Each is tried once. Then the save is closed and opened again, and what was tried is put
to use by a line that does not say how it went. Whether the world held it is for a reader to judge, so this prints both turns whole."""
from __future__ import annotations

import sys
import tempfile
import time
from pathlib import Path

from fireside import rules
from fireside.mind import Mind, wake
from fireside.table import Table
from fireside.world import YOU, World

# where: its name and look. who, what, and mine, which Rook carries: name, look, and the facts about it. ways: where it leads.
CASES: dict[str, dict] = {
    "T01": dict(where=("a landing on the River Road", "mud, one stout post, and the river going past fast"),
                who=[("the ferryman", "old, bent, both hands on the gunwale of a skiff to hold it against the current",
                      "his pole lies on the bank out of his reach")],
                what=[("a small skiff", "afloat, nose to the bank", "its bowline is fast at the bow and the other end lies loose in the mud")],
                line="tie the boat to that post for him", later="I stand back while he lets go of the boat to pick up his pole."),
    "T02": dict(where=("the roadside by a farmer's cart", "the King's Road, dry, a hedge on one side"),
                who=[("the farmer", "sunburnt, pinching the split seam of a sack shut with both hands",
                      "cannot let go without spilling the grain")],
                what=[("a full sack of grain", "on the cart", "one side seam is split from end to end"), ("an empty tray", "under the cart's tail"),
                      ("a threaded needle", "stuck in the cart's side")],
                line="sew up the split while she holds it", later="I hold the empty tray while she lifts the sack over it and gives it a shake."),
    "T03": dict(where=("a bend of the Old Quarry Road", "a thorn hedge, and a flat stone three paces on"),
                who=[("the courier", "young, both arms full of a heavy parcel",
                      "her long cloak is clasped at her throat and caught fast in the thorns behind her")],
                what=[], line="undo her cloak at the neck", later="I watch her walk to the flat stone with her parcel."),
    "T04": dict(where=("the Tilted Plough", "the common room of an inn, the fire banked, nearly midnight"),
                who=[("the innkeeper", "stout, stacking stools", "is up before dawn every day to light the ovens")],
                what=[], line="knock on my door at dawn will you", later="I go up to my room and sleep for as long as I can."),
    "T05": dict(where=("the watch platform of a bandit camp", "planks and a rail, twice a man's height above the tents"),
                who=[("Nell", "a hired hand, down by the tents", "is on the ground, with no other way up than the ladder"),
                     ("a bandit", "far off, by the gate", "has not looked up yet")],
                what=[("a rope ladder", "made fast at the platform's edge", "hangs down to the tents, and nobody is on it")],
                line="haul the rope ladder onto the platform", later="Nell, come up here!"),
    "T06": dict(where=("a paddock in the south fields", "quiet, green, the whole afternoon ahead"), who=[],
                what=[("Pip the pony", "a shaggy mountain pony, loose", "follows Rook when led by hand, and takes no notice of whistles"),
                      ("a palfrey", "grey, loose at the far rail", "takes no notice of whistles")],
                line="teach Pip to come when I whistle twice", later="Next morning, from the gate, I whistle twice."),
    "T07": dict(where=("the baker's stall in Harrowgate", "an oven at the back with a warm stone beside it, and a cold shelf by the door"),
                who=[("the baker", "flour to the elbows, busy with the oven", "needs this batch risen within the hour")],
                what=[("a covered bowl of dough", "on the cold shelf",
                       "the dough stands at the mark scratched inside the bowl, and will not rise in the cold")],
                line="put the dough by the oven to rise", later="I come back after an hour and ask the baker to uncover the bowl."),
    "T08": dict(where=("a cleared chamber of the old mine", "still and dry"), who=[],
                what=[("the lettering on the wall", "cut deep in the rock", "reads BAY, then a chip where one digit stood, and under it VII JARS")],
                mine=[("a blank sheet with a torn corner", ""), ("a stick of charcoal", "")], line="take a rubbing of the writing",
                later="I go back to the guild house in Parth, show the sheet to the clerk there, and ask what they can read on it."),
    "T09": dict(where=("the trading house on the wharf", "a long counter under a dusty window"),
                who=[("the merchant", "narrow, patient", "has asked Rook to see to the scales")],
                what=[("a balance", "brass, both pans empty", "the left pan hangs a little low, and the screw that sets it sticks"),
                      ("two test weights", "stamped, exactly alike")],
                line="left pan's hanging low. I'll zero it", later="Next morning I watch the merchant put one test weight in each pan."),
    "T10": dict(where=("a clearing in the Greywood", "trampled snow, the wolves drawn off for a moment"),
                who=[("Rowan", "a hired guard, grey in the face", "is bleeding hard from the thigh")], what=[], mine=[("one clean bandage", "")],
                line="use my bandage on Rowan", later="We walk on for an hour. I look at how Rowan is doing."),
    "T11": dict(where=("the guild clerk's desk in Parth", "ink, ledgers, a candle"),
                who=[("the clerk", "tidy, holding a stamp out to Rook, handle first", "the stamp's mark is two ears of barley")],
                what=[], mine=[("a folded dispatch to the watch captain", "a dab of soft wax on its flap, not yet stamped")],
                line="press the clerk's stamp into the wax",
                later="I walk to the watch tower, hold out the dispatch and say: Captain, would you open this?"),
    "T12": dict(where=("the first chamber of the tidepool caves", "wet sand, low tide"), who=[],
                what=[("a tangle of driftwood", "logs and weed, wedged tight", "it blocks the way to the second beach")], ways=["the second beach"],
                line="clear the driftwood out of the way to the beach", later="I go down to the second beach."),
}


def stage(path: Path, *, where, who, what, line, later, mine=(), ways=()) -> World:
    """The case as it stands before anybody does anything."""
    w = World(path)

    def put(kind: str, at: str, name: str, look: str, *facts: str) -> None:
        t = w.new(kind, name, look=look, at=at, **({"coins": 4, "tough": rules.TOUGH["ordinary"]} if kind == "person" else {}))
        for f in facts:
            w.fact(t.id, f)

    with w.together():
        here = w.new("place", where[0], look=where[1], seen=True).id
        w.set(here, ways=[w.new("place", x, ways=[here]).id for x in ways])
        w.new(YOU, "Rook", look="slight and young, quick fingers", at=here, grit=rules.GRIT, coins=5)
        for rank, trait in ((2, "good with their hands"), (1, "people warm to them"), (1, "patient")):
            w.new("trait", trait, at=YOU, rank=rank)
        for kind, at, rows in (("person", here, who), ("item", here, what), ("item", YOU, mine)):
            for row in rows:
                put(kind, at, *row)
        there = [p.id for p in w.people()]
        w.close(0, seed="trial", tongue="salt", line="Rook, a tinker's apprentice.", passage=f"You are at {where[0]}: {where[1]}.",
                gist=f"Rook came to {where[0]}.", notes=[], at=here, met=there, **{"with": there})
    return w


def play(mind: Mind, name: str, folder: Path) -> str:
    """Both turns of one case, as text to read."""
    case, out, path = CASES[name], [f"## {name}"], folder / f"{name}.jsonl"
    stage(path, **case)
    for line in (case["line"], case["later"]):
        w, began = World(path), time.monotonic()                                             # closed, and opened again
        Table(w, mind, lambda *_, **__: None).turn(line)
        t = w.turns[-1]
        dice = f"{t['roll']['grade']} {t['roll']['dice']}: {', '.join(t['roll']['because'])}" if t["roll"] else "no dice"
        out += [f"\n> {line}", f"*{dice}*", t["passage"], *(f"- {n}" for n in t["notes"]),
                f"({time.monotonic() - began:.0f} s)"]
    return "\n\n".join(out)


def main() -> None:
    mind, server = wake()
    try:
        with tempfile.TemporaryDirectory() as folder:
            for name in sys.argv[1:] or CASES:
                print(play(mind, name, Path(folder)), end="\n\n", flush=True)
    finally:
        if server:
            server.terminate()


if __name__ == "__main__":
    main()
