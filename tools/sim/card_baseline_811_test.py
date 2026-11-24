"""(f811) The turn budget is priced on the card data/tools/cards.yaml names in priced_on (the owner, 2026-11-23: the owner's own card until the
game is shown to be fun), one declared line: the measured profile (data/measured/card_profile.yaml) is that card's, a measurement and not
a scaled estimate, with the embedder's price measured from a recording that made embed calls; Budget.embed and estimate() price at the
profile's own numbers; the minimum cards are unchanged; a llama-server device name maps to one card; the tool's written header claims
no card it was not given and its --card defaults to the priced card; the startup check holds the profile's card to priced_on."""
import shutil
import sys
from pathlib import Path
sys.path.insert(0, ".")
sys.path.insert(0, "tools")
import simlib
simlib.install(simlib.Stub("warrior", 811))
import re
import yaml
import card_profile
from engine import budget, data_check

bad = []
def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x)
    if not ok: bad.append(n)

C = yaml.safe_load(Path("data/tools/cards.yaml").read_text(encoding="utf-8"))
PTEXT = Path("data/measured/card_profile.yaml").read_text(encoding="utf-8")
P = yaml.safe_load(PTEXT)
priced = C.get("priced_on")

# ---- the declared card, and the profile that is its measurement
check("cards.yaml says which card the budget is priced on, a card it knows, with a device pattern", priced in (C.get("cards") or {})
      and priced in (C.get("patterns") or {}), priced)
check("the profile is that card's", P.get("card") == priced, (P.get("card"), priced))
check("...measured on it, not scaled from another card", not P.get("scaled_from"), P.get("scaled_from"))
check("...the model and its context fit the card, and the speeds are there", "(fits)" in str(P.get("fits")) and P.get("turns", 0) > 0
      and P.get("calls", 0) > 0 and P.get("prompt_tokens_per_second", 0) > 0 and P.get("answer_tokens_per_second", 0) > 0, P)
line = next((l for l in PTEXT.splitlines() if l.startswith("embed_seconds_per_text:")), "")
check("...and its embed price was measured from the recording's embed calls, not carried forward", line and "no embed call" not in line
      and P.get("embed_seconds_per_text", 0) > 0, line)
check("the profile's header claims no card but the one it is for", "3060" not in "".join(l for l in PTEXT.splitlines() if l.startswith("#"))
      or P.get("card") == "RTX 3060 12GB", PTEXT.splitlines()[:4])

# ---- the budget prices at the profile's own numbers
check("budget.PROFILE is the profile's speeds and embed price", budget.PROFILE == {"read_tps": float(P["prompt_tokens_per_second"]),
      "write_tps": float(P["answer_tokens_per_second"]), "embed_seconds_per_text": float(P["embed_seconds_per_text"])}, budget.PROFILE)
cost = budget.Budget().embed(205)
check("Budget.embed(n) charges n times the profile's price", abs(cost - 205 * float(P["embed_seconds_per_text"])) < 1e-9, cost)
cpt = float(budget.B.get("chars_per_token") or 4.0)
got = budget.estimate("narrate", int(2000 * cpt), int(300 * cpt))
check("estimate() reads at the profile's reading speed and writes at its writing speed",
      abs(got - (2000 / float(P["prompt_tokens_per_second"]) + 300 / float(P["answer_tokens_per_second"]))) < 1e-6, got)

# ---- the minimum cards stay, and a device name maps to one card
check("the minimum cards are unchanged: the RTX 3060 on CUDA, the RX 7600 XT on Vulkan",
      C["minimum"] == {"cuda": "RTX 3060 12GB", "vulkan": "RX 7600 XT 16GB"} and set(C["patterns"]) == set(C["cards"]))
names = {"NVIDIA GeForce RTX 3060": "RTX 3060 12GB", "AMD Radeon RX 7600 XT": "RX 7600 XT 16GB",
         "NVIDIA GeForce RTX 4070 Ti SUPER": "RTX 4070 Ti Super 16GB", "NVIDIA GeForce RTX 4090": "RTX 4090"}
found = {d: [c for c, p in C["patterns"].items() if re.search(p, d)] for d in names}
check("each device name llama-server prints maps to exactly its card", all(found[d] == [c] for d, c in names.items()), found)

# ---- the tool: --card defaults to the priced card; its header and its load line say what is true
check("tools/card_profile.py prices on the declared card when --card is not given", card_profile.priced_on() == priced, card_profile.priced_on())
tmp = simlib.saves_path("card_baseline_811")
shutil.rmtree(tmp, ignore_errors=True)
tmp.mkdir(parents=True)
m = {"calls": 3, "turns": 1, "read_tps": 900.0, "write_tps": 50.0, "embed_s": 0.01, "load_s": None, "median_turn_s": 2.0,
     "p95_turn_s": 2.0, "longest_turn_s": 2.0, "over": []}
card_profile.write(m, "RTX 4090", "model-x", "rec", path=tmp / "a.yaml")
w = (tmp / "a.yaml").read_text(encoding="utf-8")
W = yaml.safe_load(w)
check("a written profile's header names no other card, and a recording with no load writes no 'None'",
      "3060" not in w and W["card"] == "RTX 4090" and W["load_seconds"] is None and "no embed call" not in w, w[:400])
card_profile.write({**m, "embed_s": None}, "RTX 4090", "model-x", "rec", path=tmp / "b.yaml")
check("...while one whose recording made no embed call says its price was carried forward",
      "no embed call" in (tmp / "b.yaml").read_text(encoding="utf-8"))
shutil.rmtree(tmp, ignore_errors=True)

# ---- the startup check
found = data_check.check()
check("the startup check passes", not [p for p in found if "card" in p], found[:4])
check("...and priced_on_problems agrees", data_check.priced_on_problems(C, P) == [], data_check.priced_on_problems(C, P))
other = next(c for c in C["cards"] if c != priced)
said = data_check.priced_on_problems(C, {**P, "card": other})
check("a profile of another card than the declared one is named in one clear line", len(said) == 1 and other in said[0] and priced in said[0]
      and "priced_on" in said[0], said)
said = data_check.priced_on_problems({**C, "priced_on": "RTX 811 nowhere"}, P)
check("...and a declared card cards.yaml does not know", any("RTX 811 nowhere" in s and "not in cards" in s for s in said), said)
check("...and cards.yaml with no priced_on", any("priced_on" in s for s in data_check.priced_on_problems({k: v for k, v in C.items() if k != "priced_on"}, P)))
check("nothing of it stays in the process", simlib.residue() == {}, simlib.residue())
print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad))
sys.exit(1 if bad else 0)
