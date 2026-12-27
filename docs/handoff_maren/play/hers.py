"""What concerns her in a play: each line said, her blocks whole, the notes, and of the narrator's paragraphs the sentences that name her."""
import re, sys
t = open(sys.argv[1], encoding="utf-8").read()
s = re.sub(r"\[fight pane\][^\n]*\n", "", t); s = re.sub(r"\n\[\d+\w\w Day[^\n]*\]\n", "\n", s); s = re.sub(r"⟦[^⟧]*⟧", "", s)
s = s.split("[END STATE]")[0]
for turn in re.split(r"\n(?=> )", s):
    head, _, body = turn.partition("\n")
    out, hers = [], False
    for para in re.split(r"\n\s*\n", body):
        p = para.strip("\n")
        if not p.strip(): continue
        if re.search(r"^\s*\"|^\s*Maren Holt:|^    \(", p, re.M) or re.match(r"\s*an? [\w ]+:\s*$", p.split("\n")[0]): out.append(p); continue
        if p.lstrip().startswith("["): out.append(p.strip()); continue
        named = [x.strip() for x in re.split(r"(?<=[.!?])\s+", p) if re.search(r"\bMaren|armored woman|mentor|veteran", x)]
        if named: out.append("  ~ " + " … ".join(named))
    print(head[:200]); print("\n".join(out)); print()
