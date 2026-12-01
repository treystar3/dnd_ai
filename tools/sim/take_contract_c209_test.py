"""(c209) A chosen loose object becomes the same actor-owned object through the native pickup rule."""
from contextlib import closing
from types import SimpleNamespace
from unittest.mock import patch

from contract_physical_c209_test import config, perform, simlib
from engine import features, inventory, objects
from llm import action_occurrences as source
from scenes import contract_physical as rules


def read(ws, item_ref, prefix="I take", *, spans=None):
    view = rules.public_subjects(ws, ws.acting)
    handle = next(k for k, v in view.items() if v["id"] == item_ref)
    name = view[handle]["label"]
    raw = f"{prefix} {name}."
    rows = []
    end = 0
    for role, text in (spans or [("actor", "I"), ("method", prefix[2:])]) + [("item", name)]:
        start = raw.index(text, end)
        end = start + len(text)
        rows.append(dict(start=start, end=end, role=role, text=text, value=handle if role == "item" else ""))
    reading = source.Occurrence(method="Take", activity="", scope="now", audience="ordinary", grouping="ordered", parts=rows)
    meaning = SimpleNamespace(occurrences=[reading], unresolved=[], legacy=[], effects=[])
    plan, = source.plans_for(raw, ws.acting, [meaning], {}, "", view, {})
    return plan[0]


def main():
    with patch.object(config, "ACTION_CONTRACT_PILOT", True), simlib.install(simlib.Stub("warrior", 112)), closing(
            simlib.campaign("take_contract_c209", seed=112, location="tilted_plough")) as game:
        simlib.quiet_console()
        ws = game.scene
        ws.enter("tilted_plough")
        door = next(e for e in features.here(game.store, ws.place.id) if features.operable(e))
        with ws.operation("test", "ordinary objects"):
            one = objects.make(game.store, ws.place.id, "a wooden spool", minute=ws.minutes)
            two = objects.make(game.store, ws.place.id, one.name, minute=ws.minutes)
            stock = objects.make(game.store, ws.place.id, "a sack of salt", minute=ws.minutes)
            sign = objects.make(game.store, ws.place.id, "a paper marker", minute=ws.minutes)
            sign.data["placement"] = {"anchor": one.ref}
            game.store.save_entity(sign)
        assert inventory.is_good(stock.name) in inventory.GOODS
        assert not rules.prepare(ws, ws.acting, "Take", item=stock.ref)
        assert read(ws, one.ref, "I inspect")["problem"]
        assert read(ws, one.ref, "I decline to take")["problem"]
        assert not read(ws, one.ref, "I pick up")["problem"]
        goal = read(ws, one.ref)
        assert not goal["problem"]
        terms, = rules.compile(ws, ws.acting, goal)
        assert terms["item"] == one.ref and "floor" in terms["label"]
        assert perform(ws, rules.prepare(ws, ws.acting, "Inspect", item=one.ref))["facts"]
        before = game.store.load_entity(one.ref)
        perform(ws, terms, abort=True)
        assert game.store.load_entity(one.ref) == before and game.store.load_entity(sign.ref).data["placement"]
        elsewhere = rules.prepare(ws, ws.acting, "Place", item=one.ref, site=door.ref, relation="fixed")
        assert perform(ws, elsewhere)["status"] == "committed"
        assert perform(ws, terms)["status"] == "stale"
        fresh, = rules.compile(ws, ws.acting, goal)
        assert fresh != terms and fresh["source"]["site"] == door.ref
        with ws.operation("test", "fresh sign"):
            sign = game.store.load_entity(sign.ref)
            sign.data["placement"] = {"anchor": one.ref}
            game.store.save_entity(sign)
        before_sheet = game.store.load_player(ws.acting).character
        result = perform(ws, fresh)
        assert result["status"] == "committed" and len(result["facts"]) == 1, result
        fact, = result["facts"]
        assert (fact["kind"], fact["item"], fact["actor"], fact["relation"]) == ("Taken", one.ref, ws.acting, "hand")
        actual = game.store.load_entity(one.ref)
        assert (actual.state, actual.owner, actual.data["incarnation"]) == ("carried", ws.acting, one.data["incarnation"])
        assert "placement" not in game.store.load_entity(sign.ref).data and game.store.load_entity(two.ref).state == "here"
        assert perform(ws, fresh)["status"] == "stale" and not rules.prepare(ws, ws.acting, "Take", item=one.ref)
        after_sheet = game.store.load_player(ws.acting).character
        assert (before_sheet.coins, before_sheet.inventory) == (after_sheet.coins, after_sheet.inventory)
        game.reopen(False)
        assert game.store.load_entity(one.ref).owner == ws.acting


if __name__ == "__main__":
    main()
    print("c209 pickup: source authority, native identity, custody, exact source, signs, stale retry and rollback passed")
