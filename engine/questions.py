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
TRIES lines, and then its own default applies, as the loops it replaces did. (f1237) A question that stands with its answers printed
under it (questions.yaml door) is answered at the answer door instead (scenes/answer_door.py), and waits until it is. (f461) fence() keeps every site honest: while a turn is
open, any console.ask that is not the game loop's own raises AskedInsideTurn, so the turn rolls back and the fault is in logs/crash.log.

The words that count as yes or no, TRIES and the dropped lines are in data/rules/questions.yaml, checked at startup (problems)."""
from __future__ import annotations

import random
import re
import unicodedata
from contextlib import contextmanager
from pathlib import Path

import yaml
from core import yamlio
from engine import actor, streams
from engine.failures import DASH, MACHINERY

Q = yamlio.safe_load((Path(__file__).resolve().parent.parent / "data" / "rules" / "questions.yaml").read_text(encoding="utf-8"))
TRIES: int = int(Q.get("tries") or 3)


def _norm(text: str) -> str:
    return " ".join(re.sub(r"[^a-z0-9' ]+", " ", (text or "").lower().replace("’", "'")).split())     # (f990) a phone's apostrophe is one too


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


COURTESIES, PLAIN_ONLY = frozenset(Q.get("courtesies") or []), frozenset(Q.get("plain_yes_only") or [])     # (f990) what may stand by a plain yes, and the questions that want one
REFUSE_TOO = ("no", "not", "good", "anyway", "all", "same")     # (f990) words these questions use that also refuse: "I'm good", "thanks anyway"


def plain_yes(asked: dict, text: str) -> bool:
    """(f990) A yes, and nothing beside it but courtesies and the question's own words (of its last sentence with a question mark)."""
    asking = _norm(" ".join(re.findall(r"[^.?!]*\?", asked["question"])[-1:])).split()
    own = {w for w in asking if w.isalpha() and w not in REFUSE_TOO} | COURTESIES
    rest, yeses = _norm(text), sorted(map(_norm, Q["yes"]), key=len, reverse=True)
    while cut := next((p for p in yeses if _opens_with(rest, p)), ""):
        rest = rest[len(cut):].strip()
    return "?" not in text.lower().replace("why not?", "") and set(rest.split()) <= own


def refers_to_previous(text: str) -> bool:
    """Whether the actor points back to the subject already established."""
    from engine import candidates
    return candidates.points_back(text)


def own_deed(text: str) -> bool:
    """(f713) A deed of the player's own, pointing at nothing asked ("I go to the Cinder Mug"): a new line, never an answer. (f833) The test
    at a question, read by the clarify question, and (f846) by the turn's rule (lets_go) a sentence at a time. It knows a line opening on
    "I" or "we" doing something (engine/actions.py first_person_action); a bare command ("go north") is bare_command's. f674's
    PartyActions.own_deed is another test for another use (a clause beside words to a companion: any "I" or "let's" but speech tags, or an
    ability's name)."""
    from engine import actions
    return bool(actions.first_person_action(text) and not refers_to_previous(text))


LETS_GO = ("command", "deed")                   # (f846) what a question's row may say lets it go (questions.yaml deed)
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
    """(f846) The one reading of a question: a sentence asks when it holds a "?" or opens on a word that asks. A line in which any
    sentence asks lets no question go (it is said to the asker)."""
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


def marked(text: str) -> bool:
    """(f954) Whether a line carries a question mark (a bare yes with one is asked about, not given)."""
    return bool((text or "").partition("?")[1])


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


def _past_asker(piece: str) -> bool:
    """(f846) A deed told now that goes past, by or around the asker, whatever the verb and whatever follows ("I brush past her toward
    the market")."""
    return bool(told_now(piece)) and bool(re.search(rf"\b(?:{_alt(GOING.get('past'))})\s+(?:{_alt(GOING.get('asker'))})\b", piece))


def own_deed_in(text: str, here=None) -> bool:
    """(f846) Any deed of the player's own in the line: f833's test (own_deed) a sentence at a time, outside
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
    """(f846) What in this line, typed by the character `acting`, lets the open question go, as its row says: "deed" (any deed of the
    player's own) or "command" (a bare command); "" for none. A line the kind claims as its answer first (`claims`) lets nothing go.
    Never for a question whose data names another character (the sale's actor, the wait's). `here(what, words)`: the scene's reading of
    what is here (a way out, a place, someone or something present, something carried)."""
    who = ((asked or {}).get("data") or {}).get("actor")
    if who and who != acting:
        return ""
    row = deed_row(asked)
    things = set(row) if isinstance(row, list) else set()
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


DOOR_ASKS = {                                    # (f1237) what the asking of each door question fills in, and the cases it may be asked in
    "law": (("guard", "fine", "days", "jail_cost", "jail"), ("arrested", "above", "jailed", "short", "stopped", "stopped_short")),
    "reforge_take": (("new", "old"), ()),
    "executioner": (("press",), ()),
}
DOOR_WORDS = ("printed", "cost", "means", "sure", "sure_asks", "verb")       # (f1237) an answer's own words, in the save as in data


def door_kind(kind: str) -> dict:
    """(f1237) The row of a kind of question answered at the answer door (questions.yaml door); {} for any other kind."""
    return ((Q.get("door") or {}).get("kinds") or {}).get(kind) or {}


def at_door(asked: dict | None) -> bool:
    """(f1237) Is this kept question one answered at the answer door?"""
    return bool(asked and door_kind(asked.get("kind", "")))


def plain_word(text: str) -> bool | None:
    """(f1237) True for a yes with nothing beside it but courtesies, False for such a no, None for any other line."""
    text = unicodedata.normalize("NFKC", text or "")                         # a phone's own question mark is one too
    said = yes_no(text)
    if said:
        return True if plain_yes({"question": ""}, text) else None
    return False if said is False and not marked(text) and plain_no(text) else None


def after_no(text: str) -> str:
    """(f1235) What follows the no a line opens on ("no, the second one": "the second one"); "" for a bare no and for a line with none."""
    if yes_no(text) is not False:
        return ""
    t = _norm(text)
    return t[len(max((p for p in map(_norm, map(str, Q["no"])) if _opens_with(t, p)), key=len)):].strip()


def plain_no(text: str) -> bool:
    """(f1235) A no, and nothing beside it but courtesies."""
    return yes_no(text) is False and set(after_no(text).split()) <= COURTESIES


def place_in_list(said: str, n: int, bare_one: bool = False) -> int | None:
    """(f954, f1235) The place, from 0, that these words are in a list of `n` ("2", "number one", "the second one", "the last"); -1 past its
    end; None for words that are no place. `bare_one`: "one" alone is the first."""
    W, words = Q["offer_which"], said.split()
    at = None
    if len(words) == 1 or (len(words) == 2 and words[0] in W["number_lead"]):
        at = int(words[-1]) if words[-1].isdigit() else W["number"].get(words[-1])
        if not bare_one and len(words) == 1 and words[0] in W["number_needs_lead"]:
            at = None                                # (f954) "one" alone or after "take" names none: only "number one" is a place
    if at is None:
        rest = words[1:] if words and words[0] in W["place_lead"] else words
        rest = rest[:-1] if len(rest) > 1 and rest[-1] in W["after"] else rest
        at = W["place"].get(rest[0]) if len(rest) == 1 else None
    if at is None:
        return None
    at = n if at == -1 else at
    return at - 1 if 1 <= at <= n else -1


def past_the_list(text: str, n: int) -> bool:
    """(f1235) The line gives a place past the end of a list of `n` ("the third one" of two) and none inside it. It only ever holds a
    reading back: the model, offered numbers past the end or none at all, still gave "the fourth one" a place in every trial."""
    W, words = Q["offer_which"], _norm(text).split()
    ends = {"", "and", "then", *W["after"], *Q["sale_tail"]}            # "the third one", never "the third time"
    at = [W["place"][w] for w, then in zip(words, [*words[1:], ""]) if w in W["place"] and (then in ends or W["place"][w] <= n)]
    at += [int(w) if w.isdigit() else W["number"].get(w, 0) for lead, w in zip(words, words[1:]) if lead in W["number_lead"]]
    at += [int(w) if w.isdigit() else W["number"].get(w, 0) for w in words if len(words) == 1]
    return any(i > n for i in at) and not any(i == -1 or 1 <= i <= n for i in at)


CARD = ("settle", "close")                      # (f879) the kinds of deal card word (questions.yaml deal)


def unquoted(text: str) -> str:
    """(f879) The line as the card words read it: lowered, its punctuation and every apostrophe aside ("its a deal" is "it's a deal")."""
    return _norm((text or "").replace(chr(0x2019), "'")).replace("'", "")


def card_words(text: str, d: dict | None = None) -> tuple[str, str, str]:
    """(f879) A line that is a deal card's word, whole (questions.yaml deal): ("settle" or "close", what follows the word once the
    courtesy words of sale_tail are set aside from the end, the word), or ("", "", "") for any other line. Punctuation and apostrophes
    are ignored (unquoted); what follows may only be a standing deal's buyer named, which the scene reads (scenes/shop_actions.py
    deal_intercept). The longest word wins; the word is given as data writes it, for deal.yields."""
    d = Q if d is None else d
    t = unquoted(text)
    best, kind, said = "", "", ""
    for k in CARD:
        for w in (d.get("deal") or {}).get(k) or []:
            flat = unquoted(str(w))
            if _opens_with(t, flat) and len(flat) > len(best):
                best, kind, said = flat, k, str(w)
    if not kind:
        return "", "", ""
    return kind, re.sub(rf"(?:^|\s)(?:{_alt(d.get('sale_tail'))})$", "", t[len(best):].strip()).strip(), said


def card_yields(word: str, d: dict | None = None) -> bool:
    """(f879) The owner's ruling (7): a close word of questions.yaml deal.yields closes a card only when it names the card's buyer, or
    when nobody but a card's buyer spoke to the player last."""
    return word in ((Q if d is None else d).get("deal") or {}).get("yields", [])


def card_problems(d: dict) -> list[str]:
    """(f879) For the startup check: questions.yaml deal holds settle and close words, each a list, none both ways (apostrophes aside),
    none a bare yes or no (one word of the yes or no lists); yields, close words only, not all of them (one always closes); and lead,
    the words that may open the answer to "which deal?"."""
    deal = d.get("deal")
    if not isinstance(deal, dict):
        return ["questions.yaml deal: needs settle, close, yields and lead, the words typed to settle or close a deal card"]
    bad = []
    for key in (*CARD, "yields", "lead"):
        ws_ = deal.get(key)
        if not isinstance(ws_, list) or not ws_ or not all(isinstance(w, str) and unquoted(w) for w in ws_):
            bad.append(f"questions.yaml deal.{key}: needs a list of words")
    words = {k: {unquoted(str(w)) for w in deal.get(k) or [] if isinstance(w, str)} for k in CARD}
    if words["settle"] & words["close"]:
        bad.append(f"questions.yaml deal: {sorted(words['settle'] & words['close'])} both settle and close a deal")
    bare = {unquoted(str(w)) for w in [*(d.get("yes") or []), *(d.get("no") or [])] if len(unquoted(str(w)).split()) == 1}
    if (words["settle"] | words["close"]) & bare:
        bad.append(f"questions.yaml deal: {sorted((words['settle'] | words['close']) & bare)} is a bare yes or no, never a card word")
    ys = set(deal.get("yields") or [])
    if not ys <= set(deal.get("close") or []) or ys >= set(deal.get("close") or []):
        bad.append("questions.yaml deal.yields: some of the close words, never all (one close word always closes)")
    return bad


def offer_problems(d: dict) -> list[str]:
    """(f954) For the startup check: questions.yaml offer_which holds the answer to "which request?"'s words, each list lowercase words,
    place and number each a mapping of a word to a place in the list (1 or more; place may say -1, the last)."""
    ow = d.get("offer_which")
    if not isinstance(ow, dict):
        return ["questions.yaml offer_which: needs lead, agree, after, filler, place, place_lead, number, number_lead and number_needs_lead"]
    bad = []
    for key in ("lead", "agree", "after", "filler", "place_lead", "number_lead", "number_needs_lead"):
        ws_ = ow.get(key)
        if not isinstance(ws_, list) or not ws_ or not all(isinstance(w, str) and w.strip() and w == w.lower() for w in ws_):
            bad.append(f"questions.yaml offer_which.{key}: needs a list of lowercase words")
    for key, low in (("place", -1), ("number", 1)):
        m = ow.get(key)
        if not isinstance(m, dict) or not m or not all(isinstance(k, str) and k == k.lower() and " " not in k and isinstance(v, int)
                                                       and not isinstance(v, bool) and (v >= 1 or v == low) for k, v in m.items()):
            bad.append(f"questions.yaml offer_which.{key}: needs single lowercase words, each with its place in the list (1 or more"
                       + (", or -1 for the last)" if low == -1 else ")"))
    need = ow.get("number_needs_lead")
    if isinstance(need, list) and isinstance(ow.get("number"), dict) and not all(w in ow["number"] for w in need):
        bad.append("questions.yaml offer_which.number_needs_lead: each word must be one of number's")      # (f954)
    return bad


def open_problems(d: dict) -> list[str]:
    """(f845) For the startup check: open_questions is a list of the question kinds deed rows or (f1237) the door name, each once."""
    kinds, rows = d.get("open_questions"), {**(d.get("deed") or {}), **((d.get("door") or {}).get("kinds") or {})}
    if not isinstance(kinds, list) or not kinds or not all(isinstance(k, str) for k in kinds):
        return ["questions.yaml open_questions: needs a list of the kinds of question that are not yes or no"]
    bad = [f"questions.yaml open_questions: '{k}' is no question's kind (deed has no row for it)" for k in kinds if k not in rows]
    return bad + (["questions.yaml open_questions: a kind is there twice"] if len(set(kinds)) != len(kinds) else [])


def plain_problems(d: dict) -> list[str]:
    """(f990) For the startup check, where the file has the key: courtesies are words in lower case, plain_yes_only kinds with a deed row."""
    bad = []
    for key, fits, what in (("courtesies", lambda w: w.strip() and w == w.lower(), "words in lower case"),
                            ("plain_yes_only", lambda k: k in (d.get("deed") or {}), "kinds of question that deed has a row for")):
        got = d.get(key, [])
        odd = [w for w in got if not isinstance(w, str) or not fits(w)] if isinstance(got, list) else [got]
        if odd:
            bad.append(f"questions.yaml {key}: needs a list of {what}, not {odd}")
    return bad


def door_problems(d: dict, scene=None) -> list[str]:
    """(f1237) For the startup check: each kind of question at the answer door has its asking in code (DOOR_ASKS) and a settle_<kind> on the
    scene; each menu two to nine answers, each once and each written; an answer that is done for good has its sure line, the question of
    it for the model and its verb, or none of the three, in every case it is asked in; every place is one the asking fills; no dash."""
    import string
    at = "questions.yaml door"
    D = d.get("door")
    if not isinstance(D, dict) or not isinstance(D.get("kinds"), dict) or not isinstance(D.get("reads"), list):
        return [f"{at}: needs kinds, each question answered at the door, and reads, those of them the model reads"]
    if scene is None:
        from engine import crashlog
        with crashlog.carried("startup check: the scene that settles the door's questions (questions.yaml door)"):
            from scenes.world import WorldScene as scene
    if scene is None:
        return []                                        # deed_problems says so
    bad = [f"{at}.reads: '{k}' is no kind of the door" for k in D["reads"] if k not in D["kinds"]]

    def words(where: str, text, places=(), needed: bool = True) -> None:
        if not isinstance(text, str) or needed and not text.strip():
            bad.append(f"{where}: needs its words")
            return
        try:
            named = {f for _, f, _, _ in string.Formatter().parse(text) if f is not None}
        except ValueError as e:
            bad.append(f"{where}: '{text}' cannot be filled in ({e})")
            return
        bad.extend(f"{where}: nothing fills in {{{p}}}" for p in sorted(named - set(places)))
        if DASH.search(text):
            bad.append(f"{where}: '{text}' carries a dash; the page carries none")

    def extra(where: str, row: dict, known) -> None:
        bad.extend(f"{where}: '{k}' is nothing the door reads" for k in row if k not in known)

    extra(at, D, ("reads", "confirm", "if", "jail", "jail_free", "kinds"))
    for key in ("confirm", "if", "jail", "jail_free"):
        words(f"{at}.{key}", D.get(key), ("days", "jail_cost") if key.startswith("jail") else ())
    for kind, row in D["kinds"].items():
        where = f"{at} {kind}"
        if kind not in DOOR_ASKS or not callable(getattr(scene, f"settle_{kind}", None)):
            bad.append(f"{where}: no such question is asked at the door (questions.DOOR_ASKS, settle_{kind} on the scene)")
            continue
        places, cases = DOOR_ASKS[kind]
        menus, options = (row.get(k) if isinstance(row.get(k), dict) else {} for k in ("menus", "options"))
        extra(where, row, ("who", "none", "at_last", "yes", "no", "menus", "options"))
        for key in ("who", "none"):
            words(f"{where} {key}", row.get(key, ""), places if key == "who" else (), needed=False)
        if not menus:
            bad.append(f"{where}: needs menus, each a question and its answers")
        for name, menu in menus.items():
            codes = menu.get("options") or []
            extra(f"{where} {name}", menu, ("ask", "asks", "options"))
            words(f"{where} {name}: ask", menu.get("ask"), places)
            words(f"{where} {name}: asks", menu.get("asks", ""), places, needed=False)
            if not 2 <= len(codes) <= 9:
                bad.append(f"{where} {name}: needs at least two answers and at most 9")
            if len(set(codes)) != len(codes):
                bad.append(f"{where} {name}: an answer is there twice")
            bad += [f"{where} {name}: '{c}' has no words in options" for c in codes if c not in options]
            bad += [f"{where} {key}: '{row[key]}' is no answer of {name}" for key in ("at_last", "yes", "no") if key in row and row[key] not in codes]
        for code, option in options.items():
            extra(f"{where} {code}", option, (*DOOR_WORDS, *cases))
            for case in ("", *(c for c in cases if c in option)):
                said, its = {**option, **(option[case] if case else {})}, f"{where} {code}{' ' + case if case else ''}"
                if case:
                    extra(its, option[case], DOOR_WORDS)
                for key in DOOR_WORDS:
                    words(f"{its}: {key}", said.get(key, ""), places, needed=key in ("printed", "means"))
                if len({bool(said.get(key)) for key in ("sure", "sure_asks", "verb")}) > 1:
                    bad.append(f"{its}: sure, sure_asks and verb are written all three or not at all")
    return bad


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
    return after_wait_opening(text) is not None


def after_wait_opening(text: str) -> str | None:
    """(c160) Keep the remainder so an entire simple wait can be checked with the clock's existing duration reader."""
    t = _norm(text)
    for _ in range(4):
        lead = next((w for w in sorted(Q["wait_lead"], key=len, reverse=True) if _opens_with(t, _norm(w))), "")
        if not lead:
            break
        t = t[len(_norm(lead)):].strip()
    for phrase in sorted(Q["wait_sleep"] + Q["wait_awake"], key=len, reverse=True):
        if _opens_with(t, _norm(phrase)):
            return t[len(_norm(phrase)):].strip()
    return None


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
    claim on a line as its answer (claims_<kind>) belongs to a kind that lets something go. No default: a kind with no row is a problem."""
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
        if n.startswith("claims_"):
            k = n[len("claims_"):]
            row = rows.get(k)
            if not any(isinstance(r, list) and r for r in (row.values() if isinstance(row, dict) else [row])):
                bad.append(f"questions.yaml deed {k}: the scene claims a line as its answer ({n}) but its row never lets one go")
    return bad


def past_problems(gw: dict) -> list[str]:
    """(f846) going.past_tense holds every verb of going (GO_WORDS' single words) with its past, so a verb added there without its past
    stops the game: the reading of "told now" never falls behind them."""
    from engine import actions
    pt = gw.get("past_tense")
    if not isinstance(pt, dict):
        return ["questions.yaml going.past_tense: needs each governed verb with its past ({verb: past}, null for a word that is no verb)"]
    governed = {w for w in actions.GO_WORDS.pattern.removeprefix("\\b(").removesuffix(")\\b").split("|") if re.fullmatch(r"[a-z]+", w)
                and not w.endswith("ing")}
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
    bad += card_problems(d)                                            # (f879)
    bad += offer_problems(d)                                           # (f954)
    bad += plain_problems(d)                                           # (f990)
    bad += door_problems(d, scene)                                     # (f1237)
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
    for key in ("asker", "past", "toward", "closer"):              # (f846) what a deed toward or past the asker is read by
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
