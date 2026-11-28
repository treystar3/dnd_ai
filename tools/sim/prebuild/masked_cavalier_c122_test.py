"""Pre-build c122 experiment: can a false name protect its wearer from an uninformed guard?

Run directly with Python. The present build offers separate spoken-name memories and ordinary
equipment. They are useful controls for the missing starting perk. The test never grants a
character an invented mechanic or counts ordinary gear as a functioning public persona.

Post-build player trial: select the perk through creation, bind a disguise and name, and
wear it for a theft two guards actually see. Let Ada alone watch the visible unmasking
without speaking a true name. Reopen that save separately to approach Ada, Bran and a
third absent guard in plain clothes, with no intervening news. Check that Ada alone links
the identities. A masked deed should affect the alias standing and bounty. Settle its
incident with the informed guard, then meet the watch in disguise and verify the actual
incident cannot be collected again. Vary the starting guard to exclude a first-guard rule.

Close the prepared scratch campaign before the first confrontation. Run with
--trial-save FOLDER --guards INFORMED UNINFORMED ABSENT --alias "Grey Heron" --item sundial.
Each patrol encounters the same plain-clothes character in a separate copy.
"""
import argparse
import os
from pathlib import Path
import shutil
import sys
from tempfile import TemporaryDirectory, gettempdir

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

CALLING_KEY = "set-rogue-swashbuckler.02"
ALIAS = "Grey Heron"
REAL = "Mira Fen"
GUARDS = ("ada", "bran")
OBJECTS = ("sundial", "brooch", "locket")


def known_name(scene, listener, name):
    from engine import presence
    from llm.contracts import NPCAnswer
    from npc import life

    words = f"My name is {name}."
    reply = NPCAnswer(to=scene.acting, learned_name=name)
    life.apply_answer(listener, scene.store, reply, scene.acting, words, "small_talk", False, "", said=words)
    scene.store.save_npc(listener)
    presence.overheard_name(scene, listener, scene.acting, name)


def check(label, condition, evidence=None):
    print(f"{'PASS' if condition else 'FAIL'}  {label}" + (f"  {evidence}" if evidence is not None else ""))
    return bool(condition)


def run(folder):
    import simlib
    from core.rules import MECHANICS, FAMILIES
    from engine import clock, items, law, pulse, regard, standing, streams
    from llm.contracts import ActionIntent
    from npc.models import NPC

    simlib.install(simlib.Stub("ranger", 17))
    simlib.quiet_console()
    name = "probe_c122"
    game = simlib.campaign(name, cls="ranger", location="trading_square", seed=17, minutes=900)
    try:
        scene, store = game.scene, game.store
        actor = scene.acting
        witness_ids = set(GUARDS)
        guards = [NPC(id=gid, name=gid.title(), role="guard", people="human", location=scene.player.location) for gid in GUARDS]
        shopkeeper = NPC(id="maris", name="Maris", role="merchant", people="human", location=scene.player.location)
        shopkeeper.hidden = [dict(name=item, description=f"A small {item}.", worth="ordinary") for item in OBJECTS]
        absent = NPC(id="sera", name="Sera", role="guard", people="human", location="willowmead")
        store.save_npc(absent)
        everyone = [shopkeeper, *guards]
        for person in everyone:
            store.save_npc(person)
        scene.residents = scene.present = everyone
        scene.player.character.name = REAL
        scene.player.character.inventory.append(items.make("warded_hood", "common", 1))
        scene.command(f"#equip {scene.player.character.inventory[-1].name}")
        assert scene.player.character.equipment["head"].base == "warded_hood"
        store.save_world_state(pulse.empty_state(scene.minutes))
        day = clock.day(scene.minutes)
        assert scene.heat_here() == 0 and standing.value(scene.player, "parth", "merchants", day) == 0
        known_name(scene, shopkeeper, ALIAS)
        assert all(regard.of(g, actor).heard_of.get("as") == ALIAS for g in guards)
        print("PASS  Both guards overheard the public alias while the hood was equipped.")

        for index, item in enumerate(OBJECTS):
            # (c122) Repeat the same independent check stream so both guards see each of the three thefts.
            streams.get("checks").seed(0)
            scene.on_steal(ActionIntent(kind="steal", target=shopkeeper.id, item=item), f"I steal the {item} from Maris.")
            deeds = store.load_world_state()["deeds"]
            assert witness_ids <= set(deeds[-1]["witnesses"]), (item, deeds[-1])
            assert item in [k.name for k in scene.player.character.key_items], (item, deeds[-1])
            if index == 0:
                print(f"OBS   First witnessed theft alone: heat={scene.heat_here()}, legal tier={law.tier(scene.heat_here())}.")
        print("PASS  Three distinct goods were taken; both guards witnessed each. No prior heat was seeded.")

        scene.present = [guards[0]]
        scene.command("#unequip head")
        assert "head" not in scene.player.character.equipment
        known_name(scene, guards[0], REAL)
        store.save_player(scene.player)
    finally:
        game.close()

    results = []
    for gid in (*GUARDS, absent.id):
        fork = f"probe_c122_{gid}"
        shutil.copytree(folder / name, folder / fork)
        other = simlib.campaign(fork, fresh=False)
        try:
            reloaded = other.scene
            reloaded.present = [other.store.load_npc(gid)]
            guard = reloaded.present[0]
            observed = simlib.remembered(other.store, gid, kind="witnessed", about="sundial")
            assert bool(observed) == (gid in GUARDS), gid
            saw_real_name = bool(simlib.remembered(other.store, gid, kind="told", about=REAL))
            assert saw_real_name == (gid == GUARDS[0]), (gid, guard.regard)
            assert (regard.of(guard, actor).heard_of.get("as") == ALIAS) == (gid in GUARDS)
            town = reloaded.town_here()
            report_names = {r["deed"]["who"] for r in other.store.load_world_state()["news"] if r["deed"]["kind"] == "theft"}
            current_heat = reloaded.heat_here()
            merchant_standing = standing.value(reloaded.player, town, "merchants", day)
            assert law.tier(current_heat + standing.heat_shift(reloaded.player, town, day)) in ("wanted", "confront")
            assert not other.store.load_question() and not reloaded.player.confronted
            guard.location = reloaded.player.location
            reloaded.law_check()
            question = other.store.load_question() or {}
            stopped = question.get("kind") == "law" and question["data"]["guard"] == gid
            results.append((gid, saw_real_name, stopped, {r["subject"] for r in observed}, report_names))
            print(f"OBS   {gid}: heard private name={saw_real_name}, law stopped wearer={stopped}, "
                  f"fine={(question.get('data') or {}).get('fine')}, theft memory subjects={sorted(results[-1][3])}, "
                  f"town news names={sorted(report_names)}, heat={current_heat}, merchant standing={merchant_standing}.")
        finally:
            other.close()

    eligible = any(o.mechanic == CALLING_KEY for family in FAMILIES.values() for o in family.options)
    offered = CALLING_KEY in MECHANICS and MECHANICS[CALLING_KEY].where == "creation" and eligible
    print("PASS  One guard retained the private name and the other retained only the alias after separate cold reloads.")
    controls = check("The current law actually challenged the informed guard.", results[0][2])
    controls &= check("The guard who was absent retained neither theft nor name evidence.", not results[2][1] and not results[2][3])
    available = check("The proposed perk has a registered creation rule and an offer-pool entry.", offered)
    print("CONTROL  Giving a false name and changing ordinary gear is the tested analogue. "
          "The private name was spoken. A visual unmasking, alias bounty issue and one-time settlement "
          "need the actual perk and remain unverified.")
    distinct = not results[1][2] and not results[2][2]
    attributed = all(r[4] == {ALIAS} for r in results)
    print(f"OBS   Ordinary hood and names produced differentiated enforcement={distinct}, alias attribution={attributed}.")
    print("POST-BUILD  The distinct-witness player trial above is still required through the real creation perk.")
    return 2 if controls and available else 1


def player_trial(folder, args):
    import simlib
    from engine import clock, law
    from storage import saves
    from storage.campaign import DB_NAME

    source = args.trial_save.resolve()
    db = source / DB_NAME
    if not source.is_relative_to(Path(gettempdir()).resolve()) or saves.whose(source) != saves.TOOL:
        raise ValueError("Supply a tool-marked scratch campaign under the system temporary folder.")
    if not db.is_file() or db.is_symlink() or any(Path(str(db) + suffix).exists() for suffix in ("-wal", "-journal")):
        raise ValueError("Close the scratch campaign before copying its database.")
    if len(set(args.guards)) != 3:
        raise ValueError("Supply three distinct guard IDs in informed, uninformed, absent order.")
    folder.mkdir(parents=True, exist_ok=True)
    frozen = folder / "c122_snapshot.db"
    shutil.copyfile(db, frozen)
    simlib.install(simlib.Stub("ranger", 17))
    simlib.quiet_console()
    informed, uninformed, absent = args.guards
    outcomes = []
    for index, gid in enumerate(args.guards):
        name = f"c122_trial_{index}"
        fork = saves.scratch(name)
        shutil.copyfile(frozen, fork / DB_NAME)
        game = simlib.campaign(name, fresh=False)
        try:
            scene = game.scene
            if not scene.owns(CALLING_KEY):
                raise ValueError("The copied character does not own the proposed starting perk.")
            state = game.store.load_world_state() or {}
            thefts = [d for d in state.get("deeds", []) if d.get("offense") == "theft" and d.get("by") == scene.acting
                      and d.get("item", "").casefold() == args.item.casefold() and d.get("took")]
            if len(thefts) != 1 or not {informed, uninformed} <= set(thefts[0]["witnesses"]) or absent in thefts[0]["witnesses"]:
                raise ValueError("Use a unique stolen item witnessed by both named guards and unseen by the absent guard.")
            if game.store.load_question() or scene.player.confronted.get(scene.town_here()) == clock.day(scene.minutes):
                raise ValueError("Use the checkpoint before the watch first confronts the character.")
            guard = game.store.load_npc(gid)
            if not guard or guard.gone or guard.role not in law.H["guard_roles"] or guard.looks_away_until > scene.minutes:
                raise ValueError(f"{gid} must be a living guard on duty.")
            guard.location = scene.player.location
            scene.present = [guard]
            scene.law_check()
            question = game.store.load_question() or {}
            stopped = question.get("kind") == "law" and question["data"]["guard"] == gid
            outcomes.append(check(f"{gid}: {'challenged' if stopped else 'let through'} in plain clothes.", stopped == (gid == informed)))
            if index == 0:
                reports = [entry.get("deed", {}) for entry in state.get("news", [])]
                public = [r.get("who") for r in reports if r.get("kind") == "theft" and args.item.casefold() in r.get("true", "").casefold()]
                outcomes.append(check("The public theft report identifies the alias.", bool(public) and
                                      all((n or "").casefold() == args.alias.casefold() for n in public), public))
        finally:
            game.close()
    print("This trial checks recognition, enforcement and public attribution. Settling the same incident under both names is a separate check.")
    return 0 if all(outcomes) else 1


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--trial-save", type=Path)
    parser.add_argument("--guards", nargs=3, metavar=("INFORMED", "UNINFORMED", "ABSENT"), default=(*GUARDS, "sera"))
    parser.add_argument("--alias", default=ALIAS)
    parser.add_argument("--item", default=OBJECTS[0])
    args = parser.parse_args()
    with TemporaryDirectory(prefix="meravia_c122_") as scratch:
        os.environ["MERAVIA_SAVES"] = str(Path(scratch) / "campaigns")
        os.environ["MERAVIA_LOGS"] = str(Path(scratch) / "logs")
        try:
            folder = Path(os.environ["MERAVIA_SAVES"])
            sys.exit(player_trial(folder, args) if args.trial_save else run(folder))
        except ValueError as exc:
            parser.exit(2, f"Trial prerequisite: {exc}\n")

