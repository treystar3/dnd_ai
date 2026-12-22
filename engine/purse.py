"""(f797) Money the prose claims and the engine never moved (data/rules/purse.yaml; docs/design/37_prose_the_engine_backs.md, A).

claimed() reads a passage for coin coming to the player ('gain') or leaving them ('spend'), said to them. found() gives the reason to
send a narrator's passage back when it claims coin moving in a line in which no coin moved at all (the scene reports what came and
what left, from the input's rows of the record since f806: use(), as phantoms.use; a line in which coin moved either way is the
engine's to tell, and not read). without() drops the clauses of a ruling's own words that claim coin, since a ruling moves none.
gift_taken() says whether someone takes coin handed to them for nothing, before any of it moves. (f802) move() is the one way coin moves, and writes the turn's row for it; the rest here
writes nothing."""
from __future__ import annotations

import contextvars
import functools
import re
from pathlib import Path
from typing import Callable

from core import yamlio

P = yamlio.safe_load((Path(__file__).resolve().parent.parent / "data" / "rules" / "purse.yaml").read_text(encoding="utf-8"))
_COIN = P["coin"].replace("{amount}", P["amounts"])
_GAIN = [re.compile(p.replace("{coin}", _COIN), re.I) for p in P.get("gain") or ()]
_SPEND = [re.compile(p.replace("{coin}", _COIN), re.I) for p in P.get("spend") or ()]
_CLAUSE = re.compile(r"(?<!\bMr\.)(?<!\bMrs\.)(?<!\bMs\.)(?<!\bDr\.)(?<!\bSt\.)(?<=[.!?;])\s+|,\s+(?:and\s+)?|\s+and\s+")   # a sentence's parts

_moved: Callable[[], tuple[int, int] | None] | None = None
_held = contextvars.ContextVar("prepared_purse", default=None)


def use(moved: Callable[[], tuple[int, int] | None] | None) -> None:
    """The scene's function: what came to the acting character's purse and what left it in the input under way (copper), None
    outside one."""
    global _moved
    _moved = moved


def reading() -> tuple[int, int] | None:
    """(f806) What came and what left so far in the input under way, None outside one: taken where a call is reached, so a call asked
    outside its operation (engine/asked.py) is read against the coin its operation moved, not the rows its stand-down took back."""
    from engine import actor
    prepared = _held.get()
    if prepared is not None and prepared[0] is actor.current():
        return prepared[1]
    if _moved is None:
        return None
    from engine import crashlog
    with crashlog.carried("the purse check, reading what came and went this line"):
        return _moved()
    return None


def held(seen: tuple[int, int] | None, fn):
    """(f806) fn() made with the purse read as `seen` (reading() where its call was reached), and put back as it returns."""
    from engine import actor
    token = _held.set((actor.current(), seen))
    try:
        return fn()
    finally:
        _held.reset(token)


def _claim(part: str) -> str:
    if any(p.search(part) for p in _GAIN):
        return "gain"
    if any(p.search(part) for p in _SPEND):
        return "spend"
    return ""


def flows(rows) -> tuple[int, int]:
    """(f806) What came and what left by the rows of the turn's record, in copper, each by its row's kind for its reason: a row with
    no reason of purse.yaml's or no amount is no coin."""
    came = went = 0
    for r in rows:
        kinds = (P.get("whys") or {}).get(r.get("why")) or {}
        amount = int(r.get("amount") or 0)
        came += amount if amount and r.get("kind") == kinds.get("in") else 0
        went += amount if amount and r.get("kind") == kinds.get("out") else 0
    return came, went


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
    if task not in hygiene.NARRATOR:
        return ""
    moved = reading()
    if moved is None or any(moved):                # (f806) coin that moved either way, read from the rows: the engine's to tell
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


RESERVED = {"kind", "amount", "why", "say", "facts", "op", "told", "of", "shown"}     # the row's own keys: never a caller's field


def move(character, amount: int, why: str, *, say: str | None = None, who: str = "", facts: dict | None = None, upto: bool = False,
         line: str = "", own_receipt: bool = False, **fields) -> int:
    """(f802) The one way coin moves: `amount` copper into the character's purse (less than 0: out of it), for a reason of purse.yaml's
    whys, and one row of the turn's record of the kind that reason names, saying whose purse it was, with `say` (what the narrator and
    a person answering are told: by default purse.yaml's words for the direction, filled with `who`, the other party; '' tells nobody,
    for coin an event already tells) and the caller's own fields. A deal settled at no coin (0, with words) is still a row. Never below
    zero: refused, nothing moved and the refusal written to the fault log (a cost is checked before it is moved), unless `upto`, which
    takes what there is. (f1001) `line`: the engine's receipt for it, held ahead of the prose (engine/results.py). Returns the amount
    moved."""
    from engine import ledger, operation, results
    kinds = (P.get("whys") or {}).get(why)
    if not kinds:
        raise ValueError(f"no such reason for coin to move: {why}")
    clash = set(fields) & RESERVED
    if clash:
        raise ValueError(f"a coin's row keeps these itself: {sorted(clash)}")
    amount = int(amount)
    if amount < 0 and character.coins + amount < 0:
        if not upto:
            from engine import crashlog
            crashlog.record(ValueError(f"{-amount} copper asked of a purse of {character.coins} for {why}"), "purse.move refused")
            return 0
        amount = -character.coins
    way = "in" if amount > 0 else "out" if amount < 0 else ("out" if "out" in kinds else "in")
    kind = kinds.get(way)
    if not kind:
        raise ValueError(f"coin does not move {way} for {why}")
    if say is None:
        words = (P.get("say") or {}).get(way, "")
        from engine import money
        say = words.format(amount=money.words(abs(amount)), why=why, who=f" ({who})" if who else "") if words else ""
    if amount == 0 and not say:
        return 0
    row = {k: v for k, v in fields.items() if v not in (None, "")}
    if say:
        row["say"] = say
    write = functools.partial(results.result, line=line) if line else ledger.add
    payment = write(kind, facts, amount=abs(amount), why=why, of=getattr(character, "id", ""), **row)   # the row first: a refused one moves nothing
    if own_receipt and (op := operation.current()) is not None:
        op.reported_rows.add(id(payment))        # (c272) This action prints the specific payment if it commits.
    character.coins += amount
    return amount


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
    from engine import ledger
    for why, kinds in (D.get("whys") or {}).items():         # (f802) each reason moves coin one way or both, into a row of a known kind
        if not isinstance(kinds, dict) or not kinds or set(kinds) - {"in", "out"}:
            out.append(f"purse.yaml whys.{why}: needs in, out or both")
            continue
        for way, kind in kinds.items():
            if kind not in ledger.KINDS:
                out.append(f"purse.yaml whys.{why}.{way}: '{kind}' is no kind of the turn's record")
    if not D.get("whys"):
        out.append("purse.yaml: no whys")
    for way in ("in", "out"):
        words = (D.get("say") or {}).get(way)
        try:
            str(words).format(amount="", why="", who="")
        except (KeyError, IndexError, ValueError):
            out.append(f"purse.yaml say.{way}: only {{amount}}, {{why}} and {{who}} may be filled")
        if not words:
            out.append(f"purse.yaml say: none for {way}")
    return out
