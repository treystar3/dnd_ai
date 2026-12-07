"""An exact offer becomes an unpaid, durable obligation until the worker actually completes it."""
import sys
sys.path.insert(0, ".")

import config
import simlib
from engine import actor as actors, clock, objects, obligations, pools
from scenes import lodging_agreement as agreement
from llm.contracts import ActionIntent


failed = []


def check(label, ok):
    print(("PASS " if ok else "FAIL ") + label, file=sys.__stdout__)
    if not ok:
        failed.append(label)


simlib.install(simlib.Stub("warrior", 8))
config.LODGING_AGREEMENTS = True


def visit(fresh=True, name="shift"):
    game = simlib.campaign("lodging_" + name + "_c154_test", seed=8, minutes=600,
                           location="tilted_plough", fresh=fresh)
    scene = game.scene
    scene.enter("tilted_plough")
    keeper = next(npc for npc in scene.present if npc.role == "innkeeper")
    simlib.quiet_console()
    return game, scene, keeper.id


def commit(scene, fn, *args, **kwargs):
    out = None
    with actors.bind(scene.actor):
        scene.begin_line()
        scene.collecting = True
        with scene.operation("action:work", "bound test action") as op:
            out = fn(scene, *args, **kwargs)
        scene.collecting = False
        scene.store.arm(False)
    if op.state != "committed":
        raise AssertionError("agreement action rolled back: " + op.failure)
    return out


def condition(scene, actor):
    guest = scene.store.load_player(actor)
    return scene.minutes, pools.current(guest.character, "stamina"), guest.character.coins, guest.room, guest.room_until


game, scene, issuer = visit()
actor = scene.acting
before = condition(scene, actor)
record = simlib.quiet_console()
check("the local host answers a guest with no booking from that guest's actual record",
      agreement.room_info(scene, actor, issuer) and "room" in record[-1][1].lower() and "none" in record[-1][1].lower())
other_npc = next(npc for npc in scene.present if npc.role == "cook")
check("the room record cannot be queried by a different worker or through another person",
      not agreement.room_info(scene, "someone_else", issuer) and not agreement.room_info(scene, actor, other_npc.id)
      and len(record) == 1)
legacy = obligations.open_(scene.store, "work", issuer, actor, "carry the crate", scene.minutes,
                           {"task": "carry the crate", "minutes": 60, "pay": 15})
first = commit(scene, agreement.quote, actor, issuer, "sort the linen")
other = commit(scene, agreement.quote, actor, issuer, "stack the firewood")
check("two independent offers and the existing wage job survive inspection",
      len(agreement.candidates(scene, actor)) == 2 and scene.store.load_entity(legacy.ref).state == "offered")
check("past the write cap no offer is displaced",
      commit(scene, agreement.quote, actor, issuer, "turn the barrels") is None)
counter = commit(scene, agreement.quote, actor, issuer, "fold the linen", previous_ref=first.ref, previous_version=1)
check("the selected counter replaces only that exact offer",
      counter.ref != first.ref and counter.data["terms"]["version"] == 2
      and scene.store.load_entity(first.ref).state == "withdrawn" and scene.store.load_entity(other.ref).state == "offered")
for rejected in ((actor, issuer, first.ref, 1), (actor, issuer, counter.ref, 1),
                 (actor, issuer + "_other", counter.ref, 2), (actor + "_other", issuer, counter.ref, 2)):
    check("stale or foreign authorization cannot take the offer " + repr(rejected),
          commit(scene, agreement.decide, *rejected, "accept") is None)
check("performing an unaccepted ordinary offer takes no time",
      commit(scene, agreement.decide, actor, issuer, counter.ref, 2, "perform") is None)
active = commit(scene, agreement.decide, actor, issuer, counter.ref, 2, "accept")
check("taking a separate-start offer copies its exact terms, spends no time and awards no room",
      active.data["terms"] == scene.store.load_entity(counter.ref).data["terms"]
      and active.data["terms"]["offer_ref"] == counter.ref and scene.store.load_entity(counter.ref).state == "taken"
      and active.state == "active" and condition(scene, actor) == before)
ref = active.ref
game.close()

game, scene, issuer = visit(False)
actor = scene.acting
active = scene.store.load_entity(ref)
check("after reopening only the worker can see the outstanding agreement",
      ref in [e["ref"] for e in agreement.candidates(scene, actor)] and not agreement.candidates(scene, "other"))
commit(scene, agreement.decide, actor, issuer, ref, 2, "inspect")
check("inspecting a held job after reload spends no work", condition(scene, actor) == before)
settled = commit(scene, agreement.decide, actor, issuer, ref, 2, "perform")
after = condition(scene, actor)
check("one paid shift costs the agreed time and stamina and pays in actual lodging",
      settled.state == "fulfilled" and after[0] - before[0] == active.data["terms"]["duration"]
      and after[1] < before[1] and after[2] == before[2] and after[3] == "tilted_plough"
      and after[4] > after[0] and clock.hour(after[4]) == 10)
check("settlement saves the source operation and actual checkout",
      bool(settled.data["settlement"]["operation"]) and settled.data["settlement"]["room_until"] == after[4])
check("second performance spends nothing and cannot duplicate the room",
      commit(scene, agreement.decide, actor, issuer, ref, 2, "perform") is None and condition(scene, actor) == after)
check("a second offer cannot overwrite a conflicting booking",
      commit(scene, agreement.decide, actor, issuer, other.ref, 1, "accept_perform") is None
      and condition(scene, actor) == after)
game.close()
game, scene, issuer = visit(False)
check("earned room and absolute checkout survive a second reopen", condition(scene, scene.acting) == after)
check("the room answer reads the actor's saved booking", agreement.room_info(scene, scene.acting, issuer))
guest = scene.player_of(scene.acting)
guest.character.health = 1
seen = []
scene.narrate = lambda brief, *args: seen.append(brief)
scene.on_wait(ActionIntent(kind="wait", wait_minutes=360), "I sleep in my room for six hours.")
check("sleeping in the earned room restores full health and never charges for a booking",
      guest.character.health == pools.maximum(guest.character, "health")
      and guest.character.coins == after[2] and any("in their own room" in brief for brief in seen))
game.close()

game, scene, issuer = visit(name="immediate")
actor = scene.acting
offer = commit(scene, agreement.quote, actor, issuer, "air the blankets", start_now=True)
now = scene.minutes
complete = commit(scene, agreement.decide, actor, issuer, offer.ref, 1, "accept")
check("accepting an explicitly immediate offer performs only its quoted shift",
      complete.state == "fulfilled" and scene.minutes - now == offer.data["terms"]["duration"])
game.close()

game, scene, issuer = visit(name="closing")
actor = scene.acting
offer = commit(scene, agreement.quote, actor, issuer, "count the empty casks")
accepted = commit(scene, agreement.decide, actor, issuer, offer.ref, 1, "accept")
scene.advance(accepted.data["terms"]["shift_end"] - scene.minutes - 1)
before = condition(scene, actor)
check("a full shift that cannot finish is never partially charged",
      commit(scene, agreement.decide, actor, issuer, accepted.ref, 1, "perform") is None
      and condition(scene, actor) == before and scene.store.load_entity(accepted.ref).state == "released")
game.close()

game, scene, issuer = visit(name="physical")
actor = scene.acting
target = objects.make(scene.store, "tilted_plough", "a cedar shutter", minute=scene.minutes)
objects.change(scene.store, target, "broken", scene.minutes)
offer = commit(scene, agreement.quote, actor, issuer, "mend the shutter", target_ref=target.ref,
               observed_revision=scene.store.revision(), observed_incarnation=0)
active = commit(scene, agreement.decide, actor, issuer, offer.ref, 1, "accept")
before = condition(scene, actor)
job = commit(scene, agreement.decide, actor, issuer, active.ref, 1, "perform")
check("authorization to try a physical job returns its active terms without doing the repair or paying for it",
      job and job.state == "active" and scene.store.load_entity(target.ref).state == "broken"
      and condition(scene, actor) == before)
scene.advance(objects.O["fade_days"] * clock.MINUTES_PER_DAY + 1)
commit(scene, agreement.lapse)
check("an old, faded target releases its exact work even without another object appearing",
      scene.store.load_entity(target.ref) is None and scene.store.load_entity(active.ref).data["cause"] == "faded")
game.close()

game, scene, issuer = visit(name="rollback")
actor = scene.acting
offer = commit(scene, agreement.quote, actor, issuer, "turn the bedding")
active = commit(scene, agreement.decide, actor, issuer, offer.ref, 1, "accept")
fulfill = scene.fulfill_ware
before = condition(scene, actor)


def broken_writer(*args):
    fulfill(*args)
    raise RuntimeError("injected fault after granting the room")


scene.fulfill_ware = broken_writer
try:
    commit(scene, agreement.decide, actor, issuer, active.ref, 1, "perform")
except AssertionError as exc:
    check("the injected fault rolled back the entire paid shift", "rolled back" in str(exc))
else:
    check("the injected fault rolled back the entire paid shift", False)
scene.fulfill_ware = fulfill
check("the original job survives the fault, with stamina, time and room restored",
      scene.store.load_entity(active.ref).state == "active" and condition(scene, actor) == before)
completed = commit(scene, agreement.decide, actor, issuer, active.ref, 1, "perform")
check("a retried performance after rollback earns exactly one room",
      completed and completed.state == "fulfilled" and scene.minutes - before[0] == active.data["terms"]["duration"])
game.close()

game, scene, issuer = visit(name="capacity")
actor = scene.acting
held = []
for task in ("fold the sheets", "beat the rugs"):
    offered = commit(scene, agreement.quote, actor, issuer, task)
    held.append(commit(scene, agreement.decide, actor, issuer, offered.ref, 1, "accept"))
offered = commit(scene, agreement.quote, actor, issuer, "sweep the hearth")
check("at the active cap a new acceptance preserves the open offer and both accepted agreements",
      commit(scene, agreement.decide, actor, issuer, offered.ref, 1, "accept") is None
      and all(scene.store.load_entity(row.ref).state == "active" for row in held)
      and scene.store.load_entity(offered.ref).state == "offered")
commit(scene, agreement.decide, actor, issuer, offered.ref, 1, "decline")
after_retention = scene.minutes + obligations.rules()["keep_days"] * clock.MINUTES_PER_DAY + 1
obligations.trim(scene.store, after_retention)
check("governed retention removes closed versioned offers and preserves accepted terms",
      scene.store.load_entity(offered.ref) is None and all(scene.store.load_entity(row.ref).state == "active" for row in held))
game.close()
game, scene, issuer = visit(name="change_job")
actor = scene.acting
before = condition(scene, actor)
original = commit(scene, agreement.quote, actor, issuer, "sweep the landing")
unrelated = commit(scene, agreement.quote, actor, issuer, "boil the sheets")
objects_here = [objects.make(scene.store, "tilted_plough", name, minute=scene.minutes)
                for name in ("a pine bench", "an oak settle")]
bench, settle = objects_here


def revise(old, version, task, target=None, **kwargs):
    return commit(scene, agreement.quote, actor, issuer, task, target_ref=target.ref if target else "",
                  previous_ref=old.ref, previous_version=version, observed_revision=scene.store.revision(), **kwargs)


check("a proposed repair of an intact object leaves the real shift open", revise(original, 1, "repair the bench", bench) is None
      and scene.store.load_entity(original.ref).state == "offered")
for piece in objects_here:
    objects.change(scene.store, piece, "broken", scene.minutes)
check("a stale offer version cannot bind a new target", revise(original, 2, "repair the bench", bench) is None
      and not scene.store.load_entity(bench.ref).data.get("incarnation") and scene.store.load_entity(original.ref).state == "offered")
repair = revise(original, 1, "repair the bench", bench, observed_incarnation=0)
check("a counter can substitute a real broken object for paid time without doing either job", repair
      and repair.ref != original.ref and repair.data["terms"]["version"] == 2
      and repair.data["terms"]["objective"]["target_ref"] == bench.ref and repair.data["terms"]["duration"] == 0
      and scene.store.load_entity(original.ref).state == "withdrawn" and condition(scene, actor) == before)
if repair:
    substituted = revise(repair, 2, "repair the settle", settle, observed_incarnation=0)
    check("a new proposed object gets its own verified incarnation", substituted
          and substituted.data["terms"]["objective"]["target_ref"] == settle.ref
          and substituted.data["terms"]["objective"]["incarnation"] != repair.data["terms"]["objective"]["incarnation"])
    if substituted:
        shifted = revise(substituted, 3, "carry the barrels")
        check("countering back to paid time drops only the replaced object's obligation", shifted
              and shifted.data["terms"]["version"] == 4 and shifted.data["terms"]["duration"] > 0
              and not shifted.data["terms"]["objective"] and scene.store.load_entity(substituted.ref).state == "withdrawn"
              and scene.store.load_entity(unrelated.ref).state == "offered" and condition(scene, actor) == before)
game.close()
sys.exit(bool(failed))
