"""(f809) The inventory of a fight's facts (docs/design/42 row 2a): fights played through the real scene under the stub, with every
kind of action a player can take, and every change of a fighter's state between two lines answered by a fact (engine/facts.py), or
counted against the allowance below, the changes the sweep (f810) is to answer. The list of what is missing is made here, by playing,
not by reading the code.

The grid is the fight fixtures' (tools/sim/fight_fixtures.py cases: every family, every combat mechanic, every status, the boss kits,
hires, the ranks); the chooser cycles through the kinds of action (attack, each ability, closer, back, high ground, defend, interpose,
an improvisation, words, taming) and some fights end in flight. Matching, per fighter between two lines:
  hp       the sum of the facts' hp figures on it is the change in its health (to a hundredth a fact)
  mana     a fact naming it carries a mana figure of the same sign
  zone     a move fact by it ends in the zone it is in
  status   a status fact on it gained the status it now has (and, f810, lost the one it no longer has)
  fell     a fall or a leaving fact on it; fled or yielded: a leaving or a flight; gone from the fight: a leaving; arrived: an arrival
  turn     the player's line is answered by at least one fact by the player
Run by hand: python tools/sim/round_facts.py [SHARD...] prints every unanswered change."""
from __future__ import annotations

import collections
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "tools" / "sim"))

SHARDS = 2
MAX_LINES = 12
# (f809) What the sweep (f810) is to answer: each change kind this grid still meets with no fact, how many times in each shard, and
# why. A count may only fall: the test fails when a kind is met more often than written here, when it is met less often and the
# count is not lowered, or when a kind not named here is met at all. CEILING is the allowance's whole when f809 was built: the
# allowance may never add up to more.
ALLOWANCE: dict[str, tuple[dict[int, int], str]] = {
    "mana": ({0: 47, 1: 36}, "an ability's cost and its refunds (the pay block of engine/combat.py act_ability), Soul Harvest, a mana "
                             "siphon, a relic's mana, a draught's: none has a fact until an ability's use is its own fact"),
    "status_lost": ({0: 25, 1: 21}, "every way a status ends: worn off at a turn's start (engine/combat.py start_turn), stood up from "
                                    "prone, Unyielding, surprise spent, befuddlement spent, a cure, a burst, a wound closed"),
    "guard": ({0: 43, 1: 32}, "a guard set, an interposing, a stance taken (engine/combat.py act_defend, act_interpose, act_ability's "
                              "defense branch, a companion's guard)"),
    "winding_begun": ({0: 8, 1: 7}, "a foe's wind-up begun (engine/combat.py enemy_turn)"),
    "winding_ended": ({0: 7, 1: 6}, "a wind-up landed, found nothing, found air, taken by a coverer, or interrupted "
                                    "(engine/combat.py resolve_telegraph, engine/effects.py winding_cancel, engine/martial.py)"),
    "turn": ({0: 138, 1: 99}, "a player's line whose only outcomes are the sweep's: an ability used for a buff, a stance or a "
                              "control resisted, a guard, an interposing, a turn lost, an improvisation, a tame refused"),
}
CEILING = 469
# (f809) Changes this grid does not meet, made outside the homes, that the sweep (f810) must also give a fact; no count, since nothing
# here plays them, so f810's list is whole in one place.
UNMET: dict[str, str] = {
    "engine/combat.py act_ability (Overchannel)": "health paid in blood when the mana runs short",
    "engine/spellcraft.py Blood Price": "health a spell costs its caster",
    "engine/relics.py tick": "a relic buff's drain on its wearer's health",
    "engine/healing.py cast (transfer)": "the life a transfer heal costs its caster",
    "engine/healing.py cast (rescue)": "a fallen ally revived, health set outside restore and mend",
    "engine/combat.py act_ability (stoneform)": "Stoneform's slowing, put on raw",
    "engine/combat.py surprise": "unaware, put on raw (and its end at the foe's first turn)",
    "engine/combat_perks.py Plaguebearer": "statuses carried to a neighbour, put on raw",
    "engine/spellcraft.py burning": "a fire spell's burning, put on raw",
    "engine/spellcraft.py contagion": "a dead fighter's stacks spread to a neighbour, put on raw",
}


def cases() -> list[dict]:
    import fight_fixtures
    out = []
    for c in fight_fixtures.cases():
        c = dict(c)
        c["flee_at"] = 5 if c["n"] % 6 in (4, 5) else 0             # some fights end in the player's own flight
        out.append(c)
    return out


def shard_of(case: dict) -> int:
    return case["n"] % SHARDS


ACTIONS = ("attack", "ability", "back", "ability", "defend", "closer", "ability", "other", "interpose", "high_ground", "talk",
           "ability", "tame", "attack")


def intent_for(f, r: int, case: dict) -> dict:
    """The r-th line's intent: the cycle of kinds, each ability in turn, flight when the case's line comes."""
    foes = list(f.enemies())
    target = foes[0].id if foes else ""
    if case["flee_at"] and r >= case["flee_at"]:
        return {"kind": "flee"}
    if case.get("plain"):                                       # the deeds' test: blows alone, to win
        return {"kind": "attack", "target": target}
    kind = ACTIONS[r % len(ACTIONS)]
    p = f.player
    if kind == "ability":
        moves = [m for m in (p.moves if p else []) if getattr(m, "id", "")]
        if moves:
            m = moves[(r // len(ACTIONS) + r) % len(moves)]
            return {"kind": "ability", "ability": m.id, "target": target}
        return {"kind": "attack", "target": target}
    if kind in ("back", "closer", "high_ground"):
        return {"kind": "move", "move": kind, "target": target}
    if kind == "interpose":
        allies = f.allies()
        return {"kind": "interpose", "target": allies[0].id} if allies else {"kind": "defend"}
    if kind == "other":
        return {"kind": "other", "target": target, "summary": "I kick sand into its eyes"}
    if kind == "talk":
        return {"kind": "talk", "approach": "intimidate", "target": target}
    if kind == "tame":
        return {"kind": "tame", "target": target}
    return {"kind": kind, "target": target}


def snap(f) -> dict:
    """Each fighter's state as the inventory reads it, by id."""
    return {x.id: {"hp": float(x.hp), "mana": float(x.mana), "zone": x.zone_id, "elevated": "elevated" in x.position_tags,
                   "statuses": set(x.statuses), "defending": bool(x.defending), "covering": x.covering, "winding": bool(x.winding),
                   "alive": x.alive, "fled": bool(x.fled), "surrendered": bool(x.surrendered), "name": x.name, "side": x.side}
            for x in f.fighters}


def answer(before: dict, after: dict, facts: list, actor: str) -> list[tuple[str, str, str]]:
    """Every change between the two snapshots no fact answers: (kind, fighter id, what)."""
    out = []
    on = collections.defaultdict(list)
    by = collections.defaultdict(list)
    for x in facts:
        on[x.on].append(x)
        by[x.by].append(x)
    for fid, a in before.items():
        b = after.get(fid)
        mine = on.get(fid, [])
        if b is None:
            if not any(x.kind == "leave" for x in mine):
                out.append(("gone", fid, a["name"]))
            continue
        if b["alive"] != a["alive"]:
            if not b["alive"] and not any(x.kind in ("fall", "leave") for x in mine):
                out.append(("fell", fid, a["name"]))
            if b["alive"] and not any(x.kind == "leave" and x.result == "yielded" for x in mine):
                out.append(("rose", fid, a["name"]))
        got = sum(x.figures.get("hp", 0.0) for x in mine if not isinstance(x.figures.get("hp", 0.0), str))
        if abs((b["hp"] - a["hp"]) - got) > 0.02 * (1 + len(mine)) and not (not a["alive"] and not b["alive"]):
            out.append(("hp", fid, f"{a['name']}: {a['hp']:.2f} -> {b['hp']:.2f}, facts {got:+.2f}"))
        dm = b["mana"] - a["mana"]
        if abs(dm) >= 0.5:
            near = [x for x in mine + by.get(fid, []) if isinstance(x.figures.get("mana"), float) and x.figures["mana"] * dm > 0]
            if not near:
                out.append(("mana", fid, f"{a['name']}: {a['mana']:.1f} -> {b['mana']:.1f}"))
        if b["zone"] != a["zone"]:
            moves = [x for x in by.get(fid, []) if x.kind == "move"]
            if not moves or moves[-1].figures.get("to") != b["zone"]:
                out.append(("zone", fid, f"{a['name']}: {a['zone']} -> {b['zone']}"))
        elif b["elevated"] != a["elevated"] and not any(x.kind == "move" for x in by.get(fid, [])):
            out.append(("elevated", fid, a["name"]))
        for s in sorted(b["statuses"] - a["statuses"]):
            if not any(x.kind == "status" and x.result == "gained" and x.what == s for x in mine):
                out.append(("status_gained", fid, f"{a['name']}: {s}"))
        for s in sorted(a["statuses"] - b["statuses"]):
            if b["alive"] and not any(x.kind == "status" and x.result == "lost" and x.what == s for x in mine):
                out.append(("status_lost", fid, f"{a['name']}: {s}"))
        if (b["fled"] and not a["fled"]) or (b["surrendered"] and not a["surrendered"]):
            if not any(x.kind in ("leave", "flight") for x in mine + by.get(fid, [])):
                out.append(("fled", fid, a["name"]))
        if (b["defending"] and not a["defending"]) or (b["covering"] and b["covering"] != a["covering"]):
            if not any(x.kind == "guard" for x in by.get(fid, [])):
                out.append(("guard", fid, a["name"]))
        if b["winding"] and not a["winding"] and not any(x.kind == "winding" for x in by.get(fid, [])):
            out.append(("winding_begun", fid, a["name"]))
        if a["winding"] and not b["winding"] and not any(x.kind == "winding" for x in by.get(fid, [])):
            out.append(("winding_ended", fid, a["name"]))
    for fid, b in after.items():
        if fid not in before and not any(x.kind == "arrive" for x in on.get(fid, [])):
            out.append(("arrived", fid, b["name"]))
    if actor and not by.get(actor):
        out.append(("turn", actor, ""))
    return out


def play(shard: int, sink: dict) -> None:
    """Every case of the shard, in one campaign. sink gets: unanswered [(case, line, kind, id, what)], ids (every fact's by and on
    naming no fighter that was in the fight), lines (how many lines were played), facts (how many facts were seen), kinds."""
    import os
    import shutil
    import simlib
    stub = simlib.Stub("warrior", 1)
    simlib.install(stub)
    simlib.quiet_console()
    from engine import crashlog
    faults = sink.setdefault("faults", [])
    real_record = crashlog.record

    def record_fault(exc, where, **context):
        faults.append(f"{where}: {type(exc).__name__}: {exc}"[:200])
        return real_record(exc, where, **context)

    crashlog.record = record_fault
    name = f"round_facts_{shard}_{os.getpid()}"
    shutil.rmtree(simlib.saves_path(name), ignore_errors=True)
    game = None
    try:
        game = simlib.campaign(name, cls="warrior", seed=809, location="parth")
        game.scene.enter("parth")
        for case in cases():
            if shard_of(case) == shard:
                play_case(game, stub, case, sink)
    finally:
        crashlog.record = real_record
        if game is not None:
            game.close()
        shutil.rmtree(simlib.saves_path(name), ignore_errors=True)


def play_case(game, stub, case: dict, sink: dict) -> None:
    import fight_fixtures as FF
    import simlib
    from engine import bosses, combat, streams
    from scenes import combat_scene as cs
    ws, store = game.scene, game.store
    char, _ = simlib.make_character(case["cls"], random.Random(1000 + case["n"]))
    char.level = case["level"]
    ws.player.character = char
    ws.player.party = FF._hires(case["hires"], case["level"])
    ws.player.party_mode = "with"
    store.meta.minutes = 600 + 10 * case["n"]
    store.meta.turn = 1 + 100 * case["n"]
    store.save_meta()
    store.save_player(ws.player)
    ws.combat = None
    seed = store.meta.seed
    base = 100000 * (case["n"] + 1)
    streams.begin(seed, base, f"case:{case['id']}")
    creature = ws.world.bestiary[case["creature"]]
    foes = [combat.fighter_from_creature(creature, case["foe_level"], case["rank"], f"e{i + 1}", name=f"{creature.name} {i + 1}")
            for i in range(case["count"])]
    if case["boss"]:
        kit, tier = case["boss"]
        foes[0].boss = bosses.make(kit, tier, foes[0].name)
    if case["start_hp"] < 1.0:
        foes[0].hp = max(1, round(foes[0].max_hp * case["start_hp"]))
    sc = cs.CombatScene.begin(ws, creature, foes, "It is on you:")
    ws.combat = sc
    fight = sc.fight
    me = fight.player
    if case["player_hp"] != 1:
        me.max_hp = me.max_hp * case["player_hp"]
        me.hp = me.max_hp
    for m, v in case["mechanics"].items():
        me.legendary[m] = me.legendary.get(m, 0) + v
        me.mech_names.setdefault(m, m.replace("_", " ").title())
    for i, s in enumerate(case["statuses"]):
        target = fight.enemies()[0] if i % 2 == 0 and fight.enemies() else me
        combat.add_status(fight, target, s, 3, source=me if target is not me else (fight.enemies() or [None])[0])
    store.save_combat(sc.to_json())
    live = {"fight": fight}
    turn = {"r": 0}

    def choose(u, k):
        f = ws.combat.fight if ws.combat is not None else live["fight"]
        return intent_for(f, turn["r"], case)

    stub.a_CombatIntent = choose
    real_resume = cs.CombatScene.resume

    def resume(ws_, raw):
        scene = real_resume(ws_, raw)
        if scene is not None:
            live["fight"] = scene.fight
        return scene

    cs.CombatScene.resume = resume
    seen_ids: set[str] = set(x.id for x in fight.fighters)
    try:
        for r in range(MAX_LINES):
            if ws.combat is None:
                break
            f0 = ws.combat.fight
            before, n0, actor = snap(f0), getattr(f0, "fact_seq", 0), f0.player.id
            round0 = f0.round
            streams.begin(seed, base + r + 1, f"round:{r + 1}")
            ws.turn("I fight on")
            turn["r"] += 1
            f1 = ws.combat.fight if ws.combat is not None else live["fight"]
            live["fight"] = f1
            seen_ids |= {x.id for x in f1.fighters}
            new = [x for x in getattr(f1, "facts", []) if x.n > n0]
            played = f1.round != round0 or f1.over or bool(new)
            sink["lines"] = sink.get("lines", 0) + 1
            sink["facts"] = sink.get("facts", 0) + len(new)
            for x in new:
                sink.setdefault("kinds", collections.Counter())[f"{x.kind}:{x.result}"] += 1
                for who in (x.by, x.on):
                    if who and who not in seen_ids:
                        sink.setdefault("ids", []).append((case["id"], r + 1, x.kind, who))
            for kind, fid, what in answer(before, snap(f1), new, actor if played else ""):
                sink.setdefault("unanswered", []).append((case["id"], r + 1, kind, fid, what))
    finally:
        cs.CombatScene.resume = real_resume
    if ws.combat is not None:
        store.save_combat(None)
        ws.combat = None


def run(shards: list[int]) -> dict:
    sink: dict = {}
    for s in shards:
        play(s, sink)
    return sink


def tally(sink: dict) -> collections.Counter:
    return collections.Counter(u[2] for u in sink.get("unanswered", []))


def shard_test(shard: int, check) -> None:
    """(f809) A suite test for one shard: every change answered, or counted in the allowance for its kind."""
    sink = run([shard])
    got = tally(sink)
    print(f"  shard {shard}: {sink.get('lines', 0)} lines played, {sink.get('facts', 0)} facts; unanswered by kind: {dict(got)}",
          file=sys.__stdout__)
    check(f"the allowance adds up to no more than it did when f809 was built ({CEILING})",
          sum(n for counts, _ in ALLOWANCE.values() for n in counts.values()) <= CEILING)
    for kind in sorted(set(got) | set(ALLOWANCE)):
        n = got.get(kind, 0)
        samples = [u for u in sink.get("unanswered", []) if u[2] == kind][:4]
        if kind not in ALLOWANCE:
            check(f"shard {shard}: every '{kind}' change is answered by a fact", False, (n, samples))
            continue
        cap = ALLOWANCE[kind][0].get(shard, 0)
        check(f"shard {shard}: '{kind}' unanswered no more often than the allowance ({cap}), the sweep's (f810)", n <= cap, (n, samples))
        check(f"shard {shard}: ...and where it has fallen, the allowance is lowered ({kind} met {n})", n >= cap, (n, cap))
    check(f"shard {shard}: every fact names fighters by the ids of those in the fight", not sink.get("ids"), sink.get("ids", [])[:5])
    check(f"shard {shard}: no line of its fights was rolled back by a fault", not sink.get("faults"), sink.get("faults", [])[:3])
    check(f"shard {shard}: the fights were played and wrote facts", sink.get("lines", 0) > 100 and sink.get("facts", 0) > 100,
          (sink.get("lines"), sink.get("facts")))
    kinds = sink.get("kinds", {})
    for k in ("blow:hit", "blow:miss", "harm:dealt", "heal:restored", "status:gained", "fall:fell", "move:crossed", "leave:fled",
              "flight:escaped"):
        check(f"shard {shard}: the grid met {k}", kinds.get(k, 0) > 0, dict(kinds))


def main() -> int:
    shards = [int(a) for a in sys.argv[1:]] or list(range(SHARDS))
    sink = run(shards)
    for kind, n in sorted(tally(sink).items()):
        print(f"{kind}: {n}")
        for u in [u for u in sink["unanswered"] if u[2] == kind][:6]:
            print("   ", u)
    print("facts by kind:", dict(sink.get("kinds", {})))
    print("lines", sink.get("lines"), "facts", sink.get("facts"), "faults", len(sink.get("faults", [])))
    return 0


if __name__ == "__main__":
    sys.exit(main())
