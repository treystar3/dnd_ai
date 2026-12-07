"""(f815) The pane's ground data (docs/design/42 row 2d): engine/ground.py ground(fight, by_id, ahead) answers for one fighter what Ground
shows, on the turn as the round will begin it (combat.turn_ahead, FightService.turn_ahead: the one copy refused() also judges a move
on), every claim the answer of the function the round uses, its words from data (battlefields.yaml tag_labels, silent_tags,
way_labels, ask_labels, cost_labels); pane_data carries it for the acting fighter beside two marks under each enemy.

- Every ask Here and Near list is played through the round itself, with another die and key than the render's, over the move
  fixture's 934 grounds, key off and on: the fighter ends where it is listed, the action is spent or not as `cost` says (a step is
  listed only when free: the action after it still taken), exactly the `parting` fighters strike, exactly the `followers` follow,
  and the wind-ups the round then misses are exactly `escapes` (with the cover held, where its holder covered again).
- Coming: what the blow does when the fighter only guards, a cover standing now lapsed at its holder's own turn unless renewed;
  on the fixture and on a bridge where a hired fighter covers again and where it does not.
- Near holds every place an ask reaches, once: each short form, closing on each foe by name, and each step, played through the round.
- The turn as it will begin: frostweld wearing off, a shadow's pull (Here says from where, and why), a turn lost at its start, a
  turn start the die decides (marked unsure), a movement already used (no start played).
- What a place gives is the rules' answer now (light on a hidden place, Overgrowth, a Barricade); a silent tag gives nothing.
- {} for a foe, a fallen fighter, one fled or not there; pane_data writes no crashlog row in a faulted fight.
- Pure: the fight, the fight's die, the game's streams and the global die are as they were, wind-ups and steps played or not.
Run: python tools/sim/ground_815_test.py"""
import ast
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
from engine import battlefield as bf, battlefield_builder as bb, behaviors, combat, crashlog, data_check as dc, streams, ways   # noqa: E402
from engine import effects as fx                                    # noqa: E402
from services.fight import FightSpec, RoundIntent                  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent.parent
bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


try:
    from engine import ground as G
except ImportError as e:
    G = None
    check("engine/ground.py holds the pane's ground data", False, e)
if G is None:
    print("\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
    sys.exit(1)

# ---- the words: in data, checked at startup
TABLES = ("tag_labels", "silent_tags", "way_labels", "ask_labels", "cost_labels")
LAB = {k: bb.B.get(k) for k in TABLES}
check("every terrain tag has a label, the plan's three are its words, and a silent tag (open) is named and empty",
      set(LAB["tag_labels"]) == set(bf.TERRAIN_TAGS) and [LAB["tag_labels"].get(t) for t in ("elevated", "cover", "narrow")] == ["High ground", "Cover", "Narrow"]
      and LAB["silent_tags"] == ["open"] and LAB["tag_labels"]["open"] == "", LAB)
check("a label for every kind of way, every ask and every cost; the plan's 'A step' and 'Climb', 'uses action', nothing for a free step",
      set(LAB["way_labels"]) == set(bf.CROSSINGS) and set(LAB["ask_labels"]) == set(ways.ASKS) and set(LAB["cost_labels"]) == set(ways.COSTS)
      and (LAB["way_labels"]["step"], LAB["way_labels"]["climb"], LAB["cost_labels"]["action"], LAB["cost_labels"]["free"]) == ("A step", "Climb", "uses action", "")
      and all(isinstance(v, str) and v.strip() for k in ("way_labels", "ask_labels") for v in LAB[k].values()), LAB)
spoken = [s for k in ("tag_labels", "way_labels", "ask_labels", "cost_labels") for s in LAB[k].values() if s]
check("no label has a dash in it (the owner's rule)", spoken and not any(dc.DASHED.search(s) for s in spoken), spoken)
check("the builder takes none of the pane's tables for a family of ground", not set(TABLES) & set(bb.FAMILIES), bb.FAMILIES)
data = {k: copy.deepcopy(bb.B[k]) for k in TABLES}
check("the shipped labels pass the startup check", dc.ground_label_problems(copy.deepcopy(data)) == [], dc.ground_label_problems(copy.deepcopy(data)))
for what, mend in (("a tag with no label", lambda d: d["tag_labels"].pop("narrow")),
                   ("a blank label for a tag that is not silent", lambda d: d["tag_labels"].__setitem__("cover", "  ")),
                   ("a silent tag with a label", lambda d: d["tag_labels"].__setitem__("open", "Open")),
                   ("a silent tag that is no terrain tag", lambda d: d["silent_tags"].append("swampy")),
                   ("a label that is no tag's", lambda d: d["tag_labels"].__setitem__("swampy", "Swampy")),
                   ("a dash in a tag label", lambda d: d["tag_labels"].__setitem__("cover", "Cover — solid")),
                   ("a kind of way with no words", lambda d: d["way_labels"].pop("jump")),
                   ("a blank way", lambda d: d["way_labels"].__setitem__("climb", "")),
                   ("a dash in a way's words", lambda d: d["way_labels"].__setitem__("step", "A step - then more")),
                   ("an ask with no words", lambda d: d["ask_labels"].pop("withdraw_step")),
                   ("a blank cost for the action", lambda d: d["cost_labels"].__setitem__("action", "")),
                   ("no table of tag labels at all", lambda d: d.pop("tag_labels"))):
    d = copy.deepcopy(data)
    mend(d)
    check(f"startup refuses {what}", bool(dc.ground_label_problems(d)), what)

# ---- engine/ground.py names no player, holds no die of its own and sets nothing on a fight
src = (ROOT / "engine" / "ground.py").read_text(encoding="utf-8")
impure = []
for node in ast.walk(ast.parse(src)):
    if isinstance(node, ast.Attribute) and node.attr in ("player", "player_side", "player_fighters"):
        impure.append("." + node.attr)
    elif isinstance(node, ast.Name) and node.id in ("rng", "random", "dice", "streams", "facts"):
        impure.append(node.id)
    elif isinstance(node, (ast.Assign, ast.AugAssign)) and any(isinstance(t, ast.Attribute) for t in (node.targets if isinstance(node, ast.Assign) else [node.target])):
        impure.append("an assignment into an attribute")
check("engine/ground.py reads no player, holds no die and sets nothing on a fight (its copies are combat.py's)", not impure, impure)

# ---- every ask listed is played through the round itself, with another die and stream key than the render's (as live: the die is
# reseeded at the next line typed)
KEY = "move_names_zone"
held_key = combat.RULES[KEY]


def begin(case):
    streams.begin(815, 1000 * (case["seed"] + 1), f"render:{case['id']}")


def die(case):
    return random.Random(8140 + case["seed"])


def ground_of(case, fid="player"):
    """The case's fight, the turn ahead and the fighter's ground, read with the render's die and key."""
    f, _p = M.build(case)
    begin(case)
    ahead = M.service(die(case)).turn_ahead(f, fid)
    return f, ahead, G.ground(f, fid, ahead)


def intent_for(ask, toward, zone, action="attack"):
    if ask in ("advance_step", "withdraw_step"):
        return RoundIntent(kind=action, step=ask.split("_")[0], target=toward, words="I step and act")
    if ask == "zone":
        return RoundIntent(kind="move", move="closer", zone=zone, words="I go there")
    return RoundIntent(kind="move", move=ask, target=toward, words="I move")


FOLLOW = re.compile(r"^(?:The )?(\S+) (?:follows|comes after) ")


def round_of(case, intent):
    """The round played on a fresh build with a die and key of its own: (fight, outcome)."""
    f, _p = M.build(case)
    streams.begin(816, 7 * (case["seed"] + 1), f"typed:{case['id']}")
    return f, M.service(random.Random(99000 + case["seed"])).round(f, intent)


def missed(f, by):
    """The wind-ups the round resolved as a miss for having moved or being out of reach."""
    return sorted(x.by for x in f.facts if x.kind == "winding" and x.result == "missed" and x.why in ("moved", "out_of_reach") and x.by in by)


def renewed(f, coverer):
    return bool(coverer) and any(x.kind == "guard" and x.result == "interpose" and x.by == coverer for x in f.facts)


def held_escapes(ahead, z, r, mine):
    """What escapes would be with every cover held (the reading should the coverer cover again)."""
    t = combat.tried(ahead.fight, "player", r["ask"], r["toward"], z, ahead.die)
    return sorted(w for w in mine if t.get("player").alive and combat.wind_up(t, w).now in ("moved", "out_of_reach"))


def outcome(e, reading=None):
    taker, now = (reading["taker"], reading["now"]) if reading else (e["taker"], e["now"])
    return {"landed": ("landed", "", taker), "taken": ("taken", "", taker), "moved": ("missed", "moved", taker),
            "out_of_reach": ("missed", "out_of_reach", taker), "gone": ("missed", "gone", e["meant"])}[now]


def items(g):
    return [(g["here"]["zone"], r) for r in g["here"].get("reach", [])] + [(n["zone"], r) for n in g.get("near", []) for r in n["reach"]]


wrong, made, kinds, unsure_plain, came, renews_seen, lapsing = [], 0, set(), [], [], 0, 0
cases = M.cases()
try:
    for key in (False, True):
        combat.RULES[KEY] = key
        for c in cases:
            f0, ahead, g = ground_of(c)
            if not g:
                continue
            if not g["start"]["sure"]:
                unsure_plain.append(c["id"])
            mine = [e["by"] for e in g["coming"] if e["mine"]]
            for e in g["coming"]:                         # Coming: what the blow does when the fighter only guards
                f2, out = round_of(c, RoundIntent(kind="defend", words="I guard"))
                x = next((x for x in f2.facts if x.kind == "winding" and x.by == e["by"] and x.result != "begun"), None)
                again = renewed(f2, e["renews"])
                renews_seen += again
                lapsing += e["cover_lapses"]
                want = outcome(e, e["if_renewed"] if again else None)
                if x is None or (x.result, x.why, x.on or (e["meant"] if x.why == "gone" else "")) != want:
                    came.append((c["id"], key, e, x and (x.result, x.why, x.on), again))
            for z, r in items(g):
                step = r["ask"] in ("advance_step", "withdraw_step")
                f2, out = round_of(c, intent_for(r["ask"], r["toward"], z, "defend"))
                made += 1
                kinds.add((r["ask"], r["cost"]))
                me = f2.get("player")
                parted = sorted(h["att"] for h in f2.hits if h["label"] == "cuts at the retreating" and h["dfn"] == me.name)
                followed = sorted(m.group(1) for s in f2.story for m in [FOLLOW.match(s)] if m)
                own = {x.kind for x in f2.facts if x.by == "player"} - {"move"}
                faults = []
                if out.kind != "round":
                    faults.append(("the round", out.kind, out.notes))
                if me.zone_id != z:
                    faults.append(("ended in", me.zone_id))
                if (("guard" in own) if step else bool(own)) != (r["cost"] == "free"):
                    faults.append(("cost", r["cost"], sorted(own)))
                if parted != sorted(f2.get(i).name for i in r["parting"]):
                    faults.append(("parting", parted, r["parting"]))
                if followed != sorted(f2.get(i).name for i in r["followers"]):
                    faults.append(("followers", followed, r["followers"]))
                if mine:
                    f3 = f2                                   # a step's round is the step and a guard, as its escapes are read
                    if f3.get("player").alive:
                        covers = [e["renews"] for e in g["coming"] if e["mine"] and e["renews"]]
                        want = held_escapes(ahead, z, r, mine) if any(renewed(f3, x) for x in covers) else sorted(r["escapes"])
                        if missed(f3, mine) != want:
                            faults.append(("escapes", missed(f3, mine), want))
                if faults:
                    wrong.append((c["id"], key, z, r["ask"], r["toward"], faults))
finally:
    combat.RULES[KEY] = held_key
check(f"every ask Here and Near list plays through the round as listed, on another die: where it ends, the action spent or not, the "
      f"parting blows, who follows, which wind-ups miss ({made} rounds over {len(cases)} grounds, key off and on)", made > 3000 and not wrong,
      (len(wrong), wrong[:4]))
check("...and those rounds cover every ask; a step is listed only when it is free (one that costs the action is the move closer or back)",
      {("advance_step", "free"), ("withdraw_step", "free"), ("back", "action"), ("closer", "action"), ("high_ground", "action"),
       ("zone", "action")} <= kinds and not {k for k in kinds if k[0].endswith("_step") and k[1] != "free"}, sorted(kinds))
check("a turn start that draws from no die is sure, over every fixture ground", not unsure_plain, unsure_plain[:4])
check(f"the fixture loop met {lapsing} lapsing covers, none renewed (its fighters carry no guard technique: the renewed branch is "
      "carried by the bridge below)", lapsing > 0 and renews_seen == 0, (lapsing, renews_seen))
check("Coming says what the blow does when the fighter only guards: a cover standing now has lapsed by the blow (its holder acts first) "
      "unless renewed, and then it is if_renewed's", not came, came[:3])

# what the player can ask is all listed once: every short form, closing on each foe by name, each step (a step that costs the action
# is the move closer or back, listed as that)
missing, named_far, twice = [], 0, []
combat.RULES[KEY] = False
try:
    for c in cases:
        f0, ahead, g = ground_of(c)
        if not g or f0.battlefield is None:
            continue
        listed = [(z, r["ask"], r["toward"]) for z, r in items(g)]
        twice += [(c["id"], x) for x in set(listed) if listed.count(x) > 1]
        asks = [("back", ""), ("high_ground", "")] + [(a, e.id) for a in ("closer", "advance_step") for e in f0.enemies()] + [("withdraw_step", "")]
        for ask, toward in asks:
            f2, out = round_of(c, intent_for(ask, toward, "", "defend"))
            z = f2.get("player").zone_id
            spent = ask.endswith("_step") and not any(x.kind == "guard" and x.by == "player" for x in f2.facts)
            plain = {"advance_step": ("closer", toward), "withdraw_step": ("back", "")}.get(ask, (ask, toward))
            if out.kind == "round" and z != f0.get("player").zone_id and ((z, *plain) if spent else (z, ask, toward)) not in listed:
                missing.append((c["id"], ask, toward, z, spent, sorted(listed)))
            if ask == "closer" and toward != bf.closest(f0, f0.get("player"), f0.enemies()).id and z != f0.get("player").zone_id:
                named_far += 1
finally:
    combat.RULES[KEY] = held_key
check(f"every place an ask takes the fighter is listed under that ask, closing on a foe by name included ({named_far} rounds closed on one "
      f"not the closest), and nothing twice", not missing and named_far > 0 and not twice, (missing[:3], twice[:3]))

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


def entry(g, z):
    return next((n for n in g["near"] if n["zone"] == z), None)


# two asks reach one place, and only one draws blows: one entry, both asks, each with its own parting
RISE = field({"a": ("a mill yard", []), "r": ("a rocky rise", ["elevated", "open"])}, [("a", "r", ["open"])], "a")
p, e1 = M._man("player", "player", hold=0), M._man("e1", "enemy")
f = fight_of([at(p, "a"), at(e1, "a")], RISE)
bf.engage(f, e1, p)
g = G.ground(f, "player", ahead_of(f))
r = entry(g, "r")
check("a place two asks reach is one entry with both: falling back draws the blow, taking the high ground does not",
      r is not None and [(x["ask"], x["parting"], x["cost"]) for x in r["reach"] if x["ask"] in ("back", "high_ground")]
      == [("back", ["e1"], "action"), ("high_ground", [], "action")] and len([n for n in g["near"] if n["zone"] == "r"]) == 1, g["near"])
check("...with its way and words beside the ids, and a silent tag (open) given nothing", r["way"] == "step" and r["way_label"] == "A step"
      and r["gives"] == [{"tag": "elevated", "label": "High ground"}] and r["name"] == "a rocky rise"
      and [x["ask_label"] for x in r["reach"]][:2] == [LAB["ask_labels"]["back"], LAB["ask_labels"]["high_ground"]]
      and r["reach"][0]["cost_label"] == "uses action", r)
for ask, want in (("back", ["e1"]), ("high_ground", [])):
    g2 = copy.deepcopy(f)
    streams.begin(815, 9, ask)
    combat.act_move(g2, g2.get("player"), ask, None)
    check(f"...played: '{ask}' reaches the rise and draws {want or 'no blow'}", g2.get("player").zone_id == "r"
          and sorted(h["att"] for h in g2.hits if h["label"] == "cuts at the retreating") == want, g2.hits)

# the kind of way, one per kind, as hard() reads it
WAYS = field({"a": ("a", []), "c": ("c", []), "j": ("j", []), "d": ("d", []), "h": ("h", ["difficult"])},
             [("a", "c", ["climb"]), ("a", "j", ["jump"]), ("a", "d", ["difficult"]), ("a", "h", ["open"])], "a")
check("each kind of way is named as hard() reads it: a climb, a jump, hard going on the way or in the place it leads to, a step",
      [WAYS.crossing("a", z) for z in "cjdh"] == ["climb", "jump", "difficult", "difficult"] and WAYS.crossing("c", "a") == "climb"
      and RISE.crossing("a", "r") == "step" and all(WAYS.hard("a", z) == (WAYS.crossing("a", z) != "step") for z in "cjdh"), "")
combat.RULES[KEY] = True
try:
    p = M._man("player", "player")
    f = fight_of([at(p, "a"), at(M._man("e1", "enemy"), "h")], WAYS)
    g = G.ground(f, "player", ahead_of(f))
    check("...and Near says it in data's words, each place with the zone ask when the key is on",
          [(n["zone"], n["way_label"]) for n in g["near"]] == [("c", "Climb"), ("j", "Jump"), ("d", "Hard going"), ("h", "Hard going")]
          and all(any(x["ask"] == "zone" for x in n["reach"]) for n in g["near"]), [(n["zone"], n["way_label"]) for n in g["near"]])
finally:
    combat.RULES[KEY] = held_key

# what a place gives is the rules' answer now
GIVES = field({"a": ("a", []), "k": ("a thicket", ["concealed"]), "m": ("a meadow", ["open"]), "w": ("a wall", [])},
              [("a", "k", ["open"]), ("a", "m", ["open"]), ("a", "w", ["open"])], "a")
combat.RULES[KEY] = True
try:
    p = M._man("player", "player")
    f = fight_of([at(p, "a"), at(M._man("e1", "enemy"), "a")], GIVES)
    gv = lambda: {n["zone"]: [x["tag"] for x in n["gives"]] for n in G.ground(f, "player", ahead_of(f))["near"]}
    before = gv()
    fx.put_ground(f, "k", "reveal", {"until": f.round + 2})
    fx.put_ground(f, "m", "overgrowth", {"until": f.round + 2})
    fx.put_ground(f, "w", "earthen_barricade", {"until": f.round + 2})
    now = gv()
    check("a hidden place lit up is hidden no more; Overgrowth hides a meadow; a Barricade is cover; open is never given",
          before == {"k": ["concealed"], "m": [], "w": []} and now == {"k": [], "m": ["concealed"], "w": ["cover"]}, (before, now))
finally:
    combat.RULES[KEY] = held_key

# ---- the turn as it will begin
c = next(x for x in cases if x["field"] == "open2" and x["setup"] == "frost1" and x["act"] == "closer")
f0, _a, g = ground_of(c)
live = G.ground(f0, "player")
check("frostweld wearing off at the turn's start: read now it cannot move, on the turn ahead it can, and the start is sure",
      live["here"]["cannot_move"] == "frozen" and g["here"]["cannot_move"] == "" and g["here"]["reach"] and g["start"] == {"played": True, "sure": True},
      (live["here"], g["here"]))
for setup, now_at, will in (("shadow_home", "a", "r"), ("shadow_away", "r", "a")):
    c = next(x for x in cases if x["setup"] == setup)
    f0, _a, g = ground_of(c)
    check(f"a shadow's pull ({setup}): Here is where the turn begins, with where the fighter stands now and the shadow as the cause, "
          "and Near is listed from there", (g["here"]["zone"], g["here"].get("from"), g["here"].get("cause")) == (will, now_at, "shadow")
          and all(n["zone"] in f0.battlefield.adjacent(will) for n in g["near"]) and "from" not in G.ground(f0, "player")["here"], g["here"])
c = {"id": "x", "field": "open2", "setup": "engaged", "act": "closer", "seed": 3}
f0, _ = M.build(c)
fx.put_status(f0.get("player"), "stunned", 2)
begin(c)
g = G.ground(f0, "player", M.service(die(c)).turn_ahead(f0, "player"))
f2b, _p = M.build(c)
fx.put_status(f2b.get("player"), "stunned", 2)
begin(c)
M.service(die(c)).round(f2b, RoundIntent(kind="move", move="back", words="I move"))
lost_fact = [x.why for x in f2b.facts if x.kind == "turn_lost"]
check("a turn lost at its start: nothing listed, and Here says why, as the round's own fact does", g["near"] == [] and g["here"]["reach"] == []
      and g["here"]["cannot_move"] == "stunned" and lost_fact == ["stunned"], (g["here"], lost_fact))
f0, _ = M.build(c)
bolt = combat.Move(id="bolt", name="Gathered Bolt", effect="damage", tier="heavy", reach="ranged", resource="mana")
f0.get("player").charging = {"move": bolt.model_dump(), "target": "e1", "round": f0.round - 1, "left": 1}
begin(c)
g = G.ground(f0, "player", M.service(die(c)).turn_ahead(f0, "player"))
check("a turn start the die decides (a gathered spell going off, its blow rolled) is marked unsure, and the turn is the spell's",
      g["start"] == {"played": True, "sure": False} and g["here"]["cannot_move"] == "charged" and g["near"] == [], (g["start"], g["here"]))
f0, _ = M.build(c)
fx.put_status(f0.get("player"), "frostwelded", 1)
begin(c)
check("...and one whose change is the die's no business (frost wearing off) is sure",
      G.ground(f0, "player", M.service(die(c)).turn_ahead(f0, "player"))["start"]["sure"] is True)
f0, _ = M.build(c)
f0.get("player").counters["acting_again"] = 1
fx.put_status(f0.get("player"), "frostwelded", 1)
begin(c)
g = G.ground(f0, "player", M.service(die(c)).turn_ahead(f0, "player"))
check("a movement already used this turn: no start is played, so the frost holds", g["start"]["played"] is False and g["here"]["cannot_move"] == "frozen", g["here"])

# ---- {} for whoever has no ground of its own
c = {"id": "x", "field": "three", "setup": "engaged", "act": "closer", "seed": 0}
f0, _ = M.build(c)
check("a foe's id gives {}, and so does an id not in the fight", G.ground(f0, "e1", ahead_of(f0, "e1")) == {} and G.ground(f0, "nobody") == {})
f0.get("player").hp = 0
check("a fallen fighter gives {}", G.ground(f0, "player") == {} and G.ground(f0, "player", ahead_of(f0)) == {})
f0, _ = M.build(c)
f0.get("player").fled = True
check("...and one fled", G.ground(f0, "player") == {})
f0, _ = M.build(c)
f0.set_over("victory")
g = G.ground(f0, "player", ahead_of(f0))
check("a fight that is over is read as it stands", g["here"]["zone"] == "a" and g["start"] == {"played": False, "sure": True}, g.get("start"))

# ---- Coming: each stored wind-up as the rule reads it on the turn ahead, and whether any ask makes it miss
OGRE = field({"f": ("the ford", []), "k": ("the bank", ["cover"])}, [("f", "k", ["open"])], "f")


def ogre(slow=False):
    p = M._man("player", "player", pace="slow" if slow else "normal", hold=0)
    h1, o = M._man("h1", "ally", hold=0), M._man("o1", "enemy", rank="elite")
    f = fight_of([p, h1, o], OGRE)
    at(p, "f"), at(h1, "f"), at(o, "f")
    bf.engage(f, o, p)
    o.winding = {"target": "player", "round": f.round - 1}
    return f


def resolved(f, wid="o1"):
    g = copy.deepcopy(f)
    g.record = True
    n0 = g.fact_seq
    streams.begin(815, 77, "coming")
    combat.resolve_telegraph(g, g.get(wid), random.Random(1))
    x = next(x for x in g.facts if x.n > n0 and x.kind == "winding")
    return x.result, x.why, x.on


def said(e):
    return {"landed": ("landed", "", e["taker"]), "taken": ("taken", "", e["taker"]), "moved": ("missed", "moved", e["taker"]),
            "out_of_reach": ("missed", "out_of_reach", e["taker"]), "gone": ("missed", "gone", e["meant"])}[e["now"]]


f = ogre()
g = G.ground(f, "player", ahead_of(f))
e = g["coming"][0] if g["coming"] else {}
check("a wind-up at the fighter: by, meant, taker, cover, the round it lands, what it does if nothing changes, and that it is the fighter's",
      (e.get("by"), e.get("meant"), e.get("taker"), e.get("cover"), e.get("lands_round"), e.get("now"), e.get("mine")) == ("o1", "player", "player", "", f.round, "landed", True)
      and resolved(f) == said(e) and "tied" not in e and "dodge" not in e, g["coming"])
esc = {(z, r["ask"]) for z, r in items(g) if "o1" in r["escapes"]}
check("...falling back to the bank escapes it; it is escapable", ("k", "back") in esc and e["escapable"] is True, sorted(esc))
for z, r in items(g):
    g2 = combat.tried(f, "player", r["ask"], r["toward"], z, random.Random(1))
    check(f"...and the round's own resolution after '{r['ask']}' to {z} misses it exactly when escapes says so",
          (resolved(g2)[0] == "missed") == ("o1" in r["escapes"]), (r, resolved(g2)))
f = ogre(slow=True)
g = G.ground(f, "player", ahead_of(f))
e = g["coming"][0]
back = next((r for z, r in items(g) if r["ask"] == "back"), None)
check("a slow taker: falling back to the bank still makes it miss (out of reach, whatever the pace), as the round resolves it",
      back is not None and "o1" in back["escapes"] and resolved(combat.tried(f, "player", "back", "", "k", random.Random(1)))[:2] == ("missed", "out_of_reach"), back)
f = ogre(slow=True)
f.battlefield = field({"f": ("the ford", [])}, [], "f")
g = G.ground(f, "player", ahead_of(f))
e = g["coming"][0]
check("slow, with nowhere to go: falling back opens distance but cannot dodge, so nothing this round makes it miss: escapable is False",
      e["mine"] and e["escapable"] is False and items(g) and not any(r["escapes"] for _, r in items(g)), (e, items(g)))
f = ogre()
f.battlefield = field({"f": ("the ford", [])}, [], "f")
g = G.ground(f, "player", ahead_of(f))
check("...and not slow, opening distance in place makes it miss: escapable is True (the step back, costing the action here, is that "
      "same fall back and is not listed again)", g["coming"][0]["escapable"] is True
      and [r["ask"] for _, r in items(g) if "o1" in r["escapes"]] == ["back"], items(g))
f = ogre()
f.get("h1").covering = "player"
g = G.ground(f, "player", ahead_of(f))
e = g["coming"][0]
check("a cover standing now lapses at its holder's turn, before the blow: the blow lands on the fighter unless the holder covers again, "
      "and should it, the cover takes it (as it would were the blow resolved now)",
      (e["meant"], e["taker"], e["now"], e["cover"], e["cover_lapses"], e["renews"], e["if_renewed"], e["mine"])
      == ("player", "player", "landed", "h1", True, "h1", {"taker": "h1", "now": "taken"}, True)
      and resolved(f) == ("taken", "", "h1") and combat.covers_lapsing(f, "o1") == ("h1",), e)
gh = G.ground(f, "h1", ahead_of(f, "h1"))
check("...but on the cover's own turn ahead its guard has lapsed (a guard lasts until its own next turn): the blow is the player's again",
      gh["coming"][0]["taker"] == "player" and gh["coming"][0]["mine"] is False, gh["coming"])
f = ogre()
second = M._man("o2", "enemy", rank="elite")
f.fighters.append(at(second, "f"))
bf.engage(f, second, f.get("h1"))
second.winding = {"target": "h1", "round": f.round - 1}
mine = G.ground(f, "player", ahead_of(f))["coming"]
check("every wind-up is listed; one at another is not this fighter's and is not played out for it",
      [(x["by"], x["meant"], x["mine"], x["escapable"]) for x in mine][1] == ("o2", "h1", False, None) and all(resolved(f, x["by"]) == said(x) for x in mine), mine)
f = ogre()
f.get("o1").winding = {}
check("a fighter that winds nothing up adds nothing", G.ground(f, "player", ahead_of(f))["coming"] == [])
f = ogre()
f.get("player").hp = 1
f.get("o1").weapon_damage = 400
fell, would = [], []
for seed in range(1, 40):
    a = ahead_of(f, seed=seed)
    g = G.ground(f, "player", a)
    for z, r in items(g):
        t = combat.tried(a.fight, "player", r["ask"], r["toward"], z, a.die)
        if not t.get("player").alive:
            fell.append(r["escapes"])
            would.append(combat.wind_up(t, "o1").now)
check(f"an ask the copy's fighter does not survive is no escape (its blow finds no one there: 'gone', and the parting blow's die is "
      f"not the round's; {len(fell)} such asks)", fell and all(x == [] for x in fell) and set(would) == {"gone"}, (fell[:3], would[:3]))

# the cover renewed or not, played through the round on a ground and foe of their own: a bridge, a troll, a hired fighter whose
# Shield Wall covers the player again when the player is hurt (techniques._guard)
BRIDGE = field({"b": ("a rope bridge", ["narrow"]), "s": ("the stream bank", [])}, [("b", "s", ["open"])], "b")


def bridge(hurt):
    p = M._man("player", "player", hold=0)
    fen, troll = M._man("fen", "ally"), M._man("t1", "enemy", rank="elite")
    fen.name, troll.name, fen.ally_role = "Fenette", "troll", "fighter"
    f = fight_of([p, fen, troll], BRIDGE)
    for x in (p, fen, troll):
        at(x, "b")
    bf.engage(f, troll, p)
    troll.winding = {"target": "player", "round": f.round - 1}
    fen.covering = "player"
    if hurt:
        p.hp = p.max_hp * 0.3
    return f


for hurt in (False, True):
    f = bridge(hurt)
    e = G.ground(f, "player", ahead_of(f))["coming"][0]
    streams.begin(815, 31, f"bridge:{hurt}")
    M.service(random.Random(31)).round(f, RoundIntent(kind="defend", words="I brace"))
    x = next(x for x in f.facts if x.kind == "winding" and x.by == "t1")
    again = renewed(f, e["renews"])
    check(f"the bridge, {'the player hurt: Fenette covers again and takes the blow, as if_renewed said' if hurt else 'Fenette does not cover again: the blow lands on the player, as Coming said'}",
          again is hurt and e["cover_lapses"] and (x.result, x.why, x.on) == outcome(e, e["if_renewed"] if hurt else None), (e, x, again))

# a wind-up that ends during a played ask: a step's escapes are read with a guard after the step (the reviewer's stunning blow
# would be the copy's die), and a wind-up gone by then is no escape and breaks nothing
BANK = field({"m": ("a muddy shallows", []), "w": ("a willow bank", ["cover"])}, [("m", "w", ["open"])], "m")


def shallows():
    p, hag = M._man("player", "player", hold=0), M._man("hag", "enemy", rank="elite")
    p.legendary = {"thunderous": 100}
    f = fight_of([at(p, "w"), at(hag, "m")], BANK)
    hag.winding = {"target": "player", "round": f.round - 1}
    return f


errs, stepped_esc = [], []
for seed in range(1, 31):
    f = shallows()
    a = ahead_of(f, seed=seed)
    try:
        g = G.ground(f, "player", a)
    except Exception as ex:
        errs.append((seed, repr(ex)))
        continue
    t = combat.tried(a.fight, "player", "advance_step", "hag", "m", a.die)
    guard = combat.wind_up(t, "hag")
    step = next((r for n in g["near"] for r in n["reach"] if r["ask"] == "advance_step"), None)
    stepped_esc.append(step is not None and step["escapes"] == (["hag"] if guard and guard.now in ("moved", "out_of_reach") else [])
                       and any(x.kind == "guard" and x.by == "player" for x in t.facts))
check("a fighter whose blow can stun steps toward a winder: Ground reads, over 30 dice, and the step's escapes are the reading with a "
      "guard after the step", not errs and all(stepped_esc), (errs[:2], stepped_esc))
real_move = combat.act_move


def move_and_clear(c, f, how, target, zone=""):
    real_move(c, f, how, target, zone=zone)
    for x in c.fighters:
        x.winding = {}                                   # the winder knocked out of it during the ask (any cause)


combat.act_move = move_and_clear
try:
    f = ogre()
    g = G.ground(f, "player", ahead_of(f))
finally:
    combat.act_move = real_move
moves = [r for _, r in items(g) if r["ask"] in ("closer", "back", "high_ground")]
check("a wind-up gone during a played ask is no escape, and Ground still reads (Coming keeps the wind-up as it stands now)",
      moves and all(r["escapes"] == [] for r in moves) and g["coming"][0]["by"] == "o1", (moves, g["coming"]))

# ---- pure: the fight, the fight's die, the game's streams and the global die are as they were
alike, n = [], 0
for c in cases:
    f, _p = M.build(c)
    begin(c)
    svc = M.service(die(c))
    dump, held_streams, gstate, dstate = f.model_dump_json(), streams.snapshot(), random.getstate(), svc.dice.getstate()
    for fid in [x.id for x in f.fighters]:
        for key in (False, True):
            combat.RULES[KEY] = key
            G.ground(f, fid, svc.turn_ahead(f, fid))
            G.ground(f, fid)
            n += 1
    combat.RULES[KEY] = held_key
    if f.model_dump_json() != dump or streams.snapshot() != held_streams or random.getstate() != gstate or svc.dice.getstate() != dstate:
        alike.append(c["id"])
check(f"ground() changes nothing: the fight, its die, the streams and the global die as they were after {n} reads over the fixture "
      "(steps and wind-ups played on copies)", not alike and n > 1000, alike[:3])
f = ogre()
before = f.model_dump_json()
G.ground(f, "player", ahead_of(f))
check("...a stored wind-up is not resolved or cleared by being read", f.model_dump_json() == before and f.get("o1").winding)

# ---- the two predicates the damage path calls, and what they changed
check("the flanked counter is live this round and the last, and not before, and not when never set", all(
    combat.flanked_now(types.SimpleNamespace(round=r), types.SimpleNamespace(counters=cn)) == want
    for r, cn, want in ((5, {}, False), (5, {"flanked": 5}, True), (5, {"flanked": 4}, True), (5, {"flanked": 3}, False), (5, {"flanked": 0}, False))), "")
es = [M._man(f"e{i}", "enemy") for i in (1, 2)]
for x in es:
    x.family, x.behaviors = "pack_hunter", {"flank": 15}
f = fight_of([M._man("player", "player")] + es, None)
p = f.get("player")
mult, why = behaviors.attack_mult(f, es[0], p)
check("the pack's bonus is one predicate the damage path calls: with company it is the figure and attack_mult applies exactly it",
      behaviors.pack_bonus(f, es[0]) == 15 and abs(mult - 1.15) < 1e-12 and why == ["presses in with the rest"], (mult, why))
es[1].hp = 0
check("...alone it is nothing, and attack_mult gives nothing for it", behaviors.pack_bonus(f, es[0]) == 0 and behaviors.attack_mult(f, es[0], p) == (1.0, []))
es[1].hp = es[1].max_hp
es[0].boss = {"phase": 1, "fell": False}      # a set-piece boss, past its bloodied turn
check("...a boss never has it, and a fighter with no family never has it", behaviors.pack_bonus(f, es[0]) == 0
      and behaviors.pack_bonus(f, M._man("x", "enemy")) == 0 and behaviors.attack_mult(f, es[0], p) == (1.0, []))

# ---- pane_data: the acting fighter's ground and marks, through a real scene with two characters
from scenes import combat_scene as cs                               # noqa: E402

game = simlib.campaign("ground_815", cls="warrior", seed=815, location="south_fields")
ws = game.scene
ws.enter("south_fields")
c1 = ws.player.character
c2, _ = simlib.make_character("mage", random.Random(5))
c2.id, c2.name = "p2", "Second"
svc = cs.service_of(ws, random.Random(11))
svc.characters = [c1, c2]
wolf = ws.world.bestiary["wolf"]
foes = [combat.fighter_from_creature(wolf, 1, "normal", "e1", "wolf 1", "near"), combat.fighter_from_creature(wolf, 1, "normal", "e2", "wolf 2", "near")]
RIVER = field({"a": ("a mill yard", []), "c": ("a stack of barrels", ["cover", "narrow"])}, [("a", "c", ["open"])], "a")
fight, _ = svc.begin(FightSpec(creature=wolf, enemies=foes, battlefield=RIVER, place="the test ground"))
sc = cs.CombatScene(ws, fight, wolf.name)
cs.service_of = lambda held_ws, dice=None: svc
ws.combat = sc
for x, z in (("player", "a"), ("p2", "c"), ("e1", "a"), ("e2", "a")):
    at(fight.get(x), z)
mine = sc.pane_data()
mh = mine.get("ground", {}).get("here", {})
check("the acting fighter's Here, written out by hand: the mill yard, no one of its side there, the wolves loose and on no one, leaving "
      "free behind its own line; close on either wolf, fall back behind the line, or step back with the action",
      ({k: mh.get(k) for k in ("zone", "with", "on", "tied", "leaving")} == {"zone": "a", "with": [], "on": [], "tied": [], "leaving":
       {"on_me": [], "parting": [], "held_by": "", "step_free": True, "step_held_by": "player"}}
       and [(r["ask"], r["toward"], r["cost"], r["parting"]) for r in mh.get("reach", [])]
       == [("closer", "e1", "action", []), ("closer", "e2", "action", []), ("back", "", "action", []), ("withdraw_step", "", "free", [])]), mh)
from engine import ground_words as GW                               # noqa: E402  (f816) the pane's ground is these facts with their lines beside them


def kept(raw, shown):
    """(f816) Every fact of raw is in shown as it was: a dict by its keys (shown may hold more), a list item by item."""
    if isinstance(raw, dict):
        return isinstance(shown, dict) and all(k in shown and kept(v, shown[k]) for k, v in raw.items())
    if isinstance(raw, list):
        return isinstance(shown, list) and len(raw) == len(shown) and all(kept(a, b) for a, b in zip(raw, shown))
    return raw == shown


check("pane_data carries the acting fighter's ground, on the turn ahead with the fight's die", kept(G.ground(fight, "player", svc.turn_ahead(fight, "player")), mine.get("ground"))
      and mine["ground"] == GW.worded(G.ground(fight, "player", svc.turn_ahead(fight, "player")), fight.round)
      and mine["ground"]["here"]["zone"] == "a" and mine["ground"]["start"]["played"] is True, mine.get("ground", {}).get("here"))
other = copy.copy(sc)
other.ws = types.SimpleNamespace(acting="p2", player=ws.player)
theirs = other.pane_data()
check("...and a second character's pane carries that character's own ground", kept(G.ground(fight, "p2", svc.turn_ahead(fight, "p2")), theirs["ground"])
      and theirs["ground"]["here"]["zone"] == "c" and theirs["ground"] != mine["ground"], theirs["ground"].get("here"))
tg = theirs["ground"]
closers = [(r["toward"], r["cost"], r["cost_label"], r["parting"]) for r in tg["near"][0]["reach"] if r["ask"] == "closer"] if tg["near"] else []
check("...as written out by hand: alone behind the barrels, one way back to the mill yard, a step, giving nothing; closing on either wolf "
      "costs the action and draws no blow; nothing wound up; and the first, among the wolves with the key off, reaches no other place (its "
      "fall back is behind its own line)",
      ({k: tg["here"][k] for k in ("zone", "name", "with", "on", "tied", "cannot_move")}
       == {"zone": "c", "name": "a stack of barrels", "with": [], "on": [], "tied": [], "cannot_move": ""}
       and [(n["zone"], n["name"], n["way"], n["way_label"], n["gives"]) for n in tg["near"]] == [("a", "a mill yard", "step", "A step", [])]
       and closers == [("e1", "action", "uses action", []), ("e2", "action", "uses action", [])] and tg["coming"] == []
       and mine["ground"]["near"] == [] and [r["ask"] for r in mine["ground"]["here"]["reach"]][-2:] == ["back", "withdraw_step"]), (tg, mine["ground"]))
lost = copy.copy(sc)
lost.ws = types.SimpleNamespace(acting="nobody", player=ws.player)
rows = len(crashlog.SESSION)
empty = [lost.pane_data().get("ground") for _ in range(3)]
check("...and in a faulted fight (no fighter for the acting character) the ground is {} and the pane writes no crashlog row",
      empty == [{}, {}, {}] and len(crashlog.SESSION) == rows, (empty, crashlog.SESSION[rows:]))
real_ground = G.ground


def broken_ground(*a, **k):
    raise RuntimeError("a fault in Ground, forced by the test")


G.ground = broken_ground
try:
    rows = len(crashlog.SESSION)
    pane = sc.pane_data()
finally:
    G.ground = real_ground
kept = crashlog.SESSION[rows:]
check("a fault in Ground leaves the pane: ground {} for that render, the rest shown, the fault kept once as the game's own",
      pane["ground"] == {} and pane["enemies"] and pane["you"] and [x["where"] for x in kept] == ["fight pane ground"]
      and "forced by the test" in kept[0]["error"], (pane.get("ground"), kept))

pincer = combat.Move(id="pincer", name="Pincer Strike", effect="damage", tier="moderate", reach="melee", resource="stamina", shape="flank")
plain = combat.Move(id="cut", name="Cut", effect="damage", tier="light", reach="melee", resource="stamina")
foe = lambda pane, i=0: pane["enemies"][i]
for x in (fight.get("player"), fight.get("p2")):
    x.moves = [m for m in x.moves if m.shape != "flank"]
fight.get("e1").counters["flanked"] = fight.round
check("the flanked mark is absent when the fighter has no flank move, though the counter is live", "flanked" not in foe(sc.pane_data()))
fight.get("player").moves.append(plain)
check("...and when its moves are of other kinds", "flanked" not in foe(sc.pane_data()))
fight.get("player").moves.append(pincer)
m = foe(sc.pane_data())
check("...present with the move's name when it has one and the counter is live, on that foe alone",
      m.get("flanked") == ["Pincer Strike"] and "flanked" not in foe(sc.pane_data(), 1), (m.get("flanked"), foe(sc.pane_data(), 1).keys()))
check("...and the second character, with no such move, is shown none", "flanked" not in foe(other.pane_data()))
fight.get("e1").counters["flanked"] = fight.round - 2
check("...gone when the counter is stale", "flanked" not in foe(sc.pane_data()))
fight.get("e1").counters.pop("flanked")
check("...and when it was never set", "flanked" not in foe(sc.pane_data()))
for x in (fight.get("e1"), fight.get("e2")):
    x.family, x.behaviors = "", {}
check("the pack mark is absent for a foe with no family behaviour", all("pack" not in e for e in sc.pane_data()["enemies"]))
for x in (fight.get("e1"), fight.get("e2")):
    x.family, x.behaviors = "pack_hunter", {"flank": 15}
pane = sc.pane_data()
check("...present on each foe of a pack with company, carrying the bonus figure", [e.get("pack") for e in pane["enemies"]] == [{"percent": 15}, {"percent": 15}],
      [e.get("pack") for e in pane["enemies"]])
fight.get("e2").hp = 0
check("...gone when it stands alone", all("pack" not in e for e in sc.pane_data()["enemies"]))
fight.get("e2").hp = fight.get("e2").max_hp
fight.get("e1").boss = {"phase": 1, "fell": False}      # a set-piece boss, past its bloodied turn
check("...and for a boss", "pack" not in foe(sc.pane_data()) and "pack" in foe(sc.pane_data(), 1))

print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
