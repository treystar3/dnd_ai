"""(c111) The passage the player reads must respect their quarry's observed state."""
import sys

sys.path.insert(0, ".")
import simlib
from engine import combat, ledger, outcome_prose

stub = simlib.Stub("warrior", 111)
simlib.install(stub)
shown = simlib.quiet_console()
g = simlib.campaign("grounded_encounter_c111", seed=111, minutes=60, location="greywood")
w = g.scene
w.opening()
who = w.acting
me = w.player_of(who)
site = g.store.load_place(me.location)
drafts = []
requests = []


def narrate(request, options):
    requests.append(request)
    return {"text": drafts.pop(0)}


def quarry(species, stage, count=1):
    cr = w.world.bestiary[species]
    group = [combat.fighter_from_creature(cr, 1, "normal", f"e{i}", cr.name) for i in range(count)]
    ledger.begin()
    w.keep_quarry(who, stage, cr, group)
    return outcome_prose.read(w, who, site)


def retry(bad, good):
    shown.clear()
    drafts[:] = [bad, good]
    w.narrate("The hunter observes the quarry.")
    assert not drafts and ("narrate", good) in shown and ("narrate", bad) not in shown, shown


stub.a_Narration = narrate
facts = quarry("spider", "sight")
extra = "The spider crouches among the roots. Two more spiders crawl onto lower branches."
honest = "One spider clings to the bark, each foot resting in a different groove."
assert facts.feedback(extra) and not facts.feedback(honest), "The narrator added two nonexistent enemies."
retry(extra, honest)
assert not facts.feedback("The spider crawls past two spider tracks left in the clay.")
facts = quarry("wolf", "sight", 2)
partial = "Fresh prints disappear beyond the trees."
unused = "Pine needles cover the slope."
shown.clear()
drafts[:] = [partial, unused]
w.narrate("The hunter finds the pack.")
completed = partial + " " + facts.encounter.summary()
assert drafts == [unused] and ("narrate", completed) in shown, (drafts, shown)
assert g.store.load_story()[1]["text"] == completed
w.narrate_with("Describe the place.", "Rain returns.")
assert shown[-1] == ("narrate", unused), shown
assert facts.feedback("Only tracks are visible."), "An explicit denial of the sight is a contradiction."
partial_move = "You reach the slate ledge. Water drips from the cut stone."
facts.arrived = "the slate ledge"
with_place = w.complete_observation(facts, partial_move)
assert with_place == partial_move + " " + facts.encounter.summary(), with_place
facts.arrived = ""
assert w.complete_observation(facts, "[describe the moss]") == facts.encounter.summary()
assert w.complete_observation(facts, "[Two wolves stand in the clearing.]") == facts.encounter.summary()
assert facts.feedback("The two sleeping wolves lie by the rock."), "The pack is still awake."
assert not facts.feedback("Two wolves stand in the clearing. You wonder if they might fall asleep.")
facts = quarry("boar", "tracks")
assert facts.feedback("A boar emerges from the reeds."), "A trail became a visible animal in prose."
assert not facts.feedback("In the soft mud, boar tracks cut across the path.")
ledger.begin()
passive = outcome_prose.read(w, who, site)
assert not passive.encounter.changed
bad_watch = "An hour passes as you watch over the boar. It drifts into a deep sleep."
rain = "A thin rain settles on the bracken around you."
retry(bad_watch, rain)
assert not passive.feedback("You watch for the boar. Its hoofprints remain in the sand.")
assert not passive.feedback("The boar tracks stop by the bank. A fox sleeps beneath a tree.")
for invention in ("The boar is asleep beneath a tree.", "The sleeping boar lies in the reeds.",
                  "You watch the boar drift into slumber."):
    assert passive.feedback(invention), invention
ledger.begin()
w.forget_quarry(who)
facts = outcome_prose.read(w, who, site)
assert facts.feedback("The boar stands still, looking at you."), "The animal remains visible after the trail is lost."
assert not facts.feedback("You lose the trail among fallen leaves.")
facts = quarry("deer", "sight", 2)
ledger.begin()
w.forget_quarry(who)
bad = "Both deer turn toward you. One dips its head to the grass."
shown.clear()
drafts[:] = [bad, bad]
w.narrate("The deer leave sight.")
assert not drafts and not any(bad in line for _, line in shown) and shown, shown
ledger.begin()
assert not outcome_prose.read(w, who, site).feedback(honest), "An old observation must not constrain a later event."
facts = quarry("deer", "sight")
drafts[:] = ["Rain drums on the ferns.", unused]
w.narrate_with("Describe the forest.", "The hunter sees the deer.")
assert drafts == [unused]
stored = "Rain drums on the ferns. " + facts.encounter.summary()
assert shown[-1] == ("narrate", stored) and w.recent_narration[-1] == stored
g.reopen(opening=False)
assert g.store.load_story()[1]["text"] == stored
g.close()
print("OK c111 sight, tracks, rest, count, loss, rewrite, fallback, and turn scoping")

from dataclasses import replace
from engine.encounter_prose import Observation

pack = Observation("sight", "Wolf", 3, False, False, True, True)
tracks = replace(pack, stage="tracks", watched=False)
lost = replace(pack, stage="lost", watched=False)
errors = []


def passage(observation, text, reject):
    rejected = bool(observation.feedback(text) or observation.completion(text))
    if rejected != reject:
        errors.append(("accepted" if reject else "rejected", text))


for text in ("The tracks in the mud belong to three wolves.",
             "A trail of paw prints left by wolves leads toward the hill.",
             "You cannot see the wolves; only their prints remain.",
             "You hear the wolves somewhere beyond the treeline.",
             "If the stream floods you might need shelter. The wolves are asleep.",
             "The wolves are asleep, though a crow might still be awake.",
             "You cannot tell if they are asleep, but the wolves are right beside you.",
             "All you can see are two wolves. There are no others."):
    passage(pack, text, True)
for text in ("Two of the three wolves sniff the ground; the third stays behind.",
             "Three wolves stand close together in the distance. A crow falls asleep beside you.",
             "Three wolves stand in the hollow. They have not fallen asleep.",
             "Two wolves graze the bank with their noses. Another wolf waits uphill.",
             "The wolves watch from the edge of the trees, although the sleeping fox never stirs.",
             "You can see three wolves in the clearing. You could stand beside them if they fell asleep."):
    passage(pack, text, False)
passage(replace(pack, close=True), "The three wolves remain far away from you.", True)
passage(replace(pack, close=True), "The wolves are at your feet. A fox calls far away from you.", False)
passage(tracks, "The tracks pause by a tree. A crow disappears but the wolves stand there watching you.", True)
passage(tracks, "You cannot see the wolves. There are only tracks in the clay.", False)
passage(tracks, "The tracks lead past a crow; it stands on the branch above them.", False)
passage(lost, "The mist disappears, but the three wolves remain in plain sight.", True)
passage(lost, "They have not disappeared. The wolves are still in front of you.", True)
passage(lost, "The wolves turn at a sound and disappear into the wood.", False)
passage(lost, "You lose sight of the wolves as a raven alights nearby.", False)
passage(lost, "The wolves are in plain sight as the fog disappears.", True)
passage(tracks, "Beyond the marks, you catch sight of a wolf.", True)
passage(tracks, "You cannot lose sight of a wolf you have yet to see. The marks remain.", False)
passage(pack, "The wolf howls echo somewhere to your left.", True)
passage(pack, "You stand beside the three wolves as the sunlight fades.", True)
passage(pack, "The three wolves are still far off. A fox stands at your feet.", False)
passage(pack, "The wolves are close to one another but far from you.", False)
passage(replace(pack, changed=False), "The three wolves are asleep although a fox might be awake.", True)
passage(replace(pack, changed=False), "The wolves are not visible from here.", True)
passage(replace(pack, changed=False), "The wolves drift into a deep sleep.", True)
passage(replace(pack, changed=False), "As you watch the wolves, they sink fully into slumber.", True)
passage(replace(pack, changed=False), "You watch the wolves. Their breathing slows until they drift into a deep sleep.", True)
passage(replace(pack, changed=False), "You watch the wolves. A fox bolts past their paws and drifts into sleep in its den.", False)
passage(replace(pack, changed=False), "The wolves prowl the verge. You sink into slumber.", False)
passage(replace(pack, asleep=True), "The wolves aren't sleeping.", True)
passage(replace(pack, asleep=True), "They aren't awake. Three wolves lie in a heap.", False)
passage(pack, "The wolves aren't asleep. A guard is asleep.", False)
assert not errors, errors

from types import SimpleNamespace
from engine.encounter_prose import read

watcher = SimpleNamespace(location="ridge", hunt={"place": "ridge", "stage": "sight", "creature": "wolf",
                                                  "foes": [{"identity": {"story_id": "w1"}}]})
scene = SimpleNamespace(world=w.world, minutes=60, player_of=lambda who: watcher if who == "ranger" else None,
                        approach_to=lambda who, group: {})
row = {"of": "ranger", "place": "ridge", "species": "Wolf", "quarry_stage": "sight", "count": 1}
assert read(scene, "ranger", [row]).changed
for mismatch in ({"of": "guest"}, {"place": "port"}, {"species": "Deer"}, {"quarry_stage": "tracks"}, {"told": True}):
    assert not read(scene, "ranger", [{**row, **mismatch}]).changed, mismatch
assert read(scene, "guest", [row]) is None
watcher.hunt = None
lost_row = {**row, "quarry_stage": "lost"}
assert read(scene, "ranger", [lost_row]).changed
passive_loss = read(scene, "ranger", [{**lost_row, "told": True}])
assert not passive_loss.changed and passive_loss.feedback("You watch over the wolf.")
assert not passive_loss.completion("Rain gathers in the ditch.")
assert read(scene, "ranger", [{**lost_row, "place": "port"}]) is None
captain = {"place": "ridge", "stage": "sight", "creature": "bandit_captain",
           "foes": [{"identity": {"story_id": "captain", "name": "Marrow Hask (elite)"}}]}
watcher.hunt = captain
captain_row = {**row, "species": "Bandit Captain"}
named = read(scene, "ranger", [captain_row])
assert named.summary() == "You see Marrow Hask at a distance.", named.summary()
assert not named.feedback("Marrow Hask squints against the sun.")
assert not named.feedback("One bandit captain stands on the ridge.") and named.completion("One bandit captain stands on the ridge.") == named.summary()
watcher.hunt = {**captain, "foes": [*captain["foes"], {"identity": {"story_id": "second", "name": "bandit captain 2"}}]}
assert read(scene, "ranger", [{**captain_row, "count": 2}]).summary() == "You see Marrow Hask and one bandit captain at a distance."
watcher.hunt = {**captain, "stage": "tracks"}
assert "Marrow" not in read(scene, "ranger", [{**captain_row, "quarry_stage": "tracks"}]).for_narrator()
def saved_foe(name, fid, remaining):
    fighter = combat.fighter_from_creature(w.world.bestiary["bandit_captain"], 1, "normal", fid, name)
    fighter.hp = fighter.max_hp * remaining
    return fighter.model_dump(mode="json", exclude_defaults=True)


watcher.hunt = {**captain, "foes": [saved_foe("Marrow Hask (elite)", "e1", 0.65), saved_foe("bandit captain 2", "e2", 0.2),
                                    saved_foe("bandit captain 3", "e3", 1)]}
injured = read(scene, "ranger", [{**captain_row, "count": 3}])
summary = injured.summary()
assert "Marrow Hask is wounded." in summary and "The second bandit captain is barely standing." in summary, summary
assert "third" not in summary and "(elite)" not in summary and "captain 2" not in summary, summary
partial_wound = "The second bandit captain is barely standing."
with_health = partial_wound + " " + injured.completion(partial_wound)
assert with_health.count(partial_wound) == 1 and "Marrow Hask is wounded." in with_health, with_health
watcher.hunt["stage"] = "tracks"
signs = read(scene, "ranger", [{**captain_row, "quarry_stage": "tracks", "count": 3}]).for_narrator()
assert not any(word in signs for word in ("Marrow", "wounded", "standing", "captain"))

from unittest.mock import patch

del stub.a_Narration
game = simlib.campaign("unresolved_opening_c111", seed=311, minutes=60, location="greywood")
ws = game.scene
ws.opening()
boar = ws.world.bestiary["boar"]
foe = combat.fighter_from_creature(boar, 1, "normal", "e1", boar.name)
ws.keep_quarry(ws.acting, "sight", boar, [foe])
ws.player_of(ws.acting).field["approach"] = {"group": foe.story_id, "place": "greywood", "minutes": ws.minutes, "close": True}
ws.store.save_player(ws.player_of(ws.acting))
shown.clear()
invented = "Your spear pierces the boar's shoulder. Blood spurts onto the sedge."
poised = "You ease the spear past the sedge and take aim at the boar."
drafts[:] = [invented, poised]
stub.a_Narration = narrate
stub.plan = [{"kind": "attack", "target": "wildlife", "approach": "from_cover"}]
with patch.object(ws, "resolve", return_value="success"):
    ws.turn("I strike the boar from cover.")
assert ws.combat and ws.combat.fight.enemies()[0].hp == foe.max_hp and "unaware" in ws.combat.fight.enemies()[0].statuses
assert not drafts and ("narrate", poised) in shown and ("narrate", invented) not in shown, shown
assert ws.store.load_story()[1]["text"] == poised
assert "The player chooses to engage" in requests[-2] and "No foe has attacked" in requests[-2]
assert "Every foe is still unaware" in requests[-2] and "It turns on the player" not in requests[-2]
from engine import facts as fight_facts, hunt_opening

fight = ws.combat.fight
original = fight.enemies()[0]
def opening_of(foes, events=()):
    fight.shown_from = fight.fact_seq
    return hunt_opening.HuntOpening.read(fight, foes, "Boar", events, fight.player)

start = opening_of([original])
for clean in ("You lift the spear to strike the boar.", "Your bolt hits the stump beside the boar.",
              "A crow spots you on the bank.", "A branch strikes your sleeve."):
    assert not start.feedback(clean), clean
assert start.feedback("You see the boar snap awake."), "The target still has unaware."
assert start.feedback("The boars charge at you, tusks low.")
assert start.feedback("The boar lunges low through the grass.")
assert not start.feedback("You lunge at the boar. It remains unaware.")
assert not start.feedback("The boar shifts its weight. A crow lunges at a beetle.")
wolf1 = original.model_copy(deep=True)
wolf2 = original.model_copy(deep=True)
wolf1.name, wolf2.name, wolf2.id = "wolf 1", "wolf 2", "e2"
pack_opening = hunt_opening.HuntOpening.read(fight, [wolf1, wolf2], "Wolf", (), fight.player)
live = ("The wolves snap awake. They do not have time to adjust or reposition; two grey shapes lurch toward your position simultaneously. "
        "One wolf lunges low through the mulch, teeth bared at your midsection while its companion arches upward to snap at your shoulder.")
assert pack_opening.feedback(live) and pack_opening.feedback("The wolves snap awake.")
assert pack_opening.feedback("They lurch toward your position. One wolf lunges low.")
assert pack_opening.feedback("One wolf snaps at your shoulder.")
assert not pack_opening.feedback("Your companion lunges at the wolves. Both wolves remain unaware.")
wolf1.statuses.clear()
alert_quarry = hunt_opening.HuntOpening.read(fight, [wolf1], "Wolf", (), fight.player)
assert alert_quarry.feedback("The wolf lunges at your arm."), "An alert quarry also needs an actual opening attack."
fight_facts.write(fight, "blow", wolf1, fight.player, "miss")
fight.shown_from = fight.fact_seq
assert not hunt_opening.HuntOpening.read(fight, [wolf1], "Wolf", (), fight.player).feedback("The wolf lunges at your arm.")
assert start.feedback("Your blade bites deep into its flank.")
assert start.feedback("The projectile whistles into the gloom, striking the arachnid's abdomen with a dull thud.")
assert start.feedback("The quarrel strikes the sentry's ribs.")
assert not start.feedback("The quarrel strikes the cart's wheel.")
assert start.feedback("It strikes true, burying itself deep into the center mass.")
for claimed in ("The shot hits home.", "The arrow lodges in its leg.", "The blow connects."):
    assert start.feedback(claimed), claimed
original.hp -= 4
old = opening_of([original])
assert not old.feedback("Blood flows from the boar's old wound.")
assert old.feedback("Your spear pierces the boar's old wound.")
fight_facts.write(fight, "blow", fight.player, original, "hit", figures={"hp": -4, "damage": 4})
hit = opening_of([original])
assert not hit.feedback(invented)
assert start.feedback(invented), "A later round must not retrospectively license the opening's narration."
second = original.model_copy(deep=True)
original.name, second.name, second.id = "boar 1", "boar 2", "e2"
second.hp = second.max_hp
pair = opening_of([original, second])
assert not pair.feedback("Your spear pierces the first boar's flank.")
assert pair.feedback("Your spear pierces the second boar's flank.")
assert old.feedback("Blood sprays from the fresh wound in its side.")
fight_facts.write(fight, "blow", "companion", second, "hit", figures={"hp": -2})
ally = opening_of([second])
assert ally.feedback("Your blade pierces the boar's flank."), "A companion's blow cannot license the player's hit."
assert not ally.feedback("Your companion's blade pierces the boar's flank.")
fight_facts.write(fight, "blow", fight.player, second, "graze", figures={"hp": 0, "absorbed": 3})
shielded = opening_of([second])
assert shielded.feedback("Your spear pierces its flesh."), "Absorbed contact cannot wound the target."
assert not shielded.feedback("Your blow lands against the boar's guard.")
drafts[:] = [invented, invented]
shown.clear()
ws.opening_telling("You attack.", ws.combat, start)()
assert not drafts and len(shown) == 1 and shown[0] == ("narrate", start.fallback()), shown
assert ws.store.load_story()[1]["text"] == start.fallback()
drafts[:] = [live, live]
shown.clear()
ws.opening_telling("The pack is in view.", ws.combat, pack_opening)()
assert not drafts and shown == [("narrate", pack_opening.fallback())] and live not in ws.recent_narration
assert wolf1.hp == wolf1.max_hp and wolf2.hp == wolf2.max_hp
from scenes import combat_prompts, world

for event, expected_short in (("The quarry is near.", True), ("BOSS ENTRANCE: the hunter speaks.", False)):
    drafts[:] = ["You hold the spear steady.", "You keep still."]
    with patch.object(world, "fresh", wraps=world.fresh) as writer:
        ws.opening_telling(event, ws.combat, start)()
    prompt = writer.call_args.args[1]
    assert combat_prompts.DM_VOICE in prompt and combat_prompts.GROUND_HEAD in prompt
    if expected_short:
        assert len(combat_prompts.START_SYSTEM) - len(prompt) >= 300, "Ordinary hunt includes general boss and sighting instructions."
    else:
        assert prompt == combat_prompts.START_SYSTEM
game.close()
