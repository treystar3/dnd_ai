"""(f824) An assault needs the reader's mark and an effect a ruling applied to that person (docs/design/42 row R3; law.yaml `assault`).
With the key on, a step marked force is an assault on its target only when the act's ruling wrote on that person, in this step, one of
law.yaml's effects; willing help, a ruling that said no or whose roll failed, an effect on someone else, and a step that did not happen
(refused, asked back, its person not here) record none, and no victim is ever guessed (with the key off too). The step's operation keeps
who an act changed and how (engine/operation.py `changed`), written where the change is written, a situation's person part through its
own writer. A talk marked force is a deed: the act rules it first, the assault is settled before the person answers, and the words said,
if any, are answered after; nothing said, nobody is asked to answer. What was said is decided once (scenes/markup.py spoken()).
Run: python tools/sim/assault_824_test.py"""
import random
import sys
import types
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 24)
simlib.install(stub)
shown = simlib.quiet_console()
from engine import checks, law, operation, pulse, regard, retrieval, situation_parts, situations, targets
from llm.contracts import ActionIntent as A, SituationParts
from npc.models import NPC

bad = []
def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok: bad.append(n)


def key(on: bool) -> None:
    """The key's two positions; set even where the build has no key yet, so the parent fails on its checks, not on a missing key."""
    law.L.setdefault("assault", {"effects": ["afraid", "angry", "hostile", "terrified", "flees", "surrenders"]})
    law.L["assault"]["needs_effect"] = on


PLACE = "tilted_plough"
g = simlib.campaign("assault_824", seed=24, location=PLACE, minutes=60)
ws, store = g.scene, g.store
ws.enter(PLACE)
with ws.operation("test", "a world that has begun") as op0:
    store.save_world_state({**pulse.empty_state(ws.minutes), **(store.load_world_state() or {})})
DICE = [0]
def die(odds, rng=None, c=None):
    DICE[0] += 1
    return NEXT.pop(0) if NEXT else ROLL[0]
checks.roll = die
ROLL = [("success", 1)]
NEXT: list = []                                          # rolls to come first, in order, before ROLL stands again
law.notices = lambda *a, **k: True                       # every witness sees: what is under test is whether there is anything to see
FIGHT = [False]
law.fights_back = lambda *a, **k: FIGHT[0]
from engine import routines
routines.away = lambda *a, **k: False                   # who is here is the test's to say: no one is off on a routine

ORDER: list[str] = []
REPLY_ASKED: list[str] = []
FRAME_ASKED: list[str] = []
def spied(title):
    real = getattr(stub, f"a_{title}")
    def answer(u, k):
        ORDER.append(title)
        if title in ("NPCReply", "NPCSpeech"):
            REPLY_ASKED.append(" ".join(str(m.get("content", "")) for m in k["messages"]))
        if title == "DialogueFrame":
            FRAME_ASKED.append(" ".join(str(m.get("content", "")) for m in k["messages"]))
        return real(u, k)
    setattr(stub, f"a_{title}", answer)
for t_ in ("NPCReply", "NPCSpeech", "DialogueFrame"):
    spied(t_)
RULE = [None]
def act_ruling(u, k):
    ORDER.append("ActRuling")
    return RULE[0]() if RULE[0] else {"sense": "cost", "why": "", "needs": [], "requires": [], "uses": [], "changes": []}
stub.a_ActRuling = act_ruling

made = [0]
def person(name: str, role: str = "farmer", where: str = PLACE) -> NPC:
    made[0] += 1
    n = NPC(id=f"q{made[0]}", name=name, people="human", role=role, location=where, traits=[])
    store.save_npc(n)
    return n


def scene(*people, partner=None) -> None:
    """Who is here: the place's residents are these people alone (a turn reads who is here from the place's record)."""
    with ws.operation("test", "the people here") as op_:
        ps = store.load_place(PLACE)
        ps.residents = [p.id for p in people]
        store.save_place(ps)
        ws.residents = [store.load_npc(p.id) for p in people]
        ws.refresh_present()
    assert op_.state == "committed" and {n.id for n in ws.present} == {p.id for p in people}, [n.id for n in ws.present]
    ws.partner = next((n for n in ws.present if partner is not None and n.id == partner.id), None)
    ws.last_spoken = ws.partner.id if ws.partner else None
    ws.convo = []


def code(ref: str) -> str:
    T = targets.targets_for(ws, ws.acting)
    return next((t.code for t in T.rows if t.ref == ref and t.kind == "person"), "p9")


def ruling(*changes, sense: str = "cost", chk: str = "strength"):
    """The act's ruling, its targets' codes read as the call is made: changes as (an npc id or a situation's code, the change)."""
    def make():
        if sense == "no":
            return {"sense": "no", "why": "it cannot be done", "answer": "It cannot be done here."}
        return {"sense": sense, "why": "hands on someone", "stakes": {"check": chk, "hard": "fair"},
                "changes": [{"n": i, "target": who if who.startswith("s") else code(who), "becomes": w} for i, (who, w) in enumerate(changes, 1)]}
    return make


def line(text: str, plan: list, rule=None) -> dict:
    stub.plan = plan
    RULE[0] = rule
    ORDER.clear(); REPLY_ASKED.clear(); FRAME_ASKED.clear()
    before = dict(stub.calls)
    ws.turn(text)
    stub.plan = None
    return {t: stub.calls.get(t, 0) - before.get(t, 0) for t in stub.calls}


def harmed(n) -> int:
    """How many times this person lived an assault by the character: the victim's own memory of it, read from the save."""
    return len([r for r in simlib.remembered(store, n.id, kind="experienced") if "laid hands" in r["text"]])


def saw(n) -> int:
    return len([r for r in simlib.remembered(store, n.id, kind="witnessed") if "lay hands" in r["text"]])


def offenses(n) -> int:
    return len([d for d in (store.load_world_state() or {}).get("deeds", []) if d.get("kind") == "offense" and d.get("offense") == "assault"
                and d.get("target") == n.id])


def trust(n) -> int:
    return regard.of(store.load_npc(n.id), ws.acting).trust


def heat() -> int:
    return ws.heat_here()


def cool() -> None:
    law.set_heat(ws.player, ws.town_here(), 0, __import__("engine.clock", fromlist=["day"]).day(ws.minutes))


# ---------------------------------------------------------------- what was said, decided once
from scenes import markup
spoken = getattr(markup, "spoken", None)
check("spoken(): one function decides what was said (scenes/markup.py)", callable(spoken))
if callable(spoken):
    check("...the reader's words, when it has any", spoken(A(kind="talk", speech="Where were you last night?"), "I ask where she was") == "Where were you last night?")
    check("...a line that is all action in asterisks: nothing said", spoken(A(kind="talk"), "*I lift the sacks onto the cart for him.*") == "")
    check("...action and quoted speech: the quoted words alone",
          spoken(A(kind="talk"), '*I set the cup down.* "That was not my doing." *I wait.*') == "That was not my doing.")
    check("...a plain line of indirect speech is something said: the whole line", spoken(A(kind="talk"), "I ask him what he saw at the mill")
          == "I ask him what he saw at the mill")
    check("...a step marked force with no words: nothing said, its content is the deed",
          spoken(A(kind="talk", force=True), "I shove the drover against the wall") == "")
    check("...a forced line that also says something aloud: what it says",
          spoken(A(kind="talk", force=True), '*I pin the drover to the wall.* "Who sent you?"') == "Who sent you?")

# ---------------------------------------------------------------- the data
problems = getattr(law, "problems", None)
check("law.yaml's assault key is checked at startup (engine/law.py problems)", callable(problems))
if callable(problems):
    check("...the shipped data passes", problems() == [], problems())
    good = {"needs_effect": True, "effects": ["afraid", "angry"]}
    check("...an effect that is no change on a person is named", any("effects" in p for p in problems({**law.L, "assault": {**good, "effects": ["afraid", "opened_wide"]}})))
    check("...a change that lands on no person is named (a thing broken is no harm to anyone)",
          any("effects" in p for p in problems({**law.L, "assault": {**good, "effects": ["broken"]}})))
    check("...a key that is not true or false is named", any("needs_effect" in p for p in problems({**law.L, "assault": {**good, "needs_effect": "yes"}})))
check("the key ships on (the owner's exception, doc 42)", (law.L.get("assault") or {}).get("needs_effect") is True, law.L.get("assault"))
check("...read through one accessor", callable(getattr(law, "assault_needs_effect", None)))

# ---------------------------------------------------------------- willing help: no assault with the key on; the mark alone with it off
key(True)
old, boy = person("Oswin Garrow"), person("Tamsin Reed")
scene(old, boy)
t0, h0 = trust(old), heat()
line("I take Oswin's arm and steady him down the cellar steps.",
     [{"kind": "other", "target": old.id, "force": True, "summary": "I steady the old man down the steps."}], ruling((old.id, "grateful")))
check("willing help (the act made him grateful), key on: no assault, no trust lost, no offense, no heat, no witness's memory",
      harmed(old) == 0 and trust(old) >= t0 and offenses(old) == 0 and heat() == h0 and saw(boy) == 0, (harmed(old), trust(old), t0, offenses(old), heat()))
key(False)
cool()
gran = person("Maud Garrow")
scene(gran, boy)
line("I take Maud's arm and help her across the yard.",
     [{"kind": "other", "target": gran.id, "force": True, "summary": "I help the old woman across the yard."}], ruling((gran.id, "grateful")))
check("...key off (the control): the mark alone is an assault, as before", harmed(gran) == 1 and offenses(gran) == 1, (harmed(gran), offenses(gran)))
key(True)

# ---------------------------------------------------------------- resisted contact and overt coercion: the act's effect on the target
cool()
wren, drover = person("Wren Halley", "merchant"), person("Bram Cotter")
scene(wren, drover)
t0 = trust(wren)
line("She tries to leave, but I hold her wrist and keep her there.",
     [{"kind": "other", "target": wren.id, "force": True, "summary": "I hold her wrist so she cannot leave."}], ruling((wren.id, "afraid")))
check("resisted contact (the act made her afraid): an assault on her, once, with its trust, offense, heat and witness",
      harmed(wren) == 1 and offenses(wren) == 1 and trust(wren) < t0 and heat() > 0 and saw(drover) == 1,
      (harmed(wren), offenses(wren), trust(wren), t0, heat(), saw(drover)))

cool()
clerk = person("Fenwick Dorr", "merchant")
scene(clerk, drover)
calls = line('I grab the clerk by the collar and slam him against the wall. "Where is the ledger?"',
             [{"kind": "talk", "target": clerk.id, "force": True, "speech": "Where is the ledger?", "checks": [],
               "summary": "I slam the clerk against the wall and demand the ledger."}], ruling((clerk.id, "angry")))
replies = calls.get("NPCReply", 0) + calls.get("NPCSpeech", 0)
check("forced talk with words: the act rules the deed (one call), then the person answers the words (one call)",
      calls.get("ActRuling", 0) == 1 and replies == 1, calls)
first = lambda t: ORDER.index(t) if t in ORDER else 999
check("...the act's call comes before the reply's", first("ActRuling") < min(first("NPCReply"), first("NPCSpeech")), ORDER)
check("...the assault is settled from its effect, once, and is on the person before the reply is asked",
      harmed(clerk) == 1 and offenses(clerk) == 1 and REPLY_ASKED and "laid hands" in REPLY_ASKED[0], (harmed(clerk), [r[:200] for r in REPLY_ASKED]))
check("...and the words said are what the person was asked to answer, never the deed's line",
      REPLY_ASKED and "Where is the ledger?" in REPLY_ASKED[0] and "slam him against the wall" not in REPLY_ASKED[0].split("Where is the ledger?")[0][-200:],
      [r[:300] for r in REPLY_ASKED])
print(f"(the forced talk with words cost: {dict((k, v) for k, v in calls.items() if v)}; in order {ORDER})", file=sys.__stdout__)
check("(round 2) ...the frame of the reply is asked about the words said, and is not told the deed again",
      FRAME_ASKED and "Where is the ledger?" in FRAME_ASKED[0] and "slam" not in FRAME_ASKED[0].lower(), [f[-600:] for f in FRAME_ASKED])
check("(round 2) ...nor is the reply's request", REPLY_ASKED and "slam" not in REPLY_ASKED[0].lower(), [r[-600:] for r in REPLY_ASKED])

# ---------------------------------------------------------------- (round 2) the conversation follows only a deed that was done
cool()
carter = person("Abel Wick")
scene(carter, drover)
ROLL[0] = ("failure", 99)
calls = line('I grab the carter by the arm. "Where were you last night?"',
             [{"kind": "talk", "target": carter.id, "force": True, "speech": "Where were you last night?", "summary": "I grab the carter's arm."}],
             ruling((carter.id, "afraid")))
ROLL[0] = ("success", 1)
check("a forced talk whose deed failed: one act ruling, no reply asked, no conversation row (its telling lets nobody speak)",
      calls.get("ActRuling", 0) == 1 and calls.get("NPCReply", 0) == 0 and calls.get("NPCSpeech", 0) == 0 and not ws.convo and harmed(carter) == 0,
      (calls, ws.convo, harmed(carter)))
cool()
scene(carter, drover)
ROLL[0] = ("partial", 40)
calls = line('I catch the carter by the sleeve. "Where were you last night?"',
             [{"kind": "talk", "target": carter.id, "force": True, "speech": "Where were you last night?", "summary": "I grab the carter's arm."}],
             ruling((carter.id, "afraid")))
ROLL[0] = ("success", 1)
check("...a deed done roughly (a partial) is done: the words said are answered",
      calls.get("ActRuling", 0) == 1 and calls.get("NPCReply", 0) + calls.get("NPCSpeech", 0) == 1, calls)
scene(carter, drover)
calls = line('I seize the carter by the belt. "Where were you last night?"',          # each its own line: a ruling is kept for its words
             [{"kind": "talk", "target": carter.id, "force": True, "speech": "Where were you last night?", "summary": "I seize the carter's belt."}],
             ruling(sense="no"))
check("...a deed the act said no to: no reply asked", calls.get("ActRuling", 0) == 1 and calls.get("NPCReply", 0) + calls.get("NPCSpeech", 0) == 0, calls)

# ---------------------------------------------------------------- (round 2) one die for one deed: the act's, never a social check's too
spent = []
real_resolve, real_bad = ws.resolve, ws.bad_failure
ws.resolve = lambda check_, *a, **k: spent.append(("resolve", check_)) or real_resolve(check_, *a, **k)
ws.bad_failure = lambda *a, **k: spent.append(("bad", a[:1])) or real_bad(*a, **k)
for on in (True, False):
    key(on)
    cool()
    bully = person("Rook Tanner")
    scene(bully, drover)
    spent.clear(); DICE[0] = 0
    NEXT[:] = [("failure", 99)]                           # the first die rolled fails: a social check's, where one is rolled
    t0 = trust(bully)
    calls = line('I grab the tanner by the collar. "Talk."',
                 [{"kind": "talk", "target": bully.id, "force": True, "speech": "Talk.", "checks": ["intimidation"],
                   "summary": "I grab the tanner by the collar and demand he talk."}], ruling((bully.id, "grateful"), chk="intimidation"))
    NEXT[:] = []
    if on:
        check("key on: a forced talk carrying a social check rolls one die, the act's, and no social check at all",
              DICE[0] == 1 and not [x for x in spent if x[0] == "resolve"] and calls.get("ActRuling", 0) == 1, (DICE[0], spent, calls))
        check("...so no cost of a roll never used (All or Nothing's bad failure) and no trust lost",
              not [x for x in spent if x[0] == "bad"] and trust(bully) >= t0, (spent, trust(bully), t0))
    else:
        check("key off (the control): the social check rolls as before",
              ("resolve", "intimidation") in spent, (DICE[0], spent))
ws.resolve, ws.bad_failure = real_resolve, real_bad
key(True)

cool()
guard = person("Hal Brecken", "guard")
scene(guard, drover)
FIGHT[0] = True
line("I shove the guard out of my way.", [{"kind": "other", "target": guard.id, "force": True, "summary": "I shove the guard aside."}],
     ruling((guard.id, "angry")))
FIGHT[0] = False
check("overt coercion on a guard who fights back: the assault stands and the guard arrests",
      harmed(guard) == 1 and store.load_question() is not None, (harmed(guard), store.load_question()))
store.clear_question()

# ---------------------------------------------------------------- the effect on someone else; the act said no; the roll failed
cool()
miller, wife = person("Corin Ashby"), person("Ada Ashby")
scene(miller, wife)
line("I grab the miller's sleeve and pull him round.", [{"kind": "other", "target": miller.id, "force": True, "summary": "I pull the miller round."}],
     ruling((wife.id, "afraid")))
check("the effect landed on someone other than the step's target: no assault on either",
      harmed(miller) == 0 and harmed(wife) == 0 and offenses(miller) == offenses(wife) == 0, (harmed(miller), harmed(wife)))
line("I grab the miller's sleeve and pull him round.", [{"kind": "other", "target": miller.id, "force": True, "summary": "I pull the miller round."}],
     ruling(sense="no"))
check("the act said no (nothing applied): no assault", harmed(miller) == 0 and offenses(miller) == 0, harmed(miller))
ROLL[0] = ("failure", 99)
line("I grab the miller's sleeve and pull him round.", [{"kind": "other", "target": miller.id, "force": True, "summary": "I pull the miller round."}],
     ruling((miller.id, "afraid")))
ROLL[0] = ("success", 1)
check("the act's roll failed (nothing applied): no assault", harmed(miller) == 0 and offenses(miller) == 0, harmed(miller))

# ---------------------------------------------------------------- a step that did not happen, in both positions; no victim guessed
for on in (False, True):
    key(on)
    cool()
    pos = "on" if on else "off"
    smith, apprentice = person("Gerrit Vale", "smith"), person("Pell Vale")
    scene(smith, apprentice)
    line("I seize the smith by the apron and haul him off his stool.",
         [{"kind": "other", "target": smith.id, "force": True, "summary": "I haul the smith off his stool."}], ruling(sense="no"))
    check(f"key {pos}: a forced step the game refused records no assault", harmed(smith) == 0 and offenses(smith) == 0, harmed(smith))

    far = person("Liesel Brand", "farmer", where="riverhaven")
    scene(smith, apprentice, partner=smith)
    line("I grab Liesel by the shoulder.", [{"kind": "talk", "target": far.id, "force": True, "summary": "I grab Liesel by the shoulder."}])
    check(f"key {pos}: a forced talk whose person is not here: no assault on anyone, the one spoken with last not blamed",
          harmed(far) == 0 and harmed(smith) == 0 and harmed(apprentice) == 0 and offenses(smith) == 0, (harmed(far), harmed(smith)))

    scene(smith, apprentice, partner=smith)
    line("I grab hold of someone and drag them aside.", [{"kind": "other", "force": True, "summary": "I drag someone aside."}], ruling())
    check(f"key {pos}: a forced step that names nobody: no victim guessed (the one spoken with last not blamed)",
          harmed(smith) == 0 and harmed(apprentice) == 0, (harmed(smith), harmed(apprentice)))

    scene(smith, apprentice)
    real_show = ws.on_show
    ws.on_show = lambda intent, text: ws.ask_back("talk_whom", text, "a test's question: which one")   # a handler that asks back
    line("I grab the smith and show him the brand.", [{"kind": "show", "target": smith.id, "item": "brand", "force": True, "summary": "I show the smith the brand."}])
    ws.on_show = real_show
    store.clear_question(); ws.pending_clarify = None
    check(f"key {pos}: a forced step that was asked back records no assault", harmed(smith) == 0 and offenses(smith) == 0, harmed(smith))
key(True)

# ---------------------------------------------------------------- forced talk, nothing said: the act alone, nobody asked to answer
cool()
pedlar, onlooker = person("Nim Harrow", "merchant"), person("Sela Pike")
scene(pedlar, onlooker)
heard0 = list(store.load_npc(pedlar.id).heard or [])
calls = line("*I pull Nim down behind the water trough as the cart goes by.*",
             [{"kind": "talk", "target": pedlar.id, "force": True, "summary": "I pull Nim down behind the trough."}], ruling((pedlar.id, "grateful")))
check("forced talk, nothing said: one act ruling, no reply asked", calls.get("ActRuling", 0) == 1
      and calls.get("NPCReply", 0) == 0 and calls.get("NPCSpeech", 0) == 0, calls)
check("...no conversation row and nothing told to the person", not ws.convo and list(store.load_npc(pedlar.id).heard or []) == heard0,
      (ws.convo, store.load_npc(pedlar.id).heard))
check("...and the help it was (grateful) is no assault", harmed(pedlar) == 0 and offenses(pedlar) == 0, harmed(pedlar))

# ---------------------------------------------------------------- forced talk with words, halted by a scuffle: no reply
cool()
porter = person("Ulric Fenn", "hunter")
scene(porter, onlooker)
FIGHT[0] = True
calls = line('I shove the porter back against the door. "Stay there."',
             [{"kind": "talk", "target": porter.id, "force": True, "speech": "Stay there.", "summary": "I shove the porter back."}],
             ruling((porter.id, "afraid")))
FIGHT[0] = False
check("forced talk with words, and the person fights back: the assault stands and no reply is asked",
      harmed(porter) == 1 and calls.get("NPCReply", 0) == 0 and calls.get("NPCSpeech", 0) == 0, (harmed(porter), calls))

# ---------------------------------------------------------------- what an act changed, on the step's operation
cool()
tanner, girl = person("Hesk Morrow", "merchant"), person("Lina Morrow")
scene(tanner, girl)
RULE[0] = ruling((tanner.id, "afraid"), (girl.id, "hostile"))
with ws.operation("action:other", "I grab the tanner") as op:
    ws.on_other(A(kind="other", target=tanner.id, force=True, summary="I grab the tanner"), "I grab the tanner")
changed = getattr(op, "changed", None)
check("the step's operation keeps who the act changed and how, where the change was written",
      changed is not None and (tanner.id, "afraid") in [tuple(x) for x in changed], changed)
check("...and not a change the act's own writer skipped (one outside a situation is never made hostile)",
      changed is not None and (girl.id, "hostile") not in [tuple(x) for x in changed], changed)
with ws.operation("action:look", "x") as op2:
    pass
check("...and a new step's record begins empty", getattr(op2, "changed", None) == [], getattr(op2, "changed", None))

# ---------------------------------------------------------------- a situation's person part: the effect through its own writer
cool()
town = pulse.town_of(ws.world, PLACE)
folk = [n for n in retrieval.people_in_town(store, ws.world, town)]
with ws.operation("test", "a brawl") as opb:
    st = store.load_world_state() or {}
    th = {"id": "th824", "title": "A brawl at the inn", "tier": "normal", "place": PLACE, "times": [ws.minutes, ws.minutes + 9 * 1440],
          "status": "active", "made": ws.minutes, "clues": [], "paths": [], "stage": 0, "stages": [{"description": "A brawl.", "effects": []}],
          "kind": "unrest", "groups": ["everyone"], "fallout": {"description": "The inn is wrecked.", "effects": []}}
    st.setdefault("threads", []).append(th)
    prop = {"people": [{"who": folk[1].id, "stake": "harmed", "want": "safety"}],
            "conditions": [{"on": PLACE, "kind": "danger", "label": "a brawl in the common room", "by": "the drunk drovers", "by_kind": "group"}]}
    acc, _ = situations.check(SituationParts.model_validate(prop), store, ws.world, "normal", random.Random(7), town=town, ways=False,
                              now=ws.minutes, players=(ws.acting,))
    situation_parts.register(store, ws.world, st, th, acc, ws.minutes, catalog=ws.catalog, ways=False)
    store.save_world_state(st)
th = pulse.thread_of(store.load_world_state(), "th824")
part_who = next((a["who"] for a in th["parts"] if a.get("kind") == "person"), "")
victim = store.load_npc(part_who) if part_who else None
if victim is None:
    check("the brawl has a person part to stand in for", False, th["parts"])
else:
    scene(victim, onlooker)
    T = targets.targets_for(ws, ws.acting)
    pcode = next((t.code for t in T.rows if t.kind == "person" and t.who == part_who and "." in t.code), "")
    calls = line("I grab the brawler by the hair and drag him off the table.",
                 [{"kind": "other", "target": part_who, "force": True, "summary": "I drag the brawler off the table."}],
                 ruling((pcode, "terrified")))
    part = next(a for a in pulse.thread_of(store.load_world_state(), "th824")["parts"] if a.get("who") == part_who)
    check("a situation's person part made terrified through its own writer (keep_changes): an assault on that person",
          (part.get("willing") or {}).get(ws.acting) == "terrified" and harmed(victim) == 1, (part.get("willing"), harmed(victim), pcode, calls))

# ---------------------------------------------------------------- (round 2) a warning's wary on the target is no assault
cool()
warner, warned = person("Jory Cask"), person("Mott Cask")
scene(warner, warned)
th_w = {"id": "th824w", "parts": [{"kind": "person", "who": warner.id}, {"kind": "person", "who": warned.id}], "changes": []}
with ws.operation("action:other", "I grab Mott by the shoulder") as opw:
    situation_parts.keep_changes(ws, {}, th_w, {"kind": "acted", "by": ws.acting}, [{"n": 1, "part": 1, "becomes": "warns", "about": 2}])
    ws.after_force(A(kind="other", target=warned.id, force=True, summary="I grab Mott"), "I grab Mott by the shoulder")
check("a wary a third person's warning wrote on the step's target is recorded, and is no assault (law.yaml effects)",
      (warned.id, "wary") in [tuple(x) for x in opw.changed] and harmed(warned) == 0 and offenses(warned) == 0, (opw.changed, harmed(warned)))

# ---------------------------------------------------------------- (round 3) the law judges the one the reader named, never one the game filled in
from engine import mentor
for on in (True, False):
    key(on)
    pos = "on" if on else "off"
    cool()
    mate, other_ = person("Brin Holloway"), person("Tess Holloway")
    scene(mate, other_, partner=mate)
    line(f"I grab someone by the collar and make them talk ({pos}).",
         [{"kind": "other", "force": True, "checks": ["intimidation"], "summary": "I grab someone by the collar."}],
         ruling((mate.id, "afraid"), chk="intimidation"))
    check(f"key {pos}: a forced step naming no one, carrying a social check (the game puts it on the one spoken with): no assault on them",
          harmed(mate) == 0 and offenses(mate) == 0 and harmed(other_) == 0, (harmed(mate), offenses(mate), harmed(other_)))
    mate, other_ = person("Cal Holloway"), person("Nell Holloway")
    scene(mate, other_, partner=mate)
    line(f"I shove whoever is nearest and tell them to move ({pos}).",
         [{"kind": "talk", "force": True, "speech": "Move.", "summary": "I shove whoever is nearest."}], ruling((mate.id, "afraid")))
    check(f"key {pos}: a forced talk naming no one (the talk settles on the one spoken with): no assault on anyone",
          harmed(mate) == 0 and harmed(other_) == 0, (harmed(mate), harmed(other_)))
key(True)

# ---------------------------------------------------------------- (round 4) a step the audit rewrote is captured too, before any handler fills it in
PLANS: list = []
real_plan, real_verdict = stub.a_ActionPlan, getattr(stub, "a_AuditVerdict", None)
stub.a_ActionPlan = lambda u, k: {"actions": PLANS.pop(0)} if PLANS else real_plan(u, k)
stub.a_AuditVerdict = lambda u, k: {"matches": False, "reason": "the line names no one in particular"}
for on in (True, False):
    key(on)
    pos = "on" if on else "off"
    cool()
    kel, ivo = person("Kel Dunn", "merchant"), person("Ivo Dunn")
    scene(kel, ivo, partner=kel)
    PLANS[:] = [[{"kind": "other", "force": True, "target": ivo.id, "summary": "I grab Ivo."}],
                [{"kind": "other", "force": True, "checks": ["intimidation"], "summary": "I grab someone and make them talk."}]]
    RULE[0] = ruling((kel.id, "afraid"), chk="intimidation")
    ws.turn(f"I grab someone by the collar and make them talk ({pos}).")
    PLANS[:] = []
    check(f"key {pos}: the audit's own reading names no one, carries a social check (the game puts it on the one spoken with): no assault on them",
          harmed(kel) == 0 and offenses(kel) == 0 and harmed(ivo) == 0, (harmed(kel), offenses(kel), harmed(ivo)))
stub.a_ActionPlan = real_plan
if real_verdict is not None:
    stub.a_AuditVerdict = real_verdict
else:
    del stub.a_AuditVerdict
key(True)

# ---------------------------------------------------------------- (round 3) the forced talk keeps the whole line for whom it is meant
cool()
wren2, by = person("Wren Ashcombe", "merchant"), person("Odda Pine")
scene(wren2, by)
mentor.set_stage(ws.player, "hunt")                     # Maren beside the character: a line that names no one else is hers
calls = line('I grab Wren by the arm. "Who sent you?"',
             [{"kind": "talk", "target": wren2.id, "force": True, "speech": "Who sent you?", "summary": "I grab Wren by the arm."}],
             ruling((wren2.id, "afraid")))
mentor.set_stage(ws.player, "")
maren = {t: v for t, v in calls.items() if t.startswith("Mentor") and v}
check("Maren beside the character, a forced talk with words at a person the line names: that person answers, not Maren",
      calls.get("NPCReply", 0) + calls.get("NPCSpeech", 0) >= 1 and not maren          # (a reply asked again for the town's worn phrase)
      and ("Stranger", "Who sent you?") in ws.convo and any(w == "Wren Ashcombe" for w, _ in ws.convo), (calls, ws.convo))
check("...and the frame is still told the words said, not the deed", FRAME_ASKED and "Who sent you?" in FRAME_ASKED[0]
      and "grab wren by the arm" not in FRAME_ASKED[0].lower(), [f[-400:] for f in FRAME_ASKED])

# ---------------------------------------------------------------- the other kinds keep their handlers: no ruling, no assault (key on)
cool()
hawker = person("Odo Brisk", "merchant")
scene(hawker, onlooker)
line("I shove past the hawker toward the back door.", [{"kind": "move", "destination": "the back door", "target": hawker.id, "force": True,
                                                       "summary": "I shove past the hawker."}])
check("a forced step of another kind (a move): no ruling of what it did to anyone, so no assault (key on)", harmed(hawker) == 0, harmed(hawker))

print("\nALL PASS" if not bad else f"\n{len(bad)} FAILED: {bad}", file=sys.__stdout__)
sys.exit(1 if bad else 0)
