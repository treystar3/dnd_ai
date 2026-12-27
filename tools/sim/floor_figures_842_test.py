"""(f842) The class the floor's honesty covers: whatever way harm reaches a fighter, when a floor holds it no figure shown of it is more
than the health that fighter lost. Each printer of a harm reads the floor's fact back (engine/damage.py shown); this holds every
printer at once, so one that forgets is found.
Held here, against a Deathless fighter at 5 health (the floor holds it at 1, so 4 is all it can lose) and the mentor's floor: a blow, a
foe's Flurry, a martial flurry, a tick, a torn wound, a rebound, and the side harms that can be made to hold alone (thorns of both
kinds, a gear element, an Elemental Weapon, a guard's share, Unraveled healing); in the facts, the log, the hit records and the
narrator's events, every figure on the held fighter is at most what it lost. Then every side_damage call in the code (its own list
of side harms, read from the syntax tree): no figure in a caller's words is worked out outside the harm's own figure unless it reads
the floor back.
Run: python tools/sim/floor_figures_842_test.py"""
import ast
import random
import re
import sys
from pathlib import Path
sys.path.insert(0, ".")
sys.path.insert(0, "tools")
import simlib
stub = simlib.Stub("warrior", 1)
simlib.install(stub)
SHOWN = simlib.quiet_console()
from engine import battlefield as bf
from engine import combat, streams
from engine import effects as fx
from engine.combat import Move

bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


def fighter(fid, side, hp=10 ** 6, dmg=12, name=None, **kw):
    attrs = {a: 12 for a in combat.ATTRIBUTES}
    return combat.Fighter(id=fid, name=name or fid, side=side, level=5, attrs=attrs, hp=hp, max_hp=kw.pop("max_hp", hp),
                          stamina=10 ** 4, max_stamina=10 ** 4, mana=10 ** 4, max_mana=10 ** 4, weapon_damage=dmg,
                          weapon_attrs=["strength"], hold=2, **kw)


def fight(*fs, **kw):
    f = combat.Combat(fighters=list(fs), record=True, serial="ff", **kw)
    combat.ensure_field(f)
    f.opened = True
    return f


STORY = re.compile(r"\bfor (\d+)\b|takes (\d+) of|\((\d+)\)|: (\d+)\b")
NUM = re.compile(r"(?<![\w.])(\d+)(?![\w%]| absorbed| percent| rounds?\b| more rounds| turns?\b)")


def figures_on(f, x, names) -> list[tuple[str, int]]:
    """Every figure shown of harm on x: its facts' damage and lost health and the numbers in their lines (the log), the figures of
    harm in the narrator's events that name it, and its hit records' final, bleed and figure."""
    out = []
    for fa in f.facts:
        if fa.on == x.id:
            for k in ("damage",):
                if k in fa.figures:
                    out.append((f"fact {fa.n} {k}", round(fa.figures[k])))
            if fa.figures.get("hp", 0) < 0:
                out.append((f"fact {fa.n} hp", round(-fa.figures["hp"])))
    for fa in f.facts:                                    # the log is the facts' lines (f817): each read on the one it is of
        if fa.on == x.id and fa.line:
            t = fa.line
            for n in sorted(names, key=len, reverse=True):
                t = t.replace(n, "")
            out += [(fa.line, int(m)) for m in NUM.findall(t)]
    for s in f.story:                                     # the narrator's events: a harm's figure on it is "for N", "takes N", "(N)", ": N"
        if combat.who(x) in s.lower() or x.name in s:
            out += [(s, int(next(g for g in m if g))) for m in STORY.findall(re.sub(r"\[h\d+\]", "", s))]
    for h in f.hits:
        if h.get("dfn") == x.name:
            out.append((f"hit {h['id']} final", int(h.get("final") or 0)))
            if h.get("bleed"):
                out.append((f"hit {h['id']} bleed", int(h["bleed"])))
            out += [(f"hit {h['id']} figure {h['figure']}", int(m)) for m in re.findall(r"(\d+) damage|\+(\d+) from", h.get("figure", "")) for m in m if m]
    return out


def held_on(f, x) -> bool:
    return any(fa.kind == "held" and fa.on == x.id for fa in f.facts)


def path(name, make, seeds=200):
    """make(seed) -> (fight, the fighter under the floor, its health before, the fighters' names); the first seed in which a floor held
    it, checked: no figure shown of harm on it above what it lost."""
    for seed in range(seeds):
        got = make(seed)
        if got is None:
            continue
        f, x, before, names = got
        if not held_on(f, x):
            continue
        lost = max(0, round(before - x.hp))
        over = [(where, n) for where, n in figures_on(f, x, names) if n > lost]
        check(f"{name}: held, and no figure shown of it is above the {lost} it lost", not over and x.alive, over[:6])
        return
    check(f"(a seed where the floor holds {name})", False)


def deathless(fid="e1", side="enemy", hp=5, name="the mark", **kw):
    x = fighter(fid, side, hp=hp, max_hp=100, name=name, **kw)
    x.legendary["deathless"] = 1
    return x


NAMES = ["Tamsin Reed", "the mark", "Ash", "Hammering Flurry"]
streams.begin(9, 1, "I fight.")


def blow(seed):
    p, x = fighter("player", "player", dmg=400, name="Tamsin Reed"), deathless()
    f = fight(p, x)
    bf.engage(f, p, x)
    combat.apply_damage(f, p, x, 1.0, "strikes", random.Random(seed))
    return f, x, 5, NAMES


def mentor_blow(seed):
    p, wolf = fighter("player", "player", hp=5, max_hp=100, name="Tamsin Reed"), fighter("e1", "enemy", dmg=40, name="wolf 1", weapon_name="bite")
    f = fight(p, wolf, floor_holder=combat.MENTOR)                                                    # (f1056)
    bf.engage(f, wolf, p)
    combat.apply_damage(f, wolf, p, 1.0, "attacks (bite)", random.Random(seed))
    return f, p, 5, NAMES + ["wolf 1"]


def perk_flurry(seed):
    p, x = fighter("player", "player", dmg=400, name="Tamsin Reed"), deathless()
    p.legendary["flurry"] = 100
    f = fight(p, x)
    bf.engage(f, p, x)
    combat.act_attack(f, p, x, random.Random(seed))
    return f, x, 5, NAMES


def martial_flurry(seed):
    p, x = fighter("player", "player", dmg=400, name="Tamsin Reed"), deathless()
    f = fight(p, x)
    bf.engage(f, p, x)
    combat.act_ability(f, p, Move(id="t_flurry", name="Hammering Flurry", effect="damage", tier="moderate", reach="melee", resource="stamina",
                                  attribute="strength", martial_form="flurry", hits=3), x, random.Random(seed))
    return f, x, 5, NAMES


def tick(seed):
    p, x = fighter("player", "player", name="Tamsin Reed"), deathless()
    f = fight(p, x)
    combat.add_status(f, x, "poisoned", 3, p)
    fx.set_strength(x, "poisoned", [500])
    combat.start_turn(x, f, random.Random(seed))
    return f, x, 5, NAMES


def torn(seed):
    p, x = fighter("player", "player", dmg=2, name="Tamsin Reed"), deathless(hp=60)
    f = fight(p, x)
    bf.engage(f, p, x)
    combat.add_status(f, x, "bleeding", 3, p)
    fx.set_strength(x, "bleeding", 900)
    combat.apply_damage(f, p, x, 0.05, "strikes", random.Random(seed))
    return f, x, 60, NAMES


def rebound(seed):
    p, x = fighter("player", "player", name="Tamsin Reed"), deathless(dmg=40)
    p.legendary["retribution"] = 100
    f = fight(p, x)
    bf.engage(f, x, p)
    combat.apply_damage(f, x, p, 1.0, "attacks (bite)", random.Random(seed))
    return f, x, 5, NAMES


def thorns(kind):
    def run(seed):
        p, x = fighter("player", "player", name="Tamsin Reed", armor=50), deathless(dmg=10)
        if kind == "thorns":
            p.legendary["thorns"] = 5000
        else:
            p.legendary.update({"thorn_pct": 5000, "thorn_flat": 500})
        f = fight(p, x)
        bf.engage(f, x, p)
        combat.apply_damage(f, x, p, 1.0, "attacks (bite)", random.Random(seed))
        return f, x, 5, NAMES
    return run


def gear_element(seed):
    p, x = fighter("player", "player", dmg=1, name="Tamsin Reed"), deathless(hp=60)
    p.bonuses = [combat.Bonus(modifies="fire_damage", trigger="always", magnitude=5000, flat=True)]
    f = fight(p, x)
    bf.engage(f, p, x)
    combat.apply_damage(f, p, x, 0.05, "strikes", random.Random(seed))
    return f, x, 60, NAMES


def elemental_weapon(seed):
    p, x = fighter("player", "player", dmg=1, name="Tamsin Reed"), deathless(hp=60)
    p.legendary["elemental_weapon"] = 10 ** 6
    f = fight(p, x)
    bf.engage(f, p, x)
    combat.apply_damage(f, p, x, 0.05, "strikes", random.Random(seed))
    return f, x, 60, NAMES


def guard_share(seed):
    p = fighter("player", "player", name="Tamsin Reed")
    p.legendary.update({"guarded": 90})
    ash, wolf = deathless("ally_ash", "ally", name="Ash"), fighter("e1", "enemy", dmg=400, name="wolf 1")
    f = fight(p, ash, wolf)
    bf.engage(f, wolf, p)
    combat.apply_damage(f, wolf, p, 1.0, "attacks", random.Random(seed))
    return f, ash, 5, NAMES + ["wolf 1"]


def unraveled(seed):
    p, x = fighter("player", "player", name="Tamsin Reed"), deathless()
    f = fight(p, x)
    fx.put_status(x, "unraveled", 3)
    combat.restore(f, x, 500, p, random.Random(seed))
    return f, x, 5, NAMES


for name, make in (("a blow", blow), ("the mentor's floor on a bite", mentor_blow), ("a Flurry (the perk)", perk_flurry),
                   ("a martial flurry's strikes", martial_flurry), ("a tick", tick), ("a torn wound", torn), ("a rebound", rebound),
                   ("Thorns (the passive)", thorns("thorns")), ("Thorns (the buff)", thorns("thorn_pct")),
                   ("a gear element's damage", gear_element), ("an Elemental Weapon", elemental_weapon),
                   ("a guard's share", guard_share), ("Unraveled healing", unraveled)):
    path(name, make)

# ---- every side harm the code has: its words carry no figure worked out outside the harm's own, unless that figure reads the floor back
ROOT = Path(__file__).resolve().parents[2]
sites, figured = [], []


def figure_nodes(node):
    return [n for n in ast.walk(node) if isinstance(n, ast.BinOp)
            or (isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id in ("round", "int", "float"))]


for rel in simlib.game_files(ROOT):                                 # (f788) the game's code, as every fence reads it
    src = (ROOT / rel).read_text(encoding="utf-8")
    for node in ast.walk(ast.parse(src)):
        if not (isinstance(node, ast.Call) and (getattr(node.func, "attr", None) == "side_damage" or getattr(node.func, "id", None) == "side_damage")):
            continue
        where = f"{Path(rel).as_posix()}:{node.lineno}"
        sites.append(where)
        for kw in node.keywords:
            if kw.arg not in ("told", "logged"):
                continue
            for fv in (n for n in ast.walk(kw.value) if isinstance(n, ast.FormattedValue)):
                text = ast.get_source_segment(src, fv) or ""
                if figure_nodes(fv) and "held_fact" not in text and "shown(" not in text:
                    figured.append(f"{where} {kw.arg}: {text}")
check(f"(the code's side harms, read from the syntax tree: {len(sites)} side_damage calls)", len(sites) >= 25, sites)
check("no side harm's words show a figure worked out apart from the harm's own, unless it reads the floor back", not figured, figured)

if bad:
    print(f"\n{len(bad)} FAILED", file=sys.__stdout__)
    sys.exit(1)
print("\nall passed", file=sys.__stdout__)
