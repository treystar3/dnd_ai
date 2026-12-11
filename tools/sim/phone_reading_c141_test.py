"""(c141) A phone reader can inspect a fight and return to the same words without taking a turn."""
import os
import sys
from contextlib import closing
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from ui.gui.projection import CharacterView

WEB = ROOT / "ui" / "gui" / "web"
ORIGIN = "https://meravia.test"
LIMITS = {"replay_events": 128, "story_groups": 64, "fight_hits": 3}


def passage(view, text, kind="narration"):
    view.passage([{"k": "text", "pane": "main", "kind": kind, "text": text}])


def present(page, view, after=None, who="ranger", main=True, prompt=7):
    data = view.read(after)
    data.update(control={"campaign_id": "home", "character_id": who, "epoch": "game", "prompt": prompt},
                ready="view", prompt={"main": main}, max_hits=LIMITS["fight_hits"])
    page.evaluate("(view) => show(view)", data)
    return view.cursor


def combat(view, hits, moves=(), over=""):
    view.record({"k": "combat", "data": {"round": 2, "over": over, "enemies": [], "allies": [],
                 "you": {"name": "Ranger", "hp": 8, "max_hp": 10}, "hits": hits, "moves": list(moves)}})


def hit(ident, name, figure, note):
    return {"id": ident, "round": 2, "att": "Ranger", "dfn": "Sentinel", "label": name, "outcome": "hit",
            "figure": figure, "note": note, "roll": 71, "need": 55, "chance": 46, "crit_need": 100, "final": 5}


def open_page(browser, width=390):
    page = browser.new_page(viewport={"width": width, "height": 844}, is_mobile=True, has_touch=True)
    posts = []

    def serve(route):
        if route.request.method != "GET":
            posts.append(route.request.url)
            route.abort()
            return
        path = urlsplit(route.request.url).path
        asset = WEB / (path.removeprefix("/") or "phone.html")
        types = {".html": "text/html", ".js": "application/javascript", ".css": "text/css", ".jpg": "image/jpeg"}
        if asset.parent != WEB or asset.suffix not in types:
            route.fulfill(status=404)
            return
        route.fulfill(path=asset, content_type=types[asset.suffix])

    page.route(ORIGIN + "/**", serve)
    page.goto(ORIGIN)
    page.get_by_text("Scan the QR code on your PC.", exact=True).wait_for()
    return page, posts


def scroll_position(page):
    return page.locator("#reading").evaluate("(node) => node.scrollTop")


def fight_prices():
    import simlib
    from engine import actor, combat as rules
    from scenes.combat_scene import CombatScene

    with simlib.install(simlib.Stub("warrior", 3)), closing(simlib.campaign("phone_card_cost", seed=6, char_seed=3, location="parth")) as game:
        world = game.scene
        with actor.bind(world.actor):
            world.player_of(world.acting).character.level = 8
            wolf = world.world.bestiary["wolf"]
            foe = rules.fighter_from_creature(wolf, 3, "normal", "e1", "wolf")
            scene = CombatScene.begin(world, wolf, [foe], "A")
            fighter = scene.acting_fighter()
            for move, card in zip(fighter.moves, scene.pane_data()["moves"], strict=True):
                price = rules.cost_of(fighter, move, scene.fight)
                assert card["cost"] == price
                assert f"{price} {move.resource}" in card["tip"][1][1].split(" · "), (card["name"], card["cost"], card["tip"][1][1])
            move = fighter.moves[0]
            fighter.legendary["overcast"] = 1
            for remaining in (1, 2):
                fighter.cooldowns[move.id] = remaining
                card = scene.pane_data()["moves"][0]
                preview = scene.service.turn_ahead(scene.fight, fighter.id).fight
                acting = preview.get(fighter.id)
                assert card["cost"] == rules.cost_of(acting, move, preview), (remaining, card["cost"])
                assert card["ready"] == (rules.can_use(acting, move, preview) is None)
                assert fighter.cooldowns[move.id] == remaining
    print("ok   each ability in a real fight quotes the price the engine will charge")


def combat_reading(browser):
    from playwright.sync_api import expect

    page, posts = open_page(browser)
    view = CharacterView(LIMITS)
    first = hit("1-2-1", "Shield strike", "(5)", "The blow catches the rim.")
    first["defence"] = {"kind": "physical", "protection": 3, "reduction": 10, "after": 5}
    last = hit("1-2-i1", "Mend", "(+3)", "The cut closes.")
    last.update(outcome="heal", final=3, extras=[["Salve", 3]])
    move = {"id": "ward", "name": "Stone Ward", "ready": False, "reason": "ready in 2 turns", "resource": "mana", "cost": 3,
            "tip": [["h", "Stone Ward"], ["dim", "3 mana"], ["", "Shelters an ally until the next blow."]]}
    for _ in range(16):
        passage(view, "Rain gathers on the steps. " * 8)
    passage(view, "The shield rings ⟦1-2-1|(5)⟧. A cut closes ⟦1-2-i1|(+3)⟧.")
    combat(view, [first, last], [move])
    cursor = present(page, view)
    story = page.locator("#story")
    assert "⟦" not in story.inner_text(), "engine hit markers reached the reader"
    expect(story.get_by_role("button", name="5", exact=True)).to_be_visible()
    expect(story.get_by_role("button", name="+3", exact=True)).to_be_visible()
    page.locator("#line").fill("I stand my ground")
    page.locator("#reading").evaluate("(node) => node.scrollTop = 190")
    before = scroll_position(page)
    page.get_by_role("button", name="Combat", exact=True).click()
    sheet = page.get_by_role("dialog", name="Combat", exact=True)
    expect(sheet).to_be_visible()
    expect(sheet.get_by_role("meter", name="You HP")).to_have_attribute("value", "8")
    sheet.get_by_text("Stone Ward", exact=True).first.click()
    expect(sheet.get_by_text("Shelters an ally until the next blow.", exact=True)).to_be_visible()
    expect(sheet.get_by_text("3 mana", exact=True).first).to_be_visible()
    sheet.get_by_role("button", name="Close", exact=True).click()
    expect(sheet).to_be_hidden()
    assert abs(scroll_position(page) - before) <= 2 and page.locator("#line").input_value() == "I stand my ground"
    print("ok   ability inspection returns to the same passage and draft")

    story.get_by_role("button", name="+3", exact=True).focus()
    page.keyboard.press("Enter")
    expect(sheet.get_by_text("Restored: 3", exact=True)).to_be_visible()
    expect(sheet.get_by_text("Salve: 3", exact=True)).to_be_visible()
    present(page, view)
    expect(sheet.get_by_text("Restored: 3", exact=True)).to_be_visible()
    expect(sheet.locator("#hits details[open] > summary")).to_be_focused()
    page.keyboard.press("Escape")
    expect(sheet).to_be_hidden()
    expect(story.get_by_role("button", name="+3", exact=True)).to_be_focused()
    story.get_by_role("button", name="5", exact=True).click()
    expect(sheet.get_by_text("Defence (physical): armour 3", exact=True)).to_be_visible()
    expect(sheet.get_by_text("Taken after defence: 5", exact=True)).to_be_visible()
    page.keyboard.press("Escape")

    final = hit("1-3-1", "Counter", "(2)", "The guard yields.")
    final["round"] = 3
    for _ in range(2):
        combat(view, [final], over="victory")
        cursor = present(page, view, cursor)
    view.record({"k": "combat_end"})
    cursor = present(page, view, cursor)
    page.get_by_role("button", name="Last fight", exact=True).click()
    expect(sheet.get_by_text("Stone Ward", exact=True)).to_have_count(0)
    log = sheet.locator("#hits")
    assert all(name in log.text_content() for name in ("Shield strike", "Mend", "Counter")), "a repeated final view dropped earlier hits"
    sheet.get_by_role("button", name="Close", exact=True).click()
    combat(view, [hit("2-1-1", "Parry", "(1)", "A fresh fight.")])
    cursor = present(page, view, cursor)
    assert not story.get_by_role("button", name="+3", exact=True).count() or story.get_by_role("button", name="+3", exact=True).is_disabled()
    expect(story).to_contain_text("A cut closes +3.")
    print("ok   keyboard inspection opens the right hit; finished and replaced fights retain only available details")

    page.get_by_role("button", name="Combat", exact=True).click()
    present(page, CharacterView(LIMITS), who="scribe")
    assert not page.locator("dialog[open]").count()
    expect(page.get_by_role("button", name="Combat", exact=True)).to_have_count(0)
    assert "Shield strike" not in page.locator("body").inner_text() and not page.locator("#line").input_value()
    assert not posts, "inspecting sent a request to the game"
    print("ok   a different viewer receives no prior fight or draft; inspecting sends no action")
    page.close()


def character_reading(browser):
    from playwright.sync_api import expect
    from ui.console import ABIL_MARK, ATTR_MARK, EQUIP_MARK

    page, posts = open_page(browser)
    view = CharacterView(LIMITS)
    card = {"attrs": [{"label": "DEX", "value": 14, "bonus": 2}], "worn": [{"name": "Reed cloak", "slot": "back"}],
            "actions": [{"label": "Call the quarry", "token": "private-token"}], "quarry": {"label": "Greenbank sentinel", "bearing": "east"},
            "abilities": [{"name": "Iron Leaf (in book)", "brought": False, "tip": [["h", "Iron Leaf"], ["", "A guard of leaves."]]}],
            "passives": [{"name": "River step", "tip": [["h", "River step"], ["", "Sure footing on wet stone."]]}]}
    view.pane("#character", [{"k": "side_begin", "cmd": "#character"}, {"k": "panel", "name": "character", "data": card},
                            {"k": "text", "pane": "side", "text": "\n".join(("Ranger", ATTR_MARK, EQUIP_MARK, ABIL_MARK))},
                            {"k": "side_end"}])
    view.record({"k": "prompt", "main": True})
    present(page, view)
    panel = page.locator("#panes")
    page.get_by_role("button", name="Character information", exact=True).click()
    page.get_by_role("button", name="Character", exact=True).click()
    assert "@@" not in panel.inner_text()
    expect(panel).to_contain_text("14")
    expect(panel).to_contain_text("Reed cloak")
    expect(panel).to_contain_text("Call the quarry")
    expect(panel).to_contain_text("Greenbank sentinel")
    expect(panel).to_contain_text("(+2)")
    for name, words in (("Iron Leaf (in book)", "A guard of leaves."), ("River step", "Sure footing on wet stone.")):
        panel.get_by_text(name, exact=True).first.click()
        expect(panel.get_by_text(words, exact=True)).to_be_visible()
    present(page, view)
    expect(panel.get_by_text("Sure footing on wet stone.", exact=True)).to_be_visible()
    expect(panel.locator("summary").filter(has_text="River step")).to_be_focused()
    assert not posts
    print("ok   character abilities, in-book moves and passives retain their own touch cards")
    page.close()


def long_reading(browser):
    from playwright.sync_api import expect

    page, _ = open_page(browser, width=320)
    page.locator("html").evaluate("(node) => node.style.fontSize = '150%'")
    view = CharacterView(LIMITS)
    for number in range(14):
        passage(view, f"Passage {number + 1}. " + "Footsteps pass under the window. " * 5)
    cursor = present(page, view)
    reading = page.locator("#reading")
    reading.evaluate("(node) => node.scrollTop = 155")
    before = scroll_position(page)
    passage(view, "A bell rings from the river. " * 24)
    view.pane("#inventory", [{"k": "side_begin", "cmd": "#inventory"}, {"k": "text", "pane": "side", "text": "A long inventory.\n" * 80}, {"k": "side_end"}])
    present(page, view, cursor)
    assert abs(scroll_position(page) - before) <= 2
    more = page.get_by_role("button", name="New text below")
    expect(more).to_be_visible()
    page.get_by_role("button", name="Character information", exact=True).click()
    page.get_by_role("button", name="Inventory", exact=True).click()
    expect(page.locator("#panes")).to_contain_text("A long inventory.")
    page.get_by_role("button", name="Close", exact=True).click()
    page.evaluate("""() => {
        Object.defineProperty(visualViewport, 'height', {value: 410, configurable: true});
        visualViewport.dispatchEvent(new Event('resize'));
    }""")
    page.wait_for_function("document.querySelector('#form').getBoundingClientRect().bottom <= 411")
    assert abs(scroll_position(page) - before) <= 2
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    more.click()
    assert scroll_position(page) > before
    assert page.locator("#story > :last-child").evaluate("""node => {
        const r = node.getBoundingClientRect(), box = document.querySelector('#reading').getBoundingClientRect();
        return r.bottom > box.top && r.top < box.bottom;
    }""")
    print("ok   large text, new story and a reduced visual viewport keep the reading line and composer within reach")
    page.close()


def reading_position(browser):
    from playwright.sync_api import expect

    page, _ = open_page(browser)
    view = CharacterView(LIMITS)
    for _ in range(6):
        passage(view, "The rain darkens the stone. " * 10)
    passage(view, "Each stair is worn smooth. " * 120)
    combat(view, [])
    cursor = present(page, view)
    reading = page.locator("#reading")
    reading.evaluate("(node) => node.scrollTop = node.scrollHeight")
    end = scroll_position(page)
    assert end > 1000
    page.evaluate("() => hideGame('Disconnected')")
    present(page, view)
    assert abs(end - scroll_position(page)) <= 2, "resume moved the last line of a long passage"
    page.get_by_role("button", name="Combat", exact=True).click()
    passage(view, "A rope ladder drops. " * 110)
    cursor = present(page, view, cursor)
    expect(page.get_by_role("dialog")).to_be_visible()
    page.get_by_role("button", name="Close").click()
    assert abs(end - scroll_position(page)) <= 2, "arriving text moved the story behind the sheet"
    passage(view, "The bell goes quiet.")
    present(page, view, cursor)
    page.evaluate("() => hideGame('Disconnected')")
    present(page, view)
    assert abs(end - scroll_position(page)) <= 2
    more = page.get_by_role("button", name="New text below")
    expect(more).to_be_visible()
    more.click()
    assert page.get_by_text("The bell goes quiet.").evaluate("""node => {
        const r = node.getBoundingClientRect(), frame = document.querySelector('#reading').getBoundingClientRect();
        return r.top >= frame.top - 1 && r.bottom <= frame.bottom + 1;
    }"""), "the return control stopped before the latest passage"
    cursor = view.cursor
    view.passage([{"k": "text", "pane": "main", "kind": "narration", "text": words}
                  for words in ("\n", "A heron crosses\nthe marsh. " * 80, "You hear its wings.", "\n")])
    present(page, view, cursor)
    heron = page.locator("#story p").filter(has_text="A heron crosses")
    assert heron.evaluate("""node => {
        const top = node.getBoundingClientRect().top, frame = document.querySelector('#reading').getBoundingClientRect();
        return top >= frame.top - 2 && top < frame.bottom - 20 && node.textContent.includes('crosses the marsh.');
    }"""), "the reader followed a blank spacer or kept the terminal's line wrapping"
    fresh, _ = open_page(browser)
    present(fresh, view)
    assert fresh.locator("#story p").filter(has_text="A heron crosses").evaluate("""node => {
        const top = node.getBoundingClientRect().top, frame = document.querySelector('#reading').getBoundingClientRect();
        return top >= frame.top - 2 && top < frame.bottom - 20;
    }"""), "fresh takeover skipped the beginning of the latest narration"
    fresh.close()
    print("ok   a locked phone and an open sheet preserve the last line; the return control reaches the newest passage")
    page.close()


def with_phone_browser(check):
    try:
        from playwright.sync_api import Error, sync_playwright
    except ImportError:
        if os.getenv("MERAVIA_REQUIRE_PHONE_BROWSER"):
            raise
        print("SKIP phone rendering requires Playwright")
        return
    with sync_playwright() as driver:
        try:
            browser = driver.chromium.launch(channel="msedge" if os.name == "nt" else "chromium", headless=True)
        except Error as error:
            missing = "distribution 'msedge' is not found" in str(error).lower() or "executable doesn't exist" in str(error).lower()
            if not missing or os.getenv("MERAVIA_REQUIRE_PHONE_BROWSER"):
                raise
            print("SKIP phone rendering requires a browser")
            return
        try:
            check(browser)
        finally:
            browser.close()
    print("ALL PASS")


def main():
    fight_prices()

    def reading(browser):
        combat_reading(browser)
        character_reading(browser)
        long_reading(browser)
        reading_position(browser)

    with_phone_browser(reading)


if __name__ == "__main__":
    main()
