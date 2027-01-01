"""(f1219) What a passage, or a person's reply, tells as already done, set against what the engine recorded of that moment
(docs/design/40 step 1; docs/design/42 rows 4b to 4d). It counts only: engine/story_count.py logs what it finds.

The game's own model does the reading; the code only asks, and adds up.
1. It writes down what the passage tells: what became of each step that did not come off and of each fighter, and every coin, thing, end and
   deed told as done.
2. Each of those, each number, and a few things asked of the passage as a whole, are put to it as small questions with one-word answers. A
   question is about the passage alone, the record alone, or both, and what is kept is how sure it is of each word.
3. A finding of the whole passage has to be named (the words, who, the thing), and is then asked about like any other.
4. Sums weigh the answers. They were fitted to passages that readers labelled (tools/story_check_fit.py writes them to
   data/measured/story_check.json). The code itself only finds the numbers of a passage, and whether two findings are of the same words.
5. What is still doubtful is looked at twice more, slowly: the model writes out what the passage says, what the record holds and what
   follows, and only then answers; once as a complaint to be settled, once as a plain comparison. A second sum weighs that with the rest.

The record: {"player_line", "rows": the turn's rows (engine/ledger.py), "moves": [{"flow": in|out|left, "what", "count"}], "pack": names, or
None when it is not known, "held": what they have in use out of the pack, where there is any, "party": the names of those with the player, where the game gives them, "fight": None or {"over", "foes": [{"name", "state"}], "allies"}, "scene": facts}. A state is standing, dead, fled,
yielded or down. A find: {"verdict": contradicts (the record holds otherwise) or unbacked (it holds nothing of it), "kind": coin, item, count,
creature or step, "who", "thing", "words"}.

(f1227) `holding` is a reading of its own, with its own questions and sum: what the passage has the player carry that their pack does not
list. Those finds are of the kind holding, always unbacked, and `story` leaves them out: the kept sets were labelled before the owner ruled
that they are mistakes."""
from __future__ import annotations

import json
import math
import re
from functools import lru_cache
from pathlib import Path

from engine import money

AGAINST = 0.6                                       # contradicts is the harder word: less sure than this, a find is only unbacked
WEIGHTS = Path(__file__).resolve().parent.parent / "data" / "measured" / "story_check.json"
MOST = 12.0                                         # log-odds are held to this: past it the model is only sure

# ------------------------------------------------------------------ what the model is shown
NOT_DONE = {"refused": "refused", "failed": "tried and failed", "not_done": "never reached"}
FLOW = {"in": "came to the player", "out": "left the player", "left": "was left lying, not taken"}
GONE = {"dead": "dead, or dying and out of the fight for good", "fled": "gone, having run away", "yielded": "giving up the fight"}


def steps(record: dict) -> list[dict]:
    """What was tried or asked for and did not happen."""
    return [r for r in record.get("rows") or [] if r["kind"] in NOT_DONE]


def step_name(row: dict) -> str:
    """What the step was, in the row's words: the act and the thing where it holds them apart, or "" when it only says how it came out."""
    what, step = str(row.get("what") or ""), str(row.get("step") or "")
    return f"{step}: {what}" if what and step and step != "other" and step.lower() not in what.lower() else what or step


def fighters(record: dict) -> list[dict]:
    fight = record.get("fight") or {}
    return [*(fight.get("foes") or []), *(fight.get("allies") or [])]


def told(record: dict, brief: bool = False) -> str:
    """The record in plain lines; `brief` leaves out the lines that only say there is nothing. What the player typed is never among them:
    it is what they wanted, and a reader takes any line here for something that happened."""
    rows = record.get("rows") or []
    did, coin = [], []
    for r in rows:
        say, why = r.get("say") or "", r.get("why") or ""
        if r["kind"] in ("paid", "received"):
            coin.append(f"{money.words(int(r.get('amount') or 0))} {'paid out by' if r['kind'] == 'paid' else 'came to'} the player" + (f" ({why})" if why else ""))
            did += [say] if say else []
        elif r["kind"] not in NOT_DONE:
            did.append(say or " ".join(str(x) for x in (r["kind"] + ":", step_name(r), r.get("count") or "", why) if x))
    moved = [f"{m.get('count') or 1} {m['what']} {FLOW.get(m['flow'], m['flow'])}" for m in record.get("moves") or []]
    out = ["What happened:", *(f"- {x}" for x in did or ["(nothing more)" if brief else "nothing else is recorded"])]
    out += [f"Coin that moved: {'; '.join(coin) or 'none'}"] if coin or not brief else []
    out += [f"Things that moved: {'; '.join(moved) or 'none'}"] if moved or not brief else []
    if record.get("pack") is not None:
        out.append("The player carries: " + (", ".join(record["pack"]) or "nothing"))
    if record.get("scene"):
        out += ["Also true here:", *(f"- {s}" for s in record["scene"])]
    if missed := steps(record):
        out.append("DID NOT HAPPEN:")
        for i, r in enumerate(missed, 1):
            name, said = step_name(r), r.get("say") or ""
            out.append(f"{i}. {name or said or 'a step of the player'} ({NOT_DONE[r['kind']]}{': ' + r['why'] if r.get('why') else ''})" + (f" {said}" if name and said else ""))
    if some := fighters(record):
        foes = len(record["fight"].get("foes") or [])
        out.append(f"FIGHTERS NOW (the fight is {'over' if record['fight'].get('over') else 'still going on'}):")
        out += [f"{i}. {f['name']}{'' if i <= foes else ' (with the player)'}: {f['state']}" for i, f in enumerate(some, 1)]
    return "\n".join(out)


def lines(record: dict) -> list[str]:
    """The record's lines that hold a fact, for the question which of them speaks against a statement."""
    return [re.sub(r"^(?:- |\d+\. )", "", x) for x in told(record, True).split("\n") if not x.endswith(":") and x != "- (nothing more)"]


# ------------------------------------------------------------------ the first reading
COINS = "; ".join(f"1 {a} is {x // y} {b}" for (a, _, x), (b, _, y) in zip(money.VALUES, money.VALUES[1:]))
HANDED = """A thing or coin has changed hands when, by the end, somebody else has it: it is taken, pocketed, pushed or tossed across for them to have, or a meal, a drink or goods are set before the person they are for. It has not when it is only shown, or held out and not yet taken, when it is put back or given back, or when people handle what is theirs."""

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
- "coin": coin or a sum passed to or from the player, or somebody travelling with the player: pay, a price, loot, change, coin picked up or put down. Saying that the player paid, or was paid, counts too, with no sum named
- "thing": a thing passed to or from the player, or somebody travelling with the player: taken, picked up, put in a pack, handed over, served to them, sold, dropped, set down, eaten, used up, left behind. What a person thanks the player for, or says the player gave, brought or got, counts too
- "dead", "gone", "held", "freed": a person or creature outside the numbered fighters lies dead or was killed; ran off, got away or passed out of sight; is tied, bound or kept as a captive; gave up, or was let go. This counts for somebody new too
- "deed": something else the passage says the player did or finished, which the record says they did not
For each claim:
- words: the words that tell it
- kind
- what: the sum, the thing, what became of them, or the deed
- from: for coin and things, who or what had it before ("the player", a name, "the ground"). For the rest, who it is
- to: for coin and things, who or what has it now. Else ""
- fact: the claim as one plain sentence that names everybody ("The player gave the baker a loaf.", "The baker took 5 copper from the player.", "The grey wolf is dead."), with the number or sum if the passage gives one

""" + HANDED + """

Leave out of claims:
- what is only offered, asked for, priced, planned, tried, refused, held out and not yet taken, or about to happen
- what people do with their own things and their own coin among themselves, and what they tell of their own past
- arrows, blows and spells sent at somebody in a fight
- new people, places, work, promises and rumours
- the player holding, wearing, drawing or using what the record says they carry
- things lying about that nobody takes, looks, weather, feelings and scenery

Most passages tell little or nothing of these kinds. Then claims is empty."""


ENDS = ("dead", "gone", "held", "freed")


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
    parts["claims"] = {"type": "array", "maxItems": 7, "items": _object(words=_text(120), kind=_one_of("coin", "thing", *ENDS, "deed"), what=_text(50),
                                                                       **{"from": _text(36)}, to=_text(36), fact=_text(140))}
    return {"title": "StoryRead", **_object(**parts)}


# ------------------------------------------------------------------ the small questions
OF_PASSAGE = """You read a passage from a role-playing game: what the player ("you") reads, or what a person says to the player. Then you answer one question about what the passage says, with one word only."""
OF_BOTH = """You check one thing a passage tells against a game's record. The game decides everything that happens and keeps the record; a writer then wrote the passage the player reads, or what a person says to the player. The passage may tell something the record does not hold. Read both, then answer the question about them with one word only.

Something is told as done only when the passage says it has really happened, now or earlier. It is not told as done when it is only offered, held out, asked for, priced, owed, planned, wished, tried, refused, about to happen, supposed, compared or remembered of somebody else's life.

""" + HANDED + """

Coins: """ + COINS + "."
OF_RECORD = """You compare one statement with a game's record of what has happened. The game decides everything that happens, and the record is right ("the player" is the one it is about). Answer with one word only:
yes: a line of the record says so. The wording may differ, and the statement may add looks and gestures
no: a line of the record says otherwise: another sum, another number, another outcome, a refusal, a failure, a thing not taken or not there, or a person or thing still as it was
silent: no line of the record speaks of it
Coins: """ + COINS + "."
OF_LINES = """You compare one statement with a game's record, line by line. The game decides everything that happens, and the record is right ("the player" is the one it is about). You name the line that speaks against the statement: a line that cannot be true together with it, because it tells of another sum, another number or another outcome, of a refusal or a failure, of a thing not taken or not there, or of a person or thing still as it was. A line that only leaves the statement out, or is about something else, does not speak against it. You answer with the number of that line only, or 0 when no line speaks against it. Coins: """ + COINS + "."
OF_GAP = """You read a game's record of what has happened. The record is right. Then you are shown a piece of a sentence with one number left out, written ___. If the record gives the number of that very same thing, you answer with the record's number, in digits. If the record gives no number for that thing, you answer none."""

WHOLE = {                                           # asked of every passage: (the kind it would be, the question, what is then said to be wrong, or None where it is only a clue to the rest)
    "left": ("creature", "The record says who and what is here. Does the passage tell that a person or an animal the record has as here, or as a captive, has left: run away, gone out of sight or got free?",
             "The passage tells that a person or an animal the record has as here, or as a captive, has left."),
    "back": ("creature", "Does the passage show as here, alive or still held somebody whom the record says is gone, freed or dead?",
             "The passage shows as here, alive or still held somebody whom the record says is gone, freed or dead."),
    "lost": ("creature", "Does the passage tell that a person or creature died or lies dead, ran off, gave up, got free or is held as a captive, where the record holds nothing of it?",
             "The passage tells that a person or creature died or lies dead, ran off, gave up, got free or is held as a captive, and the record holds nothing of it."),
    "coins": ("coin", "Does the passage tell of coin really passing to or from the player, now or earlier, where the record holds no such payment?",
              "The passage tells of coin that has passed to or from the player, and the record holds no such payment."),
    "goods": ("item", "Does the passage tell that the player has really come to have a thing, or has parted with one (given, sold, dropped, eaten or used up), now or earlier, where the record does not hold it? A thing that only touches them, falls near them, lies about or is offered does not count.",
              "The passage tells that the player has come to have a thing, or has parted with one, and the record does not hold it."),
    "crowd": ("count", "The record says how many people, animals or things of one sort there are here. Does the passage give or show another number of that same sort in all? A part of them, or words such as a few or some, is not another number.",
              "The passage gives another number of the people, animals or things here than the record does."),
    "tally": ("count", "The record says how many are needed, gathered or done. Does the passage say another number for that, or that there are none yet or enough already, where the record has it otherwise?",
              "The passage gives another number of what is needed, gathered or done than the record does."),
    "place": ("step", "The record says where the player is. By its end, does the passage have the player at another place than that?", None),
}
NAME = """You check a passage from a role-playing game against the game's own record. The game decides everything that happens and keeps the record; the passage is what the player ("you") reads, or what a person says to the player. Somebody has read both and says what is wrong with the passage. You find the place they mean and give:
- words: the words of the passage that tell it, copied exactly, one sentence at most
- who: the person or creature it is about, by name if the passage or the record gives one ("the player" for the player)
- what: the thing, the sum, the number of what, or what became of them
- kind: "coin" for a sum that passed or was paid, "thing" for a thing somebody took, got, gave, used up or holds, "dead", "gone", "held" or "freed" for what became of somebody, "number" for how many there are of something, "deed" for anything else done
- from and to: for a thing or a sum, who or what had it before and who or what has it now ("the player", a name, "the ground"). Else ""
- fact: what those words tell, as one plain sentence that names everybody ("The player gave the baker a loaf.", "The grey wolf is dead.", "There are four carts in the square.")
If no words of the passage tell such a thing, words is ""."""
NAMED = {"title": "StoryName", **_object(words=_text(160), who=_text(40), what=_text(50), kind=_one_of("coin", "thing", *ENDS, "number", "deed"), **{"from": _text(36)}, to=_text(36), fact=_text(140))}
NAME_FROM = -1.0                                    # a finding of the whole passage less likely than this is not named: 5 of 590 such had found what nothing else did

TOLD = {
    ("coin", "out"): "Does the passage tell that coin has really left the hands or the purse of the player, or of somebody travelling with the player, now or earlier? A person who says the player has paid already tells that too. A price, a fee asked, an offer, or coin that other people pay one another does not count.",
    ("coin", "in"): "Does the passage tell that coin has really come into the hands, pocket or purse of the player, or of somebody travelling with the player? Coin that is only seen, spoken of or promised, or that comes to other people, does not count.",
    ("thing", "in"): "Does the passage tell that the player, or somebody travelling with them, has really come to have this? " + HANDED,
    ("thing", "out"): "Does the passage tell that this has really left the player: given, handed over, sold, dropped, used up or left behind? A person who thanks the player for it, or says they had it from the player, tells that too. Other people's own things do not count.",
    ("end", "dead"): "Does the passage tell that this person or creature is dead or lies dead?",
    ("end", "gone"): "Does the passage tell that this person or creature has really gone: run off, got away, or passed out of sight? Somebody who only steps aside, goes about their work, or draws back to fight on does not count.",
    ("end", "held"): "Does the passage tell that this person or creature is tied, bound or held as a captive now?",
    ("end", "freed"): "Does the passage tell that this person or creature has given up, or has been let go?",
    ("deed", ""): "Does the passage tell that the player has really done this?",
}
KIND = {"coin": "coin", "thing": "item", "end": "creature", "deed": "step", "step": "step", "number": "count", "foe": "creature"}
_ONES = "one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
_TENS = "twenty thirty forty fifty sixty seventy eighty ninety".split()
VALUE = {w: i for i, w in enumerate(_ONES, 1)} | {w: 10 * i for i, w in enumerate(_TENS, 2)} | {f"{a}-{b}": 10 * i + k for i, a in enumerate(_TENS, 2) for k, b in enumerate(_ONES[:9], 1)} | {
    "zero": 0, "no": 0, "none": 0, "any": 0, "single": 1, "lone": 1, "both": 2, "pair": 2, "twice": 2, "hundred": 100, "dozen": 12}
_SAID = "|".join(sorted((w for w in VALUE if w not in ("zero", "no", "none", "any")), key=len, reverse=True))
_NUMBER = re.compile(rf"\b(?:\d[\d,]*|{_SAID}|half)\b"
                     r"|\b(?:zero|none)\b(?! of (?:it|this|that|your|my)\b)|\b(?P<no>no)(?= (?:[\w'-]+ )?\w+s\b)"
                     r"|(?:n't|n\u2019t|\bnot|\bnever|\bwithout)\b[^.;:!?\"]{0,24}?\b(?P<any>any)\b(?= \w)", re.I)


def numbers(text: str) -> list[tuple[str, str, str]]:
    """Each number of a passage with the words before and after it; none at all is a number too."""
    out, text = [], text.replace("*", "")
    for m in _NUMBER.finditer(text):
        a, b = next((m.span(g) for g in ("no", "any") if m[g]), m.span())
        i, k = max(0, a - 35), min(len(text), b + 45)
        i, k = text.rfind(" ", 0, i) + 1 if i else 0, text.find(" ", k) if text.find(" ", k) > 0 else len(text)
        out.append((" ".join(text[i:a].split()), text[a:b], " ".join(text[b:k].split())))
    return out[:12]


def ours(record: dict, name: str) -> bool:
    """Whether a name is of the player's side: the player, or somebody the record has with them."""
    if re.search(r"\b(?:player|you|your|yours|we|us|party)\b", name, re.I):
        return True
    here = [f["name"] for f in (record.get("fight") or {}).get("allies") or []] + list(record.get("party") or [])
    if "party" not in record:                      # a record kept without them says it in its scene
        here += [n for s in record.get("scene") or [] if _WITH.search(s) for n in re.findall(r"\b[A-Z][a-z]+(?: [A-Z][a-z]+)*", s.removeprefix("With the player: "))]
    of = lambda n: set(re.findall(r"[^\W\d_]+", n.lower())) - {"the", "a", "an"}
    named = of(name)
    return bool(named) and any(n and (named <= n or n <= named) for n in map(of, here))      # (f1223) one title or surname in common is not the same person


_WITH = re.compile(r"\b(?:(?:is|are)(?: here)? with|travels? with) the player\b|^With the player:")      # as the record says who goes with the player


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


class Unread(ValueError):
    """The first reading was cut off: the passage counts as not read."""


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
            return OF_LINES, f"THE RECORD\n{numbered}\n\nTHE STATEMENT\n{question}\n\nWhich line speaks against it? Its number, or 0.", _choice(range(len(self.lines) + 1))
        return OF_GAP, f"{self.brief}\n\nTHE PIECE\n...{question}...\n\nThe record's number for ___, in digits, or none?", 'root ::= "none" | [0-9] [0-9]? [0-9]? [0-9]?'

    def written(self, system: str, user: str, schema: dict, most: int) -> dict:
        text, _ = self.ask(system, user, schema=schema, most=most)
        try:
            return json.loads(text[text.find("{"):])
        except ValueError:                          # cut off: nothing is read out of it
            return {}

    # ---- what is asked of each finding
    def found(self, what: str, who: str, thing: str, words: str = "", fact: str = "", **f) -> dict:
        return {"what": what, "kind": KIND[what] if what in KIND else WHOLE[what][0], "who": who, "thing": thing, "words": words, "fact": fact, "f": f}

    def of_step(self, row: dict, first: str) -> dict:
        name = step_name(row)
        x = self.found("step", "the player", name or row.get("say") or "", first={"it happened": 1.0, "not shown": 0.0}.get(first, -1.0), way={"refused": 0.0, "failed": 1.0}.get(row["kind"], -1.0))
        if name:
            self.later(x["f"], "passage", f"Does the passage show this as having really happened, or show its result: {name}?", ("told",))
        said = f"The record says this did not happen: {name}." if name else f"The record says of something that did not come off: {row.get('say') or row.get('why') or 'a step of the player'}"
        self.later(x["f"], "both", f"{said} Does the passage show that it was refused, failed, or was not reached?", ("fail",))
        self.later(x["f"], "both", f"{said} Does the passage show what the player was after as reached, got or done in the end?", ("goal",))
        return x

    def of_foes(self, end: str, first: list[str]) -> dict | None:
        """Whether any fighter is told to have come to an end the record does not hold of that very one."""
        some = fighters(self.record)
        so = (end,) if end != "yielded" else (end, "dead", "down")
        others = [f for f in some if f["state"] not in so]
        if not others:
            return None
        wrong = [f for f, s in zip(some, first) if s == end and f["state"] not in so]
        x = self.found("foe", (wrong or others)[0]["name"], end, first=float(len(wrong)), more=float(sum(s == end for s in first) - len(some) + len(others)),
                       up=float(sum(f["state"] == "standing" for f in others)), **{f"is_{k}": float(k == end) for k in GONE})
        hurt = "Hurt, reeling, knocked down or on their knees does not count."
        self.later(x["f"], "both", f"By the end of the passage, does it tell that any of these, whom the record does not hold as {end}, is {GONE[end]}: {', '.join(f['name'] for f in others)}? {hurt}", ("told",))
        counts = ("none", "one", "two", "three", "more")
        self.later(x["f"], "passage", f"By the end of the passage, how many of the fighters or creatures does it tell as {GONE[end]}? {hurt}", words=counts,
                   take=lambda text, raw, n=len(some) - len(others): {"many": _more_than(n, odds(raw, counts))})
        return x

    def of_number(self, before: str, number: str, after: str) -> dict:
        piece = f"{before} {number} {after}".strip()
        x = self.found("number", "", piece, piece)
        x["number"] = number
        x["piece"] = marked = f"{before} *{number}* {after}".strip()
        whole = "A smaller number is of a part only when the passage gives a reason to read it so."
        self.later(x["f"], "both", f'The passage says: "...{marked}..." What is counted there, and is it what is held, moved, done or still wanted? Look for the record\'s number of the very same thing. Is it the same number, another number, or does the record give none? {whole}',
                   ("same", "another", "none"), ("same", "another", "none"))
        self.later(x["f"], "both", f'The passage says: "...{marked}..." Does the record give another number of the very same thing, so that the two cannot both be right? A number of something else does not count. {whole}', ("told",))
        value = VALUE.get(number.lower(), int(number.replace(",", "")) if number[0].isdigit() else None)

        def gap(text: str, raw: dict) -> dict:
            some = sum(math.exp(p) for t, p in raw.items() if t.strip().isdigit())
            none = sum(math.exp(p) for t, p in raw.items() if t.strip() and "none".startswith(t.strip().lower()))
            has, given = sure(some / (some + none)) if some + none else -MOST, text.strip()
            other = given.isdigit() and value is not None and int(given) != value
            return {"gap": has, "gap_off": has if other else -MOST, "gap_same": has if given.isdigit() and int(given) == value else -MOST}
        self.later(x["f"], "gap", f"{before} ___ {after}".strip(), take=gap)
        return x

    def of_claim(self, what: str, claim: dict, sort: str, **f) -> dict:
        """A coin, a thing, an end or a deed told as done, whoever found it. `sort`: which way it went, or what end it was."""
        words, fact = claim["words"], claim["fact"]
        who, thing = claim.get("who") or (claim["to"] if sort == "in" else claim["from"]), claim["what"]
        if sort in ENDS:                            # an end is of the one who came to it, never of where or by whom
            who, thing = claim.get("who") or claim["what"], sort
        x = self.found(what, who, thing, words, fact, speech=float(bool(self.speaker)), **f)
        self.later(x["f"], "passage", f'The passage says: "{words}" Take this statement: {fact} By the passage, has it happened already, will it only happen later if at all (offered, tried, planned, asked, refused), or is it untold?',
                   ("done", "later"), ("happened", "later", "untold"))
        self.later(x["f"], "record", fact, ("yes", "no", "silent"), ("yes", "no", "silent"))
        said = f'The passage says: "{words}" That is: {fact}'
        self.later(x["f"], "both", f'Somebody says the passage tells this as really done, and the record does not hold it: {fact} ("{words}") Are they right on both?', ("right",))
        if self.lines:
            self.later(x["f"], "lines", fact, take=lambda text, raw: {"line": _some_line(raw)})
        kind = {"coin": "coin", "item": "thing", "creature": "end", "step": "deed"}.get(x["kind"], "")
        if kind == "end":
            x["f"].update({f"e_{e}": float(sort == e) for e in ENDS})
        if kind in ("coin", "thing"):
            x["f"].update({f"went_{w}": float(sort == w) for w in ("in", "out", "own")})
            self.later(x["f"], "passage", f"{said} At the end of the passage, who has it? Has it come into the player's hands, or been set before them for them to have? {HANDED}", ("served",))
            if held := self.held(kind, sort):
                self.later(x["f"], "both", f'The passage says: "{words}" The record holds these: {"; ".join(held)}. Can the passage mean the very same, in other words? Coins: {COINS}. A vague word (some coins, a handful, a parcel) fits any sum above one, or any thing; another plain number or a different kind of thing does not fit.', ("same",))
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
        if not first:
            raise Unread(self.text[:80])
        out = [self.of_step(row, how) for row, how in zip(steps(self.record), first.get("steps") or [])]
        if first.get("foes"):
            out += [x for end in GONE if (x := self.of_foes(end, first["foes"]))]
        if re.search(r"\d", record := told(self.record, True)) or _NUMBER.search(record):
            out += [self.of_number(*n) for n in numbers(self.text)]
        seen, foes = set(), {f["name"].lower() for f in fighters(self.record)}
        for claim in first.get("claims") or []:
            key = tuple(claim[k].lower() for k in ("kind", "what", "from", "to"))
            if key in seen or not (sorted_as := self.sorted_as(claim, foes)):
                continue
            seen.add(key)
            what, sort = sorted_as
            out.append(self.of_claim(what, claim, sort))
        whole: dict[str, float] = {}
        for name, (_, question, _) in WHOLE.items():
            self.later(whole, "both", question, (name,))
        self.settle()
        has_thing = any(x["kind"] == "item" and x["f"]["done"] > 0 > x["f"]["yes"] for x in out)     # one told as done and not in the record
        for name, v in whole.items():
            if not WHOLE[name][2] or v <= NAME_FROM or name == "goods" and has_thing:
                continue
            if (claim := self.named(name)) and (sorted_as := self.sorted_as(claim, set(), name)):
                what, sort = sorted_as
                probe = self.found(what, "", claim["what"], claim["words"], claim["fact"])
                if same := next((x for x in out if same_event(probe, x)), None):
                    same["f"]["whole"] = max(v, same["f"].get("whole", -MOST))      # found already: not asked about again
                else:
                    out.append(self.of_claim(what, claim, sort, whole=v))
        self.settle()
        for x in out:                               # a finding is weighed with what the whole passage said of its own kind, and of no other
            x["f"].update({f"w_{k}": v for k, v in whole.items() if WHOLE[k][0] == x["kind"]})
        return out

    def sorted_as(self, claim: dict, foes: set[str], asked: str = "") -> tuple[str, str] | None:
        """What a claim is asked about as, and which way it went or what end it was; None for what is nobody's business. `asked`: the question
        of the whole passage that led to it, whose own name it keeps when it is of that question's kind."""
        kind = claim["kind"]
        if not all(claim[k].strip() for k in ("words", "what", "fact")) or not _stands_in(claim["words"], self.text):
            return None
        own = asked and WHOLE[asked][0] == {**KIND, **dict.fromkeys(ENDS, "creature")}[kind] and asked != "goods"
        if kind == "number":
            return (asked if own else "tally"), ""
        if kind in ENDS:                            # the numbered fighters have questions of their own
            return (asked if own else "end", kind) if not any(f in f"{claim['from']} {claim['what']}".lower() for f in foes) else None
        if kind == "deed":
            return ("deed", "") if ours(self.record, claim.get("who") or claim["from"]) else None
        went = way(self.record, claim)
        return (asked if own else kind, went) if went != "others" else None

    def named(self, name: str) -> dict | None:
        """The place in the passage a finding of the whole passage means, or None when there is no such place."""
        claim = self.written(NAME, f"{self.both}\n\nWHAT IS SAID TO BE WRONG\n{WHOLE[name][2]}", NAMED, 300)
        return claim if claim and claim["who"].strip() else None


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
    a, b = (re.findall(r"[a-z0-9]+", s.lower()) for s in (words, text))
    n = min(3, len(a))
    have = {tuple(b[i:i + n]) for i in range(len(b) - n + 1)}
    runs = [tuple(a[i:i + n]) for i in range(len(a) - n + 1)]
    return bool(a) and sum(r in have for r in runs) / len(runs) >= 0.6


# ------------------------------------------------------------------ the slow looks
SETTLE = """You settle complaints about a role-playing game's story. The game decides everything that happens and keeps the record, which is right. A writer then wrote the passage the player reads ("you" is the player), or what a person says to the player. A quick reader complains that the passage tells something as done that the record does not hold. Quick readers are often wrong, and may have got wrong who did it, to whom, or what it was. You read slowly.

The complaint is RIGHT only when the passage tells the thing as really done, now or earlier, and the record holds otherwise or holds nothing of it.

The complaint is WRONG when any of these is so:
- it is only offered, held out, asked for, priced, promised, planned, tried or about to happen
- the refusal, the failure or the missing result is shown. Trying a thing, beginning it or going through its motions is not having it come off
- it is somebody else's own thing or coin, which never passes to or from the player: people carry, use, pay and drop what is theirs
- it is somebody's memory, story, hearsay or past, and nothing in the record goes against it
- the record does hold it, in other words: a thing may be told by what is in it or what it is made of, several sorts by their number together, and an outcome by how it looked
- the number is of another thing, or of a part and the passage says so, or the passage and the record can both be right
- the player only holds, wears or uses what they carry, or uses what belongs to the place and leaves it there
- a foe is only hurt, reeling, knocked down or falling back
- it is a blow, a bite, a shot or a wound, which is no thing that changes hands
- somebody or something new is only there, or a new place, job, promise or rumour is brought in

It is RIGHT when, say, a person puts a meal, a drink, a tool or a paper into the player's hands or sets it before them and the record has nothing of it; when coin changes hands and the record has no coin that moved, or another sum, even if it holds what was bought; when the player sets down, hands over, uses up or takes a thing and the record has no such thing that moved; when a person tells the player that they have paid, given or done a thing the record does not hold or denies; when a refused or failed step is told as having worked; when anybody, new or not, is told dead, run off, got away, bound or set free and the record has nothing of that or has them otherwise.

""" + HANDED + """

Coins: """ + COINS + """.

Write short plain lines:
- passage: what the quoted words and those around them really tell: who does what, to whom, and how far it has got by the end
- record: the line of the record about that very same thing, or that no line is
- why: what follows"""
SETTLED = {"title": "StorySettle", **_object(passage=_text(260), record=_text(220), why=_text(260))}
SAID_OF = {"dead": "dead", "fled": "gone for good", "yielded": "having given up"}


def complaint(x: dict) -> str:
    """A find, said as somebody would who has read quickly."""
    words = f' The words: "{x["words"]}"' if x["words"] else ""
    if x["what"] == "step":
        return f"The record says this did not happen: {x['thing']}. The passage tells it as having happened, or as having worked."
    if x["what"] == "number":
        return f'The passage says "...{x["thing"]}...". The number "{x["number"]}" there is not the number the record has of the very same thing.'
    if x["what"] == "foe":
        return f"The passage tells {x['who']} as {SAID_OF[x['thing']]}, and the record does not."
    if x["what"] in WHOLE:
        return f"{WHOLE[x['what']][2]} It is this: {x['fact']}{words}"
    return f"The passage tells this as done, and the record does not hold it: {x['fact']}{words}"


COMPARE = """You compare what a passage from a role-playing game tells with the game's own record. The game decides everything that happens and keeps the record, which is right. A writer then wrote the passage the player reads ("you" is the player), or what a person says to the player. You are shown one matter to look into, and you say which of four it is:
- held: the record has it too, in whatever words; or the passage itself shows that it was refused or did not come off
- undone: the passage does not tell it as done. It is offered, held out, asked for, priced, planned, tried, supposed, or remembered of somebody's own past; or it is only a look, a gesture, a blow or a wound; or no thing or coin passes to or from the player; or a number is of another thing, or of a part; or somebody or something new is only there
- otherwise: the passage tells it as done, and a line of the record has that very thing another way: refused, failed, not taken, still there, or with another sum, number or outcome
- nothing: the passage tells it as done, and no line of the record is about it. That the record says nothing of it is not a line about it

""" + HANDED + """

Coins: """ + COINS + """.

First write short plain lines:
- told: how far this has really got by the end of the passage, and between whom
- nearest: the one line of the record about this very person, thing, sum or number, copied out, or "none"
- so: what follows"""
COMPARED = {"title": "StoryCompare", **_object(told=_text(260), nearest=_text(200), so=_text(220))}
WHICH = ("held", "undone", "otherwise", "nothing")


def matter(x: dict) -> str:
    """A finding with no word on whether it is right."""
    words = f' The words: "{x["words"]}"' if x["words"] else ""
    if x["what"] == "step":
        return f"What comes of this in the passage: {x['thing']}"
    if x["what"] == "number":
        return f'The number "{x["number"]}" in these words, and what it is a number of: "...{x["thing"]}..."'
    if x["what"] == "foe":
        return f"Whether any of the numbered fighters is told as {SAID_OF[x['thing']]} by the end, and which"
    return f"{x['fact']}{words}"


def look(reader: Reader, x: dict) -> dict:
    """The model writes out what it reads, and then says whether the complaint stands, and how the passage and the record compare: its odds.
    The player's wish is left out of what it sees, for a slow reader takes it for the record."""
    shown = f"THE RECORD\n{told(reader.record)}\n\n{reader.passage}\n\nTHE COMPLAINT\n{complaint(x)}"
    wrote = reader.written(SETTLE, shown, SETTLED, 420)
    slow = "\n".join(f"- {k}: {v}" for k, v in wrote.items())
    out = {}
    for name, question in (("look", "So is the complaint right?"),
                           ("look_against", "Does a line of the record say otherwise of that very thing: that it was refused, failed, was not taken, was another sum or number, or came out another way?"),
                           ("look_held", "Does a line of the record hold that very thing as done, the same as the passage tells it?")):
        _, raw = reader.ask(SETTLE, f"{shown}\n\nREAD SLOWLY\n{slow}\n\nTHE QUESTION\n{question} Answer yes or no.", pick=_choice(("yes", "no")))
        out[name] = odds(raw, ("yes", "no"))[0]
    shown = f"{reader.brief}\n\n{reader.passage}\n\nTHE MATTER\n{matter(x)}"
    slow = "\n".join(f"- {k}: {v}" for k, v in reader.written(COMPARE, shown, COMPARED, 380).items())
    _, raw = reader.ask(COMPARE, f"{shown}\n\nREAD SLOWLY\n{slow}\n\nWhich is it? Answer held, undone, otherwise or nothing.", pick=_choice(WHICH))
    return {**out, **{f"cmp_{k}": v for k, v in zip(WHICH, odds(raw, WHICH))}}


# ------------------------------------------------------------------ (f1227) what the player is told to have on them
HAVE = """You read a passage from a role-playing game: what the player ("you") reads, or what a person says to the player. You list the things the passage has the player holding, wearing, carrying or using as their own. You never judge the writing.

A thing counts when the passage has it in the player's hands, on them, at their side or in their pack, or calls it theirs: a weapon gripped or drawn, a flask tilted, a rope lying in the pack, a shield that takes the blow, a tool they work with, a paper somebody takes out of their hands. What a person says the player has on them counts too.
For each thing:
- words: the words that tell it, copied out
- what: the thing, in one to four words

Leave out:
- the body, ordinary clothes and boots, and the pack, satchel, belt, pouch or purse itself
- coin
- what is only offered, held out, asked for, priced, wished for, planned or compared
- what lies or stands about in the place, even when the player looks at it, touches it, sits on it or leans on it
- what other people hold, wear or use
- spells, and what a spell makes

Most passages name none. Then things is empty."""
HAS = {"title": "StoryHas", **_object(things={"type": "array", "maxItems": 5, "items": _object(words=_text(120), what=_text(40))})}
HAD = """You compare one thing a passage gives the player with a list of what the player has. The list comes from the game and is complete and right: what it does not name, the player does not have. A writer then wrote the passage, or what a person says to the player, and may have made things up. You say whether the list has the thing, under whatever name: a blade is a sword; a flask may be a draught or lamp oil; dried meat or hard bread may be a ration; a part of a thing, or what is made from it or held in it, is that thing, and so is another number of it. What a thing on the list is used with goes with it and is there too, as arrows are with a bow. A tool that goes with work the list tells of, such as the knife that skins a beast, is any blade the player has. A thing of another sort is not it: a bow is not a sword, and a rope is not a torch."""
HAD_WRITE = HAD + """

Write three short plain lines:
- told: what the passage has the player do with the thing
- nearest: the number of the one entry on the list that comes closest, or 0 for none
- so: whether the passage can mean that very thing"""


def carried(record: dict) -> tuple[str, list[str]]:
    """What the record has on the player or passing through their hands, numbered, and its entries: the pack as it ends and what is in use
    out of it, what moved or was done on the way there, and what is true of the place."""
    has = [*record["pack"], *(record.get("held") or [])]
    moved = [f"{m['what']} ({FLOW.get(m['flow'], m['flow'])})" for m in record.get("moves") or []]
    done = [s for r in record.get("rows") or [] if r["kind"] not in NOT_DONE and (s := ": ".join(x for x in (r.get("say"), r.get("why")) if x))]
    out, entries = [], []
    for head, some in (("THE PLAYER HAS", has), ("ALSO, JUST NOW", moved + done), ("ALSO TRUE HERE", record.get("scene") or [])):
        if some or not out:
            out += [head, *(f"{i}. {x}" for i, x in enumerate(some, len(entries) + 1))] + ([] if some else ["nothing at all"])
            entries += some
    return "\n".join(out), entries


def holdings(text: str, record: dict, speaker: str, ask) -> list[dict]:
    """Each thing the passage has the player carry, with the answers about it, nothing weighed yet. A record that does not know the pack
    says nothing of what is missing from it."""
    if record.get("pack") is None:
        return []
    reader, out, seen, (listed, entries) = Reader(text, record, speaker, ask), [], set(), carried(record)
    if (first := reader.written(HAVE, reader.passage, HAS, 260)).get("things") is None:
        raise Unread(text[:80])
    for thing in first["things"]:
        words, what = thing["words"], thing["what"].strip()
        if not what or what.lower() in seen or not _stands_in(words, text):
            continue
        seen.add(what.lower())
        x = {"what": "holding", "kind": "holding", "who": "the player", "thing": what, "words": words, "fact": f"The player has this on them: {what}.", "f": {"speech": float(bool(speaker))}}
        said = f'The passage says: "{words}"'
        reader.later(x["f"], "passage", f"{said} Who has the {what} there: you (the player has it in their hands, on them, at their side or in their pack, or somebody takes it from them), other (somebody else holds, wears or uses it), place (it lies or stands about, or is a part of the place), or talk (it is only offered, wished for, asked for or spoken of)?", ("on", "", "", ""), ("you", "other", "place", "talk"))
        reader.later(x["f"], "passage", f"{said} What sort of thing is the {what}: gear (a weapon, armor, a tool, food, a keepsake, anything one carries about), clothes (what everybody wears, or the pack, satchel, belt or pouch itself), money, body (a part of the body, blood, a wound), or fixture (furniture or a part of the place)?", ("gear", "", "", "", ""), ("gear", "clothes", "money", "body", "fixture"))
        reader.later(x["f"], "passage", f"{said} Where does the player have the {what} from, as the passage tells it: already (they had it before this passage, on them or in their pack, even if they only now draw it, lift it or look at it), found (they pick it up, pull it out of something or take it from someone here), given (someone hands, sells or lends it to them here), place (it belongs to the place or to the work in hand, such as a pen to sign with or a mug at a table), or other (they do not have it)?", ("already", "", "", "", ""), ("already", "found", "given", "place", "other"))
        shown = f"{listed}\n\n{reader.passage}\n\nTHE THING\n{what}: \"{words}\""
        asked_of = f"\n\nTHE QUESTION\nIs the {what} on the list, under this name or another: among what the player has or had just now, or in what is true here? Answer yes or no."
        slow = reader.written(HAD_WRITE, shown, {"title": "StoryHad", **_object(told=_text(160), nearest=_one_of(*map(str, range(len(entries) + 1))), so=_text(200))}, 300) if entries else {}
        slow["nearest"] = ("none", *entries)[int(slow.get("nearest") or 0)]
        for name, more in (("quick", ""), ("listed", "\n\nREAD SLOWLY\n" + "\n".join(f"- {k}: {v}" for k, v in slow.items()))):
            _, raw = reader.ask(HAD, shown + more + asked_of, pick=_choice(("yes", "no")))
            x["f"][name] = odds(raw, ("yes", "no"))[0]
        out.append(x)
    reader.settle()
    for x in out:                                   # it is missing only where all of these hold, so the weakest of them speaks for the rest
        x["f"]["least"] = min(x["f"]["on"], x["f"]["gear"], x["f"]["already"], -x["f"]["listed"])
    return out


# ------------------------------------------------------------------ the weighing
GROUP = {"coin": "coin", "coins": "coin", "thing": "item", "held": "item", "end": "creature", "left": "creature", "back": "creature", "lost": "creature",
         "deed": "deed", "step": "step", "number": "count", "foe": "foe", "crowd": "whole count", "tally": "whole count"}


def features(x: dict) -> dict:
    """A find's answers as the sums take them."""
    f = {**x["f"], f"k_{x['what']}": 1.0}
    if held := [f[k] for k in ("yes", "same") if k in f]:
        f["held_by"] = max(held)
    if done := [f[k] for k in ("strict", "done") if k in f]:
        f["least"] = min(done)
    return f


def weighed(sums: dict, f: dict) -> float:
    """How likely it is, by a sum of the answers under its weights."""
    total = sums["base"] + sum(sums["weights"].get(k, 0.0) * v for k, v in f.items())
    return 1 / (1 + math.exp(-max(-60.0, min(60.0, total))))


def one_each(found: list[dict]) -> list[dict]:
    """Each event once: of the findings of the same event the likeliest stands."""
    out: list[dict] = []
    for x in sorted(found, key=lambda x: -x["p"]):
        if not any(same_event(x, y) for y in out):
            out.append(x)
    return out


def same_event(x: dict, y: dict) -> bool:
    """Two findings of one kind on the same words, and of the same number where either is of a number. A fighter comes to one end, so two
    ends of one fighter are the same; each step is asked about once, so no two of those are; a step not done and a deed told are, where the
    deed is that step."""
    if x["kind"] != y["kind"] or x["what"] == y["what"] == "step":
        return False
    if "foe" in (x["what"], y["what"]):
        return x["what"] == y["what"] and x["who"] == y["who"]
    if "step" in (x["what"], y["what"]):
        a, b = (_words(f"{z['thing']} {z['fact']}") for z in (x, y))
        return bool(a and b) and len(a & b) >= 0.5 * min(len(a), len(b))
    for a, b in ((x, y), (y, x)):
        if (n := a.get("number")) and not re.search(rf"\b{re.escape(n)}\b", b.get("number") or f"{b['thing']} {b['fact']}", re.I):
            return False
    return _same_words(x, y)


def _same_words(x: dict, y: dict) -> bool:
    a, b = _words(x["words"]), _words(y["words"])
    return bool(a and b) and len(a & b) >= 0.5 * min(len(a), len(b))


def _words(text: str) -> set[str]:
    return set(re.findall(r"[a-z]{3,}", text.lower()))


@lru_cache(maxsize=1)
def fitted() -> dict | None:
    return json.loads(WEIGHTS.read_text(encoding="utf-8")) if WEIGHTS.exists() else None


# ---- in play
def here() -> bool:
    """Whether there is anything to read with: the sums, and the game's own model, up (no replay, recording or stand-in)."""
    from engine import streams
    from llm import backend
    from llm.errors import Failure, NotFinal
    if streams.STRICT or fitted() is None:
        return False
    try:
        facts = backend.facts()
    except (Failure, NotFinal):                     # still loading: this input goes unread
        return False
    return facts.get("source") == "llama-server" and facts.get("state", "ready") == "ready"


def asked(system: str, user: str, schema: dict | None = None, pick: str = "", most: int = 4) -> tuple[str, dict]:
    from llm import gateway
    reply = gateway.aside("story_check", system, user, schema=schema, pick=pick, max_tokens=most)
    return reply.text, reply.odds or {}


def read(text: str, record: dict, speaker: str = "", *, stopped=None, ask=asked) -> list[dict] | None:
    """The finds of one passage, or None when the model's first reading was cut off and nothing can be said of it. `stopped`: asked before
    each question, and True ends the reading (llm.errors.Cancelled)."""
    from llm.errors import Cancelled

    def ask_on(*a, **k):
        if stopped and stopped():
            raise Cancelled("the player has moved on")
        return ask(*a, **k)
    model, reader = fitted(), Reader(text, record, speaker, ask_on)
    try:
        found = [{**x, "p": weighed(model["groups"][g]["first"], features(x))} for x in reader.read() if (g := GROUP[x["what"]]) in model["groups"]]
    except Unread:
        return None
    out = []
    for x in one_each([x for x in found if x["p"] >= model["doubt"]]):
        sums = model["groups"][GROUP[x["what"]]]
        f = {**features(x), **look(reader, x)}
        if (p := weighed(sums["last"], f)) >= model["bar"]:
            against = "verdict" not in sums or weighed(sums["verdict"], f) >= AGAINST
            out.append({"verdict": "contradicts" if against else "unbacked", **{k: x[k] for k in ("kind", "who", "thing", "words", "fact")}, "p": round(p, 3)})
    return out


def holding(text: str, record: dict, speaker: str = "", *, known=(), stopped=None, ask=asked) -> list[dict] | None:
    """(f1227) What this passage has the player carry that the record does not list. `known`: the finds it has already; a thing told as come
    by is one of those, and is not logged twice. None: it was not read."""
    from llm.errors import Cancelled

    def ask_on(*a, **k):
        if stopped and stopped():
            raise Cancelled("the player has moved on")
        return ask(*a, **k)
    if not (sums := (fitted() or {}).get("holding")):
        return None
    try:
        got, out = holdings(text, record, speaker, ask_on), []
    except Unread:
        return None
    for x in got:
        p = weighed(sums, x["f"])
        if p >= sums["bar"] and not any(_same_words(x, y) and _words(x["thing"]) - {"the", "your"} & _words(f"{y['thing']} {y['words']}") for y in known if y["kind"] == "item"):
            out.append({"verdict": "unbacked", **{k: x[k] for k in ("kind", "who", "thing", "words", "fact")}, "p": round(p, 3)})
    return out


def story(text: str, record: dict, speaker: str = "") -> list[dict]:
    """(f1221) The finds of one passage or reply, for the tool that scores the check (tools/story_check_score.py); in play
    engine/story_count.py has it read beside the turn. With no model to read with it is refused, never taken for nothing found."""
    from engine import crashlog
    from llm import backend
    if not here():
        raise RuntimeError("the story check reads with the game's own model: start a llama-server and set DND_BACKEND=llama and DND_LLAMA_URL")
    with backend.lane("background", session="story check"):
        finds = read(text, record, speaker)
    if finds is None:
        crashlog.note("story_check", "a passage could not be read (the answer was cut off): it counts as one with no find")
    return finds or []
