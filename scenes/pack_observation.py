"""A deliberate inspection of one's own pack reads the same possessions as the inventory command."""
import re

from engine import addressing, inventory, items, operation, reach
from llm.contracts import ActionIntent
from ui import console


CONTAINER = r"my (?:own )?(?:pack|backpack|bag|inventory)"
INSPECTION = re.compile(rf"(?:i )?(?:inspect|check|examine|search|look (?:in|inside|through|at)) {CONTAINER}"
                        r"(?: before (?:setting (?:out|off)|leaving|departing))?[.!]?")
CONTENTS = re.compile(rf"(?:what(?:'s| is) (?:in|inside) {CONTAINER}|what am i carrying)\?")
POSSESSION = re.compile(r"(?:do i (?:have|carry)|am i carrying) ((?:[\w'-]+[ ,]+)*[\w'-]+)\?")
ARTICLE = re.compile(r"^(?:my|a|an|any|the|some) ")
LINK = re.compile(r"\b(?:a|an|the|my|your|their|of|at|with|for|to|from|on|in|when|if|before|after|unless|under|over)\b")
MATERIAL_NAMES = frozenset(ARTICLE.sub("", name.casefold()) for name in (
    *(g.name for g in inventory.GOODS.values()), *(i.name for i in items.CATALOG.values()),
    *inventory.RULES["good_forms"], *(name for tools in reach.R["tools"].values() for name in tools)))


def possession_question(ws, words):
    query = POSSESSION.fullmatch(words)
    if not query:
        return False
    contents, _, container = query[1].rpartition(" in ")
    scoped = bool(contents and re.fullmatch(CONTAINER, container))
    chunks = re.split(r",\s*(?:and |or )?|\s+(?:and|or)\s+", contents if scoped else query[1])
    c = ws.player_of(ws.acting).character
    names = MATERIAL_NAMES | {ARTICLE.sub("", n.casefold()) for n in (
        *(items.display_name(i) for i in (*c.inventory, *c.equipment.values())),
        *(k.name for k in c.key_items), *(e.name for e in ws.carried_things()))}
    for chunk in chunks:
        body = ARTICLE.sub("", chunk)
        if body == chunk or not body:
            return False
        if not (scoped and not LINK.search(body) or any(
                body == name or body.endswith(" " + name) and not LINK.search(body[:-len(name)]) for name in names if name)):
            return False
    return True


def groups(ws, source):
    parts = addressing.parts(source)
    normalized = source.replace(addressing.APOS, "'")
    spans, end = [], 0
    for p in parts:
        remaining = normalized[end:]
        start = end + len(remaining) - len(remaining.lstrip())
        end = start + len(p.text)
        if p.quoted or normalized[start:end] != p.text:
            return []
        words = " ".join(p.text.casefold().split())
        if INSPECTION.fullmatch(words) or CONTENTS.fullmatch(words):
            spans.append((True, start, end))
        elif spans and spans[-1][0] and possession_question(ws, words):
            spans[-1] = (True, spans[-1][1], end)
        else:
            spans.append((False, start, end))
    if normalized[end:].strip():
        return []
    return [(own, source[start:end]) for own, start, end in spans]


def own_step(actor, words):
    step = ActionIntent(kind="look")
    step._pack_viewer = actor
    step._source_clause = words
    return step


def whole(ws, source):
    parts = groups(ws, source)
    if len(parts) == 1 and parts[0][0]:
        return [own_step(ws.acting, source)]
    return None


def mixed(ws, source, plan):
    if len(plan) < 2:
        return
    parts = groups(ws, source)
    if len(parts) != len(plan) or not any(own for own, _ in parts):
        return
    for (own, words), step in zip(parts, plan):
        if (own and step.kind in {"look", "search"} and not step.force and not step.mark
                and not getattr(step, "_compound", None) and not getattr(step, "_material_guard", None)
                and getattr(step, "_source_clause", "") in (None, "", words)):
            step._pack_viewer, step._source_clause = ws.acting, words


def show(ws, actor):
    c = ws.store.load_player(actor).character
    view, terminal = console.inventory_snapshot(c, ws.carried_things())
    op = operation.current()
    if op:
        op.deed_effect = "inventory_inspection"
        op.result_facts["inventory"] = {k: view[k] for k in ("items", "keys", "carried", "equipped")}
    console.inventory_observation(view, terminal)
