"""(c119) A Chalk Door joins the two real sides of a wall for fifteen game minutes."""
import sys
from contextlib import closing, redirect_stdout
from io import StringIO
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import simlib
from core.models import Ability, Companion
from engine import features, locks, pools
from llm.contracts import ActionIntent
from ui import console


def check(label, ok):
    if not ok:
        raise AssertionError(label)
    print("PASS", label)


def run():
    from engine import crossings
    stub = simlib.Stub("mage", 119)
    simlib.install(stub)
    simlib.quiet_console()
    with closing(simlib.campaign("chalk_door_c119", cls="mage", seed=119, location="tilted_plough")) as game:
        scene = game.scene
        who = scene.acting
        scene.enter("tilted_plough")
        state = scene.player_of(who)
        spell = Ability(id="chalk", name="Chalk Door", description="Draw a real door on a wall.",
                        effect="utility", field_use="chalk_door", context="out_of_combat", resource="mana",
                        reach="melee", tier="light", cost=0, cooldown=0)
        state.character.actives = [spell]
        state.party.append({"id": "ada", "name": "Ada", "role": "fighter", "level": 1})
        inn = game.store.load_place(state.location)
        lock = locks.make("the inn's storeroom door", "", "ordinary", inn.locks)
        inn.locks.append(lock)
        game.store.save_place(inn)
        wall, = crossings.walls(scene, who)
        state.character.companions.append(Companion(id="moth", name="Moth"))
        missing = scene.field_precheck(spell, ActionIntent(kind="ability"), "I draw a chalk door on the wall of a distant treasury.")
        check("a named fictional room cannot turn the only real wall into a substitute", bool(missing))
        reads = []
        def read(prompt, opts):
            reads.append(prompt)
            return {"actions": stub.plan}
        stub.a_ActionPlan = read
        before = scene.minutes, pools.current(state.character, "mana"), state.field.get("cd", {}).copy()
        stub.plan = [{"kind": "ability", "ability": spell.id, "item": ""}]
        scene.turn("I draw a chalk door on the wall of a distant prison.")
        check("the reader's unknown wall refuses the actual cast with no cost even when only one genuine wall is near",
              not crossings.doors(scene, who) and before == (scene.minutes, pools.current(state.character, "mana"), state.field.get("cd", {})))
        stub.plan = [{"kind": "talk", "speech": "The chalk door is lovely."}]
        scene.turn('I say, "The chalk door is lovely."')
        check("mentioning the spell in dialogue does not operate the door", not crossings.doors(scene, who))
        stub.plan = [{"kind": "ability", "ability": spell.id, "item": wall["id"]}]
        check("the freeform drawing goes through the normal turn and ability reader", scene.turn("I draw a chalk door on the wall."))
        check("the reader is offered the actual wall id behind the player's words", wall["id"] in reads[-1])
        created = scene.minutes
        door, = crossings.doors(scene, who)
        check("a normal field cast creates a real door on the inn's wall", wall["id"] == door["id"])
        other = state.model_copy(deep=True)
        other.character.id, other.character.name, other.location = "guest", "Lea", "parth"
        other.character.actives, other.party, other.character.companions = [], [], []
        game.store.save_player(other, "guest")
        guest_scene = game.session.scene(game.catalog, other)
        check("a second character at the far end sees the same door without owning its spell",
              [d["id"] for d in crossings.doors(guest_scene, "guest")] == [door["id"]])
        check("a second character can cross from outside without moving the caster",
              guest_scene.cross_chalk_door("guest", door["id"]) and other.location == state.location == "tilted_plough"
              and game.store.load_player().character.id == who)
        check("the door is a real source of magic", crossings.magic_sources(scene, who) == [door["label"]])
        check("casting leaves the caster in place", state.location == "tilted_plough")
        def opened():
            return game.store.load_place("tilted_plough").chalk_doors[wall["id"]]["open"]

        def use(words, mode="", traveler=""):
            stub.plan = [{"kind": "move", "destination": door["id"], "seek": mode, "target": traveler}]
            before = len(reads)
            ok = scene.turn(words)
            return ok and len(reads) > before and door["id"] in reads[-1] and (not traveler or (traveler + ":") in reads[-1])

        use("I shut the chalk door.", "shut")
        check("a closed chalk door can be opened without moving", not opened() and use("I open the chalk door.", "open")
              and opened() and state.location == "tilted_plough")
        check("shutting the drawn door preserves the crossing", use("I close the chalk door.", "shut") and not opened())
        check("opening and shutting the chalk door leaves the storeroom's own lock intact", lock in game.store.load_place("tilted_plough").locks)
        check("an ordinary companion order takes the crossing", use("I send Ada through the chalk door.", traveler="ada"))
        check("a second traveler can follow", use("Moth, walk through the chalk door.", traveler="moth") and
              crossings.traveler_position(state, "moth") == ("parth", ""))
        check("a companion goes outside alone", crossings.traveler_position(state, "ada") == ("parth", ""))
        check("the caster stays inside", state.location == "tilted_plough")
        with scene.operation("test", "minute fourteen"):
            scene.advance(14 - (scene.minutes - created))
            game.store.save_player(state, who)
        scene = game.reopen(opening=False)
        state = scene.player_of(who)
        check("the door and companion's far side survive a reload", scene.minutes == created + 14
              and crossings.doors(scene, who) and crossings.traveler_position(state, "ada") == ("parth", ""))
        use("Ada, come back through the chalk door.", traveler="ada")
        check("the noncaster returns through the same door at minute fourteen",
              crossings.traveler_position(state, "ada") == ("tilted_plough", ""))
        check("the companion left outside remains on the other side", crossings.traveler_position(state, "moth") == ("parth", ""))
        with scene.operation("test", "crossing"):
            scene.on_move(ActionIntent(kind="move", destination="chalk door"), "I step through the chalk door.")
        check("ordinary movement uses the same opening", state.location == "parth")
        use("Ada, go back through the chalk door.", traveler="ada")
        with scene.operation("test", "expiry"):
            scene.advance(max(0, created + 15 - scene.minutes))
            game.store.save_player(state, who)
        scene = game.reopen(opening=False)
        state = scene.player_of(who)
        check("at minute fifteen the far side no longer offers a door", scene.minutes == created + 15
              and not crossings.doors(scene, who) and state.location == "parth")
        check("expiry strands nobody on a fictional side and moves neither companion",
              crossings.traveler_position(state, "ada") == ("tilted_plough", "")
              and crossings.traveler_position(state, "moth") == ("parth", ""))
        with scene.operation("test", "stale crossing"):
            scene.cross_chalk_door(who, door["id"])
        check("an expired action cannot move its user", state.location == "parth")
        scene.enter("tidepool_caves")
        entry = features.entry_of(scene, state.location)
        walls = crossings.walls(scene, who)
        check("a recorded shared wall is usable between the cave chambers", len(walls) == 1 and "dry chamber" in walls[0]["label"])
        check("a beach connected by a walk cannot be reached through an imaginary wall",
              all("beach" not in w["label"] for w in walls))
        with scene.operation("test", "second door"):
            scene.field_chalk_door(spell, ActionIntent(kind="ability", item=walls[0]["id"]), "")
            scene.cross_chalk_door(who, walls[0]["id"])
        dry = features.spot_of(scene)
        check("the crossing reaches the exact adjacent chamber", dry.ref.endswith(":dry_chamber") and dry.ref != entry.ref)
        with scene.operation("test", "wall blocked"):
            features.change(scene, entry, "collapsed")
            scene.cross_chalk_door(who, walls[0]["id"])
        check("a collapsed endpoint cannot be entered through an existing door", state.spot == dry.ref)
        with scene.operation("test", "a ward comes down"):
            features.change(scene, entry, "cleared")
            dry = game.store.load_entity(dry.ref)
            dry.data["walls"] = {entry.ref: {"warded": True}}
            game.store.save_entity(dry)
        check("a recorded ward blocks casting and crossing on that wall", not crossings.walls(scene, who)
              and bool(scene.chalk_wall(ActionIntent(kind="ability", item=walls[0]["id"]))[1])
              and not scene.cross_chalk_door(who, walls[0]["id"]) and state.spot == dry.ref)
        with scene.operation("test", "door expires over ward"):
            scene.advance(15)
        check("the ward is still detectable after the door disappears", not crossings.doors(scene, who) and crossings.magic_sources(scene, who))
        scene.enter("trading_square")
        check("an open square offers no walls belonging to its siblings", not crossings.walls(scene, who))
        scene.enter("hrimgard_temple")
        check("a temple made from an open ring of standing stones offers no enclosing wall", not crossings.walls(scene, who))
        scene.enter("eldervale_workshop")
        check("a wooden workshop has its actual exterior wall", len(crossings.walls(scene, who)) == 1)
        check("a stale wall or a made up target cannot be cast on", scene.field_precheck(
              spell, ActionIntent(kind="ability", item=walls[0]["id"]), "the old cave wall") is not None)
        panels = []
        console.put("panel", lambda kind, data: panels.append((kind, data)) or True)

        def controls():
            with redirect_stdout(StringIO()):
                scene.command("#character")
            return next(d for k, d in reversed(panels) if k == "character").get("actions", [])

        def click(button):
            with redirect_stdout(StringIO()):
                scene.play({"pane": "character", "action": "use_ability", "choice": button["token"]})

        chalk = next(b for b in controls() if b["label"].startswith("Chalk Door"))
        scene.enter("trading_square")
        before = scene.minutes, pools.current(state.character, "mana"), state.field["cd"].copy()
        check("the Character pane offers no cast in an unsupported square", not controls())
        click(chalk)
        check("clicking a stale wall leaves time, mana and cooldown alone", not crossings.doors(scene, who)
              and before == (scene.minutes, pools.current(state.character, "mana"), state.field["cd"]))
        scene.enter("eldervale_workshop")
        click(next(b for b in controls() if b["label"].startswith("Chalk Door")))
        check("the drawn door appears in the pane after clicking its actual wall", len(crossings.doors(scene, who)) == 1)
        step = next(b for b in controls() if b["label"].startswith("Step through"))
        click(step)
        check("clicking passage in the Character pane uses the established room on the far side", state.location == "eldervale")


if __name__ == "__main__":
    run()
