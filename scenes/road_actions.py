"""Road events: the journey is walked in legs, and some legs bring something the model invents.
(f427, the owner's review Q2) Whatever the player could act on stops the walk there: a fight, a person met, someone in need, a hazard
in the way, a find. A passing sight is told inside the walk, which goes on. Nothing at a stop is settled for the player: a find lies
there until they pick it up, a hazard waits for how they mean to get past it, and someone in need is helped only if the player helps
(walking past is seen by the party, who say what they think of it). After a won fight the walk carries on by itself."""


import re

from engine import checks, clock, encounters, inventory as inv, loot, money, pools, pulse, purse, roads, weather
from engine import effects, entities, journey_clock, worldstate
from engine.road_prompts import SYSTEM, user
from engine.roads import R
from llm.contracts import ActionIntent, RoadAidEvent, RoadEvent
from llm.gateway import LLMError, generate
from scenes import shared_road
from ui import console
from world.loader import Place

RARITY = ["crude", "common", "uncommon", "rare", "epic", "legendary"]

# (f427) What the road writer is told of a happening that stops the walk: the scene ends before the player does anything.
STOP_MUST = {
    "hazard": ". The scene shows what is in the way and ends before anyone tries to get past it: how is the player's to decide",
    "aid": ". Someone here needs help (meets_role is who they are): the scene shows them and what they need, and ends before the player "
           "does or says anything: whether to help is the player's",
    "meeting": ". Someone is here (meets_role is who they are): the scene shows them, and ends before the player answers",
    "sight": R["sight_must"],                                                                  # (f710) seen, nobody met
}


class RoadActions:

    # ---------- the stop on the road ----------

    def ensure_road_place(self, record=None) -> None:
        road = (self.player if record is None else record).road     # (f733) a saved character's record: restore_map reads every one
        if road and road["id"] not in self.world.places:
            self.world.add_place(Place(**road["place"]))             # (f451) through the campaign's world
            if shared_road.active(self):
                shared_road.link_stop(self.world, road["id"])

    def mend_road_place(self, record) -> None:
        """(f734) A stop put back from the save keeps only its ways to places on the map, asked once the whole map is back (restore_map):
        a save made before stops named real places only may hold a way to a stop tidied since, which no walk from it could pass."""
        road = record.road
        if not road or road["id"] not in self.world.places:
            return
        ways = road["place"].get("connects") or {}
        kept = {k: v for k, v in ways.items() if k in self.world.places}
        if kept != ways:
            self.world.add_place(Place(**{**road["place"], "connects": kept}), replace=True)

    def leave_road(self, new_place: str) -> None:
        """Called when the player stands anywhere but the stop: tidy it away, with its own people."""
        road = self.player.road
        if not road or new_place == road["id"]:
            return
        self.leave_deals(self.acting)                               # (f900) before the stop's people go: a card held there lapses, told
        walking = {e.links.get("npc", "") for e in entities.walking(self.store)}     # (f755) not of the stop: they go on (bring_prisoners)
        for nid in self.store.load_place(road["id"]).residents:
            npc = self.store.load_npc(nid)
            if not npc.gone and nid not in walking:
                pulse.remove_npc(self.store, self.world, npc, "moved on along the road", self.minutes, dead=False, live=self.live_rows())
        self.player.road = None
        self.world.remove_place(road["id"])                         # (f451) the only place ever taken off the map, with its ways
        self.end_conversation()
        self.last_spoken = None
        self.present = []

    # ---------- walking ----------

    def enter_from_road(self, place):
        if shared_road.active(self):
            from engine import shared_support
            shared_support.move_carrier(self.store, self.acting, self.player_of(self.acting).location, place)
        self.enter(place)

    def journey_stop(self, a, b, fraction, elapsed, scene, role, title, detail, name=""):
        if shared_road.active(self):
            geometry = shared_road.stop_geometry(self.world, a, b)
            if geometry:
                elapsed, road_name = geometry
                name = name or road_name
        return roads.make_stop(self.world, a, b, fraction, elapsed, scene, role, title, detail, name)

    def travel_action_result(self, start, **selection):
        from engine import operation
        own = self.player_of(self.acting)
        facts = {"from": start, **selection, "location": own.location, "on_road": bool(own.road)}
        op = operation.current()
        if op and op.actor == self.acting and "shared_support" in op.result_facts:
            facts["shared_support"] = op.result_facts["shared_support"]
        console.action_result(facts=facts)

    def run_journey(self, route: list[str], walk: int, text: str, events: int = 0, barrier: tuple | None = None, goal: str = "",
                    *, fatigue_factor=None, passage=None) -> None:
        """`barrier` (f541): (stretch index, road id, why) of a road a situation has shut, met on this walk for the first time: the walk
        goes as far as the barrier and stops there, and nothing on the road happens on the shut stretch itself. `goal` (f734): where the
        walk is bound when that is not the route's end (a kept sight, whose stop goes when the walk is stopped short of it)."""
        stretches = roads.edges(self.world, route, walk)
        upto = self.barrier_minutes(stretches, barrier) if barrier else walk
        legs = roads.plan_legs(upto)
        quiet = getattr(self, "journey_event_factor", 1.0)        # Swift Step thins out the troubles on this trip
        self.journey_event_factor = 1.0
        log = list((self.player.road or {}).get("log", []))
        since = self.minutes
        done = 0
        for k, leg in enumerate(legs):
            self.advance(leg, exert=True)
            done += leg
            if k == len(legs) - 1 or events >= R["max_per_trip"]:
                continue
            i, frac = roads.position(stretches, done)
            a, b, m = stretches[i]
            if barrier and i >= barrier[0]:
                continue                                          # (f541) the shut stretch is the barrier's
            if m < R["min_edge_minutes"] or self.rng.random() >= R["chance_per_leg"] * quiet:
                continue
            interval = journey_clock.span(since, self.minutes)
            outcome = self.road_event(route, a, b, m, frac, text, log, walked=done, goal=goal,
                                      **({"interval": interval} if interval else {}))
            if outcome:
                events += 1
                since = self.minutes
            if outcome in ("stopped", "fight"):
                if fatigue_factor is not None:
                    self.travel_fatigue(done, fatigue_factor)
                if passage and passage.assessment.admitted and passage.reached(stretches, done):
                    shared_road.acknowledge(self, passage)
                return
        if fatigue_factor is not None:
            self.travel_fatigue(done, fatigue_factor)
        interval = journey_clock.span(since, self.minutes)
        if barrier:
            reached = passage if passage and passage.reached(stretches, done) else None
            self.meet_barrier(route, stretches, barrier, text, log, upto, goal, interval=interval, passage=reached)
            return
        self.finish_journey(route, walk, text, log, interval=interval, passage=passage)

    # ---------- (f541) a road a situation has shut, met at the barrier (the owner, 2026-11-07) ----------

    def here_stop(self) -> dict | None:
        """The stop on the road the player stands at, or None."""
        road = self.player.road
        return road if road and self.player.location == road.get("id") else None

    def shut_roads(self) -> dict[str, str]:
        """The named roads shut to the player now, by id, with why (a closure the player made themselves is theirs to undo)."""
        state = self.store.load_world_state() or {}
        out = {}
        for e in state.get("effects", []):
            if e["kind"] == "closed" and e["until"] > self.minutes and e["place"] in self.world.roads and e.get("cause") != "improvised":
                out.setdefault(e["place"], e.get("text") or "")
        return out

    def near_end(self, stop: dict) -> str:
        """(f541's review) The end of a shut road on the player's side of its barrier, for a stop they stand at on it ('' off one)."""
        if stop.get("barrier"):
            return stop.get("behind") or ""
        key = next((k for k in self.shut_roads() if roads.on_road(self.world, stop["id"], k)), "")
        if not key:
            return ""
        far = roads.far_side(self.world, stop["id"], key, R["barrier"]["at"], roads.stop_ends(self.world, stop)[0])
        return next((e for e in self.world.places[stop["id"]].connects if e != far), "")

    def shut_stretch(self, x: str, y: str, shut: dict[str, str]) -> str:
        """The road a stretch from x to y runs on, when it is shut to the player now; '' when open. The barrier is one fixed point on
        the road (roads.far_side): from a stop on the road, the end on the player's side of it is open and the end across it is not,
        whatever made the stop (the barrier itself, a happening on the walk back, a fight)."""
        key = roads.way_key(self.world, x, y)
        if key not in shut:
            return ""
        if shared_road.active(self):
            leg = shared_road.closure_leg(self, x, y, key, R["barrier"]["at"])
            if leg:
                return key if leg[0] else ""
        stop = self.here_stop()
        if stop and x == stop["id"]:
            if stop.get("barrier") == key:
                return "" if y == stop.get("behind") else key
            if roads.on_road(self.world, x, key):
                return key if y == roads.far_side(self.world, x, key, R["barrier"]["at"], roads.stop_ends(self.world, stop)[0]) else ""
        return key

    def shut_on(self, route: list[str]) -> tuple[int, str, str] | None:
        """The first stretch of a route over a road shut to the player: (its index, the road's id, why), or None."""
        shut = self.shut_roads()
        if not shut:
            return None
        for i, (x, y) in enumerate(zip(route, route[1:])):
            key = self.shut_stretch(x, y, shut)
            if key:
                return i, key, shut[key]
        return None

    def route_round(self, start: str, dest: str) -> tuple[list[str], int] | None:
        """The quickest walk from start to dest that sets foot on no road shut to the player now, or None when there is none."""
        import heapq
        shut = self.shut_roads()
        best, came, queue = {start: 0}, {start: None}, [(0, start)]
        while queue:
            cost, here = heapq.heappop(queue)
            if here == dest:
                route = []
                while here is not None:
                    route.append(here)
                    here = came[here]
                return route[::-1], cost
            if cost > best[here]:
                continue
            for nxt in self.world.neighbors(here):
                if self.shut_stretch(here, nxt, shut):
                    continue
                c = cost + self.world.travel_minutes(here, nxt)
                if c < best.get(nxt, float("inf")):
                    best[nxt], came[nxt] = c, here
                    heapq.heappush(queue, (c, nxt))
        return None

    def barrier_minutes(self, stretches: list[tuple[str, str, int]], barrier: tuple) -> int:
        """How long the walk to the barrier takes: the stretches before the shut one, and the part of it walked before the barrier."""
        i, key = barrier[0], barrier[1]
        a, b, m = stretches[i]
        return max(1, sum(m_ for _, _, m_ in stretches[:i]) + max(1, round(self.closure_fraction(a, b, key) * m)))

    def closure_fraction(self, a, b, key):
        at = R["barrier"]["at"]
        if shared_road.active(self):
            leg = shared_road.closure_leg(self, a, b, key, at)
            if leg:
                return leg[1]
        return roads.barrier_frac(self.world, a, b, key, at)

    def met_closure(self, key: str) -> bool:
        """Has the acting character met this closure at its barrier (so their walks go round it, or are refused before setting out)?"""
        state = self.store.load_world_state() or {}
        return any(e["kind"] == "closed" and e["place"] == key and e["until"] > self.minutes and self.acting in (e.get("met_by") or [])
                   for e in state.get("effects", []))

    def meet_closure(self, key: str) -> None:
        state = self.store.load_world_state() or {}
        for e in state.get("effects", []):
            if e["kind"] == "closed" and e["place"] == key and e["until"] > self.minutes and self.acting not in (e.get("met_by") or []):
                e["met_by"] = list(e.get("met_by") or []) + [self.acting]
        self.store.save_world_state(state)

    def meet_barrier(self, route: list[str], stretches: list, barrier: tuple, text: str, log: list[str], walked: int, goal: str = "",
                     interval=None, passage=None) -> None:
        """The walk comes to where a situation has shut the road: a stop on the road at the barrier, told; the way back open, the way
        on shut until the situation lifts it (no pushing through, as a hazard may be got past), the long way round named when there is
        one."""
        i, key, why = barrier
        a, b, m = stretches[i]
        r = self.world.roads[key]
        B = R["barrier"]
        name = r.name[:1].upper() + r.name[1:]
        stop = self.journey_stop(a, b, self.closure_fraction(a, b, key), m, why, "", f"{name} shut", why)
        ends = list(stop["place"]["connects"])
        stop.update(log=log[-6:], text=text, resume="", bound=goal or route[-1], kind="barrier", tier="normal", barrier=key, behind=ends[0])
        if (self.player.road or {}).get("id") not in stop["place"]["connects"]:
            self.leave_road(stop["id"])                     # the stop they set out from is tidied away, as a road event's is
        self.player.road = stop
        self.ensure_road_place()
        self.enter_from_road(stop["id"])
        crossed = shared_road.acknowledge(self, passage) if passage else ""
        self.meet_closure(key)
        back, onward = self.world.places[ends[0]].name, self.world.places[ends[-1]].name
        happened = (f" On the way (the player has read this already: do not tell it again): {' '.join(log[-4:])}") if log else ""
        event = (f"After {clock.describe_duration(walked)} on foot, the player comes to where {r.name} is shut: {why.rstrip('.')}."
                 f"{' ' + crossed if crossed else ''}{happened} Tell the road, then what bars the way, as it is seen. The way on cannot be passed here while it is "
                 "shut. The scene ends before the player does anything: whether to turn back or go round is theirs.")
        self.narrate(journey_clock.passage(event, interval, self.time_label), text)
        around = self.route_round(stop["id"], route[-1])
        dest = self.world.places[route[-1]].name
        rnd = B["round"].format(dest=dest, time=clock.walk_words(around[1])) if around else B["none"].format(dest=dest)
        console.note(B["meet"].format(onward=onward, back=back, round=rnd))
        self.show_exits()
        self.store.save_player(self.player)

    def finish_journey(self, route: list[str], walk: int, text: str, log: list[str], interval=None, passage=None) -> None:
        dest = route[-1]
        self.enter_from_road(dest)
        crossing = shared_road.acknowledge(self, passage) if passage else ""
        via = [self.world.places[p].name for p in route[1:-1] if p in self.world.places]
        passing = f" They pass through {', '.join(via)} on the way." if via else ""
        named = [r for r in (self.world.road_between(a, b) for a, b in zip(route, route[1:])) if r]
        if named:
            state = self.store.load_world_state() or {}
            marks = [f"On {r.name}: {'; '.join(pulse.road_marks(state, r.id)[-2:])}." for r in named[:2] if pulse.road_marks(state, r.id)]
            passing = f" They travel by {', then '.join(r.name for r in named)}: " + \
                " ".join(r.description for r in named[:2]) + (" " + " ".join(marks) if marks else "") + (passing or "")   # (f540)
        happened = (f" On the way (the player has read this already, back where it happened on the road: do not tell it again or put it "
                    f"here): {' '.join(log[-4:])}") if log else ""      # (f406) a dropped ledger on the road was told again, lying at the hollow
        if walk < 45 and self.quiet_return(log, text):                     # (f349) back somewhere seen, nothing new: a line, and no narrator;
                                                                            # (f413) never after a long walk, which is always told (f408)
            self.weight_hint = None
            line = f"You are back at {self.place.name}." if walk < 15 else f"After {clock.walk_words(walk)}, you are back at {self.place.name}."
            self.flush(text)                                                # anything held back from earlier actions goes first, in order
            console.narrate(line)
            self.remember_narration(line)
        else:
            road = ("Tell the walk itself first (the road, the country it crosses, the light changing over the hours, anyone walking with "
                    "them), so the player feels the journey; then the arrival. " if walk >= 45
                    else "Say little of the road. ")               # (f408) a long walk is felt, a short one is not; (f413) a walk with a
                                                                    # happening on it too (only the happening is not told again), and no length
            from engine import arrival_people, stay
            arrival = arrival_people.resolve(self, self.acting)
            within = " and goes inside" if stay.inside(self) else ""        # (f995) not left standing at the door
            event = (f"After {clock.describe_duration(walk)} on foot, the player arrives at {self.place.name}{within}.{passing}{happened} "
                     f"{crossing + ' ' if crossing else ''}{road}{arrival.directive}{self.brevity()}")
            self.narrate(journey_clock.passage(arrival_people.bind(event, arrival), interval, self.time_label), text)
        self.show_exits()
        if self.arc_arrival():
            return
        if self.has("tracker") is not None and self.place.danger:
            roster = encounters.ensure_roster(self.store, self.world, self.player.location)
            if roster:
                from engine import quarry_evidence
                for species in roster:
                    quarry_evidence.observed_tracks(self, self.acting, species)
                names = ", ".join(self.world.bestiary[r].name.lower() for r in roster)
                console.note(f"You read the signs: tracks, spoor and markings of {names}.")
        self.maybe_encounter(encounters.E["chance_on_arrival"], "As you arrive,")

    # ---------- one event ----------

    def road_company(self) -> list[str]:
        """(f408) Who walks the road with the player, as they must be written."""
        from engine import entities
        try:
            return entities.who_is_who(self)
        except Exception:
            return []

    def bandit_road(self, a: str, b: str) -> bool:
        """Is something about outlaws acting on this road right now - a world event the pulse or a road event made?"""
        state = self.store.load_world_state() or {}
        key = roads.edge_key(self.world, a, b)
        words = R["bandits"]["words"]
        rid = next((r.id for r in self.world.roads.values() if roads.edge_key(self.world, r.from_, r.to) == key), None)
        for e in state.get("effects", []):
            if e.get("kind") == "danger" and e.get("until", 0) > self.minutes and e.get("value", 0) > 0 \
                    and e.get("place") in (key, rid, a, b) and any(w in str(e.get("cause", "")).lower() for w in words):
                return True
        return False

    def road_danger(self, a: str, b: str) -> float:
        key = roads.edge_key(self.world, a, b)
        f = pulse.danger_factor(self.store, key, self.minutes)
        ends = [pulse.danger_factor(self.store, pulse.town_of(self.world, p), self.minutes) for p in (a, b)]
        return f * (sum(ends) / 2) * self.danger_multiplier(b, True)

    def journey_facts(self, route, a, b, walked: int) -> str:
        """(f408) Where the player set out from, where they are bound, the road they are on and how long they have walked."""
        r = self.world.road_between(a, b) or self.world.roads.get(roads.way_key(self.world, a, b))   # (f540's review) from a stop too
        way = r.name if r else f"the way toward {self.world.places[b].name}"
        marks = pulse.road_marks(self.store.load_world_state() or {}, r.id) if r else []      # (f540) what the road carries now
        return (f"set out from {self.world.places[route[0]].name}, bound for {self.world.places[route[-1]].name}; now on {way}, "
                f"{clock.describe_duration(max(5, walked))} into the walk" + (f"; on this road: {'; '.join(marks[-3:])}" if marks else ""))

    def journey_line(self, route, a, b, walked: int) -> str:
        """(f408) The walk before a happening, when the model gave none: where from, where to, by what road, how long."""
        r = self.world.road_between(a, b)
        by = f" by {r.name}" if r else ""                 # (f411) no named road: no "by the way toward Elmshade, bound for Elmshade"
        return (f"You set out from {self.world.places[route[0]].name}{by}, bound for {self.world.places[route[-1]].name}. "
                f"You have been walking {clock.describe_duration(max(5, walked))}.")

    def road_event(self, route, a, b, minutes, frac, text, log, resume: str | None = None, stop_name: str = "", walked: int = 0,
                   goal: str = "", interval=None):
        """`resume` is where a won fight carries on to (default: the walk's goal, else the end of the route); `stop_name` names a stop on
        the road."""
        tier = roads.roll_tier(self.rng)
        wilds = roads.nearby_wilds(self.world, a, b)
        hostile = bool(wilds) and self.rng.random() < min(R["hostile_max"], R["hostile"] * self.road_danger(a, b))
        hit = None
        deterred = camp = False
        BR = R["bandits"]
        from engine import matters
        matter = matters.road_matter(self, a, b, self.rng)                # (f317) the road's happening may be part of a matter nearby
        if hostile:
            wild = self.rng.choice(wilds)
            themed = self.bandit_road(a, b)
            force = "bandit" if self.rng.random() < (BR["themed"] if themed else BR["base"]) else ""
            if matter and matter[2]:
                force = matter[2]                                          # the matter's own creature comes at them
            hit = encounters.roll(self.store, self.world, wild, 1.0, self.rng, force=force)
            high = self.world.places[wild].danger[1]
            if hit and self.deterred(hit[0], high):
                deterred, hostile, hit = True, False, None
            elif not hit or self.temperament(hit[0], high) == "passive":
                hostile, hit = False, None
            if hit and hit[0].id == "bandit" and tier == "rare" and self.rng.random() < BR["camp_chance"]:
                camp = True
                hit[1].append(encounters.add_member(self.world, wild, "bandit_captain", self.rng, "elite",
                                                    f"e{len(hit[1]) + 1}", "bandit captain"))
            if hit and hostile:                                            # (f705) a road ambush is never far above the party
                top = self.player_of(self.acting).character.level + int(R["ambush_above"])
                from engine import combat
                kinds = {f.id: self.world.bestiary.get(f.creature, hit[0]) if getattr(f, "creature", "") else hit[0] for f in hit[1]}
                hit = (hit[0], [combat.fighter_from_creature(kinds[f.id], top, f.rank, f.id, f.name, "far" if f.starts_far else "near")
                                if f.level > top and not getattr(f, "spawn", "") and not getattr(f, "boss", False) else f
                                for f in hit[1]])          # a world event's own spawn is met as it is
        state = self.store.load_world_state()
        near = a if frac < 0.5 else b
        threads = [f"{t['title']} ({self.where_name(t['place']) if t.get('place') in self.world.places else t.get('place', '')})"   # (f423) a name,
                   for t in state.get("threads", []) if t["status"] == "active"][-8:]                                                       # not an id
        group = self.world.locals_group(near)
        lore = " ".join(f.text for f in self.world.lore.values() if group in f.known_by)[:600]
        rkeys = {roads.edge_key(self.world, x.from_, x.to): f"{x.id} ({x.name})" for x in self.world.roads.values()}
        scouted = hostile and self.owns("scout_ahead")
        if hostile:
            from engine.combat import plain_name
            names = ", ".join(sorted({plain_name(e.name) for e in hit[1]}))     # (f696) never the game's tag
            must = f"an ambush by {len(hit[1])} x {hit[0].name.lower()} ({names})"
            if camp:
                must = (f"an ambush at an outlaw camp by the roadside: {len(hit[1])} fighters ({names}) with a captain, "
                        "defending a camp full of stolen goods")
            if scouted:
                must = (f"KIND: sight. The scout sees {len(hit[1])} foes ({names}) ahead on the road without being seen."
                        + (" They are at a camp of outlaws with stolen goods." if camp else "")
                        + " The walk stops before anyone engages or the scout chooses a course.")
        elif deterred:
            must = ("outlaws watching from cover: the player looks far too dangerous, so they hold back and let them pass. "
                    "Not a fight; kind sight. Describe the unseen watchers and the tension, as the player senses it")
        else:
            must = "a happening that is not a fight"
        prize, kind = None, ("sight" if scouted or deterred else "ambush" if hostile else "")
        if not hostile and not deterred:                     # (f411) the engine picks the kind, so they vary
            kinds = R.get("kinds") or {"find": 1, "meeting": 1, "sight": 1, "hazard": 1, "aid": 1}
            kind = self.rng.choices(list(kinds), weights=list(kinds.values()))[0]
            if kind == "sight" and matter and R["matter_meets"]:
                kind = "meeting"                             # (f710) what a matter shows is said by someone: a person met (Q2)
            must += f". KIND: {kind}"
            if kind == "find":                               # (f406) what a find gives is rolled first, and the scene shows that thing
                prize = self.road_prize(tier, a, b)          # (f427) lying there: whether to take it is the player's
                must += (f". What lies here is exactly this: {inv.label(prize)} ({prize.rarity}). The scene shows it where it lies, "
                         "untouched: the player has not picked it up, and nothing there is taken")
            must += STOP_MUST.get(kind, "")
        stops = hostile or kind in R["stops"]                # (f427, review Q2) what the player could act on stops the walk; a sight does not
        if kind == "aid" and stops:
            must += (". If an immediately visible physical predicament holds this traveler here, put that fact alone "
                     "in detail and copy it verbatim to aid_condition. Leave aid_condition empty for a request, "
                     "promise, injury, missing possession, or an obstacle already represented by a world effect.")
        if matter and (hostile or not deterred):
            must += matters.road_lines(matter[0], matter[1], hostile)
        _, sky = weather.describe(self.store.meta.seed, self.minutes)
        journey = self.journey_facts(route, a, b, walked)
        context = {"hostile": hostile and not scouted, "kind": kind, "want_journey": True, "stops": stops, "roles": self.world.invented_roles()}
        if interval is not None:
            journey += f"\nJOURNEY CLOCK: {interval.brief()}"
            context["passage_check"] = interval.check
        try:
            ev = generate(
                "road_event", SYSTEM,
                user(roads.road_text(self.world, a, b), tier, clock.season(self.minutes), clock.period(self.minutes), sky,
                     "; ".join(threads + [h["text"] for h in state.get("history", [])[-3:]]), lore, must,
                     self.world.invented_roles(), ", ".join(rkeys.values()), stops,
                     journey, self.road_company()),
                RoadAidEvent if kind == "aid" and stops else RoadEvent, temperature=0.95, max_tokens=900,
                validation_context=context)
        except LLMError as e:
            console.debug(f"road: nothing happened this time ({e})")
            return None
        console.narrate(ev.journey.strip() or self.journey_line(route, a, b, walked))      # (f408) the road goes by before it happens
        console.ledger(f"On the road - {ev.title}")
        console.narrate(ev.scene)
        log.append(f"{ev.title}: {ev.scene}")
        self.road_effects(ev, tier, a, b, state)
        if matter and (hostile or not deterred):
            matters.road_shown(self, matter[0]["id"], carried=not hostile)
        if kind == "sight" and not hostile and not deterred:
            self.keep_landmark(ev, a, b, frac)                  # (f702) passed by, never lost: after the world above is saved
        if stops:
            role = "" if hostile else ev.meets_role if ev.meets_role in self.world.invented_roles() else \
                R["stop_roles"].get(kind, "") if kind in ("aid", "meeting") else ""      # (f427) someone in need is someone there
            stop = self.journey_stop(a, b, frac, minutes, ev.scene, role, ev.title, ev.detail, stop_name)
            bound = goal or route[-1]                                # (f734) a kept sight's own id: its stop goes when the walk stops short
            stop.update(log=log[-6:], text=text, resume=(bound if resume is None else resume) if hostile else "",
                        bound=bound, kind=kind, tier=tier)
            back, onward = list(stop["place"]["connects"])[0], list(stop["place"]["connects"])[-1]   # (f492) the stop's own ends, real places:
            back, onward = self.world.places[back].name, self.world.places[onward].name               # `a` may be the stop left behind, tidied next
            if camp:
                stop["camp"] = max(1, round(sum(self.world.places[wild].danger) / 2))
            if (self.player.road or {}).get("id") not in stop["place"]["connects"]:      # (f426) never one the new stop is joined to
                self.leave_road(stop["id"])                 # (f423) the stop they stood at is tidied away before the new one: its people too
            self.player.road = stop
            self.ensure_road_place()
            self.enter_from_road(stop["id"])
            if matter and not hostile and role:
                self.hold_road_clue(matter[0]["id"], role, stop["id"])     # (f710) the one met there knows the matter's next clue
            if hostile:
                creature, enemies = hit
                if creature.temperament == "territorial" or self.sees_far():
                    for e in enemies:
                        e.starts_far = True
                if scouted:
                    self.keep_quarry(self.acting, "sight", creature, enemies)
                    self.player_of(self.acting).road["scouted"] = enemies[0].story_id
                    console.note("You saw them before they saw you (Scout Ahead).")
                else:
                    from scenes.combat_scene import CombatScene
                    self.combat = CombatScene.begin(self, creature, enemies, "On the road,")
                    return "fight"
            self.stop_waits(ev, kind, tier, prize)
            console.note(f"You stop here, on the road. Onward to {onward}, or back to {back}.")
            self.show_exits()
            return "stopped"
        return "go"

    def hold_road_clue(self, th_id: str, role: str, at: str) -> None:
        """(f710) Anyone met at a stop a matter's happening made holds that matter's next unfound clue, theirs to tell (f483): in its own
        words when it was meant for one of their trade or for no one, else (another trade's, or a particular person's: a situation's
        evidence names its speaker in npc) as heard, quoted and said whose it is (road.yaml heard_clue),
        never another's words as their own. Not bound to them: walking on, they go with the stop, and it stays findable in town."""
        from engine import matters
        th = next((t for t in (self.store.load_world_state() or {}).get("threads", []) if t["id"] == th_id), None)
        i = matters.next_clue(th) if th else None
        who = next((n.id for n in self.present if n.role == role and n.location == at), "")
        if i is None or not who:
            return
        c = th["clues"][i]
        person = next((x for x in (c.get("holder", ""), c.get("npc", "")) if x and self.store.npc_exists(x)), "")
        meant = self.store.load_npc(person).role if person else c.get("holder", "")
        if not person and (not meant or meant == role):
            matters.hold(self.store, th, i, who, self.minutes)          # meant for one of their trade, or for no one: theirs to say
            return
        trade = meant.replace("_", " ") if meant in self.world.roles else ""
        said = R["heard_clue"].format(who=f"{'an' if trade[:1] in 'aeiou' else 'a'} {trade}" if trade else "someone", text=c["text"].strip())
        matters.hold(self.store, th, i, who, self.minutes, text=said, source="heard")     # a particular person's words, or another trade's

    # ---------- (f702) a sight passed on the road, kept where it was seen ----------

    def road_spot(self, x: str) -> tuple[str, str, float] | None:
        """(a, b, how far from a) of a point on a road (roads.spot)."""
        return roads.spot(self.world, x)

    def keep_landmark(self, ev, a: str, b: str, frac: float) -> None:
        """A sight kept as a landmark of its road: the two real places the road joins, how far along it was seen, and its title (what
        it is; the scene's own words belong to the hour it was seen)."""
        from engine import streams
        sa, sb = self.road_spot(a), self.road_spot(b)
        if not sa or not sb:
            return
        ends = sorted({sa[0], sa[1], sb[0], sb[1]})
        if len(ends) != 2:
            return
        ra, rb = ends
        pos = lambda s: (0.0 if s[0] == ra else 1.0) if s[0] == s[1] else s[2]     # a stop's ends are sorted as the road's are
        here = pos(sa) + frac * (pos(sb) - pos(sa))             # the stretch's own fraction, put on the real road
        margin = float(R["landmark_margin"])
        r = self.world.road_between(ra, rb)
        state = self.store.load_world_state() or {}
        marks = state.get("landmarks", [])
        marks.append({"id": f"sight_{streams.new_id(6)}", "title": ev.title.strip(), "scene": ev.scene.strip(), "a": ra, "b": rb,
                      "frac": round(min(1 - margin, max(margin, here)), 2), "road": r.name if r else "", "minute": self.minutes})
        state["landmarks"] = marks[-int(R["landmarks_kept"]):]
        self.store.save_world_state(state)

    def landmarks(self) -> list[dict]:
        return list((self.store.load_world_state() or {}).get("landmarks", []))

    AIM = re.compile(r"\b(?:to|toward|towards|for|at)\s+(?P<rest>.*)", re.I)

    def landmark_named(self, words: str, seen: bool = True, aimed: bool = False) -> tuple[dict, bool] | None:
        """(the landmark the words name best, whether they name it wholly) or None. Named by its title's own words, all of them for
        wholly; or (f709, with seen) by what was seen there, landmark_scene_words of them at least, and wholly only with its road named
        too. With aimed, what was seen counts only where the line says where it goes (after to / toward / for / at), never in how the
        walk goes ('through the trees to the river'). Never by its road's or its ends' own words, nor common or small words."""
        from engine.candidates import FUNCTION, GENERIC
        from engine.inventory import _stem
        def own(s: str) -> set[str]:
            return {_stem(w) for w in re.findall(r"[a-z]+", (s or "").lower())
                    if len(w) >= 4 and w not in GENERIC and w not in FUNCTION and _stem(w) not in GENERIC and _stem(w) not in FUNCTION}
        said, best, least = own(words), None, int(R["landmark_scene_words"])
        aim = self.AIM.search(words or "") if aimed else None
        toward = own(aim.group("rest")) if aim else (set() if aimed else said)
        for m in self.landmarks():
            road = own(m.get("road", ""))
            ends = set().union(*(own(self.world.places[e].name) for e in (m["a"], m["b"]) if e in self.world.places))
            title = own(m["title"]) - road - ends
            hit = len(title & said)
            n_seen = len((own(m.get("scene", "")) - road - ends - title) & toward) if seen else 0
            if not hit and n_seen < least:
                continue
            whole = bool(title and hit == len(title)) or bool(n_seen >= least and road and road <= said)
            key = (whole, hit, n_seen)
            if best is None or key >= best[1]:
                best = (m, key, whole)
        return (best[0], best[2]) if best else None

    def landmark_way(self, m: dict) -> tuple[dict, int] | None:
        """(the ways the stop at a landmark is joined by, the walk from here) or None: its road's two ends, and the stop the player
        stands at when it is on the same road (walked along, never round by a town)."""
        edge = self.world.path(m["a"], m["b"])
        if not edge:
            return None
        joins = {m["a"]: max(1, round(edge[1] * m["frac"])), m["b"]: max(1, round(edge[1] * (1 - m["frac"])))}
        here = self.player_of(self.acting).location
        spot = self.road_spot(here)
        if spot and spot[0] != spot[1] and {spot[0], spot[1]} == {m["a"], m["b"]}:
            mine = spot[2] if spot[0] == m["a"] else 1 - spot[2]
            joins[here] = max(1, round(edge[1] * abs(mine - m["frac"])))
        if here in joins:
            return joins, joins[here]
        ways = [(found[1] + joins[e]) for e in (m["a"], m["b"]) for found in [self.world.path(here, e)] if found]
        return (joins, min(ways)) if ways else None

    def go_landmark(self, m: dict, text: str) -> None:
        """Back to a sight kept on a road: a stop made where it was seen, joined to the road's ends, and walked to as any journey is
        (the road's happenings, a shut road, a mount, one passage on arrival). A walk stopped on the way leaves no stop behind.
        (f734) The stop stood at is joined to it by a link, which goes with either; a stop made on the way names the sight."""
        way = self.landmark_way(m)
        if way is None:
            self.refuse("You don't know a way there from here.")
            return
        joins, _ = way
        edge = self.world.path(m["a"], m["b"])[1]
        stop = roads.make_stop(self.world, m["a"], m["b"], m["frac"], edge, f"{m['title']} (seen here before, and still here)", "", m["title"])
        stop["place"]["connects"] = {e: joins[e] for e in (m["a"], m["b"])}
        stop.update(log=[], text=text, resume="", bound=m["b"], kind="sight", tier="")
        self.world.add_place(Place(**stop["place"]))
        for e, minutes in joins.items():
            if e not in stop["place"]["connects"]:
                self.world.link(stop["id"], e, minutes)
        me = self.player_of(self.acting)
        self.travel_route(stop["id"], text, goal=m["id"])
        if me.location == stop["id"]:
            me.road = stop                                      # tidied as any stop is, once they walk on
            self.store.save_player(me)
        elif stop["id"] in self.world.places:
            self.world.remove_place(stop["id"])

    # ---------- (f427) what waits at a stop, for the player to do something about ----------

    def stop_waits(self, ev, kind: str, tier: str, prize=None) -> None:
        """Nothing at a stop is settled for the player (the owner, review Q2): a find lies where it is until they pick it up, a hazard
        stands in the way until they decide how to get past it, and someone in need is helped only if the player helps them."""
        from engine import ledger
        road = self.player.road
        if kind == "find" and prize is not None:
            state = self.store.load_place(self.player.location)
            inv.leave_on_ground(state, prize, self.minutes)
            self.store.save_place(state)
            console.ledger(f"Lying here: {inv.label(prize)}.")
            stop = self.world.places[self.player_of(self.acting).location].name
            ledger.add("found", item=prize.uid, of=self.acting, say=f"{inv.label(prize)} was found lying on {stop}.")
            from engine import operation                                     # (f891) left, so a later passage that has it taken is sent back (c102)
            operation.transfer(self.acting, "left", inv.label(prize))
        elif kind == "hazard":
            behind = roads.stop_ends(self.world, road)[0]
            road["hazard"] = {"tier": tier,                         # (f447) what it is and how hard; how to get past is the player's
                              "what": (ev.detail or ev.title).strip(), "behind": behind}       # going back the way they came passes nothing
        elif kind == "aid":
            role = (self.world.places[road["id"]].residents or {})
            who = next((n for n in self.present if n.role in role), None)
            if who is not None:
                road["aid"] = {"who": who.id, "name": who.label(self.acting), "need": (ev.detail or ev.title).strip(), "tier": tier}
                from engine import road_rescue
                road_rescue.establish(self, self.acting, road, who, ev)
                road_rescue.hold_doing(self, self.acting, who, road["aid"])
        self.store.save_player(self.player)

    def perform_road_aid(self, actor_id: str, intent, text: str) -> int | None:
        """Return the time owed for an aid attempt the road handled itself."""
        from engine import actions, road_rescue
        player = self.player_of(actor_id)
        road = player.road
        if not road or road["id"] != player.location:
            return None
        aid = road.get("aid")
        if not aid or aid.get("helped") or (intent.target and intent.target != aid["who"]):
            return None
        offered = None
        selected = False
        default_check = roads.R["condition_default_check"]     # (c210) off, a measuring variant, sends plain help on to the ruling
        if aid.get("condition"):
            offered = road_rescue.option(self, actor_id)
            if not offered or not offered["condition"]:
                return None
            if getattr(intent, "road_option", ""):
                if intent.road_method == "unusual" or not default_check:
                    return None
                selected = True
        if not selected and not self.names_road_aid(actor_id, aid["who"], aid["need"], text):
            return None
        if not offered:
            self.settle_road_aid(road, aid)
            self.store.save_player(player, actor_id)
            return actions.TIME_COST["other"]
        if not default_check:
            return None
        from engine import road_relief
        verdict = road_relief.allowed(self, actor_id, offered, text)
        if verdict is None:
            if not selected and not intent.target:
                intent.target = aid["who"]   # (c210) names_road_aid found the line names the holder alone: it waits as aimed at them
            return None    # (c210) could not be asked: the ruling's path finds the verdict kept and leaves the act waiting
        if verdict is not True:
            return road_rescue.unrelieved(self, actor_id, offered, text)
        return road_rescue.default_attempt(self, actor_id, offered, text)

    def names_road_aid(self, actor_id, holder, need, text):
        from engine import addressing, quirks
        words = " ".join(text.casefold().replace("’", "'").split()).rstrip(".!")
        help_verb = r"(?:help|aid|assist)"
        # (c201) The actual beneficiary must be named by this actor's present deed.
        named = []
        for npc in self.present:
            forms = {form.removeprefix("~").casefold().replace("’", "'") for form in addressing.forms_of(npc, actor_id)}
            name = "(?:" + "|".join(re.escape(form) for form in forms) + ")"
            possessive, objective, subject, _ = quirks.PRONOUNS[entities.GENDER.get(npc.gender, "they")]
            direct = rf"{help_verb} {name}|(?:give|lend) (?:{name} a hand|a hand to {name})"
            approach = rf"(?:go|walk|step) (?:over )?to {name} and (?:i )?{help_verb}(?: (?:them|{objective}))?"
            deed = re.fullmatch(rf"(?:i )?(?:{direct}|{approach})(?: with (.+))?", words)
            if not deed:
                continue
            task = deed[1]
            if task and task not in {"what they need", f"what {subject} needs", "the task at hand"}:
                phrase = re.fullmatch(rf"(?:the|their|{possessive}) ([\w'-]+(?: [\w'-]+)*)", task)
                if not phrase or not re.search(rf"(?<!\w){re.escape(phrase[1])}(?!\w)", need, re.I):
                    continue
                if set(phrase[1].split()).intersection({"and", "or", "if", "unless", "when", "before", "after", "provided"}):
                    continue
            named.append(npc.id)
        return named == [holder]

    def settle_road_aid(self, road, aid):
        from engine import road_aid_writes
        road_aid_writes.authorize_settlement(self, self.acting, aid)
        aid["helped"] = True
        from engine import road_rescue
        road_rescue.release_doing(self, self.acting, aid)
        behind, ahead = roads.stop_ends(self.world, road)                # (f734) never a stop tidied away
        if behind:
            self.road_outcome(type("Aid", (), {"kind": "aid", "check": ""})(), aid.get("tier", "normal"), behind, ahead, behind)
        self.need_deed("road_help")

    def stop_step(self, intent, refused: bool) -> None:
        """After each thing the player does at a stop: was it help for the one in need there, or their own way past the hazard?"""
        road = self.player.road
        if not road or self.player.location != road.get("id") or refused:
            return
        aid = road.get("aid")
        if aid and not aid.get("condition") and not aid.get("helped") and intent.kind in ("give", "use", "ability") and intent.target == aid["who"]:
            self.settle_road_aid(road, aid)
        hz = road.get("hazard")
        if hz and not hz.get("dealt") and intent.kind == "other" and not getattr(intent, "_improv_personal", False):
            hz["dealt"] = True
        self.store.save_player(self.player)

    def leaving_stop(self, route: list[str], text: str) -> None:
        """Setting off from a stop: the hazard ahead is got past (or gone around), and walking past someone in need is seen by the party."""
        road = self.player.road
        if not road or self.player.location != road.get("id") or len(route) < 2:
            return
        hz = road.pop("hazard", None)
        if hz and not hz.get("dealt") and route[1] != hz.get("behind"):
            self.get_past(hz, text)
        aid = road.pop("aid", None)
        if aid and not aid.get("helped"):
            from engine import ledger, road_rescue
            road_rescue.release_doing(self, self.acting, aid)
            ledger.add("departed", name=aid["name"], say=f"The player walked on past {aid['name']}, who needed help ({aid['need']}), "
                                                        "and did not help.")
            self.need_deed("pass_by")
        self.store.save_player(self.player)

    def get_past(self, hz: dict, text: str) -> None:
        """A hazard in the way: gone around (time, no risk) when the player's words say so. (f447) Otherwise they press straight on, and
        that is ruled in the moment like any attempt (engine/ruling.py): what it takes, a skill or an attribute, and how hard, from what
        the hazard is. Nothing about how to get past was named in advance (the owner: "let's have the model stop naming checks"). A
        ruling that there is no pushing through it sends them the long way round; no ruling to be had, the attempt is the act's own."""
        from engine import ruling
        hi = R["hazard"]["delay_minutes"][hz.get("tier", "normal")][1]
        what = hz["what"].rstrip(".")
        r = None
        if not re.search(R["hazard"]["around_words"], (text or "").lower()):
            r = ruling.ask(self, self.acting, f"pressing straight on past {what}", text or "I keep going")
            if r is not None:                        # (f618, f623) what lacking a power means, and what a body can do, are the engine's
                from engine import body
                r = ruling.settled(self, self.acting, r, body.reading(self, self.acting, text or ""))
            if r is None or r.sense != "no":
                self.push_past(hz, r)
                return
        self.advance(hi, exert=True)
        console.ledger(f"There is no pushing straight through {what}: going around costs you {clock.describe_duration(hi)}." if r is not None
                       else f"Going around {what} costs you {clock.describe_duration(hi)}.")

    def push_past(self, hz: dict, r) -> None:
        """(f447) Pressing on past a hazard, as the ruling has it: a plain yes walks on; else the roll its check (or the act's own
        attribute) and how hard decide what it costs."""
        from engine import ruling
        c, rng, tier = self.player.character, self.rng, hz.get("tier", "normal")
        lo, hi = R["hazard"]["delay_minutes"][tier]
        ruled = {"check": r.stakes.check, "hard": r.stakes.hard} if r is not None else {}
        if r is not None and r.sense == "yes" and not ruled["check"]:
            return
        degree, _ = checks.roll(ruling.odds(self, self.acting, "attempt", ruled), rng, c=c)
        console.note(checks.label(ruled.get("check") or "getting past", degree.replace("_", " ")))
        if degree in ("failure", "partial"):
            delay = rng.randint(lo, hi) // (2 if degree == "partial" else 1)
            self.advance(delay, exert=True)
            lost = ""
            if degree == "failure":
                top = pools.maximum(c, "health")
                c.health = max(1.0, pools.current(c, "health") - top * R["hazard"]["health_loss_pct"][tier] / 100)
                lost = " and you come away bruised"
            console.ledger(f"Getting past costs you {clock.describe_duration(delay)}{lost}.")

    # ---------- what an event does ----------

    def road_effects(self, ev, tier, a, b, state) -> None:
        t = self.minutes
        near = a if self.rng.random() < 0.5 else b
        if ev.news.strip():
            pulse.add_news(state, ev.news, near, t, ["everyone"], certainty="they say")
        lim_v, lim_d = R["danger_effect"]["max_value"][tier], R["danger_effect"]["max_days"][tier]
        for e in ev.effects:
            if e.kind == "fact" and e.text:
                pulse.add_news(state, e.text, near, t, [g for g in e.groups if g in self.world.knowledge_groups] or ["everyone"], certainty="they say")
            elif e.kind == "mark" and e.place in self.world.places and e.text and not self.world.places[e.place].danger:
                ps = self.store.load_place(e.place)
                ps.marks = (ps.marks + [e.text])[-12:]
                self.store.save_place(ps)
            elif e.kind == "lead" and e.text:
                from engine import discovery
                spot = e.place if pulse.known(self.world, e.place) else near
                data = self.store.load_discoveries()
                if discovery.add_lead(data, spot, e.text, t, self.rng):
                    self.store.save_discoveries(data)
                    pulse.add_news(state, e.text, spot, t, ["everyone"], certainty="they say")
            elif e.kind == "danger" and e.value:
                key = e.place if e.place in self.world.roads else roads.edge_key(self.world, a, b)
                worldstate.add_effect(state, {"kind": "danger", "place": key, "value": max(-lim_v, min(lim_v, e.value)),
                                         "until": t + max(1, min(lim_d, e.days or 3)) * 1440, "cause": ev.title})
        self.store.save_world_state(state)

    def road_prize(self, tier, a, b):
        """What a find on this road gives: rolled before the scene is written, so the scene shows the thing taken (f406: a road's find
        told of a dropped clerk's ledger, and the player took wool slippers)."""
        c = self.player.character
        rng = self.rng
        wilds = roads.nearby_wilds(self.world, a, b)
        level = max(1, round(sum(self.world.places[wilds[0]].danger) / 2)) if wilds else max(1, c.level // 2)
        level = min(level, max(1, c.level))
        rolls = R["find"]["rarity_rolls"][tier]
        best = max((loot.roll_rarity(rng) for _ in range(rolls)), key=RARITY.index)
        floor = R["find"]["rare_min"] if tier == "rare" else "common"
        return loot.make_drop(level, max(best, floor, key=RARITY.index), rng, loot.keeps_companions(c))

    def road_outcome(self, ev, tier, a, b, near, prize=None) -> None:
        """(f427) What helping someone in need on the road brings: coin pressed on them for their trouble, and the nearest town hears.
        Only when the player has helped (stop_step); a find and a hazard are never settled here any more, they wait for the player."""
        c = self.player.character
        if ev.kind != "aid":
            return
        lo, hi = R["aid"]["coins"][tier]
        wilds = roads.nearby_wilds(self.world, a, b)              # (f426) the land's level, as the find's prize reckons it (road_prize)
        level = min(max(1, round(sum(self.world.places[wilds[0]].danger) / 2)) if wilds else max(1, c.level // 2), max(1, c.level))
        pay = self.rng.randint(lo, hi) * max(1, level // 4)
        if pay:                                                    # (f803) one purse: told, the help's passage names no coin
            purse.move(c, pay, "reward", say=f"The one the player helped on the road has pressed {money.words(pay)} on them for their "
                                             "trouble; it is settled.")
        town = pulse.town_of(self.world, near)
        if not self.world.places[town].danger:
            state = self.player_of(self.acting)
            key = self.standing_account(town)
            state.reputation[key] = max(-100, min(100, state.reputation.get(key, 0) + R["aid"]["reputation"][tier]))
        console.ledger("You're paid for your trouble, and word of your help gets around.")
        self.store.save_player(self.player)

    # ---------- after a fight on the road ----------

    def road_fight_over(self, outcome: str) -> None:
        road = self.player_of(self.acting).road
        if not road or road.get("scouted"):
            return
        if outcome == "victory" and road.get("camp"):
            self.loot_camp(road.pop("camp"))
        if outcome == "victory" and road.get("resume"):
            road["log"] = (road.get("log", []) + [f"{road.get('title') or 'On the road'}: the player fought it out there, won, and went on."])[-6:]
            road["won"] = True                                 # (f758) the walk goes on from the saved road once nothing waits on the player (walk_due)
            return
        road["resume"] = ""                                    # (f736) a defeat ends the walk; the waking's enter tidies the stop (leave_road)

    def loot_camp(self, level: int) -> None:
        """The spoils of a bandit camp: coin and good gear, left behind when the outlaws fall."""
        B = R["bandits"]
        rng, c = self.rng, self.player.character
        coins = rng.randint(*B["camp_coins_per_level"]) * level
        purse.move(c, coins, "loot", say="")                       # (f803) the camp's own row below tells the coin with the find
        best = max((loot.roll_rarity(rng) for _ in range(B["camp_rarity_rolls"])), key=RARITY.index)
        item = loot.make_drop(level, max(best, "uncommon", key=RARITY.index), rng, loot.keeps_companions(c))
        left = inv.add(self.pack, item, self.pack_slots())
        console.note(f"You search the camp. Stolen coin: {money.fmt(coins)}. " +
                     (f"You also take {inv.label(item)}." if left is None else f"There's {inv.label(item)} too, but your pack is full."))
        from engine import ledger                                           # (f417)
        ledger.add("gained" if left is None else "left", item=item.uid, of=self.acting,
                   say=f"In the outlaws' camp the player found stolen coin and {inv.label(item)}" + (", and took both." if left is None
                       else "; the player took the coin; their pack was full."))
        self.store.save_player(self.player)

    def walk_due(self) -> bool:
        """(f758) Whether a won road fight's walk goes on now (f417): the saved road says where (its `resume`, marked `won`), and
        neither a fight nor a question the world asked (who yielded, or any other) waits on the player."""
        road = self.player_of(self.acting).road or {}
        if not (road.get("won") and road.get("resume")) or self.combat:
            return False
        return self.store.load_question(self.acting) is None

    def resume_road(self) -> None:
        road = self.player_of(self.acting).road or {}
        dest, text = road.get("resume", ""), road.get("text", "")
        road["resume"] = ""                                 # (f758) spent here, whatever comes of the walk
        road.pop("won", None)
        from engine import budget, told as told_
        where = self.walk_name(dest)
        if not where:                                       # (f734) nowhere the map or the kept sights know: the walk waits, the ways shown
            self.show_exits()
            return
        if not budget.room_for_passage():                   # (f711) the arrival could not be told: the walk waits for the player
            console.note(told_.say("walk_held", self.store.meta.turn, place=where))
            return
        console.note("You get your breath back and carry on.")
        self.walk_to(dest, text)

    def walk_name(self, dest: str) -> str:
        """(f734) What a walk to `dest` (a place's id, or a kept sight's) is told as: the place's name, the sight's title, or '' when
        neither is known, so an id is never shown."""
        mark = next((m for m in self.landmarks() if m["id"] == dest), None)
        if mark is not None:
            return mark["title"][:1].lower() + mark["title"][1:]
        return self.world.places[dest].name if dest in self.world.places else ""

    def walk_to(self, dest: str, text: str, summary: str = "") -> bool:
        """(f734) A walk by id, as the Places pane and a walk taken up again after a road fight name it: a kept sight is walked to as one
        (its stop made again), a place on the map as any walk is. False for anything else, which is never walked to."""
        mark = next((m for m in self.landmarks() if m["id"] == dest), None)
        if mark is not None:
            self.go_landmark(mark, text)
            return True
        if dest not in self.world.places:
            return False
        self.on_move(ActionIntent(kind="move", destination=dest, summary=summary), text)
        return True
