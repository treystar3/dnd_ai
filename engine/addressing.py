"""(f649) Who a typed line speaks to, read from where a name stands in it, never from a name anywhere in it.

A line speaks to someone when a sentence or the words said begin with their name ("Kennard, guard me", "Kennard guard me", "Kennard
attacks the wolf", "Kennard and Raerei, hold back"), when a name said alone begins the next sentence's words ("Kennard! Fall back!"),
when a sentence calls them at its end or in its middle ("Cover me, Kennard!", "Cover Raerei, Kennard, while I take wolf 1"), when the
player tells, orders, asks, shouts or signals to them ("I tell Almund to take wolf 1", "I shout for Kennard to fall back", "I nod at
Kennard: take wolf 1"), when words in quotes are said to them by the sentence after ('"Cover Raerei," I tell Kennard.'), or when it
begins with the whole party ("Everyone, hold back"). A name followed by how they are ("Raerei is down") is spoken of, not to, and so
is any name elsewhere ("behind Kennard's shield"). What the player says they do themself in the same words ("Kennard, take wolf 1 and
I'll take wolf 0", "Kennard, I'll take wolf 1!") is cut off what is said to them and kept as the player's own (Address.mine).
The names of the player's own abilities and gear are taken out of a line before a word in it is read for what it asks (without):
"Guard Breaker" is a blow, "Shield Wall" a stance, never an order to guard (docs/design/21_play_faults_plan.md, B1).
(f841) A sentence that opens on a greeting, thanks, apology, assent or pause and then a name set off after it ("Thanks Maren", "Hey
Maren, what now?") is read as if the comma before the name were typed; a role of more than one word is called by its last word
set off by a comma ("Clerk, two rooms", "Thank you, Captain."), never alone; and a line that is a name and nothing more ("Smith.")
is said to them, with nothing said."""
from __future__ import annotations

import re
from typing import NamedTuple

from engine import candidates

BEFORE = "|".join(r"\s+".join(map(re.escape, w.split()))                       # (f841) words that may open a sentence before a called name
                   for w in sorted(candidates.I.get("before_a_called_name") or [], key=len, reverse=True)) or "(?!x)x"
PARTY = "*"                                          # who a line speaks to when it speaks to the whole party
APOS, DASH, QUOTES = chr(0x2019), chr(0x2014), '"' + chr(0x201C) + chr(0x201D)
GROUP = r"everyone|everybody|all of you|you all|y'all|party|team|you two|you both|you three|both of you|the both of you"
LEAD = r"(?:and\s+|now\s+|then\s+|so\s+|quick,?\s+)?"
TELLING = (r"(?:i\s+)?(?:tell|order|ask|command|urge|beg|shout|yell|call|cry|whisper|hiss|bark|say)(?:s|ed)?(?:\s+out)?\s+"
           r"(?:(?:for|to|at|over to|towards?)\s+)?")
SIGNING = r"(?:i\s+)?(?:signal|nod|gesture|motion|wave|beckon|point|turn|look|glance)(?:s|ed)?\s+(?:(?:for|to|at|over to|towards?)\s+)?"
CAUSING = r"(?:i\s+)?(?:have|has|get|gets|let|lets|make|makes)\s+"     # "I have Kennard guard me", "I let Kennard take wolf 1"
ASKED_OF = r"(?:who|what|where|when|why|how|if|whether|about|that|of)"   # (f650) "I ask the guard who he serves": spoken to, asked nothing to do
STATE = re.compile(r"^(?:is|was|isn't|wasn't|has|had|hasn't|looks|seems|lies|lay|stands there|sits|sat|stays down|groans|gasps|bleeds|'s)\b")
FIRST = (r"(?:i'll|i will|i shall|let me|myself|i(?!'m|'d|'ve)\s+(?!need\b|want\b|would\b|am\b|was\b|have\b|had\b|can'?t\b|cannot\b|"
         r"must\b|think\b|know\b|see\b|hope\b|beg\b|told\b|said\b|mean\b)\w+)")     # the player doing a thing; "I'm done for", "I need you to" are said
MINE = re.compile(rf"\s*(?:,\s*)?\b(?:and|while|then|so|now|but|as)\s+(?=(?:then\s+)?{FIRST})|,\s*(?=(?:then\s+|now\s+)?{FIRST})")   # (f841) "now I" too
BACK = re.compile(rf",\s*(?!(?:and\s+|then\s+|now\s+)?{FIRST})")             # where the words to the companion start again after the player's part


class Address(NamedTuple):
    who: tuple                                       # the ids spoken to, or (PARTY,)
    said: str                                        # what is said to them, lowered
    clause: str                                      # the clause it is said in, as typed
    mine: str                                        # what the player says they do themself in it ('' when nothing)


class Reading(list):
    """(f841) The addresses of a line, in order. by_forms: read only through f841's forms (as typed it spoke to no one). A caller that
    gives an order or an instruction from what is said gives it then only where its word opens the words said (opened): "Thanks
    Kennard, guard me" orders, "Thanks Raerei, that heal saved me" does not."""
    by_forms = False                                 # (f841) it rides on the list returned: a caller that filters into a new list loses it


class Part(NamedTuple):
    text: str                                        # a sentence of the line, or the words said in it
    quoted: bool                                     # it was words in quotes


def parts(text: str) -> list[Part]:
    """The sentences of a line and the words said in it, each its own, saying which were in quotes."""
    out = []
    for k, part in enumerate(re.split(f"[{QUOTES}]", (text or "").replace(APOS, "'"))):
        out += [Part(c.strip(), k % 2 == 1) for c in re.split(r"(?<=[.!?;])\s+|(?<=[.!?;])$", part) if c.strip(" .!?;,")]
    return out


def clauses(text: str) -> list[str]:
    """The sentences of a line and the words said in it, each its own: a quote is cut out of the narration around it."""
    return [c for c, _quoted in parts(text)]


def without(text: str, names) -> str:
    """The line with each of these names (the player's abilities, their gear) taken out, the longest first, so no word of theirs is
    read as what the line asks."""
    for n in sorted({n.strip() for n in names if n and n.strip()}, key=len, reverse=True):
        text = re.sub(rf"(?<![\w']){re.escape(n)}(?![\w'])", " ~ ", text, flags=re.I)
    return text


def _alt(forms, called: bool = False) -> str:
    """The forms of a name as one pattern. (f650) A form marked "~" ("~guard") counts only when the name is called ("Guard, ..."), never
    at the head of words that use it as a verb ("Guard the gate"); called=True gives those forms, else the others."""
    pick = {f[1:] if called else f for f in forms if f and f.startswith("~") == called}
    return "|".join(re.escape(f) for f in sorted({f.lower().replace(APOS, "'") for f in pick}, key=len, reverse=True))


def _heads(people: dict) -> dict:
    """(f841) {id: [the last word of a role of theirs]}: a role of more than one word ("~guild clerk"), when that word fits no one else
    here (no other role's last word, no other's form). Called only when a comma sets it off ("Clerk, two rooms", "Thank you, Captain.")."""
    heads, owned = {}, {}
    for pid, forms in people.items():
        for f in forms:
            low = (f or "").lower().replace(APOS, "'")
            owned.setdefault(re.sub(r"^(?:~|the\s+)", "", low), set()).add(pid)
            if low.startswith("~") and len(low[1:].split()) > 1:
                heads.setdefault(low[1:].split()[-1], set()).add(pid)
    out = {}
    for word, pids in heads.items():
        if len(pids) == 1 and not owned.get(word, set()) - pids:
            out.setdefault(next(iter(pids)), []).append(word)
    return out


def _set_off(low: str, names: str, every: str, heads: str, not_them: str) -> str:
    """(f841) A word of the list, then a name set off after it (the sentence ends, or a comma, "!" or "?" follows): the same words with
    the comma before the name typed ("thanks maren" as "thanks, maren"); after a colon, the words after it said to them as "Kennard:
    hold back" is ("hey kennard: hold back" as "hey, kennard, hold back"). A role's last word only when a comma and more words follow.
    Never when another part of the sentence opens on someone here ("Thanks Raerei, Kennard guard her"; a word only called counts there
    when it is set off, "..., guard!"): two people spoken to in one sentence are the reader's. Anything else is left as typed: "Thanks Maren for the help" and "Sorry Kennard got hurt" are no one's."""
    foe = rf"(?!(?:{not_them})(?![\w']))" if not_them else ""
    called = "|".join(x for x in (every, heads) if x)
    alone = rf"(?!.*[,:;]\s*{LEAD}(?:(?:{names}|{GROUP})(?![\w'])|(?:{called})\s*(?:[,:;!?.]|$)))"     # no other part opens on someone here
    role = rf"|(?:{heads}){alone}\s*,\s*\S.*" if heads else ""
    m = re.match(rf"^({LEAD}(?:{BEFORE}))\s+(?:{foe}((?:{every})(?:\s*(?:,|and|,\s*and)\s*(?:{every}))*)(?![\w']){alone}(\s*[,:!?].*|[\s.!?]*){role})$", low)
    if not m:
        return low
    if (m.group(3) or "").lstrip().startswith(":"):
        return f"{m.group(1)}, {m.group(2)}, {m.group(3).lstrip()[1:].strip()}"
    return f"{m.group(1)},{low[m.end(1):]}"


BEFORE_WORDS = {" ".join(w.split()) for w in candidates.I.get("before_a_called_name") or []}


def opened(said: str) -> str:
    """(f841) The words said to someone with an opening word of the list set aside, as f841's forms put it before them ("thanks, ...")."""
    head, comma, rest = said.partition(",")
    lead = " ".join(head.split())
    for w in ("and ", "now ", "then ", "so "):
        lead = lead[len(w):] if lead.startswith(w) else lead
    return rest.strip() if comma and lead in BEFORE_WORDS else ("" if lead in BEFORE_WORDS and not comma else said)


def split_mine(said: str) -> tuple[str, str]:
    """What is said to them, and what the player says they do themself in the same words: from "and I", "while I" or a comma before
    an "I", up to where the words to them start again ("Kennard, while I strike wolf 0, take wolf 1"). (f914) Public: a line to a
    companion that names no one is split by it too (scenes/party_actions.py own_part_deed)."""
    if re.match(rf"^\s*{FIRST}", said):              # all theirs: "I yell, and charge wolf 1"
        return "", said
    m = MINE.search(said)
    if not m:
        return said, ""
    start, said_end = m.end(), m.start()
    back = BACK.search(said, start)
    end = back.start() if back else len(said)
    rest = said[back.end():] if back else ""
    return (said[:said_end] + (", " if said[:said_end].strip() and rest else "") + rest).strip(" ,"), said[start:end]


def as_typed(text: str, people: dict, others=(), asks=None) -> list[Address]:
    """(f841) Who the line speaks to read as typed, without the forms f841 adds."""
    return addressed(text, people, others, asks, more=False)


def addressed(text: str, people: dict, others=(), asks=None, more=None) -> list[Address]:
    """Each clause of the line that speaks to someone. people: {id: [the forms of their name, the full name first]}. others: names
    that are not these people however they begin ("Wolf 1" when a companion is called Wolf). asks: whether words ask a companion
    something (the fight's order words); a sentence that asks, after one said to someone, is said to them too ("Kennard, I'm hurt.
    Cover me!"). (f841) Read as typed first; only when as typed it speaks to no one, by the forms f841 reads (more): a name set off
    after a greeting with no comma, a role's last word, a line that is a name and nothing more."""
    if more is None:
        found = addressed(text, people, others, asks, more=False)
        if found:
            return found
        found = addressed(text, people, others, asks, more=True)
        found.by_forms = bool(found)
        return found
    roles = _heads(people) if more else {}
    hcalls = "|".join(re.escape(w) for w in sorted({w for ws in roles.values() for w in ws}, key=len, reverse=True))
    names = "|".join(f"(?:{_alt(f)})" for f in people.values() if _alt(f))
    calls = "|".join(f"(?:{_alt(f, True)})" for f in people.values() if _alt(f, True))
    if not names and not calls:
        return Reading()
    names = names or "(?!x)x"
    every = "|".join(x for x in (names, calls) if x)                    # a name, or one only called
    many = rf"(?:{every})(?:\s*(?:,|and|,\s*and)\s*(?:{every}))*"
    told = rf"(?:{names})(?:\s*(?:,|and|,\s*and)\s*(?:{names}))*"
    not_them = _alt(others)

    def who_in(s: str) -> tuple:
        alt = lambda forms: "|".join(x for x in (_alt(forms), _alt(forms, True)) if x)
        return tuple(pid for pid, forms in people.items() if alt(forms) and re.search(rf"(?<![\w'])(?:{alt(forms)})(?![\w'])", s))

    def head_of(s: str) -> tuple:
        return tuple(pid for pid, ws in roles.items() if s in ws)

    whole = (text or "").replace(APOS, "'").strip().strip(QUOTES).strip()
    out, waiting, carry, last_quote = Reading(), None, None, None
    for clause, quoted in parts(text):
        low = " ".join(clause.lower().split())
        foe_first = bool(not_them and re.match(rf"^{LEAD}(?:{not_them})(?![\w'])", low))    # "Wolf 1 is on me": the foe, not a companion
        low = low if foe_first or not more else _set_off(low, names, every, hcalls, not_them)
        alone = None if foe_first else (re.match(rf"^{LEAD}({many})[\s,:;!.{DASH}-]*$", low) or re.match(rf"^{LEAD}({GROUP})[\s,:;!.]*$", low))
        if alone:                                         # a name said alone: the words that follow are to them
            waiting = who_in(alone.group(1)) or (PARTY,)
            if more and clause == whole and waiting != (PARTY,) and alone.start(1) == 0:
                out.append(Address(waiting, "", clause, ""))   # (f841) a line that is a name and nothing more ("Smith."): said to them
            continue
        found, quote = None, None
        m = None if foe_first else re.match(rf"^{LEAD}((?:{names}))(?![\w'])([\s,:;!{DASH}-]*)(.*)$", low)
        if m and m.group(3) and (re.search(r"[,:;!]", m.group(2)) or not STATE.match(m.group(3))):   # "Raerei, is it dead?" is to her
            heads, said = [m.group(1)], m.group(3)
            more = re.match(rf"^(?:and\s+)?((?:{names}))\s*[,:;!]\s*(.*)$", said)     # "Kennard, Raerei, hold back": a list ends at its comma
            while more:
                heads.append(more.group(1))
                said = more.group(2)
                more = re.match(rf"^(?:and\s+)?((?:{names}))\s*[,:;!]\s*(.*)$", said)
            joined = re.match(rf"^and\s+((?:{names}))(?![\w'])\s+(.*)$", said)        # "Kennard and Raerei take wolf 1"
            if joined and not STATE.match(joined.group(2)):
                heads.append(joined.group(1))
                said = joined.group(2)
            found = (who_in(" , ".join(heads)), said)
        if found is None and calls and not foe_first:     # (f650) a name only called: "Guard, who do you serve?", never "Guard the gate"
            role = rf"|((?:{hcalls}))\s*,(?=\s*\S)" if hcalls else ""     # (f841) a role's last word, a comma and more words: "Clerk, two rooms"
            m = re.match(rf"^{LEAD}(?:((?:{calls}))\s*[,:;!]{role})\s*(.+)$", low)
            if m:
                found = (who_in(m.group(1)) if m.group(1) else head_of(m.group(2)), m.group(m.re.groups))
        if found is None:
            telling = rf"^{TELLING}({told})(?![\w'])\s*(?:(?:to\b|:|,)\s*(.*?)|({ASKED_OF}\b.*?|(?!to\b)\w.*?))?[\s.!;?]*$"
            lead = next((x for x in re.finditer(r"\s*,?\s+and\s+", low) if re.match(r"^i\s", low) and re.match(telling, low[x.end():])), None)
            m = lead and re.match(telling, low[lead.end():])  # (f654) "I charge wolf 1 and tell Kennard to hold back": the charge is the player's
            before = low[:lead.start()] if m else ""
            m = (m or re.match(telling, low)
                 or re.match(rf"^{CAUSING}({told})(?![\w'])\s+(.*?)[\s.!;]*$", low)
                 or re.match(rf"^{SIGNING}({told})(?![\w'])\s*(?::|to\b|,(?!\s*(?:and|then|so|before)\b)(?!\s*{FIRST}))\s*(.*?)[\s.!;]*$", low))
            if m:                                         # told "to" do it; a sign needs its words ("I look at Kennard, then take" is the player's)
                said = m.group(2) or ""
                quote = last_quote                        # '"Cover Raerei," I tell Kennard.'
                asked = m.group(3) if m.re.groups >= 3 else None
                found = (who_in(m.group(1)), said, asked, before)     # asked of ("if she is hurt"): nothing to do, the player's part kept
        if found is None:
            role = rf"|({hcalls})\s*,\s*(\S.*)" if hcalls else ""         # (f841) ...or in the middle: "Hey, clerk, two rooms"
            m = re.match(rf"^(.*?\S)\s*,\s*(?:({many})\s*,\s*(.*){role})$", low)
            rest = m and (m.group(3) if m.group(2) is not None else m.group(5))
            if m and not STATE.match(rest):
                found = (who_in(m.group(2)) if m.group(2) is not None else head_of(m.group(4)), f"{m.group(1)}, {rest}")
        if found is None:
            role = rf"|{hcalls}" if hcalls else ""         # (f841) ...or ending it after a comma: "Thank you, Captain."
            m = re.match(rf"^(.*\S)\s*,\s*((?:{many}){role})\s*[.!?]*$", low)
            if m:
                found = (who_in(m.group(2)) or head_of(m.group(2)), m.group(1))
        if found is None and more and asks is not None and asks(low) and not re.match(rf"^{LEAD}{FIRST}", low):      # (f1149) "kill the troll maren": what is asked is whole before the name, with no comma typed
            m = re.match(rf"^(.*\S\s+(?:it|him|them|me|us|now|please{'|' + not_them if not_them else ''}))\s+({many})\s*[.!?]*$", low)
            if m:
                found = (who_in(m.group(2)), m.group(1))
        if found is None:
            m = re.match(rf"^{LEAD}(?:{GROUP})\b[\s,:;!]*(.*)$", low)
            if m and m.group(1):
                found = ((PARTY,), m.group(1))
        if found is None and waiting:                     # "Kennard!" then "I yell, and charge" is all the player's (split_mine)
            found = (waiting, low)
        if found is None and carry and asks is not None and asks(low) and not re.match(rf"^\s*{FIRST}", low):
            found = (carry, low)
        waiting = None
        carry = found[0] if found is not None else None
        last_quote = clause if quoted and found is None else None
        if found is not None and found[0]:
            asked = found[2] if len(found) > 2 else None
            if asked is not None:                         # what is asked of them is nothing to do; after it, the player's own (own_part judges it)
                after = re.search(r"(?:,\s*|\s+)(?:and then|then|and|while)\s+|:\s*", asked)
                said, mine = "", asked[after.end():] if after else ""
            else:
                said, mine = split_mine(found[1])
            if not said.strip(" .!?;,") and quote is not None:          # the words told are the quote before: '"Hold back," I tell Kennard'
                said = " ".join(quote.lower().split())
            mine = mine.strip(" .,;:!")
            typed = " ".join(clause.split())
            at = typed.lower().rfind(mine) if mine else -1
            mine = typed[at:at + len(mine)] if at >= 0 else mine
            before = found[3] if len(found) > 3 else ""
            if before:                                    # (f654) the deed before the telling, as typed
                mine = typed[:len(before)] + (" . " + mine if mine else "")
            out.append(Address(found[0], said, clause, mine))
    return out


ARTICLE = re.compile(r"^(?:the|an|a)\s+")


def look_forms(words: str) -> list[str]:
    """(f853) The forms a look or a trade is called by, its article folded: typed with "the", "a" or "an", or with none when called."""
    core = ARTICLE.sub("", " ".join((words or "").lower().replace(APOS, "'").split()))
    return [f"the {core}", f"a {core}", f"an {core}", f"~{core}"] if core else []


def called(label: str, name: str = "", trade: str = "") -> list[str]:
    """(f853) The forms of a person known as `label`: their name's, the full name then the first, when the label is the name; else the
    look's (look_forms); and the trade's, which anyone can see."""
    low = " ".join((name or "").lower().split())
    out = [low, low.split()[0]] if label and label == name and low else look_forms(label)
    return out + [x for x in look_forms(trade) if x not in out]


def forms_of(person, who: str) -> list[str]:
    """(f853) What the character `who` (an id) may call this person by: what they know them as (npc/models.py NPC.label), and the
    trade."""
    return called(person.label(who), person.name, (person.role or "").replace("_", " "))


def spoken_of(text: str, people: dict) -> list[str]:
    """The ids of everyone named in a stretch of the line, in the order they are named."""
    low = " " + (text or "").lower().replace(APOS, "'") + " "
    hits = []
    for pid, forms in people.items():
        a = _alt(forms)
        m = re.search(rf"(?<![\w'])(?:{a})(?!\w|'(?!s\b))", low) if a else None          # "Raerei's" is Raerei
        if m:
            hits.append((m.start(), pid))
    return [pid for _, pid in sorted(hits)]
