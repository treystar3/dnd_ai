"""(c106) A character choosing their own first work can find a local request and a paid expedition at the hall."""
import sys

sys.path.insert(0, ".")
import simlib
from engine import mentor, money, obligations, quests
from ui import console

stub = simlib.Stub("warrior", 7)
simlib.install(stub)
shown = simlib.quiet_console()
panels = []
console.put("panel", lambda name, data: panels.append((name, data)) or True)


def board(scene):
    scene.play("#board")
    return next(data for name, data in reversed(panels) if name == "board")


def check_outing(seed, hall, skipped):
    game = simlib.campaign(f"first_outing_c106_{seed}", seed=seed, location=hall, minutes=60)
    ws = game.scene
    me = ws.player_of(ws.acting)
    me.mentor = {"stage": "done", **({"skipped": True} if skipped else {})}
    me.character.coins = 1000
    if not skipped:
        me.guild_rank = "F"
        lesson = mentor.make_contract(ws.minutes)
        lesson["progress"] = lesson["count"]
        me.quests.append(lesson)
    game.store.save_player(me)
    ws.enter(hall)
    if skipped:
        ws.play("#boardjoin")
    else:
        stub.plan = [{"kind": "talk", "target": ws.clerk_here().id, "speech": "I hand in my contract."}]
        ws.play("I hand in my contract to the clerk.")
        assert not me.quests and me.guild_done.get("F") == 1
    choices = board(ws)
    assert choices["requests"], ("The independent board has no attainable local request", me.mentor, ws.stood, ws.last_failure,
                                 choices["clerk"], choices["rank"], shown[-3:])
    local = choices["requests"][0]
    request = ws.request_of(next(n for n in ws.present if n.id == local["npc"]))
    assert not request["guild"] and request["place"] != hall
    assert quests._town(ws.world, request["place"]) == quests._town(ws.world, hall)
    available = {q["id"]: q for q in ws.ensure_board()}
    trips = [p for p in choices["postings"] if p["ok"] and available[p["id"]]["kind"] == "bounty" and p.get("trip")]
    assert trips, "No reachable expedition exposes its stakes on the board"
    trip = trips[0]
    quarry = available[trip["id"]]
    assert quarry["coins"] > request["coins"] and local["reward"] == money.fmt(request["coins"])
    assert ws.world.path(hall, quarry["place"]) and quarry["creature"] in ws.world.bestiary
    assert not me.quests and not me.party
    shown.clear()
    console.put("panel", lambda name, data: False)
    ws.play("#board")
    assert any(local["title"] in str(text) and local["reward"] in str(text) for _, text in shown)
    assert any(trip["title"] in str(text) and trip["trip"] in str(text) for _, text in shown)
    console.put("panel", lambda name, data: panels.append((name, data)) or True)
    if skipped and hall == "guild_house":
        number = len(choices["postings"]) + 1
        stub.plan = [{"kind": "accept_quest", "item": str(number)}]
        ws.play(f"I take number {number}.")
        assert [q["id"] for q in me.quests] == [request["id"]], me.quests
    elif skipped:
        ws.play(f"#boardrequest {local['npc']}")
        assert [q["id"] for q in me.quests] == [request["id"]]
    else:
        hire = next(h for h in choices["hires"] if h["ok"])
        ws.play(f"#boardhire {hire['id']}")
        ws.play(f"#boardaccept {trip['id']}")
        assert [q["id"] for q in me.quests] == [trip["id"]]
        assert any(m["name"] == hire["name"] for m in me.party)
    ws = game.reopen()
    kept = ws.player_of(ws.acting)
    assert len(kept.quests) == 1 and obligations.find(game.store, kept.quests[0]["id"])
    again = board(ws)
    assert not (skipped and any(r["npc"] == local["npc"] for r in again["requests"]))
    assert not (not skipped and any(p["id"] == trip["id"] for p in again["postings"]))
    if skipped:
        start_coins = kept.character.coins
        ws.play(f"#goto {request['place']}")
        assert kept.location == request["place"]
        person = next(n for n in ws.present if n.role == request["to_role"])
        stub.plan = [{"kind": "give", "target": person.id, "item": request["item"]}]
        ws.play(f"I give the {request['item']} to the {person.role.replace('_', ' ')}.")
        assert kept.quests[0]["progress"] == 1
        ws.play(f"#goto {hall}")
        stub.plan = [{"kind": "talk", "target": local["npc"], "speech": "I collect my pay."}]
        ws.play("I collect my pay from the guild clerk.")
        assert not kept.quests and kept.character.coins == start_coins + request["coins"]
        assert not kept.guild_done
        saved = game.reopen(opening=False).player_of(ws.acting)
        assert not saved.quests and saved.character.coins == kept.character.coins
    game.close()


g = simlib.campaign("first_outing_remote_c106", seed=7, location="parth", minutes=120)
w = g.scene
me = w.player_of(w.acting)
me.mentor = {"stage": "done", "skipped": True}
g.store.save_player(me)
w.enter("parth")
before = [(r["n"], r["id"]) for r in board(w)["postings"]]
w.play("#goto guild_house")
assert before and before == [(r["n"], r["id"]) for r in board(w)["postings"]], "town and clerk should show the same numbered guild postings"
g.close()

check_outing(7, "guild_house", True)
check_outing(17, "guild_house", False)
check_outing(37, "riverhaven_guild", True)
print("PASS c106 independent outings through the board and a reopened save")
