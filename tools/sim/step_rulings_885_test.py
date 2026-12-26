"""(f885) Two improvised steps of one line each get their own ruling (docs/design/77_engine_fault_fixes.md, f885; found by f882's two
KNOWN checks). A kept ruling was found by the whole line's words (engine/act.py ruled_key), so the second improvised step of a line
built the first's key and was resolved on the first's ruling, never asked; two that both waited were kept as one act, the first lost;
and the second taken up later was kept under the first's key. Each step that enters the ruling now keys by its ordinal among the
line's steps that entered it: the first keys as before, so a line of one improvised step finds what it found. The owner's guard
(2026-12-06, "Guard it"): a line's later ruled step reuses a kept ruling only one kept for its own words, else it is asked afresh;
the first is unguarded, as before.
Held away from f882's places. In Willowmead: the second step is asked on its own words whether the first was made changing nothing
it read, made with a change, or refused; the same line typed again asks nothing and gives each step its own kept ruling, also when a
move is read in front of them; a line of one improvised step keys exactly as before and is reused as before. In Eldervale, the guard:
the line's first step reworded still reuses its ruling; a later step reworded is asked afresh, and the one first worded keeps its
own; a step read as something else drops out, and the step after it, now numbered where it stood, is asked, never handed its
ruling. In Frostholm: an act then a search ruled on its subject (f882's caller) key apart; two steps that both wait both wait, both
are taken up and neither overwrites the other's kept ruling; a second character stood beside the first keys their steps apart, each
their own. A real turn throughout (the second character's steps each in a restartable attempt, as the turn runs a step), so every
ruling is asked outside the operation (engine/asked.py) and its attempt run again from its start.
Run: python tools/sim/step_rulings_885_test.py"""
import re
import sys
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 5)
simlib.install(stub)
shown = simlib.quiet_console()
import config
config.AUDIT_ENABLED = False                          # the reading is the plan the test hands over: what the engine does with it is the point
from engine import act, clock, ledger, operation, targets
from llm.contracts import ActionIntent
from llm.gateway import LLMError

bad = []
def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok: bad.append(n)


YES = {"sense": "yes", "why": "easy enough", "needs": [], "requires": [], "uses": [], "changes": [], "works": "You do it."}


def MADE(u):
    """A yes that is made and leaves nothing a kept ruling reads changed: someone here is left grateful (a person's feeling; the
    targets read a person by where they are)."""
    code = re.search(r"^\s+(p\d+) ", u, re.M)
    return {**YES, "changes": [{"n": 1, "target": code.group(1), "becomes": "grateful"}]} if code else YES


NO = {"sense": "no", "why": "not here", "answer": "Nothing comes of it.", "instead": ["look around"]}
DOWN = "the model is down"                            # a ruling the stub cannot give: the act waits for one
RULE: dict = {}                                       # a word of THE PLAYER TRIES -> the ruling the stub gives; else NO
ASKED, RULED, LOG, MOVED, EVERY_CALL = [], [], [], [], []


def ruling_for(u, k):
    """The stub's act ruling, by the words the request says the player tries; every ask recorded."""
    m = re.search(r"THE PLAYER TRIES: (.*)", u)
    said = m.group(1).strip() if m else ""
    ASKED.append(said)
    r = next((r for w, r in RULE.items() if w in said.lower()), NO)
    r = r(u) if callable(r) else r
    if r == DOWN:
        raise LLMError(DOWN)
    return r


stub.a_ActRuling = ruling_for
real_chat = simlib.below()


def chat(**k):
    call = (k["format"].get("title"), operation.current().kind if operation.current() else None)
    LOG.append(call)
    EVERY_CALL.append(call)                           # the whole test's, never cleared
    return real_chat.chat(**k)


held = simlib.stand_in(chat=chat, embed=None, name="step_rulings_885_spy")
real_act = act.act


def spy_act(ws_, who, words, text, **kw):
    out = real_act(ws_, who, words, text, **kw)
    RULED.append((who, words, out))
    return out


act.act = spy_act
GAME = {}


def at(where: str, name: str):
    """A fresh campaign standing at `where` at the start of the afternoon (one period long enough for the lines that reuse a ruling),
    no meeting begun, every move it makes watched."""
    if GAME.get("g"):
        GAME["g"].close()
    g = simlib.campaign(name, seed=5, location=where, minutes=300)
    ws = g.scene
    ws.maybe_encounter = lambda *a, **k: False
    ws.enter(where)
    real_move = ws.on_move

    def move(intent, text):
        MOVED.append(intent.destination)
        return real_move(intent, text)
    ws.on_move = move
    GAME.update(g=g, ws=ws)
    return ws


def outcome(ws) -> dict:
    return {"asked": list(ASKED), "ruled": [(w, bool(d)) for _, w, d in RULED], "who": [x for x, _, _ in RULED], "moved": list(MOVED),
            "log": list(LOG), "period": clock.period(ws.minutes)}


def line(ws, text: str, *steps: dict) -> dict:
    """One line through the real turn, the reading handed over as `steps`: what was asked, what each act was ruled (its words and
    whether it was made), who acted, the moves made, the clock's period after it."""
    for x in (ASKED, RULED, LOG, MOVED):
        x.clear()
    stub.plan = [dict(s) for s in steps]
    ws.turn(text)
    return outcome(ws)


def beside(ws, who: str, text: str, *steps: dict) -> dict:
    """The line's improvised steps acted by a character stood beside the scene's (simlib.stood_beside), each run as the turn runs a
    step (scenes/world.py run_step): in a restartable attempt that holds the plan, with the step and its plan set."""
    for x in (ASKED, RULED, LOG, MOVED):
        x.clear()
    ledger.begin()
    plan = [ActionIntent(**s) for s in steps]
    for i in range(len(plan)):
        def body(op, i=i):
            ws.step, ws.plan_now = plan[i], plan
            return act.act(ws, who, plan[i].summary or text, text)
        ws.asked_operation(f"action:{plan[i].kind}", text, body, keep=plan)
    ws.step = None
    return outcome(ws)


def kept(ws, who: str, text: str) -> tuple:
    """This character's kept rulings for the line's words: the sense of the one under today's key (the line's words alone), and the
    senses of any other for the same words, in the order kept."""
    k = act.words_key(text)
    rows = [r for r in ws.store.load_act_rulings().get(who) or [] if r["key"] == k or r["key"].startswith(k + "|")]
    return [r["ruling"]["sense"] for r in rows if r["key"] == k], [r["ruling"]["sense"] for r in rows if r["key"] != k]


def other(summary: str) -> dict:
    return {"kind": "other", "summary": summary}


def someone_here(ws, where: str) -> None:
    check(f"({where} has someone about, for a ruling made that changes nothing it read)",
          any(t.kind == "person" for t in targets.targets_for(ws, ws.acting).rows))


# ---------------------------------------------------------------- 1. Willowmead: the second step is never resolved on the first's ruling
ws = at("willowmead", "step_rulings_885_willowmead")
me = ws.acting
someone_here(ws, "willowmead")
WHISTLE, CARVE = "whistle a reel for the geese", "carve my mark on the stile"
said = f"I {WHISTLE} and {CARVE}."
RULE.update({"whistle": MADE, "carve": NO})
r1 = line(ws, said, other(WHISTLE), other(CARVE))
check("willowmead, the first made changing nothing it read: each step is asked on its own words, in order", r1["asked"] == [WHISTLE, CARVE], r1)
check("...the second never resolved on the first's ruling: the first made, the second refused on its own",
      r1["ruled"] == [(WHISTLE, True), (CARVE, False)], r1["ruled"])
check("...two rulings kept for the line: the first under today's key, the second apart", kept(ws, me, said) == (["yes"], ["no"]), kept(ws, me, said))
r2 = line(ws, said, other(WHISTLE), other(CARVE))
check("the same line typed again asks nothing and gives each step its own kept ruling",
      r2["asked"] == [] and r2["ruled"] == [(WHISTLE, True), (CARVE, False)] and r2["period"] == r1["period"], r2)
r3 = line(ws, said, {"kind": "move", "destination": "willowmead", "summary": "head into Willowmead"}, other(WHISTLE), other(CARVE))
check("the same line typed again, read with a move in front, asks nothing and gives each step its own kept ruling",
      r3["moved"] == ["willowmead"] and r3["asked"] == [] and r3["ruled"] == [(WHISTLE, True), (CARVE, False)] and r3["period"] == r1["period"], r3)
check("...and no ruling more was kept for it", kept(ws, me, said) == (["yes"], ["no"]), kept(ws, me, said))

# ---- a line of one improvised step keys and is reused exactly as before
RULE.clear()
HUM = "hum a slow hymn under my breath"
alone = f"I {HUM}."
RULE["hymn"] = MADE
r1 = line(ws, alone, other(HUM))
rows = [r for r in ws.store.load_act_rulings().get(me) or [] if r["key"].startswith(act.words_key(alone))]
check("one improvised step: asked once, made, kept under the line's words alone, today's key exactly, with nothing more kept",
      r1["asked"] == [HUM] and r1["ruled"] == [(HUM, True)] and [r["key"] for r in rows] == [act.words_key(alone)]
      and not any("step" in r for r in rows), (r1, rows))
r2 = line(ws, alone, other(HUM))
r3 = line(ws, alone, {"kind": "move", "destination": "willowmead", "summary": "head into Willowmead"}, other(HUM))
check("...typed again it asks nothing, nor with a move read in front of it", r2["asked"] == [] and r2["ruled"] == [(HUM, True)]
      and r3["moved"] == ["willowmead"] and r3["asked"] == [] and r3["ruled"] == [(HUM, True)] and r3["period"] == r1["period"], (r2, r3))

# ---- the first made with a change the scene reads (a thing now lies here), the second refused: each kept apart all the same
RULE.clear()
WEAVE, JUGGLE = "weave a crown of willow withies", "juggle three windfall apples"
RULE.update({"weave": {**YES, "needs": [{"kind": "thing", "name": "a crown of willow withies", "what": "green withies woven into a ring",
                                         "where": "on the bank where you sit"}]}, "juggle": NO})
said = f"I {WEAVE} and {JUGGLE}."
r = line(ws, said, other(WEAVE), other(JUGGLE))
check("the first made with a change: each step is asked on its own words, the second refused on its own",
      r["asked"] == [WEAVE, JUGGLE] and r["ruled"] == [(WEAVE, True), (JUGGLE, False)], r)
check("...and both rulings kept, the second never over the first's (the scene's change does not hide it)",
      kept(ws, me, said) == (["yes"], ["no"]), kept(ws, me, said))

# ---- the first refused, the second made
RULE.clear()
BANG, SING = "bang on the trough with my fist", "sing the harvest song"
RULE.update({"bang": NO, "sing": MADE})
said = f"I {BANG} and {SING}."
r = line(ws, said, other(BANG), other(SING))
check("the first refused: each step is asked on its own words, the second made on its own",
      r["asked"] == [BANG, SING] and r["ruled"] == [(BANG, False), (SING, True)], r)

# ---------------------------------------------------------------- 2. Eldervale: the owner's guard on a line's later steps
RULE.clear()
ws = at("eldervale", "step_rulings_885_eldervale")
me = ws.acting
someone_here(ws, "eldervale")
TAP, SKETCH = "tap the bark of the great oak", "sketch the carved archway"
RULE.update({"tap": MADE, "sketch": NO, "draw": MADE})
said = f"I {TAP} and {SKETCH}."
r1 = line(ws, said, other(TAP), other(SKETCH))
check("eldervale: a line of two improvised steps, each asked and ruled on its own", r1["asked"] == [TAP, SKETCH]
      and r1["ruled"] == [(TAP, True), (SKETCH, False)], r1)
TAP2 = "rap on the bark of the great oak"
r = line(ws, said, other(TAP2), other(SKETCH))
check("the same line typed again, its first step read in other words: still reused as before (the first is unguarded), the second its own",
      r["asked"] == [] and r["ruled"] == [(TAP2, True), (SKETCH, False)] and r["period"] == r1["period"], r)
SKETCH2 = "draw the carved archway"
r = line(ws, said, other(TAP), other(SKETCH2))
check("...its second step read in other words: asked afresh on them, never handed the first wording's ruling (the cost the owner took)",
      r["asked"] == [SKETCH2] and r["ruled"] == [(TAP, True), (SKETCH2, True)], r)
check("...kept beside the first wording's, which it does not replace", kept(ws, me, said) == (["yes"], ["no", "yes"]), kept(ws, me, said))
r = line(ws, said, other(TAP), other(SKETCH))
check("...and the line read as first again asks nothing, each step its own ruling", r["asked"] == [] and r["ruled"] == [(TAP, True), (SKETCH, False)]
      and r["period"] == r1["period"], r)
TRACE, PLUCK, BIRDS = "trace the runes on the waystone", "pluck a leaf from the silver tree", "whistle to the songbirds"
RULE.update({"runes": MADE, "leaf": NO, "songbirds": MADE})
said = f"I {TRACE}, {PLUCK} and {BIRDS}."
r1 = line(ws, said, other(TRACE), other(PLUCK), other(BIRDS))
check("a line of three improvised steps: each asked and ruled on its own", r1["asked"] == [TRACE, PLUCK, BIRDS]
      and r1["ruled"] == [(TRACE, True), (PLUCK, False), (BIRDS, True)], r1)
r = line(ws, said, other(TRACE), {"kind": "look", "summary": "look over the waystone"}, other(BIRDS))
check("typed again with its second step read as something else: the third, now numbered where the second stood, is asked on its own "
      "words, never handed the second's ruling", r["asked"] == [BIRDS] and r["ruled"] == [(TRACE, True), (BIRDS, True)]
      and r["period"] == r1["period"], r)

# ---------------------------------------------------------------- 3. Frostholm: another caller, the waiting path, a second character
RULE.clear()
ws = at("frostholm", "step_rulings_885_frostholm")
me = ws.acting
someone_here(ws, "frostholm")
KNOCK, MITTEN = "knock on the longhall door", "look for a dropped mitten"
RULE.update({"knock": MADE, "mitten": NO})
said = f"I {KNOCK} and {MITTEN}."
r = line(ws, said, other(KNOCK), {"kind": "search", "seek": "a dropped mitten", "summary": MITTEN})
check("frostholm, an act then a search ruled on its subject: each asked on its own words, each ruled on its own",
      r["asked"] == [KNOCK, MITTEN] and r["ruled"] == [(KNOCK, True), (MITTEN, False)], r)
check("...each kept apart", kept(ws, me, said) == (["yes"], ["no"]), kept(ws, me, said))

# ---- two steps that both wait: both wait, both are taken up, neither overwrites the other's kept ruling
RULE.clear()
CHALK, KNOT = "chalk a rune on the lintel", "knot a red thread around the gatepost"
RULE.update({"chalk": DOWN, "thread": DOWN})
said = f"I {CHALK} and {KNOT}."
r1 = line(ws, said, other(CHALK), other(KNOT))
check("two improvised steps whose rulings cannot be made: both wait, in order, neither lost",
      list(dict.fromkeys(r1["asked"])) == [CHALK, KNOT] and [w["words"] for w in act.waiting(ws, me)] == [CHALK, KNOT], (r1["asked"], act.waiting(ws, me)))
RULE.update({"chalk": MADE, "thread": NO})
r = line(ws, "I look around.", {"kind": "look", "summary": "look around"})
check("...the first is taken up at the next line, asked on its own words; the second still waits",
      CHALK in r["asked"] and KNOT not in r["asked"] and [w["words"] for w in act.waiting(ws, me)] == [KNOT], (r["asked"], act.waiting(ws, me)))
r = line(ws, "I look around again.", {"kind": "look", "summary": "look around again"})
check("...then the second, on its own words; none waits", KNOT in r["asked"] and CHALK not in r["asked"] and act.waiting(ws, me) == [],
      (r["asked"], act.waiting(ws, me)))
check("...neither overwrote the other's kept ruling: the first's under today's key, the second's apart", kept(ws, me, said) == (["yes"], ["no"]),
      kept(ws, me, said))
r2 = line(ws, said, other(CHALK), other(KNOT))
check("...and the line typed again asks nothing and gives each step its own ruling (the second taken up was kept for its own words)",
      r2["asked"] == [] and r2["ruled"] == [(CHALK, True), (KNOT, False)] and r2["period"] == r1["period"], r2)

# ---- a second character stood beside the first: their steps key apart, each their own
simlib.stood_beside(ws, "brin885")
try:
    r = beside(ws, "brin885", said, other(CHALK), other(KNOT))
    check("a second character's same line is asked for them, each step on its own words, never on the first character's rulings",
          ws.acting == me and r["asked"] == [CHALK, KNOT] and set(r["who"]) == {"brin885"} and r["ruled"] == [(CHALK, True), (KNOT, False)], r)
    check("...their two rulings kept apart, under their own id", kept(ws, "brin885", said) == (["yes"], ["no"]), kept(ws, "brin885", said))
    check("...and the first character's left as they were", kept(ws, me, said) == (["yes"], ["no"]), kept(ws, me, said))
    r = beside(ws, "brin885", said, other(CHALK), other(KNOT))
    check("...and the second character's line again asks nothing, each step its own", r["asked"] == [] and r["ruled"] == [(CHALK, True), (KNOT, False)], r)
finally:
    del ws.player_of

check("in all of it, every act ruling was asked outside an operation's transaction",
      ("ActRuling", None) in EVERY_CALL and not any(t == "ActRuling" and k is not None for t, k in EVERY_CALL)
      and "act_ruling" not in operation.legacy(), ([c for c in EVERY_CALL if c[0] == "ActRuling"], operation.legacy()))
GAME["g"].close()
act.act = real_act
held()
check("nothing of it stays in the process", simlib.residue() == {}, simlib.residue())
print("\nALL PASS" if not bad else f"\nFAILED ({len(bad)}): " + "; ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
