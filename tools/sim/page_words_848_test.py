"""(f848) The turn's record keeps the words the page was given, and every way onto the page passes the screen's gate (doc 42 step 1h,
row H11; docs/design/46 section E, "Leaks").

Found while f837 was reviewed: the turn's record kept a passage as it was before the screen's gate, and a legendary item's description,
the journal and a panel's or the fight pane's data reached the page with no gate. Now the gate stands at the console's door
(ui/console.py): every output and every name of the seam with words is gated as it is called, before whatever answers on the channel,
so what any of them keeps is what the page is handed. Not gated, each declared: NO_WORDS (nothing to gate), debug and out (UNGATED),
the credits (AUTHORED).
Held here, on the window's own page (ui/gui/bridge.py, installed) unless a check says otherwise:
- each way onto the page, gated, a model's text held in the save not altered by showing it; a window's data gated but the handles
  its own page declares (console.HANDLES_OF), each coming back byte for byte; the credits as written in the window and the terminal;
- the record: narration, speech, a note, a refusal and a fight's round as the turn log keeps them are what the page was given;
- what someone does (a gesture, the silent line) carried apart from what they say, framed after the gate, called as the line calls
  them (a label whole), one block per speaker; held, released and recovered with it; a presentation saved before f848 gated at load;
- the night's tally of mends (hygiene.REPAIRS) counts the story's and the notes' lines once, when shown, and nothing else;
- rule 8 (docs/design/45 section 2): a second character's line said, held and released goes to their page and record, and one left
  untold is saved as theirs;
- the scan, each road planted and caught. What a source scan cannot see, and this one does not: an output or a channel reached
  through getattr with a name made at run time, exec or eval, a channel handed to another function and called there, a lambda handed
  a channel, the console's channel() kept under another name (chan = console.channel) or a channel kept on an attribute (self.ch), a
  module that re-exports the console under a name of its own, words the page builds in JavaScript itself, an actor's channel held
  under a name that does not say so, the text seam's own write in the bridge handed a record's words, a view classed COMPOSED that
  reads a new field of a record without told() beside the fields it reads today (the check catches only one with no told() at all),
  a raw write by an object that is a channel but is held under no name the scan knows (not channel(), now(), STDOUT, Stdout() or
  Channel() or a class of its own built in place, a name holding one, or an `out`), an output got from a channel and called later
  through another name or another function, a print or write reached through a function passed in, and ids or classes the page links
  through `dataset` or builds into a class name (a field the handle check does not see: a place type of two words would be mended
  and split the class; every type is one word today), and `logging` (its handlers may write to stderr, which in the terminal is the
  page; the game's code uses none today).
Run: python tools/sim/page_words_848_test.py"""
import ast
import json
import re
import sys
from pathlib import Path
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 848)
simlib.install(stub)
import config
from core import paths
from core.models import KeyItem, Companion, Passive, PowerTier
from engine import actor, hygiene, loot, turnlog
from llm.gateway import LLMError
from ui import console
from ui.gui import bridge as gui

ROOT = Path(__file__).resolve().parents[2]
BS = "\\"
bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


g = simlib.campaign("page_words_848", cls="warrior", seed=848, location="parth")
ws, store = g.scene, g.store
ws.enter("parth")
config.TURN_LOG_PATH = "turns_848.jsonl"
config.TURN_LOG = True
LOG = paths.written(config.TURN_LOG_PATH)

B = gui.Bridge()
B.install()


def since(mark: int, k: str = "text") -> list[dict]:
    return [e for i, e in B.log if i > mark and e.get("k") == k]


def mark() -> int:
    B.flush_text()
    return B.log[-1][0] if B.log else 0


def page_text(m: int) -> str:
    B.flush_text()
    return "".join(e["text"] for e in since(m))


def words(s: str) -> str:
    return " ".join(s.split())


def leaves(x) -> list[str]:
    if isinstance(x, dict):
        return [s for v in x.values() for s in leaves(v)]
    if isinstance(x, (list, tuple)):
        return [s for v in x for s in leaves(v)]
    return [x] if isinstance(x, str) else []


KING = "a blade forged for the_old_king"          # the gate makes a code a word: "the old king"
PLAYER = "the player once climbed it"              # ...and 'the player' you
PATH = "Saved in logs" + BS + "reports" + BS + "turn5.json."

try:
    # ---- 1. the story's lines and the game's notes, as before: the gate at the door changes nothing of what it does
    m = mark()
    console.narrate("The gate" + BS + " creaks." + BS + "tThe yard is still.")
    console.npc_says("Osric", "Don't" + BS + ' say "never".', "He shrugs" + BS + ".")
    console.say("Fine words, plainly said.", "Osric")
    console.note(PATH)
    console.ledger("You pay 3 coins for the cracked_plains map.")
    console.narrate("You push open the door; the inn is warm, loud, and smells of smoke.")
    t = page_text(m)
    check("the story's lines reach the page with no backslash, narration and speech", BS not in t.split("Saved in")[0]
          and "The gate creaks. The yard is still." in words(t) and "Don't say" in t, t)
    check("...the game's note keeps a file's path, and a code in a ledger line is a word", "logs" + BS + "reports" + BS in t
          and "cracked plains" in t, t)
    check("...a passage the gate leaves alone is untouched", "You push open the door; the inn is warm, loud, and smells of smoke." in t, t)

    # ---- 2. the lines that went ungated
    m = mark()
    console.combat_numbers(["wolf_2 bites you for 4", "you strike wolf_2 for 9"])
    console.combat_panel(["Round 2: wolf_2 is bleeding"])
    console.header("the_old_mill")
    console.show_journal(["The ferry runs at dawn." + BS + "nIt waits for no one."], ["Osric - " + PLAYER], ["Gave " + KING])
    console.show_stat_rules(["Strength for " + KING])
    console.print("A line printed for " + KING)
    t = page_text(m)
    check("the fight's numbers and its text pane are gated", "wolf_2" not in t and "wolf 2 bites you for 4" in t and "Round 2: wolf 2 is bleeding" in t, t)
    check("a header, the journal's facts, people and history, a stat rule and a print of the console's own are gated",
          "the old mill" in t and "the_" not in t and BS not in t and "you once climbed it" in t and "the player" not in t, t)

    item = loot.make_drop(5, "legendary", __import__("random").Random(3))
    item.description = "Cut from " + KING + ", that " + PLAYER + "."
    saved_desc = item.description
    m = mark()
    console.legendary_reveal(item)
    t = page_text(m)
    check("a legendary find's description is gated on the page", "the old king" in t and "you once climbed it" in t and "the_old_king" not in t, t)
    check("...and the item's own words are not altered by showing them", item.description == saved_desc)

    c = ws.player.character
    c.inventory = [item]
    c.key_items = [KeyItem(id="letter_848", name="a sealed letter", description="For " + KING + ".", kind="quest", source="Pell", day=3)]
    c.companions = [Companion(id="hound_848", name="Brin", description="a hound " + PLAYER, source="tamed_in_the_woods")]
    c.actives[0].description = "A cut " + KING + "." + BS + "nIt stings."
    c.passives = [Passive(id="sb", name="Line Holder", description="Learned from " + KING + ".", tier=PowerTier.LIGHT, mechanic="shield_bearer", value=1)]
    c.custom_class = c.custom_class
    before = (item.description, c.key_items[0].description, c.companions[0].description, c.actives[0].description, c.passives[0].description)
    m = mark()
    console.show_inventory(c)
    console.show_player_block(c, "the_old_mill", "Day 1 · 9:40", [("health", 10, 10)])
    console.show_actives(c.actives[:2])
    console.show_lessons([c.actives[0], c.passives[0]])
    console.show_passives(c.passives[:1])
    t = page_text(m)
    check("the pack in the terminal's words: a legendary's description and a key item's are gated", "For a blade forged for the old king." in t
          and "the_old_king" not in t, t[:600])
    check("the character sheet, the cards of abilities and of traits: a companion's, an ability's and a trait's words are gated",
          "a hound you once climbed it" in t and "tamed in the woods" in t and "It stings." in t and BS not in t and "the player" not in t
          and "the old mill" in t, t[-900:])
    check("...and none of the character's own words is altered", before == (item.description, c.key_items[0].description,
          c.companions[0].description, c.actives[0].description, c.passives[0].description))

    interp = type("Interp", (), {"custom_class": "Warden of the_old_king", "archetype": c.archetype, "focus": "the_gate", "constraints": [],
                                 "combat_identity": "shield and " + PLAYER, "themes": ["the_wall"], "uses_companions": False})()
    m = mark()
    console.show_class(interp)
    t = page_text(m)
    check("the class read at the Threshold is gated", "Warden of the old king" in t and "you once climbed it" in t and "_" not in t.replace("─", ""), t)

    # ---- 3. the window's data: a panel, the fight pane, the home page, creation's page, the status strip, the waits
    def sent_panel(name: str, data: dict) -> dict:
        m = mark()
        with console.scope("#" + name):
            console.panel(name, data)
        return (since(m, "panel") or [{}])[-1].get("data") or {}

    data = {"facts": ["The ferry runs " + PLAYER], "items": [{"uid": "ab_12", "name": "Brin's collar", "flavour": "For " + KING,
            "use": "healing draught"}], "nodes": [{"id": "trading_square", "name": "the trading_square", "state": "here"}]}
    held = json.dumps(data)
    got = sent_panel("journal", data)
    check("a panel's data is gated on its way to the window, every field the journal's page does not send back among it",
          "the ferry runs you once climbed it" in " ".join(leaves(got)).lower() and "For a blade forged for the old king" in leaves(got)
          and got["nodes"][0]["id"] == "trading square" and got["items"][0]["uid"] == "ab 12", got)
    check("...and the data handed in is not altered by showing it", json.dumps(data) == held)
    got = sent_panel("party", {"members": [{"id": "h_848", "state": "the_old_king fallen, back on its feet", "mode": "the player waits"}]})
    check("a field shown as words is gated whatever it is called (the party's state and mode): no field is kept by its name alone",
          got["members"][0] == {"id": "h_848", "state": "the old king fallen, back on its feet", "mode": "you wait"}, got)
    kept = {}
    for scope, keep in console.HANDLES_OF.items():
        probe = {f: "x_" + f + "_" + BS + "n{v}" for f in sorted(keep)}
        m = mark()
        if scope.startswith("panel:"):
            with console.scope("#" + scope[6:]):
                console.panel(scope[6:], {"rows": [dict(probe)]})
            got = ((since(m, "panel") or [{}])[-1].get("data") or {}).get("rows", [{}])[0]
        else:
            getattr(console, scope)({"rows": [dict(probe)]})
            got = ((since(m, {"combat_state": "combat"}.get(scope, scope)) or [{}])[-1].get("data") or {}).get("rows", [{}])[0]
        if got != probe:
            kept[scope] = got
    check("each handle each page declares comes back from the page byte for byte, where the gate would change it", not kept, kept)
    r0 = (dict(hygiene.REPAIRS), dict(__import__("engine.names", fromlist=["x"]).REPAIRS))
    for _ in range(3):
        sent_panel("journal", data)
        console.show_journal(["The ferry runs " + PLAYER], [], [])
    check("a panel and a view redrawn three times count nothing in the night's tally of mends (hygiene.REPAIRS, names.REPAIRS)",
          r0 == (dict(hygiene.REPAIRS), dict(__import__("engine.names", fromlist=["x"]).REPAIRS)), (r0, dict(hygiene.REPAIRS)))
    r0 = dict(hygiene.REPAIRS)
    console.note("You find the_old_well.")
    check("...while a note the gate mends counts once, as before f848", hygiene.REPAIRS["id"] == r0.get("id", 0) + 1, (r0, dict(hygiene.REPAIRS)))

    from scenes import combat_scene as cs
    from engine import combat
    me = combat.fighter_from_character(c)
    foes = [combat.fighter_from_creature(g.world.bestiary["wolf"], 3, "normal", "e0", name="wolf_1")]
    fight = combat.Combat(fighters=[me] + foes, place="parth")
    pane = cs.CombatScene(ws, fight, "wolf").pane_data("even")
    ids = [mv["id"] for mv in pane["moves"]]
    m = mark()
    console.combat_state(pane)
    got = (since(m, "combat") or [{}])[-1].get("data") or {}
    check("the fight pane's data is gated: a foe's name and an ability's card", got and got["enemies"][0]["name"] == "wolf 1"
          and "the_old_king" not in json.dumps(got), got and got["enemies"][0]["name"])
    check("...its handles are not: each ability's id as the pane uses it", got and [mv["id"] for mv in got["moves"]] == ids, ids)
    check("...and the fight's own data is not altered", pane["enemies"][0]["name"] == "wolf_1")

    from core import credits
    m = mark()
    console.home(dict(title="Meravia", credits=credits.text(), saves=[{"name": "my_game", "line": "Osric of the_old_mill"}]))
    console.creation({"step": "confirm_class", "goddess": "So " + PLAYER + ".", "ask": {"send": "create:name", "label": "Your name"}})
    home = (since(m, "home") or [{}])[-1].get("data") or {}
    game = next((v[0] for v in home.values() if isinstance(v, list) and v), {})          # the one game listed
    cr = (since(m, "creation") or [{}])[-1].get("data") or {}
    check("the home page's and creation's words are gated", game.get("line") == "Osric of the old mill" and cr.get("goddess")
          == "So you once climbed it.", (home, cr))
    check("...but the credits, authored, reach the window's home page as written", home.get("credits") == credits.text() and
          hygiene.clean(credits.text()) != credits.text(), home.get("credits", "")[:80])
    m = mark()
    ws.command("#credits")
    check("...and the terminal's #credits too, by their own declared road (console.credits, AUTHORED), not `out`",
          page_text(m).strip() == credits.text().strip(), page_text(m)[:80])
    check("...a save's name and creation's own handles are kept as they are", game.get("name") == "my_game"
          and cr.get("step") == "confirm_class" and cr["ask"]["send"] == "create:name", (home, cr))

    m = mark()
    console.status_block("Day 1", "clear", "the_old_mill", "by the_well", {"health": (5, 10), "mana": (1, 2), "stamina": (3, 4)}, 1, 0, 10)
    console.busy_text("the_crowd thins")
    console.setup_progress(0.5, "the_model wakes")
    st = (since(m, "status") or [{}])[-1]
    sp = (since(m, "setup_progress") or [{}])[-1]
    check("the status strip, the waiting words and the load's progress are gated", st.get("place") == "the old mill" and st.get("spot") == "by the well"
          and getattr(B, "busy_label", "") == "the crowd thins" and sp.get("text") == "the model wakes", (st, B.__dict__.get("busy_label"), sp))

    # ---- 4. what is the game's own machinery on purpose keeps its words: the debug lines and the start-up and shutdown lines
    m = mark()
    console.out("KeyError: 'other_key' in turn_ticks")
    t = page_text(m)
    check("the start-up and shutdown lines (a fault's own report) are not gated, and are the only output besides debug that is not",
          "'other_key' in turn_ticks" in t and set(getattr(console, "UNGATED", {"?": 1})) == {"debug", "out"}, (t, getattr(console, "UNGATED", None)))

    # ---- 5. the journal, through the scene: a person's note held in the save
    from engine import regard
    n = next(x for x in store.load_npcs([r.id for r in store.npc_rows()]) if x.id != "maren")
    seen = regard.own(n, ws.acting)
    seen.met, seen.name_known, seen.journal_note = True, True, "Sells rope by the_quay, " + PLAYER + "."
    store.save_npc(n)
    note0 = seen.journal_note
    m = mark()
    with console.scope("#journal"):
        ws.show_journal()
    got = (since(m, "panel") or [{}])[-1].get("data") or {}
    m2 = mark()
    ws.show_journal()
    t = page_text(m2)
    check("the journal's panel holds a person's note gated", "Sells rope by the quay, you once climbed it." in leaves(got), [s for s in leaves(got) if "rope" in s])
    check("...and the terminal's journal too", "Sells rope by the quay, you once climbed it." in t, t)
    check("...and the note in the save is not altered by showing it", regard.of(store.load_npcs([n.id])[0], ws.acting).journal_note == note0)

    # ---- 6. the record: what the turn log keeps as shown is what the page was given
    def rows() -> list[dict]:
        return [json.loads(l) for l in LOG.read_text(encoding="utf-8").splitlines() if l.strip()] if LOG.exists() else []

    STAGED = "You wait by the door. (Osric looks away.) The rain does not stop."
    PLAIN = "The rain does not stop."
    n0 = len(rows())
    m = mark()
    turnlog.begin(taps=True)
    with actor.bind(ws.actor):
        with ws.operation("test", "a round") as op:
            console.narrate(STAGED)
            console.say("Wait" + BS + " here.", "Osric")
            console.npc_says("Osric", "Fine.", "He nods.")
            console.note("You find the_old_well.")
            console.combat_numbers(["wolf_2 bites you for 4"])
            console.narrate(PLAIN)
    turnlog.end()
    t = page_text(m)
    got = (rows()[n0:] or [{}])[-1].get("shown") or []
    by = [s["text"] for s in got]
    check("narration: the record is the page's words when the gate changed them (a stage direction taken out)",
          by and by[0] == "You wait by the door. The rain does not stop." and "(Osric looks away.)" not in t and "You wait by the door. The rain does not stop." in t, by)
    check("speech: the record is the page's (no backslash)", len(by) > 2 and by[1] == "Osric: Wait here." and by[2].endswith('Osric: "Fine."')
          and "Wait here." in t, by)
    check("a game's note and a fight's numbers: the record is the page's", "You find the old well." in by and "wolf 2 bites you for 4" in by
          and "You find the old well." in t and "wolf 2 bites you for 4" in t, by)
    check("...and a passage the gate left alone is kept as it was", by and by[-1] == PLAIN, by)
    check("the operation's own record of its lines (for a game closed before they were shown) holds the page's words too",
          op.state == "committed" and not [x for x in op.lines if "looks away" in x or "the_old" in x or BS in x], op.lines)

    n0 = len(rows())
    stub.plan = [{"kind": "give", "target": "nobody_848", "item": "the_moon"}]
    m = mark()
    with actor.bind(ws.actor):
        ws.play("I give the moon away")
    t = page_text(m)
    row = (rows()[n0:] or [{}])[-1]
    rec = [s["text"] for s in row.get("shown") or []]
    check("a refusal: the record holds what the page showed, word for word", rec and all(words(x.split(": ", 1)[-1]) in words(t) for x in rec)
          and "the_moon" not in json.dumps(rec), (rec, t[-400:]))

    n0 = len(rows())
    m = mark()
    turnlog.begin(taps=True)
    with actor.bind(ws.actor):
        with ws.operation("test", "rolled back") as op2:
            console.narrate(STAGED)
            raise LLMError("the model failed")
        console.note("You find the_old_well.")
    turnlog.end(rolled_back=True)
    t = page_text(m)
    row = (rows()[n0:] or [{}])[-1]
    check("a rolled back operation: nothing it held reaches the page or the record, and the row says it rolled back",
          op2.state == "rolled_back" and "You wait by the door" not in t and [s["text"] for s in row.get("shown") or []] == ["You find the old well."]
          and row.get("rolled_back") is True, (op2.state, row))

    # ---- 7. rule 8: a second character, on a page of their own
    class Own(console.Channel):
        def __init__(self):
            self.text = []

        def write(self, text, end="\n"):
            self.text.append(text + end)

    other = simlib.stood_beside(ws, "second")
    theirs = Own()
    mine_page = ws.actor.out
    second = actor.ActorContext(player=other, out=theirs, registers=actor.Registers())
    n0, first_shown = len(rows()), actor.SHARED.shown
    m = mark()
    with actor.bind(second):
        turnlog.begin(taps=True)
        console.narrate(STAGED)
        turnlog.end(command={"text": "#look", "changed": ["x"], "turn": 1})
    their_text = "".join(theirs.text)
    row = (rows()[n0:] or [{}])[-1]
    check("rule 8: the second character's record holds what their page was given, under their id",
          row.get("actor") == "second" and [s["text"] for s in row.get("shown") or []] == ["You wait by the door. The rain does not stop."]
          and "You wait by the door. The rain does not stop." in their_text, (row, their_text))
    check("...and the first character's page and record are untouched", page_text(m) == "" and actor.SHARED.shown == first_shown
          and actor.SHARED.open_turn is None and ws.actor.out is mine_page, (page_text(m), actor.SHARED.shown, first_shown))
    del ws.player_of
finally:
    B.uninstall()


# ---- 8. the scan: every way onto the page passes the gate (what it cannot see is listed in the docstring)
SEAM_EMITS = {"text": {"write", "flush_text", "_desktop_group"}, "panel": {"panel", "_desktop_group"}, "combat": {"combat_state"}, "home": {"home"}, "creation": {"creation"},
              "status": {"status_block"}, "busy": {"busy"}, "setup_progress": {"setup_progress"}}     # words gated at the door upstream
NO_WORDS_EVENTS = ("prompt", "side_begin", "side_end", "combat_end", "home_end", "creation_end", "ended",
                   "warming", "accepted")       # (f961) the phone's: the model is loading, a line was taken
NOT_THE_GAMES = {"echo": "the player's own line shown back as typed", "update": "the updater's", "update_progress": "the updater's"}
GATED = set(console.NAMES) - set(console.UNGATED) - set(console.AUTHORED) - set(console.NO_WORDS)
PRIVATE = {"_PLAIN", "_passed", "_printing", "_tally", "_door", "_carried", "_walk", "_mend", "_scope", "_bound", "_process"}   # the door's own


class Source:
    """One file's ways to the console: the names it holds the module under and the members it imported by name."""

    def __init__(self, rel: str, source: str):
        self.rel, self.tree = rel, ast.parse(source)
        self.mods, self.members = set(), {}
        for n in ast.walk(self.tree):
            if isinstance(n, ast.Import):
                for a in n.names:
                    if a.name == "ui.console":
                        self.mods.add(a.asname or "ui.console")
            elif isinstance(n, ast.ImportFrom) and n.module == "ui":
                for a in n.names:
                    if a.name == "console":
                        self.mods.add(a.asname or "console")
            elif isinstance(n, ast.ImportFrom) and n.module == "ui.console":
                for a in n.names:
                    self.members[a.asname or a.name] = a.name
        self.pprints = {a.asname or a.name for n in ast.walk(self.tree) if isinstance(n, ast.ImportFrom) and n.module == "pprint" for a in n.names}
        self.own_channels = {n.name for n in ast.walk(self.tree) if isinstance(n, ast.ClassDef)
                             and any(ast.unparse(x).split(".")[-1] in ("Channel", "Stdout") for x in n.bases)}

    def member(self, f) -> str:
        """The console member a call's function is, or ''."""
        if isinstance(f, ast.Attribute) and ast.unparse(f.value) in self.mods:
            return f.attr
        if isinstance(f, ast.Name) and f.id in self.members:
            return self.members[f.id]
        return ""

    def functions(self):
        yield "<module>", self.tree
        for n in ast.walk(self.tree):
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
                yield n.name, n

    def channel(self, e, chans) -> bool:
        """A channel for certain: the console's channel(), now() or STDOUT (under any name), or a name holding one."""
        if isinstance(e, ast.Call) and (self.member(e.func) in ("channel", "now", "Channel", "Stdout")
                                        or (isinstance(e.func, ast.Name) and e.func.id in self.own_channels)):
            return True                                        # a channel asked for, or one built here
        if isinstance(e, ast.Attribute) and ast.unparse(e.value) in self.mods and e.attr == "STDOUT":
            return True
        if isinstance(e, ast.Name) and self.members.get(e.id) == "STDOUT":
            return True
        return isinstance(e, ast.Name) and e.id in chans

    def maybe(self, e, chans) -> bool:
        """...or what may be one: anything's `out` (an actor's channel, whatever its holder is called)."""
        return self.channel(e, chans) or (isinstance(e, ast.Attribute) and e.attr == "out")

    def chans_of(self, fn) -> set:
        chans = set()
        for n in ast.walk(fn):
            if isinstance(n, ast.Assign):
                pairs = []
                for t in n.targets:
                    if isinstance(t, ast.Tuple) and isinstance(n.value, ast.Tuple):
                        pairs += list(zip(t.elts, n.value.elts))
                    else:
                        pairs.append((t, n.value))
                for t, v in pairs:
                    if isinstance(t, ast.Name) and self.channel(v, chans):
                        chans.add(t.id)
        return chans


def ways_past(rel: str, source: str) -> list[str]:
    """A file's ways onto the page that skip the console's door."""
    if rel == "ui/console.py":
        return []
    S, out = Source(rel, source), []
    for n in ast.walk(S.tree):
        if isinstance(n, ast.ImportFrom) and n.module == "ui.console":
            out += [f"{rel}:{n.lineno} imports console's private {a.name}" for a in n.names if a.name in PRIVATE]
        if isinstance(n, ast.Attribute) and ast.unparse(n.value) in S.mods and n.attr in PRIVATE:
            out.append(f"{rel}:{n.lineno} console.{n.attr}, private")
    for n in ast.walk(S.tree):
        if isinstance(n, ast.ClassDef) and any(ast.unparse(x).split(".")[-1] in ("Channel", "Stdout") for x in n.bases):
            out += [f"{rel}:{m.lineno} a channel of its own writes to the page ({n.name}.{m.name})" for m in n.body
                    if isinstance(m, ast.FunctionDef) and m.name in ("write", "emit")]
        if isinstance(n, ast.Attribute) and n.attr == "__dict__" and ast.unparse(n.value) in S.mods:
            out.append(f"{rel}:{n.lineno} console.__dict__")
    inner = {}
    for fname, fn in S.functions():
        for node in ast.walk(fn):
            inner[id(node)] = fname                                # the last function walked that holds it is the innermost
    for fname, fn in S.functions():
        chans = S.chans_of(fn)
        stood = {ast.unparse(c.args[0]) for c in ast.walk(fn) if isinstance(c, ast.Call) and isinstance(c.func, ast.Attribute)
                 and c.func.attr == "set" and c.args and S.maybe(c.func.value, chans)}     # the outputs this function stands in for
        got = {t.id for n in ast.walk(fn) if isinstance(n, ast.Assign) and isinstance(n.value, ast.Call) and isinstance(n.value.func, ast.Attribute)
               and n.value.func.attr == "get" and S.maybe(n.value.func.value, chans) for t in n.targets if isinstance(t, ast.Name)}
        got |= {t.id for n in ast.walk(fn) if isinstance(n, ast.Assign) and isinstance(n.value, ast.Attribute) and n.value.attr in ("write", "emit")
                and S.maybe(n.value.value, chans) for t in n.targets if isinstance(t, ast.Name)}          # a channel's write kept in a name
        outs_ = {t.id: "stderr" if "err" in ast.unparse(n.value) else "stdout" for n in ast.walk(fn) if isinstance(n, ast.Assign)
                 and re.fullmatch(r"sys\.(__)?std(out|err)", ast.unparse(n.value)) for t in n.targets if isinstance(t, ast.Name)}   # a name holding one
        for node in ast.walk(fn):
            if not isinstance(node, ast.Call) or inner.get(id(node)) != fname:
                continue
            f, m = node.func, S.member(node.func)
            lit = node.args[0].value if node.args and isinstance(node.args[0], ast.Constant) else None
            if isinstance(f, ast.Name) and f.id in got:
                out.append(f"{rel}:{node.lineno} an output got from a channel called here, outside any stand-in")
            elif isinstance(f, ast.Name) and f.id == "print" and not m:
                to = next((k.value for k in node.keywords if k.arg == "file"), None)
                if to is not None and ast.unparse(to) in ("sys.stderr", "sys.__stderr__"):
                    out.append(f"{rel}:{node.lineno} stderr written")
                else:
                    out.append(f"{rel}:{node.lineno} print to the page (file= other than sys.stderr)")
            elif isinstance(f, ast.Attribute) and f.attr in ("write", "writelines") and ("stderr" in ast.unparse(f.value)
                                                                                      or (isinstance(f.value, ast.Name) and f.value.id in outs_)):
                out.append(f"{rel}:{node.lineno} {outs_.get(ast.unparse(f.value)) or ('stderr' if 'stderr' in ast.unparse(f.value) else 'stdout')} written")
            elif isinstance(f, ast.Attribute) and ast.unparse(f.value) == "traceback" and f.attr.startswith("print_"):
                out.append(f"{rel}:{node.lineno} stderr written")
            elif (isinstance(f, ast.Attribute) and ast.unparse(f.value) == "pprint" and f.attr in ("pprint", "pp")) \
                    or (isinstance(f, ast.Name) and f.id in S.pprints):
                out.append(f"{rel}:{node.lineno} pprint to stdout")
            elif isinstance(f, ast.Attribute) and f.attr == "print" and ast.unparse(f.value) == "builtins":
                out.append(f"{rel}:{node.lineno} builtins.print")
            elif isinstance(f, ast.Attribute) and f.attr == "write" and ast.unparse(f.value) == "os":
                out.append(f"{rel}:{node.lineno} os.write")
            elif isinstance(f, ast.Attribute) and f.attr in ("write", "writelines") and "stdout" in ast.unparse(f.value):
                out.append(f"{rel}:{node.lineno} stdout written")
            elif isinstance(f, ast.Name) and f.id == "getattr" and len(node.args) > 1 and ast.unparse(node.args[0]) in S.mods \
                    and isinstance(node.args[1], ast.Constant):
                out.append(f"{rel}:{node.lineno} getattr(console, {node.args[1].value!r})")
            elif m == "now" and not (lit is not None and lit not in GATED):
                out.append(f"{rel}:{node.lineno} console.now(...) of a gated output, past the door")
            elif isinstance(f, ast.Attribute) and f.attr in ("write", "emit") and S.maybe(f.value, chans):
                out.append(f"{rel}:{node.lineno} the channel's raw {f.attr}")
            elif isinstance(f, ast.Attribute) and f.attr == "get" and (S.channel(f.value, chans) or (S.maybe(f.value, chans) and lit in GATED)) \
                    and ast.unparse(node.args[0]) not in stood if node.args else False:
                out.append(f"{rel}:{node.lineno} an output got from a channel and not stood in for")
            elif isinstance(f, ast.Attribute) and f.attr in GATED and S.maybe(f.value, chans):
                out.append(f"{rel}:{node.lineno} the channel's {f.attr} called past the door")
            elif isinstance(f, ast.Call) and isinstance(f.func, ast.Attribute) and f.func.attr == "get" and S.maybe(f.func.value, chans):
                out.append(f"{rel}:{node.lineno} an output got from a channel and called")
            elif rel.startswith("ui/gui/") and isinstance(f, ast.Attribute) and f.attr == "write" and ast.unparse(f.value) == "self" \
                    and fname not in SEAM_EMITS["text"]:
                out.append(f"{rel}:{node.lineno} the page's text written outside the text seam ({fname})")
            elif isinstance(f, ast.Attribute) and f.attr == "emit" and rel.startswith("ui/gui/"):
                k = next((kw.value for kw in node.keywords if kw.arg == "k"), None)
                kind = k.value if isinstance(k, ast.Constant) else None
                if kind is None:
                    out.append(f"{rel}:{node.lineno} the window's event of no fixed kind")
                elif kind in SEAM_EMITS and fname not in SEAM_EMITS[kind]:
                    out.append(f"{rel}:{node.lineno} the window's {kind!r} event outside the seam's answer ({fname})")
                elif kind not in SEAM_EMITS and kind not in NO_WORDS_EVENTS and kind not in NOT_THE_GAMES:
                    out.append(f"{rel}:{node.lineno} the window's event {kind!r} is not classed")
    return out


def prompts_of(rel: str, source: str) -> int:
    """input() handed a prompt: Python writes it to stdout, past the door (the terminal's own ask in ui/console.py is the door's)."""
    return 0 if rel == "ui/console.py" else sum(1 for n in ast.walk(ast.parse(source)) if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == "input"
               and (n.args or n.keywords))


def calls_of(rel: str, source: str, member: str) -> list[str]:
    """The functions of a file that call this console member (under any name), or now() of it, once for each call."""
    S, got = Source(rel, source), []
    for fname, fn in S.functions():
        if fname == "<module>":
            continue
        for node in ast.walk(fn):
            if isinstance(node, ast.Call) and (S.member(node.func) == member or (S.member(node.func) == "now" and node.args
                                                                                and isinstance(node.args[0], ast.Constant) and node.args[0].value == member)):
                got.append(fname)
    return got


PASSED = {"scenes/world.py": ["recover_unshown", "show"]}   # words that passed the gate when they were held: the release, the recovery
# `out` is not gated: it carries the game's own start-up, shutdown and fault lines, never a save's or a model's words. Its callers, each
# with what it prints there; a new one fails here until it is read and added, or moved onto a gated output.
OUT_CALLERS = {"main.py": (13, "the model server unreachable, the launch screen's and the runtime's own lines, the data's and the world's "
                               "problems, the fault and shutdown lines and the traceback"),
               "scenes/goddess.py": (2, "leaving the Threshold: one fixed line")}
AUTHORED_CALLERS = {"scenes/world.py": (1, "#credits: the credits file, as written")}
PROMPTS = {"main.py": (1, "'Press Enter to close...' after a fault: a shutdown line, as `out`'s, asked as the window closes")}
STDERR = {"ui/gui/__init__.py": (1, "the window could not open: the reason and the browser's address, said before any page is up")}
found, passes, outs, authored, prompts, errs = [], {}, {}, {}, {}, {}
for rel in simlib.game_files():
    rel, src = rel.as_posix(), (ROOT / rel).read_text(encoding="utf-8")
    ways = ways_past(rel, src)
    found += [w for w in ways if not w.endswith("stderr written")]
    if [w for w in ways if w.endswith("stderr written")]:
        errs[rel] = len([w for w in ways if w.endswith("stderr written")])
    if prompts_of(rel, src):
        prompts[rel] = prompts_of(rel, src)
    for member, into in (("passed", passes), ("out", outs), ("credits", authored)):
        got = calls_of(rel, src, member)
        if got:
            into[rel] = sorted(got) if member == "passed" else len(got)
check("no way onto the page in the game's code skips the gate", not found, found)
check("words are handed on as having passed the gate in exactly two places: the hold's release and the recovery at load", passes == PASSED, passes)
check("`out`, which is not gated, is called only where it is declared, and as many times (OUT_CALLERS)",
      outs == {f: n for f, (n, _) in OUT_CALLERS.items()}, outs)
check("...and the authored credits only by #credits (AUTHORED_CALLERS)", authored == {f: n for f, (n, _) in AUTHORED_CALLERS.items()}, authored)
check("...and input() with a prompt only where declared (PROMPTS), and a new one is caught", prompts == {f: n for f, (n, _) in PROMPTS.items()}
      and prompts_of("engine/planted.py", "def f(x):\n    return input(x.d)\n") == 1, prompts)
check("...and stderr written only where declared (STDERR), each form planted caught: a print to it, its write, traceback's print",
      errs == {f: n for f, (n, _) in STDERR.items()} and sum(w.endswith("stderr written") for w in ways_past("engine/planted.py",
      "import sys, traceback\ndef f(x):\n    print(x.d, file=sys.stderr)\n    sys.stderr.write(x.d)\n    sys.__stderr__.writelines([x.d])\n"
      "    traceback.print_exc()\n    e = sys.stderr\n    e.write(x.d)\n")) == 5, errs)
PLANTED = {
    "a print": "def f(x):\n    print(x.description)\n",
    "a print to sys.__stdout__": "import sys\ndef f(x):\n    print(x.description, file=sys.__stdout__)\n",
    "builtins.print": "import builtins\ndef f(x):\n    builtins.print(x.description)\n",
    "a write to stdout": "import sys\ndef f(x):\n    sys.stdout.write(x.name)\n",
    "now() of an output": "from ui import console\ndef f(x):\n    console.now('narrate')(x.line)\n",
    "channel().get(name)(...)": "from ui import console\ndef f(x):\n    console.channel().get('narrate')(x.description)\n",
    "a channel held in a name": "from ui import console\ndef f(x):\n    ch = console.channel()\n    ch.narrate(x.description)\n",
    "an actor's out": "from engine import actor\ndef f(x):\n    actor.current().out.narrate(x.description)\n",
    "the channel's output": "from ui import console\ndef f(x):\n    console.channel().note(x.line)\n",
    "_PLAIN": "from ui import console\ndef f(x):\n    console._PLAIN['narrate'](x.description)\n",
    "_passed set": "from ui import console as con\ndef f(x):\n    con._passed.set(True)\n",
    "_printing imported": "from ui.console import _printing\n",
    "channel().write": "from ui import console\ndef f(x):\n    console.channel().write(x.description)\n",
    "channel().emit": "from ui import console\ndef f(x):\n    console.channel().emit((x.description,), ' ', '\\n', False)\n",
    "STDOUT.write": "from ui import console\ndef f(x):\n    console.STDOUT.write(x.description)\n",
    "STDOUT.get(name)(...)": "from ui import console\ndef f(x):\n    console.STDOUT.get('narrate')(x.description)\n",
    "a Channel subclass's write": "from ui import console\nclass Mine(console.Channel):\n    def write(self, text, end=''):\n        pass\n",
    "self.out.narrate": "def f(self, x):\n    self.out.narrate(x.description)\n",
    "ws.actor.out.write": "def f(ws, x):\n    ws.actor.out.write(x.description)\n",
    "getattr(console, '_PLAIN')": "from ui import console\ndef f(x):\n    getattr(console, '_PLAIN')['narrate'](x)\n",
    "getattr(console, 'passed')()": "from ui import console\ndef f(x):\n    with getattr(console, 'passed')():\n        console.narrate(x)\n",
    "console.__dict__[...]": "from ui import console\ndef f(x):\n    console.__dict__['_PLAIN']['narrate'](x)\n",
    "os.write(1, ...)": "import os\ndef f(x):\n    os.write(1, x.description.encode())\n",
    "a .get excused by the .set of another output": "from ui import console\ndef f(x):\n    ch = console.channel()\n    ch.set('note', print)\n"
                                                   "    ch.get('narrate')\n",
    "the stand-in excuse, then the output called raw": "from ui import console\ndef f(x):\n    ch = console.channel()\n    g = ch.get('narrate')\n"
                                                      "    ch.set('narrate', g)\n    g(x.d)\n",
    "pprint.pprint": "import pprint\ndef f(x):\n    pprint.pprint(x.d)\n",
    "pp imported": "from pprint import pp\ndef f(x):\n    pp(x.d)\n",
    "stdout.buffer.write": "import sys\ndef f(x):\n    sys.stdout.buffer.write(x.d.encode())\n",
    "stdout.writelines": "import sys\ndef f(x):\n    sys.stdout.writelines([x.d])\n",
    "print to a name holding stdout": "import sys\ndef f(x):\n    o = sys.stdout\n    print(x.d, file=o)\n",
    "a Stdout built and written": "from ui import console\ndef f(x):\n    console.Stdout().write(x.d)\n",
    "a channel class of its own built and written": "from ui import console\nclass Mine(console.Stdout):\n    pass\ndef f(x):\n    Mine().write(x.d)\n",
    "STDOUT imported by name": "from ui.console import STDOUT as S\ndef f(x):\n    S.write(x.d)\n",
    "Stdout imported by name, built and written": "from ui.console import Stdout as O\ndef f(x):\n    O().write(x.d)\n",
    "Channel imported by name, built and written": "from ui.console import Channel\ndef f(x):\n    Channel().emit((x.d,), ' ', '', False)\n",
    "a name holding stdout, written": "import sys\ndef f(x):\n    o = sys.stdout\n    o.write(x.d)\n",
    "a channel's write kept in a name": "from ui import console\ndef f(x):\n    ch = console.channel()\n    w = ch.write\n    w(x.d)\n",
}
missed = [k for k, src in PLANTED.items() if not ways_past("engine/planted.py", src)]
check("...each road planted is caught: " + ", ".join(PLANTED), not missed, missed)
GUI = {"an event no one classed": "def f(self, x):\n    self.emit(k='toast', text=x.description)\n",
       "a text event outside the seam's answer": "def f(self, x):\n    self.emit(k='text', text=x.description, kind='narration')\n",
       "a panel built in the bridge": "def f(self, x):\n    self.emit(k='panel', name='journal', data={'facts': [x.note]})\n",
       "an event of no fixed kind": "def f(self, x, kk):\n    self.emit(k=kk, text=x.description)\n",
       "a bridge method writing the page's text outside the text seam": "def toast(self, x):\n    self.write(x.description)\n"}
missed = [k for k, src in GUI.items() if not ways_past("ui/gui/planted.py", src)]
check("...and in the window's bridge: " + ", ".join(GUI), not missed, missed)
ALIASED = {"passed": ("from ui.console import passed\ndef tell(x):\n    with passed():\n        pass\n", "passed"),
           "passed, another alias": ("from ui import console as con\ndef tell(x):\n    with con.passed():\n        pass\n", "passed"),
           "out, another alias": ("import ui.console as con\ndef tell(x):\n    con.out(x.description)\n", "out"),
           "now('out')": ("from ui import console\ndef tell(x):\n    console.now('out')(x.description)\n", "out")}
missed = [k for k, (src, member) in ALIASED.items() if calls_of("engine/planted.py", src, member) != ["tell"]]
check("...and `passed` and `out` are found under any name the console is imported as", not missed, missed)

door = [n for n in console.NAMES if not getattr(getattr(console, n), "gated", False)]
check("every output and every name of the seam passes the console's door, gated, but those declared (UNGATED, AUTHORED)",
      set(door) == set(console.UNGATED) | set(console.AUTHORED), door)
COMPOSED = {"legendary_reveal", "show_inventory", "show_player_block", "show_actives", "show_lessons", "show_passives", "show_class"}
TEXT = {"print", "say", "narrate", "npc_says", "dialogue", "wait", "note", "ledger", "combat_panel", "combat_numbers", "header",
        "show_journal", "show_stat_rules", "show_sheet", "show_help", "inventory_observation"}
SEAMS = {"ask", "scope", "kind", "status_block", "busy_text", "panel", "setup_progress", "home", "home_done", "creation", "creation_done",
         "combat_state"}                  # the window's data, gated whole with its handles kept (held above for each that carries words)
known = COMPOSED | TEXT | SEAMS | set(console.UNGATED) | set(console.AUTHORED)


def unclassed(names) -> list[str]:
    return sorted(set(names) - known)


check("every output the console answers is classed here: its words handed in (gated as handed), its words read from a record (each "
      "gated where it is read, held above with a model's words planted), a name of the seam, or declared ungated or authored",
      not unclassed(console.NAMES), unclassed(console.NAMES))
check("...and a new output, or a new name of the seam, is caught until it is classed",
      unclassed(console.NAMES + ("show_planted",)) == ["show_planted"])
import inspect
CONSOLE = ast.parse((ROOT / "ui/console.py").read_text(encoding="utf-8"))
DEFS = {n.name: n for n in CONSOLE.body if isinstance(n, ast.FunctionDef)}


def reads_told(name: str, defs=None, depth: int = 2) -> bool:
    """An output that reads a record's words gates them with told(), itself or in a function of the console's it calls."""
    defs = DEFS if defs is None else defs
    fn = defs.get(name)
    if fn is None:
        return False
    called = {c.func.id for c in ast.walk(fn) if isinstance(c, ast.Call) and isinstance(c.func, ast.Name)}
    return "told" in called or (depth > 0 and any(reads_told(c, defs, depth - 1) for c in called if c in defs and c != name))


check("every output classed COMPOSED calls told() at all (a new field read without it is on the cannot-see list)", all(reads_told(n) for n in COMPOSED), [n for n in COMPOSED if not reads_told(n)])
planted = {n.name: n for n in ast.parse("def show_planted(x):\n    print(x.description)\n").body}
check("...and one planted without it is caught", not reads_told("show_planted", planted))

# The page (ui/gui/web/app.js): which field of which page's data it sends back or looks a thing up by, and which it shows as words. What
# can be told from the source: a field read in a command it sends (a "#..." / "home:" / "create:" string, crSend, homeSend), an index
# ([x.f]), a template it fills (x.f.replace("{...")) or a match of two fields (x.f === y.g) is sent; a field read in el()'s text, named()'s
# text or a textContent is shown. A page's render functions are named here by the seam or panel whose data they draw.
JS = "\n".join((ROOT / "ui/gui/web" / name).read_text(encoding="utf-8") for name in ("app.js", "game_panes.js", "combat_hit.js"))
PAGES = {"renderShop": "panel:shop", "renderGear": "panel:gear", "renderMap": "panel:map", "renderBoard": "panel:board",
         "renderPlaces": "panel:places", "renderParty": "panel:party", "renderAttrs": "panel:character", "renderQuests": "panel:quests",
         "renderDungeon": "panel:dungeon", "renderStanding": "panel:standing", "itemRow": "panel:inventory panel:stash",
         "rarityOf": "panel:shop panel:gear panel:inventory panel:stash panel:character", "hitLines": "combat_state",
         "onCombat": "combat_state", "renderCombat": "combat_state", "drawHomeGames": "home", "showCreation": "creation",
         "lookSentence": "creation", "crWho": "creation", "crAsk": "creation", "crPicker": "creation", "crPools": "creation", "crBody": "creation",
         "renderButtons": "", "isViewCmd": ""}       # the last two read the page's own state (prefs, state), no seam's data
PAGE_STATE = {"cr", "prefs", "state", "picks"}       # the page's own variables, never data the game handed it
# A field both sent and shown, kept as written (a handle): each with why no model's or player's words can reach it.
LOOK = "creation's look (engine/look.py page, from data/rules/look.yaml alone): authored words the page builds into the sentence it shows"
SHOWN_AND_SENT = {("home", "name"): "a save's name loads it, and is shown only for a save with no line: the player's own name for it",
                  ("creation", "say"): LOOK, ("creation", "with"): LOOK, ("creation", "word"): LOOK, ("creation", "noun"): LOOK,
                  ("creation", "after_people"): LOOK,
                  ("combat_state", "outcome"): "a blow's outcome, the engine's own word (engine/combat.py), looked up for the page's words and "
                                               "shown as itself only where the page has none"}
# A field both sent and shown and gated: the page sends back what it shows, so a mend on the way in is the same on the way back.
SENT_AS_SHOWN = {("combat_state", "name"), ("panel:map", "dir"), ("panel:places", "dir"), ("panel:dungeon", "n"), ("panel:dungeon", "on_floor"),
                 ("creation", "pick"), ("creation", "n")}


def _args(src: str, i: int) -> list[str]:
    depth, out, cur, q, j = 0, [], [], None, i
    while j < len(src):
        c = src[j]
        if q:
            cur.append(c)
            if c == "\\":
                cur.append(src[j + 1]); j += 2; continue
            q = None if c == q else q
        elif c in "\"'`":
            q = c; cur.append(c)
        elif c in "([{":
            depth += 1
            if depth > 1:
                cur.append(c)
        elif c in ")]}":
            depth -= 1
            if depth == 0:
                out.append("".join(cur)); return out
            cur.append(c)
        elif c == "," and depth == 1:
            out.append("".join(cur)); cur = []
        else:
            cur.append(c)
        j += 1
    return out


def js_functions(src: str) -> dict:
    heads = list(re.finditer(r"^(?:function (\w+)\s*\(|const (\w+)\s*=\s*\([^)]*\)\s*=>)", src, re.M))
    return {(m.group(1) or m.group(2)): src[m.start():(heads[i + 1].start() if i + 1 < len(heads) else len(src))] for i, m in enumerate(heads)}


FIELD = re.compile(r"\b([a-z]\w*)\.([a-z_]+)\b(?!\s*\()")


def shown_fields(body: str) -> set:
    got = set()
    texts = [a[2] for m in re.finditer(r"\bel\(", body) for a in [_args(body, m.end() - 1)] if len(a) >= 3]
    texts += [a[1] for m in re.finditer(r"\bnamed\(", body) for a in [_args(body, m.end() - 1)] if len(a) >= 2]
    texts += [m.group(1) for m in re.finditer(r"\.(?:textContent|innerText)\s*=\s*([^;\n]+)", body)]
    texts += [a[0] for m in re.finditer(r"\.(?:push|concat)\(", body) for a in [_args(body, m.end() - 1)] if a]   # words built up, then shown
    texts += [t for t in re.findall(r"`([^`]*)`", body) if not re.match(r"\s*(#|home:|create:|mv:)", t)]
    for t in texts:
        got |= {f for o, f in FIELD.findall(re.sub(r"(?<=[\w\)\]])\[[^\[\]]*\]", "", t)) if o not in PAGE_STATE}   # an index is a lookup, a list is words
    return got


def sent_fields(body: str) -> set:
    got = set()
    for m in re.finditer(r"`([^`]*)`", body):
        if re.match(r"\s*(#|home:|create:|mv:)", m.group(1)):
            got |= set(re.findall(r"\$\{\s*[A-Za-z_]+\.([A-Za-z_]+)\s*\}", m.group(1)))
    got |= {f for o, f in re.findall(r"[\"'](?:#[a-z]+ ?|home:[a-z:]*|create:[a-z]+ ?|mv:)[\"']\s*\+\s*(?!JSON\.)([A-Za-z_]+)\.([A-Za-z_]+)\b(?!\s*\()", body)
            if o not in PAGE_STATE}
    got |= {f for o, f in re.findall(r"\b(?:crSend|homeSend|runCommand)\(\s*([a-z]+)\.([a-z_]+)\b(?!\s*\()", body) if o not in PAGE_STATE}
    got |= {f for o, f in re.findall(r"\[([A-Za-z_]+)\.([A-Za-z_]+)\]", body) if o not in PAGE_STATE}
    got |= set(re.findall(r"\b[a-z]+\.([a-z_]+)\.replace\(\s*[\"'`]\{", body))
    for o1, f1, o2, f2 in re.findall(r"\b([a-z]+)\.([a-z_]+)\s*[!=]==?\s*([a-z]+)\.([a-z_]+)\b(?!\s*\()", body):
        got |= {f for o, f in ((o1, f1), (o2, f2)) if o not in PAGE_STATE}
    return got


FUNCS = js_functions(JS)
unmapped = sorted(f for f, b in FUNCS.items() if sent_fields(b) and f not in PAGES)
check("every function of the page that sends a field back is named here with the page whose data it draws", not unmapped, unmapped)
SENT, SHOWN = {}, {}
for f, scopes in PAGES.items():
    body = FUNCS.get(f, "")
    for scope in scopes.split():
        SENT.setdefault(scope, set()).update(sent_fields(body))
        SHOWN.setdefault(scope, set()).update(shown_fields(body))
owed, shown_handles, both = {}, {}, set()
for scope in SENT:
    keep = console.HANDLES_OF.get(scope, frozenset())
    if SENT[scope] - SHOWN[scope] - keep:
        owed[scope] = SENT[scope] - SHOWN[scope] - keep
    if {f for f in keep & SHOWN[scope] if (scope, f) not in SHOWN_AND_SENT}:
        shown_handles[scope] = {f for f in keep & SHOWN[scope] if (scope, f) not in SHOWN_AND_SENT}
    both |= {(scope, f) for f in SENT[scope] & SHOWN[scope]} | {(scope, f) for f in keep & SHOWN[scope]}
check("every field a page sends back or looks a thing up by, and does not show, is a handle of that page's data (console.HANDLES_OF)",
      not owed, owed)
check("...and no handle is a field the page shows as words, in el(), named(), a textContent or words built up and then shown, but those "
      "named in SHOWN_AND_SENT with why (a save's name; creation's look, authored)", not shown_handles, shown_handles)
kept_both = {(sc, f) for sc, f in both if f in console.HANDLES_OF.get(sc, ())}
check("...and every field a page both sends and shows is declared, no more and no fewer: kept (SHOWN_AND_SENT) or gated, the page sending "
      "back what it shows (SENT_AS_SHOWN)", set(SHOWN_AND_SENT) == kept_both and SENT_AS_SHOWN == both - kept_both,
      (sorted(set(SHOWN_AND_SENT) ^ kept_both), sorted(SENT_AS_SHOWN ^ (both - kept_both))))
check("...and the scan sees a field built into a shown sentence", "word" in shown_fields("before.push(p.word); el('div', 'x', before.join(' '))"))
literals = {lit for lit in re.findall(r"\.[a-z_]+\s*[!=]==?\s*\"([^\"]*)\"", JS) if hygiene.clean(lit) != lit}
check("a field the page matches against a word holds a word the gate leaves alone, so a value equal to it stays equal", not literals, literals)
check("...and the scan catches a page that shows a handle", "id" in shown_fields('el("div", "x", r.id)') and "id" in sent_fields("`#goto ${r.id}`"))


# ---- 9. the gate read twice: idempotent on every passage the tests and the goldens hold, and where it is not, never run twice
story, note = console._mend("narrate"), console._mend("note")
CASES = []
for f in ("tools/sim/hygiene_test.py", "tools/sim/escapes_837_test.py"):
    for nd in ast.walk(ast.parse((ROOT / f).read_text(encoding="utf-8"))):
        if isinstance(nd, ast.Constant) and isinstance(nd.value, str) and len(nd.value) > 2:
            CASES.append(nd.value)
        elif isinstance(nd, ast.BinOp):
            try:
                v = eval(compile(ast.Expression(nd), f, "eval"), {"BS": BS})
            except Exception:
                continue
            if isinstance(v, str):
                CASES.append(v)
for name in ("stub_short", "stub_party", "stub_fight"):
    for line in (ROOT / "data/replay/sessions" / name / "turns.jsonl").read_text(encoding="utf-8").splitlines():
        if line.strip():
            CASES += json.loads(line).get("shown_text") or []
STRESS = ['She said "[note to self: fix_this later?]" and left.', "A path C:" + BS * 2 + "games" + BS * 2 + "x and a " + BS * 2 + "n here.",
          "((Nested (Brackets.) here.))", "[[h1]] [scene 3] (miss)", "the_old_king's {placeholder} the player's", "Wait" + BS * 2 + " here.",
          "a [b [c d e f] g] h", '"x", "y": z', 'He said: "(Looks away.)" then left.', "kind: ambush, detail: two wolves",
          "( Bram looks away. ) The rain.", "skin." + BS + " The air", "two  spaces . and ,", "ghost.. It", "#her eyes,#and", "x {y} }z{"]
NOT_IDEMPOTENT = {("story", "((Nested (Brackets.) here.))")}     # a stage direction left whole once its inner one is taken out


def twice(cases) -> set:
    return {(mode, c) for c in cases for mode, m in (("story", story), ("note", note)) if m(m(c)) != m(c)}


check("the gate read twice is the gate read once, story and notes, on every passage the gate's tests and the three goldens hold",
      len(CASES) > 300 and not twice(CASES), sorted(twice(CASES))[:6])
check("...and on the built cases but the one known (a nested stage direction): a new one is caught here", twice(STRESS) == NOT_IDEMPOTENT,
      sorted(twice(STRESS)))
NEST = "((Nested (Brackets.) here.))"
held_page = Own()
n0 = len(rows())
with console.use(held_page):
    turnlog.begin(taps=True)
    with actor.bind(ws.actor):
        with ws.operation("test", "the nested one") as op3:
            console.narrate(NEST)
    turnlog.end()
row = (rows()[n0:] or [{}])[-1]
check("...so an operation's held line reaches the page and the record gated once, as it was said, and not again at its release",
      op3.state == "committed" and "((Nested here.))" in "".join(held_page.text) and [x["text"] for x in row.get("shown") or []] == ["((Nested here.))"],
      ("".join(held_page.text), row.get("shown")))

# ---- 10. creation's look page: its templates are the page's to fill, never mended
from engine import look
B2 = gui.Bridge()
B2.install()
try:
    console.creation({"who": look.page()})
finally:
    B2.uninstall()
got = next((e["data"] for _, e in B2.log if e.get("k") == "creation"), {})
check("creation's look: every template the page fills in (\"{v} hair\") reaches it whole", json.dumps(got).count("{v}") == json.dumps({"who": look.page()}).count("{v}") > 0,
      json.dumps(got).count("{v}"))

# ---- 11. what a person does, carried apart from what they say: the contract's gesture, and the silent line, reach the page
from engine import quirks, severity
B3 = gui.Bridge()
B3.install()


def page3(since_id: int) -> tuple[str, list[dict]]:
    B3.flush_text()
    evs = [e for i, e in B3.log if i > since_id and e.get("k") == "text"]
    return "".join(e["text"] for e in evs), evs


def mark3() -> int:
    B3.flush_text()
    return B3.log[-1][0] if B3.log else 0


try:
    m = mark3()
    line = quirks.shown("We go now.", "drops his sword", "Bram Voss", "he", named=True)
    said, done, _named = quirks.said_with(line)
    console.say(said, "Bram Voss", gesture=done, named=True)
    t, evs = page3(m)
    check("a gesture with words: the gesture in brackets, the speaker's name, then the words (f1051), in the terminal's words",
          words(t) == "(Bram drops his sword.) Bram Voss: We go now." and str(line) == "(Bram drops his sword.)\nWe go now.", (t, str(line)))
    check("...and in the window's: all of it speech, one card",
          {e["kind"] for e in evs if e["text"].strip()} == {"speech"} and any("(Bram drops his sword.)" in e["text"] for e in evs), [(e["kind"], e["text"]) for e in evs])
    m = mark3()
    said, done, _named = quirks.said_with(quirks.shown("", "goes very still", "Isel Quill", "she", named=True))
    console.say(said, "Isel Quill", gesture=done, named=True)
    t, _ = page3(m)
    check("a gesture alone: it is shown, with no name and nothing under it", words(t) == "Isel goes very still.", t)
    m = mark3()
    silent = severity.silent_line("Isel Quill", named=True)
    said, done, _named = quirks.said_with(silent)
    console.say(said, "Isel Quill", gesture=done, named=True)
    t, _ = page3(m)
    check("the silent line (severity.yaml silent_shown) is shown word for word, and no bare name", words(t) == "Isel says nothing."
          and str(silent) == "(Isel says nothing.)", (t, str(silent)))
    m = mark3()
    console.say("(He looks away.) Fine, then.", "Bram Voss", gesture="shrugs", named=True)
    t, _ = page3(m)
    check("a model's bracketed sentence inside the words is still taken out (f449), the gesture beside it kept",
          words(t) == "(Bram shrugs.) Bram Voss: Fine, then.", repr(t))
    m = mark3()
    console.say("Fine.", "Bram Voss", gesture="shrugs" + BS + " slowly [note to self: fix_this?]", named=True)
    t, _ = page3(m)
    check("a gesture's own words are mended as story prose is: no backslash, no note", words(t) == "(Bram shrugs slowly.) Bram Voss: Fine."
          and BS not in t and "[" not in t, repr(t))
    n0 = len(rows())
    m = mark3()
    turnlog.begin(taps=True)
    with actor.bind(ws.actor):
        with ws.operation("test", "a gesture held") as op4:
            console.say("Stay close.", "Bram Voss", gesture="grips his sword", named=True)
            held = [list(c) for c in op4.presentation()]
    turnlog.end()
    t, _ = page3(m)
    row = (rows()[n0:] or [{}])[-1]
    check("an operation's held speech keeps its gesture: held, released, on the page and in the record as the page was given it",
          op4.state == "committed" and words(t) == "(Bram grips his sword.) Bram Voss: Stay close."
          and [x["text"] for x in row.get("shown") or []] == ["Bram Voss: (Bram grips his sword.)\nStay close."]
          and held == [["say", ["(Bram grips his sword.)\nStay close.", "Bram Voss"], {}]], (t, row.get("shown"), held))
    crew = {"name": "Bram Voss", "id": "h848", "role": "fighter", "permanent": True}
    real_pref = actor.prefs().dialogue
    actor.prefs().dialogue = False
    m = mark3()
    try:
        ws.companion_show(crew, quirks.shown("Right behind you.", "nods once", "Bram Voss", "he", named=True))
    finally:
        actor.prefs().dialogue = real_pref
    t, _ = page3(m)
    check("a companion's line unframed (party_actions companion_show) carries its gesture the same way",
          words(t) == "(Bram nods once.) Bram Voss: Right behind you.", repr(t))
finally:
    B3.uninstall()
# (f848) Nothing here takes a character id: the speech and its gesture go to the channel in use, as every line does (held in section 7).

# ---- 12. what stood but was never shown, told at the next load: a presentation saved after f848 says its words passed the gate
from scenes.world import Interrupt
g4 = simlib.campaign("page_words_848b", cls="warrior", seed=849, location="parth")
ws4 = g4.scene
ws4.enter("parth")
ws4.crash_after_commit = "said848"
try:
    with actor.bind(ws4.actor):
        with ws4.operation("said848", "a speech, and the game dies before it is told"):
            console.say("Stay close.", "Bram Voss", gesture="grips his sword", named=True)
            said, done, _named = quirks.said_with(severity.silent_line("Isel Quill", named=True))
            console.say(said, "Isel Quill", gesture=done, named=True)
    died = False
except Interrupt:
    died = True
entry = next(iter(g4.store.unshown().values()), {})
check("a speech held and committed, the game dying before its telling: its entry is saved, marked as having passed the gate",
      died and entry.get("gated") is True and entry.get("calls") == [["say", ["(Bram grips his sword.)\nStay close.", "Bram Voss"], {}],
                                                                     ["say", ["(Isel says nothing.)", "Isel Quill"], {}]], entry)
ws4 = g4.reopen(opening=False)
mine4 = Own()
n0 = len(rows())
with console.use(mine4):
    turnlog.begin(taps=True)
    with actor.bind(ws4.actor):
        ws4.recover_unshown()
    turnlog.end()
told4 = "".join(mine4.text)
row = (rows()[n0:] or [{}])[-1]
rec4 = [x["text"] for x in row.get("shown") or []]
check("...the game opened again tells it with its gesture, and the record holds what the page was given",
      "Bram grips his sword." in told4 and "Stay close." in told4 and "Bram Voss: (Bram grips his sword.)\nStay close." in rec4, (told4, rec4))
check("...the silent line recovered shows 'Isel says nothing.', never a name or blank lines alone",
      "Isel says nothing." in told4 and "Isel Quill:" not in told4 and "Isel Quill: (Isel says nothing.)" in rec4, (told4, rec4))


def saved(entries: dict) -> None:
    with g4.store.exempt():
        g4.store._put("presentation", json.dumps(entries, ensure_ascii=False))


saved({"old848": {"lines": [], "steps": 1, "kind": "line", "actor": "", "calls": [["narrate", ["The gate" + BS + " creaks."], {}]]}})
mine4 = Own()
with console.use(mine4):
    ws4.recover_unshown()
told4 = "".join(mine4.text)
check("a presentation saved before f848 (no mark) is gated at load, as before: its backslash is mended", "The gate creaks." in told4
      and BS not in told4, told4)
saved({"new848": {"lines": [], "steps": 1, "kind": "line", "actor": "", "gated": True, "calls": [["narrate", ["((Nested here.))"], {}]]}})
mine4 = Own()
with console.use(mine4):
    ws4.recover_unshown()
told4 = "".join(mine4.text)
check("a marked one reaches the page as it was held, gated once (the nested passage is not gated again into '( )')",
      "((Nested here.))" in told4, told4)

# ---- 13. who a gesture is said of, one block per speaker, what a gesture may hold, the night's tally, and a second character's lines
from engine import mentor as _mentor
g5 = simlib.campaign("page_words_848c", cls="warrior", seed=850, location="parth")
ws5 = g5.scene
ws5.enter("parth")
mine5 = Own()
clerk_label, shepherd = "the guild clerk", "an old shepherd"
lines5 = [(_mentor.NAME, quirks.shown("Sign them in.", "taps the ledger", _mentor.NAME, "she", named=True)),
          (shepherd, quirks.shown("Mind the flock.", "leans on his crook", shepherd, "he", named=False)),
          (clerk_label, quirks.shown("Fee first.", "leans on the counter", clerk_label, "", named=False)),
          (clerk_label, quirks.shown("And a name.", "dips the pen", clerk_label, "", named=False)),
          (clerk_label, severity.silent_line(clerk_label, named=False))]
with console.use(mine5):
    with actor.bind(ws5.actor):
        ws5.show_exchange(lines5)
told5 = "".join(mine5.text)
check("a gesture is said of what its block's header calls the person: a given name's first word, a label whole (the clerk, a shepherd)",
      "Maren taps the ledger." in told5 and "An old shepherd leans on his crook." in told5 and "The guild clerk leans on the counter." in told5
      and "(the leans" not in told5 and " the leans" not in told5 and "an leans" not in told5.lower().replace("an old shepherd leans", ""), told5)
try:
    console.say("Fine.", "a stranger", gesture="nods")
    unstated = False
except TypeError:
    unstated = True
check("...and a caller cannot leave it unsaid: a gesture handed to say() without stating whether its header is a given name is refused",
      unstated)
real_pref = actor.prefs().dialogue
actor.prefs().dialogue = False
from npc.models import NPC                                                                  # noqa: E402
from engine import regard                                                                    # noqa: E402
keeper = NPC(id="pw848", name="Colmer Moorwell", people="human", role="innkeeper", gender="male", location="parth")
plain_pages = []
try:
    for named in (False, True):
        with ws5.operation("test", "whether the player has their name"):
            regard.own(keeper, ws5.acting).name_known = named
            g5.store.save_npc(keeper)
        ws5.present = [keeper]
        stub.plan, stub.reply_extra = [{"kind": "talk", "target": keeper.id, "speech": "Which way?"}], {"speech": "Walk with me.", "gesture": "taps the doorpost"}
        mp = Own()
        with console.use(mp):
            with actor.bind(ws5.actor):
                ws5.play("Which way?")
        plain_pages.append(words("".join(mp.text)))
finally:
    actor.prefs().dialogue, stub.plan, stub.reply_extra = real_pref, None, None
check("a reply shown with no frame carries their gesture, said of their label before the player has their name and of their name after",
      all(f'({who} taps the doorpost.) {who}: "Walk with me."' in page for who, page in zip((keeper.label("nobody"), keeper.name), plain_pages))
      and keeper.name not in plain_pages[0], plain_pages)
check("...and a speaker's lines that follow each other are one block: their name once, each gesture and its words in order, the silent line too",
      told5.count("the guild clerk:") == 1 and words(told5.split("the guild clerk:")[1]) ==
      "Fee first. (The guild clerk dips the pen.) And a name. (The guild clerk says nothing.)"
      and words(told5.split("the guild clerk:")[0]).endswith("(The guild clerk leans on the counter.)"), told5)
refused = {g: quirks.keep_gesture(g, {}) for g in ("nods (slowly)", "mutters 'fine'", "shrugs; Isel says: fine", "says \u2018no\u2019",
                                                   "hums [a tune]", "points at the boys' packs")}
check("a gesture holding a bracket, a quotation (single, double or typographic) or a colon is no gesture: refused as any bad gesture is",
      [g for g, kept in refused.items() if kept] == ["points at the boys' packs"] and quirks.keep_gesture("rubs Bram's shoulder", {}) == "rubs Bram's shoulder",
      refused)
from engine import names as _names
h0, n0_ = dict(hygiene.REPAIRS), dict(_names.REPAIRS)
with console.use(Own()):
    with actor.bind(ws5.actor):
        with ws5.operation("test", "a mend rolled back") as op6:
            console.note("You find the_old_well.")
            raise LLMError("the model failed")
check("a line held by an operation that rolls back counts nothing in the night's tally, as before f848 (it never reached the page)",
      op6.state == "rolled_back" and dict(hygiene.REPAIRS) == h0 and dict(_names.REPAIRS) == n0_, dict(hygiene.REPAIRS))
with console.use(Own()):
    with actor.bind(ws5.actor):
        with ws5.operation("test", "a mend held and shown") as op7:
            console.note("You find the_old_well.")
check("...and one that commits counts once, when its line is released", op7.state == "committed" and hygiene.REPAIRS["id"] == h0.get("id", 0) + 1,
      dict(hygiene.REPAIRS))

# rule 8 (docs/design/45 section 2): a second character's held lines, released and recovered, are theirs
other5 = simlib.stood_beside(ws5, "second")
theirs5 = Own()
second5 = actor.ActorContext(player=other5, out=theirs5, registers=actor.Registers())
n0 = len(rows())
first0 = "".join(mine5.text)
with actor.bind(second5):
    turnlog.begin(taps=True)
    with ws5.operation("test", "the second's line") as op8:
        console.say("Stay close.", "Bram Voss", gesture="grips his sword", named=True)
    turnlog.end()
row = (rows()[n0:] or [{}])[-1]
check("rule 8: a second character's held line is released to their page and recorded as theirs",
      op8.state == "committed" and op8.actor == "second" and row.get("actor") == "second" and "Bram grips his sword." in "".join(theirs5.text)
      and "".join(mine5.text) == first0, (op8.actor, row.get("actor"), "".join(theirs5.text)))
ws5.crash_after_commit = "second848"
try:
    with actor.bind(second5):
        with ws5.operation("second848", "the second's line, the game dying before it is told"):
            console.say("Hold.", "Bram Voss", gesture="raises a hand", named=True)
except Interrupt:
    pass
entry5 = next((e for e in g5.store.unshown().values() if e.get("kind") == "second848"), {})
check("...and one left untold is saved as theirs: the entry's actor is the second character's id, not the scene's",
      entry5.get("actor") == "second" and entry5.get("gated") is True, entry5)
del ws5.player_of
g5.close()
g4.close()

# ---- 14. speech wholly in brackets: the page reads such a paragraph as what someone does (f277), so no speech may hold one
import types
from llm import gateway as _gw


def _refuses(fn) -> bool:
    try:
        fn()
    except Exception:
        return True
    return False


from llm.contracts import GoddessLine, NPCSpeech, NPCVoice, PersonaDetails, BRACKETED, bracket_reason
from llm import contracts as _contracts


def asked(task, schema, *answers):
    """The gateway asked once, a stand-in model giving these answers in turn: (the answer taken, the requests sent)."""
    sent = []

    def chat(**k):
        sent.append(k["messages"])
        return types.SimpleNamespace(done_reason="stop", message=types.SimpleNamespace(content=answers[min(len(sent), len(answers)) - 1]))
    held = simlib.stand_in(chat=chat, embed=None, name="page_words_848")
    try:
        return _gw.generate(task, "You speak.", "Say it.", schema), sent
    except Exception as e:
        return e, sent
    finally:
        held()


PROBES = ["(laughs)", "(fine)", "Fine.\n(laughs)", "(sighs)"]
check("a speech holding a paragraph wholly in brackets is found, each of the review's probes, a doubled pair too", all(quirks.acts_in(t) for t in PROBES)
      and quirks.acts_in("((laughs))") and quirks.acts_in("( (laughs) )") and not quirks.acts_in("(a) and (b)")
      and not quirks.acts_in("Fine (and I mean it), then.") and not quirks.acts_in("Fine."))
c0 = _gw.CHECKED["bracketed"]
got, sent = asked("npc_speech", NPCSpeech, json.dumps({"speech": "(laughs)"}), json.dumps({"speech": "Fine, then."}))
check("...words said aloud by a contract with a gesture field are sent back naming it, and the second answer taken",
      getattr(got, "speech", "") == "Fine, then." and len(sent) == 2 and f"{BRACKETED}: what they do goes in gesture" in str(sent[1][-1]["content"]),
      (got, len(sent), sent[-1][-1]["content"][:200] if sent else ""))
got, sent = asked("goddess_line", GoddessLine, json.dumps({"speech": "Rise.\n(sighs)"}), json.dumps({"speech": "Rise."}))
check("...and by one with none (the goddess's line, its own contract's check), never asked for a gesture it cannot give",
      getattr(got, "speech", "") == "Rise." and len(sent) == 2 and BRACKETED in str(sent[1][-1]["content"]) and "gesture" not in str(sent[1][-1]["content"]),
      (got, len(sent)))
check("...each refusal counted where the gateway counts its other send-backs (CHECKED['bracketed'])", _gw.CHECKED["bracketed"] == c0 + 2,
      _gw.CHECKED["bracketed"] - c0)
_CSRC = __import__("inspect").getsource(_contracts)
SAYERS = sorted({n for n, c in vars(_contracts).items() if isinstance(c, type) and issubclass(c, _contracts.BaseModel)
                 and (hasattr(c, "spoken") or re.search(r"bracket_reason\(" + n + r"\)", _CSRC))})
wrong = []
for n in SAYERS:
    sch = getattr(_contracts, n).model_json_schema()
    fields = set(sch.get("properties") or {}) | {k for d in (sch.get("$defs") or {}).values() for k in (d.get("properties") or {})}
    if ("gesture" in bracket_reason(getattr(_contracts, n))) != ("gesture" in fields):
        wrong.append(n)
check("every contract whose words are said aloud is refused with a reason naming only the fields it has (" + ", ".join(SAYERS) + ")",
      {"GoddessLine", "PersonaDetails", "Exchange", "NPCVoice"} <= set(SAYERS) and not wrong, (wrong, SAYERS))
details = ["He hums when he works.", "He keeps a small knife by the bed.", "He hates the smell of tar.", "He once lost a brother at sea.",
           "He saves every copper he can."]
check("a hire's secret, said aloud when told (scenes/quirk_actions.py secrets), is refused wholly in brackets at its own contract",
      _refuses(lambda: PersonaDetails.model_validate({"details": details, "secrets": ["(he looks away)"]}, context={"secrets": 1}))
      and not _refuses(lambda: PersonaDetails.model_validate({"details": details, "secrets": ["I never went back for him."]}, context={"secrets": 1})))
got, sent = asked("npc_voice", NPCVoice, '"(laughs)"', '"Fine, then."')
check("...and a passage that quotes what is said: a quotation wholly in brackets is sent back", getattr(got, "passage", "") == '"Fine, then."'
      and len(sent) == 2 and BRACKETED in str(sent[1][-1]["content"]), (got, len(sent)))
mine6 = Own()
with console.use(mine6):
    for t in PROBES:
        console.say(t, "Bram Voss")
    console.say("((laughs))", "Bram Voss")
check("what say() does with each if an engine caller handed it one (none in data/ does): read as what someone does, as f277 always did, "
      "a doubled pair to its words", words("".join(mine6.text)) == "laughs fine Bram Voss: Fine. (laughs) sighs laughs", "".join(mine6.text))
mine6 = Own()
with console.use(mine6):
    console.say("We go now.", "Bram Voss", gesture="drops his sword", named=True)
    console.say("", "Isel Quill", gesture="goes very still", named=True)
    said, done, _named = quirks.said_with(severity.silent_line("Isel Quill", named=True))
    console.say(said, "Isel Quill", gesture=done, named=True)
check("a gesture with words shows the name once; a gesture alone shows no name and reads as the frame; the silent line byte for byte",
      "".join(mine6.text) == "\n    (Bram drops his sword.)\n  Bram Voss:\n    We go now.\n\n\nIsel goes very still.\n\nIsel says nothing.\n",
      "".join(mine6.text))


class Pane(console.Channel):
    def __init__(self):
        self.got = []

    def write(self, text, end="\n"):
        pass

    def combat_state(self, data):
        self.got.append(data)
        return True

    def creation(self, data):
        self.got.append(data)
        return True


pane6 = Pane()
with console.use(pane6):
    console.combat_state({"items": [{"name": "healing_draught", "qty": 1}]})
    console.creation({"who": {"peoples": [{"id": "wood_elf", "word": "the player of the_old_king"}]}})
check("a field both sent and shown is gated, the page sending back what it shows (SENT_AS_SHOWN: an item's name in the fight pane)",
      pane6.got[0]["items"][0]["name"] == "healing draught", pane6.got[:1])
check("...and creation's look words, authored, are kept as written (SHOWN_AND_SENT)", pane6.got[1]["who"]["peoples"][0]
      == {"id": "wood_elf", "word": "the player of the_old_king"}, pane6.got[1:])

print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
g.close()
sys.exit(1 if bad else 0)
