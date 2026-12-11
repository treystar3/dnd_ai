"""(c121) A Character pane selection reaches the main prompt with its identity intact."""
from concurrent.futures import ThreadPoolExecutor
from http.client import HTTPConnection
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from ui.gui import server
from ui.gui.bridge import Bridge


def click(action):
    node = shutil.which("node")
    if not node:
        return
    source = "\n".join((server.WEB / name).read_text(encoding="utf-8") for name in ("app.js", "game_panes.js"))
    functions = [re.search(rf"^(?:async )?function {name}\(.*?^\}}", source, re.M | re.S).group()
                 for name in ("renderAttrs", "shopButton", "runCommand")]
    script = """
const buttons = [], requests = [];
const state = {prompt: true, atMain: true};
const el = (tag, cls, text) => {
  const element = {textContent: text, dataset: {}, appendChild() {}};
  if (tag === 'button') buttons.push(element);
  return element;
};
const side = el('div');
function updateInput() {}
function applyShopState() {}
async function api(path, body) { requests.push({path, body}); }
renderAttrs({attrs: [], points: 0, quarry: {choices: [{label: 'Fresh prints', token: process.argv[1]}]}});
buttons.find(b => b.textContent === 'Fresh prints').onclick();
state.prompt = true;
renderAttrs({attrs: [], points: 0, actions: [{label: 'Read Currents', token: process.argv[1]}]});
buttons.find(b => b.textContent === 'Read Currents').onclick();
state.prompt = true;
shopButton('+', '#attradd strength', true).onclick();
console.log(JSON.stringify(requests));
"""
    output = subprocess.check_output([node, "-e", "\n".join(functions) + script, action["choice"]], text=True, timeout=10)
    assert json.loads(output) == [{"path": "/input", "body": action},
                                  {"path": "/input", "body": dict(action, action="use_ability")},
                                  {"path": "/input", "body": {"text": "#attradd strength"}}]


def run():
    bridge = Bridge()
    bridge.pinned = "#inventory"
    assert bridge.ask(main=True) == "#inventory"
    action = {"pane": "character", "action": "mark_quarry", "choice": "1234567890abcdef12345678"}
    click(action)
    with server.make_server(bridge) as srv, ThreadPoolExecutor(max_workers=1) as game:
        serving = server.serve(srv)

        def post(body):
            connection = HTTPConnection(*srv.server_address, timeout=5)
            try:
                connection.request("POST", "/input", json.dumps(body), {"X-Token": srv.token})
                response = connection.getresponse()
                response.read()
                return response.status
            finally:
                connection.close()

        def ask(main):
            answer = game.submit(bridge.ask, main=main)
            with bridge.cv:
                assert bridge.cv.wait_for(lambda: bridge.waiting and bridge.at_main == main, timeout=5)
            return answer

        try:
            answer = ask(True)
            assert post({"text": "#character"}) == 200 and answer.result(timeout=5) == "#character"
            answer = ask(True)
            assert post(action) == 200, "The Character pane must be able to submit its choice."
            assert answer.result(timeout=5) == action
            assert not any(event["k"] == "echo" for _, event in bridge.log)
            assert not bridge.dirty, "The pin must leave the open Character pane in place after a click."

            answer = ask(True)
            ability = dict(action, action="use_ability")
            assert post(ability) == 200 and answer.result(timeout=5) == ability

            answer = ask(True)
            for bad in (dict(action, text="hello"), dict(action, choice="a"), dict(action, choice="g" * 24),
                        dict(action, action="look"), dict(action, pane="journal"), {"text": "hello", "choice": "x"}, [], None):
                assert post(bad) == 400, bad
            assert post({"text": " I look around. "}) == 200
            assert answer.result(timeout=5) == "I look around."
            assert [ev["text"] for _, ev in bridge.log if ev["k"] == "echo"] == ["I look around."]
            assert bridge.dirty and bridge.ask(main=True) == "#inventory"

            answer = ask(False)
            assert post(action) == 409
            assert post({"text": "yes"}) == 200 and answer.result(timeout=5) == "yes"
        finally:
            bridge.close()
            srv.shutdown()
            serving.join(timeout=5)
    print("PASS Character pane actions, malformed submissions, ordinary text and sub-prompts")


if __name__ == "__main__":
    run()
