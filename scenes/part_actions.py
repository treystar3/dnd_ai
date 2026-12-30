"""(f394) Going about inside a place: to its parts, deeper in, and searching where you stand (engine/features.py; GOAL.md).

Bumbo Claat's session at the Tidepool Caves: "go to the darkest pocket of the rear tunnel" and "go to the dry chamber's threshold"
were read as setting out to find somewhere new, and each ended in a wall the narrator made up. Now a part the place has is a walk of a
few minutes; going further in leads to the next part, made as it is needed; a part a place like this would have, named by the player or
the passage, is made real when they go to it; the tide closes what it covers and says when it opens; and a search where the player
stands finds what that part holds."""
from __future__ import annotations

import random
import re
from typing import NamedTuple

from engine import features, ledger, purse
from ui import console
from engine.names import cap_first                      # (f422) a capital first letter, the rest as written


_INSPECTION_VERB = (r"read(?:\s+through)?|inspect|examine|study|peruse|consult|search(?:\s+through)?|"
                    r"look\s+(?:closely\s+)?(?:at|through|inside|over)|check")
_INSPECT = re.compile(rf"^(?:i\s+)?(?:carefully\s+|closely\s+)?(?:{_INSPECTION_VERB})\s+(?P<subject>.+)$", re.I)


def _inspection_terms(words):
    from engine import candidates
    return _record_words(words) - features.STOP - candidates.FUNCTION


def _detail_terms(words):
    from engine.relevance import stem
    return {stem(w) for w in _inspection_terms(words) if len(w) > 3}


class InspectionRequest(NamedTuple):
    subject: str
    later: list[str]


def _inspection_request(text):
    from scenes import markup
    clauses = [s.strip() for manner, phrase in markup.segments(text) if manner != "speech" for s in re.split(r"[.!?;]", phrase) if s.strip()]
    match = _INSPECT.fullmatch(clauses[0]) if clauses else None
    return InspectionRequest(match["subject"] if match else "", clauses[1:])


def _record_words(s):
    return set(re.findall(r"[\w']+", s.casefold())) - {"the", "a", "an", "this", "that", "its", "closely", "carefully"}


def _title(s):
    return re.sub(r"^(?:the|a|an)\s+", "", " ".join(s.casefold().split()))


class PartActions:

    def arrive_parts(self, place_id: str, same_place: bool) -> None:
        """On entering a place: its parts are made if they are not yet, and the player stands at its entry (or where they stood, when
        they never left: the game opened again, say)."""
        features.ensure(self, place_id)
        at = features.spot_of(self)
        if same_place and at is not None:
            return
        entry = features.entry_of(self, place_id)
        state = self.player_of(self.acting)
        state.spot = entry.ref if entry is not None else ""
        from engine import party
        party.rejoin_at_station(self.player_of(self.acting))

    def part_move(self, dest: str, text: str, adopt: bool = False, before_others: bool = False) -> bool:
        """A move to somewhere inside this place: a part it has, deeper in, or (adopt) a part a place like this would have, named by
        the player or the passage. True if it was one. (f812) A known part is gone to wherever it was made, a town included; only
        making or deepening needs a place that grows. before_others: asked before the people and places the words may name."""
        where = self.player_of(self.acting).location
        place = self.world.places.get(where)
        if not features.walked_to(place):
            return False                                            # (f812) a road and a dungeon keep their own rules
        if self.part_by_id(dest, text):                            # the interpreter chose one of PLACES by its ref: it wins over the words
            return True
        grows = features.grows_here(place)
        if before_others and not grows:
            return False                                            # (f812) where nothing grows, a person or a place named comes first
        if features.leaving(f"{dest} {text}", place):
            return False                                            # "a hidden grotto beyond the caves" is somewhere else
        named = features.named_part(dest)
        if grows and features.DEEPER.search(dest) and not features.find(self, dest, where) and not named:
            self.go_deeper(text)
            return True
        e = features.find(self, dest, where)
        if e is None and grows and adopt and named and (named[1] in features.kinds_here(place) or self.part_of_here(dest)):
            e = features.adopt(self, where, named[0], named[1], "player")
        if e is None:
            return False
        self.go_to_part(e, text)
        return True

    def part_by_id(self, ref: str, text: str) -> bool:
        """(f812) An exact part id, from a move or an explore step: gone to, or refused with its reason (features.resolve), never cut to
        a name and searched for. False when it is no part id, or the character stands where a move keeps its own rules."""
        ref = (ref or "").strip()
        where = self.player_of(self.acting).location
        if not ref.startswith("feature:") or not features.walked_to(self.world.places.get(where)):
            return False
        e, why = features.resolve(self, ref, where)
        if e is None:
            self.refuse(why)
        else:
            self.go_to_part(e, text)
        return True

    def go_to_part(self, e, text: str) -> None:
        arrival = self.walk_to_part(e)
        if arrival:
            if self.__dict__.get("_following"):
                self.buffering = True                             # (c104) arrival and what the signs reveal share the line's passage
            else:
                arrival += "Describe getting there and what is there. Nothing else is there; nobody is there unless named here."
            self.narrate(arrival, text)

    def walk_to_part(self, e) -> str:
        ok, why = features.open_now(e, self.minutes)
        if not ok:
            console.note(why)
            ledger.add("closed", ref=e.ref, of=self.acting, say=features.open_now(e, self.minutes, said=True)[1])   # (f891) no forecast kept
            self.halted = True
            return ""
        self.end_conversation()
        at = features.spot_of(self)
        self.advance(features.F["budget"]["step_minutes"] * (0 if at is not None and at.ref == e.ref else 1))
        sign = self.reach_part(e)
        return f"The player walks a short way within {self.place.name}, to {e.name}: {e.data.get('what', '')} {sign}"

    def reach_part(self, e):
        from engine import entities, party
        state = self.player_of(self.acting)
        state.spot = e.ref
        party.rejoin_at_station(state)
        first = e.state in ("unseen", "known")
        if first:
            e = entities.move(self.store, e, "explored", self.minutes, "walked to")
        ledger.add("moved", of=self.acting, ref=e.ref, name=e.name, say=f"The player went to {e.name}, within {self.place.name}.")
        return self.part_sign(e, first)

    def part_sign(self, e, first: bool) -> str:
        """What can be seen of what a part holds, walking in; a hazard is met on the first walk in, by a check."""
        h = e.data.get("holds", "none")
        if h == "lair" and e.data.get("creature") in self.world.bestiary:
            from engine import quarry_evidence
            quarry_evidence.observed_tracks(self, self.acting, e.data["creature"])
            return f"There are signs that {self.world.bestiary[e.data['creature']].name.lower()}s den here: tracks, bones, the smell. "
        if h == "resource" and e.data.get("good"):
            from engine import inventory
            g = inventory.GOODS.get(e.data["good"])
            return f"{cap_first(g.name)} grows here. " if g else ""
        if h == "hazard" and first and not e.data.get("met"):
            return self.meet_hazard(e)
        if h == "hazard":
            return f"Take care here: {e.data.get('hazard', '')}. "
        if features.can_read(e):
            return "Something here could be read or found by looking closely. "
        return ""

    def meet_hazard(self, e) -> str:
        from engine import checks, entities, pools
        c = self.player.character
        odds, _ = checks.chance(c, e.data.get("check", "perception"), self.check_triggers(e.data.get("check", "perception"), False))
        degree, _ = checks.roll(odds, self.rng, c=c)
        e.data["met"] = True
        self.store.save_entity(e)
        if degree in ("success", "strong success"):
            console.ledger(f"You see it in time: {e.data.get('hazard', '')} ({degree}).")
            return f"The player notices the danger in time and steps around it: {e.data.get('hazard', '')}. "
        lost = round(pools.maximum(c, "health") * e.data.get("cost", 6) / 100)
        c.health = max(1.0, pools.current(c, "health") - lost)
        console.ledger(f"{e.data.get('hazard', '').capitalize()}: -{lost} health ({degree}).")
        ledger.add("hurt", ref=e.ref, amount=lost, of=self.acting, say=f"The player was caught by {e.data.get('hazard', '')} and hurt ({lost} health).")
        return f"The player does not see it in time and is hurt: {e.data.get('hazard', '')}. "

    def go_deeper(self, text: str) -> None:
        """Further in: the next part beyond where the player stands, a part they have not walked yet first, else one made now, a step
        deeper, of a kind this place has. When the place has grown all it may, the deepest part is where the way ends, and it is said
        so plainly: a real end, the same every time, never a wall made up on the spot."""
        loc = self.player.location
        at = features.spot_of(self) or features.entry_of(self, loc)
        parts = features.here(self.store, loc)
        on = [e for e in parts if at is not None and e.ref in at.data.get("links", []) and features.depth(e) > features.depth(at)]
        ahead = sorted(on, key=lambda e: (e.state != "unseen", e.state == "explored", features.depth(e)))
        nxt = next((e for e in ahead if features.open_now(e, self.minutes)[0]), None)
        if nxt is None or nxt.state == "explored":
            grown = features.grow(self, loc, at, random.Random(f"{self.store.meta.seed}:{loc}:{len(parts)}:{self.minutes // 60}"))
            nxt = grown or nxt
        if nxt is None:
            closed = next((e for e in ahead if not features.open_now(e, self.minutes)[0]), None)
            if closed is not None:
                self.go_to_part(closed, text)
                return
            self.end_conversation()
            self.advance(features.F["budget"]["step_minutes"])
            where = at.name if at is not None else self.place.name
            ledger.add("end", ref=at.ref if at else "", of=self.acting, say=f"The player found no way further in than {where}.")
            self.narrate(f"The player looks for a way further in from {where}, and there is none that anyone could take: the place ends here "
                         "(rock, water or growth too thick). Describe the end of the way, plainly and as the same every time.", text)
            return
        self.go_to_part(nxt, text)

    def explore_parts(self, intent, text: str) -> bool:
        """Exploring inside a place made of parts: further in, or to a part the words name. False to let exploring look for somewhere
        new beyond the place (engine/discovery.py)."""
        ref = next((r for r in (intent.seek, intent.destination) if (r or "").strip().startswith("feature:")), "")
        if ref and self.part_by_id(ref, text):                     # (f812) an offered part's id is no search, wherever it grows
            return True
        if not features.grows_here(self.place) or features.leaving(f"{intent.seek} {text}", self.place):
            return False
        seek = (intent.seek or intent.destination or "").strip()
        if not seek or features.DEEPER.search(seek) or features.DEEPER.search(text):
            if features.find(self, seek) is None and not features.named_part(seek):
                self.go_deeper(text)
                return True
        return self.part_move(seek, text, adopt=True)

    def search_part(self, intent, text: str) -> bool:
        """A search where the player stands finds what that part holds, once: the clue it keeps, the cache, a resource, or the creature
        that dens there. False when the part holds nothing yet unfound (the search goes on as before)."""
        e = features.spot_of(self)
        if e is None or self.__dict__.get("_following") or e.data.get("found") and not features.can_read(e):
            return False                                       # (f1150) an older save's cache can be taken with its clue unread
        if not self.about_spot(e, intent.seek or "", text):
            return False
        h = e.data.get("holds", "none")
        if features.can_read(e):
            clue = e.data["clue"].replace("{low_tide}", features.low_tide_text(self.minutes))
            e.data["read"] = True
            self.store.save_entity(e)
            self.advance(10)
            ledger.add("found", ref=e.ref, what="clue", say=f"What the player finds at {e.name}: {clue}")
            console.ledger(f"Found at {e.name}: {clue}")
            self.narrate(f"The player looks closely at {e.name} and finds this: {clue} Describe them finding it and what it says, exactly "
                         "as given.", text)
            return True
        if h == "lair" and e.data.get("creature") in self.world.bestiary:
            e.data["found"] = True
            self.store.save_entity(e)
            intent.seek = self.world.bestiary[e.data["creature"]].name
            return self.maybe_encounter(0.95, f"At {e.name}, where they den:", intent.seek) or bool(self.wildlife)
        if h == "cache":
            from engine import money
            e.data["found"] = True
            self.store.save_entity(e)
            coins = random.Random(f"{e.ref}:cache").randint(5, 20) * max(1, self.player.character.level)
            purse.move(self.player_of(self.acting).character, coins, "find", ref=e.ref, what="cache",      # (f803) one purse: the cache's one row
                       say=f"At {e.name} the player finds {e.data.get('sign', 'a cache')} holding old coin.")
            self.advance(15)
            console.ledger(f"Found at {e.name}: {money.fmt(coins)}")
            self.narrate(f"The player searches {e.name} and finds {e.data.get('sign', 'a cache')}, with old coin "
                         "inside. Describe the find; nothing else is in it.", text)
            return True
        if h == "resource" and e.data.get("good"):
            from engine import inventory
            e.data["found"] = True
            self.store.save_entity(e)
            item = inventory.make_good(e.data["good"], 2)
            st = self.to_pack(item)
            self.advance(20)
            console.ledger(f"Gathered: {inventory.label(item)}.")              # (f424) a real find shows its line, like the clue and the cache
            ledger.add("found", ref=e.ref, what="resource", say=f"The player gathers {inventory.label(item)} at {e.name}.")
            self.narrate(f"The player gathers {inventory.label(item)} at {e.name}. Describe it."
                         + (" Their pack is full: what will not fit is left where it grew." if st.left is not None else ""), text)
            return True
        return False

    SPOT_WORDS = ("here", "around", "this spot", "this place", "closely", "carefully", "where i stand", "about")
    CLUE_WORDS = ("mark", "marks", "scratch", "scratches", "writing", "carving", "carvings", "notches", "wall", "clue", "read")

    def about_spot(self, e, seek: str, text: str) -> bool:
        """Whether a search is of the part itself and not of something else."""
        low = f"{seek} {text}".lower()
        if self.TRAIL_WORDS.search(seek) and self.fresh_trail():
            return False
        from engine import encounters
        if e.data.get("holds") == "lair" and e.data.get("creature") in self.world.bestiary and \
                self.world.bestiary[e.data["creature"]].name.lower().split()[-1] in low:
            return True
        subject = encounters.search_subject(seek, text)
        said, name = ([w for w in re.findall(r"[a-z]+", s.lower()) if w not in features.STOP] for s in (seek, e.name))
        if said and said[-1] == (name or [""])[-1] and set(said) <= set(name):
            return True                                        # (f1089) the part by its own name, whatever creature shares a word of it
        if encounters.hunt_scope(self.world, subject) or self.creature_named(list(self.world.bestiary), seek):
            return False
        if not seek.strip() or any(w in low for w in self.SPOT_WORDS):
            return True
        own = set(e.name.lower().split()) - {"the"}
        if own & set(low.split()) or (e.data.get("clue") and any(w in low.split() for w in self.CLUE_WORDS)):
            return True
        return False

    def adopt_from_passage(self, shown: str) -> list:
        """(f394) The parts of this place a passage of the narrator named, made real, within the budget: what the narrator names becomes
        real (GOAL.md). The rear tunnel it wrote at the Tidepool Caves is now somewhere the player can go."""
        if not features.grows_here(self.place) or not shown:
            return []
        out = []
        where = self.player_of(self.acting).location
        for name, kind in features.narrated_parts(shown):
            if len(out) >= features.F["budget"]["adopt_per_passage"]:
                break
            if kind not in features.kinds_here(self.place):
                continue
            if features.find(self, name, where) is not None:
                continue
            e = features.adopt(self, where, name, kind, "narrated")
            if e is not None:
                out.append(e)
        return out
