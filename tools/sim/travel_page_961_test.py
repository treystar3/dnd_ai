"""(f961) The phone layer over the window's own pages at phone sizes, in WebKit and Chromium: the home page, every step of creation,
the story, the panes, the map and the menu fit the screen and work by touch; drafts survive; and the menu is there even when the
optional touch script never arrives. No game, network or model. The two rendering checks need Playwright and its browsers
(PLAYWRIGHT_BROWSERS_PATH), and are skipped without them.
Run: python tools/sim/travel_page_961_test.py"""
from importlib.util import find_spec
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[2]
WEB = ROOT / "ui" / "gui" / "web"
sys.path.insert(0, str(ROOT))


class Touch(unittest.TestCase):
    def test_travel_assets(self):
        css, js = WEB / "travel.css", WEB / "travel_touch.js"
        self.assertTrue(css.is_file() and js.is_file())
        self.assertNotIn("@font-face", css.read_text(encoding="utf8"))
        if shutil.which("node"):
            for script in (js, WEB / "travel_link.js"):
                subprocess.run(["node", "--check", str(script)], check=True, timeout=10)

    @unittest.skipUnless(os.environ.get("PLAYWRIGHT_BROWSERS_PATH") and find_spec("playwright"),
                         "Optional phone rendering check")
    def test_touch_rendering(self):
        from playwright.sync_api import sync_playwright
        with sync_playwright() as playwright:
            for engine, width in [(playwright.webkit, 320), (playwright.webkit, 390), (playwright.chromium, 393)]:
                with self.subTest(engine=engine.name, width=width):
                    browser = engine.launch(headless=True)
                    try:
                        self.rehearse(browser.new_page(viewport={"width": width, "height": 640},
                                                        has_touch=True, is_mobile=True))
                    finally:
                        browser.close()

    @unittest.skipUnless(os.environ.get("PLAYWRIGHT_BROWSERS_PATH") and find_spec("playwright"),
                         "Optional phone rendering check")
    def test_unavailable_touch_script(self):
        from playwright.sync_api import sync_playwright
        from ui.gui.travel import Window
        from urllib.parse import urlsplit
        html = Window("game.test", "local", lambda: "").page("fixture")
        with sync_playwright() as pw:
            for engine in (pw.webkit, pw.chromium):
                with self.subTest(engine=engine.name):
                    browser = engine.launch(headless=True)
                    try:
                        page = browser.new_page(viewport={"width":402,"height":874}, is_mobile=True, has_touch=True)
                        page.set_default_timeout(3500)
                        errors = []
                        page.on("pageerror", lambda e: errors.append(str(e)))
                        def respond(route):
                            path = urlsplit(route.request.url).path
                            if path == "/":
                                return route.fulfill(body=html, content_type="text/html")
                            if path == "/travel_touch.js":
                                return route.abort()
                            return route.fulfill(path=WEB / path[1:])
                        page.route("**/*", respond)
                        page.add_init_script("""window.fetch = async path => {
                            if (path === '/prefs') return Response.json({});
                            if (path === '/turns?after=0') return Response.json({
                                ready:'1', cursor:1, events:[{k:'home_end'}, {k:'prompt', revision:'1',main:true,menu:true}]});
                            return new Promise(() => {});
                        }""")
                        page.goto("https://game.test/")
                        page.wait_for_function("state.prompt")
                        page.locator("#input").fill("M")
                        page.locator("#input").blur()
                        self.assertTrue(page.locator("#travel-menu").is_visible())
                        page.locator("#travel-menu").tap()
                        page.locator('#buttons [data-cmd="#settings"]').tap()
                        self.assertTrue(page.locator("#sidebody .settings").is_visible())
                        page.locator("#travel-close").tap()
                        self.assertEqual(page.locator("#input").input_value(), "M")
                        self.assertFalse(errors, errors)
                    finally:
                        browser.close()

    def rehearse(self, page):
        from engine import look
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.set_default_timeout(4000)
        page.route("**/*", lambda r: r.abort())
        html = (WEB / "index.html").read_text(encoding="utf8")
        page.set_content(re.sub(r"<script.*?</script>|<link[^>]*>", "", html, flags=re.S))
        for asset in ("style.css", "map.css", "travel.css"):
            page.add_style_tag(path=WEB / asset)
        page.add_script_tag(path=WEB / "travel_link.js")
        for asset in ("game_panes.js", "combat_hit.js", "phone_outcomes.js", "desktop_phone.js", "app.js", "travel_touch.js"):
            js = (WEB / asset).read_text(encoding="utf8")
            page.add_script_tag(content=js.replace("\nstart();", "\n"))
        page.evaluate("""() => {
            window.fetch = () => new Promise(() => {});
            window.travelListen();
            window.sent = [];
            window.api = async (url, data) => { if (url === '/input') sent.push(data.text); return {ok:true}; };
            window.promptPage = () => handle({k:'prompt',main:true,menu:true});
            showHome({title:'Meravia',subtitle:'A tale of gifts unforgiven',saves:[]});
            promptPage();
        }""")

        def fits(selector):
            self.assertTrue(page.locator(selector).evaluate("n => n.scrollWidth <= n.clientWidth + 1"), selector)

        def create(**step):
            page.evaluate("d => { showCreation(d); promptPage(); }", dict(tabs=[["a", "You"]], tab="a", **step))
            fits("#creation")

        fits("#homepage")
        create(step="who", who=look.page())
        page.locator(".cr-look .cr-chip:not(.on)").last.scroll_into_view_if_needed()
        self.assertGreater(page.locator("#creation").evaluate("n => n.scrollTop"), 100)
        page.locator(".cr-look .cr-chip:not(.on):enabled").last.tap()
        self.assertGreater(page.locator("#creation").evaluate("n => n.scrollTop"), 100)
        create(step="name", ask={"label": "Name", "button": "Continue", "send": "create:name"})
        page.locator(".cr-text").fill("Iris")
        page.evaluate("handle({k:'prompt',main:false,menu:false})")
        self.assertFalse(page.locator("#travel-leave").is_visible())
        page.evaluate("handle({k:'prompt',main:false,menu:true})")
        self.assertTrue(page.locator("#travel-leave").is_visible())
        page.locator("#travel-leave").tap()
        page.locator("#travel-stay").tap()
        self.assertEqual(page.evaluate("sent.length"), 0)
        page.locator("#travel-leave").tap()
        page.locator("#travel-confirm").tap()
        self.assertEqual(page.evaluate("sent.pop()"), "#menu")
        page.evaluate("promptPage()")
        frame = page.viewport_size
        for width in (1150,frame["width"]):
            page.set_viewport_size(dict(frame, width=width))
            page.wait_for_function("w => innerWidth === w", arg=width)
            page.evaluate("new Promise(done => requestAnimationFrame(() => requestAnimationFrame(done)))")
            self.assertEqual(page.locator(".cr-text").input_value(), "Iris")
        page.locator("#crcard .primary").tap()
        self.assertEqual(page.evaluate("sent.pop()"), "create:name Iris")
        create(step="actives", groups=[["all", "All", 9]], pick=3, title="Choose three", button="Accept",
               cards=[dict(n=n, name=f"Skill {n}", text="A useful skill", tip=[["", "Real detail"]]) for n in range(9)])
        page.locator(".cr-ab .tick").last.tap()
        self.assertGreater(page.locator("#creation").evaluate("n => n.scrollTop"), 100)
        self.assertEqual(page.locator(".cr-ab.on").count(), 1)
        page.locator(".cr-cards summary").last.tap()
        self.assertEqual(page.locator(".cr-ab.on").count(), 1)
        self.assertIn("Real detail", page.locator(".cr-cards details[open]").inner_text())
        page.locator(".cr-ab .tick").nth(7).tap()
        self.assertEqual(page.locator(".cr-ab.on").count(), 2)
        self.assertEqual(page.locator(".cr-cards details[open]").count(), 1)
        rows = [dict(id=str(n), label="Constitution", hint="Endurance", note="Training") for n in range(8)]
        create(step="stats", body=dict(rows=rows, base=10, cap=20, total=90, values={str(n):10 for n in range(8)},
                                      pools={}, hit={}, blow={}, weapon_attrs=["1"], suggest_label="Suggest", button="Begin"))
        page.locator(".cr-attrs .step").last.tap()
        self.assertEqual(page.locator(".cr-attrs .val").last.text_content(), "11")
        self.assertGreater(page.locator("#creation").evaluate("n => n.scrollTop"), 50)
        page.evaluate("""() => {
            hideCreation();
            handle({k:'status',place:'South fields · West valley',spot:'At the field gate',
                    when:'Day 1 11:45 AM',weather:'Clear',vitals:{health:[82,100]},level:1,coins:'10 silver'});
            promptPage();
        }""")
        fits("#strip")
        fits("#form")
        page.locator("#input").fill("Draft in progress")
        page.set_viewport_size(dict(frame, height=270))
        page.wait_for_function("document.querySelector('#send').getBoundingClientRect().bottom <= innerHeight")
        self.assertTrue(page.locator("#travel-menu").is_visible())
        self.assertTrue(page.locator("#travel-map").is_visible())
        self.assertTrue(page.locator("#travel-character").is_visible())
        self.assertGreater(page.locator("#log").bounding_box()["height"], 60)
        page.locator("#travel-menu").tap()
        page.locator("#travel-close").tap()
        self.assertEqual(page.locator("#input").input_value(), "Draft in progress")
        page.set_viewport_size(frame)
        page.locator("#input").blur()
        for command in ("character", "map"):
            page.locator(f'#travel-nav [data-view="#{command}"]').tap()
            self.assertEqual(page.evaluate("sent.pop()"), "#" + command)
            self.assertFalse(page.locator("#sidebody").is_visible())
            page.evaluate("""cmd => {
                handle({k:'side_begin',cmd});
                if (cmd === '#map') {
                    handle({k:'panel',name:'map',data:{here:'one',edges:[],nodes:[
                        {id:'one',x:320,y:220,name:'Low Wood',type:'town',state:'here',region:'South'},
                        {id:'two',x:420,y:220,name:'Bay',type:'town',state:'heard',region:'South',away:'1 day',minutes:600}
                    ]}});
                } else {
                    handle({k:'text',pane:'side',text:ATTR_MARK+'\\n'+ABIL_MARK+'\\nEnd'});
                    handle({k:'panel',name:'character',data:{attrs:[],abilities:[{name:'Parry',tip:[['h','Details of Parry']]}]}});
                }
                handle({k:'side_end'}); promptPage();
            }""", "#" + command)
            self.assertTrue(page.locator("#sidebody").is_visible())
            fits("#sidebody")
            if command == "character":
                page.locator("#sidebody [data-tip]").tap()
                self.assertIn("Details of Parry", page.locator("#travel-detail").inner_text())
                page.locator("#travel-done").tap()
                page.locator("#travel-close").tap()
            else:
                page.locator('[data-map-key="place:two"]').tap()
                page.locator(".mapinfo button").tap()
                self.assertEqual(page.evaluate("sent.length"), 0)
                self.assertTrue(page.locator("#sidebody").is_visible())
                page.locator(".mapinfo button").tap()
                self.assertEqual(page.evaluate("sent.pop()"), "#mapgo two")
                page.evaluate("promptPage()")
            self.assertFalse(page.locator("#side").is_visible())
        self.assertEqual(page.locator("#input").input_value(), "Draft in progress")
        page.locator("#travel-menu").tap()
        page.locator('#buttons [data-cmd="#settings"]').tap()
        self.assertTrue(page.locator("#sidebody .settings").is_visible())
        page.locator("#travel-back").tap()
        page.locator('#buttons [data-cmd="#menu"]').tap()
        self.assertEqual(page.evaluate("sent.pop()"), "#menu")
        page.set_viewport_size({"width": 1180, "height": 820})
        page.wait_for_function("document.querySelector('#sidebody').clientWidth > 0")
        self.assertFalse(page.locator("#travel-nav").is_visible())
        self.assertEqual(errors, [], errors)


if __name__ == "__main__":
    unittest.main(verbosity=2)
