"""(c100) An improvised act reuses a person here, cannot summon someone known elsewhere, and can introduce a stranger."""
import sys

sys.path.insert(0, ".")
import simlib
from engine import ledger, regard, ruling, routines, targets
from llm.contracts import Ruling
from npc.models import NPC

stub = simlib.Stub("warrior", 7)
simlib.install(stub)
simlib.quiet_console()
routines.away = lambda *args: False
game = simlib.campaign("person_need_c100", seed=7, location="tilted_plough", minutes=60)
ws = game.scene
place = ws.player_of(ws.acting).location
present = NPC(id="tessa_reed", name="Tessa Reed", epithet="the flax spinner", people="human", role="farmer", location=place)
away = NPC(id="osric_bell", name="Osric Bell", epithet="the limping weaver", people="human", role="farmer", location="parth")
double = NPC(id="nella_wick", name="Nella Wick", epithet="the osric", people="human", role="merchant", location=place)
twins = [NPC(id="alwen_" + family.lower(), name="Alwen " + family, epithet=epithet,
             people="human", role="farmer", location=place)
         for family, epithet in (("Dale", "the tall herder"), ("Marsh", "the quiet drover"))]
locals_here = [present, double, *twins]
for npc in [*locals_here, away]:
    regard.meet(npc, ws.acting, ws.minutes).name_known = True
    game.store.save_npc(npc)
site = game.store.load_place(place)
site.residents = [npc.id for npc in locals_here]
game.store.save_place(site)
ws.residents = locals_here
ws.refresh_present()


def person(name):
    return {"kind": "person", "name": name, "role": "farmer", "what": "a worker with a basket"}


def attempt(line, needs, changes=()):
    stub.plan = [{"kind": "other", "summary": line}]
    stub.act_ruling = {"sense": "yes", "works": "The basket changes hands.", "needs": needs, "changes": list(changes)}
    ws.turn(line)


def ids():
    return set(game.store.list_npcs())


def rejected(line, need_name):
    before = ids()
    deeds = [row for row in game.store.load_world_state().get("deeds", []) if row["kind"] == "acted"]
    target = next(t.code for t in targets.targets_for(ws, ws.acting).rows if t.ref == present.id)
    attempt(line, [person(need_name)], [{"n": 1, "target": target, "becomes": "warmer"}])
    rows = ledger.last()
    assert any(row["kind"] == "refused" for row in rows), (need_name, rows)
    assert not any(row["kind"] in ("made", "changed") for row in rows), (need_name, rows)
    assert [row for row in game.store.load_world_state().get("deeds", []) if row["kind"] == "acted"] == deeds, need_name
    assert ids() == before and regard.of(game.store.load_npc(present.id), ws.acting).trust == after_help, need_name


initial = ids()
trust = regard.of(present, ws.acting).trust
p = next(t.code for t in targets.targets_for(ws, ws.acting).rows if t.ref == present.id)
attempt("I steady Tessa Reed's basket.", [person("Tessa Reed")], [{"n": 1, "target": p, "becomes": "warmer"}])
assert ids() == initial, "The ruling created a double of a present townsperson"
after_help = regard.of(game.store.load_npc(present.id), ws.acting).trust
assert after_help > trust
assert ruling.appeared_today(ws, ws.acting) == 0

rejected("I pass Osric Bell the basket.", "Osric Bell")
rejected("I steady my old friend Osric Bell's basket.", "my old friend Osric Bell")
rejected("I lift the basket for Osric Bell, the farmer.", "Osric Bell, the farmer")
rejected("I take hold of Osric's basket.", "Osric")
rejected("I steady Alwen's basket.", "Alwen")
assert game.store.load_npc(away.id).location == "parth" and ruling.appeared_today(ws, ws.acting) == 0

other = simlib.stood_beside(ws, "second", party=[{"id": "ally_osric", "npc": away.id, "name": away.name},
                                                {"id": "recruited_piper", "name": "Willa Piper"}])
for member in other.party:
    ask = Ruling(sense="yes", needs=[person(member["name"])])
    verdict = ruling.verdict(ws, "second", ask)
    assert verdict["ok"] and not verdict["needs"], member["name"]
    member["held_at"] = place
    assert not ruling.verdict(ws, "second", ask)["ok"], member["name"]
del ws.player_of

attempt("I beckon a dyer with blue sleeves.", [person("a blue-sleeved dyer")])
new_ids = ids() - initial
assert len(new_ids) == 1 and ruling.appeared_today(ws, ws.acting) == 1
stranger_id = new_ids.pop()
assert stranger_id in game.store.load_place(place).residents

before_relative = ids()
attempt("I beckon a potter and a fishmonger.", [person("a travelling potter"), person("a visiting fishmonger")])
assert ids() == before_relative and ruling.appeared_today(ws, ws.acting) == 1
assert any(row["kind"] == "refused" for row in ledger.last())
attempt("I offer to steady Osric Bell's sister's basket.", [person("Osric Bell's sister")])
assert len(ids() - before_relative) == 1 and ruling.appeared_today(ws, ws.acting) == 2
assert game.store.load_npc(away.id).location == "parth"
ws = game.reopen(opening=False)
ws.enter(place)
before_repeat = ids()
attempt("I hold out the basket to the same dyer.", [person("The Blue-Sleeved Dyer")])
assert ids() == before_repeat and stranger_id in game.store.load_place(place).residents, (ids() - before_repeat, ws.present)
game.close()
print("PASS c100 person needs through play and reload")
