"""(f1004) What an act left standing is known to the people of the world: whoever speaks is told what stands around them, right before
THEY SAY, and whoever saw it made keeps one memory of it. A witness of a barricade "remembered nothing of it", and a name given to a dog
was answered with "who?". Held here, each check named by the fault it catches, on a chalk mark, a name and a hidden purse; the second
character stands beside the first and is never taken for the one who did it.
Run: python tools/sim/leaves_seen_1004_test.py"""
import sys
from unittest.mock import patch

sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 7)
simlib.install(stub)
SHOWN = simlib.quiet_console()
from core.models import Item
from engine import actor, holding, lasting, memory, reply
from llm.gateway import LLMError
from ui import console

PLACE = "guild_house"
HEAD = "WHAT STANDS HERE (true; you know it):\n"
bad = []
ASKED = []
real = simlib.below()


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


def chat(**k):
    ASKED.append((k["format"].get("title"), k["messages"][-1]["content"]))
    return real.chat(**k)


simlib.stand_in(chat=chat, embed=None)


def act(ws, fn, state="committed"):
    out = []
    with actor.bind(ws.actor), ws.store.character_rows(ws.acting) as saved:
        assert saved
        with ws.operation("test:f1004", "leave a thing") as op:
            out.append(fn())
    assert op.state == state, (op.state, op.failure)
    return out[0] if out else None


def leave(ws, what, **kw):
    kw = {"on": f"place:{PLACE}", "at": "", **kw}
    return act(ws, lambda: lasting.leave(ws, ws.acting, what=what, **kw))


def rows(store, who):
    """Every saved memory of a fact this person holds."""
    return [r for r in memory.records(store, who) if r["about"].startswith("lasting:")]


def stands(request):
    """The lines of WHAT STANDS HERE, when the block is right before what they say; [] when it is not there."""
    head, said, _ = request.partition("\nTHEY SAY")
    if not said or HEAD not in head:
        return []
    return head.split(HEAD, 1)[1].rstrip("\n").splitlines()


def says(ws, npc, line="Good day.", title="NPCReply"):
    """What the request for this person's answer to a typed line says stands."""
    stub.plan = [{"kind": "talk", "target": npc.id, "speech": line}]
    start = len(ASKED)
    ws.turn(f'"{line}" I say.')
    return stands(next(u for t, u in ASKED[start:] if t == title))


def talk(ws, npc, who):
    """The same request, made by the scene's own builder for a character whose whole typed turn is not played yet."""
    from npc import life
    with actor.bind(ws.actor), ws.operation("test:f1004", "ask"):
        args = ws.talk_request(npc, who, "Good day.", convo=[], stance="").args
        args = {k: v for k, v in args.items() if k not in ("decision", "story", "fair")}
        return stands(life.reply_request(npc, ws.store, ws.world, ws.catalog, args.pop("convo"), args.pop("player_text"), **args).prompt.render())


g = simlib.campaign("leaves_seen_1004", seed=7, location=PLACE, minutes=120)
ws, store = g.scene, g.store
ws.enter(PLACE)
me = ws.acting
saw = ws.present[0]
others = [n for n in store.load_npcs(store.list_npcs()) if not n.gone and n.id not in {p.id for p in ws.present}]
if len(others) < 2:                                          # people of other places, met before
    ws.enter("trading_square"), ws.enter("parth"), ws.enter(PLACE)
    for i in range(2 - len(others)):
        twin = store.load_npc(saw.id).model_copy(deep=True, update={"id": f"wren_{i}", "name": f"Wren {i}", "epithet": "the carter",
                                                                    "role": "farmer", "location": "redstone", "memories": []})
        with ws.operation("test", "stage"):
            store.save_npc(twin)
        others.append(twin)
later, away = others[:2]
saw = next(n for n in ws.present if n.id == saw.id)
now, turn_no = ws.minutes, store.meta.turn

CUT = "Initials are carved into the table by the hearth."
DOG = "The grey dog by the door answers to Biscuit."
HID = "A purse lies under the third floorboard."
MARK = "A chalk cross is drawn on the back of the coat."
cut = leave(ws, CUT, at="the table by the hearth")
got = rows(store, saw.id)
check("a person present keeps nothing of it", [(r["kind"], r["text"], r["about"], r["subject"], r["source"], r["importance"], r["minute"], r["times"])
      for r in got] == [("witnessed", f"I saw the stranger do this: {CUT}", f"lasting:{cut.ref}", me, "self", 1, now, 1)], got)
check("a person elsewhere keeps a row", rows(store, later.id) == rows(store, away.id) == [])
check("the row is taken for a thing held to tell", got and not got[0]["about"].startswith(memory.HELD))

dog = leave(ws, DOG)
got = rows(store, saw.id)
check("a second fact counts up on the first one's row, or doubles it", [(r["about"], r["times"]) for r in got]
      == [(f"lasting:{cut.ref}", 1), (f"lasting:{dog.ref}", 1)] and DOG in got[-1]["text"], got)


def failing():
    lasting.leave(ws, me, on=f"place:{PLACE}", at="", what="A bench is turned over.")
    raise LLMError("the model failed")
act(ws, failing, state="rolled_back")
held = next(n for n in ws.present if n.id == saw.id)
check("an act that did not stand is remembered", len(rows(store, saw.id)) == 2 and not any("bench" in m.text for m in held.memories),
      (rows(store, saw.id), held.memories))

# ---- who speaks is told
YES = " (you saw the stranger do it)"
check("a witness who speaks is not told what stands", says(ws, saw) == [f"  {DOG}{YES}", f"  {CUT} (at the table by the hearth){YES}"],
      ASKED[-2][1][-700:])
later.location = PLACE
with ws.operation("test", "come in"):
    store.save_npc(later)
ws.present = [*ws.present, later]
check("one who came later is said to have seen it, or is told nothing", talk(ws, later, me) == [f"  {DOG}", f"  {CUT} (at the table by the hearth)"],
      talk(ws, later, me))

mark = leave(ws, MARK, on=f"npc:{later.id}", source={"seen": [later.id]})
check("one who bears a fact is not told it is on them", f"  {MARK} (on you){YES}" in talk(ws, later, me), talk(ws, later, me))
check("...and keeps it as done to them", [(r["kind"], r["about"]) for r in rows(store, later.id)] == [("experienced", f"lasting:{mark.ref}")],
      rows(store, later.id))
check("...or the one beside them has it under the player's name for them, not their own", later.label(me) != later.name
      and f"  {MARK} (on {later.name})" in talk(ws, saw, me), talk(ws, saw, me))

hid = leave(ws, HID, at="under the third floorboard", secret=True, source={"seen": [saw.id]})
check("a secret is told to one who did not see it made", not any(HID in l for l in talk(ws, later, me)), talk(ws, later, me))
check("...or kept from the one who did", any(HID in l for l in talk(ws, saw, me)), talk(ws, saw, me))
check("...or told them with no word that it is secret", f"  {HID} (under the third floorboard){YES} (done out of sight; you saw it)" in talk(ws, saw, me)
      and sum("out of sight" in l for l in talk(ws, saw, me)) == 1, talk(ws, saw, me))
unseen = leave(ws, "A coin is hidden in the wall.", secret=True, source={"seen": []})
check("...or remembered by one who did not", not any("in the wall" in r["text"] for n in (saw, later) for r in rows(store, n.id)))
act(ws, lambda: [lasting.end(ws, me, lasting.standing(store, f.ref)) for f in (unseen, mark, hid)])

# ---- what a fact holds, and what one let go of
c = ws.player_of(me).character
c.inventory, c.coins = [Item(uid="STAFF", base="quarterstaff", name="quarterstaff"), Item(uid="KNIFE", base="dagger", name="dagger")], 5000
act(ws, lambda: store.save_player(ws.player_of(me)))
pack = {r.id: r for r in holding.reach(ws, me, ("pack",))}
bar = leave(ws, "A quarterstaff is slid through both door handles.", at="the double doors", things=[pack["STAFF"]], shuts=True)
wedge = leave(ws, "A dagger is wedged under the bench.", things=[pack["KNIFE"]], coin=300)
act(ws, lambda: lasting.end(ws, me, wedge, things="left"))
got = talk(ws, saw, me)
check("a person is told that things lie here, or something holds, and not what", got[:2] == [
      f"  A quarterstaff is slid through both door handles. (at the double doors) (holds quarterstaff){YES}",
      "  The loose things: dagger, 3 silver. They lie here in the open."], got)
heap = next(f for f in lasting.here(store, PLACE, me) if f.data.get("loose"))
act(ws, lambda: [lasting.end(ws, me, lasting.standing(store, f.ref)) for f in (bar, heap)])

# ---- a second character beside the first
other = simlib.copy_for_guest(ws.player_of(me), "rowan")
store.save_player(other, "rowan")
second = g.session.scene(g.catalog, store.load_player("rowan"), out=console.channel())
second.present = [n for n in store.load_npcs([saw.id, later.id])]
heard = talk(second, next(n for n in second.present if n.id == saw.id), "rowan")
check("a second character is taken for the one who did it", heard == [f"  {DOG} (you saw it done)", f"  {CUT} (at the table by the hearth) (you saw it done)"], heard)
theirs = act(second, lambda: lasting.leave(second, "rowan", on=f"place:{PLACE}", at="", what="A blue ribbon hangs from the lamp.", source={"seen": [saw.id]}))
check("...or their act is remembered as the first one's", [r["subject"] for r in rows(store, saw.id) if r["about"] == f"lasting:{theirs.ref}"] == ["rowan"],
      rows(store, saw.id))
act(second, lambda: lasting.end(second, "rowan", theirs))
simlib.stood_beside(ws, "rowan", location="redstone")
far = simlib.copy_for_guest(ws.player_of(me), "sorrel")
far.location = "redstone"
store.save_player(far, "sorrel")
third = g.session.scene(g.catalog, store.load_player("sorrel"), out=console.channel())
act(third, lambda: lasting.leave(third, "sorrel", on="place:redstone", at="", what="The lamps of Redstone are out.", source={"seen": []}))
got = lasting.told_person(ws, store.load_npc(away.id), "rowan")
check("one who faces a second character is told what stands around the scene's own", got == HEAD + "  The lamps of Redstone are out.\n", got)
del ws.player_of

# ---- a load
before = rows(store, saw.id)
ws = g.reopen(opening=False)
store = g.store
saw = store.load_npc(saw.id)
ws.present = [n for n in ws.present if n.id != saw.id] + [saw]
check("the memory changes at a load", rows(store, saw.id) == before, (rows(store, saw.id), before))
check("...or what they are told does", talk(ws, saw, me) == [f"  {DOG}{YES}", f"  {CUT} (at the table by the hearth){YES}"], talk(ws, saw, me))

# ---- a face they do not know for the one who did it (c122)
from core.models import PublicPersona
state = ws.player_of(me)
worn = next(it.base for slot, it in state.character.equipment.items())
state.public_persona = PublicPersona(name="Grey Ash", disguise=worn)
masked = leave(ws, "A mask is nailed to the beam.")
got = talk(ws, saw, me)
check("a disguise is given away by what they saw its wearer do before", got == [f"  A mask is nailed to the beam.{YES}", f"  {DOG} (you saw it done)",
      f"  {CUT} (at the table by the hearth) (you saw it done)"], got)
state.public_persona = None
got = talk(ws, saw, me)
check("...or the bare face by what was done in it", got == ["  A mask is nailed to the beam. (you saw it done)", f"  {DOG}{YES}",
      f"  {CUT} (at the table by the hearth){YES}"], got)
act(ws, lambda: lasting.end(ws, me, masked))

# ---- every way a person is asked to speak
with patch.dict(reply.R, {"decide_then_speak": True}):
    says(ws, saw, "What news?", "NPCSpeech")
for title in ("NPCDecision", "NPCSpeech"):
    asked = [u for t, u in ASKED if t.startswith(title)]
    check(f"a person asked by {title} is not told", asked and stands(asked[-1]) == [f"  {DOG}{YES}", f"  {CUT} (at the table by the hearth){YES}"],
          asked and asked[-1][-500:])
says(ws, saw, "One thing more.")
start = len(ASKED)
ws.turn("Goodbye.")
parting = next((u for t, u in ASKED[start:] if t == "Parting"), "")
check("a person parting is not told", len(stands(parting)) == 2, parting[-500:])

# ---- the cap, and an end
for w in ("one", "two", "three", "four"):
    leave(ws, f"A mark numbered {w} is chalked on the wall.")
bar = leave(ws, "A bench is pushed against the door, holding it shut.", shuts=True)
got = talk(ws, saw, me)
check("a person is told more than the cap, or the shut way is not first", len(got) == lasting.L["shown"]["speaker"] and "A bench" in got[0], got)
act(ws, lambda: lasting.end(ws, me, lasting.standing(store, bar.ref)))
check("an ended fact is still told as standing", not any("A bench" in l for l in talk(ws, saw, me)))
check("...or forgotten by the one who saw it", any(r["about"] == f"lasting:{bar.ref}" for r in rows(store, saw.id)))

g.close()
print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
