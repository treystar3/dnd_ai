"""(f1044) A foe killed before the fight was fled, lost or broken off is dead. Only a win wrote the bodies and counted the kills, so the
wolf cut down before the player ran left nothing on the ground, and neither the hunt nor the trouble it belonged to heard of it.
Held here, two foes, the first dead when the fight ends:
1. fled, lost and broken off: one body and one carcass where the fight was, one on the hunt, the kill told to the world, and the foe of a
   trouble struck off it; no experience, coin or find, which stay a win's;
2. a win, with both dead: as before, two of each, once, and the experience;
3. a fight that gives no rewards (a lesson): nothing;
4. fled with nobody dead: nothing;
5. a hideout's leader killed, the fight fled: not there when the player comes back, the others are.
Run: python tools/sim/dead_when_fled_1044_test.py"""
import sys
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 5)
simlib.install(stub)
simlib.quiet_console()
from engine import arcs, behaviors, combat, pools, pulse, quests
from engine.domain_events import CreatureKilled
from scenes.combat_scene import CombatScene

behaviors._break = lambda *a: False                      # the second foe stands: how the fight ends is the test's to say
PLACE = "south_fields"
bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


def fight(over: str, dead: int = 1, no_rewards: bool = False) -> dict:
    g = simlib.campaign("dead_when_fled_1044", seed=3, location=PLACE)
    ws, store = g.reopen(), g.store
    c = ws.player.character
    c.level = 12
    pools.fill_missing(c)
    hunt = quests._quest("hunt", "F", "Hunt 3 wolves", ws.minutes, place=PLACE, creature="wolf", count=3)
    world = store.load_world_state() or pulse.empty_state(ws.minutes)
    world.setdefault("spawns", []).append({"id": "sp1", "thread": "t1", "place": PLACE, "creature": "wolf", "boss": True, "level": 2, "name": "Old Grey",
                                           "need": 1, "kills": 0, "defeated": False, "from": 0, "until": ws.minutes + 99999, "tier": "town", "hp_mult": 1})
    store.save_world_state(world)
    kills = []
    ws.session.bus.subscribe(CreatureKilled, lambda e: kills.append(e.place))
    wolf = ws.world.bestiary["wolf"]
    foes = [combat.fighter_from_creature(wolf, 6, "normal", f"e{i}", name=f"wolf {i}") for i in (1, 2)]
    foes[0].spawn = "sp1"
    before = (c.level, c.xp, c.coins, len(c.inventory))
    with ws.operation("command:test", "a fight that ends so"):
        ws.player.quests = [hunt]
        store.save_player(ws.player)
        scene = CombatScene.begin(ws, wolf, foes, "Two wolves come at you.")
        f = scene.fight
        f.no_rewards = no_rewards
        for foe in f.enemies()[:dead]:
            foe.hp = 0
        f.over = ""
        f.set_over(over)
        ws.combat = scene
        scene.finish()
    place, me = store.load_place(PLACE), store.load_player()
    c = me.character
    spawn = next(s for s in store.load_world_state()["spawns"] if s["id"] == "sp1")
    got = {"bodies": len(place.bodies), "carcasses": len(place.carcasses), "hunt": me.quests[0]["progress"], "told": kills,
           "trouble over": bool(spawn["defeated"]), "took": (c.level, c.xp) > before[:2] or c.coins > before[2] or len(c.inventory) > before[3]}
    g.close()
    return got


one = {"bodies": 1, "carcasses": 1, "hunt": 1, "told": [PLACE], "trouble over": True, "took": False}
none = {"bodies": 0, "carcasses": 0, "hunt": 0, "told": [], "trouble over": False, "took": False}
for over in ("fled", "defeat", "stalemate"):
    got = fight(over)
    check(f"1. {over}: the dead one is dead, and nothing is taken", got == one, got)
got = fight("victory", dead=2)
check("2. a win: both, once, and its take", got == {**one, "bodies": 2, "carcasses": 2, "hunt": 2, "told": [PLACE] * 2, "took": True}, got)
got = fight("fled", no_rewards=True)
check("3. a fight that gives no rewards: nothing", got == none, got)
got = fight("fled", dead=0)
check("4. fled with nobody dead: nothing", got == none, got)


def back_at_the_hideout() -> tuple[list, list]:
    """The leader of a guarded hideout killed and the fight fled: the names on the ground, and those met on coming back."""
    g = simlib.campaign("dead_when_fled_1044", seed=114, location=PLACE)
    ws, store = g.reopen(), g.store
    tpl = next(iter(arcs.TEMPLATES.values()))
    quest = quests._quest("missing", "F", "Find the courier", ws.minutes, victim="a courier", template=tpl["id"])
    arc = arcs.build(ws.world, store, quest, "guild_house", 1, "chain", "test", ws.minutes, 114)
    node = arcs.current(arc)
    node.update(kind="lair", place=PLACE, status="active")
    arc["story"] = ws.plain_story(arc, [dict(**n, next="") for n in arc["nodes"]], [])
    node["camp"] = camp = ws.camp_build(arc, node, tpl)
    camp.update(leader={"creature": "bandit", "level": 1, "name": "Hearth"},
                guards=[{"creature": "bandit", "level": 1, "name": f"Warden {i}", "state": "up"} for i in range(2)])
    data = {"arcs": [arc]}
    store.save_arcs(data)
    quest["arc"] = arc["id"]
    ws.player.quests = [quest]
    store.save_player(ws.player)
    ws.camp_battle(data, arc, node, tpl)
    f = ws.combat.fight
    f.get("e0").hp = 0
    f.over = ""
    f.set_over("fled")
    ws.combat.finish()
    ground = [b["name"] for b in store.load_place(PLACE).bodies]
    ws.arc_arrival()
    f = ws.combat.fight
    met = sorted(x.name for x in f.fighters + f.reserves if x.side == "enemy")
    g.close()
    return ground, met


got = back_at_the_hideout()
check("5. a hideout's leader killed, the fight fled: dead on the ground, the wardens alone met again", got == (["Hearth"], ["Warden 0", "Warden 1"]), got)

print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
