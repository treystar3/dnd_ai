"""One hunter's current trail or sighting, carried by the character across turns and saves."""
from engine import arcs, combat, encounters, features, ledger, quarry_evidence, streams


class HuntActions:
    def keep_quarry(self, who, stage, creature, foes, destination="", *, followed=False):
        me = self.player_of(who)
        for foe in foes:
            if not foe.story_id:
                foe.story_id = streams.new_id()
        if stage == "sight":
            previous = me.hunt or {}
            tracked_makers = [f.get("identity", {}).get("story_id") for f in previous.get("foes", [])]
            same_tracks = previous.get("stage") == "tracks" and tracked_makers == [f.story_id for f in foes]
            quarry_evidence.encountered(self, who, foes, sought=creature.name if same_tracks else "",
                                        trail_ref=previous.get("ref", "") if same_tracks else "")
        lead = {"stage": stage, "place": me.location, "minutes": self.minutes, "creature": creature.id,
                "foes": [foe.model_dump(mode="json", exclude_defaults=True) for foe in foes]}
        if stage == "tracks" and foes:
            ref = foes[0].quarry_ref or quarry_evidence.found_tracks(self, who, creature.id)
            if ref:
                lead["ref"] = ref
        if destination:
            lead["destination"] = destination
        row = ledger.add("found", of=who, place=me.location, ref=foes[0].story_id if foes else "", quarry_stage=stage,
                         species=creature.name, count=len(foes))
        if followed:
            row["activity"] = "sighted_trail_makers"
        me.hunt = lead
        self._trail = lead if stage == "tracks" else None
        self.wildlife = (creature, foes) if stage == "sight" else None
        self.wildlife_at = self.minutes if self.wildlife else None
        if self.wildlife:
            quarry_evidence.keep_in_view(self, who)
        return lead

    def forget_quarry(self, who):
        me = self.player_of(who)
        lead = me.hunt or {}
        creature = self.world.bestiary.get(lead.get("creature"))
        row = None
        if creature and lead.get("place") == me.location:
            stage = "lost_tracks" if lead.get("stage") == "tracks" else "lost"
            row = ledger.add("happened", of=who, place=me.location, quarry_stage=stage, species=creature.name, count=len(lead.get("foes", [])),
                             person=creature.category in arcs.A["people_categories"])
        quarry_evidence.lost_sight(self, who)
        me.hunt = None
        self._trail = self.wildlife = self.wildlife_at = None
        return row

    def observation_expired(self, who):
        lead = self.player_of(who).hunt
        seen = lead["minutes"] if lead and lead["stage"] == "sight" else self.wildlife_at
        return seen is not None and self.minutes - seen > encounters.E["in_view_minutes"]

    def restore_quarry(self, who):
        me = self.player_of(who)
        lead = me.hunt
        if not lead:
            return
        expired = self.observation_expired(who) if lead["stage"] == "sight" else self.minutes - lead["minutes"] > encounters.E["trail"]["fresh_minutes"]
        if me.location != lead["place"] or expired:
            self.forget_quarry(who)
        elif lead["stage"] == "sight":
            self.wildlife = self.quarry_group(lead)
            self.wildlife_at = lead["minutes"]
        else:
            self._trail = lead

    def quarry_group(self, lead):
        return self.world.bestiary[lead["creature"]], [combat.Fighter.model_validate(row) for row in lead["foes"]]

    def sight_quarry(self, who, creature, foes, how, *, followed=False):
        from scenes import combat_prompts
        self.keep_quarry(who, "sight", creature, foes, followed=followed)
        names = ", ".join(combat.plain_name(e.name) for e in foes)
        hurt = ", ".join(f"{combat.who(e)}: {combat.condition(e)}" for e in foes if e.hp < e.max_hp)
        event = (f"{how} {names} in sight at a distance, not yet engaged."
                 + (f" Wounds still visible: {hurt}." if hurt else ""))
        if self.buffering:
            self.narrate(event, self.last_text)
        else:
            from engine import observation_answers
            beat = observation_answers.for_step(self, "special")
            tell = ((lambda: observation_answers.publish(self, beat)) if beat else
                    (lambda: self.narrate_with(combat_prompts.START_SYSTEM, event)))
            self.mark_passage("passage", tell,
                              self.line_standin if self.own_steps else self.stood_standin)

    def quarry_flight(self, who, fight):
        if (fight.over not in ("victory", "fled") or fight.purpose or fight.mentor or fight.duel or fight.no_rewards
                or not features.grows_here(self.place)):
            return
        ran = {fact.on for fact in fight.facts if fact.kind == "leave" and fact.result == "fled" and fact.why in ("morale", "passive")}
        runners = [e for e in fight.fighters if e.id in ran and e.side == "enemy" and e.alive and e.fled
                   and not e.surrendered and not e.spawn and not e.boss and e.creature in self.world.bestiary]
        if not runners:
            return
        escaped = next((e for e in runners if e.hp < e.max_hp), runners[0])
        at = features.spot_of(self) or features.entry_of(self, self.player_of(who).location)
        ahead = sorted(at.data.get("links", ())) if at else []
        part = next((part for ref in ahead if (part := self.store.load_entity(ref)) and part.state != "gone"
                     and features.depth(part) > features.depth(at)), None)
        sign = (f"{combat.who(escaped)} escaped alive, {combat.condition(escaped)}. Their tracks can be followed"
                + (f" toward {part.name}." if part else "."))
        return escaped, part.ref if part else "", sign

    def escape_trail(self, who, fight, flight=None):
        flight = flight or self.quarry_flight(who, fight)
        if flight:
            escaped, destination, sign = flight
            creature = self.world.bestiary[escaped.creature]
            fresh = combat.fighter_from_creature(creature, escaped.level, escaped.rank, escaped.id, escaped.name)
            fresh.story_id = escaped.story_id or f"{fight.serial}:{escaped.id}"
            fresh.quarry_ref = escaped.quarry_ref
            fresh.hp, fresh.max_hp = escaped.hp, escaped.max_hp
            self.keep_quarry(who, "tracks", creature, [fresh], destination)
            return sign
