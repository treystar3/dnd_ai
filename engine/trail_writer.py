"""Local narration of the observer's confirmed actions and evidence in the trail trial."""
import json
import re
from typing import Literal

from pydantic import BaseModel

from engine import actor, asked, budget, clock, operation
from llm.contracts import Narration
from llm.errors import LLMError


class Review(BaseModel):
    trail_status: Literal["usable", "lost", "unstated"]
    animals_visible: Literal["out_of_sight", "in_sight", "not_mentioned"]
    species: str
    watch_time: str
    follow_time: str = ""
    pursuit_action: str = ""
    finding_action: str = ""
    discovery_time: str
    discovery_immediate: bool
    other_claims: list[str]


WRITE = (
    "Write a factual account in natural second-person English using only the supplied record. "
    "Express every field. The record separates what you did, what you could still do, what you see, "
    "and what you remember. Include exact elapsed times as given. Use continuous prose without a menu, "
    "advice, invented details or deductions about why something happened."
)
CHECK = (
    "Read the passage alone and extract what it actually tells its reader. For trail_status, usable means the trail "
    "can be followed, lost means it can no longer be followed, and unstated means the page says neither. "
    "For animals_visible, map any statement that their makers cannot currently be seen to out_of_sight, visible animals "
    "to in_sight, and a passage saying nothing about seeing animals to not_mentioned. Give named species or empty string. "
    "Copy the exact duration spent observing at the same position into watch_time and the duration spent actively "
    "following an existing trail into follow_time. Independently of duration, copy the words asserting that the "
    "observer actually sets out, follows or pursues into pursuit_action, and an actual new discovery of tracks "
    "into finding_action. Leave these empty for possibilities, questions, conditions and reminders of old events. "
    "Copy the exact duration since "
    "the observer personally discovered the tracks into discovery_time. If the passage says you have only just "
    "discovered them, set discovery_immediate true and copy its exact words describing that immediate discovery "
    "into discovery_time, including the finding itself. Otherwise set discovery_immediate false. "
    "For an absent duration use an empty string. In other_claims list only remaining material assertions, including any "
    "claim about appearance, terrain, direction, hidden behavior, cause, track age, action taken or future success, "
    "even in the final clause. Do not duplicate extracted information there. Separate finding the sign from its maker "
    "leaving it. Use unstated for absent status or visibility."
)
MEANINGS = {
    "watch_minutes": "Minutes watching from one spot",
    "follow_minutes": "Minutes spent following these tracks",
    "found_tracks": "New tracks discovered in this search",
    "minutes_since_witnessed_find": "Minutes since you found the tracks",
    "trail_status": "Can follow this trail now",
    "quarry_unseen": "Animals out of sight",
    "track_species": "Identified track maker",
}

_ACTUAL_FIND = re.compile(
    r"(?:^|[.!?]\s+)you(?: have|['’]ve)?(?: just| now| personally| first)* "
    r"(?:discover(?:ed)?|find|found|spot(?:ted)?|notice(?:d)?|come across|came across) "
    r"(?:(?:a|the|these|some|fresh|new|set|series|of|animal)\s+)*(?:tracks?|signs?|prints?|trail)\b", re.I)
_PRIOR_SIGHT = re.compile(
    r"\b(?:lost sight of|last saw|no longer (?:see|visible)|"
    r"(?:vanish\w*|disappear\w*|slip\w*|mov(?:e|ed|ing)|pass\w*)\s+(?:from|out of)\s+"
    r"(?:(?:your|plain)\s+)?(?:view|sight|line of sight|field of vision))\b", re.I)
_PURSUIT = re.compile(
    r"(?:^|[.!;,]\s+)you\s+(?:(?:begin|start|continue|choose)(?:\s+to)?\s+(?:follow|pursu|track)\w*|"
    r"(?:set|head|strike)\s+(?:out|off)\s+(?:after|along|on|to (?:follow|pursue|track))|"
    r"(?:follow|followed|pursue|pursued)\s+(?:the|these|those|its|their)\s+)", re.I)


def _elapsed_matches(passage, phrase, minutes, *, immediate=False):
    if minutes is None:
        return not phrase and not immediate
    if not phrase:
        return False
    left = r"(?<!\w)" if phrase[0].isalnum() else ""
    right = r"(?!\w)" if phrase[-1].isalnum() else ""
    if not re.search(left + re.escape(phrase) + right, passage, flags=re.I):
        return False
    if immediate:
        return minutes == 0
    parts = re.split(r"\s+and\s+|,\s*", phrase, flags=re.I)
    values = [clock.sourced_wait(part, part, 0) for part in parts]
    if len(parts) > 1 and all(v is not None for v in values):
        return sum(values) == minutes
    return clock.sourced_wait(phrase, phrase, 0) == minutes


def render(facts: dict, fallback: str) -> str:
    from engine import observation_answers
    from llm.gateway import generate
    from ui import console
    if observation_answers.mode() != "composed" or not facts:
        return fallback
    if asked.serving() is not None:
        # (c126) Restart the telling with its checked words, without holding the save while the model runs.
        key = asked.key("trail_writer", "", json.dumps([facts, fallback], sort_keys=True), "passage")
        return asked.call("trail_writer", key, lambda: render(facts, fallback), outside=True)
    if operation.current() is not None:
        return fallback
    evidence = {meaning: facts[key] for key, meaning in MEANINGS.items() if key in facts}
    if "trail_status" in facts:
        evidence[MEANINGS["trail_status"]] = facts["trail_status"] == "usable"
    roles = {"actions_taken": ("watch_minutes", "follow_minutes", "found_tracks"),
             "opportunities": ("trail_status",), "observed": ("quarry_unseen", "track_species"),
             "memory": ("minutes_since_witnessed_find",)}
    record = {role: {key: {"meaning": MEANINGS[key], "value": evidence[MEANINGS[key]]}
                     for key in keys if key in facts} for role, keys in roles.items() if any(key in facts for key in keys)}
    request = json.dumps(record, ensure_ascii=False)
    reason = "generation unavailable"
    for attempt in range(2):
        if attempt and not asked.compute("trail_writer_rewrite_room", budget.room_for_passage):
            break
        try:
            draft = generate("narrate", WRITE, request, Narration, temperature=0.3, retries=1)
            page = console.as_shown("narrate", draft.text).strip()
            review = generate("canon_check", CHECK, page, Review, temperature=0, retries=1)
        except LLMError:
            break
        problems = []
        if review.trail_status != facts.get("trail_status", "unstated"):
            problems.append("trail_status")
        if review.animals_visible != ("out_of_sight" if facts.get("quarry_unseen") else "not_mentioned"):
            problems.append("quarry visibility")
        if facts.get("quarry_unseen") and _PRIOR_SIGHT.search(page):
            problems.append("an earlier sighting or departure is unknown")
        if review.species.casefold() != facts.get("track_species", "").casefold():
            problems.append("species")
        if not _elapsed_matches(page, review.watch_time, facts.get("watch_minutes")):
            problems.append("watch_minutes")
        if not _elapsed_matches(page, review.follow_time, facts.get("follow_minutes")):
            problems.append("follow_minutes")
        if "follow_minutes" not in facts and (review.pursuit_action or _PURSUIT.search(page)):
            problems.append("following is an available choice, not an action taken")
        discovery_age = facts.get("minutes_since_witnessed_find")
        discovery_quote = review.discovery_time
        if facts.get("found_tracks"):
            match = _ACTUAL_FIND.search(page)
            if review.discovery_immediate and not discovery_quote and match:
                discovery_quote = match.group().strip()
            if discovery_quote and discovery_age is None:
                discovery_age = 0
            finding = review.finding_action or (discovery_quote if review.discovery_immediate else "")
            if not match and (not finding or finding.casefold() not in page.casefold()):
                problems.append("new discovery by the observer")
        elif discovery_age != 0 and review.finding_action:
            problems.append("no new sign was discovered")
        if not _elapsed_matches(page, discovery_quote, discovery_age,
                                immediate=review.discovery_immediate):
            problems.append("minutes_since_witnessed_find")
        # (c126) A second opinion from the same model cannot supply evidence for an extra claim.
        problems.extend(review.other_claims)
        if page and not problems:
            observation_answers.trace(actor.who(), "trail_writer", ending="written", attempt=attempt + 1)
            return page
        reason = ", ".join(problems) or "empty passage"
        request = json.dumps({**record, "previous_draft": page, "issues_to_correct": reason}, ensure_ascii=False)
    observation_answers.trace(actor.who(), "trail_writer", ending="fallback", reason=reason)
    return fallback
