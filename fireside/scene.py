"""What the model is shown: everything that bears on this moment, each with the code it is picked by, and nothing that does not."""
from __future__ import annotations

import re

from fireside import rules
from fireside.words import own
from fireside.world import LEARNED, YOU, Fact, Thing, World

HOURS = ((3, "deep in the night"), (5, "before dawn"), (7, "dawn"), (11, "morning"), (13, "the middle of the day"), (17, "afternoon"),
         (20, "evening"), (24, "night"))
FIRST_HOUR = 9
NEAR = 8                    # people who are there the table keeps in mind, this many
FAR = 12                    # and this many people elsewhere, things that lie there, ways from there, and places further off
TURN = ("table", "ruling", "telling", "ledger")            # what the model is told first of all: how every turn goes
PAGES = 4                   # the story is shown whole for at least this many turns, then as the chronicle has it
LATELY = 40                 # turns the chronicle goes back
LETTERS = 14000             # and never more of it than this, or there would be no room for the rest


def when(minutes: int) -> str:
    return f"day {(minutes + FIRST_HOUR * 60) // 1440 + 1}, {hour(minutes)}"


def hour(minutes: int) -> str:
    """The time of day."""
    return next(name for until, name in HOURS if (minutes + FIRST_HOUR * 60) % 1440 < until * 60)


def hours(minutes: int) -> dict[str, int]:
    """Every time of day, and how many minutes it is until it begins. This one does again tomorrow."""
    starts = zip((0, *(until for until, _ in HOURS)), (name for _, name in HOURS))
    return {name: ((start - FIRST_HOUR) * 60 - minutes) % 1440 or 1440 for start, name in starts}


def ahead(minutes: int) -> dict[str, int]:
    """Now, and each time of day from now until it is this one again, by its day, and how many minutes it is until then."""
    return {when(minutes + wait): wait for wait in (0, *sorted(hours(minutes).values()))}


def about(w: World, t: Thing, eyes: Thing | None = None, line: str = "") -> str:
    """One thing as the model reads it: its code and name, what anyone sees, what is true of it, what it holds, what it remembers.
    Through somebody's eyes, what they could not know is left out."""
    where = f", at {w.things[w.where(t)].name}" if t.kind == "matter" else ""
    out = ["HIDDEN: " * (t.hidden and t.kind == "matter") + called(t) + where + (f": {t.look}" if t.look else "")]
    if t.tough:
        out.append(f"to overcome: {t.worn} of {t.tough} done" if t.open else "overcome, for now")
    out += [told(w, f) for f in w.shown(t.id) if not eyes or knows(eyes, f)]
    if t.size:
        out.append(f"left alone, it {f'ends so: {t.then}' if t.then else 'comes about'} ({t.run} of {t.size} of the way there)")
    if t.kind != "place":
        has = [x for x in held(w, t, line) if not x.hidden or eyes in (None, t)]
        out += ["trait: " + about(w, x) for x in w.at(t.id, "trait")]
        out += ["HIDDEN: " * x.hidden + "has " + about(w, x, eyes, line).replace("\n", "\n  ") for x in has]
        if more := len(w.at(t.id, "item")) - FAR:
            out += [f"has {more} more things, of which nobody has spoken lately"] * (more > 0)
    if t.coins:
        out.append(f"{t.coins} silver")
    if t.manner:
        out.append(f"manner: {t.manner}")
    if t.kind == "person" and t.id != YOU and eyes in (None, t):
        out += [f"remembers {when(at)}: {gist}" for at, gist in remembered(w, t.id, shown=not eyes)]
    return "\n   ".join(out)


def held(w: World, t: Thing, line: str = "") -> list[Thing]:
    """What somebody has on them or something holds, as far as the table can keep it in mind."""
    things = w.at(t.id, "item")
    return things if len(things) <= FAR else w.foremost(things, line)[:FAR]


def called(t: Thing) -> str:
    return t.listed + (f", {t.pronoun}" if t.pronoun else "")


def told(w: World, f: Fact) -> str:
    """A fact, and whether it is out yet. Of what is really behind a trouble, who could tell: nobody else has it to give away."""
    who = [p.name for p in w.things.values() if p.kind == "person" and p.id != YOU and knows(p, f)] if f.role == "truth" else []
    return ("HIDDEN" + (f", and only {' and '.join(who)} could tell" if who else "") + ": ") * f.hidden + f.listed


def knows(p: Thing, x: Fact | Thing) -> bool:
    """Whether somebody would know of it. You, whatever has come out to you. Anybody else, what is their own, what is plain to see, and what is
    behind a trouble they are named in. What others want, hide, think, were told and mean to do is theirs, and that you know of it tells
    nobody."""
    if p.id == YOU:
        return not x.hidden
    if isinstance(x, Thing):
        return x.by in ("", p.id)
    if x.role == "truth":
        return bool(own(p.name) & {*re.findall(r"\w+", x.text)})
    return x.on == p.id or x.role in ("", "news") and not x.hidden


def far(w: World, t: Thing) -> str:
    """Somebody or something that is not here, as the table keeps it in mind: what they are after, and the last that was said of it."""
    facts, place = w.of(t.id), w.things.get(w.ground(t.id))
    lately = [f for f in facts if f.loose][-2:]
    where = f"at {place.name}" if place else "nobody here could say where"
    return "\n   ".join(["HIDDEN: " * t.hidden + f"{called(t)}, {where}" + (f": {t.look}" if t.look else ""),
                         *(told(w, f) for f in facts if not f.loose or f in lately)])


def remembered(w: World, id: str, shown: bool) -> list[tuple[int, str]]:
    """The last things they shared with you that the story no longer shows. When it is not shown at all, those it would show as well, but none
    of which they have an account of their own: that it was a lie stands only in the story's."""
    at, first, before, since = 0, first_page(w), list[tuple[int, str]](), list[tuple[int, str]]()
    own_account = {f.turn for f in w.of(id) if f.role == LEARNED and not shown}
    for n, turn in enumerate(w.turns):
        at += turn["minutes"]
        if id in turn["met"] and n not in own_account:
            (before if n < first else since).append((at, turn["gist"]))
    return before[-3:] + since * (not shown)


# ---- a place and all that goes with it

def there(w: World, place: Thing, line: str = "") -> tuple[list[Thing], list[Thing], list[Thing]]:
    """Who is there, what lies there and where it leads, as far as the table can keep it in mind."""
    return (w.foremost(w.people(place.id), line)[:NEAR], w.foremost(w.at(place.id, "item"), line)[:FAR],
            w.foremost([w.things[x] for x in place.ways], line)[:FAR])


def setting(w: World, place: Thing, eyes: Thing | None = None, line: str = "") -> str:
    """Where it is, who and what is there, and where it leads."""
    people, things, ways = there(w, place, line)
    return page(("WHERE", [about(w, place, eyes)]),
                ("WHO IS THERE", ["\n   ".join(filter(None, (about(w, p, eyes, line), mark(w, p)))) for p in people] or ["nobody"]),
                ("WHAT IS THERE", [about(w, i, eyes, line) for i in things]),
                ("WAYS FROM THERE", [spot(w, x) for x in ways]))


def spot(w: World, place: Thing) -> str:
    return place.listed + ("" if w.been(place.id) else ", not seen yet")


def mark(w: World, p: Thing) -> str:
    """What to notice about somebody who is there: that they walk with you, or that the last passage did not have them in it."""
    last = w.turns[-1] if w.turns else {}
    return "walks with you" if p.at == YOU else "has just come in" if last.get("at") == p.at == w.you.at and p.id not in last["with"] else ""


def scene(w: World, line: str = "") -> str:
    """Everything, from where the player's character stands, and with whoever that line of theirs speaks of."""
    return page(("THE PLAYER'S CHARACTER", [about(w, w.you, None, line) + f"\n   {w.you.grit} of {rules.GRIT} grit left"]),
                setting(w, w.here, None, line),
                ("FURTHER OFF", [f"{spot(w, p)}, by way of {w.things[p.ways[0]].name}" for p in w.further(line)[:FAR]]),
                ("PEOPLE ELSEWHERE", [far(w, p) for p in w.others(line)[:FAR]]),
                ("THINGS ELSEWHERE", [far(w, i) for i in w.left(line)[:FAR]]),
                ("WHAT IS UNSETTLED", [about(w, m) for m in w.matters()]),
                ("THE PLAYER SAYS THIS NEVER WAS, whatever the story told", [f.text for f in w.struck[-LATELY:]]),
                f"IT IS {when(w.minutes)}.")


def outlook(w: World, place: Thing, eyes: Thing | None = None) -> str:
    """How things look in a place: as they are, or to somebody who is there."""
    return page(setting(w, place, eyes, eyes.name if eyes else ""),
                ("WHAT IS UNSETTLED", [about(w, m, eyes) for m in w.matters() if not eyes or knows(eyes, m)]))


def page(*parts: str | tuple[str, list[str]]) -> str:
    return "\n\n".join(p if isinstance(p, str) else "\n".join([p[0], *p[1]]) for p in parts if isinstance(p, str) or p[1])


# ---- the story so far

def first_page(w: World) -> int:
    """The first turn still shown whole. It moves in strides, so what the server has read stays read for as long as it can."""
    first = max(0, (len(w.turns) - PAGES) // PAGES * PAGES)
    while sum(len(t["passage"]) for t in w.turns[first:-1]) > LETTERS:
        first += 1
    return first


def story(w: World, opening: str) -> list[dict]:
    """The talk so far, as the table remembers it: the chronicle of what is long past, then the last turns word for word."""
    first = first_page(w)
    past = "\n".join([w.turns[0]["line"], *(t["gist"] for t in w.turns[:first][-LATELY:])]) if first else ""     # first, who they said they are
    talk = [said("system", opening + (f"\n\nThe story before what follows:\n{past}" if past else ""))]
    for t in w.turns[first:]:
        talk += [said("user", t["line"] or "Begin."), said("assistant", t["passage"])]
    return talk


def said(role: str, text: str) -> dict:
    return {"role": role, "content": text}
