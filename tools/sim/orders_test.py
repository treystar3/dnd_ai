"""Orders to allies in a fight: one free order a turn (focus, guard, hold, heal); an order is a plain pattern, never a question; a guarding
ally takes blows meant for the player; a held ally does nothing; only healers can heal; the mentor will not stand back."""
import sys, random
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 3)
simlib.install(stub)
import ui.console as uc
NOTES, NARR = [], []
uc.put("note", lambda m, *a, **k: NOTES.append(str(m)))
uc.put("narrate", lambda t: NARR.append(t))
uc.put("say", lambda t, s="": None)
from engine import combat, party
from world.loader import load_world
from scenes.combat_scene import CombatScene
bad = []
def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x)
    if not ok: bad.append(n)

world = load_world()
ch, _ = simlib.make_character("warrior", random.Random(2))

def fight(roles=("fighter", "priest")):
    me = combat.fighter_from_character(ch)
    allies = [party.fighter({"id": f"t{i}", "name": ("Ayla" if r == "fighter" else "Bram") + " Voss", "role": r, "level": 3}) for i, r in enumerate(roles)]
    wolves = [combat.fighter_from_creature(world.bestiary["wolf"], 3, "normal", f"wolf{i}", f"Wolf {i}", "engaged") for i in range(2)]
    f = combat.Combat(fighters=[me] + allies + wolves, place="x", conditions=[])
    f.round = 1
    return f, allies, wolves

f, (fighter, priest), (w0, w1) = fight()
check("a focus order sets the ally's target", combat.give_order(f, fighter, "focus", w1.id) == "" and fighter.order == "focus" and fighter.order_target == w1.id)
check("only one order a turn", "already given" in combat.give_order(f, priest, "guard"))
check("(f383) ...but the same ally told again this turn is a correction, and the new order stands", combat.give_order(f, fighter, "guard") == ""
      and fighter.order == "guard")
check("...while another ally still waits for the next turn", "already given" in combat.give_order(f, priest, "guard"))
f.round = 2
check("...and a new turn allows another", combat.give_order(f, priest, "guard") == "")
f.round = 3
check("a non-healer cannot be told to heal", "no healing" in combat.give_order(f, fighter, "heal"))
f.round = 4
check("a priest can be told to heal", combat.give_order(f, priest, "heal") == "")
f.player.hp = 5
rng = random.Random(1)
combat.ally_turn(f, priest, rng)
check("a healing order tends the player", f.player.hp > 5, f.player.hp)
f.round = 5
fighter.order = "focus"; fighter.order_target = w1.id
hp0, hp1 = w0.hp, w1.hp
for _ in range(6):
    combat.ally_turn(f, fighter, random.Random(_))
check("a focused ally goes for the named enemy", w1.hp < hp1 and w0.hp == hp0, (w0.hp, w1.hp))
f.round = 6
check("a hold order is accepted", combat.give_order(f, fighter, "hold") == "")
hp1 = w1.hp
combat.ally_turn(f, fighter, random.Random(3))
check("a held ally does nothing", w1.hp == hp1 and w0.hp == hp0)
f2, (g, p2), (a0, a1) = fight()
g.order = "guard"
hits = {"player": 0, "guard": 0}
for i in range(80):
    f2.player.hp = f2.player.max_hp; g.hp = g.max_hp; p2.hp = p2.max_hp
    f2.log = []
    combat.enemy_turn(f2, a0, random.Random(i))
    hits["guard"] += any(g.name in l and "steps in front" in l for l in f2.log)
    hits["player"] += f2.player.hp < f2.player.max_hp
check("a guard takes some of the blows meant for the player", hits["guard"] >= 8, hits)
mentor = party.fighter({"id": "m", "name": "Maren Holt", "role": "fighter", "level": 5}); mentor.ally_role = "mentor"
f3 = combat.Combat(fighters=[f2.player, mentor, a0], place="x", conditions=[]); f3.round = 2
check("the mentor will not stand back", "not about to stand back" in combat.give_order(f3, mentor, "hold"))

# the scene's reading of the line
class W: pass
sc = CombatScene.__new__(CombatScene)
f4, (fa, pa), (b0, b1) = fight()
sc.fight = f4
r = sc.order_of("Ayla, take Wolf 1")
check("'<name>, take <enemy>' is a focus order on that enemy", r and r[1] == "focus" and r[2] == b1.id, r)
r = sc.order_of("everyone hold back")
check("'everyone hold back' is a hold order for all", r and r[1] == "hold" and len(r[0]) == 2, r)
r = sc.order_of("Bram, tend my wounds")
check("tending is a heal order", r and r[1] == "heal", r)
r = sc.order_of("Ayla guard me")
check("guard me is a guard order", r and r[1] == "guard", r)
check("a question is not an order", sc.order_of("Ayla, how do I get my hit chance up?") is None)
r = sc.order_of("Bram Voss, do not heal me anymore, focus on attacking")
check("(f383) an order the line says not to give is not given: the other one is", r and r[1] == "focus", r)
r = sc.order_of("Bram, don't heal me")
check("...and told only what not to do, they do the other thing (stop healing: fight)", r and r[1] == "focus", r)
r = sc.order_of("Ayla, don't let them reach me, cover me")
check("...a not that belongs to another clause leaves the order alone", r and r[1] == "guard", r)
# (f854) an order finds a foe by its kind: the kind the line names first, the focus if of that kind, else the first of it
f8, (fa8, pa8), (c0, c1) = fight()
boar = combat.fighter_from_creature(world.bestiary["boar"], 3, "normal", "boar0", "Tusker", "engaged")
f8.fighters.append(boar)
f8.focus = c1.id
sc.fight, sc.ws = f8, type("WS", (), {"world": world})()
r = sc.order_of("Ayla, attack the boar")
check("(f854) an order naming a kind goes to a foe of that kind standing, not the focus", r and r[1] == "focus" and r[2] == boar.id, r)
r = sc.order_of("Ayla, attack the wolf")
check("(f854) ...of several of that kind, the focus when it is one of them", r and r[2] == c1.id, r)
f8.focus = boar.id
r = sc.order_of("Ayla, attack the wolf")
check("(f854) ...else the first of that kind in the fight's order", r and r[2] == c0.id, r)
r = sc.order_of("Ayla, attack the goblin")
check("(f854) a kind no standing foe has falls back as before: the focus", r and r[2] == boar.id, r)
r = sc.order_of("Ayla, attack Wolf 1")
check("(f854) a foe's own name still comes first", r and r[2] == c1.id, r)
r = sc.order_of("Ayla, attack the wolves")
check("(f854) a kind's plural, as the game makes it (quests.plural), names it too", r and r[2] == c0.id, r)
r = sc.order_of("Ayla, attack the wolfs")
check("(f854) ...and a plural the game does not make names no kind: the focus", r and r[2] == boar.id, r)
for boar_first in (False, True):
    f9, _, (e0, e1) = fight()
    tusk = combat.fighter_from_creature(world.bestiary["boar"], 3, "normal", "boar0", "Tusker", "engaged")
    f9.fighters.insert(3 if boar_first else len(f9.fighters), tusk)
    sc.fight = f9
    where = "the boar standing first" if boar_first else "the wolves standing first"
    r = sc.order_of("Bram, attack the boar by the wolf")
    check(f"(f854) two kinds of one length in a line: the one named first is the target ({where})", r and r[2] == tusk.id, r)
    r = sc.order_of("Bram, attack the wolf by the boar")
    check(f"(f854) ...and named the other way round, the other ({where})", r and r[2] == e0.id, r)
f10, _, (g0, g1) = fight()
boar2 = combat.fighter_from_creature(world.bestiary["boar"], 3, "normal", "boar2", "Boar 2", "engaged")
f10.fighters.append(boar2)
f10.focus = g1.id
sc.fight = f10
r = sc.order_of("Bram, attack Boar 2, not the wolf")
check("(f854) a kind's word in the line that is not the target: the foe's own name wins", r and r[1] == "focus" and r[2] == boar2.id, r)
del sc.ws
f7, (fa7, pa7), _ = fight()
sc.fight = f7
NARR.clear()
sc.show = lambda: None
sc.to_json = lambda: {}
sc.ws = type("WS", (), {"store": type("S", (), {"save_combat": lambda self, x: None})()})()
sc.give_orders([pa7], "heal", "")
sc.give_orders([pa7], "focus", f7.enemies()[0].id)
check("...and a misread order is put right in the same turn, said as a change", pa7.order == "focus" and NARR and NARR[-1].startswith("Instead, you tell Bram"), (pa7.order, NARR))
f7.round += 1
sc.give_orders([fa7, pa7], "hold", "")
check("...while next turn one order to the whole party is still one command", fa7.order == "hold" and pa7.order == "hold", (fa7.order, pa7.order))
sc.fight = f4
check("an order to nobody is not an order", sc.order_of("I attack the wolf") is None)

# the damage breakdown names the passive that reduced a hit
f5, (fa5, pa5), (c0, c1) = fight()
f5.record = True
f5.player.legendary["aegis"] = 20
f5.player.mech_names = {"aegis": "Bulwark Reflexes"}
hits = []
for i in range(40):
    f5.hits = []; f5.player.aegis_round = -1; f5.player.hp = f5.player.max_hp
    combat.apply_damage(f5, c0, f5.player, 1.0, "bites", random.Random(i))
    hits += [h for h in f5.hits[:1] if h.get("outcome") == "hit" and h.get("final", 0) >= 5]       # the first blow of the round: Aegis only turns the first
named = [h for h in hits if any(e[0] == "Bulwark Reflexes" for e in h["extras"])]
check("a hit reduced by a passive names it in the breakdown", hits and len(named) == len(hits), (len(named), len(hits)))
check("...with the amount taken off", all(e[1].startswith("-") for h in named for e in h["extras"] if e[0] == "Bulwark Reflexes"))
check("...and no unexplained 'last-moment' line when the name covers it", not any(e[0].startswith("Other") for h in hits for e in h["extras"]), [h["extras"] for h in hits][:2])

# the defence line explains where the percentage comes from
f6, (fa6, pa6), (d0, d1) = fight()
taken, soaked = combat.mitigate(d0, 40.0, "physical", 3, f6, f6.player, trace=(tr := {}))
check("the defence trace names whose armour, its value, and the working", tr["who"] == d0.name and tr["base_protection"] == round(d0.armor, 1) and tr["k"] > 0
      and abs(tr["raw_reduction"] - 100 * tr["protection"] / (tr["protection"] + tr["k"])) < 0.6 and tr["reduction"] <= tr["raw_reduction"], tr)
f6.player.armor_pierce = 55
taken2, _ = combat.mitigate(d0, 40.0, "physical", 3, f6, f6.player, trace=(tr2 := {}))
check("a sundering strike shows the cut to the armour", any(n.startswith("Piercing") and v == "-55%" for n, v in tr2["prot_steps"]) and tr2["protection"] < tr2["base_protection"], tr2)

print("\nFAILED: " + ", ".join(bad) if bad else "\nALL PASS")
