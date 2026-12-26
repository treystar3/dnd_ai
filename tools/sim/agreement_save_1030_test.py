"""(f1030) A save from the lodging trial opens as an ordinary game: its bargains wait unread and end with their host, its mended
stool is a thing like any other, and the sleep it was asked about needs no private room."""
import sys
from contextlib import closing

sys.path.insert(0, ".")
import simlib
from engine import objects, obligations, pulse

INN = "tilted_plough"


def trial_rows(ws):
    """What the trial saved, copied from its writers: an offer to carry wood, a stool to mend, the last receipt and a question."""
    store, who = ws.store, ws.acting
    host = next(n for n in ws.present if n.role == "innkeeper")
    with store.transaction():
        stool = objects.make(store, INN, "oak stool", "three legs", "act", ws.minutes)
        objects.change(store, stool, "broken", ws.minutes, "an act")
        stool.data.update(incarnation=1, condition="mended")
        store.save_entity(stool)
        for family, task, objective in (("agreement_offer", "carry firewood", {}),
                                        ("agreement", "mend the stool", dict(kind="change_object", target_ref=stool.ref, incarnation=1,
                                                                             place=INN, name=stool.name, required_before="broken",
                                                                             required_effect="mended", required_after="here",
                                                                             qualifying_actor=who))):
            obligations.open_(store, family, host.id, who, task, ws.minutes, dict(
                schema=1, version=1, actor=who, issuer=host.id, payer=host.id, performer=who, place=INN, task=task, objective=objective,
                performance="mend" if objective else "shift", reward="room", reward_name="a room", checkout_policy="room_service",
                collection="on_approved_work", start_now=False, start="during_shift", minutes=60, duration=60, shift_end=ws.minutes + 1))
        store._db.execute("CREATE INDEX IF NOT EXISTS agreement_object ON entities "
                          "(json_extract(json, '$.data.terms.objective.target_ref'), "
                          "json_extract(json, '$.data.terms.objective.incarnation')) WHERE state IN ('offered','active')")
        store.save_story([], {"type": "receipt", "receipt": "You have carried the firewood."})
    return host.id, stool.ref


stub = simlib.Stub("warrior", 1030)
with simlib.install(stub), closing(simlib.campaign("agreement_save_1030", location=INN, minutes=660)) as game:
    shown = simlib.quiet_console()
    game.scene.enter(INN)
    host, stool = trial_rows(game.scene)
    ws = game.reopen(opening=True)
    assert not ws.last_crash and len(obligations.open_ones(ws.store, holder=host)) == 2

    def ask(kind, **data):
        ws.store.save_question({"kind": kind, "question": "Sleep or wait?", "speaker": "", "turn": ws.store.meta.turn, "data": data}, ws.acting)

    def play(words, *plan):
        stub.plan = list(plan) or None
        before = ws.minutes
        ws.play(words)
        assert not ws.last_crash, (words, ws.last_failure)
        return ws.minutes - before

    # ---- a bargain past its shift is no longer read: nothing withdraws it, and the ordinary turn goes on
    play("I look around.", dict(kind="look"))
    assert len(obligations.open_ones(ws.store, holder=host)) == 2
    # ---- a sleep the trial tied to the private guest room is an ordinary sleep: no booking is asked for
    ask("wait_long", actor=ws.acting, minutes=480, text="I sleep in my room.", room_at=INN)
    assert play("sleep") >= 180, shown[-6:]
    ask("wait_long", actor=ws.acting, minutes=480, text="I wait by the fire.", other_site="by the fire")
    assert play("wait") == 480 and ws.store.load_question(ws.acting) is None
    # ---- the trial's own question about its terms is read as a plain one
    ask("clarify", text="I carry the wood for a bed.", question="Now or later?", lodging=True)
    play("Look around.", dict(kind="look"))
    assert ws.store.load_question(ws.acting) is None
    # ---- the stool is broken as it lies, and once mended it is a stool
    thing = ws.store.load_entity(stool)
    assert objects.condition_of(thing) == "broken"
    with ws.store.exempt(), ws.store.transaction():
        objects.change(ws.store, thing, "here", ws.minutes, "an act")
    assert objects.condition_of(ws.store.load_entity(stool)) == "" and len(obligations.open_ones(ws.store, holder=host)) == 2
    # ---- the host leaves the story: both bargains end with them, by the ordinary rule
    with ws.store.exempt(), ws.store.transaction():
        pulse.remove_npc(ws.store, ws.world, ws.store.load_npc(host), "moved away", ws.minutes, dead=False, live=())
    assert not obligations.open_ones(ws.store, holder=host)
print("PASS a lodging trial's save opens and plays, and its bargains end with their host")
