"""A posting's kind and what it asks agree (f918, doc 84 C1): the owner's board posted "Bounty: the draft horse of the south fields", a
passive farm animal, and its reason asked for it to be found and returned while only beating it could finish the job.
Held here: a bounty is never on a creature that avoids people (none left, none posted); and the stakes request tells the model, for each
posting, what finishes it, from guild.yaml finishes.
Run: python tools/sim/bounty_kind_918_test.py"""
import random, sys, types
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 3)
simlib.install(stub)
simlib.quiet_console()
from world.loader import load_world
from engine import quests, stakes, encounters

bad = []
def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok: bad.append(n)

world = load_world()
place = next(p for p in world.places.values() if p.danger and p.type != "road")
passive = [c.id for c in world.bestiary.values() if c.temperament == "passive"]
fierce = [c.id for c in world.bestiary.values() if c.temperament != "passive"]
check("the bestiary has passive and other creatures to try", len(passive) >= 2 and len(fierce) >= 2)

def bounty_on(roster):
    real = encounters.ensure_roster
    encounters.ensure_roster = lambda store, w, pid: roster
    try:
        return quests._bounty(world, None, [place], 0, random.Random(3))
    finally:
        encounters.ensure_roster = real

check("a roster of only passive creatures gives no bounty", bounty_on(passive[:3]) is None)
check("an empty roster still gives none", bounty_on([]) is None)
# the passive warhorse has the higher level ceiling, so the old max-by-ceiling pick took it over the level 1 jackal
check("the warhorse is passive with the higher ceiling", world.bestiary["warhorse"].temperament == "passive" and world.bestiary["warhorse"].levels[1] > world.bestiary["jackal"].levels[1])
q = bounty_on(["warhorse", "jackal"])
check("a mixed roster gives a bounty on the creature that does not avoid people", q and q["creature"] == "jackal", q and q["creature"])

# the stakes request carries each posting's finishing line
asked = []
def answer(u, k):
    asked.append(u)
    ids = [l.split(":")[0].strip() for l in u.split("POSTINGS:")[1].strip().splitlines()]
    return {"postings": [{"id": i, "reason": "r", "result": "x"} for i in ids]}
stub.a_BoardStakes = answer
who = types.SimpleNamespace(id="npc1", name="Orla", role="watch_captain")
stakes.issuer_for = lambda *a, **k: who
ws = simlib.campaign("bounty_kind_918_test", seed=4, location="guild_house").scene
posts = [{"id": f"p{i}", "kind": k, "letter": "F", "title": f"T {k}", "issuer": "guild"} for i, k in enumerate(["bounty", "gather", "hunt", "materials"])]
stakes.plan(ws, "guild_house", posts)
lines = (asked[0].split("POSTINGS:")[1].strip().splitlines()) if asked else []
check("the request was made", len(lines) == len(posts), lines)
for q, line in zip(posts, lines):
    want = stakes.G["finishes"][q["kind"]]
    check(f"the {q['kind']} posting is told what finishes it", want in line, line)
check("the bounty's line names beaten, killed or taken alive", "taken alive" in lines[0] if lines else False)
from engine import data_check
G = stakes.G
check("the shipped finishing lines pass the data check", not data_check.finishes_problems(), data_check.finishes_problems())
check("a line for a kind that does not exist fails the data check", data_check.finishes_problems({**G, "finishes": {**G["finishes"], "nonesuch": "x"}}))
check("an asked kind with no line fails the data check", data_check.finishes_problems({**G, "finishes": {k: v for k, v in G["finishes"].items() if k != "bounty"}}))
check("every kind the board asks about has a line", all(k in G["finishes"] for k in G["issuers"]))
sys.exit(1 if bad else 0)
