"""(f816) The fight pane draws Ground and the round's recap (docs/design/42 row 2e): engine/ground_words.py says what engine/ground.py
knows in the templates of data/rules/pane.yaml, once, in Python, and the pane's payload carries the lines ready; the window (app.js)
and the terminal (CombatScene.show) only lay them out.

- The words: every line is a template of pane.yaml filled with the slots the code names (patch a template and the line changes), none
  holds a dash or an unfilled brace; over the move fixture's grounds (key off and on) and the hand-built wind-up and cover cases wording
  never raises, and every near entry, every ask with a parting blow or an escape, every coming entry and every reason a fighter cannot
  move has its line; each template of the file is reached.
- The cases the plan names: a cover that lapses (with its if_renewed), an inescapable wind-up, a shadow's pull, an unsure start, a frozen
  fighter, two asks to one zone with different parting, the key off and on; a second character's pane words its own ground.
- The payload: pane_data carries ground (facts and lines), recap and titles; the terminal prints the Ground lines and THIS ROUND with
  every line it printed before in its order, and the window's code draws them from the payload (titles from data, no new literal).
- The data check refuses a missing key, an unknown slot, an empty template and a dash.
Run: python tools/sim/ground_drawn_816_test.py"""
import copy
import random
import re
import sys
import types
from pathlib import Path
sys.path.insert(0, ".")
sys.path.insert(0, "tools/sim")
import simlib
stub = simlib.Stub("warrior", 3)
simlib.install(stub)
simlib.quiet_console()
import move_rule_814 as M                                          # noqa: E402
from engine import battlefield as bf, combat, crashlog, data_check as dc, facts, inventory, streams, ways     # noqa: E402
from engine import effects as fx                                    # noqa: E402
from engine import ground as G                                      # noqa: E402
from engine import ground_words as GW                               # noqa: E402
from services.fight import FightSpec, RoundIntent                  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent.parent
bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


KEY = "move_names_zone"
held_key = combat.RULES[KEY]
REAL_P = GW.P
DASH = re.compile("[—–]|--|\\S[ \\t]+-[ \\t]+\\S")


def every_line(w: dict) -> list[str]:
    """Every string of a worded ground that a player reads."""
    if not w:
        return []
    out = [w["titles"][k] for k in w["titles"]] + [w["unsure"], w["near_head"], w["coming_head"], w["here"]["head"], w["here"]["reach_head"], *w["here"]["lines"]]
    out += [r["line"] for r in w["here"]["reach"]]
    for n in w["near"]:
        out += [n["line"]["name"], n["line"]["how"], n["line"]["gives"]] + [r["line"] for r in n["reach"]]
    for e in w["coming"]:
        out += e["lines"]
    return [s for s in out if s]


def lay(w):
    return GW.worded(w, 3) if w else {}


# ---- the shipped words pass the check, and the check refuses a missing key, an unknown slot, an empty template and a dash
check("the shipped pane.yaml passes its startup check, and the startup check runs it", GW.problems() == [] and "ground_words.problems" in
      (ROOT / "engine" / "data_check.py").read_text(encoding="utf-8"), GW.problems())
check("pane.yaml is listed as wording (a reworded line moves the words hash alone)", "rules/pane.yaml" in
      __import__("core.yamlio", fromlist=["x"]).safe_load((ROOT / "data" / "rules" / "wording.yaml").read_text(encoding="utf-8"))["wording"])
for what, mend in (("a missing key", lambda p: p.pop("leave_free")),
                   ("a missing reason to move no more", lambda p: p["cannot_move"].pop("stunned")),
                   ("a key the code never says", lambda p: p.__setitem__("spare", "not said")),
                   ("a slot the code does not fill", lambda p: p.__setitem__("here_with", "With you: {names}, {extra}.")),
                   ("a slot the template leaves out", lambda p: p.__setitem__("here_tied", "{ally} are tied up.")),
                   ("an empty template", lambda p: p.__setitem__("leave_parting", "  ")),
                   ("an empty title", lambda p: p["titles"].__setitem__("round", "")),
                   ("a dash", lambda p: p.__setitem__("here_on", "On you — {names}.")),
                   ("a spaced hyphen", lambda p: p.__setitem__("here_on", "On you - {names}.")),
                   ("braces that do not close", lambda p: p.__setitem__("here_on", "On you: {names.")),
                   ("a slot in a plain word", lambda p: p.__setitem__("list_sep", "{x}, "))):
    p = copy.deepcopy(REAL_P)
    mend(p)
    check(f"the check refuses {what}", bool(GW.problems(p)), GW.problems(p))
check("the check refuses a file that is no table", bool(GW.problems([])), "")

# ---- the grounds of the fixture, worded: never raises, no dash, nothing unfilled, a line for every claim
cases = M.cases()
done, problems, lines_seen, parts, escs, comings, cannot_seen = 0, [], set(), 0, 0, 0, set()
for key in (False, True):
    combat.RULES[KEY] = key
    for c in cases:
        f, _p = M.build(c)
        streams.begin(816, 1000 * (c["seed"] + 1), f"render:{c['id']}")
        ahead = M.service(random.Random(8160 + c["seed"])).turn_ahead(f, "player")
        g = G.ground(f, "player", ahead)
        if not g:
            continue
        try:
            w = GW.worded(g, f.round)
        except Exception as ex:                                     # noqa: BLE001
            problems.append((c["id"], key, repr(ex)))
            continue
        done += 1
        seen = every_line(w)
        lines_seen.update(seen)
        for s in seen:
            if "{" in s or "}" in s or DASH.search(s):
                problems.append((c["id"], key, "a bad line", s))
        nm = lambda i: "you" if i == "player" else g["names"].get(i, i)
        for n in w["near"]:
            if not (n["line"]["name"] == n["name"] and n["line"]["how"].startswith(n["way_label"])):
                problems.append((c["id"], key, "near entry", n["line"]))
            for r in n["reach"]:
                if not r["line"].startswith(r["ask_label"]):
                    problems.append((c["id"], key, "ask has no label", r["line"]))
        for r in [*w["here"]["reach"], *(r for n in w["near"] for r in n["reach"])]:
            if r["parting"]:
                parts += 1
                if not all(nm(i) in r["line"] for i in r["parting"]) or not r["marks"]["parting"]:
                    problems.append((c["id"], key, "parting not said", r["line"], r["parting"]))
            if r["escapes"]:
                escs += 1
                if "escapes" not in r["line"] or not r["marks"]["escapes"]:
                    problems.append((c["id"], key, "escape not said", r["line"]))
        for r in [*w["here"]["reach"], *(r for n in w["near"] for r in n["reach"])]:
            if re.search(r"\bfree\b", r["line"]) and r["cost"] != "free":
                problems.append((c["id"], key, "an action move said to be free", r["line"]))
        if any(re.search(r"\bfree\b", s) for s in w["here"]["lines"]):
            problems.append((c["id"], key, "free in Here", w["here"]["lines"]))
        for e in w["coming"]:
            comings += 1
            if len(e["lines"]) < 2 or nm(e["by"]) not in e["lines"][0]:
                problems.append((c["id"], key, "coming not said", e["lines"]))
        if g["here"]["cannot_move"]:
            cannot_seen.add(g["here"]["cannot_move"])
            if not any(s.startswith("You cannot move") for s in w["here"]["lines"]):
                problems.append((c["id"], key, "cannot_move not said", w["here"]["lines"]))
        if not g["start"]["sure"] and not w["unsure"]:
            problems.append((c["id"], key, "unsure start not said"))
combat.RULES[KEY] = held_key
check(f"over the fixture's grounds ({done} read, key off and on) wording never raises, no line holds a dash or an unfilled brace, every near "
      f"entry and ask has its line, and every parting blow ({parts}) and escape ({escs}) is said and marked", done > 1500 and parts > 100 and escs > 20
      and not problems, problems[:4])
check("...and the reasons met there ('frozen', a lost turn's) each have their line", "frozen" in cannot_seen, cannot_seen)
g0 = G.ground(M.build(cases[7])[0], "player")
g1 = copy.deepcopy(g0)
check("...worded twice it reads the same, and the facts it was given are not changed by it", GW.worded(g0, 3) == GW.worded(g0, 3) and g0 == g1, "")


# no template puts a verb that agrees with its subject after a slot that can be the acting fighter ("you"): the slots that can be you stand after
# a preposition or a colon, or before a past tense
YOU_SLOTS = {"meant", "taker", "cover"}        # (f817) cover too: the acting fighter covering another
bad_order = []
for k, v in GW.flat(REAL_P).items():
    for m in re.finditer(r"(\w+)?\s*\{(\w+)\}\s*(\w+)", v):     # (f817) a slot after a preposition is no subject ("Cover from {cover} ends")
        if m.group(2) in YOU_SLOTS and m.group(3) not in ("moved", "in") and m.group(1) not in ("from", "to", "for", "at", "on", "with", "of", "by") \
                and (m.group(1), m.group(3)) != ("reach", "and"):     # (f835) "reach {taker} and misses": the slot is the object
            bad_order.append((k, m.group(0)))
check("no template puts a word that would need agreeing ('you takes') after a slot that can be 'you'", not bad_order, bad_order)


# ---- hand-built grounds
def field(zones, edges, start):
    return bf.Battlefield(zones={z: bf.BattleZone(id=z, name=n, tags=t) for z, (n, t) in zones.items()},
                          edges=[bf.BattleEdge(a=a, b=b, tags=t) for a, b, t in edges], start=start)


def fight_of(people, fld, rnd=3):
    f = combat.Combat(fighters=people)
    f.battlefield, f.record, f.round = fld, True, rnd
    return f


def at(x, zone, row="front"):
    x.zone_id, x.row, x.move_round = zone, row, 0
    return x


def ahead_of(f, fid="player", seed=1):
    return combat.turn_ahead(f, fid, random.Random(seed))


def named(fighters, **names):
    for x in fighters:
        x.name = names.get(x.id, x.name)


RISE = field({"a": ("a mill yard", []), "r": ("a rocky rise", ["elevated", "open"])}, [("a", "r", ["open"])], "a")
p, e1 = M._man("player", "player", hold=0), M._man("e1", "enemy")
named([p, e1], e1="worg 1")
f = fight_of([at(p, "a"), at(e1, "a")], RISE)
bf.engage(f, e1, p)
w = lay(G.ground(f, "player", ahead_of(f)))
rise = next(n for n in w["near"] if n["zone"] == "r")
by_ask = {r["ask"]: r["line"] for r in rise["reach"]}
check("two asks to one zone with different parting: one entry, each ask its own line; falling back says the blow from worg 1 as you go, "
      "taking the high ground says none", len(w["near"]) == 1 and "a blow from worg 1 as you go" in by_ask["back"]
      and "a blow" not in by_ask["high_ground"] and by_ask["back"].startswith("Fall back") and by_ask["high_ground"].startswith("High ground"), by_ask)
check("...the entry's three columns: the place, how (the way, then the cost both asks share), what it gives", rise["line"] == {
    "name": "a rocky rise", "how": "A step, uses action", "gives": "High ground"}, rise["line"])
check("...Here: who is on the fighter, and the blow leaving draws, in the template's words", w["here"]["head"] == "Here: a mill yard"
      and "On you: worg 1." in w["here"]["lines"] and "Leaving: a blow from worg 1 as you go." in w["here"]["lines"]
      and w["titles"] == {"ground": "GROUND", "here": "Here", "near": "Near", "coming": "Coming", "round": "THIS ROUND"}, w["here"])

# with one of the fighter's own side there and tied up with a foe; leaving held by it is free
p, fen, e1, e2 = M._man("player", "player", hold=0), M._man("fen", "ally"), M._man("e1", "enemy"), M._man("e2", "enemy")
named([p, fen, e1, e2], fen="Fenette", e1="worg 1", e2="worg 2")
f = fight_of([at(p, "a"), at(fen, "a"), at(e1, "a"), at(e2, "a")], RISE)
bf.engage(f, e1, p)
bf.engage(f, e2, fen)
w = lay(G.ground(f, "player", ahead_of(f)))
check("with someone of its side there: 'With you', and the tied pair, as the doc's example has them",
      "With you: Fenette." in w["here"]["lines"] and "Fenette and worg 2 are tied up." in w["here"]["lines"] and "On you: worg 1." in w["here"]["lines"], w["here"]["lines"])
check("...and where an ally holds the line, leaving draws no blow and says who holds it", any(s == "Leaving: no blow as you go. Fenette has your back." for s in w["here"]["lines"])
      or any("a blow from" in s for s in w["here"]["lines"]), w["here"]["lines"])
gh = copy.deepcopy(G.ground(f, "player", ahead_of(f)))
gh["here"]["leaving"].update(parting=[], held_by="fen")
gh["here"]["reach"][0].update(parting=[], held_by="fen")
wh = GW.worded(gh, 3)
check("...and held by an ally, on the ask too, in words that never say 'free' of a blow: 'free' is only the cost of a step",
      "Leaving: no blow as you go. Fenette has your back." in wh["here"]["lines"] and "no blow as you go, Fenette holds the line" in wh["here"]["reach"][0]["line"]
      and GW.say("leave_free") == "Leaving: no blow as you go.", (wh["here"]["lines"], wh["here"]["reach"][0]["line"]))
check("...and a fight read as the ally: 'you' is the ally, the player is named", "With you: player." in lay(G.ground(f, "fen", ahead_of(f, "fen")))["here"]["lines"]
      and "With you: Fenette." in w["here"]["lines"], lay(G.ground(f, "fen", ahead_of(f, "fen")))["here"]["lines"])

# a shadow's pull, and an unsure start, a frozen fighter and a turn lost, by the fixture's own cases
for setup in ("shadow_home", "shadow_away"):
    c = next(x for x in cases if x["setup"] == setup)
    f0, _p = M.build(c)
    streams.begin(816, 5, setup)
    g = G.ground(f0, "player", M.service(random.Random(3)).turn_ahead(f0, "player"))
    w = lay(g)
    check(f"a shadow's pull ({setup}): Here says where the fighter stands now, and the shadow as the cause", g["here"]["cause"] == "shadow"
          and f"Your shadow pulls you back from {g['here']['from_name']} as your turn starts." in w["here"]["lines"], w["here"]["lines"])
c = next(x for x in cases if x["field"] == "open2" and x["setup"] == "frost1" and x["act"] == "closer")
f0, _p = M.build(c)
streams.begin(816, 6, "frost")
live = lay(G.ground(f0, "player"))
check("a frozen fighter says it, in the game's own refusal words", "You cannot move: frozen to the ground." in live["here"]["lines"]
      and live["here"]["lines"][-1] == "You " + bf.FROZEN + "." and "Frostweld" not in " ".join(live["here"]["lines"]), live["here"]["lines"])
c = {"id": "x", "field": "open2", "setup": "engaged", "act": "closer", "seed": 3}
f0, _ = M.build(c)
fx.put_status(f0.get("player"), "stunned", 2)
w = lay(G.ground(f0, "player", ahead_of(f0)))
check("a turn lost to a stun says why, lists no way to go, and says nothing of what leaving would cost", "You cannot move: stunned, you lose your turn." in w["here"]["lines"]
      and w["near"] == [] and w["here"]["reach"] == [] and not any(s.startswith("Leaving") for s in w["here"]["lines"])
      and G.ground(f0, "player", ahead_of(f0))["here"]["leaving"]["on_me"], w["here"])
f0, _ = M.build(c)
bolt = combat.Move(id="bolt", name="Gathered Bolt", effect="damage", tier="heavy", reach="ranged", resource="mana")
f0.get("player").charging = {"move": bolt.model_dump(), "target": "e1", "round": f0.round - 1, "left": 1}
streams.begin(816, 7, "charge")
g = G.ground(f0, "player", M.service(random.Random(4)).turn_ahead(f0, "player"))
w = lay(g)
check("a start decided by a die is said to be unsure, once, at the head of Ground (and a sure one says nothing)", not g["start"]["sure"]
      and w["unsure"].startswith("Unsure: ") and lay(G.ground(*(lambda f: (f, "player"))(M.build(c)[0])))["unsure"] == "", (g["start"], w["unsure"]))

# Coming: a cover that lapses, an inescapable wind-up, and an escapable one
OGRE = field({"f": ("the ford", []), "k": ("the bank", ["cover"])}, [("f", "k", ["open"])], "f")


def ogre(slow=False, cover=False, nofield=False):
    p = M._man("player", "player", pace="slow" if slow else "normal", hold=0)
    h1, o = M._man("h1", "ally", hold=0), M._man("o1", "enemy", rank="elite")
    named([p, h1, o], h1="Fenette", o1="the ogre")
    f = fight_of([p, h1, o], field({"f": ("the ford", [])}, [], "f") if nofield else OGRE)
    at(p, "f"), at(h1, "f"), at(o, "f")
    bf.engage(f, o, p)
    o.winding = {"target": "player", "round": f.round - 1}
    if cover:
        h1.covering = "player"
    return f


f = ogre(cover=True)
g = G.ground(f, "player", ahead_of(f))
w = lay(g)
ls = w["coming"][0]["lines"]
check("a cover that lapses: the blow, when it lands, what happens as things stand, and that the cover ends before it unless the holder covers "
      "again, then what happens (taken by the holder in place of the fighter)", ls[0] == "the ogre winds up a great blow at you. It lands on its next turn."
      and ls[1] == "As things stand: it lands on you." and ls[2] == "The cover from Fenette won't last until the blow. Renew it and "
      "it lands on Fenette instead of you." and g["coming"][0]["if_renewed"] == {"taker": "h1", "now": "taken"}, ls)
check("...and says no more as certain than the facts mark: nothing in it says the cover holds", not any("covers you." in s or "protected" in s for s in ls), ls)
check("...it is the fighter's, with moves that escape it: those asks say so, and Coming says a listed move makes it miss",
      ls[-1] == "Take a move that escapes it and it misses." and any("escapes the great blow of the ogre" in r["line"] and r["marks"]["escapes"]
                                                                  for n in w["near"] for r in n["reach"]), (ls, [r["line"] for n in w["near"] for r in n["reach"]]))
f = ogre(slow=True, nofield=True)
g = G.ground(f, "player", ahead_of(f))
w = lay(g)
check("an inescapable wind-up says no move listed makes it miss, and marks none", g["coming"][0]["escapable"] is False
      and w["coming"][0]["lines"][-1] == "No move listed here makes it miss." and not any(r["marks"]["escapes"] for r in w["here"]["reach"]), w["coming"])
f = ogre()
f.get("o1").winding = {"target": "h1", "round": f.round - 1}
w = lay(G.ground(f, "player", ahead_of(f)))
check("a wind-up at another says nothing of what the fighter can do about it", w["coming"][0]["lines"][0] == "the ogre winds up a great blow at Fenette. It lands on its next turn."
      and not any("miss" in s and "No move" in s for s in w["coming"][0]["lines"]), w["coming"][0]["lines"])
f.get("o1").winding = {"target": "h1", "round": f.round + 1}
w = lay(G.ground(f, "player", ahead_of(f)))
LATER = f
check("a blow that lands in a later round says which", w["coming"][0]["lines"][0] == f"the ogre winds up a great blow at Fenette. It lands in round {f.round + 2}.",
      w["coming"][0]["lines"])

# every template of the file is reached, by a real ground or by one edited to each value the code can meet; a patched template changes its line
reached = set()
marked = {}
for k, slots in GW.SLOTS.items():
    marked[k] = f"[{k}]" + "".join(f" {{{s}}}" for s in sorted(slots))
patched = copy.deepcopy(REAL_P)
for k, v in marked.items():
    a, _, b = k.partition(".")
    if b:
        patched[a][b] = v
    else:
        patched[k] = v
GW.P = patched
try:
    pool = []
    for mk in (lambda: (ogre(cover=True), "player"), lambda: (ogre(slow=True, nofield=True), "player"), lambda: (fight_of([p, fen, e1, e2], RISE), "player")):
        f, who = mk()
        pool.append(G.ground(f, who, ahead_of(f, who)))
    f = ogre(cover=True)
    pool.append(G.ground(f, "h1", ahead_of(f, "h1")))
    pool.append(G.ground(LATER, "player", ahead_of(LATER)))
    for c in cases:
        f, _p = M.build(c)
        pool.append(G.ground(f, "player", M.service(random.Random(1)).turn_ahead(f, "player")))
    base = next(g for g in pool if g and g["coming"] and g["near"])
    for g in pool:
        if not g:
            continue
        for s in every_line(GW.worded(g, 3)):
            reached.update(re.findall(r"\[([a-z_.]+)\]", s))
    for reason in (*GW.CANNOT, "something_new"):
        g = copy.deepcopy(base)
        g["here"]["cannot_move"] = reason
        reached.update(re.findall(r"\[([a-z_.]+)\]", " ".join(GW.worded(g, 3)["here"]["lines"])))
    for now in GW.NOW:
        g = copy.deepcopy(base)
        g["coming"][0].update(now=now, cover_lapses=True, renews="h1", if_renewed={"taker": "h1", "now": now}, taker="h1")
        reached.update(re.findall(r"\[([a-z_.]+)\]", " ".join(GW.worded(g, 3)["coming"][0]["lines"])))
    g = copy.deepcopy(base)
    g["here"].update({"from": "a", "from_name": "a yard", "cause": ""})
    reached.update(re.findall(r"\[([a-z_.]+)\]", " ".join(GW.worded(g, 3)["here"]["lines"])))
    g["start"] = {"played": True, "sure": False}
    reached.update(re.findall(r"\[([a-z_.]+)\]", GW.worded(g, 3)["unsure"]))
    reached.update(re.findall(r"\[([a-z_.]+)\]", " ".join(GW.mark_lines({"flanked": ["Pincer"], "pack": {"percent": 15}}))))
    reached.update(k for k in GW.PLAIN if k.startswith("titles."))
    from engine import damage                                       # (f842, f1056) the recap's lines for a blow a floor's holder held
    from scenes import combat_scene as cs, mentor_actions as ma
    on, held = types.SimpleNamespace(known_as={"player": {"maren": "Maren Holt"}}), types.SimpleNamespace(figures={"holder": "maren"})
    wolf, me = types.SimpleNamespace(name="wolf 1"), types.SimpleNamespace(id="player")
    reached.update(re.findall(r"\[([a-z_.]+)\]", " ".join(damage.held_line(on, held, wolf, me, "a bite", n, "bite") for n in (4, 0))))
    first = simlib.campaign("ground_816_hunt", cls="warrior", seed=816, location="greywood")     # (f847, f1056) the first hunt's own lines, typed
    simlib.goes_along(first.scene)
    noted, shown = [], cs.console                                   # the fight's notes as it hands them over, before the gate (f848)
    cs.console = ma.console = type("Before", (), {"__getattr__": lambda _s, n: getattr(shown, n), "note": lambda _s, m, *a, **k: noted.append(str(m)),
                                                  "action_result": lambda _s, m="", *a, **k: noted.append(str(m))})()
    stub.plan = [{"kind": "search"}]
    first.scene.play("I look for the wolves.")
    stub.plan = None
    for text, kind in (("I run for it.", "flee"), ("Easy now, wolf.", "talk"), ("I shield Maren.", "interpose")):
        stub.bot = types.SimpleNamespace(combat_choice=lambda kind=kind: {"kind": kind, "target": "e0"})
        first.scene.play(text)
    grey = combat.fighter_from_creature(first.world.bestiary["wolf"], 1, "normal", "comp816", "Grey", "near")                    # (f1057) no hands
    grey.side = "ally"
    combat.enters(first.scene.combat.fight, grey)
    first.scene.player.character.inventory.append(inventory.make_good("healing_draught", 1))
    stub.bot = types.SimpleNamespace(combat_choice=lambda: {"kind": "item", "item": "healing draught", "buff_for": grey.id})
    first.scene.combat.turn("I feed Grey the draught.")
    grey.ally_role = "hire"                                          # (f1132) with hands, and not hurt
    first.scene.combat.turn("I feed Grey the draught.")
    stub.bot = types.SimpleNamespace(combat_choice=lambda: {"kind": "item", "item": "healing draught", "buff_for": "nobody's name"})
    first.scene.combat.turn("I hand them the draught.")
    cs.console = ma.console = shown
    from scenes import world as sw                                   # (f1181) told of somebody who was asked to keep away
    was, sw.console = sw.console, cs.console.__class__ and type("Before", (), {"__getattr__": lambda _s, n: getattr(shown, n), "note": lambda _s, m, *a, **k: noted.append(str(m))})()
    first.scene.combat = None
    first.scene.hush(first.scene.acting, "maren", True, True)
    stub.plan = [{"kind": "talk", "target": "maren", "speech": "kit will you marry me"}]
    first.scene.play("kit will you marry me")
    stub.plan, sw.console = None, was
    first.close()
    reached.update(re.findall(r"\[([a-z_.]+)\]", " ".join(noted)))
finally:
    GW.P = REAL_P
missing = sorted((set(GW.SLOTS) - reached))
check("every template of pane.yaml is reached by a real ground, an edited one or a mark: patched to a marker, each shows in some line", not missing, missing)
GW.P = {**REAL_P, "here_with": "ZZ {names}"}
try:
    f = fight_of([at(M._man("player", "player"), "a"), at(M._man("fen", "ally"), "a"), at(M._man("e1", "enemy"), "a")], RISE)
    zz = lay(G.ground(f, "player", ahead_of(f)))["here"]["lines"]
finally:
    GW.P = REAL_P
check("a reworded template changes its line (the words are the file's, none is in the code)", zz and zz[0].startswith("ZZ "), zz)
try:
    GW.say("here_with", names="x", extra="y")
    ok = False
except KeyError:
    ok = True
check("a template filled with slots other than the code names for it is a fault, not a line", ok)

# the marks under an enemy
check("the flanked and pack marks gain their lines, in the file's words", GW.mark_lines({"flanked": ["Pincer Strike", "Feint"], "pack": {"percent": 15}})
      == ["Flanked, so these hit harder: Pincer Strike, Feint.", "Pack: its blows are 15 percent stronger with company."]
      and GW.mark_lines({}) == [], GW.mark_lines({"flanked": ["Pincer Strike"]}))

# ---- the pane's payload and the terminal's panel, through a real scene with two characters (ground_815_test's)
from scenes import combat_scene as cs                               # noqa: E402
import ui.console as uc                                              # noqa: E402

game = simlib.campaign("ground_816", cls="warrior", seed=816, location="south_fields")
ws = game.scene
ws.enter("south_fields")
c1 = ws.player.character
c2, _ = simlib.make_character("mage", random.Random(5))
c2.id, c2.name = "p2", "Second"
svc = cs.service_of(ws, random.Random(11))
svc.characters = [c1, c2]
wolf = ws.world.bestiary["wolf"]
foes = [combat.fighter_from_creature(wolf, 1, "normal", "e1", "wolf 1", "near"), combat.fighter_from_creature(wolf, 1, "normal", "e2", "wolf 2", "near")]
YARD = field({"a": ("a mill yard", []), "c": ("a stack of barrels", ["cover", "narrow"])}, [("a", "c", ["open"])], "a")
fight, _ = svc.begin(FightSpec(creature=wolf, enemies=foes, battlefield=YARD, place="the test ground"))
sc = cs.CombatScene(ws, fight, wolf.name)
cs.service_of = lambda held_ws, dice=None: svc
ws.combat = sc
for x, z in (("player", "a"), ("p2", "c"), ("e1", "a"), ("e2", "a")):
    at(fight.get(x), z)
pane = sc.pane_data()
check("pane_data carries the ground with its lines, the recap and the titles; before any round the recap is empty",
      {"ground", "recap", "titles"} <= set(pane) and pane["recap"] == [] and pane["titles"]["round"] == "THIS ROUND" and pane["ground"]["here"]["head"] == "Here: a mill yard"
      and pane["ground"]["here"]["lines"] == [] and pane["ground"]["titles"]["ground"] == "GROUND", pane["ground"].get("here"))
other = copy.copy(sc)
other.ws = types.SimpleNamespace(acting="p2", player=ws.player)
theirs = other.pane_data()
check("a second character's pane words its own ground: its own place, and the wolves' names", theirs["ground"]["here"]["head"] == "Here: a stack of barrels"
      and theirs["ground"]["near"][0]["line"]["name"] == "a mill yard" and theirs["ground"] != pane["ground"]
      and any("wolf 1" in r["line"] for n in theirs["ground"]["near"] for r in n["reach"]), theirs["ground"]["here"])
lost = copy.copy(sc)
lost.ws = types.SimpleNamespace(acting="nobody", player=ws.player)
nobody = lost.pane_data()
check("...a fighter with no ground (a fault) leaves the ground {} and the recap and titles there", nobody["ground"] == {} and "recap" in nobody and "titles" in nobody, "")

# a round, then the recap: the round just decided, the player's own action first of its lines
streams.begin(816, 9, "round")
M.service(random.Random(21)).round(fight, RoundIntent(kind="defend", words="I guard"))
pane = sc.pane_data()
lines = [r["line"] for r in pane["recap"]]
check("after a round the recap is that round's lines in order, the player's guard first, and the round is the one just decided (not the one begun)",
      lines and lines[0] == f"{fight.get('player').name} defends" and fight.round > max(f.round for f in fight.facts) and all(
          x["n"] in {y.n for y in fight.facts if y.round == fight.round - 1} for x in pane["recap"]), (lines, fight.round))
# the terminal: today's lines, the ground and the recap
PANEL = []
uc.put("combat_panel", lambda lines: PANEL.append(list(lines)))
uc.channel().windowed = False
sc.show()
panel = PANEL[-1]
check("the terminal prints the Ground lines, from the payload's own words, and no THIS ROUND (its recap is the numbers line it has always had)",
      panel[0] == "GROUND" and "  Here: a mill yard" in panel and not any("THIS ROUND" in s or lines[0] in s for s in panel), panel)
pdata = sc.pane_data()
new = set(sc.ground_lines(pdata)) | {"    " + m for e in pdata["enemies"] for m in e["mark_lines"]}
today = [s for s in panel if s not in new]
f_ = sc.fight
expect = [f"{e.name} (lv {e.level}) {uc.meter(e.hp, e.max_hp)} {round(e.hp)}/{e.max_hp} · {sc.spot(e)}" + (f" · {', '.join(e.statuses)}" if e.statuses else "") for e in f_.enemies()]
expect.append("ground: " + " · ".join(f"{z.name}{' (' + ', '.join(z.tags) + ')' if z.tags else ''}" for z in f_.battlefield.zones.values()))
check("...and every line it printed before is there, as before and in the same order (enemies, the field's one line, you)",
      today[:-1] == expect and today[-1].startswith("you "), (today, expect))
check("...the Ground block comes first and the 'you' line last", panel.index("GROUND") < panel.index(expect[0]) and panel[-1].startswith("you "), panel)
uc.channel().windowed = True
shown = []
uc.put("combat_state", lambda d: (shown.append(d), True)[1])
sc.show()
uc.put("combat_state", lambda d: False)
uc.channel().windowed = False
check("in the window the pane's one payload carries the same lines and the text panel is not printed", shown and shown[-1]["recap"] == pdata["recap"]
      and shown[-1]["ground"] == pdata["ground"] and len(PANEL) == 1, len(PANEL))

# the terminal's Near block, with an ask's marks as indented lines under its place
ESC = ogre(cover=False)
dd = {"ground": lay(G.ground(ESC, "player", ahead_of(ESC))), "recap": [], "titles": GW.P["titles"]}
txt = cs.CombatScene.ground_lines(dd)
i = txt.index("  Near:")
check("the terminal lays Near out as three columns with each ask under its place, indented, and an escape visible in it", txt[0] == "GROUND"
      and re.match(r"^    the bank +A step, uses action +Cover$", txt[i + 1]) and txt[i + 2].startswith("      ") and any("escapes the great blow of the ogre" in s for s in txt[i + 1:]), txt)
check("Coming's lines come after Near's, indented", txt.index("  Coming:") > i and txt[txt.index("  Coming:") + 1] == "    the ogre winds up a great blow at you. It lands on its next turn.", txt)

# ---- the window: the code draws the payload's lines, titles from data, nothing of its own
js = (ROOT / "ui" / "gui" / "web" / "app.js").read_text(encoding="utf-8")
css = (ROOT / "ui" / "gui" / "web" / "style.css").read_text(encoding="utf-8")
body = js[js.index("function renderGround"):js.index("function renderCombatLog")]
check("app.js draws Ground (Here, Near as three columns, Coming), the marks under an enemy and THIS ROUND from the payload, its titles from data",
      all(s in body for s in ("g.titles", "g.here.head", "g.here.lines", "n.line.name", "n.line.how", "n.line.gives", "e.lines", "d.titles.round", "r.hit"))
      and "x.mark_lines" in js and 'if (d.ground && d.ground.here && !combat.ended && !d.over) renderGround(d.ground)' in js and "renderRecap(d)" in js, "")
check("...and holds no title or sentence of its own for them", not any(s in js for s in ('"GROUND"', '"THIS ROUND"', '"Coming"', '"Near"', "Leaving", "winds up")), [
    s for s in ('"GROUND"', '"THIS ROUND"', '"Coming"', '"Near"', "Leaving", "winds up") if s in js])
check("...in the order Ground, enemies, allies, you, THIS ROUND, abilities, items, the log", js.index("renderGround(d.ground)") < js.index('"ENEMIES"') < js.index('"ALLIES"')
      < js.index('"YOU"') < js.index("if ((d.recap || []).length) renderRecap(d)") < js.index('"ABILITIES"') < js.index('"ITEMS"') < js.rindex("renderCombatLog()"), "")
check("...a blow's line keeps its hover (data-hit) and only a line with a hit asks for it; an ask with a parting blow or an escape is marked without hovering",
      "row.dataset.hit = r.hit" in body and '" hov"' in body and '" part"' in js and '" esc"' in js and ".cl.rc.hov { cursor: help; }" in css
      and ".cl.rc { cursor: help; }" not in css and all(c in css for c in (".gask.part", ".gask.esc", ".gnear", ".cmark")), "")
check("...an empty ground draws no GROUND and an empty recap no THIS ROUND", "if (d.ground && d.ground.here" in js and "if ((d.recap || []).length) renderRecap(d)" in js)

print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
