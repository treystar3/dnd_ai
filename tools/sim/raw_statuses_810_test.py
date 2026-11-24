"""(f810) What a fighter wears of its statuses is written in engine/effects.py, which tells each change as a fact (land, lose, put_raw,
reworked). A write to a fighter's statuses anywhere else in the game's code (put_status, end_status, tick_status, set_strength, or
effects' clear) that is not covered by a `with effects.reworked(combat, fighter, status, ...)` block naming the same fighter and the
same status, as written, is counted here: a count that may only fall, as the health bar's fence (hp_writes_505) and the fight log's
(bare_log_writes_809) do. The sound exemptions are named with their reasons.
Run: python tools/sim/raw_statuses_810_test.py"""
import ast
import sys
from pathlib import Path
sys.path.insert(0, "tools/sim")
from game_files import game_files                               # noqa: E402

ROOT = Path(__file__).resolve().parent.parent.parent
LEFT = 0      # (f810) none left: a new raw write fails here
HOME = "engine/effects.py"
PRIMS = {"put_status", "end_status", "tick_status", "set_strength"}
MODULES = {"E", "_E", "_fx", "fx", "effects"}
EXEMPT = {      # (file, the line as written): why it writes no fact
    ("scenes/camp_actions.py", 'effects.put_status(f, "unaware", 1)        # raw, on purpose: nothing a sleeper wears turns surprise aside'):
        "a camp's sleepers caught unaware before the fight exists: its first look, not a change in it",
    ("scenes/camp_actions.py", 'effects.put_status(leader, "unaware", 1)'):
        "the camp's leader, the same",
    ("scenes/road_actions.py", 'effects.put_status(e, "unaware", 1)     # Scout Ahead: you saw them first, and they have not seen you (raw, on purpose)'):
        "Scout Ahead on the road, before the fight exists",
    ("engine/bosses.py", 'E.clear(g)                                       # (f507) a guard rises without its master\'s statuses'):
        "a boss's guard, a copy made clean before it enters the fight (its arrival is the fact)",
    ("engine/afflictions.py", 'E.set_strength(f, "burning", f.ignite + per)     # Firebrand: your fires feed the burn instead of replacing it'):
        "the affliction law, a stage inside effects.land, which tells what it changed",
    ("engine/afflictions.py", 'E.set_strength(f, "burning", per)                # the strongest ignite burns; a weaker one changes nothing'):
        "the same",
    ("engine/afflictions.py", 'E.set_strength(f, "bleeding", size)              # one wound: the bigger cut replaces the smaller, and starts again'):
        "the same",
    ("engine/afflictions.py", 'E.set_strength(f, "poisoned", list(f.poison) + [stack] * (2 if C.attuned(source, "poison") else 1))   # an archon of poison doubles each dose'):
        "the same",
    ("engine/combat.py", "if _fx.tick_status(f, s) <= 0:"):
        "the round's clock wearing a status down at a turn's start; its end is effects.lose",
    ("engine/combat.py", "_fx.put_status(f, s, 1)"):
        "Persistent Toxin at that clock: the fixed stacks stay worn, the timed ones fade (worn down, not a change a player made)",
    ("engine/combat.py", "_fx.set_strength(f, s, [])"):
        "the same",
}

bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


def blocks(tree) -> dict[int, list[tuple[str, set[str]]]]:
    """For each call inside a `with ...reworked(combat, fighter, statuses, ...)` block, the blocks around it: (the fighter as written,
    the statuses as written: one expression, or each item of a literal list or tuple)."""
    out: dict[int, list] = {}
    for node in ast.walk(tree):
        if not isinstance(node, (ast.With, ast.AsyncWith)):
            continue
        for item in node.items:
            c = item.context_expr
            if isinstance(c, ast.Call) and getattr(c.func, "attr", getattr(c.func, "id", "")) == "reworked" and len(c.args) >= 3:
                st = c.args[2]
                names = {ast.unparse(e) for e in st.elts} if isinstance(st, (ast.List, ast.Tuple)) else {ast.unparse(st)}
                for inner in ast.walk(node):
                    out.setdefault(id(inner), []).append((ast.unparse(c.args[1]), names))
    return out


def covered(call: ast.Call, around: list) -> bool:
    """A raw call is covered only by a block that names its fighter and its status, as written."""
    if len(call.args) < 2:
        return False
    who, status = ast.unparse(call.args[0]), ast.unparse(call.args[1])
    return any(who == f and status in names for f, names in around)


def writes(text: str, rel: str) -> list[str]:
    """Each raw write in one module's source not covered by a reworked block naming its fighter and status: 'file:line'."""
    tree = ast.parse(text)
    lines = text.splitlines()
    around = blocks(tree)
    out = []
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call) or covered(node, around.get(id(node), [])):
            continue
        f = node.func
        name = f.attr if isinstance(f, ast.Attribute) else getattr(f, "id", "")
        raw = name in PRIMS or (name == "clear" and isinstance(f, ast.Attribute) and getattr(f.value, "id", "") in MODULES)
        if raw and (rel, lines[node.lineno - 1].strip()) not in EXEMPT:
            out.append(f"{rel}:{node.lineno}")
    return out


found = []
for path in game_files(ROOT):
    rel = path.as_posix()
    if rel != HOME:
        found += writes((ROOT / path).read_text(encoding="utf-8"), rel)
check(f"no more than {LEFT} raw writes to a fighter's statuses outside engine/effects.py (a count that only falls)", len(found) <= LEFT, found)
check("...and where one has gone, the count here is lowered", len(found) >= LEFT, (len(found), LEFT))
gone = [k for k in EXEMPT if k[1] not in (ROOT / k[0]).read_text(encoding="utf-8")]
check("every exemption names a line that still exists (the list may only shrink)", not gone, gone)
planted = ('def f(c, x, y):\n'
           '    E.put_status(x, "stunned", 1)\n'
           '    with E.reworked(c, x, "slowed"):\n'
           '        E.tick_status(x, "slowed", 1)\n'
           '        E.tick_status(y, "slowed", 1)\n'
           '        E.set_strength(x, "burning", 2)\n'
           '    with E.reworked(c, x, ["slowed", "burning"]):\n'
           '        E.set_strength(x, "burning", 2)\n')
check("a planted raw write is caught; one inside a block naming its fighter and status is not; one on another fighter or another "
      "status inside a block is caught", writes(planted, "engine/planted.py") == ["engine/planted.py:2", "engine/planted.py:5", "engine/planted.py:6"],
      writes(planted, "engine/planted.py"))
print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
