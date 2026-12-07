"""The clock evidence belonging to one narrated stretch of road (c152)."""
from dataclasses import dataclass
import re

from engine import clock, passage_facts, roads


@dataclass(frozen=True)
class Span:
    start: int
    end: int

    def periods(self):
        """Successive periods and the minute each first occurs within this stretch."""
        yield self.start, clock.period(self.start)
        previous = clock.period(self.start)
        for day in range(clock.day(self.start) - 1, clock.day(self.end)):
            for hour, name in clock.PERIODS:
                minute = day * clock.MINUTES_PER_DAY + hour * 60 - clock.absolute(0)
                if self.start < minute <= self.end and name != previous:
                    yield minute, name
                    previous = name

    def brief(self):
        phases = ", then ".join(name for _, name in self.periods())
        days = clock.day(self.end) - clock.day(self.start)
        later = " the following day" if days == 1 else f" {days} days later" if days else ""
        return (f"This narrated stretch ran from {clock.clock_time(self.start)} to {clock.clock_time(self.end)}{later}. "
                f"Light during this stretch: {phases}.")

    def issue(self, text):
        """Only an asserted scene time, in the order it occurs, can contradict the walk."""
        aliases = {name: name for name in clock.PERIOD_NAMES}
        aliases.update(clock.time_words()["reading"]["day_parts"], midnight="midnight")
        parts = clock._alt(aliases)
        named = re.compile(rf"^(?:by|at|in the)\s+(?P<when>{parts})\b(?:,\s*|\s+)|"
                           rf"^(?:(?P<arrival>on arrival|when you arrive),?\s+)?it (?:is|was)(?: now)? (?P<now>{parts})\b|"
                           rf"^(?:as\s+)?(?P<falls>{parts})\s+(?:falls?|fell|breaks?|broke|comes?|came)\b", re.I)
        cursor = self.start
        prose = re.sub(r'''"[^"]*"|“[^”]*”|‘[^’]*’|(?<!\w)'[^']*'(?!\w)''', " ", text)
        for sentence in re.split(r"(?<=[.!?;])\s+|\n+", prose):
            match = named.match(sentence.strip())
            if not match:
                continue
            tail = sentence.strip()[match.end():]
            if re.search(r"\b(?:will|would|could|might|shall|should|usually|always|every day|each day|tomorrow|"
                         r"yesterday|remember\w*|recalled?|had already|used to|(?:expect|hope|plan)(?:s|ed)? to)\b", tail, re.I):
                continue
            label = (match.group("when") or match.group("now") or match.group("falls")).lower()
            if match.group("arrival"):
                cursor = self.end
            if label in ("noon", "midnight"):
                hour = 12 if label == "noon" else 0
                delta = (hour * 60 - clock.absolute(cursor)) % clock.MINUTES_PER_DAY
                minute = cursor + delta
            else:
                phase = aliases[label]
                allowed = clock.DARK_PERIODS if label == "night" else {phase}
                minute = next((m for m, name in Span(cursor, self.end).periods() if name in allowed), self.end + 1)
            if minute > self.end:
                return f"The passage places the scene at {label}. {self.brief()}"
            cursor = minute
        return ""

    def check(self, result):
        if hasattr(result, "journey"):
            why = self.issue(result.journey) or Span(self.end, self.end).issue(result.scene)
        else:
            why = self.issue(result.text)
        return roads.R["journey_clock"], why


def span(start, end):
    return Span(start, end) if roads.R.get("journey_clock") in ("count", "retry") else None


def passage(event, interval, when):
    if interval is None:
        return event
    return passage_facts.bind(event, interval.check, detail=f"\nJOURNEY CLOCK: {interval.brief()}", when=when())
