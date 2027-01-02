"""Law: theft rolled on a bar, who notices, how wanted you are, and what that costs. All numbers are in data/rules/law.yaml.

Nothing here talks to a model or to the screen; the scene (scenes/law_actions.py) feeds it facts and acts on what it returns."""
from __future__ import annotations

import math
import random
from pathlib import Path

import yaml
from core import yamlio
from engine import streams

L = yamlio.safe_load((Path(__file__).resolve().parent.parent / "data" / "rules" / "law.yaml").read_text(encoding="utf-8"))
T, N, H, FB = L["theft"], L["notice"], L["heat"], L["fight_back"]
DEGREES = ("strong success", "success", "partial", "failure")


# ---------- the bar ----------

def zone_level(world, place_id: str) -> int:
    """How hard the place is: the middle of its creature levels in the wild, or of the item levels its merchants stock in a town."""
    from engine import pulse
    place = world.places[place_id]
    if not place.danger:
        place = world.places[pulse.town_of(world, place_id)]
    lo, hi = place.danger or place.trade_level
    return max(1, round((lo + hi) / 2))


def window(zone: int) -> int:
    w = T["window"]
    return max(1, round(max(w["minimum"], w["per_level"] * (zone - 1)) * w["scale"]))


def reference_score(zone: int, investment: float) -> float:
    """The score of a character who put this share of their level-up points into Dexterity, starting from the usual start."""
    dex = T["start_dex"] + investment * T["points_per_level"] * (zone - 1)
    return T["score_per_point"] * (dex - T["attribute_center"])


def reference_bar(zone: int) -> float:
    """The bar for an average steal in a zone: even odds for the anchor build."""
    W = window(zone)
    a = T["anchor"]
    return reference_score(zone, a["investment"]) + W * (1 - a["chance"]) + 1


def item_term(value: int) -> float:
    """Percent of the window a thing's value adds to the bar."""
    i = T["item"]
    if value <= i["baseline"]:
        return 0.0
    return min(i["cap"], i["per_doubling"] * math.log2(value / i["baseline"]))


def situation_term(owner_present: bool, witnesses: int) -> float:
    s = T["situation"]
    return (s["watched"] if owner_present else s["unattended"]) + s["per_witness"] * witnesses


def gear_multiplier(points: float) -> float:
    """Stealth gear is written in points (a +20 ring is 20); it multiplies the roll, never past the cap."""
    return min(T["gear_multiplier_cap"], 1 + max(0, points) / 100)


def score(dexterity: int, percent_bonuses: float, W: int) -> float:
    """Allocated Dexterity (never gear), plus passives, training and scene bonuses, each a percent of the window."""
    return T["score_per_point"] * (dexterity - T["attribute_center"]) + percent_bonuses / 100 * W


def degree_for(margin_pct: float) -> str:
    d = T["degrees"]
    for name in ("strong success", "success", "partial"):
        if margin_pct >= d[name]:
            return name
    return "failure"


def attempt(zone: int, dexterity: int, bonus_pct: float, item_value: int, owner_present: bool, witnesses: int,
            target_pct: float = 0.0, gear_points: float = 0.0, rng: random.Random | None = None) -> dict:
    """One theft roll. bonus_pct: passives, training and scene bonuses (percent of W). target_pct: how much harder the victim's
    character makes it, as a percent of W (a suspicious person is positive). Returns the numbers behind the result."""
    W = window(zone)
    mult = gear_multiplier(gear_points)
    my = score(dexterity, bonus_pct, W)
    bar = reference_bar(zone) + (item_term(item_value) + situation_term(owner_present, witnesses) + target_pct) / 100 * W
    best = (W * mult + my - bar) * 100 / W
    out = {"window": W, "score": my, "bar": bar, "mult": mult, "hopeless": best < T["degrees"]["partial"]}
    if out["hopeless"]:
        out.update(roll=0, degree="failure")
        return out
    roll = (rng or streams.get("checks")).randint(1, W)
    out["roll"] = roll
    out["degree"] = degree_for((roll * mult + my - bar) * 100 / W)
    return out


def chance_table(zone: int, dexterity: int, bonus_pct=0.0, item_value=0, owner_present=False, witnesses=0, target_pct=0.0, gear_points=0.0) -> dict:
    """The odds of each degree for a roll, for tests and tuning."""
    W = window(zone)
    mult = gear_multiplier(gear_points)
    my = score(dexterity, bonus_pct, W)
    bar = reference_bar(zone) + (item_term(item_value) + situation_term(owner_present, witnesses) + target_pct) / 100 * W
    count = dict.fromkeys(DEGREES, 0)
    for r in range(1, W + 1):
        count[degree_for((r * mult + my - bar) * 100 / W)] += 1
    return {k: v / W for k, v in count.items()}


# ---------- who notices ----------

def worth_value(tier: str) -> int:
    return T["worth"].get(tier, T["worth"]["ordinary"])


def notice_chance(degree: str, role: str, is_target: bool = False, assault: bool = False) -> float:
    if assault:
        base = N["assault"]
    elif is_target and degree == "failure":
        base = N["target_failure"]
    else:
        base = N["by_degree"][degree]
    return min(100.0, base * N["role_factor"].get(role, 1.0))


def notices(degree: str, role: str, is_target: bool = False, assault: bool = False, rng: random.Random | None = None) -> bool:
    return (rng or streams.get("checks")).uniform(0, 100) < notice_chance(degree, role, is_target, assault)


# ---------- heat ----------

def current_heat(player, town: str, day: int, subject: str | None = None) -> int:
    from engine.standing import book_town
    rec = player.heat.get(book_town(town, subject))
    if not rec:
        return 0
    from engine import world_perks
    return world_perks.heat_today(getattr(player, "character", None), rec, day, max(0, rec["heat"] - H["decay_per_day"] * max(0, day - rec["day"])))


def set_heat(player, town: str, value: int, day: int, subject: str | None = None) -> int:
    from engine.standing import book_town
    town = book_town(town, subject)
    value = max(0, min(100, round(value)))
    prior = player.heat.get(town, {})
    if value <= 0 and "case" not in prior:
        player.heat.pop(town, None)
    else:
        player.heat[town] = {**prior, "heat": value, "day": day}
    return value


def add_heat(player, town: str, amount: float, day: int, subject: str | None = None) -> int:
    from engine.standing import book_town
    before = assessed_heat(player, town, day, subject)
    value = set_heat(player, town, before + amount, day, subject)
    if amount > 0 and value and (getattr(player, "public_persona", None) or (subject or "").startswith("persona:")):
        rec = player.heat[book_town(town, subject)]
        if not rec.get("open") or not before:
            rec.update(case=rec.get("case", 0) + 1, open=True)
            rec.pop("assessed", None)
            rec.pop("issued", None)
        level = charge_tier(player, town, day, subject)
        if (subject or "").startswith("persona:") and level in ("confront", "wanted"):
            rec.update(assessed=value, issued=level)
    return value


def assessed_heat(state, town: str, day: int, subject: str | None) -> int:
    from engine import standing, world_perks
    heat = current_heat(state, town, day, subject)
    rec = state.heat.get(standing.book_town(town, subject), {})
    if rec.get("open") and rec.get("assessed"):
        # (c122) An outstanding warrant keeps its assessment when its wearer's ordinary heat cools.
        return world_perks.heat_today(getattr(state, "character", None), rec, day, max(heat, rec["assessed"]))
    return heat


def charge_tier(state, town: str, day: int, subject: str | None) -> str:
    from engine import standing
    heat = assessed_heat(state, town, day, subject)
    level = tier(heat + standing.heat_shift(state, town, day, subject))
    rec = state.heat.get(standing.book_town(town, subject), {})
    if heat and rec.get("open") and rec.get("issued") and level != "wanted":
        return rec["issued"]
    return level


def town_search_heat(store, state, actor_id: str, town: str, day: int) -> int:
    """(c122) The watch's work in town can be seen without identifying a particular passerby."""
    from engine import public_identity, standing
    if not actor_id and state is not None:
        actor_id = state.character.id
    published = store.other_warrant_heat(actor_id, public_identity.alias_ref(""), town, day)
    usual = current_heat(state, town, day) if state is not None else 0
    if getattr(state, "public_persona", None):
        alias = public_identity.alias_ref(actor_id)
        record = state.heat.get(standing.book_town(town, alias), {})
        if record.get("issued") and record.get("open"):
            published = max(published, assessed_heat(state, town, day, alias))
        elif record.get("open") and public_identity.visible_ref(state, actor_id) == alias:
            usual = max(usual, current_heat(state, town, day, alias))
    return max(usual, published, H["tiers"]["confront"] if published else 0)


def relieve(state, town: str, day: int, subject: str | None, amount: int) -> None:
    from engine import standing
    value = set_heat(state, town, assessed_heat(state, town, day, subject) - amount, day, subject)
    rec = state.heat.get(standing.book_town(town, subject), {})
    if rec.get("assessed"):
        level = tier(value + standing.heat_shift(state, town, day, subject))
        if level in ("confront", "wanted"):
            rec.update(assessed=value, issued=level)
        else:
            rec.pop("assessed")
            rec.pop("issued", None)
            rec["open"] = False


def case_id(player, town: str, subject: str) -> int:
    from engine.standing import book_town
    rec = player.heat.get(book_town(town, subject), {})
    return rec.get("case", 0) if rec.get("open") else 0


def notice_for(state, actor_id: str, town: str, day: int, subject: str) -> dict | None:
    from engine import public_identity
    case = case_id(state, town, subject)
    heat = assessed_heat(state, town, day, subject)
    level = charge_tier(state, town, day, subject)
    name = public_identity.display_name(state, actor_id, subject)
    if not case or level not in ("confront", "wanted") or not name:
        return None
    return {"subject": subject, "name": name, "case": case, "heat": heat, "tier": level, "fine": fine(heat)}


def close_case(player, town: str, day: int, subject: str | None = None) -> None:
    from engine.standing import book_town
    set_heat(player, town, H["after_paid"], day, subject)
    rec = player.heat.get(book_town(town, subject), {})
    if "case" in rec:
        rec["open"] = False
        rec.pop("assessed", None)
        rec.pop("issued", None)


def charges(player, actor: str, guard, town: str, day: int):
    """(c122) A guard can act on the face before them and on a second face they personally linked."""
    from engine import standing
    subjects = [actor]
    if getattr(player, "public_persona", None):
        from engine import public_identity
        visible = public_identity.visible_ref(player, actor)
        alias = public_identity.alias_ref(actor)
        subjects = [visible]
        if public_identity.linked(guard, actor):
            subjects.append(actor if visible == alias else alias)
    for subject in subjects:
        key = standing.book_town(town, subject)
        rec = player.heat.get(key, {})
        if rec.get("open") is False or player.confronted.get(key) == day:
            continue
        level = charge_tier(player, town, day, subject)
        if level in ("confront", "wanted"):
            yield subject, level


def tier(heat: int) -> str:
    t = H["tiers"]
    if heat >= t["wanted"]:
        return "wanted"
    if heat >= t["confront"]:
        return "confront"
    if heat >= t["cold"]:
        return "cold"
    return "clear"


def fine(heat: int) -> int:
    return round(H["fine_per_point"] * heat)


def jail_cost(coins: int, fine: int) -> int:
    """(f1237) The coin a stay in the cells takes of a purse: what the question says it costs is what it costs."""
    return min(coins, round(fine * H["jail_fine_share"]))


def offense_heat(kind: str, value: int, story: bool, only_passersby: bool) -> float:
    base = H["gain"]["assault"] if kind == "assault" else (H["gain"]["story_theft"] if story else H["gain"]["theft"])
    if kind == "theft" and value > H["valuable_over"]:
        base += H["gain"]["valuable_bonus"]
    return base * (H["passerby_share"] if only_passersby else 1)


def price_factor(heat: int) -> float:
    return 1 + H["price_markup"] if heat >= H["tiers"]["cold"] else 1.0


def fights_back(role: str, traits: list[str], rng: random.Random | None = None) -> bool:
    chance = FB["base"] + (FB["armed_bonus"] if role in FB["armed_roles"] else 0) + sum(FB["traits"].get(t, 0) for t in traits)
    return (rng or streams.get("checks")).uniform(0, 100) < max(0, min(100, chance))


# ---------- (f824) an assault: the reader's mark and an effect a ruling applied to that person

def assault_needs_effect() -> bool:
    """(f824) The key (law.yaml assault.needs_effect): on, a mark of force is an assault only with an effect it applied; off, the mark alone."""
    return bool((L.get("assault") or {}).get("needs_effect"))


def assaulted(changed, who: str) -> bool:
    """(f824) Whether what the step's rulings changed (pairs of a person's id and the change) holds an effect law.yaml counts, on `who`."""
    effects = set((L.get("assault") or {}).get("effects") or ())
    return bool(who) and any(p == who and w in effects for p, w in changed or ())


def problems(rules: dict | None = None) -> list[str]:
    """(f824) Start-up check of law.yaml's assault: the key true or false, and each effect a change that lands on a person."""
    from engine import targets
    D = (L if rules is None else rules).get("assault")
    if not isinstance(D, dict):
        return ["law.yaml assault: needs needs_effect and effects"]
    bad = []
    if not isinstance(D.get("needs_effect"), bool):
        bad.append("law.yaml assault.needs_effect: true or false")
    on_person = {k for k, v in (targets.CH.get("changes") or {}).items() if "person" in ((v or {}).get("lands_on") or ())}
    E = D.get("effects")
    if not (isinstance(E, list) and E and all(isinstance(w, str) for w in E)):
        bad.append("law.yaml assault.effects: a list of changes that land on a person (changes.yaml)")
    else:
        wrong = [w for w in E if w not in on_person]
        if wrong:
            bad.append(f"law.yaml assault.effects: {', '.join(wrong)} is no change that lands on a person (changes.yaml)")
    return bad
