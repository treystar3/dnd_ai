"""(c207) A desktop help question spends its screen ticket without becoming a campaign input."""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from dataclasses import asdict
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
scratch = tempfile.TemporaryDirectory(prefix="meravia-private-help-gui-")
os.environ["MERAVIA_SAVES"] = str(Path(scratch.name) / "saves")
os.environ["MERAVIA_LOGS"] = str(Path(scratch.name) / "logs")
os.environ["MERAVIA_PHONE_PROFILE"] = str(Path(scratch.name) / "phone")
os.environ["MERAVIA_NO_SERVER"] = "1"

from storage.campaign import CampaignStore
from ui.gui.bridge import Bridge, echoed
from ui.gui.projection import game_command
from ui.gui import server


def creation_input():
    with ThreadPoolExecutor(1) as pool, closing(Bridge()) as bridge, server.make_server(bridge) as web:
        server.serve(web)
        try:
            with urlopen(web.url, timeout=3) as response:
                page = response.read().decode()
            screen = re.search(r'window\.DESKTOP_SCREEN\s*=\s*"([^"]+)"', page).group(1)
            endpoint = web.url.split("/?")[0] + "/input"
            def post(words):
                req = Request(endpoint, data=json.dumps({"text": words}).encode(), headers={
                    "X-Token": web.token, "X-Screen": screen, "Content-Type": "application/json"})
                try:
                    with urlopen(req, timeout=3) as response:
                        return response.status, json.load(response)
                except HTTPError as error:
                    with error:
                        return error.code, json.load(error)

            def waiting(menu):
                reading = pool.submit(bridge.ask, menu=menu)
                with bridge.cv:
                    assert bridge.cv.wait_for(lambda: bridge.waiting, timeout=3)
                return reading

            question = "#help How do I prepare a spell?"
            reading = waiting(True)
            assert post(question)[0] == 409
            assert post("#menu")[0] == 200 and reading.result(2) == "#menu"
            bridge.creation({"step": "name", "tabs": []})
            reading = waiting(True)
            cursor = bridge.next_id - 1
            status, reply = post(question)
            assert status == 200 and "#prepare" in reply.get("help_answer", ""), "creation help did not reach the requesting desktop"
            assert not reading.done() and bridge.waiting and not bridge.since(cursor, timeout=0)
            assert post("#helpful clue")[0] == 409 and post("#inventory")[0] == 409
            literal = "create:name #help with armor"
            assert post(literal)[0] == 200 and reading.result(2) == literal
            reading = waiting(False)
            assert post(question)[0] == 409
            assert post("yes")[0] == 200 and reading.result(2) == "yes"
            bridge.creation_done()
            reading = waiting(True)
            assert post(question)[0] == 409
            assert post("#menu")[0] == 200 and reading.result(2) == "#menu"
        finally:
            bridge.close()
            web.shutdown()


def hidden_pane():
    node = shutil.which("node")
    if not node:
        return
    source = (Path(__file__).resolve().parents[2] / "ui/gui/web/app.js").read_text(encoding="utf-8")
    layout = source[source.index("function applyLayout("):source.index('$("grip").addEventListener')]
    form_start = source.index('$("form").onsubmit')
    form = source[form_start:source.index('input.addEventListener("keydown"', form_start)]
    browser = """
const assert = require("node:assert/strict"), nodes = {};
const $ = key => nodes[key] ||= {style: {}}, input = $("input"), history = [];
let hidden, hpos = 0;
const document = {body: {classList: {toggle: (key, value) => { hidden = value; }}}};
const state = {prompt: true, atMain: true, prefs: {}}, combat = {};
const applyTheme = () => {}, applyMeasure = () => {}, updateInput = () => {}, isViewCmd = () => false;
const setPrefs = prefs => Object.assign(state.prefs, prefs), api = async () => ({ok: true});
"""
    checks = """
async function submit(words) {
  state.prompt = true; input.value = words;
  await $("form").onsubmit({preventDefault() {}});
}
(async () => {
  for (const mode of ["view", "combat"]) {
    combat.mode = mode;
    $("hide").onclick();
    assert.equal(hidden, true);
    await submit("#HELP How does armor work?");
    assert.equal(hidden, false, "the answer pane is hidden");
    assert.equal($("show").hidden, true);
    assert.equal(combat.mode, "view");
    assert.equal(state.prefs.hidden, true, "a lookup overwrote the saved layout");
    assert.deepEqual(history.filter(text => text.startsWith("#HELP")), []);
    await submit("I look around.");
    assert.equal(hidden, true);
    $("show").onclick();
    assert.equal(hidden, false);
    assert.equal(state.prefs.hidden, false);
  }
})().catch(error => { console.error(error); process.exitCode = 1; });
"""
    subprocess.run([node, "-e", browser + layout + form + checks], check=True, timeout=8)


def run():
    question = "#HeLp\tWhere can I learn another spell?"
    answer = "Look in your spellbook."
    who = "first"
    with closing(CampaignStore.open_or_create("help", Path(os.environ["MERAVIA_SAVES"]))) as store:
        outcomes = store.input_outcomes
        with ThreadPoolExecutor(1) as pool, closing(Bridge()) as bridge, bridge.campaign("help", who, outcomes=outcomes):
            bridge.pinned = None
            gate = bridge.desktop_seat
            phone = gate.grant()

            def prompt(**kwargs):
                reading = pool.submit(bridge.ask, character_id=who, **kwargs)
                with bridge.cv:
                    assert bridge.cv.wait_for(lambda: gate.state().prompt is not None, timeout=4)
                    return reading, gate.state()

            def send(ticket, text):
                return bridge.submit(text, control=asdict(ticket), request_id=ticket.request_id)

            def show_answer():
                with bridge.scope("#help"):
                    bridge.write(answer + "\n")

            reading, ticket = prompt(main=True)
            held = gate.claim(phone, ticket, "take")
            assert not send(ticket, question) and not game_command(question)
            assert not gate.submit(phone, held, question, request_id=held.request_id)
            current = gate.claim(gate.desktop, held, "back")
            assert not bridge.submit(question, control=asdict(current), request_id="wrong")
            assert send(current, question) and not send(current, question)
            line = reading.result(2)
            assert line == question and not hasattr(line, "request_id"), "a private lookup reached the game as a receipted action"
            assert outcomes.recent(who) == [], "a lookup consumed a campaign receipt"
            assert all(event["k"] != "echo" for _, event in bridge.since(0, timeout=0))
            pool.submit(show_answer).result(2)
            desktop = [event for _, event in bridge.since(0, timeout=0)]
            assert any(event["k"] == "side_begin" and event["cmd"] == "#help" for event in desktop)
            assert any(event["k"] == "text" and event["pane"] == "side" and answer in event["text"] for event in desktop)
            held = gate.claim(phone, gate.state(), "look")
            private = str(bridge.screen_view(phone, held))
            assert question not in private and answer not in private and "#help" not in private
            pool.submit(show_answer).result(2)
            assert answer not in str(bridge.since(0, timeout=0)), "a parked desktop received help"
            gate.claim(gate.desktop, held, "return")
            pool.submit(show_answer).result(2)
            assert answer not in str(bridge.since(0, timeout=0)), "the new desktop received the previous screen's answer"

            for ordinary in ("#help", "#helpful clue", "I ask for #help with this"):
                reading, ticket = prompt(main=True)
                assert send(ticket, ordinary)
                line = reading.result(2)
                assert line.request_id == ticket.request_id and outcomes.start(who, line.request_id, ordinary)
                assert outcomes.finish(who, line.request_id, "complete")
            assert echoed("#helpful clue") == "#helpful clue"
            reading, ticket = prompt(menu=True)
            assert not send(ticket, question) and send(ticket, "#menu")
            assert reading.result(2) == "#menu"


if __name__ == "__main__":
    try:
        creation_input()
        hidden_pane()
        run()
        print("ALL PASS")
    finally:
        scratch.cleanup()
