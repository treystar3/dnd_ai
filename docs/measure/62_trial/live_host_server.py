"""Host the game's own model server for live R1, outside both repositories.

Run with the trial worktree as the working directory. Starts the server the way main.py does
(runtime.start_for_game: lock, file checks, load, server.json), then waits until the stop file
exists, then stops it the way the game does."""
import os
import sys
import time
from pathlib import Path

TRIAL = Path(r"C:/Users/tstil/.codex/worktrees/meravia-trial-62/dnd_ai")
HERE = Path(__file__).resolve().parent
STOP = HERE / "stop.flag"

os.chdir(TRIAL)
sys.path.insert(0, str(TRIAL))

from llm import runtime  # noqa: E402

ok = runtime.start_for_game(say=lambda line: print("game says:", line, flush=True))
print("started:", ok, flush=True)
if not ok:
    sys.exit(1)
print("server.json:", Path(os.environ["MERAVIA_RUN"]) / "server.json", flush=True)
try:
    while not STOP.exists():
        time.sleep(2)
finally:
    runtime.stop_for_game()
    print("stopped", flush=True)
