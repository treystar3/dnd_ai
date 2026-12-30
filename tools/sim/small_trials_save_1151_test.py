"""(f1151) A save from the small trials opens as an ordinary game: a sign left beside a wall is a thing lying there, someone stopping
by is no longer there when their time ends, a wait not told yet keeps its words, a watch it remembers is not repeated by mistake, a
pack view never shown is let go, and the next line plays."""
import json
import sys
from contextlib import closing

sys.path.insert(0, ".")
import simlib
from engine import failures, objects
from npc.models import NPC

FIELDS = "south_fields"
stub = simlib.Stub("warrior", 1151)


def trial_rows(ws, sign):
    """What the trials saved, copied from their writers."""
    store, who = ws.store, ws.acting
    sign.data["placement"] = dict(actor=who, anchor="scenery:wall", label="the low stone wall", relation="beside", posture="upright")
    passer = NPC(id=f"arrival:{FIELDS}", name="Pip", gender="man", people="human", role="wanderer", location=FIELDS, activity="mending a strap")
    record = store.load_operations()
    last = record["recent_inputs"][who][-1]
    last["decisions"] = [dict(kind="look", approach="attentive_watch", elapsed=5, watch=dict(
        quarry=False, until_rest=False, duration_source="five minutes", concealment_source=""))]
    with store.transaction():
        store.save_entity(sign)
        store.save_npc(passer)
        store.save_visitors([[passer.id, ws.minutes + 30, FIELDS]])
        store._put("operations", json.dumps(record))
        view = dict(items=[dict(name="blue shard", qty=1)], keys=[], carried=[], equipped=[])
        store._put("presentation", json.dumps({"op1151": dict(
            lines=["INVENTORY"], steps=1, kind="action:look", actor=who, gated=True, reader_input=True, local_only=False,
            calls=[["inventory_observation", [view, "INVENTORY"], {}], ["narrate", ["Five minutes pass."], {}]])}))
    return passer.id


with simlib.install(stub), closing(simlib.campaign("small_trials_save_1151", seed=7, minutes=720, location=FIELDS)) as game:
    shown = simlib.quiet_console()
    ws = game.scene
    ws.opening()
    stub.plan = [dict(kind="look")]
    ws.play("I watch the field for five minutes.")
    with ws.operation("test", "a potter left a shard"):
        sign = objects.make(ws.store, FIELDS, "blue shard", "a fragment of glaze", minute=ws.minutes)
    passer = trial_rows(ws, sign)

    ws = game.reopen(opening=True)
    assert not ws.last_crash and not ws.store.unshown() and any("Five minutes pass." in t for _, t in shown), shown[-4:]
    assert passer in [n.id for n in ws.present], "someone still stopping by was sent off early"

    # the words of the remembered watch make no watch: the reading of this line is what happens
    minutes = ws.minutes
    stub.plan = [dict(kind="look")]
    ws.play("Do that again.")
    assert ws.stood and not ws.last_crash and ws.minutes - minutes < 5, (ws.last_failure, ws.minutes - minutes)

    stub.plan = [dict(kind="pick_up", item="blue shard")]
    ws.play("I pick up the blue shard.")
    held = ws.store.load_entity(sign.ref)
    assert ws.stood and held.owner == ws.acting and "placement" not in held.data, (ws.last_failure, held)

    stub.plan = [dict(kind="wait", wait_minutes=45, purpose="deliberately_pass_time")]
    ws.play("I wait here for forty-five minutes.")
    ws = game.reopen(opening=False)
    ws.restore(FIELDS)
    assert passer not in [n.id for n in ws.present] and passer not in [v[0] for v in ws.visitors]
assert failures.stood_lines([dict(kind="happened", elapsed_minutes=90, wait_line="You wait 90 minutes.", facts=dict(amount=90))],
                            ws.rng) == ["You wait 90 minutes."]
print("PASS a save from the small trials plays on", file=sys.__stdout__)
