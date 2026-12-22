"""(f1004) What an act left standing (engine/lasting.py) is told to whoever writes or reads the next line: the narrator, just before
GAME EVENT, and the reader, just before PLAYER TYPED. After "I carve my initials into the table" nothing later spoke of them, for a fact
the engine does not enforce binds only the words of someone who was shown it. Held here, each check named by the fault it catches, on a
door barred, initials cut and a purse hidden; the second character stands beside the first and is told what they can know, no more.
Run: python tools/sim/leaves_told_1004_test.py"""
import re
import sys
from unittest.mock import patch

sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 7)
simlib.install(stub)
SHOWN = simlib.quiet_console()
from core.models import Item
from engine import actor, features, holding, lasting
from ui import console

PLACE = "guild_house"
STANDS = "STANDING HERE (true, and still so):\n"
READS = "STANDING HERE (what earlier acts left; real, and still so):\n"
bad = []
ASKED = []                                  # (the contract's title, the request) of every call, in order


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


def chat(**k):
    ASKED.append((k["format"].get("title"), k["messages"][-1]["content"]))
    return stub.chat(**k)


simlib.stand_in(chat=chat, embed=None)


def act(ws, fn):
    out = []
    with actor.bind(ws.actor), ws.store.character_rows(ws.acting) as saved:
        assert saved
        with ws.operation("test:f1004", "leave a thing") as op:
            out.append(fn())
    assert op.state == "committed", (op.state, op.failure)
    return out[0]


def leave(ws, what, **kw):
    kw = {"on": f"place:{ws.player_of(ws.acting).location}", "at": "", **kw}
    return act(ws, lambda: lasting.leave(ws, ws.acting, what=what, **kw))


def turn(ws, line="I look around.", plan=None):
    """One typed line through the real turn: {the contract's title: the first request made under it}."""
    stub.plan = plan or [{"kind": "look"}]
    start = len(ASKED)
    with actor.bind(ws.actor):
        ws.turn(line)
    got = {}
    for title, text in ASKED[start:]:
        got.setdefault(title, text)
    return got


def asked_of(ws):
    """The same two requests for a character whose whole typed turn is not played yet: made by the scene's own builders."""
    start = len(ASKED)
    with actor.bind(ws.actor), ws.operation("test:f1004", "ask"):
        ws.interpret("I look around.")
        return {"Narration": ws.place_passage_request("Nothing happens.", "", ""), "ActionPlan": dict(ASKED[start:])["ActionPlan"]}


def block(request, head, before):
    """The lines under `head`, when the block ends right where `before` begins; None when it is not there."""
    if head not in request:
        return None
    body = request.split(head, 1)[1].split(before, 1)[0]
    return body.splitlines() if body.endswith("\n") and all(l.startswith("  ") for l in body.splitlines()) else None


def told(request):
    return block(request, STANDS, "GAME EVENT: ")


def read(request):
    return block(request, READS, "PLAYER TYPED: ")


def game(name):
    g = simlib.campaign(name, seed=7, location=PLACE, minutes=120)
    g.scene.enter(PLACE)
    return g


def beside(g, who, location=PLACE):
    other = simlib.copy_for_guest(g.scene.player_of(g.scene.acting), who)
    other.location = location
    g.store.save_player(other, who)
    return g.session.scene(g.catalog, g.store.load_player(who), out=console.channel())


g = game("leaves_told_1004")
ws, store = g.scene, g.store
me = ws.acting
second = beside(g, "rowan")
with ws.operation("test", "stage"):
    doors = features.register(ws, PLACE, "the double doors", "tunnel", "A pair of tall doors.", "known", "authored")

SLID = "A quarterstaff is slid through both door handles, holding the doors shut."
CUT = "Initials are carved into the table by the hearth."
HID = "A purse lies under the third floorboard."
slid = leave(ws, SLID, on=doors.ref, at="the double doors", shuts=True)
cut = leave(ws, CUT, at="the table by the hearth")
hid = leave(ws, HID, at="under the third floorboard", secret=True)
got = turn(ws)
check("the narrator is not told what stands", told(got["Narration"]) == [
    f"  {SLID} (at the double doors)", f"  {HID} (under the third floorboard) (hidden; known only to them)",
    f"  {CUT} (at the table by the hearth)"], got["Narration"])
check("the reader is not told what stands", read(got["ActionPlan"]) == [f"  {SLID} (at the double doors)",
      f"  {HID} (under the third floorboard)", f"  {CUT} (at the table by the hearth)"], got["ActionPlan"][-600:])
check("...or a code of the machinery is shown to either", not any(r in t for r in (slid.ref, cut.ref, hid.ref, "  k1") for t in got.values()))

theirs = asked_of(second)
check("a secret fact is told to one who does not know it", told(theirs["Narration"]) == [f"  {SLID} (at the double doors)",
      f"  {CUT} (at the table by the hearth)"] and read(theirs["ActionPlan"]) == told(theirs["Narration"])
      and not any("floorboard" in t for t in theirs.values()), theirs)

ws = g.reopen(opening=False)
store = g.store
got = turn(ws)
check("what stands is forgotten at a load", told(got["Narration"]) is not None and len(told(got["Narration"])) == 3
      and len(read(got["ActionPlan"])) == 3, got["Narration"])

act(ws, lambda: lasting.end(ws, me, lasting.standing(store, slid.ref)))
got = turn(ws)
check("an ended fact is still told as standing", told(got["Narration"]) == [f"  {HID} (under the third floorboard) (hidden; known only to them)",
      f"  {CUT} (at the table by the hearth)"] and not any(SLID in l for l in read(got["ActionPlan"])), got["Narration"])

# ---- a person bears one, and a loose thing: the words say on whom
who = ws.present[0]
chalk = "A chalk cross is drawn on the coat."
leave(ws, chalk, on=f"npc:{who.id}", at="on the back")
got = turn(ws)
check("a fact on a person does not say whose it is", f"  {chalk} (on {who.label(me)}, on the back)" in told(got["Narration"])
      and f"  {chalk} (on {who.label(me)}, on the back)" in read(got["ActionPlan"]), (told(got["Narration"]), read(got["ActionPlan"])))

# ---- what a fact holds, and what one let go of
c = ws.player_of(me).character
c.inventory, c.coins = [Item(uid="STAFF", base="quarterstaff", name="quarterstaff"), Item(uid="KNIFE", base="dagger", name="dagger")], 5000
act(ws, lambda: store.save_player(ws.player_of(me)))
pack = lambda uid: [next(r for r in holding.reach(ws, me, ("pack",)) if r.id == uid)]
slid = leave(ws, SLID, on=doors.ref, at="the double doors", shuts=True, things=pack("STAFF"))
wedge = leave(ws, "A dagger is wedged under the bench.", things=pack("KNIFE"), coin=300)
act(ws, lambda: lasting.end(ws, me, wedge, things="left"))
got = turn(ws)
HELD, HEAP = f"  {SLID} (at the double doors) (holds quarterstaff)", "  The loose things: dagger, 3 silver. They lie here in the open."
for name, lines in (("narrator", told(got["Narration"])), ("reader", read(got["ActionPlan"]))):
    check(f"the {name} is told that things lie here, or something holds, and not what", lines[0] == HELD and HEAP in lines, lines)
act(ws, lambda: lasting.end(ws, me, lasting.standing(store, slid.ref), things="left"))
got = turn(ws)
check("a heap a second thing falls into is told by the first alone", "  The loose things: dagger, quarterstaff, 3 silver. They lie here in the open."
      in told(got["Narration"]), told(got["Narration"]))

# ---- the cap
shut = leave(ws, SLID, on=doors.ref, at="the double doors", shuts=True)
MARKS = [leave(ws, f"A mark numbered {w} is chalked on the wall.") for w in ("one", "two", "three", "four", "five", "six", "seven")]
got = turn(ws)
most = lasting.L["shown"]["narrator"]
check("more facts than the cap are shown, or the shut way is not first", len(told(got["Narration"])) == most == len(read(got["ActionPlan"]))
      and told(got["Narration"])[0] == read(got["ActionPlan"])[0] == f"  {SLID} (at the double doors)"
      and "numbered seven" in told(got["Narration"])[1], told(got["Narration"]))

# ---- the blocks' size at the caps: the longest sentences, each fact holding as many things as are named
long = lambda i: (f"Sentence {i} of the longest a fact keeps, " + "word after word after word " * 12)[:lasting.L["what_most"] - 1].strip() + "."
named, facts = lasting.L["named_most"], lasting.L["shown"]["narrator"]
c = ws.player_of(me).character
c.inventory = [Item(uid=f"T{i}", base="dagger", name="gravedigger's silver knife") for i in range(named * facts)]
act(ws, lambda: store.save_player(ws.player_of(me)))
reach = {r.id: r for r in holding.reach(ws, me, ("pack",))}
for i in range(facts):
    leave(ws, long(i), at="under the loose floorboard that lies beside the cold hearth", shuts=True, secret=i % 2 == 0,
          source={"seen": [who.id]}, things=[reach[f"T{i * named + k}"] for k in range(named)])
who = store.load_npc(who.id)
blocks = {"narrator": lasting.told(ws, me, "narrator"), "reader": lasting.told(ws, me, "reader"), "speaker": lasting.told_person(ws, who, me)}
sizes = {to: len(b) for to, b in blocks.items()}
check("a block at its caps is longer than the data allows, or the caps were not reached", all(0.6 * lasting.L["block_most"][to] < n <= lasting.L["block_most"][to]
      for to, n in sizes.items()) and all(b.count("knife") == named * lasting.L["shown"][m] for (to, b), m in zip(blocks.items(), ("narrator", "narrator", "speaker"))),
      sizes)
print("     sizes at the caps:", sizes, file=sys.__stdout__)
check("the data's own caps pass the startup check", lasting.problems() == [], lasting.problems())
for wrong in ({"block_most": {**lasting.L["block_most"], "speaker": 900}}, {"shown": {**lasting.L["shown"], "narrator": 60}}, {"block_most": None}):
    said = lasting.problems({**lasting.L, **wrong})
    check(f"a cap past its block's size starts the game ({next(iter(wrong))})", said and all("block_most" in x for x in said), said)
g.close()

# ---- nothing in scope: every request is what it would be had no fact ever been left
LINES = [("I look around.", None), ('"Good day," I say.', [{"kind": "talk", "target": "bude_barwell", "speech": "Good day."}]),
         ("I look around again.", None), ("Goodbye.", None)]


def played(name, elsewhere: bool):
    global stub
    stub = simlib.Stub("warrior", 7)
    simlib.NARR_COUNTER[0] = simlib.MOMENT_COUNTER[0] = 0      # the stand-in's numbered passages begin again
    g = game(name)
    away = beside(g, "rowan", "redstone")
    if elsewhere:
        leave(away, "The lamps of the square are out.", source={"seen": []})
        assert len(g.store.find_entities(kind="fact", state="standing")) == 1
    start = len(ASKED)
    for line, plan in LINES:
        turn(g.scene, line, plan)
    g.close()
    return ASKED[start:]


without = played("leaves_none_1004", False)
for key in (False, True):
    with patch.dict(lasting.L, {"enabled": key}):
        beyond = played(f"leaves_away_1004_{key}", True)
    if key:                                 # (f1007) under the key the narrator is also told the purse: that, and nothing of what stands
        beyond = [(t, re.sub(r"(?m)^(THE PLAYER: [^\n]*?); purse: [^\n;]*$", r"\1", u)) for t, u in beyond]
        beyond = [(t, u.partition("\n\nWHAT THIS EXCHANGE LEAVES")[0]) for t, u in beyond]      # (f1021) and a reply is asked what the talk leaves
    check(f"with nothing standing here a request is not byte for byte what it was (key {'on' if key else 'off'})", beyond == without,
          [(a[0], b[0]) for a, b in zip(beyond, without) if a != b][:4])
check("...and the lines asked the narrator, the reader and a person", {"Narration", "ActionPlan", "NPCReply", "Parting"} <= {t for t, _ in without},
      {t for t, _ in without})
check("...and none of them holds an empty heading", not any("STANDING HERE" in u or "WHAT STANDS HERE" in u for _, u in without))

print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
