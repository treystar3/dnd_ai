"""(c122) A visible change of outfit links the two identities only for someone who sees it."""
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))


def run():
    import simlib
    from core.models import Passive
    from engine import items
    from npc.models import NPC
    from ui import console

    simlib.install(simlib.Stub("ranger", 122))
    shown = simlib.quiet_console()
    game = simlib.campaign("disguise_controls", cls="ranger", seed=122, location="trading_square")
    try:
        ws = game.scene
        state = ws.player_of(ws.acting)
        c = state.character
        hood = items.make("warded_hood", "common", 1)
        second = items.make("warded_hood", "common", 1)
        cap = items.make("leather_cap", "common", 1)
        c.inventory.extend([hood, second, cap])
        ws.present = []
        ws.command("#equip warded_hood")
        assert c.equipment["head"].uid == hood.uid
        assert not any(row.get("can_disguise") for row in ws.gear_data()["slots"])
        assert "disguise_status" not in ws.gear_data()
        ws.command("#disguise head as Grey Heron")
        assert getattr(state, "public_persona", None) is None

        perk = Passive(id="gift", name="The Scarlet Rider", description="A starting perk.",
                       tier="light", mechanic="set-rogue-swashbuckler.02")
        c.passives.append(perk)
        game.store.save_player(state, ws.acting)
        eligible = [row["slot"] for row in ws.gear_data()["slots"] if row.get("can_disguise")]
        assert set(eligible) == set(c.equipment).intersection({"head", "body"})
        ws.command("#disguise head as Grey Heron")
        assert getattr(state, "public_persona", None) is not None, "binding a worn disguise should create the public persona"
        from engine import public_identity
        assert public_identity.visible_ref(state, ws.acting) == public_identity.alias_ref(ws.acting)
        assert state.public_persona.name == "Grey Heron"
        assert any("#disguise" in part for row in console.passive_tip(perk) for part in row)
        assert any("Grey Heron" in line for _, line in shown)
        assert "In disguise as Grey Heron" in ws.gear_data()["disguise_status"]
        assert not any(row.get("can_disguise") for row in ws.gear_data()["slots"])

        ada, bran, cara = [NPC(id=n, name=n.title(), role="guard", people="human", location=state.location)
                           for n in ("ada", "bran", "cara")]
        cara.looks_away_until = ws.minutes + 10
        for n in (ada, bran, cara):
            game.store.save_npc(n)
        ws.present = [ada, cara]
        ws.command("#equip missing gear")
        ws.command("#gearunequip hands")
        assert not public_identity.linked(ada, ws.acting)
        ws.command(f"#gearequip {second.uid}")
        assert c.equipment["head"].uid == second.uid
        assert public_identity.visible_ref(state, ws.acting) == public_identity.alias_ref(ws.acting)
        assert not public_identity.linked(ada, ws.acting)
        ws.partner = cara
        ws.convo = [("player", "I have already met you under this hood.")]
        ws.command(f"#gearequip {cap.uid}")
        assert c.equipment["head"].uid == cap.uid
        assert public_identity.visible_ref(state, ws.acting) == ws.acting
        assert public_identity.linked(game.store.load_npc("ada"), ws.acting)
        assert not public_identity.linked(game.store.load_npc("cara"), ws.acting)
        assert not public_identity.linked(game.store.load_npc("bran"), ws.acting)
        assert ws.partner is None and not ws.convo
        ws = game.reopen(opening=False)
        state = ws.player_of(ws.acting)
        assert public_identity.linked(game.store.load_npc("ada"), ws.acting)
        ws.present = [game.store.load_npc("bran")]
        ws.command(f"#gearequip {hood.uid}")
        assert public_identity.visible_ref(state, ws.acting) == public_identity.alias_ref(ws.acting)
        assert public_identity.linked(game.store.load_npc("bran"), ws.acting)
        ws.command("#unequip head")
        assert public_identity.visible_ref(state, ws.acting) == ws.acting
        ws.command("#disguise")
        assert any("In plain clothes" in line and "#equip" in line for _, line in shown), (ws.gear_data().get("disguise_status"), shown[-5:])
        pack = state.character.inventory
        for n, it in enumerate(pack):
            if it.base == hood.base:
                it.name = f"Moonveil {n}"
        status = ws.gear_data()["disguise_status"]
        import re
        slot = re.search(r"#equip (\d+)", status)
        assert slot and "Moonveil" in status and pack[int(slot[1])-1].base == hood.base, status
        ws.command(slot[0])
        assert public_identity.visible_ref(state, ws.acting) == public_identity.alias_ref(ws.acting)
        ws.command("#unequip head")
        state.character.inventory = [it for it in state.character.inventory if it.base != hood.base]
        ws.command("#disguise")
        status = ws.gear_data()["disguise_status"]
        assert "Grey Heron" in status and "warded hood" in status and "#equip" not in status
        from engine import clock, law
        law.add_heat(state, ws.standing_town(), 60, clock.day(ws.minutes), public_identity.alias_ref(ws.acting))
        ws.command("#standing")
        assert any("Grey Heron" in line and "fine" in line.lower() for _, line in shown)
        print("PASS binding requires the creation perk, preserves the alias case, and appears in the perk controls.")
        print("PASS a lookalike keeps the disguise. Only eligible witnesses link a visibly different outfit.")
        print("PASS silent donning and removal work through pane and typed equipment controls, including after reload.")
    finally:
        game.close()


if __name__ == "__main__":
    with TemporaryDirectory(prefix="meravia_disguise_c122_") as scratch:
        os.environ["MERAVIA_SAVES"] = str(Path(scratch, "campaigns"))
        os.environ["MERAVIA_LOGS"] = str(Path(scratch, "logs"))
        run()
