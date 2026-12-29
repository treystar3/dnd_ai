"""(c1145) A staged impact and its damage marker describe the same blow, including after reopening."""
import random
import sys
sys.path.insert(0, "tools/sim")
from maren_day import ASKED, M, check, find, finish, fought, game, opened, skin, to_wood, win
from engine import combat


g, ws = game("impact_c1145")
to_wood(ws)
find(ws)
win(ws)
skin(ws)
g.close()
g, ws = opened("impact_c1145")
f = ws.combat.fight
hp, start = f.mentor_ally.hp, len(ASKED)
fought(ws, "attack the troll", kind="attack", target=f.enemies()[0].id)
f = ws.combat.fight
request = next(r.text for r in ASKED[start:] if r.title == "Narration" and "EVENTS:" in r.text)
hits = [h for h in f.hits if h["att"] == "troll"]
hurt, = [h for h in hits if h["outcome"] in ("hit", "crit", "graze")]
miss, = [h for h in hits if h["outcome"] == "miss"]
line = M["troll_combat"]["hurt_narrate"]
marker = f"[{hurt['tag']}]"
check("one charge against the protector and one matching fact",
      hurt["dfn"] == f.mentor_ally.name and hurt["final"] == round(hp - f.mentor_ally.hp) > 0
      and sum(x.ref == hurt["id"] and x.kind == "blow" for x in f.facts) == 1, hits)
check("one account of the impact, with that hit's figure, reaches the round writer",
      request.count(line) == request.count(marker) == 1 and any(line in s and marker in s and "bite" not in s for s in request.splitlines())
      and len(f.story) == len(f.hits), f.story)
check("the supplied sentence and the damage description are distinct parts of one event",
      any(s.startswith(line + " (") and s.endswith(") " + marker) for s in f.story), f.story)
check("the unrelated miss has its own figure", any("misses" in s and f"[{miss['tag']}]" in s for s in request.splitlines()), f.story)

# A second protector and a second real hit by the same attacker must retain both accounts.
bear, ferryman = f.enemies()[0], f.mentor_ally
bear.name, bear.weapon_name, ferryman.name = "bear", "claws", "Odo Marr"
f.mentor_hurt_line = "Odo catches the bear's paw on his shield."
f.mentor_phase, f.story, f.hits = 0, [], []
combat.mentor_script(f, random.Random(9))
bear.always_miss = False
combat.apply_damage(f, bear, ferryman, 0.1, "swipes", random.Random(10), reliable=True)
check("the ferryman takes two real blows in order, with the bear's usual attack only on the second",
      len(f.hits) == len(f.story) == 2 and f.mentor_hurt_line in f.story[0] and "[h1]" in f.story[0]
      and "claws" in f.story[1] and "[h2]" in f.story[1], f.story)
ferryman.hp = ferryman.max_hp
f.story, f.hits, f.mentor_phase, f.mentor_hurt_line = [], [], 0, ""
combat.mentor_script(f, random.Random(11))
check("without authored staging the same event identifies the person who took the blow",
      len(f.story) == 1 and "Odo Marr" in f.story[0] and "not on you" in f.story[0] and "[h1]" in f.story[0], f.story)
g.close()
finish()
