"""(c108) A hunter acts on the evidence available and on the right subject of each action."""
import sys
from unittest.mock import patch

sys.path.insert(0, ".")
import simlib
from engine import actor, clock, combat
from llm.contracts import EncounterPlan

stub = simlib.Stub("ranger", 108)
simlib.install(stub)
simlib.quiet_console()


schema = EncounterPlan.model_json_schema()
choices = schema["$defs"]["QuarryAction"]["properties"]["kind"]["enum"]
assert {"draw_the_group_toward_me", "approach_the_group", "attack_the_group_from_cover", "attack_the_group"} <= set(choices)
assert "stop" in schema["$defs"]["QuarryWatch"]["required"] and "shadow_the_group" not in choices
assert {"observe_the_group_from_here", "follow_the_groups_tracks"} <= set(schema["$defs"]["QuarryWatch"]["properties"]["kind"]["enum"])
assert "purpose" in schema["$defs"]["IndependentWait"]["required"]
for branch in ("QuarryWatch", "QuarryAction", "OtherWorldAction", "IndependentWait"):
    assert list(schema["$defs"][branch]["required"])[:2] == ["summary", "subject"]
assert not {"explore", "look", "move", "wait", "ability"} & set(choices), "the quarry branch must ask what physically happens to this group"


def quarry(w, stage, species):
    cr = w.world.bestiary[species]
    foe = combat.fighter_from_creature(cr, 1, "normal", "e1", cr.name, "far")
    w.keep_quarry(w.acting, stage, cr, [foe])
    w.store.save_player(w.player_of(w.acting))
    return foe.story_id


g = simlib.campaign("quarry_intent_c108", cls="ranger", seed=61, minutes=60, location="greywood")
w = g.scene
w.opening()
identity = quarry(w, "tracks", "spider")
start = w.minutes
stub.plan = [dict(kind="attack_the_group_from_cover")]
w.play("I take a shot at the creature from under the trees.")
assert w.minutes == start and not w.combat and not w.wildlife, "a hunter cannot attack tracks"
stub.plan = [dict(kind="follow_the_groups_tracks")]
w.play("I follow the silk and the marks until I can see what made them.")
hunt = w.player_of(w.acting).hunt
assert w.minutes > start and hunt and hunt["foes"][0]["identity"]["story_id"] == identity, "following signs must advance a real search"

identity = quarry(w, "sight", "wolf")
start = w.minutes
stub.plan = [dict(kind="follow_the_groups_tracks")]
w.play("I follow those prints past the trees, stopping as soon as I can see what made them.")
assert w.minutes == start and w.wildlife and w.wildlife[1][0].story_id == identity, "a sighting already meets the stated stopping condition"
stub.plan = [dict(kind="follow_the_groups_tracks")]
w.play("I follow the wolf tracks.")
assert w.minutes == start and not w.approach_to(w.acting, identity), "following prints cannot sneak closer to quarry already in sight"
stub.plan = [dict(kind="observe_the_group_from_here", stop="check_now"), dict(kind="observe_the_group_from_here", stop="when_the_group_rests")]
with patch.object(w, "resolve", return_value="success") as roll:
    w.play("I shadow the pack until they fall asleep.")
assert not w.store.load_question() and w.wildlife and clock.period(w.minutes) == "midday", "the group gets the watch, not the hunter a rest prompt"
assert roll.call_count == 1 and w.wildlife[1][0].story_id == identity
w = g.reopen()
assert w.wildlife and w.wildlife[1][0].story_id == identity

with actor.bind(actor.actor_of(w)):
    w.ask_next("wait_hours", "How long?", data={"actor": w.acting, "text": "I sleep."})
stub.plan = [dict(kind="move", destination="wildlife:wolf")]
with patch.object(w, "resolve", return_value="success") as roll:
    w.play("Since I can see them sleeping, I creep closer.")
assert roll.called and w.approach_to(w.acting, identity).get("close"), "a description of someone else's sleep cannot answer a question about my own"

identity = quarry(w, "sight", "bandit")
start = w.minutes
stub.plan = [dict(kind="shadow_the_group", stop="after_the_stated_time", wait_minutes=85)]
with patch.object(w, "resolve", return_value="success") as roll:
    w.play("I watch them from cover for 85 minutes.")
assert w.minutes == start + 85 and w.wildlife and w.wildlife[1][0].story_id == identity
assert roll.call_count == 1 and w.approach_to(w.acting, identity), "a timed watch must sustain the same observation"

identity = quarry(w, "sight", "deer")
spot = w.player_of(w.acting).spot
stub.plan = [dict(kind="draw_the_group_toward_me"), dict(kind="wait", purpose="hold_position_during_another_deed")]
with patch.object(w, "resolve", return_value="success") as roll:
    w.play("I stay by the stump and imitate the call of a fawn. I want to see whether either deer comes closer on its own.")
assert roll.call_count == 1 and roll.call_args.args[0] == "performance", "the animal moves in response to a call, the hunter never sneaks closer"
assert w.player_of(w.acting).spot == spot and w.approach_to(w.acting, identity).get("called")
w = g.reopen()
assert w.approach_to(w.acting, identity).get("close") and w.wildlife[1][0].story_id == identity
for wait in (dict(kind="wait", purpose="deliberately_pass_time"), dict(kind="wait", purpose="deliberately_pass_time", wait_minutes=10)):
    parsed = EncounterPlan.model_validate({"actions": [dict(subject="current_quarry", summary="Call the herd", kind="draw_the_group_toward_me"),
                                           dict(subject="wider_world", summary="Then wait", **wait)]})
    result = w.quarry_plan(parsed, "Deer", True)
    assert [s.kind for s in result] == ["other", "wait"] and result[1].wait_minutes == wait.get("wait_minutes", 0)
parsed = EncounterPlan.model_validate({"actions": [dict(subject="current_quarry", summary="Follow to the bedding place",
                                                kind="follow_the_groups_tracks", stop="when_the_group_rests")]})
assert [s.approach for s in w.quarry_plan(parsed, "Wolf", True)] == ["await_rest"]
assert [s.approach for s in w.quarry_plan(parsed, "Wolf", False)] == ["", "await_rest"]

from core.models import Effect, UseContext
from engine import loadout, pools

c = w.player_of(w.acting).character
power = loadout.prepared(c)[0]
power.name, power.field_use, power.effect, power.context = "Wild Tongue", "beastspeak", Effect.UTILITY, UseContext.OUT_OF_COMBAT
pool = power.resource.value
stub.plan = [dict(kind="draw_the_group_toward_me")]
words = "I use Wild Tongue to draw the animal closer to me."
paid = pools.current(c, pool)
stub.plan = [dict(kind="ability", ability=power.id), dict(kind="draw_the_group_toward_me", ability=power.id)]
with patch.object(w, "resolve", return_value="success") as roll, patch.object(pools, "recover"):
    w.play("I stay under cover and whistle to draw the herd to me.")
assert roll.call_args.args[0] == "performance" and not w.field_ready_in(power) and pools.current(c, pool) == paid, "imitating an animal cannot spend an unrequested spell"
stub.plan = [dict(kind="draw_the_group_toward_me")]
with patch.object(w, "resolve", return_value="success") as roll, patch.object(pools, "recover"):
    w.play(words)
assert roll.call_count == 1 and roll.call_args.args[0] == "performance" and not w.combat, "the prepared ability must resolve the lure"
assert pools.current(c, pool) < paid and w.field_ready_in(power) > 0, "the field use must pay and start its cooldown"
w = g.reopen()
c = w.player_of(w.acting).character
paid = pools.current(c, pool)
stub.plan = [dict(kind="draw_the_group_toward_me", ability=power.id)]
with patch.object(w, "resolve") as roll, patch.object(pools, "recover"):
    w.play(words)
assert not roll.called and pools.current(c, pool) == paid and w.approach_to(w.acting, identity)["close"]
power = loadout.prepared(c)[0]
w.player_of(w.acting).field["cd"].pop(power.id)
setattr(c, pool, 0)
with patch.object(w, "resolve") as roll:
    w.play(words)
assert not roll.called and not w.field_ready_in(power), "an exhausted character cannot cast a free lure"
setattr(c, pool, paid)
power.field_use, power.context, power.effect = "", UseContext.COMBAT, Effect.DAMAGE
with patch.object(w, "resolve") as roll:
    w.play(words)
assert not roll.called and not w.combat and not w.field_ready_in(power), "a name cannot give an ordinary attack the ability to lure"
identity = quarry(w, "sight", "deer")
stub.plan = [dict(kind="draw_the_group_toward_me")]
with patch.object(w, "resolve", return_value="partial") as roll:
    w.play("I stay put and lure it toward me.")
assert roll.call_args.args[0] == "performance" and not w.wildlife and not w.combat, "a missed lure can lose the same herd"
start = w.minutes
stub.plan = [dict(kind="observe_the_group_from_here")]
w.play("Can I still see the animals? I stay where I am.")
assert w.minutes - start < clock.wait_rule("default_minutes"), "remaining in place during a look is not another half-hour wait"
identity = quarry(w, "sight", "badger")
for words in ("I do not call them closer.", "After they sleep I might call them closer."):
    stub.plan = [dict(kind="observe_the_group_from_here")]
    start = w.minutes
    with patch.object(w, "resolve") as roll:
        w.play(words)
    assert not roll.called and w.minutes == start and not w.approach_to(w.acting, identity), words
stub.plan = [dict(kind="shadow_the_group", stop="after_a_short_watch")]
with patch.object(w, "resolve", return_value="success"):
    w.play("From under the branches, I shadow the animal.")
assert w.approach_to(w.acting, identity) and not w.approach_to(w.acting, identity)["close"]
stub.plan = [dict(kind="attack_the_group_from_cover")]
with patch.object(w, "resolve", return_value="failure") as roll:
    w.play("I loose an arrow from my hiding place.")
assert w.combat and roll.call_args.args[0] == "stealth" and w.combat.fight.enemies()[0].story_id == identity
assert "unaware" not in w.combat.fight.enemies()[0].statuses, "an ambush from hiding still can fail"
g.close()

finish = dict(kind="observe_the_group_from_here", stop="when_the_group_rests")
for first, words in (
    (dict(kind="follow_the_groups_tracks", stop="when_the_group_rests"),
     "I trail the pack to its bedding place until the last one lies down."),
    (dict(kind="observe_the_group_from_here", stop="after_the_stated_time"),
     "I keep the pack in sight until they bed down. If they stay awake, I keep my distance."),
):
    g = simlib.campaign("one_rest_c108", cls="ranger", seed=61, minutes=60, location="greywood")
    w = g.scene
    w.opening()
    identity = quarry(w, "sight", "wolf")
    stop = w.minutes + clock.minutes_until(w.minutes, "midday")
    stub.plan = [first, finish]
    with patch.object(w, "resolve", return_value="success") as roll:
        w.play(words)
    assert roll.call_count == 1 and w.minutes == stop and w.wildlife[1][0].story_id == identity, "one continuous watch gets one roll, ending at the first natural rest"
    g.close()

def watch_plan(*steps):
    return EncounterPlan.model_validate({"actions": [dict(subject="current_quarry", summary="watch", **s) for s in steps]})

timed = dict(kind="shadow_the_group", stop="after_the_stated_time", wait_minutes=20)
assert [s.approach for s in w.quarry_plan(watch_plan(timed, finish), "Wolf", True)] == ["shadow", "await_rest"]
unstated = dict(kind="observe_the_group_from_here", stop="after_the_stated_time")
assert [s.approach for s in w.quarry_plan(watch_plan(unstated, finish), "Wolf", True, "I watch for twenty minutes, then follow until they sleep.")] == ["shadow", "await_rest"]
separate = dict(kind="approach_the_group")
assert [s.approach for s in w.quarry_plan(watch_plan(finish, separate, finish), "Wolf", True)] == ["await_rest", "close_in", "await_rest"]
acquire = dict(kind="follow_the_groups_tracks", stop="when_the_group_rests")
assert [s.approach for s in w.quarry_plan(watch_plan(acquire, finish), "Wolf", False)] == ["", "await_rest"]
print("ok   quarry intent", file=sys.__stdout__)
