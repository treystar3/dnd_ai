"""A tamed companion is tied to the player who brought it into the fight (c136)."""
import random
import sys

sys.path.insert(0, ".")
import simlib

simlib.install(simlib.Stub("warrior", 3))
simlib.quiet_console()
from core.models import Companion
from engine import battlefield_builder, combat
from scenes.combat_scene import service_of
from services.fight import FightSpec

failed = []


def check(name, ok):
    print(("PASS " if ok else "FAIL ") + name)
    if not ok:
        failed.append(name)


game = simlib.campaign("keeper_gear_c136", cls="warrior", seed=136, location="south_fields")
ws = game.scene
first = ws.player.character
second, _ = simlib.make_character("warrior", random.Random(2))
second.id = "second"
first.companions = [Companion(id="grey", name="Grey", creature="wolf")]
second.companions = [Companion(id="grey", name="Grey", creature="wolf"), Companion(id="ash", name="Ash", creature="wolf")]
svc = service_of(ws, random.Random(136))
creature = ws.world.bestiary["wolf"]


def begin(characters):
    near, later, _, _ = svc.allies()
    foe = combat.fighter_from_creature(creature, 2, "normal", "enemy")
    return svc.begin(FightSpec(creature=creature, enemies=[foe], allies=near, later=later,
                               characters=characters, battlefield=battlefield_builder.duel_ground()))[0]


fight = begin([first, second])
grey = fight.get("ally_grey")
check("the actually mustered Grey keeps the first player's gear", combat.keeper_of(fight, grey) is fight.player)
copy = combat.Combat.model_validate_json(fight.model_dump_json())
svc.bind_keepers(copy)
check("reopening retains the first player's Grey", combat.keeper_of(copy, copy.get(grey.id)) is copy.player)
copy.get(grey.id).summon_owner = ""
svc.bind_keepers(copy)
check("an old unlabelled Grey claimed by two characters stays unassigned", combat.keeper_of(copy, copy.get(grey.id)) is None)
single_sheet = service_of(ws, random.Random(32))
single_sheet.bind_keepers(copy)
check("an incomplete set of player sheets cannot establish exclusive ownership", not copy.get(grey.id).summon_owner)
ash = grey.model_copy(deep=True)
ash.id, ash.summon_owner = "ally_ash", ""
copy.ally_reserves = [ash]
svc.bind_keepers(copy)
check("a unique reserve companion is recovered for its actual keeper", copy.ally_reserves[0].summon_owner == second.id)
solo = begin([first])
check("a solo fight preserves its compact save and its keeper", solo.get(grey.id).summon_owner == ""
      and combat.keeper_of(solo, solo.get(grey.id)) is solo.player)
print("FAILED" if failed else "ALL PASS", failed)
raise SystemExit(bool(failed))
