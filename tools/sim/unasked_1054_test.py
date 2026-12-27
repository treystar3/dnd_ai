"""(f1054) What someone says unasked is written as a passage, from what they are to tell (docs/design/87_maren_a_mentor.md;
npc/unasked.py, data/rules/voiced.yaml unasked, scenes/world.py remark_due and remark, npc/authored.py own_of). The class is anyone
in the game who speaks of their own accord: held on a baker of the test's own and on a ferryman written in the test's own data, through
the real turn, and never on Maren:
- a table's row is picked by its `when`, each kind of it, in order, once; its slots are filled, a capital where one opens a sentence;
- the call: outside any transaction, plain, WHO, AROUND, KNOW, FOR with every tell and the question, SHAPE, then what has happened, and
  nothing else; the samples are the four of nobody's for the baker, the ferryman's own and nobody else's for him, those of this mood last;
- what is left out is asked for once more by name, and the second answer stands: a written line is never put into an answer;
- a moment of words alone keeps nothing of what is done (one beside a fight, with no shape of its own: standing_by_863_test.py 7);
- what is done that hands something over, twice, is not shown, and the words are; a movement of the last one, a stock word: asked again;
- no answer, or a call the budget drops: the written lines, kept as words said, or, with none written, nothing said and nothing kept; a
  second asking unanswered: the first stands;
  no profile yet, and none to be had: said all the same;
- a name is hidden until it is said, then known; the words said are kept as a remark's always were (who spoke last, the conversation
  begun, met, their said and heard, a memory) and the row as told, once shown; a second character's regard and memories are untouched;
- a moment noted by an operation that does not stand is taken back, and one noted before it is kept as it was;
- how each ended is in the turn's row; the start-up check refuses each kind of bad row.
Run: python tools/sim/unasked_1054_test.py"""
import copy
import inspect
import re
import sys
from types import SimpleNamespace as NS
sys.path.insert(0, ".")
sys.path.insert(0, "tools")
import simlib
stub = simlib.Stub("warrior", 1054)
simlib.install(stub)
simlib.quiet_console()
from engine import budget, data_check, operation, regard, routines, turnlog                          # noqa: E402
from engine.names import cap_first                                                                   # noqa: E402
from npc import authored, voiced                                                                     # noqa: E402
from npc.models import NPC                                                                           # noqa: E402
from scenes.world import WorldScene                                                                  # noqa: E402
from ui import console                                                                               # noqa: E402

bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


try:
    from npc import unasked
except ImportError:
    unasked = None
takes = list(inspect.signature(WorldScene.remark_due).parameters)
if unasked is None or "moment" not in takes or not hasattr(authored, "own_of") or "unasked" not in voiced.V:
    check("what someone says unasked is written from a moment (npc/unasked.py, voiced.yaml unasked), noted as one (WorldScene.remark_due), "
          "in a written person's own voice (npc/authored.py own_of)", False,
          (unasked is not None, "unasked" in voiced.V, takes, hasattr(authored, "own_of")))
    sys.exit(1)

U = voiced.V["unasked"]

# ---------------------------------------------------------------- 1. a table's row: picked, filled, built
EACH = [("a word is equal", {"event": "spill"}, {"event": "spill"}, {"event": "fall"}),
        ("a list holds it", {"place": ["shop", "yard"]}, {"place": "yard"}, {"place": "inn"}),
        ("no is none or no", {"hurt": False}, {"hurt": 0}, {"hurt": 2}),
        ("0 is none or no", {"hurt": 0}, {"hurt": False}, {"hurt": True}),
        ("yes is any at all", {"hurt": True}, {"hurt": 3}, {"hurt": 0}),
        ("a number is at least that many", {"times": 2}, {"times": 5}, {"times": 1})]
holds = lambda when, now, said=(): unasked.pick([{"id": "r", "when": when}], now, said) is not None
for what, when, yes, no in EACH:
    check(f"1. when: {what}", holds(when, yes) and not holds(when, no), (when, holds(when, yes), holds(when, no)))
    check("...and a word the moment does not hold is not true", not holds(when, {"other": 1}), when)
check("...told asks what was said already, yes or no", holds({"told": {"a": True}}, {}, ["a"]) and not holds({"told": {"a": True}}, {})
      and holds({"told": {"a": False}}, {}) and not holds({"told": {"a": False}}, {}, ["a"]))
check("...answered, what they were answered, or so many days ago", holds({"answered": "why"}, {"answered": {"why": 0}}) and not holds({"answered": "why"}, {"answered": {}})
      and not holds({"answered": "why"}, {}) and holds({"answered": {"why": 3}}, {"answered": {"why": 3}}) and not holds({"answered": {"why": 3}}, {"answered": {"why": 2}}))
ROWS = [{"id": "a", "when": {"event": "spill", "wet": True}}, {"id": "b", "when": {"event": "spill"}}, {"id": "c"}]
first = lambda now, said=(): (unasked.pick(ROWS, now, said) or {}).get("id")
check("...all of a row's words are to hold, the first such row not said yet is it, and none is none",
      [first({"event": "spill", "wet": True}), first({"event": "spill", "wet": False}), first({"event": "spill"}, ["b"]), first({}, ["c"])] == ["a", "b", "c", None])
KNOWS = [{"id": "k", "know": ["It is raining.", {"when": {"wet": True}, "text": "The sack is wet."}]}]
check("...what a row knows only while something is so is left out while it is not", [unasked.pick(KNOWS, now, ())["know"] for now in ({"wet": True}, {"wet": False}, {})]
      == [["It is raining.", "The sack is wet."], ["It is raining."], ["It is raining."]] and isinstance(KNOWS[0]["know"][1], dict))
check("a slot is filled with a capital where it opens a sentence, and nowhere else",
      unasked.fill("{who} is here. {who} looks at {who}:\n  {who}.", {"who": "the baker"}) == "The baker is here. The baker looks at the baker: the baker.")
try:
    unasked.fill("{nobody} is here.", {"who": "the baker"})
    raised = False
except KeyError:
    raised = True
check("...and one nothing fills raises", raised)

SPILL = {"id": "spill", "happened": "{who} has seen you knock a sack of flour off the counter, and it has split.", "around": "a split sack, the counter",
         "know": ["Her brother dropped one just like it."],
         "tells": [{"tell": "the broom is behind the door", "says": "broom brush", "line": "Broom's behind the door."},
                   {"tell": "it was the last of the week's flour", "says": "last", "line": "That was the last of the week's."}],
         "asks": {"id": "hurry", "what": "where you are going in such a hurry", "keeps": "where they were going", "line": "Where are you off to, so fast?"}}


def moment(row=SPILL, who="the baker by the door", **change):
    return unasked.moment({**row, **change}, {"who": who})


m = moment()
check("a row makes a moment, its texts filled and its words apart", m.id == "spill" and m.happened.startswith("The baker by the door has seen you")
      and m.know == ("Her brother dropped one just like it.",) and [t.says for t in m.tells] == [("broom", "brush"), ("last",)]
      and m.asks.id == "hurry" and m.asks.keeps == "where they were going" and m.shape == (), m)
check("...a shape may be one or a list of them", moment(shape="words").shape == ("words",) and moment(shape=["act_words", "words_act"]).shape == ("act_words", "words_act"))
check("...what is written of it is one speech, the question last",
      unasked.lines_of(m) == "Broom's behind the door. That was the last of the week's. Where are you off to, so fast?", unasked.lines_of(m))
left = lambda text, it=m: [getattr(x, "tell", None) or x.id for x in unasked.left_out(it, text)]
check("...what is left out: a tell none of whose words is said aloud, whole and in any case, and the question when nothing is asked",
      left('She fetches the broom. "Mind the brushwood. That\'s LAST week\'s."') == ["the broom is behind the door", "hurry"]
      and left('"Brush, there! At last. Going far?"') == [], left('She fetches the broom. "Mind the brushwood. That\'s LAST week\'s."'))
check("...and a tell with no words to know it by is not checked", left('"Oh."', moment(tells=[{"tell": "she is not cross", "line": "I'm not cross."}], asks=None)) == [])

# ---------------------------------------------------------------- the people and the turn
OWN = {"id": "own_1054", "name": "Joss Tern", "people": "human", "role": "ferryman", "gender": "male", "tier": "significant",
       "epithet": "the man with the wet rope", "description": "A long man in a tarred coat.", "personality": "He counts everything twice.",
       "voice": "Plain and slow.", "traits": ["stubborn", "calm"], "concern": "his boat has sprung a plank",
       "own": {"who": "{who}, a man, thirty years a ferryman. Long, slow, and never once in the water himself.", "carries": ["a wet rope"],
               "shapes": ["words_act"],
               "exchanges": [
                   {"said": "Is it far across?", "around": "a landing, a rope", "shape": "words_act",
                    "passage": '"Far enough to get wet." Joss loops the rope once round the post.'},
                   {"happened": "You have dropped your hat in the river.", "around": "a hat, a boathook", "know": "He has nine hats at home.",
                    "tells": ["hats come ashore at the bend"], "shape": "act_words",
                    "passage": 'Joss watches the hat go. "It\'ll come ashore at the bend. They all do."'},
                   {"happened": "The boat has struck a stone.", "around": "a boat, a stone", "tells": ["you are to sit down"], "mood": "danger",
                    "shape": "words", "passage": '"Sit. Sit down!"'}]}}
_written = authored.written
authored.written = lambda: [*_written(), (OWN, None)]

ORDER = []                                                    # what reached the page, in order: (whose card it is, the words)
console.put("narrate", lambda t, speaker="", **k: ORDER.append((speaker, str(t))))
console.put("npc_says", lambda label, speech, gesture="": ORDER.append((f"says:{label}", str(speech))))
ASKED = []
FAIL, DROP = [], set()                                        # the asks of a passage that fail, by their count in the line; the tasks dropped
real = simlib.below()


def chat(**k):
    title, op = k["format"].get("title"), operation.current()
    ASKED.append(NS(title=title, op=op.kind if op is not None else None, messages=copy.deepcopy(k["messages"]), plain=k.get("plain")))
    if title == "NPCVoice" and FAIL and FAIL.pop(0):
        raise ConnectionError("the model server cannot be reached")
    return real.chat(**k)


SPY = simlib.stand_in(chat=chat, embed=None)
_allow = budget.allow


def allow(task, chars):
    if task in DROP:
        raise budget.Dropped(task, "no room this turn (the test's)")
    return _allow(task, chars)


budget.allow = allow
routines.away = lambda *a, **k: False                         # who is here is the test's to say
ROWS_OF = []
_ended, turnlog.voiced = turnlog.voiced, lambda **k: ROWS_OF.append(k)
PASSAGES = []
stub.a_NPCVoice = lambda u, k: {"passage": PASSAGES.pop(0) if PASSAGES else '"Nothing left to say."'}

PLACE = "tilted_plough"
g = simlib.campaign("unasked_1054", seed=1054, location=PLACE, minutes=2 * 1440 + 60)
ws, store = g.scene, g.store
ws.enter(PLACE)
simlib.notes_seen(ws)
made = [0]


def person(name, role="baker", known=True, **more):
    made[0] += 1
    n = NPC(id=f"u{made[0]}", name=name, people="human", role=role, location=PLACE,
            **{"tier": "known", "epithet": f"the {role} by the door", "gender": "female", "personality": "Brisk and kind.", "activity": "at the oven",
               "traits": [], "knowledge_groups": ["everyone"], "concern": "the price of flour", "concern_from": "profile", **more})
    r = regard.own(n, ws.acting)
    r.met, r.name_known, r.trust, r.first_met, r.last_talk_at = known, known, 50, ws.minutes - 60 if known else -1, ws.minutes - 60 if known else -1
    store.save_npc(n)
    return n


def scene(*people):
    with ws.operation("test", "the people here") as op_:
        ps = store.load_place(PLACE)
        ps.residents = [p.id for p in people]
        store.save_place(ps)
        ws.residents = [store.load_npc(p.id) for p in people]
        ws.refresh_present()
        ws.end_conversation()
        ws.last_spoken, ws.recent_narration = None, []
        ws.__dict__["_said_in_town"] = []                      # the lines of the others here share words of the test's
    assert op_.state == "committed" and {n.id for n in ws.present} == {p.id for p in people}, [n.id for n in ws.present]


NOTE = []                                                     # what the next look makes due: remark_due's arguments
real_look = ws.on_look


def look(intent, text):
    for r in NOTE:
        ws.remark_due(r["speaker"], r["moment"], **{k: v for k, v in r.items() if k not in ("speaker", "moment")})
    real_look(intent, text)


ws.on_look = look


def says(npc, it, *passages, of=None, **more):
    """One line of the player's at whose end `npc` says the moment `it`, the stand-in writing `passages`. What was asked and shown."""
    PASSAGES[:] = list(passages)
    NOTE[:] = [dict(speaker=npc.id, moment=it, of=of or ws.acting, **more)]
    a, o, r = len(ASKED), len(ORDER), len(ROWS_OF)
    stub.plan = [{"kind": "look"}]
    try:
        ws.turn("I look around.")
    finally:
        stub.plan = None
        NOTE.clear()
    calls = [x for x in ASKED[a:] if x.title == "NPCVoice"]
    cards = [x for x in ORDER[o:] if x[0]]
    return NS(all=ASKED[a:], calls=calls, order=ORDER[o:], cards=cards, shown=cards[-1][1] if cards else "", label=cards[-1][0] if cards else "",
              rows=ROWS_OF[r:], npc=store.load_npc(npc.id))


last = lambda x: x.messages[-1]["content"]
whole = lambda x: "\n".join(m["content"] for m in x.messages)
samples = lambda x: [m["content"] for m in x.messages if m["role"] == "assistant"]
line_of = lambda x, head: next((ln[len(head):] for ln in last(x).splitlines() if ln.startswith(head)), "")

# ---------------------------------------------------------------- 2. a townsperson's moment
baker = person("Odile Marsh")
scene(baker)
GOOD = '"Broom\'s behind the door. That was the last of the week\'s, too." Odile lifts the sack by two corners, and a little more runs out. "Where are you off to, so fast?"'
r = says(baker, moment(who="Odile Marsh"), GOOD)
check("2. asked for once, outside any transaction, as plain text, and it is the line's last call", len(r.calls) == 1 and r.calls[0].op is None
      and r.calls[0].plain == "passage" and r.all[-1].title == "NPCVoice", [(x.title, x.op) for x in r.all])
v = r.calls[0]
check("...under the system text of a passage unasked, with the manner of anybody without one of their own, and with no request for a line of words beside it",
      v.messages[0]["content"].strip().startswith(U["system"].format(manner=U["manner"]).strip()) and not [x for x in r.all if x.title in ("NPCRemark", "NPCReply")],
      v.messages[0]["content"][:200])
heads = [ln.split(":")[0] for ln in last(v).splitlines() if ln]
check("...who she is, what is around and known, what it is for, its shape, and then what has happened; nothing else",
      heads == ["WHO", "AROUND", "KNOW", "FOR", "SHAPE", "WHAT HAS HAPPENED"] and "\n\nWHAT HAS HAPPENED: Odile Marsh has seen you knock" in last(v), last(v))
check("...WHO is she as a reply's passage tells her, her trade, her town, her nature and the hour, and not what she was at before it happened",
      line_of(v, "WHO: ") == f"Odile Marsh, a human baker in Parth, a woman. Brisk and kind. {cap_first(ws.time_label())}.", last(v))
check("...FOR holds each thing she is to tell and last what she asks, of her as she",
      line_of(v, "FOR: ") == "She tells you all of this, in her own words: the broom is behind the door; it was the last of the week's flour. "
                             "Then, last, she asks you where you are going in such a hurry.", line_of(v, "FOR: "))
check("...KNOW holds what bears on it, and nothing else she knows or worries about", line_of(v, "KNOW: ") == "Her brother dropped one just like it."
      and "price of flour" not in whole(v) and "THE GAME HAS DECIDED" not in whole(v), last(v))
check("...its shape one of those dealt to a person with none of their own", line_of(v, "SHAPE: ") in {voiced.V["shapes"][s]["text"] for s in U["shapes"]}, last(v))
check("...after the four samples of nobody's, each asked in the same form, the one of danger first and those of something that happened last",
      sorted(samples(v)) == sorted(s["passage"] for s in U["samples"]) and len(U["samples"]) == 4 and samples(v)[0] == next(s["passage"] for s in U["samples"] if s.get("mood") == "danger")
      and all(m["content"].split(": ")[0] == "WHO" and "\nFOR: " in m["content"] and "\nSHAPE: " in m["content"] for m in v.messages[1:-1:2]), samples(v))
check("...and nothing of a person written in data", "Maren" not in whole(v) and "Joss" not in whole(v))
check("...shown as one block in her speech card, the last thing on the page", r.order[-1] == ("Odile Marsh", GOOD) and len(r.cards) == 1, r.order[-2:])
SPOKEN = voiced.words(GOOD)
check("...kept so that a reload shows it again", store.load_story()[1] == {"type": "narration", "text": GOOD, "speaker": "Odile Marsh", "speech": SPOKEN}, store.load_story()[1])

# ---------------------------------------------------------------- 3. what is kept is what a remark always left, on the words said
check("3. she spoke last, and the talk begun is with her, holding her words and nothing she did", ws.last_spoken == baker.id and ws.partner is not None
      and ws.partner.id == baker.id and ws.convo[-1] == (baker.name, SPOKEN) and (store.load_talk() or {}).get("speaker") == baker.id, (ws.last_spoken, ws.convo))
check("...her said is the words, her heard what had happened", r.npc.said[-1] == SPOKEN and r.npc.heard[-1] == "Odile Marsh has seen you knock a sack of flour off the counter, and it has split.",
      (r.npc.said[-1:], r.npc.heard[-1:]))
kept = [x for x in simlib.remembered(store, baker.id) if x["text"].startswith("I said to {them}:")]
check("...a memory of saying it, about this character", len(kept) == 1 and kept[0]["subject"] == ws.acting and "behind the door" in kept[0]["text"] and "lifts the sack" not in kept[0]["text"], kept)
check("...no trust moved", regard.of(r.npc, ws.acting).trust == 50 and not regard.of(r.npc, ws.acting).moves)
r = says(baker, moment(who="Odile Marsh", id="only", tells=None), 'Odile unties her apron. "Where are you off to, so fast?"')
check("...one who only asks is told that it is all she says", line_of(r.calls[0], "FOR: ") == "What she says is this: she asks you where you are going in such a hurry.",
      line_of(r.calls[0], "FOR: "))
WORSE = dict(id="worse", happened="The sack has come apart altogether.", asks=None, tells=[{"tell": "you are to leave it", "says": "leave", "line": "Leave it."}])
r = says(baker, moment(who="Odile Marsh", **WORSE), 'Odile lifts the sack by two corners. "Leave it now."', 'Odile unties her apron. "Leave it now."')
check("...another in the same talk goes on with it, and is sent back for doing again what she did a moment ago", len(ws.convo) == 3 and ws.partner.id == baker.id
      and len(r.calls) == 2 and "lifts" in last(r.calls[1]) and r.shown == 'Odile unties her apron. "Leave it now."', (ws.convo, [last(x) for x in r.calls[1:]], r.shown))
stranger = person("Vera Holt", known=False, epithet="the baker by the oven")
scene(stranger)
r = says(stranger, moment(who="the baker by the oven"), GOOD.replace("Odile", "Vera"))
seen = regard.of(r.npc, ws.acting)
check("...one who has not met them is met by it, their trust left for the first reply to open", seen.met and seen.met_by_remark and seen.trust == 50 and not seen.name_known, seen)
check("...her name, which nobody gave, is nowhere on the page: her card and what she does call her as she is known",
      r.label == "the baker by the oven" and "Vera" not in str(r.order) and "The baker by the oven lifts the sack" in r.shown, r.order[-1:])

# ---------------------------------------------------------------- 4. a name to give
NAMED = {"id": "greets", "happened": "{who} has come across to you, and you have never met.", "around": "a counter",
         "tells": [{"tell": "her name, Sigrun Falk", "says": "sigrun", "line": "Sigrun Falk."}, {"tell": "the door sticks", "says": "door sticks", "line": "That door sticks."}]}
giver = person("Sigrun Falk", known=False)
scene(giver)
r = says(giver, moment(NAMED), 'Sigrun shoves the door with her hip. "That door sticks. I\'m Sigrun Falk."', gives_name=True)
check("4. a name said is learned, and the card carries it", regard.of(r.npc, ws.acting).name_known and r.label == "Sigrun Falk" and "Sigrun shoves" in r.shown, r.order[-1:])
giver = person("Hedda Brask", known=False)
scene(giver)
r = says(giver, moment(NAMED, tells=NAMED["tells"][1:]), 'Hedda shoves the door with her hip. "That door sticks."', gives_name=True)
check("...one that was to be given and is not said is not learned, nor shown", not regard.of(r.npc, ws.acting).name_known and r.label == "the baker by the door"
      and "Hedda" not in str(r.order) and "The baker by the door shoves" in r.shown, r.order[-1:])

# ---------------------------------------------------------------- 5. a person written in data: their own voice and nobody else's
ferry = authored.make(OWN, ws.world)
check("5. a written person's traits and what weighs on them are the block's", ferry.traits == ["stubborn", "calm"] and ferry.concern == "his boat has sprung a plank" and ferry.concern_from,
      (ferry.traits, ferry.concern, ferry.concern_from))
plain_one = authored.make({k: v for k, v in OWN.items() if k not in ("traits", "concern", "own")}, ws.world)
check("...and a block without them leaves both as they were", plain_one.traits == [] and plain_one.concern == "" and plain_one.concern_from == "")
check("...a voice of their own is read by their id, and nobody else has one", authored.own_of(OWN["id"]) is OWN["own"] and authored.own_of(baker.id) is None)
ferry.location = PLACE
store.save_npc(ferry)
scene(ferry)
CAST = {"id": "cast", "happened": "The rope has come off the post, and the boat is moving.", "around": "a rope, a post",
        "tells": [{"tell": "you are to take the rope", "says": "rope", "line": "Take the rope."}]}
r = says(ferry, moment(CAST, mood="danger"), '"The rope. Take the rope." Joss has one foot on the landing.')
v = r.calls[0]
check("...asked for after his own exchanges and nobody else's, the one of this mood that happened nearest",
      sorted(samples(v)) == sorted(x["passage"] for x in OWN["own"]["exchanges"]) and samples(v)[-1] == '"Sit. Sit down!"', samples(v))
who = "The man with the wet rope, a man, thirty years a ferryman. Long, slow, and never once in the water himself."
check("...WHO is as he is written, called as he is known, in the exchanges as in the asking; his nature is not told beside it",
      line_of(v, "WHO: ").startswith(who) and all(m["content"].startswith(f"WHO: {who} {voiced.V['unasked']['before']}\n") for m in v.messages[1:-1:2]) and "counts everything" not in whole(v), last(v)[:300])
said = next(m["content"] for m in v.messages[1:-1:2] if "Is it far across?" in m["content"])
check("...an exchange that answers is for answering, and one of something that happened tells what he told, of him as he",
      "\nFOR: Answer it.\n" in said and said.endswith('You say: "Is it far across?"') and f"\nKNOW: {voiced.V['nothing']}\n" in said
      and "\nFOR: He tells you all of this, in his own words: hats come ashore at the bend.\n" in whole(v) and "\nKNOW: He has nine hats at home.\n" in whole(v), said)
check("...in a shape of his own", line_of(v, "SHAPE: ") == voiced.V["shapes"]["words_act"]["text"], line_of(v, "SHAPE: "))
r = says(ferry, moment(CAST, shape=["act_words"]), 'Joss has one foot on the landing. "The rope. Take the rope."')
check("...or the row's, when it has one; and with no mood, his exchange of something plain is nearest, but for the talk so far (f1055)",
      line_of(r.calls[0], "SHAPE: ") == voiced.V["shapes"]["act_words"]["text"] and samples(r.calls[0])[-2].startswith("Joss watches the hat go.")
      and samples(r.calls[0])[-1].startswith('"The rope. Take the rope."'), samples(r.calls[0]))

# ---------------------------------------------------------------- 6. what is left out: asked for once more, then said for them
baker = person("Alva Rooke")
scene(baker)
HALF = '"That was the last of the week\'s." Alva looks at the floor for a while.'
r = says(baker, moment(), HALF, GOOD.replace("Odile", "Alva"))
check("6. what is left out is asked for once more by name, the question among it, after the first asking and its answer",
      len(r.calls) == 2 and last(r.calls[1]) == "She leaves out something you were told to have her say: the broom is behind the door; she asks you where you are "
      "going in such a hurry. Write it again, whole." and [m["content"] for m in r.calls[1].messages[-3:-1]] == [last(r.calls[0]), HALF], last(r.calls[1]))
check("...and the whole one is shown", r.shown == GOOD.replace("Odile", "Alva"), r.shown)
baker = person("Alma Rooke")
scene(baker)
r = says(baker, moment(), HALF.replace("Alva", "Alma"), 'Alma looks at the floor for a while. "The last of the week\'s," she says, and shakes the sack.')
check("...left out again, the second answer stands as it is, with no written line put into it", len(r.calls) == 2
      and r.shown == 'Alma looks at the floor for a while. "The last of the week\'s," she says, and shakes the sack.' and "Broom" not in r.npc.said[-1], r.shown)

# ---------------------------------------------------------------- 7. words alone; and what is done that will not do
baker = person("Tessa Vale")
scene(baker)
OUT = {"id": "beam", "happened": "The beam over your head has begun to crack.", "around": "a beam, dust", "mood": "danger", "shape": "words",
       "tells": [{"tell": "you are to get out", "says": "out", "line": "Out! Now!"}]}
r = says(baker, moment(OUT), 'Tessa has you by the sleeve. "Out! Out of there," she says, "now," and she pulls.')
check("7. a moment of words alone keeps the words, whole and closed, and is not asked for again for what was done",
      len(r.calls) == 1 and r.shown == '"Out! Out of there, now."', (len(r.calls), r.shown))
check("...asked for as words alone, the danger's sample nearest", line_of(r.calls[0], "SHAPE: ") == U["words"] and samples(r.calls[0])[-1] == next(s["passage"] for s in U["samples"] if s.get("mood") == "danger"))
baker = person("Wilma Vale")
scene(baker)
GIVES = GOOD.replace("Odile lifts the sack by two corners, and a little more runs out.", "Wilma takes the key off its hook and presses it into your palm.")
r = says(baker, moment(), GIVES, GIVES.replace("off its hook", "from the drawer"))
check("...a thing handed over that the engine gave nobody is sent back, saying so", len(r.calls) == 2 and "key" in last(r.calls[1]) and last(r.calls[1]).endswith("Write it again, whole."), last(r.calls[-1]))
check("...and, done again, is not shown: her words are", r.shown == f'"{SPOKEN}"' and not ws.player.character.key_items, r.shown)
baker = person("Yrsa Vale")
scene(baker)
KEY = GIVES.replace("Wilma", "Yrsa")
r = says(baker, moment(hands=["cellar key"]), KEY)
check("...one the row says has passed may be shown passing", len(r.calls) == 1 and r.shown == KEY, (len(r.calls), r.shown))
baker = person("Yvette Vale")
scene(baker)
r = says(baker, moment(hands=["cellar key"]), GOOD.replace("Odile", "Yvette"))
check("...and need not be", len(r.calls) == 1 and r.shown == GOOD.replace("Odile", "Yvette"), (len(r.calls), r.rows))
baker = person("Ylva Vale")
scene(baker)
SIGH = GOOD.replace("Odile lifts the sack by two corners, and a little more runs out.", "Ylva sighs at the sack.")
r = says(baker, moment(), SIGH, SIGH.replace("sighs", "sighs again"))
check("...a stock word costs one more asking, and then stands", len(r.calls) == 2 and "sighs" in last(r.calls[1]) and r.shown == SIGH.replace("sighs", "sighs again"), (len(r.calls), r.shown))

# ---------------------------------------------------------------- 8. no answer
WRITTEN = f'"{unasked.lines_of(m)}"'
for how, arm in (("the call fails", lambda on: FAIL.extend([True, True]) if on else FAIL.clear()), ("the budget drops it", lambda on: DROP.add("npc_voice") if on else DROP.clear())):
    baker = person("Karin Oake", known=False)
    scene(baker)
    arm(True)
    r = says(baker, moment())
    arm(False)
    check(f"8. {how}: the written lines are said, in their card", r.shown == WRITTEN and r.label == "the baker by the door", r.order[-1:])
    check("...and kept as words said", r.npc.said[-1] == unasked.lines_of(m) and regard.of(r.npc, ws.acting).met and ws.last_spoken == baker.id and ws.stood is True, r.npc.said[-1:])
    check("...the turn's row says so", [(x["npc"], x["ended"], x["kind"]) for x in r.rows] == [(baker.id, "written", "spill")] and "no answer" in str(r.rows[0]["why"]), r.rows)
baker = person("Kaia Oake", known=False)
scene(baker)
FAIL.extend([True, True])
r = says(baker, unasked.Moment("look", "The rain has stopped.", tells=(unasked.Tell("the rain has stopped"),)))
FAIL.clear()
check("...one with nothing written says nothing, and nothing is kept of it: she is not met, and no talk is begun", r.cards == [] and not r.npc.said and not regard.of(r.npc, ws.acting).met
      and ws.partner is None and ws.stood is True, (r.order, r.npc.said, ws.partner))
check("...the turn's row says that too", [(x["ended"], x["kind"]) for x in r.rows] == [("nothing", "look")], r.rows)
baker = person("Runa Oake", known=False, tier="background", personality="", concern="", concern_from="")
scene(baker)
DROP.add("npc_profile")
r = says(baker, moment(), GOOD.replace("Odile", "She"))
DROP.clear()
check("...one with no profile yet, and none to be had, says it all the same", len(r.calls) == 1 and "two corners" in r.shown and r.npc.said[-1] == SPOKEN
      and r.npc.tier == "background" and line_of(r.calls[0], "WHO: ").startswith("The baker by the door, a human baker in Parth, a woman."), (r.npc.tier, r.shown))
baker = person("Lotte Birk")
scene(baker)
FAIL.extend([False, True, True])
r = says(baker, moment(), HALF.replace("Alva", "Lotte"))
FAIL.clear()
check("...a second asking that gets no answer leaves the first", len(r.calls) >= 2 and r.shown == HALF.replace("Alva", "Lotte"), r.shown)
baker = person("Lena Birk")
scene(baker)
r = says(baker, moment(), GOOD.replace("Odile", "Lena"))
baker = person("Lina Birk")
scene(baker)
r2 = says(baker, moment(), HALF.replace("Alva", "Lina"), HALF.replace("Alva", "Lina"))
check("...how one ended is in the turn's row once: the first try, or the second and what each missed",
      [x["ended"] for x in r.rows] == ["first"] and r.rows[0]["why"] == [] and [x["ended"] for x in r2.rows] == ["second"] and "the broom is behind the door" in " ".join(r2.rows[0]["why"]), (r.rows, r2.rows))

# ---------------------------------------------------------------- 9. the operation: taken back, kept, run again
baker = person("Nanna Fisk")
scene(baker)
one, two = moment(), moment(OUT)
with ws.operation("test", "a remark noted by an operation that stands") as op_:
    ws.remark_due(baker.id, one, of=ws.acting)
try:
    with ws.operation("test", "one noted by an operation that does not"):
        ws.remark_due(baker.id, two, of=ws.acting)
        raise RuntimeError("the test's fault")
except RuntimeError:
    pass
check("9. a moment noted in an operation that does not stand is taken back, and the one noted before it stays as it was",
      [(x["speaker"], x["moment"]) for x in ws.remarks] == [(baker.id, one)] and copy.deepcopy(one) == one, ws.remarks)
ws.remarks = []

# ---------------------------------------------------------------- 10. two characters
c1, c2 = simlib.two_characters(ws)
ws.characters = lambda: [c1, c2]
baker = person("Inge Sparr")
scene(baker)
first0 = store.load_npc(baker.id).regard[c1.id].model_dump()
r = says(baker, moment(who="the baker by the door"), GOOD.replace("Odile", "Inge"), of=c2.id)
seen = regard.of(r.npc, c2.id)
check("10. said to a second character: they are met by it, and the first's regard is as it was", seen.met and seen.met_by_remark and not seen.name_known
      and r.npc.regard[c1.id].model_dump() == first0, (seen, first0))
check("...asked for as the second knows her, never by the name the first was given", line_of(r.calls[0], "WHO: ").startswith("The baker by the door, a human baker")
      and "Inge" not in whole(r.calls[0]), last(r.calls[0]))
check("...and her memory of it is about the second alone", [x["subject"] for x in simlib.remembered(store, baker.id) if x["text"].startswith("I said to")] == [c2.id])
del ws.characters
turnlog.voiced = _ended
authored.written = _written
g.close()

# ---------------------------------------------------------------- 11. the tables, as the game starts
SLOTS, WORDS = {"who": {}, "what": {"spilt": True}}, ("event", "spilt")
TABLE = [{**SPILL, "when": {"event": "spill"}}, {**OUT, "when": {"told": {"spill": True}, "answered": "hurry"}},
         {**CAST, "when": {"spilt": True}, "happened": "{who} has seen you spill {what}."}]


def said_of(change, row=0):
    """What the check says of the table with one row changed."""
    rows = copy.deepcopy(TABLE)
    change(rows[row])
    return unasked.table_problems(rows, SLOTS, WORDS)


check("11. a sound table passes", unasked.table_problems(TABLE, SLOTS, WORDS) == [], unasked.table_problems(TABLE, SLOTS, WORDS))
DASH = chr(0x2014)
RULES = [("a slot nothing fills", lambda r: r.update(happened="{nobody} is here."), "nobody"),
         ("a slot its `when` does not make sure of", lambda r: r["tells"][0].update(line="Mind the {what}."), "what"),
         ("nothing to tell and nothing to ask", lambda r: (r.pop("tells"), r.pop("asks")), "tell"),
         ("a tell with no line", lambda r: r["tells"][0].pop("line"), "line"),
         ("a question with no line", lambda r: r["asks"].update(line=" "), "line"),
         ("a `says` with no words", lambda r: r["tells"][0].update(says=""), "says"),
         ("a line that closes its own quotation", lambda r: r["tells"][0].update(line='The "good" broom.'), "quotation"),
         ("a dash in a line", lambda r: r["tells"][0].update(line=f"The broom {DASH} there."), "dash"),
         ("a dash in what has happened", lambda r: r.update(happened="A sack - the last - has split."), "dash"),
         ("no id", lambda r: r.pop("id"), "id"),
         ("no word of what has happened", lambda r: r.pop("happened"), "happened"),
         ("a `when` no moment has a word for", lambda r: r.update(when={"evnt": "spill"}), "evnt"),
         ("a `told` that names no row", lambda r: r.update(when={"told": {"spil": True}}), "spil"),
         ("an `answered` that names no question", lambda r: r.update(when={"answered": "hury"}), "hury"),
         ("a shape there is none of", lambda r: r.update(shape="wrods"), "wrods"),
         ("a mood there is none of", lambda r: r.update(mood="dangre"), "dangre"),
         ("words alone among other shapes", lambda r: r.update(shape=["words", "words_act"]), "words")]
for what, change, word in RULES:
    got = said_of(change)
    check(f"...refused: {what}", len(got) >= 1 and any(word in x for x in got), got)
check("...a table that is none", unasked.table_problems(None, SLOTS, WORDS) and unasked.table_problems(["x"], SLOTS, WORDS))

block = lambda **change: data_check.authored_problems({**OWN, **change})
own = lambda **change: block(own={**OWN["own"], **change})
check("...a written person's block passes with a voice of its own", block() == [], block())
for what, got, word in (("a trait there is none of", block(traits=["stubborn", "sly"]), "sly"),
                        ("two traits that cannot be one person's", block(traits=["patient", "hot_tempered"]), "traits"),
                        ("a concern of no words", block(concern=" "), "concern"),
                        ("a voice that does not say who", own(who="A man on a landing."), "{who}"),
                        ("a voice with a slot nothing fills", own(who="{who}, of {town}."), "town"),
                        ("a voice with no shape", own(shapes=[]), "shapes"),
                        ("a voice with a shape there is none of", own(shapes=["words_act", "wrods"]), "wrods"),
                        ("a voice with no exchange", own(exchanges=[]), "exchanges"),
                        ("an exchange nobody speaks in", own(exchanges=[{**OWN["own"]["exchanges"][0], "passage": "Joss nods."}]), "quotes"),
                        ("an exchange of nothing said and nothing happened", own(exchanges=[{k: v for k, v in OWN["own"]["exchanges"][0].items() if k != "said"}]), "happened"),
                        ("an exchange of a mood there is none of", own(exchanges=[{**OWN["own"]["exchanges"][0], "mood": "glum"}]), "glum"),
                        ("a dash in an exchange", own(exchanges=[{**OWN["own"]["exchanges"][0], "passage": f'"Far {DASH} enough." Joss nods.'}]), "dash")):
    check(f"...refused: {what}", any(word in x for x in got), got)


def section(change):
    D = copy.deepcopy(voiced.V)
    change(D["unasked"])
    return voiced.problems(D)


for what, change, word in (("a sentence without its slot", lambda u: u.update(tells="They tell you."), "unasked.tells"),
                           ("no sample", lambda u: u.update(samples=[]), "unasked.samples"),
                           ("a sample of no one", lambda u: u["samples"][0].pop("who"), "who"),
                           ("a sample whose passage says nothing", lambda u: u["samples"][0].update(passage="He nods."), "unasked.samples 1"),
                           ("no shape to deal", lambda u: u.update(shapes=[]), "unasked.shapes"),
                           ("a part beside a fight with no words", lambda u: u["standing_by"].update(floor=""), "unasked.standing_by.floor"),
                           ("a dash", lambda u: u.update(system=f"You play one person {DASH} at a time."), "dash")):
    check(f"...refused in the rules: {what}", any(word in x for x in section(change)), [x for x in section(change) if "unasked" in x])
found = [x for x in data_check.check() if re.search(r"voiced|unasked|mentor|wording", x)]
check("...and the game's own tables pass, all of them", found == [], found)

budget.allow = _allow
SPY()
print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
