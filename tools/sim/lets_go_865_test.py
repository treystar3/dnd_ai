"""(f865) "let's go" no longer walks the character to the Greywood for them: a line typed on the first hunt, in town with her beside
them, is read by the one reader, as every line is. No door of hers takes a setting out first, nor (f1059) anything else said beside her.
Held here, for the class (every line that sets out), not the two lines found:
- in Parth with her beside the character, "I'm ready, let's go" (no place) is not taken before the reader, the character has not moved
  and no walk's minutes passed; "Let's head to the Greywood" reaches the reader and, with the reader's move, the character walks as any
  move walks, and she with them;
- a line said to her that names a place ("Maren, let's head to the Greywood"), the quoted one, and those that are only words and once
  read as setting out ("Maren, I'm ready", "Maren, are you ready?") are the reader's too: a word to her moves no one.
Run: python tools/sim/lets_go_865_test.py"""
import json
import sys
from pathlib import Path
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 3)
simlib.install(stub)
import config
simlib.quiet_console(("narrate", "say", "dialogue", "npc_says", "note", "ledger", "status_block"))
config.TURN_LOG_PATH = str(simlib.saves_path("lets_go_865_turns.jsonl"))
config.AUDIT_ENABLED = False                          # the plan runs as the stub reads it: what matters is who took the line

bad = []
def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok: bad.append(n)


def rows():
    p = Path(config.TURN_LOG_PATH)
    return [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()] if p.exists() else []


def play(ws, text, *plan) -> str:
    """One whole turn as the game plays it, the reader stubbed to read `plan`: what the line was handled by."""
    n = len(rows())
    stub.plan = list(plan)
    ws.play(text)
    stub.plan = None
    return (rows()[n:] or [{}])[-1].get("handled_by", "nothing")


g = simlib.campaign("lets_go_865", cls="warrior", seed=5, minutes=2040, location="parth", char_seed=2)
ws = g.scene
ws.enter("parth")
ws.maybe_encounter = lambda *a, **k: False
simlib.goes_along(ws)
READY, HEAD = "I'm ready, let's go", "Let's head to the Greywood"
SAID = [("Maren, let's head to the Greywood", "talk"), ('"Thanks Maren, let\'s go"', "talk"), ("Maren, are you ready?", "talk"), ("Maren, I'm ready", "talk")]
for text, kind in [(READY, "talk"), *SAID]:
    t0 = ws.minutes
    took = play(ws, text, {"kind": kind, "target": "maren", "speech": text})
    check(f"{text!r} is not taken before the reader", took == "interpret", took)
    check("...the character has not moved, and no walk's minutes passed (the Greywood is thirty away)", ws.player.location == "parth" and ws.minutes - t0 < 30,
          (ws.player.location, ws.minutes - t0))
t0 = ws.minutes
took = play(ws, HEAD, {"kind": "move", "destination": "greywood"})
check(f"{HEAD!r} reaches the reader", took == "interpret", took)
check("...and with the reader's move the character walks as any move walks, she with them", ws.player.location == "greywood" and ws.minutes - t0 >= 30
      and any(n.id == "maren" for n in ws.present), (ws.player.location, ws.minutes - t0, [n.id for n in ws.present]))
g.close()

print("FAILED: " + ", ".join(bad) if bad else "all ok", file=sys.__stdout__)
sys.exit(1 if bad else 0)
