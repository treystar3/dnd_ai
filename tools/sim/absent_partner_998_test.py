"""(f998) A person was given "talking with the innkeeper" or "haggling over a pelt" without a look at who was in the room. A doing that
needs somebody who isn't there is drawn again; today's first draw stays as it was, and a caller that doesn't know the room keeps it.
Held here: made-up rooms and one real place, a visitor, an unknown room, the startup check.
Run: python tools/sim/absent_partner_998_test.py"""
import random
import sys
import types
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 998)
simlib.install(stub)
simlib.quiet_console()
from engine import clock, data_check, doings, routines

bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


def attempt(n, f):
    """A check that may not even run on a tree without the change."""
    try:
        ok, x = f()
    except (TypeError, AttributeError, KeyError) as e:
        ok, x = False, repr(e)
    check(n, ok, x)


# ---- what the game did before this, word for word: the draws the new ones are held against
def old_pick(role, period, rng, taken=(), person="", place_type=""):
    opts = doings.options(role, period, person, place_type)
    fresh = [e for e in opts if e["text"] not in taken] or [{"text": t} for t in doings.D["anyone"] if t not in taken] or opts
    return rng.choices(fresh, weights=[float(e.get("weight", 1)) for e in fresh])[0]["text"]


def old_doing_at(place_type, rng, taken=()):
    D = routines.R.get("doings") or {}
    opts = list(D.get(place_type) or D.get("default") or ["passing the time"])
    fresh = [o for o in opts if o not in taken] or opts
    return rng.choice(fresh)


def old_assign(seed, people, minutes, visiting, place_type):
    taken, out = set(), {}
    day, period = clock.day(minutes), clock.period(minutes)
    for n in sorted(people, key=lambda x: x.id):
        if n.role in doings.STILL:
            continue
        if n.id in visiting:
            new = old_doing_at(place_type, random.Random(f"{seed}:visit:{n.id}:{day}:{period}"), taken)
        else:
            new = old_pick(n.role, period, random.Random(f"{seed}:doing:{n.id}:{day}:{period}"), taken, n.id, place_type)
        taken.add(new)
        out[n.id] = new
    return out


# ---- some of the rows, held by the test itself, beside the table the game reads
NEEDS = {"haggling over a pelt": "other", "arguing with a farmer": "farmer", "shooing a child away": "nobody", "talking about the road": "other",
         "inspecting the watch": "guard", "asking the clerk for news": "guild_clerk", "talking shop with a contractor": "guild_contractor",
         "talking with the innkeeper": "innkeeper", "talking with the priest": "priest", "playing dice by the hearth": "other",
         "talking with a neighbour": "nobody", "minding a child": "nobody"}
TABLE = dict(doings.D.get("partners") or {})
check("the table is data in doings.yaml and says what these doings need", bool(TABLE) and all(TABLE.get(k) == v for k, v in NEEDS.items()),
      {k: TABLE.get(k) for k in NEEDS if TABLE.get(k) != NEEDS[k]})


def absent(text, others):
    need = {**NEEDS, **TABLE}.get(text)
    return bool(need) and (not others if need == "other" else need not in others)


# ---- made-up rooms of one to eight people, through assign
TRADES = sorted(r for r in doings.D["by_role"] if r not in doings.STILL)
PLACES = ["inn", "square", "temple", "guild", "shop", "village", "town", "fields"]
rng = random.Random(998)
rooms = 6000
people_seen = old_absent = 0
left_absent, moved_first, alone_busy = [], [], []
for k in range(rooms):
    place, minutes = rng.choice(PLACES), rng.randrange(0, 20 * clock.MINUTES_PER_DAY)
    size = 1 + k % 8
    if k % 10 == 9:
        size, roles = 6, ["farmer"] * 6
    else:
        roles = [rng.choice(TRADES) for _ in range(size)]
    visiting = {f"p{i}" for i in range(size) if rng.random() < .3}
    room = [types.SimpleNamespace(id=f"p{i}", role=r, activity="") for i, r in enumerate(roles)]
    doings.assign(types.SimpleNamespace(meta=types.SimpleNamespace(seed=k)), room, minutes, save=False, visiting=visiting, place_type=place)
    was = old_assign(k, room, minutes, visiting, place)
    differed = False
    for n in room:
        others = {x.role for x in room if x.id != n.id}
        people_seen += 1
        old_absent += absent(was[n.id], others)
        if absent(n.activity, others):
            left_absent.append((place, roles, n.role, n.activity))
            if size == 1:
                alone_busy.append(n.activity)
        if n.activity != was[n.id] and not differed:
            differed = True
            if not absent(was[n.id], others):
                moved_first.append((k, n.id, was[n.id], n.activity))
print(f"{rooms} made-up rooms, {people_seen} people: busy with someone absent, before {old_absent}, now {len(left_absent)}", file=sys.__stdout__)
check("in the made-up rooms the old draws did hand out doings with someone absent (the fault is there to be seen)", old_absent > 100, old_absent)
check("nobody is busy with somebody who isn't there", not left_absent, left_absent[:3])
check("...and somebody alone is busy with nobody", not alone_busy, alone_busy[:3])
check("the first person in a room to differ from before is one whose doing needed somebody absent", not moved_first, moved_first[:3])


# ---- a doing whose need is met, or a room that isn't known, draws exactly as before and leaves the generator where it did
def same(others):
    wrong, kept = [], 0
    for s in range(3000):
        r = random.Random(s)
        role, period = r.choice(TRADES), r.choice(sorted(clock.PERIOD_NAMES))
        taken = set(r.sample(doings.D["anyone"], r.randrange(3)))
        a, b = random.Random(f"s{s}"), random.Random(f"s{s}")
        old = old_pick(role, period, a, taken)
        if others is not None and absent(old, others):
            continue
        kept += 1
        new = doings.pick(role, period, b, taken, others=others)
        if (new, b.getstate()) != (old, a.getstate()):
            wrong.append((s, role, old, new))
        place = r.choice(PLACES)
        a, b = random.Random(f"v{s}"), random.Random(f"v{s}")
        old = old_doing_at(place, a, taken)
        if others is None or not absent(old, others):
            new = routines.doing_at(place, b, taken, others=others)
            if (new, b.getstate()) != (old, a.getstate()):
                wrong.append((s, place, old, new))
    return kept > 1500 and not wrong, (kept, wrong[:3])


attempt("with everybody a doing needs in the room, the draw and the generator are as before", lambda: same(set(TRADES)))
attempt("a room that is not known keeps the old draw and the generator", lambda: same(None))


# ---- a visitor
def visitor():
    alone = {routines.doing_at("inn", random.Random(s), others=set()) for s in range(400)}
    with_host = {routines.doing_at("inn", random.Random(s), others={"innkeeper"}) for s in range(400)}
    return (not any(absent(t, set()) for t in alone) and "talking with the innkeeper" in with_host, (alone, with_host))


attempt("a visitor talks with the innkeeper only where there is one", visitor)


def spent():
    taken = set(routines.R["doings"]["inn"])
    got = {routines.doing_at("inn", random.Random(s), taken, others=set()) for s in range(400)}
    # a first draw that needs nobody absent stands though taken, as before; one that does is drawn from the default list
    stands = {t for t in routines.R["doings"]["inn"] if not absent(t, set())}
    return (got & set(routines.R["doings"]["default"]) and got <= stands | set(routines.R["doings"]["default"])
            and not any(absent(t, set()) for t in got), got)


attempt("a visitor whose place's list is spent draws from the default list instead of a partner who isn't there", spent)

# ---- one real place
game = simlib.campaign("absent_partner_998", minutes=300, location="guild_house")
ws = game.scene
ws.enter("parth")
here = list(ws.present)
visiting, kind = set(ws._routine_here), ws.world.places["parth"].type
real_left, real_old = [], 0
for t in range(0, 30 * clock.MINUTES_PER_DAY, 97):
    doings.assign(ws.store, here, t, save=False, visiting=visiting, place_type=kind)
    was = old_assign(ws.store.meta.seed, here, t, visiting, kind)
    for n in here:
        if n.id not in was:
            continue
        others = {x.role for x in here if x.id != n.id}
        real_old += absent(was[n.id], others)
        if absent(n.activity, others):
            real_left.append((n.role, n.activity))
check("in Parth, over thirty days, the old draws did and these don't", len(here) >= 5 and real_old > 0 and not real_left,
      (len(here), real_old, real_left[:3]))
game.close()

# ---- the startup check
roles = {r["id"] for r in data_check._load("data/world/roles.yaml")}
kinds = {p.get("type", "") for p in data_check._load("data/world/places.yaml")} | {"road", "dungeon", "home"}
periods = set(clock.PERIOD_NAMES)
check("the data as it stands passes the startup check", data_check.check() == [], data_check.check()[:3])


def refused(table, word):
    keep = doings.D.get("partners")
    doings.D["partners"] = table
    try:
        got = doings.problems(roles, periods, kinds)
    finally:
        doings.D["partners"] = keep
    return any("partners" in p and word in p for p in got), got[:3]


attempt("a row naming a doing that is in neither file is refused", lambda: refused({**TABLE, "juggling eels": "other"}, "juggling eels"))
attempt("a value that is no trade is refused", lambda: refused({**TABLE, "giving orders": "wizardling"}, "wizardling"))
attempt("a table that is not a table is refused", lambda: refused(["giving orders"], "table"))

print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
