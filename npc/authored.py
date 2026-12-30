"""(f857) A person written in data (docs/design/48 "Who she is in the store"): their record made from a block of data, the same way for
every such person, by a maker that knows nothing of any one of them. The record stands in no place, has met nobody and remembers nothing;
what happens to them later is written by what happens."""
from __future__ import annotations

import functools
import re
from typing import NamedTuple

import config
from npc.models import NPC

TEXTS = ("name", "people", "role", "gender", "tier", "rank", "epithet", "description", "personality", "voice")


class Own(NamedTuple):
    """(f1055) What a person written in data has of their own to answer a line with."""
    rows: tuple[tuple[str, str], ...] = ()       # what they know that may bear on it, by the id a reply picks it by; "", what bears whatever is said
    asked: frozenset[str] = frozenset()          # those of them that the line asks for outright, picked or not
    stands: tuple[str, ...] = ()                 # where they stand with the one who said it
    brings: tuple[str, str] = ("", "")           # what they bring up of their own when the line asks for nothing, its id and its text
    says: dict[str, str] = {}                    # their own words for what they know, by its id, while this character has not heard it
    marks: dict[str, tuple[str, ...]] = {}       # (f1094) the words that, said, show that it was told, by its id: any one of these ways of it (f1104)


def in_no_place(npc) -> bool:
    """A record (or an index row) in no place and not gone: nothing finds them by name or id until they stand somewhere."""
    return not npc.location and not npc.gone


def written() -> list[tuple[dict, object]]:
    """(f861) Every person written in data, each as (their block, their reader or None): the one list the talk step finds a block by id in.
    (f1055) The reader gives the lines they have of their own to answer from, as lines_for asks it; with none, their block's `knows` alone.
    Today one: data/world/mentor.yaml `npc`."""
    from engine import mentor
    return [(mentor.M["npc"], mentor.knows)]


def notes_of(npc_id: str):
    """(f1110) The reader of what the game itself says of a fight that this person stands by (engine/mentor.py notes), None for anyone without one."""
    from engine import mentor
    return {mentor.M["npc"]["id"]: mentor.notes}.get(npc_id)


def written_as(npc_id: str) -> tuple[dict, object] | tuple[None, None]:
    """(f861) The block a person of this id is written from, and their reader; (None, None) for anyone the world made."""
    return next(((b, s) for b, s in written() if b.get("id") == npc_id), (None, None))


def own_of(npc_id: str) -> dict | None:
    """(f1054) The voice of a person written in data, their block's `own` (who, carries, shapes, exchanges); None for anyone without one."""
    block, _ = written_as(npc_id)
    return (block or {}).get("own")


def talks_of(npc, who: str) -> str:
    """(f1055) What a person written in data talks of, for the reader of a line of the character `who`, who has met them; "" for anyone else."""
    from engine import regard
    block, _ = written_as(npc.id)
    return (block or {}).get("talks_of", "") if regard.of(npc, who).met else ""


def lines_for(npc, line: str, player, seen, world, minute: int, **around) -> Own:
    """(f1055) What a person written in data has of their own to answer `line` with, said by the character whose record is `player`; `seen` is
    their regard for that character. `around`: `beside`, the fight they stand by and that character's fighter in it, and `posted`, the titles on
    the board there that this character may take, `talk`, what has been said in this talk, and `here`, the names of whoever else is by. Nothing for anyone the world made."""
    block, reader = written_as(npc.id)
    if block is None:
        return Own()
    own = reader(line, player, seen, npc, world, minute, **around) if reader else known_lines(block, line, talk=around.get("talk", ()), here=around.get("here", ()))
    return own._replace(rows=(*(("", x) for x in recalled(line, seen.lines)), *own.rows))


def recalled(line: str, lines) -> list[str]:
    """(f1145) What the character said to them before, when this line points back at it ("that thing I asked you for"). (f1156) It is spoken of still for
    the next lines or two (`still`): the same words, those that stood before it was first pointed at."""
    from npc import unasked
    U = unasked.U
    said, points = [x.replace('"', "'") for x in lines if x.strip()], re.compile(U["points_back"], re.I)
    at, pointed = len(said), bool(points.search(line))
    while (back := next((i for i in range(max(0, at - int(U["still"])), at) if points.search(said[i])), None)) is not None:
        at, pointed = back, True
    before = said[:at][-int(U["tells_lines"]):] if pointed else []
    return [U["said_before"].format(lines="; ".join(f'"{x}"' for x in before))] if before else []


PRONOUNS = {"she": "she", "her": "she", "hers": "she", "herself": "she", "he": "he", "him": "he", "his": "he", "himself": "he"}


def named(block: dict, text: str) -> list[str]:
    """(f1097) Whom of the people they speak of (their block's `people_of`) a text names, in the order it does."""
    from npc import voiced
    said, called = voiced.level(text), {w: k for k, p in (block.get("people_of") or {}).items() for w in p["called"]}
    return [called[w.removesuffix("'s")] for w in said if w.removesuffix("'s") in called]


CALLS_YOU = re.compile(r"\b(?:my|good|well done|that's|attaboy|come on|easy|steady|sorry|thanks|thank you|right|no|yes),? (?:my |a |good |dear )*(boy|lad|son|girl|lass|lassie|sir|miss)\b(?!'s)|, (boy|lad|son|girl|lass|lassie|sir|miss)[.!?,]|\byou(?:['’]re| are|['’]d be|['’]ll be| will be|['’]d make|['’]ll make|['’]ve been) (?:a|the|some) (?:\w+ ){0,2}?(man|woman|boy|lad|girl|lass)\b", re.I)
OF_ONE = re.compile(r"\b(?:someone|somebody|anyone|a person|a stranger|a beginner) (?:who|that)\b[^.!?]*?\b(?:(?P<he>he|his|him|himself)|she|hers?|herself)\b", re.I)      # (f1149) you, spoken of as anybody: "for someone who faced a troll and kept his head"
A_SHE = {"girl", "woman", "lass", "lassie", "miss"}


def miscalled(npc_id: str, said: str, you: str = "") -> list[str]:
    """(f1134) What words of a person written in data have wrong of who is a she and who is a he, a line each: of somebody they speak of (their
    block's people_of), in the sentence that names that one alone and the next, where nobody else is named that it could be; and of `you` (she, he, they, "" when it is not known), whom they
    call a boy or a girl."""
    from npc import unasked, voiced
    block, _ = written_as(npc_id)
    people, out, last, every = (block or {}).get("people_of") or {}, [], "", named(block or {}, said)
    for s in voiced.sentences(said):
        here = list(dict.fromkeys(named(block or {}, s)))
        whom = here[0] if len(here) == 1 else "" if here else last
        last = here[0] if len(here) == 1 else ""             # the next sentence may go on about them, and no more
        by = {"she": "he", "he": "she"}.get(people.get(whom, {}).get("is", ""))
        if by and re.search(rf"\b{by}\b", s, re.I) and not re.search(rf"\b{people[whom]['is']}\b", s, re.I) and not _somebody_else().search(s) and not any(people[k]["is"] == by for k in every):
            out.append(unasked.U["wrong_one"].format(name=people[whom]["called"][0].capitalize(), **{"is": people[whom]["is"], "never": by}))
    others = "|".join(re.escape(c) for p in people.values() for c in p["called"]) or "(?!)"
    of_them = re.compile(rf"\b(?:he|she|{others})(?:'s| is| was| were)(?: (?:a|an|the|always|such|not|only|just|still|very|right|real|really))*\s*$", re.I)      # (f1148) "Wilf was a good boy" is of Wilf
    if m := next((m for s in voiced.sentences(said) for m in CALLS_YOU.finditer(s) if not of_them.search(s[:m.start()])), None):
        word = next(filter(None, m.groups())).lower()
        if you != ("she" if word in A_SHE else "he"):
            out.append(unasked.U["wrong_you"].format(word=word))
    one = next((m for s in voiced.sentences(said) if not every and not re.search(r"\b(?:he|she) (?:is|was)\b|\b(?:he|she)'s\b", s, re.I) for m in OF_ONE.finditer(s)), None)
    if one and you != ("he" if one["he"] else "she"):
        out.append(unasked.U["wrong_you"].format(word="a man" if one["he"] else "a woman"))
    return list(dict.fromkeys(out))


def own_kin(npc_id: str, said: str) -> list[str]:
    """(f1168) Whom of their own family a person written in data speaks of though nothing written of them holds one: "I have a name for my
    kid too". A line each."""
    from npc import unasked, voiced
    block, _ = written_as(npc_id)
    if not block:
        return []
    ours = lambda x: ([x] if isinstance(x, str) else [t for k, v in x.items() if k not in ("asked", "exchanges") for t in ours(v)] if isinstance(x, dict)
                      else [t for v in x for t in ours(v)] if isinstance(x, (list, tuple)) else [])      # what is asked of them says nothing of what is so
    held = " ".join(ours(block)).lower()
    has = lambda words: re.search(rf"\b(?:her|his|their|my) (?:\w+ ){{0,2}}?(?:{'|'.join(map(re.escape, words))})\b", held)      # hers, and not what she calls you
    out, every = [], "|".join(re.escape(w) for g in unasked.U["kin"] for w in g)
    for group in unasked.U["kin"]:
        one = "|".join(sorted(map(re.escape, group), key=len, reverse=True))
        some = r"(?:\w+ ){0,2}?"
        m = re.search(rf"\b(?:my|our) {some}({one})\b(?! (?:{every})\b)|\bI(?:'ve| have| had|'d| lost| left)(?: got| had| lost)? (?:an?|one|two|three|four) {some}({one})\b(?!['’]s\b|(?: \w+){{0,3}} (?:who|that)\b|(?: \w+)? (?:follow|ask|come|tell|run|stop|try)\b)", " ".join(voiced.sentences(said)), re.I)      # (f1180) not "I had a kid last spring who"
        if m and not has(group):
            out.append(unasked.U["no_kin"].format(kin=(m[1] or m[2]).lower()))
    return out


DID = re.compile(r"(?:^|[.!?,;:] |\b(?:and|but|then|because|so) )(?:he|she) (?:never |always |only |just |nearly |almost |still )?"
                 r"(was|had|did|didn['’]t|wasn['’]t|couldn['’]t|thought|took|went|came|got|kept|left|ran|told|said|made|knew|fell|lost|broke|\w+ed)\b", re.I)


def of_a_stranger(npc_id: str, said: str, handed: str, talk: str, now: str = "") -> list[str]:
    """(f1171) Whether a person written in data tells what somebody did whom nothing `handed` to them holds: told of an apprentice of yours, "He was
    fast. He ended up in the dirt". `handed` holds what they said themselves before this; what you said of somebody (`talk`) they may say after
    you, and ask about, and to you they may speak of you. (f1180) Of a beast that the line put to them (`now`) names, they may tell."""
    from npc import unasked, voiced
    block, _ = written_as(npc_id)
    if not block or named(block, " ".join((said, handed, talk))) or _somebody_else().search(handed) or re.search(r"\b(?:wo)?m[ae]n\b", handed, re.I) or re.search(rf"\b(?:{'|'.join(unasked.U['beasts'])})s?\b", now, re.I):
        return []
    yours = set(voiced.level(talk)) - {"was", "had", "did"}
    told = (m for s in voiced.sentences(said) if "?" not in s and not re.search(r"\byou", s, re.I) for m in DID.finditer(s))
    return [unasked.U["no_stranger"]] if any(m[1].lower() not in yours for m in told) else []


def _swaps(line: str, asked: str) -> bool:
    """(f1135) Whether two lines have you and me the other way round, by who stands before the words that they share: "You owe me one" does not ask
    what "I owe you one" does."""
    from engine import relevance
    from npc import voiced

    def by(text: str) -> dict[str, str]:
        one, out = "", {}
        for w in voiced.level(text):
            bare = w.split("'")[0]
            if bare in ("i", "you"):
                one = bare
            elif one and w not in relevance.STOP:
                out.setdefault(relevance.stem(w), one)
        return out
    a, b = by(line), by(asked)
    first = next((w for w in a if w in b), "")
    return bool(first) and a[first] != b[first]


@functools.cache
def _somebody_else() -> re.Pattern:
    """Somebody a line speaks of by what they are, and not by a name: "my mother", "the clerk", "that old man". (f1119) Not what somebody is likened to
    or said to be ("like a good friend", "a mother to you"), nor "the woman who taught you", who may be the very one. (f1129) "There's a woman at the gate" and "the girl by the fire" are somebody else."""
    from npc import unasked
    from world.loader import authored
    alt = lambda words: "|".join(sorted(words, key=len, reverse=True))
    roles, others = {r.replace("_", " ").split()[-1] for r in authored().roles}, {*unasked.U["others"]}
    likened = "".join(rf"(?<!\b{w} )" for w in ("like", "as", "she", "he", "she's", "he's", "she is", "he is", "she was", "he was", "be", "been", "such", "i'm", "i am", "you're", "you are", "we were"))
    apart = rf"{likened}an? (?:\w+ )?(?:{alt(roles | others)})(?! (?:to|for) (?:you|me|us)\b)|the (?:\w+ )?(?:{alt(others)})(?= (?:by|at|near|in|on|over|outside|behind|beside|there|looks|seems|sits|stands|is|was)\b)"
    return re.compile(rf"\b(?:{apart}|my (?:\w+ )?(?:{alt(roles | others | {*unasked.U['kin_kept']})})|the (?:\w+ )?(?:{alt(roles)})|(?:that|this) (?:\w+ )?(?:{alt(roles | others)}))s?\b(?!'| (?:who|that|whose)\b)", re.I)


def meant(block: dict, line: str, talk=(), heard=(), here=()) -> tuple[bool, str]:
    """(f1097) (whether a line asks after somebody by "she" or "he" alone, who that is): the one of that pronoun last named in the `talk`, else
    the only one that what they have told this character (`heard`, its texts) names; "" when nobody can be meant yet, or (f1105) when the line
    itself speaks of somebody else first ("The clerk was rude to me. What is wrong with her?"), or (f1119) names one of those `here` or with them."""
    from npc import voiced
    by = {PRONOUNS[w] for w in voiced.level(line) if w in PRONOUNS}
    if not by or named(block, _somebody_else().sub(" ", line)):
        return False, ""
    named_here = here and re.compile(rf"\b(?:{'|'.join(map(re.escape, here))})\b", re.I).search(line)
    if (other := named_here or _somebody_else().search(line)) and re.search(rf"\b(?:{'|'.join(PRONOUNS)})\b", line[other.end():], re.I):
        return True, ""
    could = lambda text: [k for k in named(block, text) if block["people_of"][k]["is"] in by]
    last = next((who[-1] for t in reversed(list(talk)) if (who := could(t))), "")
    of = {k for t in heard for k in could(t)}
    return True, last or (next(iter(of)) if len(of) == 1 else "")


def notes(block: dict, now: dict, told=(), slots: dict | None = None) -> dict[str, str]:
    """(f1093) What the game itself has to say of what they know, where getting it wrong would cost the character dear: each row's `note` that is
    true, by the row's id."""
    from npc import unasked
    return {r["id"]: unasked.fill(r["note"], slots or {}) for r in block.get("knows") or () if r.get("note") and unasked.holds(r, now, told)}


def _unheard(row: dict) -> dict:
    """The row as it is known when it need not have been heard of before."""
    return {**row, "when": {k: v for k, v in (row.get("when") or {}).items() if k != "heard"}}


def uncalled(line: str, name: str) -> str:
    """(f1165) What is said to somebody without their name where it only calls to them: "Goodbye, Maren." is near to nothing else with a Maren in it."""
    who = "|".join(map(re.escape, sorted({name, *name.split()} - {""}, key=len, reverse=True)))
    if not who:
        return line
    at = rf"(?:{who})(?![\w'’])"
    out = re.sub(rf"(^|[.!?]\s*){at}[,\s]*", lambda m: m[1], line or "", flags=re.I)
    return re.sub(rf"(?<!\bis)(?<!\bto)(?<!\bof)(?<!\bfor)(?<!\bare)(?<!\babout)(?<!\bwith)(?<!\bnamed)(?<!\bcalled)(?<!\byou're)(?<!\bthe)(?<!\band)[,\s]+{at}(?=\s*(?:[.!?,]|$))", "", out, flags=re.I).strip()


def known_lines(block: dict, line: str, now: dict | None = None, told=(), slots: dict[str, str] | None = None, talk=(), here=()) -> Own:
    """(f861) What a person written in data knows of their own (their block's `knows`) that may bear on `line`, what was said to them: a row
    without `asked` always, and with no id; then those with it that the line may ask for, as the lines in `asked` do (engine/relevance.py
    asked_for), the nearest first, each with its id, for the reply to say whether it does. (f1055) One is asked for outright when the line is
    one of its own said again (config.SIM_ASKED), and is as near as the nearest, or nearly. A row whose `when` is not true is not known
    (npc/unasked.py holds: `now` the words of this moment, `told` the ids of the rows they have said); `slots` fill its text. Of the rows
    marked `brings` that they have not told this character, the nearest to the line is theirs to bring up when it is near
    (config.SIM_BRINGS), and before it, however far, one that is true only now (it has a `when`); (f1098) a line nearer to any other row is about that, and brings
    nothing. What a row `says` is words for
    it, by which it is known to have been told (f1133). (f1097) A "she" or a "he" is somebody (meant, by the `talk` so far): a row that names others and not that
    one is not near, and while nobody can be meant, none that names somebody is asked for outright. (f1105) What is known of that one comes before
    what is known of nobody; a row that asks for its own "she" in the very words of the line stays near, and with somebody else meant by the talk
    neither is asked for outright: whom the line is after is then the reply's to read. One named outright is known of, told of before or not. (f1094) One they have told this character says so of itself, and `shown` tells when one has been. (f1093) In a fight (`now`'s), a row that is not of one is there only when it is asked for outright."""
    from engine import relevance
    from engine.entities import GENDER, gendered
    from npc import unasked, voiced
    line, own_name = uncalled(line, block.get("name", "")), block.get("name", "")
    spoken_of = {*named(block, line)}
    rows = {r["id"]: r for r in block.get("knows") or () if unasked.holds(r, now or {}, told) or spoken_of & {*named(block, r["text"])} and unasked.holds(_unheard(r), now or {}, told)}
    says = {i: unasked.fill(r["text"], slots or {}) for i, r in rows.items()}
    after, whom = meant(block, line, talk, [says[i] for i in rows if i in told], here)
    asks = {i: [says[i], *(uncalled(x, own_name) for x in r["asked"] if not _swaps(line, x))] for i, r in rows.items() if "asked" in r}
    near = relevance.asked_in(line, asks)                                    # (f1146) one sentence of it may be what is asked
    about = {i: {*named(block, f"{rows[i]['text']} {rows[i].get('says', '')}")} for i in asks} if after else {}
    outright = max(config.SIM_ASKED, max(near.values(), default=0) - config.SIM_NEARLY)
    asked = {i for i, v in near.items() if v >= outright and not (after and about[i])}
    asks_so = [voiced.level(s) for s in re.findall(r"[^.!?]+\??", line)]
    in_so_many = {i for i in asks if any(voiced.level(uncalled(x, own_name)) in asks_so for x in rows[i]["asked"])}
    asked = asked & in_so_many or asked                                      # (f1124) asked in its very words, it is that and nothing near it
    if whom:                                                                 # "Who was she?" is asked as "Who was Ansa?" is, the nearest of it alone
        same = [i for i in asks if about[i] and whom not in about[i] and i in in_so_many]
        line = re.sub(rf"\b(?:{'|'.join(w for w, p in PRONOUNS.items() if p == block['people_of'][whom]['is'])})\b", block["people_of"][whom]["called"][0].capitalize(), line, flags=re.I)
        of_them = {i: v for i, v in relevance.asked_in(line, asks).items() if whom in about[i]}
        near = {**dict.fromkeys(same, 1.0), **of_them} or {i: v for i, v in near.items() if not about[i]}
        nearest = next(iter(of_them), "")
        asked = {nearest} if nearest and not same and of_them[nearest] >= config.SIM_ASKED else asked if not (of_them or same) else set()
    mine = {i: r["asked"] for i, r in rows.items() if r.get("brings") and i not in told}
    today = {i: x for i, x in mine.items() if "when" in rows[i]}
    if (now or {}).get("fight"):
        near = {i: v for i, v in near.items() if i in asked or "fight" in (rows[i].get("when") or {})}
    brings = config.SIM_BRINGS if len(line.split()) >= 4 else config.SIM_ASKED     # (f1147) "ah. trousers" is near to anything: a word or two is held to more
    own = next(iter(relevance.asked_for(line, today or mine, 1, 0 if today else brings)), "")
    if own and not today and own != next(iter(relevance.asked_for(line, asks)), ""):       # (f1098) the line, all of it, is nearer to something else they know: it is about that
        own = ""
    words = {i: unasked.fill(r["says"], slots or {}) for i, r in rows.items() if "says" in r and i not in told}
    had = gendered(unasked.U["had"], GENDER.get(block.get("gender"), "they"))
    says |= {i: f"{says[i]} {had}" for i, r in rows.items() if "asked" in r and i in told}
    return Own((*(("", says[i]) for i, r in rows.items() if "asked" not in r), *((i, says[i]) for i in near)),
               frozenset(i for i in near if i in asked), brings=(own, says.get(own, "")), says=words,
               marks={i: tuple(rows[i]["shown"]) for i in near if "shown" in rows[i]})


def make(block: dict, world, npc_id: str | None = None) -> NPC:
    """The record of the person `block` writes (its `id`, or `npc_id` when given): in no place, not gone, no regard, no memories, and the
    knowledge groups a person the world makes is given from their role (npc/life.py inner_life). A block with `voice` or `samples` keeps
    the voice it was written with (no kit habits, no rolled stance), as a person written by hand does. (f1054) Its `traits` and `concern`
    are theirs, never rolled."""
    from engine import circumstance, voices
    fields = {k: " ".join(str(block[k]).split()) for k in TEXTS if block.get(k) is not None}
    groups = ["everyone", *world.roles[fields["role"]].knowledge_groups]
    npc = NPC(id=npc_id or block["id"], location="", protected=bool(block.get("protected")), traits=list(block.get("traits") or ()),
              knowledge_groups=list(dict.fromkeys(g for g in groups if g)), **fields)
    circumstance.set_concern(npc, block.get("concern") or "", "written")
    if block.get("voice") or block.get("samples"):
        npc.speech = voices.own(block.get("samples") or ())
    return npc
