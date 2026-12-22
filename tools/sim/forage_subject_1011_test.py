"""(f1011) A forage is ruled on by what it names, in whichever field the reader named it. The reader answers "I gather some dry wood for
the fire" with {"kind": "forage", "item": "dry wood"}; the subject was looked for only in `seek`, so yarrow and silverleaf were gathered.
Held here, through the real turn: a subject foraging has no rule for, in `item` or in `seek`, is ruled and no herb enters the pack; a
named herb is looked for first; a forage that names nothing gathers as before.
Run: python tools/sim/forage_subject_1011_test.py"""
import re
import sys
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 8)
simlib.install(stub)
simlib.quiet_console()
import config
config.AUDIT_ENABLED = False                          # the reading is the plan the test hands over
from engine import inventory as inv

bad = []
def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok: bad.append(n)


ASKED, TOLD = [], []


def ruling(u, k):
    m = re.search(r"THE PLAYER TRIES: (.*)", u)
    ASKED.append(m.group(1).strip() if m else "")
    return {"sense": "no", "why": "not here", "answer": "There is none of that to be had here."}


stub.a_ActRuling = ruling
g = simlib.campaign("forage_subject_1011", seed=8, location="blackpine_forest")
ws = g.scene
ws.maybe_encounter = lambda *a, **k: False
ws.enter("blackpine_forest")
narrate = ws.narrate


def noting(event, text="", *a, **k):
    TOLD.append(event)
    return narrate(event, text, *a, **k)


ws.narrate = noting
ws.rng.random = lambda: 0.0                           # every try of a forage takes the first herb on its list


def herbs() -> dict:
    out: dict = {}
    for i in ws.player_of(ws.acting).character.inventory:
        if i.good in inv.GOODS and inv.GOODS[i.good].grows_in:
            out[i.good] = out.get(i.good, 0) + i.quantity
    return out


def forage(said: str, **fields) -> tuple[list, dict]:
    """One line through the real turn: what the ruling was asked, and the herbs it added to the pack."""
    ASKED.clear(), TOLD.clear()
    stub.plan = [{"kind": "forage", "summary": said, **fields}]
    had = herbs()
    ws.turn(f"I {said}.")
    return list(ASKED), {k: n - had.get(k, 0) for k, n in herbs().items() if n > had.get(k, 0)}


for field, why in (("item", "for the fire"), ("seek", "for my bedding")):     # other words, so no kept ruling answers
    for subject in ("dry wood", "moss"):
        said = f"gather some {subject} {why}"
        asked, got = forage(said, **{field: subject})
        check(f"{subject!r} in {field}: ruled on, no herb enters the pack", asked == [said] and not got, (asked, got))
    asked, got = forage("pick moonpetal", **{field: "moonpetal"})
    check(f"a herb named in {field} is looked for first", not asked and list(got) == ["moonpetal"], (asked, got))
asked, got = forage("forage")
check("a forage that names nothing gathers as before", not asked and list(got) == ["silverleaf"], (asked, got))

tool = next(iter(ws.player_of(ws.acting).character.equipment.values())).name
asked, got = forage(f"cut some herbs with my {tool}", item=tool)
check(f"a carried tool in item ({tool!r}) is no subject: gathers as before", not asked and bool(got), (asked, got))
asked, got = forage("pick the wild garlic", item="wild_garlic")
check("an id form finds the plant", not asked and list(got) == ["wild_garlic"], (asked, got))

ws.enter("redstone")
for field in ("item", "seek"):
    asked, got = forage("look for silverleaf", **{field: "silverleaf"})
    check(f"silverleaf in {field} where it does not grow: told so", not asked and not got and any("does not grow" in t for t in TOLD), TOLD)

g.close()
print("\nALL PASS" if not bad else f"\nFAILED ({len(bad)}): " + "; ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
