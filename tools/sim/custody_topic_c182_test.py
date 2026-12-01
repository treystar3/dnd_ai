"""(c182) An object in the speaker's pack cannot make a listener its former custodian."""
import sys
from contextlib import closing, redirect_stdout
from io import StringIO

sys.path.insert(0, ".")
import simlib
from engine import inventory, regard
from ui.gui.handoff import AcceptedInput


class Reader(simlib.Stub):
    def a_ReturnRequest(self, request, options):
        self.return_reads += 1
        return dict(meaning="ask_now", holder="", address_words="", lot="", count=1)


reader = Reader("warrior", 19)
reader.return_reads = 0
simlib.install(reader)
inventory.RULES["verify_purchase_authority"] = True
with closing(simlib.campaign("custody_topic_c182", seed=88, location="trading_square", minutes=120)) as game:
    ws = game.scene
    ws.opening()
    actor = ws.acting
    seller = next(n for n in ws.present if n.role == "chandler")
    regard.meet(seller, actor, ws.minutes)
    ws.store.save_npc(seller)
    ws.partner = seller
    shopper = ws.player_of(actor)
    rope = inventory.make_good("rope")
    shopper.character.inventory.append(rope)
    ws.store.save_player(shopper, actor)
    text = "Could you tell me how to care for my rope? I've got it right here."
    answer = "Hang it up to dry after rain."
    reader.reply_extra = {"speech": answer}
    reader.plan = [dict(kind="talk", target=seller.id, speech=text)]
    request = AcceptedInput(text, "care-of-my-property", text)
    assert game.store.input_outcomes.reserve(actor, request.request_id, text) == "accepted"
    page = StringIO()
    with redirect_stdout(page):
        ws.play(request)
    assert answer in page.getvalue(), page.getvalue()
    assert reader.return_reads == 0
    ws = game.reopen(opening=False)
    assert any(i.uid == rope.uid for i in game.store.load_player(actor).character.inventory)
    assert answer in game.store.load_npc(seller.id).said
    assert game.store.input_outcomes.reserve(actor, request.request_id, text) == "duplicate"
    ws.play(request)
    assert len([i for i in game.store.load_player(actor).character.inventory if i.uid == rope.uid]) == 1
print("PASS an owner's care question reaches the person they asked; custody survives reopening and duplicate input")
