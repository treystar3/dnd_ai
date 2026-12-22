"""The numbers. The model says what helps, what hinders and what is at stake. Every figure is decided here, by dice anyone can see.

One die for trying, one for each rank of the trait that fits, one for each thing that helps, and it helps when nobody stands in the way, one
less for each that hinders. The highest counts: a six and it goes well, a four or five and it goes well but costs, three or less and it goes
badly. Two sixes are better than well. There is no other rule for doing things, and no other mode: a troll, a stubborn clerk and a trouble the
whole valley shares are each something tough, worn down by whatever would really do it."""
from __future__ import annotations

from dataclasses import dataclass
from random import Random

GRIT = 10
HARM = {"a wound": 2, "death": 5}                                # what going badly takes out of you; half of it when it goes well at a cost
WORN = {"badly": 0, "at a cost": 1, "well": 2, "better than well": 3}
KNOWING = 2                                                      # how far the truth behind a trouble brings you, once you know it
TOUGH = {"ordinary": 1, "hard": 4, "fearsome": 6}
RANKS = 4                                                        # as good as anyone gets
MINUTES = {"a moment": 2, "a while": 20, "an hour": 60, "half a day": 300, "a night": 480}
REST = 360                                                       # minutes without a mishap that make you whole again: most of a night
PACE = {"hours": 3, "days": 10, "weeks": 30}                     # hours to one step of something that comes about in six
STEPS = 6
THREADS = 3                                                      # what people mean to do later on, at most, before any more is asked after
RESTLESS = 240                                                   # minutes before somebody out of sight does something of their own
BREATH = 60                                                      # minutes until somebody you got the better of has pulled themselves together
PURSE = {"thin": 1, "fair": 3, "fat": 12}                        # dice of silver
CROWDED = 10                                                     # more facts than this about one thing, and some are made one


@dataclass(frozen=True)
class Roll:
    dice: tuple[int, ...]
    grade: str

    @property
    def works(self) -> bool:
        return self.grade != "badly"

    @property
    def costs(self) -> bool:
        return self.grade in ("badly", "at a cost")


def pool(rank: int, helps: int, hinders: int) -> int:
    return max(0, 1 + rank + helps - hinders)


def in_words(pool: int) -> str:
    return f"{pool} dice" if pool > 1 else "one die" if pool else "two dice, and the lower one counts"


def roll(rng: Random, pool: int) -> Roll:
    """The die that counts lies first: the best one, or, with nothing left to roll, the worse of two."""
    dice = tuple(sorted((rng.randint(1, 6) for _ in range(pool or 2)), reverse=pool > 0))
    return Roll(dice, ("better than well" if pool > 1 and dice[1] == 6 else "well") if dice[0] == 6 else "at a cost" if dice[0] > 3 else "badly")


def odds(pool: int) -> dict[str, float]:
    """How often it goes each way, for whoever would sooner know before the dice fall."""
    badly, well = (.5 ** pool, 1 - (5 / 6) ** pool) if pool else (3 / 4, 1 / 36)
    return {"well": well, "at a cost": 1 - badly - well, "badly": badly}


def harm(what: str, grade: str) -> int:
    whole = HARM[what]
    return whole if grade == "badly" else (whole + 1) // 2


def lesson(rank: int, marks: int) -> tuple[int, int]:
    """A trait learns from going badly. Returns its rank and marks after one more failure."""
    return (rank + 1, 0) if marks + 1 >= 2 * rank + 1 and rank < RANKS else (rank, marks + 1)


def steps(before: int, after: int, pace: int) -> int:
    """How many steps a trouble has taken by itself between two times, in minutes."""
    return after // (pace * 60) - before // (pace * 60)
