"""(f1052) What the game holds that a look for a particular thing may be answered from (data/rules/interpret.yaml look_names_sought).

The reader names the thing in the player's words (llm/contracts.py ActionIntent.looks_for). Nothing here matches it to a thing: these are
the records, for the character given, as they know them, and the narrator says which one is meant, if any
(scenes/world_prompts.py LOOK_FOR). Only a person's name given as the whole of it is looked up, as a search does
(someone). Nothing here rolls or decides; reading the item box drops one that has run out, as the reader's own lists do."""
from __future__ import annotations

from core.models import Item
from engine import battlefield_builder, candidates, field, inventory as inv, items, locks, mapview, money, mounts, objects, presence, regard, retrieval, stay


def ways(world, me) -> list[str]:
    """The places next to where this character stands, and the ways out, by the labels the reader is given (engine/candidates.py places):
    a neighbouring town by name only when they have been there or heard of it."""
    top = mapview.top_of(world, me.location)
    known = set().union(*mapview.known(world, me.visited, me.location, me.heard))
    named = lambda p: p.name if p.type in ("town", "city", "village") else f"{p.name} ({p.type})"          # as WorldScene.interpret shows them
    return [*(named(p) for p in world.places.values() if p.id != me.location and mapview.top_of(world, p.id) == top),
            *(named(world.places[n]) for n in mapview.graph(world).get(top, {}) if n in known), *(label for _, label in candidates.way_handles(world, top))]


def held(ws, who: str, thing: str = "") -> dict[str, str]:
    """What the game holds where the character `who` stands and for them, a list in words under each name of LOOK_HELD; an empty one is
    left out, and so is one that can only be asked for the acting character when `who` is another. The plants of this country are told
    only when `thing` is one of them, or plants at large, as a search knows them: told at every look, each was shown standing there."""
    me, acting = ws.player_of(who), who == ws.acting
    c, here, state = me.character, ws.world.places.get(me.location), ws.store.load_place(me.location)
    walked = here is not None and not me.delve
    sky = walked and here.type not in battlefield_builder.UNDER and not stay.indoors(here)
    ridden = lambda m: sky and m["id"] == me.mount                    # no record places a mount but its rider's
    kind = lambda b: ws.world.bestiary[b.creature].name.lower() if b.creature in ws.world.bestiary else b.kind or "companion"
    goods: dict[str, list[str]] = {}                                  # by the one who sells them
    for n in presence.people_for(ws, who):
        goods.setdefault(n.label(who), []).extend(w.name for w in ws.wares_of(n))
    for n, item, _ in ws.stock_here(refresh=False) if acting else ():
        goods.setdefault(n.label(who), []).append(inv.label(item))
    stable = mounts.stable_town(ws.world, me.location) if walked else ""
    horses = [m["name"] for m in mounts.stock(ws.world, ws.store.meta.seed, stable)]
    ordered = lambda item: f"{items.MATERIALS[item.material].name} {items.CATALOG[item.base].label or items.CATALOG[item.base].name}"      # never how well it turned out
    orders = [(ordered(Item.model_validate(o["item"])), o["npc_name"], o["ready"] <= ws.minutes) for o in me.commissions]
    lists = {
        "lying": [*map(inv.label, inv.ground_items(state, ws.minutes)), *(e.name for e in objects.within_reach(ws, who)),
                  *dict.fromkeys(f"{b['name']} (dead)" for b in field.keep_bodies(state.bodies, ws.minutes)),
                  *(ws.site_bodies(who) if not me.delve else ()),
                  *(f"{l['name']} ({'open' if locks.is_open(l) else 'locked'})" for l in state.locks if locks.known(l, who))],
        "wild": [g.name for g in inv.GOODS.values() if here.biome in g.grows_in and ws.plant_sought(thing) in (None, g)] if sky and ws.forage_knows(thing) else [],
        "sold": [f"{', '.join(dict.fromkeys(names))} (by {seller})" for seller, names in goods.items() if names],
        "theirs": [*map(inv.label, (*c.equipment.values(), *c.inventory)), *(k.name for k in c.key_items),
                   *(e.name for e in objects.carried(ws.store, who)), *(m["name"] for m in me.mounts if ridden(m)),
                   *([f"a purse with {money.words(c.coins)}"] if c.coins > 0 else ())],
        "box": [inv.label(i) for i in me.stash] if acting and ws.can_store() else [],
        "with": [*(f"{m['name']} ({m.get('role', 'companion').replace('_', ' ')})" for m in presence.hires(ws, who)),
                 *(f"{b.name} ({kind(b)})" for b in presence.companions_here(me))],
        "made": [f"{what} (by {by})" for what, by, done in orders if not done],
        "ready": [f"{what} (from {by})" for what, by, done in orders if done],
        "mounts": [m["name"] for m in me.mounts if not ridden(m)],
        "stable": [f"{', '.join(horses)} (at the stable in {ws.world.places[stable].name})"] if horses else [],
        "ways": ways(ws.world, me) if walked else [],
    }
    return {name: "; ".join(rows) for name, rows in lists.items() if rows}


def someone(ws, who: str, thing: str) -> str:
    """The id of the person looked for by their name and nothing more, who is looked for as a search does it (WorldScene.seek_person), or "".
    Never one of whom only something is looked for, nor one who stands here under a name they know (a look shows those), nor the dead,
    nor one who lies senseless; nor when a plant has the name, or one who travels with them (the look's lists hold those)."""
    whole = " ".join(thing.split()).strip(" .,!?;:").lower()
    with_them = (*(m["name"] for m in presence.hires(ws, who)), *(b.name for b in presence.companions_here(ws.player_of(who))))
    if any(whole == g.name.lower() for g in inv.GOODS.values() if g.grows_in) or any(whole in (n.lower(), n.split()[0].lower()) for n in with_them):
        return ""
    rows = [r for r in retrieval.named_in(ws.store, thing) if whole in (r.name.lower(), r.name.split()[0].lower())]
    if len(rows) != 1 or rows[0].gone or rows[0].id in presence.sleeping_people(ws):
        return ""
    return "" if any(n.id == rows[0].id and regard.of(n, who).name_known for n in presence.people_for(ws, who)) else rows[0].id


def brief(ws, who: str, thing: str, text: str, headings: dict[str, str], at: str = "") -> str:
    """What the look's brief gains: `text` with the thing looked for and what is held, each list under its heading, and where when `at`
    says; "" for any other look."""
    thing = " ".join(thing.split()).strip(" .,!?;:")
    if not thing:
        return ""
    return text.format(thing=thing, at=at, held=" | ".join(f"{headings[k]}: {v}" for k, v in held(ws, who, thing).items()) or "nothing")
