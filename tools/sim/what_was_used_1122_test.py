"""(f1122) In a fight: what was used out of the pack is not called a draught when it was none; a question to an ally is that ally's to answer while she
has the troll held, whom the reader names coming first; who fell back once is out of her way however long she holds it, and each is told of
themselves."""
from types import SimpleNamespace as NS
from maren_day import HER, M, POTION, WOOD, check, find, finish, fought, game, line, put, skin, to_wood, win
from engine import combat, facts, inventory, mentor, regard
from npc.models import NPC


def by_the_troll(name):
    g, ws = game(name)
    to_wood(ws), find(ws), win(ws), skin(ws)
    return g, ws


g, ws = by_the_troll("what_was_used_1122")
other = next(k for k, v in inventory.GOODS.items() if k != POTION and "stamina" in v.name.lower() and "draught" in v.name.lower() or k == "bandage")
ws.to_pack(inventory.make_good(other, 2), who=ws.acting)
fought(ws, "I set my guard.", kind="defend")
fought(ws, f"I use the {inventory.GOODS[other].name}.", kind="item", item=inventory.GOODS[other].name)
fight, me = ws.combat.fighter_in(ws.acting)
got = mentor.round_facts(fight, me, ws.player)
rows = " ".join(t for _, t in mentor.knows("What now?", ws.player, regard.of(ws.mentor_record(), ws.acting), ws.mentor_record(), ws.world, ws.minutes, beside=(fight, me)).rows)
check(f"1. {other} used: the turn's item is, and no draught of hers was drunk", got["spent"] and not got["drank_draught"] and not got["had_draught"], got)
check("...and she is not told that one was", "used something out of your pack" in rows and "got a draught down" not in rows, rows[-500:])
texts = [r["text"] for r in M["npc"]["knows"] if (r.get("when") or {}).get("spent") is True]
check("...in any fight", len(texts) == 2 and not any("down you" in t or "down yourself" in t for t in texts), texts)

# ---------------------------------------------------------------- somebody else beside them
odo = NPC(id="odo1122", name="Odo Fenn", people="human", role="guard", location=WOOD, traits=[], trust=50)
with ws.operation("test", ""):
    ws.store.save_npc(odo)
    ws.present.append(odo)
    ws.combat.fight.fighters.append(combat.Fighter(id=odo.id, name=odo.name, side="ally", level=5, attrs={a: 12 for a in combat.ATTRIBUTES}, hp=900, max_hp=900, stamina=100, max_stamina=100,
                                                   mana=10, max_mana=10, weapon_damage=5, weapon_attrs=["strength"], hold=2))
    ws.store.save_combat(ws.combat.to_json())
fought(ws, "I set my guard.", kind="defend")
f = ws.combat.fight
assert f.waits_on_word, f.mentor_phase
ANSWERED, real_talk = [], type(ws).on_talk
type(ws).on_talk = lambda self, intent, text, *a, **k: ANSWERED.append(intent.target)


def said(text, target=""):
    n, was = len(ANSWERED), ws.combat.fight.round
    fought(ws, text, kind="talk", target=target)
    return ANSWERED[n:], ws.combat.fight.round - was


for text, target, whom in (("Can you hold it Odo?", odo.id, odo.id), ("Are you hurt?", odo.id, odo.id), ("Are you hurt", odo.id, odo.id), ("Are you hurt Odo?", "", odo.id), ("Can you hold it, Odo?", "", odo.id),
                           ("How is Odo?", f.mentor_ally.id, HER), ("Can you see Odo?", f.mentor_ally.id, HER), ("Can you hold it?", f.mentor_ally.id, HER), ("What now?", "", HER)):
    got = said(text, target)
    check(f"2. she has it held: {text!r}, read as said to {target or 'nobody'}: {whom}", got == ([whom], 0), got)
type(ws).on_talk = real_talk

# ---------------------------------------------------------------- who is out of the way
f = ws.combat.fight
me = f.player
second = combat.Fighter(id="vessa", name="Vessa", side="player", level=1, attrs={a: 12 for a in combat.ATTRIBUTES}, hp=90, max_hp=90, stamina=100, max_stamina=100, mana=10, max_mana=10, weapon_damage=5, weapon_attrs=["strength"], hold=2)
second.zone_id = me.zone_id = f.mentor_ally.zone_id
f.fighters.append(second)
f.players = [me.id, second.id]
from engine import battlefield as bf
bf.release(f, me)
facts.write(f, "move", me, None, "fell_back")
for x in f.enemies():
    bf.release(f, x)
bf.engage(f, f.mentor_ally, f.enemies()[0])
free = [p.id for p in combat.in_the_way(f)]
facts.write(f, "turn_lost", f.mentor_ally, f.enemies()[0], "lost", why="holding", line="held")
check("3. one fell back and one did not", free == ["vessa"], free)
check("...and so it is another round on, with her still holding it", [p.id for p in combat.in_the_way(f)] == ["vessa"], [p.id for p in combat.in_the_way(f)])
g.close()
finish()
