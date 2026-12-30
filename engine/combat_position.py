"""The named destination of a tactical move (f828)."""
from __future__ import annotations

import re

# (c149) A location is bound only as the object of the fighter's own movement.
_MOVE = re.compile(
    r"^(?:i\s+)?(?:(?:move|go|get|run|head|step|retreat|back|press|slip|duck|dive|scramble|climb|jump|leap|advance|dash|take cover)"
    r"\s+(?:(?:back|up|down|over)\s+)*(?:to|into|onto|behind|under|inside|towards?|for|against|in|on|across)"
    r"|enter|reach)\s+(.+)$", re.I)
_ARTICLE = re.compile(r"^(?:the|an?)\s+", re.I)
_HEAD_END = re.compile(r"\s+(?:of|above|over|between|beside|beyond|under|on|with)\s+")
_TENTATIVE = re.compile(
    r"^(?:(?:what (?:happens |would happen )?if|if|suppose|maybe|perhaps|i wonder (?:whether|if)|"
    r"i(?:'m| am) not sure (?:whether|about|if)|i(?:'m| am) (?:considering|thinking about)|i (?:consider|think about))\s+|"
    r"(?:can|could|should|would|may|might|dare|must|do)\s+(?:i|we)\s+|(?:i|we)\s+(?:could|should|would|may|might|couldn't|"
    r"cannot|can't|won't|wouldn't|(?:will|do|should|would|could|did) (?:not|never)|don't|never|were to|choose not to|decide not to|refuse to)\s+|"
    r"(?:don't|do not|never)\s+)", re.I)
_REACHABLE = re.compile(r"^(?:is|would) (.+?) (?:be )?(?:reachable|within reach|within a move|accessible)(?: from here)?$", re.I)


def _simple(s: str) -> str:
    return _ARTICLE.sub("", " ".join(re.findall(r"[a-z0-9]+", s.lower())))


def _named(text: str, zones: dict[str, str], descriptors: dict[str, list[str]] | None = None) -> list[str]:
    phrase = _simple(text)
    if not phrase:
        return []
    scores = {}
    for zid, name in zones.items():
        full = _simple(name)
        head = _HEAD_END.split(full)[0].split()
        if not head:
            continue
        forms = [full, " ".join(head), head[-1]]
        for form in forms:
            if phrase != form and not phrase.endswith(" " + form):
                continue
            if descriptors is None or set(phrase.split()) <= set(full.split()) | set(descriptors[zid]):
                scores[zid] = max(scores.get(zid, 0), len(form.split()))
    best = max(scores.values(), default=0)
    return [z for z, score in scores.items() if score == best]


def destination(text: str, fight, read_move: bool = False) -> tuple[bool, list[str] | None] | None:
    """(c149) A destination can be asked about or disavowed without authorizing a move into it."""
    line = text.strip().strip("* ").replace("’", "'")
    first = re.split(r"(?<=[.!?])\s+(?=[A-Za-z])", line, maxsplit=1)[0].strip()
    question = first.rstrip('"”* ').endswith("?")
    action = first.strip("*.!? ").strip()
    tentative = False
    while prefix := _TENTATIVE.match(action):
        tentative = True
        action = action[prefix.end():]
    reachable = _REACHABLE.fullmatch(action)
    if reachable:
        tentative, action = True, "reach " + reachable[1]
    direct = _MOVE.fullmatch(action)
    if not direct:
        return (False, None) if read_move and (question or tentative) else None
    committed = not (question or tentative)
    phrase = direct[1].strip()
    if not committed:
        phrase = re.split(r",|\s+(?:would|could|can|will|should)\s+(?:i|we|it|they|the)\b", phrase, maxsplit=1, flags=re.I)[0]
    if re.search(r"\b(?:and (?:then |i )?(?:strike|swing|attack|shoot|cast)|while i)\b", phrase, re.I):
        return None if committed else (False, None)
    if _simple(phrase) in ("high ground", "higher ground", "melee", "range", "reach", "safety", "cover"):
        return None if committed else (False, None)
    possible_foe = re.sub(r"^(?:nearest|closest|wounded|injured|first|second|third)\s+", "", _simple(phrase))
    if any(possible_foe == _simple(x.name) or possible_foe == re.sub(r"\s+\d+$", "", _simple(x.name)) for x in fight.fighters):
        return None if committed else (False, None)
    zones = fight.battlefield.zones if fight.battlefield else {}
    names, descriptors = {k: z.name for k, z in zones.items()}, {k: z.tags for k, z in zones.items()}
    options = re.split(r"\s+or\s+", phrase, flags=re.I)
    if len(options) > 1:
        matched = list(dict.fromkeys(z for option in options for z in _named(option, names, descriptors)))
        return committed, matched if len(matched) > 1 else []
    if re.search(r"\b(?:instead of|unless|if)\b", phrase, re.I):
        return False, None
    return committed, _named(phrase, names, descriptors)
