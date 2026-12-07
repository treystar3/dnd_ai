"""A priced personal offer belongs to its actual seller and buyer, and becomes unusable when replaced."""
import json
import sys
from copy import deepcopy
from contextlib import closing
from unittest.mock import patch

sys.path.insert(0, ".")
import simlib
from engine import inventory, obligations, regard, typed_trade
from llm import invoice_reader
from scenes import typed_market
from tools import outcome_adapter
from ui.gui.handoff import AcceptedInput


def case(tag, words, *, price=6, count=2, alternate=False, expired=False, replaced=False, ambiguous=False, accepted=False, named=True):
    r=simlib.Stub("warrior",88)
    with simlib.install(r), closing(simlib.campaign("invoice_promise_"+tag,seed=88,location="riverhaven_chandlery",minutes=120)) as game:
        ws=game.scene
        ws.opening()
        actor=ws.acting
        seller=next(n for n in ws.present if n.role=="merchant")
        ws.partner=seller
        regard.meet(seller,actor,ws.minutes)
        game.store.save_npc(seller)
        q=typed_trade.Quote("other" if alternate else actor,ws.player_of(actor).location,seller.id,"ware","torch",count,price)
        entry=typed_market.offer(ws,q,"two torches",binding=True)
        if ambiguous:
            obligations.open_(ws.store, "shop_quote", seller.id, actor, "another matching promise", ws.minutes,
                              deepcopy(entry.data["terms"]))
        if expired:
            entry.data["terms"]["expires"]=ws.minutes
            ws.store.save_entity(entry)
        before=game.store.load_player(actor).character
        n=sum(i.quantity for i in before.inventory if i.good=="torch")
        calls=[]
        def nominate(task,system,prompt,schema,**kw):
            data=json.loads(prompt)
            if schema is invoice_reader.CounterPurpose:
                calls.append(data["terms"])
                return schema(purpose="take_goods")
            assert schema is invoice_reader.CheckoutObjection
            return schema(objection="none")
        native=ws.prepare_step
        def replace_at_dispatch(i,plan,source):
            if replaced:
                with ws.store.exempt(),ws.store.transaction():
                    typed_market.offer(ws,q,"replacement offer",binding=True)
            return native(i,plan,source)
        key=tag
        req=AcceptedInput(words,key,words)
        assert game.store.input_outcomes.reserve(actor,key,words)=="accepted"
        records=[]
        with patch.object(ws,"prepare_step",side_effect=replace_at_dispatch),patch.object(invoice_reader,"generate",side_effect=nominate),outcome_adapter.installed(ws,words,records,"invoices",posted_checkout=True):
            ws.play(req)
        ws=game.reopen(opening=False)
        cash=game.store.load_player(actor).character
        delta=before.coins-cash.coins
        assert delta==(count*price if accepted else 0), (tag,delta,records)
        assert sum(i.quantity for i in cash.inventory if i.good=="torch")==n+(count if accepted else 0)
        if named and not (expired or alternate):
            assert calls and calls[0]["total_copper"]==count*price, (tag,calls)
        if accepted:
            settled,=[op for op in game.store.input_outcomes.get(actor,key)["operations"] if op.get("kind")=="action:buy"]
            assert settled["stood"] and not obligations.open_ones(ws.store,"shop_quote",who=actor)
        assert game.store.input_outcomes.reserve(actor,key,words)=="duplicate"
        ws.play(req)
        assert game.store.load_player(actor).character.coins==cash.coins


inventory.RULES["verify_purchase_authority"]=True
simlib.quiet_console()
accept="I agree to your standing quote of twelve copper for two torches."
tests=[
    ("accept",accept,dict(accepted=True)),
    ("different",accept.replace("twelve","eleven"),dict(named=False)),
    ("changed_quantity",accept.replace("two torches","a torch"),dict(named=False)),
    ("expired",accept,dict(expired=True)),
    ("other_buyer",accept,dict(alternate=True)),
    ("replaced",accept,dict(replaced=True)),
    ("ambiguous",accept,dict(ambiguous=True,named=False)),
    ("conditional",accept.rstrip(".")+" if my cousin approves.",dict(named=False)),
    ("job",accept.replace("two torches","polishing two torches"),dict(named=False)),
    ("another_actor",accept.replace("I agree to","My sister accepts"),dict(named=False)),
]
errors=[]
for tag,words,kw in tests:
    try:case(tag,words,**kw)
    except AssertionError as error:errors.append((tag,str(error)[:180]))
    else:print("PASS",tag,file=sys.__stdout__)
assert not errors,errors

