"""Actor-local physical controls and reader binding for the opt-in placement trial."""
import re

from engine import actor, objects, operation, physical_placement as physical
from llm.contracts import ActionIntent
from scenes import declaration_play, placement_reading
from ui import console


def _norm(words):
    return " ".join(words.casefold().split()).strip().removesuffix(".").removesuffix("!")


def _noun(words):
    return re.sub(r"^(?:the|a|an) ", "", _norm(words))


def view(ws):
    items, surfaces = physical.accessible(ws, ws.acting)
    public = dict(items=[], supports=[])
    refs = {}
    for i, item in enumerate(items, 1):
        key = f"item{i}"
        refs[key] = item.ref
        public["items"].append(dict(key=key, name=item.name, custody=item.state,
                                    position=physical.whereabouts(ws.store, item)["position"]))
    for i, surface in enumerate(surfaces, 1):
        key = f"support{i}"
        refs[key] = surface.ref
        public["supports"].append(dict(key=key, **physical.named_support(surface)))
    return public, refs


def _named(words, rows):
    noun = _noun(words)
    return [r for r in rows if _noun(r["name"]) == noun or _noun(r["name"]).endswith(" " + noun)]


def _control(ws, line, public, refs):
    if line in {"look", "look around", "look about", "inspect surroundings"} and refs:
        return True, physical.prepare(ws, ws.acting, "look")
    match = re.fullmatch(r"(inspect|open|close) (.+)", line)
    if match:
        act, noun = match.groups()
        items = _named(noun, public["items"]) if act == "inspect" else []
        supports = _named(noun, public["supports"])
        if len(items) + len(supports) == 1:
            return True, physical.prepare(ws, ws.acting, act, refs[items[0]["key"]] if items else "",
                                          refs[supports[0]["key"]] if supports else "")
        if items or supports:
            return True, None
    pickup = re.fullmatch(r"(?:take|retrieve|pick up) (.+?) from (.+)", line)
    if pickup:
        items = _named(pickup[1], public["items"])
        places = [("floor", "")] if _noun(pickup[2]) == _noun(physical.source_for("floor", None)) else []
        for row in public["supports"]:
            support = ws.store.load_entity(refs[row["key"]])
            relations = ("pinched", "moving", "fixed", "floor") if row["motion"] != "fixed" else ("fixed", "floor")
            for relation in relations:
                if _noun(pickup[2]) == _noun(physical.source_for(relation, support)):
                    places.append((relation, support.ref))
        if places and items:
            if len(items) != 1 or len(places) != 1:
                return True, None
            relation, support_ref = places[0]
            return True, physical.prepare(ws, ws.acting, "take", refs[items[0]["key"]], support_ref, relation)
    return False, None


def _mentions(index, words):
    # (c201) An inaccessible known noun can block a fabricated action without entering the reader's view.
    tokens = objects._words(words)
    return any(objects._head(name) in tokens for names in index.data["names"].values() for name in names)


def _physical_attempt(index, line, *, exact=False):
    # (c201) A mistaken elsewhere vote cannot hand an owner's requested pickup to the scenery writer.
    methods = "|".join(placement_reading._METHOD.values())
    deed = re.match(rf"(?:i (?:try to |attempt to )?|please )?(?:\w+ly )*(?:{methods})\b(.*)", line)
    if not deed:
        return False
    subject = re.split(r"\b(?:near|beside|beyond|next to|alongside)\b", deed[1], maxsplit=1)[0]
    if exact:
        return any(re.search(r"(?<!\w)" + re.escape(_noun(name)) + r"(?!\w)", subject)
                   for aliases in index.data["names"].values() for name in aliases)
    return _mentions(index, subject)


def _ordinary_subject(ws, line, public):
    chosen = re.fullmatch(r"(?:i )?(?:pick up|take|retrieve|collect|inspect|examine|look at) (.+)", line)
    if not chosen:
        return False
    name = _noun(chosen[1])
    if any(_noun(row["name"]) == name for row in public["items"]):
        return False
    me = ws.player_of(ws.acting)
    return any(_noun(item.name) == name and not item.owner and "physical_item" not in item.data
               and (not item.data.get("part") or item.data["part"] == me.spot)
               for item in objects.here(ws.store, me.location, ws.minutes))


def prepare(ws, words):
    index = ws.store.load_entity(physical.REGISTRY)
    if not index:
        return None
    public, refs = view(ws)
    line = _norm(words)
    if _ordinary_subject(ws, line, public):
        return None
    match, offer = _control(ws, line, public, refs)
    route, wire = "control", None
    reason = "unsettled"
    if not match:
        names = _mentions(index, words)
        direct = re.fullmatch(r"(?:inspect|open|close) (.+)", line)
        absent = direct and any(_noun(name) == _noun(direct[1])
                                for ref, aliases in index.data["names"].items() if ref not in refs.values() for name in aliases)
        if not refs or absent:
            if not (absent or _physical_attempt(index, line, exact=True)):
                return None
            route, reason = "out_of_reach", "unavailable"
        else:
            read = placement_reading.read(words, public)
            if read and read.action == "elsewhere" and not _physical_attempt(index, line):
                return None
            if not names and (read is None or read.action == "unresolved"):
                return None
            route = "reader"
            wire = read.model_dump() if read else None
            chosen = placement_reading.validate(words, public, read)
            if chosen:
                offer = physical.prepare(ws, ws.acting, chosen["action"], refs.get(chosen["item"], ""),
                                         refs.get(chosen["support"], ""), chosen["relation"])
    trace = dict(route=route, reading=wire, public=public)
    return step(ws.acting, words, offer, reason), trace


def step(who, words, offer, reason):
    intent = ActionIntent(kind="look" if offer and offer.action in ("look", "inspect") else "other", summary=words)
    intent._placement_choice = (who, offer, reason)
    intent._source_clause = words
    return intent


def execute(ws, intent):
    who, offer, reason = intent._placement_choice
    op = operation.current()
    if not op or who != ws.acting or op.actor != who:
        return
    if offer is None and reason == "unsettled":
        result = physical.refusal()
        result.update(reason=reason, text=declaration_play.WORDING["unavailable"])
    else:
        result = physical.execute(ws, offer)
    op.result_facts.setdefault("physical_placement", []).append(result)
    if result["action"] == "look" and _norm(intent._source_clause) in {"look", "look around", "look about"}:
        ws.on_look(intent, intent._source_clause)
    if result["status"] == "unresolved":
        ws.refuse_for(who, result["text"], private=True)
    else:
        actor.turn_of(ws).add("ran", intent.kind)
        console.note(result["text"])
    declaration_play.record_note(ws, result["text"])
