"""Game time. The clock counts minutes since the player first woke.

Every action costs time; the engine advances the clock, never the model.
All values here are tuning knobs.
"""
import re

WAKE_HOUR = 8
MINUTES_PER_DAY = 24 * 60

LOOK_MINUTES = 2
TALK_MINUTES = 2
OTHER_MINUTES = 5

PERIODS = [
    (0, "deep night"),
    (4, "before dawn"),
    (6, "dawn"),
    (8, "morning"),
    (11, "midday"),
    (13, "afternoon"),
    (17, "evening"),
    (20, "night"),
    (23, "deep night"),
]
PERIOD_NAMES = ["before dawn", "dawn", "morning", "midday", "afternoon", "evening", "night", "deep night"]
DARK_PERIODS = {"deep night", "before dawn", "night"}


def absolute(minutes: int) -> int:
    return WAKE_HOUR * 60 + minutes


def day(minutes: int) -> int:
    return absolute(minutes) // MINUTES_PER_DAY + 1


def hour(minutes: int) -> float:
    return (absolute(minutes) % MINUTES_PER_DAY) / 60


def period(minutes: int) -> str:
    h = hour(minutes)
    name = PERIODS[0][1]
    for start, label in PERIODS:
        if h >= start:
            name = label
    return name


def is_dark(minutes: int) -> bool:
    return period(minutes) in DARK_PERIODS


def minutes_until(minutes: int, target_period: str) -> int:
    """Minutes from now until the next start of target_period."""
    starts = sorted({s for s, label in PERIODS if label == target_period})
    now = absolute(minutes) % MINUTES_PER_DAY
    waits = [(s * 60 - now) % MINUTES_PER_DAY or MINUTES_PER_DAY for s in starts]
    return min(waits)


HOUR_WORDS = {w: i or 12 for i, w in enumerate(("twelve", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten",
                                           "eleven"))}


def hour_named(text: str) -> tuple[int | float, bool] | None:
    """(f687) The clock hour a line waits for ("until eight in the morning", "till 3 pm", "until noon"), 0-23, or None. A bare hour
    (no am or pm said) is the nearer of the two (minutes_until_hour). Returns (hour, bare). (f844) Also "until 8pm" and "till 8:30pm":
    the am or pm against the figure, and minutes past the hour as a part of it (8.5)."""
    import re
    m = re.search(r"\b(?:until|till|til)\s+(?:about\s+)?(noon|midnight|\d{1,2}|" + "|".join(HOUR_WORDS) + r")(?::([0-5]\d))?"
                  r"(?=[\s.,;:!?]|$|a\.?m\b|p\.?m\b)"
                  r"(?!\s+(?:of|minutes?|hours?|days?|more|or|bells?|turns?|rounds?)\b)\s*(?:o'?\s?clock)?\s*"
                  r"(am|a\.m\.|pm|p\.m\.|in the morning|in the afternoon|in the evening|at night)?", (text or "").lower())
    if not m:
        return None
    if m.group(1) in ("noon", "midnight"):
        return (12 if m.group(1) == "noon" else 0), False
    n = int(m.group(1)) if m.group(1).isdigit() else HOUR_WORDS[m.group(1)]
    if not 0 <= n <= 23:
        return None
    half = m.group(3) or ""
    late = half.startswith("p") or half in ("in the afternoon", "in the evening", "at night")
    if n < 12 and late:
        n += 12
    elif n == 12 and (half.startswith("a") or half in ("in the morning", "at night")):
        n = 0
    past = int(m.group(2) or 0)
    return (n + past / 60 if past else n), not half and n < 12


def minutes_until_hour(minutes: int, target: int, bare: bool = False) -> int:
    """(f687) Minutes from now until the clock next shows this hour; bare (no am/pm said), the nearer of it and twelve hours on."""
    now = absolute(minutes) % MINUTES_PER_DAY
    wait = (round(target * 60) - now) % MINUTES_PER_DAY or MINUTES_PER_DAY
    if bare and target < 12:
        wait = min(wait, (wait + 12 * 60) % MINUTES_PER_DAY or MINUTES_PER_DAY)
    return wait


def in_hours(minutes: int, hours: tuple[int, int]) -> bool:
    """hours=(start, end); end may exceed 24 for past midnight, e.g. (7, 25) is 7:00 to 1:00."""
    start, end = hours
    h = hour(minutes)
    return start <= h < end or start <= h + 24 < end


def header(minutes: int, place_name: str) -> str:
    return f"{ordinal(day(minutes))} Day · {period(minutes).capitalize()} · {place_name}"


def describe_duration(m: int) -> str:
    # (f944) One minute is "1 minute", as one hour is "1 hour".
    def minutes(n: int) -> str:
        return f"{n} minute{'s' if n != 1 else ''}"
    if m < 60:
        return minutes(m)
    hours, rest = divmod(m, 60)
    text = f"{hours} hour{'s' if hours != 1 else ''}"
    return text + (f" {minutes(rest)}" if rest else "")


def wait_receipt(minutes: int, sleeping: bool, interrupted: bool) -> str:
    # (c125) The interval on the page comes from the committed stop, even when the rest was cut short.
    key = ("sleep" if sleeping else "wait") + ("_interrupted" if interrupted else "")
    hours, rest = divmod(minutes, 60)
    units = []
    if hours:
        units.append(f"{hours} hour" if hours == 1 else f"{hours} hours")
    if rest or not hours:
        units.append(f"{rest} minute" if rest == 1 else f"{rest} minutes")
    return time_words()["wait_receipt"][key].format(duration=" ".join(units))


def walk_words(m: int) -> str:
    """(f349) A distance the way a local says it: 'an hour's walk', 'a morning's walk', 'two days on the road'. The player's own map keeps
    its figures (describe_duration); nobody who lives here counts minutes."""
    if m < 20:
        return "a few minutes' walk"
    if m < 45:
        return "a short walk"
    if m < 90:
        return "an hour's walk"
    if m < 150:
        return "a couple of hours on foot"
    if m < 330:
        return "a morning's walk"
    if m < 480:
        return "half a day on foot"
    if m < 900:
        return "a day on the road"
    days = max(2, round(m / 600))
    names = ["two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve"]
    return f"{names[days - 2]} days on the road" if days - 2 < len(names) else "a fortnight or more on the road"


def ordinal(n: int) -> str:
    suffix = "th" if 10 <= n % 100 <= 20 else {1: "st", 2: "nd", 3: "rd"}.get(n % 10, "th")
    return f"{n}{suffix}"


def clock_time(minutes: int) -> str:
    total = absolute(minutes) % MINUTES_PER_DAY
    h, m = divmod(total, 60)
    return f"{(h % 12) or 12}:{m:02d} {'AM' if h < 12 else 'PM'}"


def season(minutes: int) -> str:
    """The season, counting from the first day of the first season."""
    from engine.pulse import P
    s = P["seasons"]
    return s["order"][((day(minutes) - 1) // s["days_each"]) % len(s["order"])]


# ---- (f477, G1) how long ago, the way people put it (data/rules/time_words.yaml): by calendar day and season, never a day number
_TW: dict | None = None


def time_words() -> dict:
    global _TW
    if _TW is None:
        from core import yamlio
        from pathlib import Path
        _TW = yamlio.safe_load((Path(__file__).resolve().parent.parent / "data" / "rules" / "time_words.yaml").read_text(encoding="utf-8"))
    return _TW


def ago(then: int, now: int, who: str = "") -> str:
    """How long since the minute `then`, counted in calendar days ("yesterday" is the day before, whatever the hour), in the words of
    time_words.yaml. `who`: the one speaking; the same speaker puts the same span the same way every time (the wording is picked by a
    hash of who and the span; with no speaker, the first wording)."""
    days = max(0, day(now) - day(then))
    return ago_days(days, then, who)


def ago_day(then_day: int, now: int, who: str = "", minute: int | None = None) -> str:
    """The same, from a calendar day (a memory keeps its day, not always its minute)."""
    J = time_words()["just_now"]
    if minute is not None and minute >= 0 and 0 <= now - minute <= J["minutes"]:     # (f996) it has only just happened
        return J["say"]
    return ago_days(max(0, day(now) - int(then_day)), max(0, (int(then_day) - 1) * MINUTES_PER_DAY - WAKE_HOUR * 60), who)


def ago_days(days: int, then: int, who: str = "") -> str:
    import hashlib
    W = time_words()
    band = [b for b in W["bands"] if days >= b["from"]][-1]
    say = band["say"]
    k = int(hashlib.sha256(f"{who}:{band['from']}".encode("utf-8")).hexdigest(), 16) % len(say) if who else 0
    return say[k].format(n=(W.get("numbers") or {}).get(days, "some"), season=season(then))


def now_line(minutes: int, weather_word: str = "") -> str:
    """(f477) The hour as a person would know it: the part of the day, whether it is dark, the season, the weather. No day number."""
    parts = [period(minutes) + (", dark" if is_dark(minutes) and "night" not in period(minutes) else ""), season(minutes)]
    if weather_word:
        parts.append(f"weather: {weather_word}")
    return ", ".join(parts)


def time_words_problems(W: dict | None = None) -> list[str]:
    """(f477) The startup check: bands ascending from 0, each with a wording, no digits and no dashes in any (a person says "three days
    ago", never "3 days" or "day 12"), and every {n} band within the numbers given."""
    import re
    W = time_words() if W is None else W
    bad = []
    bands = W.get("bands") or []
    froms = [b.get("from") for b in bands]
    if not bands or froms[0] != 0 or any(not isinstance(f, int) for f in froms) or froms != sorted(set(froms)):
        bad.append("time_words.yaml bands: need whole-number `from`s, ascending from 0")
    nums = W.get("numbers") or {}
    for i, b in enumerate(bands):
        if not b.get("say"):
            bad.append(f"time_words.yaml bands[{i}]: needs at least one wording")
        for w in b.get("say") or []:
            if re.search(r"\d|[-\u2013\u2014]", str(w)):
                bad.append(f"time_words.yaml bands[{i}]: '{w}' has a digit or a dash")
            if "{n}" in str(w):
                top = froms[i + 1] if i + 1 < len(froms) else None
                need = range(b["from"], top) if top is not None else []
                if top is None or any(n not in nums for n in need):
                    bad.append(f"time_words.yaml bands[{i}]: '{w}' says {{n}}, but the numbers do not cover every day of its band")
    J = W.get("just_now") or {}                                             # (f996) held as the bands are
    if type(J.get("minutes")) is not int or J["minutes"] <= 0:
        bad.append("time_words.yaml just_now: needs a whole number of minutes above 0")
    say = J.get("say")
    if not isinstance(say, str) or not say.strip() or re.search(r"\d|[-\u2013\u2014]", say):
        bad.append("time_words.yaml just_now: needs a wording with no digit or dash")
    return bad + reading_problems(W)


# ---- (f844) a length of time a line states, read by kind (time_words.yaml reading), and a wait's numbers (its `wait`)
WAIT_KEYS = ("longest_minutes", "default_minutes", "rest_minutes")
READ_LISTS = ("some", "half", "leads", "after", "spans", "unread", "until", "rate", "answer_lead", "answer_tail")


def wait_rule(key: str) -> int:
    """(f844) A wait's number, in minutes (time_words.yaml wait): longest_minutes, default_minutes, rest_minutes."""
    return int(time_words()["wait"][key])


def _alt(words) -> str:
    return "|".join(re.escape(w) for w in sorted({str(w) for w in words}, key=len, reverse=True))


def _counting(R: dict, W: dict) -> dict:
    """Every word that counts, with its figure (None for one that counts without a figure: "a few")."""
    return {**{str(w): None for w in R.get("some") or []}, **{str(w): float(n) for n, w in (W.get("numbers") or {}).items()},
            **{str(w): float(n) for w, n in (R.get("quantities") or {}).items()}}


def _words(text: str) -> str:
    return " ".join((text or "").lower().split())


def _no_rates(low: str, R: dict, *, keep_width: bool = False) -> str:
    """The words with every rate taken out: a sum of coin (each coin's name, one or many), then a unit ("twenty coppers an hour",
    "five silver per day", "20 copper/hour")."""
    from engine import money
    coin = _alt([v[0] for v in money.VALUES] + [v[0] + "s" for v in money.VALUES])
    return re.sub(rf"\b(?:\d+|[a-z]+)\s+(?:{coin})(?:\s+(?:coins?|pieces?))?(?:\s+(?:{_alt(R['rate'])})\s+|\s*/\s*)"
                  rf"(?:{_alt(R['units'])})\b", (lambda m: " " * len(m[0])) if keep_width else " ", low, flags=re.I if keep_width else 0)


def _length(low: str, R: dict, W: dict):
    """The first quantity and unit in these words: groups (the counting word or figure, the half, the unit), or None."""
    return re.search(rf"\b(\d+(?:\.\d+)?\s*|(?:{_alt(_counting(R, W))})\s+)((?:{_alt(R['half'])})\s+)?(?:more\s+)?({_alt(R['units'])})\b",
                     low)


def _wait_tokens(text: str) -> list[tuple[str, int, int]]:
    # (c125) Original offsets keep the spelling and spacing of a verified selection.
    tokens = []
    offset = 0
    for part in re.split(r"(\w+|[^\w\s])", text):
        end = offset + len(part)
        if part and not part.isspace():
            tokens.append((part.lower(), offset, end))
        offset = end
    return tokens


def wait_source(text: str, source: str) -> str:
    # (c125) Verify the reader's selection, allowing one omitted adjective only between its own quantity and unit.
    span = _words(source)
    if not span:
        return ""
    W = time_words()
    R = W["reading"]
    wanted = _wait_tokens(span)
    tokens = _wait_tokens(_no_rates(text, R, keep_width=True))
    pair = re.fullmatch(rf"(\d+(?:\.\d+)?|{_alt(_counting(R, W))})\s+({_alt(R['units'])})", span)
    matches = []
    for i, (word, start, _) in enumerate(tokens):
        last = i + len(wanted) - 1
        if word != wanted[0][0] or last >= len(tokens):
            continue
        candidate = text[start:tokens[last][2]]
        if _words(candidate) == span:
            return candidate
        if pair and last + 1 < len(tokens) and tokens[last + 1][0] == pair[2]:
            modifier = tokens[last][0]
            candidate = text[start:tokens[last + 1][2]]
            if modifier.isalpha() and _words(candidate) == f"{pair[1]} {modifier} {pair[2]}":
                matches.append(candidate)
    return matches[0] if len(matches) == 1 else ""


def sourced_wait(text: str, source: str, minutes: int) -> int | None:
    span = _words(wait_source(text, source))
    if not span:
        return None
    W = time_words()
    R = W["reading"]
    counts = _counting(R, W)
    pattern = rf"(?<!\w)(\d+(?:\.\d+)?|{_alt(counts)})\s+(?:([^\W\d_]+)\s+)?({_alt(R['units'])})(?!\w)"
    measures = list(re.finditer(pattern, _no_rates(span, R)))
    if len(measures) > 1:
        return None
    value = stated(span, minutes)
    if value is not None or not measures:
        return value
    quantity, modifier, unit = measures[0].groups()
    if modifier in counts or modifier in R["units"] or modifier in R["rate"]:
        return None
    return stated(f"{quantity} {unit}", minutes)


def _time_phrase(low: str, R: dict):
    """A part of the day inside a time phrase: after a lead ("until", "for the", "all"), and not the first half of a compound
    ("the night watch", "the evening bell"): the line ends, a stop or a word of `after` follows it. Its group: the part's word."""
    parts = list(PERIOD_NAMES) + list(R["day_parts"])
    return re.search(rf"\b(?:{_alt(R['leads'])})\s+(?:(?:the|this)\s+)?({_alt(parts)})(?=\s*$|\s*[.,;:!?]|\s+(?:{_alt(R['after'])})\b)", low)


def backs(text: str) -> str:
    """(f844) What a line's own words say of a length of time, by kind and never by value: "length" when they state one (a quantity
    and a unit, outside a rate; a clock hour; a part of the day in a time phrase; a span that is one), "until" when they wait until
    something that is none of those or name a span with no length ("until the lantern swings away", "all day"), "" when they state
    no length at all."""
    W = time_words()
    R = W["reading"]
    low = _no_rates(_words(text), R)
    if _length(low, R, W) or hour_named(low) or _time_phrase(low, R) or re.search(rf"\b(?:{_alt(R['spans'])})\b", low):
        return "length"
    if re.search(rf"\b(?:{_alt(R['until'])}|{_alt(R['unread'])})\b", low):
        return "until"
    return ""


def stated(text: str, minutes: int) -> int | None:
    """(f844) The length a line states, valued by the engine where it can: a clock hour, a figure or a counting word with a unit
    ("three hours", "an hour and a half"... "two and a half hours"), or until a part of the day in a time phrase. None for a length
    with no figure ("a few hours", "overnight") and for anything else."""
    W = time_words()
    R = W["reading"]
    low = _no_rates(_words(text), R)
    named = hour_named(low)
    if named:
        return minutes_until_hour(minutes, *named)
    m = _length(low, R, W)
    counts = _counting(R, W)
    if m:
        word = m.group(1).strip()
        n = float(word) if word[0].isdigit() else counts.get(word)
        if n is not None:
            return round((n + (0.5 if m.group(2) else 0)) * int(R["units"][m.group(3)]))
    m = _time_phrase(low, R)
    if m:
        part = R["day_parts"].get(m.group(1), m.group(1))
        return minutes_until(minutes, part) if part in PERIOD_NAMES else None
    return None


def exact(text: str, minutes: int) -> int | None:
    """(f844) The length the engine itself values exactly in a line, for a note beside the reader's and never in its place, and for a
    length the line backs that the reader gave none of: a figure and a unit ("2 hours"), or until a part of the day by its own name
    ("until morning"). None for anything else."""
    W = time_words()
    R = W["reading"]
    low = _no_rates(_words(text), R)
    m = re.search(rf"\b(\d+(?:\.\d+)?)\s*((?:{_alt(R['half'])})\s+)?({_alt(R['units'])})\b", low)
    if m:
        return round((float(m.group(1)) + (0.5 if m.group(2) else 0)) * int(R["units"][m.group(3)]))
    m = re.search(rf"\b(?:{_alt(R['until'])})\s+(?:the\s+)?({_alt(PERIOD_NAMES)})(?=\s*$|\s*[.,;:!?]|\s+(?:{_alt(R['after'])})\b)", low)
    return minutes_until(minutes, m.group(1)) if m else None


def said_hours(text: str, minutes: int = 0) -> int | None:
    """(f844) A bare answer to "How many hours?" in minutes: the whole line, its lead and tail words set aside ("about", "I guess"),
    is a figure or a counting word alone (hours: "3", "1.5", "a couple", "sixteen") or with a unit ("three hours"), or a time of
    day in a time phrase ("until dawn"). None for anything else: a line that does more ("I walk for three hours") is no bare answer."""
    W = time_words()
    R = W["reading"]
    said = " ".join(re.sub(r"[!?,;:]+|\.(?!\d)", " ", (text or "").lower()).split())
    said = re.sub(rf"^(?:(?:{_alt(R['answer_lead'])})\s+)+", "", said)
    said = re.sub(rf"(?:\s+(?:{_alt(R['answer_tail'])}))+$", "", said)
    counts = {w: n for w, n in _counting(R, W).items() if n is not None}
    m = re.fullmatch(rf"(\d+(?:\.\d+)?|{_alt(counts)})(\s+(?:{_alt(R['half'])}))?(?:\s*({_alt(R['units'])}))?", said)
    if not m:
        phrase = _time_phrase(said, R) or None
        whole = phrase is not None and phrase.start() == 0 and phrase.end() == len(said)
        got = stated(said, minutes) if whole or (hour_named(said) and re.fullmatch(r"(?:until|till|til)\s+\S+(?:\s+\S+){0,3}", said)) else None
        return got if got and got > 0 else None
    n = (float(m.group(1)) if m.group(1)[0].isdigit() else counts[m.group(1)]) + (0.5 if m.group(2) else 0)
    got = round(n * (int(R["units"][m.group(3)]) if m.group(3) else 60))
    return got if got > 0 else None


def reading_problems(W: dict | None = None) -> list[str]:
    """(f844) The startup check of the reading's words and the wait's numbers: each list there, words without a digit or a dash,
    counting words with a figure above 0, units in whole minutes, each other word for a part of the day naming one of PERIODS, and the
    wait's numbers whole minutes with the default and the hour's rest by day under the longest."""
    W = time_words() if W is None else W
    R, bad = W.get("reading"), []
    if not isinstance(R, dict):
        return ["time_words.yaml reading: needs the words a length is stated in (quantities, units, day_parts, " + ", ".join(READ_LISTS) + ")"]
    for key in ("quantities", "units", "day_parts"):
        if not isinstance(R.get(key), dict) or not R.get(key):
            bad.append(f"time_words.yaml reading {key}: needs a mapping of words")
    for key in READ_LISTS:
        if not isinstance(R.get(key), list) or not R.get(key):
            bad.append(f"time_words.yaml reading {key}: needs a list of words")
    if bad:
        return bad
    words = [*R["quantities"], *R["units"], *R["day_parts"], *[w for k in READ_LISTS for w in R[k]],
             *[str(w) for w in (W.get("numbers") or {}).values()]]
    bad += [f"time_words.yaml reading: '{w}' has a digit or a dash" for w in words if re.search(r"\d|[-–—]", str(w))]
    bad += [f"time_words.yaml reading quantities: '{w}' needs a figure above 0" for w, n in R["quantities"].items()
            if isinstance(n, bool) or not isinstance(n, (int, float)) or n <= 0]
    bad += [f"time_words.yaml reading units: '{w}' needs its whole minutes, above 0" for w, n in R["units"].items()
            if isinstance(n, bool) or not isinstance(n, int) or n <= 0]
    bad += [f"time_words.yaml reading day_parts: '{w}' names '{p}', none of {PERIOD_NAMES}" for w, p in R["day_parts"].items()
            if p not in PERIOD_NAMES]
    A = W.get("wait")
    if not isinstance(A, dict) or any(isinstance(A.get(k), bool) or not isinstance(A.get(k), int) or A.get(k) <= 0 for k in WAIT_KEYS):
        return bad + [f"time_words.yaml wait: needs {', '.join(WAIT_KEYS)}, each whole minutes above 0"]
    if not A["default_minutes"] < A["longest_minutes"] or not A["rest_minutes"] < A["longest_minutes"]:
        bad.append("time_words.yaml wait: the default and the hour's rest by day under the longest")
    receipt = W.get("wait_receipt") or {}
    placeholders = {"wait": "duration", "sleep": "duration", "wait_interrupted": "duration", "sleep_interrupted": "duration",
                    "health_most": "", "health_some": "", "health_little": "", "fatigue": "",
                    "period": "period", "present": "person", "absent": "person"}
    for key, field in placeholders.items():
        line = receipt.get(key) if isinstance(receipt, dict) else None
        token = "{" + field + "}"
        if not isinstance(line, str) or not line.strip() or (field and line.count(token) != 1) or re.search(
                r"[{}\-–—]", line.replace(token, "") if field else line):
            bad.append(f"time_words.yaml wait_receipt.{key}: needs a line with fields {[field] if field else []} and no dash")
    return bad
