"""(f996) What somebody was told a line ago was headed "earlier today" in the request they speak from: a line of talk takes two minutes.
A memory from the last few minutes (time_words.yaml just_now) is "just now", whatever the day; the rest, and a line with no `now`,
read as before.
Run: python tools/sim/just_now_996_test.py"""
import re
import sys
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 996)
simlib.install(stub)
simlib.quiet_console()
from engine import clock, memory
from npc import prompts
from npc.models import NPC

bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


NOW = clock.MINUTES_PER_DAY + 500                      # day 2
BOUND = 10                                             # the data's, held by the test itself
npc = NPC(id="wen_996", name="Wen Ost", people="human", role="merchant", location="parth")


def row(minute, words, day=None):
    memory.keep(npc, words, day=clock.day(minute) if day is None else day, turn=1, subject="player", minute=minute)


row(NOW - clock.MINUTES_PER_DAY, "The stranger sold me a pelt.")
row(NOW - 300, "The stranger asked after bread.")
row(NOW - BOUND - 1, "The stranger shut the door.")
row(NOW - BOUND, "The stranger took a seat.")
row(NOW - 2, "The stranger laughed.")
row(NOW, "The stranger paid in old coin.")
memory.keep(npc, "The stranger waved.", day=clock.day(NOW), turn=1, subject="player")     # only the day known


def head(text, part):
    found = [l for l in text.splitlines() if part in l]
    return found[0].strip()[2:].split(":")[0].split(" (")[0] if found else None


got = prompts.memories(npc, NOW)
TODAY = clock.ago_day(clock.day(NOW), NOW, npc.id)
check("the window is the data's", clock.time_words().get("just_now") == {"minutes": BOUND, "say": "just now"}, clock.time_words().get("just_now"))
check("a memory made this minute is just now, not earlier today", head(got, "old coin") == "just now", got)
check("...one from two minutes ago too", head(got, "laughed") == "just now", got)
check("...and one exactly at the bound", head(got, "took a seat") == "just now", got)
check("...one a minute past the bound is not", head(got, "shut the door") == TODAY != "just now", got)
check("...one from this morning reads as before", head(got, "after bread") == TODAY, got)
check("...one from yesterday reads as before", head(got, "a pelt") == clock.ago_day(clock.day(NOW) - 1, NOW, npc.id) != "just now", got)
check("...one whose minute is not known is not just now", head(got, "waved") == TODAY, got)
early = prompts.memories(npc, 3)                        # a campaign's first minutes: an unknown minute (-1) is not "a moment ago"
check("...not even in a campaign's first minutes", head(early, "waved") != "just now", early)
turn = next(t for t in range(60, 3 * clock.MINUTES_PER_DAY) if clock.day(t) > clock.day(t - 1))
npc.memories = []
row(turn - 3, "The stranger went out.")
late = prompts.memories(npc, turn + 3)
check("a few minutes ago across midnight is just now, not yesterday", head(late, "went out") == "just now", late)
npc.memories = []
row(NOW, "The stranger paid in old coin.")
plain = prompts.memories(npc, None)
check("with no `now` every line is headed by its day", "just now" not in plain and f"day {clock.day(NOW)}: The stranger paid" in plain, plain)

# ---- a real talk: what they learned at the first line, in the requests for the second and third
game = simlib.campaign("just_now_996", minutes=600, location="guild_house")
ws, store = game.scene, game.store
ws.enter(ws.player.location)
REQ = []
real = simlib.below()


def chat(**k):
    if k["format"].get("title") in ("NPCReply", "NPCDecision", "NPCSpeech"):
        REQ.append((ws.minutes, k["messages"][-1]["content"]))
    return real.chat(**k)


spy = simlib.stand_in(chat=chat)
who = sorted((n for n in ws.present if n.role not in ("guild_clerk", "guild_master")), key=lambda n: n.id)[0]
ws.present = [store.load_npc(who.id) or who] + [n for n in ws.present if n.id != who.id]
LINES = ["I'll find your lamb for you.", "Fine weather today.", "Quiet in here."]
asked = []
for i, line in enumerate(LINES):
    REQ.clear()
    stub.plan = [{"kind": "talk", "target": who.id, "speech": line}]
    stub.reply_extra = {"they_promised": "to bring back the lost lamb"} if i == 0 else None
    ws.turn(f'I say, "{line}"')
    asked.append(list(REQ))
stub.plan, stub.reply_extra = None, None
spy()
learned = [m for m in store.load_npc(who.id).memories if "lost lamb" in m.text]
check("the first line left them something learned", len(learned) == 1, [m.text for m in store.load_npc(who.id).memories])
for n, label in ((1, "second"), (2, "third")):
    heads = [(at - learned[0].minute, m.group(1)) for at, u in asked[n]
             for m in [re.search(r"- ([^\n:(]+?)(?: \([^\n]*?\))?: [^\n]*lost lamb", u)] if m] if learned else []
    check(f"the request for the {label} line heads it just now", bool(heads) and all(gap > 0 and h == "just now" for gap, h in heads), heads)
game.close()

# ---- the startup check
W = clock.time_words()
check("the data as it stands passes", clock.time_words_problems(W) == [], clock.time_words_problems(W))
for label, value in (("missing", None), ("of 0 minutes", {"minutes": 0, "say": "just now"}), ("with a digit", {"minutes": 10, "say": "1 moment ago"}),
                     ("with an empty wording", {"minutes": 10, "say": " "})):
    bent = {k: v for k, v in W.items() if k != "just_now"}
    if value is not None:
        bent["just_now"] = value
    got = clock.time_words_problems(bent)
    check(f"a just_now {label} is refused at startup", any("just_now" in p for p in got), got)

print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
