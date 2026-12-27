"""(f1056) What someone watching a fight can see a fighter do (engine/noticing.py, docs/design/87), read from the fight's own record. The
class is any fight and any fighter of it, by id: here a character, a second one in the same fight, a hire and a bandit; a blade, a bow
and spells; nobody in it is a mentor. The fights are played by their own rules, by the fight service's rounds (or the same turns taken
by hand, when two characters act in one), each on a seeded die: a case names its rounds, and the first die on which its strikes land and
it comes out as the case asks is the one read. A fact is written by hand only for a share of health to the point, and changed by hand only
for many bites by one foe. Held:
1. a grid of fights, every round, every fighter: split, open, first_down and unused are what the blows' workings (Combat.hits) and how
   each one stands say, read here without the record; each is met true, and met one short of its number; and so is each whole fight's
   review;
2. each by itself, true and then one short of it: a floor that held and how often in all, low health with something to drink, the first
   foe down, going from one to the next, an ability left unused, never guarding;
3. what brought the first one down is the ability that did it, however late (a carried blow, a counter, a poison, a curse), a hire's by its
   name; a plain blow is one whatever they did before it; never thorns, never another's kill; every label the engine gives a blow is known;
4. two characters in one fight are each noticed by what they did, and so is a bandit;
5. review: floors, guards, abilities used, the first kill, who was spared, how badly hurt, a draught drunk in time and not at full
   health; over one fight and over several;
6. a record trimmed for length raises nothing, and says "never" of no one once its beginning is gone;
7. watching changes nothing, a fight read back from its row reads the same, and the module is pure;
8. the numbers are data/rules/noticing.yaml's; the startup check refuses a missing, an unknown and a senseless one.
Run: python tools/sim/noticing_1056_test.py"""
import ast
import functools
import json
import random
import sys
from collections import Counter
from pathlib import Path
from types import SimpleNamespace as NS
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 1056)
simlib.install(stub)
simlib.quiet_console()
from engine import battlefield as bf                                                                 # noqa: E402
from engine import battlefield_builder as bb                                                         # noqa: E402
from engine import combat as C                                                                       # noqa: E402
from engine import arcs, bosses, data_check, facts, inventory, noticing, party                       # noqa: E402
from scenes import combat_scene as cs                                                                # noqa: E402
from services.fight import FightSpec, RoundIntent                                                    # noqa: E402
from tools import purity                                                                             # noqa: E402

bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


C.danger = lambda fight, runs=80, seed=0: ("even", 0.5)      # the odds are not what is held here, and are the slow part
g = simlib.campaign("noticing1056", cls="warrior", seed=1056)
w = g.scene
LANDED = ("hit", "crit", "graze")
CHANGED = []


# ---------------------------------------------------------------- the fights
def character(cls, fid="player", seed=1):
    c, _ = simlib.make_character(cls, random.Random(seed))
    c.id, c.name = fid, f"{cls} {fid}"
    return c


def hire(role):
    return party.fighter({"id": role, "name": f"the {role}", "role": role, "level": 1, "rank": "E", "temper": ["blunt"], "active": True})


def begin(cls="warrior", foes=2, kind="bandit", allies=(), more=(), hp=5000, hps=None, idle=True, also=None, seed=0):
    """A fight begun by the fight service on its own seeded die: a character (one more for each class in `more`), hires, and foes who
    neither run, yield nor drink. idle: the foes' blows go wide. hps: a foe's health, else 5000. also: what else the case sets."""
    chars = [character(cls)] + [character(k, f"second{i}", 2 + i) for i, k in enumerate(more)]
    creature = w.world.bestiary[kind]

    def ready(f):
        for p in f.player_fighters():
            p.max_hp, p.hp = max(hp, 5000), hp
        for e in f.enemies():
            e.hp = e.max_hp = (hps or {}).get(e.id, 5000)
            e.behaviors, e.always_miss = {"fearless": 1}, idle
        if also:
            also(f)
    svc = cs.service_of(w, random.Random(seed))
    f, _ = svc.begin(FightSpec(creature=creature, characters=chars, allies=[hire(r) for r in allies],
                               enemies=[C.fighter_from_creature(creature, 1, "normal", f"e{i + 1}", f"{kind} {i + 1}", "near") for i in range(foes)],
                               battlefield=bb.duel_ground(), place="the test ground", prepare=ready))
    return f, svc


def act(step):
    """A round's step as the fight service takes it: "e1" a plain blow at e1, "guard", "own e1" the ability `own` at e1, "throw e1" what is
    to hand brought down on it."""
    what, _, foe = step.partition(" ")
    if what == "guard":
        return RoundIntent(kind="defend")
    if what == "throw":
        return RoundIntent(kind="other", target=foe, words="heaves the trestle over", effect="damage")
    return RoundIntent(kind="attack", target=what) if what[1:].isdigit() else RoundIntent(kind="ability", ability=what, target=foe)


def step_on(p, step):
    """One round of p's fight, and what was seen of it: whose blows bit the character and what they took, the floors that held, whether
    the step's own strike landed."""
    f, foe = p.f, step.split(" ")[-1]
    before = f.get(foe).hp if f.get(foe) is not None else None
    p.svc.round(f, act(step))
    ids = {x.name: x.id for x in f.fighters}
    bitten = [h for h in f.hits if h["outcome"] in LANDED and h["dfn"] == f.player.name]
    p.bites.append(sorted(ids[h["att"]] for h in bitten))
    p.took += sum(h["final"] for h in bitten)
    p.holds.append(sum("held on the threshold" in s for s in f.story))
    p.landed.append(before is None or f.get(foe).hp < before)
    return p


BETWEEN = {"yield": lambda f, foe: C.leave(f, foe, "yielded"), "weaken": lambda f, foe: setattr(foe, "hp", 1)}


def play(*steps, ok=None, dice=400, **kw):
    """The case played on the first die on which each strike it names landed and `ok`, asked of what was seen, holds. "yield e1" and
    "weaken e1" are no rounds: e1 gives up, or is brought to its last breath, in the round now begun."""
    for seed in range(dice):
        f, svc = begin(seed=seed, **kw)
        p, played = NS(f=f, svc=svc, bites=[], took=0, holds=[], landed=[]), 0
        for s in steps:
            if f.over or not all(p.landed):
                break
            what, _, foe = s.partition(" ")
            BETWEEN[what](f, f.get(foe)) if what in BETWEEN else step_on(p, s)
            played += 1
        if played == len(steps) and all(p.landed) and (ok is None or ok(p)):
            return p
    raise AssertionError(f"no die of {dice} has {steps} come out as the case asks")


def together(f, dice, *acts):
    """One round in which several characters act, (who, kind or ability, at whom), by the fight's own turns; then everyone else."""
    for who, kind, foe in acts:
        p = f.get(who)
        if not f.over and C.start_turn(p, f, dice):
            if kind == "guard":
                C.act_defend(f, p)
            elif kind == "attack":
                C.act_attack(f, p, f.get(foe), dice)
            else:
                C.act_ability(f, p, next(m for m in p.moves if m.id == kind), f.get(foe), dice)
        if not f.over and C.won(f):
            f.set_over("victory")
    if not f.over:
        C.finish_round(f, dice)


def finish(p, step="{}"):
    """The rest of a fight, each foe left at its last breath and striking wide."""
    while not p.f.over:
        for e in p.f.enemies():
            e.hp, e.always_miss = 1, True
        step_on(p, step.format(p.f.enemies()[0].id))
    return p


def seen(f, who="player", drinks=()):
    """What is noticed of one fighter now; the fight is after it what it was before."""
    f = getattr(f, "f", f)
    before = f.model_dump_json()
    got = noticing.notices(f, who, drinks)
    if f.model_dump_json() != before:
        CHANGED.append(("notices", who, f.round))
    return got


def after(*fights, who="player"):
    """What there is to say of these fights, one after the other, as a row's `when` asks of it."""
    fights = [getattr(f, "f", f) for f in fights]
    before = [f.model_dump_json() for f in fights]
    got = functools.reduce(noticing.together, (noticing.review(f, who) for f in fights), noticing.UNSEEN)
    if [f.model_dump_json() for f in fights] != before:
        CHANGED.append(("review", who))
    return noticing.words(got)


def own(**move):
    """What gives the character one more ability, `own`."""
    return lambda f: f.player.moves.append(C.Move(**{**dict(id="own", name="Second Bell", effect="damage", tier="light", reach="melee",
                                                             resource="stamina"), **move}))


def spell(**move):
    """The same, a caster's."""
    return own(**{**dict(reach="ranged", resource="mana", attribute="intelligence", rank=1), **move})


def perk(**mechanics):
    return lambda f: f.player.legendary.update(mechanics)


def both(*sets):
    return lambda f: [s(f) for s in sets]


# ---------------------------------------------------------------- 1. the grid, watched without the record
STRONGEST = ["Brutal Strike", "Piercing Shot", "Cleaving Sweep", "Volley"]       # the grid's two classes' harm, a moderate one before a light


class Eye:
    """A fight watched with no record: the workings of its blows round by round, and how each fighter stood at each round's end."""

    def __init__(self, f):
        self.f, self.blows, self.up, self.dead, self.guarded, self.first, self.kills = f, [], set(), set(), set(), {}, Counter()

    def look(self):
        f, r = self.f, len(self.blows) + 1
        ids = {x.name: x.id for x in f.fighters}
        self.blows.append([NS(by=ids[h["att"]], on=ids[h["dfn"]], label=h["label"], landed=h["outcome"] in LANDED, took=h.get("final", 0))
                           for h in f.hits if h["round"] == r and h["outcome"] in (*LANDED, "miss")])
        self.up, dead = {x.id for x in f.fighters if x.alive and not x.fled}, {x.id for x in f.fighters if not x.alive}
        last = {h.on: h for h in self.blows[-1] if h.landed and h.on in dead - self.dead}          # the last blow to land on each felled it
        for h in self.blows[-1]:
            if last.get(h.on) is h:                          # the first of each side to fall: the round, and the blow
                self.first.setdefault(f.get(h.on).side == "enemy", (r, h))
                self.kills[h.by] += 1
        self.dead, self.guarded = dead, self.guarded | {x.id for x in f.fighters if x.defending or x.covering}    # a guard lasts till one's next turn

    def of(self, who):
        """(what is to be noticed of this fighter, the notices that are one short of their number)"""
        f, me, r = self.f, self.f.get(who), len(self.blows)
        out, near = {}, set()
        if who not in self.up:
            return out, near
        foes = {x.id for x in f.fighters if (x.side == "enemy") != (me.side == "enemy")}
        late = [h for blows in self.blows[-2:] for h in blows if h.landed]
        fell = self.first.get(me.side != "enemy")
        if fell and fell[0] == r and fell[1].by == who:
            label = fell[1].label
            out["first_down"] = {"what": label[5:-3] if label.startswith("uses ") else "", "left": len(foes & self.up)}
        elif fell:
            near.add("first_down")                           # another's kill, or a round ago
        each = [{h.on for h in blows if h.landed and h.by == who and h.on in foes} for blows in self.blows[-2:]]
        struck = set().union(*(s for s in each if len(s) == 1))                            # a round whose blows went to several is none
        if len(struck) > 1 and struck <= self.up and not foes & self.dead:
            out["split"] = {"foes": len(struck)}
        elif len(struck) == 1:
            near.add("split")
        mine = [h.label for blows in self.blows for h in blows if h.by == who]
        best = next((n for n in STRONGEST if any(m.name == n and C.can_use(me, m, f) is None for m in me.moves)), None)
        if mine and best and all(x.startswith("attacks") for x in mine):
            if r >= 3:
                out["unused"] = {"ability": best}
            elif r == 2:
                near.add("unused")
        bites = [h.by for h in late if h.on == who and h.by in foes]
        if len(bites) >= 3 and len(set(bites)) > 1 and who not in self.guarded:
            out["open"] = {"bites": sum(h.landed and h.on == who and h.by in foes for blows in self.blows for h in blows)}
        elif len(bites) == 2 and len(set(bites)) == 2:
            near.add("open")
        return out, near

    def whole(self, who):
        """What there is to say of a fighter still up, over the whole fight."""
        blows = [h for blows in self.blows for h in blows]
        foes, fell = {x.id for x in self.f.fighters if (x.side == "enemy") != (self.f.get(who).side == "enemy")}, self.first.get(self.f.get(who).side != "enemy")
        each = [s for r, row in enumerate(self.blows, 1) if fell and r <= fell[0] and (s := {h.on for h in row if h.landed and h.by == who and h.on in foes})]
        return {"stayed": bool(fell) and fell[1].by == who and len(each) > 1 and all(fell[1].on in s for s in each), "used": len({h.label for h in blows if h.by == who and h.label.startswith("uses ")}), "kills": self.kills[who],
                "hurt": sum(h.took for h in blows if h.on == who and h.landed) / self.f.get(who).max_hp}


MET, SHORT, WRONG, ROUNDS, ENDS = Counter(), Counter(), [], 0, []
for seed in range(24):
    die, plain = random.Random(1056 + seed), seed % 2 == 0
    two = ["warrior", "ranger"] if seed % 4 < 2 else ["ranger", "warrior"]
    f, svc = begin(two[0], foes=2 + seed % 2, allies=[["fighter"], [], ["archer"]][seed % 3], more=two[1:] if seed % 5 == 0 else [], hp=400,
                   hps={f"e{i}": 45 + 30 * (seed % 3) for i in (1, 2, 3)}, idle=False, seed=seed)
    eye, guarded, split = Eye(f), Counter(), set()
    for r in range(12):
        if f.over:
            break
        acts = []
        for p in f.player_fighters():
            foe, roll = die.choice(f.enemies()).id, die.random()
            harm = [m.id for m in p.moves if m.effect == "damage" and C.can_use(p, m, f) is None]
            acts.append((p.id, "guard", "") if roll < 0.12 and seed % 4 else
                        (p.id, die.choice(harm), foe) if harm and roll > 0.7 and not plain else (p.id, "attack", foe))
        f.hits, ROUNDS = [], ROUNDS + 1
        guarded.update(who for who, kind, _ in acts if kind == "guard")
        together(f, svc.dice, *acts)
        eye.look()
        for x in f.fighters:
            want, near = eye.of(x.id)
            got = {k: v for k, v in seen(f, x.id).items() if x.side != "ally" or k != "unused"}      # a hire's own techniques are held below
            if got != want:
                WRONG.append((seed, r + 1, x.id, got, want))
            MET.update((k, x.side) for k in want)
            SHORT.update(near)
            split |= {x.id for _ in want if "split" in want}
    for x in f.fighters:
        if x.id in eye.up:
            want, got = {**eye.whole(x.id), "split": x.id in split, "guards": guarded[x.id]}, after(f, who=x.id)
            ENDS.append((abs(got["hurt"] - want["hurt"]) < 0.02 and all(got[k] == want[k] for k in ("used", "kills", "split", "stayed"))
                         and (x.side == "ally" or got["guards"] == want["guards"]), seed, x.id, got, want))
print(f"  {ROUNDS} rounds watched; met {dict(MET)}; one short {dict(SHORT)}", file=sys.__stdout__)
check("1. every round of the grid, every fighter in it: noticed is what the blows' workings and how each one stands say", not WRONG, WRONG[:3])
check("...each met true for a character, and some of them for a bandit and for a hire",
      all(MET[k, "player"] >= 5 for k in ("split", "open", "first_down", "unused"))
      and all(MET[k] >= 5 for k in (("split", "enemy"), ("open", "enemy"), ("split", "ally"), ("first_down", "ally"))), MET)
check("...and each met one short of its number", all(SHORT[k] >= 5 for k in ("split", "open", "first_down", "unused")), SHORT)
check("...and the review of each whole fight, of everyone still up in it: abilities used, kills, hurt, guards, from one to the next, on one till it fell",
      all(e[0] for e in ENDS) and len(ENDS) > 40 and all(any(e[4][k] for e in ENDS) for k in ("used", "kills", "hurt", "split", "stayed", "guards")),
      [e[1:] for e in ENDS if not e[0]][:3])


# ---------------------------------------------------------------- 2. each by itself
p = play("e1", foes=1, hp=2000, idle=False, also=perk(deathless=1), ok=lambda p: p.bites == [["e1"]])
check("2. a blow that needed no floor: nothing held", p.holds == [0] and "held" not in seen(p), seen(p))
for foes, holds, want in ((1, [1], {"times": 1}), (1, [1, 0], None), (1, [1, 0, 1], {"times": 2}), (2, [2], {"times": 1}), (2, [2, 1], {"times": 2})):
    p = play(*["e1"] * len(holds), foes=foes, hp=2, idle=False, also=perk(deathless=1), ok=lambda p: p.holds == holds)
    check(f"...floors that held in {len(holds)} round{'s' if len(holds) > 1 else ''}, {holds}, a round of them once: "
          f"{'said, and how often in all' if want else 'not said of the round after'}", seen(p).get("held") == want and p.f.player.hp == 1, seen(p))

bag = w.player.character.inventory
for good in ("mana_tonic", "healing_draught"):
    inventory.add(bag, inventory.make_good(good, 5), 99)
DRINKS = [inventory.fight_healer(bag).name]
p = play("e1")
me = p.f.player
for top, hp, want in ((1000, 350, {}), (1000, 1, {}), (1000, 351, None), (1000, 1000, None), (180, 63, {}), (180, 64, None)):
    me.max_hp, me.hp = top, hp
    check(f"...{hp} of {top} health, and a draught carried: {'low' if want == {} else 'not low'}", seen(p, drinks=DRINKS).get("low") == want,
          seen(p, drinks=DRINKS))
me.hp = 1
check("...and with nothing carried that heals, not", "low" not in seen(p), seen(p))
C.leave(p.f, me, "fled")
check("...one who is out of the fight is told nothing", seen(p, drinks=DRINKS) == {}, seen(p, drinks=DRINKS))

one = play("e1", foes=3, hps={"e1": 1})
check("...the first foe down by a plain blow, two still up: that and nothing else", seen(one) == {"first_down": {"what": "", "left": 2}}, seen(one))
step_on(one, "guard")
check("...said of that round alone", "first_down" not in seen(one), seen(one))
p = play("e1", "e2", foes=3, hps={"e1": 1, "e2": 1})
check("...and the second foe down is not the first", len(p.f.enemies()) == 1 and "first_down" not in seen(p), seen(p))
p = play("e1", hps={"e1": 2}, also=lambda f: f.get("e1").legendary.update(deathless=1))
check("...a foe whose own floor held is not down",
      any(x.kind == "held" and x.on == "e1" for x in p.f.facts) and p.f.get("e1").alive and seen(p) == {}, seen(p))

for steps, want in ((["e1"], None), (["e1", "e1"], None), (["e1", "e2"], {"foes": 2}), (["e1", "guard", "e2"], None),
                    (["e1", "e2", "guard"], None), (["e1", "e2", "e3"], {"foes": 2}), (["e1", "e2", "yield e2"], None),
                    (["e1", "yield e1", "e2"], None)):
    p = play(*steps, foes=3)
    check(f"...round by round, {', '.join(steps)}: {'from one to the next' if want else 'no'}", seen(p).get("split") == want, seen(p))
def round_you(f):
    """Every foe upon the character, whose sweep carries round them all."""
    next(m for m in f.player.moves if m.id == "cleaving_sweep").shape = "sweeping"
    for e in f.enemies():
        bf.engage(f, f.player, e)


swept = play("cleaving_sweep e1", foes=3, also=round_you,
             ok=lambda p: len({x.on for x in p.f.facts if x.kind == "blow" and x.by == "player" and x.result in LANDED}) > 1)
check("...one blow that swept through two of them: no, and none after it on one of those", "split" not in seen(swept) and "split" not in seen(step_on(swept, "e2")), seen(swept))
stay = finish(play("e1", "e1", foes=2))
check("...and in the review, one struck till it fell; not when another was struck on the way",
      after(stay)["stayed"] is True and after(finish(play("e1", "e2", "e1", foes=2)))["stayed"] is False, after(stay))
plain = finish(play("e1", "e1", "e1", "e1"))
check("...and what was left unused the whole fight through is named", (after(plain)["used"], after(plain)["unused"]) == (0, "Brutal Strike"), after(plain))
p = play("e3", "e1", "e2", foes=3, hps={"e3": 1})
check("...two struck and up, but a foe has fallen: no", not p.f.get("e3").alive and "split" not in seen(p), seen(p))

for steps, want in ((["e1"] * 2, None), (["e1"] * 3, "Brutal Strike"), (["guard", "guard", "e1"], "Brutal Strike"), (["guard"] * 3, None),
                    (["shield_wall", "e1", "e1"], "Brutal Strike"), (["cleaving_sweep e1", "e1", "e1", "e1"], None),
                    (["throw e1", "e1", "e1", "e1"], None)):
    p = play(*steps)
    check(f"...rounds of {', '.join(steps)}: {'the strongest ability unused, ' + want if want else 'nothing unused is said'}",
          seen(p).get("unused") == (want and {"ability": want}), seen(p))
p = play("e1", "e1", "e1")
me = p.f.player
me.stamina = C.cost_of(me, next(m for m in me.moves if m.id == "cleaving_sweep"), p.f)
less = seen(p).get("unused")
me.stamina = 0
check("...with stamina for the lesser one only, that; with none for either, nothing",
      less == {"ability": "Cleaving Sweep"} and "unused" not in seen(p), (less, seen(p)))
me.stamina, me.cooldowns = me.max_stamina, {"brutal_strike": 1}
check("...with the strongest not ready yet, the next", seen(p).get("unused") == {"ability": "Cleaving Sweep"}, seen(p))
p = play("e1", "e1", "e1", cls="mage", also=spell(name="The Long Word", spell_form="lance"))
have = seen(p).get("unused")
p.f.player.mana = 0
check("...a caster's strongest, by its form; and with no mana left, nothing", have == {"ability": "The Long Word"} and "unused" not in seen(p),
      (have, seen(p)))


def apart(f):
    """The foes on ground of their own, a step from the character's."""
    f.battlefield.zones["z2"] = bf.BattleZone(id="z2", name="the far side", tags=["open"])
    f.battlefield.edges.append(bf.BattleEdge(a="z1", b="z2"))
    for e in f.enemies():
        e.zone_id = "z2"


f, svc = begin(also=both(own(), apart))
svc.round(f, act("own e1"))
p = NS(f=f, svc=svc, bites=[], took=0, holds=[], landed=[])
for _ in range(3):
    step_on(p, "e1")
check("...an ability kept, its foe out of reach, was never used", next(x for x in f.facts if x.kind == "ability").result == "kept" and any(p.landed)
      and seen(p).get("unused") == {"ability": "Brutal Strike"} and after(p)["used"] == 0, (seen(p), after(p)))
p = play("guard", "guard", "guard", allies=["archer"], also=lambda f: f.get("ally_archer").cooldowns.update(aimed_shot=9, pinning_shot=9))
bow = p.f.get("ally_archer")
have, bow.cooldowns = seen(p, bow.id), {}
check("...a hire's technique, by its name, once it is ready", "unused" not in have and seen(p, bow.id).get("unused") == {"ability": "Aimed Shot"},
      (have, seen(p, bow.id)))
f = p.f
late = C.fighter_from_character(character("ranger", "late"), "late")
f.players.append("late")
C.enters(f, late)
for n in range(3):
    if n == 2:
        have = seen(f, "late")
    together(f, p.svc.dice, ("player", "guard", ""), ("late", "attack", "e1"))
check("...one who joined late has had the rounds since", "unused" not in have and seen(f, "late").get("unused") == {"ability": "Piercing Shot"},
      (have, seen(f, "late")))

E1, E2, BOTH = ["e1"], ["e2"], ["e1", "e2"]
for bites, steps, want in (([E1, BOTH], ["e1"] * 2, {"bites": 3}), ([BOTH, []], ["e1"] * 2, None), ([E2, E1], ["e1"] * 2, None),
                           ([BOTH, BOTH], ["e1"] * 2, {"bites": 4}), ([BOTH, [], E1], ["e1"] * 3, None),
                           ([BOTH, E1, E2, BOTH], ["e1"] * 4, {"bites": 6}), ([BOTH, BOTH], ["guard", "e1"], None),
                           ([E1, BOTH, BOTH], ["guard", "e1", "e1"], None)):
    p = play(*steps, idle=False, dice=4000, ok=lambda p: p.bites == bites)
    check(f"...bitten {bites}, {'having guarded once' if 'guard' in steps else 'never guarding'}: {want or 'nothing said'}",
          seen(p).get("open") == want, seen(p))
p = play("e1", "e1", foes=3, idle=False, ok=lambda p: len(p.bites[0] + p.bites[1]) >= 3)
for x in p.f.facts:                                          # the same bites, all by the one
    x.by = "e1" if x.kind == "blow" and x.on == "player" else x.by
check("...as many bites, all by one of them: not", "open" not in seen(p), seen(p))


# ---------------------------------------------------------------- 3. what brought the first one down
def felled(label, after=None):
    """The first to fall fell to a blow of this label, a blow labelled `after` struck in that round before it."""
    def ok(p):
        i = next((i for i, x in enumerate(p.f.facts) if x.kind == "fall"), 0)
        blows = [x.what for x in p.f.facts[:i] if x.kind == "blow" and x.round == p.f.facts[i].round]
        return bool(blows) and p.f.facts[i - 1].kind == "blow" and blows[-1] == label and (after is None or after in blows)
    return ok


NEAR = dict(kind="cultist")                                  # foes who close, so blades meet
for name, want, steps, kw in (
        ("3. an ability's blow: its name", "Brutal Strike", ["brutal_strike e1"], dict(hps={"e1": 1})),
        ("...a relic's power: its name", "Second Bell", ["own e1"],
         dict(hps={"e1": 1}, also=own(effect="relic", uses=1, relic=dict(kind="smite", name="Second Bell", params={"mult": 100})))),
        ("...an ability's blow carried into another who falls: the ability's name", "Second Bell", ["guard", "own e1"],
         dict(NEAR, hps={"e2": 1}, also=both(own(), perk(cleave=60)), ok=felled("cleaves into"))),
        ("...a counter that answers a blow, a plain strike of theirs before it: the counter's name", "Second Bell", ["guard", "own e1"],
         dict(NEAR, allies=["fighter"], idle=False, hps={"e2": 1}, also=both(own(martial_form="counter"), perk(pack_tactics=1)),
              ok=felled("answers with", "strikes alongside"))),
        ("...a plain blow carried into another, a stance before it: a plain blow", "", ["shield_wall", "e1"],
         dict(NEAR, hps={"e2": 1}, also=perk(cleave=60), ok=felled("cleaves into"))),
        ("...a riposte, a stance before it: a plain blow", "", ["shield_wall"],
         dict(NEAR, hps={"e1": 1}, also=perk(riposte=1), ok=felled("ripostes against"))),
        ("...a plain strike beside a hire's, an ability before it: a plain blow", "", ["guard", "own e1"],
         dict(NEAR, allies=["fighter"], hps={"e1": 20}, also=both(own(), perk(pack_tactics=1)), ok=felled("strikes alongside")))):
    p = play(*steps, **kw)
    check(name, seen(p).get("first_down") == {"what": want, "left": 1}, (seen(p), [(x.kind, x.by, x.on, x.what) for x in p.f.facts][-8:]))

f, svc = begin(hps={"e1": 1})
C.apply_damage(f, f.player, f.get("e1"), 1.0, "strikes", svc.dice, reliable=True)            # as one who steps in to help strikes
C.finish_round(f, svc.dice)
check("...a helper's bare strike, nothing of theirs before it: a plain blow", seen(f).get("first_down") == {"what": "", "left": 1}, seen(f))
p = play("guard", allies=["fighter"], idle=False, ok=felled("smites"),
         also=lambda f: (setattr(f.get("ally_fighter"), "hp", 1), setattr(f.get("e1"), "boss", bosses.make("person", "captain", "the captain"))))
check("...a boss's own move: its name", seen(p, "e1").get("first_down") == {"what": "Cut Down the Weak", "left": 1}, seen(p, "e1"))


def laid(p):
    return {(x.on, x.what) for x in p.f.facts if x.kind == "status" and x.result == "gained"}


kiss, grip = dict(element="poison", expressions=["envenom"]), dict(element="cold", expressions=["chill"])
p = play("own e1", "third e1", "weaken e1", "other e2", ok=lambda p: laid(p) >= {("e1", "poisoned"), ("e1", "slowed"), ("e2", "poisoned")},
         also=both(own(name="Adder's Kiss", **kiss), own(id="other", name="Viper's Kiss", **kiss), own(id="third", name="Winter's Grip", **grip)))
check("...a poison that fells it rounds later, another ability used on it since and a second foe poisoned: the ability that laid it",
      not p.f.get("e1").alive and seen(p).get("first_down") == {"what": "Adder's Kiss", "left": 1}, seen(p))
for turns, steps in ((0, ["own e1"]), (2, ["own e1", "e2"])):
    f, svc = begin("mage", also=spell(name="The Slow Grey", spell_form="curse", cast_turns=turns))
    for s in steps:
        svc.round(f, act(s))
    f.get("e1").hp = 1
    svc.round(f, act("e2"))
    check(f"...a curse{' two turns in the casting' if turns else ''} that fells it at its own turn: the curse's name",
          not f.get("e1").alive and seen(f).get("first_down") == {"what": "The Slow Grey", "left": 1}, seen(f))
p = play("e2", kind="cultist", idle=False, hps={"e1": 1}, also=perk(thorns=200), ok=lambda p: not p.f.get("e1").alive)
check("...thorns are neither a blow nor an ability of theirs, though the kill is theirs and they struck another in that round",
      next(x for x in p.f.facts if x.kind == "fall").by == "player" and "first_down" not in seen(p), seen(p))
p = play("own e2", "weaken e2", "guard", cls="mage", also=spell(name="The Hanging Light", element="lightning", expressions=["ball_lightning"]))
check("...a harm that comes in a round they did nothing in, and that the record cannot trace (a ball of lightning hung before): nothing",
      next(x for x in p.f.facts if x.kind == "fall").by == "player" and "first_down" not in seen(p), seen(p))
p = play("guard", allies=["archer"], hps={"e1": 1, "e2": 1}, ok=lambda p: len(p.f.enemies()) == 1)
name = next(x for x in p.f.facts if x.kind == "blow" and x.by == "ally_archer").what.removeprefix("uses ").removesuffix(" on")
check("...a hire's kill is the hire's, by the technique's name, and not the character's", name in ("Aimed Shot", "Pinning Shot")
      and seen(p, "ally_archer").get("first_down") == {"what": name, "left": 1} and "first_down" not in seen(p), (seen(p, "ally_archer"), seen(p)))
p = play("e1", foes=1, hps={"e1": 1})
have = seen(p)
arcs.A["prisoner"], kept = {**arcs.A["prisoner"], "chance": 1.0, "max_chance": 1.0}, arcs.A["prisoner"]
p.svc.yields(p.f)                                            # the one who lives and yields once the fight is won
arcs.A["prisoner"] = kept
check("...the blow that ends the fight: none left, nor when the fallen one turns out to live and yields",
      p.f.over == "victory" and p.f.get("e1").alive and have == seen(p) == {"first_down": {"what": "", "left": 0}}, (have, seen(p)))
check("...and that one is spared, not killed", (after(p)["spared"], after(p)["kills"]) == (1, 0), after(p))

PLAIN = {"attacks", "attacks ({})", "ripostes against", "cuts at the retreating", "cuts down the fleeing", "strikes alongside",
         "strikes on command at", "strikes at the rally", "pounces on", "turns on", "smashes", "slams", "surges against", "swarms over",
         "{}s over", "brings the great blow down on", "brings the surroundings down on"}


def words(x) -> set[str]:
    """The words an argument may be, a value put into them as {}; none for a name, whose words are written where it is set."""
    if isinstance(x, ast.IfExp):
        return words(x.body) | words(x.orelse)
    if isinstance(x, ast.JoinedStr):
        return {"".join(v.value if isinstance(v, ast.Constant) else "{}" for v in x.values)}
    return {x.value} if isinstance(x, ast.Constant) else set()


place, labels = {"apply_damage": 4, "_strike": 5}, set()     # where each takes its blow's label
for path in sorted(Path("engine").glob("*.py")):
    for call in (n for n in ast.walk(ast.parse(path.read_text(encoding="utf-8"))) if isinstance(n, ast.Call)):
        at = place.get(getattr(call.func, "attr", getattr(call.func, "id", "")), 99)
        labels |= words(call.args[at]) if len(call.args) > at else set()
named = {x for x in labels if x.startswith(noticing.NAMED)}
check("...every label the engine gives a blow is an ability's, one that goes on from another blow (noticing.CARRIED), or a plain blow's",
      named and labels - named == PLAIN | set(noticing.CARRIED), sorted((labels - named) ^ (PLAIN | set(noticing.CARRIED))))

# ---------------------------------------------------------------- 4. two characters in one fight, each apart; a bandit
f, svc = begin(more=["ranger"], hps={"e1": 1})
while f.get("e1").alive:
    together(f, svc.dice, ("player", "guard", ""), ("second0", "attack", "e1"))
check("4. an archer's kill beside a warrior at his guard: the archer's alone",
      seen(f, "second0") == {"first_down": {"what": "", "left": 1}} and seen(f) == {}, (seen(f), seen(f, "second0")))
f, svc = begin(more=["ranger"], idle=False)
for n in range(3):
    together(f, svc.dice, ("player", "cleaving_sweep", "e1"), ("second0", "attack", "e1"))
check("...one has used an ability and the other none: said of the other",
      "unused" not in seen(f) and seen(f, "second0").get("unused") == {"ability": "Piercing Shot"}, (seen(f), seen(f, "second0")))
f, svc = begin(more=["ranger"], foes=4, idle=False)
together(f, svc.dice, ("player", "guard", ""), ("second0", "attack", "e1"))
told = Counter()
for n in range(60):
    together(f, svc.dice, ("player", "attack", "e1"), ("second0", "attack", "e1"))
    told.update(x for x in ("player", "second0") if "open" in seen(f, x))
check("...one has guarded once and the other never: said of the other, however often both are bitten", told["second0"] and not told["player"], told)
f, svc = begin(more=["ranger"], idle=False,
               also=lambda f: (f.get("second0").legendary.update(deathless=1), setattr(f.get("second0"), "hp", 2)))
while not any("held on the threshold" in s for s in f.story):
    together(f, svc.dice, ("player", "guard", ""), ("second0", "guard", ""))
check("...a floor that held for one is not the other's", seen(f, "second0").get("held") == {"times": 1} and "held" not in seen(f)
      and (after(f, who="second0")["downs"], after(f)["downs"]) == (1, 0), (seen(f), seen(f, "second0")))
p = play("guard", allies=["fighter"], idle=False, also=lambda f: setattr(f.get("ally_fighter"), "hp", 1),
         ok=lambda p: not p.f.get("ally_fighter").alive)
by = next(x for x in p.f.facts if x.kind == "fall").by
check("...a bandit's first foe down, by its own plain blow, and nobody else's",
      [x.id for x in p.f.fighters if "first_down" in seen(p, x.id)] == [by] and seen(p, by)["first_down"] == {"what": "", "left": 1}, (by, seen(p, by)))
check("...a fighter does for its id, and someone the fight does not hold is told nothing",
      seen(p, p.f.get(by)) == seen(p, by) and seen(p, "nobody") == {})

# ---------------------------------------------------------------- 5. review
floors = play("e1", "cleaving_sweep e1", "e1", hp=30, idle=False, also=perk(deathless=1), ok=lambda p: sorted(p.holds) == [0, 1, 1])
finish(floors, "brutal_strike {}")
r = after(floors)
check("5. two floors held, never guarded, both foes killed",
      (r["downs"], r["guards"], r["kills"], r["spared"]) == (2, 0, 2, 0) and floors.f.over == "victory", r)
check("...two abilities used, the one that brought the first foe down, and never from one to the next",
      (r["used"], r["killed_with"], r["split"]) == (2, "Brutal Strike", False), r)
check("...hurt: what the blows' workings say they took, over their whole health", floors.took == 29 and r["hurt"] == round(29 / 5000, 3),
      (r["hurt"], floors.took))
yielded = finish(play("guard", "e1", "guard", "yield e2"))
check("...one guarded twice, one foe yielded: spared and not a kill; no ability but one left unused, no floor, no hurt, nothing drunk, the other struck till it fell",
      after(yielded) == {"guards": 2, "used": 0, "unused": "Brutal Strike", "downs": 0, "hurt": 0, "touched": "hardly", "drank": False, "killed_with": "", "split": False,
                         "stayed": True, "spared": 1, "kills": 1}, after(yielded))
check("...and a foe's own friend who yielded is none the foe spared", after(yielded, who="e1")["spared"] == 0, after(yielded, who="e1"))
f, svc = begin("ranger", foes=3, hps={"e3": 1}, seed=1)
f.get("e3").quarry_ref = f.player.mercy_ref = "outlaw:3"       # the hunter means to take this one alive
while not f.get("e3").unconscious_round:
    together(f, svc.dice, ("player", "attack", "e3"))
check("...one left breathing where it lies is down, by a plain blow, and the first", seen(f) == {"first_down": {"what": "", "left": 2}}, seen(f))
told = Counter()
for foe in ("e1", "e2") * 6:
    f.hits = []
    together(f, svc.dice, ("player", "attack", foe))
    told["landed"] = told["landed"] + 1 if any(h["att"] == f.player.name and h["outcome"] in LANDED for h in f.hits) else 0
    told["both"] += told["landed"] > 1
    told["split"] += "split" in seen(f)
check("...with one lying there, two others struck by turns: not from one to the next, for one is down", told["both"] and not told["split"], told)
for foe in ("e1", "e2"):
    f.get(foe).hp = 1
    while f.get(foe).alive:
        together(f, svc.dice, ("player", "attack", foe))
    check(f"...{foe}, that falls after it, is not the first down", "first_down" not in seen(f), seen(f))
check("...spared, that one, and not a kill", f.over == "victory" and (after(f)["spared"], after(f)["kills"], after(f)["split"]) == (1, 2, False),
      (f.over, after(f)))
went, not_went = finish(play("e1", "e2")), finish(play("e1", "yield e1", "e2"))
check("...once from one foe to the next, though both fell after it; never, when the first had yielded before the second was struck",
      "split" not in seen(went) and after(went)["split"] is True and after(not_went)["split"] is False, (after(went), after(not_went)))
other = finish(play("guard", allies=["archer"], hps={"e1": 1, "e2": 1}, ok=lambda p: len(p.f.enemies()) == 1), "brutal_strike {}")
check("...a hire's kill is no kill of theirs, nor their ability's",
      after(other)["kills"] + after(other, who="ally_archer")["kills"] == 2 and after(other)["killed_with"] == ""
      and after(other, who="ally_archer")["killed_with"] in ("Aimed Shot", "Pinning Shot"), (after(other), after(other, who="ally_archer")))


def drunk(hp, good="healing_draught", first=None, by="player"):
    """A fight in which one thing is drunk, through the fight service, at this health of 1000; the character bitten and pricked after it,
    and the fight won."""
    p = play("e1", allies=["archer"])
    f, me = p.f, p.f.get(by)
    me.max_hp, me.hp = 1000, hp
    if first:
        first(f, me)
    p.svc.use_item(f, next(i for i in bag if i.good == good), me, True, f.player)
    f.get("e2").always_miss = False
    for _ in range(3):
        step_on(p, "e1")
    C.side_damage(f, f.player, 40, f.get("e1"), p.svc.dice, harm="thorns")
    return finish(p)


intime, full, well = drunk(350), drunk(1000), drunk(351)
check("...a draught drunk at the very edge of low was drunk in time", after(intime)["drank"] is True and intime.f.player.hp < 650, after(intime))
check("...at full health, or a point above low, it was not", not after(full)["drank"] and not after(well)["drank"]
      and all(any(x.kind == "item" for x in p.f.facts) for p in (full, well)), (after(full), after(well)))
tonic = drunk(200, "mana_tonic", first=lambda f, me: (setattr(me, "mana", 0), C.restore(f, me, 50)))
check("...nor is a tonic that gives no health, drunk low as soon as something else had healed them",
      not after(tonic)["drank"] and any(x.kind == "item" and x.what == "mana tonic" for x in tonic.f.facts), after(tonic))
given = drunk(350, by="ally_archer")
check("...one given to a hire is the hire's, and not of the one who gave it",
      after(given, who="ally_archer")["drank"] is True and not after(given)["drank"], (after(given, who="ally_archer"), after(given)))
beside = drunk(1000, by="ally_archer", first=lambda f, me: (setattr(f.player, "hp", 200), C.restore(f, f.player, 50)))
check("...nor of one healed low by something else just before another drank", not after(beside)["drank"], after(beside))
flask = play("guard", also=lambda f: (f.get("e1").behaviors.update(use_item=0.3), setattr(f.get("e1"), "hp", 1000)),
             ok=lambda p: p.f.get("e1").counters.get("drank"))
check("...a bandit's own flask, drunk with little left, is the bandit's",
      after(flask, who="e1")["drank"] is True and not after(flask, who="e2")["drank"], after(flask, who="e1"))

each = [after(p) for p in (floors, yielded, intime, went)]
r = after(floors, yielded, intime, went)
check("...several fights together: the counts added up, the first fight's first kill, true once is true",
      all(abs(r[k] - sum(x[k] for x in each)) < 0.002 for k in ("guards", "downs", "spared", "kills", "hurt"))
      and [r[k] for k in ("guards", "downs", "spared", "used", "drank", "split", "killed_with")] == [2, 2, 1, 2, True, True, "Brutal Strike"], (r, each))
idle, tried = finish(play("e1", "e1", "e1")), finish(play("brutal_strike e1"))
check("...an ability left unused in one and used in another was not left unused, whichever came first",
      after(idle)["unused"] == "Brutal Strike" and not after(tried)["unused"] and not after(idle, tried)["unused"] and not after(tried, idle)["unused"],
      (after(idle), after(tried)))
none = play("guard", "yield e1", "yield e2")
check("...a fight in which nobody went down leaves the first of them to the next", after(none)["killed_with"] is None
      and after(none, floors)["killed_with"] == "Brutal Strike" and after(idle, floors)["killed_with"] == "", (after(none), after(idle)))
check("...and of someone who was in none of them, nothing", after(floors, went, who="nobody") == after() and not after()["kills"],
      after(floors, who="nobody"))


def wounded(*rows):
    """A fight at 1000 health whose record is written by hand: (kind, what, why, the health it took)."""
    f = C.Combat(fighters=[C.fighter_from_character(character("warrior")),
                           C.fighter_from_creature(w.world.bestiary["bandit"], 1, "normal", "e1", "bandit 1")], players=["player"], record=True)
    f.player.hp = f.player.max_hp = 1000
    for kind, what, why, took in rows:
        facts.write(f, kind, "e1", "player", facts.KINDS[kind][0], what=what, why=why, figures={"hp": -took})
        f.player.hp -= took
    return f


BLOW = ("blow", "attacks (scimitar)", "")
got = {n: after(wounded(*[(*BLOW, b) for b in n]))["touched"] for n in ((), (149,), (150,), (499,), (200, 300), (900, 900))}
check("...hardly touched under 15 in a hundred, badly from 50, some between",
      list(got.values()) == ["hardly", "hardly", "some", "some", "badly", "badly"], got)
got = after(wounded((*BLOW, 100), ("harm", "blow", "tear", 50), ("held", "deathless", "blow", 40), ("harm", "poisoned", "dot_tick", 300)))["hurt"]
check("...a wound a blow tears and a blow a floor held are blows' hurt; a poison's work is not", got == 0.19, got)


# ---------------------------------------------------------------- 6. a record trimmed for length
def pressed(p):
    """Bitten of late, often enough and by more than one, to be told of it by who has never guarded."""
    late = p.bites[-2] + p.bites[-1]
    return len(late) >= 3 and len(set(late)) > 1


p = play("guard", "cleaving_sweep e1", *["e1", "e2"] * 5, hp=60, allies=["fighter"], idle=False, also=perk(deathless=1), ok=pressed)
f, whole, never, raised = p.f, list(p.f.facts), [], []
for k in range(len(whole) + 1):
    f.facts = whole[k:]
    try:
        for x in f.fighters:
            if k and set(seen(f, x.id, DRINKS)) & {"open", "unused"}:
                never.append((k, x.id))
            after(f, who=x.id)
    except Exception as e:                                   # any at all is the fault looked for
        raised.append((k, repr(e)))
check("6. the oldest facts let go one by one, to none: nothing raises", len(whole) > 40 and not raised, raised[:3])
check("...and with the beginning gone no one is said to have never guarded or never used an ability", not never, never[:3])
f.facts = whole
C.RULES["facts_keep"], kept = 12, C.RULES["facts_keep"]
step_on(p, "e1")
C.RULES["facts_keep"] = kept
check("...the same when the fight itself lets them go", f.facts[0].n > 1 and len(f.facts) < len(whole) and not set(seen(f)) & {"open", "unused"}
      and after(f)["kills"] == 0, seen(f))

# ---------------------------------------------------------------- 7. only watched
p = play("e1", "e2", "e1", idle=False, ok=lambda p: "open" in seen(p))
again = C.Combat(**json.loads(p.f.model_dump_json()))
check("7. a fight read back from its row is noticed the same",
      set(seen(p)) == {"split", "unused", "open"} and seen(again) == seen(p) and after(again) == after(p), (seen(p), seen(again)))
check("...no fight watched in this test was changed by it", not CHANGED, CHANGED[:4])
impure = purity.problems("engine/noticing.py")
check("...the module reaches no store, scene, model, clock or die, and takes no order from a set", impure == [], impure)

# ---------------------------------------------------------------- 8. the numbers
N = noticing.N
check("8. the numbers asked for", N == {"low": 0.35, "split_rounds": 2, "unused_rounds": 3, "open_hits": 3, "open_rounds": 2,
                                        "hardly": 0.15, "badly": 0.5}, N)
p, N["unused_rounds"] = play("e1", "e1"), 2
have, N["unused_rounds"] = seen(p), 3
check("...and it is the table that decides", have.get("unused") == {"ability": "Brutal Strike"} and "unused" not in seen(p), have)
check("...the startup check passes it", data_check.noticing_problems() == [], data_check.noticing_problems())
for what, row in (("a number missing", {k: v for k, v in N.items() if k != "low"}), ("one nobody reads", {**N, "lower": 0.2}),
                  ("a share past the whole", {**N, "low": 1.2}), ("a share of nothing", {**N, "hardly": 0}),
                  ("half a round", {**N, "open_rounds": 1.5}), ("no hits", {**N, "open_hits": 0}), ("a yes for a number", {**N, "split_rounds": True}),
                  ("words for a number", {**N, "badly": "half"}), ("hardly past badly", {**N, "hardly": 0.6}), ("an empty table", {})):
    told = data_check.noticing_problems(row)
    check(f"...and refuses {what}, by the file's name", bool(told) and all(t.startswith("noticing.yaml ") for t in told), told)

g.close()
print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad))
sys.exit(1 if bad else 0)
