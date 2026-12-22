"""Dungeons in play: pressing on through chambers, traps, caches, quiet rooms, bosses, leaving and respawning."""

import random

from engine import combat, dungeons, items, loot, money, purse, quarry_evidence
from engine import field as _field
from ui import console
from engine.names import cap_first                      # (f422) a capital first letter, the rest as written

D = dungeons.D


class DungeonActions:

    # ---------- the dungeons of this campaign ----------

    def ensure_dungeons(self) -> None:
        """Make a dungeon beneath each dangerous wild place, remake any that are due, and put entrances on the map."""
        known = {d["place"]: d for d in self.store.load_dungeons()}
        made = set()
        for place in [p for p in self.world.places.values() if p.danger and p.type != "dungeon"]:
            if place.danger[1] < D["min_zone_level"] or place.id in dungeons.FIXED_PLACES:
                continue
            d = known.get(place.id)
            if d is not None and dungeons.due_for_respawn(d, self.minutes) and \
                    (self.combat or (self.player.delve and self.player.delve.get("dungeon") == d["id"])):
                continue  # never remake a dungeon while the player is inside it or fighting
            if d is None or dungeons.due_for_respawn(d, self.minutes):
                fresh = dungeons.generate(place, self.world, f"{self.store.meta.seed}:{place.id}:{self.minutes}", self.minutes)
                if not fresh:
                    continue
                if d is not None:
                    if self.player.delve and self.player.delve.get("dungeon") == d["id"]:
                        self.player.delve = None
                        console.note(f"{cap_first(d['name'])} has shifted and been remade. Your progress there is gone.")
                    fresh["entrance"] = d["entrance"]
                    quarry_evidence.release_fighter(self.store, d.get("surviving_boss"))
                    for saved in d.get("remaining_guards", []):
                        quarry_evidence.release_fighter(self.store, saved)
                    self.void_dungeon_contracts(d["id"], fresh)
                known[place.id] = fresh
                made.add(place.id)
        if made:
            self.store.save_dungeons(list(known.values()))
        self.place_dungeons(known.values(), made)

    def place_dungeons(self, known, made=()) -> None:
        """Each dungeon's entrance and its way on the map (f451: through the campaign's world). (f733) The read half restore_map puts
        back at every open; a dungeon made or remade here (`made`, by the place above it) replaces the entrance the map held."""
        for d in known:
            if d["place"] not in self.world.places:
                continue                        # (f733) its place gone from the data: left off, as a home or a find is, so the save opens
            if d["entrance"] not in self.world.places or d["place"] in made:
                self.world.add_place(dungeons.entrance_place(d, self.world), replace=True)
            self.world.link(d["place"], d["entrance"], 10)

    def dungeon_here(self) -> dict | None:
        return next((d for d in self.store.load_dungeons() if d["entrance"] == self.player.location), None)

    def save_dungeon(self, d: dict) -> None:
        all_d = [x if x["id"] != d["id"] else d for x in self.store.load_dungeons()]
        self.store.save_dungeons(all_d)

    def show_dungeon(self) -> None:
        d = self.dungeon_here() or next((x for x in self.store.load_dungeons() if x["place"] == self.player.location), None)
        if not d:
            console.note("There's no dungeon here.")
            return
        days = max(0, (d["made"] + D["respawn_days"] * 1440 - self.minutes) // 1440)
        cf, cc = d["cleared"]
        sense = self.owns("arcane_echoes") or (self.owns("spirit_guide") and self.companion_here())
        floors = []
        for i, fl in enumerate(d["floors"]):
            n = len(fl["chambers"])
            done = n if i < cf else (cc + 1 if i == cf else 0)
            row = {"n": i + 1, "letter": fl["letter"], "done": done, "total": n, "boss": i == len(d["floors"]) - 1}
            if sense:
                kinds = sorted({self.world.bestiary[ch["creature"]].name.lower() for ch in fl["chambers"] if ch["kind"] == "fight"})
                traps = sum(ch["kind"] == "trap" for ch in fl["chambers"])
                row["sense"] = (", ".join(kinds) or "nothing living") + (f"; {traps} trap(s)" if traps else "")
            floors.append(row)
        delve = self.player.delve if self.player.delve and self.player.delve.get("dungeon") == d["id"] else None
        if console.panel("dungeon", {"name": d["name"], "theme": d["theme"], "beneath": self.world.places[d["place"]].name, "remade_days": days,
                                     "floors": floors, "on_floor": (delve["floor"] + 1) if delve else 0}):
            return
        console.note(f"{d['name'].upper()}: a {d['theme']} beneath {self.world.places[d['place']].name}. "
                     f"Remade in {days} days.")
        for i, fl in enumerate(d["floors"]):
            n = len(fl["chambers"])
            done = n if i < cf else (cc + 1 if i == cf else 0)
            boss = " · boss" if i == len(d["floors"]) - 1 else ""
            console.note(f"  floor {i + 1} [{fl['letter']}]: {done}/{n} chambers cleared{boss}")
            if self.owns("arcane_echoes") or (self.owns("spirit_guide") and self.companion_here()):
                kinds = sorted({self.world.bestiary[ch["creature"]].name.lower() for ch in fl["chambers"] if ch["kind"] == "fight"})
                traps = sum(ch["kind"] == "trap" for ch in fl["chambers"])
                console.note(f"      you sense: {', '.join(kinds) or 'nothing living'}" + (f"; {traps} trap(s)" if traps else ""))

    # ---------- moving through ----------

    def on_delve(self, intent, text: str) -> None:
        d = self.dungeon_here()
        if not d:
            self.no_record(intent, text, "You need to be at a dungeon's entrance to go down.")      # (f1006) no dungeon here at all
            return
        nxt = dungeons.next_chamber(d)
        last = len(d["floors"]) - 1
        boss_room = (last, len(d["floors"][last]["chambers"]) - 1)
        returning = d.get("surviving_boss") if nxt in (None, boss_room) else None
        if returning:
            nxt = boss_room
        if nxt is None:
            days = max(0, (d["made"] + D["respawn_days"] * 1440 - self.minutes) // 1440)
            self.refuse(f"{cap_first(d['name'])} is cleared to the bottom. It will be remade in {days} days.")
            return
        f, c = nxt
        floor = d["floors"][f]
        chamber = floor["chambers"][c]
        if not self.player.delve:
            where = "the first chamber" if (f, c) == (0, 0) else f"floor {f + 1}, where you left off"
            console.note(f"You descend into {d['name']} and make your way to {where}.")
        self.player.delve = {"dungeon": d["id"], "floor": f, "chamber": c, "rest": False}
        self.ensure_light(d)
        self.advance(10, exert=True)
        label = f"Floor {f + 1} [{floor['letter']}], chamber {c + 1} of {len(floor['chambers'])}"
        kind = chamber["kind"]
        if kind == "fight" and not chamber.get("boss") and self.shadow_active():
            self.use_shadow()
            creature = self.world.bestiary[chamber["creature"]]
            console.note(label)
            console.note(f"You slip past the {creature.name.lower()} unseen. There's no fight, and no spoils.")
            self.narrate(f"The player, unseen, slips past the {creature.name.lower()} in a chamber of {d['name']} and goes on. "
                         f"Describe how they pass them without being noticed, fitting a {d['theme']}.", text)
            self.chamber_cleared(d, f, c)
            return
        if kind == "fight":
            creature = self.world.bestiary[chamber["creature"]]
            rank = "boss" if chamber.get("boss") else "normal"
            foes = []
            for i in range(chamber["count"]):
                name = chamber.get("name") or (d["boss_name"] if rank == "boss" else creature.name.lower() + (f" {i + 1}" if chamber["count"] > 1 else ""))
                foes.append(combat.fighter_from_creature(creature, chamber["level"], rank, f"e{i + 1}", name, "near"))
            if returning or "remaining_guards" in d and nxt == boss_room:
                from engine import mercy
                asleep = mercy.sleepers(self.store, self.minutes)
                saved = ([returning] if returning else []) + d.get("remaining_guards", [])
                occupants = [fighter for row in saved if (fighter := quarry_evidence.returning_fighter(self.store, row))]
                if returning and returning.get("ref") in asleep:
                    console.note(f"{cap_first(d['boss_name'])} lies unconscious here.")
                foes = [fighter for fighter in occupants if fighter.quarry_ref not in asleep]
                if not foes:
                    if not occupants:
                        console.note("The master is no longer guarding this chamber.")
                    self.chamber_cleared(d, f, c, boss_dead=bool(d.get("boss_slain")))
                    return
                creature = self.world.bestiary[foes[0].creature]
            from scenes.combat_scene import CombatScene, purpose
            console.note(label + (". The master of this place waits here." if any(foe.rank == "boss" for foe in foes) else ""))
            self.combat = CombatScene.begin(self, creature, foes, f"In the {d['theme']}'s depths ({label.lower()}),",
                                            big="lair" if rank == "boss" else "",
                                            purpose=purpose(self, "dungeon", dungeon=d["id"], floor=f, chamber=c, made=d["made"]))
            return
        console.note(label)
        if kind == "trap":
            degree = "success" if (self.has("trap_sense") is not None or self.scouted_here(d, f, c) or chamber.get("disarmed")) \
                else self.resolve("perception")
            pct = {"strong success": 0, "success": 0, "partial": D["trap"]["damage_partial"]}.get(degree, D["trap"]["damage_failure"])
            c_ = self.player.character
            from engine import pools
            hurt = round(pools.maximum(c_, "health") * pct / 100 * (1 - (self.has("warded") or 0) / 100))
            c_.health = max(1, pools.current(c_, "health") - hurt)
            what = "spots the trap and steps around it" if not pct else f"springs a trap and is hurt ({hurt} damage)"
            self.narrate(f"The player enters a chamber of {d['name']} and {what}. Describe the trap, fitting a {d['theme']}.", text)
        elif kind == "cache":
            lo, hi = D["cache"]["coins_per_level"]
            picked = bool(chamber.get("picked"))
            coins = round(self.rng.randint(lo, hi) * floor["level"] * (1 + (self.has("cache_hunter") or 0) / 100)
                          * (1 + (_field.F["picklock"]["coin_bonus"] if picked else 0)))
            purse.move(self.player_of(self.acting).character, coins, "find", say="")   # (f803) the cache's passage below tells the coin
            found = [money.words(coins)]
            if self.rng.random() < D["cache"]["item_chance"] + (self.has("grave_robber") or 0) / 100 \
                    + (_field.F["picklock"]["item_bonus"] if picked else 0):
                item = self.cache_item(floor["level"])
                self.to_pack(item)
                found.append(item.name)
            console.ledger(f"Found: {', '.join(found)}.")
            self.narrate(f"The player finds a cache in a chamber of {d['name']} and takes it: {', '.join(found)}, now in their purse and "
                         f"pack, nothing of it left lying there. Describe where it was hidden, fitting a {d['theme']}, and the player "
                         "taking it.", text)                                # (f670) told as taken: a later 'take the pouch' found it empty
        elif kind == "rest":
            self.player.delve["rest"] = True
            self.narrate(f"The player reaches a quiet chamber in {d['name']} - nothing lives here, and it would be a "
                         "safe place to rest.", text)
        self.chamber_cleared(d, f, c)

    def cache_item(self, level: int):
        rng = self.rng
        bases = [b for b in items.CATALOG.values() if b.slot not in ("none", "neck", "ring") and b.min_level <= level]
        base = rng.choice(bases)
        rarity = loot.roll_rarity(rng)
        rarity = {"common": "uncommon", "crude": "common", "legendary": "epic"}.get(rarity, rarity)
        item = items.make(base.id, rarity, level, rng=rng)
        loot.roll_gear(item, rng)
        return item

    def void_dungeon_contracts(self, dungeon_id: str, fresh: dict) -> None:
        """A remade dungeon invalidates postings and delve quests that point at floors it no longer has."""
        def stale(q):
            return q.get("kind") == "delve" and q.get("dungeon") == dungeon_id and q.get("floor", 0) >= len(fresh["floors"])
        from engine import obligations                                      # (f481) let go: the floors it named are gone
        for q in self.player.quests:
            if stale(q):
                obligations.close(self.store, obligations.find(self.store, str(q["id"])), "released", "place_changed", self.minutes)
        self.player.quests = [q for q in self.player.quests if not stale(q)]
        for pid in {self.player.location}:
            try:
                ps = self.store.load_place(pid)
                ps.board = [q for q in ps.board if not stale(q)]
                self.store.save_place(ps)
            except Exception:
                pass

    def chamber_cleared(self, d: dict, f: int, c: int, boss_dead: bool = False) -> None:
        if f >= len(d["floors"]) or c >= len(d["floors"][f]["chambers"]):
            return
        if [f, c] <= d["cleared"]:
            return
        d["cleared"] = [f, c]
        self.save_dungeon(d)
        floor = d["floors"][f]
        if c == len(floor["chambers"]) - 1 and d.get("fixed") == "orenna":
            self.orenna_floor_done(d, f)
            self.store.save_player(self.player)
            return
        if c == len(floor["chambers"]) - 1:
            last = f == len(d["floors"]) - 1
            console.ledger(f"Floor {f + 1} cleared." + ("" if last else
                         f" Stairs lead down to floor {f + 2} [{d['floors'][f + 1]['letter']}]."))
            for q in self.player.quests:
                if q["kind"] == "delve" and q.get("dungeon") == d["id"] and q.get("floor") == f:
                    q["progress"] = 1
                    console.note(f"{q['title']}: done")
            if last:
                from engine.domain_events import DungeonCleared
                self.notice(DungeonCleared(minute=self.minutes, place=d["place"], dungeon=d["id"], boss=d["boss_name"] if boss_dead else ""))
        self.store.save_player(self.player)

    def dungeon_fight_over(self, outcome: str, info: dict, fighters: list) -> None:
        """Called when a fight that started in a dungeon ends. (f765) `info` is the fight's purpose: the dungeon, floor, chamber and
        when the dungeon was made."""
        d = next((x for x in self.store.load_dungeons() if x["id"] == info.get("dungeon")), None)
        if not d or d["made"] != info.get("made"):
            return  # the dungeon was remade mid-fight
        f, c = info["floor"], info["chamber"]
        final = f == len(d["floors"]) - 1 and c == len(d["floors"][f]["chambers"]) - 1
        foes = [e for e in fighters if e.side == "enemy"] if final and not d.get("fixed") else []
        boss = next((e for e in foes if e.rank == "boss" and e.name == d["boss_name"]), None)
        interrupted = outcome != "victory" and (any(e.unconscious_round for e in foes) or
                                                 bool(d.get("surviving_boss")) or "remaining_guards" in d)
        if foes and not d.get("fixed") and ("remaining_guards" in d or interrupted):
            for saved in d.pop("remaining_guards", []):
                quarry_evidence.release_fighter(self.store, saved)
            if interrupted:
                d["remaining_guards"] = [quarry_evidence.keep_fighter(self.store, e) for e in foes
                                         if e is not boss and e.alive and not e.surrendered and not e.fled]
            self.save_dungeon(d)
        if boss and not boss.alive and not d.get("boss_slain"):
            from engine import pulse
            d["boss_slain"] = True
            quarry_evidence.release_fighter(self.store, d.pop("surviving_boss", None))
            self.save_dungeon(d)
            player = self.player_of(self.acting)
            for q in player.quests:
                if q["kind"] == "dungeon_boss" and q.get("dungeon") == d["id"] and not q["progress"]:
                    q["progress"] = 1
                    console.note(f"{q['title']}: done")
            self.store.save_player(player, self.acting)
            state = self.store.load_world_state() or pulse.empty_state(self.minutes)
            pulse.add_news(state, f"A newcomer went down into {d['name']} and killed {d['boss_name']}.",
                           d["place"], self.minutes, ["guild", "hunters", "merchants",
                                                      self.world.locals_group(pulse.town_of(self.world, d['place'])) or "everyone"])
            self.store.save_world_state(state)
        elif boss and boss.alive and (outcome == "victory" or interrupted):
            d["surviving_boss"] = quarry_evidence.keep_fighter(self.store, boss)
            self.save_dungeon(d)
        if outcome == "victory":
            self.chamber_cleared(d, f, c, boss_dead=bool(d.get("boss_slain")))
        elif outcome == "fled":
            console.note("You fall back to the chamber you came from. The way ahead is still held.")
        elif outcome == "defeat":
            self.player.delve = None

    def on_leave_dungeon(self, intent, text: str) -> None:
        d = self.dungeon_here()
        if not d:
            self.no_record(intent, text, "You're not down in a dungeon.", tell=console.note)        # (f1006) no dungeon here at all
            return
        if not self.player.delve:
            console.note("You're not down in a dungeon.")
            return
        self.player.delve = None
        self.advance(15, exert=True)
        self.store.save_player(self.player)
        console.note(f"You climb back out of {d['name']}. You'll pick up where you left off, unless the place is remade first.")
        self.narrate(f"The player climbs back up out of {d['name']} into the open air.", text)

    def dungeon_search(self, text: str) -> None:
        d = self.dungeon_here()
        degree = self.resolve("perception")
        self.advance(15)
        if self.owns("second_look") and degree not in ("strong success", "success"):
            degree = "success"
        if degree in ("strong success", "success"):
            coins = self.rng.randint(1, 4) * max(1, d["floors"][self.player.delve["floor"]]["level"])
            purse.move(self.player_of(self.acting).character, coins, "find",       # (f803) one purse: the passage names no amount
                       say=f"The player has found {money.words(coins)} in the chamber; it is settled.")
            self.store.save_player(self.player)
            console.ledger(f"Found: {money.words(coins)}.")
            self.narrate(f"The player searches the chamber carefully and turns up coin that others missed.", text)
        else:
            self.narrate(f"The player searches the chamber in {d['name']} but finds nothing more of use.", text)
