"""(c118) One natural turn may be spent for one extra ordinary action on the next."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import simlib
from engine import battlefield_builder, combat, streams
from scenes.combat_scene import service_of
from services.fight import FightSpec, RoundIntent


DEFER = combat.Move(id="the_long_breath", name="The Long Breath", effect="defense",
                    martial_form="defer", reach="self", resource="stamina", tier="light")
SPELL = combat.Move(id="blue_spark", name="Blue Spark", effect="damage", reach="ranged",
                    resource="mana", tier="light", cooldown=2)


def run():
    simlib.install(simlib.Stub("mage", 118))
    simlib.quiet_console()
    game = simlib.campaign("defer_action_c118", cls="mage", seed=118, location="south_fields")
    try:
        ws = game.scene
        svc = service_of(ws)
        seed = game.store.meta.seed
        creature = game.world.bestiary["wolf"]
        foe = combat.fighter_from_creature(creature, 1, "normal", "wolf", start="near")
        foe.behaviors["fearless"] = 1
        streams.begin(seed, 0, "begin")
        fight, _ = svc.begin(FightSpec(creature, [foe], battlefield=battlefield_builder.duel_ground()))
        p = fight.player
        p.moves.extend([DEFER, SPELL])
        p.max_hp = p.hp = foe.max_hp = foe.hp = 1000
        p.max_mana = p.mana = 100
        p.legendary.clear()
        p.cooldowns["clock"] = foe.cooldowns["clock"] = 20
        p.zone_id = foe.zone_id

        def attempt(kind, *, by="", **kwargs):
            line = RoundIntent(kind=kind, actor=by or p.id, **kwargs)
            streams.begin(seed, fight.round, str(line))
            return svc.round(fight, line)

        def save():
            svc.sync(fight)
            svc.save(fight, creature.name)

        def reopen():
            nonlocal ws, svc, fight, p, foe
            ws = game.reopen(opening=False)
            svc = service_of(ws)
            fight, _, why = svc.resume(game.store.load_combat())
            assert fight is not None, why
            p, foe = fight.player, fight.get("wolf")

        start = fight.round
        old_stamina = p.stamina
        result = attempt("ability", ability=DEFER.id)
        assert result.kind == "round" and fight.round == start + 1
        assert not p.defending and p.stamina == old_stamina, "skipping granted a guard or charged stamina"
        assert combat.actions_left(fight, p) == 2
        assert p.cooldowns["clock"] == foe.cooldowns["clock"] == 19
        assert not any(f.by == p.id and f.kind in ("guard", "blow", "move") for f in fight.facts)
        assert any(f.by == p.id and f.kind == "ability" and f.what == DEFER.id for f in fight.facts)
        save()
        reopen()
        assert combat.actions_left(fight, p) == 2
        assert combat.actions_left(fight, foe) != 2

        result = attempt("ability", ability=DEFER.id)
        assert result.kind == "round" and fight.round == start + 2
        assert combat.actions_left(fight, p) == 2, "two skips only owe one extra action"
        assert p.cooldowns["clock"] == foe.cooldowns["clock"] == 18
        save()
        mana = p.mana
        cost = combat.cost_of(p, SPELL, fight)
        result = attempt("ability", ability=SPELL.id, target=foe.id)
        assert result.kind == "free" and fight.round == start + 2
        assert p.cooldowns["clock"] == 17 and foe.cooldowns["clock"] == 18
        assert mana - p.mana == cost and p.cooldowns[SPELL.id] == SPELL.cooldown + 1
        first = svc.row(fight, creature.name)
        reopen()
        result = attempt("ability", ability=SPELL.id, target=foe.id)
        assert result.kind == "free" and first == svc.row(fight, creature.name), "retry changed the first choice"
        save()
        reopen()
        assert combat.actions_left(fight, p) == 1
        hit_ids = {h["id"] for h in fight.hits}
        assert hit_ids
        before = svc.row(fight, creature.name)
        assert attempt("ability", ability=DEFER.id).kind == "refused"
        assert svc.row(fight, creature.name) == before, "cannot skip after taking the first action"
        assert attempt("move", zone="no_such_place").kind == "refused"
        assert svc.row(fight, creature.name) == before, "an illegal move must keep the remaining choice"
        assert attempt("talk", target=foe.id).kind == "talk"
        assert combat.actions_left(fight, p) == 1
        result = attempt("attack", target=foe.id)
        assert result.kind == "round" and fight.round == start + 3
        assert p.cooldowns["clock"] == foe.cooldowns["clock"] == 17
        assert p.cooldowns[SPELL.id] == SPELL.cooldown + 1 and mana - p.mana == cost
        hits = [h["id"] for h in fight.hits]
        assert len(hits) == len(set(hits)) and hit_ids < set(hits), "both choices keep distinct blow records"
        assert combat.actions_left(fight, p) == 1
        assert attempt("defend").kind == "round" and fight.round == start + 4
        assert p.cooldowns["clock"] == foe.cooldowns["clock"] == 16

        assert attempt("ability", ability=DEFER.id).kind == "round"
        combat.add_status(fight, p, "stunned", 1)
        assert attempt("attack", target=foe.id).kind == "round"
        assert combat.actions_left(fight, p) == 1, "losing the next turn expires its extra action"

        assert attempt("ability", ability=DEFER.id).kind == "round"
        foe.hp = 1
        assert attempt("ability", ability=SPELL.id, target=foe.id).over == "victory"
        assert combat.actions_left(fight, p) == 0
        svc.close(fight)
        assert game.store.load_combat() is None
        fresh = combat.Combat(fighters=[combat.fighter_from_character(ws.player_of(ws.acting).character)])
        assert combat.actions_left(fresh, fresh.player) == 1

        other = ws.player_of(ws.acting).character.model_copy(deep=True)
        other.id, other.name = "second", "Mira"
        foe = combat.fighter_from_creature(creature, 1, "normal", "wolf", start="near")
        foe.behaviors["fearless"] = 1
        fight, _ = svc.begin(FightSpec(creature, [foe], battlefield=battlefield_builder.duel_ground(),
                                       characters=[ws.player_of(ws.acting).character, other]))
        p = svc.fighter_of(fight, other.id)
        p.moves.append(DEFER)
        fight.player.moves.append(DEFER)
        p.max_hp = p.hp = fight.player.max_hp = fight.player.hp = foe.max_hp = foe.hp = 1000
        ally = combat.companion_fighter(creature, 1, "ally_wolf", "Storm")
        fight.fighters.append(ally)
        assert svc.orders(fight, [ally], "hold", "", by=fight.player.id).told == [ally]
        assert not combat.can_defer(fight, fight.player) and combat.can_defer(fight, p)
        assert attempt("ability", ability=DEFER.id).kind == "round"
        assert attempt("defend", by=fight.player.id).kind == "round"
        assert combat.actions_left(fight, p) == 2 and combat.actions_left(fight, fight.player) == 1
        assert attempt("defend").kind == "free"
        assert combat.actions_left(fight, fight.player) == 0 and not combat.can_defer(fight, fight.player)
        before = svc.row(fight, creature.name)
        assert attempt("attack", by=fight.player.id).kind == "refused"
        assert svc.row(fight, creature.name) == before, "only the acting fighter can finish their extra action"
        assert attempt("attack").kind == "round" and combat.actions_left(fight, p) == 1
        bandit = combat.fighter_from_creature(game.world.bestiary["bandit"], 1, "normal", "bandit")
        fight.fighters.append(bandit)
        assert not attempt("talk", target=bandit.id, approach="persuade").problem
        assert not combat.can_defer(fight, p) and combat.can_defer(fight, fight.player)
        assert attempt("ability", ability=DEFER.id).kind == "refused"
    finally:
        game.close()
    print("PASS whole turns, independent choices, costs, upkeep, reload, retry and expiry")


if __name__ == "__main__":
    run()
