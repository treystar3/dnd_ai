"""The model: one local llama-server, asked two ways. `ask` for an answer in a shape (shape.py), `tell` for prose, word by word.
Any GGUF will do. What it runs on is found, not configured: the main game's own runtime/ and models/, or a server already up."""
from __future__ import annotations

import json
import os
import socket
import subprocess
import threading
import time
from collections.abc import Iterator
from contextlib import contextmanager, suppress
from http.client import HTTPConnection, HTTPException, HTTPResponse
from pathlib import Path
from urllib.parse import urlsplit

from fireside import shape

ROOT = Path(__file__).resolve().parent.parent
LOG = Path(__file__).with_name("model.log")
TELLING = {"temperature": 1.0, "top_k": 0, "top_p": 1.0, "min_p": 0.06, "repeat_penalty": 1.0}
RULING = {"temperature": 0.2, "top_k": 0, "top_p": 1.0, "min_p": 0.05, "repeat_penalty": 1.0}
LONG = 4096                                       # tokens. No answer is this long: it is where one that never ends is broken off
STATES = 4                                        # what each slot can go back to, up to 320 MiB of RAM apiece. By itself the server keeps 32
# the tokens a letter is found in
AROUND = ("{0}", " {0}", "{0}{0}", " {0}{0}", "{0}{0}{0}", "{0} ", "{0}\n", "{0}.", "{0},", '{0}"', '"{0}', ".{0}", ",{0}", "({0}")


class Stopped(Exception):
    """Somebody wanted the model for something else."""


class Mind:
    def __init__(self, url: str):
        self.host = urlsplit(url).netloc
        self.line: HTTPConnection | None = None   # to the server, the last there was
        self.stop = threading.Event()             # set while what is being asked is not wanted any more
        self.spent: list[dict] = []               # what each call cost, for whoever wants to look
        self.barred: dict[str, list] = {}
        self.slots = 0

    def ask(self, talk: list[dict], wanted: str, aside: bool = False, **sampling) -> dict:
        """An answer in this shape. Aside is what the table thinks about between the story's own lines: it is read in a slot of its own, so
        the server never has to read the story again because of it."""
        slot = {"id_slot": min(int(aside), self._slots() - 1)}
        return shape.read("".join(self._say(talk, shape.grammar(wanted), shape.DASHES, {**RULING, **slot, **sampling})))

    def tell(self, talk: list[dict], **sampling) -> Iterator[str]:
        """A passage, word by word, up to where the model has done or goes on to the next thing."""
        yield from self._say(talk, shape.PROSE, shape.DASHES + shape.MARKS, {**TELLING, "id_slot": 0, "stop": [*shape.NEXT], **sampling})

    def break_off(self) -> None:
        """Whatever is being asked is not wanted any more. The line is cut, so nobody waits until the server has read to the end."""
        self.stop.set()
        if self.line and (cut := self.line.sock):
            with suppress(OSError):               # it had ended by itself
                cut.shutdown(socket.SHUT_RDWR)

    def without(self, letters: str) -> list:
        """The tokens that would write one of these, barred before one is drawn. The grammar would refuse them too, but each time it refuses
        one the server looks through every token there is, and the player waits."""
        if letters not in self.barred:
            forms, wrong = "\n".join(form.format(c) for c in letters for form in AROUND), shape.wrong(letters)
            with self._post("/tokenize", {"content": forms, "with_pieces": True}) as answer:
                tokens = json.load(answer)["tokens"]
            self.barred[letters] = [[t["id"], False] for t in tokens if isinstance(t["piece"], str) and wrong.search(t["piece"])]
        return self.barred[letters]

    def _slots(self) -> int:
        if not self.slots:
            with self._open("/props") as answer:
                self.slots = json.load(answer)["total_slots"]
        return self.slots

    def _post(self, path: str, body: dict):
        return self._open(path, json.dumps(body))

    @contextmanager
    def _open(self, path: str, body: str = "", timeout: int = 1800) -> Iterator[HTTPResponse]:
        """The server is on this machine, so this goes straight to it, whatever proxy there is for the rest of the world."""
        self.line = line = HTTPConnection(self.host, timeout=timeout)
        try:
            line.connect()
            if self.stop.is_set():                # before there was a line to cut
                raise Stopped
            line.request("POST" if body else "GET", path, body.encode(), {"Content-Type": "application/json"})
            answer = line.getresponse()
            if answer.status != 200:
                raise RuntimeError(f"the model said no: {answer.read().decode(errors='replace')}")
            yield answer
        except (OSError, HTTPException):
            if self.stop.is_set():
                raise Stopped from None
            raise
        finally:
            line.close()

    def _say(self, talk: list[dict], grammar: str, barred: str, settings: dict) -> Iterator[str]:
        body = {"messages": talk, "grammar": grammar, "logit_bias": self.without(barred), "max_tokens": LONG, "stream": True, "cache_prompt": True,
                "chat_template_kwargs": {"enable_thinking": False}, **settings}
        began, ended = time.monotonic(), ""
        with self._post("/v1/chat/completions", body) as answer:
            for line in answer:
                if self.stop.is_set():
                    raise Stopped
                if not line.startswith(b"data: {"):
                    continue
                piece = json.loads(line[6:])
                if "error" in piece:
                    raise RuntimeError(piece["error"].get("message", "the model stopped"))
                for choice in piece.get("choices", ()):
                    ended = choice.get("finish_reason") or ended
                    if words := choice["delta"].get("content"):
                        yield words
                if t := piece.get("timings"):
                    self.spent.append({"read": t["prompt_n"], "kept": t.get("cache_n", 0), "wrote": t["predicted_n"],
                                       "seconds": round(time.monotonic() - began, 1)})
        if self.stop.is_set():
            raise Stopped
        if ended != "stop":
            raise RuntimeError("the model broke off in the middle")

    def awake(self) -> bool:
        try:
            with self._open("/health", timeout=2):
                return True
        except (OSError, HTTPException, RuntimeError):       # not there, or still reading its file
            return False


def wake(port: int = 8127, room: int = 16384) -> tuple[Mind, subprocess.Popen | None]:                  # room: for each of the two slots
    """A mind to talk to: the server named by FIRESIDE_URL, or one started here from the files the main game keeps."""
    if url := os.environ.get("FIRESIDE_URL"):
        return Mind(url), None
    mind = Mind(f"http://127.0.0.1:{port}")
    if mind.awake():
        return mind, None
    model = Path(os.environ.get("FIRESIDE_MODEL") or _first("models", "gemma4-12b-*.gguf"))
    program = _first("runtime", "llama-server.exe" if os.name == "nt" else "llama-server")
    draft = next(model.parent.glob(f"{model.stem.rsplit('-', 1)[0]}-draft-*.gguf"), None)
    drafting = ["--spec-type", "draft-mtp", "--spec-draft-n-max", "3", "--spec-draft-model", str(draft)] if draft else []
    with LOG.open("wb") as log:
        server = subprocess.Popen([str(program), "--model", str(model), "--host", "127.0.0.1", "--port", str(port), "-np", "2", "-c", str(2 * room),
                                   "-b", "1024", "-ub", "1024", "--cache-ram", "0", "--ctx-checkpoints", str(STATES), "--jinja", "--no-webui",
                                   *drafting],
                                  stdout=log, stderr=subprocess.STDOUT)
    while not mind.awake():
        if server.poll() is not None:
            raise SystemExit(f"The model server stopped as it started. The end of what it said ({LOG}):\n\n"
                             + "\n".join(LOG.read_text(encoding="utf-8", errors="replace").splitlines()[-12:]))
        time.sleep(0.5)
    return mind, server


def _first(folder: str, name: str) -> Path:
    """The first such file the main game keeps: the CUDA build before the Vulkan one, both before the processor's, never the drafting model."""
    order = ("cuda", "vulkan", "cpu")
    homes = dict.fromkeys(Path(os.environ.get(f"MERAVIA_{folder.upper()}") or home / folder) for home in _checkouts())
    found = [p for home in homes for p in home.rglob(name) if "draft" not in p.name]
    if not found:
        raise SystemExit(f"No {name} in {' or '.join(map(str, homes))}. Run play.bat once: the main game fetches it. "
                         "Or set FIRESIDE_URL to a server that is up.")
    return min(found, key=lambda p: next((n for n, x in enumerate(order) if x in p.parent.name.lower()), len(order)))


def _checkouts() -> list[Path]:
    """This checkout and, when it is a worktree, the one it was cut from: the model's files are never in git, so only that one has them."""
    link = ROOT / ".git"
    return [ROOT, *([Path(link.read_text(encoding="utf-8").removeprefix("gitdir: ").strip()).parents[2]] if link.is_file() else [])]
