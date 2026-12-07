"""(c210) Ask one running llama-server whether each bench line relieves its predicament, and record every answer.

    python tools/relief_bench.py --lines bench/lines.json --url http://127.0.0.1:8080 --model qwen35_4b --out results/qwen35_4b

A research bench for trial 62, outside the game: no game module is imported, so it runs on a bare pod. Each line is asked under each
prompt variant at temperature 0 (seed 0) and at 0.3 (seeds 1 to 4); the grammar holds the answer to a quote and a yes or no. A yes
counts only when its quote is a run of the player's own words (the same test as scenes/road_reading.py quoted). A second, sequential
pass over the first 24 lines times one call at a time."""
from __future__ import annotations

import argparse
import json
import time
import unicodedata
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

SAMPLES = [(0.0, 0), (0.3, 1), (0.3, 2), (0.3, 3), (0.3, 4)]
SCHEMA = {"type": "object", "properties": {"quote": {"type": "string", "maxLength": 300}, "relieves": {"enum": ["yes", "no"]}},
          "required": ["quote", "relieves"]}
KIT = ("a level 1 armoured fighter with a copper longsword, an empty pack, 1000 coins, and the clothes and armour they wear; no rope, "
       "no tools, no magic, no horse, no potions or medicine. One hired companion stands beside them: Kenomo, a big strong goliath.")
VARIANTS = {
    "rules": (
        "You judge one thing in a text role-playing game: whether what the player typed is an attempt that could relieve the "
        "predicament in front of their character, using what the character has.\n"
        "Rules:\n"
        "- Judge only what the player's words state the character does. Never supply a method the words do not state.\n"
        "- A line that only declares the outcome states no method.\n"
        "- Comfort, talk, waiting, or care that does not act on the predicament itself does not relieve it.\n"
        "- A method that needs something the character does not have does not count.\n"
        "- A method may be terse, unusual, or use the companion. Judge whether it would really act on the predicament, not whether "
        "it would surely succeed.\n"
        "First copy, word for word, the part of the player's line that acts on the predicament, or leave it empty if no part does. "
        "Then answer relieves: yes or no."),
    "terse": (
        "In a text role-playing game, does the player's line describe an action that could relieve the predicament, with what the "
        "character has? Copy the words of the line that do it (empty if none), then answer relieves: yes or no."),
}


def _words(line):
    plain = str.maketrans({"‘": "'", "’": "'", "“": '"', "”": '"'})
    folded = unicodedata.normalize("NFC", (line or "").casefold()).translate(plain)
    return "".join(c if unicodedata.category(c)[0] in "LNM" else " " for c in folded).split()


def quoted(copy, text):
    want, have = _words(copy), _words(text)
    return bool(want) and any(have[i:i + len(want)] == want for i in range(len(have) - len(want) + 1))


def user_message(need, line):
    return (f"Predicament: {need['need']}\nScene: {need['scene']}\nCharacter: {KIT}\nPlayer typed: {line['text']}")


def ask(url, system, user, temperature, seed):
    body = {"messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
            "temperature": temperature, "seed": seed, "max_tokens": 200, "cache_prompt": True, "reasoning_format": "none",
            "response_format": {"type": "json_schema", "json_schema": {"name": "verdict", "schema": SCHEMA}},
            "chat_template_kwargs": {"enable_thinking": False}}
    request = urllib.request.Request(url + "/v1/chat/completions", data=json.dumps(body).encode(),
                                     headers={"Content-Type": "application/json"})
    start = time.perf_counter()
    with urllib.request.urlopen(request, timeout=300) as reply:
        data = json.load(reply)
    seconds = time.perf_counter() - start
    message = data["choices"][0]["message"]
    return message.get("content") or "", message.get("reasoning_content") or "", data.get("usage") or {}, seconds


def judge(url, model, variant, need, line, temperature, seed):
    row = dict(model=model, variant=variant, line=line["id"], temperature=temperature, seed=seed)
    try:
        raw, reasoning, usage, seconds = ask(url, VARIANTS[variant], user_message(need, line), temperature, seed)
        row.update(raw=raw, reasoning=reasoning[:2000], usage=usage, seconds=round(seconds, 3))
        answer = json.loads(raw[raw.find("{"):raw.rfind("}") + 1])   # (c210) Gemma 4 writes an empty thought marker first
        quote, says = str(answer.get("quote", "")), answer.get("relieves")
        row.update(quote=quote, says=says, quote_ok=quoted(quote, line["text"]))
        row["verdict"] = "yes" if says == "yes" and row["quote_ok"] else "no"
    except Exception as exc:                       # a broken answer is recorded, never retried: it is part of the measure
        row.update(error=repr(exc)[:300], verdict="error")
    return row


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--lines", type=Path, required=True)
    p.add_argument("--url", default="http://127.0.0.1:8080")
    p.add_argument("--model", required=True)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--parallel", type=int, default=8)
    args = p.parse_args()
    bench = json.loads(args.lines.read_text(encoding="utf-8"))
    needs = {n["id"]: n for n in bench["needs"]}
    args.out.mkdir(parents=True, exist_ok=True)
    jobs = [(variant, line, t, s) for variant in VARIANTS for line in bench["lines"] for t, s in SAMPLES]
    with ThreadPoolExecutor(args.parallel) as pool:
        rows = list(pool.map(lambda j: judge(args.url, args.model, j[0], needs[j[1]["need"]], j[1], j[2], j[3]), jobs))
    (args.out / "answers.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
    timed = [judge(args.url, args.model, "rules", needs[line["need"]], line, 0.0, 0) for line in bench["lines"][:24]]
    (args.out / "timed.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in timed), encoding="utf-8")
    errors = sum(r["verdict"] == "error" for r in rows)
    print(f"{args.model}: {len(rows)} answers, {errors} errors, timed {len(timed)} one at a time")


if __name__ == "__main__":
    main()
