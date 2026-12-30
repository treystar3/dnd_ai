"""(f1060) A place heard of is marked on the map under its fog, and can be walked to from the map; going there clears the fog."""
import json
import random
import shutil
import subprocess
import sys

sys.path.insert(0, ".")
import simlib
simlib.install(simlib.Stub("mage", 5))
import ui.console as uc
from engine import clock, mapview
from storage import saves
from ui.gui import server

PANELS, bad = [], []
uc.put("panel", lambda name, data: (PANELS.append((name, data)) or True))


def check(name, ok, detail=""):
    print(("ok   " if ok else "FAIL ") + name, "" if ok else detail)
    if not ok:
        bad.append(name)


# The page's own code against a document that only keeps what is made: which circles cut the fog, and what is drawn over it.
PAGE = """
class Node {
  constructor(tag) { this.tag = tag; this.kids = []; this.at = {}; this.style = {}; this.dataset = {}; this.classList = {add() {}, remove() {}}; }
  setAttribute(k, v) { this.at[k] = String(v); }
  getAttribute(k) { return this.at[k]; }
  appendChild(n) { this.kids.push(n); return n; }
  append(...n) { this.kids.push(...n); }
  replaceChildren(...n) { this.kids = n; }
  addEventListener(kind, f) { (this.on ??= {})[kind] = f; }
  querySelector() { return null; }
  closest() { return null; }
  set textContent(t) { this.text = t; this.kids = []; }
  get textContent() { return this.text; }
}
globalThis.document = {createElement: t => new Node(t), createElementNS: (_, t) => new Node(t), addEventListener() {}, querySelectorAll: () => []};
globalThis.matchMedia = () => ({matches: true});
globalThis.applyShopState = () => {};
globalThis.sent = [];
globalThis.runCommand = command => sent.push(command);
"""
READ = """
const all = (n, out = []) => { out.push(n); n.kids.forEach(k => all(k, out)); return out; };
const drawn = data => {
  mapView = null;
  const side = new Node('div'); renderMap(data, side);
  const every = all(side), fog = every.findIndex(n => n.at.class === 'mapfog');
  const places = data.nodes.map(p => {
    const i = every.findIndex(n => n.dataset.mapKey === 'place:' + p.id);
    every[i].on.click({stopPropagation() {}});
    const go = all(side).find(n => n.tag === 'button' && n.text === 'Go');
    sent.length = 0;
    if (go) { go.onclick(); if (!sent.length) go.onclick(); }         // a long walk is asked twice
    every[i].on.click({stopPropagation() {}});
    return {id: p.id, over: i > fog, go: sent[0] || ''};
  });
  return {places, holes: all(every.find(n => n.tag === 'mask')).filter(n => n.tag === 'circle').map(n => [+n.at.cx, +n.at.cy, +n.at.r]),
          roads: every.filter(n => (n.at.class || '').startsWith('maproad')).length};
};
console.log(JSON.stringify(VIEWS.map(drawn)));
"""


def page(*views):
    source = (server.WEB / "game_panes.js").read_text(encoding="utf-8")
    script = f"{PAGE}{source}\nconst VIEWS = {json.dumps(views)};{READ}"             # read from stdin: too long for a Windows command line
    done = subprocess.run([shutil.which("node"), "-"], input=script, capture_output=True, text=True, encoding="utf-8", timeout=30)
    if done.returncode:
        raise SystemExit(done.stderr)
    return json.loads(done.stdout)


def cleared(shown, world, pid):
    x, y = mapview.position(world, pid)
    return any((cx - x) ** 2 + (cy - y) ** 2 <= r * r for cx, cy, r in shown["holes"])


game = simlib.campaign("heard_fog_1060", cls="mage", seed=5, location="parth")
ws, world = game.scene, game.scene.world
graph = mapview.graph(world)
far = lambda a, b: (lambda p, q: ((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2) ** .5)(mapview.position(world, a), mapview.position(world, b))
here = "parth"
near = next(b for b in sorted(graph[here]) if far(here, b) > 100)                               # a road away, outside the start's own clearing
beyond = next(c for c in sorted(graph[near]) if c not in graph[here] and min(far(c, here), far(c, near)) > 100)

if shutil.which("node"):
    look = lambda visited, heard: mapview.view(world, visited, here, clock.describe_duration, heard)
    alone, heard, two, been = page(look([here], []), look([here], [near]), look([here], [near, beyond]), look([here, near], []))
    check("a place heard of clears no fog, nor does the road to it", heard["holes"] == alone["holes"], len(heard["holes"]))
    check("...nor does a road between two of them", two["holes"] == alone["holes"], len(two["holes"]))
    check("...though the road to it is drawn", heard["roads"] == 1, heard["roads"])
    mark = next(p for p in heard["places"] if p["id"] == near)
    check("...and it is marked over the fog, with a way to go there", mark["over"] and mark["go"] == f"#mapgo {near}", mark)
    check("a place you have been to clears its fog", cleared(been, world, near) and not cleared(heard, world, near))
    check("...and the road between two of them does", len(been["holes"]) > len(alone["holes"]) + 1, len(been["holes"]))
else:
    print("ok   (skipped the page: no node here)")

ws.player.visited = [here]
ws.rng = random.Random(1)
ws.road_event = lambda *a, **k: None                                 # nothing stops the walk: the road's happenings are not this test's
ws.maybe_encounter = lambda *a, **k: None

ws.command(f"#mapgo {near}")
check("a place never heard of cannot be walked to from the map", ws.player.location == here, ws.player.location)
ws.hear_names(f"You'll want {world.places[near].name}, on the road out.")
ws.command("#map")
state = {n["id"]: n["state"] for n in PANELS[-1][1]["nodes"]}
check("a place named in talk is on the map as heard of", state.get(near) == "heard", state)
ws.command(f"#mapgo {near}")
check("...and is walked to from the map", ws.player.location == near, ws.player.location)
state = {n["id"]: n["state"] for n in PANELS[-1][1]["nodes"]}
check("...where it is a place you have been", state.get(near) == "here" and near in ws.player.visited, state)
ws.player.location, ws.player.visited, ws.player.heard = here, [here], [beyond]
ws.command(f"#mapgo {beyond}")
check("one heard of past a place never heard of is walked to as well", ws.player.location == beyond, ws.player.location)

game.close()
saves.drop("heard_fog_1060")
print("ALL PASS" if not bad else "FAILED: " + ", ".join(bad))
sys.exit(1 if bad else 0)
