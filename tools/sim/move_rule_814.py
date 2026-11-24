"""(f814) The moves' fixture (docs/design/42 row 2c): a grid of small fights, each one player round played through the fight
service (services/fight.py round) with a move, a step riding an attack, an improvised climb or a plain act beside a stored wind-up,
over every shape of ground the move's rule reads (one zone, an open way, a climb to a rise, a rise by an open way, hard ground, a
blocked way, a side zone, standing on a rise, a chain with hard going), and every fighter the rule tells apart (engaged or not, an
ally's line standing or stunned, the back row, slow, a fast foe, frozen, sure footed, pinned, a wind-up at them, covered, slow with
read_the_wind). Each case keeps every fighter's state, the log, what the narrator is told (story), the player's notes (told and the
outcome's), the facts and the hits. Recorded on the code before f814 drew the rule out, so the rule's callers are held to it.

    python tools/sim/move_rule_814.py --record     write tools/sim/fixtures/moves_814.json.gz (only on the code it must hold)
    python tools/sim/move_rule_814.py              compare: each case that moved, and its first difference"""
from __future__ import annotations

import gzip
import json
import random
import sys
import types
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT))
OUT = ROOT / "tools" / "sim" / "fixtures" / "moves_814.json.gz"

FIELDS = {          # zone id: tags; the ways (a, b, tags); where the player stands first
    "one": ({"a": []}, [], "a"),
    "open2": ({"a": [], "b": []}, [("a", "b", ["open"])], "a"),
    "climb": ({"a": [], "r": ["elevated"]}, [("a", "r", ["climb"])], "a"),
    "rise_open": ({"a": [], "r": ["elevated"]}, [("a", "r", ["open"])], "a"),
    "hard": ({"a": [], "b": ["difficult"]}, [("a", "b", ["open"])], "a"),
    "blocked": ({"a": [], "r": ["elevated"]}, [("a", "r", ["blocked"])], "a"),
    "three": ({"a": [], "b": [], "c": ["cover"]}, [("a", "b", ["open"]), ("a", "c", ["open"])], "a"),
    "on_rise": ({"r": ["elevated"], "a": []}, [("r", "a", ["open"])], "r"),
    "chain": ({"a": [], "b": ["difficult"], "c": []}, [("a", "b", ["open"]), ("b", "c", ["open"])], "a"),
    "far_rise": ({"a": [], "b": [], "r": ["elevated"]}, [("a", "b", ["open"]), ("b", "r", ["open"])], "a"),
    "none": ({}, [], ""),                          # no field at all: an old save, a bare fight
}
GRID = ("one", "open2", "climb", "rise_open", "hard", "blocked", "three", "on_rise", "chain")     # the first 882 cases' ground
SETUPS = ("engaged", "apart", "near", "holder", "holder_stunned", "back_row", "slow", "fast_foe", "frozen", "sure", "pinned",
          "windup", "windup_cover", "windup_slow", "windup_wind")
ACTS = ("closer", "back", "high_ground", "advance", "withdraw", "climb", "attack", "defend")
EXTRA = ([(f, "frozen_apart", a) for f in ("open2", "chain", "climb") for a in ("closer", "back", "high_ground", "advance", "withdraw")]
         + [(f, s, a) for f in ("open2", "climb") for s in ("frost1", "frost2") for a in ("closer", "back", "high_ground", "withdraw")]
         + [("far_rise", "shift", a) for a in ("high_ground", "closer", "back")]
         + [(f, s, a) for f in ("open2", "three") for s in ("two_foes", "three_foes") for a in ("back", "withdraw")]
         + [("none", s, a) for s in ("engaged", "near") for a in ("closer", "back", "high_ground")]
         + [("far_rise", s, a) for s in ("shadow_home", "shadow_away") for a in ("high_ground", "closer")])


def cases() -> list[dict]:
    out = []
    for fld in GRID:
        for setup in SETUPS:
            for act in ACTS:
                if act in ("attack", "defend") and not setup.startswith("windup"):
                    continue
                out.append({"id": f"{fld}/{setup}/{act}", "field": fld, "setup": setup, "act": act, "seed": len(out)})
    for fld, setup, act in EXTRA:                  # added after the first 882, which keep their seeds and come out as before
        out.append({"id": f"{fld}/{setup}/{act}", "field": fld, "setup": setup, "act": act, "seed": len(out)})
    return out


def _man(fid, side, hp=4000, hold=1, pace="normal", reach="melee", rank="normal"):
    from engine import combat
    return combat.Fighter(id=fid, name=fid, side=side, level=5, attrs={a: 10 for a in combat.ATTRIBUTES}, hp=hp, max_hp=hp,
                          stamina=100, max_stamina=100, reach=reach, hold=hold, pace=pace, rank=rank, weapon_damage=8)


def build(case: dict):
    """The case's fight, before its round: (fight, the player's fighter)."""
    from engine import battlefield as bf
    from engine import combat
    from engine import effects as fx
    zones, edges, here = FIELDS[case["field"]]
    setup = case["setup"]
    if setup == "shadow_away":
        here = "r"
    p = _man("player", "player", pace="slow" if setup in ("slow", "windup_slow", "windup_wind") else "normal")
    e1 = _man("e1", "enemy", rank="elite" if setup.startswith("windup") else "normal")
    people = [p, e1]
    other = next((z for z in zones if z != here), here)
    far = "c" if "c" in zones and case["field"] == "chain" else other
    if setup in ("holder", "holder_stunned", "back_row", "windup_cover"):
        people.append(_man("h1", "ally"))
    if setup == "fast_foe":
        people.append(_man("e2", "enemy", pace="fast"))
    if setup in ("two_foes", "three_foes"):
        people += [_man("e2", "enemy")] + ([_man("e4", "enemy")] if setup == "three_foes" else [])
    if case["field"] == "three":
        people.append(_man("e3", "enemy", reach="ranged", hold=0))
    f = combat.Combat(fighters=people)
    f.battlefield = bf.Battlefield(zones={z: bf.BattleZone(id=z, name=f"zone {z}", tags=t) for z, t in zones.items()},
                                   edges=[bf.BattleEdge(a=a, b=b, tags=t) for a, b, t in edges], start=here) if zones else None
    f.record = True
    f.round = 2
    for x in people:
        x.zone_id, x.row, x.move_round = here, "front", 0
    if f.battlefield is not None and f.battlefield.zones[here].has("elevated"):
        p.position_tags.append("elevated")
    e3 = f.get("e3")
    if e3 is not None:
        e3.zone_id, e3.row = "b", "back"
    if setup in ("apart", "frozen_apart"):
        e1.zone_id = far
    elif setup == "back_row":
        p.row, p.hold = "back", 0
        bf.engage(f, e1, f.get("h1"))
    elif setup != "near":
        bf.engage(f, e1, p)
    if setup == "holder_stunned":
        fx.put_status(f.get("h1"), "stunned", 2)
    if setup == "fast_foe":
        bf.engage(f, f.get("e2"), p)
    if setup in ("two_foes", "three_foes"):
        for x in people[2:]:
            bf.engage(f, x, p)
    if setup in ("frozen", "frozen_apart"):
        fx.put_status(p, "frostwelded", 3)
    if setup in ("frost1", "frost2"):
        fx.put_status(p, "frostwelded", 1 if setup == "frost1" else 2)
    if setup == "shift":
        p.hold = 0
        p.moves = [combat.Move(id="slip", name="Slip Away", effect="mobility", movement="shift", tier="moderate", reach="self",
                               resource="stamina")]
    if setup in ("shadow_home", "shadow_away"):
        p.shadow = {"zone": "r" if setup == "shadow_home" else "a", "row": "front", "until": f.round, "move": "shadowmark",
                    "cooldown": 3}
    if setup == "sure":
        p.legendary["sure_footed"] = 1
    if setup == "pinned":
        p.counters["pinned"] = f.round
    if setup == "windup_wind":
        p.legendary["read_the_wind"] = 1
    if setup.startswith("windup"):
        e1.winding = {"target": p.id, "round": 1}
    if setup == "windup_cover":
        f.get("h1").covering = p.id
    return f, p


def intent_of(case: dict):
    from services.fight import RoundIntent
    act = case["act"]
    if act in ("closer", "back", "high_ground"):
        return RoundIntent(kind="move", move=act, target="e1", words=f"I move {act}", movement="slip" if case["setup"] == "shift" else "")
    if act in ("advance", "withdraw"):
        return RoundIntent(kind="attack", step=act, target="e1", words=f"I {act} and strike")
    if act == "climb":
        return RoundIntent(kind="other", target="e1", words="I scramble up somewhere higher", effect="gain_position")
    return RoundIntent(kind=act, target="e1", words=f"I {act}")


def service(rng):
    from services.fight import FightService
    held = types.SimpleNamespace(player=types.SimpleNamespace(party=[], character=None))
    return FightService(None, None, None, rng, held, None, lambda: 0)


FIELDS_KEPT = ("hp", "stamina", "mana", "zone_id", "row", "position_tags", "engaged_with", "move_round", "statuses", "winding",
               "covering", "defending", "alive", "fled", "counters", "legendary")


def snap(f, out) -> dict:
    """The fight as it stands, copied now (JSON as it reads back)."""
    return json.loads(json.dumps(_snap(f, out), default=str, sort_keys=True))


def _snap(f, out) -> dict:
    return {"round": f.round, "over": f.over,
            "fighters": {x.id: {k: getattr(x, k) for k in FIELDS_KEPT} for x in f.fighters},
            "log": list(f.log), "story": list(f.story), "told": list(f.told),
            "facts": [x.model_dump() for x in f.facts], "hits": list(f.hits),
            "outcome": {"kind": out.kind, "notes": list(out.notes), "over": out.over} if out is not None else None}


def play(case: dict) -> dict:
    """One case: its fight built, its round played, its record (as JSON reads it back)."""
    from engine import streams
    streams.begin(814, 1000 * (case["seed"] + 1), f"case:{case['id']}")     # each case its own dice, whatever ran before it
    f, _p = build(case)
    rng = random.Random(8140 + case["seed"])
    before = snap(f, None)
    out = service(rng).round(f, intent_of(case))
    return {"before": before, "after": snap(f, out)}


def record_all() -> dict:
    return {c["id"]: play(c) for c in cases()}


def load() -> dict:
    with gzip.open(OUT, "rt", encoding="utf-8") as fh:
        return json.load(fh)


def first_difference(a, b, path: str = "") -> str:
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(set(a) | set(b)):
            d = first_difference(a.get(k), b.get(k), f"{path}.{k}")
            if d:
                return d
        return ""
    if isinstance(a, list) and isinstance(b, list):
        for i, (x, y) in enumerate(zip(a, b)):
            d = first_difference(x, y, f"{path}[{i}]")
            if d:
                return d
        return f"{path}: {len(a)} items, then {len(b)}" if len(a) != len(b) else ""
    return "" if a == b else f"{path}: {a!r} then {b!r}"


def install() -> None:
    import simlib
    simlib.install(simlib.Stub("warrior", 1))


def main() -> int:
    install()
    if "--record" in sys.argv:
        OUT.parent.mkdir(parents=True, exist_ok=True)
        rec = record_all()
        with gzip.open(OUT, "wt", encoding="utf-8") as fh:
            json.dump(rec, fh, sort_keys=True)
        print(f"recorded {len(rec)} cases to {OUT.relative_to(ROOT).as_posix()}")
        return 0
    old, moved = load(), 0
    for c in cases():
        d = first_difference(old.get(c["id"]), play(c))
        if d:
            moved += 1
            print(f"{c['id']}: {d}")
    print(f"{len(old)} cases, {moved} moved")
    return 1 if moved else 0


if __name__ == "__main__":
    sys.exit(main())
