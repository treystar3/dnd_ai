"""The named destination of a tactical move and evidence about the position a round actually left."""
from __future__ import annotations

import re
from dataclasses import dataclass

from engine import spellcraft

# (c149) A location is bound only as the object of the fighter's own movement.
_MOVE = re.compile(
    r"^(?:i\s+)?(?:(?:move|go|get|run|head|step|retreat|back|press|slip|duck|dive|scramble|climb|jump|leap|advance|dash|take cover)"
    r"\s+(?:(?:back|up|down|over)\s+)*(?:to|into|onto|behind|under|inside|towards?|for|against|in|on|across)"
    r"|enter|reach)\s+(.+)$", re.I)
_ARTICLE = re.compile(r"^(?:the|an?)\s+", re.I)
_HEAD_END = re.compile(r"\s+(?:of|above|over|between|beside|beyond|under|on|with)\s+")
_CLAUSE = re.compile(r"[.,;:!?\n]|\s+(?:while|but|then|where|which|looking|watching|facing|beside)\s+", re.I)
_POSITION = re.compile(
    r"\byou\s+(?:are|stand|crouch|kneel|brace|plant yourself|take cover|find cover|shelter|huddle|settle|press|lean|"
    r"back|retreat|scramble|slip|move|step|duck|dive)(?:\s+(?:back|yourself|down|low|now))?\s+"
    r"(?:in|inside|into|on|onto|at|behind|under|against|within|atop)\s+|\byou (?:reach|enter)\s+|"
    r"\byour (?:back|shoulder|boots|feet) (?:press(?:es)? against|meet[s]?|touch(?:es)?|hit[s]?)\s+", re.I)
_COVER = re.compile(r"\byou (?:are (?:now )?(?:sheltered|protected) by cover|(?:have|gain|find|take) cover)\b", re.I)
_UNASSERTED = re.compile(r"\b(?:if|wish|imagine|as though|as if|unless|until|would|could|before|suppose)\b", re.I)
_TRAVERSAL = re.compile(r"\byou (?:move|step|retreat|back|scramble|slip|duck|dive|reach|enter)\b", re.I)
_FALL_BACK = re.compile(r"\byou (?:retreat|withdraw|fall back|pull back)(?:\s+(towards?|into|from|away from)\s+([^.,;:!?]+))?", re.I)
_CLOSE_IN = re.compile(r"\byou (?:close in on|charge at|advance on|rush at)\s+([^.,;:!?]+)", re.I)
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


@dataclass(frozen=True)
class Position:
    actor: str
    name: str
    here: str
    covered: bool
    zones: dict[str, str]
    movements: tuple[str, ...]
    crossed: frozenset[str]
    direction: str
    opponent: str
    mode: str

    def prompt(self) -> str:
        places = ", ".join(self.zones.values())
        movement = "; ".join(self.movements) or "no move recorded"
        return (f"\nCOMMITTED POSITION (after the exchange): {self.name}: {self.zones[self.here]}. "
                f"Cover available here: {'yes' if self.covered else 'no'}. "
                f"Movement this exchange: {movement}. Named places on this field: {places}.")

    def contradiction(self, text: str) -> str:
        for clause in _CLAUSE.split(re.sub(r'“[^”]*”|"[^"]*"', "", text)):
            if _UNASSERTED.search(clause) or clause.lstrip().lower().startswith("once "):
                continue
            away = _FALL_BACK.search(clause) if self.direction == "closed_in" else None
            if away:
                toward = (away[1] or "").lower() in ("toward", "towards", "into")
                phrase = re.split(r"\s+(?:and|as)\b", away[2] or "", maxsplit=1, flags=re.I)[0]
                reached_foe = toward and self.here in _named(phrase, self.zones)
                if reached_foe or _simple(phrase) == _simple(self.opponent):
                    return f"The fighter closed in on {self.opponent} this exchange. The passage describes a retreat."
            close = _CLOSE_IN.search(clause) if self.direction == "fell_back" else None
            if close and _simple(close[1]) == _simple(self.opponent):
                return f"The fighter fell back this exchange. The passage describes closing on {self.opponent}."
            occ = _POSITION.search(clause)
            matched_place = False
            if occ:
                place = re.split(r"\s+(?:and|as|from|to see|near|beside|toward|watching|facing)\b", clause[occ.end():], maxsplit=1, flags=re.I)[0]
                where = _named(place, self.zones)
                matched_place = bool(where)
                through = _TRAVERSAL.search(occ[0]) and self.crossed.intersection(where)
                if where and self.here not in where and not through:
                    return f"The acting fighter finished at {self.zones[self.here]}. The passage puts them at {self.zones[where[0]]}."
            if not self.covered and _COVER.search(clause) and (occ is None or matched_place):
                return f"The acting fighter has no cover at {self.zones[self.here]}."
        return ""

    def check(self, answer):
        return self.mode, self.contradiction(answer.text)


def position(fight, actor: str):
    from engine import combat, facts

    field, fighter = fight.battlefield, fight.get(actor)
    if field is None or fighter is None or fighter.zone_id not in field.zones:
        return None
    latest = facts.decided(fight)
    moves = [row for row in fight.facts if row.round >= latest and row.kind == "move" and row.by == fighter.id]
    reached = frozenset(row.figures["to"] for row in moves if row.figures.get("to") in field.zones)
    cover = spellcraft.zone_covered(fight, fighter.zone_id) or "covered" in fighter.position_tags
    # (c149) A relative direction is certain only for one opponent and one unopposed direction of movement.
    directions = {row.result for row in moves if row.result in ("closed_in", "fell_back")}
    foes = fight.enemies()
    opponent = foes[0].name if len(foes) == 1 else ""
    direction = next(iter(directions)) if opponent and len(directions) == 1 else ""
    if direction == "closed_in" and foes[0].zone_id != fighter.zone_id:
        direction = ""
    return Position(actor, fighter.name, fighter.zone_id, cover, {z.id: z.name for z in field.zones.values()},
                    tuple(row.line for row in moves if row.line), reached, direction, opponent, combat.RULES["position_passage"])

