"""A player's present help at a road stop belongs to the named person in need (c201)."""
import sys
from contextlib import closing
from unittest.mock import patch

sys.path.insert(0, ".")
import simlib
from engine import actions, roads
from ui.gui.handoff import AcceptedInput


stub = simlib.Stub("warrior", 23)
with simlib.install(stub), patch.dict(roads.R, kinds={"aid": 1}, hostile=0), closing(
        simlib.campaign("road_aid_c201", location="parth", seed=23)) as game:
    shown = simlib.quiet_console()
    ws = game.scene
    route = next(r for r in ws.world.roads.values()
                 if ws.world.travel_minutes(r.from_, r.to) >= 180)
    ws.enter(route.from_)
    assert ws.road_event([route.from_, route.to], route.from_, route.to,
                         ws.world.travel_minutes(route.from_, route.to), 0.5, "I walk on.", [], walked=120) == "stopped"
    who = ws.acting
    road = ws.player_of(who).road
    aid = road["aid"]
    aid["need"] = "Their broken cart has lost a wheel."
    road["hazard"] = dict(what="rockfall", tier="normal", behind=route.from_)
    ws.store.save_player(ws.player_of(who), who)
    name = aid["name"]
    person = next(n for n in ws.present if n.id == aid["who"])
    wrong_pronoun = "him" if person.gender == "female" else "her"
    initial = ws.player_of(who).character.coins
    stub.act_ruling = dict(sense="yes", works="The traveler thanks you.", changes=[])
    turns = [
        ("another", "I help the gatekeeper.", aid["who"], False),
        ("conditional", f"I help {name} if I am paid first.", aid["who"], False),
        ("incidental", "I whistle.", aid["who"], False),
        ("wrong_pronoun", f"I go to {name} and help {wrong_pronoun}.", aid["who"], False),
        ("wrong_need", f"I help {name} with their stone wall.", aid["who"], False),
        ("talk_about", f'I say, "I help {name}."', aid["who"], False),
        ("help", f"I help {name} with their broken cart.", aid["who"], True),
    ]
    for key, words, target, earned in turns:
        stub.plan = [dict(kind="other", target=target, summary="helps the person in need")]
        before = ws.minutes
        assert ws.store.input_outcomes.reserve(who, key, words) == "accepted"
        shown.clear()
        ws.play(AcceptedInput(words, key, words))
        player = ws.store.load_player(who)
        assert not ws.last_crash and bool(player.road["aid"].get("helped")) == earned, (key, player.road, shown)
        assert (player.character.coins > initial) == earned, (key, player.character.coins, shown)
        assert not player.road["hazard"].get("dealt"), (key, player.road, shown)
        if earned:
            assert ws.minutes - before == actions.TIME_COST["other"]
    assert not player.road["hazard"].get("dealt")
    paid = player.character.coins
    game.reopen(opening=False)
    ws = game.scene
    assert ws.store.input_outcomes.reserve(who, "help", words) == "duplicate"
    ws.play(AcceptedInput(words, "help", words))
    player = ws.store.load_player(who)
    assert player.character.coins == paid and player.road["aid"]["helped"] and not player.road["hazard"].get("dealt")
    ws.leave_road(route.from_)
    ws.enter(route.from_)
    assert ws.road_event([route.from_, route.to], route.from_, route.to, ws.world.travel_minutes(route.from_, route.to),
                         0.5, "I walk on.", [], walked=120) == "stopped"
    aid = ws.player_of(who).road["aid"]
    words = f"I lend {aid['name']} a hand."
    stub.plan = [dict(kind="other", target=aid["who"])]
    assert ws.store.input_outcomes.reserve(who, "hand", words) == "accepted"
    ws.play(AcceptedInput(words, "hand", words))
    assert ws.store.load_player(who).road["aid"]["helped"]
print("PASS road aid comes from an explicit deed for the reachable beneficiary, once")
