"""Improvised acts use the checked changes in engine/act.py. An optional local consequence needs a scoped player selection
before its owning rule changes the world. The semantic vocabulary can still describe an attempt or price its roll (c181)."""
from __future__ import annotations

import re
from pathlib import Path
from string import Formatter

import yaml
from core import yamlio

from engine import worldstate
from ui import console

ROOT = Path(__file__).resolve().parent.parent
W = yamlio.safe_load((ROOT / "data" / "rules" / "improv.yaml").read_text(encoding="utf-8"))


def read_effect(words: str) -> str:
    """Which of the vocabulary the player is after, by meaning when the helper model is there, else 'attempt'. (f386) A reading whose
    `needs` words the line lacks gives way to the next closest; a line that is only a gesture or a pose is 'pose'."""
    from engine import relevance
    named = {k: v["about"] for k, v in W["effects"].items() if v.get("about")}
    try:
        for p in relevance.pick(words, list(named.values()), 3, floor=0.3):
            k = next(k for k, a in named.items() if a == p)
            need = W["effects"][k].get("needs")
            if k == "pose" or not need or re.search(need, words or "", re.I):
                return k
    except Exception:
        pass
    if is_pose(words):
        return "pose"
    return next((k for k, e in W["effects"].items() if e.get("needs") and re.search(e["needs"], words or "", re.I)), "attempt")


def is_pose(words: str) -> bool:
    """(f386) A gesture or a pose and nothing more: none of the effects' own words, and a word of standing, leaning, watching..."""
    if not re.search(W["pose_words"], words or "", re.I):
        return False
    return not any(re.search(e["needs"], words or "", re.I) for k, e in W["effects"].items() if e.get("needs") and k != "practise")


def is_rest(words: str) -> bool:
    """(f386) A line that only sleeps or rests: a rest, not a gamble (going to sleep was rolled as hiding)."""
    return bool(re.search(W["rest_words"], words or "", re.I))


def asks_camp(words: str) -> bool:
    """(f716) A line that asks to make camp for its sleep."""
    return bool(re.search(W["camp_words"], words or "", re.I)) and not re.search(W["camp_refused"], words or "", re.I)


def asks_room(words: str) -> bool:
    """(f695) A line that asks to take a room or a bed to sleep in, and does not say no to one."""
    return bool(re.search(W["room_words"], words or "", re.I)) and not re.search(W["room_refused"], words or "", re.I)


def odds_for(c, effect: str) -> float:
    from engine import checks
    e = W["effects"][effect]
    attr = max(getattr(c.attributes, a) for a in e["attr"])
    return checks.improv_odds(attr, e["odds"], W["base_odds"], W["min"], W["max"])


CHANGE_KINDS = ("closed", "danger", "news", "vantage")


def apply_changes(ws, effect: str, what: str, degree: str) -> list[str]:
    """(f332) Apply news, danger or vantage after selection. A partial halves danger and spreads no news."""
    from engine import pulse
    specs = W["effects"][effect].get("changes") or []
    if not specs:
        return []
    half = degree == "partial"
    state = ws.store.load_world_state()
    if not state and not any(ch.get("kind") == "vantage" for ch in specs):      # (f704) a view needs no world's state
        return []
    here = ws.player_of(ws.acting).location
    place = ws.world.places.get(here)
    fmt = {"what": what or "it", "place": place.name if place else here}
    done = []
    for ch in specs:
        kind = ch.get("kind")
        if not state and kind != "vantage":
            continue
        if kind == "danger":
            if not (place and place.danger):
                continue
            value = round(int(ch.get("value", 0)) / (2 if half else 1))
            if value:
                worldstate.add_effect(state, {"kind": "danger", "place": here, "value": value, "until": ws.minutes + max(1, int(ch.get("days", 1))) * 1440,
                                         "cause": "improvised"})
                done.append(f"danger {value:+d}")
        elif kind == "news" and not half:
            groups = [ws.world.locals_group(here) or "everyone" if g == "locals" else g for g in ch.get("groups") or ["everyone"]]
            pulse.add_news(state, (ch.get("text") or "").format(**fmt), here, ws.minutes, [g for g in groups if g in ws.world.knowledge_groups] or ["everyone"])
            done.append("news")
        elif kind == "vantage" and re.search(ch.get("view_words") or "(?!)", what or "", re.I):
            seen = vantage(ws, ch, half)            # (f704) a height looked out from: what is really there to see
            if seen:
                done.append("vantage " + "; ".join(seen))
    if state and any(not d.startswith("vantage") for d in done):
        ws.store.save_world_state(state)
    return done


def vantage(ws, ch: dict, half: bool) -> list[str]:
    """(f704) What can be made out from a height, as "Name (to the north, half a day's walk)": only from open ground (ch['from']),
    out of a delve, by day; only places that can be seen from outside (ch['seen']: never under the ground), within the walk; the
    ones the player has not heard of first. Those are heard of now."""
    from engine import clock, exits, mapview
    me = ws.player_of(ws.acting)
    place = ws.world.places.get(me.location)
    if place is None or me.delve or place.type not in set(ch["from"]) or clock.is_dark(ws.minutes):
        return []
    top = mapview.top_of(ws.world, me.location)
    known = set(me.visited) | set(me.heard)
    near = sorted((pid in known, found[1], pid) for pid, pl in ws.world.places.items()
                  if pid != top and not pl.parent and pl.type in set(ch["seen"])
                  for found in [ws.world.path(top, pid)] if found and found[1] <= int(ch["minutes"]))
    out = []
    for _, minutes, pid in near[:max(1, int(ch["most"]) // (2 if half else 1))]:
        ws.hear(pid)
        way = exits.sector_of(exits._heading(ws.world, top, pid))
        out.append(f"{ws.world.places[pid].name} (to the {way}, {clock.walk_words(minutes)})")
    return out


def problems() -> list[str]:
    """What is wrong with improv.yaml's changes: a kind the engine cannot apply, or a field it needs missing; a `needs` that is no pattern;
    a kind with nothing to tell the narrator; a stands_for word that is no change of the act's."""
    from engine import features, targets
    bad = [f"improv.yaml told: needs a line for {k}" for k in CHANGE_KINDS if not str((W.get("told") or {}).get(k) or "").strip()]
    words = set(targets.CH["changes"]) | set(features.F["becomes"]) | set(targets.CH["changes"]["access"]["args"])
    bad += [f"improv.yaml {name}: stands_for '{w}' is no change the act can make" for name, e in (W.get("effects") or {}).items()
            for w in e.get("stands_for") or [] if w not in words]
    for name, e in (W.get("effects") or {}).items():
        try:
            re.compile(e.get("needs") or "")
        except re.error as x:
            bad.append(f"improv.yaml {name}: needs is not a pattern ({x})")
    need = {"closed": ("minutes",), "danger": ("value", "days"), "news": ("text",), "vantage": ("minutes", "most", "view_words", "from", "seen")}
    if "{names}" not in str((W.get("told") or {}).get("vantage") or ""):
        bad.append("improv.yaml told.vantage: needs {names}")
    for name, e in (W.get("effects") or {}).items():
        for ch in e.get("changes") or []:
            kind = ch.get("kind")
            if kind not in CHANGE_KINDS:
                bad.append(f"improv.yaml {name}: change kind '{kind}' is not one of {', '.join(CHANGE_KINDS)}")
                continue
            for f in need[kind]:
                if f not in ch:
                    bad.append(f"improv.yaml {name}: a {kind} change needs {f}")
    lines = [(f"effects.{k}", e.get("mark"), e.get("said")) for k, e in (W.get("effects") or {}).items()]
    lines += [(f"told.{k}", line, (W.get("said") or {}).get(k)) for k, line in (W.get("told") or {}).items()]
    for where, line, said in lines:                      # (f891) each line with text has its record's words, past, its placeholders kept
        if not str(line or "").strip():
            continue
        if not isinstance(said, str) or not said.strip():
            bad.append(f"improv.yaml {where}: needs a said, its words in the past")
            continue
        has, says = (set(f for _, f, _, _ in Formatter().parse(t) if f is not None) for t in (line, said))
        if not has <= says or not says <= has | {"place"}:
            bad.append(f"improv.yaml {where}: its said holds {sorted(says)}, but must hold {sorted(has)} and may add only {{place}}")
    return bad


def what_of(words: str) -> str:
    """The thing attempted, for a mark: the player's words, trimmed of the 'I' and kept short."""
    w = " ".join((words or "").split())
    if w.lower().startswith("the player "):                 # (f391) a summary in the third person: "The player takes out their journal"
        from engine import hygiene
        w = hygiene.second_person(w, whole=True)[4:]
    for lead in ("i try to ", "i attempt to ", "i'll ", "i will ", "i "):
        if w.lower().startswith(lead):
            w = w[len(lead):]
            break
    return w.rstrip(".!").strip()[:80]


def land(ws, words: str, degree: str, refused: set[str] = frozenset(), *, effect: str, subject=None) -> list[str]:
    """Apply an already authorized local effect at the rolled degree and return what actually changed."""
    return landed(ws, words, degree, refused, effect=effect, subject=subject)[0]


def landed(ws, words: str, degree: str, refused: set[str] = frozenset(), *, effect: str, subject=None) -> tuple[list[str], list[str]]:
    """land, with what changed twice: as told now (the mark and the told lines, also the place's mark and the act's brief), and as the
    turn's record says it, in the past (f891)."""
    if degree not in ("success", "strong success", "partial"):
        return [], []
    if effect == "pose" or effect not in W["effects"]:
        return [], []
    if set(W["effects"][effect].get("stands_for") or []) & set(refused):
        return [], []
    if effect == "block":
        from engine import features
        if subject is None or subject.kind != "feature" or not features.open_now(subject, ws.minutes)[0]:
            return [], []
        duration = next(ch["minutes"] for ch in W["effects"]["block"]["changes"] if ch["kind"] == "closed")
        told = features.change(ws, subject, "blocked", degree, minutes=duration)
        return [told], [features.change_said(subject, "blocked", bool(duration))] if told else []
    e, what = W["effects"][effect], what_of(words)
    if subject is not None and effect != "climb":
        what = subject.name
    mark = e["mark"].format(what=what) if e["mark"] and what else ""
    mark = ("roughly, " if degree == "partial" and mark else "") + mark
    if mark:
        ws.add_mark(mark)
    changed = apply_changes(ws, effect, what, degree)
    if changed:
        console.debug(f"improvised ({effect}): made true - {', '.join(changed)}")
    here = ws.player_of(ws.acting).location
    place = ws.world.places.get(here)
    return (([mark] if mark else []) + [W["told"][c.split()[0]].format(names=c.split(" ", 1)[-1]) for c in changed],
            said_lines(effect, what, degree, changed, place.name if place else "this place"))   # (f891) a name, never an id


def said_lines(effect: str, what: str, degree: str, changed: list[str], place: str) -> list[str]:
    """(f891) What land made true as the turn's record says it, in the past (improv.yaml said): a mark's, 'roughly, ' before it on a
    partial as before the mark, and each told line's. {place}: the place's name, where the mark and the told line say "here"."""
    e = W["effects"][effect]
    said = ([("roughly, " if degree == "partial" else "") + e["said"].format(what=what, place=place)] if e.get("mark") and what else [])
    return said + [W["said"][c.split()[0]].format(names=c.split(" ", 1)[-1], place=place) for c in changed]


def _subject_in(source, subject):
    from scenes import material_declaration
    # (c181) An incidental object or someone else's clause cannot authorize a local consequence.
    if (not subject.strip() or material_declaration.conditional(source)
            or re.search(r'''[?"“”]|\b(?:without|never|not|unless|instead|would|might|maybe|pretend|suppose|depending)\b|n't\b''', source, re.I)):
        return False
    principal = re.split(r"\b(?:while|whereas|although|as (?:the|a|she|he|they)|beside|near|next to|nearby)\b", source, 1, flags=re.I)[0]
    if not re.match(r"^\s*(?:i|we)\b", principal, re.I):
        return False
    spans = list(re.finditer(r"(?<!\w)" + re.escape(subject.strip()) + r"(?!\w)", principal, re.I))
    return len(spans) == 1


def _reachable(ws, actor_id):
    from engine import features, objects
    state = ws.player_of(actor_id)
    lying = [e for e in objects.here(ws.store, state.location, ws.minutes)
             if not e.data.get("part") or e.data["part"] == state.spot]
    return features.offered(ws, state.location) + lying + objects.carried(ws.store, actor_id)


def _subject_ref(ws, actor_id, targets, ruling, proposal):
    from engine import objects
    name, chosen = proposal.subject, proposal.target
    if chosen == "actor":
        if proposal.effect == "signal" and name.strip().casefold() in {"i", "we"}:
            return "character:" + actor_id
        return ""
    matching = [e for e in _reachable(ws, actor_id) if e.state not in ("gone", "unseen", "destroyed", "broken")
                and objects.same_thing(e.name, name)]
    if len(matching) != 1:
        return ""
    ent = matching[0]
    if chosen == "needed":
        if not any(n.kind in ("thing", "way", "feature") and objects.same_thing(n.name, name) for n in ruling.needs):
            return ""
    elif not (target := targets.get(chosen)) or target.ref != ent.ref:
        return ""
    if proposal.effect == "block" and not (ent.kind == "feature" and ent.data.get("kind") == "tunnel"):
        return ""
    if proposal.effect == "rig" and ent.kind != "object":
        return ""
    if proposal.effect == "climb" and ent.kind != "feature" and "climbable" not in ent.data.get("tags", []):
        return ""
    return ent.ref


def covered_change(proposal, ref, change, target):
    """One proposal cannot also publish its material result through the primary change list (c181)."""
    from engine import features
    if not proposal or target is None or target.ref != ref:
        return False
    if proposal.effect == "block" and target.kind == "part":
        return (change.becomes == "access" and change.state == "closed"
                or change.becomes == "state" and features.F["becomes"].get(change.state, {}).get("shuts"))
    return change.becomes in W["effects"][proposal.effect].get("stands_for", [])


def covered_ref(ws, actor_id, targets, ruling):
    proposal = getattr(ruling, "place_effect", None)
    if not proposal:
        return ""
    if target := targets.get(proposal.target):
        return target.ref
    return _subject_ref(ws, actor_id, targets, ruling, proposal)


def offer_effect(ws, actor_id, targets, ruling, source, degree, refused):
    """(c181) A model proposal can offer a scoped choice. Only the player's selection can authorize it."""
    from engine import actor, features, operation
    import config
    proposal = getattr(ruling, "place_effect", None)
    if (not config.IMPROVISED_EFFECT_CHOICES or not proposal or degree not in ("success", "strong success", "partial")
            or len(getattr(ws, "plan_now", [])) > 1
            or ws.store.load_question(actor_id) or set(W["effects"][proposal.effect].get("stands_for") or []) & refused
            or actor.actor_of(ws).character_id != actor_id or proposal.eligibility != "unconditional"
            or proposal.source.strip() != source.strip() or not _subject_in(source, proposal.subject)):
        return
    ref = _subject_ref(ws, actor_id, targets, ruling, proposal)
    if not ref:
        return
    me = ws.player_of(actor_id)
    entity = ws.store.load_entity(ref)
    effect = proposal.effect
    if effect == "block":
        if not entity or not features.open_now(entity, ws.minutes)[0]:
            return
        result = features.F["becomes"]["blocked"]["shows"]
    elif effect == "signal":
        if degree == "partial":
            return
        result = f"{effect}, {W['told']['news']}"
    elif effect == "rig":
        result = effect + (f", {W['told']['danger']}" if ws.world.places[me.location].danger else "")
    else:
        result = effect
    label = entity.name if entity else me.character.name
    op = operation.current()
    selection = dict(actor=actor_id, place=me.location, spot=me.spot, ref=ref, effect=effect, source=source,
                     degree=degree, origin=op.id if op else "", snapshot=_scope(entity))
    question = f"{label} ({result}). Confirm? (y/n)"
    ws.ask_next("clarify", question, data=dict(text=source, question=question, place_effect=selection))


def _scope(entity):
    if entity is None:
        return None
    return [entity.kind, entity.state, entity.owner, entity.place, entity.data.get("part"),
            entity.data.get("incarnation"), entity.since, entity.data.get("now")]


def answer_effect(ws, actor_id, selection, text):
    from engine import actor, ledger, questions
    # (c181) A compound "yes, if..." or a fresh deed is never consent to this exact consequence.
    reply = text.strip().casefold().rstrip(".!").strip()
    if reply not in questions.Q["yes"] + questions.Q["no"]:
        return False
    if reply in questions.Q["no"]:
        console.note(questions.dropped(ws.rng))
        return True
    me = ws.player_of(actor_id)
    ref, effect = selection["ref"], selection["effect"]
    entity = next((e for e in _reachable(ws, actor_id) if e.ref == ref), None)
    if (actor.actor_of(ws).character_id != actor_id or selection["actor"] != actor_id
            or (selection["place"], selection["spot"]) != (me.location, me.spot)
            or _scope(entity) != selection["snapshot"]
            or (entity is None and ref != "character:" + actor_id)):
        console.note(questions.dropped(ws.rng))
        return True
    told, said = landed(ws, selection["source"] if entity else me.character.name, selection["degree"], effect=effect, subject=entity)
    if told:
        from engine.domain_events import Acted
        fact = " ".join(told)
        ws.notice(Acted(minute=ws.minutes, place=me.location, what=fact, degree=selection["degree"], by=actor_id))
        ledger.add("changed", place_effect=effect, ref=ref, actor=actor_id, source=selection["source"],
                   selected=text, origin=selection["origin"], say=" ".join(said))     # (f891) the record's words, past
        console.ledger(fact)
        ws.narrate("WHAT IS DIFFERENT NOW: " + " ".join(told), selection["source"])
    return True
