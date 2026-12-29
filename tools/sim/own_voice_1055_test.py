"""(f1055) A person written in data answers in their own voice, as f1054 has them speak unasked (docs/design/87_maren_a_mentor.md; scenes/world.py
voice_for, npc/voiced.py, npc/unasked.py, npc/authored.py, engine/reply.py oversteps). The class is anyone written in data with a voice of their
own: held on a ferryman written in the test's own data, through the real turn, with a plain baker beside him, and then on Maren:
- an answer is written by the second call, from his own exchanges, those that answer nearest, and in his own `who`, with where he stands with
  this character; what he knows is what the first call picked of the rows it was shown, those the line may ask for that are true now, and
  what was asked for outright, picked or not; with nothing to tell he says one thing;
- of the first call's own answer he is given the sentences that tell a name nothing of his does or a figure he is not given, and all of it
  about the place;
- this talk so far is earlier turns, what he said unasked among them, for an answer and for what he says unasked;
- what the game decided, and what is given or offered, keeps the reply's words letter for letter; what he tells or refuses is told to the
  second call, and its words are found again;
- no answer from the second call: the reply's own words are shown;
- the first call is told who "he" is in what he knows, and nothing of how he talks;
- beside a fight he has words alone, and knows that he only speaks; one that says he will act in it is sent back once, whoever says it, asked
  or unasked, and the second stands; what the game has him do is no fault to say;
- a question of his is open to the character he asked, for its hour: only then is an answer to it asked for, and it is kept on that
  character's record alone, as they said it; an operation that does not stand keeps none of it;
- a townsperson's requests are what they were;
- a line to nobody is for whom they last talked with there: not when a hire has spoken since, not one who goes along with them, not a captive;
- Maren's rows and where she stands are true of the character, and not told to a mask; the start-up check refuses what the engine does not hold.
Run: python tools/sim/own_voice_1055_test.py"""
import contextlib
import copy
import random
import re
import sys
from types import SimpleNamespace as NS
sys.path.insert(0, ".")
sys.path.insert(0, "tools")
import simlib
stub = simlib.Stub("warrior", 1055)
simlib.install(stub)
simlib.quiet_console()
from core.models import Passive                                                                       # noqa: E402
from engine import along, combat, data_check, entities, equipment, inventory, items, mentor, money, noticing, operation, public_identity, regard, routines, turnlog     # noqa: E402
from engine import reply as reply_rules                                                              # noqa: E402
from llm import contracts                                                                            # noqa: E402
from llm.prompts import WORLD_RULES                                                                  # noqa: E402
from llm.errors import LLMError                                                                      # noqa: E402
from scenes import combat_prompts                                                                    # noqa: E402
from npc import authored, life, prompts, unasked, voiced                                                       # noqa: E402
voiced.V["unasked"]["drafts"] = 1                            # (f1096) one draft: these count the calls
from npc.models import NPC, Regard                                                                   # noqa: E402
from ui import console                                                                               # noqa: E402

bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


V, U = voiced.V, voiced.V["unasked"]
V["enabled"] = True

# ---------------------------------------------------------------- the people and the talk
OWN = {"id": "own_1055", "name": "Joss Tern", "people": "human", "role": "ferryman", "gender": "male", "tier": "significant",
       "epithet": "the man with the wet rope", "description": "A long man in a tarred coat.", "personality": "He counts everything twice.",
       "voice": "Plain and slow.", "samples": ["Boat's full. Boat's always full."], "traits": ["stubborn", "calm"], "concern": "his boat has sprung a plank",
       "knows": [{"id": "plank", "asked": ["Is there a crossing today?", "What is wrong with your boat?"], "text": "His boat has sprung a plank, and he crosses all the same, for {fare}."},
                 {"id": "flood", "asked": ["Is the crossing safe?"], "when": {"flood": True}, "text": "The river is over the landing.", "brings": True},
                 {"id": "dry", "asked": ["Is the crossing safe?"], "when": {"flood": False}, "text": "The landing is dry to the last step."},
                 {"id": "hats", "asked": ["Is that your only hat for the summer?"], "text": "He has nine hats at home.", "brings": True, "says": "Nine hats, and one head."},
                 {"id": "swim", "asked": ["Did you ever learn to swim in the river?"], "text": "He has never learned to swim.", "brings": True}],
       "own": {"who": "{who}, a man, thirty years a ferryman. Long, slow, and never once in the water himself.",
               "manner": "He counts things out loud, and he jokes about the river.",
               "carries": ["a tar brush", "a wet rope"], "shapes": ["words_act"],
               "exchanges": [
                   {"said": "Is it far across?", "around": "a landing, a rope", "shape": "words_act",
                    "passage": '"Far enough to get wet." Joss loops the rope once round the post.'},
                   {"happened": "You have dropped your hat in the river.", "around": "a hat, a boathook", "know": "He has nine hats at home.",
                    "tells": ["hats come ashore at the bend"], "shape": "act_words",
                    "passage": 'Joss watches the hat go. "It\'ll come ashore at the bend. They all do."'},
                   {"happened": "The boat has struck a stone.", "around": "a boat, a stone", "tells": ["you are to sit down"], "mood": "danger",
                    "shape": "words", "passage": '"Sit. Sit down!"'}]}}
RIVER = {"flood": False}


BESIDE = []                                                   # the fight each asking was told of


def his(line, player, seen, npc, world, minute, beside=None, posted=(), talk=(), here=()):
    """What the ferryman knows for an answer: his rows true of the river now, and where he stands with this character."""
    BESIDE.append(beside)
    known = authored.known_lines(OWN, line, RIVER, seen.told, {"fare": "two coppers"})
    return known._replace(stands=("He has met you" + (f", and calls you {seen.knows_as}." if seen.knows_as else ".") if seen.met else "He has not met you before.",))


_written = authored.written
written = lambda *people: setattr(authored, "written", lambda: [*_written(), *people])
written(({**OWN, "knows": OWN["knows"][3:4]}, None))           # first as the least that can be written: his rows, and no reader of what is true now

ORDER = []                                                    # what reached the page, in order: (how it was shown, whose it is, the words, what is done beside)
console.put("narrate", lambda t, speaker="", **k: ORDER.append(("passage" if speaker else "narrate", speaker, str(t), "")))
console.put("npc_says", lambda label, speech, gesture="": ORDER.append(("says", label, str(speech), gesture)))
console.put("dialogue", lambda before, label, speech, after: ORDER.append(("says", label, str(speech), before + after)))
for quiet in ("combat_state", "combat_panel"):
    console.put(quiet, lambda *a, **k: False)
ASKED, FAIL, HEARD, PASSAGES, REPLIES = [], [], {}, [], []
real = simlib.below()


def chat(**k):
    title, op = k["format"].get("title"), operation.current()
    ASKED.append(NS(title=title, op=op.kind if op is not None else None, messages=copy.deepcopy(k["messages"]), plain=k.get("plain"),
                    fields=k["format"].get("properties") or {}))
    if title == "NPCVoice" and FAIL and FAIL.pop(0):
        raise ConnectionError("the model server cannot be reached")
    return real.chat(**k)


SPY = simlib.stand_in(chat=chat, embed=None)                  # no embedder: what bears on a line is told by the words they share
routines.away = lambda *a, **k: False                         # who is here is the test's to say
ROWS = []
_ended, turnlog.voiced = turnlog.voiced, lambda **k: ROWS.append(k)


def reply_of(u, k):
    """The next of REPLIES, the last of them again after: what a contract has no place for is left out, as the grammar leaves it."""
    draft = REPLIES.pop(0) if len(REPLIES) > 1 else REPLIES[0] if REPLIES else {}
    out = {"speech": "Quiet enough, most days.", "intent": "small_talk", "need": "none", **HEARD, **draft}
    return {f: v for f, v in out.items() if f in k["format"]["properties"]}


stub.a_NPCReply = reply_of
stub.a_NPCVoice = lambda u, k: {"passage": PASSAGES.pop(0) if PASSAGES else '"Nothing left to say."'}

PLACE = "tilted_plough"
g = simlib.campaign("own_voice_1055", seed=1055, location=PLACE, minutes=2 * 1440 + 60)
ws, store = g.scene, g.store
ws.enter(PLACE)
simlib.notes_seen(ws)
made = [0]


def met(npc, who, w, known=True, **more):
    r = regard.own(npc, who)
    r.met, r.name_known, r.trust, r.first_met, r.last_talk_at = known, known, 50, w.minutes - 60 if known else -1, w.minutes - 60 if known else -1
    for k, v in more.items():
        setattr(r, k, v)
    w.store.save_npc(npc)
    return npc


def ferryman(w=ws, known=True, **more):
    """The ferryman as a campaign has him, standing here."""
    npc = authored.make(OWN, w.world)
    npc.location = w.player.location
    return met(npc, w.acting, w, known, **more)


def baker(name, w=ws, known=True, **more):
    made[0] += 1
    return met(NPC(id=f"b{made[0]}", name=name, people="human", role="baker", location=w.player.location, tier="known", epithet="the baker by the door",
                   gender="female", personality="Brisk and kind.", activity="at the oven", traits=[], knowledge_groups=["everyone"],
                   concern="the price of flour", concern_from="profile", **more), w.acting, w, known)


CLOCK = ws.minutes


def seat(*people, w=ws):
    """These people here and nobody else, no talk begun, at the hour everybody is at work."""
    store_, w.store.meta.minutes = w.store, CLOCK
    with w.operation("test", "the people here") as op_:
        ps = store_.load_place(w.player.location)
        ps.residents = [p.id for p in people]
        store_.save_place(ps)
        w.residents = [store_.load_npc(p.id) for p in people]
        w.refresh_present()
        w.end_conversation()
        w.last_spoken, w.recent_narration = None, []
        w.__dict__["_said_in_town"] = []
    assert op_.state == "committed" and {n.id for n in w.present} == {p.id for p in people}, [n.id for n in w.present]


def heard(npc, do, w=ws):
    """What `do` had asked for and shown, and the person as they are kept after it."""
    a, o, r = len(ASKED), len(ORDER), len(ROWS)
    do()
    got = [x for x in ASKED[a:] if x.title in ("NPCReply", "NPCVoice")]
    cards = [x for x in ORDER[o:] if x[1]]
    how, label, shown, beside = cards[-1] if cards else ("", "", "", "")
    return NS(replies=[x for x in got if x.title == "NPCReply"], voices=[x for x in got if x.title == "NPCVoice"], calls=got, how=how, label=label,
              shown=shown, beside=beside, rows=ROWS[r:], npc=w.store.load_npc(npc.id), seen=regard.of(w.store.load_npc(npc.id), w.acting))


def say(npc, words, draft, *passages, kind="asks_them", w=ws, typed="", plan=None):
    """One line said to `npc`, the stand-in deciding `draft` (or a list of them, one a call) of a line of this `kind` and writing `passages`."""
    HEARD.update(heard_as=kind)
    PASSAGES[:], REPLIES[:] = passages, draft if isinstance(draft, list) else [draft]

    def turn():
        stub.plan = plan or [{"kind": "talk", "target": npc.id, "speech": words}]
        try:
            w.turn(typed or f'I say, "{words}"')
        finally:
            stub.plan = None
    return heard(npc, turn, w)


def remark(npc, it, *passages, w=ws, of=None, **more):
    """`npc` says the moment `it` unasked, the stand-in writing `passages`."""
    PASSAGES[:] = passages
    return heard(npc, lambda: (w.remark_due(npc.id, it, of=of or w.acting, **more), w.say_remarks("")), w)


last = lambda x: x.messages[-1]["content"]
whole = lambda x: "\n".join(m["content"] for m in x.messages)
turns = lambda x: [(a["content"], b["content"]) for a, b in zip(x.messages[1:-1:2], x.messages[2:-1:2])]
part = lambda x, head, end: last(x).split(f"{head}: ", 1)[-1].split(f"\n{end}: ")[0]
know = lambda x: [ln.lstrip("- ") for ln in part(x, "KNOW", "FOR").strip().splitlines()]
who_of = lambda x: part(x, "WHO", "AROUND")
SAMPLES = [e["passage"] for e in OWN["own"]["exchanges"]]
WHO = "Joss Tern, a man, thirty years a ferryman. Long, slow, and never once in the water himself."
THEN = f"{WHO} This was years ago, with somebody else."
FIRST = "Nobody has spoken to him just now, and he speaks."
PLAINLY = "Put plainly, the answer has this in it: "
PLANK, DRY, FLOOD = "His boat has sprung a plank, and he crosses all the same, for two coppers.", "The landing is dry to the last step.", "The river is over the landing."

# ---------------------------------------------------------------- 1. an answer in his own voice
joss = ferryman()
seat(joss)
SAFE = '"Safe as it gets. I\'d not bring a horse." Joss dips the brush and starts on the next plank.'
SAFELY = {"speech": "It is. No horses, though.", "reveals": ["plank", "dry"]}
r = say(joss, "Is the crossing safe today?", SAFELY, SAFE)
check("1. he does not answer in a flat call, in no voice: a second call writes it, outside any transaction, as plain text",
      [x.title for x in r.calls] == ["NPCReply", "NPCVoice"] and r.voices[0].op is None and r.voices[0].plain == "passage", ([(x.title, x.op) for x in r.calls], r.how, r.shown))
if bad:
    print("\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
    sys.exit(1)
written((OWN, his))
seat(joss)
r = say(joss, "Is the crossing safe today?", SAFELY, SAFE)
v = r.voices[0]
check("...nor in anybody else's voice: the earlier turns are his own exchanges and no sample, the one that answers nearest",
      sorted(b for _, b in turns(v)) == sorted(SAMPLES) and turns(v)[-1][1] == SAMPLES[0], turns(v))
check("...in his own `who`, in each of them and in the asking, and nothing beside it of how the first call tells him",
      last(v).startswith(f"WHO: {WHO} ") and all(a.startswith(f"WHO: {THEN}\n") for a, _ in turns(v)) and "counts everything" not in whole(v), last(v))
HIS = U["system"].format(manner=OWN["own"]["manner"])
check("...under the system text of what is said unasked, for one writer writes both, in his own manner in place of anybody's, with the world's rules as every speaker has them",
      v.messages[0]["content"] == voiced.told(HIS) and v.messages[0]["content"].startswith(HIS) and U["manner"] not in HIS and WORLD_RULES in v.messages[0]["content"])
check("...each of them told as somebody else's, long ago, and what is asked now is not", U["before"] not in last(v), last(v))
check("...he knows what the reply picked, its slots filled, and nothing else; where he stands with them is told of him", know(v) == [DRY, PLANK] and who_of(v).endswith(" He has met you."), last(v))
check("...it is to answer what was said, which comes last", part(v, "FOR", "SHAPE") == U["answer"] and last(v).endswith('\n\nYou say: "Is the crossing safe today?"'), last(v))
check("...with what he has in his hands around him, unless he is told to be at something", part(v, "AROUND", "KNOW").count("; ") < V["around"] and "cool. Just now: watching the water. He has met you." in who_of(v)
      and not {"a tar brush", "a wet rope"} & set(part(v, "AROUND", "KNOW").split("; ")), last(v))
seat(joss)
ws.present[0].activity = ""
r_ = say(ws.present[0], "Is the crossing safe today?", SAFELY, SAFE)
check("...(idle, one thing of his)", len({"a tar brush", "a wet rope"} & set(part(r_.voices[0], "AROUND", "KNOW").split("; "))) == 1 and "Just now" not in who_of(r_.voices[0]), last(r_.voices[0]))
check("...shown as one block in his card, its words the reply's for the talk and his memory of it", (r.how, r.label, r.shown) == ("passage", "Joss Tern", SAFE)
      and ws.convo[-1] == ("Joss Tern", voiced.words(SAFE)) and r.npc.said[-1] == voiced.words(SAFE), (r.how, r.shown, ws.convo[-1:]))
check("...how it ended is in the turn's row once, as a reply's is", [(x["npc"], x["ended"], x["words"], x["kind"], x["intent"]) for x in r.rows]
      == [(joss.id, "first", "free", "asks_them", "small_talk")], r.rows)
RIVER["flood"] = True
seat(joss)
r = say(joss, "Is the crossing safe today?", {**SAFELY, "reveals": ["flood", "dry"]}, SAFE)
check("...a row whose `when` is not true is not known, nor one that was true a moment ago", FLOOD in know(r.voices[0]) and DRY not in know(r.voices[0])
      and FLOOD in whole(r.replies[0]) and DRY not in whole(r.replies[0]), know(r.voices[0]))
RIVER["flood"] = False
seat(joss)
r = say(joss, "Is the water safe?", {**SAFELY, "reveals": ["hats", "nobody"]}, SAFE)
check("...what it did not pick he is not given, nor what it picked that it was not shown", DRY in whole(r.replies[0]) and know(r.voices[0]) == [V["nothing"]], know(r.voices[0]))
check("...and with nothing to tell he says one thing", {V["shapes"][x]["text"] for x in U["bare"]} >= {last(r.voices[0]).split("SHAPE: ")[1].split("\n")[0]}, last(r.voices[0]))
seat(joss)
r = say(joss, "Is the crossing safe?", {"speech": "It is."}, SAFE)
check("...but what was asked for outright he is given, picked or not", know(r.voices[0])[0] == DRY, know(r.voices[0]))
seat(joss)
r = say(joss, "Have you a rope for me?", {"speech": "Take this one.", "gives": {"name": "coil of rope", "description": "A rope.", "kind": "key"}}, '"This one\'s holding a boat." Joss pats it.')
check("...a thing he has not got to give decides nothing of his answer", r.shown == '"This one\'s holding a boat." Joss pats it.' and [x["words"] for x in r.rows] == ["free"], (r.shown, r.rows))
ODILE = baker("Odile Marsh")
for what, line, draft, kind, plain in (
        ("a name nothing of his holds is handed over, with the sentence it is in and no other", "Who mends it?", {"speech": "She does it slowly. Go and ask Odile Marsh."}, "asks_them", "Go and ask Odile Marsh."),
        ("...and a figure", "How long is it to the bend?", {"speech": "It is not far. Say forty minutes."}, "asks_them", "Say forty minutes."),
        ("...but not one that he was given", "Is there a crossing today?", {"speech": "There is, for two coppers. My boat has sprung a plank."}, "asks_them", ""),
        ("...and one of his that he was not", "What do you ask of a man for a crossing, on a wet day like this?", {"speech": "Two coppers. Bring your own hat."}, "asks_them", "Two coppers."),
        ("...nor what is only his own trouble", "Is there a crossing today?", {"speech": "His boat has sprung."}, "asks_them", ""),
        ("about the place it is handed over whole", "Is there a bench here?", {"speech": "By the door. Mind the nail."}, "asks_place", "By the door. Mind the nail."),
        ("...but not where something of his bears on it", "Is the crossing safe today?", {**SAFELY, "reveals": ["dry"]}, "asks_place", "")):
    seat(joss, ODILE)
    r = say(joss, line, draft, '"Ask me tomorrow." Joss dips the brush.', kind=kind)
    check(f"...{what}", [x for x in know(r.voices[0]) if x.startswith(PLAINLY)] == ([PLAINLY + plain] if plain else []) and [x["words"] for x in r.rows] == ["free"], (know(r.voices[0]), r.rows))
seat(joss)
r = say(joss, "Do you like a windy day?", {"speech": "Not much."}, '"Not since the boathouse, no." Joss sighs at the river.', '"Not since the boathouse, no." Joss spits into the river.')
check("...one that sighs is asked for once more, as what he says unasked is", len(r.voices) == 2 and r.shown.endswith("Joss spits into the river."), (len(r.voices), r.shown))
ASIDE = {"speech": "Is that so?"}
HATS, SWIM = (r["text"] for r in OWN["knows"][3:])
OPENS = f'{U["answer"]} {entities.gendered(U["brings"], "he")}'
seat(teller := ferryman())
HOLDS = {"hat": '"Nine hats, and one head." Joss dips the brush.', "swim": '"I never learned to swim." Joss wrings out his sleeve.'}      # (f1104) told once his words hold it
said = [say(teller, line, draft, next((p for w, p in HOLDS.items() if w in line), '"Just so." Joss dips the brush.'), kind=kind) for line, draft, kind in (
    ("I lost my only hat on the way here.", ASIDE, "other"), ("Is there a bench by that oven?", ASIDE, "asks_place"), ("I heard the crossing is safe.", {**ASIDE, "reveals": ["dry"]}, "other"),
    ("The river is cold for a swim.", ASIDE, "good_news"), ("The river is cold for a swim.", ASIDE, "other"),
    ("I saw a crow on the mill.", ASIDE, "other"))]
HATS_SAID = U["says"].format(text=HATS, says="Nine hats, and one head.")
check("...to a line that asks for nothing he brings up something of his own, the nearest to it, and is told that he does",
      know(said[0].voices[0]) == [HATS_SAID] and part(said[0].voices[0], "FOR", "SHAPE") == OPENS, last(said[0].voices[0]))
check("...not to one that asks, nor where something of his was picked", not any(x in know(r.voices[0]) for r in said[1:3] for x in (HATS, SWIM)), [know(r.voices[0]) for r in said[1:3]])
check("...once: the next time it is another, and then there is none left", know(said[3].voices[0]) == [SWIM] and know(said[4].voices[0]) == [V["nothing"]]
      and said[4].seen.told.count("hats") == said[4].seen.told.count("swim") == 1, ([know(r.voices[0]) for r in said[3:]], said[4].seen.told))
seat(teller := ferryman())
r = say(teller, "Is that your only hat?", {**ASIDE, "reveals": ["swim", "hats"]}, '"Nine hats, and one head." Joss dips the brush.')
check("...of two that were picked, where the nearest has words of its own, he tells that one, and the other keeps",
      know(r.voices[0]) == [HATS_SAID] and r.seen.told.count("hats") == 1 and "swim" not in r.seen.told, (know(r.voices[0]), r.seen.told))
seat(teller := ferryman())
r = say(teller, "Is that your only hat? Did you ever learn to swim?", {**ASIDE, "reveals": ["swim", "hats"]}, '"Just so." Joss dips the brush.')
check("...but a line that asks twice is told both", sorted(know(r.voices[0])) == sorted([HATS_SAID, SWIM]), know(r.voices[0]))
seat(teller := ferryman())
FAIL[:] = [True] * 4
said = [say(teller, "Is that your only hat?", {**ASIDE, "reveals": ["hats"]})]
FAIL.clear()
said.append(say(teller, "Is that your only hat?", {**ASIDE, "reveals": ["hats"]}, '"Nine hats, and one head." Joss dips the brush.'))
check("...and what no call found the words for is not told: he has them still", said[0].seen.told == [] and know(said[1].voices[0]) == [HATS_SAID] and said[1].seen.told == ["hats"],
      (said[0].seen.told, know(said[1].voices[0]), said[1].seen.told))
seat(teller := ferryman())
said = [say(teller, "Is that your only hat?", {**ASIDE, "reveals": ["hats"]}, '"Nine hats, and one head." Joss dips the brush.') for _ in range(2)]
seat(teller := ferryman())
check("...and has not told it with words that hold none of it (f1104)", say(teller, "Is that your only hat?", {**ASIDE, "reveals": ["hats"]}, '"Just so." Joss dips the brush.').seen.told == [], teller)
check("...he is given his own words for what he knows until he has told it, then that he has (f1094), and the first writer never is", [know(r.voices[0]) for r in said] == [[HATS_SAID], [f"{HATS} He has told you this already."]]
      and "one head" not in whole(said[0].replies[0]), [know(r.voices[0]) for r in said])
RIVER["flood"] = True
seat(teller := ferryman())
r = say(teller, "I lost my hat on the way here.", ASIDE, '"Just so." Joss dips the brush.', kind="other")
check("...and what is true only now comes before what always is, however near", know(r.voices[0]) == [FLOOD], know(r.voices[0]))
RIVER["flood"] = False
stranger = ferryman(known=False)
seat(stranger)
r = say(stranger, "Is the crossing safe today?", {"speech": "It is. No horses, though."}, SAFE)
check("...one who was not given his name has him by his look, and told as someone he never met", last(r.voices[0]).startswith("WHO: The man with the wet rope, a man,")
      and " He has not met you before." in who_of(r.voices[0]) and "The man with the wet rope dips the brush" in r.shown, (who_of(r.voices[0]), r.shown))
seat(stranger)
r = say(stranger, "What do you do here?", {"speech": "I take people over."}, '"Joss Tern. I take people over." Joss hangs the rope on its peg.')
check("...and has it from what he says himself, though the plain answer did not give it", r.seen.name_known and r.label == "Joss Tern", (r.label, r.seen.name_known))
bare = {**OWN, "id": "bare_1055", "own": None}
written((OWN, his), (bare, his))
other = met(authored.make(bare, ws.world).model_copy(update={"location": PLACE}), ws.acting, ws)
seat(other)
r = say(other, "Is the crossing safe today?", {"speech": "It is. No horses, though."})
check("...one written in data with no voice of their own answers as before", not r.voices and "heard_as" not in r.replies[0].fields and r.shown == "It is. No horses, though.", r.shown)
written((OWN, his))

# ---------------------------------------------------------------- 2. the talk so far
CAST = unasked.Moment("cast", "The rope has come off the post, and the boat is moving.", tells=(unasked.Tell("you are to take the rope", ("rope",), "Take the rope."),))
ROPE = '"The rope. Take the rope." Joss has one foot on the landing.'
joss = ferryman()
seat(joss)
remark(joss, CAST, ROPE)
r = say(joss, "What did you mean?", {"speech": "The boat was going."}, '"The boat was off without you." Joss ties the rope with two turns.')
check("2. what he said unasked a moment ago is an earlier turn, whole, with nobody having spoken to him", turns(r.voices[0])[-1] == (FIRST, ROPE), turns(r.voices[0])[-1])
MORE = ['"Two turns, then under." Joss holds the end up.', '"My father\'s knot." Joss lets the end drop.', '"He drowned dry, in his bed." Joss picks at the tar.']
for line, passage in zip(("How do you tie it?", "Who showed you that?", "Is he still about?"), MORE):
    r = say(joss, line, {"speech": "Like so."}, passage)
check("...then what was said to him and what he answered, in order, no more than the table has", [b for _, b in turns(r.voices[0])[len(SAMPLES):]]
      == [ROPE, '"The boat was off without you." Joss ties the rope with two turns.', *MORE[:2]] and turns(r.voices[0])[-1][0] == 'You say: "Who showed you that?"' and V["turns"] == 4,
      turns(r.voices[0])[len(SAMPLES):])
r = remark(joss, CAST, '"That rope again. Take it." Joss leans on the post.')
check("...and what he says unasked in the talk has the same before it", [a for a, _ in turns(r.voices[0])[len(SAMPLES):]] == [f'You say: "{x}"' for x in
      ("What did you mean?", "How do you tie it?", "Who showed you that?", "Is he still about?")] and turns(r.voices[0])[-1][1] == MORE[-1], turns(r.voices[0])[len(SAMPLES):])

# ---------------------------------------------------------------- 3. what the game decided keeps its words; what he decides is told
fact = next(f for f in sorted(ws.world.facts_known_by({"everyone"}), key=lambda f: f.id) if len(f.text) > 60 and '"' not in f.text)
FACT = " ".join(fact.text.split())
DONE = "Joss hangs the rope on its peg."
for what, line, draft, kind, wants, gives, shown in (
        ("a refusal", "Take me over tonight.", {"speech": "No. I won't take you over tonight.", "intent": "refuse"}, "other", "Answer it. He says no to it.", [],
         '"Not at night. I like the boat the way up it is." Joss hangs the rope on its peg.'),
        ("a fact of the world", fact.text, {"speech": FACT, "intent": "share", "reveals": [fact.id]}, "asks_them", "Answer it.", [FACT],
         '"There\'s worse out there than water." Joss leans on the pole.'),
        ("what he keeps to himself", "What is under the seat?", {"speech": "Never you mind.", "intent": "withhold"}, "asks_them",
         "Answer it. He does not mean to tell you, and he does not hide that.", [], '"A seat goes over it. That\'s what a seat is for." Joss sits down.')):
    joss = ferryman()
    seat(joss)
    r = say(joss, line, draft, shown, kind=kind)
    v = r.voices[0]
    check(f"3. {what} is told in words found again: what it is for says what was decided, and what he knows holds what it is made of", len(r.voices) == 1 and r.shown == shown
          and part(v, "FOR", "SHAPE") == wants and know(v)[:len(gives)] == gives and draft["speech"] not in part(v, "FOR", "SHAPE") and [x["words"] for x in r.rows] == ["free"], (last(v), r.shown))
CASES = [("work offered", "Is there any work?", {"speech": "I'll pay you 20 copper to tar the boat, an hour of it.", "offers_work": {"task": "tar the boat", "pay": 20, "minutes": 60}}, "asks_them"),
         ("a thing asked of them", "What is wrong?", {"speech": "Bring me a new plank from the mill.", "offers_quest": {"kind": "gather", "what": "a new plank"}}, "asks_them")]
for what, line, draft, kind in CASES:
    joss = ferryman()
    seat(joss)
    kept = f'"{draft["speech"]}" {DONE}'
    r = say(joss, line, draft, f'"Something else altogether." {DONE}', kept, kind=kind)
    v = r.voices[0]
    check(f"...{what} is not put in other words: they are given, asked for once more, and shown letter for letter", len(r.voices) == 2 and r.shown == kept
          and draft["speech"] in part(v, "MUST SAY", "FOR") and part(v, "KNOW", "MUST SAY") == V["nothing"] and [x["words"] for x in r.rows] == ["kept"], (len(r.voices), r.shown, last(v)))
    check("...after his own exchanges, each with its words given, and in his own `who`", sorted(b for _, b in turns(v)) == sorted(SAMPLES) and turns(v)[-1][1] == SAMPLES[0]
          and all(f": {voiced.words(b)}\nFOR: {V['kept_for']}" in a for a, b in turns(v)) and last(v).startswith(f"WHO: {WHO} "), turns(v))
seat(joss)
r = say(joss, CASES[0][1], CASES[0][2], f'"Not tonight." {DONE}', f'"Not tonight, no." {DONE}')
check("...said otherwise twice, the decided words are shown as they are", len(r.voices) == 2 and (r.how, r.shown) == ("says", CASES[0][2]["speech"]), (len(r.voices), r.how, r.shown))

# ---------------------------------------------------------------- 4. no answer
for what, line, draft, kind in (("found again", "Is the crossing safe today?", {"speech": "It is. No horses, though.", "gesture": "nods"}, "asks_them"), (CASES[0])):
    seat(joss)
    FAIL[:] = [True] * 4
    r = say(joss, line, draft, kind=kind)
    FAIL.clear()
    check(f"4. no answer from the second call ({what}): the reply's own words are shown, plain, and kept", (r.how, r.shown) == ("says", draft["speech"]) and r.npc.said[-1] == draft["speech"]
          and [x["ended"] for x in r.rows] == ["draft"], (r.how, r.shown, r.rows))

# ---------------------------------------------------------------- 5. what the first call is told
seat(joss)
r = say(joss, "Is the crossing safe today?", {"speech": "It is. No horses, though."}, SAFE)
also = last(r.replies[0]).split("RIGHT NOW YOU ALSO KNOW:\n", 1)[-1]
check("5. the first call, which is told that it is him, is told who \"he\" is, ahead of where he stands with them and of what he may answer from, each of that by its id, to pick from",
      also.startswith('  - In these, "he" is you, and "you" is the stranger:\n    - He has met you.\n'
                      f'  - {prompts.PICKED} In these, "he" is you, and "you" is the stranger:\n    - [dry] {DRY}\n    - [plank] {PLANK}\n  - '), also[:500])      # (f1124) the nearer by every word of it first
check("...and nothing of how he talks: his words are found after", not any(x in whole(r.replies[0]) for x in ("Boat's always full", "Plain and slow", "HOW YOU SOUND")))
check("...it reads the line it answers, as for a townsperson", list(r.replies[0].fields)[:2] == ["heard_as", "need"])

# ---------------------------------------------------------------- 6. a townsperson beside him: as they were
MILL = '"Oh. Sit down, then." Odile pulls the stool out from the wall with her foot.'


def of_a_baker(name, *people):
    """What a line said to a plain baker asks for, the ferryman beside her, in a campaign of its own with `people` written in data."""
    authored.written = lambda: list(people)
    made[0] = 0
    g_ = simlib.campaign(name, seed=61055, location=PLACE, minutes=2 * 1440 + 60)
    g_.scene.enter(PLACE)
    simlib.notes_seen(g_.scene)
    odile = baker("Odile Marsh", g_.scene)
    seat(odile, ferryman(g_.scene), w=g_.scene)
    r = say(odile, "I have walked since dawn.", {"speech": "Oh. Sit down, then."}, MILL, kind="trouble", w=g_.scene)
    g_.close()
    return [m["content"] for x in (r.replies[0], r.voices[0]) for m in x.messages], r.replies[0].fields


(told, fields), before = of_a_baker("own_voice_1055_a", *_written(), (OWN, his)), of_a_baker("own_voice_1055_b")
written((OWN, his))
check("6. a townsperson's two requests are the same, letter for letter, whoever is written in data", (told, fields) == before, [(x, y) for x, y in zip(told, before[0]) if x != y][:1])
told = "\n".join(told)
check("...they are given nobody's rows, no plain answer, and no place for an answer to a question never asked", not any(x in told for x in ("is the stranger:", PLAINLY, "WHAT YOU HAVE ASKED THEM", *SAMPLES))
      and "they_answered" not in fields and sum(x["passage"] in told for x in V["samples"]) >= V["other_samples"], told[-900:])
free = NS(shown=[MILL], said="x", talk=[("", "Watch the step."), ("Day.", "Oh. Sit down, then.")])
check("...and a line of theirs that answered nobody stays out of what comes before a reply", voiced.turns_of("other", free, False, random.Random(1))[-1] == ('You say: "Day."', MILL)
      and voiced.turns_of("other", free, False, random.Random(1))[-2][1] in {s["passage"] for s in V["samples"]})

# ---------------------------------------------------------------- 7. a question of his, and its answer
ASKS = unasked.Moment("fare", "You have come down to the landing.", asks=unasked.Asks("where", "where you want to be by dark", "where they want to be by dark", "Where do you want to be by dark?"))
WHERE = 'Joss counts the steps with his eyes. "Where do you want to be by dark?"'
OPEN = {"id": "where", "what": ASKS.asks.what, "keeps": ASKS.asks.keeps}
MILLS = '"The mill. That\'s a wet mile." Joss looks at the sky.'
joss = ferryman()
seat(joss)
r = remark(joss, ASKS, WHERE)
check("7. what he asked of a character is kept open on their record, with the hour", r.seen.asked == {**OPEN, "minute": ws.minutes} and r.seen.answers == {} and "fare" in r.seen.told, r.seen)
r = say(joss, "The mill, I hope.", {"speech": "That's a wet mile.", "they_answered": "the mill"}, MILLS, kind="other")
f = r.replies[0].fields
check("...only then does the reply's contract have a place for what the line answers, held to a length, under the same name", f.get("they_answered", {}).get("maxLength") == U["answer_chars"]
      and r.replies[0].title == "NPCReply" and "they_promised" not in f, f)
check("...and it is told what he asked and what an answer to it tells", ASKS.asks.what in last(r.replies[0]).split("THEY SAY")[-1] and ASKS.asks.keeps in last(r.replies[0]).split("THEY SAY")[-1],
      last(r.replies[0])[-700:])
check("...answered, the answer is kept as they said it, by the question, with the hour, and the question is closed", r.seen.answers == {"where": {"words": "the mill", "minute": CLOCK}} and r.seen.asked == {},
      (r.seen.asked, r.seen.answers))
check("...and the second writer that it answers what he asked, to be taken up", part(r.voices[0], "FOR", "SHAPE") == "Answer it. " + entities.gendered(U["takes_up"].format(asked=ASKS.asks.what), "he"), part(r.voices[0], "FOR", "SHAPE"))
r = say(joss, "Is it far, the mill?", {"speech": "A wet mile.", "they_answered": "the mill"}, '"I said. A wet mile." Joss coils the rope.')
check("...which nothing is told of once it is closed", part(r.voices[0], "FOR", "SHAPE") == "Answer it.", part(r.voices[0], "FOR", "SHAPE"))
check("...closed, no answer is asked for", "they_answered" not in r.replies[0].fields and ASKS.asks.keeps not in last(r.replies[0]) and r.seen.answers["where"]["words"] == "the mill", list(r.replies[0].fields))
for what, passage, minutes, line, answer, wants in (
        ("a line that does not answer it leaves it open", WHERE, 1, "What a wet day.", "", (True, True)),
        ("what nobody said is no answer to keep", WHERE, 1, "What a wet day.", "They did not answer the question.", (True, True)),
        ("nor is the word for having none, said or not", WHERE, 1, "None of your business.", "none", (True, True)),
        ("it is open for its hour", WHERE, U["open_minutes"], "What a wet day.", "", (True, True)),
        ("...and past it nothing is asked for, or kept", WHERE, U["open_minutes"] + 1, "The mill.", "the mill", (False, True)),
        ("a question his words left out was never asked", '"Down you come." Joss looks at your boots.', 1, "The mill.", "the mill", (False, False))):
    joss = ferryman()
    seat(joss)
    remark(joss, ASKS, passage, passage + " He waits.")
    store.meta.minutes += minutes
    r = say(joss, line, {"speech": "It is.", "they_answered": answer}, '"Wet, yes." Joss wrings his cuff.', kind="other")
    check(f"...{what}", ("they_answered" in r.replies[0].fields, bool(r.seen.asked)) == wants and r.seen.answers == {}, (list(r.replies[0].fields), r.seen.asked, r.seen.answers))
joss = ferryman()
seat(joss)
remark(joss, ASKS, WHERE)
say(joss, "The mill, I hope.", {"speech": "It is."}, '"Wet." Joss wrings his cuff.', kind="other")
r = say(joss, "What a wet day.", {"speech": "It is.", "they_answered": "the mill"}, '"I have seen wetter." Joss looks up.', kind="other")
check("...an answer the reply reads a line late, in what they said before in this talk, is kept", r.seen.answers["where"]["words"] == "the mill" and r.seen.asked == {},
      (r.seen.asked, r.seen.answers))
check("...and the second writer is not told that this line gives it", ASKS.asks.what not in part(r.voices[0], "FOR", "SHAPE"), part(r.voices[0], "FOR", "SHAPE"))
joss = ferryman(answers={"where": {"words": "the mill", "minute": 5}}, asked={**OPEN, "minute": CLOCK})
seat(joss)
AGAIN = unasked.Moment("again", "You have come back.", asks=unasked.Asks("hat", "what you did with your hat", "what they did with their hat"))
r = remark(joss, AGAIN, '"What did you do with your hat?" Joss points at your head.')
check("...a new question takes the place of the one before it, and an older answer stays", r.seen.asked["id"] == "hat" and r.seen.answers["where"]["words"] == "the mill", (r.seen.asked, r.seen.answers))
r = say(joss, "I ate it.", {"speech": "Did you.", "they_answered": "ate it"}, '"Did you now." Joss folds the wet rope.', kind="other")
check("...each answered on its own", {k: a["words"] for k, a in r.seen.answers.items()} == {"where": "the mill", "hat": "ate it"}, r.seen.answers)
remark(joss, ASKS, WHERE)
r = say(joss, "Home, by dark.", {"speech": "Home, then.", "they_answered": "home"}, '"Home it is." Joss lifts the lamp.', kind="other")
check("...and the same one answered again has the newer answer", r.seen.answers["where"]["words"] == "home", r.seen.answers)
joss = ferryman()
seat(joss)
remark(joss, ASKS, WHERE)
r = say(joss, "", {"speech": "Mind the step.", "they_answered": "the mill"}, typed="*I point at the mill.*", plan=[{"kind": "talk", "target": joss.id, "speech": ""}])
check("...a deed with no word said answers nothing", r.replies and "they_answered" not in r.replies[0].fields and r.seen.asked and r.seen.answers == {}, (r.replies and list(r.replies[0].fields), r.seen))
npc, answer = store.load_npc(joss.id), contracts.NPCAnswer(to=ws.acting, they_answered="the mill")
try:
    with ws.operation("test", "an answer in an operation that does not stand"):
        life.apply_answer(npc, store, answer, ws.acting, "The mill.", "small_talk", False, "Ah.")
        store.save_npc(npc)
        raise RuntimeError("the test's fault")
except RuntimeError:
    pass
back = regard.of(store.load_npc(joss.id), ws.acting)
check("...an operation that does not stand keeps no answer, and the question stays open", back.answers == {} and back.asked["id"] == "where", back)
row = Regard(met=True).model_dump()
check("...and a saved row with neither is as it always was", "asked" not in row and "answers" not in row, row)
many = contracts.many_reply(["a", "b"]).model_json_schema()
check("...a reply to two at once is not asked for one", "they_answered" not in str(many))

# ---------------------------------------------------------------- 8. two characters
c1, c2 = simlib.two_characters(ws)
ws.characters = lambda: [c1, c2]
simlib.stood_beside(ws, c2.id)
joss = ferryman()
seat(joss)
remark(joss, ASKS, WHERE, of=c2.id)
mine, theirs = (regard.of(store.load_npc(joss.id), c.id) for c in (c1, c2))
check("8. a question asked of the second character is open to them alone", theirs.asked["id"] == "where" and mine.asked == {}, (mine.asked, theirs.asked))
request = lambda who, line="The mill.": life.reply_request(ws.present[0], store, ws.world, ws.catalog, **ws.talk_request(ws.present[0], who, line, convo=[], stance="", said=line).args)
fields = lambda who: request(who).contract.model_json_schema()["properties"]
check("...an answer is asked for of them and never of the first", "they_answered" in fields(c2.id) and "they_answered" not in fields(c1.id), (list(fields(c1.id)), list(fields(c2.id))))
r = say(joss, "The mill.", {"speech": "It's a wet mile.", "they_answered": "the mill"}, MILLS, kind="other")
kept = regard.of(r.npc, c2.id)
check("...nor kept from the first, who said it", r.seen.answers == {} and kept.answers == {} and kept.asked["id"] == "where", (r.seen.answers, kept))
joss = ferryman()
seat(joss)
remark(joss, ASKS, WHERE, of=c1.id, also=[c2.id])
r = say(joss, "The mill.", {"speech": "It's a wet mile.", "they_answered": "the mill"}, MILLS, kind="other")
kept = regard.of(r.npc, c2.id)
check("...asked of both at once, each answers for themselves", r.seen.asked == {} and r.seen.answers["where"]["words"] == "the mill" and kept.asked["id"] == "where" and kept.answers == {}, (r.seen, kept))
theirs = regard.own(joss, c2.id)
theirs.met, theirs.knows_as = True, "Second"
store.save_npc(joss)
seat(joss)
talks = {c.id: ws.talk_request(ws.present[0], c.id, "Is the crossing safe today?", convo=[], stance="", said="Is the crossing safe today?") for c in (c1, c2)}
scoped = dict(answer_only=False, private=None, page_review=None, seller_publication=None, decision=None)
voices = {who: ws.voice_for(ws.present[0], who, t, "Is the crossing safe today?", **scoped) for who, t in talks.items()}
check("...and he stands with each as he does", (voices[c2.id].stands, voices[c1.id].stands) == ("He has met you, and calls you Second.", "He has met you.")
      and "calls you Second" in str(talks[c2.id].args["extra"]) and "calls you Second" not in str(talks[c1.id].args["extra"]), [v.stands for v in voices.values()])
del ws.player_of, ws.characters
me, hood = ws.player, items.make("warded_hood", "common", 1)
me.character.passives.append(Passive(id="m", name="M", description="d", tier="light", mechanic=public_identity.KEY))
me.character.inventory.append(hood)
equipment.equip(me.character, hood)
public_identity.bind(me, ws.acting, hood, "Grey Heron")
face = public_identity.visible_ref(me, ws.acting)
joss = ferryman(asked={**OPEN, "minute": CLOCK})
seat(joss)
r = say(joss, "The mill.", {"speech": "Is it.", "they_answered": "the mill"}, '"The mill, is it." Joss bails the boat.', kind="other")
check("...one behind a mask is nobody he has met, and what he asked the one under it is not open to them", face != ws.acting and "He has not met you before." in who_of(r.voices[0])
      and "they_answered" not in r.replies[0].fields and r.seen.asked["id"] == "where" and r.seen.answers == {}, (who_of(r.voices[0]), r.seen))
remark(joss, ASKS, WHERE)
r = say(joss, "The mill.", {"speech": "Is it.", "they_answered": "the mill"}, '"The mill, is it." Joss wipes the bench.', kind="other")
masked = regard.of(r.npc, face)
check("...asked of the mask, the answer is kept with that face alone", masked.asked == {} and masked.answers["where"]["words"] == "the mill" and r.seen.asked["id"] == "where" and r.seen.answers == {},
      (masked, r.seen))
g.close()

# ---------------------------------------------------------------- 9. beside a fight
FINE = ["I won't fight your wolves for you.", "This one's yours. I step in if you're dying.", "I'll take that as a yes.", "I'll hold the door.", "I'll tell him you said so.", "I'll fetch the watch.",
        "Get behind the counter!", "Take the closest one first.", "You've got it. Stay on that one.", "Come away from there!", "Hit it again, it's limping!", "Don't follow me about.",
        "I'd take the left one first.", "I took one like that in the leg once.", "Let me think.", "That one's limping.", "I'll stay out of your way.", "I've got a bad feeling about the big one.",
        "I'll get you a drink after.", "Don't let it get behind you.", "Is that one yours?", "I'll say it once more: guard!", "I'm not coming out there.", "I'll get him some water.", "I'll take him home, after.",
        "I'll take the left road home.", "Stay on its left side.", "Keep to the wall.", "I won't let you pay for that.", "I'll catch my breath."]
ACTS = {"strikes": ["I've got this one.", "I'll take the one on the left.", "I'll hold them off, you run!", "Leave him to me.", "That one's mine.", "Let me at him!",
                    "We'll fight them together.", "I'll draw it off.", "I'm going to keep them busy.", "I will deal with it.", "I'm coming!", "Stay there, I've got 'em.",
                    "You take the right, I'll take the left!", "I'll get its attention."],
        "shields": ["I'll cover you.", "Get behind me!", "I've got you.", "I've got your back.", "I won't let them touch you.", "I'll keep it off you.", "I'll catch you.",
                    "Stay on my left side.", "I'll step in if it turns on you.", "I won't let you fall."],
        "tends": ["Hold still, I'll bind that arm.", "Let me see to that leg.", "I'll patch you up."],
        "leads": ["Come with me, quick.", "Follow me!", "I'll get you out of here."]}
over = reply_rules.oversteps
for act, lines in ACTS.items():
    check(f"9. one who only stands by a fight does not say that they will act in it ({act})", all(over(x, "only_speak") for x in lines), [x for x in lines if not over(x, "only_speak")])
check("...the words that say it are named to them", '"I\'ll take the one"' in over("Go! I’ll take the one on the left.", "only_speak"), over("Go! I’ll take the one on the left.", "only_speak"))
check("...one who holds the floor may say what the game has them do: they catch a blow", not any(over(x, "floor") for x in ACTS["shields"] + ACTS["tends"])
      and all(over(x, "floor") for x in ACTS["strikes"] + ACTS["leads"]), [x for x in ACTS["strikes"] + ACTS["leads"] if not over(x, "floor")])
check("...anything else said there is no fault, and nothing said out of one is", not any(over(x, p) for x in FINE for p in ("only_speak", "floor"))
      and not any(over(x) for a in ACTS.values() for x in a), [x for x in FINE if over(x, "only_speak") or over(x, "floor")])
BOAR = ("only_speak", "boar", "boars")
check("...one they fight is named as they would name it, and the creature is the fight's own", all(over(x, *BOAR) and not over(x, "only_speak") for x in ("I'll take the boar!", "The big boar's mine.", "I've got the boars."))
      and not any(over(x, *BOAR) for x in ("That boar's limping.", "Mind the boar!", "I'll take the stairs!")), over("I'll take the boar!", *BOAR))


def fight(name):
    """A fight of the test's own that nobody here is in but the character."""
    from engine import battlefield_builder as bb
    from scenes import combat_scene as cs
    from services.fight import FightSpec
    g_ = simlib.campaign(name, seed=1055, location="guild_house")
    w = g_.scene
    w.enter("guild_house")
    simlib.notes_seen(w)
    wolf = w.world.bestiary["wolf"]
    foes = [combat.fighter_from_creature(wolf, 1, "normal", f"e{i}", f"wolf {i}", "near") for i in (1, 2)]
    for e in foes:
        e.hp = e.max_hp = 600
        e.behaviors["fearless"] = 1
    f_, _ = cs.service_of(w, random.Random(7)).begin(FightSpec(creature=wolf, enemies=foes, battlefield=bb.duel_ground(), place="the test ground"))
    w.combat = cs.CombatScene(w, f_, wolf.name)
    w.store.save_combat(w.combat.to_json())
    return g_, w


g, w = fight("own_voice_1055_fight")
ONLY = unasked.standing_by("only_speak", "male")
joss, odile = ferryman(w), baker("Odile Marsh", w)
w.present, w.residents = [joss, odile], [joss, odile]
shout = lambda words, draft, *passages, npc=joss, **k: say(npc, words, draft, *passages, w=w, typed=f"{npc.name.split()[0]}, {words}", **k)
LIMPS = {"speech": "It's limping. Go for the leg.", "gesture": "picks up a stool"}
BESIDE.clear()
r = shout("what do you see?", LIMPS, '"The leg. Go for the leg!" Joss swings the stool at the first wolf.')
check("9b. beside a fight he answers in his voice, in words alone, and what he would do in it is not shown", len(r.voices) == 1 and (r.how, r.shown, r.beside) == ("passage", '"The leg. Go for the leg!"', "")
      and last(r.voices[0]).split("SHAPE: ")[-1].startswith(U["words"] + "\n\nYou say: "), (len(r.voices), r.how, r.shown, r.voices and last(r.voices[0])))
check("...told that he only speaks in it", know(r.voices[0]) == [ONLY], know(r.voices[0]))
check("...and what he knows is asked for with the fight at hand, and the fighter in it that the one he answers is", BESIDE and all(b == (w.combat.fight, w.combat.fight.player) for b in BESIDE), BESIDE)
TAR = {"speech": "I'll pay you 20 copper to tar the boat, after.", "gesture": "shakes his head", "offers_work": {"task": "tar the boat", "pay": 20, "minutes": 60}}
r = shout("is there work here?", TAR)
check("...a reply that keeps its words is shown in them and no more: there is nothing to be done beside them, and nothing is asked for", not r.voices and (r.how, r.shown, r.beside) == ("passage", f'"{TAR["speech"]}"', ""),
      (len(r.voices), r.how, r.shown, r.beside))
FAIL[:] = [True] * 4
r = shout("what do you see?", LIMPS)
FAIL.clear()
check("...and so are the reply's words when no second call answers", (r.how, r.shown, r.beside) == ("passage", f'"{LIMPS["speech"]}"', ""), (r.how, r.shown, r.beside))
MINE = '"The left wolf\'s mine!"'
r = shout("what do you see?", LIMPS, MINE, '"The left one limps!"')
check("...words of his that say he will fight are sent back once, saying which", len(r.replies) == 1 and len(r.voices) == 2 and "The left wolf's mine" in last(r.voices[1]) and r.shown == '"The left one limps!"',
      (len(r.voices), last(r.voices[-1]), r.shown))
r = shout("what do you see?", LIMPS, MINE, '"I\'ve got that big brute!"')
check("...and said again, the second stands", len(r.voices) == 2 and r.shown == '"I\'ve got that big brute!"', (len(r.voices), r.shown))
BOLD, STAY = {"speech": "I'll take the left one.", "intent": "help"}, {"speech": "Keep your feet under you.", "intent": "refuse"}
r = shout("help me!", [BOLD, STAY], '"Feet under you first!"', kind="other")
check("...a reply that decides to is sent back once too, and he answers by what comes back", len(r.replies) == 2 and "I'll take the left one" in whole(r.replies[1]) and whole(r.replies[1]).startswith(whole(r.replies[0])[:400])
      and part(r.voices[0], "FOR", "SHAPE") == "Answer it. He says no to it." and r.shown == '"Feet under you first!"', (len(r.replies), r.shown))
r = shout("do something!", BOLD, '"You have a leg to stand on. Use it!"', kind="other")
check("...where he brings up nothing of his own", know(r.voices[0]) == [ONLY], know(r.voices[0]))
check("...once, and no more", len(r.replies) == 2 and r.shown == '"You have a leg to stand on. Use it!"', (len(r.replies), r.shown))
WOLF = unasked.Moment("wolf", "A wolf has come at the counter.", tells=(unasked.Tell("what he saw it do"),))
r = remark(joss, WOLF, '"It came over the counter. I\'ll hold it off!"', '"It came straight over the counter!"', w=w)
check("...what he says unasked there is held to the same", len(r.voices) == 2 and "I'll hold it off" in last(r.voices[1]) and r.shown == '"It came straight over the counter!"' and know(r.voices[0]) == [ONLY],
      (len(r.voices), r.shown))
r = remark(odile, WOLF, '"It came over the counter. I\'ll hold it off!"', '"It came straight over the counter!"', w=w)
check("...and so is anyone's", len(r.voices) == 2 and r.shown == '"It came straight over the counter!"', (len(r.voices), r.shown))
r = shout("what do you see?", [{"speech": "I'll take the left one."}, {"speech": "It's limping."}], npc=odile)
check("9c. a townsperson there answers as before, with no second writer, and is held to the same", not r.voices and "heard_as" not in r.replies[0].fields and len(r.replies) == 2 and r.shown == "It's limping.",
      (len(r.voices), len(r.replies), r.shown))
def cried(*people):
    """What the fight's reader is told of whoever stands by it, when the character calls out to nobody by name."""
    w.present, n = list(people), len(ASKED)
    with contextlib.suppress(LLMError):                       # the stand-in reads no fight: what it was asked is what counts here
        w.combat.interpret("What do I do?!")
    return next(x.messages[-1]["content"] for x in ASKED[n:] if x.title == "CombatIntent")


check("(what only asks tells nobody that they are clear)", all(unasked.all_questions(x) for x in ("What do I do?", "Maren! What do I do?", "Can you kill it? What are you waiting for?"))
      and not any(unasked.all_questions(x) for x in ("I'm clear!", "I'm clear! Can you hit it now?", "Go!", "Kill it already!", "Now!")))
check("9d. a cry to nobody by name is for the one person who stands by, and the fight's reader is told so", f"{joss.id}: {joss.label(w.acting)}{combat_prompts.HEARS}" in cried(joss))
check("...with two of them, or none, it is told no such thing", not any(combat_prompts.HEARS in cried(*x) for x in ((joss, odile), ())))
w.player.prisoners[odile.id] = {"escort": True, "deal": False, "asked": 0}
check("...a captive is not cried to: with nobody else there it is for nobody, and beside one who is free it is for that one", combat_prompts.HEARS not in cried(odile)
      and f"{joss.id}: {joss.label(w.acting)}{combat_prompts.HEARS}" in cried(joss, odile), (cried(odile)[-400:], cried(joss, odile)[-400:]))
del w.player.prisoners[odile.id]
w.present = [joss, odile]
w.combat.fight.mentor, w.combat.fight.floor_holder = True, joss.id
w.store.save_combat(w.combat.to_json())
r = shout("I can't take another!", {"speech": "I've got you. Hit it!"}, '"I\'ve got you. Hit it!"', kind="other")
check("...one the game has catch a blow may say so, and is told that he does", len(r.replies) == 1 and len(r.voices) == 1 and r.shown == '"I\'ve got you. Hit it!"'
      and unasked.standing_by("floor", "male") in know(r.voices[0]), (len(r.replies), len(r.voices), r.shown))
g.close()

# ---------------------------------------------------------------- 9e. whom a line is for, and a parting
g = simlib.campaign("own_voice_1055_part", seed=1055, location="guild_house")
w = g.scene
w.enter("guild_house")
simlib.notes_seen(w)
joss, odile = ferryman(w), baker("Odile Marsh", w)
seat(joss, odile, w=w)


def spoke_last():
    """Whom the reader is told the character last spoke to, on a line said back in the room with no talk going."""
    w.partner = w.last_spoken = None
    n = len(ASKED)
    w.interpret("Did he write back?")
    return re.search(r"LAST SPOKE TO: (.*)", next(x.messages[-1]["content"] for x in ASKED[n:] if x.title == "ActionPlan"))[1]


def talked(**at):
    for p in w.present:
        regard.own(p, w.acting).last_talk_at = at.get(p.name.split()[0].lower(), -1)


talked()
check("9e. back in a room, the reader is told of nobody the character last spoke to when they have talked with none there", spoke_last() == "no one", spoke_last())
talked(joss=300, odile=200)
check("...else of the one there they last talked with, however long ago", spoke_last() == joss.id, spoke_last())
talked(joss=300, odile=400)
check("...whoever that is", spoke_last() == odile.id, spoke_last())
w._hire_last = ("Tobin Ashby", w.store.meta.turn - 2)
check("...but not when a hire has spoken since, however many lines ago", spoke_last() == "no one", spoke_last())
w.enter("trading_square")
w.enter("guild_house")
seat(joss, odile, w=w)
talked(joss=300, odile=200)
check("...and that is over in another place: come back, it is the one there they last talked with", spoke_last() == joss.id, spoke_last())
with w.operation("test", "he goes along"):
    along.begin(w.store, w.world, w.store.load_npc(joss.id), w.acting, ["parth"], "guild_house", w.minutes)
check("...one who goes along with them is no one of the room's", spoke_last() == odile.id, spoke_last())
with w.operation("test", "he goes his way"):
    along.end(w.store, w.world, w.store.load_entity(along.ref_of(joss.id)), w.minutes)
talked(joss=300, odile=400)
w.partner = w.last_spoken = None
r = say(odile, "Is it far?", {"speech": "Over the bridge."}, w=w, plan=[{"kind": "talk", "speech": "Is it far?"}])
check("...and a line the reader finds nobody named in is said to them", len(r.replies) == 1 and w.partner is not None and w.partner.id == odile.id, (len(r.replies), w.partner and w.partner.id))
r = say(joss, "None of your business.", {"speech": "As you like."}, '"None of your business. Fine." Joss lets the rope go slack.', '"It\'s a small boat. I\'ll know by the bend." Joss lets the rope go slack.', w=w, kind="other")
check("...one who gives your own words back to you is asked again, once, and told so", len(r.voices) == 2 and U["echoed"] in last(r.voices[1]) and "I'll know by the bend" in r.shown, (len(r.voices), r.shown))
check("...and a word or two of them in an answer is no echo", not any(unasked.echoes(a, f'"{b}"') for a, b in (("A hat. A really stupid hat.", "A stupid hat is a good start."), ("Is it far across?", "Far enough."), ("Nothing.", "Nothing. He'll believe that."))))
r = say(joss, "Good night to you, Joss.", {"speech": "Good night to you."}, '"Good night to you too." Joss lifts a hand to his hat.', w=w, kind="leaving")
check("...and a good night is wished back, asked for once", len(r.voices) == 1 and "Good night to you too." in r.shown, (len(r.voices), r.shown))
AWAY = lambda npc, words: [{"kind": "leave_conversation", "target": npc.id, "speech": words}]
say(joss, "Is it far?", {"speech": "Far enough."}, '"Far enough." Joss coils the rope.', w=w)
r = say(joss, "Goodbye, Joss.", {"speech": "Mind the step."}, '"Mind the step. The dry one\'s a lie." Joss lifts the rope off the post.', w=w, typed="Goodbye, Joss.", plan=AWAY(joss, "Goodbye, Joss."))
check("...one with a voice of their own answers a goodbye in it, and the talk is over", len(r.replies) == 1 and len(r.voices) == 1 and "The dry one's a lie" in r.shown and w.partner is None, (len(r.replies), len(r.voices), r.shown, w.partner))
say(joss, "Is it far?", {"speech": "Far enough."}, '"Far enough." Joss coils the rope.', w=w)
r = say(joss, "Leave me alone.", {"speech": "Suit yourself."}, '"Suit yourself." Joss goes back to his plank.', w=w, typed="Leave me alone.", kind="other",
        plan=[{"kind": "talk", "target": joss.id, "speech": "Leave me alone."}, {"kind": "leave_conversation"}])
check("...and hears it when he is told to leave them alone", len(r.replies) == 1 and "Suit yourself" in r.shown and "Leave me alone" in last(r.voices[0]), (len(r.replies), r.shown))
say(odile, "Is the bread fresh?", {"speech": "This morning's."}, w=w)
r = say(odile, "Goodbye, Odile.", {"speech": "Mind the step."}, w=w, typed="Goodbye, Odile.", plan=AWAY(odile, "Goodbye, Odile."))
check("...a townsperson's is a word in parting, as it was, and no reply is asked for", not r.replies and w.partner is None, (len(r.replies), r.shown))
with w.operation("test", "a contract is held"):
    w.player.quests = [mentor.make_contract(w.minutes)]
    w.to_pack(inventory.make_good("wolf_meat", 2))
    w.store.save_player(w.player)


def given(npc, *passages):
    """A piece of meat given to this person, the one there, and what they say to it."""
    seat(npc, w=w)
    stub.gift_addressee = npc.name
    return say(npc, "", {"speech": "That's kind."}, *passages, w=w, kind="other", typed=f"I give {npc.name} some wolf meat.", plan=[{"kind": "give", "target": npc.id, "item": "wolf meat"}])


r = given(joss, '"I had the boat down as the last thing that would feed me today." Joss folds it into his coat.')
check("...a thing given to him while they hold a contract he answers in his own voice too", len(r.voices) == 1 and "would feed me today" in r.shown, (len(r.replies), len(r.voices), r.shown))
r = given(odile)
check("...and a townsperson as before", len(r.replies) == 1 and not r.voices and "That's kind." in r.shown, (len(r.replies), len(r.voices), r.shown))
g.close()

# ---------------------------------------------------------------- 10. Maren
M = mentor.M
g = simlib.campaign("own_voice_1055_her", seed=1055, location="guild_house", minutes=2 * 1440 + 240, never_mentor=False)
ws, store = g.scene, g.store
ws.open_world()
simlib.notes_seen(ws)
ws.enter("guild_house")
HERS = [e["passage"] for e in M["npc"]["own"]["exchanges"]]
PASSAGES[:] = ['"I took you for one of mine. They\'re late, and I look up whenever that door goes. Maren Holt. See the clerk there, if it\'s work." She lowers the hand.']
stub.plan = [{"kind": "look"}]
ws.play("I look around the hall.")
stub.plan = None
check("(10. she has come over, and given her name)", mentor.stage(ws.player) == "met" and any(p.id == "maren" for p in ws.present) and regard.of(store.load_npc("maren"), ws.acting).name_known)
her = store.load_npc("maren")
r = say(her, "Who are you waiting for in Parth?", {"speech": "My party. They're days late.", "reveals": ["K1"]}, '"Two people and a map. They\'re days late." Maren looks round at the door.', w=ws)
K, S = {k["id"]: k for k in M["npc"]["knows"]}, M["stands"]
v = r.voices[0]
check("10. Maren answers in her own voice: after her own exchanges, in her own `who`, with what she said a moment ago before it", {b for _, b in turns(v)[:-1]} == set(HERS)
      and last(v).startswith("WHO: Maren Holt, an adventurer of the A rank") and "One of mine" not in turns(v)[-1][0] and turns(v)[-1][1].startswith('"I took you for one of mine.'), turns(v)[-1])
TODAY = S["since"].format(when="today")
check("...knowing who she waits for, where the two of them stand and since when, what she sees of them, and nothing she was not asked about",
      know(v) == [U["says"].format(**{k: K["K1"][k] for k in ("text", "says")})] and all(x in who_of(v) for x in mentor.stands(ws.player, regard.of(her, ws.acting), ws.minutes)) and S["met"] in who_of(v) and TODAY in who_of(v)
      and not any(K[k]["text"] in whole(v) for k in ("K1_last", "K5", "brother", "love")), know(v))
check("...the first call told who she is in it", 'In these, "she" is you, and "you" is the stranger:' in last(r.replies[0]) and K["K1"]["text"] in last(r.replies[0]) and "HOW YOU SOUND" not in last(r.replies[0]))
r = say(her, "Where could I earn some money?", {"speech": "See the clerk.", "reveals": ["next_met"]}, '"The clerk. Then the board." Maren tips her head at the desk.', w=ws)
fee = U["says"].format(**{k: K["next_met"][k] for k in ("text", "says")}).replace("{fee}", money.words(mentor.G["joining_fee"]))
check("...asked what comes next, she is told it, with the fee that is asked", fee in know(r.voices[0]) and not any(K[k]["text"] in whole(r.voices[0]) for k in ("next_board", "next_work")), know(r.voices[0]))



def has(*ids, asked="", beside=None, posted=(), told=(), **mentor_state):
    """Whether her rows `ids` are among those she may pick from when this character says something each of them is asked by."""
    who = ws.player.model_copy(deep=True)
    who.mentor, who.guild_rank = {**mentor_state}, "F"
    known = lambda i: mentor.knows(asked or K[i]["asked"][0], who, Regard(met=True, told=list(told)), her, ws.world, ws.minutes, beside, posted).rows
    return [any(i == x for x, _ in known(i)) for i in ids]


MORE = "Is there more work on the board?"
check("...what the board has for them is told by title, while it has anything", has("next_work", "next_none", asked=MORE, stage="done", posted=("Hunt 4 boars",)) == [True, False]
      and has("next_work", "next_none", asked=MORE, stage="done") == [False, True], (has("next_work", "next_none", asked=MORE, stage="done", posted=("Hunt 4 boars",)), has("next_work", "next_none", asked=MORE, stage="done")))
check("...thanks are even once they got the draught into her", has("thanks", "thanks_even", stage="done", gave_draught=True) == [False, True] and has("thanks", "thanks_even", stage="done") == [True, False])
asks = lambda *ids, **state: has(*ids, stage="harvest", saw={**noticing.UNSEEN, **state})
check("...what she says of the wolves is true of how they went", asks("needed", "needed_caught", "control", "control_whole") == [True, False, False, True]
      and asks("needed", "needed_caught", "control", "control_whole", downs=1, hurt=0.9) == [False, True, True, False], asks("needed", "needed_caught", "control", "control_whole"))
check("...asked along, she comes on the first hunt, and joins nobody after it", has("K4", "company_first", stage="hunt") == [False, True] and has("K4", "company_first", stage="done") == [True, False])
g_, w_ = fight("own_voice_1055_row")                          # nothing in it is worth a word yet
f_, me_ = w_.combat.fight, w_.combat.fight.player
in_it = lambda *ids: has(*ids, stage="hunt", beside=(f_, me_))
held_draught = any(i.good == M["hunt"]["potion"] for i in ws.player.character.inventory)
check("...a row that asks for what is not so holds beside a fight that has none of it", in_it("now_fine", "draught_later", "draught_none") == [True, held_draught, not held_draught],
      (held_draught, in_it("now_fine", "draught_later", "draught_none")))
g_.close()
kept = ws.player.model_copy(deep=True)
kept.mentor, kept.guild_rank = {"stage": "done", "paid": 5, "keepsake": True, "saw": {**noticing.UNSEEN, "downs": 1}}, "F"
kept.character.key_items = [mentor.keepsake(kept, 0)]
cut = mentor.animal_of(kept)
why = [t for i, t in mentor.knows("Why a hare?", kept, Regard(met=True), her, ws.world, ws.minutes).rows if i == "animal"]
check("...she knows which animal she cut for them, and why that one", why and cut["animal"] in why[0] and cut["animal_why"] in why[0], why)
kept.mentor["gave_draught"] = True


def of_theirs(seen):
    """Which rows of her lesson with them she may pick from, asked of the animal, of the draught they gave her, and of what there is to do."""
    return {i for asked in ("Why a hare?", K["thanks_even"]["asked"][0], K["next_none"]["asked"][0]) for i, _ in mentor.knows(asked, kept, seen, her, ws.world, ws.minutes).rows
            if i in ("animal", "thanks", "thanks_even", "next_work", "next_none")}


theirs, _ref = of_theirs(Regard(met=True)), public_identity.visible_ref
public_identity.visible_ref = lambda state, who: public_identity.alias_ref(who)
masked = of_theirs(Regard(met=True))
public_identity.visible_ref = _ref
check("...and tells nothing of the two of them to a mask, or to one she has not met", {"animal", "thanks_even"} <= theirs and not ({"animal", "thanks_even"} & masked or {"animal", "thanks_even"} & of_theirs(Regard())),
      (theirs, masked, of_theirs(Regard())))
does = mentor.conditions()
row = lambda k, beside=None: [(i, t) for i, t in mentor.knows(M["conditions"]["asked"].format(status=k), kept, Regard(met=True), her, ws.world, ws.minutes, beside).rows if does[k] in t]
does = {**does, **M["conditions"]["plainer"]}
check("...what each condition of a fight does is hers to tell, when it is asked for", does and set(M["conditions"]["plainer"]) <= set(mentor.conditions()) and all(row(k) and row(k)[0][0] == k for k in does), [k for k in does if not row(k)])
him = ws.player.model_copy(deep=True)
him.character.people, him.character.pronoun = "dwarf", "she"
HUNT = [{"mentor": True}]
for what, stage, more, seen, want in (
        ("nobody she has met", "", {}, Regard(), "new"), ("met, with no badge", "met", {}, Regard(met=True), "met"),
        ("met before she came over", "", {}, Regard(met=True), "met"), ("signed, her hunt on the board", "board", {"rank": "F"}, Regard(met=True), "board"),
        ("the hunt taken, and not begun", "board", {"rank": "F", "quests": HUNT}, Regard(met=True), "without"),
        ("along on it", "hunt", {"rank": "F", "quests": HUNT}, Regard(met=True), "hunt"), ("the wolves dead", "harvest", {"rank": "F", "quests": HUNT}, Regard(met=True), "harvest"),
        ("seen through it", "done", {"rank": "F", "mentor": {"troll_done": True}}, Regard(met=True), "done"), ("paid for it", "done", {"rank": "F", "mentor": {"paid": 5}}, Regard(met=True), "done"),
        ("the lesson skipped", "", {"rank": "F", "mentor": {"skipped": True}}, Regard(met=True), "without"), ("done with no hunt of theirs", "done", {"rank": "F"}, Regard(met=True), "without")):
    him.mentor, him.guild_rank, him.quests = {"stage": stage, **more.get("mentor", {})}, more.get("rank", ""), more.get("quests", [])
    check(f"...where she stands with them is true: {what}", mentor.stands(him, seen, 0)[0] == S[want], mentor.stands(him, seen, 0))
him.mentor, him.guild_rank = {"stage": "met"}, ""
for days, words in ((0, "today"), (1, "yesterday"), (3, "three days ago")):
    since = mentor.stands(him, Regard(met=True, first_met=23 * 60), days * 1440 + 23 * 60 + 5)
    check(f"...and since when: {words}, by the days", since[:2] == [S["met"], f"She first met you {words}, and knows only what she has seen of you and been told."], since)
check("...by the days, and not by the hours between", "yesterday" in mentor.stands(him, Regard(met=True, first_met=16 * 60 - 5), 16 * 60 + 5)[1], mentor.stands(him, Regard(met=True, first_met=16 * 60 - 5), 16 * 60 + 5))
check("...and that it is her last day in Parth, on that day alone", S["last_day"] in mentor.stands(him, Regard(met=True), 0, True) and S["last_day"] not in mentor.stands(him, Regard(met=True), 0))
sees = lambda: mentor.stands(him, Regard(met=True), 0)[1:]
check("...what anyone can see of them is there", sees() == ["You are a dwarf woman.", "You carry a longsword."], sees())
him.character.people, him.character.pronoun, him.character.equipment = "elf", "they", {}
check("...as it is for each: nothing is said of a weapon they do not hold", sees() == ["You are an elf."], sees())
him.character.people = ""
check("...and never guessed at", sees() == [], sees())
him.character.people = "human"
_ref, public_identity.visible_ref = public_identity.visible_ref, lambda state, who: public_identity.alias_ref(who)
check("...nor told of one she sees only masked", sees() == [], sees())
public_identity.visible_ref = _ref

seen = Regard(met=True, answers={"buy": {"words": "a warm coat", "minute": 0}})
ROW = {"id": "asks_after", "when": {"event": "hall", "answered": "buy"}, "happened": "You are back.", "tells": [{"tell": "you said you would buy {buy}", "line": "You were going to buy {buy}."}]}
day, M["day"] = M["day"], [ROW]
it = mentor.moment_of(mentor.true_of("hall", seen, her, ws.world, 1440, him), "Maren Holt", seen, him)
M["day"] = day
check("...an answer they gave is in a row that names it, in their words", it is not None and it.tells[0].tell == "you said you would buy a warm coat", it)
g.close()

# ---------------------------------------------------------------- 11. the tables, as the game starts
problems = data_check.check()
check("11. the game's own tables pass, all of them", problems == [], problems)
DAY = [{"id": "asks", "when": {"event": "hall"}, "happened": "You are here.", "asks": {"id": "buy", "what": "what you will buy", "keeps": "what they will buy", "line": "What will you buy?"}}, ROW]
table = lambda change: unasked.table_problems([DAY[0], {**ROW, **change}], {"who": {}}, ("event",))
check("...an answer is a slot of a row whose `when` names the question, however it is written", table({}) == [] and table({"when": {"event": "hall", "answered": {"buy": 2}}}) == [], table({}))
check("...and of no other", any("{buy}" in p for p in table({"when": {"event": "hall"}})), table({"when": {"event": "hall"}}))
hers = lambda change: data_check.day_problems({**M, "npc": {**M["npc"], "knows": [*M["npc"]["knows"], {"id": "K", "asked": ["Are the roads safe?"], "text": "The roads are bad.", **change}]}})
check("...a row of what she knows is held to the words of now", hers({}) == [] and hers({"when": {"stage": "hunt", "told": {"meet": True}}, "text": "It costs {fee}."}) == [], hers({}))
for what, change, word in (("a word no moment holds", {"when": {"weather": "rain"}}, "weather"), ("a word only an event brings", {"when": {"event": "hall"}}, "event"),
                           ("a row of the day that is not there", {"when": {"told": {"nobody": True}}}, "nobody"), ("a question nobody asks", {"when": {"answered": "nothing"}}, "nothing"),
                           ("a slot nothing fills", {"text": "It costs {price}."}, "price")):
    check(f"...and refused for {what}", any(word in p for p in hers(change)), hers(change))
person = lambda change: data_check.authored_problems({**OWN, "knows": [{"id": "K", "asked": ["Is it far?"], "text": "It is far.", **change}]})
check("...his own words for a row are words, and one he brings up has lines that ask for it", person({}) == person({"says": "Far enough.", "brings": True}) == []
      and any("says" in p for p in person({"says": 3})) and any("brings" in p for p in person({"brings": True, "asked": []})) and any("brings" in p for p in person({"brings": "no"})), person({"says": 3}))
stands = lambda change: data_check.stands_problems({**M, "stands": {**S, **change}})
check("...where she stands has its line for each state, and each its places", stands({}) == [] and all(stands({k: " "}) for k in S) and stands({"looks": "You are here."})
      and stands({"done": "She calls you {name}."}) and stands({"left": "She has gone."}) and stands({"met": f"She has met you {chr(0x2014)} once."}), stands({}))
for what, change, word in (("a kind of line that is none", {"plain_for": ["nobody"]}, "plain_for"), ("no words for a thing decided", {"decides": {**U["decides"], "lie": " "}}, "decides"),
                           ("one left out", {"decides": {k: x for k, x in U["decides"].items() if k != "refuse"}}, "decides"), ("nothing said of when their exchanges were", {"before": ""}, "before"),
                           ("a plain answer with no place for it", {"plainly": "The answer."}, "plainly"), ("no words before one said to nobody", {"first": ""}, "first"),
                           ("a question that is never open", {"open_minutes": 0}, "open_minutes"), ("no length for an answer", {"answer_chars": "some"}, "answer_chars")):
    check(f"...the voices' table is refused with {what}", any(word in p for p in voiced.problems({**V, "unasked": {**U, **change}})), voiced.problems({**V, "unasked": {**U, **change}}))
R = reply_rules.R
O = R["oversteps"]
for what, change, word in (("a part with an act that is not there", {"may_not": {**O["may_not"], "floor": ["flies"]}}, "flies"), ("a part left out", {"may_not": {"floor": ["strikes"]}}, "only_speak"),
                           ("a pattern that is none", {"acts": {**O["acts"], "leads": ["(come"]}}, "(come"), ("no place for the words in what it says", {"again": "Say it again."}, "again")):
    got = reply_rules.problems({**R, "oversteps": {**O, **change}})
    check(f"...and what one beside a fight may not say is refused with {what}", any("oversteps" in p and word in p for p in got), got)

turnlog.voiced = _ended
authored.written = _written
V["enabled"] = False
print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
