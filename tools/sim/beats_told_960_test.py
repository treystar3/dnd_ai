"""(f960) A beat the fight has told is told again as a recurrence (docs/play/2026-11-22_blind_two_hours.md:100: "the 'Maren grabs you
just before you fall' paragraph repeated 6 turns in a row"). The mentor's floor told its full sentence every round it held, the narrator
must tell every event, and the fight's `shown` list keeps scenery, never beats. Now engine/combat.py tell takes a beat (a kind and who it
is about), the fight counts each on its own row (Combat.beats, beside `shown`), and the second telling on is handed to the narrator in
the words of data/rules/combat.yaml recurrence: how many times it has happened, and to tell what is different this time.
Held here, for the class and not the mentor alone: the mentor's floor; Deathless (another floor); a frightened foe hanging back (a lost
turn, no floor at all); the first telling of each word for word as before; the count kept apart for two players in one fight (doc 45
rule 8); a blow's marker kept once, at the end; the store's cap; the row as it was for a fight with no beat, and an old row read with
none; a round that rolls back taking its count with it; the form in data, checked at startup, with no dash.
Run: python tools/sim/beats_told_960_test.py"""
import json
import random
import re
import sys
sys.path.insert(0, ".")
sys.path.insert(0, "tools")
import simlib
stub = simlib.Stub("warrior", 3)
simlib.install(stub)
SHOWN = simlib.quiet_console()
from engine import battlefield as bf
from engine import combat, data_check, streams
from llm.gateway import LLMError
from scenes import combat_scene as cs
from services.fight import FightService
from ui import console

bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


R = combat.RULES.get("recurrence") or {}
check("the recurrence's words are in data (combat.yaml recurrence: keep, form, times)",
      isinstance(R.get("keep"), int) and "{event}" in str(R.get("form", "")) and "{times}" in str(R.get("form", "")), R)
check("...checked at startup, and the form has no dash", hasattr(data_check, "recurrence_problems")
      and data_check.recurrence_problems() == [] and not re.search(r"[-–—]", str(R.get("form", ""))),
      getattr(data_check, "recurrence_problems", lambda: "no check")())
if hasattr(data_check, "recurrence_problems"):
    for name, broken in (("no {event}", dict(R, form="this has happened {times}")),
                         ("a dash", dict(R, form=str(R.get("form", "")) + " - again")),
                         ("no cap", dict(R, keep=0)),
                         ("no word for twice", dict(R, times={1: "once"}))):
        check(f"...and refuses a form with {name}", data_check.recurrence_problems(broken) != [], broken)


def fighter(fid, side, hp=10 ** 6, dmg=12, name=None, **kw):
    attrs = {a: 12 for a in combat.ATTRIBUTES}
    return combat.Fighter(id=fid, name=name or fid, side=side, level=5, attrs=attrs, hp=hp, max_hp=kw.pop("max_hp", hp),
                          stamina=10 ** 4, max_stamina=10 ** 4, mana=10 ** 4, max_mana=10 ** 4, weapon_damage=dmg,
                          weapon_attrs=["strength"], hold=2, **kw)


def fight(*fs, **kw):
    f = combat.Combat(fighters=list(fs), record=True, serial="bt", **kw)
    combat.ensure_field(f)
    f.opened = True
    return f


def times(n: int) -> str:
    T = R.get("times") or {}
    return str(T.get(n) or str(T.get("more", "{n} times")).format(n=n))


def told(f, words: str) -> list[str]:
    return [s for s in f.story if words in s]


def recurring(event: str, n: int) -> str:
    """What the narrator is handed when this event has happened n times before in this fight."""
    out = str(R.get("form", "")).format(event=event.rstrip(". "), times=times(n))
    return out[:1].upper() + out[1:] if out else "(no recurrence form in data)"


def holds(name, f, strike, words, first_ok):
    """Strike until the floor (or the beat) has been told three times; check the first word for word, the rest as recurrences."""
    for _ in range(40):
        if len(told(f, words)) >= 3:
            break
        strike()
        f.round += 1
    got = told(f, words)
    check(f"{name}: told three times in one fight", len(got) >= 3, f.story)
    if len(got) < 3:
        return got
    check(f"{name}: the first telling is the event as it always was, word for word", first_ok(got[0]) and got[0] == told_plain(got[0]),
          got[0])
    check(f"{name}: the second says it has happened once and asks what is different, with no length asked and no reader named",
          got[1] == recurring(got[0], 1) and not re.search(r"clause|sentence|player", got[1][len(got[0]):]), (got[1], recurring(got[0], 1)))
    check(f"{name}: the third says twice", got[2] == recurring(got[0], 2), (got[2], recurring(got[0], 2)))
    check(f"{name}: no telling carries a dash", not any(re.search(r"\s[-–—]\s", s) for s in got), got)
    return got


def told_plain(s: str) -> str:
    """An event with none of the recurrence's own words: its first telling."""
    form = str(R.get("form", "{event}"))
    tail = form.split("{event}", 1)[1].split("{times}", 1)[0] if "{event}" in form else ""
    return s if not tail.strip() or tail.strip() not in s else ""


streams.begin(9, 1, "I fight.")

# ---- 1. the mentor's floor, held round after round on the one player
p = fighter("player", "player", hp=1, max_hp=100, name="Tamsin Reed")
wolf = fighter("e1", "enemy", dmg=40, name="wolf 1", weapon_name="bite")
f = fight(p, wolf, mentor=True)
bf.engage(f, wolf, p)
dice = random.Random(4)
holds("the mentor's floor", f, lambda: combat.apply_damage(f, wolf, p, 1.0, "attacks (bite)", dice), "a hand catches you before you fall",
      lambda s: s.endswith("should have ended you, but a hand catches you before you fall"))
check("...the floor held every time, as before: the player stands at 1", p.hp == 1 and f.mentor_saved >= 3, (p.hp, f.mentor_saved))
check("...counted on the fight under the floor's kind and the fighter held", getattr(f, "beats", {}).get("mentor_floor:player", 0) >= 3,
      getattr(f, "beats", None))

# ---- 2. another floor: Deathless
me = fighter("player", "player", dmg=400, name="Tamsin Reed")
mark = fighter("e1", "enemy", hp=5, max_hp=100, name="the mark")
mark.legendary["deathless"] = 1
f2 = fight(me, mark)
bf.engage(f2, me, mark)
dice = random.Random(5)
holds("Deathless", f2, lambda: combat.apply_damage(f2, me, mark, 1.0, "strikes", dice), "held on the threshold and will not fall",
      lambda s: s.endswith("is held on the threshold and will not fall"))
check("...counted as Deathless's, on the mark", getattr(f2, "beats", {}).get("deathless:e1", 0) >= 3, getattr(f2, "beats", None))

# ---- 3. no floor at all: a frightened foe hangs back, a turn lost in the same words each round
me = fighter("player", "player", name="Tamsin Reed")
shy = fighter("e1", "enemy", name="the jackal")
f3 = fight(me, shy)
combat.add_status(f3, shy, "frightened", 9)
dice = random.Random(6)
holds("a frightened foe", f3, lambda: combat.enemy_turn(f3, shy, dice), "hangs back, afraid to come closer",
      lambda s: s == "The jackal hangs back, afraid to come closer")

# ---- 4. two players in one fight: each one's floor is counted apart (doc 45 rule 8)
a = fighter("pa", "player", hp=1, max_hp=100, name="Tamsin Reed")
b = fighter("pb", "player", hp=1, max_hp=100, name="Oren Vale")
wolf = fighter("e1", "enemy", dmg=40, name="wolf 1", weapon_name="bite")
f4 = fight(a, b, wolf, mentor=True, players=["pa", "pb"])
bf.engage(f4, wolf, a)
dice = random.Random(7)
words = "a hand catches you before you fall"
for _ in range(40):
    if len(told(f4, words)) >= 2:
        break
    combat.apply_damage(f4, wolf, a, 1.0, "attacks (bite)", dice)
for _ in range(40):
    if len(told(f4, words)) >= 3:
        break
    combat.apply_damage(f4, wolf, b, 1.0, "attacks (bite)", dice)
got = told(f4, words)
check("one player held twice, then another once: the other's first is told as a first", len(got) == 3 and got[2] == told_plain(got[2])
      and got[1] != told_plain(got[1]), got)
check("...each counted under their own id", getattr(f4, "beats", {}) .get("mentor_floor:pa") == 2 and f4.beats.get("mentor_floor:pb") == 1,
      getattr(f4, "beats", None))

# ---- 5. a blow's marker stays once, at the end
f5 = fight(fighter("player", "player"), fighter("e1", "enemy"))
for _ in range(3):
    try:
        combat.tell(f5, "the jackal lunges at you", {"tag": "h3"}, beat="lunge:e1")
    except TypeError as e:
        check("tell takes a beat", False, e)
        break
check("a keyed event with a blow's marker: the recurrence keeps the marker once, as the last thing", len(f5.story) == 3
      and all(s.count("[h3]") == 1 and s.endswith(" [h3]") for s in f5.story) and f5.story[1] != f5.story[0], f5.story)

# ---- 6. the store's cap: a fight that tells a great many beats keeps at most `keep`
f6 = fight(fighter("player", "player"), fighter("e1", "enemy"))
keep = R.get("keep") or 0
try:
    for i in range(3 * max(keep, 10)):
        combat.tell(f6, f"the thing {i} happens", beat=f"thing:{i}")
    check("the fight's count of beats holds its cap", 0 < len(f6.beats) <= keep and "thing:0" not in f6.beats, len(f6.beats))
except TypeError as e:
    check("the fight's count of beats holds its cap", False, e)

# ---- 7. the row: as it was for a fight with no beat; an old row reads with none; the count rides the row
plain = fight(fighter("player", "player"), fighter("e1", "enemy"))
row = json.loads(FightService.row(plain, "jackal"))["fight"]
check("a fight that told no beat writes the row it wrote before (no beats in it)", "beats" not in row, sorted(row))
row = json.loads(FightService.row(f, "wolf"))["fight"]
check("a fight that told one writes its count in the row", row.get("beats", {}).get("mentor_floor:player", 0) >= 3, row.get("beats"))
row.pop("beats", None)
back, _, why = FightService.resume(json.dumps({"creature": "wolf", "fight": row}))
check("a row from before f960 reads, with no beat counted", back is not None and getattr(back, "beats", None) == {}, why)
back, _, why = FightService.resume(FightService.row(f, "wolf"))
check("...and a row with them reads them back", back is not None and getattr(back, "beats", {}) == getattr(f, "beats", None), why)

# ---- 8. a round that rolls back takes its count with it (the scene, the turn, the row)
NAME = "beats_960"
game = simlib.campaign(NAME, cls="warrior", seed=3, location="south_fields")
ws, store = game.scene, game.store
ws.enter("south_fields")
console.put("combat_state", lambda data: False)
console.put("combat_panel", lambda lines: None)


def saved():
    raw = store.load_combat()
    return (json.loads(raw)["fight"].get("beats") or {}) if raw else None


creature = ws.world.bestiary["awakened_shrub"]                   # fearless: it never bolts or yields, so the fight lasts
foe = combat.fighter_from_creature(creature, 1, "normal", "e1", "awakened shrub", "near")
foe.hp, foe.max_hp, foe.armor = 1, 600, 0
foe.legendary["deathless"] = 1                                   # every blow that lands is held, and told
ws.wildlife = (creature, [foe])
stub.plan = [{"kind": "attack", "target": "awakened shrub"}]
ws.turn("I attack the shrub.")
stub.plan = None
stub.a_CombatIntent = lambda u, k: {"kind": "attack", "target": "e1"}
for _ in range(12):                                               # until a round has told the floor at least once
    if ws.combat is None or getattr(ws.combat.fight, "beats", {}).get("deathless:e1"):
        break
    ws.turn("I strike at the shrub.")
n0 = getattr(ws.combat.fight, "beats", {}).get("deathless:e1", 0) if ws.combat else 0
check("(the scene's fight has told Deathless and saved its count)", n0 >= 1 and (saved() or {}).get("deathless:e1") == n0, (n0, saved()))
real_narrate = cs.CombatScene.narrate_round
MOVED = []


def narrate_round(self, text):
    MOVED.append(getattr(self.fight, "beats", {}).get("deathless:e1", 0))
    if MOVED[-1] > n0:
        raise LLMError("the model failed")                       # inside the round's operation: the round rolls back
    return real_narrate(self, text)


cs.CombatScene.narrate_round = narrate_round
for _ in range(12):                                               # until a round that told the floor again has failed
    stood = ws.turn("I strike at the shrub.")
    if MOVED and MOVED[-1] > n0 or ws.combat is None:
        break
    n0 = getattr(ws.combat.fight, "beats", {}).get("deathless:e1", 0)
cs.CombatScene.narrate_round = real_narrate
check("a round that told it again and rolled back takes its count with it: the fight and the row as the last round left them",
      MOVED and MOVED[-1] > n0 and stood is False and ws.combat is not None and getattr(ws.combat.fight, "beats", {}).get("deathless:e1") == n0
      and (saved() or {}).get("deathless:e1") == n0, (MOVED, n0, ws.combat and getattr(ws.combat.fight, "beats", None), saved()))
ASKED = []
stub.a_Narration = lambda u, k: (ASKED.append(u) or {"text": "The shrub shudders and holds."})
for _ in range(12):                                               # the same round again, standing: the narrator is handed the recurrence
    before = getattr(ws.combat.fight, "beats", {}).get("deathless:e1", 0) if ws.combat else 0
    ASKED.clear()
    stood = ws.turn("I strike at the shrub.")
    if ws.combat is None or getattr(ws.combat.fight, "beats", {}).get("deathless:e1", 0) > before:
        break
ev = [line for u in ASKED for line in u.split("\n") if "held on the threshold" in line]
check("...and taken again it stands, and the narrator's EVENTS carry the floor in the recurrence's words, with how often it was read",
      stood is True and ev and all(str(R["form"]).split("{event}")[1].split("{times}")[0] + times(before) in line for line in ev) and (saved() or {}).get("deathless:e1") == before + 1,
      (stood, before, ev, saved()))
game.close()

print(file=sys.__stdout__)
print("ALL PASS" if not bad else f"{len(bad)} FAILED", file=sys.__stdout__)
sys.exit(1 if bad else 0)
