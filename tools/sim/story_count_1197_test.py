"""(f1197, f1219) The story check in play (engine/story_count.py): what an input showed the player is handed to the reader with what the
engine recorded of that input, on a background thread, once the input has ended; the finds go to a file beside the turn log. It only
counts: the save, the ledger, the calls and the page are as they were without it, the next input stops a reading still under way, and a
fault in it never touches the turn. The reader here is a stand-in: how well the real one reads is tools/story_check_score.py's matter.
Run: python tools/sim/story_count_1197_test.py"""
import json
import sys
import threading
import types

sys.path.insert(0, ".")
import simlib

stub = simlib.Stub("warrior", 5)
simlib.install(stub)
stub.a_AuditVerdict = lambda u, k: {"matches": True, "reason": "it matches"}
SHOWN = simlib.quiet_console()
import config
from engine import actor, combat, crashlog, ledger, leveling, story_count, turnlog
from llm import backend
from llm.errors import Cancelled, Failure
from npc.models import NPC
from scenes.combat_scene import CombatScene

bad = []


def check(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name + ("" if ok else f"  {detail}"))
    if not ok:
        bad.append(name)


READ = []                                                                # what the reader was handed: (text, record, speaker, its lane)


def took(text, rec, speaker, stopped=None):
    READ.append((text, rec, speaker, backend.current_lane()))
    return [{"verdict": "unbacked", "kind": "item", "who": speaker, "thing": "a wool blanket", "words": text}] if "blanket" in text else []


HELD = []                                                                # (f1227) what was asked about as carried: (text, the finds it had)


def carries(text, rec, speaker, known=(), stopped=None):
    HELD.append((text, list(known), len(READ)))
    return [{"verdict": "unbacked", "kind": "holding", "who": "the player", "thing": "a wool blanket", "words": text}] if "blanket" in text and rec["pack"] is not None else []


reading = types.SimpleNamespace(here=lambda: True, read=took, holding=carries)
no_model = story_count.reader().here()
story_count.reader = lambda: reading
check("with a stand-in for the model there is nobody to read", no_model is False, no_model)

g = simlib.campaign("story_count_1197", seed=5, location="parth", minutes=600)
ws = g.scene
leveling.level_up(ws.player.character, 5)
ws.player.character.coins = 100000
herb = NPC(id="herb1", name="Tam Reed", people="human", role="herbalist", location="parth", traits=[], trust=50)
ws.store.save_npc(herb)
g.store.save_player(ws.player)
ws.enter("parth")
CALLS = []


def tell(text):
    stub.a_Narration = lambda u, k: (CALLS.append(text), {"text": text})[1]


def rows(path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()] if path.exists() else []


def counted():
    """The rows of the story check's own file, the reading under way let finish."""
    if job := ws.session.story_reading.get(ws.acting):
        job["thread"].join(20)
    return rows(turnlog.path().with_name(story_count.LOG))


def played(line, plan, text):
    """The input's row in the turn log, and what the check counted of it, with this passage told in it."""
    ws.present, ws.residents = [herb], [herb]
    stub.plan = plan
    tell(text)
    CALLS.clear()
    READ.clear()
    had = len(counted())
    ws.play(line)
    got = counted()[had:]
    return rows(turnlog.path())[-1], (got[0] if got else None)


def recorded(line, plan, text):
    played(line, plan, text)
    return READ[0][1] if READ else {}


BUY = [{"kind": "buy", "ware": "healing draught", "target": herb.id}]
LOOK = [{"kind": "look"}]

# ---- the record an input leaves
rec = recorded("I buy a healing draught.", BUY, "Tam Reed slides a healing draught across the counter to you.")
check("a buy: what was paid, what came, what the pack holds, where it was", any(r["kind"] == "paid" and r["amount"] > 0 for r in rec["rows"])
      and {"flow": "in", "what": "healing draught", "count": 1} in rec["moves"] and any("healing draught" in p for p in rec["pack"])
      and any(s.startswith("In the player's purse: ") for s in rec["scene"]) and rec["scene"][0].startswith("Place: ") and rec["player_line"] == "I buy a healing draught.", rec)
rec = recorded("I drop my golden crown.", [{"kind": "drop", "item": "golden crown"}, *LOOK], "You set the golden crown down on the cobbles.")
check("a refused drop: the step, named by what it was after", any(r["kind"] in ("refused", "failed", "not_done") and "golden crown" in r.get("what", "") for r in rec["rows"])
      and not rec["moves"], rec)
rec = recorded("I look around.", LOOK, "The rain comes on.")
check("a look: nothing moved", not rec["moves"] and not any(r["kind"] in ("paid", "received") for r in rec["rows"]) and rec["fight"] is None, rec)

# ---- the row it writes, and the row it leaves alone
row, got = played("I look around.", LOOK, "Tam Reed looks up and hands you a wool blanket.")
check("a find is logged with who, the kind and the thing, beside the turn log", got and got["finds"][0]["thing"] == "a wool blanket" and got["read"] == got["shown"] >= 1
      and got["turn"] == ws.store.meta.turn and "seconds" in got, got)
check("...and with which passage of the turn's row it is in, and who spoke it", got and got["finds"][0]["speaker"] == "" and "wool blanket" in story_count.words_of(
      [s for s in row["shown"] if s["kind"] in turnlog.PROSE][got["finds"][0]["passage"] - 1])[0], (got, row))
check("...and the turn's own row has nothing of it, nor is a word of the passage changed", "story_check" not in row
      and any("hands you a wool blanket" in s["text"] for s in row["shown"]), row)
last = [h for h in HELD if "wool blanket" in h[0]][-1:]
check("(f1227) what the player is told to carry is looked for once every passage has been read, with what was found in it already", last and last[0][2] == len(READ)
      and [f["kind"] for f in last[0][1]] == ["item"] and "holding" in [f["kind"] for f in got["finds"]] and got["pack_read"] == got["shown"], (last, got))
check("...read off the turn's own lane", READ and {r[3] for r in READ} == {"background"}, READ)

# ---- a person's reply: the speaker is who the reader is told of
shown = {"kind": "speech", "text": '(Tam Reed pushes a clay cup across to you.)\nTam Reed: "Drink up."'}
check("a person's reply is read with who spoke it", story_count.words_of(shown) == ('(Tam Reed pushes a clay cup across to you.)\n"Drink up."', "Tam Reed"),
      story_count.words_of(shown))
check("...a companion's, written with no marks, too", story_count.words_of({"kind": "speech", "text": "Tam Reed: Drink up."}) == ('"Drink up."', "Tam Reed"))
check("...and the narrator is nobody", story_count.words_of({"kind": "narration", "text": "Note: the rain comes on."}) == ("Note: the rain comes on.", ""))

# ---- a fight: its state as the input leaves it
ws.enter("greywood")
beast = ws.world.bestiary["wolf"]
stub.a_CombatIntent = lambda u, k: {"kind": "attack", "target": "e1"}


def wolf(hp):
    ws.combat = CombatScene.begin(ws, beast, [combat.fighter_from_creature(beast, 2, "normal", "e1", "wolf 1", "near")], "In the trees,")
    ws.combat.fight.get("e1").hp = hp
    ws.store.save_combat(ws.combat.to_json())


DEAD = "The wolf hits the ground with a dull thud and lies still."
stub.a_CombatNarration = stub.a_Narration
wolf(4000)
rec = story_count.record(ws, ws.acting, story_count.opened(ws, ws.acting))
side = types.SimpleNamespace
own = side(side="ally", id="ally_h1", alive=False, counters={}, surrendered=False, fled=False, unconscious_round=0)
check("one of the player's own who falls is down, and dead only once the engine says that they died",
      [story_count._state(own), story_count._state(own, died={"ally_h1"}), story_count._state(side(**{**vars(own), "counters": {"dead": 1}})), story_count._state(side(**{**vars(own), "side": "enemy"}))] == ["down", "dead", "dead", "dead"])
check("a foe on its feet is recorded so", [f["state"] for f in rec["fight"]["foes"]] == ["standing"] and not rec["fight"]["over"], rec["fight"])
wolf(1)
for _ in range(8):
    if ws.combat is None:
        break
    tell(DEAD)
    READ.clear()
    ws.play("I strike at the wolf.")
counted()
check("the blow that ends the fight: the reader is handed the passage and the dead", ws.combat is None and READ and any("thud" in r[0] for r in READ)
      and [f["state"] for f in READ[0][1]["fight"]["foes"]] == ["dead"], READ)
turnlog.begin()
wolf(1)
over = ws.combat.fight
over.get("e1").hp = 0
story_count.fight_ended(over)
ws.combat = None
rec = story_count.record(ws, ws.acting, {**story_count.opened(ws, ws.acting), "fight": actor.registers().open_turn["story_fight"]})
check("a fight that ended in the input is recorded with its dead", rec["fight"]["over"] and [f["state"] for f in rec["fight"]["foes"]] == ["dead"], rec["fight"])
turnlog.end()
ws.store.save_combat(None)
later = story_count.opened(ws, ws.acting)
ws.store.meta.minutes += 30
rec = story_count.record(ws, ws.acting, later)
check("the dead of an earlier fight are in the record of the place", rec["fight"] is None and any("dead" in s for s in rec["scene"]), rec)

# ---- what goes out of the pack with no transfer written is known by the pack
had = story_count.opened(ws, ws.acting)
rec = story_count._moves(ws, ws.acting, had["pack"] + type(had["pack"])({"apple": 2}), had["pack"])
check("a thing gone from the pack without a transfer has gone", {"flow": "out", "what": "apple", "count": 2} in rec, rec)

# ---- (f1226) a find is named after it was taken: it came once, under the name it bears
from engine import items
held = ws.player.character.inventory[0]
had, kept_ops = story_count._pack(ws, ws.acting), ws.line_ops
had[items.display_name(held)] -= held.quantity
ws.line_ops = [types.SimpleNamespace(transfers=[(ws.acting, "in", f"plain find x{held.quantity}", {"item": held.uid})])]
came = story_count._moves(ws, ws.acting, had, story_count._pack(ws, ws.acting))
ws.line_ops = kept_ops
check("a find named after it was taken came once, under its name", came == [{"flow": "in", "what": items.display_name(held), "count": held.quantity}], came)
signed = {"kind": "speech", "text": 'On the slate: PAID.\nOda: "That settles it."\nShe taps the chalk.'}
check("the speaker is who the words are given to, not what stands before a colon above them", story_count.words_of(signed)[1] == "Oda", story_count.words_of(signed))
check("...and words that come with no marks still have their speaker", story_count.words_of({"kind": "speech", "text": "Sel Marr: Over here."})[1] == "Sel Marr")

# ---- it only counts: the same inputs from the same start, with it and without it
real = story_count.position


def three_inputs(name):
    global ws
    ws = simlib.campaign(name, seed=7, location="parth", minutes=600).scene
    ws.player.character.coins = 5000
    ws.store.save_npc(herb)
    ws.store.save_player(ws.player)
    ws.enter("parth")
    out = []
    for line, plan, text in (("I look around.", LOOK, "Tam Reed presses a wool blanket into your arms."), ("I buy a healing draught.", BUY, "Tam Reed sets three healing draughts in front of you."),
                             ("I look around.", LOOK, "The rain comes on.")):
        r, got = played(line, plan, text)
        c = ws.player.character
        out.append((len(CALLS), [(s["kind"], s["text"]) for s in r["shown"]], [(i.name, i.quantity) for i in c.inventory], c.coins, ws.minutes,
                    [{k: v for k, v in x.items() if k not in ("op", "item", "lots", "quantities")} for x in ledger.last()]))
        found.append(got)
    return out


found = []
with_it = three_inputs("story_count_1197_with")
story_count.position = lambda ws, phase: None
without = three_inputs("story_count_1197_without")
story_count.position = real
check("the save, the ledger, the calls and the page are the same with it and without it", with_it == without,
      [(a, b) for a, b in zip(with_it, without) if a != b])
check("...while it read all three and found the blanket", all(found[:3]) and found[0]["finds"] and not any(found[3:]), found)

# ---- the next input stops a reading still under way, and closing the campaign does
started, go = threading.Event(), threading.Event()


def slow(text, rec, speaker, stopped=None):
    started.set()
    go.wait(20)
    if stopped():
        raise Cancelled("stopped")
    return []


reading.read = slow
for how, act in (("the next input", lambda: ws.play("#time")), ("closing the campaign", lambda: ws.session.close())):
    n = len(rows(turnlog.path().with_name(story_count.LOG)))
    started.clear(), go.clear()
    stub.plan = LOOK
    tell("The rain comes on.")
    ws.play("I look around.")
    check(f"the input is over while its passage is still being read ({how})", started.wait(20) and ws.stood is True and ws.acting in ws.session.story_reading)
    job = ws.session.story_reading[ws.acting]
    threading.Timer(0.2, go.set).start()
    act()
    job["thread"].join(20)
    got = rows(turnlog.path().with_name(story_count.LOG))[n:]
    check(f"...{how} stops it, and it is counted as not read", job["stop"].is_set() and got and got[0]["read"] < got[0]["shown"], got)
reading.read = took

# ---- (f1220) what the game holds from before, which a passage may well speak of
from engine import memory, quests
ws = simlib.campaign("story_count_1220_known", seed=11, location="parth", minutes=600).scene
who, other = ws.acting, "somebody_else"
friend = NPC(id="oda_fenn", name="Oda Fenn", people="human", role="baker", location="parth", epithet="the baker")
memory.keep(friend, "{them} carried flour sacks in from the rain.", day=1, turn=1, kind="experienced", subject=who)
memory.keep(friend, "{them} broke a jar.", day=1, turn=1, kind="experienced", subject=other)
memory.keep(friend, "{them} is said to be a duke.", day=1, turn=1, kind="heard", subject=who, source="town")
ws.present = [friend]
ws.player.party = [{"id": "jor", "name": "Jorwin Elmcote", "role": "striker", "level": 2, "active": True}]
ws.player.quests = [quests._quest("materials", "F", "Bring 3 wool cloth", ws.minutes, material="wool_cloth", count=3)]
known = story_count._known(ws, who, {"untold": ["The mill has burned down."]}, story_count._party(ws, who))
check("the record names who travels with the player", "With the player: Jorwin Elmcote." in known, known)
check("...how far a job has come", any("Bring 3 wool cloth" in s and "0/3" in s for s in known), known)
check("...what a person here has lived with this character, not with another, nor by hearsay",
      any("flour sacks" in s for s in known) and not any("jar" in s or "duke" in s for s in known), known)
check("...and what no passage had told yet", "Shortly before: The mill has burned down." in known, known)
from engine import story_reader
check("...in words the reader knows the player's side by", story_reader.ours({"scene": known}, "Jorwin") and not story_reader.ours({"scene": known}, "Oda Fenn"), known)

# ---- (f1220) a row the engine keeps without a sentence says what its fields hold
say = lambda **row: story_reader.told({"rows": [story_count._named(row)]}, True).split("\n")[1]
check("a sighting names what was seen, and a quarry lost that it was lost", (say(kind="found", species="Draft Horse", quarry_stage="sight", count=1), say(kind="happened", species="Grey Wolf", quarry_stage="lost_tracks", count=2))
      == ("- found: Draft Horse sight 1", "- happened: Grey Wolf lost tracks 2"), say(kind="happened", species="Grey Wolf", quarry_stage="lost_tracks", count=2))
check("a try that failed names the try", story_reader.step_name(story_count._named({"kind": "failed", "attempt": "attentive_watch", "degree": "miss"})) == "attentive watch")
check("a row with a sentence of its own keeps it", say(kind="found", say="You find a brass key.", facts={"what": "brass key"}) == "- You find a brass key.")

# ---- (f1220) a reading that ends late touches nothing of what came after it
started.clear(), go.clear()
reading.read = slow
stub.plan = LOOK
tell("The rain comes on.")
ws = simlib.campaign("story_count_1197_late", seed=8, location="parth", minutes=600).scene
ws.enter("parth")
ws.play("I look around.")
late, held, there = ws.session.story_reading[ws.acting], turnlog.path(), len(rows(turnlog.path().with_name(story_count.LOG)))
started.wait(20)
kept_path, turnlog.path = turnlog.path, lambda: held.with_name("elsewhere") / "turns.jsonl"
story_count.stop(ws.session)
go.set()
late["thread"].join(20)
turnlog.path = kept_path
check("its row goes beside the turn log it was read under, though the log has moved since",
      len(rows(held.with_name(story_count.LOG))) == there + 1 and not (held.with_name("elsewhere") / story_count.LOG).exists())
reading.read = lambda text, rec, speaker, stopped=None: None
r, got = played("I look around.", LOOK, "The rain comes on.")
check("a passage whose reading was cut off is not counted as read", got and got["shown"] and got["read"] == 0, got)
reading.read = took
lanes = set()
reading.read = lambda *a, **k: lanes.add(ws.session.story_reading[ws.acting]["lane"]) or []
for _ in range(2):
    played("I look around.", LOOK, "The rain comes on.")
check("each input's reading has calls of its own to cancel", len(lanes) == 2, lanes)
reading.read = took

config.STORY_CHECK, asked_for = "off", config.STORY_CHECK
r, got = played("I look around.", LOOK, "Tam Reed looks up and hands you a wool blanket.")
config.STORY_CHECK = asked_for
check("switched off, nothing is read and nothing is logged", got is None and r["shown"], got)
from llm import backend, llama
real_facts, by_hand = backend.facts, llama.LlamaServer(llama.Server(9), None)
backend.facts = by_hand.facts
r, got = played("I look around.", LOOK, "Tam Reed looks up and hands you a wool blanket.")
backend.facts = real_facts
check("(f1226) a model nobody can take the card back from is not asked", got is None and r["shown"], got)
started.clear(), go.clear()
reading.read = slow
stub.plan = LOOK
tell("The rain comes on.")
ws.play("I look around.")
job = ws.session.story_reading[ws.acting]
started.wait(20)
config.STORY_CHECK = "off"
ws.play("#time")
config.STORY_CHECK = asked_for
go.set()
job["thread"].join(20)
reading.read = took
check("...and a reading under way ends at the next input, though the check was switched off since", job["stop"].is_set())
ends = [threading.Thread(target=lambda: None) for _ in range(40)]
adds = [threading.Thread(target=lambda t=t: (t.start(), ws.session.own(t))) for t in ends]
wait = threading.Event()
alive = threading.Thread(target=wait.wait, daemon=True)
alive.start(), ws.session.own(alive)
[t.start() for t in adds], [t.join() for t in adds]
check("...and a thread of the campaign's still running is never lost among those that ended", alive in ws.session.threads())
wait.set()
two = {w: {"stop": threading.Event(), "thread": threading.current_thread(), "lane": f"test:{w}"} for w in ("one", "other")}
of_both = types.SimpleNamespace(story_reading=dict(two))
story_count.stop(of_both, "one")
check("one character's next input stops their own reading, not another's", two["one"]["stop"].is_set() and not two["other"]["stop"].is_set() and list(of_both.story_reading) == ["other"])
unborn = {"stop": threading.Event(), "lane": "x", "thread": threading.Thread(target=lambda: None)}
of_both.story_reading["third"] = unborn
story_count.stop(of_both, "third")
check("(f1227) a reading told to stop before its thread has started will stop all the same", unborn["stop"].is_set())
story_count.stop(of_both)
check("...and closing the campaign stops everyone's", two["other"]["stop"].is_set() and not of_both.story_reading)

# ---- what goes wrong with it stays with it
ws = simlib.campaign("story_count_1197_faults", seed=9, location="parth", minutes=600).scene
ws.enter("parth")
faults = len(crashlog.SESSION)
real, story_count.record = story_count.record, lambda *a: 1 / 0
r, got = played("I look around.", LOOK, "The rain comes on.")
story_count.record = real
check("a fault in it is written down and the turn stands", ws.stood is True and got is None and r["shown"]
      and any(e.get("where") == "story_count" for e in crashlog.SESSION[faults:]), (ws.stood, r))


def gone(*a, **k):
    raise Failure("unreachable", "gone")


reading.read, faults = gone, len(crashlog.SESSION)
r, got = played("I look around.", LOOK, "The rain comes on.")
check("a model that cannot be reached leaves the passage unread, and is no fault of the game's", got and got["read"] == 0 and len(crashlog.SESSION) == faults, (got, crashlog.SESSION[faults:]))
reading.read = took


def cut_short(error):
    def holds(*a, **k):
        raise error
    return holds


for how, error in (("the next input stops it", Cancelled("stopped")), ("the model goes", Failure("unreachable", "gone"))):
    reading.holding, faults = cut_short(error), len(crashlog.SESSION)
    r, got = played("I look around.", LOOK, "Tam Reed hands you a wool blanket.")
    check(f"(f1227) where {how} on the way to what the player carries, the rest of the reading stands", got and got["read"] == got["shown"] and got["pack_read"] == 0
          and [f["kind"] for f in got["finds"]] == ["item"] and len(crashlog.SESSION) == faults, (got, crashlog.SESSION[faults:]))
reading.holding = lambda *a, **k: None
r, got = played("I look around.", LOOK, "Tam Reed hands you a wool blanket.")
check("...and a passage it could not read is not counted as read", got and got["pack_read"] == 0 and got["read"] == got["shown"], got)
reading.holding = carries
me = ws.player_of(ws.acting)
was, me.delve = me.delve, {"dungeon": "a_dark_hole"}
me.field["lit"] = {"dungeon": "a_dark_hole", "until": ws.minutes + 60}
lit = story_count.record(ws, ws.acting, story_count.opened(ws, ws.acting))
me.field["lit"]["until"] = ws.minutes
out = story_count.record(ws, ws.acting, story_count.opened(ws, ws.acting))
me.field.pop("lit"), setattr(me, "delve", was)
check("a light that burns below is had in hand, though it has left the pack; a spent one is not", any("torch" in x for x in lit["held"]) and out["held"] == [], (lit["held"], out["held"]))
from engine import items
held = []
for base in (next(b.id for b in items.CATALOG.values() if b.reach == reach and b.damage == "physical") for reach in ("ranged", "melee")):
    ws.player_of(ws.acting).character.inventory.append(thing := items.make(base, "common", 1))
    held.append((items.display_name(thing), story_count._held(ws, ws.acting)))
    ws.player_of(ws.acting).character.inventory.remove(thing)
check("who has a bow has what it shoots, which no pack lists; a sword brings nothing", len(held[0][1]) == 1 and held[0][0] in held[0][1][0] and "arrows" in held[0][1][0] and held[1][1] == [], held)
reading.here = lambda: False
r, got = played("I look around.", LOOK, "Tam Reed hands you a wool blanket.")
check("with no model to ask nothing is read", got is None and not READ, got)
reading.here = lambda: True
config.TURN_LOG = False
turnlog.begin()
story_count.position(ws, "before")
check("with the turn log off it does nothing", "story_before" not in actor.registers().open_turn, "")
turnlog.end()

# ---- a run's report counts them
sys.path.insert(0, "tools")
import turn_counts
table = turn_counts.told_as_done([{"shown": 2, "read": 2, "pack_read": 1, "finds": [{"kind": "coin", "verdict": "unbacked"}, {"kind": "coin", "verdict": "contradicts"}]},
                                  {"shown": 2, "read": 1, "finds": []}])
check("the report counts what was read and what was not, the turns with a find, and each kind both ways",
      table[0].startswith("3 of 4 passages and replies read in 2 turns; 1 turns") and "looked for in 1." in table[0] and "| coin | 1 | 1 |" in table and "| step | 0 | 0 |" in table and "| holding | 0 | 0 |" in table, table)
check("...and says so when a run was never read, not nought", turn_counts.told_as_done([]) == ["No turn here was read by the story check."])

print(f"\n{len(bad)} failed" if bad else "\nall passed")
sys.exit(1 if bad else 0)
