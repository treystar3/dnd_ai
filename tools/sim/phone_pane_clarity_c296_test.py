"""(c296) A phone reader can trust a map tap, a Shop description and the comparison opened in Gear."""
import random
import sys
import unittest
from contextlib import closing
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import simlib
from core.models import ItemProperty
from engine import accessories, inventory, items, money, property as property_rules, regard, typed_trade
from phone_panes_c141_test import LIMITS, CharacterView, open_page, present, publish, with_phone_browser
from scenes import typed_market
from ui import console


class PhonePaneClarity(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.view = CharacterView(LIMITS)
        with simlib.install(simlib.Stub("warrior", 3)), closing(simlib.campaign(
                "phone_clarity_c296", seed=7, char_seed=3, minutes=120, location="trading_square")) as game:
            simlib.quiet_console()
            scene = game.scene
            scene.enter("trading_square")
            for npc in scene.present:
                regard.meet(npc, scene.acting, scene.minutes)
                game.store.save_npc(npc)
            char = scene.player_of(scene.acting).character
            char.inventory.extend(items.make("longsword", "common", 1, name=f"Iron blade {i}", material="iron")
                                  for i in range(8))
            dagger = items.make("dagger", "rare", 1)
            dagger.properties = [ItemProperty(modifies="ignite_chance", magnitude=11)]
            char.inventory.append(dagger)
            amulet = accessories.boss_relic("default", 70, random.Random(19))
            char.inventory.append(amulet)
            cls.amulet_uid = amulet.uid
            cls.pack_summary = items.summary(dagger)
            cls.gear = scene.gear_data()
            publish(cls.view, "#gear", "gear", cls.gear)
            console.put("panel", lambda name, data: publish(cls.view, "#" + name, name, data) or True)
            scene.show_map()
            with patch.dict(inventory.RULES, verify_purchase_authority=True):
                rows, goods = typed_market.catalog(scene, scene.acting)
                stock = next(r for r in rows if r.kind == "stock" and len(items.summary(goods[r.seller, r.kind, r.key][1])) > 90)
                item = goods[stock.seller, stock.kind, stock.key][1]
                cls.shelf_summary = scene.with_level(item, items.summary(item))
                terms = typed_trade.Quote(scene.acting, stock.place, stock.seller, stock.kind, stock.key, 1, stock.unit_price)
                cls.quoted_amount = money.words(terms.total)
                with scene.operation("test:offer", "the seller quotes a price"):
                    offer = typed_market.offer(scene, terms, item.name, binding=True)
                shop = scene.shop_data()
                listings = [row for seller in shop["sellers"] for row in seller["wares"] if row["key"] == stock.key]
                cls.shelf = next(row for row in listings if not row.get("quote_ref"))
                cls.quote = next(row for row in listings if row.get("quote_ref") == offer.ref)
                cls.sell = next(row for row in shop["sell"] if row["uid"] == dagger.uid)
            cls.relic = property_rules.relic_item(next(iter(property_rules.RELICS)))
            seller = goods[stock.seller, stock.kind, stock.key][0]
            with patch.object(scene, "stock_here", return_value=[(seller, cls.relic, stock.unit_price)]):
                cls.relic_detail = next(row["detail"] for shop in scene.shop_data()["sellers"]
                                        for row in shop["wares"] if row["key"] == cls.relic.uid)

    def test_shop_preserves_equipment_and_quote_details(self):
        self.assertGreater(len(self.pack_summary), 90)
        with self.subTest("shelf"):
            self.assertEqual(self.shelf["detail"], self.shelf_summary)
        with self.subTest("seller's quote"):
            self.assertIn(self.shelf_summary, self.quote["detail"])
            self.assertIn(self.quoted_amount, self.quote["detail"])
        with self.subTest("sell from pack"):
            self.assertEqual(self.sell["detail"], self.pack_summary)
        with self.subTest("authored relic"):
            self.assertIn(self.relic.description, self.relic_detail)
            self.assertIn(items.summary(self.relic), self.relic_detail)

    def open_pane(self, browser, name, width, height):
        page, _ = open_page(browser, width)
        page.set_viewport_size({"width": width, "height": height})
        present(page, self.view, main=False)
        page.get_by_role("button", name="Character information", exact=True).tap()
        page.get_by_role("dialog").get_by_role("button", name=name, exact=True).tap()
        return page

    def test_map_tap_selects_the_marker_under_the_finger(self):
        def check(browser):
            for width, height in ((390, 844), (320, 700)):
                with self.subTest(width=width), closing(self.open_pane(browser, "Map", width, height)) as page:
                    marker = page.locator(".mapnode.here [data-map-key]")
                    name = marker.get_attribute("aria-label")
                    info = page.locator(".mapinfo")
                    box = marker.bounding_box()
                    page.touchscreen.tap(round(box["x"] + box["width"] / 2) - 2, round(box["y"] + box["height"] / 2))
                    self.assertEqual(info.get_attribute("data-selection"), marker.get_attribute("data-map-key"))
                    self.assertEqual(info.locator(".nm").inner_text(), name)
                    self.assertAlmostEqual(marker.bounding_box()["y"], box["y"], delta=1)
                    self.assertFalse(info.get_by_role("button", name="Go").count())
                    marker.press("Enter")
                    marker.hover()
                    self.assertEqual(info.locator(".nm").inner_text(), name, "mouse hover still previews a place")
        with_phone_browser(check)

    def test_long_gear_card_reveals_the_comparison_at_large_type(self):
        def check(browser):
            from playwright.sync_api import expect

            with closing(self.open_pane(browser, "Gear", 320, 700)) as page:
                page.evaluate("document.documentElement.style.fontSize = '150%'")
                card = page.locator(f'#panes details[data-card="{self.amulet_uid}"]')
                summary = card.locator("summary")
                summary.evaluate("n => n.scrollIntoView({block:'end'})")
                summary.tap()
                expect(card.locator(".card-line").first).to_be_in_viewport(ratio=1, timeout=1000)
        with_phone_browser(check)

    def test_gear_choice_and_open_comparison_are_visible(self):
        def check(browser):
            from playwright.sync_api import expect

            for width, height in ((390, 844), (320, 700)):
                with self.subTest(width=width), closing(self.open_pane(browser, "Gear", width, height)) as page:
                    cards = page.locator("#panes .shoprow details")
                    expect(cards.first.locator("summary")).to_be_in_viewport(ratio=1, timeout=1000)
                    for index in (0, 7):
                        card = cards.nth(index)
                        summary = card.locator("summary")
                        summary.scroll_into_view_if_needed()
                        # A choice at the sheet's lower edge still brings its replacement and numeric change into view.
                        if index:
                            summary.evaluate("n => n.scrollIntoView({block:'end'})")
                        summary.tap()
                        expect(card.get_by_text("Main hand: replaces", exact=False)).to_be_in_viewport(ratio=1, timeout=1000)
                        expect(card.get_by_text("damage:", exact=False).first).to_be_in_viewport(ratio=1, timeout=1000)
                    self.assertEqual(page.locator("#panes .slotname").count(), len(self.gear["slots"]))
        with_phone_browser(check)


if __name__ == "__main__":
    unittest.main(verbosity=2)
