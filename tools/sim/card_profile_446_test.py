"""(f446) The card profile the turn budget reads (data/measured/card_profile.yaml): (f811) the measurement of the card data/tools/cards.yaml
says the budget is priced on, from a recorded run: the speeds are there, it says whether it is an estimate and from which card, the model
it was measured with is the one the game plays, the model and its context fit the card's memory, and the startup check keeps it whole."""
import sys
sys.path.insert(0, ".")
import simlib
simlib.install(simlib.Stub("warrior", 46))
import yaml
from pathlib import Path
from engine import data_check

bad = []
def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x)
    if not ok: bad.append(n)

P = yaml.safe_load(Path("data/measured/card_profile.yaml").read_text(encoding="utf-8"))     # (f459) a measurement, outside the data hash
C = yaml.safe_load(Path("data/tools/cards.yaml").read_text(encoding="utf-8"))
import config
check("the profile is for the card the budget is priced on, measured with the model the game plays (its recording's own name for it)",
      P["card"] == C.get("priced_on") and P.get("model") == config.MODEL, (P["card"], P.get("model"), config.MODEL))
check("...says whether it is an estimate, and from which card: empty when measured on the card, else a card cards.yaml knows",
      P["scaled_from"] == "" or (P["scaled_from"] in C["cards"] and P["scaled_from"] != P["card"]), P["scaled_from"])
check("...says the model and its context fit the card", "(fits)" in P["fits"], P["fits"])
# (f811) The budget reads only medians over calls (the speeds, the embed price), so the floor is in calls; it never reads the turn times, and a p95 of a few dozen turns is thin.
check("...and holds the speeds the turn budget needs, from enough calls to stand on", P["prompt_tokens_per_second"] > 0
      and P["answer_tokens_per_second"] > 0 and P["embed_seconds_per_text"] > 0 and P["calls"] >= 100 and P["turns"] >= 10
      and P["median_turn_seconds"] > 0, P)
check("the startup check keeps it whole", not [p for p in data_check.check() if "card_profile.yaml" in p])
print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad))
sys.exit(1 if bad else 0)
