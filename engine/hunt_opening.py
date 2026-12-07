"""Which consequences the narrator can attribute to the attack that opens a hunt."""
from __future__ import annotations

import re
from dataclasses import dataclass

from engine import combat, failures, hygiene, quests
from engine.encounter_prose import _claims
from engine.names import cap_first


_BLOW = re.compile(r"\b(?:(?:strikes?|hits?) (?:true|home)|(?:finds?|found) (?:its|their|the) (?:mark|target)|"
                   r"(?:your|the) (?:strike|blow|shot) (?:lands?|connects?))\b")
_CONTACT = re.compile(r"\b(?:hit(?:s)?|strik(?:e|es|ing)|struck|pierc(?:e|es|ed|ing)|punctur(?:e|es|ed|ing)|"
                      r"lodg(?:e|es|ed|ing) in|(?:cut(?:s|ting)?|bit(?:e|es|ing)|s[ia]nk(?:s|ing)?|bur(?:y|ies|ied|ying)(?: itself)?) (?:\w+ ){0,2}into)\s+")
_START = re.compile(r"^(?:(?:deep|straight|right|through|into|across|the|a|an|nearest|first|second|other) )*")
_VICTIM = re.compile(r"^(?:it|them|him|her|(?:(?:its|their|his|her|your|[\w'-]+['’]s) )?"
                     r"(?:center mass|flesh|hide|chitin|flank|shoulder|chest|abdomen|belly|ribs?|skin|side|legs?|arms?|throat)|quarry|prey|beast|animal)\b")
_BLOOD = re.compile(r"\b(?:blood (?:sprays?|spurts?|gushes?|pours?|wells?|flows?)|(?:draws?|drawing|drew) blood)\b")
_ALERT = re.compile(r"\b(?:(?:snap|snaps|jerk|jerks|startle|startles) awake|(?:spots?|notices?|detects?) you|"
                    r"(?:see|sees|saw) you coming|(?:turns?|whirls?) to face you)\b")
_UNRESOLVED = re.compile(r"\b(?:to|not|never)\s+(?:\w+\s+)?$")
_OLD = re.compile(r"\b(?:old|previous|earlier|existing|reopen\w*|scar(?:red)?)\b")
_ATTACK = (r"(?:lung(?:e|es|ed)|charg(?:e|es|ed)|attack(?:s|ed)?|(?:snap|snaps|swipe|swipes|fire|fires|shoot|shoots|strike|strikes) at|"
           r"(?:lurch|lurches|rush|rushes|leap|leaps|spring|springs) (?:toward|towards|at) (?:you|your))\b")
_OWN_ATTACK = re.compile(r"(?:\byou\s+$|\byour (?:[\w'-]+ ){0,3}(?:blade|spear|sword|bolt|arrow|shot|blow|strike|weapon|axe|fist)\b)")
_PIERCE = re.compile(r"\b(?:pierc|punctur|bit|sink|sank|bury|burie|lodg)")


def _asserted(pattern, clause):
    return (m for m in pattern.finditer(clause) if not _UNRESOLVED.search(clause[:m.start()]))


@dataclass(frozen=True)
class Target:
    label: str
    named: str
    landed: frozenset[str]
    hurt: frozenset[str]
    injured: bool
    unaware: bool
    attacked: bool


@dataclass(frozen=True)
class HuntOpening:
    targets: tuple[Target, ...]
    events: tuple[str, ...]
    creature: str
    acting: str

    @classmethod
    def read(cls, fight, foes, creature, events, fighter):
        targets = []
        for foe in foes:
            rows = [row for row in fight.facts if row.on == foe.id and row.n <= fight.shown_from]
            landed = frozenset(row.by for row in rows if row.kind == "blow" and row.result in ("graze", "hit", "crit"))
            hurt = frozenset(row.by for row in rows if row.kind in ("blow", "harm") and row.figures.get("hp", 0) < 0)
            attacked = any(row.by == foe.id and row.kind == "blow" and row.n <= fight.shown_from for row in fight.facts)
            targets.append(Target(combat.who(foe).lower(), combat.plain_name(foe.name).lower(), landed, hurt,
                                  foe.hp < foe.max_hp, "unaware" in foe.statuses, attacked))
        return cls(tuple(targets), tuple(events), creature.lower(), fighter.id if fighter else "")

    def directions(self):
        facts = "An opening blow landed." if any(t.landed for t in self.targets) else "No opening blow landed."
        if not any(t.hurt for t in self.targets):
            facts += " The attack caused no injury yet."
        if not any(t.attacked for t in self.targets):
            facts += " No foe has attacked."
        if all(t.unaware for t in self.targets):
            facts += " Every foe is still unaware."
        return ("Before the first combat choice, show positions and readiness. The player's words are intent. "
                "Only these events occurred. " + facts)

    def feedback(self, text):
        subjects = self.targets
        species = rf"\b(?:{re.escape(self.creature)}|{re.escape(quests.plural(self.creature))})\b"
        names = "|".join(re.escape(t.label.removeprefix("the ")) for t in self.targets)
        quarry = rf"(?:{species}|\b(?:{names}|it|they|quarry|beasts?|(?:its|their) companion|animals?|pack|herd)\b)"
        for clause in _claims(text):
            named = [t for t in self.targets if re.search(rf"\b{re.escape(t.label.removeprefix('the '))}\b", clause)]
            if named:
                subjects = named
            elif re.search(species, clause):
                subjects = self.targets
            for m in _asserted(_CONTACT, clause):
                patient = _START.sub("", clause[m.end():], count=1)
                if _VICTIM.match(patient) or any(re.match(rf"{re.escape(t.named)}\b", patient) for t in subjects):
                    own = _OWN_ATTACK.search(clause[:m.start()]) and not re.search(r"\byour \w+['’]s\b", clause[:m.start()])
                    resolved = [t.hurt if _PIERCE.match(m.group()) else t.landed for t in subjects]
                    if not any(self.acting in actors if own else bool(actors) for actors in resolved):
                        return self.directions()
            if any(_asserted(_BLOW, clause)) and not any(t.landed for t in subjects):
                return self.directions()
            if any(_asserted(_BLOOD, clause)) and not any(t.hurt or (t.injured and _OLD.search(clause)) for t in subjects):
                return self.directions()
            if re.search(quarry + r"\s+(?:both |each |suddenly )?" + _ATTACK, clause) and not any(t.attacked for t in subjects):
                return self.directions()
            if any(_asserted(_ALERT, clause)) and all(t.unaware for t in subjects) and re.search(quarry, clause):
                return "The quarry remains unaware of the attack. Keep the surprise established at the opening."
        return ""

    def fallback(self):
        # (c111) This existing stand-in commits to a fight without making a surprised foe charge or inventing its first blow.
        line = failures.F["fight_begun"][0].format(foe=self.creature, count=failures.count_phrase(len(self.targets)))
        return " ".join([line, *(cap_first(hygiene.undash(event)).rstrip(".!?") + "." for event in self.events if event)])
