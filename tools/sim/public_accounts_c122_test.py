"""(c122) Public accounts keep a deed on one name through changes of clothing and legal settlement."""
from contextlib import closing
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import simlib
from core.models import Passive, PowerTier, PublicPersona
from engine import ambient, items, law, moments, public_identity, pulse, regard, standing
from npc.models import NPC

simlib.install(simlib.Stub("ranger", 122))
with closing(simlib.campaign("persona_accounts_c122", cls="ranger", seed=122, location="trading_square")) as game:
    state = game.scene.player_of(game.scene.acting)
    owner, alias, town = game.scene.acting, public_identity.alias_ref(game.scene.acting), "parth"
    def search_index():
        return game.store._db.execute("SELECT 1 FROM sqlite_master WHERE name='players_with_warrants'").fetchone()

    assert not search_index(), "opening an ordinary save changed its schema"
    state.public_persona = PublicPersona(name="Green Knight", disguise="warded_hood")
    hood = items.make("warded_hood", "common", 1)
    state.character.equipment["head"] = hood
    standing.add(state, town, "merchants", 12, 1, subject=alias)
    assert standing.value(state, town, "merchants", 1, subject=owner) == 0
    assert standing.value(state, town, "merchants", 1, subject=alias) == 12
    law.add_heat(state, town, 50, 1, subject=alias)
    case = law.case_id(state, town, alias)
    assert case and law.current_heat(state, town, 1, subject=owner) == 0
    assert law.current_heat(state, town, 1, subject=alias) == 50
    plain_guard = NPC(id="porter", name="Porter", role="guard", people="human", location=state.location)
    state.character.equipment.pop("head")
    assert list(law.charges(state, owner, plain_guard, town, 31)) == []
    assert law.current_heat(state, town, 31, alias) == 0
    game.store.meta.minutes += 30 * 1440
    game.store.save_player(state, owner)
    assert search_index(), "the first written warrant should index the town's search"
    watch_lines = next(rule["lines"] for rule in ambient.A["rules"] if rule["id"] == "watch_out")
    def town_searches(person, location):
        return any(line in watch_lines for line in ambient.lines(game.store, game.world, location, game.scene.minutes,
                                                                person, person.character.id))

    assert town_searches(state, state.location), "the watch stopped its town search when the disguise came off"
    assert any((moments.choose(game.scene, random.Random(seed), 3) or {}).get("id") == "searching" for seed in range(100))
    assert law.notice_for(state, owner, town, 31, alias)["fine"] == law.fine(50)
    state.character.equipment["head"] = hood
    assert list(law.charges(state, owner, plain_guard, town, 31)) == [(alias, "confront")]
    assert law.case_id(state, town, alias) == case
    other = state.model_copy(deep=True)
    other.character.id = "another_player"
    other.heat.clear()
    other.standing.clear()
    assert public_identity.display_name(other, other.character.id, public_identity.alias_ref(other.character.id)) == "Green Knight"
    assert list(law.charges(other, other.character.id, plain_guard, town, 31)) == []
    assert not law.notice_for(other, other.character.id, town, 31, alias)
    assert town_searches(other, other.location) and not town_searches(other, "willowmead")
    game.store._db.execute("DROP INDEX players_with_warrants")
    assert town_searches(other, other.location) and not search_index(), "an unindexed, older warrant still drives the search"
    nobody = Passive(id="nobody", name="Nobody", description="Unknown", tier=PowerTier.LIGHT, mechanic="nobody", value=1)
    state.character.passives.append(nobody)
    game.store.save_player(state, owner)
    assert not town_searches(state, state.location) and not town_searches(other, other.location)
    state.character.passives.remove(nobody)
    game.store.save_player(state, owner)
    assert town_searches(other, other.location)
    story = standing.report(game.store, game.world, state, "contract_done", town, "Parth", state.character.name,
                            1440, 1, seed=122, actor_id=owner)
    assert story["deed"]["subject"] == alias and story["deed"]["who"] == "Green Knight"
    nearby = "willowmead"
    arrival = 1440 + pulse.travel_delay(game.world, town, nearby)
    assert standing.arrivals(game.store, game.world, other, nearby, arrival, arrival // 1440, actor_id=other.character.id) == []
    assert not other.standing
    assert standing.arrivals(game.store, game.world, state, nearby, arrival, arrival // 1440, actor_id=owner)
    assert standing.value(state, nearby, "guild", 3, subject=alias) > 0
    assert standing.value(state, nearby, "guild", 3, subject=owner) == 0
    law.close_case(state, town, 31, alias)
    game.store.save_player(state, owner)
    assert not town_searches(other, other.location), "the public search outlived settlement"
    assert not law.case_id(state, town, alias)
    assert not law.notice_for(state, owner, town, 31, alias)
    law.add_heat(state, town, 15, 31, subject=alias)
    assert law.case_id(state, town, alias) > case
with closing(simlib.campaign("rumor_accounts_c122", cls="ranger", seed=411, location="trading_square")) as game:
    scene = game.scene
    owner = scene.acting
    state = scene.player_of(owner)
    state.public_persona = PublicPersona(name="Lark", disguise="warded_hood")
    hood = items.make("warded_hood", "common", 1)
    state.character.equipment["head"] = hood
    alias = public_identity.alias_ref(owner)
    other = state.model_copy(deep=True)
    other.character.id = "second_rogue"
    other.public_persona = None
    town, nearby = scene.standing_town(), "willowmead"
    for i in range(100):
        story = standing.report(game.store, game.world, state, "contract_done", town, "Parth", "", scene.minutes - 100 + i, 1,
                                seed=i, actor_id=owner)
        if story["deed"]["twisted"]:
            break
    assert story["deed"]["twisted"]
    rumor = story["deed"]["id"]
    assert rumor in [item["deed"]["id"] for item in scene.rumor_items()]
    state.character.equipment.pop("head")
    assert rumor not in [item["deed"]["id"] for item in scene.rumor_items()], "plain clothes expose the masked rumor as one's own"
    arrival = scene.minutes + pulse.travel_delay(game.world, town, nearby)
    standing.arrivals(game.store, game.world, state, nearby, arrival, 1, actor_id=owner)
    before = standing.value(state, nearby, "guild", 1, alias)
    adjustment = state.standing_seen[rumor][nearby]["guild:x"]
    assert adjustment
    assert not standing.correct(game.store, other, rumor, arrival, actor_id=other.character.id)
    assert not standing.correct(game.store, other, rumor, arrival, actor_id=owner)
    assert not standing.correct(game.store, state, rumor, arrival, actor_id=owner)
    assert next(e for e in game.store.load_world_state()["news"] if e["deed"]["id"] == rumor)["deed"]["twisted"]
    assert standing.value(state, nearby, "guild", 1, alias) == before
    state.character.equipment["head"] = hood
    assert rumor in [item["deed"]["id"] for item in scene.rumor_items()]
    assert standing.correct(game.store, state, rumor, arrival, actor_id=owner)
    assert abs(standing.value(state, nearby, "guild", 1, alias) - (before-adjustment)) < 0.011
    assert standing.value(state, nearby, "guild", 1, owner) == 0
    assert not standing.correct(game.store, state, rumor, arrival, actor_id=owner)
    ordinary = standing.report(game.store, game.world, other, "contract_done", town, "Parth", "Robin", scene.minutes, 1,
                              actor_id=other.character.id)
    assert ordinary["deed"]["actor"] == ordinary["deed"]["subject"] == other.character.id
    assert ordinary["deed"]["who"] == "Robin"
    state.character.equipment.pop("head")
    mistaken = standing.report(game.store, game.world, state, "contract_done", town, "Parth", "Cobbler",
                               scene.minutes, 1, actor_id=owner)
    assert mistaken["deed"]["who"] == "Cobbler" and mistaken["deed"]["subject"] == owner
    witness = NPC(id="potter", name="Potter", role="merchant", people="human", location=state.location)
    scene.standing_report("theft", [witness], "bread")
    unsigned = game.store.load_world_state()["news"][-1]
    assert not unsigned["deed"]["who"] and state.character.name not in unsigned["deed"]["true"]
    regard.own(witness, owner).knows_as = "Robin"
    scene.standing_report("theft", [witness], "bread")
    signed = game.store.load_world_state()["news"][-1]
    assert signed["deed"]["who"] == "Robin" and state.character.name not in signed["deed"]["true"]
    standing.arrivals(game.store, game.world, state, nearby, arrival, 1, actor_id=owner)
    assert ordinary["deed"]["id"] not in state.standing_seen
    legacy = standing.report(game.store, game.world, state.model_copy(update={"public_persona": None}), "contract_done",
                             town, "Parth", "First adventurer", scene.minutes + 1, 1, actor_id=owner)
    assert "actor" not in legacy["deed"] and "subject" not in legacy["deed"]
    assert not standing.arrivals(game.store, game.world, other, nearby, arrival + 2, 1, actor_id=owner)
    standing.arrivals(game.store, game.world, other, nearby, arrival + 2, 1)
    assert ordinary["deed"]["id"] in other.standing_seen and legacy["deed"]["id"] not in other.standing_seen
print("PASS independent public books, dormant warrants and rumor ownership through correction and travel")

