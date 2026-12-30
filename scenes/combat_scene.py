"""Running a fight inside the game: start, rounds, and how it ends.

The engine (engine/combat.py) decides everything. The model only reads the player's words
and narrates the round from the engine's log.
"""

import re
from dataclasses import dataclass
from typing import Callable, NamedTuple

from core.models import Item
import config
from engine import arcs, encounters, entities, ground_words, names
from engine import ability_traits as AT
from engine import accessories, inventory, clock, combat, events, failures, figures, items, ledger, loot, money, party, pools, quests
from llm.contracts import AccessoryName, CombatIntent, LegendaryName, LootName, Narration
from llm.gateway import LLMError, generate
from scenes import combat_prompts as cp
from scenes.voice import fresh
from ui import console
from engine import actor, asked, operation, streams, telling
from engine.names import cap_first
from services.fight import FightService, FightSpec, RoundIntent, ROLE_PROFILES, _Shape, whose_blow   # (f503) the fight's mechanics; the
#                                                                             helpers kept importable from here (party_actions, tests)  # noqa


# (f419) a marker the model wrapped in a parenthesis or wrote with a '#' ('([h3])', '(#h4)') is taken whole: before, the inner one was
# taken and '()' was left on the screen
TAG = re.compile(r"\s*(?:\(\s*[\[\{]\s*#?\s*h\d+\s*[\]\}]\s*\)|[\[\(\{]\s*#?\s*h\d+\s*[\]\)\}])", re.IGNORECASE)
TAG_N = re.compile(r"\s*(?:\(\s*[\[\{]\s*#?\s*h(\d+)\s*[\]\}]\s*\)|[\[\(\{]\s*#?\s*h(\d+)\s*[\]\)\}])", re.IGNORECASE)

_SAID = {k: "|".join(re.escape(w) for w in sorted(v, key=len, reverse=True)) for k, v in combat.RULES["said_in_a_fight"].items()}
_CLEAR = rf"(?:(?:{_SAID['before']})\s+)*(?:{_SAID['clear_so']}|{_SAID['clear']})(?:\s+(?:{_SAID['after']}))*"
CLEAR = re.compile(_CLEAR)                                    # (f1130) a clause of a line
TELLS = re.compile(rf"(?:i )?(?:{_SAID['tells']})\b")
TELLS_CLEAR = re.compile(rf"(?:i )?(?:{_SAID['tells']})\b.*?\s(?=(?:{_SAID['clear_so']})\b)")     # (f1170)
CLEAR_AND = re.compile(rf"{_CLEAR}\s+(?:{_SAID['goes_on']}|{_SAID['clear_so']}|{_SAID['clear']})\b.*|(?:(?:{_SAID['before']})\s+)*(?:{_SAID['goes_on']})\b.*\s(?:{_SAID['clear_so']})(?:\s+(?:{_SAID['after']}))*")      # (f1142) run together
I_AM = re.compile(rf"(?:(?:{_SAID['before']})[\s,.!]+)*{combat.RULES['how_i_am']}")
I_ACT, AT_IT, NOT_CLEAR = (re.compile(combat.RULES[k]) for k in ("how_i_act", "at_it", "not_clear"))
I_AM_IN, CALLS_FOE = re.compile(combat.RULES["how_i_am"]), re.compile(combat.RULES["calls_foe"])
TRIES = re.compile(r"^i(?:'ll| will|'m going to|'m gonna)? (?:(?:try|tried|trying|attempt|go|want|mean|manage) (?:to|and) )?")      # (f1184) what a blow is told with
UNSURE = re.compile(rf"\b(?:{_SAID['unsure']})\b")
A_HAND = re.compile(rf"(?:(?:{_SAID['before']})[\s,.!]+)*(?:{_SAID['hand']})[\s,.!?]*")
ASKS_ONLY = re.compile(rf"(?:(?:{_SAID['before']})[\s,.!]+)*(?!(?:{_SAID['asks_not']})\s+(?:just\s+)?(?:{_SAID['blows']})\b(?!.*\b(?:you|yourself|and)\b))(?:{_SAID['asks']})(?![\w'])[^.,;!?]*[.!?\s]*")              # (f1131) a whole line
BLOW = re.compile(rf"\b(?:{_SAID['blows']})\b")                                    # (f1148) what a blow opens on
OF_IT = re.compile(r"\b(?:it|it's|its|that|that's|thats|this|these|those|he|he's|him|they|them)\b", re.I)                     # (f1131) spoken of, or to
TO_IT = re.compile(r"\b(?:you|you're|youre|your|yours|yourself)\b", re.I)
SELF = ("", "self", "me", "myself", "you")                    # (f1057) the reader's words for the character's own use


def tag_number(m) -> int:
    """The blow a TAG_N match marks, whichever form it took."""
    return int(m.group(1) or m.group(2))


_END = re.compile(r"[.!?]+[\"'”’]*(?=\s|$)")
_STOPWORDS = {"that", "this", "with", "from", "into", "onto", "their", "them", "they", "your", "yours", "what", "when", "then", "than",
              "there", "here", "have", "were", "been", "upon", "over", "under", "each", "just", "only", "against", "across", "before", "after"}


def _sense(text: str) -> set[str]:
    """The words of a line that say what happened in it, cut to their stems: 'wolves' and 'wolf', 'sweeps' and 'sweep' meet."""
    out = set()
    for w in re.findall(r"[a-z]{4,}", (text or "").lower()):
        if w in _STOPWORDS:
            continue
        for end in ("ing", "ed", "es", "s"):
            if w.endswith(end) and len(w) - len(end) >= 4:
                w = w[:-len(end)]
                break
        out.add("wolf" if w == "wolve" else w)
    return out


def _sentence_spans(text: str) -> list[tuple[int, int]]:
    """Where each sentence of the passage starts and ends, its closing quote included; the spaces and line breaks between are left out."""
    spans, start = [], 0
    for m in _END.finditer(text):
        if text[start:m.end()].strip():
            spans.append((start, m.end()))
        start = m.end()
    if text[start:].strip():
        spans.append((start, len(text.rstrip())))
    return spans


def untold_falls(text: str, story: list[str]) -> list[str]:
    """(f1159) The engine's own line for each foe that fell in a round whose telling has no word of a fall or a death (combat.yaml fallen)
    in a sentence that is of a foe."""
    falls = [f"{s.rstrip('.')}." for s in (TAG_N.sub("", x).strip() for x in story) if s.endswith(combat.RULES["falls"])]
    foe = "|".join(re.escape(w) for w in [*combat.RULES["beast_words"], *(w.lower() for s in falls for w in s[:-len(combat.RULES["falls"]) - 1].split() if w.lower() != "the")])
    fell = rf"\b(?:{'|'.join(combat.RULES['fallen'])})"
    of_you = rf"\b(?:{combat.RULES['fells_you']})\b[^,;.!?]*|\byou(?:r \w+)? (?:\w+ )?{fell}\w*[^,;.!?]*"         # (f1166) you go down, and not the beast
    told = any(re.search(rf"\b(?:{foe}|it|its|body|bodies)\b", s, re.I) and re.search(fell, re.sub(of_you, "", s, flags=re.I), re.I) for s in re.split(r"(?<=[.!?])\s", text))
    return [] if told else falls


def seat_missing(text: str, hits: list[dict], story: list[str]) -> str:
    """(f377) Each blow's tag the narrator left out, put back at the end of the sentence that tells that blow, rather than on the end of
    the passage, where a killing blow's figure read as belonging to the last miss. The sentence is found between the blows told before
    and after it (the tags keep the events' order), as the one sharing most of the engine's own words for that blow (its story line:
    who struck, with what, at whom, how it ended); with nothing shared, the last sentence before the next blow. Nothing else in the
    passage moves."""
    want = sorted(int(h["tag"][1:]) for h in hits if h.get("figure") and str(h.get("tag", "")).startswith("h") and h["tag"][1:].isdigit())
    for k in want:
        spans = _sentence_spans(text)
        if not spans:
            return text
        at = {}
        for i, (a, b) in enumerate(spans):
            for m in TAG_N.finditer(text[a:b]):
                at.setdefault(tag_number(m), i)
        if k in at:
            continue
        before = [i for n, i in at.items() if n < k]
        after = [i for n, i in at.items() if n > k]
        lo, hi = (max(before) + 1 if before else 0), (min(after) if after else len(spans))
        if lo >= hi and after:                         # told in the same sentence as the blow after it: just before that blow's tag
            a, b = spans[hi]
            nxt = next(m for m in TAG_N.finditer(text[a:b]) if tag_number(m) > k)
            text = text[:a + nxt.start()] + f" [h{k}]" + text[a + nxt.start():]
            continue
        told = _sense(TAG_N.sub("", next((s for s in story if f"[h{k}]" in s), "")))
        window = range(lo, hi) if lo < hi else [len(spans) - 1]          # after every blow told: the last sentence
        best = max(window, key=lambda i: (len(told & _sense(TAG_N.sub("", text[spans[i][0]:spans[i][1]]))), i))
        a, b = spans[best]
        m = re.search(r"([.!?]+)([\"'”’]*)$", text[a:b])
        cut = b if not m or m.group(2) else a + m.start()  # before the full stop; after a closing quote, never inside the words said
        text = text[:cut] + f" [h{k}]" + text[cut:]
    return text


def place_figures(text: str, hits: list[dict], window: bool, story: list[str] = ()) -> str:
    """Swap each blow's tag in the narration for its figure, e.g. '(14 damage)'. (f377) A blow's tag the narrator left out is put back
    on the sentence that tells it (seat_missing); any figure still without a place goes on the end, so a blow is never without its
    number. In the window a figure is a hoverable token (⟦id|figure⟧); in the terminal plain text."""
    text = seat_missing(text, hits, list(story))
    by_tag = {h['tag']: h for h in hits if h.get('figure')}
    used = set()
    def fig(h):
        return f"⟦{h['id']}|{h['figure']}⟧" if window else h['figure']
    def sub(m):
        h = by_tag.get(f'h{tag_number(m)}')
        if not h or h['tag'] in used:
            return ''
        used.add(h['tag'])
        return ' ' + fig(h)
    text = TAG_N.sub(sub, text)
    missing = [fig(h) for t, h in by_tag.items() if t not in used]
    return text + (' ' + ' '.join(missing) if missing else '')


class Standing(NamedTuple):
    """(f863) What someone standing by is told of a fight (CombatScene.standing_by): its lines, and `held`, the fight's own words in
    them (names, conditions, statuses), what a reading of what the talk is about is given in their place."""
    lines: list
    held: str


def ended(ws) -> None:
    """(f910) A fight ended in this turn: the turn's `ran` says so, for what reads only the turn's rows (engine/owed.py fought)."""
    if isinstance(getattr(type(ws), "ran", None), actor.TurnField):
        actor.turn_of(ws).add("ran", "fight")


def service_of(ws, dice=None) -> FightService:
    """(f503) The fight service over this scene's campaign: its store, its session's bus, its party service, the fight's stream (the
    scene's own die when it has one, so a test that steers sc.rng steers the service), the scene's actor, the world and the clock.
    (f632) It reads the actor's record when it asks, so one kept across a rollback's reload is not left on the old record."""
    session = getattr(ws, "session", None)
    held = getattr(ws, "actor", None) or actor.ActorContext(player=getattr(ws, "player", None))   # a stand-in scene: its record as given
    return FightService(getattr(ws, "store", None), session.bus if session is not None else None, getattr(ws, "party_service", None),
                        dice or streams.get("combat"), held, getattr(ws, "world", None), lambda: ws.minutes,
                        holder_label=lambda who, person: holder_known(ws, who, person),     # (f1056) whoever holds a fight's floor
                        ally_label=lambda who, ally: ally_known(ws, who, ally)[0])     # (f853) and every ally with a person behind them


def person_of(ws, ally):
    """(f853) The person of the world behind an ally of the fight: the NPC a party member carries (`npc`, as events.recruit_allies
    joins one), the one here first, else the record; None for an ally with none (a plain hire, a companion, a summon)."""
    if not (hasattr(ws, "player_of") and hasattr(ws, "acting")):
        return None                                      # a stand-in scene that holds no character's record
    m = next((m for m in getattr(ws.player_of(ws.acting), "party", None) or [] if m.get("npc") and f"ally_{m.get('id')}" == ally.id), None)
    if m is None:
        return None
    here = next((n for n in getattr(ws, "present", None) or [] if n.id == m["npc"]), None)
    if here is not None:
        return here
    try:
        return ws.store.load_npc(m["npc"])
    except FileNotFoundError:
        return None


def ally_known(ws, who: str, ally) -> tuple[str, list[str]]:
    """(f853) What the character `who` (an id) knows this ally as, and the forms beyond the name they may call them by
    (engine/addressing.py): the mentor as the scene's mentor_label gives her, an ally with a person behind them by that person's
    label; ('', []) for an ally with neither."""
    from engine import addressing
    if ally.ally_role == "mentor" and callable(getattr(ws, "mentor_label", None)):
        label = ws.mentor_label(who)
        return label, addressing.called(label, ally.name)
    person = person_of(ws, ally)
    if person is None:
        return "", []
    return person.label(who), addressing.forms_of(person, who)


def holder_known(ws, who: str, person: str) -> str:
    """(f842, f1056) What the character `who` (an id) knows the holder of a fight's floor (an NPC's id) as, by their record; '' for one
    with none."""
    npc = ws.npc_by_id(person)
    return npc.label(who) if npc is not None else ""


def read_effect(words: str) -> str:
    """(f503) Which of the improvisation vocabulary the player is after: by meaning when the helper model is there (its embeddings: a
    model read, the scene's to make, handed to the service as the proposal it is), by their words when it is not
    (engine/combat_improv.py effect_by_words)."""
    from engine import combat_improv, relevance
    try:
        pick = relevance.pick(words, [v["about"] for v in combat_improv.EFFECTS.values()], 1, floor=0.3)
        if pick:
            return next(k for k, v in combat_improv.EFFECTS.items() if v["about"] == pick[0])
    except Exception:
        pass
    return combat_improv.effect_by_words(words)


@dataclass(frozen=True)
class Kind:
    """(f765) One kind of fight that is for something beyond itself: what its end does (the outcome, the purpose's facts, the fallen,
    who yielded), what a fight of it let go of at load hands on, and what is read of it while it is fought."""
    over: Callable                                           # (ws, outcome, data, dead, yielded) when the fight ends
    let_go: Callable | None = None                           # (ws, data) when a saved fight of the kind cannot be resumed
    hold: bool = False                                       # a party told to hold back reaches the fight later
    yields: bool = True                                      # a foe may be rolled to yield at a won fight's end
    takes: str = ""                                          # the fact naming the foe the kind takes alive by its own way
    away_told: Callable = lambda data: False                 # the kind tells a foe's getting away itself: no plain line for it


# (f765) what a fight is for, by kind: one place, so a fight resumed after a close ends as it would have, and a new kind says it all here
PURPOSES: dict[str, Kind] = {
    "dungeon": Kind(over=lambda ws, outcome, data, dead, yielded, fighters: ws.dungeon_fight_over(outcome, data, fighters)),
    "camp": Kind(over=lambda ws, outcome, data, dead, yielded, fighters: ws.camp_fight_over(outcome, data, dead, yielded, fighters),
                 hold=True, yields=False, takes="leader"),
    "orenna": Kind(over=lambda ws, outcome, data, dead, yielded, fighters: ws.orenna_fight_over(outcome, data),
                   away_told=lambda data: data.get("foe") == "executioner"),
    "gate": Kind(over=lambda ws, outcome, data, dead, yielded, fighters: events.assault_over(ws, outcome, data),
                 let_go=lambda ws, data: events.assault_unfought(ws, data)),
}


def purpose(ws, kind: str, **data) -> combat.Purpose:
    """(f765) What a fight begun now is for: a kind PURPOSES names, the facts its end reads, and the acting character's id."""
    if kind not in PURPOSES:
        raise KeyError(f"no kind of fight purpose called {kind!r} (scenes/combat_scene.py PURPOSES)")
    return combat.Purpose(kind=kind, data=data, by=ws.acting)


def kind_of(fight) -> Kind | None:
    """(f765) The kind a fight is for, or None for a fight for nothing beyond itself (and for a kind this build does not know)."""
    p = getattr(fight, "purpose", None)
    return PURPOSES.get(p.kind) if p is not None else None


class CombatScene:
    def __init__(self, world_scene, fight: combat.Combat, creature_name: str):
        self.ws = world_scene
        self.fight = fight
        fight.record = True
        self.creature_name = creature_name
        self.rng = streams.get("combat")  # (f439) reseeded at every input

    @property
    def service(self) -> FightService:
        """(f503) The fight's mechanics (services/fight.py), over this campaign and this scene's die."""
        return service_of(self.ws, getattr(self, "rng", None))

    # (f499) What the player has read of the fight and who was tamed in it are the fight's own (engine/combat.py Combat shown, tamed):
    # in the row the save holds, back with the row when a round rolls back, gone with it when the fight ends.
    @property
    def fight_shown(self) -> list[str]:
        return self.fight.shown

    @fight_shown.setter
    def fight_shown(self, lines: list[str]) -> None:
        self.fight.shown = list(lines)

    @property
    def tamed(self) -> list[str]:
        return self.fight.tamed

    @tamed.setter
    def tamed(self, names: list[str]) -> None:
        self.fight.tamed = list(names)

    def note_ground_told(self, opening: bool = False) -> None:
        """(f571) A telling stood with the ground in it: noted on the fight as it stands now, as note_fight_shown is."""
        from engine import battlefield as bfm
        live = self.ws.combat
        bfm.note_ground_told(live.fight if live is not None and live.fight.serial == self.fight.serial else self.fight, opening=opening)

    def note_fight_shown(self, text: str) -> None:
        """(f349) After a passage: the ground and the place are given; the light if it was described; the look of each foe it described;
        the blade once it has gleamed. The next passage is told not to describe them again. (f498) Noted on the fight as it stands now:
        a telling runs on the scene that marked it, and the fight may have been resumed from the row since (a telling that stood down
        to ask is given back, scenes/world.py give_back), so the live scene of the same fight takes the note."""
        import re
        from engine import voice_rules
        live = self.ws.combat
        if live is not None and live is not self and live.fight.serial == self.fight.serial:
            live.note_fight_shown(text)
            return
        low = (text or "").lower()
        if not low.strip():
            return
        def add(line):
            if line not in self.fight_shown:
                self.fight_shown.append(line)
        add("the ground and the place: given; name only what changes")
        if any(re.search(rf"\b{w}\w*", low) for w in voice_rules.V.get("weather_words", [])) or re.search(r"\b(light|dark|shadow|glow|gleam|dim)\w*", low):
            add("the light and the weather")
        if re.search(r"\b(blade|edge|steel|sword|axe|spear|knife|dagger|mace|hammer|bow|arrow|staff)\b", low) and re.search(r"\b(gleam|glint|catch|flash|shine|bright|silver)\w*", low):
            add("the gleam of a blade")
        for e in self.fight.fighters:
            if e.side != "enemy":
                continue
            head = combat.who(e).split()[-1].lower()
            if len(head) >= 4 and re.search(rf"\b{re.escape(head)}s?\b", low):
                add(f"the look of {combat.who(e)}: what it is, its size and bearing")

    # ---------- setup ----------

    @classmethod
    def allies(cls, ws, hold: bool = False) -> tuple[list, list]:
        """(allies who start in the fight, allies who arrive later). Companions always start; a party told to hold arrives late.
        (f503) Mustered by the service; the notes and the habits of the moment are the scene's."""
        near, later, notes, formed = service_of(ws).allies(hold)
        for note in notes:
            console.note(note)
        if formed:
            ws.habits("fight_start")
        return near, later

    @classmethod
    def begin(cls, ws, creature, enemies: list[combat.Fighter], how: str, reserves: list[combat.Fighter] | None = None,
              wave: tuple[int, int, int] = (2, 2, 1), prepare=None, duel: str = "", big: str = "",
              initiated: bool = False, told: str = "", purpose: combat.Purpose | None = None, from_cover: bool = False,
              wait_row: dict | None = None) -> "CombatScene":
        # told (f404): the passage that already showed the foe arrive, a scripted entrance; the fight's opening is not narrated again
        # purpose (f765): what the fight is for beyond itself (purpose()), on the fight from its first row
        watch = {}
        hunted = False
        scouted = False
        me = ws.player_of(ws.acting)
        if getattr(ws, "wildlife", None):
            if enemies and ws.wildlife[1] is enemies:
                hunted = initiated
                watch = ws.approach_to(ws.acting, enemies[0].story_id)
                if (me.road and me.road["id"] == me.location and me.road.get("scouted")
                        and me.road["scouted"] == enemies[0].story_id):
                    me.road.pop("scouted")
                    scouted = initiated
            ws.forget_quarry(ws.acting)
        me.field.pop("approach", None)
        if initiated and watch.get("close"):
            for foe in enemies:
                foe.starts_far = False
        c = ws.player.character
        if not duel:
            events.recruit_allies(ws, enemies)
        from engine import quarry_evidence
        quarry_evidence.encountered(ws, ws.acting, enemies + list(reserves or []))
        prep = [] if duel else ws.field_prep(enemies)
        kind = PURPOSES.get(purpose.kind) if purpose is not None else None
        near, later = ([], []) if duel else cls.allies(ws, hold=bool(kind and kind.hold))   # (f771) no party stands in a trial (stands)
        tether_notes = ws.tether_for(near)
        from engine import battlefield_builder
        ground, posts = battlefield_builder.for_opening(ws, duel=bool(duel), big="" if duel else battlefield_builder.big_kind(enemies, reserves or [], big),
                                                       allies=near)
        prebuffs, stealth = [], "success" if scouted else ""
        if initiated and not duel:
            named = [i for i in (ws.fight_buffs() if hasattr(ws, "fight_buffs") else []) if i not in (c.prebuffs or [])]
            prebuffs = list(c.prebuffs or []) + named          # the player picked the moment: their buffs go up first (f247, f248)
            if not scouted and big != "camp" and (getattr(ws, "sneaking", False) or watch.get("close") or (from_cover and watch)):
                ws.sneaking = False
                edge = [("resting", encounters.CREATURE_RULES["rest"]["quiet_edge"])] if watch and encounters.resting(creature, ws.minutes, watch.get("called", False)) else []
                stealth = ws.resolve("stealth", extra=edge) if edge else ws.resolve("stealth")
        spec = FightSpec(creature=creature, enemies=enemies, allies=near, later=later, battlefield=ground, place=ws.place.name,
                         conditions=sorted(ws.conditions()), reserves=list(reserves or []), wave=wave, duel=bool(duel),
                         prebuffs=prebuffs, stealth=stealth, initiated=initiated, prepare=prepare, purpose=purpose, posts=posts,
                         floor_holder=ws.catches(ws.acting) if not duel and hasattr(ws, "catches") else "")
        fight, opening = service_of(ws).begin(spec)            # (f503) the fight built, its serial drawn once, the odds, the row saved
        if scouted:
            from engine import battlefield
            battlefield.gain(fight.player, "concealed")
        if me.field.pop("posts", None):
            ws.store.save_player(me)
        prep += opening.notes
        scene = cls(ws, fight, creature.name)
        for one, _ in scene.service.cast(fight):
            ws.end_company(one.id)                         # (f1092) nobody in it is sitting with anybody any more
        label, rate = opening.label, opening.rate
        console.debug(f"danger estimate: {label}, {rate:.0%} win rate")   # (f647) the label is the debug view's and the tools', never the player's
        opening_events = [TAG.sub("", e) for e in opening.events]      # the opening blows are logged, not narrated with figures
        if hunted:
            how = (how.removesuffix("You attack").rstrip() + " The player chooses to engage").strip()
            manner = ""
        else:
            manner = cls.stance_told(creature.temperament, enemies, can_flee=not duel and not getattr(fight, "mentor", None))
        where = "far off" if enemies and all(e.starts_far for e in enemies) else "close at hand"
        odds = {"trivial": "no real threat", "favorable": "the player should win this",
                "even": "a real fight that could go either way",
                "dangerous": "the player is likely to be badly hurt or worse",
                "deadly": "the player will very likely die if they stand and fight"}
        from engine import battlefield as bfm
        brief = bfm.narrative_snapshot(fight) if posts else bfm.ground_brief(fight)
        ground_text = f" THE GROUND: {brief}." if brief else ""
        count = f"{len(enemies)} of them" if len(enemies) > 1 else "one"
        if reserves:
            count += f", and {len(reserves)} more in the camp who will come if the noise carries"
        event = (f"{how} {creature.name.lower()} - {count}, {where} from the player. {manner}{ground_text} "
                 f"THE ODDS: {odds.get(label, label)}.") if not duel else (
                 f"{duel} Neither fighter means to kill: the first clean blow that would end the other decides it. THE ODDS: {odds.get(label, label)}.")
        if opening_events:
            event += " As the fight begins: " + "; ".join(opening_events)
        start_habits = ws.habits_due("fight_start")             # (f412) the companions' habits as it begins, told in the opening
        if told:                                             # (f404) a scripted entrance already showed it: told once, not twice
            ws.remember_narration(told)
            scene.note_fight_shown(told)
        else:
            if start_habits:
                from scenes import world_prompts as wp
                event += f" {wp.HABITS_HEAD}: {' '.join(start_habits)}"
            facts = {"foe": creature.name.lower(), "count": failures.count_phrase(len(enemies))}
            from engine import hunt_opening
            observed = hunt_opening.HuntOpening.read(fight, enemies, creature.name, opening_events, scene.acting_fighter()) if hunted or wait_row else None
            if wait_row:
                # (c125) The elapsed wait and the first sight of its interrupter share their committed display order.
                wait_row["wait_opening"] = wait_row["wait_line"] + " " + observed.fallback()
                ws.mark_passage("opening", ws.opening_telling(event, scene, observed, wait_row), lambda rng: wait_row["wait_opening"])
            else:
                ws.mark_passage("opening", ws.opening_telling(event, scene, observed),
                                lambda rng: observed.fallback() if observed else failures.fight_begun(facts, rng))   # (f498) a telling
            # of its own, told once the fight's commit stands (Bundle C decision 1: a fight begun is never undone because its opening
            # could not be written; fight_begun stands in): the notes and the pane below keep their place on the page behind it
        for line in prep + tether_notes:
            console.note(line)
        scene.first_notes("fight_opening")
        read = []                                              # (f647) what their own abilities read of the fight, in figures
        if pools.mechanic(c, "keen_judge") is not None:
            read.append(f"you judge your odds at {rate:.0%}")
        sworn = next((p.subject for p in c.passives if p.mechanic == "sworn_enemy" and p.subject), "")
        if sworn and getattr(creature, "category", "") == sworn:
            pace_word = {"slow": "slow: it can't keep up with a quick step", "fast": "fast: it will run you down",
                         "normal": "no quicker than you"}[enemies[0].pace if enemies else "normal"]
            read.append(f"a sworn foe, read at a glance: {rate:.0%} odds, {pace_word}")
        scene.show(read="; ".join(read))
        ws.store.save_combat(scene.to_json())                  # the row as the telling left it (what was shown of the fight, f499)
        return scene

    def to_json(self) -> str:
        return FightService.row(self.fight, self.creature_name)

    @classmethod
    def resume(cls, ws, raw: str) -> "CombatScene | None":
        """The scene of a saved fight. (f503) A row that cannot be read is let go of, its reason in logs/crash.log: the fight is lost,
        never the game (the caller drops the row where it may write)."""
        fight, creature, why = FightService.resume(raw)
        if fight is None:
            from engine import crashlog
            crashlog.record(RuntimeError(f"the saved fight could not be read and was let go: {why}"), "fight row")
            return None
        scene = cls(ws, fight, creature)
        scene.service.bind_keepers(fight)
        for character, fighter in scene.service.cast(fight):
            combat.recover_contact_sources(fighter, character)
        scene.service.know(fight)                            # (f853) who each ally is to each one fighting, as it stands now
        return scene

    # ---------- display ----------

    def spot(self, x, viewer=None) -> str:
        """Where someone stands, in a few plain words: whom they are on, their row, or which part of the field they are in."""
        f = self.fight
        p = viewer if viewer is not None else f.player
        from engine import battlefield as bf
        ties = bf.tied(f, x)                                 # (f766) someone standing, never a tie left by the fallen or the gone
        if ties:
            if any(o is p for o in ties) and x.side == "enemy":
                return "on you"
            return f"tied up with {ties[0].name.split()[0]}"
        here = f.battlefield.zones.get(x.zone_id).name if f.battlefield and x.zone_id in f.battlefield.zones else ""
        if f.battlefield and x.zone_id != p.zone_id:
            return f"at {here}" if here else "at a distance"
        return {"front": "at the front", "back": "at the back", "loose": "moving loose"}[x.row] if x.row in ("front", "back", "loose") else "near"

    @staticmethod
    def status_label(x, status: str) -> str:
        """A status as the pane names it: poison says its stacks, and which of them will not fade (f268)."""
        if status == "poisoned":
            n, fixed = len(x.poison) + len(x.poison_fixed), len(x.poison_fixed)
            return f"poisoned ({n} stack{'s' if n != 1 else ''}" + (f", {fixed} won't fade" if fixed else "") + ")"
        return status.replace("_", " ")

    def pane_data(self, read: str = "") -> dict:
        """The fight as plain data for the window's combat pane."""
        f = self.fight
        svc = self.service
        mine = svc.fighter_of(f, getattr(self.ws, "acting", ""))
        p = mine or f.player
        from engine import combat_perks
        ahead = svc.turn_ahead(f, mine.id) if mine is not None and not f.over else None
        # (c141) Quote moves from the same turn-start preview used to judge an action.
        if ahead and ahead.fight is not None:
            offered_fight = ahead.fight
            offered = offered_fight.get(p.id)
        else:
            # (c141) A finished pane still reports the next cooldown tick for terminal readers.
            tick = 0 if p.counters.get("acting_again") else 1
            offered_fight = f
            offered = p.model_copy(deep=True)
            offered.cooldowns = {key: max(0, left - tick) for key, left in p.cooldowns.items()}
        def fighter(x):
            return {"id": x.id, "name": x.name, "level": x.level, "hp": round(x.hp), "max_hp": x.max_hp, "where": self.spot(x),
                    "zone": f.battlefield.zones[x.zone_id].name if f.battlefield and x.zone_id in f.battlefield.zones else "",
                    "row": x.row, "engaged": list(x.engaged_with),
                    "statuses": [[self.status_label(x, k), v] for k, v in x.statuses.items()], "elevated": "elevated" in x.position_tags,
                    "stamina": round(x.stamina), "max_stamina": x.max_stamina, "mana": round(x.mana), "max_mana": x.max_mana}
        moves = []
        for m in p.moves:
            left = offered.cooldowns.get(m.id, 0)
            reason = combat.can_use(offered, m, offered_fight) or ""
            if reason and left and not combat_perks.may_overcast(offered_fight, offered, m):
                reason = f"ready in {left} turn{'s' if left != 1 else ''}"
            price = combat.cost_of(offered, m, offered_fight)
            stamina = combat.stamina_part(offered, m, offered_fight)
            moves.append({"id": m.id, "name": m.name, "resource": m.resource, "cost": price,
                          "stamina_cost": stamina, "effect": m.effect,
                          "tier": m.tier, "cooldown": m.cooldown, "left": left, "ready": not reason, "reason": reason,
                          "tip": self.move_tip(m, p, fight_cost=(price, stamina))})
        items_now = []
        for it in self.ws.player.character.inventory:
            if not it.good or not inventory.GOODS[it.good].combat:
                continue
            g = inventory.GOODS[it.good]
            reason = "not allowed in a trial" if f.duel else ("one item a turn" if f.item_round == f.round else "")
            effect = ", ".join([f"restores {pct:g}% {pool}" for pool, pct in g.restores.items()] + [f"cures {c}" for c in g.cures])
            items_now.append({"name": g.name, "qty": it.quantity, "text": effect or g.description, "ready": not reason, "reason": reason})
        you = fighter(p)
        you["buffs"] = [[b.get("name", k), b.get("rounds", 0)] for k, b in p.buffs.items()]
        from engine import ground
        from engine import crashlog, facts
        enemies = []
        for e in f.enemies():
            marks = ground.marks(f, mine.id, e.id) if mine is not None else {}
            enemies.append({**fighter(e), **marks, "mark_lines": ground_words.mark_lines(marks)})     # (f816) each mark in its words
        shown, seen = {}, mine.id if mine is not None else self.viewer(quiet=True)     # (f853) the viewer: each ally's row as they know them
        with crashlog.carried("fight pane ground"):     # (f815) a Ground that cannot be read leaves the pane, never the fight
            shown = ground_words.worded(ground.ground(f, mine.id, ahead), f.round) if mine is not None else {}
        out = {"round": f.round, "rounds_fought": f.rounds_fought, "danger": read, "enemies": enemies, "ground": shown,
               "recap": facts.recap(f), "titles": dict(ground_words.P["titles"]),          # (f816) the round just decided, in the fight's own record
               "reserves": len(f.reserves), "allies": [{**fighter(a), "name": combat.called(f, seen, a, head=True)} for a in f.allies()],
               "you": you,
               "moves": moves, "items": items_now, "hits": f.hits, "over": f.over or ""}
        if combat.way_barred(f, "flee"):
            out["no_flight"] = ground_words.say("no_flight")        # (f847) a way out the fight forbids, told before it is tried
        return out

    def move_tip(self, m, by=None, *, fight_cost: tuple[int, int] | None = None) -> list:
        """(f405) An ability's full card on hover, as the character pane shows it; a relic's power by what it does."""
        c = self.ws.player.character
        a = next((x for x in c.actives if x.id == m.id), None)
        if a is not None:
            tip = console.ability_tip(a, c.level, fight_cost=fight_cost)
            from engine import martial
            if martial.ground_aim(m) and by is not None and self.fight.battlefield:
                places = [z.name for z in self.fight.battlefield.zones.values() if martial.in_bowshot(self.fight, by, z.id)]
                if places:
                    tip.append(["dim", ", ".join(places)])
            return tip
        return [["h", m.name]] + ([["", m.text]] if getattr(m, "text", "") else [])

    @staticmethod
    def ground_lines(data: dict) -> list[str]:
        """(f816) The pane's Ground as the terminal's lines: the payload's own words, laid out (the window lays out the same)."""
        g, out = data.get("ground") or {}, []
        if not g:
            return out
        titles, here = g["titles"], g["here"]
        out.append(titles["ground"])
        if g["unsure"]:
            out.append("  " + g["unsure"])

        def asks(items, pad):
            return [f"{pad}{r['line']}" for r in items]

        out.append("  " + here["head"])
        out += ["    " + s for s in here["lines"]]
        if here["reach"]:
            out += ["    " + here["reach_head"]] + asks(here["reach"], "      ")
        if g["near"]:
            out.append("  " + g["near_head"])
            width = [max(len(n["line"][k]) for n in g["near"]) for k in ("name", "how")]
            for n in g["near"]:
                line = n["line"]
                out.append(f"    {line['name']:<{width[0]}}  {line['how']:<{width[1]}}  {line['gives']}".rstrip())
                out += asks(n["reach"], "      ")
        if g["coming"]:
            out.append("  " + g["coming_head"])
            for e in g["coming"]:
                out += ["    " + s for s in e["lines"]]
        return out

    def show(self, read: str = "") -> None:
        data = self.pane_data(read)
        if console.combat_state(data):
            return
        p = self.fight.player
        lines = []
        if read:                                              # (f647) a reading an ability gives; the danger label is not shown
            lines.append(f"⚔ {read[:1].upper()}{read[1:]}")
        lines += self.ground_lines(data)
        if data.get("no_flight"):
            lines.append(data["no_flight"])                     # (f847) as the window shows it
        marked = {e["id"]: e["mark_lines"] for e in data["enemies"]}
        for e in self.fight.enemies():
            status = f" · {', '.join(e.statuses)}" if e.statuses else ""
            lines.append(f"{e.name} (lv {e.level}) {console.meter(e.hp, e.max_hp)} {round(e.hp)}/{e.max_hp} · {self.spot(e)}{status}")
            lines += ["    " + s for s in marked.get(e.id, [])]
        if self.fight.reserves:
            lines.append(f"... {len(self.fight.reserves)} more of them are still in the camp")
        seen = self.viewer(quiet=True)                        # (f853) each ally as the character the pane is built for knows them
        for a in self.fight.allies():
            field = self.fight.battlefield
            zone = field.zones.get(a.zone_id) if field and a.zone_id != p.zone_id else None
            position = f" · at {zone.name}" if zone else ""
            lines.append(f"ally {combat.called(self.fight, seen, a, head=True)} {console.meter(a.hp, a.max_hp)} {round(a.hp)}/{a.max_hp}{position}")
        if self.fight.battlefield and len(self.fight.battlefield.zones) > 1:
            zs = self.fight.battlefield.zones
            lines.append("ground: " + " · ".join(f"{z.name}{' (' + ', '.join(z.tags) + ')' if z.tags else ''}" for z in zs.values()))
        you = f"you {console.meter(p.hp, p.max_hp)} {round(p.hp)}/{p.max_hp}  ST {round(p.stamina)}  MP {round(p.mana)}"
        if "elevated" in p.position_tags:
            you += " · elevated"
        if p.statuses:
            you += f" · {', '.join(p.statuses)}"
        if p.buffs:
            you += " · " + ", ".join(f"{b['name']} ({b['rounds']})" for b in p.buffs.values())
        lines.append(you)
        console.combat_panel(lines)

    # ---------- a round ----------

    def interpret(self, text: str, who: str = "") -> CombatIntent:
        from engine import candidates, quarry
        from llm.contracts import fight_intent_contract
        from engine import martial
        p = self.fight.get(self.viewer(who))
        named = lambda a: ", ".join(filter(None, (combat.called(self.fight, p.id, a), getattr(person_of(self.ws, a), "role", ""))))    # (f1057) as they know them
        abilities = []
        for m in p.moves:
            ready = combat.can_use(p, m, self.fight)
            note = "ready" if not ready else ready.rstrip(".")
            if m.effect == "relic":
                left = max(0, m.uses - p.relic_uses.get(m.id, 0))
                abilities.append(f"{m.id}: {m.name} (a power of a ring or amulet you wear: {m.text} {left} use{'s' if left != 1 else ''} left) - {note}")
                continue
            extra = AT.describe(m)
            if m.effect == "mobility":
                from engine import movement as _mv
                extra = ("[movement, whole turn] " if _mv.whole_turn(m) else "[movement, alongside an action] ") + extra
            grade = __import__("engine.spells", fromlist=["grade"]).grade(m)       # (f397) a spell's rank and form; (f400) none for a buff
            abilities.append(f"{m.id}: {m.name} ({(grade + ' ') if grade else ''}{m.effect}, {m.reach}, {combat.cost_of(p, m, self.fight)} {m.resource}"
                             + (f" + {combat.stamina_part(p, m, self.fight)} stamina" if combat.stamina_part(p, m, self.fight) else "") + ")"
                             f"{' [' + extra + ']' if extra else ''} - {note}")
        enemies = [f"{e.id}: {e.name}, {self.spot(e, p)}" for e in self.fight.enemies()]
        waits = self.fight.mentor_ally if self.fight.waits_on_word else None
        allies = [f"{a.id}: {named(a)}{cp.WAITS if a is waits else ''}" for a in self.fight.allies()] + \
                 [f"{a.id}: {named(a)} (fallen)" for a in self.fight.fighters if a.side == "ally" and not a.alive and not a.counters.get("dead")] + \
                 [f"{n.id}: {n.label(who or self.ws.acting)}{cp.HEARS}" for n in self.only_hearer(who or self.ws.acting)]
        sheet = (next(c for c, f in self.service.cast(self.fight) if f is p) if who and who != self.ws.acting
                 else self.ws.player.character)
        usable = [inventory.label(i) for i in sheet.inventory
                  if i.good and inventory.GOODS[i.good].combat]
        from scenes import markup
        if markup.has_markup(text):
            text = f"{text}\nMARKUP (asterisks are actions, quotes are speech):\n{markup.describe(text)}"
        perks = []
        offered = self.ws.offer_quarry(text, perks, candidates.I["most_people"])
        # (c121) An operation retry must keep the individual the reader was offered under each name.
        labels = asked.compute(f"quarry:{self.ws.acting}:{text}", lambda: offered) if perks else {}
        abilities.extend(perks)
        places, zones, system = [], None, cp.INTERPRET_SYSTEM
        if combat.move_names_zone():
            from engine import battlefield as _bf
            near = self.service.zones_for(self.fight, p.id)
            places = [f"{w.to}: {_bf.ground_words(self.fight.battlefield.zones[w.to])}, {combat.RULES['move_ways'][w.by]}" for w in near]
            zones = [w.to for w in near]
            system = cp.INTERPRET_SYSTEM_ZONES
        aimable = []
        if self.fight.battlefield and any(martial.ground_aim(m) for m in p.moves):
            aimable = [z for z in self.fight.battlefield.zones if martial.in_bowshot(self.fight, p, z)]
        request = cp.interpret_request(abilities, enemies, text, usable, allies, places)
        if aimable:
            zones = list(dict.fromkeys([*(zones or []), *aimable]))
            ground = [f"{z}: {self.fight.battlefield.zones[z].name}" for z in aimable]
            request += "\nAREAS WITHIN BOWSHOT:\n" + "\n".join(ground)
            system += "\nFor a bow attack against an area, put the chosen area's id in zone. If none is chosen, leave zone empty."
        read = generate("combat_interpret", system, request,
                        fight_intent_contract(zones, quarry=bool(perks), mercy=self.ws.owns(quarry.MERCY)), temperature=0.2, max_tokens=200)
        if read.kind == "ability" and read.ability in quarry.PERKS:
            read.item = self.ws.quarry_read_item(read, labels)
        return read

    def read_for(self, text: str, who: str):
        if who and combat.move_names_zone() and who != getattr(self.ws, "acting", ""):
            return self.interpret(text, who)
        return self.interpret(text)

    ORDER_WORDS = (                                  # (f384) any form of the verb ("Fenris attacks the troll"), and the ways a blow is asked for
        ("hold", r"\b(hold (back|off|here)|stay back|hang back|stand down|stand back|keep back|stay out of it)\b"),
        ("back", r"\b(behind me|fall back|to the back|back row)\b"),                 # (f406) "get behind me": the back row, still acting
        ("heal", r"\b(heal|mend|tend|patch me|bandage|look after me)(?:s|es|ed|ing)?\b"),
        ("guard", r"\b(guard|protect|cover|shield|watch over|defend me|stay (close|near|with) me|stand (by|with) me|have my back|watch my back)(?:s|es|ed|ing)?\b"),
        ("focus", r"\b(take|attack|kill|hit|focus|target|go for|strike|cut down|finish off|shoot|loose|bite|maul|savage|tear into|grab|seize|pin|"
                  r"tackle|charge|rush|fire (?:a |an |your |another )?(?:bolt|arrow|shot)|fire at|open fire|hold [^,.;]*\bdown)(?:s|es|ed|ing)?\b"),
    )

    NOT = r"\b(don'?t|do not|stop|quit|no more|never|not|no longer|cease)\b"
    INSTEAD = {"heal": "focus", "guard": "focus", "hold": "focus", "focus": "hold", "back": "focus"}      # told only what not to do: the other thing

    def order_kind(self, low: str) -> str:
        """(f383) Which order the line gives, read past the ones it says not to give: "do not heal me anymore, focus on attacking" was read
        as heal, the first pattern in the table to match anywhere. An order inside a clause with a not before it, or anymore after it, is
        not given; of the rest the first in the line is. A line that only says what not to do gives the other thing (stop healing: fight)."""
        return self.order_at(low)[0]

    def order_at(self, low: str, opening: bool = False) -> tuple[str, int]:
        """(f649) The order the words give (order_kind) and where its word ends, so whom it is for is read from what follows the word.
        (f841) opening: only an order whose word opens the words ("guard me", never "you guarded me well")."""
        import re
        hits = []
        for k, pat in self.ORDER_WORDS:
            for m in re.finditer(pat, low):
                start = max(low.rfind(c, 0, m.start()) for c in (",", ";", ".", " but ", " then ", " and ", " instead"))
                ends = [i for i in (low.find(c, m.end()) for c in (",", ";", ".", " but ", " then ", " and ")) if i >= 0]
                before, after = low[max(0, start):m.start()], low[m.end():min(ends) if ends else len(low)]
                if opening and low[:m.start()].strip():
                    continue
                hits.append((m.start(), k, bool(re.search(self.NOT, before)) or bool(re.search(r"\b(anymore|any more|no longer)\b", after)), m.end()))
        plain = sorted(h for h in hits if not h[2])
        if plain:                                            # whom: after the last word of that order ("needs healing, heal him")
            return plain[0][1], max(h[3] for h in plain if h[1] == plain[0][1])
        return (self.INSTEAD[sorted(hits)[0][1]], len(low)) if hits else ("", len(low))

    def order_of(self, text: str):
        """(allies, kind, target) when the line gives an order to a party member it speaks to, or to the party; else None. (f649) The
        first of orders_in: one order a turn."""
        found = self.orders_in(text)
        return found[0] if found else None

    def orders_in(self, text: str, who: str = "", hers: bool = False) -> list[tuple]:
        """(f649) Every order the line gives, in order: (allies, kind, target). Who is told is who the line addresses (engine/addressing.py),
        never a companion named anywhere in it; the order is read from what is said to them, with the player's own abilities and worn
        gear taken out first and the player's own part of the words cut off. No model call, so an order never costs a turn.
        (f853) who: the character whose line it is, by id; an ally is found by whatever they know them as too (known_forms).
        (f1142) hers: what the one who has the beast in hand is told, too, which is no order: she is at it, and does nothing else (meant_here)."""
        import re
        from engine import addressing
        f = self.fight                                       # (f384) the animal companion too; (f1057) not one who waits on a word: hers to answer
        allies = [a for a in f.allies() if combat.takes_orders(a) and (hers or not (f.mentor_troll and not f.mentor_struck and a is f.mentor_ally))]
        if not allies:
            return []
        people = self.addressees(allies, self.known_forms(allies, who))
        line = addressing.without(text, self.own_names()).replace(addressing.APOS, "'")
        out = []
        foes, asks = [e.name for e in self.fight.enemies()], (lambda s: bool(self.order_kind(f" {s} ")))
        forms = addressing.addressed(line, people, others=foes, asks=asks).by_forms     # (f841) asked apart: the line census follows said only from a call looped directly
        for ids, said, clause, _mine in addressing.addressed(line, people, others=foes, asks=asks):
            if "?" in clause:                                # a question is for talking, not an order
                continue
            if forms:                                        # (f841) read by f841's forms: only an order its word opens
                said = addressing.opened(said)
            low = " " + said + " "
            kind, end = self.order_at(low, opening=forms)
            if not kind or kind == "focus" and self.names_consumable(low):      # (f1057) "take this draught" is a thing handed over
                continue
            told = allies if ids == (addressing.PARTY,) else [a for a in allies if a.id in ids]
            target = ""
            if kind in ("heal", "guard"):                    # (f406, f649) whom: read from the words right after the order's own word
                whom = re.split(r"[,;.]|\b(?:and|while|so|before|but|then|as|because|until)\b", low[end:], maxsplit=1)[0]
                named = [i for i in addressing.spoken_of(whom, people) if i not in ids]
                earlier = [i for i in addressing.spoken_of(line[:max(0, line.find(clause))] + " . " + low[:end], people) if i not in ids]
                if kind == "heal" and re.search(r"\b(yourself|yourselves|himself|herself|themselves|themself|your own)\b", whom):
                    target = "self"
                elif re.search(r"\b(me|myself|us)\b", whom):
                    target = ""
                elif named:
                    target = named[0]
                elif re.search(r"\b(him|her|them)\b", whom):    # a him or her is a companion, never the player: back, then on
                    later = [i for i in addressing.spoken_of(low[end:] + " . " + line[line.find(clause) + len(clause):], people) if i not in ids]
                    if not (earlier or later):
                        continue
                    target = earlier[-1] if earlier else later[0]
            if kind == "focus":
                foes = [e for e in self.fight.enemies() if e.alive and not e.fled]
                hit = next((e for e in foes if e.name.lower() in low or any(w in low for w in (e.name.lower().split()[-1],))), None)
                hit = hit or combat.by_kind(getattr(getattr(getattr(self, "ws", None), "world", None), "bestiary", None), foes, low, self.fight.focus, plural=quests.plural)   # (f854)
                target = (hit or next((e for e in foes if e.id == self.fight.focus), None) or (foes[0] if foes else None))
                target = target.id if target else ""
            out.append((told, kind, target))
        return out

    @staticmethod
    def stance_told(temperament: str, enemies, can_flee: bool) -> str:
        """(f668) What the narrator is told of the foes' stance, on what the engine holds: a warning off offers a way back only when
        there is one (all far off, flight open), and foes the engine will not let be reasoned with are told not to talk or wait for an
        answer. A centaur warned the player off and waited for a reply in a fight already begun, then "cannot be reasoned with"."""
        from engine import parley
        far = bool(enemies) and all(e.starts_far for e in enemies)
        manner = {"aggressive": "They mean to attack.",
                  "territorial": "It holds its ground and warns the player off" + (": they could still back away." if far and can_flee
                                                                                   else ", and the fight is already on."),
                  "passive": "It turns on the player."}[temperament]
        if enemies and not any(parley.speaks(e) for e in enemies):
            manner += " It does not speak, bargain or wait for an answer: words will not reach it."
        return manner

    @staticmethod
    def addressees(allies, known: dict | None = None) -> dict:
        """(f649) Each companion's forms of name, for engine/addressing.py: the full name, then the first. (f853) known: more forms
        of each, by id (known_forms)."""
        return {a.id: [a.name.lower(), a.name.split()[0].lower()] + list((known or {}).get(a.id, ())) for a in allies}

    def known_forms(self, allies, who: str = "") -> dict:
        """(f853) Beyond each ally's name, the forms the character `who` (the acting one when none) may call them by, from what they
        know them as (ally_known). A form two allies share is no one's, so a line is never given to the wrong one."""
        ws = getattr(self, "ws", None)
        if ws is None or not allies:
            return {}
        who = who or getattr(ws, "acting", "")
        extra = {a.id: ally_known(ws, who, a)[1] for a in allies}
        held = {}
        for a in allies:
            for x in {a.name.lower(), a.name.split()[0].lower(), *extra[a.id]}:
                held[x] = held.get(x, 0) + 1
        return {i: [x for x in xs if held[x] == 1] for i, xs in extra.items() if xs}

    def viewer(self, who: str = "", quiet: bool = False) -> str:
        """(f853) The fighter of the character `who` (the acting one when none), by id: whose knowing of each ally a line names them by.
        Another id the fight's cast does not hold is refused (docs/design/45 rule 2): never the first character's knowing shown to them.
        (f854) quiet: a pane's read, which writes no crash row (f815); an act's fallback for an acting character not in the cast does."""
        f, ws = self.fight, getattr(self, "ws", None)
        acting = getattr(ws, "acting", "")
        found = self.service.fighter_of(f, who or acting) if ws is not None and (who or acting) else None
        if found is not None:
            return found.id
        if who and who != acting:
            raise LookupError(f"the fight's cast holds no character {who!r}")
        if acting and not quiet:                             # (f854) only a stand-in scene, or a pane's read, falls back unsaid
            from engine import crashlog
            crashlog.record(LookupError(f"the fight holds no fighter for the acting character {acting!r}: the first one's knowing is read"),
                            "fight viewer")
        return f.players[0] if f.players else f.player.id

    def own_names(self) -> list[str]:
        """(f649) The names of the player's own abilities and the gear they wear: never read as an order ("Guard Breaker", "Shield Wall")."""
        names = [m.name for m in self.fight.player.moves if m.name]
        ws = getattr(self, "ws", None)
        try:
            c = ws.player_of(ws.acting).character
        except AttributeError:
            c = None
        if c is not None:
            from engine import items
            names += [items.display_name(i) for i in (getattr(c, "equipment", None) or {}).values() if i is not None]
        return names

    def give_orders(self, who, kind: str, target: str, by: str = "") -> bool | None:
        """The order given, said, and the fight saved; (f649) True when someone was told, False when refused, None when this turn's
        order was already given (no other order in the line can be). (f853) by: the character giving it, by id (the acting one when
        none); the line names each ally as that character knows them."""
        f = self.fight
        seen = self.viewer(by)
        again = f.order_round == f.round and f.round and any(a.id in f.ordered for a in who)      # (f383) putting this turn's order right
        told = self.service.orders(f, who, kind, target, by=seen)        # one order a turn is one command, even to the whole party
        for problem in told.problems:
            console.note(problem)
        if told.stopped:
            return None
        if told.told:
            whom = next((combat.called(f, seen, a, short=True) for a in f.allies() if a.id == target), "") if kind in ("heal", "guard") else ""
            line = {"focus": "to attack {foe}", "guard": f"to guard {whom}" if whom else "to guard you", "hold": "to hold back", "back": "to get behind you",
                    "heal": "to tend their own wounds" if target == "self" else (f"to tend {whom}" if whom else "to tend you")}[kind]
            foe = next((combat.who(e) for e in f.enemies() if e.id == target), "")   # (f696) "the second wolf", never "the wolf (elite)"
            console.narrate(("Instead, you tell " if again else "You tell ") + " and ".join(combat.called(f, seen, a, short=True) for a in told.told) + " "
                            + line.format(foe=foe or "their foe") + ".")
        self.show()
        self.ws.store.save_combat(self.to_json())
        return bool(told.told)

    def turn(self, text: str, forced=None, who: str = "") -> None:
        """One player turn. forced is an intent already decided (a fight opened with an ability, f248): it is not interpreted. (f847)
        who: the character whose line it is (the acting one when none is named), for a way out refused and a bystander's answer."""
        with actor.check_turn(self.ws, live=True, who=who):
            self.answers = None
            self._take_turn(text, forced, who)
            if self.answers and self.ws.combat is self:
                self.ws.fight_notes(self.answers, who or self.ws.acting)       # (f1110) once the line has done all it does

    def _take_turn(self, text: str, forced, who: str) -> None:
        f = self.fight
        p = f.player
        who = who or getattr(self.ws, "acting", "")
        if forced is not None:
            self.act(forced, text, who)
            return
        orders = self.orders_in(text, who=who)
        if orders:
            mine = self.own_part(text, orders[0][0], who=who)  # (f814) read before the order's write; own_part reads the order only when no companion stands
            own = self.read_for(mine, who) if mine and self.ws.combat is self and not f.over else None
            given, had = None, len(f.mentor_clear)
            for k, o in enumerate(orders):                   # (f649) a refused order lets the next be given; one already given ends it
                done = self.give_orders(*o, by=who)
                if done is None or done:
                    given = k if done else None
                    break
            seen = self.viewer(who)
            waiting = [combat.called(f, seen, a, short=True) for o in orders[given + 1:] for a in o[0]] if given is not None else []
            if waiting:                                      # (f649) one order a turn: the others are said to wait, not dropped unsaid
                console.note(f"One order a turn: {' and '.join(dict.fromkeys(waiting))} will have to wait for the next.")
            if own is not None and self.ws.combat is self and not f.over:      # (f406) "Jorn, heal yourself. I use spark bolt": both are done
                self.act(own, mine, who)
            else:
                self.stand_clear(text, who, had)
            return
        if self.bystander_turn(text, who):
            return
        intent = self.read_for(text, who)
        self.act(intent, text, who)

    def bystanders(self, who: str) -> dict:
        """(f847) Who is here and not fighting, as the character `who` knows them, by id with the forms of their name (engine/addressing.py):
        each person present whom no fighter of this fight is."""
        present = list(getattr(self.ws, "present", None) or [])
        here = self.ws.addressees_here(who) if present else {}
        return {n.id: here[n.id] for n in present if n.id in here and not combat.fights_in(self.fight, n.id, n.name)}     # (f863) the one reading of who fights

    def fighter_in(self, who: str) -> tuple | None:
        """(f1055) This fight and the fighter in it of the character `who`; None once it is over, or for one it holds no fighter of."""
        me = None if self.fight.over else self.service.fighter_of(self.fight, who)
        return me and (self.fight, me)

    def only_hearer(self, who: str) -> list:
        """(f1055) The one person who stands by this fight, when there is one and no more: what is called out to nobody by name is theirs to
        answer."""
        by = self.bystanders(who).keys() - {n.id for n in self.ws.captives_here()}
        return [n for n in self.ws.present if n.id in by] if len(by) == 1 else []

    def fighting_beside(self) -> list:
        """(f1090) The people of the world here who are allies in this fight and still in it: each can be spoken to. A hire answers by their own road."""
        allies = self.fight.allies()
        return [n for n in getattr(self.ws, "present", None) or [] if any(combat.fighter_for(self.fight, n.id, n.name) is a for a in allies)]

    def standing_by(self, person: str, who: str) -> Standing:
        """(f863) What the person `person` (an NPC's id), about to answer the character `who`'s line, is told of the fight
        (data/rules/reply.yaml standing_by): how it stands for that character's own fighter, sides taken from it, allies beside them
        as that character knows them and other characters as the listener was given their names; then what the game decided they do in it
        (part_of). Built per request and kept nowhere; nothing when the fight is over."""
        from engine import battlefield as bf
        from engine import reply as reply_rules
        f, ws = self.fight, self.ws
        if f.over:
            return Standing([], "")
        me = self.service.fighter_of(f, who)
        if me is None:
            from engine import crashlog
            crashlog.record(LookupError(f"the fight holds no fighter for the character {who!r}: no one standing by is told of it"),
                            "fight standing by")
            return Standing([], "")
        S = reply_rules.R["standing_by"]
        npc = next((n for n in getattr(ws, "present", None) or [] if n.id == person), None)
        if npc is None and ws.store.npc_exists(person):
            npc = ws.store.load_npc(person)
        own = combat.fighter_for(f, person, npc.name if npc is not None else "")    # (f863) the listener is never listed to themselves
        whose = {fi.id: getattr(c, "id", "") for c, fi in self.service.cast(f)}

        def how(x) -> str:
            states = ", ".join(f"{k} ({v} more round{'' if v == 1 else 's'})" if v < 99 else k for k, v in x.statuses.items())   # (f672)
            return combat.condition(x) + (f", {states}" if states else "")

        def named(x) -> str:
            if x.side == "player":                                   # (f863) a character, as this person knows them, or nameless
                from engine import regard
                known = regard.of(npc, whose.get(x.id, "")).knows_as if npc is not None and whose.get(x.id) else ""
                return known or S["unnamed"]
            return combat.called(f, me.id, x) if x.side == "ally" else combat.who(x)

        others = [x for x in f.fighters if x is not own]
        beside = [f"{named(x)}, {how(x)}" for x in others if x is not me and combat.in_fight(f, x) and not bf.hostile(me, x)]
        against = [f"{named(x)}, {how(x)}" for x in others if combat.in_fight(f, x) and bf.hostile(me, x)]
        out = [S["yielded" if x.surrendered else "fled"].format(name=named(x)) for x in others if x.alive and x.fled and bf.hostile(me, x)]
        lines = [S["round"].format(round=f.round), S["them"].format(condition=how(me))]
        lines += [S[k].format(list="; ".join(v)) for k, v in (("beside", beside), ("against", against), ("out", out)) if v]
        if part := self.part_of(person, npc.name if npc is not None else "", who):
            lines.append(S[part])
        return Standing(lines, "; ".join([how(me), *beside, *against, *out]))

    def part_of(self, person: str, name: str, who: str = "") -> str:
        """(f863) What the game decided somebody does in this fight, by its key: of one who is no fighter of it, only speak, or hold the floor;
        (f1057) of an ally in it, fight, or wait on a word. "" for a foe, for one yet to come in, and once it is over."""
        f, own = self.fight, combat.fighter_for(self.fight, person, name)
        if f.over:
            return ""
        if own is not None:
            return "" if not any(a is own for a in f.allies()) else "fights" if own is not f.mentor_ally or not f.mentor_troll or f.mentor_struck else self.waits_for(who) if f.waits_on_word else "near"
        return "" if combat.fights_in(f, person, name) else "floor" if combat.holds_floor(f, person) else "only_speak"

    def waits_for(self, who: str = "") -> str:
        """(f1107) Whom the one who has it held waits on, as the character `who` (else the acting one) is told it: them alone (or nobody), them and another, or another."""
        me = (self.fighter_in(who or self.ws.acting) or (None, None))[1]
        left = combat.in_the_way(self.fight)
        return "waits" if not left or left == [me] else "waits_all" if me in left else "waits_other"

    def said_to(self, text: str, who: str) -> str:
        """(f847) The one to whom every clause of a line is said, with nothing in it of the player's own (own_part): a person here who is not
        fighting (bystanders) or (f1057) an ally in the fight, by their id in it; "" for none."""
        from engine import addressing
        allies = [a for a in self.fight.allies() if combat.takes_orders(a)]
        every = {**self.addressees(allies, self.known_forms(allies, who)), **self.bystanders(who)}
        line = addressing.without(text, self.own_names()).replace(addressing.APOS, "'")
        foes, asks = [e.name for e in self.fight.enemies()], (lambda s: bool(self.order_kind(f" {s} ")))
        found = addressing.addressed(line, every, others=foes, asks=asks)
        whom, spoken = {i for a in found for i in a.who}, {a.clause for a in found}
        if len(whom) != 1 or any(c not in spoken for c in addressing.clauses(line)) or self.own_part(text, (), every):
            return ""                                        # (f847) a clause said to no one stays the reader's ("Maren, watch this. Stab wolf 1.")
        return next(iter(whom))

    def bystander_turn(self, text: str, who: str) -> bool:
        """(f847) A line said to one person here who is not fighting (said_to): theirs, by the road they answer by, with no round and no
        reading of the fight's; True when it was. Read after the orders to allies and before the fight's reader."""
        people = self.bystanders(who)
        one = self.said_to(text, who) if people and who == self.ws.acting else ""      # on_talk takes no id: it answers the scene's own character alone
        return one in people and self.answered_by(one, text)

    def heard_by(self, intent, text: str, who: str) -> bool:
        """(f1057) A line read as words that somebody beside the character answers, free of a turn: a person here to whom it is said (said_to),
        or the one who waits on a word of theirs (Combat.waits_on_word), whomever it is said to, or (f1055) the only one who stands by
        (only_hearer) or (f1090) one who fights beside them, when it is read as said to them; True when it was."""
        f, ws = self.fight, self.ws
        if intent.kind not in ("talk", "other") or who != getattr(ws, "acting", ""):
            return False
        one = self.said_to(text, who)
        ally = f.get(one) if one else None
        if ally is not None:                                 # the person here whose fighter it is; a hire is none, and answers by their own road
            one = self.person_of(ally)
        elif not one and intent.kind == "talk":
            one = self.person_of(self.asks_another(intent, text)) if f.waits_on_word and self.asks_another(intent, text) else f.mentor_ally.id if f.waits_on_word else next((n.id for n in [*self.only_hearer(who), *self.fighting_beside()] if n.id == intent.target), "") or (self.beside_alone(who) if f.mentor_troll and not intent.target and not (intent.approach and TO_IT.search(text)) else "")      # (f1158) said to nobody by name: to the one who has the beast; (f1173) "Back off, you brute" is to it
        return bool(one) and self.answered_by(one, text)

    def beside_alone(self, who: str) -> str:
        """(f1131) The one person here whom a word called out in this fight can be for: who stands by it, or fights beside the character; "" for none, or several."""
        both = list(dict.fromkeys(n.id for n in [*self.only_hearer(who), *self.fighting_beside()]))
        return both[0] if len(both) == 1 else ""

    def unnamed_clauses(self, text: str, asked: bool = False) -> list[str]:
        """The clauses of a line, without the name of whoever has the beast; of a question, none, unless `asked`."""
        name = "|".join(map(re.escape, self.fight.mentor_ally.name.lower().split()))
        return [re.sub(r"\bi am\b", "i'm", " ".join(re.sub(rf"\b(?:{name})\b", " ", c.lower().replace("’", "'")).split())) for s in re.findall(r"[^.!?]+[.!?]*", re.sub(r"[\"“”*]", " ", text)) if asked or "?" not in s for c in re.split(r"[.,;:!]+|\band\b", s)]      # (f1184) "Clear! Are you hurt?" tells and asks

    def says_clear(self, text: str) -> bool:
        """(f1130) Whether the line tells whoever has the beast that the character is out of the way (combat.yaml said_in_a_fight), and tells of nothing else they do."""
        clauses = [c for c in self.unnamed_clauses(text) if c]
        if self.taken_back(text):
            return False
        if len(clauses) > 1 and TELLS.match(clauses[-2]):          # (f1180) "I run back and shout, "I'm clear!""
            clauses[-2:] = [" ".join(clauses[-2:])]
        if (told := clauses and TELLS_CLEAR.match(clauses[-1])) and CLEAR.fullmatch(clauses[-1][told.end():]) and not UNSURE.search(told[0]):      # what they did first got them there, unless it was a blow
            return not self.close_to_it(text) and not any(BLOW.match(TRIES.sub("", c)) or AT_IT.search(c) for c in clauses[:-1])
        clear = [bool(CLEAR.fullmatch(c) or CLEAR_AND.fullmatch(c) and not UNSURE.search(c)) for c in clauses]
        drunk = [bool(re.search(self.ITEM_VERBS, c) and self.names_consumable(c)) for c in clauses]      # (f1186) "I drink the draught. Clear!"
        return any(clear) and not self.close_to_it(text) and not any(re.match(r"i\b|i'", c) and not k and not d for c, k, d in zip(clauses, clear, drunk))

    def taken_back(self, text: str) -> bool:
        """(f1184, f1186) Whether the last of a line says that they are not clear, or to wait, asked or told: "I'm clear! Don't swing, okay?"."""
        ends = [c for c in self.unnamed_clauses(text, asked=True) if c][-2:]
        return bool(ends) and bool(NOT_CLEAR.search(ends[-1]) or "?" in ends[-1] and len(ends[-1].split()) < 2 and NOT_CLEAR.search(ends[0]))

    def told_clear(self, text: str) -> bool | None:
        """(f1186) Whether a line is the word that they are clear, before anybody's words are found for it: None leaves it to the reading."""
        if not self.fight.mentor_ally or not self.fight.mentor_troll or self.fight.mentor_struck:
            return None
        return True if self.says_clear(text) else None if self.may_be_clear(text) else False

    def may_be_clear(self, text: str) -> bool:
        """(f1184) Whether a line that was heard as the word that they are clear can be it: not one that takes it back, calls out to the foe, or tells of something
        they do to it ("I try to draw its eye with a shout")."""
        clauses = [c for c in self.unnamed_clauses(text) if c]
        last = self.unnamed_clauses((re.findall(r"[^.!?]*\w[^.!?]*[.!?]*", text) or [""])[-1])
        at_foe = any(CALLS_FOE.search(c) for c in clauses) or any(I_ACT.search(c) and OF_IT.search(c) and not I_AM_IN.search(c) for c in last)      # "I dodged it! Swing now!" is a word to her
        return self.says_clear(text) or not (at_foe or self.taken_back(text) or any(NOT_CLEAR.search(c) for c in clauses))

    def meant_here(self, intent, text: str, who: str, fighter: str = ""):
        """What a line is in this fight, where the reading of it as a fight's leaves out who is there. (f1130) With somebody who has the beast in
        hand: that they are clear is the word to her once she waits on it, and before it getting out of the way, as running is once she has it. (f1131) A line
        that only asks what, who or how strikes nobody, and words that speak of a foe that will not be talked to, and not to it, are for who is beside them."""
        f = self.fight
        if who != getattr(self.ws, "acting", ""):
            return intent
        if f.mentor_troll and not f.mentor_struck:
            if intent.kind == "move" and intent.move == "high_ground" and not AT_IT.search(text.lower()) and self.no_height(fighter):
                intent = self.getting_back(intent, fighter)      # (f1173, f1180) "I jump the brambles and land clear on the far side", "I go sliding down the bank": told to get clear, that is what it is
            clear = intent.kind != "item" and self.says_clear(text)      # (f1158) "I'm clear. Drink the draught": drunk, and then she strikes
            if clear and f.waits_on_word:
                return intent.model_copy(update={"kind": "talk", "target": f.mentor_ally.id, "approach": ""})
            if clear or intent.kind == "flee":      # (f1057, f1182) told to get clear, to run from it is that, held or not
                return self.getting_back(intent, fighter)
            if f.mentor_ally and f.mentor_phase and intent.kind in ("defend", "move", "other") and self.how_they_are(text):
                return intent.model_copy(update={"kind": "talk", "target": f.mentor_ally.id, "approach": ""})      # (f1158) "IM WELL CLEAR OF THAT SWORD"
            told = next((o for o in self.orders_in(text, who=who, hers=True) if f.mentor_ally in o[0]), None) if f.mentor_ally else None
            hers = told and not self.own_part(text, told[0], who=who) and not self.blow_beside(text) or f.mentor_ally and self.called_last(text)
            if hers and intent.kind not in ("talk", "item"):       # (f1142) "Maren, kill it!" is no blow of theirs
                return intent.model_copy(update={"kind": "talk", "target": f.mentor_ally.id, "approach": ""})
        asks = intent.kind not in ("talk", "flee") and bool(ASKS_ONLY.fullmatch(" ".join(text.lower().split())))
        lost = intent.kind == "talk" and combat.way_barred(f, "talk") and f.get(intent.target) in f.enemies() and (OF_IT.search(text) and not TO_IT.search(text) or self.asks_a_hand(text))
        if (asks or lost) and (one := self.beside_alone(who)):
            return intent.model_copy(update={"kind": "talk", "target": one, "approach": ""})
        return intent

    def how_they_are(self, text: str) -> bool:
        """(f1158) Whether the line says how the character stands, and does nothing: said to whoever has the beast, whatever the words are. One that puts
        them close to it is no such word."""
        clauses = [c for c in self.unnamed_clauses(text) if c]
        return any(I_AM.match(c) and not UNSURE.search(c) for c in clauses) and not self.close_to_it(text) and not any(I_ACT.search(c) for c in clauses)

    def no_height(self, fighter: str) -> bool:
        """(f1180) Whether this place has no higher ground to take, which is the one thing a climb is refused for here."""
        why = self.service.refused(self.fight, RoundIntent(kind="move", move="high_ground", actor=fighter))
        return why.lower().startswith(combat.no_high_ground(self.fight.get(fighter) or self.fight.player).lower())

    def close_to_it(self, text: str) -> bool:
        """(f1158) Whether the line puts the character close to the beast in so many words ("I'm on its back now")."""
        return any(AT_IT.search(c) for c in self.unnamed_clauses(text) if I_AM.match(c))

    def getting_back(self, intent, fighter: str = ""):
        """(f1130) Out of the way: a step back, or on their guard where there is no stepping back."""
        back = intent.model_copy(update={"kind": "move", "move": "back", "target": "", "ability": "", "item": "", "step": ""})
        return intent.model_copy(update={"kind": "defend", "target": ""}) if self.service.refused(self.fight, RoundIntent(kind="move", move="back", actor=fighter)) else back

    def blow_beside(self, text: str) -> bool:
        """(f1148) Whether a line asks an ally to keep somebody safe and holds a blow besides, in a sentence without their name: it is the character's own
        ("Maren, guard me. Attack the troll."). Whatever is cried beside an order to strike goes on with the order."""
        names = "|".join(re.escape(w) for a in self.fight.allies() if combat.takes_orders(a) for w in a.name.lower().split()) or "(?!)"
        said = [re.sub(rf"^\s*(?:(?:{_SAID['before']})[\s,]+)*", "", s) for s in re.split(r"[.;!?]+", text.lower())]
        hers = [s for s in said if re.search(rf"\b(?:{names})\b", s)]
        return any(self.order_kind(f" {s} ") in ("guard", "heal", "back") and not BLOW.search(s) for s in hers) and any(BLOW.match(s) for s in said if s not in hers)

    def called_last(self, text: str) -> bool:
        """(f1148) "kill the troll maren": a blow asked for, whole, and then the name of the one who has it in hand, with no comma typed."""
        words = lambda x: "|".join(re.escape(w) for w in x.name.lower().split() if w != "the")
        foes = "|".join(filter(None, map(words, self.fight.enemies()))) or "(?!)"
        return bool(re.fullmatch(rf"(?:(?:{_SAID['before']})[\s,]+)*(?:{_SAID['blows']})\s+(?:it|him|that|(?:the |that )?(?:thing|{foes}))(?:\s+(?:now|please|for me|already|quick|quickly))*\s+(?:{words(self.fight.mentor_ally)})[\s.!]*", text.lower()))

    def asks_a_hand(self, text: str) -> bool:
        """(f1142) Whether the line only asks for a hand ("do your job", "Maren, help me!": combat.yaml said_in_a_fight), as no foe is asked."""
        names = "|".join(re.escape(w) for a in self.fight.allies() for w in a.name.lower().split()) or "(?!)"
        return bool(A_HAND.fullmatch(" ".join(re.sub(rf"\b(?:{names})\b[,!]*", " ", text.lower().replace("’", "'")).split())))

    def person_of(self, ally) -> str:
        """The person here whose fighter this is, by id; "" for a hire, who is none and answers by their own road."""
        return next((n.id for n in getattr(self.ws, "present", None) or [] if combat.fighter_for(self.fight, n.id, n.name) is ally), "")

    def asks_another(self, intent, text: str):
        """(f1112) While one waits on a word, whom else in the fight a line that asks something is put to: (f1122) whom the reading has it said to, and only
        when that is nobody, whom it names last, after "you" ("Are you hurt Odly?"). None for one that only speaks of them ("Odly's clear!", "How is
        Odly?"), which may be the word."""
        her = self.fight.mentor_ally
        allies = [a for a in self.fight.allies() if a is not her]
        called = {x.lower(): a for a in allies for x in (a.name, a.name.split()[0], *self.known_forms(allies).get(a.id, ()))}
        asks = re.search(rf"\byou\b.*?(?:\b(?P<called>{'|'.join(map(re.escape, called)) or '(?!)'}))?\W*$|\?\W*$", text, re.I)
        if not asks or intent.target:
            return next((a for a in allies if asks and intent.target in (a.id, self.person_of(a))), None)
        return called.get((asks["called"] or "").lower())

    def stand_clear(self, text: str, who: str, had: int = 0) -> None:
        """(f1057) Once the one who waits on a word has it (combat.clear_to_strike), the round is fought at once, the character on their guard.
        (f1158) Told before she has it held (`had`: how often she had been, before this line), it is getting out of the way, and she need not be told again."""
        f = self.fight
        if self.ws.combat is not self or not f.mentor_troll or f.mentor_struck or not (combat.clear_to_strike(f) if f.waits_on_word else len(f.mentor_clear) > had):
            return
        from llm.contracts import CombatIntent
        guard = CombatIntent(kind="defend")
        self.fought(guard if f.waits_on_word else self.getting_back(guard), text, who)

    def answered_by(self, person: str, text: str) -> bool:
        """(f847) They answer as outside a fight, with nothing changing hands (scenes/world.py on_talk)."""
        from llm.contracts import ActionIntent
        self.ws.on_talk(ActionIntent(kind="talk", target=person), text, answer_only=True)
        self.answers = next((n for n in getattr(self.ws, "present", None) or [] if n.id == person), None)
        self.show()
        return True

    def own_part(self, text: str, told, people: dict | None = None, who: str = "") -> str:
        """(f406) The player's own action in a line that also gives an order: the clauses said to no one that say what the player does
        ('I cast...', 'I use...', or an ability of theirs by name), whoever they name (f649). '' when the line is only the order. A
        night's play had 'Jorn, heal yourself. I use spark bolt' give the order and drop the spell, and the player typed it again."""
        import re
        from engine import addressing
        allies = [a for a in self.fight.allies() if combat.takes_orders(a)] or list(told)
        own = self.own_names()
        people = self.addressees(allies, self.known_forms(allies, who)) if people is None else people   # (f847) or whoever the line may be said to
        spoken = {c: m for _who, _said, c, m in addressing.addressed(text, people, others=[e.name for e in self.fight.enemies()],
                                                                     asks=lambda s: bool(self.order_kind(f" {addressing.without(s, own)} ")))}
        moves = [m.name.lower() for m in self.fight.player.moves if m.name]
        mine = []
        for clause in addressing.clauses(text):
            if clause in spoken:                             # said to a companion: only the part the player says they do themself
                part = spoken[clause]
                if part and (re.match(r"(i|i'll|i'm|i will|let me|now i|and i)\b", part.lower()) or any(m in part.lower() for m in moves)):
                    mine.append(part)
                continue
            for c in re.split(r"\s+(?:and then|then|while)\s+|\s+and\s+(?=i\b)", clause, flags=re.I):
                c = (c or "").strip(" .,;:!")
                low = c.lower()
                if low and (re.match(r"(i|i'll|i'm|i will|let me|now i|and i)\b", low) or any(m in low for m in moves)):
                    mine.append(c)
        return ". ".join(mine)

    def outside_ability(self, intent, text: str) -> str:
        """(f373) The note for an ability of the player's that works only outside a fight, when the line uses it here; '' otherwise. Beast
        Command used on a wolf mid-fight was answered with Maren's 'they're wolves, they won't listen', as if the player had only talked."""
        from core.models import UseContext
        c = self.ws.player.character
        low = text.lower()
        for a in getattr(c, "actives", []) or []:
            named = a.id == getattr(intent, "ability", "") or (a.name and re.search(rf"\b{re.escape(a.name.lower())}\b", low))
            if named and a.context == UseContext.OUT_OF_COMBAT and not any(m.id == a.id for m in self.fight.player.moves):
                return (f"{a.name} works outside a fight, not in one: {a.description.strip()} "
                        "Use it once the fight is over. For now, pick one of your fighting abilities from the panel.")
        return ""

    def act(self, intent, text: str, who: str = "") -> None:
        from engine import quarry
        f = self.fight
        who = who or getattr(self.ws, "acting", "")
        fighter = self.viewer(who) if combat.move_names_zone() or combat.RULES.get("position_passage") in ("count", "retry") else ""
        if combat.move_names_zone():
            from engine import combat_position, features
            bound = combat_position.destination(text, f, read_move=intent.kind == "move")
            if bound is not None:
                committed, matches = bound
                if matches is None:
                    self.show()
                    return
                if not matches:
                    console.note(features.F["refused"]["unknown"])
                    if not committed:
                        self.show()
                    return
                if len(matches) > 1:
                    console.note("Which way? " + " / ".join(f.battlefield.zones[z].name for z in matches))
                    return
                if matches[0] == f.get(fighter).zone_id:
                    console.note(ground_words.P["titles"]["here"] + ": " + f.battlefield.zones[matches[0]].name)
                    return
                if not committed:
                    why = self.service.refused(f, RoundIntent(kind="move", actor=fighter, zone=matches[0]))
                    if why:
                        console.note(why)
                    else:
                        self.show()
                    return
                # (c149) The resolved destination is the action, even when the reading proposed a different short form.
                intent = intent.model_copy(update={"kind": "move", "zone": matches[0], "movement": "", "step": "", "ability": "", "item": ""})
        console.debug(f"combat intent: {intent.model_dump(exclude_defaults=True)}")
        if intent.kind == "ability" and intent.ability in quarry.PERKS and hasattr(intent, "seek"):
            self.ws.on_quarry_read(intent)
            return
        away = self.outside_ability(intent, text)
        if away:                                                            # (f373) a power for outside a fight: say so, and no turn passes
            console.note(away)
            return
        intent, had = self.meant_here(intent, text, who, fighter), len(f.mentor_clear)
        if f.mentor_troll and not f.mentor_struck and who == getattr(self.ws, "acting", "") and (me := (self.fighter_in(who) or (None, None))[1]):      # (f1158) said once, it need not be said again, till they go back in
            if intent.kind not in ("attack", "ability", "talk") and intent.move != "closer" and self.says_clear(text):
                f.mentor_clear += [me.id] if me.id not in f.mentor_clear else []
            elif intent.kind not in ("defend", "talk", "item", "flee", "move") and intent.move != "back" or self.close_to_it(text) or any(NOT_CLEAR.search(c) for c in self.unnamed_clauses(text)) or self.taken_back(text):
                f.mentor_clear[:] = [x for x in f.mentor_clear if x != me.id]
        if self.heard_by(intent, text, who):
            if f.mentor_troll and not f.mentor_struck and self.says_clear(text) and (me := (self.fighter_in(who) or (None, None))[1]) and me.id not in f.mentor_clear:      # (f1184) in plain words it is heard, whatever the answer made of it
                f.mentor_clear.append(me.id)
            self.stand_clear(text, who, had)
            return
        hire = self.ws.hire_named(text) if intent.kind in ("talk", "other") else None
        if not hire and f.waits_on_word and intent.kind == "talk" and (other := self.asks_another(intent, text)):      # (f1122) not named, and it is them all the same
            hire = self.ws.hire_named(other.name)
        if hire and not self.ws.TALK_ACTIONS.search(text.lower()):    # (f308) a word to a companion mid-fight: they answer, and it costs no turn
            self.ws.said_aloud(intent, text)                 # (f825) what they keep of it
            self.ws.hire_talk(hire, text)
            self.show()
            return
        if self.barred(intent, who):
            return
        if intent.kind == "item":
            self.free_item(intent, text, who)
            self.after_free(text, who)
            if not self.past_item(text):                     # (f1184) "Drink the draught. Clear!"
                self.stand_clear(text, who, had)
            return
        if self.refusal(intent, text):
            return
        if intent.kind == "move" and intent.move != "back" and (me := (self.fighter_in(who) or (None, None))[1]):      # (f1166) a step that came to nothing takes nothing back
            f.mentor_clear[:] = [x for x in f.mentor_clear if x != me.id or self.says_clear(text)]
        self.fought(self.aim(intent, text), text, who, fighter)

    def fought(self, intent, text: str, who: str, fighter: str = "") -> None:
        """One round of what the character does, read and aimed: played by the service, then told and shown."""
        f = self.fight
        standing = {e.id for e in f.fighters if e.side == "enemy" and e.alive}
        effect = ""
        if intent.kind == "other":                             # (f503) an improvisation's effect: read by the helper model's embeddings when
            words = intent.summary or text                     # it is there (the scene's read, a proposal), kept across a restart (f500),
            effect = asked.compute(f"improv_effect:{words}", lambda: read_effect(words))      # handed to the service
        action = RoundIntent.of(intent, text, effect=effect)
        action.actor = fighter
        view = (who,) if who and who != getattr(self.ws, "acting", "") else ()
        outcome = self.service.round(f, action)
        from engine import quarry_evidence
        if any(e.quarry_ref for e in f.fighters):
            quarry_evidence.encountered(self.ws, self.ws.acting, [e for e in f.fighters if e.side == "enemy" and not e.quarry_ref])
        quarry_evidence.fight_departures(self.ws, f)
        for note in outcome.notes:
            console.note(self.no_ward(note, text, who))
        if outcome.kind == "refused":                          # (f814) a move refused before the round: no round, nothing to tell
            return
        if outcome.kind == "talk":                             # words are a free action: the fight waits for the player's real move afterwards
            self.talked(outcome, text)
            return
        if f.over == "victory":
            self.settle_yield(standing)                    # (f663) before the round is told: the one who yields is told alive
        self.narrate_round(text, *view)
        self.sync_player()
        for m, _by in outcome.killed:                          # those who saw it react now, in the fight, not after it
            down = tuple(a.id[len("ally_"):] for a in f.fighters if a.side == "ally" and a.id.startswith("ally_") and not a.alive)
            self.ws.party_moment(f"{m['name']} has just been killed in front of them.", "heavy", m["id"], f"{m['name']}'s death",
                                 in_fight=True, exclude=down)
        if outcome.kind == "round":
            self.ws.mentor_round(self)
            self.first_notes("round_end", who)
        if f.over:
            self.finish()
        else:
            self.show()
            self.ws.store.save_combat(self.to_json())

    def barred(self, intent, who: str) -> bool:
        """(f847) A way out this fight forbids, a rule of the fight known before it is tried: a flight (the pane says it from the first
        showing), or words at the foes or a taming, once nobody beside the character has taken the words (heard_by, a hire). Refused before
        anything is attempted, so no round, no die and no telling, its reason said; (f1056) and whoever stands by may have a word of their
        own. True when it was. Never f838's refusal, which is the acting fighter's own state and still attacks in their name
        (services/fight.py round)."""
        kind = getattr(intent, "kind", "")
        way = "talk" if kind == "tame" else kind
        if not combat.way_barred(self.fight, way):
            return False
        console.note(ground_words.say("no_flight" if way == "flee" else "no_words"))
        self.ws.mentor_refused(who, kind)
        return True

    def no_ward(self, note: str, text: str, who: str) -> str:
        """(f1056) A round's note as it is told: that no ally is near enough to shield, where the line names somebody here who is not
        fighting, says that they are not in this fight."""
        from engine import addressing, movement
        named = addressing.spoken_of(text, self.bystanders(who)) if note == movement.NO_ALLY_NEAR else []
        if not named:
            return note
        return ground_words.say("not_in_it", name=cap_first(next(n for n in self.ws.present if n.id == named[0]).label(who)))

    def refusal(self, intent, text: str) -> bool:
        """(f814) A move the acting fighter cannot make (FightService.refused): said, and True, before aim speaks or a round is played."""
        if getattr(intent, "kind", "") != "move":
            return False
        why = self.service.refused(self.fight, RoundIntent.of(self.aim(intent, text, say=False), text))
        if why:
            console.note(why)
        return bool(why)

    def talk(self, intent, target, text: str) -> None:
        """Words are a free action: the fight waits for the player's real move afterwards. (f503) The service tries them (a Challenger's
        call, a parley); the telling and the row are the scene's."""
        words = RoundIntent.of(intent, text)
        words.target = target.id if target is not None else words.target
        self.talked(self.service.round(self.fight, words), text)

    def talked(self, outcome, text: str) -> None:
        f = self.fight
        from engine import quarry_evidence
        quarry_evidence.fight_departures(self.ws, f)
        if outcome.problem:
            console.note(outcome.problem)
            return
        self.narrate_round(text)
        self.sync_player()
        if f.over:
            self.finish()
        else:
            self.show()
            self.ws.store.save_combat(self.to_json())

    def down_but_alive(self) -> list[str]:
        """(f412) The player's companions on the ground at the end of a fight, alive: they are carried out, and the passage after the fight
        shows them so (a night's narration had one walking by the water and talking, the same turn he was carried out)."""
        f = self.fight
        return [m["name"] for m in self.ws.player.party if m.get("down_fate") == "carried"
                and (a := f.get(f"ally_{m['id']}")) is not None and not a.alive]

    def on_their_feet(self) -> list[str]:
        """(f415) The player's own still standing when a fight ends, and how hurt each is: the passage after a fight was told who died and
        who is carried, never who walks away, or how hurt. Summons and risen foes are left out: they are the player's
        doing, not companions."""
        f = self.fight
        return [f"{a.name}, {combat.condition(a)}" for a in f.fighters
                if a.side == "ally" and a.alive and not a.fled and not a.summon_form and not a.id.startswith("thrall")]

    def looked_on(self) -> list[str]:
        """(f1057) Who was here through the fight and no part of it, as the character knows them: the passage after one had the woman who had only
        watched out of breath, wiping blood from her face."""
        ws = self.ws
        return [n.label(ws.acting) for n in getattr(ws, "present", None) or [] if not combat.fights_in(self.fight, n.id, n.name)]

    def hires_down(self) -> list[dict]:
        """Hired companions who have just gone down, decided and told by the service (hires_down). Returns those killed. (Called on a bare
        stand-in by a test, severity_test: the service is built from its ws and die.)"""
        return [m for m, _by in service_of(self.ws, getattr(self, "rng", None)).hires_down(self.fight)]

    def binding_ability(self, move):
        """The character's Bind a Beast ability if this move is it."""
        return self.service.binding_ability(move)

    def acting_fighter(self):
        """(f810) The fighter of the character whose line is being played, for the facts it acts in; None for a stand-in scene that
        names no acting character. A fight that holds no fighter for the acting character is recorded as the game's own fault (the
        fact names no one), and play goes on."""
        acting = getattr(self.ws, "acting", "")
        found = self.service.fighter_of(self.fight, acting)
        if found is None and acting:
            from engine import crashlog
            crashlog.record(LookupError(f"the fight holds no fighter for the acting character {acting!r}: its fact names no one"),
                            "fight acting fighter")
        return found

    def try_bind(self, move, ability, target) -> None:
        """Bind a Beast (services/fight.py try_bind); the notes shown here."""
        notes: list[str] = []
        self.service.try_bind(self.fight, move, ability, target, notes, self.acting_fighter())   # (f810)
        for note in notes:
            console.note(note)

    def try_tame(self, target) -> None:
        notes: list[str] = []
        self.service.try_tame(self.fight, target, notes, self.acting_fighter())   # (f810)
        for note in notes:
            console.note(note)

    def ability_looks(self) -> list[str]:
        """(f373) The player's abilities this round's events name, each with its own description: 'Lance Volley' alone was told as a lance
        hurled in a volley of throws, with magic humming; its card says three quick strikes."""
        story = " ".join(self.fight.story)
        out = []
        for a in getattr(self.ws.player.character, "actives", []) or []:
            if a.name and len((a.description or "").split()) >= 3 and re.search(rf"\b{re.escape(a.name)}\b", story):   # (f424) a word or two shows nothing
                out.append(f"{a.name}: {a.description.strip()}")
        return out[:3]

    def ally_looks(self) -> list[str]:
        """(f385) Everyone on the player's side as the narrator must keep them: who they are to look at, she, he or it, and what they fight
        with. Nothing said it before: one hire was she, he and they in one fight, and a mage's bolts became a crossbow's."""
        ws, f = self.ws, self.fight
        members = {f"ally_{m['id']}": m for m in ws.player.party}
        comps = {f"ally_{c.id}": c for c in getattr(ws.player.character, "companions", None) or []}
        out = []
        for a in f.fighters:
            if a.side != "ally" or a is f.player:
                continue
            n = len(out)
            m = members.get(a.id) if a.ally_role else None
            if m is not None:
                p = party.pronoun_of(m, ws.store.meta.seed, ws.player.party_used)
                folk = entities.people_word(ws.world, m.get("people", ""))                      # (f392) and their people
                out.append(f"{a.name} ({party.pronoun_pair(p)}{', ' + folk if folk else ''}): {m.get('blurb', '').strip()}; fights with {party.fights_as(m)}")
            elif ws.store.npc_exists(a.id):                                                     # (f1059) a person of the world, by their own record
                who, seen = entities.identity(ws, a.id), ws.store.load_npc(a.id).description.strip().rstrip(".")
                out.append(f"{a.name} ({party.pronoun_pair(who.pronoun)}{', ' + who.people if who.people else ''}): {seen}; fights with {figures.a(a.weapon_name)}")
            elif (c := comps.get(a.id)) is not None and combat.is_companion(a):
                kind_of = ws.world.bestiary[c.creature].name.lower() if c.creature in ws.world.bestiary else (c.kind or "beast")
                out.append(f"{a.name} ({party.pronoun_pair(party.companion_pronoun(c))}): the player's own {kind_of}"
                           + (f", {c.description.strip().rstrip('.')}" if c.description else "") + "; fights with teeth, claws and weight")
            elif a.summon_form or a.id.startswith("thrall"):
                out.append(f"{a.name} (it/its): {'summoned by the player' if a.summon_form else 'a fallen foe risen to fight for the player'}")
            if len(out) > n:                                    # (f415) and how hurt they are now, which nothing said before
                out[-1] += "; NOW: " + ("down, out of the fight" if not a.alive else "gone from the fight" if a.fled else combat.condition(a))
        return out

    def foes_now(self) -> tuple[list[str], list[str]]:
        """(f415) The foes as the narrator must keep them: those still fighting, with how hurt each is, and those alive but out of it. Before,
        a foe who had yielded or fled was still under FOES NOW with its wounds, as if it fought on, and one turned by the player's magic
        (Dominate, Dread Regent) was listed as a foe like any other."""
        from engine import battlefield as bfm
        fighting, out = [], []
        for e in self.fight.fighters:
            if e.side != "enemy" or not e.alive:
                continue
            if e.unconscious_round:
                out.append(f"{combat.who(e)} is unconscious and breathing")
            elif e.surrendered:
                out.append(f"{combat.who(e)} has yielded: beaten, unarmed and out of the fight")
            elif e.fled:
                out.append(f"{combat.who(e)} has fled and is gone")
            elif bfm.turned(e):
                fighting.append(f"{combat.who(e)}, {combat.condition(e)}, turned: it fights for the player now, against its own side")
            else:
                fighting.append(f"{combat.who(e)}, {combat.condition(e)}")
        return fighting, out

    def narrate_round(self, text: str, who: str = "") -> None:
        """(f464) The round's telling is a passage operation of its own, run once the round has committed (scenes/world.py mark_passage):
        the round stands whatever becomes of the telling, and a telling that cannot be written is round_stood in its place, the numbers
        carrying the blows."""
        place, when = self.ws.place.name, self.ws.time_label()        # the round's place and hour as they were: a death moves the player and the clock before the telling runs
        if self.fight.over == "victory" and all(e.alive and not e.surrendered for e in self.fight.fighters if e.side == "enemy"):
            self.round_flight = self.ws.quarry_flight(self.ws.acting, self.fight)
            if self.round_flight:
                combat.tell(self.fight, self.round_flight[2])          # (c104) without spoils the final round also tells where the quarry went
        from engine import combat_position
        evidence = (combat_position.position(self.fight, self.viewer(who))
                    if combat.RULES.get("position_passage") in ("count", "retry") else None)
        if evidence is None:
            self.ws.mark_passage("round", lambda: self.narrate_round_now(text, place, when), failures.round_stood)
        else:
            self.ws.mark_passage("round", lambda: self.narrate_round_now(text, place, when, evidence), failures.round_stood)

    def narrate_round_now(self, text: str, place: str | None = None, when: str | None = None, evidence=None) -> None:
        f = self.fight
        events = list(f.story)
        if not events:                                           # (f838) nothing happened: no telling is asked; the notes stand alone
            return
        p = f.get(evidence.actor) if evidence is not None else f.player
        foes, gone = self.foes_now()
        you = combat.condition(p) + (", up on high ground" if "elevated" in p.position_tags else "")
        from engine import battlefield as bfm, voice_rules
        boss = any(e.boss for e in f.fighters if e.side == "enemy" and e.alive) or any(e.startswith("BOSS") for e in events)
        round_number = f.round if f.waiting_for() else f.round - 1
        result = fresh("combat_narrate", cp.NARRATE_SYSTEM,
                       cp.narrate_request(place or self.ws.place.name, when or self.ws.time_label(), text, events,
                                          p.weapon_name, you, foes, round_number, self.ws.gear_line() if p is f.player else "",
                                          self.ws.recent_narration, ground=bfm.narrative_snapshot(f, changed_only=True),
                                          shown=self.fight_shown, worn=self.ws.worn_words("prose"),                         # (f349)
                                          looks=self.ability_looks() if p is f.player else [], allies=self.ally_looks(), gone=gone,
                                          exemplars=self.ws.exemplars("fight")) + (evidence.prompt() if evidence is not None else ""),
                       Narration, self.ws.recent_narration, max_tokens=config.PROSE_MAX_TOKENS, worn=self.ws.worn_words("prose"), said=text,
                       context={"passage_check": evidence.check} if evidence is not None else None)
        result.text = self.whose_hand(result.text)
        text_out = place_figures(result.text, [h for h in f.hits if not h.get("told")], console.windowed(), events)
        console.narrate(text_out)
        for fall in untold_falls(result.text, events):
            console.note(fall)
        self.ws.remember_narration(TAG.sub("", result.text))
        self.note_ground_told()                                  # (f571) the telling stood: what it was given of the ground is told
        self.note_fight_shown(result.text)
        if actor.prefs().numbers and not console.windowed():
            console.combat_numbers(f.log)

    ITEM_VERBS = r"\b(give|hand|toss|throw|pass|use|drink|feed|pour|apply|administer|let)\b"

    def foe_named(self, text: str):
        """(f659) The one foe the player's words name ("wolf 2", "the troll"), standing or not; None when none or several."""
        import re
        low = " ".join((text or "").lower().split())
        hits = [e for e in self.fight.fighters if e.side == "enemy" and e.name
                and re.search(rf"(?<![\w']){re.escape(e.name.lower())}(?![\w'])", low)]
        return hits[0] if len(hits) == 1 else None

    def aim(self, intent, text: str, say: bool = True):
        """(f659) The foe the player names is the target, whatever the reading said ("Guard Breaker on wolf 2" struck wolf 3); one already
        down or gone is said to be, with the foe turned on instead. A step aimed at a companion or the player is left alone."""
        f = self.fight
        aimed = f.get(intent.target) if intent.target else None
        named = self.foe_named(text)
        if getattr(intent, "seek", "") == "mercy":
            return intent.model_copy(update={"target": named.id}) if named is not None else intent
        from engine import martial
        caster = f.get(self.viewer(quiet=True))
        move = next((m for m in caster.moves if m.id == (intent.ability or intent.move)), None)
        if martial.ground_aim(move):
            return intent
        if named is None or (aimed is not None and aimed.side != "enemy") or intent.kind not in ("attack", "ability", "move", "other") \
                or (move is not None and str(getattr(move.effect, "value", move.effect)) in ("healing", "buff", "defense", "mobility", "summon")):
            return intent                                   # a ward, a heal or a step is the player's own, whoever is near
        if combat.in_fight(f, named):
            return intent if intent.target == named.id else intent.model_copy(update={"target": named.id})
        from engine import battlefield
        other = battlefield.closest(f, f.player, f.enemies())
        if other is None:
            return intent
        if say:                                             # (f814) not said when only asked, before a refusal
            console.note(f"{named.name[:1].upper() + named.name[1:]} is already {'gone' if named.fled else 'down'}: you turn on {other.name} instead.")
        return intent.model_copy(update={"target": other.id})

    def past_item(self, text: str) -> str:
        """(f659) The player's own acts in a line beyond the part that uses a draught or other consumable ("I drink the draught, then
        strike wolf 1": the strike)."""
        import re
        from engine import addressing
        moves = [m.name.lower() for m in self.fight.player.moves if m.name]
        out = []
        for clause in addressing.clauses(text):
            for c in re.split(r",?\s+(?:and then|then|while|and)\s+", clause, flags=re.I):
                c = (c or "").strip(" .,;:!")
                low = c.lower()
                if not low or (re.search(self.ITEM_VERBS, low) and self.names_consumable(low)):
                    continue
                if re.match(r"(i|i'll|i'm|i will|let me|now i|use|attack|strike)\b", low) or any(m in low for m in moves):
                    out.append(c)
        return ". ".join(out)

    def names_consumable(self, low: str) -> bool:
        """(f659) Do these words name a consumable used in a fight (by its name, or a draught's)? Read from the goods, not the pack: the
        last draught drunk is still the draught the line names."""
        import re
        return bool(re.search(r"\b(draught|draft|potion|elixir|tonic|salve|philtre|flask|vial)\b", low)) or \
            any(g.combat and g.name.lower() in low for g in inventory.GOODS.values())

    def after_free(self, text: str, who: str = "") -> None:
        """(f659) A draught does not use the action: the rest of the line is the player's act this turn, read and done."""
        rest = self.past_item(text)
        if rest and self.ws.combat is self and not self.fight.over:
            nxt = self.interpret(rest)
            if nxt.kind != "item":
                self.act(nxt, rest, who)

    def handed_to(self, to: str, who: str) -> tuple:
        """(f1057) Whom a carried thing is for, as the fight's reader read it (`to`, its buff_for, an id or a name): the ally it is handed
        to, None for the character's own use; and why nobody has it, "" when somebody does. A name that two here go by is no one's."""
        f, me, beside, low = self.fight, self.viewer(who), self.bystanders(who), to.strip().lower()
        side = [a for a in f.fighters if a.side == "ally"]                   # the fallen too, whom the reader is given
        people = {**beside, **self.addressees(f.fighters, self.known_forms(side, who))}
        meant = [me] if low in SELF else [i for i, forms in people.items() if low == i.lower()] or [i for i, forms in people.items() if low in forms]
        if meant == [me]:
            return None, ""
        if len(meant) != 1:
            return None, ground_words.say("for_whom")
        if meant[0] in beside:
            return None, ground_words.say("not_in_it", name=cap_first(self.ws.npc_by_id(meant[0]).label(who)))
        one = f.get(meant[0])
        if one not in f.allies() or not combat.takes_items(one):
            return None, ground_words.say("no_hands", name=combat.called(f, me, one, head=True))
        return one, ""

    def no_use_to(self, ally, name: str, text: str, lot_uid=None) -> str:
        """(f1132) Why a thing is not handed to this ally: it only heals, and they are not hurt. It stays where it is. "" when it is of use."""
        from engine import combat_perks
        f = self.fight
        item = ally and self.service.item_for(f, name, ally, lot_uid=lot_uid, clause=text or None)[0]
        if not item:
            return ""
        g = inventory.GOODS[item.good]
        useless = {*g.restores} == {"health"} and ally.hp >= ally.max_hp and not any(st in ally.statuses for st in g.cures) and not combat_perks.has(f.player, "overabundance", f)
        return ground_words.say("not_hurt", name=combat.called(f, self.viewer(getattr(self.ws, "acting", "")), ally, head=True)) if useless else ""

    def use_item(self, name: str, target: "combat.Fighter | None" = None, *, lot_uid=None, clause=None) -> str | None:
        """Use a consumable mid-fight, on yourself or on a party member. It does not use up the action: see free_item. Frugal Hands (the
        scene's roll, on its own die) may keep the draught; the service drinks it."""
        item, problem = self.service.item_for(self.fight, name, target, lot_uid=lot_uid, clause=clause)
        if problem:
            return problem
        g = inventory.GOODS[item.good]
        frugal = self.ws.frugal_save()
        if frugal:
            console.note(f"Somehow there is still one {g.name} left (Frugal Hands).")
        result = {}
        self.last_figures, self.last_item = self.service.use_item(self.fight, item, target, frugal, self.acting_fighter(),
                                                                 outcome=result, exact=lot_uid is not None)
        console.action_result(facts=result)
        return None

    def free_item(self, intent, text: str, who: str = "", *, lot_uid=None) -> None:
        """A draught or other consumable: one a turn, and it does not use up the action - the player is asked what they do next."""
        f = self.fight
        if f.duel:
            console.action_result("No potions or draughts in a trial. You face the examiner with what's in your hands.", facts={"consumed": False})
            return
        from engine import combat_perks
        p = f.player
        used = combat_perks.items_used(f, p)
        if combat_perks.item_spent(f, p):
            console.action_result("You've already used an item this turn. Do something else now, and use another next turn."
                                  if used == 1 else "Two items is all even you can manage in a turn. Do something else.", facts={"consumed": False})
            return
        ally, problem = self.handed_to(intent.buff_for, who)
        problem = problem or self.no_use_to(ally, intent.item or text, text, lot_uid) or self.use_item(intent.item or text, ally, lot_uid=lot_uid, clause=text or None)
        if problem:
            console.action_result(problem, facts={"consumed": False})
            return
        f.item_round = f.round
        p.counters["items_round"], p.counters["items_used"] = f.round, used + 1
        g = self.last_item
        figs = " ".join((f"⟦{h['id']}|{h['figure']}⟧" if console.windowed() and h["id"] else h["figure"]) for h in self.last_figures)
        did = f"You give {combat.called(f, self.viewer(who), ally, short=True)} {g.name}" if ally else f"You use {g.name}"   # (f853)
        console.narrate(f"{did} ({g.description.lower().rstrip('.')}). {figs}".strip())
        self.sync_player()
        self.show()
        self.ws.store.save_combat(self.to_json())

    def refresh_player(self) -> None:
        """Attribute points spent in the middle of a fight: the fighter brought in line with the character (services/fight.py refresh)."""
        note = self.service.refresh(self.fight)
        if note:
            console.note(note)

    def sync_player(self) -> None:
        note = self.service.sync(self.fight)
        if note:
            console.note(note)

    # ---------- endings ----------

    def companions_after_fight(self, fallen_ids: set[str]) -> None:
        """A companion who went down is out for a day, and may not survive; what the fight did to the Bound summon is written back
        (services/fight.py companions_after). The notes shown here."""
        for note in self.service.companions_after(self.fight, fallen_ids):
            console.note(note)

    def finish_duel(self) -> None:
        """A trial of rank is over: nobody dies, nothing is looted, and the hall tells you how it went."""
        f, ws = self.fight, self.ws
        ending = self.service.close(f)
        for note in ending.notes:
            console.note(note)
        ended(ws)
        ws.combat = None
        console.combat_state(self.pane_data())                  # (f813) the end always carries the fight's last pane, with the figure
        console.combat_state(None)
        ws.advance_quiet(ending.minutes)
        ws.trial_over(ending.outcome == "victory", f)
        ws.store.save_player(ws.player)

    def finish(self) -> None:
        f, ws = self.fight, self.ws
        if f.duel:
            self.finish_duel()
            return
        svc = self.service
        ending = svc.close(f)                                # (f503) the row dropped (with what the fight remembered of itself, f499), the
        if any(e.unconscious_round for e in f.fighters):
            from engine import mercy
            mercy.remember(ws, ws.acting, f)
        from engine import quarry_evidence
        quarry_evidence.after_fight(ws, ws.acting, f.fighters, f)
        ended(ws)
        ws.combat = None                                     # minutes it took, who fell; FightEnded published
        console.combat_state(self.pane_data())                  # (f813) the end always carries the fight's last pane, with the figure
        console.combat_state(None)
        ws.advance_quiet(ending.minutes)
        dead, fallen = ending.dead, ending.fallen
        trail = ws.escape_trail(ws.acting, f, getattr(self, "round_flight", None))
        events.fallen_allies(ws, set(ending.fallen_ids))
        after = ws.party_after_fight(fallen, f.fighters, f.over == "victory", any(e.level >= ws.player.character.level for e in f.fighters if e.side == "enemy"),
                                     fight=f)                # (f508) the service's end writes the party's record (hires, companions, the bound summon); the scene tells
        if f.over == "victory" and not f.no_rewards:
            dead_ = [e for e in f.fighters if e.side == "enemy" and not e.alive]
            from engine.domain_events import LootedDead
            if any(e.category in loot.L["coin_categories"] for e in dead_):
                ws.notice(LootedDead(minute=ws.minutes, place=ws.player.location))      # (f310) only the dead who carry coin, not wolves
        elif f.over == "fled" and not f.mentor:
            from engine.domain_events import Fled
            ws.notice(Fled(minute=ws.minutes, place=ws.player.location))
        if f.over != "victory" and dead and not f.no_rewards:
            svc.remains(dead)                                  # (f1044) who fell before the end is dead all the same: bodies, hunts, the world's count
            ws.record_kills(dead)
        if f.over == "victory":
            self.victory(after.died, trail=trail)
            ws.road_fight_over("victory")
            self.purpose_over("victory", dead, [e for e in f.fighters if e.side == "enemy" and e.alive and e.surrendered])
            ws.mentor_won(self)
        elif f.over == "fled":
            if not f.mentor:
                console.note("You got away.")
            ws.road_fight_over("fled")
            self.purpose_over("fled", dead)
            ws.recently_fled = True
        elif self.phoenix():
            ws.road_fight_over("fled")
            self.purpose_over("fled", dead)
            ws.recently_fled = True
        else:
            ws.road_fight_over("defeat")
            self.purpose_over("defeat", dead)
            self.defeat()
        if f.over in ("victory", "fled") and ws.player.party:
            ws.tend_after_fight()                          # (f396) a priest on their feet sees to the wounds
        events.release_allies(ws)
        ws.store.save_player(ws.player)

    def purpose_over(self, outcome: str, dead: list, yielded: list = ()) -> None:
        """(f765) What the fight was for, done as its kind says for this outcome, read from the fight itself: the same whether it was
        begun in this sitting or resumed from its row. Nothing for a fight for nothing beyond itself."""
        kind = kind_of(self.fight)
        if kind is not None:
            data = dict(self.fight.purpose.data)
            unconscious = {e.name: e.quarry_ref for e in self.fight.fighters if e.unconscious_round}
            if unconscious:
                data["unconscious"] = unconscious
            kind.over(self.ws, outcome, data, dead, list(yielded), self.fight.fighters + self.fight.reserves)

    def phoenix(self) -> bool:
        """A Phoenix item turns one death aside every few days: half health, nothing lost, the fight is over."""
        ws = self.ws
        saved = self.service.phoenix()
        if saved is None:
            return False
        item, wait = saved
        fight = getattr(self, "fight", None)                      # (f768) a death that was no blow on them is told without one
        unstruck = fight is not None and any(x.counters.get("fell_to") for x in fight.player_fighters() if not x.alive)
        if unstruck:
            console.note(f"The last of your strength gives out, and {items.display_name(item)} burns white. You rise from the ashes at "
                         f"half strength, and the fight is over. (It can't do this again for {wait:g} days.)")
            ws.narrate("The last of the player's strength gives out, but their Phoenix relic flares and refuses the death. They stagger "
                       "up, alive, the enemies recoiling or gone.")
            return True
        console.note(f"The killing blow lands, and {items.display_name(item)} burns white. You rise from the ashes at half strength, "
                     f"and the fight is over. (It can't do this again for {wait:g} days.)")
        ws.narrate("A killing blow falls on the player, but their Phoenix relic flares and refuses it. They stagger up, alive, the "
                   "enemies recoiling or gone.")                                                   # (f415) no length (f375)
        return True

    def yield_allowed(self) -> bool:
        kind = kind_of(self.fight)
        return (kind is None or kind.yields) and self.ws.place.type not in ("dungeon", "road")

    def settle_yield(self, standing: set) -> None:
        """(f663) Who yields at a won fight's end, settled before the round's passage is written and only among those standing when
        the round began: the passage tells them beaten and alive. It was rolled after it, among the dead, and a fanatic told felled
        like a log then yielded and was both bound and dead."""
        f = self.fight
        self.yield_settled = True
        before = {e.id for e in f.fighters if e.side == "enemy" and e.alive and e.surrendered}
        self.service.yields(f, allowed=self.yield_allowed(), among=standing)
        for e in f.fighters:
            if e.side == "enemy" and e.alive and e.surrendered and e.id not in before:
                combat.tell(f, f"{combat.who(e)} goes down beaten but alive, throws down {combat.whose(e)} weapon and yields")

    def victory(self, died: tuple | list = (), trail: str = "") -> None:
        """(f750) `died`: the ids of the hires this fight's end buried or killed (services/fight.py end)."""
        if self.fight.no_rewards:
            if dead := self.service.fallen(self.fight):
                self.service.remains(dead, earned=False)      # (f1091) what fell lies there, whoever's kill it was
            self.sync_player()
            return
        ws, f, svc = self.ws, self.fight, self.service
        c = ws.player.character
        if not self.__dict__.get("yield_settled"):        # (f663) settled already when the round that won was told
            svc.yields(f, allowed=self.yield_allowed())
        dead = svc.fallen(f)
        yielded = [e for e in f.fighters if e.side == "enemy" and e.alive and e.surrendered]
        unconscious = [combat.who(e) for e in f.fighters if e.unconscious_round]
        if not dead and not yielded and self.tamed:
            console.note(f"The fight is over. {', '.join(self.tamed)} follows you now.")
            self.sync_player()
            return
        if not dead and not yielded:
            kind = kind_of(f)
            if unconscious:
                console.note(f"Unconscious and breathing: {', '.join(unconscious)}.")
            if trail and not getattr(self, "round_flight", None):
                ws.narrate(trail)
            elif not unconscious and not trail and not (kind and kind.away_told(f.purpose.data)):
                console.note("They got away. You've nothing to show for this one.")
            self.sync_player()
            return
        ws.record_kills(dead)
        ws.tally_foes(yielded)                                 # (f669) a foe taken alive counts for the contract as one killed
        if ws.place.danger and ws.owns("victors_name"):
            ws.reputation_add(ws.nearest_town(ws.player.location), 1)
        won = svc.rewards(f, dead, yielded)                   # (f503) the take under the engine's own names; the bodies and carcasses written
        found, skinnable, total_xp = won.found, won.skinnable, won.xp
        to_name = [(item, source, "codex" if kind == "codex" else (self.story_around(source, boss) if kind == "relic" else ""))
                   for item, source, kind, boss in won.to_name]     # (f502) a relic's story as the win found it: the naming asks in these words
        coins = ws.flaws_on_loot(won.coins)
        stowed, copies = [], {}
        first_find = len(ledger.this_turn())
        for item in found:
            delivery = ws.to_pack(item)
            stowed.append(delivery)
            copies[item.uid] = delivery.packed_ids
        find_rows = ledger.this_turn()[first_find:]                    # (c272) Only these rows belong to this fight's take.
        levels = svc.award(total_xp, coins)                           # the coin the player gets and the experience, once the finds are stowed
        kept = [st.kept for st in stowed if st.kept is not None]           # (f502) the finds: the aftermath names them as the save holds them
        lying = [st.left for st in stowed if st.left is not None]          # once the naming has run (f417: left here, never pocketed)
        originals = {item.uid: item.model_dump() for item, _, _ in to_name}  # the engine's names: every attempt of the naming starts from them
        fallen = ", ".join(combat.who(e) for e in dead) or "no one - the rest yielded"
        if unconscious:
            fallen = (", ".join(combat.who(e) for e in dead) or "no one") + ". UNCONSCIOUS AND ALIVE: " + ", ".join(unconscious)
        if yielded:
            fallen += (f". THOSE WHO YIELDED (alive and beaten, waiting on the player's choice: tell nothing of what becomes of them): "
                       f"{', '.join(combat.who(e) for e in yielded)}")
        if trail:
            fallen += f". {trail}"
        # as they were at the win: what follows a fight may move the player, or stand one it took alive among those present
        place, when, idle = self.ws.place.name, self.ws.time_label(), self.looked_on()
        taken = self.take_prisoners(yielded)                               # (f464) the facts before the passage: they commit with the round
        self.ws.hold_yielded([e for e in yielded if e not in taken])         # (f385) the rest wait on the player's word
        facts = {"xp": str(total_xp), "coins": money.fmt(coins) if coins else "", "fallen": ", ".join(combat.who(e) for e in dead)}
        if found:                                                      # (f502) the finds' names and their lines: an operation of their own,
            self.ws.mark_passage("naming", lambda: self.name_finds(to_name, found, copies, originals, find_rows), None)   # after the win's commit, before the aftermath
        self.ws.mark_passage("aftermath", lambda: self.aftermath_now(dead, kept, lying, skinnable, fallen, place, when, coins, copies, died, find_rows, idle),
                             lambda rng: failures.victory_stood({**facts, "found": ", ".join(self.final_name(i, copies) for i in found)}, rng))   # (f464)
        console.ledger(f"Victory. +{total_xp} XP" + (f", {money.fmt(coins)}" if coins else ""))
        if levels:
            console.note(f"LEVEL UP! You are now level {c.level}, with {c.unspent_points} points to spend. Type #allocate.")
            self.ws.ranks_in_reach(c.level - levels)                          # (f397) a new rank of spells, when one comes within reach
        self.first_notes("fight_end")

    def first_notes(self, moment: str, who: str = "") -> None:
        """(f851) The first-time notes hung on this moment of the fight (engine/notes.py), read for the character `who` with their
        fighter, or for each fighter's character when none is named; a character with no fighter here is read for nothing. What can
        be worked is the service's own test (FightService.workable), the one the rewards count by."""
        from engine import notes
        svc, f = self.service, self.fight
        own = getattr(svc.player, "character", None)          # (f854) whose pack an item's use reads (services/fight.py item_for)
        notes.at_moment(self.ws, moment, f, [(c.id, x) for c, x in svc.cast(f) if not who or c.id == who],
                        worked=svc.workable(svc.fallen(f)), pack_of=getattr(own, "id", ""), pack=list(getattr(own, "inventory", None) or []))

    @staticmethod
    def name_of(i) -> str:
        return items.display_name(i) if i.rarity == "legendary" else inventory.label(i)

    def final_name(self, item, copies: dict):
        """(f502) A find's name as the save holds it: the pack's copy (engine/inventory.py add gives the copy a uid of its own) once the
        naming has committed, the engine's name when it rolled back; a find left lying here, from the ground."""
        held = {p.uid: p for p in self.ws.pack}
        if item.uid in held:
            return self.name_of(held[item.uid].model_copy(update={"quantity": item.quantity}))
        for g in self.ws.store.load_place(self.ws.player.location).ground:
            if (g.get("item") or {}).get("uid") == item.uid:
                return self.name_of(Item.model_validate(g["item"]))
        for uid in copies.get(item.uid, []):
            if uid in held:
                return self.name_of(held[uid].model_copy(update={"quantity": item.quantity}))
        return self.name_of(item)

    def name_finds(self, to_name: list, found: list, copies: dict, originals: dict, find_rows=None) -> None:
        """(f502) The naming operation, after the win commits: every find was committed under the engine's own name (fallback_name,
        plain_codex); here the model names the rare and better pieces and the codices (the five naming tasks are asked outside the
        operation, data/rules/budget.yaml asked_outside, so it runs again with each answer served), the taken list and the turn's record
        follow the name the item bears, and the Found lines are this operation's, shown at its commit, before the aftermath. A naming
        that fails leaves the engine's name; one that crashes rolls back and leaves it too. Every attempt starts from the engine's names
        (`originals`), whatever an earlier attempt left on the objects, so the attempts ask in the same words."""
        ws, store = self.ws, self.ws.store
        renamed = {}
        for item, source, story in to_name:
            fresh = Item.model_validate(originals[item.uid])
            for k in Item.model_fields:
                setattr(item, k, getattr(fresh, k))
            if item.rarity == "legendary":
                store.drop_legendary_name(item.name)                     # the engine's name let go while the model is asked: TAKEN NAMES
        for item, source, story in to_name:                               # is the save's other legendaries, as it read before this feature
            old = item.name
            try:
                if story == "codex":
                    ws.name_codex(item, source)
                elif accessories.is_accessory(item) and (item.trait or item.relic):
                    self.ask_accessory_name(item, source, story)          # (adds the name it gives to the taken list)
                else:
                    self.ask_name(item, source)
            except LLMError:
                if item.rarity == "legendary":
                    store.add_legendary_name(item.name)                   # the engine's name stands, and stays taken
                continue
            if item.name != old:
                renamed[item.uid] = (old, item)
                for held in ws.pack:                                      # the pack's own copies of the find take the name
                    if held.uid in copies.get(item.uid, []):
                        held.name, held.title, held.description, held.relic = item.name, item.title, item.description, item.relic
                        if getattr(item, "spell", None):
                            held.spell = item.spell
        if renamed:
            from scenes.inventory_actions import left_lying_fact
            op = operation.current()
            # (f923) to_pack's gained row names the pack lot it filled, its left row the find's own uid
            in_pack = {uid: item for _, item in renamed.values() for uid in copies.get(item.uid, ())}
            state = store.load_place(ws.player.location)
            where = ws.world.places[ws.player_of(ws.acting).location].name
            # (f923) a row states the part it moved: a split find's pack lot and its pile on the ground differ from the whole
            lying = {(g.get("item") or {}).get("uid"): g["item"].get("quantity", 1) for g in state.ground}
            rows = ledger.this_turn() if find_rows is None else find_rows
            for r in rows:
                if not r.get("say") or r.get("of", ws.acting) != ws.acting:
                    continue
                if r["kind"] == "gained" and (named := in_pack.get(r.get("item"))) is not None:
                    part = sum((r.get("quantities") or {}).values()) or named.quantity
                    fact = inventory.gained_say(inventory.label(named.model_copy(update={'quantity': part})))      # (f891) the one template of a gain
                elif r["kind"] == "left" and (hit := renamed.get(r.get("item"))) is not None:
                    fact = left_lying_fact(hit[1].model_copy(update={"quantity": lying.get(hit[1].uid, hit[1].quantity)}), where)
                else:
                    continue
                if op is not None:
                    op.reworded.append((r, r["say"]))
                r["say"] = fact
            changed = False
            for g in state.ground:                                        # a find left lying here, named all the same
                hit = renamed.get((g.get("item") or {}).get("uid"))
                if hit is not None:
                    g["item"] = hit[1].model_copy(update={"quantity": g["item"].get("quantity", 1)}).model_dump()
                    changed = True
            for body in state.bodies:                                     # the body it was carried off
                for old, item in renamed.values():
                    if body.get("carried") == inventory.label(item.model_copy(update={"name": old})):
                        body["carried"] = inventory.label(item)
                        changed = True
            if changed:
                store.save_place(state)
        for item in found:
            if item.rarity == "legendary":
                console.legendary_reveal(item)
            else:
                console.ledger(f"Found: {items.origin_name(item)} ({item.rarity}) - {items.summary(item)}")

    def aftermath_now(self, dead: list, kept: list, left: list, skinnable: int, fallen: str, place: str = "", when: str = "",
                      coins: int = 0, copies: dict | None = None, died: tuple | list = (), find_rows=None, idle: list | tuple = ()) -> None:
        """(f464) The passage after a fight won, written from the facts the round committed, as an operation of its own: the win stands
        whatever becomes of its telling (victory_stood in its place). `place` and `when` are the win's, captured when it was marked.
        (f502) `kept` and `left` are the finds, named here as the save holds them once the naming operation has run (final_name).
        (f750) `died`: the ids of the hires this fight buried or killed, named from their registry rows. (f1057) `idle`: who only looked on."""
        from scenes import world_prompts as wp
        copies = copies or {}
        died_refs = {f"hire:{i}" for i in died}                  # (f750) this fight's own dead: a clock window named an earlier fight's
        noticed = [self.final_name(i, copies) for i in kept] + (["a few coins"] if coins else [])
        noticed = [f"{x} (now theirs: show them taking it up)" for x in noticed]      # (f384) taken, not left lying for a 'pick up' to miss
        lying = [self.final_name(i, copies) for i in left]
        finds = {("gained", item.uid) for item in kept} | {("left", item.uid) for item in left}
        rows = ledger.this_turn() if find_rows is None else find_rows
        covered = {id(row) for row in rows if (row["kind"], row.get("item")) in finds}
        end_habits = self.ws.habits_due("fight_end")             # (f412) the companions' habits as it ends, folded into this passage
        earlier = self.ws.earlier_for_passage()                  # (f875) what no passage told yet
        receipts = []
        aftermath = fresh(
            "combat_aftermath", cp.AFTERMATH_SYSTEM,
            self.aftermath_opening() +
            f"PLACE: {place or self.ws.place.name}\nTIME AND WEATHER: {when or self.ws.time_label()}\nTHE PLAYER: {self.ws.gear_line()}\n"
            f"THE PLAYER IS: {combat.condition(self.fight.player)}\nTHE FALLEN: {fallen}\n"
            + (f"THE PLAYER'S OWN WHO DIED IN THIS FIGHT (their companions; the passage does not pass over them, and gives each death to the "
               f"one named, never to the player): {'; '.join(lost)}\n"
               if (lost := [f"{e.name} ({e.pronoun}, {entities.people_word(self.ws.world, e.people)}"
                            + (f"; killed by {by}" if (by := self.killer_of(e)) else "") + ")"
                            for e in self.ws.store.find_entities(kind="hire", state="dead") if e.ref in died_refs]) else "")
            + (f"DOWN BUT ALIVE (the player's companions, on the ground and carried from here: they do not stand, walk or talk at length): "
               f"{', '.join(carried)}\n" if (carried := self.down_but_alive()) else "")
            + (f"ON THEIR FEET (the player's companions still standing, and how hurt: a fact for when they come in, not a pose each): "
               f"{'; '.join(feet)}\n" if (feet := self.on_their_feet()) else "")
            + (f"LOOKED ON (here through the fight and no part of it: unhurt, clean and not out of breath): {', '.join(idle)}\n" if idle else "")
            + (f"{entities.WHO_HEAD}: {'; '.join(who)}\n" if (who := entities.who_is_who(self.ws)) else "")
            + (("WHAT THE GAME DID THIS TURN (true; tell it, and nothing that contradicts it): " + " ".join(done) + "\n")
               if (done := ledger.told(but=("gained", "left"), receipts=receipts, covered=covered)) else "") +
            wp.earlier_block([say for _, say, _ in earlier]) +
            f"THE PLAYER FINDS: {'; '.join(noticed) or 'nothing'}\n"                  # (f417) '; ': a name can hold a comma
            + (f"LEFT LYING HERE (no room in the player's pack: they see it and leave it; never taken, pocketed or carried): "
               f"{'; '.join(lying)}\n" if lying else "")
            + (f"{wp.HABITS_HEAD}: {' '.join(end_habits)}\n" if end_habits else "")
            + self.aftermath_facts(dead, skinnable) +
            "RECENT NARRATION:\n" + "\n".join(f"  - {r}" for r in self.ws.recent_narration[-3:])
            + "\n\n" + self.ws.exemplars("fight"),                              # (f583) drawn for this call, last
            Narration, self.ws.recent_narration, max_tokens=config.PROSE_MAX_TOKENS, worn=self.ws.worn_words("prose"))
        self.ws.__dict__.setdefault("_after_starts", []).append(" ".join(aftermath.text.split()[:5]))
        del self.ws._after_starts[:-4]
        telling.noted(self.ws)                                       # (f761) kept in the save's telling row
        after_text = self.ws.unnamed(aftermath.text)                 # (f419) a name the player was never told stays hidden here too
        after_text = self.whose_hand(after_text)
        console.narrate(after_text)
        self.ws.told_earlier(earlier, receipts)
        self.ws.remember_narration(after_text)

    def aftermath_opening(self) -> str:
        """(f412) Where the passage after a fight begins, chosen by the engine and never the last two places, and how the last few began:
        the night's runs opened some 200 such passages with 'Silence rushes back', 'The heavy thud' or 'The roar of', and went round the
        companions one pose each."""
        AF = combat.RULES["aftermath"]
        used = self.ws.__dict__.setdefault("_after_opened", [])
        with_party = any(m.get("permanent") for m in self.ws.player.party) and self.ws.player.party_mode == "with"
        choices = [o for o in AF["openings"] if o not in used[-AF["not_again"]:] and (with_party or "companion" not in o)]
        pick = self.rng.choice(choices or AF["openings"])
        used.append(pick)
        del used[:-6]
        telling.noted(self.ws)                                       # (f761) kept in the save's telling row
        starts = self.ws.__dict__.get("_after_starts") or []
        return (f"OPEN ON: {pick}\n"
                + (f"DO NOT BEGIN LIKE THESE (how the last passages after a fight began): {' / '.join(starts[-3:])}\n" if starts else ""))

    def killer_of(self, ent) -> str:
        """(f412) Who struck a fallen companion down in this fight, as the story named them; '' when the fight did not record it."""
        mid = str(getattr(ent, "ref", "")).split(":", 1)[-1]
        return self.fight.felled_by.get(f"ally_{mid}", "")

    def whose_hand(self, text: str) -> str:
        """(f1160) A passage of a fight in which nobody is a he: "he" and "his" in it are hers who fights beside them, where only she can be meant."""
        f = self.fight
        beasts = [e for e in f.fighters if e.side == "enemy"]
        if any(e.category in arcs.A["people_categories"] or not e.category for e in beasts):
            return text
        members, pets = {f"ally_{m['id']}": m for m in self.ws.player.party if m.get("id")}, {f"ally_{c.id}": c for c in getattr(self.ws.player.character, "companions", None) or []}
        by = {}
        for a in f.fighters:
            if a.side == "ally" and a is not f.player:
                by[a.name] = (party.pronoun_of(members[a.id], self.ws.store.meta.seed, self.ws.player.party_used) if a.id in members else entities.identity(self.ws, a.id).pronoun if self.ws.store.npc_exists(a.id)
                              else party.companion_pronoun(pets[a.id]) if a.id in pets else "")
        others = [*(c.pronoun for c in self.ws.characters() if c.id != self.viewer(quiet=True)), *(entities.GENDER.get(n.gender, "they") for n in getattr(self.ws, "present", None) or [])]
        return names.nobody_is_he(text, [*by], [x for e in beasts for w in e.name.lower().split() if w.isalpha() for x in (w, quests.plural(w))]) if by and set(by.values()) == {"she"} and "he" not in others else text

    def aftermath_facts(self, dead: list, skinnable: int) -> str:
        """(f404) What the after-fight passage keeps to: the bodies lie where they fell, whole (a night's play had wolves burnt to ash and
        then skinned for three hides), and whatever the fight's magic called up ends with it (Ghostly Afterburn's echoes hovered on after
        the last wolf fell, and Maren turned to look at them)."""
        out = ""
        if dead:
            out += ("THE BODIES: each of the fallen lies where it fell, its body whole: burnt, cut or broken, never ash, dust or gone"
                    + ("; they can still be skinned and butchered" if skinnable else "") + "\n")
        echoes = self.fight.player.counters.pop("echoes", 0)
        if echoes:
            out += (f"WHAT THE FIGHT CALLED UP (gone now): the spectral echo{'es' if echoes != 1 else ''} the kills left "
                    f"fade{'s' if echoes == 1 else ''} as the fight ends, with nothing left to repeat\n")
        return out

    def take_prisoners(self, yielded: list) -> list:
        """Foes who yielded: people can be bound and kept (questioned, let go, handed to the watch); the rest wait on the player (f385).
        (f503) Chosen and named by the service (captives: no more than walk bound at once, lifecycles.yaml captive.most_escorted; an arc's
        camp leader is taken by the camp's own way, arc_actions.camp_fight_over); made here (make_prisoner takes the record). Returns the
        fighters taken."""
        kind = kind_of(self.fight)
        leader = self.fight.purpose.data.get(kind.takes) if kind and kind.takes else None
        here = self.ws.player_of(self.ws.acting).location          # (f746) where the fight is, by id: its people name the captives
        taken = self.service.captives(self.fight, yielded, here, leader)
        if not taken:
            return [e for e in yielded if e.name == leader]
        self.ws.surrender_took = True
        for cap in taken:
            self.ws.make_prisoner(cap.name, "", tip=cap.tip, named=False, kind=cap.kind, fighter=cap)
        self.ws.store.save_player(self.ws.player)
        by_id = {e.id: e for e in yielded}
        return [by_id[cap.id] for cap in taken] + [e for e in yielded if e.name == leader]

    def story_around(self, source: str, boss=None) -> str:
        """What the playthrough knows that a relic's history can be built from: who fell, where, who carries it, what has been happening."""
        ws, c = self.ws, self.ws.player.character
        parts = [f"THE ONE WHO FELL: {source}" + (f" ({boss.get('kit')} kind, a {boss.get('tier')} foe)" if boss else ""),
                 f"WHERE: {ws.place.name}", f"WHO WILL WEAR IT: {c.name}, level {c.level}"]
        if boss and boss.get("lines", {}).get("fall"):
            parts.append(f"HOW IT FELL: {boss['lines']['fall']}")
        if boss and boss.get("lines", {}).get("intro"):
            parts.append(f"WHAT IT SAID WHEN IT CAME: {boss['lines']['intro']}")
        recent = ws.recent_narration[-3:]
        if recent:
            parts.append("WHAT HAS JUST HAPPENED:\n" + "\n".join(f"  - {r}" for r in recent))
        return "\n".join(parts)

    def ask_accessory_name(self, item: Item, source: str, story: str = "") -> None:
        """A ring or amulet is named, and its power named, from the playthrough's own story. Nothing about what it does is the model's to decide."""
        b = items.base_of(item)
        store = self.ws.store
        legendary = item.rarity == "legendary"
        lane = accessories.A["lanes"].get(item.trait.get("lane", ""), {})
        mat = items.material_of(item)
        what = f"{mat.name + ' ' if mat else ''}{b.label or b.name}" + (f" set with {items.GEMS[item.gem].name}" if item.gem else "")
        effect = items.LEGENDARY.get(item.legendary_effect)
        powers = "; ".join(accessories.lines(item)) or "none"
        named = generate(
            "accessory_name",
            "You name a ring or amulet in a fantasy role-playing game, and write where it came from. It must feel like it belongs to THIS "
            "story: use the people, places and events given, never invent famous names from outside them. name: one to three words, a proper "
            "name. title: " + ("a title beginning with 'the'. " if legendary else "leave empty. ") + "lore: one or two sentences of history that "
            "explain why the piece does what it does (its lane and its power), without numbers or game terms. power_name: two to four words naming "
            "the power in the voice of the piece's history (never a game term, never a boss's name, never 'ability'). "
            "Never reuse a name listed as taken. Respond only with JSON matching the schema.",
            f"PIECE: {what}\nSUITS: {lane.get('flavor', 'any wearer')}\nWHAT IT DOES: {powers}"
            + (f"\nWONDER: {effect.name} - {effect.text()}" if effect else "")
            + f"\nPOWER NOW CALLED: {item.relic.get('name', 'none') if item.relic else 'none'}\n"
            + (story or f"FOUND ON: {source}") + f"\nTAKEN NAMES: {', '.join(store.legendary_names()) or 'none'}",
            AccessoryName, temperature=0.95, max_tokens=300,
            validation_context={"taken": store.legendary_names(), "need_title": legendary, "need_power": bool(item.relic)},
        )
        item.name, item.title, item.description = named.name.strip(), named.title.strip() if legendary else "", named.lore.strip()
        if item.relic and named.power_name.strip():
            item.relic["name"] = named.power_name.strip()
        store.add_legendary_name(item.name)

    def ask_name(self, item: Item, source: str) -> None:
        b = items.base_of(item)
        props = "; ".join(items._describe_effect(e, item) for e in items.to_flat(
            [items.Effect(modifies=p.modifies, trigger=p.trigger, magnitude=p.magnitude) for p in item.properties], item.item_level))
        if item.rarity == "legendary":
            effect = items.LEGENDARY.get(item.legendary_effect)
            mat = items.material_of(item)
            store = self.ws.store
            named = generate(
                "legendary_name",
                "You name a legendary item in a fantasy role-playing game. It must feel singular, like a weapon or relic "
                "from a song. name: one to three words, a proper name (e.g. Vaelith, Dawnbreaker, The Grey Oath). "
                "title: a title beginning with 'the' (e.g. the Last Ember, Bane of Kings). lore: one or two sentences "
                "of history - who made or carried it and what it is remembered for. No numbers, no game terms. "
                "Never reuse a name listed as taken. Respond only with JSON matching the schema.",
                f"ITEM: {mat.name + ' ' if mat else ''}{b.label or b.name}\nPOWER: {effect.name + ' - ' + effect.text() if effect else 'none'}"
                f"\nPROPERTIES: {props}\nFOUND ON: {source}\nTAKEN NAMES: {', '.join(store.legendary_names()) or 'none'}",
                LegendaryName, temperature=0.95, max_tokens=250,
                validation_context={"taken": store.legendary_names()},
            )
            item.name, item.title, item.description = named.name.strip(), named.title.strip(), named.lore.strip()
            store.add_legendary_name(item.name)
            return
        named = generate("loot_name",
                         "Name a found item in a fantasy role-playing game. Short evocative name (2-4 words) and one "
                         "sentence of description. No numbers. Respond only with JSON matching the schema.",
                         f"ITEM: {item.rarity} {b.name}\nPROPERTIES: {props}\nFOUND ON: {source}",
                         LootName, temperature=0.9, max_tokens=150)
        item.name, item.description = named.name.strip(), named.description.strip()

    def defeat(self) -> None:
        self.ws.threshold(self.service.fall(self.fight), self.ws.acting)   # (f503) the death's price, PlayerFell published; (f623) then the Threshold
