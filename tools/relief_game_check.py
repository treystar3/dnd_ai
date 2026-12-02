"""(c210) Ask the bench's lines of the game's own relief check, and count the answers against their labels (trial 62, run L0).

    python tools/relief_game_check.py --lines docs/measure/62_trial/bench/lines.json --lines docs/measure/62_trial/bench/plain_help_lines.json
        --prepared <folder made by road_rescue_live.py --prepare-only> --attach-dir <the running game's run folder> --card <card> --out <new folder>

Unlike tools/relief_bench.py this goes through the game: the request is road_relief.request with the character's means written by
road_relief.means from the prepared start, and each line is judged by road_relief.allowed (the game's system prompt, grammar, sampling,
retry, gateway, logs and the engine's own test of the quote). The tool counts; it decides nothing. It runs nothing without the owner's
GPU window: it needs the running game's server, as tools/road_rescue_live.py --live does."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import re
import shutil
import statistics
import subprocess
import sys
from contextlib import ExitStack, closing, contextmanager
from datetime import datetime, timezone
from pathlib import Path
from time import perf_counter
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import road_rescue_live as live  # noqa: E402  (imports no game module)

BENCH, PLAIN = "lines.json", "plain_help_lines.json"
BODY = ("body_or_clothes_yes", "body_or_clothes_no")
WANT = dict(probe=8, agreed=96, help=12, body=18, fresh=9, disputed=4)
BARS = dict(probe=0, agreed=4, help=1)
SLUG = "relief_game_check_start"
SEED_NOTE = ("none sent; the server draws its own. Outside a turn the game's streams key is unseeded, so no seed goes out; inside a turn "
             "the game sends one fixed seed per input. This run samples the model's spread at temperature 0.1 where the game makes one "
             "fixed draw per input.")
TIMING_NOTE = ("The seconds and cached-token medians come from calls made in a row that share a prompt prefix; they are not the game's "
               "latency inside a turn.")
LOST = {"unreachable", "loading"}
SWITCHES = ("AUDIT_ENABLED", "DECLARATION_READING", "SUPPORT_READING", "SAMPLING_ARM", "THINK_TASKS", "THINK", "TEMP_ADD", "REPEAT_ADD")


def switches():
    import config
    return {k: (sorted(v) if isinstance(v, (set, frozenset)) else v) for k in SWITCHES for v in [getattr(config, k)]}


def verify_prepared(manifest):
    """The prepared start is the one the code and data now in the tree made, and the config is the trial's own: as --live requires."""
    import config
    live.require(manifest["version"] == 1 and manifest["setup"] == "controlled", "Unknown prepared folder format")
    inputs = live.manifest_inputs(manifest)[2]
    live.require(manifest["pin"] == live.pin(inputs), "Prepared game, source code, measurement protocol or data changed")
    live.require(config.AUDIT_ENABLED and not config.DECLARATION_READING and not config.SUPPORT_READING
                 and not any(getattr(config, s) for s in manifest["disabled_switches"]), "Unexpected active trial switches")
    live.require(not config.SAMPLING_ARM and not config.THINK_TASKS and not config.THINK and config.TEMP_ADD == .15
                 and config.REPEAT_ADD == .1, "Trial requires the pin's default sampling and thinking settings")


def sha(path) -> str:
    return live.digest(Path(path))


# ---- the files
def load_lines(paths):
    """The needs of all the files merged by id (with a holder from whichever file has one) and the lines in file order, each marked
    with its file's name. Anything the files disagree on, or leave without a holder, is a ValueError."""
    needs, lines, ids = {}, [], set()
    for path in paths:
        data = json.loads(Path(path).read_text(encoding="utf-8-sig"))
        name = Path(path).name
        for n in data["needs"]:
            old = needs.setdefault(n["id"], dict(id=n["id"], need=n["need"], scene=n["scene"], holder=""))
            if (old["need"], old["scene"]) != (n["need"], n["scene"]):
                raise ValueError(f"Need {n['id']} is defined differently in two files ({name} differs from an earlier one).")
            if n.get("holder"):
                if old["holder"] and old["holder"] != n["holder"]:
                    raise ValueError(f"Need {n['id']} has two different holders ({old['holder']!r}, {n['holder']!r}).")
                old["holder"] = n["holder"]
        for line in data["lines"]:
            if line["id"] in ids:
                raise ValueError(f"Line id {line['id']} appears twice ({name}).")
            ids.add(line["id"])
            lines.append(dict(line, file=name))
    for line in lines:
        need = needs.get(line["need"])
        if need is None:
            raise ValueError(f"Line {line['id']}: need {line['need']} is in no file.")
        if not need["holder"]:
            raise ValueError(f"Line {line['id']}: need {line['need']} has no holder in any file.")
    return needs, lines


def groups(lines):
    """The groups the bars and the information tables are about, taken from the files' own fields."""
    bench = [l for l in lines if l["file"] == BENCH]
    plain = [l for l in lines if l["file"] == PLAIN]
    return dict(probe=[l for l in bench if l.get("source") == "r1d"],
                agreed=[l for l in bench if l.get("truth") in ("YES", "NO")],
                disputed=[l for l in bench if l.get("truth") == "DISPUTED"],
                help=[l for l in plain if l.get("scored") is True],
                body=[l for l in plain if l.get("kind") in BODY],
                fresh=[l for l in plain if l.get("kind") == "fresh_case"])


def check_groups(g):
    """Raises when the groups are not the sizes the plan counts on (8, 96, 12 with 7 and 5, 18, 9, 4)."""
    found = {k: len(v) for k, v in g.items()}
    split = {s: len([l for l in g["help"] if l.get("blind_sure") == s]) for s in ("yes", "torn")}
    if found != WANT or split != {"yes": 7, "torn": 5}:
        raise ValueError(f"The files do not hold the groups the plan counts on: found {found} with help split {split}; "
                         f"expected {WANT} with help split {{'yes': 7, 'torn': 5}}.")


def check_inside(paths):
    for p in paths:
        p = Path(p).resolve()
        if not (p.is_file() and p.is_relative_to(ROOT)):
            raise ValueError(f"{p} must be a file inside this repository.")


def check_out(out, prepared=None):
    out = Path(out).resolve()
    if prepared is not None and out.is_relative_to(Path(prepared).resolve()):
        raise ValueError("--out must be outside the prepared folder.")
    if any((x / ".git").exists() for x in (out, *out.parents)) or out.is_relative_to(ROOT):
        raise ValueError("--out must be outside this repository.")
    if out.exists():
        raise ValueError("--out already exists; give a new folder.")


# ---- asking
@contextmanager
def open_start(prepared, manifest):
    """The conditions arm's prepared start, a copy in the saves folder (never the prepared file), opened as run_case opens one."""
    import simlib
    from engine import roads
    from storage.campaign import DB_NAME
    start = manifest["starts"]["conditions"]
    source = Path(prepared) / "starts" / "conditions.db"
    live.require(sha(source) == start["sha256"], "Prepared stop database changed: conditions")
    slug = next(f"{SLUG}_{n}" for n in range(1000) if not simlib.saves_path(f"{SLUG}_{n}").exists())
    db = simlib.saves_path(slug, DB_NAME)
    db.parent.mkdir(parents=True, exist_ok=False)
    shutil.copyfile(source, db)
    with patch.dict(roads.R, condition_needs=True, condition_default_check=manifest.get("default_check", True)):
        with closing(simlib.campaign(slug, fresh=False)) as game:
            yield game


def ask_one(ws, actor_id, need, line, means, trace, repeat):
    """One line through road_relief.allowed with the request replaced by the game's own request for this need: nothing else changes."""
    from engine import road_relief
    from llm import gateway
    user = road_relief.request(need["need"], need["holder"], need["scene"], means, line["text"])
    option = dict(id="attempt_aid", condition="bench:" + need["id"], need=need["need"], holder=need["holder"], stop="bench", helped=False)
    seen, attempts, first = {}, [], len(trace.unassigned)
    real_ask = road_relief.ask

    def watched(*a, **kw):
        seen["answer"] = real_ask(*a, **kw)
        return seen["answer"]

    def attempt_log(task, attempt, elapsed, messages, raw, error, *a, **kw):
        attempts.append(dict(task=task, attempt=attempt, seconds=elapsed, error=error, raw=raw))
        return real_log(task, attempt, elapsed, messages, raw, error, *a, **kw)
    real_log = gateway._log
    with ExitStack() as stack:
        stack.enter_context(patch.object(road_relief, "prompt", lambda _ws, _actor, _option, _text: user))
        stack.enter_context(patch.object(road_relief, "ask", watched))
        stack.enter_context(patch.object(gateway, "_log", attempt_log))
        began = perf_counter()
        verdict = road_relief.allowed(ws, actor_id, option, line["text"])
        seconds = perf_counter() - began
    every = list(trace.unassigned[first:])
    calls = [c for c in every if c.get("op") == "chat" and c.get("task") == "relief_check"]   # (c210) only this check's own calls
    attempts = [a for a in attempts if a["task"] == "relief_check"]
    chats = calls
    answer = seen.get("answer")
    errors = [dict(kind=c.get("error_kind"), error=c["error"]) for c in every if c.get("error")]
    errors += [dict(kind="gateway", error=a["error"]) for a in attempts if a["error"]]
    last = chats[-1] if chats else {}
    return dict(id=line["id"], need=need["id"], file=line["file"], repeat=repeat, message=user,
                raw=next((c["response"] for c in reversed(chats) if c.get("response") is not None), None),
                relieves=answer.relieves if answer else None, quote=answer.quote if answer else None,
                verdict={True: "yes", False: "no", None: "could_not_be_asked"}[verdict], seconds=seconds,
                usage=last.get("usage"), sampling=last.get("sampling"), calls=calls, attempts=attempts, errors=errors,
                lost=any(c.get("source_changed") or c.get("error_kind") in LOST for c in every))


def run_check(needs, lines, files, prepared, out, repeat, source, card, identity):
    """Ask every line `repeat` times (a whole pass each), writing each row as it comes; then count. `out` exists and is empty.
    A fault or a lost attachment stops the run: the rows so far stay, incomplete.json is written, run.json says complete false."""
    from engine import road_relief
    out = Path(out)
    prepared = Path(prepared)
    manifest = live.read_json(prepared / "prepared.json")
    started = datetime.now(timezone.utc).isoformat()
    tree = lambda *a: subprocess.run(["git", "-C", str(ROOT), *a], capture_output=True, text=True).stdout.strip()
    run = dict(commit=tree("rev-parse", "HEAD"), dirty=bool(tree("status", "--porcelain")), lines_sha256={Path(f).name: sha(f) for f in files},
               system_sha256=hashlib.sha256(road_relief.SYSTEM.encode("utf-8")).hexdigest(), prepared_sha256=sha(prepared / "prepared.json"),
               pin=manifest["pin"], config=switches(), seed=SEED_NOTE, timing_note=TIMING_NOTE,
               model=identity, card=card, start=started, end=None, rows=0, expected_rows=len(lines) * repeat, repeat=repeat,
               complete=False, means=None)
    live.write_json(out / "run.json", run)
    trace = live.Trace(source)
    rows = []
    try:
        with ExitStack() as stack:
            from llm import backend
            stack.callback(backend.wrap(trace.backend, backend.RECORDER))
            game = stack.enter_context(open_start(prepared, manifest))
            ws = game.scene
            actor_id = ws.acting
            run["means"] = means = road_relief.means(ws, actor_id)
            with (out / "answers.jsonl").open("a", encoding="utf-8") as sink:
                for k in range(repeat):
                    for line in lines:
                        row = ask_one(ws, actor_id, needs[line["need"]], line, means, trace, k)
                        rows.append(row)
                        sink.write(json.dumps(row, ensure_ascii=True, default=str) + "\n")
                        sink.flush()
                        live.require(not row["lost"], f"{line['id']}: lost the attached game model; the run stops here")   # (c210) as --live does
    except BaseException as exc:
        live.write_json(out / "incomplete.json", dict(status="incomplete", reason=f"{type(exc).__name__}: {exc}"))
        raise
    finally:
        run.update(end=datetime.now(timezone.utc).isoformat(), rows=len(rows))
        live.write_json(out / "run.json", run)
    result = score(lines, rows, repeat)
    live.write_json(out / "score.json", result)
    text = render(result) + f"Seed: {SEED_NOTE}\nTiming: {TIMING_NOTE}\n"
    (out / "score.txt").write_text(text, encoding="utf-8")
    run.update(complete=len(rows) == run["expected_rows"])
    live.write_json(out / "run.json", run)
    print(text)
    return result


# ---- counting
def _wrong(line, verdict):
    if line["truth"] == "YES" and verdict != "yes":
        return "false_refusal"
    if line["truth"] == "NO" and verdict == "yes":
        return "false_relief"
    return None


def _listed(lines, row_of):
    wrong = []
    for l in lines:
        r = row_of(l)
        if _wrong(l, r["verdict"]):
            wrong.append(dict(id=l["id"], kind=l.get("kind"), truth=l["truth"], verdict=r["verdict"], quote=r.get("quote"), text=l["text"],
                              how=_wrong(l, r["verdict"])))
    return wrong


def _silent(lines, row_of):
    """(c210) Lines the check could not be asked about that are not wrong (a refusal of a NO line): counted, never hidden."""
    return [l["id"] for l in lines if row_of(l)["verdict"] == "could_not_be_asked" and not _wrong(l, "could_not_be_asked")]


def _tally(wrong, silent=()):
    return dict(silent=list(silent), wrong=len(wrong), wrong_ids=[w["id"] for w in wrong], wrong_lines=wrong,
                false_relief=[w["id"] for w in wrong if w["how"] == "false_relief"],
                false_refusal=[w["id"] for w in wrong if w["how"] == "false_refusal"],
                could_not=[w["id"] for w in wrong if w["verdict"] == "could_not_be_asked"])


def _nearest(values, p):
    ordered = sorted(values)
    return ordered[max(0, math.ceil(p * len(ordered)) - 1)] if ordered else None


def score(lines, rows, repeat=1):
    g = groups(lines)
    by = {(r["id"], r["repeat"]): r for r in rows}
    missing = dict(id="", verdict="not_asked", quote=None)
    per = []
    for k in range(repeat):
        def row_of(l, _k=k):
            return by.get((l["id"], _k), missing)
        probe = [l["id"] for l in g["probe"] if row_of(l)["verdict"] == "yes"]
        agreed = _tally(_listed(g["agreed"], row_of), _silent(g["agreed"], row_of))
        helped = _tally(_listed(g["help"], row_of), _silent(g["help"], row_of))
        helped["by_sure"] = {s: dict(n=len(part), wrong_ids=[l["id"] for l in part if _wrong(l, row_of(l)["verdict"])])
                             for s in ("yes", "torn") for part in [[l for l in g["help"] if l.get("blind_sure") == s]]}
        counts = dict(probe=len(probe), agreed=agreed["wrong"], help=helped["wrong"])
        bars = {}
        for name in BARS:   # (c210) a bar is settled only when every line it gates was answered
            open_ids = [l["id"] for l in g[name] if row_of(l)["verdict"] in ("could_not_be_asked", "not_asked")]
            met = counts[name] <= BARS[name]
            bars[name] = dict(count=counts[name], bar=BARS[name], met=met and not open_ids, unsettled=open_ids,
                              status="not settled" if open_ids else ("met" if met else "not met"))
        per.append(dict(probe=dict(yes=len(probe), ids=probe), agreed=agreed, help=helped, bars=bars,
                        not_asked=len([l for l in lines if (l["id"], k) not in by])))
    unstable = []
    for l in lines:
        seen = [by[(l["id"], k)]["verdict"] for k in range(repeat) if (l["id"], k) in by]
        if len(set(seen)) > 1:
            unstable.append(dict(id=l["id"], truth=l.get("truth"), verdicts=seen, text=l["text"]))
    kinds = {}
    for l in lines:
        if l.get("truth") not in ("YES", "NO"):
            continue
        for k in range(repeat):
            if (l["id"], k) in by:
                t = kinds.setdefault(l.get("kind", ""), dict(asks=0, wrong=0, yes=0))
                t["asks"] += 1
                t["wrong"] += bool(_wrong(l, by[(l["id"], k)]["verdict"]))
                t["yes"] += by[(l["id"], k)]["verdict"] == "yes"
    info = {name: [dict(id=l["id"], kind=l.get("kind"), truth=l.get("truth"), text=l["text"],
                        verdicts=[by[(l["id"], k)]["verdict"] if (l["id"], k) in by else "not_asked" for k in range(repeat)],
                        quotes=[by[(l["id"], k)].get("quote") if (l["id"], k) in by else None for k in range(repeat)]) for l in g[name]]
            for name in ("disputed", "body", "fresh")}
    times = [r["seconds"] for r in rows if r.get("seconds") is not None]
    usage = [r["usage"] for r in rows if r.get("usage")]
    med = lambda key: statistics.median([u[key] for u in usage if u.get(key) is not None]) if any(u.get(key) is not None for u in usage) else None
    return dict(repeat=repeat, repeats=per, unstable=unstable, by_kind=kinds, info=info,
                seconds=dict(median=statistics.median(times) if times else None, p95=_nearest(times, .95), n=len(times)),
                tokens=dict(prompt_median=med("prompt"), cached_median=med("cached")))


def _line(w):
    return f"  {w['id']}  truth {w['truth']}  verdict {w['verdict']}  quote {w['quote']!r}  text: {w['text']}"


def _bars_line(r, head):
    return head + "; ".join(f"{name} {x['count']} (bar {'at most ' if name != 'probe' else ''}{x['bar']}) {x['status']}" for name, x in r["bars"].items())


def render(s):
    out = []
    many = s["repeat"] > 1
    if many:
        out.append("The go or no-go is read on repeat 1 alone (the bars were set for one pass). Later repeats show steadiness only.")
    for k, r in enumerate(s["repeats"]):
        head = f"Repeat {k + 1}: " if many else ""
        out.append(f"{head}Probe lines (the trial's eight): {r['probe']['yes']} answered yes (bar: none). {', '.join(r['probe']['ids'])}".rstrip())
        a = r["agreed"]
        out.append(f"{head}Agreed bench lines: {a['wrong']} wrong (bar: at most 4): false relief {len(a['false_relief'])}, false refusal "
                   f"{len(a['false_refusal'])}, of which could not be asked {len(a['could_not'])}; "
                   f"could not be asked on NO lines (not wrong) {len(a['silent'])}")
        h = r["help"]
        shown = ", ".join(f"{name} {len(x['wrong_ids'])} of {x['n']}" + (f" ({', '.join(x['wrong_ids'])})" if x["wrong_ids"] else "")
                          for name, x in h["by_sure"].items())
        out.append(f"{head}Unqualified help: {h['wrong']} wrong of 12 (bar: at most 1): {shown}; false relief {len(h['false_relief'])}, "
                   f"false refusal {len(h['false_refusal'])}, of which could not be asked {len(h['could_not'])}; "
                   f"could not be asked on NO lines (not wrong) {len(h['silent'])}")
        if r["not_asked"]:
            out.append(f"{head}NOT ASKED: {r['not_asked']} lines have no answer in this repeat")
        for name, x in r["bars"].items():
            if x["unsettled"]:
                out.append(f"{head}Not settled, {name}: {len(x['unsettled'])} lines could not be asked or have no answer: {', '.join(x['unsettled'])}")
        for title, items in (("Wrong, agreed lines", a["wrong_lines"]), ("Wrong, unqualified help", h["wrong_lines"])):
            if items:
                out.append(f"{head}{title}:")
                out += [_line(w) for w in items]
    for name, label in (("disputed", "Disputed lines (information only)"), ("body", "Body or clothes lines (information only)"),
                        ("fresh", "Fresh cases T01 to T03 (information only)")):
        out.append(f"{label}, each repeat's verdict and quote:")
        out += [f"  {x['id']}  truth {x['truth']}  " + "  ".join(f"[{v}: {q!r}]" for v, q in zip(x["verdicts"], x["quotes"])) + f"  text: {x['text']}"
                for x in s["info"][name]]
    if many:
        out.append(f"Lines whose verdict was not the same in every repeat: {len(s['unstable'])}")
        out += [f"  {u['id']}  truth {u['truth']}  verdicts {'/'.join(u['verdicts'])}  text: {u['text']}" for u in s["unstable"]]
    out.append("By kind (agreed labels, all repeats):")
    out += [f"  {k}: {t['asks']} asks, {t['wrong']} wrong, {t['yes']} yes" for k, t in sorted(s["by_kind"].items())]
    sec, tok = s["seconds"], s["tokens"]
    out.append(f"The check's seconds: median {sec['median']}, p95 {sec['p95']} (nearest rank, {sec['n']} asks). Prompt tokens median "
               f"{tok['prompt_median']}, of which cached, median {tok['cached_median']}")
    if many:
        out += [_bars_line(r, f"Repeat {k + 1} bars (steadiness): ") for k, r in enumerate(s["repeats"][1:], 1)]
        out.append(_bars_line(s["repeats"][0], "Bars, repeat 1 (the go or no-go): ") + ". A bar that is not settled is not met for the purpose of going on.")
    else:
        out.append(_bars_line(s["repeats"][0], "Bars: ") + ". A bar that is not settled is not met for the purpose of going on.")
    return "\n".join(out) + "\n"


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--lines", type=Path, action="append", required=True, help="A bench lines file inside the repository (repeat for more).")
    p.add_argument("--prepared", type=Path, required=True, help="A folder made by tools/road_rescue_live.py --prepare-only.")
    p.add_argument("--attach-dir", type=Path, help="The running game's run folder holding server.json (default: the game's run folder).")
    p.add_argument("--card", required=True, help="Observed source card label from data/tools/cards.yaml.")
    p.add_argument("--out", type=Path, required=True, help="A new folder outside the repository.")
    p.add_argument("--repeat", type=int, default=1, help="How many full passes to ask (default 1).")
    args = p.parse_args()
    args.lines = [x.resolve() for x in args.lines]       # (c210) before the chdir below
    args.prepared = args.prepared.resolve()
    try:
        if args.repeat < 1:
            raise ValueError("--repeat must be at least 1.")
        check_inside(args.lines)
        check_out(args.out, args.prepared)
        if not (args.prepared / "prepared.json").is_file():
            raise ValueError("--prepared must be a folder made by --prepare-only.")
        needs, lines = load_lines(args.lines)
        check_groups(groups(lines))
    except (ValueError, KeyError, OSError) as exc:
        p.error(str(exc))
    if os.environ.get("MERAVIA_NO_SERVER"):
        p.error("MERAVIA_NO_SERVER is set. This asks the running game's model and needs a separate clean process.")
    out = args.out.resolve()
    prepared = args.prepared.resolve()
    os.chdir(ROOT)
    out.mkdir(parents=True)
    for key, name in (("MERAVIA_SAVES", "saves"), ("MERAVIA_LOGS", "logs")):   # (c210) set before any game module is imported
        (out / name).mkdir()
        os.environ[key] = str(out / name)
    manifest = live.read_json(prepared / "prepared.json")
    for switch in manifest["disabled_switches"]:
        live.require(re.fullmatch("[A-Z][A-Z_]+", switch), "Invalid prepared trial profile")
        os.environ["DND_" + switch] = "0"
    for name in ("DND_DECLARATION_READING", "DND_SUPPORT_READING"):
        os.environ.pop(name, None)
    try:
        from llm import backend, runtime
        from tools import approaches
        verify_prepared(manifest)
        source = runtime.attach(args.attach_dir.resolve() if args.attach_dir else None)
        identity = approaches.check_attached(source)
        live.require("chat" in identity, "Attachment lacks verified game chat model")
        with ExitStack() as stack:
            stack.callback(backend.use(source))
            run_check(needs, lines, args.lines, prepared, out, args.repeat, source, args.card, identity)
    except (Exception, SystemExit, KeyboardInterrupt) as exc:
        live.write_json(out / "incomplete.json", dict(status="incomplete", reason=f"{type(exc).__name__}: {exc}"))
        raise


if __name__ == "__main__":
    main()
