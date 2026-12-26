"""(c267) A named item resolves to the right lot and character without changing the campaign."""
import re
import sys
from dataclasses import FrozenInstanceError, replace
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import simlib
from core.models import Item, KeyItem
from engine import actions, holding, inventory, items, objects, quests
from storage import statehash


def pack_item(uid, name, base="goods", **fields):
    item = Item(uid=uid, name=name, base=base, **fields)
    return holding.item_ref("mara", "pack", "", item)


def expect(refs, phrase, wanted, also=(), *, whole_words=False):
    found = holding.resolve(refs, phrase, whole_words=whole_words)
    assert (found.ref, found.also) == (wanted, also), (phrase, found, wanted, also)


def catalog_names():
    refs = [pack_item(f"good-{gid}", good.name, good=gid) for gid, good in inventory.GOODS.items()]
    refs.extend(pack_item(f"base-{bid}", base.name, bid) for bid, base in items.CATALOG.items()
                if bid not in ("goods", "raw_material"))
    refs.extend(pack_item(f"raw-{mid}", f"raw {material.name}", "raw_material", material=mid)
                for mid, material in items.MATERIALS.items())
    vocabulary = set()
    plurals = 0
    for ref in refs:
        name = items.display_name(ref.thing)
        found = holding.resolve(refs, name)
        assert found.ref == ref, (name, ref, found)
        head, of, rest = name.partition(" of ")
        if not head.endswith("s"):
            phrase = quests.plural(head) + of + rest
            found = holding.resolve(refs, phrase)
            assert found.ref == ref, (phrase, ref, found)
            plurals += 1
        vocabulary.update(w for w in re.findall(r"[a-z]+", name.lower()) if len(w) >= 3 and w not in holding.SMALL)

    differing = {w for w in vocabulary if holding.stem(w) != holding.stem(quests.plural(w))}
    assert not differing, differing                      # (f980) the axes too
    name_keys = {holding.stem(w) for w in vocabulary}
    for action in actions.BY_KIND.values():
        for verb in action.verbs:
            key = holding.stem(verb)
            if key != inventory._stem(verb):
                assert key not in name_keys and not any(len(key) >= 3 and key in word for word in name_keys), verb
    print(f"ok   {len(refs)} catalog names and {plurals} plural names resolve to their own lots")


def names_and_ranks():
    assert holding.words("Leave picks") == set()
    assert holding.words("leaves") == {"leaf"}
    assert holding.words("the Seer's_wolf-hide!") == {"seer", "wolf", "hide"}

    rope, ladder = pack_item("r", "rope", good="rope"), pack_item("l", "rope ladder")
    expect([rope, ladder], "the rope ladder", ladder)
    expect([ladder, rope], "the rope", rope)
    iron = pack_item("iron", "iron longsword", "longsword")
    plain = pack_item("plain", "longsword", "longsword")
    titled = pack_item("named", "Dawnbreaker", "longsword", title="Bane of Wyrms")
    expect([iron, plain], "the longsword", plain)
    expect([plain, titled], "Dawnbreaker longsword", titled)
    expect([titled, plain], "the longsword", plain)
    expect([titled], "wyrms", titled)
    expect([iron], "my old longsword", iron)

    short = pack_item("short", "small brass bottle")
    long = pack_item("long", "large brass stoppered bottle")
    expect([short, long], "stoppered brass", long)
    pick = pack_item("pick", "pickaxe")
    axe = pack_item("axe", "battleaxe", "battleaxe")
    bow = pack_item("bow", "crossbow", "crossbow")
    raw = pack_item("ore", "raw iron", "raw_material", material="iron")
    for phrase in ("pick up the stone", "picks up the stone"):
        expect([pick], phrase, None)
    expect([axe], "axe", axe)
    expect([bow], "bow", bow)
    expect([axe], "ax", None)
    expect([raw], "I look around", None)
    clothes = [pack_item("robes", "archmage's raiment", "archmage_raiment"),
               pack_item("clothes", "traveler's clothes", "clothes")]
    expect(clothes, "the seer's cowl", None)
    leaf = pack_item("leaf", "silverleaf", good="silverleaf")
    expect([leaf], "she leaves it", leaf)
    expect([leaf], "she leaves it", None, whole_words=True)
    torch = pack_item("torch", "torch", good="torch")
    expect([torch], "I drop the torch by the door.", torch, whole_words=True)
    beacon = pack_item("beacon", "beacon", good="torch")
    expect([beacon], "torches", beacon)
    expect([iron], "sword", iron)
    expect([iron], "sword", None, whole_words=True)
    hide = pack_item("hide", "raw wolf hide", "raw_material")
    expect([hide], "wolf-hide", hide)
    for phrase in (None, "", "the and my", "unicorn"):
        expect([torch], phrase, None)
    expect([], "torch", None)


def lot_identity():
    wolf = pack_item("w", "venison", good="venison", origin="wolf", quantity=2)
    boar = pack_item("b", "venison", good="venison", origin="boar", quantity=3)
    spare = pack_item("s", "venison", good="venison", origin="boar", quantity=7)
    expect([wolf, boar], "venison", wolf, (boar,))
    expect([boar, wolf], "venison", boar, (wolf,))
    expect([boar, spare], "venison", boar)
    expect([wolf, boar, spare], "venison", wolf, (boar,))
    blade = pack_item("a", "longsword", "longsword")
    twin = pack_item("b", "longsword", "longsword")
    expect([blade, twin], "longsword", blade)

    keys = [KeyItem(id=issuer, name="market seal") for issuer in ("guild", "council")]
    seals = [holding.Ref("mara", "key", "", key.id, key.name, "", 1, key) for key in keys]
    expect(seals, "market seal", seals[0], (seals[1],))

    a = pack_item("a", "brass bottle")
    b = pack_item("b", "glass bottle")
    exact = pack_item("c", "bottle")
    expect([a, b, exact], "bottle", exact)
    changed = replace(wolf, name="renamed", extra="other", n=12, thing=spare.thing, slot="hand")
    assert wolf == changed and hash(wolf) == hash(changed)
    for field, value in (("id", "another"), ("owner", "elin"), ("store", "ground"), ("place", "parth")):
        different = replace(wolf, **{field: value})
        assert wolf != different, field
        if field != "id":
            assert not holding.same_lot(wolf, different), field
    for record, field in ((wolf, "id"), (holding.Found(wolf), "ref")):
        try:
            setattr(record, field, None)
        except FrozenInstanceError:
            continue
        raise AssertionError(f"{type(record).__name__} can be changed")


def fill_stores(ws, player):
    who, place, now = player.character.id, player.location, ws.minutes
    pack = Item(uid=who + "-torch", base="goods", good="torch", name="torch", quantity=3)
    worn = Item(uid=who + "-blade", base="longsword", name="etched sword", title="Frostwake", material="iron")
    key = KeyItem(id=who + "-key", name="Torchbearer Seal")
    player.character.inventory = [pack]
    player.character.equipment = {"main_hand": worn}
    player.character.key_items = [key]

    ground = Item(uid=who + "-copper", base="raw_material", material="copper", name="raw copper", quantity=4)
    state = ws.store.load_place(place)
    inventory.leave_on_ground(state, ground, now)
    expired = ground.model_copy(update={"uid": who + "-expired"})
    inventory.leave_on_ground(state, expired, now - inventory.RULES["ground_days"] * 1440)
    ws.store.save_place(state)
    hand = objects.make(ws.store, place, "pewter cup", minute=now)
    assert not objects.take(ws.store, hand, who, now)
    loose = objects.make(ws.store, place, "paper fan", what="unicorn", minute=now)
    hidden = objects.make(ws.store, place, "blue ribbon", minute=now)
    objects.change(ws.store, hidden, "hidden", now, "tucked away")
    faded = objects.make(ws.store, place, "leather pouch", minute=now)
    faded.data["touched"] = now - int(objects.O["fade_days"]) * 1440
    ws.store.save_entity(faded)
    assert any(row["item"]["uid"] == expired.uid for row in ws.store.load_place(place).ground)
    assert ws.store.load_entity(faded.ref) is not None
    return {"hand": hand, "pack": pack, "worn": worn, "key": key, "ground": ground, "lying": loose}


def check_stores(ws, who, place, fixture):
    order = ("ground", "key", "lying", "pack", "hand", "worn")
    refs = holding.reach(ws, who, order)
    assert [ref.store for ref in refs] == list(order), [(r.store, r.id) for r in refs]
    for ref in refs:
        record = fixture[ref.store]
        local = ref.store in ("ground", "lying")
        assert (ref.owner, ref.place) == (("", place) if local else (who, "")), ref
        assert ref.thing == record and ref.name == record.name, ref
        if isinstance(record, Item):
            identity = record.uid, record.quantity
        elif isinstance(record, KeyItem):
            identity = record.id, 1
        else:
            identity = record.ref, 1
        assert (ref.id, ref.n) == identity, ref
        assert ref.slot == ("main_hand" if ref.store == "worn" else "")
    by_store = {ref.store: ref for ref in refs}
    sheet = ws.player_of(who).character
    assert by_store["pack"].thing is sheet.inventory[0]
    assert by_store["worn"].thing is sheet.equipment["main_hand"]
    assert by_store["key"].thing is sheet.key_items[0]
    assert [ref.store for ref in holding.reach(ws, who, holding.STORES)] == ["hand", "pack", "worn", "key", "ground", "lying"]
    assert holding.reach(ws, who, ["hand"]) == [by_store["hand"]]
    assert holding.reach(ws, who, []) == []
    expect(refs, "torch", by_store["pack"])
    expect(refs, "torchbearer seal", by_store["key"])
    expect(refs, "Frostwake", by_store["worn"])
    expect(refs, "longsword", by_store["worn"])
    expect(refs, "iron", by_store["worn"])
    expect(refs, "unicorn", None)
    return by_store


def scope_and_purity():
    simlib.install(simlib.Stub("warrior", 7))
    game = simlib.campaign("holding_c267", seed=7, location="parth", minutes=50 * 1440)
    try:
        ws = game.scene
        first = ws.player_of(ws.acting)
        second = simlib.stood_beside(ws, "another", location="redstone")
        with ws.operation("test", "prepare the two inventories and places"):
            theirs = fill_stores(ws, second)
            mine = fill_stores(ws, first)
            ws.store.save_player(first)
        saved = statehash.digest(ws.store)
        sheets = first.model_dump(), second.model_dump()
        other_refs = check_stores(ws, "another", second.location, theirs)
        my_refs = check_stores(ws, ws.acting, first.location, mine)
        assert not holding.same_lot(my_refs["pack"], other_refs["pack"])
        expect([my_refs["pack"], other_refs["pack"]], "torch", my_refs["pack"], (other_refs["pack"],))
        assert statehash.digest(ws.store) == saved and (first.model_dump(), second.model_dump()) == sheets
        for who, stores in ((ws.acting, ["pack", "box"]), ("missing-character", ["pack"]), ("missing-character", [])):
            try:
                holding.reach(ws, who, stores)
            except ValueError:
                continue
            raise AssertionError(f"reach accepted {who!r}, {stores!r}")
        del ws.player_of
        reopened = game.reopen(opening=False)
        assert check_stores(reopened, reopened.acting, first.location, mine) == my_refs
    finally:
        game.close()


if __name__ == "__main__":
    catalog_names()
    names_and_ranks()
    lot_identity()
    scope_and_purity()
    print("ok   item ranking, lot identity, six-store reads, actor isolation and reopen")
