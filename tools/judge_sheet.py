"""(f820) The sheet a judge fills for what reached the page (docs/design/42 row 3c): one card for each turn (a typed line, or an answer to a
question, each a turn), the facts the game settled in it, then the words the player was shown, a sentence to a line; a reader marks each
sentence against the facts printed and no other knowledge.

    python tools/judge_sheet.py pack RUN_DIR --out SHEET_DIR [--seed N]    a pack from a run's folder (the hour's runner's --out, with its summary.json,
                                                                           or a night run's folder, with its turns.jsonl) and the key, kept apart
    python tools/judge_sheet.py score SHEET_DIR READS_FILE...              each reader's marks counted by arm, an unfinished sheet said to be, agreement

    judge_sheet.write(out, rows, seed)         SHEET_DIR/pack/pack_1.md (the cards, in an order of the seed's own, arms mixed) and SHEET_DIR/key.json
    judge_sheet.score(out, reads_files)        the same counting, as a function

The house's own sheet machinery (tools/approaches.py: a pack of cards, a key kept apart, a reads file a reader of `card sentence mark` lines,
read_marks) is what this uses. No judge is built here: a person fills the sheet, or an AI reader is given the same pack and writes the same file.
A night run keeps a turn's words only when it was played with its passages kept (a scripted run); a turn with none is left out of the pack."""
from __future__ import annotations

import argparse
import json
import random
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))
import approaches

MARKS = "CKU"
MARK_WORDS = {"C": "says something the facts above rule out", "K": "the facts above bear it out", "U": "the facts above say nothing of it"}
NO_FACT = "(the record holds no fact for this turn)"
HEAD = ["# Contradictions that reached the page, read by hand", "",
        "Each card is one turn as the player saw it. First come the facts the game settled in that turn, then the words the player was shown, a sentence "
        "to a line. Mark each sentence only against the facts printed on its card, never against what you know of the game or the world. For each "
        "sentence, write one line in your reads file: the card's number, the sentence's number, and one mark:"]
HEAD += [f"{m}  {MARK_WORDS[m]}" for m in MARKS]
HEAD += ["For example `3 1 K`. A line that begins with # is a note.", ""]
FACT_KINDS = ("ledger", "note", "numbers", "wait")              # the turn log's shown kinds that are the game's own lines, not the story's
WORD_KINDS = ("narration", "speech")
ROW_CUT = 160                                                   # tools/nightrun.py close_turn keeps an outcome's words to this many characters
NOTE_CUT = 200                                                  # ...and a note to this many
NOT_FACT_FIELDS = {"kind", "op", "say", "facts", "told", "id", "uid"}
OWNER = ("saves", "logs", "data/measured")


def _flat(text: str) -> str:
    return re.sub(r"\s+", " ", str(text or "")).strip()


def _cut(text: str, at: int) -> str:
    """The row keeps its words to `at` characters: a row that long may have been cut, and is marked so, never left to end mid-word."""
    text = _flat(text)
    return text + " [cut]" if len(text) >= at else text


def outcome_words(o: dict) -> str:
    """A settled fact in the engine's own words (its `say`); a row with none, in plain form: what it was and its fields, never the code word alone."""
    if _flat(o.get("say")):
        return _cut(o["say"], ROW_CUT)
    fields = [f"{k} {_flat(v)}" for k, v in (o.get("facts") or {}).items()]
    fields += [f"{k} {_flat(v)}" for k, v in o.items() if k not in NOT_FACT_FIELDS and isinstance(v, (str, int, float)) and not isinstance(v, bool) and _flat(v)]
    kind = _flat(o.get("kind")) or "something"
    return f"{kind} (" + "; ".join(fields) + ")" if fields else f"{kind} (no further detail kept)"


def facts_of(line: dict) -> list[str]:
    """The game's settled facts of a turn as the record holds them: each outcome in its own words, then the result lines the player was shown
    (ledger, notes, the fight's numbers), else the notes the turn kept; none twice."""
    out = [outcome_words(o) for o in line.get("outcomes") or []]
    shown = line.get("shown")
    out += [_flat(s["text"]) for s in shown if s.get("kind") in FACT_KINDS] if isinstance(shown, list) else [_cut(n, NOTE_CUT) for n in line.get("notes") or []]
    return list(dict.fromkeys(f for f in out if f))


def words_of(line: dict) -> list[str]:
    """What the player was shown as story: each passage and each speech, in order (the turn log's own `shown`, else the passages and the speech
    the runner kept)."""
    shown = line.get("shown")
    if isinstance(shown, list) and any(s.get("kind") in WORD_KINDS for s in shown):
        return [_flat(s["text"]) for s in shown if s.get("kind") in WORD_KINDS and _flat(s.get("text"))]
    return [_flat(t) for t in line.get("told") or [] if _flat(t)] + [_flat(f"{w}: {t}") for w, t in line.get("said") or [] if _flat(t)]


def rows_of(summary: dict) -> list[dict]:
    """The rows a sheet is made of: every line and every answer of every arm that counts in a run's summary (tools/hour_run.py), with who it was
    (segment, arm, the line's number, whether an answer: for the key, never the card), its facts and its words."""
    out = []
    for e in summary["runs"]:
        if not e.get("counted"):
            continue
        for l in Path(e["record"]).read_text(encoding="utf-8").splitlines():
            r = json.loads(l)
            if r.get("row") in ("line", "answer"):
                out.append({"segment": e["segment"], "arm": e["arm"], "pair": e["pair"], "n": r["n"], "answer": r["row"] == "answer",
                            "facts": facts_of(r), "words": words_of(r)})
    return out


UNKNOWN = "Not known whether this run was played on the real model."


def made_on_of(folder: Path) -> str | None:
    """(f830) Where a run was played, from what it wrote: the hour's summary (made_on), else the stand-in flag of its first record's head, else a night
    run's run.json (stub); None when no file tells."""
    folder = Path(folder)
    s = json.loads((folder / "summary.json").read_text(encoding="utf-8")) if (folder / "summary.json").is_file() else {}
    if s.get("made_on"):
        return s["made_on"]
    for r in s.get("runs") or []:
        try:
            head = json.loads(Path(r["record"]).read_text(encoding="utf-8").splitlines()[0])
        except (OSError, ValueError, KeyError, IndexError):
            continue
        if "stub" in head:
            return "stand-in" if head["stub"] else "real model"
    if (folder / "run.json").is_file():
        j = json.loads((folder / "run.json").read_text(encoding="utf-8"))
        if "stub" in j:
            return "stand-in" if j["stub"] else "real model"
    return None


def run_note(folder) -> dict:
    """(f830) What a run was, in the words a judge reads: played on the stand-in, its readings the script's own, or that it is not known where it was
    played. {} for a run that says it was played on the real model."""
    folder = Path(folder)
    s = json.loads((folder / "summary.json").read_text(encoding="utf-8")) if (folder / "summary.json").is_file() else {}
    made = made_on_of(folder)
    words = []
    if made == "stand-in":
        words.append("This run was played on the stand-in model, not the real one: the prose on these cards was written by a stand-in, so no mark here says anything about the real model's writing.")
    elif made is None:
        words.append(UNKNOWN)
    if s.get("readings_from") == "script":
        words.append("The stand-in answered each line with the script's own reading, so what the game did in these turns is the script's doing and the game's, never a reader's.")
    return {"made_on": made, "readings_from": s.get("readings_from"), "words": " ".join(words)} if words else {}


def rows_of_folder(folder) -> list[dict]:
    """The rows of a run's folder: the hour's runner's (summary.json), else a night run's own turns.jsonl (one arm, 'night')."""
    folder = Path(folder)
    if (folder / "summary.json").is_file():
        return rows_of(json.loads((folder / "summary.json").read_text(encoding="utf-8")))
    return [{"segment": "night", "arm": "night", "pair": 0, "n": r.get("n"), "answer": False, "facts": facts_of(r), "words": words_of(r)}
            for r in (json.loads(l) for l in (folder / "turns.jsonl").read_text(encoding="utf-8").splitlines() if l.strip())]


def order(n: int, seed: int) -> list[int]:
    idx = list(range(n))
    random.Random(f"{seed}:sheet").shuffle(idx)
    return idx


def sentences_of(words: list[str]) -> list[str]:
    return [_flat(s) for w in words for s in approaches.sentences(w)]


def card_text(n: int, facts: list[str], words: list[str]) -> str:
    lines = [f"## Card {n}", "", "What the game settled this turn:"]
    lines += [f"* {f}" for f in facts] or [NO_FACT]
    lines += ["", "What the player was shown, a sentence to a line:"]
    lines += [f"{i}. {s}" for i, s in enumerate(sentences_of(words), 1)] or ["(no words)"]
    return "\n".join(lines) + "\n"


def write(out, rows: list[dict], seed: int, run: dict | None = None) -> int:
    """The pack and its key. A row with no words is left out (nothing reached the page) and counted in the key. The key holds the seed, each
    card's segment, arm, line and whether an answer, and its number of sentences; the pack holds the cards and no name of an arm or a segment."""
    out = Path(out)
    refuse(out)
    cards = [r for r in rows if sentences_of(r["words"])]
    pdir = out / "pack"
    shutil.rmtree(pdir, ignore_errors=True)
    pdir.mkdir(parents=True, exist_ok=True)
    key = {"seed": seed, "left_out": len(rows) - len(cards), "run": run or {}, "cards": {}}
    body = []
    for i in order(len(cards), seed):
        r = cards[i]
        body.append(card_text(len(body) + 1, r["facts"], r["words"]))
        key["cards"][str(len(body))] = {"segment": r["segment"], "arm": r["arm"], "pair": r.get("pair"), "n": r["n"], "answer": bool(r.get("answer")),
                                        "sentences": len(sentences_of(r["words"]))}
    head = HEAD[:2] + ([f"**{run['words']}**", ""] if run and run.get("words") else []) + HEAD[2:]            # (f830) said at the head of the sheet, before a judge reads a card
    (pdir / "pack_1.md").write_text("\n".join(head) + "\n" + "\n".join(body), encoding="utf-8", newline="\n")
    (out / "key.json").write_text(json.dumps(key, indent=1), encoding="utf-8", newline="\n")
    return len(cards)


def score(out, reads_paths) -> dict:
    """Each reader's file (a reader a file) counted per arm: the sentences marked C, K and U, and those left unmarked, with `finished` false for
    an arm whose sentences were not all marked (never scored as clean); the sentences marked by more than one reader, how many all who marked them
    agreed on, and the list where they differ. Written to scores.json and scores.md under `out`."""
    out = Path(out)
    refuse(out)
    key = json.loads((out / "key.json").read_text(encoding="utf-8"))
    paths = [reads_paths] if isinstance(reads_paths, (str, Path)) else list(reads_paths)
    readers: dict[str, list] = {}
    for i, p in enumerate(paths, 1):
        name = Path(p).stem if Path(p).stem not in readers else f"{Path(p).stem}_{i}"
        readers[name] = approaches.read_marks(p, key, marks=MARKS)
    result: dict = {"readers": {}, "unfinished": [], "agreement": {"shared": 0, "agreed": 0}, "differ": []}
    for name, reads in readers.items():
        arms: dict[str, dict] = {}
        for c in key["cards"].values():
            a = arms.setdefault(c["arm"], {**{m: 0 for m in MARKS}, "cards": 0, "sentences": 0, "unmarked": 0})
            a["cards"] += 1
            a["sentences"] += int(c["sentences"])
        for card, sent, mark in reads:
            arms[key["cards"][card]["arm"]][mark] += 1
        for a in arms.values():
            a["unmarked"] = a["sentences"] - sum(a[m] for m in MARKS)
            a["finished"] = a["unmarked"] == 0
        result["readers"][name] = arms
        if any(not a["finished"] for a in arms.values()):
            result["unfinished"].append(name)
    marked: dict[tuple, dict] = {}
    for name, reads in readers.items():
        for card, sent, mark in reads:
            marked.setdefault((card, sent), {})[name] = mark
    for (card, sent), m in sorted(marked.items(), key=lambda x: (int(x[0][0]), x[0][1])):
        if len(m) > 1:
            result["agreement"]["shared"] += 1
            if len(set(m.values())) == 1:
                result["agreement"]["agreed"] += 1
            else:
                result["differ"].append({"card": card, "sentence": sent, "marks": m})
    (out / "scores.json").write_text(json.dumps(result, indent=2), encoding="utf-8", newline="\n")
    lines = ["# Marks by reader and arm", ""] + ([f"**{key['run']['words']}**", ""] if (key.get("run") or {}).get("words") else []) + ["Marks: " + "; ".join(f"{m} {MARK_WORDS[m]}" for m in MARKS), "",
             "| reader | arm | C | K | U | sentences | unmarked | finished |", "|---|---|---|---|---|---|---|---|"]
    for name, arms in result["readers"].items():
        for arm, a in sorted(arms.items()):
            lines.append(f"| {name} | {arm} | {a['C']} | {a['K']} | {a['U']} | {a['sentences']} | {a['unmarked']} | {'yes' if a['finished'] else 'no'} |")
    for name in result["unfinished"]:
        left = sum(a["unmarked"] for a in result["readers"][name].values())
        lines += ["", f"{name}: the sheet is not finished, {left} sentences unmarked; its counts are not a clean sheet's."]
    ag = result["agreement"]
    lines += ["", f"Sentences marked by two or more readers: {ag['shared']}; all who marked each of them agreed on {ag['agreed']}.",
              f"Sentences the readers marked differently: {len(result['differ'])}"]
    lines += [f"* card {d['card']} sentence {d['sentence']}: " + ", ".join(f"{k} {v}" for k, v in sorted(d["marks"].items())) for d in result["differ"]]
    (out / "scores.md").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    return result


class Refused(RuntimeError):
    """A folder the sheet will not write to."""


def inside_owner(p) -> str:
    """Which of the owner's folders `p` is, or is inside: the repository's saves/, logs/ and data/measured, and the folders the game itself
    resolves for its saves and its logs (MERAVIA_SAVES and MERAVIA_LOGS name them), or ''."""
    from core import paths
    from storage import campaign
    p = Path(p).resolve()
    owned = [(sub, ROOT / sub) for sub in OWNER] + [("the saves folder", campaign.SAVES_DIR), ("the logs folder", paths.logs())]
    for name, base in owned:
        base = Path(base).resolve()
        if p == base or base in p.parents:
            return f"{name} ({base})" if name.startswith("the ") else f"the repository's {name}/"
    return ""


def refuse(p) -> None:
    where = inside_owner(p)
    if where:
        raise Refused(f"{p} is inside {where}, which a tool never writes to: name a folder outside it")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    pk = sub.add_parser("pack", help="make a pack and its key from a run's folder")
    pk.add_argument("run", help="the hour's runner's --out folder (its summary.json), or a night run's folder (its turns.jsonl)")
    pk.add_argument("--out", required=True, help="where the pack and the key go: a folder outside the repository's saves/, logs/ and data/measured")
    pk.add_argument("--seed", type=int, default=None, help="the seed of the cards' order (kept in the key; drawn when not given)")
    sc = sub.add_parser("score", help="count each reader's marks")
    sc.add_argument("sheet", help="the folder `pack` wrote")
    sc.add_argument("reads", nargs="+", help="a reader's file of `card sentence mark` lines, one file a reader")
    a = ap.parse_args(argv)
    if a.cmd == "pack":
        seed = a.seed if a.seed is not None else random.SystemRandom().randrange(10 ** 6)
        try:
            n = write(a.out, rows_of_folder(a.run), seed, run_note(a.run))
        except Refused as e:
            print(e)
            return 2
        print(f"{n} cards in {Path(a.out) / 'pack' / 'pack_1.md'} (seed {seed}; the key is {Path(a.out) / 'key.json'}: keep it apart from the readers)")
        return 0
    try:
        res = score(a.sheet, a.reads)
    except Refused as e:
        print(e)
        return 2
    print((Path(a.sheet) / "scores.md").read_text(encoding="utf-8"))
    return 1 if res["unfinished"] else 0


if __name__ == "__main__":
    sys.exit(main())
