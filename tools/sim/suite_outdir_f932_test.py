"""(f932) The suite's default output folder is the checkout's own, under the system temporary folder, and a gone checkout's is removed.
Before this the default was the text /tmp/meravia_suite: on Windows that is C:\\tmp\\meravia_suite, not the system temp folder, so
masked_cavalier_play_c122_test (which wants a scratch campaign under tempfile.gettempdir()) failed in every default run; it was one
folder for every checkout, so two suites in two worktrees wrote each other's <test>.out files and saves_of/logs_of trees; and
a folder per checkout that nothing removed would grow without bound (about 80 worktrees, 20 to 100 MB each).
Each folder case is read from what a real run_suite.main prints (the "see <outdir>/<test>.out" line of a failing test in a small
stand-in checkout), never from the function that picks the folder, so a run that ignores it is caught too. The whole test works in a
temp folder of its own (tempfile.tempdir is pointed at it), so it never reads or removes anything of the real system temp folder.
The last case is the class: no string constant of a .py file begins with the path text that Windows and Git Bash read as two folders.
Run: python tools/sim/suite_outdir_f932_test.py"""
import ast
import contextlib
import io
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))
import run_suite

bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x)
    if not ok:
        bad.append(n)


def same(a, b):
    return os.path.normcase(os.path.realpath(a)) == os.path.normcase(os.path.realpath(b))


def under(child, parent):
    c, p = os.path.normcase(os.path.realpath(child)), os.path.normcase(os.path.realpath(parent))
    return c.startswith(p + os.sep)


BASE = Path(tempfile.mkdtemp(prefix="outdir_932_")).resolve()
TMP = BASE / "systemtemp"                                # stands in for the system temp folder for the whole test
TMP.mkdir()
real_tempdir = tempfile.tempdir
tempfile.tempdir = str(TMP)
PARENT = TMP / "meravia_suite"
NOTE = getattr(run_suite, "OUTDIR_NOTE", "checkout_of.txt")
HEAD = getattr(run_suite, "OUTDIR_HEAD", "")


def checkout(parent: str, name: str) -> Path:
    """A stand-in checkout: one test that fails, so the run says where to look."""
    root = BASE / parent / name
    (root / "tools" / "sim").mkdir(parents=True)
    (root / "tools" / "sim" / "x_932_test.py").write_text("import sys\nprint('FAIL x')\nsys.exit(1)\n", encoding="utf-8")
    return root


def folder_said(root: Path, *extra):
    """The folder the summary's "see ..." line names for a run of the stand-in checkout."""
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        rc = run_suite.main(["--no-record", "--wait", "5", "-j", "2", *extra], root=root)
    got = re.search(r"\(see (.+)/<test>\.out\)", out.getvalue())
    return (got.group(1) if got else None), rc, out.getvalue()


def nm(path) -> str:
    """The folder name a run of the checkout at this path would use (f932: the prune keeps a folder whose name is not it)."""
    return run_suite.default_outdir(Path(path)).name


def stale(name: str, checkout_path: Path, parent: Path = PARENT, note=True, inner="x.out", raw=False) -> Path:
    """A folder as an earlier run left it, naming a checkout gone_root/name (its own right name); raw=True: named exactly name,
    and the note holds checkout_path itself; with note=False a folder that never had the note."""
    if not raw:
        checkout_path = checkout_path / name
        name = nm(checkout_path)
    f = parent / name
    f.mkdir(parents=True)
    (f / inner).write_text("old output", encoding="utf-8")
    (f / "saves_of").mkdir()
    (f / "saves_of" / "s.json").write_text("{}", encoding="utf-8")
    if note:
        (f / NOTE).write_text(f"{HEAD}\n{checkout_path}\n", encoding="utf-8")
    return f


def prune(parent, **kw):
    return run_suite.prune_outdirs(parent, **kw)


try:
    # ---- the folder a run uses
    a, b = checkout("one", "work"), checkout("two", "work")
    got_a, rc, text = folder_said(a)
    got_b, _, _ = folder_said(b)
    got_a2, _, _ = folder_said(a)
    check("the run named a folder to look in (the stand-in test fails)", rc == 1 and bool(got_a), text[-300:])
    check("the default outdir is under tempfile.gettempdir() (a scratch campaign outside the system temp folder fails the c122 test)",
          bool(got_a) and under(got_a, tempfile.gettempdir()), got_a)
    check("the folder is printed in one form, forward slashes only (Windows printed both)", bool(got_a) and "\\" not in got_a, got_a)
    check("two checkouts at different paths, with the same folder name, get different default folders (two worktrees shared output)",
          bool(got_a) and bool(got_b) and not same(got_a, got_b), (got_a, got_b))
    check("the same checkout path gives the same default folder twice (a stable name)", bool(got_a) and same(got_a, got_a2), (got_a, got_a2))
    check("the default folder carries the checkout folder's name, to tell them apart by eye",
          bool(got_a) and Path(got_a).name.startswith("work-"), got_a)
    check("the folder the summary names is the one the run wrote to (the test's .out file is there)",
          bool(got_a) and (Path(got_a) / "x_932_test.py.out").is_file(), got_a)
    note = (Path(got_a) / NOTE) if got_a else None
    check("the default folder holds the small file naming its checkout, the resolved path",
          note is not None and note.is_file() and note.read_text(encoding="utf-8").splitlines()[1:] == [str(a.resolve())], note)

    mine = BASE / "mine"
    got_e, rc, _ = folder_said(a, "--outdir", str(mine))
    check("an explicit --outdir is used exactly as given, and the summary names it", got_e is not None and same(got_e, mine)
          and (mine / "x_932_test.py.out").is_file(), got_e)
    check("an explicit --outdir is not given the naming file (it is never pruned)", not (mine / NOTE).exists())

    # ---- the prune, end to end through a real run: a gone checkout's folder goes, a bystander beside it stays
    gone_root = BASE / "taken_away"                                    # a worktree an agent built in and removed: never exists
    gone = stale("g1", gone_root)
    bystander = stale("somebody_elses_folder", gone_root, note=False, raw=True)
    for old in ("logs_of", "ran", "saves_of"):                         # what the old shared default left beside the new folders
        stale(old, gone_root, note=False, raw=True)
    live = stale("work-live0000", b, raw=True)                                   # a checkout that exists
    got_a3, _, _ = folder_said(a)
    check("a folder of this naming whose checkout is gone is removed by the next run", not gone.exists(), list(gone.parent.iterdir()))
    check("a bystander folder beside it stays, with its files", (bystander / "x.out").is_file() and (bystander / "saves_of" / "s.json").is_file())
    check("the old shared logs_of, ran and saves_of (no naming file) stay",
          all((PARENT / n / "x.out").is_file() for n in ("logs_of", "ran", "saves_of")))
    check("the folder of a checkout that exists stays", (live / "x.out").is_file())
    check("this run's own folder is still there after its prune", bool(got_a3) and (Path(got_a3) / "x_932_test.py.out").is_file())

    gone2 = stale("g2", gone_root)
    folder_said(a, "--outdir", str(BASE / "mine2"))
    check("a run with an explicit --outdir prunes nothing", (gone2 / "x.out").is_file())
    shutil.rmtree(gone2)

    # ---- each safety rule, on the prune itself
    def tree_names(p):
        return sorted(str(x.relative_to(p)) for x in p.rglob("*"))

    wrong = stale("wrongnote-aaaaaaaa", gone_root, note=False)         # a note of a stranger: right file name, wrong header
    (wrong / NOTE).write_text(f"not ours\n{gone_root}\n", encoding="utf-8")
    rel = stale("relative-bbbbbbbb", gone_root, note=False)             # our header, a path that is not absolute
    (rel / NOTE).write_text(f"{HEAD}\nno_such_folder\n", encoding="utf-8")
    inner_by = bystander / nm(gone_root / "nested")                             # a noted folder inside a bystander, not directly under the parent
    inner_by.mkdir()
    (inner_by / NOTE).write_text(f"{HEAD}\n{gone_root / 'nested'}\n", encoding="utf-8")
    (PARENT / "a_file.txt").write_text("not a folder", encoding="utf-8")
    before = tree_names(PARENT)
    removed = prune(PARENT)
    check("a folder whose note is not the one this code writes is never touched", (wrong / "x.out").is_file())
    check("a note holding a path that is not absolute is never trusted", (rel / "x.out").is_file())
    check("only folders directly under the parent: a noted folder inside a bystander stays", (inner_by / NOTE).is_file())
    check("a file directly under the parent stays", (PARENT / "a_file.txt").is_file())
    check("a prune with nothing of the kind left removes nothing and changes nothing", removed == [] and tree_names(PARENT) == before, removed)

    elsewhere = BASE / "elsewhere" / "meravia_suite"                     # a parent not under the system temp folder
    out_gone = stale("g3", gone_root, parent=elsewhere)
    check("nothing is removed when the parent is not under the system temp folder",
          prune(elsewhere, temp=TMP) == [] and (out_gone / "x.out").is_file())
    top_gone = stale("g4", gone_root, parent=TMP)
    check("nothing is removed when the parent is the system temp folder itself", prune(TMP) == [] and (top_gone / "x.out").is_file())

    held = stale("held", gone_root, inner="held.txt")
    free = stale("free", gone_root)
    real_unlink = Path.unlink

    def refuse(self, *a, **k):                                           # a file another process holds open, as Windows refuses it
        if self.name == "held.txt":
            raise PermissionError(13, "in use", str(self))
        return real_unlink(self, *a, **k)

    Path.unlink = refuse
    try:
        try:
            prune(PARENT)
            raised = None
        except Exception as e:                                           # the run must not fail on it
            raised = e
    finally:
        Path.unlink = real_unlink
    check("a folder that cannot be removed is skipped without failing the run", raised is None and (held / "held.txt").is_file(), raised)
    check("the other gone folder is still removed in the same pass", not free.exists())
    check("the held folder keeps its note, so the next run tries it again", (held / NOTE).is_file())
    prune(PARENT)
    check("and the next run removes it once it can", not held.exists())

    many = [stale(f"race{i}", gone_root) for i in range(6)]    # two runs starting at once
    errors = []

    def go():
        try:
            prune(PARENT)
        except Exception as e:
            errors.append(e)

    ts = [threading.Thread(target=go) for _ in range(4)]
    [t.start() for t in ts]
    [t.join() for t in ts]
    check("two prunes at once both finish without error and leave nothing of the gone folders",
          not errors and not any(m.exists() for m in many), (errors, [m for m in many if m.exists()]))

    # ---- (f932) the name rule: a valid stale note in a folder of another name is never trusted
    other = stale("someone", gone_root, note=True)
    moved = PARENT / "copied_note_folder"
    other.rename(moved)
    named = stale("honest", gone_root)
    removed = prune(PARENT)
    check("a folder with a valid stale note but not the name its checkout would give is kept", (moved / "x.out").is_file() and (moved / NOTE).is_file(), removed)
    check("a folder whose name matches its stale note is removed", not named.exists() and named in removed, removed)
    shutil.rmtree(moved)

    # ---- (f932) links: a prune never follows one out of the suite's folder
    def link(at: Path, target: Path) -> bool:
        try:
            os.symlink(target, at, target_is_directory=True)
            return True
        except (OSError, NotImplementedError):
            pass
        if os.name == "nt":
            got = subprocess.run(["cmd", "/c", "mklink", "/J", str(at), str(target)], capture_output=True, text=True)
            return got.returncode == 0 and at.exists()
        return False

    outside = BASE / "outside_a"                                         # a folder that is nobody's output, with a valid stale note in it
    outside.mkdir()
    (outside / "keep.txt").write_text("mine", encoding="utf-8")
    (outside / NOTE).write_text(f"{HEAD}\n{gone_root / 'lnk'}\n", encoding="utf-8")
    lnk = PARENT / nm(gone_root / "lnk")
    if link(lnk, outside):
        removed = prune(PARENT)
        check("a child of the parent that is a link to a folder outside is skipped: the target, its file and the link stay",
              (outside / "keep.txt").is_file() and (outside / NOTE).is_file() and os.path.lexists(lnk) and lnk not in removed, removed)
        try:
            os.rmdir(lnk)
        except OSError:
            os.unlink(lnk)
    else:
        print("skip a link at the top: neither a symlink nor a junction can be made on this machine")

    outside2 = BASE / "outside_b"
    outside2.mkdir()
    (outside2 / "keep2.txt").write_text("mine", encoding="utf-8")
    inside = stale("withlink", gone_root)
    if link(inside / "ln_out", outside2):
        removed = prune(PARENT)
        check("a link inside a noted stale folder is never followed: the outside folder and its file stay",
              (outside2 / "keep2.txt").is_file())
        print("info the stale folder with the link inside was", "removed (only the link went)" if not inside.exists() else "kept for a retry")
        shutil.rmtree(inside, ignore_errors=True)
    else:
        print("skip a link inside: neither a symlink nor a junction can be made on this machine")
    check("and the bystanders and the live checkout's folder are still there", (bystander / "x.out").is_file() and (live / "x.out").is_file())
finally:
    tempfile.tempdir = real_tempdir
    shutil.rmtree(BASE, ignore_errors=True)                              # one removal for everything the test made, even after a raise

# ---- the class: no tracked Python names the path that Windows and Git Bash read as two folders
NEEDLE = "/" + "tm" + "p"                                              # spelt in parts so this file is not one of its own findings
ALLOWED = {}                                                           # path -> why it may; empty: every place was changed
OLD = NEEDLE + "/meravia_suite"


def python_files():
    got = subprocess.run(["git", "ls-files", "--cached", "--others", "--exclude-standard", "-z", "--", "*.py"], cwd=ROOT,
                         capture_output=True, text=True)
    if got.returncode == 0 and got.stdout:
        return [ROOT / n for n in got.stdout.split("\0") if n and (ROOT / n).is_file()]
    found = []                                                         # no git (a copy of the tree): walk it
    for folder, dirs, names in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d not in run_suite.UNWALKED - {".claude"}]      # (f932) the runner's own list; the hooks are read
        found += [Path(folder) / n for n in names if n.endswith(".py")]
    return found


findings = []
for p in python_files():
    rel = p.relative_to(ROOT).as_posix()
    if rel in ALLOWED:
        continue
    try:
        tree = ast.parse(p.read_text(encoding="utf-8", errors="replace"))
    except (SyntaxError, ValueError):
        continue
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and isinstance(node.value, str) and node.value.startswith(NEEDLE):
            findings.append(f"{rel}:{node.lineno}")
check("no string constant in a tracked .py file begins with the root-of-the-drive temp path (it is C:\\tmp on Windows, the user's temp "
      "folder in Git Bash)", not findings, findings)

holding = []
for top in ("tools", ".claude/hooks"):
    for folder, dirs, names in os.walk(ROOT / top):
        dirs[:] = [d for d in dirs if d not in ("__pycache__", ".git")]
        for n in names:
            p = Path(folder) / n
            rel = p.relative_to(ROOT).as_posix()
            if p.suffix in (".py", ".sh", ".md", ".json", ".yaml") and rel != "tools/sim/suite_outdir_f932_test.py":
                if OLD in p.read_text(encoding="utf-8", errors="replace"):
                    holding.append(rel)
check("no file in tools/ or .claude/hooks holds the old default path (a reader of it would look in the wrong folder)", not holding, holding)

agent = ROOT / ".claude" / "agents" / "suite-runner.md"
if agent.is_file():
    words = agent.read_text(encoding="utf-8")
    check("the suite-runner agent passes no --outdir and names no path under the root-of-the-drive temp text (the Read tool takes it as C:\\tmp)",
          not re.search(r"(?<!no )--outdir\s+\S", words) and NEEDLE not in words, words[:0])

print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad))
sys.exit(1 if bad else 0)
