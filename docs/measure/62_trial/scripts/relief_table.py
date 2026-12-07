"""(c210) One markdown table of a live run: per typed turn, the plan, the relief check, the route and what came of it.

    python docs/measure/62_trial/scripts/relief_table.py <the run's out folder>

Reads runs.json and report.json there and prints. It scores nothing: every label is the report module's own reading of the record.
A row for every attempt and retry, and for a look that has a check, a die, a removal or a wait (a wait taken up shows where); a turn with
more than one check has a line for each under its row, the step named."""
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT))
from tools.road_rescue_live_report import evaluate  # noqa: E402

HEAD = ("arm", "wording", "phase", "group", "plan", "check", "quote or why not", "ruling relief", "route", "die", "removed", "coins (net)",
        "passage")


LEGEND = ("`attempt_<degree>` on a selected step means the step was ruled and rolled; "
          "whether the ruling took the relief is in the ruling relief cell.")


def cell(text, cap=None):
    text = " ".join(str(text).split()).replace("|", "/")
    return text[:cap] if cap else text


def passage(turn):
    return " ".join(p.get("text", "") for p in turn.get("page", []) if p.get("kind") in ("narrate", "say", "npc_says", "dialogue"))


def verdict_of(entry):
    """The game's verdict; the model's own relieves only where it differs."""
    said = entry["verdict"] or "none"
    if entry["relieves"] and entry["verdict"] in ("yes", "no") and entry["relieves"] != entry["verdict"]:
        said += f" (model said {entry['relieves']})"
    return said


def quote_of(entry):
    """The check's quote; why it could not be asked, in all three ways, and a rejected answer shown as rejected."""
    why = entry["not_asked_why"]
    if why == "model_failed":
        return f"not asked: model failed ({entry['error_kind']})"
    if why == "budget_spent":
        return "not asked: the turn's budget was spent"
    if why == "answer_rejected":
        shown = "unreadable" if entry["relieves"] is None and entry["quote"] is None else f"relieves {entry['relieves']}, quote {entry['quote']!r}"
        return f"(rejected answer: {shown})"
    if why:
        return f"not asked: {why}"
    if not entry["calls"]:
        return "(no call: read from the operation)" if entry.get("kept_reads") else "(no call)"
    return "(no answer)" if entry["quote"] is None else entry["quote"] or "(empty)"


def ruling_of(e, recorded=True):
    """A record with no `shown` key says only that the ruling proposed the removal, not that it happened."""
    if e["ruling_relief"] is None:
        return ""
    if e["ruling_relief"] == "not_shown":
        return "not shown"
    if e["ruling_relief"] == "offered":
        if recorded:
            return "offered, taken" if e["ruling_taken"] else "offered, not taken"
        return "offered, removal proposed" if e["ruling_taken"] else "offered, no removal proposed"
    return e["ruling_relief"]


def step_ruling_of(c):
    return ruling_of(dict(ruling_relief=c["ruling_relief"], ruling_taken=c["ruling_taken"]))


def interesting(turn, e):
    after = ((turn["after"].get("aid") or {}).get("condition") or {}).get("removed")
    return bool(e["checks"] or turn.get("rolls") or after or any(d.get("site") == "wait" for d in turn.get("decisions", [])))


def turn_rows(run, turn):
    e = evaluate(turn)
    plan, relief = e["plan"], e["relief"]
    steps = "not recorded" if plan is None else f"{plan['steps']}: " + ", ".join(i["kind"] or "?" for i in plan["items"])
    if relief is None:
        said, quote = ("not asked", "") if e["recorded"] else ("not recorded", "not recorded")
    else:
        mine = next((c for c in e["checks"] if c["operation_id"] == relief["operation_id"]), None)
        said, quote = (verdict_of(mine), quote_of(mine)) if mine else ("none", (relief.get("missing") or "no standing check").replace("_", " "))
    degrees = [r["degree"] for r in turn.get("rolls", [])]
    cond_after = ((turn["after"].get("aid") or {}).get("condition") or {}).get("removed")
    cond_before = ((turn["before"].get("aid") or {}).get("condition") or {}).get("removed")
    paid = turn["after"].get("coins", 0) - turn["before"].get("coins", 0)
    shown = any(d.get("site") == "decide" and "shown" in d for d in turn.get("decisions", []))
    # (c210) A check that belongs to no step of the line typed is a wait taken up here: the row says so, on a line of any length
    up = "; check at a taken-up act"
    lead = [run["arm"], run["wording_id"], turn["phase"], "control" if run.get("control") else run.get("group") or "", steps]
    if len(e["checks"]) > 1:
        # (c210) Only the coins belong to the whole turn; the verdict, ruling, route, die and removal are each step's own, below.
        lead[4] += up if any(c["step"] is None and c["kind"] == "act:waiting" for c in e["checks"]) else ""
        lines = [lead + [f"{len(e['checks'])} checks, see steps", "", "", "", "", "", f"{paid:+d}", cell(passage(turn), 160)]]
        for c in e["checks"]:
            items = plan["items"] if plan else []
            kind = items[c["step"]]["kind"] if c["step"] is not None and c["step"] < len(items) else None
            where = "" if c["step"] is None else f"step {c['step']} ({kind})" if kind else f"step {c['step']}"
            lines.append(["", "", "", "", "  " + (where or c["kind"] or ""), verdict_of(c), quote_of(c), step_ruling_of(c), c["then"],
                          c["die"] or "none", "yes" if c["removed"] else "no", "", ""])
        return lines, e
    if len(e["checks"]) == 1 and plan and plan["steps"] > 1:
        # (c210) One check in a line of several steps: every cell about the need is that check's own, never a turn-wide key.
        c = e["checks"][0]
        at = f"check at step {c['step']}" if c["step"] is not None else "check at a taken-up act"
        return [lead[:4] + [f"{steps}; {at}", verdict_of(c), quote_of(c), step_ruling_of(c), c["then"], c["die"] or "none",
                            "yes" if c["removed"] else "no", f"{paid:+d}", cell(passage(turn), 160)]], e
    if len(e["checks"]) == 1:
        # (c210) One check in a line of one step: the die, removal and ruling relief are that check's own, the route is the turn's
        c = e["checks"][0]
        lead[4] += up if c["step"] is None and c["kind"] == "act:waiting" else ""
        return [lead + [said, quote, step_ruling_of(c), e["route"], c["die"] or "none", "yes" if c["removed"] else "no", f"{paid:+d}",
                        cell(passage(turn), 160)]], e
    lines = [lead + [said, quote, ruling_of(e, shown), e["route"], degrees[-1] if degrees else "none",
                     "yes" if cond_after and not cond_before else "no", f"{paid:+d}", cell(passage(turn), 160)]]
    return lines, e


def counts_lines(report, bad):
    lines = ["", "Per arm (primary attempts)", ""]
    section = report.get("relief_primary")
    if not section:
        return lines + ["The report holds no relief section (not recorded)."]
    for arm, s in section.items():
        sec, share = s["check_seconds"], s["share_of_wall"]
        lines.append(f"- {arm}: {s['attempts']} attempts; verdicts {json.dumps(s['verdict_counts'], sort_keys=True)}; "
                     f"routes {json.dumps(s['route_counts'], sort_keys=True)}; check seconds median {sec['median']}, p95 {sec['p95_nearest_rank']} "
                     f"({sec['available']} of {sec['of']} asked); share of the attempt's wall seconds median {share['median']}; "
                     f"left waiting {s.get('left_waiting')}; of those tried again at a later input {s.get('tried_again')}, "
                     f"answered {s.get('tried_again_answered')}, ruled {s.get('tried_again_ruled')}, "
                     f"need removed {s.get('removed_after_take_up')}")
        # (c210) The two lines a reader sets against the gate: what each stood check was told and what followed, and every check call's cost
        if "check_counts" in s:                                  # a report written before these existed has neither
            every, every_share = s["all_checks_seconds"], s["all_checks_share_of_wall"]
            lines.append(f"  - stood checks of attempt turns (verdict, what followed): {json.dumps(s['check_counts'], sort_keys=True)}")
            lines.append(f"  - seconds of every relief check call of the attempt turn: median {every['median']}, p95 {every['p95_nearest_rank']}, "
                         f"share of the attempt's wall seconds median {every_share['median']} (the check seconds above are the need step's check only)")
        for group, g in s.get("by_group", {}).items():
            lines.append(f"  - group {group}: {g['attempts']} attempts; verdicts {json.dumps(g['verdict_counts'], sort_keys=True)}; "
                         f"routes {json.dumps(g['route_counts'], sort_keys=True)}; wall seconds median {g['timing']['wall_seconds']['median']}, "
                         f"check seconds median {g['check_seconds']['median']}")
    counted = {arm: s.get("relief_without_yes_turns") for arm, s in section.items()}
    # (c210) Control runs are left out, as the report's per-arm figure leaves them out; "not recorded" where no row says
    total = "not recorded" if bad is None else sum(bad)
    lines += ["", f"Typed turns with a default roll, a ruling shown the relief, or a removal beside a check that was not a yes: {total} "
                  f"(report count per arm: {json.dumps(counted, sort_keys=True)})."
                  + (" A count over rows; expected 0." if bad is not None else " The old record holds no rows to count.")]
    return lines


def render(out):
    out = Path(out)
    runs = json.loads((out / "runs.json").read_text(encoding="utf-8"))
    report = json.loads((out / "report.json").read_text(encoding="utf-8"))
    cases = list(dict.fromkeys(r["case"] for r in runs if r.get("case")))
    if cases and any(not r.get("case") for r in runs):
        raise ValueError(f"The record mixes runs of case {', '.join(cases)} with runs that name no case; give each folder one case.")
    if len(cases) > 1:
        raise ValueError(f"The record holds more than one case ({', '.join(cases)}); give each folder one case.")
    if cases:
        return render_cases(runs, report, cases[0])
    lines, missing, bad, known = table_of(runs)
    lines += ["", LEGEND]
    lines += counts_lines(report, bad if known else None)
    if missing:
        lines += ["", "Runs with no attempt turn, not in the table", ""] + [f"- {m}" for m in missing]
    return "\n".join(lines)


def render_cases(runs, report, cid):
    """(c210) A record of one named case: its own heading, its case id in a column of its own."""
    info = report.get("case") or {}
    info = info if info.get("id") == cid else {}
    lines = ["", f"## Case {cid}" + (f": {info['need']}" if info.get("need") else "")]
    if info.get("existing_rule") == "partly":
        lines += ["", "This case has a rule that owns part of it; reported apart."]
    table, missing, bad, known = table_of(runs, cid)
    lines += [""] + table
    lines += ["", LEGEND]
    lines += counts_lines(report, bad if known else None)
    if missing:
        lines += ["", "Runs with no attempt turn, not in the table", ""] + [f"- {m}" for m in missing]
    return "\n".join(lines)


def table_of(runs, case=None):
    """(lines, runs with no attempt turn, the count rows, whether any row was recorded by the tool); a case adds its id as a column."""
    head = HEAD if case is None else ("case",) + HEAD
    lines = ["| " + " | ".join(head) + " |", "| " + " | ".join("---" for _ in head) + " |"]
    missing, bad, known = [], [], False
    for run in runs:
        typed = [t for t in run["turns"] if t["phase"] in ("attempt", "retry", "look") and t.get("receipt")]
        if not any(t["phase"] == "attempt" for t in typed):
            why = "the attempt turn has no receipt" if any(t["phase"] == "attempt" for t in run["turns"]) else "no attempt turn"
            missing.append(f"{run['wording_id']} ({run['arm']}): {why}; phases run: "
                           f"{', '.join(t['phase'] for t in run['turns']) or 'none'}; {'; '.join(run.get('issues') or []) or 'no reason recorded'}")
        for turn in typed:
            rows, e = turn_rows(run, turn)
            if not run.get("control"):
                known = known or e["relief_without_yes"] is not None
                if e["relief_without_yes"]:
                    bad.append(1)
            if turn["phase"] != "look" or interesting(turn, e):
                lines += ["| " + " | ".join(cell(c) for c in ([case] if case else []) + row) + " |" for row in rows]
    return lines, missing, bad, known


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 1:
        raise SystemExit("usage: relief_table.py <out dir holding runs.json and report.json>")
    try:
        print(render(argv[0]))
    except ValueError as exc:
        raise SystemExit(str(exc)) from None


if __name__ == "__main__":
    main()
