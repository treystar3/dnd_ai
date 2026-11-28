"""(c103) A talk read on the way into a place belongs to its actual listener after arrival."""
import sys

sys.path.insert(0, ".")
import simlib
from engine import regard, routines
from npc import life

stub = simlib.Stub("warrior", 7)
simlib.install(stub)
shown = simlib.quiet_console()
routines.away = lambda *args: False
game = simlib.campaign("arrival_listener_c103", seed=7, location="parth", minutes=90)
ws = game.scene


def arrive(place, target, line, words):
    stub.plan = [{"kind": "move", "destination": place, "summary": "walk to " + ws.world.places[place].name},
                 {"kind": "talk", "target": target, "summary": "ask a question", "speech": words}]
    assert ws.turn(line), (line, ws.last_failure)


ws.enter("parth")
origin = next(n for n in ws.present if n.role == "smith")
regard.meet(origin, ws.acting, ws.minutes).name_known = True
game.store.save_npc(origin)
arrive("guild_house", origin.id, "I walk into the guild house and ask the clerk about the road.", "How is the road?")
assert ws.player_of(ws.acting).location == "guild_house", [o.kind for o in ws.line_ops]
assert "action:go" not in [op.kind for op in ws.line_ops]
clerk = next(n for n in ws.present if n.role == "guild_clerk")
assert ws.partner and ws.partner.id == clerk.id
ws = game.reopen()
assert ws.player_of(ws.acting).location == "guild_house" and ws.partner and ws.partner.id == clerk.id

arrive("tilted_plough", "", "I go to the Tilted Plough and ask the cook about supper.", "What is for supper?")
assert ws.player_of(ws.acting).location == "tilted_plough" and ws.partner and ws.partner.role == "cook"

arrive("guild_house", ws.partner.id, "I stride into the guild house, rap on the desk, and ask how to sign up.", "How do I sign up?")
assert ws.player_of(ws.acting).location == "guild_house" and ws.partner and ws.partner.id == clerk.id, (
    ws.player_of(ws.acting).location, [o.kind for o in ws.line_ops], [s.model_dump(exclude_defaults=True) for s in ws.line_plan])

stub.plan = [{"kind": "talk", "target": origin.id, "speech": "What iron do you use?", "summary": "ask the smith about iron"}]
assert ws.turn(f"I ask {origin.name} what iron they use.")
assert ws.player_of(ws.acting).location == "parth" and ws.last_spoken == origin.id
assert ws.turn("What iron do you use?") and ws.partner and ws.partner.id == origin.id

arrive("guild_house", origin.id, f"I enter the guild house and ask about {origin.name}.", f"Do you know {origin.name}?")
assert ws.partner and ws.partner.id == clerk.id

ws.enter("parth")
before = stub.calls.get("NPCReply", 0)
arrive("guild_house", origin.id, "I enter the guild house and ask the cook about supper.", "What is for supper?")
assert ws.player_of(ws.acting).location == "guild_house" and stub.calls.get("NPCReply", 0) == before
assert ws.pending_clarify

ws.enter("parth")
clerk = game.store.load_npc(clerk.id)
clerk.away_until = ws.minutes + 360
game.store.save_npc(clerk)
before = stub.calls.get("NPCReply", 0)
arrive("guild_house", origin.id, "I go to the guild house and ask the clerk about the board.", "What is on the board?")
assert ws.player_of(ws.acting).location == "guild_house" and stub.calls.get("NPCReply", 0) == before
assert any("stepped away" in str(line) for _, line in shown)

ws.enter("parth")
guards = life.populate_place(game.store, ws.world, "watch_tower", ws.catalog)
known_guard = next(n for n in guards if n.role == "guard")
regard.meet(known_guard, ws.acting, ws.minutes).name_known = True
game.store.save_npc(known_guard)
before = stub.calls.get("NPCReply", 0)
arrive("watch_tower", origin.id, "I head to the watch tower and ask the guard about the patrol.", "When is the next patrol?")
assert ws.player_of(ws.acting).location == "watch_tower" and stub.calls.get("NPCReply", 0) == before
assert ws.pending_clarify, [n.id for n in ws.present]
stub.plan = [{"kind": "talk", "target": known_guard.id, "summary": "ask about the patrol", "speech": "When is the next patrol?"}]
assert ws.turn(f"{known_guard.name}, the guard I know.")
assert not ws.pending_clarify and ws.partner and ws.partner.id == known_guard.id
assert ws.player_of(ws.acting).location == "watch_tower" and "action:go" not in [op.kind for op in ws.line_ops]
game.close()
print("PASS c103 destination listeners through play and reload")
