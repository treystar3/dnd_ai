"""(f1057) Something carried, in a fight: whom it is for is what the fight's reader read (CombatIntent.buff_for), in whatever words. It was found
by an ally's name standing in the line, so "I toss her the draught" was drunk by the character, "I drink the draught Bram gave me" went to
Bram, and "Bram, take this draught!" was an order to attack. Played on a hire, an animal companion and a townsperson of the test's own. Held:
- the reader's instructions name an ally as somebody an item can go to, and the request lists each ally with their id;
- handed to an ally in words that hold no name: it leaves the pack, heals them and not the character, and costs no round;
- the character's own, with an ally's name in the line: theirs;
- "take this draught" said to an ally is no order to attack, and "take the wolf" still is;
- what an animal, or somebody who stands by and is not in the fight, cannot take: said so, and nothing leaves the pack.
Run: python tools/sim/handed_1057_test.py"""
import io
import sys
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 1057)
simlib.install(stub)
SHOWN = simlib.quiet_console()
READ, ASKED = [{}], []
stub.a_CombatIntent = lambda u, k: (ASKED.append((k, u)), READ[0])[1]
from engine import combat, ground_words, inventory                                                   # noqa: E402
from npc.models import NPC                                                                           # noqa: E402
from scenes import combat_prompts as cp                                                              # noqa: E402
from scenes.combat_scene import CombatScene                                                          # noqa: E402
sys.stdout = io.StringIO()                                # the stand-in's own prints

bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


g = simlib.campaign("handed_1057", "warrior", seed=5, minutes=600)
w = g.scene
w.narrate = lambda e, t="": None
here = w.player.location
tess = NPC(id="tess1057", name="Tess Harrow", people="human", role="weaver", location=here, epithet="a woman with flour on her hands", tier="known")
w.store.save_npc(tess)
w.residents, w.present = [*w.residents, tess], [*w.present, tess]
w.player.party = [{"id": "h1057", "name": "Bram Voss", "role": "fighter", "level": 3}]
pack = w.player.character.inventory
pack.append(inventory.make_good("healing_draught", 20))
g.store.save_player(w.player)
wolf = w.world.bestiary["wolf"]
foe = combat.fighter_from_creature(wolf, 2, "normal", "e1", "wolf", "near")
foe.max_hp = foe.hp = 10 ** 5
w.combat = CombatScene.begin(w, wolf, [foe], "It is on you:")
f, BRAM, GREY = w.combat.fight, "ally_h1057", "comp1057"
grey = combat.fighter_from_creature(wolf, 2, "normal", GREY, "Grey", "near")
grey.side = "ally"
combat.enters(f, grey)
bram, me = f.get(BRAM), f.player
check("(a hire and an animal fight beside the character, and a townsperson stands by)", bram and me and tess.id in w.combat.bystanders(w.acting),
      list(w.combat.bystanders(w.acting)))
check("the reader is told that an item can go to an ally", "give it to an ALLY" in cp.INTERPRET_SYSTEM and "the item goes to that ally" in cp.INTERPRET_SYSTEM)


def typed(line, to="", kind="item"):
    """The line, read as this item for this one: how many left the pack, whom it healed, the rounds it cost, what was shown."""
    READ[0] = {"kind": kind, "item": "healing draught" if kind == "item" else "", "buff_for": to}
    f.item_round, bram.order = 0, ""
    for x in (bram, grey, me):
        x.hp = x.max_hp * 0.3
    was, had, n, r = {x.id: x.hp for x in (bram, grey, me)}, inventory.count_of(pack, good="healing_draught"), len(SHOWN), f.round
    w.combat.turn(line)
    return had - inventory.count_of(pack, good="healing_draught"), [i for i, hp in was.items() if f.get(i).hp > hp], f.round - r, " ".join(t for _k, t in SHOWN[n:])


for line in ("I toss him the draught.", "Here, catch!", "Bram, take this draught!", "I give Bram the flask."):
    gone, healed, rounds, text = typed(line, BRAM)
    check(f"{line!r}, read as for the hire: his, at no round", (gone, healed, rounds) == (1, [BRAM], 0) and "You give Bram healing draught" in text, (gone, healed, rounds, text))
    check("...and no order to him", bram.order != "focus", bram.order)
check("...the reader was handed his id to name", f"{BRAM}: Bram Voss" in ASKED[-1][1], ASKED[-1][1][-600:])
for to in ("", "self"):
    gone, healed, rounds, text = typed("I drink the draught Bram gave me.", to)
    check(f"the character's own, with his name in the line (read as {to or 'nobody'!r})", (gone, healed, rounds) == (1, [me.id], 0), (gone, healed, rounds, text))
gone, healed, rounds, text = typed("I feed Grey the draught", GREY)
check("an animal takes nothing from the hand: said so, and it stays in the pack", (gone, healed) == (0, []) and ground_words.say("no_hands", name="Grey") in text,
      (gone, healed, text))
for to in ("Bram", "Bram Voss", "bram voss"):
    gone, healed, rounds, text = typed("I give Bram a draught", to)
    check(f"the reader names him instead of his id ({to!r}): his all the same", (gone, healed) == (1, [BRAM]), (gone, healed, text))
hale = combat.fighter_from_creature(wolf, 2, "normal", "ally_a1057", "Bram Hale", "near")            # another of his first name, whose id sorts first
hale.side = "ally"
combat.enters(f, hale)
gone, healed, rounds, text = typed("I give Bram Voss a draught", "Bram Voss")
check("two of one first name: the whole name is his", (gone, healed) == (1, [BRAM]), (gone, healed, text))
gone, healed, rounds, text = typed("I give Bram a draught", "Bram")
check("...and the first name alone is neither's: nobody drinks, and the game asks for the name", (gone, healed) == (0, []) and ground_words.say("for_whom") in text, (gone, healed, text))
f.fighters.remove(hale)
for to in ("me", "Myself", "none", "null"):
    gone, healed, rounds, text = typed("I drink a draught", to)
    check(f"the reader's other words for the character ({to!r}): their own", (gone, healed) == (1, [me.id]), (gone, healed, text))
gone, healed, rounds, text = typed("I drink a draught", me.name)
check("the reader names the character: their own", (gone, healed) == (1, [me.id]), (gone, healed, text))
for to, says in ((foe.id, "cannot take anything"), (foe.name, "cannot take anything"), ("Old Hob", ground_words.say("for_whom")), ("h99", ground_words.say("for_whom"))):
    gone, healed, rounds, text = typed("I throw it a draught", to)
    check(f"a foe, or somebody who is nowhere here ({to!r}): said so, and it stays in the pack", (gone, healed) == (0, []) and says in text, (gone, healed, text))
gone, healed, rounds, text = typed("I throw the weaver a draught", tess.id)
check("nor does somebody who stands by", (gone, healed) == (0, []) and "is not in this fight" in text and "Tess" not in text, (gone, healed, text))
n = len(ASKED)
typed("Bram, take the wolf!")
check("an order to attack is still one, with nothing read", bram.order == "focus" and len(ASKED) == n, (bram.order, len(ASKED) - n))
f.item_round, bram.hp = 0, 0.0                            # he is down: the reader is still given him, as fallen
READ[0] = {"kind": "item", "item": "healing draught", "buff_for": BRAM}
had, was, n = inventory.count_of(pack, good="healing_draught"), me.hp, len(SHOWN)
w.combat.turn("I pour a draught into Bram's mouth.")
check("one who has fallen: said so, and nobody drinks it", (inventory.count_of(pack, good="healing_draught"), me.hp) == (had, was)
      and ground_words.say("no_hands", name="Bram Voss") in " ".join(t for _k, t in SHOWN[n:]), " ".join(t for _k, t in SHOWN[n:]))
g.close()
print("\nall passed" if not bad else f"\n{len(bad)} FAILED", file=sys.__stdout__)
sys.exit(1 if bad else 0)
