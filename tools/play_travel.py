"""(f961) Host the game on this PC for the owner's own phone, over a private Tailscale address (Windows).

The phone shows the window's own pages (ui/gui/travel.py); the game and its model stay here. One host runs at a time, whichever
version started it: they share the folder %LOCALAPPDATA%\\Meravia\\Travel, its lock, its Status.txt and its stop file. Each version's
campaigns are apart; this one's are under main\\.
  pythonw tools/play_travel.py           start (says so if a host is already open)
  pythonw tools/play_travel.py --stop    finish the turn, then close whichever host is open"""
import contextlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time
import traceback

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

FREE_MB = 11000             # what the card must have free before the model is loaded beside anything else on it
LOOK_EVERY = 10.0           # seconds between looks at the connection
STOP_EVERY = 0.25           # seconds between looks for the stop file
LOG_KIB = 1024              # host.log's cap, looked at when a host starts; the one before is kept as host.log.1


class Offline(ValueError):
    """The connection is not there yet, or not any more: looked at again."""


class Refused(ValueError):
    """Only the owner, at the PC, can put it right: the host closes and says why."""


def settings(folder: Path) -> dict:
    """The game as it ships: none of the owner's DND_ trial settings, and saves, logs and run files the desktop game never reads."""
    env = {k: v for k, v in os.environ.items() if not k.startswith("DND_")}
    here = (ROOT / "models").is_dir() and (ROOT / "runtime").is_dir()
    library = ROOT if here else ROOT.parents[1] / "dnd_ai"      # a worktree reads the main folder's model files
    own = folder / "main"
    env.update(PYTHONUTF8="1", MERAVIA_MODELS=str(library / "models"), MERAVIA_RUNTIME=str(library / "runtime"),
               MERAVIA_SAVES=str(own / "campaigns"), MERAVIA_LOGS=str(own / "reports"), MERAVIA_RUN=str(own / "run"))
    return env


def identity(status: dict, folder: Path) -> tuple[str, str]:
    """This PC's private address and the account it belongs to. The first start pins them: another account never gets the games."""
    pc = status.get("Self") or {}
    user = str(pc.get("UserID", ""))
    login = ((status.get("User") or {}).get(user) or {}).get("LoginName")
    host = (pc.get("DNSName") or "").rstrip(".")
    if (status.get("BackendState") != "Running" or not pc.get("Online") or not pc.get("ID")
            or not login or not host.endswith(".ts.net")):
        raise Offline("Connect this PC to Tailscale.")
    pin = folder / "computer.json"
    address = [host, pc["ID"], user]
    if not pin.exists():
        with pin.open("x", encoding="utf8") as f:
            json.dump(address, f)
    try:
        pinned = json.loads(pin.read_text(encoding="utf8"))
    except ValueError as e:
        raise Refused(f"{pin} is damaged, so this PC's account cannot be checked.") from e
    if pinned != address:
        raise Refused("Sign back into the original Tailscale account on this PC.")
    return host, login


def route(serving, port: int) -> list[str]:
    if serving != {}:
        raise Refused("An existing Tailscale service needs attention. It was left alone.")
    return ["serve", "--https=443", f"http://127.0.0.1:{port}"]


def attached(serving: dict, authority: str, port: int) -> bool:
    for mapping in (serving, *(serving.get("Foreground") or {}).values()):
        web = (mapping.get("Web") or {}).get(authority + ":443", {})
        if web.get("Handlers", {}).get("/", {}).get("Proxy") == f"http://127.0.0.1:{port}":
            return True
    return False


def output(*args) -> bytes:
    return subprocess.check_output(args, stdin=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                                   creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0), timeout=12)


def resources() -> tuple[bool, int]:
    """Whether a model server already runs on this PC, and the card's free memory in MB."""
    system = Path(os.environ["SystemRoot"]) / "System32"
    tasks = output(system / "tasklist.exe", "/fi", "IMAGENAME eq llama-server.exe", "/fo", "csv", "/nh")
    free = output(system / "nvidia-smi.exe", "--query-gpu=memory.free", "--format=csv,noheader,nounits")
    return b"llama-server.exe" in tasks.lower(), int(free.splitlines()[0])


class Model:
    """The game's model, loaded when a game is first opened and kept. Returns "" when it is ready, else what to tell the player."""
    LOST = "The PC could not load its model. See host.log on the PC."

    def __init__(self, start, again, check=resources):
        self.start = start
        self.again = again
        self.check = check
        self.warm = False

    def __call__(self) -> str:
        if self.warm:
            return "" if self.again() else self.LOST
        try:
            other, free = self.check()
        except (OSError, subprocess.SubprocessError, ValueError, IndexError):
            return "The PC could not check its graphics card. Try again in a moment."
        if other:
            return "Another local model is running on the PC. Close it before opening a journey."
        if free < FREE_MB:
            return "The graphics card is busy. Close other games on the PC and try again."
        self.warm = self.start()
        return "" if self.warm else self.LOST


def host(folder: Path, report, log) -> None:
    import atexit
    import main as game_main
    from engine import data_check, turnlog
    from llm import gateway, runtime
    from llm.errors import Failure
    from ui.gui import travel
    if runtime.no_server():
        raise ValueError("The game is in test mode.")
    problems = runtime.runtime_problems(check_files=True) + data_check.check()
    if problems:
        raise ValueError(str(problems[0]))
    game_main.authored()                            # a world that cannot be read is told here, not by a phone page with no game behind it
    gateway.trim_log()                              # (f961) as the desktop's start does (main.py)
    atexit.register(turnlog.write_session_stats)
    ts = str(Path(os.environ["ProgramFiles"]) / "Tailscale" / "tailscale.exe")
    stop = folder / "stop"

    def wake() -> bool:
        return runtime.start_for_game(say=lambda text: print(text, file=log), on_failed=again)

    def again() -> bool:
        if stop.exists():                           # (f961) closing waits for the turn: no new load is begun under it
            return False
        ready = runtime.wake_again()
        if not ready:
            print("The model server could not be loaded again. See main\\reports\\crash.log.", file=log)
        return ready
    game = child = None
    try:
        last = ""
        while not stop.exists():
            try:
                now = json.loads(output(ts, "status", "--json"))
                address = identity(now, folder)
                if game is None:
                    authority, owner = address
                    game = travel.serve(authority, owner, prepare=Model(wake, again))
                elif (authority, owner) != address:
                    raise Refused("The private connection changed.")
                if not child or child.poll() is not None:
                    # (f961) the route is in the foreground, in the Windows job the model is in: nothing of it outlives this program
                    serving = json.loads(output(ts, "serve", "status", "--json"))
                    if child and serving != {}:
                        raise Offline("The route that dropped is still listed.")
                    command = [ts, *route(serving, game.server_port)]
                    child = runtime.spawner().start(command, log)
                if authority not in (now.get("CertDomains") or []):
                    message = "Waiting for Tailscale Serve approval. See host.log on this PC."
                elif (attached(json.loads(output(ts, "serve", "status", "--json")), authority, game.server_port)
                        and child.poll() is None):
                    message = f"Main game ready. Open https://{authority}/ with Tailscale connected."
                else:
                    message = "Connecting Meravia Travel. See host.log on this PC."
            except Refused:
                raise
            except (ValueError, OSError, subprocess.SubprocessError, Failure) as e:
                message = "Waiting for Tailscale to reconnect."
                if message != last:
                    print(f"{type(e).__name__}: {e}", file=log)
            if message != last:
                report(message)
                last = message
            for _ in range(int(LOOK_EVERY / STOP_EVERY)):
                if stop.exists():
                    break
                time.sleep(STOP_EVERY)
    finally:
        report("Closing Meravia Travel. Finishing the current turn.")
        try:
            if child and child.poll() is None:
                child.terminate()
                child.wait(timeout=10)
        finally:
            try:
                if game:
                    game.close()
            finally:
                runtime.stop_for_game()


def tell(message: str) -> None:
    """A start from a shortcut has no console: a small window says why nothing opened."""
    if os.name == "nt":
        import ctypes
        ctypes.windll.user32.MessageBoxW(None, message, "Meravia Travel", 0x40)
    else:
        print(message)


def main(argv: list[str]) -> int:
    folder = Path(os.environ["LOCALAPPDATA"]) / "Meravia" / "Travel"
    folder.mkdir(exist_ok=True, parents=True)
    if argv == ["--stop"]:
        (folder / "stop").touch()
        return 0
    if argv:
        return 2
    from llm import runtime
    lock = runtime.GameLock(folder / "host")
    if not lock.acquire():
        tell("Meravia Travel is already open, or still closing. Use Stop Meravia Travel, wait for Host status to say it has "
             "stopped, then start this version.")
        return 0
    try:
        (folder / "stop").unlink(missing_ok=True)
        kept = folder / "host.log"
        if kept.exists() and kept.stat().st_size > LOG_KIB * 1024:
            with contextlib.suppress(OSError):      # held by another program: kept as it is, and written on
                kept.replace(folder / "host.log.1")
        with kept.open("a", encoding="utf8", buffering=1) as log:
            def report(message):
                line = time.strftime("%Y-%m-%d %H:%M:%S") + "  " + message
                try:
                    print(line, file=log)
                    (folder / "Status.txt").write_text(line + "\n", encoding="utf8")
                except OSError:
                    pass
            shown = sys.stdout, sys.stderr
            try:
                sys.stdout = sys.stderr = log
                report("Starting Meravia Travel, the main game.")
                host(folder, report, log)
                report("Travel host stopped.")
            except Exception as error:
                traceback.print_exc()
                report("Could not host Meravia Travel. " + str(error))
                return 1
            finally:
                sys.stdout, sys.stderr = shown
    finally:
        lock.release()
    return 0


def start(argv: list[str]) -> int:
    """The game reads its settings as its modules load, so they are set before the first of them."""
    if not argv:
        env = settings(Path(os.environ["LOCALAPPDATA"]) / "Meravia" / "Travel")
        os.chdir(ROOT)
        for key in [k for k in os.environ if k.startswith("DND_")]:
            del os.environ[key]
        os.environ.update(env)
    return main(argv)


if __name__ == "__main__":
    raise SystemExit(start(sys.argv[1:]))
