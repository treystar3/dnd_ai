"""(f1061) A place the story names is a place the player has heard of: Parth as a new game opens, any other in any later passage."""
import sys

sys.path.insert(0, ".")
import simlib
simlib.install(simlib.Stub("mage", 5))
from scenes import road_actions, voice, world
from storage import saves
from ui import console

bad, WORDS = [], []


def check(name, ok, detail=""):
    print(("ok   " if ok else "FAIL ") + name, "" if ok else detail)
    if not ok:
        bad.append(name)


def tells(words):
    WORDS[:] = [words]


asked = voice.generate


def told(task, system, request, schema, **kw):
    if task == "narrate" and "text" in schema.model_fields and WORDS:
        return schema(text=WORDS[0])
    made = asked(task, system, request, schema, **kw)
    return made.model_copy(update={"scene": f"{made.scene} {WORDS[0]}"}) if task == "road_event" else made


for module in (voice, world, road_actions):
    module.generate = told


def new_game(words):
    """A game never played, opened with these words: the game, its scene, and the ledger lines the page showed."""
    tells(words)
    game = simlib.campaign("narrated_place_1061", cls="mage", seed=5, turn=0)
    lines = []
    console.put("ledger", lambda text, *a, **k: lines.append(str(text)))
    game.scene.opening()
    return game, game.scene, lines


game, ws, lines = new_game("You draw one hard breath. Grain stands over you, and past it the roofs of Parth lie a short walk north.")
check("a new game whose opening names Parth has Parth on the map", ws.player.heard == ["parth"], ws.player.heard)
check("...and the page says so, once", [l for l in lines if l.startswith("Heard of")] == ["Heard of: Parth (on your map)."], lines)
check("...and the save keeps it", ws.store.load_player().heard == ["parth"], ws.store.load_player().heard)
ws.command("#mapgo parth")
check("...and it can be walked to from the map", ws.player.location == "parth", ws.player.location)
game.close()

game, ws, lines = new_game("You draw one hard breath. Grain stands over you, and past it lie the roofs of a town.")
check("an opening that names no place puts none on the map", ws.player.heard == [] and not any(l.startswith("Heard of") for l in lines), (ws.player.heard, lines))

name = ws.world.places["sunspire"].name
tells(f"A carter's boy has chalked the road to {name} on the wall, with a sun over it.")
ws.narrate("The player looks at the wall.", "I look at the wall")
check("a later passage that names another place does the same", "sunspire" in ws.player.heard, ws.player.heard)

known = list(ws.player.heard)
tells("Yours is the first hall anyone has swept this year, and the frost lies on it like a glass sea.")
ws.narrate("The player looks at the hall.", "I look at the hall")
check("common words that spell a place's name are no place", ws.player.heard == known, ws.player.heard)
tells("Mice run through the South Fields, and the south fields do not mind.")
ws.player.visited, ws.player.location = ["parth"], "parth"
ws.narrate("The player looks south.", "I look south")
check("a name written without capitals is still known by them or without", "south_fields" in ws.player.heard, ws.player.heard)

for words, place in (("Past the ford the Willowmead Wetlands begin.", "willowmead_wetlands"), ("KELPMOOR, reads the board.", "kelpmoor"),
                     ("The Giant’s Ladder climbs into cloud.", "giants_ladder")):
    ws.player.heard = []
    ws.hear_names(words)
    check(f"a name is read as prose and signs write it: {words}", place in ws.player.heard, ws.player.heard)
ws.player.heard = []
ws.remember_narration("She folds her arms.", {"type": "dialogue", "before": "She folds her arms.", "speaker": "Wren", "speech": "Whitehaven, then.", "after": ""})
check("a companion's words count as anyone's do, told inside a passage", ws.player.heard == ["whitehaven"], ws.player.heard)
ws.show_exchange([("Wren", "My mother sold eels at Redstone."), ("Hob", "Mine never left Dustwell.")])
check("...or in the party's own talk", {"redstone", "dustwell"} <= set(ws.player.heard), ws.player.heard)
game.close()

game, ws, _ = new_game("You draw one hard breath.")
place = ws.world.places["kelpmoor"].name
tells(f"A milestone leans in the verge, {place} cut deep in it.")
ws.road_event(["south_fields", "parth"], "south_fields", "parth", 15, 0.5, "I walk on", [])
check("what happens on the road tells of places too", ws.player.heard == ["kelpmoor"], ws.player.heard)
ws.remember_receipt({"type": "narration", "text": "The letter is sealed at Whitehaven."})
check("...and so does a page the story shows once, a letter or a sign", "whitehaven" in ws.player.heard, ws.player.heard)
ws.remember_receipt({"type": "ledger", "text": "Sold at Redstone."})
check("...and a ledger line does not", "redstone" not in ws.player.heard, ws.player.heard)

first = ws.store.load_player()
ws.store.save_player(simlib.copy_for_guest(first, "guest"), "guest")
with ws.store.character_rows("guest"):
    other = ws.session.scene(ws.catalog, ws.store.load_player(), out=console.channel())
    other.player.heard = []
    tells("The road runs on to Harrowgate.")
    other.opening_passage("The player is here.")
check("each character hears of what their own story names", other.player.heard == ["harrowgate"] and "harrowgate" not in ws.store.load_player().heard,
      (other.player.heard, ws.store.load_player().heard))
game.close()
saves.drop("narrated_place_1061")
print("ALL PASS" if not bad else "FAILED: " + ", ".join(bad))
sys.exit(1 if bad else 0)
