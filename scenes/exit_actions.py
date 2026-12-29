"""Leaving a place by a road, a gate or a compass direction without knowing where it ends, and the places a player learns of.
The rules (which roads leave where, forks, matching the player's words) are in engine/exits.py; this is the play of it."""
import re
from functools import lru_cache

from engine import candidates, clock, exits, features, journey_clock, mapview, questions, roads
from engine.roads import R
from llm.gateway import LLMError
from scenes import shared_road
from ui import console

SETTLEMENTS = ("city", "town", "village")
KNOWS = {"innkeeper": 5, "server": 4, "merchant": 5, "caravan_master": 6, "scout": 5, "guild_clerk": 4, "guild_contractor": 4, "guild_master": 4,
         "watch_captain": 4, "guard": 4, "royal_guard": 4, "quartermaster": 4, "bargeman": 5, "dockhand": 4, "fisher": 3, "hunter": 3,
         "trapper": 3, "elder": 4, "loremaster": 5, "relic_dealer": 4, "courtier": 3, "noble": 3}


@lru_cache(maxsize=512)
def _spelled(name: str) -> re.Pattern:
    """(f1061) A place's name as prose and talk write it. A word the name capitalises needs its capital ("the first hall you come to" is not
    the First Hall), or stands all in capitals, as on a sign; its other words are read in any case."""
    word = lambda w: re.escape(w).replace("'", "['’]")
    return re.compile(r"\b" + r"\s+".join(f"(?i:{word(w)})" if w.islower() else f"(?:{word(w)}|{word(w.upper())})"
                                          for w in name.removeprefix("the ").split()) + r"\b")


class ExitActions:
    from scenes.intercepts import Intercept as _I
    INTERCEPTS = (_I("exit", 100, "exit_request", "a way out of town by road, gate or compass direction"),)

    def here_top(self) -> str:
        w = self.world
        here = self.player.location if self.player.location in w.places else next(
            (v for v in reversed(self.player.visited) if v in w.places), "")
        return mapview.top_of(w, here) if here else ""

    def known_places(self) -> set[str]:
        been, heard = mapview.known(self.world, self.player.visited, self.player.location, self.player.heard)
        return been | heard

    # ---------- the roads out ----------

    def road_rows(self) -> list[dict]:
        """The ways out of here that lead somewhere the player does not know yet (the ones to known places are listed as those places)."""
        top = self.here_top()
        if not top or self.player.delve:
            return []
        known = self.known_places()
        rows = []
        for gp in exits.groups(self.world, top):
            if all(m["to"] in known for m in gp["members"]):
                continue
            rows.append({"dir": gp["dir"], "name": gp["label"][0].upper() + gp["label"][1:], "named": gp["named"]})
        return rows

    def exit_request(self, text: str) -> bool:
        """'I head out the east gate', 'take the Red Road': leave that way. True if this line was a way out."""
        top = self.here_top()
        if not top or self.player.delve or self.combat or self.way_in_quotes(text):
            return False
        whole = self.own_deeds(text, quoted=True)        # (f654) words told to someone are no way out
        gp, why = exits.match(self.world, top, whole)
        named = self.landmark_named(whole, aimed=True) if gp or why else None
        if named is not None and named[1]:               # (f709) down a road to a thing kept on it, named wholly: there, not the far end
            self.go_landmark(named[0], text)
            return True
        if gp:
            self.leave_by(gp, text)
            return True
        if why and self.world.places[top].type in SETTLEMENTS:
            self.refuse_way(why)
            return True
        return False

    def ways_open(self) -> bool:
        """(f812) May a move leave by a way out of here? A road stop, a dungeon and a fight keep their own rules of movement."""
        me = self.player_of(self.acting)
        return features.walked_to(self.world.places.get(me.location)) and not me.delve and not self.combat

    def way_in_quotes(self, text: str) -> bool:
        """(f992) Would the line name another way out of here, or none, with its quoted words taken out? Whether they are the player's way or
        words said is the reader's to tell: the exit rule leaves such a line, and the reader is shown the ways out for it (ways_shown).
        Behind interpret.yaml quoted_ways_to_reader."""
        if not candidates.I["quoted_ways_to_reader"]:
            return False
        top, whole, deeds = self.acting_top(), self.own_deeds(text, quoted=True), self.own_deeds(text)
        return whole != deeds and exits.match(self.world, top, whole) != exits.match(self.world, top, deeds)

    def rule_walked(self, text: str) -> bool:
        """(f992) A line left to the reader for its quoted words, by which the exit rule walked out before: no repair of a walk saw it."""
        return self.way_in_quotes(text) and exits.match(self.world, self.acting_top(), self.own_deeds(text, quoted=True))[0] is not None

    def ways_shown(self, text: str) -> bool:
        """(f881, f992) Is the reader shown the ways out of here for this line?"""
        return self.ways_open() and (candidates.I["ways_out_shown"] or self.way_in_quotes(text))

    def way_chosen(self, dest: str, text: str) -> bool:
        """(f992) Is this destination a way out the reader was shown for this line? No repair reads such a walk as a step inside the place."""
        return self.ways_shown(text) and exits.way_named(self.world, self.acting_top(), dest)[0] is not None

    def acting_top(self) -> str:
        """(f992) The top-level place the acting character stands in."""
        return mapview.top_of(self.world, self.player_of(self.acting).location)

    def refuse_way(self, why: str) -> None:
        """(f880) No way out by those words: why, then the roads out of here, one list for the shortcut and a move."""
        rows = ", ".join(f"{r['dir']} ({r['name'].lower()})" for r in self.road_rows())
        self.refuse(why + (f" Roads out of here: {rows}." if rows else ""))

    def leave_named_way(self, dest: str, text: str) -> bool:
        """(f880) A move whose destination is a way out of here (a road's id or whole name, the pane's label for a way, a whole compass
        word) leaves by it, as the pane's road button does; a road that leaves from elsewhere is refused. True if the move was answered."""
        me = self.player_of(self.acting)
        if not self.ways_open():
            return False
        if any(exits.plain(e.name) == exits.plain(dest) for e in features.here(self.store, me.location)):
            return False                                  # (f880) a known part named exactly so comes first; a shared word is no name
        if self.fresh_trail() and self.toward_trail(dest, text):
            return False                                  # (f381) fresh signs that way are followed first
        top = mapview.top_of(self.world, me.location)
        been, heard = mapview.known(self.world, me.visited, me.location, me.heard)
        gp, member, why = exits.way_named(self.world, top, dest, been | heard)
        if gp is None and not why:
            gp, _ = exits.match(self.world, top, dest)    # (f1047) "the east gate", "the north road": the reader's words, never the line's
        if gp is None and not why:
            return False
        named = self.landmark_named(f"{dest} {self.own_deeds(text, quoted=True)}", aimed=True)
        if named is not None and named[1]:               # (f709) a thing kept on that road, named wholly: there, as exit_request does
            self.go_landmark(named[0], text)
            return True
        if gp is None:
            if exits.plain(dest) in exits.SECTORS and self.world.places[top].type not in SETTLEMENTS:
                return False                              # (f880) in the wild a direction with no road explores
            self.refuse_way(why)
            return True
        self.leave_by(gp, text, member)
        return True

    def own_deeds(self, text: str, quoted: bool = False) -> str:
        """(f654) The line less the words said to someone here ("I tell the guard the road north is clear"): the clauses said to no one,
        and the player's own part of those said to someone ("I tell Hollis goodbye and head out the north gate").
        (f992) Words in quotes are no deed of the player's and are left out; quoted=True keeps them, for the names they may hold."""
        from engine import addressing
        forms = addressing.addressed(text or "", self.addressees_here()).by_forms       # (f841) asked apart: the line census follows clauses only from a call looped directly
        spoken = {a.clause: a.mine for a in addressing.addressed(text or "", self.addressees_here())}
        if forms:
            spoken = {}                                  # (f841) said to someone only by f841's forms: the line whole, as the leaving read it before
        return " . ".join(spoken.get(c, c) for c, q in addressing.parts(text or "") if (quoted or not q) and spoken.get(c, c))

    def goroad_click(self, text: str, back_to: str = "places") -> None:
        """The pane's hidden command:  #goroad <direction>  (#maproad from the map pane, which redraws the map instead of the places list)"""
        parts = text.split()
        d = parts[1] if len(parts) > 1 else ""
        gp = next((g for g in exits.groups(self.world, self.here_top()) if g["dir"] == d), None)
        if not gp:
            console.action_result("There is no road that way.")
        else:
            start = self.player_of(self.acting).location
            self.leave_by(gp, f"I head {d}.")
            self.halted = False
            self.travel_action_result(start, direction=d)
        if not self.combat:
            if back_to == "map":
                with console.scope("#map"):
                    self.show_map()
            else:
                with console.scope("#exits"):
                    self.show_places()

    def fork_text(self, gp: dict, top: str) -> str:
        """What the model is asked to describe at a fork: the branches by their road names and terrain, never by where they go."""
        names = sorted(p.name for p in self.world.places.values() if not p.parent)

        def scrub(t: str) -> str:
            for n in sorted(names, key=len, reverse=True):
                t = re.sub(re.escape(n.replace("the ", "", 1)), "somewhere ahead", t, flags=re.I)
            return t
        lines = []
        for m in gp["members"]:
            desc = scrub(m["road"].description) if m["road"] else "an ordinary track"
            lines.append(f"  - {exits.option_label(m)}: {desc}")
        return ("The player has walked a while along the road leaving {town} to the {d}, and the road forks. "
                "Describe the fork: how each branch looks from here (the ground, the traffic, the weather), "
                "using only the notes below. Do NOT name any town or place, and do not say where any branch ends.\n"
                "BRANCHES:\n{lines}").format(town=self.world.places[top].name, d=gp["dir"], lines="\n".join(lines))

    def fork_walk(self, gp: dict, top: str, fork: int, text: str, tell_fork: bool = False) -> int | None:
        """Walk the shared stretch to the fork. It rolls road events like any other trip. Returns how many happened,
        or None if one stopped the player on the road (a fight, or a big event)."""
        found = self.world.path(top, gp["members"][0]["to"])
        route = found[0] if found else []
        legs = roads.plan_legs(fork)
        quiet = getattr(self, "journey_event_factor", 1.0)
        log: list[str] = []
        done = events = 0
        since = self.minutes
        for leg in legs:
            self.advance(leg, exert=True)
            done += leg
            if len(route) < 2 or events >= R["max_per_trip"] or fork < R["min_edge_minutes"]:
                continue
            if self.rng.random() >= R["chance_per_leg"] * quiet:
                continue
            if self.shut_on(route[:2]) and self.has("wayfinder") is None:
                continue                                    # (f541's review) nothing happens on a shut road: its barrier is met in travel_route
            a, b = route[0], route[1]
            m = max(1, self.world.travel_minutes(a, b))
            interval = journey_clock.span(since, self.minutes)
            outcome = self.road_event(route, a, b, m, min(0.95, done / m), text, log, resume="",
                                      stop_name=f"the road out of {self.world.places[top].name}",
                                      **({"walked": done, "interval": interval} if interval else {}))
            if outcome:
                events += 1
                since = self.minutes
            if outcome in ("stopped", "fight"):
                return None
        if tell_fork:
            try:
                interval = journey_clock.span(since, self.minutes)
                self.narrate(journey_clock.passage(self.fork_text(gp, top), interval, self.time_label), text)
            except LLMError:
                self.tell(f"The road forks ahead: {', or '.join(exits.option_label(m) for m in gp['members'])}.")
        return events

    def leave_by(self, gp: dict, text: str, member: dict | None = None) -> None:     # (f880) member: the road a move named, taken at a fork
        top = self.here_top()
        members = gp["members"]
        if len(members) == 1:
            self.travel_route(members[0]["to"], text)
            return
        fork = gp["fork_minutes"]
        if shared_road.active(self):
            fork = shared_road.fork_distance(self, top, gp)
        self.end_conversation()
        events = self.fork_walk(gp, top, fork, text, tell_fork=True) if fork else 0
        if events is None:
            return                                    # something on the road stopped the walk before the fork
        named = exits.pick(gp, text)
        if candidates.I["quoted_ways_to_reader"] and named != exits.pick(gp, self.own_deeds(text)):
            named = None                              # (f992) named only by words quoted or said to somebody: the fork is asked about
        chosen = member or named                      # (f395) the road the line already named: a night took the left fork after
        if chosen:                                    # the player named the Cairn Road, because only the answers to the question were read
            console.note(f"You take {exits.option_label(chosen)}.")
            self.travel_route(chosen["to"], text, already=fork, events=events)
            return
        self.ask_next("fork", "The road forks: " + "; ".join(exits.option_label(m) for m in members) + ". Which way?",
                      top=top, dir=gp["dir"], text=text, events=events, tries=0,
                      **({"walked": fork} if shared_road.active(self) else {}))

    def on_answer_fork(self, asked: dict, text: str):
        """(f460) The answer at a fork: a road named or pointed at is taken (the walk out already made: already=fork), 'back' turns back
        (the player's choice, not a refusal, f416), and a line that names no road is asked again, then after questions.TRIES of those
        the nearest road is taken, as the loop it replaces did. The fork is found again from the world: a road is not JSON."""
        d = asked["data"]
        gp = next((g for g in exits.groups(self.world, d["top"]) if g["dir"] == d["dir"]), None)
        if gp is None or len(gp["members"]) < 2:
            return None
        members, fork = gp["members"], d.get("walked", gp["fork_minutes"])
        if exits.wants_back(text):
            self.advance(fork, exert=True)
            console.note("You turn back and walk the way you came.")
            return True
        chosen = exits.pick(gp, text)
        if chosen is None:
            tries = d.get("tries", 0) + 1
            if tries < questions.TRIES:
                self.ask_next("fork", "Which fork? " + "; ".join(exits.option_label(m) for m in members) + ", or turn back.", **{**d, "tries": tries})
                return True
            chosen = members[0]
        console.note(f"You take {exits.option_label(chosen)}.")
        self.travel_route(chosen["to"], d["text"], already=fork, events=d.get("events") or 0)
        return True

    # ---------- what the player has heard of ----------

    def hear(self, place_id: str, how: str = "") -> bool:
        """The player has learned of a place. True if it is new to them. Nothing is printed here: the places heard of in a turn are told
        once, together, at the turn's end (heard_flush), as a ledger line rather than a note in the story's column - the person who named
        the place was just read, and the map marks it."""
        top = mapview.top_of(self.world, place_id)
        if top not in self.world.places or top in self.known_places():
            return False
        self.player.heard.append(top)
        self.__dict__.setdefault("_heard_now", []).append(self.world.places[top].name)
        return True

    def heard_flush(self) -> None:
        """One quiet line for the places first heard of this turn, if any: 'Heard of: the Greywood, Greyhollow and Ironvein (on your map).'"""
        names = self.__dict__.pop("_heard_now", [])
        if not names:
            return
        shown = ", ".join(names[:-1]) + (" and " if len(names) > 1 else "") + names[-1]
        console.ledger(f"Heard of: {shown} (on your map).")

    def hear_names(self, text: str) -> None:
        """Whoever names a place aloud has told the player of it, and so has the story (f1061)."""
        for p in self.world.places.values():
            if not p.parent and len(p.name.removeprefix("the ")) >= 4 and _spelled(p.name).search(text or ""):
                self.hear(p.id)

    def tell(self, text: str) -> None:
        """(f1061) Words of the story that the narrator is not shown again (remember_narration): told, and the places they name heard of."""
        console.narrate(text)
        self.hear_names(text)

    def sync_heard(self) -> None:
        """A contract or request that names a place is a place the player has heard of."""
        for q in self.player.quests:
            pid = q.get("place")
            if pid and pid in self.world.places:
                self.hear(pid)

    def local_knowledge(self, npc) -> list[str]:
        """The places near their town that this person would know, as a line for their conversation. A traveller knows more than a farmer."""
        g = mapview.graph(self.world)
        top = mapview.top_of(self.world, npc.location)
        near = sorted(g.get(top, {}).items(), key=lambda kv: (kv[1], kv[0]))[:KNOWS.get(npc.role, 2)]
        if not near:
            return []
        bits = []
        for pid, minutes in near:
            m = next((m for gp in exits.groups(self.world, top) for m in gp["members"] if m["to"] == pid), None)
            way = f"to the {exits.sector_of(m['bearing'])}, " if m else ""
            bits.append(f"{self.world.places[pid].name} ({way}{clock.walk_words(minutes)})")            # (f349) as a local says it
        return ["PLACES AROUND HERE THAT YOU KNOW OF (mention them only if the player asks about the area, the roads, or where to go; "
                "never add places that are not listed): " + "; ".join(bits)]
