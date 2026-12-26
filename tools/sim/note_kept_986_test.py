"""(f986) A journal note a person writes about themselves is kept. The person was saved at the end of their reply (npc/life.py) and the
note written after that, on the copy in memory alone: the save never held it, so the journal never showed it and every later reply was
asked for it again. Kept, a note stays on the page, so it is the one line that was asked for: what a model writes under it is left out.
Held here with the real note_due (scenes/world.py) and read from the save: the note, the trust it was written at and the memories they
held then, the talk's own among them; nothing the reply had saved is lost by it; the journal shows it, after a close too; the next
reply is not asked for one, and with reply.yaml note_when_due on it has no place for one either; what they come to feel or remember
since makes it due again, and the new note takes the old one's place; someone who ends the talk; the decide-then-speak path; a reply
whose turn did not stand leaves none; a note is the acting character's and no other's. Second cases: the guild master, traders in the
square, a second character in a scene of their own; and Maren, whose journal lines are written for her (doc 48): she is asked for none,
and one of hers in the save is passed over.
Run: python tools/sim/note_kept_986_test.py"""
import sys
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 8)
simlib.install(stub)
simlib.quiet_console(("narrate", "say", "note", "ledger", "debug"))
from engine import mentor, regard, reply
from llm.gateway import LLMError
import scenes.world as W

bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


g = simlib.campaign("note_kept_986", minutes=60, location="guild_house")
ws, store = g.scene, g.store
ws.enter(ws.player.location)
REQ, SAVED = [], {}
real = simlib.below()


def chat(**k):
    if k["format"].get("title") in ("NPCReply", "NPCDecision"):
        REQ.append((k["messages"][1]["content"], k["format"].get("properties", {})))
    return real.chat(**k)


simlib.stand_in(chat=chat)
real_converse = W.converse


def converse(npc, *a, **k):
    """The real talk; what it saved of the person is read back before the scene goes on."""
    got = real_converse(npc, *a, **k)
    SAVED[npc.id] = store.load_npc(npc.id).model_dump()
    return got


W.converse = converse


def view(who, char=""):
    return regard.of(store.load_npc(who.id), char or ws.acting)


def named(who, **fields):
    """The acting character knows this person by name, so a note is due while there is none. Returns the saved person."""
    n = store.load_npc(who.id)
    seen = regard.own(n, ws.acting)
    seen.met = seen.name_known = True
    for f, v in fields.items():
        setattr(seen, f, v)
    store.save_npc(n)
    ws.reread_here()
    return store.load_npc(who.id)


def say(who, words, scene=None, **writes):
    """One line said to `who` in play, answered with these fields; the request their reply was asked by, and the fields it asks for."""
    REQ.clear()
    stub.reply_extra, stub.decide_extra = writes or None, {k: v for k, v in writes.items() if k != "speech"} or None
    stub.plan = [{"kind": "talk", "target": who.id, "speech": words}]
    try:
        (scene or ws).turn(f'I say, "{words}"')
    finally:
        stub.plan = stub.reply_extra = stub.decide_extra = None
    return REQ[0] if REQ else ("", {})


def due(asked):
    return "JOURNAL NOTE DUE" in asked[0]


def free(asked):
    """A reply was asked for, and no note of it."""
    return bool(asked[0]) and not due(asked)


def journal(who):
    return [p["line"] for t in ws.journal_data()["groups"] for p in t["people"] if p["name"] == who.name]


def differs(a, b, at=""):
    """Where two records differ, by path."""
    if isinstance(a, dict) and isinstance(b, dict):
        return [d for k in sorted({*a, *b}) for d in differs(a.get(k), b.get(k), f"{at}.{k}" if at else str(k))]
    return [] if a == b else [at]


me = ws.acting
master = next(n for n in ws.present if n.role == "guild_master")
person = sorted((n for n in ws.present if n.role not in ("guild_clerk", "guild_master")), key=lambda n: n.id)[0]

# ---- the note a reply was asked for is in the save, and nothing the reply saved is lost
NOTE = f"{person.name}, found at the guild house; keeps an eye on who comes and goes."
TOLD = "The stranger asked how long I have been here."
before = named(person).memory_total
asked = say(person, "Have you been here long?", journal_note=NOTE, remember=TOLD)
now = store.load_npc(person.id)
check("(a person known by name with no note is asked for one)", due(asked))
check("a note a reply was asked for is in the save after the turn", view(person).journal_note == NOTE, repr(view(person).journal_note))
check("...with the trust they had then, and every memory they held, the talk's own counted",
      (view(person).note_trust, view(person).note_mem) == (view(person).trust, before + 1) and now.memory_total == before + 1,
      (view(person).note_trust, view(person).trust, view(person).note_mem, before, now.memory_total))
check("...and what the talk gave them to remember is there, once", [m.text for m in now.memories].count(TOLD) == 1, [m.text for m in now.memories][-3:])
moved = differs(SAVED[person.id], now.model_dump())
check("keeping it changes nothing else of what the reply had saved", moved == [f"regard.{me}.{f}" for f in ("journal_note", "note_mem", "note_trust")], moved)
check("the journal shows the note", journal(person) == [NOTE], journal(person))
check("by the real rule it is not due again, for the person here and the one in the save",
      not ws.note_due(now) and not any(ws.note_due(n) for n in ws.present if n.id == person.id))

# ---- the next reply is not asked, and with the key on it has no place for one
check("the next reply is not asked for a note", free(say(person, "What do you do all day?")))
reply.R["note_when_due"] = True
try:
    asked = say(person, "Has it been a quiet week?")
    check("...and with note_when_due on it has no place for one", free(asked) and "journal_note" not in asked[1], (due(asked), "journal_note" in asked[1]))
    SIGNS = f"{master.name}, who runs the guild house and signs off its contracts."
    named(master)
    asked = say(master, "Who signs off the contracts here?", journal_note=SIGNS)
    check("a second person, the key still on: asked, given a place for it, and it is in the save",
          due(asked) and "journal_note" in asked[1] and view(master).journal_note == SIGNS, (due(asked), repr(view(master).journal_note)))
    asked = say(master, "Is there much work about?")
    check("...and then neither asked nor given a place", free(asked) and "journal_note" not in asked[1], (due(asked), "journal_note" in asked[1]))
finally:
    reply.R["note_when_due"] = False

# ---- due again when something has changed, and brought up to date over the old one
was = view(master)
named(master, trust=was.trust + ws.NOTE_TRUST_SHIFT)
WARMER = f"{master.name}, the guild master; warmer than at first, and fond of a job done quietly."
asked = say(master, "It is good to see you again.", journal_note=WARMER)
check("a change of heart makes it due, and the request gives the note that was kept", due(asked) and f"The old note was: {SIGNS}" in asked[0])
check("...the new one takes its place in the save, at the trust they have now", view(master).journal_note == WARMER
      and view(master).note_trust == view(master).trust, (repr(view(master).journal_note), view(master).note_trust, view(master).trust))
held = store.load_npc(master.id).memory_total
asked = say(master, "I promise I will bring the ledger back by nightfall.", remember="The stranger asked after the ledger.",
            they_promised="to bring the ledger back by nightfall")
check("...and is not asked for again (a talk that gives them two things to remember)", free(asked) and store.load_npc(master.id).memory_total == held + 2,
      (due(asked), held, store.load_npc(master.id).memory_total))
LEDGER = f"{master.name}, the guild master; waiting on a ledger lent out for a day."
asked = say(master, "I promise I will not forget it.", journal_note=LEDGER, remember="The stranger will not forget the ledger.",
            they_promised="not to forget the ledger")
check("two new memories make it due, and the note counts the two its own talk adds", due(asked) and view(master).journal_note == LEDGER
      and view(master).note_mem == store.load_npc(master.id).memory_total == held + 4, (due(asked), view(master).note_mem, held))
check("...so its own talk does not make it due again", free(say(master, "Who keeps the ledgers here?")))

# ---- the note is its first line: what a model wrote under it never reaches the page (as real replies had it, 2026-12-09 to 12-25)
PLAIN = f"{master.name}, the guild master; slow to praise and quick to pay."
for name, under in (("the reply's next fields", "gives: {}, offers_quest: {}, offers_work: {}"), ("a second try", "Note: " + PLAIN),
                    ("the ask itself", "JOURNAL NOTE DUE: write journal_note now: one plain sentence, under 28 words")):
    was = view(master)
    named(master, trust=was.trust + (ws.NOTE_TRUST_SHIFT if was.trust < 50 else -ws.NOTE_TRUST_SHIFT))
    asked = say(master, "Is there anything new on the board?", journal_note=f"{PLAIN}\n    \n    {under}")
    check(f"{name} written under the note is left out", due(asked) and view(master).journal_note == PLAIN, (due(asked), view(master).journal_note))
was = view(master)
named(master, trust=was.trust + (ws.NOTE_TRUST_SHIFT if was.trust < 50 else -ws.NOTE_TRUST_SHIFT))
asked = say(master, "Is it always this quiet?", journal_note="Empty, as no JOURNAL NOTE DUE is present.")
check("...and a line about the ask is no note: the one kept stands", due(asked) and view(master).journal_note == PLAIN, (due(asked), view(master).journal_note))
LEDGER = PLAIN

# ---- a close and an open
ws = g.reopen()
store = g.store
check("after the game is closed and opened the journal has both notes", journal(person) == [NOTE] and journal(master) == [LEDGER], (journal(person), journal(master)))
check("...and they are not asked for again", free(say(person, "What is new?")))

# ---- in the square: a trader who ends the talk; one who decides, then speaks; a turn that does not stand
ws.enter("trading_square")
trader, other, third = sorted((n for n in ws.present if n.id not in (person.id, master.id)), key=lambda n: n.id)[:3]
named(trader)
CURT = f"{trader.name}, who trades in the square and does not stand about talking."
asked = say(trader, "Do you ever rest?", journal_note=CURT, speech="No. Good day to you, I have work waiting.", intent="leave")
check("someone who ends the talk: the note and their leaving are both in the save", due(asked) and view(trader).journal_note == CURT
      and store.load_npc(trader.id).away_until > ws.minutes, (due(asked), repr(view(trader).journal_note), store.load_npc(trader.id).away_until, ws.minutes))
named(other)
CARTS = f"{other.name}, who trades in the square; knows every cart that comes in."
reply.R["decide_then_speak"] = True
try:
    asked = say(other, "What do you make of the new carts?", journal_note=CARTS)
finally:
    reply.R["decide_then_speak"] = False
check("decided first, then spoken: the note the reading wrote is in the save", due(asked) and view(other).journal_note == CARTS, (due(asked), repr(view(other).journal_note)))


def broken(*a, **k):
    raise LLMError("the passage could not be written")


held = named(third).memory_total
BUSY = f"{third.name}, a busy face in the square."
ws.narrate_dialogue = broken
asked = say(third, "Is it a busy day?", journal_note=BUSY, remember="The stranger asked how the day went.")
del ws.narrate_dialogue
check("a reply whose turn did not stand leaves no note and no memory", due(asked) and ws.stood is False and not view(third).journal_note
      and store.load_npc(third.id).memory_total == held, (ws.stood, repr(view(third).journal_note), store.load_npc(third.id).memory_total, held))
asked = say(third, "Is it a busy day?", journal_note=BUSY)
check("...and the next one is asked for it, and keeps it", due(asked) and view(third).journal_note == BUSY, (due(asked), repr(view(third).journal_note)))

# ---- Maren: her journal lines are written for her
maren = mentor.make_npc(ws.player_of(me), ws.minutes, store.meta.turn, "trading_square")
seen = regard.own(maren, me)
seen.met = seen.name_known = True
store.save_npc(maren)
check("Maren, known by name and with no note, is not asked for one", not ws.note_due(store.load_npc(maren.id)))
seen.journal_note = "Maren Holt, an adventurer in Parth; she waits on a party that is late."
store.save_npc(maren)
check("...and one of hers in the save is passed over for the line written for her", journal(maren) == [mentor.journal_text(ws.player_of(me))]
      and journal(maren)[0] in mentor.M["journal"].values(), journal(maren))

# ---- a second character, in a scene of their own: the note is theirs, and the first's stands as it was
mine = view(third)
store.arm(False)
store.save_player(simlib.copy_for_guest(ws.player_of(me), "vessa"), "vessa")
n = store.load_npc(third.id)
seen = regard.own(n, "vessa")
seen.met = seen.name_known = True
seen.trust = 31
store.save_npc(n)
WARY = f"{third.name}, slow to warm to a stranger; keeps the stall nearest the well."
with store.character_rows("vessa") as bound:
    guest = g.session.scene(g.catalog, store.load_player())
    guest.enter("trading_square")
    asked = say(third, "What do you sell?", guest, journal_note=WARY)
check("(a second character's line is played, and a note of their own is due)", bound and guest.acting == "vessa" and due(asked) and guest.stood is True,
      (bound, guest.acting, due(asked), guest.stood, guest.last_failure))
hers = view(third, "vessa")
check("the second character's note is in the save as theirs, at the trust they have", hers.journal_note == WARY and hers.note_trust == hers.trust != mine.trust,
      (repr(hers.journal_note), hers.note_trust, hers.trust, mine.trust))
check("...and the first's stands as it was", (view(third).journal_note, view(third).note_trust, view(third).note_mem) == (mine.journal_note, mine.note_trust, mine.note_mem)
      and mine.journal_note == BUSY, (view(third), mine))

W.converse = real_converse
g.close()
print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
