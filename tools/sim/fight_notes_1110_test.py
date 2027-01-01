"""(f1110) The game's own word under what somebody beside a fight says: read when the line has done all that it does, so that it is true, and once to
a character. Nothing tells them to use an item in a turn that allows no more. What was done before the blow is no help with it. (f1112) While she
waits on a word, a question put to somebody else who fights there is theirs."""
from types import SimpleNamespace as NS
from maren_day import HER, M, check, find, finish, fought, game, put, skin, to_wood, win
from npc import unasked
import simlib                                                                               # noqa: E402
from maren_day import stub                                                                 # noqa: E402
from engine import combat, facts, inventory, mentor, regard                                 # noqa: E402

notes = lambda got: [w for k, _, w in got if k == "note"]


def by_the_troll(name):
    g, ws = game(name)
    to_wood(ws), find(ws), win(ws), skin(ws)
    return g, ws


g, ws = by_the_troll("fight_notes_1110")
who = ws.mentor_record().label(ws.acting)
T = {i: unasked.fill(r["note"], {"who": who}) for i in ("her_troll_first", "her_troll_flask", "her_troll_held") for r in M["npc"]["knows"] if r["id"] == i}
due = lambda ws: set(mentor.notes(ws.player, regard.of(ws.mentor_record(), ws.acting), ws.mentor_record(), ws.world, ws.minutes, ws.combat.fighter_in(ws.acting)))
fought(ws, "I set my guard.", kind="defend")
ws.player.mentor["noted"] = []
got = fought(ws, "Maren, what do I do?", kind="talk", target=HER)
check("1. asked, she answers, and the game's word is under it", notes(got).count(T["her_troll_flask"]) == 1, notes(got))
got = fought(ws, "Maren, are you sure?", kind="talk", target=HER)
check("...once", T["her_troll_flask"] not in notes(got), notes(got))
ws.player.mentor["noted"] = []
ws.to_pack(inventory.make_good(M["hunt"]["potion"], 2), who=ws.acting)
fought(ws, "I drink a healing draught.", kind="item", item="healing draught")
check("2. with this turn's item used, nothing says to use another", "her_troll_flask" not in due(ws) and mentor.round_facts(*ws.combat.fighter_in(ws.acting), ws.player)["spent"], due(ws))
got = fought(ws, "Maren, what now?", kind="talk", target=HER)
check("...not under her answer either", T["her_troll_flask"] not in notes(got), notes(got))
fought(ws, "I set my guard.", kind="defend")
check("3. she has it held, with them in the way", ws.combat.fight.waits_on_word and [p.id for p in combat.in_the_way(ws.combat.fight)] == ["player"] and "her_troll_held" in due(ws), due(ws))
ws.player.mentor["noted"] = []
stub.a_NPCReply = lambda u, k: {"speech": "Now!", "intent": "small_talk", **({"they_are_clear": True} if "they_are_clear" in k["format"]["properties"] else {})}
got = fought(ws, "I'm clear, Maren!", kind="talk", target=HER)
check("...told that they are clear, she strikes, and nothing says that she cannot", T["her_troll_held"] not in notes(got) and ws.combat is None, (notes(got), ws.combat))
g.close()

# ---------------------------------------------------------------- what was done before the blow
g, ws = by_the_troll("fight_notes_1110b")
ws.to_pack(inventory.make_good(M["hunt"]["potion"], 2), who=ws.acting)
fought(ws, "I give Maren the healing draught.", kind="item", item="healing draught", buff_for=HER)
fight, me = ws.combat.fighter_in(ws.acting)
gave = [x for x in fight.facts if x.kind == "item" and x.on == combat.MENTOR]                 # (f1132) none: she was not hurt, and it is theirs yet
fought(ws, "I set my guard.", kind="defend")
fight, me = ws.combat.fighter_in(ws.acting)
got = mentor.drinks(fight, me)
check("4. a draught handed to her before the blow is no help with it", gave == [] and got == {"gave_draught": False, "drank_draught": False, "had_draught": False}, (gave, got))
check("...so she asks for the one that would be", "her_troll_flask" in due(ws), due(ws))

# ---------------------------------------------------------------- whom a question is put to
fought(ws, "I set my guard.", kind="defend")
hers = ws.combat.fight.mentor_ally
odly = NS(id="ally_odly", name="Odly Marsh")
scene = NS(fight=NS(mentor_ally=hers, allies=lambda: [hers, odly]), known_forms=lambda allies: {}, person_of=lambda a: "")
asks = lambda text, target="": type(ws.combat).asks_another(scene, NS(target=target), text)
check("5. a question that ends in another's name is theirs", asks("Are you hurt Odly?") and asks("Can you hold it, Odly Marsh?"))
check("...and one that the reading puts to them", asks("Are you hurt?", "ally_odly"))
check("...(f1122) whomever the reading has it said to it is said to, and only speaks of the other", not asks("How is Odly?", HER) and not asks("Can you see Odly?", HER) and not asks("How is Odly?") and asks("Are you hurt", "ally_odly"))
check("...one that only speaks of them, or to her, is not", not asks("Odly's clear!") and not asks("Can you hold it Maren?", HER) and not asks("I'm clear of Odly"))
g.close()
finish()
