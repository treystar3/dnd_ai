"""(f820) The counts of docs/design/42 row 3c, in one place both runners go through: today's send-backs by the check that made them and how
each ended, and the turns over the bar beside a turn's median and 90th percentile. Pillars 1 and 5 (GOALS.md): the checks that keep prose and
state in step are pillar 1's, the checks on the wording (stale phrasing, stiff speech, the machinery in the story) are pillar 5's.

    tools/nightrun.py (Run: mark() where the last turn's evidence ended, evidence() into the turn's row `sent_back` as it closes), so the night
    run's turns.jsonl and the hour's record (tools/hour_run.py, which types through Run) carry the same field;
    tools/latency.py (the night's summary) and tools/hour_run.py (the hour's report) print the table from the rows.

What is counted is what exists: the gateway's send-backs (llm/gateway.py CHECKED: a creature not there, coin the purse did not show moving,
stiff speech), the output gate's and the content guard's, and the narrator's rewrite (scenes/voice.py fresh: stale phrasing, worn words, words
put in a mouth). A refused try is named by the words data gave as its reason (data/rules/hygiene.yaml, guard.yaml, the purse's), never by
reading prose; a refusal whose reason the code words itself (speech naming what the speaker was not told, instructions copied into a reply,
an answer malformed or cut off) is counted only as a call with a refused try no check here names, and printed so. The lock and transfer
checks use the narrator's rewrite and record when the game's own result was shown."""
from __future__ import annotations

import json
import statistics
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

WORLD, WORDING = "the world's state", "the wording"
GATEWAY = ("phantom", "purse", "stiff", "bracketed")    # (f820) llm/gateway.py CHECKED's send-backs; `told` and `spoken` are what was checked
DENOMINATORS = ("told", "spoken")
REWRITE_WHY = {"reused stale phrasing": "stale phrasing", "leaned on words you have worn out": "worn words",
               "put words in someone's mouth": "invented speech", "contradicted the game result": "lock or item outcome"}
SEND_BACKS = {"phantom": WORLD, "purse": WORLD, "invented speech": WORLD, "lock or item outcome": WORLD, "stiff": WORDING, "bracketed": WORDING, "stale phrasing": WORDING, "worn words": WORDING,
              "hygiene": WORDING, "guard": WORDING}
ENDINGS = {"retry_passed": "Retry passed", "stand_in": "Stand-in told", "rolled_back": "Turn rolled back", "written_fallback": "Written fallback",
           "rewrite_shown": "Rewrite shown", "draft_kept": "Draft kept", "draft_kept_rewrite_failed": "Draft kept, rewrite failed", "not_joined": "Not joined"}
STAND_IN_OF = {"narrate": "passage", "combat_narrate": "round", "combat_aftermath": "aftermath", "combat_opening": "opening"}   # (f820) a lost telling's task, and the operation kind a stand-in is told for it
NOT_BUILT = ("The general results pass (docs/design/42 rows 4b and 4d) is not built. The lock or item outcome row counts its own narration rewrites. "
             "What that pass would find is counted by the story check, in a table of its own (told_as_done), and sent back by nothing. "
             "These are the send-backs made today, counted per call: the call log names no check for a try, so a refused try is named by the "
             "words data gave as its reason, and the endings are read from the gateway's own record of the calls that gave up.")
HARNESS_TASKS = ("player_line",)                        # (f820) the harness's own gateway tasks (tools/nightbot.py model_line writes the bot's next line): no turn's send-back, left out of the evidence
NOT_COUNTED = ("Sent back and not counted here by reason: speech naming what the speaker was not told, instructions copied into a reply, and an answer "
               "malformed, cut off or invalid (their reasons are worded in code, not in data). They show only in the count of calls with a refused try that no check here names.")
HARNESS_SCHEMAS = {"player_line": "PlayerLine"}         # (f820) the answer schema (llm/contracts.py) of each harness task: the gateway tells a spoken reply by it
HARNESS_FILES = ("nightbot.py", "nightrun.py", "hour_run.py", "live_gate.py", "eventrun.py")
HARNESS = "The harness's own calls ({names}) are left out: the night bot's next line is no send-back of the game's."
WINDOW = ("A turn's window begins where the one before it ended: what is logged between two turns, and a background thread's check that lands while "
          "it lasts, count in the turn that follows.")


def told_as_done(rows: list[dict]) -> list[str]:
    """(f1197) What the story check found in a run (its own file beside the turn log, engine/story_count.py), by kind and by what the
    engine held of it. Counted only."""
    if not rows:
        return ["No turn here was read by the story check."]
    n = Counter((f["kind"], f["verdict"]) for r in rows for f in r["finds"])
    return [f"{sum(r['read'] for r in rows)} of {sum(r['shown'] for r in rows)} passages and replies read in {len(rows)} turns; {sum(bool(r['finds']) for r in rows)} turns with a find. What the player has on them was looked for in {sum(r.get('pack_read', 0) for r in rows)}.", "",
            "| Told as done | The engine recorded otherwise | Nothing recorded |", "| --- | --- | --- |",
            *(f"| {kind} | {n[kind, 'contradicts']} | {n[kind, 'unbacked']} |" for kind in ("coin", "item", "count", "creature", "step", "holding"))]      # (f1227) holding: had on them, and not in the pack


# ------------------------------------------------------------------ the bar and the time beside it
def bar() -> float:
    """The turn's limit in seconds (data/rules/budget.yaml limit_seconds), read by the one tool reader of it (tools/card_profile.py)."""
    import card_profile
    return float(card_profile.budget_limit())


def over_bar(secs, limit: float | None = None) -> int:
    limit = bar() if limit is None else limit
    return sum(1 for s in secs if s is not None and float(s) > limit)


def shape_of(row: dict) -> str:
    """A turn's shape, the one definition (tools/live_gate.py timing and the hour's report read it): 'fight' for a line played inside one, else the
    row's own word for the line."""
    return "fight" if row.get("combat") else str(row.get("shape") or row.get("kind") or "other")


def time_row(secs, limit: float | None = None) -> dict:
    """A turn's seconds: how many, the median, the 90th percentile and the turns over the bar (None, not nought, with no turn to count)."""
    import latency
    limit = bar() if limit is None else limit
    xs = [float(s) for s in secs if s is not None]
    if not xs:
        return {"n": 0, "median": None, "p90": None, "over": None, "limit": limit}
    return {"n": len(xs), "median": round(statistics.median(xs), 2), "p90": round(latency.pct(xs, .9), 2), "over": over_bar(xs, limit), "limit": limit}


def time_line(name: str, row: dict) -> str:
    if not row["n"]:
        return f"{name}: no turns"
    return f"{name}: {row['n']} turns, median {row['median']:g} s, p90 {row['p90']:g} s, {row['over']} over {row['limit']:g} s"


def shape_rows(turns) -> dict:
    """The turns' seconds by shape, each a time row."""
    by: dict[str, list] = {}
    for t in turns:
        by.setdefault(shape_of(t), []).append(t.get("seconds"))
    return {k: time_row(v) for k, v in sorted(by.items())}


# ------------------------------------------------------------------ a refused try, named by the words data gave as its reason
def _starts(text: str, reasons) -> bool:
    return any(r and text.startswith(str(r)) for r in reasons)


def refused_by(error) -> str:
    """The check that sent a try back, by the reason data gave it (hygiene.yaml, guard.yaml, the purse's data, the phantom check's): a name of
    SEND_BACKS; 'unknown:<gate>' when it is a gate's fallback wording (the data lacks the kind); '' when no check here names it."""
    from engine import guard, hygiene, phantoms, purse
    text = str(error or "")
    if not text:
        return ""
    if hygiene.stiff_reason() and text.startswith(hygiene.stiff_reason()):
        return "stiff"
    from llm.contracts import BRACKETED
    if BRACKETED in text:                                       # (f848) prefixed with the speaker's name, or a contract's own field
        return "bracketed"
    if _starts(text, (purse.P.get("reasons") or {}).values()):
        return "purse"
    if any(text.startswith(phantoms.reason("\0", kind).split("\0")[0]) for kind in ("reason", "elsewhere")):
        return "phantom"
    if _starts(text, (hygiene.H.get("reasons") or {}).values()):
        return "hygiene"
    spec = guard.G.get("categories") or {}
    if _starts(text, [(s or {}).get("reason") for s in spec.values()] + [(guard.G.get("script") or {}).get("reason")]):
        return "guard"
    if text.startswith(hygiene.reason("\0")):
        return "unknown:the output gate"
    if text.startswith(guard.reason("\0")):
        return "unknown:the content guard"
    return ""


def problems() -> list[str]:
    """What is wrong between the code's lists and this table, in words, both ways: a check the gateway counts that the table lacks (or the
    other way), a reason the rewrite can give that is not named, a group missing, a lost telling's stand-in kind the code does not have."""
    import inspect
    from engine import guard, hygiene, operation
    from llm import gateway
    from scenes import voice
    out = []
    held = set(gateway.CHECKED)
    known = set(GATEWAY) | set(DENOMINATORS)
    out += [f"llm/gateway.py CHECKED counts {k!r}, which turn_counts.py does not know (a send-back, or a denominator)" for k in sorted(held - known)]
    out += [f"turn_counts.py names {k!r}, which llm/gateway.py CHECKED does not hold" for k in sorted(known - held)]
    wanted = set(GATEWAY) | set(REWRITE_WHY.values()) | {"hygiene", "guard"}
    out += [f"SEND_BACKS lacks {k!r}" for k in sorted(wanted - set(SEND_BACKS))] + [f"SEND_BACKS names {k!r}, which no code check makes" for k in sorted(set(SEND_BACKS) - wanted)]
    out += [f"{k!r} is in no group (the world's state, the wording)" for k, g in SEND_BACKS.items() if g not in (WORLD, WORDING)]
    found = inspect.getsource(voice.fresh).count("parts.append(")       # a tripwire: it cannot see a reason added another way; an unknown reason prints as not known to this tool at run time
    if found != len(REWRITE_WHY):
        out.append(f"scenes/voice.py fresh gives {found} reasons for a rewrite and turn_counts.py REWRITE_WHY names {len(REWRITE_WHY)}")
    out += [f"STAND_IN_OF names {v!r}, which engine/operation.py TELLING does not hold" for v in sorted(set(STAND_IN_OF.values()) - set(operation.TELLING))]
    out += [f"STAND_IN_OF names the task {t!r}, which is no narrator task of data/rules/hygiene.yaml" for t in sorted(set(STAND_IN_OF) - set(hygiene.NARRATOR))]
    import re
    for name in HARNESS_FILES:                                         # the files that produce a player's line for a run: a gateway task they name is the harness's, never the game's
        f = ROOT / "tools" / name
        for task in sorted(set(re.findall(r'generate\(\s*"([A-Za-z_]+)"', f.read_text(encoding="utf-8") if f.is_file() else ""))):
            if task not in HARNESS_TASKS:
                out.append(f"tools/{name} calls the gateway for the task {task!r}, which turn_counts.py HARNESS_TASKS does not hold: its calls would be counted as the game's send-backs")
    from llm import contracts
    for task in HARNESS_TASKS:                                         # the harness's calls move no gateway count only while these two things hold (llm/gateway.py: the narrator check, the spoken-reply check)
        if task in hygiene.NARRATOR:
            out.append(f"the harness task {task!r} is a narrator task (data/rules/hygiene.yaml): the gateway would count its passages (told, phantom, purse) in CHECKED")
        schema = getattr(contracts, HARNESS_SCHEMAS.get(task, ""), None)
        if schema is None:
            out.append(f"the harness task {task!r} has no answer schema named in HARNESS_SCHEMAS: whether the gateway counts it as a spoken reply is not known")
        elif getattr(schema, "REPLY", False) or getattr(schema, "SPEAKS", False):
            out.append(f"the harness task {task!r} answers with {schema.__name__}, a spoken reply by the gateway's own test: the gateway would count it (spoken, stiff) in CHECKED")
    if not any(hygiene.H.get("reasons", {}).values()):
        out.append("engine/hygiene.py gives no reason text to find the output gate's send-backs by")
    real = [r for r in (hygiene.H.get("reasons") or {}).values()] + [(s or {}).get("reason") for s in (guard.G.get("categories") or {}).values()]
    out += [f"a gate's fallback wording {w!r} is also a real reason: its unknown cases cannot be told apart" for w in (hygiene.reason("\0"), guard.reason("\0")) if w in real]
    return out


# ------------------------------------------------------------------ the evidence of one turn, gathered where it happens
def _path(which: str) -> Path:
    import config
    from core import paths
    return paths.written(config.LOG_PATH if which == "calls" else config.TURN_LOG_PATH)


def _size(p: Path) -> int:
    try:
        return p.stat().st_size
    except OSError:
        return 0


def _rows_from(p: Path, offset: int) -> list[dict]:
    try:
        with p.open("rb") as f:
            f.seek(offset)
            data = f.read().decode("utf-8", "replace")
    except OSError:
        return []
    out = []
    for line in data.splitlines():
        try:
            out.append(json.loads(line))
        except ValueError:
            pass
    return out


def mark() -> dict:
    """Where the run's call log and turn log end, what the gateway has counted and which tasks have given up, now: the next turn's evidence is
    what comes after. A run takes it where the last turn's evidence ended, so nothing logged between two turns is lost."""
    from llm import gateway
    return {"calls": _size(_path("calls")), "turns": _size(_path("turns")), "checked": dict(gateway.CHECKED), "gave_up": list(gateway.FALLBACKS)}


def _new(before: list, after: list) -> list:
    """What was added to a list kept to its last 200 entries since `before`."""
    for shift in range(len(before) + 1):
        if after[:len(before) - shift] == before[shift:]:
            return after[len(before) - shift:]
    return list(after)


def evidence(mk: dict | None) -> dict:
    """What the turn since `mk` holds of send-backs, as the code recorded it: the gateway's counts moved (CHECKED), the tasks that gave up
    (FALLBACKS), each call of the call log that had a refused try (task, tries, refused, whether the last try passed, whether it was a rewrite's,
    the checks that named its refused tries, how many no check here names), and the narrator's rewrites (the turn log's own rows)."""
    from llm import gateway
    if not mk:
        return {"checked": {}, "rewrites": [], "calls": [], "gave_up": []}
    now = dict(gateway.CHECKED)
    moved = {k: now[k] - mk["checked"].get(k, 0) for k in now if now[k] - mk["checked"].get(k, 0)}
    rewrites = [{"task": rw.get("task", ""), "why": list(rw.get("why") or []), "shown": rw.get("shown", ""), "cause": rw.get("cause", "")}
                for r in _rows_from(_path("turns"), mk["turns"]) for rw in r.get("rewrites") or []]
    calls: list[list[dict]] = []
    current: dict[str, list[dict]] = {}
    for r in _rows_from(_path("calls"), mk["calls"]):
        task = r.get("task", "")
        if task in HARNESS_TASKS:
            continue
        if int(r.get("attempt") or 0) == 0 and not r.get("relaxed") or task not in current:
            current[task] = []
            calls.append(current[task])
        current[task].append(r)                                        # a looser last try (relaxed) goes on the call it came after
    out = []
    for c in calls:
        refused = [r for r in c if r.get("error")]
        if refused:
            names = [refused_by(r["error"]) for r in refused]
            out.append({"task": c[0].get("task", ""), "tries": len(c), "refused": len(refused), "passed": not c[-1].get("error"),
                        "rewrite": any("rewrite_of_draft" in r for r in c), "names": sorted({n for n in names if n}), "unnamed": sum(1 for n in names if not n)})
    return {"checked": moved, "rewrites": rewrites, "calls": out, "gave_up": [t for t in _new(mk.get("gave_up") or [], list(gateway.FALLBACKS)) if t not in HARNESS_TASKS]}


# ------------------------------------------------------------------ the turn's evidence read as events
def _ending(call: dict, row: dict, sb: dict) -> str:
    """How a call that had a send-back ended, from fields only: it passed on a later try; it was a rewrite's and the draft stood; it gave up (the
    gateway's own FALLBACKS) and a stand-in was told for that very task, the turn was rolled back with it the only task to give up, or a written
    fallback stood; else not joined."""
    if call.get("passed"):
        return "retry_passed"
    if call.get("rewrite"):
        return "draft_kept_rewrite_failed"
    gave, task = sb.get("gave_up") or [], call.get("task")
    if task not in gave:
        return "not_joined"
    stands = row.get("stand_ins") or []
    if STAND_IN_OF.get(task) in stands:
        return "stand_in"
    if row.get("hesitated"):
        return "rolled_back" if set(gave) == {task} else "not_joined"
    return "not_joined" if stands else "written_fallback"


def events(row: dict | None) -> list[dict]:
    """The send-backs of one turn's row: {reason, group, ending, detail}, one for each call a check sent back (a call refused twice by one check is
    one). A check counted by the gateway more often than a call names it is the rest, not joined. A rewrite carries its own ending."""
    row = row or {}
    sb = row.get("sent_back")
    if not sb:
        return []
    out, by = [], {}
    for c in sb.get("calls") or []:
        for n in c.get("names") or []:
            by.setdefault(n, []).append(c)
    ev = lambda reason, ending, detail="": {"reason": reason, "group": SEND_BACKS.get(reason, ""), "ending": ending, "detail": detail}
    for k in GATEWAY:
        mine, counted = by.pop(k, []), int((sb.get("checked") or {}).get(k) or 0)
        out += [ev(k, _ending(c, row, sb)) for c in mine[:counted]]                 # never more events than the gateway counted
        out += [ev(k, "not_joined") for _ in range(max(0, counted - len(mine)))]
    for k in ("hygiene", "guard"):
        out += [ev(k, _ending(c, row, sb)) for c in by.pop(k, [])]
    for k, cs in by.items():                                            # a gate's fallback wording: the data lacks the kind
        out += [ev("unrecognised", "not_joined", f"{k[8:]} sent back for a reason data does not give") for _ in cs]
    out += [ev("unrecognised", "not_joined", k) for k in (sb.get("checked") or {}) if k not in GATEWAY and k not in DENOMINATORS for _ in range(int(sb["checked"][k]))]
    for rw in sb.get("rewrites") or []:
        if rw.get("shown") == "stand_in":
            end = "stand_in"
        else:
            end = "draft_kept_rewrite_failed" if rw.get("cause") == "failed" else "rewrite_shown" if rw.get("shown") == "rewrite" else "draft_kept"
        for why in rw.get("why") or []:
            name = REWRITE_WHY.get(why)
            out.append(ev(name, end) if name else ev("unrecognised", "not_joined", why))
    return out


def disagreements(row: dict | None) -> dict:
    """{check: (calls the call log names under it, what the gateway counted)} where the two differ in this row."""
    sb = (row or {}).get("sent_back") or {}
    named = {}
    for c in sb.get("calls") or []:
        for n in c.get("names") or []:
            named[n] = named.get(n, 0) + 1
    return {k: (named.get(k, 0), int((sb.get("checked") or {}).get(k) or 0)) for k in GATEWAY if named.get(k, 0) != int((sb.get("checked") or {}).get(k) or 0)}


def count(rows) -> dict:
    """Every check the code makes by how its send-backs ended, over the rows given; what was checked beside; the rows that carry no record;
    the calls with a refused try no check here names; what no table row names."""
    by = {k: {"group": g, "total": 0, **{e: 0 for e in ENDINGS}} for k, g in SEND_BACKS.items()}
    checked = {k: 0 for k in DENOMINATORS}
    unknown, details, n, none, other, differ = 0, [], 0, 0, 0, {}
    for row in rows:
        sb = (row or {}).get("sent_back")
        if not sb:
            none += 1
            continue
        n += 1
        for k in DENOMINATORS:
            checked[k] += int((sb.get("checked") or {}).get(k) or 0)
        other += sum(1 for c in sb.get("calls") or [] if c.get("unnamed"))
        for k, (a, b) in disagreements(row).items():
            was = differ.get(k, (0, 0))
            differ[k] = (was[0] + a, was[1] + b)
        for e in events(row):
            if e["reason"] == "unrecognised":
                unknown += 1
                details.append(e["detail"])
                continue
            by[e["reason"]]["total"] += 1
            by[e["reason"]][e["ending"]] += 1
    return {"turns": n, "no_record": none, "by_reason": by, "checked": checked, "unrecognised": unknown, "unrecognised_names": sorted(set(details)), "other_calls": other, "differ": differ}


def table_lines(c: dict) -> list[str]:
    if not c["turns"]:
        return [f"{c['no_record']} turns carry no record of send-backs: not counted." if c["no_record"] else "No turns."]
    ends = list(ENDINGS)
    lines = ["| Send-back by | About | Sent back | " + " | ".join(ENDINGS[e] for e in ends) + " |", "|" + "---|" * (3 + len(ends))]
    for k, v in c["by_reason"].items():
        lines.append(f"| {k} | {v['group']} | {v['total']} | " + " | ".join(str(v[e]) for e in ends) + " |")
    lines.append("")
    lines.append(f"{c['turns']} turns; checked by the gateway beside: {c['checked']['told']} passages told, {c['checked']['spoken']} spoken replies.")
    if c["no_record"]:
        lines.append(f"{c['no_record']} turns carry no record of send-backs: not counted.")
    lines.append(f"{c['other_calls']} calls had a refused try that no check here names.")
    if c["unrecognised"]:
        lines.append(f"{c['unrecognised']} send-backs by a check not known to this tool: {', '.join(c['unrecognised_names'])}.")
    for k, (a, b) in sorted(c.get("differ", {}).items()):
        lines.append(f"{k}: in the turns where they differ, the call log names it in {a} calls and the gateway counted {b}; the gateway's count stands" + (", the rest not joined." if a < b else "."))
    lines += [HARNESS.format(names=", ".join(HARNESS_TASKS)), NOT_COUNTED, WINDOW, NOT_BUILT]
    return lines


def send_back_table(rows) -> list[str]:
    return table_lines(count(list(rows)))
