"""(f882) A search or a forage keeps what the player is looking for (docs/design/77_engine_fault_fixes.md, Fault 2, the safe half; found
by c248). In Parth every search with a subject got the one cue "There is no wild game or danger here", nothing found or refused (a jack,
wood smoke, anybody else hurt, a priest); in the Greywood a forage for firewood, dry wood, edible mushrooms or moss gathered yarrow,
silverleaf and wild garlic instead, saying nothing of what was sought.
Held here, away from Parth and the Greywood first: in a safe place a search with a subject (a thing, marks, a creature, footprints) goes
to the act's one ruling (engine/act.py) on the step's own words, a search with none keeps the cue, a person named stays f404, and a
subject foraging knows (a growing good's whole name, or inventory.yaml forage_words: herb, plant) forages. A forage with a subject
foraging does not know is ruled, never gathered as herbs, before "nothing worth gathering"; a forage for herbs, plants, a good by its
whole name or nothing gathers as before. A ruled forage in a dangerous place rolls foraging's own chance of a meeting first, as
gathering does (Q9): a meeting that begins stops it unasked; one whose ruling waits has had its roll, and is not rolled again when the
ruling is taken up. A ruled search or forage is charged the time the same act is charged as "other" (nothing when unsettled). A kept
ruling is not asked twice; a real turn asks the ruling outside the operation's transaction (no act_ruling in its legacy list); a
second character's search is ruled on their own words. Unchanged and pinned: a search for water or for plant creatures in a dangerous
place still hunts (the half that waits; forage_words is read only in a safe place). Then the two ruled steps of one line, the scene
unchanged between them, both KNOWN, owed to the act's key (doc 77 f885): the second is resolved on the first's ruling, whether the
first was made or failed. A KNOWN line keeps exit 0 while its named fault shows, turns ok once fixed, and fails any other way. The
found cases last.
Run: python tools/sim/sought_ruled_882_test.py"""
import re
import sys
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 8)
simlib.install(stub)
shown = simlib.quiet_console()
import config
config.AUDIT_ENABLED = False                          # the reading is the plan the test hands over: what the engine does with it is the point
from engine import act, act_outcome, checks, data_check, encounters, features, inventory as inv, operation, targets
from engine.actions import TIME_COST
from llm.gateway import LLMError

bad, owed = [], []
def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok: bad.append(n)


def known(n, ok, fault, today, x=""):
    """A check owed to a fix not yet made: KNOWN (not passing, exit 0) while its named fault shows, ok once fixed, FAIL any other way."""
    print(("ok   " + n) if ok else (f"KNOWN {n} (not passing; today {today})" if fault else f"FAIL {n} {x}"), file=sys.__stdout__)
    if not ok and not fault: bad.append(n)
    if not ok and fault: owed.append(n)


CUE = "no wild game"
DASHES = ("—", "–", " - ", "--")
FORAGE_CHANCE = encounters.E["chance_per_hour"] * inv.RULES["forage_minutes"] / 60 * 2
FORAGE_ROLL = (round(FORAGE_CHANCE, 6), "While you forage,", "")
NO = {"sense": "no", "why": "not here", "answer": "There is none of that to be had here."}
DOWN = "the model is down"                            # a ruling the stub cannot give: the act waits for one
RULE: dict = {}                                       # a word of THE PLAYER TRIES -> the ruling the stub gives; else NO
ASKED, RULED, MEETINGS, FORAGED, TOLD, LOG, ORDER = [], [], [], [], [], [], []
MEET = {"on": False}                                  # True: the next meeting rolled begins
UNSETTLED = {"on": False}                             # True: the act leaves its step unsettled, through the engine's own writer


def ruling_for(u, k):
    """The stub's act ruling, by the words the request says the player tries; every ask recorded."""
    m = re.search(r"THE PLAYER TRIES: (.*)", u)
    said = m.group(1).strip() if m else ""
    ASKED.append(said)
    ORDER.append(("asked", said))
    r = next((r for w, r in RULE.items() if w in said.lower()), NO)
    if r == DOWN:
        raise LLMError(DOWN)
    return r


stub.a_ActRuling = ruling_for
real_chat = simlib.below()                            # (f518) the stub answering now, which the spy calls through to


def chat(**k):
    LOG.append((k["format"].get("title"), operation.current().kind if operation.current() else None))
    return real_chat.chat(**k)


held = simlib.stand_in(chat=chat, embed=None, name="sought_ruled_882_spy")
real_act = act.act


def spy_act(ws_, who, words, text):
    op = operation.current()
    if UNSETTLED["on"]:
        out = act_outcome.unsupported(ws_, who, targets.targets_for(ws_, who), [])   # the engine's own writer of an unsettled step
    else:
        out = real_act(ws_, who, words, text)
    RULED.append({"who": who, "words": words, "text": text, "degree": out, "op": op.kind if op else None})
    return out


act.act = spy_act
GAME = {}


def at(where: str, name: str, minutes: int = 480):
    """A fresh campaign standing at `where`; its meetings and forages watched (a meeting begins only when MEET says: the ruling is the
    point)."""
    if GAME.get("g"):
        GAME["g"].close()
    g = simlib.campaign(name, seed=8, location=where, minutes=minutes)
    ws = g.scene

    def meet(chance, how, seek="", on_sight=None):
        MEETINGS.append((round(chance, 6), how, seek, hash(ws.rng.getstate())))   # the dice it would be rolled on
        ORDER.append(("met" if MEET["on"] else "roll", how))
        return MEET["on"]
    ws.maybe_encounter = meet
    ws.enter(where)
    real_forage, real_narrate = ws.on_forage, ws.narrate

    def forage(intent, text):
        FORAGED.append(intent.seek)
        return real_forage(intent, text)

    def narrate(event, text="", *a, **k):
        TOLD.append(event)
        return real_narrate(event, text, *a, **k)
    ws.on_forage, ws.narrate = forage, narrate
    GAME.update(g=g, ws=ws)
    return ws


def grown(ws) -> int:
    """How many of the goods that grow wild the acting character carries."""
    return sum(i.quantity for i in ws.player_of(ws.acting).character.inventory if i.good in inv.GOODS and inv.GOODS[i.good].grows_in)


def line(ws, text: str, *steps: dict) -> dict:
    """One line through the real turn, the reading handed over as `steps`: what was ruled, asked, met, foraged and told, and the order
    of the asks and the meeting rolls."""
    for x in (ASKED, RULED, MEETINGS, FORAGED, TOLD, LOG, ORDER):
        x.clear()
    shown.clear()
    stub.plan = [dict(s) for s in steps]
    m0 = ws.minutes
    herbs0 = grown(ws)
    ws.turn(text)
    herbs = grown(ws)
    return {"ruled": list(RULED), "asked": list(ASKED), "meetings": list(MEETINGS), "foraged": list(FORAGED), "told": list(TOLD),
            "log": list(LOG), "order": list(ORDER), "minutes": ws.minutes - m0, "gathered": herbs - herbs0,
            "ledger": [t for k, t in shown if k == "ledger"], "notes": [t for k, t in shown if k == "note"]}


def search(seek: str, said: str = "") -> tuple:
    said = said or f"look for {seek}"
    return f"I {said}.", {"kind": "search", "seek": seek, "summary": said}


def forage(seek: str, said: str = "") -> tuple:
    said = said or (f"forage for {seek}" if seek else "forage")
    return f"I {said}.", {"kind": "forage", "seek": seek, "summary": said}


def ruled(label: str, r: dict, ws, words: str) -> None:
    check(f"{label}: ruled on its own words by the acting character, once asked, no cue, no hunt, nothing gathered",
          r["ruled"] and all(x["who"] == ws.acting and x["words"] == words for x in r["ruled"]) and r["asked"] == [words]
          and not any(CUE in t for t in r["told"]) and not any(h.startswith(("Your search", "You follow")) for _, h, *_ in r["meetings"])
          and r["gathered"] == 0 and not any(l.startswith("Gathered") for l in r["ledger"]), r)


def rolls(r: dict) -> list:
    """Foraging's own meeting rolls in the line, each once: an operation run again from its start to be given a ruling asked outside
    it (engine/asked.py) meets the same dice, so a roll made again on the same dice is the same roll."""
    return [m[:3] for m in dict.fromkeys(m for m in r["meetings"] if m[1] == "While you forage,")]


def before(r: dict, first: tuple, then: tuple) -> bool:
    """Whether `first` happened in the line before `then` (the asks and the meeting rolls, in order)."""
    return first in r["order"] and then in r["order"] and r["order"].index(first) < r["order"].index(then)


def gathers(label: str, r: dict, danger: bool = True) -> None:
    check(f"{label}: gathers as before (foraging's own time and, in danger, its meeting roll), never ruled",
          not r["ruled"] and not r["asked"] and r["foraged"] and r["minutes"] >= inv.RULES["forage_minutes"]
          and (not danger or any(h == "While you forage," for _, h, *_ in r["meetings"])), r)


# ---------------------------------------------------------------- 0. the data and the engine's rule
problems = getattr(data_check, "forage_words_problems", None)
check("inventory.yaml forage_words is the forage kind's own definition, herb and plant (Q10)", inv.RULES.get("forage_words") == ["herb", "plant"],
      inv.RULES.get("forage_words"))
check("engine/data_check.py has forage_words_problems", callable(problems))
if callable(problems):
    check("...the data as it stands has no problem, and data_check.check() runs it", problems() == [] and problems.__name__ in
          open("engine/data_check.py", encoding="utf-8").read().split("def check(", 1)[1], problems())
    for wrong, why in (({"forage_words": "herb"}, "not a list"), ({"forage_words": []}, "empty"), ({"forage_words": ["herb", "wild herb"]}, "two words"),
                       ({"forage_words": ["herb", "herbs"]}, "one word twice, singular"), ({"forage_words": ["herb", "pl–ant"]}, "a dash"),
                       ({"forage_words": ["herb", 3]}, "not words")):
        check(f"...forage_words refused when {why}", problems(wrong) != [], problems(wrong))
ws = at("riverhaven", "sought_882_rule")
knows = getattr(ws, "forage_knows", None)
check("the scene has forage_knows", callable(knows))
if callable(knows):
    for seek, want in (("herbs", True), ("some wild plants", True), ("a herb", True), ("silverleaf", True), ("wild garlic", True),
                       ("Wild Garlic", True), ("garlic", False), ("acorns", False), ("pine resin", False), ("firewood", False),
                       ("moss", False), ("herbalist", False), ("planter", False), ("", False)):
        check(f"forage_knows({seek!r}) is {want}", knows(seek) is want, knows(seek))

# ---------------------------------------------------------------- 1. a safe town (not Parth): a real turn, a subject ruled outside the transaction
text, step = search("a loose cobblestone")
r = line(ws, text, step)
ruled("riverhaven, 'look for a loose cobblestone'", r, ws, "look for a loose cobblestone")
check("...the act ran in the search's own operation, and its one model call was asked outside any transaction",
      r["ruled"] and r["ruled"][-1]["op"] == "action:search" and ("ActRuling", None) in r["log"]
      and not any(t == "ActRuling" and k is not None for t, k in r["log"]), (r["ruled"][-1:], r["log"]))
check("...the operation's legacy list holds no act_ruling (prepared_470's rule)", "act_ruling" not in operation.legacy(), operation.legacy())
check("...nothing the engine printed has a dash", not any(d in s for _, s in shown for d in DASHES), [s for _, s in shown if any(d in s for d in DASHES)])
r = line(ws, text, step)
check("the same search again at the same place: ruled again, the kept ruling stood for it, the model not asked twice",
      r["ruled"] and r["ruled"][-1]["words"] == "look for a loose cobblestone" and r["asked"] == [] and not any(CUE in t for t in r["told"]), r)
text, step = search("chalk marks", "search for chalk marks")
ruled("riverhaven, 'search for chalk marks'", line(ws, text, step), ws, "search for chalk marks")
r = line(ws, "I search around.", {"kind": "search", "summary": "search around"})
check("a search with no subject keeps the cue, never the ruling", not r["ruled"] and not r["asked"] and any(CUE in t for t in r["told"]), r)

# ---- a second character in the same place: their own words, their own kept rulings
me = ws.player
other = me.model_copy(deep=True)
other.character.id = "brin882"
ws.player = other
ws.store.save_player(other)
try:
    text, step = search("a loose cobblestone")
    r = line(ws, text, step)
    check("a second character's search is ruled for them, never on the first's kept ruling (asked anew)",
          ws.acting == "brin882" and r["ruled"] and all(x["who"] == "brin882" for x in r["ruled"]) and r["asked"] == ["look for a loose cobblestone"], r)
    text, step = search("a lost ring")
    r = line(ws, text, step)
    check("...and a search of their own words is ruled on those words", r["ruled"] and r["ruled"][-1]["who"] == "brin882"
          and r["ruled"][-1]["words"] == "look for a lost ring" and r["asked"] == ["look for a lost ring"], r)
    check("...each character's kept rulings are their own", "brin882" in ws.store.load_act_rulings() and ws.store.load_act_rulings().get(me.character.id),
          list(ws.store.load_act_rulings()))
finally:
    ws.player = me
    ws.store.save_player(me)

# ---- time: a ruled search is charged what the same act is charged as "other" (the act's own time, then TIME_COST["other"] by the
# turn's dispatch, nothing when the ruling left the step unsettled); each pair has the same ruling on different things
OTHER = TIME_COST["other"]
check("(search and forage have no TIME_COST of their own: the dispatch charges them nothing)", "search" not in TIME_COST and "forage" not in TIME_COST
      and OTHER > 0, TIME_COST)
RULE["cobble"] = {"sense": "yes", "why": "the lane is old", "needs": [{"kind": "thing", "name": "a loose cobble", "what": "prised out of the lane"}]}
RULE["flagstone"] = {"sense": "yes", "why": "the lane is old", "needs": [{"kind": "thing", "name": "a cracked flagstone", "what": "prised out of the lane"}]}
text, step = search("a loose cobble")
s = line(ws, text, step)
o = line(ws, "I prise up a cracked flagstone.", {"kind": "other", "summary": "prise up a cracked flagstone"})
check("time: a ruled search made in a town is charged what the same act made as 'other' is (its own time and TIME_COST['other'])",
      s["ruled"] and s["ruled"][-1]["degree"] and o["ruled"] and o["ruled"][-1]["degree"] and s["minutes"] == o["minutes"] >= OTHER,
      (s["minutes"], o["minutes"], s["ruled"], o["ruled"]))
RULE.clear()
text, step = search("a tinker's cart")
s = line(ws, text, step)
o = line(ws, "I hail a tinker's cart.", {"kind": "other", "summary": "hail a tinker's cart"})
check("...refused, the same as 'other' refused", s["ruled"] and s["ruled"][-1]["degree"] == "" and o["ruled"] and o["ruled"][-1]["degree"] == ""
      and s["asked"] and o["asked"] and s["minutes"] == o["minutes"] >= OTHER, (s["minutes"], o["minutes"], s["ruled"], o["ruled"]))
UNSETTLED["on"] = True
try:
    text, step = search("a mason's chisel")
    s = line(ws, text, step)
    o = line(ws, "I borrow a mason's chisel.", {"kind": "other", "summary": "borrow a mason's chisel"})
finally:
    UNSETTLED["on"] = False
check("...left unsettled by its ruling, charged nothing, as 'other' is", s["ruled"] and o["ruled"] and s["minutes"] == o["minutes"] == 0,
      (s["minutes"], o["minutes"], s["ruled"], o["ruled"]))

# ---------------------------------------------------------------- 2. a second safe town: a creature and footprints are ruled; a person named, a plant
ws = at("redstone", "sought_882_redstone")
for seek in ("wolves", "footprints"):
    text, step = search(seek)
    r = line(ws, text, step)
    ruled(f"redstone, 'look for {seek}'", r, ws, f"look for {seek}")
    check(f"...no tracks kept for 'look for {seek}' (a safe place has no hunt)", not ws.fresh_trail(), ws.fresh_trail())
who = next((n for n in ws.present if n.name), None) or (ws.residents[0] if ws.residents else None)
check("(redstone has a person about)", who is not None)
if who is not None:
    if who not in ws.present:
        ws.present.append(who)
    r = line(ws, f"I look for {who.name}.", {"kind": "search", "seek": who.name, "summary": f"look for {who.name}"})
    check("'look for <a person named>' stays f404: found here, never ruled", not r["ruled"] and any(who.name in t and "picking" in t for t in r["told"]), r)
for seek, why in (("silverleaf", "a growing good by its whole name"), ("wild garlic", "a growing good by its whole name"), ("herbs", "a kind foraging gathers")):
    text, step = search(seek, f"search for {seek}")
    r = line(ws, text, step)
    check(f"redstone, 'search for {seek}' forages ({why}), never ruled", r["foraged"] == [seek] and not r["ruled"] and not r["asked"], r)
check("...'search for herbs' in a town hears that nothing worth gathering grows here", any("nothing worth gathering" in t for t in r["told"]), r["told"])
text, step = search("garlic", "search for garlic")
ruled("redstone, 'search for garlic' (not a whole name: ruled, as the change says)", line(ws, text, step), ws, "search for garlic")
text, step = forage("acorns")
ruled("redstone, 'forage for acorns' where nothing grows", line(ws, text, step), ws, "forage for acorns")
text, step = forage("")
r = line(ws, text, step)
check("an empty forage where nothing grows still hears 'nothing worth gathering', never ruled", not r["ruled"] and any("nothing worth gathering" in t for t in r["told"]), r)

# ---------------------------------------------------------------- 3. a forest and farmland other than the Greywood
ws = at("blackpine_forest", "sought_882_blackpine")
for seek in ("acorns", "pine resin", "firewood", "wild mushrooms", "garlic"):
    text, step = forage(seek)
    r = line(ws, text, step)
    ruled(f"blackpine forest, 'forage for {seek}'", r, ws, f"forage for {seek}")
    check(f"...refused, its meeting rolled once before the ruling was asked (Q9) for 'forage for {seek}'", r["ruled"] and r["ruled"][-1]["degree"] == ""
          and rolls(r) == [FORAGE_ROLL] and before(r, ("roll", "While you forage,"), ("asked", f"forage for {seek}")), r)
for seek in ("herbs", "plants", "wild garlic", ""):
    text, step = forage(seek)
    gathers(f"blackpine forest, '{step['summary']}'", line(ws, text, step))

# ---- Q9: a ruled forage in a dangerous place rolls foraging's own chance of a meeting first, as gathering there does
RULE["pine resin"] = {"sense": "yes", "why": "the pines weep it", "needs": [{"kind": "thing", "name": "a lump of pine resin", "what": "off a scored trunk"}]}
text, step = forage("pine resin", "gather pine resin")
r = line(ws, text, step)
check("Q9: a ruled forage made in a dangerous place rolls foraging's own chance of a meeting, once, before the ruling is asked",
      r["ruled"] and r["ruled"][-1]["degree"] and rolls(r) == [FORAGE_ROLL] and before(r, ("roll", "While you forage,"), ("asked", "gather pine resin"))
      and r["gathered"] == 0, r)
RULE.clear()
text, step = forage("birch sap", "gather birch sap")
r = line(ws, text, step)
check("...a ruled forage refused there was rolled first too", r["ruled"] and r["ruled"][-1]["degree"] == "" and r["asked"] == ["gather birch sap"]
      and rolls(r) == [FORAGE_ROLL] and before(r, ("roll", "While you forage,"), ("asked", "gather birch sap")), r)
RULE["chestnuts"] = {"sense": "yes", "why": "the trees are laden", "needs": [{"kind": "thing", "name": "a few chestnuts", "what": "from under the trees"}]}
MEET["on"] = True
try:
    text, step = forage("chestnuts", "gather chestnuts")
    r = line(ws, text, step)
finally:
    MEET["on"] = False
check("Q9's order: a ruled forage whose meeting begins stops there: the meeting comes first, the ruling is never asked, nothing is ruled or gathered",
      r["order"][:1] == [("met", "While you forage,")] and rolls(r) == [FORAGE_ROLL] and not r["asked"] and not r["ruled"] and r["gathered"] == 0, r)
text, step = forage("chestnuts", "gather chestnuts")
r = line(ws, text, step)
check("...with no meeting, the same forage is ruled after its one roll", rolls(r) == [FORAGE_ROLL] and r["asked"] == ["gather chestnuts"]
      and before(r, ("roll", "While you forage,"), ("asked", "gather chestnuts")) and r["ruled"] and r["ruled"][-1]["degree"], r)

# ---- time: a ruled forage is charged what the same act is charged as "other"; its meeting roll spends none
RULE["hazelnuts"] = {"sense": "yes", "why": "a hazel thicket grows here", "needs": [{"kind": "thing", "name": "a pocketful of hazelnuts", "what": "from a hazel thicket"}]}
RULE["antler"] = {"sense": "yes", "why": "deer pass this way", "needs": [{"kind": "thing", "name": "a shed antler", "what": "dropped in the bracken"}]}
text, step = forage("hazelnuts", "gather hazelnuts")
s = line(ws, text, step)
o = line(ws, "I pick up a shed antler.", {"kind": "other", "summary": "pick up a shed antler"})
check("time: a ruled forage made in the wilds is charged what the same act made as 'other' is (its own time and TIME_COST['other'])",
      s["ruled"] and s["ruled"][-1]["degree"] and o["ruled"] and o["ruled"][-1]["degree"] and s["minutes"] == o["minutes"] >= OTHER,
      (s["minutes"], o["minutes"], s["ruled"], o["ruled"]))
RULE.clear()

# ---- a ruled forage whose ruling waits has had its roll, and is not rolled again when the ruling is taken up
RULE["lichen"] = DOWN
text, step = forage("lichen", "scrape lichen off the rocks")
r = line(ws, text, step)
check("a ruled forage whose ruling waits rolled its meeting first, then waits, charged the wait and what 'other' is charged",
      rolls(r) == [FORAGE_ROLL] and before(r, ("roll", "While you forage,"), ("asked", "scrape lichen off the rocks"))
      and r["ruled"] and r["ruled"][-1]["degree"] == "" and [w["words"] for w in act.waiting(ws, ws.acting)] == ["scrape lichen off the rocks"]
      and r["minutes"] == int(act.A["pending"]["minutes"]) + OTHER, (r["minutes"], act.waiting(ws, ws.acting), r))
RULE.clear()
r = line(ws, "I look around.", {"kind": "look", "summary": "look around"})
check("...taken up on the next line, it is ruled with no second roll", "scrape lichen off the rocks" in r["asked"] and not rolls(r)
      and act.waiting(ws, ws.acting) == [], (act.waiting(ws, ws.acting), r))

# ---- unchanged, pinned: a search for water in a dangerous place still hunts (the half that waits)
text, step = search("water")
r = line(ws, text, step)
check("a search for water in a dangerous place still hunts, never ruled (the dangerous half waits)",
      not r["ruled"] and not r["asked"] and any(h in ("Your search pays off:", "You follow the signs:") for _, h, *_ in r["meetings"]), r)
text, step = search("plant creatures", "search for plant creatures")
r = line(ws, text, step)
check("'search for plant creatures' in a dangerous place still hunts, never foraged or ruled (a forage word does not reach the hunt)",
      not r["ruled"] and not r["asked"] and not r["foraged"] and any(h in ("Your search pays off:", "You follow the signs:") for _, h, *_ in r["meetings"]), r)

ws = at("south_fields", "sought_882_fields")
text, step = forage("firewood")
ruled("south fields (farmland), 'forage for firewood'", line(ws, text, step), ws, "forage for firewood")
text, step = forage("herbs")
gathers("south fields, 'forage for herbs'", line(ws, text, step))

# ---------------------------------------------------------------- 4. two ruled steps in one line, the scene unchanged between them
# KNOWN, the risk doc 77 names (f885): a kept ruling is found by the whole line's words (engine/act.py ruled_key), so a first step that
# leaves the scene and all it read as they were hands its ruling to the second. act.py is the owner's to rule on first. The first is
# made by moving a person (no thing made lying here, nothing it read changed), so the per-line key is what is tested, not the scene's.
ws = at("ironvein", "sought_882_two")
guard = next(t for t in targets.targets_for(ws, ws.acting).rows if t.kind == "person")
who = guard.line.split(",")[0]
first = f"forage for moss for {who}"
RULE["moss"] = {"sense": "yes", "why": "moss grows in the shade of the walls", "changes": [{"n": 1, "target": guard.code, "becomes": "grateful"}]}
said = f"I {first} and look for a lost ring."
r = line(ws, said, {"kind": "forage", "seek": "moss", "summary": first}, {"kind": "search", "seek": "a lost ring", "summary": "look for a lost ring"})
known("two ruled steps in one line, the first made and the scene unchanged by it: each is asked on its own words, in order (owed to the "
      "act's key, doc 77 f885)", r["asked"] == [first, "look for a lost ring"] and [x["words"] for x in r["ruled"]] == [first, "look for a lost ring"],
      r["asked"] == [first] and [(x["words"], x["degree"]) for x in r["ruled"]] == [(first, "success"), ("look for a lost ring", "success")],
      "the second is never asked, and is resolved on the first's ruling", r)
RULE.clear()
with ws.operation("test", "a part to rule on"):
    kind = features.kinds_here(ws.world.places["ironvein"])[0]
    gutter = features.register(ws, "ironvein", "the stone gutter", kind, "a gutter along the lane", "known", "authored")
code = next((t.code for t in targets.targets_for(ws, ws.acting).rows if t.ref == gutter.ref), "")
RULE["moss"] = {"sense": "cost", "why": "slow work", "stakes": {"check": "perception", "hard": "fair"},
                "changes": [{"n": 1, "target": code, "becomes": "state", "state": "cleared"}]}
roll = checks.roll
checks.roll = lambda odds, rng=None, c=None: ("failure", 1)
try:
    said = "I forage for moss in the gutter and look for a lost coin."
    r = line(ws, said, {"kind": "forage", "seek": "moss", "summary": "forage for moss in the gutter"},
             {"kind": "search", "seek": "a lost coin", "summary": "look for a lost coin"})
finally:
    checks.roll = roll
    RULE.clear()
known("two ruled steps in one line, the first a rolled failure that changed nothing: each is asked on its own words, in order (owed to "
      "the act's key, doc 77 f885)", code and r["asked"] == ["forage for moss in the gutter", "look for a lost coin"]
      and [x["words"] for x in r["ruled"]] == ["forage for moss in the gutter", "look for a lost coin"],
      code and r["asked"] == ["forage for moss in the gutter"] and [(x["words"], x["degree"]) for x in r["ruled"]]
      == [("forage for moss in the gutter", "failure"), ("look for a lost coin", "failure")],
      "the second is never asked, and is resolved on the first's ruling", r)

# ---------------------------------------------------------------- 5. the found cases, last: Parth and the Greywood
ws = at("parth", "sought_882_parth")
for seek in ("a jack", "wood smoke", "anybody else hurt", "a priest"):
    text, step = search(seek)
    ruled(f"Parth, 'look for {seek}'", line(ws, text, step), ws, f"look for {seek}")
ws = at("greywood", "sought_882_greywood")
for seek in ("firewood", "dry wood", "edible mushrooms", "moss"):
    text, step = forage(seek)
    ruled(f"the Greywood, 'forage for {seek}'", line(ws, text, step), ws, f"forage for {seek}")

check("no act_ruling was asked inside an operation's transaction in any of it", "act_ruling" not in operation.legacy(), operation.legacy())
GAME["g"].close()
act.act = real_act
held()
check("nothing of it stays in the process", simlib.residue() == {}, simlib.residue())
print(("\nALL PASS" + (" but the KNOWN below" if owed else "") if not bad else f"\nFAILED ({len(bad)}): " + "; ".join(bad)), file=sys.__stdout__)
if owed:
    print(f"KNOWN ({len(owed)}), not passing, owed to a fix not yet made: " + "; ".join(owed), file=sys.__stdout__)
sys.exit(1 if bad else 0)
