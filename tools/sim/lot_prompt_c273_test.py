"""(c273) Family labels belong to the inventory view. The engine tells the narrator and gift recipient what happened."""
import json
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path.cwd()))
import simlib
from core.models import Passive, PowerTier
from engine import inventory, world_perks
from scenes import custody_give
from ui import console


class Reader(simlib.Stub):
    def chat(self, **kwargs):
        self.requests.append((kwargs["format"].get("title", ""), kwargs["messages"][-1]["content"]))
        return super().chat(**kwargs)


class PromptTests(unittest.TestCase):
    def setUp(self):
        self.stub = Reader("warrior", 7)
        self.stub.requests = []
        simlib.install(self.stub)
        simlib.quiet_console()
        self.game = simlib.campaign("lot_prompts", seed=7, location="guild_house")
        self.addCleanup(self.game.close)
        self.ws = self.game.scene
        self.ws.enter("guild_house")
        simlib.notes_seen(self.ws)
        p = self.ws.player_of(self.ws.acting)
        p.character.inventory = [inventory.make_good("hearty_meal").model_copy(update={"uid": "brute", "origin": "brute_beast"})]
        p.character.passives = [Passive(id="gift", mechanic="symbiosis", value=1, name="Symbiosis",
                                        description="gift", tier=PowerTier.LIGHT)]
        self.game.store.save_player(p)

    def test_eating_names_meal_plainly_and_reports_earned_gift(self):
        c = self.ws.player_of(self.ws.acting).character
        pane, terminal = console.inventory_snapshot(c, [])
        self.assertEqual("hearty meal (brute beast)", pane["items"][0]["name"])
        self.assertIn("hearty meal (brute beast)", terminal)
        self.stub.plan = [{"kind": "use", "item": "hearty meal"}]
        with patch.object(self.ws, "narrate", wraps=self.ws.narrate) as narrate:
            self.ws.play("I eat the hearty meal.")
        event, = [call.args[0] for call in narrate.call_args_list if "uses hearty meal" in call.args[0]]
        self.assertNotIn("hearty meal (brute beast)", event)
        self.assertIn("thunderous", event)
        passages = [body for title, body in self.stub.requests if title == "Narration" and "thunderous" in body]
        self.assertTrue(passages)
        self.assertTrue(all("hearty meal (brute beast)" not in body for body in passages))
        c = self.game.reopen(opening=False).store.load_player().character
        self.assertEqual(world_perks.gift_for("brute_beast"), c.gift["mechanics"])

    def test_gift_authorization_and_npc_speech_use_plain_item(self):
        npc = next(n for n in self.ws.present if n.id)
        simlib.view(npc, self.ws.acting).name_known = True
        self.game.store.save_npc(npc)
        self.ws.partner = npc
        self.stub.gift_addressee = ""
        self.stub.plan = [{"kind": "give", "item": "hearty meal", "count": 1, "target": npc.id}]
        with patch.object(custody_give, "authorized", wraps=custody_give.authorized) as authorize, \
                patch.object(self.ws, "on_talk", wraps=self.ws.on_talk) as talk:
            self.ws.play("I give you a hearty meal.")
        self.assertTrue(authorize.called)
        self.assertEqual("hearty meal", authorize.call_args.args[3])
        self.assertIn("hearty meal", [json.loads(body)["proposed_transfer"]["item"]
                                      for title, body in self.stub.requests if title == "GiftInstruction"])
        self.assertTrue(talk.called)
        self.assertIn("hearty meal", talk.call_args.args[0].speech)
        self.assertNotIn("(brute beast)", talk.call_args.args[0].speech)
        possessions = self.game.reopen(opening=False).store.load_npc(npc.id).possessions
        self.assertIn(("brute", "brute_beast"), [(lot.uid, lot.origin) for lot in possessions])


if __name__ == "__main__":
    unittest.main()
