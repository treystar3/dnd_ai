"""(f460) A question the world asks in the middle of a turn ends the turn; the answer is the next line typed. (The rebuild's Stage 3,
Bundle C decision 10: a question inside a turn ends the operation, and the answer is the next input.) Before this, eleven places read the
answer at once with console.ask inside the turn: a y/n before an enchantment, an allocation or a discarded key item, which fork to
take, which roll to keep and whether to take the new ones, how to meet the watch, the stranger's two questions and the Executioner's one
in the quest Orenna, and the seal in the fight with the High Keeper. Each now asks with WorldScene.ask_next(kind, question, **data) and
finishes in on_answer_<kind>(asked, text) when the next line comes.

The question is kept in the save (storage/campaign.py save_question: the kv row `question`, present only while one stands), so a turn
rolled back takes its question back with it, a save closed on a question asks it again when it opens (run()), and a #command typed
meanwhile runs and leaves it standing. scenes/world.py handle() hands the next line to the handler before anything else reads it. A
handler returns True when the line was the answer (the turn is spent on it), False when it was not and the handler has said so in the
world's words, None when it was not and nothing was said: then handle() lets the question go with one of the lines here (dropped), and
either way the line is read as new. A question that needs a particular answer (a fork, a roll, the watch) is asked again instead, up to
TRIES lines, and then its own default applies, as the loops it replaces did. (f461) Maren's meeting, which read seven answers in one turn,
is stages of the same kind (scenes/mentor_actions.py on_answer_mentor), and fence() keeps every site honest: while a turn is open, any
console.ask that is not the game loop's own raises AskedInsideTurn, so the turn rolls back and the fault is in logs/crash.log.

The words that count as yes or no, TRIES and the dropped lines are in data/rules/questions.yaml, checked at startup (problems)."""
from __future__ import annotations

import random
import re
from contextlib import contextmanager
from pathlib import Path

import yaml
from core import yamlio
from engine import actor, streams
from engine.failures import DASH, MACHINERY

Q = yamlio.safe_load((Path(__file__).resolve().parent.parent / "data" / "rules" / "questions.yaml").read_text(encoding="utf-8"))
TRIES: int = int(Q.get("tries") or 3)


def _norm(text: str) -> str:
    return " ".join(re.sub(r"[^a-z0-9' ]+", " ", (text or "").lower()).split())


def _opens_with(text: str, phrase: str) -> bool:
    return bool(phrase) and (text == phrase or text.startswith(phrase + " "))


def yes_no(text: str) -> bool | None:
    """True for a line that says yes, False for one that says no, None for a line that is something else (an action, a question of the
    player's own). The longest opening that matches wins: "I do not" is a no though "I do" is a yes; "yesterday" is neither."""
    t = _norm(text)
    best, polarity = "", None
    for phrases, value in ((Q.get("yes") or [], True), (Q.get("no") or [], False)):
        for p in phrases:
            p = _norm(str(p))
            if _opens_with(t, p) and len(p) > len(best):
                best, polarity = p, value
    return polarity


def own_deed(text: str) -> bool:
    """(f713) A deed of the player's own, pointing at nothing asked ("I go to the Cinder Mug"): a new line, never an answer. (f833) The test
    at a question, read by the clarify question, and (f846) by the turn's rule (lets_go) a sentence at a time. It knows a line opening on
    "I" or "we" doing something (engine/actions.py first_person_action); a bare command ("go north") is bare_command's. f674's
    PartyActions.own_deed is another test for another use (a clause beside words to a companion: any "I" or "let's" but speech tags, or an
    ability's name)."""
    from engine import actions, candidates
    return bool(actions.first_person_action(text) and not candidates.points_back(text))


LETS_GO = ("command", "deed", "going")           # (f846) what a question's row may say lets it go (questions.yaml deed)
HERE_WORDS = frozenset(Q.get("command_words_here") or [])     # (f846) the words f846 added: the hire's test takes them only anchored
_WORDS = "|".join(re.escape(w) for w in sorted([*(Q.get("command_words") or []), *HERE_WORDS], key=len, reverse=True)) or "(?!x)x"
COMMAND = re.compile(rf"^\s*(?:please\s+)?({_WORDS})\b(?!,)")      # (f846) a bare command's opening word, the hire's test's too
GOING = Q.get("going") or {}
HABIT = Q.get("habit") or {}
ASKS = ("how", "what", "where", "why", "when", "who", "which", "can ", "could ", "do ", "does ", "did ", "is ", "are ", "will ", "would ",
        "should ", "tell me", "explain")


def _alt(words) -> str:
    return "|".join(r"\s+".join(map(re.escape, str(w).split())) for w in sorted(words or [], key=len, reverse=True)) or "(?!x)x"


PREPS = _alt(Q.get("preps"))                     # (f846) questions.yaml preps


def asks(sentence: str) -> bool:
    """(f846) The one reading of a question: a sentence asks when it holds a "?" or opens on a word that asks. A line answers a question
    back when every sentence asks (mentor.asks_back); a line in which any sentence asks lets no question go (it is said to the asker)."""
    low = (sentence or "").strip().lower()
    return "?" in low or low.startswith(ASKS)


def sentences(text: str) -> list[tuple[str, str]]:
    """(f846) The sentences of a line outside quotation marks, lowered, each with what follows a short opener and its comma ("ok, check
    my pack", "never mind, I walk over"; questions.yaml opener_words), or "" when it has none. Words in quotes are said, never done."""
    from engine import addressing
    out = []
    for part, quoted in addressing.parts(text or ""):
        if quoted:
            continue
        low = " ".join(part.lower().replace("’", "'").split()).strip(" .!;")
        head, comma, tail = low.partition(",")
        out.append((low, tail.strip(" ,") if comma and tail.strip(" ,") and len(head.split()) <= int(Q.get("opener_words") or 3) else ""))
    return out


def _any_asks(text: str) -> bool:
    from engine import addressing
    return any(asks(p) for p in addressing.clauses(text or ""))


def _plain(piece: str) -> str:
    """The piece with an adverb after "I" or "we" set aside ("I just want work" is a want, "I quietly walk off" a walk)."""
    from engine import entities
    return re.sub(rf"^((?:i|we)(?:'m|'re|\s+am|\s+are)?\s+)(?:(?:{_alt(entities.ADVERBS)})\s+)+", r"\1", piece)


def _first(piece: str) -> bool:
    """(f846) A piece that opens on the player doing something (engine/actions.py first_person_action), its adverb set aside."""
    from engine import actions
    return actions.first_person_action(_plain(piece))


def told_now(piece: str):
    """(f846) (verb, what follows it) of a piece told as the player's own deed now: "I walk", "we head", "I am walking", "I'm leaving";
    never past ("I walked", "I left": -ed, questions.yaml going.past_tense), never what they mean to do ("I'll head", "I'm going to"),
    never what they think or are. None for any other piece."""
    from engine import actions
    m = re.match(r"^(?:i|we)(?:'m|'re|\s+am|\s+are)?\s+([a-z']+)\b\s*(.*)$", _plain(piece))
    if not m or m.group(1) in actions.STATIVE or m.group(1) in ("going", "gonna", "about") or m.group(1).endswith("ed") \
            or m.group(1) in {v for v in (GOING.get("past_tense") or {}).values() if v}:
        return None
    if re.match(r"^(?:i|we)(?:'m|'re|\s+am|\s+are)\s", _plain(piece)) and not m.group(1).endswith("ing"):
        return None                              # "I'm sure", "I'm a sellsword": what they are
    return m.group(1), m.group(2).strip(" .!;,")


def command(piece: str):
    """(f846) The command word a piece opens on and what follows it, or None: a word of questions.yaml command_words or
    command_words_here, the assent forms ("go on", "go ahead") taken out, not followed by a comma ("look, ...") nor by "me" or "us"
    ("show me", "walk me through it"). The one test of a command's opening, the question rule's and the hire's (not_to_them)."""
    from engine import actions
    low = " ".join(actions.ASSENT.sub(" ", (piece or "").lower()).split())
    m = COMMAND.match(low)
    if not m or re.match(r"\s*(?:me|us)\b", low[m.end():]):
        return None
    return m.group(1), low[m.end():].strip(" .!;")


def habit(piece: str) -> bool:
    """(f846) A habit, never a deed nor a going (questions.yaml habit), by its strong forms only: a marker of how often or when
    ("mostly", "most days", "tomorrow"), a living ("for coin"), or an object with no determiner, way, pronoun or direction, a bare plural
    or a mass noun ("I mend things", "I fix clocks", "I pay attention"). Known error: "I buy rations" is read as a habit."""
    from engine import candidates, exits
    if re.search(rf"\b(?:{_alt(HABIT.get('markers'))}|{_alt(HABIT.get('purposes'))})\b", piece):
        return True
    det = _alt(HABIT.get("determiners"))
    said = told_now(piece) or command(piece)
    if not said:
        return False
    obj = (re.findall(r"[a-z']+", said[1]) or [""])[0]
    return bool(obj) and not (re.fullmatch(rf"{det}|{PREPS}", obj) or (obj in candidates.FUNCTION and not obj.endswith("s"))
                              or exits.direction_in(obj) or obj.endswith(("ing", "ly")))


def _content(words: str) -> list[str]:
    from engine import candidates
    return [w for w in re.findall(r"[a-z][a-z']+", words) if w not in candidates.FUNCTION and not re.fullmatch(rf"the|an?|some|this|that|{PREPS}", w)]


def anchored(word: str, rest: str, piece: str, here=None) -> bool:
    """(f846) Is what follows a command word anchored in the here and now? Nothing at all for a command that only looks (the action
    catalog's look and search words: "look around"); else a way out (exit), a place the engine knows (place), someone or something here
    (present), something carried (carried), or the character's own ("my pack"), each read by `here(what, words)`, the scene's own
    resolution, and every phrase after it so too. Never what speaks of the asker or for the player ("follow you", "open the door for
    me"), nor what points back at what was said ("leave it", "run through it")."""
    from engine import actions, candidates
    if re.search(rf"\b(?:me|us|myself|ourselves|{_alt(GOING.get('asker'))})\b", rest) or candidates.points_back(rest):
        return False
    if here is not None and here("exit", rest):
        return True                              # (f846) a way out, compared whole ("go north", never "go north a lot")
    segs = [x.strip(" ,") for x in re.split(rf"\b(?=(?:{PREPS})\b)", rest)]
    look = word in actions.BY_KIND["look"].words + actions.BY_KIND["look"].verbs + actions.BY_KIND["search"].words
    held = False
    for i, seg in enumerate(segs):
        if not _content(seg):
            continue
        mine = i == 0 and bool(re.match(r"(?:my|our)\b", seg))
        if not (mine or (here is not None and any(here(w, seg) for w in ("present", "carried", "place")))):
            return False
        held = True
    return held or look


def _one_command(p: str, here) -> bool:
    c = command(p)
    return c is not None and not habit(p) and anchored(c[0], c[1], p, here)


def bare_command(text: str, here=None) -> bool:
    """(f846) A bare command: no sentence of the line asks, and every sentence outside quotes (or what follows its short opener) opens on
    a command word whose words are anchored in the here and now (anchored). "check my pack", "ok, go to the market", "look around"; never
    "Sell swords, mostly", "Hunt beasts for coin", "Check. Got it.", "Leave it, I know it", "Walk with me", a #command."""
    if (text or "").lstrip().startswith(("#", "/")) or _any_asks(text):
        return False
    pieces = sentences(text)
    return bool(pieces) and all(_one_command(s, here) or (t and _one_command(t, here)) for s, t in pieces)


def _toward_asker(piece: str) -> bool:
    asker = _alt(GOING.get("asker"))
    return bool(re.search(rf"\b(?:{_alt(GOING.get('toward'))})\s+(?:{asker})\b|\b(?:{asker}|his|your|their)\s+way\b|\b(?:{_alt(GOING.get('closer'))})\b",
                          piece))


def moving(piece: str) -> bool:
    """(f846) A deed of going told as done now (told_now) with a word of going as the verb (engine/actions.py GO_WORDS: the verb, or
    after "and" or "then"), not to or with the asker, no habit. "I walk up to the notice board"; never "I walk over to her", "I walk with
    her", "I go where the work is", "I travel, mostly"."""
    from engine import actions
    said = told_now(piece)
    if not said or habit(piece) or _toward_asker(piece):
        return False
    return bool(actions.GO_WORDS.match(said[0]) or re.search(r"\b(?:and|then)\s+" + actions.GO_WORDS.pattern, said[1]))


PARTICLES = r"(?:(?:on|off|out|over|up|down|back|straight|ahead|away)\s+)*"


def _ends_at_way(clause: str, rest: str, here) -> bool:
    """(f846) A going's words after its verb are its way and nothing more, compared whole as sale_named compares a name (the scene's
    line_here): a way out's own words ("north", "out the north gate", "the north road"), or to, toward, into or for a place's whole name
    other than here ("to the market"); the asker after it at most. A leaving with a way (a word of going, then one of going.away: "I walk
    on toward the market") may name a second thing after the place ("and the notice board"). Anything else after the way (a time, a
    season, a purpose, a reason, a second thing after a plain going) makes the line an answer."""
    from engine import actions
    said = told_now(clause)
    verb = said[0] if said else ""
    leaving = bool(re.match(rf"^(?:{_alt(GOING.get('away'))})\b", rest)) and (bool(actions.GO_WORDS.fullmatch(verb))
                                                                          or verb in (GOING.get("verbs") or ()))
    m = re.match(rf"^{PARTICLES}(?:(to|toward|towards|into|for)\s+)?(.*)$", rest)
    lead, way = m.group(1), re.sub(rf"\s+(?:past|by)\s+(?:{_alt(GOING.get('asker'))})$", "", m.group(2).strip(" ,."))
    if not way:
        return False
    if not lead:
        return bool(here("exit", way))
    if here("place", f"{lead} {way}"):
        return True
    second = re.fullmatch(r"(.+?)\s+and\s+the\s+[a-z']+(?:\s+[a-z']+)?", way) if leaving else None   # (f846) a leaving with a way may name a second thing
    return bool(second and here("place", f"{lead} {second.group(1)}"))


def _clause_ok(clause: str, subject: str, here) -> bool:
    """(f846) One clause of a line she lets through: an anchored bare command, a going told now that ends at its way (the subject of the
    sentence lent to a clause after "and" or a comma), or a gesture the engine's own list knows ("I nod")."""
    if _one_command(clause, here):
        return True
    full = clause if re.match(r"^(?:i|we)\b", clause) or not subject else f"{subject} {clause}"
    said = told_now(full)
    if said and not habit(full) and not _toward_asker(full) and _ends_at_way(full, said[1], here):
        return True
    return bool(here("gesture", full))


def _going_somewhere(p: str, here) -> bool:
    """A sentence let through at her first two (R3): every clause of it (split at commas and at "and" before a verb) an anchored bare
    command, a going told now that ends at its way (a way out, or a place other than here), or a gesture. "I go to the market and sell
    furs", "I go to the temple, I'm a priest", "I head south in spring" are answers."""
    if here is None:
        return False
    det = _alt(HABIT.get("determiners"))
    clauses = [c.strip(" ,") for c in re.split(rf",|\band\b(?!\s+(?:{det})\b)", p) if c.strip(" ,")]
    subj = re.match(r"^((?:i|we)(?:'m|'re|\s+am|\s+are)?)\b", p)
    return bool(clauses) and all(_clause_ok(c, subj.group(1) if subj else "", here) for c in clauses)


def through(text: str, here=None) -> str:
    """(f846) At her first two, the line she lets go to the turn with her question kept: every sentence outside quotes (or what follows
    its opener) an anchored bare command or a going to somewhere anchored, none asking. "going" when one sentence goes somewhere, else
    "command"; "" for her answer ("Trading. I head to the market most days." is an answer: the going is typed alone). Whether she lets
    the player by is the turn's outcome: they stand in another place (scenes/mentor_actions.py settle_mentor)."""
    if (text or "").lstrip().startswith(("#", "/")) or _any_asks(text):
        return ""
    pieces = sentences(text)
    if not pieces or not all(_going_somewhere(s, here) or (t and _going_somewhere(t, here)) for s, t in pieces):
        return ""
    return "command" if bare_command(text, here) else "going"


def _past_asker(piece: str) -> bool:
    """(f846) A deed told now that goes past, by or around the asker, whatever the verb and whatever follows ("I brush past her toward
    the market")."""
    return bool(told_now(piece)) and bool(re.search(rf"\b(?:{_alt(GOING.get('past'))})\s+(?:{_alt(GOING.get('asker'))})\b", piece))


def leaves_alone(text: str) -> str:
    """(f846) A leaving with nowhere to go (questions.yaml going), the line's last sentence outside quotes told now, no habit, no
    sentence asking: past, by or around the asker whatever the verb ("I shoulder past her"); keeping on ("I keep walking"); a word of
    going then away, on, off or out ("I walk away", "I head off"); or a leaving word ("I leave.", "I turn and leave"); after it nothing,
    or the asker. "I leave the fighting to others", "I walk away from fights", "I step out of the way" are answers. Past, by or around
    the asker may have a way after it ("I shoulder past her toward the middle of town"): "way", the line then goes on to the turn;
    else "alone", the line is spent on it; "" for none."""
    from engine import actions
    if (text or "").lstrip().startswith(("#", "/")) or _any_asks(text):
        return ""
    pieces = sentences(text)
    if not pieces:
        return ""
    last = pieces[-1][1] or pieces[-1][0]
    said = told_now(last)
    if not said or habit(last):
        return ""
    verb, rest = said
    asker = _alt(GOING.get("asker"))
    whole = f"{verb} {rest}".strip()
    going_ = rf"(?:{actions.GO_WORDS.pattern}|{_alt(GOING.get('verbs'))})"
    lead = rf"(?:[a-z']+(?:\s+(?:{asker}))?\s+and\s+)?"
    past = rf"(?:.+?\s+and\s+)?[a-z']+\s+(?:{_alt(GOING.get('past'))})\s+(?:{asker})"
    if re.fullmatch(rf"{past}\s+(?:toward|towards|to|into|through)\b.*", whole):
        return "way"                                 # (f846) said of her, with where to after it: she lets them by, the going is tried
    return "alone" if (re.fullmatch(past, whole)
                       or re.fullmatch(rf"(?:{_alt(GOING.get('keep'))})\s+[a-z]+ing", whole)
                       or re.fullmatch(rf"{lead}{going_}\s+(?:{_alt(GOING.get('away'))})(?:\s+from\s+(?:{asker}))?", whole)
                       or re.fullmatch(rf"{lead}(?:{_alt(GOING.get('leaves'))})(?:\s+(?:{asker}))?", whole)) else ""


def own_deed_in(text: str, here=None) -> bool:
    """(f846) Any deed of the player's own in the line, from her third stage on: f833's test (own_deed) a sentence at a time, outside
    quotes, after an opener, its adverb set aside, never a habit and never to or with the asker; or a deed of going (moving: "I walk past
    her" points back at nothing asked, though "her" is in it). No sentence of the line asks."""
    from engine import candidates
    if (text or "").lstrip().startswith(("#", "/")) or _any_asks(text):
        return False
    return any(p and not habit(p) and not _toward_asker(p) and ((_first(p) and not candidates.points_back(p)) or moving(p) or _past_asker(p))
               for s, t in sentences(text) for p in (s, t))


def deed_row(asked: dict, data: dict | None = None):
    """(f833) What lets this question go: its kind's row in questions.yaml deed, or its stage's row for a kind with stages. None for a kind
    or stage with no row (the startup check allows none)."""
    row = ((Q if data is None else data).get("deed") or {}).get((asked or {}).get("kind", ""))
    if isinstance(row, dict):
        row = row.get(((asked or {}).get("data") or {}).get("stage", ""))
    return row


def letting(asked: dict, text: str, acting: str, claims=None, here=None) -> str:
    """(f846) What in this line, typed by the character `acting`, lets the open question go, as its row says: at a row of "going" (her
    first two) the line let through (through: "going" or "command", her question kept until the turn's outcome); else "deed" (any deed
    of the player's own) or "command" (a bare command); "" for none. A line the kind claims as its answer first (`claims`) lets nothing
    go. Never for a question whose data names another character (the sale's actor, her questions' actor). `here(what, words)`: the
    scene's reading of what is here (a way out, a place, someone or something present, something carried)."""
    who = ((asked or {}).get("data") or {}).get("actor")
    if who and who != acting:
        return ""
    row = deed_row(asked)
    things = set(row) if isinstance(row, list) else set()
    if "going" in things:
        found = through(text, here)
        found = found if found == "going" or "command" in things else ""
    else:
        found = ("deed" if "deed" in things and own_deed_in(text, here) else "command" if "command" in things and bare_command(text, here)
                 else "")
    return "" if not found or (claims is not None and claims(asked, text)) else found


def lets_go(asked: dict, text: str, acting: str, claims=None, here=None) -> bool:
    """(f833) Does this line let the open question go? (f846) What its row in data says does (letting), read by the turn before any
    handler."""
    return bool(letting(asked, text, acting, claims, here))


def dropped(rng: random.Random | None = None, open_: bool = False) -> str:
    """The line read when a yes-or-no question was met with something else: the question is let go. Never the one shown last. (f844)
    `open_`: one of those that fit a question that is not yes or no (questions.yaml dropped_open)."""
    mine = actor.caches()
    lines_ = Q["dropped_open"] if open_ else Q["dropped"]
    pick = [l for l in lines_ if l != mine.said_question] or lines_
    mine.said_question = (rng or streams.get("scene")).choice(pick)
    return mine.said_question


def is_open(kind: str) -> bool:
    """(f845) Is a question of this kind one that is not yes or no (questions.yaml open_questions): its let-go line is dropped_open's."""
    return kind in (Q.get("open_questions") or ())


def open_problems(d: dict) -> list[str]:
    """(f845) For the startup check: open_questions is a list of the question kinds deed rows name, each once."""
    kinds, rows = d.get("open_questions"), d.get("deed") or {}
    if not isinstance(kinds, list) or not kinds or not all(isinstance(k, str) for k in kinds):
        return ["questions.yaml open_questions: needs a list of the kinds of question that are not yes or no"]
    bad = [f"questions.yaml open_questions: '{k}' is no question's kind (deed has no row for it)" for k in kinds if k not in rows]
    return bad + (["questions.yaml open_questions: a kind is there twice"] if len(set(kinds)) != len(kinds) else [])


def wait_answer(text: str) -> str:
    """(f844) The answer to "Sleep or wait?" in a line: "sleep", "wait" (awake), or "" when the line is neither (questions.yaml
    wait_lead, wait_tail, wait_sleep, wait_awake): "I'll sleep", "I'll stay up", "sleep, please"."""
    t = _norm(text)
    for _ in range(4):
        lead = next((w for w in sorted(Q["wait_lead"], key=len, reverse=True) if _opens_with(t, _norm(w))), "")
        tail = next((w for w in sorted(Q["wait_tail"], key=len, reverse=True) if t.endswith(" " + _norm(w))), "")
        if not lead and not tail:
            break
        t = t[len(_norm(lead)):].strip() if lead else t
        t = t[: -len(_norm(tail))].strip() if tail and t.endswith(_norm(tail)) else t
    return "sleep" if t in {_norm(w) for w in Q["wait_sleep"]} else "wait" if t in {_norm(w) for w in Q["wait_awake"]} else ""


def opens_on_wait(text: str) -> bool:
    """(f844) Does this line, its lead words set aside (questions.yaml wait_lead), open on a word of waiting or sleeping (wait_sleep,
    wait_awake): "I wait three hours", "I'll sleep until dawn"? Never a line of another deed ("I walk for three hours")."""
    t = _norm(text)
    for _ in range(4):
        lead = next((w for w in sorted(Q["wait_lead"], key=len, reverse=True) if _opens_with(t, _norm(w))), "")
        if not lead:
            break
        t = t[len(_norm(lead)):].strip()
    return any(_opens_with(t, _norm(w)) for w in Q["wait_sleep"] + Q["wait_awake"])


def wait_line(key: str, n: int = 0, **facts) -> str:
    """(f844) One of the wait's lines (questions.yaml wait_lines): asks, how_long or too_long, the n-th of its pool, facts filled in."""
    pool = Q["wait_lines"][key]
    return pool[n % len(pool)].format(**facts)


def coin_line(key: str, n: int = 0, **facts) -> str:
    """(f845) One of the coin question's lines (questions.yaml coin_lines): what_for, the n-th of its pool, facts filled in."""
    pool = Q["coin_lines"][key]
    return pool[n % len(pool)].format(**facts)


class AskedInsideTurn(RuntimeError):
    """(f461) console.ask was called while a turn was open. A question inside a turn ends the turn (WorldScene.ask_next); it is never
    read there."""


@contextmanager
def fence():
    """(f461) While a turn is open (scenes/world.py turn, and a #command), any console.ask that is not the game loop's own raises
    AskedInsideTurn: the turn rolls back and the fault is written down, so no site slips back to reading an answer in the middle of a
    turn. (f635) On the channel in use: whatever answers its ask at the time (the window's, a recording's, a test's) is wrapped and
    put back."""
    from ui import console
    ch = console.channel()
    real = ch.get("ask")

    def fenced(*a, **k):
        main = bool(k.get("main", a[0] if a else False))
        if not main:
            raise AskedInsideTurn("a line was asked for in the middle of a turn; a question ends the turn (engine/questions.py)")
        return real(*a, **k)
    ch.set("ask", fenced)
    try:
        yield
    finally:
        ch.set("ask", real)


def _row_problem(row) -> str:
    """(f846) Why a row is not one: `answer`, or a list of what lets it go, each one of LETS_GO, none twice. "" when it is one."""
    if row == "answer":
        return ""
    if not isinstance(row, list) or not row:
        return (f"'{row}' is no row: write answer (every line is its answer) or a list of what lets it go, of "
                f"{', '.join(LETS_GO)}, as [deed] or [command, deed] ('let_go' was f833's [deed])")      # (f846) the form it wants
    odd = [w for w in row if w not in LETS_GO]
    if odd:
        return f"{odd} is not what lets a question go ({', '.join(LETS_GO)})"
    return f"{row} names a thing twice" if len(set(row)) != len(row) else ""


def deed_problems(d: dict, scene=None) -> list[str]:
    """(f833) Every on_answer_<kind> the scene defines has a row in deed, and every row a handler; a kind whose handler reads stages
    (<kind>_stage_<stage> on the scene) has a row for each, and no other; every row says answer or (f846) lists what lets it go; a kind's
    settling (on_let_go_<kind>) and its claim on a line as its answer (claims_<kind>) belong to a kind that lets something go. No default:
    a kind with no row is a problem."""
    if scene is None:
        from core.interrupts import Interrupt
        from engine import crashlog
        try:
            from scenes.world import WorldScene as scene
        except Interrupt:
            raise
        except Exception as e:                          # (f833) written down, and a problem line of the check, beside data_check's own
            crashlog.record(e, "startup check: the questions' handlers (questions.yaml deed)")
            return [f"questions.yaml deed: the scene cannot be imported to read its questions' handlers: {e}"]
    names = [n for n in dir(scene) if callable(getattr(scene, n, None))]
    kinds = {n[len("on_answer_"):] for n in names if n.startswith("on_answer_")}
    rows = d.get("deed")
    if not isinstance(rows, dict):
        return ["questions.yaml deed: needs a row for each question's kind (what a deed of the player's own means there): "
                + ", ".join(sorted(kinds))]
    bad = [f"questions.yaml deed: no row for '{k}' (the scene answers it with on_answer_{k})" for k in sorted(kinds - set(rows))]
    bad += [f"questions.yaml deed: '{k}' has no on_answer_{k} on the scene" for k in sorted(set(rows) - kinds)]
    for k, row in rows.items():
        stages = {n[len(f"{k}_stage_"):] for n in names if n.startswith(f"{k}_stage_")}
        if stages or isinstance(row, dict):
            if not isinstance(row, dict):
                bad.append(f"questions.yaml deed {k}: a row for each of its stages, {sorted(stages)}")
                continue
            bad += [f"questions.yaml deed {k}: no row for its stage '{s}'" for s in sorted(stages - set(row))]
            bad += [f"questions.yaml deed {k}: '{s}' is no stage of it ({k}_stage_{s})" for s in sorted(set(row) - stages)]
            words_ = list(row.items())
        else:
            words_ = [("", row)]
        bad += [f"questions.yaml deed {k}{' ' + s if s else ''}: {_row_problem(w)}" for s, w in words_ if _row_problem(w)]
    for n in names:
        for head, what in (("on_let_go_", "settles a let go question of it"), ("claims_", "claims a line as its answer")):
            if n.startswith(head):
                k = n[len(head):]
                row = rows.get(k)
                if not any(isinstance(r, list) and r for r in (row.values() if isinstance(row, dict) else [row])):
                    bad.append(f"questions.yaml deed {k}: the scene {what} ({n}) but its row never lets one go")
    return bad


def past_problems(gw: dict) -> list[str]:
    """(f846) going.past_tense holds every verb the leaving governs (GO_WORDS' single words, going.verbs' base forms) with its past, so a
    verb added to either list without its past stops the game: the reading of "told now" never falls behind them."""
    from engine import actions
    pt = gw.get("past_tense")
    if not isinstance(pt, dict):
        return ["questions.yaml going.past_tense: needs each governed verb with its past ({verb: past}, null for a word that is no verb)"]
    governed = {w for w in actions.GO_WORDS.pattern.removeprefix("\\b(").removesuffix(")\\b").split("|") if re.fullmatch(r"[a-z]+", w)
                and not w.endswith("ing")}
    governed |= {w for w in (gw.get("verbs") or []) if isinstance(w, str) and not w.endswith("s")}
    return [f"questions.yaml going.past_tense: no past for '{w}' (a verb the leaving reads)" for w in sorted(governed - set(pt))]


def problems(data: dict | None = None, scene=None) -> list[str]:
    """For engine/data_check.py: a whole number of tries, enough words each way and none counting both ways, and at least six dropped
    lines, all different, none machinery, none with a dash, none a question. (f833) And the deed rows against the scene's handlers."""
    d = Q if data is None else data
    bad = []
    if not isinstance(d, dict):
        return ["questions.yaml: needs a mapping"]
    bad += deed_problems(d, scene)
    bad += open_problems(d)                                            # (f845)
    t = d.get("tries")
    if not isinstance(t, int) or isinstance(t, bool) or t < 1:
        bad.append("questions.yaml tries: needs a whole number of 1 or more")
    for key in ("yes", "no"):
        words = d.get(key)
        if not isinstance(words, list) or len(words) < 3 or not all(isinstance(w, str) and w.strip() for w in words):
            bad.append(f"questions.yaml {key}: needs at least three words")
    both = {_norm(str(w)) for w in (d.get("yes") or [])} & {_norm(str(w)) for w in (d.get("no") or [])}
    if both:
        bad.append(f"questions.yaml: {sorted(both)} count as both yes and no")
    cw = d.get("command_words")
    if not isinstance(cw, list) or not cw or not all(isinstance(w, str) and w.strip() == w and w == w.lower() and w for w in cw):
        bad.append("questions.yaml command_words: the words a bare command opens on, lowercase, each once")
    elif len(set(cw)) != len(cw):
        bad.append("questions.yaml command_words: a word is there twice")
    gw = d.get("going")
    for key in ("asker", "past", "leaves", "away", "keep", "toward", "closer", "verbs"):   # (f846) what a leaving is read by
        ws_ = (gw or {}).get(key) if isinstance(gw, dict) else None
        if not isinstance(ws_, list) or not ws_ or not all(isinstance(w, str) and w.strip() and w == w.lower() for w in ws_):
            bad.append(f"questions.yaml going.{key}: needs a list of lowercase words")
    bad += past_problems(gw if isinstance(gw, dict) else {})
    for key in ("markers", "purposes", "determiners"):                                          # (f846) what a habit is read by
        ws_ = (d.get("habit") or {}).get(key) if isinstance(d.get("habit"), dict) else None
        if not isinstance(ws_, list) or not ws_ or not all(isinstance(w, str) and w.strip() and w == w.lower() for w in ws_):
            bad.append(f"questions.yaml habit.{key}: needs a list of lowercase words")
    for key in ("preps", "command_words_here"):
        if not isinstance(d.get(key), list) or not d.get(key):
            bad.append(f"questions.yaml {key}: needs a list of words")
    ow = d.get("opener_words")
    if not isinstance(ow, int) or isinstance(ow, bool) or ow < 1:
        bad.append("questions.yaml opener_words: needs a whole number of 1 or more")
    for key, what in (("sale_lead", "come before"), ("sale_tail", "follow")):
        words_ = d.get(key)
        if not isinstance(words_, list) or not words_ or not all(isinstance(w, str) and w.strip() for w in words_):
            bad.append(f"questions.yaml {key}: the words that may {what} a name in the answer to who is sold to")
    lines_ = d.get("dropped")
    if not isinstance(lines_, list) or len(lines_) < 6 or not all(isinstance(l, str) and l.strip() for l in lines_):
        bad.append("questions.yaml dropped: needs at least 6 lines of text")
        return bad
    if len({l.strip().lower() for l in lines_}) != len(lines_):
        bad.append("questions.yaml dropped: a line is there twice")
    for l in lines_:
        hit = MACHINERY.search(l)
        if hit:
            bad.append(f"questions.yaml dropped: '{l}' speaks of the machinery ('{hit.group(0)}'); say it in the world's words")
        if DASH.search(l):
            bad.append(f"questions.yaml dropped: '{l}' carries a dash; the page carries none")
        if "?" in l:
            bad.append(f"questions.yaml dropped: '{l}' asks something; it lets a question go")
    return bad


actor.moved(__name__, {"_last": "questions.dropped()"})
