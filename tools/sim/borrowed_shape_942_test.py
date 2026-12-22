"""(f942) A situation's borrowed moment shape carries no effects on the character: what a situation does to people comes from its own
parts, never from a template made for someone walking in on a quarrel. The plain arrival moment keeps its effect."""
import copy, random, shutil, sys
sys.path.insert(0, ".")
import simlib
simlib.install(simlib.Stub("warrior", 1))
from engine import matters, moments, pools, pulse, threads
from npc.traits import load_traits
from scenes.world import WorldScene
from storage.campaign import CampaignStore, PlayerState
from ui import console
from world.loader import load_world
bad = []
def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x)
    if not ok: bad.append(n)

world = load_world()
shutil.rmtree("saves/borrowed_shape_942", ignore_errors=True)
store = CampaignStore.open_or_create("borrowed_shape_942"); store.meta.seed = 7; store.save_meta()
char, _ = simlib.make_character("warrior", random.Random(2))
store.save_player(PlayerState(character=char, location="parth"))
console.put("narrate", lambda text: None)
console.put("note", lambda text: None)
console.put("ledger", lambda text: None)
ws = WorldScene(store, world, load_traits(), store.load_player()); ws.player.mentor["never"] = True
ws.enter("parth")
state = pulse.empty_state(ws.minutes); store.save_world_state(state)

def situation(scene, n):
    return {"id": f"t{n}", "title": f"A Row Over Wells {n}", "stage": 0, "stages": [{"description": "Two neighbours shout over a well."}],
            "streets": [{"scene": scene, "doings": {"all": "", "roles": {}}}], "clues": [], "door": "scene", "moment": "pending", "touched": False}

def play(th, seed):
    """The situation's scene played as the game plays it (matters._play_moment), from a clean place; the health lost."""
    store.meta.seed = seed
    st = store.load_place("parth"); st.moment = {}; store.save_place(st)
    c = ws.player.character
    c.health = pools.maximum(c, "health")
    before = pools.current(c, "health")
    matters._play_moment(ws, state, th)
    played.append((store.load_place("parth").moment or {}).get("id", ""))      # the scene really played: a play that never started would hurt no one
    return before - pools.current(c, "health")

played = []

check("the plain quarrel shape does hurt (the effect is there to keep)", any(e.get("kind") == "hurt" for s in moments.M["shapes"] if s["id"] == "quarrel" for e in s.get("effects") or []))

# 1: a situation whose street names quarrel
th = situation("quarrel", 0)
shape = threads.scene_shape(th)
check("scene_shape of a quarrel stage is the quarrel shape with the situation's own words and no effects",
      shape and shape["id"] == "quarrel" and th["title"] in shape["brief"] and not shape.get("effects"), shape and shape.get("effects"))
lost = [play(situation("quarrel", i), 1000 + i) for i in range(60)]
check("playing a quarrel stage 60 times never costs the character health", not any(lost), [x for x in lost if x][:5])
check("...and each of the 60 plays did start the quarrel scene", played == ["quarrel"] * 60, sorted(set(played)))
played.clear()

# 2: another shape with an effect, in an in-memory copy of the shapes
saved = moments.M["shapes"]
moments.M["shapes"] = copy.deepcopy(saved)
other = next(s for s in moments.M["shapes"] if s["id"] == "gathering")
other["effects"] = [{"kind": "hurt", "chance": 1.0, "pct": 4}, {"kind": "other", "chance": 1.0}]
th = situation("gathering", 1)
shape = threads.scene_shape(th)
check("a borrowed gathering shape that had effects loses every one of them", shape and shape["id"] == "gathering" and not shape.get("effects"), shape and shape.get("effects"))
check("...and the shape in the data is left as it was", other["effects"] and len(other["effects"]) == 2)
lost = [play(situation("gathering", 10 + i), 2000 + i) for i in range(20)]
check("a situation borrowing a shape that always hurts never hurts", not any(lost), lost[:5])
check("...and each of the 20 plays did start the gathering scene", played == ["gathering"] * 20, sorted(set(played)))
moments.M["shapes"] = saved

# 3: the plain arrival moment keeps its effect
quarrel = next(s for s in moments.M["shapes"] if s["id"] == "quarrel")
hurt = 0
for i in range(60):
    store.meta.seed = 3000 + i
    st = store.load_place("parth"); st.moment = {}; store.save_place(st)
    c = ws.player.character; c.health = pools.maximum(c, "health")
    top = pools.current(c, "health")
    moments.start(ws, quarrel, random.Random(i))
    hurt += pools.current(c, "health") < top
check("the plain quarrel moment on an arrival still bruises on some arrivals", 5 <= hurt < 60, hurt)

shutil.rmtree("saves/borrowed_shape_942", ignore_errors=True)
print("\nFAILED: " + ", ".join(bad) if bad else "\nALL PASS")
sys.exit(1 if bad else 0)
