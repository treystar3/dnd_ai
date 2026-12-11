"""(c140) A phone browser opens a QR invitation and returns to the same approved host."""
import sys
import base64
import hashlib
import io
import re
import random
import os
import tempfile
import threading
from contextlib import closing, redirect_stdout
from html.parser import HTMLParser
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))


def check(label, condition):
    assert condition, label
    print("ok   " + label, file=sys.__stdout__)


class Assets(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []

    def handle_starttag(self, tag, attrs):
        vals = dict(attrs)
        if tag == "script" or tag == "link" and vals.get("rel") == "stylesheet":
            self.links.append(vals.get("src") or vals.get("href") or "")


web = ROOT / "ui" / "gui" / "web"
page = Assets()
page.feed((web / "phone.html").read_text(encoding="utf-8"))
check("the phone loads its own gameplay page and local assets",
      set(page.links) == {"/phone.css", "/map.css", "/game_panes.js", "/combat_hit.js", "/phone_outcomes.js", "/phone_panes.js", "/phone.js"}
      and all((web / f[1:]).is_file() for f in page.links))

def check_receipt_labels(page):
    import simlib
    from core.models import Passive
    from engine import battlefield_builder, combat, inventory, public_identity
    from scenes import combat_scene
    from services.fight import FightSpec
    from ui.gui.handoff import AcceptedInput
    from ui.gui.projection import public_receipts

    simlib.install(simlib.Stub("warrior", 3))
    simlib.quiet_console()
    with closing(simlib.campaign("c140_browser_receipts", seed=7, location="trading_square")) as game:
        scene = game.scene
        scene.enter("trading_square")
        who = scene.acting
        char = scene.player_of(who).character
        slot, gear = next(iter(char.equipment.items()))
        draught = inventory.make_good("healing_draught", 3)
        char.inventory.append(draught)
        char.health = 1
        char.unspent_points = 2
        destination = scene.places_data()["local"][0]["id"]
        receipts = game.store.input_outcomes

        def render(command, request):
            check("reserve scratch " + request, receipts.reserve(who, request, command) == "accepted")
            with redirect_stdout(io.StringIO()):
                scene.play(AcceptedInput(command, request, command))
            public = public_receipts([receipts.get(who, request)], who)
            return page.evaluate("""receipts => {
              const div = document.createElement("div");
              renderHandoffOutcomes(div, receipts);
              return div.textContent;
            }""", public)

        healing = render("#useitem " + draught.name, "drink")
        check("a real consumed item shows its actual HP change without the private item ID",
              "Item consumed" in healing and "HP 1 → " in healing and draught.uid not in healing)
        stat = render("#attradd strength", "points")
        check("a fact-only real stat increase shows the changed stat and remaining points",
              "Strength " + str(char.attributes.strength) in stat and "Unspent points 1" in stat)
        equipment = render("#gearunequip " + slot, "gear")
        check("a recovered gear change retains the item's display name", gear.name in equipment)
        char.passives.append(Passive(id="mask", mechanic=public_identity.KEY, name="Second Face", description="", tier="light"))
        refused = render("#disguise " + slot + " as Blue Rook", "disguise")
        check("the reloaded receipt identifies a refused choice even when input processing finished",
              refused.startswith("Failed\n") and len(refused.splitlines()) > 1)
        travel = render("#goto " + destination, "travel")
        check("a real travel result reports arrival without printing the internal location",
              "Reached destination" in travel and destination not in travel)
        service = combat_scene.service_of(scene, random.Random(11))
        wolf = scene.world.bestiary["wolf"]
        enemy = combat.fighter_from_creature(wolf, 1, "normal", "e1", "wolf", "near")
        fight, _ = service.begin(FightSpec(creature=wolf, enemies=[enemy], battlefield=battlefield_builder.duel_ground(), place="field"))
        scene.combat = combat_scene.CombatScene(scene, fight, wolf.name)
        fight.player.hp = 1
        used = render("#useitem " + draught.name, "fight")
        check("an in-fight draught displays the fighter's recorded healing and remains distinct from a refused repeat",
              "HP 1 → " in used and "already used" in render("#useitem " + draught.name, "repeat") and draught.quantity == 1)


def exercise(work, playwright):
    from cryptography import x509
    from cryptography.hazmat.primitives import serialization
    from engine import actor
    from phone_lan_c140_test import tls_fixture
    from playwright.sync_api import expect
    from storage.campaign import CampaignStore
    from ui import console
    from ui.gui import server
    from ui.gui.bridge import Bridge
    from ui.gui.phone import PhoneHost
    from ui.gui.phone_profile import register_trial

    profile = work / "profile"
    origin, pem = tls_fixture(profile)
    public = x509.load_pem_x509_certificate(pem.read_bytes()).public_key().public_bytes(
        serialization.Encoding.DER, serialization.PublicFormat.SubjectPublicKeyInfo)
    pin = base64.b64encode(hashlib.sha256(public).digest()).decode("ascii")
    args = ["--ignore-certificate-errors-spki-list=" + pin]
    channel = "msedge" if os.name == "nt" else "chromium"
    from playwright.sync_api import Error as BrowserError
    try:
        browser = playwright.chromium.launch(channel=channel, args=args, headless=True)
    except BrowserError as error:
        missing = "executable doesn't exist" in str(error).lower() or "distribution 'msedge' is not found" in str(error).lower()
        if not missing or os.getenv("MERAVIA_REQUIRE_PHONE_BROWSER"):
            raise
        print("ok   (skipped: optional browser executable unavailable)", file=sys.__stdout__)
        return
    desktop = browser.new_context(viewport={"width": 1100, "height": 740})
    phone = browser.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)
    errors = []
    with closing(Bridge()) as bridge, closing(CampaignStore.open_or_create("trial", profile / "trials", owner=True)) as store:
        bridge.pinned = None
        register_trial(store, profile)
        host = PhoneHost(bridge, profile)
        local = server.make_server(bridge, phone_host=host)
        server.serve(local)
        delivered = []
        actor_state = actor.ActorContext(player=SimpleNamespace(character=SimpleNamespace(id="reader")), out=bridge.page)

        def fight(name):
            fighter = {"name": name, "level": 1, "hp": 5, "max_hp": 8}
            blow = {"id": name + "-1", "round": 1, "att": name, "dfn": "You", "label": "strikes", "figure": "2",
                    "roll": 72, "need": 40, "outcome": "hit", "chance": 61, "final": 2, "note": name + " advances."}
            return {"round": 1, "enemies": [fighter], "allies": [], "you": fighter, "moves": [], "hits": [blow]}

        def game():
            with bridge.campaign("trial", "reader", outcomes=store.input_outcomes), actor.bind(actor_state):
                bridge.home_done()
                console.narrate("A lamp burns under the stone arch.")
                bridge.status_block("Dusk", "Clear", "The west gate", "Under the arch",
                                    {"health": (7, 9), "mana": (2, 3), "stamina": (4, 5)}, 2, 0, 3)
                with bridge.scope("#inventory"):
                    console.narrate("A clay cup rests in your pack.")
                bridge.combat_state(fight("Spear guard"))
                while not bridge.closed:
                    line = bridge.ask(main=True)
                    if bridge.closed:
                        break
                    delivered.append(str(line))
                    if not store.input_outcomes.start("reader", line.request_id, line.payload):
                        break
                    if len(delivered) == 1:
                        bridge.combat_state(None)
                        bridge.combat_state({**fight("Lamp keeper"), "hits": []})
                    elif len(delivered) == 2:
                        bridge.combat_state(fight("Lamp keeper"))
                    console.narrate("The keeper lifts the lamp.")
                    store.input_outcomes.finish("reader", line.request_id, "complete")

        worker = threading.Thread(target=game, daemon=True)
        worker.start()
        try:
            pc = desktop.new_page()
            pc.on("pageerror", lambda error: errors.append(str(error)))
            pc.goto(local.url)
            pc.locator("#phone-connect").click()
            pc.locator("#phone-invite").click()
            qr = pc.locator("#phone-qr")
            expect(qr).to_be_visible()
            svg = qr.get_attribute("src")
            check("the running campaign shows a locally generated QR code", svg and svg.startswith("data:image/svg+xml"))
            import zxingcpp
            from PIL import Image
            scanned = zxingcpp.read_barcode(Image.open(io.BytesIO(qr.screenshot())))
            check("a camera decoder reads the configured HTTPS address from the QR", scanned and scanned.text.startswith(origin + "/#"))
            client = phone.new_page()
            client.on("pageerror", lambda error: errors.append(str(error)))
            requested = []
            client.on("request", lambda req: requested.append(req.url))
            client.goto(scanned.text)
            expect(client.locator("#message")).to_have_text("Waiting for approval")
            pc_code = pc.locator("#phone-devices code")
            expect(pc_code).to_have_text(re.compile(r"^[A-Za-z0-9_-]{12}$"))
            expect(client.locator("#device-code")).to_have_text(pc_code.inner_text())
            check("the phone and PC show the same approval code", True)
            private = client.evaluate("""async () => {
              const req = indexedDB.open("meravia-phone");
              const db = await new Promise(r => {req.onsuccess = () => r(req.result)});
              const get = db.transaction("pairing").objectStore("pairing").get("device");
              const saved = await new Promise(r => {get.onsuccess = () => r(get.result)});
              db.close(); return [saved.key.algorithm.namedCurve, saved.key.extractable];
            }""")
            check("the remembered device signs with a nonextractable P-256 private key", private == ["P-256", False])
            check("the phone removes the invitation from its address and all request URLs", client.url == origin + "/" and
                  all("invite=" not in url for url in requested))
            pc.locator("#phone-devices").get_by_role("button", name="Approve").click()
            take = client.get_by_role("button", name="Take control")
            expect(take).to_be_visible()
            expect(client.locator("#line")).to_be_disabled()
            pc.locator('[data-hit="Spear guard-1"]').hover()
            expect(pc.locator(".tip").filter(has_text="Spear guard advances.")).to_be_visible()
            waiting_views = []
            client.route("**/view", lambda route: waiting_views.append(route), times=1)
            with client.expect_request("**/view"):
                take.click()
            expect(client.locator("#line")).to_be_disabled()
            expect(client.locator("#game")).to_be_hidden()
            waiting_views[0].continue_()
            expect(client.locator("#story")).to_contain_text("under the stone arch")
            client.get_by_role("button", name="Character information", exact=True).click()
            client.get_by_role("button", name="Inventory", exact=True).click()
            expect(client.locator("#panes")).to_contain_text("clay cup")
            client.get_by_role("button", name="Close", exact=True).click()
            expect(client.locator("#status")).to_contain_text("HP 7/9")
            expect(client.locator("#line")).to_be_enabled()
            expect(pc.locator("#screen-parked")).to_be_visible()
            expect(pc.locator(".tip").filter(has_text="Spear guard advances.")).to_be_hidden()
            check("takeover shows the current passage before accepting phone input and parks the PC", True)
            other_pc = desktop.new_page()
            other_pc.goto(local.url)
            expect(other_pc.locator("#screen-parked")).to_be_visible()
            check("a second PC tab also opens parked and cannot see the character's passage",
                  "under the stone arch" not in other_pc.locator("#log").inner_text())
            other_pc.close()
            twin = phone.new_page()
            twin.goto(origin)
            expect(twin.get_by_role("button", name="Take control")).to_be_visible()
            expect(twin.locator("#line")).to_be_disabled()
            check("a second phone tab uses the remembered key and opens parked", client.locator("#line").is_enabled())
            twin.close()
            client.locator("#line").fill("I look at the lamp")
            client.locator("#send").click()
            expect(client.locator("#story")).to_contain_text("The keeper lifts the lamp.")
            client.get_by_role("button", name="Combat", exact=True).click()
            expect(client.locator("#fighters")).to_be_visible()
            expect(client.locator("#fighters")).to_contain_text("Round 1")
            expect(client.locator("#fighters")).to_contain_text("Lamp keeper · HP 5/8")
            check("a new fight shows its opponent and health before the first hit", client.locator("#hits details").count() == 0)
            client.get_by_role("button", name="Close", exact=True).click()
            check("the phone sends exactly one line to the game", delivered == ["I look at the lamp"])
            client.locator("#line").fill("#quit")
            client.locator("#send").click()
            expect(client.locator("#feedback")).to_be_visible()
            expect(client.locator("#line")).to_be_enabled()
            check("a refused desktop command stays out of the campaign and leaves the phone playable", len(delivered) == 1)
            client.locator("#line").fill("I shade the lamp")
            phone.set_offline(True)
            expect(client.locator("#game")).to_be_hidden()
            phone.set_offline(False)
            expect(client.locator("#line")).to_be_enabled()
            check("the current phone resumes its own view and draft without sending again",
                  client.locator("#line").input_value() == "I shade the lamp" and len(delivered) == 1)
            phone.set_offline(True)
            expect(client.locator("#game")).to_be_hidden()
            pc.locator("#desktop-reclaim").click()
            expect(pc.locator("#input")).to_be_enabled()
            pc.locator("#input").fill("I lift the lamp")
            pc.locator("#input").press("Enter")
            expect(pc.locator("#log")).to_contain_text("I lift the lamp")
            check("the reclaimed desktop can answer the current question", delivered == ["I look at the lamp", "I lift the lamp"])
            phone.set_offline(False)
            expect(take).to_be_visible()
            check("reconnecting after desktop reclaim leaves the phone parked", client.locator("#game").is_hidden())
            take.click()
            expect(client.locator("#line")).to_be_enabled()
            client.get_by_role("button", name="Combat", exact=True).click()
            client.get_by_text("Combat log", exact=True).click()
            client.locator("#hits summary").filter(has_text="Lamp keeper").click()
            expect(client.locator("#hits")).to_contain_text("Lamp keeper advances.")
            expect(client.locator("#hits")).not_to_contain_text("Spear guard")
            expect(pc.locator("#screen-parked")).to_be_visible()
            pc.locator("#desktop-reclaim").click()
            expect(pc.locator("#input")).to_be_enabled()
            check("two reclaims preserve one copy of the old passage and only the current fight",
                  pc.locator("#log").inner_text().count("under the stone arch") == 1 and
                  pc.locator('#sidebody [data-hit="Lamp keeper-1"]').count() == 1 and
                  pc.locator('#sidebody [data-hit="Spear guard-1"]').count() == 0 and
                  not pc.evaluate('"Spear guard-1" in hitsMap'))
            expect(take).to_be_visible()
            expect(client.get_by_role("dialog")).to_have_count(0)
            client.close()
            again = phone.new_page()
            again.goto(origin)
            expect(again.get_by_role("button", name="Take control")).to_be_visible()
            check("opening the saved page needs no further scan or approval", host.status()["pending"] == [])
            check_receipt_labels(again)
            check("neither page reported a JavaScript error", not errors)
        finally:
            bridge.close()
            worker.join(5)
            host.close()
            local.shutdown()
            local.server_close()
            browser.close()


try:
    import playwright.sync_api
    import zxingcpp
    from PIL import Image
except ImportError:
    if os.getenv("MERAVIA_REQUIRE_PHONE_BROWSER"):
        raise
    print("ok   (skipped: optional Playwright, Pillow and QR decoder unavailable)", file=sys.__stdout__)
else:
    with tempfile.TemporaryDirectory(prefix="meravia_phone_browser_") as tmp, playwright.sync_api.sync_playwright() as p:
        os.environ["MERAVIA_LOGS"] = str(Path(tmp) / "browser_logs")
        os.environ["MERAVIA_SAVES"] = str(Path(tmp) / "browser_saves")
        os.environ["MERAVIA_NO_SERVER"] = "1"
        exercise(Path(tmp), p)
print("ALL PASS", file=sys.__stdout__)
