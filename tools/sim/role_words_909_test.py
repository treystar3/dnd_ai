"""(f909) The player is never a third person in text for a model: no "the hunter" or "the observer" in engine strings."""
import ast
import re
import sys
from pathlib import Path

sys.path.insert(0, ".")
import simlib
from engine import combat

ROLE = re.compile(r"\b[Tt]he (hunter|observer|scout|listener|traveller|traveler|caller|viewer|watcher)(?:'s)?\b")
from game_files import game_files                                     # (f909) the game's own code, one definition for every fence
bad = []


def check(name, ok, detail=""):
    print(("ok   " if ok else "FAIL ") + name, "" if ok else detail)
    if not ok:
        bad.append(name)


# (f909) (path, fragment of the string) -> reason; each is a real person with that role, never the player.
ALLOWED = {
    ("scenes/compound_routing.py", "Identify the listener or listeners"): "the people addressed in a line, a refusal text for the reader",
    ("scenes/custody_return.py", "The listener can still say no"): "the person asked to give something back",
    ("scenes/material_declaration.py", "referring to the listener"): "the addressee of a spoken line",
    ("ui/console.py", "the hunter"): "the help text for the player, naming a real person who is a hunter",
    ("llm/preview_reader.py", "the listener handle"): "the addressee of a spoken line",
}


def allowed(key, text):
    return any(key == path and frag in text for (path, frag) in ALLOWED)


def literals(source: str):
    """Every string constant and literal f-string part that is not a docstring, with its line."""
    tree = ast.parse(source)
    docs = set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)) and node.body:
            first = node.body[0]
            if isinstance(first, ast.Expr) and isinstance(first.value, ast.Constant) and isinstance(first.value.value, str):
                docs.add(id(first.value))
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and isinstance(node.value, str) and id(node) not in docs:
            yield node.lineno, node.value


def found(source: str):
    return [(n, s) for n, s in literals(source) if ROLE.search(s)]


hits = []
for path in sorted(game_files()):
    key = path.as_posix()
    for line, text in found(Path(path).read_text(encoding="utf-8")):
        if not allowed(key, text):
            hits.append(f"{key}:{line}: {text[:70]!r}")
check("no role noun names the player in any string for a model", not hits, "\n".join(hits))

planted = 'def f(x):\n    """The hunter is a docstring."""\n    event = (f"{x} The hunter sees {x} at a distance."\n             + "")\n    return send(event)\n'
check("the scan catches an f-string held in a variable, and skips a docstring",
             [n for n, _ in found(planted)] == [3], str(found(planted)))

stub = simlib.Stub("ranger", 909)
asked = []
real_chat = stub.chat
stub.chat = lambda **k: (asked.append(k["messages"][-1]["content"]), real_chat(**k))[1]
simlib.install(stub)
simlib.quiet_console()
g = simlib.campaign("role_words_909", cls="ranger", seed=61, minutes=60, location="greywood")
w = g.scene
w.opening()
told = []
w.buffering = True
w.narrate = lambda event, *a, **k: told.append(event)
cr = w.world.bestiary["wolf"]
foes = [combat.fighter_from_creature(cr, 1, "normal", "e1", cr.name, "far")]
w.sight_quarry(w.acting, cr, foes, "Your search draws out your quarry:")
check("the sighting for wolves says no role noun and still names them and that no fight has started",
              len(told) == 1 and not ROLE.search(told[0]) and "wolf" in told[0].lower() and "engag" in told[0], str(told))
g.close()

# (f909) The scout perk's road event, as the encounter writer is asked for it.
from unittest.mock import patch
from core.models import Passive
from engine import arcs, combat as cmb, encounters, quests, roads

g2 = simlib.campaign("role_words_909_road", seed=18)
w2 = g2.scene
road = next(r for r in g2.world.roads.values() if r.from_ != r.to and roads.nearby_wilds(g2.world, r.from_, r.to)
            and g2.world.travel_minutes(r.from_, r.to) >= 180)
w2.enter(road.from_)
w2.player.character.passives.append(Passive(id="f909_scout", name="Scout Ahead", description="test", tier="light", mechanic="scout_ahead"))
g2.store.save_player(w2.player)
goblin = g2.world.bestiary["goblin"]
stub.plan = [dict(kind="move", destination=road.to)]
with patch.dict(roads.R, {"hostile": 100.0, "hostile_max": 1.0, "chance_per_leg": 1.0}), \
        patch.object(encounters, "roll", side_effect=lambda *a, **k: (goblin, [cmb.fighter_from_creature(goblin, 1, "normal", "e1")])):
    w2.turn(f"I walk to {g2.world.places[road.to].name}.")
stub.plan = None
check("the scout perk's sighting request was built and says no role noun",
      any("KIND: sight" in u for u in asked) and not any(ROLE.search(u) for u in asked if "KIND: sight" in u), str(asked)[:300])
g2.close()

# (f909) Listening at a camp from cover: the narrator event for the hearing.
g3 = simlib.campaign("role_words_909_camp", cls="ranger", seed=61, location="greywood")
w3 = g3.scene
w3.opening()
quest = quests._quest("missing", "F", "Find the smuggler's camp", w3.minutes, hall="guild_house", template="smuggling_ring")
quest["id"] = "observation"
arc = arcs.build(w3.world, w3.store, quest, "guild_house", 1, "arc", "fixture", w3.minutes, 61)
arc["story"] = w3.plain_story(arc, [dict(**n, next="") for n in arc["nodes"]], [])
quest["arc"] = arc["id"]
w3.player_of(w3.acting).quests.append(quest)
w3.store.save_player(w3.player_of(w3.acting), w3.acting)
node = next(n for n in arc["nodes"] if n["kind"] in ("lair", "boss"))
for step in arc["nodes"]:
    if step == node:
        break
    arcs.complete_node(arc, step["id"])
data = w3.arc_data()
data["arcs"].append(arc)
w3.store.save_arcs(data)
w3.enter(node["place"])
w3.arc_arrival()
heard = []
w3.narrate = lambda event, *a, **k: heard.append(event)
listen = {"kind": "scout", "method": ["darkness", "patience"], "movement": "hold", "attention": "speech"}
with patch.object(stub, "a_CampIntent", return_value=listen), patch.object(w3, "camp_roll", return_value="success"):
    w3.play("What can I hear the sentries saying? I stay where I am.")
check("the listening event was narrated and says no role noun",
      any("hearing" in e or "audible" in e or "distinguish" in e for e in heard) and not any(ROLE.search(e) for e in heard), str(heard)[:300])
g3.close()
sys.exit(1 if bad else 0)
