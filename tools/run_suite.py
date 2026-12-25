"""Run the simulation tests in tools/sim, several at a time.

  python tools/run_suite.py                 all tests, as many at a time as the machine has room for (f791: two short of its
                                            processors, at least 2 and at most 16)
  python tools/run_suite.py -j 4            4 at a time
  python tools/run_suite.py --passed        exit 0 if a full run passed on the files as they are now, 1 if not (f792: the
                                            stop hook's quick run is skipped then)
  python tools/run_suite.py --only shop,board     tests whose name contains any of these
  python tools/run_suite.py --changed DIR   only the tests a change since DIR (a copy of the last release) touches; a quick
                                            check while building - run the whole suite before shipping
  python tools/run_suite.py --busy          exit 0 if a run holds the suite, 1 if not

(f717) What --changed picks: a test that ran, the last time it passed, a function whose code changed, is new or is gone (comments
and docstrings do not count), or a method that a new method of a subclass now stands in front of; a test that opened a data file that changed and names
one of its changed keys; a test that is itself changed or that no run has recorded; and, for
any change to code, a test that starts a Python process the record cannot follow. Every run records what each test ran
(tools/suite_ran) and keeps it in tools/sim/.ran.json, which git ignores. With no record yet the tests are picked by the words
in them. It is a quick check: a new handler found by its name, or a number a test reads without naming its key, picks no test.
A test with the line `# suite: serial` runs alone, after the others: for the ones that start processes of their own.
(f908) The record also keeps each test's wall seconds (a pass updates its time; a failure keeps the one it had, unless it had none).
The tests that run together start slowest first, any with no time yet before them, so no lane idles at the end of a run.
Every run holds one lock (on saves/.suite_running, the operating system's: a run that dies lets go of it): two runs share saves/
and would fail each other. A full run waits for it (--wait SECONDS, 1200); a --changed run waits 2 and then leaves with exit code 75.
Output goes to <outdir>/<test>.out (f932: by default this checkout's own folder under the system temp folder, default_outdir(), which
names its checkout in a small file and is removed by a later run once that checkout is gone); the summary lists failures and the slowest tests.
(f741) Each test runs with a saves folder of its own under <outdir>/saves_of, never the player's saves/: a passed test's goes with
its run, and the last failed run's stays as saves_of/<test>_failed to be looked at. (f779) Its logs likewise, under <outdir>/logs_of
(MERAVIA_LOGS), and a fence in every process it starts (tools/suite_ran) refuses a write under the project's own logs/ and
recordings/, which fails the test. The run ends by saying whether those two folders changed while it ran, yes or no; an --outdir
under them is refused."""
import argparse
import ast
import filecmp
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SIM = ROOT / "tools" / "sim"
CODE = (".py", ".yaml", ".js")
RAN_SITE = Path(__file__).resolve().parent / "suite_ran"      # (f717) loaded by each test's Python: what the test ran
UNWALKED = {"__pycache__", "saves", "logs", ".git", ".claude", ".venv", ".buildenv", "runtime", "models", "build", "dist"}
WHOLE = (("storage/statehash.py", "data_hash"), ("storage/statehash.py", "data_hashes"))              # (f717) read every data file: a test that ran one is picked for any data change


def walked(root: Path):
    """The code and data files under a root, by their path under it. (f717) A folder that is a checkout of its own (it holds a
    .git: a worktree kept inside the repo) is not walked, nor what play, a build or a tool writes."""
    for folder, dirs, names in os.walk(root):
        here = Path(folder)
        dirs[:] = sorted(d for d in dirs if d not in UNWALKED and not (here / d / ".git").exists())
        for name in sorted(names):
            if Path(name).suffix in CODE:
                yield (here / name).relative_to(root)


def changed_files(baseline: Path, root: Path = ROOT) -> list[Path]:
    """The files that differ from the baseline's, are new, or (f717) are gone. Line endings are not a difference: git checks
    a file out with either, by its settings."""
    def differs(rel: Path) -> bool:
        if not (baseline / rel).exists():
            return True
        if filecmp.cmp(root / rel, baseline / rel, shallow=False):
            return False
        return (root / rel).read_bytes().replace(b"\r\n", b"\n") != (baseline / rel).read_bytes().replace(b"\r\n", b"\n")

    now = list(walked(root))
    out = [rel for rel in now if differs(rel)]
    here = set(now)
    return out + [rel for rel in walked(baseline) if rel not in here]


BROAD = {"world", "main", "loader", "console", "simlib", "models", "rules", "dbg", "dbg2", "cc"}      # too central to pick tests by name: run those with --only or the whole suite


def affected(tests: list[Path], files: list[Path]) -> list[Path]:
    """Tests that are themselves changed, or whose text mentions a changed file's module name. (f717) What is left when no
    run has recorded what the tests ran, and for a file no test's record holds."""
    stems = {f.stem for f in files if f.parts[:2] != ("tools", "sim")}
    own = {f.name for f in files if f.parts[:2] == ("tools", "sim")}
    skipped = sorted(s for s in stems if s in BROAD)
    if skipped:
        print(f"note: {', '.join(skipped)} touch too much to pick tests by name; use --only or the whole suite for them")
    stems = {s for s in stems if len(s) > 3 and s not in BROAD}
    out = []
    for t in tests:
        text = t.read_text(encoding="utf-8", errors="ignore")
        if t.name in own or any(re.search(rf"\b{re.escape(s)}\b", text) for s in stems):
            out.append(t)
    return out


# ---- (f717) picked by what a test ran

def code_parts(text: str) -> dict[str, str]:
    """A Python file as the parts a test's record names: each function or method whole (what is nested in it with it) under
    Class.method, and a class's or the module's own lines, the rest, under Class and <module>: with a function's decorators,
    which run when its owner is loaded and may enrol it for others. Each as its syntax tree, so a comment, a blank line or a
    docstring changes none."""
    tree = ast.parse(text)
    for node in ast.walk(tree):
        body = getattr(node, "body", None)
        if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)) and body and isinstance(body[0], ast.Expr) \
                and isinstance(body[0].value, ast.Constant) and isinstance(body[0].value.value, str):
            node.body = body[1:] or [ast.Pass()]
    out: dict[str, str] = {}

    def walk(node, name: str) -> None:
        rest = [ast.dump(x) for x in getattr(node, "bases", []) + [k.value for k in getattr(node, "keywords", [])] + getattr(node, "decorator_list", [])]
        for child in node.body:
            key = f"{name}.{child.name}" if name and hasattr(child, "name") else getattr(child, "name", "")
            if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef)):
                out[key] = out.get(key, "") + ast.dump(child)
                rest += [ast.dump(x) for x in child.decorator_list]
            elif isinstance(child, ast.ClassDef):
                walk(child, key)
            else:
                rest.append(ast.dump(child))
        out[name or "<module>"] = out.get(name or "<module>", "") + "\n".join(rest)

    walk(tree, "")
    return out


def changed_parts(old: str | None, new: str | None):
    """(the parts whose code changed or is gone, the parts that are new); None when either text cannot be read as Python: the
    whole file counts then."""
    try:
        a = code_parts(old) if old is not None else {}
        b = code_parts(new) if new is not None else {}
    except SyntaxError:
        return None
    return {k for k in a if a[k] != b.get(k)}, {k for k in b if k not in a}


def bases_of(text: str | None) -> dict[str, set[str]]:
    """Each class of a Python file, by Outer.Inner, with the last name of each class it is made from."""
    out: dict[str, set[str]] = {}

    def walk(node, name: str) -> None:
        for child in node.body:
            if isinstance(child, ast.ClassDef):
                key = f"{name}.{child.name}" if name else child.name
                out[key] = {ast.unparse(b).rsplit(".", 1)[-1] for b in child.bases}
                walk(child, key)

    try:
        walk(ast.parse(text or ""), "")
    except SyntaxError:
        pass
    return out


def data_words(old: str | None, new: str | None, stem: str) -> set[str]:
    """The keys of a data file that changed, two levels down: the words a test names if the change is its business. The file's
    own name when it holds no keys to tell by; nothing when only comments or the layout changed."""
    try:
        import yaml
        a, b = yaml.safe_load(old or "") or {}, yaml.safe_load(new or "") or {}
    except Exception:
        return {stem}
    if a == b:
        return set()
    if not isinstance(a, dict) or not isinstance(b, dict):
        return {stem}
    words = set()
    for k in set(a) | set(b):
        x, y = a.get(k), b.get(k)
        if x != y:
            words.add(str(k))
            if isinstance(x, dict) and isinstance(y, dict):
                words |= {str(j) for j in set(x) | set(y) if x.get(j) != y.get(j)}
    return {w for w in words if len(w) > 3} or {stem}


def ran_path(root: Path = ROOT) -> Path:
    return Path(root) / "tools" / "sim" / ".ran.json"


def load_ran(root: Path = ROOT) -> dict[str, dict]:
    """The record kept: {test: {"ran": {(file, part)}, "data": {file}, "blind": it started a Python process the record could not
    follow}}; empty when none is kept or it cannot be read."""
    try:
        kept = json.loads(ran_path(root).read_text(encoding="utf-8"))
        keys = [tuple(k) for k in kept["keys"]]
        return {t: {"ran": {keys[i] for i in row["ran"]}, "data": set(row["data"]), "blind": bool(row.get("blind"))} for t, row in kept["tests"].items()}
    except (OSError, ValueError, KeyError, IndexError, TypeError):
        return {}


def load_seconds(root: Path = ROOT) -> dict[str, float]:
    """(f908) Each test's wall seconds as last kept; empty when none, an older record has none, or it cannot be read."""
    try:
        got = json.loads(ran_path(root).read_text(encoding="utf-8")).get("seconds", {})
        return {t: float(s) for t, s in got.items() if isinstance(s, (int, float)) and not isinstance(s, bool)}
    except (OSError, ValueError, AttributeError, TypeError):
        return {}


def slowest_first(tests: list[Path], seconds: dict[str, float]) -> list[Path]:
    """(f908) Unknown times first (alphabetical, as given), then the known, longest first; a stable sort keeps ties alphabetical."""
    return sorted(tests, key=lambda t: (t.name in seconds, -seconds.get(t.name, 0)))


def keep_ran(root: Path, record: dict[str, dict], seconds: dict[str, float] | None = None) -> None:
    keys = sorted({k for row in record.values() for k in row["ran"]})
    at = {k: i for i, k in enumerate(keys)}
    kept = {"keys": [list(k) for k in keys],
            "tests": {t: {"ran": sorted(at[k] for k in row["ran"]), "data": sorted(row["data"]), "blind": bool(row.get("blind"))}
                      for t, row in sorted(record.items())},
            "seconds": {t: s for t, s in sorted((seconds or {}).items())}}
    tmp = ran_path(root).with_suffix(".tmp")
    tmp.write_text(json.dumps(kept, separators=(",", ":")), encoding="utf-8", newline="\n")
    os.replace(tmp, ran_path(root))


def ran_of(test: Path, outdir: Path) -> dict | None:
    """What the test's processes wrote this run (its own and any it started), taken up; None when none wrote."""
    got = None
    for f in sorted((outdir / "ran").glob(f"{test.name}.*.json")):
        try:
            one = json.loads(f.read_text(encoding="utf-8"))
            got = got or {"ran": set(), "data": set(), "blind": False}
            got["ran"] |= {tuple(k) for k in one["ran"]}
            got["data"] |= set(one["data"])
            got["blind"] = got["blind"] or bool(one.get("blind"))
        except (OSError, ValueError, KeyError, TypeError):
            pass
        f.unlink(missing_ok=True)
    return got


def pick(tests: list[Path], files: list[Path], record: dict[str, dict], baseline: Path, root: Path = ROOT) -> list[Path]:
    """The tests a change touches, by the record of what each ran."""
    def text_of(p: Path) -> str | None:
        try:
            return p.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            return None

    by_file: dict[str, set] = {}
    for row in record.values():
        for rel, part in row["ran"]:
            by_file.setdefault(rel, set()).add(part)
    own = {f.name for f in files if f.parts[:2] == ("tools", "sim") and f.name.endswith("_test.py")}
    hit: set = set()                       # parts whose code changed, is new or is gone
    over: set[tuple[str, str]] = set()     # (a class, a method's name): a new method of a subclass stands in front of this one
    code = False                           # some code changed that is not a test
    data: dict[str, set[str]] = {}         # a changed data file -> its changed keys
    by_words: list[Path] = []              # files no record holds: by the words in a test
    for f in files:
        rel = f.as_posix()
        if f.name in own:
            continue
        code = code or f.suffix == ".py"
        if f.suffix == ".py" and rel in by_file:
            got = changed_parts(text_of(baseline / f), text_of(root / f))
            if got is None:
                hit |= {(rel, part) for part in by_file[rel]}
            else:
                hit |= {(rel, part) for part in got[0] | got[1]}             # new since the baseline, and run since
                made_from = bases_of(text_of(root / f))
                over |= {(base, part.rsplit(".", 1)[-1]) for part in got[1] if "." in part for base in made_from.get(part.rsplit(".", 1)[0], ())}
        elif f.suffix == ".yaml" and f.parts[:1] == ("data",):
            data[rel] = data_words(text_of(baseline / f), text_of(root / f), f.stem)
            hit |= set(WHOLE)
        else:
            by_words.append(f)
    hit |= {(rel, part) for rel, parts in by_file.items() for part in parts
            if "." in part and (part.rsplit(".", 2)[-2], part.rsplit(".", 1)[-1]) in over}
    worded = {t.name for t in affected(tests, by_words)} if by_words else set()
    out = []
    for t in tests:
        row = record.get(t.name)
        if row is None or t.name in own or t.name in worded or row["ran"] & hit or (code and row["blind"]):
            out.append(t)
            continue
        words = {w for rel, ws in data.items() if rel in row["data"] for w in ws}
        if words:
            text = t.read_text(encoding="utf-8", errors="ignore")
            if any(re.search(rf"\b{re.escape(w)}\b", text) for w in words):
                out.append(t)
    return out


def lanes(tests: list[Path]) -> tuple[list[Path], list[Path]]:
    """(the tests run several at a time, the ones that run alone after them: each says `# suite: serial` on a line of its own)."""
    alone = [t for t in tests if re.search(r"^# suite: serial\b", t.read_text(encoding="utf-8", errors="ignore"), re.M)]
    return [t for t in tests if t not in alone], alone


def own_saves(outdir: Path, test: Path, kind: str = "saves_of") -> Path:
    """(f741) A fresh saves folder for one run of a test, outside the repository: the game's saves folder in the test and in every
    process it starts (MERAVIA_SAVES, read by storage/campaign.py), so no test reaches the player's saves/. (f779) kind "logs_of":
    its logs folder the same way (MERAVIA_LOGS, read by core.paths.logs())."""
    root = Path(outdir).resolve() / kind
    root.mkdir(parents=True, exist_ok=True)
    return Path(tempfile.mkdtemp(prefix=f"{test.stem}_", dir=root))


GUARDED = ("logs", "recordings")          # (f779) the project's own folders no test writes: the fence's (tools/suite_ran)


def guarded(p: Path) -> bool:
    """(f779) The path lies under the project's own logs/ or recordings/ (this checkout's, where the fence stands)."""
    p = Path(os.path.realpath(p))
    return any(p == g or g in p.parents for g in (Path(os.path.realpath(ROOT / d)) for d in GUARDED))


def owners(root: Path) -> dict:
    """(f779) What a tree's own logs/ and recordings/ hold, the owner's play: each file's path with its size and time. A run reads it
    before and after, and says only whether it changed; nothing of it is printed."""
    out = {}
    for d in GUARDED:
        for folder, _, names in os.walk(Path(root) / d):
            for n in names:
                try:
                    st = os.stat(os.path.join(folder, n))
                except OSError:
                    continue
                out[os.path.join(folder, n)] = (st.st_size, st.st_mtime_ns)
    return out


def leave_saves(own: Path, test: Path, passed: bool) -> None:
    """(f741) A passed test's saves go with its run; a failed test's stay to be looked at, the last failed run's only."""
    if passed:
        shutil.rmtree(own, ignore_errors=True)
        return
    kept = own.parent / f"{test.stem}_failed"
    shutil.rmtree(kept, ignore_errors=True)
    try:
        own.rename(kept)
    except OSError:
        pass                                                               # left under its own name, to be looked at all the same


def run_one(test: Path, outdir: Path, timeout: int, root: Path = ROOT, record: bool = False,
            *, warnings: list[str] | None = None) -> tuple[str, int, float]:
    env = dict(os.environ, PYTHONPATH=str(root), MERAVIA_NO_SERVER="1")   # (f514) no test reaches a real model by accident
    env["PYTHONUTF8"] = "1"                                                # (f565) UTF-8 on every OS, not the shell's code page
    for k in [k for k in env if k.startswith("DND_")]:                    # (f533) nor plays with the settings of the shell that ran it
        env.pop(k)                                                         # (a night's DND_THINK_TASKS, its threads, its voice)
    env.pop("MERAVIA_RAN", None)                                           # (f717) a suite run inside a test keeps its own record
    own = own_saves(outdir, test)
    env["MERAVIA_SAVES"] = str(own)                                        # (f741) nor reaches the player's saves
    logs = own_saves(outdir, test, "logs_of")
    fenced = Path(outdir).resolve() / f"{test.name}.fenced"
    fenced.unlink(missing_ok=True)
    turn_faults = Path(outdir).resolve() / f"{test.name}.state-faults"
    turn_faults.unlink(missing_ok=True)
    env["MERAVIA_CHECK_TURNS"] = str(turn_faults)
    env.update(MERAVIA_LOGS=str(logs), MERAVIA_FENCE=str(fenced))          # (f779) nor the owner's logs: its own, and the fence's note
    env["PYTHONPATH"] = f"{RAN_SITE}{os.pathsep}{root}"                    # (f779) the fence is in every process the test starts
    if record:
        (outdir / "ran").mkdir(exist_ok=True)
        for f in (outdir / "ran").glob(f"{test.name}.*.json"):
            f.unlink(missing_ok=True)
        env.update(MERAVIA_RAN=str(outdir / "ran" / test.name), MERAVIA_RAN_ROOT=str(root))
    start = time.time()
    with open(outdir / f"{test.name}.out", "w", encoding="utf-8") as fh:
        try:
            rc = subprocess.run([sys.executable, str(test)], cwd=root, env=env, stdout=fh, stderr=subprocess.STDOUT, timeout=timeout).returncode
        except subprocess.TimeoutExpired:
            rc = 124
    if fenced.is_file():                                 # (f779) a write the fence refused fails the test, whatever the test made of it
        with open(outdir / f"{test.name}.out", "a", encoding="utf-8") as fh:
            for line in fenced.read_text(encoding="utf-8", errors="replace").splitlines():
                fh.write(f"\nFAIL (f779) the fence refused a write under the project's own folder: {line}")
            fh.write("\n")
        fenced.unlink(missing_ok=True)
    if rc == 0:                                          # a test that prints its failures but forgets to exit non-zero still fails
        try:
            text = (outdir / f"{test.name}.out").read_text(encoding="utf-8", errors="replace")
        except OSError:
            text = ""
        if re.search(r"^FAIL\b|^FAILED(?![: ]+none\b)[: ]", text, re.M):       # "FAILED: none" is how some tests say all passed
            rc = 1
    if turn_faults.is_file():                            # (c306) keep the script result and every saved fault, even after a caller's catch
        report = turn_faults.read_text(encoding="utf-8", errors="replace")
        lines = report.splitlines()
        prior = [line for line in lines if line.startswith("WARN (c306) ")]
        with open(outdir / f"{test.name}.out", "a", encoding="utf-8") as fh:
            fh.write(f"\nScript status before state findings: {rc}\n")
            fh.write(report)
        if warnings is not None:
            warnings.extend(prior)
        if not lines or len(prior) != len(lines):
            rc = rc or 1
    leave_saves(own, test, rc == 0)
    leave_saves(logs, test, rc == 0)
    return test.name, rc, time.time() - start


# ---- (f717) one lock for every run

HELD = 75                                     # the exit code of a run that found the suite held and did not wait long enough
FAR = 1 << 30                                 # the byte locked on Windows: past what the file holds, so who holds it can be read


def lock_of(root: Path = ROOT) -> Path:
    return Path(root) / "saves" / ".suite_running"


def _lock(fd: int) -> bool:
    """The operating system's lock on the open file, if nobody has it: let go of when the file is closed, or its process dies."""
    try:
        if os.name == "nt":
            import msvcrt
            os.lseek(fd, FAR, os.SEEK_SET)
            msvcrt.locking(fd, msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        return True
    except OSError:
        return False


class Lock:
    """The suite, held until it is released or the process ends. The file stays; it says who held it last."""

    def __init__(self, fd: int) -> None:
        self.fd = fd

    def release(self) -> None:
        if self.fd is not None:
            os.close(self.fd)
            self.fd = None


def take(root: Path = ROOT, wait: float = 0) -> Lock | None:
    """The suite's lock; None when another run holds it and `wait` seconds did not see it freed."""
    path = lock_of(root)
    path.parent.mkdir(exist_ok=True)
    until = time.time() + wait
    while True:
        fd = os.open(path, os.O_RDWR | os.O_CREAT)
        if _lock(fd):
            os.lseek(fd, 0, os.SEEK_SET)
            os.truncate(fd, 0)
            os.write(fd, str(os.getpid()).encode("ascii"))
            return Lock(fd)
        os.close(fd)
        if time.time() >= until:
            return None
        time.sleep(0.25)


def busy(root: Path = ROOT) -> bool:
    """Whether a run holds the suite now."""
    if not lock_of(root).exists():
        return False
    fd = os.open(lock_of(root), os.O_RDWR)
    try:
        return not _lock(fd)
    finally:
        os.close(fd)


def width(cpus: int | None = None) -> int:
    """(f791) Tests at a time when none is asked: two short of the processors, at least 2, at most 16 (582 tests passed at 16 in
    388 s on the owner's 28, against about 570 s at 8)."""
    n = cpus if cpus is not None else (os.cpu_count() or 4)
    return max(2, min(16, n - 2))


def fingerprint(root: Path = ROOT) -> str:
    """(f792) The code and data as they are (the files --changed compares, line endings aside), and the Python and platform that ran
    them: what a full pass was a pass on."""
    import hashlib
    h = hashlib.sha256(f"{sys.version.split()[0]} {sys.platform}\0".encode("utf-8"))
    for rel in walked(root):
        h.update(rel.as_posix().encode("utf-8") + b"\0")
        try:
            h.update((root / rel).read_bytes().replace(b"\r\n", b"\n"))
        except OSError:
            h.update(b"\0unreadable")
        h.update(b"\0")
    return h.hexdigest()


def passed_of(root: Path = ROOT) -> Path:
    return root / "tools" / "sim" / ".full_passed.json"              # (f792) git ignores it, as it does .ran.json


def passed(root: Path = ROOT) -> bool:
    """(f792) A full run passed, every test, on the files exactly as they are now."""
    try:
        return json.loads(passed_of(root).read_text(encoding="utf-8")).get("files") == fingerprint(root)
    except (OSError, ValueError, AttributeError):
        return False


def default_outdir(root: Path = ROOT) -> Path:
    """(f932) Where a run with no --outdir writes: the checkout's own folder under the system temp folder, named by the checkout's
    folder and a short hash of its resolved path, so two worktrees never share one and the folder is a real temp folder on Windows."""
    import hashlib
    where = os.path.normcase(str(Path(root).resolve()))
    return Path(tempfile.gettempdir()) / "meravia_suite" / f"{Path(where).name}-{hashlib.sha1(where.encode('utf-8')).hexdigest()[:8]}"


OUTDIR_NOTE = "checkout_of.txt"
OUTDIR_HEAD = "meravia suite output folder (f932) of the checkout:"


def name_outdir(outdir: Path, root: Path = ROOT) -> None:
    """(f932) The one small file that says whose folder this is, so a later run can tell it from any other folder."""
    (outdir / OUTDIR_NOTE).write_text(f"{OUTDIR_HEAD}\n{Path(root).resolve()}\n", encoding="utf-8")


def prune_outdirs(parent: Path, temp: Path | None = None) -> list[Path]:
    """(f932) Remove the folders directly under parent that carry this code's note and whose checkout is gone from the disk (a
    worktree taken away), so the default folders are one per checkout that exists, not one per checkout there ever was. Only
    under the system temp folder; a folder without the note, a link, or one that cannot be emptied (a file held open) is left. The suite's lock is
    per checkout and does not serialise prunes between checkouts: two at once are safe, a folder already gone or not yet noted is skipped."""
    removed: list[Path] = []
    try:
        top = Path(temp if temp is not None else tempfile.gettempdir()).resolve()
        parent = Path(parent).resolve()
        if top not in parent.parents or not parent.is_dir():
            return removed
        children = sorted(parent.iterdir())
    except OSError:
        return removed
    for folder in children:
        try:
            if folder.is_symlink() or (hasattr(folder, "is_junction") and folder.is_junction()) or not folder.is_dir():
                continue
            lines = (folder / OUTDIR_NOTE).read_text(encoding="utf-8").splitlines()
            if len(lines) != 2 or lines[0] != OUTDIR_HEAD or not Path(lines[1]).is_absolute() or Path(lines[1]).exists():
                continue
            if folder.name != default_outdir(Path(lines[1])).name:       # (f932) a copied or hand-written note never removes another's folder
                continue
            for item in folder.iterdir():                                 # the note goes last, so a folder left half-emptied is tried again
                if item.name != OUTDIR_NOTE:
                    shutil.rmtree(item, ignore_errors=True) if item.is_dir() and not item.is_symlink() else item.unlink(missing_ok=True)
            if any(i.name != OUTDIR_NOTE for i in folder.iterdir()):
                continue
            (folder / OUTDIR_NOTE).unlink()
            folder.rmdir()
            removed.append(folder)
        except OSError:
            continue
    return removed


def main(argv: list[str] | None = None, root: Path = ROOT) -> int:
    root = Path(root)
    ap = argparse.ArgumentParser()
    ap.add_argument("--busy", action="store_true", help="exit 0 if another run holds the suite (saves/.suite_running), 1 if not")
    ap.add_argument("--passed", action="store_true", help="exit 0 if a full run passed on the files as they are now, 1 if not")
    ap.add_argument("-j", type=int, default=None, help="tests at a time (default: two short of the processors, 2 to 16)")
    ap.add_argument("--only", default="", help="comma-separated name fragments")
    ap.add_argument("--changed", default="", metavar="DIR", help="a copy of the last release to compare against")
    ap.add_argument("--outdir", default=None, help="where the output goes (default: this checkout's own folder under the system temp folder)")
    ap.add_argument("--timeout", type=int, default=900)
    ap.add_argument("--wait", type=float, default=None, metavar="SECONDS", help="how long to wait for a run that holds the suite "
                                                                               "(default: 1200, or 2 with --changed)")
    ap.add_argument("--no-record", action="store_true", help="do not record what each test ran, nor its time")
    args = ap.parse_args(argv)
    if args.busy:
        return 0 if busy(root) else 1
    if args.passed:
        return 0 if passed(root) else 1
    args.j = args.j or width()
    chosen = args.outdir is not None
    args.outdir = args.outdir or str(default_outdir(root))               # (f932) the checkout's own, never one folder for all
    if guarded(Path(args.outdir)):                                       # (f779) the fence would refuse its own note there
        print(f"--outdir {args.outdir} lies under the project's own logs/ or recordings/, which no run writes: nothing run")
        return 2
    tests = sorted((root / "tools" / "sim").glob("*_test.py"))
    if args.only:
        keys = [k.strip() for k in args.only.split(",") if k.strip()]
        tests = [t for t in tests if any(k in t.name for k in keys)]
    held = take(root, wait=(2 if args.changed else 1200) if args.wait is None else args.wait)
    if held is None:
        try:
            who = lock_of(root).read_text(encoding="ascii").strip()
        except (OSError, ValueError):
            who = "?"
        print(f"another run holds the suite (saves/.suite_running, process {who}): nothing run")
        return HELD
    outdir = Path(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    if not chosen:                                                        # (f932) only the default folder is named and pruned; a folder given is the caller's
        name_outdir(outdir, root)
        prune_outdirs(outdir.parent)
    start = time.time()
    full = not args.only and not args.changed
    files_then = fingerprint(root) if full else ""                      # (f792) what this run tests, if it is a full one
    held_files = owners(root)                                            # (f779) the owner's logs/ and recordings/, as the run found them
    results = []
    try:
        record = load_ran(root)
        seconds = load_seconds(root)
        if args.changed:
            files = changed_files(Path(args.changed), root)
            print(f"{len(files)} changed files")
            if record:
                tests = pick(tests, files, record, Path(args.changed), root)
                print(f"{len(tests)} tests picked by what each ran")
            else:
                print("no record of what the tests ran (a full run keeps one): picked by the words in them")
                tests = affected(tests, files)
        together, alone = lanes(tests)
        together = slowest_first(together, seconds)                       # (f908) the long ones start first, so no lane idles at the end

        def one(t: Path) -> tuple[str, int, float, int]:
            warnings = []
            name, rc, took = run_one(t, outdir, args.timeout, root, record=not args.no_record, warnings=warnings)
            got = None if args.no_record else ran_of(t, outdir)
            if got is not None and (rc == 0 or name not in record):       # a failed run may have stopped short: what it ran before stands
                record[name] = got
            if not args.no_record and (rc == 0 or name not in seconds):   # (f908) a failed run's time is not representative, unless it is the first
                seconds[name] = round(took, 1)
            count = len(warnings)
            status = f"{'ok  ' if rc == 0 else 'FAIL'} {name}  {count} warning{'s' if count != 1 else ''} ({took:.0f}s)"
            print("\n".join([status, *warnings]), flush=True)
            return name, rc, took, count

        with ThreadPoolExecutor(max_workers=max(1, args.j)) as pool:
            results.extend(pool.map(one, together))
        for t in alone:
            results.append(one(t))
        if not args.no_record and results:
            if not args.only and not args.changed:                        # a full run: a test that is gone is forgotten
                record = {t: row for t, row in record.items() if any(t == r[0] for r in results)}
                seconds = {t: s for t, s in seconds.items() if any(t == r[0] for r in results)}
            keep_ran(root, record, seconds)
    finally:
        held.release()
    bad = sorted(n for n, rc, _, _ in results if rc)                    # (f908) alphabetical, whatever order they ran in
    if full and results and not bad and fingerprint(root) == files_then:   # (f792) a clean full pass on files that held still
        passed_of(root).write_text(json.dumps({"files": files_then, "tests": len(results), "at": time.strftime("%Y-%m-%d %H:%M")}),
                                   encoding="utf-8")
    print(f"\n{len(results) - len(bad)}/{len(results)} passed in {time.time() - start:.0f}s")
    total = sum(count for _, _, _, count in results)
    print(f"{total} warning{'s' if total != 1 else ''} across {len(results)} scripts")
    if results:
        print("slowest: " + ", ".join(f"{n} {t:.0f}s" for n, _, t, _ in sorted(results, key=lambda r: -r[2])[:5]))
    print("the project's own logs/ and recordings/: " + ("untouched by this run" if owners(root) == held_files else
          "changed while this run ran (a game played meanwhile, or a write no fence saw)"))      # (f779) yes or no, nothing of what they hold
    if bad:
        print("FAILED: " + ", ".join(bad) + f"   (see {outdir.as_posix()}/<test>.out)")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
