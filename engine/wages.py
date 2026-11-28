"""Wages grounded in an employer's terms and in the village work rules."""

import re
from pathlib import Path

from core import yamlio
from engine import addressing, clock, money, relevance

ROOT = Path(__file__).resolve().parent.parent
W = yamlio.safe_load((ROOT / "data" / "rules" / "work.yaml").read_text(encoding="utf-8"))


PLACEHOLDER_TASKS = {"task", "the task", "a task", "work", "a job", "the job", "job", "string", "short phrase"}
PAY_WORDS = re.compile(r"\b(pay|paid|wage|wages|coin|coins|copper|coppers|silver|gold|penny|pennies|reward|earn)\b", re.I)
TASK_WORDS = re.compile(r"\b(work|job|task|chore|chores|haul|carry|labou?r|help|clear|load|dig|chop|tend|mend|fetch|move)\b", re.I)
WAGE_TO_YOU = re.compile(r"\b(?:(?:i|we)(?:'ll| will| can| could| would)? (?:pay|give|offer) you|"
                         r"you(?:'ll| will| can| could)? (?:earn|get paid|be paid)|(?:the )?(?:job|work|shift) pays)\b")
DECLINES_PAY = re.compile(r"\b(?:unpaid|for free|for nothing|as a favou?r|without pay|no (?:pay|wages?)|"
                          r"(?:not|never|cannot|can't|won't|couldn't) (?:afford to )?pay|pay me|you pay)\b")
SMALL_NUMBERS = dict(zip("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split(), range(20)))
TENS = dict(zip("twenty thirty forty fifty sixty seventy eighty ninety".split(), range(20, 100, 10)))
COIN = "|".join(coin for coin, _, _ in money.VALUES)
COIN_COUNT = re.compile(rf"\b(?:(\d+|a|an|{'|'.join(SMALL_NUMBERS)})|({'|'.join(TENS)})(?:[ -]({'|'.join(SMALL_NUMBERS)}))?)\s+({COIN})s?\b")


def _wage_amount(line: str, minutes: int) -> int | None:
    """(c101) A single total (possibly in several coins) or a rate for the stated shift."""
    sums = list(COIN_COUNT.finditer(line))
    if not sums:
        if re.search(rf"\b(?:{COIN})s?\b", line):
            raise ValueError("the wage has no clear amount")
        return None
    total = 0
    previous = None
    for key in sums:
        if previous is not None and line[previous.end():key.start()].strip(" ,") not in ("", "and"):
            raise ValueError("give a single wage for this job")
        if re.search(r"\b(?:hundred|thousand|minus|half)\s+(?:and\s+)?$", line[:key.start()]):
            raise ValueError("state the full wage in coin")
        unit, tens, ones, coin = key.groups()
        if tens:
            count = TENS[tens] + SMALL_NUMBERS.get(ones, 0)
        else:
            count = int(unit) if unit.isdigit() else SMALL_NUMBERS.get(unit, 1)
        total += count * money.to_smallest(**{coin: 1})
        previous = key
    time = clock.time_words()["reading"]
    rate = re.match(rf"(?:\s+(?:coins?|pieces?))?(?:\s+(?:{'|'.join(time['rate'])})\s+|\s*/\s*)({'|'.join(time['units'])})\b",
                    line[sums[-1].end():])
    if rate:
        total, fraction = divmod(total * minutes, time["units"][rate.group(1)])
        if fraction:
            raise ValueError("the total wage must be a whole number of copper")
    return total


def promises_pay(speech: str, task: str = "") -> bool:
    line = speech.lower().replace("’", "'")
    if not PAY_WORDS.search(line) or DECLINES_PAY.search(line):
        return False
    if WAGE_TO_YOU.search(line):
        return bool(task_named(task, line) or TASK_WORDS.search(line)
                    or re.search(rf"\bif you\b|\byou to\b|\b(?:{COIN})s? to\b|\band (?:i|we)(?:'ll| will)\b", line))
    for sentence in addressing.clauses(line):
        for price in COIN_COUNT.finditer(sentence):
            doing = sentence[:price.start()].strip()
            if doing.endswith(" for"):
                doing = re.sub(r"^(?:please |(?:can|could|will|would) you )", "", doing[:-4]).strip()
                if undertakes(task, doing) or TASK_WORDS.match(doing):
                    return True
    return False


def task_words(task: str) -> list[str]:
    return [relevance.stem(w) for w in re.findall(r"[a-z]+", task.lower()) if w not in relevance.STOP and len(w) > 2]


def task_named(task: str, words: str) -> bool:
    action, *objects = task_words(task) or [""]
    spoken = set(task_words(words))
    return action in spoken and (not objects or bool(spoken.intersection(objects)))


def undertakes(task: str, deed: str) -> bool:
    """(c101) Match the action and what it is done to, before any location or instrument the worker mentions."""
    if not task or not deed:
        return False
    scope = r"\b(?:at|by|near|beside|behind|alongside|with|from|to|onto|into|for|in front of|next to)\b"
    subject = task_words(re.split(scope, task.lower(), maxsplit=1)[0])
    if not subject or relevance.stem(deed.split()[0]) != subject[0]:
        return False
    if len(subject) == 1:
        return task_named(task, deed)
    return subject[-1] in task_words(re.split(scope, deed.lower(), maxsplit=1)[0])[1:]


def asks_worker(task: str, line: str) -> bool:
    """(c101) A task requested of the listener, including a conditional invitation after the task is named."""
    for sentence in addressing.clauses(line):
        if undertakes(task, sentence.removeprefix("please ")):
            return True
        invitation = re.search(r"\b(?:(?:if|can|could|will|would) you|(?:need|want) you to|you (?:can|could|may|will))\b", sentence)
        if invitation:
            before, after = sentence[:invitation.start()].strip(), sentence[invitation.end():].strip()
            if task_named(task, after) or (not re.match(r"(?:i|we)\b", before) and task_named(task, before)):
                return True
    return False


def check_speech(speech: str, now: int, task: str = "") -> None:
    """(c101) Before words reach the player or the NPC's memory, check any explicit wage promised for work."""
    line = speech.lower().replace("’", "'")
    if promises_pay(line, task):
        terms(line, now)


def terms(line: str, now: int) -> tuple[int | None, int | None]:
    """(c101) Refuse a spoken wage outside the same range that bounds the recorded offer."""
    length = clock.stated(line, now)
    minutes = W["default_minutes"] if length is None else length
    pay = _wage_amount(line, minutes)
    if not W["min_minutes"] <= minutes <= W["max_minutes"]:
        raise ValueError("the offered shift is outside the available length")
    low, high = pay_range(minutes)
    if pay is not None and not round(low) <= pay <= round(high):
        raise ValueError(f"the stated wage for this shift must be between {round(low)} and {round(high)} copper")
    return pay, length


def pay_range(minutes: int) -> tuple[float, float]:
    fair = W["wage_per_hour"] * minutes / 60
    return fair * (1 - W["wage_spread"]), fair * (1 + W["wage_spread"])
