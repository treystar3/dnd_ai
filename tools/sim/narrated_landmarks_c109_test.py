"""(c109) Narration may name a lasting landmark even when the same word serves as a verb elsewhere."""
import sys

sys.path.insert(0, ".")
import simlib
from engine import features

simlib.install(simlib.Stub("ranger", 42))
simlib.quiet_console()
bad = []


def check(label, actual, expected):
    print(("ok   " if actual == expected else "FAIL ") + label, actual)
    if actual != expected:
        bad.append(label)


def passage(case, text, expected):
    game = simlib.campaign("landmarks_c109_" + case, location="greywood", seed=42)
    try:
        scene = game.scene
        scene.arrive_parts("greywood", False)
        made = scene.adopt_from_passage(text)
        check(case, [e.name for e in made], expected)
        store = game.reopen(opening=False).store
        saved = sorted(e.name for e in features.here(store, "greywood") if e.data["origin"] == "narrated")
        check(case + " after a reload", saved, sorted(expected))
    finally:
        game.close()


passage("weather", "A heavy silence falls on the watch. The Greywood falls deeper into evening.", [])
passage("animals", "The red deer spring away. A dozen spearmen stand watch.", [])
passage("movement", "The smaller deer spring sideways. The yard hands stand motionless.", [])
passage("tool", "You set a brass spring scale beside them.", [])
passage("landmark", "A heavy silence falls around the flint ravine.", ["the flint ravine"])
passage("named", "The Heron Falls thunder in the distance.", ["the heron falls"])
passage("proper", "Spray hangs over Shalebrook Falls.", ["the shalebrook falls"])
passage("described", "You wade beneath the silver falls.", ["the silver falls"])
passage("subject", "A mineral spring feeds the twisted thicket.", ["the mineral spring", "the twisted thicket"])
passage("timing", "You pass the granite ridge when the weather clears.", ["the granite ridge"])

game = simlib.campaign("landmarks_c109_legacy", location="greywood", seed=42)
try:
    scene = game.scene
    scene.arrive_parts("greywood", False)
    old = features.adopt(scene, "greywood", "the greywood falls", "spring", "narrated")
    scene = game.reopen(opening=False)
    check("a known location in an older save still resolves by its original id",
          features.resolve(scene, old.ref, "greywood")[0].name, old.name)
    check("reading the old figure of speech creates nothing new",
          scene.adopt_from_passage("The Greywood falls deeper into evening."), [])
finally:
    game.close()

sys.exit(1 if bad else 0)
