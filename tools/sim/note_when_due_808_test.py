"""(f808) A townsperson's reply is asked for a journal note only when one is due (docs/design/42_the_playable_hour.md 1b; the first
part of docs/design/33_audit_fix_plan/contracts.md CONTRACTS-1; llm/contracts.py reply_contract, npc/life.py converse, npc/prompts.py,
data/rules/reply.yaml note_when_due). Behind a key in data, off as shipped: with it off every reply is asked for exactly as before,
the note's field in every reply's schema and the standing rule about it in the system prompt. With it on, the field is in the
reply's schema (and so its grammar) only when the scene says a note is due: a contract made for the call, as the decide path's is
(f726), but the other way about: today's class is the base and the call's copy skips the field when no note is due; the system prompt has no standing rule, the request's JOURNAL
NOTE DUE line carrying the ask. A note that comes back when none was asked is dropped by the contract, as a promise not asked for is
(f493): the reply stands. The note is written to the acting character's view of the person, by id. Whether it outlives the turn is
not this test's: today it is written after the person is saved and is lost at the turn's tail (docs/design/33_audit_fix_plan/gate.md
GATE-3), so it is read here on the person the talk wrote it to.
Run: python tools/sim/note_when_due_808_test.py"""
import sys
sys.path.insert(0, ".")
sys.path.insert(0, "tools")
import simlib
stub = simlib.Stub("warrior", 8)
simlib.install(stub)
SHOWN = simlib.quiet_console(("narrate", "say", "note", "ledger", "debug"))
import copy
from engine import data_check, regard, reply
from llm import contracts, gbnf
from npc import life, prompts

bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


# ---- the key: in data, off as shipped, checked at startup
check("reply.yaml note_when_due is there and off as shipped, and the tables pass their check",
      reply.R.get("note_when_due") is False and reply.problems() == [] and not [p for p in data_check.check() if "reply.yaml" in p],
      (reply.R.get("note_when_due"), reply.problems()))
D = copy.deepcopy(reply.R)
D["note_when_due"] = "yes"
check("...a key that is not true or false is refused", any("note_when_due" in p for p in reply.problems(D)), reply.problems(D))

# ---- the contract: the note's field only when noted; a note not asked for is dropped, the reply kept
made = getattr(contracts, "reply_contract", None)
RULE = "journal_note: empty unless JOURNAL NOTE DUE"
if made is None:
    check("the reply's contract is made for the call (llm/contracts.py reply_contract)", False)
else:
    quiet, quiet_p = made(False, noted=False), made(True, noted=False)
    check("noted, the contract is today's reply and today's promised reply, the same classes",
          made(False, noted=True) is contracts.NPCReply and made(True, noted=True) is contracts.NPCReplyPromised)
    qs, qps = quiet.model_json_schema(), quiet_p.model_json_schema()
    full = [p for p in contracts.NPCReply.model_json_schema()["properties"] if p != "journal_note"]
    check("not noted, its schema and grammar hold no journal_note, and every other field in today's order under today's title",
          "journal_note" not in qs["properties"] and "journal_note" not in gbnf.grammar(qs) and list(qs["properties"]) == full
          and qs["title"] == "NPCReply" and qs.get("required") == contracts.NPCReply.model_json_schema().get("required"), list(qs["properties"]))
    check("...the promised form too: what was promised asked, the note not",
          "they_promised" in qps["properties"] and "journal_note" not in qps["properties"] and qps["title"] == "NPCReply"
          and getattr(quiet_p, "ASKS_PROMISE", False) is True and quiet.__name__ == "NPCReply" and quiet_p.__name__ == "NPCReplyPromised")
    got = quiet.model_validate({"speech": "The mill is shut till the thaw.", "intent": "small_talk",
                                "journal_note": "Edda Reeve, the clerk at Parth; careful with her ledgers."})
    check("a note that comes back when none was asked is dropped, and the reply stands; its block for the commit carries none",
          got.speech.startswith("The mill") and got.journal_note == "" and got.answers("player")[0].journal_note == "", got.journal_note)
    asked = contracts.NPCReply.model_validate({"speech": "The mill is shut.", "intent": "small_talk", "journal_note": "Edda Reeve, the clerk at Parth."})
    check("...one asked for is kept, and one in their own voice is still dropped (f299)",
          asked.journal_note.startswith("Edda") and contracts.NPCReply.model_validate(
              {"speech": "Aye.", "intent": "small_talk", "journal_note": "I must watch this one."}).journal_note == "")
    check("an answer with no note at all is read as an empty note, for every reader", quiet.model_validate(
        {"speech": "Aye, fine.", "intent": "small_talk"}).journal_note == "" and quiet.model_validate(
        {"speech": "Aye, fine.", "intent": "small_talk"}).answers("player")[0].journal_note == "")

check("the system prompt with the key on is today's less the one standing line about the note, and only that",
      RULE in prompts.CONVERSATION_SYSTEM and RULE not in getattr(prompts, "CONVERSATION_SYSTEM_UNNOTED", RULE)
      and [l for l in prompts.CONVERSATION_SYSTEM.splitlines() if RULE not in l] == getattr(prompts, "CONVERSATION_SYSTEM_UNNOTED", "").splitlines())

# ---- in play
game = simlib.campaign("note_when_due_808", minutes=600, location="guild_house")
ws, store = game.scene, game.store
ws.enter(ws.player.location)
REQ = []
real = simlib.below()


def chat(**k):
    if k["format"].get("title") == "NPCReply":
        REQ.append((k["messages"][0]["content"], k["messages"][1]["content"], k["format"]))
    return real.chat(**k)


spy = simlib.stand_in(chat=chat)
npc = sorted((n for n in ws.present if n.role not in ("guild_clerk", "guild_master")), key=lambda n: n.id)[0]
clerk = next(n for n in ws.present if n.role == "guild_master")     # a second kind of townsperson: the one who keeps the board
DUE = set()
ws.note_due = lambda who: who.id in DUE


import scenes.world as W
real_converse, TALKED, GOT = W.converse, [], []


def converse(npc_, *a, **k):
    """The person the talk spoke with and the reply it was given, kept for the checks."""
    TALKED.append(npc_)
    GOT.append(real_converse(npc_, *a, **k))
    return GOT[-1]


W.converse = converse


def note_of(who, char=None):
    """The note on the person the talk wrote it to (the last run of the turn's operation), for this character."""
    return regard.of([n for n in TALKED if n.id == who.id][-1], char or ws.acting).journal_note


def say(who, words, note=None):
    """One line said to `who` in play; returns this turn's NPCReply requests."""
    del REQ[:], TALKED[:], GOT[:]
    stub.reply_extra = {"journal_note": note} if note else None
    stub.plan = [{"kind": "talk", "target": who.id, "speech": words}]
    ws.turn(f'I say, "{words}"')
    stub.plan = stub.reply_extra = None
    return list(REQ)


NOTE = "{name}, found at the guild house; keeps an eye on who comes and goes."
try:
    # key off: as today, whether or not a note is due
    reply.R["note_when_due"] = False
    off_free = say(npc, "Fine weather today.")
    DUE.add(npc.id)
    off_due = say(npc, "What is your trade here?", NOTE.format(name=npc.name))
    DUE.discard(npc.id)
    today = contracts.NPCReply.model_json_schema()
    check("key off: every reply is asked as today, under today's system prompt with its standing rule, and with the note's field, due or not",
          len(off_free) == 1 and len(off_due) == 1 and off_free[0][0] == off_due[0][0] == prompts.CONVERSATION_SYSTEM and RULE in off_free[0][0]
          and off_free[0][2] == off_due[0][2] == today and list(today["properties"])[-1] == "journal_note",
          ([len(off_free), len(off_due)], list(off_free[0][2]["properties"]) if off_free else None))
    check("...the due line is in the request only when due, and the note written then is the acting character's",
          "JOURNAL NOTE DUE" in off_due[0][1] and "JOURNAL NOTE DUE" not in off_free[0][1]
          and note_of(npc).startswith(npc.name), note_of(npc))

    # key on
    reply.R["note_when_due"] = True
    on_free = say(npc, "Has the road north been quiet?")
    fs = on_free[0][2] if on_free else {}
    check("key on, no note due: the reply's schema and grammar hold no journal_note; the system prompt has no standing ask",
          len(on_free) == 1 and "journal_note" not in fs.get("properties", {}) and "journal_note" not in gbnf.grammar(fs)
          and "journal_note" not in on_free[0][0] and on_free[0][0] == getattr(prompts, "CONVERSATION_SYSTEM_UNNOTED", None),
          (len(on_free), list(fs.get("properties", {}))))
    check("...and the answer with no note is taken at the first ask: the reply is said, the turn stood",
          ws.stood is True and not ws.last_crash and ws.convo[-1][0] == npc.name, (ws.stood, ws.last_crash, ws.convo[-1:]))
    check("...the same fields as today but the note, in the same order, and no due line in the request",
          [p for p in today["properties"] if p != "journal_note"] == list(fs.get("properties", {})) and "JOURNAL NOTE DUE" not in on_free[0][1])

    KEPT = f"{npc.name}, the note kept from before."                  # a note already there, in the save and on the scene's person
    for held in (store.load_npc(npc.id), *[n for n in ws.present if n.id == npc.id]):
        regard.own(held, ws.acting).journal_note = KEPT
        store.save_npc(held)
    on_stray = say(npc, "Who keeps the ledgers here?", "A note nobody asked for.")
    check("key on, no note due, a note comes back all the same: the reply stands at the first ask, the reply carries no note, and the note "
          "already kept is unchanged",
          len(on_stray) == 1 and ws.stood is True and ws.convo[-1][0] == npc.name and GOT and GOT[-1][0].journal_note == ""
          and GOT[-1][0].answers(ws.acting)[0].journal_note == "" and note_of(npc) == KEPT,
          (len(on_stray), GOT[-1][0].journal_note if GOT else None, note_of(npc)))

    DUE.add(npc.id)
    on_due = say(npc, "And how long have you been at it?", "{0} at the guild house; has worked here since the floods.".format(npc.name))
    DUE.discard(npc.id)
    ds = on_due[0][2] if on_due else {}
    check("key on, a note due: the field is asked, the request's JOURNAL NOTE DUE line carries the ask, the system prompt is the same unnoted one",
          len(on_due) == 1 and "journal_note" in ds.get("properties", {}) and "JOURNAL NOTE DUE" in on_due[0][1]
          and on_due[0][0] == on_free[0][0] and "journal_note" not in on_due[0][0], (len(on_due), list(ds.get("properties", {}))))
    check("...with the field where today's reply has it", ds == today, sorted(set(ds.get("properties", {})) ^ set(today["properties"])))
    talked = [n for n in TALKED if n.id == npc.id][-1]
    check("...and the note is written to the acting character's view of the person, by their id, and to no other view they hold",
          "since the floods" in note_of(npc) and [w for w, r in talked.regard.items() if "since the floods" in (r.journal_note or "")] == [ws.acting],
          {w: r.journal_note for w, r in talked.regard.items()})

    # a second kind of townsperson: the guild master
    c_free = say(clerk, "Is there work on the board today?")
    DUE.add(clerk.id)
    c_due = say(clerk, "Who signs off the contracts here?", NOTE.format(name=clerk.name))
    DUE.discard(clerk.id)
    check("another townsperson, the guild master: no field when none is due, the field and the note written when one is",
          len(c_free) == 1 and len(c_due) == 1 and "journal_note" not in c_free[0][2]["properties"] and "journal_note" in c_due[0][2]["properties"]
          and note_of(clerk).startswith(clerk.name), ([len(c_free), len(c_due)], note_of(clerk)))

    # a line that may promise: the promised form, with no note unless due
    p_free = say(npc, "I promise I will bring the ledger back by nightfall.")
    check("key on, a line that may promise and no note due: what was promised is asked, the note is not",
          len(p_free) == 1 and "they_promised" in p_free[0][2]["properties"] and "journal_note" not in p_free[0][2]["properties"],
          list(p_free[0][2]["properties"]) if p_free else None)

    # the one-speaker reply through converse_many: no note is due there, so none is asked
    del REQ[:]
    life.converse_many(store.load_npc(npc.id), store, ws.world, ws.catalog, [], [(ws.acting, "the stranger", "Good evening.")])
    check("one speaker through converse_many with the key on: the plain reply, no field and no standing rule",
          len(REQ) == 1 and "journal_note" not in REQ[0][2]["properties"] and REQ[0][0] == getattr(prompts, "CONVERSATION_SYSTEM_UNNOTED", None),
          len(REQ))
finally:
    reply.R["note_when_due"] = False
    del ws.note_due
    W.converse = real_converse
    stub.reply_extra = stub.plan = None

game.close()
print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
