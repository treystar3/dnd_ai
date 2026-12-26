"""(f443) What a turn costs on the card the game is built for, measured: tools/card_profile.py reads a recording's calls (the server's own
counts: tokens read and written and the time each took) and says each turn's cost, every turn over the minute, and the card's speeds,
kept for Stage 3's turn budget in data/rules/card_profile.yaml. A recording made elsewhere is re-timed on the card by tools/rerun.py
--time, which sends every recorded request to the card's model beside the replay and keeps the measures in timed.jsonl."""
import gzip, json, os, shutil, subprocess, sys
from pathlib import Path
sys.path.insert(0, ".")
sys.path.insert(0, "tools")
sys.path.insert(0, "tools/sim")
import card_profile

bad = []
def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x)
    if not ok: bad.append(n)

# ---- a recording made on the card: its measures, read
REC = Path("saves/card_profile_443_rec")
shutil.rmtree(REC, ignore_errors=True)
REC.mkdir(parents=True)
(REC / "meta.json").write_text(json.dumps({"model": "gemma4:12b"}), encoding="utf-8")
tok = lambda p, e, s: {"prompt_eval_count": p, "prompt_eval_duration": int(p / 500 * 1e9), "eval_count": e, "eval_duration": int(e / 20 * 1e9),
                       "load_duration": int(0.05 * 1e9), "total_duration": int(s * 1e9)}
rows = [{"i": 0, "input": 1, "kind": "chat", "title": "ActionPlan", "seconds": 6.0, "tokens": tok(3000, 60, 6.0)},
        {"i": 1, "input": 1, "kind": "chat", "title": "Narration", "seconds": 14.0, "tokens": tok(2000, 250, 14.0)},
        {"i": 2, "input": 2, "kind": "chat", "title": "ActionPlan", "seconds": 7.0, "tokens": tok(3000, 60, 7.0)},
        {"i": 3, "input": 3, "kind": "chat", "title": "Narration", "seconds": 45.0, "tokens": tok(2500, 800, 45.0)},
        {"i": 4, "input": 3, "kind": "chat", "title": "NPCReply", "seconds": 30.0, "tokens": tok(7500, 300, 30.0)}]
with gzip.open(REC / "calls.jsonl.gz", "wt", encoding="utf-8") as f:
    f.writelines(json.dumps(r) + "\n" for r in rows)
m = card_profile.measure(REC)
check("each turn's cost is the sum of its calls", m["turns"] == 3 and m["longest_turn_s"] == 75.0 and m["median_turn_s"] == 20.0, m)
check("...and a turn over the minute is named", m["over"] == [(3, 75.0)], m["over"])
check("the card's speeds: tokens a second read and written, and a load", m["read_tps"] == 500.0 and m["write_tps"] == 20.0 and m["load_s"] == 0.05, m)
card_profile.PROFILE = REC / "card_profile.yaml"
card_profile.write(m, "RTX 3060 12GB", "gemma4:12b", REC.name)
import yaml
kept = yaml.safe_load(card_profile.PROFILE.read_text(encoding="utf-8"))
check("...kept for the turn budget to read", kept["card"] == "RTX 3060 12GB" and kept["prompt_tokens_per_second"] == 500.0
      and kept["answer_tokens_per_second"] == 20.0 and kept["turns_over_budget"] == 1, kept)
shutil.rmtree(REC, ignore_errors=True)

# ---- a recording made elsewhere, re-timed on the card beside its replay
REC2 = Path("saves/card_profile_443_stub")
shutil.rmtree(REC2, ignore_errors=True)
made = subprocess.run([sys.executable, "tools/rerun.py", "--make", str(REC2), "--inputs", "8"], capture_output=True, text=True, timeout=600,
                      env={**os.environ, "PYTHONHASHSEED": "1"})
check("a short stub session is recorded to re-time", made.returncode == 0, (made.stdout + made.stderr)[-400:])
from fake_llama import FakeLlama                       # (f532) the card's server is a llama-server: a fake of it here
card = FakeLlama(script=lambda p, b, n: {"content": "{}", "timings": {"cache_n": 0, "prompt_n": 1200, "prompt_ms": 2400.0, "predicted_n": 90, "predicted_ms": 4500.0}})
import rerun
recorded = rerun.load(REC2)["calls"]
out = rerun.replay(REC2, on_call=rerun.timer(REC2, card.url))
timed = [json.loads(l) for l in (REC2 / "timed.jsonl").read_text(encoding="utf-8").splitlines()]
check("the replay still matches while the card is asked beside it", out["parted"] is None and out["matched"] == out["of"], out)
from llm import plain                                  # (f1033) a passage goes under the plain grammar, as the game asks for it
check("...every recorded chat is sent to the card as recorded, the grammar its contract's or a passage's own; an embed is skipped with no embedding server named",
      len(timed) == len(recorded) and [r["body"]["messages"] for r in card.chats()] == [c["request"]["messages"] for c in recorded if c["kind"] == "chat"]
      and all((b["body"]["grammar"] == plain.RULES["grammar"] if c["request"].get("plain") else b["body"]["grammar"].startswith("# Meravia "))
              and "n_predict" in b["body"] for b, c in zip(card.chats(), [c for c in recorded if c["kind"] == "chat"]))
      and all(t.get("skipped") for t in timed if t["kind"] == "embed") and all(not t["error"] for t in timed), (len(card.chats()), len(recorded), timed[:2]))
check("...and the card's measures are what the profile reads", card_profile.measure(REC2)["read_tps"] == 500.0, card_profile.measure(REC2))
card.close()
shutil.rmtree(REC2, ignore_errors=True)
print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad))
sys.exit(1 if bad else 0)
