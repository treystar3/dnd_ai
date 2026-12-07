"""(f478) What a person remembers, typed. Every memory is one of KINDS (data/rules/memory.yaml says what each is), says whom it is about
(subject: a character's id; "" for no one), who it came from (source: "self" for what they saw or lived, a person's id,
"town", "guild"), what it is about (about: the same thing again counts up on its row instead of filling the rows) and when. keep() is the
one way a memory is made; the store writes it and keeps every kind within its cap (storage/campaign.py _keep_row and _trim) in the same
transaction, so nothing a person remembers grows without bound on a long campaign.

A deed's line keeps a slot for the one who did it ({them}); it is read as "the stranger" (render) until a person's view of each
character names them (Bundle D f486)."""
from __future__ import annotations
from core import yamlio

from pathlib import Path

KINDS = ("experienced", "witnessed", "noticed", "heard", "told", "own_life", "promise_heard", "said", "knows", "revision")
CLAIMS = ("told", "heard", "said", "promise_heard")    # (f482) what someone said, never what is: no rule reads these (the fence in claims_482_test)
FIRST_HAND = ("experienced", "witnessed", "noticed", "own_life")
THEM = "the stranger"
_CAPS: dict | None = None


HELD = ("fact:", "thread:")                      # (f726) what a memory is about when it is a thing held to tell: a fact of the world's, a matter's clue


def caps() -> dict:
    global _CAPS
    if _CAPS is None:
        import yaml
        _CAPS = yamlio.safe_load((Path(__file__).resolve().parent.parent / "data" / "rules" / "memory.yaml").read_text(encoding="utf-8")) or {}
    return _CAPS


def certainty(kind: str) -> str:
    """(f482) How sure a person is of a memory of this kind (data/rules/memory.yaml certainty): sure, they say, hearsay, their word."""
    return str((caps().get("certainty") or {}).get(kind, "sure"))


def strip_relative(text: str) -> str:
    """(f482) A claim kept without the words of time true only on the day it was said ("yesterday", "last week"): the row's minute keeps
    when it was said, and the telling says how long ago from now (f477)."""
    import re
    out = text
    for w in sorted(caps().get("relative_time") or [], key=len, reverse=True):
        out = re.sub(rf"(,\s*)?\b{re.escape(w)}\b(\s*,)?", " ", out, flags=re.I)
    out = re.sub(r"\s+([,.;!?])", r"\1", re.sub(r"\s{2,}", " ", out)).strip()
    return out[:1].upper() + out[1:] if out else text


def cap(holder: str, kind: str) -> int:
    """The most rows of this kind a person keeps (a hire, holder "hire:<id>", by the hire's table). A kind with no cap of its own (an
    older save's) is held to experienced's."""
    table = caps().get("hire" if str(holder).startswith("hire:") else "townsfolk") or {}
    return int(table.get(kind) or table.get("experienced") or 40)


def records(store, holder: str) -> list[dict]:
    """(f479) One record shape for everyone who remembers (a townsperson by id, a hire as "hire:<id>"): every row, oldest first, as
    {id, day, turn, kind, importance, text, subject, source, about, minute, times}, the slot read."""
    cols = ("id", "day", "turn", "kind", "importance", "text", "subject", "source", "about", "minute", "times")
    with store._lock:
        if "state" in store._memory_cols():                                           # (f483)
            cols = cols + ("state",)
        rows = store._db.execute(f"SELECT {', '.join(cols)} FROM npc_memory WHERE npc_id = ? AND forgotten = 0 ORDER BY id", (holder,)).fetchall()
    return [dict(zip(cols, r), text=render(r[5])) for r in rows]


# ---- (f479) a hire's memories: rows under hire:<id>, with the record carrying the window the game reads (engine/party.py)
HIRE_WINDOW = 8                       # the window a hire's record carries, as the party's eight always were (engine/party.py MEMORY_KEEP)


def hire_row(m: dict, owner: str) -> dict:
    """A hire's memory as a row, for the character who hired them (`owner`, their id): a fact that character told them is told, by
    them; anything else they lived, experienced, about them. weight is importance, key is about, count is times."""
    told = m.get("kind") == "fact"
    return {"day": int(m.get("day", 0)), "turn": -1, "kind": "told" if told else "experienced", "importance": int(m.get("weight", 1)),
            "text": str(m.get("text", "")), "subject": owner, "source": owner if told else "self", "about": str(m.get("key", "")),
            "minute": -1, "times": int(m.get("count", 1))}


def hire_memory(r: dict) -> dict:
    """A row as the hire's record carries it (engine/party.py reads day, text, weight, count, kind and key)."""
    out = {"id": r["id"], "day": r["day"], "text": r["text"], "weight": r["importance"], "count": r["times"],
           "kind": "fact" if r["kind"] == "told" else "event"}
    if r.get("about"):
        out["key"] = r["about"]
    return out


def hire_window(rows: list[dict]) -> list[dict]:
    """The window a hire's record carries: the rule the party kept its eight by, over every row (the heaviest survive, then the newest)."""
    mem = [hire_memory(r) for r in rows]
    while len(mem) > HIRE_WINDOW:
        old = mem[:len(mem) // 2]
        mem.remove(min(old, key=lambda x: (x["weight"], x["day"])))
    return mem


def keep(npc, text: str, *, day: int, turn: int, subject: str, kind: str = "experienced", importance: int = 1,
         source: str = "", about: str = "", minute: int = -1, state: str = ""):
    """A memory made: appended to the person's window, written as a row when they are saved (and trimmed to its kind's cap there).
    `subject`: the id of the character it is about, a person's, or "" for no one; there is no default."""
    from npc.models import Memory
    if kind not in KINDS:
        raise ValueError(f"no such kind of memory: {kind}")
    if kind in CLAIMS:
        text = strip_relative(text)                         # (f482) "yesterday" is true only on the day it was said
    m = Memory(day=day, turn=turn, text=text, importance=int(importance), kind=kind, subject=subject,
               source=source or ("self" if kind in FIRST_HAND else ""), about=about, minute=int(minute), state=state)
    npc.memories.append(m)
    return m


def of(m, who: str) -> bool:
    """(f726) Whether this memory is about this character, by id."""
    return bool(who) and m.subject == who


def lived(m) -> bool:
    """(f726) Whether this is something of their own days, about no one: not their life's story (given with who they are), and not
    a thing they hold to tell (a clue of a matter, a fact overheard), which a reply tells only as decided (engine/reply.py)."""
    return not m.subject and m.kind not in ("own_life", "knows") and not str(m.about or "").startswith(HELD)


def render(text: str) -> str:
    """A memory's words as they are read: the slot for the one who did a deed is "the stranger" until each character is named (f486),
    "The stranger" where it opens a sentence."""
    text = text or ""
    if text.startswith("{them}"):
        text = THEM[0].upper() + THEM[1:] + text[len("{them}"):]
    return text.replace(". {them}", ". " + THEM[0].upper() + THEM[1:]).replace("{them}", THEM)


WAYS = ("first_hand", "them", "named", "someone", "heard_them", "heard_named", "heard_someone", "heard", "unsourced")   # (f827) memory.yaml recall.leads
NAMED = ("named", "heard_named")                                       # (f827) the ways whose lead carries the source's {name}
OVERHEARD = ("heard",)                # (f827) a source the engine writes for words overheard from someone kept by no id (engine/matters.py hold)
UNSAFE = ":()\n"                      # (f827) what a name may not hold in a lead: the line reads "  - <when> (<lead>): <words>"
SETTABLE = ("recall.attributed",)
_SET: dict = {}                       # (f827) a tool's arm sets a key for its own recall alone (tools/approaches.py); empty, the data's


def attributed() -> bool:
    """(f827) The key (memory.yaml recall.attributed), read at the call: on, each remembered line in a reply's request says how the
    person holds it (lead)."""
    if "recall.attributed" in _SET:
        return bool(_SET["recall.attributed"])
    return bool((caps().get("recall") or {}).get("attributed"))


def overrides() -> dict:
    """(f827) The keys a tool has set over the data's, as they stand."""
    return dict(_SET)


def override(keys: dict) -> dict:
    """(f827) Set these keys over the data's (all of them: an empty dict gives the data back); returns what was set before, to put back."""
    odd = [k for k in keys if k not in SETTABLE]
    if odd:
        raise ValueError(f"no such key to set: {', '.join(odd)} (the keys: {', '.join(SETTABLE)})")
    was = dict(_SET)
    _SET.clear()
    _SET.update(keys)
    return was


def held(m, facing: str, name=None) -> tuple[str, str]:
    """(f827) How the holder holds this row, with the character `facing` in front of them: one of WAYS, and the name for NAMED. First
    hand by kind, or a kind as sure as those (certainty) kept from themselves; else a claim, by whom it came from, and a heard row from
    a person was heard said, never told to them. name(source): the name the holder knows that source by, "" for a person they cannot
    name, None for no person (the town, the guild, nothing kept)."""
    kind, source = getattr(m, "kind", ""), str(getattr(m, "source", "") or "")
    if kind in FIRST_HAND or (kind not in CLAIMS and source in ("", "self") and certainty(kind) in {certainty(k) for k in FIRST_HAND}):
        return "first_hand", ""
    said = "heard_" if kind == "heard" else ""
    if source in OVERHEARD:                             # (f827) words overheard from someone kept by no id: heard said, never told
        return "heard_someone", ""
    if facing and source == facing:
        return said + "them", ""
    who = name(source) if name is not None and source not in ("", "self") else None
    if who and any(c in str(who) for c in UNSAFE):    # (f827) a name the model wrote that would break the line is not given
        who = ""
    if who:
        return said + "named", str(who)
    if who is not None:
        return said + "someone", ""
    return ("heard" if kind == "heard" else "unsourced"), ""


def lead(m, facing: str, name=None) -> str:
    """(f827) The words saying how the holder holds this row (memory.yaml recall.leads), for the line that tells it."""
    way, who = held(m, facing, name)
    return str(caps()["recall"]["leads"][way]).format(name=who)


def problems(D: dict | None = None) -> list[str]:
    """The startup check: every cap a whole number above zero, every kind one KINDS knows. D: a copy of memory.yaml to check instead."""
    C = caps() if D is None else D
    bad = []
    for kind, word in ((C or {}).get("certainty") or {}).items():       # (f482)
        if kind not in KINDS or not isinstance(word, str) or not word.strip():
            bad.append(f"memory.yaml certainty.{kind}: needs a kind KINDS knows and a word")
    if not all(isinstance(w, str) and w.strip() for w in (C or {}).get("relative_time") or []):
        bad.append("memory.yaml relative_time: needs words")
    for holder, table in (C or {}).items():
        if holder in ("certainty", "relative_time", "identity", "recall"):
            continue
        for kind, n in (table or {}).items():
            if kind not in KINDS and holder != "maren":
                bad.append(f"memory.yaml {holder}.{kind}: no such kind of memory")
            if not isinstance(n, int) or isinstance(n, bool) or n <= 0:
                bad.append(f"memory.yaml {holder}.{kind}: needs a whole number above 0")
    if "townsfolk" not in (C or {}) or "hire" not in (C or {}):
        bad.append("memory.yaml: needs the townsfolk's and the hires' caps")
    rec = (C or {}).get("recall")                                         # (f827)
    if not isinstance(rec, dict) or not isinstance(rec.get("attributed"), bool):
        bad.append("memory.yaml recall.attributed: true or false (the key)")
    leads = rec.get("leads") if isinstance(rec, dict) else None
    if not isinstance(leads, dict):
        bad.append(f"memory.yaml recall.leads: a lead for each way a row is held ({', '.join(WAYS)})")
        leads = {}
    for way in WAYS:
        w = leads.get(way)
        if not isinstance(w, str) or not w.strip():
            bad.append(f"memory.yaml recall.leads.{way}: needs words")
        elif ("{name}" in w) != (way in NAMED) or any(c in w.replace("{name}", "") for c in "{}():"):
            bad.append(f"memory.yaml recall.leads.{way}: " + ("needs {name}, the name they know the teller by" if way in NAMED else "no {name}")
                       + ", and no colon, bracket or brace")
    for way in leads:
        if way not in WAYS:
            bad.append(f"memory.yaml recall.leads.{way}: no such way of holding a row ({', '.join(WAYS)})")
    return bad
