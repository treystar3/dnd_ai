"""(c141) Opening a gameplay pane keeps the passage; a stale row cannot act on a different item."""
import sys
from contextlib import closing, redirect_stdout
from io import StringIO
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from phone_reading_c141_test import LIMITS, combat, open_page, passage, present, scroll_position, with_phone_browser
from ui.gui.projection import CharacterView


def publish(view, cmd, name, data):
    view.pane(cmd, [{"k": "side_begin", "cmd": cmd}, {"k": "panel", "name": name, "data": data}, {"k": "side_end"}])


def pane_freshness():
    view = CharacterView(LIMITS)
    publish(view, "#gear", "gear", {})
    view.record({"k": "prompt", "main": True, "menu": False})
    first = view.read(None)
    versions = first.get("fresh_panes", {})
    assert "#gear" in versions, "The phone cannot distinguish a current Gear pane from an old cached one."
    version = first["snapshot"]["panes"]["#gear"][0]["version"]
    assert versions == {"#gear": version}
    view.record({"k": "prompt", "main": True, "menu": False})
    cached = view.read(None)
    assert not cached["fresh_panes"] and "#gear" in cached["snapshot"]["panes"]
    publish(view, "#gear", "gear", {})
    view.record({"k": "prompt", "main": True, "menu": False})
    assert view.read(first["cursor"])["fresh_panes"]["#gear"] > version
    print("ok   old rows remain readable and only a new drawing can authorize actions at the next prompt")


def shown_gear(scene):
    from ui import console

    class GearPage(console.Channel):
        def panel(self, name, data):
            assert name == "gear"
            self.data = data
            return True

    page = GearPage()
    with console.use(page):
        scene.show_gear()
    return page.data


def stale_gear():
    from copy import deepcopy
    from engine import actor
    from storage.campaign import CampaignStore
    import simlib

    with simlib.install(simlib.Stub("warrior", 3)), closing(simlib.campaign("phone_pane_gear", seed=9, location="parth")) as game:
        scene = game.scene
        with actor.bind(scene.actor):
            who = scene.acting
            char = scene.player_of(who).character
            slot, worn = next((k, v) for k, v in char.equipment.items() if k == "main_hand")
            spare = deepcopy(worn)
            spare.uid = "pane-spare"
            char.inventory.append(spare)
            shown = shown_gear(scene)
            equip = next(x for x in shown["carried"] if x["uid"] == spare.uid)["equip_command"]
            off = next(x for x in shown["slots"] if x["slot"] == slot)["unequip_command"]
            replacement = deepcopy(worn)
            replacement.uid = "pane-replacement"
            char.equipment[slot] = replacement
            game.store.save_player(scene.player_of(who), who)
            scene.play(off)
            scene.play(equip)
            assert char.equipment[slot].uid == replacement.uid and spare in char.inventory
            current = next(x for x in shown_gear(scene)["carried"] if x["uid"] == spare.uid)
            scene.play(current["equip_command"])
            assert char.equipment[slot].uid == spare.uid and replacement in char.inventory
            folder = game.store.root
    with closing(CampaignStore.open_or_create(folder.name, folder.parent)) as reopened:
        assert reopened.load_player(who).character.equipment[slot].uid == "pane-spare"
    print("ok   stale equip and unequip preserve a replacement and a fresh tap survives reopening")


def guarded_rows():
    from copy import deepcopy
    from core.models import Passive
    from core.typed import gameplay
    from engine import actor, items, public_identity
    from ui.gui.bridge import echoed
    import simlib

    assert gameplay("#prepare 1, 2", phone=True) and gameplay("#bring 1, 2", phone=True)
    assert not gameplay("#disguise head as Blue Rook", phone=True)
    assert not echoed("#maproad southeast") and not echoed("#goroad northwest")
    with simlib.install(simlib.Stub("warrior", 3)), closing(simlib.campaign("phone_guarded_rows", seed=4, location="parth")) as game:
        scene = game.scene
        with actor.bind(scene.actor):
            state = scene.player_of(scene.acting)
            char = state.character
            bow = items.make("crossbow", "common", 1)
            hood = items.make("warded_hood", "common", 1)
            offhand = items.make(next(k for k, base in items.CATALOG.items() if base.slot == "off_hand" and base.hands != 2), "common", 1)
            char.inventory.append(bow)
            char.equipment.update(head=hood, off_hand=offhand)
            char.passives.append(Passive(id="mask", name="Second Face", description="", tier="light", mechanic=public_identity.KEY))
            gear = shown_gear(scene)
            command = next(x["equip_command"] for x in gear["carried"] if x["uid"] == bow.uid)
            alias = f"#disguise head@{hood.uid} as Blue Rook"
            view = CharacterView(LIMITS)
            publish(view, "#gear", "gear", gear)
            view.record({"k": "prompt", "main": True})
            source = {"cmd": "#gear", "version": view.fresh_panes["#gear"]}
            assert view.current_pane(source, alias) and not view.current_pane(source, "#disguise feet@missing as Blue Rook")
            assert hood.uid not in echoed(alias)
            char.equipment["off_hand"] = deepcopy(offhand)
            char.equipment["off_hand"].uid = "replacement"
            char.equipment["head"] = items.make("warded_hood", "common", 1)
            game.store.save_player(state, scene.acting)
            scene.play(command)
            scene.play(alias)
            assert char.equipment["off_hand"].uid == "replacement" and bow in char.inventory
            assert state.public_persona is None
            scene.play(f"#disguise head@{char.equipment['head'].uid} as Blue Rook")
            assert state.public_persona.name == "Blue Rook"
            scene.play(next(x["equip_command"] for x in shown_gear(scene)["carried"] if x["uid"] == bow.uid))
            assert "off_hand" not in char.equipment and char.equipment["main_hand"].uid == bow.uid


def touch_panes(browser):
    from playwright.sync_api import expect

    page, posts = open_page(browser, width=320)
    view = CharacterView(LIMITS)
    for i in range(16):
        passage(view, f"Passage {i}. " + "The road follows the river. " * 8)
    inventory = {"actor": "ranger", "purse": "12 copper", "count": 3, "cap": 20, "groups": ["goods"], "keys": [],
                 "items": [{"uid": "draught-7", "name": "Healing draught", "group": "goods", "qty": 3,
                            "use": "Healing draught", "value": "4 copper"}]}
    publish(view, "#inventory", "inventory", inventory)
    view.record({"k": "prompt", "main": True, "menu": False})
    present(page, view)
    page.locator("#line").fill("I wait by the river.")
    page.locator("#reading").evaluate("(node) => node.scrollTop = 180")
    before = scroll_position(page)
    page.get_by_role("button", name="Character information", exact=True).click(timeout=1500)
    sheet = page.get_by_role("dialog")
    for label in ("Inventory", "Gear", "Shop", "Journal", "Story", "Map", "Places", "Board"):
        expect(sheet.get_by_role("button", name=label, exact=True)).to_be_visible()
    expect(sheet.get_by_role("button", name="Settings")).to_have_count(0)
    sheet.get_by_role("button", name="Inventory", exact=True).click()
    for text in ("12 copper", "3/20", "×3", "4 copper"):
        expect(sheet).to_contain_text(text)
    expect(sheet.get_by_role("button", name="Use", exact=True)).to_be_enabled()
    view.record({"k": "prompt", "main": True, "menu": False})
    present(page, view)
    expect(sheet.get_by_role("button", name="Use", exact=True)).to_be_disabled()
    assert not posts
    sheet.get_by_role("button", name="Close", exact=True).click()
    assert abs(scroll_position(page) - before) <= 2 and page.locator("#line").input_value() == "I wait by the river."
    print("ok   a touch user can discover a cached pane, read its real counts and prices, and return to their passage and draft")
    page.close()


def reordered_tales():
    from unittest.mock import patch
    import simlib
    from engine import actor, checks

    with simlib.install(simlib.Stub("warrior", 3)), closing(simlib.campaign("phone_tale_rows", seed=7, minutes=120, location="trading_square")) as game:
        scene = game.scene
        with actor.bind(scene.actor):
            scene.enter("trading_square")
            scene.standing_report("contract_done", None, "an earlier contract")
            state = game.store.load_world_state()
            tale = next(entry for entry in state["news"] if entry.get("deed"))
            tale["deed"]["twisted"] = True
            game.store.save_world_state(state)
            row = next(r for r in scene.standing_data()["rumors"] if r["deed"] == tale["deed"]["id"])
            choice = f"#correct {row['n']} {row['deed']}"
            scene.advance(1)
            scene.standing_report("contract_done", None, "the next contract")
            reordered = scene.standing_data()["rumors"]
            assert reordered[row["n"] - 1]["deed"] != row["deed"]
            before = scene.minutes
            scene.play(choice)
            assert scene.minutes == before and scene.standing_data()["rumors"] == reordered
            now = next(r for r in reordered if r["deed"] == row["deed"])
            with patch.object(checks, "roll", return_value=("success", 1)):
                scene.play(f"#correct {now['n']} {now['deed']}")
            assert scene.minutes > before and not next(r for r in scene.standing_data()["rumors"] if r["deed"] == row["deed"])["twisted"]


def live_drawings():
    import simlib
    from engine import actor
    from ui.gui.bridge import Bridge

    with simlib.install(simlib.Stub("warrior", 3)), closing(simlib.campaign("phone_pane_drawings", seed=7, location="trading_square")) as game, closing(Bridge()) as bridge:
        scene = game.scene
        bridge.install()
        try:
            with bridge.campaign(game.name, scene.acting), actor.bind(scene.actor):
                scene.enter("trading_square")
                commands = ("character", "stats", "inventory", "gear", "journal", "quests", "map", "exits", "party",
                            "standing", "arc", "dungeon", "home", "shop", "stash", "board", "book", "rumors")
                for cmd in commands:
                    scene.play("#" + cmd)
                view = bridge._views[scene.acting]
                view.record({"k": "prompt", "main": True})
                assert all("#" + cmd in view.panes for cmd in commands), set(commands) - {k[1:] for k in view.panes}
                return view
        finally:
            bridge.uninstall()


def all_panes(browser, view):
    from playwright.sync_api import expect

    page, posts = open_page(browser)
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    present(page, view)
    page.locator("#pane-open").click()
    sheet = page.get_by_role("dialog")
    choices = sheet.locator("#pane-choices button")
    assert choices.count() == len(view.panes)
    for name in choices.all_text_contents():
        sheet.get_by_role("button", name=name, exact=True).click()
        expect(sheet.locator("h2")).to_have_text(name)
        assert sheet.locator("#panes").inner_text().strip(), name
        if name == "Map":
            points = sheet.locator(".mapsvg [data-map-key]")
            assert points.count()
            point = sheet.locator(".mapnode button, .mapnode [role=button]").first
            point.focus()
            point.press("Enter")
            selected = sheet.locator(".mapinfo").inner_text()
            assert selected and "tap a place" not in selected
            present(page, view)
            expect(point).to_be_focused()
            assert sheet.locator(".mapinfo").inner_text() == selected
            road = sheet.locator("[data-map-key^='road:']").first
            if road.count():
                road.press("Enter")
                expect(sheet.locator(".mapinfo")).to_have_text(road.get_attribute("aria-label"))
        sheet.locator("#pane-back").click()
    sheet.get_by_role("button", name="Map", exact=True).click()
    page.evaluate("() => { window.travel = []; sendInput = (...args) => window.travel.push(args); }")
    routes = sheet.locator(".mapsvg [data-map-key^='way:']")
    if not routes.count():
        routes = sheet.locator(".mapnode:not(.here) [data-map-key]")
    routes.first.press("Enter")
    go = sheet.get_by_role("button", name="Go", exact=True)
    go.click()
    confirm = sheet.get_by_role("button", name="Sure?", exact=True)
    if confirm.is_visible():
        confirm.click()
    travel = page.evaluate("window.travel")
    assert len(travel) == 1 and travel[0][0].split()[0] in ("#mapgo", "#maproad")
    page.evaluate("hideGame('Playing on another screen', true)")
    combat(view, [])
    view.record({"k": "prompt", "main": True})
    present(page, view, prompt=8)
    expect(sheet).not_to_be_visible()
    expect(page.get_by_role("button", name="Combat", exact=True)).to_be_visible()
    expect(page.locator("#line")).to_be_focused()
    assert page.evaluate("window.travel") == travel
    assert not errors and not posts, (errors, posts)
    page.close()
    print("ok   every phone pane displays an actual game drawing and local inspection spends no prompt")


def pane_lifecycle(browser):
    from playwright.sync_api import expect

    page, posts = open_page(browser)
    view = CharacterView(LIMITS)
    party = {"companions": [{"id": "birch", "name": "Birch", "role": "companion", "level": 2, "hp": 7,
                           "damage": 2, "armor": 1, "ward": 0, "state": "Ready", "ok": True}],
             "adventurers": []}
    publish(view, "#party", "party", party)
    publish(view, "#gear", "gear", {"slots": [], "carried": []})
    view.pane("#rumors", [{"k": "side_begin", "cmd": "#rumors"}, {"k": "text", "text": "A tale in town."}, {"k": "side_end"}])
    view.record({"k": "prompt", "main": False})
    present(page, view, main=False)
    page.locator("#pane-open").click()
    page.get_by_role("button", name="Rumors", exact=True).click()
    expect(page.locator("#panes")).to_have_text("A tale in town.")
    page.locator("#pane-back").click()
    page.get_by_role("button", name="Party", exact=True).click()
    entry = page.locator("input[data-draft]")
    entry.fill("Rook")
    page.evaluate("() => { window.sent = []; sendInput = (...args) => window.sent.push(args); }")
    view.record({"k": "prompt", "main": True})
    present(page, view)
    expect(entry).to_be_focused()
    assert entry.input_value() == "Rook" and not page.evaluate("window.sent"), (entry.input_value(), page.evaluate("window.sent"))
    present(page, view)
    expect(entry).to_be_focused()
    publish(view, "#party", "party", party)
    view.record({"k": "prompt", "main": True})
    present(page, view)
    assert entry.input_value() == "Rook"
    page.evaluate("hideGame('Playing on another screen', true)")
    present(page, view)
    assert entry.input_value() == "Rook"
    entry.press("Enter")
    sent = page.evaluate("window.sent")
    assert sent == [["#compname birch Rook", {"cmd": "#party", "version": view.fresh_panes["#party"]}]], sent
    view.record({"k": "prompt", "main": False})
    present(page, view, main=False, prompt=8)
    expect(page.locator("#pane-sheet")).not_to_be_visible()
    expect(page.locator("#line")).to_be_focused()
    assert page.evaluate("window.sent") == sent
    view.record({"k": "prompt", "main": True})
    present(page, view, prompt=9)
    page.locator("#pane-open").click()
    page.get_by_role("button", name="Standing", exact=True).click()
    assert page.evaluate("window.sent.at(-1)") == ["#standing"]
    assert "A tale in town" not in page.locator("#panes").inner_text()
    present(page, CharacterView(LIMITS), who="other")
    expect(page.locator("#pane-sheet")).not_to_be_visible()
    assert "Rook" not in page.locator("#panes").inner_text() and not posts
    page.close()
    print("ok   cached inspection is passive, drafts survive redraw and reconnect, and the current row authorizes one action")


def main():
    pane_freshness()
    with redirect_stdout(StringIO()):
        stale_gear()
        guarded_rows()
        reordered_tales()
        drawings = live_drawings()
    print("ok   guarded gear, off-hand comparisons and disguise choices survive the display handoff")

    def play(browser):
        touch_panes(browser)
        all_panes(browser, drawings)
        pane_lifecycle(browser)

    with_phone_browser(play)


if __name__ == "__main__":
    main()
