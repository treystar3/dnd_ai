"""(f1056) What someone watching a fight can see a fighter do (docs/design/87): what is worth a word at a round's end (notices), and what
there is to say once it is over (review; of several, together), for any fight and any fighter of it, by id. Read from the fight's own record
(Combat.facts, engine/facts.py) and what the fight knows now (who is up, what is ready); it decides nothing, changes nothing and names no
one. A record trimmed for length (facts.trim) is counted as far back as it goes, and with its beginning gone no one is said to have never
done a thing. Its numbers are data/rules/noticing.yaml."""
from __future__ import annotations

from pathlib import Path

from core import yamlio
from engine import battlefield, facts, inventory, martial, spells, techniques
from engine import combat as C

N = yamlio.safe_load((Path(__file__).resolve().parent.parent / "data" / "rules" / "noticing.yaml").read_text(encoding="utf-8"))
SHARES, COUNTS = ("low", "hardly", "badly"), ("split_rounds", "unused_rounds", "open_hits", "open_rounds")
NAMED = ("uses ", "unleashes ")     # (f1056) a blow's label says an ability's name after these; any label not here or below is a plain blow's
CARRIED = ("strikes again at", "sweeps on into", "arcs on to", "cleaves on into", "cleaves into", "ricochets into", "carries on into",
           "is struck by another head against", "answers with", "strikes", "smites", "rends", "engulfs", "follows through")   # what came before it
IN_COURSE = ("blow", "unnamed", "lightning")      # (f1056) the harms (combat.yaml harms) a deed does in its own course; the rest work later
NOTICES = ("held", "low", "first_down", "split", "unused", "open")       # what notices() may hold
UNSEEN = {"guards": 0, "used": [], "unused": "", "downs": 0, "hurt": 0.0, "drank": False, "killed_with": None, "split": False, "stayed": False,
          "spared": 0, "kills": 0}      # the review of no fight. killed_with: None while no foe has gone down, "" when no ability of theirs did it


def notices(combat, me, drinks=()) -> dict[str, dict]:
    """What is worth a word at the end of the round just decided, each with the figures its words need; {} for one out of the fight.
    me: a fighter or its id. drinks: the names of what they carry that heals (engine/inventory.py fight_healer)."""
    me, now, out = _fighter(combat, me), facts.decided(combat), {}
    if me is None or not C.in_fight(combat, me):
        return out
    up = {x.id for x in combat.foes_of(me) if not x.surrendered}     # (f1056) one who yields as a won fight ends has not left it
    held, struck, down = _held(combat, me), _split(combat, me, now), _first_down(combat, me)
    if now in held:
        out["held"] = {"times": len(held)}
    if drinks and _low(me, me.hp):
        out["low"] = {}
    if down is not None and combat.facts[down].round == now and (what := _brought_down(combat, me, down)) is not None:
        out["first_down"] = {"what": what, "left": len(up)}
    if struck and struck <= up:
        out["split"] = {"foes": len(struck)}
    if ability := _unused(combat, me, now):
        out["unused"] = {"ability": ability}
    if bites := _open(combat, me, now):
        out["open"] = {"bites": bites}
    return out


def review(combat, me) -> dict:
    """What there is to say of how they fought, once a fight is over."""
    me = _fighter(combat, me)
    if me is None:
        return dict(UNSEEN)
    foes, down = [x for x in combat.fighters if battlefield.hostile(me, x)], _first_down(combat, me)
    return {"guards": _guards(combat, me), "used": list(dict.fromkeys(n for f in combat.facts if f.by == me.id and (n := _deed(me, f)))),
            "unused": _unused(combat, me, facts.decided(combat)), "downs": len(_held(combat, me)),
            "hurt": round(_lost(combat, me) / max(1, me.max_hp), 3), "drank": _drank(combat, me),
            "killed_with": None if down is None else _brought_down(combat, me, down) or "",
            "split": any(_split(combat, me, rnd) for rnd in range(1, facts.decided(combat) + 1)), "stayed": _stayed(combat, me),
            "spared": sum(x.alive and bool(x.surrendered or x.unconscious_round) for x in foes),
            "kills": sum(not x.alive and any((f.kind, f.on, f.by) == ("fall", x.id, me.id) for f in combat.facts) for x in foes)}


def together(first: dict, then: dict) -> dict:
    """What there is to say of two fights, one after the other, from the review of each."""
    used = list(dict.fromkeys([*first["used"], *then["used"]]))
    return {**{k: round(first[k] + then[k], 3) for k in ("guards", "downs", "hurt", "spared", "kills")},
            **{k: first[k] or then[k] for k in ("drank", "split", "stayed")}, "used": used,
            "unused": next((x["unused"] for x in (first, then) if x["unused"] not in ("", *used)), ""),
            "killed_with": then["killed_with"] if first["killed_with"] is None else first["killed_with"]}


def words(seen: dict) -> dict:
    """A review as the `when` of a row asks of it: how many abilities were used, and how badly the blows hurt them."""
    touched = "hardly" if seen["hurt"] < N["hardly"] else "badly" if seen["hurt"] >= N["badly"] else "some"
    return {**seen, "used": len(seen["used"]), "touched": touched}


def _fighter(combat, who):
    return combat.get(who if isinstance(who, str) else who.id)


def _foe(combat, me, fid: str) -> bool:
    x = combat.get(fid)
    return x is not None and battlefield.hostile(me, x)


def _landed(combat, upto: int, rounds: int) -> list:
    """The blows that landed in the last `rounds` rounds, up to this one."""
    return [f for f in combat.facts if f.kind == "blow" and f.result in martial.LANDS and upto - rounds < f.round <= upto]


def _held(combat, me) -> set[int]:
    """The rounds in which a floor held for them: however many blows of one it stopped, they went down in it once."""
    return {f.round for f in combat.facts if f.kind == "held" and f.on == me.id}


def _guards(combat, me) -> int:
    """How often they guarded, themselves or someone they stood in front of."""
    return sum(f.kind == "guard" and f.by == me.id and f.result in ("defend", "interpose") for f in combat.facts)


def _whole(combat) -> bool:
    """Whether the record still has its beginning: only then is what it does not hold a thing never done."""
    return min((f.n for f in combat.facts), default=0) == 1


def _low(me, hp: float) -> bool:
    """Whether this much health is at or under `low` of theirs."""
    return round(hp, 1) <= round(N["low"] * me.max_hp, 1)


def _first_down(combat, me) -> int | None:
    """Where the record holds the first of their foes going down, whoever did it: it fell, or was left breathing (Hunter's Mercy)."""
    return next((i for i, f in enumerate(combat.facts) if _foe(combat, me, f.on)
                 and (f.kind == "fall" or (f.kind, f.what) == ("held", "hunters_mercy"))), None)


def _struck(combat, me, upto: int, rounds: int) -> list[set[str]]:
    """The foes they struck in each of the last `rounds` rounds in which they struck any, up to this one."""
    each: dict[int, set[str]] = {}
    for f in _landed(combat, upto, rounds):
        if f.by == me.id and _foe(combat, me, f.on):
            each.setdefault(f.round, set()).add(f.on)
    return list(each.values())


def _stayed(combat, me) -> bool:
    """Whether the first of their foes to go down is one they struck in every round they struck anyone, over two rounds or more."""
    down = _first_down(combat, me)
    if down is None or combat.facts[down].by != me.id:
        return False
    rounds = _struck(combat, me, combat.facts[down].round, combat.facts[down].round)
    return len(rounds) > 1 and all(combat.facts[down].on in r for r in rounds)


def _split(combat, me, rnd: int) -> set[str]:
    """The foes they struck of late as this round ended, one at a time, when they are two or more, all still up, and none was down yet. A
    round whose blows went to several at once is no going from one to the next."""
    struck = set().union(*(r for r in _struck(combat, me, rnd, N["split_rounds"]) if len(r) == 1))
    left = {f.on for f in combat.facts if f.kind == "leave" and f.round <= rnd}
    down = _first_down(combat, me)
    return struck if len(struck) > 1 and not struck & left and (down is None or combat.facts[down].round > rnd) else set()


def _open(combat, me, now: int) -> int:
    """How many blows they have taken in all, when enough came of late from more than one foe and they have never guarded."""
    taken = [f for f in _landed(combat, now, now) if f.on == me.id and _foe(combat, me, f.by)]
    late = [f.by for f in taken if f.round > now - N["open_rounds"]]
    return len(taken) if len(late) >= N["open_hits"] and len(set(late)) > 1 and not _guards(combat, me) and _whole(combat) else 0


def _unused(combat, me, now: int) -> str:
    """The ability they have left unused, when every blow they struck was a plain one, over rounds enough since they came."""
    harmless = {"", *(m.name for m in me.moves if m.effect not in ("damage", "relic")),
                *(techniques.name_of(t, me.level) for t in techniques.kit(me.ally_role) if t["does"] in techniques.SUPPORT)}
    mine = [f for f in combat.facts if f.by == me.id]
    other = any((_deed(me, f) or "") not in harmless or (f.kind, f.what) == ("improvised", "damage") for f in mine)
    came = next((f.round for f in combat.facts if f.kind == "arrive" and f.on == me.id), 1)
    enough = now - came + 1 >= N["unused_rounds"] and any(f.kind == "blow" for f in mine) and _whole(combat)
    return _strongest(combat, me) if enough and not other else ""


def _strongest(combat, me) -> str:
    """The strongest of their abilities that do harm, of those ready and paid for by the fight's own rules (combat.can_use, for a hire's
    techniques techniques.ready): by its own power or its tier's, then a spell's rank and form."""
    tier = C.RULES["damage"]["multiplier"]
    own = [((m.power or tier[m.tier], m.rank, spells.power(m) if m.rank else 0.0), m.name) for m in me.moves
           if m.effect == "damage" and C.can_use(me, m, combat) is None]
    kit = [((float(t.get("power", 1.0)), 0, 0.0), techniques.name_of(t, me.level)) for t in techniques.kit(me.ally_role)
           if t["does"] in techniques.OFFENCE and t["does"] not in techniques.SPELLS and techniques.ready(me, t)]
    return max(own + kit, key=lambda x: x[0], default=((), ""))[1]


def _lost(combat, me) -> float:
    """The health blows took from them: a blow's own, what it carried (a torn wound, an element), and what a floor let through."""
    return -sum(min(0.0, f.figures.get("hp", 0.0)) for f in combat.facts if f.on == me.id
                and (f.kind == "blow" or (f.kind, f.what) == ("harm", "blow") or (f.kind, f.why) == ("held", "blow")))


def _drank(combat, me) -> bool:
    """Whether an item healed them at or under `low`: their health walked back from now through every change of it the record holds, to
    before the heal that the item's fact follows."""
    hp, item = me.hp, False
    for f in reversed(combat.facts):
        gain = f.figures.get("hp", 0.0) if f.on == me.id else 0.0
        hp -= gain + (f.figures.get("paid_hp", 0.0) if f.by == me.id else 0.0)
        if item and f.on == me.id and f.kind == "heal" and gain > 0 and _low(me, hp):
            return True
        item = f.on == me.id and (f.kind == "item" and _heals(f.what) or item and f.kind in ("heal", "status", "effect") and gain <= 0)
    return False


def _heals(good: str) -> bool:
    """Whether what was used gives health back; a creature's own draught, no good of the pack's, does."""
    return next(("health" in g.restores for g in inventory.GOODS.values() if g.name == good), True)


def _brought_down(combat, me, at: int) -> str | None:
    """What of theirs the going down at this place came of: an ability's name, "" for a plain blow, None when it was no blow or ability of
    theirs. It is what they had last done, in that round, when the harm that felled was dealt; a harm that works later (a poison, a curse)
    is followed back to where they laid it, and one nobody laid (thorns, a force turned back, the ground) came of nothing they did."""
    down = combat.facts[at]
    at = _before(combat, at, lambda f: f.kind in ("blow", "harm") and f.on == down.on) if down.by == me.id else None
    felled = None if at is None else combat.facts[at]
    if felled is not None and felled.kind == "harm" and felled.what not in IN_COURSE:
        at = _before(combat, at, lambda f: f.by == me.id and _laid(f, felled))
    if at is None:
        return None
    rnd = combat.facts[at].round
    done = _before(combat, at + 1, lambda f: f.by == me.id and f.round == rnd and _deed(me, f) is not None)
    return _deed(me, combat.facts[done]) if done is not None else "" if felled.kind == "blow" else None


def _before(combat, at: int, test) -> int | None:
    """The nearest place before this one whose fact passes."""
    return next((i for i in range(at - 1, -1, -1) if test(combat.facts[i])), None)


def _laid(f, harm) -> bool:
    """Whether this fact is where that harm was laid on the one it hurt: the status put on them, the curse."""
    return f.on == harm.on and ((f.kind, f.what) == ("status", harm.what) and f.result in ("gained", "refreshed")
                                or (f.kind, f.result, f.why) == ("effect", "laid", harm.what))


def _deed(me, f) -> str | None:
    """What a fact of theirs says they did: an ability by its name, "" for a plain blow, None for what only goes on from something else (a
    blow carried on, a status it left) or was not done (an ability kept, out of reach)."""
    if f.kind == "blow":
        return None if f.what in CARRIED else next((f.what.removeprefix(v).removesuffix(" on") for v in NAMED if f.what.startswith(v)), "")
    done = f.kind == "ability" and f.result != "kept" or (f.kind, f.result) == ("counter", "spent") or (f.kind, f.why) == ("effect", "curse")
    names = {t["id"]: techniques.name_of(t, me.level) for t in techniques.kit(me.ally_role)} | {m.id: m.name for m in me.moves}
    return names.get(f.what, f.what) if done and f.what else None


def problems(D: dict) -> list[str]:
    """The startup check: every number there and none the code does not read, a share above 0 and at most 1, a count whole and above 0."""
    num = {k: v for k, v in D.items() if isinstance(v, (int, float)) and not isinstance(v, bool)}
    bad = [f"noticing.yaml {k}: the code reads no such number" for k in sorted(set(D) - {*SHARES, *COUNTS})]
    bad += [f"noticing.yaml {k}: needs a share of health, above 0 and at most 1" for k in SHARES if not 0 < num.get(k, 0) <= 1]
    bad += [f"noticing.yaml {k}: needs a whole number above 0" for k in COUNTS if num.get(k, 0) < 1 or num[k] % 1]
    return bad or ([] if D["hardly"] < D["badly"] else ["noticing.yaml hardly: must be under badly"])
