"""The game's hand-edited character data, checked as one system when the game starts.

Speech, quirks, banter, party and peoples refer to each other by name: a people names cultures, a culture names a tongue, a tongue offers
words, a temperament needs personality lines, a motive has secrets. A typo in any of them would otherwise surface hundreds of turns later as
a missing line or a silent fallback. check() lists every broken reference and every rule a table must keep; the game refuses to start on
any, and the test suite runs it too.

Adding to the data needs no change here unless a new kind of cross-reference is added; then it belongs here, beside the others.

Some rules hold data to the code that runs it, read from the code's source. A built game carries data/ and no source, so the source is
read only through one reader (source, tree, modules) beside one fact, built(): in a build the reader answers None, every scan that reads
through it answers None, and those rules skip their rows held to the code while every rule of the data alone still runs. The rules held
to the code are proven where the source is: the suite, a launch from source, and the build's first step (main.py --check).

This module's own reads in a check parse each data file once and each source file at most once, keeping what was parsed for the
check's length only (the next check reads every file again, so an edited one is seen); a module the check calls reads its own files.
Each scan of the code keeps its answer for the process, by ROOT and the build fact (the code does not change while a process runs)."""
from __future__ import annotations

import re
from pathlib import Path

import yaml
from core import yamlio

ROOT = Path(__file__).resolve().parent.parent
QUOTED = re.compile(r"(?:^|[\s(])['\"\u2018\u201c]\w[^'\"\u2019\u201d]*['\"\u2019\u201d]")   # a quoted phrase in a behaviour line: the model quotes it back


class _Strict(yamlio._Loader):
    """A loader that refuses a key given twice in one mapping: plain YAML keeps the last silently, so one table quietly replaces another.
    Built on the loader core/yamlio.py picks: libyaml's when PyYAML has it, else the pure-Python one."""


def _no_dupes(loader, node, deep=False):
    seen = set()
    for k, _ in node.value:
        key = loader.construct_object(k, deep=deep)
        if key in seen:
            raise ValueError(f"the key '{key}' is given twice (line {k.start_mark.line + 1})")
        seen.add(key)
    return loader.construct_mapping(node, deep)


_Strict.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, _no_dupes)


class _StrictPlain(yaml.SafeLoader):
    """_Strict on PyYAML's pure-Python loader, for a file that failed: its faults show the line and a caret under the fault."""


_StrictPlain.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, _no_dupes)

_ONCE: dict | None = None             # (f776) one check()'s parsed files, source texts and syntax trees, by (kind, path); None outside one
_SCAN: dict = {}                      # (f509, f776) each scan's answer, by the scan, its arguments, ROOT and the build fact


def _once(fn):
    """fn run with a store of its own: what is parsed while it runs is parsed once, and all of it is let go as it returns (a check
    run inside it shares the outer store)."""
    import functools

    @functools.wraps(fn)
    def run(*args, **kwargs):
        global _ONCE
        if _ONCE is not None:
            return fn(*args, **kwargs)
        _ONCE = {}
        try:
            return fn(*args, **kwargs)
        finally:
            _ONCE = None
    return run


def _kept(kind: str, rel: str, make):
    """What make() answers for this file: once a check while one runs (the one object to every asker, read only), else afresh."""
    if _ONCE is None:
        return make()
    key = (kind, rel)
    if key not in _ONCE:
        _ONCE[key] = make()
    return _ONCE[key]


def _scanned(key: tuple, scan):
    """A scan's answer, kept for the process by the scan, its arguments, ROOT and the build fact; each asker gets a copy of its own."""
    import copy
    full = key + (str(ROOT), built())
    if full not in _SCAN:
        _SCAN[full] = scan()
    return copy.deepcopy(_SCAN[full])


def _load(rel: str):
    """A data file (rel: its path under ROOT) on the strict loader: parsed once a check, so what it hands out is read only."""
    rel = Path(rel).as_posix()
    return _kept("data", rel, lambda: yaml.load((ROOT / rel).read_text(encoding="utf-8"), Loader=_Strict))


UNSHIPPED = ("tools", "replay")    # (f785) the folders of data/ NOT_GAME names a build may leave out: data/runtime and data/measured ship


def _left_out(folder: str) -> bool:
    """(f785) Whether this game is without data/<folder>, one of UNSHIPPED: only a built game can be. From source a rule held to it
    reads it, and a tree without it fails loudly; a build that carries it runs the rule, which needs data, not source."""
    if folder not in UNSHIPPED:
        raise ValueError(f"data/{folder} is not a folder a build may leave out ({', '.join(UNSHIPPED)})")
    return built() and not (ROOT / "data" / folder).is_dir()


def _unshipped(rel: str):
    """(f785) A file of a folder in UNSHIPPED (rel: data/<folder>/...), on the strict loader: None where that folder is left out, else
    read as any data file is."""
    return None if _left_out(Path(rel).parts[1]) else _load(rel)


def _tools(name: str):
    """(f785) A file of data/tools: none in a build without it, once SHIPPING-10 stages the build without it; today's carries it."""
    return _unshipped(f"data/tools/{name}")


def _why(rel: str, fault: Exception) -> str:
    """Why a data file could not be read. A YAML fault is told as the pure-Python loader tells it, read again on it: libyaml's drops the
    line, its caret and some of the detail (a tab is no longer named). Nothing is read again for a file that loads."""
    if isinstance(fault, yaml.MarkedYAMLError):
        try:
            yaml.load((ROOT / rel).read_text(encoding="utf-8"), Loader=_StrictPlain)
        except Exception as plain:
            return str(plain)
    return str(fault)


def built() -> bool:
    """This is a built game (core.paths.FROZEN, asked at the call, not a file found absent): it carries no source."""
    from core import paths
    return paths.FROZEN


def source(rel: str) -> str | None:
    """The text of one of the game's source files (rel: a posix path under ROOT), or None in a built game. From source a file that is
    not there raises: a tree missing its code fails loudly."""
    if built():
        return None
    return _kept("text", rel, lambda: (ROOT / rel).read_text(encoding="utf-8"))


def tree(rel: str):
    """The syntax tree of one of the game's source files (ast.Module), or None in a built game. Kept for one check at most: the trees
    of all the game's files are hundreds of megabytes."""
    import ast
    text = source(rel)
    return None if text is None else _kept("tree", rel, lambda: ast.parse(text))


def modules(folder: str, deep: bool = False) -> list[str] | None:
    """The game's modules in a folder under ROOT (deep: its subfolders' too) as posix paths under ROOT, or None in a built game. From
    source a folder that is not there raises, never an empty list."""
    if built():
        return None
    where = ROOT / folder
    if not where.is_dir():
        raise FileNotFoundError(f"{where}: no such folder in the source tree")
    return [p.relative_to(ROOT).as_posix() for p in sorted(where.rglob("*.py") if deep else where.glob("*.py"))]


GAME_DIRS = ("engine", "scenes", "npc", "llm", "character", "services")      # (f459) where the game asks the model; tools/*.py asks for its
#                                                                                  own ends. (f503) services/ too: a service asks nothing
CALLS_A_TASK = re.compile(r"\b(?:generate|fresh)\s*\(")


def task_literals(dirs: tuple = GAME_DIRS, tools: bool = True) -> dict[str, list[str]] | None:
    """(f459) Every task name the code gives the gateway, generate("...") or fresh("..."), with where it is called: the one source the
    per-task tables (budget.yaml, audit_log.yaml, lora.yaml, hygiene.yaml, config.SAMPLING) are checked against, so none drifts. None in
    a built game."""
    import ast

    def scan():
        # (f775) tools/ is required like the game's folders: budget.yaml's tool tasks are held to it, and every source tree tracks it
        folders = [modules(d, deep=True) for d in dirs] + ([modules("tools")] if tools else [])
        if any(f is None for f in folders):
            return None
        found: dict[str, list[str]] = {}
        for rel in (r for f in folders for r in f):
            if not CALLS_A_TASK.search(source(rel)):                       # (f776) a file that calls neither is not parsed
                continue
            try:
                parsed = tree(rel)
            except SyntaxError:
                continue
            for node in ast.walk(parsed):
                if not isinstance(node, ast.Call) or not node.args:
                    continue
                f = node.func
                name = f.id if isinstance(f, ast.Name) else (f.attr if isinstance(f, ast.Attribute) else "")
                a0 = node.args[0]
                if name in ("generate", "fresh") and isinstance(a0, ast.Constant) and isinstance(a0.value, str):
                    found.setdefault(a0.value, []).append(f"{rel}:{node.lineno}")
        return found
    return _scanned(("task_literals", tuple(dirs), tools), scan)


def deal_problems(D: dict | None = None, T: dict | None = None, F: dict | None = None) -> list[str]:
    """(f878) The deal card's words: the narrator's and the buyer's in deal.yaml, filled from {Buyer}, {buyer}, {goods} and {amount}
    alone, with no semicolon or dash; the card's three lines in told.yaml; the family `deal` an offer in obligations.yaml. (f879) The
    declining event, which names the goods and the buyer and no amount; the which question's lines, each filled from {names} (the
    buyers joined by or) or {all} (joined by and) alone. (f900) The lapse fact, as the declining event."""
    import string
    D = _load("data/rules/deal.yaml") if D is None else D
    T = _load("data/rules/told.yaml") if T is None else T
    F = _load("data/rules/obligations.yaml") if F is None else F
    bad = []
    named = lambda line: {f for _, f, _, _ in string.Formatter().parse(line) if f is not None}
    for key, need, may, whom in (("proposal_fact", {"goods", "amount"}, {"Buyer", "buyer", "goods", "amount"}, False),
                                 ("proposal_event", {"goods", "amount"}, {"Buyer", "buyer", "goods", "amount"}, False),
                                 ("declining_event", {"goods"}, {"Buyer", "buyer", "goods"}, True),
                                 ("lapse_fact", {"goods"}, {"Buyer", "buyer", "goods"}, True)):
        line = (D or {}).get(key)
        if not isinstance(line, str) or not line.strip():
            bad.append(f"deal.yaml {key}: needs a line")
            continue
        fields = named(line)
        if not fields <= may or not need <= fields or (whom and not fields & {"Buyer", "buyer"}):
            bad.append(f"deal.yaml {key}: names {', '.join(sorted(need))}{' and the buyer' if whom else ''}, "
                       f"and only {', '.join('{' + f + '}' for f in sorted(may))}")
        if ";" in line or chr(0x2014) in line or chr(0x2013) in line or " - " in line:
            bad.append(f"deal.yaml {key}: no semicolon or dash")
    for kind in ("deal_title", "deal_gets", "deal_hint", "deal_which"):
        if not isinstance((T or {}).get(kind), list) or not T[kind]:
            bad.append(f"told.yaml {kind}: the deal card needs its lines")
    if isinstance((T or {}).get("deal_which"), list) and not all(isinstance(x, str) and named(x) in ({"names"}, {"all"})
                                                                 for x in T["deal_which"]):
        bad.append("told.yaml deal_which: each line names the buyers, joined by or ({names}) or by and ({all}), and nothing else")
    if ((F or {}).get("families") or {}).get("deal", {}).get("kind") != "offer":
        bad.append("obligations.yaml deal: the deal family is an offer")
    return bad


def phone_problems(data=None) -> list[str]:
    data = _load("data/runtime/phone.yaml") if data is None else data
    keys = {"view": "replay_events story_groups fight_hits",
            "lan": "invite_seconds challenge_seconds disconnect_seconds resume_seconds idle_tab_seconds tabs challenges grants connections socket_timeout_seconds"}
    bad = []
    for section, names in keys.items():
        row = data.get(section) if isinstance(data, dict) else None
        if not isinstance(row, dict) or set(row) != set(names.split()) or any(type(n) is not int or n < 1 for n in row.values()):
            bad.append(f"phone.yaml {section} needs positive integer limits for {names}")
    if not bad and (data["view"]["fight_hits"] < 2 or data["lan"]["idle_tab_seconds"] <= data["lan"]["disconnect_seconds"] + data["lan"]["resume_seconds"]):
        bad.append("phone.yaml must keep both ends of the fight and keep a tab until its resume window has passed")
    return bad


def budget_problems(B: dict | None = None, found: dict | None = None) -> list[str]:
    """(f459) data/rules/budget.yaml: its numbers whole and above zero, every task the code calls in its table with a need and a size,
    no task in the table that nothing calls, and the four older per-task lists (the audit log's reasons, the voice lists, the
    narrator's tasks, the sampling table) subsets of it. In a built game the rows held to the code are skipped, and the tasks asked
    outside are held to the table instead of to the code."""
    import config
    bad: list[str] = []
    B = _load("data/rules/budget.yaml") if B is None else B
    found = task_literals() if found is None else found

    def need(ok, msg):
        if not ok:
            bad.append(msg)
    for k in ("limit_seconds", "margin_seconds", "floor_seconds", "reserve_seconds", "chars_per_token"):   # (f527) the embed price is the card's, measured
        need(isinstance(B.get(k), (int, float)) and not isinstance(B.get(k), bool) and B[k] > 0, f"budget.yaml {k}: needs a number above 0")
    if all(isinstance(B.get(k), (int, float)) for k in ("limit_seconds", "margin_seconds", "floor_seconds")):
        need(B["floor_seconds"] + B["margin_seconds"] < B["limit_seconds"], "budget.yaml: the floor and the margin must leave room under the limit")
    R = B.get("retention") or {}
    for k in ("operations", "deferred_turns", "input_outcomes", "input_outcome_days"):
        need(isinstance(R.get(k), int) and not isinstance(R.get(k), bool) and R[k] > 0, f"budget.yaml retention.{k}: needs a whole number above 0")
    T = B.get("tasks")
    if not isinstance(T, dict) or not T:
        bad.append("budget.yaml tasks: needs a table of the model's tasks")
        return bad
    from engine import asked as _asked                                 # (f485) what is asked outside an operation is a task the code asks for
    outside = set(B.get("asked_outside") or [])
    if found is not None:
        bad += _asked.problems(set(found), outside)
    else:                                                              # (f775) a built game: held to the table, the code being unread
        bad += _asked.problems(set(T), outside, "budget.yaml knows")
    for name, spec in T.items():
        spec = spec or {}
        need(spec.get("need") in ("required", "optional", "tool"), f"budget.yaml tasks.{name}: need must be required, optional or tool")
        need(isinstance(spec.get("answer_tokens"), int) and spec.get("answer_tokens", 0) > 0, f"budget.yaml tasks.{name}: answer_tokens needs a whole number above 0")
        if spec.get("need") == "optional":
            need(spec.get("later") in ("deferred", "dropped"), f"budget.yaml tasks.{name}: an optional task says later: deferred or dropped")
        else:
            need("later" not in spec, f"budget.yaml tasks.{name}: only an optional task has a later")
    if found is not None:                                              # (f775) held to the code where the code is
        missing = sorted(set(found) - set(T))
        need(not missing, "budget.yaml tasks: the code calls tasks the table does not know: " + ", ".join(f"{t} ({found[t][0]})" for t in missing))
        unused = sorted(set(T) - set(found))
        need(not unused, "budget.yaml tasks: nothing in the code calls " + ", ".join(unused))
    lists = {
        "audit_log.yaml tasks": set((_load("data/rules/audit_log.yaml").get("tasks") or {})),
        "hygiene.yaml narrator_tasks": set(_load("data/rules/hygiene.yaml").get("narrator_tasks") or []),
        "config.SAMPLING": set(getattr(config, "SAMPLING", {})),
        "DND_THINK_TASKS (config.THINK_TASKS)": set(getattr(config, "THINK_TASKS", ())),     # (f533) a misspelt name would think nowhere
    }
    lora = _tools("lora.yaml")
    if lora is not None:                                               # (f785) the tools' training run; none in a build without data/tools
        lists["lora.yaml prose_tasks and speech_tasks"] = set((lora.get("prose_tasks") or []) + (lora.get("speech_tasks") or []))
    for where, names in lists.items():
        stray = sorted(names - set(T))
        need(not stray, f"{where} names tasks budget.yaml does not know (and so nothing calls): {', '.join(stray)}")
    reasons = set((_load("data/rules/audit_log.yaml").get("tasks") or {}))
    unexplained = sorted(set(T) - reasons)
    need(not unexplained, "audit_log.yaml tasks: no reason is given for " + ", ".join(unexplained))
    return bad


def baseline_problems(base: dict | None = None) -> list[str]:
    """(f475) data/measured/bundle_d_baseline.yaml, when it is there: its speech tasks are tasks budget.yaml knows, what it measured is
    among them, and each measure is a number where one is given. A renamed task would otherwise leave Bundle D's gate comparing nothing."""
    path = ROOT / "data" / "measured" / "bundle_d_baseline.yaml"
    if base is None:
        if not path.exists():
            return []
        base = _load("data/measured/bundle_d_baseline.yaml") or {}
    bad: list[str] = []
    known = set((_load("data/rules/budget.yaml").get("tasks") or {}))
    priced = base.get("priced_at")                                      # (f527) the speeds the gate prices at, whatever the card profile says now
    if not isinstance(priced, dict) or any(not isinstance(priced.get(k), (int, float)) or isinstance(priced.get(k), bool) or priced[k] <= 0
                                             for k in ("read_tps", "write_tps", "embed_seconds_per_text")):
        bad.append("bundle_d_baseline.yaml priced_at: needs read_tps, write_tps and embed_seconds_per_text above 0")
    listed = list(base.get("speech_tasks") or [])
    if not listed:
        bad.append("bundle_d_baseline.yaml speech_tasks: needs the tasks it measures")
    stray = sorted(set(listed) - known)
    if stray:
        bad.append("bundle_d_baseline.yaml speech_tasks: budget.yaml does not know " + ", ".join(stray))
    for task, m in (base.get("tasks") or {}).items():
        if task not in listed:
            bad.append(f"bundle_d_baseline.yaml tasks.{task}: not among its speech_tasks")
            continue
        for k in ("calls", "first_try", "p50", "p95", "max"):
            v = (m or {}).get(k)
            if v is not None and (not isinstance(v, (int, float)) or isinstance(v, bool) or v < 0):
                bad.append(f"bundle_d_baseline.yaml tasks.{task}.{k}: needs a number, not {v!r}")
    return bad


def fights_problems(data: dict | None = None) -> list[str]:
    """(f510) data/measured/bundle_e_fights.yaml, when it is there: its fight tasks and every task its rows count are tasks budget.yaml
    knows, its goldens are kept recordings, its numbers are numbers (an estimate, operations, re-runs, simulations never below zero)."""
    path = ROOT / "data" / "measured" / "bundle_e_fights.yaml"
    if data is None:
        if not path.exists():
            return []
        data = _load("data/measured/bundle_e_fights.yaml") or {}
    bad: list[str] = []
    known = set((_load("data/rules/budget.yaml").get("tasks") or {}))
    tasks = list(data.get("fight_tasks") or [])
    if not tasks:
        bad.append("bundle_e_fights.yaml fight_tasks: needs the tasks it measures")
    for t in sorted(set(tasks) - known):
        bad.append(f"bundle_e_fights.yaml fight_tasks: budget.yaml does not know {t}")
    limit = data.get("limit_seconds")
    if not isinstance(limit, (int, float)) or isinstance(limit, bool) or limit <= 0:
        bad.append(f"bundle_e_fights.yaml limit_seconds: needs a number above zero, not {limit!r}")
    from engine.recording import calls_file                          # (f732) a kept recording's log, in either form
    kept = not _left_out("replay")                                   # (f785) only a build without data/replay is not told of them
    for name, rows in (data.get("goldens") or {}).items():
        if kept and calls_file(ROOT / "data" / "replay" / "sessions" / str(name)) is None:
            bad.append(f"bundle_e_fights.yaml goldens.{name}: no such recording is kept")
        for i, row in (rows or {}).items():
            for k in ("estimate", "operations", "reruns", "simulations"):
                v = (row or {}).get(k)
                if not isinstance(v, (int, float)) or isinstance(v, bool) or v < 0:
                    bad.append(f"bundle_e_fights.yaml goldens.{name}.{i}.{k}: needs a number, not {v!r}")
            for t in sorted(set((row or {}).get("calls") or {}) - set(tasks)):
                bad.append(f"bundle_e_fights.yaml goldens.{name}.{i}: counts a call of '{t}', not one of its fight tasks")
    return bad


def model_problems(cfg=None, server: dict | None = None) -> list[str]:
    """(f527) config.MODEL and EMBED_MODEL are GGUF ids, each a file's stem in data/runtime/server.yaml (name and sha prefix): the id in
    the data hash names exactly the file the server is started on."""
    import config as _config
    cfg = cfg or _config
    server = _load("data/runtime/server.yaml") if server is None else server
    bad: list[str] = []
    models = (server or {}).get("models") or {}
    for role, ident in (("chat", getattr(cfg, "MODEL", "")), ("embed", getattr(cfg, "EMBED_MODEL", ""))):
        m = next((v for v in models.values() if (v or {}).get("role") == role), None)
        if m is None:
            bad.append(f"server.yaml models: no file with the role {role}")
            continue
        stem = str(m.get("file", "")).rsplit(".", 1)[0]
        prefix = str(ident).rsplit("-", 1)[-1]
        if ident != stem:
            bad.append(f"config.{'MODEL' if role == 'chat' else 'EMBED_MODEL'} is {ident!r}, not the {role} file's id {stem!r} (server.yaml)")
        elif not str(m.get("sha256", "")).startswith(prefix):
            bad.append(f"config.{'MODEL' if role == 'chat' else 'EMBED_MODEL'} {ident!r}: its sha prefix is not the {role} file's sha256")
    return bad


def sampling_problems(S: dict | None = None) -> list[str]:
    """(f527) data/rules/sampling.yaml: a base table, a task table and a retry step above 0 (the keys and ranges are llm/llama.py
    sampler_problems', the task names budget_problems')."""
    S = _load("data/rules/sampling.yaml") if S is None else S
    bad: list[str] = []
    if not isinstance(S.get("base"), dict) or not S["base"]:
        bad.append("sampling.yaml base: needs the table laid under every task's own values")
    if not isinstance(S.get("tasks"), dict):
        bad.append("sampling.yaml tasks: needs a table of tasks")
    step = S.get("retry_temperature_step")
    if isinstance(step, bool) or not isinstance(step, (int, float)) or not 0 < step <= 1:
        bad.append("sampling.yaml retry_temperature_step: needs a number above 0 and at most 1")
    from llm import llama                                                   # (f587) the arms: real samplers in range, real tasks
    arms = S.get("arms") or {}
    if not isinstance(arms, dict) or not all(isinstance(v, dict) for v in arms.values()):
        return bad + ["sampling.yaml arms: a table of arms, each a table of samplers"]
    for name, values in arms.items():
        if "temperature" in values:
            bad.append(f"sampling.yaml arms.{name}: an arm sets no temperature (a task's own is kept)")
        bad += [p.replace("sampling.yaml tasks.", "sampling.yaml arms.") for p in llama.sampler_problems({name: values}, base=S.get("base") or {})
                if "arms." in p.replace("sampling.yaml tasks.", "sampling.yaml arms.")]
    known = set((_load("data/rules/budget.yaml").get("tasks") or {}))
    for t in S.get("arm_tasks") or []:
        if known and t not in known:
            bad.append(f"sampling.yaml arm_tasks: '{t}' is no task the game asks for")
    import config as _config
    if _config.SAMPLING_ARM and _config.SAMPLING_ARM not in arms:
        bad.append(f"DND_SAMPLING_ARM '{_config.SAMPLING_ARM}' is none of sampling.yaml's arms ({', '.join(arms)})")
    return bad


def cards_problems(C: dict | None = None) -> list[str]:
    """(f527) data/tools/cards.yaml: the minimum cards named for each backend are cards the file knows, and every device pattern is a
    regular expression for a known card. (f785) Skipped in a built game without data/tools."""
    import re as _re
    C = _tools("cards.yaml") if C is None else C
    if C is None:
        return []
    bad: list[str] = []
    cards = set((C or {}).get("cards") or {})
    minimum = (C or {}).get("minimum") or {}
    if not isinstance(minimum, dict) or not {"cuda", "vulkan"} <= set(minimum):
        bad.append("cards.yaml minimum: needs the minimum card for cuda and for vulkan")
    for backend, card in (minimum.items() if isinstance(minimum, dict) else []):
        if card not in cards:
            bad.append(f"cards.yaml minimum.{backend}: '{card}' is not in cards")
    for card, pat in ((C or {}).get("patterns") or {}).items():
        if card not in cards:
            bad.append(f"cards.yaml patterns: '{card}' is not in cards")
        try:
            _re.compile(str(pat))
        except _re.error as e:
            bad.append(f"cards.yaml patterns.{card}: not a regular expression ({e})")
    return bad


def priced_on_problems(C: dict | None = None, profile: dict | None = None) -> list[str]:
    """(f811) The card the turn budget is priced on is declared once, cards.yaml priced_on, a card the file knows, and the measured
    profile (data/measured/card_profile.yaml) is that card's. Skipped in a built game without data/tools, or with no profile."""
    C = _tools("cards.yaml") if C is None else C
    if C is None:
        return []
    if profile is None:
        prof = ROOT / "data" / "measured" / "card_profile.yaml"
        profile = (_load("data/measured/card_profile.yaml") or {}) if prof.exists() else None
    priced = (C or {}).get("priced_on")
    if not priced:
        return ["cards.yaml priced_on: needs the card the turn budget is priced on"]
    if priced not in ((C or {}).get("cards") or {}):
        return [f"cards.yaml priced_on: '{priced}' is not in cards"]
    if profile is not None and profile.get("card") != priced:
        return [f"card_profile.yaml: measured on '{profile.get('card')}', but cards.yaml priced_on is '{priced}': measure that card "
                f"(tools/card_profile.py --write) or change priced_on"]
    return []


def grammar_problems() -> list[str]:
    """(f527) Every contract's schema converts to the grammar llama-server is sent (llm/gbnf.py), the many-reply ones built at run time
    included: a schema outside the converter's subset (a string pattern, say) is named here, before a call could be refused for it."""
    from llm import contracts, gbnf
    from pydantic import BaseModel
    bad: list[str] = []
    classes = [o for o in vars(contracts).values() if isinstance(o, type) and issubclass(o, BaseModel) and o is not BaseModel
               and o.__module__ == contracts.__name__]
    items = [(c.__name__, c) for c in classes] + [("NPCReplyMany(2)", contracts.many_reply(["a", "b"])),
                                                  ("NPCReplyMany(3, promised)", contracts.many_reply(["a", "b", "c"], promised=True)),
                                                  ("NPCReply(no note)", contracts.reply_contract(False, noted=False)),      # (f808)
                                                  ("NPCReply(promised, no note)", contracts.reply_contract(True, noted=False)),
                                                  ("NPCReply(answered)", contracts.reply_contract(answered=120)),              # (f1055)
                                                  ("NPCReply(heard)", contracts.heard_contract(contracts.NPCReply, ("a", "b"), ("none",)))]     # (f1033)
    for name, cls in items:
        try:
            gbnf.grammar(cls.model_json_schema())
        except gbnf.SchemaError as e:
            bad.append(f"contracts.{name}: its schema has no grammar ({str(e)[:160]})")
    return bad


def ceilings_problems(ceil: dict | None = None) -> list[str]:
    """(f490) data/measured/prompt_ceilings.yaml, when it is there: every speech task the baseline names has a ceiling, each a whole number
    of characters, none for a task the baseline does not name; the closing's marks name speech tasks and are numbers."""
    if ceil is None:
        if not (ROOT / "data" / "measured" / "prompt_ceilings.yaml").exists():
            return []
        ceil = _load("data/measured/prompt_ceilings.yaml") or {}
    bad: list[str] = []
    listed = set((_load("data/measured/bundle_d_baseline.yaml") or {}).get("speech_tasks") or [])
    tops = ceil.get("ceilings") or {}
    for task in sorted(listed - set(tops)):
        bad.append(f"prompt_ceilings.yaml ceilings: no ceiling for the speech task {task}")
    for task, v in tops.items():
        if task not in listed:
            bad.append(f"prompt_ceilings.yaml ceilings.{task}: not a speech task the baseline names")
        n = (v or {}).get("chars") if isinstance(v, dict) else None
        if not isinstance(n, int) or isinstance(n, bool) or n < 1:
            bad.append(f"prompt_ceilings.yaml ceilings.{task}.chars: a whole number of characters above zero")
    marks = ceil.get("closing") or {}
    for task in sorted(set(marks.get("first_try_tasks") or []) - listed):
        bad.append(f"prompt_ceilings.yaml closing.first_try_tasks: {task} is not a speech task the baseline names")
    for k in ("first_try_points", "many_points", "npc_conversation_p95"):
        v = marks.get(k)
        if not isinstance(v, int) or isinstance(v, bool) or v < 0:
            bad.append(f"prompt_ceilings.yaml closing.{k}: a whole number")
    return bad


def gate_problems(F: dict | None = None, measured: dict | None = None) -> list[str]:
    """(f719) data/replay/gate.yaml, the live gate's floors (the owner's numbers; unset until the owner sets them) and the sizes of
    its quick run; and data/measured/live_gate.yaml, once a whole run has written it: the four measures it holds."""
    HELD = ("reading_share", "phantoms_per_100", "unknown_names_per_100", "stiff_sent_back_share", "p95_seconds", "over_limit", "stand_ins",
            "leaks", "townsperson_prompt_p95_chars", "first_try_share",       # (f723) the speech work's three
            "leak_lines_with_news")                                           # (f729) whether the leak count could have failed
    F = _unshipped("data/replay/gate.yaml") if F is None else F
    if F is None:
        return []                                                      # (f785) a build without data/replay has no gate to hold
    bad = []
    held = F.get("floors")
    if not isinstance(held, dict) or set(held) != set(HELD):
        return [f"gate.yaml floors: one for each of {', '.join(sorted(HELD))}"]
    for name, v in held.items():
        if v is not None and (isinstance(v, bool) or not isinstance(v, (int, float)) or v < 0):
            bad.append(f"gate.yaml floors.{name}: a number, or nothing while the owner has not set it")
        elif v is not None and name.endswith("_share") and v > 1:
            bad.append(f"gate.yaml floors.{name}: a share, from 0 to 1")
    speakers = F.get("speakers")                                       # (f723) each kind's tasks are tasks the budget knows
    known = set(_load("data/rules/budget.yaml").get("tasks") or {})
    if not isinstance(speakers, dict) or not speakers or not all(isinstance(v, list) and v and set(v) <= known for v in speakers.values()):
        bad.append("gate.yaml speakers: each kind of speaker with a list of budget.yaml tasks")
    readings = F.get("readings")                                       # (f729) the calls that read a line before someone speaks
    if (not isinstance(readings, dict) or not set(readings) <= set(speakers if isinstance(speakers, dict) else {})
            or not all(isinstance(v, list) and v and set(v) <= known for v in readings.values())):
        bad.append("gate.yaml readings: a kind of speaker (one of speakers) with the budget.yaml tasks that read a line before they speak")
    quick = F.get("quick") or {}
    for name in ("cases", "lines"):
        if not isinstance(quick.get(name), int) or isinstance(quick.get(name), bool) or quick[name] < 1:
            bad.append(f"gate.yaml quick.{name}: a whole number, at least 1")
    if measured is None and (ROOT / "data" / "measured" / "live_gate.yaml").exists():
        measured = _load("data/measured/live_gate.yaml")
    if measured is not None and not (isinstance(measured, dict) and all(isinstance(measured.get(k), dict) for k in ("reading", "inventions", "speech", "time"))):
        bad.append("data/measured/live_gate.yaml: the gate's four measures (run tools/live_gate.py again)")
    return bad


def voice_problems(tongues: dict | None = None, slip: dict | None = None) -> list[str]:
    """(f727) A voice in every line, a slip as rolled (engine/voice_profile.py manner, slip): each tongue has a manner and its slips
    of grammar apart from it, both behaviour with no quoted words (habits is no longer read); the slip's odds by fluency and its
    two lines (speech.yaml slip). With nothing given, the data's own.
    (f999) No manner holds a word for a temper (speech.yaml temper_words): it would be every such speaker's, whatever their traits."""
    if tongues is None:
        tongues = {**(_load("data/rules/quirks.yaml").get("tongues") or {}), **(_load("data/rules/speech.yaml").get("tongues") or {})}
    SL = (_load("data/rules/speech.yaml").get("slip") if slip is None else slip) or {}
    bad: list[str] = []
    tempers = _load("data/rules/speech.yaml").get("temper_words")
    if not (isinstance(tempers, list) and tempers and all(isinstance(w, str) and w.strip() for w in tempers)):
        bad.append("speech.yaml temper_words: a list of the words for a temper that no tongue's manner may hold")
        tempers = []
    for t, spec in tongues.items():
        held = [w for w in tempers if re.search(rf"\b{re.escape(w)}\b", str(spec.get("manner") or ""), re.I)]
        if held:
            bad.append(f"tongue '{t}': manner holds a word for a temper ({', '.join(held)}); an accent gives none")
        if not (isinstance(spec.get("manner"), str) and spec["manner"].strip() and not QUOTED.search(spec["manner"])) or "habits" in spec:
            bad.append(f"tongue '{t}': manner (how their Common sounds in every reply) must describe behaviour, no quoted words; habits is no longer read")
        if not (isinstance(spec.get("slips"), list) and all(isinstance(x, str) and x.strip() and not QUOTED.search(x) for x in spec["slips"])):
            bad.append(f"tongue '{t}': slips is a list of its slips of grammar (none is allowed), behaviour only, no quoted words")
    odds = SL.get("one_in") or {}
    if set(odds) != {"learner", "fluent"} or not all(isinstance(v, int) and not isinstance(v, bool) and v >= 1 for v in odds.values()):
        bad.append("speech.yaml slip.one_in: learner and fluent, each a whole number from 1 (one reply in so many)")
    if not isinstance(SL.get("shown"), str) or "{slip}" not in SL["shown"]:
        bad.append("speech.yaml slip.shown: the line for a reply whose grammar slips, with {slip} in its place")
    if not isinstance(SL.get("clean"), str) or not SL["clean"].strip():
        bad.append("speech.yaml slip.clean: the line for a reply whose grammar is clean")
    return bad


@_once
def check() -> list[str]:
    broken = []
    for f in sorted((ROOT / "data").rglob("*.yaml")):              # every data file, not only the ones cross-checked below
        try:
            _load(f.relative_to(ROOT).as_posix())
        except Exception as e:
            broken.append(f"{f.relative_to(ROOT).as_posix()}: {_why(f.relative_to(ROOT).as_posix(), e)}")   # (f776) told with its line and caret
    if broken:
        return broken
    S = _load("data/rules/speech.yaml")
    Q = _load("data/rules/quirks.yaml")
    B = _load("data/world/banter.yaml")
    P = _load("data/rules/party.yaml")
    MT = _load("data/world/mentor.yaml")
    peoples_file = {p["id"] for p in _load("data/world/peoples.yaml")}
    bad: list[str] = []

    def need(ok, msg):
        if not ok:
            bad.append(msg)

    # (c125) A heard remark or its absence must have viewer-safe wording on the trial camp route.
    arc_rules = _load("data/rules/arcs.yaml")
    camp_words = arc_rules["camp_approach"].get("observation")
    for name in ("voice", "unclear_words", "distant_words", "close", "distant", "watching", "asleep", "awake",
                 "wary", "alarm", "withdraw"):
        line = camp_words.get(name) if isinstance(camp_words, dict) else None
        need(isinstance(line, str) and line.strip() and not DASHED.search(line),
             f"arcs.yaml camp_approach.observation.{name}: needs a line of story text")

    # (c202) Each site can expose a public landmark without revealing its private clue.
    for template in [arc_rules["template_defaults"], *_load("data/world/arcs.yaml")]:
        landmark = template.get("site_landmark", arc_rules["template_defaults"].get("site_landmark"))
        need(isinstance(landmark, str) and landmark.strip() and not DASHED.search(landmark),
             f"arcs.yaml {template.get('id', 'template_defaults')}.site_landmark: needs public story text")

    # (c111) A rejected hunting passage must always have a renderable account of the encounter.
    from string import Formatter
    from engine import observation_answers
    bad.extend(observation_answers.problems(_load("data/rules/voice.yaml").get("observation_answers")))
    observation = _load("data/rules/creatures.yaml").get("observation", {})
    for key in ("tracks", "lost_tracks", "lost", "close", "distant", "asleep_one", "asleep_many", "awake_one", "awake_many"):
        template = observation.get(key) if isinstance(observation, dict) else None
        try:
            fields = {name for _, name, _, _ in Formatter().parse(template or "") if name is not None}
            valid = isinstance(template, str) and bool(template.strip()) and fields == ({"group"} if key in ("close", "distant") else set())
            if valid:
                template.format(group="two wolves")
        except (AttributeError, KeyError, IndexError, TypeError, ValueError):
            valid = False
        need(valid, f"creatures.yaml needs a valid observation.{key}")

    # ---- peoples and cultures
    cultures = S.get("cultures", {})
    tongues = {**Q.get("tongues", {}), **S.get("tongues", {})}
    for p in S.get("hire_peoples", {}):
        need(p in peoples_file, f"speech.yaml hire_peoples: '{p}' is not a people in peoples.yaml")
        need(p in S.get("peoples", {}), f"speech.yaml hire_peoples: '{p}' has no cultures under peoples")
    for p, weights in S.get("peoples", {}).items():
        need(p in peoples_file, f"speech.yaml peoples: '{p}' is not a people in peoples.yaml")
        for c, wt in (weights or {}).items():
            need(c in cultures, f"speech.yaml peoples.{p}: culture '{c}' does not exist")
            need(isinstance(wt, (int, float)) and wt > 0, f"speech.yaml peoples.{p}.{c}: weight must be above zero")
    regions_file = {r["id"] for r in _load("data/world/regions.yaml")}
    for r, weights in S.get("regions", {}).items():                                     # (f347) residents are raised by region too
        need(r in regions_file, f"speech.yaml regions: '{r}' is not a region in regions.yaml")
        for c, wt in (weights or {}).items():
            need(c in cultures, f"speech.yaml regions.{r}: culture '{c}' does not exist")
            need(isinstance(wt, (int, float)) and wt > 0, f"speech.yaml regions.{r}.{c}: weight must be above zero")
    for c, spec in cultures.items():
        need(isinstance(spec.get("home"), str) and spec["home"], f"speech.yaml cultures.{c}: needs a home")
        t = spec.get("tongue", "")
        need(not t or t in tongues, f"speech.yaml cultures.{c}: tongue '{t}' is not defined in quirks.yaml or speech.yaml")
        need(bool(spec.get("dialect")), f"speech.yaml cultures.{c}: needs at least one dialect line")
        for line in spec.get("dialect", []):
            need(not QUOTED.search(line), f"speech.yaml cultures.{c}.dialect: behaviour only, no quoted words: {line!r}")
        need(isinstance(spec.get("sayings", []), list), f"speech.yaml cultures.{c}: sayings must be a list")
        need(isinstance(spec.get("imagery", []), list), f"speech.yaml cultures.{c}: imagery must be a list")
    seen: dict[str, str] = {}
    for t, spec in tongues.items():
        words = spec.get("words", {}) or {}
        need(bool(spec.get("home")), f"tongue '{t}': needs a home")
        for w in spec.get("offer", []) or []:
            need(w in words, f"tongue '{t}': offers '{w}', which is not one of its words")
        for w in words:
            need(w not in seen, f"the word '{w}' belongs to both '{seen.get(w)}' and '{t}'")
            seen[w] = t

    bad.extend(voice_problems(tongues, S.get("slip")))

    # ---- the profile tables
    strengths = set(S.get("strength", {}).get("weights", {}))
    need(strengths == {"light", "moderate", "strong"}, "speech.yaml strength.weights: needs light, moderate and strong")
    need(set(S.get("culture", {}).get("show", {})) == strengths, "speech.yaml culture.show: needs a chance for every strength")
    need(set(S.get("culture", {}).get("weights", {})) == {"dialect", "transfer_learner", "transfer_fluent", "saying", "imagery", "word"},
         "speech.yaml culture.weights: needs dialect, transfer_learner, transfer_fluent, saying, imagery and word")
    need(set(S.get("fluency", {}).get("weights", {})) == {"native", "fluent", "learner"}, "speech.yaml fluency.weights: needs native, fluent and learner")
    for g in ("imagery_gap", "saying_gap", "word_gap"):
        need(isinstance(S.get(g), int) and S[g] >= 0, f"speech.yaml {g}: a whole number of lines, zero or more")
    need(set(Q.get("material") or {}) == {"curse", "oath"},
         "quirks.yaml material: only curse and oath are read; sayings and home words go by speech.yaml culture (one system, not two)")
    for e in (S.get("emotions") or {}).values():
        need(e in S.get("tells", {}), f"speech.yaml emotions: '{e}' has no tells")
    for e, opts in (S.get("tells") or {}).items():
        need(bool(opts), f"speech.yaml tells.{e}: needs at least one way of showing it")
        for o in opts or []:
            need(not QUOTED.search(o), f"speech.yaml tells.{e}: behaviour only, no quoted words: {o!r}")
    for k, opts in (S.get("expression") or {}).items():
        need(bool(opts), f"speech.yaml expression.{k}: needs at least one way of showing it")
    bgs = S.get("backgrounds", {})
    for b, spec in bgs.items():
        need((spec or {}).get("weight", 0) > 0 and (spec or {}).get("family"), f"speech.yaml backgrounds.{b}: needs a weight above zero and a family")
    for c, mults in (S.get("culture_backgrounds") or {}).items():
        need(c in cultures, f"speech.yaml culture_backgrounds: culture '{c}' does not exist")
        for b, mlt in (mults or {}).items():
            need(b in bgs, f"speech.yaml culture_backgrounds.{c}: background '{b}' does not exist")
            need(isinstance(mlt, (int, float)) and mlt >= 0, f"speech.yaml culture_backgrounds.{c}.{b}: must be zero or more")

    # ---- temperaments, voices, motives
    temps = set(P.get("temperaments", {}))
    motives = set(P.get("motives", {}))
    need(bool(P.get("lines")), "party.yaml: needs at least one line a hire will not cross")
    tiers = [n for _, n in P.get("bond", {}).get("tiers", [])]
    for t in tiers:
        need(bool((P["bond"].get("regard") or {}).get(t)), f"party.yaml bond.regard: tier '{t}' needs a line on how they are with the player")
    for t in temps:
        need(len(Q.get("blueprints", {}).get(t, [])) >= 2, f"quirks.yaml blueprints: temperament '{t}' needs at least two lines")
        for key in ("say", "quip"):
            need(bool(P["temperaments"][t].get(key)), f"party.yaml temperaments.{t}: needs '{key}'")
    for t, lines in (Q.get("blueprints") or {}).items():
        need(t in temps, f"quirks.yaml blueprints: '{t}' is not a temperament in party.yaml")
        for b in lines:
            need(not QUOTED.search(b["say"]), f"quirks.yaml blueprints.{t}: behaviour only, no quoted words: {b['say']!r}")
            for v in b.get("not_with", []):
                need(v in Q.get("voices", {}), f"quirks.yaml blueprints.{t}: not_with names unknown voice '{v}'")
    voices = Q.get("voices", {})
    need(any(spec.get("weight", 1) > 0 for spec in voices.values()), "quirks.yaml voices: at least one voice must have a weight above zero")
    kinds_v = {"persistent", "conditional", "offered"}
    need(set(Q.get("voice_show", {})) == {"conditional"}, "quirks.yaml voice_show: needs a chance for conditional voices")
    for v, spec in voices.items():
        need("prompt" in spec, f"quirks.yaml voices.{v}: needs a prompt (may be empty)")
        need(spec.get("kind") in kinds_v, f"quirks.yaml voices.{v}: kind must be persistent, conditional or offered")
        need(not QUOTED.search(spec.get("prompt", "").replace("{", "")), f"quirks.yaml voices.{v}: behaviour only, no quoted words")
        w = spec.get("weight", 1)
        need(isinstance(w, (int, float)) and w >= 0, f"quirks.yaml voices.{v}: weight must be zero or more")
    for table in ("secret_themes", "secret_fallback"):
        for m in (Q.get(table) or {}):
            need(m in motives, f"quirks.yaml {table}: '{m}' is not a motive in party.yaml")
    for m in motives:
        need(len((Q.get("secret_themes") or {}).get(m, [])) == 2, f"quirks.yaml secret_themes: motive '{m}' needs two themes (trusted, devoted)")
        need(len((Q.get("secret_fallback") or {}).get(m, [])) == 2, f"quirks.yaml secret_fallback: motive '{m}' needs two written fallbacks")
    for h, spec in (Q.get("habits") or {}).items():                  # (f379) where a habit can happen
        need(spec.get("where", "") in ("", "building", "open_air"), f"quirks.yaml habits.{h}: where is building or open_air, or absent for anywhere")
    H = Q.get("habituation") or {}
    for k in ("react_chance", "bond_share"):
        vals = H.get(k) or []
        need(bool(vals) and all(isinstance(v, (int, float)) and 0 <= v <= 1 for v in vals) and vals == sorted(vals, reverse=True),
             f"quirks.yaml habituation.{k}: a list of chances from 0 to 1, never rising (it wears in, it does not come back)")
    for m in (Q.get("errands") or {}):
        need(m in motives, f"quirks.yaml errands: '{m}' is not a motive in party.yaml")
    for table in ("repeat_manner",):
        need("default" in Q.get(table, {}), f"quirks.yaml {table}: needs a default")
    for sit, table in (Q.get("subtext") or {}).items():
        need("default" in (table or {}), f"quirks.yaml subtext.{sit}: needs a default")
    kinds = Q.get("detail_kinds", {})
    levels = ("light", "personal", "heavy")
    need(bool(Q.get("detail_first")), "quirks.yaml: needs detail_first")
    need(Q.get("detail_first_gravity") in levels, "quirks.yaml detail_first_gravity: light, personal or heavy")
    need(isinstance(kinds, dict) and len(kinds) >= 4, "quirks.yaml detail_kinds: needs at least four subjects, each with its weight")
    for k, g in (kinds.items() if isinstance(kinds, dict) else []):
        need(g in levels, f"quirks.yaml detail_kinds: '{k}' has weight '{g}'; it must be light, personal or heavy")
    AT = Q.get("answer_told") or {}
    need(bool(AT.get("about")), "quirks.yaml answer_told: needs 'about', what the player must be telling them, for the meaning check")
    need(bool(AT.get("rule")) and all(k in (Q.get("subtext") or {}) for k in AT.get("when", [])),
         "quirks.yaml answer_told: needs a rule, and 'when' may name only situations in subtext")

    # ---- Maren: where things stand, and what she waits for, apart
    ch = MT.get("chat") or {}
    need(bool(ch.get("objective_about")), "mentor.yaml chat.objective_about: needs what talk about the next step sounds like, for the meaning check")
    for st, spec in (ch.get("stages") or {}).items():
        need(bool((spec or {}).get("state")) and bool((spec or {}).get("objective")), f"mentor.yaml chat.stages.{st}: needs a state and an objective")

    # ---- banter
    hooks = B.get("banter", {}).get("hooks", {})
    for h in ("hurt", "carried", "hard_fight", "lost_fight", "fallen", "promotion", "warned", "player", "mood", "news", "arrival", "weather",
              "mundane", "personal", "shared", "remembered"):
        need(h in hooks, f"banter.yaml hooks: missing '{h}'")
    RM = B.get("banter", {}).get("remembered") or {}
    need(all(isinstance(RM.get(k), (int, float)) for k in ("where_they_fell", "at_rest")) and bool(RM.get("by_days"))
         and all(isinstance(x, (int, float)) for x in RM.get("by_days") or []),
         "banter.yaml remembered: where_they_fell, at_rest and by_days (weights for the dead remembered, by weeks since)")
    R = S.get("regard", {})
    need(all(isinstance(R.get(k), (int, float)) and 0 <= R[k] <= 1 for k in ("show", "emotional")),
         "speech.yaml regard: needs show and emotional, each a chance from 0 to 1")
    wants = B.get("banter", {}).get("wants") or {}
    for key in ("personal_self", "personal_other", "shared", "hurt_self", "hurt_other", "hard_fight", "lost_fight", "fallen",
                "promotion_self", "promotion_other", "warned_self", "warned_other", "arrival", "rest", "default"):
        need(key in wants, f"banter.yaml wants: missing '{key}'")
    BB = B.get("banter", {})
    need(all(isinstance(BB.get(k), (int, float)) for k in ("fight_chance", "fight_easy_chance", "fight_easy_cooldown")),
         "banter.yaml banter: needs fight_chance, fight_easy_chance and fight_easy_cooldown")
    need(bool(BB.get("group")) and BB.get("most_speakers") in (2, 3),
         "banter.yaml banter: needs group (what three talking together is) and most_speakers (2 or 3)")
    from engine import actions as _ac
    from scenes import world_prompts as _wp
    try:
        from scenes.world import WorldScene as _WS
    except Exception as e:                            # the scene cannot import: that is its own failure, reported as one problem
        need(False, f"the scene cannot be imported to check the action registry against it: {e}")
    else:
        for on in (False, True):                          # (f886) the reader's table and its text, forage_seek_told off and on
            for p_ in _ac.problems(_WS, _wp.interpret_system(forage_seek=on), _ac.table(on)):
                need(False, p_)
        from scenes import intercepts as _ic
        for p_ in _ic.problems(_WS):
            need(False, p_)
        from scenes import plan_repairs as _pr                 # (f333) the plan repairs, declared like the intercepts
        for p_ in _pr.problems(_WS):
            need(False, p_)
    from engine import reach as _rc                          # (f344) what is within reach: real trades with tools, real place types
    for p_ in _rc.problems({r_["id"] for r_ in _load("data/world/roles.yaml")}, {p_.get("type", "") for p_ in _load("data/world/places.yaml")}):
        need(False, p_)
    from engine import threads as _th                        # (f331) the engine's own situations: templates, effect kinds, slots, the pressures that use them
    from llm.contracts import WorldEffect as _WE
    import typing as _ty
    _pl = {p_["id"] for p_ in _load("data/world/places.yaml")}
    from engine import shared_support
    from scenes import support_actions
    bad.extend(shared_support.problems(_load("data/rules/shared_support.yaml"), {row["id"] for row in _load("data/world/roads.yaml")}, _pl))
    bad.extend(support_actions.problems())
    _cr = {c_["id"] for c_ in _load("data/world/bestiary.yaml")}
    for p_ in _th.problems({pr["id"]: pr for pr in _load("data/world/pressures.yaml")}, _ty.get_args(_WE.model_fields["kind"].annotation), _pl, _cr):
        need(False, p_)
    from engine import domain_events as _de, reactions as _rx       # (f330) every reaction points into tables that exist
    _kinds = {getattr(c_, "kind", None) for c_ in _de.Deed.__subclasses__()} | {c_.__dataclass_fields__["kind"].default for c_ in _de.Deed.__subclasses__() if "kind" in c_.__dataclass_fields__}
    _law = _load("data/rules/law.yaml")
    _pulse_rules = _load("data/rules/pulse.yaml")
    _mk = (_pulse_rules.get("effects") or {}).get("marks_keep")
    need(isinstance(_mk, int) and not isinstance(_mk, bool) and _mk > 0,
         f"pulse.yaml effects.marks_keep: the most marks a place or a road keeps must be a whole number above 0 (it is {_mk!r})")   # (f540)
    from engine import pulse as _pu
    bad += _held("pulse.yaml stays.", _pu.stays_problems, _pulse_rules.get("stays"))             # (f1058) someone placed in a town for a time
    for p_ in _rx.problems({k for k in _kinds if isinstance(k, str)}, set(Q.get("deeds") or {}), set(_load("data/rules/standing.yaml").get("deeds") or {}),
                           {k for k in (_pulse_rules.get("reputation") or {}) if k != "trust_per_point"}, set((_law.get("heat") or {}).get("gain") or {}),
                           set(_law.get("offenses") or {})):
        need(False, p_)
    from engine import world_improv as _wi                   # (f332) what an improvisation may make true
    for p_ in _wi.problems():
        need(False, p_)
    from engine import look as _look                          # (f388) a look for every people of the world, and no other
    from world.loader import authored as _lw                   # (f451) the one parse of the written world
    for p_ in _look.problems(_lw()):
        need(False, p_)
    PT_ = _load("data/rules/pastimes.yaml")
    _roles = {r_["id"] for r_ in _load("data/world/roles.yaml")}
    _goods_ids = {g_["id"] for g_ in _load("data/world/goods.yaml")}                         # (f545) a ware names a real good or material
    from engine import items as _items
    _mats = set(_items.MATERIALS)
    for r_ in _load("data/world/roles.yaml"):
        for w_ in r_.get("sells") or []:
            if w_.get("kind") == "item":
                need(w_.get("item") in _goods_ids, f"roles.yaml {r_['id']} sells '{w_.get('id')}': item '{w_.get('item')}' is not a good")
            elif w_.get("kind") == "material":
                need(w_.get("item") in _mats, f"roles.yaml {r_['id']} sells '{w_.get('id')}': item '{w_.get('item')}' is not a material")
    from engine import clock as _clock, doings as _doings, moments as _moments                 # (f348) doings by role and period; moments by place and period
    _types = {p_.get("type", "") for p_ in _load("data/world/places.yaml")}
    bad += _doings.problems(_roles, set(_clock.PERIOD_NAMES), _types | {"road", "dungeon", "home"})    # (f449) `at`: the kinds of place, the made ones too
    bad += _moments.problems(_roles, _types, set(_clock.PERIOD_NAMES))
    from engine import town_memory as _tm                                                       # (f484) every kind with a term and a cap
    bad += _tm.problems()
    from engine import brief as _brief                                                          # (f486) the brief's numbers and words
    bad += _brief.problems()
    from engine import reply as _reply, voice_rules as _stances                                 # (f724) the decision for a reply: its tables
    bad += _reply.problems() + _stances.stance_problems()
    from engine import law as _law_rules                                                      # (f824) the assault's key and its effects
    bad += _law_rules.problems()
    from engine import voices as _voices                                                      # (f350) voice kits: behaviour, never sound
    bad += _voices.problems()
    from engine import situations as _sit                                                    # (f542) a situation's parts: lists, caps, phrases
    bad += _sit.problems()
    from engine import situation_parts as _sp                                               # (f545) how the parts are written in
    bad += _sp.problems()
    for r_ in _sit.S.get("never_roles") or ():
        need(r_ in _roles, f"situations.yaml never_roles: '{r_}' is not a role")
    for r_ in _load("data/rules/threads.yaml").get("never_roles") or ():                   # (f542's review) one list of trades never cast
        need(r_ in set(_sit.S.get("never_roles") or ()), f"situations.yaml never_roles: lacks '{r_}', which the engine's own situations never cast")
    RD_ = _load("data/rules/road.yaml")                                                       # (f427) what stops the walk, and who is there
    need(RD_.get("journey_clock") in ("off", "count", "retry"), "road.yaml journey_clock: off, count or retry")
    need(isinstance(RD_.get("condition_needs"), bool), "road.yaml condition_needs: expected true or false")
    need(isinstance(RD_.get("condition_default_check"), bool), "road.yaml condition_default_check: expected true or false")
    from engine import checks as _road_checks, ruling as _road_ruling
    weights = RD_.get("aid_weights")
    need(isinstance(weights, dict) and set(weights) == {"need"}, "road.yaml aid_weights: road aid consumes only need")
    weight = weights.get("need") if isinstance(weights, dict) else None
    default = weight.get("default_overcome") if isinstance(weight, dict) else None
    need(isinstance(default, dict) and default.get("check") in (*_road_checks.CHECKS, *_road_ruling.ATTRS)
         and type(default.get("minutes")) is int and default["minutes"] > 0,
         "road.yaml need.default_overcome: expected a check family and positive whole minutes")
    difficulties = default.get("hard_by_tier") if isinstance(default, dict) else None
    need(isinstance(difficulties, dict) and set(difficulties) == set(RD_["tiers"])
         and all(value in _road_ruling.HARDER for value in difficulties.values()),
         "road.yaml need.default_overcome.hard_by_tier: expected a difficulty for every stop tier")
    need(isinstance(RD_.get("aid_doing"), str) and RD_["aid_doing"].count("{need}") == 1 and not set("-–—") & set(RD_["aid_doing"]),
         "road.yaml aid_doing: the holder's doing, with {need} once and no dash (c210)")
    relief_ = RD_.get("relief_check")
    need(isinstance(relief_, dict) and set(relief_) == {"list_items", "scenery_chars", "quote_chars"}
         and all(type(v) is int and v > 0 for v in relief_.values()),
         "road.yaml relief_check: list_items, scenery_chars and quote_chars, each a whole number above 0 (c210)")
    for k_ in RD_.get("stops", []):
        need(k_ in RD_.get("kinds", {}), f"road.yaml stops: '{k_}' is not a kind of happening (kinds)")
    need("sight" not in RD_.get("stops", []), "road.yaml stops: a passing sight never stops the walk (the owner, review Q2)")
    need(isinstance(RD_.get("landmarks_kept"), int) and RD_["landmarks_kept"] > 0
         and isinstance(RD_.get("landmark_margin"), (int, float)) and 0 <= RD_["landmark_margin"] < 0.5,
         "road.yaml: landmarks_kept, a count above 0, and landmark_margin, a share under a half (f702)")
    need(isinstance(RD_.get("matter_meets"), bool) and "meeting" in (RD_.get("stop_roles") or {}) and "meeting" in RD_.get("stops", []),
         "road.yaml: matter_meets, true or false, with a meeting that stops the walk and a role for it (f710)")
    need(isinstance(RD_.get("heard_clue"), str) and "{who}" in RD_["heard_clue"] and "{text}" in RD_["heard_clue"]
         and isinstance(RD_.get("sight_must"), str) and RD_["sight_must"].strip(),
         "road.yaml: heard_clue with {who} and {text}, and sight_must, the words a sight's writer is told (f710)")
    from engine import failures as _fl
    for _p in _fl.clause_problems():                                         # (f715)
        need(False, _p)
    from engine.field import F as _FF
    from engine import world_improv as _WI
    from engine import ability_slots, locks, martial
    families = _load("data/rules/passive_families.yaml")["families"]
    for form, spec in ability_slots.P["specialties"].items():
        need(form in martial.FORMS and set(spec["families"]) <= families.keys() and 0 < spec["chance"] <= 1
             and spec["tier"] in ("light", "moderate", "heavy") and spec["reach"] in ("self", "melee", "extended", "ranged"),
             f"ability_slots.yaml: invalid specialty {form}")
    for fn, spec in _FF["functions"].items():
        if "shared_cooldown" in spec:
            need(isinstance(spec["shared_cooldown"], bool) and _FF["min_cooldown"].get(fn, 0) > 0,
                 f"field.yaml: {fn} needs a shared cooldown flag and a positive minimum cooldown")
        if spec.get("requires_family"):
            need(bool(spec["fits"]) and set(spec["fits"]) <= families.keys() and spec.get("resource") == "mana",
                 f"field.yaml: invalid casting families or cost for {fn}")
    ward = locks.LK["ward"]
    need(bool(ward["keepers"]) and set(ward["keepers"]) <= {r["id"] for r in _load("data/world/roles.yaml")}
         and set(ward["protects"]) <= locks.LK["quality_by_worth"].keys() and ward["difficulty"] > 0,
         "law.yaml: ward must name known keepers, worths and a positive difficulty")
    _pc = _FF.get("plain_camp") or {}
    need(isinstance(_pc.get("minutes"), int) and _pc["minutes"] >= 0 and isinstance(_pc.get("share"), (int, float)) and 0 <= _pc["share"] <= 1
         and isinstance(_pc.get("lasts_minutes"), int) and _pc["lasts_minutes"] > 0 and bool(_WI.W.get("camp_words")) and bool(_WI.W.get("camp_refused")),
         "field.yaml plain_camp: minutes, share (0 to 1) and lasts_minutes; improv.yaml camp_words and camp_refused (f716)")
    need(isinstance(RD_.get("landmark_scene_words"), int) and RD_["landmark_scene_words"] >= 2,
         "road.yaml: landmark_scene_words, a count of 2 or more (f709: one shared word names nothing)")
    need(isinstance(RD_.get("ambush_above"), int) and not isinstance(RD_.get("ambush_above"), bool) and RD_["ambush_above"] >= 0,
         "road.yaml ambush_above: a whole number of levels, 0 or more (f705)")
    for k_, r_ in (RD_.get("stop_roles") or {}).items():
        need(r_ in _roles, f"road.yaml stop_roles.{k_}: '{r_}' is not a role")
    import string as _string                                                                  # (f541) the barrier's lines and where it lies
    _bar = RD_.get("barrier") or {}
    _at = _bar.get("at")
    need(isinstance(_at, (int, float)) and not isinstance(_at, bool) and 0 < _at < 1, f"road.yaml barrier.at: a share of the road between 0 and 1 ({_at!r})")
    _ar = _bar.get("ask_ratio")
    need(isinstance(_ar, (int, float)) and not isinstance(_ar, bool) and _ar >= 1, f"road.yaml barrier.ask_ratio: a ratio of 1 or more ({_ar!r})")
    for k_, allowed_ in {"meet": {"onward", "back", "round"}, "round": {"dest", "time"}, "none": {"dest"}, "around": {"road", "why"},
                         "refused": {"road", "why", "dest"}, "wayfinder": {"road", "why"}, "ask": {"road", "why", "dest", "time"}}.items():
        line_ = _bar.get(k_)
        if not isinstance(line_, str) or not line_.strip():
            need(False, f"road.yaml barrier.{k_}: a line is needed")
            continue
        try:
            got_ = {f_ for _, f_, _, _ in _string.Formatter().parse(line_) if f_}
        except ValueError as e_:
            need(False, f"road.yaml barrier.{k_}: {e_}")
            continue
        need(got_ <= allowed_, f"road.yaml barrier.{k_}: {sorted(got_ - allowed_)} are not among {sorted(allowed_)}")
    for path_ in (("hazard", "around_words"), ("aid", "help_words")):
        try:
            re.compile(RD_[path_[0]][path_[1]])
        except (KeyError, re.error) as e_:
            need(False, f"road.yaml {'.'.join(path_)}: {e_}")
    try:
        re.compile(_load("data/rules/guild.yaml")["handin_words"])                     # (f691)
    except (KeyError, re.error) as e_:
        need(False, f"guild.yaml handin_words: {e_}")
    for k_ in ("room_words", "room_refused"):                                             # (f695)
        try:
            re.compile(_load("data/rules/improv.yaml")[k_])
        except (KeyError, re.error) as e_:
            need(False, f"improv.yaml {k_}: {e_}")
    _pw = _load("data/rules/guild.yaml").get("payer_words") or {}                        # (f694)
    need(all(_pw.get(k) for k in ("guild", "asker")), "guild.yaml payer_words: needs guild and asker")
    bad += trial_problems()                                                               # (f771) who stands in a trial
    for t_ in Q.get("in_need", {}).get("kind", []) + Q.get("in_need", {}).get("hard", []):
        need(t_ in Q.get("blueprints", {}), f"quirks.yaml in_need: '{t_}' is not a temperament")
    from engine import voices as _vk                                                         # (f431) a blueprint line a kit forbids
    for t_, lines_ in (Q.get("blueprints") or {}).items():
        for b_ in lines_:
            for mark_ in b_.get("not_with_kit", []):
                ax_, _, op_ = mark_.partition(":")
                need(op_ in (_vk.AXES.get(ax_, {}).get("options") or {}), f"quirks.yaml blueprints.{t_}: not_with_kit '{mark_}' is no voice kit option")
    W_ = _load("data/rules/weather.yaml")                                                     # (f430) the season moves the temperature
    seasons_ = set(_load("data/rules/pulse.yaml")["seasons"]["order"])
    need(set(W_.get("by_season") or {}) == seasons_, f"weather.yaml by_season: needs exactly the seasons {sorted(seasons_)}")
    from engine import routines as _routines                                                  # (f352) routines by period and kind of place
    bad += _routines.problems(_types, set(_clock.PERIOD_NAMES), _roles)
    from engine import motives as _mo                                                        # (f360) known people's steps, by the trait their goal came from
    bad += _mo.problems(set(((_pulse_rules.get("drift") or {}).get("motives") or {}).get("seeds") or {}))
    from engine import consequences as _cq                                                   # (f359) the town answers the stranger's deeds
    bad += _cq.problems(_th.T["templates"], ("kill", "offense", "quest_done", "persuade", "deliver", "dungeon_cleared", "found", "defend", "settled",
                                            "gift", "bribe"))                    # (f589) every kind the ledger keeps
    from engine import starts as _starts                                                      # (f367) starting points for the night run
    bad += _starts.problems(set(_load("data/rules/standing.yaml")["groups"]), set(_pulse_rules["tiers"]), set(_load("data/rules/guild.yaml")["ranks"]))
    from engine import guard as _guard                                                        # (f364) the content guard's categories
    bad += _guard.problems()
    from engine import hygiene as _hygiene                                                    # (f391) the output gate's rules
    bad += _hygiene.problems()
    from engine import entities as _entities                                                  # (f392) the lifecycles
    bad += _entities.problems()
    from engine import objects as _objects                                                    # (f592) things in the world
    bad += _objects.problems()
    from engine import targets as _targets                                                    # (f593) the changes an act can make
    bad += _targets.problems()
    from engine import act as _act                                                            # (f594) an act's ruling, kept
    bad += _act.problems()
    from engine import ruling as _ruling                                                      # (f395) what a character can do beyond the ordinary
    bad += _ruling.problems()
    from engine import body as _body                                                          # (f623) what a body can do, and what a fall takes
    bad += _body.problems()
    from engine import techniques as _techniques                                              # (f396) what hires can do in a fight
    bad += _techniques.problems()
    from engine import spells as _spells                                                      # (f397) the spellbook
    bad += _spells.problems()
    from engine import features as _features                                                  # (f394) the parts of places
    from world.loader import authored as _lw
    bad += _features.problems(_lw())
    from engine import first_sight as _first_sight                                            # (f1035) what a first walk to a place is told by
    bad += _first_sight.problems()
    from engine import invitations as _invitations
    bad += _invitations.problems()
    from engine import trust as _trust                                                        # (f362) trust moved by the engine, by a reply's intent
    import typing as _typing
    from llm.contracts import NPCReply as _NPCReply
    bad += _trust.problems(set(_typing.get_args(_NPCReply.model_fields["intent"].annotation)))
    from engine import stay as _stay                                                          # (f351) the room changing mid-stay
    _wx = {c_["id"] for c_ in _load("data/rules/weather.yaml")["conditions"]}
    bad += _stay.problems(_wx, set(_clock.PERIOD_NAMES), _types)
    _degrees = set(_load("data/rules/checks.yaml")["degrees"])
    need(set((PT_.get("gamble") or {}).get("payout") or {}) == _degrees, "pastimes.yaml gamble.payout: one entry per degree in checks.yaml")
    need(all(r_ in _roles for r_ in (PT_.get("gamble") or {}).get("roles") or []), "pastimes.yaml gamble.roles: every role must be in roles.yaml")
    need(set((PT_.get("haggle") or {}).get("discount") or {}) <= _degrees and "failure" not in ((PT_.get("haggle") or {}).get("discount") or {}),
         "pastimes.yaml haggle.discount: degrees from checks.yaml, never failure (a failed haggle buys nothing)")
    need(all(k in (PT_.get("pray") or {}) for k in ("minutes", "temple_types")), "pastimes.yaml pray: needs minutes and temple_types")
    from engine import drift as _dr
    for p_ in _dr.problems({t_["id"] for t_ in _load("data/traits.yaml")}):
        need(False, p_)
    from engine import candidates as _cd
    from llm.runtime import largest_answer
    for key in ("actions_per_line", "plan_answer_tokens"):
        value = _cd.I.get(key)
        need(type(value) is int and value > 0, f"interpret.yaml: {key} must be a positive integer")
    tokens = _cd.I.get("plan_answer_tokens")
    need(type(tokens) is int and tokens <= largest_answer(), "interpret.yaml: plan_answer_tokens exceeds the configured slot's answer ceiling")
    need({"most_places", "places_by_meaning", "place_floor", "most_people", "people_by_meaning", "person_floor", "about_floor", "about", "always_if_short",
          "generic_words", "function_words", "answer_back_words", "not_act_openers", "act_lead_ins", "act_person_swap", "not_act_first", "named_town_types", "nearest_of_kind"} <= set(_cd.I) and set(_cd.I["about"]) == {"wares", "abilities", "pack", "recipes", "buyers", "stash"},
         "interpret.yaml: needs the counts and floors, an 'about' sentence for wares, abilities, pack, recipes, buyers and stash, generic_words, function_words, named_town_types")
    need(all(isinstance(w, str) and len(w) >= 4 and w == w.lower() for w in _cd.I.get("function_words", [])),
         "interpret.yaml: function_words are lower case words of four letters or more (f709: shorter ones never count)")
    need(isinstance(_cd.I.get("audit_sees_whole_plan"), bool), "interpret.yaml audit_sees_whole_plan: true or false")   # (f843) the key
    need(isinstance(_cd.I.get("ways_out_shown"), bool), "interpret.yaml ways_out_shown: true or false")   # (f881) the key
    need(isinstance(_cd.I.get("quoted_ways_to_reader"), bool), "interpret.yaml quoted_ways_to_reader: true or false")   # (f992) the key
    need(isinstance(_cd.I.get("exit_shortcut_aside"), bool), "interpret.yaml exit_shortcut_aside: true or false")   # (f884) the key
    need(_cd.I.get("exit_shortcut_aside") is not True or _cd.I.get("ways_out_shown") is True,     # (f884) the reader must be shown the ways
         "interpret.yaml exit_shortcut_aside on needs ways_out_shown on: the reader reads every leaving line and must be shown the ways out")
    need(isinstance(_cd.I.get("forage_seek_told"), bool), "interpret.yaml forage_seek_told: true or false")   # (f886) the key
    recent = _cd.I.get("recent_inputs")
    need(isinstance(recent, dict) and all(type(recent.get(k)) is int and recent[k] > 0 for k in
         ("turns", "input_chars", "excerpt_chars", "excerpts_per_kind", "outcomes")),
         "interpret.yaml recent_inputs: positive bounds for submissions, outcomes and excerpts")
    need(isinstance(_cd.I.get("before_a_called_name"), list) and _cd.I["before_a_called_name"]
         and all(isinstance(w, str) and re.fullmatch(r"[a-z']+(?: [a-z']+)*", w) for w in _cd.I["before_a_called_name"]),
         "interpret.yaml: before_a_called_name is a list of lower case words, the ones that may open a sentence before a called name (f841)")
    from engine import severity as _sv
    SVD = _sv.SV
    need(set(SVD.get("level") or {}) == {"light", "personal", "heavy"} and all(set(row) == {"self", "close", "known", "distant"}
         and set(row.values()) <= set(_sv.LEVELS) for row in (SVD.get("level") or {}).values()),
         "severity.yaml level: light, personal and heavy, each with self, close, known and distant, each a level (composed, sobered, shaken, devastated)")
    need(SVD.get("repeat_free_from") in _sv.LEVELS and set((BB.get("director") or {}).get("score", {}).get("opened_up") or {}) == {"close", "known", "distant"}
         and set(((BB.get("director") or {}).get("say") or {}).get("know_player") or {}) == {"close", "known", "distant"},
         "severity.yaml repeat_free_from (a level); banter.yaml director score.opened_up and say.know_player (close, known, distant)")
    need(set(SVD.get("register") or {}) == set(_sv.LEVELS) and isinstance(SVD.get("in_fight"), str) and isinstance(SVD.get("memory"), str)
         and all(set(v) == {"mood", "hours"} for v in (SVD.get("after") or {}).values()) and SVD.get("closeness", {}).get("nobody") in ("close", "known", "distant"),
         "severity.yaml: register for every level, in_fight, memory, after (mood and hours) and closeness")
    need(isinstance(SVD.get("silent_shown"), str) and SVD["silent_shown"].startswith("{name} ") and not set("()[]{}") & set(SVD["silent_shown"][7:]),
         "severity.yaml silent_shown: {name} and then the words of what someone silent does, no brackets: the engine frames them (f848)")
    from engine import voice_profile as _vp
    need("devastated" in (_vp.S.get("tells") or {}), "speech.yaml tells: needs devastated (how each person breaks)")
    need({"witnessed", "fight_now"} <= set(BB.get("situation") or {}) and isinstance(BB.get("fight_death_chance"), int),
         "banter.yaml banter: situation witnessed and fight_now, and fight_death_chance")
    DR = BB.get("director") or {}
    need(all(isinstance(DR.get(k), (int, float)) for k in ("first", "second", "third", "tie_band")) and DR.get("first", 0) <= DR.get("third", 0),
         "banter.yaml director: needs first, second, third (third the highest bar) and tie_band")
    need(set(DR.get("score") or {}) == {"subject", "stance", "caretaker", "shared", "relevant", "relevant_said", "party", "heavy", "opened_up", "small_talk",
                                        "spoke_last", "started_last"},
         "banter.yaml director.score: needs subject, stance, caretaker, shared, relevant, relevant_said, party, heavy, opened_up, small_talk, spoke_last and started_last")
    need(set(DR.get("most") or {}) == {"idle", "pressing", "grave", "deed", "said"} and all(1 <= v <= 3 for v in (DR.get("most") or {}).values()),
         "banter.yaml director.most: idle, pressing, grave, deed and said, each 1 to 3")
    need(all(v in ("light", "personal", "heavy") for v in (DR.get("hook_weight") or {}).values()) and isinstance(DR.get("read_words"), str)
         and set(DR.get("hook_weight") or {}) <= set(((BB.get("hooks") or {}))),
         "banter.yaml director: hook_weight (each a hook, each light, personal or heavy) and read_words (how the player's words are read)")
    need(set(DR.get("say") or {}) >= {"first_player", "first_party", "approve", "disapprove", "agree", "disagree", "look_after", "answer"},
         "banter.yaml director.say: needs a phrase for every part of a plan")
    need(bool((DR.get("caretaker") or {}).get("tempers") is not None and (DR.get("caretaker") or {}).get("roles") is not None),
         "banter.yaml director.caretaker: needs tempers and roles")
    need("deed" in (BB.get("situation") or {}), "banter.yaml situation: needs deed")
    gl = BB.get("group_lines") or []
    need(len(gl) == 2 and 3 <= gl[0] <= gl[1], "banter.yaml banter.group_lines: [fewest, most], at least three so each of the three speaks")
    G = B.get("banter", {}).get("gravity") or {}
    for mo in ("arrival", "ease", "rest", "after_loss"):
        row = (G.get("unasked") or {}).get(mo) or {}
        need(set(row) == {"light", "personal", "heavy"} and all(isinstance(v, (int, float)) and v >= 0 for v in row.values()) and any(row.values()),
             f"banter.yaml gravity.unasked.{mo}: needs light, personal and heavy, each zero or more, not all zero")
    need(G.get("heavy_needs") in [n for _, n in P.get("bond", {}).get("tiers", [])], "banter.yaml gravity.heavy_needs: must be a bond tier in party.yaml")
    need(isinstance(G.get("heavy_gap_days"), (int, float)) and G["heavy_gap_days"] >= 0, "banter.yaml gravity.heavy_gap_days: zero or more")
    need(set(G.get("asked_margin") or {}) == {"light", "personal", "heavy"}, "banter.yaml gravity.asked_margin: needs light, personal and heavy")
    for key, table in wants.items():
        need("default" in (table or {}), f"banter.yaml wants.{key}: needs a default")

    # ---- the ground fights are fought on (battlefields.yaml): every family well-formed, every tag a real one
    from engine import battlefield as _bf
    from engine import battlefield_builder as _bb
    import random as _random
    need(set(_bb.B.get("sides") or {}) == {"none", "one", "two"} and abs(sum((_bb.B["sides"] or {}).values()) - 1.0) < 1e-6,
         "battlefields.yaml sides: none, one and two, adding up to 1")
    need("default" in _bb.B, "battlefields.yaml: needs a default family")
    for fam in _bb.FAMILIES:
        spec = _bb.B[fam] or {}
        need(bool(spec.get("main")) and bool(spec.get("side")), f"battlefields.yaml {fam}: needs main and side zones")
        for z in (spec.get("main") or []) + (spec.get("side") or []):
            need(bool(z.get("name")) and all(t in _bf.TERRAIN_TAGS for t in z.get("tags", [])),
                 f"battlefields.yaml {fam}: '{z.get('name', '?')}' needs a name and known tags")
            need(z.get("way", "open") in _bf.EDGE_TAGS, f"battlefields.yaml {fam}: '{z.get('name', '?')}' has an unknown way")
        f = _bb.build(fam, _random.Random(7))
        probs = _bf.validate(type("F", (), {"battlefield": f, "fighters": []})())
        need(not probs, f"battlefields.yaml {fam}: a built field has problems: {probs}")

    # ---- (f346) the sounds names are built from (name_sounds.yaml): every people has them, every piece is letters, every kind builds
    from npc import names as _names
    sounds = (_load("data/world/name_sounds.yaml") or {}).get("peoples") or {}
    need(set(sounds) <= peoples_file, f"name_sounds.yaml: sounds for unknown peoples {sorted(set(sounds) - peoples_file)}")
    for people in sorted(peoples_file):
        r = sounds.get(people)
        need(r is not None, f"name_sounds.yaml: no sounds for the people '{people}'")
        if r is None:
            continue
        need(not r.get("family_from") or r["family_from"] in sounds, f"name_sounds.yaml {people}: family_from names an unknown people")
        table = r.get("syllables")
        if table is not None:
            need(isinstance(table, dict) and table and all(isinstance(n, int) and n >= 1 and isinstance(w, (int, float)) and w >= 0
                                                             for n, w in table.items()) and sum(table.values()) > 0,
                 f"name_sounds.yaml {people}: syllables must be counts from 1 up, each with a weight")
        for kind in ("male", "female") + (() if r.get("family_from") else ("family",)):
            forms = r.get(kind) or []
            need(bool(forms), f"name_sounds.yaml {people}: needs {kind} forms")
            for i, form in enumerate(forms):
                where = f"name_sounds.yaml {people} {kind} form {i + 1}"
                uses_middle = any(int(n) > 0 for n in (form.get("middles") or {0: 1}))
                for slot in ("first", "last") + (("middle",) if uses_middle else ()):
                    pieces = form.get(slot) or []
                    need(bool(pieces) and all(isinstance(x, str) and (x == "" or x.isalpha()) for x in pieces),
                         f"{where}: {slot} must be pieces of letters, or \"\" (quote On, No, Yes and Off, or YAML reads them as true/false)")
                    need(len({x.lower() for x in pieces if isinstance(x, str)}) == len(pieces), f"{where}: {slot} lists a piece twice")
            try:
                rng = _random.Random(f"check:{people}:{kind}")
                for _ in range(30):
                    _names.build(people, kind, rng)
            except Exception as e:
                need(False, f"name_sounds.yaml {people} {kind}: {e}")
            if isinstance(table, dict) and table:                     # every length the table asks for can be made
                made = {min(_names.syllables(n), max(table)) for n in _names.possible(people, kind)}
                need(all(n in made for n, w in table.items() if w), f"name_sounds.yaml {people} {kind}: syllables asks for names of "
                     f"{sorted(n for n, w in table.items() if w and n not in made)} syllables, and its sounds cannot make any")

    # ---- (f444) the cards a recording may be timed on; (f785) the tools' own, none in a build without data/tools
    cards = _tools("cards.yaml")
    for card, spec in ((cards or {}).get("cards") or {}).items():
        need(all(isinstance((spec or {}).get(k), (int, float)) and spec[k] > 0 for k in ("bandwidth_gbs", "tflops", "memory_gb")),
             f"cards.yaml {card}: needs bandwidth_gbs, tflops and memory_gb above 0")

    # ---- (f446) the card profile Stage 3's turn budget reads: whole, and an estimate said to be one ((f459) under data/measured)
    prof = ROOT / "data" / "measured" / "card_profile.yaml"
    if prof.exists():
        P_ = _load("data/measured/card_profile.yaml") or {}
        if cards is not None:
            cards_known = set(cards.get("cards") or {})
            need(P_.get("card") in cards_known, f"card_profile.yaml: card '{P_.get('card')}' is not in cards.yaml")
            need(not P_.get("scaled_from") or P_["scaled_from"] in cards_known, f"card_profile.yaml: scaled_from '{P_.get('scaled_from')}' is not in cards.yaml")
        for k in ("prompt_tokens_per_second", "answer_tokens_per_second", "embed_seconds_per_text", "median_turn_seconds", "longest_turn_seconds"):
            need(isinstance(P_.get(k), (int, float)) and P_[k] > 0, f"card_profile.yaml {k}: needs a number above 0")   # (f527) the embed price among them
    bad += cards_problems()                                              # (f527) the minimum cards and the device patterns
    bad += priced_on_problems()                                          # (f811) the profile is the priced card's

    # ---- (f475) Bundle D's baseline (data/measured, outside the hash): every task it measures is one the budget knows
    bad += baseline_problems()
    bad += ceilings_problems()                                      # (f490)

    # ---- (f478) how much of each kind of memory a person keeps
    from engine import memory as _memory
    bad += _memory.problems()

    # ---- (f480) what each person keeps of their view of each character
    from engine import regard as _regard
    bad += _regard.problems()

    # ---- (f481) offers and obligations: every family's reasons and memories name a final state of its lifecycle
    from engine import obligations as _obligations
    bad += _obligations.problems()

    # ---- (f477) how long ago, in words: bands ascending, no digits or dashes, every {n} covered
    from engine import clock as _clock
    bad += _clock.time_words_problems()

    # ---- (f437) what the player reads when a turn could not be taken: enough lines, all different, never machinery
    from engine import failures as _failures
    bad += _failures.problems()

    # ---- (f459) the turn budget's tunables, and the one table of the model's tasks every per-task list is checked against
    bad += budget_problems()
    bad += phone_problems()

    # ---- (f460) the words that answer a question the world asked, how often one is asked, and the lines that let one go
    from engine import questions as _questions
    bad += _questions.problems()

    # ---- (f435) what someone said of themselves that the canon check could not be asked about waits, unsettled
    U = ((_load("data/rules/truth.yaml").get("canon") or {}).get("unsettled") or {})
    for k in ("cap", "again_per_keep"):
        need(isinstance(U.get(k), int) and not isinstance(U.get(k), bool) and U.get(k) > 0,
             f"truth.yaml canon.unsettled.{k}: needs a whole number above 0")

    # ---- (f499) what a fight keeps of itself between rounds: the cap on its rows
    ek = _load("data/rules/combat.yaml").get("effects_keep")
    need(isinstance(ek, int) and not isinstance(ek, bool) and ek > 0, "combat.yaml effects_keep: needs a whole number above 0")
    fk = _load("data/rules/combat.yaml").get("facts_keep")               # (f809) the fight's facts: their cap
    need(isinstance(fk, int) and not isinstance(fk, bool) and fk > 0, "combat.yaml facts_keep: needs a whole number above 0")
    mz = _load("data/rules/combat.yaml")                               # (f828) the key for a move that names its zone, and its words
    need(isinstance(mz.get("move_names_zone"), bool), "combat.yaml move_names_zone: true or false")
    need(mz.get("position_passage") in ("off", "count", "retry"), "combat.yaml position_passage: off, count or retry")
    mw = mz.get("move_ways")
    need(isinstance(mw, dict) and set(mw) == {"step", "hard"} and all(isinstance(v, str) and v.strip() for v in mw.values()),
         "combat.yaml move_ways: the words for a step and for hard going (engine/ways.py Way.by)")
    need("zone_not_near" in (_load("data/rules/told.yaml") or {}), "told.yaml zone_not_near: the words for a place not within a move")
    need({"sale_not_buyer", "sale_not_here", "sale_no_such", "sale_unlike", "sale_who", "sale_short", "sale_declined"} <= set(_load("data/rules/told.yaml") or {}),
         "told.yaml: the words for a sale refused (sale_not_buyer, sale_not_here, sale_no_such, sale_unlike, sale_short), asked (sale_who) and declined (sale_declined)")
    bad += reader_number_problems()                                    # (f844) the reader's numbers: their bounds and their lines
    bad += forage_words_problems()                                     # (f882) the kinds a forage gathers, by their words
    bad += improv_problems()                                           # (f567) the fight's improvisations, held to the resolver
    bad += plain_problems()                                            # (f793) which tasks may answer as plain text
    from engine import purse as _purse
    bad += _purse.problems()                                           # (f797) the coin the prose may claim
    ck = _purse.P.get("carried_kept")                                  # (f875) the facts a character carries to the next passage
    need(isinstance(ck, int) and not isinstance(ck, bool) and ck > 0, "purse.yaml carried_kept: needs a whole number above 0")
    need(all(isinstance(_purse.P.get(k), str) and _purse.P[k].strip() for k in ("earlier_header", "earlier_heard")),
         "purse.yaml earlier_header, earlier_heard: the headers for facts told earlier, to the narrator and to a person answering")
    bad += ground_word_problems()                                      # (f571) what the narrator is told of each zone's ground
    bad += ground_label_problems()                                     # (f815) what the fight pane's Ground says of it
    from engine import ground_words
    bad += ground_words.problems()                                     # (f816) the pane's sentences, held to the code that fills them
    bad += data_words_problems()                                       # (f621) no dash in any word of data/ that is told as true
    bad += slot_problems()                                             # (f836) no bracket in an authored line but a slot the engine fills
    from engine import voice_rules as _vr
    bad += _vr.pool_problems()                                         # (f583) the exemplar pools: enough lines, none dashed, worn or stock
    bad += tables_problems()                                           # (f504) the fight's tables, both ways
    bad += trigger_problems()                                          # (f507) the triggers held to the code that evaluates them
    bad += allowlist_problems()                                        # (f509) every table the fight reads, held to the code, both ways
    bad += fights_problems()                                           # (f510) the fight measures' shape
    from llm import llama as _llama
    bad += sampling_problems()                                         # (f527) data/rules/sampling.yaml's shape
    bad += _llama.sampler_problems()                                   # (f521) every sampler key one llama-server reads, in its range
    bad += model_problems()                                            # (f527) the model ids name the server's files
    bad += world_caps_problems()                                       # (f589) what the world's state keeps of each list
    bad += authored_problems()                                         # (f857) her record's block, made at a campaign's opening
    bad += hunt_lines_problems()                                       # (f847) her lines for the first hunt's rules
    bad += meeting_problems()                                          # (f859) her approach's line and her journal's
    bad += day_problems()                                              # (f1054) what she says unasked, knows, hands over and saw, and the troll's fight
    bad += stands_problems()                                           # (f861, f1055) where she stands with a character, a line for each way
    bad += letter_problems()                                           # (f1058) the letter she leaves
    bad += creation_skip_problems()                                    # (f855) the choice to skip the first contract, on creation's last page
    bad += notes_problems()                                            # (f851) the first-time notes, held to their hangs and readings
    bad += audit_log_problems()                                        # (f779) the audit folder's window, and a session file's ceiling
    bad += endings_problems()                                          # (f598) how a matter's ending is told and paid
    from engine import holding, told
    bad += told.problems()                                             # (f661) what the engine decided, told to the player
    bad += holding.problems()                                          # (c269) a shown move must name the facts its route supplies
    bad += deal_problems()                                             # (f878) the deal card's words
    bad += verdicts_problems()                                         # (f1032) the judging-sentence banks and patterns
    bad += voiced_problems()                                           # (f1033) the townspeople's passages
    bad += noticing_problems()                                         # (f1056) what a watcher notices in a fight
    from engine import inventory as _inventory
    bad += _inventory.word_problems()                                  # (f845) the gift words and the parting words
    from storage import statehash
    bad += statehash.wording_problems()                                # (f718) the list of what is wording, held to the tree
    bad += gate_problems()                                             # (f719) the live gate's floors, and its last measure's shape
    bad += grammar_problems()                                          # (f527) every contract has its grammar
    from llm import runtime as _runtime
    bad += _runtime.runtime_problems()                                 # (f522) the server's settings hold what the game sends
    from llm import launch as _launch
    bad += _launch.problems()                                          # (f526) the load screen's lines, once the owner's are in
    bad += goods_problems()                                            # (f740) a good that carries its own state, one to a slot
    return bad


OWN_STATE = ("codex",)                                                 # (f740) the goods whose Item holds state of its own (a codex its spell)


def goods_problems(G: list | None = None) -> list[str]:
    """(f740) A good whose Item carries its own state is one to a slot: read_codex spends the Item whole, and a stack shares one state.
    (f890) A food says what it restores: consume has no default for one that does not."""
    from engine.inventory import Good
    rows, unset = (_load("data/world/goods.yaml") if G is None else G), Good.model_fields["stack"].default
    bad = [f"goods.yaml {g.get('id')}: a {g.get('kind')} carries its own state, so its stack must be 1 (it is {g.get('stack', unset)})"
           for g in rows or [] if g.get("kind") in OWN_STATE and g.get("stack", unset) != 1]
    return bad + [f"goods.yaml {g.get('id')}: a food must say what it restores, each share above 0"
                  for g in rows or [] if g.get("kind") == "food" and not (isinstance(g.get("restores"), dict) and g["restores"]
                  and all(isinstance(v, (int, float)) and v > 0 for v in g["restores"].values()))]


def trial_problems(T: dict | None = None) -> list[str]:
    """(f771) Who stands in a trial of rank beside its duellists (engine/combat.py stands): guild.yaml trial.summons, true or false, and
    while it is false the line a summon cast inside is refused with (summons_refused)."""
    T = (_load("data/rules/guild.yaml").get("trial") or {}) if T is None else T
    if not isinstance(T.get("summons"), bool):
        return [f"guild.yaml trial.summons: true or false, whether summons stand beside their summoner in a trial (it is {T.get('summons')!r})"]
    line = T.get("summons_refused")
    if not T["summons"] and not (isinstance(line, str) and line.strip()):
        return ["guild.yaml trial.summons_refused: summons are kept out of a trial, so the line a summon cast in one is refused with is needed"]
    return []


def voiced_problems(D: dict | None = None) -> list[str]:
    """(f1033) voiced.yaml: npc/voiced.py's own check, on the table as this check read it."""
    from npc import voiced
    return voiced.problems((_load("data/rules/voiced.yaml") or {}) if D is None else D)


def noticing_problems(D: dict | None = None) -> list[str]:
    """(f1056) noticing.yaml: engine/noticing.py's own check, on the table as this check read it."""
    from engine import noticing
    return noticing.problems((_load("data/rules/noticing.yaml") or {}) if D is None else D)


def verdicts_problems(V: dict | None = None) -> list[str]:
    """(f1032) verdicts.yaml: two banks of lines, the word lists, two thresholds in range and the patterns, each compiling."""
    V = (_load("data/rules/verdicts.yaml") or {}) if V is None else V
    out = []
    for k in ("bad", "fine", "nouns", "judging_nouns", "adjectives", "bare_adjectives", "run"):
        if not isinstance(V.get(k), list) or not V[k] or not all(isinstance(x, str) and x.strip() for x in V[k]):
            out.append(f"verdicts.yaml {k}: needs a list of words or lines")
    for k in ("near", "margin"):
        if not isinstance(V.get(k), (int, float)) or isinstance(V.get(k), bool) or not 0 <= V[k] <= 1:
            out.append(f"verdicts.yaml {k}: needs a number from 0 to 1")
    if not isinstance(V.get("min_words"), int) or V["min_words"] < 1:
        out.append("verdicts.yaml min_words: needs a whole number above 0")
    P = V.get("patterns")
    if not isinstance(P, dict) or set(P) != {"tail", "about", "pointed", "hard", "general", "particular", "clause"} or not all(isinstance(p, str) and p for p in P.values()):
        return out + ["verdicts.yaml patterns: needs tail, about, pointed, hard, general, particular and clause"]
    if not out:
        from engine import verdicts
        try:
            verdicts.patterns(V)
        except re.error as e:
            out.append(f"verdicts.yaml patterns: one is no pattern ({e})")
    return out


def endings_problems(D: dict | None = None) -> list[str]:
    """(f598) Each ending a situation's reading can name has its reputation share, its line told to the player, and its town memory."""
    M = ((_load("data/rules/doors.yaml") if D is None else D).get("memory") or {})
    bad = []
    for kind in ("achieved", "partly", "transformed", "lost"):
        v = (M.get("ending_share") or {}).get(kind)
        if not (isinstance(v, (int, float)) and not isinstance(v, bool) and 0 <= v <= 1):
            bad.append(f"doors.yaml memory.ending_share.{kind}: needs a share from 0 to 1")
        if "{title}" not in str((M.get("ended") or {}).get(kind, "")):
            bad.append(f"doors.yaml memory.ended.{kind}: needs a line naming {{title}}")
    for how in ("partly", "transformed", "lost"):
        if "{title}" not in str(M.get(how, "")) or "{name}" not in str(M.get(how, "")):
            bad.append(f"doors.yaml memory.{how}: needs the town's words, naming {{title}} and {{name}}")
    return bad


def world_caps_problems(E: dict | None = None, P: dict | None = None, C: dict | None = None) -> list[str]:
    """(f589) The caps on the world's lists: every store has one (GOALS.md "How it is built"), and a cap of 0, below it or not a whole
    number would empty a list or grow it without bound."""
    E = _load("data/rules/events.yaml") if E is None else E
    P = _load("data/rules/pulse.yaml") if P is None else P
    C = _load("data/rules/combat.yaml") if C is None else C
    bad = []
    for where, v in (("events.yaml judge.keep_deeds", (E.get("judge") or {}).get("keep_deeds")),
                     ("combat.yaml encounters.quarry_signs_kept", (C.get("encounters") or {}).get("quarry_signs_kept")),
                     ("pulse.yaml history_keep", P.get("history_keep")),
                     ("pulse.yaml news.keep", (P.get("news") or {}).get("keep")),
                     ("pulse.yaml news.keep_days", (P.get("news") or {}).get("keep_days"))):
        if not (isinstance(v, int) and not isinstance(v, bool) and v > 0):
            bad.append(f"{where}: needs a whole number above 0 (got {v!r})")
    return bad


def _held(where: str, check, *table) -> list[str]:
    """(f1054) What a module's own check says of its table, each after `where`: a shape it cannot read is one thing wrong too."""
    try:
        return [f"{where}{x}" for x in check(*table)]
    except (KeyError, TypeError, AttributeError) as e:
        return [f"{where.rstrip(' .')}: its shape is broken ({type(e).__name__}: {e})"]


def authored_problems(N: dict | None = None) -> list[str]:
    """(f857) The block a person written in data is made from (mentor.yaml npc, npc/authored.py): its id, a role and a people of the
    data, a gender and a tier of those allowed, an epithet and a description, no dash in any of its words, and each row of what they
    know with an id and its text. (f1054) Its traits are of traits.yaml and go together, its concern has words, and its own voice is
    sound (npc/unasked.py own_problems)."""
    from engine.entities import GENDER
    import typing
    from npc import traits, unasked
    from npc.models import NPC
    N = (_load("data/world/mentor.yaml") or {}).get("npc") if N is None else N
    N = N if isinstance(N, dict) else {}
    out, at = [], "mentor.yaml npc"
    roles = {r_["id"] for r_ in _load("data/world/roles.yaml")}
    peoples = {p_["id"] for p_ in _load("data/world/peoples.yaml")}
    tiers = typing.get_args(NPC.model_fields["tier"].annotation)
    if not (isinstance(N.get("id"), str) and N["id"].strip()):
        out.append(f"{at}: needs an id")
    if N.get("role") not in roles:
        out.append(f"{at}: role '{N.get('role')}' is not a role of roles.yaml")
    if N.get("people") not in peoples:
        out.append(f"{at}: people '{N.get('people')}' is not a people of peoples.yaml")
    if N.get("gender") not in GENDER:
        out.append(f"{at}: gender '{N.get('gender')}' is not one of {sorted(GENDER)}")
    if N.get("tier") not in tiers:
        out.append(f"{at}: tier '{N.get('tier')}' is not one of {list(tiers)}")
    for k in ("name", "epithet", "description"):
        if not (isinstance(N.get(k), str) and N[k].strip()):
            out.append(f"{at}: needs its {k}, not empty")
    rows = N.get("knows") or []
    if not isinstance(rows, list) or not all(isinstance(r_, dict) and isinstance(r_.get("id"), str) and r_["id"].strip()
                                             and isinstance(r_.get("text"), str) and r_["text"].strip() for r_ in rows):
        out.append(f"{at} knows: each row needs an id and its text")
    held = [r_ for r_ in rows if isinstance(r_, dict)] if isinstance(rows, list) else []
    lines = [r_["asked"] for r_ in held if "asked" in r_]
    if not all(isinstance(x, list) and x and all(isinstance(s, str) and s.strip() for s in x) for x in lines):
        out.append(f"{at} knows: a row's `asked` is a list of lines that ask for it, each in words")   # (f861)
    if len({str(r_.get("id")) for r_ in held}) < len(held):
        out.append(f"{at} knows: each row's id is its own")
    catalog, given = traits.load_traits(), N.get("traits") or []
    out += [f"{at} traits: there is no '{t}' in traits.yaml" for t in given if t not in catalog.traits]
    out += [f"{at} traits: '{t}' does not go with those before it" for i, t in enumerate(given) if not catalog.fits(t, given[:i])]
    if "concern" in N and not str(N["concern"] or "").strip():
        out.append(f"{at} concern: what weighs on them, words, not empty")
    if "own" in N:
        out += _held(f"{at} own.", unasked.own_problems, N["own"])
    words = [(k, N[k]) for k in ("name", "epithet", "description", "personality", "voice", "gone", "news", "concern") if isinstance(N.get(k), str)]
    words += [(f"samples {i}", x) for i, x in enumerate(N.get("samples") or []) if isinstance(x, str)]
    words += [(f"knows {r_.get('id', i)}", r_.get("text")) for i, r_ in enumerate(rows if isinstance(rows, list) else [])
              if isinstance(r_, dict) and isinstance(r_.get("text"), str)]
    out += [f"{at} {k}: a dash in its words (owner's rule)" for k, v in words if DASHED.search(v)]
    return out


SKIP_LINES = ("label", "under", "terminal")


def creation_skip_problems(LK: dict | None = None) -> list[str]:
    """(f855) The words of the choice to skip the first contract (look.yaml skip_first): the box's label and the line under it, and the
    terminal's line saying what to type; each a line, none empty, none dashed."""
    LK = _load("data/rules/look.yaml") if LK is None else LK
    got = (LK or {}).get("skip_first")
    got = got if isinstance(got, dict) else {}
    out = []
    for k in SKIP_LINES:
        v = got.get(k)
        if not (isinstance(v, str) and v.strip()):
            out.append(f"look.yaml skip_first.{k}: needs its words, a line, not empty")
        elif DASHED.search(v):
            out.append(f"look.yaml skip_first.{k}: a dash in words the player reads (owner's rule)")
    return out


HUNT_LINES = ("no_run", "no_talk", "yours", "no_fight")


def hunt_lines_problems(MT: dict | None = None) -> list[str]:
    """(f847) What she says of the first hunt's rules (mentor.yaml lessons): why there is no running and no talking to the wolves, that
    the hunt is the player's, and her answer when asked to fight it for them; each a list of lines, none empty, none dashed."""
    MT = _load("data/world/mentor.yaml") if MT is None else MT
    out = []
    for k in HUNT_LINES:
        v = (MT.get("lessons") or {}).get(k)
        if not (isinstance(v, list) and v and all(isinstance(x, str) and x.strip() for x in v)):
            out.append(f"mentor.yaml lessons.{k}: needs her lines, a list of them, none empty")
        elif any(DASHED.search(x) for x in v):
            out.append(f"mentor.yaml lessons.{k}: a dash in words the player reads (owner's rule)")
    return out


MEETING_LINES = (("meeting", "arrived"), ("journal", "lesson"), ("journal", "after"), ("journal", "known"), ("hunt", "kept"))


def meeting_problems(MT: dict | None = None) -> list[str]:
    """(f859) Her approach, her journal and (f1056) the refusal to hand the hunt back (mentor.yaml meeting, journal, hunt.kept): each a line, none
    empty, none dashed; the arrival's line names the {label} she is known by."""
    MT = _load("data/world/mentor.yaml") if MT is None else MT
    out = []
    for block, k in MEETING_LINES:
        v = (MT.get(block) or {}).get(k)
        if not (isinstance(v, str) and v.strip()):
            out.append(f"mentor.yaml {block}.{k}: needs its words, a line, not empty")
        elif DASHED.search(v):
            out.append(f"mentor.yaml {block}.{k}: a dash in words the player reads (owner's rule)")
    if "{label}" not in str((MT.get("meeting") or {}).get("arrived") or "{label}"):
        out.append("mentor.yaml meeting.arrived: needs {label}, how the character knows the one who comes over")
    return out


def day_problems(MT: dict | None = None) -> list[str]:
    """(f1054) What she says unasked (mentor.yaml day), with what is handed over and what she saw (f1056) and what she knows (f1055):
    engine/mentor.py's own check. Her approach gives her name, so the written lines of its rows do."""
    from engine import mentor
    from llm.contracts import says_name
    MT = _load("data/world/mentor.yaml") if MT is None else MT
    out = _held("mentor.yaml ", mentor.problems, MT)
    meets = [] if out else [r for r in MT["day"] if (r.get("when") or {}).get("event") == "approach"]
    return out + [f"mentor.yaml day {r['id']}: needs her name in a line, for when no call gives it" for r in meets
                  if not says_name(" ".join(t["line"] for t in r.get("tells") or ()), MT["name"])]


STANDS = {**dict.fromkeys(("new", "met", "board", "hunt", "harvest", "done", "without"), set()), "since": {"when"}, "looks": {"people_a"}, "armed": {"weapon_a"}}      # (f1055) each, and its slots


def stands_problems(MT: dict | None = None) -> list[str]:
    """(f861, f1055) Where she stands with a character (mentor.yaml stands, engine/mentor.py stands): a line for each of the ways it can be and
    for no other, none empty, with the slots it is filled with and no other, none dashed (the owner's rule holds for what the model is handed too)."""
    MT = _load("data/world/mentor.yaml") if MT is None else MT
    got = (MT or {}).get("stands")
    got = got if isinstance(got, dict) else {}
    out = [f"mentor.yaml stands: '{k}' is not one of the ways she stands with a character {list(STANDS)}" for k in got if k not in STANDS]
    for k, slots in STANDS.items():
        v = got.get(k)
        if not (isinstance(v, str) and v.strip()):
            out.append(f"mentor.yaml stands.{k}: needs its line, not empty")
        elif DASHED.search(v):
            out.append(f"mentor.yaml stands.{k}: a dash in its words (owner's rule)")
        elif set(re.findall(r"\{(\w*)\}", v)) != slots:
            out.append(f"mentor.yaml stands.{k}: a place for each of {', '.join(sorted(slots)) or 'nothing'}, and for nothing else")
    return out


def letter_problems(MT: dict | None = None) -> list[str]:
    """(f1058) The letter she leaves (mentor.yaml letter), held to the words and the slots engine/mentor.py gives it (npc/letters.py)."""
    from engine import mentor
    from npc import letters
    MT = _load("data/world/mentor.yaml") if MT is None else MT
    return _held("mentor.yaml letter ", letters.table_problems, MT.get("letter"), mentor.LETTER_SLOTS, mentor.LETTER_WHEN)


def notes_problems(T: dict | None = None) -> list[str]:
    """(f851) The first-time notes (notes.yaml, engine/notes.py): each row hangs on a Deed class that exists or a moment (f854: or a
    list of moments, none twice), names a reading that exists, and holds words, no dash, every {slot} one its reading fills, no two
    rows the same words; (f854) a terminal's text, where a row has one, under the same rules."""
    import string
    from engine import notes
    T = _load("data/rules/notes.yaml") if T is None else T
    rows = (T or {}).get("notes")
    if not isinstance(rows, dict):
        return ["notes.yaml notes: needs the notes, by id"]
    out, texts = [], {}
    for nid, r in rows.items():
        r = r if isinstance(r, dict) else {}
        hang, reads = r.get("hangs"), r.get("reads")
        if isinstance(hang, list):                   # (f854) a list names moments only: a deed is read at the deed, for its doer
            if not hang or len(set(map(str, hang))) != len(hang) or not all(isinstance(h, str) and h in notes.HANGS for h in hang):
                out.append(f"notes.yaml {nid}.hangs: {hang!r} is no list of moments, each once ({', '.join(notes.HANGS)})")
        elif not isinstance(hang, str) or not (hang in notes.HANGS or notes.deed_class(hang)):
            out.append(f"notes.yaml {nid}.hangs: {hang!r} is no Deed class of engine/domain_events.py and no moment "
                       f"({', '.join(notes.HANGS)})")
        if not isinstance(reads, str) or reads not in notes.READINGS:
            out.append(f"notes.yaml {nid}.reads: {reads!r} is no reading of engine/notes.py ({', '.join(notes.READINGS)})")
        fills = set(notes.READINGS[reads][1]) if isinstance(reads, str) and reads in notes.READINGS else set()
        share = r.get("health_share")                # (f1058)
        if reads in notes.NEEDS_SHARE and not (isinstance(share, (int, float)) and not isinstance(share, bool) and 0 < share <= 1):
            out.append(f"notes.yaml {nid}.health_share: its reading {reads!r} needs a share of health above 0 and at most 1, not {share!r}")
        for key in ("text", "text_terminal"):
            text = r.get(key)
            if key == "text_terminal" and text is None:
                continue
            if not (isinstance(text, str) and text.strip()):
                out.append(f"notes.yaml {nid}.{key}: needs the note's words, not empty")
                continue
            if DASHED.search(text):
                out.append(f"notes.yaml {nid}.{key}: a dash in a note's words (owner's rule)")
            try:
                slots = {name for _lit, name, _spec, _conv in string.Formatter().parse(text) if name is not None}
            except ValueError as e:
                out.append(f"notes.yaml {nid}.{key}: its braces do not read as slots ({e})")
                slots = set()
            for s in sorted(slots - fills):
                out.append(f"notes.yaml {nid}.{key}: the slot {{{s}}} is not one its reading {reads!r} fills ({', '.join(sorted(fills)) or 'none'})")
            if text.strip() in texts:
                out.append(f"notes.yaml {nid}.{key}: the same words as {texts[text.strip()]}; a note is said once, by one row")
            texts.setdefault(text.strip(), f"{nid}.{key}")
    return out


AUDIT_SESSIONS_FLOOR = 4      # (f779) the planned Send logs sends "this session and the last 3" (docs/design/11_send_logs_feature.md)


def audit_log_problems(A: dict | None = None) -> list[str]:
    """(f779) The audit log's numbers in audit_log.yaml: keep_sessions, the session files its folder keeps, a whole number of at least
    AUDIT_SESSIONS_FLOOR, and max_mb, one session file's ceiling, a number above 0."""
    A = _load("data/rules/audit_log.yaml") if A is None else A
    bad = []
    k, m = A.get("keep_sessions"), A.get("max_mb")
    if not (isinstance(k, int) and not isinstance(k, bool) and k >= AUDIT_SESSIONS_FLOOR):
        bad.append(f"audit_log.yaml keep_sessions: needs a whole number of at least {AUDIT_SESSIONS_FLOOR} (got {k!r})")
    if not (isinstance(m, (int, float)) and not isinstance(m, bool) and m > 0):
        bad.append(f"audit_log.yaml max_mb: needs a number above 0 (got {m!r})")
    return bad


def ground_word_problems(G: dict | None = None) -> list[str]:
    """(f571) battlefields.yaml tag_words and hazards: a phrase for every terrain tag and no other, each hazard a hazardous zone's,
    no dash in any of them."""
    from engine.battlefield import PANE_WORDS, TERRAIN_TAGS
    B = _load("data/rules/battlefields.yaml")
    G = B if G is None else G
    W, H = G.get("tag_words") or {}, G.get("hazards") or {}
    out = [f"battlefields.yaml tag_words: no words for {t}" for t in TERRAIN_TAGS if not isinstance(W.get(t), str) or not W[t].strip()]
    out += [f"battlefields.yaml tag_words: {t} is not a terrain tag" for t in W if t not in TERRAIN_TAGS]
    def walk(x):                                         # every zone anywhere in the file, the big fields' fixed layouts too
        if isinstance(x, dict):
            if "name" in x and isinstance(x.get("tags", []), list):
                yield x
            for v in x.values():
                yield from walk(v)
        elif isinstance(x, list):
            for v in x:
                yield from walk(v)
    zones = list(walk({k: v for k, v in B.items() if k not in ("tag_words", "hazards") + PANE_WORDS}))
    risky = {z.get("name") for z in zones if "hazardous" in (z.get("tags") or [])}
    out += [f"battlefields.yaml: zone '{z['name']}' has a tag with no words ({t})" for z in zones for t in z.get("tags") or [] if t not in TERRAIN_TAGS]
    out += [f"battlefields.yaml hazards: '{n}' is no hazardous zone in the data" for n in H if n not in risky]
    for where, table in (("tag_words", W), ("hazards", H)):
        for k, v in table.items():
            if not isinstance(v, str) or not v.strip():
                out.append(f"battlefields.yaml {where}.{k}: needs words")
            elif "—" in v or "–" in v or " - " in v:
                out.append(f"battlefields.yaml {where}.{k}: a dash in words the narrator reads (owner's rule): {v!r}")
    return out


def ground_label_problems(G: dict | None = None) -> list[str]:
    """(f815) battlefields.yaml's words for the fight pane's Ground: tag_labels (one per terrain tag and no other; empty only for a tag
    silent_tags names, a tag that changes nothing in the rules), way_labels (one per kind of way), ask_labels (one per way to ask to
    get there) and cost_labels (action has words; free may be empty); every one a string, none dashed."""
    from engine.battlefield import CROSSINGS, TERRAIN_TAGS
    from engine.ways import ASKS, COSTS
    G = _load("data/rules/battlefields.yaml") if G is None else G
    out, words = [], []
    silent = G.get("silent_tags")
    if not isinstance(silent, list) or not all(t in TERRAIN_TAGS for t in silent):
        out.append("battlefields.yaml silent_tags: a list of terrain tags that change nothing (their labels empty)")
        silent = []
    for name, keys, may_be_empty in (("tag_labels", TERRAIN_TAGS, set(silent)), ("way_labels", CROSSINGS, set()),
                                     ("ask_labels", ASKS, set()), ("cost_labels", COSTS, {"free"})):
        T = G.get(name)
        if not isinstance(T, dict) or set(T) != set(keys):
            out.append(f"battlefields.yaml {name}: needs words for each of {', '.join(keys)} and no other")
            continue
        for k, v in T.items():
            if not isinstance(v, str):
                out.append(f"battlefields.yaml {name}.{k}: needs words")
            elif not v.strip() and k not in may_be_empty:
                why = " (only a tag silent_tags names is left empty)" if name == "tag_labels" else ""
                out.append(f"battlefields.yaml {name}.{k}: needs words{why}")
            elif v.strip() and name == "tag_labels" and k in may_be_empty:
                out.append(f"battlefields.yaml tag_labels.{k}: a silent tag gives nothing, so its label is empty")
            else:
                words.append((f"{name}.{k}", v))
    for where, v in words:
        if DASHED.search(v):
            out.append(f"battlefields.yaml {where}: a dash in words the player reads (owner's rule): {v!r}")
    return out


DASHED = re.compile(r"—|–|--|\S[ \t]+-[ \t]+\S")            # (f621) a dash as the owner's rule means it: not the hyphen in a word, not a list's mark
NOT_TOLD = ("label", "rule", "structure", "note")                     # (f621) what a string in data/ can be other than told as true


def data_docs(root: Path, skip: tuple = ()):
    """(f836) Every data file under root as (file, what it parses to), the folders in skip left out: the one reader of data/ that
    data_strings and slot_problems share."""
    import json
    from core import yamlio
    for f in sorted(root.rglob("*")):
        rel = f.relative_to(root).as_posix()
        if not f.is_file() or rel.split("/")[0] in skip or f.suffix not in DATA_KINDS:
            continue
        if f.suffix == ".yaml" and root == ROOT / "data":
            doc = _load(f"data/{rel}")                                 # (f776) the check's own parse of the file, not a second one
        else:
            text = f.read_text(encoding="utf-8")
            doc = json.loads(text) if f.suffix == ".json" else yamlio.safe_load(text)
        yield rel, doc


def data_strings(root: Path, skip: tuple = ()):
    """(f621) Every string that stands in a data file under root, the keys too: (file, the keys down to it, the string). A list adds no
    key, so a line in a list stands under the list's own."""
    def walk(x, path):
        if isinstance(x, str):
            yield path, x
        elif isinstance(x, dict):
            for k, v in x.items():
                if isinstance(k, str):
                    yield path + (k,), k
                yield from walk(v, path + (str(k),))
        elif isinstance(x, (list, tuple)):
            for v in x:
                yield from walk(v, path)

    for rel, doc in data_docs(root, skip):
        for path, s in walk(doc, ()):
            yield rel, path, s


DATA_KINDS = (".yaml", ".yml", ".json")                               # (f621) the kinds of file data/ holds; data_words_621_test holds the folder to them


def not_told(table: dict, rel: str, path: tuple) -> str:
    """(f621) What a string is declared as when it is not told as true ("" when it is told). A declared key covers itself and all that
    stands under it, named alone or as a dotted run of the keys down to it (`frame.shows`)."""
    for key, kind in (table.get(rel) or {}).items():
        want = tuple(str(key).split("."))
        if any(path[i:i + len(want)] == want for i in range(len(path) - len(want) + 1)):
            return str(kind)
    return ""


def data_words_problems(root: Path | None = None, table: dict | None = None) -> list[str]:
    """(f621) The words that stand in data/ carry no dash (the owner's rule). Every string there is told as true unless hygiene.yaml
    data_words.not_told declares its file and key a label, a rule for a model, structure the engine reads, or a note: told is the
    default, so a new file or a new key is held without being added anywhere. The table is held too: each entry names a file and a key
    that are there, and one of the four kinds. The folders storage/statehash.py NOT_GAME names are not read."""
    T = (_load("data/rules/hygiene.yaml").get("data_words") or {}) if table is None else table
    D = T.get("not_told") or {}
    if not isinstance(D, dict) or not all(isinstance(v, dict) for v in D.values()):
        return ["hygiene.yaml data_words: needs not_told (file: {key: kind})"]
    from storage import statehash
    rows = list(data_strings(ROOT / "data" if root is None else root, tuple(statehash.NOT_GAME)))    # (f785) what is not the game, said once
    files = {rel for rel, _, _ in rows}
    out = []
    for rel, keys in D.items():
        if rel not in files:
            out.append(f"hygiene.yaml data_words.not_told: {rel} is no file in data/")
            continue
        for key, kind in keys.items():
            if kind not in NOT_TOLD:
                out.append(f"hygiene.yaml data_words.not_told {rel} {key}: '{kind}' is none of {', '.join(NOT_TOLD)}")
            if not any(r == rel and not_told({rel: {key: kind}}, r, p) for r, p, _ in rows):
                out.append(f"hygiene.yaml data_words.not_told {rel}: no key '{key}' in that file")
    for rel, path, s in rows:
        m = DASHED.search(s)
        if m and not not_told(D, rel, path):
            shown = s if len(s) <= 140 else "..." + s[max(0, m.start() - 60):m.end() + 60] + "..."
            out.append(f"data/{rel} {'.'.join(path)}: a dash in words the game tells (owner's rule). Reword it; a label, a rule for a model, "
                       f"structure or a note is declared in hygiene.yaml data_words.not_told: {' '.join(shown.split())!r}")
    return out


PATTERN = re.compile(r"\\[AbBdDsSwWZ]|\(\?[:=!<]|\[\^|\]\{\d+(?:,\d*)?\}")   # (f836) regex syntax no prose writes: a pattern the engine compiles
JSON_BRACKET = re.compile(r"\[\s*(?:\"[^\]\n]*)?\]")                    # (f836) [] or ["...", ...]: the answer's shape in a brief for a model
ANY_BRACKET = re.compile(r"\[(?!\s*h\d+\s*\])[^\]\n]*\]")               # (f836) any bracket but a blow's tag; hygiene.NOTE also needs the marks of a note


NAMED_COMMAND = re.compile(r"(?<![A-Za-z])'(?:cast|use)\s+(?!(?:a|an|the|your|my|it|this|that|one|some|any)\b)[A-Za-z][^']*'(?![A-Za-z])",
                           re.I)   # (f836) only 'cast X' and 'use X' in single quotes: see slot_problems


def slot_problems(root: Path | None = None, table: dict | None = None, aims: dict | None = None, where: dict | None = None) -> list[str]:
    """(f836) An authored line holds no bracket the output gate would refuse unless it is a slot declared in data/rules/slots.yaml (which
    engine/slots.py fills from a character's record), and a slot stands only under a key that slots.yaml filled_at says is read through
    the filler (a slot anywhere else would reach its reader as a bracket); a list that holds a slotted line holds one with no slot to say
    when nothing fills it, or its build falls back (slot_fallback beside it) to a list that does; and aims.foe and aims.self are the
    fight's own (engine/combat.py FOE_EFFECTS, SELF_EFFECTS).
    A command the player is told to type should not name an ability outright ('cast fireball ...': abilities are made per character,
    so a line says [spell] and the engine fills it). That check sees only 'cast X' and 'use X' in single quotes:
    a command in double quotes, other verbs ('shoot', 'throw') and unquoted commands are not seen, and an item is not told from an
    ability ('use rope').
    Every string in data/ is read but the folders storage/statehash.py NOT_GAME names (recordings, measurements, what only the tools
    read), by two rules and no list: a string with regex syntax no prose writes (an escape, a group's (?:, a negated class, a counted
    repeat after a class) is a pattern the engine compiles, and a bracket of JSON ([] or one opening with a quote) is the shape of a
    model's answer. The gate's own test (hygiene.NOTE) judges what is left with the slots taken out, and so does any other bracket:
    NOTE wants the marks of a note, and a bare [thing] would otherwise pass."""
    from engine import hygiene
    from storage import statehash
    F = _load("data/rules/slots.yaml") if table is None else {}
    T = (F.get("fills") or {}) if table is None else table
    A = (F.get("aims") or {}) if aims is None else aims
    W = (F.get("filled_at") or {}) if where is None else where
    out = []
    if not isinstance(T, dict) or not T:
        return ["slots.yaml fills: needs the slots (name: {resource, in_fight, aim, empty})"]
    from core.models import Effect, Resource, UseContext
    from engine.combat import FOE_EFFECTS, SELF_EFFECTS
    for k, code, name in (("foe", FOE_EFFECTS, "FOE_EFFECTS"), ("self", SELF_EFFECTS, "SELF_EFFECTS")):
        if set(A.get(k) or ()) != set(code):
            out.append(f"slots.yaml aims.{k}: is the fight's own, {', '.join(code)} (engine/combat.py {name})")
    for k, v in A.items():
        if not v or not set(v) <= {e.value for e in Effect}:
            out.append(f"slots.yaml aims.{k}: needs some of the effects, {', '.join(e.value for e in Effect)}")
    for name, s in T.items():
        s = s if isinstance(s, dict) else {}
        if not re.fullmatch(r"[A-Za-z]+", str(name)):
            out.append(f"slots.yaml fills.{name}: a slot is one word of letters")
        if not s.get("resource") or not set(s["resource"]) <= {r.value for r in Resource}:
            out.append(f"slots.yaml fills.{name}.resource: needs some of {', '.join(r.value for r in Resource)}")
        if not s.get("in_fight") or not set(s["in_fight"]) <= {c.value for c in UseContext}:
            out.append(f"slots.yaml fills.{name}.in_fight: needs some of {', '.join(c.value for c in UseContext)}")
        if s.get("aim") is not None and s["aim"] not in A:
            out.append(f"slots.yaml fills.{name}.aim: is one of {', '.join(A)} or left out")
        if s.get("empty") != "drop_line":
            out.append(f"slots.yaml fills.{name}.empty: needs drop_line (a line nothing fills is left out)")
    slot = re.compile(r"\[\s*(?:" + "|".join(re.escape(str(n)) for n in T) + r")\s*\]")
    base = ROOT / "data" if root is None else root
    skip = tuple(statehash.NOT_GAME)

    def words(s: str) -> bool:
        return not PATTERN.search(s)

    if not isinstance(W, dict):
        out.append("slots.yaml filled_at: needs the files and keys read through engine/slots.py (file: [key, ...])")
        W = {}
    docs = dict(data_docs(base, skip))
    for f, keys in W.items():
        for key in keys or ():
            node = docs.get(f)
            for k in str(key).split("."):
                node = node.get(k) if isinstance(node, dict) else None
            if node is None:
                out.append(f"slots.yaml filled_at.{f}: {key} is not in data/{f}: name a key that stands there")
    filled = {(f, tuple(str(key).split("."))) for f, keys in W.items() for key in (keys or ())}

    for rel, path, s in data_strings(base, skip):
        if not words(s):
            continue
        left = JSON_BRACKET.sub("", slot.sub("", s))
        m = hygiene.NOTE.search(left) or ANY_BRACKET.search(left)
        if m:
            out.append(f"data/{rel} {'.'.join(path)}: a bracket the output gate would refuse, and no slot in data/rules/slots.yaml is it "
                       f"({m.group(0).strip()!r}): write the words, or declare the slot")
        m = slot.search(s)
        if m and not any(f == rel and path[:len(k)] == k for f, k in filled):
            out.append(f"data/{rel} {'.'.join(path)}: a slot ({m.group(0)}) where no reader fills it (data/rules/slots.yaml filled_at): it would "
                       f"reach the page as a bracket; write the words, or read this key through engine/slots.py and add it there")
        m = NAMED_COMMAND.search(s)
        if m:
            out.append(f"data/{rel} {'.'.join(path)}: a command that may name an ability outright ({m.group(0)}): an ability is a character's "
                       f"own, so if it is one, say it through a slot; if it is an item or a thing of the world, put it another way, as this "
                       f"check cannot tell the two apart")

    def lists(x, path):
        if isinstance(x, dict):
            for k, v in x.items():
                if isinstance(v, str) and words(v) and slot.search(v):
                    yield path + (str(k),), None, x                   # a line on its own: there is no other to say
                yield from lists(v, path + (str(k),))
        elif isinstance(x, list):
            mine = [v for v in x if isinstance(v, str) and words(v)]
            yield path, [bool(slot.search(v)) for v in mine], None
            for v in x:
                yield from lists(v, path)

    def plain(folder, build, seen=()):
        """Does this build's list, or the one it falls back to, hold a line with no slot?"""
        held = [isinstance(v, str) and words(v) and not slot.search(v) for v in (folder.get(build) or [])]
        if any(held):
            return True
        nxt = (fall or {}).get(build)
        return nxt is not None and nxt not in seen and plain(folder, nxt, seen + (build,))

    for rel, doc in docs.items():
        fall = doc.get("slot_fallback") if isinstance(doc, dict) else None
        for path, held, alone in lists(doc, ()):
            if held is not None and not (any(held) and all(held)):
                continue
            folder = doc
            for k in path[:-1]:
                folder = folder[k] if isinstance(folder, dict) else {}
            if held is not None and isinstance(folder, dict) and (fall or {}).get(path[-1]) and plain(folder, path[-1]):
                continue                                              # every line holds a slot, and the fallback has one that does not
            out.append(f"data/{rel} {'.'.join(path)}: a slotted line with no line without a slot beside it in its list, and no slot_fallback "
                       f"to a list that has one: a character who brings nothing to fill the slot would have nothing to be told")
    return out


def improv_handled() -> set[str] | None:
    """(f567) The effects engine/combat_improv.py resolve() branches on (`effect == "..."`), read from its source; None in a built game."""
    import ast

    def scan():
        parsed = tree("engine/combat_improv.py")
        if parsed is None:
            return None
        fn = next(n for n in ast.walk(parsed) if isinstance(n, ast.FunctionDef) and n.name == "resolve")
        return {c.comparators[0].value for c in ast.walk(fn) if isinstance(c, ast.Compare) and isinstance(c.left, ast.Name)
                and c.left.id == "effect" and isinstance(c.comparators[0], ast.Constant)}
    return _scanned(("improv_handled",), scan)


def plain_problems(P: dict | None = None) -> list[str]:
    """(f793) prose.yaml: every task switched to plain text may be, each task that may be names a contract that names its one prose
    field (PLAIN, a field of it), every shape's pattern compiles, and the sentence swapped in is there to swap."""
    import re
    from llm import contracts
    P = _load("data/rules/prose.yaml") if P is None else P
    out = []
    can = P.get("can_be_plain") or {}
    for t in P.get("plain_text") or ():
        if t not in can:
            out.append(f"prose.yaml plain_text: '{t}' is not in can_be_plain (its answer is not one prose field)")
    for t, name in can.items():
        c = getattr(contracts, str(name), None)
        field = str(getattr(c, "PLAIN", "") or "") if c is not None else ""
        if c is None:
            out.append(f"prose.yaml can_be_plain: {t}'s contract '{name}' is not in llm/contracts.py")
        elif not field or field not in getattr(c, "model_fields", {}):
            out.append(f"prose.yaml can_be_plain: {t}'s contract '{name}' names no prose field of its own (PLAIN)")
    for s in P.get("shapes") or ():
        try:
            re.compile(s.get("pattern", ""))
        except (re.error, TypeError) as e:
            out.append(f"prose.yaml shapes: '{s.get('pattern')}' is no pattern ({e})")
        if set(s.get("except") or ()) - set(can):
            out.append(f"prose.yaml shapes: '{s.get('pattern')}' excepts a task that is not in can_be_plain")     # (f1033)
        if not s.get("reason"):
            out.append(f"prose.yaml shapes: '{s.get('pattern')}' has no reason to send back")
    if not str(P.get("grammar") or "").startswith("root ::= "):
        out.append("prose.yaml grammar: expected the grammar of a plain answer, from its root")                   # (f1033)
    if not P.get("plain_line") or not P.get("json_lines"):
        out.append("prose.yaml: needs json_lines and the plain_line that stands in their place")
    return out


def forage_words_problems(I: dict | None = None) -> list[str]:
    """(f882) inventory.yaml forage_words (scenes/inventory_actions.py forage_knows): a list of single plain words, none twice once
    made singular, no dash. A forage or a search for one of them gathers; any other subject but a growing good's name is ruled on."""
    I = (_load("data/rules/inventory.yaml") or {}) if I is None else I
    words = I.get("forage_words")
    if not isinstance(words, list) or not words or not all(isinstance(w, str) and re.fullmatch(r"[a-z]+", w) for w in words):
        return ["inventory.yaml forage_words: a list of single plain words, lower case, no dash"]
    from engine.inventory import _stem
    return ["inventory.yaml forage_words: a word is there twice once made singular"] if len({_stem(w) for w in words}) != len(words) else []


def reader_number_problems() -> list[str]:
    """(f844) Each bound on a number the reader returns, once, in data: a job's shortest, default and longest (work.yaml), the most of
    a thing bought at once (inventory.yaml), a request's most (guild.yaml), the six hours from which a wait asks (needs.yaml
    sleep_after_minutes, between the default wait and the longest); the wait's lines with the figures they say, the answers to "Sleep
    or wait?" and the let-go lines that fit an open question (questions.yaml). The wait's own numbers and the words a length is read in
    are time_words.yaml's (clock.reading_problems)."""
    bad = []
    whole = lambda v: isinstance(v, int) and not isinstance(v, bool) and v > 0
    W = _load("data/rules/work.yaml") or {}
    if not all(whole(W.get(k)) for k in ("min_minutes", "default_minutes", "max_minutes")) or \
            not W["min_minutes"] <= W["default_minutes"] <= W["max_minutes"]:
        bad.append("work.yaml: min_minutes, default_minutes and max_minutes, whole minutes, in that order")
    inventory = _load("data/rules/inventory.yaml") or {}
    if not isinstance(inventory.get("bind_typed_trades"), bool):
        bad.append("inventory.yaml bind_typed_trades: expected true or false")
    from string import Formatter
    prose_words = inventory.get("trade_prose_words")
    if not isinstance(prose_words, dict) or any(not isinstance(prose_words.get(key), str) or not prose_words[key].strip()
                                              for key in ("connecting", "body", "movement", "exchange", "intransitive",
                                                          "transitive", "manner")):
        bad.append("inventory.yaml trade_prose_words: expected movement, body, grammar and exchange vocabulary")
    def check_receipts(path, table, expected):
        for name, fields in expected.items():
            line = table.get(name) if isinstance(table, dict) else None
            try:
                valid = bool(line and isinstance(line, str)) and {key for _, key, _, _ in Formatter().parse(line) if key is not None} == fields
            except ValueError:
                valid = False
            if not valid:
                bad.append(f"{path}.{name}: needs {sorted(fields)}")
    check_receipts("inventory.yaml trade_receipts", inventory.get("trade_receipts"), {
        "purchase": {"seller", "amount", "item"}, "bid": {"seller", "amount", "item"},
        "purchase_choice": {"seller", "item", "price"},
        "room_until": {"until"}, "room_ended": {"until"}, "room_answer": {"until", "remaining"}, "already_booked": {"until"},
        "quote": {"seller", "amount", "item"}, "coverage": {"item"}, "excludes": {"item"}, "unsettled": {"parties"},
        "unaffordable": {"item", "price", "balance"}})
    work_terms = {"seller", "reward", "duration", "task"}
    check_receipts("work.yaml barter_receipts", W.get("barter_receipts"), {
        "offer": work_terms, "counter": work_terms, "completed": work_terms,
        "no_agreement": {"seller", "reward"}, "no_employer": set(), "declined": {"seller", "reward"}, "conditional": {"reward"},
        "room": {"until"}, "pack": set(), "ground": set(), "meal": set(), "drink": set(), "ambiguous": set()})
    for switch in ("bind_shop_clicks", "verify_purchase_authority"):
        if not isinstance(inventory.get(switch), bool):
            bad.append(f"inventory.yaml {switch}: expected true or false")
    if not whole(inventory.get("most_at_once")):
        bad.append("inventory.yaml most_at_once: the most of a thing bought at once, a whole number")
    if not whole((_load("data/rules/guild.yaml") or {}).get("request_count_most")):
        bad.append("guild.yaml request_count_most: the most of a thing a person's request asks for, a whole number")
    T = (_load("data/rules/time_words.yaml") or {}).get("wait") or {}
    asks = (_load("data/rules/needs.yaml") or {}).get("sleep_after_minutes")
    if not whole(asks) or not whole(T.get("default_minutes")) or not whole(T.get("longest_minutes")) or \
            not T["default_minutes"] < asks <= T["longest_minutes"]:
        bad.append("needs.yaml sleep_after_minutes: whole minutes, over the default wait and at most the longest (time_words.yaml wait)")
    Q = _load("data/rules/questions.yaml") or {}
    L = Q.get("wait_lines") or {}
    for key, says in (("asks", ("{hours}",)), ("how_long", ()), ("too_long", ("{max}",))):
        pool = L.get(key)
        if not isinstance(pool, list) or not pool or not all(isinstance(l, str) and l.strip() and all(f in l for f in says)
                                                          and not re.search(r"[–—]| - ", l) for l in pool):
            bad.append(f"questions.yaml wait_lines {key}: its lines, each saying {', '.join(says) or 'its question'}, no dash")
    for key, says in (("what_for", ("{amount}",)),):                  # (f845) the coin question's, checked as the wait's are
        pool = (Q.get("coin_lines") or {}).get(key)
        if not isinstance(pool, list) or not pool or not all(isinstance(l, str) and l.strip() and all(f in l for f in says)
                                                          and not re.search(r"[–—]| - ", l) for l in pool):
            bad.append(f"questions.yaml coin_lines {key}: its lines, each saying {', '.join(says)}, no dash")
    for key in ("wait_sleep", "wait_awake", "wait_lead", "wait_tail", "dropped_open"):
        if not isinstance(Q.get(key), list) or not Q[key] or not all(isinstance(w, str) and w.strip() for w in Q[key]):
            bad.append(f"questions.yaml {key}: a list of words or lines")
    if set(Q.get("wait_sleep") or []) & set(Q.get("wait_awake") or []):
        bad.append("questions.yaml: an answer both sleeps and waits awake")
    bad += [f"questions.yaml dropped_open: '{l}' is none of the dropped lines" for l in Q.get("dropped_open") or [] if l not in (Q.get("dropped") or [])]
    return bad


def improv_problems(I: dict | None = None) -> list[str]:
    """(f567) combat.yaml improv: every effect has what it is about, its odds and the words that name it, and the effects are exactly the
    ones the resolver handles (not asked in a built game)."""
    I = (_load("data/rules/combat.yaml").get("improv") or {}) if I is None else I
    out = []
    for k in ("base_odds", "min", "max", "damage_mult", "scant_odds"):                  # (f568) the shared formula's base and bounds, in a fight
        if not isinstance(I.get(k), (int, float)) or isinstance(I.get(k), bool):
            out.append(f"combat.yaml improv.{k}: needs a number")
    if not out and not 0 <= I["min"] < I["max"] <= 100:
        out.append("combat.yaml improv: min and max need 0 <= min < max <= 100")
    if not out and I["scant_odds"] > 0:
        out.append("combat.yaml improv.scant_odds: poor ground cannot help (needs 0 or less)")
    E = I.get("effects")
    if not isinstance(E, dict) or not E:
        return ["combat.yaml improv.effects: needs a table of effects"]
    for k, e in E.items():
        e = e if isinstance(e, dict) else {}
        if not isinstance(e.get("about"), str) or not e["about"].strip():
            out.append(f"combat.yaml improv.effects.{k}: needs about, the meaning its reading is matched against")
        if not isinstance(e.get("odds"), (int, float)) or isinstance(e.get("odds"), bool):
            out.append(f"combat.yaml improv.effects.{k}: odds needs a number")
        w = e.get("words")
        if not isinstance(w, list) or not w or not all(isinstance(x, str) and x.strip() for x in w):
            out.append(f"combat.yaml improv.effects.{k}: words needs a list of the words that name it")
    import string
    from engine.battlefield import TERRAIN_TAGS
    P = I.get("scant") or {}
    for k, e in E.items():                                             # (f570) the ground an effect wants, and what the world says on poor ground
        e = e if isinstance(e, dict) else {}
        if "needs" not in e:
            continue
        if not isinstance(e["needs"], list) or not e["needs"] or any(t not in TERRAIN_TAGS for t in e["needs"]):
            out.append(f"combat.yaml improv.effects.{k}: needs lists zone tags, from {', '.join(TERRAIN_TAGS)} (got {e['needs']})")
        if e.get("needs_in") not in ("self", "target"):
            out.append(f"combat.yaml improv.effects.{k}: needs_in is self or target")
        for case in ("none", "near"):
            lines = P.get(k).get(case) if isinstance(P.get(k), dict) else None
            if not isinstance(lines, list) or not lines:
                out.append(f"combat.yaml improv.scant.{k}.{case}: needs at least one line")
                continue
            for line in lines:
                names = {n for _, n, _, _ in string.Formatter().parse(line) if n is not None}
                if names - {"Here", "here", "near", "target"}:
                    out.append(f"combat.yaml improv.scant.{k}.{case}: unknown placeholder {sorted(names - {'Here', 'here', 'near', 'target'})} in {line!r}")
                if case == "near" and "near" not in names:
                    out.append(f"combat.yaml improv.scant.{k}.near: a line that does not name {{near}}: {line!r}")
                if "—" in line or "–" in line or " - " in line:
                    out.append(f"combat.yaml improv.scant.{k}.{case}: a dash in story text (owner's rule): {line!r}")
    for k in sorted(set(P) - {k for k, e in E.items() if isinstance(e, dict) and "needs" in e}):
        out.append(f"combat.yaml improv.scant.{k}: lines for an effect with no needs, never said")
    handled = improv_handled()
    if handled is None:                                                # (f775) a built game carries no resolver's source
        return out
    for k in sorted(set(E) - handled):
        out.append(f"combat.yaml improv.effects.{k}: the resolver (engine/combat_improv.py) has no branch for it")
    for k in sorted(handled - set(E)):
        out.append(f"combat.yaml improv.effects: no row for {k}, which the resolver handles")
    return out


def tables_problems(AE: dict | None = None, ST: dict | None = None, CB: dict | None = None) -> list[str]:
    """(f504) The fight's tables held to the code both ways: every kind in active_effects.yaml has a family, an expiry and a stacking rule
    the table itself lists, a status kind's deltas name a combat.yaml statuses row and every statuses row has a kind; every stage a
    damage path in stages.yaml names has a function in engine/damage.py and every function there is named by a path; (f772) every path
    names exactly the floors the floors table gives it, in the table's order, and the table names only stages and paths; the hit steps
    are a list of names; (f507) every status eligibility stage named has a function in engine/effects.py and every function there is
    named; every stacking recipe has a function in engine/stacking.py and every function a recipe, with parts the recipe knows. Data
    cannot promise what code cannot run."""
    from engine import damage, effects, stacking
    AE = _load("data/rules/active_effects.yaml") if AE is None else AE
    ST = _load("data/rules/stages.yaml") if ST is None else ST
    CB = _load("data/rules/combat.yaml") if CB is None else CB
    out: list[str] = []

    def need(ok, msg):
        if not ok:
            out.append(msg)

    fam, exp, stk = list(AE.get("families") or []), list(AE.get("expiry") or []), list(AE.get("stacking") or [])
    need(len(fam) == 6, f"active_effects.yaml families: six families, not {len(fam)}")
    statuses = CB.get("statuses") or {}
    kinds = AE.get("kinds") or {}
    status_kinds = set()
    effect_keys = effects.EffectDef.model_fields.keys() - {"id"}
    for k, spec in kinds.items():
        spec = spec or {}
        need(spec.get("family") in fam, f"active_effects.yaml kinds.{k}: family '{spec.get('family')}' is not one of {', '.join(fam)}")
        need(spec.get("expiry") in exp, f"active_effects.yaml kinds.{k}: expiry '{spec.get('expiry')}' is not one of {', '.join(exp)}")
        need(spec.get("stacking") in stk, f"active_effects.yaml kinds.{k}: stacking '{spec.get('stacking')}' is not one of {', '.join(stk)}")
        need(set(spec) <= effect_keys, f"active_effects.yaml kinds.{k}: unknown keys {sorted(set(spec) - effect_keys)}")
        if "tracks_sources" in spec:
            need(spec.get("family") == "status" and type(spec["tracks_sources"]) is bool,
                 f"active_effects.yaml kinds.{k}: tracks_sources needs a status and a boolean")
        deltas = spec.get("deltas")
        if deltas:
            need(deltas == f"statuses.{k}" and k in statuses, f"active_effects.yaml kinds.{k}: deltas '{deltas}' is not a combat.yaml statuses row of that name")
            status_kinds.add(k)
        elif spec.get("family") == "status":
            need(False, f"active_effects.yaml kinds.{k}: a status kind needs its deltas row in combat.yaml statuses")
    for st in statuses:
        need(st in kinds and (kinds[st] or {}).get("family") == "status", f"combat.yaml statuses.{st}: no status kind of that name in active_effects.yaml")
    import string
    ticks = CB.get("ticks")                               # (f768) a status ticks only with the words a death by it is told in
    need(isinstance(ticks, dict) and bool(ticks), "combat.yaml ticks: the statuses that tick, each with the words a death by it is told in")
    for st, row in (ticks if isinstance(ticks, dict) else {}).items():
        need(isinstance((statuses.get(st) or {}).get("damage_percent"), (int, float)), f"combat.yaml ticks.{st}: no combat.yaml status of that name with a damage_percent")
        for form, allowed in (("laid", {"whose", "who", "fallen"}), ("nobody", {"fallen"})):
            line = (row or {}).get(form) if isinstance(row, dict) else None
            if not isinstance(line, str) or not line.strip():
                need(False, f"combat.yaml ticks.{st}.{form}: a death by it needs its words")
                continue
            names = {n for _, n, _, _ in string.Formatter().parse(line) if n is not None}
            need(names <= allowed, f"combat.yaml ticks.{st}.{form}: unknown placeholder {sorted(names - allowed)} in {line!r}")
            need(not ("—" in line or "–" in line or " - " in line), f"combat.yaml ticks.{st}.{form}: a dash in story text (owner's rule): {line!r}")
    harms = CB.get("harms")                              # (f772) every word a floor's line calls a harm by, in one table
    need(isinstance(harms, dict) and bool(harms), "combat.yaml harms: the words a floor's line calls each harm by")
    harms = harms if isinstance(harms, dict) else {}
    for k, word in harms.items():
        ok = isinstance(word, str) and bool(word.strip()) and "{" not in word
        need(ok, f"combat.yaml harms.{k}: a plain word or two, with no placeholder")
        need(not ok or not ("—" in word or "–" in word or " - " in word), f"combat.yaml harms.{k}: a dash in story text (owner's rule): {word!r}")
    for k in ["unnamed"] + list(ticks if isinstance(ticks, dict) else {}):
        need(k in harms, f"combat.yaml harms.{k}: a floor that holds it needs its word")
    paths = ST.get("damage") or {}
    mercy = CB.get("hunters_mercy") or {}
    need(isinstance(mercy.get("minutes"), int) and mercy["minutes"] > 0, "combat.yaml hunters_mercy.minutes: a positive duration")
    categories = mercy.get("nonliving")
    need(isinstance(categories, list) and bool(categories) and all(isinstance(k, str) and k for k in categories),
         "combat.yaml hunters_mercy.nonliving: creature categories that cannot be taken alive")
    declared = set()
    for path, ids in paths.items():
        need(isinstance(ids, list) and ids and all(isinstance(i, str) for i in ids), f"stages.yaml damage.{path}: a list of stage names")
        for k, i in enumerate(ids or []):
            need(i in damage.STAGES, f"stages.yaml damage.{path}: '{i}' is no stage engine/damage.py can run")
            declared.add(i)
            if i in damage.HEALTH:                       # (f768) no path writes health without the fall step after it
                need(ids[k + 1:k + 2] == ["fall"], f"stages.yaml damage.{path}: '{i}' writes health, so 'fall' must come straight after it")
    for i in damage.STAGES:
        need(i in declared, f"stages.yaml damage: engine/damage.py has a stage '{i}' that no path names")
    floors = ST.get("floors")                            # (f772) the floors, declared once: every path held to the table both ways
    need(isinstance(floors, dict) and bool(floors), "stages.yaml floors: the floors under the health bar, each with the paths it holds")
    floors = floors if isinstance(floors, dict) else {}
    for fl, held in floors.items():
        need(fl in damage.STAGES, f"stages.yaml floors.{fl}: no stage engine/damage.py can run")
        need(isinstance(held, list) and all(isinstance(p, str) for p in held), f"stages.yaml floors.{fl}: a list of the paths it holds")
        for p in held if isinstance(held, list) else []:
            need(p in paths, f"stages.yaml floors.{fl}: '{p}' is no damage path")
            need(p == "dot_tick" or damage.PATH_HARM.get(p) in harms,         # a tick's word is its status's, checked above
                 f"stages.yaml floors.{fl}: no word in combat.yaml harms for the harm on path '{p}' (engine/damage.py PATH_HARM)")
    for path, ids in paths.items():
        got = [i for i in (ids or []) if i in floors]
        want = [fl for fl in floors if path in (floors[fl] if isinstance(floors[fl], list) else [])]
        if sorted(got) != sorted(want):
            need(False, f"stages.yaml damage.{path}: names the floors {got}, but the floors table gives it {want}")
        elif got != want:
            need(False, f"stages.yaml damage.{path}: its floors {got} are not in the floors table's order {want}")
    for key in ("hit_steps", "status_eligibility"):
        v = ST.get(key)
        need(isinstance(v, list) and v and all(isinstance(i, str) and i for i in v), f"stages.yaml {key}: a list of names")
    for i in (ST.get("status_eligibility") or []):                        # (f507) each stage named has a function, each function is named
        need(i in effects.STAGES, f"stages.yaml status_eligibility: '{i}' is no stage engine/effects.py can run")
    for i in effects.STAGES:
        need(i in (ST.get("status_eligibility") or []), f"stages.yaml status_eligibility: engine/effects.py has a stage '{i}' the table does not name")
    recipes = ST.get("stacking") or {}
    for r, parts in recipes.items():
        need(r in stacking.RECIPES, f"stages.yaml stacking.{r}: no recipe of that name in engine/stacking.py")
        if r in stacking.RECIPES:
            need(isinstance(parts, list) and parts and all(p in stacking.PARTS[r] for p in parts), f"stages.yaml stacking.{r}: parts {parts} are not the recipe's {list(stacking.PARTS[r])}")
    for r in stacking.RECIPES:
        need(r in recipes, f"stages.yaml stacking: engine/stacking.py has a recipe '{r}' the table does not name")
    return out


def evaluated_triggers() -> set[str] | None:
    """(f507) Every trigger id the code can make true, read from the code: the string literals of engine/combat.py active_triggers,
    scenes/world.py conditions and scenes/check_actions.py check_triggers, the creature-category triggers (engine/combat.py
    CATEGORY_TRIGGERS), and in_<biome> for every biome the world data names (conditions builds it from the place's biome). None in a
    built game."""
    import ast

    def scan():
        found: set[str] = set()
        for rel, fn in (("engine/combat.py", "active_triggers"), ("scenes/world.py", "conditions"), ("scenes/check_actions.py", "check_triggers")):
            parsed = tree(rel)
            if parsed is None:
                return None
            for node in ast.walk(parsed):
                if isinstance(node, ast.FunctionDef) and node.name == fn:
                    found |= {n.value for n in ast.walk(node) if isinstance(n, ast.Constant) and isinstance(n.value, str)}
        return found
    found = _scanned(("evaluated_triggers",), scan)                    # (f776) the code's half is kept; the data's is read each check
    if found is None:
        return None
    from engine import combat
    found |= set(combat.CATEGORY_TRIGGERS.values())
    biomes: set[str] = set()

    def walk(o):
        if isinstance(o, dict):
            for k, v in o.items():
                if k == "biome" and isinstance(v, str):
                    biomes.add(v)
                if k == "biomes" and isinstance(v, list):
                    biomes.update(b for b in v if isinstance(b, str))
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)
    for f in sorted((ROOT / "data" / "world").rglob("*.yaml")):
        walk(_load(f.relative_to(ROOT).as_posix()))
    found |= {f"in_{b}" for b in biomes}
    return found


def trigger_problems(T: list | None = None) -> list[str]:
    """(f507) triggers.yaml held to the code both ways: a trigger no code evaluates must say dormant: true (creation, gear and lessons
    never offer it; an old character's passive still loads), and one the code evaluates must not. Not asked in a built game."""
    T = _load("data/rules/triggers.yaml") if T is None else T
    live = evaluated_triggers()
    if live is None:                                                   # (f775) every row is held to the code, which a build does not carry
        return []
    out = []
    for t in T or []:
        tid, dormant = (t or {}).get("id"), bool((t or {}).get("dormant"))
        if tid in live and dormant:
            out.append(f"triggers.yaml {tid}: says dormant, but the code evaluates it")
        if tid not in live and not dormant:
            out.append(f"triggers.yaml {tid}: no code evaluates it; mark it dormant: true, or evaluate it")
    return out


# ---------- (f509) the allow-lists: every table the fight reads, held to the code that runs it, both ways ----------

def _literals(paths) -> set[str] | None:
    """Every string constant in these modules' syntax trees; None in a built game."""
    import ast

    def scan():
        out: set[str] = set()
        for rel in paths:
            parsed = tree(rel)
            if parsed is None:
                return None
            for n in ast.walk(parsed):
                if isinstance(n, ast.Constant) and isinstance(n.value, str):
                    out.add(n.value)
        return out
    return _scanned(("_literals", tuple(paths)), scan)


def _compared(rel: str, names: tuple[str, ...]) -> set[str] | None:
    """Every string a module compares one of these names against (`kind == "smite"`, `eid in ("a", "b")`): what its dispatch handles.
    None in a built game."""
    import ast

    def scan():
        parsed = tree(rel)
        if parsed is None:
            return None
        out: set[str] = set()
        for c in ast.walk(parsed):
            if isinstance(c, ast.Compare) and isinstance(c.left, ast.Name) and c.left.id in names:
                for comp in c.comparators:
                    if isinstance(comp, ast.Constant) and isinstance(comp.value, str):
                        out.add(comp.value)
                    elif isinstance(comp, (ast.Tuple, ast.List, ast.Set)):
                        out |= {x.value for x in comp.elts if isinstance(x, ast.Constant) and isinstance(x.value, str)}
        return out
    return _scanned(("_compared", rel, tuple(names)), scan)


GAME_CODE = ("engine", "scenes", "services", "npc", "character", "llm")     # (f509) where a row's key or an id may be read by name


def scan_code(precise: bool = False) -> tuple[set[str], set[str]] | None:
    """(f509) What the game's code names: (every string it holds, every row key it reads by name: x["key"], x.get("key")), over
    GAME_CODE. By default read by pattern with the comments stripped (a tenth of a second, for the check at every startup); precise,
    read from the syntax tree (two seconds, for the suite's test, which holds the two readings to one verdict). Kept for the process
    (the code does not change while one runs). None in a built game."""
    import ast
    import re

    def scan():
        folders = [modules(d) for d in GAME_CODE]
        if any(f is None for f in folders):
            return None
        lits, keys = set(), set()
        for rel in (r for f in folders for r in f):
            if precise:
                for n in ast.walk(tree(rel)):
                    if isinstance(n, ast.Constant) and isinstance(n.value, str):
                        lits.add(n.value)
                    elif isinstance(n, ast.Subscript) and isinstance(n.slice, ast.Constant) and isinstance(n.slice.value, str):
                        keys.add(n.slice.value)
                    elif isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "get" and n.args \
                            and isinstance(n.args[0], ast.Constant) and isinstance(n.args[0].value, str):
                        keys.add(n.args[0].value)
            else:
                code = "\n".join(line.split("#")[0] for line in source(rel).split("\n"))
                lits |= set(re.findall(r'["\']([A-Za-z_][\w ]*)["\']', code))
                for a, b in re.findall(r'\[["\']([a-z_]+)["\']\]|\.get\(["\']([a-z_]+)["\']', code):
                    keys.add(a or b)
        return lits, keys
    return _scanned(("scan_code", precise), scan)


def _read_keys(precise: bool = False) -> set[str] | None:
    """Every key the game's code reads from a row by name; None in a built game."""
    scan = scan_code(precise)
    return None if scan is None else scan[1]


def code_named(precise: bool = False) -> set[str] | None:
    """Every string the game's code names (what it can run by name); None in a built game."""
    scan = scan_code(precise)
    return None if scan is None else scan[0]


def creature_categories() -> set[str]:
    """Every creature category the engine knows: the keys of combat.yaml creatures.natural_armor (the bestiary's rows are held to them
    elsewhere in this check)."""
    from engine import combat
    return set((combat.RULES.get("creatures") or {}).get("natural_armor") or {})


EXPR_NAMES = ("element", "kind")                                     # (f773) ids the engine reads, not words anyone is told


def expression_words_problems(EXPR: dict) -> list[str]:
    """(f773) The placeholders in every spellcraft expression's words: its card (`text`) is filled with its own numbers (a flat number
    or a table by tier, and `cap`), so a placeholder in it is one of those; every other line it has (its `label`, told as "(label)",
    `depict`, Dominate's `alone`, any later one) is told as it stands, so it holds none. A dash in them is data_words_problems' (f621)."""
    import string
    out = []
    for eid, row in EXPR.items():
        row = row if isinstance(row, dict) else {}
        fill = {"cap"} | {k for k, v in row.items() if isinstance(v, dict) or (isinstance(v, (int, float)) and not isinstance(v, bool))}
        for key, line in row.items():
            if not isinstance(line, str) or key in EXPR_NAMES:
                continue
            try:
                names = {n for _, n, _, _ in string.Formatter().parse(line) if n is not None}
            except ValueError as x:
                names = {f"(unreadable: {x})"}
            allowed = fill if key == "text" else set()
            if names - allowed:
                out.append(f"spellcraft.yaml expressions.{eid}.{key}: unknown placeholder {sorted(names - allowed)} in {line!r}"
                           + ("" if key == "text" else " (it is told as it stands)"))
    return out


ALLOW_TABLES = ("legendary", "expressions", "relics", "summons", "bosses", "martial", "movement", "healing", "mechanics")


def allowlist_problems(tables: dict | None = None, handled: dict | None = None, precise: bool = False) -> list[str]:
    """(f509) Every table the fight reads, held to the code that runs it, both ways: legendary effects (engine/legendary.py: by name,
    category or world mechanic, else enabled: false), spellcraft expressions (each named by engine/spellcraft.py or engine/combat.py;
    each the dispatch compares is in the table), relic powers (the kinds engine/relics.py use dispatches), summon forms (each row's
    keys ones engine/summons.py reads; the forms the summon family of active_effects.yaml names), boss kits' options (the kinds
    engine/bosses.py _do runs), martial maneuvers (each row's keys ones engine/martial.py reads, its status a combat.yaml status, each
    maneuver the code names in the table), movement kinds (engine/movement.py), healing forms (engine/healing.py, mend the plain one),
    passive mechanics (core/rules.py's engine sets: the refusal that lived at import, and a set entry that is neither a mechanic nor a
    legendary effect). `tables` and `handled` override a table or the code's side, for the test's planted ids; `precise` reads the
    code by its syntax tree (scan_code). In a built game a row held to the code's source is skipped; the rows of the data alone, and
    those held to the tables the code publishes (core/rules.py's sets), still run."""
    from core import rules
    from engine import items, legendary, summons, martial, spellcraft, combat as _cb
    T = tables or {}
    H = handled or {}
    out: list[str] = []

    def need(ok, msg):
        if not ok:
            out.append(msg)
    # legendary effects
    effects = T.get("legendary") or items.LEGENDARY
    out += legendary.problems(effects, H.get("legendary") or code_named(precise), creature_categories(), set(rules.ENGINE_WORLD_MECHANICS))
    # spellcraft expressions
    EXPR = T.get("expressions") or spellcraft.EXPR
    named = H.get("expressions") or _literals(["engine/spellcraft.py", "engine/combat.py"])
    compared = H.get("expressions_compared") or _compared("engine/spellcraft.py", ("eid",))
    if named is not None and compared is not None:                     # (f775) None: a built game, which carries no source
        for eid in EXPR:
            need(eid in named or eid in compared, f"spellcraft.yaml expressions.{eid}: nothing in engine/spellcraft.py or engine/combat.py runs it")
        for eid in sorted(compared):
            need(eid in EXPR, f"engine/spellcraft.py handles an expression '{eid}' that spellcraft.yaml does not name")
    out += expression_words_problems(EXPR)
    if "dominate" in EXPR:                               # (f774) told when it lands on the last foe of its side and nothing turns
        need(bool(EXPR["dominate"].get("alone")), "spellcraft.yaml expressions.dominate: no 'alone' line (engine/spellcraft.py tells it)")
    # relic powers
    AC = T.get("relics") or _load("data/rules/accessories.yaml")
    kinds_used: set[str] = set()

    def walk(o):
        if isinstance(o, dict):
            if isinstance(o.get("kind"), str) and "text" in o:
                kinds_used.add(o["kind"])
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)
    walk(AC)
    relic_kinds = H.get("relics") or _compared("engine/relics.py", ("kind",))
    if relic_kinds is not None:
        for k in sorted(kinds_used):
            need(k in relic_kinds, f"accessories.yaml: a power of kind '{k}' has no handler in engine/relics.py")
        for k in sorted(relic_kinds):
            need(k in kinds_used, f"engine/relics.py handles a power kind '{k}' that no power in accessories.yaml uses")
    # summon forms
    forms = T.get("summons") or summons.FORMS
    form_keys = H.get("summons") or _read_keys(precise)              # read by name anywhere in the game's code
    AE = _load("data/rules/active_effects.yaml")
    summon_kinds = {k for k, v in (AE.get("kinds") or {}).items() if (v or {}).get("family") == "summon"}
    for form, row in forms.items():
        need(form in summon_kinds, f"summons.yaml forms.{form}: no summon kind of that name in active_effects.yaml")
        for key in (row or {}) if form_keys is not None else ():
            need(key in form_keys, f"summons.yaml forms.{form}: the key '{key}' is one no game code reads")
    for k in sorted(summon_kinds):
        need(k in forms, f"active_effects.yaml kinds.{k}: a summon kind with no form in summons.yaml")
    # boss options
    BS = T.get("bosses") or _load("data/rules/bosses.yaml")
    boss_kinds = H.get("bosses") or _compared("engine/bosses.py", ("kind",))
    if boss_kinds is not None:
        used = set()
        for kit, spec in (BS.get("kits") or {}).items():
            for opt in [spec.get("signature")] + list(spec.get("legendary") or []):
                if opt:
                    used.add(opt.get("kind"))
                    need(opt.get("kind") in boss_kinds, f"bosses.yaml kits.{kit}: an option of kind '{opt.get('kind')}' has no handler in engine/bosses.py _do")
        for k in sorted(boss_kinds):
            need(k in used, f"engine/bosses.py _do handles an option kind '{k}' that no kit in bosses.yaml uses")
    # martial maneuvers
    defer = martial.FORMS.get("defer") or {}
    for key in ("text", "earned", "whole_turn", "remaining"):
        need(isinstance(defer.get(key), str) and defer[key].strip(), f"martial.yaml forms.defer: missing {key}")
    form = martial.FORMS.get("volley") or {}
    need(form.get("aim") == "zone", "martial.yaml forms.volley: requires a zone aim")
    need(isinstance(form.get("share"), (int, float)) and 0 < form["share"] <= 1,
         "martial.yaml forms.volley: damage share must be greater than zero and at most one")
    need(any(base.is_weapon and base.reach == "ranged" and form.get("weapon") in base.tags for base in items.CATALOG.values()),
         "martial.yaml forms.volley: requires a ranged weapon tag")
    MT = T.get("martial") or martial.MANEUVERS
    man_keys = H.get("martial") or _read_keys(precise)
    statuses = set((_cb.RULES.get("statuses") or {}))
    for mid, row in MT.items():
        for key in (row or {}) if man_keys is not None else ():
            need(key in man_keys, f"martial.yaml maneuvers.{mid}: the key '{key}' is one no game code reads")
        if (row or {}).get("status"):
            need(row["status"] in statuses, f"martial.yaml maneuvers.{mid}: status '{row['status']}' is no combat.yaml status")
    for m in sorted(H.get("martial_named") or _compared("engine/martial.py", ("maneuver", "mid", "man")) or ()):
        need(m in MT, f"engine/martial.py names a maneuver '{m}' that martial.yaml does not have")
    # movement kinds
    MV = T.get("movement") or _load("data/rules/movement.yaml")
    move_kinds = H.get("movement") or _compared("engine/movement.py", ("kind",))
    if move_kinds is not None:
        for k in (MV.get("kinds") or {}):
            need(k in move_kinds, f"movement.yaml kinds.{k}: no handler in engine/movement.py")
        for k in sorted(move_kinds):
            need(k in (MV.get("kinds") or {}), f"engine/movement.py handles a movement kind '{k}' that movement.yaml does not name")
    # healing forms
    HL = T.get("healing") or _load("data/rules/healing.yaml")
    heal_forms = H.get("healing")
    if not heal_forms:
        heal_forms = _compared("engine/healing.py", ("form",))
        heal_forms = None if heal_forms is None else heal_forms | {"mend"}     # mend is the plain form, the else arm
    if heal_forms is not None:
        for f in (HL.get("forms") or {}):
            need(f in heal_forms, f"healing.yaml forms.{f}: no handler in engine/healing.py")
        for f in sorted(heal_forms):
            need(f in (HL.get("forms") or {}), f"engine/healing.py handles a healing form '{f}' that healing.yaml does not name")
    # passive mechanics (the refusal that lived at core/rules.py import)
    PM = T.get("mechanics") or rules.MECHANICS
    combat_set, world_set = H.get("mechanics_combat") or rules.ENGINE_COMBAT_MECHANICS, H.get("mechanics_world") or rules.ENGINE_WORLD_MECHANICS
    for m in PM.values():
        need(m.id in (combat_set if m.kind == "combat" else world_set), f"passive_mechanics.yaml {m.id}: the engine doesn't know how to run it")
    for mid in sorted((combat_set | world_set) - set(PM) - set(items.LEGENDARY)):
        need(False, f"core/rules.py names a mechanic '{mid}' that is neither a passive mechanic nor a legendary effect")
    return out


def assert_ok() -> None:
    bad = check()
    if bad:
        raise ValueError("The character data has problems:\n" + "\n".join(f"  - {b}" for b in bad))
