"""(f1049) A save from the declaration and support trials opens as an ordinary game: the ferry and the rope order wait unread, the sealed
folio and the wax are things like any other, a question either trial left is read as a plain one, and a kept result of the declaration
trial still reaches a screen without the numbers and holders it was bound to."""
import sys
from contextlib import closing

sys.path.insert(0, ".")
import simlib
from core.models import Entity, Item
from engine import objects
from ui.gui.projection import public_receipts

HOME, AWAY = "parth", "trading_square"
FERRY, FOLIO, WAX, HAIR = "ferry:parth", "object:parth:dispatch_folio", "a" * 16, "b" * 16


def trial_rows(ws):
    """What the trials saved, copied from their writers: a ferry holding this traveler, their order, a sealed folio and its materials."""
    store, who = ws.store, ws.acting
    with store.transaction():
        for ref, kind, name, more in (
                (FERRY, "ferry", "the chain ferry", dict(place=HOME, state="away", data=dict(
                    incarnation=1, passengers=[who], holder=who, sequence=1, raised=True))),
                (f"ferry_order:{who}", "ferry_order", "", dict(owner=who, state="armed", deadline=ws.minutes + 1, links={"ferry": FERRY}, data=dict(
                    version=1, incarnation=1, condition="next_board", target=who, target_name="Mira", cursor=1, event=0))),
                (FOLIO, "object", "dispatch folio", dict(place=HOME, state="here", data=dict(made_by="authored", incarnation=2, closure=dict(
                    revision=1, position="closed", indicator="intact", decorated=False)))),
                (f"closure_fixture:{FOLIO}", "closure_fixture", "", dict(links={"subject": FOLIO})),
                (f"folio_material:{WAX}", "folio_material", "", dict(data={"role": "wax"})),
                (f"folio_material:{HAIR}", "folio_material", "", dict(data={"role": "hair"})),
                (f"folio_kit:{who}", "folio_kit", "", dict(owner=who, data={"lots": {"wax": WAX, "hair": HAIR}}))):
            store.save_entity(Entity(ref=ref, kind=kind, name=name, **more))
        me = ws.player_of(who)
        me.character.inventory += [Item(uid=WAX, base="goods", name="sealing wax"), Item(uid=HAIR, base="goods", name="horsehair")]
        store.save_player(me)


stub = simlib.Stub("warrior", 1049)
with simlib.install(stub), closing(simlib.campaign("declaration_save_1049", location=HOME, minutes=660)) as game:
    simlib.quiet_console()
    game.scene.enter(HOME)
    trial_rows(game.scene)
    ws = game.reopen(opening=True)
    ferry = ws.store.load_entity(FERRY).model_dump()

    def play(words, **step):
        stub.plan = [step]
        ws.play(words)
        assert not ws.last_crash, (words, ws.last_failure)

    def ask(**data):
        question = "1. Seal the folio\n2. Never mind"
        ws.store.save_question({"kind": "clarify", "question": question, "speaker": "", "turn": ws.store.meta.turn,
                                "data": dict(text="I see to the folio.", question=question, **data)}, ws.acting)

    # ---- a line of the trial's own on the page is kept as it was shown
    play("I look around.", kind="look")
    ws.store.remember_publication(ws.acting, ws.store.meta.steps, "", [("declaration", "You set the hair in wax.")])
    ws = game.reopen(opening=True)
    assert dict(kind="declaration", text="You set the hair in wax.") in [
        line for turn in ws.store.recent_inputs(ws.acting, None) for line in turn["shown"]]
    # ---- the folio and the wax are taken up and set down by name
    play("I pick up the dispatch folio.", kind="pick_up", item="dispatch folio")
    assert (ws.store.load_entity(FOLIO).state, ws.store.load_entity(FOLIO).owner) == ("carried", ws.acting)
    play("I drop the dispatch folio.", kind="drop", item="dispatch folio")
    assert (ws.store.load_entity(FOLIO).state, ws.store.load_entity(FOLIO).place) == ("here", HOME)
    play("I drop the sealing wax.", kind="drop", item="sealing wax")
    assert [i.uid for i in ws.store.load_player().character.inventory if i.uid in (WAX, HAIR)] == [HAIR]
    # ---- a traveler the trial left out on the ferry walks off, and nothing settles its order
    play("I walk to the trading square.", kind="move", destination=AWAY)
    assert ws.store.load_player().location == AWAY and ws.store.load_entity(FERRY).model_dump() == ferry
    # ---- each trial's question is spent by the next line, which plays as it is read
    for marks in (dict(declaration_actor=ws.acting, commitments=[dict(label="Seal the folio", owner="folio", offer={})]),
                  dict(support_actor=ws.acting, choices=[dict(label="Reinforce the crossing", choice={})])):
        ask(**marks)
        ws = game.reopen(opening=True)
        before = ws.minutes
        play("The first one.", kind="look")
        assert ws.minutes > before and ws.store.load_question(ws.acting) is None
# ---- the trial's kept receipt: the screen gets the status, the minutes and what was spent, never what it was bound to
kept = dict(character_id="player", operations=[dict(kind="action:other", world=False, rows=[FOLIO], did=[HAIR], result_facts=dict(declaration=[dict(
    status="achieved", minutes=2, subject=FOLIO, spent=[dict(uid=WAX, role="wax", name="sealing wax", quantity=1)])]))])
page, = public_receipts([kept], "player")
op, = page["operations"]
assert op["result_facts"] == dict(declaration=[dict(status="achieved", minutes=2, spent=[dict(name="sealing wax", quantity=1)])])
assert op["rows"] == op["did"] == [] and not any(secret in str(page) for secret in (FOLIO, WAX, HAIR))
print("PASS a declaration or support trial's save opens and plays, its fixtures ordinary and its questions spent")
