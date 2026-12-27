"""(f850) A remark: a person who is present says something about what has just happened, last in the turn (docs/design/48 machinery
1, row M1). Any person, any event; nothing here is hers. Held, through the real turn:
- a smith present and an event of the test's own: noted in the turn, asked once after the turn's passages and before its record
  closes, with no operation open, never in the ratchet's residue; its words the last on the page, through the console's gate, in
  the turn's record;
- (f1054) its request is the moment's: who they are, what bears on it, what they are to tell, and last what has just happened; none
  of a reply's request, nor of its rules on answering a line (tools/sim/unasked_1054_test.py holds the request itself);
- dropped by the budget, or failed: the moment's written lines are shown and kept; with none, nothing is shown and nothing written;
  never asked on a later turn;
- a speaker told to give their name (a miller), as one of the things to tell: an answer without it is sent back once; the second with
  it stands and their name is known; without it, it stands as it is, no written line put in, and the name is not known;
- it moves no trust; the first typed line after it still opens their trust, once; the next bare line reaches them, the talk holding
  the remark; pinned: with the remark in the talk, that line lets no request go and is told no return;
- a speaker gone before the turn's end says nothing; an operation that noted one and did not stand leaves none due, and one that
  stood down to ask outside notes it once; the most a turn says is the data's, the rest dropped; a pane's command says it too;
- a line whose only words are the remark closes as it would without it;
- a fight's round reaches it, after the round's telling, and a bare fight line after it is still the fight's;
- rule 8 of doc 45: a remark said to a second character is built from the second's view and lands on the second's regard and
  memory, the first's as it was; (f1054) a reply's debts are not inherited, as no memory and no context line is in it; pinned, the
  talk row is the campaign's one.
Run: python tools/sim/remark_850_test.py"""
import json
import random
import sys
from types import SimpleNamespace as NS
sys.path.insert(0, ".")
sys.path.insert(0, "tools")
import simlib
stub = simlib.Stub("warrior", 850)
simlib.install(stub)
CHOICE = [{"kind": "attack", "target": "e1"}]
stub.bot = NS(combat_choice=lambda: dict(CHOICE[0]))
stub.a_Narration = lambda u, k: {"text": "The room is warm and smells of coal."}
SHOWN = simlib.quiet_console()
import config                                                                                        # noqa: E402
from core import paths                                                                               # noqa: E402
from engine import budget, ledger, memory, obligations, operation, regard, routines                  # noqa: E402
from llm import contracts                                                                            # noqa: E402
from npc import prompts, voiced                                                                      # noqa: E402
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
if not hasattr(WorldScene, "remark_due") or unasked is None:
    check("a remark can be made due in the turn (WorldScene.remark_due), of a moment (npc/unasked.py)", False, (hasattr(WorldScene, "remark_due"), unasked))
    sys.exit(1)

ORDER = []                                                   # what reached the page, in order: (kind, label, words); "says" in someone's card
console.put("narrate", lambda t, speaker="", **k: ORDER.append(("says" if speaker else "narrate", speaker, str(t))))
console.put("npc_says", lambda label, speech, gesture="": ORDER.append(("npc_says", label, str(speech))))
NOTES = []
console.put("note", lambda m, *a, **k: NOTES.append(str(m)))
ASKED = []                                                   # (title, the operation open when asked, the request's messages)
FAIL = set()
real = simlib.below()


def chat(**k):
    title = k["format"].get("title")
    op = operation.current()
    ASKED.append((title, op.kind if op is not None else None, k["messages"]))
    if title in FAIL:
        raise ConnectionError("the model server cannot be reached")
    return real.chat(**k)


SPY = simlib.stand_in(chat=chat, embed=None)
DROP = set()
_allow = budget.allow


def allow(task, chars):
    if task in DROP:
        raise budget.Dropped(task, "no room this turn (the test's)")
    return _allow(task, chars)


budget.allow = allow
ENDS = []
_end = ledger.end
ledger.end = lambda: (ENDS.append((len(ORDER), len(ASKED))), _end())[1]
routines.away = lambda *a, **k: False                        # who is here is the test's to say
DASH = chr(0x2014)
VARIED = iter(["Rain again, by the look of it.", "Mind the step there, it's loose.", "That's a fine mess on my floor.",
               "Somebody ought to fetch a broom for that.", "I've seen worse, though not lately.", "Careful, or you'll have the lot over.",
               "Never a quiet hour in this place.", "Leave it, I'll see to it myself.", "My mother would have laughed at that.",
               "Ha. First time for everything, they say.", "You'll want to watch your feet round here.", "Don't mind me, carry on.",
               "There's luck in that, if you look for it.", "Hold still a moment, let me see.", "Odd sort of morning all round.",
               "Saw it coming, I did.", "No harm done, near enough.", "Folk do that more than you'd think.",
               "I'll not say a word about it.", "Bless me, what a clatter."])
DEFAULT = lambda: f'"{next(VARIED)}"'                         # a remark's words, each its own, so no check here reads them as said before
WRITES = [DEFAULT]
stub.a_NPCVoice = lambda u, k: {"passage": WRITES[0]()}


def crash_text():
    path = paths.written(config.CRASH_LOG_PATH)
    return path.read_text(encoding="utf-8") if path.exists() else ""


def remarks(n):
    return [a for a in ASKED[n:] if a[0] == "NPCVoice"]


def of(happened, line="", *tells):
    """A moment: what has happened, one thing to say of it with its written `line` (none, nothing is said when no call answers), and `tells`."""
    return unasked.Moment("r850", happened, tells=(unasked.Tell("what they make of it", (), line), *tells))


def said(o, who=None):
    return [x for x in ORDER[o:] if x[0] == "says" and (who is None or x[1] == who)]


def user(a):
    return "\n".join(str(m.get("content", "")) for m in a[2] if m.get("role") == "user")


def last(a):
    return str(a[2][-1].get("content", ""))


PLACE = "tilted_plough"
g = simlib.campaign("remark_850", seed=850, location=PLACE, minutes=2 * 1440 + 60)     # a third morning: the hours open, a day behind
ws, store = g.scene, g.store
ws.enter(PLACE)
made = [0]


def person(name: str, role: str) -> NPC:
    made[0] += 1
    n = NPC(id=f"r{made[0]}", name=name, people="human", role=role, location=PLACE, traits=[])
    store.save_npc(n)
    return n


def scene(*people) -> None:
    with ws.operation("test", "the people here") as op_:
        ps = store.load_place(PLACE)
        ps.residents = [p.id for p in people]
        store.save_place(ps)
        ws.residents = [store.load_npc(p.id) for p in people]
        ws.refresh_present()
        ws.end_conversation()
        ws.last_spoken = None
    assert op_.state == "committed" and {n.id for n in ws.present} == {p.id for p in people}, [n.id for n in ws.present]


def here(nid):
    return next(n for n in ws.present if n.id == nid)


NOTE = []                                                    # what the next look makes due: remark_due's arguments
real_look = ws.on_look
QUIET = [False]


def look(intent, text):
    for r in NOTE:
        ws.remark_due(**r)
    if not QUIET[0]:
        real_look(intent, text)


ws.on_look = look


def line(notes=(), text="I look around.", plan=None):
    NOTE[:] = list(notes)
    stub.plan = plan or [{"kind": "look"}]
    try:
        return ws.turn(text)
    finally:
        stub.plan = None
        NOTE.clear()


def talk(words, target=""):
    return line(text=f'I say, "{words}"', plan=[{"kind": "talk", "target": target, "speech": words}])


smith, miller, farmer = person("Gerrit Vale", "smith"), person("Odile Marsh", "miller"), person("Hale Brook", "farmer")
scene(smith, miller, farmer)
line()
FACT = "A stranger has just dropped a hammer on your anvil."

# ---- 1. a smith, an event of the test's own: asked last, outside any transaction, on the page through the gate, in the record
WRITES[0] = lambda: '"Pick that up before it rusts, and mind the edge of my anvil." They wipe their hands.'
n, o, e, legacy0 = len(ASKED), len(ORDER), len(ENDS), set(operation.legacy())
stood = line([dict(speaker=smith.id, moment=of(FACT), of=ws.acting)])
WRITES[0] = DEFAULT
got = remarks(n)
check("1. a remark made due in the turn is asked once, with no operation open", len(got) == 1 and got[0][1] is None, [(a[0], a[1]) for a in ASKED[n:]])
check("...npc_voice is never in the ratchet's residue", "npc_voice" not in set(operation.legacy()) and set(operation.legacy()) <= legacy0, operation.legacy())
check("...it is the input's last call, after the passage's telling", ASKED[-1][0] == "NPCVoice" and [a[0] for a in ASKED[n:]].index("NPCVoice") > 0,
      [a[0] for a in ASKED[n:]])
words = said(o, smith.label(ws.acting))
check("...its words are the last thing on the page, after the turn's passage", words and ORDER[-1] == words[-1] and "mind the edge" in words[-1][2]
      and any(x[0] == "narrate" for x in ORDER[o:-1]), ORDER[o:])
check("...and before the turn's record closes", len(ENDS) == e + 1 and ENDS[-1][0] == len(ORDER) and ENDS[-1][1] == len(ASKED), (ENDS[-1:], len(ORDER)))
op_r = [op for op in ws.line_ops if op.kind == "remark"]
check("...in the turn's record, an operation of its own that holds the words", op_r and any("mind the edge" in str(x) for x in op_r[-1].lines)
      and stood is True, ([op.kind for op in ws.line_ops], stood))

# ---- 2. (f1054) the request is the moment's: who they are, what has just happened, and nothing of a reply's
check("2. the remark's request is who they are and what has just happened, as given, last", [ln.split(":")[0] for ln in last(got[0]).splitlines() if ln]
      == ["WHO", "AROUND", "KNOW", "FOR", "SHAPE", "WHAT HAS HAPPENED"] and last(got[0]).endswith(f"WHAT HAS HAPPENED: {FACT}")
      and last(got[0]).startswith("WHO: The smith, a human smith in Parth."), last(got[0]))
check("...and nothing of a reply's request", not any(w in user(got[0]) for w in ("THEY SAY", "WHAT YOU KNOW", "THIS CONVERSATION SO FAR", "THE PERSON IN FRONT OF YOU")), user(got[0])[:600])
system = str(got[0][2][0].get("content", ""))
ANSWERING = ("Answer what was just said", "a greeting gets a greeting back", "Match the length", "a few words get a few words back")
check("...its system prompt its own, with none of the reply's rules on answering what was said or on its length, which the reply keeps",
      system.strip().startswith(voiced.V["unasked"]["system"].format(manner=voiced.V["unasked"]["manner"]).strip()) and not any(w in system for w in (*ANSWERING, "THEY SAY", "trust_change"))
      and all(w in prompts.CONVERSATION_SYSTEM for w in ANSWERING), system[:300])
check("...and the contract of a line overheard in a camp (scenes/camp_actions.py) stays the words and a gesture, held as speech",
      set(contracts.NPCRemark.model_fields) == {"speech", "gesture"} and contracts.NPCRemark.SPEAKS and not getattr(contracts.NPCRemark, "REPLY", False))

# ---- 3. no trust moved; the first typed line after it opens their trust once; the next bare line reaches them
seen = regard.of(store.load_npc(smith.id), ws.acting)
check("3. the remark moves no trust, and marks them met by it alone", seen.trust == 50 and not seen.moves and seen.met and seen.met_by_remark
      and not seen.name_known, seen)
check("...the talk is theirs: they spoke last, the conversation holds their words, and the save keeps it",
      ws.last_spoken == smith.id and ws.partner is not None and ws.partner.id == smith.id and ws.convo[-1][0] == smith.name
      and (store.load_talk() or {}).get("speaker") == smith.id, (ws.last_spoken, ws.convo, store.load_talk()))
mem = [m for m in simlib.remembered(store, smith.id) if "mind the edge" in m["text"]]
check("...their memory of having said it, about this character, in a slot for them, first hand",
      len(mem) == 1 and mem[0]["subject"] == ws.acting and mem[0]["kind"] == "experienced" and mem[0]["text"].startswith("I said to {them}:"), mem)
check("...and their said and heard, for the repeat guard", "mind the edge" in store.load_npc(smith.id).said[-1] and store.load_npc(smith.id).heard[-1] == FACT)
OPENED = []
ws.opening_trust = lambda npc: (OPENED.append(npc.id), 7)[1]
ask = obligations.open_(store, "request", smith.id, ws.acting, "Fetch the coal", ws.minutes - 30, terms={"title": "Fetch the coal"})
n = len(ASKED)
talk("Is it hot work, all day at the forge?")
rep = [a for a in ASKED[n:] if a[0] == "NPCReply"]
check("...the next bare line reaches them, and their remark is in the conversation so far",
      rep and "mind the edge" in user(rep[-1]).split("THIS CONVERSATION SO FAR")[1], [a[0] for a in ASKED[n:]])
seen = regard.of(store.load_npc(smith.id), ws.acting)
opened = lambda: [m["n"] for m in regard.of(store.load_npc(smith.id), ws.acting).moves if m["cause"] == "first meeting"]
check("...that first reply opens their trust, once, and they are met as by any reply", OPENED and set(OPENED) == {smith.id} and opened() == [7]
      and not seen.met_by_remark, (OPENED, seen))
check("pinned: with the remark in the talk, that line let no request go (on_talk releases one only as a talk begins)",
      obligations.current(store, "request", smith.id, ws.acting) is not None)
talk("And the coal, where does it come from?")
check("...and a second line opens nothing again", opened() == [7], regard.of(store.load_npc(smith.id), ws.acting).moves)
del ws.opening_trust

# ---- 4. dropped by the budget, or failed: the written lines shown and kept; none, nothing; never asked later
def plain_of(nid):
    nn = store.load_npc(nid)
    return (json.dumps(nn.regard.get(ws.acting).model_dump() if nn.regard.get(ws.acting) else None), len(simlib.remembered(store, nid)), list(nn.said))


SIZE = dict(budget.TASKS["npc_voice"])


def too_big(on):                                             # the budget's own drop: an answer no turn has room for
    budget.TASKS["npc_voice"] = dict(SIZE, answer_tokens=10 ** 7) if on else dict(SIZE)


for how, arm in (("dropped by the budget", too_big),
                 ("failed", lambda on: FAIL.update({"NPCVoice"}) if on else FAIL.discard("NPCVoice"))):
    scene(smith, miller, farmer)
    before, talk0, n, o = plain_of(farmer.id), store.load_talk(), len(ASKED), len(ORDER)
    tier0, failure0, crashed0 = store.load_npc(farmer.id).tier, ws.last_failure, crash_text()
    arm(True)
    line([dict(speaker=farmer.id, moment=of("A cart has just lost a wheel in the lane outside."), of=ws.acting)])
    arm(False)
    check(f"4. {how}, with nothing written: nothing is shown and nothing written, the profile the remark asked for among it",
          not said(o) and plain_of(farmer.id) == before and store.load_talk() == talk0 and ws.partner is None
          and store.load_npc(farmer.id).tier == tier0 and (tier0 == "background" or how == "failed"), (said(o), plain_of(farmer.id), before, store.load_npc(farmer.id).tier))
    check("...and no failure is counted: none of the world's, no last failure, no crash, no operation of it kept",
          ws.world_failures() == [] and ws.last_failure == failure0 and crash_text() == crashed0 and ws.stood is True
          and not [op_ for op_ in ws.line_ops if op_.kind == "remark"], (ws.world_failures(), ws.last_failure, ws.stood))
    if how.startswith("dropped"):
        check("...the turn's budget row names the call it dropped", "npc_voice" in (ws.last_budget or {}).get("dropped", []), ws.last_budget)
    n = len(ASKED)
    line()
    check("...and it is never asked on a later turn", not remarks(n), [a[0] for a in ASKED[n:]])
    o = len(ORDER)
    arm(True)
    line([dict(speaker=farmer.id, moment=of("A cart has just lost a wheel in the lane outside.", f"That wheel was loose {DASH} I said so last week."), of=ws.acting)])
    arm(False)
    out = said(o, farmer.label(ws.acting))
    kept = store.load_npc(farmer.id)
    check(f"...{how}, with a written line: it is shown, through the page's gate (no dash reaches it)",
          out and DASH not in out[-1][2] and "wheel was loose" in out[-1][2], out)
    check("...and kept as words said: the talk, met, their said, a memory made of the words shown", out and ws.last_spoken == farmer.id
          and regard.of(kept, ws.acting).met and kept.said[-1] == voiced.words(out[-1][2]) and any(kept.said[-1] in m.text for m in kept.memories), (kept.said, ws.last_spoken))
    n = len(ASKED)
    line()
    check("...and never asked on a later turn", not remarks(n))

# ---- 5. a speaker told to give their name: sent back once; the second answer stands, with it or without
def told_name(answers):
    it = iter(answers)
    WRITES[0] = lambda: f'"{next(it)}"'


def unknown(p):
    regard.own(here(p.id), ws.acting).name_known = False
    store.save_npc(here(p.id))


NAME = unasked.Tell("their name, Odile", ("odile",), "Odile Marsh.")
scene(smith, miller, farmer)
told_name(["Flour gets into everything here, you'll want to brush that off.", "Odile, they call me. Flour gets into everything here."])
n, o = len(ASKED), len(ORDER)
line([dict(speaker=miller.id, moment=of("A stranger has just walked flour across your floor.", "", NAME), of=ws.acting, gives_name=True)])
got = remarks(n)
seen = regard.of(store.load_npc(miller.id), ws.acting)
check("5. told to give their name, an answer without it is sent back once, saying why", len(got) == 2 and "their name, Odile" in last(got[1]), [last(a)[:120] for a in got])
check("...the request said, with what they are to tell, that they give it", "what they make of it; their name, Odile." in last(got[0]), last(got[0]))
check("...the second, with the name, stands: shown, and their name is known to this character", said(o) and "Odile" in said(o)[-1][2]
      and seen.name_known and said(o)[-1][1] == "Odile Marsh", (said(o), seen.name_known))
scene(smith, miller, farmer)
unknown(miller)
told_name(["Mind the sacks, they're stacked high.", "Mind the sacks, I said, they're stacked higher than you."])
n, o = len(ASKED), len(ORDER)
line([dict(speaker=miller.id, moment=of("A stranger has just bumped the sacks by your door.", "", NAME), of=ws.acting, gives_name=True)])
got = remarks(n)
check("...a second without it stands as it is, no written line put in, and what the page never gave is not known",
      len(got) == 2 and said(o) and said(o)[-1][2] == '"Mind the sacks, I said, they\'re stacked higher than you."'
      and not regard.of(store.load_npc(miller.id), ws.acting).name_known, (len(got), said(o)))
scene(smith, miller, farmer)
unknown(miller)
told_name(["Watch the hopper, it swings when the wind gets up."])
o = len(ORDER)
line([dict(speaker=miller.id, moment=of("A stranger has just leaned on your hopper."), of=ws.acting, gives_name=True)])
WRITES[0] = DEFAULT
check("...and one that was theirs to give and that the page never gave is not known", said(o) and "hopper" in said(o)[-1][2]
      and not regard.of(store.load_npc(miller.id), ws.acting).name_known, said(o))
check("a name is one of the things to tell, and no check of the gateway's",
      set(__import__("llm.gateway", fromlist=["CHECKED"]).CHECKED) == {"told", "phantom", "spoken", "stiff", "purse", "bracketed"})

# ---- 6. a remark to someone met long ago is told how they know them; pinned: the next line, the remark in the talk, is told no return
scene(smith, miller, farmer)
f_ = here(farmer.id)
r_ = regard.own(f_, ws.acting)
r_.met, r_.first_met, r_.last_talk_at, r_.trust, r_.knows_as, r_.knows_as_source = True, ws.minutes - 1500, ws.minutes - 1500, 80, "Rook", "self"
store.save_npc(f_)
n = len(ASKED)
line([dict(speaker=farmer.id, moment=of("A stranger has just come in from the rain."), of=ws.acting)])
got = remarks(n)
talk("Wet out there, isn't it?")
rep = [a for a in ASKED[n:] if a[0] == "NPCReply"]
who = last(got[-1]).split("\n")[0] if got else ""
check("6. a remark to someone met long ago is told how they know them: the name they gave, and how far they are trusted",
      voiced.V["called"].format(name="Rook") in who and voiced.V["trust"]["high"]["line"] in who, who)
check("pinned: the next line, the remark in the talk, is told no return (on_talk tells it only as a talk begins)",
      rep and "THEY ARE BACK" not in user(rep[-1]), [a[0] for a in ASKED[n:]])

# ---- 7. gone before the turn's end; noted and rolled back; stood down to ask outside; the cap; a pane's command
scene(smith, miller, farmer)


def gone_look(intent, text):
    ws.remark_due(smith.id, of(FACT, "Careful there."), of=ws.acting)
    s = here(smith.id)
    s.away_until = ws.minutes + 120
    store.save_npc(s)
    ws.refresh_present()
    real_look(intent, text)


ws.on_look = gone_look
n, o = len(ASKED), len(ORDER)
line()
ws.on_look = look
check("7. a speaker gone before the turn's end says nothing, their written line neither", not remarks(n) and not said(o), said(o))
s = store.load_npc(smith.id)
s.away_until = -1
store.save_npc(s)
scene(smith, miller, farmer)
real_ticks = ws.turn_ticks


def failing_ticks(text, shown):
    ws.remark_due(miller.id, of(FACT, "Careful there."), of=ws.acting)
    raise RuntimeError("the test's fault in the tail")


ws.turn_ticks = failing_ticks
n, o = len(ASKED), len(ORDER)
line()
check("...an operation that made one due and did not stand takes it back: none asked, none shown", not remarks(n) and not said(o)
      and not ws.remarks, (said(o), ws.remarks))


def asking_ticks(text, shown):
    ws.remark_due(miller.id, of(FACT), of=ws.acting)
    from llm.gateway import LLMError, generate
    try:
        generate("npc_parting", "Say goodbye.", "They leave.", contracts.Parting)
    except LLMError:
        pass
    real_ticks(text, shown)


ws.turn_ticks = asking_ticks
n = len(ASKED)
line()
ws.turn_ticks = real_ticks
stand = [a for a in ASKED[n:] if a[0] == "Parting"]
check("...one that stood down to ask outside and ran again makes it due once", stand and stand[0][1] is None and len(remarks(n)) == 1,
      [(a[0], a[1]) for a in ASKED[n:]])
scene(smith, miller, farmer)
most = int(__import__("engine.reply", fromlist=["R"]).R["remark"]["per_turn"])
three = [dict(speaker=p.id, moment=of(f"Something has just happened by the {p.role}'s bench.", f"Well, {p.role}'s luck."), of=ws.acting)
         for p in (smith, miller, farmer)]
n, o = len(ASKED), len(ORDER)
line(three)
check(f"...no more than the data's {most} a turn, the first made due first; the rest say nothing, a written line neither",
      most == 2 and {p.role for p in (smith, miller, farmer) for a in remarks(n) if f"by the {p.role}'s bench" in user(a)} == {"smith", "miller"}
      and [x[1] for x in said(o)] == [smith.label(ws.acting), miller.label(ws.acting)], [x[:2] for x in said(o)])
n = len(ASKED)
line()
check("...and the rest are not kept for a later turn", not remarks(n))
scene(smith, miller, farmer)
ws.command = lambda text: ws.remark_due(farmer.id, of("A stranger has just pinned a notice to your door."), of=ws.acting)
n, o = len(ASKED), len(ORDER)
ws.play("#remark850")
del ws.command
check("...a pane's command that makes one due has it said at its end, asked outside", len(remarks(n)) == 1 and remarks(n)[0][1] is None
      and said(o, farmer.label(ws.acting)), [(a[0], a[1]) for a in ASKED[n:]])

# ---- 8. a line whose only words are the remark closes as it would without it
scene(smith, miller, farmer)
QUIET[0] = True
NOTES.clear()
n, o = len(ASKED), len(ORDER)
stood = line([dict(speaker=smith.id, moment=of(FACT), of=ws.acting)])
QUIET[0] = False
check("8. a line that showed nothing but the remark closes as it would have: the tail marked it silent, and the close says so",
      len(remarks(n)) == 1 and said(o) and ws.silent and ws.SILENT in NOTES, (ws.silent, NOTES[-2:]))

# ---- 9. rule 8: a remark said to a second character
scene(smith, miller, farmer)
c1, c2 = simlib.two_characters(ws)
ws.characters = lambda: [c1, c2]
m_ = here(miller.id)
r1 = regard.own(m_, c1.id)
r1.met, r1.name_known, r1.trust, r1.first_met, r1.last_talk_at = True, True, 70, ws.minutes - 60, ws.minutes - 60
memory.keep(m_, "{them} paid me well for a sack of rye.", day=1, turn=1, subject=c1.id, minute=ws.minutes - 60)
memory.keep(m_, "Folk say {them} asked the way north.", day=1, turn=1, subject=c2.id, kind="heard", source="town", minute=ws.minutes - 60)
store.save_npc(m_)
first0 = store.load_npc(miller.id).regard[c1.id].model_dump()
rows0 = [r for r in simlib.remembered(store, miller.id) if r["subject"] == c1.id]
told_name(["Odile, and you're the one who asked the way north, I hear."])
n = len(ASKED)
line([dict(speaker=miller.id, moment=of("A traveller you do not know has just come in out of the rain.", "", NAME), of=c2.id, gives_name=True)])
WRITES[0] = DEFAULT
got = remarks(n)
req = user(got[-1]) if got else ""
after = store.load_npc(miller.id)
check("9. a remark said to the second is built from the second's view: as they know the speaker, at the trust they are held in",
      req and last(got[-1]).startswith("WHO: The miller, ") and "Odile Marsh" not in req and voiced.V["trust"]["high"]["line"] not in req, last(got[-1]) if got else "")
town = __import__("engine.pulse", fromlist=["town_of"]).town_of(ws.world, ws.player.location)
check("...and a reply's debts are not inherited: no memory of either's is in it, nor how the town regards the scene's character",
      req and not any(x in req for x in ("asked the way north", "paid me well for a sack of rye", ws.reputation_words(town))), req[-600:])
check("...met, and the name given and said, are written on the second's regard", regard.of(after, c2.id).met and regard.of(after, c2.id).name_known
      and regard.of(after, c2.id).met_by_remark)
mine = [r for r in simlib.remembered(store, miller.id) if "asked the way north, I hear" in r["text"]]
check("...their memory of saying it is about the second", [r["subject"] for r in mine] == [c2.id], mine)
check("...the first's regard and memories are as they were", after.regard[c1.id].model_dump() == first0
      and [r for r in simlib.remembered(store, miller.id) if r["subject"] == c1.id] == rows0)
check("pinned, the debt doc 45 names (its line 221): the talk row is the campaign's one, whoever the remark was said to",
      (store.load_talk() or {}).get("speaker") == miller.id and (store.load_talk() or {}).get("last_spoken") == miller.id)
del ws.characters
nobody = store.load_npc(smith.id).model_dump_json()
check("a person whose first reply has come is saved as before: no new key in their regard", "met_by_remark" not in nobody
      and "met_by_remark" in store.load_npc(miller.id).model_dump_json())
g.close()

# ---- 10. a fight's round reaches it, after the round's telling; a bare fight line after it is still the fight's
from engine import battlefield_builder as bb, combat                                               # noqa: E402
from scenes import combat_scene as cs                                                              # noqa: E402
from services.fight import FightSpec                                                               # noqa: E402
g = simlib.campaign("remark_850_fight", cls="warrior", seed=850, location="guild_house")
w = g.scene
w.enter("guild_house")
wolf = w.world.bestiary["wolf"]
foes = [combat.fighter_from_creature(wolf, 1, "normal", f"e{i}", f"wolf {i}", "near") for i in (1, 2)]
for x in foes:
    x.hp = x.max_hp = 600
    x.behaviors["fearless"] = 1
fight, _ = cs.service_of(w, random.Random(7)).begin(FightSpec(creature=wolf, enemies=foes, battlefield=bb.duel_ground(), place="the test ground"))
w.combat = cs.CombatScene(w, fight, wolf.name)
w.combat.show()
w.store.save_combat(w.combat.to_json())
odo = NPC(id="odo850", name="Odo Marr", people="human", role="guild_clerk", location="guild_house", traits=[])
w.store.save_npc(odo)
w.present, w.residents = [odo], [odo]
real_take = w.take_line


def take(text):
    out = real_take(text)
    w.remark_due(odo.id, of("A wolf has just been cut down in front of your counter."), of=w.acting)
    return out


w.take_line = take
CHOICE[0] = {"kind": "attack", "target": "e1"}
r0, n, o = w.combat.fight.round, len(ASKED), len(ORDER)
w.turn("I cut at wolf 1")
w.take_line = real_take
got = remarks(n)
titles = [a[0] for a in ASKED[n:]]
check("10. a fight's round reaches it: asked outside, the input's last call, after the round's telling", got and got[0][1] is None
      and titles[-1] == "NPCVoice" and "CombatIntent" in titles and w.combat.fight.round == r0 + 1, titles)
check("...its words the last on the page", ORDER[o:] and ORDER[-1][0] == "says", ORDER[o:])
check("...and it is theirs who stand by: they spoke last", w.partner is not None and w.partner.id == odo.id and w.last_spoken == odo.id)
r1_, n = w.combat.fight.round, len(ASKED)
w.turn("I cut at wolf 1 again")
titles = [a[0] for a in ASKED[n:]]
check("...a bare fight line after it is the fight's: read by the fight, a round played, no talk", "CombatIntent" in titles
      and "NPCReply" not in titles and w.combat.fight.round == r1_ + 1, titles)
g.close()

# ---- 11. (f858) a reply's prompt is as it was; a cut from it whose stretch is not there raises (npc/prompts.py plainly)
C = prompts.CONVERSATION_SYSTEM
import subprocess                                                                                    # noqa: E402
old_src = subprocess.run(["git", "show", "HEAD:npc/prompts.py"], capture_output=True, text=True, encoding="utf-8").stdout
old_ns = {"__name__": "npc_prompts_head"}
exec(compile(old_src, "HEAD:npc/prompts.py", "exec"), old_ns)
check("11. a reply's whole prompt is byte for byte HEAD's, and so is the plain one its words' passage is asked beside (f1033)",
      old_src and old_ns["CONVERSATION_SYSTEM"] == C and old_ns["plainly"](C, voiced.V["speech"]) == prompts.plainly(C, voiced.V["speech"]))
try:
    prompts._without("one two", ["three"])
    cut_missing = None
except ValueError as e:
    cut_missing = str(e)
try:
    prompts._without("one two", [("three", "four")])
    swap_missing = None
except ValueError as e:
    swap_missing = str(e)
check("...a cut or a swap whose stretch is not in the shared text raises, and a swap puts its words where the stretch was",
      cut_missing and swap_missing and prompts._without("one two", [("two", "three"), "one "]) == "three"
      and prompts._without("one two", [("one", "1"), "two"]) == "1 ", (cut_missing, swap_missing))

budget.allow, ledger.end = _allow, _end
SPY()
print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
