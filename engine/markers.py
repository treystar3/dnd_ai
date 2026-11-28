"""A deliberate placement binds a loose object to an observed anchor in this place (c151)."""
from dataclasses import dataclass
import re

from engine import features, ledger, objects


def enabled():
    return objects.O["marker_relations"]


def words(key, **fields):
    return objects.O["marker_text"][key].format(**fields)


def _choices(key):
    return "|".join(re.escape(s) for s in sorted(objects.O["marker_words"][key], key=len, reverse=True))


_DEFERRED = re.compile(r"""[?"“”';:]|\b(?:if|unless|provided|pretend|imagine|instead|not|never|only|before|after|when|until|"""
                       r"""later|tomorrow|might|maybe|perhaps|possibly|would|could|should|once|assuming|depending|but|or)\b""", re.I)


@dataclass(frozen=True)
class Placement:
    item: str
    relation: str
    posture: str
    anchor: str
    owned: bool


def reading(text):
    if not enabled():
        return None
    line = text.strip().rstrip(".!").strip()
    if _DEFERRED.search(line):
        return None
    parts = re.split(r"\s*,\s*|\s+(?=so (?:i|we)\b|to (?:mark|find|show|remember)\b)", line, maxsplit=1, flags=re.I)
    if len(parts) == 2 and not re.fullmatch(
            r"(?:so (?:that )?(?:i|we) can|to) (?:find|mark|remember|recognize|show|locate|identify)\b[\w '\-]*", parts[1], re.I):
        return None
    m = re.fullmatch(rf"(?:i\s+)?(?:{_choices('place')})\s+(?:down\s+)?(.+?)\s+({_choices('relations')})\s+(.+)", parts[0], re.I)
    if not m:
        return None
    item, relation, anchor = (x.casefold() for x in m.groups())
    owned = item.startswith("my ")
    item = re.sub(r"^(?:the|a|an|my)\s+", "", item).strip()
    match = re.search(rf"\s+({_choices('postures')})$", item)
    posture = match[1] if match else ""
    if match:
        item = item[:match.start()].strip()
    if not posture and not re.search(r"\b(?:mark|marker|sign|find|spot|remember|again|back)\b", text, re.I):
        return None
    anchor = re.sub(r"^(?:the|a|an)\s+", "", anchor)
    anchor = re.split(r"[,.;!?]|\b(?:so|to mark|to show|to find|that|which|where)\b|"
                      r"\s+(?=(?:the|a|an|i|we|you|she|he|they)\s)", anchor, maxsplit=1)[0].strip()
    if not item or not anchor or re.search(r"\b(?:and|then)\b", item + " " + anchor):
        return None
    return Placement(item, relation, posture, anchor, owned)


def observed(ws, actor_id, text):
    if enabled() and text:
        state = ws.__dict__.setdefault("_shown_here", {})
        sighting = (actor_id, ws.player_of(actor_id).location, text)
        state["passages"] = (state.get("passages", []) + [sighting])[-6:]


def proposal(text):
    """Recognize posture and purpose more broadly than the grammar that authorizes the act."""
    if not enabled():
        return False
    relations = _choices("relations")
    if re.search(rf"\b(?:{_choices('postures')})\s+(?:{relations})\b", text, re.I):
        return True
    purposes = r"mark|marker|sign|find|spot|remember|again|back"
    return bool(re.search(rf"\b(?:{_choices('place')})\b", text, re.I) and
                re.search(rf"\b(?:{relations})\b", text, re.I) and re.search(rf"\b(?:{purposes})\b", text, re.I))


def bind_step(text, plan):
    if not enabled():
        return
    # (c151) A proposed position can be discussed or deferred without authorizing the ruling.
    if not proposal(text):
        return
    from llm.contracts import ActionIntent
    accepted = len(plan) == 1 and reading(text) is not None
    for i, step in enumerate(plan):
        step.mark = ""
        if step.kind in ("look", "search"):
            step._placement_sight = independent_sight(text)
            continue
        if (step.kind == "pick_up" and re.match(r"^\s*(?:I\s+)?(?:pick up|take|retrieve|collect|lift)\s", text, re.I)
                and not _DEFERRED.search(text)):
            continue
        if step.kind not in ("drop", "other", "move", "pick_up"):
            continue
        plan[i] = ActionIntent(kind="other", summary=text)
        plan[i]._unconfirmed_placement = not accepted


def independent_sight(text):
    from scenes import markup
    opening = (r"(?:i\s+)?(?:look|inspect|examine|notice|observe|watch|check|search)\b|"
               r"(?:what (?:do i see|can i see|is|are)|(?:can|do) i see|(?:is|are) there)\b")
    for kind, segment in markup.segments(text):
        if kind == "speech":
            continue
        for clause in re.split(rf"[.!?;,]|\b(?:and|but)\s+(?=(?:{opening}))", segment, flags=re.I):
            clause = clause.strip()
            if re.match(opening, clause, re.I) and not proposal(clause):
                return clause
    return ""


def _anchor(ws, actor_id, asked):
    place = ws.player_of(actor_id).location
    direct = [e for e in features.here(ws.store, place) if e.state not in ("unseen", "gone")]
    direct += [e for e in objects.here(ws.store, place, ws.minutes) if e.state == "here"]
    same = [e for e in direct if objects.same_thing(asked, e.name)]
    if len(same) == 1:
        return same[0].ref, same[0].name
    if same:
        return "", ""
    earlier = {e.data["placement"]["anchor"]: e.data["placement"]["label"] for e in direct if
               e.kind == "object" and visible(ws.store, e, ws.minutes) and
               objects.same_thing(asked, e.data["placement"]["label"])}
    if earlier:
        return next(iter(earlier.items())) if len(earlier) == 1 else ("", "")
    nouns = objects.O["marker_words"]["fixtures"]
    head = asked.split()[-1]
    if head not in nouns:
        return "", ""
    # (c151) A shown physical detail can anchor a sign without rolling new loot or passageways.
    claimed = r"\b" + r"\s+".join(re.escape(w) for w in asked.split()) + r"\b"
    denied = r'["“”]|\b(?:no|not|never|without|like|if|could|might|would|seems?|imagines?|beyond|distant)\b'
    sightings = [s for s in ws.world.places[place].visible if not re.search(denied, s, re.I)]
    for who, where, paragraph in (ws.__dict__.get("_shown_here") or {}).get("passages", []):
        if who != actor_id or where != place:
            continue
        for sentence in re.split(r"[.!?]", paragraph):
            if re.search(denied, sentence, re.I):
                continue
            if re.search(rf"\b(?:into|beside|through|under|at|against|over|beneath|near|on)\s+(?:the|a|an)\s+(?:[\w'-]+\s+){{0,2}}{claimed}", sentence, re.I):
                sightings.append(sentence)
    if any(re.search(claimed, s, re.I) for s in sightings):
        return f"sight:{place}:{objects._slug(asked)}", objects.name_of(asked)
    return "", ""


def matching(ws, actor_id, name):
    place = ws.player_of(actor_id).location
    return [e for e in objects.here(ws.store, place, ws.minutes) + objects.carried(ws.store, actor_id)
            if objects.same_thing(name, e.name)]


def prepare(ws, actor_id, put, ruling):
    ref, label = _anchor(ws, actor_id, put.anchor)
    if not ref:
        return None, words("absent_anchor")
    items = matching(ws, actor_id, put.item)
    if put.owned:
        items = [e for e in items if e.owner == actor_id]
    needs = [n for n in ruling.needs if n.kind == "thing" and objects.same_thing(n.name, put.item)]
    if not items:
        place = ws.player_of(actor_id).location
        hidden = ws.store.find_entities(kind="object", state="hidden", place=place)
        if put.owned or any(objects.same_thing(put.item, e.name) for e in hidden):
            return None, words("absent_item")
    if len(items) > 1 or not items and len(needs) > 1:
        return None, words("ambiguous")
    if not items and not needs:
        return None, words("absent_item")
    if items and (items[0].ref == ref or items[0].state not in ("here", "carried") or
                  "heavy" in items[0].data.get("tags", ()) or items[0].owner not in ("", actor_id)):
        return None, words("immovable")
    if not items and "heavy" in objects.tags_for(needs[0].name, needs[0].what):
        return None, words("immovable")
    if not items or items[0].state == "carried":
        here = ws.player_of(actor_id).location
        kept = ws.store.find_entities(kind="object", state=("here", "broken", "hidden"), place=here)
        if sum(not e.owner and e.data.get("made_by") != "authored" and not objects._faded(e, ws.minutes)
               for e in kept) >= objects.O["per_place"]:
            return None, words("full")
    return (ref, label, items[0].ref if items else "", needs[:1] if not items else []), ""


def place_marker(ws, actor_id, put, prepared):
    ref, label, object_ref, needs = prepared
    if object_ref:
        obj = ws.store.load_entity(object_ref)
    else:
        n = needs[0]
        obj = objects.make(ws.store, ws.player_of(actor_id).location, n.name, n.what, minute=ws.minutes)
    if obj.state == "carried":
        objects.drop(ws.store, obj, ws.player_of(actor_id).location, ws.minutes)
    else:
        objects.displace(ws.store, obj)
    objects._unmark(ws.store, obj)
    obj.data["part"] = ref if ref.startswith("feature:") else ""
    obj.data["touched"] = ws.minutes
    obj.data["placement"] = {"actor": actor_id, "anchor": ref, "label": label, "relation": put.relation, "posture": put.posture}
    ws.store.save_entity(obj)
    say = description(obj, actor_id, placing=True)
    ledger.add("left", {"what": obj.name}, ref=obj.ref, target=ref, say=say)
    return say


def description(obj, actor_id, placing=False):
    fact = obj.data["placement"]
    position = " ".join(x for x in (fact["posture"], fact["relation"], fact["label"]) if x)
    if placing:
        return words("placed", name=obj.name, position=position)
    return words("yours" if fact["actor"] == actor_id else "visible", name=obj.name[:1].upper() + obj.name[1:], position=position)


def visible(store, obj, now):
    fact = obj.data.get("placement")
    if not fact or obj.state != "here":
        return False
    if fact["anchor"].startswith("sight:"):
        return True
    anchor = store.load_entity(fact["anchor"])
    if anchor is None or anchor.place != obj.place:
        return False
    return anchor.state not in ("unseen", "gone", "hidden", "carried", "destroyed", "broken") and not (
        anchor.kind == "object" and objects._faded(anchor, now))


def placed_here(ws, actor_id):
    here = ws.player_of(actor_id).location
    return [obj for obj in objects.here(ws.store, here, ws.minutes) if visible(ws.store, obj, ws.minutes)]


def inspection(ws, actor_id, text):
    if not enabled():
        return ""
    own = bool(re.search(r"\b(?:what (?:did|have) I (?:leave|left)|(?:sign|trace|mark) (?:that |of )(?:I|my)|I (?:left|set|placed|put))\b", text, re.I))
    marker = bool(re.search(r"\b(?:marking|(?:way)?markers?|waymarks?)\b", text, re.I))
    broad = re.search(r"\bwhat (?:did|have) I (?:leave|left)\b", text, re.I)
    sign = bool(re.search(r"\b(?:sign|trace|mark)\b", text, re.I))
    if not marker and not broad and not (own and (sign or re.search(rf"\b(?:{_choices('postures')})\b", text, re.I))):
        return ""
    rows = [e for e in placed_here(ws, actor_id) if not own or e.data["placement"]["actor"] == actor_id]
    tokens = objects._words(text)
    named = [e for e in rows if objects._words(e.name) & tokens or objects._words(e.data["placement"]["label"]) & tokens]
    bare = bool(re.search(r"\b(?:a|the|my|any|our|those|these|nearby|for)\s+(?:way)?markers?[.?!]?\s*$", text, re.I))
    if re.search(r"\bmy\s+(?:way)?markers?\b", text, re.I):
        rows = [e for e in rows if e.data["placement"]["actor"] == actor_id]
        named = [e for e in named if e in rows]
    return " ".join(description(e, actor_id) for e in (named or (rows if broad or bare else []))) or words("none")


def show_inspection(ws, actor_id, text, intent):
    if getattr(intent, "_placement_sight", None) == "":
        present = " ".join(description(obj, actor_id) for obj in placed_here(ws, actor_id))
        fact = present or words("none")
    else:
        fact = inspection(ws, actor_id, text)
    if not fact:
        return False
    from ui import console
    console.narrate(fact)
    ws.remember_narration(fact)
    return True
