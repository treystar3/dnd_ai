"""The sentences the owner approved, old against new, filled from the tree's data/world/mentor.yaml and sentences_src.md -> sentences.md"""
import re, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; T = HERE.parents[2]
sys.path.insert(0, str(T))
from core import yamlio
D = yamlio.safe_load((T / "data/world/mentor.yaml").read_text(encoding="utf-8"))
one = lambda x: " ".join(str(x).split())
cap = lambda s: s[:1].upper() + s[1:]
by = {}
for r in D["day"]: by.setdefault(r["id"], []).append(r)
knows = {r["id"]: r for r in D["npc"]["knows"]}
best, worst = D["saw"]["best"][1], D["saw"]["worst"][3]
hare = next(k for k in D["keepsakes"] if k["animal"] == "hare")
tw = lambda s: s.replace("{times}", "twice")
EX = {"who": "Maren", "fee": "3 silver", "weapon": "spear", "weapon_a": "a spear", "times": "twice", "left_things": "two wolves", "left": "two are", "spared_things": "a wolf",
      "unused": "Frost Lance", "best": best["best"], "best_line": best["best_line"], "worst": worst["worst"], "worst_line": worst["worst_line"], "animal": "hare", "animal_a": "a hare",
      "animal_why": tw(hare["animal_why"]), "animal_line": tw(hare["animal_line"]), "buy": "a warm coat", "brother": "that she was at her desk"}
def filled(t, **m): return re.sub(r"\{(\w+)\}", lambda x: str({**EX, **m}[x[1]]), one(t))
def hers(kind, key):
    if kind == "know": return filled(knows[key]["text"])
    if kind == "stand": return filled(D["stands"][key])
    rid, _, n = key.partition(".")
    row = by[rid][int(n or 0)]
    m = {"meet": {"who": "An armored woman"}, "found": {"left_things": "three wolves"}}.get(rid, {})
    if kind == "happened": return filled(row["happened"], **m)
    if kind == "tells": return "; ".join(filled(t["tell"]) for t in row["tells"])
    if kind == "asks": return filled(row["asks"]["what"])
    if kind == "lines": return " ".join(cap(filled(x)) for x in [t["line"] for t in row.get("tells") or ()] + ([row["asks"]["line"]] if row.get("asks") else []))
src = (HERE / "sentences_src.md").read_text(encoding="utf-8")
src = src[src.index("## The sentences you approved, and what they become"):]
src = re.split(r"\n## (?!The sentences)", src)[0]
swaps = [("[[know:K5]]\" The habit goes. Ansa Pike is the reason now, and she tells it once.", "[[know:K5]]\" Word for word yours, with \"she\" for \"you\"."),
         ("The rest of it (the tanners' street, the brother, the sword, the animals she carves) is the game's own (data/rules/quirks.yaml:300 to 312), and in town she was never given it.",
          "The rest of it (the tanners' street, the brother, the sword, the animals she carves) was the game's own already, and in town she was never given it.")]
for a, b in swaps:
    assert src.count(a) == 1, a[:60]; src = src.replace(a, b)
out = re.sub(r"\[\[(\w+):([\w.]+)\]\]", lambda m: hers(m[1], m[2]), src)
(HERE / "sentences.md").write_text(out, encoding="utf-8", newline="\n")
print(len(out.split()), "words")
