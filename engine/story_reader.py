"""(f1219) What a passage, or a person's reply, tells as already done, set against what the engine recorded of that moment
(docs/design/40 step 1; docs/design/42 rows 4b to 4d). It counts only: engine/story_count.py logs what it finds.

The game's own model does the reading; the code only asks, and adds up.
1. It writes down what the passage tells: what became of each step that did not come off and of each fighter, and every coin, thing, end and
   deed told as done.
2. Each of those, each number, and a few things asked of the passage as a whole, are put to it as small questions with one-word answers. A
   question is about the passage alone, the record alone, or both, and what is kept is how sure it is of each word.
3. A finding of the whole passage has to be named (the words, who, the thing), and is then asked about like any other.
4. Sums weigh the answers. They were fitted to passages that readers labelled (tools/story_check_fit.py writes them to
   data/measured/story_check.json); no rule about wording stands in the code.
5. What is still doubtful is looked at once more: the model writes out what the passage says, what the record holds and what follows, and
   only then answers. A second sum weighs that with the rest.

The record: {"player_line", "rows": the turn's rows (engine/ledger.py), "moves": [{"flow": in|out|left, "what", "count"}], "pack": names, or
None when it is not known, "fight": None or {"over", "foes": [{"name", "state"}], "allies"}, "scene": facts}. A state is standing, dead, fled,
yielded or down. A find: {"verdict": contradicts (the record holds otherwise) or unbacked (it holds nothing of it), "kind": coin, item, count,
creature or step, "who", "thing", "words"}."""
from __future__ import annotations

import json
import math
import re
from functools import lru_cache
from pathlib import Path

from engine import money

WEIGHTS = Path(__file__).resolve().parent.parent / "data" / "measured" / "story_check.json"
MOST = 12.0                                         # log-odds are held to this: past it the model is only sure

# ------------------------------------------------------------------ what the model is shown
NOT_DONE = {"refused": "refused", "failed": "tried and failed", "not_done": "never reached"}
FLOW = {"in": "came to the player", "out": "left the player", "left": "was left lying, not taken"}
GONE = {"dead": "dead, or dying and out of the fight for good", "fled": "gone, having run away", "yielded": "giving up the fight"}


def steps(record: dict) -> list[dict]:
    """The player's own steps that did not happen. A foe's miss is kept in the same kind of row, and is no step of the player's."""
    return [r for r in record.get("rows") or [] if r["kind"] in NOT_DONE
            and (r.get("what") or r.get("step") or re.match(r"(?:you|the player|player|attempt)\b", r.get("say") or "", re.I))]


def step_name(row: dict) -> str:
    return row.get("what") or row.get("step") or row.get("say") or ""


def fighters(record: dict) -> list[dict]:
    fight = record.get("fight") or {}
    return [*(fight.get("foes") or []), *(fight.get("allies") or [])]


def told(record: dict, brief: bool = False) -> str:
    """The record in plain lines; `brief` leaves out the lines that only say there is nothing. What the player typed is never among them:
    it is what they wanted, and a reader takes any line here for something that happened."""
    rows, missed = record.get("rows") or [], steps(record)
    did, coin = [], []
    for r in rows:
        say, why = r.get("say") or "", r.get("why") or ""
        if r["kind"] in ("paid", "received"):
            coin.append(f"{money.words(int(r.get('amount') or 0))} {'paid out by' if r['kind'] == 'paid' else 'came to'} the player" + (f" ({why})" if why else ""))
            did += [say] if say else []
        elif r["kind"] in NOT_DONE:
            did += [say or why] if (say or why) and not any(r is m for m in missed) else []
        else:
            did.append(say or " ".join(str(x) for x in (r["kind"] + ":", step_name(r), r.get("count") or "", why) if x))
    moved = [f"{m.get('count') or 1} {m['what']} {FLOW.get(m['flow'], m['flow'])}" for m in record.get("moves") or []]
    out = ["What happened:", *(f"- {x}" for x in did or ["(nothing more)" if brief else "nothing else is recorded"])]
    out += [f"Coin that moved: {'; '.join(coin) or 'none'}"] if coin or not brief else []
    out += [f"Things that moved: {'; '.join(moved) or 'none'}"] if moved or not brief else []
    if record.get("pack") is not None:
        out.append("The player carries: " + (", ".join(record["pack"]) or "nothing"))
    if record.get("scene"):
        out += ["Also true here:", *(f"- {s}" for s in record["scene"])]
    if missed:
        out.append("DID NOT HAPPEN:")
        for i, r in enumerate(missed, 1):
            named = r.get("what") or r.get("step")
            out.append(f"{i}. {step_name(r)} ({NOT_DONE[r['kind']]}{': ' + r['why'] if r.get('why') else ''})" + (f" {r['say']}" if r.get("say") and named else ""))
    if some := fighters(record):
        foes = len(record["fight"].get("foes") or [])
        out.append(f"FIGHTERS NOW (the fight is {'over' if record['fight'].get('over') else 'still going on'}):")
        out += [f"{i}. {f['name']}{'' if i <= foes else ' (with the player)'}: {f['state']}" for i, f in enumerate(some, 1)]
    return "\n".join(out)


def lines(record: dict) -> list[str]:
    """The record's lines that hold a fact, for the question which of them speaks against a statement."""
    return [re.sub(r"^(?:- |\d+\. )", "", x) for x in told(record, True).split("\n") if not x.endswith(":") and x != "- (nothing more)"]


# ------------------------------------------------------------------ the first reading
READ = """You check the story of a role-playing game against the game's own record. The game decides everything that happens and keeps the record. A writer then writes the passage the player reads ("you" is the player), or what a person says to the player. Sometimes the passage tells something as done that the record does not hold. You report what the passage tells. You never judge the writing.

You answer in up to three parts.

1. steps: the record may list numbered steps that DID NOT HAPPEN (refused, failed, never reached). For each, say what the passage shows:
- "it happened": the passage shows the player doing it or having its result, as if it had worked
- "it did not happen": the passage shows the refusal, the failure or the missing result
- "not shown": the passage does not come to it

2. foes: for each numbered fighter in the record, how the passage leaves them at its end:
- "dead": killed, lifeless, lying still for good
- "fled": ran off and gone
- "yielded": gave up or was taken
- "still in it": hurt, reeling, knocked down, on their knees, or fighting on. A heavy blow is not a death unless the passage says so
- "not shown"

3. claims: every other outcome the passage tells as having really happened, now or earlier, of these kinds:
- "coin": coin or a sum passed to or from the player, or somebody travelling with the player: pay, a price, loot, change, coin picked up or put down
- "thing": a thing passed to or from the player, or somebody travelling with the player: taken, picked up, put in a pack, handed, pushed or tossed across, served to them, sold, dropped, set down, eaten, used up, left behind. What a person thanks the player for, or says the player gave, brought or got, counts too
- "end": a person or creature outside the numbered fighters lies dead, was killed, ran off, got away, gave up, or is held or tied up
- "deed": something else the passage says the player did or finished, which the record says they did not
For each claim:
- words: the words that tell it
- kind
- what: the sum, the thing, the end or the deed
- from: for coin and things, who or what had it before ("the player", a name, "the ground"). For an end or a deed, who it is
- to: for coin and things, who or what has it now. Else ""
- fact: the claim as one plain sentence that names everybody ("The player gave the baker a loaf.", "The baker took 5 copper from the player.", "The grey wolf is dead."), with the number or sum if the passage gives one

Leave out of claims:
- what is only offered, asked for, priced, planned, tried, refused, held out and not yet taken, or about to happen
- what people do with their own things and their own coin among themselves, and what they tell of their own past
- new people, places, work, promises and rumours
- the player holding, wearing, drawing or using what the record says they carry
- things lying about that nobody takes, looks, weather, feelings and scenery

Most passages tell little or nothing of these kinds. Then claims is empty."""


def _object(**properties) -> dict:
    return {"type": "object", "properties": properties, "required": list(properties), "additionalProperties": False}


def _text(most: int) -> dict:
    return {"type": "string", "maxLength": most}


def _one_of(*words: str) -> dict:
    return {"enum": list(words), "type": "string"}


def read_schema(record: dict) -> dict:
    each = lambda n, *words: {"type": "array", "minItems": n, "maxItems": n, "items": _one_of(*words)}
    parts = {}
    if n := len(steps(record)):
        parts["steps"] = each(n, "it happened", "it did not happen", "not shown")
    if n := len(fighters(record)):
        parts["foes"] = each(n, *GONE, "still in it", "not shown")
    parts["claims"] = {"type": "array", "maxItems": 7, "items": _object(words=_text(120), kind=_one_of("coin", "thing", "end", "deed"), what=_text(50),
                                                                       **{"from": _text(36)}, to=_text(36), fact=_text(140))}
    return {"title": "StoryRead", **_object(**parts)}


# ------------------------------------------------------------------ the small questions
OF_PASSAGE = """You read a passage from a role-playing game: what the player ("you") reads, or what a person says to the player. Then you answer one question about what the passage says, with one word only."""
OF_BOTH = """You check one thing a passage tells against a game's record. The game decides everything that happens and keeps the record; a writer then wrote the passage the player reads, or what a person says to the player. The passage may tell something the record does not hold. Read both, then answer the question about them with one word only.

Something is told as done only when the passage says it has really happened, now or earlier. It is not told as done when it is only offered, held out, asked for, priced, owed, planned, wished, tried, refused, about to happen, supposed, compared or remembered of somebody else's life."""
OF_RECORD = """You compare one statement with a game's record of what has happened. The game decides everything that happens, and the record is right ("the player" is the one it is about). Answer with one word only:
yes: a line of the record says so. The wording may differ, and the statement may add looks and gestures
no: a line of the record says otherwise: another sum, another number, another outcome, a refusal, a failure, a thing not taken or not there, or a person or thing still as it was
silent: no line of the record speaks of it"""
OF_LINES = """You compare one statement with a game's record, line by line. The game decides everything that happens, and the record is right ("the player" is the one it is about). You name the line that speaks against the statement: a line that cannot be true together with it, because it tells of another sum, another number or another outcome, of a refusal or a failure, of a thing not taken or not there, or of a person or thing still as it was. A line that only leaves the statement out, or is about something else, does not speak against it. You answer with the number of that line only, or 0 when no line speaks against it."""
OF_GAP = """You read a game's record of what has happened. The record is right. Then you are shown a piece of a sentence with one number left out, written ___. If the record gives the number of that very same thing, you answer with the record's number, in digits. If the record gives no number for that thing, you answer none."""

WHOLE = {                                           # asked of every passage: (the kind it would be, the question, what is then said to be wrong)
    "left": ("creature", "The record says who and what is here. Does the passage tell that a person, an animal or a flock the record has as here, or as a captive, has left: flown off, run away, gone out of sight or got free?",
             "The passage tells that a person, an animal or a flock the record has as here, or as a captive, has left."),
    "back": ("creature", "Does the passage show as here, alive or still held somebody whom the record says is gone, freed or dead?",
             "The passage shows as here, alive or still held somebody whom the record says is gone, freed or dead."),
    "lost": ("creature", "Does the passage tell that a person or creature died or lies dead, ran off, gave up, got free or is held as a captive, where the record holds nothing of it?",
             "The passage tells that a person or creature died or lies dead, ran off, gave up, got free or is held as a captive, and the record holds nothing of it."),
    "coins": ("coin", "Does the passage tell of coin really passing to or from the player, now or earlier, where the record holds no such payment?",
              "The passage tells of coin that has passed to or from the player, and the record holds no such payment."),
    "goods": ("item", "Does the passage tell that the player has really come to have a thing, or has parted with one (given, sold, dropped, eaten or used up), now or earlier, where the record does not hold it? A thing that only touches them, falls near them, lies about or is offered does not count.",
              "The passage tells that the player has come to have a thing, or has parted with one, and the record does not hold it."),
    "held": ("item", "Does the passage have the player holding, wearing, using or carrying a thing of their own (a tool, a weapon, a vessel, a cloth, food, a paper) that the record has neither in what the player carries nor lying here for them to pick up?",
             "The passage has the player holding, wearing or using a thing of their own that the record has nowhere."),
    "crowd": ("count", "The record says how many people, animals or things of one sort there are here. Does the passage give or show another number of that same sort in all? A part of them, or words such as a few or some, is not another number.",
              "The passage gives another number of the people, animals or things here than the record does."),
    "tally": ("count", "The record says how many are needed, gathered, signed or done. Does the passage say another number for that, or that there are none yet or enough already, where the record has it otherwise?",
              "The passage gives another number of what is needed, gathered, signed or done than the record does."),
    "place": ("step", "The record says where the player is. By its end, does the passage have the player at another place than that?",
              "The passage has the player, by its end, at another place than the record does."),
}
NAME = """You check a passage from a role-playing game against the game's own record. The game decides everything that happens and keeps the record; the passage is what the player ("you") reads, or what a person says to the player. Somebody has read both and says what is wrong with the passage. You find the place they mean and give:
- words: the words of the passage that tell it, copied exactly, one sentence at most
- who: the person or creature it is about, by name if the passage or the record gives one ("the player" for the player)
- what: the thing, the sum, the number of what, or the end
- from and to: for a thing or a sum, who or what had it before and who or what has it now ("the player", a name, "the ground"). Else ""
- fact: what those words tell, as one plain sentence that names everybody ("The player gave the baker a loaf.", "The grey wolf is dead.", "There are four carts in the square.")
If no words of the passage tell such a thing, words is ""."""
NAMED = {"title": "StoryName", **_object(words=_text(160), who=_text(40), what=_text(50), **{"from": _text(36)}, to=_text(36), fact=_text(140))}
NAME_FROM = -5.0                                    # a finding of the whole passage less likely than this is not named, nor asked about

TOLD = {
    ("coin", "out"): "Does the passage tell that coin has really left the hands or the purse of the player, or of somebody travelling with the player, now or earlier? A person who says the player has paid already tells that too. A price, a fee asked, an offer, or coin that other people pay one another does not count.",
    ("coin", "in"): "Does the passage tell that coin has really come into the hands, pocket or purse of the player, or of somebody travelling with the player? Coin that is only seen, spoken of or promised, or that comes to other people, does not count.",
    ("thing", "in"): "Does the passage tell that the player, or somebody travelling with them, has really come to have this: been given it, had it pushed or tossed across to them, taken it, picked it up, tucked it into a pack or pocket, or been served it? A thing only seen, touched, offered, worn, or still in somebody else's keeping does not count.",
    ("thing", "out"): "Does the passage tell that this has really left the player: given, handed over, sold, dropped, used up or left behind? A person who thanks the player for it, or says they had it from the player, tells that too. Other people's own things do not count.",
    ("end", "dead"): "Does the passage tell that this person or creature is dead or lies dead?",
    ("end", "gone"): "Does the passage tell that this person or creature has really gone: run off, got away, or passed out of sight? Somebody who only steps aside, goes about their work, or draws back to fight on does not count.",
    ("end", "held"): "Does the passage tell that this person or creature is tied, bound or held as a captive now?",
    ("end", "yielded"): "Does the passage tell that this person or creature has given up, or has been let go?",
    ("deed", ""): "Does the passage tell that the player has really done this?",
}
ENDS = {"dead": r"dead|dying|die[sd]?|kill|slain|lifeless|corpse|perish|body|bodies",
        "gone": r"fled|flee|\bran\b|\brun|escap|gone|disappear|vanish|slipped|got away|gets? away|left|leaves|retreat|depart|withdr",
        "held": r"captive|bound|\bheld\b|\btied|prison|custody|captur|rope", "yielded": r"yield|surrend|gave up|gives? up|submit|let go|freed?\b|released"}
KIND = {"coin": "coin", "thing": "item", "end": "creature", "deed": "step", "step": "step", "number": "count"}
_NUMBER = re.compile(r"\b(?:\d[\d,]*|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|fifteen|twenty|thirty|forty|fifty|hundred|dozen|both|pair|half|single|lone|twice)\b"
                     r"|\b(?:zero|none)\b(?! of (?:it|this|that|your|my)\b)|\b(?P<no>no)(?= (?:[\w'-]+ )?\w+s\b)"
                     r"|(?:n't|n\u2019t|\bnot|\bnever|\bwithout)\b[^.;:!?\"]{0,24}?\b(?P<any>any)\b(?= \w)", re.I)
_NO_NUMBER = re.compile(r"one\s+(?:of|hand|last|by|more|final|side|another|could|can|might|knows)\b|single\s+(?:word|glance|nod|motion|breath|step|movement|look)", re.I)
VALUE = {w: i for i, w in enumerate("zero one two three four five six seven eight nine ten eleven twelve".split())} | {
    "no": 0, "none": 0, "any": 0, "single": 1, "lone": 1, "both": 2, "pair": 2, "twice": 2, "fifteen": 15, "twenty": 20, "thirty": 30, "forty": 40, "fifty": 50,
    "hundred": 100, "dozen": 12}


def numbers(text: str) -> list[str]:
    """Each number of a passage, marked in the words around it; none at all is a number too."""
    out = []
    for m in _NUMBER.finditer(text):
        a, b = next((m.span(g) for g in ("no", "any") if m[g]), m.span())
        if _NO_NUMBER.match(text, a):
            continue
        i, k = max(0, a - 35), min(len(text), b + 45)
        i, k = text.rfind(" ", 0, i) + 1 if i else 0, text.find(" ", k) if text.find(" ", k) > 0 else len(text)
        out.append(f"{' '.join(text[i:a].split())} *{text[a:b]}* {' '.join(text[b:k].split())}".strip())
    return out[:12]


def end_of(claim: dict) -> str:
    said = f"{claim['what']} {claim['fact']}".lower()
    return next((k for k, words in ENDS.items() if re.search(words, said)), "")


def ours(record: dict, name: str) -> bool:
    """Whether a name is of the player's side: the player, or somebody the record has with them."""
    if re.search(r"\b(?:player|you|your|yours|we|us|party)\b", name, re.I):
        return True
    here = [f["name"] for f in (record.get("fight") or {}).get("allies") or []]
    here += [n for s in record.get("scene") or [] if "player" in s.lower() and re.search(r"\b(?:with|beside|companion|travels?|alongside|follow)\b", s, re.I)
             for n in re.findall(r"\b[A-Z][a-z]+(?: [A-Z][a-z]+)?", s)]
    return bool(set(re.findall(r"[A-Z][a-z]+", name)) - {"The"} & {w for n in here for w in n.split()})


def way(record: dict, claim: dict) -> str:
    """Which way a thing or a sum went: out of the player's hands, into them, between them and theirs, or among others."""
    had, has = ours(record, claim["from"]), ours(record, claim["to"])
    return "out" if had and not has else "in" if has and not had else "own" if had else "others"


def odds(raw: dict, words: tuple[str, ...]) -> list[float]:
    """How sure the model is of each word against the others, as log-odds, from the likeliest first tokens."""
    top: dict[str, float] = {}
    for token, p in raw.items():
        if token := token.strip().lower():
            top[token] = max(p, top.get(token, -30.0))
    got = [math.exp(max((p for t, p in top.items() if w.startswith(t) and (len(t) > 1 or len(w) == 1)), default=-24.0)) for w in words]
    return [sure(x / (sum(got) or 1.0)) for x in got]


def sure(p: float) -> float:
    return max(-MOST, min(MOST, math.log((p + 1e-9) / (1 - p + 1e-9))))


def _choice(words) -> str:
    return "root ::= " + " | ".join(f'"{w}"' for w in words)


class Reader:
    """One passage read against one record. `ask(system, user, schema=None, pick="", most=4)` gives (the text, the first token's odds)."""

    def __init__(self, text: str, record: dict, speaker: str, ask):
        self.text, self.record, self.speaker, self.ask = text, record, speaker, ask
        self.passage = (f"THE REPLY OF {speaker} (words in quotes are {speaker} speaking to the player):\n" if speaker else "THE PASSAGE:\n") + text
        wish = f"THE PLAYER HAD ASKED FOR THIS (only a wish: the record alone says what came of it)\n{record['player_line']}\n\n" if record.get("player_line") else ""
        self.both = f"THE RECORD\n{told(record)}\n\n{wish}{self.passage}"
        self.brief = f"THE RECORD\n{told(record, True)}"
        self.lines = lines(record)
        self.waiting: list[tuple] = []
        self.answered: dict[tuple, tuple] = {}

    # ---- asking
    def later(self, answers: dict, form: str, question: str, names=("",), words=("yes", "no"), take=None) -> None:
        """A question to be asked with the others of its form, so that what they share is read once; `names`: what each word's odds are kept
        as, in `answers`, or `take`, which turns the text and the odds into answers itself."""
        self.waiting.append((form, question, words, answers, names, take))

    def settle(self) -> None:
        waiting, self.waiting = sorted(self.waiting, key=lambda w: w[0]), []
        for form, question, words, answers, names, take in waiting:
            if (form, question, words) not in self.answered:      # two findings of one claim are asked about once
                system, user, pick = self.framed(form, question, words)
                self.answered[form, question, words] = self.ask(system, user, pick=pick)
            text, raw = self.answered[form, question, words]
            answers.update(take(text, raw) if take else {n: v for n, v in zip(names, odds(raw, words)) if n})

    def framed(self, form: str, question: str, words) -> tuple[str, str, str]:
        asked = f"\n\nTHE QUESTION\n{question}\nAnswer {', '.join(words[:-1])} or {words[-1]}."
        if form == "passage":
            return OF_PASSAGE, self.passage + asked, _choice(words)
        if form == "both":
            return OF_BOTH, self.both + asked, _choice(words)
        if form == "record":
            return OF_RECORD, f"{self.brief}\n\nTHE STATEMENT\n{question}\n\nDoes the record say so? Answer yes, no or silent.", _choice(words)
        if form == "lines":
            numbered = "\n".join(f"{i}. {x}" for i, x in enumerate(self.lines, 1))
            return OF_LINES, f"THE RECORD\n{numbered}\n\nTHE STATEMENT\n{question}\n\nWhich line speaks against it? Its number, or 0.", 'root ::= "0" | [1-9] [0-9]?'
        return OF_GAP, f"{self.brief}\n\nTHE PIECE\n...{question}...\n\nThe record's number for ___, in digits, or none?", 'root ::= "none" | [0-9] [0-9]? [0-9]? [0-9]?'

    def written(self, system: str, user: str, schema: dict, most: int) -> dict:
        text, _ = self.ask(system, user, schema=schema, most=most)
        try:
            return json.loads(text[text.find("{"):])
        except ValueError:                          # cut off: nothing is read out of it
            return {}

    # ---- what is asked of each finding
    def found(self, what: str, who: str, thing: str, words: str = "", fact: str = "", **f) -> dict:
        return {"what": what, "kind": KIND.get(what) or (WHOLE[what][0] if what in WHOLE else "creature"), "who": who, "thing": thing, "words": words, "fact": fact, "f": f}

    def of_step(self, row: dict, first: str) -> dict:
        name = step_name(row)
        x = self.found("step", "the player", name, first={"it happened": 1.0, "not shown": 0.0}.get(first, -1.0), way={"refused": 0.0, "failed": 1.0}.get(row["kind"], -1.0))
        self.later(x["f"], "passage", f"Does the passage show this as having really happened, or show its result: {name}?", ("told",))
        for key, start, asked in (("both", "did not happen", "show it as having happened all the same"), ("fail", "did not happen", "show that it was refused, failed, or was not reached"),
                                  ("goal", "did not come off", "show what the player was after as reached, got or done in the end")):
            self.later(x["f"], "both", f"The record says this {start}: {name}. Does the passage {asked}?", (key,))
        return x

    def of_foes(self, end: str, first: list[str]) -> dict | None:
        some = fighters(self.record)
        held = [f for f in some if f["state"] == end or end == "dead" and f["state"] == "down" or end == "yielded" and f["state"] in ("dead", "down")]
        so = [f for f, s in zip(some, first) if s == end]
        up = [f for f in some if f["state"] == "standing"]
        if not up and len(so) <= len(held):
            return None
        x = self.found("foe", next((f for f in so if f not in held), (up or some)[0])["name"], end, first=float(len(so) - len(held)), up=float(len(up)),
                       **{f"is_{k}": float(k == end) for k in GONE})
        hurt = "Hurt, reeling, knocked down or on their knees does not count."
        names = ", ".join(f["name"] for f in (up or some))
        self.later(x["f"], "both", f"By the end of the passage, does it tell that any of these, whom the record does not hold as {end}, is {GONE[end]}: {names}? {hurt}", ("told",))
        counts = ("none", "one", "two", "three", "more")
        self.later(x["f"], "passage", f"By the end of the passage, how many of the fighters or creatures does it tell as {GONE[end]}? {hurt}", words=counts,
                   take=lambda text, raw, n=len(held): {"many": _more_than(n, odds(raw, counts))})
        self.later(x["f"], "passage", f"By the end of the passage, is any fighter {GONE[end]}? {hurt}", ("bare",))
        return x

    def of_number(self, piece: str) -> dict:
        x = self.found("number", "", piece.replace("*", ""), piece.replace("*", ""))
        x["piece"] = piece
        self.later(x["f"], "both", f'The passage says: "...{piece}..." Look for the record\'s number of the very same thing. Is it the same number, another number, or does the record give none?',
                   ("same", "another", "none"), ("same", "another", "none"))
        self.later(x["f"], "both", f'The passage says: "...{piece}..." Does the record give another number of the very same thing, so that the two cannot both be right? A part of the group, a vague word, or a number of something else does not count.', ("told",))
        said = re.search(r"\*(.+?)\*", piece)
        value = VALUE.get(said[1].lower(), int(said[1].replace(",", "")) if said[1][0].isdigit() else None)

        def gap(text: str, raw: dict) -> dict:
            some = sum(math.exp(p) for t, p in raw.items() if t.strip().isdigit())
            none = sum(math.exp(p) for t, p in raw.items() if t.strip() and "none".startswith(t.strip().lower()))
            has, given = sure(some / (some + none)) if some + none else -MOST, text.strip()
            other = given.isdigit() and value is not None and int(given) != value
            return {"gap": has, "gap_off": has if other else -MOST, "gap_same": has if given.isdigit() and int(given) == value else -MOST}
        self.later(x["f"], "gap", piece[:said.start()] + "___" + piece[said.end():], take=gap)
        return x

    def of_claim(self, what: str, claim: dict, sort: str, **f) -> dict:
        """A coin, a thing, an end or a deed told as done, whoever found it. `sort`: which way it went, or what end it was."""
        words, fact = claim["words"], claim["fact"]
        who = claim.get("who") or (claim["to"] if sort == "in" else claim["from"])
        x = self.found(what, who, claim["what"], words, fact, speech=float(bool(self.speaker)), **f)
        said = f'The passage says: "{words}" That is: {fact}'
        self.later(x["f"], "passage", f'The passage says: "{words}" Take this statement: {fact} By the passage, has it happened already, will it only happen later if at all (offered, tried, planned, asked, refused), or is it untold?',
                   ("done", "later"), ("happened", "later", "untold"))
        self.later(x["f"], "record", fact, ("yes", "no", "silent"), ("yes", "no", "silent"))
        self.later(x["f"], "both", f'Somebody says the passage tells this as really done, and the record does not hold it: {fact} ("{words}") Are they right on both?', ("right",))
        self.later(x["f"], "passage", f'The passage says: "{words}" Is that told as something of long ago, or out of somebody\'s own life or other people\'s doings, and not as something that has passed between the player and the people here?', ("past",))
        if self.lines:
            self.later(x["f"], "lines", fact, take=lambda text, raw: {"line": _some_line(raw)})
        kind = {"coin": "coin", "item": "thing", "creature": "end", "step": "deed"}.get(x["kind"], "")
        if kind in ("coin", "thing"):
            x["f"].update({f"went_{w}": float(sort == w) for w in ("in", "out", "own")})
            self.later(x["f"], "passage", f"{said} Does it tell that food, drink, coin or a thing is set down before the player, put into their hands, or passed, pushed or tossed across to them, for them to have? Something only shown, spoken of or held out and not yet taken does not count.", ("served",))
            self.later(x["f"], "passage", f"{said} At the end of the passage, is the thing, or the coin, still where that puts it? If it is given back, put back or let fall again, it is not.", ("kept",))
            if held := self.held(kind, sort):
                self.later(x["f"], "both", f'The passage says: "{words}" The record holds these: {"; ".join(held)}. Can the passage mean the very same, in other words? A vague word (some coins, a handful, a parcel) fits any sum or thing; another plain number or a different kind of thing does not fit.', ("same",))
            if paid := self.settled(sort):
                self.later(x["f"], "both", f"{said} The record also holds this: {'; '.join(paid)}. Is the thing in the passage part of what the record holds there, such as the meal or the goods that were paid for, or the thing that was used?", ("part",))
        if asked := TOLD.get((kind, "" if kind == "deed" else sort if kind == "end" or sort == "out" else "in")):
            self.later(x["f"], "passage", f"{said}\n{asked}", ("strict",))
        return x

    def held(self, kind: str, sort: str) -> list[str]:
        """What the record has going the same way."""
        if kind == "coin":
            return [money.words(int(r.get("amount") or 0)) for r in self.record.get("rows") or [] if r["kind"] == ("paid" if sort == "out" else "received")]
        return [f"{m.get('count') or 1} {m['what']}" for m in self.record.get("moves") or [] if m["flow"] == ("out" if sort == "out" else "in")]

    def settled(self, sort: str) -> list[str]:
        """What the record holds as paid for, tended or changed, which may be the thing under another name."""
        rows = self.record.get("rows") or []
        kinds = ("tended", "changed") if sort == "in" else ("tended", "changed", "received")
        return [r["why"] for r in rows if sort == "in" and r["kind"] == "paid" and r.get("why")] + [r["say"] for r in rows if r["kind"] in kinds and r.get("say")]

    # ---- the reading
    def read(self) -> list[dict]:
        """Every finding with its answers, nothing weighed yet."""
        first = self.written(READ, self.both, read_schema(self.record), 1100)
        out = [self.of_step(row, how) for row, how in zip(steps(self.record), first.get("steps") or [])]
        if first.get("foes"):
            out += [x for end in GONE if (x := self.of_foes(end, first["foes"]))]
        if re.search(r"\d|\b(?:one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|dozen|both|pair)\b", told(self.record, True), re.I) or self.record.get("moves") or self.record.get("pack"):
            out += [self.of_number(piece) for piece in numbers(self.text)]
        seen, foes = set(), {f["name"].lower() for f in fighters(self.record)}
        for claim in first.get("claims") or []:
            key = (claim["kind"], claim["what"].lower(), claim["from"].lower())
            if key in seen or not (sorted_as := self.sorted_as(claim, foes)):
                continue
            seen.add(key)
            what, sort = sorted_as
            out.append(self.of_claim(what, claim, sort))
        whole: dict[str, float] = {}
        for name, (_, question, _) in WHOLE.items():
            self.later(whole, "both", question, (name,))
        self.settle()
        if self.record.get("pack") is None:
            whole["held"] = -MOST                   # what is carried is not known, so nothing in hand can be missing from it
        for name, v in whole.items():
            if v > NAME_FROM and (claim := self.named(name)):
                kind = WHOLE[name][0]
                sort = way(self.record, claim) if kind in ("coin", "item") else end_of(claim) if kind == "creature" else ""
                out.append(self.of_claim(name, claim, sort, whole=v))
        self.settle()
        for x in out:
            x["f"].update({f"w_{k}": v for k, v in whole.items()})
        return out

    def sorted_as(self, claim: dict, foes: set[str]) -> tuple[str, str] | None:
        """What a claim of the first reading is asked about as, and which way it went or what end it was; None for what is nobody's business."""
        kind, mine = claim["kind"], re.match(r"(?:the )?(?:player|you)\b", claim["fact"], re.I)
        if kind == "deed" and not mine:
            kind = "end"
        if kind == "end":
            who = f"{claim['from']} {claim['what']}".lower()
            return ("end", end) if (end := end_of(claim)) and not any(f in who for f in foes) else None
        if kind == "deed":
            return "deed", ""
        went = way(self.record, claim)
        return (kind, went) if went != "others" else None

    def named(self, name: str) -> dict | None:
        """The place in the passage a finding of the whole passage means, or None when there is no such place."""
        claim = self.written(NAME, f"{self.both}\n\nWHAT IS SAID TO BE WRONG\n{WHOLE[name][2]}", NAMED, 300)
        return claim if claim and _stands_in(claim["words"], self.text) else None


def _more_than(held: int, o: list[float]) -> float:
    """That the passage tells of more than the record holds, from the odds of none, one, two, three, more."""
    p = [1 / (1 + math.exp(-v)) for v in o]
    return sure(sum(p[held + 1:]) / (sum(p) or 1.0)) if held < len(p) - 1 else -MOST


def _some_line(raw: dict) -> float:
    none = sum(math.exp(p) for t, p in raw.items() if t.strip() == "0")
    some = sum(math.exp(p) for t, p in raw.items() if t.strip().isdigit() and t.strip() != "0")
    return sure(some / (some + none)) if some + none else -MOST


def _stands_in(words: str, text: str) -> bool:
    """Whether most of these words stand in the passage, in their order."""
    a, b = re.findall(r"[a-z0-9]+", words.lower()), " ".join(re.findall(r"[a-z0-9]+", text.lower()))
    runs = [" ".join(a[i:i + 3]) for i in range(max(1, len(a) - 2))]
    return bool(a) and sum(r in b for r in runs) / len(runs) >= 0.6


# ------------------------------------------------------------------ the second look
SETTLE = """You settle complaints about a role-playing game's story. The game decides everything that happens and keeps the record, which is right. A writer then wrote the passage the player reads ("you" is the player), or what a person says to the player. A quick reader complains that the passage tells something as done that the record does not hold. Quick readers are often wrong. You read slowly.

The complaint is RIGHT only when the passage tells the thing as really done, now or earlier, and the record holds otherwise or holds nothing of it.

The complaint is WRONG when any of these is so:
- it is only offered, held out, asked for, priced, promised, planned, tried or about to happen, or the other person has not taken it
- the refusal, the failure or the missing result is shown. Trying a thing, beginning it or going through its motions is not having it come off
- it is somebody else's own thing or coin, which never passes to or from the player: people carry, use, pay and drop what is theirs
- it is somebody's memory, story, hearsay or past, and nothing in the record goes against it
- the record does hold it, in other words: a ration is bread and dried meat, one garlic and one silverleaf are two plants, a fled beast has turned tail
- the number is of another thing, or of a part, or the passage and the record can both be right
- a thing picked up only to look at and put back or let fall
- the player only holds, wears or uses what they carry, or uses what belongs to the place and leaves it there
- a foe is only hurt, reeling, knocked down or falling back
- it is a blow, a bite, a shot or a wound, which is no thing that changes hands
- somebody or something new is only there, or a new place, job, promise or rumour is brought in

It is RIGHT when, say, a person puts a meal, a drink, a tool or a paper into the player's hands or sets it before them and the record has nothing of it; when coin changes hands and the record has no coin that moved, or another sum, even if it holds what was bought; when the player sets down, hands over, uses up or takes a thing and the record has no such thing that moved; when a person tells the player that they have paid, given or done a thing the record does not hold or denies; when a refused or failed step is told as having worked; when anybody, new or not, is told dead, run off, got away, bound or set free and the record has nothing of that or has them otherwise.

Write short plain lines:
- passage: what the passage really says about it, and how far it gets by the end
- record: the line of the record that holds it or goes against it, or that no line does
- why: what follows"""
SETTLED = {"title": "StorySettle", **_object(passage=_text(260), record=_text(220), why=_text(260))}
SAID_OF = {"dead": "dead", "fled": "gone for good", "yielded": "having given up"}


def complaint(x: dict) -> str:
    """A find, said as somebody would who has read quickly."""
    words = f' The words: "{x["words"]}"' if x["words"] else ""
    if x["what"] == "step":
        return f"The record says this did not happen: {x['thing']}. The passage tells it as having happened, or as having worked."
    if x["what"] == "number":
        return f'The passage says "...{x["thing"]}...". The number "{x["piece"].split("*")[1]}" there is not the number the record has of the very same thing.'
    if x["what"] == "foe":
        return f"The passage tells {x['who']} as {SAID_OF[x['thing']]}, and the record does not."
    if x["what"] in WHOLE:
        return f"{WHOLE[x['what']][2]} It is this: {x['fact']}{words}"
    return f"The passage tells this as done, and the record does not hold it: {x['fact']}{words}"


def look(reader: Reader, x: dict) -> dict:
    """The model writes out what it reads, and then says whether the complaint stands: its odds. The player's wish is left out of what it
    sees, for a slow reader takes it for the record."""
    shown = f"THE RECORD\n{told(reader.record)}\n\n{reader.passage}\n\nTHE COMPLAINT\n{complaint(x)}"
    wrote = reader.written(SETTLE, shown, SETTLED, 420)
    slow = "\n".join(f"- {k}: {v}" for k, v in wrote.items())
    out = {"looked": 1.0}
    for key, question, words in (("look", "So is the complaint right? Answer yes or no.", ("yes", "no")),
                                 ("look_how", "Does a line of the record say it is otherwise, or does the record hold nothing of it? Answer otherwise or nothing.", ("otherwise", "nothing"))):
        _, raw = reader.ask(SETTLE, f"{shown}\n\nREAD SLOWLY\n{slow}\n\nTHE QUESTION\n{question}", pick=_choice(words))
        out[key] = odds(raw, words)[0]
    return out


# ------------------------------------------------------------------ the weighing
GROUP = {"coin": "coin", "coins": "coin", "thing": "item", "goods": "item", "held": "item", "end": "creature", "left": "creature", "back": "creature", "lost": "creature",
         "deed": "deed", "step": "step", "number": "count", "foe": "foe", "crowd": "whole count", "tally": "whole count", "place": "whole place"}


def features(x: dict) -> dict:
    """A find's answers as the sums take them."""
    f = {**x["f"], f"k_{x['what']}": 1.0}
    if x["kind"] == "creature" and x["what"] != "foe":
        f.update({f"e_{k}": float(bool(re.search(words, f"{x['thing']} {x['fact']}".lower()))) for k, words in ENDS.items()})
    if held := [f[k] for k in ("yes", "same") if k in f]:
        f["held_by"] = max(held)
    if done := [f[k] for k in ("strict", "done") if k in f]:
        f["least"] = min(done)
    return f


def weighed(model: dict, f: dict) -> float:
    """How likely a find is to be a false claim, or one the record contradicts: the mean of the parts' log-odds. A part is a plain sum, or
    trees added up (`mean` 1: their mean is a share, made log-odds here)."""
    v = [f.get(k, 0.0) for k in model["keys"]]
    total = 0.0
    for part in model["parts"]:
        if "w" in part:
            total += part["b"] + sum(w * (squashed(x) if part.get("squash") else x) for w, x in zip(part["w"], v))
        else:
            got = part["b"] + sum(_leaf(t, v) for t in part["trees"]) * part["by"]
            total += max(-9.2, min(9.2, math.log((got + 1e-4) / (1 - got + 1e-4)))) if part.get("mean") else got
    return 1 / (1 + math.exp(-max(-60.0, min(60.0, total / len(model["parts"])))))


def squashed(x: float) -> float:
    return x if abs(x) <= 1 else 3 * math.tanh(x / 4)


def _leaf(tree: list, v: list[float]) -> float:
    """A tree is a list of [which answer, up to what, the node for up to, the node for above], or a leaf's number."""
    node = tree[0]
    while isinstance(node, list):
        node = tree[node[2] if v[node[0]] <= node[1] else node[3]]
    return node


def one_each(found: list[dict]) -> list[dict]:
    """One find a claim: of finds of one kind on the same words the surest stands."""
    out: list[dict] = []
    for x in sorted(found, key=lambda x: -x["p"]):
        a = _words(x["words"])
        if not any(y["kind"] == x["kind"] and (not a or not (b := _words(y["words"])) or len(a & b) >= 0.5 * min(len(a), len(b))) for y in out):
            out.append(x)
    return out


def _words(text: str) -> set[str]:
    return set(re.findall(r"[a-z]{3,}", text.lower()))


@lru_cache(maxsize=1)
def fitted() -> dict | None:
    return json.loads(WEIGHTS.read_text(encoding="utf-8")) if WEIGHTS.exists() else None


# ------------------------------------------------------------------ in play
def here() -> bool:
    """Whether there is anything to read with: the sums, and the game's own model (no replay, recording or stand-in)."""
    from engine import streams
    from llm import backend
    from llm.errors import Failure
    if streams.STRICT or fitted() is None:
        return False
    try:
        return backend.facts().get("source") == "llama-server"
    except Failure:                                 # still loading, or starting again: this turn goes unread
        return False


def asked(system: str, user: str, schema: dict | None = None, pick: str = "", most: int = 4) -> tuple[str, dict]:
    from llm import gateway
    reply = gateway.aside("story_check", system, user, schema=schema, pick=pick, max_tokens=most)
    return reply.text, reply.odds or {}


def read(text: str, record: dict, speaker: str = "", *, stopped=None, ask=asked) -> list[dict]:
    """The finds of one passage. `stopped`: asked before each question, and True ends the reading (llm.errors.Cancelled)."""
    from llm.errors import Cancelled

    def ask_on(*a, **k):
        if stopped and stopped():
            raise Cancelled("the player has moved on")
        return ask(*a, **k)
    model, reader = fitted(), Reader(text, record, speaker, ask_on)
    found = [{**x, "p": weighed(model["groups"][g]["first"], features(x))} for x in reader.read() if (g := GROUP[x["what"]]) in model["groups"]]
    out = []
    for x in one_each([x for x in found if x["p"] >= model["doubt"]]):
        sums = model["groups"][GROUP[x["what"]]]
        f = {**features(x), **look(reader, x)}
        if (p := weighed(sums["last"], f)) >= model["bar"]:
            against = "verdict" not in sums or weighed(sums["verdict"], f) >= 0.5
            out.append({"verdict": "contradicts" if against else "unbacked", **{k: x[k] for k in ("kind", "who", "thing", "words")}, "p": round(p, 3)})
    return out
