"""(f933) The front page keeps a row for every numbered design document, and every row's state is one of the nine words.
Section 7, item 2 of docs/design/00_start_here.md: a tracked docs/design/NN_*.md must have its number (the part of the file name
before the first underscore, e.g. 72a) named in the first column of some row of section 5, and no row's state may be outside the nine.
A first column may name several documents ("24, 24b, 24c") or add a word ("42 gate", "48 log"); each comma part's first word counts.
A state may be bold (**in force**). Unnumbered files (README, ROADMAP, meravia_review, notes) and folders are not asked for rows, and
00_start_here.md is the page itself. Reads file names (git ls-files, so an untracked scratch doc does not fail) and the page only.

Run: python tools/sim/start_here_rows_f933_test.py   (START_HERE_PAGE=<path> reads another copy of the page, for the proof it bites)"""

import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PAGE = Path(os.environ.get("START_HERE_PAGE") or ROOT / "docs/design/00_start_here.md")
STATES = {"in force", "approved, unbuilt", "part built", "built", "built, off", "superseded", "proposal", "report", "unclear"}
bad: list[str] = []


def check(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name + ("" if ok else f"  {detail}"))
    if not ok:
        bad.append(name)


text = PAGE.read_text(encoding="utf-8")
m = re.search(r"^## 5\..*?$(.*?)^## 6\.", text, re.S | re.M)
check("the page has a section 5 before section 6", m is not None)
rows = []                                    # (first column, state), header and separator left out
for line in (m.group(1) if m else "").splitlines():
    if not line.startswith("|"):
        continue
    cells = [c.strip() for c in line.strip().strip("|").split("|")]
    if len(cells) < 3 or cells[0] == "Doc" or (cells[0] and set(cells[0]) <= set("-: ")):   # a row with an empty first cell is kept, and judged
        continue
    rows.append((cells[0], cells[2].replace("*", "").strip()))
check("section 5 has rows", len(rows) > 50, len(rows))

named = set()
for first, _ in rows:
    for part in first.split(","):
        words = part.split()
        if words:
            named.add(words[0])

tracked = subprocess.run(["git", "ls-files", "docs/design"], cwd=ROOT, capture_output=True, text=True).stdout.split("\n")
nums = {}
for rel in tracked:
    p = rel.split("/")
    if len(p) != 3 or not p[2].lower().endswith(".md") or p[2] == "00_start_here.md":
        continue                             # folders, and the page itself, are not asked for rows
    num = p[2].split("_")[0]
    if re.fullmatch(r"\d+[a-z]*", num.lower()) and "_" in p[2]:   # 78A_x.md is asked for a row too
        nums.setdefault(num, []).append(p[2])
check("some numbered design documents are tracked", len(nums) > 50, len(nums))
missing = sorted((n, f) for n, f in nums.items() if n not in named)
check("every tracked docs/design/NN_*.md has a row in section 5 naming its number",
      not missing, "no row for: " + ", ".join(f"{n} ({', '.join(f)})" for n, f in missing))
odd = [(first, s) for first, s in rows if s not in STATES]
check("every row's state is one of the nine words", not odd, "; ".join(f"row {f!r}: state {s!r}" for f, s in odd))

print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad))
sys.exit(1 if bad else 0)
