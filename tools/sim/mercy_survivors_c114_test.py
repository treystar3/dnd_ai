"""(c114) An unconscious individual can be found, healed, and wakes at the same hour after reload."""
from contextlib import closing
from pathlib import Path
import sys
from unittest.mock import Mock

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import simlib
import config
from core.models import Ability, Passive
from engine import combat, events, inventory, pools, quarry_evidence
from llm.contracts import ActionIntent
from npc.models import NPC


def run():
    from engine import mercy
    reader = simlib.Stub("ranger", 114)
    simlib.install(reader)
    config.AUDIT_ENABLED = True
    simlib.quiet_console()
    with closing(simlib.campaign("mercy_survivors", cls="ranger", seed=114, location="greywood")) as game:
        ws = game.scene
        actor = ws.acting
        state = ws.player_of(actor)
        state.character.passives.append(Passive(id="track", name="Track", description="", tier="light", mechanic="know_your_quarry"))
        mend = Ability(id="first_aid", name="Mend", description="Heals a wound.", effect="healing", tier="light", reach="extended",
                       context="both", resource="mana", cost=5, cooldown=0)
        state.character.actives = [mend]
        state.character.prepared = [mend.id]
        ws.store.save_player(state, actor)
        npc = NPC(id="scout", name="Vanya", people="human", role="guard", location=state.location, epithet="the scout")
        game.store.save_npc(npc)
        wolf = combat.fighter_from_creature(game.world.bestiary["wolf"], 1, "normal", "enemy1")
        guard = combat.fighter_from_creature(game.world.bestiary["bandit"], 1, "normal", "enemy2")
        quarry_evidence.encountered(ws, actor, [wolf])
        guard.quarry_ref = "npc:" + npc.id
        fight = combat.Combat(fighters=[wolf, guard], round=15, place=state.location, serial="mercy_survivors")
        wolf, guard = fight.fighters
        for foe in fight.fighters:
            foe.hp, foe.unconscious_round = 1, 11
        start = ws.minutes
        mercy.remember(ws, actor, fight)
        quarry_evidence.after_fight(ws, actor, fight.fighters, fight)
        assert set(mercy.here(ws, actor)) == {wolf.quarry_ref, guard.quarry_ref}
        ws.visit(npc, start + 90)
        assert all(n.id != npc.id for n in ws.present)
        assert len([s for s in ws.lying_here() if "unconscious" in s]) == 2
        state.quarry_ref = wolf.quarry_ref
        game.store.save_player(state, actor)
        assert not quarry_evidence.sought_kind(ws, actor, "wolf")
        state.spot = "another_room"
        assert not mercy.here(ws, actor)
        state.spot = ""
        ws = game.reopen(opening=False)
        assert set(mercy.here(ws, actor)) == {wolf.quarry_ref, guard.quarry_ref}
        state = ws.player_of(actor)
        state.character.health = 1
        mana = pools.current(state.character, "mana")
        reader.plan = [{"kind": "ability", "ability": mend.id, "target": "fallen:" + wolf.quarry_ref}]
        ws.play("I cast Mend on the unconscious wolf.")
        assert ws.stood is True and set(mercy.here(ws, actor)) == {guard.quarry_ref}
        assert pools.current(ws.player_of(actor).character, "mana") < mana
        assert game.store.load_quarry_evidence()["animals"][wolf.quarry_ref]["fighter"]["resources"]["hp"] > 1
        assert quarry_evidence.sought_kind(ws, actor, "wolf") == "wolf"
        ws.actor.clock.advance(start + 60 - ws.minutes)
        assert guard.quarry_ref in mercy.here(ws, actor)
        ws.actor.clock.advance(1)
        assert not mercy.here(ws, actor)
        fight.serial = "new_encounter"
        mercy.remember(ws, actor, fight)
        state = ws.player_of(actor)
        state.character.inventory.append(inventory.make_good("healing_draught"))
        game.store.save_player(state, actor)
        ws.on_give(ActionIntent(kind="give", item="healing draught", target="fallen:" + guard.quarry_ref),
                   "I give the unconscious scout a healing draught.")
        assert guard.quarry_ref not in mercy.here(ws, actor) and wolf.quarry_ref in mercy.here(ws, actor)
        assert not inventory.find(state.character.inventory, "healing draught")
        assert not game.store.load_npc(npc.id).gone
        boss_spawn = {"id": "river_wolf", "place": state.location, "thread": "hunt", "creature": "wolf",
                      "defeated": False, "from": start, "until": start + 1440, "boss": True}
        world_data = game.store.load_world_state() or {}
        world_data.setdefault("spawns", []).append(boss_spawn)
        game.store.save_world_state(world_data)
        boss = combat.fighter_from_creature(game.world.bestiary["wolf"], 5, "boss", "enemy3")
        boss.spawn = boss_spawn["id"]
        quarry_evidence.encountered(ws, actor, [boss])
        boss_fight = combat.Combat(fighters=[boss], round=1, place=state.location, serial="great_wolf")
        boss = boss_fight.fighters[0]
        boss.hp, boss.unconscious_round = 1, 1
        mercy.remember(ws, actor, boss_fight)
        quarry_evidence.after_fight(ws, actor, boss_fight.fighters, boss_fight)
        rng = Mock(random=lambda: 0.0, choice=lambda seq: seq[0])
        assert not events.pick_spawn(game.store, state.location, rng, ws.minutes)
        ws.actor.clock.advance(60)
        assert events.pick_spawn(game.store, state.location, rng, ws.minutes)["id"] == boss_spawn["id"]
        awake = combat.fighter_from_creature(game.world.bestiary["wolf"], 5, "boss", "returned")
        awake.spawn = boss.spawn
        quarry_evidence.encountered(ws, actor, [awake])
        assert awake.quarry_ref == boss.quarry_ref and awake.hp == 1
        state.character.passives.append(Passive(id="mercy", name="Mercy", description="", tier="light", mechanic="hunters_mercy"))
        game.store.save_player(state, actor)
        outlaw = combat.fighter_from_creature(game.world.bestiary["bandit"], 3, "normal", "outlaw", "Harlan")
        quarry_evidence.encountered(ws, actor, [outlaw])
        ambush = combat.Combat(fighters=[outlaw], place=state.location, serial="bandit_camp",
                               purpose=combat.Purpose(kind="camp", data={"arc": "band", "node": "camp", "leader": outlaw.name, "people": True}))
        outlaw = ambush.fighters[0]
        outlaw.hp, outlaw.unconscious_round = 1, 1
        mercy.remember(ws, actor, ambush)
        quarry_evidence.after_fight(ws, actor, ambush.fighters, ambush)
        bind = "fallen:" + outlaw.quarry_ref
        assert set(mercy.custody_choices(ws, actor)) == {bind}
        assert bind in ws.situation().present
        reader.plan = [{"kind": "ability", "ability": "hunters_mercy", "seek": "custody", "target": bind}]
        ws.play("I bind Harlan while he is unconscious.")
        assert ws.stood is True
        state = ws.player_of(actor)
        assert not mercy.take_into_custody(ws, actor, bind)
        captive = game.store.load_quarry_evidence()["animals"][outlaw.quarry_ref]["npc"]
        assert captive not in ws.escorted() and captive not in [n.id for n in ws.present]
        assert state.prisoners[captive]["node"] == "camp" and game.store.load_npc(captive).name == "Harlan"
        assert not mercy.custody_choices(ws, actor)
        there = game.world.neighbors(state.location)[0]
        ws.bring_prisoners(actor, there)
        assert game.store.load_npc(captive).location == state.location
        ws = game.reopen(opening=False)
        ws.actor.clock.advance(60)
        ws.refresh_present()
        assert captive in ws.situation().present
        reader.plan = [{"kind": "ability", "ability": "hunters_mercy", "seek": "custody", "target": captive}]
        ws.play("I escort Harlan with me.")
        assert ws.stood is True
        assert captive in ws.escorted() and not mercy.custody_choices(ws, actor)
        ws.bring_prisoners(actor, there)
        assert game.store.load_npc(captive).location == there
        ws.enter("watch_tower")
        assert any(n.id == captive for n in ws.present)
        guard = NPC(id="waiting_guard", name="Orin", people="human", role="guard", location="watch_tower")
        game.store.save_npc(guard)
        ws.visit(guard, ws.minutes + 10)
        ws.on_hand_over(ActionIntent(kind="hand_over", target=captive), "I hand Harlan over to the watch.")
        assert game.store.load_entity("captive:" + captive).state == "handed_over"
        assert captive not in ws.player_of(actor).prisoners
    print("PASS healing, natural waking, returning bosses, and binding and handing the same living outlaw to the watch")


if __name__ == "__main__":
    run()
