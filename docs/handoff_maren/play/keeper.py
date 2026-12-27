"""Harness (pod): one model server kept up for many games. python keeper.py RUN_DIR LOG_DIR   (run from a checkout's root)"""
import os, sys, time, signal
from pathlib import Path
run, logs = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
run.mkdir(parents=True, exist_ok=True); logs.mkdir(parents=True, exist_ok=True)
os.environ["MERAVIA_RUN"] = str(run)
os.environ["MERAVIA_LOGS"] = str(logs)
sys.path[:0] = [os.getcwd(), os.path.join(os.getcwd(), "tools")]
import runtime_cli
server = runtime_cli.load(None, attach=False, out=logs, run_dir=run)
print("READY", server.report(), flush=True)
(run / "ready").write_text("ok")
stop = []
signal.signal(signal.SIGTERM, lambda *a: stop.append(1))
while not stop:
    time.sleep(1)
server.close()
