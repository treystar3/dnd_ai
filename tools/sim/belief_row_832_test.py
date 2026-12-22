"""(f832) A ruling's change of belief is kept as the person's own experience, not as something told (docs/design/42 R6, the gate on
measuring the pair, writer (b)). When an act's or a situation's ruling says a person now believes or doubts because of what a character
did, the one writer (engine/situation_parts.py, called by engine/act.py _person and by keep_changes) keeps a row of kind experienced,
from themselves, about that character by id, in words that hold the slot for the character ({them}, read as "the stranger" until a
name is known), never the character's real name; what they now believe stays in the situation part's own record. The warning a
ruling keeps stays a told row from the one who warned, with the slot for the one warned about. Played through the real act at two
places with different people (a person outside a situation, a situation's parts), for a second character beside the scene's own, in
a reply's request with recall.attributed on, and against the townsperson's cap of each kind.
Run: python tools/sim/belief_row_832_test.py"""
import sys
import types
import random
sys.path.insert(0, ".")
sys.path.insert(0, "tools")
import simlib
stub = simlib.Stub("warrior", 832)
simlib.install(stub)
simlib.quiet_console()
from engine import act, checks, memory, pulse, situation_parts, situations, streams, targets
from npc.models import NPC
from llm.contracts import SituationParts

bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


def check_that(n, fn, x=lambda: ""):
    """A check whose reading may itself fail: that is a failure, with its reason."""
    try:
        good = bool(fn())
    except Exception as e:
        good, x = False, (lambda e=e: f"{type(e).__name__}: {e}")
    try:
        shown = "" if good else x()
    except Exception as e:
        shown = f"{type(e).__name__}: {e}"
    check(n, good, shown)


checks.roll = lambda odds, rng=None, c=None: ("success", 1)       # the dice are not what is under test
RU = situation_parts.S["rulings"]
POOLS = RU["beliefs"]
SLOT = "{them}"
# the pools as they stood before f832 (d8bb34d), to pin that every pick lands on the same index; two lines were reworded at the owner's word
PARENT = {"believes": ["{name} has me believing it now", "I believe what {name} told me", "What {name} said holds, I think", "{name} convinced me"],
          "doubts": ["I doubt what I was told, after {name}", "{name} has me doubting it", "After {name}, I am not so sure of it", "{name} made me wonder"]}
REWORDED = {("believes", 1), ("believes", 2)}

MADE = []                                                     # every memory made, as the writer handed it to engine/memory.py keep
_real_keep = memory.keep


def _spy(npc, text, **k):
    m = _real_keep(npc, text, **k)
    MADE.append({"holder": getattr(npc, "id", ""), "kind": m.kind, "source": m.source, "subject": m.subject, "about": m.about, "text": m.text})
    return m


memory.keep = _spy


def raw(store, holder: str) -> list[dict]:
    """A person's rows as stored, the slot unread."""
    cols = ("kind", "text", "subject", "source", "about", "times", "importance", "minute")
    with store._lock:
        got = store._db.execute(f"SELECT {', '.join(cols)} FROM npc_memory WHERE npc_id = ? AND forgotten = 0 ORDER BY id", (holder,)).fetchall()
    return [dict(zip(cols, r)) for r in got]


def index(key: str, n: int) -> int:
    """The index the writer's pick lands on for this key (engine/situation_parts.py _pick: streams.fixed("register", key))."""
    return streams.fixed("register", key).choice(range(n))


def reads_right(text: str) -> bool:
    """Written with the slot, rendered as the stranger, "The stranger" where it opens the line."""
    out = memory.render(text)
    return SLOT in text and "{" not in out and "the stranger" in out.lower() and (not text.startswith(SLOT) or out.startswith("The stranger"))


# ---------------------------------------------------------------- the data: the pools keep their order and length
check("the pools keep their order and length; only believes' two reworded lines differ from the parent's",
      all(len(POOLS[w]) == len(PARENT[w]) for w in PARENT) and set(POOLS) == set(PARENT)
      and all((POOLS[w][i] != PARENT[w][i]) == ((w, i) in REWORDED) for w in PARENT for i in range(len(PARENT[w]))), POOLS)
check("...each line holds the slot for the one who moved them once, and nothing else to fill",
      all(line.count("{") == 1 and line.count("{name}") == 1 for w in POOLS for line in POOLS[w]), POOLS)
keys = [f"act:someone:{600 + i}:{i % 5 + 1}" for i in range(200)] + [f"th:{i % 7 + 1}:{900 + i}" for i in range(200)]
check("for any key the pick lands on the same index in the data's pool as in the parent's",
      all(POOLS[w].index(situation_parts._pick(POOLS[w], k)) == PARENT[w].index(situation_parts._pick(PARENT[w], k)) for w in PARENT for k in keys))

# ---------------------------------------------------------------- the campaign: two places, different people
g = simlib.campaign("belief_row_832", seed=7, location="parth_temple")
ws, store, world = g.scene, g.store, g.scene.world
ACT = ws.acting
NAME = ws.player.character.name
store.save_world_state({**pulse.empty_state(ws.minutes), **(store.load_world_state() or {})})


def go(pid: str) -> list:
    ws.player.location = pid
    ws.enter(pid)
    return sorted(ws.present, key=lambda n: n.id)


def acted(text: str, ruling: dict, actor: str = "", here=None):
    """An act played through the act's whole loop (engine/act.py act), as the scene's own character or another by id."""
    if here is not None:
        ws.present = list(here)
    stub.act_ruling = ruling
    with ws.operation("action:other", text) as op:
        if actor:
            act.act(ws, actor, text, text)
        else:
            ws.on_other(types.SimpleNamespace(kind="other", summary=text), text)
    stub.act_ruling = None
    return op


def code_of(T, ref: str, prefix: str = "p") -> str:
    return next(t.code for t in T.rows if t.ref == ref and t.code.startswith(prefix))


TEMPLE = go("parth_temple")
check("(the temple holds two people to move)", len(TEMPLE) >= 2, [n.id for n in TEMPLE])
PRIEST, ACOLYTE = TEMPLE[0], TEMPLE[1]
T = targets.targets_for(ws, ACT)
MADE.clear()
op = acted("I show them the temple's own ledger, open at the page.",
           {"sense": "cost", "why": "a page in their own hand", "stakes": {"check": "persuasion", "hard": "fair"},
            "changes": [{"n": 1, "target": code_of(T, PRIEST.id), "becomes": "believes", "because": "evidence"},
                        {"n": 2, "target": code_of(T, ACOLYTE.id), "becomes": "doubts", "because": "evidence"}]}, here=TEMPLE)
check("(the act stood)", op.state == "committed", op.state)
FIRST = [dict(m) for m in MADE if m["about"] == f"act:{PRIEST.id}"]


def one_row(holder: str, about: str) -> list:
    return [r for r in raw(store, holder) if r["about"] == about]


for who, word in ((PRIEST, "believes"), (ACOLYTE, "doubts")):
    rows = one_row(who.id, f"act:{who.id}")
    r = rows[0] if rows else {}
    check(f"[outside a situation, {word}] the act's ruling leaves exactly one row: experienced, from themselves, about the acting "
          "character by id, its own about", len(rows) == 1 and r.get("kind") == "experienced" and r.get("source") == "self"
          and r.get("subject") == ACT, rows)
    check(f"[outside a situation, {word}] ...and no row of a claim's kind is kept or made for it",
          not [x for x in raw(store, who.id) if x["kind"] in memory.CLAIMS and x["about"].startswith("act:")]
          and not [m for m in MADE if m["holder"] == who.id and m["kind"] in memory.CLAIMS], [m for m in MADE if m["holder"] == who.id])
    k = index(f"act:{who.id}:{r.get('minute')}:{1 if word == 'believes' else 2}", len(POOLS[word]))
    check(f"[outside a situation, {word}] ...its words are the pool's line at the index the old code picked, with the slot, never the name",
          r.get("text") == POOLS[word][k].format(name=SLOT) and NAME not in r.get("text", ""), (r.get("text"), k, POOLS[word]))
    check(f"[outside a situation, {word}] ...rendered, it reads the stranger", r and reads_right(r["text"]), r.get("text"))

# ---------------------------------------------------------------- the line a reply's request carries for the row, with the key on
REQ = []
real = simlib.below()


def chat(**k):
    if k["format"].get("title") == "NPCReply":
        REQ.append(k["messages"][1]["content"])
    return real.chat(**k)


spy = simlib.stand_in(chat=chat)
LEAD = memory.caps()["recall"]["leads"]["first_hand"]
was = memory.override({"recall.attributed": True})
try:
    stub.plan = [{"kind": "talk", "target": PRIEST.id, "speech": "Did the page settle it for you?"}]
    ws.present = list(TEMPLE)
    ws.turn(f'I say to {PRIEST.name}, "Did the page settle it for you?"')
    stub.plan = None
finally:
    memory.override(was)
    spy()
mine = [q for q in REQ if q.split("\n", 1)[0].startswith(f"YOU ARE: {PRIEST.name},") or f"YOU ARE: {PRIEST.name}," in q]
belief = one_row(PRIEST.id, f"act:{PRIEST.id}")
check("[a reply] with recall.attributed on, the whole reply's request carries the row with the first hand lead (memory.yaml's words)",
      mine and belief and f"({LEAD}): {memory.render(belief[0]['text'])}" in mine[-1],
      (belief, [ln for ln in (mine[-1] if mine else "").splitlines() if "stranger" in ln.lower()]))
check("[a reply] ...and the key is put back after", memory.overrides() == {} and memory.attributed() is False)

# ---------------------------------------------------------------- a second character moves the same person
second = simlib.stood_beside(ws, "vessa")                     # (rule 8) a record behind player_of, under its own id and name
second.character.name = "Vessa Crane"
T2 = targets.targets_for(ws, "vessa")
before = [dict(r) for r in one_row(PRIEST.id, f"act:{PRIEST.id}")]
MADE.clear()
op2 = acted("I set the second ledger beside the first, the same hand on both.",
            {"sense": "cost", "why": "the same hand", "stakes": {"check": "persuasion", "hard": "fair"},
             "changes": [{"n": 1, "target": code_of(T2, PRIEST.id), "becomes": "believes", "because": "evidence"}]}, actor="vessa", here=TEMPLE)
check("(the second character's act stood)", op2.state == "committed", op2.state)
kept_rows = FIRST + [m for m in MADE if m["about"] == f"act:{PRIEST.id}"]
check("[two characters] each row the writer keeps is its own character's, by id: the scene's own and the second's (never ws.player)",
      [(m["holder"], m["subject"]) for m in kept_rows] == [(PRIEST.id, ACT), (PRIEST.id, "vessa")]
      and all(m["kind"] == "experienced" and m["source"] == "self" for m in kept_rows), kept_rows)
check("[two characters] ...and neither holds either character's name", kept_rows
      and not any(nm in m["text"] for m in kept_rows for nm in (NAME, "Vessa Crane")), kept_rows)
after = one_row(PRIEST.id, f"act:{PRIEST.id}")
check("[two characters] (f926) the second's row is its own: two rows, each with its own subject, each times as written (storage/campaign.py "
      "_keep_row counts a memory up only on a row about the same one)",
      len(after) == 2 and [r["subject"] for r in after] == [ACT, "vessa"] and after[0]["times"] == before[0]["times"]
      and after[1]["times"] == 1 and after[0]["text"] == before[0]["text"],
      (before, after))
del ws.player_of

# ---------------------------------------------------------------- every line of both pools, through the real writers
pool_rows = {}
P = targets.targets_for(ws, ACT)
prow = next(t for t in P.rows if t.ref == ACOLYTE.id and t.code.startswith("p"))
MADE.clear()
for w in POOLS:
    hit = {}
    for n in range(1, 400):
        i = index(f"act:{ACOLYTE.id}:{ws.minutes}:{n}", len(POOLS[w]))
        if i not in hit:
            hit[i] = n
            act._person(ws, ACT, prow, types.SimpleNamespace(becomes=w, n=n))
        if len(hit) == len(POOLS[w]):
            break
    pool_rows[w] = sorted(hit)
by_line = {m["text"] for m in MADE if m["holder"] == ACOLYTE.id}
check("[every line, engine/act.py] the writer wrote each line of both pools, each with the slot, read as the stranger, never the name",
      all(pool_rows[w] == list(range(len(POOLS[w]))) for w in POOLS) and len(by_line) == sum(len(v) for v in POOLS.values())
      and all(reads_right(t) and NAME not in t for t in by_line), sorted(by_line))
check("[every line, engine/act.py] ...each the data's own line with the slot in it",
      by_line == {line.format(name=SLOT) for w in POOLS for line in POOLS[w]}, sorted(by_line))

# ---------------------------------------------------------------- a situation's parts, at another place, other people
PLOUGH = go("tilted_plough")
check("(the inn holds three people to make a situation's parts of)", len(PLOUGH) >= 3, [n.id for n in PLOUGH])
INN, SERVER, COOK = PLOUGH[0], PLOUGH[1], PLOUGH[2]
TID = "th832"
with ws.operation("test", "a quarrel at the inn") as op_:
    st = store.load_world_state() or {}
    for k_, v_ in pulse.empty_state(ws.minutes).items():
        st.setdefault(k_, v_)
    th = {"id": TID, "title": "The quarrel at the inn", "tier": "rare", "place": "tilted_plough", "times": [ws.minutes, ws.minutes + 9 * 1440],
          "status": "active", "made": ws.minutes, "clues": [], "paths": [], "stage": 0, "stages": [{"description": "A quarrel.", "effects": []}],
          "kind": "unrest", "groups": ["everyone"], "fallout": {"description": "The inn is shut.", "effects": []}}
    st.setdefault("threads", []).append(th)
    prop = {"people": [{"who": INN.id, "stake": "harmed", "want": "safety"}, {"who": SERVER.id, "stake": "can_fix", "want": "safety"},
                       {"who": COOK.id, "stake": "gains", "want": "safety"}],
            "conditions": [{"on": "tilted_plough", "kind": "danger", "label": "a brawl brewing in the common room", "by": "the drinkers",
                            "by_kind": "group"}]}
    acc, _ = situations.check(SituationParts.model_validate(prop), store, world, "rare", random.Random(832), town=pulse.town_of(world, "tilted_plough"),
                              ways=False, now=ws.minutes, players=(ACT,))
    situation_parts.register(store, world, st, th, acc, ws.minutes, catalog=ws.catalog, ways=False)
    store.save_world_state(st)
th = pulse.thread_of(store.load_world_state(), TID)
num = {a.get("who"): i + 1 for i, a in enumerate(th.get("parts") or []) if a.get("kind") == "person"}
check("(the situation: the three people are its parts)", all(x.id in num for x in (INN, SERVER, COOK)), th.get("parts"))
T3 = targets.targets_for(ws, ACT)
sit = next(t.code for t in T3.rows if t.kind == "situation" and t.ref == TID)
part_code = lambda who: f"{sit}.{num[who.id]}"
MADE.clear()
op3 = acted("I set the tally board on the bar and show them the sums.",
            {"sense": "cost", "why": "the sums are plain", "stakes": {"check": "persuasion", "hard": "fair"},
             "changes": [{"n": 1, "target": part_code(INN), "becomes": "believes", "because": "words"},
                         {"n": 2, "target": part_code(SERVER), "becomes": "doubts", "because": "words"}]}, here=PLOUGH)
check("(the act on the situation stood)", op3.state == "committed", op3.state)
th = pulse.thread_of(store.load_world_state(), TID)
for who, word, n in ((INN, "believes", 1), (SERVER, "doubts", 2)):
    k = num[who.id]
    about = f"belief:{TID}:{k}"
    rows = one_row(who.id, about)
    r = rows[0] if rows else {}
    check(f"[a situation's part, {word}] keep_changes leaves exactly one row: experienced, from themselves, about the acting character "
          "by id, its own about", len(rows) == 1 and r.get("kind") == "experienced" and r.get("source") == "self" and r.get("subject") == ACT, rows)
    check(f"[a situation's part, {word}] ...and no row of a claim's kind is kept or made for it",
          not [x for x in raw(store, who.id) if x["kind"] in memory.CLAIMS and x["about"].startswith("belief:")]
          and not [m for m in MADE if m["holder"] == who.id and m["kind"] in memory.CLAIMS], [m for m in MADE if m["holder"] == who.id])
    i = index(f"{TID}:{n}:{r.get('minute')}", len(POOLS[word]))
    check(f"[a situation's part, {word}] ...its words are the pool's line at the index the old code picked, with the slot, never the name",
          r.get("text") == POOLS[word][i].format(name=SLOT) and NAME not in r.get("text", "") and reads_right(r.get("text", "")),
          (r.get("text"), i))
    rec = ((th["parts"][k - 1].get("beliefs") or {}).get(ACT) or [])
    check(f"[a situation's part, {word}] ...and the part's own record holds what they now believe, by the character's id, as before",
          rec == [{"becomes": word, "about": 0, "minute": r.get("minute")}], th["parts"][k - 1])

# ---- the warning a ruling keeps: told, from the one who warned, the slot for the one warned about
MADE.clear()
op4 = acted("I tell the cook what the drinkers mean to do to the innkeeper.",
            {"sense": "cost", "why": "the cook has seen it coming", "stakes": {"check": "persuasion", "hard": "fair"},
             "changes": [{"n": 1, "target": part_code(COOK), "becomes": "warns", "who": part_code(COOK), "about": part_code(INN), "because": "words"}]},
            here=PLOUGH)
warned = [r for r in raw(store, INN.id) if r["about"].startswith(f"warned:{TID}:")]
w0 = warned[0] if warned else {}
check("(the warning stood)", op4.state == "committed" and len(warned) == 1, (op4.state, warned))
wi = index(f"{TID}:1:{w0.get('minute')}", len(RU["warned"]))
check("[the warning] still told, from the one who warned, about the acting character by id",
      w0.get("kind") == "told" and w0.get("source") == COOK.id and w0.get("subject") == ACT, w0)
check("[the warning] ...the one warned about is the slot, never the name: the warner named, the character read as the stranger",
      w0.get("text") == RU["warned"][wi].format(name=COOK.name, who=SLOT) and NAME not in w0.get("text", "") and reads_right(w0.get("text", "")),
      (w0.get("text"), wi))
check("[the warning] ...every line of the warned pool written so reads the stranger for the one warned about",
      all(reads_right(line.format(name=COOK.name, who=SLOT)) for line in RU["warned"]))

# ---- every line of both pools through keep_changes
MADE.clear()
state = store.load_world_state()
th = pulse.thread_of(state, TID)
t_now = int(ws.minutes)
for w in POOLS:
    hit = {}
    for n in range(10, 400):
        i = index(f"{TID}:{n}:{t_now}", len(POOLS[w]))
        if i not in hit:
            hit[i] = n
            situation_parts.keep_changes(ws, state, th, {"by": ACT, "kind": "acted"},
                                         [{"n": n, "part": num[SERVER.id], "who": 0, "becomes": w, "about": 0}])
        if len(hit) == len(POOLS[w]):
            break
by_line = {m["text"] for m in MADE if m["holder"] == SERVER.id}
check("[every line, keep_changes] the writer wrote each line of both pools, each the data's own line with the slot, read as the stranger",
      by_line == {line.format(name=SLOT) for w in POOLS for line in POOLS[w]} and all(reads_right(t) and NAME not in t for t in by_line),
      sorted(by_line))

# ---------------------------------------------------------------- the townsperson's cap: trimmed with the experienced rows
CAP_ID = "cap_832"
store.save_npc(NPC(id=CAP_ID, name="Orla Fenn", gender="female", people="human", role="farmer", location="tilted_plough", epithet="a farmer",
                   description="A farmer."))
holder = store.load_npc(CAP_ID)
CAP = memory.cap(CAP_ID, "experienced")
for i in range(CAP):
    _real_keep(holder, f"A day of my own, the {i}th.", day=1, turn=-1, kind="experienced", subject="", about=f"filler:{i}", minute=i)
for i in range(2):
    _real_keep(holder, f"A neighbour told me a thing, the {i}th.", day=1, turn=-1, kind="told", subject="", source=INN.id, about=f"told:{i}", minute=i)
store.save_npc(holder)
ws.present = list(PLOUGH) + [store.load_npc(CAP_ID)]
told_before = sum(1 for r in raw(store, CAP_ID) if r["kind"] == "told")
TC = targets.targets_for(ws, ACT)
crow = next(t for t in TC.rows if t.ref == CAP_ID and t.code.startswith("p"))
act._person(ws, ACT, crow, types.SimpleNamespace(becomes="believes", n=1))
rows_c = raw(store, CAP_ID)
exp = [r for r in rows_c if r["kind"] == "experienced"]
check("[the cap] the belief row is kept with the experienced rows and trimmed within their cap (storage/campaign.py _trim): still the "
      "cap's count, the row among them, the oldest gone; the told rows are as they were",
      len(exp) == CAP and any(r["about"] == f"act:{CAP_ID}" for r in exp) and not any(r["about"] == "filler:0" for r in exp)
      and sum(1 for r in rows_c if r["kind"] == "told") == told_before,
      (len(exp), CAP, [r for r in rows_c if r["about"].startswith("act:")], told_before))

memory.keep = _real_keep
g.close()
print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
