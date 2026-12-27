"""(f1056) Whoever holds a fight's floor catches the characters in it, whatever the fight is (docs/design/87 f1056). The floor hung on
Combat.mentor, which also bars every way out, so no one could be caught in a fight they were free to leave. Now Combat.floor_holder
alone is the floor, and `mentor` alone bars the way out. The holder here is a ferryman of the test's own, in fights that are nothing
to do with the first hunt; then the same rule is held on her. Held:
1. a holder named, `mentor` false: a blow and a poison's tick are held for the character and for a second one, the line told naming
   whoever was caught; the fact names them and the holder; the recap names the holder as each of the two knows them, and a hand when
   the fight holds nothing for them; a hire beside them is not caught;
2. `mentor` and no holder: no floor, and no way out; a holder and no `mentor`: the floor, and the ways out open;
3. a holder who fights in it, under an ally's id or their own, catches while they stand: down, fled, yielded or off the field they
   catch no one, and up again they do; one who stands by has no health to lose;
4. in one action: one already caught stays caught to its end though the holder falls in it; one struck after the holder fell is not;
   and so through whole rounds, whoever acts first;
5. the floors keep their order: Orenna's Last Breath before the hand, Deathward after it, and Deathward is what is left once the
   holder is down; a trial of rank is decided by its own floor and no hand is told;
6. the row: a holder comes back with the fight and still catches; an older row, whose floor was `mentor`, is read as hers; an
   ordinary fight writes the row it wrote; the pane's words for it are checked at startup;
7. through the scene, a round at a time: a townsperson standing by catches the character, named in the recap by their look and, once
   the character has it, by their name; to a second character by what that one knows; they are told they hold it, another that they
   only speak; and the fight can be run from;
8. her: in the troll's fight she holds it as one of its fighters, and down she does not.
Run: python tools/sim/floor_1056_test.py"""
import io
import json
import random
import sys
from types import SimpleNamespace as NS
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 1056)
simlib.install(stub)
CHOICE = [{"kind": "defend"}]
stub.bot = NS(combat_choice=lambda: dict(CHOICE[0]))
stub.a_Narration = lambda u, k: {"text": "The fight goes on."}
SHOWN = simlib.quiet_console()
from engine import battlefield as bf                                                                 # noqa: E402
from engine import battlefield_builder as bb                                                         # noqa: E402
from engine import combat, facts, ground_words, mentor, regard, streams                              # noqa: E402
from engine import effects as fx                                                                     # noqa: E402
from engine.names import cap_first                                                                   # noqa: E402
from npc.models import NPC                                                                           # noqa: E402
from scenes import combat_scene as cs                                                                # noqa: E402
from services.fight import FightService, FightSpec, RoundIntent                                      # noqa: E402
sys.stdout = io.StringIO()                                # the stand-in's own prints

bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


HOLDER, NAME, LOOK = "ferry1056", "Odo Marr", "a stooped ferryman"
HAND = cap_first(ground_words.flat(ground_words.P).get("floor_unnamed", "(no words)"))
streams.begin(8, 1, "I fight.")


def fighter(fid, side, hp=10 ** 6, dmg=12, name=None, **kw):
    attrs = {a: 12 for a in combat.ATTRIBUTES}
    return combat.Fighter(id=fid, name=name or fid, side=side, level=5, attrs=attrs, hp=hp, max_hp=kw.pop("max_hp", hp),
                          stamina=10 ** 4, max_stamina=10 ** 4, mana=10 ** 4, max_mana=10 ** 4, weapon_damage=dmg,
                          weapon_attrs=["strength"], hold=2, **kw)


def fight(*fs, **kw):
    f = combat.Combat(fighters=list(fs), players=[x.id for x in fs if x.side == "player"], record=True, serial="fl", **kw)
    combat.ensure_field(f)
    f.opened = True
    return f


def two():
    """The character and a second one, each at five health of a hundred."""
    return (fighter("player", "player", hp=5, max_hp=100, name="Tamsin Reed"),
            fighter("second", "player", hp=5, max_hp=100, name="Oswin Hale"))


def wolf():
    return fighter("e1", "enemy", dmg=40, name="wolf 1", weapon_name="bite")


def ferryman(fid=f"ally_npc_{HOLDER}", hp=200):
    return fighter(fid, "ally", hp=hp, name=NAME)


def bite(f, att, x, seed=1):
    bf.engage(f, att, x)
    combat.apply_damage(f, att, x, 1.0, "attacks (bite)", random.Random(seed), reliable=True)


def poison(f, att, x, seed=1):
    combat.add_status(f, x, "poisoned", 3, att)
    fx.set_strength(x, "poisoned", [5000])
    combat.start_turn(x, f, random.Random(seed))


def caught(f, x) -> bool:
    return x.alive and x.hp == 1 and not f.over


def held_of(f, x):
    return facts.last(f, 0, "held", x)


# ---- 1. a holder named, in a fight that is not hers: the character, and a second one
KNOWN = {"player": {HOLDER: NAME}, "second": {HOLDER: LOOK}}
for harm, word in ((bite, "The blow"), (poison, "The poison")):
    for i, (who, told) in enumerate((("the character", f"should have ended you, but {NAME}'s hand is there before the fall"),
                                     ("a second character", f"should have ended Oswin Hale, but {LOOK}'s hand is there before the fall"))):
        p, q = two()
        w = wolf()
        f = fight(p, q, w, floor_holder=HOLDER, known_as=KNOWN)
        x, other = (p, q) if i == 0 else (q, p)
        harm(f, w, x)
        check(f"1. {word.lower()} that would end {who} is held, and the fight goes on", caught(f, x) and simlib.floor_held(f) == 1 and other.hp == 5,
              (x.hp, x.alive, simlib.floor_held(f), f.over))
        check("...the line told names whoever was caught", [s for s in f.story if "before the fall" in s] == [f"{word} {told}"], f.story)
        held = held_of(f, x)
        check("...its fact names the one caught and the holder, beside the striker and what it took", held is not None
              and (held.on, held.by, held.what, held.figures.get("holder"), held.figures.get("hp")) == (x.id, w.id, "mentor_floor", HOLDER, -4),
              held)

for i, (known, label) in enumerate(((KNOWN, NAME), (KNOWN, "A stooped ferryman"), ({}, HAND))):
    for hp, line in ((5, f"{label} blocks the rest."), (1, f"{label} knocks the wolf's bite aside.")):
        p, q = two()
        w = wolf()
        x = q if i == 1 else p
        x.hp = hp
        f = fight(p, q, w, floor_holder=HOLDER, known_as=known)
        bite(f, w, x)
        got = [r["line"] for r in facts.recap(f, f.round) if r["kind"] == "blow"]
        check(f"...the recap at {hp} health names the holder as that character knows them: {label!r}", len(got) == 1 and got[0].endswith(line), got)

p, q = two()
w, hire = wolf(), fighter("ally_bram", "ally", hp=5, max_hp=100, name="Bram Voss")
f = fight(p, q, hire, w, floor_holder=HOLDER)
bite(f, w, hire)
check("...a hire beside them is not caught: they fall as in any fight", not hire.alive and simlib.floor_held(f) == 0, (hire.hp, f.story))

# ---- 2. the two things `mentor` was, parted
p, q = two()
w = wolf()
f = fight(p, q, w, mentor=True)
bite(f, w, p)
check("2. `mentor` and no holder: no floor, so the blow ends the character", not p.alive and simlib.floor_held(f) == 0, (p.hp, f.story))
check("...and still no way out", combat.way_barred(f, "flee") and combat.way_barred(f, "talk"))
f = fight(*two(), wolf(), floor_holder=HOLDER)
check("...a holder and no `mentor`: the ways out are open", not combat.way_barred(f, "flee") and not combat.way_barred(f, "talk"))

# ---- 3. a holder who fights in it catches while they stand
OUT = {"down": lambda f, o: setattr(o, "hp", 0), **{how: lambda f, o, how=how: combat.leave(f, o, how) for how in combat.LEAVINGS}}
for fid in (f"ally_npc_{HOLDER}", HOLDER):
    p, q = two()
    w, odo = wolf(), ferryman(fid)
    f = fight(p, q, odo, w, floor_holder=HOLDER)
    bite(f, w, p)
    check(f"3. a holder fighting beside them as {fid}: the character is caught", caught(f, p) and combat.holds_floor(f, HOLDER), (p.hp, f.story))
    for state, leaves in OUT.items():
        p, q = two()
        w, odo = wolf(), ferryman(fid)
        f = fight(p, q, odo, w, floor_holder=HOLDER)
        leaves(f, odo)
        bite(f, w, p)
        check(f"...{state}, they catch no one", not p.alive and simlib.floor_held(f) == 0 and not combat.holds_floor(f, HOLDER), (p.hp, simlib.floor_held(f), f.story))
p, q = two()
w, odo = wolf(), ferryman()
f = fight(p, q, odo, w, floor_holder=HOLDER)
odo.hp = 0
off = combat.holds_floor(f, HOLDER)
odo.hp = 50
bite(f, w, p)
check("...up again, they do", not off and caught(f, p), (off, p.hp))


# ---- 4. inside one action
@combat.one_action
def in_one_action(f, att, *struck):
    for x in struck:
        combat.apply_damage(f, att, x, 1.0, "sweeps on into", random.Random(1), reliable=True)


p, q = two()
w, odo = wolf(), ferryman(hp=1)
f = fight(p, q, odo, w, floor_holder=HOLDER)
in_one_action(f, w, p, odo, p, q)
check("4. one action that reaches the character, fells the holder and comes back: the one caught stays caught to its end",
      caught(f, p) and not odo.alive, (p.hp, odo.hp, f.story))
check("...and the second character, struck after the holder fell, is not caught", not q.alive and simlib.floor_held(f) == 1, (q.hp, f.story))
in_one_action(f, w, p)
check("...nor is the first in the next action", not p.alive, (p.hp, f.story))
held_up = fell_after = 0
wrong = []
for seed in range(40):                                    # whole rounds, everyone in their order: the facts say what came first
    p, q = two()
    odo = ferryman(hp=400)
    f = fight(p, q, odo, *(fighter(f"e{i}", "enemy", dmg=30, name=f"wolf {i}", weapon_name="bite") for i in (1, 2, 3)), floor_holder=HOLDER)
    up, rng = True, random.Random(seed)
    while not f.over and f.round < 40:
        combat.finish_round(f, rng)
    for x in f.facts:
        up = up and not (x.kind == "fall" and x.on == odo.id)
        caught_now, falls = x.kind == "held" and x.what == "mentor_floor", x.kind == "fall" and x.on in (p.id, q.id)
        held_up, fell_after = held_up + caught_now, fell_after + falls
        if caught_now and not up or falls and up:
            wrong.append((seed, x.n, x.kind, x.on))
check("...nor, over forty fights played round by round, does a character fall while the holder stands, or a hand catch one once they are down",
      not wrong and held_up and fell_after, (wrong[:5], held_up, fell_after))

# ---- 5. the floors' order, and a trial of rank
for state, (hp, breath, ward, saved) in {"standing": (100, False, False, 0), "down": (100, False, False, 0)}.items():
    p, q = two()
    w, odo = wolf(), ferryman()
    p.breath = True
    p.legendary["deathward"] = 10
    f = fight(p, q, odo, w, floor_holder=HOLDER)
    odo.hp = 200 if state == "standing" else 0
    bite(f, w, p)
    check(f"5. Orenna's Last Breath comes before the hand (the holder {state})", (p.hp, p.breath, p.deathward_used, simlib.floor_held(f)) == (hp, breath, ward, saved),
          (p.hp, p.breath, p.deathward_used, simlib.floor_held(f)))
    p.hp = 5
    bite(f, w, p, seed=2)
    want = (1, False, 1) if state == "standing" else (11, True, 0)
    check("...then the hand, with Deathward kept" if state == "standing" else "...then Deathward is what is left",
          (p.hp, p.deathward_used, simlib.floor_held(f)) == want, (p.hp, p.deathward_used, simlib.floor_held(f), f.story))
p, _ = two()
w = wolf()
f = fight(p, w, duel=True, no_rewards=True, floor_holder=HOLDER)
bite(f, w, p)
held = held_of(f, p)
check("...a trial of rank: its own floor decides it, and no hand is told or counted", p.hp == 1 and f.over == "defeat" and simlib.floor_held(f) == 0
      and held.what == "duel_floor" and "holder" not in held.figures and not any("a hand" in s for s in f.story), (p.hp, f.over, held, f.story))

# ---- 6. the row, and the words at startup
f = fight(*two(), wolf(), floor_holder=HOLDER)
back, _c, why = FightService.resume(FightService.row(f, "wolf"))
bite(back, back.get("e1"), back.player)
check("6. a holder comes back with the fight, and still catches", back.floor_holder == HOLDER and not back.mentor and caught(back, back.player),
      (why, back and back.player.hp))
old = json.loads(FightService.row(fight(*two(), wolf(), mentor=True), "wolf"))
back, _c, why = FightService.resume(json.dumps(old))
bite(back, back.get("e1"), back.player)
check("...an older row, whose floor was `mentor`: read as hers, and it holds", "floor_holder" not in old["fight"]
      and back.floor_holder == mentor.M["npc"]["id"] and caught(back, back.player), (why, back and (back.floor_holder, back.player.hp)))
plain = json.loads(FightService.row(fight(*two(), wolf()), "wolf"))["fight"]
check("...a fight no one holds: its row says nothing of it", "floor_holder" not in plain and "known_as" not in plain, sorted(plain))
words = dict(ground_words.P)
words.pop("floor_unnamed", None)
check("...the words for a holder nobody can name are checked at startup", not ground_words.problems() and any("floor_unnamed" in x for x in ground_words.problems(words)),
      ground_words.problems(words))


# ---- 7. through the scene: a townsperson standing by, and a second character
def person(w, nid, name, look):
    n = NPC(id=nid, name=name, people="human", role="guild_clerk", location=w.player.location, epithet=look, trust=50)
    w.store.save_npc(n)
    return n


g = simlib.campaign("floor1056", cls="warrior", seed=1056, location="guild_house")
w = g.scene
w.narrate = lambda e, t="": None
w.enter("guild_house")
odo, brin = person(w, HOLDER, NAME, LOOK), person(w, "brin1056", "Brin Hale", "a tall woman")
w.present, w.residents = [odo, brin], [odo, brin]
beast = w.world.bestiary["wolf"]
foes = [combat.fighter_from_creature(beast, 1, "normal", f"e{i}", f"wolf {i}", "near") for i in (1, 2)]
for e in foes:
    e.hp = e.max_hp = 10 ** 5
    e.weapon_damage *= 50
    e.behaviors["fearless"] = 1


def named(fight):
    fight.floor_holder = HOLDER


made, _ = cs.service_of(w, random.Random(7)).begin(FightSpec(creature=beast, enemies=foes, battlefield=bb.duel_ground(), place="the test ground",
                                                             prepare=named))
w.combat = cs.CombatScene(w, made, beast.name)
w.combat.show()
w.store.save_combat(w.combat.to_json())


def held_lines(label, who="", most=12):
    """Rounds of a guard, typed, until the hand has been needed in one: that round's recap lines that name the holder."""
    for _ in range(most):
        if w.combat is None or w.combat.fight.over:
            return []
        f = w.combat.fight
        x = f.get(who or "player")
        x.hp, n = 9, f.fact_seq
        w.combat.turn("I set my guard")
        got = [y.line for y in facts.since(f, n) if y.kind == "blow" and y.on == x.id and (y.line.endswith("blocks the rest.") or y.line.endswith("aside."))]
        if got and x.alive:
            return got
    return []


got = held_lines(LOOK)
f = w.combat.fight if w.combat else made
check("7. a townsperson standing by catches the character, round after round", w.combat is not None and simlib.floor_held(f) > 0 and f.player.alive and not f.mentor,
      (f.over, simlib.floor_held(f), f.player.hp))
check("...named in the recap by their look, to one who was never given the name", got and all("A stooped ferryman" in x and NAME not in x for x in got), got)
regard.own(odo, w.acting).name_known = True
w.store.save_npc(odo)
got = held_lines(NAME)
check("...by their name, once the character has it", got and all(NAME in x for x in got), got)
check("...they hold the floor and the one beside them only speaks", w.combat is not None and w.combat.part_of(odo.id, odo.name) == "floor"
      and w.combat.part_of(brin.id, brin.name) == "only_speak")
check("...and the pane does not say the fight cannot be run from", w.combat is not None and not w.combat.pane_data().get("no_flight"))
second = simlib.stood_beside(w, "second")
second.character.name = "Oswin Hale"
if w.combat is not None:
    two_ = combat.fighter_from_character(second.character, "second")
    combat.enters(f, two_)
    f.players.append("second")
    svc = cs.service_of(w, random.Random(5))
    svc.characters = [w.player.character, second.character]
    svc.round(f, RoundIntent(kind="defend", words="I set my guard"))
check("...to a second character, who was never given it, by the look; to the first by the name", (f.known_as.get("second") or {}).get(HOLDER) == LOOK
      and (f.known_as.get("player") or {}).get(HOLDER) == NAME, f.known_as)
del w.player_of
g.close()

# ---- 8. her: the troll's fight, where she is one of the fighters
for state in ("standing", "down"):
    p, _ = two()
    her, troll = mentor.maren_fighter(), mentor.troll_fighter("engaged")
    f = fight(p, her, troll, mentor=True, mentor_troll=True, mentor_ally=her, floor_holder=mentor.M["npc"]["id"])
    if state == "down":
        f.mentor_ally.hp = 0
    bite(f, troll, p)
    check(f"8. the troll's fight, her {state}: the character is {'caught' if state == 'standing' else 'not caught'}", p.alive is (state == "standing")
          and combat.holds_floor(f, mentor.M["npc"]["id"]) is (state == "standing"), (p.hp, f.story))

if bad:
    print(f"\n{len(bad)} FAILED", file=sys.__stdout__)
    sys.exit(1)
print("\nall passed", file=sys.__stdout__)
