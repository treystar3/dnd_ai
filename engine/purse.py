"""(f797) Money the prose claims and the engine never moved (data/rules/purse.yaml; docs/design/37_prose_the_engine_backs.md, A).

claimed() reads a passage for coin coming to the player ('gain') or leaving them ('spend'), said to them. found() gives the reason to
send a narrator's passage back when it claims coin moving in a line in which no coin moved at all (the scene reports how far the purse
moved: use(), as phantoms.use; a line in which coin moved either way is the engine's to tell, and not read). without() drops the
clauses of a ruling's own words that claim coin, since a ruling moves none. gift_taken() says whether someone takes coin handed to
them for nothing, before any of it moves. Pure apart from the scene's function: nothing here writes."""
from __future__ import annotations

import re
from pathlib import Path
from typing import Callable

from core import yamlio

P = yamlio.safe_load((Path(__file__).resolve().parent.parent / "data" / "rules" / "purse.yaml").read_text(encoding="utf-8"))
_COIN = P["coin"].replace("{amount}", P["amounts"])
_GAIN = [re.compile(p.replace("{coin}", _COIN), re.I) for p in P.get("gain") or ()]
_SPEND = [re.compile(p.replace("{coin}", _COIN), re.I) for p in P.get("spend") or ()]
_CLAUSE = re.compile(r"(?<!\bMr\.)(?<!\bMrs\.)(?<!\bMs\.)(?<!\bDr\.)(?<!\bSt\.)(?<=[.!?;])\s+|,\s+(?:and\s+)?|\s+and\s+")   # a sentence's parts

_moved: Callable[[], int | None] | None = None


def use(moved: Callable[[], int | None] | None) -> None:
    """The scene's function: how far the acting character's purse moved in the input under way (copper, + gained), None outside one."""
    global _moved
    _moved = moved


def _claim(part: str) -> str:
    if any(p.search(part) for p in _GAIN):
        return "gain"
    if any(p.search(part) for p in _SPEND):
        return "spend"
    return ""


def claimed(text: str) -> str:
    """'gain' when the passage tells coin coming to the player, 'spend' when it tells coin leaving them, '' when neither."""
    for sentence in re.split(r"(?<=[.!?;])\s+", text or ""):
        kind = _claim(sentence)
        if kind:
            return kind
    return ""


def found(task: str, text: str) -> str:
    """The reason a narrator's passage is sent back for coin told moving in a line in which none moved, or ''."""
    from engine import hygiene
    if task not in hygiene.NARRATOR or _moved is None:
        return ""
    moved = None
    from engine import crashlog
    with crashlog.carried("the purse check, reading how far the purse moved this line"):
        moved = _moved()
    if moved is None or moved != 0:
        return ""
    kind = claimed(text)
    return P["reasons"][kind] if kind else ""


def without(text: str) -> str:
    """A ruling's own words, less every clause that claims coin moving: a ruling moves none (engine/act.py). A sentence that holds such
    a clause keeps its other clauses; one that is nothing but the claim goes."""
    out = []
    for sentence in re.split(r"(?<!\bMr\.)(?<!\bMrs\.)(?<!\bMs\.)(?<!\bDr\.)(?<!\bSt\.)(?<=[.!?;])\s+", (text or "").strip()):
        if not sentence or not _claim(sentence):
            out.append(sentence)
            continue
        parts = [p for p in _CLAUSE.split(sentence) if p and p.strip()]
        kept = [p.strip().rstrip(".;!?") for p in parts if not _claim(p)]
        if kept:
            out.append(", ".join(kept) + ".")
    joined = " ".join(s for s in out if s).rstrip()
    joined = joined[:-1] + "." if joined.endswith(";") else joined
    joined = re.sub(r"([.!?]\s+)([a-z])", lambda m: m.group(1) + m.group(2).upper(), joined)   # a sentence begins with a capital
    return joined[:1].upper() + joined[1:]


def gift_taken(trust: float, traits) -> bool:
    """Whether someone takes coin handed to them for nothing: their trust in the giver and what their traits make of coin (the bribe's
    weights, checks.yaml), against purse.yaml's refuse_below."""
    from engine import checks
    weights = (checks.RULES.get("bribe") or {}).get("traits") or {}
    return trust + sum(weights.get(t, 0) for t in (traits or ())) >= float((P.get("gift") or {}).get("refuse_below", 0))


def problems(D: dict | None = None) -> list[str]:
    """(engine/data_check.py) purse.yaml: every pattern compiles with the coin filled in, both kinds have a reason, and the gift rule is
    whole."""
    D = P if D is None else D
    out = []
    coin = str(D.get("coin") or "").replace("{amount}", str(D.get("amounts") or ""))
    for kind in ("gain", "spend"):
        if not D.get(kind):
            out.append(f"purse.yaml: no {kind} patterns")
        for p in D.get(kind) or ():
            try:
                re.compile(str(p).replace("{coin}", coin))
            except re.error as e:
                out.append(f"purse.yaml {kind}: '{p}' is no pattern ({e})")
        if not (D.get("reasons") or {}).get(kind):
            out.append(f"purse.yaml reasons: none for {kind}")
    if not isinstance((D.get("gift") or {}).get("refuse_below"), (int, float)):
        out.append("purse.yaml gift: needs refuse_below (a number)")
    return out
