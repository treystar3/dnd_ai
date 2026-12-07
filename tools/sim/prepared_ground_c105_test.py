"""(c105) A physical obstacle at the hunter's chosen spot survives into the fight and limits its opening round."""
import random
import sys
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, ".")
import simlib

stub = simlib.Stub("warrior", 105)
simlib.install(stub)
shown = simlib.quiet_console()
from engine import battlefield, battlefield_builder, checks, combat, features, objects, targets
from ui import console

bad = []


def check(name, ok, detail=""):
    print(("ok   " if ok else "FAIL ") + name, "" if ok else detail)
    if not ok:
        bad.append(name)


game = simlib.campaign("prepared_ground_c105", seed=105, location="trading_square")
w = game.scene
place = w.player_of(w.acting).location
with w.operation("test", "set the scene"):
    gate = features.register(w, place, "the mill arch", "ruin", "A cartway below the mill.", "known", "authored",
                             extra={"holds": "none"})
    loft = features.register(w, place, "the grain loft", "chamber", "Above the mill.", "known", "authored",
                             links=[gate.ref], extra={"holds": "none"})

stub.plan = [{"kind": "move", "destination": gate.ref}]
w.turn("I walk to the mill arch.")
check("the hunter reached the chosen spot through the normal turn", w.player_of(w.acting).spot == gate.ref)
code = next(t.code for t in targets.targets_for(w, w.acting).rows if t.ref == gate.ref)
stub.plan = [{"kind": "other", "summary": "wedge a mill cart across the arch"}]
stub.act_ruling = {"sense": "cost", "stakes": {"check": "athletics", "hard": "fair"},
                   "needs": [{"kind": "thing", "name": "a mill cart", "what": "A loaded grain cart."}],
                   "changes": [{"n": 1, "target": code, "becomes": "state", "state": "blocked"}]}
with patch.object(checks, "roll", return_value=("success", 1)):
    w.turn("I wedge a mill cart across the arch.")
w = game.reopen()
cart = next((e for e in objects.here(w.store, place, w.minutes) if e.name == "the mill cart"), None)
check("after reopening, the ruled blockage and physical cart are still at the mill arch",
      "blocked" in features.now_of(w.store.load_entity(gate.ref), w.minutes)
      and cart is not None and cart.data.get("part") == gate.ref and w.player_of(w.acting).spot == gate.ref)

field = battlefield_builder.for_scene(w)
start = field.zones[field.player_start or field.start]
check("the same spot now has limited melee frontage and ranged cover", start.name == gate.name
      and start.has("narrow") and start.has("cover") and not start.has("open"), start)
check("a duel still takes place on its own bare ground", battlefield_builder.for_scene(w, duel=True) == battlefield_builder.duel_ground())

creature = w.world.bestiary["giant_rat"]
count = combat.RULES["narrow_cap"] + 1
foes = [combat.fighter_from_creature(creature, 1, "normal", f"e{i}", name=f"Rat {i + 1}") for i in range(count)]
w.wildlife = creature, foes
stub.plan = [{"kind": "attack", "target": "wildlife"}]
w.turn("I attack the giant rats.")
if w.combat is None:
    raise AssertionError(shown[-10:])
fight = w.combat.fight
check("the fight opens with the hunter at the prepared spot", fight.battlefield == field and battlefield.validate(fight) == [])
stub.bot = SimpleNamespace(combat_choice=lambda: {"kind": "defend"})
w.turn("I hold my shield up.")
fight = w.combat.fight
delayed = {f.by for f in fight.facts if f.kind == "turn_lost" and f.why == "out_of_reach" and "crowded" in f.line}
through = {f.by for f in fight.facts if f.kind == "blow" and f.on == fight.player.id}
check("the first round records the specific foes held back and the ones able to strike",
      len(delayed) == 1 and through == {e.id for e in foes} - delayed, [(f.kind, f.by, f.on, f.line) for f in fight.facts])
w = game.reopen()
check("reopening the fight keeps the ground, its occupants and the first round's record",
      w.combat.fight.battlefield == field and w.combat.fight.facts == fight.facts
      and [(f.id, f.zone_id) for f in w.combat.fight.fighters] == [(f.id, f.zone_id) for f in fight.fighters])

# (c105) A changed part affects the spot where it still holds, not every fight across town.
with w.operation("test", "read other ground"):
    w.player_of(w.acting).spot = loft.ref
    other = battlefield_builder.for_scene(w)
    w.player_of(w.acting).spot = gate.ref
    features.change(w, w.store.load_entity(gate.ref), "opened")
    if cart is not None:
        objects.change(w.store, w.store.load_entity(cart.ref), "destroyed", w.minutes)
    undone = battlefield_builder.for_scene(w)
generic = battlefield_builder.build(battlefield_builder.family_of(w.place, w.world),
                                    random.Random(f"{w.store.meta.seed}:{w.minutes}:{place}:field"))
check("a different spot takes none of the arch's cover and frontage", other == generic)
check("undoing the blockage and removing the cart restores ordinary ground", undone == generic)
game.close()

game = simlib.campaign("posted_ground_c105", "summoner", seed=42, location="greywood")
w = game.scene
with w.operation("test", "set the approaches"):
    hedge = features.register(w, "greywood", "the charcoal hollow", "hollow", "A charcoal pit.", "known", "authored",
                              extra={"holds": "none"})
    ford = features.register(w, "greywood", "the shallow ford", "spring", "A dry creek.", "known", "authored",
                             links=[hedge.ref], extra={"holds": "none"})
    shelf = features.register(w, "greywood", "the limestone shelf", "ledge", "A rock shelf.", "known", "authored",
                              links=[ford.ref], extra={"holds": "none", "tags": ["elevated"]})
    me = w.player_of(w.acting)
    me.spot = hedge.ref
    me.party = [{"id": "hk", "name": "Erin West", "role": "fighter", "level": 1, "rank": "F", "bond": 10,
                 "base_level": 1, "hired_at": 0, "quirks": {}, "motive": "coin", "blurb": "A mill guard."}]
    w.store.save_player(me)
order = "Grey Wolf, guard the limestone shelf."
check("mentioning a hire while describing my own movement never posts them",
      not w.party_post("I take cover behind Erin near the limestone shelf."))
check("asking a named companion about a post leaves their position alone",
      not w.party_post("Erin, should you guard the limestone shelf?") and not w.player_of(w.acting).field.get("posts"))
w.turn("I station Erin at the limestone shelf.")
check("the hire can be posted by name", w.player_of(w.acting).field.get("posts") == {"ally_hk": shelf.ref})
w.turn("Come with me.")
check("calling the party back cancels the post on the saved character", "posts" not in game.store.load_player().field)
shown.clear()
w.play("#party")
check("the ordinary party keeps its travelling status", any("They are moving beside you." in text for _, text in shown))
w.turn(order)
w.enter("parth")
check("leaving the area cancels an animal's post", "posts" not in w.player_of(w.acting).field)
w.enter("greywood")
w.turn("Erin, do not guard the limestone shelf.")
check("mentioning a post in a negative order cannot assign it", "posts" not in w.player_of(w.acting).field)
w.turn(order)
w.turn("I station Erin at the limestone shelf.")
w = game.reopen()
check("a named companion accepts a known post before a fight",
      ("note", "Grey Wolf will hold the limestone shelf.") in shown)
shown.clear()
w.play("#party")
lines = [text for _, text in shown]
posts = [f"{name} will hold {shelf.name}." for name in ("Erin West", "Grey Wolf")]
check("the reopened party display names both posts and does not place the party beside the hunter",
      all(line in lines for line in posts) and not any("moving beside you" in line for line in lines), lines)
panel = w.party_data()
check("the window has both post descriptions and no contradictory party position",
      set(panel.get("posts", [])) == set(posts) and not panel["mode"])

from scenes.combat_scene import CombatScene
with w.operation("test", "a foe ambushes the hunter"):
    wolves = [combat.fighter_from_creature(w.world.bestiary["wolf"], 1, "normal", f"e{i}") for i in range(3)]
    w.combat = CombatScene.begin(w, w.world.bestiary["wolf"], wolves, "Wolves spring from the trees.")
f = w.combat.fight
ally = f.get("ally_wolf")
terminal = []
console.put("combat_panel", terminal.extend)
w.combat.show()
ally_lines = [line for line in terminal if line.startswith("ally ")]
check("terminal allies show their actual positions on the battlefield",
      all(any(name in line and shelf.name in line for line in ally_lines) for name in ("Erin West", "Grey Wolf")), ally_lines)
check("the hire and animal share the named ground and the hunter sees both positions on the fight pane",
      f.get("ally_hk").zone_id == ally.zone_id and
      {a["zone"] for a in w.combat.pane_data()["allies"] if a["id"] in ("ally_hk", "ally_wolf")} == {shelf.name})
check("a real ambush begins immediately with the companion at the earlier post and the hunter at their own spot",
      f.battlefield.zones[ally.zone_id].name == shelf.name and f.battlefield.zones[f.player.zone_id].name == hedge.name
      and ally.zone_id != f.player.zone_id and "elevated" in ally.position_tags and not battlefield.validate(f))
check("a distant post keeps the actual intervening approach", f.battlefield.steps(f.player.zone_id, ally.zone_id) == 2
      and any(z.name == ford.name for z in f.battlefield.zones.values()))
check("close foes approach both occupied positions, with one in reach of the posted ally",
      {e.zone_id for e in f.enemies()} == {ally.zone_id, f.player.zone_id}
      and any(battlefield.attack_access(f, ally, foe).ok for foe in f.enemies()))
check("the posted ally is recorded in that exact position on reopen", game.reopen().combat.fight.get("ally_wolf") == ally)
check("engagement consumed the saved order", "posts" not in game.scene.player_of(game.scene.acting).field)
game.close()
sys.exit(1 if bad else 0)
