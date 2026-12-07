"""(c155) A physical promise can use only the change the acting character actually made to the bound object."""
import sys
from dataclasses import asdict, replace
from unittest.mock import patch

sys.path.insert(0, ".")
import simlib

stub = simlib.Stub("warrior", 17)
simlib.install(stub)
simlib.quiet_console()
import config
from engine import act, actor, checks, objects, targets
from engine.actions import TIME_COST

bad = []


def check(name, passed, evidence=""):
    print(("ok   " if passed else "FAIL ") + name, "" if passed else evidence)
    if not passed:
        bad.append(name)


try:
    from engine import object_work
except ImportError:
    check("a bound object has an engine-owned identity and a typed proof writer", False)
    sys.exit(1)

config.LODGING_AGREEMENTS = True
g = simlib.campaign("object_work_c155", seed=17, location="trading_square")
ws, store = g.scene, g.store
ws.enter("trading_square")
cid = ws.acting
here = ws.player_of(cid).location
with ws.operation("test", "a cooper's gear"):
    mark = "a stave hoop: spring steel"
    ws.add_mark(mark)
    hoop = objects.make(store, here, "stave hoop", "spring steel", minute=ws.minutes, mark=mark)
    objects.change(store, hoop, "broken", ws.minutes)
    sieve = objects.make(store, here, "round sieve", "woven willow", minute=ws.minutes)
    hidden = objects.make(store, here, "old reed", minute=ws.minutes)
    objects.change(store, hidden, "hidden", ws.minutes)
    remote = objects.make(store, "south_fields", "oak trestle", minute=ws.minutes)
    objects.change(store, remote, "broken", ws.minutes)
simlib.stood_beside(ws, "weaver", location="south_fields")
rows = object_work.candidates(ws, cid)
check("only real, visible local objects are candidates; reading them never binds them",
      {r["ref"] for r in rows} == {hoop.ref, sieve.ref} and all(r["incarnation"] == 0 for r in rows)
      and {r["ref"] for r in object_work.candidates(ws, "weaver")} == {remote.ref})
check("the creation mark does not hide an object's later broken condition",
      any("stave hoop" in line and "broken" in line for line in objects.lying_unmarked(store, here, ws.minutes)))
revision = store.revision()
with ws.operation("test", "a proposal") as op:
    terms = object_work.bind(ws, cid, hoop.ref, observed_revision=revision, observed_incarnation=0)
    check("only a broken, visible local target can be bound", terms and not object_work.bind(ws, cid, sieve.ref)
          and not object_work.bind(ws, cid, remote.ref) and not object_work.bind(ws, cid, hidden.ref))
    check("two proposals bind the same instance", terms == object_work.bind(ws, cid, hoop.ref))
check("terms keep the exact target identity and required transition", terms["incarnation"] > 0
      and (terms["target_ref"], terms["place"], terms["qualifying_actor"], terms["required_effect"],
           terms["required_before"], terms["required_after"]) == (hoop.ref, here, cid, "mended", "broken", "here"))
check("an eligible agreement cannot be taken by a different actor", object_work.eligible(ws, cid, terms)
      and not object_work.eligible(ws, "weaver", terms))


def play(words, changes, *, degree="success"):
    codes = {t.ref: t.code for t in targets.targets_for(ws, ws.acting).rows}
    stub.plan = [{"kind": "other", "summary": words}]
    stub.a_AgreementPlan = lambda request, args: {"actions": [{**stub.plan[0], "source": words, "purpose": "ordinary"}]}
    stub.act_ruling = {"sense": "cost", "works": "", "stakes": {"check": "dexterity", "hard": "fair"},
                       "fail": "time_lost", "changes": [{**ch, "target": codes[ch["target"]]} for ch in changes]}
    with patch.object(checks, "roll", return_value=(degree, 45)):
        ws.play(words)
    check("ordinary input commits: " + words, not ws.last_crash, ws.last_failure)
    return [row["object_effect"] for o in ws.line_ops for row in o.rows if "object_effect" in row]


repair = {"target": hoop.ref, "becomes": "mended"}
seen = []


def receive(scene, proof):
    check("proof is backed by its open operation's own applied row", object_work.applied(proof)
          and not object_work.applied(replace(proof, actor="weaver")))
    seen.append(proof)


from scenes import lodging_agreement

with patch.object(lodging_agreement, "settle_object", side_effect=receive):
    no = play("I try to reseat the hoop by hand.", [repair], degree="failure")
    check("a failed approach retains its actual costs and produces no repair proof",
          not no and not seen and ws.minutes > 600 and store.load_entity(hoop.ref).state == "broken")
    no = play("I first mend the intact sieve and use its binding to draw the hoop together.",
              [{"target": sieve.ref, "becomes": "mended"}, {**repair, "needs": [1]}])
    check("a failed prerequisite cannot supply a dependent repair", not no and not seen and store.load_entity(hoop.ref).state == "broken")
    no = play("I point out the hoop on the floor.", [{"target": hoop.ref, "becomes": "found"}])
    check("finding cannot count as mending a broken object", not seen and store.load_entity(hoop.ref).state == "broken")
    play("I tell the cooper the hoop should be sound now.", [{**repair, "because": "earlier"}])
    check("a claim relying on no earlier physical change cannot repair anything", not seen and store.load_entity(hoop.ref).state == "broken")
    with ws.operation("test", "carry the workpiece to the bench"):
        workpiece = store.load_entity(hoop.ref)
        objects.take(store, workpiece, cid, ws.minutes)
        objects.drop(store, workpiece, here, ws.minutes)
    check("taking and setting down a broken workpiece cannot repair it", object_work.eligible(ws, cid, terms))
    before = ws.minutes
    with patch("engine.world_improv.read_effect", return_value="force"):
        result = play("I draw the hoop together around a mandrel and reset the rivet.", [repair])
    check("a forceful repair does not tell this place or its residents the workpiece was broken",
          not any("reset the rivet" in m for m in store.load_place(here).marks)
          and not any("reset the rivet" in str(n) for n in (store.load_world_state() or {}).get("news", [])))
    check("a successful physical method alone supplies the actor, operation, instance and actual transition",
          len(seen) == 1 and result == [asdict(seen[0])] and seen[0].actor == cid and seen[0].place == here
          and seen[0].incarnation == terms["incarnation"] and seen[0].target_ref == hoop.ref
          and (seen[0].before, seen[0].effect, seen[0].after) == ("broken", "mended", "here") and seen[0].operation)
    check("the physical approach incurs exactly its ordinary turn time",
          ws.minutes == before + act.A["success_minutes"] + TIME_COST.get("other", 0))
    check("a saved proof is unusable in a later operation", seen and not object_work.applied(seen[0]))
    check("an intact hoop is no longer an eligible offer", not object_work.eligible(ws, cid, terms))
    check("inspection reads the applied change from the visible object",
          any("stave hoop" in line and "mended" in line for line in objects.lying_unmarked(store, here, ws.minutes)))

first = terms["incarnation"]
with ws.operation("test", "remove and replace"):
    original = store.load_entity(hoop.ref)
    objects.change(store, original, "destroyed", ws.minutes, "crushed")
    replacement = objects.make(store, here, "stave hoop", "spring steel", minute=ws.minutes)
    objects.change(store, replacement, "broken", ws.minutes)
check("a same-name replacement may reuse the ref but cannot satisfy the old terms",
      replacement.ref == hoop.ref and not object_work.eligible(ws, cid, terms))
with ws.operation("test", "new proposal"):
    check("an unbound first quote cannot bind a replacement after a stale read", not object_work.bind(
        ws, cid, replacement.ref, observed_revision=revision, observed_incarnation=0))
    new_terms = object_work.bind(ws, cid, replacement.ref)
check("a replacement receives a fresh persisted incarnation only when newly bound", new_terms["incarnation"] > first)
g.close()
g = simlib.campaign("object_work_c155", fresh=False)
ws, store = g.scene, g.store
check("reopening keeps the new instance and never revives the old terms", object_work.eligible(ws, cid, new_terms)
      and not object_work.eligible(ws, cid, terms))
with ws.operation("test", "time and fading"):
    objects.trim(store, here, ws.minutes + 1440 * int(objects.O["fade_days"]))
check("a faded target cannot satisfy its original agreement", not store.load_entity(hoop.ref)
      and not object_work.eligible(ws, cid, new_terms))
config.LODGING_AGREEMENTS = False
check("the independent switch hides the candidate surface", not object_work.candidates(ws, "weaver"))
g.close()


def agreed(target, issuer):
    with actor.bind(ws.actor):
        with ws.operation("action:talk", "offer an undertaking") as op:
            quote = lodging_agreement.quote(ws, ws.acting, issuer, "restore " + target.name, target_ref=target.ref)
        assert op.state == "committed" and quote, op.failure
        with ws.operation("action:talk", "take the undertaking") as op:
            row = lodging_agreement.decide(ws, ws.acting, issuer, quote.ref, quote.data["terms"]["version"], "accept")
        assert op.state == "committed" and row, op.failure
    return row


config.LODGING_AGREEMENTS = True
g = simlib.campaign("object_work_c155_inn", seed=8, minutes=600, location="tilted_plough")
ws, store = g.scene, g.store
ws.enter("tilted_plough")
cid, keeper = ws.acting, next(n.id for n in ws.present if n.role == "innkeeper")
with ws.operation("test", "gear at the inn"):
    basket = objects.make(store, "tilted_plough", "willow basket", "a tight weave", minute=ws.minutes)
    ladle = objects.make(store, "tilted_plough", "iron ladle", "a shallow bowl on a stem", minute=ws.minutes)
    for item in (basket, ladle):
        objects.change(store, item, "broken", ws.minutes)
first = agreed(basket, keeper)
second = agreed(ladle, keeper)
guest = ws.player_of(cid)
visitor = guest.model_copy(deep=True)
visitor.character.id = "weaver"
with ws.operation("test", "another guest"):
    store.save_player(visitor, "weaver")
ws.player = visitor
with store.character_rows("weaver"):
    result = play("I splice a fresh strip into the willow basket.", [{"target": basket.ref, "becomes": "mended"}])
    check("another player's genuine repair never earns the original worker's room",
          result and result[0]["actor"] == "weaver" and not ws.player_of("weaver").room and not store.load_player(cid).room
          and store.load_entity(first.ref).state == "active")
ws.player = guest
with ws.operation("test", "destroy the bound basket"):
    objects.change(store, store.load_entity(basket.ref), "destroyed", ws.minutes)
    replacement = objects.make(store, "tilted_plough", "willow basket", "a tight weave", minute=ws.minutes)
    objects.change(store, replacement, "broken", ws.minutes)
play("I thread a replacement withy into the willow basket.", [{"target": replacement.ref, "becomes": "mended"}])
check("destroying and mending a same-ref replacement cannot pay the old bargain",
      store.load_entity(first.ref).data["cause"] == "destroyed" and store.load_entity(first.ref).state == "released"
      and not store.load_player(cid).room)
before = ws.minutes
result = play("I close the ladle's gap with a rivet and peen it flat.", [{"target": ladle.ref, "becomes": "mended"}])
settled = store.load_entity(second.ref)
check("the authorized actor's applied repair grants the saved room exactly once, on the same operation",
      settled.state == "fulfilled" and result and settled.data["settlement"]["evidence"] == result[0]
      and settled.data["settlement"]["operation"] == result[0]["operation"]
      and ws.minutes == before + act.A["success_minutes"] + TIME_COST.get("other", 0))
deadline = store.load_player(cid).room_until
check("the room and actual object condition stand together", deadline > ws.minutes and store.load_entity(ladle.ref).state == "here")
g.close()
g = simlib.campaign("object_work_c155_inn", fresh=False)
ws, store = g.scene, g.store
check("the exact winning proof, booking and repaired object survive reopening",
      store.load_entity(second.ref).data["settlement"]["room_until"] == deadline == store.load_player(cid).room_until
      and objects.condition_of(store.load_entity(ladle.ref)) == "mended" and store.load_entity(first.ref).state == "released")
g.close()
sys.exit(bool(bad))
