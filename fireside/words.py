"""The two files that are meant to be edited, read by heading: voice.md, what the model is told, and sparks.md, what the dice draw from."""
from __future__ import annotations

import re
from collections.abc import Collection, Iterable
from functools import lru_cache
from pathlib import Path
from random import Random
from string import Template


def sections(name: str) -> dict[str, list[str]]:
    """Every `## heading` and what stands under it; a heading used twice has two."""
    out: dict[str, list[str]] = {}
    text = (Path(__file__).with_name(name)).read_text(encoding="utf-8")
    for part in ("\n" + text).split("\n## ")[1:]:
        head, _, body = part.partition("\n")
        out.setdefault(head.strip(), []).append(body.split("\n# ")[0].strip())
    return out


ANYBODY = ("The|A|An|Some|Any|No|My|Your|His|Her|Its|Our|Their|This|That|These|Those|One|Two|Three|Four|Five|Six|Another|Other|Both|Each|Every|Many|"
           "Several")                                                                     # what a sentence begins with, and nobody is called
NAME = r"[A-Z]\w+(?:(?:['\u2019]s)? (?:of (?:the )?)?[A-Z]\w+)*"                             # Hale, Captain Hale, King's Landing, the Tower of Ash
JOINTS = r",(?: dead\b)?|\b(?:and|of|with|from|for|in|on|at|by|to|under|over|who|that)\b"    # where one part of a name ends and the next begins
WEAK = {*"about after all and any are before been but can could did for from get got had has have her him his how into its let may more much not "
        "now off one only our out over own say she some such than that the their them then there they this too two very want wants was way were "
        "what when where which while who why will with would yet you".split()}             # words that tell nothing of what is being told
LITTLE = {*"a an the is are was were be been has have had it its that this".split()}        # and those that a sentence can do without
NOT = r"\b(?:not|no|never|nobody|nothing|cannot|without)\b|n['\u2019]t\b"
PEOPLE = ("man men woman women boy girl child children lad lass youth fellow stranger figure local villager traveller elder widow").split()
CALLINGS = ("landlord landlady innkeeper host hostess barkeep keeper gatekeeper guard guardsman guardsmen watchman watchmen soldier sentry captain "
            "sergeant reeve bailiff steward clerk scribe priest priestess monk nun friar abbot abbess sexton gravedigger baker butcher miller smith "
            "blacksmith carpenter mason cooper tanner dyer weaver potter cobbler tailor seamstress carter drover shepherd shepherdess goatherd "
            "swineherd farmer farmhand ploughman fisherman fishermen fishwife ferryman boatman sailor peddler pedlar tinker trader merchant "
            "moneylender hunter trapper forester woodcutter miner digger quarryman healer midwife herbalist physician surgeon apothecary bard "
            "fiddler piper singer juggler beggar thief thieves robber bandit poacher rider messenger courier herald pilgrim servant maid cook "
            "groom stablehand apprentice journeyman nobleman lord lady knight squire mercenary hangman executioner").split()
VOICE = sections("voice.md")
SPARKS = {head: body[0].splitlines() for head, body in sections("sparks.md").items()}
NOBODY = {"nobody", "no one", "nothing", "none", "nowhere"}                                 # what a name in an answer can be, and names nothing


def voice(*headings: str, **filled) -> str:
    return "\n\n".join(Template(VOICE[head][0]).substitute(filled) for head in headings)


def plain(name: str) -> str:
    """A name with its dress off, so `The Old Mill.` and `old mill` are one. `Her room` and `your room` are two."""
    return re.sub(r"^(the|a|an|some) ", "", re.sub(r"[^\w ]", "", name.lower()).strip())


@lru_cache(4096)
def own(name: str) -> frozenset[str]:
    """The words of a name that belong to nobody else: `Oda` in `Oda the butcher`, and none in `Two men`, `Captain Hale's sister` or `the smith of
    Kettle End`. The `Tower of Ash` and the `Miller's Arms` keep them all."""
    name = re.sub(rf"(\b[a-z]\w* )(?:of|with|from|for|in|on|at|by|to|under|over) (?:the )?{NAME}", r"\1", name)
    return frozenset(re.findall(r"\b[A-Z]\w+", re.sub(rf"^({ANYBODY}) |\b(?:[A-Z]\w* )*[A-Z]\w*['\u2019](?:s\b|(?!\w))(?! [A-Z])", "", name)))


def one_only(name: str) -> bool:
    """Whether there is but one who goes by all of that, wherever they are: by a name, or by whose or of where, as `the smith of Kettle End`."""
    return bool(re.search(r"[A-Z]", re.sub(rf"^(?:{ANYBODY})\b", "", name)))


def strangers(told: str, known: Iterable[str]) -> list[str]:
    """The names in what was told that are nobody's and nothing's among those: all that is written large, but for a word that only is because
    a sentence begins with it. That one is a name when it is large elsewhere in there too, or is one the dice could have dealt."""
    taken = {x for name in known for x in own(name)}
    large = NAMES | {*re.findall(r"(?<=[\w,;] )[A-Z]\w*", told)} - {*ANYBODY.split("|")}
    told = re.sub(r"(?<![\w,;] )\b[A-Z]\w*", lambda first: first[0] if first[0] in large else first[0].lower(), told)
    return [name for name in dict.fromkeys(re.findall(rf"\b{NAME}", told)) if not own(name) <= taken]


def newcomers(told: str, known: Collection[str]) -> list[str]:
    """Whoever it brings in without a name, by the words it does that with: `a tall man`, `two guards`. `The` man was there already, but `the
    landlord` is somebody new as long as nobody goes by that."""
    dress = rf"(?:(?!(?:{'|'.join(WEAK)})\b)[\w-]{{3,}},? ){{0,3}}"
    unknown = [x for x in CALLINGS if not any(speaks_of(x, name) for name in known)]
    out, met = list[str](), set[str]()
    for new in re.findall(rf"\b(?:(?:an?|another|(?<!the )(?:two|three|four|five|six|several)) {dress}(?:{'|'.join(PEOPLE + CALLINGS)})|"
                          rf"the {dress}(?:{'|'.join(unknown)}))s?\b(?!['\u2019-])", told, re.I):
        words = new.lower().split()
        out += [" ".join(words)] if words[0] != "the" or not forms(words[-1]) & met else []
        met |= forms(words[-1])
    return out


def same(one: str, other: str) -> bool:
    """Whether two names are of one person: `Oda` and `Oda the butcher` are."""
    return plain(one) == plain(other) or bool(own(one) and own(other)) and (own(one) <= own(other) or own(other) <= own(one))


def forms(word: str) -> set[str]:
    """One or many of it."""
    return {word, word.removesuffix("s"), word.removesuffix("es")}


def mention(told: str, name: str) -> int:
    """Which word of what was told is the first for it: `Oda` for `Oda the butcher`, `the sacks` for `a sack of offal`, and never `a long way`
    for `a long bench`, or `many` for `a man`. When there is none, further on than any."""
    nouns = {form for x in re.split(JOINTS, name.lower()) if (part := re.findall(r"\w+", x)) for form in forms(part[-1])}
    return next((n for n, x in enumerate(re.findall(r"\w+", told)) if x in own(name) or forms(x.lower()) & nouns), len(told))


def speaks_of(told: str, name: str) -> bool:
    return mention(told, name) < len(told)


def names(told: str, thing: str) -> bool:
    """Whether what was told has the very word for it: `warrant` for `the king's warrant`, `key` for `a key of brass`."""
    word = re.findall(r"\w+", re.split(r" (?:of|with|from|for|in|on) ", thing.lower())[0])[-1:]
    return bool(word) and any(forms(x) & forms(word[0]) for x in re.findall(r"\w+", told.lower()))


def telling(words: str, known: Iterable[str] = ()) -> set[str]:
    """The words that make it what it is, by how they begin. Who is known already tells nothing."""
    dull = WEAK | {x.lower() for name in known for x in own(name)}
    return {x[:4] for x in re.findall(r"\w{3,}", words.lower()) if x not in dull}


def gives_away(told: str, secret: str, known: Collection[str]) -> bool:
    """Whether that can have come out in what was told: more than a third of what makes it what it is was in there."""
    it = telling(secret, known)
    return not it or 3 * len(it & telling(told, known)) > len(it)


def says_as_much(told: str, what: str) -> bool:
    """Whether that was told already: every word of it but little ones was in there, in that order, and it says no to nothing else."""
    new, old = ([x for x in re.findall(r"[\w'\u2019]+", words.lower()) if x not in LITTLE] for words in (what, told))
    rest = iter(old)
    return all(x in rest for x in new) and len(re.findall(NOT, what.lower())) == len(re.findall(NOT, told.lower()))



def sounds(rng: Random, kind: str) -> str:
    """Two sample passages, for the ear: one of this kind of moment, one of any other."""
    other = rng.choice([k for k in ("talk", "danger", "badly", "well", "quiet", "arrival") if k != kind])
    dealt = [rng.choice(VOICE[kind]), rng.choice(VOICE[other])]
    return "This is how the table sounds. Never use what is in these, only how they are told:\n\n" + "\n\n".join(dealt) + "\n"


def draw(rng: Random, *heads: str) -> str:
    return "\n".join(f"{head}: {rng.choice(SPARKS[head])}" for head in heads)


class Names:
    """Names of one tongue, dealt without repeats: each world speaks its own, so its people sound like neighbours."""
    def __init__(self, tongue: str, used: Iterable[str]):
        starts, ends, towns = (x.split() for x in SPARKS[f"tongue {tongue}"][:3])
        self.people = [a + b for a in starts for b in ends]
        self.places = [a + b for a in starts for b in towns]
        self.used = {part for name in used for part in (name, *re.findall(r"\w+", name))}

    @staticmethod
    def tongues() -> list[str]:
        return [head.removeprefix("tongue ") for head in SPARKS if head.startswith("tongue ")]

    def deal(self, rng: Random, kind: str, n: int) -> str:
        every = getattr(self, kind)
        fresh = [x for x in every if x not in self.used]
        if len(fresh) < n:                        # when each has been somebody's, they have two
            fresh = [x for a in every for b in every if a != b and (x := f"{a} {b}") not in self.used]
        dealt = rng.sample(fresh, n)
        self.used.update(dealt)
        return ", ".join(dealt)


NAMES = {name for tongue in Names.tongues() for every in [Names(tongue, ())] for name in (*every.people, *every.places)}
