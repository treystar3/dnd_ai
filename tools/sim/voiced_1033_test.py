"""(f1033, f1034) A townsperson's reply decided as before, then written as a passage by a second call (docs/design/86_townsfolk_voices.md
section 3; npc/voiced.py, npc/passing.py, data/rules/voiced.yaml, llm/contracts.py heard_contract and NPCVoice, llm/gateway.py turns).
Held, most of it through the real turn, on people of the test's own in Parth and in Willowmead:
- the switch ships off, and off the request, its contract and its system prompt are the ones asked before; no second call;
- on, the passage is asked for outside the transaction, plain, with the samples and the talk so far as earlier turns, and shown as one
  block, its quoted words the reply's words for every later reader;
- a reply that decides or tells anything is said in its own words exactly, parted at most by what they do: turned round, added to or cut
  short twice, the decided words are shown; so they are when the call fails or is dropped;
- one that tells nothing, to a line somebody confides, or only judges what they told, finds its words again, and
  they tell nothing: a plain word, a question, a seat, or a helper they were given; a draft's words are shown letter for letter;
- in either, only what is used on the spot passes between them and "you", or the gift that was settled; nothing is told beside the words;
- the first request tells nothing of how they talk and asks for the words by the kind of line; every path out of scope is as before;
- a hidden motive, a clue held, a secret and a matter's worry never reach the second request;
- the operation run again asks the same, with the verdict check's answers kept though they would now differ;
- a style alone is asked for again only for a stock word or for doing the same as the last time;
- the speaker is named only where their own He or She opens what is done; a person not introduced is not named;
- a deed goes to them as what the player does; two characters are each spoken to as themselves;
- the start-up check refuses a broken table.
Run: python tools/sim/voiced_1033_test.py"""
import copy
import json
import re
import sys
from types import SimpleNamespace as NS
sys.path.insert(0, ".")
sys.path.insert(0, "tools")
import simlib
stub = simlib.Stub("warrior", 1033)
simlib.install(stub)
SHOWN = simlib.quiet_console()
import config                                                                                        # noqa: E402
from engine import actor, budget, data_check, ledger, operation, regard, routines, verdicts, wages   # noqa: E402
from llm import contracts, gateway, gbnf, plain                                                      # noqa: E402
from npc import life, prompts                                                                        # noqa: E402
from npc.models import NPC, Memory                                                                   # noqa: E402
from ui import console                                                                               # noqa: E402

bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


try:
    from npc import voiced
except ImportError:
    voiced = None
if voiced is None or not hasattr(contracts, "NPCVoice") or not hasattr(contracts, "heard_contract"):
    check("a reply's words are written by a second call (npc/voiced.py) under a contract of their own (llm/contracts.py NPCVoice), the "
          "line's kind read in the first (heard_contract)", False,
          (voiced is not None, hasattr(contracts, "NPCVoice"), hasattr(contracts, "heard_contract")))
    sys.exit(1)

# ---- the contracts and the switch
V = voiced.V
check("the switch ships on, and the tables pass their check", re.search(r"^enabled: true$", __import__("pathlib").Path("data/rules/voiced.yaml").read_text(encoding="utf-8"), re.M) and not V["enabled"] and not [p for p in data_check.check() if "voiced" in p or "npc_voice" in p],
      (V["enabled"], [p for p in data_check.check() if "voice" in p]))
today = contracts.NPCReply.model_json_schema()
check("a reply's schema has no place for the passage or the kind of line, and the note is still last",
      not {"passage", "heard_as", "need"} & set(today["properties"]) and list(today["properties"])[-1] == "journal_note", list(today["properties"]))
for noted in (True, False):
    for promised in (True, False):
        base = contracts.reply_contract(promised, noted=noted)
        heard = contracts.heard_contract(base, tuple(V["kinds"]), tuple(V["needs"]))
        hs = heard.model_json_schema()
        extra = [p for p in hs["properties"] if p not in base.model_json_schema()["properties"]]
        check(f"heard, noted {noted}, promised {promised}: only the kind and the need are added, first and required, under the same title",
              extra == ["heard_as", "need"] and list(hs["properties"])[:2] == extra and set(extra) <= set(hs["required"]) and hs["title"] == "NPCReply"
              and ("journal_note" in hs["properties"]) == noted and "passage" not in hs["properties"] and gbnf.grammar(hs), list(hs["properties"]))

# ---- people and a talk
ORDER = []
console.put("narrate", lambda t, *a, **k: ORDER.append(("narrate", "", str(t))))
console.put("npc_says", lambda label, speech, gesture="": ORDER.append(("npc_says", label, str(speech), gesture)))
console.put("dialogue", lambda before, who, speech, after: ORDER.append(("dialogue", who, str(speech))))
DEBUG = []
console.put("debug", lambda m, *a, **k: DEBUG.append(str(m)))
ASKED = []                                                    # (title, the operation open, the messages, plain)
FAIL, DROP = set(), set()
real = simlib.below()


def chat(**k):
    title = k["format"].get("title")
    op = operation.current()
    ASKED.append(NS(title=title, op=op.kind if op is not None else None, messages=copy.deepcopy(k["messages"]), plain=k.get("plain"), format=k["format"]))
    if title in FAIL:
        raise ConnectionError("the model server cannot be reached")
    return real.chat(**k)


SPY = simlib.stand_in(chat=chat, embed=None)
_allow = budget.allow


def allow(task, chars):
    if task in DROP:
        raise budget.Dropped(task, "no room this turn (the test's)")
    return _allow(task, chars)


budget.allow = allow
routines.away = lambda *a, **k: False
HEARD = {"heard_as": "other", "need": "none"}
PASSAGES = []


def reply_of(u, k):
    out = {"speech": "Quiet enough, most days.", "intent": "small_talk", **(stub.reply_extra or {})}
    return {**out, **{f: v for f, v in HEARD.items() if f in k["format"]["properties"]}}


stub.reply_extra = None
stub.a_NPCReply = reply_of
stub.a_NPCVoice = lambda u, k: {"passage": PASSAGES.pop(0) if PASSAGES else "nothing left"}

PLACE = "tilted_plough"
g = simlib.campaign("voiced_1033", seed=1033, location=PLACE, minutes=2 * 1440 + 60)
ws, store = g.scene, g.store
ws.enter(PLACE)
simlib.notes_seen(ws)
made = [0]


def person(name, role="baker", known=True, scene=None, **more):
    made[0] += 1
    w = scene or ws
    n = NPC(id=f"v{made[0]}", name=name, people="human", role=role, location=w.player.location, tier="known", epithet=f"the {role} by the door",
            **{"gender": "female", "personality": "Brisk and kind.", "activity": "at work", "traits": [], "knowledge_groups": ["everyone"], "concern": "the price of flour", "concern_from": "profile", **more})
    r = regard.own(n, w.acting)
    r.met, r.name_known, r.trust, r.first_met, r.last_talk_at = True, known, 50, w.minutes - 60, w.minutes - 60
    w.store.save_npc(n)
    return n


CLOCK = {}


def seat(*people, scene=None):
    w = scene or ws
    w.store.meta.minutes = CLOCK.setdefault(id(w), w.minutes)      # the hour everybody is at work
    with w.operation("test", "the people here") as op_:
        ps = w.store.load_place(w.player.location)
        ps.residents = [p.id for p in people]
        w.store.save_place(ps)
        w.residents = [w.store.load_npc(p.id) for p in people]
        w.refresh_present()
        w.end_conversation()
        w.last_spoken, w.recent_narration = None, []
        w.__dict__["_said_in_town"] = []                      # (f350) the lines of the others here share words of the test's
    assert op_.state == "committed" and {n.id for n in w.present} == {p.id for p in people}, [n.id for n in w.present]


def say(npc, words, draft, passages=(), kind="other", need="none", scene=None, plan=None, fresh=True):
    """One line said to npc: the draft and the passages the stand-in answers with. Returns what was asked and shown."""
    w = scene or ws
    if fresh:
        seat(npc, scene=w)
    HEARD.update(heard_as=kind, need=need)
    PASSAGES[:] = list(passages)
    stub.reply_extra = {"speech": "Quiet enough, most days.", **draft}
    a, o = len(ASKED), len(ORDER)
    stub.plan = plan or [{"kind": "talk", "target": npc.id, "speech": words}]
    try:
        w.turn(f'I say, "{words}"')
    finally:
        stub.plan = stub.reply_extra = None
    got = [x for x in ASKED[a:] if x.title in ("NPCReply", "NPCVoice", "DialogueFrame")]
    return NS(replies=[x for x in got if x.title == "NPCReply"], voices=[x for x in got if x.title == "NPCVoice"],
              frames=[x for x in got if x.title == "DialogueFrame"],
              shown=[x for x in ORDER[o:] if x[0] != "narrate" or '"' in x[2]], left=list(PASSAGES),        # who comes and goes is not the reply
              spoken=(w.convo[-1][1] if w.convo else ""))


last = lambda x: x.messages[-1]["content"]
whole = lambda x: "\n".join(m["content"] for m in x.messages)
ACT = "{n} sets the basket down on the counter, turns the lamp a little so it stops smoking, and pulls a stool out from under the table."
PUTS = '{n} coils the rope and hangs it on its peg.'
shows = lambda r: r.shown[-1][2] if r.shown else ""
fell = lambda r, draft: len(r.voices) == 2 and r.spoken == draft and not any(x[0] == "narrate" for x in r.shown)


def split(n, first, second=""):
    return f'"{first}" {ACT.format(n=n)}' + (f' "{second}"' if second else "")


# ---- off: today's request
odile = person("Odile Marsh")
BUILT = []
_rr = life.reply_request


def rr(*a, **k):
    BUILT.append(_rr(*a, **k))
    return BUILT[-1]


life.reply_request = rr
r = say(odile, "How is the bread today?", {"speech": "Fresh this morning, all of it."})
req = BUILT[-1]
check("off: one call for the words, under today's contract and system prompt, its two messages the request as built",
      len(r.replies) == 1 and not r.voices and r.replies[0].format == contracts.NPCReply.model_json_schema()
      and [m["content"] for m in r.replies[0].messages] == [prompts.CONVERSATION_SYSTEM, req.prompt.render()], len(r.replies))
check("...and shown as today", any(x[2] == "Fresh this morning, all of it." for x in r.shown if x[0] in ("npc_says", "dialogue")), r.shown)
OFF_SYSTEM = r.replies[0].messages[0]["content"]

# ---- on: the passage, outside the transaction, with earlier turns
V["enabled"] = True
legacy0 = set(operation.legacy())
p1 = split("Odile", "Some of it is still warm.", "The carter takes the rest.")
P1 = p1.replace('Some of it is','Some of it\'s')
r = say(odile, "Is any of it still warm?", {"speech": "Some of it's still warm. The carter takes the rest."}, [p1], kind="asks_them")
check("on: the draft is asked for with the line's kind, then the passage once", len(r.replies) == 1 and len(r.voices) == 1
      and "heard_as" in r.replies[0].format["properties"], (len(r.replies), len(r.voices)))
v = r.voices[0]
check("...outside any transaction, plain, and not in the ratchet's residue", v.op is None and v.plain == "passage" and set(operation.legacy()) == legacy0
      and "npc_voice" not in operation.legacy(), (v.op, v.plain))
roles = [m["role"] for m in v.messages]
check("...a system message, then pairs of asked and answered, then the request", roles[0] == "system" and roles[-1] == "user" and len(roles) > 6
      and roles[1:-1] == ["user", "assistant"] * ((len(roles) - 2) // 2), roles)
check("...the samples are this table's, in the form of this asking: their words given as they are said",
      {m["content"] for m in v.messages if m["role"] == "assistant"} <= {s["passage"] for s in V["samples"]}
      and all("MUST SAY: " in m["content"] for m in v.messages[1:-1] if m["role"] == "user"))
check("...what they said is quoted, the decided words are given, and nothing they know beside them", 'You say: "Is any of it still warm?"' in last(v)
      and "The carter takes the rest." in last(v).split("MUST SAY: ")[1].split("\nFOR: ")[0] and f"KNOW: {V['nothing']}\n" in last(v) and "price of flour" not in last(v), last(v))
check("...shown as one block, and never the draft or a frame", r.shown[-1] == ("narrate", "", P1) and not r.frames
      and not any(x[0] in ("npc_says", "dialogue") for x in r.shown), r.shown)
check("...the quoted words are the reply's words for the talk and their memory of it", r.spoken == voiced.words(P1) and "Odile sets" not in r.spoken
      and store.load_npc(odile.id).said[-1] == r.spoken, r.spoken)
kept, shown = store.load_story()
check("...kept so an old reader shows it again", shown == {"type": "narration", "text": P1, "speaker": "Odile Marsh", "speech": r.spoken} and kept[-1] == P1, shown)
p2 = '"The carter, mostly." She lifts a cloth off the tray by the window and looks under it, counting with one finger.'
r = say(odile, "And who buys it all?", {"speech": "The carter, mostly."}, [p2], kind="asks_them", fresh=False)
talk = [m["content"] for m in r.voices[0].messages[1:-1]]
check("the next line carries the talk so far as turns, the earlier passage whole", talk[-1] == P1 and "Is any of it still warm?" in talk[-2], talk[-2:])
check("...and the first words between them were not framed twice", odile.id in ws.__dict__["_framed_here"])

# ---- each thing settled: its words missed and named, then said; missed twice, the draft
from engine import wages                                                                              # noqa: E402
low, high = wages.pay_range(60)
PAY = round((low + high) / 2)
fact = next(f for f in sorted(ws.world.facts_known_by({"everyone"}), key=lambda f: f.id) if len(re.findall(r"[a-z]{5,}", f.text.lower())) > 6)
FACT = " ".join(fact.text.replace('"', "").split())
MISS = "It's been a long morning and I've not sat down once."
CASES = [("a price", "How much for the loaf?", dict(speech="That loaf is 3 copper.", intent="share"), "asks_them"),
         ("work offered", "Is there any work here?", dict(speech=f"I'll pay you {PAY} copper to stack the barrels, an hour of it.", offers_work={"task": "stack the barrels", "pay": PAY, "minutes": 60}), "asks_place"),
         ("a fact revealed", fact.text[:120].replace('"', ""), dict(speech=FACT, intent="share", reveals=[fact.id]), "asks_place"),
         ("a refusal", "Open the back room for me.", dict(speech="No. I won't open that room.", intent="refuse"), "other")]
for i, (what, line, draft, kind) in enumerate(CASES):
    first = f"Tessa Vale{'abcdefgh'[i]}"
    good = split("Tessa", draft["speech"])
    n = person(first)
    r = say(n, line, draft, [split("Tessa", MISS), good], kind=kind)
    check(f"{what}: missed, it is asked for once more and named; said, it is shown", len(r.voices) == 2 and shows(r) == good and draft["speech"][:12] in last(r.voices[1])
          and r.voices[1].messages[-2]["content"].strip() == split("Tessa", MISS) and last(r.voices[1]).count("Write it again") == 1, (len(r.voices), r.shown, DEBUG[-3:]))
    n = person(f"Wilma Thorn{'abcdefgh'[i]}")
    r = say(n, line, draft, [split("Wilma", MISS), split("Wilma", MISS + " Not once.")], kind=kind)
    check("...missed twice, the draft is shown, as today", len(r.voices) == 2 and not any(MISS[:20] in str(x) for x in r.shown) and r.spoken == draft["speech"], (len(r.voices), r.shown))

# ---- a name given, and not given
n = person("Ylva Storm", known=False)
r = say(n, "Who are you, then?", dict(speech="Ylva. Ylva Storm.", told_own_name=True), [split("Ylva", "Ylva. Ylva Storm.")], kind="asks_them")
check("a name given is said, and the label is the name from there", len(r.voices) == 1 and store.load_story()[1]["speaker"] == "Ylva Storm", (len(r.voices), r.shown[-1:]))
n = person("Sigrun Falk", known=False)
r = say(n, "Fine day for it.", dict(speech="Fine enough."), [split("Sigrun", "Fine enough.")])
check("a person not introduced is not named to the model, nor on the page in what they do", r.voices and "Sigrun" not in whole(r.voices[0]) and "Sigrun" not in shows(r)
      and "The baker by the door sets the basket" in shows(r), (r.shown[-1:], r.voices and last(r.voices[0])))
n = person("Hedda Brask", known=False)
r = say(n, "Something is out there.", dict(speech="Where was it?"), [f'"Not while old Hedda\'s here. Where was it?" {PUTS}'.replace("{n}", "She"), f'"Where was it, by the wall?" {PUTS}'.replace("{n}", "She")], kind="danger")
check("...a name the draft did not give is not given in words of their own finding", len(r.voices) == 2 and "Hedda" not in str(r.shown), (len(r.voices), r.shown[-1:]))

# ---- a gift
n = person("Alva Rooke")
GIFT = {"name": "a brass token", "description": "A worn brass token."}
hand = '"Take this brass token." Alva turns out the drawer under the counter, finds it at the back and hands it across to you.'
r = say(n, "Can you help me at the gate?", dict(speech="Take this brass token.", intent="help", gives=GIFT), [split("Alva", "Take this brass token."), hand])
check("a gift: said but not handed over is a miss; handed over, it is shown and held", len(r.voices) == 2 and shows(r) == hand and any("brass token" in k.name for k in ws.player.character.key_items)
      and "brass token" in last(r.voices[0]).split("MUST DO: ")[1].split("\n")[0], (len(r.voices), r.shown[-1:], DEBUG[-3:]))
n = person("Alma Rooke")
two = '"Take this brass token." Alma takes the brass token and a key out of the drawer and hands them to you.'
r = say(n, "Can you help me at the gate?", dict(speech="Take this brass token.", intent="help", gives=GIFT), [two, two + " "])
check("...and nothing goes with it", fell(r, "Take this brass token."), (len(r.voices), r.shown))

# ---- nothing kept back reaches the request
CLUE = "The quarrymaster keeps a second ledger beneath the chapel flagstones."
for intent in ("withhold", "lie", "refuse"):
    n = person(f"Marta Quill{intent[:2]}", motive="to poison the reeve before the harvest fair", concern="the reeve watches the storehouse", concern_from="th_77",
               mood="set on having it done", mood_source="motive", memories=[Memory(day=1, turn=-1, text="Bought hemlock from the tinker.", kind="own_life", subject="", source="self")])
    cf = NS(id="clue:th_77:0", text=CLUE)
    from engine import matters
    _clues, matters.clue_facts = matters.clue_facts, lambda *a: [cf]
    try:
        r = say(n, "What do you know of the quarry and its ledger?", dict(speech="No. I won't talk about the quarry, there's nothing to tell.", intent=intent), ["x", "x"], kind="asks_place")
        ask = "\n".join(whole(x) for x in r.voices)
        check(f"{intent}: no clue, motive, matter's worry or errand of theirs in what is asked", len(r.voices) == 2 and not re.search(
            r"second ledger|flagstones|poison|reeve|hemlock|having it done|storehouse", ask) and CLUE[:20] in whole(r.replies[0]), ask[-900:])
    finally:
        matters.clue_facts = _clues
n = person("Dorte Lunn", motive="to sell the mill out from under her brother")
r = say(n, "Have you any plans?", dict(speech="Bread, mostly."), ["x", "x"], kind="asks_them")
check("a hidden motive is not told", len(r.voices) == 2 and "her brother" not in whole(r.voices[0]) and "her brother" in whole(r.replies[0]))
check("no words of a lie are marked as one", all("lie" not in re.findall(r"[a-z]+", last(x)) for x in r.voices))
_sl, _sa, _st = ws.secret_lines, ws.secret_after, ws.secret_text
ws.secret_after = lambda *a: None
ws.secret_text = lambda s: CLUE
try:
    ws.secret_lines = lambda npc, speech: ([], {"open": False, "pressed": True, "secret": {"kind": "arc"}})
    r = say(person("Inge Sparr"), "What is under the chapel?", dict(speech="Dust, I'd think."), ["x", "x"], kind="asks_place")
    check("a secret still shut reaches nothing", len(r.voices) == 2 and "second ledger" not in whole(r.voices[0]) and "flagstones" not in whole(r.voices[0]))
    ws.secret_lines = lambda npc, speech: ([f"[THE GAME HAS DECIDED: they have won you over. You tell them what you know now: {CLUE} Say all of it.]"],
                                           {"open": True, "pressed": True, "secret": {"kind": "arc"}})
    n = person("Jonna Reld")
    good = split("Jonna", CLUE)
    r = say(n, "Tell me about the quarry.", dict(speech=CLUE, intent="share"), [split("Jonna", MISS), good], kind="asks_place")
    check("a secret that has opened must be said: missed, then told", len(r.voices) == 2 and r.shown[-1][2] == good and "ledger" in last(r.voices[1]), (len(r.voices), r.shown[-1:]))
finally:
    ws.secret_lines, ws.secret_after, ws.secret_text = _sl, _sa, _st

# ---- run again, the same asked: the verdict check's answer is kept though it would now differ
flips = [0]
_found = verdicts.found


def flip(text, embed=None, confided=None):
    flips[0] += "cold business" in text
    return ["It's a cold business."] if "cold business" in text and flips[0] == 1 else ["That's a sorry road."] if "sorry road" in text else []


verdicts.found = flip
n = person("Petra Holt")
one = '"It\'s a cold business. When did she go, was it sudden?" Petra moves the cloths off the chair by the fire and turns it round so that it faces you, and leaves the dough where it is. "Sit there."'
r = say(n, "My mother died last month.", dict(speech="I'm sorry."), [one], kind="loss")
check("the verdict check ran once for the passage, its answer kept across the operation's runs", flips[0] == 1 and len(r.voices) == 1, (flips[0], len(r.voices)))
check("...the judging sentence is cut and the rest shown", "cold business" not in shows(r) and "When did she go" in shows(r), r.shown[-1:])
check("...the draft is not sent, and a loss is met with none of their own life", "MUST SAY" not in last(r.voices[0]) and "the price of flour" not in last(r.voices[0]) and V["kinds"]["loss"]["for"][:40] in last(r.voices[0]), last(r.voices[0]))
check("...the samples are of the kinds that find their words, asked the same way", all("MUST SAY" not in m["content"] for m in r.voices[0].messages[1:-1])
      and {m["content"] for m in r.voices[0].messages if m["role"] == "assistant"} <= {s["passage"] for s in V["samples"] if s["kind"] in V["free"] and not s.get("kept")})
r = say(person("Pia Holt"), "I have to walk to Redstone.", dict(speech="That's a sorry road. The carter goes at noon."), [split("Pia", "The carter goes at noon.")], kind="trouble")
check("a judging sentence is cut from a draft that decided nothing before its words are kept", len(r.voices) == 1 and r.spoken == "The carter goes at noon." and "sorry road" not in last(r.voices[0]), (r.spoken, r.shown))
r = say(person("Pim Holt"), "I have to walk to Redstone.", dict(speech="That's a sorry road. No.", intent="refuse"), [split("Pim", "That's a sorry road. No.")], kind="trouble")
check("...and from none that did", len(r.voices) == 1 and r.spoken == "That's a sorry road. No.", (r.spoken, r.shown))
verdicts.found = _found
_g = verdicts.found
verdicts.found = lambda text, embed=None, confided=None: ["We all carry something,"] if "carry something" in text else []
n = person("Asta Rolfe")
r = say(n, "Good day.", dict(speech="Good day to you."),
        ['"We all carry something," she says, and turns back to the tray to shift the loaves from one side to the other. "Good day."', split("Asta", "Good day. What was it you wanted?")], kind="greeting")
verdicts.found = _g
check("a cut that leaves a speaker's tag with nothing said is a miss", len(r.voices) == 2 and "you wanted" in shows(r), (len(r.voices), r.shown[-1:]))

# ---- a failure costs style, never a turn
n = person("Karin Oake")
FAIL.add("NPCVoice")
r = say(n, "Good morning to you.", dict(speech="And to you."), kind="greeting")
FAIL.clear()
check("a call that fails: the draft, and the turn stands", any(x[2] == "And to you." for x in r.shown) and r.spoken == "And to you.", r.shown)
DROP.add("npc_voice")
n = person("Lotte Birk")
fb = len(gateway.FALLBACKS)
r = say(n, "Good evening to you.", dict(speech="And to you, stranger."), ["x"], kind="greeting")
DROP.clear()
check("a dropped call: the draft, no fallback counted", not r.voices and r.spoken == "And to you, stranger." and len(gateway.FALLBACKS) == fb, (len(r.voices), r.spoken))

# ---- the narrator's checks, on the action alone
from engine import phantoms                                                                           # noqa: E402
_src = phantoms._source
phantoms.use(lambda: ["dragon", "wolf"])
CAUGHT = [("a creature that is not here", '"Only the shutter." A dragon lands on the roof across the yard and folds its wings, and she drops the tray on the floor.'),
          ("first person outside the words", '"Only the shutter." I pull the shutter closed and push the bolt across with the heel of my hand, and the lamp steadies.'),
          ("coin that never moved", '"Only the shutter." She counts out the change and you pocket the coins, and she shuts the drawer with her hip and goes back to the oven.')]
for what, wrong in CAUGHT:
    n = person(f"Edda {what.split()[1].title()}")
    r = say(n, "What was that noise?", dict(speech="Only the shutter."), [wrong, split("Edda", "Only the shutter.")])
    check(f"{what} is caught in what they do", len(r.voices) == 2 and shows(r) == split("Edda", "Only the shutter."), (len(r.voices), r.shown[-1:]))
n = person("Frida Oster")
r = say(n, "Any news of the road?", dict(speech="I saw a wolf by the ford."), [split("Frida", "I saw a wolf by the ford.")], kind="asks_place")
check("...and never in what they say", len(r.voices) == 1 and "a wolf by the ford" in shows(r), (len(r.voices), r.shown[-1:]))
phantoms.use(_src)
n = person("Helga Dane")
r = say(n, "Something is out there.", dict(speech="Where was it?"), [split("Helga", "Go and ask Perrivale at the lower lock."), split("Helga", "Where was it, by the wall?")], kind="danger")
check("a person they were never told of is sent back", len(r.voices) == 2 and "Perrivale" not in shows(r), (len(r.voices), r.shown[-1:]))
check("...and a retry at the gateway keeps the samples before it", [m["role"] for m in r.voices[1].messages[:3]] == ["system", "user", "assistant"]
      and r.voices[1].messages[:len(r.voices[0].messages)] == r.voices[0].messages)

# ---- helpers: the trades this town has
from engine import truth                                                                              # noqa: E402
n = person("Nanna Fisk")
r = say(n, "My arm has been numb since the fall.", dict(speech="Oh. Which arm is it?"), ["x", "x"], kind="trouble", need="body")
healers = [t for t in truth.scene_of(ws).facts("town") if t.text.split(":")[0] in V["needs"]["body"]]
check("a trouble is met with who this town has for it, by name", healers and healers[0].text.replace(', not yet met', '') in last(r.voices[0]), (healers, last(r.voices[0])))
g2 = simlib.campaign("voiced_1033_b", seed=77, location="willowmead", minutes=2 * 1440 + 180)
w2 = g2.scene
w2.enter("willowmead")
simlib.notes_seen(w2)
n2 = person("Oda Klint", "fisher", scene=w2)
good = split("Oda", "Can you close your hand? Show me, slowly.")
r = say(n2, "My arm has been numb since the fall.", dict(speech="Oh. Which arm is it?"), [good], kind="trouble", need="body", scene=w2)
here2 = [t.text.replace(', not yet met', '') for t in truth.scene_of(w2).facts("town")]
know = last(r.voices[0]).split("KNOW: ")[1].split("\nFOR: ")[0]
check("a resident of Willowmead: shown there, with Willowmead's own people or nobody", r.shown[-1][2] == good and "Willowmead" in last(r.voices[0])
      and "Parth" not in know and (know == V["nothing"] or all(k.strip("- ") in here2 for k in know.strip().splitlines() if k.strip())), (know, here2, r.shown, len(r.voices), DEBUG[-3:]))
_facts = truth.Scene.facts
truth.Scene.facts = lambda self, name: [] if name == "town" else _facts(self, name)
n2 = person("Tilde Morn", "fisher", scene=w2)
r = say(n2, "My back is bad again.", dict(speech="Oh. How long has it been?"), ["x", "x"], kind="trouble", need="body", scene=w2)
truth.Scene.facts = _facts
check("...and a town with no healer names none", f"KNOW: {V['nothing']}" in last(r.voices[0]), last(r.voices[0]))

# ---- the review and the first live runs, in Willowmead
def fisher(name, **more):
    return person(name, "fisher", scene=w2, **more)


def tries(name, line, draft, *passages, kind="other", **more):
    n = fisher(name, **more)
    return say(n, line, draft, [x.replace("{n}", name.split()[0]) for x in passages], kind=kind, scene=w2)



# ---- what is told or decided is never said otherwise (docs/design/86 section 3): turned round twice, the decided words are shown
NET = {"kind": "deliver", "what": "net", "item": "net", "to": "Doraka", "count": 1}
TOLD = [("asks_place", "You may pass.", "You may not pass."), ("other", "You can leave the horse here.", "You can't leave the horse here."),
        ("asks_place", "No, I haven't seen him.", "Yes, I saw him."), ("asks_them", "Yes.", "No, you'll get nothing here."),
        ("asks_place", "The boat goes in the morning.", "The boat goes in the evening."), ("asks_them", "Two sons, both dead.", "Two sons, both well."),
        ("other", "The gate's shut at dusk.", "The gate's left open at dusk."), ("asks_them", "My father made it.", "My uncle made it."),
        ("accuses", "I did take it.", "I didn't take it."), ("other", "Take the long way round.", "Don't take the long way round."),
        ("trouble", "It isn't safe.", "It's safe enough."), ("loss", "He's alive.", "He's dead, I'm sorry."), ("danger", "Not much.", "A great deal of it."),
        ("trouble", "Ask the smith.", "Ask the priest."), ("danger", "I saw it go by.", "Nothing went by."), ("quarrel", "She was here on market day.", "She was never here."),
        ("greeting", "You may sit.", "You may not sit."), ("good_news", "I can't come.", "I'll come and see it."), ("kindness", "Yes, it was me.", "It was never me."),
        ("leaving", "The road's shut.", "The road's clear."), ("greeting", "Did you know the mill burned?", "Did you know the mill was sold?")]
for i, (kind, draft, wrong) in enumerate(TOLD):
    r = tries("Ivo Roe", "What about it?", dict(speech=draft), f'"{wrong}" {PUTS}', f'"{wrong}"  {PUTS}', kind=kind)
    check(f"{kind}: '{draft}' is never '{wrong}'", fell(r, draft), (len(r.voices), r.shown))
r = tries("Ivo Roe", "Can I help?", dict(speech="Take the net to Doraka for me.", offers_quest=NET), f'"Don\'t take the net to Doraka for me." {PUTS}', f'"Don\'t take the net to Doraka."  {PUTS}')
check("a request is never told not to be done", fell(r, "Take the net to Doraka for me."), (len(r.voices), r.shown))
for kind, draft, intent, good in (("asks_place", "The boat goes in the morning, and it doesn't wait.", "share", '"The boat goes in the morning," {n} says, and ties the rope off on its post. "And it does not wait!"'),
                                  ("trouble", "No. It is late, and I won't open up.", "refuse", '{n} pulls the shutter to. "No. It\'s late, and I won\'t open up."'),
                                  ("asks_them", "Two sons, both dead.", "small_talk", '"Two sons." {n} winds the line onto the board, all of it, and sets the board on the shelf. "Both dead."')):
    r = tries("Jory Roe", "What about it?", dict(speech=draft, intent=intent), good, kind=kind)
    check(f"kept and parted by what they do, it is shown at the first try: {draft}", len(r.voices) == 1 and shows(r) == ('Jory winds the line onto the board, all of it, and sets the board on the shelf. "Two sons, both dead."' if "sons" in draft else good.replace("{n}", "Jory").replace("And it does not wait!", "and it doesn't wait.").replace("It's late", "It is late")), (len(r.voices), r.shown, DEBUG[-3:]))

# ---- a thing passes between them and "you" only when it is one used on the spot, or the gift that was settled
from npc import passing                                                                              # noqa: E402
PASSED = ["{n} leaves the key on the counter for you.", "{n} takes the sword from your belt.", "{n} tucks a letter under your arm.", "{n} presses a coin into your palm.",
          "{n} slides coins across to you.", "{n} unhooks the lantern pole and brings it over to you.", "{n} finds a knife and drops it at your feet.", "{n} tosses an apple at you.",
          "{n} holds out a ring.", "{n} hands you a bowl with a key in it.", "{n} puts the cup and a knife in your hand.", "{n} takes your purse and weighs it.", "{n} turns the key over to you.",
          "{n} wraps the fish in a leaf and lays it beside you.", "You take the token and close your hand on it.", "{n} hangs a cloak round your shoulders.",
          "{n} hands over the key.",
          "{n} picks up a cup, reaches for the key and slides it to you.",
          "The baker hands the key to you.",
          "{n} slips something into your pocket.",
          "The key is yours now.",
          "{n} nods at the horse, which is for you.",
          "The key goes into your hand.",
          "{n} watches you pocket the key.",
          "{n} hands you a short knife.",
          "{n} hands you two brushes and a box of dry matches.",
          "{n} hands you the folded notes.",
          "{n} nudges a coin across the counter to you.",
          "{n} pats a coin into your palm.",
          "{n} takes two of your coins.",
          "{n} pockets one of your knives.",
          "{n} lets the ring fall into your palm.",
          "{n} reaches over and drops the key in your palm.",
          "With her eyes on yours {n} presses a coin into your palm.",
          "{n} hands you a small, heavy key.",
          "{n} puts the key down for a second, to make sure you take it.",
          "{n} hands you a heavy wooden key."]
SOUND = ["{n} pulls a stool out and sets it by the fire for you.", "{n} fills a cup with water from the jug and hands it to you.", "{n} pushes a bowl of broth across the table to you.", "{n} cuts a slice of bread and puts it in front of you.",
         "{n} lays a blanket over your knees.", "{n} hands you a clean cloth.", "{n} brings the lamp nearer to you.", "{n} moves a jar of mint to make space for you.", "{n} turns the ledger round so that you can read it.",
         "{n} holds up the iron bar for you to see, and sets it down on the slab.", "{n} coils the rope and looks at you over the top of it.", "{n} wipes the counter and nods at you.", "{n} puts the knife down and comes round the counter to you.",
         "{n} opens the door for you.", "{n} waves the mop at you.",
          "The baker pulls a stool out for you.",
          "{n} takes your hand.",
          "{n} fills your cup.",
          "{n} shuts the door behind you.",
          "{n} clears the plates off the table and sits across from you.",
          "{n} walks you to the door.",
          "{n} turns away from you and hangs the pan on its hook.",
          "{n} moves the basket off the bench so there is room for you.",
          "{n} stops just short of your shoulder.",
          "{n} stops a few feet from you.",
          "{n} halts a pace or two from you.",
          "{n}'s hand stops an inch from your sleeve.",
          "{n} keeps an arm's length from you.",
          "{n} takes in your height and the set of your shoulders.",
          "{n} watches you pull your knife from its sheath.",
          "{n} reaches over and straightens the lamp.",
          "{n} taps your badge with one finger.",
          "{n} notices the sword at your hip.",
          "{n} matches your pace, and puts herself between you and the road.",
          "{n}'s holding the lamp for you, and she's halfway to you before she stops.",
          "{n} stands watching you pull your knife.",
          "Her fingers brush your sleeve, and {n} holds you steady.",
          "{n} slices the bread and hands you the larger half.",
          "The old baker notices the sword at your hip.",
          "{n} takes hold of your elbow and waits for you to finish your work.",
          "{n} takes your hand, her large hand steadying your own.",
          "{n} takes a step back, and gives you a small, straight-faced nod.",
          "{n} takes your hand, her fingers heavy on your palm.",
          "Her hand stays there for a second to make sure you take it.",
          "{n} gives your hand a final steadying press."]
gives = lambda act: passing.refused(passing.passed(act.replace("{n}", "Kit")))
missed = [a for a in PASSED if not gives(a)]
check(f"{len(PASSED)} ways to give or take a thing are each seen, whatever the verb", missed == [], missed)
wrongly = [(a, gives(a)) for a in SOUND if gives(a)]
check(f"{len(SOUND)} sound actions pass nothing", wrongly == [], wrongly)
for kind, draft, said in (("loss", "I'm sorry.", '"What was she like?"'), ("asks_them", "Most days.", '"Most days."')):
    r = tries("Kit Roe", "My mother died.", dict(speech=draft), f"{said} {PASSED[0]}", f"{said} {PASSED[1]}", kind=kind)
    check(f"{kind}: a thing left for you, then one taken: the decided words are shown, and nothing is held", fell(r, draft) and "key" in last(r.voices[1]) and not w2.player.character.key_items, (len(r.voices), r.shown))
    for act in SOUND[:3]:
        r = tries("Lia Roe", "My mother died.", dict(speech=draft), f"{said} {act}", kind=kind)
        check(f"{kind}: sound: {act}", len(r.voices) == 1 and shows(r) == f"{said} {act}".replace("{n}", "Lia"), (len(r.voices), r.shown, DEBUG[-3:]))

# ---- a draft that only judges is no reply: where somebody confides, the words are found again
for i, (kind, line, draft) in enumerate((("other", "I've no idea who my people were.", "That's a bit of a pity for ya."), ("other", "I walked here from the coast.", "That's a lot for any woman to carry about."),
                          ("trouble", "My hand won't close.", "That doesn't sound right at all."), ("loss", "They hanged my uncle.", "Oh, that's a cruel thing for any man to bear, especially one who looks out for his kin."),
                          ("other", "I can't sleep in a bed any more.", "That's a lot for one person to live with. Most people find their way by and by."))):
    r = tries(f"Una {'Roe Fell Ash Holt Dale'.split()[i]}", line, dict(speech=draft), f'"Oh. How long has it been?" {PUTS}', kind=kind)
    check(f"{kind}: '{draft}' is not kept", len(r.voices) == 1 and "MUST SAY" not in last(r.voices[0]) and "How long has it been?" in shows(r), (len(r.voices), last(r.voices[0])[-300:], r.shown))
r = tries("Uno Roe", "What do you make of it?", dict(speech="That's a cruel business."), f'"That\'s a cruel business." {PUTS}', kind="asks_them")
check("...but an answer to a question of theirs stands, a judgment or not", len(r.voices) == 1 and "MUST SAY" in last(r.voices[0]) and "cruel business" in shows(r), (len(r.voices), r.shown))
r = tries("Ugo Roe", "Shall I sit?", dict(speech="Sit down."), f'"Sit down." {PUTS}', kind="other")
check("...as does whatever is said to a question of no kind", len(r.voices) == 1 and "MUST SAY" in last(r.voices[0]), last(r.voices[0]))

# ---- words of their own finding tell nothing, by what they may be and not by what they may not
TELLS = ["There's a room upstairs.", "The bridge is out.", "The healer's dead.", "I'll fetch the guard.", "Your brother was here.", "Did the reeve hang him?", "Is she still hiding in the cellar?", "She's dead, isn't she?",
         "Did you know he was dead?", "There's a man on the stair.", "Go to the smith.", "Take it.", "Keep the blanket.", "Take the lamp.", "Do you want a pike?", "He did it?", "You may stay.", "No.", "Stay here tonight.", "Come back when he is dead.", "Tell him you did it.", "Did you know your father came here?", "I'm Kit.", "We had one like that.",
         "Come and work for me.", "Have some work.", "Stay here and work.", "Have you any work?", "The meal is on me tonight.", "Have it for nothing.", "Here's the key to the shed.", "It's yours.", "Take my coat.", "I'll pay you to sit with him.", "You can stay in a room for the night.", "Give me the sword."]
PLAIN = ["Good evening, stranger.", "Welcome, come in.", "Oh, no.", "I'm sorry, was it sudden?", "What was she like?", "What, today?", "Your own sister?", "Have you got somebody with you?", "Does it hurt, or is it only numb?",
         "Did he say why?", "Did he say where he was going?", "Whose fault was it?", "Sit down.", "Have some water.", "Sit by the fire a while.", "Come and sit here, and tell me.", "Take your time.", "Where was he standing?", "Did he see you come in?", "Was it the baker who told you?", "Goodbye, mind the step."]
asks_ = lambda s, kind="loss", know=(): voiced.telling(s, kind, voiced.Voice(label="x", head="x", said="The baker told me my brother is dead.", things=["pike", "a room for the night"]), list(know))
wrong = [s for s in TELLS if not asks_(s)]
check(f"{len(TELLS)} sentences that tell, offer or decide are each seen", wrong == [], wrong)
wrong = [s for s in PLAIN if asks_(s)]
check(f"{len(PLAIN)} that only greet, ask, or offer a seat or water tell nothing", wrong == [], wrong)
HELP = ["healer: old Pell, by the well"]
wrong = [s for s in ("Go to the healer by the well, he'll see to you.", "Ask Pell.", "You could try the healer. He'll know what to do.") if asks_(s, "trouble", HELP) or not asks_(s, "trouble")]
wrong += [s for s in ("The healer's dead.", "Pell is my brother.", "Go to the priest.", "He'll see to you.", "Pell hanged a man.") if not asks_(s, "trouble", HELP)]
check("for a trouble they may send them to somebody they were given, and say no more of them", wrong == [], wrong)
r = tries("Mel Roe", "My brother is dead.", dict(speech="I'm sorry."), f'"I\'m sorry. The bridge is out." {PUTS}', f'"What was he like?" {PUTS}', kind="loss")
check("a telling sentence is asked for again, and named", len(r.voices) == 2 and "The bridge is out." in last(r.voices[1]) and "What was he like?" in shows(r), (len(r.voices), last(r.voices[-1]), r.shown))
r = tries("Mal Roe", "My brother is dead.", dict(speech="I'm sorry."), f'"I\'m sorry. The bridge is out." {PUTS}', f'"What was he like? I\'ll fetch the guard." {PUTS}', kind="loss")
check("...and cut from the second try, the rest shown", len(r.voices) == 2 and "What was he like?" in shows(r) and "guard" not in shows(r), (len(r.voices), r.shown))
r = tries("Mol Roe", "My brother is dead.", dict(speech="I'm sorry."), f'"The bridge is out." {PUTS}', f'"The bridge is out."  {PUTS}', kind="loss")
check("...with nothing left, the draft", fell(r, "I'm sorry."), (len(r.voices), r.shown))
r = tries("Mil Roe", "My brother is dead.", dict(speech="Did the reeve hang him?"), f'"Did the reeve hang him?" {PUTS}', kind="loss")
check("a draft's question that tells something is kept", len(r.voices) == 1 and "MUST SAY" in last(r.voices[0]), last(r.voices[0]))

# ---- kept words are the draft's own, letter for letter
r = tries("Odo Roe", "What does it cost?", dict(speech="It is what it is to keep a boat, friend; I am sorry. That’s 3 copper."), f'"it\'s what it is to keep a boat, friend, I\'m sorry!" {PUTS} "That\'s 3 copper"', kind="asks_place")
check("their contractions, commas and marks are the draft's", len(r.voices) == 1 and voiced.words(shows(r)) == "It is what it is to keep a boat, friend; I am sorry. That’s 3 copper.", (len(r.voices), r.shown))
r = tries("Oda Roe", "What does it cost?", dict(speech="It costs 3 copper."), f'"It costs" {PUTS} "3 copper."', f'"It costs 3 copper." {PUTS}', kind="asks_place")
check("...and they are not parted in the middle of a clause", len(r.voices) == 2 and '"It costs 3 copper."' in shows(r), (len(r.voices), r.shown))
for act in ('{n} nods, "aye', "{n} hums 'the old road' to himself.", "{n} says ‘no’ under his breath.", "{n} nods.”"):
    r = tries("Obi Roe", "Is it far?", dict(speech="Most days."), f'{act} "Most days."' if '"' not in act else f'"Most days." {act}', f'"Most days." {PUTS}')
    check(f"a quote mark left in what they do is a miss: {act}", len(r.voices) == 2 and "coils" in shows(r), (len(r.voices), r.shown))
check("no contraction where the sense hangs on the word", voiced.loosen('"I know what it is to keep one, and how he is with them. It is late."') == '"I know what it is to keep one, and how he is with them. It\'s late."',
      voiced.loosen('"I know what it is to keep one, and how he is with them. It is late."'))

# ---- a gift they hold already is not handed over again
n = fisher("Alf Roe")
seat(n, scene=w2)
hold = lambda: w2.voice_gift(w2.present[0])(contracts.GiftProposal(**GIFT), "help")
first_ = hold()
from core.models import KeyItem                                                                     # noqa: E402
w2.player.character.key_items.append(KeyItem(id="tok", name="A Brass Token", description="x", kind="key", source="x", day=1, for_whom=""))
check("a gift is one while it is not held, and none once it is", first_ is not None and hold() is None, (first_, hold()))
w2.player.character.key_items.pop()

# ---- food to have there, and what is left between
OK3 = ["{n} pushes a plate of warm meat toward you.", "{n} sets a hot meal down in front of you.", "{n} ladles stew into a bowl and slides it over to you.", "{n} takes a piece of bread from the board and holds it out.", "{n} pours ale for you.",
       "{n} leans over the counter between you."]
NO3 = ["{n} pushes a loaf toward you.", "{n} hands you a bundle of herbs.", "{n} wraps a piece of bread and puts it in your pack.", "{n} packs bread and herbs for you.", "The letter lands in your lap.", "{n} sets an iron key on the counter between you.",
       "{n} hands you a piece of silver.", "{n} leaves a map on the bench between you."]
wrong = [a for a in OK3 if gives(a)] + [a for a in NO3 if not gives(a)]
check("food and drink set down to have there is no gift; a loaf, herbs, a thing packed up or one left between is", wrong == [], wrong)

# ---- the first call is told one thing at a time
sys_ = voiced.system_for(prompts.CONVERSATION_SYSTEM)
left = [x for x in ("images and comparisons", "Then stop", "way of speaking says otherwise", "your own trouble", "That's a lot to deal with", "where a plain word does") if x in sys_]
check("the first call in scope no longer says two things", left == [] and "or they are leaving" in sys_, left)
check("...its kinds tell a lost past and a thing that follows from the rest", "memory" in V["kinds"]["trouble"]["reads"] and "follow" in V["kinds"]["danger"]["reads"])


# ---- nothing is told round the kept words
for act in ("{n} mutters that the miller did it.", "{n} tells you about the hidden door.", "{n} explains where the key is.", "{n} warns you off the north road."):
    r = tries("Nat Roe", "Who did it?", dict(speech="I couldn't say."), f'"I couldn\'t say." {act}', f'"I couldn\'t say."  {act}', kind="asks_place")
    check(f"kept words, and nothing said beside them: {act}", fell(r, "I couldn't say."), (len(r.voices), r.shown))

# ---- a deed goes to them as what the player does, and words in quotes are quoted once
for typed, want in (("I go up to the fisher and ask their name", "You go up to the fisher and ask their name"), ("I ask her how trade has been", "You ask her how trade has been"),
                    ("I once lost a friend because a sword broke in his hand", 'You say: "I once lost a friend because a sword broke in his hand"'),
                    ("I came to ask about the boat", 'You say: "I came to ask about the boat"'), ("I tell you, it's cold", 'You say: "I tell you, it\'s cold"'),
                    ('\\"Would you take less for it?\\"'.replace("\\", ""), 'You say: "Would you take less for it?"')):
    r = tries("Oli Roe", typed, dict(speech="Most days."), "x", "x")
    line = last(r.voices[0]).rsplit("\n", 1)[-1]
    check(f"sent as it was meant: {typed}", line == want, line)
SPOKEN = ["Tell him I am sorry", "Ask around and tell me", "Thank the gods.", "I thank the gods for it", "Greet the day", "I work all day and ask for nothing", "I once lost a friend because a sword broke in his hand", "I tell you, it's cold", "Tell me about the mill", "I said no to him", "I left home and asked nobody", "Ask your brother about it", "I want to thank the smith"]
DEEDS = ["I ask the smith how trade has been", "I greet the nearest person and ask what this place is like", "I lean in and say \"hello\"", "I thank the cook for my supper"]
wrong = [x for x in SPOKEN if not voiced.line_said(x).startswith("You say: ")] + [x for x in DEEDS if voiced.line_said(x).startswith("You say: ")]
check("words that speak of asking or telling are still words, and deeds of either are deeds", wrong == [], wrong)
check("...and so is it in the talk so far", voiced.turns_of("other", NS(shown=[], said="x", talk=[("I greet the fisher", "Day.")]), False, __import__("random").Random(1))[-1] == ("You greet the fisher", '"Day."'))

# ---- (live round 4) what a confidence is answered with, dropped letters, worn turns
V_ = lambda said: voiced.Voice(label="x", head="x", said=said, things=["a room for the night"])
R_ = lambda speech, kind, **k: NS(**{"speech": speech, "heard_as": kind, "intent": "share", "offers_quest": None, "reveals": [], "told_own_name": False, "offers_work": None, "gives": None, **k})
_n = verdicts._scores
verdicts._scores = lambda said, embed: None
for kind, said, speech, free in (("loss", "My mother died last month.", "Oh. Was she someone who spent much time out in these parts?", True),
                                 ("loss", "I lost a friend.", "Oh, that's a heavy thing for a piece of steel to do. Was he someone who looked after himself well?", False),
                                 ("danger", "Something followed me here.", "That ain't a pleasant thought for any man, or elf, to carry around these parts.", True),
                                 ("trouble", "I have no memory.", "That's a bit of an odd thing for a man with your gear to say. You staying in town for long, then?", False),
                                 ("loss", "My mother died last month.", "Did the reeve hang her?", False), ("trouble", "I have no memory.", "The healer's by the well.", False),
                                 ("danger", "Something followed me here.", "Is it still in the cellar?", False), ("trouble", "I have nowhere to go.", "Do you want a room?", False)):
    got = voiced.settled(R_(speech, kind), V_(said))
    check(f"{kind}: '{speech}' {'told nothing and may be found again' if free else 'stands'}", got[1] == free, got)
check("what is left behind a cut opens with a capital", voiced.settled(R_("That's a fine thing for you... do you have a name for the little one?", "good_news"), V_("I'm to be a father."))[0].startswith("Do you have"))
near = []
verdicts._scores = lambda said, embed: near.append(said) or [(1.0, 0.0)] * len(said)
check("an answer to a question is cut by its shape alone: a near meaning costs none", voiced.settled(R_("I can't do that, I've bills to pay like anyone else. It's a fair price.", "asks_them"), V_("Would you take less?"))[0].startswith("I can't") and not near, near)
verdicts._scores = _n
r = tries("Una Roe", "What news?", dict(speech="Nothin' much, folks talk 'bout the well. I ain't hidin' nary a thing from ya."), f'"Nothing much, folks talk about the well." {PUTS} "I ain\'t hiding a thing from you."', kind="asks_place")
check("dropped letters are put back in what they say", r.spoken == "Nothing much, folks talk about the well. I ain't hiding a thing from you." and "hiding a thing" in shows(r), (r.spoken, r.shown))
NEARLY = ["No, there's nary a guard at night.", "I don't know, nary a guard came.", "I've not been there, but there's nary a bed left.", "The will o' the wisp took him.", "Ask at the Jack o' Lantern."]
check("a negative before it, in another part of the sentence, does not turn 'nary' round; a name with o' keeps it",
      [voiced.unslurred(x) for x in NEARLY] == [x.replace("nary a", "not a") for x in NEARLY], [voiced.unslurred(x) for x in NEARLY])
PUT_TO = ["Will you stay with us tonight?", "Do you want to rest here tonight?", "Can you start tomorrow?", "When can you start?", "Have you tried the old woman outside town?", "Did you ask at the big house down the road?",
          "Can you wash dishes for a meal?", "What about the old house?", "Is there a ferry there?", "Why not go to the old house?",
          "Do you need a place to stay?", "You want some supper and a place here?", "When can you move in?", "Do you want something to do here?", "How would a day helping here suit you?", "Why go out at night with killers about?", "Who else has died there?", "Why do people die on that road?", "How many more people died there?", "When do you want to start?", "Did you come by a bridge that's out?"]
ASKED = ["Did it happen all at once?", "Was it sudden?", "You want some water?", "Where did you see it last?", "What was your friend like?", "Is there somebody with you?", "Have you eaten?", "Are you hurt?", "Is it still following you?"]
put = lambda s: bool(voiced.telling(s, "trouble", voiced.Voice(label="x", head="x", said="I have no bed and I lost my work.", things=["a room for the night"]), []))
check("a question that puts something to them they could accept or go to is no bare question; what was, who and how are they is",
      all(map(put, PUT_TO)) and not any(map(put, ASKED)), ([s for s in PUT_TO if not put(s)], [s for s in ASKED if put(s)]))
shows_ = lambda act, said: bool(voiced.misses_shown(f'{act} "{said}"'))
check("a way or figure shown by hand is held to the words, in whatever form they hold it; handling is none",
      shows_("He points right.", "Go left at the well.") and shows_("She holds up three fingers.", "Two coppers.") and shows_("He nods to the north.", "Take the south road.") and shows_("He points right.", "That's all right.") and not shows_("He points right.", "Turn right at the well.")
      and not shows_("He holds the page flat with two fingers.", "It's torn.") and not shows_("She holds up four fingers.", "It's 4 silver.") and not shows_("He points north.", "The northern road."))
check("telling the words' matter in what is done is caught behind a nod as well", re.search(V["retells"], "She says with a nod that the bridge is out.", re.I) and not re.search(V["retells"], "she says as she points at the door.", re.I))
check("the stranger is you, but not when somebody else is meant", voiced.mended("He looks at the stranger.") == "He looks at you." and "the stranger who" in voiced.mended("He looks at the stranger who came in behind you."))
check("a piece of a sentence is not set before the words", voiced.own_words('"I was born here," and he nods. "So I stay."', "I was born here, So I stay.") == "")

MENDS = [("There's nary a guard on the gate at night.", "There's not a guard on the gate at night."), ("Nary a one has gone in.", "Not a one has gone in."),
         ("It is called 'The Griffin' here.",) * 2, ("The password is 'robin'.",) * 2, ("Ask at ‘The Old Cabin’, they're bakin' now.", "Ask at ‘The Old Cabin’, they're baking now."),
         ("Will there be guards at the gate?",) * 2, ("Three o' clock.",) * 2, ("A bit o' bread for ya.", "A bit of bread for you."), ("'Bout time, I was givin' up on 'em.", "About time, I was giving up on 'em.")]
MENDS += [("Nuffink behind my back.", "Nothing behind my back."), ("I ain't got nuffin' to give, nor anyfink to say.", "I ain't got nothing to give, nor anything to say."),
          ("Come wiv me, there's something within.", "Come with me, there's something within.")]
wrong = [(a, voiced.unslurred(a)) for a, b in MENDS if voiced.unslurred(a) != b]
check("...and no name, quoted text or negative is changed by it", wrong == [], wrong)
_n = verdicts._scores
verdicts._scores = lambda said, embed: None
STANDS = [("trouble", "I have to go to Redstone.", "That's a hard way to go in winter, wolves took two men there."), ("trouble", "I have to go to Redstone.", "That's a strange thing to do, the bridge is out."),
          ("trouble", "I have to go to Redstone.", "That's a hard thing to do since the bridge fell."), ("trouble", "I lost my work and I have no bed for tonight.", "Do you want a bed here tonight?"),
          ("trouble", "I lost my work and I have no bed for tonight.", "Do you want work here?"), ("trouble", "I'm alone here.", "Do you want to sleep here tonight?"),
          ("trouble", "I have no memory.", "Have you tried the old mill?"), ("danger", "Something is out there.", "Did you know two men died out there last week?"),
          ("danger", "Something is out there.", "Did you know wolves killed people there?"), ("other", "Is it a good road?", "That's a hard thing to say.")]
wrong = [x for x in STANDS if voiced.settled(R_(x[2], x[0]), V_(x[1]))[1]]
check(f"{len(STANDS)} warnings, offers, leads and answers are kept as they were decided", wrong == [], wrong)
verdicts._scores = _n
r = tries("Ursa Roe", "Where is the smith?", dict(speech="The smith is by the gate."), '"The smith is by the gate." {n} points north, up the street.', '"The smith is by the gate." {n} points up the street.', kind="asks_place")
check("a way shown that the words do not hold is a miss", len(r.voices) == 2 and "north" not in shows(r), (len(r.voices), r.shown))
r = tries("Ulla Roe", "Fine day.", dict(speech="It is."), '"It is." {n} leans her weight against the post and pushes the hair from her brow.')
check("a worn turn is put plainly in place of a second asking", len(r.voices) == 1 and shows(r) == '"It is." Ulla leans against the post and pushes the hair from her forehead.', (len(r.voices), r.shown))
check("each request deals what kind of thing they do", all("WHAT THEY DO: " in last(x) for x in r.voices) and voiced.V["moved_by"]["loss"] == ["taken"])

r = tries("Uta Roe", "Fine day.", dict(speech="I was born here, so my tongue's stayed local."), '"I was born here," {n} watches the stranger with an easy expression, and points at the door. "So my tongue\'s stayed local."', '"I was born here," she points at the stranger. "So my tongue\'s stayed local."', kind="asks_them", gender="female")
check("words broken inside a sentence by what is done are put after it, the listener called you", "you" in shows(r) and "stranger" not in shows(r) and shows(r).endswith('"I was born here, so my tongue\'s stayed local."'), (len(r.voices), r.shown))

# ---- kept words, and what binds them
# kept words
LIE = "Nobody was down in the cellar, the hatch stayed bolted."
turned = f'"Somebody was down in the cellar, the hatch was open." {PUTS}'
kept = f'"Nobody was down in the cellar." {PUTS} "The hatch stayed bolted."'
r = tries("Abel Roe", "Who was in the cellar?", dict(speech=LIE, intent="lie"), turned, kept, kind="asks_place", personality="Abel hides what he owes.")
check("kept: a lie turned round is refused, its own words, parted inside a sentence, are shown whole after what is done", len(r.voices) == 2 and shows(r) == f'{PUTS} "{LIE}"'.replace("{n}", "Abel"), (len(r.voices), r.shown))
ask = last(r.voices[0])
check("...nor is their nature told beside a lie", f"KNOW: {V['nothing']}\n" in ask and LIE in ask and "hides what" not in ask and V["kept_for"] in ask, ask)
r = tries("Bram Roe", "Who was in the cellar?", dict(speech=LIE, intent="lie"), turned, turned + " ", kind="asks_place")
check("...turned round twice, the decided words are shown", fell(r, LIE), (len(r.voices), r.shown))
for intent, short, longer in (("refuse", "No.", "No, not today."), ("withhold", "Not me.", "Not me, not today."), ("bargain", "Six, then.", "Five, then."), ("threaten", "Get out.", "Get out of my way, or stay."),
                              ("leave", "Bye, now.", "Bye, now. Mind the boat.")):
    r = tries(f"Cass {intent.title()}", "What about it?", dict(speech=short, intent=intent), f'"{longer}" {PUTS}', f'"{short}" {PUTS}')
    check(f"kept: a {intent} of a word or two is no more and no less than that", len(r.voices) == 2 and f'"{short}"' in "".join(x[2] for x in r.shown), (len(r.voices), r.shown))
r = tries("Dov Roe", "Is it late?", dict(speech="It is late, and I will not open up.", intent="refuse"), f'"it\'s late," {PUTS} "And I won\'t open up!"')
check("...case, marks and the table's contractions apart", len(r.voices) == 1 and voiced.words(shows(r)) == "It is late, and I will not open up.", (len(r.voices), r.shown))
_g = verdicts.found
verdicts.found = lambda text, embed=None, confided=None: ["We all owe somebody."] if "owe" in text else []
r = tries("Esk Roe", "Will you pay?", dict(speech="We all owe somebody. No.", intent="refuse"), f'"We all owe somebody. No." {PUTS}')
verdicts.found = _g
check("...and no judging sentence is cut from them", len(r.voices) == 1 and "We all owe somebody. No." in shows(r), (len(r.voices), r.shown))
from engine import court, matters, stakes                                                            # noqa: E402
n = fisher("Gil Roe")
seat(n, scene=w2)
n = w2.present[0]
bound = lambda note="", secret=None, said="Good day.": w2.voice_decided(n, said, note, secret)
_tl, stakes.talk_lines = stakes.talk_lines, lambda *a: ["YOU ASKED THE GUILD TO POST A JOB: Bring 2 dragonbone. Why: you need it done."]
check("a job they posted, a plain line or a secret still shut decides nothing", not bound() and not bound(secret={"open": False, "pressed": True}))
stakes.talk_lines = _tl
_mt, matters.talk_lines = matters.talk_lines, lambda *a: ["YOU CAME LOOKING FOR THE STRANGER"]
check("a clue they came to say does", bound())
matters.talk_lines = _mt
check("...and so does a check, or a secret that opens", bound("[THE GAME HAS DECIDED: ...]") and bound(secret={"open": True}))
r = say(n, "My mother died.", dict(speech="I'm sorry."), ["x", "x"], kind="loss", scene=w2, fresh=False)
check("a line that decides nothing, to a loss, is free", "MUST SAY" not in last(r.voices[0]), last(r.voices[0]))
from npc.models import NPC as _N                                                                     # noqa: E402
REPLY = contracts.NPCReply(speech="I'm sorry.", intent="share")
VOICE = voiced.Voice(label="x", head="x", said="x")
for what, change in (("a fact revealed", dict(reveals=["x"])), ("a name told", dict(told_own_name=True)), ("a request", dict(offers_quest=contracts.QuestOffer(**NET))), ("work", dict(offers_work=contracts.WorkOffer(task="x", pay=1, minutes=5))),
                     ("a gift", dict(gives=contracts.GiftProposal(**GIFT))), *((i, dict(intent=i)) for i in V["decides"])):
    check(f"decided by {what}", voiced.decided(REPLY.model_copy(update=change), VOICE) and not voiced.decided(REPLY, VOICE))
# ---- the second asking, for style
r = tries("Wes Roe", "Fine day.", dict(speech="It is."), '"It is." {n} nods.')
check("a short passage is not asked for again", len(r.voices) == 1 and shows(r) == '"It is." Wes nods.', (len(r.voices), r.shown))
r = tries("Wat Roe", "Fine day.", dict(speech="It is."), f'"It is." {PUTS} {{n}} sighs.', f'"It is." {PUTS}')
check("...one with a stock word is, and the word is named", len(r.voices) == 2 and "sighs" in last(r.voices[1]) and "sighs" not in shows(r), (last(r.voices[-1]), r.shown))
n = w2.present[0]
r = say(n, "Is it always?", dict(speech="Most days."), [f'"Most days." {PUTS}'.replace("{n}", "Wat"), '"Most days." Wat shakes the net out over the side.'], scene=w2, fresh=False)
check("...and one that does what the last did", len(r.voices) == 2 and "shakes the net" in shows(r) and "coils" in last(r.voices[1]), (last(r.voices[-1]), r.shown))
check("a passage no better the second time is still shown: the first", voiced.faults('"Aye." He sighs.', [], False) and not voiced.faults('"Aye, with a sigh." He nods.', [], False))
FOLDS = '"No." He folds his arms across his chest.'
check("a movement made two passages ago is made again: it costs a second asking", any("folds, arms" in x for x in voiced.faults('"Aye." He sets the cup down and folds his arms over his chest.', [FOLDS, '"Well." She turns to the shelf.'], False)))
check("...a new one beside the same thing does not", not voiced.faults('"Aye." He fills the cup to the brim.', ['"No." He sets the cup down.'], False))
check("...nor one made longer ago than is looked at", not voiced.faults(FOLDS, [FOLDS] + ['"Well." She turns to the shelf.'] * voiced.V["style"]["within"], False))
check("...nor what they are called by, nor a look", not voiced.faults('"Aye." The pale-faced healer looks at you and points north.', ['"No." The pale-faced healer looks at you and nods.'], False, "the pale-faced healer"))
SEEN = [w for w in ("at", "on", "facing", "watches", "studies", "faces")]
check("the stranger is you wherever a look falls on them, and what is theirs is yours",
      [voiced.mended(f'"Aye." He turns, {w} the stranger. "No." He nods {w} the stranger\'s boots.') for w in SEEN]
      == [f'"Aye." He turns, {w} you. "No." He nods {w} your boots.' for w in SEEN], [voiced.mended(f'He nods {w} the stranger\'s boots.') for w in SEEN])
check("...and a single word done twice is the same", bool(voiced.faults('"Aye." He nods.', ['"No." He nods.'], False)))
# a capital after a closed quotation
CAP = '"It is." She sets the basket down on the boards by the wall, and then she wipes the slab until it is clean.'
r = tries("Orla Roe", "Is it fresh?", dict(speech="It is."), CAP)
check("a sentence that opens after a closed quotation names nobody: shown at the first try", len(r.voices) == 1 and shows(r) == CAP.replace("She", "Orla Roe", 1), (len(r.voices), r.shown, DEBUG[-3:]))
CAP2 = '"Do," he says, "sit there." Nets hang along the wall, and he pulls one straight before he goes back to the rope.'
r = tries("Per Roe", "May I sit?", dict(speech="Do, sit there."), CAP2, gender="male")
check("...nor does a second quotation's", len(r.voices) == 1 and shows(r) == CAP2, (len(r.voices), r.shown, DEBUG[-3:]))
# their nature, their days
r = tries("Rab Roe", "How is trade?", dict(speech="Slow."), "x", "x", kind="asks_them", motive="to buy back the ferry", personality="Rab is slow to laugh. He watches the ferry like a debt.")
check("their nature is told but for what touches a motive", "slow to laugh" in last(r.voices[0]) and "like a debt" not in last(r.voices[0]), last(r.voices[0]))
check("the kinds that are the stranger's own say they are never a question", all("never a question to you" in V["kinds"][k]["reads"] for k in ("loss", "quarrel", "trouble", "good_news")))
check("a sentence's capital is kept by a contraction", voiced.loosen('"Cannot say. Will not go. Let us sit."') == '"Can\'t say. Won\'t go. Let\'s sit."', voiced.loosen('"Cannot say. Will not go. Let us sit."'))
# the kit
KIT = ("HOW YOU TALK", "WORDS YOU MAY USE", "YOUR PEOPLE:", "aloud, in your voice")
r = tries("Yan Roe", "Good day.", dict(speech="Good day."), "x", "x", kind="greeting", voice="a thick coast accent")
on_ = whole(r.replies[0])
check("the first request in scope tells nothing of how they talk, and asks for the plain substance", not [k for k in (*KIT, "thick coast") if k in on_] and V["speech"].split("\n")[0] in on_ and all(row["speech"] in on_ for row in V["kinds"].values()) and "Match the length" not in on_, [k for k in KIT if k in on_])
_ot = w2.on_talk
w2.on_talk = lambda intent, text, did=None, answer_only=False, **k: _ot(intent, text, did, True, **k)
r = tries("Zeb Roe", "Good day.", dict(speech="Good day."))
del w2.on_talk
check("...and out of scope it is told as ever", "HOW YOU TALK:" in whole(r.replies[0]) and "in your voice" in whole(r.replies[0]) and "YOUR PEOPLE:" in whole(r.replies[0]) and "Match the length" in whole(r.replies[0]))
V["enabled"] = False
r = tries("Zia Roe", "Good day.", dict(speech="Good day."))
V["enabled"] = True
check("...as it is with the switch off", "HOW YOU TALK:" in whole(r.replies[0]) and "in your voice" in whole(r.replies[0]))
BUILT.clear()
tries("Zoe Roe", "Good day.", dict(speech="Good day."), "x", "x")
check("...and no kit is asked of such a draft", BUILT[-1].context["kit"] == {} and BUILT[-1].context["uncontracted_ok"] == [], BUILT[-1].context["kit"])
# how each ended, once a reply
from engine import turnlog                                                                          # noqa: E402
ENDED = []
_tv, turnlog.voiced = turnlog.voiced, lambda **k: ENDED.append(k)
tries("Ada Roe", "Good day.", dict(speech="Good day."), f'"Good day. Mind the step." {PUTS}', kind="greeting")
tries("Asa Roe", "How is the road?", dict(speech="The north road is open."), f'"The north road is shut." {PUTS}', f'"The north road is open." {PUTS}')
tries("Ann Roe", "How is the road?", dict(speech="The north road is open."), f'"The north road is shut." {PUTS}', f'"The north road is shut."  {PUTS}')
turnlog.voiced = _tv
check("how each ended is kept once: first, second, draft, whose words, and why", [(k["ended"], k["words"]) for k in ENDED] == [("first", "free"), ("second", "kept"), ("draft", "kept")]
      and "The north road is open" in " ".join(ENDED[2]["why"]) and ENDED[0]["kind"] == "greeting" and ENDED[1]["intent"] == "small_talk", ENDED)
g2.close()

ws.enter(PLACE)

# ---- who keeps today's path
def kept(name, r):
    check(f"{name}: today's path, no second call", not r.voices and r.replies and "heard_as" not in r.replies[0].format["properties"], (len(r.voices), len(r.replies)))


talked = ws.on_talk
n = person("Ulla Kerr")
ws.on_talk = lambda intent, text, did=None, answer_only=False, **k: talked(intent, text, did, True, **k)
kept("a bystander's answer (answer_only)", say(n, "Did you see it?", dict(speech="I saw nothing.")))
del ws.on_talk
n = person("Vera Kerr")
SEEN = {}
_vf = type(ws).voice_for


def gone(self, *a, **k):
    SEEN["voice"] = _vf(self, *a, **k)
    return SEEN["voice"]


type(ws).voice_for = gone
_wa = __import__("npc.authored", fromlist=["x"])
_wr, _wa.written_as = _wa.written_as, lambda i: ({"id": i, "knows": []}, None) if i == n.id else _wr(i)
r = say(n, "Good day.", dict(speech="Good day."))
_wa.written_as = _wr
kept("a person written in data", r)
type(ws).voice_for = _vf
import inspect                                                                                        # noqa: E402
import scenes.world as W                                                                              # noqa: E402
conv, W.converse = W.converse, None
CALLED = []


def spy_converse(npc_, *a, **k):
    CALLED.append(k)
    return conv(npc_, *a, **k)


W.converse = spy_converse
_rules = W.inv.RULES.get("verify_purchase_authority")
W.inv.RULES["verify_purchase_authority"] = True
from scenes import typed_market                                                                       # noqa: E402
_sp = typed_market.SellerPublication
typed_market.SellerPublication = lambda *a: NS(review=lambda a, b: (a, b), decision=None)
try:
    n = person("Wanda Kerr")
    r = say(n, "Is that for sale?", dict(speech="It might be."))
finally:
    W.inv.RULES["verify_purchase_authority"] = _rules
    typed_market.SellerPublication = _sp
kept("a purchase under review (seller_publication)", r)
check("...and the scene handed the talk no voice", CALLED[-1].get("voice") is None and CALLED[-1].get("seller_publication") is not None, list(CALLED[-1]))
W.converse = conv
n = store.load_npc(person("Xenia Kerr").id)
seat(n)
scoped = dict(answer_only=False, private=None, page_review=None, seller_publication=None, decision=None)
talk_ = ws.talk_request(n, ws.acting, "Good day.", convo=[], stance="", said="Good day.")
check("each thing that keeps today's path does, by itself", ws.voice_for(n, ws.acting, talk_, "Good day.", **scoped) is not None and all(
    ws.voice_for(n, ws.acting, talk_, "Good day.", **{**scoped, k: object()}) is None for k in scoped))
check("...so does a line with no words said", ws.voice_for(n, ws.acting, talk_, "", **scoped) is None)
check("two speakers at once are never voiced: converse_many hands no voice", "voice" not in inspect.signature(life.converse_many).parameters)

# ---- two characters, each spoken to as themselves
c1, c2 = simlib.two_characters(ws)
ws.characters = lambda: [c1, c2]
n = person("Yrsa Kemp", known=True)
mine, other = regard.own(n, c1.id), regard.own(n, c2.id)
mine.knows_as, mine.trust, other.met, other.trust = "Aldous", 85, False, 10
store.save_npc(n)
seat(n)
n = ws.present[0]
b1 = ws.voice_for(n, c1.id, ws.talk_request(n, c1.id, "Good day.", convo=[], stance="", said="Good day."), "Good day.", **scoped)
simlib.stood_beside(ws, c2.id)
b2 = ws.voice_for(n, c2.id, ws.talk_request(n, c2.id, "Good day.", convo=[], stance="", said="Good day."), "Good day.", **scoped)
del ws.player_of, ws.characters
check("two characters: the first is known by the name they gave, and trusted, and knows hers", b1.label == "Yrsa Kemp" and "Aldous" in b1.who() and V["trust"]["high"]["line"] in b1.who(), b1.who())
check("...the second is a stranger, distrusted, who has not been told hers", b2.label == "the baker by the door" and "Aldous" not in b2.who() and "Yrsa" not in b2.who()
      and V["trust"]["low"]["line"] in b2.who(), b2.who())

# ---- #dialogue off: the words alone
pr = actor.actor_of(ws).prefs
was, pr.dialogue = pr.dialogue, False
n = person("Zelma Kemp")
p = split("Zelma", "The gutter went.")
r = say(n, "What happened here?", dict(speech="The gutter went.", gesture="points up"), [p])
pr.dialogue = was
check("with #dialogue off, the passage's words alone", r.shown[-1][:3] == ("npc_says", "Zelma Kemp", voiced.words(p)) and r.shown[-1][3] == "", r.shown[-1:])

# ---- the readers of a passage
check("words() and action() part a passage", voiced.words('"Aye." He nods. “No.”') == "Aye. No." and "Aye" not in voiced.action('"Aye." He nods.') and "He nods." in voiced.action('"Aye." He nods.'))
check("spoken words are loosened, and only they", voiced.loosen('"It is late and I am tired." It is late.') == '"It\'s late and I\'m tired." It is late.', voiced.loosen('"It is late and I am tired." It is late.'))
check("a passage of quoted words alone is a passage here, and still none for the narrator", plain.shape_problem('"Oh. What was she like?"', "npc_voice") == ""
      and plain.shape_problem('"You walk in."', "narrate") != "" and plain.shape_problem('"You walk in."') != "")

# ---- earlier turns at the gateway: counted, logged, in the key, and before the complaint of a retry
from llm import audit                                                                                # noqa: E402
from llm.contracts import NPCVoice                                                                    # noqa: E402
ROWS, FILED = [], []
_log, _rec = gateway._log, audit.record
gateway._log = lambda *a, **k: ROWS.append((a, k))
audit.record = lambda *a, **k: FILED.append((a, k))
PRICED = []
budget.allow = lambda task, chars: PRICED.append(chars)
PASSAGES[:] = ["She nods.", '"Aye, go on in." She nods.']
a0 = len(ASKED)
got = gateway.generate("npc_voice", "SYS", "ASK", NPCVoice, retries=1, turns=[("Q1", '"A1."'), ("Q2", '"A2."')])
gateway._log, audit.record, budget.allow = _log, _rec, allow
sent = [[(m["role"], m["content"]) for m in x.messages] for x in ASKED[a0:]]
head = [("system", "SYS"), ("user", "Q1"), ("assistant", '"A1."'), ("user", "Q2"), ("assistant", '"A2."'), ("user", "ASK")]
check("the turns stand between the system message and the request, and a retry keeps them before its complaint",
      len(sent) == 2 and sent[0] == head and sent[1][:6] == head and sent[1][6] == ("assistant", "She nods.") and "double quotes" in sent[1][7][1], sent)
size = sum(len(t) for _, t in head)
check("...they are counted: in the call's price and its logged shape", PRICED and size <= PRICED[0] <= size + 8 and ROWS[0][1]["shape"]["chars"] == size
      and ["turns", "", 14] in ROWS[0][1]["shape"]["sizes"], (PRICED, size, ROWS[0][1]))
kept = gateway._compact(ASKED[-1].messages, 4)
full = config.LOG_FULL_PROMPTS or config.KEEP_FULL_LOGS
check("...the log keeps their answers, and both logs know how many there were", [m["content"] for m in kept[:6]] == [t for _, t in head]
      and (full or "previous answer" in kept[6]["content"]) and all(k.get("turns") == 4 for _, k in ROWS + FILED), kept)
from engine import asked                                                                             # noqa: E402
KEYS = []
_key, _wanted, _call = asked.key, asked.wanted, asked.call
asked.wanted, asked.key, asked.call = lambda t: True, lambda *a: KEYS.append(_key(*a)) or KEYS[-1], lambda *a, **k: None
for t in ((), [("Q1", "A1")], [("Q1", "A2")]):
    gateway.generate("npc_voice", "SYS", "ASK", NPCVoice, turns=t)
asked.key, asked.wanted, asked.call = _key, _wanted, _call
check("...and part of what an operation knows the call by; with none, the key is as it was", len(set(KEYS)) == 3 and KEYS[0] == _key("npc_voice", "SYS", "ASK", "NPCVoice"), KEYS)

# ---- the table
D = lambda fn: (lambda t: (fn(t), voiced.problems(t))[1])(copy.deepcopy({**V, "enabled": False}))
_was, V["samples"][0]["passage"] = V["samples"][0]["passage"], '"Morning. The bridge is out." She nods.'
check("refused: a sample whose words tell something", any("samples 1" in x for x in voiced.problems()))
V["samples"][0]["passage"] = _was
check("the table as it stands passes", D(lambda t: None) == [], D(lambda t: None))
for what, fn in (("a switch that is no yes or no", lambda t: t.update(enabled="yes")), ("what more a kind may say, as no list", lambda t: t["kinds"]["loss"].update(says="oh")),
                 ("a shape no table holds", lambda t: t["kinds"]["loss"].update(shapes=["sideways"])), ("a sample of no kind", lambda t: t["samples"][0].update(kind="riddle")),
                 ("a sample with no words said", lambda t: t["samples"][0].update(passage="She nods.")), ("a trade the towns do not know", lambda t: t["needs"].update(body=["leech"])),
                 ("a pattern that does not compile", lambda t: t["style"].update(stock="(")), ("a pattern of plain words that does not", lambda t: t["plain"].update(sent="(")),
                 ("a dash in a sample", lambda t: t["samples"][0].update(passage='"Well" ' + chr(0x2014) + ' "so."')),
                 ("a sample that gives a thing away", lambda t: t["samples"][0].update(passage='"Morning." She hands you the key.')),
                 ("a free kind with nothing it is for", lambda t: t["kinds"]["loss"].pop("for")), ("an intent there is not", lambda t: t.update(decides=["withhold", "lie", "sulk"])),
                 ("a kind with no plain sample", lambda t: t.update(samples=[s for s in t["samples"] if s["kind"] != "danger"]))):
    check(f"refused: {what}", bool(D(fn)))
# ---- (f1034) the one who speaks is named in what they do
for what, label, gender, text, want in (
        ("he, by name", "Per Roe", "male", 'He sits. He nods. "Aye, he did."', 'Per Roe sits. He nods. "Aye, he did."'),
        ("after the words, by her trade", "the soot-stained smith", "female", '"Steady." She lifts the bar.', '"Steady." The soot-stained smith lifts the bar.'),
        ("a described person by the noun, not by the door they stand at", "the baker by the door", "female", 'She shuts the door. "Aye."', 'The baker by the door shuts the door. "Aye."'),
        ("one half of the name is enough", "Per Roe", "male", '"I am." He sits. Per nods.', '"I am." He sits. Per nods.'),
        ("nobody, when the words before speak of another", "Per Roe", "male", '"The boy took it." He points.', '"The boy took it." He points.'),
        ("nobody, when they speak of an aunt", "Isa Roe", "female", '"My aunt sees to that." She is ill.', '"My aunt sees to that." She is ill.'),
        ("nobody, when they speak of somebody by their trade", "Isa Roe", "male", '"The bakers took it." He frowns.', '"The bakers took it." He frowns.'),
        ("nobody, when they name one", "Per Roe", "male", '"Ask old Tam." He points.', '"Ask old Tam." He points.'),
        ("nobody, when another comes first", "Per Roe", "male", '"Oh." A boy comes in. He drops it.', '"Oh." A boy comes in. He drops it.'),
        ("nobody, when an animal does", "Per Roe", "male", '"Oh." The mare shifts. He holds still.', '"Oh." The mare shifts. He holds still.'),
        ("nobody, by a word of the other gender", "Per Roe", "male", '"Oh." She drops it.', '"Oh." She drops it.'),
        ("nobody whose gender is not known", "Per Roe", "", '"Oh." He drops it.', '"Oh." He drops it.'),
        ("no name where a contraction stands", "Orla Roe", "female", '"Oh." She\'s up. She sits.', '"Oh." She\'s up. She sits.')):
    check(f"named: {what}", voiced.named(text, label, gender) == want, voiced.named(text, label, gender))
check("off again, today's system prompt", (V.update(enabled=False), say(person("Zita Kemp"), "Good night.", dict(speech="Good night to you.")).replies[0].messages[0]["content"])[1] == OFF_SYSTEM)

life.reply_request = _rr
budget.allow = _allow
g.close()
print(f"{len(bad)} failed: " + "; ".join(bad) if bad else "all passed", file=sys.__stdout__)
sys.exit(1 if bad else 0)
