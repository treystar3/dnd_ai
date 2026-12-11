"""(c306) Saved items keep one physical holder and every material stack has units."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import simlib
from core.models import Character, Entity, Item, KeyItem
from engine import inventory, markers, objects, physical_placement, situation_parts
from npc.models import NPC
from storage.campaign import CampaignStore, PlaceState, PlayerState
from tools.turn_items import item_problems


def meal(uid, count=1, origin="prey_animal"):
    return Item(uid=uid, base="goods", good="hearty_meal", name="hearty meal", quantity=count, origin=origin)


def player(who):
    char = Character(id=who, name=who.title(), archetype="warrior", custom_class="fighter")
    return PlayerState(character=char, location="guild_house")


class TurnItems(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        self.store = CampaignStore.open_or_create("holdings", Path(self.folder.name))
        self.addCleanup(lambda: self.store.close())
        self.first = player("player")
        self.second = player("tara")
        self.smith = NPC(id="smith", name="Ines", people="human", role="smith", location="smithy")

    def save_holders(self):
        self.store.save_player(self.first)
        self.store.save_player(self.second, "tara")
        self.store.save_npc(self.smith)

    def ground(self, place, *items):
        state = PlaceState(id=place)
        for item in items:
            inventory.leave_on_ground(state, item, self.store.meta.minutes)
        self.store.save_place(state)

    def cart(self, *items):
        self.store.save_entity(Entity(ref="cart:c306", name="handcart", kind="support_carrier", owner="tara",
                                      place="guild_house", data={"cargo": [it.model_dump() for it in items]}))

    def assert_issue(self, problems, *parts):
        self.assertTrue(any(all(part in problem for part in parts) for problem in problems), (parts, problems))

    def test_split_stack_and_references_survive_reopen(self):
        bag = self.first.character.inventory
        bag.extend([meal("hunt", 4), meal("other-hunt", 3, "brute_beast")])
        piece = inventory.take_item(bag, bag[0], 2)
        self.assertEqual([it.quantity for it in bag], [2, 3])
        self.assertNotEqual(piece.uid, "hunt")
        self.ground("market", piece)
        self.first.character.equipment = {"main_hand": Item(uid="spear", base="spear", name="spear")}
        self.first.character.key_items = [KeyItem(id="hunt", name="seal")]
        self.second.character.key_items = [KeyItem(id="hunt", name="seal")]
        self.first.quests = [{"parcel_id": "hunt"}]
        self.first.party = [{"id": "rill", "name": "Rill", "given": ["hearty meal x2"]}]
        self.first.commissions = [{"npc": "smith", "item": meal("order").model_dump(), "ready": 120}]
        self.first.homes = {"parth": {"upgrades": ["cellar"]}}
        self.first.stash = [meal("cellar")]
        self.smith.stock = [meal("shop").model_dump()]
        self.smith.possessions = [meal("gift")]
        self.smith.possession_givers = {"gift": "player"}
        self.cart(meal("cargo"))
        self.save_holders()
        stock = situation_parts.give_stock(self.store, self.smith, "torch", 1, "situation", 1)
        self.assertEqual(situation_parts.take_stock(self.store, "smith", "torch", 1, 2), 1)
        self.assertEqual(self.store.load_entity(stock.ref).data["count"], 0)
        thing = objects.make(self.store, "market", "wooden reel", minute=3)
        self.assertEqual(objects.take(self.store, thing, "tara", 4), "")
        self.assertEqual(self.store.load_entity(thing.ref).place, "market")
        self.first.character.inventory.append(meal(thing.ref))
        self.store.save_player(self.first)
        self.store.save_combat(json.dumps({"fight": {"fighters": [{"weapon_uid": "spear"}]}}))
        self.store.journal(4, "sample", data={"item": meal("hunt").model_dump()})
        self.store.close()
        self.store = CampaignStore.open_or_create("holdings", Path(self.folder.name))
        changes = self.store._db.total_changes
        self.assertEqual(item_problems(self.store), [])
        self.assertEqual(self.store._db.total_changes, changes)

    def test_material_uid_is_unique_within_and_between_saved_holders(self):
        self.first.character.inventory = [meal("pack-floor"), meal("twice"), meal("twice"), meal("two-seats")]
        self.first.character.equipment = {"main_hand": meal("worn-gift")}
        self.second.character.inventory = [meal("two-seats")]
        self.first.stash = [meal("stored-order")]
        self.second.commissions = [{"npc": "smith", "item": meal("stored-order").model_dump()}]
        self.smith.possessions = [meal("worn-gift")]
        self.smith.stock = [meal("shop-cart").model_dump()]
        self.ground("east_bank", meal("pack-floor"), meal("two-floors"))
        self.ground("west_bank", meal("two-floors"))
        self.cart(meal("shop-cart"))
        self.save_holders()
        problems = item_problems(self.store)
        for parts in (("pack-floor", "pack", "east_bank"), ("twice", "pack"), ("two-seats", "player", "tara"),
                      ("stored-order", "stash", "commission"), ("worn-gift", "main_hand", "possessions"),
                      ("shop-cart", "stock", "cart:c306"), ("two-floors", "east_bank", "west_bank")):
            self.assert_issue(problems, *parts)
        self.assertEqual(len(problems), 7, problems)

    def test_bad_quantities_and_duplicate_keys_name_the_physical_record(self):
        self.first.character.inventory = [meal("empty-pack", 0)]
        self.second.character.key_items = [KeyItem(id="seal", name=name) for name in ("town seal", "guild seal")]
        self.smith.possessions = [meal("negative-gift", -3)]
        self.cart(meal("empty-cart", 0))
        self.ground("west_bank", meal("negative-floor", -2))
        self.save_holders()
        shelf = situation_parts.give_stock(self.store, self.smith, "torch", 2, "situation", 1)
        shelf.data["count"] = 0
        self.store.save_entity(shelf)
        problems = item_problems(self.store)
        for parts in (("empty-pack", "player", "0"), ("seal", "tara", "key"), ("negative-gift", "smith", "-3"),
                      ("empty-cart", "cart:c306", "0"), ("negative-floor", "west_bank", "-2"), (shelf.ref, "0")):
            self.assert_issue(problems, *parts)
        self.assertEqual(len(problems), 6, problems)

    def test_loose_object_cannot_be_both_carried_and_placed(self):
        self.save_holders()
        spool = objects.make(self.store, "market", "spool", minute=1)
        self.assertEqual(objects.take(self.store, spool, "tara", 2), "")
        spool.data["physical_item"] = {"relation": "fixed", "support": "press", "support_incarnation": 2}
        self.store.save_entity(spool)
        other = objects.make(self.store, "market", "spindle", minute=1)
        other.state = "carried"
        self.store.save_entity(other)
        problems = item_problems(self.store)
        self.assert_issue(problems, spool.ref, "tara", "press")
        self.assert_issue(problems, other.ref, "carried")
        self.assertEqual(len(problems), 2, problems)

    def test_floor_expiry_uses_the_saved_clock_without_pruning_rows(self):
        lifetime = inventory.RULES["ground_days"] * 1440
        self.store.meta.minutes = lifetime + 100
        self.first.character.inventory = [meal("faded"), meal("still-here")]
        self.save_holders()
        place = PlaceState(id="bank", ground=[{"minute": 100, "item": meal("faded").model_dump()},
                                             {"minute": 101, "item": meal("still-here").model_dump()}])
        self.store.save_place(place)
        self.store.meta.minutes = 0
        problems = item_problems(self.store)
        self.assert_issue(problems, "still-here", "pack", "bank")
        self.assertEqual(len(problems), 1, problems)
        self.assertEqual(self.store.load_place("bank").ground, place.ground)

    def test_direct_turn_uses_latest_holdings_of_only_its_actor(self):
        self.first.character.id = "nola"
        self.first.character.inventory = [meal("moved")]
        self.second.character.inventory = [meal("other")]
        self.save_holders()
        self.ground("west_bank", self.first.character.inventory.pop())
        self.assert_issue(item_problems(self.store), "moved", "nola", "west_bank")
        self.assertEqual(item_problems(self.store, live_player=self.first), [])
        self.first.stash = [meal("other")]
        self.first.character.inventory = [meal("live-only"), meal("live-only")]
        self.first.commissions = [{"npc": "smith", "item": meal("overlap").model_dump()}]
        self.first.character.equipment = {"main_hand": meal("overlap")}
        self.first.character.key_items = [KeyItem(id="seal", name=n) for n in ("copper seal", "brass seal")]
        problems = item_problems(self.store, live_player=self.first)
        for parts in (("other", "tara", "nola", "stash"), ("live-only", "twice", "nola pack"),
                      ("overlap", "commission", "main_hand"), ("seal", "nola", "keys")):
            self.assert_issue(problems, *parts)
        self.assertEqual(len(problems), 4, problems)
        self.assertEqual([i.uid for i in self.store.load_player().character.inventory], ["moved"])

    def test_loose_object_holder_must_exist_under_its_actual_id(self):
        self.first.character.id = "nola"
        self.save_holders()
        for holder in ("nola", "tara", "smith", "missing-traveler"):
            yarn = objects.make(self.store, "market", f"yarn for {holder}", minute=1)
            self.assertEqual(objects.take(self.store, yarn, holder, 2), "")
        objects.make(self.store, "market", "owned cedar", owner="cedar estate", minute=2)
        problems = item_problems(self.store)
        self.assert_issue(problems, yarn.ref, "missing-traveler")
        self.assertEqual(len(problems), 1, problems)

    def test_marker_and_native_surface_can_only_name_one_active_anchor(self):
        self.save_holders()
        spool = physical_placement.enroll_fixture(self.store, "guild_house", closure_ref="feature:shutters",
                    closure_name="green shutters", moving_name="shutter edge", frame_name="shutter jamb",
                    support_ref="feature:desk", support_name="clerk desk", item_ref="object:reel", item_name="bobbin")
        marker = dict(actor="tara", anchor="sight:guild_house:stairs", label="stairs", relation="under", posture="")
        spool.data["placement"] = marker
        self.store.save_entity(spool)
        self.assertTrue(markers.visible(self.store, spool, 0))
        self.assertEqual(item_problems(self.store), [], "the native floor has no second anchor")
        physical_placement._set(spool, "fixed", self.store.load_entity("feature:desk"))
        self.store.save_entity(spool)
        self.assert_issue(item_problems(self.store), spool.ref, "feature:desk", "sight:guild_house:stairs")
        for anchor in ("feature:desk", "feature:removed-stairs"):
            marker["anchor"] = anchor
            self.store.save_entity(spool)
            self.assertEqual(item_problems(self.store), [], anchor)

    def test_reordering_holdings_preserves_a_findings_identity_and_multiplicity(self):
        self.first.character.inventory = [meal("earlier"), meal("pack-stash"), meal("pack-order"), meal("pack-ground")]
        self.first.stash = [meal("earlier-stash"), meal("pack-stash")]
        self.first.commissions = [{"item": meal(uid).model_dump()} for uid in ("earlier-order", "pack-order")]
        self.first.character.key_items = [KeyItem(id=uid, name=uid) for uid in ("earlier-key", "seal", "seal")]
        self.ground("landing", meal("earlier-ground"), meal("pack-ground"))
        self.save_holders()
        before = item_problems(self.store)
        self.assertEqual(len(before), 4, before)
        self.first.character.inventory.pop(0)
        self.first.stash.pop(0)
        self.first.commissions.pop(0)
        self.first.character.key_items.pop(0)
        self.ground("landing", meal("pack-ground"))
        self.save_holders()
        self.assertCountEqual(item_problems(self.store), before)
        self.first.character.key_items.append(KeyItem(id="seal", name="silver seal"))
        self.save_holders()
        twice = [p for p in item_problems(self.store) if "seal" in p]
        self.assertEqual(len(twice), 2, twice)
        self.assertEqual(twice[0], twice[1])


if __name__ == "__main__":
    unittest.main(verbosity=2)
