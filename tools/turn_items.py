"""Check the saved physical holders after a test input (c306)."""
import json

from engine import clock, inventory, markers


def _characters(store, live_player):
    latest = None
    if live_player is not None:
        latest = live_player.model_dump(include={"character": {"id", "inventory", "equipment", "key_items"},
                                                 "stash": True, "commissions": True})
    for slot in store._players.ids():
        saved = json.loads(store.player_text(slot))
        who = saved["character"].get("id", slot)
        if latest is not None and who == latest["character"]["id"]:
            yield who, latest
            latest = None
        else:
            yield who, saved
    if latest is not None:
        yield latest["character"]["id"], latest


def item_problems(store, *, live_player=None, duplicate_ids=None) -> list[str]:
    problems = []
    item_locations = {}
    actors = set()

    def locate(uid, where, known, index=None):
        if not isinstance(uid, str) or not uid.strip():
            position = f"{where}[{index}]" if index is not None else where
            problems.append(f"{position} has no item ID")
        else:
            known.setdefault(uid, []).append(where)

    def duplicates(known, key_owner=None):
        for uid, places in known.items():
            if len(places) > 1:
                first, *others = sorted(places)
                for other in others:
                    if other == first:
                        message = f"item {uid!r} occurs twice in {first}"
                    else:
                        message = f"item {uid!r} occurs in both {first} and {other}"
                    problems.append(message)
                    if duplicate_ids is not None:
                        # (c314) A move can change both locations while the same extra copies remain.
                        duplicate_ids[message] = (key_owner, uid)

    def quantity(count, where):
        if type(count) is not int or count <= 0:
            problems.append(f"{where} has invalid quantity {count!r}")

    def lot(item, where, index=None):
        if not isinstance(item, dict):
            problems.append(f"{where} has no item record")
            return
        uid = item.get("uid")
        locate(uid, where, item_locations, index)
        quantity(item.get("quantity", 1), f"{where} item {uid!r}")

    def bag(items, where):
        for index, item in enumerate(items):
            lot(item, where, index)

    # (c306) One read transaction keeps all holders at the same saved instant, including other characters' writes.
    with store.transaction():
        for who, player in _characters(store, live_player):
            actors.add(who)
            char = player["character"]
            bag(char.get("inventory", []), f"{who} pack")
            for worn, item in char.get("equipment", {}).items():
                lot(item, f"{who} worn {worn}")
            bag(player.get("stash", []), f"{who} stash")
            for index, order in enumerate(player.get("commissions", [])):
                lot(order.get("item"), f"{who} commission", index)
            keys = {}
            for index, key in enumerate(char.get("key_items", [])):
                locate(key.get("id"), f"{who} keys", keys, index)
            duplicates(keys, who)

        now = store._kv("campaign")["minutes"]
        cutoff = now - inventory.RULES["ground_days"] * clock.MINUTES_PER_DAY
        floors = store._db.execute("SELECT id, json_extract(json, '$.ground') FROM places "
                                   "WHERE json_array_length(json, '$.ground') > 0")
        for place, ground in floors:
            for index, pile in enumerate(json.loads(ground)):
                if pile["minute"] > cutoff:
                    lot(pile.get("item"), f"{place} ground", index)

        sellers = store._db.execute("SELECT id, json_extract(json, '$.possessions', '$.stock') FROM npcs "
                                    "WHERE json_array_length(json, '$.possessions') > 0 OR json_array_length(json, '$.stock') > 0")
        for npc, saved in sellers:
            possessions, stock = json.loads(saved)
            bag(possessions or [], f"{npc} possessions")
            bag(stock or [], f"{npc} stock")

        holders = store._db.execute("SELECT ref, kind, state, owner, place, json_extract(json, '$.data') FROM entities "
                                    "WHERE kind IN ('support_carrier', 'object', 'fact') OR (kind = 'stock' AND state = 'held')").fetchall()
        # (f1001) A standing fact holds items, loose things and coin; the two ends of each loose thing must agree.
        kept_by = {thing: ref for ref, kind, state, _, _, saved in holders if kind == "fact" and state == "standing"
                   for thing in json.loads(saved)["things"]}
        kept = {ref for ref, kind, state, *_ in holders if kind == "object" and state == "kept"}
        problems.extend(f"{fact} holds {thing!r}, which is not kept" for thing, fact in kept_by.items() if thing not in kept)
        for ref, kind, state, owner, place, saved in holders:
            data = json.loads(saved) if saved else {}
            if kind == "support_carrier":
                bag(data.get("cargo", []), f"{ref} cargo")
            elif kind == "fact":
                if state != "standing" and (data["items"] or data["things"] or data["coin"]):
                    problems.append(f"{ref} has ended and still holds something")
                bag(data["items"], f"{ref} holds")
                if type(data["coin"]) is not int or data["coin"] < 0:
                    problems.append(f"{ref} holds invalid coin {data['coin']!r}")
            elif state == "kept":
                if owner != kept_by.get(ref):
                    problems.append(f"{ref} is kept by {owner!r}, which does not hold it")
            elif kind == "stock":
                quantity(data.get("count"), f"held stock {ref}")
            elif state == "carried":
                if not owner:
                    problems.append(f"{ref} is carried without a holder")
                elif owner not in actors and not store.npc_exists(owner):
                    problems.append(f"{ref} is carried by missing holder {owner!r}")
                pos = data.get("physical_item", {})
                anchor = pos.get("support") or data.get("placement", {}).get("anchor")
                if anchor or pos and pos.get("relation") != "hand":
                    problems.append(f"{ref} is carried by {owner!r} and placed at {anchor or pos.get('relation')!r}")
            elif state in {"here", "hidden", "broken"}:
                if not place:
                    problems.append(f"{ref} is {state} without a place")
                pos = data.get("physical_item", {})
                if pos.get("relation") == "hand":
                    problems.append(f"{ref} lies at {place!r} and is marked in hand")
                support = pos.get("support")
                marker = data.get("placement", {}).get("anchor")
                if support and marker and support != marker and markers.visible(store, store.load_entity(ref), now):
                    problems.append(f"{ref} is placed at both {support!r} and {marker!r}")
    duplicates(item_locations)
    return problems
