"""Inject writes after the ordinary rescue has saved its receipt, before its transaction commits (c210)."""
import json
from contextlib import ExitStack
from unittest.mock import patch

from engine import party, road_aid_writes


def corrupt(store, op, fault, actor, prior_memory):
    if fault == "memory":
        store._db.execute("DELETE FROM npc_memory WHERE id=?", (prior_memory,))
        return
    row = store._db.execute("SELECT json FROM players WHERE character_id=?", (actor,)).fetchone()
    body = json.loads(row[0])
    aid = body["road"]["aid"]
    if fault in {"purse", "reward_on_refusal"}:
        body["character"]["coins"] += 1
    elif fault == "standing":
        body["reputation"]["unearned_standing"] = 20
    elif fault == "bond":
        body["party"][0]["bond"] += 1
    elif fault == "settlement":
        aid["helped"] = not bool(aid.get("helped"))
    elif fault == "condition":
        if "condition" in aid:
            aid["condition"]["removed"] = {"kind": "cleanup", "actor": actor, "operation": op.id}
        else:
            aid["condition"] = {"weight": "need", "holder": aid["who"]}
    else:
        raise AssertionError(fault)
    store._db.execute("UPDATE players SET json=? WHERE character_id=?", (json.dumps(body), actor))


def check_inverse_fit(open_stop):
    from engine import act, features, road_rescue, targets
    from llm.contracts import ActRuling
    with open_stop(False, "inverse_fit") as (game, _, _):
        scene = game.scene
        actor = scene.acting
        here = scene.player_of(actor).location
        part = features.register(scene, here, "culvert", "tunnel", "A stone waterway.", "known", "authored")
        options = targets.targets_for(scene, actor)
        handle = next(t.code for t in options.rows if t.ref == part.ref)
        ruling = ActRuling.model_validate(dict(sense="yes", changes=[dict(target=handle, becomes="state", state="cleared")]),
                                          context=act.context(scene, options))
        assert not road_rescue.native_effect_fits(scene, actor, options, ruling)
        features.change(scene, part, "flooded")
        assert road_rescue.native_effect_fits(scene, actor, options, ruling)
        features.change(scene, part, "cleared")
        assert not road_rescue.native_effect_fits(scene, actor, options, ruling)


def run_faults(open_stop, play, method_step, words):
    check_inverse_fit(open_stop)
    results = []
    for arm in (False, True):
        # (c210) unattempted: a relief offered to a step that selected nothing, its attempt authorization taken away.
        for fault in ("purse", "standing", "bond", "settlement", "condition", "memory", "early_charge", "reward_on_refusal",
                      *(("unattempted",) if arm else ())):
            with open_stop(arm, "corrupt_" + fault) as (game, stub, shown):
                ws = game.scene
                store = ws.store
                actor = ws.acting
                prior = None
                if fault == "memory":
                    me = ws.player_of(actor)
                    m = me.party[0]
                    party.remember(m, 0, "I heard the harbor bells.", key="old_harbor_bells")
                    store.save_player(me, actor)
                    prior = next(x["id"] for x in store.load_player(actor).party[0]["memories"]
                                 if x.get("key") == "old_harbor_bells")
                step = method_step(game)
                text = words
                if fault == "reward_on_refusal":
                    step["method_source"] = "I wait."
                elif fault == "unattempted":
                    step = dict(kind="other", target=step["target"], summary=text)
                elif not arm:
                    # A real native success exercises the same reward and bond check as an overcome.
                    text = f"I help {ws.player_of(actor).road['aid']['name']}."
                    step = dict(kind="other", target=step["target"], summary=text)
                original = store.commit_operation
                calls = []
                def faulty(op):
                    result = original(op)
                    permission = getattr(op, "road_permissions", None)
                    if permission and (permission.settlement or permission.attempted and fault == "reward_on_refusal"):
                        corrupt(store, op, fault, actor, prior)
                        calls.append(op.id)
                    return result
                original_settle = road_aid_writes.authorize_settlement
                def precharge(scene, who, aid):
                    scene.player_of(who).character.coins -= 1
                    calls.append(road_aid_writes.operation.current().id)
                    return original_settle(scene, who, aid)
                with ExitStack() as injection:
                    if fault == "early_charge":
                        injection.enter_context(patch.object(road_aid_writes, "authorize_settlement", side_effect=precharge))
                    elif fault == "unattempted":
                        injection.enter_context(patch.object(road_aid_writes, "authorize_attempt", side_effect=lambda *a: calls.append(
                            road_aid_writes.operation.current().id)))
                    else:
                        injection.enter_context(patch.object(store, "commit_operation", side_effect=faulty))
                    row = play(game, stub, shown, "fault_" + fault, text, step, degree="success", allow_crash=True)
                reason = ws.last_failure
                assert calls and row["crash"] and "Road aid write check:" in reason, (arm, fault, reason, row)
                assert fault != "unattempted" or "removal has no current attempt" in reason, reason
                assert row["before"] == row["after"], (arm, fault, row["before"], row["after"])
                assert all("That was a kindness" not in line["text"] and "paid for your trouble" not in line["text"]
                           for line in row["page"]), (arm, fault, row["page"])
                ws = game.reopen(opening=False)
                person = ws.store.load_player(actor)
                assert person.character.coins == row["before"]["coins"] and person.road["aid"] == row["before"]["aid"]
                assert person.party[0]["bond"] == row["before"]["party"][0]["bond"]
                if prior:
                    assert any(m.get("id") == prior for m in person.party[0]["memories"])
                assert all(record["id"] not in calls for record in ws.store.load_operations()["ops"])
                results.append(dict(conditions=arm, fault=fault, rolled_back=True, reason=reason))
    return results
