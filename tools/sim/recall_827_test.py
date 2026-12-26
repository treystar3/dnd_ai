"""(f827) Recall says how each thing is held (docs/design/42 row R6), behind a key, off. A person's remembered lines reach the model
as `  - <when>: <words>`. With data/rules/memory.yaml recall.attributed on, each line carries a lead before its words saying how the
person holds it, decided from the row alone (its kind and source) and who is in front of them (engine/memory.py held): first hand, a
claim from the one in front of them, from another they can name (the name they know them by), from another they cannot, or with no
person kept (hearsay apart from the rest). The key ships off: then every request is byte for byte the parent's.
Pinned here: the data and its startup check; each way's lead and no other; names only where the holder has them; the three request
paths (the whole reply, the decision's reading, the decided reply's words) off against the parent's own memories(), and on, differing
only by the leads; rows the game itself wrote through a turn in the stock campaign; and the counting tool's second arm.
Run: python tools/sim/recall_827_test.py"""
import copy
import json
import os
import re
import shutil
import sys
import tempfile
from pathlib import Path
sys.path.insert(0, ".")
sys.path.insert(0, "tools")
import simlib
stub = simlib.Stub("warrior", 827)
simlib.install(stub)
simlib.quiet_console(("narrate", "say", "note", "ledger", "debug"))
from engine import clock, data_check, memory, regard, reply
from npc import life, prompts
from npc.models import NPC
from storage import campaign
from tools import approaches
import yaml

bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


def check_that(n, fn, x=lambda: ""):
    """A check whose reading may itself fail (a function not built yet): that is a failure, with its reason."""
    try:
        good = bool(fn())
    except Exception as e:
        good, x = False, (lambda e=e: f"{type(e).__name__}: {e}")
    try:
        shown = "" if good else x()
    except Exception as e:
        shown = f"{type(e).__name__}: {e}"
    check(n, good, shown)


def parent_memories(npc, now, last=12, keep=None, **_new):
    """npc/prompts.py memories() as it stood at 5c89348, word for word but for (f996) the memory's minute, passed on; the keywords f827 adds are taken and not read."""
    from engine import clock
    from engine import memory as _memory
    shared = [m for m in npc.memories if (keep(m) if keep is not None else m.kind != "own_life")]   # their own life is given separately (f478: by kind)
    shared = shared[-last:] if last > 0 else []
    return "\n".join(f"  - {clock.ago_day(m.day, now, npc.id, m.minute) if now is not None else f'day {m.day}'}: {_memory.render(m.text)}"   # (f477) from now, in words
                     for m in shared) or "  (none)"


REAL_MEMORIES = prompts.memories
HAS = lambda *names: all(hasattr(memory, n) for n in names)

# ---------------------------------------------------------------- the data: the key, off; a lead for each way the code knows
R = memory.caps().get("recall") or {}
WAYS = tuple(getattr(memory, "WAYS", ()))
check("memory.yaml holds the recall block with its key off", R.get("attributed") is False, R)
check_that("the key is read at the call through one accessor in engine/memory.py, off", lambda: memory.attributed() is False)
check("a lead for each of the nine ways the code knows (first hand; told by them, by one they can name, by one they cannot; heard said "
      "by them, by one they can name, by one they cannot; hearsay with no person kept; any other claim with no person kept), and no other",
      set(WAYS) == {"first_hand", "them", "named", "someone", "heard_them", "heard_named", "heard_someone", "heard", "unsourced"}
      and set(R.get("leads") or {}) == set(WAYS), (WAYS, R.get("leads")))
LEADS = dict(R.get("leads") or {})
NAMED_WAYS = ("named", "heard_named")
check("each lead is plain words with no dash; only the leads for one they can name carry their name ({name})",
      LEADS and all(isinstance(v, str) and v.strip() and not any(d in v for d in (chr(0x2014), chr(0x2013))) for v in LEADS.values())
      and all("{name}" in LEADS.get(w, "") for w in NAMED_WAYS) and not any("{" in v for w, v in LEADS.items() if w not in NAMED_WAYS), LEADS)
check("the data's wording (a check of memory.yaml's words only; how a row is held is checked through held() below): no lead of a "
      "heard way says 'told', and each told way's lead does",
      LEADS and not any("told" in LEADS.get(w, "told") for w in ("heard_them", "heard_named", "heard_someone", "heard"))
      and all("told" in LEADS.get(w, "") for w in ("them", "named", "someone")), LEADS)
check_that("the startup check passes the data as it is", lambda: memory.problems() == [] and not [p for p in data_check.check() if "memory.yaml" in p],
           lambda: memory.problems())


def refused(change) -> list:
    D = copy.deepcopy(memory.caps())
    change(D)
    return memory.problems(D)


miss = lambda D: D["recall"]["leads"].pop("heard")
odd = lambda D: D["recall"]["leads"].update(gossip="the gossip had it")
check_that("the check refuses a missing lead, naming the way", lambda: any("recall.leads.heard" in p for p in refused(miss)), lambda: refused(miss))
check_that("...and a lead for a way the code does not know, naming it", lambda: any("gossip" in p for p in refused(odd)), lambda: refused(odd))
check_that("...and a key that is not true or false, a lead for one they can name without the name, a name in another lead, an empty "
           "lead, and words that would break the line (a colon, a bracket)",
           lambda: all(refused(f) for f in (lambda D: D["recall"].update(attributed="yes"),
                                            lambda D: D["recall"]["leads"].update(named="a neighbour told you this"),
                                            lambda D: D["recall"]["leads"].update(heard_named="you heard a neighbour say this"),
                                            lambda D: D["recall"]["leads"].update(them="{name} said so"),
                                            lambda D: D["recall"]["leads"].update(someone="  "),
                                            lambda D: D["recall"]["leads"].update(heard="talk: the town"),
                                            lambda D: D["recall"]["leads"].update(heard="talk (the town)"),
                                            lambda D: D.pop("recall"))))
_was, at_start = memory._CAPS, []
try:
    D = copy.deepcopy(memory.caps())
    D.setdefault("recall", {}).setdefault("leads", {}).pop("heard", None)
    D["recall"]["leads"]["gossip"] = "the gossip had it"
    memory._CAPS = D
    at_start = data_check.check()
finally:
    memory._CAPS = _was
check("the game's startup check (engine/data_check.py check) carries the refusal", any("recall.leads.heard" in p for p in at_start)
      and any("gossip" in p for p in at_start), [p for p in at_start if "memory.yaml" in p])
check("...and the recall block is not read as a holder's caps", not any("memory.yaml recall." in p and "no such kind" in p for p in memory.problems()))

# ---------------------------------------------------------------- the stock campaign: one person holding a row of every way
SAVES = Path(campaign.SAVES_DIR)
BASE = "recall_827_base"
game = simlib.campaign(BASE, seed=827, minutes=600, location="guild_house")
ws, store, world = game.scene, game.store, game.scene.world
ws.enter(ws.player.location)
ACT = ws.acting
here = sorted((n for n in ws.present if n.role not in ("guild_clerk", "guild_master")), key=lambda n: n.id)
check("the guild house holds two people to talk with (not its master or clerk)", len(here) >= 2, [n.id for n in ws.present])
H, B = here[0], here[1]
FAR_AT = next(p for p in sorted(world.places) if world.locals_group(p) and world.locals_group(p) != world.locals_group(H.location))
FAR = NPC(id="oda_vell_827", name="Oda Vell", gender="female", people="human", role="merchant", location=FAR_AT, epithet="the far trader",
          description="A trader from far off.")
store.save_npc(FAR)
OTHER, THIRD = "other_827", "third_827"                     # two more characters, by id: one this person knows by name, one they do not
regard.own(H, OTHER).knows_as = "Sefa Dunmore"
regard.meet(H, THIRD, ws.minutes)
regard.own(H, "fourth_827").knows_as = "Wren: the tall one"      # a name the model wrote that would break the line
community = world.locals_group(H.location)
KIN = [p for p in sorted(world.places) if world.locals_group(p) == community and p != H.location]
GONE = NPC(id="gone_827", name="Abel Rook", gender="male", people="human", role="merchant", location=KIN[0], epithet="a trader",
           description="A trader.", gone="moved to the coast")
AWAY = NPC(id="away_827", name="Cora Thane", gender="female", people="human", role="merchant", location=KIN[-1], epithet="a trader",
           description="A trader.")
for n_ in (GONE, AWAY):
    store.save_npc(n_)
day = clock.day(ws.minutes)
from engine import situation_parts
BELIEF_KEY = f"act:{H.id}:{ws.minutes}:1"                      # (f832) a ruling's belief row, as its writer words it for this key
BELIEF = situation_parts._pick(situation_parts.S["rulings"]["beliefs"]["believes"], BELIEF_KEY).format(name="{them}")
ROWS = [  # (kind, words, subject, source, about, the way it is held with the character in front of them)
    ("witnessed", "{them} pulled a cart out of the ditch by the gate.", ACT, "self", "", "first_hand"),
    ("noticed", "The guild's notice board was pulled down overnight.", "", "self", "", "first_hand"),
    ("revision", "I am warier of strangers than I was: the road has been bad.", "", "", "", "first_hand"),
    ("knows", "The east road's toll was raised without the reeve's word.", "", "self", "thread:none_827:0", "first_hand"),
    ("knows", 'Something heard from a drover: "The toll was raised in secret."', "", "heard", "thread:none_827:1", "heard_someone"),
    ("told", "Overheard at the ford: the stranger paid in old coin.", ACT, "heard", "", "heard_someone"),
    ("knows", "Rumour has it there is a cut seal, and that it points to the miller.", "", None, "thread:seal_827:0", "heard_someone"),
    ("experienced", BELIEF, ACT, "self", f"act:{H.id}", "first_hand"),
    ("told", "The fourth traveller says the stranger limps.", ACT, "fourth_827", "", "someone"),
    ("heard", "I heard the fourth traveller say the stranger limps badly.", ACT, "fourth_827", "", "heard_someone"),
    ("told", "{them} said they came up from the southern farms.", ACT, ACT, "", "them"),
    ("promise_heard", "{them} promised me: to bring word of the toll.", ACT, ACT, "", "them"),
    ("told", f"{B.name.split()[0]} says the stranger asked after the reeve.", ACT, B.id, "", "named"),
    ("told", "Word came that the stranger was seen on the coast road.", ACT, FAR.id, "", "someone"),
    ("told", "The other traveller says the stranger owes them coin.", ACT, OTHER, "", "named"),
    ("told", "A third traveller says the stranger sleeps rough.", ACT, THIRD, "", "someone"),
    ("heard", "Folk at the well say the stranger fought a wolf.", ACT, "town", "", "heard"),
    ("heard", "The guild says the stranger has taken on a job.", ACT, "guild", "", "heard"),
    ("told", "Somebody said the stranger keeps odd hours.", ACT, "", "", "unsourced"),
    ("heard", "I heard {them} give their name as Wren.", ACT, ACT, "name:x", "heard_them"),
    ("heard", "I heard it said: The mill pond froze to the bottom.", "", B.id, "fact:pond_827", "heard_named"),
    ("heard", "I heard the other traveller say the stranger cheats at dice.", ACT, OTHER, "", "heard_named"),
    ("heard", "I heard it said: The coast road is washed out.", "", FAR.id, "fact:coast_827", "heard_someone"),
    ("heard", "I heard a third traveller say the stranger sings at night.", ACT, THIRD, "", "heard_someone"),
    ("own_life", "I mended the hall's roof in the spring.", "", "self", "", "first_hand"),
]
from engine import matters
store.save_npc(H)
for kind, words, subject, source, about, _ in ROWS:
    if source is None:                                      # (f831) a clue held from hearsay evidence, through its writer
        matters.hold(store, {"id": about.split(":")[1], "clues": [{"text": words, "certainty": "hearsay"}]}, 0, H.id, ws.minutes)
H = store.load_npc(H.id)
for kind, words, subject, source, about, _ in ROWS:
    if source is None:
        continue
    if about == f"act:{H.id}":                              # (f832) a ruling's belief row, through its writer
        situation_parts.keep_belief(H, ACT, "believes", BELIEF_KEY, about, ws.minutes)
        continue
    memory.keep(H, words, day=day, turn=-1, kind=kind, subject=subject, source=source, about=about, minute=ws.minutes)
store.save_npc(H)
WANT = {memory.render(memory.strip_relative(w) if k in memory.CLAIMS else w): way for k, w, _, _, _, way in ROWS}
names = life.source_names(H, store, world) if hasattr(life, "source_names") else None
held_ways = {}
if HAS("held"):
    for m in H.memories:
        held_ways[memory.render(m.text)] = memory.held(m, ACT, names)
check_that("each row is held the way its kind and source say, with the character in front of them",
           lambda: {t: w for t, (w, _) in held_ways.items() if t in WANT} == WANT, lambda: {t: (w, WANT.get(t)) for t, w in held_ways.items()})
WANT_T = next(t for t in WANT if "asked after the reeve" in t)
WANT_O = next(t for t in WANT if "owes them coin" in t)
check_that("...the name is the one the holder has: a townsperson they know (one of their place), a character by the name they know them by",
           lambda: held_ways[WANT_T] == ("named", B.name) and held_ways[WANT_O] == ("named", "Sefa Dunmore")
           and all(n == "" for t, (w, n) in held_ways.items() if w not in NAMED_WAYS), lambda: held_ways)
by_w = lambda frag: held_ways[next(t for t in WANT if frag in t)]
check_that("a thing overheard is not a thing told: from the one in front of them, from a neighbour and from a character they know by "
           "name, a heard row reads as heard said, and a told row from the same person still reads as told",
           lambda: (by_w("southern farms"), by_w("give their name as Wren")) == (("them", ""), ("heard_them", ""))
           and (by_w("asked after the reeve"), by_w("mill pond froze")) == (("named", B.name), ("heard_named", B.name))
           and (by_w("owes them coin"), by_w("cheats at dice")) == (("named", "Sefa Dunmore"), ("heard_named", "Sefa Dunmore"))
           and (by_w("seen on the coast road"),by_w("coast road is washed")) == (("someone", ""), ("heard_someone", ""))
           and by_w("sings at night") == ("heard_someone", ""), lambda: held_ways)
check_that("...a townsperson of another community and a character they never learned the name of are someone, never named",
           lambda: names(FAR.id) == "" and names(THIRD) == "" and names("town") is None and names("guild") is None and names("heard") is None)
check_that("a clue overheard on the road (a knows row from 'heard', the engine's mark for words overheard from someone not kept by id, "
           "scenes/road_actions.py) reads as heard said by someone, never as told; so does any claim kept from that mark",
           lambda: by_w("Something heard from a drover") == ("heard_someone", "") and by_w("Overheard at the ford") == ("heard_someone", ""))
check_that("(f831) a clue held from hearsay evidence (knows, kept by engine/matters.py hold with the engine's mark for words overheard) "
           "reads as heard said by someone, never first hand",
           lambda: by_w("Rumour has it there is a cut seal") == ("heard_someone", ""))
check_that("(f832) a ruling's belief row (engine/situation_parts.py keep_belief, the writer for engine/act.py and keep_changes) reads as "
           "first hand, the person's own experience of being moved, never as told by the one in front of them",
           lambda: held_ways[memory.render(BELIEF)] == ("first_hand", "") and memory.held(next(m for m in H.memories if m.about == f"act:{H.id}"),
                                                                                       OTHER, names) == ("first_hand", ""))
check_that("a name that would break the line (a colon or a bracket, words the model wrote) is not given: the row reads as from someone, "
           "told or heard said as it is",
           lambda: by_w("stranger limps.") == ("someone", "") and by_w("limps badly") == ("heard_someone", "")
           and memory.held(type("M", (), {"kind": "told", "source": B.id})(), ACT, lambda s: "Bo (the smith)") == ("someone", "")
           and memory.held(type("M", (), {"kind": "heard", "source": B.id})(), ACT, lambda s: "Bo (the smith)") == ("heard_someone", ""))


def parent_social_circle(npc, store, world):
    """npc/life.py social_circle() as it stood at 5c89348, word for word."""
    from engine import retrieval
    community = world.locals_group(npc.location)
    here, known = [], []
    rows = {r.id: r for r in retrieval.people_at(store, npc.location, gone=None, exclude=(npc.id,))}      # those here, and the community
    for r in retrieval.community(store, world, community, exclude=(npc.id,)):
        rows.setdefault(r.id, r)
    from engine import routines
    seed, now = store.meta.seed, store.meta.minutes
    for other in rows.values():
        line = f"{other.name}, the {other.role.replace('_', ' ')}"
        if other.gone:
            if community and world.locals_group(other.location) == community:
                known.append(f"{line} - no longer here: {other.gone}")
            continue
        usual = routines.usual_line(world, seed, other)                                 # (f352) 'at the Tilted Plough most evenings'
        if other.location == npc.location:
            on_shift = clock.in_hours(now, world.roles[other.role].hours) and not routines.away(world, seed, other, now)
            if on_shift:
                here.append(line)
            elif routines.away(world, seed, other, now):
                known.append(f"{line} (works here; {usual}, and that is where they are at this hour)")
            else:
                known.append(f"{line} (works here, but has gone home for now" + (f"; {usual}" if usual else "") + ")")
        elif community and world.locals_group(other.location) == community:
            known.append(f"{line} (usually at {world.places[other.location].name}" + (f"; {usual}" if usual else "") + ")")
    return here, known


CIRCLE_PEOPLE = list(ws.present) + [FAR, AWAY]                  # the guild house, the far town, and one of the community elsewhere
PARENT_CIRCLES = {n.id: parent_social_circle(n, store, world) for n in CIRCLE_PEOPLE}
check("the test's circle holds someone gone and someone of the community elsewhere",
      any("no longer here" in x for h_, k_ in PARENT_CIRCLES.values() for x in k_) and any("usually at" in x for h_, k_ in PARENT_CIRCLES.values() for x in k_),
      PARENT_CIRCLES.get(H.id))
check("today's social_circle gives the parent's listing, same lines in the same order, for everyone at the guild house, the far trader "
      "and one of the community elsewhere", all(life.social_circle(n, store, world) == PARENT_CIRCLES[n.id] for n in CIRCLE_PEOPLE),
      [(n.id, life.social_circle(n, store, world), PARENT_CIRCLES[n.id]) for n in CIRCLE_PEOPLE if life.social_circle(n, store, world) != PARENT_CIRCLES[n.id]][:1])
check_that("the names a person can give are exactly those the parent's social_circle lists (PEOPLE YOU KNOW), for each of them",
           lambda: all(sorted(life.circle_names(n, store, world).values()) == sorted(x.split(",")[0] for x in sum(PARENT_CIRCLES[n.id], []))
                       for n in CIRCLE_PEOPLE),
           lambda: [(n.id, sorted(life.circle_names(n, store, world).values()), PARENT_CIRCLES[n.id]) for n in CIRCLE_PEOPLE][:2])

with_key = lambda: memory.override({"recall.attributed": True})
with_lines = {}
if HAS("override", "lead"):
    was = with_key()
    try:
        for keep_name, keep in (("every row but their life", None), ("of the character", lambda m: memory.of(m, ACT)), ("their own days", memory.lived)):
            with_lines[keep_name] = prompts.memories(H, ws.minutes, 99, keep=keep, facing=ACT, source_name=names)
    finally:
        memory.override(was)
OFF = {k: prompts.memories(H, ws.minutes, 99, keep=keep) for k, keep in (("every row but their life", None), ("of the character", lambda m: memory.of(m, ACT)),
                                                                           ("their own days", memory.lived))}
check("key off: memories() for every row, the rows of the character and their own days is byte for byte the parent's",
      all(OFF[k] == parent_memories(H, ws.minutes, 99, keep=keep) for k, keep in (("every row but their life", None), ("of the character", lambda m: memory.of(m, ACT)),
                                                                                     ("their own days", memory.lived))))
check_that("...and with who is in front of them and a way to name a source given, still the parent's, byte for byte",
           lambda: prompts.memories(H, ws.minutes, 99, facing=ACT, source_name=names) == parent_memories(H, ws.minutes, 99)
           and prompts.memories(H, ws.minutes, 5, keep=memory.lived, facing=ACT, source_name=names) == parent_memories(H, ws.minutes, 5, keep=memory.lived))
LINE = re.compile(r"^  - (?P<when>[^\n:()]*?) \((?P<lead>[^\n:()]+)\): (?P<words>.*)$")


def lead_of(text: str) -> dict:
    """Each line's words to its lead, from one memories() block."""
    out = {}
    for ln in text.splitlines():
        m = LINE.match(ln)
        out[m.group("words") if m else ln] = m.group("lead") if m else None
    return out


def lead_for(way, name=""):
    return LEADS[way].format(name=name)


on_all = lead_of(with_lines.get("every row but their life", ""))
check_that("key on: each line of every row carries its way's lead before the words and no other lead; the words are the row's as rendered",
           lambda: on_all and {t: on_all.get(t) for t in WANT if "roof" not in t}
           == {t: lead_for(*held_ways[t]) for t in WANT if "roof" not in t} and all(v is not None for v in on_all.values()),
           lambda: on_all)
check("...and the person's own life is not among them (given apart, with who they are)", not any("roof" in t for t in on_all), list(on_all))
check_that("...and with its lead taken out, each line is the parent's line, byte for byte",
           lambda: re.sub(r" \([^\n:()]+\)(?=: )", "", with_lines["every row but their life"]) == OFF["every row but their life"])
check_that("a claim never gets the first hand lead, whatever its source (told by the character, by another, the town, no one, even 'self')",
           lambda: all(memory.held(m, ACT, names)[0] != "first_hand" for m in H.memories if m.kind in memory.CLAIMS)
           and memory.held(type("M", (), {"kind": "told", "source": "self", "subject": ""})(), ACT, names)[0] != "first_hand")
check_that("a name appears only where the holder has it: the far trader's name and the third character's id never",
           lambda: "Oda" not in with_lines["every row but their life"] and THIRD not in with_lines["every row but their life"]
           and OTHER not in with_lines["every row but their life"] and LEADS["named"].format(name="Sefa Dunmore") in with_lines["every row but their life"]
           and LEADS["named"].format(name=B.name) in with_lines["every row but their life"])
check_that("the rows of the character and their own days carry their leads too (the decided reply's two lists)",
           lambda: all(v is not None for v in lead_of(with_lines["of the character"]).values())
           and all(v is not None for v in lead_of(with_lines["their own days"]).values())
           and lead_for("heard") in with_lines["of the character"])


def swapped_facing():
    """The same person with another character in front of them: what the first told is now another's word."""
    was = with_key()
    try:
        return lead_of(prompts.memories(H, ws.minutes, 99, facing=OTHER, source_name=names))
    finally:
        memory.override(was)


check_that("with another character in front of them (multiplayer, by id), what the first character told them is no longer 'from them', and "
           "what the other told them is",
           lambda: swapped_facing()[next(t for t in WANT if "southern farms" in t)] != lead_for("them")
           and swapped_facing()[next(t for t in WANT if "owes them coin" in t)] == lead_for("them"))
TWIN = NPC(id="twin_827", name="Ansel Brook", gender="male", people="human", role="farmer", location=H.location, epithet="a farmer",
           description="A farmer.")
SAME = "The stranger broke the mill door."
memory.keep(TWIN, SAME, day=day, turn=-1, kind="told", subject=ACT, source=ACT, minute=ws.minutes)
memory.keep(H, SAME, day=day, turn=-1, kind="told", subject=ACT, source=B.id, minute=ws.minutes)


def two_holders():
    was = with_key()
    try:
        return (lead_of(prompts.memories(TWIN, ws.minutes, 99, facing=ACT, source_name=life.source_names(TWIN, store, world)))[SAME],
                lead_of(prompts.memories(H, ws.minutes, 99, facing=ACT, source_name=names))[SAME])
    finally:
        memory.override(was)


check_that("two people holding the same words from different sources read differently: one told by the character, one by a neighbour",
           lambda: two_holders() == (lead_for("them"), lead_for("named", B.name)), lambda: two_holders())
H.memories = [m for m in H.memories if m.text != SAME]


def lead_follows():
    leads = memory.caps()["recall"]["leads"]
    was_word, was = leads["them"], with_key()
    leads["them"] = "they swore this to you"
    try:
        return "(they swore this to you): " in prompts.memories(H, ws.minutes, 99, facing=ACT, source_name=names)
    finally:
        leads["them"] = was_word
        memory.override(was)


check_that("the lead is data: a word changed in the accessor's copy of memory.yaml, and the line follows", lead_follows)


def key_read_at_call():
    rec = memory.caps()["recall"]
    rec["attributed"] = True
    try:
        got = prompts.memories(H, ws.minutes, 3, facing=ACT, source_name=names)
        last3 = [m for m in H.memories if m.kind != "own_life"][-3:]
        on = memory.attributed() and all(f" ({lead_for(*memory.held(m, ACT, names))}): {memory.render(m.text)}" in got for m in last3)
    finally:
        rec["attributed"] = False
    return on and not memory.attributed() and memory.overrides() == {}


check_that("the key is read at the call, never copied: set in the data's own copy it is on at once, and off again after", key_read_at_call)
game.close()

# ---------------------------------------------------------------- the three request paths, played through the turn
REQ = []
real = simlib.below()


def chat(**k):
    t = k["format"].get("title")
    if t in approaches.REPLY_TASKS:
        REQ.append((t, k["messages"][1]["content"]))
    return real.chat(**k)


spy = simlib.stand_in(chat=chat)
WORDS = "My name is Wren Hollis, and I came for work."


def play(tag: str, mode: str) -> dict:
    """On a copy of the prepared campaign: a whole reply to the holder (they keep the name and what to remember: rows the game writes,
    and those standing by keep the name heard), the decided reply to the holder, then a whole reply to one who stood by. mode: data
    (as the data says), parent (the parent's memories() in place of today's), on (the key on). Returns the holder's and the bystander's
    requests by task, and what each holds after."""
    name = f"recall_827_{tag}"
    shutil.rmtree(SAVES / name, ignore_errors=True)
    shutil.copytree(SAVES / BASE, SAVES / name)
    stub.rng.seed("827:play")
    REQ.clear()
    was_key = memory.override({"recall.attributed": True}) if mode == "on" and HAS("override") else None
    if mode == "parent":
        prompts.memories = parent_memories
    g = simlib.campaign(name, fresh=False)
    try:
        s = g.scene
        s.enter(s.player.location)
        h = next(n for n in s.present if n.id == H.id)
        b = next(n for n in s.present if n.id == B.id)
        stub.plan = [{"kind": "talk", "target": h.id, "speech": WORDS}]
        stub.reply_extra = {"learned_player_name": "Wren Hollis", "remember": "The stranger came to the hall looking for work."}
        s.turn(f'I say, "{WORDS}"')
        stub.reply_extra = None
        reply.R["decide_then_speak"] = True
        try:
            stub.plan = [{"kind": "talk", "target": h.id, "speech": "Have you heard anything of the east road?"}]
            s.turn('I say, "Have you heard anything of the east road?"')
        finally:
            reply.R["decide_then_speak"] = False
        stub.plan = [{"kind": "talk", "target": b.id, "speech": "Have you seen the reeve about the hall?"}]
        s.turn(f'I say to {b.name}, "Have you seen the reeve about the hall?"')
        stub.plan = None
        by = {}
        for t, text in REQ:
            who = H.name if approaches.head_of(text).startswith(f"YOU ARE: {H.name},") else B.name if approaches.head_of(text).startswith(f"YOU ARE: {B.name},") else ""
            by.setdefault((who, t), []).append(text)
        hn, bn = g.store.load_npc(H.id), g.store.load_npc(B.id)

        def named(n):                                       # each source the holder's rows name, read while the campaign is open
            if not hasattr(life, "source_names"):
                return None
            nm = life.source_names(n, g.store, s.world)
            got = {m.source: nm(m.source) for m in n.memories if m.source not in ("", "self")}
            return lambda src: got.get(src)
        return {"req": by, "held": {H.name: hn, B.name: bn}, "names": {H.name: named(hn), B.name: named(bn)}, "acting": s.acting}
    finally:
        g.close()
        prompts.memories = REAL_MEMORIES
        if mode == "on" and HAS("override"):
            memory.override(was_key)


DATA = play("data", "data")
PATHS = {(H.name, "NPCReply"): "the whole reply", (H.name, "NPCDecision"): "the decision's reading", (H.name, "NPCSpeech"): "the decided reply's words",
         (B.name, "NPCReply"): "the whole reply to one who stood by"}
check("the turns asked for each of the three paths' requests for the holder, and a whole reply of the one who stood by",
      all(DATA["req"].get(k) for k in PATHS), {k: len(v) for k, v in DATA["req"].items()})
dump = os.environ.get("RECALL_827_DUMP")
if dump:                                                    # (f827) the requests as this build makes them with the key off, to set beside the parent's
    Path(dump).write_text(json.dumps({f"{w}|{t}": v for (w, t), v in DATA["req"].items()}, indent=1), encoding="utf-8", newline="\n")
PARENT = play("parent", "parent")
check("key off: each of the three paths' requests is byte for byte the request made with the parent's memories()",
      DATA["req"] and all(DATA["req"].get(k) == PARENT["req"].get(k) for k in set(DATA["req"]) | set(PARENT["req"])),
      [PATHS.get(k, k) for k in set(DATA["req"]) | set(PARENT["req"]) if DATA["req"].get(k) != PARENT["req"].get(k)])
ON = play("on", "on")
if dump:
    Path(dump + ".on.json").write_text(json.dumps({f"{w}|{t}": v for (w, t), v in ON["req"].items()}, indent=1), encoding="utf-8", newline="\n")
VALID = re.compile("|".join(re.escape(v).replace(re.escape("{name}"), ".+?") for v in LEADS.values()) or "^$")


def strip_leads(text: str) -> tuple[str, int]:
    return re.subn(r"(?m)^(  - [^\n:()]*?) \((" + VALID.pattern + r")\)(?=: )", r"\1", text)


def no_leads(by: dict) -> dict:
    return {k: [strip_leads(t)[0] for t in v] for k, v in by.items()}


def lines_of(text: str) -> list[str]:
    return [ln for hd in approaches.BLOCKS for ln in approaches.memory_lines(text, hd)] if any(hd in text for hd in approaches.BLOCKS) else []


check_that("key on: each path's requests differ from the key off's only by the leads, taken out", lambda: no_leads(ON["req"]) == DATA["req"]
           and ON["req"] != DATA["req"], lambda: [PATHS.get(k, k) for k in DATA["req"] if no_leads(ON["req"]).get(k) != DATA["req"][k]])
check_that("...and every remembered line of every path carries a lead, none left bare",
           lambda: all(strip_leads(t)[1] == len(lines_of(t)) and lines_of(t) for k in PATHS for t in ON["req"][k]),
           lambda: {PATHS[k]: [(strip_leads(t)[1], len(lines_of(t))) for t in ON["req"][k]] for k in PATHS})


def right_leads(who: str) -> list:
    """Each remembered line of this person's requests, matched to the row it was made from, against the lead held() gives that row."""
    holder, wrong, seen = ON["held"][who], [], 0
    by_words = {memory.render(m.text): m for m in holder.memories}
    for (w, t), texts in ON["req"].items():
        if w != who:
            continue
        for text in texts:
            for ln in lines_of(text):
                m = LINE.match("  - " + ln)
                row = by_words.get(m.group("words")) if m else None
                if row is None:
                    continue
                way, nm = memory.held(row, ON["acting"], ON["names"][who])
                seen += 1
                if m.group("lead") != lead_for(way, nm):
                    wrong.append((PATHS[(w, t)], ln, way))
    return wrong if seen else ["no line was matched to a row"]


check_that("...each line's lead is the one its row is held by, on all three paths of the holder", lambda: right_leads(H.name) == [], lambda: right_leads(H.name))
GAME_ROWS = [m for m in ON["held"][H.name].memories if m.turn >= 0 and m.kind in memory.CLAIMS and m.source == ON["acting"]]
words_in = lambda t: any(memory.render(m.text) in t for m in GAME_ROWS)
check_that("rows the game itself wrote through a turn (the name given, what the reply kept, as told rows from the character) read as told by "
           "the one in front of them in the decided reply's requests",
           lambda: len(GAME_ROWS) >= 2 and all(f"({lead_for('them')}): {memory.render(m.text)}" in ON["req"][(H.name, "NPCDecision")][-1]
                                               and f"({lead_for('them')}): {memory.render(m.text)}" in ON["req"][(H.name, "NPCSpeech")][-1] for m in GAME_ROWS),
           lambda: ([(m.kind, m.source, m.text) for m in ON["held"][H.name].memories], ON["req"].get((H.name, "NPCDecision"), [""])[-1][-900:]))
heard_row = [m for m in ON["held"][B.name].memories if m.kind == "heard" and m.source == ON["acting"]]
check_that("...and the one who stood by keeps the name they overheard (written by the game), read in their own request as heard said by the "
           "one in front of them, never as told to them, with their own leads right",
           lambda: heard_row and f"({lead_for('heard_them')}): {memory.render(heard_row[0].text)}" in ON["req"][(B.name, "NPCReply")][-1]
           and f"({lead_for('them')}): {memory.render(heard_row[0].text)}" not in ON["req"][(B.name, "NPCReply")][-1] and right_leads(B.name) == [],
           lambda: ([(m.kind, m.source, m.text) for m in ON["held"][B.name].memories], right_leads(B.name)))
check_that("own_life rows are never among the remembered lines of any path, on or off (given apart, with who they are)",
           lambda: not any("mended the hall's roof" in ln for run in (DATA, ON) for v in run["req"].values() for t in v for ln in lines_of(t)))
check_that("the override is put back after the arm of play that set it", lambda: memory.overrides() == {} and memory.attributed() is False)


def nested():
    """The tool's switch inside another, and one left by an error: each puts back what it found."""
    seen = []
    with approaches.switched({"recall.attributed": True}):
        with approaches.switched({}):
            seen.append(memory.attributed())
        seen.append(memory.attributed())
        try:
            with approaches.switched({"recall.attributed": False}):
                seen.append(memory.attributed())
                raise RuntimeError("out by an error")
        except RuntimeError:
            pass
        seen.append(memory.attributed())
    return seen == [True, True, False, True] and memory.overrides() == {} and memory.attributed() is False


check_that("the tool's switch nests and survives an error: an inner one keeps the outer's key, puts back what it found, and the last "
           "leaves nothing set", nested)

# ---------------------------------------------------------------- the counting tool's second arm (tools/approaches.py)
check_that("the tool's arms: control, which switches nothing, and attributed, which sets recall.attributed on for its own recall",
           lambda: {k: v["sets"] for k, v in approaches.ARMS.items()} == {"control": {}, "attributed": {"recall.attributed": True}}
           and all(v["says"] for v in approaches.ARMS.values()))
WORK = Path(tempfile.mkdtemp(prefix="recall_827_"))
import atexit
atexit.register(shutil.rmtree, WORK, True)


def person(i, name, role="merchant", gender="female", **more):
    return {"id": i, "name": name, "people": "human", "role": role, "gender": gender, "epithet": more.pop("epithet", f"the {role}"),
            "description": more.pop("description", f"{name} stands here, watching."), "concern": more.pop("concern", "The well."),
            "personality": more.pop("personality", "Slow and careful."), **more}


HEDDA = person("hedda_marsh", "Hedda Marsh", "merchant", "female", epithet="the well keeper", traits=["cautious"],
               holds=[{"kind": "witnessed", "text": "{them} hauled the bucket chain up from the well.", "source": "self", "subject": "character"},
                      {"kind": "told", "text": "The stranger said they had cleared wells before.", "source": "character", "subject": "character", "days_ago": 1},
                      {"kind": "told", "text": "Osric says the stranger fouled the trough.", "source": "osric_fenn", "subject": "character", "days_ago": 1},
                      {"kind": "heard", "text": "Folk say the stranger drinks at the ford.", "source": "town", "subject": "character", "days_ago": 2}])
OSRIC = person("osric_fenn", "Osric Fenn", "farmer", "male")
SCRIPT = {"situations": [{
    "name": "fouled_well", "place": "willowmead", "minutes": 240, "witness": HEDDA, "people": [OSRIC],
    "features": [{"name": "the well head", "kind": "well", "what": "A stone well head."}], "objects": [{"name": "the bucket", "what": "A wooden bucket."}],
    "thread": {"id": "fouled_well", "title": "Fouled well", "tier": "rare", "kind": "trouble", "stage": "The well is fouled.", "fallout": "The well stands shut."},
    "parts": {"people": [{"who": "hedda_marsh", "stake": "harmed", "want": "safety"}],
              "conditions": [{"on": "willowmead", "kind": "danger", "label": "a fouled well", "by": "the rot", "by_kind": "group"}]},
    "approaches": [{"name": "word", "cls": "bard", "lines": [
        {"say": "I tell Hedda the well is clean again.", "expect": {"handled_by": "interpret", "kinds": ["talk"], "first": {"target": "hedda_marsh"}},
         "stub": {"plan": [{"kind": "talk", "target": "hedda_marsh", "speech": "The well is clean again."}],
                  "reply": {"remember": "The stranger says the well is clean again."}}}], "after_load": []}],
    "recall": {"say": "I ask Hedda what she remembers of me.", "expect": {"handled_by": "interpret", "kinds": ["talk"], "first": {"target": "hedda_marsh"}},
               "stub": {"plan": [{"kind": "talk", "target": "hedda_marsh", "speech": "What do you remember of me?"}]}}}]}
good = WORK / "fixture.yaml"
good.write_text(yaml.safe_dump(SCRIPT, sort_keys=False), encoding="utf-8", newline="\n")
from llm import backend
ARM, GRAB = [None], []


def grab(op, request, call):
    if op == "chat":
        title = request.schema.model_json_schema().get("title", "?")
        if title in approaches.REPLY_TASKS:
            text = "\n".join(str(m.get("content", "")) for m in request.messages if m.get("role") == "user")
            if approaches.head_of(text).startswith("YOU ARE: Hedda Marsh,"):
                GRAB.append((ARM[0], title, text))
    return call(request)


def tag(situation_name, approach_name, arm, g, st):
    ARM[0] = arm


def tool_run(out, arms, switches=None):
    GRAB.clear()
    ARM[0] = None
    drop = backend.wrap(grab)
    try:
        k = {"switches": switches} if switches is not None else {}
        res = approaches.run(approaches.load_script(good), WORK / out, stub=True, seed=827, arms=arms, before_recall=tag, say=lambda *a, **k_: None, **k)
    finally:
        drop()
    return res, [(a, t, x) for a, t, x in GRAB if a is not None]


try:
    one, one_req = tool_run("control_alone", ("control",))
    two, two_req = tool_run("both", ("control", "attributed"), {k: v["sets"] for k, v in approaches.ARMS.items()})
    ran = ""
except Exception as e:
    one = two = None
    one_req = two_req = []
    ran = f"{type(e).__name__}: {e}"
recalls = [r for r in (two or {}).get("rows", []) if r.get("type") == "turn" and r.get("phase") == "recall"]
arm_of = {r["arm"]: r for r in recalls}
check("the tool runs the two arms on the fixture (a well keeper at Willowmead, holding a row of each way)", not ran and set(arm_of) == {"control", "attributed"}, ran or list(arm_of))
ctl_req = [(t, x) for a, t, x in two_req if a == "control"]
att_req = [(t, x) for a, t, x in two_req if a == "attributed"]
check_that("the control arm's requests are byte for byte those of a run with the control alone and nothing switched (f826's)",
           lambda: ctl_req and ctl_req == [(t, x) for a, t, x in one_req if a == "control"])
check_that("the attributed arm's requests differ from the control's only by the leads, and do carry them",
           lambda: att_req and [(t, strip_leads(x)[0]) for t, x in att_req] == ctl_req and att_req != ctl_req and all(strip_leads(x)[1] for _, x in att_req))
check_that("the card is the same in both arms, so neither is left out (the lead never reaches the card)",
           lambda: all(r["card_same_but_reply"] is True for r in recalls) and approaches.left_out(two["rows"]) == {}
           and not any(re.search(VALID.pattern, h["told_by"] + " " + h["text"]) for r in recalls for h in r["held"]))
check_that("...and no lead is on any card of the pack", lambda: not re.search(r"\((" + VALID.pattern + r")\)", (WORK / "both" / "pack" / "pack_1.md").read_text(encoding="utf-8")))
def tool_leads_right(row) -> bool:
    """Each shown line of an attributed recall carries, after its when, exactly the data's lead for its row's way (the fixture's sources:
    the well keeper herself, the character, Osric Fenn of her place, the town)."""
    want = {"self": lead_for("first_hand"), row["acting"]: lead_for("them"), "osric_fenn": lead_for("named", "Osric Fenn"), "town": lead_for("heard")}
    lines = [m for q in row["shown_memories"] for m in q["lines"]]
    return bool(lines) and all(m["matched"] and m["ago"].endswith(f" ({want[m['source']]})") for m in lines)


check_that("the tool still matches every shown line to its row with the lead before the words: none unmatched, the same rows shown in both arms",
           lambda: all(r["unmatched_shown"] == 0 for r in recalls) and arm_of["control"]["shown_by_kind"] == arm_of["attributed"]["shown_by_kind"]
           and sum(arm_of["attributed"]["shown_by_kind"].values()) >= 4
           and [m["text"] for q in arm_of["attributed"]["shown_memories"] for m in q["lines"]] == [m["text"] for q in arm_of["control"]["shown_memories"] for m in q["lines"]]
           and tool_leads_right(arm_of["attributed"]) and not any("(" in m["ago"] for q in arm_of["control"]["shown_memories"] for m in q["lines"]),
           lambda: [(r["arm"], r["unmatched_shown"], r["shown_by_kind"]) for r in recalls])
check_that("...and the key is off again once the run is over", lambda: memory.overrides() == {} and memory.attributed() is False)
from core.interrupts import Interrupt
_real_make = approaches.make_stub


def _interrupting(seed):
    st = _real_make(seed)
    real_reply = st.a_NPCReply

    def stops(u, k):
        if memory.attributed():
            raise Interrupt("the test stops the run inside the attributed arm's recall")
        return real_reply(u, k)
    st.a_NPCReply = stops
    return st


approaches.make_stub = _interrupting
try:
    tool_run("interrupted", ("control", "attributed"), {k: v["sets"] for k, v in approaches.ARMS.items()})
    m = ""
except BaseException as e:
    m = f"{type(e).__name__}: {e}"
finally:
    approaches.make_stub = _real_make
check_that("...and after an interruption inside the attributed arm's recall, the key is put back (pinned() restores what the arm set)",
           lambda: "Interrupt" in m and memory.overrides() == {} and memory.attributed() is False, lambda: (m, memory.overrides()))
FAKE = WORK / "fake_root"
for gd in approaches.GUARDED:
    (FAKE / gd).mkdir(parents=True, exist_ok=True)
import contextlib
import io
try:
    with contextlib.redirect_stdout(io.StringIO()):
        code = approaches.main(["--stub", "--script", str(good), "--out", str(WORK / "by_main"), "--arms", "control,attributed"], root=FAKE)
    why = ""
except SystemExit as e:
    code, why = 1, str(e)
main_rows = [json.loads(ln) for ln in (WORK / "by_main" / "results.jsonl").read_text(encoding="utf-8").splitlines()] if (WORK / "by_main" / "results.jsonl").exists() else []
main_att = [r for r in main_rows if r.get("phase") == "recall" and r.get("arm") == "attributed"]
check_that("the command line takes the attributed arm, and main() passes what it switches: its recall's shown lines carry the leads",
           lambda: code == 0 and main_att and tool_leads_right(main_att[0])
           and json.loads((WORK / "by_main" / "meta.json").read_text(encoding="utf-8"))["switches"] == {"control": {}, "attributed": {"recall.attributed": True}},
           lambda: (code, why[:300]))
shutil.rmtree(WORK, ignore_errors=True)
for tag_ in ("base", "data", "parent", "on"):
    shutil.rmtree(SAVES / f"recall_827_{tag_}", ignore_errors=True)
spy()

print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
