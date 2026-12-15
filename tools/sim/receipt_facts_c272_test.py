"""(c272) Only what a committed telling covers may spend a character's outstanding fact."""
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path.cwd()))
import simlib
from core.interrupts import Interrupt
from engine import combat, inventory, ledger, locks, money, purse
from engine.results import result
from llm.gateway import LLMError
from scenes import combat_scene


SALE = "The weaver paid seven copper for the reel."
SEAL = "The guild seal has been found."
DRAFT = "You hand the brass ring to the keeper."
OFFER = "The potter offered a blue jar in Parth."


class Reader(simlib.Stub):
    def __init__(self):
        super().__init__("warrior", 7)
        self.requests = []
        self.mode = "accept"
        self.draft = DRAFT
        self.plan = [{"kind": "look"}]

    def a_Narration(self, text, request):
        self.requests.append(text)
        if self.mode == "reject":
            return {"text": self.draft}
        if self.mode == "offline":
            raise ConnectionError("fixture narrator offline")
        return super().a_Narration(text, request)

    def a_AuditVerdict(self, text, request):
        return {"matches": True, "reason": "The fixture supplied the action being exercised."}


class ReceiptFacts(unittest.TestCase):
    def start(self, name, *, seed=7, minutes=1500):
        self.doCleanups()
        self.reader = Reader()
        self.addCleanup(simlib.install(self.reader))
        self.page = simlib.quiet_console()
        self.game = simlib.campaign(name + "_c272", seed=seed, minutes=minutes, location="parth")
        self.addCleanup(self.game.close)
        scene = self.game.scene
        scene.enter("parth")
        simlib.notes_seen(scene)
        self.reader.requests.clear()
        self.page.clear()
        return scene

    def next_request(self, scene):
        self.reader.plan, self.reader.mode = [{"kind": "look"}], "accept"
        self.reader.requests.clear()
        scene.play("I look about the square.")
        self.assertTrue(self.reader.requests)
        return "\n".join(line for req in self.reader.requests for line in req.splitlines()
                         if line.startswith("EARLIER, ALREADY SETTLED"))

    def test_payment(self):
        for labels in ({"amount": "seven copper", "who": "the weaver"}, {"amount": "seven copper"}, {}):
            with self.subTest(labels=labels):
                scene = self.start("payment_" + str(len(labels)))
                player = scene.player_of(scene.acting)
                coins = player.character.coins

                def settle(intent, text):
                    result("found", {"what": "seal"}, of=scene.acting, line="Seal found.", say=SEAL, carry=True)
                    purse.move(player.character, 7, "sale", say=SALE, facts=labels)
                    ledger.add("failed", of=scene.acting, step="give", after={"item": "brass ring"})
                    for _ in range(2):
                        scene.mark_passage("passage", lambda: scene._narrate_now("The ring stays here."))

                scene.on_look = settle
                self.reader.mode = "reject"
                scene.play("I check the seal and settle the account.")
                texts = [line for _, line in self.page]
                self.assertNotIn(DRAFT, texts)
                self.assertEqual(texts.count("Seal found."), 1)
                self.assertGreaterEqual(sum(SALE in req for req in self.reader.requests), 1)
                scene = self.game.reopen(opening=False)
                self.assertEqual(self.game.store.load_player().character.coins, coins + 7)
                specific = "who" in labels
                self.assertEqual(sum("seven copper" in line and "weaver" in line for line in texts), int(specific))
                earlier = self.next_request(scene)
                self.assertEqual(earlier.count(SEAL), 1)
                self.assertEqual(earlier.count(SALE), int(not specific))
                self.assertNotIn(SALE, self.next_request(scene))

    def test_shop_payment(self):
        for mode, declared, other_debit in (("reject", True, False), ("reject", True, True),
                                             ("offline", True, False), ("offline", False, False)):
            with self.subTest(mode=mode, declared=declared, other_debit=other_debit):
                scene = self.start(f"shop_{mode}_{int(declared)}_{int(other_debit)}", seed=5, minutes=60)
                player = scene.player_of(scene.acting)
                seller = next(n for n in scene.present if n.role == "herbalist" and scene.wares_of(n))
                ware = scene.ware_asked(scene.wares_of(seller), "healing draught")
                amount = money.fmt(ware.price)
                player.character.coins = 2100
                scene.store.save_player(player)
                place = scene.store.load_place("parth")
                place.locks = [locks.make("the iron moneybox", "", "valuable", [])]
                scene.store.save_place(place)
                look = scene.on_look

                def at_counter(intent, words):
                    if declared:
                        result("found", {"what": "seal"}, of=scene.acting, note="Seal found.", say=SEAL, carry=True)
                    if other_debit:
                        purse.move(player.character, -ware.price, "price", to=seller.id, say="A separate debt was settled.",
                                   facts={"who": seller.label(scene.acting), "amount": amount})
                    return look(intent, words)

                scene.on_look = at_counter
                self.reader.mode, self.reader.draft = mode, "The iron moneybox swings open."
                self.reader.plan = [{"kind": "look"}, {"kind": "buy", "ware": "healing draught", "target": seller.id}]
                scene.play("I look around and then buy a healing draught from the herbalist.")
                self.assertNotIn(("narrate", self.reader.draft), self.page)
                self.assertTrue(any(text.startswith("Paid ") and amount in text for _, text in self.page), self.page)
                narrations = [text for kind, text in self.page if kind == "narrate" and amount in text]
                self.assertEqual(len(narrations), int(other_debit or not declared))
                if not declared:
                    self.assertIn(seller.label(scene.acting), narrations[0])
                scene = self.game.reopen(opening=False)
                self.assertEqual(self.game.store.load_player().character.coins, 2100 - ware.price * (1 + other_debit))
                self.assertEqual([entry["say"] for entry in self.game.store.load_player().carried], [SEAL] if declared else [])

    def test_named_find(self):
        cases = [(stop, False, True) for stop in ("naming", "failed aftermath", "rolled back naming")]
        cases += [(stop, kept, False) for kept in (False, True) for stop in ("naming", "rolled back naming")]
        for stop, kept, owes_fact in cases:
            with self.subTest(stop=stop, kept=kept, owes_fact=owes_fact):
                scene = self.start(f"named_{stop.replace(' ', '_')}_{int(kept)}_{int(owes_fact)}")
                player = scene.player_of(scene.acting)
                battle = combat_scene.CombatScene(scene, combat.Combat(fighters=[
                    combat.fighter_from_character(player.character)]), "wolf")
                item = inventory.make_good("torch", 1)
                old, new = item.name, "Watchman's torch"
                original = item.model_dump()
                original_add = ledger.add
                copies = {}
                rows = []

                def declare(kind, **fields):
                    if not owes_fact:
                        fields.pop("say")
                    with patch.object(ledger, "add", original_add):
                        row = result(kind, {}, of=scene.acting, line="Find recorded.", carry=True, **fields)
                    rows.append(row)
                    return row

                def rename():
                    with patch.object(battle, "ask_name", side_effect=lambda found, source: setattr(found, "name", new)):
                        battle.name_finds([(item, "wolf", "")], [item], copies, {item.uid: original}, rows)
                    if stop == "rolled back naming":
                        raise LLMError("discard the naming operation")

                def gather(intent, words):
                    player.character.inventory.clear()
                    with patch.object(scene, "pack_slots", return_value=int(kept)), patch.object(ledger, "add", declare):
                        scene.to_pack(item)
                    copies[item.uid] = [it.uid for it in player.character.inventory]
                    scene.mark_passage("naming", rename)
                    scene.mark_passage("aftermath", lambda: battle.aftermath_now(
                        [], [item] if kept else [], [] if kept else [item], 0, "a wolf", copies=copies, find_rows=rows))

                scene.on_look = gather
                self.reader.mode = "offline"
                if stop == "naming":
                    self.game.crash_after_commit("naming")
                    with self.assertRaises(Interrupt):
                        scene.play("I look over the finds.")
                else:
                    scene.play("I look over the finds.")
                scene = self.game.reopen(opening=False)
                name = old if stop == "rolled back naming" else new
                owner = self.game.store.load_player()
                items = owner.character.inventory if kept else scene.ground_here()
                ids = copies[item.uid] if kept else [item.uid]
                self.assertEqual([g.name for g in items if g.uid in ids], [name])
                scene.recover_unshown()
                if owes_fact:
                    fact, = owner.carried
                    self.assertTrue(fact["say"].startswith(name + " is LEFT LYING"), fact)
                    self.assertEqual(self.next_request(scene).count(fact["say"]), 1)
                else:
                    self.assertEqual(owner.carried, [])
                    self.assertTrue(rows and all("say" not in r for r in rows))

    def test_aftermath(self):
        for stop in ("after", "before", "failed"):
            with self.subTest(stop=stop):
                scene = self.start("aftermath_" + stop)
                guest = simlib.stood_beside(scene, "kellan")
                self.game.store.save_player(guest, "kellan")
                actor = scene.acting
                player = scene.player_of(actor)
                battle = combat_scene.CombatScene(scene, combat.Combat(fighters=[
                    combat.fighter_from_character(player.character)]), "wolf")
                finds, requests = [], []
                original_add = ledger.add
                original_fresh = combat_scene.fresh

                def declare_find(kind, **fields):
                    with patch.object(ledger, "add", original_add):
                        return result(kind, {}, of=actor, line="Find recorded.", carry=True, **fields)

                def gather(intent, text):
                    player.character.inventory.clear()
                    with patch.object(scene, "pack_slots", return_value=1), patch.object(ledger, "add", declare_find):
                        kept = scene.to_pack(inventory.make_good("torch", 1)).kept
                        left = scene.to_pack(inventory.make_good("trail_ration", 1)).left
                    finds.extend(r["say"] for r in ledger.this_turn() if r.get("shown"))
                    result("left", {}, of=actor, line="Cord set down.", item="other-cord",
                           say="The earlier cord lies at the door.", carry=True)
                    result("gained", {}, of="kellan", line="A token for Kellan.", item=kept.uid,
                           say="Kellan found a token.", carry=True)
                    scene.mark_passage("aftermath", lambda: battle.aftermath_now([], [kept], [left], 0, "a wolf"))

                def capture(task, system, request, *args, **kwargs):
                    if task == "combat_aftermath":
                        requests.append(request)
                    return original_fresh(task, system, request, *args, **kwargs)

                scene.on_look = gather
                if stop == "failed":
                    self.reader.mode = "offline"
                else:
                    self.game.crash_after_commit("aftermath" if stop == "after" else "action:look")
                with patch.object(combat_scene, "fresh", capture):
                    if stop == "failed":
                        scene.play("I gather what I can from the fight.")
                    else:
                        with self.assertRaises(Interrupt):
                            scene.play("I gather what I can from the fight.")
                self.assertEqual(len(finds), 2)
                if stop != "before":
                    self.assertTrue(requests)
                    self.assertRegex(requests[0].lower(), r"the player finds: [^\n]*torch")
                    self.assertRegex(requests[0].lower(), r"left lying here [^\n]*ration")
                    self.assertNotIn("Kellan found a token.", requests[0])
                scene = self.game.reopen(opening=False)
                scene.recover_unshown()
                self.assertEqual([r["say"] for r in self.game.store.load_player("kellan").carried],
                                 ["Kellan found a token."])
                earlier = self.next_request(scene)
                for fact in finds:
                    self.assertEqual(earlier.count(fact), int(stop != "after"))
                other = "The earlier cord lies at the door."
                self.assertEqual(int(any(other in req for req in requests) and stop == "after") + earlier.count(other), 1)

    def test_two_receipts_at_capacity(self):
        scene = self.start("capacity")
        owner = scene.player_of(scene.acting)
        guest = simlib.stood_beside(scene, "kellan")
        cap = int(purse.P["carried_kept"])
        prior = [{"id": str(n), "town": "parth", "say": f"Earlier delivery {n}."} for n in range(cap)]
        owner.carried, guest.carried = list(prior), list(prior)
        scene.store.save_player(owner)
        scene.store.save_player(guest, "kellan")

        def receive(intent, text):
            for what in ("ruby", "sapphire"):
                result("gained", {"what": what}, of=scene.acting, line=what, say=what, carry=True)

        scene.on_look = receive
        self.game.crash_after_commit("action:look")
        with self.assertRaises(Interrupt):
            scene.play("I inspect the delivery.")
        self.game.reopen(opening=False)
        saved = self.game.store.load_player().carried
        self.assertEqual(saved[:-2], prior[2:])
        self.assertEqual([r["say"] for r in saved[-2:]], ["ruby", "sapphire"])
        self.assertEqual(self.game.store.load_player("kellan").carried, prior)

    def test_journeys(self):
        for stops, crash in ((["trading_square"], False), (["greywood"], False),
                             (["greywood", "parth"], False), (["greywood"], True)):
            observations = []
            for with_receipt in (False, True):
                with self.subTest(stops=stops, crash=crash, receipt=with_receipt):
                    scene = self.start(f"trip_{stops[-1]}_{int(crash)}_{int(with_receipt)}")
                    player = scene.player_of(scene.acting)
                    player.carried = [{"id": "potter:0", "town": "parth", "say": OFFER, "visible_to": ["npc:mara"]}]
                    if with_receipt:
                        player.carried.append({"id": "seal:0", "town": "parth", "say": SEAL, "receipt": True})
                    self.game.store.save_player(player)
                    scene.on_look = lambda intent, text: None
                    self.reader.mode = "offline"
                    self.reader.plan = [{"kind": "look"}] + [{"kind": "move", "destination": place} for place in stops]
                    if crash:
                        self.game.crash_after_commit("action:move")
                        with self.assertRaises(Interrupt):
                            scene.play("I check the counter and walk on.")
                    else:
                        scene.play("I check the counter and walk on.")
                    scene = self.game.reopen(opening=False)
                    player = self.game.store.load_player()
                    self.assertEqual(player.location, stops[-1])
                    saved = [r for r in player.carried if not r.get("receipt")]
                    still_in_town = stops == ["trading_square"]
                    self.assertEqual([r["say"] for r in player.carried if r.get("receipt")],
                                     [SEAL] if with_receipt and still_in_town else [])
                    audience = [v for _, say, v in scene.earlier_lines(scene.acting) if say == OFFER]
                    scene.recover_unshown()
                    earlier = self.next_request(scene)
                    observations.append((saved, audience, earlier.count(OFFER)))
                    self.assertEqual(earlier.count(SEAL), int(with_receipt and still_in_town))
            self.assertEqual(len(observations), 2)
            self.assertEqual(observations[0], observations[1], (stops, crash))
            saved, audience, offered = observations[0]
            self.assertEqual(bool(saved), crash or stops[-1] != "greywood")
            self.assertEqual(audience, [["npc:mara"]] if stops[-1] != "greywood" else [])
            self.assertEqual(offered, int(stops[-1] != "greywood"))


if __name__ == "__main__":
    unittest.main()
