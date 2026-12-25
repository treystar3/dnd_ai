"""(f954) A plain yes with several offers asks which one (the owner's ruling of 2026-12-21). With no clerk here, a step that names no
contract and is addressed to no requester fell through to requests[0]: the first person in the room's request was taken, whichever the
player meant. Held now: with ONE standing request it is taken as before; with SEVERAL, none is taken and the acting character is asked
which, as a question of their own (told.yaml offer_which; questions.yaml deed and open_questions), listing each offer as the asker as
this character knows them with the request's title. The next line answers, once a lead (a yes word or a taking word, questions.yaml
offer_which lead) and a courtesy are set aside, by being an asker's name whole (f822's matcher, "Tam's" and "Tam's one" too), the
offer's place in the list ("the second", "number two", "the last one"), or one request's title words and nothing else, in a line that
asks nothing; one match takes that request through take_personal, none or two is no answer ("both" too, as it was), a no lets the
question go, a yes in any words that names none asks again, a question or a deed of the player's own that mentions a request is no
answer and goes the way the row says (the deed done); a request that stopped standing is refused privately with the pane's line, an
asker who walked off is said not to be here, and no other is taken. The question survives a save and reopen, goes with a rolled back
turn, and is the acting character's alone (doc 45 section 2).
Run: python tools/sim/ask_which_offer_f954_test.py"""
import copy
import json
import re
import sys
from pathlib import Path
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 954)
simlib.install(stub)
import config
from engine import ledger, questions, told
from engine.names import cap_first
from llm.contracts import ActionIntent as A
from ui import console

bad = []


def check(name, ok, extra=""):
    print(("PASS " if ok else "FAIL ") + name + (f"  {extra}" if extra != "" and not ok else ""), file=sys.__stdout__)
    if not ok:
        bad.append(name)


LOGS = simlib.saves_path("ask_which_offer_f954_logs")
LOGS.mkdir(parents=True, exist_ok=True)
for key, fn in (("TURN_LOG_PATH", "turns.jsonl"), ("CRASH_LOG_PATH", "crash.log"), ("PULSE_LOG_PATH", "pulse.jsonl"),
                ("LOG_PATH", "llm_calls.jsonl"), ("SESSION_STATS_PATH", "sessions.jsonl"), ("REFUSALS_LOG_PATH", "refusals.jsonl")):
    setattr(config, key, str(LOGS / fn))

lines = []
console.put("note", lambda m, *a, **k: lines.append(str(m)))
console.put("panel", lambda name, data: True)
simlib.quiet_console(("narrate", "say", "ledger"))
console.put("panel", lambda name, data: True)

KIND = "offer_which"
GONE_LINE = "That request is no longer open."
DROPPED_OPEN = set(questions.Q["dropped_open"])
RUTH = {"id": "req_ruth", "kind": "hunt", "title": "Hunt a wolf", "letter": "F", "guild": False, "count": 1, "progress": 0, "coins": 50,
        "xp": 5, "reason": ""}
TAM = {"id": "req_tam", "kind": "materials", "title": "Bring 4 iron ore", "letter": "F", "guild": False, "count": 4, "progress": 0,
       "coins": 50, "xp": 5, "reason": ""}
OGRES = {"id": "req_ogres", "kind": "hunt", "title": "Hunt 4 ogres in the red badlands", "letter": "F", "guild": False, "count": 4,
         "progress": 0, "coins": 100, "xp": 10, "reason": ""}
HIDES = {"id": "req_hides", "kind": "materials", "title": "Bring 6 boar hides", "letter": "F", "guild": False, "count": 6, "progress": 0,
         "coins": 60, "xp": 6, "reason": ""}
COUNTER = [0]


def fresh(hall=0, people=2, name=""):
    """A hall with no clerk in the scene (the board is not offered), `people` of its folk standing here."""
    COUNTER[0] += 1
    g = simlib.campaign(name or f"ask_which_f954_{COUNTER[0]}", cls="warrior", seed=954)
    ws = g.scene
    gid = [p.id for p in ws.world.places.values() if p.type == "guild"][hall]
    ws.enter(gid)
    ws.player.guild_rank = "F"
    folk = [n for n in ws.present if n.role != "guild_clerk"][:people]
    ws.present = list(folk)
    ws.store.save_player(ws.player)
    return g, ws, folk


def stand(ws, npc, posting, who=None):
    simlib.offer(ws.store, npc.id, "request", dict(posting, issuer=npc.id, issuer_name=npc.name), who=who or ws.acting)


def held(ws):
    return sorted(q["id"] for q in ws.player.quests)


def standing(ws, npc, who=None):
    return simlib.offered(ws.store, npc.id, "request", who=who or ws.acting) is not None


def accept(ws, item="", text="yes", target=""):
    lines.clear()
    ws.halted = False
    ws.on_accept_quest(A(kind="accept_quest", item=item, target=target), text)
    return list(lines)


def answer(ws, text):
    lines.clear()
    ws.halted = False
    return ws.take_line(text), list(lines)


def asked(ws, who=None):
    return ws.store.load_question(who or ws.acting) or {}


def of_kind(line):
    """Is this line one of told.yaml offer_which's lines, its offers aside?"""
    pats = [re.sub(r"\\\{\w+\\\}", ".+?", re.escape(l)) for l in told.T.get(KIND, [])]
    return any(re.fullmatch(p, line, re.I) for p in pats)


def offers_in(line, ws, *pairs):
    return all(f"{n.label(ws.acting)} ({q['title']})" in line for n, q in pairs)


# ---- (1) several requests and a plain yes: none taken, the acting character asked which, one line
g, ws, (a, b) = fresh()
stand(ws, a, RUTH)
stand(ws, b, TAM)
out = accept(ws)
q = asked(ws)
check("(1) several requests, a plain yes: no request taken (requests[0] is not the one meant)", held(ws) == [], held(ws))
check("(1) ...every request still stands and is still offered", standing(ws, a) and standing(ws, b)
      and ws.request_of(a) is not None and ws.request_of(b) is not None)
check("(1) ...the question is saved as the acting character's, of its own kind", q.get("kind") == KIND and q.get("data", {}).get("actor") == ws.acting,
      q)
check("(1) ...it lists both offers, asker and title", sorted(q.get("data", {}).get("offers", [])) == sorted([a.id, b.id]), q)
check("(1) ...one line shown, the question, a line of its told kind naming each asker with the request's title",
      len(out) == 1 and out[0] == q.get("question") and of_kind(out[0]) and offers_in(out[0], ws, (a, RUTH), (b, TAM)), out)
check("(1) ...and the line ends there", ws.halted is True)
g.close()

# ---- (2) the answer by an asker's name: that asker's request, the other stands
g, ws, (a, b) = fresh()
stand(ws, a, RUTH)
stand(ws, b, TAM)
accept(ws)
took, out = answer(ws, f"{a.role.replace('_', ' ')}")
check("(2) the answer by an asker's trade takes that asker's request", took is True and held(ws) == ["req_ruth"], (took, held(ws), out))
check("(2) ...the other stands, and the question is spent", standing(ws, b) and not standing(ws, a) and not asked(ws), asked(ws))
g.close()
g, ws, (a, b) = fresh()
stand(ws, a, RUTH)
stand(ws, b, TAM)
simlib.view(b, ws.acting).name_known = True
accept(ws)
first = b.name.split()[0]
took, out = answer(ws, f"Yes, {first}.")
check("(2) ...and by a first name the character knows, after a yes: the second asker's, not the first's", took is True and held(ws) == ["req_tam"]
      and standing(ws, a), (took, held(ws), out))
g.close()

# ---- (3) the answer by the request's title words, on another pair (another hall, other requests)
g, ws, (a, b) = fresh(hall=3)
stand(ws, a, OGRES)
stand(ws, b, HIDES)
out = accept(ws, item="it", text="sure, I'll do it")
check("(3) (another hall, other requests: asked)", asked(ws).get("kind") == KIND and offers_in(out[0] if out else "", ws, (a, OGRES), (b, HIDES)), out)
took, out = answer(ws, "the boar hides, please")
check("(3) the answer by the title's words takes that request, the other stands", took is True and held(ws) == ["req_hides"] and standing(ws, a),
      (took, held(ws), out))
g.close()

# ---- (4) an answer that names none, or two: nothing taken, let go with its line, the line read as new (the row's [command, deed])
g, ws, (a, b, c) = fresh(people=3)
stand(ws, a, RUTH)
stand(ws, b, TAM)
stand(ws, c, OGRES)
check("(4) (two askers here go by the same words)", b.label(ws.acting) == c.label(ws.acting), (b.label(ws.acting), c.label(ws.acting)))
for line, why in ((b.label(ws.acting), "two askers by that name"), ("the hunt", "two hunts by those words"), ("zorblax frumious", "nothing named")):
    accept(ws)
    took, out = answer(ws, line)
    check(f"(4) {why} ({line!r}): nothing taken, every request stands", held(ws) == [] and standing(ws, a) and standing(ws, b) and standing(ws, c),
          held(ws))
    check(f"(4) ...the question let go with a line for an open question, once, and the line read as new", took is not True and not asked(ws)
          and sum(1 for l in out if l in DROPPED_OPEN) == 1, (took, out, asked(ws)))
g.close()

# ---- (5) a no: let go, nothing taken
g, ws, (a, b) = fresh()
stand(ws, a, RUTH)
stand(ws, b, TAM)
accept(ws)
took, out = answer(ws, "no")
check("(5) a no: nothing taken, every request stands, the question spent with its let-go line", took is True and held(ws) == []
      and standing(ws, a) and standing(ws, b) and not asked(ws) and sum(1 for l in out if l in DROPPED_OPEN) == 1, (took, out))
accept(ws)
first_q = asked(ws).get("question")
took, out = answer(ws, "Yes, please.")
check("(5) a yes again names none: asked again in the same words, nothing taken, nothing let go", took is True and out == [first_q]
      and asked(ws).get("question") == first_q and held(ws) == [] and not any(l in DROPPED_OPEN for l in out), (took, out))
q = asked(ws)
check("(5) a line opening on a command word that names one offer is the question's answer, not let go by the rule",
      ws.claims_offer_which(q, "hunt the wolf") and questions.letting(q, "hunt the wolf", ws.acting, ws.claims_offer_which, ws.line_here) == "")
took, out = answer(ws, "hunt the wolf")
check("(5) ...and it takes that request", took is True and held(ws) == ["req_ruth"] and standing(ws, b), (took, held(ws), out))
g.close()

# ---- (6) a deed of the player's own at the question: let go by the turn's rule ([command, deed]) and done in the same turn
g, ws, (a, b) = fresh()
ws.narrate = lambda e, t="": None
ws.narrate_with = lambda *a_, **k: None
ws.show_exits = lambda *a_, **k: None
parent = ws.world.places[ws.player.location].parent
ws.interpret = lambda text, hint="": [A(kind="move", destination=parent, summary="walk out into the town")]
stand(ws, a, RUTH)
stand(ws, b, TAM)
accept(ws)
rows_path = Path(config.TURN_LOG_PATH)
before = len(rows_path.read_text(encoding="utf-8").splitlines()) if rows_path.exists() else 0
lines.clear()
ws.play("I walk back out into the town.")
logged = [json.loads(l) for l in rows_path.read_text(encoding="utf-8").splitlines()[before:] if l.strip()] if rows_path.exists() else []
check("(6) a deed at the question is done: the walk happened", ws.player.location == parent, ws.player.location)
check("(6) ...nothing taken, both requests stand, the question let go with one line", held(ws) == [] and standing(ws, a) and standing(ws, b)
      and not asked(ws) and sum(1 for l in lines if l in DROPPED_OPEN) == 1, (held(ws), lines))
check("(6) ...and the turn's row says which question was let go", any(r.get("let_go") == KIND for r in logged),
      [(r.get("handled_by"), r.get("let_go")) for r in logged])
g.close()

# ---- (7) one request and a plain yes: taken as before, nothing asked
g, ws, (a, b) = fresh()
stand(ws, a, RUTH)
out = accept(ws)
check("(7) one request, a plain yes: taken at once, as before", held(ws) == ["req_ruth"] and not asked(ws) and out == [], (held(ws), out))
g.close()

# ---- (8) several requests, the step addressed to a requester: that request, as before
g, ws, (a, b) = fresh(hall=3)
stand(ws, a, OGRES)
stand(ws, b, HIDES)
out = accept(ws, target=b.id)
check("(8) a step addressed to a requester takes theirs, nothing asked", held(ws) == ["req_hides"] and standing(ws, a) and not asked(ws), (held(ws), out))
g.close()

# ---- (9) a request that stopped standing between the question and the answer: refused, no other taken
g, ws, (a, b) = fresh()
stand(ws, a, RUTH)
stand(ws, b, TAM)
accept(ws)
simlib.end_offer(ws.store, b.id, "request", who=ws.acting)
ledger.begin()
took, out = answer(ws, "the iron ore")
refused = [r for r in ledger.this_turn() if r.get("kind") == "refused"]
check("(9) a request withdrawn before the answer is refused with the pane's line, once", took is True and out.count(GONE_LINE) == 1, (took, out))
check("(9) ...and no other request is taken in its place", held(ws) == [] and standing(ws, a) and not asked(ws), held(ws))
check("(9) ...its refusal row is the acting character's, seen by them alone (the deal's stale path)", len(refused) == 1
      and refused[0].get("of") == ws.acting and refused[0].get("visible_to") == [f"character:{ws.acting}"], refused)
g.close()
g, ws, (a, b) = fresh()
stand(ws, a, RUTH)
stand(ws, b, TAM)
accept(ws)
parent = ws.world.places[ws.player.location].parent
away = ws.store.load_npc(a.id)
away.location = parent
ws.store.save_npc(away)
ws.present = [b]                                      # the wolf's asker has walked off; their request still stands
took, out = answer(ws, "the wolf")
gone_here = {told.say("offer_asker_away", n, name=a.label(ws.acting)) for n in range(3)}
check("(9) an asker who walked off, their request standing: said not to be here, never 'no longer open'", took is True
      and gone_here & set(out) and GONE_LINE not in out, (took, out))
check("(9) ...nothing taken, their request still stands, the other too", held(ws) == [] and standing(ws, a) and standing(ws, b)
      and not asked(ws), held(ws))
g.close()
g, ws, (a, b) = fresh()
stand(ws, a, RUTH)
stand(ws, b, TAM)
accept(ws)
simlib.end_offer(ws.store, b.id, "request", who=ws.acting)
stand(ws, b, HIDES)                                   # the same person, now with another request
took, out = answer(ws, b.label(ws.acting) if b.label(ws.acting) != a.label(ws.acting) else "the iron ore")
check("(9) ...nor the asker's new request, when theirs was replaced", took is True and GONE_LINE in out and held(ws) == []
      and standing(ws, b) and standing(ws, a), (took, out, held(ws)))
g.close()

# ---- (10) a save closed on the question asks it again when it opens, and it can be answered
NAME = "ask_which_f954_reopen"
g, ws, (a, b) = fresh(name=NAME)
stand(ws, a, RUTH)
stand(ws, b, TAM)
out = accept(ws)
question = out[0] if out else ""
me = ws.acting
g.close()
g2 = simlib.campaign(NAME, fresh=False)
ws2 = g2.scene
lines.clear()
ws2.ask_again(ws2.store.load_question(ws2.acting))
check("(10) a save reopened on the question asks it again, in its words", lines == [question] and asked(ws2).get("kind") == KIND, (lines, question))
ws2.enter(ws2.player.location)                       # the room filled as the game's loop fills it
ws2.present = [n for n in ws2.present if n.id in (a.id, b.id)]
check("(10) (the asker is here again, and the question still stands)", any(n.id == a.id for n in ws2.present) and asked(ws2).get("kind") == KIND)
took, out = answer(ws2, "the guild master" if a.role == "guild_master" else a.label(me))
check("(10) ...and the reopened question is answered: that request taken", took is True and held(ws2) == ["req_ruth"]
      and standing(ws2, b) and not asked(ws2), (took, held(ws2), out))
g2.close()

# ---- (11) a rollback of the asking turn takes the question back
g, ws, (a, b) = fresh()
stand(ws, a, RUTH)
stand(ws, b, TAM)
try:
    with ws.store.transaction():
        accept(ws)
        raise RuntimeError("the asking turn fell over")
except RuntimeError:
    pass
check("(11) a rolled-back asking turn leaves no question, nothing taken, both requests standing",
      not asked(ws) and held(ws) == [] and standing(ws, a) and standing(ws, b), (asked(ws), held(ws)))
g.close()

# ---- (12) a second character: asked about their own offers only, and the host's line never answers it
g, ws, (a, b) = fresh(hall=3)
host = ws.acting
host_rec = ws.player
second = simlib.copy_for_guest(ws.player, "second")
second.quests = []
stand(ws, a, OGRES, who=host)                        # the host's one offer
stand(ws, a, RUTH, who="second")                     # the second's two
stand(ws, b, TAM, who="second")
ws.player = second
out = accept(ws)
mine = asked(ws, "second")
check("(12) the second's plain yes with several of their offers asks them, about theirs", ws.acting == "second" and mine.get("kind") == KIND
      and mine.get("data", {}).get("actor") == "second" and offers_in(out[0] if out else "", ws, (a, RUTH), (b, TAM))
      and OGRES["title"] not in (out[0] if out else ""), (mine, out))
check("(12) ...nothing taken, the host asked nothing", second.quests == [] and not ws.store.load_question(host) and standing(ws, a, host),
      ws.store.load_question(host))
ws.player = host_rec
took, out = answer(ws, a.role.replace("_", " "))
check("(12) the host's line does not answer the second's question", took is not True and asked(ws, "second").get("kind") == KIND
      and second.quests == [] and standing(ws, a, "second") and standing(ws, b, "second"), (took, out, second.quests))
check("(12) ...nor does the handler, handed the second's question on the host's line", ws.on_answer_offer_which(mine, a.role.replace("_", " ")) is None
      if hasattr(ws, "on_answer_offer_which") else False)
ws.player = second
took, out = answer(ws, a.role.replace("_", " "))
check("(12) the second's own answer takes the second's request, the host's offer from the same person still stands",
      took is True and [q["id"] for q in second.quests] == ["req_ruth"] and standing(ws, a, host) and standing(ws, b, "second")
      and not standing(ws, a, "second"), (took, [q["id"] for q in second.quests]))
ws.player = host_rec
g.close()

# ---- (14) a question, or a deed, that mentions one request's words is no answer: nothing taken (another hall, another pair)
WOLVES = {"id": "req_wolves", "kind": "hunt", "title": "Hunt 3 wolves near the mill", "letter": "F", "guild": False, "count": 3,
          "progress": 0, "coins": 70, "xp": 7, "reason": ""}
for line in ("is the wolf dangerous?", "where's the wolf?", "how much for the wolf?", "how far is the wolf?", "Are the boar hides heavy?"):
    g, ws, (a, b) = fresh(hall=3)
    stand(ws, a, WOLVES)
    stand(ws, b, HIDES)
    accept(ws)
    q = asked(ws)
    claimed = ws.claims_offer_which(q, line)
    took, out = answer(ws, line)
    check(f"(14) a question naming a request's words ({line!r}) is not claimed, and takes nothing; both stand", not claimed and held(ws) == []
          and standing(ws, a) and standing(ws, b), (claimed, held(ws), out))
    check(f"(14) ...no answer, as the row has it: let go with one line for an open question, read as new", took is not True and not asked(ws)
          and sum(1 for l in out if l in DROPPED_OPEN) == 1, (took, out))
    g.close()
for line in ("I go and hunt the wolf myself", "I go hunt the wolves", "Yes, I walk back out into the town."):
    g, ws, (a, b) = fresh(hall=3)
    ws.narrate = lambda e, t="": None
    ws.narrate_with = lambda *a_, **k: None
    ws.show_exits = lambda *a_, **k: None
    parent = ws.world.places[ws.player.location].parent
    ws.interpret = lambda text, hint="": [A(kind="move", destination=parent, summary="walk out to hunt")]
    stand(ws, a, WOLVES)
    stand(ws, b, HIDES)
    accept(ws)
    check(f"(14) a deed naming a request's words ({line!r}) is not claimed as the answer", not ws.claims_offer_which(asked(ws), line))
    lines.clear()
    ws.play(line)
    check(f"(14) ...the deed is done (the walk), nothing taken, both stand, the question let go", ws.player.location == parent and held(ws) == []
          and standing(ws, a) and standing(ws, b) and not asked(ws), (ws.player.location, held(ws), lines))
    g.close()
for line, want in (("hunt the wolves", "req_wolves"), ("the wolves near the mill", "req_wolves"), ("take the boar hides", "req_hides"),
                   ("yes, the hides please", "req_hides")):
    g, ws, (a, b) = fresh(hall=3)
    stand(ws, a, WOLVES)
    stand(ws, b, HIDES)
    accept(ws)
    took, out = answer(ws, line)
    check(f"(14) ...while a line that is a request's words and nothing else ({line!r}) still takes it", took is True and held(ws) == [want],
          (took, held(ws), out))
    g.close()

# ---- (15) a yes in other words names none: asked again in the same words, nothing let go, nothing taken
for line in ("sure, I'll do it", "I'll help", "count me in", "I'm in", "Yes, I will help."):
    g, ws, (a, b) = fresh()
    stand(ws, a, RUTH)
    stand(ws, b, TAM)
    accept(ws)
    first_q = asked(ws).get("question")
    took, out = answer(ws, line)
    check(f"(15) a yes in other words ({line!r}): asked again, as it was, nothing let go, nothing taken", took is True and out == [first_q]
          and asked(ws).get("question") == first_q and held(ws) == [] and not any(l in DROPPED_OPEN for l in out), (took, out))
    g.close()

# ---- (16) an answer by the offer's place in the list asked
for line, at in (("the first one", 0), ("the second", 1), ("the last one", 2), ("number two", 1), ("Third, please.", 2), ("2", 1),
                 ("take the first", 0), ("number one", 0)):
    g, ws, (a, b, c) = fresh(people=3)
    pairs = ((a, RUTH), (b, TAM), (c, OGRES))
    for n, p in pairs:
        stand(ws, n, p)
    out = accept(ws)
    order = asked(ws).get("data", {}).get("offers", [])
    want = dict((n.id, p["id"]) for n, p in pairs)[order[at]] if len(order) == 3 else None
    took, out = answer(ws, line)
    check(f"(16) by place ({line!r}): the offer at that place in the list asked, the others stand", took is True and held(ws) == [want]
          and sum(1 for n, p in pairs if standing(ws, n)) == 2, (took, held(ws), want, out))
    g.close()
for line, why in (("the fourth one", "a place past the list's end"), ("both", "both (the owner's to decide: as no answer today)"),
                  ("all of them", "all of them (the owner's to decide: as no answer today)"), ("the one", "no place said")):
    g, ws, (a, b, c) = fresh(people=3)
    for n, p in ((a, RUTH), (b, TAM), (c, OGRES)):
        stand(ws, n, p)
    accept(ws)
    took, out = answer(ws, line)
    check(f"(16) {why} ({line!r}): no answer, let go with its line, nothing taken", took is not True and held(ws) == [] and not asked(ws)
          and sum(1 for l in out if l in DROPPED_OPEN) == 1 and standing(ws, a) and standing(ws, b) and standing(ws, c), (took, held(ws), out))
    g.close()

# ---- (17) a taking word before an asker's name, and the name's possessive, answer without a let-go line
for form, whose in (("take {b}'s", "b"), ("{b}'s one", "b"), ("I'll help {a}", "a"), ("I'll take {b}'s request", "b"),
                    ("accept {a}'s", "a")):
    g, ws, (a, b) = fresh()
    stand(ws, a, RUTH)
    stand(ws, b, TAM)
    for n in (a, b):
        simlib.view(n, ws.acting).name_known = True
    accept(ws)
    line = form.format(a=a.name.split()[0], b=b.name.split()[0])
    took, out = answer(ws, line)
    want = "req_ruth" if whose == "a" else "req_tam"
    check(f"(17) {line!r}: that asker's request taken, no let-go line, the other stands", took is True and held(ws) == [want]
          and not any(l in DROPPED_OPEN for l in out) and standing(ws, b if whose == "a" else a), (took, held(ws), out))
    g.close()

# ---- (18) the fix round: a yes word whole, "one" only after "number", a lead alone, I'll and I will before a title, the asker's away line
for line in ("do it", "do that", "Do it.", "one", "I'll take one", "yes, one", "take one"):
    g, ws, (a, b) = fresh()
    stand(ws, a, RUTH)
    stand(ws, b, TAM)
    accept(ws)
    first_q = asked(ws).get("question")
    claimed = ws.claims_offer_which(asked(ws), line)
    took, out = answer(ws, line)
    check(f"(18) a yes that names none ({line!r}): claimed, asked again as it was, nothing let go, nothing taken", claimed and took is True
          and out == [first_q] and held(ws) == [] and not any(l in DROPPED_OPEN for l in out), (claimed, took, out, held(ws)))
    g.close()
for line in ("do you know the way?", "help!", "take", "I'll take", "do"):
    g, ws, (a, b) = fresh()
    stand(ws, a, RUTH)
    stand(ws, b, TAM)
    accept(ws)
    claimed = ws.claims_offer_which(asked(ws), line)
    took, out = answer(ws, line)
    check(f"(18) no answer ({line!r}): not claimed, let go with one line, nothing taken", not claimed and took is not True and held(ws) == []
          and not asked(ws) and sum(1 for l in out if l in DROPPED_OPEN) == 1, (claimed, took, out, held(ws)))
    g.close()
for line, at in (("number one", 0), ("1", 0), ("Number two.", 1)):
    g, ws, (a, b) = fresh()
    stand(ws, a, RUTH)
    stand(ws, b, TAM)
    accept(ws)
    order = asked(ws).get("data", {}).get("offers", [])
    want = {a.id: "req_ruth", b.id: "req_tam"}[order[at]]
    took, out = answer(ws, line)
    check(f"(18) by place ({line!r}): that offer, the other stands", took is True and held(ws) == [want], (took, held(ws), out))
    g.close()
for line, want in (("I'll hunt the wolf", "req_ruth"), ("I will bring the ore", "req_tam"), ("let me hunt the wolf", "req_ruth"),
                   ("I'd like to bring the iron ore", "req_tam")):
    g, ws, (a, b) = fresh()
    stand(ws, a, RUTH)
    stand(ws, b, TAM)
    accept(ws)
    took, out = answer(ws, line)
    check(f"(18) a lead and a title ({line!r}): that request taken, no let-go line", took is True and held(ws) == [want]
          and not any(l in DROPPED_OPEN for l in out), (took, held(ws), out))
    g.close()
for line in ("I'll go and hunt the wolf myself", "I'll walk out", "I hunt the wolf"):
    g, ws, (a, b) = fresh(hall=3)
    ws.narrate = lambda e, t="": None
    ws.narrate_with = lambda *a_, **k: None
    ws.show_exits = lambda *a_, **k: None
    parent = ws.world.places[ws.player.location].parent
    ws.interpret = lambda text, hint="": [A(kind="move", destination=parent, summary="walk out to hunt")]
    stand(ws, a, WOLVES)
    stand(ws, b, HIDES)
    accept(ws)
    check(f"(18) a deed ({line!r}) is not claimed as the answer", not ws.claims_offer_which(asked(ws), line))
    lines.clear()
    ws.play(line)
    check(f"(18) ...the deed is done, nothing taken, both stand, the question let go", ws.player.location == parent and held(ws) == []
          and standing(ws, a) and standing(ws, b) and not asked(ws), (ws.player.location, held(ws), lines))
    g.close()
check("(18) the away line is a told kind, the sale's own words, and the code builds no line of its own",
      told.T.get("offer_asker_away") == ["{name} isn't here.", "You'd have to find {name} first.", "{name} isn't around."] and "isn't here" not in Path("scenes/guild_actions.py").read_text(encoding="utf-8"),
      told.T.get("offer_asker_away"))

# ---- (13) the data: the startup check refuses questions.yaml without the new kind's row; the told kind has several lines
check("(13) the data is clean at startup", questions.problems() == [] and told.problems() == [], (questions.problems(), told.problems()))
d = copy.deepcopy(questions.Q)
(d.get("deed") or {}).pop(KIND, None)
p = " | ".join(questions.problems(d))
check("(13) a questions.yaml without the new kind's deed row is a startup problem naming it", KIND in p, p)
for key, broken in (("lead", None), ("place", {"first": 0}), ("number", ["one"]), ("agree", ["Count Me In"]), ("number_needs_lead", None), ("number_needs_lead", ["zero"])):
    d = copy.deepcopy(questions.Q)
    d["offer_which"][key] = broken
    p = " | ".join(questions.problems(d))
    check(f"(13) a questions.yaml whose offer_which.{key} is not one is a startup problem naming it", f"offer_which.{key}" in p, p)
d = copy.deepcopy(questions.Q)
d.pop("offer_which")
check("(13) ...and one with no offer_which at all", "offer_which" in " | ".join(questions.problems(d)))
check("(13) ...its row lets a command or a deed go, and it is an open question", sorted((questions.Q.get("deed") or {}).get(KIND) or [])
      == ["command", "deed"] and questions.is_open(KIND), (questions.Q.get("deed") or {}).get(KIND))
check("(13) told.yaml has the question's kind, three lines or more, each naming the offers, no dash",
      len(told.T.get(KIND, [])) >= 3 and all("{offers}" in l and chr(0x2014) not in l and chr(0x2013) not in l and "-" not in l
                                             for l in told.T.get(KIND, [])), told.T.get(KIND))

print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
