"""A displayed shelf-price answer can identify a later reference without creating an offer."""
import sys
from contextlib import closing
from unittest.mock import patch

sys.path.insert(0, ".")
import simlib
from engine import inventory, obligations, regard
from llm import outcome_reader
from scenes import inference_frame
from scenes.world import Interrupt
from tools import outcome_adapter
from ui.gui.handoff import AcceptedInput


class Stub(simlib.Stub):
    def a_AuditVerdict(self, prompt, options):
        return {"matches": True}

    def a_OutcomeReading(self, prompt, options):
        return dict(sequence=["quote"], covers_every_fact=True, invented_or_reversed=False, gesture_safe=True)


def view(ws):
    public, refs = outcome_reader.menu(inference_frame.build(ws))
    return public.get("conversation", {}).get("last_price_answer"), public, refs


def only_public(scene):
    """(f963) What the model is sent holds the public fields alone, each a plain value of its own kind."""
    def fits(row, **kinds):
        assert set(row) <= set(kinds) and all(type(v) in kinds[k] for k, v in row.items()), row

    text, number, options = (str,), (int,), scene["options"]
    fits(scene, here=text, balance_copper=number, options=(dict,), conversation=(dict,), your_open_question=text,
         your_confirmed_offers=(list,))
    for ref, row in options.items():
        assert ref[0] in "pgrfoeh" and ref[1:].isdigit(), ref
        if ref[0] in "prf":
            fits(row, name=text, role=text, type=text)
        elif ref[0] == "g":
            fits(row, name=text, seller=text, unit_copper=number, available=(int, type(None)), purpose=text)
            assert row["seller"] in options and row["seller"][0] == "p", row
        else:
            fits(row, name=text, custody=text, count=number, slot=text)
    talk = scene["conversation"]
    fits(talk, with_person=text, lines=(list,), last_price_answer=(dict,))
    assert talk["with_person"] in options and talk["with_person"][0] == "p", talk
    fits(talk["last_price_answer"], asked=text, shown=text, goods=text, count=number, total_copper=number)
    for line in talk["lines"]:
        assert len(line) == 2 and line[0] in ("buyer", "speaker") and type(line[1]) is str, line
    for offer in scene.get("your_confirmed_offers", []):
        fits(offer, goods=text, count=number, total_copper=number)
        assert offer["goods"] in options and offer["goods"][0] == "g", offer


stub = Stub("warrior", 88)
simlib.install(stub)
shown = simlib.quiet_console()
inventory.RULES["verify_purchase_authority"] = True
with closing(simlib.campaign("displayed_price_c195", location="trading_square", minutes=120, seed=88)) as game:
    ws = game.scene
    ws.enter("trading_square")
    actor = ws.acting
    seller = next(n for n in ws.present if n.role == "chandler")
    regard.meet(seller, actor, ws.minutes)
    ws.store.save_npc(seller)
    ws.partner = seller
    answer, _, refs = view(ws)
    assert not answer
    seller_ref = next(key for key, r in refs.items() if r["id"] == seller.id)
    goods_ref = next(key for key, r in refs.items() if r["id"] == "bandage" and r["seller"] == seller.id)
    words = "How much for two bandages?"
    deed = dict(words=words, effect="price", timing="now", who="self", target=goods_ref, listener=seller_ref,
                amount=2, condition="", price_words="")
    accepted = AcceptedInput(words, "first", words)
    assert ws.store.input_outcomes.reserve(actor, "first", words) == "accepted"
    with patch.object(outcome_reader, "generate", return_value=outcome_reader.OutcomeReading(deeds=[deed])), \
         outcome_adapter.installed(ws, words, [], "outcomes", posted_checkout=True):
        ws.play(accepted)
    receipt = ws.store.input_outcomes.get(actor, "first")
    op, = [x for x in receipt["operations"] if (x.get("purchase_authority") or {}).get("answered")]
    assert op["stood"] and op["purchase_authority"]["answered"] == {"quantity": 2, "total_copper": 40}
    after, public, _ = view(ws)
    assert after and after["goods"] == goods_ref and after["count"] == 2 and after["total_copper"] == 40, after
    assert after["asked"] == words and "40 copper" in after["shown"] and "bandages" in after["shown"]
    only_public(public)
    listing = public["options"][goods_ref]
    assert listing["seller"] == public["conversation"]["with_person"] == seller_ref, public
    assert after["count"] * listing["unit_copper"] == after["total_copper"], (after, listing)
    assert listing["available"] is None or after["count"] <= listing["available"], (after, listing)
    assert "your_confirmed_offers" not in public and not obligations.open_ones(ws.store, "shop_quote", who=actor)
    other = next(n for n in ws.present if n.role == "baker")
    ws.partner = other
    assert not view(ws)[0]
    ws.partner = seller
    quote_ware = ws.quote_ware
    def reprice(npc, goods, *args, **kw):
        quote = quote_ware(npc, goods, *args, **kw)
        return quote.model_copy(update={"price": 80}) if goods.id == "bandage" else quote
    with patch.object(ws, "quote_ware", side_effect=reprice):
        assert not view(ws)[0]

    rendered = game.store.load_operations()["recent_inputs"][actor][-1]["page"]
    owner, = [entry[0] for entry in rendered if entry[-1] == after["shown"]]
    for pending in (owner, op["id"]):
        with patch.object(ws.store, "unshown", return_value={pending: {}}):
            assert not view(ws)[0]
    note = "two bandages: 40 copper"
    altered = game.store.load_operations()
    page = altered["recent_inputs"][actor][-1]["page"]
    page.remove([op["id"], "listed_price", note])
    for wrong_note in ([owner, "listed_price", note], [op["id"], "listed_price", "a bandage: 20 copper"]):
        page.append(wrong_note)
        with patch.object(ws.store, "load_operations", return_value=altered):
            assert not view(ws)[0]
        page.pop()
    assert not any(line["kind"] == "listed_price" for turn in ws.store.recent_inputs(actor, None) for line in turn["shown"])
    guest = simlib.copy_for_guest(game.store.load_player(actor), "visiting_character")
    game.store.save_player(guest, guest.character.id)
    guest_scene = game.session.scene(game.catalog, guest)
    guest_scene.enter("trading_square")
    guest_scene.partner = seller
    assert not view(guest_scene)[0]
    ws = game.reopen(opening=False)
    ws.enter("trading_square")
    ws.partner = next(n for n in ws.present if n.id == seller.id)
    assert view(ws)[0] == after
    ws.enter("watch_tower")
    assert not view(ws)[0]
    ws.enter("trading_square")
    ws.partner = next(n for n in ws.present if n.id == seller.id)
    with patch.object(stub, "plan", [{"kind": "look"}]):
        ws.play("I look around the square.")
    ws.partner = next(n for n in ws.present if n.id == seller.id)
    assert not view(ws)[0] and not obligations.open_ones(ws.store, "shop_quote", who=actor)

    paraphrase = "For two bandages, the chandler asks 40 copper. No coin or goods change hands. You have yet to accept."
    variants = [(dict(text=paraphrase), paraphrase), (dict(text="unrelated", gesture=dict(verb="blinks", continuation="")),
                "The chandler blinks. " + after["shown"])]
    failures = []
    for i, (draft, published) in enumerate(variants):
        request_id = "writer-" + str(i)
        shown.clear()
        with patch.object(stub, "a_TradePassage", return_value=draft), \
             patch.object(outcome_reader, "generate", return_value=outcome_reader.OutcomeReading(deeds=[deed])), \
             outcome_adapter.installed(ws, words, [], "outcomes"):
            assert ws.store.input_outcomes.reserve(actor, request_id, words) == "accepted"
            ws.play(AcceptedInput(words, request_id, words))
        assert ("note", note) in shown and ("narrate", published) in shown, shown
        answer, _, _ = view(ws)
        if answer != dict(after, shown=note):
            failures.append((published, answer))
    assert not failures, failures

    interrupted = AcceptedInput(words, "interrupted", words)
    assert ws.store.input_outcomes.reserve(actor, interrupted.request_id, words) == "accepted"
    game.crash_after_commit("action:talk")
    with patch.object(outcome_reader, "generate", return_value=outcome_reader.OutcomeReading(deeds=[deed])), \
         outcome_adapter.installed(ws, words, [], "outcomes"):
        try:
            ws.play(interrupted)
        except Interrupt:
            pass
        else:
            raise AssertionError("the simulation did not interrupt the committed answer")
    ws = game.reopen(opening=False)
    ws.enter("trading_square")
    ws.partner = next(n for n in ws.present if n.id == seller.id)
    assert not view(ws)[0]
    shown.clear()
    assert ws.recover_unshown() and ("note", note) in shown
    assert view(ws)[0] == after
    receipt = ws.store.input_outcomes.get(actor, interrupted.request_id)
    assert ws.store.input_outcomes.reserve(actor, interrupted.request_id, words) == "duplicate"
    ws.play(interrupted)
    assert ws.store.input_outcomes.get(actor, interrupted.request_id) == receipt and view(ws)[0] == after
print("PASS the prior displayed nonbinding price is scoped, published, fresh and independent of spend authority")

