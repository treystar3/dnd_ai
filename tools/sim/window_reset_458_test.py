"""(f458) The window forgets the campaign it left. Going to the main menu and opening another game cleared the story column, but the page
kept the rest of the game it had left: the block the next line was appended to (so "Continuing as ..." could land inside a detached
block and never show), the fight's pane state and hit map, the gear tips, the map's pan and zoom, the journal's open entries and search,
the typed-line history, and the creation page's remembered start (so a second New game did not start from chance). Now hideHome, the
page's one campaign-closed reset, forgets all of it. The real page in a headless browser, behind the real server, with a scripted game;
skipped where no browser is installed; the source checks run everywhere."""
import json, os, pathlib, shutil, subprocess, sys, tempfile, threading
sys.path.insert(0, os.path.abspath("."))
bad = []
def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok: bad.append(n)

ROOT = os.path.abspath(".")
js_src = pathlib.Path("ui/gui/web/app.js").read_text(encoding="utf-8")
hide = js_src[js_src.index("function hideHome()"):js_src.index("function forgetCampaign()")]
forget = js_src[js_src.index("function forgetCampaign()"):][:900]
check("hideHome drops the block the next line would be appended to, and forgets the campaign", "cur = null; lastBlank = true;" in hide and "forgetCampaign();" in hide)
check("...the fight, its hits, the gear tips, the map view, the journal, the typed lines and the creation page's start", all(s in forget for s in
      ("Object.assign(combat, { active: false", "hitsMap, tipMap", "mapView = null", "journalQuery = \"\"; journalOpen.clear()", "history.length = 0; hpos = 0", "cr.who = null")), forget)

NODE = shutil.which("node")
if not NODE or subprocess.run([NODE, "-e", "require('playwright')"], capture_output=True, cwd=".").returncode != 0:
    print("ok   (skipped: no node with playwright here)", file=sys.__stdout__)
    print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
    sys.exit(1 if bad else 0)

tmp = tempfile.mkdtemp(); os.chdir(tmp)
from ui import console
from ui.gui.bridge import Bridge
from ui.gui.handoff import AcceptedInput
from ui.gui import server
from storage.campaign import CampaignStore
import simlib, types

b = Bridge()
quiet = simlib.stand_in(chat=lambda **k: types.SimpleNamespace(done_reason="stop", message=types.SimpleNamespace(content="answer")),
                        embed=None, name="window_reset")         # (f518) a stand-in source: nothing here can reach a real model
b.install()
srv = server.make_server(b); server.serve(srv)

store = CampaignStore.open_or_create("reset", pathlib.Path(tmp), owner=True)
SEEN = []
def game():
    console.narrate("The old story, long since told.")
    while True:
        with b.campaign("reset", "reader", outcomes=store.input_outcomes):
            while True:
                t = console.ask(main=True)
                SEEN.append(t)
                if isinstance(t, AcceptedInput):
                    store.input_outcomes.finish("reader", t.request_id, "complete")
                if t == "quit":
                    return
                if t == "#menu":
                    break
                if t.startswith("#"):
                    with console.scope(t):
                        print("VIEW OF", t)
                else:
                    console.narrate("A short line.")
        console.home({"title": "Meravia", "subtitle": "a test", "version": "0", "saves": [], "continue": None, "credits": ""})
        console.ask()
        console.home_done()
        console.note("Continuing as Tester, the Vanguard.")
game_thread = threading.Thread(target=game, daemon=True)
game_thread.start()

JS = r"""
const { chromium } = require('playwright');
(async () => {
  const out = {};
  let br;
  try { br = await chromium.launch(); } catch (e) { console.log(JSON.stringify({ skip: String(e).slice(0, 80) })); return; }
  const page = await br.newPage({ viewport: { width: 1100, height: 700 } });
  await page.goto(process.argv[2]);
  await page.waitForFunction(() => document.getElementById('input') !== null);
  await page.evaluate(() => { document.getElementById('homepage').hidden = true; });
  await page.waitForFunction(() => !document.getElementById('input').disabled, null, { timeout: 10000 });
  const say = async (t) => { await page.fill('#input', t); await page.press('#input', 'Enter'); };
  // (c138) A desktop input must use the durable request issued with this prompt, even if its response gets lost.
  const control = await page.evaluate(() => state.question.control);
  const post = body => page.evaluate(async body => (await fetch('/input', { method: 'POST',
    headers: { 'Content-Type': 'application/json', 'X-Token': TOKEN }, body: JSON.stringify(body) })).status, body);
  out.issued = control.request_id;
  out.missing = await post({ text: 'hello', control });
  out.mismatched = await post({ text: 'hello', control, request_id: 'wrong' });
  const [request] = await Promise.all([page.waitForRequest(r => new URL(r.url()).pathname === '/input'), say('hello')]);
  const sent = request.postDataJSON();
  out.sent = sent.request_id;
  await page.waitForFunction(() => document.getElementById('log').innerText.includes('A short line'), null, { timeout: 10000 });
  out.retry = await post(sent);
  await page.evaluate(() => { history.push('x'); hpos = 1; mapView = { here: 'p', box: {} }; journalOpen.add('z'); journalQuery = 'q'; cr.who = { x: 1 };
    hitsMap.k = 1; tipMap.k = 1; combat.active = true; combat.rows.push(1); combat.seen.add('s'); combat.mode = 'fight'; });
  out.before = await page.evaluate(() => document.getElementById('log').children.length);
  // (c137) Home can arrive before its own prompt, with the previous campaign's last prompt still in the page.
  await page.evaluate(() => {
    const original = handle;
    handle = (event) => {
      if (event.k === 'prompt' && !event.control && !$('homepage').hidden) {
        window.releaseMenuPrompt = () => original(event);
      } else original(event);
    };
  });
  const menuInputs = [];
  await page.route('**/input', async route => {
    const input = route.request().postDataJSON();
    if (input.text === 'home:new') {
      menuInputs.push(input);
      if (menuInputs.length === 1) return route.fulfill({ status: 409, contentType: 'application/json', body: '{}' });
    }
    await route.continue();
  });
  await say('#menu');
  await page.waitForFunction(() => !!window.releaseMenuPrompt, null, { timeout: 10000 });
  out.home_shown = true;
  const newGame = page.getByRole('button', { name: 'New game', exact: true });
  await page.evaluate(() => homeSend('home:new'));
  out.early_menu_blocked = await newGame.isDisabled() && menuInputs.length === 0;
  await page.evaluate(() => window.releaseMenuPrompt());
  await page.evaluate(() => homeSend('home:new'));
  out.menu_retry_ready = await newGame.isEnabled() && menuInputs.length === 1 && !('control' in menuInputs[0]) && !('request_id' in menuInputs[0]);
  await newGame.click();
  await page.waitForFunction(() => document.getElementById('log').innerText.includes('Continuing as'), null, { timeout: 10000 });
  await page.waitForTimeout(300);
  out.after = await page.evaluate(() => { const l = document.getElementById('log'); return { blocks: l.children.length, text: l.innerText.trim(),
    first_class: l.children[0] ? l.children[0].className : '' }; });
  out.state = await page.evaluate(() => ({ history: history.length, hpos, mapView, journalOpen: journalOpen.size, journalQuery, who: cr.who,
    hits: Object.keys(hitsMap).length, tips: Object.keys(tipMap).length, combat: { active: combat.active, rows: combat.rows.length, seen: combat.seen.size, mode: combat.mode } }));
  out.homepage_hidden = await page.evaluate(() => document.getElementById('homepage').hidden);
  await say('quit');
  await br.close();
  console.log(JSON.stringify(out));
})();
"""
script = os.path.join(tmp, "reset.js")
open(script, "w").write(JS)
r = subprocess.run([NODE, script, srv.url], capture_output=True, text=True, timeout=120, cwd=ROOT)
try:
    out = json.loads((r.stdout.strip().splitlines() or ["{}"])[-1])
except ValueError:
    out = {}
if out.get("skip"):
    print(f"ok   (skipped: no browser to run: {out['skip']})", file=sys.__stdout__)
else:
    check("the page ran, with a story and a campaign's state on it", bool(out) and (out.get("before") or 0) >= 1, (out, r.stdout[-300:], r.stderr[-600:]))
    receipt = store.input_outcomes.get("reader", out.get("issued"))
    check("missing and mismatched request IDs leave the prompt for the desktop's issued ID",
          (out.get("missing"), out.get("mismatched")) == (409, 409) and receipt and
          receipt["state"] == "complete" and receipt["request_id"] == out.get("sent"), out)
    check("retrying the same HTTP request runs the scripted action only once", out.get("retry") == 409 and SEEN.count("hello") == 1, out)
    check("the main menu was shown, and another game opened from it", out.get("home_shown") and out.get("homepage_hidden") is True, out)
    check("the menu waits for its own prompt and restores its button after a refused send",
          out.get("early_menu_blocked") and out.get("menu_retry_ready"), out)
    after, st = out.get("after") or {}, out.get("state") or {}
    check("the story column holds only the new game's first line, in a block of its own", after.get("blocks") == 1 and "Continuing as Tester" in after.get("text", "")
          and "old story" not in after.get("text", "") and "k-note" in after.get("first_class", ""), (after, SEEN, [e.get("k") for _, e in b.log][-12:]))
    check("the window forgot the fight it left", st.get("combat") == {"active": False, "rows": 0, "seen": 0, "mode": "view"} and st.get("hits") == 0, st)
    check("...the gear tips, the map view, the journal's search and open entries", st.get("tips") == 0 and st.get("mapView") is None and st.get("journalQuery") == ""
          and st.get("journalOpen") == 0, st)
    check("...the typed lines, and the creation page's remembered start", st.get("history") == 0 and st.get("hpos") == 0 and st.get("who") is None, st)

check("...and the scripted game behind the page asked the model nothing", quiet.live() and not quiet.src.calls, dict(quiet.src.calls))
quiet()
b.close()
game_thread.join(timeout=5)
store.close()
srv.shutdown()
print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
