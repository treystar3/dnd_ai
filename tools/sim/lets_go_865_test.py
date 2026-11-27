"""(f865) "let's go" no longer walks the character to the Greywood for them: a line typed at `hunt` in town is read by the one reader,
as every line is. No door of hers takes a setting out first.
Held here, for the class (every line that sets out), not the two lines found:
- at `hunt` in Parth with her beside the character, "I'm ready, let's go" (no place) is not taken before the reader, the character has
  not moved and no walk's minutes passed; "Let's head to the Greywood" reaches the reader and, with the reader's move, the character
  walks as any move walks; a line said to her that names a place ("Maren, let's head to the Greywood") and the quoted one are the
  reader's too;
- the row `mentor_hunt` and its two handlers are gone, and nothing else of hers is: her named and quoted doors, the late pair stand;
- a line to her that is only words and used to read as setting out ("Maren, I'm ready", "Maren, are you ready?") is hers to answer;
- doc 45 rule 8: nothing is stored, what is read is the line. The second character at `hunt` (simlib.stood_beside) is asked for by
  id: "Maren, are you ready?" is hers for the second, a setting out that names the Greywood is the reader's for the second, and the first
  (not at `hunt`) is not moved by either.
Run: python tools/sim/lets_go_865_test.py"""
import sys
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 3)
simlib.install(stub)
import config
import ui.console as uc
SAID = []
uc.put("say", lambda t, s="": SAID.append((s, str(t))))
uc.put("dialogue", lambda b, s, t, a: SAID.append((s, str(t))))
uc.put("npc_says", lambda s, t, g="": SAID.append((s, str(t))))
uc.put("narrate", lambda t: SAID.append(("narrate", str(t))))
uc.put("note", lambda m, *a, **k: SAID.append(("note", str(m))))
uc.put("ledger", lambda *a, **k: None)
uc.put("status_block", lambda *a, **k: None)
uc.put("panel", lambda *a, **k: False)
LOGS = simlib.saves_path("lets_go_865_logs")
LOGS.mkdir(parents=True, exist_ok=True)
for key, fn in (("TURN_LOG_PATH", "turns.jsonl"), ("CRASH_LOG_PATH", "crash.log"), ("PULSE_LOG_PATH", "pulse.jsonl"),
                ("LOG_PATH", "llm_calls.jsonl"), ("SESSION_STATS_PATH", "sessions.jsonl"), ("REFUSALS_LOG_PATH", "refusals.jsonl")):
    setattr(config, key, str(LOGS / fn))
config.AUDIT_ENABLED = False                          # the plan runs as the stub reads it: what matters is who took the line
import json
from pathlib import Path
from engine import mentor
from llm.contracts import ActionIntent as A
from scenes import intercepts
from scenes.world import WorldScene

bad = []
def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok: bad.append(n)


def rows():
    p = Path(config.TURN_LOG_PATH)
    return [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()] if p.exists() else []


TALKED = []


def play(ws, text, plan):
    """One whole turn as the game plays it, the reader stubbed to read `plan`: (handled_by, what she was told)."""
    ws.interpret = lambda t, hint="": [x.model_copy(deep=True) for x in plan]
    TALKED.clear(); SAID.clear()
    n = len(rows())
    ws.play(text)
    got = rows()[n:]
    return (got[-1]["handled_by"] if got else "nothing"), list(dict.fromkeys(TALKED))


def game(name):
    g = simlib.campaign(name, cls="warrior", seed=5, minutes=2040, turn=1, location="parth", char_seed=2)
    ws = g.scene
    ws.enter("parth")
    ws.narrate = lambda e, t="": None
    ws.narrate_with = lambda *a, **k: None
    ws.show_exits = lambda *a, **k: None
    ws.player.mentor.pop("never", None)
    mentor.set_stage(ws.player, "hunt")                # (f862) the old flow carries her in town from the taking on
    ws.mentor_talk = lambda text, who="": TALKED.append(text)
    return g, ws


READY = "I'm ready, let's go"
HEAD = "Let's head to the Greywood"
TALK = [A(kind="talk", target="", speech=READY)]
M = mentor.M

# ---- 1. a setting out at `hunt` in Parth with her beside them reaches the reader
g, ws = game("lets_go_865")
check("(staged) at hunt in Parth, she beside them", mentor.stage(ws.player) == "hunt" and ws.mentor_with_you() and ws.mentor_in_town()
      and ws.player.location == "parth", (mentor.stage(ws.player), ws.player.location))
t0 = ws.minutes
took, told = play(ws, READY, TALK)
check("'I'm ready, let's go' is not taken before the reader: the reader reads it", took == "interpret", took)
check("...the character has not moved", ws.player.location == "parth", ws.player.location)
check("...and no walk's minutes passed (the Greywood is thirty away)", ws.minutes - t0 < 30, ws.minutes - t0)
took, told = play(ws, HEAD, [A(kind="move", destination="greywood", summary=HEAD)])
check("'Let's head to the Greywood' reaches the reader", took == "interpret", took)
check("...and with the reader's move the character walks as any move walks", ws.player.location == "greywood" and ws.minutes - t0 >= 30,
      (ws.player.location, ws.minutes - t0))
g.close()

g, ws = game("lets_go_865_named")
for text in ("Maren, let's head to the Greywood", '"Thanks Maren, let\'s go"'):
    ws.player.location = "parth"
    took, told = play(ws, text, [A(kind="look")])
    check(f"{text!r} reaches the reader: no setting out is done for them", took == "interpret" and ws.player.location == "parth", (took, ws.player.location))
for line in ("Maren, are you ready?", "Maren, I'm ready"):
    ws.player.location = "parth"
    t1 = ws.minutes
    took, told = play(ws, line, [A(kind="look")])
    check(f"{line!r}, only words, is hers to answer through her named door: told the line, no one moves, no walk's minutes",
          took == "mentor_named" and told == [line] and ws.player.location == "parth" and ws.minutes - t1 < 30, (took, told, ws.player.location, ws.minutes - t1))
ws.player.location = "parth"
took, told = play(ws, "when will it be ready?", [A(kind="look")])
check("a question about when something will be ready moves no one", ws.player.location == "parth", ws.player.location)
g.close()

# ---- 2. the names are gone, and only theirs
table = [i.name for i in intercepts.gather(WorldScene)]
check("the row mentor_hunt is gone", "mentor_hunt" not in table, table)
check("the handlers mentor_go_hunt and mentor_sets_out are gone", not hasattr(WorldScene, "mentor_go_hunt") and not hasattr(WorldScene, "mentor_sets_out"))
check("her other doors stand: named, quoted, the late pair, her addressing and her talk", all(n in table for n in
      ("mentor_quoted", "mentor_named", "mentor_quoted_late", "mentor_named_late")) and callable(getattr(WorldScene, "mentor_addressed", None))
      and callable(getattr(WorldScene, "mentor_talk", None)) and bool(WorldScene.FORMS), table)

# ---- 3. rule 8: a second character at `hunt`, the first not; asked for by id
g, ws = game("lets_go_865_second")
other = simlib.stood_beside(ws, "vessa")
mentor.set_stage(ws.player, "")
mentor.set_stage(other, "hunt")
other.location = "parth"
before = (ws.player.location, mentor.stage(ws.player), ws.minutes)
check("(staged) she is beside the second at hunt and not beside the first", ws.mentor_with("vessa") is True and ws.mentor_with(ws.acting) is False)
ARE = "Maren, are you ready?"
check("the second's words to her, once a setting out, are hers to answer", ws.mentor_spoken_to(ARE, "vessa") is True)
check("...and the first's are not hers (she is not beside the first)", ws.mentor_spoken_to(ARE, ws.acting) is False)
check("the second's line that names the Greywood is the reader's, not hers ahead of it", ws.mentor_spoken_to("Maren, let's head to the Greywood", "vessa") is False)
check("the first is not moved, nor their stage, nor the clock", (ws.player.location, mentor.stage(ws.player), ws.minutes) == before, (ws.player.location, ws.minutes))
del ws.player_of
g.close()

print("FAILED: " + ", ".join(bad) if bad else "all ok", file=sys.__stdout__)
sys.exit(1 if bad else 0)
