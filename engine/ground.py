"""(f815) The fight pane's Ground as data (docs/design/42 row 2d): for one fighter, by id, where its turn will begin and what leaving
costs (Here), each joined place it can ask to reach, every way it can ask, what each costs and what it gives (Near), and every stored
wind-up with what makes it miss (Coming). It decides nothing: each claim is the answer of the function the round itself uses, on the
turn as the round will judge it (engine/combat.py turn_ahead, the copy services/fight.py refused() judges a move on): engine/ways.py
form_way, way, step_way, leaving, followers; Battlefield.crossing; spellcraft.zone_hidden and zone_covered; combat.wind_up with
the covers that lapse before the blow gone (combat.covers_lapsing, by the round's order), after each ask is played on a copy by
combat.tried. Every word is data's (battlefields.yaml tag_labels, way_labels, ask_labels, cost_labels),
returned resolved beside the ids. It writes nothing on the fight it is given and rolls no die of the game's."""
from __future__ import annotations


def ground(fight, by_id: str, ahead=None) -> dict:
    """What Ground shows for this fighter; {} for one on the foes' side, down, fled or not in the fight.

    ahead: the fighter's turn as it will begin (combat.TurnAhead, FightService.turn_ahead); without it, or once the fight is over, the
    fight is read as it stands.
    start: played (a turn start was played on the copy), sure (False when that start drew from a die: what the die decided there is one
    throw, not the round's, so nothing of Here, Near or Coming that follows from it is a promise).
    here: zone and name where the turn begins; from, from_name and cause ('shadow' when the shadow pulls the fighter home) when that is
    not where it stands now; with (its own side there), on (the foes tied up with it), tied ([own side, foe] pairs tied up there),
    leaving (ways.leaving), cannot_move ('' or why: the Way's 'frozen', or the lost turn's reason, combat.turn_lost's or 'over'), and
    reach: the asks that keep it in this place (falling back behind the line, a climb in place, closing on a foe here), items as Near's.
    near: one entry per joined place some ask reaches, in the field's order: zone, name, way (Battlefield.crossing) and way_label, gives
    ([{tag, label}]: hidden and cover as spellcraft asks them now, the other tags as the place has them, a silent tag never), and
    reach: one item per ask that gets there (ways.ASKS; closer and advance_step once per living foe, toward it), each with ask_label,
    toward, cost ('action' or 'free') and cost_label, parting, held_by, followers (the foes who come after a fall back) and escapes
    (the winders whose blow at this fighter misses after that ask, played on a copy; a fall on the way is no escape, nor a wind-up
    gone by then). A step riding the action (ways.step_way) is listed only when it is free: one that costs the action is the move
    closer or back, listed as that. Its escapes are read with a guard after the step.
    coming: every stored wind-up as the blow will find it: by, meant, lands_round; cover (who covers meant now), cover_lapses (that
    guard ends at its holder's own turn, which comes before the blow), renews (that holder: the cover holds only if it covers again
    this round), if_renewed ({taker, now} should it, else None); taker and now (what the blow does if nothing else changes) read with
    every lapsing cover gone; mine (this fighter is meant or takes it) and escapable (for mine: some ask makes it miss; else None)."""
    from engine import battlefield as bf
    from engine import combat as C
    from engine import movement, ways
    from engine.battlefield_builder import B
    live = ways.one(fight, by_id)
    if live is None or bf.is_foe(live) or not C.in_fight(fight, live):
        return {}
    read_live = ahead is None or ahead.fight is None or bool(fight.over)
    c = fight if read_live else ahead.fight
    lost = "" if read_live else ahead.lost
    f = c.get(by_id)
    field = c.battlefield
    words = {k: B.get(k) or {} for k in ("tag_labels", "way_labels", "ask_labels", "cost_labels")}
    zone_name = lambda zid: field.zones[zid].name if field is not None and zid in field.zones else ""
    standing = bf.standing(c, f.zone_id)
    side = [o for o in standing if o is not f and not bf.hostile(f, o)]
    foes_here = [o for o in standing if bf.hostile(f, o)]
    leave = ways.leaving(c, by_id)
    back = ways.form_way(c, by_id, "back")
    asks = {} if lost else _asks(c, by_id, words)
    here = {"zone": f.zone_id, "name": zone_name(f.zone_id), "with": [o.id for o in side], "on": list(leave.on_me),
            "tied": [[a.id, o.id] for a in side for o in foes_here if bf.engaged_pair(a, o)],
            "leaving": {"on_me": list(leave.on_me), "parting": list(leave.parting), "held_by": leave.held_by,
                        "step_free": leave.step_free, "step_held_by": leave.step_held_by},
            "cannot_move": lost or ("" if back.ok else back.why), "reach": asks.get(f.zone_id, [])}
    if f.zone_id != live.zone_id:
        here.update({"from": live.zone_id, "from_name": zone_name(live.zone_id),
                     "cause": "shadow" if movement.pulled_home(fight, live) else ""})
    near = []
    for z in (field.adjacent(f.zone_id) if field is not None else []):
        if z in asks and z != f.zone_id:
            kind = field.crossing(f.zone_id, z)
            near.append({"zone": z, "name": zone_name(z), "way": kind, "way_label": words["way_labels"].get(kind, ""),
                         "gives": _gives(c, z, words, set(B.get("silent_tags") or [])), "reach": asks[z]})
    coming = []
    for x in c.fighters:
        held = C.wind_up(c, x.id) if x.winding else None
        if held is None:
            continue
        w = _at_blow(c, x.id)
        if w is None:
            continue
        lapses = bool(held.cover) and held.cover in C.covers_lapsing(c, x.id)
        coming.append({"by": w.by, "meant": w.meant, "taker": w.taker, "now": w.now, "cover": held.cover, "cover_lapses": lapses,
                       "renews": held.cover if lapses else "", "if_renewed": {"taker": held.taker, "now": held.now} if lapses else None,
                       "lands_round": w.lands_round, "mine": by_id in (w.meant, w.taker, held.taker), "escapable": None})
    mine = [e["by"] for e in coming if e["mine"]]
    if mine and not read_live:                          # (f815) only a wind-up at this fighter is played out, and only then
        for z, items in asks.items():
            for r in items:
                played = C.tried(c, by_id, r["ask"], r["toward"], z, ahead.die)
                me = played.get(by_id)
                r["escapes"] = [] if not me.alive else [w for w in mine if (wu := _at_blow(played, w)) is not None       # (f815) gone: no escape
                                                        and wu.now in ("moved", "out_of_reach")]
    for e in coming:
        if e["mine"]:
            e["escapable"] = any(e["by"] in r["escapes"] for items in asks.values() for r in items)
    start = {"played": False if read_live else ahead.played, "sure": True if read_live else ahead.sure}
    return {"fighter": by_id, "key": C.move_names_zone(), "names": {x.id: x.name for x in c.fighters}, "start": start, "here": here,
            "near": near, "coming": coming}


def _at_blow(c, winder_id: str):
    """The wind-up as its blow will find it: every cover whose holder has a turn before the winder's this round gone; None when the
    winder holds none (it was knocked out of it, or fell)."""
    from engine import combat as C
    gone = C.covers_lapsing(c, winder_id)
    return C.wind_up(C.uncovered(c, gone) if gone else c, winder_id)


def _asks(c, by_id: str, words: dict) -> dict[str, list]:
    """Every ask that takes this fighter somewhere or does something where it stands, by the zone it ends in, as ways answers it."""
    from engine import combat as C
    from engine import ways
    f, field = c.get(by_id), c.battlefield
    here = f.zone_id
    joined = set(field.adjacent(here)) if field is not None else set()
    out: dict[str, list] = {}

    def add(w, ask, toward="", followers=()):
        if w.ok and (w.to == here or w.to in joined):
            out.setdefault(w.to, []).append({
                "ask": ask, "ask_label": words["ask_labels"].get(ask, ""), "toward": toward, "cost": w.cost,
                "cost_label": words["cost_labels"].get(w.cost, ""), "parting": list(w.parting), "held_by": w.held_by,
                "followers": list(followers), "escapes": []})

    foes = c.enemies()
    for e in foes:
        add(ways.form_way(c, by_id, "closer", e.id), "closer", e.id)
    w = ways.form_way(c, by_id, "back")
    add(w, "back", followers=ways.followers(c, by_id, w.to) if w.ok else ())
    add(ways.form_way(c, by_id, "high_ground"), "high_ground")
    if C.move_names_zone():
        for z in (field.adjacent(here) if field is not None else []):
            w = ways.way(c, by_id, z)
            add(w, "zone", followers=ways.followers(c, by_id, z) if w.ok and w.form == "back" else ())
    for e in foes:                                       # (f815) a step that costs the action is the move closer or back
        w = ways.step_way(c, by_id, "advance", e.id)
        if w.cost == "free" and w.to != here:
            add(w, "advance_step", e.id)
    w = ways.step_way(c, by_id, "withdraw")
    if w.cost == "free":
        add(w, "withdraw_step")
    return out


def _gives(c, z: str, words: dict, silent: set) -> list[dict]:
    """What a place gives, each tag with its label: hidden and cover as the rules ask them now (light, Overgrowth, a Barricade), the
    rest as the place has them; a tag that changes nothing in the rules never."""
    from engine import spellcraft
    tags = ["concealed"] * spellcraft.zone_hidden(c, z) + ["cover"] * spellcraft.zone_covered(c, z)
    tags += [t for t in c.battlefield.zones[z].tags if t not in ("concealed", "cover") and t not in tags]
    return [{"tag": t, "label": words["tag_labels"].get(t, "")} for t in tags if t not in silent]


def marks(fight, by_id: str, foe_id: str) -> dict:
    """The marks under an enemy that change something for this fighter: flanked (the names of its moves that read an ally's strike on
    the foe, only while that counts: combat.flanked_now) and pack (what the foe's family adds with company: behaviors.pack_bonus)."""
    from engine import behaviors
    from engine import combat as C
    from engine import ways
    f, foe = ways.one(fight, by_id), ways.one(fight, foe_id)
    out = {}
    if f is None or foe is None:
        return out
    named = [m.name for m in f.moves if m.shape == "flank"]
    if named and C.flanked_now(fight, foe):
        out["flanked"] = named
    percent = behaviors.pack_bonus(fight, foe)
    if percent:
        out["pack"] = {"percent": percent}
    return out
