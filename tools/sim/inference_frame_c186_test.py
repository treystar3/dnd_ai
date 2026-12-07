"""A read-only inference frame contains only the present actor's public scene and confirmed terms."""
import json
import sys
from contextlib import closing
from dataclasses import replace
from unittest.mock import patch

sys.path.insert(0, ".")
import simlib
from engine import features, inventory, regard, typed_trade
from llm import outcome_reader
from scenes import inference_frame, typed_market


simlib.install(simlib.Stub("warrior", 88))
simlib.quiet_console()
with closing(simlib.campaign("inference_frame_c186", seed=88, location="trading_square", minutes=120)) as game:
    ws = game.scene
    ws.enter("trading_square")
    actor = ws.acting
    who = ws.player_of(actor)
    who.character.coins = 550
    who.character.inventory.append(inventory.make_good("flour"))
    game.store.save_player(who, actor)
    baker = next(n for n in ws.present if n.role == "baker")
    seller = baker.id
    regard.meet(baker, actor, ws.minutes)
    game.store.save_npc(baker)
    ws.partner = baker
    twin = baker.model_copy(deep=True, update={"id": "other_baker", "name": "A Hidden Name"})
    ws.present.append(twin)
    game.store.save_npc(twin)
    assert inference_frame.build(ws)["conversation"] == {"speaker": seller, "lines": []}
    known = features.register(ws, who.location, "the weighing table", "ledge", "A balance rests here.", "known", "authored")
    hidden = features.register(ws, who.location, "the hidden tile", "ledge", "Below the counter.", "unseen", "authored")
    private = features.register(ws, who.location, "the keeper's private account", "ledge", "A ledger.", "known", "authored",
                                extra={"private_account": "HIDDEN CONTENT"})
    away = features.register(ws, "watch_tower", "the distant ring", "ledge", "A ring.", "known", "authored")
    shelf = next(r for r in typed_market.catalog(ws, actor, refresh=False)[0] if r.seller == seller and r.key == "flour")
    terms = typed_trade.Quote(actor, who.location, seller, shelf.kind, shelf.key, 2, shelf.unit_price)
    inventory.RULES["verify_purchase_authority"] = True
    own = typed_market.offer(ws, terms, "two sacks of flour", binding=True)
    foreign = typed_market.offer(ws, replace(terms, actor="visitor"), "two sacks of flour", binding=True)
    inventory.RULES["verify_purchase_authority"] = False
    ws.convo = [("Stranger", "May I see some flour?"), (baker.name, "The sack is tied with string.")]
    ws._conversation_origin = (actor, who.location, seller)
    game.store.save_question({"kind": "clarify", "question": "Visitor secret", "data": {}}, "visitor")
    baseline = game.store._db.total_changes
    with patch.object(ws, "ensure_stock", side_effect=AssertionError("A frame cannot renew stock")):
        frame = inference_frame.build(ws)
        assert frame == inference_frame.build(ws)
    assert game.store._db.total_changes == baseline
    assert frame["place"] == dict(id=who.location, name=ws.place.name) and frame["actor"] == actor
    assert frame["balance_copper"] == 550 and any(i["name"] and i["count"] == 1 for i in frame["pack"])
    people = {p["id"]: p for p in frame["people"]}
    assert people[seller]["name"] == baker.label(actor) and people[twin.id]["name"] == twin.label(actor)
    assert people[seller]["role"] == "baker" and "A Hidden Name" not in json.dumps(frame)
    goods = [(c["seller"], g) for c in frame["counters"] for g in c["stock"] if g["id"] == "flour"]
    assert {(s, g["unit_copper"]) for s, g in goods} == {(seller, 8), (twin.id, 8)}
    assert all("available" in g for _, g in goods)
    assert set(p["id"] for p in frame["exits"]) == set(ws.world.neighbors(who.location))
    assert {p["id"] for p in frame["features"]}.isdisjoint({hidden.ref, private.ref, away.ref})
    assert {"id": known.ref, "name": known.name} in frame["features"]
    assert frame["conversation"]["speaker"] == seller and ws.convo[-1][1] in str(frame["conversation"])
    assert [o["id"] for o in frame["offers"]] == [own.ref]
    assert frame["offers"][0]["total_copper"] == 16 and foreign.ref not in str(frame) and frame["question"] is None
    view, refs = outcome_reader.menu(frame)
    public = json.dumps(view)
    assert all(private_id not in public for private_id in (seller, twin.id, known.ref, own.ref, foreign.ref))
    assert view["your_confirmed_offers"][0]["total_copper"] == 16
    assert sorted(v["seller"] for v in refs.values() if v["kind"] == "goods" and v["id"] == "flour") == sorted([seller, twin.id])
    ws._conversation_origin = ("visitor", who.location, seller)
    assert not inference_frame.build(ws)["conversation"]
    game.store.save_question({"kind": "clarify", "question": "Your question?", "data": {"private": "HIDDEN CONTENT"}}, actor)
    assert inference_frame.build(ws)["question"] == {"kind": "clarify", "text": "Your question?"}
    event = {"kind": "closed", "until": ws.minutes + 60, "place": "irrelevant", "text": ""}
    with patch.object(ws, "shut_roads", return_value={"a_road": event}), patch.object(ws, "shut_stretch", side_effect=lambda a,b,s: "a_road" if b == "watch_tower" else ""):
        assert "watch_tower" not in {r["id"] for r in inference_frame.build(ws)["exits"]}
    assert "HIDDEN CONTENT" not in json.dumps(inference_frame.build(ws))
print("PASS actor-local names, two identical listings, prices, real exits, public features, private questions and immutable reads")
