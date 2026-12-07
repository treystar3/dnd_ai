"""(c170) Normal world input reaches its named local even with a companion in the same sentence."""
import sys
import json
from unittest.mock import patch

sys.path.insert(0, ".")
import config
import simlib
from core.models import Item
from engine import inventory

stub = simlib.Stub("warrior", 29)
simlib.install(stub)
page = simlib.quiet_console()
game = simlib.campaign("compound_turn_c170_test", seed=8, minutes=600, location="tilted_plough")
try:
    scene = game.scene
    scene.enter("tilted_plough")
    player = scene.player_of(scene.acting)
    player.mentor["never"] = True
    player.party = [dict(id="nella", name="Nella Reed", role="fighter", level=3, permanent=True,
                         temper=["dry"], blurb="a carter", active=True)]
    player.party_mode = "with"
    keeper = next(n for n in scene.present if n.role == "innkeeper")
    text = "Nella can carry the candle. Innkeeper, take my pewter brooch."
    source = "Innkeeper, take my pewter brooch."
    stub.a_CompoundPlan = lambda *_: {"parts": [
        dict(source="Nella can carry the candle.", mode="permission"),
        dict(source=source, mode="act", kind="give", to=[keeper.id], item="pewter brooch", count=1)]}
    stub.a_CustodyReading = lambda *_: dict(matches=True, prior_hearing_claims=[])
    stub.a_ResultCondition = lambda request, *_: dict(relation="occurred", source_words=json.loads(request)["guard"])
    stub.gift_addressee = "Innkeeper"
    stub.a_ScopedGiftInstruction = lambda req, kw: {**stub.a_GiftInstruction(req, kw), "count": 1}
    config.COMPOUND_ROUTING = True
    for setting in (False, True):
        inventory.RULES["bind_typed_trades"] = setting
        badge = Item(uid=f"brooch-{setting}", base="ring", name="pewter brooch", description="A curled oak leaf.")
        player = scene.player_of(scene.acting)
        player.character.inventory = [badge]
        game.store.save_player(player)
        with patch.object(stub, "a_CompoundPlan", wraps=stub.a_CompoundPlan) as read:
            scene.play(text)
        assert read.call_count == 1, (read.call_count, page)
        assert not any(i.uid == badge.uid for i in game.store.load_player().character.inventory), page
        saved = game.store.load_npc(keeper.id)
        assert any(i.uid == badge.uid for i in saved.possessions), (saved.possessions, page)
        scene = game.reopen()

    prefix = "Innkeeper, take my glass pin."
    rest = "I give my bone clasp to one of them."
    first = Item(uid="glass-pin-c170", base="ring", name="glass pin", description="A green glass leaf.")
    second = Item(uid="bone-clasp-c170", base="ring", name="bone clasp", description="A carved star.")
    player = scene.player_of(scene.acting)
    player.character.inventory = [first, second]
    game.store.save_player(player)
    stub.a_CompoundPlan = lambda *_: dict(parts=[
        dict(source=prefix, mode="act", kind="give", to=[keeper.id], item=first.name),
        dict(source=rest, mode="act", kind="give", to=[], item=second.name)])
    scene.play(prefix + " " + rest)
    waiting = scene.pending_clarify
    assert waiting and waiting["compound"]["actor"] == scene.acting, (waiting, scene.last_failure)
    pending = waiting["compound"]
    assert len(pending["outstanding"]) == 1 and pending["outstanding"][0]["part"]["source"] == rest
    assert list(pending["receipts"]) == ["1"]
    assert game.store.load_question("another-character") is None
    foreign_question = dict(kind="clarify", data={"compound_restate": "another-character"}, question="Which person?")
    game.store.save_question(foreign_question, "another-character")
    assert game.store.load_question("another-character") == foreign_question
    game.store.clear_question("another-character")
    assert game.store.load_question(scene.acting)["data"]["compound"] == pending
    assert [i.uid for i in game.store.load_player().character.inventory] == [second.uid]
    scene = game.reopen()
    with patch.object(stub, "a_CompoundPlan", side_effect=AssertionError("a named answer replayed the original input")):
        scene.play("Innkeeper")
    assert scene.pending_clarify is None
    owned = [i.uid for i in game.store.load_npc(keeper.id).possessions]
    assert owned.count(first.uid) == owned.count(second.uid) == 1, (owned, scene.last_failure)
    assert not game.store.load_player().character.inventory

    request = "Innkeeper, may I have my glass pin back?"
    condition = "If she returns it"
    use = "I use my glass pin."
    look = "I look around the room."
    stub.a_ReturnRequest = lambda *_: dict(meaning="ask_now", holder=keeper.id, address_words="Innkeeper",
                                            lot=first.uid, count=1)
    stub.a_HolderChoice = lambda *_: dict(choice="keep")
    stub.a_CompoundPlan = lambda *_: dict(parts=[
        dict(source=request, mode="return", to=[keeper.id], item=first.name, speech=request),
        dict(source=condition + ", " + use, mode="act", kind="use", item=first.name, item_from="prior_return",
             after=1, requires="transfer", guard=condition, deed=use),
        dict(source=look, mode="act", kind="look")])
    scene.play(" ".join((request, condition + ", " + use, look)))
    ops = [o for o in game.store.load_operations()["ops"] if o.get("text", "").startswith(request) and o.get("source_occurrence")]
    assert [o["source_occurrence"] for o in ops] == [1, 2, 3], (ops, scene.last_failure)
    assert any(row["kind"] == "refused" for row in ops[0]["rows"])
    assert any(row["kind"] == "not_done" for row in ops[1]["rows"])
    assert not game.store.load_player().character.inventory
    print("PASS both market settings, outstanding recipient after reload, refused dependency and independent look")

    offer = "Either of you can have my pewter medal if you want it."
    medal = Item(uid="medal-c170", name="pewter medal", base="ring")
    for setting in (True, False):
        inventory.RULES["bind_typed_trades"] = setting
        player = scene.player_of(scene.acting)
        player.character.inventory = [medal]
        game.store.save_player(player)
        stub.reply_extra = dict(speech="I'd wear it on my apron.")
        stub.a_CompoundPlan = lambda *_: dict(parts=[dict(source=offer, mode="offer", to=[keeper.id, "hire:nella"],
                                                          item=medal.name, speech=offer)])
        scene.play(offer)
        assert game.store.load_npc(keeper.id).said[-1] == stub.reply_extra["speech"], scene.last_failure
        assert [i.uid for i in game.store.load_player().character.inventory] == [medal.uid]
    print("PASS social offer receives a voiced answer and preserves the player's goods")

    from scenes import trade_narration
    from engine import money
    for written, expected in (("fourteen copper", 14), ("fifteen copper", 15), ("17 copper", 17),
                              ("twenty-seven copper", 27), ("a silver and fifteen copper", money.to_smallest(silver=1, copper=15))):
        assert trade_narration.quoted_amount(written) == expected
    clauses = [f"I look at lintel {n}." for n in range(1, 17)]
    stub.a_CompoundPlan = lambda *_: dict(parts=[dict(source=c, mode="act", kind="look") for c in clauses])
    line = " ".join(clauses)
    page.clear()
    scene.play(line)
    ops = [o for o in game.store.load_operations()["ops"] if o.get("text") == line and o.get("source_occurrence")]
    assert [o["source_occurrence"] for o in ops] == list(range(1, 16)), (ops, scene.last_failure)
    print("PASS compound turn commits the first fifteen occurrences")
finally:
    game.close()
