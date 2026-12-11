"""The current observer's encounter, for checking a passage against what can be seen."""
from __future__ import annotations

import re
from dataclasses import dataclass

from engine import arcs, combat, encounters, quests
from engine.names import cap_first

_NUMBERS = "zero one two three four five six seven eight nine ten eleven twelve".split()
_QUANTITY = r"(?:\d+|" + "|".join(_NUMBERS) + ")"
_SIGN = re.compile(r"\b(?:tracks?|prints?|trail|signs?|silk|webbing|spoor|marks?|droppings|scat|impressions|hoofprints|footprints)\b")
_TRACES = r"(?:tracks?|prints?|trails?|signs?|pelts?|carcass(?:es)?|bones?|scat|fur|hides?|skulls?|feathers?)"
_GONE = re.compile(r"\b(?:out of (?:your )?(?:sight|view)|(?:not|no longer) (?:in sight|visible|in view)|(?:lose|lost) (?:sight|contact|the trail|the tracks|them|it)|vanish(?:es|ed)?|disappear(?:s|ed)?|gone from (?:view|sight)|(?:cannot|can't|can no longer|do not|did not) (?:see|follow|find)|(?:trail|tracks|signs) (?:end|ends|fade|fades))\b")
_CONJECTURE = re.compile(r"\b(?:if|unless|perhaps|might|whether|would|could|hope|wish|wonder|imagine|seem to have|must have)\b")
_SLEEP = (r"(?:asleep|sleep(?:s|ing)?|doz(?:e|es|ing)|slumber(?:s|ing)?|(?:fall|falls|fell|fallen) asleep|"
          r"(?:drift(?:s|ed)?|sink(?:s)?|sank|slip(?:s|ped)?|settle(?:s|d)?) (?:fully |slowly |back )?"
          r"(?:into|to) (?:a )?(?:deep |deeper |restless )?(?:sleep|slumber))")
_AWAKE = r"(?:awake|alert|watchful|wide awake|(?:wake|wakes|woke|waking) up|awaken(?:s|ed)?)"
_GROUP = r"(?:the (?:creature|animal|group|pack|herd|quarry)|both of them)"
_INDIRECT = re.compile(r"\b(?:you (?:can )?(?:hear|smell|remember|recall)|(?:sounds?|scent|noise|howl|call|echo) of|"
                       r"(?:howls?|calls?|cries|footsteps) (?:echo\w*|carry|ring\w*|reach\w*)|(?:room|space|enough) for|"
                       r"(?:watch|wait|look|search) for|belongs? to|left by|made by)\b")
_COPULA = r"(?:(?:has|have|had|is|are|was|were|lie|lies|remain|remains|seem|seems|both|all|still|fast|already)\s+)*"
_NEG = r"(?:not|never|no longer)\s+(?:(?:yet|quite|fast|still)\s+)*"
_NEAR = r"(?:(?:(?:right|directly) )?(?:beside|next to) you|at your (?:feet|side|elbow)|within (?:your |arm's )?reach)"
_FAR = r"(?:far (?:off|away)(?: from you)?|at a distance|well beyond (?:your |arm's )?reach)"
_TRAIL_ONLY = re.compile(r"\b(?:only (?:the |their )?(?:tracks|signs|prints) (?:remain|are visible|can be seen)|all you (?:can )?see (?:are|is) (?:the |their )?(?:tracks|signs|prints))\b")


def _claims(text):
    plain = re.sub(r"\b(are|is|was|were|has|have|had|did|do|does)n't\b", r"\1 not", text.lower().replace("’", "'"))
    for sentence in re.findall(r"[^.!?;\n]+[.!?;]?", plain):
        if sentence.endswith("?"):
            continue
        for part in re.split(r"\s*[,;]\s*|\b(?:but|although|though|while|whereas|as(?= (?:the|a|an|your|you|it|they)\b))\b", sentence):
            if part.strip() and not _CONJECTURE.search(part):
                yield part.strip()


def _condition(clause, subject, animal, condition, opposite):
    return re.search(rf"\b{condition}\s+{animal}\b|{subject}\s+{_COPULA}(?:{condition}|{_NEG}{opposite})\b", clause)


def lost_line(count, person):
    """(f917) One animal is "it"; a person or several are "them"."""
    return encounters.CREATURE_RULES["observation"]["lost_one" if count == 1 and not person else "lost_many"]


@dataclass(frozen=True)
class Observation:
    stage: str
    name: str
    count: int
    asleep: bool
    close: bool
    watched: bool
    changed: bool
    names: tuple[str, ...] = ()
    introducing: bool = False
    wounds: tuple[str, ...] = ()
    person: bool = False

    @property
    def species(self):
        name = self.name.lower()
        plural = name if name.rsplit(" ", 1)[-1] in {"deer", "elk", "moose", "sheep", "fish"} else quests.plural(name)
        return name, plural

    def summary(self, already=""):
        lines = encounters.CREATURE_RULES["observation"]
        if self.stage == "lost":
            return lost_line(self.count, self.person)
        if self.stage != "sight":
            return lines[self.stage]
        parts = list(self.names)
        ordinary = self.count - len(parts)
        if ordinary:
            number = _NUMBERS[ordinary] if ordinary < len(_NUMBERS) else str(ordinary)
            parts.append(f"{number} {self.species[0] if ordinary == 1 else self.species[1]}")
        group = ", ".join(parts[:-1]) + " and " + parts[-1] if len(parts) > 1 else parts[0]
        result = lines["close" if self.close else "distant"].format(group=group)
        details = []
        if self.watched:
            condition = "asleep" if self.asleep else "awake"
            details.append(lines[f"{condition}_{'one' if self.count == 1 else 'many'}"])
        return " ".join([result, *(line for line in (*details, *self.wounds) if line.casefold() not in already.casefold())])

    def feedback(self, text: str):
        return self.review(text)[0]

    def completion(self, text: str):
        return self.review(text)[1] if self.changed else ""

    def review(self, text: str) -> tuple[str, str]:
        """(c111) A false claim needs a rewrite. A missing observation can accompany the original passage."""
        singular, plural = self.species
        animal = "(?:" + "|".join(re.escape(n) for n in {singular, plural}) + ")"
        named = rf"\b{animal}\b(?!['’]s|\s+{_TRACES}\b)"
        known = {name.lower() for name in self.names}
        labels = [named, rf"\b{_GROUP}\b", *(rf"\b{re.escape(n)}\b" for n in known)]
        target = "(?:" + "|".join(labels) + ")"
        identified = set()
        seen = lost = sign = False
        antecedent = self.watched
        for clause in _claims(text):
            direct = bool(re.search(target, clause))
            pronoun = antecedent and bool(re.match(r"(?:and )?(?:they|their|it|its|both|one of them)\b", clause))
            subject = rf"(?:{target}|\b(?:they|it)\b)" if pronoun else target
            related = direct or pronoun
            traces = bool(_SIGN.search(clause))
            sign |= traces
            if self.stage == "sight" and _TRAIL_ONLY.search(clause):
                return self.summary(), ""
            # (c111) A disappearing sound, or tracks left by wolves, tells nothing about the observer's contact with the wolves.
            if related and re.search(r"\b(?:not|never) (?:yet )?(?:vanish\w*|disappear\w*|gone|lost)\b", clause):
                gone = False
            else:
                gone = bool(_GONE.search(clause)) and (related or (self.stage == "lost_tracks" and traces)
                           or bool(re.search(r"\byou (?:lose|lost) (?:sight of (?:them|it)|contact with (?:them|it))\b", clause)))
            if gone:
                seen, lost = False, True
                antecedent = related
                continue
            if not related:
                antecedent = False
                continue
            activity = rf"{subject}\s+{_COPULA}(?:emerg\w*|stand\w*|rais\w*|turn\w*|stir\w*|crouch\w*|crawl\w*|sniff\w*|graz\w*|feed\w*|lie|lies|hunch\w*|trot\w*|watch\w*|approach\w*)\b"
            visible = rf"\byou (?:can (?:still )?)?(?:spot|see|watch(?: over)?|catch sight of|make out)\s+(?:(?:the|a|an|both|{_QUANTITY})\s+)?{subject}"
            asleep = _condition(clause, subject, animal, _SLEEP, _AWAKE)
            awake = _condition(clause, subject, animal, _AWAKE, _SLEEP)
            acting_in_view = bool(re.search(activity, clause) or re.search(visible, clause) or asleep or awake)
            witnessed = not _INDIRECT.search(clause) and (not traces or acting_in_view)
            if witnessed:
                seen, lost = True, False
                identified.update(n for n in known if re.search(rf"\b{re.escape(n)}\b", clause))
            antecedent = related
            if self.stage == "tracks" and witnessed and acting_in_view:
                return "Only the trail is in view. The quarry has not been sighted.", ""
            if self.stage != "sight" or not witnessed:
                continue
            if self.wrong_count(clause, named):
                return self.summary(), ""
            wrong_condition = awake if self.asleep else asleep
            if wrong_condition:
                return self.summary() + f" The observed quarry is {'asleep' if self.asleep else 'awake'}.", ""
            distance = _FAR if self.close else _NEAR
            if re.search(rf"{subject}\s+{_COPULA}{distance}\b", clause):
                return self.summary(), ""
            position = r"(?:far away from|well away from)" if self.close else r"(?:beside|next to|within (?:arm's )?reach of)"
            if re.search(rf"\byou (?:are|stand|remain|crouch|kneel|wait) (?:right )?{position} (?:the |those )?(?:{_QUANTITY} )?{subject}", clause):
                return self.summary(), ""
        if self.stage in ("lost", "lost_tracks"):
            if seen:
                return self.summary(), ""
            missing = not lost
        elif self.stage == "tracks":
            missing = not sign
        else:
            if lost:
                return self.summary(), ""
            missing = not seen or (self.introducing and known - identified)
        return "", self.summary(already=text) if self.changed and missing else ""

    def wrong_count(self, clause, named):
        for match in re.finditer(rf"\b({_QUANTITY})\s+(?:(more|other|additional)\s+)?{named}", clause):
            token, extra = match.groups()
            number = int(token) if token.isdigit() and len(token) < 8 else _NUMBERS.index(token) if token in _NUMBERS else self.count + 1
            total = re.search(r"\b(?:all you (?:can )?see (?:are|is)|there (?:are|is) (?:only|just)|you (?:can )?see (?:only|just))\s+$",
                              clause[:match.start()])
            if number > self.count or (extra and number >= self.count) or (total and number != self.count):
                return True
        return self.count == 1 and bool(re.search(rf"\b(?:another|a second|an additional)\s+{named}", clause))

    def for_narrator(self):
        facts = self.summary()
        if self.stage == "sight":
            condition = "asleep" if self.asleep else "awake"
            return f"{facts} The quarry is {condition}."
        if self.stage == "tracks":
            return f"{facts} Only signs are visible."
        return f"{facts} The quarry is out of view."


def read(ws, who: str, rows: list[dict]):
    if getattr(ws, "combat", None):
        return None
    me = ws.player_of(who)
    if not me:
        return None
    lead = getattr(me, "hunt", None) or {}
    latest = next((r for r in reversed(rows) if r.get("quarry_stage") and r.get("of") == who and r.get("place") == me.location), {})
    if not lead:
        if latest.get("quarry_stage") not in ("lost", "lost_tracks"):
            return None
        return Observation(latest["quarry_stage"], latest["species"], latest["count"], False, False, False, not latest.get("told"),
                           person=bool(latest.get("person")))
    creature = ws.world.bestiary.get(lead.get("creature"))
    foes = lead.get("foes") or []
    if not creature or not foes or lead.get("place") != me.location or lead.get("stage") not in ("tracks", "sight"):
        return None
    group = (foes[0].get("identity") or {}).get("story_id")
    watch = ws.approach_to(who, group) if group and lead["stage"] == "sight" else {}
    observed = any(r.get("observation") and not r.get("told") and r.get("of") == who and r.get("ref") == group for r in rows)
    updated = not latest.get("told") and latest.get("quarry_stage") == lead["stage"] and latest.get("species") == creature.name
    names, wounds = [], []
    if lead["stage"] == "sight":
        for foe in foes:
            label = combat.plain_name(foe.get("identity", foe).get("name", ""))
            named = label and label.casefold() != creature.name.casefold()
            if named:
                names.append(label)
            bars = foe.get("resources", foe)
            if "hp" in bars and bars["hp"] < bars.get("max_hp", 0):
                wounded = combat.Fighter.model_validate(foe)
                subject = label if named else combat.who(wounded)
                wounds.append(f"{cap_first(combat.plain_name(subject))} is {combat.condition(wounded)}.")
    return Observation(lead["stage"], creature.name, len(foes), encounters.resting(creature, ws.minutes, watch.get("called", False)),
                       bool(watch.get("close")), bool(watch), bool(updated or observed), names=tuple(names), introducing=updated, wounds=tuple(wounds))
