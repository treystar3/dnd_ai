"""(c169) An ordinary terminal gift must settle into the named recipient's saved possessions."""
import io
import json
import sys
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import simlib
from engine import inventory, regard
from tools import transfer_shadow
from ui import console


class Reader(simlib.Stub):
    def a_TransferAudience(self, request, kwargs):
        return {"recipient": json.loads(request)["conversation_partner"]}

    def a_GiftInstruction(self, request, kwargs):
        self.gift_inputs.append(request)
        return {"decision": self.gift_decision, "recipient": json.loads(request)["current_interlocutor"], "addressed_as": ""}

    def a_AuditVerdict(self, request, kwargs):
        return {"matches": True, "reason": "The step matches."}


def check(game, reader):
    scene = game.scene
    scene.enter("tilted_plough")
    player = scene.player_of(scene.acting)
    stock = inventory.make_good("torch", 3)
    stock.source = "wrapped with blue cord"
    player.character.inventory = [stock]
    game.store.save_player(player)
    keeper = next(n for n in scene.present if n.role == "innkeeper")
    regard.meet(keeper, scene.acting, scene.minutes)
    game.store.save_npc(keeper)
    scene.partner = keeper
    before = game.store.load_player().character
    previous = game.store.load_npc(keeper.id)

    def turn(line):
        reader.plan = [{"kind": "give", "target": keeper.id, "item": "torch", "count": 1}]
        return transfer_shadow.capture(scene, line, "gift", type(scene).play)

    def read():
        person = game.store.load_npc(keeper.id)
        return game.store.load_player().character.inventory, getattr(person, "possessions", [])

    _, packet, _ = turn("I give you my torch.")
    pack, holdings = read()
    assert len(holdings) == 1, ("gift never reached the saved recipient", holdings)
    received = holdings[0]
    assert received.uid != stock.uid and received.quantity == 1 and received.source == stock.source
    assert [(i.uid, i.quantity) for i in pack] == [(stock.uid, 2)]
    assert game.store.load_npc(keeper.id).possession_givers == {received.uid: scene.acting}
    assert getattr(game.store.load_npc(keeper.id), "known_givers", []) == [scene.acting]
    assert packet and "Gave torch" in packet["page"] and "transfer.custody" in packet["facts"], packet
    assert stock.source not in str(packet["facts"]) and received.uid not in str(packet["facts"])
    holder = game.store.load_npc(keeper.id)
    for change in ({"source": "another maker"}, {"quantity": 2}, {"uid": stock.uid}):
        forged = holder.model_copy(deep=True)
        forged.possessions[0] = received.model_copy(update=change)
        forged.possession_givers[forged.possessions[0].uid] = scene.acting
        assert not transfer_shadow.custody_matches(before, game.store.load_player().character,
                                                   previous, forged, 1, "torch", scene.acting)

    _, refusal, _ = turn("I will give you my torch if I can stay upstairs.")
    assert refusal and "transfer.refusal" in refusal["facts"] and read() == (pack, holdings)
    inventory.RULES["bind_typed_trades"] = False
    reader.gift_inputs = []
    reader.gift_decision = "withhold"
    for line in ("You may keep my torch once you've closed the shutters.",
                 'I tell you, "Yesterday she said I could have given you the torch."'):
        _, refused, _ = turn(line)
        assert read() == (pack, holdings), ("the default route acted on a misread give", line)
        assert refused and "transfer.refusal" in refused["facts"], (line, refused, reader.gift_inputs)
        assert json.loads(reader.gift_inputs[-1])["declaration"] == line
    reader.gift_decision = "give_now"
    commit = game.store.commit_operation
    injected = []

    def abort(op):
        value = commit(op)
        if op.kind == "action:give":
            injected.append(op.kind)
            raise RuntimeError("injected custody commit failure")
        return value

    with patch.object(game.store, "commit_operation", abort):
        _, evidence, _ = turn("I give you my torch.")
    assert injected and evidence is None and read() == (pack, holdings)
    _, landed, _ = turn("This torch is yours to keep. I put it in your hand.")
    assert landed and "transfer.custody" in landed["facts"] and read()[0][0].quantity == 1
    settled = read()
    game.reopen(opening=False)
    assert read() == settled
    assert game.store.load_npc(keeper.id).known_givers == [scene.acting]


reader = Reader("warrior", 8)
simlib.install(reader)
inventory.RULES["bind_typed_trades"] = True
game = simlib.campaign("gift_handover_c169_test", seed=8, minutes=120, location="tilted_plough")
try:
    with console.use(console.Stdout()), redirect_stdout(io.StringIO()):
        check(game, reader)
finally:
    game.close()
print("PASS ordinary gift, split identity, actor provenance, refusal, rollback and reopen")
