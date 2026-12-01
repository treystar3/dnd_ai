"""Bind local travel to the acting character's complete present motion and positive endpoint."""
import re

from engine import actions, addressing, clock, questions, weather
from scenes.listening import Listening


def _words(text):
    return " ".join(text.casefold().replace("\u2019", "'").split())


def _place(phrase, places):
    key = phrase.removeprefix("the ")
    matches = []
    for ref, value in places.items():
        labels = (value,) if isinstance(value, str) else value
        names = {_words(s).removeprefix("the ") for s in (*labels, ref.replace("_", " ")) if s}
        if key in names:
            matches.append(ref)
    return matches[0] if len(matches) == 1 else None


def chosen_destination(source, places):
    words = _words(source).rstrip(".!").strip()
    words = re.sub(r"^(?:and )?then(?:,\s*|\s+)", "", words)
    body = words
    progressive = re.match(r"^(?:i'm|i am|we're|we are) ", body)
    if progressive:
        body = body[progressive.end():]
    else:
        body = re.sub(r"^(?:i'll|i will|we'll|we will|i|we|please) ", "", body)
    if progressive and body.startswith("off "):
        motion = "off"
        argument = body.removeprefix("off ")
    else:
        verb = actions.GO_WORDS.match(body)
        if not verb or (verb[0].endswith("ing") and not progressive) or (progressive and not verb[0].endswith("ing")):
            return None
        motion = verb[0]
        argument = body[verb.end():].strip()
    if argument == "there":
        return _place(argument, places)
    if argument.startswith("for ") and motion not in {"head", "heading", "set out", "set off", "leave", "leaving", "off"}:
        return None
    approach = re.fullmatch(r"(?:(?:straight|directly|back|over|up|down|right) )*(?:to|for|into|onto) (.+)", argument)
    if not approach:
        return None
    positive, away, other = approach[1].partition(", away from ")
    dest = _place(positive.removesuffix(" on foot"), places)
    if away and (_place(other, places) in {dest, None}):
        return None
    return dest


def _independent(piece):
    # (c183) A buyer's order, wait or direct inquiry may finish before a journey; someone else's instructions may govern it.
    clean = _words(piece).rstrip(".!?;")
    if re.search(r"\b(?:if|unless|after|before|when|once|until|provided|assuming|depending|then|but|or|and)\b|:", clean):
        return False
    if piece.endswith("?"):
        return questions.asks(clean) and clean.startswith(("which ", "where ", "how ", "what "))
    deed = questions.told_now(clean)
    if not deed:
        return False
    if deed[0] == "wait":
        return bool(clock.said_hours(deed[1].removeprefix("for "), 0))
    allowed = {verb for kind in ("buy", "wait", "look") for verb in
               (*actions.BY_KIND[kind].verbs, *actions.BY_KIND[kind].words, kind)}
    return deed[0] in allowed and bool(deed[1]) and not re.search(r"\bto\b", deed[1])


def closed_address(words, recipient):
    """A complete social gesture addressed to a grounded person has no open instruction complement."""
    verb = re.fullmatch(r"(?:i|we) ([a-z]+) (?:(?:to|at) )?" + re.escape(_words(recipient)) +
                        r"(?: for (?:your|his|her|their|the) [a-z]+)?[.!]?", _words(words))
    return bool(verb and (verb[1] in {"thank", "greet", "apologize", "apologise"} or Listening.GESTURE.fullmatch(verb[1])))


def bounded_wait(words, duration, now):
    """A fixed wait may have an environmental purpose without making the journey depend on that purpose."""
    body = re.fullmatch(r"(?:i will|i'll|i|we will|we'll|we) (?:give it|wait(?: for)?) (.+)", _words(words).rstrip(".!"))
    if not body or not duration:
        return False
    amount, for_goal, goal = body[1].partition(" for ")
    if clock.said_hours(amount, now) != duration:
        return False
    if not for_goal:
        return True
    subject, to, change = goal.removeprefix("the ").partition(" to ")
    return bool(to and change.isalpha() and subject in weather.CONDITIONS)


def _pieces(whole_input):
    pieces = []
    # (c183) Keep source offsets across apostrophe normalization. All intervening characters must be whitespace.
    normalized = whole_input.replace("\u2019", "'")
    end = 0
    for sentence in addressing.parts(whole_input):
        tail = normalized[end:]
        offset = end + len(tail) - len(tail.lstrip())
        if sentence.quoted or normalized[offset:offset + len(sentence.text)] != sentence.text or re.search(r"[‘]|(?<!\w)'", sentence.text):
            return []
        end = offset + len(sentence.text)
        literal = whole_input[offset:end]
        start = 0
        for boundary in re.finditer(r"(?:,\s*|\s+)(?P<link>(?:and )?then\b)", sentence.text, re.I):
            pieces.append(literal[start:boundary.start()].strip())
            start = boundary.start("link")
        pieces.append(literal[start:].strip())
    return [] if normalized[end:].strip() else pieces


def qualified_focus(whole_input, journey, qualification, previous):
    """Rejoin a final literal journey and its detached qualification after verified, complete earlier actions."""
    pieces = _pieces(whole_input)
    if not pieces or any(p.rstrip(".!;") not in previous and not _independent(p) for p in pieces[:-1]):
        return ""
    focus = pieces[-1]
    left, found, right = focus.partition(journey)
    if found and not left.strip() and right.lstrip(" ,").rstrip(".!") == qualification.rstrip(".!"):
        return focus
    return ""


def source_for_destination(whole_input, destination, places, *, previous=()):
    if chosen_destination(whole_input, places) == destination and destination in places:
        return whole_input.strip()
    if destination not in places:
        return ""
    pieces = _pieces(whole_input)
    if len(pieces) < 2:
        return ""
    hits = []
    for piece in pieces:
        target = chosen_destination(piece.rstrip(";"), places)
        if target == destination:
            hits.append(piece)
        elif not target and not _independent(piece) and (hits or piece.rstrip(".!;") not in previous):
            return ""
    return hits[0] if len(hits) == 1 else ""
