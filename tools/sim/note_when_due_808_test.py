"""(f808, f1029) A townsperson's reply has a place for a journal note only when one is due (docs/design/42_the_playable_hour.md 1b; the
first part of docs/design/33_audit_fix_plan/contracts.md CONTRACTS-1; llm/contracts.py reply_contract, npc/life.py converse). The note's
field is in the reply's schema (and so its grammar) only when the scene says a note is due: a contract made for the call, as the decide
path's is (f726), but the other way about: the whole reply is the base and the call's copy skips the field when no note is due. The
system prompt is one, with its standing line about the note, due or not. The speech comes before the note in the answer, so on a first
try it is what it would be with a place for one. A note that comes back when none was asked is dropped by the contract, as a promise not
asked for is (f493): the reply stands. The note is written to the acting character's view of the person, by id, and read here from the
save (f986: it is kept there; tools/sim/note_kept_986_test.py holds the rest of its keeping). f808 had this behind a key, off, with the
standing line out of the prompt as well; f1029 took the key away and left the line.
Run: python tools/sim/note_when_due_808_test.py"""
import sys
sys.path.insert(0, ".")
sys.path.insert(0, "tools")
import simlib
stub = simlib.Stub("warrior", 8)
simlib.install(stub)
SHOWN = simlib.quiet_console(("narrate", "say", "note", "ledger", "debug"))
from engine import data_check, regard, reply
from llm import contracts, gbnf
from npc import life, prompts

bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


# ---- one form and no key
check("the key is gone from reply.yaml and from the engine, and the tables pass their check",
      "note_when_due" not in reply.R and not hasattr(reply, "note_when_due") and reply.problems() == []
      and not [p for p in data_check.check() if "reply" in p.lower()], ("note_when_due" in reply.R, reply.problems()))

# ---- the contract: the note's field only when noted; a note not asked for is dropped, the reply kept
made = getattr(contracts, "reply_contract", None)
RULE = "journal_note: empty unless JOURNAL NOTE DUE"
if made is None:
    check("the reply's contract is made for the call (llm/contracts.py reply_contract)", False)
else:
    quiet, quiet_p = made(False, noted=False), made(True, noted=False)
    check("noted, the contract is the whole reply and the whole promised reply, the same classes",
          made(False, noted=True) is contracts.NPCReply and made(True, noted=True) is contracts.NPCReplyPromised)
    qs, qps = quiet.model_json_schema(), quiet_p.model_json_schema()
    full = [p for p in contracts.NPCReply.model_json_schema()["properties"] if p != "journal_note"]
    check("not noted, its schema and grammar hold no journal_note, and every other field in the same order under the same title",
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

check("there is one system prompt, with its standing line about the note",
      prompts.CONVERSATION_SYSTEM.count(RULE) == 1 and not hasattr(prompts, "CONVERSATION_SYSTEM_UNNOTED"))
whole = contracts.NPCReply.model_json_schema()
order = list(whole["properties"])
check("the speech comes before the note in the answer, so on a first try a place for a note or none cannot change it",
      order[:2] == ["speech", "gesture"] and order.index("journal_note") > max(order.index(k) for k in ("speech", "gesture", "intent", "remember")), order)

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
    """The note the save has on this person, for this character."""
    return regard.of(store.load_npc(who.id), char or ws.acting).journal_note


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
    on_free = say(npc, "Has the road north been quiet?")
    fs = on_free[0][2] if on_free else {}
    check("no note due: the reply's schema and grammar hold no journal_note, the request asks for none, the system prompt is the one there is",
          len(on_free) == 1 and "journal_note" not in fs.get("properties", {}) and "journal_note" not in gbnf.grammar(fs)
          and "JOURNAL NOTE DUE" not in on_free[0][1] and on_free[0][0] == prompts.CONVERSATION_SYSTEM,
          (len(on_free), list(fs.get("properties", {}))))
    check("...and the answer with no note is taken at the first ask: the reply is said, the turn stood",
          ws.stood is True and not ws.last_crash and ws.convo[-1][0] == npc.name, (ws.stood, ws.last_crash, ws.convo[-1:]))
    check("...every field of the whole reply but the note, in the same order",
          [p for p in whole["properties"] if p != "journal_note"] == list(fs.get("properties", {})))

    KEPT = f"{npc.name}, the note kept from before."                  # a note already there, in the save and on the scene's person
    for held in (store.load_npc(npc.id), *[n for n in ws.present if n.id == npc.id]):
        regard.own(held, ws.acting).journal_note = KEPT
        store.save_npc(held)
    on_stray = say(npc, "Who keeps the ledgers here?", "A note nobody asked for.")
    check("no note due, a note comes back all the same: the reply stands at the first ask, the reply carries no note, and the note "
          "already kept is unchanged",
          len(on_stray) == 1 and ws.stood is True and ws.convo[-1][0] == npc.name and GOT and GOT[-1][0].journal_note == ""
          and GOT[-1][0].answers(ws.acting)[0].journal_note == "" and note_of(npc) == KEPT,
          (len(on_stray), GOT[-1][0].journal_note if GOT else None, note_of(npc)))

    DUE.add(npc.id)
    on_due = say(npc, "And how long have you been at it?", "{0} at the guild house; has worked here since the floods.".format(npc.name))
    DUE.discard(npc.id)
    ds = on_due[0][2] if on_due else {}
    check("a note due: the field is asked, the request's JOURNAL NOTE DUE line says what to write, the system prompt is the same",
          len(on_due) == 1 and "journal_note" in ds.get("properties", {}) and "JOURNAL NOTE DUE" in on_due[0][1]
          and on_due[0][0] == on_free[0][0], (len(on_due), list(ds.get("properties", {}))))
    check("...with the field where the whole reply has it", ds == whole, sorted(set(ds.get("properties", {})) ^ set(whole["properties"])))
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
    check("a line that may promise and no note due: what was promised is asked, the note is not",
          len(p_free) == 1 and "they_promised" in p_free[0][2]["properties"] and "journal_note" not in p_free[0][2]["properties"],
          list(p_free[0][2]["properties"]) if p_free else None)

    # the one-speaker reply through converse_many: no note is due there, so none is asked
    del REQ[:]
    life.converse_many(store.load_npc(npc.id), store, ws.world, ws.catalog, [], [(ws.acting, "the stranger", "Good evening.")])
    check("one speaker through converse_many: the plain reply and no field",
          len(REQ) == 1 and "journal_note" not in REQ[0][2]["properties"] and REQ[0][0] == prompts.CONVERSATION_SYSTEM, len(REQ))
finally:
    del ws.note_due
    W.converse = real_converse
    stub.reply_extra = stub.plan = None

game.close()
print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
