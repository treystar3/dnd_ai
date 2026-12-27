"""87_src.md -> 87_as_built.md: each [[file#name]] becomes file:line `name`, found in the tree; paragraphs wrapped at 130."""
import re, sys, textwrap
from pathlib import Path
HERE = Path(__file__).resolve().parent; T = HERE.parents[2]; src = (HERE / "87_src.md").read_text(encoding="utf-8")
bad, cites = [], []
def find(m):
    f, n = m[1], m[2]
    ls = (T / f).read_text(encoding="utf-8").splitlines()
    hit = [i for i, l in enumerate(ls, 1) if re.match(rf"\s*(?:def|class) {re.escape(n)}\b|{re.escape(n)}\s*(?:,[^=]*)?=", l)]
    if len(hit) != 1: bad.append((f, n, hit))
    cites.append((f, hit[:1], n))
    return f"{f}:{hit[0] if hit else '?'} `{n}`"
text = re.sub(r"\[\[([^\]#]+)#([^\]]+)\]\]", find, src)
out, code = [], False
for line in text.splitlines():
    if line.startswith("```"): code = not code
    if code or line.startswith(("|", "#", "```")) or len(line) <= 130: out.append(line); continue
    out += textwrap.wrap(line, 130, subsequent_indent="  " if line.startswith("- ") else "", break_long_words=False, break_on_hyphens=False)
(HERE / "87_as_built.md").write_text("\n".join(out) + "\n", encoding="utf-8", newline="\n")
print(len(out), "lines;", len(cites), "cites; bad:", bad, "dashes:", text.count("\u2014") + text.count("\u2013") + len(re.findall(r" -- ", text)))
for f, l, n in cites:
    if l and n not in (T / f).read_text(encoding="utf-8").splitlines()[l[0]-1]: print("WRONG", f, l, n)
long = [l for l in out if len(l) > 130 and not l.startswith("|")]
print("long lines not in tables:", len(long), long[:3])
