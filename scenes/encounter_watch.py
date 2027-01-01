"""(c107) Watching a group before engagement, in open country or at a defended location."""
from engine import actions, clock, encounters, features, ledger, questions
from llm.contracts import ActionIntent, EncounterStep


class EncounterWatch:
    def quarry_plan(self, read, species, visible, text=""):
        plan = []
        for index, action in enumerate(read.actions):
            values = action.model_dump()
            if getattr(action, "road_option", ""):
                from scenes import road_reading
                # (c210) Preserve the selected road rule through encounter normalization, including a conflicting choice.
                if action.kind not in actions.BY_KIND:
                    values.update(kind="other", method_source="")
                plan.append(road_reading.step_type(ActionIntent).model_validate(values))
                continue
            if action.kind not in actions.QUARRY_ACTIONS:
                if action.kind == "wait" and action.purpose == "hold_position_during_another_deed":
                    if len(read.actions) == 1:
                        plan.append(EncounterStep(kind="look", approach="inspect_quarry", summary=action.summary))
                    continue
                if action.kind == "move" and action.destination.casefold() == f"wildlife:{species}".casefold():
                    values.update(kind="other", destination="", checks=[], approach="close_in" if visible else "need_sight")
                    plan.append(EncounterStep.model_validate(values))
                    continue
                base = ActionIntent
                if "which" in values:                     # (f1235) the numbered thing asked about stays on its step
                    from scenes import lot_reading
                    base = lot_reading.step_type(ActionIntent)
                plan.append(base.model_validate(values))
                continue
            kind, mode, _ = actions.QUARRY_ACTIONS[action.kind]
            following = action.kind == "follow_the_groups_tracks"
            if following:
                values["seek"] = species
                if visible:
                    kind, mode = "look", "inspect_quarry"
            stop = getattr(action, "stop", "")
            prior = getattr(plan[-1], "approach", "") if plan else ""
            if stop in ("when_the_group_rests", "after_the_stated_time") and (visible or following or prior in ("await_rest", "shadow")):
                if not visible and following and prior not in ("await_rest", "shadow"):
                    plan.append(EncounterStep.model_validate({**values, "kind": "search", "checks": []}))
                    prior = ""
                kind, mode = ("wait", "await_rest") if stop == "when_the_group_rests" else ("look", "shadow")
            elif not visible and not following and mode != "inspect_quarry":
                kind, mode = "look", "need_sight"
            elif mode == "draw_closer" and action.ability:
                kind = "ability"
            if prior == mode == "await_rest":
                continue  # (c108) The same undisturbed group's next rest is one opportunity.
            if prior == "shadow" and mode == "await_rest":
                before = plan[-1]
                if (getattr(read.actions[index - 1], "stop", "") == "after_the_stated_time" and not before.wait_minutes
                        and not before.wait_until and clock.backs(text) != "length"):
                    plan.pop()
            elif prior == "inspect_quarry" and mode in ("shadow", "await_rest"):
                plan.pop()
            elif mode == "inspect_quarry" and prior in ("inspect_quarry", "shadow", "await_rest", "draw_closer"):
                continue
            values.update(kind=kind, approach=mode, checks=[])
            plan.append(EncounterStep.model_validate(values))
        subjects = self.watch_subjects(self.player_of(self.acting).hunt or {})
        for step in plan:
            if isinstance(step, EncounterStep):
                step._quarry_subjects = subjects
        return plan

    def inspect_quarry(self, who, text):
        me = self.player_of(who)
        hunt = me.hunt or {}
        if hunt and hunt.get("place") == me.location:
            creature = self.world.bestiary[hunt["creature"]]
            ledger.add("found", of=who, place=me.location, quarry_stage=hunt["stage"], species=creature.name, count=len(hunt["foes"]))
        self.narrate("Position unchanged. Describe only the current evidence and position, without any new action.", text)

    def approach_to(self, who, group):
        me = self.player_of(who)
        seen = me.field.get("approach", {})
        if (seen.get("group") == group and seen.get("place") == me.location
                and self.minutes - seen["minutes"] <= encounters.E["in_view_minutes"]):
            return seen
        return {}

    def wait_exposed(self, camped, plain) -> bool:
        """(f1058) Whether a wait here may bring something on the acting character."""
        return bool(self.place.danger and not self.owns("night_watch") and (not camped or plain))

    def waiting_hazard(self, who, minutes, camped, plain):
        if self.wait_exposed(camped, plain) and not self.mentor_wood(who):
            share = float(self.plain_camp().get("share", 1.0)) if plain else 1.0
            hit = encounters.roll(self.store, self.world, self.player_of(who).location,
                                  encounters.E["chance_per_hour"] * minutes / 60 * share, self.rng)
            if hit and self.temperament(hit[0]) != "passive":
                return hit
        return None

    @staticmethod
    def watch_edges(creature, minute, duration, quiet, disturbed):
        edge = []
        rules = encounters.CREATURE_RULES["rest"]
        if quiet and encounters.resting(creature, minute, disturbed):
            edge.append(("resting", rules["quiet_edge"]))
        if duration > 60:
            edge.append(("time in hiding", -min(duration // 60, rules["long_watch_penalty_cap"])))
        return edge

    def watch_group(self, who, group, creature, mode, text, roll, *, guarded=False, disturbed=False, mobile=False, destination="", listen=None, duration=None):
        me = self.player_of(who)
        if mode == "withdraw":
            me.field.pop("approach", None)
            if mobile:
                self.forget_quarry(who)
            self.advance_quiet(encounters.E["search_minutes"])
            self.narrate("Withdrawn from the group without engaging.", text)
            return "success"
        earlier = self.approach_to(who, group)
        close = earlier.get("close", False)
        part = None
        if mode == "close_in" and destination:
            if destination.startswith("feature:"):
                part, why = features.resolve(self, destination, me.location)
                if not part:
                    self.refuse(why)
                    return "refused"
            else:
                part = features.find(self, destination, me.location)
                if part and not any(e.ref == part.ref for e in features.offered(self, me.location)):
                    part = None
        if part and not features.open_now(part, self.minutes)[0]:
            self.go_to_part(part, text)
            return "refused"
        if duration is None:
            duration = encounters.watch_minutes(mode, creature, self.minutes, disturbed)
        edge = self.watch_edges(creature, self.minutes, duration, mode != "draw_closer" and not guarded,
                                disturbed or earlier.get("called", False))
        tame = mode == "close_in" and encounters.owned(self.world, creature, me.location)  # (f917) an owned animal is not stalked
        degree = "success" if tame else roll(edge)
        success = degree in ("success", "strong success")
        self.advance(duration if success else min(duration, encounters.E["search_minutes"]), observing=mobile)
        if not success:
            ledger.add("failed", ref=group, attempt=mode, degree=degree)
            me.field.pop("approach", None)
            return degree
        if part:
            self.go_to_part(part, text)
            if self.halted:
                return "refused"
        called = mode == "draw_closer"
        asleep = encounters.resting(creature, self.minutes, disturbed or called)
        close = close or mode in ("close_in", "draw_closer")
        spot = self.store.load_entity(me.spot) if me.spot else None
        me.field["approach"] = {"group": group, "place": me.location, "minutes": self.minutes, "close": close}
        if called:
            me.field["approach"]["called"] = True
        ledger.add("found", of=who, ref=group, observation=mode, degree=degree, concealed=not tame, close=close, asleep=asleep,
                   guarded=guarded, spot=me.spot, facts={"what": creature.name})
        if tame:
            self.narrate(f"The animal lets whoever comes near get within reach, and does not mind. It is {'asleep' if asleep else 'awake'}. "
                         + (f"At {spot.name}. " if spot else "")
                         + "Describe only what is seen and how the animal behaves. No one has attacked.", text)
        else:
            self.narrate(("The group responds to the call by moving within reach of where the player stayed. " if called else "")
                         + f"Still unseen. Those off watch are {'asleep' if asleep else 'awake'}. "
                         f"{'Close to the group' if close else 'Watching at a distance'}. "
                         + (f"At {spot.name}. " if spot else "")
                         + ("Lookouts are still watching. " if guarded else "")
                         + (listen(close, asleep) + " " if listen else "")
                         + "Describe only the observed activity and position. No one has attacked.", text)
        if mode == "await_rest" and not asleep:
            self.halted = True  # (c108) A later step cannot rely on an opportunity that never came.
        return degree

    def watch_quarry(self, who, mode, text, destination, duration=None):
        if not self.wildlife:
            self.narrate("Sight of the group is lost, and its activity cannot be followed.", text)
            self.halted = True
            return
        creature, foes = self.wildlife
        me = self.player_of(who)
        if not me.hunt:
            self.keep_quarry(who, "sight", creature, foes)
        group = foes[0].story_id
        if duration is not None and duration > clock.wait_rule("longest_minutes"):
            self.refuse(questions.wait_line("too_long", self.store.meta.turn, max=clock.wait_rule("longest_minutes") // 60))
            return

        def roll(edge):
            return self.resolve("performance" if mode == "draw_closer" else "stealth", extra=edge)

        degree = self.watch_group(who, group, creature, mode, text, roll, mobile=True, destination=destination, duration=duration)
        if degree in ("success", "strong success", "refused"):
            return
        self.halted = True
        temper = self.temperament(creature)
        if degree == "failure" and (temper == "aggressive" or (temper == "territorial" and mode == "close_in")):
            from scenes.combat_scene import CombatScene
            self.combat = CombatScene.begin(self, creature, foes, "The group notices the player and attacks", initiated=False)
        else:
            self.forget_quarry(who)
            self.narrate("The group stirs and moves out of sight. Contact lost.", text)
