"""Every typed line of the unintended-input runs with the reader's own answer in each run, what the plan became, and the judges' first
fault: usage  reader_table.py <out.md> <run dir>...      (reads each run's <id>/record.json, its call log and judged.json; a run's
whole records are in this folder's runs/<run>_records.tgz, to be unpacked first)
It lists only lines where something of the reading is in question: the reader's kinds differ between runs, the plan that ran is not the
reader's, an improvised act stands beside other steps, no reader was asked (an intercept took the line), or both judges of a run named
the reading or the routing as the scenario's first fault."""
import collections, json, os, sys
from pathlib import Path

# the game's own code reads a run's call log: the repository's root is MERAVIA_ROOT, else five folders above this file where it is kept
sys.path.insert(0, os.environ.get("MERAVIA_ROOT") or str(Path(__file__).resolve().parents[5]))
from engine import recording

OUT, RUNS = sys.argv[1], sys.argv[2:]
names = [os.path.basename(r.rstrip("/")) for r in RUNS]
lines = collections.OrderedDict()                     # (scenario, step n) -> {say, tag, runs: {name: {...}}}
faults = {}                                           # (run, scenario) -> the two judges' first faults


def kinds(steps) -> str:
    return " + ".join(s.get("kind", "?") + (f"({s[k]})" if (k := next((f for f in ("item", "destination", "target", "ware") if s.get(f)), "")) else "") for s in steps) or "(none)"


for R, name in zip(RUNS, names):
    jp = f"{R}/judged.json"
    if os.path.exists(jp):
        J = json.load(open(jp))
        for row in J.get("result", J)["rows"]:
            faults[(name, row["id"])] = (row["a"]["first_fault"], row["b"]["first_fault"])
    for sid in sorted(d for d in os.listdir(R) if os.path.isdir(f"{R}/{d}")):
        rec = json.load(open(f"{R}/{sid}/record.json"))
        raw = collections.defaultdict(list)
        for c in recording.read_calls(f"{R}/{sid}") if recording.calls_file(f"{R}/{sid}") else []:      # the game's one reader of a call log (f732)
            if c.get("task") == "interpret_action":
                try:
                    raw[c.get("step")].append(json.loads(c["raw"]).get("actions") or [])
                except Exception:
                    raw[c.get("step")].append([{"kind": "unreadable"}])
        for st in rec["steps"]:
            if st.get("kind") != "say":
                continue
            row = lines.setdefault((sid, st["n"]), {"say": st["say"], "tag": st.get("tag", ""), "runs": {}})
            ops = [(o.get("kind") or o.get("name") or "") for o in st.get("operations") or []]
            ran = " + ".join(o.split(":", 1)[1] for o in ops if o.startswith("action:")) or ("exit" if "line" in ops else "clarify" if "clarify" in ops else "(nothing)")
            notes = [t for typ, t in st.get("shown") or [] if typ == "note" and "adventurers' guild. A badge" not in t]     # not the town's standing hint
            row["runs"][name] = {"read": [kinds(a) for a in raw.get(st["n"], [])], "ran": ran, "note": notes[0][:90] if notes else ""}

out = ["# The reader on the unintended-input lines", "",
       f"Runs: {', '.join(names)} (all with the key on; the game's own reader on the real model). One block for each typed line where the",
       "reading is in question. `read`: the kinds of the reader's answer, each reading of that line in order (a second one is the audit's",
       "second reading). `ran`: the handlers that ran. `first fault`: what the two judges of that run named first for the whole scenario.", ""]
count = collections.Counter()
for (sid, n), row in lines.items():
    per = row["runs"]
    firsts = {name: (r["read"][0] if r["read"] else "(no reader)") for name, r in per.items()}
    bare = lambda f: " + ".join(k.split("(")[0] for k in f.split(" + "))          # the kinds alone: who or what is named changes with the staged world
    differ = len({bare(f) for f in firsts.values()}) > 1
    unread = any(not r["read"] for r in per.values())
    beside = any("other" in f and " + " in f for f in firsts.values())
    replaced = any(r["read"] and r["ran"].replace(" ", "") != " + ".join(k.split("(")[0] for k in r["read"][-1].split(" + ")).replace(" ", "") for r in per.values())
    judged_bad = any(all(f in ("reading", "routing") for f in faults.get((name, sid), ("", ""))) for name in per)
    if not (differ or unread or beside or replaced or (judged_bad and row["tag"] == "act")):
        continue
    why = [w for w, on in (("the reader's kinds differ between runs", differ), ("no reader was asked", unread), ("an act beside other steps", beside),
                           ("what ran is not what was read", replaced), ("the judges named the reading or the routing", judged_bad)) if on]
    for w in why:
        count[w] += 1
    out += [f"## {sid} step {n} ({row['tag']}): \"{row['say']}\"", "", "In question: " + "; ".join(why) + ".", "", "| Run | read | ran | first fault | note shown |", "|---|---|---|---|---|"]
    for name in names:
        if name in per:
            r = per[name]
            ff = " / ".join(faults.get((name, sid), ("", "")))
            out.append(f"| {name} | {' ; then '.join(r['read']) or '(no reader)'} | {r['ran']} | {ff} | {r['note']} |")
    out.append("")
head = [f"Lines listed: {sum(1 for x in out if x.startswith('## '))} of {len(lines)} typed lines. By what put them here (a line can be under several): "
        + "; ".join(f"{w} {c}" for w, c in count.most_common()) + ".", ""]
open(OUT, "w", encoding="utf-8").write("\n".join(out[:6] + head + out[6:]) + "\n")
print(head[0])
