"""(f1220) Fits the sums the story check weighs its answers with (engine/story_reader.py), and writes them to data/measured/story_check.json.

    python tools/story_check_fit.py --answers FILE [--workers 6] [--write]

It reads the practice set and data/replay/story_check/fitting.jsonl (never the held-out set) with the game's model on DND_LLAMA_URL,
through the reader's own questions and the game's own request. Every answer is kept in FILE, so a second run asks only what is new. Then
each batch of cases is scored by sums fitted on the others, near copies of its passages left out too: the figure to believe. The bar is the
lowest that lets through no more true passages than BAR says. With --write the sums fitted on all of them are kept.
It needs numpy, which the game does not.

(f1227) --holding does the same for the things a passage has the player carry (engine/story_reader.py holding), on cases of their own
(data/replay/story_check/holding.jsonl): fitted on those marked learn, and scored on those marked check, which nothing is fitted on."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import re
import sys
import threading
import time
import urllib.request
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "tools")]

from engine import story_reader as reader  # noqa: E402
from story_check_score import KINDS, caught  # noqa: E402

CASES = ROOT / "data" / "replay" / "story_check"
PLAYS = {"measure/prose": "practice: prose runs", "e2/live": "practice: live runs", "maren_one_plan": "practice: Maren's runs"}      # a batch must not be scored by sums that saw its own plays
DOUBT = 0.08                                        # a finding less likely than this is not looked at again
BAR = {"": 0.01, "practice": 0.015}               # the share of true passages the bar may let through, of all of them and of practice's: the target is 0.02
PULL = 10.0                                         # how strongly the weights are held to nought
VERDICTS = ("coin", "item", "creature")             # the groups whose finds may go either way: the others are held against a record that speaks


# ------------------------------------------------------------------ the answers
class Kept:
    """The model's answers, each under the hash of its request."""

    def __init__(self, path: Path, url: str):
        self.path, self.url, self.lock, self.slots = path, url.rstrip("/"), threading.Lock(), threading.local()
        self.answers = {r["h"]: r for r in map(json.loads, path.open(encoding="utf-8"))} if path.exists() else {}

    def ask(self, system: str, user: str, schema: dict | None = None, pick: str = "", most: int = 4) -> tuple[str, dict]:
        from llm import backend, gateway, llama
        body = llama.llama_body(backend.ChatRequest(*gateway.aside_of(system, user, schema), most, pick=pick))
        h = hashlib.sha256(json.dumps(body, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()[:24]
        if h not in self.answers:
            if (slot := getattr(self.slots, "mine", None)) is not None:
                body["id_slot"] = slot              # what one worker has read stays read for its next question
            sent = urllib.request.Request(f"{self.url}/v1/chat/completions", llama.body_bytes(body), {"Content-Type": "application/json"})
            with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(sent, timeout=300) as got:
                choice = json.loads(got.read())["choices"][0]
            row = {"h": h, "text": choice["message"].get("content") or "", "odds": llama.odds_of(choice) if pick else {}}
            with self.lock, self.path.open("a", encoding="utf-8") as f:
                self.answers[h] = row
                f.write(json.dumps(row, ensure_ascii=False) + "\n")
        return self.answers[h]["text"], self.answers[h]["odds"]

    def each(self, work, over: list, workers: int) -> list:
        free = list(range(workers))
        with ThreadPoolExecutor(workers, initializer=lambda: setattr(self.slots, "mine", free.pop())) as pool:
            return list(pool.map(work, over))


# ------------------------------------------------------------------ what is learnt from
def cases() -> list[dict]:
    out = []
    for name in ("practice", "fitting"):
        for c in map(json.loads, (CASES / f"{name}.jsonl").open(encoding="utf-8")):
            log = c["source"]["log"]
            out.append({**c, "set": c.get("set") or next((s for w, s in PLAYS.items() if w in log), "practice: other plays")})
    return out


def asked_of() -> str:
    """The reader's questions on a few practice cases, in one hash: the sums are fitted to these questions, and weigh no others
    (tools/sim/story_reader_1220_test.py holds the two together)."""
    asked = hashlib.sha256()

    def ask(system, user, schema=None, pick="", most=4):
        asked.update(json.dumps([system, user, schema, pick, most], sort_keys=True, ensure_ascii=False).encode("utf-8"))
        if not schema:                              # each claim told as happened and not in the record, so that every question is reached
            word = "happened" if "untold" in pick else "silent" if "silent" in pick else "yes"
            return word, {word: -0.1}
        said = {"words": " ".join(case["text"].split()[:8]), "who": "the player", "what": "a loaf", "from": "the player", "to": "Oda Fenn", "fact": "The player gave Oda Fenn a loaf.", "kind": "number"}
        n = lambda part: (schema["properties"].get(part) or {}).get("maxItems") or 0
        read = {"steps": ["it happened"] * n("steps"), "foes": ["fled"] * n("foes"), "claims": [{**said, "kind": k} for k in ("coin", "thing", *reader.ENDS, "deed")]}
        return json.dumps({"StoryRead": read, "StoryName": said}.get(schema["title"], {"passage": "p", "record": "r", "why": "w"})), {}
    for case in [c for c in cases() if c["set"].startswith("practice")][::40]:
        r = reader.Reader(case["text"], case["record"], case.get("speaker") or "", ask)
        for x in r.read():
            reader.look(r, x)
            asked.update(" ".join(sorted(reader.features(x))).encode("utf-8"))
    return asked.hexdigest()[:16]


def copies(every: list[dict]) -> list[set[int]]:
    """For each case, those that hold half of the same runs of four words, or more, counted by the shorter of the two."""
    said = [re.findall(r"[a-z0-9]+", c["text"].lower()) for c in every]
    runs = [{tuple(w[i:i + 4]) for i in range(max(1, len(w) - 3))} for w in said]
    where: dict[tuple, list[int]] = {}
    for i, mine in enumerate(runs):
        for r in mine:
            where.setdefault(r, []).append(i)
    shared = [Counter(j for r in mine for j in where[r]) for mine in runs]
    return [{j for j, n in some.items() if 2 * n >= min(len(runs[i]), len(runs[j]))} for i, some in enumerate(shared)]


def words(text: str) -> set[str]:
    return set(re.findall(r"[a-z]{3,}", text.lower()))


def label(case: dict, x: dict) -> int | None:
    """1: the claim the readers labelled; 0: on a true passage, so no claim at all; None: some other finding on a false one, nothing to learn from."""
    if case["label"] == "true":
        return 0
    if x["kind"] not in {case["kind"], *(case.get("also") or ())}:
        return None
    if x["what"] == "step":
        return 1
    if x["what"] == "foe":                          # the end the passage is of: the first reading's, or the likeliest of the three
        return 1 if x["f"]["first"] > 0 or x["lead"] and x["f"]["told"] > 0 else None
    told = " ".join(case["claim"])
    if x["what"] == "number":
        before, number, after = x["piece"].split("*", 2)
        bare = lambda s: " ".join(re.sub(r"[^\w\s'-]", " ", s).split()).lower()
        here = " ".join([number.lower(), *bare(after).split()[:2]])
        return 1 if f"{(bare(before).split() or [''])[-1]} {here}" in bare(told) or any(bare(s).startswith(here) for s in case["claim"]) else None
    mine = words(x["words"])
    return 1 if mine and len(mine & words(told)) / len(mine) >= 0.6 else None


def fit(rows: list[tuple[dict, int]], pull: float = PULL) -> dict:
    """A plain logistic sum over the answers, each answer first brought to one scale, held small (`pull`), found by Newton's steps, and given
    back as weights on the answers themselves."""
    import numpy as np
    keys = sorted({k for f, _ in rows for k in f})
    a = np.array([[f.get(k, 0.0) for k in keys] for f, _ in rows])
    mean, spread = a.mean(0), a.std(0)
    spread[spread == 0] = 1
    a, y = np.hstack([(a - mean) / spread, np.ones((len(rows), 1))]), np.array([y for _, y in rows], float)
    pull, w = np.diag([pull] * len(keys) + [0.0]), np.zeros(len(keys) + 1)
    loss = lambda w: np.logaddexp(0, a @ w).sum() - y @ (a @ w) + w @ pull @ w / 2
    for _ in range(100):
        p = 1 / (1 + np.exp(-(a @ w)))
        step, size = np.linalg.solve((a.T * (p * (1 - p))) @ a + pull + 1e-9 * np.eye(len(w)), a.T @ (p - y) + pull @ w), 1.0
        while loss(w - size * step) > loss(w) and size > 1e-6:
            size /= 2
        w = w - size * step
        if abs(size * step).max() < 1e-8:
            break
    w, base = w[:-1] / spread, w[-1]
    return {"base": round(float(base - (w * mean).sum()), 5), "weights": {k: round(float(v), 5) for k, v in zip(keys, w) if abs(v) > 1e-5}}


def groups_of(rows: list[tuple[dict, dict]], feats, name: str) -> dict:
    """The sum of each group of findings, and which way its finds go."""
    out: dict = {}
    for g in sorted(set(reader.GROUP.values())):
        mine = [(c, x) for c, x in rows if reader.GROUP[x["what"]] == g]
        learnt = [(feats(x), y) for c, x in mine if (y := label(c, x)) is not None]
        if len({y for _, y in learnt}) == 2:
            out[g] = {name: fit(learnt)}
            against = [(feats(x), int(c["verdict"] == "contradicts")) for c, x in mine if label(c, x) == 1]
            if g in VERDICTS and len({v for _, v in against}) == 2:
                out[g]["verdict"] = fit(against)
    return out


def looked(x: dict) -> dict:
    return {**reader.features(x), **x["look"]}


def doubtful(found: list[dict], sums: dict) -> list[dict]:
    """The findings of one passage that are looked at again, by these sums."""
    of = lambda x: reader.GROUP[x["what"]]
    likely = [{**x, "p": reader.weighed(sums[of(x)]["first"], reader.features(x))} for x in found if of(x) in sums]
    return reader.one_each([x for x in likely if x["p"] >= DOUBT])


def last(x: dict, sums: dict) -> dict | None:
    if not (mine := sums.get(reader.GROUP[x["what"]])):
        return None
    f = looked(x)
    against = "verdict" not in mine or reader.weighed(mine["verdict"], f) >= reader.AGAINST
    return {"verdict": "contradicts" if against else "unbacked", "p": reader.weighed(mine["last"], f), **{k: x[k] for k in ("kind", "what", "who", "thing", "words")}}


# ------------------------------------------------------------------ the score
def table(rows: list[tuple[dict, list[dict]]], bar) -> str:
    """`bar`: a number, or one for each batch."""
    over = lambda c, F: [f for f in F if f["p"] >= (bar[c["set"]] if isinstance(bar, dict) else bar)]
    false = [(c, over(c, F)) for c, F in rows if c["label"] == "false"]
    true = [bool(over(c, F)) for c, F in rows if c["label"] == "true"]
    part = lambda keep: (lambda hit: f"{sum(hit)}/{len(hit)} {sum(hit) / max(1, len(hit)):.0%}")([caught(c, F) for c, F in false if keep(c)])
    out = [f"all {part(lambda c: True)}", f"real {part(lambda c: c.get('made') == 'real')}"] + [f"{k} {part(lambda c, k=k: c['kind'] == k)}" for k in KINDS]
    out += [f"{v} {part(lambda c, v=v: c['verdict'] == v)}" for v in ("contradicts", "unbacked")]
    return "  ".join(out) + f"  | true flagged {sum(true)}/{len(true)} {sum(true) / max(1, len(true)):.1%}"


def bar_at(rows, share: float) -> float:
    top = sorted((max((f["p"] for f in F), default=0.0) for c, F in rows if c["label"] == "true"), reverse=True)
    return top[int(share * len(top))] + 1e-6


def bar_of(rows) -> float:
    """The lowest hundredth that keeps to BAR."""
    need = max(bar_at(some, share) for s, share in BAR.items() if (some := [r for r in rows if r[0]["set"].startswith(s)]))
    return math.ceil(need * 100) / 100


def report(scored: list, sets: list[str]) -> float:
    bar = bar_of(scored)
    print(f"\nbar {bar:.2f}, each batch scored by sums fitted without it")
    for name, keep in (("every batch", lambda s: True), ("practice", lambda s: s.startswith("practice")), ("the fitting batches", lambda s: not s.startswith("practice")), *((s, lambda t, s=s: t == s) for s in sets)):
        if rows := [(c, F) for c, F in scored if keep(c["set"])]:
            print(f"  {name:26s} {table(rows, bar)}")
    others = {s: bar_of([(c, F) for c, F in scored if c["set"] != s]) for s in sets}
    print(f"  {'...bar from the others':26s} {table(scored, others)}", flush=True)
    return bar


# ------------------------------------------------------------------ (f1227) what the player is told to carry
def holding_asked() -> str:
    """The questions of that reading on a few of its cases, in one hash."""
    asked = hashlib.sha256()

    def ask(system, user, schema=None, pick="", most=4):
        asked.update(json.dumps([system, user, schema, pick, most], sort_keys=True, ensure_ascii=False).encode("utf-8"))
        if not schema:
            return "yes", {"yes": -0.1}
        return json.dumps({"things": [{"words": " ".join(case["text"].split()[:8]), "what": "a loaf"}]} if schema["title"] == "StoryHas" else {"told": "t", "nearest": "0", "so": "s"}), {}
    for case in holding_cases()[::40]:
        for x in reader.holdings(case["text"], case["record"], case["speaker"], ask):
            asked.update(" ".join(sorted(x["f"])).encode("utf-8"))
    return asked.hexdigest()[:16]


def holding_cases() -> list[dict]:
    return [json.loads(line) for line in (CASES / "holding.jsonl").open(encoding="utf-8")]


def holding_read(case: dict, ask) -> list[dict]:
    try:
        return reader.holdings(case["text"], case["record"], case["speaker"], ask)
    except reader.Unread:                           # in play it is counted as not read: nothing is found in it
        return []


def holding_label(case: dict, x: dict) -> int | None:
    if case["label"] == "true":
        return 0
    mine = words(f"{x['words']} {x['thing']}")
    return 1 if any(words(x["thing"]) - {"the", "your"} & words(t) and len(mine & words(t)) >= 0.5 * min(len(mine), len(words(t)) or 1) for t in case["things"]) else None


def holding_table(rows: list[tuple[dict, list[dict]]], sums, bar: float) -> str:
    over = lambda c, F: [x for x in F if reader.weighed(sums(c), x["f"]) >= bar]
    hit = [any(holding_label(c, x) for x in over(c, F)) for c, F in rows if c["label"] == "false"]
    wrong = [c["id"] for c, F in rows if c["label"] == "true" and over(c, F)]
    true = sum(c["label"] == "true" for c, _ in rows)
    missed = [c["id"] for c, F in rows if c["label"] == "false" and not any(holding_label(c, x) for x in over(c, F))]
    return f"caught {sum(hit)}/{len(hit)} {sum(hit) / max(1, len(hit)):.0%}  true flagged {len(wrong)}/{true} {len(wrong) / max(1, true):.1%}   missed {' '.join(missed)}   flagged {' '.join(wrong)}"


def holding_bar(false: list[float], true: list[float]) -> float:
    """The bar where what is caught is best worth what is wrongly flagged, a wrong flag being as dear as five catches, share for share; of
    bars that do as well, the middle one, so that no single case sets it."""
    worth = {b: sum(p * 100 >= b for p in false) / len(false) - 5 * sum(p * 100 >= b for p in true) / len(true) for b in range(50, 100)}
    best = [b for b in worth if worth[b] > max(worth.values()) - 1e-9]
    return best[len(best) // 2] / 100


def holding(a) -> None:
    kept, every = Kept(a.answers, os.environ.get("DND_LLAMA_URL", "http://127.0.0.1:18990")), holding_cases()
    rows = list(zip(every, kept.each(lambda c: holding_read(c, kept.ask), every, a.workers)))
    learn, check = ([r for r in rows if r[0]["set"] == s] for s in ("learn", "check"))
    taught = lambda some: fit([(x["f"], y) for c, F in some for x in F if (y := holding_label(c, x)) is not None], 1.0)      # held less: at PULL every clear find lay within a hair of the bar
    folds, near = 6, copies([c for c, _ in learn])
    # a fold's cases, and the near copies of them, teach nothing of the sum that scores them
    by = [taught([r for i, r in enumerate(learn) if not any(j % folds == k for j in near[i])]) for k in range(folds)]
    where = {c["id"]: by[i % folds] for i, (c, _) in enumerate(learn)}
    top = lambda c, F: max((reader.weighed(where[c["id"]], x["f"]) for x in F if c["label"] == "true" or holding_label(c, x)), default=0.0)
    bar = holding_bar(*([top(c, F) for c, F in learn if c["label"] == label] for label in ("false", "true")))
    print(f"bar {bar:.2f}, set on the learn cases alone")
    print("  learn, by sums fitted without them ", holding_table(learn, lambda c: where[c["id"]], bar))
    sums = taught(learn)
    print("  check, which nothing was fitted on ", holding_table(check, lambda c: sums, bar))
    if a.keep:
        a.keep.write_text(json.dumps([{"case": c["id"], "label": c["label"], "finds": [{**x, "p": round(reader.weighed(sums, x["f"]), 3)} for x in F]} for c, F in rows], ensure_ascii=False, indent=1), encoding="utf-8")
    if a.write:
        out = json.loads(reader.WEIGHTS.read_text(encoding="utf-8"))
        out["holding"] = {"asked": holding_asked(), "cases": len(learn), "bar": bar, **sums}
        reader.WEIGHTS.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
        print("written:", reader.WEIGHTS)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--answers", type=Path, required=True)
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--sets", default="", help="only the batches whose names begin with these, by comma")
    ap.add_argument("--keep", type=Path, help="write each case's finds, and the findings looked at again with their answers, here, to study")
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--holding", action="store_true", help="the things a passage has the player carry, on their own cases")
    a = ap.parse_args()
    if a.holding:
        return holding(a)
    every = [c for c in cases() if not a.sets or c["set"].startswith(tuple(a.sets.split(",")))]
    sets, kept, t = sorted({c["set"] for c in every}), Kept(a.answers, os.environ.get("DND_LLAMA_URL", "http://127.0.0.1:18990")), time.time()
    of = lambda c: reader.Reader(c["text"], c["record"], c.get("speaker") or "", kept.ask)

    def read(c: dict) -> list[dict]:
        try:
            return of(c).read()
        except reader.Unread:
            print("not read, cut off:", c["id"])
            return []
    found: list[list[dict]] = []
    for s in sets:
        found += kept.each(read, [c for c in every if c["set"] == s], a.workers)
        print(f"{s}: read, {time.time() - t:.0f} s, {sum(map(len, found))} findings so far", flush=True)
    every = [c for s in sets for c in every if c["set"] == s]
    for i, F in enumerate(found):
        ends = [x["f"]["told"] + x["f"]["many"] for x in F if x["what"] == "foe"]
        for j, x in enumerate(F):
            x["at"], x["lead"] = (i, j), x["what"] == "foe" and x["f"]["told"] + x["f"]["many"] == max(ends)
    rows = [(c, x) for c, F in zip(every, found) for x in F]
    # A batch is kept out of everything that scores it: the first sums, the choice of what those looked at again taught, and the last sums.
    near = {s: set().union(*(js for c, js in zip(every, copies(every)) if c["set"] == s)) for s in sets}      # its own cases among them
    shut = {s: {every[j]["id"] for j in js} for s, js in near.items()}
    without = lambda s: (lambda c: c["id"] not in shut[s]) if s else (lambda c: True)
    folds = {}
    for s in [*sets, ""]:
        sums = groups_of([(c, x) for c, x in rows if without(s)(c)], reader.features, "first")
        folds[s] = (sums, [doubtful(F, sums) for F in found])
    again = sorted({x["at"]: (i, x) for _, picked in folds.values() for i, F in enumerate(picked) for x in F}.items())
    looks = dict(zip([at for at, _ in again], kept.each(lambda one: reader.look(of(every[one[1][0]]), one[1][1]), again, a.workers)))
    print(f"looked again at {len(folds[''][1]) and sum(map(len, folds[''][1]))} findings, {len(again)} over all folds, {time.time() - t:.0f} s", flush=True)
    for _, picked in folds.values():
        for F in picked:
            for x in F:
                x["look"] = looks[x["at"]]
    scored = []
    for s in sets:
        picked = folds[s][1]
        ends = groups_of([(c, x) for c, F in zip(every, picked) if without(s)(c) for x in F], looked, "last")
        scored += [(c, [f for x in F if (f := last(x, ends))]) for c, F in zip(every, picked) if c["set"] == s]
    for share in (0.005, 0.01, 0.015, 0.02):
        print(f"{share:.1%}: {table(scored, bar_at(scored, share))}")
    bar = report(scored, sets)
    if a.keep:
        a.keep.write_text(json.dumps([{"case": c["id"], "set": c["set"], "finds": F, "looked_at": G} for (c, F), G in zip(scored, folds[""][1])], ensure_ascii=False), encoding="utf-8")
    if a.write:
        sums, ends = folds[""][0], groups_of([(c, x) for c, F in zip(every, folds[""][1]) for x in F], looked, "last")
        out = {"about": "Written by tools/story_check_fit.py, never by hand.", "asked": asked_of(), "cases": len(every), "doubt": DOUBT, "bar": bar,
               "groups": {g: {**sums[g], **ends[g]} for g in sums if g in ends}}
        if had := (reader.fitted() or {}).get("holding"):
            out["holding"] = had                    # (f1227) fitted apart from these
        reader.WEIGHTS.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
        print("written:", reader.WEIGHTS)


if __name__ == "__main__":
    main()
