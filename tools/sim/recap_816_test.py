"""(f816) The fight pane's THIS ROUND (docs/design/42 row 2e): engine/facts.py recap() gives the lines of the round just decided, from the
fight's own record, and "the player's own action always has a line, a turn that came to nothing included".

Played over round_facts.py's grid of fights (every family, mechanic, status and boss kit; every kind of action in turn; some ended by
flight), for every round the acting fighter played:
- the recap is exactly the worded facts of the round just decided and of anything done since (a free action), in the order written;
  every line is the fact's own words, and is among the log's lines (the same words the terminal has); a blow keeps its hit id for the hover
  only while the hit is in the fight's hits, and no hit is told twice (a flurry is one line);
- the acting fighter has a line in every round the grid plays: f816 measured 11 of 579 without one and closed them (a crossing that
  carried its words in a bare log write; Call the Warden's restore).
- That is the grid's. The plays of the player the grid never reaches (PLAYS), each by a hand-built fight: (f817) row 2f gave each a fact
  by the acting fighter carrying the log's words exactly, so KNOWN, the list of those still without one, is empty and stays so.
Run: python tools/sim/recap_816_test.py"""
import collections
import random
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "tools" / "sim"))
import round_facts as RF                                            # noqa: E402
from engine import combat, facts                                     # noqa: E402

bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


RATCHET: list[tuple[str, str]] = []             # (kind, result) of an acting fighter's fact left with no words; the count may only fall
STASH, GAPS, FAULTS, NOTLOGGED, TOLD = {}, [], [], [], {"logged": 0, "rounds": 0, "blows": 0, "lines": 0}
real_snap, real_answer = RF.snap, RF.answer


def snap(f):
    STASH["f"] = f
    return real_snap(f)


def answer(before, after, new, actor):
    out = real_answer(before, after, new, actor)
    if not actor:
        return out
    f = STASH["f"]
    r = facts.decided(f)
    got = facts.recap(f)
    hits = {h["id"]: h for h in f.hits}
    want = [x.n for x in f.facts if x.round >= r and x.line and facts.shown(f, x)]     # (f817) not the opening's: its log is never printed
    TOLD["rounds"] += 1
    TOLD["lines"] += len(got)
    if [x["n"] for x in got] != want:
        FAULTS.append(("not the worded facts in order", r, [x["n"] for x in got][:8], want[:8]))
    seen = [x["hit"] for x in got if x["hit"]]
    if len(seen) != len(set(seen)):
        FAULTS.append(("a hit told twice", r, seen))
    by_n = {x.n: x for x in f.facts}
    for x in got:
        fact = by_n[x["n"]]
        if (x["kind"], x["by"], x["on"]) != (fact.kind, fact.by, fact.on):
            FAULTS.append(("kind, by or on differ from the fact's", x))
        if x["hit"]:
            TOLD["blows"] += 1
            if x["hit"] not in hits or fact.ref != x["hit"] or fact.kind != "blow":
                FAULTS.append(("a hit that is not the blow's", x))
        elif fact.kind == "blow" and fact.ref in hits:
            FAULTS.append(("a blow's hit lost", x))
        if x["line"] != fact.line:
            FAULTS.append(("a line that is not the fact's words", x))
    # the log holds what the last call wrote (services/fight.py round starts it afresh, a talk's too) and is not saved with the fight: so the
    # lines of the facts that call wrote (`new`) are in it, when the fight was not read back from its row since
    mine_now = {x.n for x in new}
    if f.log:
        TOLD["logged"] += 1
        lost = collections.Counter(x["line"] for x in got if x["n"] in mine_now) - collections.Counter(f.log)
        if lost:
            NOTLOGGED.append((r, dict(lost)))
    if not any(x["by"] == actor for x in got):
        mine = [(x.kind, x.result) for x in f.facts if x.round == r and x.by == actor]
        GAPS.append((mine, r))
    return out


RF.snap, RF.answer = snap, answer
sink = RF.run(list(range(RF.SHARDS)))
RF.snap, RF.answer = real_snap, real_answer
print(f"  {TOLD['rounds']} rounds played, {TOLD['lines']} recap lines ({TOLD['blows']} blows), {len(GAPS)} with no line for the acting fighter", file=sys.__stdout__)
check("the grid was played (rounds, blows and every kind of line met)", TOLD["rounds"] > 500 and TOLD["blows"] > 300, TOLD)
check("every round's recap is exactly its worded facts in order, each blow as its hit and each other line as its fact, no hit twice", not FAULTS, FAULTS[:4])
cases = [g for g in GAPS if not (set(g[0]) and all(k in RATCHET for k in g[0]))]
check(f"the acting fighter has a line in every round played, but for the {len(RATCHET)} the ratchet lists (it may only shrink)", not cases, cases[:4])
check(f"every line the last call wrote is in the fight's log (the same words the terminal has), over the {TOLD['logged']} rounds whose log is still there", not NOTLOGGED and TOLD["logged"] > 300, (TOLD["logged"], NOTLOGGED[:3]))
check("...the ratchet holds none now: f816 closed every gap the grid met, and an entry may only be taken out", RATCHET == [] and len(GAPS) == 0, (RATCHET, GAPS[:3]))

# ---- the round numbering, from the fight's own record
c = combat.Combat(fighters=[combat.Fighter(id="p", name="P", side="player", level=1, attrs={a: 10 for a in combat.ATTRIBUTES}, hp=10, max_hp=10),
                            combat.Fighter(id="e", name="E", side="enemy", level=1, attrs={a: 10 for a in combat.ATTRIBUTES}, hp=10, max_hp=10)])
c.record, c.round = True, 1
facts.write(c, "arrive", None, "e", "arrived")
check("at a fight's opening, before any round, the recap is empty (the facts of the round begun are not the round decided)",
      facts.decided(c) == 0 and facts.recap(c) == [], facts.recap(c))
facts.write(c, "guard", "p", None, "defend", line="P defends")
c.round = 2
facts.write(c, "guard", "e", None, "defend", line="E defends")          # a fact of the round begun: not yet told
check("after round 1 finished (the counter on 2) the round decided is 1, and a fact written since is a free action's, shown after it",
      [x["line"] for x in facts.recap(c, 1)] == ["P defends"] and facts.decided(c) == 1
      and [x["line"] for x in facts.recap(c)] == ["P defends", "E defends"], facts.recap(c))
c.round = 3
check("...a round with facts since is the one decided", [x["line"] for x in facts.recap(c)] == ["E defends"] and facts.decided(c) == 2)
c.set_over("victory")
check("a fight over reads the round it ended in (set_over's, before finish_round's one), a flight that never moved the counter too",
      facts.decided(c) == 3 and facts.recap(c) == [], (facts.decided(c), c.rounds_fought))
c2 = combat.Combat(fighters=c.fighters)
c2.record = False
facts.write(c2, "guard", "p", None, "defend", line="P defends")
check("a fight not recording blows has no recap, and writes none", c2.facts == [] and facts.recap(c2) == [])

# ---- a flurry is one line: the first strike's, with the one line fold left
d = combat.Combat(fighters=c.fighters)
d.record, d.round = True, 1
for i in (1, 2, 3):
    d.hits.append({"id": f"s-1-{i}", "tag": f"h{i}", "round": 1, "att": "P", "dfn": "E", "label": "strikes", "figure": f"({i} damage)", "outcome": "hit"})
    facts.write(d, "blow", "p", "e", "hit", what="strikes", ref=f"s-1-{i}", figures={"damage": float(i)}, line=f"P strikes E: {i} damage")
facts.fold(d, ["s-1-1", "s-1-2", "s-1-3"], "hit", "uses Flurry on", "P uses Flurry on E: 6 damage", 0, [])
d.hits[:] = [h for h in d.hits if h["id"] == "s-1-1"]
d.hits[0].update(label="uses Flurry on", figure="(6 damage)")
d.round = 2
rows = facts.recap(d)
check("a folded flurry is one line, the fact's words, with its hit for the hover", len(rows) == 1 and rows[0]["line"] == "P uses Flurry on E: 6 damage"
      and rows[0]["hit"] == "s-1-1", rows)
d.hits.clear()
check("a blow whose working has been let go keeps its words and loses only the hover", [(r["line"], r["hit"]) for r in facts.recap(d)]
      == [("P uses Flurry on E: 6 damage", "")], facts.recap(d))
# a talk or a movement on its own: the free action's fact (the round not yet decided) is shown beside the decided round's, the hits reset
facts.write(d, "talk", "p", "e", "success", what="intimidate", line="P talks E down")
d.hits.clear()
check("a free action after a decided round shows with that round's lines, in fact order, and the blows keep their words though their hits are gone",
      [r["line"] for r in facts.recap(d)] == ["P uses Flurry on E: 6 damage", "P talks E down"] and facts.decided(d) == 1, facts.recap(d))
check("...and asking for one round alone gives that round's", [r["line"] for r in facts.recap(d, 2)] == ["P talks E down"]
      and facts.recap(d, 1)[0]["line"].startswith("P uses"))

# ---- what the grid never reaches: the player's plays, each with the words the log holds for it (f817: each now its fact, by the player)
PLAYS = {"tangled": "player cannot attack: arms tangled in vines",
         "bladeward": "player cannot strike in melee under Bladeward",
         "held at the line": "player: held at the line by e2",
         "the opening taken": "player: behind the line, but there is an opening; slips past the line",
         "frozen feet on a crossing": "player: in another part of the field; crosses to the bank",
         "no way to a foe": "player: in another part of the field"}
KNOWN: dict = {}                                                # (f816) 6 plays with no fact; (f817) none: row 2f gave each its fact
CEILING = 0


def hand(extra=(), zones=None, edges=()):
    import move_rule_814 as M
    from engine import battlefield as bf
    F = bf.Battlefield(zones={z: bf.BattleZone(id=z, name=n, tags=t) for z, (n, t) in (zones or {"a": ("the yard", [])}).items()},
                       edges=[bf.BattleEdge(a=a, b=b, tags=t) for a, b, t in edges], start="a")
    p, e1 = M._man("player", "player", hold=0), M._man("e1", "enemy")
    people = [p, e1, *extra]
    f = combat.Combat(fighters=people)
    f.battlefield, f.round = F, 3
    f.record = True
    for x in people:
        x.zone_id, x.row, x.move_round = "a", "front", 0
    return f, p, e1


def play_known(name):
    import move_rule_814 as M
    from engine import effects as fx, streams
    two = {"zones": {"a": ("the yard", []), "b": ("the bank", [])}, "edges": [("a", "b", ["open"])]}
    if name == "tangled":
        f, p, e1 = hand()
        fx.put_status(p, "tangled", 3)
    elif name == "bladeward":
        f, p, e1 = hand()
        p.legendary["bladeward"] = 1
    elif name == "held at the line":
        f, p, e1 = hand([M._man("e2", "enemy", hold=1)])
        e1.row = "back"
    elif name == "the opening taken":
        f, p, e1 = hand([M._man("e2", "enemy", hold=1), M._man("a1", "ally", hold=0)])
        e1.row = "back"
    elif name == "frozen feet on a crossing":
        f, p, e1 = hand(**two)
        e1.zone_id = "b"
        fx.put_status(p, "frostwelded", 3)
    else:
        f, p, e1 = hand(zones={"a": ("the yard", []), "b": ("the bank", []), "c": ("far", [])}, edges=[("a", "b", ["open"])])
        e1.zone_id = "c"
    streams.begin(816, 1, name)
    combat.act_attack(f, p, e1, random.Random(1))
    return f


for name, words in PLAYS.items():
    f = play_known(name)
    mine = [x for x in f.facts if x.by == "player" and x.line == words]
    shown = [r for r in facts.recap(f, f.round) if r["by"] == "player" and r["line"] == words]
    check(f"'{name}': the log says '{words}', a fact by the player carries exactly those words, and the recap shows them",
          words in f.log and len(mine) == 1 and len(shown) == 1, (f.log[-2:], [(x.kind, x.result, x.by, x.line) for x in f.facts]))
check("...and the list only shrinks", len(KNOWN) <= CEILING, len(KNOWN))

print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
