"""(c202) A spell at a quest site questions only the body its caster selected."""
import sys
from contextlib import closing

sys.path.insert(0, ".")
import simlib
from core.models import Ability
from engine import actor, arcs, clock, field, pools, quests
from llm.contracts import ActionIntent
from ui import console


SPELL = Ability(id="last_echo", name="Last Echo", description="You can question the dead.",
                effect="utility", tier="light", reach="extended", resource="mana",
                context="out_of_combat", field_use="speak_corpse", cost=4, cooldown=0)
CLUE = "The seals were taken to the guild house."


def setup_site(game, ws):
    player = ws.player_of(ws.acting)
    player.character.actives = [SPELL]
    player.character.prepared = [SPELL.id]
    player.character.mana = pools.maximum(player.character, "mana")
    quest = quests._quest("missing", "F", "The lost seals", ws.minutes, template="smuggling_ring", arc="seals")
    arc = arcs.build(game.world, game.store, quest, "guild_house", 1, "simple", "fixture", ws.minutes, 19)
    arc["id"] = "seals"
    node, following = arc["nodes"]
    node.update(kind="site", place=player.location, status="active", body_seen=True)
    following["place"] = "guild_house"
    arc["story"] = {"hook_title": quest["title"], "title": quest["title"],
                    "nodes": [{"id": node["id"], "clue": CLUE}, {"id": following["id"], "clue": ""}]}
    game.store.meta.seed = next(s for s in range(100) if arcs.site_body(s, arc, node))
    game.store.save_meta()
    game.store.save_arcs({"arcs": [arc], "last_end": -10**9})
    player.quests.append(quest)
    game.store.save_player(player)
    return f"quest-site:{arc['id']}:{node['id']}"


def run():
    with simlib.install(simlib.Stub("mage", 202)), closing(simlib.campaign(
            "quest_body_c202", cls="mage", location="parth")) as game:
        ws = game.scene
        simlib.quiet_console()
        passages = []
        ws.narrate = lambda facts, words="": passages.append((facts, words))
        key = setup_site(game, ws)
        player = ws.player_of(ws.acting)
        place = game.store.load_place(player.location)
        place.bodies = [dict(creature="wolf", name="Grey Wolf", level=1, minute=ws.minutes, asked=False)]
        game.store.save_place(place)

        def cast(words, item, target="", ability=SPELL.id):
            ws.on_ability(ActionIntent(kind="ability", ability=ability, item=item, target=target), words)

        def status():
            node = game.store.load_arcs()["arcs"][0]["nodes"][0]
            return (ws.minutes, pools.current(player.character, "mana"), ws.field_ready_in(SPELL),
                    player.character.coins, node["status"], node["attempts"],
                    game.store.load_place(player.location).bodies[0]["asked"])

        initial = status()
        cast("I use Last Echo on the dead ferryman.", "the dead ferryman", key)
        assert status() == initial, "naming an absent person must not spend on either local body"
        cast("I use Last Echo on the body.", "the body", key)
        assert status() == initial, "a bare body reference cannot choose between two"
        cast("I use Last Echo on the dead wolf.", "the dead wolf", key)
        assert status() == initial, "the offered site target contradicts the named animal"
        cast("I use Last Echo on the quest site body.", "quest site body", key.replace("seals", "other"))
        assert status() == initial, "a stale quest body must not fall through to ordinary remains"
        outsider = player.model_copy(deep=True)
        outsider.character.id = "vera"
        outsider.quests = []
        game.store.save_player(outsider, "vera")
        other = game.session.scene(game.catalog, game.store.load_player("vera"), out=console.channel())
        with game.store.character_rows("vera"), actor.bind(other.actor):
            other.narrate = lambda *args: None
            other.on_ability(ActionIntent(kind="ability", ability=SPELL.id, target=key, item="quest site body"),
                             "I use Last Echo on the quest site body.")
            assert other.field_ready_in(SPELL) == 0 and other.player_of("vera").character.mana == initial[1]
        assert status() == initial, "another character cannot claim the lead by reusing its key"
        cast("I use Borrowed Voice on the quest site body.", "quest site body", key, "borrowed_voice")
        assert status() == initial
        player.character.prepared.clear()
        player.character.book_seen = [SPELL.id]
        cast("I use Last Echo on the quest site body.", "quest site body", key)
        assert status() == initial, "keeping a spell in the book does not bring it on the walk"
        player.character.prepared.append(SPELL.id)
        player.character.mana = 0
        drained = status()
        cast("I use Last Echo on the quest site body.", "quest site body", key)
        assert status() == drained, "an exhausted mage cannot claim the clue"
        player.character.mana = initial[1]
        cast("I use Last Echo on the Grey Wolf.", "Grey Wolf")
        after_wolf = status()
        assert after_wolf[-1] and after_wolf[4:6] == ("active", 0) and after_wolf[2] > 0
        assert "grey wolf" in passages[-1][0] and CLUE not in passages[-1][0]
        cast("I use Last Echo on the body.", "the body", key)
        assert status() == after_wolf, "a cooldown must protect the untouched site"
        ws.advance(after_wolf[2])
        player.character.mana = initial[1]
        before_site = status()
        cast("I use Last Echo on the body.", "the body", key)
        assert status() == before_site, "an already questioned body is still physically there"
        cast("I use Last Echo on the body at the quest site.", "the body at the quest site", key)
        after_site = status()
        assert after_site[4:6] == ("done", 0) and after_site[3] > before_site[3]
        assert after_site[0] - before_site[0] == clock.OTHER_MINUTES + field.F["speak_corpse"]["minutes"]
        assert after_site[2] == field.cooldown_minutes(SPELL)
        assert before_site[1] - after_site[1] == initial[1] - after_wolf[1] > 0
        assert CLUE in passages[-1][0] and passages[-1][1] == "I use Last Echo on the body at the quest site."
        ws.advance(after_site[2])
        final = status()
        cast("I use Last Echo on the body.", "the body", key)
        assert status() == final, "replaying a settled site cannot collect another clue or fee"
    print("PASS independent corpse selection, preparation, payment, cooldown and single delivered clue")


def cast_authority():
    cases = [
        ("Could Last Echo tell me anything if I questioned the body?", "the body", False, "site", None),
        ("I use Last Echo on the dead wolf beside the body at the quest site.",
         "the body at the quest site", True, "site", None),
        ("I ask Tessa to use Last Echo on the quest site body.", "quest site body", False, "site", None),
        ("I cast Last Echo on the quest site body only if the healer approves.", "quest site body", False, "site", None),
        ("I use Last Echo on the dead wolf beside the body at the quest site.", "the dead wolf", True, "wolf", "wolf"),
        ("With Last Echo, I question the body at the quest site.", "the body at the quest site", True, "site", "site"),
    ]
    problems = []
    for idx, (words, item, has_wolf, proposed, expected) in enumerate(cases):
        with simlib.install(simlib.Stub("mage", 202)), closing(simlib.campaign(
                f"cast_authority_c202_{idx}", cls="mage", location="parth")) as game:
            ws = game.scene
            simlib.quiet_console()
            ws.narrate = lambda *args: None
            key = setup_site(game, ws)
            me = ws.player_of(ws.acting)
            if has_wolf:
                place = game.store.load_place(me.location)
                place.bodies = [dict(creature="wolf", name="Grey Wolf", level=1, minute=ws.minutes, asked=False)]
                game.store.save_place(place)
            before = (ws.minutes, me.character.mana, me.character.coins, ws.field_ready_in(SPELL))
            intent = ActionIntent(kind="ability", ability=SPELL.id, item=item, target=key if proposed == "site" else "")
            with actor.input_origin(ws.actor, words):
                ws.on_ability(intent, words)
            site = game.store.load_arcs()["arcs"][0]["nodes"][0]["clue_given"]
            wolf = any(b["asked"] for b in game.store.load_place(me.location).bodies)
            changed = before != (ws.minutes, me.character.mana, me.character.coins, ws.field_ready_in(SPELL))
            if (site, wolf, changed) != (expected == "site", expected == "wolf", bool(expected)):
                problems.append((words, proposed, expected, site, wolf, changed))
    assert not problems, problems
    print("PASS who casts now and which body receives it are independently backed by the source")


def typed_cast():
    name = "quest_body_typed_c202"
    reader = simlib.Stub("mage", 202)
    with simlib.install(reader):
        with closing(simlib.campaign(name, cls="mage", location="parth")) as game:
            ws = game.scene
            shown = simlib.quiet_console()
            key = setup_site(game, ws)
            reader.plan = [dict(kind="ability", ability=SPELL.id, target=key, item="the body")]
            ws.play("I cast Last Echo to question the body.")
            assert ws.stood and not ws.last_crash, ws.last_failure
            assert any(CLUE in words for _, words in shown), shown
        with closing(simlib.campaign(name, fresh=False)) as reopened:
            ws = reopened.scene
            node = ws.arc_data()["arcs"][0]["nodes"][0]
            assert node["status"] == "done" and node["clue_given"] and node["attempts"] == 0
            assert ws.field_ready_in(SPELL) > 0
    print("PASS ordinary typed cast with supplied reading, visible lead and saved cooldown")


if __name__ == "__main__":
    cast_authority()
    run()
    typed_cast()
