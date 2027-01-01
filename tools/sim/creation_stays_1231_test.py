"""(f1231) Character creation stays where the player is after a pick. Each pick draws the page again, and the page opened at its top each
time, so the next press landed on something else (blind players 0, 3 and 5 of 2026-12-30). What was pressed now keeps its place on the
screen, whatever the pick adds or takes away above it. A page the game sends still opens at its top.
The page's own code is run with node, against a document with a plain layout: blocks one under another, chips and cards in rows that wrap."""
import json
import shutil
import subprocess
import sys

sys.path.insert(0, ".")
from engine import look
from ui.gui import server

bad = []


def check(name, ok, detail=""):
    print(("ok   " if ok else "FAIL ") + name, "" if ok else detail)
    if not ok:
        bad.append(name)


if not shutil.which("node"):
    print("ok   (skipped: no node here)\n\nALL PASS")
    sys.exit(0)

PAGE = """
const WIDE = 340, TALL = 812, ROWS = ["cr-chips", "cr-cards", "cr-peoples", "cr-chosen", "cr-foot"];
globalThis.window = globalThis;
class Node {
  constructor(tag, cls = "") { this.tag = tag; this.className = cls; this.children = []; this.dataset = {}; this.words = ""; this.hidden = false; }
  get kind() { return this.className.split(" ")[0]; }
  append(...kids) { for (const k of kids) { k.parentNode = this; this.children.push(k); } }
  appendChild(kid) { this.append(kid); return kid; }
  replaceChildren(...kids) { this.children = []; this.append(...kids); }
  setAttribute() {} remove() {} after() {} scrollIntoView() {}
  set textContent(t) { this.children = []; this.words = String(t); }
  get textContent() { return this.words + this.children.map(k => k.textContent).join(""); }
  place(y) {                                              // where it is down the page; gives its height
    this.y = y;
    if (!this.children.length) return this.words || this.tag === "button" ? 20 * Math.max(1, Math.ceil(this.words.length * 8 / WIDE)) : 0;
    if (!ROWS.includes(this.kind)) return this.children.reduce((h, k) => h + k.place(y + h), 0);
    let x = 0, top = y, row = 0;
    for (const k of this.children) {
      const w = Math.min(WIDE, k.textContent.length * 8 + 24);
      if (x && x + w > WIDE) { top += row + 6; x = row = 0; }
      row = Math.max(row, k.place(top)); x += w + 6;
    }
    return top + row - y;
  }
  getBoundingClientRect() { const tall = screen.place(0); return {top: this.y - screen.scrollTop, tall}; }
}
class Screen extends Node {
  at = 0;
  get scrollTop() { return this.at; }
  set scrollTop(v) { this.at = Math.max(0, Math.min(v, this.place(0) - TALL)); }
}
const screen = new Screen("div"), ids = {creation: screen};
for (const id of ["crtabs", "crvoice", "crcard", "crform"]) { ids[id] = new Node("div"); screen.append(ids[id]); }
const $ = id => id === "crhelp" ? null : ids[id] ??= new Node("div");
const el = (tag, cls, text) => { const n = new Node(tag, cls); if (text !== undefined) n.textContent = text; return n; };
globalThis.document = {createTextNode: t => { const n = new Node("#text"); n.words = t; return n; }};
const state = {prompt: true, question: {}}, input = new Node("input"), labelOf = c => c;
const pageButtons = () => {}, hideHome = () => {}, sendPageInput = () => {};
$("homepage").hidden = true;
"""
RUN = """
const all = (n, out = []) => { out.push(n); n.children.forEach(k => all(k, out)); return out; };
const buttons = () => all($("crcard")).filter(n => n.tag === "button" && !n.disabled && !n.className.includes("primary"));
const where = b => { const p = []; for (let n = b; n !== $("crcard"); n = n.parentNode) p.unshift(n.parentNode.children.indexOf(n)); return p; };
const there = p => p.reduce((n, i) => n && n.children[i], $("crcard"));
const name = n => n.textContent.replace(/\u2713$/, "").trimEnd();                           // without the mark of a thing chosen
const press = b => {
  screen.scrollTop = screen.scrollTop + b.getBoundingClientRect().top - TALL / 2;
  const path = where(b), from = screen.scrollTop, top = b.getBoundingClientRect().top, said = name(b), tall = screen.place(0);
  b.onclick();
  const now = there(path), high = screen.place(0);
  return {said, now: now && name(now), from, to: screen.scrollTop, moved: now ? now.getBoundingClientRect().top - top : null,
          ends: high < tall && screen.scrollTop > 0 && screen.scrollTop >= high - TALL};     // the page itself got shorter, and this is its end
};
const out = {};
Math.random = () => 0.5;
showCreation(WHO); out.opens = screen.scrollTop;
out.who = []; for (let i = 0; i < buttons().length; i++) out.who.push(press(buttons()[i]));
out.people = []; for (let i = 0; i < WHO.who.peoples.length; i++) { press(buttons()[i]); out.people.push(press(buttons().at(-1))); }
showCreation(CARDS);
out.filters = [1, 2, 0].map(i => press(all($("crcard")).filter(n => n.kind === "cr-chip")[i]));
out.cards = all($("crcard")).filter(n => n.kind === "cr-ab").map((_, i) => press(all($("crcard")).filter(n => n.kind === "cr-ab")[i]));
out.picks = cr.picks.length;
out.chosen = press(buttons().at(-1));
screen.scrollTop = 400; showCreation({...CARDS}); out.again = screen.scrollTop;
showCreation(BODY);
const step = (sign, i) => all($("crcard")).filter(n => n.kind === "step" && n.words === sign)[i];
out.points = [];
for (let i = 0; i < 6; i++) out.points.push(press(step("+", i)));             // the last of them at the last row
out.placed = all($("crcard")).find(n => n.className.includes("badge")).textContent;
out.back = press(step("\\u2212", 5));
out.whole = ["Suggest", "Reset"].map(t => press(buttons().find(b => b.words === t)));
console.log(JSON.stringify(out));
"""
long = "What it does, told at some length so that the card is as tall as the ones in the game, on two lines or three. "
head = {"tab": "who", "tabs": [["who", "Who you were"], ["gifts", "Abilities"]], "goddess": long, "wait": "", "note": ""}
who = {**head, "step": "who", "who": look.page(), "goddess": ""}
cards = {**head, "step": "passives", "title": "Choose 3 traits", "button": "Take these three", "pick": 3, "groups": [["all", "All", 15], ["combat", "Combat", 13], ["road", "Road", 2]],
         "cards": [{"n": n, "name": f"Trait {n}", "group": "road" if n > 13 else "combat", "cost": "", "line": "", "text": long, "tip": []} for n in range(1, 16)]}
six = ["strength", "dexterity", "constitution", "intelligence", "wisdom", "charisma"]
body = {**head, "step": "stats", "body": {
    "base": 10, "cap": 20, "total": 66, "describe": "strong and slow", "values": {a: 10 for a in six}, "suggested": {a: 11 for a in six},
    "suggest_label": "Suggest", "button": "Return to the world", "pools": {}, "weapon": None, "weapon_attrs": ["strength"], "foe": "a wolf",
    "hit": {}, "blow": {}, "skip": None, "rows": [{"id": a, "label": a.title(), "hint": long, "note": "", "main": False, "weapon": False} for a in six]}}

source = (server.WEB / "app.js").read_text(encoding="utf-8")
creation = source[source.index("const cr = {"):]
script = f"{PAGE}{creation}\nconst WHO = {json.dumps(who)}, CARDS = {json.dumps(cards)}, BODY = {json.dumps(body)};{RUN}"
done = subprocess.run([shutil.which("node"), "-"], input=script, capture_output=True, text=True, encoding="utf-8", timeout=60)
if done.returncode:
    raise SystemExit(done.stderr)
got = json.loads(done.stdout)


def stays(name, presses):
    """What was pressed is where it was on the screen, and is the same thing. Only a page that got shorter may end before that place."""
    wrong = [p for p in presses if p["now"] != p["said"] or (p["moved"] and not p["ends"])]
    check(name, presses and any(p["from"] for p in presses) and not wrong, f"{len(wrong)} of {len(presses)}: {wrong[:3]}")


check("a page the game sends opens at its top", got["opens"] == 0, got["opens"])
stays("a people, a word for you, a look: each pick stays under the finger", got["who"])
stays("...and so does 'Surprise me', for a people with other rows than the last", got["people"])
stays("a card far down the list stays under the finger", got["cards"])
check("...three are picked and no more", got["picks"] == 3, got["picks"])
check("a filter stays where it is, with many cards under it or few", all(p["moved"] == 0 and p["now"] == p["said"] for p in got["filters"]), got["filters"])
off = got["chosen"]
check("a chosen card taken off again leaves the page where it was, or at its end when that is now sooner",
      off["from"] > 0 and (off["moved"] == 0 or off["ends"]), off)
check("the same step sent again by the game, with her answer above it, opens at its top", got["again"] == 0, got["again"])
stays("a point added stays under the finger, the last one too, when the count above takes a longer line", got["points"])
check("...every point was placed", got["placed"] == "every point placed", got["placed"])
stays("...and so does a point taken back", [got["back"]])
check("a suggested shape and a reset stay where they are", all(p["moved"] == 0 and p["now"] == p["said"] for p in got["whole"]), got["whole"])
check("no pick draws the page again without keeping its place", source.count("showCreation(cr.d)") == 1, source.count("showCreation(cr.d)"))

print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad))
sys.exit(1 if bad else 0)
