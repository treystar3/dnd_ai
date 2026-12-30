"""(f816) The words of the fight pane's Ground (docs/design/42 row 2e): engine/ground.py's facts for one fighter, and the marks under an
enemy, said in the templates of data/rules/pane.yaml, so the window and the terminal draw one set of lines and make none of their own.
Each template is filled with exactly the slots SLOTS names for it (names of fighters, a count, the game's own labels); a sentence is
nothing more than a template filled and a list of names joined by `list_sep`. It decides nothing and writes nothing on a fight."""
from __future__ import annotations

import copy
import string
from pathlib import Path

from core import yamlio

P = yamlio.safe_load((Path(__file__).resolve().parent.parent / "data" / "rules" / "pane.yaml").read_text(encoding="utf-8"))

CANNOT = ("frozen", "charged", "stunned", "petrified", "prone", "down", "over", "not_in_fight")     # what ground.py's cannot_move can say
NOW = ("landed", "taken", "moved", "out_of_reach", "gone")                                              # combat.WindUp.now
TITLES = ("ground", "here", "near", "coming", "round")
# The slots each template is filled with: the code gives these and no others, and the template names these and no others.
SLOTS: dict[str, frozenset] = {
    "unsure": frozenset(), "here_head": frozenset({"title", "place"}), "near_head": frozenset({"title"}),
    "coming_head": frozenset({"title"}), "here_with": frozenset({"names"}), "here_on": frozenset({"names"}),
    "here_tied": frozenset({"ally", "foe"}), "here_moved.shadow": frozenset({"place"}), "here_moved.other": frozenset({"place"}),
    "leave_parting": frozenset({"names"}), "leave_held": frozenset({"name"}), "leave_free": frozenset(), "reach_head": frozenset(),
    "near_how": frozenset({"way", "cost"}), "near_how_plain": frozenset({"way"}), "ask_toward": frozenset({"ask", "foe"}),
    "ask_line": frozenset({"head", "notes"}), "note_parting": frozenset({"names"}), "note_held": frozenset({"name"}),
    "note_followers": frozenset({"names"}), "note_escapes": frozenset({"names"}), "note_cost": frozenset({"cost"}),
    "note_free": frozenset(), "coming_wind": frozenset({"by", "meant", "when"}), "when.next": frozenset(),
    "when.later": frozenset({"round"}), "coming_now": frozenset({"outcome"}), "now.landed": frozenset({"taker"}),
    "now.taken": frozenset({"taker", "meant"}), "now.moved": frozenset({"taker"}), "now.out_of_reach": frozenset({"taker"}),
    "now.gone": frozenset(), "coming_cover": frozenset({"cover", "outcome"}), "coming_escapable": frozenset(),
    "coming_trapped": frozenset(), "mark_flanked": frozenset({"moves"}), "mark_pack": frozenset({"percent"}),
    "floor_rest": frozenset({"mentor"}), "floor_aside": frozenset({"mentor", "attacker", "bite"}),     # (f842) the recap's, engine/damage.py held_line
    "no_flight": frozenset(),                                    # (f847) a fight that cannot be fled (scenes/combat_scene.py)
    "stands_by": frozenset({"mentor"}), "no_words": frozenset(), "out_of_hearing": frozenset({"name"}), "not_in_it": frozenset({"name"}), "no_hands": frozenset({"name"}), "not_hurt": frozenset({"name"}), "for_whom": frozenset(),           # (f1056) the first contract's fights
    **{f"cannot_move.{k}": frozenset() for k in (*CANNOT, "other")},
}
PLAIN = ("list_sep", "note_sep", "you", "floor_unnamed", *(f"titles.{t}" for t in TITLES))        # words with no slot


def flat(p: dict) -> dict:
    """The templates of pane.yaml by their dotted key; None for a missing one."""
    out = {}
    for k, v in p.items():
        if isinstance(v, dict):
            out.update({f"{k}.{kk}": vv for kk, vv in v.items()})
        else:
            out[k] = v
    return out


def say(key: str, **slots) -> str:
    """The template filled; the slots must be the ones SLOTS names for it (a template or a call that drifts is a fault, caught at the test)."""
    if set(slots) != SLOTS[key]:
        raise KeyError(f"pane.yaml {key}: filled with {sorted(slots)}, its slots are {sorted(SLOTS[key])}")
    return flat(P)[key].format(**slots)


def problems(p: dict | None = None) -> list[str]:
    """Start-up check: a template for every key the code uses and none it does not, each non-empty, with the slots the code fills and
    no others, no dash and nothing unfilled in any."""
    from engine import data_check
    p = P if p is None else p
    out, got = [], flat(p) if isinstance(p, dict) else {}
    want = set(SLOTS) | set(PLAIN)
    for k in sorted(want - set(got)):
        out.append(f"pane.yaml {k}: needs words")
    for k in sorted(set(got) - want):
        out.append(f"pane.yaml {k}: no such line is said by the code")
    for k in sorted(want & set(got)):
        v = got[k]
        if not isinstance(v, str) or not v.strip():
            out.append(f"pane.yaml {k}: needs words")
            continue
        if data_check.DASHED.search(v):
            out.append(f"pane.yaml {k}: a dash in words the player reads (owner's rule): {v!r}")
        try:
            named = {name for _, name, _, _ in string.Formatter().parse(v) if name is not None}
        except ValueError:
            out.append(f"pane.yaml {k}: braces that do not close: {v!r}")
            continue
        if k in SLOTS and named != SLOTS[k]:
            out.append(f"pane.yaml {k}: names {sorted(named)}, the code fills {sorted(SLOTS[k])}")
        if k in PLAIN and ("{" in v or "}" in v):
            out.append(f"pane.yaml {k}: takes no slot")
    return out


def mark_lines(marks: dict) -> list[str]:
    """The lines under an enemy for ground.marks' flanked and pack."""
    out = []
    if marks.get("flanked"):
        out.append(say("mark_flanked", moves=P["list_sep"].join(marks["flanked"])))
    if marks.get("pack"):
        out.append(say("mark_pack", percent=f"{marks['pack']['percent']:g}"))
    return out


def worded(g: dict, rnd: int) -> dict:
    """ground.ground's answer with its lines beside its facts (a copy; {} stays {}): titles, unsure, here (head, lines, reach), each near
    entry (line: name, how, gives; and each ask's line, notes and marks) and each coming entry (lines). rnd is the round the pane shows,
    which a wind-up's lands_round is held against."""
    if not g:
        return {}
    g = copy.deepcopy(g)
    me, names, sep = g["fighter"], g["names"], P["list_sep"]
    nm = lambda i: P["you"] if i == me else names.get(i, i)
    nms = lambda ids: sep.join(nm(i) for i in ids)
    here = g["here"]
    on = bool(here["on"])

    def asks(items: list) -> None:
        mixed = len({r["cost"] for r in items}) > 1
        for r in items:
            head = r["ask_label"] if not r["toward"] else say("ask_toward", ask=r["ask_label"], foe=nm(r["toward"]))
            notes = []
            if r["parting"]:
                notes.append(say("note_parting", names=nms(r["parting"])))
            elif r["held_by"] and on:
                notes.append(say("note_held", name=nm(r["held_by"])))
            if r["followers"]:
                notes.append(say("note_followers", names=nms(r["followers"])))
            if r["escapes"]:
                notes.append(say("note_escapes", names=nms(r["escapes"])))
            if mixed:
                notes.append(say("note_cost", cost=r["cost_label"]) if r["cost_label"] else say("note_free"))
            r["line"] = say("ask_line", head=head, notes=P["note_sep"].join(notes)) if notes else head
            r["marks"] = {"parting": bool(r["parting"]), "escapes": bool(r["escapes"])}

    lines = []
    if here["with"]:
        lines.append(say("here_with", names=nms(here["with"])))
    if here["on"]:
        lines.append(say("here_on", names=nms(here["on"])))
    lines += [say("here_tied", ally=nm(a), foe=nm(o)) for a, o in here["tied"]]
    if "from" in here:
        lines.append(say(f"here_moved.{'shadow' if here.get('cause') == 'shadow' else 'other'}", place=here.get("from_name", "")))
    leave = here["leaving"]
    if leave["on_me"] and not here["cannot_move"]:             # (f816) a fighter that cannot move is not leaving
        lines.append(say("leave_parting", names=nms(leave["parting"])) if leave["parting"]
                     else say("leave_held", name=nm(leave["held_by"])) if leave["held_by"] else say("leave_free"))
    if here["cannot_move"]:
        reason = here["cannot_move"] if here["cannot_move"] in CANNOT else "other"
        lines.append(say(f"cannot_move.{reason}"))
    here["head"] = say("here_head", title=P["titles"]["here"], place=here["name"])
    here["lines"] = lines
    asks(here["reach"])
    here["reach_head"] = say("reach_head")
    for n in g["near"]:
        asks(n["reach"])
        costs = {r["cost"] for r in n["reach"]}
        label = n["reach"][0]["cost_label"] if len(costs) == 1 else ""
        how = say("near_how", way=n["way_label"], cost=label) if label else say("near_how_plain", way=n["way_label"])
        n["line"] = {"name": n["name"], "how": how, "gives": sep.join(x["label"] for x in n["gives"] if x["label"])}
    for e in g["coming"]:
        when = say("when.next") if e["lands_round"] <= rnd else say("when.later", round=e["lands_round"])
        ls = [say("coming_wind", by=nm(e["by"]), meant=nm(e["meant"]), when=when),
              say("coming_now", outcome=_outcome(e["now"], nm, e["taker"], e["meant"]))]
        if e["cover_lapses"]:
            then = e["if_renewed"]
            ls.append(say("coming_cover", cover=nm(e["renews"]),
                          outcome=_outcome(then["now"], nm, then["taker"], e["meant"])))
        if e["mine"]:
            ls.append(say("coming_escapable") if e["escapable"] else say("coming_trapped"))
        e["lines"] = ls
    g["titles"] = dict(P["titles"])
    g["unsure"] = "" if g["start"]["sure"] else say("unsure")
    g["near_head"] = say("near_head", title=P["titles"]["near"])
    g["coming_head"] = say("coming_head", title=P["titles"]["coming"])
    return g


def _outcome(now: str, nm, taker: str, meant: str) -> str:
    """What the blow does, as pane.yaml's `now` says it."""
    slots = {k: v for k, v in (("taker", nm(taker)), ("meant", nm(meant))) if k in SLOTS[f"now.{now}"]}
    return say(f"now.{now}", **slots)
