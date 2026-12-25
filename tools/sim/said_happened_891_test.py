"""(f891) Every row's say states what happened, never what is now (docs/design/77_engine_fault_fixes.md, fault 6, f891; the owner's
Q25, and Q30 to Q33 on 2026-12-07, "Approve as recommended"). A row's `say` is read after the step that wrote it: by the narrator once
every step of a line has run, by the purchase passage's check, by a person answering, by the reader as "committed facts" for three more
submissions, and by a person's memory of past dealings. "torch is in the player's pack now" was false once a later step burned it.
Held here:
- the fence: every `say` the game's code gives (a call with a say keyword, any callee; a dict literal with a "say" key; an assignment
  to ...["say"]) holds, in its own words, no "is", "are" or "now", but "it is settled" (a closed deal stays closed); a name made of
  literals in its own function is read as those; any other say is listed here with how its words are checked (a builder called
  with samples, a data key read, or a say made elsewhere and passed through, named), and one not listed fails; the says that are no
  row's are listed apart; no listed row is dead; the scan is held on an example of each way a say is written;
- the table's words (Q30), each as the code writes it; gained_say is the one template of a gain, also where a find is renamed;
- data_check: features.yaml has a said naming {name} for every becomes and for closing; improv.yaml a said for every mark and told line
  with text, holding that line's placeholders and adding none but {place};
- the player's lines that share words with a changed say read as before, byte for byte: what features.change returns (a player line
  and the act's brief), features.open_now's refusal line, and improv's marks and told lines (the place's mark, the act's brief);
- through the real handlers: "buy a rope and drop it", and "buy a healing draught and drink it" when hurt: no row's say of the line,
  none told to the narrator and none in the next submission's reader history claims the thing is in the pack now; the reader's history
  after a part move, a contract taken and a gift reads in the past, the part move naming its place; the road find records the thing
  left lying; a second character's rows carry their id and go to their history, not the first's (checklist 8).
Run: python tools/sim/said_happened_891_test.py"""
import ast
import re
import sys
from pathlib import Path
from types import SimpleNamespace
sys.path.insert(0, ".")
sys.path.insert(0, "tools/sim")
import yaml
import simlib

CALLS = []                                                 # (title, request) of every model request, as the game hands it over


class Watched(simlib.Stub):
    def chat(self, **k):
        CALLS.append((k["format"].get("title", "?"), k["messages"][-1]["content"]))
        return super().chat(**k)


stub = Watched("warrior", 891)
simlib.install(stub)
SHOWN = simlib.quiet_console()
import config
config.AUDIT_ENABLED = False                               # the reading is the plan the stub hands over
from engine import clock, data_check, features, inventory as inv, ledger, operation, outcome_prose, physical_placement, pools, quests, world_improv
from game_files import game_files
from npc.models import NPC
from scenes.inventory_actions import left_lying_fact
from ui import console as uc

for _name in ("show_inventory", "status_block"):
    uc.put(_name, lambda *a, **k: None)

bad = []
def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok: bad.append(n)


def tried(f, *a, **k):
    """f(*a, **k), or the fault as text: what is not built yet fails its check, never the run."""
    try:
        return f(*a, **k)
    except Exception as e:                                 # noqa: BLE001
        return f"{type(e).__name__}: {e}"


# the class's words of a present claim: the state verbs and the clock word, and the words that say where a thing lies or who
# holds it as it is ("here", "still", "lies", "carries", "holds", "remains", "stays", and the contractions of is and are)
PRESENT = re.compile(r"\b(?:is|are|now|here|still|it's|they're|there's|lies|carries|holds|remains|stays)\b", re.I)
SETTLED = re.compile(r"\bit is settled\b", re.I)


def present(text) -> list:
    """The words of a present claim in text: is, are, now; "it is settled" aside (case aside)."""
    return PRESENT.findall(SETTLED.sub(" ", str(text)))


# ---------------------------------------------------------------- the fence
def says_in(tree):
    """Every say a module gives: (where, its function node, callee, row kind, the say's node). A call with a say keyword (any callee),
    a dict literal with a "say" key, an assignment to ...["say"]."""
    out = []

    def visit(node, where, fn):
        for child in ast.iter_child_nodes(node):
            w, f = where, fn
            if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                w = f"{where}.{child.name}" if where else child.name
                f = child if not isinstance(child, ast.ClassDef) else fn
            if isinstance(child, ast.Call):
                kind = (child.args[0].value if child.args and isinstance(child.args[0], ast.Constant)
                        and isinstance(child.args[0].value, str) else "")
                for k in child.keywords:
                    if k.arg == "say":
                        out.append((where or "<module>", fn, ast.unparse(child.func), kind, k.value))
            elif isinstance(child, ast.Dict):
                for key, val in zip(child.keys, child.values):
                    if isinstance(key, ast.Constant) and key.value == "say":
                        out.append((where or "<module>", fn, "{}", "", val))
            elif isinstance(child, (ast.Assign, ast.AugAssign)):
                for t in (child.targets if isinstance(child, ast.Assign) else [child.target]):
                    if isinstance(t, ast.Subscript) and isinstance(t.slice, ast.Constant) and t.slice.value == "say":
                        out.append((where or "<module>", fn, ast.unparse(t), "", child.value))
            visit(child, w, f)
    visit(tree, "", None)
    return out


def parts(node):
    """(words, whole): a say's own literal words (an f-string's placeholders as {}, text brought in), and whether it is wholly
    literal: a string, an f-string, and those joined by + or chosen by a conditional. Anything else adds no words and is not whole."""
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return [node.value], True
    if isinstance(node, ast.JoinedStr):
        return ["".join(v.value if isinstance(v, ast.Constant) else "{}" for v in node.values)], True
    if isinstance(node, (ast.BinOp, ast.IfExp)) and (isinstance(node, ast.IfExp) or isinstance(node.op, ast.Add)):
        (a, wa), (b, wb) = (parts(node.body), parts(node.orelse)) if isinstance(node, ast.IfExp) else (parts(node.left), parts(node.right))
        return a + b, wa and wb
    return [], False


def own(fn):
    stack = list(ast.iter_child_nodes(fn))
    while stack:
        n = stack.pop()
        yield n
        if not isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)):
            stack.extend(ast.iter_child_nodes(n))


def made_of(fn, name):
    """(words, whole) of every value a name is given in its own function (an assignment, an augmented one)."""
    words, whole, seen = [], True, False
    for n in own(fn) if fn is not None else ():
        target = n.targets if isinstance(n, ast.Assign) else [n.target] if isinstance(n, ast.AugAssign) else []
        if any(isinstance(t, ast.Name) and t.id == name for t in target):
            w, ok = parts(n.value)
            words, whole, seen = words + w, whole and ok, True
    return words, whole and seen


def scan(sources: dict) -> dict:
    """{key: [(line, words, whole)]} over {path: source}; key = (path, where, callee, kind, the say's source)."""
    found = {}
    for path, src in sources.items():
        for where, fn, callee, kind, node in says_in(ast.parse(src)):
            words, whole = parts(node)
            if isinstance(node, ast.Name):
                more, whole = made_of(fn, node.id)
                words = words + more
            found.setdefault((path, where, callee, kind, ast.unparse(node)), []).append((node.lineno, words, whole))
    return found


# the scan held on an example of each way a say is written, and of what is not one
EXAMPLE = '''
def f(ledger, purse, x, fields):
    ledger.add("gained", say=f"{x} is in the pack now.")
    purse.move(x, 1, "gift", say="The player has paid; it is settled.")
    other(say="The player went " + ("in." if x else "out."))
    row = {"say": "it is here"}
    fields["say"] = x
    fields["say"] += " now"
    fact = f"The player handed {x} over."
    fact += " They paid."
    ledger.add("given", say=fact)
    ledger.add("left", say=x.upper())
    ledger.add("left", says="it is")
'''
ex = scan({"ex.py": EXAMPLE})
ex_words = {k[4]: (sum((w for _, w, _ in v), []), all(o for _, _, o in v)) for k, v in ex.items()}
check("the scan finds a call's say keyword (any callee), a dict's say key, and an assignment to ...['say'] (plain and +=)",
      len(ex) == 8 and {k[2] for k in ex} == {"ledger.add", "purse.move", "other", "{}", "fields['say']"}, sorted(ex))
check("...a present word in a literal or an f-string is seen; 'it is settled' is not one; a conditional's two branches are read",
      present(ex_words["f'{x} is in the pack now.'"][0]) and not present(ex_words["'The player has paid; it is settled.'"][0])
      and ex_words["'The player went ' + ('in.' if x else 'out.')"] == (["The player went ", "in.", "out."], True), ex_words)
check("...a name made in its own function is read as what it was made of; a call is not literal",
      sorted(ex_words.get("fact", ([], 0))[0]) == [" They paid.", "The player handed {} over."] and ex_words.get("fact", ([], 0))[1] is True
      and ex_words.get("x.upper()") == ([], False), ex_words)

GAME = {p.as_posix(): (Path(p)).read_text(encoding="utf-8") for p in game_files()}
FOUND = scan(GAME)

# the says that are no row's: what each is
EXEMPT = {
    ("main.py", "main", "selfcheck.run", "", "console.out"): "the self-check's printer, a callback",
    ("main.py", "play", "launch.Screen", "", "console.now('out')"): "the load screen's printer, a callback",
    ("main.py", "play", "runtime.start_for_game", "", "console.now('out')"): "the load's printer, a callback",
    ("scenes/combat_scene.py", "CombatScene.refusal", "self.aim", "", "False"): "aim's flag: whether to speak",
    ("engine/turnlog.py", "<module>", "{}", "", "'speech'"): "SHOWN_KINDS: the console channel 'say', shown as speech",
}

# every say that is not wholly a literal or an f-string, and how its words are checked
LISTED = {
    ("engine/features.py", "change", "ledger.add", "changed", "change_said(e, becomes, lasting) + moved"):
        ("builder", "change"),
    ("scenes/part_actions.py", "PartActions.walk_to_part", "ledger.add", "closed", "features.open_now(e, self.minutes, said=True)[1]"):
        ("builder", "open_now"),
    ("scenes/inventory_actions.py", "InventoryActions.to_pack", "ledger.add", "gained", "inv.gained_say(inv.label(kept))"):
        ("builder", "gained"),
    ("scenes/inventory_actions.py", "InventoryActions.to_pack", "ledger.add", "left", "left_lying_fact(leftover, where)"):
        ("builder", "left"),
    ("scenes/combat_scene.py", "CombatScene.name_finds", "r['say']", "", "fact"):
        ("builder", "renamed"),
    ("scenes/shop_actions.py", "ShopActions.propose_sale", "ledger.add", "not_done", "fact"):
        ("data", [("data/rules/deal.yaml", "proposal_fact")]),
    ("scenes/shop_actions.py", "ShopActions.lapse_deal", "ledger.add", "not_done", "DEAL['lapse_fact'].format(Buyer=cap_first(label), buyer=label, goods=goods)"):
        ("data", [("data/rules/deal.yaml", "lapse_fact")]),
    ("engine/world_improv.py", "answer_effect", "ledger.add", "changed", "' '.join(said)"):
        ("builder", "improv"),
    ("engine/markers.py", "place_marker", "ledger.add", "left", "say"):
        ("data", [("data/rules/objects.yaml", "marker_text", "placed")]),
    ("engine/physical_placement.py", "execute", "ledger.add", "carried", "line"):
        ("data", [("data/rules/physical_placement.yaml", "words", "taken")]),
    ("engine/physical_placement.py", "execute", "ledger.add", "left", "line"):
        ("data", [("data/rules/objects.yaml", "marker_text", "placed")]),
    ("scenes/field_actions.py", "FieldActionsBase.cross_chalk_door", "ledger.add", "moved", "said"):
        ("data", [("data/rules/features.yaml", "chalk_door", "through")]),
    ("scenes/mentor_actions.py", "MentorActions.mentor_comes_over", "self.bring_over", "", "M['meeting']['arrived']"):
        ("data", [("data/world/mentor.yaml", "meeting", "arrived")]),
    ("engine/purse.py", "move", "row['say']", "", "say"):
        ("data", [("data/rules/purse.yaml", "say", "in"), ("data/rules/purse.yaml", "say", "out")]),
    ("engine/operation.py", "end", "row['say']", "", "previous"):
        ("passed", "a row's own earlier words, put back when the operation rolls back"),
    ("scenes/world.py", "WorldScene.carry_plan", "{}", "", "row['say']"):
        ("passed", "a row's own words, carried to the next line's passages"),
    ("scenes/world.py", "WorldScene.bring_over", "ledger.add", "arrived", "say.format(label=cap_first(label))"):
        ("passed", "bring_over's say, each caller's: checked at the call (mentor_actions, mentor.yaml meeting.arrived)"),
    ("scenes/compound_turn.py", "understand", "ledger.add", "not_done", "'NOT DONE this turn: ' + '; '.join(ws.dropped_steps)"):
        ("passed", "the player's own steps not done this turn (kept: what was not done stays not done this turn)"),
    ("scenes/world.py", "WorldScene.understand", "ledger.add", "not_done",
     "'NOT DONE this turn, never show them done: ' + '; '.join(self.dropped_steps)"):
        ("passed", "the player's own steps not done this turn (kept)"),
    ("scenes/compound_turn.py", "withhold", "ledger.add", "not_done", "fact"):
        ("passed", "the caller's reason and the player's own clause, not done this turn (kept)"),
    ("scenes/physical_request.py", "execute", "ledger.add", "changed", "appearance"):
        ("passed", "the object's new look, the request's own words through objects.configure (kept: its description, told at once)"),
}


wordy, unlisted = [], []
for key, sites in FOUND.items():
    if key in EXEMPT:
        continue
    for line, words, whole in sites:
        if any(present(w) for w in words):
            wordy.append((f"{key[0]}:{line}", [w for w in words if present(w)]))
        if not whole and key not in LISTED:
            unlisted.append((f"{key[0]}:{line}", key[2], key[4]))
check("the fence: no say's own words hold 'is', 'are' or 'now' (but 'it is settled')", not wordy, wordy)
check("...and every say that is not a literal or an f-string is listed with how its words are checked", not unlisted, unlisted)
dead = [k for k in [*LISTED, *EXEMPT] if k not in FOUND]
check("...no row of the lists is dead: each names a say the game gives (its file, function, callee, row kind and words)", not dead, dead)
literal = [k for k in LISTED if k in FOUND and all(whole for _, _, whole in FOUND[k])]
check("...a listed say is not a literal (a literal is read by the fence itself)", not literal, literal)
check("...there are says to read (the scan reaches the game)", len(FOUND) > 60, len(FOUND))


def data_key(path, *keys):
    v = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    for k in keys:
        v = (v or {}).get(k) if isinstance(v, dict) else None
    return v


# ---- each listed say's words, read as its entry says
SAMPLE_PART = SimpleNamespace(name="the east door", data={})


def b_gained():
    return [inv.gained_say("rope"), inv.gained_say("healing draught x2")]


def b_left():
    return [left_lying_fact(inv.make_good("healing_draught", 2), "Greywood")]


def b_renamed():
    return b_gained() + b_left()


def b_change():
    return ([features.change_said(SAMPLE_PART, k, lasting) for k in [*features.F["becomes"], "closed"] for lasting in (False, True)]
            + [data_key("data/rules/physical_placement.yaml", "words", r.words) for r in physical_placement.MOTION_RULES])


def shut_parts(minute):
    """A part shut each way open_now knows: by each state that shuts it (for a while, and until undone), by the tide, and closed."""
    out = []
    for k, spec in features.F["becomes"].items():
        if spec.get("shuts"):
            out += [SimpleNamespace(name="the east door", data={"now": {k: minute + 60}}),
                    SimpleNamespace(name="the east door", data={"now": {k: 0}})]
    out.append(SimpleNamespace(name="the second beach", data={"open": "low_tide"}))
    out.append(SimpleNamespace(name="the cellar door", data={"operable": {"position": "closed", "motion": "swing"}}))
    return out


HIGH = 360                                                 # the tide is in at dawn on the first day (features_test)


def b_open_now():
    return [features.open_now(e, HIGH, said=True)[1] for e in shut_parts(HIGH)]


def b_improv():
    lines = []
    for effect, e in world_improv.W["effects"].items():
        for degree in ("success", "partial"):
            lines += world_improv.said_lines(effect, "the cart", degree, [], "Greywood")
    return lines + world_improv.said_lines("climb", "the pine", "success",
                                           ["danger -10", "news", "vantage Parth (to the north, an hour's walk)", "closed"], "Greywood")


BUILDERS = {"gained": b_gained, "left": b_left, "renamed": b_renamed, "change": b_change, "open_now": b_open_now, "improv": b_improv}
for key, (how, what) in LISTED.items():
    name = f"{key[0]} {key[2]} say={key[4]}"
    if how == "builder":
        said = tried(BUILDERS[what])
        check(f"{name}: its builder ({what}) with sample inputs writes words with no present claim",
              isinstance(said, list) and said and all(isinstance(s, str) and s and not present(s) for s in said),
              said if not isinstance(said, list) else [s for s in said if not isinstance(s, str) or present(s)])
    elif how == "data":
        values = [data_key(*k) for k in what]
        check(f"{name}: its data ({', '.join('.'.join(k[1:]) for k in what)}) holds words with no present claim",
              all(isinstance(v, str) and v and not present(v) for v in values), values)
    elif how == "passed":
        words = sum((w for _, w, _ in FOUND.get(key, [])), [])
        check(f"{name}: a say made elsewhere, passed through ({what}); its own words hold no present claim",
              bool(what) and not any(present(w) for w in words), words)
said_data = ([(f"features.yaml becomes.{k}.said", v.get("said")) for k, v in features.F["becomes"].items()]
             + [("features.yaml closing.said", (features.F.get("closing") or {}).get("said"))]
             + [(f"improv.yaml effects.{k}.said", e.get("said")) for k, e in world_improv.W["effects"].items() if e.get("mark")]
             + [(f"improv.yaml said.{k}", (world_improv.W.get("said") or {}).get(k)) for k in world_improv.W["told"]])
check("every said in features.yaml and improv.yaml is there and holds no present claim",
      all(isinstance(v, str) and v and not present(v) for _, v in said_data), [(k, v) for k, v in said_data if not isinstance(v, str) or present(v)])

# ---------------------------------------------------------------- the table's words (Q30), as the code writes them
TABLE = {
    "scenes/inventory_actions.py": ["The player took {} in hand.",
                                    "The player set {} down at {}.", "The player has handed {} {}", ", and they use it at once.",
                                    ", to keep.", "The player has handed {} {}, to keep."],
    "scenes/custody_return.py": ["{} gave the player {} back, into their pack."],
    "scenes/road_actions.py": ["{} was found lying on {}.", "In the outlaws' camp the player found stolen coin and {}", ", and took both.",
                               "; the player took the coin; their pack was full."],
    "scenes/guild_actions.py": ["The player has taken the contract '{}' at the board; the clerk records it.",
                                "The player has taken on {}'s request, '{}'."],
    "scenes/law_actions.py": ["; that much was settled; the rest went unpaid and came off their name in {}."],
    "scenes/part_actions.py": ["The player went to {}, within {}.", "The player was caught by {} and hurt ({} health).",
                               "The player found no way further in than {}."],
    "engine/features.py": ["{} became a real part of {}: {}"],
    "engine/matters.py": ["Something of {} happened at {}, in front of the player.", "{} came looking for the player at {}."],
    "engine/court.py": ["A messenger from {} found the player: {} asked to see them there that day."],
    "engine/ruling.py": ["{} was at hand at {}: {}", "{} was there at {}: {}"],
    "scenes/party_actions.py": ["{} tended the player's wounds."],
}
for path, want in TABLE.items():
    words = {w for k, sites in FOUND.items() if k[0] == path for _, ws_, _ in sites for w in ws_}
    check(f"the table's words in {path}", not [w for w in want if w not in words], [w for w in want if w not in words])
check("gained_say: the one template of a gain, past", tried(lambda: inv.gained_say("rope")) == "rope went into the player's pack.",
      tried(lambda: inv.gained_say("rope")))
check("left_lying_fact: the one template of a thing left lying, past, the place named", tried(b_left)
      == ["healing draught x2 was LEFT LYING at Greywood: there was no room in the player's pack."], tried(b_left))
gainers = [p for p, src in GAME.items() if "gained_say(" in src and p != "engine/inventory.py"]
check("...used by the pack's to_pack and by the rename of a find after a fight, and no other gain is written in other words",
      set(gainers) == {"scenes/inventory_actions.py", "scenes/combat_scene.py"}
      and not any("is in the player's pack" in w for sites in FOUND.values() for _, ws_, _ in sites for w in ws_), gainers)
SAID_BECOMES = {"lit": "{name} was lit", "dark": "{name} went dark", "blocked": "{name} was blocked", "barred": "{name} was barred",
                "opened": "{name} was opened", "cleared": "{name} was cleared", "flooded": "{name} was flooded",
                "collapsed": "{name} collapsed", "fouled": "{name} was fouled", "marked": "{name} was marked"}
check("features.yaml: a said for every becomes, the table's words, and closing's",
      {k: v.get("said") for k, v in features.F["becomes"].items()} == SAID_BECOMES
      and (features.F.get("closing") or {}).get("said") == "{name} was closed",
      ({k: v.get("said") for k, v in features.F["becomes"].items()}, features.F.get("closing")))
check("features.change_said: the past form, capitalised, ', to last a while' where the present says ', for a while'",
      [tried(lambda: features.change_said(SAMPLE_PART, k, l)) for k, l in (("blocked", True), ("dark", False), ("closed", False))]
      == ["The east door was blocked, to last a while.", "The east door went dark.", "The east door was closed."],
      [tried(lambda: features.change_said(SAMPLE_PART, k, l)) for k, l in (("blocked", True), ("dark", False), ("closed", False))])
want_shut = []
for k, spec in features.F["becomes"].items():
    if spec.get("shuts"):
        way = spec["said"].format(name="the way to the east door")      # the state's own past words ("collapsed", not "was collapsed")
        want_shut += [way[:1].upper() + way[1:] + "."] * 2
want_shut += ["The tide was in over the way to the second beach.", "The way to the cellar door was closed."]
check("features.open_now's say: the way as it was, no forecast (a span from a moment the reader cannot see)",
      tried(b_open_now) == want_shut and "The way to the east door collapsed." in want_shut, tried(b_open_now))
# the mark's own label shape: {what} can be an object or the player's words ("rig a snare across the deer path")
IMPROV_SAID = {"block": "the player blocked the way: {what}", "force": "broken by the player: {what}", "rig": "rigged by the player: {what}",
               "move": "moved by the player: {what}", "hide": "hidden by the player at {place}: {what}"}
IMPROV_TOLD = {"closed": "the player barred the way through, to last a while", "danger": "the player made {place} a little safer, to last a while",
               "news": "word of it was bound to go round", "vantage": "from up there the player made out {names}"}
check("improv.yaml: a said beside each mark with text, the table's words, and none beside an empty mark",
      {k: e.get("said") for k, e in world_improv.W["effects"].items() if e.get("said") or e.get("mark")} == IMPROV_SAID,
      {k: e.get("said") for k, e in world_improv.W["effects"].items()})
check("...and beside each told line", world_improv.W.get("said") == IMPROV_TOLD, world_improv.W.get("said"))
check("world_improv.said_lines: a mark's said, 'roughly, ' before it on a partial as before the mark, and each told line's",
      tried(lambda: world_improv.said_lines("rig", "a snare", "partial", ["danger -10"], "Greywood"))
      == ["roughly, rigged by the player: a snare", "the player made Greywood a little safer, to last a while"]
      and tried(lambda: world_improv.said_lines("hide", "the key", "success", ["news"], "the Trading Square"))
      == ["hidden by the player at the Trading Square: the key", "word of it was bound to go round"]
      and tried(lambda: world_improv.said_lines("climb", "the pine", "success", [], "Greywood")) == [],
      tried(lambda: world_improv.said_lines("rig", "a snare", "partial", ["danger -10"], "Greywood")))

# ---------------------------------------------------------------- data_check
import copy
from world.loader import authored
world = authored()                                         # the written world, as the startup check reads it


def fprobs(change):
    keep = copy.deepcopy(features.F)
    try:
        change(features.F)
        return [p for p in features.problems(world) if "said" in p]
    finally:
        features.F.clear(); features.F.update(keep)


def iprobs(change):
    keep = copy.deepcopy(world_improv.W)
    try:
        change(world_improv.W)
        return [p for p in world_improv.problems() if "said" in p]
    finally:
        world_improv.W.clear(); world_improv.W.update(keep)


check("data_check: the shipped features.yaml and improv.yaml pass", not fprobs(lambda F: None) and not iprobs(lambda W: None),
      (fprobs(lambda F: None), iprobs(lambda W: None)))
check("...a becomes with no said is found", fprobs(lambda F: F["becomes"]["lit"].pop("said", None)), fprobs(lambda F: F["becomes"]["lit"].pop("said", None)))
check("...a said that names no {name} is found", fprobs(lambda F: F["becomes"]["lit"].update(said="it was lit")))
check("...closing with no said is found", fprobs(lambda F: F.pop("closing", None)))
check("...a mark with text and no said is found", iprobs(lambda W: W["effects"]["force"].pop("said", None)))
check("...a told line with no said is found", iprobs(lambda W: (W.get("said") or {}).pop("news", None)))
check("...a said without its line's placeholder is found", iprobs(lambda W: W["effects"]["force"].update(said="the player broke it")))
check("...a said with a placeholder its line cannot fill but {place} is found", iprobs(lambda W: W["effects"]["force"].update(said="the player broke {who}")))
check("...an empty mark needs no said", not iprobs(lambda W: W["effects"]["climb"].pop("said", None)))
check("data_check as a whole finds nothing in them", not [p for p in data_check.check() if "said" in p and ("features.yaml" in p or "improv.yaml" in p)])

# ---------------------------------------------------------------- the player's lines that share words with a changed say, as before
part_lines = [features.open_now(e, HIGH)[1] for e in shut_parts(HIGH)]
want_lines = []
for k, spec in features.F["becomes"].items():
    if spec.get("shuts"):
        want_lines += [f"The way to the east door is {spec['shows']}; it should be passable again in about {clock.describe_duration(60)}.",
                       f"The way to the east door is {spec['shows']}."]
want_lines += [f"The tide is in over the way to the second beach; the water should be out again in about "
               f"{clock.describe_duration(max(15, round(features.tide(HIGH)[1] / 15) * 15))}.", "The way to the cellar door is closed."]
check("features.open_now's refusal line, the player's, byte for byte as before", part_lines == want_lines, part_lines)

# ---------------------------------------------------------------- through the real handlers
g = simlib.campaign("said_happened_891", seed=8, location="parth", minutes=4 * 60)      # noon: the shops are open
ws, store = g.scene, g.store
ws.enter("parth")
ws.wildlife = None
ws.maybe_encounter = lambda *a, **k: False
ME = ws.acting
chandler = NPC(id="chand891", name="Hobb Tallow", people="human", role="chandler", location="parth", traits=[], trust=50)
herb = NPC(id="herb891", name="Tam Reed", people="human", role="herbalist", location="parth", traits=[], trust=50)
clerk = NPC(id="clerk891", name="Edda Marsh", people="human", role="guild_clerk", location="guild_house", traits=[], trust=50)
for n in (chandler, herb, clerk):
    store.save_npc(n)
PEOPLE = {"parth": [chandler, herb], "guild_house": [clerk]}


def play(text, plan):
    """One line through the game's one input path, the people of the place there: the narrator's requests it made, the rows it wrote."""
    here = PEOPLE.get(ws.player_of(ws.acting).location)
    if here:
        ws.present, ws.residents = list(here), list(here)
    store.save_player(ws.player)
    stub.plan = [dict(p) for p in plan]
    c0 = len(CALLS)
    ws.play(text)
    stub.plan = None
    told = [u for t, u in CALLS[c0:] if t in ("Narration", "TradePassage", "NarrationWithGesture")]
    return told, list(ledger.last())


def history(who=None):
    """The reader's history as the next submission's reader is handed it: each outcome's detail."""
    return [o.get("detail", "") for turn in store.recent_inputs(who or ws.acting, None) for o in turn["outcomes"]]


def reader_request():
    """The next submission's reader request: a look, its history read from the request the game makes."""
    c0 = len(CALLS)
    play("I look around.", [{"kind": "look"}])
    return " ".join(u for t, u in CALLS[c0:] if t in ("ActionPlan", "EncounterPlan", "ObservedActionPlan"))


c = ws.player.character
c.coins = 100000
# ---- buy a rope and drop it
told, rows = play("I buy a rope and drop it.",
                  [{"kind": "buy", "ware": "coil of rope", "target": chandler.id}, {"kind": "drop", "item": "rope"}])
rope_rows = [r for r in rows if r.get("say") and "rope" in r["say"]]
check("(the rope is bought and dropped: it is no longer in the pack)", rope_rows and not any(i.good == "rope" for i in c.inventory),
      ([r.get("say") for r in rows], [i.name for i in c.inventory]))
check("buy a rope and drop it: no row's say of the line claims the present (the rope in the pack now)",
      rows and not [r["say"] for r in rows if r.get("say") and present(r["say"])], [r.get("say") for r in rows])
check("...the gain is told to the narrator in the past", any("rope went into the player's pack" in u for u in told)
      and not any("pack now" in u for u in told), [u[-600:] for u in told])
check("...its row carries the character's id", any(r["kind"] == "gained" and r.get("of") == ME for r in rows), rows)
req = reader_request()
check("...and the next submission's reader, handed the history as committed facts, reads it in the past",
      "rope went into the player's pack" in req and "pack now" not in req, req[-800:])

# ---- buy a healing draught and drink it, hurt
c.health = pools.maximum(c, "health") * 0.4
told, rows = play("I buy a healing draught and drink it.",
                  [{"kind": "buy", "ware": "healing draught", "target": herb.id}, {"kind": "use", "item": "healing draught"}])
check("(the draught is bought and drunk: none in the pack, health up)", not any(i.good == "healing_draught" for i in c.inventory)
      and pools.current(c, "health") > pools.maximum(c, "health") * 0.4, ([r.get("say") for r in rows], [i.name for i in c.inventory]))
check("buy a healing draught and drink it, hurt: no row's say claims the present", rows and not [r["say"] for r in rows if r.get("say") and present(r["say"])],
      [r.get("say") for r in rows])
check("...the narrator is told the gain in the past, and nowhere that the draught is in the pack now",
      any("healing draught went into the player's pack" in u for u in told) and not any("pack now" in u for u in told), [u[-600:] for u in told])
details = history()
check("...the reader's history reads the gain in the past, and no detail of it claims the present",
      any("healing draught went into the player's pack" in d for d in details) and not [d for d in details if present(d)], details)

# ---- a part move: the place named, in the past
ws.enter("tidepool_caves")
store.meta.minutes = 720                                  # low water: the beaches are open
parts = {e.name: e for e in features.here(store, "tidepool_caves")}
chamber = parts["the dry chamber"]
told, rows = play("I go to the dry chamber.", [{"kind": "explore", "destination": chamber.ref}])
moved = [r for r in rows if r["kind"] == "moved"]
place = ws.world.places["tidepool_caves"].name
check("(the player walks to the dry chamber)", moved and ws.player.spot == chamber.ref, (rows, ws.player.spot))
details = history()
check("a part move: the reader's history reads it in the past and names the place",
      any(d == f"The player went to the dry chamber, within {place}." for d in details) and not [d for d in details if present(d)], details)

# ---- a part shut: the row's say without the forecast, the player's line as before
beach = parts["the second beach"]
store.meta.minutes = HIGH + 745                            # high water again
NOTES_AT = len(SHOWN)
told, rows = play("I go to the second beach.", [{"kind": "explore", "destination": beach.ref}])
closed = [r for r in rows if r["kind"] == "closed"]
check("a way shut by the tide: the row says how it was, in the past, with no hour and no span",
      closed and closed[0].get("say") == "The tide was in over the way to the second beach." and closed[0].get("of") == ME, closed)
check("...and the player still reads when the water should be out", any("tide is in" in t and "about" in t for k, t in SHOWN[NOTES_AT:] if k == "note"),
      SHOWN[NOTES_AT:])

# ---- a contract taken at the board
ws.enter("guild_house")
store.meta.minutes = 4 * 60 + 1440
ws.player.guild_rank = "F"
q = quests._quest("hunt", "F", "Hunt 3 wolves in the Greywood", ws.minutes, place="greywood", creature="wolf", count=3)
gs = store.load_place("guild_house")
gs.board, gs.board_day = [q], clock.day(ws.minutes)
store.save_place(gs)
told, rows = play("I take the contract Hunt 3 wolves in the Greywood.", [{"kind": "accept_quest", "item": "1"}])
took = [r for r in rows if r["kind"] == "took"]
check("(the contract is taken)", took and any(x["title"] == q["title"] for x in ws.player.quests), (rows, ws.player.quests))
details = history()
check("a contract taken: the reader's history reads it in the past, with no 'It is theirs now'",
      any(q["title"] in d for d in details) and not [d for d in details if present(d)], details)
check("...its row carries the character's id", took and took[0].get("of") == ME, took)

# ---- a gift to a companion
hire = {"id": "pae", "name": "Pae Tamalaga", "role": "fighter", "level": 3, "permanent": True, "joined": 0, "fee": 500, "rank": "F", "bond": 10}
ws.player.party.append(hire)
ws.player.party_mode = "with"
ws.player.quests = []
c.inventory.append(inv.make_good("rope", 1))
told, rows = play("I give the rope to Pae.", [{"kind": "give", "target": "hire:pae", "item": "rope"}])
given = [r for r in rows if r["kind"] == "given"]
check("(the rope is given to Pae)", given, (rows, SHOWN[-4:]))
details = history()
check("a gift: the reader's history reads it in the past, with no 'it is theirs now'",
      any("The player has handed Pae rope, to keep." == d for d in details) and not [d for d in details if present(d)], details)
ws.player.party.remove(hire)

# ---- a find on the road, left lying: the row in the past, the road stop named, and the thing recorded as left
from engine import roads
from world.loader import Place
home = ws.player.location
stop = roads.make_stop(ws.world, "parth", "greywood", 0.5, ws.world.path("parth", "greywood")[1], "", "", "A find")
ws.world.add_place(Place(**stop["place"]))
stop_name = ws.world.places[stop["id"]].name
ws.player.location, ws.player.road = stop["id"], stop
with ws.operation("line", "I walk on.") as op_:
    tried(ws.stop_waits, SimpleNamespace(detail="", title="A find"), "find", "", inv.make_good("rope", 1))
    op = operation.current()
    found_rows = [r for r in (op.rows if op else []) if r["kind"] == "found"]
    left = [t for t in (op.transfers if op else []) if t[1] == "left"]
check("a find on the road: the row says it was found lying there, in the past, naming the road stop, and whose it is",
      found_rows and found_rows[0].get("say") == f"rope was found lying on {stop_name}." and found_rows[0].get("of") == ME, found_rows)
check("...and the line records it left (c102's check sends back a passage that has it taken)", left and left[0][0] == ME and left[0][2] == "rope",
      left)
with ws.operation("line", "I walk on.") as op_:
    tried(ws.stop_waits, SimpleNamespace(detail="", title="A find"), "find", "", inv.make_good("rope", 1))
    site_ = ws.store.load_place(ws.player_of(ME).location)
    sent_back = tried(lambda: outcome_prose.read(ws, ME, site_).feedback("You pick up the rope and coil it over your shoulder."))
check("...and c102's check does send back a passage that has the player take the rope they left", isinstance(sent_back, str) and bool(sent_back),
      sent_back)
ws.player.location, ws.player.road = home, None
store.save_player(ws.player)
ws.world.remove_place(stop["id"])

# ---- a second character: their rows carry their id and go to their history, not the first's (checklist 8)
ws.enter("parth")
store.meta.minutes = 4 * 60 + 2 * 1440
first = ws.player
mine = history(first.character.id)
second = simlib.stood_beside(ws, "another")
both = ws.player_of
ws.player_of = lambda who: first if who == first.character.id else both(who)
ws.player = second
second.character.coins = 100000
told, rows = play("I buy a coil of rope from the chandler.", [{"kind": "buy", "ware": "coil of rope", "target": chandler.id}])
gained = [r for r in rows if r["kind"] == "gained"]
check("a second character's gain carries their id", gained and all(r.get("of") == "another" for r in gained), gained)
theirs = history("another")
check("...and goes to their reader's history, in the past", any("rope went into the player's pack" in d for d in theirs), theirs)
check("...never to the first character's", history(first.character.id) == mine, (mine, history(first.character.id)))
ws.player = first
del ws.player_of

# ---- what features.change returns and improv's marks and told lines: the player's and the act's brief, as before; the rows, past
from engine import pulse
ws.enter("trading_square")
store.save_world_state({**pulse.empty_state(ws.minutes), **(store.load_world_state() or {})})
gate = features.register(ws, "trading_square", "the garden gate", "tunnel", "A narrow gate into the garden.", "known", "authored")
lamp = features.register(ws, "trading_square", "the lamp post", "tunnel", "An iron post with a lamp.", "known", "authored")
ledger.begin()
lit = features.change(ws, lamp, "lit")
rows = ledger.this_turn()
check("features.change: its return (a player line, the act's brief) as before, byte for byte", lit == "The lamp post is lit now, for a while.", lit)
check("...its row, past, whose", rows and rows[-1].get("say") == "The lamp post was lit, to last a while." and rows[-1].get("of") == ME, rows[-1:])
arch = features.register(ws, "trading_square", "the east arch", "tunnel", "The arch at the east end.", "known", "authored")
told_ = world_improv.land(ws, "bar the east arch with the cart", "success", effect="block", subject=arch)
check("improv's block: told as before, byte for byte (features.change's words: the act's brief)",
      told_ == ["The east arch is blocked now, for a while."], told_)
got = tried(lambda: world_improv.landed(ws, "bar the garden gate with the cart", "success", effect="block", subject=gate))
check("...and its record from features.yaml's said for blocked, in the past",
      got == (["The garden gate is blocked now, for a while."], ["The garden gate was blocked, to last a while."]), got)
ws.enter("greywood")
told_ = world_improv.land(ws, "rig a snare across the deer path", "success", effect="rig")
check("improv's rig in the wood: its mark and told line as before, byte for byte",
      told_ == ["rigged: rig a snare across the deer path", "this place is a little safer for a while"]
      and "rigged: rig a snare across the deer path" in store.load_place("greywood").marks, (told_, store.load_place("greywood").marks[-2:]))
told_ = world_improv.land(ws, "rig a snare across the deer path", "partial", effect="rig")
check("...a partial's as before, 'roughly, ' first", told_ == ["roughly, rigged: rig a snare across the deer path",
                                                         "this place is a little safer for a while"], told_)
got = tried(lambda: world_improv.landed(ws, "rig a snare across the deer path", "partial", effect="rig"))
check("...and its record in the past, 'roughly, ' first as before the mark, the place named",
      got == (["roughly, rigged: rig a snare across the deer path", "this place is a little safer for a while"],
              ["roughly, rigged by the player: rig a snare across the deer path",
               f"the player made {ws.world.places['greywood'].name} a little safer, to last a while"]), got)
g.close()

print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), bad if bad else "", file=sys.__stdout__)
sys.exit(1 if bad else 0)
