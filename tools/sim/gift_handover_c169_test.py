"""(c169) An ordinary terminal gift must settle into the named recipient's saved possessions."""
import io
import json
import sys
from contextlib import contextmanager, redirect_stdout
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import simlib
from engine import actor, inventory, regard
from ui import console


class Reader(simlib.Stub):
    def a_TransferAudience(self, request, kwargs):
        return {"recipient": json.loads(request)["conversation_partner"]}

    def a_GiftInstruction(self, request, kwargs):
        self.gift_inputs.append(request)
        return {"decision": self.gift_decision, "recipient": json.loads(request)["current_interlocutor"], "addressed_as": ""}

    def a_AuditVerdict(self, request, kwargs):
        return {"matches": True, "reason": "The step matches."}


TOLD = {"speech", "narration"}                                     # a refused gift is told as neither


def give_turn(game, line):
    """One played line: the page it printed, the rows its give operations saved, and the kinds of text on the page."""
    channel, revision, screen, layers, kinds = console.channel(), game.store.revision(), io.StringIO(), [], set()
    emit, kind = channel.emit, channel.get("kind")

    @contextmanager
    def layer(name):
        layers.append(name)
        try:
            with kind(name):
                yield
        finally:
            layers.pop()

    def print_seen(args, *rest):
        assert actor.who() == game.scene.acting, args               # (f963) every line is printed for the character who acts
        if any(str(a).strip() for a in args):
            kinds.add(layers[-1] if layers else "")
        emit(args, *rest)

    with patch.object(channel, "emit", print_seen), redirect_stdout(screen):
        channel.set("kind", layer)
        try:
            game.scene.play(line)
        finally:
            channel.set("kind", kind)
    ops = [op for op in game.store.load_operations()["ops"] if op["revision"] > revision]
    if not ops:
        return screen.getvalue(), [], kinds
    # (f963) the line is saved as one give of the character who acts, in their own words, and nothing of another's beside it
    who, scene = game.scene.acting, game.scene
    deed, = [op for op in ops if op["kind"].startswith(("action:", "act:", "command:"))]
    assert (deed["kind"], deed["actor"], deed["text"]) == ("action:give", who, line) and not scene.line_failed, deed
    assert ops[0]["revision"] == revision + 1 and all(op["actor"] in ("", None, who) for op in ops), ops
    return screen.getvalue(), deed["rows"], kinds


def refused_by(rows, who):
    count = sum(row["kind"] == "refused" and row.get("of") == who for row in rows)
    assert count < 2, rows                                              # one refusal, said once
    return count == 1


def gifts(game):
    """Every gift the world remembers: to whom, by whom, what, how many, and the coins in it."""
    return [(d["npc"], d["by"], d["item"], d["count"], d.get("coin") or 0)
            for d in game.store.load_world_state().get("deeds", ()) if d["kind"] == "gift"]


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
    coins = game.store.load_player().character.coins
    torch = (keeper.id, scene.acting, "torch", 1, 0)

    def turn(line):
        reader.plan = [{"kind": "give", "target": keeper.id, "item": "torch", "count": 1}]
        return give_turn(game, line)

    def refused(rows):
        return refused_by(rows, scene.acting)

    def read():
        person = game.store.load_npc(keeper.id)
        assert game.store.load_player().character.coins == coins      # a gift is not a sale
        return game.store.load_player().character.inventory, getattr(person, "possessions", [])

    page, rows, _ = turn("I give you my torch.")
    pack, holdings = read()
    assert len(holdings) == 1, ("gift never reached the saved recipient", holdings)
    received = holdings[0]
    assert received.uid != stock.uid and pack == [stock.model_copy(update={"quantity": 2})]
    assert received == stock.model_copy(update={"uid": received.uid, "quantity": 1})      # (f963) the same thing in every field
    assert game.store.load_npc(keeper.id).possession_givers == {received.uid: scene.acting}
    assert getattr(game.store.load_npc(keeper.id), "known_givers", []) == [scene.acting]
    assert "Gave torch" in page and received.uid not in page and not refused(rows), (page, rows)
    assert gifts(game) == [torch]

    _, rows, kinds = turn("I will give you my torch if I can stay upstairs.")
    assert refused(rows) and not kinds & TOLD and read() == (pack, holdings) and gifts(game) == [torch]
    inventory.RULES["bind_typed_trades"] = False
    reader.gift_inputs = []
    reader.gift_decision = "withhold"
    for line in ("You may keep my torch once you've closed the shutters.",
                 'I tell you, "Yesterday she said I could have given you the torch."'):
        _, rows, _ = turn(line)
        assert read() == (pack, holdings) and gifts(game) == [torch], ("the default route acted on a misread give", line)
        assert refused(rows), (line, rows, reader.gift_inputs)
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
        _, rows, _ = turn("I give you my torch.")
    assert injected and scene.stood is False and not rows and read() == (pack, holdings) and gifts(game) == [torch]
    page, rows, _ = turn("This torch is yours to keep. I put it in your hand.")
    settled = read()
    assert "Gave torch" in page and not refused(rows) and gifts(game) == [torch, torch], (page, rows)
    second, = [i for i in settled[1] if i != received]                   # the lot already held is as it was
    assert received in settled[1] and second.uid not in (stock.uid, received.uid)
    assert second == stock.model_copy(update={"uid": second.uid, "quantity": 1}) and settled[0] == [second.model_copy(update={"uid": stock.uid})]
    assert game.store.load_npc(keeper.id).possession_givers == dict.fromkeys((received.uid, second.uid), scene.acting)
    game.reopen(opening=False)
    assert read() == settled
    assert game.store.load_npc(keeper.id).known_givers == [scene.acting]


def second_character(game, reader):
    """(f963) A gift leaves the pack of the character who acts, and nothing of the other's."""
    scene = game.scene
    scene.enter("tilted_plough")
    first = scene.acting
    guest = simlib.stood_beside(scene, "second")
    given = inventory.make_good("wine", 3)
    left = [given.model_copy(update={"quantity": 2})]
    guest.character.inventory = [given]
    del scene.player_of
    game.store.save_player(guest, "second")
    untouched, coins = game.store.player_text(first), game.store.load_player("second").character.coins
    scene.player = guest
    scene.partner = next(n for n in scene.present if n.role == "innkeeper")
    regard.meet(scene.partner, "second", scene.minutes)
    game.store.save_npc(scene.partner)
    keeper = game.store.load_npc(scene.partner.id)
    reader.plan = [{"kind": "give", "target": keeper.id, "item": "wine", "count": 1}]

    def wine():
        assert game.store.load_player("second").character.coins == coins
        return game.store.load_player("second").character.inventory

    before = gifts(game)
    assert scene.acting == "second" != first
    page, rows, kinds = give_turn(game, "I give you my wine.")
    assert "Gave wine" in page and kinds & TOLD and not refused_by(rows, "second"), (page, rows)
    held = game.store.load_npc(keeper.id)
    lot, = [i for i in held.possessions if i not in keeper.possessions]
    assert gifts(game) == before + [(keeper.id, "second", "wine", 1, 0)]
    assert wine() == left and held.possession_givers == keeper.possession_givers | {lot.uid: "second"}
    assert len(held.possessions) == len(keeper.possessions) + 1 and lot.uid != given.uid
    assert lot == given.model_copy(update={"uid": lot.uid, "quantity": 1})
    _, rows, kinds = give_turn(game, 'I said, "I give you my wine."')
    assert refused_by(rows, "second") and not kinds & TOLD, (rows, kinds)
    assert wine() == left and game.store.load_npc(keeper.id).possessions == held.possessions and len(gifts(game)) == len(before) + 1
    assert game.store.player_text(first) == untouched
    game.reopen(opening=False)
    assert wine() == left and game.store.load_npc(keeper.id).possession_givers == held.possession_givers


reader = Reader("warrior", 8)
simlib.install(reader)
inventory.RULES["bind_typed_trades"] = True
game = simlib.campaign("gift_handover_c169_test", seed=8, minutes=120, location="tilted_plough")
try:
    with console.use(console.Stdout()), redirect_stdout(io.StringIO()):
        check(game, reader)
        inventory.RULES["bind_typed_trades"] = True
        second_character(game, reader)
finally:
    game.close()
print("PASS ordinary gift, split identity, actor provenance, refusal, rollback, second character and reopen")
