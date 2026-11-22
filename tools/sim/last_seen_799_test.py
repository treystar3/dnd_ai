"""(f799) A person knows how long it has been since they last saw the one in front of them (docs/design/37_prose_the_engine_backs.md,
B; the owner on 2026-11-22, "I approve the recommended answers"). Found in a blind play (docs/play/2026-11-22_blind_first_hour.md):
after a death the player woke at the inn three days on and asked the host "how long was I out?"; the host, told only dated memories
and that the player was "a stranger you have never met", answered "maybe half an hour".
Now the line that says who the player is to a person says, when they last saw them on an earlier day, how long ago that was, in the
game's own time words, and that they do not know where the player has been since. Someone who remembers the player has met them.
The case that found it: the host, who sold the player a meal days ago and never talked with them. Second cases of the kind: one who
last talked with the player two days ago; one who saw them earlier today (nothing said of it); and a true stranger (nothing).
Run: python tools/sim/last_seen_799_test.py"""
import sys
sys.path.insert(0, ".")
import simlib
simlib.install(simlib.Stub("warrior", 1))
from engine import clock, regard
from npc import prompts
from npc.models import NPC, Memory

bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x)
    if not ok:
        bad.append(n)


DAY = clock.MINUTES_PER_DAY
NOW = 10 * DAY + 14 * 60                                          # the afternoon of a day well into the campaign


def person(pid="host"):
    return NPC(id=pid, name="Bram", people="human", role="innkeeper", location="tilted_plough")


host = person()
host.memories = [Memory(day=clock.day(NOW - 3 * DAY), turn=40, text="The stranger bought a hot meal.", subject="player", minute=NOW - 3 * DAY)]
line = prompts._them(host, "player", now=NOW)
check("the case: one who remembers the player has met them", "never met" not in line and "met before" in line, line)
check("...is told how long since they last saw them, in the game's words", "last saw them" in line and clock.ago(NOW - 3 * DAY, NOW, host.id) in line, line)
check("...and that they do not know where the player has been since", "do not know where" in line, line)

talker = person("smith")
regard.meet(talker, "player", NOW - 2 * DAY)
regard.own(talker, "player").last_talk_at = NOW - 2 * DAY
line = prompts._them(talker, "player", now=NOW)
check("one who last talked with the player two days ago is told so", "last saw them" in line and clock.ago(NOW - 2 * DAY, NOW, talker.id) in line, line)

today = person("cook")
regard.meet(today, "player", NOW - 3 * 60)
regard.own(today, "player").last_talk_at = NOW - 3 * 60
line = prompts._them(today, "player", now=NOW)
check("one who saw the player earlier today is told nothing of it", "last saw them" not in line, line)

issuer = person("clerk")
issuer.memories = [Memory(day=clock.day(NOW - 2 * DAY), turn=50, text="The guild says the stranger has taken on my job.", subject="player",
                          kind="heard", source="guild", minute=NOW - 2 * DAY)]
line = prompts._them(issuer, "player", now=NOW)
check("one who only heard of the player has not met them and never saw them", "never met" in line and "last saw" not in line, line)

watcher = person("baker")
watcher.memories = [Memory(day=clock.day(NOW - 2 * DAY), turn=50, text="The stranger broke up a brawl in the square.", subject="player",
                           kind="witnessed", minute=NOW - 2 * DAY)]
line = prompts._them(watcher, "player", now=NOW)
check("one who saw the player and never dealt with them has not met them, and last saw them then", "never met" in line and "last saw" in line, line)

host.memories.append(Memory(day=clock.day(NOW - DAY), turn=60, text="The guild says the stranger went north.", subject="player", kind="heard",
                            source="guild", minute=NOW - DAY))
line = prompts._them(host, "player", now=NOW)
check("one who heard of the player since they last saw them is not told they know nothing of where", "last saw them" in line
      and "do not know where" not in line, line)
host.memories.pop()

line = prompts._knowledge(host, [], [], [], "", NOW, "player")
check("the time reaches a person's request through its callers", "last saw them" in line, line[:300])

stranger = person("guard")
line = prompts._them(stranger, "player", now=NOW)
check("a true stranger is a stranger, with nothing of when", "never met" in line and "last saw" not in line, line)
check("...and with no time given, the line is as it was", "last saw" not in prompts._them(host, "player"), prompts._them(host, "player"))

print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad))
sys.exit(1 if bad else 0)
