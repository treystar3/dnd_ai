"""(c118) Exercise Bank a Beat's proposed window during a real two-crossing enemy turn."""
import argparse
from collections import Counter
from contextlib import closing, contextmanager
from copy import deepcopy
import os
from pathlib import Path
import shutil
import sqlite3
import sys
import tempfile
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
SCRATCH = tempfile.TemporaryDirectory(prefix="meravia_c118_")
os.environ["MERAVIA_SAVES"] = str(Path(SCRATCH.name) / "campaigns")
os.environ["MERAVIA_LOGS"] = str(Path(SCRATCH.name) / "logs")

import simlib
from engine import battlefield, combat
from scenes.combat_scene import CombatScene, service_of
from services.fight import FightService, FightSpec
from storage.campaign import DB_NAME
from ui import console

SEED = 118
BANK = "set-sorcerer-clockwork-sorcery.01"
ROUTE = ("yard", "arch", "door")
STUB = simlib.Stub("mage", SEED)
simlib.install(STUB)
SHOWN = simlib.quiet_console()
for output in ("out", "status_block", "combat_panel", "ledger"):
    console.put(output, lambda *args, **kwargs: None)
console.put("combat_state", lambda data: False)


def prepare(character_path):
    game = simlib.campaign("start", cls="mage", seed=SEED, location="south_fields")
    try:
        if character_path:
            from core.models import Character
            game.player.character = Character.model_validate_json(character_path.read_text(encoding="utf-8"))
            game.store.save_player(game.player)
        scene = game.scene
        scene.enter("south_fields")
        wolf = scene.world.bestiary["wolf"]
        foes = [combat.fighter_from_creature(wolf, 1, "normal", identifier, name)
                for identifier, name in (("mover", "runner"), ("sentry", "sentry"))]
        for foe, zone in zip(foes, ("yard", "door")):
            foe.hp = foe.max_hp = 150
            foe.zone_id, foe.temperament, foe.reach = zone, "aggressive", "melee"
            foe.behaviors = {"fearless": 1}
        field = battlefield.Battlefield(
            zones={zone: battlefield.BattleZone(id=zone, name=zone.title()) for zone in ROUTE},
            edges=[battlefield.BattleEdge(a=a, b=b) for a, b in zip(ROUTE, ROUTE[1:])],
            start="door", player_start="door", enemy_start="yard")
        fight, _ = service_of(scene).begin(FightSpec(creature=wolf, enemies=foes, battlefield=field))
        scene.combat = CombatScene(scene, fight, wolf.name)
        assert not battlefield.validate(fight)
        assert fight.player.zone_id == "door" and fight.get("mover").zone_id == "yard"
    finally:
        game.close()


def crossing_pairs(fight):
    return [(fact.figures["from"], fact.figures["to"]) for fact in fight.facts
            if fact.by == "mover" and fact.kind == "move" and fact.result == "crossed"]


def mechanics(fight):
    return deepcopy(dict(round=fight.round, hits=fight.hits, facts=[f.model_dump() for f in fight.facts],
                fighters=[(f.id, f.zone_id, f.hp, f.mana, f.stamina, f.cooldowns, f.statuses) for f in fight.fighters]))


def play(scene, text, proposal):
    STUB.a_CombatIntent = lambda prompt, options: proposal
    scene.play(text)
    assert scene.stood is True, "player input failed to commit"


def cast(scene):
    spell = next(m for m in scene.combat.fight.player.moves if m.resource == "mana" and m.effect == "damage")
    play(scene, f"I cast {spell.name} at the sentry.", {"kind": "ability", "ability": spell.id, "target": "sentry"})
    return spell.id


def single_paid_blow(fight, after, caster, mana_cost):
    facts = [f for f in fight.facts if f.n > after]
    charges = [f.figures["paid_mana"] for f in facts if f.kind == "ability" and f.by == caster and "paid_mana" in f.figures]
    blows = [f.n for f in facts if f.kind == "blow" and f.by == caster and f.on == "sentry"]
    assert charges == [-mana_cost] and len(blows) == 1, (charges, blows)
    return blows[0]


def branch(name):
    shutil.copytree(simlib.saves_path("start"), simlib.saves_path(name))
    game = simlib.campaign(name, fresh=False)
    game.scene.opening()
    return game


def control(reload_after_move):
    game = branch("control_reopened" if reload_after_move else "control_straight")
    try:
        scene = game.scene
        start_round = scene.combat.fight.round
        play(scene, "I hold my ground and defend myself.", {"kind": "defend"})
        fight = scene.combat.fight
        assert crossing_pairs(fight) == list(zip(ROUTE, ROUTE[1:])), crossing_pairs(fight)
        assert fight.round == start_round + 1
        if reload_after_move:
            before = mechanics(fight)
            scene = game.reopen()
            assert mechanics(scene.combat.fight) == before
        before_cast = scene.combat.fight
        before_mana, seq = before_cast.player.mana, before_cast.fact_seq
        spell = cast(scene)
        fight = scene.combat.fight
        assert fight.round == start_round + 2 and fight.player.mana < before_mana and fight.hits
        single_paid_blow(fight, seq, fight.player.id, before_mana - fight.player.mana)
        return mechanics(fight), (spell, before_mana, fight.player.mana, len(fight.hits))
    finally:
        game.close()


@contextmanager
def observe_upkeep(game, turns):
    start_turn = combat.start_turn

    def observe(fighter, fight, *args, **kwargs):
        if game.scene.combat and fight is game.scene.combat.fight:
            turns[(fight.round, fighter.id)] += 1
        return start_turn(fighter, fight, *args, **kwargs)

    with patch.object(combat, "start_turn", observe):
        yield


def try_interruption(reload_at_window, bank_move):
    name = "bank_reopened" if reload_at_window else "bank_straight"
    game = branch(name)
    transfers, turns = [], Counter()
    try:
        scene = game.scene
        starting = scene.combat.fight
        start_round = starting.round
        real_crossing = battlefield.enter_zone
        db_uri = simlib.saves_path(name, DB_NAME).resolve().as_uri() + "?mode=ro"
        gift = next((m for m in starting.player.moves if m.id == bank_move), None)
        before_notes = len(SHOWN)
        with closing(sqlite3.connect(db_uri, uri=True)) as observer:
            def note_crossing(fight, fighter, zone):
                real_crossing(fight, fighter, zone)
                if fight is scene.combat.fight and fighter.id == "mover":
                    row = observer.execute("SELECT json FROM kv WHERE key='combat'").fetchone()
                    saved, _, why = FightService.resume(row[0])
                    assert saved is not None, why
                    transfers.append((fighter.zone_id, saved.get("mover").zone_id))
            with observe_upkeep(game, turns), patch.object(battlefield, "enter_zone", note_crossing):
                play(scene, "I bank my action until the first crossing at the arch.",
                     {"kind": "ability", "ability": bank_move, "target": "sentry"})
        fight = scene.combat.fight
        crosses = crossing_pairs(fight)
        notes = [line for kind, line in SHOWN[before_notes:] if kind == "note" and "ability" in line.lower()]
        print(f"OBS {name}: gift on sheet={bool(gift)}. Live runner / durable runner at each crossing: {transfers}.")
        print(f"OBS control returned round {fight.round}, runner at {fight.get('mover').zone_id}, crossings={crosses}; notes={notes}.")
        at_window = crosses == [("yard", "arch")] and fight.round == start_round
        if reload_at_window:
            prior = mechanics(fight)
            scene = game.reopen()
            fight = scene.combat.fight
            assert mechanics(fight) == prior
            print(f"OBS reopened round {fight.round}, runner at {fight.get('mover').zone_id}.")
        if not at_window:
            return None
        assert gift is not None, "Supply a fixture with the legitimately granted bank move to test spending it."
        actor = fight.player
        mana_before = actor.mana
        move = next(m for m in actor.moves if m.resource == "mana" and m.effect == "damage")
        mana_cost = combat.cost_of(actor, move, fight)
        before_seq = fight.fact_seq
        with observe_upkeep(game, turns):
            cast(scene)
        fight = scene.combat.fight
        assert fight.round == start_round + 1
        assert crossing_pairs(fight) == list(zip(ROUTE, ROUTE[1:])), "a crossing duplicated or disappeared"
        assert fight.player.mana == mana_before - mana_cost, "the banked spell must be paid once"
        hit_at = single_paid_blow(fight, before_seq, actor.id, mana_cost)
        remaining_crossings = [f.n for f in fight.facts if f.n > before_seq and f.kind == "move"
                               and f.by == "mover" and f.result == "crossed"]
        assert len(remaining_crossings) == 1 and hit_at < remaining_crossings[0], "spell must resolve before the remaining step"
        for fighter in ("mover", "sentry", actor.id):
            assert turns[(start_round, fighter)] == 1, (fighter, turns)
        settled = mechanics(fight)
        with observe_upkeep(game, turns):
            play(scene, "I hold my ground and defend myself.", {"kind": "defend"})
        return settled, mechanics(scene.combat.fight), turns
    finally:
        game.close()


def main():
    options = argparse.ArgumentParser()
    options.add_argument("--character", type=Path, help="Optional saved Character JSON with a granted bank move and a single-hit mana attack")
    options.add_argument("--bank-move", default=BANK, help="Actual move ID on the supplied character")
    args = options.parse_args()
    prepare(args.character)
    straight, use = control(False)
    reopened, reloaded_use = control(True)
    assert straight == reopened and use == reloaded_use, "ordinary round diverged after a real reopen"
    print(f"PASS ordinary round-boundary reopen = uninterrupted: spell={use[0]}, mana {use[1]} to {use[2]}, hit records={use[3]}, two route crossings.")
    straight = try_interruption(False, args.bank_move)
    reopened = try_interruption(True, args.bank_move)
    if straight is None or reopened is None:
        print("FAIL c118: no spendable interruption at the first crossing.")
        print("BLOCKED: interrupted spending, duplicate-answer delivery, and the subsequent dice and upkeep comparison.")
        return 1
    assert reopened == straight, "resuming the interrupt changed rolls, resource charges, movement or turn upkeep"
    print("PASS reopening the interrupted fight preserved the action and both its consequences and the next round.")
    print("A stale client retransmission is a separate transport test once the production answer has an operation identity.")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    finally:
        SCRATCH.cleanup()
