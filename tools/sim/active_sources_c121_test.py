"""(c121) A sense of magic follows real effects on people, gear and the things beside them."""
from contextlib import closing
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import simlib
from core.models import Ability
from engine import inventory, items, locks
from engine.magic_sense import sources


def run():
    simlib.install(simlib.Stub("mage", 121))
    simlib.quiet_console()
    with closing(simlib.campaign("active_sources", cls="mage", seed=44, location="trading_square")) as game:
        ws = game.scene
        who = ws.acting
        person = ws.player_of(who)
        place = ws.store.load_place(person.location)
        left = locks.make("left oak chest", "", "valuable", [], keeper="enchanter")
        right = locks.make("right oak chest", "", "valuable", [left])
        assert locks.difficulty(left) > locks.difficulty(right)
        place.locks = [right, left]
        ring = items.make("shortbow", "common", 1)
        ring.name = "elm bow"
        ring.relic = {"id": "secret_of_the_moon", "name": "Secret of the Moon"}
        inventory.leave_on_ground(place, ring, ws.minutes)
        ws.store.save_place(place)
        found = sources(ws, who)
        assert "left oak chest" in found and "right oak chest" not in found
        assert any("elm bow" in label for label in found)
        assert "secret" not in str(found).lower() and "enchanter" not in str(found)
        place.locks.append({**right, "id": "namesake", "name": "left oak chest"})
        ws.store.save_place(place)
        ws.field_detect_magic(None, None, "")                     # (f1052) the one sensed is one they have been told of, and no other of its name
        assert [locks.known(l, who) for l in ws.place_state().locks] == [False, True, False]
        place = ws.store.load_place(person.location)
        place.locks.pop()
        place.locks[1]["state"] = "open"
        place.ground = []
        ws.store.save_place(place)
        assert "left oak chest" not in sources(ws, who)
        person.field["bless"] = {"until": ws.minutes + 1, "bonus": 2}
        assert "you" in sources(ws, who)
        person.field["bless"]["until"] = ws.minutes
        assert "you" not in sources(ws, who)
        haste = Ability(id="quick_step", name="Quick Step", description="You move more quickly.", effect="utility",
                        tier="light", reach="self", context="out_of_combat", field_use="haste", cooldown=0,
                        cost=5, resource="stamina")
        ws.field_apply(haste, None, "")
        assert "you" not in sources(ws, who)
        ws.field_apply(haste.model_copy(update={"resource": type(haste.resource)("mana")}), None, "")
        assert "you" in sources(ws, who)
        person.field.pop("haste")
        assert "you" not in sources(ws, who)
    print("PASS magic on an object, its removal, enchanted gear, and an expiring blessing")


if __name__ == "__main__":
    run()
