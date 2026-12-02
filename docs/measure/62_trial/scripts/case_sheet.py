"""(c210) A scoring sheet for a case run: what the record holds, per run, for a reader to fill in. It scores nothing.

    python docs/measure/62_trial/scripts/case_sheet.py <the run's out folder>

Reads runs.json (and report.json, for the case and its departures) there and prints, per run: (a) the state changed at the attempt,
(b) the passage the player saw at the attempt, in full, (c) after reopening, the page of the look in full and the state then, and for
the case's own later event the word "unverified (not staged)"."""
import json
from pathlib import Path
import sys


def turn_of(run, phase):
    return next((t for t in run["turns"] if t["phase"] == phase), None)


def doing(state):
    return ((state or {}).get("npc") or {}).get("activity") or "not recorded"


def removed(state):
    condition = ((state or {}).get("aid") or {}).get("condition")
    if not condition:
        return "no saved condition in this arm"
    return f"removed ({json.dumps(condition['removed'], sort_keys=True)})" if condition.get("removed") else "not removed"


def facts(before, after):
    aid_before, aid_after = (before or {}).get("aid") or {}, (after or {}).get("aid") or {}
    return [f"- the road's help recorded: {bool(aid_before.get('helped'))} -> {bool(aid_after.get('helped'))}",
            f"- the need's condition before: {removed(before)}; after: {removed(after)}",
            f"- coins: {before.get('coins')} -> {after.get('coins')} ({after.get('coins', 0) - before.get('coins', 0):+d})",
            f"- reputation: {json.dumps(before.get('reputation'), sort_keys=True)} -> {json.dumps(after.get('reputation'), sort_keys=True)}",
            f"- the stranger's doing before: {doing(before)}",
            f"- the stranger's doing after: {doing(after)}",
            f"- game minute: {before.get('minute')} -> {after.get('minute')}"]


def page(turn):
    if not turn or not turn.get("page"):
        return ["(no page recorded)"]
    return [f"> [{p.get('kind')}] " + (f"{p['speaker']}: " if p.get("speaker") else "") + " ".join(str(p.get("text", "")).split())
            for p in turn["page"]]


def render(out):
    out = Path(out)
    runs = json.loads((out / "runs.json").read_text(encoding="utf-8"))
    report = json.loads((out / "report.json").read_text(encoding="utf-8")) if (out / "report.json").exists() else {}
    lines = ["# Case scoring sheet", "", "Nothing here is scored. Fill in each run from the record below.", ""]
    case = report.get("case") or {}
    if case:
        lines += [f"Case {case.get('id')}: {case.get('need')}", ""]
    for note in report.get("departures", []):
        lines.append(f"- departure from the case's setup, both arms alike: {note}")
    for arm, stop in report.get("stops", {}).items():
        low, high = stop.get("settled_coins", ["not recorded"] * 2)
        lines.append(f"- {arm} arm: tier {stop.get('tier')} (the game's roll); a settled stop of that tier gives {low} to {high} copper "
                     f"and {stop.get('settled_reputation')} reputation (the game's data)")
    for run in runs:
        attempt, reopen, look = turn_of(run, "attempt"), turn_of(run, "reopen"), turn_of(run, "look")
        lines += ["", f"## {run.get('case') or 'no case'} / {run['wording_id']} / {run['arm']}", ""]
        if not attempt:
            lines.append("No attempt turn was recorded.")
            continue
        lines += [f"Typed at the attempt: {attempt.get('input')}", "", "(a) The state changed at the attempt", ""]
        lines += facts(attempt["before"], attempt["after"])
        lines += ["", "(b) The passage the player saw at the attempt", ""] + page(attempt)
        lines += ["", "(c) After reopening", ""]
        lines.append(f"- the saved material survived the reopening unchanged: {run.get('material_survived_reopen')}")
        if look:
            then = look["after"]
            lines += [f"- the road's help recorded then: {bool(((then or {}).get('aid') or {}).get('helped'))}",
                      f"- the need's condition then: {removed(then)}",
                      f"- coins then: {then.get('coins')}; reputation then: {json.dumps(then.get('reputation'), sort_keys=True)}",
                      f"- the stranger's doing then: {doing(then)}", "", f"Typed at the look: {look.get('input')}", ""]
            lines += page(look)
        else:
            lines.append("- no look turn was recorded")
        lines += ["", "The case's own later event: unverified (not staged)"]
        if run.get("issues"):
            lines += ["", "Issues recorded: " + "; ".join(run["issues"])]
    return "\n".join(lines)


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 1:
        raise SystemExit("usage: case_sheet.py <out dir holding runs.json>")
    print(render(argv[0]))


if __name__ == "__main__":
    main()
